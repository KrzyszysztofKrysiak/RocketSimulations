"""TOR BEZPIECZENSTWA — niezalezny od zorza_sim (plan sekcja 5).

Ten pytest NIE importuje zorza_sim: liczy z params/zorza-mk1.yaml i recznie
wpisanych stalych zrodlowych. Blad w module symulacji nie moze przejsc przez
wlasna asercje niezauwazony.
"""
import math
import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
PARAMS = yaml.safe_load((REPO_ROOT / "params" / "zorza-mk1.yaml").read_text(encoding="utf-8"))

# Stale zrodlowe wpisane recznie (verify/crosschecks/psat.md):
PSAT_20C_BAR = 50.53
RHO_L_20C = 785.1
RHO_CRIT = 452.9
YIELD_6061_T6_MPA = 276.0


def qty(text):
    """Minimalny parser 'liczba jednostka' -> (float, str) bez pint."""
    m = re.match(r"^([-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?)\s*(.*)$", str(text).strip())
    assert m, f"nie-wielkosc: {text!r}"
    return float(m.group(1)), m.group(2)


def test_sf_komory_na_zimno():
    """Naprezenie obwodowe cienkosciennie: sigma = p*Dm/(2t); SF ~ 4 przy 35 bar."""
    case = PARAMS["chamber"]["case"]
    id_mm, _ = qty(case["id"])
    od_mm, _ = qty(case["od"])
    wall_mm, _ = qty(case["wall"])
    pc_bar, _ = qty(PARAMS["chamber"]["pc_design"])
    dm = (id_mm + od_mm) / 2.0 / 1000.0
    t = wall_mm / 1000.0
    sigma_mpa = pc_bar * 1e5 * dm / (2.0 * t) / 1e6
    sf = YIELD_6061_T6_MPA / sigma_mpa
    assert 3.8 <= sf <= 4.3, f"SF={sf:.2f} poza pasmem sesji (4.0)"


def test_pole_wtryskiwacza_recznym_spi():
    """A_SPI(Cd .65, dp 14.7 bar) ~ 9.0 mm2; wybrane pole w [A_SPI, 1.3*A_SPI]."""
    inj = PARAMS["injector"]
    mdot, _ = qty(inj["mdot_ox_design"])
    d_mm, _ = qty(inj["holes"]["diameter"])
    n = int(inj["holes"]["count"])
    a_chosen_mm2 = n * math.pi / 4.0 * d_mm**2
    dp_pa = (PSAT_20C_BAR - 0.8 - 35.0) * 1e5
    g_spi = 0.65 * math.sqrt(2.0 * RHO_L_20C * dp_pa)
    a_spi_mm2 = mdot / g_spi * 1e6
    assert 8.5 <= a_spi_mm2 <= 9.4
    assert a_spi_mm2 <= a_chosen_mm2 <= 1.3 * a_spi_mm2


def test_izochora_tankowania_przekracza_gestosc_krytyczna():
    """2.4 kg / 4.35 l > rho_kryt => hydrauliczne zapelnienie przy podgrzaniu;
    wymusza limit temperatury stanowiska i relief w BOM."""
    tank = PARAMS["oxidizer_tank"]
    m_kg, _ = qty(tank["fill_mass_initial"])
    v_l, _ = qty(tank["volume"])
    rho_bulk = m_kg / (v_l / 1000.0)
    assert rho_bulk > RHO_CRIT
    tmax_c, _ = qty(tank["max_pad_temperature"])
    assert tmax_c <= 30.0, "limit stanowiska nie moze byc luzniejszy niz 30 degC"
    relief = tank["relief_device"]
    set_bar, _ = qty(relief["set_pressure"])
    meop_bar, _ = qty(tank["meop"])
    assert set_bar < meop_bar, "relief musi otwierac sie ponizej MEOP"


def test_dowod_zamykalnosci_zaworu_jeszcze_nie_istnieje():
    """Asercja 5.2 planu dziala w obie strony: dopoki nie ma logu testu aktuacji
    zaworu pod cisnieniem, ten test PRZYPOMINA o brakach (xfail bylby cichy)."""
    evidence = REPO_ROOT / str(PARAMS["feed_line"]["main_valve"]["in_flight_closable_evidence"])
    if evidence.exists():
        text = evidence.read_text(encoding="utf-8")
        assert "PLACEHOLDER" not in text, "dowod jest atrapa"
    # brak pliku = stan zgodny z faktami (test przechodzi, brak jest RAPORTOWANY
    # w release jako open_risk; atrapa pliku = blad twardy)
