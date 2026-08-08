# ZORZA SYSTEM — MEGA MASTER PROMPT DLA ANTYGRAVITY
**Wersja:** 2.0 FINAL | **Data:** 2026-04-20  
**Projekt:** Rakieta ZORZA | **Silnik:** Orzeł 7 (hybrydowy, N₂O/parafina SP-1a)  
**Autor:** Krzysztof Krysiak | **Uczelnia:** Politechnika Rzeszowska

---

## !!!! REGUŁA ABSOLUTNA — CZYTAJ PRZED COKOLWIEK !!!

```
PLIK "struktura zadaniowa.md" NIGDY nie może zostać:
  - usunięty
  - nadpisany
  - zrestrukturyzowany
  - przeniesiony
  - zmodyfikowany w jakikolwiek sposób

Jest to dokument inżynierski pracy dyplomowej autora systemu.
Dozwolona operacja: WYŁĄCZNIE odczyt (read-only).

Jeśli jakikolwiek krok refaktoryzacji wymagałby modyfikacji tego pliku
— ZATRZYMAJ się natychmiast i zapytaj użytkownika.
```

---

## KONTEKST I CEL

System obliczeniowy dla rakiety suborbitalnej ZORZA był budowany przez
10 dni. W trakcie pracy powstało wiele redundantnych plików — różne
warianty obliczeń dla różnych średnic, różnych prętów paliwowych i
różnych geometrii. Pliki te wykonują te same funkcje z różnymi stałymi
wbudowanymi (hardcoded). 

**ZADANIE GŁÓWNE:**
1. Zinwentaryzować cały istniejący kod w `legacy_map.md`
2. Zrefaktoryzować go w jeden spójny, modularny system (monorepo)
3. Połączyć z profesjonalnym frontendem aerospace

**ZASADA NACZELNA:** Zamiast 10 plików robiących to samo — jedna klasa
z parametrami. Wszystkie poprzednie warianty stają się wywołaniami tej
klasy z odpowiednimi argumentami.

---

## CZĘŚĆ 1 — INWENTARYZACJA (WYKONAJ JAKO PIERWSZY KROK)

Przed dotknięciem jakiegokolwiek kodu stwórz plik `legacy_map.md`
w katalogu głównym projektu. Format:

```markdown
# Legacy Map — Projekt ZORZA
Data audytu: [data]

## Pliki obliczeniowe

| Plik | Co oblicza | Stałe wbudowane (hardcoded) | Duplikuje | Status |
|------|-----------|----------------------------|-----------|--------|
| nazwa.py | opis 1 zdanie | D_throat=13mm, etc. | inne_pliki.py | [ZASTĄPIONY/UNIKALNY/DO SCALENIA] |

## Pliki konfiguracyjne i dane

| Plik | Zawartość | Status |
|------|-----------|--------|
| ...  | ...       | ...    |

## Pliki CHRONIONE (read-only)

| Plik | Powód ochrony |
|------|---------------|
| struktura zadaniowa.md | Dokument inżynierski pracy dyplomowej |

## Mapa migracji

Dla każdego pliku ze statusem [ZASTĄPIONY] podaj:
- Nowy moduł który go zastępuje
- Parametry które były hardcoded → teraz argumenty konstruktora
```

**Nie ruszaj żadnego pliku dopóki legacy_map.md nie jest kompletny.**

---

## CZĘŚĆ 2 — DOKUMENTACJA TECHNICZNA SILNIKA ORZEŁ 7

Poniższe parametry to aktualne wartości referencyjne systemu.
Nowa dysza ma DTHROAT = 16 mm (zmiana względem v2.10 gdzie było 13 mm).
Wszystkie wartości balistyczne zostały już przeliczone przez system
obliczeniowy dla tej geometrii — użyj outputów systemu jako wartości
walidacyjnych, nie wartości z PDF dokumentacji v2.10.

### Geometria dyszy
```
DTHROAT  = 16.0 mm  →  ATHROAT = π · 8.0² = 201.1 mm²   ← AKTUALNE
DEXIT    = 32.0 mm  →  AEXIT   = π · 16.0² = 804.2 mm²
```

### Propelenty i termodynamika
```
Paliwo:        Parafina SP-1a
  - gęstość:   900 kg/m³
  - k:         0.25 W/(m·K)
  - n (Marxman): 0.5
  - a (Marxman): 0.15

Utleniacz:     N₂O (podtlenek azotu)
  - ρ_liq:     770 kg/m³
  - γ:         1.30  (wykładnik adiabaty — molekuły trójatomowe)
  - P_vapor@21°C: 65 bar

O/F ratio:     6.0  (optymalne dla max impulsu w małym zbiorniku)
T_gaz:         3100 K
c*:            1540 m/s  (prędkość charakterystyczna, z NASA CEA)
```

### Ziarno paliwowe (geometria BATES)
```
OD ziarna:     53 mm  (= ID rury komory 57mm − 2 × liner 2.0mm)
ID ziarna:     11 mm  (r_port = 5.5 mm)
Długość:       102 mm  (Zoptymalizowana krótka komora)
Objętość:      π·(26.5²−5.5²)·102 ≈ 215 000 mm³ = 215 cm³
Masa paliwa:   0.193 kg  (= 215 cm³ × 0.9 g/cm³)
```

### Zbiornik N₂O
```
Objętość:      3.57 L (Wsuwany tank drop-in: OD 56mm / ID 53mm × 1618 mm długości)
Masa N₂O:      1.156 kg  (= 0.193 kg × 6.0 O/F)
Ullage start:  2.07 L  (poduszka buforowa dla łagodnego blowdownu)
P_start:       65 bar
P_end:         32.0 bar  (blowdown adiabatyczny: P₂ = 65·(2.07/3.57)^1.30)
ΔP_end:        Zabezpieczone! 32.0 bar gwarantuje ciśnienie wyższe niż P_chamber (30 bar). ✓
```

### Układ wtrysku (Showerhead)
```
ṁ_ox_avg:      0.24 kg/s
Cd:            0.65
A_orifice:     6.92 mm²  (ΔP_avg = 18.5 bar)
Showerhead:    Nakrętka miedziana 3/8" BSP, 4 otwory × ϕ 1.48 mm (krzyżowy wzorzec)
A_real:        6.88 mm²  (błąd < 1% – akceptowalne)
Przyłącze:     Rurka 3/8" BSP (ID 9.525 mm), L = 50 mm
Prędkość N2O:  4.37 m/s  (optimum hydrauliczne: 3–5 m/s)
Manifold/Inj:  10.3 : 1  (tłumienie zawirowan)
Opóźnienie:    11.4 ms   (dribble volume = 3.56 cm³)
UWAGA: Historyczna kryza 2.1 mm (3.46 mm²) dławiła silnik, gdyż pomijała wpływ P_chamber.
```

### Wyniki balistyczne (ZAKTUALIZOWANE dla DTHROAT=16mm)
```
UWAGA: Poniższe wartości to OUTPUT systemu obliczeniowego dla nowej dyszy.
Użyj aktualnych outputów systemu jako wartości referencyjnych do testów.
Wartości z PDF (F=249.6N, I=3202Ns) były dla DTHROAT=13mm.

ṁ_total_avg:   [z outputu systemu] kg/s
Pc_avg:        [z outputu systemu] bar
Pc_max:        [z outputu systemu] bar  (faza wysokociśnieniowa)
Pc_min:        [z outputu systemu] bar  (koniec blowdown)
F_mean:        [z outputu systemu] N
I_total:       [z outputu systemu] Ns
t_burn:        3.09 / ṁ_ox_avg = [z outputu systemu] s
Isp:           [z outputu systemu] s
```

### Konstrukcja komory
```
Rura (korpus):      Al 6082-T6, OD/ID = 60/57 mm, ścianka 1.5 mm
Rura (zbiornik N2O): Wsuwana (drop-in) OD/ID = 56/53 mm, L = 1618 mm
Luz montażowy:      0.5 mm (promieniowo) – oring / pierścień teflonowy centrujący
σ_yield:       276 MPa
SF (worst case przy 65 bar): 2.23
Liner:         rura fenolowo-papierowa, grubość 2.0 mm
α_liner:       1.42·10⁻⁷ m²/s
Penetracja termiczna (t=2s): d = √(α·t) = 0.53 mm < 2.0 mm ✓
```

### Elektronika i sekwencer
```
Komputer:      Raspberry Pi (lotowy)
Sekwencer:     PROMPTER (Python, time.perf_counter)
Zawór główny:  T-10 (logika 1-0, pełne otwarcie)
Zapłon:        warstwowy — iskra 15kV → czarny proch + C/KNO₃ → SP-1a
```

---

## CZĘŚĆ 3 — ARCHITEKTURA DOCELOWEGO SYSTEMU

### Struktura monorepo
```
zorza-system/
├── core/                        # Silnik obliczeniowy Python
│   ├── engine_model.py          # JEDEN plik dla wszystkich wariantów
│   ├── ballistics.py            # Balistyka wewnętrzna i profil ciągu
│   ├── propellant_db.py         # Baza danych paliw i utleniaczy
│   ├── grain_geometry.py        # Geometrie prętów paliwowych
│   ├── blowdown.py              # Model blowdown zbiornika N₂O
│   ├── flight_sim.py            # Symulacja lotu (RK4, 1DOF→6DOF)
│   ├── stability.py             # CG, CP, margines stabilności
│   └── cad_export.py            # Generator geometrii do CAD
├── api/
│   └── main.py                  # FastAPI backend
├── frontend/                    # React 18 + Vite + Tailwind
│   ├── components/
│   │   ├── EngineDesigner/
│   │   ├── FlightSimulator/
│   │   ├── RocketBuilder/
│   │   ├── CADExporter/
│   │   └── Dashboard/
│   └── App.jsx
├── tests/
│   ├── test_engine_model.py
│   ├── test_blowdown.py
│   ├── test_ballistics.py
│   └── test_grain_geometry.py
├── data/
│   └── zorza_v2_10.json         # Konfiguracja bazowa projektu
├── legacy_map.md                # TWORZYSZ W KROKU 1
├── struktura zadaniowa.md       # CHRONIONY — read-only
└── README.md
```

---

## CZĘŚĆ 4 — SPECYFIKACJA MODUŁÓW CORE

### engine_model.py — główna klasa (centrum refaktoryzacji)

Problem: ~10 plików robi to samo z różnymi stałymi hardcoded.
Rozwiązanie: jedna klasa EngineModel, wszystko przez parametry.

```python
class EngineModel:
    def __init__(
        self,
        # Geometria dyszy
        d_throat_mm: float,          # [mm] średnica gardzieli
        d_exit_mm: float,            # [mm] średnica wylotu
        # Ziarno paliwowe
        grain_od_mm: float,          # [mm] zewnętrzna średnica
        grain_id_mm: float,          # [mm] średnica portu
        grain_length_mm: float,      # [mm] długość
        grain_geometry: str,         # "BATES", "STAR", "FINOCYL", etc.
        # Propelenty
        propellant_name: str,        # klucz do propellant_db.py
        oxidizer_name: str,          # klucz do propellant_db.py
        OF_ratio: float,             # stosunek O/F
        # Termodynamika
        c_star_ms: float,            # [m/s] prędkość charakterystyczna
        T_gas_K: float,              # [K] temperatura gazów
        # Zbiornik
        tank_volume_L: float,        # [L] całkowita objętość
        ullage_volume_L: float,      # [L] poduszka gazowa startowa
        p_init_bar: float,           # [bar] ciśnienie startowe
        # Kryza
        Cd: float = 0.65,
        # Opcjonalne
        wall_thickness_mm: float = 1.5,
        liner_thickness_mm: float = 2.0,
        material: str = "Al6082-T6"
    ):
        ...

    # Metody — wszystkie zwracają wartości z jednostkami SI wewnętrznie
    def calc_grain_mass(self) -> float: ...           # [kg]
    def calc_oxidizer_mass(self) -> float: ...        # [kg]
    def calc_orifice_area(self) -> float: ...         # [m²]
    def calc_blowdown_profile(self) -> np.ndarray: ...# P(t) [Pa]
    def calc_chamber_pressure(self) -> float: ...     # [Pa] avg
    def calc_thrust_profile(self) -> np.ndarray: ...  # F(t) [N]
    def calc_total_impulse(self) -> float: ...        # [Ns]
    def calc_burn_time_marxman(self) -> float: ...    # [s]
    def calc_isp(self) -> float: ...                  # [s]
    def calc_structural_SF(self) -> float: ...        # bezwymiarowy
    def calc_thermal_penetration(self, t: float) -> float: ... # [m]
    def to_dict(self) -> dict: ...                    # pełny output JSON
    def validate(self) -> list[str]: ...              # lista ostrzeżeń
```

**Konfiguracja ZORZA jako wywołanie klasy:**
```python
orzel7 = EngineModel(
    d_throat_mm=16.0,    # ZAKTUALIZOWANE
    d_exit_mm=32.0,
    grain_od_mm=53.0,
    grain_id_mm=11.0,
    grain_length_mm=102.0,
    grain_geometry="BATES",
    propellant_name="SP-1a",
    oxidizer_name="N2O",
    OF_ratio=6.0,
    c_star_ms=1540.0,
    T_gas_K=3100.0,
    tank_volume_L=3.57,
    ullage_volume_L=2.07,
    p_init_bar=65.0,
)
```

---

### propellant_db.py — baza danych propelentów

```python
PROPELLANTS = {
    "SP-1a": {
        "type": "solid_fuel",
        "density_kgm3": 900,
        "thermal_conductivity": 0.25,   # W/(m·K)
        "marxman_n": 0.5,
        "marxman_a": 0.15,
        "heat_vaporization_kJkg": 220,
        "description": "Parafina SP-1a — paliwo hybrydowe projektu ZORZA"
    },
    "HTPB": { "density_kgm3": 920, "marxman_n": 0.35, "marxman_a": 0.036, ... },
    "ABS":  { "density_kgm3": 1050, "marxman_n": 0.37, "marxman_a": 0.023, ... },
}

OXIDIZERS = {
    "N2O": {
        "type": "self-pressurizing",
        "density_liquid_kgm3": 770,
        "gamma": 1.30,
        "vapor_pressure_21C_bar": 65.0,
        "description": "Podtlenek azotu — utleniacz projektu ZORZA"
    },
    "LOX":  { "density_liquid_kgm3": 1141, "gamma": 1.40, ... },
    "H2O2_90": { "density_liquid_kgm3": 1390, ... },
}
```

---

### grain_geometry.py — geometrie prętów

Obsługiwane geometrie:
- `BATES` — cylindryczny port centralny (aktualna geometria Orzeł 7)
- `STAR` — profil gwiazdowy
- `FINOCYL` — cylindryczny z płetwami
- `WAGON_WHEEL` — koło szprychowe
- `END_BURNER` — spalanie czołowe
- `C_SLOT` — nacięcie C
- `MOON_BURNER` — offset port

Dla każdej geometrii moduł oblicza:
- `A_burn(t)` — powierzchnia spalania w czasie [m²]
- `Kn(t)` — stosunek A_burn/A_throat (wskaźnik obciążenia dyszy)
- Klasyfikację profilu: neutralny / progresywny / degresywny
- Dane do wizualizacji 2D przekroju (SVG-friendly format)

```python
class GrainGeometry:
    def get_burn_area(self, web_distance: float) -> float: ...
    def get_kn_profile(self, engine: EngineModel) -> np.ndarray: ...
    def get_svg_cross_section(self, web_distance: float) -> str: ...
    def classify_burn_profile(self) -> str: ...
```

---

### blowdown.py — model zbiornika N₂O

Model adiabatycznego blowdown (prawo Poissona):

```
P(t) = P_start · (V_gas1 / V_gas2(t))^γ

gdzie:
  V_gas2(t) = V_ullage_start + V_oxidizer_consumed(t)
  γ = 1.30 dla N₂O

Obliczenia krokowe (każdy dt = 0.01s):
  1. P_tank(t) z równania adiabaty
  2. ṁ_ox(t) z równania Bernoulliego przez kryzę
  3. Weryfikacja: P_tank(t) > P_chamber(t) + ΔP_kryza  → brak dławika
  4. Detekcja tranzycji Choked → Unchoked
  5. Integracja ṁ_ox do masy zużytej utleniacza
```

Outputs:
- `P_tank(t)` — profil ciśnienia zbiornika
- `mdot_ox(t)` — profil przepływu utleniacza
- `delta_P(t)` — rezerwa ciśnieniowa (safety margin)
- `t_choked_end` — moment tranzycji do przepływu podkrytycznego
- `t_burnout` — czas całkowitego opróżnienia zbiornika

Walidacja (assert przy obliczeniach):
- `ΔP_end > 5.0 bar` — minimalna rezerwa anty-dławikowa
- `P_end > P_chamber_min` — ciągłość zasilania

---

### flight_sim.py — symulacja lotu

Dane wejściowe:
- Profil F(t) z `engine_model.py`
- `m_total_0` — masa startowa [kg]
- `m_structure` — masa struktury bez paliwa i utleniacza [kg]
- `Cd_body` — współczynnik oporu aerodynamicznego
- `A_ref` — pole przekroju poprzecznego [m²]
- Warunki ISA lub niestandardowe

Obliczenia (całkowanie RK4, dt = 0.05s):
```
F_net(t) = F_thrust(t) − F_drag(t) − F_gravity(t)
F_drag = 0.5 · ρ_atm(h) · v² · Cd · A_ref
m(t) = m_total_0 − ṁ_total · t  (podczas spalania)

Równania ruchu:
  dv/dt = F_net / m(t)
  dh/dt = v(t)
```

Outputs:
- `h(t)` — profil wysokości
- `v(t)` — profil prędkości
- `a(t)` — profil przyspieszenia
- `q(t)` — ciśnienie dynamiczne (max-Q)
- Milestones: `t_burnout`, `h_apogee`, `v_max`, `t_maxQ`, `h_maxQ`
- Δv Tsiolkowskiego jako weryfikacja analityczna

---

### stability.py — stateczność (a'la OpenRocket)

Komponenty rakiety (lista obiektów z masą i pozycją CG):
- `Nosecone` (stożkowy, ogival, Von Karman, Haack)
- `BodyTube`
- `Transition`
- `Fins` (trójkątne, trapezoidalne, eliptyczne)
- `Engine` (import z EngineModel)
- `Parachute`
- `Electronics`

Obliczenia:
```
CG = Σ(m_i · x_i) / Σ(m_i)           # środek masy [m od nosa]
CP = metoda Barrowmana                 # środek ciśnienia [m od nosa]
SM = (CP − CG) / D_ref                # margines stabilności [kalibre]

Klasyfikacja:
  SM ≥ 2.0  → stabilna ✓
  1.0 ≤ SM < 2.0  → marginalnie stabilna ⚠
  SM < 1.0  → niestabilna ✗
```

---

### cad_export.py — generator plików CAD

**Dysza (profil de Lavala):**
- Parametry: D_throat, D_exit, D_inlet, kąt zbieżny, kąt rozbieżny, długość
- Kontur: stożkowy lub krzywa Rao (optymalny profil)
- Export: `.dxf` (profil 2D do tokarki CNC), `.step` (3D)
- Auto-generacja opisu operacji tokarskiej dla operatora

**Kadłub:**
- Parametry: OD, ID, długość, typ stopu, tolerancje
- Export: rysunek warsztatowy `.dxf` z wymiarowaniem

**Ziarno paliwowe:**
- Na podstawie geometrii z `grain_geometry.py`
- Export: profil przekroju `.dxf` do frezarki/tokarki

---

## CZĘŚĆ 5 — BACKEND API (FastAPI)

```python
# api/main.py

POST   /engine/calculate      # pełne obliczenia silnika → EngineModel.to_dict()
POST   /engine/variants       # batch: wiele wariantów → lista wyników
POST   /engine/compare        # porównanie dwóch wariantów → diff
GET    /propellants            # lista paliw z propellant_db
GET    /oxidizers              # lista utleniaczy
GET    /grain-geometries       # lista dostępnych geometrii
POST   /blowdown/simulate     # profil P(t) zbiornika
POST   /flight/simulate       # symulacja lotu → h(t), v(t), milestones
POST   /stability/analyze     # CG, CP, SM dla konfiguracji rakiety
POST   /cad/export            # generuj pliki CAD (zwraca URL pliku)
GET    /projects              # lista zapisanych projektów
GET    /projects/{id}         # wczytaj konfigurację
POST   /projects              # zapisz nową konfigurację
PUT    /projects/{id}         # nadpisz konfigurację
```

Wszystkie endpointy:
- Pydantic v2 dla walidacji wejścia i wyjścia
- Błędy fizyczne jako HTTP 422 z opisem (np. "dławik wykryty")
- Jednostki SI wewnętrznie, konwersja do display units w response

---

## CZĘŚĆ 6 — FRONTEND UI/UX

### Stack technologiczny
```
React 18 + Vite
Tailwind CSS (dark mode domyślnie)
Recharts — wykresy 2D (interaktywne: hover, zoom, tooltips)
Three.js — podgląd 3D CAD
Zustand — state management
React Query — wywołania API + cache
Axios — HTTP client
```

### System designu — AEROSPACE DARK

```css
/* Kolory — kokpit samolotu × terminale NASA */
--bg-primary:    #0A0E1A;   /* głęboki kosmos */
--bg-surface:    #111827;   /* surface */
--bg-elevated:   #1C2333;   /* karty, panele */
--accent-fire:   #F97316;   /* pomarańcz ognia silnika — główny akcent */
--accent-sky:    #3B82F6;   /* niebieski — loty, atmosfera */
--accent-plasma: #8B5CF6;   /* fiolet — symulacje, dane */
--success:       #22C55E;
--warning:       #EAB308;
--danger:        #EF4444;
--text-primary:  #F9FAFB;
--text-muted:    #6B7280;
--border:        #1F2937;

/* Typografia */
--font-ui:   'Space Grotesk' lub 'DM Sans';  /* interfejs */
--font-data: 'JetBrains Mono';               /* wartości numeryczne */
--font-display: 'Orbitron' lub 'Exo 2';      /* nagłówki główne */

/* Styl ogólny: ciemny, techniczny, precyzyjny */
/* Wzorzec: SpaceX telemetria + OpenRocket układ + NASA JSC kolory */
/* Każdy panel danych jak instrument lotniczy */
```

### Nawigacja (sidebar lewy, zwijany)
```
🏠  Dashboard          — przegląd projektu ZORZA
🔥  Engine Designer    — projektant silnika
🚀  Flight Simulator   — symulacja lotu
⚖️  Rocket Builder    — geometria + stateczność (a'la OpenRocket)
🔧  CAD Exporter       — generator plików do obróbki
📁  Projects           — zarządzanie wariantami
```

---

### [WIDOK 1] DASHBOARD

- Karta projektu: ZORZA v2.10, Orzeł 7, status testu
- KPI silnika (duże cyfry, styl wyświetlacza lotniczego):
  `F_mean | I_total | t_burn | Pc_avg | Isp`
- Status bloku: "Oczekuje na test ogniowy statyczny"
- Miniaturki modułów z szybkim dostępem
- Timeline projektu (WBS 1-6)

---

### [WIDOK 2] ENGINE DESIGNER

```
┌─────────────────┬──────────────────────────┬───────────────┐
│  PARAMETRY      │   WYKRESY REAL-TIME       │   KPI         │
│                 │                           │               │
│  [Geometry]     │  F(t) — profil ciągu      │  F_mean: X N  │
│  d_throat       │  ─────────────────────    │  I_total: X Ns│
│  d_exit         │                           │  t_burn: X s  │
│                 │  P_chamber(t)             │  Pc_avg: X bar│
│  [Propellants]  │  P_tank(t)    nakładkowe  │  Isp: X s     │
│  propellant     │  ─────────────────────    │  SF: X        │
│  oxidizer       │                           │               │
│  OF_ratio       │  ṁ_ox(t)                 │  [Zapisz      │
│                 │  ─────────────────────    │   wariant]    │
│  [Tank]         │                           │               │
│  volume         │  ΔP(t) — rezerwa          │  [Porównaj]   │
│  ullage         │  anty-dławikowa           │               │
│  p_init         │                           │               │
│                 │  ─────────────────────    │               │
│  [Thermo]       │   Zakładka: GRAIN         │               │
│  c_star         │   Wizualizacja 2D SVG     │               │
│  T_gas          │   + A_burn(t) + Kn(t)    │               │
└─────────────────┴──────────────────────────┴───────────────┘
```

- Wszystkie wykresy: Recharts, animowane, hover z wartościami
- Zakładka "Historia wariantów" — tabela porównawcza wszystkich
  zapisanych konfiguracji

---

### [WIDOK 3] FLIGHT SIMULATOR

- Panel konfiguracji: masa startowa, geometria, warunki atmosferyczne
- Duży przycisk `[▶ SYMULACJA]` — uruchamia obliczenia przez API
- Animacja trajektorii po lewej (canvas, czas przysp. ×10/×100)
- Wykresy 2×2: `h(t) | v(t) | a(t) | q(t)` — Recharts
- HUD telemetria (styl lotniczy):
  ```
  T+00:12.4  |  ALT: 847 m  |  VEL: 312 m/s  |  ACC: 8.2 G
  ```
- Tabela milestones:
  ```
  BURNOUT    T+12.87s  |  v=X m/s  |  h=X m
  MAX-Q      T+X.Xs    |  q=X Pa   |  h=X m
  APOGEUM    T+Xs      |  h=X m    |  v=0 m/s
  ```

---

### [WIDOK 4] ROCKET BUILDER (a'la OpenRocket)

```
┌────────────────┬──────────────────────────────┬─────────────┐
│  KOMPONENTY    │   WIDOK BOCZNY RAKIETY        │  PARAMETRY  │
│                │                               │  KOMPONENTU │
│  [+Nosecone]   │   ▲                           │             │
│  [+BodyTube]   │   │ ←── CP (czerwona)         │  [edycja]   │
│  [+Fins]       │   │ ←── CG (żółta)            │             │
│  [+Engine]     │   │                           │  SM: 2.3 ✓  │
│  [+Parachute]  │   ▼                           │             │
│                │                               │  CG: X mm   │
│  ─ drag&drop ─ │  ████████████████████████    │  CP: X mm   │
│                │                               │  D_ref: X mm│
└────────────────┴──────────────────────────────┴─────────────┘
```

- Pasek SM: `[●●●●●○○] 2.3 kalibre — STABILNA`
- Import silnika z Engine Designer jednym kliknięciem
- Ostrzeżenia: czerwone bannery przy SM < 1

---

### [WIDOK 5] CAD EXPORTER

- Zakładki: `Dysza | Kadłub | Ziarno paliwowe`
- Podgląd 3D (Three.js) — obrót myszą, zoom, przekrój
- Panel parametrów z walidacją w czasie rzeczywistym
  (np. kąt dyszy poza zakresem → ostrzeżenie)
- Przyciski eksportu:
  ```
  [↓ DXF — tokarka]  [↓ STEP — 3D]  [↓ PDF — rysunek]  [↓ G-code]
  ```
- Auto-generowana notatka dla operatora CNC:
  ```
  OPERACJA: Toczenie dyszy de Lavala
  Material: Al 7075-T6
  Gardziel: ⌀16.0 mm ±0.05
  Wylot: ⌀32.0 mm
  ...
  ```

---

### [WIDOK 6] PROJECTS

- Lista konfiguracji z datami i KPI
- Porównanie wariantów: tabela diff (co się zmieniło między wariantami)
- Historia obliczeń — cofnięcie do dowolnego stanu
- Export raportu do PDF (auto-formatowana dokumentacja techniczna)

---

## CZĘŚĆ 7 — KONFIGURACJA BAZOWA PROJEKTU

```json
{
  "project": {
    "name": "ZORZA",
    "version": "2.10",
    "engine": "Orzeł 7",
    "institution": "Politechnika Rzeszowska",
    "author": "Krzysztof Krysiak",
    "last_updated": "2026-04-20"
  },
  "nozzle": {
    "d_throat_mm": 16.0,
    "d_exit_mm": 32.0
  },
  "grain": {
    "propellant": "SP-1a",
    "od_mm": 53.0,
    "id_mm": 11.0,
    "length_mm": 102.0,
    "geometry": "BATES"
  },
  "tank": {
    "oxidizer": "N2O",
    "volume_L": 3.57,
    "ullage_L": 2.07,
    "p_init_bar": 65.0
  },
  "thermodynamics": {
    "OF_ratio": 6.0,
    "c_star_ms": 1540.0,
    "T_gas_K": 3100.0,
    "gamma_N2O": 1.30
  },
  "injector": {
    "type": "showerhead",
    "Cd": 0.65,
    "A_orifice_mm2": 6.92,
    "n_holes": 4,
    "d_hole_mm": 1.48,
    "plumbing_size": "3/8 BSP",
    "plumbing_id_mm": 9.525,
    "plumbing_length_mm": 50,
    "v_fluid_ms": 4.37,
    "delay_ms": 11.4
  },
  "structure": {
    "tube_material": "Al6082-T6",
    "tube_od_mm": 60.0,
    "tube_id_mm": 57.0,
    "tank_od_mm": 56.0,
    "tank_id_mm": 53.0,
    "tank_length_mm": 1618.0,
    "liner_thickness_mm": 2.0,
    "sigma_yield_MPa": 276.0
  }
}
```

---

## CZĘŚĆ 8 — STANDARDY I KONWENCJE

### Python (core + api)
```
Python 3.11+
Type hints wszędzie (mypy strict)
Pydantic v2 — modele danych i walidacja
NumPy — obliczenia numeryczne
SciPy (solve_ivp) — całkowanie RK4
FastAPI — backend
pytest — testy jednostkowe
```

### Konwencja nazewnictwa
```
Zmienne fizyczne:   UPPERCASE z jednostką:   P_CHAMBER_PA, T_GAS_K
Funkcje:            snake_case opisowe:      calc_blowdown_pressure(t)
Klasy:              PascalCase:              EngineModel, GrainGeometry
Komponenty React:   PascalCase:              EngineDesigner, FlightSimulator
API endpointy:      kebab-case:              /engine/calculate
Stałe fizyczne:     SCREAMING_SNAKE:         GAMMA_N2O = 1.30
```

### Dokumentacja kodu
Każda funkcja — docstring z:
- opisem
- jednostkami parametrów
- referencją do WBS z dokumentacji ZORZA

```python
def calc_chamber_pressure(mdot_total: float, c_star: float, A_throat: float) -> float:
    """
    Oblicza średnie ciśnienie komory spalania.

    Wzór: P_c = (ṁ_total · c*) / A_throat
    Źródło: WBS 1.4 [A4], Dokumentacja ZORZA v2.10

    Args:
        mdot_total: całkowity przepływ masowy [kg/s]
        c_star: prędkość charakterystyczna [m/s]
        A_throat: pole gardzieli dyszy [m²]

    Returns:
        Ciśnienie komory [Pa]
    """
```

### Testy jednostkowe (pytest)
Każdy moduł core musi mieć test walidacyjny odtwarzający
parametry projektowe Orzeł 7 (wartości z aktualnych outputów systemu):

```python
def test_orzel7_outputs():
    orzel = EngineModel(d_throat_mm=16.0, ...)
    assert abs(orzel.calc_chamber_pressure() - PC_EXPECTED) / PC_EXPECTED < 0.01
    assert abs(orzel.calc_total_impulse() - ITOT_EXPECTED) / ITOT_EXPECTED < 0.01
    assert abs(orzel.calc_burn_time_marxman() - TBURN_EXPECTED) < 0.2
```

---

## CZĘŚĆ 9 — KOLEJNOŚĆ WYKONANIA

```
FAZA 1 — AUDYT (nie ruszaj kodu)
  [ ] legacy_map.md — pełna inwentaryzacja plików
  [ ] Zidentyfikuj duplikaty i stałe hardcoded
  [ ] Zaplanuj mapę migracji

FAZA 2 — REFAKTORYZACJA CORE (priorytet)
  [ ] propellant_db.py — baza danych
  [ ] blowdown.py — model zbiornika
  [ ] grain_geometry.py — geometrie prętów
  [ ] engine_model.py — główna klasa (scala wszystko)
  [ ] ballistics.py — profil ciągu i impuls
  [ ] Testy pytest — walidacja wyników

FAZA 3 — ROZSZERZENIE CORE
  [ ] flight_sim.py — symulacja lotu
  [ ] stability.py — CG, CP, margines
  [ ] cad_export.py — generator CAD

FAZA 4 — BACKEND
  [ ] api/main.py — wszystkie endpointy FastAPI
  [ ] Walidacja Pydantic v2
  [ ] Testy integracyjne API

FAZA 5 — FRONTEND (zacznij od Engine Designer)
  [ ] Design system — kolory, typografia, komponenty bazowe
  [ ] Dashboard
  [ ] Engine Designer (priorytet — najważniejszy moduł)
  [ ] Flight Simulator
  [ ] Rocket Builder
  [ ] CAD Exporter
  [ ] Projects / warianty

KAŻDA FAZA: commit + testy przechodzą przed przejściem dalej.
```

---

## INSTRUKCJE KOŃCOWE

1. **ZAWSZE** zacznij od `legacy_map.md` — nie dotykaj kodu bez audytu.

2. **NIGDY** nie twórz nowych plików dla nowych wariantów obliczeń.
   Wariant = wywołanie `EngineModel(...)` z innymi parametrami.

3. **WALIDACJA** przy każdym commicie:
   ```
   pytest tests/ --tb=short
   ```
   Wszystkie testy muszą przechodzić.

4. **JEDNOSTKI** SI wewnętrznie zawsze.
   Konwersja (bar, mm, etc.) tylko na poziomie UI i API response.

5. **WYKRESY** — każdy musi być interactive:
   hover z wartościami, zoom, tooltip z jednostkami.

6. **STYL FRONTENDU** — ciemny, aerospace, precyzyjny.
   Każdy panel jak instrument lotniczy. Zero generycznych layoutów.

7. **DOKUMENTACJA** — każdy moduł ma `README.md` z:
   - opisem funkcji
   - przykładem użycia  
   - referencjami do WBS z dokumentacji ZORZA v2.10

8. Plik `struktura zadaniowa.md` — **READ ONLY. ZAWSZE. BEZ WYJĄTKÓW.**

---

*Ten system ma latać.*

---
**Projekt ZORZA | Orzeł 7 | Politechnika Rzeszowska | 2026**
