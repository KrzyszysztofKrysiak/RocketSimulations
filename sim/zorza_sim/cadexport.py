"""Eksport kompletu modeli i rysunkow do CAD (jeden przycisk w aplikacji).

Dla kazdej pozycji BOM, ktora ma model CAD-as-code, produkuje:
  * ``STEP`` AP214 — model bryly do otwarcia w dowolnym CAD,
  * ``STL``        — podglad/druk,
  * ``DXF``        — przekroj 2D do rysunku warsztatowego,
a na koniec ``manifest.json`` z suma SHA-256 kazdego pliku i wartosciami
parametrow, z ktorych geometria powstala.

Pozycje BOM bez modelu sa RAPORTOWANE jako pominiete — cichy brak pliku
wygladalby jak komplet.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Callable, Iterable

import yaml

#: BOM ID -> (nazwa czesci, nazwa funkcji w zorza_cad.propulsion)
MODELS: dict[str, tuple[str, str]] = {
    "3220": ("Plyta wtryskiwacza", "injector_plate"),
    "3510": ("Rura komory", "chamber_case"),
    "3610": ("Dysza de Lavala (FROZEN)", "nozzle"),
}

FORMATS = ("step", "stl", "dxf")


def _repo_root(repo: str | Path) -> Path:
    return Path(repo).resolve()


def _load_propulsion(repo: Path):
    cad_dir = repo / "cad"
    if str(cad_dir) not in sys.path:
        sys.path.insert(0, str(cad_dir))
    from zorza_cad import propulsion  # noqa: PLC0415 — zaleznosc opcjonalna (CadQuery)

    return propulsion


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def bom_parts(repo: Path) -> dict[str, dict[str, Any]]:
    """Pozycje BOM z katalogu ``bom/`` (klucz = 4-cyfrowe ID jako string)."""
    parts: dict[str, dict[str, Any]] = {}
    bom_dir = repo / "bom"
    if not bom_dir.exists():
        return parts
    for path in sorted(bom_dir.glob("*.yaml")):
        if path.name == "assembly.yaml":
            continue
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        items = data.get("items", data if isinstance(data, list) else [])
        if isinstance(items, dict):
            items = list(items.values())
        for item in items or []:
            if isinstance(item, dict) and item.get("id") is not None:
                parts[str(item["id"])] = item
    return parts


def export_all(
    params,
    out_dir: str | Path,
    formats: Iterable[str] = FORMATS,
    repo: str | Path = ".",
) -> dict[str, Any]:
    """Buduje i zapisuje komplet plikow CAD. Zwraca opis tego, co powstalo."""
    repo_root = _repo_root(repo)
    out = Path(out_dir)
    if not out.is_absolute():
        out = repo_root / out
    out.mkdir(parents=True, exist_ok=True)
    wanted = [f.strip().lower() for f in formats if f.strip()]
    unknown = [f for f in wanted if f not in FORMATS]
    if unknown:
        raise ValueError(f"nieznany format: {', '.join(unknown)}; dozwolone: {', '.join(FORMATS)}")

    propulsion = _load_propulsion(repo_root)
    raw = params.raw

    files: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    for bom_id, (label, func_name) in sorted(MODELS.items()):
        builder: Callable = getattr(propulsion, func_name)
        shape = builder(raw)
        stem = f"{bom_id}_{func_name}"
        for fmt in wanted:
            target = out / f"{stem}.{fmt}"
            try:
                _export_one(shape, target, fmt)
            except Exception as exc:  # eksport jednego formatu nie moze zabic reszty
                failures.append({"id": bom_id, "format": fmt, "error": f"{type(exc).__name__}: {exc}"})
                continue
            files.append({
                "id": bom_id,
                "label": label,
                "format": fmt,
                "path": str(target),
                "name": target.name,
                "bytes": target.stat().st_size,
                "sha256": _sha256(target),
            })

    known_bom = bom_parts(repo_root)
    skipped = sorted(
        f"{bom_id} {known_bom[bom_id].get('name', '')}".strip()
        for bom_id in known_bom
        if bom_id not in MODELS
    )

    manifest = {
        "vehicle": raw.get("meta", {}).get("vehicle", "ZORZA-MK1"),
        "revision": raw.get("meta", {}).get("revision"),
        "geometry_inputs": _geometry_inputs(raw),
        "files": files,
        "failures": failures,
        "skipped_bom_without_model": skipped,
    }
    manifest_path = out / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "out_dir": str(out),
        "files": files,
        "failures": failures,
        "skipped": skipped,
        "manifest": str(manifest_path),
    }


def _export_one(shape, target: Path, fmt: str) -> None:
    import cadquery as cq

    if fmt == "step":
        cq.exporters.export(shape, str(target),
                            opt={"write_pcurves": False, "precision_mode": 0})
    elif fmt == "stl":
        cq.exporters.export(shape, str(target), exportType="STL")
    elif fmt == "dxf":
        section = shape.section()          # przekroj przez srodek bryly
        cq.exporters.exportDXF(section, str(target))
    else:  # pragma: no cover — odsiane wyzej
        raise ValueError(fmt)


def _geometry_inputs(raw: dict[str, Any]) -> dict[str, Any]:
    """Wartosci parametrow, z ktorych wynika geometria — do manifestu."""
    return {
        "chamber.case.id": raw["chamber"]["case"]["id"],
        "chamber.case.od": raw["chamber"]["case"]["od"],
        "injector.holes.count": raw["injector"]["holes"]["count"],
        "injector.holes.diameter": raw["injector"]["holes"]["diameter"],
        "nozzle.inlet_diameter": raw["nozzle"]["inlet_diameter"],
        "nozzle.throat_diameter": raw["nozzle"]["throat_diameter"],
        "nozzle.exit_diameter": raw["nozzle"]["exit_diameter"],
        "nozzle.inlet_cone_length": raw["nozzle"]["inlet_cone_length"],
        "nozzle.exit_cone_length": raw["nozzle"]["exit_cone_length"],
    }
