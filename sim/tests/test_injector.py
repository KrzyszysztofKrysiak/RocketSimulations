"""Wtryskiwacz: testy (a)-(c) Fazy 1 planu (wersja E).

(a) geometria 7 x 1.40 mm = 10.78 mm2;
(b) pole z budzetu cisnien (wejscie = p PRZED wtryskiwaczem po stratach linii,
    nie cisnienie zbiornika) — SPI 8.7-9.9 mm2, Dyer 10.0-11.6 mm2, a wybrane
    10.78 mm2 lezy w pasmie SPI..Dyer;
(c) kierunek fizyki Dyera: mdot_Dyer ~ 0.85-0.88 x mdot_SPI przy tym samym polu,
    area(Dyer) = 1.15 x area(SPI); HEM w Fazie 2 -> jawny NotImplementedError.
"""
import pytest

from zorza_sim.feed.injector import area_for_mdot, design_point, mdot_through
from zorza_sim.props import n2o
from zorza_sim.units import Q_


def test_a_geometria(params):
    assert params.injector.total_area.to("mm^2").magnitude == pytest.approx(10.78, abs=0.02)


def test_b_pole_z_budzetu_cisnien(params):
    dp = design_point(params, mode="vapak")
    # budzet: ~50.5 -> linia ~0.8 -> ~49.7 przed wtryskiem -> Pc 35
    assert 13.5 <= dp.dp_injector.magnitude <= 15.5
    assert dp.stability_ratio >= 0.15  # asercja stabilnosci (plan 5.2)
    for cd, a in dp.area_spi.items():
        assert 8.7 <= a.magnitude <= 9.9, f"SPI Cd={cd}: {a}"
    for cd, a in dp.area_dyer.items():
        assert 10.0 <= a.magnitude <= 11.6, f"Dyer Cd={cd}: {a}"
    assert dp.chosen_ok, "wybrane 7x1.40 poza pasmem SPI..Dyer"


def test_c_kierunek_dyera(params):
    t0 = params.tank.temperature_initial
    rho = n2o.rho_liquid(t0)
    p_up, p_down = Q_(49.7, "bar"), Q_(35.0, "bar")
    corr = params.injector.dyer_area_correction
    a = params.injector.total_area
    m_spi = mdot_through(a, p_up, p_down, rho, 0.65, "spi", corr)
    m_dyer = mdot_through(a, p_up, p_down, rho, 0.65, "dyer", corr)
    ratio = (m_dyer / m_spi).to("dimensionless").magnitude
    assert 0.85 <= ratio <= 0.88

    a_spi = area_for_mdot(m_spi, p_up, p_down, rho, 0.65, "spi", corr)
    a_dyer = area_for_mdot(m_spi, p_up, p_down, rho, 0.65, "dyer", corr)
    assert (a_dyer / a_spi).to("dimensionless").magnitude == pytest.approx(corr, rel=1e-9)


def test_odwrotnosc_area_mdot(params):
    t0 = params.tank.temperature_initial
    rho = n2o.rho_liquid(t0)
    corr = params.injector.dyer_area_correction
    m = params.injector.mdot_ox_design
    a = area_for_mdot(m, Q_(49.7, "bar"), Q_(35, "bar"), rho, 0.62, "dyer", corr)
    m_back = mdot_through(a, Q_(49.7, "bar"), Q_(35, "bar"), rho, 0.62, "dyer", corr)
    assert (m_back / m).to("dimensionless").magnitude == pytest.approx(1.0, rel=1e-9)


def test_d_kierunek_modeli_dwufazowych(params):
    """Plan, Faza 1 pkt (d) zrealizowany w Fazie 2: mdot_HEM < mdot_NHNE < mdot_SPI
    dla wlotu nasyconego (vapak)."""
    from zorza_sim.feed.injector import mdot_hem, mdot_nhne

    a = params.injector.total_area
    t0 = params.tank.temperature_initial
    rho = n2o.rho_liquid(t0)
    p_up, p_down = Q_(50.4, "bar"), Q_(35.0, "bar")  # tuz pod p_sat(20C)=50.53
    m_spi = mdot_through(a, p_up, p_down, rho, 0.62, "spi", 1.15)
    m_hem = mdot_hem(a, t0, p_up, p_down, 0.62)
    m_nhne = mdot_nhne(a, t0, p_up, p_down, 0.62)
    assert m_hem.magnitude < m_nhne.magnitude < m_spi.magnitude
    # NHNE ~ srednia SPI/HEM przy k=1 (wlot nasycony)
    assert m_nhne.magnitude == pytest.approx(
        0.5 * (m_spi.magnitude + m_hem.magnitude), rel=0.05)
    # skala strat dwufazowych w rozsadnym pasmie
    assert 0.35 <= m_hem.magnitude / m_spi.magnitude <= 0.95
