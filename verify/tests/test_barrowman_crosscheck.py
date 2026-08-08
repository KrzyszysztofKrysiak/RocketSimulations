"""Cross-check Barrowmana na geometrii testowej z audytu RocketSimulations
(ich tests/test_zorza.py — geometria, na ktorej ich design/ dawal SM=-1,21
"NIESTABILNA", a kanon daje +3,1...+3,4 "STABILNA").

Zalozenia zadeklarowane jawnie (geometria zrodlowa nie definiuje skosu ani
ksztaltu noska): prosta krawedz splywu => sweep = Cr - Ct; nosek stozkowy
=> X_n = 0,666*L. Wartosci oczekiwane przeliczone niezaleznie w sesji:
CN_fin = 9,041; CP = 1,233 m; CG = 0,916 m; SM = +3,17 cal.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "crosschecks"))
from barrowman_sm import (  # noqa: E402
    FinSet, cn_fins, cn_fins_broken, cp_total, stability_margin_cal, x_cp_fins)

# Geometria z RocketSimulations tests/test_zorza.py:
D_REF = 0.1
NOSE_LEN, NOSE_MASS = 0.3, 0.5
BODY_LEN, BODY_MASS, BODY_FROM = 1.2, 4.0, 0.3
FINS = FinSet(n=4, root_chord=0.15, tip_chord=0.08, span=0.1,
              sweep=0.15 - 0.08, x_root_le=1.4)
FINS_MASS = 0.8

CN_NOSE = 2.0
X_NOSE = 0.666 * NOSE_LEN


def _cg() -> float:
    m = NOSE_MASS + BODY_MASS + FINS_MASS
    return (NOSE_MASS * NOSE_LEN / 2.0
            + BODY_MASS * (BODY_FROM + BODY_LEN / 2.0)
            + FINS_MASS * (FINS.x_root_le + FINS.root_chord / 2.0)) / m


def test_cn_statecznikow_kanonicznie():
    cn = cn_fins(FINS, D_REF)
    assert 9.0 <= cn <= 9.2, f"CN_fin={cn:.3f} (oczekiwane pasmo weryfikatora 9,0-9,2)"


def test_sm_dodatni_i_w_pasmie():
    cn_f = cn_fins(FINS, D_REF)
    cp = cp_total(CN_NOSE, X_NOSE, cn_f, x_cp_fins(FINS))
    sm = stability_margin_cal(cp, _cg(), D_REF)
    assert 1.22 <= cp <= 1.25, f"CP={cp:.4f} m"
    assert 3.0 <= sm <= 3.4, f"SM={sm:.2f} cal (kanon: STABILNA)"


def test_negatywny_wariant_zepsuty_odwraca_werdykt():
    """Bez czynnika 4 i K (blad design/components.py) SM wychodzi UJEMNY —
    utrwalony dowod, czemu poprawka istnieje i czego nie wolno cofnac."""
    cn_bad = cn_fins_broken(FINS, D_REF)
    assert cn_bad < 2.0  # 5,26x za malo
    cp_bad = cp_total(CN_NOSE, X_NOSE, cn_bad, x_cp_fins(FINS))
    sm_bad = stability_margin_cal(cp_bad, _cg(), D_REF)
    assert sm_bad < 0.0, f"SM_zepsuty={sm_bad:.2f} — mial byc ujemny"
