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
    {"id": "0", "name": "Szkielet repo + parametry + CI", "status": "done",
     "dod": "CI zielone; loader odrzuca wielkosc bez jednostki; params kompletne. ZROBIONE: PR #1."},
    {"id": "1", "name": "Hydraulika N2O + wtryskiwacz", "status": "done",
     "dod": "Liczby sesji odtworzone (50,53→49,75→Pc 35; 7×1,40 w pasmie SPI–Dyer). ZROBIONE: PR #1, 32 testy."},
    {"id": "2", "name": "Balistyka wewnetrzna + budzet propelantow", "status": "done",
     "dod": "ZROBIONE (PR #6-#9): c* 0,17% vs CEA; blowdown pasmo EQ vs ZK Test 1; NHNE vs Waxman; raport wrazliwosci portu (D-009: port zostaje 27 mm); trojwybor D-004 policzony — DECYZJA WLASCICIELA otwarta."},
    {"id": "3", "name": "Termika/struktura + BOM + pierwsze CAD", "status": "next",
     "dod": "Test goles scianki <0,7 s i SF 4,0; spojnosc CAD↔BOM↔SIM; smoke-eksport STEP w CI."},
    {"id": "4", "name": "Trajektoria 6DoF + aeroelastyka (L/D 42,5)", "status": "todo",
     "dod": "Reprodukcja lotu walidacyjnego RocketPy; SM 1,8–2,1 przy zejsciu z szyny; flutter >1,5× v_max; odpowiedz na ostrzezenie SpaceForest o precesji."},
    {"id": "5", "name": "Przycisk release (STEP/DXF/XLSX/PDF)", "status": "todo",
     "dod": "make release STAGE=injector daje pakiet otwieralny w SolidWorks/CATIA; determinizm w CI; fail przy rozjezdzie hasha STEP↔rysunek."},
    {"id": "6", "name": "Kampania prob statycznych + kalibracja a,n", "status": "todo",
     "dod": "Zimny przeplyw → Cd do params z odwolaniem do logu ENG-A; porownanie model–pomiar; pomiar gardzieli przed/po."},
    {"id": "7", "name": "Szwy: PROMPTER, landing, RocketExplorer 3D", "status": "todo",
     "dod": "events.jsonl walidowany schematem; rocket-model.json + klikalny eksplorator 3D; system dalej uruchamialny bez PROMPTER-a."},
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


def _policz_testy(repo: Path) -> int:
    """Liczy funkcje testowe w repozytorium.

    Wczesniej ta liczba byla WPISANA NA SZTYWNO (43) i po kazdej fali prac
    klamala na pulpicie. Liczymy definicje `def test_` — testy parametryzowane
    rozwijaja sie na wiecej przypadkow, wiec ta liczba jest DOLNYM oszacowaniem,
    co jest bezpieczniejsze niz zawyzanie.
    """
    total = 0
    for katalog in ("sim/tests", "verify/tests", "cad/tests"):
        sciezka = repo / katalog
        if not sciezka.exists():
            continue
        for plik in sorted(sciezka.rglob("test_*.py")):
            total += len(re.findall(
                r"^def test_", plik.read_text(encoding="utf-8"), re.MULTILINE))
    return total


def _zmergowane_pr(repo: Path) -> list[int]:
    """Numery zmergowanych PR-ow — z historii gita, a gdy jej nie ma, z poprzednio
    wygenerowanego pliku.

    Historii gita brakuje w dwoch realnych sytuacjach: w spakowanej aplikacji
    (zasoby nie niosa `.git`) i w CI przy plytkim klonie. Bez zapasowego zrodla
    lista cicho robi sie pusta, a szuflada „Wydania" w aplikacji — pusta bez
    slowa wyjasnienia. Git zawsze wygrywa, gdy jest dostepny.
    """
    import subprocess

    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "log", "--merges", "--pretty=%s"],
            capture_output=True, text=True, timeout=10, check=False).stdout
    except Exception:
        out = ""
    numery = {int(m) for m in re.findall(r"Merge pull request #(\d+)", out)}
    if numery:
        return sorted(numery)

    poprzedni = repo / "public" / "data" / "sim" / "dashboard.json"
    try:
        zapisane = json.loads(poprzedni.read_text(encoding="utf-8"))["meta"]["merged_prs"]
        return sorted({int(n) for n in zapisane})
    except Exception:
        return []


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

    bom = []
    for bom_file in sorted((repo / "bom").glob("[0-9]*.yaml")):
        bom_raw = yaml.safe_load(bom_file.read_text(encoding="utf-8"))
        bom += [{"id": str(i["id"]), "name": i["name"], "status": i["status"],
                 "spec": i.get("spec", "")} for i in bom_raw.get("items", [])]
    orders = yaml.safe_load((repo / "procurement" / "orders.yaml").read_text(encoding="utf-8"))
    risks = yaml.safe_load((repo / "docs" / "risks.yaml").read_text(encoding="utf-8"))
    assumptions = yaml.safe_load((repo / "verify" / "assumptions.yaml").read_text(encoding="utf-8"))

    # Faza 2: scenariusze co-jesli (silnik liczy, frontend TYLKO przelacza —
    # zadnej fizyki w przegladarce; git/generator = zrodlo prawdy)
    transient = None
    budget = None
    scenarios = []
    try:
        import yaml as _yaml

        from ..ballistics.engine_transient import run_transient
        from ..ballistics.regression import GROSSE_N2O, STANFORD_N2O
        from ..mass.propellant_budget import compute as compute_budget
        from ..params import Params as _P

        status_txt = ("ROWNOWAGOWA, walidowana literatura: CEA 0,17%, "
                      "wtrysk +1-5%, blowdown bias +7-16% (klasa EQ); "
                      "kalibracja ostateczna = proba statyczna")

        def _params_with_fill(fill_kg: float):
            data = dict(params.raw)
            data = _yaml.safe_load(_yaml.safe_dump(data))  # gleboka kopia
            data["oxidizer_tank"]["fill_mass_initial"] = f"{fill_kg} kg"
            return _P.from_dict(data)

        b = compute_budget(params)
        fill_nom = round(params.tank.fill_mass_initial.to("kg").magnitude, 2)
        fill_rec = round(b.a_max_fill.to("kg").magnitude, 2)

        def _summarize(tr, law, fill_kg, sid, label):
            step_n = max(1, len(tr.t) // 40)
            return {
                "id": sid, "label": label,
                "fill_kg": fill_kg, "law": law.name,
                "burn_time_s": round(tr.burn_time_s, 2),
                "impulse_ns": round(tr.impulse_ns, 0),
                "thrust0_n": round(tr.thrust_n[2], 0) if len(tr.thrust_n) > 2 else None,
                "pc0_bar": round(tr.pc_bar[2], 1) if len(tr.pc_bar) > 2 else None,
                "stop_reason": tr.stop_reason,
                "ox_liquid_left_kg": round(tr.ox_liquid_left_kg, 2),
                "oxidizer_outlives_fuel": tr.oxidizer_outlives_fuel,
                "curve": [[round(tr.t[i], 2), round(tr.thrust_n[i], 0)]
                          for i in range(0, len(tr.t), step_n)],
                "curve_ptank": [[round(tr.t[i], 2), round(tr.p_tank_bar[i], 1)]
                                for i in range(0, len(tr.t), step_n)],
            }

        for law, law_id in ((STANFORD_N2O, "stanford"), (GROSSE_N2O, "grosse")):
            for fill, fill_id, fl in ((fill_nom, "nom", f"{fill_nom} kg (nominal)"),
                                      (fill_rec, "rec", f"{fill_rec} kg (trojwybor a)")):
                p_i = params if fill == fill_nom else _params_with_fill(fill)
                tr_i = run_transient(p_i, law, dt=0.05)
                scenarios.append(_summarize(
                    tr_i, law, fill, f"{law_id}-{fill_id}",
                    f"{fl} · {'Stanford' if law_id == 'stanford' else 'Grosse'}"))

        default = next(s for s in scenarios if s["id"] == "stanford-nom")
        transient = {"status": status_txt, **{k: v for k, v in default.items()
                                              if k not in ("id", "label")}}
        budget = {
            "nominal_ok": b.nominal_ok,
            "t_supply_s": round(b.t_supply_nominal.magnitude, 1),
            "a_max_fill_kg": round(b.a_max_fill.magnitude, 2),
            "b_required_web_mm": round(b.b_required_web.magnitude, 1),
            "b_implied_chamber_id_mm": round(b.b_implied_chamber_id.magnitude, 1),
            "c_valve_close_s": round(b.c_valve_close_time.magnitude, 1),
        }
    except Exception as exc:  # dashboard nie moze pasc od silnika
        transient = {"status": f"blad generacji: {exc}"}

    line_super = results["line_supercharged"]
    return {
        "engine_transient": transient,
        "scenarios": scenarios,
        "default_scenario": "stanford-nom",
        "propellant_budget": budget,
        "line_modes": {
            "vapak": {
                "p_start_bar": round(results["line_vapak"].p_start.magnitude, 2),
                "elements": [
                    {"name": e.name, "dp_bar": round(e.dp.magnitude, 3),
                     "v_ms": None if e.velocity is None else round(e.velocity.magnitude, 1),
                     "p_out_bar": round(e.p_out.magnitude, 2),
                     "margin_bar": round(e.margin_to_flash.magnitude, 2)}
                    for e in results["line_vapak"].elements],
                "note": "ciecz nasycona: kazdy spadek = odparowanie (D-OPEN-DOL)",
            },
            "supercharged": {
                "p_start_bar": round(line_super.p_start.magnitude, 2),
                "elements": [
                    {"name": e.name, "dp_bar": round(e.dp.magnitude, 3),
                     "v_ms": None if e.velocity is None else round(e.velocity.magnitude, 1),
                     "p_out_bar": round(e.p_out.magnitude, 2),
                     "margin_bar": round(e.margin_to_flash.magnitude, 2)}
                    for e in line_super.elements],
                "note": "doladowanie He/N2 do 65 bar: marginesy DODATNIE — ciecz do kryzy",
            },
        },
        "meta": {
            "vehicle": params.raw["meta"]["vehicle"],
            "revision": params.raw["meta"]["revision"],
            "tests_passed": _policz_testy(repo),
            "merged_prs": _zmergowane_pr(repo),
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
            "burst_bar": 170,
            "relief_set_bar": 78,
            "ports": str(params.raw["oxidizer_tank"].get("ports", "SAE-6")),
            "tank_variant": "decyzja R1 otwarta (rekomendacja: Al zbiornik-korpus)",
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
