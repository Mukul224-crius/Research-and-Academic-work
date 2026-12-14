"""Dashboard v3 (v2 without the LCZ-average map panel, larger fonts): Bhopal LCZ x satellite air quality (2018), with the user's own QGIS maps.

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
OUT = ROOT / "figures" / "Dashboard_Bhopal_LCZ_AirQuality_2018_v3.png"

INK, INK2, GRID, PANEL = "#191919", "#555555", "#e6e6e6", "#f6f7f9"
NAVY, BLUE, RED = "#14325c", "#1757ac", "#c42b2c"
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2"]
TT, B, S, XS = 20, 15.5, 14, 12.5                     # title / body / small / extra-small pt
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
W, H = 20.0, 42.3

fig = plt.figure(figsize=(W, H), facecolor="white")
TB = 0.62                                   # title-bar height (in)
def R(x, y, w_, h_):
    return [x / W, 1 - (y + h_) / H, w_ / W, h_ / H]
def P(x, y):
    return x / W, 1 - y / H
def text(x, y, s, **k):
    k.setdefault("va", "top"); return fig.text(*P(x, y), s, **k)
def card(x, y, w_, h_, title, num=None):
    fig.patches.append(FancyBboxPatch(P(x, y + h_), w_ / W, h_ / H, boxstyle="round,pad=0,rounding_size=0.004",
                       transform=fig.transFigure, fc=PANEL, ec="#d4d9e0", lw=1.0, zorder=-5))
    fig.patches.append(Rectangle(P(x, y + TB), w_ / W, TB / H, transform=fig.transFigure, fc=NAVY, ec="none", zorder=-4))
    text(x + 0.18, y + TB / 2, (f"{num}  |  " if num else "") + title, color="white", fontsize=TT, weight="bold", va="center")
def swatch(x, y, c, ec="none"):
    fig.patches.append(Rectangle(P(x, y + 0.22), 0.26 / W, 0.22 / H, transform=fig.transFigure, fc=c, ec=ec, lw=0.5))
def img_ax(rect, name):
    ax = fig.add_axes(rect); ax.imshow(Image.open(MP / f"{name}.png")); ax.set_axis_off(); ax.set_anchor("C"); return ax
def clean(ax):
    for s_ in ("top", "right"): ax.spines[s_].set_visible(False)

# ============================================================ ROW A  workflow (full width)
ya, ha = 0.2, 5.35
card(0.15, ya, 19.7, ha, "Methodological workflow  (Google Earth Engine → QGIS → Python)", "1")
steps = [("Data acquisition", CAT[0], ["LCZ map (nominal 2018)", "Sentinel-5P L3: NO$_2$, CO,", "SO$_2$, O$_3$", "MODIS MAIAC AOD", "WashU PM$_{2.5}$ · MPPCB ground"]),
         ("Pre-processing", CAT[1], ["Monthly means →", "synthetic 2018 annual", "(Jul 2018–Jun 2019)", "Unit conversion", "AOD QA mask, ×0.001"]),
         ("Spatial integration", CAT[2], ["Bilinear resample", "to 100 m (EPSG:32643)", "Clip to Bhopal", "41,982 valid pixels", "(≈ 419.8 km²)"]),
         ("LCZ zonal analysis", CAT[5], ["Mean ± SD per LCZ", "(13 classes × 6 var.)", "QGIS dissolve + join", "→ LCZ-average maps", "Jenks 5 classes"]),
         ("Statistical assessment", CAT[4], ["Area-weighted city mean", "η² = SS$_B$ / SS$_T$", "Cohen's d,", "built vs natural", "Ground-station check"])]
bw, gap, sx = 3.42, 0.47, 0.45
for i, (t_, col, lines) in enumerate(steps):
    x = sx + i * (bw + gap); yt = ya + 0.85
    fig.patches.append(FancyBboxPatch(P(x, yt + 0.85), bw / W, 0.85 / H, boxstyle="round,pad=0,rounding_size=0.006",
                       transform=fig.transFigure, fc=col, ec="none"))
    text(x + 0.3, yt + 0.43, str(i + 1), color="white", fontsize=28, weight="bold", va="center", ha="center")
    text(x + 0.6, yt + 0.43, t_, color="white", fontsize=14.5, weight="bold", va="center")
    fig.patches.append(FancyBboxPatch(P(x, yt + 3.55), bw / W, 2.6 / H, boxstyle="round,pad=0,rounding_size=0.005",
                       transform=fig.transFigure, fc="white", ec=col, lw=1.8))
    for k_, ln in enumerate(lines):
        text(x + 0.15, yt + 1.12 + k_ * 0.47, ln, fontsize=S)
    if i < 4:
        fig.patches.append(FancyArrowPatch(P(x + bw + 0.03, yt + 0.43), P(x + bw + gap - 0.03, yt + 0.43),
                           transform=fig.transFigure, arrowstyle="-|>", mutation_scale=28, color=INK2, lw=2.4))
text(0.45, ya + 4.65, "Outputs ▸  6 pixel maps (100 m) · 6 LCZ-average maps · 78 class statistics (13 × 6) · Jenks class areas · "
     "η² and d effect sizes · ground-station comparison (Feb, Sep 2018)", fontsize=S, color=NAVY, weight="bold")

# ============================================================ ROW B  study area + data inputs
yb, hb = 5.75, 6.35
card(0.15, yb, 6.7, hb, "Study area", "2")
facts = [("≈ 411.5 km²", "LCZ-mapped area (95 m grid)"),
         (f"{A_BUILT:.1f} km²", f"built LCZs 2–9 ({100*A_BUILT/TOT:.1f} %)"),
         (f"{TOT-A_BUILT:.1f} km²", f"natural LCZs A–G ({100-100*A_BUILT/TOT:.1f} %)"),
         ("41,982", "valid 100 m pixels (GEE)")]
for i, (b_, s_) in enumerate(facts):
    yy = yb + 0.9 + i * 1.3
    text(0.4, yy, b_, fontsize=22, weight="bold")
    text(0.4, yy + 0.45, s_, fontsize=XS, color=INK2)
order_w = [3, 2, 5, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17]
raw = np.array([100 * AREA[k] / TOT for k in order_w]); cells = np.floor(raw).astype(int)
for j in np.argsort(-(raw - cells))[: 100 - cells.sum()]: cells[j] += 1
seq = [k for k, c in zip(order_w, cells) for _ in range(c)]
axw = fig.add_axes(R(3.7, yb + 0.9, 2.9, 2.9)); axw.set_axis_off()
for i, k in enumerate(seq):
    r_, c_ = divmod(i, 10)
    axw.add_patch(Rectangle((c_, 9 - r_), 0.86, 0.86, fc=LCZ_COL[k], ec="#888" if k == 16 else "none", lw=0.5))
axw.set_xlim(0, 10); axw.set_ylim(0, 10); axw.set_aspect("equal")
text(3.7, yb + 3.95, "LCZ composition (1 square = 1 %)", fontsize=XS, color=INK2)
for i, k in enumerate([14, 6, 3, 9, 17, 8]):
    x = 3.75 + (i % 2) * 1.5; yy = yb + 4.45 + (i // 2) * 0.42
    swatch(x, yy, LCZ_COL[k]); text(x + 0.35, yy + 0.02, f"{CODE[k]}  {100*AREA[k]/TOT:.1f} %", fontsize=S)

card(7.0, yb, 12.85, hb, "Data inputs", "3")
rows = [("LCZ", "Demuzere et al. (2022) LCZ map, LCZ_Filter band", "≈100 m", "nominal 2018", "class"),
        ("NO$_2$", "Sentinel-5P TROPOMI L3, tropospheric column", "≈1.1 km", "Jul 2018–Jun 2019", "µmol m$^{-2}$"),
        ("CO", "Sentinel-5P TROPOMI L3, total column", "≈1.1 km", "Jul 2018–Jun 2019", "mmol m$^{-2}$"),
        ("SO$_2$", "Sentinel-5P TROPOMI L3, total column", "≈1.1 km", "Oct 2018–Jun 2019", "µmol m$^{-2}$"),
        ("O$_3$", "Sentinel-5P TROPOMI L3, total column", "≈1.1 km", "Jul 2018–Jun 2019", "DU"),
        ("PM$_{2.5}$", "WashU ACAG satellite-derived annual PM$_{2.5}$", "0.01°", "2018", "µg m$^{-3}$"),
        ("AOD$_{550}$", "MODIS MAIAC MCD19A2 v061 (best-quality)", "1 km", "Jan–Dec 2018", "unitless"),
        ("LULC", "Esri Sentinel-2 10 m Land Use/Land Cover", "10 m", "2018", "class"),
        ("Ground", "MPPCB, 6 monitoring stations", "point", "Feb & Sep 2018", "µg m$^{-3}$")]
cx = [7.2, 8.55, 14.0, 15.25, 17.95]
hy = yb + 0.9
for c_, h_ in zip(cx, ["Layer", "Product", "Native", "Period", "Unit"]):
    text(c_, hy, h_, fontsize=S, weight="bold", color=INK2)
fig.lines.append(Line2D([P(7.15, 0)[0], P(19.7, 0)[0]], [P(0, hy + 0.4)[1]] * 2, transform=fig.transFigure, color=INK2, lw=0.9))
for i, r_ in enumerate(rows):
    yy = hy + 0.5 + i * 0.5
    if i % 2 == 0:
        fig.patches.append(Rectangle(P(7.15, yy + 0.45), 12.55 / W, 0.47 / H, transform=fig.transFigure, fc="white", ec="none", zorder=-3))
    for j, (c_, t_) in enumerate(zip(cx, r_)):
        text(c_, yy + 0.05, t_, fontsize=S, weight="bold" if j == 0 else "normal")
text(7.2, yb + hb - 0.5, "S5P synthetic annual = equal-weight mean of monthly means. No 2018 PM10 grid exists in Earth Engine.",
     fontsize=XS, color=INK2)

# ============================================================ ROW C  maps
yc, hc = 12.3, 8.75
card(0.15, yc, 8.3, hc, "LCZ map and land cover, Bhopal 2018", "4")
img_ax(R(0.25, yc + 1.15, 4.0, 4.5), "LCZ"); img_ax(R(4.3, yc + 1.15, 4.0, 4.5), "LULC2018")
text(2.25, yc + 0.8, "(a) Local Climate Zones", fontsize=B, weight="bold", ha="center")
text(6.3, yc + 0.8, "(b) Esri LULC 2018 (10 m)", fontsize=B, weight="bold", ha="center")
for i, k in enumerate([2, 3, 5, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17]):
    col_, row_ = divmod(i, 7)
    x = 0.3 + col_ * 2.2; yy = yc + 5.85 + row_ * 0.38
    swatch(x, yy, LCZ_COL[k], "#888" if k in (16, 9) else "none"); text(x + 0.33, yy + 0.02, f"{CODE[k]} {NAME[k]}", fontsize=XS)
for i, (n_, c_) in enumerate(LULC):
    x = 4.55 + (i // 4) * 1.95; yy = yc + 5.85 + (i % 4) * 0.38
    swatch(x, yy, c_); text(x + 0.33, yy + 0.02, n_, fontsize=XS)
text(4.55, yc + 7.55, "LULC shown as a cross-check only.", fontsize=XS, color=INK2)

card(8.6, yc, 11.25, hc, "Pixel-level air quality, 100 m (synthetic 2018 annual)", "5")
PX = [("px_NO2", "NO$_2$", "µmol m$^{-2}$", 27.13, 36.42), ("px_SO2", "SO$_2$", "µmol m$^{-2}$", 41.51, 156.99),
      ("px_PM25", "PM$_{2.5}$", "µg m$^{-3}$", 40.47, 43.74), ("px_CO", "CO", "mmol m$^{-2}$", 35.20, 36.32),
      ("px_AOD", "AOD$_{550}$", "unitless", 0.351, 0.515), ("px_O3", "O$_3$", "DU", 262.97, 263.44)]
for i, (nm, lab, unit, lo, hi) in enumerate(PX):
    r_, c_ = divmod(i, 3)
    x = 8.75 + c_ * 3.7; yy = yc + 0.8 + r_ * 3.85
    text(x + 0.05, yy, lab, fontsize=19, weight="bold")
    text(x + 0.05, yy + 0.45, unit, fontsize=XS, color=INK2)
    img_ax(R(x + 0.9, yy + 0.1, 2.75, 2.8), nm)
    cax = fig.add_axes(R(x + 1.0, yy + 3.0, 2.45, 0.17))
    cax.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=RAMP); cax.set_yticks([])
    fmt = (lambda v: f"{v:.3f}") if hi < 1 else (lambda v: f"{v:.2f}" if hi < 100 else f"{v:.1f}")
    cax.set_xticks([0, 255]); cax.set_xticklabels([f"≤{fmt(lo)}", f"≥{fmt(hi)}"], fontsize=XS); cax.tick_params(length=2, pad=2)
text(8.8, yc + hc - 0.42, "Colour stretch = QGIS 2–98 % cumulative cut. AOD: water bodies masked (white).", fontsize=XS, color=INK2)

# ============================================================ ROW D  radial + fingerprints
yd, hd = 21.25, 7.6
card(0.15, yd, 6.9, hd, "NO$_2$ departure from city mean by LCZ", "6")
axr = fig.add_axes(R(0.4, yd + 0.85, 6.4, 5.55), projection="polar")
codes = list(CODE); pct = np.array([w.loc[k, "NO2_pct"] for k in codes]); BASE = 17.0
th = np.linspace(0, 2 * np.pi, len(codes), endpoint=False)
axr.set_theta_offset(np.pi / 2); axr.set_theta_direction(-1)
axr.bar(th, pct, bottom=BASE, width=2 * np.pi / len(codes) * 0.78, color=[LCZ_COL[k] for k in codes],
        edgecolor=[("#555" if k in (16, 9) else "white") for k in codes], lw=0.7)
tt = np.linspace(0, 2 * np.pi, 300)
for r_, ls in [(BASE, "-"), (BASE + 5, ":"), (BASE - 5, ":"), (BASE + 10, ":"), (BASE - 10, ":")]:
    axr.plot(tt, np.full_like(tt, r_), color=INK if ls == "-" else "#b0b0b0", lw=1.4 if ls == "-" else 0.8, ls=ls, zorder=0)
for t_, k, p_ in zip(th, codes, pct):
    axr.text(t_, BASE + max(p_, 0) + 4.6, f"{CODE[k]}\n{p_:+.1f}%", ha="center", va="center", fontsize=S,
             weight="bold" if abs(p_) > 7 else "normal", linespacing=0.95)
axr.set_ylim(0, BASE + 15); axr.set_axis_off()
axr.text(0, 0, f"city mean\n{ep.loc['NO2','city_mean']:.2f}\nµmol m$^{{-2}}$", ha="center", va="center", fontsize=B, weight="bold")
text(0.35, yd + 6.6, "Solid ring = city mean; dotted rings = ±5 %, ±10 %.\nBuilt LCZs 2–8 above; LCZ 9 and natural classes below.", fontsize=XS, color=INK2)

card(7.2, yd, 12.65, hd, "LCZ fingerprints across six variables (standardized class anomaly)", "7")
axp = fig.add_axes(R(8.25, yd + 1.1, 8.1, 4.75)); clean(axp)
xs = np.arange(len(ORDER))
z = {k: [(w.loc[k, v] - ep.loc[v, "city_mean"]) / ep.loc[v, "city_sd"] for v in ORDER] for k in codes}
for k in sorted(codes, key=lambda k: AREA[k]):
    lw = 1.2 + 5 * np.sqrt(AREA[k] / max(AREA.values()))
    ln, = axp.plot(xs, z[k], color=LCZ_COL[k], lw=lw, solid_capstyle="round", zorder=3)
    if k in (16, 9, 8, 14):
        ln.set_path_effects([pe.Stroke(linewidth=lw + 1.3, foreground="#555"), pe.Normal()])
    axp.scatter(xs, z[k], s=18 + lw * 6, color=LCZ_COL[k], edgecolor="#555" if k in (16, 9, 8, 14) else "none", lw=0.4, zorder=4)
ends = sorted((z[k][-1], k) for k in codes); ys_, minsep = [], 0.3
for v_, k in ends:
    ys_.append(v_ if not ys_ or v_ - ys_[-1] >= minsep else ys_[-1] + minsep)
shift = np.mean([v_ for v_, _ in ends]) - np.mean(ys_)
shift -= max(0, ys_[-1] + shift - 1.45)          # keep top label inside the axes
for (v_, k), yv in zip(ends, ys_):
    axp.annotate(f"{CODE[k]} {NAME[k]}", (xs[-1], v_), (xs[-1] + 0.2, yv + shift), fontsize=XS, va="center",
                 arrowprops=dict(arrowstyle="-", color="#aaa", lw=0.6), annotation_clip=False)
for x_ in xs: axp.axvline(x_, color=INK2, lw=0.9, zorder=1)
axp.axhline(0, color=INK, lw=1, ls="--", zorder=2)
axp.set_xticks(xs); axp.set_xticklabels([f"{VLAB[v]}\nη² = {ep.loc[v,'eta2']:.2f}" for v in ORDER], fontsize=S)
axp.tick_params(axis="x", length=0, pad=8); axp.set_xlim(-0.15, xs[-1] + 0.05); axp.set_ylim(-2.45, 1.6)
axp.set_ylabel("(class − city mean) / city SD", fontsize=S); axp.spines["bottom"].set_visible(False)
axp.yaxis.grid(True, color=GRID, lw=0.7); axp.set_axisbelow(True)
text(7.4, yd + 6.75, "Axes ordered by η²; line width ∝ class area; 0 = Bhopal mean.\nBuilt classes separate clearly only on NO$_2$ (high) and SO$_2$ (low).",
     fontsize=XS, color=INK2)

# ============================================================ ROW E  flow + quadrant + ground
ye, he = 29.05, 8.0
card(0.15, ye, 8.1, he, "NO$_2$ map classes by LCZ (area flow)", "8")
axa = fig.add_axes(R(0.25, ye + 1.2, 7.9, 6.0)); axa.set_axis_off(); axa.set_xlim(0, 1); axa.set_ylim(0, 1)
EDGES = [28.96, 30.74, 31.90, 33.30]                       # class limits of the user's QGIS NO2 map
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
xL, xR, nw = 0.37, 0.64, 0.026; fill = {c: YR[c][1] for c in ncls}
for k in left:
    c = cls_of[k]; y0, y1_ = YL[k]; hh = (y1_ - y0) * sR; r1 = fill[c]; r0 = r1 - hh; fill[c] = r0
    xm = (xL + nw + xR) / 2
    verts = [(xL + nw, y1_), (xm, y1_), (xm, r1), (xR, r1), (xR, r0), (xm, r0), (xm, y0), (xL + nw, y0), (xL + nw, y1_)]
    cp = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
    axa.add_patch(PathPatch(Path(verts, cp), fc=LCZ_COL[k], ec="none", alpha=0.45 if k != 15 else 0.3))
    axa.add_patch(Rectangle((xL, y0), nw, y1_ - y0, fc=LCZ_COL[k], ec="#666" if k in (16, 9) else "none", lw=0.4))
lab_y, prev = {}, 2
for k in left:
    yc_ = min(sum(YL[k]) / 2, prev - 0.064); lab_y[k] = yc_; prev = yc_
low = min(lab_y.values())
if low < 0.01:
    for k in left: lab_y[k] += (0.01 - low) * (1 - (lab_y[k] - low) / (1 - low))
for k in left:
    axa.annotate(f"{CODE[k]} {NAME[k]}  {AREA[k]:.1f} km²", (xL, sum(YL[k]) / 2), (xL - 0.015, lab_y[k]),
                 ha="right", va="center", fontsize=XS, arrowprops=dict(arrowstyle="-", color="#bbb", lw=0.5))
for c in ncls:
    y0, y1_ = YR[c]; a_ = sum(AREA[k] for k in codes if cls_of[k] == c)
    axa.add_patch(Rectangle((xR, y0), nw, y1_ - y0, fc=CLS5[c - 1], ec="#888", lw=0.5))
    axa.text(xR + nw + 0.015, (y0 + y1_) / 2, f"{CLAB[c-1]}\n{a_:.1f} km² · {100*a_/TOT:.1f} %",
             fontsize=13, va="center", linespacing=1.05, weight="bold" if c == 5 else "normal")
text(2.3, ye + 0.85, "LCZ class", fontsize=XS, weight="bold", color=INK2)
text(5.3, ye + 0.85, "NO$_2$ class, µmol m$^{-2}$", fontsize=XS, weight="bold", color=INK2)
text(0.3, ye + he - 0.45, "Band height ∝ area (95 m grid); classes < 1 % at a minimum height.", fontsize=XS, color=INK2)

card(8.4, ye, 5.6, he, "Pollutant vs urban form", "9")
axq = fig.add_axes(R(9.5, ye + 1.05, 4.25, 5.1)); clean(axq)
axq.axvspan(0.14, 0.45, color="#e8eef7", zorder=0)
axq.axhline(0, color=INK, lw=1); axq.axvline(0.06, color="#aaa", lw=0.8, ls=":"); axq.axvline(0.14, color="#aaa", lw=0.8, ls=":")
OFF = {"NO2": (-0.015, -0.22, "right"), "SO2": (0.012, 0.17, "left"), "PM25": (0.012, 0.2, "left"),
       "CO": (-0.012, 0.18, "right"), "AOD550": (0.012, 0.16, "left"), "O3": (0.0, -0.22, "left")}
for v in ORDER:
    e_, d_ = ep.loc[v, "eta2"], ep.loc[v, "d_built_minus_natural"]
    col = RED if d_ > 0.3 else (BLUE if d_ < -0.3 else "#8a8a8a")
    axq.scatter(e_, d_, s=200 + 1400 * e_, color=col, edgecolor="white", lw=1.5, zorder=3)
    p_ = ep.loc[v, "pct_built_vs_natural"]; dx, dy, ha = OFF[v]
    axq.text(e_ + dx, d_ + dy, f"{VLAB[v]} {p_:+.{2 if abs(p_) < 0.1 else 1}f}%", fontsize=XS, ha=ha, va="center")
axq.set_xlim(0, 0.45); axq.set_ylim(-1.0, 1.3); axq.set_xticks([0, 0.1, 0.2, 0.3, 0.4])
axq.set_xlabel("η²  (variance explained by LCZ)", fontsize=S); axq.set_ylabel("d  (built − natural, city SD)", fontsize=S)
axq.text(0.146, 1.27, "large η²", fontsize=XS, color=NAVY, va="top")
axq.text(0.44, 0.05, "higher over built ↑", fontsize=XS, color=RED, ha="right", va="bottom")
axq.text(0.44, -0.05, "higher over natural ↓", fontsize=XS, color=BLUE, ha="right", va="top")
axq.yaxis.grid(True, color=GRID, lw=0.6); axq.set_axisbelow(True)
text(8.6, ye + he - 0.85, "Bubble size ∝ η²; label = built vs natural\nmean difference. η² guides: 0.06, 0.14.", fontsize=XS, color=INK2)

card(14.15, ye, 5.7, he, "Ground check: MPPCB, 2018", "10")
st = gr.pivot(index="station", columns="month", values=["PM10_mean", "PM25_mean"]).sort_values(("PM10_mean", "Feb"))
FEB, SEP = CAT[1], CAT[0]
names = [s_.replace("CETP ", "").replace("Paryawaran Parisar", "Paryawaran") for s_ in st.index]
for j, (var, lim, lab) in enumerate([("PM10_mean", 100, "PM$_{10}$"), ("PM25_mean", 60, "PM$_{2.5}$")]):
    ax = fig.add_axes(R(15.8 + j * 2.0, ye + 1.35, 1.7, 5.0)); clean(ax)
    yy = np.arange(len(st))
    ax.hlines(yy, st[(var, "Sep")], st[(var, "Feb")], color="#c8c8c8", lw=3, zorder=1)
    ax.scatter(st[(var, "Feb")], yy, color=FEB, s=70, zorder=3); ax.scatter(st[(var, "Sep")], yy, color=SEP, s=70, zorder=3)
    ax.axvline(lim, color=RED, lw=1.3, ls="--", zorder=0)
    ax.text(lim, len(st) - 0.3, f"NAAQS {lim}", color=RED, fontsize=XS, ha="center", va="bottom")
    ax.set_yticks(yy); ax.set_yticklabels(names if j == 0 else [], fontsize=S)
    ax.set_ylim(-0.6, len(st) + 0.4); ax.set_xlim(0, 190 if j == 0 else 80); ax.set_xticks([0, 100] if j == 0 else [0, 50])
    ax.set_xlabel(f"{lab} (µg m$^{{-3}}$)", fontsize=S); ax.xaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    if j: ax.tick_params(axis="y", length=0)
fig.legend(handles=[Line2D([], [], marker="o", ls="", color=FEB, ms=10, label="Feb (dry)"),
                    Line2D([], [], marker="o", ls="", color=SEP, ms=10, label="Sep (monsoon)")],
           loc="lower left", bbox_to_anchor=P(14.35, ye + he - 0.12), ncol=2, frameon=False, fontsize=S, handletextpad=0.2)
text(14.35, ye + 0.8, "Monthly means vs 24-h NAAQS (indicative)", fontsize=XS, color=INK2)

# ============================================================ ROW F  findings + caveats
yf, hf = 37.25, 4.45
card(0.15, yf, 11.9, hf, "Key findings", None)
no2, so2 = ep.loc["NO2"], ep.loc["SO2"]
F = [f"NO$_2$ is most tied to urban form: LCZ explains {100*no2.eta2:.1f} % of pixel variance;\nbuilt LCZs average "
     f"{no2.built_mean:.2f} vs {no2.natural_mean:.2f} µmol m$^{{-2}}$ (+{no2.pct_built_vs_natural:.1f} %, d = +{no2.d_built_minus_natural:.2f}).",
     f"Highest NO$_2$: LCZ 5 ({w.loc[5,'NO2']:.2f}), 3 ({w.loc[3,'NO2']:.2f}), 8 ({w.loc[8,'NO2']:.2f}); lowest: E ({w.loc[15,'NO2']:.2f}), C ({w.loc[13,'NO2']:.2f}).",
     f"SO$_2$ runs the other way: {so2.pct_built_vs_natural:.1f} % over built LCZs (d = {so2.d_built_minus_natural:.2f}); cause not tested.",
     "PM$_{2.5}$, CO, AOD, O$_3$: built–natural gaps < 0.6 %; little LCZ structure.",
     "Ground PM$_{10}$ > 100 µg m$^{-3}$ at 5 of 6 stations in Feb; all below it in Sep."]
yy = yf + 0.25
for i, t_ in enumerate(F):
    yy += 0.62 if i == 0 else 0.62 + 0.3 * F[i - 1].count("\n")
    text(0.35, yy + 0.02, "●", color=CAT[i], fontsize=B); text(0.7, yy, t_, fontsize=B)
card(12.2, yf, 7.65, hf, "Caveats", None)
C = ["Satellite columns are not surface\nconcentrations (except PM$_{2.5}$).",
     "S5P ≈ 1.1 km data resampled to 100 m\nadds no new spatial detail.",
     "Associations, not causation; no\nsignificance tests (spatial autocorrelation).",
     "Ground data: 6 stations, 2 months only."]
yy = yf + 0.25
for i, t_ in enumerate(C):
    yy += 0.62 if i == 0 else 0.62 + 0.3 * C[i - 1].count("\n")
    text(12.4, yy, "–", fontsize=B); text(12.7, yy, t_, fontsize=B)

text(0.15, H - 0.08, "Sources: Demuzere et al. (2022) global LCZ map (doi:10.5281/zenodo.6364594); Copernicus Sentinel-5P TROPOMI L3; NASA MODIS MCD19A2 v061;\n"
     "WashU ACAG PM$_{2.5}$; Esri Sentinel-2 10 m LULC; MPPCB station data. Maps: QGIS (EPSG:32643). Analysis: Google Earth Engine, QGIS, Python.",
     fontsize=XS, color=INK2, va="bottom")
fig.savefig(OUT, dpi=300, facecolor="white")
from PIL import Image as _I
_I.MAX_IMAGE_PIXELS = None
im = _I.open(OUT); s_ = 7900 / im.height
im.resize((round(im.width * s_), 7900), _I.LANCZOS).save(str(OUT).replace(".png", "_share.png"), optimize=True)
print("saved", OUT)
