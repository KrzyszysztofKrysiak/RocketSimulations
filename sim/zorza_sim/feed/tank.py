"""Zbiornik samoprezny N2O — stan statyczny (Faza 1).

Dynamiczny blowdown (model rownowagowy, walidacja Whitmore-Chandler) wchodzi
w Fazie 2; tutaj definiujemy stan poczatkowy i straznikow tankowania.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..props import n2o
from ..units import Q_

# Bisekcja po temperaturze w zakresie waznosci modulu wlasciwosci.
_T_LO_C, _T_HI_C = 0.0, 36.0


@dataclass(frozen=True)
class TankState:
    temperature: Q_
    pressure: Q_
    mass_total: Q_
    volume: Q_
    liquid_volume_fraction: float
    mass_liquid: Q_
    mass_vapor: Q_


class OverfillError(ValueError):
    """Masa napelnienia nie miesci sie w zbiorniku w zadanej temperaturze."""


def initial_state(volume: Q_, fill_mass: Q_, temperature: Q_) -> TankState:
    """Rownowagowy podzial faz: m = rho_l*V_l + rho_v*(V - V_l)."""
    rho_l = n2o.rho_liquid(temperature)
    rho_v = n2o.rho_vapor(temperature)
    v = volume.to("m^3")
    m = fill_mass.to("kg")
    v_liq = (m - rho_v * v) / (rho_l - rho_v)
    frac = float((v_liq / v).to("dimensionless").magnitude)
    if frac >= 1.0:
        raise OverfillError(
            f"zbiornik hydraulicznie pelny: {fill_mass} w {volume} przy {temperature}"
        )
    if frac < 0.0:
        frac = 0.0
        v_liq = 0.0 * v
    m_liq = (rho_l * v_liq).to("kg")
    return TankState(
        temperature=temperature,
        pressure=n2o.p_sat(temperature),
        mass_total=m,
        volume=v,
        liquid_volume_fraction=frac,
        mass_liquid=m_liq,
        mass_vapor=(m - m_liq).to("kg"),
    )


def hydraulic_full_temperature(volume: Q_, fill_mass: Q_) -> Q_:
    """Temperatura, przy ktorej ciecz wypelnia caly zbiornik (rho_l(T) = m/V).

    Powyzej niej cisnienie rosnie stromo po izochorze cieczy — granica
    bezpieczenstwa tankowania (plan sekcja 5.1, crosscheck 'izochora').
    """
    target = (fill_mass.to("kg") / volume.to("m^3")).magnitude

    def rho_l_at(tc: float) -> float:
        return n2o.rho_liquid(Q_(tc, "degC")).magnitude

    lo, hi = _T_LO_C, _T_HI_C
    if rho_l_at(hi) > target:
        # nawet przy 36 degC gestosc cieczy przekracza m/V -> pelny poza zakresem
        return Q_(hi, "degC")
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if rho_l_at(mid) > target:
            lo = mid
        else:
            hi = mid
    return Q_(0.5 * (lo + hi), "degC")


def pad_pressure_check(volume: Q_, fill_mass: Q_, max_pad_temperature: Q_, meop: Q_) -> dict:
    """Asercja 5.2: p_izochora(max_pad_temperature) < MEOP."""
    rho_bulk = (fill_mass.to("kg") / volume.to("m^3"))
    p = n2o.pressure_isochoric(max_pad_temperature, rho_bulk)
    return {
        "p_at_max_pad": p.to("bar"),
        "meop": meop.to("bar"),
        "ok": bool(p < meop),
    }
