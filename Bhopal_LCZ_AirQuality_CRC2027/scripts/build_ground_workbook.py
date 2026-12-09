"""Build Bhopal_AirQuality_2018_Ground_and_Satellite.xlsx.

Inputs (all in ../data):
  MPPCB_Bhopal_AQI_2018_raw.txt   station rows pasted by the author from the MPPCB
                                  monthly AQI PDFs (Feb and Sep 2018)
  Bhopal_AQ_2018_by_LCZ_GEE.csv   per-LCZ satellite statistics exported from GEE
Every summary cell is an Excel formula on the Daily_Data / Satellite_by_LCZ sheets.
"""
import csv, datetime as dt, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "MPPCB_Bhopal_AQI_2018_raw.txt"
SAT = ROOT / "data" / "Bhopal_AQ_2018_by_LCZ_GEE.csv"
OUT = ROOT / "data" / "Bhopal_AirQuality_2018_Ground_and_Satellite.xlsx"

F = "Arial"
H_FILL = PatternFill("solid", fgColor="1F3864")
H_FONT = Font(name=F, bold=True, color="FFFFFF", size=10)
BODY = Font(name=F, size=10)
BLUE = Font(name=F, size=10, color="0000FF")
GREEN = Font(name=F, size=10, color="008000")
BOLD = Font(name=F, size=10, bold=True)
TITLE = Font(name=F, size=13, bold=True, color="1F3864")
FILL_IN = PatternFill("solid", fgColor="FFFF00")
FLAG = PatternFill("solid", fgColor="FCE4D6")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")

# ---------------------------------------------------------------- parse raw
stations, rows = [], []
cur = None
for line in RAW.read_text().splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    if line.startswith("@"):
        sid, rest = line[1:].split(" ", 1)
        name, zone = rest.split("|")
        cur = (sid, name, zone)
        stations.append(cur)
        continue
    tok = line.split()
    date = dt.datetime.strptime(tok[0], "%d.%m.%Y").date()
    rec = dict(sid=cur[0], station=cur[1], zone=cur[2], date=date,
               NO2=None, SO2=None, PM10=None, PM25=None, O3=None, CO=None, NH3=None,
               AQI=None, CAT=None, status="Measured", note="")
    if tok[1] == "Rain":
        rec["status"] = "No sample (rain)"
    else:
        rec["CAT"] = tok[-1]
        rec["AQI"] = float(tok[-2])
        nums = [float(x) for x in tok[1:-2]]
        if len(nums) == 7:      # Mrignayani: CO column present
            keys = ["NO2", "SO2", "PM10", "PM25", "O3", "CO", "NH3"]
        elif len(nums) == 6:    # no CO column at this station
            keys = ["NO2", "SO2", "PM10", "PM25", "O3", "NH3"]
            rec["note"] = ""
        elif len(nums) == 4:    # O3/CO/NH3 not reported that day
            keys = ["NO2", "SO2", "PM10", "PM25"]
            rec["note"] = "O3/CO/NH3 not reported"
        else:                   # ambiguous: printed columns lost in copy
            keys = []
            rec["status"] = "Check PDF"
            rec["note"] = ("Only 3 numbers in the pasted text (" + " ".join(tok[1:-2]) +
                           "); the reported AQI implies PM10 was measured. Values left blank: "
                           "re-type this row from the PDF.")
        for k, v in zip(keys, nums):
            rec[k] = v
    rows.append(rec)

LCZ_NAMES = {2: "Compact mid-rise", 3: "Compact low-rise", 5: "Open mid-rise", 6: "Open low-rise",
             8: "Large low-rise", 9: "Sparsely built", 11: "Dense trees", 12: "Scattered trees",
             13: "Bush, scrub", 14: "Low plants", 15: "Bare rock or paved", 16: "Bare soil or sand",
             17: "Water"}

wb = Workbook()


def header(ws, r, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(r, j, c)
        cell.font, cell.fill, cell.border = H_FONT, H_FILL, BOX
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(j)].width = w
    ws.row_dimensions[r].height = 42


def body(cell, font=BODY, fmt=None):
    cell.font, cell.border = font, BOX
    if fmt:
        cell.number_format = fmt


# ---------------------------------------------------------------- README
ws = wb.active
ws.title = "README"
ws.column_dimensions["A"].width = 120
lines = [
    ("Bhopal air quality 2018: ground stations (MPPCB) and satellite layers by LCZ", TITLE),
    ("Workbook for the CRC Press chapter (Chapter 14, Air Quality and Pollution Mapping). Built from data the author supplied; no value was typed in by hand except as noted.", BODY),
    ("", BODY),
    ("SHEETS", BOLD),
    ("Stations - the 6 MPPCB/NAMP stations in Bhopal. YELLOW cells (latitude, longitude, LCZ at station) are for you to fill in.", BODY),
    ("Daily_Data - every station-day from the MPPCB AQI reports for February 2018 and September 2018 (175 rows, incl. rain days). Input data in BLUE.", BODY),
    ("Station_Month - per station and month: number of samples, mean of each pollutant, max, exceedance counts (all formulas).", BODY),
    ("Zone_Summary - same summaries by MPPCB land-use zone (Residential / Commercial / Industrial) and by month.", BODY),
    ("Satellite_by_LCZ - the GEE export (Bhopal_AQ_2018_by_LCZ.csv) in long form, with LCZ names and built / land-cover type.", BODY),
    ("Satellite_LCZ_Wide - one row per LCZ, one column per satellite layer (formulas on Satellite_by_LCZ): the main table for the dashboard.", BODY),
    ("Station_vs_Satellite - template: ground means per station next to the satellite value at the station pixel (YELLOW, to fill from QGIS).", BODY),
    ("Standards - Indian NAAQS (CPCB, 18 Nov 2009) and the AQI breakpoints used for the AQI check.", BODY),
    ("", BODY),
    ("SOURCE OF THE GROUND DATA", BOLD),
    ("MP Pollution Control Board, 'Ambient Air Quality Index of Major Cities (M.P.)', February 2018 and September 2018 (www.mppcb.mp.gov.in/proc/AQIFeb2018.pdf and AQISept2018.pdf). Rows were pasted by the author from these PDFs; the raw paste is kept in data/MPPCB_Bhopal_AQI_2018_raw.txt.", BODY),
    ("Only 2 of 12 months are in this file. Add the other 2018 months (same PDF series) or the CPCB NAMP 2018 annual averages before any annual comparison.", BODY),
    ("", BODY),
    ("HOW THE COLUMNS WERE READ (please check against the PDF)", BOLD),
    ("The copy-paste lost the PDF column positions. The PDF header is NO2, SO2, PM10, PM2.5, O3(8h), CO(8h), NH3, Pb, AQI, Category.", BODY),
    ("Rows with 7 numbers (only Mrignayani, Hamidia Road) were read as NO2, SO2, PM10, PM2.5, O3, CO, NH3. Its CO values (0.51-0.99) fit mg/m3 against the 2 mg/m3 standard.", BODY),
    ("Rows with 6 numbers (all other stations) were read as NO2, SO2, PM10, PM2.5, O3, NH3, i.e. CO not measured there. Rows with 4 numbers: NO2, SO2, PM10, PM2.5 only.", BODY),
    ("Check used: the AQI is recomputed from PM10 and PM2.5 with the CPCB breakpoints (Daily_Data, columns Q-T). It matches the reported AQI on almost every row, which confirms the PM10 and PM2.5 columns. It cannot confirm the O3/NH3 order.", BODY),
    ("The O3 values at Paryawaran Parisar (1.0-2.0) are far below every other station (14-44). Confirm in the PDF that these really are O3.", BODY),
    ("", BODY),
    ("FLAGS", BOLD),
    ("NO2 = 4.5 and SO2 = 2.0 recur many times. These look like values reported at the detection limit (below-detection days), not measured concentrations. They are flagged 'BDL?' in Daily_Data and are INCLUDED in the means; say so in the chapter, or exclude them consistently.", BODY),
    ("'AQI check' flags rows where the reported AQI differs from the recomputed AQI by more than 1 point. Three rows are flagged: Kolar Thana 09.02.2018 (repeats the 06.02 AQI 121.79), and CETP Govindpura 27.02 and 28.02.2018 (the AQI column looks shifted by one day). Use the recomputed AQI for these rows, or check the PDF.", BODY),
    ("University, Hoshangabad Road 23.02.2018 has only 3 numbers in the paste. It is marked 'Check PDF' and left blank.", BODY),
    ("", BODY),
    ("WHAT THIS COMPARISON CAN AND CANNOT SHOW", BOLD),
    ("This is a ground comparison, not a validation. Six stations, two months, and point concentrations at the ground versus satellite column amounts (NO2, SO2, CO, O3) or modelled annual PM2.5 at about 1 km. It can show whether stations in more built-up LCZs also have higher satellite values. It cannot give an accuracy figure for the satellite layers.", BODY),
    ("The satellite table (Satellite_by_LCZ) is the FINAL export clipped to the Bhopal boundary asset (412.05 km2 geodesic area in GEE; 41,982 LCZ pixels of 100 m = 419.8 km2 at the pixel level; LCZ paper: 411.49 km2 at 95.16 m pixels).", BODY),
]
for i, (t, f) in enumerate(lines, 1):
    c = ws.cell(i, 1, t)
    c.font, c.alignment = f, Alignment(wrap_text=True, vertical="top")

# ---------------------------------------------------------------- Standards
st = wb.create_sheet("Standards")
header(st, 1, ["Pollutant", "Unit", "24-hour standard", "Annual standard", "Note"], [14, 10, 16, 16, 70])
std = [("NO2", "µg/m³", 80, 40, ""), ("SO2", "µg/m³", 80, 50, ""),
       ("PM10", "µg/m³", 100, 60, ""), ("PM2.5", "µg/m³", 60, 40, ""),
       ("O3", "µg/m³", 100, None, "8-hour standard 100; 1-hour 180"),
       ("CO", "mg/m³", 2, None, "8-hour standard 2; 1-hour 4"),
       ("NH3", "µg/m³", 400, 100, ""), ("Pb", "µg/m³", 1.0, 0.5, "")]
for i, r in enumerate(std, 2):
    for j, v in enumerate(r, 1):
        body(st.cell(i, j, v), BLUE if j in (3, 4) else BODY)
st.cell(11, 1, "Source: CPCB, National Ambient Air Quality Standards, Notification of 18 November 2009 "
               "(the 24-hour values are also printed in the MPPCB AQI reports).").font = BODY
st.cell(13, 1, "CPCB AQI breakpoints used for the AQI check").font = BOLD
header(st, 14, ["AQI band", "PM10 (µg/m³)", "PM2.5 (µg/m³)", "Category", ""])
bp = [("0-50", "0-50", "0-30", "Good"), ("51-100", "51-100", "31-60", "Satisfactory"),
      ("101-200", "101-250", "61-90", "Moderate"), ("201-300", "251-350", "91-120", "Poor"),
      ("301-400", "351-430", "121-250", "Very poor"), ("401-500", ">430", ">250", "Severe")]
for i, r in enumerate(bp, 15):
    for j, v in enumerate(r, 1):
        body(st.cell(i, j, v))
st.cell(21, 1, "Source: CPCB, National Air Quality Index (2014).").font = BODY
st.freeze_panes = "A2"

# ---------------------------------------------------------------- Stations
sn = wb.create_sheet("Stations")
sn.cell(1, 1, "Legend: YELLOW = fill in. Latitude/longitude in decimal degrees, WGS 84 "
              "(format e.g. 23.2599, 77.4126 - take the station position from MPPCB/CPCB or by "
              "placing a point in QGIS/Google Earth). LCZ at station = the LCZ class (2-17) of the "
              "100 m pixel under the station point.").font = BODY
sn.cell(1, 1).alignment = WRAP
sn.merge_cells("A1:H1")
sn.row_dimensions[1].height = 45
header(sn, 2, ["Station ID", "Station (as printed by MPPCB)", "MPPCB zone", "Latitude", "Longitude",
               "LCZ at station", "LCZ name", "Days with data (Feb + Sep 2018)"],
       [10, 34, 14, 12, 12, 12, 22, 16])
for i, (sid, name, zone) in enumerate(stations, 3):
    body(sn.cell(i, 1, sid)); body(sn.cell(i, 2, name)); body(sn.cell(i, 3, zone))
    for j in (4, 5, 6):
        c = sn.cell(i, j); body(c, BLUE, "0.0000" if j < 6 else "0"); c.fill = FILL_IN
    body(sn.cell(i, 7, f'=IFERROR(INDEX(Satellite_LCZ_Wide!$B:$B,MATCH(F{i},Satellite_LCZ_Wide!$A:$A,0)),"")'))
    body(sn.cell(i, 8, f'=COUNTIFS(Daily_Data!$A:$A,A{i},Daily_Data!$G:$G,"Measured")'), fmt="0")
sn.freeze_panes = "A3"

# ---------------------------------------------------------------- Daily_Data
dd = wb.create_sheet("Daily_Data")
cols = ["Station ID", "Station", "MPPCB zone", "Date", "Month", "Season (IMD)", "Status",
        "NO2 (µg/m³)", "SO2 (µg/m³)", "PM10 (µg/m³)", "PM2.5 (µg/m³)", "O3 8h (µg/m³)",
        "CO 8h (mg/m³)", "NH3 (µg/m³)", "AQI reported", "Category reported",
        "PM10 sub-index", "PM2.5 sub-index", "AQI recomputed", "AQI check",
        "NO2 flag", "SO2 flag", "PM10 > 24h std", "PM2.5 > 24h std", "Note"]
header(dd, 1, cols, [8, 30, 12, 11, 8, 12, 15, 9, 9, 9, 9, 9, 9, 9, 9, 14, 9, 9, 9, 11, 8, 8, 9, 9, 50])
for i, r in enumerate(rows, 2):
    vals = [r["sid"], r["station"], r["zone"], r["date"], None, None, r["status"],
            r["NO2"], r["SO2"], r["PM10"], r["PM25"], r["O3"], r["CO"], r["NH3"], r["AQI"], r["CAT"]]
    for j, v in enumerate(vals, 1):
        c = dd.cell(i, j, v)
        body(c, BLUE if 8 <= j <= 16 else BODY)
    dd.cell(i, 4).number_format = "dd-mm-yyyy"
    for j in range(8, 15):
        dd.cell(i, j).number_format = "0.00" if j == 13 else "0.0"
    dd.cell(i, 15).number_format = "0.00"
    body(dd.cell(i, 5, f'=TEXT(D{i},"mmm")'))
    body(dd.cell(i, 6, f'=IF(MONTH(D{i})<=2,"Winter",IF(MONTH(D{i})<=5,"Pre-monsoon",IF(MONTH(D{i})<=9,"Monsoon","Post-monsoon")))'))
    # CPCB sub-indices (linear interpolation within the breakpoint band)
    body(dd.cell(i, 17, f'=IF(J{i}="","",IF(J{i}<=50,J{i},IF(J{i}<=100,J{i},IF(J{i}<=250,101+(J{i}-101)*99/149,'
                        f'IF(J{i}<=350,201+(J{i}-251)*99/99,IF(J{i}<=430,301+(J{i}-351)*99/79,401+(J{i}-431)*99/69))))))'), fmt="0.00")
    body(dd.cell(i, 18, f'=IF(K{i}="","",IF(K{i}<=30,K{i}*50/30,IF(K{i}<=60,51+(K{i}-31)*49/29,IF(K{i}<=90,101+(K{i}-61)*99/29,'
                        f'IF(K{i}<=120,201+(K{i}-91)*99/29,IF(K{i}<=250,301+(K{i}-121)*99/129,401+(K{i}-251)*99/129))))))'), fmt="0.00")
    body(dd.cell(i, 19, f'=IF(AND(Q{i}="",R{i}=""),"",MAX(Q{i},R{i}))'), fmt="0.00")
    body(dd.cell(i, 20, f'=IF(OR(O{i}="",S{i}=""),"",IF(ABS(O{i}-S{i})>1,"MISMATCH","ok"))'))
    body(dd.cell(i, 21, f'=IF(H{i}="","",IF(H{i}<=4.5,"BDL?",""))'))
    body(dd.cell(i, 22, f'=IF(I{i}="","",IF(I{i}<=2,"BDL?",""))'))
    body(dd.cell(i, 23, f'=IF(J{i}="","",IF(J{i}>Standards!$C$4,1,0))'), fmt="0")
    body(dd.cell(i, 24, f'=IF(K{i}="","",IF(K{i}>Standards!$C$5,1,0))'), fmt="0")
    body(dd.cell(i, 25, r["note"]))
    if r["status"] == "Check PDF":
        for j in range(1, 26):
            dd.cell(i, j).fill = FLAG
NROW = len(rows) + 1
dd.freeze_panes = "E2"
dd.auto_filter.ref = f"A1:Y{NROW}"
dd.cell(1, 17).comment = Comment("CPCB AQI sub-index, linear interpolation inside the breakpoint band (see Standards).", "build script")
dd.cell(1, 21).comment = Comment("NO2 <= 4.5 / SO2 <= 2.0: the value repeats on many days and is probably the detection limit, not a measurement.", "build script")

# ---------------------------------------------------------------- helper for summaries
POLL = [("NO2", "H"), ("SO2", "I"), ("PM10", "J"), ("PM2.5", "K"), ("O3", "L"), ("CO (mg/m³)", "M"), ("NH3", "N")]
RNG = lambda col: f"Daily_Data!${col}$2:${col}${NROW}"


def summary_sheet(name, key_cols, key_rows, crit_cols, title):
    ws = wb.create_sheet(name)
    ws.cell(1, 1, title).font = TITLE
    hdr = key_cols + ["Samples (n)"] + [f"Mean {p}" for p, _ in POLL] + \
          ["Max PM10", "Max PM2.5", "Days PM10 > 100", "Days PM2.5 > 60", "% days PM10 > 100",
           "Mean AQI (reported)", "Days NO2 at BDL?"]
    header(ws, 3, hdr, [16] * len(key_cols) + [9] + [10] * len(POLL) + [9, 9, 10, 10, 10, 11, 10])
    k = len(key_cols)
    for i, keys in enumerate(key_rows, 4):
        for j, v in enumerate(keys, 1):
            body(ws.cell(i, j, v))
        crit = ",".join(f'{RNG(cc)},${get_column_letter(j + 1)}{i}' for j, cc in enumerate(crit_cols)) + \
               f',{RNG("G")},"Measured"'
        body(ws.cell(i, k + 1, f"=COUNTIFS({crit})"), fmt="0")
        for p, (_, col) in enumerate(POLL):
            body(ws.cell(i, k + 2 + p, f'=IFERROR(AVERAGEIFS({RNG(col)},{crit}),"")'),
                 fmt="0.00" if col == "M" else "0.0")
        c0 = k + 2 + len(POLL)
        crit_ifs = ",".join(f'{RNG(cc)},${get_column_letter(j + 1)}{i}' for j, cc in enumerate(crit_cols))
        body(ws.cell(i, c0, f'=IFERROR(_xlfn.MAXIFS({RNG("J")},{crit_ifs}),"")'), fmt="0.0")
        body(ws.cell(i, c0 + 1, f'=IFERROR(_xlfn.MAXIFS({RNG("K")},{crit_ifs}),"")'), fmt="0.0")
        body(ws.cell(i, c0 + 2, f'=SUMIFS({RNG("W")},{crit_ifs})'), fmt="0")
        body(ws.cell(i, c0 + 3, f'=SUMIFS({RNG("X")},{crit_ifs})'), fmt="0")
        nj = get_column_letter(k + 1)
        body(ws.cell(i, c0 + 4, f'=IF({nj}{i}=0,"",{get_column_letter(c0 + 2)}{i}/COUNTIFS({crit_ifs},{RNG("J")},"<>"))'), fmt="0%")
        body(ws.cell(i, c0 + 5, f'=IFERROR(AVERAGEIFS({RNG("O")},{crit}),"")'), fmt="0.0")
        body(ws.cell(i, c0 + 6, f'=COUNTIFS({crit_ifs},{RNG("U")},"BDL?")'), fmt="0")
    ws.freeze_panes = ws.cell(4, k + 1)
    return ws


months = ["Feb", "Sep"]
summary_sheet("Station_Month", ["Station ID", "Month"],
              [(s[0], m) for s in stations for m in months], ["A", "E"],
              "Ground data by station and month (formulas on Daily_Data; rain days and 'Check PDF' rows excluded)")
zs = summary_sheet("Zone_Summary", ["MPPCB zone", "Month"],
                   [(z, m) for z in ("Residential", "Commercial", "Industrial") for m in months], ["C", "E"],
                   "Ground data by MPPCB land-use zone and month")
zs.cell(2, 1, "Industrial = one station only (CETP Govindpura); Residential = 2 stations; Commercial = 3 stations.").font = BODY

# ---------------------------------------------------------------- Satellite_by_LCZ (long)
sl = wb.create_sheet("Satellite_by_LCZ")
header(sl, 1, ["LCZ", "LCZ name", "Type", "Variable", "Pollutant", "Period", "Unit",
               "Mean", "SD", "Pixels (100 m)", "Area (km²)", "Key"],
       [6, 20, 12, 30, 10, 26, 12, 11, 10, 12, 11, 30])
srows = list(csv.DictReader(open(SAT)))
for i, r in enumerate(srows, 2):
    lcz = int(r["LCZ"]); var = r["variable"]
    pol = var.split("_")[0]
    period = ("Synthetic annual (Jul 2018-Jun 2019)" if "syn2018" in var else
              "Observed Jul-Dec 2018" if "obs2018" in var else "Annual 2018")
    unit = {"CO": "mmol/m²", "NO2": "µmol/m²", "SO2": "µmol/m²", "O3": "DU",
            "PM25": "µg/m³", "AOD550": "unitless"}[pol]
    vals = [lcz, LCZ_NAMES[lcz], "Built" if lcz <= 10 else "Land cover", var, pol, period, unit,
            float(r["mean"]), float(r["stdDev"]), int(r["count"])]
    for j, v in enumerate(vals, 1):
        body(sl.cell(i, j, v), BLUE if j >= 8 else BODY)
    sl.cell(i, 8).number_format = "0.000"; sl.cell(i, 9).number_format = "0.000"
    body(sl.cell(i, 11, f"=J{i}*0.01"), fmt="0.00")
    body(sl.cell(i, 12, f'=D{i}&"|"&A{i}'))
NS = len(srows) + 1
sl.freeze_panes = "A2"
sl.auto_filter.ref = f"A1:L{NS}"
sl.cell(NS + 2, 1, "Source: Google Earth Engine export Bhopal_AQ_2018_by_LCZ.csv (script gee/bhopal_air_pollutants_2018_synthetic_annual.js). "
                   "Pixel values are bilinear-resampled from ~1 km grids: class means are smoothed, not 100 m measurements.").font = BODY

# ---------------------------------------------------------------- Satellite_LCZ_Wide
sw = wb.create_sheet("Satellite_LCZ_Wide")
wide_vars = [("NO2_umol_m2_syn2018annual", "NO2 synthetic (µmol/m²)"),
             ("CO_mmol_m2_syn2018annual", "CO synthetic (mmol/m²)"),
             ("SO2_umol_m2_syn2018annual", "SO2 synthetic (µmol/m²)"),
             ("O3_DU_syn2018annual", "O3 synthetic (DU)"),
             ("PM25_ugm3_2018", "PM2.5 2018 (µg/m³)"),
             ("AOD550_2018", "AOD 550 nm 2018"),
             ("NO2_umol_m2_obs2018JulDec", "NO2 Jul-Dec 2018 (µmol/m²)"),
             ("CO_mmol_m2_obs2018JulDec", "CO Jul-Dec 2018 (mmol/m²)"),
             ("SO2_umol_m2_obs2018JulDec", "SO2 Jul-Dec 2018 (µmol/m²)"),
             ("O3_DU_obs2018JulDec", "O3 Jul-Dec 2018 (DU)")]
header(sw, 1, ["LCZ", "LCZ name", "Type", "Area (km²)"] + [w[1] for w in wide_vars],
       [6, 20, 12, 10] + [13] * len(wide_vars))
lczs = sorted({int(r["LCZ"]) for r in srows})
for i, l in enumerate(lczs, 2):
    body(sw.cell(i, 1, l)); body(sw.cell(i, 2, LCZ_NAMES[l])); body(sw.cell(i, 3, "Built" if l <= 10 else "Land cover"))
    body(sw.cell(i, 4, f'=SUMIFS(Satellite_by_LCZ!$K:$K,Satellite_by_LCZ!$L:$L,"{wide_vars[0][0]}|"&A{i})'), GREEN, "0.00")
    for j, (v, _) in enumerate(wide_vars, 5):
        body(sw.cell(i, j, f'=IFERROR(INDEX(Satellite_by_LCZ!$H:$H,MATCH("{v}|"&A{i},Satellite_by_LCZ!$L:$L,0)),"")'),
             GREEN, "0.000" if "AOD" in v else "0.00")
last = len(lczs) + 1
for k, (lab, crit) in enumerate([("Built LCZs (area-weighted)", "Built"), ("Land-cover LCZs (area-weighted)", "Land cover")]):
    r = last + 2 + k
    body(sw.cell(r, 2, lab), BOLD); body(sw.cell(r, 3, crit))
    body(sw.cell(r, 4, f'=SUMIFS($D$2:$D${last},$C$2:$C${last},C{r})'), fmt="0.00")
    for j in range(5, 5 + len(wide_vars)):
        cl = get_column_letter(j)
        body(sw.cell(r, j, f'=SUMPRODUCT(($C$2:$C${last}=$C{r})*$D$2:$D${last}*{cl}$2:{cl}${last})/D{r}'),
             fmt="0.000" if "AOD" in wide_vars[j - 5][0] else "0.00")
r = last + 4
body(sw.cell(r, 2, "Built minus land cover"), BOLD)
for j in range(5, 5 + len(wide_vars)):
    cl = get_column_letter(j)
    body(sw.cell(r, j, f"={cl}{last + 2}-{cl}{last + 3}"), fmt="0.000" if "AOD" in wide_vars[j - 5][0] else "0.00")
body(sw.cell(last + 2, 1, ""))
sw.cell(r + 2, 1, "Area-weighted means use the pixel counts of the NO2 synthetic layer. Check the total area "
                  "(LCZ paper: 411.49 km² at 95.16 m pixels; here 100 m pixels).").font = BODY
body(sw.cell(r + 3, 2, "Total area (km²)"), BOLD)
body(sw.cell(r + 3, 4, f"=SUM(D2:D{last})"), fmt="0.00")
sw.freeze_panes = "E2"

# ---------------------------------------------------------------- Station_vs_Satellite
sv = wb.create_sheet("Station_vs_Satellite")
sv.cell(1, 1, "Ground vs satellite at the 6 stations. YELLOW = fill in from QGIS (Processing > 'Sample raster values' "
              "on the station points, using the *_syn2018_100m and PM25/AOD rasters). This is a ground comparison, not a validation.").font = BODY
sv.cell(1, 1).alignment = WRAP
sv.merge_cells("A1:N1")
sv.row_dimensions[1].height = 40
hdr = ["Station ID", "Station", "MPPCB zone", "LCZ at station",
       "Ground NO2 Feb+Sep (µg/m³)", "Ground SO2 Feb+Sep (µg/m³)", "Ground PM10 Feb+Sep (µg/m³)", "Ground PM2.5 Feb+Sep (µg/m³)",
       "Sat NO2 at pixel (µmol/m²)", "Sat SO2 at pixel (µmol/m²)", "Sat PM2.5 at pixel (µg/m³)", "Sat AOD at pixel",
       "Sat NO2 mean of station LCZ", "Sat PM2.5 mean of station LCZ"]
header(sv, 2, hdr, [9, 30, 12, 9, 12, 12, 12, 12, 12, 12, 12, 10, 13, 13])
for i, (sid, name, zone) in enumerate(stations, 3):
    sr = i  # row in Stations sheet with same order (Stations data starts row 3)
    body(sv.cell(i, 1, sid)); body(sv.cell(i, 2, name)); body(sv.cell(i, 3, zone))
    body(sv.cell(i, 4, f'=IF(Stations!F{sr}="","",Stations!F{sr})'), GREEN, "0")
    for j, col in zip(range(5, 9), ["H", "I", "J", "K"]):
        body(sv.cell(i, j, f'=IFERROR(AVERAGEIFS({RNG(col)},{RNG("A")},$A{i},{RNG("G")},"Measured"),"")'), fmt="0.0")
    for j in range(9, 13):
        c = sv.cell(i, j); body(c, BLUE, "0.000" if j == 12 else "0.00"); c.fill = FILL_IN
    body(sv.cell(i, 13, f'=IF($D{i}="","",IFERROR(INDEX(Satellite_LCZ_Wide!$E:$E,MATCH($D{i},Satellite_LCZ_Wide!$A:$A,0)),""))'), GREEN, "0.00")
    body(sv.cell(i, 14, f'=IF($D{i}="","",IFERROR(INDEX(Satellite_LCZ_Wide!$I:$I,MATCH($D{i},Satellite_LCZ_Wide!$A:$A,0)),""))'), GREEN, "0.00")
r = 10
body(sv.cell(r, 2, "Pearson r, ground vs satellite (n = 6)"), BOLD)
for j, (g, s) in zip((9, 10, 11), (("E", "I"), ("F", "J"), ("H", "K"))):
    body(sv.cell(r, j, f'=IF(COUNT({s}3:{s}8)<3,"fill in",CORREL({g}3:{g}8,{s}3:{s}8))'), fmt="0.00")
body(sv.cell(r + 1, 2, "Spearman: rank both columns with RANK.AVG and use CORREL on the ranks. With n = 6, |r| must be above about 0.81 to be significant at p < 0.05 (Spearman, two-sided); report it as indicative only."))
sv.cell(r + 1, 2).alignment = WRAP
sv.merge_cells(start_row=r + 1, start_column=2, end_row=r + 1, end_column=14)
sv.row_dimensions[r + 1].height = 30
sv.freeze_panes = "C3"

wb.move_sheet("Standards", offset=7)
wb.save(OUT)
print("saved", OUT, "rows", len(rows), "satellite rows", len(srows))
