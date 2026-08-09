"""Loader parametrow: jednostki obowiazkowe, wartosci zgodne z plikiem."""
import pytest
import yaml

from zorza_sim.params import Params
from zorza_sim.units import UnitError

from conftest import PARAMS_PATH


def test_laduje_plik_projektu(params):
    assert params.tank.volume.to("L").magnitude == pytest.approx(4.35)
    assert params.injector.holes_count == 7
    assert params.injector.hole_diameter.to("mm").magnitude == pytest.approx(1.40)
    assert params.pc_design.to("bar").magnitude == pytest.approx(35.0)


def test_odrzuca_gola_liczbe():
    data = yaml.safe_load(PARAMS_PATH.read_text(encoding="utf-8"))
    data["oxidizer_tank"]["volume"] = 4.35  # bez jednostki
    with pytest.raises(UnitError):
        Params.from_dict(data)


def test_odrzuca_zly_wymiar():
    data = yaml.safe_load(PARAMS_PATH.read_text(encoding="utf-8"))
    data["oxidizer_tank"]["volume"] = "4.35 kg"
    with pytest.raises(UnitError):
        Params.from_dict(data)


def test_bezwymiarowe_musza_byc_stringami():
    data = yaml.safe_load(PARAMS_PATH.read_text(encoding="utf-8"))
    data["injector"]["dyer_area_correction"] = 1.15  # golo -> blad konwencji
    with pytest.raises(UnitError):
        Params.from_dict(data)
