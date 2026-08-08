"""Jednostki: kazda wielkosc fizyczna na granicy modulow jest pint.Quantity.

Konwencja twarda nr 3 planu: gola liczba float na granicy modulow nie przechodzi
review. Jedyny udokumentowany wyjatek: wspolczynnik `a` prawa regresji
r = a * Gox^n — jego jednostka zalezy od n, wiec trzymamy go jako float
w konwencji: a wyrazone w mm/s przy Gox znormalizowanym do 1 kg/(m^2*s).
"""
from __future__ import annotations

import re

from pint import UnitRegistry

ureg = UnitRegistry()
Q_ = ureg.Quantity


class UnitError(ValueError):
    """Wielkosc bez jednostki albo o zlym wymiarze."""


def parse_qty(value: object, expected_dim: str) -> Q_:
    """Parsuje 'liczba jednostka' -> Quantity; odrzuca gole liczby.

    expected_dim: wymiar pint, np. '[length]', '[mass]/[time]',
    albo 'degC' dla temperatur (jednostki niemultiplikatywne).
    """
    if isinstance(value, bool) or value is None:
        raise UnitError(f"nie-wielkosc: {value!r}")
    if isinstance(value, (int, float)):
        raise UnitError(f"wielkosc bez jednostki: {value!r} (oczekiwano {expected_dim})")
    text = str(value).strip()
    m = re.match(r"^([-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)\s*(.+)$", text)
    if m:
        # jawna konstrukcja (wartosc, jednostka) — dziala tez dla jednostek
        # z przesunieciem (degC), ktorych pint nie sparsuje z lancucha iloczynem
        try:
            q = ureg.Quantity(float(m.group(1)), m.group(2).strip())
        except Exception as exc:  # nieznana jednostka itp.
            raise UnitError(f"nie mozna sparsowac {value!r}: {exc}") from exc
    else:
        q = ureg.Quantity(text)
    if expected_dim == "[temperature]":
        if not q.check("[temperature]"):
            raise UnitError(f"zly wymiar {value!r}: oczekiwano temperatury")
        return q
    if q.dimensionless and expected_dim != "dimensionless":
        raise UnitError(f"wielkosc bez jednostki: {value!r} (oczekiwano {expected_dim})")
    if expected_dim != "dimensionless" and not q.check(expected_dim):
        raise UnitError(f"zly wymiar {value!r}: oczekiwano {expected_dim}")
    return q


def to_kelvin(q: Q_) -> float:
    """Temperatura -> K (float, do wywolan CoolProp)."""
    return q.to("kelvin").magnitude


def si(q: Q_) -> float:
    """Quantity -> wartosc w jednostkach bazowych SI (float, do rachunku)."""
    return q.to_base_units().magnitude
