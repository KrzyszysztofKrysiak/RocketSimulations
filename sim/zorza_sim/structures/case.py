"""Wytrzymalosc komory (rura cienkoscienne) — Faza 3.

Kryterium sesji 2026-08-08: SF na granicy plastycznosci; aluminium traci
wytrzymalosc z temperatura (MIL-HDBK-5, ekspozycja ~30 min, wartosci
przyblizone) — dlatego kryterium projektowe scianki to <=200 C (asercja),
absolutna granica 250 C. Cross-check reczny: verify/tests/test_crosscheck.py.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..units import Q_, si

# MIL-HDBK-5 (przyblizone, 30 min ekspozycji): T [C] -> ulamek Rp0.2 w RT
KNOCKDOWN_6061_T6 = {24: 1.00, 100: 0.93, 150: 0.86, 200: 0.65,
                     250: 0.40, 300: 0.20, 350: 0.10}


def knockdown(temp_c: float) -> float:
    pts = sorted(KNOCKDOWN_6061_T6.items())
    if temp_c <= pts[0][0]:
        return pts[0][1]
    if temp_c >= pts[-1][0]:
        return pts[-1][1]
    for (t0, k0), (t1, k1) in zip(pts, pts[1:]):
        if t0 <= temp_c <= t1:
            return k0 + (k1 - k0) * (temp_c - t0) / (t1 - t0)
    return pts[-1][1]


@dataclass(frozen=True)
class CaseReport:
    hoop_stress: Q_
    longitudinal_stress: Q_
    sf_cold: float
    sf_at_200c: float
    sf_at_250c: float
    hydro_test: Q_


def analyze_case(inner_d: Q_, outer_d: Q_, pc: Q_, yield_rt: Q_,
                 pc_spike: Q_ | None = None) -> CaseReport:
    t = (outer_d - inner_d) / 2.0
    dm = (inner_d + outer_d) / 2.0
    hoop = (pc * dm / (2.0 * t)).to("MPa")
    lon = (hoop / 2.0).to("MPa")
    sf = float((yield_rt / hoop).to("dimensionless").magnitude)
    spike = pc_spike if pc_spike is not None else (pc * 45.0 / 35.0)
    return CaseReport(
        hoop_stress=hoop,
        longitudinal_stress=lon,
        sf_cold=round(sf, 2),
        sf_at_200c=round(sf * knockdown(200.0), 2),
        sf_at_250c=round(sf * knockdown(250.0), 2),
        hydro_test=(1.5 * spike).to("bar"),
    )
