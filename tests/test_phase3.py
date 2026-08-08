"""
Tests for Phase 3 core modules:
grain_geometry, ballistics, flight_sim, stability, cad_export.
"""

import sys
import os
import pytest
import numpy as np

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_grain_geometry_bates():
    from core.grain_geometry import BatesGeometry
    # OD=53mm, ID=11mm, L=250mm
    grain = BatesGeometry(outer_diameter_m=0.053, length_m=0.250, initial_port_diameter_m=0.011)
    
    # Area at web=0 (r=5.5mm) -> A = 2*pi*0.0055*0.250
    a_start = grain.get_burn_area(0.0)
    assert a_start == pytest.approx(0.008639, rel=1e-3)
    
    # Area at web=10mm (r=15.5mm)
    a_mid = grain.get_burn_area(0.010)
    assert a_mid > a_start
    
    classification = grain.classify_burn_profile(0.021) # max web is 21mm (26.5 - 5.5)
    assert classification == "Progressive"

def test_flight_sim_atmosphere():
    from core.flight_sim import FlightSimulator
    sim = FlightSimulator(dry_mass_kg=10.0, wet_mass_kg=15.0, reference_area_m2=0.01)
    rho, P, a = sim.get_atmosphere(0.0)
    assert rho == pytest.approx(1.225)
    assert P == pytest.approx(101325.0)

def test_flight_sim_execution():
    from core.flight_sim import FlightSimulator
    sim = FlightSimulator(dry_mass_kg=10.0, wet_mass_kg=15.0, reference_area_m2=0.01)
    
    # Fake thrust curve: 1000N for 3 seconds
    t_curve = np.linspace(0, 3, 30)
    f_curve = np.ones_like(t_curve) * 1000.0
    
    history = sim.simulate(t_curve, f_curve, dt=0.05)
    assert len(history) > 10
    
    milestones = sim.extract_milestones(history)
    assert milestones is not None
    assert milestones.apogee_altitude_m > 0
    assert milestones.max_velocity_ms > 0

def test_stability_analyzer():
    from core.stability import StabilityAnalyzer, Nosecone, BodyTube, FinSet
    
    analyzer = StabilityAnalyzer(reference_diameter_m=0.1)
    
    # Nosecone
    analyzer.add_component(Nosecone(name="NC", mass_kg=1.0, cg_position_m=0.3, length_m=0.6, base_diameter_m=0.1))
    
    # Body Tube
    analyzer.add_component(BodyTube(name="BT", mass_kg=3.0, cg_position_m=1.0, length_m=1.4, outer_diameter_m=0.1))
    
    # Fins
    analyzer.add_component(FinSet(name="Fins", mass_kg=0.5, cg_position_m=1.8, num_fins=4, root_chord_m=0.2, tip_chord_m=0.1, span_m=0.1, sweep_length_m=0.1))
    
    report = analyzer.analyze()
    
    assert report.total_mass_kg == 4.5
    assert report.cg_m > 0.0
    assert report.cp_m > 0.0
    assert report.stability_margin_calibers > 0.0
    
def test_cad_export_creates_files(tmp_path):
    from core.cad_export import CADExporter
    exporter = CADExporter(output_dir=str(tmp_path))
    
    dxf_path = exporter.export_nozzle_dxf("test_nozzle", 16, 32, 25, 12, 41)
    assert os.path.exists(dxf_path)
    
    txt_path = exporter.generate_machining_instructions("test_instr", {"d_inlet": 25})
    assert os.path.exists(txt_path)
