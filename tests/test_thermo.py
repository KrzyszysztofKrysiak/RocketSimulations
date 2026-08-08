"""
FILE: test_thermo.py
AUTHOR: Antigravity AI
DATE: 2026-04-16
VERSION: 1.0

DESCRIPTION:
Unit tests for the thermodynamics module (fuel_grain and energy).
Verifies regression rates and combustion calculations.

DEPENDENCIES:
pytest
numpy
thermodynamics/fuel_grain.py
thermodynamics/energy.py
"""

import numpy as np
import sys
import os

# Add parent directory to path to allow imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from thermodynamics.fuel_grain import calculate_port_area, calculate_regression_rate
from thermodynamics.energy import get_combustion_properties

def test_port_area():
    """Verifies that area calculation matches pi * r^2."""
    radius = 0.010 # 10 mm
    expected = np.pi * (0.010 ** 2)
    assert np.isclose(calculate_port_area(radius), expected)

def test_regression_rate_values():
    """Verifies regression rate calculation for known N2O/Paraffin values."""
    mox = 0.5 # kg/s
    rad = 0.010
    a = 0.155e-3
    n = 0.5
    
    # G_ox = 0.5 / (pi * 0.01^2) = 0.5 / 0.00031415 = 1591.5 kg/(m2*s)
    # rdot = a * (1591.5)^0.5 = 0.155e-3 * 39.89 = 0.00618 m/s = 6.18 mm/s
    rdot = calculate_regression_rate(mox, rad, a, n)
    assert np.isclose(rdot * 1000, 6.18, atol=0.1)

def test_combustion_interpolation():
    """Tests if OF=3.0 results in reference values at 20 bar."""
    of = 3.0
    p = 20e5 # 20 bar
    tc, cstar, gamma = get_combustion_properties(of, p)
    
    # Check against reference constants in energy.py
    assert np.isclose(tc, 2050.0)
    assert np.isclose(cstar, 1300.0)
    assert np.isclose(gamma, 1.19)

if __name__ == "__main__":
    print("Running manual tests...")
    test_port_area()
    test_regression_rate_values()
    test_combustion_interpolation()
    print("All tests passed!")
