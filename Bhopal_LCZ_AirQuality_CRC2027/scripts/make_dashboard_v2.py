"""Dashboard v2: Bhopal LCZ x satellite air quality (2018), with the user's own QGIS maps.

Changes from v1: no title banner; fonts ~1.5x larger (readable at fit-to-screen); map
placeholders replaced by the user's QGIS exports (cut out by scripts/crop_qgis_maps.py);
NO2 area-flow uses the same five classes as the user's QGIS LCZ-average NO2 map.

Data: data/LCZ_pollutant_wide_for_QGIS_join.csv, data/LCZ_explanatory_power_2018.csv,
      data/MPPCB_station_month_means_2018.csv, figures/map_panels/*.png
Output: figures/Dashboard_Bhopal_LCZ_AirQuality_2018_v2.png (300 dpi)
"""
import pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, PathPatch
from matplotlib.path import Path
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
D, MP = ROOT / "data", ROOT / "figures" / "map_panels"
OUT = ROOT / "figures" / "Dashboard_Bhopal_LCZ_AirQuality_2018_v2.png"

INK, INK2, GRID, PANEL = "#191919", "#555555", "#e6e6e6", "#f6f7f9"
NAVY, BLUE, RED = "#14325c", "#1757ac", "#c42b2c"
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2"]
TT, B, S, XS = 17, 13, 11.5, 10.5                     # title / body / small / extra-small pt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": B, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "xtick.labelsize": S, "ytick.labelsize": S, "axes.labelsize": B})

CODE = {2: "2", 3: "3", 5: "5", 6: "6", 8: "8", 9: "9", 11: "A", 12: "B", 13: "C",
        14: "D", 15: "E", 16: "F", 17: "G"}
NAME = {2: "Compact midrise", 3: "Compact low-rise", 5: "Open midrise", 6: "Open low-rise",
        8: "Large low-rise", 9: "Sparsely built", 11: "Dense trees", 12: "Scattered trees",
        13: "Bush, scrub", 14: "Low plants", 15: "Bare rock/paved", 16: "Bare soil/sand", 17: "Water"}
LCZ_COL = {2: "#d10000", 3: "#ff0000", 5: "#ff6600", 6: "#ff9955", 8: "#bcbcbc", 9: "#ffccaa",
           11: "#006a00", 12: "#00aa00", 13: "#648525", 14: "#b9db79", 15: "#000000",
           16: "#fbf7ae", 17: "#6a6aff"}
LULC = [("Water", "#419bdf"), ("Trees", "#397d49"), ("Flooded veg.", "#7a87c6"), ("Crops", "#e49635"),
        ("Built area", "#c4281b"), ("Bare ground", "#a59b8f"), ("Rangeland", "#e3e2c3")]
CLS5 = ["#2b83ba", "#abdda4", "#ffffbf", "#fdae61", "#d7191c"]   # colours used in the QGIS maps
RAMP = LinearSegmentedColormap.from_list("qgis_spectral_r", CLS5)
BUILT = {2, 3, 5, 6, 8, 9}
PX95 = {2: 26, 3: 4117, 5: 45, 6: 14741, 8: 2112, 9: 3609, 11: 415, 12: 183, 13: 167,
        14: 16184, 15: 334, 16: 925, 17: 2584}
AREA = {k: v * 95.15951108764078 ** 2 / 1e6 for k, v in PX95.items()}
TOT = sum(AREA.values()); A_BUILT = sum(AREA[k] for k in BUILT)

w = pd.read_csv(D / "LCZ_pollutant_wide_for_QGIS_join.csv").set_index("LCZ")
ep = pd.read_csv(D / "LCZ_explanatory_power_2018.csv").set_index("pollutant")
gr = pd.read_csv(D / "MPPCB_station_month_means_2018.csv")
VLAB = {"NO2": "NO$_2$", "SO2": "SO$_2$", "PM25": "PM$_{2.5}$", "CO": "CO", "AOD550": "AOD$_{550}$", "O3": "O$_3$"}
ORDER = ep.sort_values("eta2", ascending=False).index.tolist()

# ------------------------------------------------------------------ inch-based layout
W, H = 20.0, 38.6
fig = plt.figure(figsize=(W, H), facecolor="white")
def R(x, y, w_, h_):                       # inches from top-left -> figure fraction rect
    return [x / W, 1 - (y + h_) / H, w_ / W, h_ / H]
def P(x, y):
    return x / W, 1 - y / H
def text(x, y, s, **k):
    k.setdefault("va", "top"); return fig.text(*P(x, y), s, **k)
def card(x, y, w_, h_, title, num=None):
    fig.patches.append(FancyBboxPatch(P(x, y + h_), w_ / W, h_ / H, boxstyle="round,pad=0,rounding_size=0.004",
                       transform=fig.transFigure, fc=PANEL, ec="#d4d9e0", lw=1.0, zorder=-5))
    fig.patches.append(Rectangle(P(x, y + 0.52), w_ / W, 0.52 / H, transform=fig.transFigure,
                                 fc=NAVY, ec="none", zorder=-4))
    text(x + 0.15, y + 0.26, (f"{num}  |  " if num else "") + title, color="white", fontsize=TT,
         weight="bold", va="center")
def img_ax(rect, name):
    ax = fig.add_axes(rect); im = Image.open(MP / f"{name}.png")
    ax.imshow(im); ax.set_axis_off(); ax.set_anchor("C"); return ax
def clean(ax):
    for s_ in ("top", "right"): ax.spines[s_].set_visible(False)

# ================================================================== ROW 1  (y 0.2 - 6.4)
y1, h1 = 0.2, 6.2
# ---- 1 study area
card(0.15, y1, 4.1, h1, "Study area", "1")
facts = [("≈ 411.5 km²", "LCZ-mapped area (95 m grid)"),
         (f"{A_BUILT:.1f} km²", f"built LCZs 2–9 ({100*A_BUILT/TOT:.1f} %)"),
         (f"{TOT-A_BUILT:.1f} km²", f"natural LCZs A–G ({100-100*A_BUILT/TOT:.1f} %)"),
         ("41,982", "valid 100 m pixels (GEE)")]
for i, (b_, s_) in enumerate(facts):
    yy = y1 + 0.75 + i * 0.66
    text(0.35, yy, b_, fontsize=17, weight="bold", color=INK)
    text(0.35, yy + 0.33, s_, fontsize=S, color=INK2)
order_w = [3, 2, 5, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17]
raw = np.array([100 * AREA[k] / TOT for k in order_w]); cells = np.floor(raw).astype(int)
for j in np.argsort(-(raw - cells))[: 100 - cells.sum()]: cells[j] += 1
seq = [k for k, c in zip(order_w, cells) for _ in range(c)]
axw = fig.add_axes(R(0.35, y1 + 3.5, 2.2, 2.2)); axw.set_axis_off()
for i, k in enumerate(seq):
    r_, c_ = divmod(i, 10)
    axw.add_patch(Rectangle((c_, 9 - r_), 0.86, 0.86, fc=LCZ_COL[k], ec="#888" if k == 16 else "none", lw=0.5))
axw.set_xlim(0, 10); axw.set_ylim(0, 10); axw.set_aspect("equal")
text(2.7, y1 + 3.45, "1 square = 1 %\nof LCZ area", fontsize=XS, color=INK2)
for i, k in enumerate([14, 6, 3, 9, 17, 8]):
    yy = y1 + 4.15 + i * 0.3
    fig.patches.append(Rectangle(P(2.7, yy + 0.09), 0.18 / W, 0.18 / H, transform=fig.transFigure, fc=LCZ_COL[k], ec="none"))
    text(2.95, yy, f"{CODE[k]}  {100*AREA[k]/TOT:.1f} %", fontsize=S, va="center")

# ---- 2 data inputs
card(4.4, y1, 6.15, h1, "Data inputs", "2")
rows = [("LCZ", "Demuzere et al. 2022 · LCZ_Filter", "≈100 m", "class"),
        ("NO$_2$", "S5P TROPOMI L3 (tropospheric)", "≈1.1 km", "µmol m$^{-2}$"),
        ("CO", "S5P TROPOMI L3", "≈1.1 km", "mmol m$^{-2}$"),
        ("SO$_2$", "S5P TROPOMI L3 (9 months)", "≈1.1 km", "µmol m$^{-2}$"),
        ("O$_3$", "S5P TROPOMI L3", "≈1.1 km", "DU"),
        ("PM$_{2.5}$", "WashU ACAG annual 2018", "0.01°", "µg m$^{-3}$"),
        ("AOD$_{550}$", "MODIS MAIAC MCD19A2", "1 km", "–"),
        ("LULC", "Esri Sentinel-2 10 m, 2018", "10 m", "class"),
        ("Ground", "MPPCB, 6 stations", "point", "µg m$^{-3}$")]
cx = [4.55, 5.55, 8.65, 9.55]
hy = y1 + 0.8
for c_, h_ in zip(cx, ["Layer", "Product", "Native", "Unit"]):
    text(c_, hy, h_, fontsize=S, weight="bold", color=INK2)
fig.lines.append(Line2D([P(4.5, 0)[0], P(10.45, 0)[0]], [P(0, hy + 0.36)[1]] * 2, transform=fig.transFigure, color=INK2, lw=0.8))
for i, r_ in enumerate(rows):
    yy = hy + 0.45 + i * 0.45
    if i % 2 == 0:
        fig.patches.append(Rectangle(P(4.5, yy + 0.4), 5.95 / W, 0.42 / H, transform=fig.transFigure, fc="white", ec="none", zorder=-3))
    for j, (c_, t_) in enumerate(zip(cx, r_)):
        text(c_, yy + 0.04, t_, fontsize=12 if j != 1 else 11.5, weight="bold" if j == 0 else "normal")
text(4.55, y1 + h1 - 0.62, "S5P: equal-weight mean of monthly means, Jul 2018–Jun 2019\n(SO$_2$ lacks Jul–Sep 2018). No 2018 PM10 grid exists in GEE.",
     fontsize=XS, color=INK2)

# ---- 3 workflow
card(10.7, y1, 9.15, h1, "Methodological workflow  (GEE → QGIS → Python)", "3")
steps = [("Data\nacquisition", CAT[0], ["LCZ map (2018)", "S5P L3: NO$_2$, CO,", "SO$_2$, O$_3$", "MAIAC AOD", "WashU PM$_{2.5}$", "MPPCB ground"]),
         ("Pre-\nprocessing", CAT[1], ["Monthly means →", "2018 synthetic", "annual", "Unit conversion", "AOD QA mask,", "×0.001"]),
         ("Spatial\nintegration", CAT[2], ["Bilinear resample", "to 100 m", "EPSG:32643", "Clip to Bhopal", "41,982 pixels", "(≈419.8 km²)"]),
         ("LCZ zonal\nanalysis", CAT[5], ["Mean ± SD per", "LCZ (13 × 6)", "QGIS dissolve", "+ join →", "LCZ-average", "maps, Jenks"]),
         ("Statistical\nassessment", CAT[4], ["Area-weighted", "city mean", "η² = SS$_B$/SS$_T$", "Cohen's d,", "built vs natural", "Ground check"])]
bw, gap, sx = 1.56, 0.23, 10.88
for i, (t_, col, lines) in enumerate(steps):
    x = sx + i * (bw + gap); ytop = y1 + 0.75
    fig.patches.append(FancyBboxPatch(P(x, ytop + 0.95), bw / W, 0.95 / H, boxstyle="round,pad=0,rounding_size=0.006",
                       transform=fig.transFigure, fc=col, ec="none"))
    text(x + 0.19, ytop + 0.47, str(i + 1), color="white", fontsize=22, weight="bold", va="center", ha="center")
    text(x + 0.38, ytop + 0.47, t_, color="white", fontsize=12, weight="bold", va="center", linespacing=1.05)
    fig.patches.append(FancyBboxPatch(P(x, ytop + 4.05), bw / W, 3.0 / H, boxstyle="round,pad=0,rounding_size=0.005",
                       transform=fig.transFigure, fc="white", ec=col, lw=1.6))
    for k_, ln in enumerate(lines):
        text(x + 0.1, ytop + 1.18 + k_ * 0.46, ln, fontsize=11.5)
    if i < 4:
        fig.patches.append(FancyArrowPatch(P(x + bw + 0.02, ytop + 0.47), P(x + bw + gap - 0.02, ytop + 0.47),
                           transform=fig.transFigure, arrowstyle="-|>", mutation_scale=22, color=INK2, lw=2))
text(10.9, y1 + 5.2, "Outputs ▸  6 pixel maps · 6 LCZ-average maps · 78 class statistics · Jenks\nclass areas · η² and d effect sizes · ground-station comparison (Feb, Sep 2018)",
     fontsize=S, color=NAVY, weight="bold")

# ================================================================== ROW 2  (maps)
y2, h2 = 6.6, 7.65
card(0.15, y2, 8.3, h2, "LCZ map and land cover, Bhopal 2018 (QGIS)", "4")
img_ax(R(0.25, y2 + 0.7, 4.0, 4.2), "LCZ")
img_ax(R(4.3, y2 + 0.7, 4.0, 4.2), "LULC2018")
text(2.25, y2 + 0.68, "(a) Local Climate Zones", fontsize=B, weight="bold", ha="center")
text(6.3, y2 + 0.68, "(b) Esri LULC 2018 (10 m)", fontsize=B, weight="bold", ha="center")
lcz_order = [2, 3, 5, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17]
for i, k in enumerate(lcz_order):
    col_, row_ = divmod(i, 7)
    x = 0.4 + col_ * 1.95; yy = y2 + 5.1 + row_ * 0.29
    fig.patches.append(Rectangle(P(x, yy + 0.2), 0.22 / W, 0.18 / H, transform=fig.transFigure, fc=LCZ_COL[k],
                                 ec="#888" if k in (16, 9) else "none", lw=0.5))
    text(x + 0.3, yy + 0.02, f"{CODE[k]} {NAME[k]}", fontsize=XS)
for i, (n_, c_) in enumerate(LULC):
    x = 4.55 + (i // 4) * 1.85; yy = y2 + 5.1 + (i % 4) * 0.29
    fig.patches.append(Rectangle(P(x, yy + 0.2), 0.22 / W, 0.18 / H, transform=fig.transFigure, fc=c_, ec="none"))
    text(x + 0.3, yy + 0.02, n_, fontsize=XS)
text(4.55, y2 + 6.35, "LULC is a cross-check only;\nLCZ map = Demuzere et al. (2022).", fontsize=XS, color=INK2)

card(8.6, y2, 11.25, h2, "Pixel-level air quality, 100 m (synthetic 2018 annual)", "5")
PX = [("px_NO2", "NO$_2$", "µmol m$^{-2}$", 27.13, 36.42), ("px_SO2", "SO$_2$", "µmol m$^{-2}$", 41.51, 156.99),
      ("px_PM25", "PM$_{2.5}$", "µg m$^{-3}$", 40.47, 43.74), ("px_CO", "CO", "mmol m$^{-2}$", 35.20, 36.32),
      ("px_AOD", "AOD$_{550}$", "unitless", 0.351, 0.515), ("px_O3", "O$_3$", "DU", 262.97, 263.44)]
for i, (nm, lab, unit, lo, hi) in enumerate(PX):
    r_, c_ = divmod(i, 3)
    x = 8.75 + c_ * 3.7; yy = y2 + 0.7 + r_ * 3.25
    text(x + 0.05, yy, lab, fontsize=15, weight="bold")
    text(x + 0.05, yy + 0.32, unit, fontsize=XS, color=INK2)
    img_ax(R(x + 0.55, yy + 0.05, 2.9, 2.45), nm)
    cax = fig.add_axes(R(x + 0.75, yy + 2.6, 2.5, 0.14))
    cax.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=RAMP); cax.set_yticks([])
    fmt = (lambda v: f"{v:.3f}") if hi < 1 else (lambda v: f"{v:.2f}" if hi < 100 else f"{v:.1f}")
    cax.set_xticks([0, 255]); cax.set_xticklabels([f"≤{fmt(lo)}", f"≥{fmt(hi)}"], fontsize=XS)
    cax.tick_params(length=2, pad=2)
text(8.75, y2 + h2 - 0.42, "Colour stretch = QGIS 2–98 % cumulative cut of each layer. AOD: water bodies masked (white).",
     fontsize=XS, color=INK2)

# ================================================================== ROW 3  LCZ-average maps
y3, h3 = 14.4, 5.75
card(0.15, y3, 19.7, h3, "LCZ-average maps: each LCZ class filled with its mean value (Jenks, 5 classes)", "6")
AV = [("avg_NO2", "(a) NO$_2$", "µmol m$^{-2}$", ["28.96 (LCZ E)", "29.0–30.7", "30.7–31.9", "31.9–33.3", "33.3–35.2"]),
      ("avg_SO2", "(b) SO$_2$", "µmol m$^{-2}$", ["56.97 (LCZ 5)", "57.0–75.1", "75.1–84.7", "84.7–109.6", "109.6–126.1"]),
      ("avg_PM25", "(c) PM$_{2.5}$", "µg m$^{-3}$", ["40.97 (LCZ E)", "40.97–41.44", "41.44–41.99", "41.99–42.44", "42.44–42.87"]),
      ("avg_CO", "(d) CO", "mmol m$^{-2}$", ["35.36 (LCZ E)", "35.36–35.65", "35.65–35.78", "35.78–36.00", "36.00–36.20"]),
      ("avg_AOD", "(e) AOD$_{550}$", "unitless", ["0.391 (LCZ 5)", "0.391–0.418", "0.418–0.442", "0.442–0.461", "0.461–0.476"]),
      ("avg_O3", "(f) O$_3$", "DU", ["263.17–263.18", "263.18–263.21", "263.21–263.24", "263.24–263.28", "263.28–263.31"])]
for i, (nm, lab, unit, labs) in enumerate(AV):
    x = 0.3 + i * 3.27; yy = y3 + 0.7
    text(x + 0.05, yy, lab, fontsize=15, weight="bold")
    text(x + 0.05, yy + 0.33, unit, fontsize=XS, color=INK2)
    img_ax(R(x, yy + 0.65, 3.1, 2.75), nm)
    for k_, (c_, l_) in enumerate(zip(CLS5, labs)):
        ly = yy + 3.55 + k_ * 0.27
        fig.patches.append(Rectangle(P(x + 0.35, ly + 0.19), 0.24 / W, 0.18 / H, transform=fig.transFigure, fc=c_, ec="#999", lw=0.4))
        text(x + 0.68, ly + 0.01, l_, fontsize=XS)
fig.text(*P(0.3, y3 + h3 - 0.08), "O$_3$ classes span only 0.15 DU in total (≈0.06 %), so its pattern is not physically meaningful. "
         "Single-value classes contain one LCZ only.", fontsize=XS, color=INK2, va="bottom")

# ================================================================== ROW 4  radial + fingerprints
y4, h4 = 20.3, 6.6
card(0.15, y4, 6.9, h4, "NO$_2$ departure from city mean by LCZ", "7")
axr = fig.add_axes(R(0.55, y4 + 0.75, 6.1, 4.95), projection="polar")
codes = list(CODE); pct = np.array([w.loc[k, "NO2_pct"] for k in codes]); BASE = 17.0
th = np.linspace(0, 2 * np.pi, len(codes), endpoint=False)
axr.set_theta_offset(np.pi / 2); axr.set_theta_direction(-1)
axr.bar(th, pct, bottom=BASE, width=2 * np.pi / len(codes) * 0.78, color=[LCZ_COL[k] for k in codes],
        edgecolor=[("#555" if k in (16, 9) else "white") for k in codes], lw=0.7)
tt = np.linspace(0, 2 * np.pi, 300)
for r_, ls in [(BASE, "-"), (BASE + 5, ":"), (BASE - 5, ":"), (BASE + 10, ":"), (BASE - 10, ":")]:
    axr.plot(tt, np.full_like(tt, r_), color=INK if ls == "-" else "#b0b0b0", lw=1.3 if ls == "-" else 0.8, ls=ls, zorder=0)
for t_, k, p_ in zip(th, codes, pct):
    axr.text(t_, BASE + max(p_, 0) + 3.9, f"{CODE[k]}\n{p_:+.1f}%", ha="center", va="center", fontsize=S,
             weight="bold" if abs(p_) > 7 else "normal", linespacing=0.95)
axr.set_ylim(0, BASE + 14); axr.set_axis_off()
axr.text(0, 0, f"city mean\n{ep.loc['NO2','city_mean']:.2f}\nµmol m$^{{-2}}$", ha="center", va="center", fontsize=B, weight="bold")
text(0.35, y4 + 5.85, "Solid ring = city mean; dotted rings = ±5 % and ±10 %.\nBuilt LCZs 2–8 above; LCZ 9 and all natural classes below.", fontsize=S, color=INK2)

card(7.2, y4, 12.65, h4, "LCZ fingerprints across six variables (standardized class anomaly)", "8")
axp = fig.add_axes(R(8.1, y4 + 0.85, 8.4, 4.3)); clean(axp)
xs = np.arange(len(ORDER))
z = {k: [(w.loc[k, v] - ep.loc[v, "city_mean"]) / ep.loc[v, "city_sd"] for v in ORDER] for k in codes}
for k in sorted(codes, key=lambda k: AREA[k]):
    lw = 1.0 + 4.5 * np.sqrt(AREA[k] / max(AREA.values()))
    ln, = axp.plot(xs, z[k], color=LCZ_COL[k], lw=lw, solid_capstyle="round", zorder=3)
    if k in (16, 9, 8, 14):
        ln.set_path_effects([pe.Stroke(linewidth=lw + 1.2, foreground="#555"), pe.Normal()])
    axp.scatter(xs, z[k], s=14 + lw * 5, color=LCZ_COL[k], edgecolor="#555" if k in (16, 9, 8, 14) else "none", lw=0.4, zorder=4)
ends = sorted((z[k][-1], k) for k in codes); ys_, minsep = [], 0.24
for v_, k in ends:
    ys_.append(v_ if not ys_ or v_ - ys_[-1] >= minsep else ys_[-1] + minsep)
shift = np.mean([v_ for v_, _ in ends]) - np.mean(ys_)
for (v_, k), yv in zip(ends, ys_):
    axp.annotate(f"{CODE[k]} {NAME[k]}", (xs[-1], v_), (xs[-1] + 0.2, yv + shift), fontsize=S, va="center",
                 arrowprops=dict(arrowstyle="-", color="#aaa", lw=0.6))
for x_ in xs: axp.axvline(x_, color=INK2, lw=0.9, zorder=1)
axp.axhline(0, color=INK, lw=1, ls="--", zorder=2)
axp.set_xticks(xs); axp.set_xticklabels([f"{VLAB[v]}\nη² = {ep.loc[v,'eta2']:.2f}" for v in ORDER], fontsize=B)
axp.tick_params(axis="x", length=0, pad=8); axp.set_xlim(-0.15, xs[-1] + 0.05)
axp.set_ylabel("(class mean − city mean) / city SD"); axp.spines["bottom"].set_visible(False)
axp.yaxis.grid(True, color=GRID, lw=0.7); axp.set_axisbelow(True)
text(7.4, y4 + 6.15, "Axes ordered by η²; line width ∝ class area; 0 = Bhopal mean. Built classes separate clearly only on NO$_2$ (high) and SO$_2$ (low).",
     fontsize=S, color=INK2)

# ================================================================== ROW 5  flow + quadrant + ground
y5, h5 = 27.05, 6.9
card(0.15, y5, 8.1, h5, "NO$_2$ map classes by LCZ (area flow)", "9")
axa = fig.add_axes(R(0.25, y5 + 1.0, 7.9, 5.2)); axa.set_axis_off(); axa.set_xlim(0, 1); axa.set_ylim(0, 1)
EDGES = [28.96, 30.74, 31.90, 33.30]                        # = class limits of the user's QGIS NO2 map
CLAB = ["28.96 (LCZ E)", "29.0–30.7", "30.7–31.9", "31.9–33.3", "33.3–35.2"]
cls_of = {k: int(np.digitize(w.loc[k, "NO2"], EDGES, right=True)) + 1 for k in codes}
MINH = 0.012
left = sorted(codes, key=lambda k: (-cls_of[k], -w.loc[k, "NO2"]))
gapL, gapR = 0.007, 0.035
avail = 1 - gapL * (len(left) - 1) - 0.02
hgt = {k: max(AREA[k] / TOT * avail, MINH) for k in left}; s_ = avail / sum(hgt.values()); hgt = {k: v * s_ for k, v in hgt.items()}
YL, yv = {}, 0.99
for k in left: YL[k] = (yv - hgt[k], yv); yv -= hgt[k] + gapL
ncls = [5, 4, 3, 2, 1]
hr = {c: sum(hgt[k] for k in left if cls_of[k] == c) for c in ncls}
sR = (1 - gapR * 4 - 0.02) / sum(hr.values())
YR, yv = {}, 0.99
for c in ncls: YR[c] = (yv - hr[c] * sR, yv); yv -= hr[c] * sR + gapR
xL, xR, nw = 0.34, 0.68, 0.026; fill = {c: YR[c][1] for c in ncls}
for k in left:
    c = cls_of[k]; y0, y1_ = YL[k]; hh = (y1_ - y0) * sR; r1 = fill[c]; r0 = r1 - hh; fill[c] = r0
    xm = (xL + nw + xR) / 2
    verts = [(xL + nw, y1_), (xm, y1_), (xm, r1), (xR, r1), (xR, r0), (xm, r0), (xm, y0), (xL + nw, y0), (xL + nw, y1_)]
    cp = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
    axa.add_patch(PathPatch(Path(verts, cp), fc=LCZ_COL[k], ec="none", alpha=0.45 if k != 15 else 0.3))
    axa.add_patch(Rectangle((xL, y0), nw, y1_ - y0, fc=LCZ_COL[k], ec="#666" if k in (16, 9) else "none", lw=0.4))
lab_y, prev = {}, 2
for k in left:
    yc = min(sum(YL[k]) / 2, prev - 0.062); lab_y[k] = yc; prev = yc
low = min(lab_y.values())
if low < 0.01:
    for k in left: lab_y[k] += (0.01 - low) * (1 - (lab_y[k] - low) / (1 - low))
for k in left:
    axa.annotate(f"{CODE[k]} {NAME[k]}  {AREA[k]:.1f} km²", (xL, sum(YL[k]) / 2), (xL - 0.015, lab_y[k]),
                 ha="right", va="center", fontsize=XS, arrowprops=dict(arrowstyle="-", color="#bbb", lw=0.5))
for i_, c in enumerate(ncls):
    y0, y1_ = YR[c]; a_ = sum(AREA[k] for k in codes if cls_of[k] == c)
    axa.add_patch(Rectangle((xR, y0), nw, y1_ - y0, fc=CLS5[c - 1], ec="#888", lw=0.5))
    axa.text(xR + nw + 0.015, (y0 + y1_) / 2, f"{CLAB[c-1]} µmol m$^{{-2}}$\n{a_:.1f} km² · {100*a_/TOT:.1f} %",
             fontsize=S, va="center", linespacing=1.05, weight="bold" if c == 5 else "normal")
text(2.0, y5 + 0.8, "LCZ class", fontsize=S, weight="bold", color=INK2)
text(5.6, y5 + 0.8, "NO$_2$ class (as in map 6a)", fontsize=S, weight="bold", color=INK2)
text(0.3, y5 + h5 - 0.4, "Band height ∝ area (95 m grid); classes < 1 % drawn at a minimum height.", fontsize=XS, color=INK2)

card(8.4, y5, 5.6, h5, "Urban-form signal by pollutant", "10")
axq = fig.add_axes(R(9.35, y5 + 0.95, 4.4, 4.65)); clean(axq)
axq.axvspan(0.14, 0.45, color="#e8eef7", zorder=0)
axq.axhline(0, color=INK, lw=1); axq.axvline(0.06, color="#aaa", lw=0.8, ls=":"); axq.axvline(0.14, color="#aaa", lw=0.8, ls=":")
OFF = {"NO2": (-0.012, -0.2, "right"), "SO2": (0.015, 0.15, "left"), "PM25": (0.015, 0.14, "left"),
       "CO": (0.012, 0.15, "left"), "AOD550": (0.012, 0.15, "left"), "O3": (0.008, -0.22, "left")}
for v in ORDER:
    e_, d_ = ep.loc[v, "eta2"], ep.loc[v, "d_built_minus_natural"]
    col = RED if d_ > 0.3 else (BLUE if d_ < -0.3 else "#8a8a8a")
    axq.scatter(e_, d_, s=160 + 1200 * e_, color=col, edgecolor="white", lw=1.4, zorder=3)
    p_ = ep.loc[v, "pct_built_vs_natural"]
    dx, dy, ha = OFF[v]
    axq.text(e_ + dx, d_ + dy, f"{VLAB[v]}  {p_:+.{2 if abs(p_) < 0.1 else 1}f} %", fontsize=S, ha=ha, va="center")
axq.set_xlim(0, 0.45); axq.set_ylim(-1.0, 1.3)
axq.set_xlabel("η²  (variance explained by LCZ)"); axq.set_ylabel("d  (built − natural, city SD)")
axq.text(0.146, 1.27, "large η²", fontsize=XS, color=NAVY, va="top")
axq.text(0.44, 0.05, "higher over built ↑", fontsize=XS, color=RED, ha="right", va="bottom")
axq.text(0.44, -0.05, "higher over natural ↓", fontsize=XS, color=BLUE, ha="right", va="top")
axq.yaxis.grid(True, color=GRID, lw=0.6); axq.set_axisbelow(True)
text(8.6, y5 + h5 - 0.75, "Bubble size ∝ η²; label = built vs natural mean\ndifference. Guides: η² 0.06 medium, 0.14 large.", fontsize=XS, color=INK2)

card(14.15, y5, 5.7, h5, "Ground check: MPPCB, 2018", "11")
st = gr.pivot(index="station", columns="month", values=["PM10_mean", "PM25_mean"]).sort_values(("PM10_mean", "Feb"))
FEB, SEP = CAT[1], CAT[0]
for j, (var, lim, lab) in enumerate([("PM10_mean", 100, "PM$_{10}$"), ("PM25_mean", 60, "PM$_{2.5}$")]):
    ax = fig.add_axes(R(16.05 + j * 1.9, y5 + 1.1, 1.6, 4.4)); clean(ax)
    yy = np.arange(len(st))
    ax.hlines(yy, st[(var, "Sep")], st[(var, "Feb")], color="#c8c8c8", lw=2.6, zorder=1)
    ax.scatter(st[(var, "Feb")], yy, color=FEB, s=55, zorder=3); ax.scatter(st[(var, "Sep")], yy, color=SEP, s=55, zorder=3)
    ax.axvline(lim, color=RED, lw=1.2, ls="--", zorder=0)
    ax.text(lim, len(st) - 0.35, f"NAAQS\n{lim}", color=RED, fontsize=XS, ha="center", va="bottom")
    ax.set_yticks(yy); ax.set_yticklabels([s_.replace("CETP ", "") for s_ in st.index] if j == 0 else [], fontsize=S)
    ax.set_ylim(-0.6, len(st) + 0.6); ax.set_xlim(0, 190 if j == 0 else 80)
    ax.set_xlabel(f"{lab} (µg m$^{{-3}}$)", fontsize=S); ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    if j: ax.tick_params(axis="y", length=0)
fig.legend(handles=[Line2D([], [], marker="o", ls="", color=FEB, ms=9, label="February (dry)"),
                    Line2D([], [], marker="o", ls="", color=SEP, ms=9, label="September (monsoon)")],
           loc="lower left", bbox_to_anchor=P(14.3, y5 + h5 - 0.1), ncol=2, frameon=False, fontsize=S, handletextpad=0.2)
text(14.35, y5 + 0.7, "Monthly means vs 24-h NAAQS (indicative only)", fontsize=XS, color=INK2)

# ================================================================== ROW 6  findings + caveats
y6, h6 = 34.1, 4.05
card(0.15, y6, 12.2, h6, "Key findings", None)
no2, so2 = ep.loc["NO2"], ep.loc["SO2"]
F = [f"NO$_2$ is the variable most tied to urban form: LCZ explains {100*no2.eta2:.1f} % of pixel variance; built LCZs average\n"
     f"{no2.built_mean:.2f} vs {no2.natural_mean:.2f} µmol m$^{{-2}}$ (+{no2.pct_built_vs_natural:.1f} %, d = +{no2.d_built_minus_natural:.2f}).",
     f"Highest NO$_2$: LCZ 5 ({w.loc[5,'NO2']:.2f}), 3 ({w.loc[3,'NO2']:.2f}), 8 ({w.loc[8,'NO2']:.2f}); lowest: E ({w.loc[15,'NO2']:.2f}), C ({w.loc[13,'NO2']:.2f}).",
     f"SO$_2$ runs the other way: {so2.pct_built_vs_natural:.1f} % over built LCZs (d = {so2.d_built_minus_natural:.2f}); its cause was not tested.",
     "PM$_{2.5}$, CO, AOD and O$_3$: built–natural gaps < 0.6 %; these smooth fields show little LCZ structure.",
     "Ground PM$_{10}$ exceeded 100 µg m$^{-3}$ at 5 of 6 stations in February; all were below it in September."]
yy = y6 + 0.2
for i, t_ in enumerate(F):
    yy += 0.55 if i == 0 else 0.55 + 0.27 * F[i - 1].count("\n")
    text(0.35, yy + 0.02, "●", color=CAT[i], fontsize=13)
    text(0.65, yy, t_, fontsize=B)
card(12.5, y6, 7.35, h6, "Caveats", None)
C = ["Satellite columns are not surface concentrations (except PM$_{2.5}$).",
     "S5P ≈ 1.1 km data resampled to 100 m adds no new detail.",
     "Associations, not causation; pixels are spatially\n    autocorrelated, so no significance tests are claimed.",
     "Ground data: 6 stations, 2 months; not a validation."]
yy = y6 + 0.2
for i, t_ in enumerate(C):
    yy += 0.6 if i == 0 else 0.6 + 0.27 * C[i - 1].count("\n")
    text(12.7, yy, "–  " + t_, fontsize=B, color=INK)

text(0.15, H - 0.12, "Sources: Demuzere et al. (2022) global LCZ map (doi:10.5281/zenodo.6364594); Copernicus Sentinel-5P TROPOMI L3; NASA MODIS MCD19A2 v061; "
     "WashU ACAG PM$_{2.5}$; Esri Sentinel-2 10 m LULC; MPPCB station data.\nMaps: QGIS (EPSG:32643). Analysis: Google Earth Engine, QGIS, Python.",
     fontsize=XS, color=INK2, va="bottom")
fig.savefig(OUT, dpi=300, facecolor="white")
print("saved", OUT)
