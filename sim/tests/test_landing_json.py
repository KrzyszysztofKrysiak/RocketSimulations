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


def test_licznik_testow_nie_jest_wpisany_na_sztywno(params):
    """Zapadka: liczba testow i lista PR-ow byly WPISANE (43, [1,2,3,4]) i klamaly
    na pulpicie po kazdej fali prac. Maja wynikac z repozytorium."""
    from zorza_sim.report.landing_json import _policz_testy

    meta = build_dashboard(params, REPO_ROOT)["meta"]
    assert meta["tests_passed"] == _policz_testy(REPO_ROOT)
    assert meta["tests_passed"] > 100, "licznik oderwal sie od repo albo ktos go zamrozil"
    # kazdy plik testowy musi byc policzony — dolozenie pliku ma podniesc liczbe
    assert meta["tests_passed"] >= len(list((REPO_ROOT / "sim" / "tests").glob("test_*.py")))


def test_lista_pr_z_historii_gita(params):
    meta = build_dashboard(params, REPO_ROOT)["meta"]
    assert meta["merged_prs"], "lista PR-ow pusta — parser historii przestal dzialac"
    assert meta["merged_prs"] == sorted(set(meta["merged_prs"]))
    assert 9 in meta["merged_prs"], "brak PR #9 — parser nie widzi zmergowanych PR-ow"


def test_lista_pr_ma_zapas_gdy_brak_gita(tmp_path):
    """Spakowana aplikacja nie niesie `.git`, a CI potrafi zrobic plytki klon.
    Bez zrodla zapasowego szuflada 'Wydania' robi sie pusta bez slowa."""
    import json as _json

    from zorza_sim.report.landing_json import _zmergowane_pr

    assert _zmergowane_pr(tmp_path) == []          # nic nie ma — pusto, ale bez wyjatku

    out = tmp_path / "public" / "data" / "sim"
    out.mkdir(parents=True)
    (out / "dashboard.json").write_text(
        _json.dumps({"meta": {"merged_prs": [3, 1, 2]}}), encoding="utf-8")
    assert _zmergowane_pr(tmp_path) == [1, 2, 3]   # zapas czytany i posortowany


def test_determinizm(params, tmp_path):
    p1 = write_dashboard(params, REPO_ROOT, tmp_path / "a")
    p2 = write_dashboard(params, REPO_ROOT, tmp_path / "b")
    assert p1.read_text(encoding="utf-8") == p2.read_text(encoding="utf-8")
    json.loads(p1.read_text(encoding="utf-8"))  # poprawny JSON
