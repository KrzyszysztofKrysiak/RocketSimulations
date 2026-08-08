import json, sys
from pathlib import Path

# Add project root to PYTHONPATH
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from core.engine_model import EngineModel

# Load base profile
profile_path = project_root / "config" / "engine_profiles" / "orzel7.json"
with open(profile_path, "r", encoding="utf-8") as f:
    profile = json.load(f)

# Apply modifications
profile["grain"]["length_mm"] = 200.0  # increased grain length
# Keep geometry same: outer_diameter_mm and initial_port_diameter_mm unchanged
profile["tank"]["oxidizer_mass_kg"] = 5.14  # max based on tank volume (3.57 L * 1.44 kg/L)
profile["injector"]["A_orifice_mm2"] = 10.0  # increased orifice area for higher flow
profile["injector"]["n_holes"] = 8  # more holes to support increased flow

# Instantiate model
engine = EngineModel(profile, profile_name="orzel7_modified")
report = engine.simulate()

# Print key results
print(report.summary())
print("\n--- Validation ---")
if report.validation:
    # Encode to UTF‑8 and ignore characters unsupported by the Windows code page
    safe_summary = report.validation.summary().encode('ascii', errors='ignore').decode('ascii')
    print(safe_summary)
else:
    print("No validation report generated.")
