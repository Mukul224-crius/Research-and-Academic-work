"""Supplementary Material S1 (xlsx): all statistical data behind the ASEC2026 GWPZ paper.

Every number is read from the project data files (data/UWPZ.xlsx, data/wells_sampled_GWPZ_class_2022.csv,
data/derived_water_levels_15_locations_2022.csv) or computed here; spreadsheet formulas are used wherever Excel can
reproduce the calculation, so readers can audit it. Test statistics Excel cannot compute (Spearman p-values,
Mann-Whitney U) are computed with SciPy, as in scripts/validation_stats.py.
"""
import re
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
OUT = ROOT / "Supplementary_Material_S1_GWPZ_Bhopal.xlsx"
TITLE = ("Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: "
         "A Hydrogeological Assessment of Bhopal City, India")

FONT = "Times New Roman"
F = Font(name=FONT, size=11)
FH = Font(name=FONT, size=11, bold=True)
FT = Font(name=FONT, size=13, bold=True)
FN = Font(name=FONT, size=10, italic=False, color="555555")
HEAD_FILL = PatternFill("solid", fgColor="D9E2F3")
THIN = Side(style="thin", color="999999")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

def r2(v):
    """Round half up to two decimals (2.805 -> 2.81, 3.135 -> 3.14), as in the manuscript."""
    return str(Decimal(str(round(float(v), 10))).quantize(Decimal("0.01"), ROUND_HALF_UP))


wb = openpyxl.Workbook()
wb.remove(wb.active)


def sheet(name, title, widths):
    ws = wb.create_sheet(name)
    ws["A1"] = title
    ws["A1"].font = FT
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    return ws


def header(ws, row, labels):
    for j, lab in enumerate(labels, 1):
        c = ws.cell(row, j, lab)
        c.font, c.fill, c.border, c.alignment = FH, HEAD_FILL, BOX, WRAP


def put(ws, row, values, fmt=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row, j, v)
        c.font, c.border, c.alignment = F, BOX, WRAP
        if fmt and j - 1 < len(fmt) and fmt[j - 1]:
            c.number_format = fmt[j - 1]


def note(ws, row, text, ncol=6):
    ws.cell(row, 1, text).font = FN
    ws.cell(row, 1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncol)
    ws.row_dimensions[row].height = max(15, 15 * (len(text) // 110 + 1))


# ------------------------------------------------------------------ source data
src = openpyxl.load_workbook(D / "UWPZ.xlsx", data_only=True)
rows1 = list(src["Sheet1"].iter_rows(values_only=True))


def block(h0):
    i = next(k for k, r in enumerate(rows1) if r[0] == h0)
    out = []
    for r in rows1[i + 1:]:
        if r[0] is None:
            break
        out.append(r)
    return out


gwpz = [r for r in block("Groundwater Potential") if isinstance(r[1], int)]
zero_px = next(r for r in block("Value") if r[0] == 0)[1]
thk = [r for r in block("Thickness Class") if isinstance(r[0], int)]
aqf = [r for r in block("Aquifer Class") if isinstance(r[0], int)]
assert [r[2] for r in gwpz] == [8426, 63707, 116451, 122707, 142320] and zero_px == 130

layer_stats, cur = {}, None
for (v,) in src["Sheet2"].iter_rows(values_only=True, max_col=1):
    if not v:
        continue
    m = re.match(r"STATISTICS_(\w+)=(.*)", v)
    if m:
        if m.group(1) != "APPROXIMATE":
            layer_stats[cur][m.group(1)] = float(m.group(2))
    else:
        cur = v.strip()
        layer_stats[cur] = {}

obs = pd.read_csv(D / "wells_sampled_GWPZ_class_2022.csv")
wl = pd.read_csv(D / "derived_water_levels_15_locations_2022.csv", dtype=str)

# 24-observation evaluation set (same construction as scripts/validation_stats.py)
loc_of = {(round(float(a), 5), round(float(b), 5)): (l, s) for l, s, a, b in
          zip(wl.Loc, wl.Station, wl.Latitude, wl.Longitude)}
cls_of = {(round(a, 5), round(b, 5)): c for a, b, c in zip(obs.Latitude, obs.Longitude, obs.GWPZ_class)}
period_name = {"Jan-22": "January 2022", "Pre-Monsoon 2022": "Pre-monsoon (May) 2022", "Nov-22": "November 2022"}
records = []
for r in obs.itertuples():
    key = (round(r.Latitude, 5), round(r.Longitude, 5))
    records.append(dict(loc=loc_of[key][0], station=loc_of[key][1], period=period_name[r.Period], lat=r.Latitude,
                        lon=r.Longitude, depth=r.Water_Level_mbgl, cls=int(r.GWPZ_class),
                        used="No" if r.Station_ID == "N01" else "Yes",
                        remark=("Excluded: duplicates another station's value (Berasia, 6.12 m) in the source sheet "
                                "and contradicts the pre-monsoon reading at this well") if r.Station_ID == "N01" else
                        "QGIS layer point"))
# January readings at the locations whose QGIS-layer point is a later period (L08 has two)
for l in ["L08", "L09", "L10", "L11", "L12", "L13", "L14", "L15"]:
    w = wl[wl.Loc == l].iloc[0]
    key = (round(float(w.Latitude), 5), round(float(w.Longitude), 5))
    for v in w.Jan_2022.split(";"):
        records.append(dict(loc=l, station=w.Station, period="January 2022", lat=float(w.Latitude),
                            lon=float(w.Longitude), depth=float(v), cls=int(cls_of[key]), used="Yes",
                            remark="January reading (groundwater workbook, January sheet)"))
order = {"January 2022": 0, "Pre-monsoon (May) 2022": 1, "November 2022": 2}
records.sort(key=lambda d: (d["loc"], order[d["period"]], -d["depth"]))
E = pd.DataFrame(records)
U = E[E.used == "Yes"]
assert len(U) == 24 and U[["lat", "lon"]].drop_duplicates().shape[0] == 15

x, y = U.cls.to_numpy(float), U.depth.to_numpy()
pr, pp = stats.pearsonr(x, y)
sr, sp = stats.spearmanr(x, y)
lr = stats.linregress(x, y)
res = y - (lr.intercept + lr.slope * x)
rmse, mae = float(np.sqrt(np.mean(res ** 2))), float(np.mean(np.abs(res)))
L = U.groupby(["loc"]).agg(cls=("cls", "first"), depth=("depth", "mean"), n=("depth", "size")).reset_index()
lsr, lsp = stats.spearmanr(L.cls, L.depth)
lpr, lpp = stats.pearsonr(L.cls, L.depth)
hi, lo = U[U.cls >= 4].depth, U[U.cls <= 3].depth
mw = stats.mannwhitneyu(hi, lo, alternative="less")
Lhi, Llo = L[L.cls >= 4].depth, L[L.cls <= 3].depth
lmw = stats.mannwhitneyu(Lhi, Llo, alternative="less")
assert (round(sr, 3), round(sp, 3), round(pr, 3), round(pp, 3)) == (-0.368, 0.077, -0.261, 0.218)
assert (round(rmse, 2), round(mae, 2), round(lr.rvalue ** 2, 3), round(mw.pvalue, 3)) == (1.65, 1.31, 0.068, 0.089)

# ------------------------------------------------------------------ README
ws = sheet("README", "Supplementary Material S1", [26, 100])
ws["A2"] = TITLE
ws["A2"].font = FH
items = [
    ("Content", "All statistical data underlying the tables, figures and text of the paper."),
    ("S1_Datasets", "Input datasets, sources and derived layers (paper Table 1)."),
    ("S2_AHP", "Pairwise comparison matrix, normalised matrix, weights and consistency check (paper Table 2; "
               "Equation 1). Calculated with spreadsheet formulas."),
    ("S3_Layer_statistics", "Raster statistics (QGIS) of the reclassified criteria, supporting layers and GWPZ "
                            "output (paper Figure 6d)."),
    ("S4_GWPZ_area", "Pixel counts, areas and shares of the five groundwater potential zones (paper Table 4)."),
    ("S5_Supporting_layers", "Class distribution of the aquifer-type and aquifer-thickness layers (paper Figure 6b)."),
    ("S6_Water_levels", "Depth to groundwater at the 15 monitoring locations by period (paper Table 3)."),
    ("S7_Observations", "The 25 individual readings with the sampled GWPZ class; 24 used in the evaluation."),
    ("S8_Evaluation", "Class summaries, correlation, regression, error and Mann–Whitney statistics (paper Table 5; "
                      "Figure 7)."),
    ("S9_Seasonal_change", "January vs. pre-monsoon depth at the seven wells observed in both periods "
                           "(paper Section 2.5; Figure 3)."),
    ("Units", "Depth to groundwater in metres below ground level (m bgl); areas in km²; GWPZ class 1 = very low "
              "to 5 = very high potential."),
    ("Coordinate system", "WGS 84 / UTM Zone 43N (EPSG:32643) for all rasters; well coordinates in decimal "
                          "degrees (WGS 84)."),
    ("Data sources", "SRTM DEM (USGS/SRTMGL1_003) and CHIRPS daily rainfall (UCSB-CHG/CHIRPS/DAILY) via Google Earth "
                     "Engine; aquifer type and thickness from India-WRIS; groundwater levels from CGWB groundwater "
                     "monitoring data and Bhuvan-UWIS (NRSC–ISRO); city boundary digitised by the authors in QGIS."),
    ("Software", "QGIS 3.44 with GRASS GIS (r.watershed, r.stream.extract); Python 3 with SciPy for Spearman, "
                 "Pearson p-values and Mann–Whitney U."),
]
header(ws, 4, ["Item", "Description"])
for i, (a, b) in enumerate(items, 5):
    put(ws, i, [a, b])

# ------------------------------------------------------------------ S1 datasets
ws = sheet("S1_Datasets", "S1. Datasets, sources and derived thematic layers", [26, 34, 26, 30, 44])
header(ws, 3, ["Dataset", "Source / product", "Native resolution", "Derived layer", "Processing note"])
for i, r in enumerate([
    ["SRTM DEM", "USGS via Google Earth Engine (USGS/SRTMGL1_003)", "1 arc-second (≈30 m)",
     "Elevation; slope; drainage", "Slope with QGIS Slope tool; streams with GRASS r.watershed / r.stream.extract; "
                                    "distance with QGIS Proximity"],
    ["Rainfall", "CHIRPS daily via Google Earth Engine (UCSB-CHG/CHIRPS/DAILY)", "0.05° (≈5.5 km)",
     "2022 annual rainfall", "Daily values summed to the 2022 total; resampled directly to 30 m (no interpolation)"],
    ["Aquifer type and thickness", "India-WRIS", "Vector; ≈1 km cells", "Supporting layers",
     "Rasterised on their own ≈1 km grid; not part of the weighted overlay"],
    ["Groundwater level", "CGWB groundwater monitoring data; Bhuvan-UWIS (NRSC–ISRO)", "Points (m bgl)",
     "Evaluation data", "January, pre-monsoon (May) and November 2022"],
    ["City boundary", "Digitised by the authors in QGIS", "Vector polygon", "Clip mask",
     "Same mask, resolution and alignment for every layer"]], 4):
    put(ws, i, r)

# ------------------------------------------------------------------ S2 AHP
ws = sheet("S2_AHP", "S2. AHP pairwise comparison, weights and consistency", [28, 12, 12, 12, 12, 14, 14, 14])
crit = ["Distance to drainage (RD)", "Slope (RS)", "Elevation (RDEM)", "Rainfall (RP)"]
M = [[1, 2, 4, 4], [0.5, 1, 2, 2], [0.25, 0.5, 1, 1], [0.25, 0.5, 1, 1]]
ws["A3"] = "Pairwise comparison matrix (Saaty 1–9 scale)"
ws["A3"].font = FH
header(ws, 4, ["Criterion", "RD", "RS", "RDEM", "RP"])
for i, (c, r) in enumerate(zip(crit, M), 5):
    put(ws, i, [c] + r, [None] + ["0.000"] * 4)
put(ws, 9, ["Column sum"] + [f"=SUM({get_column_letter(j)}5:{get_column_letter(j)}8)" for j in range(2, 6)],
    [None] + ["0.000"] * 4)
ws["A11"] = "Normalised matrix (each entry divided by its column sum) and weights (row means)"
ws["A11"].font = FH
header(ws, 12, ["Criterion", "RD", "RS", "RDEM", "RP", "Weight", "Weight used", "Weighted sum / weight"])
used = [0.49, 0.25, 0.13, 0.13]
for k in range(4):
    r = 13 + k
    cells = [f"={get_column_letter(j)}{5 + k}/{get_column_letter(j)}$9" for j in range(2, 6)]
    wsum = "+".join(f"{get_column_letter(j)}{5 + k}*F{13 + j - 2}" for j in range(2, 6))
    put(ws, r, [crit[k]] + cells + [f"=AVERAGE(B{r}:E{r})", used[k], f"=({wsum})/F{r}"],
        [None] + ["0.000"] * 5 + ["0.00", "0.000"])
put(ws, 17, ["Total", None, None, None, None, "=SUM(F13:F16)", "=SUM(G13:G16)", None], [None] * 5 + ["0.000", "0.00"])
ws["A19"] = "Consistency check"
ws["A19"].font = FH
header(ws, 20, ["Quantity", "Value"])
for i, (a, b, f) in enumerate([
        ("n (criteria)", 4, "0"),
        ("λmax (mean of weighted sum / weight)", "=AVERAGE(H13:H16)", "0.000"),
        ("CI = (λmax − n) / (n − 1)", "=(B22-B21)/(B21-1)", "0.000"),
        ("RI (Saaty, n = 4)", 0.90, "0.00"),
        ("CR = CI / RI", "=B23/B24", "0.000"),
        ("Acceptable (CR < 0.10)?", '=IF(B25<0.1,"Yes","No")', None)], 21):
    put(ws, i, [a, b], [None, f])
note(ws, 28, "The weights 0.500, 0.250, 0.125 and 0.125 were rounded to two decimals; distance to drainage was set "
             "to 0.49 so that the weights used in the overlay sum to one. GWP = 0.49 RD + 0.25 RS + 0.13 RDEM + "
             "0.13 RP (paper Equation 2).", 8)

# ------------------------------------------------------------------ S3 layer statistics
ws = sheet("S3_Layer_statistics", "S3. Raster statistics of the reclassified layers (QGIS)",
           [30, 22, 10, 10, 12, 12, 14])
header(ws, 3, ["Layer", "Role", "Minimum", "Maximum", "Mean", "Std. dev.", "Valid pixels (%)"])
roles = {"DISTANCE TO DRAINAGE": "Criterion (weight 0.49)", "SLOPE": "Criterion (weight 0.25)",
         "DEM": "Criterion (weight 0.13)", "RAINFALL": "Criterion (weight 0.13)",
         "AQUIFER": "Supporting layer", "THICKNESS": "Supporting layer", "AHP": "GWPZ output"}
names = {"DISTANCE TO DRAINAGE": "Distance to drainage", "SLOPE": "Slope", "DEM": "Elevation (DEM)",
         "RAINFALL": "Rainfall", "AQUIFER": "Aquifer type", "THICKNESS": "Aquifer thickness",
         "AHP": "Groundwater potential (GWPZ)"}
for i, k in enumerate(roles, 4):
    s = layer_stats[k]
    put(ws, i, [names[k], roles[k], s["MINIMUM"], s["MAXIMUM"], s["MEAN"], s["STDDEV"], s["VALID_PERCENT"]],
        [None, None, "0", "0", "0.000", "0.000", "0.00"])
note(ws, 12, "These are statistics of the class codes (1–5; 0 = background) written by QGIS for each raster, not "
             "physical measurements. Valid-pixel percentages refer to each raster's own extent, including cells "
             "outside the city boundary.", 7)

# ------------------------------------------------------------------ S4 GWPZ area
ws = sheet("S4_GWPZ_area", "S4. Area of the groundwater potential zones (30 m cells)", [18, 14, 14, 16, 14])
header(ws, 3, ["GWPZ class", "Raster value", "Pixel count", "Area (km²)", "Share (%)"])
lab = ["Very low", "Low", "Moderate", "High", "Very high"]
for k, r in enumerate(gwpz):
    row = 4 + k
    put(ws, row, [lab[k], r[1], r[2], f"=C{row}*900/1000000", f"=C{row}/C$9*100"],
        [None, "0", "#,##0", "0.00", "0.00"])
put(ws, 9, ["Total (valid)", "—", "=SUM(C4:C8)", "=SUM(D4:D8)", "=SUM(E4:E8)"], [None, None, "#,##0", "0.00", "0.00"])
put(ws, 10, ["Background (value 0)", 0, zero_px, "=C10*900/1000000", "excluded"], [None, "0", "#,##0", "0.000"])
put(ws, 11, ["High + very high", "4–5", "=C7+C8", "=D7+D8", "=E7+E8"], [None, None, "#,##0", "0.00", "0.00"])
put(ws, 12, ["Low + very low", "1–2", "=C4+C5", "=D4+D5", "=E4+E5"], [None, None, "#,##0", "0.00", "0.00"])
note(ws, 14, "One cell = 30 m × 30 m = 900 m². The 130 background cells (0.03% of the clipped raster) were excluded "
             "from all reported areas and shares.", 5)

# ------------------------------------------------------------------ S5 supporting layers
ws = sheet("S5_Supporting_layers", "S5. Class distribution of the supporting layers (India-WRIS, ≈1 km cells)",
           [22, 14, 14, 16])
row = 3
for name, data in (("Aquifer type", aqf), ("Aquifer thickness", thk)):
    ws.cell(row, 1, name).font = FH
    header(ws, row + 1, ["Class", "Pixel count", "Area (km²)", "Valid area (%)"])
    first = row + 2
    for k, r in enumerate(data):
        put(ws, first + k, [r[0], r[1], r[2], f"=B{first + k}/B${first + 5}*100"], ["0", "0", "0.000", "0.00"])
    put(ws, first + 5, ["Total valid", f"=SUM(B{first}:B{first + 4})", f"=SUM(C{first}:C{first + 4})",
                        f"=SUM(D{first}:D{first + 4})"], [None, "0", "0.000", "0.00"])
    put(ws, first + 6, ["Classes 4–5", f"=B{first + 3}+B{first + 4}", f"=C{first + 3}+C{first + 4}",
                        f"=D{first + 3}+D{first + 4}"], [None, "0", "0.000", "0.00"])
    row = first + 8
note(ws, row, "Aquifer type: one cell with value 0 (1.043 km²) was excluded. Cell area ≈ 1.043 km² (≈1 km source "
              "cells); the valid totals (≈410–411 km²) therefore differ slightly from the 408.25 km² of the 30 m "
              "GWPZ grid.", 4)

# ------------------------------------------------------------------ S6 water levels
ws = sheet("S6_Water_levels", "S6. Depth to groundwater (m bgl) at the 15 monitoring locations, 2022",
           [8, 20, 12, 12, 14, 18, 14])
header(ws, 3, ["ID", "Station", "Latitude (°N)", "Longitude (°E)", "January 2022", "Pre-monsoon (May) 2022",
               "November 2022"])
for i, r in enumerate(wl.itertuples(), 4):
    jan = r.Jan_2022 if ";" in r.Jan_2022 else float(r.Jan_2022)
    pre = float(r.PreMonsoon_2022) if isinstance(r.PreMonsoon_2022, str) else "—"
    nov = float(r.Nov_2022) if isinstance(r.Nov_2022, str) else "—"
    put(ws, i, [r.Loc, r.Station, float(r.Latitude), float(r.Longitude), jan, pre, nov],
        [None, None, "0.00000", "0.00000", "0.00", "0.00", "0.00"])
note(ws, 20, "L08 has two January readings in the source sheet. — = no observation in that period. The Chichli (L14) "
             "November value (6.12 m) was excluded (see S7). Sources: CGWB groundwater monitoring data (2022); "
             "Bhuvan-UWIS, NRSC–ISRO.", 7)

# ------------------------------------------------------------------ S7 observations
ws = sheet("S7_Observations", "S7. Individual readings with the sampled GWPZ class",
           [8, 20, 22, 12, 12, 12, 10, 14, 60])
header(ws, 3, ["ID", "Station", "Period", "Latitude (°N)", "Longitude (°E)", "Depth (m bgl)", "GWPZ class",
               "Used in evaluation", "Remark"])
for i, r in enumerate(E.itertuples(), 4):
    put(ws, i, [r.loc, r.station, r.period, r.lat, r.lon, r.depth, r.cls, r.used, r.remark],
        [None, None, None, "0.00000", "0.00000", "0.00", "0", None, None])
last_obs = 3 + len(E)
note(ws, last_obs + 2, "GWPZ class at each well extracted with the QGIS Sample Raster Values tool. Rows marked "
                       "'Yes' form the 24-observation evaluation set used in S8.", 9)
OBS = f"S7_Observations!$F$4:$F${last_obs}"
CLS = f"S7_Observations!$G$4:$G${last_obs}"
USE = f"S7_Observations!$H$4:$H${last_obs}"
PER = f"S7_Observations!$C$4:$C${last_obs}"

# ------------------------------------------------------------------ S8 evaluation
ws = sheet("S8_Evaluation", "S8. Statistical evaluation of the GWPZ classes against depth to groundwater",
           [40, 18, 14, 14, 14, 50])
ws["A3"] = "(a) Depth to water by GWPZ class (24 observations)"
ws["A3"].font = FH
header(ws, 4, ["GWPZ class", "Code", "n", "Mean (m bgl)", "Minimum", "Maximum"])
for k in range(5):
    r = 5 + k
    c = k + 1
    put(ws, r, [lab[k], c, f'=COUNTIFS({CLS},B{r},{USE},"Yes")',
                f'=AVERAGEIFS({OBS},{CLS},B{r},{USE},"Yes")',
                f'=_xlfn.MINIFS({OBS},{CLS},B{r},{USE},"Yes")', f'=_xlfn.MAXIFS({OBS},{CLS},B{r},{USE},"Yes")'],
        [None, "0", "0", "0.00", "0.00", "0.00"])
put(ws, 10, ["All", "—", "=SUM(C5:C9)", f'=AVERAGEIFS({OBS},{USE},"Yes")', f'=_xlfn.MINIFS({OBS},{USE},"Yes")',
             f'=_xlfn.MAXIFS({OBS},{USE},"Yes")'], [None, None, "0", "0.00", "0.00", "0.00"])

ws["A12"] = "(b) Depth to water by period (24 observations)"
ws["A12"].font = FH
header(ws, 13, ["Period", "", "n", "Mean (m bgl)", "Minimum", "Maximum"])
for k, p in enumerate(["January 2022", "Pre-monsoon (May) 2022", "November 2022"]):
    r = 14 + k
    put(ws, r, [p, "", f'=COUNTIFS({PER},A{r},{USE},"Yes")', f'=AVERAGEIFS({OBS},{PER},A{r},{USE},"Yes")',
                f'=_xlfn.MINIFS({OBS},{PER},A{r},{USE},"Yes")', f'=_xlfn.MAXIFS({OBS},{PER},A{r},{USE},"Yes")'],
        [None, None, "0", "0.00", "0.00", "0.00"])

ws["A18"] = "(c) Association, regression and error statistics"
ws["A18"].font = FH
header(ws, 19, ["Metric", "Value", "p-value", "", "", "Interpretation / method"])
stat_rows = [
    ("Observations / locations", "24 / 15", None, "January (16), pre-monsoon (7) and November (1) 2022"),
    ("Pearson’s r", round(pr, 3), round(pp, 3), "Weak negative linear association (SciPy pearsonr)"),
    ("Spearman’s ρ", round(sr, 3), round(sp, 3), "Weak negative monotonic association; not significant at 0.05 "
                                                 "(SciPy spearmanr)"),
    ("Spearman’s ρ, location means", round(lsr, 3), round(lsp, 3), "15 locations; repeat visits averaged"),
    ("Pearson’s r, location means", round(lpr, 3), round(lpp, 3), "15 locations; repeat visits averaged"),
    ("OLS intercept (m)", round(lr.intercept, 3), None, "Depth = intercept + slope × class"),
    ("OLS slope (m per class)", round(lr.slope, 3), round(lr.pvalue, 3), "Negative slope: shallower water in "
                                                                          "higher classes"),
    ("R² (linear regression)", round(lr.rvalue ** 2, 3), None, "≈7% of variance explained"),
    ("RMSE (m)", round(rmse, 2), None, "Root-mean-square error of the regression fit (paper Equation 3)"),
    ("MAE (m)", round(mae, 2), None, "Mean absolute error of the regression fit (paper Equation 3)"),
    ("Mean depth, very high zone (m bgl)", 1.90, None, "Shallowest class mean (n = 5)"),
    ("Mean depth, very low zone (m bgl)", 2.81, None, "Small sample (n = 2): (1.60 + 4.01) / 2 = 2.805"),
    ("Mean depth, zones 4–5 vs. 1–3 (m bgl)", f"{r2(hi.mean())} vs. {r2(lo.mean())}", round(mw.pvalue, 3),
     f"Mann–Whitney U = {mw.statistic:.1f}, one-sided (zones 4–5 shallower); n = {len(hi)} vs. {len(lo)}"),
    ("Same, location means (m bgl)", f"{r2(Lhi.mean())} vs. {r2(Llo.mean())}", round(lmw.pvalue, 3),
     f"Mann–Whitney U = {lmw.statistic:.1f}, one-sided; n = {len(Lhi)} vs. {len(Llo)} locations"),
]
for i, (a, v, p, t) in enumerate(stat_rows, 20):
    put(ws, i, [a, v, p, None, None, t], [None, "0.000" if isinstance(v, float) else None, "0.000"])
for i in (28, 29, 30, 31):
    ws.cell(i, 2).number_format = "0.00"
r0 = 20 + len(stat_rows) + 1
ws.cell(r0, 1, "(d) Spreadsheet cross-check of the parametric statistics (formulas on S7)").font = FH
header(ws, r0 + 1, ["Metric", "Excel formula result", "", "", "", "Formula"])
used_rows = [4 + i for i, u in enumerate(E.used) if u == "Yes"]
helper = r0 + 10
ws.cell(helper, 1, "Helper columns: used observations (copied by formula from S7)").font = FN
header(ws, helper + 1, ["Row in S7", "GWPZ class", "Depth (m bgl)", "Fitted depth", "Residual"])
for j, k in enumerate(used_rows):
    rr = helper + 2 + j
    put(ws, rr, [k, f"=S7_Observations!G{k}", f"=S7_Observations!F{k}",
                 f"=$B${r0 + 4}+$B${r0 + 5}*B{rr}", f"=C{rr}-D{rr}"], ["0", "0", "0.00", "0.000", "0.000"])
h1, h2 = helper + 2, helper + 1 + len(used_rows)
XR, YR, RR = f"B{h1}:B{h2}", f"C{h1}:C{h2}", f"E{h1}:E{h2}"
checks = [
    ("Pearson’s r", f"=PEARSON({XR},{YR})", "PEARSON(class, depth)"),
    ("R²", f"=RSQ({YR},{XR})", "RSQ(depth, class)"),
    ("OLS intercept (m)", f"=INTERCEPT({YR},{XR})", "INTERCEPT(depth, class)"),
    ("OLS slope (m per class)", f"=SLOPE({YR},{XR})", "SLOPE(depth, class)"),
    ("RMSE (m)", f"=SQRT(SUMSQ({RR})/COUNT({RR}))", "SQRT(SUMSQ(residuals)/N)"),
    ("MAE (m)", f"=SUMPRODUCT(ABS({RR}))/COUNT({RR})", "SUMPRODUCT(ABS(residuals))/N"),
]
for i, (a, f, t) in enumerate(checks, r0 + 2):
    put(ws, i, [a, f, None, None, None, t], [None, "0.000"])
note(ws, helper - 2, "p-values, Spearman’s ρ and Mann–Whitney U were computed in Python (SciPy); the formulas above "
                     "reproduce the parametric statistics directly in the spreadsheet.", 6)

# ------------------------------------------------------------------ S9 seasonal change
ws = sheet("S9_Seasonal_change", "S9. January vs. pre-monsoon depth at the seven wells observed in both periods",
           [8, 18, 16, 16, 18, 40])
header(ws, 3, ["ID", "Station", "January 2022 (m bgl)", "Pre-monsoon 2022 (m bgl)", "Change (pre − Jan., m)",
               "Note"])
pairs = wl[wl.PreMonsoon_2022.notna()]
for i, r in enumerate(pairs.itertuples(), 4):
    jan = [float(v) for v in r.Jan_2022.split(";")]
    jan_cell = f"=AVERAGE({','.join(map(str, jan))})" if len(jan) > 1 else jan[0]
    put(ws, i, [r.Loc, r.Station, jan_cell, float(r.PreMonsoon_2022), f"=D{i}-C{i}",
                "Mean of the two January readings (2.8; 1.8)" if len(jan) > 1 else ""],
        [None, None, "0.00", "0.00", "0.00", None])
n = 3 + len(pairs)
put(ws, n + 1, ["", "Minimum", None, None, f"=MIN(E4:E{n})", ""], [None, None, None, None, "0.00"])
put(ws, n + 2, ["", "Maximum", None, None, f"=MAX(E4:E{n})", ""], [None, None, None, None, "0.00"])
put(ws, n + 3, ["", "Mean", f"=AVERAGE(C4:C{n})", f"=AVERAGE(D4:D{n})", f"=AVERAGE(E4:E{n})", ""],
    [None, None, "0.00", "0.00", "0.00"])
note(ws, n + 5, "A positive change means the water table was deeper before the monsoon than in January.", 6)

for w in wb.worksheets:
    w.sheet_view.showGridLines = False
    w.freeze_panes = None

wb.properties.creator = "Mukul Maravi; Janki Prasad; Bikash Das"
wb.properties.lastModifiedBy = ""
wb.properties.title = "Supplementary Material S1"
now = datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
wb.properties.created = wb.properties.modified = now
from openpyxl.workbook.properties import CalcProperties
wb.calculation = CalcProperties(fullCalcOnLoad=True)
wb.save(OUT)
print("saved", OUT)
print(f"pearson {pr:.3f} ({pp:.3f}) spearman {sr:.3f} ({sp:.3f}) loc rho {lsr:.3f} ({lsp:.3f}) "
      f"R2 {lr.rvalue**2:.3f} rmse {rmse:.2f} mae {mae:.2f} MWU {mw.pvalue:.3f}")
