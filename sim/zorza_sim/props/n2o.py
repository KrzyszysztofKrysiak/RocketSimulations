"""Wlasciwosci N2O.

Rownanie stanu: CoolProp (Lemmon-Span 2006) — TYLKO EOS. CoolProp NIE MA modelu
transportowego dla N2O (wywolanie lepkosci rzuca wyjatek), wiec lepkosc cieczy
nasyconej idzie z wlasnej tabeli interpolowanej.

UWAGA (verify/assumptions.yaml, wpis A-VISC): wartosci tabeli lepkosci sa
robocze, do potwierdzenia zrodlem ESDU 91022 / IHS przed Faza 2. Testy trzymaja
szerokie pasmo tolerancji, dopoki zrodlo nie zostanie przypiete.

Zakres waznosci modulu: 0..36 degC (nasycenie, faza ciekla obecna). Poza nim —
jawny wyjatek, nie ciche ekstrapolowanie.
"""
from __future__ import annotations

import CoolProp.CoolProp as CP

from ..units import Q_, to_kelvin, ureg

FLUID = "N2O"
T_MIN_K = 273.15          # 0 degC
T_MAX_K = 309.15          # 36 degC (punkt krytyczny 309.52 K)
RHO_CRIT = Q_(452.93, "kg/m^3")   # CoolProp RHOCRIT dla N2O

# Lepkosc dynamiczna cieczy nasyconej [degC -> mPa*s] — ROBOCZA, patrz naglowek.
_VISC_TABLE = [
    (0.0, 0.0730),
    (10.0, 0.0678),
    (20.0, 0.0628),
    (30.0, 0.0575),
    (36.0, 0.0530),
]


class OutOfValidityRange(ValueError):
    """Temperatura poza zakresem waznosci modelu (0..36 degC)."""


def _tk(temperature: Q_) -> float:
    tk = to_kelvin(temperature)
    if not (T_MIN_K <= tk <= T_MAX_K):
        raise OutOfValidityRange(
            f"T={tk:.2f} K poza zakresem waznosci [{T_MIN_K}, {T_MAX_K}] K"
        )
    return tk


def p_sat(temperature: Q_) -> Q_:
    """Cisnienie nasycenia."""
    return Q_(CP.PropsSI("P", "T", _tk(temperature), "Q", 0, FLUID), "Pa")


def rho_liquid(temperature: Q_) -> Q_:
    """Gestosc cieczy nasyconej."""
    return Q_(CP.PropsSI("D", "T", _tk(temperature), "Q", 0, FLUID), "kg/m^3")


def rho_vapor(temperature: Q_) -> Q_:
    """Gestosc pary nasyconej."""
    return Q_(CP.PropsSI("D", "T", _tk(temperature), "Q", 1, FLUID), "kg/m^3")


def enthalpy_liquid(temperature: Q_) -> Q_:
    return Q_(CP.PropsSI("H", "T", _tk(temperature), "Q", 0, FLUID), "J/kg")


def speed_of_sound_liquid(temperature: Q_) -> Q_:
    return Q_(CP.PropsSI("A", "T", _tk(temperature), "Q", 0, FLUID), "m/s")


def viscosity_liquid(temperature: Q_) -> Q_:
    """Lepkosc dynamiczna cieczy nasyconej — interpolacja liniowa wlasnej tabeli."""
    tk = _tk(temperature)
    tc = tk - 273.15
    pts = _VISC_TABLE
    if tc <= pts[0][0]:
        mu = pts[0][1]
    elif tc >= pts[-1][0]:
        mu = pts[-1][1]
    else:
        for (t0, m0), (t1, m1) in zip(pts, pts[1:]):
            if t0 <= tc <= t1:
                mu = m0 + (m1 - m0) * (tc - t0) / (t1 - t0)
                break
    return Q_(mu, "mPa*s")


def pressure_isochoric(temperature: Q_, bulk_density: Q_) -> Q_:
    """Cisnienie w zamknietym zbiorniku o zadanej gestosci calkowitej.

    Dwufazowo (rho < rho_l(T) i istnieje podzial faz) -> p_sat(T).
    Po hydraulicznym zapelnieniu (ciecz sciesniona) -> P(T, rho) z EOS.
    Uzywane przez crosscheck izochory tankowania (plan sekcja 5.1).
    """
    tk = _tk(temperature)
    rho = bulk_density.to("kg/m^3").magnitude
    rho_l = CP.PropsSI("D", "T", tk, "Q", 0, FLUID)
    rho_v = CP.PropsSI("D", "T", tk, "Q", 1, FLUID)
    if rho_v <= rho <= rho_l:
        return Q_(CP.PropsSI("P", "T", tk, "Q", 0, FLUID), "Pa")
    return Q_(CP.PropsSI("P", "T", tk, "D", rho, FLUID), "Pa")
