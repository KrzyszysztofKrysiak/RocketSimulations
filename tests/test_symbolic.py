"""
Tests for ai/symbolic.py — SymPy symbolic engine validation.
Run: pytest tests/test_symbolic.py -v
"""

import math
import pytest
from mathsim.ai.symbolic import SymbolicEngine


class TestSymbolicEngine:
    eng = SymbolicEngine()

    def test_pressure_ratio_at_mach1(self):
        """Symbolic P/P0 at M=1, γ=1.4 must equal ~0.5283."""
        import sympy as sp
        expr = self.eng.pressure_ratio()
        val = float(expr.subs({self.eng.gamma: 1.4, self.eng.M: 1.0}))
        assert abs(val - 0.5283) < 0.001

    def test_area_mach_at_mach1_is_unity(self):
        """Symbolic A/A* at M=1 must equal 1.0."""
        import sympy as sp
        expr = self.eng.area_mach_ratio()
        val = float(expr.subs({self.eng.gamma: 1.4, self.eng.M: 1.0}))
        assert abs(val - 1.0) < 1e-8

    def test_latex_export_not_empty(self):
        """LaTeX export must return a non-empty string."""
        expr = self.eng.thrust_coefficient_expression()
        tex = self.eng.to_latex(expr)
        assert len(tex) > 10
        assert "\\[" in tex

    def test_validate_nozzle_low_error(self):
        """
        Symbolic vs numeric Cf — error must be < 0.1%.
        Using eps=8.0, γ=1.24 (paraffin/N2O region).
        """
        result = self.eng.validate_nozzle(gamma=1.24, eps=8.0, Pc=30e5)
        assert result["error_pct"] < 0.1, \
            f"Symbolic/numeric mismatch: {result['error_pct']:.4f}%"

    def test_print_equations_runs(self):
        """print_equations() must not raise."""
        self.eng.print_equations()
