"""Faza 3: wytrzymalosc komory i termika scianki — liczby sesji 2026-08-08."""
import pytest

from zorza_sim.structures.case import analyze_case, knockdown
from zorza_sim.thermal.wall import ablator_check, bare_wall_time_to
from zorza_sim.units import Q_


def test_sf_komory_na_zimno():
    r = analyze_case(Q_(57, "mm"), Q_(60, "mm"), Q_(35, "bar"), Q_(276, "MPa"))
    assert r.hoop_stress.magnitude == pytest.approx(68.25, rel=0.01)
    assert r.sf_cold == pytest.approx(4.04, abs=0.05)
    assert r.hydro_test.magnitude == pytest.approx(67.5, rel=0.02)


def test_sf_zalamuje_sie_z_temperatura():
    r = analyze_case(Q_(57, "mm"), Q_(60, "mm"), Q_(35, "bar"), Q_(276, "MPa"))
    assert r.sf_at_200c == pytest.approx(4.04 * 0.65, abs=0.1)
    assert r.sf_at_250c < 2.0
    assert knockdown(300) == pytest.approx(0.20)


def test_gola_scianka_umiera_w_ulamku_sekundy():
    """Sesja: h=500-1500 W/m2K, gaz 3100 K -> 300 C w 0,24-0,72 s."""
    for h, lo, hi in ((500, 0.5, 0.9), (1000, 0.25, 0.45), (1500, 0.15, 0.30)):
        t = bare_wall_time_to(Q_(300, "degC"), Q_(1.5, "mm"), Q_(h, "W/m^2/K"),
                              Q_(3100, "K"))
        assert lo <= t.magnitude <= hi, f"h={h}: {t}"


def test_ablator_3mm_chroni_przez_palenie():
    """Konserwatywnie (strona goraca 900 K, zero ablacji): 3 mm fenolu
    k~0,3 W/mK musi utrzymac scianke <200 C przez 8 s."""
    r = ablator_check(Q_(3, "mm"), Q_(0.3, "W/m/K"), Q_(1.5, "mm"),
                      Q_(8, "s"), Q_(900, "K"))
    assert r.ok, f"scianka {r.wall_temp_end}"


def test_luz_1mm_nie_wystarcza():
    """1 mm zamiast 3-4 mm: scianka przekracza kryterium (potwierdzenie
    ustalenia sesji, ze luz 1 mm to nie jest izolacja)."""
    r = ablator_check(Q_(1, "mm"), Q_(0.3, "W/m/K"), Q_(1.5, "mm"),
                      Q_(8, "s"), Q_(900, "K"))
    assert not r.ok
