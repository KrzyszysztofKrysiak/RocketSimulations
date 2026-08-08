"""
FILE: energy.py
AUTHOR: Antigravity AI
DATE: 2026-04-16
VERSION: 1.1

DESCRIPTION:
Handles thermochemical combustion analysis for the propellant pair (Paraffin/N2O).
Uses NASA CEA data or analytical approximations with pressure correction.
All variables follow snake_case naming for consistency with documentation.

DEPENDENCIES:
numpy
scipy
constants.py
"""

import numpy as np
from constants import GAS_CONST

# ═════════════════════════════════════════════════════════════════
#  THERMOCHEMICAL TABLES (Reference: Paraffin/N2O @ 20 bar)
# ═════════════════════════════════════════════════════════════════

_REF_OF  = np.array([1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
_REF_TC  = np.array([1300, 1600, 1850, 2050, 2280, 2500, 2880, 3100, 3150, 3050, 2850, 2600])
_REF_CS  = np.array([1050, 1150, 1220, 1300, 1360, 1420, 1500, 1540, 1555, 1530, 1480, 1400])
_REF_GAM = np.array([1.14, 1.16, 1.17, 1.19, 1.20, 1.21, 1.225, 1.235, 1.245, 1.255, 1.265, 1.28])

def get_combustion_properties(of_ratio, pressure_pa):
    """
    FUNCTION: get_combustion_properties

    PURPOSE:
    Interpolates flame temperature, characteristic velocity, and gamma.
    Includes a logarithmic pressure correction for dissociation effects.

    PARAMETERS:
    of_ratio    — [-] oxidizer/fuel mass ratio
    pressure_pa — [Pa] current chamber pressure

    RETURNS:
    tc          — [K] adiabatic flame temperature
    cstar       — [m/s] characteristic velocity
    gamma       — [-] specific heat ratio

    FORMULA:
    x(p) = x_ref * (p / p_ref)^k
    Typical k for cstar is 0.01-0.02
    """
    of = np.clip(np.float64(of_ratio), _REF_OF[0], _REF_OF[-1])
    p_bar = pressure_pa / 1e5
    p_ref_bar = 20.0
    
    # Base interpolation at 20 bar
    tc_ref    = np.interp(of, _REF_OF, _REF_TC)
    cstar_ref = np.interp(of, _REF_OF, _REF_CS)
    gamma_ref = np.interp(of, _REF_OF, _REF_GAM)
    
    # Pressure correction (Dissociation suppression at high Pc)
    # tc and cstar increase slightly with pressure
    p_corr_factor = (p_bar / p_ref_bar) ** 0.015
    
    tc    = np.float64(tc_ref * p_corr_factor)
    cstar = np.float64(cstar_ref * p_corr_factor)
    gamma = np.float64(gamma_ref) # Gamma is less sensitive to pressure
    
    return tc, cstar, gamma


def calculate_specific_gas_constant(cstar, tc, gamma):
    """
    FUNCTION: calculate_specific_gas_constant

    PURPOSE:
    Back-calculates the specific gas constant r_spec.

    PARAMETERS:
    cstar — [m/s] characteristic velocity
    tc    — [K] flame temperature
    gamma — [-] specific heat ratio

    RETURNS:
    r_spec — [J/(kg*K)] specific gas constant

    FORMULA:
    cstar = sqrt(gamma * r_spec * tc) / (gamma * sqrt((2/(gamma+1))^((gamma+1)/(gamma-1))))
    """
    gamma_func = gamma * np.sqrt((2 / (gamma + 1)) ** ((gamma + 1) / (gamma - 1)))
    r_spec = (cstar * gamma_func)**2 / (gamma * tc)
    return np.float64(r_spec)


if __name__ == "__main__":
    temp_comb, cstar_val, gamma_val = get_combustion_properties(6.5, 60e5)
    print(f"Prop @ 60 bar: tc={temp_comb:.1f} K, cstar={cstar_val:.1f} m/s, gamma={gamma_val:.3f}")
    
    r_gas = calculate_specific_gas_constant(cstar_val, temp_comb, gamma_val)
    print(f"r_spec: {r_gas:.2f} J/(kg*K)")
