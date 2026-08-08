# Legacy Map — Projekt ZORZA
**Data audytu:** 2026-04-21  
**Audytor:** Antigravity AI  
**Kontekst:** Inwentaryzacja przed refaktoryzacją do monorepo `zorza-system/`

---

## Pliki CHRONIONE (read-only)

| Plik | Lokalizacja | Powód ochrony |
|------|-------------|---------------|
| `struktura_zadaniowa.md` | `C:\Users\Krzysztof\Documents\AI\Personal Assistant\knowledge_base\projects\zorza\` | Dokument inżynierski pracy dyplomowej — **NIGDY nie modyfikować** |

---

## Pliki obliczeniowe (CORE)

| # | Plik | Lokalizacja | Co oblicza | Stałe wbudowane (hardcoded) | Duplikuje | Status |
|---|------|-------------|-----------|---------------------------|-----------|--------|
| 1 | `main.py` | `/` | Entry point: symulacja statyczna + lot (RK4). Scala `config.py` + `thermodynamics/` + `mechanics/` | `area_ref=π*(0.057/2)²`, `mass_init=9.62 kg`, `pc_est=20e5` | Częściowo `orzel7_thermodynamics.py` | **ZASTĄPIONY** → `engine_model.py` |
| 2 | `config.py` | `/` | Konfiguracja Orzeł 7 (Steel L-200). Dict `MOTOR_CONFIG` | `throat=13mm`, `exit=32mm`, `eps=6.05`, `grain_L=200mm`, `OD=50.5mm`, `ID=10mm`, `a=0.155e-3`, `n=0.5`, `mdot_ox=0.441` | Częściowo `orzel7.json` + `orzel7_thermodynamics.py` | **ZASTĄPIONY** → profil JSON |
| 3 | `constants.py` | `/` | Stałe fizyczne: g, R, σ_B, ρ materiałów | Brak — poprawne stałe SI | `mathsim/utils/constants.py` | **DO SCALENIA** |
| 4 | `api.py` | `/` | Flask API bridge dla React frontend | Bazuje na `config.py` i `main.py` | — | **ZASTĄPIONY** → FastAPI `api/main.py` |

---

## Pliki termodynamiki (`thermodynamics/`)

| # | Plik | Co oblicza | Stałe wbudowane | Duplikuje | Status |
|---|------|-----------|-----------------|-----------|--------|
| 5 | `fuel_grain.py` | Regresja Marxmana: `rdot`, `mdot_fuel`, `A_port` | `RHO_PARAFFIN=900` (z constants.py) | `mathsim/core/grain.py` | **ZASTĄPIONY** |
| 6 | `energy.py` | Interpolacja termochemiczna (Tc, c*, γ) z tabel O/F + korekcja ciśnieniowa | Tabele `_REF_OF/TC/CS/GAM` @20bar, `p_ref=20bar`, `k=0.015` | `orzel7_thermodynamics.py` tabele + `mathsim/core/thermochemistry.py` | **ZASTĄPIONY** |
| 7 | `pressure.py` | Ciśnienie komory `Pc`, Mach wylotowy `Me`, współczynnik ciągu `Cf`, ciąg `F` | `lam=0.985` (domyślna), reszta z argumentów | `mathsim/core/nozzle.py` + `mathsim/core/chamber.py` | **ZASTĄPIONY** |

---

## Pliki mechaniki (`mechanics/`)

| # | Plik | Co oblicza | Stałe wbudowane | Duplikuje | Status |
|---|------|-----------|-----------------|-----------|--------|
| 8 | `forces.py` | Atmosfera ISA (do 25 km) + opór aerodynamiczny z korekcją Macha | `cd_profile=0.5`, stałe ISA, wave drag ramp `>0.8 Mach` | `mathsim/core/aerodynamics.py` | **ZASTĄPIONY** |
| 9 | `motion.py` | Symulacja lotu RK4 (1DOF): boost + coast do apogeum | `cd_profile=0.5`, `dt_coast=dt*10`, `mass` nie spada w locie | `mathsim/core/flight_dynamics.py` | **ZASTĄPIONY** |

---

## Pliki raportów (`reports/`)

| # | Plik | Co oblicza | Stałe wbudowane (kluczowe) | Duplikuje | Status |
|---|------|-----------|---------------------------|-----------|--------|
| 10 | `orzel7_thermodynamics.py` | **GŁÓWNY SILNIK SYMULACYJNY.** Pełna analiza: regresja, termochemia, dysza, ciąg, Isp, wykresy. 567 linii. | Ładuje z `orzel7.json` via `params`, ale: `MDOT_OX=0.15`, `D_INLET=25mm`, `L_CONV=12mm`, `L_DIV=41mm`, `T_OX=283K`, `TAU_IGN=0.30s`, `TAU_PRE=1.0s`, `ALPHA_PRE=0.35`, `TAU_POST=0.25`, `R_gas≈350`, tabele `_OF/_TC/_CS/_GAM` | Jest bazą dla #11, #12, #13, #14. Częściowo duplikuje `main.py` (#1) i `energy.py` (#6) | **DO SCALENIA** → `engine_model.py` (główna logika symulacji) |
| 11 | `orzel7_steel_optimize.py` | Optymalizacja 2D (mdot_ox × L) dla stalowej komory, sweep Itot | `WALL_T=2.5mm`, `LINER_T=2.0mm`, `P_LIMIT=60 bar` | Wrapper na #10 | **ZASTĄPIONY** → wywołanie `EngineModel(...)` w pętli |
| 12 | `orzel7_optimize.py` | Optymalizacja 2D rozszerzona: analiza strukturalna (3 materiały), ochrona termiczna (4 powłoki), 385 linii | `CHAMBER_ID=54.5mm`, `T_WALL=2.5mm`, 3 materiały + 4 powłoki (dane hardcoded), `PC_MAX` z analizy strukturalnej | Wrapper na #10, rozszerza #11 | **ZASTĄPIONY** → `engine_model.py` + oddzielna analiza materiałowa |
| 13 | `orzel7_of6_tradeStudy.py` | Trade study: jak osiągnąć O/F=6.0 (3 opcje: krótszy pręt / wyższy mdot / kompromis) | Analityczne wzory O/F dla n=0.5, `TARGET_OF=6.0`, `Pc_target=20bar/25bar` | Wrapper na #10, patchuje globalne zmienne `ot.GRAIN_L`, `ot.FUEL_MASS` | **ZASTĄPIONY** → parametryczne wywołania `EngineModel(...)` |
| 14 | `orzel7_length_trade_study.py` | Trade study: porównanie L=200/250/350mm z max mdot_ox pod Pc<60bar | `LINER_T=2.0mm`, `P_LIMIT=60 bar` | Wrapper na #10, patchuje zmienne globalne | **ZASTĄPIONY** → parametryczne wywołania `EngineModel(...)` |
| 15 | `orzel7_final_sim.py` | Prosta symulacja finalna (krótki wrapper) | Bazuje na #10 | Duplikat funkcjonalności | **ZASTĄPIONY** |
| 16 | `orzel7_preset.json` | Kopia/wariant konfiguracji JSON | Stałe geometrii Orzeł 7 | `config/engine_profiles/orzel7.json` | **ZASTĄPIONY** |

---

## Pakiet `mathsim/` — częściowo zrefaktoryzowany framework

### `mathsim/core/` — fizyka (dobrze ustrukturyzowana)

| # | Plik | Co oblicza | Stałe wbudowane | Status |
|---|------|-----------|-----------------|--------|
| 17 | `hybrid_engine.py` | **Klasa HybridEngine** — integruje grain+chamber+nozzle+thermo. 314 linii. Dataclassy `ThrustPoint`, `EnginePerformanceReport`. | Brak — parametry z argumentów. Ale `last_cstar=1350`, `last_gamma=1.24` jako initial guess. | **UNIKALNY — ZACHOWAĆ** jako baza `engine_model.py` |
| 18 | `nozzle.py` | Klasa `NozzleModel` — isentropic flow, area-Mach, Cf_vac/SL, Bell contour (Rao 80%), sensitivity. | Brak hardcoded — w pełni parametryczna. `throat=13mm` tylko w docstring. | **UNIKALNY — ZACHOWAĆ** |
| 19 | `grain.py` | Klasa `GrainRegressionModel` + `GrainGeometry` + `GrainState`. Marxman law, step-by-step. | Brak — `a`, `n`, `rho` z argumentów. `a≈9.39e-5` w docstring jako placeholder. | **UNIKALNY — ZACHOWAĆ** |
| 20 | `thermochemistry.py` | Klasa `ThermochemistryEngine` — NASA CEA (rocketcea) z fallback analitycznym. | Fallback: `gamma=1.24`, `mw=26`, `Tc=3100K`. CEA fuel registry. | **UNIKALNY — ZACHOWAĆ** |
| 21 | `chamber.py` | Klasa `ChamberPressureModel` — quasi-steady `Pc = mdot*c*/At` + transient ODE. | Brak. | **UNIKALNY — ZACHOWAĆ** |
| 22 | `aerodynamics.py` | `StandardAtmosphere` (ISA do 32km) + `DragModel` (Cd vs Mach z transonic spike). | `cd_sub=0.35`, `cd_super=0.5` — rozsądne domyślne. | **UNIKALNY — ZACHOWAĆ** |
| 23 | `flight_dynamics.py` | `VerticalFlightIntegrator` — 1DOF Euler z masą zmienną, drag, gravity(h). | Brak. | **UNIKALNY — ZACHOWAĆ** |

### `mathsim/engines/` — silniki symulacyjne (framework)

| # | Plik | Co robi | Status |
|---|------|---------|--------|
| 24 | `base.py` | Abstrakcyjna klasa `SimulationEngine` + `RunMetadata` + `SimulationResult`. Pattern: validate→run→compare. | **UNIKALNY — ZACHOWAĆ** |
| 25 | `thrust_curve.py` | Konkretna implementacja `ThrustCurveEngine` — używa `HybridEngine` do generowania F(t). | **UNIKALNY — ZACHOWAĆ** |
| 26 | `nozzle_optimizer.py` | `NozzleOptimizerEngine` — optymalizacja geometrii dyszy. | **UNIKALNY — ZACHOWAĆ** |
| 27 | `active_control.py` | `ActiveControlEngine` — symulacja aktywnej regulacji ciągu. | **UNIKALNY — ZACHOWAĆ** |
| 28 | `aurora_flight.py` | `AuroraFlightEngine` — symulacja lotu Aurora 20K. | **UNIKALNY — ZACHOWAĆ** |

### `mathsim/utils/` — narzędzia

| # | Plik | Co robi | Status |
|---|------|---------|--------|
| 29 | `params.py` | `ParameterStore` — system lifecycle PENDING→CONFIRMED. Ładuje z JSON profiles. Persystencja YAML. 285 linii. | **UNIKALNY — ZACHOWAĆ** (kluczowy mechanizm walidacji) |
| 30 | `constants.py` | Stałe: `G0=9.80665`, `P_ATM=101325`, `R_UNIVERSAL=8.314` | Duplikuje root `constants.py` (#3). | **DO SCALENIA** z root |
| 31 | `logger.py` | Strukturowany logger (structlog). | **UNIKALNY — ZACHOWAĆ** |

### `mathsim/` — inne podkatalogi

| # | Plik | Co robi | Status |
|---|------|---------|--------|
| 32 | `matlab/bridge.py` | Most MATLAB↔Python (engine.start_matlab). | **UNIKALNY — ZACHOWAĆ** |
| 33 | `matlab/data_exchange.py` | Wymiana danych z formatami .mat. | **UNIKALNY — ZACHOWAĆ** |
| 34 | `embedded/active_valve_control.py` | Logika sterowania zaworem (RPi GPIO). | **UNIKALNY — ZACHOWAĆ** |
| 35 | `embedded/avionics_logic.py` | Logika awioniki (sekwencer, failsafe). | **UNIKALNY — ZACHOWAĆ** |
| 36 | `iot/data_store.py` | Przechowywanie danych z czujników (SQLite/JSON). | **UNIKALNY — ZACHOWAĆ** |
| 37 | `iot/mqtt_client.py` | Klient MQTT do telemetrii. | **UNIKALNY — ZACHOWAĆ** |
| 38 | `iot/serial_reader.py` | Odczyt danych z portu szeregowego (Arduino/DAQ). | **UNIKALNY — ZACHOWAĆ** |
| 39 | `ai/optimizer.py` | Optymalizator AI (Bayesian/GA). | **UNIKALNY — ZACHOWAĆ** |
| 40 | `ai/symbolic.py` | Symboliczne obliczenia (SymPy). | **UNIKALNY — ZACHOWAĆ** |
| 41 | `viz/dashboard.py` | Dashboard wizualizacyjny (Plotly Dash). | **UNIKALNY — ZACHOWAĆ** |
| 42 | `viz/plots.py` | Funkcje rysujące wykresy. | **UNIKALNY — ZACHOWAĆ** |

---

## Pliki konfiguracyjne i dane

| Plik | Lokalizacja | Zawartość | Status |
|------|-------------|-----------|--------|
| `orzel7.json` | `config/engine_profiles/` | Profil Orzeł 7 v1.1: `Dth=13mm`, `Dexit=32mm`, `OD=54.5mm`, `ID=10mm`, `L=250mm` | **WYMAGA AKTUALIZACJI** do v2.x: `Dth=16mm`, `OD=53mm`, `ID=11mm` |
| `aurora20k.json` | `config/engine_profiles/` | Profil Aurora 20K: `Dth=24mm`, `OD=60mm`, `L=600mm` | **ZACHOWAĆ** |
| `zeus_olympus.json` | `config/engine_profiles/` | Profil Zeus Olympus 30K: `Dth=20mm`, `OD=80mm`, `L=850mm` | **ZACHOWAĆ** |
| `confirmed_params.yaml` | `config/` | Persystencja potwierdzonych parametrów z `ParameterStore` | **ZACHOWAĆ** |
| `pyproject.toml` | `/` | Definicja pakietu `mathsim` | **ZACHOWAĆ** |
| `.env.example` | `/` | Przykładowa konfiguracja środowiska | **ZACHOWAĆ** |

---

## Pliki dokumentacji

| Plik | Lokalizacja | Zawartość | Status |
|------|-------------|-----------|--------|
| `README.md` | `/` | Opis projektu RocketSimulations | **WYMAGA AKTUALIZACJI** |
| `Project_Comparison_Matrix.md` | `/` | Porównanie Orzeł 7 / Aurora / Zeus | **ZACHOWAĆ** |
| `Orzel7_Master_Dossier.md` | `Orzel7/` | Dossier projektu — **nieaktualny** (dane z v1.x: `Dth=13mm`, `Isp=236.9s`, `t_burn=4.5s`) | **WYMAGA AKTUALIZACJI** do v2.x |
| `Orzel7_Build_Manual.md` | `Orzel7/` | Instrukcja budowy | **ZACHOWAĆ** |
| `Orzel7_Filling_Procedure.md` | `Orzel7/` | Procedura tankowania N2O | **ZACHOWAĆ** |
| `Orzel7_Report.md` | `Orzel7/` | Raport misji | **ZACHOWAĆ** |
| `Aurora20K_Master_Dossier.md` | `Aurora20K/` | Dossier Aurora | **ZACHOWAĆ** |
| `ZeusOlympus_Master_Dossier.md` | `ZeusOlympus30K/` | Dossier Zeus | **ZACHOWAĆ** |
| `ZORZA_MASTER_PROMPT.md` | `/` | Master prompt refaktoryzacji (ten plik) | **ZACHOWAĆ** |

---

## Pliki testów

| Plik | Lokalizacja | Co testuje | Status |
|------|-------------|-----------|--------|
| `test_nozzle.py` | `tests/` | Testy dyszy (area-Mach, Cf, Brentq) | **ZACHOWAĆ** — rozszerzyć |
| `test_symbolic.py` | `tests/` | Testy symboliczne (SymPy) | **ZACHOWAĆ** |
| `test_thermo.py` | `tests/` | Testy termochemii | **ZACHOWAĆ** — rozszerzyć |
| `test_zorza.py` | `/` | Prosty test integracyjny | **DO SCALENIA** do `tests/` |

---

## Pliki graficzne (output symulacji)

| Plik | Opis | Status |
|------|------|--------|
| `reports/orzel7_mass_flow_rates.png` | Wykresy mdot | Wygenerowany output — **NIE RUSZAĆ** |
| `reports/orzel7_temperatures.png` | Wykresy temperatur | j.w. |
| `reports/orzel7_pressures.png` | Wykresy ciśnień | j.w. |
| `reports/orzel7_nozzle_analysis.png` | Analiza dyszy | j.w. |
| `reports/orzel7_regression_thrust.png` | Regresja + ciąg | j.w. |
| `reports/orzel7_steel_optimization_map.png` | Mapa optymalizacji | j.w. |
| `reports/orzel7_steel_comparison.png` | Porównanie wariantów | j.w. |
| `reports/orzel7_design_space.png` | Design space map | j.w. |
| `reports/orzel7_of6_tradeStudy.png` | Trade study O/F=6 | j.w. |
| `reports/orzel7_length_trade_study.png` | Trade study L | j.w. |

---

## Mapa migracji

### Pliki do zastąpienia → nowy moduł

| Stary plik | Nowy moduł | Parametry hardcoded → argumenty |
|-----------|-----------|-------------------------------|
| `config.py` (#2) | `config/engine_profiles/orzel7.json` (aktualizacja) | `throat=13mm→16mm`, `grain_L=200→250`, `OD=50.5→53`, `ID=10→11`, `mdot_ox=0.441→parametr` |
| `main.py` (#1) | `core/engine_model.py` → `EngineModel.simulate()` | `area_ref`, `mass_init=9.62`, `pc_est=20e5` → parametry konstruktora |
| `thermodynamics/fuel_grain.py` (#5) | `mathsim/core/grain.py` (#19) — **już istnieje** | — |
| `thermodynamics/energy.py` (#6) | `mathsim/core/thermochemistry.py` (#20) — **już istnieje** | Tabele termochemiczne do ujednolicenia |
| `thermodynamics/pressure.py` (#7) | `mathsim/core/nozzle.py` (#18) + `chamber.py` (#21) — **już istnieją** | — |
| `mechanics/forces.py` (#8) | `mathsim/core/aerodynamics.py` (#22) — **już istnieje** | — |
| `mechanics/motion.py` (#9) | `mathsim/core/flight_dynamics.py` (#23) — **już istnieje** | — |
| `reports/orzel7_thermodynamics.py` (#10) | `core/engine_model.py` (logika) + skrypty raportowe | `MDOT_OX`, `D_INLET`, `L_CONV/DIV`, `TAU_*`, tabele — do przeniesienia jako parametry |
| `reports/orzel7_*.py` (#11–15) | Skrypty raportowe korzystające z `EngineModel(...)` | Wszystkie hardcoded geometrie → wywołania z parametrami |
| `constants.py` (#3) | `mathsim/utils/constants.py` (#30) — **scalić** | — |
| `api.py` (#4) | `api/main.py` → FastAPI | — |

### Pliki do zachowania (bez zmian)

Cały katalog `mathsim/` (pliki #17–42) stanowi **już zrefaktoryzowaną warstwę**. Wymaga jedynie:
1. Ujednolicenia `constants.py` (root vs mathsim/utils)
2. Aktualizacji profilów JSON do parametrów v2.x (Dth=16mm)
3. Dodania brakującego modelu blowdown (`blowdown.py`)
4. Nowej klasy `EngineModel` integrującej istniejący `HybridEngine` z interfejsem z ZORZA_MASTER_PROMPT

---

## Kluczowe obserwacje

### 1. Dwa równoległe systemy
Projekt ma **dwa niespójne systemy obliczeniowe**:
- **System A** (root): `main.py` + `config.py` + `thermodynamics/` + `mechanics/` — prosty, liniowy, stałe w `config.py`
- **System B** (`mathsim/`): Pełny framework OOP z `ParameterStore`, dataclassami, loggerem, engine pattern

Systemy te **nie komunikują się** ze sobą. System A nie importuje z `mathsim/core/`, system B nie korzysta z `config.py`.

### 2. Raport `orzel7_thermodynamics.py` — trzeci system
Plik #10 to **hybryd**: importuje `params` z mathsim, ale ma własne tabele termochemiczne, własny silnik symulacyjny, własne stałe. Jest najbardziej kompletnym kodem obliczeniowym, ale z najgorszą architekturą (globalne mutable state, monkey-patching w trade studies).

### 3. Rozbieżność wersji
- `orzel7.json`: `Dth=13mm`, `OD=54.5mm`, `ID=10mm` — **v1.x (nieaktualne)**
- `config.py`: `Dth=13mm`, `L=200mm` — **v1.x (nieaktualne)**
- `struktura_zadaniowa.md`: `Dth=16mm`, `OD=53mm`, `ID=11mm` — **v2.25 (aktualne, READ-ONLY)**
- `ZORZA_MASTER_PROMPT.md`: `Dth=16mm`, `Dexit=32mm` — **v2.x (docelowe)**

### 4. Brakujące moduły (wymagane w MASTER_PROMPT)
- `blowdown.py` — model zbiornika N2O (adiabatyczny blowdown, Poisson)
- `stability.py` — CG/CP/margines stateczności (Barrowman)
- `cad_export.py` — generator plików CAD (.dxf, .step)
- `propellant_db.py` — baza danych propelentów (SP-1a, HTPB, ABS, N2O, LOX)

---

**Nie ruszam żadnego pliku dopóki ten legacy_map.md nie zostanie zatwierdzony.**
