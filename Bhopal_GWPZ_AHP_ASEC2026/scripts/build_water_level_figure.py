"""Seasonal groundwater-level figure + location table for the 15 monitoring locations (2022).

Inputs (real data only):
  data/Bhopal_2022_Water_Level_layer.csv      -> the 15 locations inside the city; pre-monsoon & November values
  data/Bhopal_groundwater_data_final.xlsx      -> 'January' sheet; January 2022 values matched to the 15
                                                  locations by exact coordinates
Outputs:
  figures/Fig_water_levels_2022_by_period.png
  data/derived_water_levels_15_locations_2022.csv
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
csv = pd.read_csv(ROOT / "data" / "Bhopal_2022_Water_Level_layer.csv")
# Chichli November 2022 (6.12 m) excluded by the authors: identical to the Berasia value in the November sheet
csv = csv[~(csv.Station.str.contains("Chichli") & csv.Period.str.startswith("Nov"))]
jan = pd.read_excel(ROOT / "data" / "Bhopal_groundwater_data_final.xlsx", sheet_name="January")


def key(la, lo):
    return (round(float(la), 5), round(float(lo), 5))


# one row per distinct location, ordered by first appearance in the layer file
locs = []
for _, r in csv.iterrows():
    k = key(r.Latitude, r.Longitude)
    if k not in [l["key"] for l in locs]:
        locs.append({"key": k, "Station": r.Station.replace(" Dug Well", "").replace(" Bore Well Piezometer", ""),
                     "Latitude": r.Latitude, "Longitude": r.Longitude})
rows = []
for i, l in enumerate(locs, 1):
    j = jan[[key(a, b) == l["key"] for a, b in zip(jan.Latitude, jan.Longitude)]].WL_mbgl.tolist()
    sub = csv[[key(a, b) == l["key"] for a, b in zip(csv.Latitude, csv.Longitude)]]
    pm = sub[sub.Period.str.startswith("Pre")].Water_Level_mbgl.tolist()
    nv = sub[sub.Period.str.startswith("Nov")].Water_Level_mbgl.tolist()
    rows.append({"Loc": f"L{i:02d}", "Station": l["Station"], "Latitude": l["Latitude"], "Longitude": l["Longitude"],
                 "Jan_2022": "; ".join(f"{v:g}" for v in j), "PreMonsoon_2022": "; ".join(f"{v:g}" for v in pm),
                 "Nov_2022": "; ".join(f"{v:g}" for v in nv), "_j": j, "_p": pm, "_n": nv})
df = pd.DataFrame(rows)
df.drop(columns=["_j", "_p", "_n"]).to_csv(ROOT / "data" / "derived_water_levels_15_locations_2022.csv", index=False)

# ---- figure (dataviz reference palette, light mode; 3 categorical slots validate all-pairs)
SURFACE, PAGE, INK, INK2, GRID = "#ffffff", "#ffffff", "#191919", "#666666", "#e6e6e6"
COL = ["#257de0", "#f47230", "#00b894"]
plt.rcParams.update({"font.family": "Inter", "font.size": 11, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2})
fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=400, facecolor=PAGE)
ax.set_facecolor(SURFACE)
for s in ("top", "right", "bottom"):
    ax.spines[s].set_visible(False)
ax.spines["left"].set_color(GRID)
periods = ["January 2022", "Pre-monsoon 2022", "November 2022"]
x = {0: 0, 1: 1, 2: 2}
rng = np.random.default_rng(7)  # horizontal jitter only, for legibility of overlapping markers
pos = {}  # (row index, period, value index) -> x position, shared by markers and connectors
for i, r in enumerate(rows):
    for p, field in enumerate(["_j", "_p", "_n"]):
        for k, _ in enumerate(r[field]):
            pos[(i, p, k)] = p + rng.uniform(-0.08, 0.08)
# connectors for locations observed in more than one period (period mean of that location)
for i, r in enumerate(rows):
    pts = [(np.mean([pos[(i, p, k)] for k in range(len(v))]), float(np.mean(v)))
           for p, v in enumerate([r["_j"], r["_p"], r["_n"]]) if v]
    if len(pts) > 1:
        ax.plot([q for q, _ in pts], [v for _, v in pts], color="#bdbdbd", lw=1.2, zorder=1)
stats = []
for p, field in enumerate(["_j", "_p", "_n"]):
    xs = [pos[(i, p, k)] for i, r in enumerate(rows) for k in range(len(r[field]))]
    vals = [v for r in rows for v in r[field]]
    ax.scatter(xs, vals, s=70, color=COL[p], edgecolor=SURFACE, linewidth=1.5, zorder=3)
    m = float(np.mean(vals))
    ax.plot([p - 0.22, p + 0.22], [m, m], color=INK, lw=2, zorder=4, solid_capstyle="round")
    ax.text(p + 0.26, m, f"mean {m:.2f} m\n(n = {len(vals)})", va="center", fontsize=10.5, color=INK,
            bbox=dict(fc=SURFACE, ec="none", pad=1.5), zorder=5)
    stats.append((periods[p], len(vals), m, min(vals), max(vals)))
ax.set_xticks([0, 1, 2], periods, fontsize=11.5)
ax.set_xlim(-0.5, 2.75)
ax.invert_yaxis()
ax.set_ylim(9, 0)
ax.set_ylabel("Depth to groundwater (m bgl)")
ax.yaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.tick_params(length=0)
ax.text(0.0, 1.04, "Observed depth to groundwater at the 15 monitoring locations inside Bhopal city, 2022",
        transform=ax.transAxes, fontsize=13, weight="semibold")
fig.text(0.01, 0.015, "Grey lines join the same location across periods (7 wells observed in January and pre-monsoon; "
         "1 also in November). Points jittered horizontally only.\nSource: authors’ 2022 water-level layer and "
         "January sheet of the groundwater workbook; January values matched to the locations by coordinates.",
         fontsize=9, color=INK2)
fig.subplots_adjust(left=0.09, right=0.98, top=0.88, bottom=0.17)
out = ROOT / "figures" / "Fig_water_levels_2022_by_period.png"
fig.savefig(out, dpi=400, facecolor=PAGE)
for s in stats:
    print("%-17s n=%2d mean=%.2f min=%.2f max=%.2f" % s)
print("saved", out)
