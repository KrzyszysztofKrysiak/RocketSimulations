"""
FILE: forces.py
AUTHOR: Antigravity AI
DATE: 2026-04-16
VERSION: 1.1

DESCRIPTION:
Calculates aerodynamic forces (drag, lift) based on atmospheric density and Mach number.
Includes a profile drag model for subsonic and supersonic regimes.

DEPENDENCIES:
numpy
constants.py
"""

import numpy as np
from constants import RHO_AIR_SEA_LEVEL, T_ATM_SEA_LEVEL

# ═════════════════════════════════════════════════════════════════
#  AERODYNAMICS SOLVER
# ═════════════════════════════════════════════════════════════════

def get_air_properties(altitude):
    """
    FUNCTION: get_air_properties

    PURPOSE:
    Computes ambient pressure, density, and speed of sound at altitude.

    PARAMETERS:
    altitude — [m] current altitude

    RETURNS:
    rho      — [kg/m^3] air density
    p_amb    — [Pa] ambient pressure
    sos      — [m/s] speed of sound

    FORMULA:
    U.S. Standard Atmosphere Model (Troposphere up to 11km)
    """
    if altitude < 11000:
        temperature = T_ATM_SEA_LEVEL - 0.0065 * altitude
        pressure_amb = 101325 * (temperature / T_ATM_SEA_LEVEL)**5.2561
    elif altitude < 25000:
        temperature = 216.65
        pressure_amb = 22632 * np.exp(-0.000157 * (altitude - 11000))
    else:
        temperature = 216.65 + 0.001 * (altitude - 25000)
        pressure_amb = 2488 * (temperature / 216.65)**-34.163
        
    rho = pressure_amb / (287.05 * temperature)
    sos = np.sqrt(1.4 * 287.05 * temperature)
    return np.float64(rho), np.float64(pressure_amb), np.float64(sos)


def calculate_drag_force(velocity, altitude, area_ref, cd_profile=0.5):
    """
    FUNCTION: calculate_drag_force

    PURPOSE:
    Determines aerodynamic drag based on velocity and density.

    PARAMETERS:
    velocity   — [m/s] current relative velocity
    altitude   — [m] current altitude
    area_ref   — [m^2] reference cross-sectional area
    cd_profile — [-] drag coefficient

    RETURNS:
    drag       — [N] total drag force

    FORMULA:
    drag = 0.5 * rho * velocity^2 * cd_profile * area_ref
    """
    rho, _, sos = get_air_properties(altitude)
    mach_number = abs(velocity) / sos
    
    # Simple Mach-based Cd correction (Wave drag)
    actual_cd = cd_profile
    if mach_number > 0.8:
        # Prandtl-Glauert / wave drag approximation
        actual_cd *= (1 + 1.2 * (mach_number - 0.8)**2) 
        
    drag_force = 0.5 * rho * (velocity**2) * actual_cd * area_ref
    return np.float64(drag_force)


if __name__ == "__main__":
    rho, pressure_amb, sos = get_air_properties(10000)
    print(f"Air @ 10km: rho={rho:.3f} kg/m3, P_amb={pressure_amb:.0f} Pa, SOS={sos:.1f} m/s")
    
    drag_val = calculate_drag_force(300, 10000, 0.005)
    print(f"Drag @ 300m/s: {drag_val:.1f} N")
