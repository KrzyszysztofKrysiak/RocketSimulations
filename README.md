# RocketSimulations 🚀

Engineering processes and simulations for a Hybrid Rocket Systems Engineering.
Platforma inżynierskich symulacji silników kosmicznych i lotniczych.  
Integruje **NASA CEA**, **MATLAB R2025b**, **IoT/MQTT**, oraz **AI optimizer** w jeden spójny framework.

## Konfiguracja testowa (wersja 1)
| Parametr | Wartość | Status |
|---|---|---|
| Typ silnika | Hybryda (parafina / N₂O) | ✅ |
| Dysza | de Lavala | ✅ |
| Gardziel | 13 mm | ✅ |
| Komora | ⌀ 50 mm | ✅ |
| Pozostałe | Do podania przez użytkownika | ⏳ |

## Instalacja

```bash
# Utwórz venv
python -m venv .venv
.venv\Scripts\activate

# Zainstaluj projekt
pip install -e ".[dev]"

# MATLAB Engine (wymaga R2025b)
pip install matlabengine==25.2

# Kopia .env
copy .env.example .env
# Edytuj .env — uzupełnij MQTT_HOST, itd.
```

## Architektura

```
mathsim/
├── core/           ⚙️  Fizyka silnika (CEA, nozzle, grain, chamber)
├── engines/        🏗️  Silniki operacji (ThrustCurveEngine, ...)
├── ai/             🤖  Optimizer (Bayesian, GA) + surrogate
├── iot/            📡  MQTT klient + SQLite store + UART fallback
├── matlab/         🔗  MATLAB R2025b bridge + .mat I/O
├── viz/            📊  Plotly charts + Dash dashboard
└── utils/          🔧  Parameters, constants, logger
```

## Szybki start — pierwsza symulacja

```python
from mathsim.utils.params import params
from mathsim.engines.thrust_curve import ThrustCurveEngine

# 1. Potwierdzone parametry (gardziel + komora już zatwierdzone)
params.propose("nozzle.throat_diameter_m", 0.013, unit="m",
               description="Throat diameter — confirmed")
params.confirm("nozzle.throat_diameter_m")

params.propose("nozzle.chamber_diameter_m", 0.050, unit="m",
               description="Chamber diameter — confirmed")
params.confirm("nozzle.chamber_diameter_m")

# 2. Parametry do uzupełnienia przez użytkownika — PYTAJ PRZED UŻYCIEM
# params.propose("nozzle.exit_diameter_m", ???, ...)
# params.propose("grain.port_diameter_m", ???, ...)
# ...

# 3. Uruchomienie silnika
engine = ThrustCurveEngine(param_store=params)
result = engine.run()
print(result.data.summary())
```

## IoT — Live Test Stand

```python
from mathsim.iot.mqtt_client import MQTTSensorClient
from mathsim.iot.data_store import SensorDataStore

store = SensorDataStore()
client = MQTTSensorClient(host="192.168.1.100")
client.on_reading = store.insert
client.connect()
client.loop_start()
```

## MATLAB Bridge

```python
from mathsim.matlab.bridge import matlab_session

Me, Pe, Te, Ve, Cf_vac, eps = matlab_session.call(
    "nozzle_flow_analysis",
    0.013, 0.050, ???, 30e5, 1.24, 3100.0,
    nargout=6,
)
```

## Zasada projektu

> **Żadne dane fizyczne nie są hardcoded.**  
> Każdy parametr przechodzi przez `ParameterStore`:  
> `propose()` → review → `confirm()` → użycie w symulacji.

## Struktura danych

```
data/
├── raw/          Surowe dane z czujników (MQTT/Serial)
├── processed/    Przetworzone przebiegi testowe
└── results/      Wyniki symulacji (.mat, .parquet, .json)
```
