"""
ZORZA System — API Pydantic Models
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional


# ── REQUEST MODELS ────────────────────────────────────────────────────────────

class EngineProfileRequest(BaseModel):
    """Payload for engine simulation."""
    profile_name: Optional[str] = "custom"
    parameters: Dict[str, Any] = Field(
        ...,
        description="Nested configuration matching orzel7.json structure"
    )

class EngineCompareRequest(BaseModel):
    """Payload for comparing two variants."""
    variant_a: EngineProfileRequest
    variant_b: EngineProfileRequest

class FlightSimRequest(BaseModel):
    """Payload for flight simulation."""
    dry_mass_kg: float = Field(..., gt=0)
    wet_mass_kg: float = Field(..., gt=0)
    reference_area_m2: float = Field(..., gt=0)
    cd_profile: float = Field(0.5, gt=0)
    thrust_curve_t: List[float]
    thrust_curve_F: List[float]

class RocketComponentInput(BaseModel):
    type: str = Field(..., description="Nosecone, BodyTube, FinSet, Engine, Parachute, Electronics")
    name: str
    mass_kg: float = Field(..., ge=0)
    cg_position_m: float = Field(..., ge=0)
    # Extra fields depending on type
    length_m: Optional[float] = None
    outer_diameter_m: Optional[float] = None
    base_diameter_m: Optional[float] = None
    shape: Optional[str] = None
    num_fins: Optional[int] = None
    root_chord_m: Optional[float] = None
    tip_chord_m: Optional[float] = None
    span_m: Optional[float] = None
    sweep_length_m: Optional[float] = None

class StabilityRequest(BaseModel):
    reference_diameter_m: float = Field(..., gt=0)
    components: List[RocketComponentInput]

class CadExportRequest(BaseModel):
    component_type: str = Field(..., description="'nozzle', 'grain', or 'body'")
    filename: str = "export"
    parameters: Dict[str, Any]

class BlowdownRequest(BaseModel):
    tank_volume_L: float = Field(..., gt=0)
    initial_fill_kg: float = Field(..., gt=0)
    initial_temp_K: float = Field(293.0, gt=180)
    injector_cda_mm2: float = Field(..., gt=0)
    downstream_pressure_bar: float = Field(..., ge=0)


# ── RESPONSE MODELS ───────────────────────────────────────────────────────────

class SimulationSummary(BaseModel):
    total_impulse_Ns: float
    burn_time_s: float
    peak_thrust_N: float
    avg_thrust_N: float
    avg_isp_s: float
    avg_of: float
    avg_pc_bar: float
    peak_pc_bar: float
    nfpa_class: str
    required_cda_mm2: Optional[float] = None
    required_tank_volume_L: Optional[float] = None
    required_ullage_L: Optional[float] = None

class SimulationPoint(BaseModel):
    t: float
    F: float
    Pc: float
    OF: float
    Isp: float
    mdot: float
    mdot_ox: Optional[float] = None
    d_port: float
    tank_pc: Optional[float] = None
    tank_temp: Optional[float] = None

class EngineSimulationResponse(BaseModel):
    profile: str
    summary: SimulationSummary
    curve: List[SimulationPoint]

class FlightMilestones(BaseModel):
    apogee_altitude_m: float
    max_velocity_ms: float
    max_acceleration_G: float
    burnout_altitude_m: float
    max_q_Pa: float

class FlightTrajectoryPoint(BaseModel):
    t: float
    h: float
    v: float
    a: float
    q: float

class FlightSimulationResponse(BaseModel):
    milestones: FlightMilestones
    trajectory: List[FlightTrajectoryPoint]

class StabilityResponse(BaseModel):
    total_mass_kg: float
    cg_m: float
    cp_m: float
    stability_margin_calibers: float
    is_stable: bool
    status_text: str

class CadExportResponse(BaseModel):
    status: str
    filepath: str
    message: str
