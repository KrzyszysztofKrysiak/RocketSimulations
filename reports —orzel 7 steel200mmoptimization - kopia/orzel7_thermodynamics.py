"""
═══════════════════════════════════════════════════════════════════
 ORZEŁ 7 HYBRID ROCKET MOTOR — FULL THERMODYNAMIC ANALYSIS
 KN ZORZA  |  ZEUS Engineering Platform
 
 Fuel:      Paraffin Wax (SP-1a)   n = 0.5
 Oxidizer:  N2O (Nitrous Oxide)
 
 Analysis:
   1. Oxidizer mass flow rate vs time
   2. Fuel (paraffin) mass flow rate vs time
   3. Temperature in pre-chamber, chamber, post-chamber vs time
   4. Pressure  in pre-chamber, chamber, post-chamber vs time
   5. Nozzle characteristic angles & performance
   6. Grain regression & thrust profile
═══════════════════════════════════════════════════════════════════
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq
import os
import json

# ═════════════════════════════════════════════════════════════════
#  ORZEŁ 7 PRESET — ENGINE GEOMETRY & PROPELLANT DATA
# ═════════════════════════════════════════════════════════════════

PRESET = {
    "name": "ORZEŁ 7",
    "version": "v1.0 — Static Fire Configuration",

    # --- Fuel Grain (Paraffin SP-1a) ---
    "fuel_density_kg_m3": 900.0,
    "grain_OD_mm": 54.5,
    "grain_ID_mm": 10.0,
    "grain_length_mm": 250.0,
    "regression_a": 0.155e-3,       # m/s  (G_ox in kg/m²/s)
    "regression_n": 0.5,

    # --- Oxidizer ---
    "oxidizer": "N2O",
    "ox_injection_temp_K": 283.0,

    # --- Pre-chamber ---
    "prechamber_length_mm": 50.0,
    "prechamber_diam_mm": 54.5,

    # --- Post-chamber ---
    "postchamber_length_mm": 50.0,
    "postchamber_diam_mm": 54.5,

    # --- Nozzle ---
    "nozzle_inlet_diam_mm": 25.0,
    "nozzle_conv_height_mm": 12.0,
    "nozzle_exit_diam_mm": 32.0,
    "nozzle_div_height_mm": 41.0,
    "nozzle_throat_diam_mm": 13.0,
}

# ── Unpack to SI ──────────────────────────────────────────────
RHO_FUEL    = PRESET["fuel_density_kg_m3"]
GRAIN_OD    = PRESET["grain_OD_mm"] * 1e-3
GRAIN_ID    = PRESET["grain_ID_mm"] * 1e-3
GRAIN_L     = PRESET["grain_length_mm"] * 1e-3
REG_A       = PRESET["regression_a"]
REG_N       = PRESET["regression_n"]

T_OX_INJECT = PRESET["ox_injection_temp_K"]

D_THROAT    = PRESET["nozzle_throat_diam_mm"] * 1e-3
D_EXIT      = PRESET["nozzle_exit_diam_mm"] * 1e-3
D_INLET     = PRESET["nozzle_inlet_diam_mm"] * 1e-3
L_CONV      = PRESET["nozzle_conv_height_mm"] * 1e-3
L_DIV       = PRESET["nozzle_div_height_mm"] * 1e-3

R_OUTER     = GRAIN_OD / 2          # max burn radius
R_INNER_0   = GRAIN_ID / 2          # starting port radius
A_THROAT    = np.pi * (D_THROAT / 2)**2
A_EXIT      = np.pi * (D_EXIT / 2)**2
A_INLET     = np.pi * (D_INLET / 2)**2

EPS         = A_EXIT / A_THROAT      # expansion ratio
CR          = A_INLET / A_THROAT     # contraction ratio

FUEL_MASS   = RHO_FUEL * np.pi * (R_OUTER**2 - R_INNER_0**2) * GRAIN_L
P_ATM       = 101325.0              # Pa

# Oxidizer feed — constant mass flow (regulated / initial estimate)
MDOT_OX     = 0.15   # kg/s   (baseline for ø13 mm throat)

# ═════════════════════════════════════════════════════════════════
#  THERMOCHEMISTRY TABLES  (Paraffin-SP1a / N2O, ~20 bar)
#  Simplified CEA-equivalent data for preliminary design
# ═════════════════════════════════════════════════════════════════

_OF  = np.array([1.5,  2.0,  2.5,  3.0,  3.5,  4.0,  5.0,  6.0,  7.0,  8.0,  9.0, 10.0])
_TC  = np.array([1300, 1600, 1850, 2050, 2280, 2500, 2880, 3100, 3150, 3050, 2850, 2600])  # K
_CS  = np.array([1050, 1150, 1220, 1300, 1360, 1420, 1500, 1540, 1555, 1530, 1480, 1400])  # m/s
_GAM = np.array([1.14, 1.16, 1.17, 1.19, 1.20, 1.21, 1.225,1.235,1.245,1.255,1.265,1.28])


def thermo_from_of(of_ratio):
    """Interpolate Tc, c*, γ from O/F ratio."""
    of = np.clip(of_ratio, _OF[0], _OF[-1])
    return (np.interp(of, _OF, _TC),
            np.interp(of, _OF, _CS),
            np.interp(of, _OF, _GAM))


# ═════════════════════════════════════════════════════════════════
#  NOZZLE ANALYSIS
# ═════════════════════════════════════════════════════════════════

def nozzle_angles():
    r_t = D_THROAT / 2
    r_e = D_EXIT   / 2
    r_i = D_INLET  / 2

    alpha = np.degrees(np.arctan((r_i - r_t) / L_CONV))   # convergent half-angle
    beta  = np.degrees(np.arctan((r_e - r_t) / L_DIV))    # divergent half-angle
    lam   = (1 + np.cos(np.radians(beta))) / 2             # divergence loss

    return alpha, beta, lam


def exit_mach(gamma):
    """Supersonic solution of area-Mach relation for the expansion ratio."""
    def f(M):
        g = gamma
        return ((1/M) * ((2/(g+1)) * (1 + (g-1)/2 * M**2))**((g+1)/(2*(g-1)))) - EPS
    try:
        return brentq(f, 1.001, 15.0)
    except Exception:
        return 2.5


# ═════════════════════════════════════════════════════════════════
#  SIMULATION ENGINE  (time-stepping until grain burnout)
# ═════════════════════════════════════════════════════════════════

def simulate(mdot_ox=MDOT_OX, grain_l=GRAIN_L, r_outer=R_OUTER, r_inner_0=R_INNER_0, dt=0.0005):
    t      = 0.0
    r_port = r_inner_0
    
    # Calculate initial mass for report consistency
    fuel_mass_init = RHO_FUEL * np.pi * (r_outer**2 - r_inner_0**2) * grain_l

    # --- ignition transient ---
    TAU_IGN = 0.30          # ignition time-constant  [s]

    # --- pre-chamber thermal lag ---
    TAU_PRE  = 1.0          # pre-chamber thermal rise constant [s]
    ALPHA_PRE = 0.35        # fraction of Tc reached in pre-ch. at steady state

    # --- post-chamber thermal lag ---
    TAU_POST = 0.25

    # storage
    N_EST = int(20 / dt)    # generous pre-alloc
    keys  = ['t','mdot_ox','mdot_fuel','of','r_port',
             'Gox','rdot',
             'Pc','Tc','T_pre','P_pre','T_post','P_post',
             'thrust','Isp','Cf']
    buf = {k: np.zeros(N_EST) for k in keys}
    idx = 0

    alpha_conv, beta_div, lam_div = nozzle_angles()

    while r_port < r_outer:
        # ignition ramp  (0→1 over ~3τ)
        eta = 1.0 - np.exp(-t / TAU_IGN)

        A_port = np.pi * r_port**2
        G_ox   = (mdot_ox * eta) / A_port          # kg/(m²·s)

        # regression rate
        rdot = REG_A * (G_ox ** REG_N) if G_ox > 0 else 0.0

        # fuel mass flow
        mdot_fuel = RHO_FUEL * 2 * np.pi * r_port * grain_l * rdot
        mdot_tot  = mdot_ox * eta + mdot_fuel

        of = (mdot_ox * eta) / mdot_fuel if mdot_fuel > 1e-12 else 99.0

        # thermochemistry
        Tc_ss, cstar, gamma = thermo_from_of(of)

        # chamber pressure
        Pc = mdot_tot * cstar / A_THROAT           # Pa

        # ── temperatures with thermal lag ──
        Tc   = T_OX_INJECT + (Tc_ss - T_OX_INJECT) * (1 - np.exp(-t / 0.15))

        T_pre_ss  = T_OX_INJECT + ALPHA_PRE * (Tc_ss - T_OX_INJECT)
        T_pre     = T_OX_INJECT + (T_pre_ss - T_OX_INJECT) * (1 - np.exp(-t / TAU_PRE))

        T_post_ss = 0.97 * Tc_ss
        T_post    = T_OX_INJECT + (T_post_ss - T_OX_INJECT) * (1 - np.exp(-t / TAU_POST))

        # ── pressures ──
        # pre-chamber slightly above Pc (stagnation before port entry)
        rho_gas   = Pc / (350 * Tc) if Tc > 50 else 1.0   # R ≈ 350 J/(kg·K) for products
        v_port    = mdot_tot / (rho_gas * A_port) if rho_gas * A_port > 0 else 0.0
        P_pre     = Pc + 0.5 * rho_gas * v_port**2 * 0.3   # 30 % recovery

        P_post    = Pc * 0.985                              # slight expansion loss

        # ── thrust (isentropic nozzle) ──
        if Pc > 1000:   # guard: need meaningful chamber pressure
            Me = exit_mach(gamma)
            Pe = Pc * (1 + (gamma - 1) / 2 * Me**2) ** (-gamma / (gamma - 1))

            Cf  = np.sqrt(
                2*gamma**2 / (gamma-1)
                * (2/(gamma+1)) ** ((gamma+1)/(gamma-1))
                * max(0, 1 - (Pe/Pc)**((gamma-1)/gamma))
            )
            Cf += (Pe - P_ATM) * A_EXIT / (Pc * A_THROAT)      # pressure term
            Cf *= lam_div                                        # divergence loss

            F   = Cf * Pc * A_THROAT
            Isp = F / (mdot_tot * 9.81) if mdot_tot > 1e-6 else 0.0
        else:
            Me, Pe, Cf, F, Isp = 0.0, P_ATM, 0.0, 0.0, 0.0

        # store
        if idx >= N_EST:                                     # extend if needed
            for k in keys:
                buf[k] = np.append(buf[k], np.zeros(N_EST))
            N_EST *= 2

        buf['t'][idx]        = t
        buf['mdot_ox'][idx]  = mdot_ox * eta
        buf['mdot_fuel'][idx]= mdot_fuel
        buf['of'][idx]       = of
        buf['r_port'][idx]   = r_port * 1e3                  # mm
        buf['Gox'][idx]      = G_ox
        buf['rdot'][idx]     = rdot * 1e3                    # mm/s
        buf['Pc'][idx]       = Pc / 1e5                      # bar
        buf['Tc'][idx]       = Tc
        buf['T_pre'][idx]    = T_pre
        buf['P_pre'][idx]    = P_pre / 1e5
        buf['T_post'][idx]   = T_post
        buf['P_post'][idx]   = P_post / 1e5
        buf['thrust'][idx]   = F
        buf['Isp'][idx]      = Isp
        buf['Cf'][idx]       = Cf
        idx += 1

        # advance
        r_port += rdot * dt
        t      += dt

    # trim arrays
    for k in keys:
        buf[k] = buf[k][:idx]

    # derived totals
    buf['burn_time']     = t
    buf['fuel_consumed'] = np.trapezoid(buf['mdot_fuel'], buf['t'])
    buf['ox_consumed']   = np.trapezoid(buf['mdot_ox'],   buf['t'])
    buf['total_impulse'] = np.trapezoid(buf['thrust'],     buf['t'])
    buf['mean_of']       = np.mean(buf['of'][buf['of'] < 90])
    buf['mean_Pc']       = np.mean(buf['Pc'])
    buf['mean_Tc']       = np.mean(buf['Tc'])
    buf['mean_thrust']   = np.mean(buf['thrust'])
    buf['mean_Isp']      = np.mean(buf['Isp'])

    return buf


# ═════════════════════════════════════════════════════════════════
#  PLOT STYLE  (ZEUS Dark Aerospace Theme)
# ═════════════════════════════════════════════════════════════════

C = {
    'bg':     '#0a0e14',
    'panel':  '#141a22',
    'grid':   '#1a2030',
    'cyan':   '#00d4ff',
    'orange': '#ff6b00',
    'green':  '#00ff9c',
    'red':    '#ff2a2a',
    'yellow': '#ffd600',
    'text':   '#c8d0dc',
    'muted':  '#5a6577',
}


def apply_style():
    plt.rcParams.update({
        'figure.facecolor':  C['bg'],
        'axes.facecolor':    C['panel'],
        'axes.edgecolor':    C['grid'],
        'axes.labelcolor':   C['text'],
        'axes.labelsize':    11,
        'text.color':        C['text'],
        'xtick.color':       C['muted'],
        'ytick.color':       C['muted'],
        'grid.color':        C['grid'],
        'grid.alpha':        0.4,
        'legend.facecolor':  C['panel'],
        'legend.edgecolor':  C['grid'],
        'legend.fontsize':   9,
        'font.family':       'monospace',
        'font.size':         10,
        'lines.linewidth':   2,
    })


# ═════════════════════════════════════════════════════════════════
#  MAIN
# ═════════════════════════════════════════════════════════════════

if __name__ == '__main__':

    OUT = os.path.dirname(os.path.abspath(__file__))
    apply_style()

    # ── run simulation ──
    print("═" * 62)
    print("  ORZEŁ 7 — HYBRID MOTOR THERMODYNAMIC ANALYSIS")
    print("  KN ZORZA  ·  ZEUS Engineering Platform")
    print("═" * 62)

    R = simulate()

    alpha, beta, lam = nozzle_angles()
    _, _, gam_nom = thermo_from_of(R['mean_of'])
    Me = exit_mach(gam_nom)

    # ── console summary ──
    print(f"\n{'─'*40}")
    print(f"  BURN SUMMARY")
    print(f"{'─'*40}")
    print(f"  Burn time:            {R['burn_time']:.2f} s")
    print(f"  Fuel (paraffin):      {FUEL_MASS*1000:.1f} g  (initial)")
    print(f"  Fuel consumed:        {R['fuel_consumed']*1000:.1f} g")
    print(f"  Oxidizer consumed:    {R['ox_consumed']*1000:.1f} g")
    print(f"  Mean O/F:             {R['mean_of']:.2f}")
    print(f"  Mean Pc:              {R['mean_Pc']:.1f} bar")
    print(f"  Mean Tc:              {R['mean_Tc']:.0f} K")
    print(f"  Mean Thrust:          {R['mean_thrust']:.1f} N")
    print(f"  Mean Isp:             {R['mean_Isp']:.1f} s")
    print(f"  Total Impulse:        {R['total_impulse']:.1f} N·s")

    print(f"\n{'─'*40}")
    print(f"  NOZZLE CHARACTERISTIC ANGLES")
    print(f"{'─'*40}")
    print(f"  Convergent half-angle  α = {alpha:.2f}°")
    print(f"  Divergent  half-angle  β = {beta:.2f}°")
    print(f"  Expansion ratio        ε = {EPS:.2f}")
    print(f"  Contraction ratio      CR= {CR:.2f}")
    print(f"  Divergence loss coeff  λ = {lam:.4f}")
    print(f"  Throat area            At= {A_THROAT*1e6:.2f} mm²")
    print(f"  Exit Mach number       Me= {Me:.2f}")

    # ── Save preset JSON ──
    preset_path = os.path.join(OUT, "orzel7_preset.json")
    with open(preset_path, 'w', encoding='utf-8') as f:
        json.dump(PRESET, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Preset saved → orzel7_preset.json")

    # ─────────────────────────────────────────────────────────────
    # FIGURE 1 — MASS FLOW RATES
    # ─────────────────────────────────────────────────────────────
    fig1, (ax1a, ax1b) = plt.subplots(2, 1, figsize=(13, 8), sharex=True)
    fig1.suptitle('ORZEŁ 7 — WYDATEK MASOWY  (Mass Flow Rates)',
                  fontsize=14, fontweight='bold', color=C['cyan'])

    ax1a.plot(R['t'], R['mdot_ox']*1000, color=C['cyan'], label='ṁ_ox  (N₂O)')
    ax1a.fill_between(R['t'], 0, R['mdot_ox']*1000, color=C['cyan'], alpha=0.08)
    ax1a.set_ylabel('ṁ_ox  [g/s]')
    ax1a.set_title('Wydatek masowy utleniacza N₂O', fontsize=10, color=C['muted'])
    ax1a.legend(loc='lower right')
    ax1a.grid(True)
    ax1a.set_ylim(bottom=0)

    ax1b.plot(R['t'], R['mdot_fuel']*1000, color=C['orange'], label='ṁ_fuel  (Parafina)')
    ax1b.fill_between(R['t'], 0, R['mdot_fuel']*1000, color=C['orange'], alpha=0.08)
    ax1b.set_ylabel('ṁ_fuel  [g/s]')
    ax1b.set_xlabel('Czas  [s]')
    ax1b.set_title('Wydatek masowy parafiny (pręt spala się do końca)', fontsize=10, color=C['muted'])
    ax1b.legend(loc='lower right')
    ax1b.grid(True)
    ax1b.set_ylim(bottom=0)

    # O/F secondary axis
    ax1b2 = ax1b.twinx()
    ax1b2.plot(R['t'], R['of'], color=C['green'], lw=1.2, ls='--', alpha=0.7, label='O/F')
    ax1b2.set_ylabel('O/F', color=C['green'])
    ax1b2.tick_params(axis='y', labelcolor=C['green'])
    ax1b2.legend(loc='center right')

    # Annotation box
    info = (f"Fuel mass = {FUEL_MASS*1000:.1f} g\n"
            f"Burn time = {R['burn_time']:.2f} s\n"
            f"n = {REG_N}  →  ṁ_fuel ≈ const")
    ax1a.text(0.98, 0.05, info, transform=ax1a.transAxes, fontsize=9,
              ha='right', va='bottom', color=C['text'],
              bbox=dict(facecolor=C['bg'], edgecolor=C['grid'], alpha=0.9, pad=6))

    fig1.tight_layout()
    fig1.savefig(os.path.join(OUT, 'orzel7_mass_flow_rates.png'), dpi=200)
    print("✓ Plot → orzel7_mass_flow_rates.png")

    # ─────────────────────────────────────────────────────────────
    # FIGURE 2 — TEMPERATURE (Pre / Chamber / Post)
    # ─────────────────────────────────────────────────────────────
    fig2, (ax2a, ax2b, ax2c) = plt.subplots(3, 1, figsize=(13, 10), sharex=True)
    fig2.suptitle('ORZEŁ 7 — ROZKŁAD TEMPERATURY  (Temperature Distribution)',
                  fontsize=14, fontweight='bold', color=C['orange'])

    ax2a.plot(R['t'], R['T_pre'], color=C['cyan'], label='T  pre-chamber')
    ax2a.fill_between(R['t'], 0, R['T_pre'], color=C['cyan'], alpha=0.05)
    ax2a.set_ylabel('T  [K]')
    ax2a.set_title('Pre-Chamber  (L=50 mm, ø54.5 mm)', fontsize=10, color=C['muted'])
    ax2a.legend()
    ax2a.grid(True)

    ax2b.plot(R['t'], R['Tc'], color=C['orange'], label='T  chamber')
    ax2b.fill_between(R['t'], 0, R['Tc'], color=C['orange'], alpha=0.05)
    ax2b.set_ylabel('T  [K]')
    ax2b.set_title('Combustion Chamber  (grain zone L=250 mm)', fontsize=10, color=C['muted'])
    ax2b.legend()
    ax2b.grid(True)

    ax2c.plot(R['t'], R['T_post'], color=C['green'], label='T  post-chamber')
    ax2c.fill_between(R['t'], 0, R['T_post'], color=C['green'], alpha=0.05)
    ax2c.set_ylabel('T  [K]')
    ax2c.set_xlabel('Czas  [s]')
    ax2c.set_title('Post-Chamber  (L=50 mm, ø54.5 mm)', fontsize=10, color=C['muted'])
    ax2c.legend()
    ax2c.grid(True)

    fig2.tight_layout()
    fig2.savefig(os.path.join(OUT, 'orzel7_temperatures.png'), dpi=200)
    print("✓ Plot → orzel7_temperatures.png")

    # ─────────────────────────────────────────────────────────────
    # FIGURE 3 — PRESSURE (Pre / Chamber / Post)
    # ─────────────────────────────────────────────────────────────
    fig3, ax3 = plt.subplots(figsize=(13, 6))
    fig3.suptitle('ORZEŁ 7 — CIŚNIENIE W KOMORZE  (Chamber Pressure)',
                  fontsize=14, fontweight='bold', color=C['cyan'])

    ax3.plot(R['t'], R['P_pre'],  color=C['cyan'],   lw=1.8, ls='-.', label='P  pre-chamber')
    ax3.plot(R['t'], R['Pc'],     color=C['orange'],  lw=2.5,          label='P  chamber  (Pc)')
    ax3.plot(R['t'], R['P_post'], color=C['green'],   lw=1.8, ls='--', label='P  post-chamber')
    ax3.fill_between(R['t'], R['P_post'], R['P_pre'], color=C['orange'], alpha=0.04)

    ax3.axhline(1.01325, color=C['red'], lw=1, ls=':', alpha=0.5, label='P_atm = 1.013 bar')
    ax3.set_ylabel('Ciśnienie  [bar]')
    ax3.set_xlabel('Czas  [s]')
    ax3.legend()
    ax3.grid(True)
    ax3.set_ylim(bottom=0)

    fig3.tight_layout()
    fig3.savefig(os.path.join(OUT, 'orzel7_pressures.png'), dpi=200)
    print("✓ Plot → orzel7_pressures.png")

    # ─────────────────────────────────────────────────────────────
    # FIGURE 4 — NOZZLE GEOMETRY + PERFORMANCE TABLE
    # ─────────────────────────────────────────────────────────────
    fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(14, 6),
                                       gridspec_kw={'width_ratios': [1.2, 1]})
    fig4.suptitle('ORZEŁ 7 — ANALIZA DYSZY  (Nozzle Analysis)',
                  fontsize=14, fontweight='bold', color=C['green'])

    # cross-section (mm)
    rt = D_THROAT / 2 * 1e3
    re = D_EXIT   / 2 * 1e3
    ri = D_INLET  / 2 * 1e3
    lc = L_CONV * 1e3
    ld = L_DIV  * 1e3

    x = [0,  lc,       lc + ld]
    yt = [ri, rt,       re]
    yb = [-ri, -rt,     -re]

    ax4a.plot(x, yt, color=C['cyan'], lw=2.5)
    ax4a.plot(x, yb, color=C['cyan'], lw=2.5)
    ax4a.axhline(0, color=C['muted'], lw=0.5, ls=':')
    ax4a.axvline(lc, color=C['orange'], lw=1, ls='--', alpha=0.6, label='Throat')

    # wall fill
    margin = 6
    ax4a.fill_between(x, yt, [max(yt)+margin]*3, color=C['panel'], alpha=0.6)
    ax4a.fill_between(x, yb, [min(yb)-margin]*3, color=C['panel'], alpha=0.6)

    # angle arcs annotation
    ax4a.annotate(f'α = {alpha:.1f}°', xy=(lc*0.45, (ri+rt)/2 + 1),
                  fontsize=12, fontweight='bold', color=C['orange'], ha='center')
    ax4a.annotate(f'β = {beta:.1f}°', xy=(lc + ld*0.5, (rt+re)/2 + 1),
                  fontsize=12, fontweight='bold', color=C['green'], ha='center')

    # dimension labels
    ax4a.annotate(f'ø{D_THROAT*1e3:.0f}', xy=(lc, 0),
                  xytext=(lc + 3, re - 1), fontsize=9, color=C['text'],
                  arrowprops=dict(arrowstyle='->', color=C['muted'], lw=0.8))
    ax4a.annotate(f'ø{D_EXIT*1e3:.0f}', xy=(lc+ld, 0),
                  xytext=(lc+ld - 8, re + 3), fontsize=9, color=C['text'])
    ax4a.annotate(f'ø{D_INLET*1e3:.0f}', xy=(0, 0),
                  xytext=(2, ri + 3), fontsize=9, color=C['text'])

    ax4a.set_xlabel('Pozycja osiowa  [mm]')
    ax4a.set_ylabel('Promień  [mm]')
    ax4a.set_title('Przekrój dyszy', fontsize=10, color=C['muted'])
    ax4a.set_aspect('equal')
    ax4a.grid(True, alpha=0.2)
    ax4a.legend(fontsize=9)

    # performance text block
    txt = (
        f"  KĄTY CHARAKTERYSTYCZNE DYSZY\n"
        f"  {'━'*34}\n"
        f"  Kąt połówkowy zbieżny   α = {alpha:.2f}°\n"
        f"  Kąt połówkowy rozbieżny β = {beta:.2f}°\n"
        f"  Stopień ekspansji       ε = {EPS:.2f}\n"
        f"  Stopień kontrakcji      CR= {CR:.2f}\n"
        f"  Wsp. strat dywergencji  λ = {lam:.4f}\n"
        f"  Pole gardzieli          At= {A_THROAT*1e6:.2f} mm²\n"
        f"  Mach na wylocie         Me= {Me:.2f}\n"
        f"\n"
        f"  PODSUMOWANIE SPALANIA\n"
        f"  {'━'*34}\n"
        f"  Czas spalania           t = {R['burn_time']:.2f} s\n"
        f"  Masa paliwa (init)      mf= {FUEL_MASS*1000:.1f} g\n"
        f"  Masa utl. zużyta        mo= {R['ox_consumed']*1000:.1f} g\n"
        f"  Średni O/F              OF= {R['mean_of']:.2f}\n"
        f"  Średnie Pc              Pc= {R['mean_Pc']:.1f} bar\n"
        f"  Średnie Tc              Tc= {R['mean_Tc']:.0f} K\n"
        f"  Średni ciąg             F = {R['mean_thrust']:.1f} N\n"
        f"  Średni Isp              Is= {R['mean_Isp']:.1f} s\n"
        f"  Impuls całkowity        It= {R['total_impulse']:.1f} N·s\n"
    )
    ax4b.text(0.05, 0.95, txt, transform=ax4b.transAxes, fontsize=10,
              va='top', fontfamily='monospace', color=C['cyan'],
              bbox=dict(facecolor=C['bg'], edgecolor=C['grid'], alpha=0.95, pad=8))
    ax4b.set_facecolor(C['bg'])
    ax4b.set_xticks([])
    ax4b.set_yticks([])
    ax4b.set_title('Wyniki', fontsize=10, color=C['muted'])

    fig4.tight_layout()
    fig4.savefig(os.path.join(OUT, 'orzel7_nozzle_analysis.png'), dpi=200)
    print("✓ Plot → orzel7_nozzle_analysis.png")

    # ─────────────────────────────────────────────────────────────
    # FIGURE 5 — GRAIN REGRESSION & THRUST PROFILE
    # ─────────────────────────────────────────────────────────────
    fig5, (ax5a, ax5b) = plt.subplots(2, 1, figsize=(13, 8), sharex=True)
    fig5.suptitle('ORZEŁ 7 — REGRESJA PRĘTA & CIĄG  (Regression & Thrust)',
                  fontsize=14, fontweight='bold', color=C['cyan'])

    ax5a.plot(R['t'], R['r_port'], color=C['cyan'], label='Promień portu')
    ax5a.axhline(R_OUTER*1e3, color=C['red'], lw=1, ls='--',
                 label=f'Granica ziarna = {R_OUTER*1e3:.1f} mm')
    ax5a.axhline(R_INNER_0*1e3, color=C['muted'], lw=1, ls=':',
                 label=f'Port startowy = {R_INNER_0*1e3:.1f} mm')
    ax5a.fill_between(R['t'], R_INNER_0*1e3, R['r_port'],
                      color=C['orange'], alpha=0.10, label='Spalone paliwo')
    ax5a.set_ylabel('Promień portu  [mm]')
    ax5a.set_title('Regresja pręta paliwowego', fontsize=10, color=C['muted'])
    ax5a.legend(fontsize=9)
    ax5a.grid(True)

    ax5b.plot(R['t'], R['thrust'], color=C['orange'], label='Ciąg  F(t)')
    ax5b.fill_between(R['t'], 0, R['thrust'], color=C['orange'], alpha=0.08)
    ax5b.set_ylabel('Ciąg  [N]')
    ax5b.set_xlabel('Czas  [s]')
    ax5b.set_title(f'Profil ciągu  (Impuls = {R["total_impulse"]:.1f} N·s)',
                   fontsize=10, color=C['muted'])
    ax5b.legend()
    ax5b.grid(True)
    ax5b.set_ylim(bottom=0)

    ax5b2 = ax5b.twinx()
    ax5b2.plot(R['t'], R['Isp'], color=C['green'], lw=1.2, ls='--', alpha=0.7, label='Isp')
    ax5b2.set_ylabel('Isp  [s]', color=C['green'])
    ax5b2.tick_params(axis='y', labelcolor=C['green'])
    ax5b2.legend(loc='center right')

    fig5.tight_layout()
    fig5.savefig(os.path.join(OUT, 'orzel7_regression_thrust.png'), dpi=200)
    print("✓ Plot → orzel7_regression_thrust.png")

    # ─────────────────────────────────────────────────────────────
    print(f"\n{'═'*62}")
    print(f"  WSZYSTKIE RAPORTY ZAPISANE → {OUT}")
    print(f"{'═'*62}")
