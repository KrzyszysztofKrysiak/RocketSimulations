"""WALIDACJA LITERATUROWA Fazy 2 (dane: verify/validation-data/*.yaml).

Trzy niezalezne zderzenia modelu z opublikowanymi danymi:
1. CEA vs tabela UKZN (C50H102+N2O_g) — DoD +-2%; zmierzone 0,17%.
2. Wtryskiwacz NHNE vs Waxman #3 — rezim roboczy +-8%; za progiem
   krytycznym znany nadmiar NHNE (brak pelnego plateau) <= +20%.
3. Blowdown rownowagowy vs ZK Test 1 — pasmo biasu EQ (Zimmerman: model
   rownowagowy ZAWYZA p(t) 10-15%; zmierzone +7..+16%, kierunek staly).
"""
import math
from pathlib import Path

import pytest
import yaml

from zorza_sim.ballistics.combustion import CeaParaffinN2O
from zorza_sim.ballistics.regression import (
    FLOODING_LIMIT_KG_M2S, GROSSE_N2O, STANFORD_N2O)
from zorza_sim.feed.blowdown import initial_blowdown_state, step
from zorza_sim.feed.injector import mdot_nhne
from zorza_sim.units import Q_

DATA_DIR = Path(__file__).resolve().parents[2] / "verify" / "validation-data"


def _load(name):
    return yaml.safe_load((DATA_DIR / name).read_text(encoding="utf-8"))


# ============================ 1. CEA vs UKZN ============================

@pytest.fixture(scope="module")
def cea_ref():
    d = _load("cea_c50h102_ukzn.yaml")
    backend = CeaParaffinN2O(
        eps=6.05,
        fuel_formula={k: float(v) for k, v in d["fuel"]["formula"].items()},
        fuel_mw=d["fuel"]["molecular_weight"],
        fuel_hf_kjmol=d["fuel"]["enthalpy_kj_mol"],
        oxid_gas=True)
    return d, backend


def test_cea_tabela_cstar(cea_ref):
    d, backend = cea_ref
    tol = d["tolerance_rel"]
    for of, cref in d["cstar_at_30bar"].items():
        c = backend.chamber(float(of), Q_(30, "bar")).cstar.magnitude
        assert c == pytest.approx(cref, rel=tol), f"O/F={of}"


def test_cea_kotwica_tc(cea_ref):
    d, backend = cea_ref
    s = backend.chamber(6.0, Q_(40, "bar"))
    assert s.tc.magnitude == pytest.approx(d["anchors"]["tc_of6_40bar_k"], rel=0.01)


def test_cea_szczyt_cstar_wg_ukzn(cea_ref):
    d, backend = cea_ref
    lo, hi = d["anchors"]["cstar_peak_of_range"]
    cs = {of: backend.chamber(of, Q_(30, "bar")).cstar.magnitude
          for of in (6.0, 6.5, 6.8, 7.0, 7.5, 8.0)}
    best = max(cs, key=cs.get)
    assert lo - 0.3 <= best <= hi + 0.3


# ======================= 2. Wtryskiwacz vs Waxman =======================

def test_wtryskiwacz_waxman(cea_ref=None):
    d = _load("waxman_injector3.yaml")
    c = d["conditions"]
    area = Q_(math.pi / 4 * float(c["d_m"]) ** 2, "m^2")
    p1 = Q_(float(c["p1_pa"]), "Pa")
    t1 = Q_(float(c["t1_k"]), "K")
    for dp_mpa, m_exp in d["points_mdot"].items():
        m = mdot_nhne(area, t1, p1, p1 - Q_(float(dp_mpa), "MPa"), c["cd"]).magnitude
        assert m == pytest.approx(m_exp, rel=d["bands"]["working_rel_tol"]), f"dP={dp_mpa}"
    # za progiem krytycznym: znany nadmiar NHNE, pilnujemy sufitu
    for dp_mpa in (1.724, 2.413):
        m = mdot_nhne(area, t1, p1, p1 - Q_(dp_mpa, "MPa"), c["cd"]).magnitude
        ratio = m / d["plateau"]["mdot_crit_kgs"]
        assert d["bands"]["beyond_critical_ratio_min"] <= ratio <= d["bands"]["beyond_critical_ratio_max"]


# ===================== 3. Blowdown vs ZK Test 1 =====================

@pytest.fixture(scope="module")
def zk_run():
    d = _load("zk_test1_blowdown.yaml")
    c = d["conditions"]
    coef = d["pe_poly"]

    def pe(t):
        # wielomian dopasowany do ~5 s; poza zakresem klamrujemy do fizycznego
        # minimum (~0.1 MPa), zeby nie prosic CoolProp o ujemne cisnienia
        val = (coef[0] * t**6 + coef[1] * t**5 + coef[2] * t**4 + coef[3] * t**3
               + coef[4] * t**2 + coef[5] * t + coef[6])
        return max(val, 1.0e5)

    st = initial_blowdown_state(Q_(c["volume_m3"], "m^3"), Q_(c["fill_mass_kg"], "kg"),
                                Q_(c["t_initial_k"], "K"))
    p0 = st.p_pa
    area = Q_(float(c["injector_area_m2"]), "m^2")
    dt, t = 0.02, 0.0
    p_mod, m_mod = {}, {}
    while t < 6.5 and st.m_liquid_kg > 0.05:
        md = mdot_nhne(area, Q_(st.t_k, "K"), Q_(st.p_pa, "Pa"), Q_(pe(t), "Pa"),
                       c["cd"]).magnitude
        st = step(st, md * dt)
        t += dt
        key = round(t, 2)
        if key in d["p_exp_mpa"]:
            p_mod[key] = st.p_pa / 1e6
        if key in d["m_exp_kg"]:
            m_mod[key] = st.m_kg
    return d, p0, p_mod, m_mod, t


def test_zk_p0(zk_run):
    d, p0, *_ = zk_run
    assert p0 / 1e6 == pytest.approx(4.502, rel=d["bands"]["p0_rel_tol"])


def test_zk_bias_rownowagowy_p(zk_run):
    """EQ zawyza p(t) w stalym kierunku (Zimmerman 10-15%); pilnujemy pasma."""
    d, _, p_mod, _, _ = zk_run
    for t, p_exp in d["p_exp_mpa"].items():
        ratio = p_mod[t] / p_exp
        assert d["bands"]["p_ratio_min"] <= ratio <= d["bands"]["p_ratio_max"], \
            f"t={t}: model/exp={ratio:.3f}"


def test_zk_masa_wczesna(zk_run):
    d, _, _, m_mod, _ = zk_run
    for t, m_exp in d["m_exp_kg"].items():
        assert m_mod[t] == pytest.approx(m_exp, rel=d["bands"]["m_early_rel_tol"])


def test_zk_lro(zk_run):
    d, *_, t_lro = zk_run
    assert d["conditions"]["t_lro_exp_s"] <= t_lro <= d["bands"]["lro_max_s"]


# ===================== 4. Regresja: pasmo literaturowe =====================

def test_regresja_pasmo_i_flooding():
    d = _load("regression_correlations.yaml")
    assert STANFORD_N2O.a == pytest.approx(d["stanford_n2o"]["a"])
    assert GROSSE_N2O.n == pytest.approx(d["grosse_n2o"]["n"])
    # spojnosc korelacji: przy G=200 roznia sie < x1.5 (werdykt weryfikatora)
    r_s = STANFORD_N2O.rdot(200.0)
    r_g = GROSSE_N2O.rdot(200.0)
    assert max(r_s, r_g) / min(r_s, r_g) < 1.5
    # flooding: nasz Gox0 znaczaco ponizej granicy Peregrine
    assert FLOODING_LIMIT_KG_M2S == 650.0
    assert d["flooding"]["zorza_gox0"] < 0.8 * FLOODING_LIMIT_KG_M2S
