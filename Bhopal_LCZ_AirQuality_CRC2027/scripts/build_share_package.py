"""Shareable data package (plain values, no formulas) for building dashboards in any AI tool."""
import pathlib, datetime as dt, numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]; D = ROOT / "data"; OUT = ROOT / "share"
NAME = {2: "Compact midrise", 3: "Compact low-rise", 5: "Open midrise", 6: "Open low-rise", 8: "Large low-rise",
        9: "Sparsely built", 11: "Dense trees", 12: "Scattered trees", 13: "Bush, scrub", 14: "Low plants",
        15: "Bare rock or paved", 16: "Bare soil or sand", 17: "Water"}
CODE = {2: "2", 3: "3", 5: "5", 6: "6", 8: "8", 9: "9", 11: "A", 12: "B", 13: "C", 14: "D", 15: "E", 16: "F", 17: "G"}
COL = {2: "#d10000", 3: "#ff0000", 5: "#ff6600", 6: "#ff9955", 8: "#bcbcbc", 9: "#ffccaa", 11: "#006a00",
       12: "#00aa00", 13: "#648525", 14: "#b9db79", 15: "#000000", 16: "#fbf7ae", 17: "#6a6aff"}
PX95 = {2: 26, 3: 4117, 5: 45, 6: 14741, 8: 2112, 9: 3609, 11: 415, 12: 183, 13: 167, 14: 16184, 15: 334, 16: 925, 17: 2584}
VMAP = {"NO2_umol_m2_syn2018annual": ("NO2", "umol/m2", "synthetic annual Jul2018-Jun2019"),
        "NO2_umol_m2_obs2018JulDec": ("NO2", "umol/m2", "observed Jul-Dec 2018"),
        "CO_mmol_m2_syn2018annual": ("CO", "mmol/m2", "synthetic annual Jul2018-Jun2019"),
        "CO_mmol_m2_obs2018JulDec": ("CO", "mmol/m2", "observed Jul-Dec 2018"),
        "SO2_umol_m2_syn2018annual": ("SO2", "umol/m2", "synthetic annual (9 months)"),
        "SO2_umol_m2_obs2018JulDec": ("SO2", "umol/m2", "observed Oct-Dec 2018 (no Jul-Sep data)"),
        "O3_DU_syn2018annual": ("O3", "DU", "synthetic annual Jul2018-Jun2019"),
        "O3_DU_obs2018JulDec": ("O3", "DU", "observed Jul-Dec 2018"),
        "PM25_ugm3_2018": ("PM2.5", "ug/m3", "annual 2018"), "AOD550_2018": ("AOD550", "unitless", "annual 2018")}

readme = pd.DataFrame({"item": [
 "Study", "Study area", "LCZ data", "Grid", "Satellite variables", "Ground data", "Main finding",
 "Caveat 1", "Caveat 2", "Caveat 3", "Caveat 4", "Caveat 5", "Sheets"], "description": [
 "Local Climate Zones (LCZ) and satellite air quality, Bhopal (Madhya Pradesh, India), year 2018. Book chapter in preparation.",
 "Bhopal city boundary, ~412 km2. 13 LCZ classes present (2,3,5,6,8,9 built; A-G = 11-17 land cover).",
 "Demuzere et al. (2022) global 100 m LCZ map, band LCZ_Filter, nominal year 2018 (GEE RUB/RUBCLIM/LCZ/global_lcz_map/latest).",
 "All satellite layers resampled (bilinear, in Google Earth Engine) to a 100 m grid, EPSG:32643; 41,982 valid pixels.",
 "Sentinel-5P TROPOMI NO2 (tropospheric column), CO, SO2, O3 (total columns); WashU ACAG surface PM2.5; MODIS MAIAC AOD 550 nm.",
 "MPPCB manual monitoring stations (6), daily values for February and September 2018 only.",
 "NO2 follows urban form: built LCZs +7.7% vs land-cover LCZs; LCZ class explains eta2=0.40 of NO2 pixel variance. Other variables show weak or no LCZ signal.",
 "TROPOMI native footprint ~3.5x7 km (gridded ~1.1 km); 100 m resampling smooths, it does not add detail.",
 "Gas columns are not surface concentrations; only PM2.5 is a surface (model-based) estimate. AOD is not PM10.",
 "SO2 is near the detection limit (only 9 months); its reversed LCZ pattern is treated as retrieval noise. O3 total column varies < 0.5 DU (below retrieval uncertainty).",
 "Pixels are spatially autocorrelated: eta2 and d are descriptive; no significance tests. LCZ 2 and 5 are tiny (<0.4 km2).",
 "Ground vs satellite is a 'ground comparison', not validation (6 stations, 2 months). NO2=4.5 and SO2=2.0 in ground data are likely below-detection reports.",
 "Datasets, Layer_Stats_100m, LCZavg_Raster_Stats, Stats_by_LCZ, Stats_by_LCZ_wide, LCZ_Association, Class_Areas_Jenks, LCZ_Classes, Ground_Daily, Ground_Station_Month, NAAQS"]})

datasets = pd.DataFrame([
 ["NO2", "COPERNICUS/S5P/OFFL/L3_NO2", "tropospheric_NO2_column_number_density", "~1.1 km (L3 grid)", "Jul 2018-Jun 2019", "umol/m2 (x1e6)"],
 ["CO", "COPERNICUS/S5P/OFFL/L3_CO", "CO_column_number_density", "~1.1 km", "Jul 2018-Jun 2019", "mmol/m2 (x1e3)"],
 ["SO2", "S5P NRTI to 4 Dec 2018 + OFFL L3_SO2", "SO2_column_number_density", "~1.1 km", "Jul 2018-Jun 2019 (no Jul-Sep 2018)", "umol/m2 (x1e6)"],
 ["O3", "S5P NRTI to 7 Sep 2018 + OFFL L3_O3", "O3_column_number_density", "~1.1 km", "Jul 2018-Jun 2019", "DU (x2241.15)"],
 ["PM2.5", "projects/sat-io/open-datasets/GLOBAL-SATELLITE-PM25/ANNUAL (WashU ACAG)", "band 0", "0.01 deg", "2018", "ug/m3"],
 ["AOD550", "MODIS/061/MCD19A2_GRANULES", "Optical_Depth_055 (QA best, x0.001)", "1 km", "Jan-Dec 2018", "unitless"],
 ["LCZ", "RUB/RUBCLIM/LCZ/global_lcz_map/latest", "LCZ_Filter", "100 m (95.16 m after reprojection in QGIS)", "nominal 2018", "class code"]],
 columns=["variable", "source / GEE collection", "band", "native resolution", "period", "unit"])

layer100 = pd.DataFrame([
 ["NO2", "umol/m2", 25.3949, 37.3091, 32.1302, 2.3335, 57.34], ["CO", "mmol/m2", 34.9664, 36.6139, 35.8137, 0.2963, 57.34],
 ["SO2", "umol/m2", 29.5647, 177.8495, 93.5573, 30.4450, 57.34], ["O3", "DU", 262.9707, 263.4402, 263.1999, 0.0822, 57.34],
 ["PM2.5", "ug/m3", 37.4726, 44.0825, 42.5661, 0.7159, 57.34], ["AOD550 (water masked)", "unitless", 0.2730, 1.0833, 0.4692, 0.0466, 53.56],
 ["LCZ code (categorical; incl. 0 background)", "code", 0, 17, 5.5539, 5.9166, 100]],
 columns=["layer", "unit", "min", "max", "mean", "sd", "valid_pixels_pct"])
layer100["cv_pct"] = np.where(layer100.layer.str.startswith("LCZ"), np.nan, (layer100.sd / layer100["mean"] * 100).round(3))
lczavg = pd.DataFrame([
 ["NO2", 28.958, 35.166, 32.1745, 1.4610], ["CO", 35.362, 36.198, 35.8151, 0.0942], ["SO2", 56.965, 126.080, 93.3471, 13.9413],
 ["O3", 263.165, 263.311, 263.1997, 0.0178], ["PM2.5", 40.967, 42.866, 42.5680, 0.3255], ["AOD550 (incl. water)", 0.391, 0.476, 0.4675, 0.0139]],
 columns=["layer", "min", "max", "mean", "sd"])
lczavg["valid_pixels_pct"] = 56.12
lczavg["sd_ratio_sq_vs_100m"] = (lczavg.sd / layer100.sd[:6].values) ** 2

g = pd.read_csv(D / "Bhopal_AQ_2018_by_LCZ_GEE.csv")
rows = []
for v, s in g.groupby("variable"):
    var, unit, per = VMAP[v]; M = np.average(s["mean"], weights=s["count"])
    for x in s.itertuples():
        rows.append(dict(variable=var, unit=unit, period=per, lcz=int(x.LCZ), lcz_code=CODE[int(x.LCZ)], lcz_name=NAME[int(x.LCZ)],
                         lcz_type="built" if x.LCZ <= 10 else "land cover", pixels_100m=int(x.count), area_km2=x.count * 0.01,
                         mean=x.mean, sd=x.stdDev, cv_pct=x.stdDev / x.mean * 100, city_mean=M, pct_diff_from_city=(x.mean - M) / M * 100))
bylcz = pd.DataFrame(rows).round(4)
main = bylcz[~bylcz.period.str.startswith("observed")]
wide = main.pivot(index=["lcz", "lcz_code", "lcz_name", "lcz_type"], columns="variable", values="mean").reset_index()
wide.insert(4, "area_km2_95m_grid", [round(PX95[z] * 95.15951108764078 ** 2 / 1e6, 3) for z in wide.lcz])
assoc = pd.read_csv(D / "LCZ_explanatory_power_2018.csv").drop(columns=["variable"])
assoc = assoc[["pollutant"] + [c for c in assoc.columns if c != "pollutant"]].sort_values("eta2", ascending=False)
areas = pd.read_csv(D / "LCZ_AQ_class_area_by_jenks_class.csv")
classes = pd.DataFrame([[z, CODE[z], NAME[z], "built" if z <= 10 else "land cover", PX95[z],
                         round(PX95[z] * 95.15951108764078 ** 2 / 1e6, 3), COL[z]] for z in NAME],
                       columns=["lcz", "code", "name", "type", "pixels_95m", "area_km2", "standard_colour"])
classes["share_pct"] = (classes.area_km2 / classes.area_km2.sum() * 100).round(3)

recs, cur = [], None
for line in (D / "MPPCB_Bhopal_AQI_2018_raw.txt").read_text().splitlines():
    if not line.strip() or line.startswith("#"): continue
    if line.startswith("@"):
        sid, rest = line[1:].split(" ", 1); name, zone = rest.split("|"); cur = (sid, name, zone); continue
    t = line.split(); d0 = dt.datetime.strptime(t[0], "%d.%m.%Y").date()
    r = dict(station_id=cur[0], station=cur[1], zone=cur[2], date=d0.isoformat(), month=d0.strftime("%b"),
             NO2=None, SO2=None, PM10=None, PM25=None, O3=None, CO_mg_m3=None, NH3=None, AQI=None, category=None, status="measured")
    if t[1] == "Rain": r["status"] = "no sample (rain)"
    else:
        r["category"] = t[-1]; r["AQI"] = float(t[-2]); nums = [float(v) for v in t[1:-2]]
        keys = {7: ["NO2", "SO2", "PM10", "PM25", "O3", "CO_mg_m3", "NH3"], 6: ["NO2", "SO2", "PM10", "PM25", "O3", "NH3"],
                4: ["NO2", "SO2", "PM10", "PM25"]}.get(len(nums))
        if keys is None: r["status"] = "incomplete row (check PDF)"
        else: r.update(zip(keys, nums))
    recs.append(r)
ground = pd.DataFrame(recs)
gsm = pd.read_csv(D / "MPPCB_station_month_means_2018.csv")
naaqs = pd.DataFrame([["PM10", 100, 60], ["PM2.5", 60, 40], ["NO2", 80, 40], ["SO2", 80, 50], ["O3", "100 (8 h)", None],
                      ["CO", "2 mg/m3 (8 h)", None], ["NH3", 400, 100]], columns=["pollutant", "limit_24h_ug_m3", "limit_annual_ug_m3"])

sheets = {"README": readme, "Datasets": datasets, "Layer_Stats_100m": layer100, "LCZavg_Raster_Stats": lczavg,
          "Stats_by_LCZ": bylcz, "Stats_by_LCZ_wide": wide, "LCZ_Association": assoc, "Class_Areas_Jenks": areas,
          "LCZ_Classes": classes, "Ground_Daily": ground, "Ground_Station_Month": gsm, "NAAQS": naaqs}
xl = OUT / "Bhopal_LCZ_AirQuality_2018_DATA_PACKAGE.xlsx"
with pd.ExcelWriter(xl, engine="openpyxl") as w:
    for n, df in sheets.items():
        df.to_excel(w, sheet_name=n, index=False)
        ws = w.sheets[n]
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(60, max(10, max(len(str(c.value or "")) for c in col[:40]) + 2))
        ws.freeze_panes = "A2"

PROMPT = """Build an interactive analytical dashboard (a single self-contained HTML file) from the attached data package
"Bhopal LCZ x Air Quality 2018". Read the README sheet first and respect every caveat.
Requirements:
1. Overview: study facts, KPI tiles (area, 13 LCZ classes, 41,982 pixels, NO2 eta2 = 0.40, built vs natural NO2 +7.7%).
2. LCZ explorer: pick a pollutant -> class means with +/-1 SD by LCZ (standard LCZ colours from LCZ_Classes), city-mean line.
3. Comparison of all six variables across LCZ classes (standardized, e.g. % difference or z-score heatmap).
4. "Which pollutants follow urban form?": eta2 and built-vs-natural d (LCZ_Association).
5. Area: LCZ composition and area per graduated class (Class_Areas_Jenks).
6. Ground stations: daily PM10/PM2.5/NO2 by station and month vs Indian NAAQS (Ground_Daily, NAAQS).
7. Data quality panel: state the caveats (synthetic annual, SO2 9 months, O3 below uncertainty, column vs surface, autocorrelation).
Rules: use only the numbers in the file, do not invent data, no dual y-axes, label units, colour-blind-safe palettes
(except the standard LCZ colours), tooltips, filters, a table view, works offline. Never call the ground comparison "validation"."""

md = ["# Bhopal LCZ × Air Quality 2018 – data brief", "",
      "Share this file together with `Bhopal_LCZ_AirQuality_2018_DATA_PACKAGE.xlsx`. All numbers are final values (no formulas).", "",
      "## Context and caveats"] + [f"- **{r.item}:** {r.description}" for r in readme.itertuples()] + ["",
      "## Same prompt for every AI (copy exactly)", "", "```", PROMPT, "```", ""]
def mdtable(df, dec=3):
    d = df.copy()
    for c in d.select_dtypes("number"): d[c] = d[c].round(dec)
    return d.to_markdown(index=False)
for title, df in [("Datasets", datasets), ("Layer statistics – 100 m pixel layers", layer100),
                  ("Layer statistics – rasterized LCZ class-mean layers", lczavg), ("LCZ classes", classes),
                  ("Class means by LCZ (main variables)", wide), ("LCZ association metrics", assoc),
                  ("Area per graduated (Jenks) class", areas), ("Ground station monthly means", gsm), ("Indian NAAQS 2009", naaqs)]:
    md += [f"## {title}", "", mdtable(df), ""]
md += ["## Long table: statistics by LCZ (incl. observed Jul–Dec 2018 check)", "", mdtable(bylcz), "",
       "## Ground data – daily (MPPCB)", "", mdtable(ground, 2), ""]
(OUT / "Bhopal_LCZ_AirQuality_2018_DATA_BRIEF.md").write_text("\n".join(md), encoding="utf-8")
(OUT / "PROMPT_same_for_all_AIs.txt").write_text(PROMPT, encoding="utf-8")
print({k: v.shape for k, v in sheets.items()})
