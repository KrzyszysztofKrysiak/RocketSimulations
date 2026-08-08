"""
ORZEŁ 7 — FINAL HIGH-RES SIMULATION (L=200)
KN ZORZA  |  ZEUS Engineering Platform
"""

import numpy as np
import matplotlib.pyplot as plt
import os
import sys
import json

# Add current dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orzel7_thermodynamics import simulate, apply_style, C, GRAIN_OD, GRAIN_ID, GRAIN_L, MDOT_OX, nozzle_angles, exit_mach, thermo_from_of

# Configuration (L-200 Steel Optimized)
L_OPT     = 0.200
M_OX_OPT  = 0.441
LINER_T   = 2.0e-3
R_OUTER_S = (GRAIN_OD - 2*LINER_T) / 2
R_INNER_0 = GRAIN_ID / 2

# High-res sim
apply_style()
res = simulate(mdot_ox=M_OX_OPT, grain_l=L_OPT, r_outer=R_OUTER_S, r_inner_0=R_INNER_0, dt=0.0001)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ORZEL7_FINAL_REPORT_STEEL_L200")
if not os.path.exists(OUT): os.makedirs(OUT)

# Save charts
# Chart 1: Thrust & Pressure
fig1, ax1 = plt.subplots(figsize=(12, 6))
ax1.plot(res['t'], res['thrust'], color=C['cyan'], lw=3, label='Thrust [N]')
ax1.fill_between(res['t'], 0, res['thrust'], color=C['cyan'], alpha=0.1)
ax1.set_ylabel('Ciąg [N]', color=C['cyan'], fontweight='bold')
ax1.set_xlabel('Czas [s]')
ax1.set_title('ORZEŁ 7 (L-200 Steel) — Charakterystyka pracy', fontsize=12, fontweight='bold', color=C['cyan'])

ax2 = ax1.twinx()
ax2.plot(res['t'], res['Pc'], color=C['orange'], lw=2, ls='--', label='Pc [bar]')
ax2.axhline(60, color=C['red'], ls=':', label='LIMIT 60 bar')
ax2.set_ylabel('Ciśnienie Pc [bar]', color=C['orange'], fontweight='bold')
ax2.legend(loc='lower center')
ax1.legend(loc='upper right')
ax1.grid(True, alpha=0.3)
fig1.tight_layout()
fig1.savefig(os.path.join(OUT, 'final_performance.png'), dpi=280)

# Chart 2: Regression & OF
fig2, ax1 = plt.subplots(figsize=(12, 6))
ax1.plot(res['t'], res['r_port'], color=C['green'], label='Promień portu [mm]')
ax1.set_ylabel('Promień portu [mm]', color=C['green'], fontweight='bold')
ax1.set_xlabel('Czas [s]')
ax1.set_title('Regresja ziarna i stosunek O/F', fontsize=12, color=C['green'])

ax2 = ax1.twinx()
ax2.plot(res['t'], res['of'], color=C['yellow'], lw=2.5, label='O/F (N2O/Parafina)')
ax2.axhline(6.5, color=C['green'], ls=':', label='Optimum O/F=6.5')
ax2.set_ylabel('O/F', color=C['yellow'], fontweight='bold')
ax2.legend(loc='lower center')
ax1.legend(loc='upper right')
ax1.grid(True)
fig2.tight_layout()
fig2.savefig(os.path.join(OUT, 'final_regression.png'), dpi=280)

# Final stats summary JSON for easy report reading
stats = {
    'burn_time': float(res['burn_time']),
    'total_impulse': float(res['total_impulse']),
    'mean_isp': float(res['mean_Isp']),
    'mean_of': float(res['mean_of']),
    'mean_pc': float(res['mean_Pc']),
    'max_pc': float(np.max(res['Pc'])),
    'mean_thrust': float(res['mean_thrust']),
    'max_thrust': float(np.max(res['thrust'])),
    'm_prop_total': float(res['fuel_consumed'] + res['ox_consumed']),
    'm_fuel_consumed': float(res['fuel_consumed']),
    'm_ox_consumed': float(res['ox_consumed'])
}
with open(os.path.join(OUT, 'final_stats.json'), 'w') as f:
    json.dump(stats, f, indent=4)

print(f"Final high-res run done. Files saved to {OUT}")
