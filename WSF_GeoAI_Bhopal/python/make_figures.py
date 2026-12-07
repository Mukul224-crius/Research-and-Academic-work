"""
Bhopal WSF GeoAI paper - all data figures (except the QGIS study-area map).

Every figure is built from files in data/ and outputs/ produced by the other scripts;
no value is typed in by hand. Palette: dataviz-skill reference palette
(categorical blue/orange; sequential single-hue blue; ordinal blue 250->650),
validated with scripts/validate_palette.js (contrast WARN -> direct value labels).

Usage (from WSF_GeoAI_Bhopal/):  python python/make_figures.py
Output: outputs/figures/Fig*.png at 300 dpi
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap, ListedColormap
from matplotlib.patches import FancyBboxPatch, Patch
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
D, O = ROOT / "data", ROOT / "outputs"
F = O / "figures"
F.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TXT, TXT2, GRID = "#191919", "#666666", "#d9d9d9"
SEQ = ["#f4f8fd", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
SEQ_ORANGE = ["#fdf3ee", "#fbd3bf", "#f8ae89", "#f47230", "#c9551b", "#8f3a10"]
seq_blue = LinearSegmentedColormap.from_list("seq_blue", SEQ)
seq_orange = LinearSegmentedColormap.from_list("seq_orange", SEQ_ORANGE)
ORDINAL = ["#84b9f3", "#338ced", "#2370cd", "#0f4a96"]   # blue 250 / 400 / 500 / 650

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10,
    "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.edgecolor": TXT2, "axes.labelcolor": TXT, "xtick.color": TXT2,
    "ytick.color": TXT2, "text.color": TXT, "legend.frameon": False,
    "savefig.dpi": 300, "savefig.bbox": "tight",
})
SOURCE = "Source: authors' analysis (Google Earth Engine exports; see Data availability)."


def km_axes(ax):
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def scalebar(ax, x0, y0, length=5000):
    ax.plot([x0, x0 + length], [y0, y0], color=TXT, lw=2, solid_capstyle="butt")
    ax.text(x0 + length / 2, y0 - 900, f"{length // 1000} km", ha="center", va="top", fontsize=7)


def north(ax, x, y):
    ax.annotate("N", xy=(x, y), xytext=(x, y - 2500), ha="center", fontsize=8,
                arrowprops=dict(arrowstyle="-|>", color=TXT, lw=1))


def grid_map(ax, g, col, cmap, vmin, vmax, title):
    for _, r in g.iterrows():
        pass
    sc = ax.scatter(g["cell_x0"] + 500, g["cell_y0"] + 500, c=g[col], cmap=cmap,
                    vmin=vmin, vmax=vmax, marker="s", s=17, linewidths=0)
    ax.set_title(title, loc="left")
    km_axes(ax)
    return sc


def load():
    led = json.loads((O / "stats" / "numbers_ledger.json").read_text())
    wsf = pd.read_csv(D / "bhopal_grid_1km_stats.csv")
    gh = pd.read_csv(D / "bhopal_ghsl_grid_1km.csv")
    g = wsf.merge(gh, on=["cell_x0", "cell_y0"], how="left")
    g = g[g["cell_km2"] > 0].copy()
    g["wsf15_pct"] = 100 * g["built15_km2"] / g["cell_km2"]
    g["wsf19_pct"] = 100 * g["built19_km2"] / g["cell_km2"]
    g["ghsl20_pct"] = 100 * g["ghsl20_km2"] / g["cell_km2"]
    g["ghsl_chg_ha"] = 100 * (g["ghsl20_km2"] - g["ghsl15_km2"])
    g["new_ha"] = 100 * g["new_km2"]
    g["loss_ha"] = 100 * g["loss_km2"]
    return led, g


def fig_workflow():
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 64)
    cols = {"in": "#eef4fc", "proc": "#ffffff", "out": "#fdf1ea"}

    def box(x, y, w, h, text, kind):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    fc=cols[kind], ec=TXT2, lw=0.8))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=7.4, wrap=True)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color=TXT2, lw=0.8))

    ax.text(1, 62, "Inputs (open data)", fontsize=8, weight="bold")
    ax.text(36, 62, "Processing", fontsize=8, weight="bold")
    ax.text(72, 62, "Outputs", fontsize=8, weight="bold")
    ins = ["WSF 2015 / WSF 2019\n(10 m settlement masks)", "GHS-BUILT-S R2023A\n2015, 2020 (100 m)",
           "Google Open Buildings v3\n(conf. >= 0.65)", "Predictors (<= 2015):\nLandsat-8, VIIRS, WorldPop,\nSRTM, JRC water, OSM roads"]
    procs = ["Per-pixel change map\n(stable / new / loss)", "1 km grid statistics\n(built-up density, Eq. 2)",
             "Cross-product consistency\n(500 stratified points)", "Quartic KDE on building\ncentroids (h = 500-2000 m)",
             "Spatial-block CV: LR, RF,\nXGBoost; SHAP explanation"]
    outs = ["Built-up area & change\n(WSF vs GHSL)", "Consistency of WSF\nchange classes",
            "Building-density surface\n& density classes", "Growth drivers &\nsusceptibility map"]
    yi = [50, 37, 24, 9]
    yp = [53, 42, 31, 20, 8]
    yo = [50, 37, 24, 9]
    for t, y in zip(ins, yi):
        box(1, y, 28, 9, t, "in")
    for t, y in zip(procs, yp):
        box(36, y, 28, 8, t, "proc")
    for t, y in zip(outs, yo):
        box(71, y, 28, 9, t, "out")
    for a, b in [(0, 0), (0, 1), (1, 1), (0, 2), (1, 2), (2, 2), (2, 3), (3, 4), (0, 4)]:
        arrow(29.8, yi[a] + 4.5, 35.2, yp[b] + 4)
    for a, b in [(0, 0), (1, 0), (2, 1), (1, 2), (3, 2), (4, 3)]:
        arrow(64.8, yp[a] + 4, 70.2, yo[b] + 4.5)
    fig.savefig(F / "Fig2_workflow.png")
    plt.close(fig)


def fig_wsf_vs_ghsl(g, led):
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.6))
    t = [("wsf15_pct", "(a) WSF 2015\nsettlement extent"),
         ("wsf19_pct", "(b) WSF 2019\nsettlement extent"),
         ("ghsl20_pct", "(c) GHSL 2020\nbuilt-up surface")]
    for ax, (c, ti) in zip(axes, t):
        sc = grid_map(ax, g, c, seq_blue, 0, 100, ti)
        ax.title.set_fontsize(8)
    scalebar(axes[0], g.cell_x0.min() + 500, g.cell_y0.min() - 500)
    north(axes[2], g.cell_x0.max(), g.cell_y0.max() + 1000)
    cb = fig.colorbar(sc, ax=axes, orientation="horizontal", fraction=0.05, pad=0.04, aspect=45)
    cb.set_label("Share of 1 km grid cell (%)")
    w = led["wsf"]; gh = led["ghsl"]
    fig.savefig(F / "Fig3_wsf_vs_ghsl_density.png")
    plt.close(fig)


def fig_change(g):
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 3.8))
    gmax = float(np.ceil(max(g["new_ha"].max(), g["ghsl_chg_ha"].max())))
    lmax = float(np.ceil(g["loss_ha"].max()))
    panels = [("new_ha", seq_blue, gmax, "(a) WSF new built-up,\n2015-2019", "Gain per cell (ha)"),
              ("loss_ha", seq_orange, lmax, "(b) WSF 'loss',\n2015-2019", "'Loss' per cell (ha)"),
              ("ghsl_chg_ha", seq_blue, gmax, "(c) GHSL built-up gain,\n2015-2020", "Gain per cell (ha)")]
    for ax, (col, cm, vmax, ti, lab) in zip(axes, panels):
        sc = grid_map(ax, g, col, cm, 0, vmax, ti)
        ax.title.set_fontsize(8)
        cb = fig.colorbar(sc, ax=ax, orientation="horizontal", fraction=0.06, pad=0.02, aspect=18)
        cb.set_label(lab, fontsize=7.5)
    scalebar(axes[0], g.cell_x0.min() + 500, g.cell_y0.min() - 500)
    north(axes[2], g.cell_x0.max(), g.cell_y0.max() + 1000)
    fig.savefig(F / "Fig4_change_wsf_vs_ghsl.png")
    plt.close(fig)


def fig_consistency():
    t = pd.read_csv(O / "consistency" / "point_consistency_by_wsf_class.csv")
    labels = [f"{c}\n(n = {n})" for c, n in zip(t["WSF class"], t["n"])]
    s1 = t["OBF building within 10 m (%)"].to_numpy()
    s2 = t["GHSL 2020 built (>=10%) (%)"].to_numpy()
    x = np.arange(len(t)); w = 0.36
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    for off, vals, col, lab in [(-w / 2 - 0.01, s1, BLUE, "Google Open Buildings: building within 10 m"),
                                (w / 2 + 0.01, s2, ORANGE, "GHSL 2020: built-up surface >= 10 % of 100 m cell")]:
        bars = ax.bar(x + off, vals, width=w, color=col, label=lab, edgecolor="white", linewidth=1)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}", ha="center", va="bottom", fontsize=7.5)
    ax.set_xticks(x, labels)
    ax.set_ylabel("Points mapped as built-up by the\nindependent product (%)")
    ax.set_ylim(0, 110); ax.set_yticks(range(0, 101, 20))
    ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1, fontsize=7.5)
    ax.set_xlabel("WSF 2015-2019 change class at the sample point")
    fig.savefig(F / "Fig5_cross_product_consistency.png")
    plt.close(fig)


def fig_kde_classes(g, led):
    k = pd.read_csv(O / "stats" / "kde_100m.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 4.0))
    sc = axes[0].scatter(k["x"], k["y"], c=k["kde"], cmap=seq_blue, s=0.9, marker="s", linewidths=0,
                         vmin=0, vmax=float(np.ceil(k["kde"].max() / 1000) * 1000))
    km_axes(axes[0]); axes[0].set_title("(a) Building-location intensity\n(quartic KDE, h = 1000 m)", loc="left", fontsize=8)
    cb = fig.colorbar(sc, ax=axes[0], orientation="horizontal", fraction=0.05, pad=0.03, aspect=30)
    cb.set_label("Buildings per km²")
    cls = ["Very low", "Low", "Medium", "High"]
    code = g["wsf19_pct"].apply(lambda v: 0 if v < 10 else 1 if v < 25 else 2 if v < 50 else 3)
    cmap = ListedColormap(ORDINAL)
    axes[1].scatter(g["cell_x0"] + 500, g["cell_y0"] + 500, c=code, cmap=cmap,
                    norm=BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5], 4), marker="s", s=24, linewidths=0.3,
                    edgecolors="white")
    km_axes(axes[1]); axes[1].set_title("(b) Built-up density class, 1 km cells\n(WSF 2019, Eq. 2)", loc="left", fontsize=8)
    iv = led["grid"]["class_intervals_pct"]
    axes[1].legend(handles=[Patch(color=c, label=f"{n} ({iv[n]} %)") for c, n in zip(ORDINAL, cls)],
                   loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=7)
    scalebar(axes[1], g.cell_x0.min() + 500, g.cell_y0.min() - 500)
    north(axes[1], g.cell_x0.max(), g.cell_y0.max() + 1000)
    fig.savefig(F / "Fig6_kde_and_density_classes.png")
    plt.close(fig)


FEATURES = {
    "bu15_500m": "Built-up fraction 2015 (500 m)", "bu15_1km": "Built-up fraction 2015 (1 km)",
    "dist_built15_m": "Distance to 2015 built-up (m)", "dist_road_m": "Distance to major road (m)",
    "dist_cbd_m": "Distance to city centre (m)", "dist_water_m": "Distance to water body (m)",
    "elev_m": "Elevation (m)", "slope_deg": "Slope (deg)", "ndvi15": "NDVI 2015", "ndbi15": "NDBI 2015",
    "ntl15": "Night-time lights 2015", "pop15": "Population 2015 (per 100 m cell)",
}


def fig_ml():
    m = pd.read_csv(O / "ml_with_roads" / "model_comparison.csv")
    imp = pd.read_csv(O / "ml_with_roads" / "shap_importance.csv")
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.4), gridspec_kw={"width_ratios": [1, 1.25]})
    models = ["Logistic regression", "Random Forest", "XGBoost"]
    x = np.arange(3); w = 0.36
    for off, sch, col in [(-w / 2 - 0.01, "Spatial block CV", BLUE), (w / 2 + 0.01, "Random CV", ORANGE)]:
        sub = m[m["CV scheme"] == sch].set_index("model").loc[models]
        bars = axes[0].bar(x + off, sub["AUC mean"], width=w, yerr=sub["AUC std"], color=col,
                           label=sch, capsize=2, edgecolor="white", error_kw=dict(lw=0.7, ecolor=TXT2))
        for b, v, sd in zip(bars, sub["AUC mean"], sub["AUC std"]):
            axes[0].text(b.get_x() + b.get_width() / 2, v + sd + 0.008, f"{v:.3f}", ha="center", fontsize=6.3)
    axes[0].set_xticks(x, ["Logistic\nregression", "Random\nForest", "XGBoost"])
    axes[0].set_ylim(0.5, 1.0); axes[0].set_ylabel("AUC (mean ± SD, 5 folds)")
    axes[0].set_title("(a) Model comparison", loc="left", fontsize=8)
    axes[0].legend(fontsize=7, loc="upper left")
    axes[0].yaxis.grid(True, color=GRID, lw=0.6); axes[0].set_axisbelow(True)
    imp = imp.iloc[::-1]
    axes[1].barh(imp["feature"], imp["mean_abs_shap"], color=BLUE, height=0.65)
    for i, v in enumerate(imp["mean_abs_shap"]):
        axes[1].text(v + 0.01, i, f"{v:.2f}", va="center", fontsize=6.5)
    axes[1].set_xlabel("Mean |SHAP value| (log-odds)")
    axes[1].set_title("(b) Predictor importance, XGBoost", loc="left", fontsize=8)
    axes[1].tick_params(axis="y", labelsize=7)
    for ax in axes:
        for s in ["top", "right"]:
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(F / "Fig7_model_comparison_and_shap.png")
    plt.close(fig)


def fig_shap_dependence():
    df = pd.read_csv(D / "bhopal_ml_sample_with_roads.csv").dropna(subset=list(FEATURES) + ["label"])
    X, y = df[list(FEATURES)], df["label"].astype(int)
    mdl = XGBClassifier(n_estimators=400, max_depth=5, learning_rate=0.05, subsample=0.8,
                        colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=-1).fit(X, y)
    idx = np.random.default_rng(42).choice(len(X), size=min(3000, len(X)), replace=False)
    sv = shap.TreeExplainer(mdl).shap_values(X.iloc[idx])
    top = np.argsort(-np.abs(sv).mean(axis=0))[:4]
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.2))
    for ax, j, lab in zip(axes.ravel(), top, "abcd"):
        xv = X.iloc[idx, j]
        ax.scatter(xv, sv[:, j], s=3, alpha=0.35, color=BLUE, linewidths=0)
        ax.axhline(0, color=TXT2, lw=0.7)
        name = FEATURES[list(FEATURES)[j]]
        ax.set_xlabel(name); ax.set_ylabel("SHAP value (log-odds)")
        ax.set_title(f"({lab}) {name}", loc="left", fontsize=8)
        if "Distance" in name and xv.max() > 3000:
            ax.set_xlim(0, np.quantile(xv, 0.99))
        for s in ["top", "right"]:
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(F / "Fig8_shap_dependence.png")
    plt.close(fig)


def fig_susceptibility():
    s = pd.read_csv(O / "ml_with_roads" / "susceptibility_100m.csv")
    k = pd.read_csv(O / "stats" / "kde_100m.csv")
    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    ax.scatter(k["x"], k["y"], color="#e6e6e6", s=0.9, marker="s", linewidths=0)
    sc = ax.scatter(s["x"], s["y"], c=s["susceptibility"], cmap=seq_blue, vmin=0, vmax=1,
                    s=0.9, marker="s", linewidths=0)
    km_axes(ax)
    scalebar(ax, k.x.min(), k.y.min() - 600)
    north(ax, k.x.max(), k.y.max())
    cb = fig.colorbar(sc, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("Relative growth susceptibility (XGBoost)")
    ax.legend(handles=[Patch(color="#e6e6e6", label="Not predicted: built-up in WSF 2015,\nor predictor data missing (e.g. lake surface)")],
              loc="lower right", fontsize=7)
    fig.savefig(F / "Fig9_growth_susceptibility.png")
    plt.close(fig)


if __name__ == "__main__":
    led, g = load()
    fig_workflow()
    fig_wsf_vs_ghsl(g, led)
    fig_change(g)
    fig_consistency()
    fig_kde_classes(g, led)
    fig_ml()
    fig_shap_dependence()
    fig_susceptibility()
    print("figures:", sorted(p.name for p in F.glob("*.png")))
