"""Rownowagowy blowdown zbiornika samopreznego N2O (Faza 2).

Model klasy Whitmore-Chandler: zbiornik o stalej objetosci, stan dwufazowy
w rownowadze; wyplyw CIECZY nasyconej. Bilansujemy MASE i ENERGIE WEWNETRZNA:
po odjeciu dm o entalpii cieczy h_l(T) szukamy bisekcja nowej temperatury,
przy ktorej stan (m, V, U) jest spojny dwufazowo. Chlodzi TYLKO odparowanie
frakcji uzupelniajacej przestrzen parowa (~0,25 masy przy 20 C) — nie cala
masa wyplywajaca (blad RocketSimulations chlodzacy 7,2x za szybko, audyt §3).

Walidacja ilosciowa vs krzywa Whitmore-Chandler (JPP 2011): czeka na dane
z research (A-WC); do tego czasu testy trzymaja zachowanie fizyczne
(monotoniczny spadek p i T, zachowanie masy/energii, frakcja odparowana,
dT calkowite w pasmie -18..-8 K przy pelnym oprozn. z 20 C).
"""
from __future__ import annotations

from dataclasses import dataclass

import CoolProp.CoolProp as CP

from ..units import Q_, si

FLUID = "N2O"


@dataclass
class BlowdownState:
    t_k: float          # temperatura [K]
    m_kg: float         # masa calkowita [kg]
    u_j: float          # energia wewnetrzna calkowita [J]
    v_m3: float         # objetosc zbiornika [m3] (stala)

    @property
    def quality(self) -> float:
        v = self.v_m3 / self.m_kg
        vl = 1.0 / CP.PropsSI("D", "T", self.t_k, "Q", 0, FLUID)
        vv = 1.0 / CP.PropsSI("D", "T", self.t_k, "Q", 1, FLUID)
        return max(0.0, min(1.0, (v - vl) / (vv - vl)))

    @property
    def m_liquid_kg(self) -> float:
        return self.m_kg * (1.0 - self.quality)

    @property
    def p_pa(self) -> float:
        return CP.PropsSI("P", "T", self.t_k, "Q", 0, FLUID)


def initial_blowdown_state(volume: Q_, fill_mass: Q_, temperature: Q_) -> BlowdownState:
    t = temperature.to("K").magnitude
    m = si(fill_mass)
    v = si(volume)
    vl = 1.0 / CP.PropsSI("D", "T", t, "Q", 0, FLUID)
    vv = 1.0 / CP.PropsSI("D", "T", t, "Q", 1, FLUID)
    x = ((v / m) - vl) / (vv - vl)
    if not (0.0 <= x < 1.0):
        raise ValueError("stan poczatkowy poza obszarem dwufazowym")
    ul = CP.PropsSI("U", "T", t, "Q", 0, FLUID)
    uv = CP.PropsSI("U", "T", t, "Q", 1, FLUID)
    return BlowdownState(t_k=t, m_kg=m, u_j=m * (ul + x * (uv - ul)), v_m3=v)


def _u_two_phase(t_k: float, m_kg: float, v_m3: float) -> float | None:
    """U(m,V,T) w rownowadze dwufazowej; None gdy stan nie jest dwufazowy."""
    vl = 1.0 / CP.PropsSI("D", "T", t_k, "Q", 0, FLUID)
    vv = 1.0 / CP.PropsSI("D", "T", t_k, "Q", 1, FLUID)
    x = ((v_m3 / m_kg) - vl) / (vv - vl)
    if not (0.0 <= x <= 1.0):
        return None
    ul = CP.PropsSI("U", "T", t_k, "Q", 0, FLUID)
    uv = CP.PropsSI("U", "T", t_k, "Q", 1, FLUID)
    return m_kg * (ul + x * (uv - ul))


def step(state: BlowdownState, dm_out_kg: float) -> BlowdownState:
    """Wyplyw dm cieczy nasyconej + powrot do rownowagi (bisekcja po T)."""
    if dm_out_kg <= 0:
        return state
    h_l = CP.PropsSI("H", "T", state.t_k, "Q", 0, FLUID)
    m_new = state.m_kg - dm_out_kg
    if m_new <= 1e-6:
        raise ValueError("zbiornik pusty")
    u_new = state.u_j - dm_out_kg * h_l
    lo, hi = max(182.4, state.t_k - 15.0), state.t_k + 0.5
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        u_mid = _u_two_phase(mid, m_new, state.v_m3)
        if u_mid is None or u_mid > u_new:
            hi = mid
        else:
            lo = mid
    return BlowdownState(t_k=0.5 * (lo + hi), m_kg=m_new, u_j=u_new, v_m3=state.v_m3)
