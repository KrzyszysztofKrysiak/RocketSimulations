# Walkthrough: Orzeł 7 Steel Optimization

We have successfully optimized the Orzeł 7 hybrid motor for a **steel chamber** with a **home-made thermal liner**. By leveraging the higher pressure capacity of steel, we achieved a massive performance boost.

## 1. Summary of Changes

### [Rocket Simulations]

- **New Optimization Script**: Developed [orzel7_steel_optimize.py](file:///c:/Users/Krzysztof/..gemini/antigravity/scratch/RocketSimulations/reports/orzel7_steel_optimize.py) to sweep oxidizer flow and length.
- **Refactored Core Logic**: Updated [orzel7_thermodynamics.py](file:///c:/Users/Krzysztof/.gemini/antigravity/scratch/RocketSimulations/reports/orzel7_thermodynamics.py) to allow parametric simulations (overriding fuel OD and length).

## 2. Results: Baseline vs. Optimized

| Parameter | Baseline (Aluminum) | Optimized (Steel + Liner) | Change |
| :--- | :--- | :--- | :--- |
| **Chamber Wall** | 2.0 mm Alu | **2.5 mm Steel** | + Strength |
| **Liner** | None | **2.0 mm Cardboard/Epoxy** | Required |
| **Oxidizer Flow** | 150 g/s | **434 g/s** | +189% |
| **Grain Length** | 250 mm | **250 mm** | No change |
| **Peak Pressure** | ~19 bar | **58.8 bar** | **Peak Efficiency** |
| **Total Impulse** | **3649 N·s** | **6202 N·s** | **+70%** |
| **Burn Time** | 10.8 s | **5.5 s** | High power |

## 3. Visualization

### Optimization Map
The map shows the trade-off between flow rate and length. The optimal point sits exactly on the **60 bar safety limit** to extract maximum energy.

![Optimization Map](file:///c:/Users/Krzysztof/.gemini/antigravity/scratch/RocketSimulations/reports/orzel7_steel_optimization_map.png)

### Performance Comparison
The steel configuration (orange/cyan) provides significantly higher thrust, yielding a much larger area under the curve ($I_{tot}$).

![Performance Comparison](file:///c:/Users/Krzysztof/.gemini/antigravity/scratch/RocketSimulations/reports/orzel7_steel_comparison.png)

## 4. Liner Recommendation: "The Cardboard-Epoxy Shield"

Since we are using "domowe" (home-made) materials:
1.  **Mandrel**: Use a pipe/rod slightly larger than your fuel grain (e.g., ø51mm).
2.  **Layers**: Wrap 2-3 layers of kraft paper or thin cardboard.
3.  **Resin**: Use standard 2-component epoxy (e.g., Epidian).
4.  **Curing**: Ensure it is fully cured before casting paraffin.
5.  **Assembly**: The liner must fit **very tightly** inside the steel tube. Any gap will allow hot gases to bypass and melt the steel.

> [!CAUTION]
> At 60 bar, the force on the nozzle and bulkheads is high (over 600 kgf). Ensure your mechanical fasteners (bolts/pins) are rated for this load.
