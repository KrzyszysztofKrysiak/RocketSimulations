# Projekt Architektury: RocketSimulations (Refactored)

Zgodnie z Twoimi wytycznymi, proponuję restrukturyzację projektu na system modularny, który oddziela czystą fizykę od konfiguracji i prezentacji wyników.

## 1. Docelowa Struktura Katalogów

```text
RocketSimulations/
│
├── main.py                  # Punkt wejścia (orkiestrator symulacji)
├── config.py                # Konfiguracja sesji, ścieżki (PRESET_ORZEL7)
├── constants.py             # Globalne stałe fizyczne (SI_UNITS, R_GAS, G_ACCEL)
│
├── thermodynamics/
│   ├── __init__.py
│   ├── energy.py            # Spalanie, Tc, c*, thermochemistry.py
│   ├── pressure.py          # Obliczanie Pc, spadki ciśnienia, nozzle.py
│   └── fuel_grain.py        # Logika regresji i geometrii ziarna (grain.py)
│
├── mechanics/
│   ├── __init__.py
│   ├── forces.py            # Obliczanie ciągów, oporów (aerodynamics.py)
│   └── motion.py            # Integratory 3DOF/6DOF (flight_dynamics.py)
│
├── utils/
│   ├── __init__.py
│   ├── units.py             # Narzędzia do konwersji i walidacji [SI]
│   └── plotting.py          # Generowanie diagramów inżynierskich
│
└── tests/
    ├── test_thermo.py       # Testy spalania i regresji
    ├── test_mechanics.py    # Testy trajektorii i sił
```

## 2. Redystrybucja Istniejącej Logiki

| Obecny Plik (mathsim/core/) | Nowy Moduł Docelowy | Akcja |
| :--- | :--- | :--- |
| **thermochemistry.py** | `thermodynamics/energy.py` | Przeniesienie interpolacji i tabel |
| **nozzle.py**, **chamber.py** | `thermodynamics/pressure.py` | Połączenie logiki gazodynamicznej |
| **grain.py** | `thermodynamics/fuel_grain.py`| Wyodrębnienie modelu regresji |
| **aerodynamics.py** | `mechanics/forces.py` | Rozdzielenie oporu od orkiestratora |
| **flight_dynamics.py** | `mechanics/motion.py` | Samodzielny moduł trajektorii |

| Obecny Plik (reports/) | Nowy Moduł Docelowy | Akcja |
| :--- | :--- | :--- |
| **orzel7_thermodynamics.py** | `main.py` | Przekształcenie w punkt wejścia symulacji |
| *Logika wykreślania* | `utils/plotting.py` | Ekstrakcja kodu Matplotlib |
| *Stałe lokalne* | `constants.py` | Centralizacja stałych fizycznych |

## 3. Strategia Usuwania i Łączenia

- **Usuwamy**: Pliki `.egg-info`, `__pycache__`, oraz liczne kopie folderów zapasowych (`reports —orzel 7 steel200mmoptimization - kopia`).
- **Rozdzielamy**: `orzel7_thermodynamics.py` (26 KB) zostanie rozbity na mniejsze, testowalne moduły.
- **Łączymy**: Dane geometryczne (Presets) zostaną przeniesione do `config.py` lub zewnętrznych plików JSON.
