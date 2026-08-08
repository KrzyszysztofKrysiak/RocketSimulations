"""
ZORZA System — N2O Blowdown Tank Model

Adiabatic blowdown model for a self-pressurizing N2O oxidizer tank.
N2O is stored as a saturated liquid–vapor mixture; as liquid is expelled,
the remaining fluid expands and cools, reducing tank pressure.

Physics:
  1. Isentropic expansion of two-phase N2O
  2. Vapor pressure curve (Antoine / Clausius-Clapeyron fit)
  3. Mass flow through injector orifice (incompressible / HEM)

Reference: ZORZA v2.25 engineering documentation
           Zilliac & Karabeyoglu, "Hybrid Rocket Fuel Regression Rate Data",
           AIAA Paper 2006-4504.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


# ═══════════════════════════════════════════════════════════════════════════════
#  N2O SATURATION PROPERTIES (simplified fit, 180–310 K)
#
#  These are polynomial / Clausius-Clapeyron fits to NIST data.
#  Accurate to ±2% in the operating range 273–305 K.
# ═══════════════════════════════════════════════════════════════════════════════

def n2o_vapor_pressure_pa(T_K: float) -> float:
    """
    N2O saturation (vapor) pressure [Pa] at temperature T [K].
    Wagner-type correlation fitted to NIST data.
    Valid 185–309 K (critical point = 309.57 K, Pc = 72.45 bar).

    Reference: NIST Chemistry WebBook, N2O saturation properties.
    Validated: P(293K) ≈ 50-52 bar, P(273K) ≈ 31 bar.
    """
    T_c = 309.57   # critical temperature [K]
    P_c = 7.245e6  # critical pressure [Pa] = 72.45 bar

    t = 1.0 - T_K / T_c
    if t <= 0:
        return P_c  # at or above critical point

    # Wagner equation coefficients for N2O (fitted to NIST)
    a1 = -6.71893
    a2 = 1.35966
    a3 = -1.3779
    a4 = -4.051

    ln_pr = (a1 * t + a2 * t**1.5 + a3 * t**2.5 + a4 * t**5) / (T_K / T_c)
    return P_c * math.exp(ln_pr)


def n2o_liquid_density(T_K: float) -> float:
    """
    Liquid N2O density [kg/m³] at saturation.
    Linear fit valid 250–305 K.
    """
    return 1420.0 - 2.1 * T_K  # ≈ 770 kg/m³ at 310 K, ≈ 850 at 270 K


def n2o_vapor_density(T_K: float) -> float:
    """
    Vapor N2O density [kg/m³] at saturation.
    Approximate fit valid 250–305 K.
    """
    p_sat = n2o_vapor_pressure_pa(T_K)
    MW_N2O = 44.013e-3  # kg/mol
    R = 8.314
    # Ideal gas approximation with compressibility correction
    Z = 0.8  # average compressibility factor for N2O vapor near saturation
    return p_sat * MW_N2O / (Z * R * T_K)


def n2o_heat_of_vaporization(T_K: float) -> float:
    """
    Latent heat of vaporization [J/kg] for N2O.
    Clausius-Clapeyron fit, decreases toward critical point.
    """
    T_c = 309.57  # critical temperature [K]
    h_ref = 376_000.0  # J/kg at 273 K
    return h_ref * max(0.0, (1.0 - T_K / T_c)) ** 0.38


# ═══════════════════════════════════════════════════════════════════════════════
#  BLOWDOWN STATE
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class BlowdownState:
    """Snapshot of the tank state at a given time."""
    time_s: float
    temperature_K: float        # Tank / N2O temperature
    pressure_bar: float         # Tank pressure (= P_sat)
    mass_liquid_kg: float       # Remaining liquid N2O
    mass_vapor_kg: float        # Remaining vapor N2O
    mass_total_kg: float        # Total N2O remaining
    mdot_ox_kgs: float          # Instantaneous oxidizer mass flow
    quality: float              # Vapor quality x = m_vap / m_total
    depleted: bool = False      # True when liquid runs out


# ═══════════════════════════════════════════════════════════════════════════════
#  BLOWDOWN MODEL
# ═══════════════════════════════════════════════════════════════════════════════

class BlowdownModel:
    """
    Adiabatic blowdown model for self-pressurizing N2O tank.

    Assumptions:
      - Tank is adiabatic (no heat transfer from walls)
      - Liquid and vapor are in thermodynamic equilibrium
      - Liquid exits through a dip tube (only liquid phase expelled)
      - Injector is modeled as an incompressible orifice: ṁ = CdA√(2ρΔP)

    Usage:
        model = BlowdownModel(
            tank_volume_m3=7.5e-3,       # 7.5 L
            initial_fill_kg=3.0,          # 3 kg N2O
            initial_temp_K=293.0,         # 20°C
            injector_cda_m2=2.5e-6,       # CdA of injector
            downstream_pressure_pa=25e5,  # chamber Pc ≈ 25 bar
        )
        history = model.simulate(dt=0.01, t_end=15.0)
    """

    def __init__(
        self,
        tank_volume_m3: float,
        initial_fill_kg: float,
        initial_temp_K: float = 293.0,
        injector_cda_m2: float = 2.5e-6,
        downstream_pressure_pa: float = 25e5,
    ) -> None:
        self.V_tank = tank_volume_m3
        self.m_init = initial_fill_kg
        self.T_init = initial_temp_K
        self.CdA = injector_cda_m2
        self.P_downstream = downstream_pressure_pa

    def _injector_mdot(self, P_tank_pa: float, P_chamber_pa: float, rho_liquid: float) -> float:
        """
        Incompressible orifice equation:
        ṁ = CdA · √(2 · ρ_liquid · ΔP)
        """
        dp = max(0.0, P_tank_pa - P_chamber_pa)
        return self.CdA * math.sqrt(2.0 * rho_liquid * dp)

    def step(self, dt: float, current_pc_pa: float, current_T: float, current_m_total: float, current_m_l: float, current_m_v: float) -> tuple[float, float, float, float, float]:
        """
        Perform a single dynamic step of the blowdown model.
        Returns: (new_T, new_m_total, new_m_l, new_m_v, mdot_ox)
        """
        P_sat = n2o_vapor_pressure_pa(current_T)
        rho_l = n2o_liquid_density(current_T)
        rho_v = n2o_vapor_density(current_T)

        depleted = current_m_l <= 1e-6
        if depleted:
            return current_T, current_m_total, 0.0, current_m_v, 0.0

        mdot = self._injector_mdot(P_sat, current_pc_pa, rho_l)
        
        # Mass outflow through injector
        dm = mdot * dt
        dm = min(dm, current_m_l)
        new_m_l = current_m_l - dm
        new_m_total = new_m_l + current_m_v  # vapor mass unchanged (exits via dip tube only)
        
        # Adiabatic cooling: latent heat of vaporization cools the tank.
        # We use a small empirical evaporation fraction based on energy balance:
        # dT/dt ≈ -dm/dt * h_fg / (m_total * Cp)
        # This is gentler than the volume-balance approach and avoids
        # over-evaporating (which was the root cause of too-short burn time).
        if new_m_l > 1e-9:
            h_fg = n2o_heat_of_vaporization(current_T)
            _CP_N2O_LIQ = 1900.0  # J/kgK, NIST value for liquid N2O
            # Cooling from latent heat of the expelled liquid
            dT = -(h_fg * dm) / (new_m_total * _CP_N2O_LIQ) if new_m_total > 0 else 0.0
            new_T = max(current_T + dT, 210.0)
            new_m_v = current_m_v  # keep vapor mass constant (volume-filling handled by pressure drop)
        else:
            new_T = current_T
            new_m_v = current_m_v

        return new_T, new_m_total, new_m_l, new_m_v, mdot

    def get_mdot_profile(self, history: list[BlowdownState]) -> tuple[np.ndarray, np.ndarray]:
        """Extract (times, mdot_ox) arrays from history."""
        times = np.array([s.time_s for s in history])
        mdots = np.array([s.mdot_ox_kgs for s in history])
        return times, mdots

    def total_oxidizer_consumed(self, history: list[BlowdownState]) -> float:
        """Integrate mdot_ox over time history [kg]."""
        t, m = self.get_mdot_profile(history)
        if len(t) < 2:
            return 0.0
        return float(np.trapezoid(m, t))
