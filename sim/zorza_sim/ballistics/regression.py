"""Regresja parafiny r = a * Gox^n — z obwiednia niepewnosci (A-REG).

Wspolczynniki a, n sa NIEZNANE do czasu przegladu literatury i proby
statycznej. Obwiednia jest wyprowadzona ANALITYCZNIE z zalozenia planu
"web 14 mm wypala sie w 6-11 s przy mdot_ox=const":

dla stalego mdot_ox i portu kolowego: G = mdot/(pi r^2),
dr/dt = a G^n  =>  r^(2n+1) = r0^(2n+1) + (2n+1) a (mdot/pi)^n t
=>  a = [R^(2n+1) - r0^(2n+1)] / [(2n+1) (mdot/pi)^n t_burn]

Scenariusz 'fast' (t=6 s, n=0.62) i 'slow' (t=11 s, n=0.50) obejmuja obwiednie.
Jednostki: konwencja units.py — a jako float w SI (r [m/s] przy G [kg/m2/s]).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from ..units import Q_, si


@dataclass(frozen=True)
class RegressionLaw:
    name: str
    a: float   # SI: r[m/s] = a * (G[kg/m2/s])^n  — jawny wyjatek od pint
    n: float

    def rdot(self, gox_si: float) -> float:
        return self.a * gox_si**self.n


def calibrate_a(r0: Q_, r_out: Q_, mdot_ox: Q_, t_burn: Q_, n: float) -> float:
    """Odwrocenie zamknietej calki portu kolowego (docstring modulu)."""
    r0_m, rout_m = si(r0), si(r_out)
    k = 2.0 * n + 1.0
    return (rout_m**k - r0_m**k) / (k * (si(mdot_ox) / math.pi) ** n * si(t_burn))


# Korelacje LITERATUROWE (research 2026-08-09, werdykt: pasmo, nie punkt;
# zrodla i zakresy: verify/validation-data/regression_correlations.yaml):
STANFORD_N2O = RegressionLaw("Stanford/Karabeyoglu N2O (0.155 mm/s, n=0.50)", 1.55e-4, 0.50)
GROSSE_N2O = RegressionLaw("Grosse 2009 N2O (0.132 mm/s, n=0.555)", 1.32e-4, 0.555)
FLOODING_LIMIT_KG_M2S = 650.0   # Peregrine (AIAA 2012-4017 via Fraters&Cervone)


def envelope_laws(r0: Q_, r_out: Q_, mdot_ox: Q_) -> tuple[RegressionLaw, RegressionLaw]:
    """(fast, slow): krawedzie obwiedni 6-11 s planu — do czasu zamkniecia A-REG."""
    fast = RegressionLaw("obwiednia-szybka (6 s, n=0.62)",
                         calibrate_a(r0, r_out, mdot_ox, Q_(6.0, "s"), 0.62), 0.62)
    slow = RegressionLaw("obwiednia-wolna (11 s, n=0.50)",
                         calibrate_a(r0, r_out, mdot_ox, Q_(11.0, "s"), 0.50), 0.50)
    return fast, slow
