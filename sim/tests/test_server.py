"""Lokalne API silnika — kontrakt, na ktorym stoi aplikacja desktopowa.

Testy uderzaja w PRAWDZIWY serwer HTTP na petli zwrotnej. Plik parametrow
i rejestr statusow sa kopiowane do katalogu tymczasowego, zeby testy nie
dotykaly zrodla prawdy projektu.
"""
import json
import shutil
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from zorza_sim.server import build_server

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture
def api_base(tmp_path):
    """Wystartowany silnik na porcie efemerycznym; zwraca jego adres."""
    params_dir = tmp_path / "params"
    params_dir.mkdir()
    shutil.copy(REPO_ROOT / "params" / "zorza-mk1.yaml", params_dir / "zorza-mk1.yaml")
    shutil.copy(REPO_ROOT / "params" / "status.yaml", params_dir / "status.yaml")
    httpd = build_server(params_dir / "zorza-mk1.yaml", repo=REPO_ROOT, port=0)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()


@pytest.fixture
def api(api_base):
    base = api_base

    def call(method, route, payload=None):
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(
            base + route, data=data, method=method,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    return call


def test_health(api):
    code, body = api("GET", "/api/health")
    assert code == 200 and body["ok"] is True


def test_lista_parametrow_ma_statusy_i_licznik(api):
    code, body = api("GET", "/api/params")
    assert code == 200
    assert body["vehicle"] == "ZORZA-MK1"
    assert len(body["parameters"]) == 80
    assert body["counts"]["editable"] + body["counts"]["locked"] == 80
    assert body["counts"]["FROZEN"] >= 9


def test_wpisanie_wartosci_niezamrozonej(api):
    code, body = api("POST", "/api/params/set",
                     {"path": "oxidizer_tank.fill_mass_initial", "value": "1.54 kg"})
    assert code == 200
    wiersz = next(p for p in body["parameters"]
                  if p["path"] == "oxidizer_tank.fill_mass_initial")
    assert wiersz["value"] == "1.54 kg"
    assert wiersz["overridden"] is True
    assert wiersz["base_value"] == "2.4 kg"


def test_wpisanie_do_zamrozonej_odrzucone(api):
    code, body = api("POST", "/api/params/set",
                     {"path": "nozzle.throat_diameter", "value": "16 mm"})
    assert code == 409
    assert body["kind"] == "frozen"


def test_wpisanie_do_pochodnej_odrzucone(api):
    code, body = api("POST", "/api/params/set",
                     {"path": "grain.mass", "value": "0.5 kg"})
    assert code == 409


def test_zly_wymiar_odrzucony(api):
    code, body = api("POST", "/api/params/set",
                     {"path": "oxidizer_tank.fill_mass_initial", "value": "1.54 bar"})
    assert code == 400
    assert "wymiar" in body["error"].lower()


def test_nieznana_sciezka_odrzucona(api):
    code, body = api("POST", "/api/params/set",
                     {"path": "oxidizer_tank.nie_ma", "value": "1 kg"})
    assert code == 404


def test_kasowanie_nadpisania(api):
    api("POST", "/api/params/set",
        {"path": "oxidizer_tank.fill_mass_initial", "value": "1.54 kg"})
    code, body = api("POST", "/api/params/reset",
                     {"path": "oxidizer_tank.fill_mass_initial"})
    assert code == 200
    wiersz = next(p for p in body["parameters"]
                  if p["path"] == "oxidizer_tank.fill_mass_initial")
    assert wiersz["value"] == "2.4 kg"
    assert wiersz["overridden"] is False


def test_nadanie_statusu_wymaga_powodu(api):
    code, _ = api("POST", "/api/params/status",
                  {"path": "grain.length", "status": "CONFIRMED", "reason": ""})
    assert code == 400


def test_nadanie_statusu_dziala(api):
    code, body = api("POST", "/api/params/status",
                     {"path": "grain.length", "status": "CONFIRMED",
                      "reason": "zmierzone na ENG-A"})
    assert code == 200
    wiersz = next(p for p in body["parameters"] if p["path"] == "grain.length")
    assert wiersz["status"] == "CONFIRMED"
    assert wiersz["reason"] == "zmierzone na ENG-A"


def test_odmrozenie_wymaga_jawnej_zgody(api):
    code, body = api("POST", "/api/params/status",
                     {"path": "nozzle.throat_diameter", "status": "PROPOSED",
                      "reason": "nowa dysza"})
    assert code == 409
    code, body = api("POST", "/api/params/status",
                     {"path": "nozzle.throat_diameter", "status": "PROPOSED",
                      "reason": "zamowiona druga dysza", "unfreeze": True})
    assert code == 200
    wiersz = next(p for p in body["parameters"] if p["path"] == "nozzle.throat_diameter")
    assert wiersz["editable"] is True


def test_po_odmrozeniu_da_sie_wpisac_wartosc(api):
    api("POST", "/api/params/status",
        {"path": "nozzle.throat_diameter", "status": "PROPOSED",
         "reason": "druga dysza w obrobce", "unfreeze": True})
    code, body = api("POST", "/api/params/set",
                     {"path": "nozzle.throat_diameter", "value": "16 mm"})
    assert code == 200
    wiersz = next(p for p in body["parameters"] if p["path"] == "nozzle.throat_diameter")
    assert wiersz["value"] == "16 mm"


@pytest.mark.parametrize("origin,oczekiwany", [
    ("http://localhost:5273", True),    # aplikacja desktopowa w trybie dev
    ("http://localhost:5173", True),    # landing w trybie dev
    ("http://127.0.0.1:4173", True),    # podglad builda
    ("http://localhost:60123", True),   # port efemeryczny powloki
    ("https://zorza.space", False),     # cokolwiek spoza petli zwrotnej
    ("http://evil.example", False),
])
def test_cors_przepuszcza_petle_zwrotna(api_base, origin, oczekiwany):
    """Regresja: przegladarka zglasza brak CORS jako 'TypeError: Failed to fetch',
    bez slowa o przyczynie — a kazdy nowy port dev to nowy origin."""
    import urllib.request

    req = urllib.request.Request(api_base + "/api/health", headers={"Origin": origin})
    with urllib.request.urlopen(req, timeout=10) as resp:
        naglowek = resp.headers.get("Access-Control-Allow-Origin")
    assert (naglowek == origin) is oczekiwany


def test_nieznana_trasa(api):
    code, _ = api("POST", "/api/nie-ma", {})
    assert code == 404


def test_reveal_poza_projektem_zabronione(api):
    code, body = api("POST", "/api/reveal", {"path": "/etc"})
    assert code == 403


def test_nadpisanie_zmienia_wynik_silnika(tmp_path):
    """Dowod, ze wpisana wartosc wchodzi do OBLICZEN, a nie tylko do interfejsu.

    Wariant (a) decyzji D-004 (tankowanie 1,54 kg zamiast 2,4 kg) ma wygasic
    alarm 'utleniacz nie przezywa paliwa'. Jesli nadpisanie omijaloby silnik,
    strazniki obu przebiegow bylyby identyczne.
    """
    from zorza_sim.mass.propellant_budget import compute
    from zorza_sim.server import Engine

    params_dir = tmp_path / "params"
    params_dir.mkdir()
    shutil.copy(REPO_ROOT / "params" / "zorza-mk1.yaml", params_dir / "zorza-mk1.yaml")
    shutil.copy(REPO_ROOT / "params" / "status.yaml", params_dir / "status.yaml")
    engine = Engine(params_dir / "zorza-mk1.yaml", repo=REPO_ROOT)

    nominal = compute(engine.params())
    engine.set_value("oxidizer_tank.fill_mass_initial", "1.54 kg")
    ograniczone = compute(engine.params())

    assert engine.params().tank.fill_mass_initial.to("kg").magnitude == pytest.approx(1.54)
    # 2,4 kg / 0,28 kg/s = 8,57 s podawania przy 5,5 s bezpiecznego okna -> ALARM
    assert nominal.nominal_ok is False
    assert nominal.t_supply_nominal.to("s").magnitude == pytest.approx(8.57, rel=0.01)
    # wariant (a) D-004: 1,54 kg -> 5,5 s -> alarm gasnie
    assert ograniczone.nominal_ok is True
    assert ograniczone.t_supply_nominal < nominal.t_supply_nominal
