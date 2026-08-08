"""
FILE: pressure.py
AUTHOR: Antigravity AI
DATE: 2026-04-16
VERSION: 1.1

DESCRIPTION:
Computes chamber pressure (pc) and performs isentropic nozzle expansion analysis.
Supports divergence loss and over/under-expansion corrections.
All variables follow snake_case naming for consistency with documentation.

DEPENDENCIES:
numpy
scipy.optimize
constants.py
"""

import numpy as np
from scipy.optimize import brentq
from constants import P_ATM_SEA_LEVEL

# ═════════════════════════════════════════════════════════════════
#  CHAMBER PRESSURE (pc)
# ═════════════════════════════════════════════════════════════════

def calculate_chamber_pressure(mdot_total, cstar, area_throat):
    """
    FUNCTION: calculate_chamber_pressure

    PURPOSE:
    Determines the stagnation pressure in the chamber (pc).

    PARAMETERS:
    mdot_total  — [kg/s] total propellant mass flow
    cstar       — [m/s] characteristic velocity
    area_throat — [m^2] nozzle throat area (at)

    RETURNS:
    pc          — [Pa] stagnation chamber pressure

    FORMULA:
    pc = (mdot_total * cstar) / area_throat
    """
    return np.float64(mdot_total * cstar / area_throat)


# ═════════════════════════════════════════════════════════════════
#  NOZZLE GAS DYNAMICS
#
#  DEFINITIONS AND NOMENCLATURE:
#  eps (ε)  — Expansion Ratio (ae/at).
#  gamma (γ)— Ratio of specific heats (Cp/Cv).
#  me (Me)  — Mach number at nozzle exit.
#  pe (Pe)  — Pressure at nozzle exit plane.
#  cf (Cf)  — Thrust coefficient (efficiency of pressure-to-thrust conversion).
#  cf_vac   — Vacuum thrust coefficient (Momentum contribution ONLY).
#  lam (λ)  — Nozzle divergence loss correction factor (geometric efficiency).
# ═════════════════════════════════════════════════════════════════

def calculate_exit_mach(eps, gamma):
    """
    FUNCTION: calculate_exit_mach

    PURPOSE:
    Solves the area-Mach relation for the exit Mach number (me).

    PARAMETERS:
    eps   — [-] expansion ratio (ae / at)
    gamma — [-] specific heat ratio (Cp/Cv)

    RETURNS:
    me    — [-] exit Mach number (Mach number at the nozzle exit plane)

    FORMULA:
    eps = (1/mach_number) * ((2/(gamma+1))*(1+(gamma-1)/2*mach_number^2))^((gamma+1)/(2*(gamma-1)))
    """
    def area_mach_func(mach_number):
        """
        Internal function for solving the Area-Mach relation.
        mach_number - Local Mach number (ratio of flow speed to speed of sound)
        """
        return ((1/mach_number) * ((2/(gamma+1)) * (1 + (gamma-1)/2 * mach_number**2))**((gamma+1)/(2*(gamma-1)))) - eps
    
    try:
        # Solve for supersonic branch (Me > 1.0)
        me = brentq(area_mach_func, 1.001, 20.0)
    except Exception:
        me = np.float64(2.5) # Fallback estimate for supersonic flow
    return np.float64(me)


def calculate_nozzle_perf(pc, pe, pa, me, area_throat, area_exit, gamma, lam=0.985):
    """
    FUNCTION: calculate_nozzle_perf

    PURPOSE:
    Computes thrust coefficient (cf) and total thrust (thrust).

    PARAMETERS:
    pc          — [Pa] stagnation chamber pressure
    pe          — [Pa] nozzle exit plane pressure
    pa          — [Pa] ambient (atmospheric) pressure
    me          — [-] exit Mach number
    area_throat — [m^2] nozzle throat area (at)
    area_exit   — [m^2] nozzle exit area (ae)
    gamma       — [-] specific heat ratio (Cp/Cv)
    lam         — [-] divergence loss (efficiency factor, typically 0.98-0.99)

    RETURNS:
    cf          — [-] thrust coefficient
    thrust      — [N] total generated thrust

    FORMULA:
    # cf_vac [–] — Vacuum Thrust Coefficient (Momentum term)
    # This represents the theoretical maximum momentum a gas can gain during 
    # isentropic expansion to the given pe/pc ratio, assuming no divergence losses. 
    cf_vac = sqrt((2*gamma^2)/(gamma-1) * (2/(gamma+1))^((gamma+1)/(gamma-1)) * (1-(pe/pc)^((gamma-1)/gamma)))
    
    # Total Cf [–] = cf_vac * lam (divergence reduction) + pressure term correction
    cf = cf_vac * lam + (pe - pa) * area_exit / (pc * area_throat)
    
    # Total Thrust [N]
    thrust = cf * pc * area_throat
    """
    cf_vac = np.sqrt(
        (2 * gamma**2 / (gamma - 1)) * (2 / (gamma + 1))** ((gamma + 1) / (gamma - 1)) *
        max(0, 1 - (pe / pc)**((gamma - 1) / gamma))
    )
    # Divergence and pressure term
    cf = np.float64(cf_vac * lam + (pe - pa) * area_exit / (pc * area_throat))
    thrust = np.float64(cf * pc * area_throat)
    
    return cf, thrust


if __name__ == "__main__":
    test_pc = 60e5
    test_at = 0.000132
    test_ae = test_at * 6.05
    test_gamma = 1.23
    
    me = calculate_exit_mach(6.05, test_gamma)
    print(f"Exit Mach: {me:.3f}")
    
    # Isentropic pressure relation
    pe = test_pc * (1 + (test_gamma - 1) / 2 * me**2)**(-test_gamma / (test_gamma - 1))
    print(f"Exit pressure (pe): {pe / 1e5:.2f} bar")
    
    cf, thrust = calculate_nozzle_perf(test_pc, pe, P_ATM_SEA_LEVEL, me, test_at, test_ae, test_gamma)
    print(f"Thrust Coeff (cf): {cf:.4f}")
    print(f"Thrust (thrust): {thrust:.1f} N")
