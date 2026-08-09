"""Cross-check zamrozonej dyszy 25/13/32 (eps 6,05) — bez importu zorza_sim.

Pasma zweryfikowane niezaleznie w sesji 2026-08-08 (audyt RocketSimulations
+ przeliczenie): F(35 bar) = 669-687 N dla gamma 1,20-1,30 (lambda 0,987);
ich wlasny kod dawal 677-682 N — zgodnosc trzech torow.
"""
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "crosschecks"))
from nozzle_isentropic import (  # noqa: E402
    divergence_lambda, mach_from_area_ratio, pc_for_thrust_pa, thrust_n)

REPO_ROOT = Path(__file__).resolve().parents[2]
PARAMS = yaml.safe_load((REPO_ROOT / "params" / "zorza-mk1.yaml").read_text(encoding="utf-8"))

N2O_P_CRIT_BAR = 72.45   # punkt krytyczny N2O — sufit cisnienia par (vapak)
MIN_INJ_DP_FRACTION = 0.15  # asercja stabilnosci zasilania (plan 5.2)


def _mm(text) -> float:
    m = re.match(r"^([0-9.]+)\s*mm$", str(text).strip())
    assert m, f"oczekiwano mm: {text!r}"
    return float(m.group(1))


def _nozzle():
    nz = PARAMS["nozzle"]
    dt = _mm(nz["throat_diameter"]) / 1000.0
    de = _mm(nz["exit_diameter"]) / 1000.0
    lc = _mm(nz["exit_cone_length"]) / 1000.0
    eps = float(str(nz["expansion_ratio"]))
    return dt, de, lc, eps


def test_a_ciag_na_zamrozonej_dyszy_przy_35_bar():
    dt, de, lc, eps = _nozzle()
    lam = divergence_lambda(de, dt, lc)
    assert 0.98 <= lam <= 0.995
    for gamma in (1.20, 1.25, 1.30):
        f = thrust_n(35e5, dt, eps, gamma, lam=lam)
        assert 640.0 <= f <= 700.0, f"gamma={gamma}: F={f:.0f} N poza pasmem"


def test_b_1500N_nieosiagalne_z_vapak():
    """Dowod dwustopniowy: (1) Pc(1500 N) >= 72,0 bar dla kazdej gammy 1,20-1,30
    — na granicy punktu krytycznego N2O; (2) z minimalnym spadkiem stabilnosci
    na wtryskiwaczu (15% Pc) zbiornik musialby miec >= 82,8 bar, a maksimum
    osiagalne z par N2O to 72,45 bar. Zasilanie samoprezne NIE MOZE tego dac."""
    dt, de, lc, eps = _nozzle()
    lam = divergence_lambda(de, dt, lc)
    for gamma in (1.20, 1.25, 1.30):
        pc = pc_for_thrust_pa(1500.0, dt, eps, gamma, lam=lam) / 1e5
        assert pc >= 71.9, f"gamma={gamma}: Pc(1500N)={pc:.1f} bar"
        p_tank_required = pc * (1.0 + MIN_INJ_DP_FRACTION)
        assert p_tank_required > N2O_P_CRIT_BAR, (
            f"gamma={gamma}: wymagane p_zb={p_tank_required:.1f} bar "
            f"vs sufit par {N2O_P_CRIT_BAR} bar")


def test_c_mach_wylotowy():
    _, _, _, eps = _nozzle()
    for gamma, band in ((1.20, (2.85, 3.00)), (1.25, (2.95, 3.10)), (1.30, (3.05, 3.20))):
        me = mach_from_area_ratio(eps, gamma)
        assert band[0] <= me <= band[1], f"gamma={gamma}: Me={me:.3f}"
