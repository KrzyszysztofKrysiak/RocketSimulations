"""Dysza (tor prawdy, Faza 2): izentropa 1D z lambda na czlonie pedu.

Rownolegly, NIEZALEZNY cross-check zyje w verify/crosschecks/nozzle_isentropic.py
(bez importu zorza_sim) — obie implementacje musza sie zgadzac w tescie
sim/tests/test_transient.py (dryf = czerwony test).
"""
from __future__ import annotations

import math

from ..units import Q_, si


def mach_from_eps(eps: float, gamma: float) -> float:
    def area_ratio(m: float) -> float:
        g = gamma
        return (1.0 / m) * ((2.0 / (g + 1.0)) * (1.0 + (g - 1.0) / 2.0 * m * m)) ** (
            (g + 1.0) / (2.0 * (g - 1.0)))

    lo, hi = 1.0 + 1e-6, 20.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if area_ratio(mid) < eps:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def thrust_coefficient(pc: Q_, gamma: float, eps: float, pa: Q_, lam: float) -> float:
    g = gamma
    me = mach_from_eps(eps, g)
    pe_pc = (1.0 + (g - 1.0) / 2.0 * me * me) ** (-g / (g - 1.0))
    cf_mom = math.sqrt(
        2.0 * g * g / (g - 1.0) * (2.0 / (g + 1.0)) ** ((g + 1.0) / (g - 1.0))
        * (1.0 - pe_pc ** ((g - 1.0) / g)))
    return lam * cf_mom + (pe_pc - si(pa) / si(pc)) * eps


def divergence_lambda(exit_d: Q_, throat_d: Q_, cone_len: Q_) -> float:
    alpha = math.atan((si(exit_d) - si(throat_d)) / 2.0 / si(cone_len))
    return (1.0 + math.cos(alpha)) / 2.0
