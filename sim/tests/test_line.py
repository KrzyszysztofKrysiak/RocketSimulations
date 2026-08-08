"""Linia utleniacza: odtworzenie rachunku recznego sesji 2026-08-08.

Wartosci referencyjne (ID 10.2 mm, 0.28 kg/s, N2O ciecz 20 degC):
v ~ 4.3 m/s, strata tarcia ~0.09 bar/m; vapak: margines do odparowania <= 0
z definicji (ciecz nasycona); doladowanie 65 bar: margines dodatni wszedzie.
"""
import pytest

from zorza_sim.feed.line import analyze_line, dp_per_meter
from zorza_sim.units import Q_


def test_predkosc_i_strata_na_metr(params):
    dpm = dp_per_meter(params, params.injector.mdot_ox_design)
    assert 0.06 <= dpm.to("bar/m").magnitude <= 0.13

    rep = analyze_line(params, params.injector.mdot_ox_design, mode="vapak")
    rura = next(e for e in rep.elements if e.name == "rura")
    assert 4.0 <= rura.velocity.magnitude <= 4.7


def test_budzet_cisnien_vapak(params):
    rep = analyze_line(params, params.injector.mdot_ox_design, mode="vapak")
    assert rep.p_start.magnitude == pytest.approx(50.53, rel=0.02)
    assert 0.4 <= rep.dp_total.magnitude <= 1.2
    # ciecz nasycona: kazdy spadek == odparowanie; margines niedodatni wszedzie
    assert all(e.margin_to_flash.magnitude <= 0.0 for e in rep.elements)


def test_budzet_cisnien_doladowanie(params):
    rep = analyze_line(params, params.injector.mdot_ox_design, mode="supercharged")
    assert rep.p_start.magnitude == pytest.approx(65.0, rel=0.001)
    # doladowanie: margines do p_sat dodatni w kazdym punkcie linii
    assert all(e.margin_to_flash.magnitude > 5.0 for e in rep.elements)


def test_port_sae6_jest_najszybszym_punktem(params):
    rep = analyze_line(params, params.injector.mdot_ox_design, mode="vapak")
    port = next(e for e in rep.elements if "port" in e.name)
    rura = next(e for e in rep.elements if e.name == "rura")
    assert port.velocity.magnitude > rura.velocity.magnitude
    assert 7.0 <= port.velocity.magnitude <= 9.5
