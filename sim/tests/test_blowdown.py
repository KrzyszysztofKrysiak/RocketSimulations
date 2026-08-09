"""Blowdown rownowagowy: zachowanie fizyczne (ilosciowa walidacja W-C — A-WC).

Liczby kontrolne z audytu RocketSimulations (przeliczenie weryfikatora):
przy oproznianiu z 20 C odparowuje ~0,25 frakcji masy, a dT calkowite to
okolo -10..-16 K — NIE -65 K (ich blad 7,2x).
"""
import pytest

from zorza_sim.feed.blowdown import initial_blowdown_state, step
from zorza_sim.units import Q_


def _drain(fill_kg=2.4, mdot=0.28, dt=0.05, t20=True):
    st = initial_blowdown_state(Q_(4.35, "L"), Q_(fill_kg, "kg"), Q_(20, "degC"))
    hist = [st]
    while st.m_liquid_kg > 0.05:
        st = step(st, mdot * dt)
        hist.append(st)
    return hist


def test_chlodzenie_w_pasmie_fizyki():
    hist = _drain()
    dT = hist[-1].t_k - hist[0].t_k
    assert -18.0 <= dT <= -6.0, f"dT={dT:.1f} K (blad RS dawal -65 K)"


def test_cisnienie_monotonicznie_spada():
    hist = _drain()
    ps = [h.p_pa for h in hist]
    assert all(a >= b - 1.0 for a, b in zip(ps, ps[1:]))
    assert ps[0] == pytest.approx(50.53e5, rel=0.02)


def test_frakcja_odparowana_chwilowa_i_calkowa():
    """Fizyka odparowania w dwoch skalach:
    - CHWILOWO (pierwszy krok, 20 C): dm_evap/dm_out ~ rho_v/rho_l ~ 0,20
      (para musi wypelnic objetosc po cieczy);
    - CALKOWO po pelnym oproznieniu frakcja jest NIZSZA (0,05-0,20), bo
      spadek T rozpreza istniejaca gesta pare (158 kg/m3 przy 20 C), ktora
      sama wypelnia czesc ullage — to wlasnie roznica, ktorej nie mial
      zepsuty bilans RocketSimulations."""
    st0 = initial_blowdown_state(Q_(4.35, "L"), Q_(2.4, "kg"), Q_(20, "degC"))
    dm = 0.05
    st1 = step(st0, dm)
    evap_1 = (st0.m_liquid_kg - st1.m_liquid_kg) - dm
    assert 0.10 <= evap_1 / dm <= 0.35, f"chwilowa frakcja {evap_1/dm:.2f}"

    hist = _drain()
    m_out = hist[0].m_kg - hist[-1].m_kg
    m_liq_drop = hist[0].m_liquid_kg - hist[-1].m_liquid_kg
    frac = (m_liq_drop - m_out) / m_out
    assert 0.04 <= frac <= 0.20, f"calkowa frakcja odparowana {frac:.2f}"


def test_bilans_masy_scisly():
    st = initial_blowdown_state(Q_(4.35, "L"), Q_(2.4, "kg"), Q_(20, "degC"))
    st2 = step(st, 0.5)
    assert st2.m_kg == pytest.approx(st.m_kg - 0.5, abs=1e-9)
