from fastapi import APIRouter, HTTPException
from api.schemas import EngineProfileRequest, SimulationReportResponse, ValidationReportResponse, StructuralCheckResponse, ThermalCheckResponse
from core.engine_model import EngineModel

router = APIRouter(prefix="/engine", tags=["Engine Simulation"])

@router.post("/simulate", response_model=SimulationReportResponse)
async def simulate_engine(profile: EngineProfileRequest):
    """
    Run the full engine simulation for a given profile.
    """
    try:
        # Convert Pydantic model to dictionary, then build EngineModel
        profile_dict = profile.model_dump(exclude_none=True)
        em = EngineModel.from_dict(profile_dict)
        
        # Run simulation
        report = em.simulate()
        
        # We need to construct the response, but our `report.to_dict()` is very close to `SimulationReportResponse`.
        report_dict = report.to_dict()
        
        # However, report_dict validation object from core model needs mapping if present
        validation_data = None
        if report.validation:
            struct_data = None
            if report.validation.structural:
                s = report.validation.structural
                struct_data = StructuralCheckResponse(
                    material=s.material,
                    sigma_yield_pa=s.sigma_yield_pa,
                    sigma_hoop_pa=s.sigma_hoop_pa,
                    safety_factor=s.safety_factor,
                    wall_thickness_m=s.wall_thickness_m,
                    inner_radius_m=s.inner_radius_m,
                    peak_pressure_pa=s.peak_pressure_pa,
                    passed=s.passed
                )
                
            therm_data = None
            if report.validation.thermal:
                t = report.validation.thermal
                therm_data = ThermalCheckResponse(
                    wall_thickness_m=t.wall_thickness_m,
                    liner_thickness_m=t.liner_thickness_m,
                    burn_time_s=t.burn_time_s,
                    penetration_depth_m=t.penetration_depth_m,
                    alpha_m2s=t.alpha_m2s,
                    wall_safe=t.wall_safe
                )
                
            validation_data = ValidationReportResponse(
                structural=struct_data,
                thermal=therm_data,
                errors=report.validation.errors,
                warnings=report.validation.warnings,
                passed=report.validation.passed
            )
            
        return SimulationReportResponse(
            profile=report_dict["profile"],
            summary=report_dict["summary"],
            curve=report_dict["curve"],
            validation=validation_data
        )
        
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Simulation error: {str(e)}")
