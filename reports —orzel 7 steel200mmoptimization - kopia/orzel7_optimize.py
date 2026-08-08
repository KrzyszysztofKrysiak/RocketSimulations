"""
═══════════════════════════════════════════════════════════════════
 ORZEŁ 7 — GLOBAL OPTIMIZATION:  max Total Impulse
 KN ZORZA  |  ZEUS Engineering Platform

 Optymalizacja 2D:
   - zmienne: L (długość pręta) × ṁ_ox (wydatek utleniacza)
   - cel:     maksymalny Impuls całkowity [N·s]
   - constrainty:
       * Pc ≤ Pc_max (wytrzymałość stalowej rury ø54.5 mm, t=2.5 mm)
       * L  ≤ 250 mm (max długość komory bez przebudowy)
       * L  ≥ 50  mm (min sensowna długość pręta)
       * ṁ_ox ≤ ṁ_max (limit wtryskiwacza / zbiornika)

 Materiały komory:
   * Rura stalowa (S235 / St3S) — σ_yield = 235 MPa
   * Porównanie z aluminium 6061-T6 — σ_yield = 276 MPa

 Powłoki termiczne:
   * Wkładka grafitowa (ablacyjna)
   * Cienki ablator phenolic
   * Powłoka ceramiczna (ZrO2)
═══════════════════════════════════════════════════════════════════
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize_scalar, minimize
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orzel7_thermodynamics import (
    simulate as _sim_orig, nozzle_angles, thermo_from_of,
    apply_style, C as COLORS,
    RHO_FUEL, REG_A, REG_N, R_OUTER, R_INNER_0,
    A_THROAT, D_THROAT, EPS, P_ATM
)
import orzel7_thermodynamics as _ot

OUT = os.path.dirname(os.path.abspath(__file__))
apply_style()

# ═══════════════════════════════════════════════════════════════
#  1.  STRUCTURAL ANALYSIS — stalowa rura
# ═══════════════════════════════════════════════════════════════

CHAMBER_ID = 0.0545        # m — wewnętrzna średnica komory = OD pręta
T_WALL     = 0.0025        # m — grubość ścianki rury
CHAMBER_OD = CHAMBER_ID + 2 * T_WALL   # 0.059 m

# Materiały — naprężenie dopuszczalne (60% Rp0.2 — typowy SF=1.67 dla ciśnienia)
MAT = {
    'Stal S235 (St3S)':    dict(sigma_y=235e6, sigma_allow=235e6*0.60, rho=7850, T_max=550,  color=COLORS['cyan']),
    'Stal 304 SS':          dict(sigma_y=310e6, sigma_allow=310e6*0.60, rho=7900, T_max=800,  color=COLORS['green']),
    'Aluminium 6061-T6':   dict(sigma_y=276e6, sigma_allow=276e6*0.60, rho=2700, T_max=180,  color=COLORS['orange']),
}

print("=" * 66)
print("  ORZEŁ 7 — GLOBAL OPTIMIZATION + STRUCTURAL ANALYSIS")
print("=" * 66)
print(f"\n  Komora:  ø{CHAMBER_ID*1000:.1f} mm ID  |  t = {T_WALL*1000:.1f} mm  |  ø{CHAMBER_OD*1000:.1f} mm OD")
print(f"\n{'─'*66}")
print(f"  {'Materiał':<22}  {'σ_allow [MPa]':>13}  {'Pc_max [bar]':>12}  {'T_max [°C]':>10}")
print(f"{'─'*66}")

Pc_limits = {}
for name, props in MAT.items():
    # Thin-wall hoop stress: σ = Pc × r_i / t
    # → Pc_max = σ_allow × t / r_i
    r_i = CHAMBER_ID / 2
    Pc_max = props['sigma_allow'] * T_WALL / r_i
    Pc_limits[name] = Pc_max
    print(f"  {name:<22}  {props['sigma_allow']/1e6:>13.1f}  {Pc_max/1e5:>12.1f}  {props['T_max']:>10}°C")

print(f"{'─'*66}")

# Aktywny materiał
ACTIVE_MAT = 'Stal S235 (St3S)'
PC_MAX     = Pc_limits[ACTIVE_MAT]
T_WALL_MAX = MAT[ACTIVE_MAT]['T_max']

print(f"\n  >> Aktywny materiał: {ACTIVE_MAT}")
print(f"  >> Pc_max = {PC_MAX/1e5:.1f} bar  (SF = 1.67)")
print(f"  >> T_wall_max = {T_WALL_MAX}°C \n")

# ═══════════════════════════════════════════════════════════════
#  2.  SIMULATE FUNCTION  (wrapper with patch)
# ═══════════════════════════════════════════════════════════════

def sim(L_m, mdot_ox):
    """Run simulation with given grain length and oxidizer flow."""
    _orig_L    = _ot.GRAIN_L
    _orig_FUEL = _ot.FUEL_MASS
    _ot.GRAIN_L  = L_m
    _ot.FUEL_MASS = RHO_FUEL * np.pi * (R_OUTER**2 - R_INNER_0**2) * L_m
    R = _sim_orig(mdot_ox=mdot_ox, dt=0.001)   # coarser dt for speed
    _ot.GRAIN_L  = _orig_L
    _ot.FUEL_MASS = _orig_FUEL
    return R


# ═══════════════════════════════════════════════════════════════
#  3.  2D SWEEP — L × ṁ_ox →  Total Impulse (with Pc constraint)
# ═══════════════════════════════════════════════════════════════

L_vec   = np.linspace(0.060, 0.250, 20)     # 60–250 mm
MOX_vec = np.linspace(0.05,  0.60,  20)     # 50–600 g/s

print("  Siatka 2D: 20×20 = 400 symulacji...")

IMP_map   = np.zeros((len(MOX_vec), len(L_vec)))
PC_map    = np.zeros_like(IMP_map)
ISP_map   = np.zeros_like(IMP_map)
OF_map    = np.zeros_like(IMP_map)
F_map     = np.zeros_like(IMP_map)

for j, L in enumerate(L_vec):
    for i, mox in enumerate(MOX_vec):
        R = sim(L, mox)
        Pc_mean = R['mean_Pc'] * 1e5  # bar → Pa
        # Apply structural constraint: if Pc_max exceeded, zero impulse
        if Pc_mean > PC_MAX:
            IMP_map[i, j]  = np.nan
            PC_map[i, j]   = R['mean_Pc']
        else:
            IMP_map[i, j]  = R['total_impulse']
            PC_map[i, j]   = R['mean_Pc']
            ISP_map[i, j]  = R['mean_Isp']
            OF_map[i, j]   = R['mean_of']
            F_map[i, j]    = R['mean_thrust']

print("  Sweep zakończony.\n")

# ── Find global optimum ──
valid = ~np.isnan(IMP_map)
if valid.any():
    idx_flat = np.nanargmax(IMP_map)
    idx = np.unravel_index(idx_flat, IMP_map.shape)
    L_opt      = L_vec[idx[1]]
    mox_opt    = MOX_vec[idx[0]]
    imp_opt    = IMP_map[idx]
    isp_opt    = ISP_map[idx]
    of_opt     = OF_map[idx]
    f_opt      = F_map[idx]
    pc_opt     = PC_map[idx]

print(f"{'═'*66}")
print(f"  OPTIMUM (max Total Impulse, Pc ≤ {PC_MAX/1e5:.1f} bar)")
print(f"{'═'*66}")
print(f"  L_opt      = {L_opt*1000:.1f} mm")
print(f"  ṁ_ox_opt   = {mox_opt*1000:.1f} g/s")
print(f"  O/F_opt    = {of_opt:.2f}")
print(f"  Pc_opt     = {pc_opt:.1f} bar  (limit: {PC_MAX/1e5:.1f} bar)")
print(f"  Isp_opt    = {isp_opt:.1f} s")
print(f"  Thrust_opt = {f_opt:.1f} N")
print(f"  Impulse    = {imp_opt:.1f} N·s")

# ── Run full-resolution optimum simulation ──
R_opt = sim(L_opt, mox_opt)

# ── Baseline comparison ──
R_base = sim(0.250, 0.15)
print(f"\n{'─'*66}")
print(f"  PORÓWNANIE:")
print(f"  {'':22} {'BASELINE':>12} {'OPTIMUM':>12} {'ZMIANA':>8}")
print(f"{'─'*66}")
rows = [
    ("L pręta",       f"{0.250*1000:.0f} mm",        f"{L_opt*1000:.1f} mm",       ""),
    ("ṁ_ox",          f"{0.15*1000:.0f} g/s",         f"{mox_opt*1000:.1f} g/s",    ""),
    ("O/F",           f"{R_base['mean_of']:.2f}",     f"{R_opt['mean_of']:.2f}",    ""),
    ("Pc",            f"{R_base['mean_Pc']:.1f} bar", f"{R_opt['mean_Pc']:.1f} bar",""),
    ("Tc",            f"{R_base['mean_Tc']:.0f} K",   f"{R_opt['mean_Tc']:.0f} K",  ""),
    ("Ciąg",          f"{R_base['mean_thrust']:.1f} N",f"{R_opt['mean_thrust']:.1f} N",f"+{(R_opt['mean_thrust']/R_base['mean_thrust']-1)*100:.0f}%"),
    ("Isp",           f"{R_base['mean_Isp']:.1f} s",  f"{R_opt['mean_Isp']:.1f} s", f"+{(R_opt['mean_Isp']/R_base['mean_Isp']-1)*100:.0f}%"),
    ("Impuls całk.",  f"{R_base['total_impulse']:.0f} N·s", f"{R_opt['total_impulse']:.0f} N·s", f"+{(R_opt['total_impulse']/R_base['total_impulse']-1)*100:.0f}%"),
    ("Czas spalania", f"{R_base['burn_time']:.2f} s",  f"{R_opt['burn_time']:.2f} s",""),
]
for label, bval, oval, delta in rows:
    print(f"  {label:<22} {bval:>12} {oval:>12} {delta:>8}")
print(f"{'─'*66}")

# Heat flux estimate at optimum
_, _, gam_opt = thermo_from_of(R_opt['mean_of'])
Pc_Pa = R_opt['mean_Pc'] * 1e5
r_throat = D_THROAT / 2
# Bartz correlation (simplified): q ≈ 0.023 * (Pc/c*) * (Rg*Tc)^0.8 ... approx:
q_approx = 4.5e6 * (Pc_Pa / 2e6)**0.8   # MW/m² rough Bartz estimate
print(f"\n  Strumień cieplny (szacunek Bartz @ gardziel): {q_approx/1e6:.1f} MW/m²")
print(f"  Temperatura komory: {R_opt['mean_Tc']:.0f} K = {R_opt['mean_Tc']-273:.0f} °C")

# ═══════════════════════════════════════════════════════════════
#  4.  THERMAL PROTECTION ANALYSIS
# ═══════════════════════════════════════════════════════════════

COATINGS = {
    'Grafit ablacyjny\n(wkładka)': {
        'T_max_C': 3600, 'k': 100.0, 'ablation_rate_mm_s': 0.15,
        'cost': 'średni', 'machinability': 'dobra', 'color': COLORS['cyan'],
        'comment': 'Standard dla dysz hybryd/solid. Lekka ablacja ≈ 1.5mm/10s.'
    },
    'Phenolic\n(ablator)': {
        'T_max_C': 2800, 'k': 0.35, 'ablation_rate_mm_s': 0.8,
        'cost': 'niski', 'machinability': 'bardzo dobra', 'color': COLORS['green'],
        'comment': 'Tania, lekka. Wyższa ablacja. Typowo liner komory.'
    },
    'ZrO2 (ceramika\nnatryskiem plasma)': {
        'T_max_C': 2700, 'k': 2.0,  'ablation_rate_mm_s': 0.0,
        'cost': 'wysoki', 'machinability': 'brak', 'color': COLORS['orange'],
        'comment': 'Brak ablacji. Wymagana stal jako podłoże. Skomplikowana aplikacja.'
    },
    'SiC coating\n(CVD)': {
        'T_max_C': 1600, 'k': 120.0, 'ablation_rate_mm_s': 0.0,
        'cost': 'bardzo wysoki', 'machinability': 'brak', 'color': COLORS['yellow'],
        'comment': 'Doskonała odporność, bardzo drogie. Bardziej dla aero niż rakiet.'
    },
}

T_gas_C = R_opt['mean_Tc'] - 273

print(f"\n{'═'*66}")
print(f"  THERMAL PROTECTION — T_gas = {T_gas_C:.0f}°C @ {R_opt['mean_Pc']:.1f} bar")
print(f"{'═'*66}")
for name, props in COATINGS.items():
    ok = "✓" if props['T_max_C'] > T_gas_C else "✗"
    ablstr = f"{props['ablation_rate_mm_s']} mm/s → {props['ablation_rate_mm_s']*R_opt['burn_time']:.1f} mm total"
    print(f"\n  [{ok}] {name.replace(chr(10),' ')}")
    print(f"       T_max = {props['T_max_C']}°C  |  ablacja: {ablstr}")
    print(f"       Koszt: {props['cost']}  |  {props['comment']}")

# ═══════════════════════════════════════════════════════════════
#  5.  PLOTS
# ═══════════════════════════════════════════════════════════════

# ── Figure 1: 2D Optimization Map ──
fig1, axes = plt.subplots(2, 2, figsize=(15, 11))
fig1.suptitle('ORZEŁ 7 — OPTYMALIZACJA 2D:  Max Impuls całkowity\n'
              f'Stal S235, t=2.5 mm, Pc_max={PC_MAX/1e5:.0f} bar',
              fontsize=14, fontweight='bold', color=COLORS['cyan'])

L_mm  = L_vec * 1000
Mox_gs = MOX_vec * 1000

# (0,0) Total Impulse map
ax = axes[0, 0]
im = ax.contourf(L_mm, Mox_gs, IMP_map, levels=16, cmap='inferno', alpha=0.85)
cs = ax.contour(L_mm, Mox_gs, IMP_map, levels=8, colors='white', alpha=0.3, linewidths=0.8)
ax.clabel(cs, fmt='%d N·s', fontsize=8, colors='white')
fig1.colorbar(im, ax=ax, label='Impuls całkowity [N·s]')
ax.plot(L_opt*1000, mox_opt*1000, '*', color=COLORS['green'], ms=20, zorder=10, label='OPTIMUM')
ax.set_xlabel('Długość pręta L [mm]')
ax.set_ylabel('ṁ_ox [g/s]')
ax.set_title('Total Impulse [N·s]  (szare = Pc przekroczone)', fontsize=10, color=COLORS['muted'])
ax.legend(fontsize=10)
ax.grid(True, alpha=0.2)

# (0,1) O/F map
ax = axes[0, 1]
im2 = ax.contourf(L_mm, Mox_gs, OF_map, levels=12, cmap='plasma', alpha=0.85)
cs2 = ax.contour(L_mm, Mox_gs, OF_map, levels=[6.0, 7.0, 8.0], colors=[COLORS['green']], linewidths=2)
ax.clabel(cs2, fmt='O/F=%.0f', fontsize=9, colors=[COLORS['green']])
fig1.colorbar(im2, ax=ax, label='O/F ratio')
ax.plot(L_opt*1000, mox_opt*1000, '*', color=COLORS['cyan'], ms=20, zorder=10, label='OPTIMUM')
ax.set_xlabel('Długość pręta L [mm]')
ax.set_ylabel('ṁ_ox [g/s]')
ax.set_title('O/F ratio', fontsize=10, color=COLORS['muted'])
ax.legend()
ax.grid(True, alpha=0.2)

# (1,0) Isp map
ax = axes[1, 0]
im3 = ax.contourf(L_mm, Mox_gs, ISP_map, levels=16, cmap='viridis', alpha=0.85)
fig1.colorbar(im3, ax=ax, label='Isp [s]')
ax.plot(L_opt*1000, mox_opt*1000, '*', color=COLORS['orange'], ms=20, zorder=10, label='OPTIMUM')
ax.set_xlabel('Długość pręta L [mm]')
ax.set_ylabel('ṁ_ox [g/s]')
ax.set_title('Specific Impulse Isp [s]', fontsize=10, color=COLORS['muted'])
ax.legend()
ax.grid(True, alpha=0.2)

# (1,1) Pc map with limit
ax = axes[1, 1]
im4 = ax.contourf(L_mm, Mox_gs, PC_map, levels=16, cmap='hot', alpha=0.85)
cs4 = ax.contour(L_mm, Mox_gs, PC_map, levels=[PC_MAX/1e5],
                  colors=[COLORS['red']], linewidths=3)
ax.clabel(cs4, fmt=f'Pc_max={PC_MAX/1e5:.0f} bar', fontsize=10, colors=[COLORS['red']])
fig1.colorbar(im4, ax=ax, label='Pc srednie [bar]')
ax.plot(L_opt*1000, mox_opt*1000, '*', color=COLORS['green'], ms=20, zorder=10, label='OPTIMUM')
ax.set_xlabel('Długość pręta L [mm]')
ax.set_ylabel('ṁ_ox [g/s]')
ax.set_title(f'Ciśnienie Pc [bar]  |  Czerwona = limit ({PC_MAX/1e5:.0f} bar)', fontsize=10, color=COLORS['muted'])
ax.legend()
ax.grid(True, alpha=0.2)

fig1.tight_layout()
fig1.savefig(os.path.join(OUT, 'orzel7_opt_2Dmap.png'), dpi=200)
print(f"\n✓ Plot → orzel7_opt_2Dmap.png")

# ── Figure 2: Optimum time-traces vs Baseline ──
fig2, axs = plt.subplots(3, 2, figsize=(14, 12))
fig2.suptitle(f'ORZEŁ 7 — OPTIMUM vs BASELINE\n'
              f'Optimum: L={L_opt*1000:.0f}mm, ṁ_ox={mox_opt*1000:.0f}g/s, O/F={of_opt:.1f}',
              fontsize=13, fontweight='bold', color=COLORS['green'])

pairs = [
    (0,0, 'thrust',    'Ciąg [N]',      'Ciąg F(t)'),
    (0,1, 'Pc',        'Pc [bar]',       'Ciśnienie komory'),
    (1,0, 'Tc',        'Tc [K]',         'Temperatura komory'),
    (1,1, 'mdot_ox',   'ṁ_ox [kg/s]',   'Wydatek utleniacza'),
    (2,0, 'mdot_fuel', 'ṁ_fuel [kg/s]', 'Wydatek paliwa'),
    (2,1, 'Isp',       'Isp [s]',        'Specific Impulse'),
]

for r, c, key, ylabel, title in pairs:
    ax = axs[r][c]
    ax.plot(R_base['t'], R_base[key], color=COLORS['muted'], lw=1.8,
            label=f'Baseline (baseline)', alpha=0.8)
    ax.plot(R_opt['t'],  R_opt[key],  color=COLORS['green'], lw=2.5,
            label=f'Optimum')
    ax.set_xlabel('Czas [s]')
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=10, color=COLORS['muted'])
    ax.legend(fontsize=8)
    ax.grid(True)
    if key in ('thrust', 'Pc', 'mdot_ox', 'mdot_fuel', 'Isp'):
        ax.set_ylim(bottom=0)

# Limit lines
axs[0][1].axhline(PC_MAX/1e5, color=COLORS['red'], ls='--', lw=1.5, alpha=0.7,
                   label=f'Pc_max={PC_MAX/1e5:.0f} bar')
axs[0][1].legend(fontsize=8)
axs[1][0].axhline(T_WALL_MAX + 273, color=COLORS['orange'], ls='--', lw=1.5, alpha=0.7,
                   label=f'T_wall_max={T_WALL_MAX}°C')
axs[1][0].legend(fontsize=8)

fig2.tight_layout()
fig2.savefig(os.path.join(OUT, 'orzel7_opt_timeseries.png'), dpi=200)
print(f"✓ Plot → orzel7_opt_timeseries.png")

# ── Figure 3: Thermal Protection Comparison ──
fig3, (ax3a, ax3b) = plt.subplots(1, 2, figsize=(14, 6))
fig3.suptitle('ORZEŁ 7 — THERMAL PROTECTION OPTIONS',
              fontsize=14, fontweight='bold', color=COLORS['orange'])

names  = [n.replace('\n', ' ') for n in COATINGS]
T_maxs = [p['T_max_C'] for p in COATINGS.values()]
abl    = [p['ablation_rate_mm_s']*R_opt['burn_time'] for p in COATINGS.values()]
cols   = [p['color'] for p in COATINGS.values()]

bars = ax3a.barh(names, T_maxs, color=cols, alpha=0.7, height=0.5)
ax3a.axvline(T_gas_C, color=COLORS['red'], lw=2.5, ls='--',
             label=f'T_gas = {T_gas_C:.0f}°C')
ax3a.axvline(T_WALL_MAX, color=COLORS['orange'], lw=1.5, ls=':',
             label=f'T_wall max {ACTIVE_MAT.split()[0]} = {T_WALL_MAX}°C')
ax3a.set_xlabel('Temperatura max [°C]')
ax3a.set_title('Odporność temperaturowa', fontsize=10, color=COLORS['muted'])
ax3a.legend(fontsize=9)
ax3a.grid(True, axis='x', alpha=0.3)

bars2 = ax3b.barh(names, abl, color=cols, alpha=0.7, height=0.5)
ax3b.set_xlabel(f'Łączna ablacja przez {R_opt["burn_time"]:.1f}s [mm]')
ax3b.set_title('Grubość ablacji (całkowita)', fontsize=10, color=COLORS['muted'])
ax3b.grid(True, axis='x', alpha=0.3)
for bar, v in zip(bars2, abl):
    if v == 0:
        ax3b.text(0.1, bar.get_y() + bar.get_height()/2,
                  'brak ablacji', va='center', color=COLORS['text'], fontsize=9)
    else:
        ax3b.text(v + 0.05, bar.get_y() + bar.get_height()/2,
                  f'{v:.1f} mm', va='center', color=COLORS['text'], fontsize=9)

fig3.tight_layout()
fig3.savefig(os.path.join(OUT, 'orzel7_thermal_protection.png'), dpi=200)
print(f"✓ Plot → orzel7_thermal_protection.png")

print(f"\n{'═'*66}")
print(f"  REKOMENDACJA KOŃCOWA")
print(f"{'═'*66}")
print(f"  GEOMETRIA:  L = {L_opt*1000:.0f} mm, ṁ_ox = {mox_opt*1000:.0f} g/s")
print(f"  MATERIAŁ:   {ACTIVE_MAT}, t = {T_WALL*1000:.0f} mm")
print(f"  POWŁOKA:    Wkładka grafitowa ablacyjna (≈1.5mm ablacji/10s)")
print(f"  O/F:        {of_opt:.2f}  (vs 3.08 baseline)")
print(f"  ZYSK IsP:   +{(R_opt['mean_Isp']/R_base['mean_Isp']-1)*100:.0f}%")
print(f"  ZYSK Impuls: +{(R_opt['total_impulse']/R_base['total_impulse']-1)*100:.0f}%")
print(f"{'═'*66}")
