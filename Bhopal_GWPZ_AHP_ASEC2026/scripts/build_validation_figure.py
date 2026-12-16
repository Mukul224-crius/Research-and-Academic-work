"""Figure: observed depth to groundwater vs GWPZ class at the monitoring wells (N = 24 observations, 15 locations).

Inputs (real data only): data/wells_sampled_GWPZ_class_2022.csv (QGIS 'Sample raster values' output) plus the
January readings at the pre-monsoon/November locations (same list as scripts/validation_stats.py).
Output: figures/Fig_validation_depth_vs_GWPZ_class.png
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
s = pd.read_csv(ROOT / "data" / "wells_sampled_GWPZ_class_2022.csv")
s = s[s.Station_ID != "N01"]
cls = {(round(a, 5), round(b, 5)): c for a, b, c in zip(s.Latitude, s.Longitude, s.GWPZ_class)}
extra = [(23.21389, 77.475, 2.8), (23.21389, 77.475, 1.8), (23.23056, 77.40667, 3.6), (23.26611, 77.39833, 1.8),
         (23.26667, 77.43333, 1.0), (23.27667, 77.37639, 1.6), (23.27833, 77.40444, 2.8), (23.20889, 77.37556, 2.6),
         (23.16111, 77.46889, 5.6)]
e = pd.DataFrame([dict(Period="Jan-22", Latitude=a, Longitude=b, Water_Level_mbgl=w,
                       GWPZ_class=cls[(round(a, 5), round(b, 5))]) for a, b, w in extra])
d = pd.concat([s, e], ignore_index=True)
d["per"] = d.Period.str[:3].map({"Jan": 0, "Pre": 1, "Nov": 2})
assert len(d) == 24 and d.per.notna().all()
x, y = d.GWPZ_class.values.astype(float), d.Water_Level_mbgl.values
lr = stats.linregress(x, y); rho, p = stats.spearmanr(x, y)

SURFACE, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
COL = ["#257de0", "#f47230", "#00b894"]
LAB = ["January 2022", "Pre-monsoon 2022", "November 2022"]
plt.rcParams.update({"font.family": "Inter", "font.size": 12, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2})
fig, ax = plt.subplots(figsize=(9.0, 5.4), dpi=400, facecolor=SURFACE)
for sp in ("top", "right", "bottom"):
    ax.spines[sp].set_visible(False)
ax.spines["left"].set_color(GRID)
rng = np.random.default_rng(3)
for k in range(3):
    m = d.per == k
    ax.scatter(d.GWPZ_class[m] + rng.uniform(-0.13, 0.13, m.sum()), d.Water_Level_mbgl[m], s=80, color=COL[k],
               edgecolor=SURFACE, linewidth=1.5, zorder=3, label=f"{LAB[k]} (n = {m.sum()})")
g = d.groupby("GWPZ_class").Water_Level_mbgl.agg(["mean", "count"])
for c, row in g.iterrows():
    ax.plot([c - 0.28, c + 0.28], [row["mean"]] * 2, color=INK, lw=2.2, zorder=4, solid_capstyle="round")
    ax.text(c + 0.31, row["mean"], f"{round(row['mean'] + 1e-9, 2):.2f} m\n(n = {int(row['count'])})", va="center", fontsize=10.5,
            bbox=dict(fc=SURFACE, ec="none", pad=1), zorder=5)
xx = np.array([0.7, 5.3])
ax.plot(xx, lr.intercept + lr.slope * xx, color=INK2, lw=1.4, ls="--", zorder=2,
        label=f"OLS fit: depth = {lr.intercept:.2f} − {abs(lr.slope):.2f} × class (R² = {lr.rvalue**2:.3f})")
ax.set_xticks([1, 2, 3, 4, 5], ["Very low\n(1)", "Low\n(2)", "Moderate\n(3)", "High\n(4)", "Very high\n(5)"])
ax.set_xlim(0.5, 5.8)
ax.invert_yaxis(); ax.set_ylim(8.5, 0)
ax.set_ylabel("Depth to groundwater (m bgl)")
ax.set_xlabel("GWPZ class at the well location")
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
ax.legend(loc="lower left", frameon=False, fontsize=10.5)
fig.subplots_adjust(left=0.09, right=0.98, top=0.97, bottom=0.16)
out = ROOT / "figures" / "Fig_validation_depth_vs_GWPZ_class.png"
fig.savefig(out, dpi=400, facecolor=SURFACE)
print(f"rho={rho:.3f} p={p:.3f} R2={lr.rvalue**2:.3f}", g.round(2).to_dict(), "saved", out)
