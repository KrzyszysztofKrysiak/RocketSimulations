"""Generator danych zakladki SIMULATION: kompletnosc i determinizm."""
import json

from zorza_sim.report.landing_json import build_dashboard, write_dashboard

from conftest import REPO_ROOT

REQUIRED_KEYS = {
    "meta", "design_point", "tank", "line", "phases", "stack", "bom",
    "procurement", "risks", "assumptions", "decisions", "campaign", "competitions",
}


def test_kompletnosc_i_zrodla(params):
    d = build_dashboard(params, REPO_ROOT)
    assert REQUIRED_KEYS <= set(d.keys())
    # zadna liczba w froncie nie jest wpisana recznie — kluczowe wartosci ida stad:
    assert d["design_point"]["pc_bar"] == 35.0
    assert d["design_point"]["chosen_ok"] is True
    assert d["tank"]["pad_check_ok"] is True
    # kazda czesc stosu z BOM-em 3xxx istnieje w BOM (1xxx/2xxx/4xxx dojda w Fazie 3)
    bom_ids = {b["id"] for b in d["bom"]}
    for part in d["stack"]:
        if part["bom"].startswith("3"):
            assert part["bom"] in bom_ids, f"stos wskazuje nieistniejaca pozycje {part['bom']}"


def test_determinizm(params, tmp_path):
    p1 = write_dashboard(params, REPO_ROOT, tmp_path / "a")
    p2 = write_dashboard(params, REPO_ROOT, tmp_path / "b")
    assert p1.read_text(encoding="utf-8") == p2.read_text(encoding="utf-8")
    json.loads(p1.read_text(encoding="utf-8"))  # poprawny JSON
