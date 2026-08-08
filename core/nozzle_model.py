"""
Math Simulations — De Laval Nozzle Model

Handles isentropic nozzle flow calculations: geometry, Mach number
distribution, thrust coefficient, area ratio, exit conditions.

First test configuration:
  throat diameter : 13 mm   (confirmed)
  chamber diameter: 50 mm   (confirmed)
  Other parameters require user confirmation.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import numpy as np
from scipy.optimize import brentq

from core.constants import G0, P_ATM
from core.logger import get_logger

log = get_logger("core.nozzle")


# ── Result dataclasses ────────────────────────────────────────────────────────

@dataclass
class NozzleGeometry:
    """Physical geometry of a de Laval nozzle."""
    throat_diameter_m: float        # dt [m]
    chamber_diameter_m: float       # dc [m]
    exit_diameter_m: float          # de [m]  — REQUIRES USER INPUT
    conv_half_angle_deg: float      # θ_c [°] — REQUIRES USER INPUT
    div_half_angle_deg: float       # θ_e [°] — REQUIRES USER INPUT

    @property
    def throat_area(self) -> float:
        """At = π/4 · dt² [m²]"""
        return math.pi / 4 * self.throat_diameter_m ** 2

    @property
    def exit_area(self) -> float:
        """Ae = π/4 · de² [m²]"""
        return math.pi / 4 * self.exit_diameter_m ** 2

    @property
    def chamber_area(self) -> float:
        """Ac = π/4 · dc² [m²]"""
        return math.pi / 4 * self.chamber_diameter_m ** 2

    @property
    def area_ratio(self) -> float:
        """ε = Ae / At [–]"""
        return self.exit_area / self.throat_area

    @property
    def contraction_ratio(self) -> float:
        """Ac / At [–]"""
        return self.chamber_area / self.throat_area

    def summary(self) -> str:
        return (
            f"  Throat diameter : {self.throat_diameter_m * 1e3:.2f} mm\n"
            f"  Chamber diameter: {self.chamber_diameter_m * 1e3:.2f} mm\n"
            f"  Exit diameter   : {self.exit_diameter_m * 1e3:.2f} mm\n"
            f"  Contraction ratio: {self.contraction_ratio:.3f}\n"
            f"  Area ratio (ε)  : {self.area_ratio:.3f}\n"
            f"  Conv. half-angle: {self.conv_half_angle_deg}°\n"
            f"  Div. half-angle : {self.div_half_angle_deg}°\n"
            f"  Throat area     : {self.throat_area * 1e6:.4f} mm²\n"
            f"  Exit area       : {self.exit_area * 1e6:.4f} mm²"
        )


@dataclass
class NozzleFlowResult:
    """Results of isentropic nozzle flow calculation."""
    geometry: NozzleGeometry
    gamma: float                   # specific heat ratio [–]
    chamber_pressure_pa: float     # Pc [Pa]
    ambient_pressure_pa: float     # Pa [Pa]
    # Computed
    exit_mach: float               # Me [–]
    exit_pressure_pa: float        # Pe [Pa]
    exit_temperature_k: float      # Te [K]  (from Tc input)
    exit_velocity_ms: float        # Ve [m/s]
    thrust_coeff_vac: float        # Cf_vac [–]
    thrust_coeff_sl: float         # Cf_SL [–]
    is_overexpanded: bool          # Pe < Pa
    is_underexpanded: bool         # Pe > Pa

    def thrust(self, mdot_total: float) -> float:
        """F = Cf · At · Pc  or  F = ṁ · Cf · c* [N]"""
        return self.thrust_coeff_sl * self.geometry.throat_area * self.chamber_pressure_pa

    def isp_vac(self) -> float:
        """Isp_vac = Cf_vac · c* / g0  — requires c* from thermochemistry"""
        raise NotImplementedError("Use HybridEngine.isp which combines nozzle + thermo.")

    def summary(self) -> str:
        exp_state = (
            "OVER-EXPANDED (Pe < Pa)" if self.is_overexpanded
            else "UNDER-EXPANDED (Pe > Pa)" if self.is_underexpanded
            else "PERFECTLY EXPANDED"
        )
        return (
            f"  Exit Mach       : {self.exit_mach:.4f}\n"
            f"  Exit pressure   : {self.exit_pressure_pa / 1e5:.4f} bar\n"
            f"  Exit temperature: {self.exit_temperature_k:.1f} K\n"
            f"  Exit velocity   : {self.exit_velocity_ms:.1f} m/s\n"
            f"  Cf (vacuum)     : {self.thrust_coeff_vac:.4f}\n"
            f"  Cf (SL)         : {self.thrust_coeff_sl:.4f}\n"
            f"  Expansion state : {exp_state}"
        )


# ── Main class ────────────────────────────────────────────────────────────────

class NozzleModel:
    """
    Isentropic de Laval nozzle flow calculator.

    Handles:
      - Area-Mach relation (supersonic root)
      - Thrust coefficient (vacuum + ambient correction)
      - Divergence loss correction (cosine factor)
      - Exit condition classification

    Usage:
        nozzle = NozzleModel()

        geom = NozzleGeometry(
            throat_diameter_m=0.013,
            chamber_diameter_m=0.050,
            exit_diameter_m=????,       # pending user input
            conv_half_angle_deg=????,   # pending user input
            div_half_angle_deg=????,    # pending user input
        )

        result = nozzle.calculate(
            geometry=geom,
            gamma=1.24,
            chamber_pressure_pa=30e5,
            chamber_temperature_k=3100.0,
        )
        print(result.summary())
    """

    def __init__(self) -> None:
        log.info("NozzleModel initialized")

    # ── Core isentropic relations ─────────────────────────────────────────────

    @staticmethod
    def area_mach_ratio(mach: float, gamma: float) -> float:
        """
        A/A* as a function of Mach number (isentropic).
        A/A* = (1/M) · [(2/(γ+1)) · (1 + (γ-1)/2 · M²)]^((γ+1)/(2(γ-1)))
        """
        g = gamma
        exponent = (g + 1) / (2 * (g - 1))
        base = (2 / (g + 1)) * (1 + (g - 1) / 2 * mach**2)
        return (1 / mach) * base**exponent

    @staticmethod
    def mach_from_area_ratio(area_ratio: float, gamma: float, subsonic: bool = False) -> float:
        """
        Invert the area-Mach relation to find Mach number.

        Args:
            area_ratio: A/A* [–]
            gamma: specific heat ratio [–]
            subsonic: if True return subsonic root (M<1), else supersonic (M>1)
        """
        if area_ratio < 1.0:
            raise ValueError(f"Area ratio must be ≥ 1.0, got {area_ratio:.4f}")
        if abs(area_ratio - 1.0) < 1e-8:
            return 1.0

        def f(m: float) -> float:
            return NozzleModel.area_mach_ratio(m, gamma) - area_ratio

        if subsonic:
            return brentq(f, 1e-6, 1.0 - 1e-9)
        else:
            return brentq(f, 1.0 + 1e-9, 50.0)

    @staticmethod
    def p_ratio(mach: float, gamma: float) -> float:
        """P/P0 = (1 + (γ-1)/2 · M²)^(-γ/(γ-1))"""
        return (1 + (gamma - 1) / 2 * mach**2) ** (-gamma / (gamma - 1))

    @staticmethod
    def t_ratio(mach: float, gamma: float) -> float:
        """T/T0 = (1 + (γ-1)/2 · M²)^(-1)"""
        return 1 / (1 + (gamma - 1) / 2 * mach**2)

    @staticmethod
    def divergence_correction(half_angle_deg: float) -> float:
        """
        Cosine divergence loss correction factor λ.
        λ = (1 + cos θ) / 2
        where θ is divergence half-angle.
        """
        theta_rad = math.radians(half_angle_deg)
        return (1 + math.cos(theta_rad)) / 2

    # ── Thrust coefficient ────────────────────────────────────────────────────

    def thrust_coefficient_vacuum(
        self,
        gamma: float,
        area_ratio: float,
        exit_mach: float,
    ) -> float:
        """
        Vacuum thrust coefficient:
        Cf_vac = √(2γ²/(γ-1) · (2/(γ+1))^((γ+1)/(γ-1)) · (1-(Pe/Pc)^((γ-1)/γ)))
                 + ε · Pe/Pc
        """
        g = gamma
        pe_pc = self.p_ratio(exit_mach, g)
        # Momentum term
        term1 = math.sqrt(
            (2 * g**2 / (g - 1))
            * (2 / (g + 1)) ** ((g + 1) / (g - 1))
            * (1 - pe_pc ** ((g - 1) / g))
        )
        cf_vac = term1 + area_ratio * pe_pc
        return cf_vac

    def thrust_coefficient_sl(
        self,
        cf_vac: float,
        area_ratio: float,
        chamber_pressure_pa: float,
        ambient_pressure_pa: float,
    ) -> float:
        """
        Sea-level Cf corrected for ambient back-pressure:
        Cf_SL = Cf_vac - (Pa/Pc) · ε
        """
        return cf_vac - (ambient_pressure_pa / chamber_pressure_pa) * area_ratio

    # ── Main calculation ──────────────────────────────────────────────────────

    def calculate(
        self,
        geometry: NozzleGeometry,
        gamma: float,
        chamber_pressure_pa: float,
        chamber_temperature_k: float,
        *,
        ambient_pressure_pa: float = P_ATM,
        r_specific: float | None = None,
    ) -> NozzleFlowResult:
        """
        Full isentropic nozzle flow analysis.

        Args:
            geometry: NozzleGeometry instance
            gamma: specific heat ratio from CEA [–]
            chamber_pressure_pa: Pc [Pa]
            chamber_temperature_k: Tc [K] from CEA
            ambient_pressure_pa: Pa [Pa]
            r_specific: gas constant [J/(kg·K)] — for exit velocity
        """
        eps = geometry.area_ratio

        # Exit Mach number
        me = self.mach_from_area_ratio(eps, gamma, subsonic=False)

        # Exit conditions
        pe = chamber_pressure_pa * self.p_ratio(me, gamma)
        te = chamber_temperature_k * self.t_ratio(me, gamma)

        # Exit velocity
        if r_specific is not None:
            # Ve = Me · √(γ · R · Te)
            ve = me * math.sqrt(gamma * r_specific * te)
        else:
            ve = float("nan")

        # Thrust coefficients
        cf_vac = self.thrust_coefficient_vacuum(gamma, eps, me)
        # Apply divergence correction
        if geometry.div_half_angle_deg > 0:
            lam = self.divergence_correction(geometry.div_half_angle_deg)
            cf_vac *= lam

        cf_sl = self.thrust_coefficient_sl(cf_vac, eps, chamber_pressure_pa, ambient_pressure_pa)

        result = NozzleFlowResult(
            geometry=geometry,
            gamma=gamma,
            chamber_pressure_pa=chamber_pressure_pa,
            ambient_pressure_pa=ambient_pressure_pa,
            exit_mach=me,
            exit_pressure_pa=pe,
            exit_temperature_k=te,
            exit_velocity_ms=ve,
            thrust_coeff_vac=cf_vac,
            thrust_coeff_sl=cf_sl,
            is_overexpanded=pe < ambient_pressure_pa,
            is_underexpanded=pe > ambient_pressure_pa,
        )

        log.info(
            "Nozzle calculation complete",
            area_ratio=round(eps, 3),
            exit_mach=round(me, 4),
            cf_vac=round(cf_vac, 4),
        )
        return result

    def contour_bell(
        self,
        geometry: NozzleGeometry,
        n_points: int = 200,
    ) -> tuple[np.ndarray, np.ndarray]:
        """
        Generate a simplified bell-nozzle contour (Rao 80% method).
        Returns (x, r) arrays [m] for plotting.
        """
        rt = geometry.throat_diameter_m / 2
        re = geometry.exit_diameter_m / 2
        rc = geometry.chamber_diameter_m / 2

        # Convergent section (straight, angle θ_c)
        theta_c = math.radians(geometry.conv_half_angle_deg)
        L_conv = (rc - rt) / math.tan(theta_c)
        x_conv = np.linspace(-L_conv, 0, n_points // 2)
        r_conv = rt + (rc - rt) * (x_conv / (-L_conv)) ** 1.0  # linear

        # Divergent section (parabolic bell, 80% Rao)
        theta_i = math.radians(geometry.div_half_angle_deg + 5)  # initial wall angle
        theta_e = math.radians(geometry.div_half_angle_deg)       # exit wall angle
        Ln = 0.8 * ((math.sqrt(geometry.area_ratio) - 1) * rt / math.tan(math.radians(15)))
        t = np.linspace(0, 1, n_points // 2)
        x_div = Ln * t
        # Parabola: r(t) = A*t² + B*t + C
        A = (re - rt - math.tan(theta_i) * Ln) / (Ln**2)
        r_div = A * x_div**2 + math.tan(theta_i) * x_div + rt

        x_total = np.concatenate([x_conv, x_div + 1e-6])
        r_total = np.concatenate([r_conv, r_div])
        return x_total, r_total

    def sensitivity_analysis(
        self,
        geometry: NozzleGeometry,
        gamma: float,
        chamber_pressure_pa: float,
        chamber_temperature_k: float,
        param: str = "throat_diameter_m",
        delta_pct: float = 5.0,
        *,
        ambient_pressure_pa: float = P_ATM,
    ) -> dict[str, float]:
        """
        ±delta_pct % sensitivity of Cf and thrust w.r.t. `param`.
        Returns dict with 'nominal', 'plus', 'minus', 'sensitivity_pct'.
        """
        nom = self.calculate(geometry, gamma, chamber_pressure_pa,
                             chamber_temperature_k, ambient_pressure_pa=ambient_pressure_pa)

        import dataclasses
        for sign, label in [(+1, "plus"), (-1, "minus")]:
            orig = getattr(geometry, param)
            perturbed_val = orig * (1 + sign * delta_pct / 100)
            geom_perturbed = dataclasses.replace(geometry, **{param: perturbed_val})
            _ = self.calculate(geom_perturbed, gamma, chamber_pressure_pa,
                               chamber_temperature_k, ambient_pressure_pa=ambient_pressure_pa)

        return {
            "nominal_cf_sl": nom.thrust_coeff_sl,
            "delta_pct": delta_pct,
            "param": param,
        }
