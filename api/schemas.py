from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class PropulsionConfig(BaseModel):
    engine_type: str = Field("Blow-down Hybrid", description="Engine type string")
    oxidizer: str = Field("N2O", description="Oxidizer name in propellant_db")
    fuel: str = Field("Paraffin SP-1a", description="Fuel name in propellant_db")
    initial_pressure_bar: float = Field(..., description="Target initial chamber pressure [bar]")
    target_burn_time_s: float = Field(..., description="Target burn time [s]")
    OF_ratio: float = Field(..., description="Target Oxidizer-to-Fuel ratio")
    c_star_ms: float = Field(1540.0, description="Characteristic velocity [m/s]")
    T_gas_K: float = Field(3100.0, description="Gas temperature [K]")

class GrainConfig(BaseModel):
    length_mm: float = Field(..., description="Grain length [mm]")
    outer_diameter_mm: float = Field(..., description="Grain outer diameter [mm]")
    initial_port_diameter_mm: float = Field(..., description="Grain initial port diameter [mm]")
    density_kgm3: float = Field(900.0, description="Fuel density [kg/m³]")
    regression_a: float = Field(0.155e-3, description="Marxman regression coefficient 'a'")
    regression_n: float = Field(0.5, description="Marxman regression exponent 'n'")
    comment: Optional[str] = None

class NozzleConfig(BaseModel):
    throat_diameter_mm: float = Field(..., description="Throat diameter [mm]")
    exit_diameter_mm: float = Field(..., description="Exit diameter [mm]")
    d_inlet_mm: float = Field(25.0, description="Inlet diameter [mm]")
    l_conv_mm: float = Field(12.0, description="Convergent section length [mm]")
    l_div_mm: float = Field(41.0, description="Divergent section length [mm]")
    convergence_half_angle_deg: float = Field(45.0, description="Convergence half angle [deg]")
    divergence_half_angle_deg: float = Field(15.0, description="Divergence half angle [deg]")

class TankConfig(BaseModel):
    volume_L: float = Field(..., description="Tank total volume [L]")
    oxidizer_mass_kg: float = Field(..., description="Initial N2O mass [kg]")
    ullage_fraction: float = Field(0.58, description="Initial ullage volume fraction")
    initial_temperature_K: float = Field(293.15, description="Initial N2O temperature [K]")
    gamma_N2O: float = Field(1.30, description="Adiabatic exponent for N2O")
    comment: Optional[str] = None

class StructureConfig(BaseModel):
    tube_material: str = Field("Al6082-T6", description="Combustion chamber material")
    tube_od_mm: float = Field(60.0, description="Tube outer diameter [mm]")
    tube_id_mm: float = Field(57.0, description="Tube inner diameter [mm]")
    wall_thickness_mm: float = Field(1.5, description="Wall thickness [mm]")
    liner_thickness_mm: float = Field(2.0, description="Liner thickness [mm]")
    sigma_yield_MPa: float = Field(276.0, description="Yield strength [MPa]")
    liner_alpha_m2s: float = Field(1.42e-7, description="Liner thermal diffusivity [m²/s]")
    tank_od_mm: float = Field(56.0, description="Tank outer diameter [mm]")
    tank_id_mm: float = Field(53.0, description="Tank inner diameter [mm]")
    tank_length_mm: float = Field(1618.0, description="Tank length [mm]")
    comment: Optional[str] = None
    
class InjectorConfig(BaseModel):
    type: str = Field("showerhead", description="Injector type")
    Cd: float = Field(0.65, description="Discharge coefficient")
    A_orifice_mm2: float = Field(..., description="Total orifice area [mm²]")
    n_holes: int = Field(4, description="Number of holes")
    d_hole_mm: float = Field(1.48, description="Hole diameter [mm]")
    plumbing_size: str = Field("3/8 BSP", description="Plumbing standard size")
    plumbing_id_mm: float = Field(9.525, description="Plumbing inner diameter [mm]")
    plumbing_length_mm: float = Field(50.0, description="Plumbing length [mm]")
    v_fluid_ms: float = Field(4.37, description="Fluid velocity in plumbing [m/s]")
    delay_ms: float = Field(11.4, description="Dribble volume delay [ms]")
    comment: Optional[str] = None

class SimulationConfig(BaseModel):
    dt: float = Field(0.005, description="Simulation timestep [s]")
    igniter_tau: float = Field(0.2, description="Igniter time constant [s]")

class IgnitionSequenceConfig(BaseModel):
    tau_ignition_s: float = Field(0.20, description="Ignition delay [s]")
    tau_pre_chamber_s: float = Field(0.5, description="Pre-chamber delay [s]")
    alpha_pre_chamber: float = Field(0.35, description="Pre-chamber alpha")
    tau_post_chamber_s: float = Field(0.25, description="Post-chamber delay [s]")
    T_ox_inject_K: float = Field(283.0, description="Oxidizer injection temp [K]")

class EngineProfileRequest(BaseModel):
    name: str = Field("custom_engine", description="Profile name")
    version: Optional[str] = None
    propulsion: PropulsionConfig
    grain: GrainConfig
    nozzle: NozzleConfig
    tank: TankConfig
    injector: Optional[InjectorConfig] = None
    structure: Optional[StructureConfig] = None
    ignition_sequence: Optional[IgnitionSequenceConfig] = None
    simulation: Optional[SimulationConfig] = None

# ---- Response Schemas ----

class SimulationPoint(BaseModel):
    t: float
    F: float
    Pc: float
    OF: float
    Isp: float
    mdot: float
    mdot_ox: float
    d_port: float
    tank_pc: float
    tank_temp: float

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
    required_cda_mm2: float
    required_tank_volume_L: float
    required_ullage_L: float

class StructuralCheckResponse(BaseModel):
    material: str
    sigma_yield_pa: float
    sigma_hoop_pa: float
    safety_factor: float
    wall_thickness_m: float
    inner_radius_m: float
    peak_pressure_pa: float
    passed: bool

class ThermalCheckResponse(BaseModel):
    wall_thickness_m: float
    liner_thickness_m: float
    burn_time_s: float
    penetration_depth_m: float
    alpha_m2s: float
    wall_safe: bool

class ValidationReportResponse(BaseModel):
    structural: Optional[StructuralCheckResponse] = None
    thermal: Optional[ThermalCheckResponse] = None
    errors: List[str]
    warnings: List[str]
    passed: bool

class SimulationReportResponse(BaseModel):
    profile: str
    summary: SimulationSummary
    curve: List[SimulationPoint]
    validation: Optional[ValidationReportResponse] = None
