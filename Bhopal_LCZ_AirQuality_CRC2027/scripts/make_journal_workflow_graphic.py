"""Poster-style graphical workflow for the Discover Geoscience manuscript.
All thumbnails are the authors' own QGIS map panels (figures/map_panels) and all mini charts are drawn from
the project's data tables. Output: figures/journal/Fig_workflow_graphic.png (600 dpi).
Layout (snake): A Data -> B Harmonise (GEE)  /  C Overlay (QGIS) <- ... -> D Analyse (Python) -> E Outputs / SDG 11
"""
import pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Polygon, Circle
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
MP = ROOT / "figures/map_panels"; OUT = ROOT / "figures/journal"; OUT.mkdir(parents=True, exist_ok=True)
INK, INK2, GRID = "#191919", "#5a5a5a", "#e3e3e3"
C = {"A": "#1757ac", "B": "#b35f00", "C": "#1e7d45", "D": "#6a3fb0", "E": "#c42b2c"}
BG = {"A": "#eef3fb", "B": "#fdf3e6", "C": "#ebf6ef", "D": "#f3eefa", "E": "#fbeeee"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 6.8})
LCZ_COL = {2: "#d10000", 3: "#ff0000", 5: "#ff6600", 6: "#ff9955", 8: "#bcbcbc", 9: "#ffccaa", 11: "#006a00",
           12: "#00aa00", 13: "#648525", 14: "#b9db79", 15: "#000000", 16: "#fbf7ae", 17: "#6a6aff"}
LCZ_SHARE = {2: 0.06, 3: 9.06, 5: 0.10, 6: 32.44, 8: 4.65, 9: 7.94, 11: 0.91, 12: 0.40, 13: 0.37, 14: 35.61,
             15: 0.74, 16: 2.04, 17: 5.69}                                     # LCZ paper Table 1

W, H = 7.2, 6.4
fig = plt.figure(figsize=(W, H))
bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(0, H); bg.axis("off")

def panel(x, y, w, h, k, num, title):
    bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08", fc=BG[k], ec=C[k], lw=1.0))
    bg.add_patch(Circle((x + 0.17, y + h - 0.17), 0.12, fc=C[k], ec="none"))
    bg.text(x + 0.17, y + h - 0.17, num, color="white", fontsize=7.5, fontweight="bold", ha="center", va="center")
    bg.text(x + 0.35, y + h - 0.17, title, color=C[k], fontsize=8.2, fontweight="bold", va="center")

def img(path, x, y, w, h):
    ax = fig.add_axes([x / W, y / H, w / W, h / H]); ax.imshow(Image.open(path)); ax.axis("off"); return ax

def lbl(x, y, s, **k):
    k.setdefault("fontsize", 6.6); k.setdefault("ha", "center"); k.setdefault("va", "top"); k.setdefault("color", INK)
    bg.text(x, y, s, **k)

def arrow(p0, p1, col=INK2, rad=0.0, lw=1.6, ms=12):
    bg.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=ms, color=col, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))

def satellite(cx, cy, s=0.16, col="#1757ac"):
    bg.add_patch(Rectangle((cx - s * 0.45, cy - s * 0.35), s * 0.9, s * 0.7, fc=col, ec="none"))
    for sgn in (-1, 1):
        x0 = cx + sgn * s * 0.5 + (0 if sgn > 0 else -s * 1.1)
        bg.add_patch(Rectangle((x0, cy - s * 0.22), s * 1.1, s * 0.44, fc="#7fb0ea", ec=col, lw=0.6))
        bg.plot([x0 + s * 0.37, x0 + s * 0.37], [cy - s * 0.22, cy + s * 0.22], color=col, lw=0.4)
        bg.plot([x0 + s * 0.74, x0 + s * 0.74], [cy - s * 0.22, cy + s * 0.22], color=col, lw=0.4)
    for dx in (-0.06, 0, 0.06):                                               # viewing beam
        bg.plot([cx, cx + dx * 2.2], [cy - s * 0.35, cy - s * 1.6], color=col, lw=0.5, alpha=0.5, ls=(0, (2, 1.5)))

def station(cx, cy, s=0.18, col="#1757ac"):
    bg.add_patch(Polygon([[cx - s * 0.35, cy - s], [cx + s * 0.35, cy - s], [cx, cy + s * 0.3]], fc="none", ec=col, lw=0.9))
    bg.plot([cx - s * 0.22, cx + s * 0.22], [cy - s * 0.55, cy - s * 0.55], color=col, lw=0.7)
    bg.add_patch(Circle((cx, cy + s * 0.42), s * 0.12, fc=col, ec="none"))
    for r in (0.3, 0.48):
        th = np.linspace(np.pi * 0.2, np.pi * 0.8, 20)
        bg.plot(cx + s * r * np.cos(th), cy + s * 0.42 + s * r * np.sin(th) - s * 0.05, color=col, lw=0.6)

# ================================================================= A  DATA (top, wide)
TOP = 4.16
ax_, ay, aw, ah = 0.06, TOP, 4.38, 2.18
panel(ax_, ay, aw, ah, "A", "1", "Open data (2018)")
img(MP / "LCZ.png", 0.12, 4.66, 1.0, 0.9);       lbl(0.62, 4.62, "Global LCZ map\nLCZ_Filter, ~100 m")
img(MP / "LULC2018.png", 1.13, 4.66, 1.0, 0.9);  lbl(1.63, 4.62, "Esri Sentinel-2\nLULC, 10 m")
satellite(2.4, 5.98, s=0.12)
bg.text(2.62, 5.98, "Sentinel-5P", fontsize=6.6, fontweight="bold", color=C["A"], va="center")
for i, (f, t) in enumerate([("px_NO2", "NO\u2082"), ("px_CO", "CO"), ("px_SO2", "SO\u2082"), ("px_O3", "O\u2083")]):
    x = 2.2 + (i % 2) * 0.55; y = 5.22 - (i // 2) * 0.56
    img(MP / f"{f}.png", x, y, 0.52, 0.47); fig.text((x + 0.01) / W, (y + 0.47) / H, t, fontsize=6.0, fontweight="bold", va="top")
lbl(2.73, 4.62, "TROPOMI L3 columns\nJul 2018\u2013Jun 2019", fontsize=6.0)
for (f, t, y) in [("px_PM25", "PM\u2082.\u2085 (ACAG)", 5.3), ("px_AOD", "AOD (MAIAC)", 4.74)]:
    img(MP / f"{f}.png", 3.36, y, 0.5, 0.45); lbl(3.61, y - 0.01, t, fontsize=5.9)
station(4.15, 5.45, s=0.2)
lbl(4.15, 5.12, "MPPCB\nground\nstations\nFeb, Sep", fontsize=5.9)
lbl(3.61, 4.4, "surface PM\u2082.\u2085, AOD 550 nm (2018)", fontsize=5.9, color=INK2)

# ================================================================= B  HARMONISE (top right)
bx, by, bw, bh = 4.56, TOP, 2.58, 2.18
panel(bx, by, bw, bh, "B", "2", "Harmonise (Earth Engine)")
months = ["J", "A", "S", "O", "N", "D", "J", "F", "M", "A", "M", "J"]
for r, (g, n_ok) in enumerate([("NO\u2082 CO O\u2083", 12), ("SO\u2082", 9)]):
    yy = 5.68 - r * 0.2
    bg.text(bx + 0.12, yy + 0.07, g, fontsize=5.9, va="center")
    for m in range(12):
        ok = m >= 12 - n_ok
        bg.add_patch(Rectangle((bx + 0.86 + m * 0.135, yy), 0.115, 0.14, fc=C["B"] if ok else "white",
                               ec=C["B"], lw=0.5, alpha=0.85 if ok else 1))
for m, t in enumerate(months):
    bg.text(bx + 0.917 + m * 0.135, 5.9, t, fontsize=5.0, ha="center", va="center", color=INK2)
lbl(bx + 1.3, 5.44, "monthly means \u2192 equal-weight annual mean", fontsize=6.0, color=INK2)
src = Image.open(MP / "px_NO2.png").convert("RGBA")
white = Image.new("RGBA", src.size, "white"); white.alpha_composite(src); rgb = white.convert("RGB")
alpha = np.asarray(src.split()[-1].resize((9, 8), Image.BOX)) / 255
coarse = np.asarray(rgb.resize((9, 8), Image.BOX)).astype(float) / 255
coarse[alpha < 0.45] = 1.0
fine = np.asarray(src.resize((45, 40), Image.BILINEAR))
a1 = fig.add_axes([(bx + 0.18) / W, 4.42 / H, 0.78 / W, 0.7 / H]); a1.imshow(coarse, interpolation="nearest")
a1.set_xticks(np.arange(-0.5, 9, 1)); a1.set_yticks(np.arange(-0.5, 8, 1)); a1.grid(color="white", lw=0.6)
a1.tick_params(length=0, labelbottom=False, labelleft=False)
for s_ in a1.spines.values(): s_.set_color(C["B"])
a2 = fig.add_axes([(bx + 1.6) / W, 4.42 / H, 0.78 / W, 0.7 / H]); a2.imshow(fine, interpolation="bilinear")
a2.set_xticks([]); a2.set_yticks([])
for s_ in a2.spines.values(): s_.set_color(C["B"])
arrow((bx + 1.02, 4.77), (bx + 1.54, 4.77), col=C["B"], lw=1.2, ms=9)
lbl(bx + 1.28, 5.03, "bilinear", fontsize=5.9, color=C["B"])
lbl(bx + 0.57, 4.39, "~1 km source", fontsize=5.9)
lbl(bx + 1.99, 4.39, "100 m grid, EPSG:32643", fontsize=5.9)

# ================================================================= C  OVERLAY (bottom left)
cx_, cy_, cw, ch = 0.06, 1.62, 2.2, 2.26
panel(cx_, cy_, cw, ch, "C", "3", "Overlay (QGIS)")
def layer(y0, col_img, label, alpha=1.0):
    pts = [[0.38, y0], [1.78, y0], [2.08, y0 + 0.34], [0.68, y0 + 0.34]]
    bg.add_patch(Polygon(pts, fc="white", ec=C["C"], lw=0.8, alpha=0.95))
    im = np.asarray(Image.open(col_img).convert("RGBA").resize((60, 18)))
    # paint the image into the parallelogram with a shear transform
    from matplotlib.transforms import Affine2D
    a = fig.add_axes([0, 0, 1, 1], zorder=2); a.set_xlim(0, W); a.set_ylim(0, H); a.axis("off")
    tr = Affine2D().scale(1.4 / 60, 0.34 / 18).skew_deg(np.degrees(np.arctan(0.3 / 0.34)), 0).translate(0.38, y0)
    a.imshow(im[::-1], origin="lower", transform=tr + a.transData, alpha=alpha, extent=(0, 60, 0, 18))
    bg.text(2.1, y0 + 0.17, label, fontsize=6.2, va="center", ha="left", color=INK, zorder=3)
layer(2.12, MP / "LCZ.png", "")
layer(2.62, MP / "px_NO2.png", "")
layer(3.12, MP / "px_PM25.png", "")
for y0, t in ((2.12, "LCZ"), (2.62, "NO\u2082"), (3.12, "PM\u2082.\u2085")):
    fig.text(0.1 / W, (y0 + 0.01) / H, t, fontsize=6.0, fontweight="bold", color=C["C"], va="bottom")
lbl(1.16, 3.62, "six pollutant layers over 13 LCZ classes", fontsize=6.0, color=INK2)
lbl(1.16, 2.02, "zonal mean, SD, count per LCZ\n41,982 cells ≈ 419.8 km²", fontsize=6.0, color=INK)

# ================================================================= D  ANALYSE (bottom middle)
dx, dy, dw, dh = 2.38, 1.62, 2.56, 2.26
panel(dx, dy, dw, dh, "D", "4", "Analyse (Python)")
# mini composition bar (real LCZ shares)
cb = fig.add_axes([(dx + 0.15) / W, 3.26 / H, 2.26 / W, 0.16 / H]); left = 0
for k in sorted(LCZ_SHARE, key=lambda z: -LCZ_SHARE[z]):
    cb.barh(0, LCZ_SHARE[k], left=left, color=LCZ_COL[k], edgecolor="white", lw=0.3); left += LCZ_SHARE[k]
cb.set_xlim(0, 100); cb.axis("off")
lbl(dx + 1.28, 3.24, "LCZ composition  ·  H = 1.67, J = 0.65, LULC overlap 84.7%", fontsize=5.8, color=INK2)
# mini eta^2 lollipop (real values)
ep = pd.read_csv(ROOT / "data/LCZ_explanatory_power_2018.csv").sort_values("eta2")
nm = {"NO2": "NO₂", "SO2": "SO₂", "PM25": "PM₂.₅", "CO": "CO", "AOD550": "AOD", "O3": "O₃"}
e2 = fig.add_axes([(dx + 0.48) / W, 1.83 / H, 0.85 / W, 1.08 / H])
yy = np.arange(len(ep))
e2.hlines(yy, 0, ep.eta2, color=INK2, lw=0.8); e2.scatter(ep.eta2, yy, s=10, color=C["D"], zorder=3)
e2.set_yticks(yy, [nm[p] for p in ep.pollutant], fontsize=5.6); e2.set_xlim(0, 0.45)
e2.set_xticks([0, 0.2, 0.4], ["0", ".2", ".4"], fontsize=5.4); e2.tick_params(length=1.5, pad=1)
for s_ in ("top", "right"): e2.spines[s_].set_visible(False)
e2.set_title("η² by LCZ", fontsize=6.2, pad=2, color=C["D"])
# mini built vs natural NO2
no2 = ep.set_index("pollutant").loc["NO2"]
b2 = fig.add_axes([(dx + 1.68) / W, 1.83 / H, 0.72 / W, 1.08 / H])
b2.bar([0, 1], [no2.built_mean, no2.natural_mean], color=["#d7191c", "#2b83ba"], width=0.62)
b2.set_ylim(28, 34.5); b2.set_xticks([0, 1], ["built", "natural"], fontsize=5.6)
b2.tick_params(axis="y", labelsize=5.4, length=1.5, pad=1)
b2.text(0.5, 34.0, f"+{no2.pct_built_vs_natural:.1f}%", ha="center", fontsize=6.2, fontweight="bold", color="#d7191c")
for s_ in ("top", "right"): b2.spines[s_].set_visible(False)
b2.set_title("NO₂ (µmol m⁻²)", fontsize=6.2, pad=2, color=C["D"])

# ================================================================= E  OUTPUTS / SDG 11 (bottom right)
ex, ey, ew, eh = 5.06, 1.62, 2.08, 2.26
panel(ex, ey, ew, eh, "E", "5", "Outputs \u2192 SDG 11")
img(MP / "avg_NO2.png", ex + 0.06, 2.6, 1.0, 0.9);  lbl(ex + 0.56, 2.58, "LCZ-mean NO\u2082", fontsize=6.0)
img(MP / "avg_PM25.png", ex + 1.06, 2.6, 1.0, 0.9); lbl(ex + 1.56, 2.58, "LCZ-mean PM\u2082.\u2085", fontsize=6.0)
st = pd.read_csv(ROOT / "data/MPPCB_station_month_means_2018.csv").pivot(index="station", columns="month", values="PM10_mean")
g = fig.add_axes([(ex + 0.3) / W, 1.8 / H, 1.66 / W, 0.42 / H])
yy = np.arange(len(st))
g.hlines(yy, st.Sep, st.Feb, color="#bbbbbb", lw=1.0)
g.scatter(st.Feb, yy, s=8, color="#c42b2c", zorder=3, label="Feb"); g.scatter(st.Sep, yy, s=8, color="#2b83ba", zorder=3, label="Sep")
g.axvline(100, color=INK2, lw=0.7, ls=(0, (2, 1.5)))
g.set_yticks([]); g.set_xlim(40, 180); g.set_xticks([50, 100, 150], ["50", "100", "150"], fontsize=5.4)
g.tick_params(length=1.5, pad=1)
for s_ in ("top", "right", "left"): g.spines[s_].set_visible(False)
g.set_title("ground PM\u2081\u2080 (\u00b5g m\u207b\u00b3), 24 h NAAQS 100", fontsize=5.7, pad=2)
bg.text(ex + 0.1, 2.1, "Feb", fontsize=5.8, ha="left", va="center", color="#c42b2c", fontweight="bold")
bg.text(ex + 0.1, 1.92, "Sep", fontsize=5.8, ha="left", va="center", color="#2b83ba", fontweight="bold")

# ================================================================= bottom band: SDG reading
bg.add_patch(FancyBboxPatch((0.06, 0.08), 7.08, 1.38, boxstyle="round,pad=0,rounding_size=0.08", fc="#f6f6f6", ec=INK2, lw=0.8))
bg.text(0.2, 1.3, "Planning reading for SDG 11", fontsize=8.0, fontweight="bold", va="top", color=INK)
cards = [("11.6", "Urban air quality", "PM₂.₅ ≈ 42.6 µg m⁻³ in every LCZ:\nairshed- and season-wide action", "#c42b2c"),
         ("11.3", "Urban form", "NO₂ peaks in LCZ 3, 5, 8:\nLCZ-targeted traffic measures", "#b35f00"),
         ("11.7", "Green & blue space", "lower NO₂, PM₂.₅ over water,\ntrees and scrub: protect them", "#1e7d45")]
for i, (code, t, d, col) in enumerate(cards):
    x = 0.2 + i * 2.32
    bg.add_patch(FancyBboxPatch((x, 0.2), 0.52, 0.85, boxstyle="round,pad=0,rounding_size=0.06", fc=col, ec="none"))
    bg.text(x + 0.26, 0.74, "SDG", color="white", fontsize=6.0, ha="center", va="center", fontweight="bold")
    bg.text(x + 0.26, 0.48, code, color="white", fontsize=9.0, ha="center", va="center", fontweight="bold")
    bg.text(x + 0.62, 0.98, t, fontsize=6.9, fontweight="bold", color=col, va="top")
    bg.text(x + 0.62, 0.74, d, fontsize=6.0, color=INK, va="top", linespacing=1.3)

# ================================================================= flow arrows (snake)
arrow((4.44, 5.25), (4.56, 5.25), col=INK2, lw=1.8, ms=11)
bg.plot([5.85, 5.85, 1.16], [TOP, 4.02, 4.02], color=INK2, lw=1.6, solid_capstyle="butt")
arrow((1.16, 4.02), (1.16, 3.88), col=INK2, lw=1.6, ms=10)
arrow((2.26, 2.75), (2.38, 2.75), col=INK2, lw=1.8, ms=11)
arrow((4.94, 2.75), (5.06, 2.75), col=INK2, lw=1.8, ms=11)
arrow((6.1, 1.62), (6.1, 1.46), col=INK2, lw=1.6, ms=10)

fig.savefig(OUT / "Fig_workflow_graphic.png", dpi=600, facecolor="white")
print("saved", OUT / "Fig_workflow_graphic.png")
