"""Recompute the GWPZ evaluation statistics from the QGIS-sampled classes (Sample raster values)."""
import pathlib
import numpy as np, pandas as pd
from scipy import stats
D = pathlib.Path(__file__).resolve().parents[1] / "data"
s = pd.read_csv(D / "wells_sampled_GWPZ_class_2022.csv")
s = s[s.Station_ID != "N01"]  # Chichli Nov-2022 (6.12 m) excluded by the authors: duplicates the Berasia value
cls = {(round(a, 5), round(b, 5)): c for a, b, c in zip(s.Latitude, s.Longitude, s.GWPZ_class)}
# January readings at the 7 pre-monsoon locations (groundwater workbook, January sheet); L08 has two
extra = [(23.21389, 77.475, 2.8), (23.21389, 77.475, 1.8), (23.23056, 77.40667, 3.6), (23.26611, 77.39833, 1.8),
         (23.26667, 77.43333, 1.0), (23.27667, 77.37639, 1.6), (23.27833, 77.40444, 2.8), (23.20889, 77.37556, 2.6),
         (23.16111, 77.46889, 5.6)]
e = pd.DataFrame([dict(Period="Jan-22", Latitude=a, Longitude=b, Water_Level_mbgl=w,
                       GWPZ_class=cls[(round(a, 5), round(b, 5))]) for a, b, w in extra])
sets = {"15 (QGIS layer)": s, "24 (layer + Jan readings)": pd.concat([s, e], ignore_index=True)}
for name, d in sets.items():
    x, y = d.GWPZ_class.values.astype(float), d.Water_Level_mbgl.values
    r, pr = stats.pearsonr(x, y); rho, prho = stats.spearmanr(x, y)
    lr = stats.linregress(x, y); yh = lr.intercept + lr.slope * x
    rmse = np.sqrt(np.mean((y - yh) ** 2)); mae = np.mean(np.abs(y - yh))
    print(f"\n== N = {len(d)} {name}; locations = {d.groupby(['Latitude','Longitude']).ngroups}")
    print(f"Pearson r = {r:.3f} (p = {pr:.3f}); Spearman rho = {rho:.3f} (p = {prho:.3f})")
    print(f"OLS: depth = {lr.intercept:.3f} {lr.slope:+.3f} x class; R2 = {lr.rvalue**2:.3f}; RMSE = {rmse:.2f} m; MAE = {mae:.2f} m")
    print(d.groupby("GWPZ_class").Water_Level_mbgl.agg(['count', 'mean', 'min', 'max']).round(2).to_string())
    print("by period:", d.groupby("Period").Water_Level_mbgl.agg(['count','mean']).round(2).to_dict())

# ---- location level: one mean depth per location (avoids counting repeat visits as independent)
d = sets["24 (layer + Jan readings)"]
L = d.groupby(["Latitude", "Longitude"]).agg(cls=("GWPZ_class", "first"), depth=("Water_Level_mbgl", "mean"),
                                              n=("Water_Level_mbgl", "size")).reset_index()
rho, p = stats.spearmanr(L.cls, L.depth); r, pr = stats.pearsonr(L.cls, L.depth)
print(f"\n== Location level (15): Spearman rho = {rho:.3f} (p = {p:.3f}); Pearson r = {r:.3f} (p = {pr:.3f})")
print(L.groupby("cls").depth.agg(['count', 'mean']).round(2).to_string())
for nm, dd in [("obs (24)", d), ("locations (15)", L.rename(columns={"cls": "GWPZ_class", "depth": "Water_Level_mbgl"}))]:
    hi = dd[dd.GWPZ_class >= 4].Water_Level_mbgl; lo = dd[dd.GWPZ_class <= 3].Water_Level_mbgl
    u = stats.mannwhitneyu(hi, lo, alternative="less")
    print(f"{nm}: classes 4-5 mean {hi.mean():.2f} (n={len(hi)}) vs classes 1-3 mean {lo.mean():.2f} (n={len(lo)}); MWU one-sided p = {u.pvalue:.3f}")
