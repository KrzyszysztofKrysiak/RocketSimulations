"""Niezalezny cross-check dyszy: izentropa 1D (czysty Python).

Wzorzec: RocketSimulations core/nozzle_model.py (audyt 2026-08-08, werdykt
POPRAW_I_PORTUJ) z poprawkami audytu: wspolczynnik dywergencji lambda dziala
WYLACZNIE na czlon pedu (nie na czlon cisnieniowy); zero martwych funkcji;
bisekcja zamiast scipy (tor bezpieczenstwa nie instaluje zaleznosci).
"""
from __future__ import annotations

import math


def mach_from_area_ratio(eps: float, gamma: float) -> float:
    """Mach wylotowy z rownania pole-Mach (galaz naddzwiekowa), bisekcja."""
    if eps <= 1.0:
        raise ValueError("eps musi byc > 1 dla galezi naddzwiekowej")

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


def thrust_n(pc_pa: float, throat_d_m: float, eps: float, gamma: float,
             pa_pa: float = 101325.0, lam: float = 1.0) -> float:
    """Ciag [N]: F = (lam*Cf_pedu + (pe/pc - pa/pc)*eps) * pc * At."""
    at = math.pi / 4.0 * throat_d_m**2
    g = gamma
    me = mach_from_area_ratio(eps, g)
    pe_pc = (1.0 + (g - 1.0) / 2.0 * me * me) ** (-g / (g - 1.0))
    cf_mom = math.sqrt(
        2.0 * g * g / (g - 1.0) * (2.0 / (g + 1.0)) ** ((g + 1.0) / (g - 1.0))
        * (1.0 - pe_pc ** ((g - 1.0) / g)))
    return (lam * cf_mom + (pe_pc - pa_pa / pc_pa) * eps) * pc_pa * at


def pc_for_thrust_pa(f_n: float, throat_d_m: float, eps: float, gamma: float,
                     pa_pa: float = 101325.0, lam: float = 1.0) -> float:
    """Cisnienie komory wymagane dla zadanego ciagu (iteracja punktu stalego)."""
    pc = 40e5
    for _ in range(60):
        f_at_pc = thrust_n(pc, throat_d_m, eps, gamma, pa_pa, lam)
        pc = pc * f_n / f_at_pc
    return pc


def divergence_lambda(exit_d_m: float, throat_d_m: float, cone_len_m: float) -> float:
    """Lambda stozka: (1 + cos(alfa))/2, alfa = atan((Re-Rt)/L)."""
    alpha = math.atan((exit_d_m - throat_d_m) / 2.0 / cone_len_m)
    return (1.0 + math.cos(alpha)) / 2.0
