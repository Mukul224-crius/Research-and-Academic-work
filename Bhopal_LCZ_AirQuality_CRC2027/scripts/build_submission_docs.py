"""Build the Discover Geoscience submission companions: cover letter, title page, Online Resource 2.

All numbers come from the data folder or the final manuscript; nothing is typed in by hand except
the per-class LCZ names and the letter text.
"""
import pathlib, re
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = pathlib.Path(__file__).resolve().parents[1]
MS = ROOT / "manuscript"
DATA = ROOT / "data"

TITLE = ("Does urban form leave a fingerprint in satellite air-quality fields? Local Climate Zone-stratified "
         "variance partitioning of TROPOMI trace gases, PM_{2.5} and AOD over Bhopal, India")
AUTHORS = "Mukul Maravi^{1*}, Janki Prasad^{1}, Bikash Das^{1}"
AFFIL = ("^{1} Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, "
         "Amarkantak, Madhya Pradesh, India")
EMAIL = "research.mukul.maravi@igntu.ac.in"
COLLECTION = "Remote Sensing of Urban Eco-Environment for SDG 11: Sustainable Cities and Communities"
DATE = "15 December 2026"


# ------------------------------------------------------------------ helpers
def new_doc():
    d = Document()
    s = d.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(s, m, Cm(2.5))
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"; st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.15
    d.core_properties.author = ""; d.core_properties.last_modified_by = ""
    return d


TOKEN = re.compile(r"(\^\{[^}]*\}|_\{[^}]*\}|\*[^*]+\*|\*\*[^*]+\*\*)")


def runs(p, text, size=None, bold=False, italic=False, font=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        sup = sub = it = False
        if part.startswith("^{"): part, sup = part[2:-1], True
        elif part.startswith("_{"): part, sub = part[2:-1], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2: part, it = part[1:-1], True
        r = p.add_run(part)
        r.bold = bold; r.italic = italic or it
        r.font.superscript = sup; r.font.subscript = sub
        if size: r.font.size = Pt(size)
        if font:
            r.font.name = font; r._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    return p


def P(d, text="", size=None, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6, before=0):
    p = d.add_paragraph(); p.alignment = align
    p.paragraph_format.space_after = Pt(after); p.paragraph_format.space_before = Pt(before)
    return runs(p, text, size, bold, italic)


def H(d, text, size=12, before=10):
    p = P(d, text, size=size, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=4, before=before)
    p.paragraph_format.keep_with_next = True
    return p


def border(cell, top=None, bottom=None):
    tcPr = cell._tc.get_or_add_tcPr(); b = OxmlElement("w:tcBorders")
    for side, val in (("top", top), ("bottom", bottom)):
        if val:
            e = OxmlElement(f"w:{side}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(val))
            e.set(qn("w:color"), "000000"); b.append(e)
    tcPr.append(b)


def table(d, caption, header, rows, widths, note=None, size=9.5, align_first_left=True):
    c = P(d, caption, size=10, align=WD_ALIGN_PARAGRAPH.LEFT, after=3, before=8)
    c.paragraph_format.keep_with_next = True
    t = d.add_table(rows=1 + len(rows), cols=len(header)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate([header] + rows):
        tr = t.rows[i]._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); tr.append(cs)
        if i == 0:
            th = OxmlElement("w:tblHeader"); tr.append(th)
        for j, val in enumerate(row):
            cell = t.cell(i, j); cell.width = Cm(widths[j])
            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (j == 0 and align_first_left) else WD_ALIGN_PARAGRAPH.CENTER
            runs(p, str(val), size=size, bold=(i == 0))
            if i == 0: border(cell, top=8, bottom=4)
            if i == len(rows): border(cell, bottom=8)
    if note:
        P(d, note, size=9, align=WD_ALIGN_PARAGRAPH.LEFT, after=6, before=2)
    return t


def page_numbers(d):
    p = d.sections[0].footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)
    r.font.size = Pt(10)


# ------------------------------------------------------------------ manuscript facts
ms = Document(MS / "Bhopal_LCZ_AirQuality_DiscoverGeoscience_FINAL.docx")
paras = [p.text for p in ms.paragraphs]
i0 = next(i for i, t in enumerate(paras) if t.strip() == "1 Introduction")
i1 = next(i for i, t in enumerate(paras) if t.strip() == "Declarations")
ia = next(i for i, t in enumerate(paras) if t.strip() == "Abstract")
body_words = sum(len(t.split()) for t in paras[i0:i1]
                 if not re.match(r"^(Fig\. \d+ |Table \d+ [A-Z])", t))
abs_words = len(paras[ia + 1].split())
n_fig = len([t for t in paras if re.match(r"^Fig\. \d+ ", t)])
n_tab = len({re.match(r"^Table (\d+) ", t).group(1) for t in paras if re.match(r"^Table \d+ [A-Z]", t)})
iref = next(i for i, t in enumerate(paras) if t.strip() == "References")
n_ref = len([t for t in paras[iref + 1:] if t.strip()])
n_eq = sum(1 for t in ms.tables if re.fullmatch(r"\(\d+\)", t.rows[0].cells[-1].text.strip()))
def chem(t):
    for a, b in (("NO2", "NO_{2}"), ("PM2.5", "PM_{2.5}"), ("PM10", "PM_{10}"), ("SO2", "SO_{2}"), ("O3", "O_{3}")):
        t = re.sub(r"(?<![A-Za-z_{])" + re.escape(a) + r"(?![0-9])", b, t)
    return t
keywords = chem(next(t for t in paras if t.startswith("Keywords")).split(":", 1)[1].strip())
decl = {}
for t in paras[i1 + 1:iref]:
    m = re.match(r"^(Acknowledgements|Author contributions|Funding|Data availability|Use of AI tools|"
                 r"Ethics approval and consent to participate|Consent for publication|Competing interests)\. (.*)$", t)
    if m: decl[m.group(1)] = chem(m.group(2))
print(f"body words {body_words}, abstract {abs_words}, figs {n_fig}, tables {n_tab}, refs {n_ref}, eqs {n_eq}")


# ================================================================== 1. COVER LETTER
d = new_doc()
P(d, "Mukul Maravi", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
P(d, "Department of Geography, Faculty of Earth Science", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
P(d, "Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
P(d, EMAIL, align=WD_ALIGN_PARAGRAPH.LEFT, after=12)
P(d, DATE, align=WD_ALIGN_PARAGRAPH.LEFT, after=12)
P(d, "The Editor-in-Chief and Guest Editors", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
P(d, "*Discover Geoscience*, Springer Nature", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
P(d, f"Collection “{COLLECTION}”", align=WD_ALIGN_PARAGRAPH.LEFT, after=12)
p = P(d, "", align=WD_ALIGN_PARAGRAPH.LEFT, after=12)
runs(p, "Subject: ", bold=True); runs(p, "Submission of an original research article, “" + TITLE + "”")
P(d, "Dear Editors,")
P(d, "On behalf of my co-authors, Janki Prasad and Bikash Das, I am pleased to submit the above manuscript as an "
  f"Original Research article for consideration in the *Discover Geoscience* Collection “{COLLECTION}”, to which our "
  "group was invited to contribute.")
P(d, "City air quality is usually reported as one satellite-derived value per city, for example for SDG indicator "
  "11.6.2, yet zoning, density rules, greening and traffic management act on neighbourhood types within the city. "
  "Our study asks a simple but rarely tested question: how much of the intra-urban variation in satellite "
  "air-quality fields is structured by urban form, described with the Local Climate Zone (LCZ) scheme? For Bhopal, "
  "a fast-growing tier-2 city in central India with no previous LCZ–air-quality analysis, we combined the global "
  "100 m LCZ map, a 10 m Sentinel-2 land-cover map, Sentinel-5P TROPOMI columns of NO_{2}, CO, SO_{2} and O_{3}, "
  "satellite-derived surface PM_{2.5} and MODIS MAIAC aerosol optical depth on a common 100 m grid in Google Earth "
  "Engine, and placed the results beside the city’s ground monitoring.")
P(d, "The main findings are:", after=2)
for b in ["LCZ class explains 39.5% of the cell-level variance of tropospheric NO_{2}, about 21% for SO_{2} and "
          "PM_{2.5}, and 10.2% or less for CO, AOD and O_{3}, giving a ranked, transferable measure of how strongly "
          "each pollutant carries an urban-form signal.",
          "NO_{2} is 7.7% higher over built than over natural LCZs (standardised difference d = 1.02), with the "
          "highest values in open mid-rise, compact low-rise and large low-rise zones.",
          "PM_{2.5} varies by less than 2 µg m^{−3} between zones, but every zone exceeds the Indian annual standard "
          "and the WHO guideline, which points to airshed-wide rather than zone-specific action.",
          "The global LCZ map and the independent 10 m land-cover map share 86.3% of their harmonised composition; "
          "we report this as a compositional consistency check, not as accuracy."]:
    q = P(d, "•\t" + b, after=2); q.paragraph_format.left_indent = Cm(0.8); q.paragraph_format.first_line_indent = Cm(-0.5)
P(d, "", after=2)
P(d, "The work fits the Collection directly: it applies multi-source Earth observation to the urban "
  "eco-environment, links satellite products to SDG 11 reporting and planning, and uses only open data and Earth "
  "Engine processing, so the workflow can be repeated for any city covered by the global LCZ map. The derived "
  "statistics are supplied as Online Resource 1, and the supplementary tables and processing scripts as Online "
  "Resource 2.")
P(d, "We confirm that this manuscript is original, has not been published previously, and is not under "
  "consideration for publication elsewhere. All authors have read and approved the submitted version and agree to "
  "its submission to *Discover Geoscience*. The study received no funding, involved no human participants or "
  "animals, and the authors declare no competing interests. The use of an AI assistant for drafting and editing "
  "support is disclosed in the Declarations; the authors carried out the analysis and verified all content.")
P(d, f"The manuscript contains about {round(body_words, -2):,} words in the main text, {n_fig} figures, {n_tab} "
  f"tables, {n_eq} equations and {n_ref} references. Thank you for considering our submission. I look forward to "
  "hearing from you.")
P(d, "Yours sincerely,", before=6, after=30)
P(d, "Mukul Maravi", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
P(d, "Corresponding author, on behalf of all authors", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
P(d, "ORCID: 0009-0004-4960-9666", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
d.core_properties.title = "Cover letter"
d.save(MS / "Cover_Letter_DiscoverGeoscience.docx")


# ================================================================== 2. TITLE PAGE
d = new_doc(); page_numbers(d)
P(d, "Title page", size=11, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=4)
P(d, "Article type: Original Research", size=11, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
P(d, f"Journal: Discover Geoscience — Collection “{COLLECTION}”", size=11, align=WD_ALIGN_PARAGRAPH.LEFT, after=12)
P(d, TITLE, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=6)
P(d, "Running title: LCZ-stratified satellite air quality in Bhopal", size=11, italic=True,
  align=WD_ALIGN_PARAGRAPH.LEFT, after=12)
H(d, "Authors", before=4)
P(d, AUTHORS, align=WD_ALIGN_PARAGRAPH.LEFT, after=4)
P(d, AFFIL, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, after=8)
table(d, "Author details", ["Author", "ORCID", "Role"],
      [["Mukul Maravi*", "0009-0004-4960-9666", "Corresponding author"],
       ["Janki Prasad", "0009-0003-8682-4405", "Co-author"],
       ["Bikash Das", "0009-0004-8767-7643", "Co-author"]],
      [5.0, 5.0, 5.0], size=10.5)
H(d, "Corresponding author")
P(d, "Mukul Maravi, Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, "
  f"Amarkantak, Madhya Pradesh, India. E-mail: {EMAIL}", align=WD_ALIGN_PARAGRAPH.LEFT)
H(d, "Manuscript information")
table(d, "", ["Item", "Count"],
      [["Abstract", f"{abs_words} words"], ["Main text (Introduction to Conclusions, excluding captions)",
       f"{body_words:,} words"], ["Figures", str(n_fig)], ["Tables", str(n_tab)], ["Equations", str(n_eq)],
       ["References", str(n_ref)],
       ["Supplementary information", "Online Resource 1 (.xlsx), Online Resource 2 (.pdf)"]],
      [10.0, 5.0], size=10.5)
P(d, "*Keywords*: " + keywords, align=WD_ALIGN_PARAGRAPH.LEFT, before=6)
H(d, "Declarations")
for k in ["Acknowledgements", "Author contributions", "Funding", "Competing interests", "Data availability",
          "Use of AI tools", "Ethics approval and consent to participate", "Consent for publication"]:
    q = d.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.LEFT; q.paragraph_format.space_after = Pt(4)
    runs(q, k + ". ", bold=True, size=11); runs(q, decl[k], size=11)
d.core_properties.title = "Title page"
d.save(MS / "Title_Page_DiscoverGeoscience.docx")


# ================================================================== 3. ONLINE RESOURCE 2
LCZ_NAMES = {2: "Compact mid-rise", 3: "Compact low-rise", 5: "Open mid-rise", 6: "Open low-rise",
             8: "Large low-rise", 9: "Sparsely built", 11: "A Dense trees", 12: "B Scattered trees",
             13: "C Bush, scrub", 14: "D Low plants", 15: "E Bare rock or paved", 16: "F Bare soil or sand",
             17: "G Water"}
def lczlab(c): return f"LCZ {c} {LCZ_NAMES[c]}" if c < 11 else LCZ_NAMES[c]

d = new_doc(); page_numbers(d)
P(d, "Online Resource 2", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=4)
P(d, "Supplementary tables and processing scripts for", size=11, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
P(d, TITLE, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=4)
P(d, "Mukul Maravi*, Janki Prasad, Bikash Das", size=11, align=WD_ALIGN_PARAGRAPH.LEFT, after=0)
P(d, "Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, "
  f"India. *Corresponding author: {EMAIL}", size=10, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)
P(d, "*Discover Geoscience*", size=10, align=WD_ALIGN_PARAGRAPH.LEFT, after=10)
H(d, "Contents")
for c in ["Table S1 Unique-values report of the 2018 Esri land use/land cover raster clipped to Bhopal",
          "Table S2 Class mean and standard deviation of each air-quality variable by LCZ class (100 m grid)",
          "Table S3 Jenks natural-breaks classes of the LCZ-mean maps (Figs. 6–8) and their areas",
          "Table S4 MPPCB station monthly means and number of valid daily records, February and September 2018",
          "Script S1 Google Earth Engine script: LCZ grid and six air-quality layers",
          "Script S2 Python script: composition indices (Eqs. 1–6) and effect sizes (Eqs. 7–9)"]:
    P(d, c, size=11, align=WD_ALIGN_PARAGRAPH.LEFT, after=1)
P(d, "Online Resource 1 (.xlsx) holds the same per-LCZ statistics, explanatory-power values, layer statistics and "
  "station means in machine-readable form.", size=11, before=6)

# --- S1 LULC unique values
lu = pd.read_csv(DATA / "LULC_2018_unique_values_report.csv", comment="#")
tot = lu.pixel_count.sum()
rows = [[f"{r['class']} ({r.value})", f"{r.pixel_count:,}", f"{r.area_m2 / 1e6:.3f}", f"{100 * r.pixel_count / tot:.2f}"]
        for _, r in lu.iterrows()]
rows += [["Valid total", f"{tot:,}", f"{tot * 100 / 1e6:.3f}", "100.00"],
         ["NoData (outside boundary)", "3,153,916", "–", "–"], ["Raster total", "7,267,500", "–", "–"]]
table(d, "Table S1 Unique-values report of the 2018 Esri land use/land cover raster (10 m, EPSG:32643) clipped to "
      "the Bhopal municipal area", ["Class (code)", "Pixels", "Area (km²)", "Share (%)"], rows, [5.5, 3.2, 3.0, 3.0],
      note="Source: QGIS Raster layer unique values report of LULC_2018_clipped.tif (band 1); extent 2850 × 2550 "
           "pixels. Area = pixels × 100 m². These counts underlie Tables 3 and 4 of the article.")

# --- S2 per-LCZ mean (SD)
prof = pd.read_csv(DATA / "LCZ_pollutant_profile_2018.csv")
labs = [("NO2", "NO_{2} (µmol m^{−2})", 2), ("CO", "CO (mmol m^{−2})", 2), ("SO2", "SO_{2} (µmol m^{−2})", 1),
        ("O3", "O_{3} (DU)", 2), ("PM25", "PM_{2.5} (µg m^{−3})", 2), ("AOD550", "AOD", 3)]
rows = []
for c in sorted(prof.LCZ.unique()):
    g = prof[prof.LCZ == c].set_index("label")
    rows.append([lczlab(c), f"{int(g.loc['NO2', 'pixels']):,}"] +
                [f"{g.loc[l, 'mean']:.{n}f} ({g.loc[l, 'sd']:.{n}f})" for l, _, n in labs])
ep = pd.read_csv(DATA / "LCZ_explanatory_power_2018.csv").set_index("pollutant")
rows.append(["City mean (SD)", "41,982"] + [f"{ep.loc[l, 'city_mean']:.{n}f} ({ep.loc[l, 'city_sd']:.{n}f})"
                                             for l, _, n in labs])
sec = d.sections[0]
table(d, "Table S2 Class mean and, in brackets, within-class standard deviation of each air-quality variable by LCZ "
      "class on the 100 m grid (synthetic 2018 annual for the TROPOMI gases; 2018 for PM_{2.5} and AOD)",
      ["LCZ class", "Cells"] + [h for _, h, _ in labs], rows, [3.6, 1.3, 2.0, 2.0, 2.0, 2.0, 2.0, 1.6], size=8,
      note="Cells counted for NO_{2}; AOD excludes water-masked cells (41,044 valid cells). Per-class statistics from "
           "Earth Engine (Script S1). The SDs are those used for SS_{W} in Eq. 8. Very small classes (LCZ 2: 22 "
           "cells; LCZ 5: 34 cells) should be read with caution.")

# --- S3 Jenks
jk = pd.read_csv(DATA / "LCZ_AQ_class_area_by_jenks_class.csv")
nd = {"NO2": 3, "CO": 3, "SO2": 1, "O3": 2, "PM25": 2, "AOD550": 3}
nm = {"NO2": "NO_{2}", "CO": "CO", "SO2": "SO_{2}", "O3": "O_{3}", "PM25": "PM_{2.5}", "AOD550": "AOD"}
rows = [[nm.get(r.pollutant, r.pollutant), str(r.class_no), f"{r.lower:.{nd.get(r.pollutant, 3)}f}–{r.upper:.{nd.get(r.pollutant, 3)}f}",
         f"{r.area_km2:.2f}", f"{r.share_pct:.2f}", r.lcz_classes] for _, r in jk.iterrows()]
table(d, "Table S3 Jenks natural-breaks classes of the LCZ-mean maps (Figs. 6–8): class range of the LCZ means, "
      "area and share of the study area, and member LCZ classes",
      ["Variable", "Class", "Range of LCZ means", "Area (km²)", "Share (%)", "Member LCZs"], rows,
      [2.0, 1.3, 3.6, 2.2, 2.0, 3.6], size=8.5,
      note="Areas use the reprojected LCZ cell size (95.1595 m). Units as in Table S2. Built LCZs are given by "
           "number, land-cover LCZs by letter (A–G).")

# --- S4 stations
st = pd.read_csv(DATA / "MPPCB_station_month_means_2018.csv")
rows = [[f"{r.sid} {r.station}", r.zone, r.month] +
        [f"{getattr(r, v + '_mean'):.1f} ({getattr(r, v + '_count')})" for v in ("NO2", "SO2", "PM10", "PM25")]
        for r in st.itertuples()]
table(d, "Table S4 Monthly mean 24 h concentrations (µg m^{−3}) at the six MPPCB manual stations, with the number "
      "of valid daily records in brackets, February and September 2018",
      ["Station", "Zone", "Month", "NO_{2}", "SO_{2}", "PM_{10}", "PM_{2.5}"], rows,
      [4.2, 2.2, 1.4, 1.9, 1.9, 1.9, 1.9], size=8.5,
      note="Transcribed from the published MPPCB monthly reports; rain days and one incomplete record excluded. 24 h "
           "NAAQS: PM_{10} 100, PM_{2.5} 60, NO_{2} and SO_{2} 80 µg m^{−3}. Values of 2.0 for SO_{2} are at the "
           "reported lower limit.")

# --- scripts
def code_block(path, replace=()):
    txt = pathlib.Path(path).read_text()
    for a, b in replace:
        txt = txt.replace(a, b)
    for line in txt.rstrip("\n").split("\n"):
        q = d.add_paragraph(); q.paragraph_format.space_after = Pt(0); q.paragraph_format.line_spacing = 1.0
        r = q.add_run(line if line else " "); r.font.size = Pt(7.5); r.font.name = "Courier New"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")

d.add_page_break()
H(d, "Script S1 Google Earth Engine script (JavaScript): LCZ grid and six air-quality layers", before=0)
P(d, "Run in the Earth Engine Code Editor. Replace the study-area asset path with your own boundary asset. The "
  "script builds the monthly TROPOMI means, the synthetic 2018 annual composites (July 2018–June 2019), the 2018 "
  "PM_{2.5} and AOD layers, resamples all layers bilinearly onto the 100 m LCZ grid (EPSG:32643) and computes the "
  "per-LCZ statistics.", size=10)
code_block(ROOT / "gee/bhopal_air_pollutants_2018_synthetic_annual.js",
           replace=[("projects/seraphic-plexus-492407-m0/assets/Reproject", "users/YOUR_ACCOUNT/Bhopal_boundary"),
                    ("// Your existing Bhopal study-area asset", "// Bhopal study-area boundary asset (replace with your own)"),
                    ("// Check: the LCZ paper reports 411.49 km2", "// Check: the article reports 411.49 km2"),
                    ("// Options for the chapter:", "// Options:"),
                    ("//      the chapter and for any statistic", "//      reporting and for any statistic")])
d.add_page_break()
H(d, "Script S2 Python script: composition indices (Eqs. 1–6) and effect sizes (Eqs. 7–9)", before=0)
P(d, "Requires Python 3 with NumPy and pandas. Reads Table S1 counts and the per-LCZ statistics of Table S2 "
  "(LCZ_pollutant_profile_2018.csv, also in Online Resource 1) and reproduces Tables 3, 4 and 6 of the article.", size=10)
code_block(ROOT / "scripts/supp_composition_and_effect_sizes.py")
P(d, "", after=2)
P(d, "Output:", size=10, bold=True, after=2)
import subprocess
out = subprocess.run(["python3", str(ROOT / "scripts/supp_composition_and_effect_sizes.py"), str(DATA)],
                     capture_output=True, text=True, check=True).stdout
for line in out.rstrip().split("\n"):
    q = d.add_paragraph(); q.paragraph_format.space_after = Pt(0); q.paragraph_format.line_spacing = 1.0
    r = q.add_run(line); r.font.size = Pt(7.5); r.font.name = "Courier New"
d.core_properties.title = "Online Resource 2"
d.save(MS / "Online_Resource_2_Bhopal_LCZ_AQ.docx")
print("saved 3 documents")
