"""Linia utleniacza: spadki cisnien i margines do odparowania (Faza 1).

Model jednofazowy (Darcy-Weisbach + Kv wg IEC 60534 + opory miejscowe).
Dla cieczy NASYCONEJ (vapak) model jest optymistyczny — kazdy spadek ponizej
p_sat oznacza odparowanie w linii; margines raportujemy jawnie per element
(plan sekcja 5.2, wpis w verify/validity.md).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from ..params import Params
from ..props import n2o
from ..units import Q_, si


@dataclass(frozen=True)
class ElementDrop:
    name: str
    dp: Q_
    velocity: Q_ | None
    p_out: Q_
    margin_to_flash: Q_   # p_statyczne za elementem - p_sat(T); vapak: <= 0 z definicji


@dataclass(frozen=True)
class LineReport:
    mode: str
    p_start: Q_
    elements: list[ElementDrop]
    p_at_injector_inlet: Q_
    dp_total: Q_


def _friction_factor(re: float, rel_rough: float) -> float:
    """Swamee-Jain (jawna aproksymacja Colebrooka); laminarnie 64/Re."""
    if re < 2300.0:
        return 64.0 / max(re, 1.0)
    return 0.25 / (math.log10(rel_rough / 3.7 + 5.74 / re**0.9)) ** 2


def analyze_line(params: Params, mdot: Q_, mode: str = "vapak") -> LineReport:
    """mode: 'vapak' (p0 = p_sat(T0)) albo 'supercharged' (p0 = pressure_nominal)."""
    t0 = params.tank.temperature_initial
    psat = n2o.p_sat(t0)
    rho = n2o.rho_liquid(t0)
    mu = n2o.viscosity_liquid(t0)

    if mode == "vapak":
        p = psat
    elif mode == "supercharged":
        p = params.tank.pressure_nominal
    else:
        raise ValueError(f"nieznany tryb: {mode!r}")

    p_start = p
    q_vol = (mdot / rho).to("m^3/s")
    elements: list[ElementDrop] = []

    def push(name: str, dp: Q_, velocity: Q_ | None) -> None:
        nonlocal p
        p = (p - dp).to("bar")
        elements.append(
            ElementDrop(
                name=name,
                dp=dp.to("bar"),
                velocity=None if velocity is None else velocity.to("m/s"),
                p_out=p,
                margin_to_flash=(p - psat).to("bar"),
            )
        )

    # 1. Dolny port zbiornika SAE-6 (opor miejscowy o przelocie 'bore')
    fl = params.feed_line
    a_port = math.pi / 4.0 * si(fl.port_bore) ** 2
    v_port = si(q_vol) / a_port
    dp_port = Q_(fl.port_k * si(rho) * v_port**2 / 2.0, "Pa")
    push("port zbiornika SAE-6", dp_port, Q_(v_port, "m/s"))

    # 2. Rura
    d = si(fl.tube.id)
    a_tube = math.pi / 4.0 * d**2
    v_tube = si(q_vol) / a_tube
    re = si(rho) * v_tube * d / si(mu)
    f = _friction_factor(re, si(fl.tube.roughness) / d)
    dp_tube = Q_(f * si(fl.tube.length) / d * si(rho) * v_tube**2 / 2.0, "Pa")
    push("rura", dp_tube, Q_(v_tube, "m/s"))

    # 3. Filtr (Kv) i 4. zawor glowny (Kv) — IEC 60534: dp[bar] = SG * (Q[m3/h]/Kv)^2
    q_m3h = q_vol.to("m^3/hour").magnitude
    sg = si(rho) / 999.0
    for name, kv in (("filtr", fl.filter_kv), ("zawor glowny", fl.main_valve_kv)):
        dp_kv = Q_(sg * (q_m3h / kv) ** 2, "bar")
        push(name, dp_kv, None)

    dp_total = (p_start - p).to("bar")
    return LineReport(
        mode=mode,
        p_start=p_start.to("bar"),
        elements=elements,
        p_at_injector_inlet=p.to("bar"),
        dp_total=dp_total,
    )


def dp_per_meter(params: Params, mdot: Q_) -> Q_:
    """Strata tarcia rury na metr — do porownania z rachunkiem recznym sesji."""
    t0 = params.tank.temperature_initial
    rho, mu = n2o.rho_liquid(t0), n2o.viscosity_liquid(t0)
    d = si(params.feed_line.tube.id)
    v = si((mdot / rho).to("m^3/s")) / (math.pi / 4.0 * d**2)
    re = si(rho) * v * d / si(mu)
    f = _friction_factor(re, si(params.feed_line.tube.roughness) / d)
    return Q_(f / d * si(rho) * v**2 / 2.0, "Pa/m").to("bar/m")
