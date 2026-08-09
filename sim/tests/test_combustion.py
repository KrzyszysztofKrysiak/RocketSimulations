"""Termochemia CEA parafina/N2O_liq.

Referencje: wlasny przebieg CEA 2026-08-09 (backend `cea` 3.3.2, karta
parafiny -938,1 kJ/mol, N2O ciekly 20 C z korekta CoolProp). Zderzenie
z tabelami literaturowymi — po zamknieciu research (A-TERMO); ksztalt krzywej
(szczyt c* przy O/F 6,5-8,5, stechiometria ~9,4) juz teraz zgodny z analiza.
"""
import pytest

from zorza_sim.ballistics.combustion import CeaParaffinN2O
from zorza_sim.units import Q_


@pytest.fixture(scope="module")
def cea():
    return CeaParaffinN2O(t_tank_k=293.15, eps=6.05)


def test_punkt_projektowy_of_45(cea):
    s = cea.chamber(4.5, Q_(35, "bar"))
    assert s.tc.magnitude == pytest.approx(2652, rel=0.03)
    assert s.cstar.magnitude == pytest.approx(1509, rel=0.03)
    assert 1.22 <= s.gamma <= 1.28


def test_szczyt_cstar_w_pasmie_literatury(cea):
    """Optimum Isp/c* wg analizy: O/F 6,3-8,5 — szczyt c* musi lezec w tym pasmie."""
    ofs = [3.5, 4.0, 4.5, 5.0, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.4]
    cstars = {of: cea.chamber(of, Q_(35, "bar")).cstar.magnitude for of in ofs}
    best = max(cstars, key=cstars.get)
    assert 6.3 <= best <= 8.5, f"szczyt c* przy O/F={best}"


def test_nizszy_of_chlodniejsza_komora(cea):
    """Rada SpaceForest (D-001): zejscie z O/F obniza obciazenie cieplne."""
    t45 = cea.chamber(4.5, Q_(35, "bar")).tc.magnitude
    t60 = cea.chamber(6.0, Q_(35, "bar")).tc.magnitude
    assert t45 < t60 - 300  # przy 4,5 chlodniej o >300 K


def test_gamma_w_pasmie_dyszy(cea):
    """Cross-check dyszy zakladal gamma 1,20-1,30 — termochemia musi to trzymac."""
    for of in (4.0, 4.5, 5.0):
        g = cea.chamber(of, Q_(35, "bar")).gamma
        assert 1.20 <= g <= 1.30


def test_of_poza_zakresem_rzuca(cea):
    with pytest.raises(ValueError):
        cea.chamber(0.5, Q_(35, "bar"))
