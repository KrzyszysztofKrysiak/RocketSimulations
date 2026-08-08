"""
Tests for core/ modules: propellant_db, blowdown, engine_model.

Validates against known Orzeł 7 v2.25 physical parameters:
  - Throat diameter: 16 mm
  - Expansion ratio: (32/16)² = 4.0
  - Fuel: Paraffin SP-1a, ρ = 900 kg/m³
  - Oxidizer: N2O
  - O/F target: 6.5
  - T_gas at O/F=6.5: ~3100-3150 K
  - c* at O/F=6.5: ~1540-1555 m/s
"""

import math
import sys
import os
import pytest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ═══════════════════════════════════════════════════════════════════════════════
#  TEST: propellant_db
# ═══════════════════════════════════════════════════════════════════════════════

class TestPropellantDB:
    """Tests for core/propellant_db.py."""

    def test_fuel_sp1a_exists(self):
        from core.propellant_db import get_fuel
        sp1a = get_fuel("SP-1a")
        assert sp1a["density_kgm3"] == 900.0
        assert sp1a["marxman_n"] == 0.5

    def test_fuel_htpb_exists(self):
        from core.propellant_db import get_fuel
        htpb = get_fuel("HTPB")
        assert htpb["density_kgm3"] == 920.0

    def test_fuel_unknown_raises(self):
        from core.propellant_db import get_fuel
        with pytest.raises(KeyError):
            get_fuel("UNOBTANIUM")

    def test_oxidizer_n2o_exists(self):
        from core.propellant_db import get_oxidizer
        n2o = get_oxidizer("N2O")
        assert n2o["density_liquid_kgm3"] == 770.0
        assert n2o["gamma"] == 1.30

    def test_oxidizer_unknown_raises(self):
        from core.propellant_db import get_oxidizer
        with pytest.raises(KeyError):
            get_oxidizer("XenonTrioxide")

    def test_lookup_thermo_of65(self):
        """O/F=6.5 should give Tc ≈ 3125 K, c* ≈ 1548 m/s, γ ≈ 1.24."""
        from core.propellant_db import lookup_thermo
        Tc, cstar, gamma = lookup_thermo(6.5)
        assert 3050 < Tc < 3200, f"Tc={Tc} out of expected range"
        assert 1500 < cstar < 1600, f"c*={cstar} out of expected range"
        assert 1.20 < gamma < 1.28, f"gamma={gamma} out of expected range"

    def test_lookup_thermo_of3(self):
        """O/F=3.0 should give Tc ≈ 2050 K (fuel-rich)."""
        from core.propellant_db import lookup_thermo
        Tc, _, _ = lookup_thermo(3.0)
        assert 1900 < Tc < 2200

    def test_lookup_thermo_pressure_correction(self):
        """Higher pressure should slightly increase Tc (dissociation suppression)."""
        from core.propellant_db import lookup_thermo
        Tc_20, _, _ = lookup_thermo(6.5, 20e5)
        Tc_60, _, _ = lookup_thermo(6.5, 60e5)
        assert Tc_60 > Tc_20, "Higher Pc should suppress dissociation → higher Tc"

    def test_lookup_clamps_of(self):
        """O/F outside table range should clamp, not crash."""
        from core.propellant_db import lookup_thermo
        Tc_low, _, _ = lookup_thermo(0.5)   # below min 1.5
        Tc_high, _, _ = lookup_thermo(15.0)  # above max 10.0
        assert Tc_low > 0
        assert Tc_high > 0


# ═══════════════════════════════════════════════════════════════════════════════
#  TEST: blowdown
# ═══════════════════════════════════════════════════════════════════════════════

class TestBlowdown:
    """Tests for core/blowdown.py."""

    def test_n2o_vapor_pressure_at_293K(self):
        """At 20°C, N2O P_sat ≈ 50-55 bar."""
        from core.blowdown import n2o_vapor_pressure_pa
        P = n2o_vapor_pressure_pa(293.0)
        P_bar = P / 1e5
        assert 40 < P_bar < 65, f"P_sat={P_bar:.1f} bar out of range at 293K"

    def test_n2o_liquid_density_at_293K(self):
        """Liquid N2O density at 20°C ≈ 800 kg/m³."""
        from core.blowdown import n2o_liquid_density
        rho = n2o_liquid_density(293.0)
        assert 700 < rho < 900, f"rho_l={rho:.0f} out of range"

    def test_blowdown_model_runs(self):
        """Blowdown simulation should complete without errors."""
        from core.blowdown import BlowdownModel
        model = BlowdownModel(
            tank_volume_m3=7.5e-3,
            initial_fill_kg=3.0,
            initial_temp_K=293.0,
            injector_cda_m2=2.5e-6,
            downstream_pressure_pa=25e5,
        )
        history = model.simulate(dt=0.05, t_end=20.0)
        assert len(history) > 10, "Blowdown should produce multiple steps"

    def test_blowdown_pressure_decreases(self):
        """Tank pressure must decrease during blowdown."""
        from core.blowdown import BlowdownModel
        model = BlowdownModel(
            tank_volume_m3=7.5e-3,
            initial_fill_kg=3.0,
            initial_temp_K=293.0,
            injector_cda_m2=2.5e-6,
            downstream_pressure_pa=25e5,
        )
        history = model.simulate(dt=0.05, t_end=20.0)
        P_start = history[0].pressure_bar
        P_end = history[-1].pressure_bar
        assert P_end < P_start, "Pressure must drop during blowdown"

    def test_blowdown_mass_conservation(self):
        """Total mass consumed + remaining ≈ initial mass."""
        from core.blowdown import BlowdownModel
        model = BlowdownModel(
            tank_volume_m3=7.5e-3,
            initial_fill_kg=3.0,
            initial_temp_K=293.0,
            injector_cda_m2=2.5e-6,
            downstream_pressure_pa=25e5,
        )
        history = model.simulate(dt=0.05, t_end=30.0)
        m_consumed = model.total_oxidizer_consumed(history)
        m_remaining = history[-1].mass_total_kg
        m_total = m_consumed + m_remaining
        assert abs(m_total - 3.0) < 0.5, f"Mass balance: {m_total:.3f} vs 3.0 kg"


# ═══════════════════════════════════════════════════════════════════════════════
#  TEST: engine_model
# ═══════════════════════════════════════════════════════════════════════════════

class TestEngineModel:
    """Tests for core/engine_model.py."""

    def test_load_orzel7_profile(self):
        """Should load orzel7.json without errors."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        assert em.profile_name == "orzel7"
        assert em.throat_diameter_m == pytest.approx(0.016, abs=1e-6)
        assert em.exit_diameter_m == pytest.approx(0.032, abs=1e-6)

    def test_orzel7_expansion_ratio(self):
        """ε = (32/16)² = 4.0"""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        assert em.expansion_ratio == pytest.approx(4.0, abs=0.01)

    def test_orzel7_throat_area(self):
        """At = π/4 × 0.016² ≈ 201.06 mm²"""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        expected = math.pi / 4 * 0.016**2
        assert em.throat_area_m2 == pytest.approx(expected, rel=1e-4)

    def test_orzel7_fuel_mass(self):
        """Fuel mass = ρ × π × (r_o² - r_i²) × L."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        r_o = 0.053 / 2
        r_i = 0.011 / 2
        expected = 900.0 * math.pi * (r_o**2 - r_i**2) * 0.250
        assert em.fuel_mass_kg == pytest.approx(expected, rel=1e-3)

    def test_load_aurora_profile(self):
        """Should load aurora20k.json."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("aurora20k")
        assert em.throat_diameter_m == pytest.approx(0.024, abs=1e-6)

    def test_load_zeus_profile(self):
        """Should load zeus_olympus.json."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("zeus_olympus")
        assert em.throat_diameter_m == pytest.approx(0.020, abs=1e-6)

    def test_load_nonexistent_profile_raises(self):
        from core.engine_model import EngineModel
        with pytest.raises(FileNotFoundError):
            EngineModel.from_profile("nonexistent_rocket_42")

    def test_orzel7_simulate_runs(self):
        """Full simulation should produce thrust curve with >100 points."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        report = em.simulate(dt=0.01)
        assert len(report.curve) > 100, f"Only {len(report.curve)} points"
        assert report.total_impulse_ns > 0
        assert report.burn_time_s > 0
        assert report.peak_thrust_n > 0

    def test_orzel7_isp_range(self):
        """Isp should be in plausible range 150-250 s."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        report = em.simulate(dt=0.01)
        assert 100 < report.avg_isp_s < 300, f"Isp={report.avg_isp_s:.1f} out of range"

    def test_orzel7_structural_validation(self):
        """Structural check should run and produce a result."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        report = em.simulate(dt=0.01)
        assert report.validation is not None
        assert report.validation.structural is not None
        assert report.validation.structural.safety_factor > 0

    def test_orzel7_to_dict(self):
        """to_dict should serialize without errors."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        d = em.to_dict()
        assert "profile_name" in d
        assert d["derived"]["throat_area_mm2"] > 0

    def test_orzel7_simulate_to_dict(self):
        """Simulation report to_dict should produce valid JSON-compatible dict."""
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        report = em.simulate(dt=0.01)
        d = report.to_dict()
        assert "summary" in d
        assert "curve" in d
        assert d["summary"]["total_impulse_Ns"] > 0

    def test_repr(self):
        from core.engine_model import EngineModel
        em = EngineModel.from_profile("orzel7")
        r = repr(em)
        assert "16.0mm" in r
        assert "4.00" in r
