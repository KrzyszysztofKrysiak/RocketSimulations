import sys
import os
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "ZORZA" in response.json()["message"]

def test_engine_simulate_valid_payload():
    payload = {
        "name": "TestProfile",
        "propulsion": {
            "engine_type": "Blow-down Hybrid (Al 6082-T6)",
            "oxidizer": "N2O",
            "fuel": "Paraffin SP-1a",
            "initial_pressure_bar": 35.0,
            "target_burn_time_s": 4.8,
            "OF_ratio": 6.0,
            "c_star_ms": 1540.0,
            "T_gas_K": 3100.0
        },
        "grain": {
            "length_mm": 102.0,
            "outer_diameter_mm": 53.0,
            "initial_port_diameter_mm": 11.0,
            "density_kgm3": 900.0,
            "regression_a": 0.155e-3,
            "regression_n": 0.5
        },
        "nozzle": {
            "throat_diameter_mm": 16.0,
            "exit_diameter_mm": 32.0,
            "d_inlet_mm": 25.0,
            "l_conv_mm": 12.0,
            "l_div_mm": 41.0,
            "convergence_half_angle_deg": 45.0,
            "divergence_half_angle_deg": 15.0
        },
        "tank": {
            "volume_L": 3.57,
            "oxidizer_mass_kg": 1.156,
            "ullage_fraction": 0.58,
            "initial_temperature_K": 303.15,
            "gamma_N2O": 1.30
        }
    }
    response = client.post("/engine/simulate", json=payload)
    if response.status_code != 200:
        print(response.json())
    assert response.status_code == 200
    data = response.json()
    assert data["profile"] == "TestProfile"
    assert "summary" in data
    assert data["summary"]["total_impulse_Ns"] > 0
    assert len(data["curve"]) > 0

def test_engine_simulate_invalid_payload():
    # Sending missing required fields
    payload = {"name": "Test"}
    response = client.post("/engine/simulate", json=payload)
    assert response.status_code == 422 # Unprocessable Entity
    
def test_projects_list():
    response = client.get("/projects/")
    assert response.status_code == 200
    data = response.json()
    assert "projects" in data
    # We should have orzel7 saved
    assert "orzel7" in data["projects"]

def test_get_project():
    response = client.get("/projects/orzel7")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "ORZEŁ 7"
