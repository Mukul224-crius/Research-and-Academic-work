"""
Bhopal WSF GeoAI paper - accuracy assessment of the WSF 2015->2019 change map.

Follows Olofsson et al. (2014), Remote Sens. Environ. 148, 42-57,
https://doi.org/10.1016/j.rse.2014.02.015 : stratified random sample,
error matrix, user's/producer's/overall accuracy, and area-adjusted
class areas with 95 % confidence intervals.

Inputs (from gee/3_accuracy_points.js and gee/2_wsf_change_ml_sample.js):
  --points  bhopal_accuracy_points.csv   with ref_2015, ref_2019 filled (0/1)
  --key     bhopal_accuracy_key.csv      pt_id -> map_class
  --areas   bhopal_wsf_change_areas.csv  change_class -> area_km2
Classes: 0 stable non-built, 1 stable built, 2 new built-up, 3 loss
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

NAMES = {0: "Stable non-built", 1: "Stable built-up", 2: "New built-up", 3: "Loss"}


def ref_class(r15, r19):
    return np.select([(r15 == 0) & (r19 == 0), (r15 == 1) & (r19 == 1),
                      (r15 == 0) & (r19 == 1), (r15 == 1) & (r19 == 0)], [0, 1, 2, 3])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--points", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--areas", required=True)
    ap.add_argument("--out", default="outputs/accuracy")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    pts = pd.read_csv(a.points).merge(pd.read_csv(a.key), on="pt_id")
    pts = pts.dropna(subset=["ref_2015", "ref_2019"])
    pts["ref_class"] = ref_class(pts["ref_2015"].astype(int), pts["ref_2019"].astype(int))
    areas = pd.read_csv(a.areas).set_index("change_class")["area_km2"]

    k = sorted(NAMES)
    n = pd.crosstab(pts["map_class"], pts["ref_class"]).reindex(index=k, columns=k, fill_value=0)
    n_i = n.sum(axis=1)
    A = areas.reindex(k).fillna(0)
    W = A / A.sum()

    # sample-count error matrix
    cm = n.copy()
    cm.index = [f"Map: {NAMES[i]}" for i in k]
    cm.columns = [f"Ref: {NAMES[j]}" for j in k]
    cm.to_csv(out / "error_matrix_counts.csv")

    # area-proportion error matrix p_ij = W_i * n_ij / n_i
    p = n.div(n_i.replace(0, np.nan), axis=0).mul(W, axis=0).fillna(0)
    oa = np.trace(p.values)
    ua = pd.Series({i: n.loc[i, i] / n_i[i] if n_i[i] else np.nan for i in k})
    pa = pd.Series({j: p.loc[j, j] / p[j].sum() if p[j].sum() else np.nan for j in k})

    # area-adjusted estimates and 95 % CI (Olofsson et al. 2014, eqs. 9-11)
    rows = []
    for j in k:
        se = np.sqrt(sum(
            W[i] ** 2 * (n.loc[i, j] / n_i[i]) * (1 - n.loc[i, j] / n_i[i]) / (n_i[i] - 1)
            for i in k if n_i[i] > 1))
        rows.append({
            "class": NAMES[j],
            "mapped_area_km2": round(A[j], 3),
            "sample_n": int(n_i[j]),
            "users_accuracy": round(ua[j], 3),
            "producers_accuracy": round(pa[j], 3),
            "adjusted_area_km2": round(p[j].sum() * A.sum(), 3),
            "adjusted_area_95ci_km2": round(1.96 * se * A.sum(), 3),
        })
    res = pd.DataFrame(rows)
    res.to_csv(out / "accuracy_by_class.csv", index=False)
    print(cm.to_string(), "\n")
    print(res.to_string(index=False))
    print(f"\nArea-weighted overall accuracy: {oa:.3f}  (n = {len(pts)})")
    (out / "overall_accuracy.txt").write_text(
        f"Area-weighted overall accuracy: {oa:.4f}\nReference points used: {len(pts)}\n")


if __name__ == "__main__":
    main()
