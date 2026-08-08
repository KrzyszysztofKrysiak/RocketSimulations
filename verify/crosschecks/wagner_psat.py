"""Niezalezny cross-check p_sat N2O: rownanie Wagnera (czysty Python, bez CoolProp).

Pochodzenie: RocketSimulations core/blowdown.py:33-56 (audyt krzyzowy
2026-08-08, werdykt PORTUJ — jedyny fragment ich fizyki N2O, ktory przezyl
weryfikacje: blad <=0,07% wobec CoolProp/NIST w zakresie 0-35 degC).
Fit Wagnera do danych NIST; punkt krytyczny 309,57 K / 72,45 bar.
"""
from __future__ import annotations

import math

T_CRIT_K = 309.57
P_CRIT_PA = 7.245e6
_A1, _A2, _A3, _A4 = -6.71893, 1.35966, -1.3779, -4.051


def p_sat_wagner_pa(t_kelvin: float) -> float:
    """Cisnienie nasycenia N2O [Pa]; wazne 185-309 K."""
    if not (185.0 <= t_kelvin <= T_CRIT_K):
        raise ValueError(f"T={t_kelvin} K poza zakresem fitu Wagnera [185, {T_CRIT_K}]")
    t = 1.0 - t_kelvin / T_CRIT_K
    ln_pr = (_A1 * t + _A2 * t**1.5 + _A3 * t**2.5 + _A4 * t**5) / (t_kelvin / T_CRIT_K)
    return P_CRIT_PA * math.exp(ln_pr)
