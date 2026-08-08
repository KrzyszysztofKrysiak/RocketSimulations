# ZEUS OLYMPUS — Near Space Engineering Dossier
### Mission Apogee: 30,000 m | Mach 2.7 | Project ZORZA

![Hero Ignition](hero_ignition.png)

---

## 1. Executive Summary
The **ZEUS OLYMPUS** is an ultra-high performance sound rocket designed to reach the lower stratosphere (30,000 m). Utilizing a **Helium-Supercharged Hybrid Engine** and a **Slim-120 Carbon Fiber Airframe**, this vehicle represents the pinnacle of amateur aerospace engineering. This document serves as a technical proposal and business case for strategic partners.

---

> [!IMPORTANT]
> This dossier is supported by the **[ZEUS OLYMPUS BUILD MANUAL](ZeusOlympus_Build_Manual.md)**, which contains step-by-step manufacturing instructions, material data sheets, and mathematical proof of geometry.

---

## 2. Technical Specifications

### 2.1 Propulsion System (The Heart of Olympus)
*   **Engine Type**: Helium-Supercharged Hybrid (Paraffin SP-1a / N2O).
*   **Combustion Pressure ($P_c$ )**: 65.0 bar (Constant).
*   **Flame Temperature**: 3,150 K.
*   **Total Impulse**: 33,300 Ns (Class O).
*   **Burn Time**: 18.0 seconds.
*   **Fuel Grain Burn Time**: 18.0 seconds (per `zeus_olympus.json`).
*   **Specific Impulse ($I_{sp}$ )**: 242 s (avg).

### 2.2 Vehicle & Geometry
*   **Airframe Diameter**: 120 mm (Optimized L/D Ratio).
*   **Total Length**: 4.85 m.
*   **Nosecone**: Von Kármán (LD-Haack) / Aluminum-Tipped.
*   **Material**: Filamenteous Wound Carbon Fiber (T800).
*   **Structure Mass**: 14.8 kg.
*   **GLOW (Total Starting Mass)**: 28.9 kg.

---

## 3. High-Fidelity Simulation Results

![Mission Profile](olympus_sim_result.png)

*   **Apogee**: 30,120 m.
*   **Max Velocity**: 930 m/s (Mach 2.74).
*   **Max Acceleration**: 8.5 G.
*   **Transonic Transition**: T+2.1s.

---

## 4. Internal Assembly (BOM)

![Assembly X-Ray](tech_assembly.png)

| Part ID | Component | Material | Mass (kg) |
| :--- | :--- | :--- | :--- |
| **P1** | Nosecone / Avionics Sled | Carbon/Titanium | 1.10 |
| **P2** | Helium Supercharger | Carbon Vessel | 0.85 |
| **P3** | N2O Oxidizer Tank | COPV (Carbon Overwrap) | 4.20 |
| **P4** | Valve & Injector Block | Stainless 316 | 0.45 |
| **P5** | Hybrid Motor Case | Carbon Fiber | 2.50 |
| **P6** | Graphite Nozzle / Inconel | Graphite / Inconel 718 | 0.95 |
| **FUEL** | Paraffin + Oxidizer | SP-1a / Nitrous | 14.10 |

---

## 5. Strategic Business Plan

### 5.1 Project Timeline
```mermaid
gantt
    title ZEUS OLYMPUS Development Roadmap
    dateFormat  YYYY-MM-DD
    section Design
    Aero & Structural Design      :a1, 2026-05-01, 30d
    section R&D Testing
    Helium Feed System Bench Test :2026-06-01, 15d
    Full-Scale Static Fire 1      :2026-06-20, 10d
    section Build
    Airframe Lamination           :2026-07-10, 20d
    Final Assembly                :2026-08-01, 15d
    section Mission
    Launch Campaign (30km Target) :2026-09-15, 5d
```

### 5.2 ROI for Sponsors
*   **Brand Visibility**: Near-Space branding (30km visuals) for high-tech industrial partners.
*   **Tech Verification**: Proof-of-concept for ultra-lightweight carbon structures and pressure systems.
*   **Media Impact**: First student rocket of this class in the region to cross the 30km threshold.

---

## 6. Physics Basis (Laws of Olympus)
The vehicle's performance is governed by the **Tsiolkovsky Rocket Equation** and **RK4 Integration**:

$$\Delta v = I_{sp} \cdot g_0 \cdot \ln\left(\frac{m_{initial}}{m_{final}}\right)$$

### 6.1 Regression Rate & Burn Duration
For engineering verification of the **18.0s burn time**, we utilize the coupled regression model:
$$\dot{r} = a \cdot G_{ox}^n$$

Using paraffin constants ($a=9.39 \cdot 10^{-5}, n=0.5$) and the regulated flow profile from `config/engine_profiles/zeus_olympus.json`, the 2.7 kg fuel grain regresses through a 22.5 mm web. The steady-state combustion is maintained by the Helium supercharger, ensuring a constant $G_{ox}$ throughout the flight phase.

At 30,000 m, the atmospheric pressure is less than 1% of sea level ($< 1200 \text{ Pa}$), requiring a high expansion ratio nozzle ($\epsilon \approx 20$) to prevent flow over-expansion and losses.

---

## 7. Apogee Mission Preview

![Apogee Mission](apogee_view.png)

---

## 8. Manufacturing & Logistics
For detailed production steps, including the Carbon fiber layup schedule and Helium pressure-loop assembly, refer to the technical supplement:
**[ZEUS OLYMPUS PRODUCTION MANUAL](ZeusOlympus_Build_Manual.md)**

---

### Contact / Partnership
**KN ZORZA — Rocket Engineering Team**
*Technical Lead: Krzysztof & Antigravity AI*
