"""Budzet propelantow — wezel PRZED asercjami bezpieczenstwa (plan §5.2, D-004).

Asercja nadrzedna: UTLENIACZ NIE MOZE PRZEZYC PALIWA (Al + goracy N2O po
wypaleniu webu = przepalenie). Do czasu zamkniecia A-REG liczymy na NAJGORSZYM
rogu obwiedni (najkrotszy czas palenia paliwa = 6 s, prawo 'fast').

Trojwybor (decyzja projektowa Fazy 2):
(a) mniejsze tankowanie: m_ox_max = mdot_ox * (t_burn_min - margines)
(b) grubszy web: R_out' z zamknietej calki portu przy prawie 'fast' tak, by
    paliwo wytrzymalo podawanie pelnego tankowania (+margines); raport podaje
    tez implikowana srednice wewnetrzna komory (web to decyzja ARCHITEKTONICZNA)
(c) zamkniecie zaworu: t_close = t_burn_min - margines (detekcja spadku Pc,
    dowod aktuacji wg asercji 5.2)
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from ..ballistics.regression import envelope_laws
from ..params import Params
from ..units import Q_, parse_qty, si


@dataclass(frozen=True)
class PropellantBudget:
    t_burn_min: Q_
    t_burn_max: Q_
    margin: Q_
    t_supply_nominal: Q_
    nominal_ok: bool
    # trojwybor:
    a_max_fill: Q_
    b_required_web: Q_
    b_implied_chamber_id: Q_
    c_valve_close_time: Q_


def compute(params: Params, t_burn_min: Q_ = Q_(6.0, "s"), t_burn_max: Q_ = Q_(11.0, "s"),
            margin: Q_ = Q_(0.5, "s")) -> PropellantBudget:
    mdot = params.injector.mdot_ox_design
    fill = params.tank.fill_mass_initial
    t_supply = (fill / mdot).to("s")
    t_ok = (t_burn_min - margin).to("s")

    grain = params.raw["grain"]
    r0 = parse_qty(grain["id_initial"], "[length]") / 2.0
    r_out = parse_qty(grain["od"], "[length]") / 2.0

    # (a) maksymalne tankowanie przy obecnym ziarnie
    a_fill = (mdot * t_ok).to("kg")

    # (b) grubszy web: prawo 'fast' obwiedni (6 s dla webu 14 mm), zamknieta
    # calka portu kolowego: R'^k = r0^k + k*a*(mdot/pi)^n * t_req
    fast, _slow = envelope_laws(r0, r_out, mdot)
    t_req = (t_supply + margin).to("s")
    k = 2.0 * fast.n + 1.0
    r_prime = (si(r0) ** k + k * fast.a * (si(mdot) / math.pi) ** fast.n * si(t_req)) ** (1.0 / k)
    web_b = Q_(r_prime - si(r0), "m").to("mm")
    liner = Q_(1.0, "mm")
    implied_id = (Q_(2.0 * r_prime, "m").to("mm") + 2 * liner)

    return PropellantBudget(
        t_burn_min=t_burn_min, t_burn_max=t_burn_max, margin=margin,
        t_supply_nominal=t_supply,
        nominal_ok=bool(t_supply <= t_ok),
        a_max_fill=a_fill,
        b_required_web=web_b,
        b_implied_chamber_id=implied_id,
        c_valve_close_time=t_ok,
    )
