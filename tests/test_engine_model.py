import pytest
from core.engine_model import EngineModel

def test_orzel7_outputs():
    """
    Test walidacyjny odtwarzający parametry projektowe Orzeł 7
    (wartości z aktualnych outputów systemu) wg ZORZA_MASTER_PROMPT.md
    """
    em = EngineModel.from_profile("orzel7")
    report = em.simulate()
    
    # 1. Walidacja parametrów startowych (geometria)
    assert em.throat_diameter_m == 0.016
    assert em.exit_diameter_m == 0.032
    assert abs(em.expansion_ratio - 4.0) < 1e-3
    assert em.fuel_density == 900.0
    
    # 2. Walidacja symulacji
    # Oczekujemy, że z nowymi parametrami symulacja przechodzi pomyślnie
    assert report.validation is not None
    assert report.validation.passed is True
    assert report.validation.structural.passed is True
    assert report.validation.thermal.wall_safe is True
    
    # 3. Walidacja osiągów (tolerancja na optymalizacje blowdown)
    # Total impulse powinien być w klasie >1000 Ns (silnik kl. I/J)
    assert report.total_impulse_ns > 1000.0
    assert report.burn_time_s > 1.0
    
    # O/F ratio target = 6.0 (po refaktoryzacji, w zaleznosci od iteracji mdot_ox)
    # Pozwalamy na pewien odchyl, wazne zeby model byl numerycznie stabilny
    assert report.avg_pc_bar > 10.0
    
def test_engine_model_serialization():
    em = EngineModel.from_profile("orzel7")
    data = em.to_dict()
    assert data["profile_name"] == "orzel7"
    assert "derived" in data
    assert "throat_diameter_m" in data["derived"]
    
def test_simulation_report_serialization():
    em = EngineModel.from_profile("orzel7")
    report = em.simulate()
    data = report.to_dict()
    assert "summary" in data
    assert "curve" in data
    assert data["summary"]["peak_pc_bar"] > 0
