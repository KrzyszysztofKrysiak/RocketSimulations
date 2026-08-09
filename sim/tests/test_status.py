"""Rejestr statusow parametrow i nadpisania wartosci.

Zasada: kazda wielkosc w params/zorza-mk1.yaml ma jawny status. Wielkosci
ZAMROZONE (sprzet wykonany) i POCHODNE (liczy silnik) sa nieedytowalne —
proba nadpisania jest bledem, nie cichym pominieciem.
"""
from pathlib import Path

import pytest

from zorza_sim.params import Params
from zorza_sim.status import (
    LOCKED,
    FrozenParameterError,
    Status,
    StatusRegistry,
    UnknownParameterError,
    apply_overrides,
    flatten,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
PARAMS_PATH = REPO_ROOT / "params" / "zorza-mk1.yaml"
STATUS_PATH = REPO_ROOT / "params" / "status.yaml"


@pytest.fixture
def registry():
    return StatusRegistry.load(STATUS_PATH)


@pytest.fixture
def raw(params):
    return params.raw


# --- zapadka na klase: nowy parametr bez statusu ma byc czerwony ---------------


def test_kazdy_parametr_ma_status(registry, raw):
    brakujace = registry.missing(flatten(raw))
    assert brakujace == [], f"parametry bez statusu: {brakujace}"


def test_rejestr_nie_ma_martwych_wpisow(registry, raw):
    martwe = registry.stale(flatten(raw))
    assert martwe == [], f"wpisy statusu bez parametru w YAML: {martwe}"


def test_kazdy_status_jest_z_taksonomii(registry):
    for entry in registry.entries():
        assert isinstance(entry.status, Status)


# --- zamrozenia -----------------------------------------------------------------


def test_dysza_jest_zamrozona(registry):
    for pole in ("throat_diameter", "exit_diameter", "inlet_diameter"):
        assert registry.get(f"nozzle.{pole}").status is Status.FROZEN
        assert registry.editable(f"nozzle.{pole}") is False


def test_rura_komory_i_platowiec_zamrozone(registry):
    for path in ("chamber.case.id", "chamber.case.od", "vehicle.od", "vehicle.body_id"):
        assert registry.get(path).status is Status.FROZEN


def test_pochodne_sa_nieedytowalne(registry):
    for path in ("oxidizer_tank.pressure_reference", "grain.mass",
                 "grain.regression.gox_initial_reference"):
        assert registry.get(path).status is Status.DERIVED
        assert registry.editable(path) is False


def test_zamrozone_i_pochodne_to_jedyne_zablokowane(registry):
    assert LOCKED == {Status.FROZEN, Status.DERIVED}


def test_nadpisanie_zamrozonej_rzuca(registry, raw):
    with pytest.raises(FrozenParameterError) as exc:
        apply_overrides(raw, {"nozzle.throat_diameter": "16 mm"}, registry)
    assert "nozzle.throat_diameter" in str(exc.value)


def test_nadpisanie_pochodnej_rzuca(registry, raw):
    with pytest.raises(FrozenParameterError):
        apply_overrides(raw, {"oxidizer_tank.pressure_reference": "60 bar"}, registry)


# --- nadpisania wartosci niezamrozonych -----------------------------------------


def test_nadpisanie_niezamrozonej_wchodzi_do_modelu(registry, raw):
    nowe = apply_overrides(raw, {"oxidizer_tank.fill_mass_initial": "1.54 kg"}, registry)
    assert nowe["oxidizer_tank"]["fill_mass_initial"] == "1.54 kg"
    p = Params.from_dict(nowe)
    assert p.tank.fill_mass_initial.to("kg").magnitude == pytest.approx(1.54)


def test_nadpisanie_nie_mutuje_zrodla(registry, raw):
    przed = raw["oxidizer_tank"]["fill_mass_initial"]
    apply_overrides(raw, {"oxidizer_tank.fill_mass_initial": "1.54 kg"}, registry)
    assert raw["oxidizer_tank"]["fill_mass_initial"] == przed


def test_nadpisanie_musi_zachowac_wymiar(registry, raw):
    with pytest.raises(ValueError) as exc:
        apply_overrides(raw, {"oxidizer_tank.fill_mass_initial": "1.54 bar"}, registry)
    assert "wymiar" in str(exc.value).lower()


def test_nadpisanie_bez_jednostki_odrzucone(registry, raw):
    with pytest.raises(ValueError):
        apply_overrides(raw, {"oxidizer_tank.fill_mass_initial": 1.54}, registry)


def test_nadpisanie_nieznanej_sciezki_rzuca(registry, raw):
    with pytest.raises(UnknownParameterError):
        apply_overrides(raw, {"oxidizer_tank.nie_ma_takiego": "1 kg"}, registry)


def test_wartosc_nieznana_null_da_sie_uzupelnic(registry, raw):
    """a i n prawa regresji sa UNKNOWN (null) — inzynier ma je moc wpisac."""
    assert registry.get("grain.regression.a").status is Status.UNKNOWN
    nowe = apply_overrides(raw, {"grain.regression.a": "0.155e-3"}, registry)
    assert nowe["grain"]["regression"]["a"] == "0.155e-3"


# --- nadawanie statusow ---------------------------------------------------------


def test_zmiana_statusu_wymaga_powodu(registry):
    with pytest.raises(ValueError):
        registry.set_status("grain.length", Status.CONFIRMED, reason="")


def test_zmiana_statusu_niezamrozonego_dziala(registry):
    registry.set_status("grain.length", Status.CONFIRMED, reason="proba statyczna ENG-A")
    assert registry.get("grain.length").status is Status.CONFIRMED
    assert registry.get("grain.length").reason == "proba statyczna ENG-A"


def test_zamrozenie_parametru_jest_dozwolone(registry):
    registry.set_status("grain.od", Status.FROZEN, reason="ziarno odlane")
    assert registry.editable("grain.od") is False


def test_odmrozenie_wymaga_jawnej_zgody(registry):
    with pytest.raises(FrozenParameterError) as exc:
        registry.set_status("nozzle.throat_diameter", Status.PROPOSED, reason="nowa dysza")
    assert "unfreeze" in str(exc.value)
    registry.set_status(
        "nozzle.throat_diameter", Status.PROPOSED, reason="zamowiona druga dysza",
        unfreeze=True)
    assert registry.get("nozzle.throat_diameter").status is Status.PROPOSED


def test_zmiana_statusu_zostawia_slad(registry):
    registry.set_status("grain.length", Status.CONFIRMED, reason="proba statyczna ENG-A")
    wpisy = registry.history()
    assert wpisy[-1]["path"] == "grain.length"
    assert wpisy[-1]["to"] == "CONFIRMED"
    assert wpisy[-1]["from"] == "PROPOSED"
    assert wpisy[-1]["reason"] == "proba statyczna ENG-A"


def test_nieznany_status_odrzucony(registry):
    with pytest.raises(ValueError):
        registry.set_status("grain.length", "MOZE_BYC", reason="cokolwiek")


# --- widok dla aplikacji --------------------------------------------------------


def test_widok_aplikacji_ma_wartosc_status_i_blokade(registry, raw):
    widok = registry.as_view(raw)
    po_sciezce = {w["path"]: w for w in widok}
    assert po_sciezce["nozzle.throat_diameter"]["editable"] is False
    assert po_sciezce["nozzle.throat_diameter"]["value"] == "13 mm"
    assert po_sciezce["oxidizer_tank.fill_mass_initial"]["editable"] is True
    assert po_sciezce["oxidizer_tank.fill_mass_initial"]["section"] == "oxidizer_tank"
    assert len(widok) == len(flatten(raw))


def test_widok_zawiera_liczbe_i_jednostke_osobno(registry, raw):
    widok = {w["path"]: w for w in registry.as_view(raw)}
    w = widok["chamber.pc_design"]
    assert w["magnitude"] == pytest.approx(35.0)
    assert w["unit"] == "bar"


def test_widok_oznacza_wielkosci_bez_wartosci(registry, raw):
    widok = {w["path"]: w for w in registry.as_view(raw)}
    assert widok["grain.regression.a"]["value"] is None
