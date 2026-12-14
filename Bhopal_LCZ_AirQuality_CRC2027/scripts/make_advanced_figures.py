"""Analytical figures for the Bhopal LCZ x air-quality chapter (all from real exported data).

Fig_A_LCZ_explanatory_power.png : (a) eta^2 = share of pixel variance explained by LCZ class,
                                   (b) standardized built-vs-natural difference (Cohen-type d)
Fig_B_LCZ_fingerprint_matrix.png: Ward-clustered dot matrix of standardized class anomalies,
                                   dot area = class area, with class-area bars
Fig_C_ground_Feb_Sep.png        : MPPCB station means, Feb vs Sep 2018, against NAAQS 24 h limits
Tables: data/LCZ_explanatory_power_2018.csv, data/MPPCB_station_month_means_2018.csv
"""
import pathlib, datetime as dt, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.lines import Line2D
from scipy.cluster.hierarchy import linkage, dendrogram

ROOT = pathlib.Path(__file__).resolve().parents[1]
import os
JOURNAL = os.environ.get("JOURNAL") == "1"   # journal mode: no in-figure titles/notes (they go in captions)
FIG = ROOT / ("figures/journal" if JOURNAL else "figures"); FIG.mkdir(exist_ok=True)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, RED, MID = "#1757ac", "#c42b2c", "#efefef"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlelocation": "left"})
DIV = LinearSegmentedColormap.from_list("div", [BLUE, "#84b9f3", MID, "#f59a9a", RED])

VARS = [("NO2_umol_m2_syn2018annual", "NO$_2$"), ("CO_mmol_m2_syn2018annual", "CO"),
        ("SO2_umol_m2_syn2018annual", "SO$_2$"), ("O3_DU_syn2018annual", "O$_3$"),
        ("PM25_ugm3_2018", "PM$_{2.5}$"), ("AOD550_2018", "AOD$_{550}$")]
CODE = {2: "2", 3: "3", 5: "5", 6: "6", 8: "8", 9: "9", 11: "A", 12: "B", 13: "C",
        14: "D", 15: "E", 16: "F", 17: "G"}
NAME = {2: "Compact midrise", 3: "Compact low-rise", 5: "Open midrise", 6: "Open low-rise",
        8: "Large low-rise", 9: "Sparsely built", 11: "Dense trees", 12: "Scattered trees",
        13: "Bush, scrub", 14: "Low plants", 15: "Bare rock/paved", 16: "Bare soil/sand", 17: "Water"}
LCZ_COL = {2: "#d10000", 3: "#ff0000", 5: "#ff6600", 6: "#ff9955", 8: "#bcbcbc", 9: "#ffccaa",
           11: "#006a00", 12: "#00aa00", 13: "#648525", 14: "#b9db79", 15: "#000000",
           16: "#fbf7ae", 17: "#6a6aff"}
BUILT = {2, 3, 5, 6, 8, 9}

def clean(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)

# --------------------------------------------------------------- statistics
g = pd.read_csv(ROOT / "data/Bhopal_AQ_2018_by_LCZ_GEE.csv")
stats, anom = [], {}
for v, lab in VARS:
    s = g[g.variable == v].set_index("LCZ").sort_index()
    n, m, sd = s["count"], s["mean"], s["stdDev"]
    M = np.average(m, weights=n)
    ssb = (n * (m - M) ** 2).sum(); ssw = ((n - 1) * sd ** 2).sum()
    S = np.sqrt((ssb + ssw) / (n.sum() - 1))            # city-wide pixel SD
    b, nb = s[s.index.isin(BUILT)], s[~s.index.isin(BUILT)]
    mb = np.average(b["mean"], weights=b["count"]); mn = np.average(nb["mean"], weights=nb["count"])
    stats.append(dict(variable=v, label=lab, eta2=ssb / (ssb + ssw), city_mean=M, city_sd=S,
                      built_mean=mb, natural_mean=mn, d_built_minus_natural=(mb - mn) / S,
                      pct_built_vs_natural=100 * (mb - mn) / mn, n_pixels=int(n.sum())))
    anom[lab] = (m - M) / S
st = pd.DataFrame(stats)
st.drop(columns="label").assign(pollutant=[v.split("_")[0] for v in st.variable]).round(4) \
  .to_csv(ROOT / "data/LCZ_explanatory_power_2018.csv", index=False)
A = pd.DataFrame(anom)                                  # rows LCZ, cols pollutant, unit = city SD
area = g[g.variable == VARS[0][0]].set_index("LCZ").sort_index()["count"] * 0.01   # km2

# --------------------------------------------------------------- Figure A
order = st.sort_values("eta2").reset_index(drop=True)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True,
                             gridspec_kw=dict(width_ratios=[1, 1.15], wspace=0.08))
y = np.arange(len(order))
a1.hlines(y, 0, order.eta2, color=INK2, lw=1.2)
a1.scatter(order.eta2, y, s=46, color=INK, zorder=3)
for yi, e in zip(y, order.eta2):
    a1.text(e + 0.012, yi, f"{e:.2f}", va="center", fontsize=8, color=INK)
a1.set_yticks(y, order.label); a1.set_xlim(0, 0.5)
a1.set_xlabel("η² (share of pixel variance between LCZ classes)")
a1.set_title("(a) Variance explained by LCZ")
a1.grid(axis="x", color=GRID, lw=0.6); a1.set_axisbelow(True); clean(a1)

dd = order.d_built_minus_natural
cols = [RED if v > 0 else BLUE for v in dd]
a2.axvline(0, color=INK2, lw=0.8)
a2.hlines(y, 0, dd, color=cols, lw=2.2)
a2.scatter(dd, y, s=46, color=cols, zorder=3, edgecolor="white", linewidth=1.2)
for yi, v, p in zip(y, dd, order.pct_built_vs_natural):
    a2.text(v + (0.06 if v >= 0 else -0.06), yi, f"{v:+.2f}  ({p:+.1f}%)" if abs(p) >= 0.05 else f"{v:+.2f}  ({p:+.2f}%)", va="center",
            ha="left" if v >= 0 else "right", fontsize=7.5, color=INK)
a2.set_xlim(-1.6, 1.75)
a2.set_xlabel("Built − natural LCZ mean, in city-wide SD units")
a2.set_title("(b) Built (2–9) vs land-cover (A–G)")
a2.grid(axis="x", color=GRID, lw=0.6); a2.set_axisbelow(True); clean(a2)
a2.tick_params(axis="y", length=0)
if not JOURNAL: fig.text(0.01, -0.13, "Area-weighted means of 41,982 pixels (100 m). Pixels are spatially autocorrelated, "
         "so values are descriptive; no significance test is implied.\nO$_3$ = total column; SO$_2$ near "
         "the TROPOMI detection limit (9 valid months).", fontsize=6.8, color=INK2)
fig.savefig(FIG / "Fig_A_LCZ_explanatory_power.png", dpi=600, bbox_inches="tight"); plt.close(fig)

# --------------------------------------------------------------- Figure B
Z = linkage(A.values, method="ward")
cols_order = list(st.sort_values("eta2", ascending=False).label)
fig = plt.figure(figsize=(7.2, 5.0))
gs = fig.add_gridspec(1, 4, width_ratios=[0.6, 1.05, 3.0, 1.15], wspace=0.04)
ad = fig.add_subplot(gs[0]); am = fig.add_subplot(gs[2]); ab = fig.add_subplot(gs[3], sharey=am)
den = dendrogram(Z, orientation="left", ax=ad, color_threshold=0, above_threshold_color=INK2,
                 no_labels=True)
rows = [A.index[i] for i in den["leaves"]]               # bottom -> top
ad.axis("off")
yy = np.arange(len(rows)) * 10 + 5                       # dendrogram leaf coordinates
LIM = 1.5
share = area / area.sum()
for j, c in enumerate(cols_order):
    vals = A.loc[rows, c].values
    am.scatter(np.full(len(rows), j), yy, s=30 + 1300 * share.loc[rows].values,
               c=np.clip(vals, -LIM, LIM), cmap=DIV, norm=TwoSlopeNorm(0, -LIM, LIM),
               edgecolor="white", linewidth=1.0, zorder=3)
am.set_xticks(range(len(cols_order)), cols_order); am.xaxis.tick_top()
am.set_yticks(yy, [f"{CODE[z]}  {NAME[z]}" for z in rows])
am.set_ylim(0, len(rows) * 10); ad.set_ylim(0, len(rows) * 10)
am.set_xlim(-0.6, len(cols_order) - 0.4)
am.grid(color=GRID, lw=0.6); am.set_axisbelow(True)
for s in am.spines.values(): s.set_visible(False)
am.tick_params(length=0)
ab.barh(yy, area.loc[rows].values, height=6.5, color=[LCZ_COL[z] for z in rows],
        edgecolor=INK2, linewidth=0.4)
for yi, a in zip(yy, area.loc[rows].values):
    ab.text(a + 3, yi, f"{a:.1f}", va="center", fontsize=7, color=INK)
ab.set_xlim(0, 210); ab.set_xlabel("Class area (km²)")
ab.tick_params(axis="y", left=False, labelleft=False); clean(ab); ab.spines["left"].set_visible(False)
sm = plt.cm.ScalarMappable(cmap=DIV, norm=TwoSlopeNorm(0, -LIM, LIM))
cax = fig.add_axes([0.42, 0.06, 0.30, 0.018])
cb = fig.colorbar(sm, cax=cax, orientation="horizontal", extend="both")
cb.set_label("Class mean − city mean, in city-wide SD units (capped at ±1.5)", fontsize=7.5)
if not JOURNAL: fig.suptitle("LCZ air-quality fingerprints, Bhopal 2018 (columns ordered by η²)",
             x=0.01, ha="left", fontsize=10, fontweight="bold", y=0.995)
if not JOURNAL: fig.text(0.01, -0.06, "Dot area ∝ class area. Rows clustered (Ward linkage) on the six standardized "
         "anomalies. LCZ 2 (0.22 km²) and 5 (0.34 km²) are very small samples.",
         fontsize=6.8, color=INK2)
fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.14)
fig.savefig(FIG / "Fig_B_LCZ_fingerprint_matrix.png", dpi=600, bbox_inches="tight"); plt.close(fig)

# --------------------------------------------------------------- Figure C (ground)
recs, cur = [], None
for line in (ROOT / "data/MPPCB_Bhopal_AQI_2018_raw.txt").read_text().splitlines():
    if not line.strip() or line.startswith("#"): continue
    if line.startswith("@"):
        sid, rest = line[1:].split(" ", 1); name, zone = rest.split("|"); cur = (sid, name, zone); continue
    t = line.split()
    if t[1] == "Rain": continue
    nums = [float(x) for x in t[1:-2]]
    if len(nums) < 4: continue                            # 'Check PDF' row excluded
    d0 = dt.datetime.strptime(t[0], "%d.%m.%Y")
    recs.append(dict(sid=cur[0], station=cur[1].split(",")[0], zone=cur[2],
                     month=d0.strftime("%b"), NO2=nums[0], SO2=nums[1], PM10=nums[2], PM25=nums[3]))
gd = pd.DataFrame(recs)
sm_ = gd.groupby(["sid", "station", "zone", "month"])[["NO2", "SO2", "PM10", "PM25"]].agg(["mean", "count"])
sm_.columns = [f"{a}_{b}" for a, b in sm_.columns]
sm_ = sm_.reset_index(); sm_.round(2).to_csv(ROOT / "data/MPPCB_station_month_means_2018.csv", index=False)

SCOL = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2"]   # validated categorical order
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.9))
handles = []
for ax, (p, lim, lab) in zip(axs, [("PM10", 100, "PM$_{10}$"), ("PM25", 60, "PM$_{2.5}$")]):
    ax.axhline(lim, color=RED, lw=1, ls=(0, (4, 2)))
    ax.text(1.02, lim, f"NAAQS 24 h\n{lim} µg m$^{{-3}}$", color=RED, fontsize=7, va="center",
            transform=ax.get_yaxis_transform())
    for k, (sid, s) in enumerate(sm_.groupby("sid")):
        s = s.set_index("month")
        if not {"Feb", "Sep"} <= set(s.index): continue
        v = [s.loc["Feb", f"{p}_mean"], s.loc["Sep", f"{p}_mean"]]
        ax.plot([0, 1], v, color=SCOL[k], lw=2, marker="o", ms=6, mec="white", mew=1.2)
        if ax is axs[0]:
            handles.append(Line2D([], [], color=SCOL[k], lw=2, marker="o", ms=5, mec="white",
                                  label=f"{s.station.iloc[0]} ({s.zone.iloc[0][0]})"))
    ax.set_xticks([0, 1], ["Feb 2018\n(dry winter)", "Sep 2018\n(late monsoon)"])
    ax.set_xlim(-0.15, 1.15)
    ax.set_title(f"{'(a)' if ax is axs[0] else '(b)'} {lab}, monthly station mean")
    ax.set_ylabel("µg m$^{-3}$"); ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True); clean(ax)
    ax.set_ylim(0, max(lim * 1.25, sm_[f"{p}_mean"].max() * 1.1))
if not JOURNAL: fig.text(0.01, -0.03, "MPPCB manual stations (R = residential, C = commercial, I = industrial). "
         "Rain days and one incomplete row excluded. Monthly means of 24 h samples, not annual values.",
         fontsize=6.8, color=INK2)
fig.tight_layout(rect=(0, 0, 1, 0.86))
fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, fontsize=7.5,
           bbox_to_anchor=(0.5, 1.0))
fig.savefig(FIG / "Fig_C_ground_Feb_Sep.png", dpi=600, bbox_inches="tight"); plt.close(fig)
print(st[["label", "eta2", "d_built_minus_natural", "pct_built_vs_natural"]].round(3).to_string())
print(sm_[["station", "month", "PM10_mean", "PM25_mean", "PM10_count"]].round(1).to_string())
print("rows top->bottom:", [CODE[z] for z in rows[::-1]])
