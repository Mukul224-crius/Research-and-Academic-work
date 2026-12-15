"""Online Resource 2, Script S2: composition indices (Eqs. 1-6) and effect sizes (Eqs. 7-9).

Inputs (Online Resource 1 / repository data folder):
  LULC_2018_unique_values_report.csv  - QGIS unique-values report of the clipped 10 m LULC raster
  LCZ_pollutant_profile_2018.csv      - per-LCZ pixel count, mean and SD of each variable (Earth Engine)
Run:  python supp_composition_and_effect_sizes.py <data_folder>
"""
import sys, pathlib
import numpy as np
import pandas as pd

D = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "data")

# ---- LCZ group shares (%) from the LCZ class areas (Table 2): built, vegetated, bare, water
LCZ_GROUPS = np.array([54.24, 37.30, 2.77, 5.69])

# ---- LULC 2018 composition (10 m cells, 100 m2 each)
px = {1: 237816, 2: 33555, 4: 10379, 5: 1657863, 7: 1779495, 8: 1595, 11: 392881}
area = {k: v * 100 / 1e6 for k, v in px.items()}              # km2 (Eq. 1)
tot = sum(area.values())
p = np.array([a / tot for a in area.values()])                 # shares (Eq. 2)
H = -(p * np.log(p)).sum()                                     # Shannon entropy (Eq. 3)
J = H / np.log(len(p))                                         # evenness
Dgs = 1 - (p ** 2).sum()                                       # Gini-Simpson (Eq. 4)
N1, N2 = np.exp(H), 1 / (p ** 2).sum()                         # effective numbers
sh = {k: a / tot for k, a in area.items()}
lulc_groups = 100 * np.array([sh[7], sh[2] + sh[4] + sh[5] + sh[11], sh[8], sh[1]])
O = np.minimum(LCZ_GROUPS, lulc_groups).sum() / 100            # proportional overlap (Eq. 5)
a, b = LCZ_GROUPS / LCZ_GROUPS.sum(), lulc_groups / lulc_groups.sum()
m = (a + b) / 2
JSD = 0.5 * (a * np.log2(a / m)).sum() + 0.5 * (b * np.log2(b / m)).sum()   # Eq. 6, bits
print(f"LULC 2018: area {tot:.3f} km2  H {H:.3f}  J {J:.3f}  D {Dgs:.3f}  N1 {N1:.2f}  N2 {N2:.2f}")
print(f"Groups (built, veg, bare, water) %: {[round(float(x), 2) for x in lulc_groups]}  O {O:.3f}  JSD {JSD:.3f} bits")

# ---- Effect sizes per variable from class statistics (Eqs. 7-9)
prof = pd.read_csv(D / "LCZ_pollutant_profile_2018.csv")
BUILT, NATURAL = {2, 3, 5, 6, 8, 9}, {11, 12, 13, 14, 15, 16, 17}
for lab, g in prof.groupby("label", sort=False):
    n, mi, si = g.pixels.values, g["mean"].values, g.sd.values
    M = (n * mi).sum() / n.sum()                               # Eq. 7
    ssb = (n * (mi - M) ** 2).sum(); ssw = ((n - 1) * si ** 2).sum()
    eta2 = ssb / (ssb + ssw)                                   # Eq. 8
    S = np.sqrt((ssb + ssw) / (n.sum() - 1))
    def wmean(codes):
        k = g.LCZ.isin(codes).values
        return (n[k] * mi[k]).sum() / n[k].sum()
    mb, mn = wmean(BUILT), wmean(NATURAL)
    d = (mb - mn) / S                                          # Eq. 9
    print(f"{lab:6s} eta2 {eta2:.3f}  city mean {M:.3f}  built {mb:.3f}  natural {mn:.3f}  "
          f"diff {100 * (mb - mn) / mn:+.1f}%  d {d:+.2f}")
