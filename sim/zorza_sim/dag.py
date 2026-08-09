"""Minimalny graf modulow (Faza 0).

Kazdy modul to czysta funkcja: (params, wyniki_upstream) -> wynik. Wykonanie
topologiczne z pamiecia wynikow w obrebie jednego przebiegu. Trwaly cache po
hashu parametrow oraz wezel ODE engine_transient wchodza w Fazie 2 — swiadomie
nie budujemy ich na zapas.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from .params import Params


@dataclass(frozen=True)
class Node:
    name: str
    fn: Callable[[Params, dict[str, Any]], Any]
    deps: tuple[str, ...] = ()


class Dag:
    def __init__(self) -> None:
        self._nodes: dict[str, Node] = {}

    def add(self, name: str, fn: Callable[[Params, dict[str, Any]], Any],
            deps: tuple[str, ...] = ()) -> None:
        if name in self._nodes:
            raise ValueError(f"wezel juz istnieje: {name}")
        self._nodes[name] = Node(name, fn, deps)

    def run(self, params: Params, targets: list[str] | None = None) -> dict[str, Any]:
        order = self._topo(targets)
        results: dict[str, Any] = {}
        for name in order:
            node = self._nodes[name]
            results[name] = node.fn(params, results)
        return results

    def _topo(self, targets: list[str] | None) -> list[str]:
        wanted = set(targets or self._nodes)
        order: list[str] = []
        state: dict[str, int] = {}  # 0=nowy 1=w toku 2=gotowy

        def visit(name: str) -> None:
            if name not in self._nodes:
                raise KeyError(f"brak wezla: {name}")
            s = state.get(name, 0)
            if s == 2:
                return
            if s == 1:
                raise ValueError(f"cykl w grafie przy wezle: {name}")
            state[name] = 1
            for dep in self._nodes[name].deps:
                visit(dep)
            state[name] = 2
            order.append(name)

        for name in sorted(wanted):
            visit(name)
        return order


def build_default_dag() -> Dag:
    """Graf Fazy 1: wlasciwosci -> zbiornik/linia -> wtryskiwacz."""
    from .feed import injector as inj
    from .feed import line as ln
    from .feed import tank as tk

    dag = Dag()
    dag.add("tank_state", lambda p, r: tk.initial_state(
        p.tank.volume, p.tank.fill_mass_initial, p.tank.temperature_initial))
    dag.add("line_vapak", lambda p, r: ln.analyze_line(
        p, p.injector.mdot_ox_design, mode="vapak"))
    dag.add("line_supercharged", lambda p, r: ln.analyze_line(
        p, p.injector.mdot_ox_design, mode="supercharged"))
    dag.add("design_point", lambda p, r: inj.design_point(p, mode="vapak"),
            deps=("tank_state", "line_vapak"))
    return dag
