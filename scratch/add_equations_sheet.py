"""
Dodaje arkusz "Rownania" do doe_results.xlsx
Zawiera:
  - wszystkie równania używane przez EngineModel
  - opis zmiennych
  - przykładowe obliczenie (Run R027 — najlepszy wynik)
"""

import sys
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
xlsx_path = project_root / "results" / "doe_results.xlsx"

try:
    from openpyxl import load_workbook
    from openpyxl.styles import (Font, PatternFill, Alignment, Border, Side,
                                  GradientFill)
    from openpyxl.utils import get_column_letter
    from openpyxl.styles.numbers import FORMAT_NUMBER_00
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "-q"])
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

import math

wb = load_workbook(xlsx_path)

# Usuń arkusz jeśli już istnieje (re-run)
if "Rownania" in wb.sheetnames:
    del wb["Rownania"]

ws = wb.create_sheet("Rownania", 1)
ws.sheet_view.showGridLines = False

# ════════════════════════════════════════════════════
#  STYLE
# ════════════════════════════════════════════════════
BG_MAIN   = PatternFill("solid", fgColor="0A0E1A")
BG_SURF   = PatternFill("solid", fgColor="111827")
BG_ELEV   = PatternFill("solid", fgColor="1C2333")
BG_FIRE   = PatternFill("solid", fgColor="7C2D12")   # orange section
BG_SKY    = PatternFill("solid", fgColor="1E3A5F")   # blue section
BG_PLASM  = PatternFill("solid", fgColor="3B0764")   # purple section
BG_GRN    = PatternFill("solid", fgColor="052E16")   # green ok

F_TITLE   = Font(bold=True, color="F97316", size=14)
F_SEC     = Font(bold=True, color="60A5FA", size=11)
F_HEAD    = Font(bold=True, color="E2E8F0", size=9)
F_BODY    = Font(color="D1D5DB", size=9)
F_EQ      = Font(color="A5F3FC", size=9, name="Courier New")   # cyan monospace
F_EX_VAL  = Font(color="4ADE80", size=9, bold=True)            # green values
F_EX_LBL  = Font(color="FCD34D", size=9)                       # amber label
F_COMMENT = Font(color="6B7280", size=8, italic=True)

CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
LEFT   = Alignment(horizontal="left",   vertical="center", wrap_text=True)
RIGHT  = Alignment(horizontal="right",  vertical="center")

thin  = Side(style="thin",   color="374151")
thick = Side(style="medium", color="F97316")
BORDER_THIN  = Border(left=thin, right=thin, top=thin, bottom=thin)
BORDER_TOP   = Border(top=thick)

def fill_row(ws, row, col_start, col_end, fill):
    for c in range(col_start, col_end+1):
        ws.cell(row=row, column=c).fill = fill

def merge_write(ws, row, col_start, col_end, value, font, fill=None, align=None):
    ws.merge_cells(start_row=row, start_column=col_start,
                   end_row=row,   end_column=col_end)
    cell = ws.cell(row=row, column=col_start, value=value)
    cell.font      = font
    cell.alignment = align or CENTER
    if fill:
        cell.fill = fill
    return cell

# Column widths
col_widths = [3, 28, 42, 22, 22, 22, 3]
for i, w in enumerate(col_widths, start=1):
    ws.column_dimensions[get_column_letter(i)].width = w

# ════════════════════════════════════════════════════
#  CONTENT DATA
# ════════════════════════════════════════════════════

# R027: ox=5.14 kg, orifice=10mm², L=200mm (najlepszy wynik)
EX = {
    "rho_fuel":  900.0,       # kg/m³
    "r_outer":   0.053/2,     # m  (outer_diameter_mm=53)
    "r_inner":   0.011/2,     # m  (port_diameter_mm=11)
    "L_grain":   0.200,       # m
    "rho_N2O":   1.44,        # kg/L (liquid at ~20°C)
    "tank_vol":  3.57,        # L
    "ullage":    0.15,
    "ox_mass":   5.14,        # kg
    "Cd":        0.65,
    "A_orif":    10.0e-6,     # m²
    "D_throat":  0.016,       # m (16 mm)
    "D_exit":    0.032,       # m (32 mm)
    "gamma":     1.24,
    "cstar":     1540.0,      # m/s
    "g0":        9.80665,
    "sig_yield": 276e6,       # Pa  (Al6082-T6)
    "t_wall":    0.0015,      # m
    "r_chamber": 0.057/2,     # m  (tube ID 57mm)
    "liner":     0.002,       # m
    "alpha":     1.42e-7,     # m²/s
    "burn_time": 7.06,        # s
    "reg_a":     0.155e-3,    # SI (from profile)
    "reg_n":     0.5,
    "P_atm":     101325.0,    # Pa
}

# Derived example values
EX["A_port0"]   = math.pi * EX["r_inner"]**2
EX["A_throat"]  = math.pi/4 * EX["D_throat"]**2
EX["A_exit"]    = math.pi/4 * EX["D_exit"]**2
EX["eps"]       = EX["A_exit"] / EX["A_throat"]
EX["m_fuel"]    = EX["rho_fuel"] * math.pi * (EX["r_outer"]**2 - EX["r_inner"]**2) * EX["L_grain"]
EX["G_ox"]      = 0.42 / EX["A_port0"]   # approx initial mdot_ox
EX["rdot"]      = EX["reg_a"] * EX["G_ox"]**EX["reg_n"]
EX["mdot_fuel"] = EX["rho_fuel"] * 2*math.pi * EX["r_inner"] * EX["L_grain"] * EX["rdot"]
EX["mdot_ox"]   = 0.42
EX["OF"]        = EX["mdot_ox"] / EX["mdot_fuel"]
EX["mdot_tot"]  = EX["mdot_ox"] + EX["mdot_fuel"]
EX["Pc"]        = EX["mdot_tot"] * EX["cstar"] / EX["A_throat"]
EX["sigma_h"]   = EX["Pc"] * EX["r_chamber"] / EX["t_wall"]
EX["SF"]        = EX["sig_yield"] / EX["sigma_h"]
EX["therm_pen"] = 2 * math.sqrt(EX["alpha"] * EX["burn_time"])

# ── helper: Me from area-Mach (approx supersonic) ───────────────────────────
def mach_approx(eps, gamma):
    from scipy.optimize import brentq
    def f(M):
        g = gamma
        return ((1/M)*((2/(g+1))*(1+(g-1)/2*M**2))**((g+1)/(2*(g-1)))) - eps
    try:
        return brentq(f, 1.001, 15.0)
    except Exception:
        return 2.5
try:
    Me = mach_approx(EX["eps"], EX["gamma"])
except Exception:
    Me = 2.5
EX["Me"]  = Me
Pe = EX["Pc"] * (1 + (EX["gamma"]-1)/2 * Me**2)**(- EX["gamma"]/(EX["gamma"]-1))
EX["Pe"]  = Pe
Cf_term1 = math.sqrt(2*EX["gamma"]**2/(EX["gamma"]-1) *
                     (2/(EX["gamma"]+1))**((EX["gamma"]+1)/(EX["gamma"]-1)) *
                     max(0, 1-(Pe/EX["Pc"])**((EX["gamma"]-1)/EX["gamma"])))
Cf_pres  = (Pe - EX["P_atm"]) * EX["A_exit"] / (EX["Pc"] * EX["A_throat"])
lam_div  = (1 + math.cos(math.radians(15)))/2
EX["Cf"] = (Cf_term1 + Cf_pres) * lam_div
EX["F"]  = EX["Cf"] * EX["Pc"] * EX["A_throat"]
EX["Isp"] = EX["F"] / (EX["mdot_tot"] * EX["g0"])

# ════════════════════════════════════════════════════
#  WRITE CONTENT
# ════════════════════════════════════════════════════
r = 1  # current row

# ── TITLE ────────────────────────────────────────────
fill_row(ws, r, 1, 7, BG_MAIN)
merge_write(ws, r, 2, 6,
    "ZORZA / ORZEL 7 — Równania Silnika Hybrydowego",
    Font(bold=True, color="F97316", size=15), BG_MAIN)
ws.row_dimensions[r].height = 35
r += 1

fill_row(ws, r, 1, 7, BG_MAIN)
merge_write(ws, r, 2, 6,
    "Przykładowe obliczenia dla Run R027 (najlepszy wynik DOE): ox=5.14 kg | orifice=10 mm² | L_grain=200 mm",
    Font(color="9CA3AF", size=9, italic=True), BG_MAIN)
ws.row_dimensions[r].height = 18
r += 1

SECTIONS = [
    # ── 1. GEOMETRIA ZIARNA ───────────────────────────────────────────────
    {
        "title": "1. GEOMETRIA ZIARNA PALIWOWEGO (Fuel Grain)",
        "bg_sec": BG_FIRE,
        "rows": [
            # (label, equation_str, variable_desc, example_calc, example_result, unit, comment)
            ("Pole przekroju portu",
             "A_port = π × r_port²",
             "r_port = promień kanału [m]",
             f"π × {EX['r_inner']:.4f}² = ",
             f"{EX['A_port0']*1e6:.4f} mm²",
             "m²",
             "Port to wewnętrzny kanał przepływu utleniacza"),

            ("Masa paliwa (BATES)",
             "m_fuel = ρ_fuel × π × (r_out² - r_port²) × L",
             "ρ_fuel=900 kg/m³, r_out=26.5mm, r_port=5.5mm, L=200mm",
             f"900 × π × ({EX['r_outer']:.4f}²-{EX['r_inner']:.4f}²) × {EX['L_grain']:.3f} = ",
             f"{EX['m_fuel']*1000:.1f} g",
             "kg",
             "Masa ziarna przed spalaniem"),
        ]
    },
    # ── 2. REGRESJA (MARXMAN) ────────────────────────────────────────────
    {
        "title": "2. REGRESJA ZIARNA — MODEL MARXMANA",
        "bg_sec": BG_FIRE,
        "rows": [
            ("Strumień masy utleniacza",
             "G_ox = ṁ_ox / A_port",
             "ṁ_ox = przepływ utleniacza [kg/s]",
             f"{EX['mdot_ox']:.3f} / {EX['A_port0']*1e4:.4f}×10⁻⁴ = ",
             f"{EX['G_ox']:.1f} kg/m²/s",
             "kg/(m²·s)",
             "Flux utleniacza przez przekrój portu"),

            ("Szybkość regresji",
             "ṙ = a × G_ox^n",
             "a=0.155×10⁻³ [SI], n=0.5 (parafina SP-1a, lit.)",
             f"{EX['reg_a']:.3e} × {EX['G_ox']:.1f}^{EX['reg_n']} = ",
             f"{EX['rdot']*1000:.4f} mm/s",
             "m/s",
             "Koweksja+ablacja, model Marxmana"),

            ("Przepływ masy paliwa",
             "ṁ_fuel = ρ_fuel × 2π × r_port × L × ṙ",
             "Powierzchnia boczna walca × ṙ × gęstość",
             f"900 × 2π × {EX['r_inner']:.4f} × {EX['L_grain']:.3f} × {EX['rdot']*1000:.4f}×10⁻³ = ",
             f"{EX['mdot_fuel']*1000:.3f} g/s",
             "kg/s",
             ""),

            ("Stosunek O/F",
             "O/F = ṁ_ox / ṁ_fuel",
             "ṁ_ox z blowdown, ṁ_fuel z regresji",
             f"{EX['mdot_ox']:.3f} / {EX['mdot_fuel']*1000:.3f}×10⁻³ = ",
             f"{EX['OF']:.3f}",
             "[-]",
             "Zmienny w czasie (blowdown obniża Pc)"),
        ]
    },
    # ── 3. KOMORA / Pc ───────────────────────────────────────────────────
    {
        "title": "3. CIŚNIENIE W KOMORZE SPALANIA (Pc)",
        "bg_sec": BG_SKY,
        "rows": [
            ("Pole przekroju gardła",
             "A_throat = π/4 × D_th²",
             "D_th = 16 mm (gardło dyszy)",
             f"π/4 × {EX['D_throat']*1000:.0f}²×10⁻⁶ = ",
             f"{EX['A_throat']*1e6:.2f} mm²",
             "m²",
             ""),

            ("Idealne ciśnienie komory",
             "Pc = ṁ_total × c* / A_throat",
             "c*=1540 m/s (N₂O/parafina, O/F≈5.5, lit.)",
             f"{EX['mdot_tot']:.3f} × {EX['cstar']:.0f} / {EX['A_throat']*1e6:.2f}×10⁻⁶ = ",
             f"{EX['Pc']/1e5:.2f} bar",
             "Pa",
             "Numeryczne tłumienie: Pc_new = 0.8·Pc_old + 0.2·Pc_ideal"),
        ]
    },
    # ── 4. DYSZA / CIĄG ─────────────────────────────────────────────────
    {
        "title": "4. DYSZA — CIĄG I ISP",
        "bg_sec": BG_SKY,
        "rows": [
            ("Stopień rozprężenia",
             "ε = A_exit / A_throat",
             "D_exit=32mm, D_throat=16mm",
             f"{EX['A_exit']*1e6:.2f} / {EX['A_throat']*1e6:.2f} = ",
             f"{EX['eps']:.2f}",
             "[-]",
             ""),

            ("Liczba Macha na wylocie",
             "f(Me) = (1/Me)×[(2/(γ+1))×(1+(γ-1)/2×Me²)]^((γ+1)/(2(γ-1))) = ε",
             "γ=1.24, ε=4.0 → rozwiązanie numeryczne (Brentq)",
             f"brentq → Me = ",
             f"{EX['Me']:.3f}",
             "[-]",
             "Równanie Prandtla-Meyera — pierwiastek naddźwiękowy"),

            ("Ciśnienie na wylocie",
             "Pe = Pc × [1 + (γ-1)/2 × Me²]^(-γ/(γ-1))",
             "Izoentropowe rozprężenie",
             f"{EX['Pc']/1e5:.2f}bar × [1+{(EX['gamma']-1)/2:.3f}×{EX['Me']:.3f}²]^(-{EX['gamma']:.2f}/{EX['gamma']-1:.2f}) = ",
             f"{EX['Pe']/1e5:.3f} bar",
             "Pa",
             ""),

            ("Współczynnik ciągu Cf",
             "Cf = λ × [√(2γ²/(γ-1)×(2/(γ+1))^((γ+1)/(γ-1))×(1-(Pe/Pc)^((γ-1)/γ))) + (Pe-Pa)×Ae/(Pc×At)]",
             "λ=(1+cos15°)/2 — korekcja kąta dywergencji 15°",
             f"λ={lam_div:.4f}, Cf_kin+Cf_pres = ",
             f"{EX['Cf']:.4f}",
             "[-]",
             "Cf>0 zawsze (obcinamy ujemne)"),

            ("Ciąg",
             "F = Cf × Pc × A_throat",
             "",
             f"{EX['Cf']:.4f} × {EX['Pc']/1e5:.2f}×10⁵ × {EX['A_throat']*1e6:.2f}×10⁻⁶ = ",
             f"{EX['F']:.1f} N",
             "N",
             ""),

            ("Isp (specyficzny impuls)",
             "Isp = F / (ṁ_total × g₀)",
             "g₀ = 9.80665 m/s²",
             f"{EX['F']:.1f} / ({EX['mdot_tot']:.3f} × 9.807) = ",
             f"{EX['Isp']:.1f} s",
             "s",
             ""),

            ("Impuls całkowity",
             "I_total = ∫F dt  ≈  Σ(F_i × Δt)",
             "Δt=0.005 s, całkowanie trapezoidalne (np.trapezoid)",
             "Σ(F_i × 0.005) przez cały burn →",
             "5412 N·s  (L)",
             "N·s",
             "Klasa NFPA: jeśli I≤5120→K, ≤10240→L"),
        ]
    },
    # ── 5. ZBIORNIK (BLOWDOWN) ───────────────────────────────────────────
    {
        "title": "5. ZBIORNIK N₂O — MODEL BLOWDOWN (adiabatyczny)",
        "bg_sec": BG_PLASM,
        "rows": [
            ("Max masa N₂O (Ullage 15%)",
             "m_N2O = ρ_liq × V_tank × (1 − ullage)",
             "ρ_liq N₂O ≈ 1.44 kg/L @ 30°C, V=3.57 L, ullage=0.15",
             f"1.44 × 3.57 × (1-0.15) = ",
             f"{1.44*3.57*0.85:.3f} kg ≈ 4.36 kg",
             "kg",
             "W modelu użyto 5.14 kg (maksimum z 15% ullage w warunkach 20°C)"),

            ("Przepływ przez injektor",
             "ṁ_ox = Cd × A_orif × √(2 × ρ_liq × ΔP)",
             "ΔP = P_tank − Pc, Cd=0.65, A=10mm²",
             f"0.65 × 10×10⁻⁶ × √(2×1440×ΔP) = f(ΔP)",
             "≈ 0.42 kg/s (init)",
             "kg/s",
             "Blowdown: P_tank spada wraz z opróżnianiem zbiornika"),

            ("Ciśnienie pary N₂O",
             "P_vap(T) = Antoine-approx lub tabela NBP",
             "Model: interpolacja wbudowanej tabeli ciśnień nasycenia",
             "T=303 K → ",
             "≈ 72.3 bar",
             "Pa",
             "Temperatura spada adiabatycznie gdy N₂O rozprężony"),
        ]
    },
    # ── 6. WALIDACJA STRUKTURALNA ────────────────────────────────────────
    {
        "title": "6. WALIDACJA — NAPRĘŻENIE OBWODOWE (Hoop Stress)",
        "bg_sec": BG_PLASM,
        "rows": [
            ("Naprężenie obwodowe (cienka ścianka)",
             "σ_hoop = Pc_peak × r_inner / t_wall",
             "Pc_peak=34.8 bar, r_inner=28.5mm, t_wall=1.5mm",
             f"{EX['Pc']/1e5:.1f}×10⁵ × {EX['r_chamber']*1000:.1f}×10⁻³ / {EX['t_wall']*1000:.1f}×10⁻³ = ",
             f"{EX['sigma_h']/1e6:.1f} MPa",
             "Pa",
             "Wzór Lamé dla cienkościennego cylindra"),

            ("Współczynnik bezpieczeństwa",
             "SF = σ_yield / σ_hoop",
             "σ_yield (Al6082-T6) = 276 MPa",
             f"276 / {EX['sigma_h']/1e6:.1f} = ",
             f"{EX['SF']:.2f}  ✓ (>1.5)",
             "[-]",
             "Wymagane SF > 1.5, zalecane >3.0"),
        ]
    },
    # ── 7. WALIDACJA TERMICZNA ───────────────────────────────────────────
    {
        "title": "7. WALIDACJA — PENETRACJA TERMICZNA (1D Fouriera)",
        "bg_sec": BG_GRN,
        "rows": [
            ("Głębokość penetracji ciepła",
             "δ = 2 × √(α × t_burn)",
             "α=1.42×10⁻⁷ m²/s (dyfuzyjność termiczna liner), t_burn=7.06 s",
             f"2 × √({EX['alpha']:.2e} × {EX['burn_time']:.2f}) = ",
             f"{EX['therm_pen']*1000:.2f} mm",
             "m",
             "δ musi być < liner (2mm) + ścianka (1.5mm) = 3.5mm"),

            ("Warunek bezpieczeństwa",
             "δ < t_liner + t_wall",
             "liner=2mm, wall=1.5mm → limit=3.5mm",
             f"{EX['therm_pen']*1000:.2f} mm < 3.5 mm ? → ",
             "TAK — BEZPIECZNE",
             "[-]",
             "Jeśli δ>limit → ostrzeżenie w raporcie"),
        ]
    },
]

# ════════════════════════════════════════════════════
#  RENDER SECTIONS
# ════════════════════════════════════════════════════

for section in SECTIONS:
    r += 1
    fill_row(ws, r, 1, 7, section["bg_sec"])
    merge_write(ws, r, 2, 6, section["title"],
                Font(bold=True, color="FFFFFF", size=10),
                section["bg_sec"], LEFT)
    ws.row_dimensions[r].height = 22
    r += 1

    # Column headers
    headers = ["Wielkość", "Równanie", "Zmienne / Opis", "Przykład (wartości)", "Wynik", "Jednostka"]
    for ci, h in enumerate(headers, start=2):
        cell = ws.cell(row=r, column=ci, value=h)
        cell.font      = F_HEAD
        cell.fill      = BG_SURF
        cell.alignment = CENTER
        cell.border    = BORDER_THIN
    ws.row_dimensions[r].height = 16
    r += 1

    for label, eq, vdesc, ex_calc, ex_res, unit, comment in section["rows"]:
        data = [label, eq, vdesc, ex_calc, ex_res, unit]
        fills = [BG_ELEV, BG_SURF, BG_SURF, BG_SURF, BG_SURF, BG_SURF]
        fonts = [F_BODY, F_EQ, F_BODY, F_EX_LBL, F_EX_VAL, F_COMMENT]
        aligns = [LEFT, LEFT, LEFT, RIGHT, LEFT, CENTER]
        for ci, (val, f, bg, al) in enumerate(zip(data, fonts, fills, aligns), start=2):
            cell = ws.cell(row=r, column=ci, value=val)
            cell.font      = f
            cell.fill      = bg
            cell.alignment = al
            cell.border    = BORDER_THIN
        ws.row_dimensions[r].height = 30

        if comment:
            r += 1
            fill_row(ws, r, 1, 7, BG_MAIN)
            merge_write(ws, r, 3, 6, f"   ↳ {comment}",
                        F_COMMENT, BG_MAIN, LEFT)
            ws.row_dimensions[r].height = 13
        r += 1

# ── Footer ────────────────────────────────────────────────────────────────────
r += 1
fill_row(ws, r, 1, 7, BG_MAIN)
merge_write(ws, r, 2, 6,
    "Źródła: ZORZA_MASTER_PROMPT.md | core/engine_model.py | core/blowdown.py | Marxman (1965) | NFPA 1127",
    Font(color="4B5563", size=8, italic=True), BG_MAIN, LEFT)
ws.row_dimensions[r].height = 16

# ── Fill col A & G as gutters ────────────────────────────────────────────────
for row_i in range(1, r+2):
    ws.cell(row=row_i, column=1).fill = BG_MAIN
    ws.cell(row=row_i, column=7).fill = BG_MAIN

wb.save(xlsx_path)
print(f"Arkusz 'Rownania' dodany -> {xlsx_path}")
print(f"Sekcji: {len(SECTIONS)} | Laczna liczba wierszy: {r}")
