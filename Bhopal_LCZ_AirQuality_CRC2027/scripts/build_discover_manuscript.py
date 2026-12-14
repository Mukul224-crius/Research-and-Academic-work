"""Manuscript for Discover Geoscience (Springer Nature), Collection "Remote Sensing of Urban
Eco-Environment for SDG 11". Built from the authors' LCZ paper (DRAFT_2), their QGIS maps and the
project's air-quality statistics. Every number comes from the data/ tables or the LCZ paper.

Inline markup in text strings:
  _{x}  subscript      ^{x}  superscript      *x*  italic
  [[k1,k2]]  numbered citation (numbers assigned in order of first citation)
  <<x>>  yellow-highlighted note for the authors (must be resolved before submission)
Output: manuscript/Bhopal_LCZ_AirQuality_DiscoverGeoscience_DRAFT.docx
"""
import pathlib, re
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement, parse_xml

ROOT = pathlib.Path(__file__).resolve().parents[1]
import os
OUT = pathlib.Path(os.environ.get("MS_OUT", ROOT / "manuscript/Bhopal_LCZ_AirQuality_DiscoverGeoscience_DRAFT.docx"))
MAPS = pathlib.Path("/tmp/claude-0/s/167924635291/scratchpad/newzip")   # user's QGIS layouts (300 dpi)
JF = ROOT / "figures/journal"

# ------------------------------------------------------------------ references (verified metadata)
REF = {
 "stewart2012": "Stewart ID, Oke TR. Local climate zones for urban temperature studies. Bull Am Meteorol Soc. 2012;93(12):1879–900. https://doi.org/10.1175/BAMS-D-11-00019.1",
 "stewart2014": "Stewart ID, Oke TR, Krayenhoff ES. Evaluation of the ‘local climate zone’ scheme using temperature observations and model simulations. Int J Climatol. 2014;34(4):1062–80. https://doi.org/10.1002/joc.3746",
 "bechtel2015": "Bechtel B, Alexander PJ, Böhner J, Ching J, Conrad O, Feddema J, Mills G, See L, Stewart I. Mapping local climate zones for a worldwide database of the form and function of cities. ISPRS Int J Geo-Inf. 2015;4(1):199–219. https://doi.org/10.3390/ijgi4010199",
 "demuzere2019": "Demuzere M, Bechtel B, Middel A, Mills G. Mapping Europe into local climate zones. PLoS One. 2019;14(4):e0214474. https://doi.org/10.1371/journal.pone.0214474",
 "demuzere2022": "Demuzere M, Kittner J, Martilli A, Mills G, Moede C, Stewart ID, van Vliet J, Bechtel B. A global map of local climate zones to support earth system modelling and urban-scale environmental science. Earth Syst Sci Data. 2022;14(8):3835–73. https://doi.org/10.5194/essd-14-3835-2022",
 "demuzere2022data": "Demuzere M, Kittner J, Martilli A, Mills G, Moede C, Stewart ID, van Vliet J, Bechtel B. Global map of Local Climate Zones [dataset]. Zenodo; 2022. https://doi.org/10.5281/zenodo.6364594",
 "kotharkar2018": "Kotharkar R, Bagade A. Local climate zone classification for Indian cities: a case study of Nagpur. Urban Clim. 2018;24:369–92. https://doi.org/10.1016/j.uclim.2017.03.003",
 "kotharkar2019a": "Kotharkar R, Bagade A, Agrawal A. Investigating local climate zones for outdoor thermal comfort assessment in an Indian city. Geogr Pannonica. 2019;23(4):318–28. https://doi.org/10.5937/gp23-24251",
 "kotharkar2019b": "Kotharkar R, Bagade A, Ramesh A. Assessing urban drivers of canopy layer urban heat island: a numerical modeling approach. Landsc Urban Plan. 2019;190:103586. https://doi.org/10.1016/j.landurbplan.2019.05.017",
 "saxena2023": "Saxena S, Agrawal S. Seasonal variations in land surface temperature based on local climatic zone in the major metropolitan cities of India. Spat Inf Res. 2023;31:609–23. https://doi.org/10.1007/s41324-023-00527-z",
 "saha2025": "Saha L, Patil A, Dhorde A, Demuzere M, Singh BB. Assessing thermal environmental changes of a semi-arid city using multi-temporal LCZ approach: a case study of Pune, India. Environ Monit Assess. 2025;197:1070. https://doi.org/10.1007/s10661-025-14466-9",
 "mistry2023": "Mistry R, Mehrotra S. Spatio-temporal variation of the daytime surface temperature in local climate zones, forming cool island in Bhopal. J Indian Soc Remote Sens. 2023;51:713–31. https://doi.org/10.1007/s12524-022-01658-w",
 "mistry2025a": "Mistry R, Mehrotra S. Impact of urban climate landscape patterns on thermal environment in local climate zones of Bhopal City. Comput Urban Sci. 2025;5:47. https://doi.org/10.1007/s43762-025-00217-6",
 "mistry2026": "Mistry R, Mehrotra S. Assessing peak summer surface heat and urban thermal variability using UTFVI and surface heat intensity: a case study of Bhopal City. J Indian Soc Remote Sens. 2026. https://doi.org/10.1007/s12524-026-02447-5",
 "dwivedi2026": "Dwivedi A, Soni R. Spatiotemporal effects of blue-green infrastructure on land surface temperature across local geo-urban zones in Bhopal. Theor Appl Climatol. 2026;157:493. https://doi.org/10.1007/s00704-026-06420-7",
 "karra2021": "Karra K, Kontgis C, Statman-Weil Z, Mazzariello JC, Mathis M, Brumby SP. Global land use/land cover with Sentinel 2 and deep learning. In: 2021 IEEE International Geoscience and Remote Sensing Symposium IGARSS. IEEE; 2021. p. 4704–7. https://doi.org/10.1109/IGARSS47720.2021.9553499",
 "shannon1948": "Shannon CE. A mathematical theory of communication. Bell Syst Tech J. 1948;27(3):379–423. https://doi.org/10.1002/j.1538-7305.1948.tb01338.x",
 "simpson1949": "Simpson EH. Measurement of diversity. Nature. 1949;163:688. https://doi.org/10.1038/163688a0",
 "lin1991": "Lin J. Divergence measures based on the Shannon entropy. IEEE Trans Inf Theory. 1991;37(1):145–51. https://doi.org/10.1109/18.61115",
 "veefkind2012": "Veefkind JP, Aben I, McMullan K, Förster H, de Vries J, Otter G, Claas J, Eskes HJ, de Haan JF, Kleipool Q, van Weele M, Hasekamp O, Hoogeveen R, Landgraf J, Snel R, Tol P, Ingmann P, Voors R, Kruizinga B, Vink R, Visser H, Levelt PF. TROPOMI on the ESA Sentinel-5 Precursor: a GMES mission for global observations of the atmospheric composition for climate, air quality and ozone layer applications. Remote Sens Environ. 2012;120:70–83. https://doi.org/10.1016/j.rse.2011.09.027",
 "verhoelst2021": "Verhoelst T, Compernolle S, Pinardi G, Lambert J-C, Eskes HJ, Eichmann K-U, et al. Ground-based validation of the Copernicus Sentinel-5P TROPOMI NO_{2} measurements with the NDACC ZSL-DOAS, MAX-DOAS and Pandonia global networks. Atmos Meas Tech. 2021;14(1):481–510. https://doi.org/10.5194/amt-14-481-2021",
 "vandonkelaar2021": "van Donkelaar A, Hammer MS, Bindle L, Brauer M, Brook JR, Garay MJ, Hsu NC, Kalashnikova OV, Kahn RA, Lee C, Levy RC, Lyapustin A, Sayer AM, Martin RV. Monthly global estimates of fine particulate matter and their uncertainty. Environ Sci Technol. 2021;55(22):15287–300. https://doi.org/10.1021/acs.est.1c05309",
 "lyapustin2018": "Lyapustin A, Wang Y, Korkin S, Huang D. MODIS Collection 6 MAIAC algorithm. Atmos Meas Tech. 2018;11(10):5741–65. https://doi.org/10.5194/amt-11-5741-2018",
 "gorelick2017": "Gorelick N, Hancher M, Dixon M, Ilyushchenko S, Thau D, Moore R. Google Earth Engine: planetary-scale geospatial analysis for everyone. Remote Sens Environ. 2017;202:18–27. https://doi.org/10.1016/j.rse.2017.06.031",
 "mathew2024": "Mathew A, Shekar PR, Nair AT, Mallick J, Rathod C, Bindajam AA, Alharbi MM, Abdo HG. Unveiling urban air quality dynamics during COVID-19: a Sentinel-5P TROPOMI hotspot analysis. Sci Rep. 2024;14:21624. https://doi.org/10.1038/s41598-024-72276-4",
 "siddiqui2022": "Siddiqui A, Chauhan P, Halder S, Kumar P. Effect of COVID-19-induced lockdown on NO_{2} pollution using TROPOMI and ground-based CPCB observations in Delhi NCR, India. Environ Monit Assess. 2022;194:714. https://doi.org/10.1007/s10661-022-10362-8",
 "biswal2021": "Biswal A, Singh V, Singh S, Kesarkar AP, Ravindra K, Sokhi RS, et al. COVID-19 lockdown-induced changes in NO_{2} levels across India observed by multi-satellite and surface observations. Atmos Chem Phys. 2021;21(6):5235–51. https://doi.org/10.5194/acp-21-5235-2021",
 "bhaduri2025": "Bhaduri KB, Samanta P, Mukherjee K, Dash P. Assessing the impact of urban growth on air pollution: analysis of Sentinel-5 satellites images using Google Earth Engine. Discov Geosci. 2025. https://doi.org/10.1007/s44288-025-00155-0",
 "dhankar2024": "Dhankar S, Singh G, Kumar K. Impacts of urbanization on land use, air quality, and temperature dynamics in Dehradun district of Uttarakhand, India: a comprehensive analysis. Front Environ Sci. 2024;12:1324186. https://doi.org/10.3389/fenvs.2024.1324186",
 "wu2024": "Wu W, Liu R, Tang Y. Study on mapping and identifying risk areas for multiple particulate matter pollution at the block scale based on local climate zones. Atmosphere. 2024;15(7):794. https://doi.org/10.3390/atmos15070794",
 "bai2026": "Bai Z, Mohajeri N. Quantifying the impacts of urban form on air pollution using Local Climate Zone classifications in Greater London: a machine learning approach. Sustain Cities Soc. 2026;148:107648. https://doi.org/10.1016/j.scs.2026.107648",
 "hidalgo2026": "Hidalgo-García D, Rezapouraghdam H. Local urban climate zones, environmental pollution, disease prevalence and mortality: evidence from Barcelona. Cities. 2026;168:106433. https://doi.org/10.1016/j.cities.2025.106433",
 "bailey2023": "Bailey J, Ramacher MOP, Speyer O, Athanasopoulou E, Karl M, Gerasopoulos E. Localizing SDG 11.6.2 via Earth observation, modelling applications, and harmonised city definitions: policy implications on addressing air pollution. Remote Sens. 2023;15(4):1082. https://doi.org/10.3390/rs15041082",
 "shelestov2021": "Shelestov A, Yailymova H, Yailymov B, Kussul N. Air quality estimation in Ukraine using SDG 11.6.2 indicator assessment. Remote Sens. 2021;13(23):4769. https://doi.org/10.3390/rs13234769",
 "cohen1988": "Cohen J. Statistical power analysis for the behavioral sciences. 2nd ed. Hillsdale (NJ): Lawrence Erlbaum Associates; 1988.",
 "jenks1967": "Jenks GF. The data model concept in statistical mapping. Int Yearb Cartogr. 1967;7:186–90.",
 "who2021": "World Health Organization. WHO global air quality guidelines: particulate matter (PM_{2.5} and PM_{10}), ozone, nitrogen dioxide, sulfur dioxide and carbon monoxide. Geneva: World Health Organization; 2021.",
 "cpcb2009": "Central Pollution Control Board. National Ambient Air Quality Standards. Notification in the Gazette of India, 18 November 2009. New Delhi: CPCB; 2009.",
}
ORDER = []
def cite(keys):
    nums = []
    for k in keys:
        k = k.strip()
        assert k in REF, k
        if k not in ORDER: ORDER.append(k)
        nums.append(ORDER.index(k) + 1)
    nums = sorted(set(nums)); out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1: j += 1
        out.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else ", ".join(str(n) for n in nums[i:j + 1]))
        i = j + 1
    return "[" + ", ".join(out) + "]"

# ------------------------------------------------------------------ document setup
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"): setattr(sec, m, Cm(2.5))
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.line_spacing = 1.15; st.paragraph_format.space_after = Pt(6)
# page numbers in footer
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for t, txt in (("begin", None), (None, " PAGE "), ("end", None)):
    r = fp.add_run()
    if t: e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._r.append(e)
    else: e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)

TOK = re.compile(r"(_\{[^}]*\}|\^\{[^}]*\}|\[\[[^\]]*\]\]|<<.*?>>|\*[^*\s][^*]*\*)")
def runs(p, text, size=None, bold=None, italic=None):
    for part in TOK.split(text):
        if not part: continue
        if part.startswith("_{"): r = p.add_run(part[2:-1]); r.font.subscript = True
        elif part.startswith("^{"): r = p.add_run(part[2:-1]); r.font.superscript = True
        elif part.startswith("[["): r = p.add_run(cite(part[2:-2].split(",")))
        elif part.startswith("<<"):
            r = p.add_run("[" + part[2:-2] + "]"); r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        elif part.startswith("*") and len(part) > 2: r = p.add_run(part[1:-1]); r.italic = True
        else: r = p.add_run(part)
        if size: r.font.size = Pt(size)
        if bold: r.bold = True
        if italic: r.italic = True
    return p

def P(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=None, bold=None, italic=None, before=0, after=6, indent=False):
    p = doc.add_paragraph(); p.alignment = align
    p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
    if indent: p.paragraph_format.first_line_indent = Cm(0.6)
    return runs(p, text, size, bold, italic)

def H1(t): P(t, align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, before=12, after=6)
def H2(t): P(t, align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, italic=True, before=8, after=4)

def keep_next(p):
    p.paragraph_format.keep_with_next = True

def figure(path, cap, width_cm=16.0):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); keep_next(p)
    p.add_run().add_picture(str(path), width=Cm(width_cm))      # keeps the true aspect ratio
    P(cap, size=10, after=10)

def ffigure(items, gap_pt=10):
    """Figure(s) in a floating table pinned to the top of the page on which the next paragraph falls, so
    body text fills the rest of that page instead of leaving a gap. items: [(path, caption, width_cm), ...]"""
    t = doc.add_table(rows=2 * len(items), cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    tblPr = t._tbl.tblPr
    fp = OxmlElement("w:tblpPr")
    for k, v in (("leftFromText", "0"), ("rightFromText", "0"), ("topFromText", "0"), ("bottomFromText", str(gap_pt * 20)),
                 ("vertAnchor", "margin"), ("horzAnchor", "margin"), ("tblpXSpec", "center"), ("tblpYSpec", "top")):
        fp.set(qn(f"w:{k}"), v)
    ov = OxmlElement("w:tblOverlap"); ov.set(qn("w:val"), "never")
    i0 = 1 if (len(tblPr) and tblPr[0].tag == qn("w:tblStyle")) else 0
    tblPr.insert(i0, fp); tblPr.insert(i0 + 1, ov)
    for tag in ("w:tblW",):
        e = tblPr.find(qn(tag))
        if e is not None: tblPr.remove(e)
    tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(16.0 / 2.54 * 1440))); tw.set(qn("w:type"), "dxa"); tblPr.append(tw)
    for gc in t._tbl.tblGrid.findall(qn("w:gridCol")): gc.set(qn("w:w"), str(int(16.0 / 2.54 * 1440)))
    for k, (path, cap, w) in enumerate(items):
        c = t.rows[2 * k].cells[0]; c.width = Cm(16.0); q = c.paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        q.paragraph_format.space_before = Pt(0 if k == 0 else 8); q.paragraph_format.space_after = Pt(2)
        q.paragraph_format.keep_with_next = True
        q.add_run().add_picture(str(path), width=Cm(w))
        c = t.rows[2 * k + 1].cells[0]; c.width = Cm(16.0); q = c.paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        q.paragraph_format.space_after = Pt(2); q.paragraph_format.line_spacing = 1.0
        runs(q, cap, size=10)
        for r in (2 * k, 2 * k + 1):
            trPr = t.rows[r]._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)

def fig_placeholder(cap, lines):
    t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]; tcPr = c._tc.get_or_add_tcPr(); b = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{side}"); e.set(qn("w:val"), "dashed"); e.set(qn("w:sz"), "12"); e.set(qn("w:color"), "C00000"); b.append(e)
    tcPr.append(b)
    p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before = Pt(30)
    r = p.add_run(lines[0]); r.bold = True; r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    for l in lines[1:]:
        q = c.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = q.add_run(l); r.font.size = Pt(10)
    c.paragraphs[-1].paragraph_format.space_after = Pt(30)
    P(cap, size=10, before=4, after=10)

def border(cell, sides, sz="8"):
    tcPr = cell._tc.get_or_add_tcPr(); b = tcPr.find(qn("w:tcBorders"))
    if b is None: b = OxmlElement("w:tcBorders"); tcPr.append(b)
    for s in sides:
        e = OxmlElement(f"w:{s}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), sz); e.set(qn("w:color"), "000000"); b.append(e)

def table(cap, header, rows, note=None, widths=None, size=9.5, bold_last=False):
    p = P(cap, align=WD_ALIGN_PARAGRAPH.LEFT, size=10, before=8, after=3); keep_next(p)
    t = doc.add_table(rows=1 + len(rows), cols=len(header)); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if widths:
        k = 16.0 / sum(widths); widths = [w * k for w in widths]          # fill the 16 cm text width
        tblPr = t._tbl.tblPr
        for tag in ("w:tblW", "w:tblLayout"):
            e = tblPr.find(qn(tag))
            if e is not None: tblPr.remove(e)
        tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(16.0 / 2.54 * 1440))); tw.set(qn("w:type"), "dxa"); tblPr.append(tw)
        lay_ = OxmlElement("w:tblLayout"); lay_.set(qn("w:type"), "fixed"); tblPr.append(lay_)
        grid = t._tbl.tblGrid
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths): gc.set(qn("w:w"), str(int(w / 2.54 * 1440)))
    for i, row in enumerate([header] + rows):
        for j, v in enumerate(row):
            c = t.rows[i].cells[j]; q = c.paragraphs[0]
            q.paragraph_format.space_after = Pt(0); q.paragraph_format.line_spacing = 1.0
            q.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
            runs(q, str(v), size=size, bold=(i == 0 or (bold_last and i == len(rows))))
            if widths: c.width = Cm(widths[j])
            if i == 0: border(c, ["top", "bottom"])
            if i == len(rows): border(c, ["bottom"])
            if i < min(2, len(rows)): q.paragraph_format.keep_with_next = True
        trPr = t.rows[i]._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
        if i == 0:
            th = OxmlElement("w:tblHeader"); trPr.append(th)
    if note: P(note, size=9, before=2, after=10)

# ------------------------------------------------------------------ OMML equations
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
def mr(t, ital=True):
    sty = "" if ital else '<m:rPr><m:sty m:val="p"/></m:rPr>'
    return f'<m:r>{sty}<m:t xml:space="preserve">{t}</m:t></m:r>'
def sub(b, s): return f"<m:sSub><m:e>{b}</m:e><m:sub>{s}</m:sub></m:sSub>"
def sup(b, s): return f"<m:sSup><m:e>{b}</m:e><m:sup>{s}</m:sup></m:sSup>"
def subsup(b, s, u): return f"<m:sSubSup><m:e>{b}</m:e><m:sub>{s}</m:sub><m:sup>{u}</m:sup></m:sSubSup>"
def frac(n, d): return f"<m:f><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"
def nsum(e, lo=None, hi=None):
    hide = "" if hi else '<m:supHide m:val="1"/>'
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/>{hide}</m:naryPr>'
            f"<m:sub>{lo or mr('i')}</m:sub><m:sup>{hi or ''}</m:sup><m:e>{e}</m:e></m:nary>")
def par(e): return f"<m:d><m:e>{e}</m:e></m:d>"
def func(name, arg): return f"<m:func><m:fName>{mr(name, False)}</m:fName><m:e>{arg}</m:e></m:func>"
def bar(e): return f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{e}</m:e></m:bar>'
EQN = [0]
def equation(*lines):
    """One numbered equation; several OMML lines are stacked in the left cell."""
    EQN[0] += 1
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    tblPr = t._tbl.tblPr
    tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(16.0 / 2.54 * 1440))); tw.set(qn("w:type"), "dxa"); tblPr.append(tw)
    lay_ = OxmlElement("w:tblLayout"); lay_.set(qn("w:type"), "fixed"); tblPr.append(lay_)
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), (14.5, 1.5)): gc.set(qn("w:w"), str(int(w / 2.54 * 1440)))
    t.rows[0].cells[0].width = Cm(14.5); t.rows[0].cells[1].width = Cm(1.5)
    cell = t.rows[0].cells[0]
    for k, omml in enumerate(lines):
        p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p._p.append(parse_xml(f'<m:oMath xmlns:m="{M}">{omml}</m:oMath>'))
    q = t.rows[0].cells[1].paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.RIGHT; q.add_run(f"({EQN[0]})")
    return EQN[0]

eq = lambda: mr("=", False)
i_ = mr("i"); ni, pi_, Ai, mi, si = sub(mr("n"), i_), sub(mr("p"), i_), sub(mr("A"), i_), sub(mr("m"), i_), sub(mr("s"), i_)
S_lo = mr("i", True) + mr("=1", False)
EQ_AREA = Ai + eq() + frac(ni + mr("·", False) + mr("Δ", False) + mr("x") + mr("·", False) + mr("Δ", False) + mr("y"), sup(mr("10", False), mr("6", False)))
EQ_SHARE = sub(mr("P"), i_) + eq() + frac(Ai, nsum(sub(mr("A"), mr("j")), mr("j") + mr("=1", False), mr("S"))) + mr("×100", False)
EQ_H = mr("H") + eq() + mr("−", False) + nsum(pi_ + func("ln", pi_), S_lo, mr("S")) + mr(",\u2003\u2003", False) + mr("J") + eq() + frac(mr("H"), func("ln", mr("S")))
EQ_D = (mr("D") + eq() + mr("1−", False) + nsum(sup(pi_, mr("2", False)), S_lo, mr("S")) + mr(",\u2003\u2003", False)
        + sub(mr("N"), mr("2", False)) + eq() + frac(mr("1", False), nsum(sup(pi_, mr("2", False)), S_lo, mr("S")))
        + mr(",\u2003\u2003", False) + sub(mr("N"), mr("1", False)) + eq() + sup(mr("e"), mr("H")))
ag, bg, mg = sub(mr("a"), mr("g")), sub(mr("b"), mr("g")), sub(mr("m"), mr("g"))
EQ_O = mr("O") + eq() + nsum(func("min", par(ag + mr(",", False) + bg)), mr("g"))
EQ_JSD = (mr("JSD") + eq() + frac(mr("1", False), mr("2", False)) + nsum(ag + sub(mr("log", False), mr("2", False)) + frac(ag, mg), mr("g"))
          + mr("+", False) + frac(mr("1", False), mr("2", False)) + nsum(bg + sub(mr("log", False), mr("2", False)) + frac(bg, mg), mr("g"))
)
EQ_JSD2 = mr("with", False) + mr("\u2003", False) + mg + eq() + frac(ag + mr("+", False) + bg, mr("2", False))
Mbar = bar(mr("M"))
EQ_MEAN = Mbar + eq() + frac(nsum(ni + mi), nsum(ni)) + mr(",\u2003\u2003", False) + sub(mr("Δ"), i_) + eq() + mr("100", False) + mr("·", False) + frac(mi + mr("−", False) + Mbar, Mbar)
SSB, SSW = sub(mr("SS"), mr("B", False)), sub(mr("SS"), mr("W", False))
EQ_ETA = (SSB + eq() + nsum(ni + sup(par(mi + mr("−", False) + Mbar), mr("2", False))) + mr(",\u2003\u2003", False)
          + SSW + eq() + nsum(par(ni + mr("−1", False)) + sup(si, mr("2", False))))
EQ_ETA2 = sup(mr("η"), mr("2", False)) + eq() + frac(SSB, SSB + mr("+", False) + SSW)
EQ_D2 = (mr("d") + eq() + frac(sub(bar(mr("M")), mr("built", False)) + mr("−", False) + sub(bar(mr("M")), mr("natural", False)), mr("S"))
         + mr(",\u2003\u2003", False) + mr("S") + eq() + f"<m:rad><m:radPr><m:degHide m:val=\"1\"/></m:radPr><m:deg/><m:e>{frac(SSB + mr('+', False) + SSW, mr('N') + mr('−1', False))}</m:e></m:rad>")

# ------------------------------------------------------------------ data
prof = pd.read_csv(ROOT / "data/LCZ_pollutant_profile_2018.csv")
ep = pd.read_csv(ROOT / "data/LCZ_explanatory_power_2018.csv").set_index("pollutant")
lay = pd.read_excel(ROOT / "data/Bhopal_AQ_2018_Layer_MinMaxMeanSD.xlsx")
st_m = pd.read_csv(ROOT / "data/MPPCB_station_month_means_2018.csv")
CODE = {2: "2", 3: "3", 5: "5", 6: "6", 8: "8", 9: "9", 11: "A", 12: "B", 13: "C", 14: "D", 15: "E", 16: "F", 17: "G"}
# LCZ class areas on the reprojected 95.1595 m grid (LCZ paper, Table 1)
LCZ95 = [(2, "Compact mid-rise", 26, 0.235, 0.06), (3, "Compact low-rise", 4117, 37.281, 9.06),
         (5, "Open mid-rise", 45, 0.407, 0.10), (6, "Open low-rise", 14741, 133.485, 32.44),
         (8, "Large low-rise", 2112, 19.125, 4.65), (9, "Sparsely built", 3609, 32.681, 7.94),
         (11, "Dense trees", 415, 3.758, 0.91), (12, "Scattered trees", 183, 1.657, 0.40),
         (13, "Bush, scrub", 167, 1.512, 0.37), (14, "Low plants", 16184, 146.551, 35.61),
         (15, "Bare rock or paved", 334, 3.024, 0.74), (16, "Bare soil or sand", 925, 8.376, 2.04),
         (17, "Water", 2584, 23.399, 5.69)]
A95 = {c: a for c, _, _, a, _ in LCZ95}
cells100 = prof[prof.label == "NO2"].set_index("LCZ")["pixels"]
mean = prof.pivot(index="LCZ", columns="label", values="mean")
f = lambda x, n=2: f"{x:,.{n}f}"

# ======================================================================= TITLE PAGE
P("Original Research", align=WD_ALIGN_PARAGRAPH.LEFT, size=11, italic=True, after=4)
P("Urban form and satellite-derived air quality in a tier-2 Indian city: Local Climate Zones, "
  "land cover and pollutant patterns in Bhopal for SDG 11", align=WD_ALIGN_PARAGRAPH.LEFT, size=16, bold=True, after=10)
P("Mukul Maravi^{1*}, Janki Prasad^{1}, Bikash Das^{1}", align=WD_ALIGN_PARAGRAPH.LEFT, after=4)
P("^{1} Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, "
  "Madhya Pradesh, India", align=WD_ALIGN_PARAGRAPH.LEFT, size=10.5, after=2)
P("* Corresponding author: Mukul Maravi, research.mukul.maravi@igntu.ac.in", align=WD_ALIGN_PARAGRAPH.LEFT, size=10.5, after=2)
P("ORCID: M. Maravi 0009-0004-4960-9666; J. Prasad 0009-0003-8682-4405; B. Das 0009-0004-8767-7643",
  align=WD_ALIGN_PARAGRAPH.LEFT, size=10.5, after=2)
P("Submitted to the Discover Geoscience Collection “Remote Sensing of Urban Eco-Environment for SDG 11: "
  "Sustainable Cities and Communities”", align=WD_ALIGN_PARAGRAPH.LEFT, size=10.5, italic=True, after=10)

H1("Abstract")
P("Indicator 11.6.2 of the Sustainable Development Goals tracks fine particulate matter at the scale of whole cities, "
  "but planning acts within cities, where pollution differs between neighbourhood types. This study "
  "asks how far the Local Climate Zone (LCZ) classification, a standard description of urban form, structures "
  "satellite-derived air quality in Bhopal, a tier-2 city in central India. LCZ classes from the global 100 m LCZ map "
  "were combined with a 10 m Esri land-cover map, Sentinel-5P TROPOMI columns of NO_{2}, CO, SO_{2} and O_{3} "
  "(July 2018–June 2019), satellite-derived surface PM_{2.5} and MODIS MAIAC aerosol optical depth (AOD) for 2018. All "
  "layers were harmonised in Google Earth Engine on a 100 m grid. Thirteen LCZ classes cover 411.5 km²; "
  "low plants (35.6%) and open low-rise (32.4%) dominate, and the LCZ and land-cover maps share 84.7% of their "
  "harmonised composition. LCZ class explained 39.5% of the pixel variance of tropospheric NO_{2}, 21.1% for SO_{2}, "
  "20.9% for PM_{2.5} and 10% or less for CO, AOD and O_{3}. NO_{2} was 7.7% higher over built than over natural LCZs "
  "(standardised difference d = 1.02), highest in open mid-rise, compact low-rise and large low-rise zones. PM_{2.5} "
  "varied little between zones (41.0–42.9 µg m⁻³), but every zone exceeded the national annual standard and the WHO "
  "guideline. Monthly means at six ground stations exceeded the 24 h PM_{10} standard at five sites in February and "
  "at none in September. LCZ maps can therefore help target traffic- and combustion-related NO_{2} measures "
  "within a city, whereas PM_{2.5} calls for airshed-wide action.", size=11)
P("*Keywords*: Local Climate Zones; Sentinel-5P TROPOMI; NO_{2}; PM_{2.5}; urban form; SDG 11; Google Earth Engine; Bhopal",
  align=WD_ALIGN_PARAGRAPH.LEFT, size=11, before=4)

# ======================================================================= 1 INTRODUCTION
H1("1 Introduction")
P("Air pollution is among the most direct links between urban form and human health, and it is written into the "
  "urban goal of the 2030 Agenda: SDG target 11.6 asks cities to reduce their adverse environmental impact, with "
  "particular attention to air quality, and indicator 11.6.2 reports the annual mean concentration of fine particulate "
  "matter in cities [[who2021]]. Earth observation has become the practical way to compute this indicator where ground "
  "networks are sparse, either from satellite-constrained concentration fields or from city-scale models that ingest "
  "satellite data [[shelestov2021,bailey2023]]. A single city-wide value, however, hides how pollution is distributed "
  "among neighbourhoods. Planning instruments such as zoning, density rules, street greening and traffic management "
  "act on neighbourhood types, so it matters whether those types differ in the pollution they experience.")
P("The Local Climate Zone (LCZ) scheme offers a standard vocabulary for such types. It divides urban and rural "
  "landscapes into ten built and seven land-cover classes defined by surface structure, cover and human activity at "
  "the local scale [[stewart2012]]. The scheme was designed for urban temperature studies and was shown to separate "
  "thermally distinct zones [[stewart2014]]. The World Urban Database and Access Portal Tools protocol made LCZ mapping "
  "repeatable [[bechtel2015]], and the approach was scaled first to a continental map of Europe [[demuzere2019]] and "
  "then to a global 100 m LCZ map [[demuzere2022]]. Because the global product applies one legend and one method "
  "everywhere, LCZ-based results from different cities can be compared directly.")
P("The same properties that control urban temperature, such as building density, height, the share of pervious "
  "surface and the intensity of activity, also influence emission density and ventilation, so LCZ classes are "
  "plausible units for air-quality analysis. Recent studies support this. Block-scale monitoring in Shenyang found "
  "higher particulate concentrations over built than over natural LCZs, with building height and density as the main "
  "drivers [[wu2024]]. Interpretable machine learning on 20 m pollution grids in Greater London showed that the "
  "influence of LCZ classes on NO_{2} and particulate matter is not simply ranked by their concentration levels "
  "[[bai2026]], and in Barcelona LCZ-based urban morphology, Sentinel-5P pollutants and disease prevalence were "
  "analysed together [[hidalgo2026]]. Evidence of this kind for Indian cities is scarce.")
P("In India, LCZ research has concentrated on heat. LCZ delineation was adapted to the heterogeneous fabric of "
  "Nagpur [[kotharkar2018]], LCZ classes were related to outdoor thermal comfort and canopy-layer heat islands "
  "[[kotharkar2019a,kotharkar2019b]], seasonal land surface temperature (LST) was compared across the LCZs of major "
  "metropolitan cities [[saxena2023]], and multi-temporal LCZ change was mapped for Pune [[saha2025]]. Bhopal, the "
  "capital of Madhya Pradesh, has a growing LCZ literature: a daytime surface cool island was described from Landsat "
  "LST by LCZ [[mistry2023]], the landscape pattern of LCZ patches was linked to surface temperature [[mistry2025a]], "
  "peak summer surface heat was assessed [[mistry2026]] and the cooling of blue-green infrastructure was quantified "
  "across urban zones [[dwivedi2026]]. Satellite air-quality work in India, in turn, has mapped Sentinel-5P hotspots "
  "at national and metropolitan scales [[mathew2024]], compared TROPOMI with ground observations in Delhi "
  "[[siddiqui2022]] and across Indian cities [[biswal2021]], and related pollutants to urban growth or built-up "
  "expansion in Kolkata [[bhaduri2025]] and Dehradun [[dhankar2024]]. These studies use administrative units, "
  "land-cover classes or growth types rather than LCZs, and none addresses Bhopal.")
P("This study links the two strands for Bhopal. Its objectives are (i) to quantify the LCZ composition of the city "
  "from the global LCZ map and check it against an independent 10 m land-cover map; (ii) to describe the 2018 "
  "spatial pattern of six satellite-derived air-quality variables; (iii) to measure how strongly LCZ class structures "
  "each variable and how built and natural zones differ; and (iv) to place the satellite results beside the city’s "
  "ground monitoring and interpret them for SDG 11. The analysis is descriptive and uses only open data, so it can be "
  "repeated for other Indian cities covered by the global LCZ map.")

# ======================================================================= 2 STUDY AREA
H1("2 Study area")
P("Bhopal lies on the Malwa plateau in central India and has a composite climate with a hot dry season, a monsoon "
  "season and a mild winter [[mistry2026]]. The city combines a dense historic core, planned residential sectors, "
  "institutional campuses and industrial estates with two large lakes in its western half and an expanding "
  "peri-urban fringe of farmland (Fig. 1). The study area is the Bhopal municipal area shown in Fig. 1 "
  "<<source of the municipal boundary file>>, projected to WGS 84 / UTM zone 43N (EPSG:32643). Its "
  "bounding rectangle spans 731,111–759,754 m E and 2,557,602–2,583,200 m N (733.2 km²), of which 411.5 km² carry a "
  "valid LCZ code at the reprojected LCZ resolution.")
figure(JF / "Fig_location_map.png", "Fig. 1 Location of the study area: India and the position of Bhopal (top "
       "left), Bhopal district (bottom left) and the Bhopal municipal area with railway, main roads, road network, water "
       "and green areas (right), WGS 84 coordinates. Base maps and vector layers © OpenStreetMap contributors; roads "
       "and railway from a BBBike OpenStreetMap extract", width_cm=16.0)

# ======================================================================= 3 DATA AND METHODS
H1("3 Data and methods")
P("Table 1 lists the datasets. All satellite processing was done in Google Earth Engine [[gorelick2017]], "
  "clipping, tabulation and cartography in QGIS 3.44, and the statistics in Python (Fig. 2).")
table("Table 1 Datasets used in this study",
      ["Dataset", "Variable (unit)", "Native resolution", "Period", "Source"],
      [["Global LCZ map, LCZ_Filter band", "LCZ class (code 1–17)", "≈100 m", "nominal 2018", "[[demuzere2022,demuzere2022data]]"],
       ["Esri Sentinel-2 land use/land cover", "LULC class (code 1–11)", "10 m", "2017 (statistics); 2018 (map)", "[[karra2021]]"],
       ["Sentinel-5P TROPOMI L3 NO_{2}", "tropospheric column (µmol m⁻²)", "≈1113 m grid", "Jul 2018–Jun 2019", "[[veefkind2012]]"],
       ["Sentinel-5P TROPOMI L3 CO", "total column (mmol m⁻²)", "≈1113 m grid", "Jul 2018–Jun 2019", "[[veefkind2012]]"],
       ["Sentinel-5P TROPOMI L3 SO_{2}", "total column (µmol m⁻²)", "≈1113 m grid", "Oct 2018–Jun 2019", "[[veefkind2012]]"],
       ["Sentinel-5P TROPOMI L3 O_{3}", "total column (DU)", "≈1113 m grid", "Jul 2018–Jun 2019", "[[veefkind2012]]"],
       ["WashU ACAG satellite-derived PM_{2.5}", "PM_{2.5} (µg m⁻³)", "0.01°", "2018 annual", "[[vandonkelaar2021]]"],
       ["MODIS MAIAC MCD19A2", "AOD at 550 nm (unitless)", "1 km", "2018", "[[lyapustin2018]]"],
       ["MPPCB manual monitoring", "24 h NO_{2}, SO_{2}, PM_{10}, PM_{2.5} (µg m⁻³)", "six stations", "Feb and Sep 2018", "MPPCB"]],
      note="Earth Engine collections: LCZ RUB/RUBCLIM/LCZ/global_lcz_map/latest (dataset DOI 10.5281/zenodo.6364594; "
           "article DOI 10.5194/essd-14-3835-2022); NO_{2} and CO COPERNICUS/S5P/OFFL/L3_NO2 and L3_CO; SO_{2} "
           "COPERNICUS/S5P/NRTI/L3_SO2 to 4 December 2018 and OFFL/L3_SO2 thereafter; O_{3} NRTI/L3_O3 to 7 September "
           "2018 and OFFL/L3_O3 thereafter; PM_{2.5} projects/sat-io/open-datasets/GLOBAL-SATELLITE-PM25/ANNUAL; AOD "
           "MODIS/061/MCD19A2_GRANULES (band Optical_Depth_055). MPPCB = Madhya Pradesh Pollution Control Board.",
      widths=[4.4, 3.9, 2.4, 2.6, 2.7], size=9)
figure(JF / "Fig_workflow_graphic.png", "Fig. 2 Graphical workflow of the study: (1) open input data, shown with the "
       "study-area layers derived from them; (2) monthly compositing (filled boxes are the months used) and bilinear "
       "resampling of the ~1 km satellite fields to the 100 m grid in Google Earth Engine; (3) overlay of the pollutant "
       "layers on the LCZ map and zonal statistics in QGIS; (4) composition and explanatory-power statistics in Python; "
       "(5) LCZ-mean maps and ground context, read against SDG targets 11.6, 11.3 and 11.7. Mini charts use the values "
       "reported in Sections 4.1–4.5", width_cm=16.0)

H2("3.1 Local Climate Zones and land cover")
P("LCZ classes were taken from the global LCZ map [[demuzere2022]], which assigns the 17 classes of Stewart and Oke "
  "[[stewart2012]] with random forest classifiers and whose quality was assessed by bootstrap cross-validation and a "
  "benchmark over 150 functional urban areas [[demuzere2022]]. The Earth Engine collection "
  "RUB/RUBCLIM/LCZ/global_lcz_map/latest was mosaicked and its LCZ_Filter band, the spatially filtered map distributed "
  "with the dataset [[demuzere2022data]], was exported at a 100 m scale. In QGIS the raster was reprojected to "
  "EPSG:32643 with nearest-neighbour resampling, which preserves class codes but changes the cell size to 95.1595 m; "
  "areas in Section 4.1 therefore use this reprojected cell size rather than the native resolution. Cells outside the "
  "boundary were set to 0. Background was checked by sampling cells with the Identify tool and by comparing the valid "
  "area with that of the independently clipped 10 m land-cover layer (Section 3.2), which differ by 0.13 km² "
  "(0.03%); a cell-by-cell comparison of the boundary polygon with the raster mask was not performed.")
P("Class area and share were computed from the pixel counts of the QGIS unique-values report:")
equation(EQ_AREA); equation(EQ_SHARE)
P("where *n*_{i} is the pixel count of class *i*, Δ*x* = Δ*y* = 95.1595 m and *S* = 13 is the number of classes present. "
  "The composition of the LCZ mosaic was described by Shannon entropy *H* [[shannon1948]] and evenness *J*, the "
  "Gini–Simpson index *D* [[simpson1949]] and the effective numbers of classes *N*_{1} and *N*_{2}, with *p*_{i} = *P*_{i}/100:")
equation(EQ_H); equation(EQ_D)
P("The 10 m Esri land use/land cover map (LULC), produced from Sentinel-2 imagery with a deep-learning model "
  "[[karra2021]], served as an independent cross-check. Its legend codes water (1), trees (2), flooded vegetation (4), "
  "crops (5), built area (7), bare ground (8) and rangeland (11) in Bhopal. The class statistics reported here come "
  "from the 2017 annual layer, whereas Fig. 3 maps the 2018 layer <<replace Table 4 with the 2018 unique-values "
  "report so that all layers refer to 2018>>. Both maps were aggregated to four groups, built (LCZ 1–10; LULC 7), "
  "vegetated (LCZ 11–14; LULC 2, 4, 5, 11), bare (LCZ 15–16; LULC 8) and water (LCZ 17; LULC 1), and their group "
  "shares *a*_{g} and *b*_{g} were compared with the proportional overlap *O* and the Jensen–Shannon divergence "
  "[[lin1991]] in bits:")
equation(EQ_O); equation(EQ_JSD, EQ_JSD2)
P("The two maps differ in class semantics, scale and date, so *O* and JSD measure the consistency of their "
  "composition. They are not accuracy measures, which would require a reference sample with a documented sampling "
  "design and a confusion matrix.")

H2("3.2 Satellite air-quality data and harmonisation")
P("TROPOMI on Sentinel-5P provides daily global columns of trace gases at a nadir resolution of a few kilometres "
  "[[veefkind2012]]. Level-3 collections of tropospheric NO_{2} and of total CO, SO_{2} and O_{3} (offline "
  "products, with near-real-time products filling the early months of SO_{2} and O_{3}; Table 1) were averaged by month, and an annual field was formed as the equal-weight mean of the monthly means from July 2018 to "
  "June 2019, because the operational TROPOMI record does not cover the whole of calendar year 2018; the SO_{2} field rests on the nine valid months "
  "from October 2018 to June 2019. This synthetic annual period is referred to as 2018 below. Surface PM_{2.5} was "
  "taken from the annual 2018 estimates of the Atmospheric Composition Analysis Group at Washington University, which "
  "combine satellite AOD, a chemical transport model and ground observations [[vandonkelaar2021]]. AOD at 550 nm came "
  "from the MODIS MAIAC MCD19A2 product [[lyapustin2018]], restricted to best-quality retrievals, averaged over 2018 "
  "and masked over water bodies.")
P("All six fields were reprojected to EPSG:32643 and resampled bilinearly to a common 100 m grid aligned with the "
  "LCZ map, which gave 41,982 valid cells (≈419.8 km²; AOD 41,044 cells after water masking). Bilinear resampling "
  "interpolates between source cells; it does not add information at 100 m, and the effective resolution of each "
  "field remains that of its source (Table 1). Layer statistics (minimum, maximum, mean and SD) were computed in QGIS "
  "from the exported rasters, and per-LCZ cell counts, means and SDs were exported from Earth Engine. The two sets of "
  "means agree to within 0.3%.")
P("Three properties of these data condition every result that follows and are stated once here. First, the TROPOMI "
  "variables are vertical columns, not near-surface concentrations; the tropospheric NO_{2} column is the closest to "
  "surface exposure, whereas the O_{3} total column is dominated by the stratosphere and the CO column by the "
  "regional background. Ground-based validation reports a negative bias of the TROPOMI tropospheric NO_{2} column of "
  "about 23–37% in clean to slightly polluted conditions [[verhoelst2021]]. Second, SO_{2} columns over a city "
  "without large point sources are close to the detection limit of the instrument, so their spatial pattern should be "
  "read cautiously. Third, PM_{2.5} is a model-assisted product at 0.01°, and its fine-scale pattern partly reflects "
  "the predictors used to build it.")

H2("3.3 Zonal statistics")
P("For each variable, the city mean was computed as the cell-weighted mean of the class means *m*_{i}, and the "
  "departure of each class from it as a percentage:")
equation(EQ_MEAN)
P("The share of the cell-level variance that lies between LCZ classes was measured with the correlation ratio η², "
  "where *s*_{i} is the within-class SD:")
equation(EQ_ETA, EQ_ETA2)
P("Built (LCZ 2, 3, 5, 6, 8, 9) and natural (LCZ A–G) classes were compared with a standardised difference "
  "following Cohen [[cohen1988]], where *N* is the total number of cells:")
equation(EQ_D2)
P("Adjacent 100 m cells are strongly autocorrelated because they inherit values from the same coarse source cells, "
  "so the effective sample size is far smaller than 41,982. No significance tests were therefore applied; η² and "
  "*d* are used as descriptive effect sizes. For mapping, each LCZ polygon was assigned its class mean through a "
  "table join in QGIS, and the class means were grouped into five classes with Jenks natural breaks [[jenks1967]]; "
  "the area of each map class is the sum of the areas of its member LCZs.")

H2("3.4 Ground observations")
P("Daily (24 h) NO_{2}, SO_{2}, PM_{10} and PM_{2.5} from six manual stations of the Madhya Pradesh Pollution Control "
  "Board were transcribed from the published monthly reports for February (dry winter) and September (late monsoon) "
  "2018, the two months available to the authors. Rain days and one incomplete record were excluded, and monthly "
  "station means were compared with the 24 h National Ambient Air Quality Standards (NAAQS) of 100 µg m⁻³ for PM_{10}, "
  "60 µg m⁻³ for PM_{2.5} and 80 µg m⁻³ for NO_{2} and SO_{2} [[cpcb2009]]. Station coordinates were not available, "
  "so stations could not be assigned to LCZ classes, and the comparison with the satellite layers is contextual.")

# ======================================================================= 4 RESULTS
H1("4 Results")
H2("4.1 LCZ composition and land cover")
P("Thirteen of the 17 LCZ classes occur in Bhopal (Fig. 3, Table 2). Compact high-rise (LCZ 1), open high-rise "
  "(LCZ 4), lightweight low-rise (LCZ 7) and heavy industry (LCZ 10) were not detected; at 100 m this indicates that "
  "such forms do not dominate any cell, not that they are absent on the ground. Low plants (LCZ D; 35.61%) and open "
  "low-rise (LCZ 6; 32.44%) together cover 68.05% of the area, followed by compact low-rise (LCZ 3; 9.06%), sparsely "
  "built (LCZ 9; 7.94%), water (LCZ G; 5.69%) and large low-rise (LCZ 8; 4.65%). Built classes cover 223.21 km² "
  "(54.24%) and land-cover classes 188.28 km² (45.76%). Mid-rise forms are almost absent: LCZ 2 and LCZ 5 together "
  "cover 0.64 km². The class areas on the 100 m air-quality grid follow the same order (Table 2).")
rows = []
for c, nm, px, a, sh in LCZ95:
    rows.append([f"{CODE[c]}", nm, "Built" if c < 11 else "Land cover", f"{px:,}", f"{a:.3f}", f"{sh:.2f}",
                 f"{cells100[c]:,}", f"{cells100[c] * 0.01:.2f}"])
rows.append(["Total", "13 classes", "", "45,442", "411.492", "100.00", f"{int(cells100.sum()):,}", f"{cells100.sum() * 0.01:.2f}"])
table("Table 2 Area of Local Climate Zone classes in Bhopal on the reprojected LCZ grid (95.16 m) and on the 100 m "
      "air-quality grid",
      ["LCZ", "Class", "Type", "Pixels (95 m)", "Area (km²)", "Share (%)", "Cells (100 m)", "Area (km²)"],
      rows, note="LCZ 1, 4, 7 and 10 not detected. LCZ A–G correspond to codes 11–17. The 100 m grid is the result of "
      "bilinear resampling of the air-quality layers to a grid aligned with the LCZ map; its total differs from the "
      "95 m total (419.8 against 411.5 km²) because the two grids differ in cell size and alignment and were masked "
      "separately; the ranking of the classes is the same.", widths=[1.2, 3.6, 2.1, 2.0, 1.9, 1.7, 2.0, 1.8],
      size=9, bold_last=True)
P("The composition indices describe a moderately diverse mosaic dominated by a few classes (Table 3). Shannon "
  "entropy is 1.669 nats, against a maximum of 2.565 for 13 equally large classes (*J* = 0.651). Two cells chosen at "
  "random belong to different classes in three of four cases (*D* = 0.747), yet the effective number of classes is "
  "only 5.3 (*N*_{1}) or 4.0 (*N*_{2}), and four classes account for more than 80% of the area.")
table("Table 3 Composition indices of the LCZ map and the 10 m LULC map (2017) of Bhopal",
      ["Index", "LCZ", "LULC", "Note"],
      [["Classes present *S*", "13", "7", "of 17 (LCZ) and 9 (LULC)"],
       ["Shannon entropy *H* (nats)", "1.669", "1.249", "Eq. 3"],
       ["Evenness *J*", "0.651", "0.642", "Eq. 3"],
       ["Gini–Simpson *D*", "0.747", "0.654", "Eq. 4"],
       ["Effective classes *N*_{1} = e^{H}", "5.31", "3.49", "Eq. 4"],
       ["Effective classes *N*_{2}", "3.96", "2.89", "Eq. 4"],
       ["Largest class share", "0.356 (LCZ D)", "0.417 (built)", "Berger–Parker"],
       ["Classes covering ≥ 80% of area", "4", "3", ""]],
      note="LULC indices computed from the 2017 class areas in Table 4.", widths=[5.2, 3.0, 3.0, 4.6], size=9.5)
P("The 10 m land-cover map gives a simpler picture of the same area (Table 4). Built area (41.71%) and crops "
  "(39.92%) together cover 81.63% of the city, followed by rangeland (8.53%) and water (6.90%). After aggregation "
  "to four groups, the two maps share 84.7% of their composition (*O* = 0.847) and the Jensen–Shannon divergence is "
  "0.027 bits. Water agrees most closely (5.69% against 6.90%). The LCZ map assigns 12.5 percentage points more of "
  "the city to built types and 14.0 points less to vegetated types, which is expected: built LCZs describe whole "
  "neighbourhoods, including their gardens and open ground [[stewart2012]], whereas the 10 m built-area class labels "
  "individual built pixels [[karra2021]].")
table("Table 4 Land-cover classes of the 10 m Esri LULC map (2017) and harmonised comparison with the LCZ map",
      ["LULC class (code)", "Area (km²)", "Share (%)", "Group", "LCZ (%)", "LULC (%)", "Δ (pp)"],
      [["Built area (7)", "171.567", "41.71", "Built", "54.24", "41.71", "+12.54"],
       ["Crops (5)", "164.219", "39.92", "Vegetated", "37.30", "51.34", "−14.04"],
       ["Rangeland (11)", "35.092", "8.53", "", "", "", ""],
       ["Trees (2)", "8.740", "2.12", "", "", "", ""],
       ["Flooded vegetation (4)", "3.128", "0.76", "", "", "", ""],
       ["Bare ground (8)", "0.214", "0.05", "Bare", "2.77", "0.05", "+2.72"],
       ["Water (1)", "28.398", "6.90", "Water", "5.69", "6.90", "−1.22"],
       ["Total", "411.358", "100.00", "", "100.00", "100.00", "*O* = 0.847"]],
      note="Area = pixels × 100 m². Vegetated group = crops, rangeland, trees and flooded vegetation (LULC) and LCZ A–D. "
           "Δ = LCZ share − LULC share in percentage points; JSD = 0.027 bits.",
      widths=[3.8, 2.0, 1.8, 2.1, 1.8, 1.8, 2.3], size=9.5, bold_last=True)

figure(MAPS / "LCZ new .png", "Fig. 3 Land use/land cover from the 10 m Esri Sentinel-2 map (2018 annual composite; left) "
       "and Local Climate Zones from the global LCZ map (LCZ_Filter band, nominal 2018; right) for the Bhopal study "
       "area, WGS 84 / UTM zone 43N <<fix the legend: the LULC legend heading reads “LULC Bhopal 2017” and the LCZ "
       "swatches are offset by one row; move the data note out of the layout into this caption>>", width_cm=16.0)
H2("4.2 Spatial pattern of air-quality variables")
L = lay.set_index("Layer")
def lr(k, name, n=2):
    r = L.loc[k]; return [name, r["Unit"], f(r["Minimum"], n), f(r["Maximum"], n), f(r["Mean"], n), f(r["Std. dev."], n),
                          f"{100 * r['Std. dev.'] / r['Mean']:.2f}"]
table("Table 5 Statistics of the six air-quality layers on the 100 m grid of the Bhopal study area (2018)",
      ["Variable", "Unit", "Minimum", "Maximum", "Mean", "SD", "CV (%)"],
      [lr("NO₂", "NO_{2} (tropospheric column)"), lr("CO", "CO (total column)"), lr("SO₂", "SO_{2} (total column)"),
       lr("O₃", "O_{3} (total column)"), lr("PM₂.₅", "PM_{2.5} (surface)"), lr("AOD₅₅₀", "AOD (550 nm)", 3)],
      note="Valid cells: 57.34% of the bounding rectangle (AOD 53.56% after water masking). CV = coefficient of variation.",
      widths=[4.4, 2.0, 2.0, 2.0, 2.0, 1.6, 1.6], size=9.5)
P("The six layers show different spatial structures (Fig. 4; Table 5). Tropospheric NO_{2} forms a single "
  "elongated maximum over the central and eastern built-up area, with values of about 36 µmol m⁻² in the core "
  "falling to about 27 µmol m⁻² at the western and south-western edges (2nd–98th percentile range). CO shows a weaker version of "
  "the same central maximum with a second high at the southern margin. SO_{2} has the largest relative spread "
  "(CV 32.5%) and the opposite arrangement, low over the north-central city and highest along the southern "
  "boundary. PM_{2.5} is high almost everywhere, between 40.5 and 43.7 µg m⁻³ for 96% of the cells, with lower "
  "values over the Upper Lake. AOD is highest in the south-east and the north, and its mean of 0.47 indicates a "
  "substantial aerosol load. The O_{3} total column varies by only 0.47 DU across the whole area (0.18% of its mean), "
  "which is far below the uncertainty of the product, so its map shows mainly retrieval and gridding structure.")
figure(MAPS / "Air quality parameters (2).png", "Fig. 4 Satellite-derived air-quality layers for Bhopal, 2018, on the "
       "100 m grid: SO_{2}, O_{3}, NO_{2} and CO columns from Sentinel-5P TROPOMI L3 (synthetic annual, July 2018–June "
       "2019; SO_{2} from nine months), surface PM_{2.5} from WashU ACAG and AOD at 550 nm from MODIS MAIAC (water "
       "masked). Colours are stretched between the 2nd and 98th percentiles of each layer "
       "<<remove the in-map title and data box from the layout; this caption carries the information>>", width_cm=15.0)

H2("4.3 How strongly does LCZ class structure each variable?")
P("LCZ class explains a substantial share of the spatial variance of NO_{2} and a small share for the other variables "
  "(Fig. 5a; Table 6). The between-class share is η² = 0.395 for NO_{2}, about 0.21 for SO_{2} and PM_{2.5}, 0.10 for "
  "CO and below 0.07 for AOD and O_{3}. The built–natural contrast follows the same order but with sign (Fig. 5b). "
  "NO_{2} is 7.7% higher over built than over natural LCZs, a difference of about one city-wide SD (*d* = 1.02), "
  "which corresponds to a large effect in Cohen’s terms [[cohen1988]]. SO_{2} shows the reverse, 20.5% lower over "
  "built LCZs (*d* = −0.71). For PM_{2.5} and CO the built zones are higher by less than 1% (*d* = 0.34 and 0.38), and "
  "for AOD and O_{3} the difference is negligible.")
E = ep.loc[["NO2", "SO2", "PM25", "CO", "AOD550", "O3"]]
nm = {"NO2": "NO_{2}", "SO2": "SO_{2}", "PM25": "PM_{2.5}", "CO": "CO", "AOD550": "AOD", "O3": "O_{3}"}
rr = []
for k, r in E.iterrows():
    n = 3 if k == "AOD550" else 2
    rr.append([nm[k], f"{r.eta2:.3f}", f(r.city_mean, n), f(r.city_sd, n if k != "O3" else 3), f(r.built_mean, n if k != "O3" else 3),
               f(r.natural_mean, n if k != "O3" else 3), f"{r.pct_built_vs_natural:+.2f}", f"{r.d_built_minus_natural:+.2f}"])
table("Table 6 Explanatory power of LCZ class for the six air-quality variables",
      ["Variable", "η²", "City mean", "City SD", "Built mean", "Natural mean", "Built vs natural (%)", "*d*"],
      rr, note="Built = LCZ 2, 3, 5, 6, 8, 9; natural = LCZ A–G. Means are cell-weighted (Eq. 7); η² from Eq. 8 and *d* "
               "from Eq. 9, in the units of Table 5. N = 41,982 cells (AOD 41,044).",
      widths=[2.0, 1.4, 2.0, 1.7, 2.0, 2.2, 2.4, 1.4], size=9.5)
figure(JF / "Fig_A_LCZ_explanatory_power.png", "Fig. 5 (a) Share of the cell-level variance of each air-quality variable "
       "that lies between LCZ classes (η²) and (b) standardised difference *d* between built (LCZ 2–9) and natural "
       "(LCZ A–G) classes, with the percentage difference in brackets; values are descriptive effect sizes for 41,982 "
       "autocorrelated 100 m cells", width_cm=15.5)

H2("4.4 Air quality by Local Climate Zone")
P("Table 7 gives the mean of each variable for every LCZ class, and Figs. 6–8 map these means. The NO_{2} ranking "
  "separates the built classes from the land-cover classes almost perfectly. The highest class means occur in open "
  "mid-rise (LCZ 5; 35.17 µmol m⁻², +9.4% relative to the city mean), compact low-rise (LCZ 3; 34.63, +7.7%) and "
  "large low-rise (LCZ 8; 34.30, +6.7%), followed by open low-rise (LCZ 6; +3.5%) and compact mid-rise (LCZ 2; "
  "+3.0%). Every land-cover class lies below the city mean, from water (−0.8%) to bare rock or paved (LCZ E; 28.96, "
  "−9.9%); sparsely built LCZ 9 (−3.6%) groups with them. In the Jenks map (Fig. 6b) the two highest NO_{2} classes, "
  "LCZ 2 and 6 and LCZ 3, 5 and 8, cover 190.5 km² or 46.3% of the city.")
rows7 = []
for c, nmz, *_ in LCZ95:
    m = mean.loc[c]
    rows7.append([f"{CODE[c]} {nmz}", f(m.NO2), f(m.CO), f(m.SO2, 1), f(m.O3, 2), f(m.PM25), f(m.AOD550, 3)])
cm = ep
rows7.append(["City mean", f(cm.loc['NO2', 'city_mean']), f(cm.loc['CO', 'city_mean']), f(cm.loc['SO2', 'city_mean'], 1),
              f(cm.loc['O3', 'city_mean'], 2), f(cm.loc['PM25', 'city_mean']), f(cm.loc['AOD550', 'city_mean'], 3)])
table("Table 7 Mean of the six air-quality variables in each Local Climate Zone class, Bhopal 2018",
      ["LCZ class", "NO_{2} (µmol m⁻²)", "CO (mmol m⁻²)", "SO_{2} (µmol m⁻²)", "O_{3} (DU)", "PM_{2.5} (µg m⁻³)", "AOD"],
      rows7, note="Cell counts per class as in Table 2 (100 m grid); LCZ 2 (22 cells) and LCZ 5 (34 cells) are very "
                  "small samples. AOD excludes water-masked cells.",
      widths=[4.0, 2.0, 2.0, 2.0, 2.0, 2.0, 1.6], size=9.5, bold_last=True)
P("SO_{2} reverses the ranking. The lowest class means are found in the built classes LCZ 5 (−39.1%), LCZ 2 (−29.1%), "
  "LCZ 8 (−22.9%) and LCZ 3 (−19.7%), and the highest in bare rock or paved (LCZ E; +34.7%), bush and scrub (LCZ C; "
  "+28.6%) and low plants (LCZ D; +17.1%). This pattern follows the north–south gradient of the SO_{2} layer, in "
  "which the built-up core lies in the low-value north and the farmland and scrub of the southern fringe in the "
  "high-value south (Fig. 4), rather than any plausible difference in local emissions.")
P("PM_{2.5} varies little between classes, from 40.97 µg m⁻³ in LCZ E to 42.87 µg m⁻³ in LCZ 2. The larger built classes (LCZ 2, 3, 6, 8 and 9) "
  "and low plants all lie between 42.6 and 42.9 µg m⁻³, while water (41.44), bush and scrub (41.91) and dense trees "
  "(41.99) are slightly lower (Fig. 7b). Even the cleanest class is above the Indian annual standard of 40 µg m⁻³ "
  "[[cpcb2009]] and about eight times the WHO annual guideline of 5 µg m⁻³ [[who2021]]. CO class means span only "
  "0.84 mmol m⁻² (2.3%), from LCZ E (35.36) to LCZ 5 (36.20), with the built classes on the high side (Fig. 7a).")
P("AOD and O_{3} carry little LCZ signal. The lowest AOD class means occur in open mid-rise (LCZ 5; 0.391) and dense "
  "trees (LCZ A; 0.399), and the highest in low plants (LCZ D; 0.476) and the larger built classes (0.471–0.472), "
  "but the difference between built and natural zones is −0.1% (Fig. 8a). The O_{3} class means differ by 0.15 DU in "
  "total (Fig. 8b); the map classes are therefore numerically distinct but carry no physical meaning, as noted in "
  "Section 4.2.")
figure(MAPS / "output result 1.png", "Fig. 6 Mean (a) SO_{2} and (b) NO_{2} column density (µmol m⁻²) of each LCZ class, "
       "mapped onto the LCZ map; Sentinel-5P TROPOMI L3 synthetic 2018 annual means on the 100 m grid, five classes by "
       "Jenks natural breaks <<move the in-layout data note into this caption before submission>>", width_cm=13.0)
figure(MAPS / "Output result 2.png", "Fig. 7 Mean (c) CO column density (mmol m⁻²; Sentinel-5P TROPOMI L3) and (d) surface "
       "PM_{2.5} (µg m⁻³; WashU ACAG, 2018) of each LCZ class, processed and classified as in Fig. 6", width_cm=13.0)
figure(JF / "Fig_B_LCZ_fingerprint_matrix.png", "Fig. 9 Air-quality profiles of the LCZ classes of Bhopal, 2018. Dot "
       "colour shows the departure of the class mean from the city mean in units of the city-wide SD (capped at ±1.5) "
       "and dot area is proportional to class area; rows are ordered by Ward clustering of the six standardised "
       "departures, and columns by η². The bars give the class area on the 100 m grid", width_cm=15.0)

figure(MAPS / "Output result 3.png", "Fig. 8 Mean (e) O_{3} total column (DU; Sentinel-5P TROPOMI L3) and (f) AOD at "
       "550 nm (MODIS MAIAC, 2018, water masked) of each LCZ class, processed and classified as in Fig. 6; the O_{3} "
       "classes span 0.15 DU", width_cm=13.0)
P("Standardising the class departures by the city-wide SD of each variable shows the multivariate profile of each "
  "zone (Fig. 9). Hierarchical clustering of these profiles separates two groups. The built classes LCZ 2, 3, 5, 6 "
  "and 8 share high NO_{2}, high CO and low SO_{2}. The land-cover classes, together with sparsely built LCZ 9 and "
  "bare soil, have low NO_{2} and CO and, for most of them, high SO_{2}. Bare rock or paved (LCZ E) forms its own branch, "
  "with the lowest NO_{2}, CO and PM_{2.5} and the highest SO_{2}, which reflects its location in the south-western "
  "corner of the study area rather than its surface type.")
H2("4.5 Ground observations")
s = st_m.set_index(["station", "month"])
P("The six MPPCB stations record a strong seasonal contrast (Fig. 10). In February, monthly mean PM_{10} ranged from "
  "50.1 µg m⁻³ at Paryawaran Parisar to 171.1 µg m⁻³ at Mrignayani, and five of the six stations exceeded the 24 h "
  "standard of 100 µg m⁻³; in September all stations were below it (54.2–98.1 µg m⁻³). February PM_{2.5} exceeded "
  "60 µg m⁻³ at Civil Hospital (60.4), Kolar Thana (66.5) and Mrignayani (71.9), and September values were between "
  "23.0 and 48.3 µg m⁻³. The mean of the six stations was 56.4 µg m⁻³ in February and 38.8 µg m⁻³ in September, a range "
  "that brackets the satellite-derived annual PM_{2.5} of 42.6 µg m⁻³; this agreement in magnitude is not a validation, "
  "because the comparison involves two months, six uncollocated stations and different averaging periods. NO_{2} "
  "(5.4–18.6 µg m⁻³) and SO_{2} (2.0–8.6 µg m⁻³) monthly means were far below their standards. Repeated values of "
  "4.5 µg m⁻³ for NO_{2} (32 of 175 daily records) and 2.0 µg m⁻³ for SO_{2} (67 of 175) suggest that low "
  "concentrations are reported at a fixed floor, so the lower ends of these ranges are uncertain.")
figure(JF / "Fig_C_ground_Feb_Sep.png", "Fig. 10 Monthly mean (a) PM_{10} and (b) PM_{2.5} at the six MPPCB manual stations "
       "in February and September 2018, against the 24 h NAAQS (dashed); R = residential, C = commercial, "
       "I = industrial station. Rain days and one incomplete record are excluded", width_cm=15.5)

# ======================================================================= 5 DISCUSSION
H1("5 Discussion")
H2("5.1 Urban form and pollutant patterns")
P("The clearest result is the NO_{2} contrast between built and natural LCZs. NO_{2} is short-lived and mainly emitted "
  "by traffic and combustion, so its column follows the distribution of activity more closely than the other "
  "variables, and the LCZ classes that concentrate buildings, roads and commercial land use carry the highest "
  "values. This agrees with national TROPOMI studies that place NO_{2} hotspots over urban centres "
  "[[mathew2024]], with the association between built-up area and pollutants reported for Dehradun [[dhankar2024]], with "
  "the dominance of local anthropogenic sources shown by the fall of NO_{2} in Indian cities during the 2020 "
  "lockdown [[siddiqui2022,biswal2021]], and with LCZ-based results elsewhere in which built zones carry higher pollutant levels [[wu2024,bai2026]]. In "
  "Bhopal the highest NO_{2} classes are not the densest in a vertical sense but low-rise and large low-rise fabrics "
  "(LCZ 3 and 8) and the few mid-rise cells (LCZ 5), consistent with a city whose built form is dominated by low-rise "
  "construction. Because a TROPOMI pixel of several kilometres covers many LCZ patches, the LCZ means describe where "
  "each class lies within the city-scale NO_{2} dome as much as the emissions of the class itself; the η² of 0.40 "
  "should be read as the degree to which urban form and the urban plume coincide.")
P("The reversed SO_{2} pattern illustrates this point. Its north–south gradient across the study area and the low "
  "signal-to-noise ratio of TROPOMI SO_{2} over a city without major point sources mean that the LCZ ranking "
  "reflects geography rather than urban form, and it should not be read as evidence that natural zones are more "
  "polluted by SO_{2}. Studies that found SO_{2} hotspots in India associated them with industrial clusters "
  "[[mathew2024]], and no such cluster lies inside the study area <<confirm>>. CO and AOD behave as regional "
  "quantities: their small LCZ contrasts are consistent with the long lifetime of CO and the regional character of "
  "aerosol columns.")
P("PM_{2.5} combines a modest LCZ structure (η² = 0.21) with a uniformly high level. The slightly lower values over "
  "water, trees and scrub are what one would expect from fewer local sources and some deposition, but they amount to "
  "about 1–2 µg m⁻³ against a city mean of 42.6 µg m⁻³. The ground data show the strong seasonal cycle behind the "
  "annual mean, with winter PM_{10} and PM_{2.5} above the 24 h standards at most stations, and monsoon values well "
  "below them. Both observations point to a regional and seasonal problem that local urban form modifies only at the "
  "margin.")

H2("5.2 Implications for SDG 11")
P("For SDG indicator 11.6.2, Bhopal’s satellite-derived annual PM_{2.5} of about 42.6 µg m⁻³ places the whole city "
  "above both the national annual standard and the WHO guideline [[cpcb2009,who2021]], and the LCZ analysis shows "
  "that no neighbourhood type is exempt. City-wide indicator values computed from Earth observation "
  "[[shelestov2021,bailey2023]] are therefore representative for Bhopal, but meeting them will require airshed- and "
  "season-wide measures, especially in winter. For NO_{2}, by contrast, the LCZ map identifies where intervention "
  "within the city is most likely to matter. The two highest NO_{2} map classes cover 190.5 km², but within them the "
  "compact low-rise and large low-rise zones (LCZ 3 and 8; 56.4 km²) carry the highest values. These are candidates "
  "for traffic management, cleaner freight and commercial vehicles and roadside greening, and they can be "
  "prioritised alongside heat-mitigation measures, because LCZ 3 was also reported as the hottest LCZ class in "
  "Bhopal [[mistry2025a]]. The cleaner values over water, trees and scrub support the protection of Bhopal’s lakes "
  "and green spaces under target 11.7, and the dominance of open low-rise development (32.4% of the area) suggests "
  "that the way peri-urban growth densifies (target 11.3) will influence future NO_{2} exposure.")
P("The workflow also shows how the global LCZ map can serve SDG 11 monitoring in cities without a local LCZ "
  "classification. It uses only open datasets processed in Google Earth Engine, it can be repeated for any city "
  "covered by the global map [[demuzere2022]], and the results are comparable between cities because the legend and "
  "method are the same. Similar Earth Engine–based analyses of Sentinel-5P data have been published for Kolkata "
  "[[bhaduri2025]]; adding LCZ classes to such workflows would allow intra-urban comparisons across Indian cities.")

H2("5.3 Limitations")
P("Several limitations qualify the results. The LCZ map inherits the uncertainty of the global classification, and "
  "no accuracy assessment with local reference data was possible; at 100 m, small or fragmented zones may be absorbed "
  "into neighbouring classes. The land-cover statistics refer to 2017 while the LCZ and air-quality layers refer to "
  "2018 <<delete this sentence once the 2018 statistics are inserted>>. The satellite layers have native resolutions "
  "of about 1 km or coarser, and bilinear resampling to 100 m smooths rather than sharpens their patterns, so class "
  "means for small classes (LCZ 2, 5, B and C) depend on a few source pixels; the limits of the column measurements "
  "were set out in Section 3.2. The TROPOMI annual field covers July 2018 to June 2019 and was combined with "
  "calendar-year PM_{2.5} and AOD. The ground data cover two months at six stations without coordinates, so they "
  "provide context rather than an independent check. Finally, the analysis is cross-sectional and descriptive: it "
  "shows where pollution and urban form coincide, not the causal effect of urban form on pollution.")

# ======================================================================= 6 CONCLUSIONS
H1("6 Conclusions")
P("This study combined the global LCZ map, a 10 m land-cover map and six satellite-derived air-quality variables to "
  "examine how urban form structures air quality in Bhopal in 2018. Thirteen LCZ classes cover 411.5 km², dominated "
  "by low plants and open low-rise development, and the LCZ composition is consistent with the independent "
  "land-cover map (84.7% overlap). LCZ class accounts for about 40% of the spatial variance of tropospheric NO_{2}, "
  "which is 7.7% higher over built than over natural zones and highest in compact low-rise, large low-rise and open "
  "mid-rise zones. PM_{2.5} varies little between zones but exceeds the national standard and the WHO guideline "
  "everywhere, and ground stations show that the problem peaks in winter. SO_{2}, CO, AOD and O_{3} carry little or "
  "no interpretable LCZ signal at the resolution of the available data. For SDG 11, the results suggest a two-level "
  "strategy for Bhopal: airshed-wide and seasonal action on particulate matter, and LCZ-targeted measures for "
  "NO_{2} in the zones where urban form and the urban plume coincide. Future work should add multi-year TROPOMI "
  "records, georeferenced continuous monitoring and locally validated LCZ maps to test these patterns.")

# ======================================================================= DECLARATIONS
H1("Declarations")
for head, txt in [
 ("Acknowledgements", "The authors thank the GIS Laboratory of the Department of Geography, Indira Gandhi National "
  "Tribal University, Amarkantak, for computing facilities, and the producers of the global LCZ map, the Esri land "
  "cover map, the Sentinel-5P, ACAG and MAIAC products and the MPPCB monitoring reports for making their data "
  "available."),
 ("Author contributions", "<<confirm>> M.M.: conceptualisation, data curation, formal analysis, methodology, "
  "visualisation, writing – original draft. J.P.: supervision, writing – review and editing. B.D.: validation of "
  "data processing, writing – review and editing. All authors read and approved the final manuscript."),
 ("Funding", "<<confirm>> No funding was received for this study."),
 ("Data availability", "The global LCZ map is available from Zenodo (https://doi.org/10.5281/zenodo.6364594) and in "
  "Google Earth Engine; the Esri land cover, Sentinel-5P, ACAG PM_{2.5} and MAIAC AOD data are openly available "
  "through the sources in Table 1; the MPPCB monitoring reports are published by the Madhya Pradesh Pollution "
  "Control Board. The derived per-LCZ statistics, layer statistics and station monthly means are provided as "
  "Supplementary Information (Online Resource 1). The processing scripts are available from the corresponding author "
  "on reasonable request."),
 ("Use of AI tools", "<<confirm and edit>> An AI assistant (Claude, Anthropic) was used to help draft and edit the "
  "text, write plotting code and check reference metadata. The authors designed the study, carried out the data "
  "processing and mapping, verified all numbers, citations and interpretations, and take full responsibility for the "
  "content."),
 ("Ethics approval and consent to participate", "Not applicable."),
 ("Consent for publication", "Not applicable."),
 ("Competing interests", "The authors declare no competing interests.")]:
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = Pt(4)
    r = p.add_run(head + ". "); r.bold = True; r.font.size = Pt(11)
    runs(p, txt, size=11)

# ======================================================================= REFERENCES
H1("References")
unused = [k for k in REF if k not in ORDER]
for i, k in enumerate(ORDER, 1):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.8)
    p.paragraph_format.space_after = Pt(2)
    runs(p, f"{i}.\t" + REF[k], size=10)
doc.core_properties.title = "LCZ and air quality in Bhopal (Discover Geoscience draft)"
doc.core_properties.author = ""; doc.core_properties.last_modified_by = ""; doc.core_properties.comments = ""
doc.save(OUT)
print("saved", OUT, "| refs cited:", len(ORDER), "| unused:", unused, "| equations:", EQN[0])
