"""
Bhopal WSF GeoAI paper - single source of truth for every descriptive number.

The proceedings paper was rejected partly because its numbers disagreed with each
other: different WSF means in the supplement and the text, two different KDE SDs,
and density-class intervals that mixed up built-up % and KDE values. This script
produces ALL descriptive numbers from the GEE exports in one run and writes them to
outputs/stats/numbers_ledger.json. The manuscript must quote values only from that file.

Definitions (state these in the Methods section):
  * WSF built-up area      = sum of 10 m WSF settlement pixel areas inside the BMC boundary.
                             The mean/SD of the 0/255 class codes are NOT reported.
  * Built-up density (Eq.5)= built-up km2 in a 1 km cell / clipped cell area x 100 (%).
  * Density classes        = fixed intervals of built-up density (%) ONLY (never KDE),
                             with breaks set by --breaks (default 10/25/50 %).
  * KDE                    = quartic kernel, bandwidth h = 1000 m, on OBF centroids,
                             evaluated on a 100 m grid inside the boundary, in
                             buildings per km2:  f(s) = sum 3/(pi h^2) (1 - d^2/h^2)^2,  d < h

Inputs: the four CSVs from gee/03_obf_centroids_and_grid_stats.js
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree


def quartic_kde(pts, eval_xy, h, chunk=2000):
    """Quartic-kernel density at eval_xy, in points per km2."""
    tree = cKDTree(pts)
    out = np.zeros(len(eval_xy))
    for s in range(0, len(eval_xy), chunk):
        sub = cKDTree(eval_xy[s:s + chunk])
        d = sub.sparse_distance_matrix(tree, h, output_type="coo_matrix")
        w = (3.0 / (np.pi * h * h)) * (1.0 - (d.data / h) ** 2) ** 2
        out[s:s + chunk] = np.bincount(d.row, weights=w, minlength=sub.n)
    return out * 1e6     # per m2 -> per km2


def r(v, n=2):
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else round(float(v), n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--centroids", required=True)
    ap.add_argument("--kde_points", required=True)
    ap.add_argument("--grid", required=True)
    ap.add_argument("--boundary", required=True)
    ap.add_argument("--bandwidth", type=float, default=1000.0)
    ap.add_argument("--sensitivity", default="500,750,1000,1500,2000")
    ap.add_argument("--breaks", default="10,25,50",
                    help="built-up density class breaks in %% (very low|low|medium|high)")
    ap.add_argument("--out", default="outputs/stats")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    L = {}

    # ---------- WSF totals over the boundary ----------
    b = pd.read_csv(a.boundary).iloc[0]
    A, b15, b19 = b["cell_km2"], b["built15_km2"], b["built19_km2"]
    L["boundary"] = {"area_km2_raster": r(A), "area_km2_vector": r(b["boundary_area_km2_vector"])}
    L["wsf"] = {
        "built_2015_km2": r(b15), "built_2019_km2": r(b19),
        "built_fraction_2015_pct": r(100 * b15 / A), "built_fraction_2019_pct": r(100 * b19 / A),
        "new_builtup_km2": r(b["new_km2"]), "loss_km2": r(b["loss_km2"]),
        "net_change_km2": r(b19 - b15), "net_growth_pct": r(100 * (b19 - b15) / b15),
        "gross_new_as_pct_of_2015": r(100 * b["new_km2"] / b15),
        "note": "net change = new - loss; report both, do not call net change 'expansion'",
    }

    # ---------- OBF ----------
    c = pd.read_csv(a.centroids).dropna(subset=["x", "y"])
    L["obf"] = {
        "count": int(len(c)), "min_confidence": r(c["confidence"].min(), 3),
        "total_footprint_km2": r(c["area_m2"].sum() / 1e6),
        "mean_area_m2": r(c["area_m2"].mean()), "median_area_m2": r(c["area_m2"].median()),
        "footprint_cover_pct_of_boundary": r(100 * c["area_m2"].sum() / 1e6 / A),
    }

    # ---------- KDE (+ bandwidth sensitivity) ----------
    ev = pd.read_csv(a.kde_points)[["x", "y"]].to_numpy(float)   # 100 m cell centres (UTM)
    pts = c[["x", "y"]].to_numpy(float)
    sens = []
    for h in sorted({float(v) for v in a.sensitivity.split(",")} | {a.bandwidth}):
        k = quartic_kde(pts, ev, h)
        row = {"bandwidth_m": h, "min": r(k.min()), "max": r(k.max()), "mean": r(k.mean()),
               "sd": r(k.std(ddof=1)), "median": r(np.median(k)),
               "pct_cells_gt0": r(100 * (k > 0).mean())}
        sens.append(row)
        if h == a.bandwidth:
            kde_main = k
            L["kde"] = {**row, "units": "buildings per km2", "kernel": "quartic",
                        "eval_cells_100m": int(len(k))}
    pd.DataFrame(sens).to_csv(out / "kde_bandwidth_sensitivity.csv", index=False)
    pd.DataFrame({"x": ev[:, 0], "y": ev[:, 1], "kde": kde_main}).to_csv(
        out / "kde_100m.csv", index=False)

    # ---------- 1 km grid: built-up density (Eq. 5) and classes ----------
    g = pd.read_csv(a.grid)
    g = g[g["cell_km2"] > 0].copy()
    g["density19_pct"] = 100 * g["built19_km2"] / g["cell_km2"]
    g["density15_pct"] = 100 * g["built15_km2"] / g["cell_km2"]
    br = [float(v) for v in a.breaks.split(",")]
    labels = ["Very low", "Low", "Medium", "High"]
    edges = [-np.inf] + br + [np.inf]
    g["density_class"] = pd.cut(g["density19_pct"], edges, labels=labels, right=False)
    # OBF count per cell (cells aligned to the 1 km UTM grid)
    cid = (np.floor(c["x"] / 1000) * 1000).astype(int).astype(str) + "_" + \
          (np.floor(c["y"] / 1000) * 1000).astype(int).astype(str)
    counts = cid.value_counts()
    g["obf_count"] = (g["cell_x0"].astype(int).astype(str) + "_" +
                      g["cell_y0"].astype(int).astype(str)).map(counts).fillna(0).astype(int)
    g.to_csv(out / "grid_1km_density.csv", index=False)

    tot_new = g["new_km2"].sum()
    cls = g.groupby("density_class", observed=False).agg(
        cells=("cell_km2", "size"), cell_area_km2=("cell_km2", "sum"),
        new_km2=("new_km2", "sum"), loss_km2=("loss_km2", "sum"))
    cls["share_of_new_builtup_pct"] = 100 * cls["new_km2"] / tot_new
    lo = [f"<{br[0]:g}"] + [f"{br[i]:g}-<{br[i+1]:g}" for i in range(len(br) - 1)] + [f">={br[-1]:g}"]
    cls.insert(0, "interval_builtup_pct_2019", lo)
    cls.round(3).to_csv(out / "density_class_table.csv")
    L["grid"] = {
        "cells": int(len(g)), "partial_cells_lt_1km2": int((g["cell_km2"] < 0.999).sum()),
        "class_basis": "WSF 2019 built-up density (% of clipped cell area), Eq. 5",
        "class_intervals_pct": dict(zip(labels, lo)),
        "share_of_new_builtup_pct": {k: r(v) for k, v in cls["share_of_new_builtup_pct"].items()},
        "grid_new_km2_check": r(tot_new),
    }

    (out / "numbers_ledger.json").write_text(json.dumps(L, indent=2))
    print(json.dumps(L, indent=2))


if __name__ == "__main__":
    main()
