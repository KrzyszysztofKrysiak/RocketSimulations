"""Zbiornik: stan poczatkowy i straznicy tankowania (liczby sesji 2026-08-08)."""
import pytest

from zorza_sim.feed import tank
from zorza_sim.units import Q_


def test_stan_poczatkowy_2_4_kg_20C(params):
    st = tank.initial_state(
        params.tank.volume, params.tank.fill_mass_initial, params.tank.temperature_initial)
    assert st.pressure.to("bar").magnitude == pytest.approx(50.53, rel=0.02)
    # udzial cieczy ~63% obj. (rownowagowy podzial faz przy gestej parze 158 kg/m3)
    assert 0.60 <= st.liquid_volume_fraction <= 0.66
    assert st.mass_liquid.magnitude + st.mass_vapor.magnitude == pytest.approx(2.4, abs=1e-6)


def test_hydrauliczne_zapelnienie_2_4_kg():
    # analiza: ~35.8 degC dla 2.4 kg w 4.35 l
    t_full = tank.hydraulic_full_temperature(Q_(4.35, "L"), Q_(2.4, "kg"))
    assert 34.0 <= t_full.magnitude <= 36.0


def test_hydrauliczne_zapelnienie_2_6_kg_nizej():
    # analiza: 34.8 degC dla 2.6 kg — wiecej masy = pelny wczesniej
    t_26 = tank.hydraulic_full_temperature(Q_(4.35, "L"), Q_(2.6, "kg"))
    t_24 = tank.hydraulic_full_temperature(Q_(4.35, "L"), Q_(2.4, "kg"))
    assert t_26.magnitude < t_24.magnitude
    assert 33.5 <= t_26.magnitude <= 35.5


def test_asercja_stanowiska(params):
    """p_izochora(max_pad_temperature=30C) < MEOP 85 bar."""
    check = tank.pad_pressure_check(
        params.tank.volume, params.tank.fill_mass_initial,
        params.tank.max_pad_temperature, params.tank.meop)
    assert check["ok"] is True
    assert check["p_at_max_pad"].magnitude == pytest.approx(63.08, rel=0.02)


def test_przepelnienie_rzuca():
    with pytest.raises(tank.OverfillError):
        tank.initial_state(Q_(4.35, "L"), Q_(4.2, "kg"), Q_(20, "degC"))
