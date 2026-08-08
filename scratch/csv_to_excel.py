"""
Convert doe_results.csv -> doe_results.xlsx
Każda wartość w oddzielnej kolumnie, nagłówki pogrubione, kolumny autodopasowane.
"""

import sys, csv
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]
csv_path  = project_root / "results" / "doe_results.csv"
xlsx_path = project_root / "results" / "doe_results.xlsx"

# ── Try openpyxl (built-in in many Python envs) ─────────────────────────────
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "-q"])
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

# ── Read CSV ─────────────────────────────────────────────────────────────────
with open(csv_path, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

print(f"Wczytano {len(rows)} wierszy, {len(fieldnames)} kolumn.")

# ── Column order & Polish headers ────────────────────────────────────────────
COLUMNS = [
    ("run_id",              "Run ID"),
    ("ox_mass_kg",          "Masa N2O [kg]"),
    ("orifice_mm2",         "Pole otworu [mm²]"),
    ("grain_length_mm",     "Dlugosc ziarna [mm]"),
    ("fuel_density_kgm3",   "Gęstosc paliwa [kg/m³]"),
    ("ullage_frac",         "Ullage [-]"),
    ("total_impulse_Ns",    "Impuls calkowity [N·s]"),
    ("burn_time_s",         "Czas spalania [s]"),
    ("peak_thrust_N",       "Ciag szczytowy [N]"),
    ("avg_thrust_N",        "Ciag sredni [N]"),
    ("avg_isp_s",           "Isp sredni [s]"),
    ("avg_OF",              "O/F sredni [-]"),
    ("min_OF",              "O/F min [-]"),
    ("max_OF",              "O/F max [-]"),
    ("avg_Pc_bar",          "Pc srednie [bar]"),
    ("peak_Pc_bar",         "Pc szczytowe [bar]"),
    ("tank_p_init_bar",     "P butli — poczatkowe [bar]"),
    ("tank_p_avg_bar",      "P butli — srednie [bar]"),
    ("tank_p_final_bar",    "P butli — koncowe [bar]"),
    ("nfpa_class",          "Klasa NFPA"),
    ("struct_sf",           "Wspol. bezp. (SF)"),
    ("struct_pass",         "Struktura OK?"),
    ("thermal_pen_mm",      "Penetracja term. [mm]"),
    ("thermal_pass",        "Termika OK?"),
    ("overall_pass",        "Wynik ogolny"),
    ("error",               "Blad"),
]

# ── Workbook ─────────────────────────────────────────────────────────────────
wb = Workbook()
ws = wb.active
ws.title = "DOE Results"

# Colours
HDR_FILL  = PatternFill("solid", fgColor="0A0E1A")
HDR_FONT  = Font(bold=True, color="F97316", size=10)  # accent-fire orange
PASS_FILL = PatternFill("solid", fgColor="052E16")    # dark green
FAIL_FILL = PatternFill("solid", fgColor="450A0A")    # dark red
ALT_FILL  = PatternFill("solid", fgColor="111827")    # dark row
NRM_FILL  = PatternFill("solid", fgColor="1C2333")    # elevated row
PASS_FONT = Font(color="22C55E", bold=True)
FAIL_FONT = Font(color="EF4444", bold=True)
CENTER    = Alignment(horizontal="center", vertical="center")
thin      = Side(style="thin", color="374151")
BORDER    = Border(left=thin, right=thin, top=thin, bottom=thin)

# ── Header row ───────────────────────────────────────────────────────────────
for col_idx, (key, label) in enumerate(COLUMNS, start=1):
    cell = ws.cell(row=1, column=col_idx, value=label)
    cell.font      = HDR_FONT
    cell.fill      = HDR_FILL
    cell.alignment = CENTER
    cell.border    = BORDER

ws.row_dimensions[1].height = 32
ws.freeze_panes = "A2"

# ── Data rows ─────────────────────────────────────────────────────────────────
for row_idx, row in enumerate(rows, start=2):
    bg = NRM_FILL if row_idx % 2 == 0 else ALT_FILL
    for col_idx, (key, _) in enumerate(COLUMNS, start=1):
        raw = row.get(key, "")
        # Try numeric conversion
        try:
            value = int(raw) if raw.lstrip("-").isdigit() else float(raw)
        except (ValueError, AttributeError):
            value = raw

        cell = ws.cell(row=row_idx, column=col_idx, value=value)
        cell.alignment = CENTER
        cell.border    = BORDER

        # Pass/Fail colouring
        if key in ("struct_pass", "thermal_pass", "overall_pass"):
            if str(value).upper() == "PASS":
                cell.fill = PASS_FILL
                cell.font = PASS_FONT
            elif str(value).upper() == "FAIL":
                cell.fill = FAIL_FILL
                cell.font = FAIL_FONT
            else:
                cell.fill = bg
        else:
            cell.fill = bg

    ws.row_dimensions[row_idx].height = 18

# ── Auto-fit column widths ────────────────────────────────────────────────────
for col_idx, (key, label) in enumerate(COLUMNS, start=1):
    col_letter = get_column_letter(col_idx)
    max_len = len(label)
    for row in rows:
        val = str(row.get(key, ""))
        if len(val) > max_len:
            max_len = len(val)
    ws.column_dimensions[col_letter].width = min(max_len + 3, 22)

# ── Save ──────────────────────────────────────────────────────────────────────
wb.save(xlsx_path)
print(f"Zapisano -> {xlsx_path}")
print(f"Wierszy danych: {len(rows)} | Kolumn: {len(COLUMNS)}")
