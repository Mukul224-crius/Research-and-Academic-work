"""One-page scientific dashboard: Bhopal LCZ x satellite air quality (2018).

Every number is read from the project's own exported data:
  data/LCZ_pollutant_wide_for_QGIS_join.csv   per-LCZ class means (100 m grid)
  data/LCZ_explanatory_power_2018.csv          eta^2, Cohen-type d, built/natural means
  data/LCZ_AQ_class_area_by_jenks_class.csv    NO2 Jenks classes (areas from 95 m LCZ grid)
  data/MPPCB_station_month_means_2018.csv      ground PM10 / PM2.5 monthly means
LCZ pixel counts are from LCZ_Clipped.tif (QGIS, 95.1595 m cells).
Output: figures/Dashboard_Bhopal_LCZ_AirQuality_2018.png (300 dpi)
"""
import pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, PathPatch
from matplotlib.path import Path
from matplotlib.lines import Line2D

ROOT = pathlib.Path(__file__).resolve().parents[1]
D = ROOT / "data"
OUT = ROOT / "figures" / "Dashboard_Bhopal_LCZ_AirQuality_2018.png"

INK, INK2, GRID, PANEL = "#191919", "#666666", "#e6e6e6", "#f7f8fa"
NAVY, BLUE, RED = "#14325c", "#1757ac", "#c42b2c"
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left"})

CODE = {2: "2", 3: "3", 5: "5", 6: "6", 8: "8", 9: "9", 11: "A", 12: "B", 13: "C",
        14: "D", 15: "E", 16: "F", 17: "G"}
NAME = {2: "Compact midrise", 3: "Compact low-rise", 5: "Open midrise", 6: "Open low-rise",
        8: "Large low-rise", 9: "Sparsely built", 11: "Dense trees", 12: "Scattered trees",
        13: "Bush, scrub", 14: "Low plants", 15: "Bare rock/paved", 16: "Bare soil/sand", 17: "Water"}
LCZ_COL = {2: "#d10000", 3: "#ff0000", 5: "#ff6600", 6: "#ff9955", 8: "#bcbcbc", 9: "#ffccaa",
           11: "#006a00", 12: "#00aa00", 13: "#648525", 14: "#b9db79", 15: "#000000",
           16: "#fbf7ae", 17: "#6a6aff"}
BUILT = {2, 3, 5, 6, 8, 9}
PX95 = {2: 26, 3: 4117, 5: 45, 6: 14741, 8: 2112, 9: 3609, 11: 415, 12: 183, 13: 167,
        14: 16184, 15: 334, 16: 925, 17: 2584}
CELL = 95.15951108764078 ** 2 / 1e6
AREA = {k: v * CELL for k, v in PX95.items()}
TOT = sum(AREA.values()); A_BUILT = sum(AREA[k] for k in BUILT)

w = pd.read_csv(D / "LCZ_pollutant_wide_for_QGIS_join.csv").set_index("LCZ")
ep = pd.read_csv(D / "LCZ_explanatory_power_2018.csv").set_index("pollutant")
jk = pd.read_csv(D / "LCZ_AQ_class_area_by_jenks_class.csv")
jk = jk[jk.pollutant == "NO2"].drop_duplicates("class_no").sort_values("class_no")
gr = pd.read_csv(D / "MPPCB_station_month_means_2018.csv")
VLAB = {"NO2": "NO$_2$", "SO2": "SO$_2$", "PM25": "PM$_{2.5}$", "CO": "CO",
        "AOD550": "AOD$_{550}$", "O3": "O$_3$"}
VCOL = {"NO2": "NO2", "SO2": "SO2", "PM25": "PM25", "CO": "CO", "AOD550": "AOD550", "O3": "O3"}
ORDER = ep.sort_values("eta2", ascending=False).index.tolist()   # by explanatory power
assert abs(ep.loc["NO2", "eta2"] - 0.3951) < 1e-3

fig = plt.figure(figsize=(20, 13.4), facecolor="white")

def card(x, y, wd, ht, title=None, num=None):
    """Light panel background with a numbered title in figure coords."""
    fig.patches.append(FancyBboxPatch((x, y), wd, ht, boxstyle="round,pad=0,rounding_size=0.006",
                                      transform=fig.transFigure, fc=PANEL, ec="#d9dde3", lw=0.8,
                                      zorder=-5))
    if title:
        if num:
            fig.patches.append(FancyBboxPatch((x + 0.006, y + ht - 0.027), 0.016, 0.019,
                               boxstyle="round,pad=0,rounding_size=0.004", transform=fig.transFigure,
                               fc=NAVY, ec="none", zorder=-4))
            fig.text(x + 0.014, y + ht - 0.0175, num, color="white", fontsize=9.5,
                     weight="bold", ha="center", va="center")
        fig.text(x + (0.027 if num else 0.008), y + ht - 0.0175, title, fontsize=11.5,
                 weight="bold", color=NAVY, va="center")

def clean(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)

# ================================================================= header
fig.patches.append(Rectangle((0, 0.935), 1, 0.065, transform=fig.transFigure, fc=NAVY, ec="none"))
fig.text(0.012, 0.976, "Bhopal Local Climate Zones × Satellite Air Quality (2018)",
         color="white", fontsize=22, weight="bold", va="center")
fig.text(0.012, 0.950, "From multi-source Earth-observation data to an LCZ-wise air-quality "
         "assessment  ·  Google Earth Engine + QGIS workflow  ·  Bhopal, Madhya Pradesh, India",
         color="#c9d6ea", fontsize=11.5, va="center")
for i, (big, small) in enumerate([("13", "LCZ classes"), ("6", "air-quality variables"),
                                  ("100 m", "analysis grid"), ("2018", "reference year")]):
    x = 0.715 + i * 0.071
    fig.text(x, 0.972, big, color="white", fontsize=17, weight="bold", ha="center", va="center")
    fig.text(x, 0.949, small, color="#c9d6ea", fontsize=8.5, ha="center", va="center")

# ================================================================= ROW 1
R1y, R1h = 0.665, 0.258
# ---- 1. study area + LCZ composition waffle
card(0.008, R1y, 0.160, R1h, "Study area", "1")
facts = [("≈ 411 km²", "LCZ-mapped area (95 m grid)"),
         (f"{A_BUILT:.1f} km²", f"built LCZs 2–9 ({100*A_BUILT/TOT:.1f} %)"),
         (f"{TOT-A_BUILT:.1f} km²", "natural LCZs A–G"),
         ("41,982", "valid 100 m pixels in GEE")]
for i, (b, s) in enumerate(facts):
    yy = R1y + R1h - 0.048 - i * 0.0265
    fig.text(0.016, yy, b, fontsize=12.5, weight="bold", color=INK, va="center")
    fig.text(0.016, yy - 0.012, s, fontsize=8, color=INK2, va="center")
# waffle: 10 x 10, largest-remainder rounding of area shares
order_w = [3, 2, 5, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17]
raw = np.array([100 * AREA[k] / TOT for k in order_w]); cells = np.floor(raw).astype(int)
for j in np.argsort(-(raw - cells))[: 100 - cells.sum()]: cells[j] += 1
seq = [k for k, c in zip(order_w, cells) for _ in range(c)]
axw = fig.add_axes([0.020, R1y + 0.010, 0.080, 0.084]); axw.set_axis_off()
for i, k in enumerate(seq):
    r, c = divmod(i, 10)
    axw.add_patch(Rectangle((c, 9 - r), 0.88, 0.88, fc=LCZ_COL[k], ec="#8a8a8a" if k == 16 else "none", lw=0.4))
axw.set_xlim(0, 10); axw.set_ylim(0, 10); axw.set_aspect("equal")
fig.text(0.110, R1y + 0.100, "LCZ composition\n1 square = 1 % of area", fontsize=7.6, color=INK2, va="top")
for i, k in enumerate([6, 14, 3, 9, 17, 8]):
    yy = R1y + 0.072 - i * 0.0112
    fig.patches.append(Rectangle((0.110, yy - 0.004), 0.006, 0.008, transform=fig.transFigure,
                                 fc=LCZ_COL[k], ec="none"))
    fig.text(0.119, yy, f"{CODE[k]}  {100*AREA[k]/TOT:.1f} %", fontsize=7.4, va="center", color=INK)

# ---- 2. data sources table
card(0.174, R1y, 0.262, R1h, "Data inputs", "2")
rows = [("LCZ", "RUB/RUBCLIM/LCZ/global_lcz_map — LCZ_Filter", "≈100 m", "class"),
        ("NO$_2$", "COPERNICUS/S5P/OFFL/L3_NO2 (tropospheric)", "≈1.1 km", "µmol m$^{-2}$"),
        ("CO", "COPERNICUS/S5P/OFFL/L3_CO", "≈1.1 km", "mmol m$^{-2}$"),
        ("SO$_2$", "S5P NRTI → OFFL L3_SO2 (9 months)", "≈1.1 km", "µmol m$^{-2}$"),
        ("O$_3$", "S5P NRTI → OFFL L3_O3", "≈1.1 km", "DU"),
        ("PM$_{2.5}$", "WashU ACAG global annual (sat-io)", "0.01°", "µg m$^{-3}$"),
        ("AOD$_{550}$", "MODIS MAIAC MCD19A2 (QA best)", "1 km", "–"),
        ("Ground", "MPPCB, 6 stations (PM10, PM$_{2.5}$)", "point", "µg m$^{-3}$")]
x0 = 0.182; cols = [0, 0.040, 0.183, 0.222]
hy = R1y + R1h - 0.045
for c, h in zip(cols, ["Layer", "Product / GEE collection", "Native", "Unit"]):
    fig.text(x0 + c, hy, h, fontsize=8.3, weight="bold", color=INK2, va="center")
fig.lines.append(Line2D([x0, 0.428], [hy - 0.009] * 2, transform=fig.transFigure, color=INK2, lw=0.7))
for i, r in enumerate(rows):
    yy = hy - 0.022 - i * 0.0205
    if i % 2 == 0:
        fig.patches.append(Rectangle((x0 - 0.003, yy - 0.0105), 0.249, 0.021, transform=fig.transFigure,
                                     fc="white", ec="none", zorder=-3))
    for j, (c, t) in enumerate(zip(cols, r)):
        fig.text(x0 + c, yy, t, fontsize=8 if j != 1 else 7.5, va="center",
                 color=INK, weight="bold" if j == 0 else "normal")
fig.text(x0, R1y + 0.008, "S5P synthetic annual = equal-weight mean of monthly means, Jul 2018–Jun 2019\n"
         "(S5P L3 starts mid-2018; SO$_2$ lacks Jul–Sep 2018). PM10 not available as a 2018 GEE grid.",
         fontsize=7.2, color=INK2, va="bottom")

# ---- 3. workflow
card(0.442, R1y, 0.550, R1h, "Methodological workflow", "3")
steps = [("DATA\nACQUISITION", CAT[0], ["LCZ map (Demuzere et al.", "2022), LCZ_Filter band",
          "Sentinel-5P TROPOMI L3", "MODIS MAIAC AOD", "WashU PM$_{2.5}$ · MPPCB data"]),
         ("PRE-PROCESSING\n(GEE)", CAT[1], ["Monthly means →", "synthetic 2018 annual",
          "Unit conversion", "(mol m$^{-2}$ → µmol m$^{-2}$, DU)", "AOD QA mask · scale 0.001"]),
         ("SPATIAL\nINTEGRATION", CAT[2], ["Bilinear resample to", "100 m, EPSG:32643",
          "Clip to Bhopal boundary", "41,982 valid pixels", "(≈ 419.8 km²)"]),
         ("LCZ ZONAL\nANALYSIS", CAT[5], ["Count · mean · SD per", "LCZ (13 classes × 6 var.)",
          "QGIS: dissolve + join", "→ rasterize LCZ-average", "layers · Jenks 5 classes"]),
         ("STATISTICAL\nASSESSMENT", CAT[4], ["Area-weighted city mean", "η² = SS$_B$ / (SS$_B$+SS$_W$)",
          "d = (M$_{built}$ − M$_{nat}$) / S", "built = LCZ 2,3,5,6,8,9", "natural = LCZ A–G"])]
bw, gap = 0.094, 0.0145; sx = 0.452
for i, (t, col, lines) in enumerate(steps):
    x = sx + i * (bw + gap); ytop = R1y + R1h - 0.036
    fig.patches.append(FancyBboxPatch((x, ytop - 0.046), bw, 0.046, boxstyle="round,pad=0,rounding_size=0.006",
                                      transform=fig.transFigure, fc=col, ec="none"))
    fig.text(x + 0.012, ytop - 0.023, str(i + 1), color="white", fontsize=19, weight="bold", va="center", ha="center")
    fig.text(x + 0.024, ytop - 0.023, t, color="white", fontsize=8.6, weight="bold", va="center", linespacing=1.1)
    fig.patches.append(FancyBboxPatch((x, R1y + 0.060), bw, ytop - 0.050 - (R1y + 0.060),
                                      boxstyle="round,pad=0,rounding_size=0.005", transform=fig.transFigure,
                                      fc="white", ec=col, lw=1.2))
    for k, ln in enumerate(lines):
        fig.text(x + 0.006, ytop - 0.064 - k * 0.0175, ln, fontsize=7.9, color=INK, va="center")
    if i < 4:
        fig.patches.append(FancyArrowPatch((x + bw + 0.001, ytop - 0.023), (x + bw + gap - 0.001, ytop - 0.023),
                                           transform=fig.transFigure, arrowstyle="-|>", mutation_scale=16,
                                           color=INK2, lw=1.6))
# outputs strip
fig.patches.append(FancyBboxPatch((sx, R1y + 0.010), 5 * bw + 4 * gap, 0.040,
                                  boxstyle="round,pad=0,rounding_size=0.005", transform=fig.transFigure,
                                  fc="#e8eef7", ec="none"))
fig.text(sx + 0.008, R1y + 0.030, "OUTPUTS ▸", fontsize=9, weight="bold", color=NAVY, va="center")
fig.text(sx + 0.060, R1y + 0.030,
         "6 pixel maps (100 m)  ·  6 LCZ-average maps  ·  78 class statistics (13 × 6)  ·  "
         "Jenks class areas  ·  η² and d effect sizes  ·  ground check (Feb, Sep)",
         fontsize=8.6, color=INK, va="center")

# ================================================================= ROW 2
R2y, R2h = 0.345, 0.310
# ---- 4. map placeholders
card(0.008, R2y, 0.262, R2h, "Spatial outputs", "4")
for i, (lab, sub) in enumerate([("(a) LCZ map, Bhopal", "LCZ_Clipped.tif · 95.16 m · 2018"),
                                ("(b) NO$_2$ synthetic annual", "100 m bilinear · µmol m$^{-2}$")]):
    x = 0.016 + i * 0.128
    fig.patches.append(FancyBboxPatch((x, R2y + 0.040), 0.118, R2h - 0.078, boxstyle="round,pad=0,rounding_size=0.004",
                                      transform=fig.transFigure, fc="white", ec="#c42b2c", lw=1.1, ls=(0, (4, 3))))
    fig.text(x + 0.059, R2y + 0.040 + (R2h - 0.078) / 2, "INSERT\nQGIS MAP\nEXPORT", ha="center",
             va="center", fontsize=10, color="#c42b2c", weight="bold", alpha=0.75)
    fig.text(x, R2y + 0.027, lab, fontsize=8.6, weight="bold", color=INK, va="center")
    fig.text(x, R2y + 0.012, sub, fontsize=7.4, color=INK2, va="center")

# ---- 5. radial NO2 chart
card(0.276, R2y, 0.250, R2h, "NO$_2$ departure from city mean by LCZ", "5")
axr = fig.add_axes([0.301, R2y + 0.048, 0.200, R2h - 0.083], projection="polar")
codes = list(CODE)
pct = np.array([w.loc[k, "NO2_pct"] for k in codes])
BASE = 17.0
th = np.linspace(0, 2 * np.pi, len(codes), endpoint=False)
axr.set_theta_offset(np.pi / 2); axr.set_theta_direction(-1)
axr.bar(th, pct, bottom=BASE, width=2 * np.pi / len(codes) * 0.78,
        color=[LCZ_COL[k] for k in codes], edgecolor=[("#555" if k in (16, 9) else "white") for k in codes], lw=0.6)
tt = np.linspace(0, 2 * np.pi, 300)
for r, ls, lab in [(BASE, "-", "0 %"), (BASE + 5, ":", "+5 %"), (BASE - 5, ":", "−5 %"), (BASE + 10, ":", "+10 %"), (BASE - 10, ":", "−10 %")]:
    axr.plot(tt, np.full_like(tt, r), color=INK if ls == "-" else "#b0b0b0", lw=1.1 if ls == "-" else 0.7, ls=ls, zorder=0)
for t, k, p in zip(th, codes, pct):
    rr = BASE + max(p, 0) + 3.4
    axr.text(t, rr, f"{CODE[k]}\n{p:+.1f}%", ha="center", va="center", fontsize=7.4,
             color=INK, weight="bold" if abs(p) > 7 else "normal", linespacing=0.95)
axr.set_ylim(0, BASE + 13); axr.set_axis_off()
axr.text(0, 0, f"city mean\n{ep.loc['NO2','city_mean']:.2f}\nµmol m$^{{-2}}$", ha="center", va="center",
         fontsize=8, color=INK, weight="bold")
fig.text(0.284, R2y + 0.010, "Bars grow outward (above mean) or inward (below) from the solid 0 % ring;\n"
         "dotted rings mark ±5 % and ±10 %.\n"
         "Built LCZs 2–8 sit above; LCZ 9 and all natural classes (A–G) below.",
         fontsize=7.4, color=INK2, va="bottom")

# ---- 6. parallel coordinates
card(0.532, R2y, 0.460, R2h, "LCZ fingerprints across six variables (standardized class anomaly)", "6")
axp = fig.add_axes([0.565, R2y + 0.055, 0.370, R2h - 0.105]); clean(axp)
xs = np.arange(len(ORDER))
z = {k: [(w.loc[k, VCOL[v]] - ep.loc[v, "city_mean"]) / ep.loc[v, "city_sd"] for v in ORDER] for k in codes}
for k in sorted(codes, key=lambda k: AREA[k]):
    lw = 0.8 + 3.8 * np.sqrt(AREA[k] / max(AREA.values()))
    ln, = axp.plot(xs, z[k], color=LCZ_COL[k], lw=lw, alpha=0.95, solid_capstyle="round", zorder=3)
    if k in (16, 9, 8, 14):
        ln.set_path_effects([pe.Stroke(linewidth=lw + 1.0, foreground="#555555"), pe.Normal()])
    axp.scatter(xs, z[k], s=10 + lw * 4, color=LCZ_COL[k], edgecolor="#555" if k in (16, 9, 8, 14) else "none",
                lw=0.4, zorder=4)
# label right ends with simple vertical de-overlap
ends = sorted(((z[k][-1], k) for k in codes))
ys, minsep = [], 0.17
for v, k in ends:
    y = v if not ys or v - ys[-1] >= minsep else ys[-1] + minsep
    ys.append(y)
shift = (np.mean([v for v, _ in ends]) - np.mean(ys))
for (v, k), y in zip(ends, ys):
    axp.annotate(f"{CODE[k]} {NAME[k]}", (xs[-1], v), (xs[-1] + 0.18, y + shift), fontsize=7.2,
                 va="center", color=INK, arrowprops=dict(arrowstyle="-", color="#aaaaaa", lw=0.5))
for x in xs:
    axp.axvline(x, color=INK2, lw=0.8, zorder=1)
axp.axhline(0, color=INK, lw=0.9, ls="--", zorder=2)
axp.set_xticks(xs)
axp.set_xticklabels([f"{VLAB[v]}\nη² = {ep.loc[v,'eta2']:.2f}" for v in ORDER], fontsize=8.6)
axp.tick_params(axis="x", length=0, pad=6)
axp.set_xlim(-0.15, xs[-1] + 0.05)
axp.set_ylabel("(class mean − city mean) / city SD", fontsize=8.4)
axp.yaxis.grid(True, color=GRID, lw=0.6); axp.set_axisbelow(True)
axp.spines["bottom"].set_visible(False)
fig.text(0.540, R2y + 0.010, "Axes ordered by η² (share of pixel variance explained by LCZ class). "
         "Line width ∝ class area. 0 = Bhopal mean. Built classes separate clearly only on NO$_2$ (high) and SO$_2$ (low).",
         fontsize=7.4, color=INK2, va="bottom")

# ================================================================= ROW 3
R3y, R3h = 0.028, 0.307
# ---- 7. alluvial LCZ -> NO2 Jenks class
card(0.008, R3y, 0.330, R3h, "Where each LCZ lands in the NO$_2$ map classes (area flow)", "7")
axa = fig.add_axes([0.016, R3y + 0.030, 0.314, R3h - 0.082]); axa.set_axis_off()
axa.set_xlim(0, 1); axa.set_ylim(0, 1)
cls_of = {}
for _, r in jk.iterrows():
    for c in r.lcz_classes.split():
        cls_of[[k for k, v in CODE.items() if v == c][0]] = int(r.class_no)
assert set(cls_of) == set(codes)
MINH = 0.008                                         # display floor so tiny classes stay visible
left = sorted(codes, key=lambda k: (-cls_of[k], -w.loc[k, "NO2"]))
gapL, gapR = 0.006, 0.030
avail = 1 - gapL * (len(left) - 1) - 0.02
h = {k: max(AREA[k] / TOT * avail, MINH) for k in left}
s = avail / sum(h.values()); h = {k: v * s for k, v in h.items()}
YL, y = {}, 0.99
for k in left:
    YL[k] = (y - h[k], y); y -= h[k] + gapL
ncls = sorted(jk.class_no, reverse=True)
hr = {c: sum(h[k] for k in left if cls_of[k] == c) for c in ncls}
availR = 1 - gapR * (len(ncls) - 1) - 0.02; sR = availR / sum(hr.values())
YR, y = {}, 0.99
for c in ncls:
    YR[c] = (y - hr[c] * sR, y); y -= hr[c] * sR + gapR
JC = {1: "#fff2b2", 2: "#fed976", 3: "#fd8d3c", 4: "#e31a1c", 5: "#800026"}
xL, xR, nw = 0.26, 0.70, 0.022
fill = {c: YR[c][1] for c in ncls}
for k in left:
    c = cls_of[k]; y0, y1 = YL[k]; hh = (y1 - y0) * sR
    r1 = fill[c]; r0 = r1 - hh; fill[c] = r0
    xm = (xL + nw + xR) / 2
    verts = [(xL + nw, y1), (xm, y1), (xm, r1), (xR, r1), (xR, r0), (xm, r0), (xm, y0), (xL + nw, y0), (xL + nw, y1)]
    codes_p = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.LINETO, Path.CURVE4, Path.CURVE4, Path.CURVE4, Path.CLOSEPOLY]
    axa.add_patch(PathPatch(Path(verts, codes_p), fc=LCZ_COL[k], ec="none", alpha=0.45 if k != 15 else 0.30))
    axa.add_patch(Rectangle((xL, y0), nw, y1 - y0, fc=LCZ_COL[k], ec="#666" if k in (16, 9) else "none", lw=0.4))
# left labels with de-overlap
lab_y, prev = {}, 2
for k in left:
    yc = sum(YL[k]) / 2; yc = min(yc, prev - 0.047); lab_y[k] = yc; prev = yc
if lab_y[left[-1]] < 0.01:
    off = 0.01 - lab_y[left[-1]]
    for k in reversed(left):
        lab_y[k] += off
        if k != left[0]:
            nxt = left[left.index(k) - 1]
            if lab_y[nxt] - lab_y[k] >= 0.047: break
for k in left:
    axa.annotate(f"{CODE[k]} {NAME[k]}  {AREA[k]:.1f} km²", (xL, sum(YL[k]) / 2), (xL - 0.012, lab_y[k]),
                 ha="right", va="center", fontsize=6.9, color=INK,
                 arrowprops=dict(arrowstyle="-", color="#bbbbbb", lw=0.4))
for c in ncls:
    r = jk[jk.class_no == c].iloc[0]; y0, y1 = YR[c]
    axa.add_patch(Rectangle((xR, y0), nw, y1 - y0, fc=JC[c], ec="#999" if c == 1 else "none", lw=0.4))
    rng = f"{r.lower:.1f}" if r.lower == r.upper else f"{r.lower:.1f}–{r.upper:.1f}"
    axa.text(xR + nw + 0.012, (y0 + y1) / 2, f"{rng} µmol m$^{{-2}}$\n{r.area_km2:.1f} km² · {r.share_pct:.1f} %",
             fontsize=7.3, va="center", color=INK, linespacing=1.05,
             weight="bold" if c == 5 else "normal")
axa.text(xL + nw / 2, 1.035, "LCZ class", ha="center", fontsize=8, weight="bold", color=INK2)
axa.text(xR + nw / 2, 1.035, "NO$_2$ Jenks class", ha="left", fontsize=8, weight="bold", color=INK2)
fig.text(0.016, R3y + 0.008, "Band height ∝ LCZ area (95 m grid); classes < 1 % enlarged to a minimum height for legibility.",
         fontsize=7.0, color=INK2, va="bottom")

# ---- 8. eta2 vs d quadrant
card(0.344, R3y, 0.205, R3h, "Which pollutants follow urban form?", "8")
axq = fig.add_axes([0.378, R3y + 0.062, 0.160, R3h - 0.105]); clean(axq)
axq.axvspan(0.14, 0.45, color="#e8eef7", zorder=0)
axq.axhline(0, color=INK, lw=0.9); axq.axvline(0.06, color="#aaaaaa", lw=0.7, ls=":")
axq.axvline(0.14, color="#aaaaaa", lw=0.7, ls=":")
for v in ORDER:
    e, d = ep.loc[v, "eta2"], ep.loc[v, "d_built_minus_natural"]
    col = RED if d > 0.3 else (BLUE if d < -0.3 else "#8a8a8a")
    axq.scatter(e, d, s=110 + 900 * e, color=col, edgecolor="white", lw=1.2, zorder=3)
    dx, dy, ha = {"NO2": (0.012, -0.12, "left"), "SO2": (0.012, 0.12, "left"), "PM25": (0.015, 0.10, "left"),
                  "CO": (0.012, 0.10, "left"), "AOD550": (0.012, 0.11, "left"), "O3": (0.010, -0.17, "left")}[v]
    axq.text(e + dx, d + dy, f"{VLAB[v]}\n{ep.loc[v,'pct_built_vs_natural']:+.{2 if abs(ep.loc[v,'pct_built_vs_natural'])<0.1 else 1}f} %", fontsize=7.6, ha=ha,
             va="center", color=INK, linespacing=1.0)
axq.set_xlim(0, 0.45); axq.set_ylim(-1.0, 1.3)
axq.set_xlabel("η²  (variance explained by LCZ)", fontsize=8.2)
axq.set_ylabel("d  (built − natural, in city SD)", fontsize=8.2)
axq.text(0.145, 1.22, "large (η² ≥ 0.14)", fontsize=6.8, color=NAVY, va="top")
axq.text(0.062, -0.94, "medium", fontsize=6.6, color=INK2, va="bottom")
axq.text(0.44, 0.06, "higher over\nbuilt ↑", fontsize=6.8, color=RED, ha="right", va="bottom")
axq.text(0.44, -0.06, "higher over\nnatural ↓", fontsize=6.8, color=BLUE, ha="right", va="top")
axq.yaxis.grid(True, color=GRID, lw=0.5); axq.set_axisbelow(True)
fig.text(0.352, R3y + 0.008, "Bubble size ∝ η²; label = built vs natural mean difference.\n"
         "η² guide lines: 0.06 medium, 0.14 large (Cohen).", fontsize=7.0, color=INK2, va="bottom")

# ---- 9. ground stations dumbbell
card(0.555, R3y, 0.215, R3h, "Ground check: MPPCB stations, 2018", "9")
st = gr.pivot(index="station", columns="month", values=["PM10_mean", "PM25_mean"])
st = st.sort_values(("PM10_mean", "Feb"))
FEB, SEP = CAT[1], CAT[0]
for j, (var, lim, lab) in enumerate([("PM10_mean", 100, "PM$_{10}$"), ("PM25_mean", 60, "PM$_{2.5}$")]):
    ax = fig.add_axes([0.632 + j * 0.068, R3y + 0.062, 0.058, R3h - 0.110]); clean(ax)
    yy = np.arange(len(st))
    ax.hlines(yy, st[(var, "Sep")], st[(var, "Feb")], color="#c8c8c8", lw=2.2, zorder=1)
    ax.scatter(st[(var, "Feb")], yy, color=FEB, s=34, zorder=3)
    ax.scatter(st[(var, "Sep")], yy, color=SEP, s=34, zorder=3)
    ax.axvline(lim, color=RED, lw=1, ls="--", zorder=0)
    ax.text(lim + 3, len(st) - 0.45, f"NAAQS {lim}", color=RED, fontsize=6.6, ha="left", va="bottom")
    ax.set_yticks(yy); ax.set_yticklabels(st.index if j == 0 else [], fontsize=7.6)
    ax.set_ylim(-0.6, len(st) + 0.4)
    ax.set_xlim(0, 190 if j == 0 else 80)
    ax.set_xlabel(f"{lab} (µg m$^{{-3}}$)", fontsize=7.8); ax.tick_params(axis="x", labelsize=7)
    ax.xaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
    if j: ax.tick_params(axis="y", length=0)
fig.legend(handles=[Line2D([], [], marker="o", ls="", color=FEB, label="February (dry)"),
                    Line2D([], [], marker="o", ls="", color=SEP, label="September (monsoon)")],
           loc="lower left", bbox_to_anchor=(0.560, R3y + 0.008), ncol=2, frameon=False, fontsize=7.3,
           handletextpad=0.2, columnspacing=0.8)
fig.text(0.563, R3y + R3h - 0.040, "Monthly means vs 24-h NAAQS (indicative only).", fontsize=7.0, color=INK2, va="center")

# ---- 10. findings + caveats
card(0.776, R3y, 0.216, R3h, None)
fig.text(0.784, R3y + R3h - 0.0175, "Key findings", fontsize=11.5, weight="bold", color=NAVY, va="center")
no2 = ep.loc["NO2"]; so2 = ep.loc["SO2"]
F = [f"NO$_2$ is the variable most tied to urban form:\nLCZ explains {100*no2.eta2:.1f} % of pixel variance; built\n"
     f"LCZs average {no2.built_mean:.2f} vs {no2.natural_mean:.2f} µmol m$^{{-2}}$\n(+{no2.pct_built_vs_natural:.1f} %, d = +{no2.d_built_minus_natural:.2f}).",
     f"Highest NO$_2$: LCZ 5 ({w.loc[5,'NO2']:.2f}), 3 ({w.loc[3,'NO2']:.2f}), 8 ({w.loc[8,'NO2']:.2f});\n"
     f"lowest: E ({w.loc[15,'NO2']:.2f}) and C ({w.loc[13,'NO2']:.2f}).",
     f"SO$_2$ runs the other way: {so2.pct_built_vs_natural:.1f} % over built LCZs\n(d = {so2.d_built_minus_natural:.2f}) — needs a source-based explanation.",
     "PM$_{2.5}$, CO, AOD, O$_3$: built–natural gaps < 0.6 %;\nthese smooth fields show little LCZ structure.",
     "Ground PM$_{10}$ exceeded 100 µg m$^{-3}$ at 5 of 6\nstations in Feb; all fell below it in Sep."]
y = R3y + R3h - 0.040
for i, t in enumerate(F):
    fig.text(0.784, y, "●", color=CAT[i], fontsize=8, va="top")
    fig.text(0.794, y, t, fontsize=7.5, color=INK, va="top", linespacing=1.15)
    y -= 0.0125 * (t.count("\n") + 1) + 0.0055
fig.lines.append(Line2D([0.784, 0.986], [y + 0.002] * 2, transform=fig.transFigure, color="#cfd4da", lw=0.7))
fig.text(0.784, y - 0.006, "Caveats", fontsize=9.5, weight="bold", color=RED, va="top")
C = ["Satellite columns ≠ surface concentrations.",
     "S5P ≈ 1.1 km grid resampled to 100 m: no new detail.",
     "Associations, not causation; pixels are spatially\nautocorrelated, so no significance tests are claimed.",
     "Ground data: 6 stations, 2 months; not a validation."]
y -= 0.022
for t in C:
    fig.text(0.784, y, "–  " + t, fontsize=7.2, color=INK2, va="top", linespacing=1.12)
    y -= 0.0118 * (t.count("\n") + 1) + 0.002

# footer
fig.text(0.008, 0.008, "Sources: Demuzere et al. (2022) global LCZ map (doi:10.5281/zenodo.6364594); Copernicus Sentinel-5P TROPOMI L3; "
         "NASA MODIS MCD19A2 v061; WashU ACAG PM$_{2.5}$; MPPCB Bhopal station data.  Analysis: Google Earth Engine, QGIS, Python.",
         fontsize=7.2, color=INK2, va="bottom")

fig.savefig(OUT, dpi=300, facecolor="white")
print("saved", OUT)
