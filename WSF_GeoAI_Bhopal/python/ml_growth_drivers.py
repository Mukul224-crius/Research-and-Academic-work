"""
Bhopal WSF GeoAI paper - explainable ML of built-up growth drivers (2015 -> 2019).

Input : bhopal_ml_sample.csv          (from gee/2_wsf_change_ml_sample.js)
        bhopal_predict_grid_100m.csv  (optional, same script; for the probability map)
Output: outputs/ml/  - metrics tables, SHAP figures, probability map, model comparison

Design choices to state in the paper:
  * Target  : label = 1 if a pixel non-built in WSF 2015 is built in WSF 2019, else 0.
  * Sample  : class-balanced (equal points per class), so predicted values are
              RELATIVE growth susceptibility, not calibrated probabilities.
  * Validation: spatial block cross-validation (5 folds over 2 km x 2 km blocks),
              compared with ordinary random CV to show how optimistic random CV is.
  * Models  : logistic regression (baseline), Random Forest, XGBoost.
  * Explanation: SHAP (TreeExplainer) on the XGBoost model.
  * Leakage : Google Open Buildings (c. 2023) is NOT a predictor.

Usage:
  python ml_growth_drivers.py --sample ../data/bhopal_ml_sample.csv \
      --grid ../data/bhopal_predict_grid_100m.csv --out ../outputs/ml
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, cohen_kappa_score, f1_score,
                             roc_auc_score)
from sklearn.model_selection import GroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

FEATURES = {
    "bu15_500m": "Built-up fraction 2015 (500 m)",
    "bu15_1km": "Built-up fraction 2015 (1 km)",
    "dist_built15_m": "Distance to 2015 built-up (m)",
    "dist_road_m": "Distance to major road (m)",
    "dist_cbd_m": "Distance to city centre (m)",
    "dist_water_m": "Distance to water body (m)",
    "elev_m": "Elevation (m)",
    "slope_deg": "Slope (deg)",
    "ndvi15": "NDVI 2015",
    "ndbi15": "NDBI 2015",
    "ntl15": "Night-time lights 2015",
    "pop15": "Population 2015 (per 100 m cell)",
}
SEED = 42


def models():
    return {
        "Logistic regression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=2000)),
        "Random Forest": RandomForestClassifier(
            n_estimators=500, min_samples_leaf=5, n_jobs=-1, random_state=SEED),
        "XGBoost": XGBClassifier(
            n_estimators=400, max_depth=5, learning_rate=0.05, subsample=0.8,
            colsample_bytree=0.8, eval_metric="logloss", random_state=SEED, n_jobs=-1),
    }


def cross_validate(X, y, splitter, groups=None):
    rows = []
    for name, _ in models().items():
        for fold, (tr, te) in enumerate(splitter.split(X, y, groups)):
            m = models()[name]
            m.fit(X.iloc[tr], y.iloc[tr])
            p = m.predict_proba(X.iloc[te])[:, 1]
            yhat = (p >= 0.5).astype(int)
            rows.append({
                "model": name, "fold": fold + 1, "n_test": len(te),
                "AUC": roc_auc_score(y.iloc[te], p),
                "F1": f1_score(y.iloc[te], yhat),
                "Overall accuracy": accuracy_score(y.iloc[te], yhat),
                "Kappa": cohen_kappa_score(y.iloc[te], yhat),
            })
    return pd.DataFrame(rows)


def summarise(df, label):
    s = df.groupby("model")[["AUC", "F1", "Overall accuracy", "Kappa"]].agg(["mean", "std"])
    s.columns = [f"{a} {b}" for a, b in s.columns]
    s.insert(0, "CV scheme", label)
    return s.round(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", required=True)
    ap.add_argument("--grid", default=None)
    ap.add_argument("--out", default="outputs/ml")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(a.sample)
    if "dist_road_m" not in df.columns:      # GEE Script 2 run with USE_ROADS = false
        FEATURES.pop("dist_road_m")
        print("NOTE: no dist_road_m column - model runs without the road predictor")
    missing = [c for c in list(FEATURES) + ["label", "block_id"] if c not in df.columns]
    if missing:
        raise SystemExit(f"Missing columns in sample CSV: {missing}")
    n0 = len(df)
    df = df.dropna(subset=list(FEATURES) + ["label", "block_id"])
    X, y, g = df[list(FEATURES)], df["label"].astype(int), df["block_id"]
    info = {"rows_in_file": n0, "rows_used": len(df),
            "class_counts": y.value_counts().to_dict(),
            "spatial_blocks": int(g.nunique())}
    print(json.dumps(info, indent=2))

    # ---- 1. Spatial vs random cross-validation ----
    spatial = cross_validate(X, y, GroupKFold(n_splits=5), g)
    random_ = cross_validate(X, y, StratifiedKFold(5, shuffle=True, random_state=SEED))
    spatial.to_csv(out / "cv_folds_spatial.csv", index=False)
    random_.to_csv(out / "cv_folds_random.csv", index=False)
    table = pd.concat([summarise(spatial, "Spatial block CV"),
                       summarise(random_, "Random CV")])
    table.to_csv(out / "model_comparison.csv")
    print(table.to_string())

    # ---- 2. Final XGBoost on all data + SHAP ----
    xgb = models()["XGBoost"].fit(X, y)
    rng = np.random.default_rng(SEED)
    idx = rng.choice(len(X), size=min(3000, len(X)), replace=False)
    Xs = X.iloc[idx].rename(columns=FEATURES)
    sv = shap.TreeExplainer(xgb).shap_values(X.iloc[idx])

    plt.figure()
    shap.summary_plot(sv, Xs, show=False, max_display=12)
    plt.tight_layout()
    plt.savefig(out / "shap_beeswarm.png", dpi=300)
    plt.close()

    imp = pd.DataFrame({"feature": list(FEATURES.values()),
                        "mean_abs_shap": np.abs(sv).mean(axis=0)}
                       ).sort_values("mean_abs_shap", ascending=False)
    imp.to_csv(out / "shap_importance.csv", index=False)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh(imp["feature"][::-1], imp["mean_abs_shap"][::-1], color="#4a6fa5")
    ax.set_xlabel("Mean |SHAP value| (log-odds)")
    ax.set_title("Drivers of new built-up, Bhopal 2015-2019 (XGBoost)")
    fig.tight_layout()
    fig.savefig(out / "shap_importance_bar.png", dpi=300)
    plt.close(fig)

    top4 = imp["feature"].head(4).tolist()
    inv = {v: k for k, v in FEATURES.items()}
    fig, axes = plt.subplots(2, 2, figsize=(9, 7))
    for ax, f in zip(axes.ravel(), top4):
        j = list(FEATURES).index(inv[f])
        ax.scatter(X.iloc[idx, j], sv[:, j], s=4, alpha=0.4, color="#4a6fa5")
        ax.axhline(0, color="grey", lw=0.8)
        ax.set_xlabel(f)
        ax.set_ylabel("SHAP value")
    fig.tight_layout()
    fig.savefig(out / "shap_dependence_top4.png", dpi=300)
    plt.close(fig)

    # ---- 3. Growth-susceptibility map (optional) ----
    if a.grid:
        grid = pd.read_csv(a.grid).dropna(subset=list(FEATURES) + ["x", "y"])
        grid["susceptibility"] = xgb.predict_proba(grid[list(FEATURES)])[:, 1]
        grid[["x", "y", "susceptibility"]].to_csv(out / "susceptibility_100m.csv", index=False)
        fig, ax = plt.subplots(figsize=(7, 6))
        sc = ax.scatter(grid["x"], grid["y"], c=grid["susceptibility"], s=1.5,
                        cmap="viridis", vmin=0, vmax=1, marker="s", linewidths=0)
        ax.set_aspect("equal")
        ax.set_xlabel("Easting (m, UTM 43N)")
        ax.set_ylabel("Northing (m, UTM 43N)")
        fig.colorbar(sc, ax=ax, label="Relative growth susceptibility")
        fig.tight_layout()
        fig.savefig(out / "susceptibility_map_preview.png", dpi=300)
        plt.close(fig)

    (out / "run_info.json").write_text(json.dumps(info, indent=2))
    print(f"Done. Outputs in {out.resolve()}")


if __name__ == "__main__":
    main()
