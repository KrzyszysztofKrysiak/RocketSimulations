"""
ZORZA System — EngineModel (Top-Level Integration)

Central simulation class that integrates JSON engine profiles
with physics models (blowdown, propellant_db, etc.) and adds:
  2. Blowdown tank model integration (core/blowdown.py)
  3. Structural safety factor validation (hoop stress)
  4. Thermal penetration estimation (1D Fourier)
  5. Serialization (to_dict / from_dict)
  6. Multi-variant comparison support

EngineModel does NOT reimplement physics — it delegates to:
  - HybridEngine for grain+chamber+nozzle+thermochemistry
  - BlowdownModel for oxidizer mass flow transient
  - propellant_db for material properties and thermo lookup

Usage:
    from core.engine_model import EngineModel
    em = EngineModel.from_profile("orzel7")
    report = em.simulate()
    print(report.summary())
    print(em.validate())

Reference: ZORZA v2.25, ZORZA_MASTER_PROMPT.md §4
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any

import numpy as np


# ═══════════════════════════════════════════════════════════════════════════════
#  CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

_PROJECT_ROOT = Path(__file__).parent.parent
_PROFILES_DIR = _PROJECT_ROOT / "config" / "engine_profiles"


# ═══════════════════════════════════════════════════════════════════════════════
#  DATA CLASSES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class StructuralCheck:
    """Result of structural safety factor validation."""
    material: str
    sigma_yield_pa: float       # Yield strength [Pa]
    sigma_hoop_pa: float        # Hoop stress at peak Pc [Pa]
    safety_factor: float        # SF = sigma_yield / sigma_hoop
    wall_thickness_m: float
    inner_radius_m: float
    peak_pressure_pa: float
    passed: bool                # SF > 1.5

    def summary(self) -> str:
        status = "✅ PASS" if self.passed else "❌ FAIL"
        return (
            f"  Structural Check [{status}]\n"
            f"    Material     : {self.material}\n"
            f"    σ_yield      : {self.sigma_yield_pa / 1e6:.1f} MPa\n"
            f"    σ_hoop       : {self.sigma_hoop_pa / 1e6:.1f} MPa\n"
            f"    Safety Factor: {self.safety_factor:.2f}\n"
            f"    Peak Pc      : {self.peak_pressure_pa / 1e5:.1f} bar"
        )


@dataclass
class ThermalCheck:
    """Result of 1D thermal penetration estimate."""
    wall_thickness_m: float
    liner_thickness_m: float
    burn_time_s: float
    penetration_depth_m: float
    alpha_m2s: float            # thermal diffusivity
    wall_safe: bool             # penetration < liner + wall

    def summary(self) -> str:
        status = "✅ SAFE" if self.wall_safe else "⚠️ AT RISK"
        return (
            f"  Thermal Penetration [{status}]\n"
            f"    Liner        : {self.liner_thickness_m * 1e3:.1f} mm\n"
            f"    Wall         : {self.wall_thickness_m * 1e3:.1f} mm\n"
            f"    Burn time    : {self.burn_time_s:.2f} s\n"
            f"    Penetration  : {self.penetration_depth_m * 1e3:.2f} mm\n"
            f"    Diffusivity  : {self.alpha_m2s:.2e} m²/s"
        )


@dataclass
class ValidationReport:
    """Aggregated validation results."""
    structural: StructuralCheck | None = None
    thermal: ThermalCheck | None = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        has_errors = len(self.errors) > 0
        struct_ok = self.structural.passed if self.structural else True
        return not has_errors and struct_ok

    def summary(self) -> str:
        lines = ["=" * 50, "  VALIDATION REPORT", "=" * 50]
        if self.structural:
            lines.append(self.structural.summary())
        if self.thermal:
            lines.append(self.thermal.summary())
        if self.errors:
            lines.append("\n  [X] ERRORS:")
            for e in self.errors:
                lines.append(f"    - {e}")
        if self.warnings:
            lines.append("\n  [!] WARNINGS:")
            for w in self.warnings:
                lines.append(f"    - {w}")
        if self.passed:
            lines.append("\n  OVERALL: PASS")
        else:
            lines.append("\n  OVERALL: FAIL")
        lines.append("=" * 50)
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════════════════════════
#  SIMULATION RESULT
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class SimulationPoint:
    """Single point on the simulation timeline."""
    time_s: float
    thrust_n: float
    chamber_pressure_pa: float
    of_ratio: float
    isp_s: float
    mdot_total_kgs: float
    mdot_fuel_kgs: float
    mdot_ox_kgs: float
    port_diameter_m: float
    tank_pressure_bar: float = 0.0
    tank_temperature_K: float = 0.0


@dataclass
class SimulationReport:
    """Full simulation output from EngineModel."""
    profile_name: str
    curve: list[SimulationPoint] = field(default_factory=list)
    validation: ValidationReport | None = None
    required_cda_m2: float = 0.0
    required_tank_volume_L: float = 0.0
    required_ullage_L: float = 0.0

    # ── Derived properties ────────────────────────────────────────────────

    @property
    def total_impulse_ns(self) -> float:
        if len(self.curve) < 2:
            return 0.0
        t = np.array([p.time_s for p in self.curve])
        f = np.array([p.thrust_n for p in self.curve])
        return float(np.trapezoid(f, t))

    @property
    def burn_time_s(self) -> float:
        return self.curve[-1].time_s if self.curve else 0.0

    @property
    def peak_thrust_n(self) -> float:
        return max(p.thrust_n for p in self.curve) if self.curve else 0.0

    @property
    def avg_thrust_n(self) -> float:
        return self.total_impulse_ns / self.burn_time_s if self.burn_time_s > 0 else 0.0

    @property
    def avg_isp_s(self) -> float:
        isps = [p.isp_s for p in self.curve if p.isp_s > 0]
        return float(np.mean(isps)) if isps else 0.0

    @property
    def avg_of(self) -> float:
        ofs = [p.of_ratio for p in self.curve if np.isfinite(p.of_ratio) and p.of_ratio < 50]
        return float(np.mean(ofs)) if ofs else 0.0

    @property
    def avg_pc_bar(self) -> float:
        pcs = [p.chamber_pressure_pa for p in self.curve]
        return float(np.mean(pcs)) / 1e5

    @property
    def peak_pc_bar(self) -> float:
        return max(p.chamber_pressure_pa for p in self.curve) / 1e5 if self.curve else 0.0

    @property
    def fuel_consumed_kg(self) -> float:
        if len(self.curve) < 2: return 0.0
        t = np.array([p.time_s for p in self.curve])
        mf = np.array([p.mdot_fuel_kgs for p in self.curve])
        return float(np.trapezoid(mf, t))

    @property
    def ox_consumed_kg(self) -> float:
        if len(self.curve) < 2: return 0.0
        t = np.array([p.time_s for p in self.curve])
        mo = np.array([p.mdot_ox_kgs for p in self.curve])
        return float(np.trapezoid(mo, t))

    @property
    def nfpa_class(self) -> str:
        I = self.total_impulse_ns
        classes = [(2.5, "1/8A"), (5, "A"), (10, "B"), (20, "C"), (40, "D"),
                   (80, "E"), (160, "F"), (320, "G"), (640, "H"),
                   (1280, "I"), (2560, "J"), (5120, "K"), (10240, "L")]
        for limit, cls in classes:
            if I <= limit:
                return cls
        return "M+"

    def summary(self) -> str:
        return (
            f"\n================================================\n"
            f"   ENGINE PERFORMANCE: {self.profile_name:<23} \n"
            f"================================================\n"
            f"  Total Impulse : {self.total_impulse_ns:.1f} N.s  ({self.nfpa_class})\n"
            f"  Burn Time     : {self.burn_time_s:.2f} s\n"
            f"  Peak Thrust   : {self.peak_thrust_n:.1f} N\n"
            f"  Avg Thrust    : {self.avg_thrust_n:.1f} N\n"
            f"  Avg Isp       : {self.avg_isp_s:.1f} s\n"
            f"  Avg O/F       : {self.avg_of:.3f}\n"
            f"  Avg Pc        : {self.avg_pc_bar:.1f} bar\n"
            f"  Peak Pc       : {self.peak_pc_bar:.1f} bar"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the full report to a dictionary."""
        return {
            "profile": self.profile_name,
            "summary": {
                "total_impulse_Ns": round(self.total_impulse_ns, 2),
                "burn_time_s": round(self.burn_time_s, 4),
                "peak_thrust_N": round(self.peak_thrust_n, 2),
                "avg_thrust_N": round(self.avg_thrust_n, 2),
                "avg_isp_s": round(self.avg_isp_s, 2),
                "avg_of": round(self.avg_of, 4),
                "avg_pc_bar": round(self.avg_pc_bar, 2),
                "peak_pc_bar": round(self.peak_pc_bar, 2),
                "nfpa_class": self.nfpa_class,
                "required_cda_mm2": round(self.required_cda_m2 * 1e6, 3),
                "required_tank_volume_L": round(self.required_tank_volume_L, 2),
                "required_ullage_L": round(self.required_ullage_L, 2)
            },
            "curve": [
                {
                    "t": round(p.time_s, 4),
                    "F": round(p.thrust_n, 2),
                    "Pc": round(p.chamber_pressure_pa, 0),
                    "OF": round(p.of_ratio, 3),
                    "Isp": round(p.isp_s, 2),
                    "mdot": round(p.mdot_total_kgs, 6),
                    "mdot_ox": round(p.mdot_ox_kgs, 6),
                    "d_port": round(p.port_diameter_m, 6),
                    "tank_pc": round(p.tank_pressure_bar, 2),
                    "tank_temp": round(p.tank_temperature_K, 2),
                }
                for p in self.curve
            ],
        }


# ═══════════════════════════════════════════════════════════════════════════════
#  ENGINE MODEL
# ═══════════════════════════════════════════════════════════════════════════════

class EngineModel:
    """
    Top-level engine simulation integrator.

    Wraps HybridEngine (#17) and adds:
      - JSON profile loading
      - Blowdown model coupling
      - Structural / thermal validation
      - Serializable output

    Does NOT reimplement physics — delegates to core/*.
    """

    def __init__(self, profile: dict[str, Any], profile_name: str = "custom") -> None:
        self.profile = profile
        self.profile_name = profile_name

        # Parse profile sections
        self._grain = profile.get("grain", {})
        self._nozzle = profile.get("nozzle", {})
        self._propulsion = profile.get("propulsion", {})
        self._tank = profile.get("tank", {})
        self._structure = profile.get("structure", {})
        self._ignition = profile.get("ignition_sequence", {})
        self._sim = profile.get("simulation", {})

    # ── Factory ───────────────────────────────────────────────────────────

    @classmethod
    def from_profile(cls, profile_name: str) -> "EngineModel":
        """Load EngineModel from a JSON profile in config/engine_profiles/."""
        path = _PROFILES_DIR / f"{profile_name}.json"
        if not path.exists():
            raise FileNotFoundError(f"Profile '{profile_name}' not found at {path}")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls(data, profile_name)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "EngineModel":
        """Create EngineModel from a raw dictionary."""
        return cls(data, data.get("name", "custom"))

    # ── Geometry helpers (SI) ─────────────────────────────────────────────

    @property
    def throat_diameter_m(self) -> float:
        return self._nozzle["throat_diameter_mm"] * 1e-3

    @property
    def exit_diameter_m(self) -> float:
        return self._nozzle["exit_diameter_mm"] * 1e-3

    @property
    def throat_area_m2(self) -> float:
        return math.pi / 4 * self.throat_diameter_m ** 2

    @property
    def exit_area_m2(self) -> float:
        return math.pi / 4 * self.exit_diameter_m ** 2

    @property
    def expansion_ratio(self) -> float:
        return self.exit_area_m2 / self.throat_area_m2

    @property
    def grain_od_m(self) -> float:
        return self._grain["outer_diameter_mm"] * 1e-3

    @property
    def grain_id_m(self) -> float:
        return self._grain["initial_port_diameter_mm"] * 1e-3

    @property
    def grain_length_m(self) -> float:
        return self._grain["length_mm"] * 1e-3

    @property
    def fuel_density(self) -> float:
        return self._grain["density_kgm3"]

    @property
    def fuel_mass_kg(self) -> float:
        r_outer = self.grain_od_m / 2
        r_inner = self.grain_id_m / 2
        return self.fuel_density * math.pi * (r_outer**2 - r_inner**2) * self.grain_length_m

    # ── Simulation (standalone, using propellant_db tables) ───────────────

    def simulate(
        self,
        mdot_ox: float | None = None,
        dt: float | None = None,
    ) -> SimulationReport:
        """
        Run full engine simulation using propellant_db lookup tables.

        This is a standalone simulation that uses core modules
        (structlog, etc.). It uses the same physics as
        orzel7_thermodynamics.py but with clean, parameterized architecture.

        Args:
            mdot_ox: Oxidizer mass flow [kg/s]. If None, estimated from profile.
            dt: Time step [s]. If None, from profile.

        Returns:
            SimulationReport with full thrust curve and derived metrics.
        """
        from core.propellant_db import lookup_thermo
        from core.blowdown import BlowdownModel, n2o_vapor_pressure_pa, n2o_liquid_density, n2o_vapor_density

        # Parameters
        dt = dt or self._sim.get("dt", 0.005)
        reg_a = self._grain.get("regression_a", 0.155e-3)
        reg_n = self._grain.get("regression_n", 0.5)
        rho_fuel = self.fuel_density

        r_outer = self.grain_od_m / 2
        r_port = self.grain_id_m / 2
        A_throat = self.throat_area_m2
        eps = self.expansion_ratio

        # ── DESIGN-TO-PERFORMANCE INITIALIZATION ─────────────────────────
        # Use target Pc and OF to find required injector CdA
        pc_target = self._propulsion.get("initial_pressure_bar", 35.0) * 1e5
        of_target = self._propulsion.get("OF_ratio", 6.5)
        
        # Initial thermo lookup
        _, cstar_init, _ = lookup_thermo(of_target, pc_target)
        mdot_total_target = pc_target * A_throat / cstar_init
        mdot_ox_target = mdot_total_target * of_target / (1 + of_target)
        
        # Initial tank state
        T_tank = self._tank.get("initial_temperature_K", 293.15)
        P_tank = n2o_vapor_pressure_pa(T_tank)
        rho_l = n2o_liquid_density(T_tank)
        
        # ── INJECTOR CdA ─────────────────────────────────────────────────
        # Priorytet: rzeczywiste dane injectora z profilu (Cd * A_orifice)
        # Fallback: auto-kalibracja z docelowego Pc i O/F
        _inj = self.profile.get("injector", {})
        if _inj.get("Cd") and _inj.get("A_orifice_mm2"):
            cda_required = _inj["Cd"] * _inj["A_orifice_mm2"] * 1e-6
        else:
            # Fallback: wylicz CdA z docelowego Pc
            dp_init = P_tank - pc_target
            if dp_init > 1e5:
                cda_required = mdot_ox_target / math.sqrt(2 * rho_l * dp_init)
            else:
                cda_required = 2.5e-6
        
        tank_vol = self._tank.get("volume_L", 7.5) * 1e-3
        n2o_mass = self._tank.get("oxidizer_mass_kg", 3.0)

        blowdown = BlowdownModel(tank_vol, n2o_mass, T_tank, cda_required)

        # Initial split
        rho_v = n2o_vapor_density(T_tank)
        denom = 1.0 - rho_v / rho_l if rho_l > 0 else 1.0
        m_l = max(0.0, (n2o_mass - rho_v * tank_vol) / denom)
        m_v = n2o_mass - m_l
        m_total_tank = n2o_mass

        # ── TANK SIZING ──────────────────────────────────────────────────
        # Volume needed for propellant mass + 30% ullage
        ullage_frac = self._tank.get("ullage_fraction", 0.30)
        tank_vol_required = (n2o_mass / rho_l) / (1.0 - ullage_frac) * 1000.0  # L

        # ── SINGLE REPORT OBJECT ─────────────────────────────────────────
        report = SimulationReport(profile_name=self.profile_name)
        report.required_cda_m2 = cda_required
        report.required_tank_volume_L = tank_vol_required
        report.required_ullage_L = tank_vol_required * ullage_frac
        
        # ── SIMULATION LOOP ──────────────────────────────────────────────
        t = 0.0
        # Start Pc at atmospheric pressure
        Pc_pa = 101325.0

        # Nozzle geometry
        div_half_deg = self._nozzle.get("divergence_half_angle_deg", 15.0)
        lam_div = (1 + math.cos(math.radians(div_half_deg))) / 2
        # Krótszy tau = ostrzejszy skok zapłonu (~50ms realistycznie)
        tau_ign = self._ignition.get("tau_ignition_s", 0.05)
        P_atm = 101325.0

        while r_port < r_outer and m_l > 0.01:
            # Ignition ramp
            eta = 1.0 - math.exp(-t / tau_ign)

            # 1. Step Blowdown with current Pc
            T_tank, m_total_tank, m_l, m_v, mdot_ox = blowdown.step(
                dt, Pc_pa, T_tank, m_total_tank, m_l, m_v
            )
            mdot_ox *= eta # apply ignition transient to flow

            # 2. Grain regression
            A_port = math.pi * r_port ** 2
            G_ox = mdot_ox / A_port if A_port > 0 else 0.0
            rdot = reg_a * (G_ox ** reg_n) if G_ox > 0 else 0.0

            # 3. Mass flows
            mdot_fuel = rho_fuel * 2 * math.pi * r_port * self.grain_length_m * rdot
            mdot_total = mdot_ox + mdot_fuel
            of = mdot_ox / mdot_fuel if mdot_fuel > 1e-12 else 99.0

            # 4. Thermochemistry & Pc Update
            _, cstar, gamma = lookup_thermo(of, Pc_pa)
            Pc_ideal = mdot_total * cstar / A_throat
            
            # Numerical Damping: stabilizes the blowdown feedback loop.
            # Higher alpha = more stable but slower response.
            Pc_pa = 0.8 * Pc_pa + 0.2 * Pc_ideal
            
            # Safety Clamp: Pc cannot exceed tank pressure in a blowdown system
            P_tank_now = n2o_vapor_pressure_pa(T_tank)
            if Pc_pa > P_tank_now:
                Pc_pa = P_tank_now * 0.98 

            # 5. Nozzle thrust
            if Pc_pa > 1000:
                Me = self._solve_exit_mach(eps, gamma)
                Pe = Pc_pa * (1 + (gamma - 1) / 2 * Me ** 2) ** (-gamma / (gamma - 1))
                Cf = math.sqrt(2 * gamma ** 2 / (gamma - 1) * (2 / (gamma + 1)) ** ((gamma + 1) / (gamma - 1)) * max(0, 1 - (Pe / Pc_pa) ** ((gamma - 1) / gamma)))
                Cf += (Pe - P_atm) * self.exit_area_m2 / (Pc_pa * A_throat)
                Cf *= lam_div
                F = Cf * Pc_pa * A_throat
                F = max(0.0, F)  # Nie może być ujemny przed osiągnięciem Pc > P_atm
                Isp = F / (mdot_total * 9.80665) if mdot_total > 1e-6 else 0.0
            else:
                F, Isp = 0.0, 0.0

            report.curve.append(SimulationPoint(
                time_s=t,
                thrust_n=F,
                chamber_pressure_pa=Pc_pa,
                of_ratio=of,
                isp_s=Isp,
                mdot_total_kgs=mdot_total,
                mdot_fuel_kgs=mdot_fuel,
                mdot_ox_kgs=mdot_ox,
                port_diameter_m=r_port * 2,
                tank_pressure_bar=n2o_vapor_pressure_pa(T_tank) / 1e5,
                tank_temperature_K=T_tank
            ))

            r_port += rdot * dt
            t += dt

        # Validation
        report.validation = self.validate(report)
        return report

    @staticmethod
    def _solve_exit_mach(eps: float, gamma: float) -> float:
        """Solve area-Mach relation for supersonic root (Brentq fallback)."""
        from scipy.optimize import brentq

        def f(M: float) -> float:
            g = gamma
            return ((1 / M) * ((2 / (g + 1)) * (1 + (g - 1) / 2 * M ** 2))
                    ** ((g + 1) / (2 * (g - 1)))) - eps

        try:
            return brentq(f, 1.001, 15.0)
        except Exception:
            return 2.5

    # ── Validation ────────────────────────────────────────────────────────

    def validate(self, report: SimulationReport | None = None) -> ValidationReport:
        """
        Run structural and thermal validation checks.

        Args:
            report: If provided, uses peak Pc and burn time from simulation.
                    If None, uses profile estimates.
        """
        vr = ValidationReport()

        # Structural check (thin-wall hoop stress: σ = Pc * r_i / t)
        if self._structure:
            sigma_y = self._structure.get("sigma_yield_MPa", 276.0) * 1e6
            t_wall = self._structure.get("wall_thickness_mm", 2.0) * 1e-3
            r_i = self._structure.get("tube_id_mm", 57.0) * 1e-3 / 2

            if report and report.curve:
                peak_pc = max(p.chamber_pressure_pa for p in report.curve)
            else:
                peak_pc = self._propulsion.get("initial_pressure_bar", 65.0) * 1e5

            sigma_hoop = peak_pc * r_i / t_wall if t_wall > 0 else float("inf")
            sf = sigma_y / sigma_hoop if sigma_hoop > 0 else float("inf")

            vr.structural = StructuralCheck(
                material=self._structure.get("tube_material", "unknown"),
                sigma_yield_pa=sigma_y,
                sigma_hoop_pa=sigma_hoop,
                safety_factor=sf,
                wall_thickness_m=t_wall,
                inner_radius_m=r_i,
                peak_pressure_pa=peak_pc,
                passed=sf > 1.5,
            )
            if not vr.structural.passed:
                vr.errors.append(
                    f"Structural SF = {sf:.2f} < 1.5 — chamber wall may fail at {peak_pc / 1e5:.1f} bar"
                )

        # Thermal penetration check (1D Fourier: δ ≈ 2√(α·t))
        if self._structure:
            liner_t = self._structure.get("liner_thickness_mm", 2.0) * 1e-3
            wall_t = self._structure.get("wall_thickness_mm", 2.0) * 1e-3
            alpha = self._structure.get("liner_alpha_m2s", 1.42e-7)
            burn_t = report.burn_time_s if report else self._propulsion.get("target_burn_time_s", 10.0)

            penetration = 2.0 * math.sqrt(alpha * burn_t)
            total_protection = liner_t + wall_t

            vr.thermal = ThermalCheck(
                wall_thickness_m=wall_t,
                liner_thickness_m=liner_t,
                burn_time_s=burn_t,
                penetration_depth_m=penetration,
                alpha_m2s=alpha,
                wall_safe=penetration < total_protection,
            )
            if not vr.thermal.wall_safe:
                vr.warnings.append(
                    f"Thermal penetration {penetration * 1e3:.2f} mm exceeds "
                    f"liner+wall {total_protection * 1e3:.1f} mm"
                )

        return vr

    # ── Serialization ─────────────────────────────────────────────────────

    def to_dict(self) -> dict[str, Any]:
        """Serialize the engine configuration."""
        return {
            "profile_name": self.profile_name,
            "profile": self.profile,
            "derived": {
                "throat_diameter_m": self.throat_diameter_m,
                "exit_diameter_m": self.exit_diameter_m,
                "expansion_ratio": round(self.expansion_ratio, 3),
                "throat_area_mm2": round(self.throat_area_m2 * 1e6, 2),
                "fuel_mass_g": round(self.fuel_mass_kg * 1e3, 1),
            },
        }

    def __repr__(self) -> str:
        return (
            f"<EngineModel '{self.profile_name}' "
            f"Dth={self.throat_diameter_m * 1e3:.1f}mm "
            f"eps={self.expansion_ratio:.2f}>"
        )
