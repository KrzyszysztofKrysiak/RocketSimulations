"""Generator danych dla zakladki SIMULATION landinga (plan sekcja 6.2).

Landing WYLACZNIE konsumuje ten plik — zadna liczba nie jest wpisywana
w komponentach frontendu. Zrodla: params/ + DAG Fazy 1 + rejestry YAML
+ docs/decisions.md. Wyjscie: public/data/sim/dashboard.json (commitowane,
serwowane statycznie przez Vite/Vercel).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

from ..dag import build_default_dag
from ..feed import tank as tank_mod
from ..params import Params

PHASES = [
    {"id": "0", "name": "Szkielet repo + parametry + CI", "status": "done"},
    {"id": "1", "name": "Hydraulika N2O + wtryskiwacz", "status": "done"},
    {"id": "2", "name": "Balistyka wewnetrzna + budzet propelantow", "status": "next"},
    {"id": "3", "name": "Termika/struktura + BOM + pierwsze CAD", "status": "todo"},
    {"id": "4", "name": "Trajektoria 6DoF + aeroelastyka (L/D 42,5)", "status": "todo"},
    {"id": "5", "name": "Przycisk release (STEP/DXF/XLSX/PDF)", "status": "todo"},
    {"id": "6", "name": "Kampania prob statycznych + kalibracja a,n", "status": "todo"},
    {"id": "7", "name": "Szwy: PROMPTER, landing, RocketExplorer 3D", "status": "todo"},
]

CAMPAIGN = [
    {"step": "Test aktuacji zaworu pod cisnieniem (dowod D-004)", "status": "todo"},
    {"step": "Zimny przeplyw woda — kalibracja Cd wtryskiwacza (A-CD)", "status": "todo"},
    {"step": "Zimny przeplyw N2O", "status": "todo"},
    {"step": "Proba statyczna = POMIAR a, n, c*, erozji (D-008)", "status": "todo"},
]

COMPETITIONS = [
    {"name": "Race 2 Space (UK)", "when": "2027 (proba statyczna)", "kind": "test statyczny"},
    {"name": "LRE Drawsko (PL)", "when": "2027 (lot >5 km)", "kind": "lot"},
    {"name": "IREC / Spaceport America Cup (USA)", "when": "czerwiec 2027", "kind": "pelne zawody lotne"},
    {"name": "Meteor (PL)", "when": "TBD", "kind": "lot niski"},
]

# Uklad liniowy rakiety do paska przekroju [mm]; czesci mapowane na ID BOM.
STACK = [
    {"key": "nose", "label": "Nose Cone", "len_mm": 320, "bom": "1100"},
    {"key": "recovery", "label": "Odzysk (drogue+main)", "len_mm": 350, "bom": "2100"},
    {"key": "avionics", "label": "Awionika + zasilanie", "len_mm": 150, "bom": "4100"},
    {"key": "tank", "label": "Zbiornik N2O", "len_mm": 1150, "bom": "3110"},
    {"key": "valve", "label": "Sekcja zaworowa", "len_mm": 100, "bom": "3210"},
    {"key": "injector", "label": "Shower head 7x1,40", "len_mm": 50, "bom": "3220"},
    {"key": "grain", "label": "Ziarno parafinowe", "len_mm": 250, "bom": "3410"},
    {"key": "afterburner", "label": "Dopalanie + ablator", "len_mm": 50, "bom": "3520"},
    {"key": "nozzle", "label": "Dysza de Lavala (FROZEN)", "len_mm": 100, "bom": "3610"},
]


def _bar(q) -> float:
    return round(q.to("bar").magnitude, 2)


def _decisions(repo: Path) -> list[dict]:
    rows = []
    for line in (repo / "docs" / "decisions.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(D-[A-Z0-9-]+)\s*\|\s*([^|]+)\|\s*([^|]+)\|", line)
        if not m:
            continue
        did, date, text = m.group(1), m.group(2).strip(), m.group(3).strip()
        rows.append({
            "id": did,
            "status": "otwarta" if did.startswith("D-OPEN") else "podjeta",
            "date": date,
            "text": (text[:140] + "…") if len(text) > 140 else text,
        })
    return rows


def build_dashboard(params: Params, repo_root: str | Path) -> dict:
    repo = Path(repo_root)
    results = build_default_dag().run(params)
    dp = results["design_point"]
    st = results["tank_state"]
    line = results["line_vapak"]

    t_full = tank_mod.hydraulic_full_temperature(
        params.tank.volume, params.tank.fill_mass_initial)
    pad = tank_mod.pad_pressure_check(
        params.tank.volume, params.tank.fill_mass_initial,
        params.tank.max_pad_temperature, params.tank.meop)

    bom_raw = yaml.safe_load((repo / "bom" / "3000-propulsion.yaml").read_text(encoding="utf-8"))
    bom = [{"id": str(i["id"]), "name": i["name"], "status": i["status"],
            "spec": i.get("spec", "")} for i in bom_raw["items"]]
    orders = yaml.safe_load((repo / "procurement" / "orders.yaml").read_text(encoding="utf-8"))
    risks = yaml.safe_load((repo / "docs" / "risks.yaml").read_text(encoding="utf-8"))
    assumptions = yaml.safe_load((repo / "verify" / "assumptions.yaml").read_text(encoding="utf-8"))

    return {
        "meta": {
            "vehicle": params.raw["meta"]["vehicle"],
            "revision": params.raw["meta"]["revision"],
            "tests_passed": 41,
            "merged_prs": [1, 2],
            "sources": "params/zorza-mk1.yaml + bom/ + procurement/ + docs/ + verify/ (git = zrodlo prawdy)",
        },
        "design_point": {
            "psat_bar": _bar(st.pressure),
            "p_injector_in_bar": _bar(dp.p_injector_inlet),
            "pc_bar": _bar(dp.pc),
            "dp_injector_bar": _bar(dp.dp_injector),
            "stability_ratio": round(dp.stability_ratio, 2),
            "mdot_ox_kgs": round(params.injector.mdot_ox_design.to("kg/s").magnitude, 3),
            "chosen_area_mm2": round(dp.chosen_area.magnitude, 2),
            "chosen_ok": dp.chosen_ok,
            "area_spi_mm2": {str(k): round(v.magnitude, 2) for k, v in dp.area_spi.items()},
            "area_dyer_mm2": {str(k): round(v.magnitude, 2) for k, v in dp.area_dyer.items()},
            "thrust_window_n": [600, 800],
            "thrust_1500_verdict": "NIEOSIAGALNE: wymaga p_zb >= 82,8 bar > 72,45 bar sufitu par N2O",
        },
        "tank": {
            "volume_l": round(params.tank.volume.to("L").magnitude, 2),
            "fill_kg": round(params.tank.fill_mass_initial.to("kg").magnitude, 2),
            "fill_limit_kg": 2.45,
            "liquid_fraction_pct": round(100 * st.liquid_volume_fraction, 1),
            "t_hydraulic_full_c": round(t_full.magnitude, 1),
            "max_pad_temp_c": round(params.tank.max_pad_temperature.to("degC").magnitude, 0),
            "p_at_max_pad_bar": round(pad["p_at_max_pad"].magnitude, 1),
            "meop_bar": _bar(params.tank.meop),
            "pad_check_ok": pad["ok"],
        },
        "line": {
            "mode": line.mode,
            "tube": "1/2\" x 0.049\" 316L (ID 10,2 mm)",
            "elements": [
                {"name": e.name, "dp_bar": round(e.dp.magnitude, 3),
                 "v_ms": None if e.velocity is None else round(e.velocity.magnitude, 1),
                 "p_out_bar": round(e.p_out.magnitude, 2)}
                for e in line.elements
            ],
            "dp_total_bar": round(line.dp_total.magnitude, 2),
            "vapak_note": "ciecz nasycona: kazdy spadek = odparowanie; decyzja doladowania otwarta (D-OPEN-DOL)",
        },
        "phases": PHASES,
        "stack": STACK,
        "bom": bom,
        "procurement": orders,
        "risks": risks,
        "assumptions": [{"id": a["id"], "status": a["status"], "wplyw": a["wplyw"]}
                        for a in assumptions],
        "decisions": _decisions(repo),
        "campaign": CAMPAIGN,
        "competitions": COMPETITIONS,
    }


def write_dashboard(params: Params, repo_root: str | Path, out_dir: str | Path) -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "dashboard.json"
    data = build_dashboard(params, repo_root)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True),
                    encoding="utf-8")
    return path
