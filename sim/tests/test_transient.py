"""Wezel ODE silnika: przebiegi na obwiedni regresji + straznik D-004.

Krzywa F(t) jest WSTEPNA (A-WC, A-REG otwarte) — testy trzyma ja w pasmach
fizyki sesji, nie przybijaja co do niutona.
"""
import sys
from pathlib import Path

import pytest

from zorza_sim.ballistics.engine_transient import run_transient
from zorza_sim.ballistics.nozzle import thrust_coefficient
from zorza_sim.ballistics.regression import envelope_laws
from zorza_sim.units import Q_


@pytest.fixture(scope="module")
def laws(params):
    grain = params.raw["grain"]
    from zorza_sim.units import parse_qty
    r0 = parse_qty(grain["id_initial"], "[length]") / 2
    r_out = parse_qty(grain["od"], "[length]") / 2
    return envelope_laws(r0, r_out, params.injector.mdot_ox_design)


@pytest.fixture(scope="module")
def wynik_fast(params, laws):
    return run_transient(params, laws[0], dt=0.05)


def test_kalibracja_obwiedni(params, laws):
    fast, slow = laws
    assert fast.n == 0.62 and slow.n == 0.50
    assert fast.a > 0 and slow.a > 0


def test_nominal_wyzwala_straznika_d004(wynik_fast):
    """2,4 kg N2O + web 14 mm na szybkiej krawedzi: paliwo konczy sie pierwsze,
    zostaje ciekly N2O -> FLAGA KRYTYCZNA musi byc podniesiona."""
    assert wynik_fast.stop_reason.startswith("web wypalony")
    assert wynik_fast.oxidizer_outlives_fuel is True
    assert wynik_fast.ox_liquid_left_kg > 0.3
    assert any("KRYTYCZNE" in w for w in wynik_fast.warnings)


def test_punkt_startowy_w_pasmach_sesji(wynik_fast):
    assert 25.0 <= wynik_fast.pc_bar[2] <= 42.0
    assert 450.0 <= wynik_fast.thrust_n[2] <= 800.0
    assert wynik_fast.p_tank_bar[0] == pytest.approx(50.53, rel=0.02)


def test_profil_blowdown_maleje(wynik_fast):
    """Vapak: ciag i cisnienie zbiornika opadaja z czasem (profil malejacy)."""
    n = len(wynik_fast.t)
    assert wynik_fast.p_tank_bar[n - 1] < wynik_fast.p_tank_bar[0] - 1.0
    assert wynik_fast.thrust_n[n - 1] < wynik_fast.thrust_n[2]


def test_zalecane_tankowanie_gasi_flage(params, laws):
    """Fill z trojwyboru (a) ~1,54 kg: utleniacz konczy sie przed paliwem."""
    import yaml

    from zorza_sim.params import Params

    from conftest import PARAMS_PATH
    data = yaml.safe_load(PARAMS_PATH.read_text(encoding="utf-8"))
    data["oxidizer_tank"]["fill_mass_initial"] = "1.54 kg"
    p2 = Params.from_dict(data)
    res = run_transient(p2, laws[0], dt=0.05)
    assert res.oxidizer_outlives_fuel is False
    assert res.impulse_ns > 1500.0


def test_dryf_cf_wzgledem_toru_verify(params):
    """Dysza w sim/ i w verify/ musza sie zgadzac (dwa niezalezne wpisy kodu)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "verify" / "crosschecks"))
    import nozzle_isentropic as vz

    for gamma in (1.20, 1.25, 1.30):
        cf_sim = thrust_coefficient(Q_(35, "bar"), gamma, 6.05, Q_(101.325, "kPa"), 0.9871)
        f_ver = vz.thrust_n(35e5, 0.013, 6.05, gamma, lam=0.9871)
        import math
        cf_ver = f_ver / (35e5 * math.pi / 4 * 0.013**2)
        assert cf_sim == pytest.approx(cf_ver, rel=1e-6)
