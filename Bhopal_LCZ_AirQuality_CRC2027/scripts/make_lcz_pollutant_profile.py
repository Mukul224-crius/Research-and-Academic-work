"""Per-LCZ profile of six satellite air-quality variables, Bhopal 2018.
Input : data/Bhopal_AQ_2018_by_LCZ_GEE.csv (FINAL GEE grouped zonal export, 100 m grid)
Output: data/LCZ_pollutant_profile_2018.csv
        figures/Fig_LCZ_pollutant_heatmap.png  (% difference from city mean)
        figures/Fig_LCZ_pollutant_bars.png     (absolute means +/- SD, 6 panels)
"""
import pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

ROOT = pathlib.Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data/Bhopal_AQ_2018_by_LCZ_GEE.csv")

VARS = [  # (csv variable, short label, unit)
    ("NO2_umol_m2_syn2018annual", "NO$_2$", "µmol m$^{-2}$"),
    ("CO_mmol_m2_syn2018annual", "CO", "mmol m$^{-2}$"),
    ("SO2_umol_m2_syn2018annual", "SO$_2$", "µmol m$^{-2}$"),
    ("O3_DU_syn2018annual", "O$_3$", "DU"),
    ("PM25_ugm3_2018", "PM$_{2.5}$", "µg m$^{-3}$"),
    ("AOD550_2018", "AOD$_{550}$", "unitless"),
]
LCZ_NAME = {2: "2 Compact midrise", 3: "3 Compact low-rise", 5: "5 Open midrise",
            6: "6 Open low-rise", 8: "8 Large low-rise", 9: "9 Sparsely built",
            11: "A Dense trees", 12: "B Scattered trees", 13: "C Bush, scrub",
            14: "D Low plants", 15: "E Bare rock/paved", 16: "F Bare soil/sand",
            17: "G Water"}
LCZ_COL = {2: "#d10000", 3: "#ff0000", 5: "#ff6600", 6: "#ff9955", 8: "#bcbcbc",
           9: "#ffccaa", 11: "#006a00", 12: "#00aa00", 13: "#648525", 14: "#b9db79",
           15: "#000000", 16: "#fbf7ae", 17: "#6a6aff"}
lczs = sorted(LCZ_NAME)

rows = []
for v, lab, unit in VARS:
    s = d[d.variable == v].set_index("LCZ")
    city = np.average(s["mean"], weights=s["count"])  # area-weighted city mean
    for z in lczs:
        m, sd, n = s.loc[z, ["mean", "stdDev", "count"]]
        rows.append(dict(variable=v, label=lab, unit=unit, LCZ=z, LCZ_name=LCZ_NAME[z],
                         pixels=int(n), area_km2=n * 0.01, mean=m, sd=sd,
                         city_mean=city, pct_diff=100 * (m - city) / city))
prof = pd.DataFrame(rows)
out = prof.copy(); out["label"] = out["variable"].str.split("_").str[0]
out.round(4).to_csv(ROOT / "data/LCZ_pollutant_profile_2018.csv", index=False)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.edgecolor": "#666666", "axes.labelcolor": "#191919",
                     "xtick.color": "#191919", "ytick.color": "#191919"})
FIG = ROOT / "figures"

# ---------- Figure 1: heatmap of % difference from area-weighted city mean ----------
pct = prof.pivot(index="LCZ", columns="label", values="pct_diff")[[l for _, l, _ in VARS]]
cmap = LinearSegmentedColormap.from_list("div", ["#1757ac", "#84b9f3", "#efefef", "#f59a9a", "#c42b2c"])
LIM = 15
fig, ax = plt.subplots(figsize=(6.3, 5.6))
im = ax.imshow(np.clip(pct.values, -LIM, LIM), cmap=cmap, norm=TwoSlopeNorm(0, -LIM, LIM), aspect="auto")
for i in range(pct.shape[0]):
    for j in range(pct.shape[1]):
        v = pct.values[i, j]
        ax.text(j, i, f"{0.0 if abs(v) < 0.05 else v:+.1f}", ha="center", va="center", fontsize=8,
                color="#ffffff" if abs(v) > 0.7 * LIM else "#191919")
ax.set_xticks(range(len(VARS)), [l for _, l, _ in VARS])
ax.xaxis.tick_top()
n = prof[prof.variable == VARS[0][0]].set_index("LCZ")["pixels"]
ax.set_yticks(range(len(lczs)), [f"{LCZ_NAME[z]}  (n={n[z]})" for z in lczs])
ax.set_xticks(np.arange(-.5, len(VARS)), minor=True); ax.set_yticks(np.arange(-.5, len(lczs)), minor=True)
ax.grid(which="minor", color="#ffffff", lw=2); ax.tick_params(which="minor", length=0)
for s in ax.spines.values(): s.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02, extend="both")
cb.set_label("% difference from Bhopal area-weighted mean (colour capped at ±15%)")
ax.set_title("Satellite air-quality variables by LCZ class, Bhopal 2018", pad=28, fontsize=10)
fig.text(0.01, 0.01, "n = 100 m pixels. LCZ 2 and 5 have <40 pixels.\nO$_3$ range < TROPOMI uncertainty; "
         "SO$_2$ dominated by retrieval noise (9 months).", fontsize=7, color="#666666")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(FIG / "Fig_LCZ_pollutant_heatmap.png", dpi=600); plt.close(fig)

# ---------- Figure 2: absolute means +/- SD, one panel per variable ----------
fig, axs = plt.subplots(3, 2, figsize=(7.2, 8.4), sharex=True)
x = np.arange(len(lczs))
for ax, (v, lab, unit) in zip(axs.flat, VARS):
    s = prof[prof.variable == v].set_index("LCZ").loc[lczs]
    ax.bar(x, s["mean"], width=0.78, color=[LCZ_COL[z] for z in lczs],
           edgecolor="#666666", linewidth=0.4,
           yerr=s["sd"], error_kw=dict(ecolor="#191919", elinewidth=0.6, capsize=1.5))
    ax.axhline(s["city_mean"].iloc[0], color="#191919", lw=0.8, ls="--")
    lo = (s["mean"] - s["sd"]).min(); hi = (s["mean"] + s["sd"]).max(); pad = (hi - lo) * 0.15
    ax.set_ylim(lo - pad, hi + pad)  # zoomed axis - stated in caption
    ax.set_title(lab, loc="left", fontsize=10); ax.set_ylabel(unit)
    ax.grid(axis="y", color="#e0e0e0", lw=0.5); ax.set_axisbelow(True)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
for ax in axs[-1]:
    ax.set_xticks(x, ["2", "3", "5", "6", "8", "9", "A", "B", "C", "D", "E", "F", "G"])
    ax.set_xlabel("LCZ class")
fig.suptitle("Mean (± 1 SD) of each variable by LCZ class, Bhopal 2018", fontsize=10)
fig.text(0.01, 0.005, "Dashed line = area-weighted city mean. Y-axes are zoomed and do not start at zero. "
         "Bar colours = standard LCZ colours.", fontsize=7, color="#666666")
fig.tight_layout(rect=(0, 0.02, 1, 0.98))
fig.savefig(FIG / "Fig_LCZ_pollutant_bars.png", dpi=600); plt.close(fig)
print(pct.round(2).to_string())
