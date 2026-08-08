# ORZEŁ 7 — Hybrid Sounding Rocket (Duraluminium Motor)
### Mission Apogee: 7,000 m | Mach 1.22 | Project ZORZA

![Mission Profile](orzel7_sim_result.png)

---

## 1. Executive Summary
The **ORZEŁ 7** is a hybrid sounding rocket with a **duraluminium PA6/PA9 combustion chamber**, designed for high reliability and low structural mass. The lightweight dural motor case (L-200mm configuration) reduces the dry mass to 6.45 kg compared to steel variants, enabling a better thrust-to-weight ratio. A mandatory **phenolic thermal liner** protects the chamber wall from ablation at ~3100 K combustion gas temperatures. It serves as the ZORZA team’s primary hybrid propulsion test platform.

---

## 2. Technical Specifications

### 2.1 Propulsion System (Dural-Lightweight)
*   **Engine Type**: Blow-down Hybrid (**Dural Case PA6/PA9 + Phenolic Liner**).
*   **Initial Pressure ($P_c$)**: 60.0 bar.
*   **Total Impulse**: 2,475 Ns (Class K/L).
*   **Burn Time**: 4.5 seconds.
*   **Propellant Mass**: ~2.67 kg (Parafina 0.304 kg + N2O 2.366 kg).

### 2.2 Vehicle & Geometry
*   **Airframe Diameter**: 57 mm.
*   **Total Length**: 1.85 m.
*   **Motor Material**: Duraluminium PA6/PA9 (z linem fenolowym).
*   **Airframe Material**: Aluminium 6061.
*   **Safety Factor (FOS)**: 2.8 (Dural, weryfikacja 60 bar).
*   **Dry Mass**: 6.45 kg.
*   **GLOW (Total Starting Mass)**: 9.12 kg.

---

## 3. Mission Simulation Results
*   **Apogee**: 7,000 m (Toporny L-200).
*   **Max Velocity**: 415 m/s (Mach 1.22).
*   **Max Acceleration**: 6.5 G.
*   **Launch Stability**: 3.5 cal.

---

## 4. Economic Overview (Budget Estimate)

| Category | Component | Cost Est. (USD) |
| :--- | :--- | :--- |
| **Structure** | Dural Tubing PA6/PA9 / Lathe work | $180 |
| **Propulsion** | Dural Motor + Phenolic Liner + Graphite Nozzle | $280 |
| **Electronics** | Simple Altimeter (EasyMini) | $150 |
| **Recovery** | Single Parachute | $120 |
| **Consumables** | N2O + Paraffin | $100 |
| **TOTAL** | | **~$830** |

---

## 5. Physics Basis (Mathematical Verification)
The **Fuel Grain Burn Time** ($t_{burn}$) is derived from the regression rate equation:
$$\dot{r} = a \cdot G_{ox}^n$$

Using paraffin SP-1a constants ($a=0.155\cdot 10^{-3}, n=0.5$), the port radius is integrated from $r_{initial}=5\text{mm}$ to $r_{final}=27.25\text{mm}$. At an average oxidizer flow of $0.15\text{ kg/s}$, the numerical solution yields $4.5\text{s}$ before reaching the motor wall insulation (liner). Full parameters are available in `config/engine_profiles/orzel7.json`.

---
**KN ZORZA — Rocket Engineering Team**
