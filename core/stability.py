"""
ZORZA System — Rocket Stability Analysis

Calculates Center of Gravity (CG), Center of Pressure (CP) using Barrowman equations,
and Stability Margin (SM) for a given rocket configuration.
"""

from __future__ import annotations
import math
from dataclasses import dataclass
from typing import List

@dataclass
class RocketComponent:
    name: str
    mass_kg: float
    cg_position_m: float  # Distance from the tip of the nosecone

@dataclass
class Nosecone(RocketComponent):
    length_m: float
    base_diameter_m: float
    shape: str = "ogive"  # "conical", "ogive", etc.

@dataclass
class BodyTube(RocketComponent):
    length_m: float
    outer_diameter_m: float

@dataclass
class FinSet(RocketComponent):
    num_fins: int
    root_chord_m: float
    tip_chord_m: float
    span_m: float
    sweep_length_m: float

@dataclass
class StabilityReport:
    total_mass_kg: float
    cg_m: float
    cp_m: float
    stability_margin_calibers: float
    is_stable: bool
    status_text: str


class StabilityAnalyzer:
    def __init__(self, reference_diameter_m: float):
        self.D_ref = reference_diameter_m
        self.components: List[RocketComponent] = []

    def add_component(self, component: RocketComponent):
        self.components.append(component)

    def calculate_cg(self) -> float:
        """Calculates Center of Gravity from the nose tip."""
        total_mass = sum(c.mass_kg for c in self.components)
        if total_mass == 0:
            return 0.0
        moment = sum(c.mass_kg * c.cg_position_m for c in self.components)
        return moment / total_mass

    def calculate_cp(self) -> float:
        """
        Calculates Center of Pressure using Barrowman equations.
        Assuming subsonic flight (M < 0.8).
        """
        C_N_alpha_total = 0.0
        CP_moment_total = 0.0

        for comp in self.components:
            if isinstance(comp, Nosecone):
                # Barrowman for nosecone
                C_N_n = 2.0
                if comp.shape == "conical":
                    X_n = 0.666 * comp.length_m
                else: # Ogive
                    X_n = 0.466 * comp.length_m
                # Position is relative to component tip, which is 0 for nosecone usually,
                # but we add its local position just in case
                X_n += comp.cg_position_m - (comp.length_m / 2) # approx start pos
                
                C_N_alpha_total += C_N_n
                CP_moment_total += C_N_n * X_n

            elif isinstance(comp, FinSet):
                # Barrowman for fins
                Cr = comp.root_chord_m
                Ct = comp.tip_chord_m
                S = comp.span_m
                R = self.D_ref / 2.0
                Xr = comp.sweep_length_m
                
                # Fin interference factor
                K_fb = 1.0 + (R / (S + R))
                
                # Fin normal force coefficient derivative
                C_N_f = K_fb * (4 * comp.num_fins * (S / self.D_ref)**2) / (
                    1 + math.sqrt(1 + (2 * comp.sweep_length_m / (Cr + Ct))**2)
                )
                
                # Fin CP position relative to fin root leading edge
                X_f = Xr / 3.0 * (Cr + 2*Ct) / (Cr + Ct) + 1.0/6.0 * (Cr + Ct - (Cr*Ct)/(Cr + Ct))
                
                # Absolute CP position for fins
                # Assuming cg_position_m is roughly the center of the root chord
                X_f_abs = (comp.cg_position_m - Cr/2.0) + X_f
                
                C_N_alpha_total += C_N_f
                CP_moment_total += C_N_f * X_f_abs

        if C_N_alpha_total == 0:
            return 0.0

        return CP_moment_total / C_N_alpha_total

    def analyze(self) -> StabilityReport:
        total_mass = sum(c.mass_kg for c in self.components)
        cg = self.calculate_cg()
        cp = self.calculate_cp()
        
        sm = (cp - cg) / self.D_ref if self.D_ref > 0 else 0.0
        
        if sm >= 2.0:
            status = "Stabilna ✓ (Over-stable)"
        elif 1.0 <= sm < 2.0:
            status = "Marginalnie stabilna ⚠"
        else:
            status = "Niestabilna ✗"

        return StabilityReport(
            total_mass_kg=total_mass,
            cg_m=cg,
            cp_m=cp,
            stability_margin_calibers=sm,
            is_stable=sm >= 1.0,
            status_text=status
        )
