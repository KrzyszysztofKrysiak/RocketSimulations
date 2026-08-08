"""
ORZEŁ 7 — STEEL CHAMBER OPTIMIZATION
KN ZORZA  |  ZEUS Engineering Platform

Goal: Maximize Total Impulse (Itot)
Constraints:
  - Fixed Throat: 13 mm
  - Fixed Chamber OD: 54.5 mm
  - Steel Shell: 2.5 mm thickness
  - Liner (Liner): 2.0 mm thickness (Cardboard/Epoxy)
  - Safety P_limit: 60 bar

Variables to sweep:
  - mdot_ox (oxidizer flow): 0.15 - 0.40 kg/s
  - L (grain length): 0.10 - 0.25 m
"""

import numpy as np
import matplotlib.pyplot as plt
import os
import sys
from tqdm import tqdm

# Add current dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orzel7_thermodynamics import simulate, apply_style, C, GRAIN_OD, GRAIN_ID, GRAIN_L, MDOT_OX

# ═══════════════════════════════════════════════════════════════
#  STEEL CONFIGURATION
# ═══════════════════════════════════════════════════════════════

WALL_T    = 2.5e-3   # Steel wall
LINER_T   = 2.0e-3   # Home-made liner
R_OUTER_STEEL = (GRAIN_OD - 2*LINER_T) / 2  # New fuel outer radius
P_LIMIT   = 60.0     # bar

OUT = os.path.dirname(os.path.abspath(__file__))
apply_style()

# ═══════════════════════════════════════════════════════════════
#  OPTIMIZATION SWEEP
# ═══════════════════════════════════════════════════════════════

mox_range = np.linspace(0.15, 0.75, 25)
L_range   = np.linspace(0.10, 0.50, 25)

results = []

print(f"Running sweep: {len(mox_range)} x {len(L_range)} = {len(mox_range)*len(L_range)} simulations...")

for mox in tqdm(mox_range):
    for L in L_range:
        res = simulate(mdot_ox=mox, grain_l=L, r_outer=R_OUTER_STEEL, r_inner_0=GRAIN_ID/2, dt=0.01)
        
        # Penalize if pressure exceeds limit
        peak_pc = np.max(res['Pc'])
        valid = peak_pc <= P_LIMIT
        
        results.append({
            'mdot_ox': mox,
            'L': L,
            'Itot': res['total_impulse'],
            'Pc_max': peak_pc,
            'mean_of': res['mean_of'],
            'burn_time': res['burn_time'],
            'valid': valid
        })

# ═══════════════════════════════════════════════════════════════
#  FIND OPTIMUM
# ═══════════════════════════════════════════════════════════════

valid_results = [r for r in results if r['valid']]
if not valid_results:
    print("WARNING: No valid results found within pressure limit! Using fallback.")
    best = max(results, key=lambda x: x['Itot'])
else:
    best = max(valid_results, key=lambda x: x['Itot'])

print("\n" + "="*60)
print("  OPTIMAL CONFIGURATION (STEEL + LINER)")
print("="*60)
print(f"  mdot_ox:      {best['mdot_ox']*1000:.1f} g/s")
print(f"  Length L:     {best['L']*1000:.1f} mm")
print(f"  Total Impulse: {best['Itot']:.1f} N·s")
print(f"  Peak Pc:      {best['Pc_max']:.1f} bar")
print(f"  Mean O/F:     {best['mean_of']:.2f}")
print(f"  Burn time:    {best['burn_time']:.2f} s")
print("="*60)

# ═══════════════════════════════════════════════════════════════
#  PLOTTING
# ═══════════════════════════════════════════════════════════════

# Create mesh for contour plot
MOX_mesh, L_mesh = np.meshgrid(mox_range, L_range)
ITOT_mesh = np.zeros_like(MOX_mesh)
PC_mesh = np.zeros_like(MOX_mesh)

for r in results:
    i = np.where(mox_range == r['mdot_ox'])[0][0]
    j = np.where(L_range == r['L'])[0][0]
    ITOT_mesh[j, i] = r['Itot']
    PC_mesh[j, i] = r['Pc_max']

fig, ax = plt.subplots(figsize=(12, 8))
fig.suptitle('ORZEŁ 7 — OPTYMALIZACJA IMPULSU (ITOT)\nSTAL 2.5mm + LINER 2mm', 
             fontsize=14, fontweight='bold', color=C['cyan'])

# Contours
levels = np.linspace(np.min(ITOT_mesh), np.max(ITOT_mesh), 20)
cp = ax.contourf(MOX_mesh*1000, L_mesh*1000, ITOT_mesh, levels=levels, cmap='magma', alpha=0.8)
fig.colorbar(cp, label='Impuls Całkowity [N·s]')

# Pressure lines
pc_levels = [40, 50, 60, 70, 80]
cs = ax.contour(MOX_mesh*1000, L_mesh*1000, PC_mesh, levels=pc_levels, colors='white', linewidths=0.8, linestyles='--')
ax.clabel(cs, fmt='Pc=%.0f bar', fontsize=9)

# Max Pressure Limit Line (Red)
climit = ax.contour(MOX_mesh*1000, L_mesh*1000, PC_mesh, levels=[P_LIMIT], colors=C['red'], linewidths=2.5)
ax.clabel(climit, fmt='LIMIT 60 BAR', fontsize=10, colors=C['red'])

# Mark Best
ax.plot(best['mdot_ox']*1000, best['L']*1000, 'o', color=C['green'], ms=12, label='OPTIMUM')
ax.annotate(f"MAX Itot: {best['Itot']:.0f} Ns\nL={best['L']*1000:.0f}mm\nmo={best['mdot_ox']*1000:.0f}g/s",
            xy=(best['mdot_ox']*1000, best['L']*1000), xytext=(15, 15), textcoords='offset points',
            color=C['green'], fontweight='bold', bbox=dict(boxstyle='round,pad=0.5', fc=C['panel'], ec=C['green'], alpha=0.8))

ax.set_xlabel('Wydatek utleniacza ṁ_ox [g/s]')
ax.set_ylabel('Długość pręta L [mm]')
ax.legend(loc='lower right')
ax.grid(True, alpha=0.2)

fig.tight_layout()
fig.savefig(os.path.join(OUT, 'orzel7_steel_optimization_map.png'), dpi=200)
print(f"Done: Plot saved -> orzel7_steel_optimization_map.png")

# --- Detailed comparison simulation ---
# Baseline (with global constants)
R_base = simulate() # Default configuration

# Optimized
R_opt = simulate(mdot_ox=best['mdot_ox'], grain_l=best['L'], r_outer=R_OUTER_STEEL, r_inner_0=GRAIN_ID/2)

fig2, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=False)

# Thrust comparison
ax1.plot(R_base['t'], R_base['thrust'], color=C['muted'], ls='--', label='Baseline (Alu, L=250, ṁ=150)')
ax1.plot(R_opt['t'], R_opt['thrust'], color=C['cyan'], label=f'Optimized (Steel, L={best["L"]*1000:.0f}, ṁ={best["mdot_ox"]*1000:.0f})')
ax1.set_ylabel('Ciąg [N]')
ax1.set_title('Porównanie ciągu', fontsize=10, color=C['muted'])
ax1.legend()
ax1.grid(True)

# Pressure comparison
ax2.plot(R_base['t'], R_base['Pc'], color=C['muted'], ls='--', label='Baseline Pc')
ax2.plot(R_opt['t'], R_opt['Pc'], color=C['orange'], label='Optimized Pc')
ax2.axhline(P_LIMIT, color=C['red'], ls=':', label='Limit 60 bar')
ax2.set_xlabel('Czas [s]')
ax2.set_ylabel('Pc [bar]')
ax2.set_title('Porównanie ciśnienia w komorze', fontsize=10, color=C['muted'])
ax2.legend()
ax2.grid(True)

fig2.tight_layout()
fig2.savefig(os.path.join(OUT, 'orzel7_steel_comparison.png'), dpi=200)
print(f"Done: Plot saved -> orzel7_steel_comparison.png")
