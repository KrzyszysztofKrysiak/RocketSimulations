"""Budzet propelantow: nominal LAMIE asercje D-004; trojwybor liczy wyjscia."""
import pytest

from zorza_sim.mass.propellant_budget import compute
from zorza_sim.units import Q_


def test_nominal_nie_przechodzi(params):
    b = compute(params)
    assert b.nominal_ok is False, "2,4 kg przy 0,28 kg/s NIE miesci sie w 6 s paliwa"
    assert b.t_supply_nominal.magnitude == pytest.approx(2.4 / 0.28, rel=1e-6)


def test_wariant_a_mniejsze_tankowanie(params):
    b = compute(params)
    assert b.a_max_fill.to("kg").magnitude == pytest.approx(0.28 * 5.5, rel=1e-6)
    # zalecenie analizy: ~1,5-1,6 kg
    assert 1.4 <= b.a_max_fill.magnitude <= 1.7


def test_wariant_b_grubszy_web_to_zmiana_architektury(params):
    b = compute(params)
    assert b.b_required_web.magnitude > 14.0  # web musi urosnac
    assert b.b_implied_chamber_id.magnitude > 57.0  # nie miesci sie w ID57 (!)


def test_wariant_c_czas_zamkniecia(params):
    b = compute(params)
    assert b.c_valve_close_time.to("s").magnitude == pytest.approx(5.5, rel=1e-6)
