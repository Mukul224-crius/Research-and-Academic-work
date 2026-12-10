"""Chapter SCAFFOLD (not prose) for the CRC Press chapter, in the layout of the LCZ paper.
CRC rule: AI-generated chapters are not accepted. This file holds headings, point notes with the
real numbers, real data tables, figures, equations and map placeholders. The author writes the text.
"""
import copy, pathlib, sys
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement, parse_xml

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = pathlib.Path(sys.argv[1])            # the LCZ paper docx (layout source)
OUT = ROOT / "manuscript/Bhopal_LCZ_AirQuality_CRC_Chapter_SCAFFOLD.docx"
FIG = ROOT / "figures"

doc = Document(SRC)
tbl_pr = copy.deepcopy(doc.tables[0]._tbl.tblPr)
body = doc.element.body
for el in list(body):
    if el.tag != qn("w:sectPr"):
        body.remove(el)

GREY, NOTE_BLUE, RED = RGBColor(0x59, 0x59, 0x59), RGBColor(0x1F, 0x38, 0x64), RGBColor(0xC0, 0x00, 0x00)
J = WD_ALIGN_PARAGRAPH.JUSTIFY

def para(text="", size=None, bold=None, italic=None, before=None, after=88900, indent=None,
         color=None, align=J):
    p = doc.add_paragraph(); p.alignment = align
    pf = p.paragraph_format
    if before is not None: pf.space_before = Emu(before)
    pf.space_after = Emu(after)
    if indent is not None: pf.first_line_indent = Emu(indent)
    if text:
        r = p.add_run(text); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color
    return p

def h1(t): para(t, size=12, bold=True, before=177800, after=76200)
def h2(t): para(t, bold=True, italic=True, before=114300, after=50800)

def write(t):
    """Instruction to the author (blue box style)."""
    p = para(after=50800)
    r = p.add_run("✎ WRITE (in your own words): "); r.bold = True; r.font.color.rgb = NOTE_BLUE; r.font.size = Pt(10)
    r = p.add_run(t); r.italic = True; r.font.color.rgb = NOTE_BLUE; r.font.size = Pt(10)
    shade(p, "EAF1FB")

def points(items, head="Facts and numbers to use:"):
    p = para(head, size=10, bold=True, color=GREY, after=25400)
    for it in items:
        q = para(after=25400); q.paragraph_format.left_indent = Cm(0.6)
        r = q.add_run("• " + it); r.font.size = Pt(10); r.font.color.rgb = GREY

def shade(p, hexcol):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hexcol)
    pPr.append(shd)

def caption(label, notes):
    p = para(before=50800, after=25400)
    r = p.add_run(label + " "); r.bold = True; r.font.size = Pt(10)
    r = p.add_run("[Caption – write yourself. Must mention: " + notes + "]"); r.italic = True
    r.font.size = Pt(10); r.font.color.rgb = NOTE_BLUE

def placeholder(title, lines):
    t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]
    tcPr = c._tc.get_or_add_tcPr()
    b = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:val"), "dashed"); e.set(qn("w:sz"), "12"); e.set(qn("w:color"), "C00000"); b.append(e)
    tcPr.append(b)
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), "FFF4F4"); tcPr.append(shd)
    p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(36)
    r = p.add_run("▣  INSERT YOUR MAP HERE: " + title); r.bold = True; r.font.color.rgb = RED
    for ln in lines:
        q = c.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = q.add_run(ln); r.font.size = Pt(9.5); r.font.color.rgb = GREY
    c.paragraphs[-1].paragraph_format.space_after = Pt(36)

def figure(path, label, notes, width_cm=16.0):
    p = para(align=WD_ALIGN_PARAGRAPH.CENTER, before=76200, after=25400)
    p.add_run().add_picture(str(path), width=Cm(width_cm))   # python-docx keeps true aspect ratio
    caption(label, notes)

def table(title, note, header, rows, widths=None):
    para(title, size=10, bold=True, before=127000, after=50800)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t._tbl.remove(t._tbl.tblPr); t._tbl.insert(0, copy.deepcopy(tbl_pr))
    for i, row in enumerate([header] + rows):
        for j, v in enumerate(row):
            c = t.rows[i].cells[j]; c.text = ""
            r = c.paragraphs[0].add_run(str(v)); r.font.size = Pt(9); r.bold = (i == 0)
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER if j else WD_ALIGN_PARAGRAPH.LEFT
            if widths: c.width = Cm(widths[j])
    if i: pass
    # header bottom rule
    for c in t.rows[0].cells:
        tcPr = c._tc.get_or_add_tcPr(); b = OxmlElement("w:tcBorders")
        e = OxmlElement("w:bottom"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6"); b.append(e); tcPr.append(b)
    if note: para(note, size=9, italic=True, before=25400, after=127000)

# ---------------- OMML equations (real, editable Word equation objects) ----------------
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
def mr(t, ital=True):
    sty = "" if ital else '<m:rPr><m:sty m:val="p"/></m:rPr>'
    return f'<m:r>{sty}<m:t xml:space="preserve">{t}</m:t></m:r>'
def msub(b, s): return f"<m:sSub><m:e>{b}</m:e><m:sub>{s}</m:sub></m:sSub>"
def msup(b, s): return f"<m:sSup><m:e>{b}</m:e><m:sup>{s}</m:sup></m:sSup>"
def mfrac(n, d): return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"
def msum(e): return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/><m:supHide m:val="1"/></m:naryPr>'
                     f"<m:sub>{mr('i')}</m:sub><m:sup/><m:e>{e}</m:e></m:nary>")
def paren(e): return f"<m:d><m:e>{e}</m:e></m:d>"
def equation(omml, number):
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.rows[0].cells[0].width = Cm(14.5); t.rows[0].cells[1].width = Cm(1.5)
    p = t.rows[0].cells[0].paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p._p.append(parse_xml(f'<m:oMath xmlns:m="{M}">{omml}</m:oMath>'))
    q = t.rows[0].cells[1].paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.RIGHT; q.add_run(f"({number})")

n_i, m_i, s_i, Mbar = msub(mr("n"), mr("i")), msub(mr("m"), mr("i")), msub(mr("s"), mr("i")), mr("M")
EQ1 = Mbar + mr("=", False) + mfrac(msum(n_i + m_i), msum(n_i))
EQ2 = (msub(mr("SS"), mr("B", False)) + mr("=", False) + msum(n_i + msup(paren(m_i + mr("−", False) + Mbar), mr("2", False)))
       + mr(",   ", False) + msub(mr("SS"), mr("W", False)) + mr("=", False)
       + msum(paren(n_i + mr("−1", False)) + msup(s_i, mr("2", False))))
EQ3 = (msup(mr("η"), mr("2", False)) + mr("=", False) +
       mfrac(msub(mr("SS"), mr("B", False)), msub(mr("SS"), mr("B", False)) + mr("+", False) + msub(mr("SS"), mr("W", False))))
EQ4 = (mr("d") + mr("=", False) + mfrac(msub(mr("M"), mr("built", False)) + mr("−", False) + msub(mr("M"), mr("natural", False)), mr("S"))
       + mr(",   ", False) + mr("S") + mr("=", False) +
       f"<m:rad><m:radPr><m:degHide m:val=\"1\"/></m:radPr><m:deg/><m:e>"
       + mfrac(msub(mr("SS"), mr("B", False)) + mr("+", False) + msub(mr("SS"), mr("W", False)), msum(n_i) + mr("−1", False))
       + "</m:e></m:rad>")

# ---------------- data ----------------
prof = pd.read_csv(ROOT / "data/LCZ_pollutant_wide_for_QGIS_join.csv").set_index("LCZ")
ep = pd.read_csv(ROOT / "data/LCZ_explanatory_power_2018.csv")
gm = pd.read_csv(ROOT / "data/MPPCB_station_month_means_2018.csv")
CODE = {2: "2", 3: "3", 5: "5", 6: "6", 8: "8", 9: "9", 11: "A", 12: "B", 13: "C", 14: "D", 15: "E", 16: "F", 17: "G"}

# ======================================================================= DOCUMENT
p = para(after=76200); r = p.add_run("SCAFFOLD – NOT FOR SUBMISSION AS IS. "); r.bold = True; r.font.color.rgb = RED
r = p.add_run("CRC Press does not accept AI-generated chapters. Every blue ✎ note must be replaced by your own "
              "text; grey bullets are facts and numbers from your analysis to use; red dashed boxes are where your QGIS maps go. "
              "Delete this line, all notes and all bullets before submission."); r.font.size = Pt(9.5); r.font.color.rgb = RED
shade(p, "FFF4F4")

para("[Chapter title – choose or write your own]", size=15, bold=True, after=50800)
points(["Option idea 1: local climate zones and satellite air quality in Bhopal, 2018 – which pollutants follow urban form?",
        "Option idea 2: mapping 2018 satellite air-quality signals across the Local Climate Zones of Bhopal, India",
        "Keep 'Chapter 14 – Air Quality and Pollution Mapping' theme words: satellite, mapping, urban form, Bhopal."],
       head="Title notes:")
para("Mukul Maravi*, Janki Prasad, Bikash Das", after=38100)
para("Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India",
     size=10, italic=True, after=38100)
para("*Corresponding author: [e-mail]", size=10, after=152400)

para("Abstract", bold=True, after=50800)
write("the abstract yourself (CRC rule). Structure: context (Indian cities, LCZ, satellite air quality) → aim → "
      "data and method in one sentence → main result with numbers → limitation → significance. Check the CRC word limit.")
points(["LCZ map: Demuzere et al. (2022) global 100 m map, LCZ_Filter band, nominal year 2018; 13 classes in Bhopal.",
        "Six satellite variables: TROPOMI NO2, CO, SO2, O3 (synthetic annual Jul 2018–Jun 2019), ACAG PM2.5 2018, MAIAC AOD550 2018.",
        "41,982 pixels of 100 m (≈ 419.8 km²) on the LCZ grid inside the Bhopal boundary.",
        f"NO2: LCZ class explains η² = {ep.loc[ep.pollutant=='NO2','eta2'].item():.2f} of pixel variance; built LCZs are "
        f"{ep.loc[ep.pollutant=='NO2','pct_built_vs_natural'].item():+.1f}% above land-cover LCZs (d = "
        f"{ep.loc[ep.pollutant=='NO2','d_built_minus_natural'].item():+.2f} city-wide SD).",
        "CO, PM2.5: same direction but < 1% difference; O3 total column: no LCZ signal (η² ≈ 0.05); SO2: near detection limit.",
        "MPPCB stations: PM10 above the 24 h NAAQS (100 µg/m³) at 5 of 6 stations in February 2018; all below it in September."])
para("Keywords: [4–6 keywords, e.g. Local Climate Zones; Sentinel-5P; NO2; urban air quality; Google Earth Engine; Bhopal]",
     bold=True, after=152400)

# ---- 1
h1("1. Introduction")
write("3–5 paragraphs. Funnel: urban air pollution in Indian cities → why urban form matters for pollutant "
      "sources and dispersion → LCZ scheme as a standard description of urban form → satellite air-quality "
      "products and their scale limits → gap: few studies link LCZ classes and multi-pollutant satellite data in "
      "Indian Tier-2 cities, none for Bhopal → aim and questions.")
points(["Reuse (rewrite, do not copy) the LCZ background from your LCZ paper: Stewart & Oke (2012), Bechtel et al. (2015), Demuzere et al. (2019, 2022).",
        "Bhopal LCZ studies already cited in your LCZ paper: Mistry & Mehrotra (2023, 2025a, 2026); Dwivedi & Soni (2026).",
        "Add 2–4 references on LCZ and air pollution and on TROPOMI NO2 over Indian cities – find and read them yourself; verify every DOI.",
        "Suggested questions: (Q1) How do six satellite air-quality variables differ between LCZ classes in Bhopal in 2018? "
        "(Q2) How much of each variable's spatial variance is associated with LCZ class? (Q3) How do station observations compare?"])

# ---- 2
h1("2. Study area")
write("1–2 paragraphs: location, population, climate seasons (relevant for the February vs September station contrast), "
      "lakes, main land uses, industrial area (Govindpura). Shorten the study-area text of your LCZ paper and rewrite it.")
points(["Boundary: 'Reproject' polygon, area printed in GEE ≈ 412.05 km²; LCZ paper reports 411.49 km² of valid LCZ pixels.",
        "13 LCZ classes present: 2, 3, 5, 6, 8, 9, A, B, C, D, E, F, G; D (low plants, 152.5 km²) and 6 (open low-rise, 133.2 km²) dominate."])
placeholder("Fig. 1 – Study area and LCZ map of Bhopal (2018)",
            ["Reuse the LCZ map figure from your LCZ paper (standard LCZ colours) + India/MP locator inset.",
             "Add the six MPPCB station locations as points (S1–S6) if you have their coordinates.",
             "Export from QGIS at 600 dpi (colour), legible legend, scale bar, north arrow, no metadata text inside the map."])
caption("Fig. 1.", "data source and year of the LCZ map (Demuzere et al., 2022, nominal 2018), CRS EPSG:32643, station symbols")

# ---- 3
h1("3. Data and methods")
h2("3.1. Local Climate Zone data")
write("describe the LCZ layer exactly: product, band, year, native ~100 m grid and the 95.16 m cell after reprojection "
      "(QGIS layer) vs the 100 m grid used in GEE. State once that the class means in this chapter were computed on the 100 m GEE grid.")
points(["GEE asset: RUB/RUBCLIM/LCZ/global_lcz_map/latest, band LCZ_Filter. Dataset DOI 10.5281/zenodo.6364594; article DOI 10.5194/essd-14-3835-2022 (cite both, separately).",
        "Your QGIS LCZ_Clipped.tif: 95.1595 m cells, EPSG:32643, codes 0–17 (0 = background, excluded). Pixel counts match Table 1 of the LCZ paper (LCZ 6 = 14,741; LCZ 14 = 16,184).",
        "Esri LULC 2017 is NOT used in this chapter (it was only the cross-check map of the LCZ paper)."])
h2("3.2. Satellite air-quality data")
write("one paragraph per product group (TROPOMI gases; PM2.5; AOD) and refer to Table 1. Explain why PM10 is not mapped.")
table("Table 1. Satellite air-quality products used (all accessed in Google Earth Engine)",
      "Note: TROPOMI L3 products are gridded in GEE at ~0.01° (≈1.1 km); the instrument footprint in 2018 was ~3.5 × 7 km. "
      "Write the access date. PM2.5 product version and DOI: check the provider page before citing.",
      ["Variable", "Collection / band", "Native grid", "Period used", "Unit (conversion)"],
      [["NO2 (tropospheric column)", "COPERNICUS/S5P/OFFL/L3_NO2 · tropospheric_NO2_column_number_density", "~1.1 km (L3)", "Jul 2018–Jun 2019", "µmol m⁻² (×10⁶)"],
       ["CO (total column)", "COPERNICUS/S5P/OFFL/L3_CO · CO_column_number_density", "~1.1 km (L3)", "Jul 2018–Jun 2019", "mmol m⁻² (×10³)"],
       ["SO2 (total column)", "S5P NRTI (to 4 Dec 2018) + OFFL L3_SO2 · SO2_column_number_density", "~1.1 km (L3)", "Jul 2018–Jun 2019 (no data Jul–Sep 2018)", "µmol m⁻² (×10⁶)"],
       ["O3 (total column)", "S5P NRTI (to 7 Sep 2018) + OFFL L3_O3 · O3_column_number_density", "~1.1 km (L3)", "Jul 2018–Jun 2019", "DU (×2241.15)"],
       ["PM2.5 (surface)", "projects/sat-io/open-datasets/GLOBAL-SATELLITE-PM25/ANNUAL (WashU ACAG)", "0.01°", "2018 annual", "µg m⁻³"],
       ["AOD 550 nm", "MODIS/061/MCD19A2_GRANULES · Optical_Depth_055 (QA best, ×0.001)", "1 km", "Jan–Dec 2018", "unitless"]],
      widths=[3.0, 6.2, 2.0, 2.8, 2.4])
h2("3.3. Building a 2018 annual composite for the TROPOMI gases")
write("explain why a 'synthetic 2018 annual' was needed (Sentinel-5P data start mid-2018) and how it was built "
      "(12 monthly means, Jul–Dec 2018 + Jan–Jun 2019, equal weight per month). Say that a strictly-2018 Jul–Dec mean was also computed as a check.")
points(["NO2 and CO OFFL start 28 Jun 2018; O3 NRTI 10 Jul 2018 (OFFL 8 Sep 2018); SO2 NRTI 10 Jul 2018 (OFFL 5 Dec 2018).",
        "SO2 has no scenes for Jul, Aug and Sep 2018 over Bhopal → its annual mean uses 9 months; its 'Jul–Dec 2018' check is really Oct–Dec.",
        "Never call the synthetic annual 'observed 2018'."])
h2("3.4. Resampling and alignment to the LCZ grid")
write("bilinear resampling set on each source image before compositing; exports on the 100 m EPSG:32643 grid clipped to the boundary; "
      "no reprojection or resampling in QGIS. State plainly that resampling does not add 100 m detail (refer to Fig. 2).")
placeholder("Fig. 2 – Resampling: native TROPOMI NO2 pixels vs 100 m grid",
            ["(a) FINAL_Bhopal_NO2_syn2018_native   (b) FINAL_Bhopal_NO2_syn2018_100m – same user-defined min/max",
             "(c) zoom on the city centre: NO2_native_pixels_bhopal outlines (grey, 0.2 mm) over LCZ_Clipped",
             "Your QGIS print layout 'Fig_Resampling', 600 dpi PNG."])
caption("Fig. 2.", "native ~1.1 km grid vs bilinear 100 m; one satellite pixel spans several LCZ classes (panel c)")
h2("3.5. Zonal statistics by LCZ class")
write("explain the grouped zonal statistics in GEE (mean, SD, count per LCZ class), the area-weighted city mean (Eq. 1), "
      "the variance decomposition and η² (Eqs. 2–3) and the standardized built-vs-natural difference (Eq. 4). Define every symbol. "
      "State once that pixels are spatially autocorrelated, so η² and d are descriptive and no significance test is reported.")
equation(EQ1, 1)
equation(EQ2, 2)
equation(EQ3, 3)
equation(EQ4, 4)
points(["nᵢ, mᵢ, sᵢ = pixel count, mean and SD of LCZ class i (from the GEE export); M = area-weighted city mean.",
        "η² = share of the total pixel variance that lies between LCZ classes (0 = class tells nothing, 1 = class explains everything).",
        "Built = LCZ 2, 3, 5, 6, 8, 9; natural/land-cover = LCZ A–G (11–17). S = city-wide pixel SD of the variable.",
        "Python script: scripts/make_advanced_figures.py; tables: data/LCZ_explanatory_power_2018.csv."], head="Symbols and sources:")
h2("3.6. Ground observations")
write("MPPCB manual monitoring stations, months available (February and September 2018), variables, how the values were "
      "taken from the MPPCB monthly AQI reports, checks done (AQI recomputed from PM10/PM2.5 with CPCB breakpoints; "
      "below-detection values). Call the comparison a 'ground comparison', not validation.")
points(["6 stations: Paryawaran Parisar (residential), Civil Hospital Bairagarh, Mrignayani Hamidia Road, University Hoshangabad Road (commercial), "
        "Kolar Thana (residential), CETP Govindpura (industrial).",
        "175 station-days pasted; rain days and one incomplete row (S6, 23.02.2018) excluded; AQI mismatches flagged at S3 27.02, 28.02 and S4 09.02 (not altered).",
        "NO2 = 4.5 and SO2 = 2.0 recur → likely below-detection reporting; state how you treat them.",
        "Indian NAAQS 2009, 24 h: PM10 100, PM2.5 60, NO2 80, SO2 80 µg/m³ (cite the CPCB 2009 notification)."])
placeholder("Fig. 3 – Workflow diagram (optional)",
            ["GEE (LCZ + 6 products) → monthly/annual composites → bilinear resample → 100 m LCZ grid → grouped zonal statistics → η², d → maps (QGIS) + ground comparison",
             "Draw it yourself (draw.io / PowerPoint) or ask for one; 600 dpi."])

# ---- 4
h1("4. Results")
h2("4.1. Spatial patterns of the six variables")
write("describe each map in 1–3 sentences: where values are high/low, the range, and what is real vs a retrieval artefact. "
      "Do not over-interpret O3, SO2 or AOD near water.")
placeholder("Fig. 4 – Six 100 m maps (3 × 2 layout)",
            ["NO2 · CO · SO2 · O3 · PM2.5 · AOD550 (AOD550_2018_100m_nowater)",
             "YlOrRd, cumulative cut 2–98%, Reproject outline, one legend per panel with units, panel letters (a)–(f), 600 dpi."])
caption("Fig. 4.", "period of each layer (synthetic annual vs 2018), units, O3 range 262.97–263.44 DU below retrieval uncertainty, "
        "SO2 9 months, AOD water masked and lake-shore pixels unreliable")
h2("4.2. Air-quality values by LCZ class")
write("lead the reader through Table 2: which classes are highest/lowest for each variable; note the small samples of LCZ 2 and 5.")
rows = []
for z in prof.index:
    r = prof.loc[z]
    rows.append([f"{CODE[z]}  {r.LCZ_name.split(' ',1)[1]}", f"{r.area_km2:.2f}", f"{r.NO2:.2f}", f"{r.CO:.2f}",
                 f"{r.SO2:.1f}", f"{r.O3:.2f}", f"{r.PM25:.2f}", f"{r.AOD550:.3f}"])
table("Table 2. Mean of each satellite variable by LCZ class, Bhopal 2018 (100 m grid)",
      "Note: area from the 100 m GEE grid inside the boundary (differs slightly from the 95.16 m counts of the LCZ paper). "
      "SDs in data/LCZ_pollutant_profile_2018.csv. Units: NO2, SO2 µmol m⁻²; CO mmol m⁻²; O3 DU; PM2.5 µg m⁻³; AOD unitless.",
      ["LCZ", "Area (km²)", "NO2", "CO", "SO2", "O3", "PM2.5", "AOD550"], rows,
      widths=[3.6, 1.7, 1.6, 1.6, 1.6, 1.8, 1.6, 1.6])
h2("4.3. How much of the variation follows LCZ class?")
write("present Fig. 5 and Table 3. Main message: NO2 has by far the strongest LCZ association; CO and PM2.5 point in the same "
      "direction but the differences are below 1%; O3 and AOD show no LCZ signal; SO2 shows a reversed pattern that you attribute to retrieval noise.")
figure(FIG / "Fig_A_LCZ_explanatory_power.png", "Fig. 5.",
       "what η² and d mean in one line each; built = LCZ 2–9, natural = A–G; pixels autocorrelated, descriptive only")
table("Table 3. LCZ association metrics for the six variables",
      "Note: η² from Eqs. (2)–(3); d from Eq. (4); % = (built − natural)/natural.",
      ["Variable", "City mean", "City SD", "η²", "Built mean", "Natural mean", "d (SD units)", "Built vs natural (%)"],
      [[r.pollutant, f"{r.city_mean:.3f}", f"{r.city_sd:.3f}", f"{r.eta2:.3f}", f"{r.built_mean:.3f}", f"{r.natural_mean:.3f}",
        f"{r.d_built_minus_natural:+.2f}", f"{r.pct_built_vs_natural:+.2f}"] for r in ep.sort_values("eta2", ascending=False).itertuples()],
      widths=[1.8, 1.8, 1.6, 1.3, 2.0, 2.0, 2.0, 2.4])
h2("4.4. Multi-pollutant profiles of LCZ classes")
write("describe Fig. 6: the clustering separates the built classes (6, 2, 8, 3, 5) from the vegetated/bare/water classes; "
      "NO2 is the column that drives the separation. Mention that LCZ 2 and 5 are tiny.")
figure(FIG / "Fig_B_LCZ_fingerprint_matrix.png", "Fig. 6.",
       "dot colour = standardized class anomaly, dot area = class area, Ward clustering on six anomalies, columns ordered by η²")
h2("4.5. NO2 by LCZ: pixel map vs class-mean map")
write("compare the 100 m NO2 map with the LCZ class-mean NO2 map; similar patterns = LCZ explains NO2. Note that the class-mean "
      "maps for O3, CO and PM2.5 did NOT resemble their pixel maps (state this as a result; optionally show them in the supplement).")
placeholder("Fig. 7 – NO2: (a) 100 m map, (b) LCZ class-mean map (LCZ NO2 layer)",
            ["(a) FINAL_Bhopal_NO2_syn2018_100m   (b) LCZ_AQ_2018 graduated on NO2, Natural Breaks, 5 classes, precision 1",
             "Same extent and scale for both panels, 600 dpi."])
caption("Fig. 7.", "panel (b) assigns each patch its class mean, so within-class variation is hidden")
h2("4.6. Ground observations")
write("describe Fig. 8 and Table 4: seasonal contrast, the cleanest station, exceedances of the 24 h NAAQS, low NO2/SO2. "
      "Then say what can and cannot be compared with the satellite layers (6 stations, 2 months, point vs 1 km).")
figure(FIG / "Fig_C_ground_Feb_Sep.png", "Fig. 8.",
       "MPPCB source and months, NAAQS 24 h lines, station zones, monthly means (not annual)")
grow = []
for (sid, stn, zone), s in gm.groupby(["sid", "station", "zone"]):
    s = s.set_index("month")
    def g(k, mo): return f"{s.loc[mo, k]:.1f}" if mo in s.index else "–"
    grow.append([f"{sid} {stn}", zone, g("PM10_mean", "Feb"), g("PM10_mean", "Sep"), g("PM25_mean", "Feb"),
                 g("PM25_mean", "Sep"), g("NO2_mean", "Feb"), g("NO2_mean", "Sep"),
                 f"{int(s.loc['Feb','PM10_count'])}/{int(s.loc['Sep','PM10_count'])}"])
table("Table 4. Monthly mean concentrations at MPPCB stations, Bhopal 2018 (µg m⁻³)",
      "Note: rain days and one incomplete row excluded; NO2 values of 4.5 likely below-detection reports (included).",
      ["Station", "Zone", "PM10 Feb", "PM10 Sep", "PM2.5 Feb", "PM2.5 Sep", "NO2 Feb", "NO2 Sep", "n Feb/Sep"], grow,
      widths=[3.6, 1.9, 1.3, 1.3, 1.4, 1.4, 1.3, 1.3, 1.5])
points(["Optional: sample the 100 m rasters at the station points (QGIS 'Sample raster values') and fill Station_vs_Satellite in the Excel workbook. "
        "With n = 6, Spearman |ρ| > ~0.81 is needed for p < 0.05 – report as descriptive."])

# ---- 5
h1("5. Discussion")
write("interpret, do not repeat results. Suggested order: (1) why NO2 follows urban form (short lifetime, traffic/industrial "
      "sources in built LCZs); (2) why CO and PM2.5 are spatially uniform at this scale (long lifetime, regional mixing, ~1 km products); "
      "(3) why total-column O3 cannot show urban form; (4) the reversed SO2 pattern as retrieval noise; (5) AOD surface effects over water/vegetation; "
      "(6) what the ground data add (strong seasonality; satellites annual vs stations monthly); (7) value for Bhopal planning and for "
      "LCZ-based screening in other Indian cities. Compare with published LCZ–air-quality studies you cite.")
h2("5.1. Limitations")
points(["Scale mismatch: ~1.1 km gridded TROPOMI (3.5 × 7 km footprint) vs 100 m LCZ; resampling smooths, it does not add detail.",
        "Synthetic annual (Jul 2018–Jun 2019) for the gases; SO2 only 9 months.",
        "Column amounts (NO2, CO, SO2, O3) are not surface concentrations; only PM2.5 is a surface estimate (model-based).",
        "No gridded PM10 for 2018; AOD is not PM10.",
        "Spatial autocorrelation: η² and d are descriptive; no significance tests.",
        "LCZ 2 and 5 cover < 0.4 km² each; their means are unstable.",
        "Ground data: 6 stations, 2 months, manual sampling; not a validation sample."],
       head="Points to cover (write as connected text, state each once):")
h1("6. Conclusions")
write("3–5 sentences answering Q1–Q3 directly, one sentence on limits, one on next steps (e.g. TROPOMI 2019+ at 5.5 × 3.5 km, "
      "more station months, surface NO2 models, LCZ-based monitoring network design).")

h1("Declarations")
write("acknowledgments, funding, conflict of interest, data and code availability. Only say code/data are available if you "
      "actually share them (e.g. GitHub/Zenodo: GEE script, Python scripts, CSV tables). Check CRC's policy on disclosing AI-assisted "
      "tools (analysis/figures) and follow it.")

h1("References")
write("keep only references you actually cite; format in the CRC style. Every DOI below marked [verify] must be checked on the publisher page before use.")
refs = [
 "Bechtel, B., et al. (2015). Mapping local climate zones for a worldwide database of the form and function of cities. ISPRS International Journal of Geo-Information, 4(1), 199–219. https://doi.org/10.3390/ijgi4010199",
 "Demuzere, M., Bechtel, B., Middel, A., & Mills, G. (2019). Mapping Europe into local climate zones. PLOS ONE, 14(4), e0214474. https://doi.org/10.1371/journal.pone.0214474",
 "Demuzere, M., et al. (2022). A global map of local climate zones to support earth system modelling and urban-scale environmental science. Earth System Science Data, 14(8), 3835–3873. https://doi.org/10.5194/essd-14-3835-2022",
 "Demuzere, M., et al. (2022). Global map of Local Climate Zones [Data set]. Zenodo. https://doi.org/10.5281/zenodo.6364594",
 "Stewart, I. D., & Oke, T. R. (2012). Local climate zones for urban temperature studies. Bulletin of the American Meteorological Society, 93(12), 1879–1900. https://doi.org/10.1175/BAMS-D-11-00019.1",
 "Mistry, R., & Mehrotra, S. (2023). Spatio-temporal variation of the daytime surface temperature in local climate zones, forming cool island in Bhopal. Journal of the Indian Society of Remote Sensing, 51, 713–731. https://doi.org/10.1007/s12524-022-01658-w",
 "Veefkind, J. P., et al. (2012). TROPOMI on the ESA Sentinel-5 Precursor. Remote Sensing of Environment, 120, 70–83. https://doi.org/10.1016/j.rse.2011.09.027 [verify]",
 "van Donkelaar, A., et al. (2021). Monthly global estimates of fine particulate matter and their uncertainty. Environmental Science & Technology, 55(22), 15287–15300. https://doi.org/10.1021/acs.est.1c05309 [verify; confirm which ACAG version the GEE collection holds]",
 "Lyapustin, A., Wang, Y., Korkin, S., & Huang, D. (2018). MODIS Collection 6 MAIAC algorithm. Atmospheric Measurement Techniques, 11, 5741–5765. https://doi.org/10.5194/amt-11-5741-2018 [verify]",
 "Central Pollution Control Board (2009). National Ambient Air Quality Standards. Notification, Gazette of India, 18 November 2009. [add official link]",
 "Gorelick, N., et al. (2017). Google Earth Engine: Planetary-scale geospatial analysis for everyone. Remote Sensing of Environment, 202, 18–27. https://doi.org/10.1016/j.rse.2017.06.031 [verify]",
 "[Add: LCZ and air-quality studies; TROPOMI NO2 over Indian cities – found and read by you]",
]
for rf in refs:
    q = para(rf, size=10, after=50800); q.paragraph_format.left_indent = Cm(0.6); q.paragraph_format.first_line_indent = Cm(-0.6)

h1("Supplementary material (optional)")
figure(FIG / "Fig_LCZ_pollutant_heatmap.png", "Fig. S1.", "% difference from the area-weighted city mean, colour capped at ±15%", width_cm=12.5)
figure(FIG / "Fig_LCZ_pollutant_bars.png", "Fig. S2.", "mean ± 1 SD per class; zoomed y-axes", width_cm=13.5)
placeholder("Fig. S3 – LCZ class-mean maps for CO, SO2, O3, PM2.5, AOD (LCZ_AQ_2018 layers)",
            ["Shows that these maps do not reproduce their pixel maps (except partly NO2) – supports Section 4.5."])

# strip identifying core properties
cp = doc.core_properties; cp.author = ""; cp.last_modified_by = ""; cp.title = "Chapter scaffold"; cp.comments = ""
doc.save(OUT); print("saved", OUT)
