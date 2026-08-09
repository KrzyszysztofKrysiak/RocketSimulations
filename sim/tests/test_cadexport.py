"""Eksport kompletu CAD (przycisk 'wszystkie rysunki' w aplikacji).

Testy sprawdzaja, ze pliki nie tylko POWSTAJA, ale maja naglowki swoich
formatow i ze manifest wymienia to, czego NIE wyeksportowano.
"""
from pathlib import Path

import pytest

from zorza_sim import cadexport

REPO_ROOT = Path(__file__).resolve().parents[2]

pytest.importorskip("cadquery", reason="CadQuery jest zaleznoscia opcjonalna toru CAD")


@pytest.fixture(scope="module")
def wynik(tmp_path_factory, params):
    out = tmp_path_factory.mktemp("cad")
    return cadexport.export_all(params, out, repo=REPO_ROOT)


def test_powstaly_wszystkie_czesci_i_formaty(wynik):
    pary = {(f["id"], f["format"]) for f in wynik["files"]}
    for bom_id in cadexport.MODELS:
        for fmt in cadexport.FORMATS:
            assert (bom_id, fmt) in pary, f"brak {bom_id}.{fmt}"


def test_step_jest_step_em(wynik):
    for f in wynik["files"]:
        if f["format"] == "step":
            assert Path(f["path"]).read_text(errors="ignore").startswith("ISO-10303-21")


def test_stl_i_dxf_maja_swoje_naglowki(wynik):
    for f in wynik["files"]:
        head = Path(f["path"]).read_bytes()[:200]
        if f["format"] == "dxf":
            assert b"SECTION" in head
        if f["format"] == "stl":
            assert head[:5] in (b"solid",) or len(head) > 80  # ascii albo binarny


def test_kazdy_plik_ma_sume_kontrolna_i_rozmiar(wynik):
    for f in wynik["files"]:
        assert len(f["sha256"]) == 64
        assert f["bytes"] > 0


def test_manifest_wymienia_pominiete_pozycje_bom(wynik):
    """Cichy brak pliku wygladalby jak komplet — pominiete musza byc jawne."""
    assert wynik["skipped"], "BOM ma pozycje bez modelu; lista nie moze byc pusta"
    assert any(s.startswith("3110") for s in wynik["skipped"])  # zbiornik nie ma modelu


def test_manifest_zapisuje_parametry_geometrii(wynik):
    import json

    manifest = json.loads(Path(wynik["manifest"]).read_text(encoding="utf-8"))
    assert manifest["geometry_inputs"]["nozzle.throat_diameter"] == "13 mm"
    assert manifest["files"]


def test_zaden_eksport_nie_padl(wynik):
    assert wynik["failures"] == [], f"nieudane eksporty: {wynik['failures']}"


def test_nieznany_format_odrzucony(params, tmp_path):
    with pytest.raises(ValueError):
        cadexport.export_all(params, tmp_path, formats=["obj"], repo=REPO_ROOT)


def test_eksport_uwzglednia_nadpisania(params, tmp_path):
    """Zmiana liczby otworow ma zmienic plyte — inaczej CAD klamie wzgledem modelu."""
    from zorza_sim.params import Params, default_status_path

    zmienione = Params.load(
        REPO_ROOT / "params" / "zorza-mk1.yaml",
        overrides={"injector.holes.count": 9},
        status_path=default_status_path(REPO_ROOT / "params" / "zorza-mk1.yaml"),
    )
    a = cadexport.export_all(params, tmp_path / "a", formats=["step"], repo=REPO_ROOT)
    b = cadexport.export_all(zmienione, tmp_path / "b", formats=["step"], repo=REPO_ROOT)
    sha = {f["id"]: f["sha256"] for f in a["files"]}
    sha_b = {f["id"]: f["sha256"] for f in b["files"]}
    assert sha["3220"] != sha_b["3220"], "plyta wtryskiwacza nie zareagowala na zmiane parametru"
