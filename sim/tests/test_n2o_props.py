"""Wlasciwosci N2O vs wartosci odniesienia.

Odniesienie: CoolProp (EOS Lemmon-Span 2006); niezalezne potwierdzenie NIST
WebBook rozpisane w verify/crosschecks/psat.md. Pasma tolerancji: p_sat +-2%,
gestosci +-1.5% wzgledem wartosci z tabeli odniesienia sesji 2026-08-08.
"""
import pytest

from zorza_sim.props import n2o
from zorza_sim.props.n2o import OutOfValidityRange
from zorza_sim.units import Q_

# (T [degC], p_sat [bar], rho_l [kg/m3]) — sesja 2026-08-08, CoolProp/NIST
REFERENCE = [
    (0.0, 31.22, 907.1),
    (10.0, 40.01, 852.2),
    (20.0, 50.53, 785.1),
    (30.0, 63.08, 688.1),
]


@pytest.mark.parametrize("tc,psat_bar,rho_l", REFERENCE)
def test_nasycenie(tc, psat_bar, rho_l):
    t = Q_(tc, "degC")
    assert n2o.p_sat(t).to("bar").magnitude == pytest.approx(psat_bar, rel=0.02)
    assert n2o.rho_liquid(t).to("kg/m^3").magnitude == pytest.approx(rho_l, rel=0.015)


def test_gestosc_pary_20C():
    # gesta para blisko punktu krytycznego — wartosc odniesienia 158 kg/m3
    assert n2o.rho_vapor(Q_(20, "degC")).magnitude == pytest.approx(158.0, rel=0.02)


def test_lepkosc_szerokie_pasmo_do_potwierdzenia_zrodlem():
    # A-VISC w verify/assumptions.yaml: tabela robocza, pasmo szerokie
    mu20 = n2o.viscosity_liquid(Q_(20, "degC")).to("mPa*s").magnitude
    assert 0.05 <= mu20 <= 0.08
    # monotonicznie malejaca z temperatura
    mus = [n2o.viscosity_liquid(Q_(t, "degC")).magnitude for t in (0, 10, 20, 30)]
    assert all(a > b for a, b in zip(mus, mus[1:]))


def test_poza_zakresem_jawny_wyjatek():
    with pytest.raises(OutOfValidityRange):
        n2o.p_sat(Q_(-5, "degC"))
    with pytest.raises(OutOfValidityRange):
        n2o.p_sat(Q_(40, "degC"))


def test_izochora_tankowania():
    """Crosscheck 'izochora' (plan 5.1): 2.4 kg / 4.35 l = 552 kg/m3 > rho_kryt,
    wiec po hydraulicznym zapelnieniu cisnienie ucieka; przy 30 degC wciaz
    dwufazowo -> p = p_sat(30) ~ 63 bar < MEOP 85."""
    rho_bulk = Q_(2.4, "kg") / Q_(4.35, "L")
    p30 = n2o.pressure_isochoric(Q_(30, "degC"), rho_bulk).to("bar").magnitude
    assert p30 == pytest.approx(63.08, rel=0.02)
    p36 = n2o.pressure_isochoric(Q_(36, "degC"), rho_bulk).to("bar").magnitude
    assert p36 > p30
