"""
ORZEŁ 7 — TRADE STUDY: Achieving O/F = 6.0
KN ZORZA  |  ZEUS Engineering Platform

With n=0.5 cylindrical port, the O/F ratio follows:
  O/F = sqrt(mdot_ox) / (rho * 2*sqrt(pi) * L * a)

This means O/F depends ONLY on:
  1. mdot_ox  (oxidizer mass flow rate)
  2. L        (grain length)
  3. a        (regression coefficient — material property, fixed)

Changing port diameter does NOT change O/F with n=0.5!
"""

import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# Add parent for importing the main analysis
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orzel7_thermodynamics import (
    simulate, nozzle_angles, exit_mach, thermo_from_of,
    apply_style, C, PRESET,
    RHO_FUEL, GRAIN_L, REG_A, REG_N, R_OUTER, R_INNER_0,
    A_THROAT, FUEL_MASS, D_THROAT, EPS
)

OUT = os.path.dirname(os.path.abspath(__file__))
apply_style()

# ═══════════════════════════════════════════════════════════════
#  ANALYTIC DERIVATION  (n = 0.5, cylindrical port)
# ═══════════════════════════════════════════════════════════════

# Coefficient C = rho * 2*sqrt(pi) * a
COEFF = RHO_FUEL * 2 * np.sqrt(np.pi) * REG_A
# mdot_fuel = COEFF * L * sqrt(mdot_ox)
# O/F = mdot_ox / mdot_fuel = sqrt(mdot_ox) / (COEFF * L)

print("=" * 62)
print("  ORZEŁ 7 — TRADE STUDY: O/F = 6.0 TARGET")
print("  Fundamental relation:  O/F = sqrt(mdot_ox) / (C × L)")
print(f"  where C = rho × 2√π × a = {COEFF:.6f}  [1/(m·√(kg/s))]")
print("=" * 62)

# ── Current baseline ──
mdot_ox_baseline = 0.15
of_baseline = np.sqrt(mdot_ox_baseline) / (COEFF * GRAIN_L)
print(f"\n  BASELINE:")
print(f"  L = {GRAIN_L*1000:.0f} mm, ṁ_ox = {mdot_ox_baseline*1000:.0f} g/s")
print(f"  → O/F = {of_baseline:.2f}")

TARGET_OF = 6.0

# ═══════════════════════════════════════════════════════════════
#  OPTION A:  Shorten grain (keep mdot_ox = 0.15 kg/s)
# ═══════════════════════════════════════════════════════════════

L_optA = np.sqrt(mdot_ox_baseline) / (COEFF * TARGET_OF)
fuel_mass_A = RHO_FUEL * np.pi * (R_OUTER**2 - R_INNER_0**2) * L_optA

print(f"\n{'─'*62}")
print(f"  OPCJA A:  Skrócenie pręta paliwowego")
print(f"{'─'*62}")
print(f"  L_new = {L_optA*1000:.1f} mm  (z {GRAIN_L*1000:.0f} mm)")
print(f"  ṁ_ox  = {mdot_ox_baseline*1000:.0f} g/s  (bez zmian)")
print(f"  Masa paliwa = {fuel_mass_A*1000:.1f} g  (z {FUEL_MASS*1000:.1f} g)")
print(f"  Dysza ø gardziel = {D_THROAT*1000:.0f} mm  (bez zmian)")

# ── OPTION B:  Increase mdot_ox + enlarge throat to keep Pc=20 bar ──

mdot_ox_B = (TARGET_OF * COEFF * GRAIN_L)**2
mdot_fuel_B = COEFF * GRAIN_L * np.sqrt(mdot_ox_B)
mdot_total_B = mdot_ox_B + mdot_fuel_B
Tc_B, cstar_B, gamma_B = thermo_from_of(TARGET_OF)
Pc_target = 20e5  # 20 bar target
A_throat_B = mdot_total_B * cstar_B / Pc_target
D_throat_B = np.sqrt(4 * A_throat_B / np.pi)

print(f"\n{'─'*62}")
print(f"  OPCJA B:  Zwiększenie ṁ_ox + powiększenie gardzieli")
print(f"{'─'*62}")
print(f"  L      = {GRAIN_L*1000:.0f} mm  (bez zmian)")
print(f"  ṁ_ox   = {mdot_ox_B*1000:.0f} g/s  (z {mdot_ox_baseline*1000:.0f} g/s)")
print(f"  Dysza ø gardziel = {D_throat_B*1000:.1f} mm  (z {D_THROAT*1000:.0f} mm)")
print(f"  Cel Pc = {Pc_target/1e5:.0f} bar")
print(f"  Masa paliwa = {FUEL_MASS*1000:.1f} g  (bez zmian, cały pręt)")

# ── OPTION C:  Compromise — adjust both L and mdot_ox ──

# Let's find L and mdot_ox such that:
# 1. O/F = 6
# 2. Pc stays at ~20-25 bar (with current throat)
# From Pc = (mdot_ox + mdot_fuel) * c* / A_throat
# mdot_fuel = mdot_ox / OF
# mdot_total = mdot_ox * (1 + 1/OF)
# Pc = mdot_ox * (1 + 1/OF) * c* / A_throat
# For Pc = 25 bar:
Pc_target_C = 25e5
mdot_ox_C = Pc_target_C * A_THROAT / (cstar_B * (1 + 1/TARGET_OF))
L_optC = np.sqrt(mdot_ox_C) / (COEFF * TARGET_OF)
fuel_mass_C = RHO_FUEL * np.pi * (R_OUTER**2 - R_INNER_0**2) * L_optC
mdot_fuel_C = mdot_ox_C / TARGET_OF

print(f"\n{'─'*62}")
print(f"  OPCJA C:  KOMPROMIS — krótszy pręt + wyższy ṁ_ox")
print(f"            (zachowuje gardziel ø{D_THROAT*1000:.0f} mm, Pc ≈ 25 bar)")
print(f"{'─'*62}")
print(f"  L_new  = {L_optC*1000:.1f} mm")
print(f"  ṁ_ox   = {mdot_ox_C*1000:.1f} g/s")
print(f"  Masa paliwa = {fuel_mass_C*1000:.1f} g")
print(f"  Dysza ø gardziel = {D_THROAT*1000:.0f} mm  (bez zmian)")

# ═══════════════════════════════════════════════════════════════
#  SIMULATE ALL OPTIONS
# ═══════════════════════════════════════════════════════════════

print(f"\n{'═'*62}")
print(f"  RUNNING SIMULATIONS...")
print(f"{'═'*62}")

# --- Baseline ---
R_base = simulate(mdot_ox=0.15)

# --- Option A: shorter grain ---
# Temporarily patch grain length
import orzel7_thermodynamics as ot
_orig_L = ot.GRAIN_L
_orig_FUEL = ot.FUEL_MASS

ot.GRAIN_L = L_optA
ot.FUEL_MASS = fuel_mass_A
R_A = simulate(mdot_ox=mdot_ox_baseline)
ot.GRAIN_L = _orig_L
ot.FUEL_MASS = _orig_FUEL

# --- Option C: compromise ---
# Need to also set throat for option B, but for C we keep original throat
ot.GRAIN_L = L_optC
ot.FUEL_MASS = fuel_mass_C
R_C = simulate(mdot_ox=mdot_ox_C)
ot.GRAIN_L = _orig_L
ot.FUEL_MASS = _orig_FUEL

# ═══════════════════════════════════════════════════════════════
#  COMPARISON TABLE
# ═══════════════════════════════════════════════════════════════

configs = [
    ("BASELINE (current)", R_base, GRAIN_L, mdot_ox_baseline, D_THROAT),
    ("OPCJA A (L=128mm)", R_A, L_optA, mdot_ox_baseline, D_THROAT),
    (f"OPCJA C (L={L_optC*1000:.0f}mm,ṁ↑)", R_C, L_optC, mdot_ox_C, D_THROAT),
]

print(f"\n{'─'*80}")
print(f"{'Config':<26} {'O/F':>5} {'Pc bar':>7} {'Tc K':>6} {'F N':>6} {'Isp s':>6} {'I Ns':>7} {'t s':>5}")
print(f"{'─'*80}")
for name, R, L, mox, dt in configs:
    print(f"  {name:<24} {R['mean_of']:5.2f} {R['mean_Pc']:7.1f} {R['mean_Tc']:6.0f} "
          f"{R['mean_thrust']:6.1f} {R['mean_Isp']:6.1f} {R['total_impulse']:7.1f} {R['burn_time']:5.2f}")
print(f"{'─'*80}")

print(f"\n  OPCJA B wymaga gardzieli ø{D_throat_B*1000:.1f} mm i ṁ_ox = {mdot_ox_B*1000:.0f} g/s")
print(f"  (nie symulowana — wymaga znacznej modyfikacji geometrii dyszy)")

# ═══════════════════════════════════════════════════════════════
#  COMPARISON PLOTS
# ═══════════════════════════════════════════════════════════════

# --- Figure: O/F Sensitivity Map ---
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('ORZEŁ 7 — TRADE STUDY:  O/F = 6.0 TARGET',
             fontsize=14, fontweight='bold', color=C['cyan'])

# (0,0) — O/F vs Grain Length (at various mdot_ox)
ax = axes[0, 0]
L_range = np.linspace(0.05, 0.30, 200)
for mox, col, lbl in [(0.10, C['muted'], '100'), (0.15, C['cyan'], '150 (base)'),
                       (0.20, C['green'], '200'), (0.30, C['orange'], '300')]:
    of_vals = np.sqrt(mox) / (COEFF * L_range)
    ax.plot(L_range * 1000, of_vals, color=col, label=f'ṁ_ox={lbl} g/s')

ax.axhline(TARGET_OF, color=C['red'], ls='--', lw=1.5, alpha=0.7, label='TARGET O/F=6')
ax.axhline(of_baseline, color=C['muted'], ls=':', lw=1, alpha=0.5, label=f'Current O/F={of_baseline:.1f}')
ax.axvline(GRAIN_L * 1000, color=C['muted'], ls=':', lw=1, alpha=0.5)
ax.axvline(L_optA * 1000, color=C['green'], ls='--', lw=1.5, alpha=0.7)

ax.set_xlabel('Długość pręta L [mm]')
ax.set_ylabel('O/F')
ax.set_title('O/F vs Długość pręta', fontsize=10, color=C['muted'])
ax.set_ylim(0, 12)
ax.legend(fontsize=8)
ax.grid(True)

# (0,1) — thrust comparison
ax = axes[0, 1]
ax.plot(R_base['t'], R_base['thrust'], color=C['muted'], label=f'Baseline (O/F={R_base["mean_of"]:.1f})')
ax.plot(R_A['t'], R_A['thrust'], color=C['green'], label=f'Opcja A (O/F={R_A["mean_of"]:.1f})')
ax.plot(R_C['t'], R_C['thrust'], color=C['orange'], label=f'Opcja C (O/F={R_C["mean_of"]:.1f})')
ax.set_xlabel('Czas [s]')
ax.set_ylabel('Ciąg [N]')
ax.set_title('Porównanie ciągu', fontsize=10, color=C['muted'])
ax.legend(fontsize=8)
ax.grid(True)
ax.set_ylim(bottom=0)

# (1,0) — Pc comparison
ax = axes[1, 0]
ax.plot(R_base['t'], R_base['Pc'], color=C['muted'], label=f'Baseline')
ax.plot(R_A['t'], R_A['Pc'], color=C['green'], label=f'Opcja A')
ax.plot(R_C['t'], R_C['Pc'], color=C['orange'], label=f'Opcja C')
ax.set_xlabel('Czas [s]')
ax.set_ylabel('Pc [bar]')
ax.set_title('Porównanie ciśnienia komory', fontsize=10, color=C['muted'])
ax.legend(fontsize=8)
ax.grid(True)
ax.set_ylim(bottom=0)

# (1,1) — Tc comparison
ax = axes[1, 1]
ax.plot(R_base['t'], R_base['Tc'], color=C['muted'], label=f'Baseline (Tc≈{R_base["mean_Tc"]:.0f}K)')
ax.plot(R_A['t'], R_A['Tc'], color=C['green'], label=f'Opcja A (Tc≈{R_A["mean_Tc"]:.0f}K)')
ax.plot(R_C['t'], R_C['Tc'], color=C['orange'], label=f'Opcja C (Tc≈{R_C["mean_Tc"]:.0f}K)')
ax.set_xlabel('Czas [s]')
ax.set_ylabel('Tc [K]')
ax.set_title('Porównanie temperatury komory', fontsize=10, color=C['muted'])
ax.legend(fontsize=8)
ax.grid(True)

fig.tight_layout()
fig.savefig(os.path.join(OUT, 'orzel7_of6_tradeStudy.png'), dpi=200)
print(f"\n✓ Plot → orzel7_of6_tradeStudy.png")

# --- Figure 2: Design Space Map ---
fig2, ax2 = plt.subplots(figsize=(12, 7))
fig2.suptitle('ORZEŁ 7 — DESIGN SPACE:  L × ṁ_ox → O/F',
              fontsize=14, fontweight='bold', color=C['cyan'])

L_map = np.linspace(0.05, 0.30, 300)
mox_map = np.linspace(0.05, 0.60, 300)
LL, MM = np.meshgrid(L_map, mox_map)
OF_map = np.sqrt(MM) / (COEFF * LL)

levels = [1, 2, 3, 4, 5, 6, 7, 8, 10, 12]
cs = ax2.contourf(LL*1000, MM*1000, OF_map, levels=levels, cmap='inferno', alpha=0.7)
cl = ax2.contour(LL*1000, MM*1000, OF_map, levels=[6.0], colors=[C['green']], linewidths=3)
ax2.clabel(cl, fmt='O/F=%.0f', fontsize=11, colors=[C['green']])

# Mark configurations
ax2.plot(GRAIN_L*1000, mdot_ox_baseline*1000, 'o', color=C['cyan'], ms=12, zorder=5)
ax2.annotate('BASELINE', (GRAIN_L*1000, mdot_ox_baseline*1000),
             xytext=(15, 10), textcoords='offset points', fontsize=10, color=C['cyan'],
             fontweight='bold')

ax2.plot(L_optA*1000, mdot_ox_baseline*1000, 's', color=C['green'], ms=12, zorder=5)
ax2.annotate('OPCJA A', (L_optA*1000, mdot_ox_baseline*1000),
             xytext=(15, 10), textcoords='offset points', fontsize=10, color=C['green'],
             fontweight='bold')

ax2.plot(L_optC*1000, mdot_ox_C*1000, 'D', color=C['orange'], ms=12, zorder=5)
ax2.annotate('OPCJA C', (L_optC*1000, mdot_ox_C*1000),
             xytext=(15, -15), textcoords='offset points', fontsize=10, color=C['orange'],
             fontweight='bold')

cbar = fig2.colorbar(cs, ax=ax2, label='O/F ratio')
ax2.set_xlabel('Długość pręta L [mm]')
ax2.set_ylabel('ṁ_ox [g/s]')
ax2.grid(True, alpha=0.2)

fig2.tight_layout()
fig2.savefig(os.path.join(OUT, 'orzel7_design_space.png'), dpi=200)
print(f"✓ Plot → orzel7_design_space.png")

print(f"\n{'═'*62}")
print(f"  REKOMENDACJA:")
print(f"  Opcja A — skrócić pręt do L = {L_optA*1000:.0f} mm")
print(f"  Najprostsza zmiana, bez modyfikacji dyszy i zasilania.")
print(f"{'═'*62}")
