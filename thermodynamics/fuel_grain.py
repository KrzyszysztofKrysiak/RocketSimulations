"""
FILE: fuel_grain.py
AUTHOR: Antigravity AI
DATE: 2026-04-16
VERSION: 1.0

DESCRIPTION:
Models the hybrid rocket fuel grain regression and geometrical evolution.
Developed for Paraffin/N2O systems with regression exponent n = 0.5.

DEPENDENCIES:
numpy
constants.py
"""

import numpy as np
from constants import RHO_PARAFFIN_SP1A

# ═════════════════════════════════════════════════════════════════
#  GEOMETRY CALCULATION
# ═════════════════════════════════════════════════════════════════

def calculate_port_area(radius):
    """
    FUNCTION: calculate_port_area

    PURPOSE:
    Computes the cross-sectional area of a cylindrical port.

    PARAMETERS:
    radius — [m] current internal port radius

    RETURNS:
    area   — [m^2] cross-sectional area

    FORMULA:
    A = pi * r^2
    """
    return np.float64(np.pi * radius**2)


def calculate_regression_rate(mdot_ox, radius, coeff_a, exponent_n):
    """
    FUNCTION: calculate_regression_rate

    PURPOSE:
    Calculates the longitudinal regression rate based on G_ox.

    PARAMETERS:
    mdot_ox    — [kg/s] oxidizer mass flow rate
    radius     — [m] current internal port radius
    coeff_a    — [m/s] regression coefficient
    exponent_n — [-] regression exponent (0.5 for paraffin)

    RETURNS:
    rdot       — [m/s] regression rate

    FORMULA:
    G_ox = mdot_ox / (pi * r^2)
    rdot = a * G_ox^n

    SOURCE:
    Humboldt Law for Hybrid Rockets
    """
    area_port = calculate_port_area(radius)
    flux_ox = np.float64(mdot_ox / area_port) if area_port > 0 else np.float64(0.0)
    return np.float64(coeff_a * (flux_ox ** exponent_n))


def calculate_fuel_mass_flow(radius, length, rdot, density=RHO_PARAFFIN_SP1A):
    """
    FUNCTION: calculate_fuel_mass_flow

    PURPOSE:
    Computes the fuel mass flow rate based on surface regression.

    PARAMETERS:
    radius  — [m] current internal port radius
    length  — [m] length of the fuel grain
    rdot    — [m/s] regression rate
    density — [kg/m^3] fuel density

    RETURNS:
    mdot_f  — [kg/s] fuel mass flow rate

    FORMULA:
    mdot_f = rho * A_burn * rdot = rho * (2*pi*r*L) * rdot
    """
    surface_area = np.float64(2 * np.pi * radius * length)
    return np.float64(density * surface_area * rdot)


if __name__ == "__main__":
    # Regression test for Orzel 7 parameters
    test_r = 0.005
    test_a = 0.155e-3
    test_n = 0.5
    test_mox = 0.441
    
    rate = calculate_regression_rate(test_mox, test_r, test_a, test_n)
    print(f"Regression rate: {rate * 1000:.4f} [mm/s]")
    
    flow = calculate_fuel_mass_flow(test_r, 0.20, rate)
    print(f"Fuel mass flow: {flow * 1000:.2f} [g/s]")
