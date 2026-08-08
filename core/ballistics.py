"""
ZORZA System — Internal Ballistics

Analytical helpers and advanced post-processing for EngineModel simulation reports.
Extracts milestones and validates theoretical performance.
"""

from __future__ import annotations
import math
from dataclasses import dataclass
from core.engine_model import SimulationReport


@dataclass
class BallisticsMilestones:
    """Key events extracted from a thrust curve."""
    burn_time_s: float
    total_impulse_Ns: float
    peak_thrust_N: float
    mean_thrust_N: float
    peak_pressure_bar: float
    mean_pressure_bar: float
    action_time_s: float      # Time F > 5% peak thrust
    specific_impulse_s: float


def analyze_thrust_curve(report: SimulationReport) -> BallisticsMilestones:
    """Extracts internal ballistics milestones from a simulation report."""
    if not report.curve:
        return BallisticsMilestones(0,0,0,0,0,0,0,0)
        
    t = [p.time_s for p in report.curve]
    f = [p.thrust_n for p in report.curve]
    pc = [p.chamber_pressure_pa / 1e5 for p in report.curve]
    
    peak_f = max(f)
    peak_pc = max(pc)
    
    # Action time (typically defined as time thrust is above 5% of peak)
    threshold = 0.05 * peak_f
    active_points = [p for p in report.curve if p.thrust_n >= threshold]
    
    if active_points:
        t_start = active_points[0].time_s
        t_end = active_points[-1].time_s
        action_time = t_end - t_start
    else:
        action_time = 0.0
        
    return BallisticsMilestones(
        burn_time_s=report.burn_time_s,
        total_impulse_Ns=report.total_impulse_ns,
        peak_thrust_N=peak_f,
        mean_thrust_N=report.avg_thrust_n,
        peak_pressure_bar=peak_pc,
        mean_pressure_bar=report.avg_pc_bar,
        action_time_s=action_time,
        specific_impulse_s=report.avg_isp_s
    )

def calculate_ideal_isp(Tc: float, gamma: float, MW_kg_mol: float, Pe: float, Pc: float) -> float:
    """Theoretical max Isp for given conditions (infinite expansion to Pe)."""
    R = 8.314 / MW_kg_mol
    term1 = (2 * gamma / (gamma - 1)) * R * Tc
    term2 = 1 - (Pe / Pc) ** ((gamma - 1) / gamma)
    v_e = math.sqrt(term1 * term2)
    return v_e / 9.80665
