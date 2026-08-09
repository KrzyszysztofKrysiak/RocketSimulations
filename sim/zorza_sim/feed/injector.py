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
    """Strumien masowy przez pole 'area' przy zadanym spadku (rodzina SPI).

    Modele dwufazowe (Faza 2): mdot_hem / mdot_nhne nizej — osobne funkcje,
    bo potrzebuja stanu termodynamicznego (T), nie samej gestosci.
    """
    if model not in MODELS:
        if model == "hem":
            raise ValueError("uzyj mdot_hem(...) — HEM wymaga stanu (T), nie rho")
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


def _inlet_state(t_up_k: float, p_up_pa: float) -> tuple[float, float, float]:
    """(h1, s1, rho_l) wlotu: ciecz nasycona (vapak) albo przechlodzona (naprez)."""
    import CoolProp.CoolProp as CP

    p_sat = CP.PropsSI("P", "T", t_up_k, "Q", 0, "N2O")
    if p_up_pa > 1.001 * p_sat:
        return (CP.PropsSI("H", "T", t_up_k, "P", p_up_pa, "N2O"),
                CP.PropsSI("S", "T", t_up_k, "P", p_up_pa, "N2O"),
                CP.PropsSI("D", "T", t_up_k, "P", p_up_pa, "N2O"))
    return (CP.PropsSI("H", "T", t_up_k, "Q", 0, "N2O"),
            CP.PropsSI("S", "T", t_up_k, "Q", 0, "N2O"),
            CP.PropsSI("D", "T", t_up_k, "Q", 0, "N2O"))


def mdot_hem(area: Q_, t_up: Q_, p_up: Q_, p_down: Q_, cd: float) -> Q_:
    """HEM: rownowagowa izentropa dwufazowa (CoolProp), z uwzglednieniem
    zadlawienia (maksimum strumienia po cisnieniu posrednim)."""
    import CoolProp.CoolProp as CP

    t1 = t_up.to("K").magnitude
    p1, p2min = si(p_up), si(p_down)
    if p1 <= p2min:
        raise ValueError("p_up musi byc wieksze od p_down")
    h1, s1, _ = _inlet_state(t1, p1)

    def g_flux(p2: float) -> float:
        h2 = CP.PropsSI("H", "P", p2, "S", s1, "N2O")
        rho2 = CP.PropsSI("D", "P", p2, "S", s1, "N2O")
        dh = max(h1 - h2, 0.0)
        return rho2 * math.sqrt(2.0 * dh)

    best = 0.0
    for i in range(1, 41):  # skan zadlawienia
        p2 = p2min + (p1 - p2min) * i / 42.0
        best = max(best, g_flux(p2))
    best = max(best, g_flux(p2min))
    return Q_(cd * si(area) * best, "kg/s")


def mdot_nhne(area: Q_, t_up: Q_, p_up: Q_, p_down: Q_, cd: float) -> Q_:
    """Dyer/NHNE: mdot = (k*SPI + HEM)/(1+k), k = sqrt((p1-p2)/(pv-p2));
    dla wlotu nasyconego (vapak) k=1 -> srednia arytmetyczna."""
    import CoolProp.CoolProp as CP

    t1 = t_up.to("K").magnitude
    p1, p2 = si(p_up), si(p_down)
    pv = CP.PropsSI("P", "T", t1, "Q", 0, "N2O")
    _, _, rho_l = _inlet_state(t1, p1)
    spi = cd * si(area) * math.sqrt(2.0 * rho_l * (p1 - p2))
    hem = si(mdot_hem(area, t_up, p_up, p_down, cd))
    if pv <= p2:  # wlot mocno przechlodzony wzgledem p_down -> czysty SPI
        return Q_(spi, "kg/s")
    # kanoniczne k Dyera = sqrt((p1-p2)/(pv-p2)); dla wlotu nasyconego (p1=pv) k=1
    k = math.sqrt((p1 - p2) / (pv - p2))
    return Q_((k * spi + hem) / (1.0 + k), "kg/s")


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
