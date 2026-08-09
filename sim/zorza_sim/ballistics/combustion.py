"""Termochemia parafina/N2O — backend NASA CEA (pakiet `cea` z PyPI, plan §2.2).

Reagenty wlasne (karty jak w klasycznym CEA):
- parafina C32H66, hf = -938,1 kJ/mol (standardowa karta wosku C32H66(a),
  -224 200 cal/mol) — wpis A-HF w verify/assumptions.yaml, wplyw na c* maly;
- N2O CIEKLY w temperaturze zbiornika: hf_liq(T) = hf_gas(298) - [h_g(298,1bar)
  - h_liq(T,sat)]*MW, roznice entalpii z CoolProp (rygorystycznie, bez tabel
  z RocketSimulations — zakaz A-TERMO-RS).

Sanity (2026-08-09, Pc=35 bar, eps 6,05): szczyt c* przy O/F~7 (1597 m/s),
Tc(4,5)=2652 K, gamma_s(4,5)=1,249 — zgodne z pasmami analizy sesji.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import CoolProp.CoolProp as CP

from ..units import Q_

HF_N2O_GAS_KJMOL = 82.05      # JANAF, gaz, 298.15 K
HF_PARAFFIN_KJMOL = -938.1    # karta CEA C32H66(a): -224200 cal/mol (A-HF)
MW_N2O_KG = 44.013e-3


def _hf_n2o_liquid_kjmol(t_tank_k: float) -> float:
    h_g = CP.PropsSI("H", "T", 298.15, "P", 1e5, "N2O")
    h_l = CP.PropsSI("H", "T", t_tank_k, "Q", 0, "N2O")
    return HF_N2O_GAS_KJMOL - (h_g - h_l) * MW_N2O_KG / 1000.0


@dataclass(frozen=True)
class CombustionState:
    of: float
    pc: Q_
    tc: Q_
    cstar: Q_          # teoretyczne (sprawnosc eta_cstar nakladana w transient)
    gamma: float
    mw: Q_


class CeaParaffinN2O:
    """Rownowaga komory dla parafina/N2O_liq; wyniki cache'owane po (of, pc)."""

    def __init__(self, t_tank_k: float = 293.15, eps: float = 6.05,
                 fuel_formula: dict | None = None, fuel_mw: float = 450.88,
                 fuel_hf_kjmol: float = HF_PARAFFIN_KJMOL,
                 oxid_gas: bool = False) -> None:
        """oxid_gas=True: N2O gazowy @298 K (spec referencyjna UKZN do walidacji
        tabela cea_c50h102_ukzn.yaml); domyslnie N2O CIEKLY w T zbiornika."""
        import cea
        from cea.lib.libcea import Reactant

        if not cea.is_initialized():
            cea.init()
        self._eps = eps
        self._fuel = Reactant(
            "paraffin", formula=fuel_formula or {"C": 32.0, "H": 66.0},
            molecular_weight=fuel_mw,
            enthalpy=fuel_hf_kjmol, enthalpy_units="kJ/mol", temperature=298.15)
        if oxid_gas:
            self._oxid = Reactant(
                "N2O_g", formula={"N": 2.0, "O": 1.0}, molecular_weight=44.013,
                enthalpy=HF_N2O_GAS_KJMOL, enthalpy_units="kJ/mol", temperature=298.15)
            self._t_reac = [298.15, 298.15]
        else:
            self._oxid = Reactant(
                "N2O_liq", formula={"N": 2.0, "O": 1.0}, molecular_weight=44.013,
                enthalpy=_hf_n2o_liquid_kjmol(t_tank_k), enthalpy_units="kJ/mol",
                temperature=t_tank_k)
            self._t_reac = [298.15, t_tank_k]
        self._solve = lru_cache(maxsize=512)(self._solve_impl)

    def _solve_impl(self, of_r: float, pc_bar_r: float):
        from cea.matlab import rocket_solve

        return rocket_solve(
            [self._fuel, self._oxid], pc=pc_bar_r, of_ratio=of_r,
            fuel_amounts=[1.0, 0.0], oxid_amounts=[0.0, 1.0],
            T_reac=self._t_reac, supar=[self._eps])

    def chamber(self, of: float, pc: Q_) -> CombustionState:
        if not (1.0 <= of <= 20.0):
            raise ValueError(f"O/F={of} poza zakresem sensownosci")
        # zaokraglenie kluczy cache — c* zmienia sie wolno z of/pc
        s = self._solve(round(of, 2), round(pc.to("bar").magnitude, 1))
        if not s.converged:
            raise RuntimeError(f"CEA nie zbieglo dla O/F={of}, pc={pc}")
        return CombustionState(
            of=of, pc=pc,
            tc=Q_(float(s.T[0]), "K"),
            cstar=Q_(float(s.c_star[-1]), "m/s"),
            gamma=float(s.gamma_s[0]),
            mw=Q_(float(s.MW[0]), "g/mol"),
        )
