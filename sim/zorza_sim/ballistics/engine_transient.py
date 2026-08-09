"""Wezel ODE silnika: zbiornik <-> linia <-> wtrysk <-> komora (Faza 2).

Wzorzec architektury: RocketSimulations engine_model.py (audyt §2, werdykt
POPRAW_I_PORTUJ jako wzorzec) z obowiazkowymi poprawkami audytu:
1) termodynamika zbiornika na CoolProp (feed/blowdown.py, nie ich bilans 7,2x);
2) STRAZNIK "utleniacz nie przezywa paliwa" — jawna flaga krytyczna w wyniku;
3) hak limitu temperatury scianki (kryterium 200 C — pelna termika w Fazie 3);
4) zero martwych parametrow i przeciekow bilansu;
5) relaksacja Pc jest jawnie udokumentowana jako uproszczenie (fizyka
   objetosci komory L* — nastepna iteracja), clamp Pc <= 0,98 p_wtrysku.

Krzywa F(t) jest WSTEPNA do czasu zamkniecia A-WC (walidacja blowdownu na
Whitmore-Chandler) i A-REG (wspolczynniki regresji) — patrz verify/.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from ..feed import blowdown as bd
from ..feed.injector import mdot_nhne
from ..feed.line import analyze_line
from ..params import Params
from ..units import Q_, parse_qty, si
from .combustion import CeaParaffinN2O
from .nozzle import divergence_lambda, thrust_coefficient
from .regression import RegressionLaw

RHO_PARAFFIN = 900.0  # kg/m3 (params grain.density; scisle typowane w Fazie 3)


@dataclass
class TransientResult:
    t: list[float] = field(default_factory=list)
    pc_bar: list[float] = field(default_factory=list)
    thrust_n: list[float] = field(default_factory=list)
    of: list[float] = field(default_factory=list)
    mdot_ox: list[float] = field(default_factory=list)
    mdot_fuel: list[float] = field(default_factory=list)
    p_tank_bar: list[float] = field(default_factory=list)
    t_tank_c: list[float] = field(default_factory=list)
    port_r_mm: list[float] = field(default_factory=list)
    # podsumowanie
    stop_reason: str = ""
    burn_time_s: float = 0.0
    impulse_ns: float = 0.0
    fuel_consumed_kg: float = 0.0
    ox_consumed_kg: float = 0.0
    ox_liquid_left_kg: float = 0.0
    oxidizer_outlives_fuel: bool = False   # FLAGA KRYTYCZNA (D-004)
    warnings: list[str] = field(default_factory=list)


def run_transient(params: Params, law: RegressionLaw, dt: float = 0.05,
                  eta_cstar: float = 0.90, cd_inj: float = 0.62,
                  t_max: float = 30.0) -> TransientResult:
    res = TransientResult()

    grain = params.raw["grain"]
    r = si(parse_qty(grain["id_initial"], "[length]")) / 2.0
    r_out = si(parse_qty(grain["od"], "[length]")) / 2.0
    grain_len = si(parse_qty(grain["length"], "[length]"))

    nz = params.raw["nozzle"]
    d_t = parse_qty(nz["throat_diameter"], "[length]")
    a_t = math.pi / 4.0 * si(d_t) ** 2
    eps = float(str(nz["expansion_ratio"]))
    lam = divergence_lambda(parse_qty(nz["exit_diameter"], "[length]"), d_t,
                            parse_qty(nz["exit_cone_length"], "[length]"))
    pa = Q_(101.325, "kPa")

    t0 = params.tank.temperature_initial
    tank = bd.initial_blowdown_state(params.tank.volume, params.tank.fill_mass_initial, t0)
    m0 = tank.m_kg
    cea = CeaParaffinN2O(t_tank_k=t0.to("K").magnitude, eps=eps)

    # strata linii skalowana kwadratowo od punktu projektowego (uproszczenie v1)
    line_ref = analyze_line(params, params.injector.mdot_ox_design, mode="vapak")
    dp_ref = si(line_ref.dp_total)
    mdot_ref = si(params.injector.mdot_ox_design)
    a_inj = params.injector.total_area

    pc = 30e5
    mdot_ox_prev = mdot_ref
    t = 0.0
    fuel_used = 0.0

    while t < t_max:
        p_tank = tank.p_pa
        t_tank = Q_(tank.t_k, "K")
        dp_line = dp_ref * (mdot_ox_prev / mdot_ref) ** 2
        p_up = p_tank - dp_line
        if p_up <= pc:
            res.stop_reason = "budzet cisnien sie zamknal (p_wtrysk <= Pc)"
            break

        mdot_ox = si(mdot_nhne(a_inj, t_tank, Q_(p_up, "Pa"), Q_(pc, "Pa"), cd_inj))
        gox = mdot_ox / (math.pi * r * r)
        rdot = law.rdot(gox)
        mdot_f = RHO_PARAFFIN * 2.0 * math.pi * r * grain_len * rdot
        of = max(min(mdot_ox / max(mdot_f, 1e-9), 12.0), 1.5)

        state = cea.chamber(of, Q_(pc, "Pa"))
        pc_target = (mdot_ox + mdot_f) * eta_cstar * si(state.cstar) / a_t
        pc = 0.5 * pc + 0.5 * pc_target          # relaksacja (poprawka nr 5)
        pc = min(pc, 0.98 * p_up)                # clamp wzorem RS (z poprawkami)

        cf = thrust_coefficient(Q_(pc, "Pa"), state.gamma, eps, pa, lam)
        thrust = cf * pc * a_t

        res.t.append(t)
        res.pc_bar.append(pc / 1e5)
        res.thrust_n.append(thrust)
        res.of.append(of)
        res.mdot_ox.append(mdot_ox)
        res.mdot_fuel.append(mdot_f)
        res.p_tank_bar.append(p_tank / 1e5)
        res.t_tank_c.append(tank.t_k - 273.15)
        res.port_r_mm.append(r * 1000.0)
        res.impulse_ns += thrust * dt
        fuel_used += mdot_f * dt

        # krok stanu
        try:
            tank = bd.step(tank, mdot_ox * dt)
        except ValueError:
            res.stop_reason = "zbiornik pusty"
            break
        r += rdot * dt
        t += dt

        if r >= r_out:
            res.stop_reason = "web wypalony (paliwo skonczone)"
            break
        if tank.m_liquid_kg <= 0.02:
            res.stop_reason = "ciecz N2O wyczerpana"
            break
        mdot_ox_prev = mdot_ox

    res.burn_time_s = t
    res.fuel_consumed_kg = fuel_used
    res.ox_consumed_kg = m0 - tank.m_kg
    res.ox_liquid_left_kg = tank.m_liquid_kg
    res.oxidizer_outlives_fuel = (
        res.stop_reason.startswith("web wypalony") and res.ox_liquid_left_kg > 0.05)
    if res.oxidizer_outlives_fuel:
        res.warnings.append(
            f"KRYTYCZNE (D-004): po wypaleniu paliwa w zbiorniku zostalo "
            f"{res.ox_liquid_left_kg:.2f} kg cieklego N2O — ogon utleniaczowy "
            f"przez goraca komore Al; wymagane trojwybor propellant_budget "
            f"albo zamkniecie zaworu.")
    res.warnings.append(
        "HAK TERMIKI: kryterium scianki <=200 C nie jest jeszcze liczone "
        "(Faza 3) — czas ekspozycji sekcji dopalania = burn_time_s.")
    return res
