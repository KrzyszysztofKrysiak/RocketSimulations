"""Niezalezny cross-check statecznosci: kanoniczny Barrowman (czysty Python).

Wzorzec: RocketSimulations core/stability.py (audyt 2026-08-08, werdykt
POPRAW_I_PORTUJ) z poprawka audytu: w mianowniku CN statecznikow stoi dlugosc
LINII SRODKOWEJ CIECIWY (l_mid), nie sam skos krawedzi natarcia. Funkcja
cn_fins_broken() utrwala blad ich design/components.py:69-71 (bez czynnika 4,
bez interferencji K, span w mianowniku) jako test negatywny — dowod, czemu
poprawka istnieje (odwrocony znak werdyktu statecznosci).
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class FinSet:
    n: int
    root_chord: float      # [m]
    tip_chord: float       # [m]
    span: float            # [m]
    sweep: float           # [m] przesuniecie krawedzi natarcia nasada->koncowka
    x_root_le: float       # [m] polozenie krawedzi natarcia u nasady od czubka


def cn_fins(fins: FinSet, d_ref: float) -> float:
    """Kanoniczny Barrowman: K * 4N(S/d)^2 / (1 + sqrt(1 + (2*l_mid/(Cr+Ct))^2))."""
    r = d_ref / 2.0
    k_interference = 1.0 + r / (fins.span + r)
    l_mid = math.sqrt(
        fins.span**2
        + (fins.sweep + fins.tip_chord / 2.0 - fins.root_chord / 2.0) ** 2)
    return (k_interference * 4.0 * fins.n * (fins.span / d_ref) ** 2) / (
        1.0 + math.sqrt(1.0 + (2.0 * l_mid / (fins.root_chord + fins.tip_chord)) ** 2))


def cn_fins_broken(fins: FinSet, d_ref: float) -> float:
    """Reprodukcja bledu RocketSimulations design/components.py:69-71:
    bez czynnika 4, bez K, span zamiast linii srodkowej. NIE UZYWAC w projekcie."""
    return (fins.n * (fins.span / d_ref) ** 2) / (
        1.0 + math.sqrt(1.0 + (2.0 * fins.span / (fins.root_chord + fins.tip_chord)) ** 2))


def x_cp_fins(fins: FinSet) -> float:
    """Polozenie CP statecznikow od czubka rakiety (kanon Barrowmana)."""
    cr, ct, xr = fins.root_chord, fins.tip_chord, fins.sweep
    x_local = xr / 3.0 * (cr + 2.0 * ct) / (cr + ct) + (
        1.0 / 6.0) * (cr + ct - cr * ct / (cr + ct))
    return fins.x_root_le + x_local


def cp_total(cn_nose: float, x_nose: float, cn_f: float, x_f: float) -> float:
    return (cn_nose * x_nose + cn_f * x_f) / (cn_nose + cn_f)


def stability_margin_cal(cp: float, cg: float, d_ref: float) -> float:
    return (cp - cg) / d_ref
