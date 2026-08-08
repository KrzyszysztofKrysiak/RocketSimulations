"""
Math Simulations — Physical Constants (Unified)
All values in SI units unless noted.

Merged from:
  - root/constants.py (legacy)
  - mathsim/utils/constants.py (original)

Reference: ZORZA v2.25 engineering documentation
"""

import numpy as np

# ── Universal Constants ───────────────────────────────────────────────────────
R_UNIVERSAL: float = 8.314462618        # [J/(mol·K)]  Universal gas constant
G0: float = 9.80665                     # [m/s²]       Standard gravity (ISP ref)
STEFAN_BOLTZMANN: float = 5.670374e-8   # [W/(m²·K⁴)]  Stefan-Boltzmann constant
BOLTZMANN: float = 1.380649e-23         # [J/K]         Boltzmann constant

# ── Standard Atmosphere (sea level) ──────────────────────────────────────────
P_ATM: float = 101_325.0               # [Pa]     Atmospheric pressure
T_STD: float = 288.15                  # [K]      Standard temperature
RHO_AIR: float = 1.225                 # [kg/m³]  Air density at sea level

# ── Material Densities ───────────────────────────────────────────────────────
RHO_PARAFFIN_SP1A: float = 900.0       # [kg/m³]  Paraffin wax SP-1a
RHO_STEEL_304: float = 7900.0          # [kg/m³]  Stainless steel 304
RHO_ALU_6061: float = 2700.0           # [kg/m³]  Aluminum 6061-T6

# ── Propellant Identifiers ────────────────────────────────────────────────────
PROPELLANT_FUEL_PARAFFIN = "paraffin"
PROPELLANT_OX_N2O = "N2O"

# ── Unit Conversion Helpers ───────────────────────────────────────────────────
BAR_TO_PA: float = 1e5                 # 1 bar = 100 000 Pa
PSI_TO_PA: float = 6_894.757           # 1 psi = 6894.76 Pa
MM_TO_M: float = 1e-3                  # 1 mm  = 0.001 m
