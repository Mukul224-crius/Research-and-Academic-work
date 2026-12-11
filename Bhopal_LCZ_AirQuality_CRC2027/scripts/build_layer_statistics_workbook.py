"""Excel workbook of raster-layer statistics (values copied from QGIS Layer Properties > Information,
11 Dec 2026) plus per-LCZ statistics from the GEE export. Derived columns are Excel formulas."""
import pathlib, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
ROOT = pathlib.Path(__file__).resolve().parents[1]
F = "Arial"; HF = Font(name=F, bold=True, color="FFFFFF", size=10); H = PatternFill("solid", fgColor="1F3864")
B = Font(name=F, size=10); BLUE = Font(name=F, size=10, color="0000FF"); T = Font(name=F, size=12, bold=True, color="1F3864")
I = Font(name=F, size=9, italic=True); thin = Side(style="thin", color="BFBFBF"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
def hdr(ws, r, cols, widths):
    for j, (h, w) in enumerate(zip(cols, widths), 1):
        c = ws.cell(r, j, h); c.font = HF; c.fill = H; c.border = BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.row_dimensions[r].height = 42

# (layer, variable, unit, period, file, xmin, ymin, xmax, ymax, width, height, dtype, compression, min, max, mean, sd, valid%)
L = [
 ("FINAL_Bhopal_NO2_syn2018_100m", "NO2 tropospheric column", "µmol m⁻²", "Synthetic annual Jul 2018–Jun 2019", r"D:\papers\LCZ\Air Quality\FINAL_Bhopal_NO2_syn2018_100m.tif", 731100, 2557600, 759700, 2583200, 286, 256, "Float32", "LZW", 25.394878387451, 37.309051513672, 32.130226482541, 2.3335310416467, 57.34),
 ("FINAL_Bhopal_CO_syn2018_100m", "CO total column", "mmol m⁻²", "Synthetic annual Jul 2018–Jun 2019", r"D:\papers\LCZ\Air Quality\FINAL_Bhopal_CO_syn2018_100m.tif", 731100, 2557600, 759700, 2583200, 286, 256, "Float32", "LZW", 34.966369628906, 36.613929748535, 35.813664443291, 0.29627224029072, 57.34),
 ("FINAL_Bhopal_SO2_syn2018_100m", "SO2 total column", "µmol m⁻²", "Synthetic annual (9 months; no Jul–Sep 2018)", r"D:\papers\LCZ\Air Quality\FINAL_Bhopal_SO2_syn2018_100m.tif", 731100, 2557600, 759700, 2583200, 286, 256, "Float32", "LZW", 29.564702987671, 177.84951782227, 93.557269795717, 30.445048681637, 57.34),
 ("FINAL_Bhopal_O3_syn2018_100m", "O3 total column", "DU", "Synthetic annual Jul 2018–Jun 2019", r"D:\papers\LCZ\Air Quality\FINAL_Bhopal_O3_syn2018_100m.tif", 731100, 2557600, 759700, 2583200, 286, 256, "Float32", "LZW", 262.97073364258, 263.44024658203, 263.19989160292, 0.082167299252202, 57.34),
 ("FINAL_Bhopal_PM25_2018_100m", "PM2.5 surface (WashU ACAG)", "µg m⁻³", "Annual 2018", r"D:\papers\LCZ\Air Quality\FINAL_Bhopal_PM25_2018_100m.tif", 731100, 2557600, 759700, 2583200, 286, 256, "Float32", "LZW", 37.472557067871, 44.082546234131, 42.566095262307, 0.7159491485881, 57.34),
 ("AOD550_2018_100m_nowater", "AOD 550 nm (MODIS MAIAC), LCZ 17 masked", "unitless", "Jan–Dec 2018", r"D:\papers\LCZ\Air Quality\AOD550_2018_100m_nowater.tif", 731100, 2557600, 759700, 2583200, 286, 256, "Float32", "none", 0.27300000190735, 1.0833333730698, 0.46917486753765, 0.046599401262719, 53.56),
 ("LCZ_Clipped", "LCZ class code (categorical)", "code 0–17", "Nominal 2018", r"D:\papers\LCZ\DLR\LCZ_Clipped.tif", 731110.5236863441532478, 2557602.1795025025494397, 759753.5365237239748240, 2583200.0879850778728724, 301, 269, "Int32", "none", 0, 17, 5.553940396942, 5.9166326218169, 100),
]
wb = Workbook(); ws = wb.active; ws.title = "Layer_Statistics"
ws["A1"] = "Raster layer statistics – Bhopal LCZ × air quality 2018 (CRS: WGS 84 / UTM 43N, EPSG:32643)"; ws["A1"].font = T
ws["A2"] = "Blue = values copied from QGIS Layer Properties > Information (GDAL statistics, whole raster). Black = Excel formulas."; ws["A2"].font = I
cols = ["Layer", "Variable", "Unit", "Period", "File path", "X min (m)", "Y min (m)", "X max (m)", "Y max (m)",
        "Columns", "Rows", "Data type", "Compression", "Minimum", "Maximum", "Mean", "Std. dev.", "Valid pixels (%)",
        "Pixel size X (m)", "Pixel size Y (m)", "Total pixels", "Valid pixels", "Valid area (km²)", "Range (max − min)", "CV (%)"]
hdr(ws, 4, cols, [32, 30, 11, 30, 48, 12, 12, 12, 12, 9, 9, 10, 11, 11, 11, 11, 11, 10, 11, 11, 11, 11, 11, 11, 9])
for i, row in enumerate(L, 5):
    for j, v in enumerate(row, 1):
        c = ws.cell(i, j, v); c.font = BLUE if j >= 6 else B; c.border = BOX
    for j in (6, 7, 8, 9): ws.cell(i, j).number_format = "0.00"
    for j in (14, 15, 16, 17): ws.cell(i, j).number_format = "0.000" if i < 11 else "0.000"
    f = {19: f"=(H{i}-F{i})/J{i}", 20: f"=(I{i}-G{i})/K{i}", 21: f"=J{i}*K{i}", 22: f"=ROUND(U{i}*R{i}/100,0)",
         23: f"=V{i}*S{i}*T{i}/1000000", 24: f"=O{i}-N{i}", 25: f"=IF(P{i}=0,\"\",Q{i}/P{i}*100)"}
    fmts = {19: "0.0000", 20: "0.0000", 21: "#,##0", 22: "#,##0", 23: "0.00", 24: "0.000", 25: "0.00"}
    for j, fx in f.items():
        c = ws.cell(i, j, fx); c.font = B; c.border = BOX; c.number_format = fmts[j]
ws.cell(11, 25, "n/a (codes)").font = B   # CV of class codes is meaningless
ws.freeze_panes = "B5"
r = 13
for note in [
 "Notes",
 "• Air-quality layers: 286 × 256 cells of 100 m; 57.34% valid = 41,982 pixels ≈ 419.8 km² inside the boundary, the same count as the GEE per-LCZ table.",
 "• AOD nowater: 53.56% valid, because water (LCZ 17) was masked. Its maximum of 1.083 is a single extreme pixel (likely shoreline/cloud residue); the 2–98% stretch ignores it – report the mean and SD, not the max.",
 "• O3: range 0.47 DU and CV 0.03% – below the TROPOMI retrieval uncertainty; do not interpret spatial differences.",
 "• SO2: CV ≈ 33% mostly retrieval noise near the detection limit (9 months of data).",
 "• LCZ_Clipped: 95.16 m cells. Its statistics are of class CODES 0–17 (0 = background outside the boundary, counted in the 100% valid), so the mean/SD describe the coding, not urban form.",
 "• Column amounts (NO2, CO, SO2, O3) are not surface concentrations; only PM2.5 is a surface estimate.",
]:
    ws.cell(r, 1, note).font = T if note == "Notes" else B; r += 1

# ---- sheet 2: per-LCZ stats from GEE
g = pd.read_csv(ROOT / "data/Bhopal_AQ_2018_by_LCZ_GEE.csv")
NAME = {2: "Compact midrise", 3: "Compact low-rise", 5: "Open midrise", 6: "Open low-rise", 8: "Large low-rise",
        9: "Sparsely built", 11: "A Dense trees", 12: "B Scattered trees", 13: "C Bush, scrub", 14: "D Low plants",
        15: "E Bare rock/paved", 16: "F Bare soil/sand", 17: "G Water"}
VAR = [("NO2_umol_m2_syn2018annual", "NO2", "µmol m⁻²"), ("CO_mmol_m2_syn2018annual", "CO", "mmol m⁻²"),
       ("SO2_umol_m2_syn2018annual", "SO2", "µmol m⁻²"), ("O3_DU_syn2018annual", "O3", "DU"),
       ("PM25_ugm3_2018", "PM2.5", "µg m⁻³"), ("AOD550_2018", "AOD550", "unitless")]
s2 = wb.create_sheet("Statistics_by_LCZ")
s2["A1"] = "Per-LCZ statistics of each layer (GEE grouped zonal statistics, 100 m grid, boundary-clipped)"; s2["A1"].font = T
s2["A2"] = "Blue = GEE export (data/Bhopal_AQ_2018_by_LCZ_GEE.csv). Black = formulas. AOD here is NOT water-masked (GEE QA mask only)."; s2["A2"].font = I
hdr(s2, 4, ["Variable", "Unit", "LCZ", "LCZ name", "Pixels", "Area (km²)", "Mean", "Std. dev.", "CV (%)",
            "City mean (area-weighted)", "Diff. from city mean (%)", "Built / natural"], [10, 11, 6, 20, 9, 10, 11, 11, 9, 13, 13, 12])
r = 5
for v, lab, unit in VAR:
    s = g[g.variable == v].sort_values("LCZ"); first = r; last = r + len(s) - 1
    for _, x in s.iterrows():
        vals = [lab, unit, int(x.LCZ), NAME[int(x.LCZ)], int(x["count"]), None, x["mean"], x["stdDev"]]
        for j, val in enumerate(vals, 1):
            c = s2.cell(r, j, val); c.border = BOX; c.font = BLUE if j in (5, 7, 8) else B
        s2.cell(r, 6, f"=E{r}*0.01").number_format = "0.00"
        s2.cell(r, 7).number_format = s2.cell(r, 8).number_format = "0.000"
        s2.cell(r, 9, f"=H{r}/G{r}*100").number_format = "0.00"
        s2.cell(r, 10, f"=SUMPRODUCT($E${first}:$E${last},$G${first}:$G${last})/SUM($E${first}:$E${last})").number_format = "0.000"
        s2.cell(r, 11, f"=(G{r}-J{r})/J{r}*100").number_format = "+0.00;-0.00;0.00"
        s2.cell(r, 12, "Built" if x.LCZ <= 10 else "Natural")
        for j in (6, 9, 10, 11, 12): s2.cell(r, j).font = B; s2.cell(r, j).border = BOX
        r += 1
    r += 1
s2.freeze_panes = "E5"

# ---- sheet 3: LCZ association metrics
ep = pd.read_csv(ROOT / "data/LCZ_explanatory_power_2018.csv")
s3 = wb.create_sheet("LCZ_Association")
s3["A1"] = "How strongly each layer follows the LCZ classes (from the per-LCZ statistics)"; s3["A1"].font = T
s3["A2"] = "η² = between-class share of pixel variance; d = (built − natural)/city SD. Descriptive only (pixels are spatially autocorrelated)."; s3["A2"].font = I
hdr(s3, 4, ["Variable", "Pixels", "City mean", "City SD", "η²", "Built mean (LCZ 2–9)", "Natural mean (LCZ A–G)",
            "d (SD units)", "Built vs natural (%)"], [10, 10, 12, 10, 9, 14, 14, 12, 14])
for i, x in enumerate(ep.sort_values("eta2", ascending=False).itertuples(), 5):
    vals = [x.pollutant, x.n_pixels, x.city_mean, x.city_sd, x.eta2, x.built_mean, x.natural_mean, x.d_built_minus_natural]
    for j, val in enumerate(vals, 1):
        c = s3.cell(i, j, val); c.font = B; c.border = BOX; c.number_format = "0.000" if j > 2 else "#,##0"
    s3.cell(i, 9, f"=(F{i}-G{i})/G{i}*100").number_format = "+0.00;-0.00"; s3.cell(i, 9).border = BOX
wb.save(ROOT / "data/Bhopal_AQ_2018_Layer_Statistics.xlsx"); print("ok")
