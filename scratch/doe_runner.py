"""
DOE Runner — Orzeł 7 Hybrid Engine
===================================
Sweeps:
  - oxidizer_mass_kg  : [2.0, 3.5, 5.14]
  - A_orifice_mm2     : [6.92, 8.50, 10.0]
  - grain_length_mm   : [152, 176, 200]

Fuel density is held constant at 900 kg/m³.
Ullage is held constant at 15 %.

Outputs:
  results/doe_results.csv
"""

import csv, json, sys, traceback
from itertools import product
from pathlib import Path

# ── project root on sys.path ────────────────────────────────────────────────
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

from core.engine_model import EngineModel

# ── DOE Axes ────────────────────────────────────────────────────────────────
OX_MASS     = [2.0, 3.5, 5.14]          # kg  — maximum is tank_vol * rho_N2O (liquid)
ORIFICE_A   = [6.92, 8.50, 10.0]        # mm²
GRAIN_L     = [152.0, 176.0, 200.0]     # mm

# Fixed
FUEL_DENSITY = 900.0   # kg/m³ — paraffin SP-1a
ULLAGE       = 0.15    # 15 %

# ── Load base profile ────────────────────────────────────────────────────────
profile_path = project_root / "config" / "engine_profiles" / "orzel7.json"
with open(profile_path, "r", encoding="utf-8") as f:
    BASE_PROFILE = json.load(f)

# ── Results directory ────────────────────────────────────────────────────────
results_dir = project_root / "results"
results_dir.mkdir(exist_ok=True)
csv_path = results_dir / "doe_results.csv"

FIELDNAMES = [
    "run_id",
    "ox_mass_kg", "orifice_mm2", "grain_length_mm",
    "fuel_density_kgm3", "ullage_frac",
    # outputs
    "total_impulse_Ns", "burn_time_s",
    "peak_thrust_N", "avg_thrust_N",
    "avg_isp_s",
    "avg_OF", "min_OF", "max_OF",
    "avg_Pc_bar", "peak_Pc_bar",
    # tank pressures
    "tank_p_init_bar", "tank_p_avg_bar", "tank_p_final_bar",
    "nfpa_class",
    "struct_sf", "struct_pass",
    "thermal_pen_mm", "thermal_pass",
    "overall_pass",
    "error",
]

print(f"DOE grid: {len(OX_MASS)} × {len(ORIFICE_A)} × {len(GRAIN_L)} = "
      f"{len(OX_MASS)*len(ORIFICE_A)*len(GRAIN_L)} runs\n")

rows = []
run_id = 0

for ox, ori, gl in product(OX_MASS, ORIFICE_A, GRAIN_L):
    run_id += 1
    tag = f"R{run_id:03d}_ox{ox:.2f}_ori{ori:.2f}_gl{gl:.0f}"
    print(f"[{run_id:3d}] {tag} ...", end=" ", flush=True)

    # Build profile copy
    import copy
    p = copy.deepcopy(BASE_PROFILE)

    # ── Apply DOE parameters ────────────────────────────────────────────────
    p["grain"]["density_kgm3"]   = FUEL_DENSITY
    p["grain"]["length_mm"]      = gl
    p["tank"]["oxidizer_mass_kg"] = ox
    p["tank"]["ullage_fraction"]  = ULLAGE
    p["injector"]["A_orifice_mm2"] = ori

    row = {
        "run_id": run_id,
        "ox_mass_kg": ox,
        "orifice_mm2": ori,
        "grain_length_mm": gl,
        "fuel_density_kgm3": FUEL_DENSITY,
        "ullage_frac": ULLAGE,
        "error": "",
    }

    try:
        engine = EngineModel(p, profile_name=tag)
        report = engine.simulate()

        # O/F per-timestep (finite, sane values only)
        of_vals = [pt.of_ratio for pt in report.curve
                   if 0.1 < pt.of_ratio < 50]

        # Tank pressure curve
        tank_p = [pt.tank_pressure_bar for pt in report.curve
                  if pt.tank_pressure_bar > 0]
        tank_p_init  = round(tank_p[0],  2) if tank_p else "N/A"
        tank_p_final = round(tank_p[-1], 2) if tank_p else "N/A"
        tank_p_avg   = round(sum(tank_p) / len(tank_p), 2) if tank_p else "N/A"

        row.update({
            "total_impulse_Ns": round(report.total_impulse_ns, 1),
            "burn_time_s":      round(report.burn_time_s, 3),
            "peak_thrust_N":    round(report.peak_thrust_n, 1),
            "avg_thrust_N":     round(report.avg_thrust_n, 1),
            "avg_isp_s":        round(report.avg_isp_s, 2),
            "avg_OF":           round(report.avg_of, 4),
            "min_OF":           round(min(of_vals), 4) if of_vals else "N/A",
            "max_OF":           round(max(of_vals), 4) if of_vals else "N/A",
            "avg_Pc_bar":       round(report.avg_pc_bar, 2),
            "peak_Pc_bar":      round(report.peak_pc_bar, 2),
            "tank_p_init_bar":  tank_p_init,
            "tank_p_avg_bar":   tank_p_avg,
            "tank_p_final_bar": tank_p_final,
            "nfpa_class":       report.nfpa_class,
        })

        # Validation
        val = report.validation
        if val:
            sc = val.structural
            tc = val.thermal
            row.update({
                "struct_sf":    round(sc.safety_factor, 3) if sc else "N/A",
                "struct_pass":  "PASS" if (sc and sc.passed) else "FAIL",
                "thermal_pen_mm": round(tc.penetration_depth_m * 1e3, 3) if tc else "N/A",
                "thermal_pass": "PASS" if (tc and tc.wall_safe) else "FAIL",
                "overall_pass": "PASS" if val.passed else "FAIL",
            })
        else:
            row.update({k: "N/A" for k in
                        ["struct_sf","struct_pass","thermal_pen_mm","thermal_pass","overall_pass"]})

        print(f"OK  I={row['total_impulse_Ns']:>7.1f} Ns  avg_OF={row['avg_OF']:.3f}  "
              f"[{row['min_OF']:.3f}-{row['max_OF']:.3f}]  "
              f"P_tank: {row['tank_p_init_bar']}->{row['tank_p_final_bar']} bar  {row['overall_pass']}")

    except Exception as exc:
        row["error"] = str(exc)
        for k in FIELDNAMES:
            if k not in row:
                row[k] = "ERROR"
        print(f"ERROR: {exc}")

    rows.append(row)

# ── Write CSV ────────────────────────────────────────────────────────────────
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
    writer.writeheader()
    writer.writerows(rows)

print(f"\nCSV saved -> {csv_path}")
print(f"Total runs: {run_id} | Errors: {sum(1 for r in rows if r['error'])}")
