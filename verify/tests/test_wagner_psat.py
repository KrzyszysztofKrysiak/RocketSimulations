"""Cross-check Wagnera vs wartosci wpisane NA SZTYWNO (nie vs props/n2o —
inaczej nie bylby niezalezny; detektor dryfu obu torow zyje w sim/tests/)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "crosschecks"))
from wagner_psat import p_sat_wagner_pa  # noqa: E402

# Referencje sesji 2026-08-08 (CoolProp Lemmon-Span, potwierdzenie NIST):
REFS = [(0.0, 31.22), (10.0, 40.01), (20.0, 50.53), (30.0, 63.08), (35.0, 70.31)]


def test_wagner_odtwarza_referencje():
    for tc, p_ref_bar in REFS:
        p_bar = p_sat_wagner_pa(tc + 273.15) / 1e5
        blad = abs(p_bar - p_ref_bar) / p_ref_bar
        assert blad <= 0.001, f"{tc} C: {p_bar:.3f} vs {p_ref_bar} bar (blad {blad:.4%})"


def test_wagner_poza_zakresem_rzuca():
    import pytest
    with pytest.raises(ValueError):
        p_sat_wagner_pa(120.0)
    with pytest.raises(ValueError):
        p_sat_wagner_pa(320.0)
