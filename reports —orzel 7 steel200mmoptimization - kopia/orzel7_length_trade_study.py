"""
ORZEŁ 7 — LENGTH TRADE STUDY: L=200 vs 250 vs 350
KN ZORZA  |  ZEUS Engineering Platform

Comparing efficiency (Isp) and Proportional Mass.
"""

import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# Add current dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orzel7_thermodynamics import simulate, apply_style, C, GRAIN_OD, GRAIN_ID, GRAIN_L, MDOT_OX

# Configuration
LINER_T   = 2.0e-3
R_OUTER_STEEL = (GRAIN_OD - 2*LINER_T) / 2
P_LIMIT   = 60.0

def find_max_mox_for_L(L, p_limit=P_LIMIT):
    """Finds the maximum mdot_ox that keeps peak Pc under p_limit for a given L."""
    mox_test = np.linspace(0.1, 0.8, 40)
    best_mox = 0.1
    best_res = None
    
    for m in mox_test:
        res = simulate(mdot_ox=m, grain_l=L, r_outer=R_OUTER_STEEL, r_inner_0=GRAIN_ID/2, dt=0.01)
        if np.max(res['Pc']) <= p_limit:
            best_mox = m
            best_res = res
        else:
            break
    return best_mox, best_res

OUT = os.path.dirname(os.path.abspath(__file__))
apply_style()

print("Analyzing length options...")
lengths = [0.20, 0.25, 0.35]
results = []

for L in lengths:
    mox, res = find_max_mox_for_L(L)
    m_prop = res['fuel_consumed'] + res['ox_consumed']
    results.append({
        'L': L,
        'mdot_ox': mox,
        'Itot': res['total_impulse'],
        'm_prop': m_prop,
        'mean_Isp': res['mean_Isp'],
        'mean_of': res['mean_of'],
        'burn_time': res['burn_time'],
        'Pc_max': np.max(res['Pc'])
    })

print("\n" + "="*85)
print(f"{'L [mm]':<8} {'mdot [g/s]':<12} {'OF':<6} {'Pc [bar]':<8} {'Isp [s]':<8} {'Itot [Ns]':<10} {'Mprop [kg]':<10} {'t [s]':<6}")
print("-" * 85)
for r in results:
    print(f"{r['L']*1000:<8.0f} {r['mdot_ox']*1000:<12.1f} {r['mean_of']:<6.2f} {r['Pc_max']:<8.1f} {r['mean_Isp']:<8.1f} {r['Itot']:<10.1f} {r['m_prop']:<10.3f} {r['burn_time']:<6.2f}")
print("="*85)

# Plotting
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
fig.suptitle('ORZEŁ 7 — TRADE STUDY: EFFICIENCY vs LENGTH', fontsize=14, fontweight='bold', color=C['cyan'])

ls = [r['L']*1000 for r in results]
itots = [r['Itot'] for r in results]
isps = [r['mean_Isp'] for r in results]
mprops = [r['m_prop'] for r in results]

ax1.bar(ls, itots, color=C['cyan'], alpha=0.7, width=30)
ax1.set_ylabel('Total Impulse [N·s]', color=C['cyan'])
ax1.set_xlabel('Length L [mm]')
ax1.set_xticks(ls)
ax1.grid(True, alpha=0.3)

ax1b = ax1.twinx()
ax1b.plot(ls, isps, 'o-', color=C['yellow'], linewidth=3, markersize=10, label='Isp')
ax1b.set_ylabel('Mean Isp [s]', color=C['yellow'])
ax1b.set_ylim(150, 220)
ax1b.legend(loc='upper left')

ax2.bar(ls, mprops, color=C['orange'], alpha=0.7, width=30)
ax2.set_ylabel('Propellant Mass [kg]', color=C['orange'])
ax2.set_xlabel('Length L [mm]')
ax2.set_xticks(ls)
ax2.grid(True, alpha=0.3)

# Add efficiency metric: Itot / Mprop
eff = [i/m for i, m in zip(itots, mprops)]
ax2b = ax2.twinx()
ax2b.plot(ls, eff, 's-', color=C['green'], linewidth=3, markersize=10, label='Itot / Mprop')
ax2b.set_ylabel('Total Impulse / Propellant Mass [N·s/kg]', color=C['green'])
ax2b.legend(loc='upper left')

fig.tight_layout()
fig.savefig(os.path.join(OUT, 'orzel7_length_trade_study.png'), dpi=200)
print(f"\nDone: Plot saved -> orzel7_length_trade_study.png")
