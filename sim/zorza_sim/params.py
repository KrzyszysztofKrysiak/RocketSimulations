"""Loader pliku parametrow — jedynego zrodla prawdy projektu.

Waliduje strukture (pydantic) i jednostki (pint). Sekcje potrzebne Fazie 1 sa
typowane scisle; pozostale (grain, chamber, nozzle, vehicle, meta) przechodza
jako slowniki surowe i beda typowane w fazach 2-3 — swiadomie, zeby nie
modelowac na zapas.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .units import Q_, UnitError, parse_qty


@dataclass(frozen=True)
class Tube:
    od: Q_
    wall: Q_
    id: Q_
    length: Q_
    roughness: Q_


@dataclass(frozen=True)
class FeedLine:
    tube: Tube
    main_valve_kv: float
    filter_kv: float
    filter_rating: Q_
    port_bore: Q_
    port_k: float


@dataclass(frozen=True)
class Injector:
    holes_count: int
    hole_diameter: Q_
    cd_spi: tuple[float, float]
    dyer_area_correction: float
    mdot_ox_design: Q_

    @property
    def total_area(self) -> Q_:
        import math

        return self.holes_count * math.pi / 4.0 * self.hole_diameter**2


@dataclass(frozen=True)
class OxidizerTank:
    volume: Q_
    fill_mass_initial: Q_
    temperature_initial: Q_
    pressure_nominal: Q_
    meop: Q_
    max_pad_temperature: Q_
    tank_type: str


@dataclass(frozen=True)
class Params:
    tank: OxidizerTank
    feed_line: FeedLine
    injector: Injector
    pc_design: Q_
    raw: dict[str, Any] = field(repr=False)

    @classmethod
    def load(
        cls,
        path: str | Path,
        overrides: dict[str, Any] | None = None,
        status_path: str | Path | None = None,
    ) -> "Params":
        """Wczytuje parametry; opcjonalnie nanosi nadpisania z aplikacji.

        Nadpisania przechodza przez rejestr statusow — wielkosci ZAMROZONE
        (sprzet wykonany) i POCHODNE (liczy silnik) sa odrzucane.
        """
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        if overrides:
            from .status import StatusRegistry, apply_overrides

            registry = StatusRegistry.load(status_path or default_status_path(path))
            data = apply_overrides(data, overrides, registry)
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Params":
        t = data["oxidizer_tank"]
        tank = OxidizerTank(
            volume=parse_qty(t["volume"], "[volume]"),
            fill_mass_initial=parse_qty(t["fill_mass_initial"], "[mass]"),
            temperature_initial=parse_qty(t["temperature_initial"], "[temperature]"),
            pressure_nominal=parse_qty(t["pressure_nominal"], "[pressure]"),
            meop=parse_qty(t["meop"], "[pressure]"),
            max_pad_temperature=parse_qty(t["max_pad_temperature"], "[temperature]"),
            tank_type=str(t["type"]),
        )
        fl = data["feed_line"]
        tube = Tube(
            od=parse_qty(fl["tube"]["od"], "[length]"),
            wall=parse_qty(fl["tube"]["wall"], "[length]"),
            id=parse_qty(fl["tube"]["id"], "[length]"),
            length=parse_qty(fl["tube"]["length"], "[length]"),
            roughness=parse_qty(fl["tube"]["roughness"], "[length]"),
        )
        line = FeedLine(
            tube=tube,
            main_valve_kv=_dimensionless(fl["main_valve"]["kv_min"]),
            filter_kv=_dimensionless(fl["filter"]["kv"]),
            filter_rating=parse_qty(fl["filter"]["rating"], "[length]"),
            port_bore=parse_qty(fl["tank_port_restriction"]["bore"], "[length]"),
            port_k=_dimensionless(fl["tank_port_restriction"]["k_local"]),
        )
        inj = data["injector"]
        injector = Injector(
            holes_count=int(inj["holes"]["count"]),
            hole_diameter=parse_qty(inj["holes"]["diameter"], "[length]"),
            cd_spi=(float(inj["cd_spi"][0]), float(inj["cd_spi"][1])),
            dyer_area_correction=_dimensionless(inj["dyer_area_correction"]),
            mdot_ox_design=parse_qty(inj["mdot_ox_design"], "[mass]/[time]"),
        )
        pc = parse_qty(data["chamber"]["pc_design"], "[pressure]")
        return cls(tank=tank, feed_line=line, injector=injector, pc_design=pc, raw=data)


def default_status_path(params_path: str | Path) -> Path:
    """Rejestr statusow lezy obok pliku parametrow."""
    return Path(params_path).with_name("status.yaml")


def default_overrides_path(params_path: str | Path) -> Path:
    """Nadpisania z aplikacji leza obok pliku parametrow."""
    return Path(params_path).with_name("overrides.yaml")


def _dimensionless(value: object) -> float:
    """Wartosci bezwymiarowe (Kv, K, Cd, mnozniki) — jawnie jako string w YAML,
    zeby odroznialy sie od zapomnianych jednostek."""
    if isinstance(value, (int, float)):
        raise UnitError(
            f"wartosc bezwymiarowa {value!r} ma byc stringiem w YAML (konwencja: '1.15')"
        )
    return float(str(value))
