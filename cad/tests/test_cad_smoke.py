"""Smoke CAD (plan Faza 3 DoD): bryly buduja sie z params, STEP sie eksportuje."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from zorza_cad import propulsion as prop  # noqa: E402


def test_komora_bryla():
    s = prop.chamber_case()
    bb = s.val().BoundingBox()
    assert abs(bb.xmax - bb.xmin - 60.0) < 0.1   # OD 60
    assert abs(bb.zmax - bb.zmin - 500.0) < 0.1  # suma sekcji z planu


def test_plyta_wtryskiwacza_ma_otwory():
    s = prop.injector_plate()
    solid = s.val()
    full = 3.14159 * (57.0 / 2) ** 2 * max(4 * 1.4, 5.6)
    assert solid.Volume() < full  # otwory odjete
    assert solid.Volume() > 0.8 * full


def test_dysza_frozen_geometria():
    s = prop.nozzle()
    bb = s.val().BoundingBox()
    assert abs(bb.zmax - bb.zmin - 53.0) < 0.1   # 12 + 41 mm
    assert s.val().Volume() > 0


def test_eksport_step(tmp_path):
    p = prop.export_step(prop.nozzle(), tmp_path / "3610_nozzle.step")
    head = p.read_text(errors="ignore")[:100]
    assert head.startswith("ISO-10303-21")
