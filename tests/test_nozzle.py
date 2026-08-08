"""
Tests for core/nozzle.py — isentropic de Laval nozzle model.
Run: pytest tests/test_nozzle.py -v
"""

import math
import pytest
from mathsim.core.nozzle import NozzleGeometry, NozzleModel


class TestNozzleGeometry:
    """Test NozzleGeometry properties."""

    def test_throat_area_13mm(self):
        """Confirm throat area for 13mm throat (test config)."""
        geom = NozzleGeometry(
            throat_diameter_m=0.013,
            chamber_diameter_m=0.050,
            exit_diameter_m=0.030,  # placeholder
            conv_half_angle_deg=45.0,
            div_half_angle_deg=15.0,
        )
        expected = math.pi / 4 * 0.013**2
        assert abs(geom.throat_area - expected) < 1e-10
        assert abs(geom.throat_area - 1.3273e-4) < 1e-7

    def test_area_ratio_gt_1(self):
        """Area ratio must be > 1 (exit > throat)."""
        geom = NozzleGeometry(
            throat_diameter_m=0.013,
            chamber_diameter_m=0.050,
            exit_diameter_m=0.030,
            conv_half_angle_deg=45.0,
            div_half_angle_deg=15.0,
        )
        assert geom.area_ratio > 1.0

    def test_contraction_ratio_50mm_chamber(self):
        """50mm chamber / 13mm throat → contraction ratio ~14.8."""
        geom = NozzleGeometry(
            throat_diameter_m=0.013,
            chamber_diameter_m=0.050,
            exit_diameter_m=0.030,
            conv_half_angle_deg=45.0,
            div_half_angle_deg=15.0,
        )
        expected_cr = (0.050 / 0.013) ** 2
        assert abs(geom.contraction_ratio - expected_cr) < 0.01


class TestIsentropicRelations:
    """Test isentropic flow equations against analytical references."""

    model = NozzleModel()

    def test_area_mach_at_throat_is_unity(self):
        """At M=1, A/A* must equal 1.0."""
        ratio = self.model.area_mach_ratio(1.0, gamma=1.4)
        assert abs(ratio - 1.0) < 1e-10

    @pytest.mark.parametrize("gamma,M,expected_A_Astar", [
        (1.4, 2.0, 1.6875),   # standard air value
        (1.4, 3.0, 4.2346),   # NACA table reference
    ])
    def test_area_mach_reference_values(self, gamma, M, expected_A_Astar):
        """Validate area-Mach relation against NACA isentropic tables."""
        result = self.model.area_mach_ratio(M, gamma)
        assert abs(result - expected_A_Astar) < 0.001, \
            f"A/A* mismatch: got {result:.4f}, expected {expected_A_Astar}"

    def test_mach_from_area_ratio_supersonic(self):
        """Invert A/A* for known M=2, γ=1.4."""
        eps = self.model.area_mach_ratio(2.0, 1.4)
        M_back = self.model.mach_from_area_ratio(eps, 1.4, subsonic=False)
        assert abs(M_back - 2.0) < 1e-5

    def test_mach_from_area_ratio_area_equals_1(self):
        """A/A* = 1.0 → M = 1.0 (throat condition)."""
        M = self.model.mach_from_area_ratio(1.0, 1.4, subsonic=False)
        assert abs(M - 1.0) < 1e-6

    def test_pressure_ratio_at_mach1(self):
        """P/P0 at M=1 for γ=1.4 → (2/(γ+1))^(γ/(γ-1)) = 0.5283."""
        pr = self.model.p_ratio(1.0, 1.4)
        assert abs(pr - 0.5283) < 0.001

    def test_divergence_correction_factor(self):
        """λ = (1 + cos 15°)/2 ≈ 0.9830 for 15° half-angle."""
        lam = self.model.divergence_correction(15.0)
        assert abs(lam - (1 + math.cos(math.radians(15))) / 2) < 1e-10


class TestNozzleCalculation:
    """Integration tests — full nozzle flow calculation."""

    model = NozzleModel()

    def _base_geom(self, eps: float = 8.0, div_angle: float = 15.0):
        """Return test geometry. Exit diameter derived from eps."""
        At = math.pi / 4 * 0.013**2
        Ae = At * eps
        de = math.sqrt(4 * Ae / math.pi)
        return NozzleGeometry(
            throat_diameter_m=0.013,
            chamber_diameter_m=0.050,
            exit_diameter_m=de,
            conv_half_angle_deg=45.0,
            div_half_angle_deg=div_angle,
        )

    def test_exit_mach_greater_than_1(self):
        """Exit must be supersonic."""
        geom = self._base_geom(eps=8.0)
        result = self.model.calculate(geom, gamma=1.24, chamber_pressure_pa=30e5,
                                      chamber_temperature_k=3000.0)
        assert result.exit_mach > 1.0

    def test_exit_pressure_less_than_chamber(self):
        """Exit pressure must be < chamber pressure."""
        geom = self._base_geom(eps=8.0)
        result = self.model.calculate(geom, gamma=1.24, chamber_pressure_pa=30e5,
                                      chamber_temperature_k=3000.0)
        assert result.exit_pressure_pa < 30e5

    def test_cf_vacuum_positive(self):
        """Vacuum Cf must be positive."""
        geom = self._base_geom(eps=8.0)
        result = self.model.calculate(geom, gamma=1.24, chamber_pressure_pa=30e5,
                                      chamber_temperature_k=3000.0)
        assert result.thrust_coeff_vac > 0

    def test_cf_sl_less_than_cf_vac(self):
        """Sea-level Cf < vacuum Cf (ambient back-pressure reduces thrust)."""
        geom = self._base_geom(eps=8.0)
        result = self.model.calculate(geom, gamma=1.24, chamber_pressure_pa=30e5,
                                      chamber_temperature_k=3000.0)
        assert result.thrust_coeff_sl < result.thrust_coeff_vac

    def test_larger_eps_gives_higher_cf_vac(self):
        """Higher area ratio → higher vacuum Cf (more expansion)."""
        geom_small = self._base_geom(eps=4.0)
        geom_large = self._base_geom(eps=12.0)
        r_small = self.model.calculate(geom_small, 1.24, 30e5, 3000.0)
        r_large = self.model.calculate(geom_large, 1.24, 30e5, 3000.0)
        assert r_large.thrust_coeff_vac > r_small.thrust_coeff_vac

    def test_overexpanded_at_high_eps_sea_level(self):
        """Very high area ratio at sea level → overexpanded (Pe < Pa)."""
        geom = self._base_geom(eps=50.0)
        result = self.model.calculate(geom, 1.24, 30e5, 3000.0,
                                      ambient_pressure_pa=101325.0)
        assert result.is_overexpanded

    def test_exit_velocity_positive_when_r_given(self):
        """Exit velocity must be > 0 when R_specific is provided."""
        geom = self._base_geom(eps=8.0)
        result = self.model.calculate(geom, 1.24, 30e5, 3000.0,
                                      r_specific=320.0)
        assert result.exit_velocity_ms > 0
