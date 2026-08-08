# ZORZA System — Mapa Nawigacyjna
**Wersja:** v2.25 (Aktualizacja: 2026-05-11)  
**Audytor:** Antigravity AI  
**Status Projektu:** Aktywne profile: ORZEŁ 7 (v2.25), AURORA 20K (v1.0), ZEUS OLYMPUS (v1.0)
**Log Technologii:** `TECHNOLOGY_LOG.md` (Uzasadnienie decyzji projektowych)

---

> **ZASADY PRACY (MBSE Rules)**
> 1. **Nigdy nie twórz nowego pliku bez uzgodnienia** — parametryzuj istniejące skrypty.
> 2. **Source of Truth:** Katalog `config/engine_profiles/*.json` (osobny plik dla każdego projektu).
> 3. **Przed każdą zmianą sprawdź tę mapę** — czy funkcja już nie istnieje.
> 4. **Zasada "Single Point of Truth":** Dane z profilu JSON muszą być nadrzędne nad hardcoded wartościami.
> 5. **Aktualizuj tę mapę przy każdej zmianie struktury projektu.**

---

## SZYBKA NAWIGACJA: "Chcę X → Idę do Y"

| Cel | Plik | Funkcja/Klasa | Status |
|:----|:-----|:--------------|:-------|
| GŁÓWNY SILNIK SYMULACYJNY | `core/engine_model.py` | `EngineModel` | **UNIFIED (PRIMARY)** |
| Główny raport wydajności | `reports/orzel7_final_sim.py` | `run_final_sim()` | **PRIMARY REPORT** |
| Symulacja lotu | `core/flight_sim.py` | `FlightSimulator` | **PRIMARY** |
| Trade-studies (L, OF, mdot) | `reports/orzel7_*.py` | (korzystają z `EngineModel`) | **ACTIVE** |
| Optymalizacja 2D | `reports/orzel7_optimize.py` | sweep via `EngineModel` | **ACTIVE** |
| Zmienić parametry silnika | `config/engine_profiles/*.json` | — | **SOURCE OF TRUTH** |
| Sprawdzić ciśnienie w butli N2O | `core/blowdown.py` | `n2o_vapor_pressure_pa(T_K)` | argument temperatury |
| Eksport do CAD | `core/cad_export.py` | `export_dxf()` | `engine_model.py` |
| Analiza stateczności (CG/CP) | `core/stability.py` | `BarrowmanModel` | `engine_model.py` |
| Projektowanie własnej rakiety | `scratch/custom_rocket_design.py` | interaktywny | `orzel7.json` lub ręcznie |
| Konfiguracja Aurora 20K | `config/engine_profiles/aurora20k.json` | — | — |
| Konfiguracja Zeus Olympus 30K | `config/engine_profiles/zeus_olympus.json` | — | — |
| Sterowanie zaworem (embedded) | `mathsim/embedded/active_valve_control.py` | `ValveController` | — |
| Sekwencer startowy (avionics) | `mathsim/embedded/avionics_logic.py` | `LaunchSequencer` | — |

---

## SOURCE OF TRUTH (Konfiguracje Projektów)
Każdy projekt posiada swój unikalny plik JSON, który definiuje całą fizykę i geometrię. **Nigdy nie zmieniaj parametrów bezpośrednio w kodzie skryptów.**

| Projekt | Plik Source of Truth | Status |
|:--------|:---------------------|:-------|
| **ORZEŁ 7** | `config/engine_profiles/orzel7.json` | v2.25 Precision (Active) |
| **AURORA 20K** | `config/engine_profiles/aurora20k.json` | v1.0 Baseline |
| **ZEUS OLYMPUS** | `config/engine_profiles/zeus_olympus.json` | v1.0 Baseline |

---

## ARCHITEKTURA I POWIĄZANIA (System Flow)
Poniższy schemat pokazuje, jak `EngineModel` zarządza przepływem danych w symulacji:

```mermaid
graph TD
    JSON[config/engine_profiles/*.json] -->|Wczytanie parametrów| EM[core/engine_model.py]
    EM -->|Inicjalizacja| BM[core/blowdown.py]
    EM -->|Lookup parametrów gazów| DB[core/propellant_db.py]
    EM -->|Wzory fizyczne| PH[core/physics.py]
    EM -->|Geometria ziarna| GG[core/grain_geometry.py]
    BM -->|mdot_ox w czasie t| EM
    GG -->|mdot_fuel w czasie t| EM
    EM -->|Wynikowy raport| SR[reports/orzel7_final_sim.py]
    SR -->|Zapis wyników| MD[Orzel7/Orzel7_Master_Dossier.md]
```

---

## STRUKTURA PROJEKTU

```
RocketSimulations/
│
├── config/                          ← SOURCE OF TRUTH
│   ├── engine_profiles/
│   │   ├── orzel7.json              ← ORZEŁ 7 v2.25 (Dth=16mm, Al 6082-T6)
│   │   ├── aurora20k.json           ← Aurora 20K
│   │   └── zeus_olympus.json        ← Zeus Olympus 30K
│   └── confirmed_params.yaml        ← Persystencja ParameterStore
│
├── core/                            ← NOWY SILNIK SYMULACYJNY (v2.x)
│   ├── engine_model.py              ← Główna klasa EngineModel [PRIMARY]
│   ├── blowdown.py                  ← Model blow-down N2O z termodynamiką
│   ├── flight_sim.py                ← Symulator lotu 1DOF (ISA + RK4)
│   ├── grain_geometry.py            ← Geometria i regresja pręta
│   ├── propellant_db.py             ← Baza danych propelentów (N2O/SP-1a)
│   ├── stability.py                 ← Model stateczności Barrowman
│   ├── cad_export.py                ← Eksport geometrii do DXF/STEP
│   ├── physics.py                   ← Wzory fizyczne (Cf, Me, isp)
│   ├── ballistics.py                ← Balistyka zewnętrzna
│   └── projects.py                  ← Manager projektów
│
├── reports/                         ← RAPORTY I ANALIZY (korzystają z Unified Core)
│   ├── orzel7_final_sim.py          ← Oficjalna symulacja misji [PRIMARY REPORT]
│   ├── orzel7_length_trade_study.py ← Trade study: wpływ długości na Pc, Isp, Itot
│   ├── orzel7_of6_tradeStudy.py     ← Trade study: jak osiągnąć O/F=6.0
│   └── orzel7_optimize.py           ← Optymalizacja parametrów
│
├── mathsim/                         ← FRAMEWORK OOP (bardziej zaawansowany)
│   ├── core/
│   │   ├── hybrid_engine.py         ← Klasa HybridEngine (baza dla core/engine_model.py)
│   │   ├── nozzle.py                ← Model dyszy (isentropic, Bell, Rao 80%)
│   │   ├── grain.py                 ← Model regresji ziarna
│   │   ├── thermochemistry.py       ← NASA CEA / tabele O/F
│   │   ├── chamber.py               ← Model ciśnienia komory
│   │   ├── aerodynamics.py          ← Atmosfera ISA + opór
│   │   └── flight_dynamics.py       ← Lot 1DOF z masą zmienną
│   ├── engines/
│   │   ├── thrust_curve.py          ← Generator krzywej ciągu
│   │   ├── nozzle_optimizer.py      ← Optymalizator dyszy
│   │   ├── active_control.py        ← Aktywna kontrola ciągu
│   │   └── aurora_flight.py         ← Silnik lotu Aurora
│   ├── utils/
│   │   ├── params.py                ← ParameterStore (PENDING→CONFIRMED lifecycle)
│   │   ├── constants.py             ← Stałe fizyczne SI
│   │   └── logger.py                ← Structured logger
│   ├── embedded/
│   │   ├── active_valve_control.py  ← Sterowanie zaworem (RPi GPIO)
│   │   └── avionics_logic.py        ← Sekwencer + failsafe
│   ├── iot/
│   │   ├── data_store.py            ← SQLite/JSON dla telemetrii
│   │   ├── mqtt_client.py           ← Klient MQTT
│   │   └── serial_reader.py         ← Odczyt z Arduino/DAQ
│   ├── ai/
│   │   ├── optimizer.py             ← Bayesian/GA optymalizator
│   │   └── symbolic.py              ← Obliczenia symboliczne (SymPy)
│   └── viz/
│       ├── dashboard.py             ← Plotly Dash dashboard
│       └── plots.py                 ← Funkcje wizualizacyjne
│
├── scratch/                         ← OBSZAR ROBOCZY (tylko zatwierdzone pliki)
│   ├── aurora_calc.py               ← Obliczenia Aurora 20K
│   ├── olympus_calc.py              ← Obliczenia Zeus Olympus 30K
│   ├── orzel7_calc.py               ← Uproszczony kalkulator Orzeł 7
│   ├── custom_rocket_design.py      ← Interaktywny designer rakiety
│   ├── engine_optimizer.py          ← Optymalizator parametrów
│   ├── set_params.py                ← Setter parametrów → JSON
│   ├── gen_haack.py                 ← Generator geometrii Von Kármán Haack
│   ├── plot_mdot.py                 ← Wizualizacja krzywej mdot
│   ├── thermo_compare.py            ← Porównanie modeli termochemii
│   ├── compare_n.py                 ← Analiza wpływu wykładnika n (Marxman)
│   ├── material_identifier.py       ← Identyfikator materiału wg parametrów
│   ├── run_active_sim.py            ← Symulacja z aktywną kontrolą zaworu
│   └── run_aurora_flight.py         ← Symulacja lotu Aurora
│
├── Orzel7/                          ← DOKUMENTACJA ORZEŁ 7
│   ├── Orzel7_Master_Dossier.md     ← Główny dossier projektu [AKTUALIZOWAĆ]
│   ├── Orzel7_Build_Manual.md       ← Instrukcja budowy
│   ├── Orzel7_Filling_Procedure.md  ← Procedura tankowania N2O
│   └── Orzel7_Report.md             ← Raport misji
│
├── legacy_map.md                    ← Pełna historia architektury (audit 2026-04-21)
└── SYSTEM_MAP.md                    ← Ten plik (aktualny spis treści)
```

---

## ZNANE PROBLEMY (Known Issues)

| # | Problem | Lokalizacja | Wpływ | Priorytet |
|:--|:--------|:------------|:------|:----------|
| 1 | `MDOT_OX = 0.15` hardcoded | `reports/orzel7_thermodynamics.py` L66 | Trade-studies używają złego przepływu | 🔴 WYSOKI |
| 2 | `reports/orzel7_preset.json` duplikuje `config/engine_profiles/orzel7.json` | `reports/` | Ryzyko konfliktu wersji | 🟡 ŚREDNI |
| 3 | `propellant_db.py` clampuje min ciśnienie do 1 atm | `core/propellant_db.py` L120 | Efekt uboczny bugfixa — OK | 🟢 NISKI |
| 4 | `flight_sim.py` ma timeout pętli 500s | `core/flight_sim.py` L128 | Zabezpieczenie — OK | 🟢 NISKI |

---

## PARAMETRY BIEŻĄCEJ WERSJI (v2.25)

Zaciągane z `config/engine_profiles/orzel7.json`:

| Parametr | Wartość | Jednostka |
|:---------|:--------|:----------|
| Dysza — gardziel | 16.0 | mm |
| Dysza — wylot | 32.0 | mm |
| Ciśnienie docelowe | 50.0 | bar (BEZPIECZNE) |
| Temperatura wyrzutni | 30.0 | °C (koc grzewczy) |
| Ciśnienie butli na wyrzutni | ~63 | bar |
| Długość ziarna paliwa | 250.0 | mm |
| Długość korpusu CAŁKOWITA | 412 | mm (31+50+250+50+31) |
| Średnica zewnętrzna ziarna | 53.0 | mm |
| Średnica kanału (port) | 11.0 | mm |
| Materiał komory | Al 6082-T6 | — |
| Liner fenolowy | 2.0 | mm |
| Maks. Pc (dynamiczny pik) | 85.4 | bar (SF=1.70) |
| Wydatek szczytowy N2O | 1.06 | kg/s |
| Czas spalania | 3.5 | s |
| Przewidywany pułap | 5340 | m |
| Prędkość maksymalna | Mach 1.27 | — |
