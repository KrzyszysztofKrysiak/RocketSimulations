"""Czesci napedu (CadQuery): komora 3510, plyta wtryskiwacza 3220, dysza 3610.

Wymiary WYLACZNIE z params/zorza-mk1.yaml — jedna zmiana parametru
przelicza CAD i obliczenia naraz (plan §4.1).
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import cadquery as cq
import yaml

REPO = Path(__file__).resolve().parents[2]


def _mm(text) -> float:
    m = re.match(r"^([0-9.]+)\s*mm$", str(text).strip())
    if not m:
        raise ValueError(f"oczekiwano wartosci w mm: {text!r}")
    return float(m.group(1))


def load_params() -> dict:
    return yaml.safe_load((REPO / "params" / "zorza-mk1.yaml").read_text(encoding="utf-8"))


def chamber_case(p: dict | None = None) -> cq.Workplane:
    """3510 — rura komory (bez denkow; polfabrykat do obrobki)."""
    p = p or load_params()
    case = p["chamber"]["case"]
    od, ident = _mm(case["od"]), _mm(case["id"])
    sections = 100 + 50 + 250 + 50 + 50  # denko+pre+ziarno+dopal+dysza (plan)
    return (cq.Workplane("XY")
            .circle(od / 2.0).circle(ident / 2.0)
            .extrude(sections))


def injector_plate(p: dict | None = None) -> cq.Workplane:
    """3220 — plyta shower-head: N otworow na okregu 16 mm, L/d >= 4."""
    p = p or load_params()
    inj = p["injector"]["holes"]
    n = int(inj["count"])
    d_hole = _mm(inj["diameter"])
    plate_d = _mm(p["chamber"]["case"]["id"])   # wchodzi w ID komory
    thickness = max(4.0 * d_hole, 5.6)          # L/d >= 4
    circle_d = 16.0
    plate = cq.Workplane("XY").circle(plate_d / 2.0).extrude(thickness)
    pts = [(circle_d / 2.0 * math.cos(2 * math.pi * i / n),
            circle_d / 2.0 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return (plate.faces(">Z").workplane()
            .pushPoints(pts).hole(d_hole))


def nozzle(p: dict | None = None) -> cq.Workplane:
    """3610 — dysza de Lavala, FROZEN (odtworzenie wykonanej czesci):
    wejscie 25 -> gardziel 13 (stozek 12 mm) -> wylot 32 (stozek 41 mm),
    plaszcz walcowy 50 mm OD wg sekcji dyszy."""
    p = p or load_params()
    nz = p["nozzle"]
    r_in = _mm(nz["inlet_diameter"]) / 2.0
    r_t = _mm(nz["throat_diameter"]) / 2.0
    r_e = _mm(nz["exit_diameter"]) / 2.0
    l_conv = _mm(nz["inlet_cone_length"])
    l_div = _mm(nz["exit_cone_length"])
    od = _mm(p["chamber"]["case"]["id"])        # dysza wchodzi w komore
    total = l_conv + l_div
    body = cq.Workplane("XY").circle(od / 2.0).extrude(total)
    # otwor: profil obrotowy konfuzor->gardziel->dyfuzor
    profile = (cq.Workplane("XZ")
               .moveTo(0, 0)
               .lineTo(r_in, 0)
               .lineTo(r_t, l_conv)
               .lineTo(r_e, total)
               .lineTo(0, total)
               .close()
               .revolve(360, (0, 0, 0), (0, 1, 0)))
    return body.cut(profile)


def export_step(shape: cq.Workplane, path: str | Path) -> Path:
    """STEP AP214 (schemat jawnie, plan §4.2)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(shape, str(path), opt={"write_pcurves": False,
                                               "precision_mode": 0})
    return path
