"""Wtryskiwacz shower-head: SPI + Dyer (Faza 1).

Kierunek fizyki (plan, zapis audytu poz. 1): dla cieczy nasyconej
mdot_HEM < mdot_Dyer < mdot_SPI. Dyer OBNIZA przeplyw wzgledem SPI, wiec
korekta +15% dotyczy POLA. W Fazie 1 Dyer jest modelowany mnoznikiem pola
z parametrow (dyer_area_correction); pelny NHNE z HEM (entalpie dwufazowe,
reprodukcja krzywych Dyer AIAA 2007-5702) wchodzi w Fazie 2 przez ten sam
interfejs.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from ..params import Params
from ..props import n2o
from ..units import Q_, si
from .line import analyze_line

MODELS = ("spi", "dyer")


def mdot_through(area: Q_, p_up: Q_, p_down: Q_, rho: Q_, cd: float, model: str,
                 dyer_area_correction: float) -> Q_:
    """Strumien masowy przez pole 'area' przy zadanym spadku."""
    if model not in MODELS:
        if model == "hem":
            raise NotImplementedError("HEM wchodzi w Fazie 2 (plan, Faza 1 pkt d)")
        raise ValueError(f"nieznany model: {model!r}")
    dp = (p_up - p_down).to("Pa")
    if dp.magnitude <= 0:
        raise ValueError("p_up musi byc wieksze od p_down")
    g_spi = cd * math.sqrt(2.0 * si(rho) * si(dp))
    mdot = Q_(g_spi * si(area), "kg/s")
    if model == "dyer":
        mdot = mdot / dyer_area_correction
    return mdot


def area_for_mdot(mdot: Q_, p_up: Q_, p_down: Q_, rho: Q_, cd: float, model: str,
                  dyer_area_correction: float) -> Q_:
    """Funkcja odwrotna: wymagane pole dla zadanego strumienia."""
    if model not in MODELS:
        if model == "hem":
            raise NotImplementedError("HEM wchodzi w Fazie 2")
        raise ValueError(f"nieznany model: {model!r}")
    dp = (p_up - p_down).to("Pa")
    if dp.magnitude <= 0:
        raise ValueError("p_up musi byc wieksze od p_down")
    g_spi = cd * math.sqrt(2.0 * si(rho) * si(dp))
    a = si(mdot) / g_spi
    if model == "dyer":
        a *= dyer_area_correction
    return Q_(a, "m^2").to("mm^2")


@dataclass(frozen=True)
class DesignPoint:
    mode: str
    p_tank: Q_
    p_injector_inlet: Q_
    pc: Q_
    dp_injector: Q_
    stability_ratio: float          # dp_inj / Pc; asercja >= 0.15 (plan 5.2)
    area_spi: dict[float, Q_]       # Cd -> pole
    area_dyer: dict[float, Q_]
    chosen_area: Q_
    chosen_ok: bool


def design_point(params: Params, mode: str = "vapak") -> DesignPoint:
    """Punkt projektowy: zbiornik -> linia -> wtryskiwacz -> komora.

    Odtwarza rekomendacje sesji 2026-08-08: linia 1/2", pole 10,5-11,4 mm2,
    7 x 1,40 mm — teraz z jawnym budzetem cisnien zamiast stalej dp=12 bar.
    """
    line = analyze_line(params, params.injector.mdot_ox_design, mode=mode)
    pc = params.pc_design
    p_in = line.p_at_injector_inlet
    dp_inj = (p_in - pc).to("bar")
    if dp_inj.magnitude <= 0:
        raise ValueError("budzet cisnien nie domyka sie: p przed wtryskiem <= Pc")
    rho = n2o.rho_liquid(params.tank.temperature_initial)
    corr = params.injector.dyer_area_correction
    area_spi: dict[float, Q_] = {}
    area_dyer: dict[float, Q_] = {}
    for cd in params.injector.cd_spi:
        area_spi[cd] = area_for_mdot(
            params.injector.mdot_ox_design, p_in, pc, rho, cd, "spi", corr)
        area_dyer[cd] = area_for_mdot(
            params.injector.mdot_ox_design, p_in, pc, rho, cd, "dyer", corr)
    chosen = params.injector.total_area.to("mm^2")
    lo = min(a.magnitude for a in area_spi.values())
    hi = max(a.magnitude for a in area_dyer.values())
    return DesignPoint(
        mode=mode,
        p_tank=line.p_start,
        p_injector_inlet=p_in,
        pc=pc.to("bar"),
        dp_injector=dp_inj,
        stability_ratio=float((dp_inj / pc).to("dimensionless").magnitude),
        area_spi=area_spi,
        area_dyer=area_dyer,
        chosen_area=chosen,
        chosen_ok=bool(lo <= chosen.magnitude <= hi),
    )
