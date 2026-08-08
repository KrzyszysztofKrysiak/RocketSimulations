# AURORA 20K — High-Altitude Engineering Dossier
### Mission Apogee: 22,000 m | Mach 3.3 | Project ZORZA

![Aurora Hero](aurora_hero.png)

---

## 1. Executive Summary
The **AURORA 20K** is a performance-optimized, high-altitude sounding rocket designed as a "Step-One" mission for the ZORZA team. It reaches **22 km** using a simplified **Blow-down Hybrid Engine**, avoiding the complexity of active Helium supercharging. It is designed for reliability, rapid build, and cost-efficiency.

---

## 2. Technical Specifications

### 2.1 Propulsion System (Simulated & Verified)
*   **Engine Type**: Blow-down Hybrid (Paraffin / N2O).
*   **Operating Pressure**: ~60 bar (init) -> 35 bar (end).
*   **Total Impulse**: 26,400 Ns (Class N).
*   **Burn Time**: 12.0 seconds.
*   **Fuel Grain Burn Time**: 12.0 seconds (per `aurora20k.json`).
*   **Specific Impulse ($I_{sp}$ )**: 230 s.

### 2.2 Vehicle & Geometry
*   **Airframe Diameter**: 100 mm (Ultra-Slim).
*   **Total Length**: 3.20 m.
*   **Nosecone**: Ogive 5:1 (Metal-tipped).
*   **Material**: Carbon Fiber T700 / Fiberglass internal bulkheads.
*   **Structure Mass**: 7.5 kg.
*   **GLOW (Starting Mass)**: 19.2 kg.

---

## 3. Mission Simulation Results

![Aurora Mission](aurora_sim_result.png)

*   **Apogee**: 22,130 m (Optimized Elite Build).
*   **Max Velocity**: 1138 m/s (Mach 3.3).
*   **Max Acceleration**: 11.2 G.
*   **Ease of Mission**: High (Precision required).

---

## 4. Economic Overview (Budget Estimate)

| Category | Component | Cost Est. (USD) |
| :--- | :--- | :--- |
| **Structure** | Carbon Tubes 100mm | $600 |
| **Propulsion** | Alu Tank + Graphite Nozzle | $950 |
| **Electronics** | TeleMetrum / GPS | $450 |
| **Recovery** | Dual Parachute / Pyro | $300 |
| **Consumables** | N2O + Paraffin | $250 |
| **TOTAL** | | **$2,550** |

---

## 5. Why Choose Aurora?
Aurora is the ideal path for teams prioritizing **flight success** over maximum complexity. While Olympus targets 30 km with "Space Gear," Aurora hits 22 km with standard precision engineering.

---

## 6. Physics Basis (Mathematical Verification)
The engine performance and **12.0s duration** are verified using the Marxman regression model:
$$\dot{r} = a \cdot G_{ox}^n$$

With standard paraffin constants ($a=9.39e-5, n=0.5$), the 1.63kg fuel grain with a 600mm length and 17.5mm web thickness regresses completely over the 12-second blow-down phase of the N2O oxidizer. Detailed input profiles for this mission are stored in `config/engine_profiles/aurora20k.json`.

---
**KN ZORZA — Rocket Engineering Team**
