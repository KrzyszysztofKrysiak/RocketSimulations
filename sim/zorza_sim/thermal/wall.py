"""Termika scianki komory — Faza 3 (modele celowo proste, konserwatywne).

1) Gola scianka Al (model skupiony): dT/dt = h (T_gaz - T_w) / (rho c t) —
   odtwarza ustalenie sesji: 1,5 mm aluminium umiera w <0,7 s.
2) Ablator: przewodzenie quasi-ustalone przez dziewicza warstwe (k_abl) do
   scianki traktowanej jako pojemnosc cieplna — konserwatywnie pomija
   ablacje i zwegllenie (realny ablator chroni LEPIEJ). Kryterium: scianka
   <=200 C przez czas palenia. Bartz i pelny 1D — nastepna iteracja Fazy 3;
   granice waznosci w verify/validity.md.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..units import Q_, si

RHO_AL = 2700.0     # kg/m3
CP_AL = 900.0       # J/kgK


def bare_wall_time_to(temp_target: Q_, wall: Q_, h: Q_, t_gas: Q_,
                      t0: Q_ = Q_(20, "degC")) -> Q_:
    """Czas osiagniecia temperatury docelowej przez gola scianke (skupiony)."""
    import math

    c = RHO_AL * CP_AL * si(wall)
    hh = si(h)
    tg = t_gas.to("K").magnitude
    t_start = t0.to("K").magnitude
    t_tar = temp_target.to("K").magnitude
    if t_tar >= tg:
        raise ValueError("cel powyzej temperatury gazu")
    # T(t) = Tg - (Tg - T0) exp(-h t / c)
    tau = -c / hh * math.log((tg - t_tar) / (tg - t_start))
    return Q_(tau, "s")


@dataclass(frozen=True)
class AblatorReport:
    wall_temp_end: Q_
    ok: bool
    q_through: Q_


def ablator_check(thickness: Q_, k_abl: Q_, wall: Q_, burn_time: Q_,
                  t_gas_side: Q_, limit: Q_ = Q_(200, "degC"),
                  t0: Q_ = Q_(20, "degC")) -> AblatorReport:
    """Quasi-ustalone przewodzenie przez ablator do pojemnosci scianki.

    Konserwatywnie: strona goraca ablatora trzymana na temperaturze
    powierzchni zweglenia t_gas_side (typowo ~800-1000 K dla fenoli),
    zero ablacji, zero oporu kontaktowego.
    """
    c_wall = RHO_AL * CP_AL * si(wall)             # J/m2K
    u = si(k_abl) / si(thickness)                  # W/m2K przez ablator
    tg = t_gas_side.to("K").magnitude
    tw = t0.to("K").magnitude
    dt = 0.01
    t = 0.0
    while t < si(burn_time):
        q = u * (tg - tw)
        tw += q / c_wall * dt
        t += dt
    q_end = u * (tg - tw)
    return AblatorReport(
        wall_temp_end=Q_(tw, "K").to("degC"),
        ok=bool(Q_(tw, "K") <= limit.to("K")),
        q_through=Q_(q_end, "W/m^2"),
    )
