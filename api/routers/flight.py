from fastapi import APIRouter

router = APIRouter(prefix="/flight", tags=["Flight Simulation"])

@router.post("/simulate")
async def simulate_flight():
    """
    Run 1DOF flight simulation.
    (Stub for future implementation)
    """
    return {"status": "not_implemented_yet", "message": "Flight simulation will be hooked up to flight_sim.py in future."}
