"""Detektor dryfu: Wagner (verify/, bez CoolProp) vs props.n2o (CoolProp).

Jedyny dozwolony most miedzy torami (plan PR-a z audytu RocketSimulations):
jesli ktorykolwiek tor zdryfuje, ten test pada pierwszy.
"""
import importlib.util
from pathlib import Path

from zorza_sim.props import n2o
from zorza_sim.units import Q_

_spec = importlib.util.spec_from_file_location(
    "wagner_psat",
    Path(__file__).resolve().parents[2] / "verify" / "crosschecks" / "wagner_psat.py",
)
_wagner = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_wagner)


def test_wagner_vs_coolprop_caly_zakres():
    for tc10 in range(0, 361, 5):  # 0.0 .. 36.0 co 0.5 degC
        tc = tc10 / 10.0
        p_cp = n2o.p_sat(Q_(tc, "degC")).to("Pa").magnitude
        p_wg = _wagner.p_sat_wagner_pa(tc + 273.15)
        assert abs(p_wg - p_cp) / p_cp <= 0.0015, f"dryf przy {tc} C"
