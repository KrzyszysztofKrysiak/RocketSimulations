"""Statusy parametrow i nadpisania wartosci.

Kazda wielkosc w `params/zorza-mk1.yaml` ma jawny status w `params/status.yaml`.
Status mowi, czy wolno ja zmieniac:

* ``FROZEN``    — sprzet wykonany/kupiony. Zmiana = nowy sprzet, nie nowa liczba.
* ``DERIVED``   — wielkosc POCHODNA, liczy ja silnik. Wpisanie recznie klamie.
* ``CONFIRMED`` — potwierdzona decyzja lub pomiarem; zmiana za uzasadnieniem.
* ``PROPOSED``  — propozycja projektowa, decyzja otwarta.
* ``ASSUMED``   — zalozenie robocze (do zastapienia danymi).
* ``TBD``       — do ustalenia, wartosc jest placeholderem.
* ``UNKNOWN``   — jawnie nieznana (np. wspolczynniki regresji a, n).
* ``INFO``      — metadana/etykieta, nie wielkosc inzynierska.

Edytowalne jest wszystko poza ``FROZEN`` i ``DERIVED``. Proba nadpisania
zablokowanej wielkosci jest bledem, nie cichym pominieciem — inaczej aplikacja
pozwolilaby "poprawic" gardziel dyszy, ktora lezy wykonana na stole.
"""
from __future__ import annotations

import copy
import re
from dataclasses import dataclass, replace
from enum import Enum
from pathlib import Path
from typing import Any, Iterable

import yaml

from .units import ureg


class Status(str, Enum):
    FROZEN = "FROZEN"
    DERIVED = "DERIVED"
    CONFIRMED = "CONFIRMED"
    PROPOSED = "PROPOSED"
    ASSUMED = "ASSUMED"
    TBD = "TBD"
    UNKNOWN = "UNKNOWN"
    INFO = "INFO"


#: Statusy, ktorych aplikacja NIE pozwala edytowac.
LOCKED: set[Status] = {Status.FROZEN, Status.DERIVED}
#: Statusy edytowalne.
EDITABLE: set[Status] = set(Status) - LOCKED


class FrozenParameterError(ValueError):
    """Proba zmiany wielkosci zamrozonej albo pochodnej."""


class UnknownParameterError(KeyError):
    """Sciezka, ktorej nie ma w pliku parametrow."""

    def __str__(self) -> str:  # KeyError cytuje argument, co utrudnia czytanie
        return self.args[0] if self.args else ""


@dataclass(frozen=True)
class ParamStatus:
    path: str
    status: Status
    note: str = ""
    decision: str | None = None
    reason: str = ""


# --- splaszczanie drzewa parametrow --------------------------------------------


def flatten(data: dict[str, Any]) -> dict[str, Any]:
    """Drzewo parametrow -> {sciezka.kropkowana: wartosc}.

    Listy sa liscmi (np. ``cd_spi: [0.60, 0.65]`` to jedna wielkosc, nie dwie).
    """
    out: dict[str, Any] = {}

    def walk(node: Any, prefix: str) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                walk(value, f"{prefix}.{key}" if prefix else str(key))
        else:
            out[prefix] = node

    walk(data, "")
    return out


def get_path(data: dict[str, Any], path: str) -> Any:
    node: Any = data
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            raise UnknownParameterError(f"nie ma takiego parametru: {path}")
        node = node[part]
    return node


def set_path(data: dict[str, Any], path: str, value: Any) -> None:
    parts = path.split(".")
    node: Any = data
    for part in parts[:-1]:
        node = node[part]
    node[parts[-1]] = value


# --- rozpoznawanie rodzaju wartosci --------------------------------------------

_NUM_UNIT = re.compile(r"^([-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)\s*(.*)$")


def as_quantity(value: object):
    """Zwraca pint.Quantity albo None, jesli wartosc nie jest wielkoscia."""
    if not isinstance(value, str):
        return None
    m = _NUM_UNIT.match(value.strip())
    if not m:
        return None
    magnitude, unit = float(m.group(1)), m.group(2).strip()
    try:
        return ureg.Quantity(magnitude, unit) if unit else ureg.Quantity(magnitude)
    except Exception:
        return None


def _kind(value: object) -> tuple[str, Any]:
    if value is None:
        return "none", None
    if isinstance(value, bool):
        return "bool", None
    if isinstance(value, (int, float)):
        return "number", None
    if isinstance(value, list):
        return "list", len(value)
    q = as_quantity(value)
    if q is not None:
        return "quantity", str(q.dimensionality)
    return "text", None


def _check_compatible(path: str, old: object, new: object) -> None:
    old_kind, old_dim = _kind(old)
    new_kind, new_dim = _kind(new)
    if old_kind == "none":
        return  # wartosc nieznana (null) — kazdy sensowny wpis jest postepem
    if old_kind == "quantity" and new_kind in {"number", "bool"}:
        raise ValueError(
            f"{path}: wielkosc bez jednostki {new!r} (oczekiwano wymiaru {old_dim})")
    if old_kind == "quantity" and new_kind == "text":
        raise ValueError(f"{path}: {new!r} nie jest wielkoscia fizyczna")
    if old_kind != new_kind:
        raise ValueError(f"{path}: zmiana rodzaju wartosci {old_kind} -> {new_kind}")
    if old_kind == "quantity" and old_dim != new_dim:
        raise ValueError(
            f"{path}: zly wymiar — bylo [{old_dim}], podano [{new_dim}]")
    if old_kind == "list" and old_dim != new_dim:
        raise ValueError(f"{path}: lista ma miec {old_dim} pozycji, podano {new_dim}")


# --- rejestr --------------------------------------------------------------------


class StatusRegistry:
    """Rejestr statusow: kto moze byc zmieniony i dlaczego tak jest oznaczony."""

    def __init__(self, entries: dict[str, ParamStatus], source: Path | None = None):
        self._entries = dict(entries)
        self._source = source
        self._history: list[dict[str, str]] = []

    # -- wczytanie / zapis --

    @classmethod
    def load(cls, path: str | Path) -> "StatusRegistry":
        source = Path(path)
        data = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
        raw = data.get("statuses", {})
        entries: dict[str, ParamStatus] = {}
        for key, value in raw.items():
            if isinstance(value, str):
                entries[key] = ParamStatus(path=key, status=_to_status(value))
            elif isinstance(value, dict):
                entries[key] = ParamStatus(
                    path=key,
                    status=_to_status(value["status"]),
                    note=str(value.get("note", "")),
                    decision=value.get("decision"),
                    reason=str(value.get("reason", "")),
                )
            else:
                raise ValueError(f"zly wpis statusu dla {key}: {value!r}")
        return cls(entries, source)

    def save(self, path: str | Path | None = None) -> Path:
        target = Path(path) if path else self._source
        if target is None:
            raise ValueError("brak sciezki do zapisu rejestru statusow")
        statuses: dict[str, Any] = {}
        for key in sorted(self._entries):
            e = self._entries[key]
            if e.note or e.decision or e.reason:
                item: dict[str, Any] = {"status": e.status.value}
                if e.note:
                    item["note"] = e.note
                if e.decision:
                    item["decision"] = e.decision
                if e.reason:
                    item["reason"] = e.reason
                statuses[key] = item
            else:
                statuses[key] = e.status.value
        target.write_text(
            "# Rejestr statusow parametrow ZORZA-MK1 (generowany i edytowany przez aplikacje).\n"
            "# Taksonomia i regula edycji: sim/zorza_sim/status.py\n"
            + yaml.safe_dump({"statuses": statuses}, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )
        if self._history:
            hist = target.with_name("status-history.yaml")
            previous = []
            if hist.exists():
                previous = yaml.safe_load(hist.read_text(encoding="utf-8")) or []
            hist.write_text(
                yaml.safe_dump(previous + self._history, allow_unicode=True, sort_keys=False),
                encoding="utf-8",
            )
        return target

    # -- odpytywanie --

    def get(self, path: str) -> ParamStatus:
        try:
            return self._entries[path]
        except KeyError:
            raise UnknownParameterError(f"parametr bez wpisu statusu: {path}") from None

    def entries(self) -> list[ParamStatus]:
        return [self._entries[k] for k in sorted(self._entries)]

    def editable(self, path: str) -> bool:
        return self.get(path).status not in LOCKED

    def missing(self, flat: Iterable[str]) -> list[str]:
        """Parametry obecne w YAML, ale bez wpisu statusu (zapadka na klase)."""
        return sorted(p for p in flat if p not in self._entries)

    def stale(self, flat: Iterable[str]) -> list[str]:
        """Wpisy statusu bez odpowiadajacego parametru."""
        known = set(flat)
        return sorted(p for p in self._entries if p not in known)

    def history(self) -> list[dict[str, str]]:
        return list(self._history)

    # -- zmiana statusu --

    def set_status(
        self,
        path: str,
        status: Status | str,
        *,
        reason: str,
        unfreeze: bool = False,
    ) -> ParamStatus:
        current = self.get(path)
        new_status = _to_status(status)
        if not str(reason).strip():
            raise ValueError(f"zmiana statusu {path} wymaga powodu")
        if current.status is Status.FROZEN and new_status is not Status.FROZEN and not unfreeze:
            raise FrozenParameterError(
                f"{path} jest ZAMROZONY (sprzet wykonany) — odmrozenie wymaga unfreeze=True "
                f"i decyzji wlasciciela"
            )
        updated = replace(current, status=new_status, reason=str(reason).strip())
        self._entries[path] = updated
        self._history.append({
            "path": path,
            "from": current.status.value,
            "to": new_status.value,
            "reason": str(reason).strip(),
        })
        return updated

    # -- widok dla aplikacji --

    def as_view(self, data: dict[str, Any]) -> list[dict[str, Any]]:
        """Plaska lista wielkosci dla panelu edycji: wartosc, jednostka, blokada."""
        view: list[dict[str, Any]] = []
        for path, value in flatten(data).items():
            entry = self._entries.get(path)
            status = entry.status if entry else Status.INFO
            q = as_quantity(value)
            view.append({
                "path": path,
                "section": path.split(".")[0],
                "name": path.split(".")[-1],
                "value": value,
                "magnitude": (float(q.magnitude) if q is not None else None),
                "unit": (f"{q.units:~}" if q is not None and not q.dimensionless else None),
                "kind": _kind(value)[0],
                "status": status.value,
                "editable": status not in LOCKED,
                "note": entry.note if entry else "",
                "decision": entry.decision if entry else None,
                "reason": entry.reason if entry else "",
            })
        return view


def _to_status(value: Status | str) -> Status:
    if isinstance(value, Status):
        return value
    try:
        return Status(str(value).strip().upper())
    except ValueError:
        raise ValueError(
            f"nieznany status {value!r}; dozwolone: {', '.join(s.value for s in Status)}"
        ) from None


# --- nadpisania -----------------------------------------------------------------


def apply_overrides(
    data: dict[str, Any],
    overrides: dict[str, Any],
    registry: StatusRegistry,
) -> dict[str, Any]:
    """Zwraca KOPIE parametrow z naniesionymi nadpisaniami.

    Odrzuca: wielkosci zamrozone i pochodne, nieznane sciezki, zmiane wymiaru
    i wielkosci podane bez jednostki.
    """
    result = copy.deepcopy(data)
    for path, new_value in overrides.items():
        old_value = get_path(result, path)          # UnknownParameterError, gdy nie ma
        entry = registry.get(path)                  # UnknownParameterError, gdy brak statusu
        if entry.status in LOCKED:
            powod = ("sprzet wykonany" if entry.status is Status.FROZEN
                     else "wielkosc pochodna — liczy ja silnik")
            raise FrozenParameterError(
                f"{path} ma status {entry.status.value} ({powod}); zmiana zabroniona")
        _check_compatible(path, old_value, new_value)
        set_path(result, path, new_value)
    return result


def load_overrides(path: str | Path) -> dict[str, Any]:
    """Wczytuje plik nadpisan (plaska mapa sciezka -> wartosc)."""
    p = Path(path)
    if not p.exists():
        return {}
    data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return dict(data.get("overrides", data))


def save_overrides(path: str | Path, overrides: dict[str, Any]) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(
        "# Nadpisania wartosci parametrow (wpisywane w aplikacji).\n"
        "# Zrodlo prawdy zostaje w params/zorza-mk1.yaml — to jest warstwa na wierzchu.\n"
        + yaml.safe_dump({"overrides": overrides}, allow_unicode=True, sort_keys=True),
        encoding="utf-8",
    )
    return p
