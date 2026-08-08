"""
DOE Trade-off Plot — Total Impulse vs O/F Ratio
================================================
Reads results/doe_results.csv and produces:
  1. Scatter: Total Impulse vs avg O/F  (coloured by orifice area)
  2. Scatter: Total Impulse vs avg O/F  (coloured by ox mass)
  3. Bar: min/max O/F per run (top 20 by impulse)

Output: results/doe_tradeoff.png
"""

import sys
from pathlib import Path
import csv

project_root = Path(__file__).resolve().parents[1]
csv_path = project_root / "results" / "doe_results.csv"
out_path  = project_root / "results" / "doe_tradeoff.png"

# ── Load CSV ────────────────────────────────────────────────────────────────
rows = []
with open(csv_path, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for r in reader:
        if r["error"]:
            continue
        try:
            rows.append({
                "run_id":       int(r["run_id"]),
                "ox_kg":        float(r["ox_mass_kg"]),
                "orifice":      float(r["orifice_mm2"]),
                "grain_l":      float(r["grain_length_mm"]),
                "impulse":      float(r["total_impulse_Ns"]),
                "burn_time":    float(r["burn_time_s"]),
                "avg_OF":       float(r["avg_OF"]),
                "min_OF":       float(r["min_OF"]),
                "max_OF":       float(r["max_OF"]),
                "avg_Pc":       float(r["avg_Pc_bar"]),
                "peak_Pc":      float(r["peak_Pc_bar"]),
                "avg_isp":      float(r["avg_isp_s"]),
                "struct_sf":    float(r["struct_sf"]) if r["struct_sf"] not in ("N/A","ERROR") else None,
                "overall_pass": r["overall_pass"],
            })
        except (ValueError, KeyError):
            pass

if not rows:
    print("No valid rows found in CSV. Run doe_runner.py first.")
    sys.exit(1)

print(f"Loaded {len(rows)} valid runs from {csv_path}")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np

# ── Colour maps ─────────────────────────────────────────────────────────────
ori_levels  = sorted({r["orifice"] for r in rows})
ox_levels   = sorted({r["ox_kg"]   for r in rows})
grain_levels= sorted({r["grain_l"] for r in rows})

ori_cmap  = plt.get_cmap("plasma", len(ori_levels))
ox_cmap   = plt.get_cmap("viridis", len(ox_levels))
grain_cmap= plt.get_cmap("cool",   len(grain_levels))

ori_color   = {v: ori_cmap(i)   for i, v in enumerate(ori_levels)}
ox_color    = {v: ox_cmap(i)    for i, v in enumerate(ox_levels)}
grain_color = {v: grain_cmap(i) for i, v in enumerate(grain_levels)}

impulse_arr = np.array([r["impulse"] for r in rows])
of_arr      = np.array([r["avg_OF"]  for r in rows])
min_of_arr  = np.array([r["min_OF"]  for r in rows])
max_of_arr  = np.array([r["max_OF"]  for r in rows])
pass_mask   = np.array([r["overall_pass"] == "PASS" for r in rows])

# ── Figure ───────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(18, 14))
fig.patch.set_facecolor("#0A0E1A")

ax_title = "DOE — Orzeł 7 Hybrid  |  Total Impulse vs O/F  |  ρ_fuel = 900 kg/m³  |  ullage = 15 %"
fig.suptitle(ax_title, color="white", fontsize=13, y=0.99)

gs = fig.add_gridspec(2, 2, hspace=0.38, wspace=0.30,
                       left=0.07, right=0.95, top=0.95, bottom=0.07)

BG  = "#111827"
ACC = "#F97316"
SKY = "#3B82F6"
PLM = "#8B5CF6"
GRN = "#22C55E"
RED = "#EF4444"

def style_ax(ax):
    ax.set_facecolor(BG)
    for spine in ax.spines.values():
        spine.set_edgecolor("#374151")
    ax.tick_params(colors="#9CA3AF", labelsize=9)
    ax.xaxis.label.set_color("#D1D5DB")
    ax.yaxis.label.set_color("#D1D5DB")
    ax.title.set_color("white")
    ax.grid(True, color="#1F2937", linewidth=0.7, linestyle="--")

# ── Plot 1 — Impulse vs avg O/F, coloured by orifice area ──────────────────
ax1 = fig.add_subplot(gs[0, 0])
style_ax(ax1)
for r in rows:
    marker = "o" if r["overall_pass"] == "PASS" else "x"
    mew = 0 if marker == "o" else 1.5
    ax1.scatter(r["avg_OF"], r["impulse"],
                color=ori_color[r["orifice"]], s=60,
                marker=marker, linewidths=mew, alpha=0.85, zorder=3)
# Legend
for v in ori_levels:
    ax1.scatter([], [], color=ori_color[v], s=60, label=f"A={v:.2f} mm²")
ax1.scatter([], [], color="white", marker="x", s=50, label="Validation FAIL")
ax1.legend(framealpha=0.2, labelcolor="white", fontsize=8, loc="upper right")
ax1.set_xlabel("Avg O/F ratio")
ax1.set_ylabel("Total Impulse (N·s)")
ax1.set_title("Impulse vs O/F — by Orifice Area")

# ── Plot 2 — Impulse vs avg O/F, coloured by ox mass ───────────────────────
ax2 = fig.add_subplot(gs[0, 1])
style_ax(ax2)
for r in rows:
    marker = "o" if r["overall_pass"] == "PASS" else "x"
    mew = 0 if marker == "o" else 1.5
    ax2.scatter(r["avg_OF"], r["impulse"],
                color=ox_color[r["ox_kg"]], s=60,
                marker=marker, linewidths=mew, alpha=0.85, zorder=3)
for v in ox_levels:
    ax2.scatter([], [], color=ox_color[v], s=60, label=f"m_ox={v:.2f} kg")
ax2.scatter([], [], color="white", marker="x", s=50, label="Validation FAIL")
ax2.legend(framealpha=0.2, labelcolor="white", fontsize=8, loc="upper right")
ax2.set_xlabel("Avg O/F ratio")
ax2.set_ylabel("Total Impulse (N·s)")
ax2.set_title("Impulse vs O/F — by Oxidizer Mass")

# ── Plot 3 — min/max O/F error-bar, sorted by Impulse (top 27) ─────────────
ax3 = fig.add_subplot(gs[1, :])
style_ax(ax3)

# Sort by impulse descending, take all runs
sorted_rows = sorted(rows, key=lambda r: r["impulse"], reverse=True)
labels      = [f"R{r['run_id']:03d}\nox={r['ox_kg']:.1f}\nori={r['orifice']:.1f}\nL={r['grain_l']:.0f}"
               for r in sorted_rows]
x_pos    = np.arange(len(sorted_rows))
avg_of   = np.array([r["avg_OF"] for r in sorted_rows])
min_of   = np.array([r["min_OF"] for r in sorted_rows])
max_of   = np.array([r["max_OF"] for r in sorted_rows])
err_lo   = avg_of - min_of
err_hi   = max_of - avg_of

bar_colors = [GRN if r["overall_pass"] == "PASS" else RED for r in sorted_rows]

ax3.bar(x_pos, avg_of, color=[(*matplotlib.colors.to_rgb(c), 0.35) for c in bar_colors],
        zorder=2, label="avg O/F")
ax3.errorbar(x_pos, avg_of, yerr=[err_lo, err_hi],
             fmt="none", ecolor="#F59E0B", capsize=4, linewidth=1.2, zorder=4,
             label="min / max O/F range")

# Annotate impulse on top
for i, r in enumerate(sorted_rows):
    ax3.text(i, max_of[i] + 0.08, f"{r['impulse']:.0f}Ns",
             ha="center", va="bottom", fontsize=6.5, color="#9CA3AF", rotation=90)

# Pass/fail dot
for i, r in enumerate(sorted_rows):
    col = GRN if r["overall_pass"] == "PASS" else RED
    ax3.scatter(i, min_of[i] - 0.05, marker="^" if r["overall_pass"] == "PASS" else "v",
                color=col, s=28, zorder=5)

ax3.set_xticks(x_pos)
ax3.set_xticklabels(labels, fontsize=5.5, color="#9CA3AF")
ax3.set_ylabel("O/F ratio")
ax3.set_title("O/F Range (min / avg / max) per Run — sorted by Total Impulse (highest → lowest)")
ax3.legend(framealpha=0.2, labelcolor="white", fontsize=8, loc="upper right")

# ── Save ────────────────────────────────────────────────────────────────────
plt.savefig(out_path, dpi=160, bbox_inches="tight", facecolor=fig.get_facecolor())
print(f"Plot saved -> {out_path}")
