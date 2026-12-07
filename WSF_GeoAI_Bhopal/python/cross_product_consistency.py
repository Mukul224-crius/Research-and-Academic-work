"""
Bhopal WSF GeoAI paper - cross-product consistency check (NOT an accuracy assessment).

No independent reference data were labelled. Instead, at 500 stratified random points
(150 / 125 / 150 / 75 per WSF change class) we test whether two independently produced
products agree with each WSF class:
  * GHSL GHS-BUILT-S R2023A 2015 and 2020 (built-up surface, m2 per 100 m cell)
  * Google Open Buildings v3 (c. 2023), confidence >= 0.65: any building within 10 m

Agreement is a measure of consistency between products, not of correctness. All three
products can be wrong in the same place. State this as a limitation in the paper.

Also compares WSF and GHSL change per 1 km grid cell, and writes everything to
outputs/consistency/ (and adds a 'consistency' and 'ghsl' block to the numbers ledger).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

CLASSES = {0: "Stable non-built", 1: "Stable built-up", 2: "New built-up", 3: "Loss"}
CELL_M2 = 10_000.0   # GHSL 100 m cell


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--points", required=True)
    ap.add_argument("--ghsl_totals", required=True)
    ap.add_argument("--ghsl_grid", required=True)
    ap.add_argument("--wsf_grid", required=True)
    ap.add_argument("--ledger", default="outputs/stats/numbers_ledger.json")
    ap.add_argument("--thresholds", default="0,10,20",
                    help="GHSL built-up %% of 100 m cell above which a point counts as built")
    ap.add_argument("--out", default="outputs/consistency")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    p = pd.read_csv(a.points)
    p["g15_pct"] = 100 * p["ghsl15_m2"] / CELL_M2
    p["g20_pct"] = 100 * p["ghsl20_m2"] / CELL_M2
    ths = [float(t) for t in a.thresholds.split(",")]

    rows = []
    for c, name in CLASSES.items():
        s = p[p["map_class"] == c]
        r = {"WSF class": name, "n": len(s),
             "OBF building within 10 m (%)": 100 * s["obf_building"].mean(),
             "GHSL increased 2015->2020 (%)": 100 * (s["ghsl20_m2"] > s["ghsl15_m2"]).mean(),
             "GHSL 2020 median built-up (% of cell)": s["g20_pct"].median()}
        for t in ths:
            lab = ">0" if t == 0 else f">={t:g}%"
            built20 = s["g20_pct"] > 0 if t == 0 else s["g20_pct"] >= t
            built15 = s["g15_pct"] > 0 if t == 0 else s["g15_pct"] >= t
            r[f"GHSL 2015 built ({lab}) (%)"] = 100 * built15.mean()
            r[f"GHSL 2020 built ({lab}) (%)"] = 100 * built20.mean()
            r[f"GHSL 2020 AND OBF built ({lab}) (%)"] = 100 * (built20 & (s["obf_building"] == 1)).mean()
        rows.append(r)
    tab = pd.DataFrame(rows).round(1)
    tab.to_csv(out / "point_consistency_by_wsf_class.csv", index=False)
    print(tab.T.to_string(), "\n")

    # ---- GHSL totals and grid-level comparison with WSF ----
    gt = pd.read_csv(a.ghsl_totals).iloc[0]
    g15, g20 = float(gt["ghsl15_km2"]), float(gt["ghsl20_km2"])
    gg = pd.read_csv(a.ghsl_grid)
    wg = pd.read_csv(a.wsf_grid)
    m = wg.merge(gg, on=["cell_x0", "cell_y0"], how="inner")
    m = m[m["cell_km2"] > 0].copy()
    m["ghsl_change_km2"] = m["ghsl20_km2"] - m["ghsl15_km2"]
    m["wsf_net_km2"] = m["built19_km2"] - m["built15_km2"]
    m.to_csv(out / "grid_wsf_vs_ghsl.csv", index=False)
    rho_new, p_new = spearmanr(m["new_km2"], m["ghsl_change_km2"])
    rho_lvl, p_lvl = spearmanr(m["built19_km2"] / m["cell_km2"], m["ghsl20_km2"] / m["cell_km2"])
    rho_loss, p_loss = spearmanr(m["loss_km2"], m["ghsl15_km2"] / m["cell_km2"])

    led = {
        "ghsl": {"built_surface_2015_km2": round(g15, 2), "built_surface_2020_km2": round(g20, 2),
                 "change_km2": round(g20 - g15, 2), "change_pct": round(100 * (g20 - g15) / g15, 2),
                 "cells_with_increase_pct": round(100 * (m["ghsl_change_km2"] > 0).mean(), 1),
                 "cells_with_decrease": int((m["ghsl_change_km2"] < 0).sum()),
                 "note": "GHSL = built-up SURFACE (roof/sealed area) per cell, not settlement extent; "
                         "not directly comparable in magnitude with WSF settlement area"},
        "consistency": {
            "points_total": int(len(p)),
            "by_class": tab.set_index("WSF class").to_dict(orient="index"),
            "grid_cells_compared": int(len(m)),
            "spearman_wsf2019_density_vs_ghsl2020_density": [round(rho_lvl, 3), float(f"{p_lvl:.2e}")],
            "spearman_wsf_new_vs_ghsl_change": [round(rho_new, 3), float(f"{p_new:.2e}")],
            "spearman_wsf_loss_vs_ghsl2015_density": [round(rho_loss, 3), float(f"{p_loss:.2e}")],
            "label": "cross-product consistency check - not an accuracy assessment",
        },
    }
    lp = Path(a.ledger)
    if lp.exists():
        L = json.loads(lp.read_text())
        L.update(led)
        lp.write_text(json.dumps(L, indent=2))
    (out / "consistency_summary.json").write_text(json.dumps(led, indent=2))
    print(json.dumps(led["ghsl"], indent=2))
    print({k: v for k, v in led["consistency"].items() if k.startswith("spearman")})


if __name__ == "__main__":
    main()
