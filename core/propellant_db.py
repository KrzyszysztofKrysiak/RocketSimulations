"""
ZORZA System — Propellant Database

Central repository of propellant and oxidizer properties.
Replaces hardcoded values scattered across legacy files.

Contains:
  - Fuel properties (SP-1a, HTPB, ABS)
  - Oxidizer properties (N2O, LOX, H2O2_90)
  - N2O/SP-1a thermochemistry lookup tables (fallback when rocketcea unavailable)

Reference: ZORZA v2.25 engineering documentation, NASA CEA validation
"""

from __future__ import annotations

from typing import Any

import numpy as np

# ═══════════════════════════════════════════════════════════════════════════════
#  FUEL DATABASE
# ═══════════════════════════════════════════════════════════════════════════════

FUELS: dict[str, dict[str, Any]] = {
    "SP-1a": {
        "type": "solid_fuel",
        "density_kgm3": 900.0,
        "thermal_conductivity_WmK": 0.25,
        "marxman_a": 0.155e-3,           # regression coefficient [SI]
        "marxman_n": 0.5,                # regression exponent [-]
        "heat_vaporization_kJkg": 220.0,
        "description": "Parafina SP-1a — paliwo hybrydowe projektu ZORZA",
    },
    "HTPB": {
        "type": "solid_fuel",
        "density_kgm3": 920.0,
        "thermal_conductivity_WmK": 0.20,
        "marxman_a": 0.036e-3,
        "marxman_n": 0.35,
        "heat_vaporization_kJkg": 500.0,
        "description": "HTPB — standard for amateur hybrid rocketry",
    },
    "ABS": {
        "type": "solid_fuel",
        "density_kgm3": 1050.0,
        "thermal_conductivity_WmK": 0.17,
        "marxman_a": 0.023e-3,
        "marxman_n": 0.37,
        "heat_vaporization_kJkg": 450.0,
        "description": "ABS — 3D-printable hybrid fuel",
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
#  OXIDIZER DATABASE
# ═══════════════════════════════════════════════════════════════════════════════

OXIDIZERS: dict[str, dict[str, Any]] = {
    "N2O": {
        "type": "self-pressurizing",
        "density_liquid_kgm3": 770.0,
        "gamma": 1.30,
        "vapor_pressure_21C_bar": 65.0,
        "description": "Podtlenek azotu — utleniacz projektu ZORZA",
    },
    "LOX": {
        "type": "cryogenic",
        "density_liquid_kgm3": 1141.0,
        "gamma": 1.40,
        "vapor_pressure_21C_bar": None,  # cryogenic — no self-pressurization
        "description": "Ciekły tlen — standard dla silników ciekłopaliwowych",
    },
    "H2O2_90": {
        "type": "storable",
        "density_liquid_kgm3": 1390.0,
        "gamma": 1.26,
        "vapor_pressure_21C_bar": None,
        "description": "Nadtlenek wodoru 90% — monopropelant / utleniacz",
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
#  THERMOCHEMISTRY LOOKUP TABLES — N2O / Paraffin SP-1a
#
#  Source: Simplified CEA-equivalent data, validated against NASA CEA
#  at Pc ≈ 20 bar for preliminary design.
#
#  These tables serve as FALLBACK when rocketcea is not installed.
#  The ThermochemistryEngine in mathsim/core/thermochemistry.py will
#  use real CEA when available; these tables provide O/F-dependent
#  properties when CEA is unavailable.
# ═══════════════════════════════════════════════════════════════════════════════

N2O_SP1A_TABLES = {
    "reference_pressure_bar": 20.0,
    "OF_ratio":    np.array([1.5,  2.0,  2.5,  3.0,  3.5,  4.0,  5.0,  6.0,  7.0,  8.0,  9.0, 10.0]),
    "Tc_K":        np.array([1300, 1600, 1850, 2050, 2280, 2500, 2880, 3100, 3150, 3050, 2850, 2600]),
    "c_star_ms":   np.array([1050, 1150, 1220, 1300, 1360, 1420, 1500, 1540, 1555, 1530, 1480, 1400]),
    "gamma":       np.array([1.14, 1.16, 1.17, 1.19, 1.20, 1.21, 1.225, 1.235, 1.245, 1.255, 1.265, 1.28]),
}


def lookup_thermo(of_ratio: float, pressure_pa: float = 20e5) -> tuple[float, float, float]:
    """
    Interpolate Tc, c*, gamma from O/F ratio using N2O/SP-1a tables.
    Includes logarithmic pressure correction for dissociation effects.

    Args:
        of_ratio: Oxidizer/Fuel mass ratio [-]
        pressure_pa: Chamber pressure [Pa]

    Returns:
        (Tc [K], c_star [m/s], gamma [-])

    Source: WBS 1.4 [A4], Dokumentacja ZORZA v2.25
    """
    tables = N2O_SP1A_TABLES
    of = np.clip(float(of_ratio), tables["OF_ratio"][0], tables["OF_ratio"][-1])
    p_bar = max(1.01325, pressure_pa / 1e5)  # Clamp to atm to prevent math collapse at zero
    p_ref = tables["reference_pressure_bar"]

    # Base interpolation at reference pressure
    tc_ref = float(np.interp(of, tables["OF_ratio"], tables["Tc_K"]))
    cs_ref = float(np.interp(of, tables["OF_ratio"], tables["c_star_ms"]))
    gam = float(np.interp(of, tables["OF_ratio"], tables["gamma"]))

    # Pressure correction (dissociation suppression at high Pc)
    p_corr = (p_bar / p_ref) ** 0.015

    return tc_ref * p_corr, cs_ref * p_corr, gam


def get_fuel(name: str) -> dict[str, Any]:
    """Get fuel properties by name. Raises KeyError if not found."""
    if name not in FUELS:
        raise KeyError(f"Fuel '{name}' not found. Available: {list(FUELS.keys())}")
    return FUELS[name]


def get_oxidizer(name: str) -> dict[str, Any]:
    """Get oxidizer properties by name. Raises KeyError if not found."""
    if name not in OXIDIZERS:
        raise KeyError(f"Oxidizer '{name}' not found. Available: {list(OXIDIZERS.keys())}")
    return OXIDIZERS[name]
