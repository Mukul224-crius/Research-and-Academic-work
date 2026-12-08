"""
Bhopal WSF paper (v2 layout) - all data figures except the QGIS study-area map (Fig. 1).

GIS-style maps: values drawn on a 100 m raster clipped to the BMC boundary (the boundary
mask is the set of 41,142 100 m cell centres exported by GEE Script 1), boundary outline,
WGS 84 graticule, north arrow and segmented scale bar. Colours: YlOrRd for built-up
intensity, red/blue for gain/loss, RdYlBu_r for susceptibility, red footprints for
the locality panels. Every value comes from data/ and outputs/; nothing is typed in.

Figures (paper numbering):
  Fig2_workflow.png
  Fig3_builtup_density_and_change.png   (WSF 2015, WSF 2019, GHSL 2020 | new, loss, GHSL gain)
  Fig4_kde_and_density_classes.png
  Fig5_locality_building_fabric.png
  Fig6_ml_performance_and_shap.png
  Fig7_growth_susceptibility.png

Usage (from WSF_GeoAI_Bhopal/):  python python/make_figures_v2.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from matplotlib.collections import PolyCollection
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle
from pyproj import Transformer
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
D, O = ROOT / "data", ROOT / "outputs"
F = O / "figures_v2"
F.mkdir(parents=True, exist_ok=True)
TO_LL = Transformer.from_crs(32643, 4326, always_xy=True)
TO_UTM = Transformer.from_crs(4326, 32643, always_xy=True)
TXT, TXT2, GRID = "#1a1a1a", "#555555", "#d0d0d0"
BLUE, ORANGE = "#2c7bb6", "#e66101"
FOOT = "#d7191c"
CLASS_COLS = ["#ffffb2", "#fecc5c", "#fd8d3c", "#e31a1c"]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 8.5,
    "axes.labelsize": 8, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
    "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
    "ytick.color": TXT2, "text.color": TXT, "legend.frameon": False,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.04,
})

# ------------------------------------------------------------------ raster frame
K = pd.read_csv(O / "stats" / "kde_100m.csv")
X0, Y0 = K.x.min() - 50, K.y.min() - 50
NX = int(round((K.x.max() + 50 - X0) / 100)); NY = int(round((K.y.max() + 50 - Y0) / 100))
EXT = [X0, X0 + NX * 100, Y0, Y0 + NY * 100]
IX = ((K.x - X0) // 100).astype(int).to_numpy(); IY = ((K.y - Y0) // 100).astype(int).to_numpy()
MASK = np.zeros((NY, NX), bool); MASK[IY, IX] = True
PAD = 900


def to_raster(x, y, v):
    a = np.full((NY, NX), np.nan)
    ix = ((np.asarray(x) - X0) // 100).astype(int); iy = ((np.asarray(y) - Y0) // 100).astype(int)
    ok = (ix >= 0) & (ix < NX) & (iy >= 0) & (iy < NY)
    a[iy[ok], ix[ok]] = np.asarray(v)[ok]
    return np.ma.masked_invalid(a)


def grid_raster(g, col):
    """1 km cell values painted onto the 100 m boundary mask."""
    key = dict(zip(zip(g.cell_x0.astype(int), g.cell_y0.astype(int)), g[col]))
    cx = (np.floor(K.x / 1000) * 1000).astype(int); cy = (np.floor(K.y / 1000) * 1000).astype(int)
    v = np.array([key.get(k, np.nan) for k in zip(cx, cy)])
    return to_raster(K.x, K.y, v)


def outline(ax, lw=0.7):
    xs = np.linspace(EXT[0] + 50, EXT[1] - 50, NX); ys = np.linspace(EXT[2] + 50, EXT[3] - 50, NY)
    ax.contour(xs, ys, MASK.astype(float), levels=[0.5], colors=TXT, linewidths=lw)


def graticule(ax, left=True, bottom=True, step=0.05):
    ax.set_xlim(EXT[0] - PAD, EXT[1] + PAD); ax.set_ylim(EXT[2] - PAD, EXT[3] + PAD)
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    lo0, la0 = TO_LL.transform(x0, y0); lo1, la1 = TO_LL.transform(x1, y1)
    lons = np.arange(np.ceil(lo0 / step) * step, lo1, step)
    lats = np.arange(np.ceil(la0 / step) * step, la1, step)
    for lo in lons:
        la = np.linspace(la0 - 0.05, la1 + 0.05, 40); x, y = TO_UTM.transform(np.full(40, lo), la)
        ax.plot(x, y, color=GRID, lw=0.35, zorder=0)
    for la in lats:
        lo = np.linspace(lo0 - 0.05, lo1 + 0.05, 40); x, y = TO_UTM.transform(lo, np.full(40, la))
        ax.plot(x, y, color=GRID, lw=0.35, zorder=0)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
    xt = [TO_UTM.transform(lo, (la0 + la1) / 2)[0] for lo in lons]
    yt = [TO_UTM.transform((lo0 + lo1) / 2, la)[1] for la in lats]
    ax.set_xticks(xt, [f"{lo:.2f}°E" for lo in lons] if bottom else [])
    ax.set_yticks(yt, [f"{la:.2f}°N" for la in lats] if left else [], rotation=90, va="center")
    ax.tick_params(length=2, pad=1.5)
    ax.set_aspect("equal")
    for s in ax.spines.values():
        s.set_color(TXT2); s.set_linewidth(0.6)


def north(ax, size=1.0):
    ax.annotate("", xy=(0.93, 0.97), xytext=(0.93, 0.85), xycoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.5", color=TXT, lw=1.1 * size))
    ax.text(0.93, 0.80, "N", transform=ax.transAxes, ha="center", va="top", fontsize=7 * size,
            fontweight="bold")


def scalebar(ax, km=5, fs=6):
    x0 = EXT[0] - PAD + 700; y0 = EXT[2] - PAD + 700
    seg = km * 1000 / 2
    for i in range(2):
        ax.add_patch(Rectangle((x0 + i * seg, y0), seg, 260, facecolor=TXT if i == 0 else "white",
                               edgecolor=TXT, lw=0.5, zorder=5))
    ax.text(x0, y0 + 420, "0", ha="center", va="bottom", fontsize=fs, zorder=5)
    ax.text(x0 + km * 1000, y0 + 420, f"{km:g} km", ha="center", va="bottom", fontsize=fs, zorder=5)


def load():
    led = json.loads((O / "stats" / "numbers_ledger.json").read_text())
    wsf = pd.read_csv(D / "bhopal_grid_1km_stats.csv")
    gh = pd.read_csv(D / "bhopal_ghsl_grid_1km.csv")
    g = wsf.merge(gh, on=["cell_x0", "cell_y0"], how="left")
    g = g[g["cell_km2"] > 0].copy()
    for a, b in [("wsf15_pct", "built15_km2"), ("wsf19_pct", "built19_km2"), ("ghsl20_pct", "ghsl20_km2")]:
        g[a] = 100 * g[b] / g["cell_km2"]
    g["ghsl_chg_ha"] = 100 * (g["ghsl20_km2"] - g["ghsl15_km2"])
    g["new_ha"] = 100 * g["new_km2"]; g["loss_ha"] = 100 * g["loss_km2"]
    return led, g


# ------------------------------------------------------------------ Fig 2 workflow
def fig_workflow():
    fig, ax = plt.subplots(figsize=(7.2, 4.3)); ax.set_xlim(0, 100); ax.set_ylim(0, 62); ax.axis("off")

    def box(x, y, w, h, txt, fc, bold=False, fs=7):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                    fc=fc, ec="#4d4d4d", lw=0.8))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", linespacing=1.3)

    def arr(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color="#4d4d4d", lw=0.9, shrinkA=0, shrinkB=0))

    for x, t in [(1, "1. Input data"), (27, "2. Pre-processing"), (50.5, "3. Analysis modules"), (79, "4. Outputs")]:
        ax.text(x, 60, t, fontsize=8, fontweight="bold", va="top")
    box(1, 12, 22, 37, "WSF 2015 & WSF 2019\n(10 m settlement masks)\n\nGHS-BUILT-S R2023A\n2015, 2020 (100 m)\n\n"
        "Google Open Buildings v3\n(confidence ≥ 0.65)\n\nLandsat-8, VIIRS,\nWorldPop, SRTM,\nJRC water, OSM roads\n\n"
        "BMC boundary\n(411 km²)", "#deebf7", fs=6.2)
    box(27.5, 19, 18, 23, "Google Earth Engine\n\nClip to BMC\nboundary\nUTM 43N\n(EPSG:32643)\n1 km grid (492 cells)\n"
        "100 m grid", "#f0f0f0", fs=6.2)
    arr(23.6, 30.5, 27.0, 30.5)
    mods = [("A. Built-up change & density\n(Eqs. 1-2)", 47), ("B. Cross-product consistency\n(WSF vs GHSL vs OBF; Eq. 3)", 35),
            ("C. Quartic KDE of building\ncentroids (Eq. 4)", 23), ("D. Machine learning: LR, RF,\nXGBoost + SHAP (Eq. 5)", 11)]
    outs = ["Built-up extent, change\nand density classes", "Consistency of WSF\nchange classes",
            "Building-density surface\nand locality fabric", "Growth drivers and\nsusceptibility map"]
    for (t, y), o in zip(mods, outs):
        box(50.5, y - 4.5, 24.5, 9, t, "white", fs=6.2)
        box(79.5, y - 4.5, 20, 9, o, "#fee8c8", fs=6.2)
        ax.plot([46.2, 48.0, 48.0], [30.5, 30.5, y], color="#4d4d4d", lw=0.8)
        arr(48.0, y, 49.9, y)
        arr(75.6, y, 78.9, y)
    fig.savefig(F / "Fig2_workflow.png"); plt.close(fig)


# ------------------------------------------------------------------ Fig 3 density & change
def fig_density_change(g):
    fig = plt.figure(figsize=(7.2, 5.9))
    gs = GridSpec(2, 3, figure=fig, hspace=0.32, wspace=0.06)
    top = [("wsf15_pct", "(a) WSF 2015 settlement extent"), ("wsf19_pct", "(b) WSF 2019 settlement extent"),
           ("ghsl20_pct", "(c) GHSL 2020 built-up surface")]
    gmax = float(np.ceil(max(g.new_ha.max(), g.ghsl_chg_ha.max())))
    bot = [("new_ha", "(d) WSF new built-up, 2015-2019", "Reds", gmax),
           ("loss_ha", "(e) WSF 'loss', 2015-2019", "Blues", float(np.ceil(g.loss_ha.max()))),
           ("ghsl_chg_ha", "(f) GHSL built-up gain, 2015-2020", "Reds", gmax)]
    axs = []
    for i, (c, t) in enumerate(top):
        ax = fig.add_subplot(gs[0, i]); axs.append(ax)
        im = ax.imshow(grid_raster(g, c), extent=EXT, origin="lower", cmap="YlOrRd", vmin=0, vmax=100,
                       interpolation="nearest")
        outline(ax); graticule(ax, left=i == 0, bottom=False, step=0.1); ax.set_title(t, loc="left", fontsize=7.5)
    cb = fig.colorbar(im, ax=axs, orientation="horizontal", fraction=0.045, pad=0.03, aspect=50)
    cb.set_label("Built-up share of 1 km cell (%)", fontsize=7); cb.ax.tick_params(labelsize=6.5)
    north(axs[2]); scalebar(axs[0])
    for i, (c, t, cm, vmax) in enumerate(bot):
        ax = fig.add_subplot(gs[1, i])
        im = ax.imshow(grid_raster(g, c), extent=EXT, origin="lower", cmap=cm, vmin=0, vmax=vmax,
                       interpolation="nearest")
        outline(ax); graticule(ax, left=i == 0, bottom=True, step=0.1); ax.set_title(t, loc="left", fontsize=7.5)
        ax.tick_params(axis="x", labelrotation=0)
        cb = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.05, pad=0.13, aspect=20, shrink=0.85)
        cb.set_label("Area per 1 km cell (ha)", fontsize=6.5); cb.ax.tick_params(labelsize=6)
    fig.savefig(F / "Fig3_builtup_density_and_change.png"); plt.close(fig)


# ------------------------------------------------------------------ Fig 4 KDE & classes
def fig_kde_classes(g, led):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.9), gridspec_kw={"wspace": 0.08})
    im = axes[0].imshow(to_raster(K.x, K.y, K.kde), extent=EXT, origin="lower", cmap="YlOrRd",
                        vmin=0, vmax=float(np.ceil(K.kde.max() / 1000) * 1000), interpolation="nearest")
    outline(axes[0]); graticule(axes[0]); north(axes[0]); scalebar(axes[0])
    axes[0].set_title("(a) Building density, quartic KDE (h = 1000 m)", loc="left", fontsize=7.5)
    cb = fig.colorbar(im, ax=axes[0], orientation="horizontal", fraction=0.05, pad=0.09, aspect=30)
    cb.set_label("Buildings per km²", fontsize=7); cb.ax.tick_params(labelsize=6.5)
    code = g["wsf19_pct"].apply(lambda v: 0 if v < 10 else 1 if v < 25 else 2 if v < 50 else 3)
    g = g.assign(code=code)
    axes[1].imshow(grid_raster(g, "code"), extent=EXT, origin="lower", cmap=ListedColormap(CLASS_COLS),
                   norm=BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5], 4), interpolation="nearest")
    outline(axes[1]); graticule(axes[1], left=True); north(axes[1])
    axes[1].set_title("(b) Built-up density class (WSF 2019, Eq. 2)", loc="left", fontsize=7.5)
    iv = led["grid"]["class_intervals_pct"]; n = g.code.value_counts()
    sm = plt.cm.ScalarMappable(cmap=ListedColormap(CLASS_COLS), norm=BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5], 4))
    cb = fig.colorbar(sm, ax=axes[1], orientation="horizontal", fraction=0.05, pad=0.09, aspect=30,
                      ticks=[0, 1, 2, 3])
    cb.ax.set_xticklabels([f"{k}\n{iv[k].replace('-<', '-<').replace('>=', '≥')} %\n({n.get(i, 0)} cells)"
                           for i, k in enumerate(["Very low", "Low", "Medium", "High"])], fontsize=6)
    cb.ax.tick_params(length=0)
    scalebar(axes[1])
    fig.savefig(F / "Fig4_kde_and_density_classes.png"); plt.close(fig)


# ------------------------------------------------------------------ Fig 5 localities
LOCALITIES = [  # approximate centres (WGS 84); window = 800 m x 800 m
    ("New Market", 77.4010, 23.2335),
    ("MACT Square", 77.4060, 23.2170),
    ("Arera Colony", 77.4300, 23.2150),
    ("Saket Nagar", 77.4530, 23.2120),
    ("BHEL", 77.4650, 23.2420),
]
WIN = 800


def fig_localities():
    c = pd.read_csv(D / "bhopal_obf_centroids.csv").dropna(subset=["x", "y"])
    fig = plt.figure(figsize=(7.2, 5.6))
    gs = GridSpec(3, 4, figure=fig, hspace=0.28, wspace=0.12, width_ratios=[1, 1, 0.78, 0.78])
    ax = fig.add_subplot(gs[:, :2])
    ax.imshow(np.ma.masked_where(~MASK, MASK.astype(float)), extent=EXT, origin="lower",
              cmap=ListedColormap(["#ececec"]), interpolation="nearest")
    ax.scatter(c.x, c.y, s=0.02, color=FOOT, linewidths=0, rasterized=True)
    outline(ax, 0.8); graticule(ax); north(ax); scalebar(ax)
    ax.set_title(f"(a) Open Buildings footprints (n = {len(c):,})", loc="left", fontsize=7.5)
    slots = [gs[0, 2], gs[0, 3], gs[1, 2], gs[1, 3], gs[2, 2]]
    rows = []
    for i, ((name, lo, la), sl) in enumerate(zip(LOCALITIES, slots)):
        x, y = TO_UTM.transform(lo, la); h = WIN / 2
        ax.add_patch(Rectangle((x - h, y - h), WIN, WIN, fill=False, ec=TXT, lw=0.9, zorder=6))
        ax.text(x + h + 150, y + h, str(i + 1), fontsize=7, fontweight="bold", zorder=6,
                bbox=dict(fc="white", ec="none", pad=0.6))
        s = c[(abs(c.x - x) < h) & (abs(c.y - y) < h)]
        a = fig.add_subplot(sl)
        a.add_patch(Rectangle((x - h, y - h), WIN, WIN, fc="#f4f4f4", ec="none"))
        sd = np.sqrt(s.area_m2.to_numpy()) / 2
        polys = [[(px - d, py - d), (px + d, py - d), (px + d, py + d), (px - d, py + d)]
                 for px, py, d in zip(s.x, s.y, sd)]
        a.add_collection(PolyCollection(polys, facecolors=FOOT, edgecolors="none"))
        a.set_xlim(x - h, x + h); a.set_ylim(y - h, y + h); a.set_aspect("equal")
        a.set_xticks([]); a.set_yticks([])
        for sp in a.spines.values():
            sp.set_color(TXT); sp.set_linewidth(0.8)
        a.set_title(f"({chr(98 + i)}) {i + 1}. {name}", loc="left", fontsize=7, pad=2)
        a.text(0.02, 0.02, f"{len(s):,} buildings\nmedian {s.area_m2.median():.0f} m²", transform=a.transAxes,
               fontsize=5.6, va="bottom", bbox=dict(fc="white", ec="none", alpha=0.85, pad=1))
        rows.append({"locality": name, "lon": lo, "lat": la, "window_m": WIN, "buildings": len(s),
                     "median_area_m2": round(s.area_m2.median(), 1), "mean_area_m2": round(s.area_m2.mean(), 1),
                     "density_per_km2": round(len(s) / (WIN / 1000) ** 2, 0),
                     "footprint_cover_pct": round(100 * s.area_m2.sum() / WIN ** 2, 1)})
    leg = fig.add_subplot(gs[2, 3]); leg.axis("off")
    leg.legend(handles=[Patch(fc=FOOT, label="Building footprint (square of\nequal area at centroid)"),
                        Patch(fc="#ececec", label="BMC area"),
                        Patch(fill=False, ec=TXT, label="Study area boundary /\n800 m locality window")],
               loc="center left", fontsize=6.2, handlelength=1.4)
    pd.DataFrame(rows).to_csv(O / "stats" / "locality_metrics.csv", index=False)
    fig.savefig(F / "Fig5_locality_building_fabric.png"); plt.close(fig)
    return rows


# ------------------------------------------------------------------ Fig 6 ML
FEATURES = {
    "bu15_500m": "Built-up fraction 2015 (500 m)", "bu15_1km": "Built-up fraction 2015 (1 km)",
    "dist_built15_m": "Distance to 2015 built-up (m)", "dist_road_m": "Distance to major road (m)",
    "dist_cbd_m": "Distance to city centre (m)", "dist_water_m": "Distance to water body (m)",
    "elev_m": "Elevation (m)", "slope_deg": "Slope (°)", "ndvi15": "NDVI 2015", "ndbi15": "NDBI 2015",
    "ntl15": "Night-time lights 2015", "pop15": "Population 2015 (per 100 m cell)",
}


def fig_ml():
    m = pd.read_csv(O / "ml_with_roads" / "model_comparison.csv")
    imp = pd.read_csv(O / "ml_with_roads" / "shap_importance.csv")
    fig = plt.figure(figsize=(7.2, 6.4))
    gt = GridSpec(1, 2, figure=fig, top=0.97, bottom=0.62, left=0.08, right=0.97, wspace=0.85)
    gs = GridSpec(2, 4, figure=fig, top=0.50, bottom=0.07, left=0.08, right=0.98, wspace=0.42,
                  height_ratios=[0.001, 1])
    a0 = fig.add_subplot(gt[0, 0]); a1 = fig.add_subplot(gt[0, 1])
    models = ["Logistic regression", "Random Forest", "XGBoost"]; x = np.arange(3); w = 0.36
    for off, sch, col in [(-w / 2 - 0.01, "Spatial block CV", BLUE), (w / 2 + 0.01, "Random CV", ORANGE)]:
        sub = m[m["CV scheme"] == sch].set_index("model").loc[models]
        bars = a0.bar(x + off, sub["AUC mean"], width=w, yerr=sub["AUC std"], color=col, label=sch,
                      capsize=2, edgecolor="white", error_kw=dict(lw=0.7, ecolor=TXT2))
        for b, v, sd in zip(bars, sub["AUC mean"], sub["AUC std"]):
            a0.text(b.get_x() + b.get_width() / 2, v + sd + 0.007, f"{v:.3f}", ha="center", fontsize=5.8)
    a0.set_xticks(x, ["Logistic\nregression", "Random\nForest", "XGBoost"])
    a0.set_ylim(0.5, 1.0); a0.set_ylabel("AUC (mean ± SD, 5 folds)")
    a0.set_title("(a) Model comparison", loc="left"); a0.legend(fontsize=6.5, loc="upper left")
    a0.yaxis.grid(True, color=GRID, lw=0.5); a0.set_axisbelow(True)
    imp = imp.iloc[::-1]
    a1.barh(imp["feature"].str.replace("deg", "°"), imp["mean_abs_shap"], color=BLUE, height=0.65)
    for i, v in enumerate(imp["mean_abs_shap"]):
        a1.text(v + 0.01, i, f"{v:.2f}", va="center", fontsize=5.8)
    a1.set_xlabel("Mean |SHAP value| (log-odds)"); a1.set_title("(b) Predictor importance (XGBoost)", loc="left")
    a1.tick_params(axis="y", labelsize=6); a1.set_xlim(0, 0.92)
    df = pd.read_csv(D / "bhopal_ml_sample_with_roads.csv").dropna(subset=list(FEATURES) + ["label"])
    X, y = df[list(FEATURES)], df["label"].astype(int)
    mdl = XGBClassifier(n_estimators=400, max_depth=5, learning_rate=0.05, subsample=0.8,
                        colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=-1).fit(X, y)
    idx = np.random.default_rng(42).choice(len(X), size=min(3000, len(X)), replace=False)
    sv = shap.TreeExplainer(mdl).shap_values(X.iloc[idx])
    top = np.argsort(-np.abs(sv).mean(axis=0))[:4]
    for k, (j, lab) in enumerate(zip(top, "cdef")):
        a = fig.add_subplot(gs[1, k]); xv = X.iloc[idx, j]; name = FEATURES[list(FEATURES)[j]]
        a.scatter(xv, sv[:, j], s=2, alpha=0.35, color=BLUE, linewidths=0, rasterized=True)
        a.axhline(0, color=TXT2, lw=0.6)
        if "Distance" in name:
            a.set_xlim(0, np.quantile(xv, 0.99))
        a.set_xlabel(name, fontsize=6.5); a.tick_params(labelsize=6)
        if k == 0:
            a.set_ylabel("SHAP value (log-odds)")
        a.set_title(f"({lab})", loc="left")
    for a in fig.axes:
        for s in ["top", "right"]:
            a.spines[s].set_visible(False)
    fig.savefig(F / "Fig6_ml_performance_and_shap.png"); plt.close(fig)


# ------------------------------------------------------------------ Fig 7 susceptibility
def fig_susceptibility():
    s = pd.read_csv(O / "ml_with_roads" / "susceptibility_100m.csv")
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.imshow(np.ma.masked_where(~MASK, MASK.astype(float)), extent=EXT, origin="lower",
              cmap=ListedColormap(["#d9d9d9"]), interpolation="nearest")
    im = ax.imshow(to_raster(s.x, s.y, s.susceptibility), extent=EXT, origin="lower", cmap="RdYlBu_r",
                   vmin=0, vmax=1, interpolation="nearest")
    outline(ax, 0.8); graticule(ax); north(ax); scalebar(ax)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("Relative growth susceptibility (XGBoost)", fontsize=7); cb.ax.tick_params(labelsize=6.5)
    ax.legend(handles=[Patch(fc="#d9d9d9", label="Not predicted (built-up in WSF 2015,\nor predictor data missing, e.g. lake)")],
              loc="upper left", bbox_to_anchor=(0.0, -0.08), fontsize=6.3)
    fig.savefig(F / "Fig7_growth_susceptibility.png"); plt.close(fig)


if __name__ == "__main__":
    led, g = load()
    fig_workflow()
    fig_density_change(g)
    fig_kde_classes(g, led)
    rows = fig_localities()
    fig_ml()
    fig_susceptibility()
    print(pd.DataFrame(rows).to_string())
    print("figures:", sorted(p.name for p in F.glob("*.png")))
