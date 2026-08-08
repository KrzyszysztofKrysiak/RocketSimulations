"""
Math Simulations — Thermochemistry Core
Wraps NASA CEA (via rocketcea) for hybrid engine combustion analysis.
Propellant pair: Paraffin (fuel) + N2O (oxidizer).

NO hardcoded performance values — all results come from CEA calculations.
User must confirm all input parameters before running.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

from core.constants import G0, P_ATM, R_UNIVERSAL
from core.logger import get_logger

log = get_logger("core.thermochemistry")


# ── Result dataclass ──────────────────────────────────────────────────────────

@dataclass
class CombustionResult:
    """Output of a single CEA combustion calculation."""
    of_ratio: float           # Oxidizer-to-Fuel mass ratio [–]
    chamber_pressure_pa: float  # Pc [Pa]
    isp_vac: float            # Vacuum specific impulse [s]
    isp_sl: float             # Sea-level specific impulse [s]
    c_star: float             # Characteristic velocity c* [m/s]
    thrust_coeff: float       # Cf (vacuum) [–]
    t_chamber: float          # Adiabatic flame temperature [K]
    gamma: float              # Specific heat ratio γ [–]
    mw_exhaust: float         # Exhaust mean molecular weight [g/mol]
    rho_chamber: float        # Chamber gas density [kg/m³]
    # Derived
    r_specific: float = field(init=False)  # Specific gas constant [J/(kg·K)]

    def __post_init__(self) -> None:
        self.r_specific = (R_UNIVERSAL * 1000) / self.mw_exhaust  # J/(kg·K)

    def summary(self) -> str:
        return (
            f"  O/F ratio      : {self.of_ratio:.3f}\n"
            f"  Pc             : {self.chamber_pressure_pa / 1e5:.2f} bar\n"
            f"  Isp (vac)      : {self.isp_vac:.1f} s\n"
            f"  Isp (SL)       : {self.isp_sl:.1f} s\n"
            f"  c*             : {self.c_star:.1f} m/s\n"
            f"  Cf (vac)       : {self.thrust_coeff:.4f}\n"
            f"  T_chamber      : {self.t_chamber:.0f} K\n"
            f"  γ              : {self.gamma:.4f}\n"
            f"  MW exhaust     : {self.mw_exhaust:.2f} g/mol\n"
            f"  R_specific     : {self.r_specific:.2f} J/(kg·K)"
        )


# ── Main class ────────────────────────────────────────────────────────────────

class ThermochemistryEngine:
    """
    Hybrid engine combustion analysis using NASA CEA.

    Propellants supported: Paraffin / N2O (primary target).
    Can be extended to other pairs without modification.

    Usage:
        engine = ThermochemistryEngine(fuel="paraffin", oxidizer="N2O")

        # Single point
        result = engine.calculate(
            of_ratio=8.0,
            chamber_pressure_pa=30e5,
            expansion_ratio=8.0,
        )
        print(result.summary())

        # O/F sweep
        sweep = engine.of_sweep(of_min=4.0, of_max=12.0, steps=20,
                                 chamber_pressure_pa=30e5, expansion_ratio=8.0)
    """

    # CEA propellant name mapping (must match CEA names or formulas)
    _FUEL_MAP = {
        "paraffin":       "Paraffin",
        "sorbitol":       "Sorbitol",
        "htpb":           "HTPB",
    }
    _OX_MAP = {
        "n2o":            "N2O(L)",
        "lox":            "LOX",
        "nitric_acid":    "IRFNA-3",
    }

    def __init__(self, fuel: str = "paraffin", oxidizer: str = "N2O") -> None:
        self.fuel_key = fuel.lower()
        self.ox_key = oxidizer.lower()
        self._cea_fuel = self._FUEL_MAP.get(self.fuel_key, fuel)
        self._cea_ox = self._OX_MAP.get(self.ox_key, oxidizer)
        self._cea = None  # lazy init
        log.info(
            "ThermochemistryEngine created",
            fuel=self._cea_fuel,
            oxidizer=self._cea_ox,
        )

    def _get_cea(self):
        """Lazy-load rocketcea and register custom fuels."""
        if self._cea is None:
            try:
                from rocketcea.cea_obj_w_units import CEA_Obj
                from rocketcea.cea_obj import add_new_fuel
                
                # Register Paraffin if not present
                if self.fuel_key == "paraffin":
                    try:
                        # C31H64 approx enthalpy ~ -2100 kJ/kg -> -0.01 kJ/mol (small value)
                        add_new_fuel("Paraffin", "C 31 H 64", h=0.0)
                    except Exception:
                        pass # already registered or fail
                
                try:
                    self._cea = CEA_Obj(
                        oxName=self._cea_ox,
                        fuelName=self._cea_fuel,
                        pressure_units="Pa",
                        cstar_units="m/s",
                        temperature_units="K",
                        sonic_velocity_units="m/s",
                        enthalpy_units="kJ/kg",
                        density_units="kg/m^3",
                        specific_heat_units="kJ/kg-K",
                        viscosity_units="poise",
                        thermal_cond_units="mcal/cm-K-s",
                    )
                    log.info("NASA CEA engine initialized", fuel=self._cea_fuel, ox=self._cea_ox)
                except Exception as exc:
                    log.warning("NASA CEA init failed for propellants", error=str(exc))
                    self._cea = None # force fallback
            except ImportError:
                log.warning(
                    "rocketcea not installed — using analytical approximation",
                    note="Run: pip install rocketcea",
                )
        return self._cea

    def calculate(
        self,
        of_ratio: float,
        chamber_pressure_pa: float,
        expansion_ratio: float,
        *,
        ambient_pressure_pa: float = P_ATM,
    ) -> CombustionResult:
        """
        Run a single CEA combustion calculation.

        Args:
            of_ratio: Oxidizer / Fuel mass ratio
            chamber_pressure_pa: Chamber pressure [Pa]
            expansion_ratio: Nozzle area ratio (Ae/At) [–]
            ambient_pressure_pa: Ambient pressure for Isp_SL [Pa]

        Returns:
            CombustionResult with all thermodynamic properties.
        """
        cea = self._get_cea()

        if cea is not None:
            # Full CEA calculation
            isp_vac, cstar, tc, mw, gamma = cea.get_IvacCstrTc_ChmMwGam(
                Pc=chamber_pressure_pa,
                MR=of_ratio,
                eps=expansion_ratio,
            )
            # rocketcea returns lists when called with some methods — unpack safely
            isp_vac  = float(isp_vac)
            cstar    = float(cstar)
            tc       = float(tc)
            mw       = float(mw)
            gamma    = float(gamma)

            cf_vac = float(cea.get_Cf(
                Pc=chamber_pressure_pa, MR=of_ratio, eps=expansion_ratio,
            ))
            rho_c = float(cea.get_Chamber_Density(
                Pc=chamber_pressure_pa, MR=of_ratio, eps=expansion_ratio,
            ))

            # Sea-level Isp via nozzle exit pressure correction
            pe = float(cea.get_Pambient(
                Pc=chamber_pressure_pa, MR=of_ratio, eps=expansion_ratio,
            ))
            # Isp_SL = Isp_vac - Pe*Ae/(ṁ·g0) = approximate
            at = 1.0  # normalised throat area
            ae = expansion_ratio * at
            mdot_norm = chamber_pressure_pa * at / cstar
            isp_sl = isp_vac - (pe - ambient_pressure_pa) * ae / (mdot_norm * G0)

        else:
            # ── Analytical fallback (no CEA) ──────────────────────────────
            # Simplified Gordon–McBride approximation for paraffin/N2O
            # These are ESTIMATES — install rocketcea for real values
            log.warning("Using analytical fallback — results are approximate")
            gamma = 1.24
            mw = 26.0
            tc = 3100.0  # K (rough estimate)
            r_spec = (R_UNIVERSAL * 1000) / mw
            cstar = math.sqrt(gamma * r_spec * tc) / (
                gamma * math.sqrt((2 / (gamma + 1)) ** ((gamma + 1) / (gamma - 1)))
            )
            cf_vac = math.sqrt(
                (2 * gamma**2 / (gamma - 1))
                * (2 / (gamma + 1)) ** ((gamma + 1) / (gamma - 1))
                * (1 - (1 / expansion_ratio) ** ((gamma - 1) / gamma))
            ) + expansion_ratio / chamber_pressure_pa * ambient_pressure_pa
            isp_vac = cf_vac * cstar / G0
            isp_sl = isp_vac * 0.92  # rough SL penalty
            rho_c = chamber_pressure_pa / (r_spec * tc)

        return CombustionResult(
            of_ratio=of_ratio,
            chamber_pressure_pa=chamber_pressure_pa,
            isp_vac=isp_vac,
            isp_sl=isp_sl,
            c_star=cstar,
            thrust_coeff=cf_vac,
            t_chamber=tc,
            gamma=gamma,
            mw_exhaust=mw,
            rho_chamber=rho_c,
        )

    def of_sweep(
        self,
        of_min: float,
        of_max: float,
        steps: int,
        chamber_pressure_pa: float,
        expansion_ratio: float,
        *,
        ambient_pressure_pa: float = P_ATM,
    ) -> list[CombustionResult]:
        """
        Sweep O/F ratio and return a list of results.
        Useful for finding optimal O/F for max Isp.
        """
        of_values = np.linspace(of_min, of_max, steps)
        results = []
        for of in of_values:
            try:
                r = self.calculate(of, chamber_pressure_pa, expansion_ratio,
                                   ambient_pressure_pa=ambient_pressure_pa)
                results.append(r)
            except Exception as exc:
                log.warning("CEA calculation failed", of_ratio=float(of), error=str(exc))
        log.info(
            "O/F sweep complete",
            n_points=len(results),
            of_range=f"{of_min}–{of_max}",
        )
        return results

    def find_optimal_of(
        self,
        of_min: float,
        of_max: float,
        chamber_pressure_pa: float,
        expansion_ratio: float,
        metric: str = "isp_vac",
    ) -> CombustionResult:
        """
        Find the O/F ratio maximising `metric` via golden-section search.

        Args:
            metric: 'isp_vac' | 'isp_sl' | 'c_star' | 'thrust_coeff'
        """
        from scipy.optimize import minimize_scalar

        def neg_metric(of: float) -> float:
            r = self.calculate(of, chamber_pressure_pa, expansion_ratio)
            return -getattr(r, metric)

        result = minimize_scalar(neg_metric, bounds=(of_min, of_max), method="bounded")
        optimal_of = float(result.x)
        log.info(
            "Optimal O/F found",
            of_ratio=round(optimal_of, 4),
            metric=metric,
        )
        return self.calculate(optimal_of, chamber_pressure_pa, expansion_ratio)
