"""Analytical dashboard for the Bhopal AHP-GIS groundwater potential zone (GWPZ) paper.

Every number plotted is read directly from data/UWPZ.xlsx (Sheet1 tables and the
QGIS band statistics pasted in Sheet2). Nothing is simulated.

Palette follows the dataviz skill reference instance (validated with
scripts/validate_palette.js): ordinal blue ramp 250-650 for the five GWPZ classes,
categorical slots 1-2 (blue/orange) for aquifer vs thickness, blue<->red diverging
with grey midpoint for the pairwise-comparison matrix.

Run:  python3 scripts/build_uwpz_dashboard.py   (from the project folder)
"""
import math
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import FancyBboxPatch
import numpy as np
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "data" / "UWPZ.xlsx"
OUT = ROOT / "figures" / "Fig_UWPZ_analytical_dashboard.png"

# ---- palette (light mode, reference instance) --------------------------------
SURFACE, PAGE = "#ffffff", "#f9f9f9"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
ORDINAL = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0f4a96"]  # Very Low -> Very High
CAT1, CAT2 = "#257de0", "#f47230"
DIV = LinearSegmentedColormap.from_list("div", ["#ec4647", "#efefef", "#257de0"])

plt.rcParams.update({
    "font.family": "Inter", "font.size": 11, "text.color": INK,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.titleweight": "semibold", "axes.titlesize": 13,
    "axes.titlelocation": "left", "axes.titlepad": 10,
})

# ---- read workbook --------------------------------------------------------------
wb = openpyxl.load_workbook(XLSX, data_only=True)
rows = [r for r in wb["Sheet1"].iter_rows(values_only=True)]


def block(header0):
    """Return the rows following the row whose first cell == header0, until a blank/new header."""
    i = next(k for k, r in enumerate(rows) if r[0] == header0)
    out = []
    for r in rows[i + 1:]:
        if r[0] is None or isinstance(r[0], str) and r[0] in (
                "Value", "Criterion", "Criteria", "Thickness Class", "Aquifer Class"):
            break
        out.append(r)
    return out


gwpz = [r for r in block("Groundwater Potential") if isinstance(r[1], int)]
cls_names = [r[0] for r in gwpz]
px = np.array([r[2] for r in gwpz], float)
area_km2 = px * 900 / 1e6            # 30 m x 30 m cells (Value / Area(m2) table: 1 px = 900 m2)
pct = px / px.sum() * 100
zero_px = next(r for r in block("Value") if r[0] == 0)[1]

thk = [r for r in block("Thickness Class") if isinstance(r[0], int)]
aqf = [r for r in block("Aquifer Class") if isinstance(r[0], int)]
thk_pct = np.array([r[3] for r in thk], float)
aqf_pct = np.array([r[3] for r in aqf], float)

crit = block("Criteria")
labels = [r[0] for r in crit]
n = len(labels)
A = np.ones((n, n))
for i, r in enumerate(crit):
    for j in range(i + 1):
        v = float(r[j + 1])
        A[i, j], A[j, i] = v, 1.0 / v

stats, cur = {}, None
for (v,) in wb["Sheet2"].iter_rows(values_only=True, max_col=1):
    if v is None:
        continue
    m = re.match(r"STATISTICS_(\w+)=(.*)", v)
    if m:
        if m.group(1) != "APPROXIMATE":
            stats[cur][m.group(1)] = float(m.group(2))
    else:
        cur = v.strip()
        stats[cur] = {}

# ---- figure ------------------------------------------------------------------------
fig = plt.figure(figsize=(12.5, 9.6), dpi=400, facecolor=PAGE)
gs = fig.add_gridspec(3, 2, height_ratios=[0.55, 1.35, 1.55], hspace=0.62, wspace=0.3,
                      left=0.1, right=0.97, top=0.885, bottom=0.135)
gs_low = gs[2, :].subgridspec(1, 2, wspace=0.62, width_ratios=[1.0, 1.0])
fig.text(0.03, 0.958, "Urban groundwater potential zones (GWPZ), Bhopal — analytical summary",
         fontsize=19, weight="semibold", color=INK)
fig.text(0.03, 0.928, "AHP-GIS weighted overlay; all values read from the UWPZ raster statistics workbook "
         "(30 m GWPZ grid; 0-valued background excluded)", fontsize=11, color=INK2)

# KPI tiles
kpis = [
    (f"{area_km2.sum():.2f} km²", "Valid GWPZ area", f"{int(px.sum()):,} pixels × 900 m²"),
    (f"{pct[3] + pct[4]:.2f}%", "High + Very High potential", f"{area_km2[3] + area_km2[4]:.2f} km²"),
    (f"{pct[0] + pct[1]:.2f}%", "Low + Very Low potential", f"{area_km2[0] + area_km2[1]:.2f} km²"),
    (f"{aqf_pct[3] + aqf_pct[4]:.2f}%", "Aquifer classes 4–5",
     f"vs thickness classes 4–5: {thk_pct[3] + thk_pct[4]:.2f}%"),
]
kax = fig.add_axes([0.03, 0.775, 0.94, 0.115]); kax.axis("off")
for k, (big, lab, sub) in enumerate(kpis):
    x0 = k * 0.25 + 0.005
    kax.add_patch(FancyBboxPatch((x0, 0.02), 0.235, 0.96, boxstyle="round,pad=0,rounding_size=0.04",
                                 transform=kax.transAxes, fc=SURFACE, ec=GRID, lw=1))
    kax.text(x0 + 0.018, 0.78, lab, transform=kax.transAxes, fontsize=11.5, color=INK2, va="center")
    kax.text(x0 + 0.018, 0.46, big, transform=kax.transAxes, fontsize=21, weight="semibold", va="center")
    kax.text(x0 + 0.018, 0.14, sub, transform=kax.transAxes, fontsize=10, color=INK2, va="center")


def style(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)


# (a) GWPZ class area
ax = fig.add_subplot(gs[1, 0]); style(ax)
y = np.arange(5)
ax.barh(y, area_km2, color=ORDINAL, height=0.62, edgecolor=SURFACE, linewidth=2)
for yi, a, p in zip(y, area_km2, pct):
    ax.text(a + 2, yi, f"{a:.2f} km²  ·  {p:.2f}%", va="center", fontsize=11, color=INK)
ax.set_yticks(y, cls_names); ax.set_xlim(0, 175)
ax.set_xlabel("Area (km²)")
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_title("(a) Area by groundwater-potential class")

# (b) aquifer vs thickness classes
ax = fig.add_subplot(gs[1, 1]); style(ax)
x = np.arange(1, 6); w = 0.38
b1 = ax.bar(x - w / 2 - 0.01, aqf_pct, w, color=CAT1, label="Aquifer (type) class", edgecolor=SURFACE, lw=2)
b2 = ax.bar(x + w / 2 + 0.01, thk_pct, w, color=CAT2, label="Aquifer-thickness class", edgecolor=SURFACE, lw=2)
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.2f}",
                ha="center", fontsize=9.5, color=INK)
ax.set_xticks(x, [f"Class {i}" for i in x]); ax.set_ylim(0, 66)
ax.set_ylabel("Share of valid layer area (%)")
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper left", ncol=2, fontsize=10.5, borderaxespad=0.1)
ax.set_title("(b) Aquifer layers: reclassified class shares")
ax.set_xlabel("Class (1 = least, 5 = most favourable)")

# (c) pairwise comparison matrix
ax = fig.add_subplot(gs_low[0, 0])
L = np.log(A) / np.log(9)
im = ax.imshow(L, cmap=DIV, norm=TwoSlopeNorm(0, -1, 1))
short = ["DEM", "Slope", "Drainage", "Rainfall", "Thickness", "Aquifer\n(DEP)"]
ax.set_xticks(range(n), short, fontsize=10, rotation=35, ha="right"); ax.set_yticks(range(n), short, fontsize=10)
for i in range(n):
    for j in range(n):
        v = A[i, j]
        t = f"{v:.3g}" if v >= 1 else f"{v:.2f}"
        ax.text(j, i, t, ha="center", va="center", fontsize=10,
                color="white" if abs(L[i, j]) > 0.62 else INK)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xticks(np.arange(-.5, n), minor=True); ax.set_yticks(np.arange(-.5, n), minor=True)
ax.grid(which="minor", color=SURFACE, lw=2); ax.tick_params(which="minor", length=0)
cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02, ticks=[-1, 0, 1])
cb.ax.set_yticklabels(["column ≥9×", "equal", "row ≥9×"], fontsize=9)
cb.outline.set_visible(False)
ax.set_title("(c) AHP pairwise comparison matrix\n     (row vs column, Saaty 1–9)", fontsize=12.5)

# (d) per-layer class statistics
ax = fig.add_subplot(gs_low[0, 1]); style(ax)
order = [("SLOPE", "Slope"), ("DISTANCE TO DRAINAGE", "Distance to drainage"), ("RAINFALL", "Rainfall"),
         ("THICKNESS", "Aquifer thickness"), ("AQUIFER", "Aquifer type"), ("AHP", "GWPZ (AHP output)")]
yy = np.arange(len(order))[::-1]
for yi, (key, nm) in zip(yy, order):
    s = stats[key]
    c = CAT2 if key == "AHP" else CAT1
    ax.plot([s["MEAN"] - s["STDDEV"], s["MEAN"] + s["STDDEV"]], [yi, yi], color=c, lw=2, solid_capstyle="round")
    ax.plot(s["MEAN"], yi, "o", ms=9, color=c, mec=SURFACE, mew=2)
    ax.text(5.55, yi, f"{s['MEAN']:.2f} ± {s['STDDEV']:.2f}", va="center", fontsize=10.5, color=INK)
ax.set_yticks(yy, [o[1] for o in order]); ax.set_xlim(0.5, 6.6); ax.set_xticks([1, 2, 3, 4, 5])
ax.set_xlabel("Reclassified class code")
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_title("(d) Reclassified layer statistics\n     (class code, mean ± 1 SD)", fontsize=12.5)

fig.text(0.03, 0.045, f"Source: authors' QGIS outputs (UWPZ.xlsx). 0-valued GWPZ pixels excluded: {zero_px} px "
         f"({zero_px * 900 / 1e6:.3f} km²). Aquifer/thickness layers are on ~1.02 km cells (coarse WRIS source grid);\n"
         "matrix entries shown as recorded (0.3 ≈ 1/3).", fontsize=9.5, color=INK2, va="bottom")
fig.text(0.03, 0.012, "Panel (d): statistics of 1–5 class codes describe the coding, not physical quantities;\n"
         "DEM omitted because its band statistics include 0-valued background (valid = 100%).",
         fontsize=9.5, color=INK2, va="bottom")
OUT.parent.mkdir(exist_ok=True)
fig.savefig(OUT, dpi=400, facecolor=PAGE)
print("saved", OUT, "| areas", area_km2.round(2), "| pct", pct.round(2))
