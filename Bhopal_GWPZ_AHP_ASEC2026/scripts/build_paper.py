"""Build the ASEC2026 (MDPI Applied Sciences template) full paper for the Bhopal AHP-GIS GWPZ study.

Approach: open the real MDPI applsci template (converted .dot -> .docx with LibreOffice, kept in
template/), keep its front matter, floating history box, headers/footers/logo, styles and the
reference numbering definition, delete the sample body, and append our content using the template's
own MDPI_* paragraph styles. Equations are native OMML (editable Word equations) laid out in the
template's 2-column borderless equation/number table. The final build contains no highlights,
placeholders or review marks (asserted at the end of the script).

Run from the project folder:  python3 scripts/build_paper.py
"""
import copy
import re
from pathlib import Path

from docx import Document
from docx.oxml import parse_xml
from docx.shared import Emu
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "template" / "applsci-template.docx"
OUT = ROOT / "Bhopal_GWPZ_AHP_ASEC2026_FullPaper_FINAL.docx"
DASH = ROOT / "figures" / "Fig_UWPZ_analytical_dashboard.png"
MAP_TERRAIN = ROOT / "figures" / "maps" / "Fig_terrain_contour_stations_hillshade.png"
MAP_SURFACE_GWPZ = ROOT / "figures" / "maps" / "Fig_reclassified_surface_layers_and_GWPZ.png"
MAP_AQUIFER = ROOT / "figures" / "maps" / "Fig_reclassified_aquifer_thickness.png"
VALFIG = ROOT / "figures" / "Fig_validation_depth_vs_GWPZ_class.png"

W = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
     'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
     'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
TEXT_COL = 7857        # twips, MDPI text column (page 11906 - 2x720 margins - 2608 indent)
FULL_COL = 10466       # twips, full printable width

# --------------------------------------------------------------------------- references
REFS = {
    "wwdr": "United Nations. <i>The United Nations World Water Development Report 2022: Groundwater: Making the Invisible Visible</i>; UNESCO: Paris, France, 2022.",
    "gleeson": "Gleeson, T.; Wada, Y.; Bierkens, M.F.P.; van Beek, L.P.H. Water balance of global aquifers revealed by groundwater footprint. <i>Nature</i> <b>2012</b>, <i>488</i>, 197–200. https://doi.org/10.1038/nature11295.",
    "famiglietti": "Famiglietti, J.S. The global groundwater crisis. <i>Nat. Clim. Change</i> <b>2014</b>, <i>4</i>, 945–948. https://doi.org/10.1038/nclimate2425.",
    "jasechko": "Jasechko, S.; Seybold, H.; Perrone, D.; Fan, Y.; Shamsudduha, M.; Taylor, R.G.; Fallatah, O.; Kirchner, J.W. Rapid groundwater decline and some cases of recovery in aquifers globally. <i>Nature</i> <b>2024</b>, <i>625</i>, 715–721. https://doi.org/10.1038/s41586-023-06879-8.",
    "lerner": "Lerner, D.N. Identifying and quantifying urban recharge: A review. <i>Hydrogeol. J.</i> <b>2002</b>, <i>10</i>, 143–152. https://doi.org/10.1007/s10040-001-0177-1.",
    "rodell": "Rodell, M.; Velicogna, I.; Famiglietti, J.S. Satellite-based estimates of groundwater depletion in India. <i>Nature</i> <b>2009</b>, <i>460</i>, 999–1002. https://doi.org/10.1038/nature08238.",
    "asoka": "Asoka, A.; Gleeson, T.; Wada, Y.; Mishra, V. Relative contribution of monsoon precipitation and pumping to changes in groundwater storage in India. <i>Nat. Geosci.</i> <b>2017</b>, <i>10</i>, 109–117. https://doi.org/10.1038/ngeo2869.",
    "dangar": "Dangar, S.; Asoka, A.; Mishra, V. Causes and implications of groundwater depletion in India: A review. <i>J. Hydrol.</i> <b>2021</b>, <i>596</i>, 126103. https://doi.org/10.1016/j.jhydrol.2021.126103.",
    "cgwb2024": "Central Ground Water Board (CGWB). <i>National Compilation on Dynamic Ground Water Resources of India, 2024</i>; Ministry of Jal Shakti, Department of Water Resources, River Development and Ganga Rejuvenation, Government of India: Faridabad, India, 2024.",
    "naquim": "Central Ground Water Board (CGWB). <i>National Aquifer Mapping and Management Plan of Bhopal Urban Agglomerate</i>; CGWB North Central Region: Bhopal, India, 2024. Available online: https://www.cgwb.gov.in/cgwbpnm/publication-detail/1660 (accessed on 16 December 2026).",
    "diaz": "Díaz-Alcaide, S.; Martínez-Santos, P. Review: Advances in groundwater potential mapping. <i>Hydrogeol. J.</i> <b>2019</b>, <i>27</i>, 2307–2324. https://doi.org/10.1007/s10040-019-02001-3.",
    "saaty77": "Saaty, T.L. A scaling method for priorities in hierarchical structures. <i>J. Math. Psychol.</i> <b>1977</b>, <i>15</i>, 234–281. https://doi.org/10.1016/0022-2496(77)90033-5.",
    "saaty80": "Saaty, T.L. <i>The Analytic Hierarchy Process: Planning, Priority Setting, Resource Allocation</i>; McGraw-Hill: New York, NY, USA, 1980.",
    "malczewski": "Malczewski, J. GIS-based multicriteria decision analysis: A survey of the literature. <i>Int. J. Geogr. Inf. Sci.</i> <b>2006</b>, <i>20</i>, 703–726. https://doi.org/10.1080/13658810600661508.",
    "machiwal": "Machiwal, D.; Jha, M.K.; Mal, B.C. Assessment of groundwater potential in a semi-arid region of India using remote sensing, GIS and MCDM techniques. <i>Water Resour. Manag.</i> <b>2011</b>, <i>25</i>, 1359–1386. https://doi.org/10.1007/s11269-010-9749-y.",
    "rahmati": "Rahmati, O.; Nazari Samani, A.; Mahdavi, M.; Pourghasemi, H.R.; Zeinivand, H. Groundwater potential mapping at Kurdistan region of Iran using analytic hierarchy process and GIS. <i>Arab. J. Geosci.</i> <b>2015</b>, <i>8</i>, 7059–7071. https://doi.org/10.1007/s12517-014-1668-4.",
    "kumar": "Kumar, A.; Krishna, A.P. Assessment of groundwater potential zones in coal mining impacted hard-rock terrain of India by integrating geospatial and analytic hierarchy process (AHP) approach. <i>Geocarto Int.</i> <b>2018</b>, <i>33</i>, 105–129. https://doi.org/10.1080/10106049.2016.1232314.",
    "arulbalaji": "Arulbalaji, P.; Padmalal, D.; Sreelash, K. GIS and AHP techniques based delineation of groundwater potential zones: A case study from southern Western Ghats, India. <i>Sci. Rep.</i> <b>2019</b>, <i>9</i>, 2082. https://doi.org/10.1038/s41598-019-38567-x.",
    "pinto": "Pinto, D.; Shrestha, S.; Babel, M.S.; Ninsawat, S. Delineation of groundwater potential zones in the Comoro watershed, Timor Leste using GIS, remote sensing and analytic hierarchy process (AHP) technique. <i>Appl. Water Sci.</i> <b>2017</b>, <i>7</i>, 503–519. https://doi.org/10.1007/s13201-015-0270-6.",
    "wris": "India-WRIS. Water Resources Information System of India; National Water Informatics Centre, Ministry of Jal Shakti, Government of India. Available online: https://indiawris.gov.in (accessed on 16 December 2026).",
    "uwis": "National Remote Sensing Centre (NRSC), ISRO. Urban Water Body Information System (UWIS), Bhuvan Geoportal. Available online: https://bhuvan-app3.nrsc.gov.in/jjm_ver2/ (accessed on 16 December 2026).",
    "farr": "Farr, T.G.; Rosen, P.A.; Caro, E.; Crippen, R.; Duren, R.; Hensley, S.; Kobrick, M.; Paller, M.; Rodriguez, E.; Roth, L.; et al. The Shuttle Radar Topography Mission. <i>Rev. Geophys.</i> <b>2007</b>, <i>45</i>, RG2004. https://doi.org/10.1029/2005RG000183.",
    "murmu": "Murmu, P.; Kumar, M.; Lal, D.; Sonker, I.; Singh, S.K. Delineation of groundwater potential zones using geospatial techniques and analytical hierarchy process in Dumka district, Jharkhand, India. <i>Groundw. Sustain. Dev.</i> <b>2019</b>, <i>9</i>, 100239. https://doi.org/10.1016/j.gsd.2019.100239.",
    "doke": "Doke, A.B.; Zolekar, R.B.; Patel, H.; Das, S. Geospatial mapping of groundwater potential zones using multi-criteria decision-making AHP approach in a hardrock basaltic terrain in India. <i>Ecol. Indic.</i> <b>2021</b>, <i>127</i>, 107685. https://doi.org/10.1016/j.ecolind.2021.107685.",
    "ghosh": "Ghosh, A.; Adhikary, P.P.; Bera, B.; Bhunia, G.S.; Shit, P.K. Assessment of groundwater potential zone using MCDA and AHP techniques: Case study from a tropical river basin of India. <i>Appl. Water Sci.</i> <b>2022</b>, <i>12</i>, 37. https://doi.org/10.1007/s13201-021-01548-5.",
    "gee": "Gorelick, N.; Hancher, M.; Dixon, M.; Ilyushchenko, S.; Thau, D.; Moore, R. Google Earth Engine: Planetary-scale geospatial analysis for everyone. <i>Remote Sens. Environ.</i> <b>2017</b>, <i>202</i>, 18–27. https://doi.org/10.1016/j.rse.2017.06.031.",
    "mishra": "Mishra, S.; Chauhan, M.S.; Sundaramurthy, S. Assessment of groundwater trends in Bhopal, Madhya Pradesh: A statistical approach. <i>Sustainability</i> <b>2023</b>, <i>15</i>, 11971. https://doi.org/10.3390/su151511971.",
    "dwivedi": "Dwivedi, C.S.; Raza, R.; Mitra, D.; Pandey, A.C.; Jhariya, D.C. Groundwater potential zone delineation in hard rock terrain for sustainable groundwater development and management in South Madhya Pradesh, India. <i>Geogr. Environ. Sustain.</i> <b>2021</b>, <i>14</i>, 106–121. https://doi.org/10.24057/2071-9388-2020-195.",
    "jhariya": "Jhariya, D.C.; Kumar, T.; Gobinath, M.; Diwan, P.; Kishore, N. Assessment of groundwater potential zone using remote sensing, GIS and multi criteria decision analysis techniques. <i>J. Geol. Soc. India</i> <b>2016</b>, <i>88</i>, 481–492. https://doi.org/10.1007/s12594-016-0511-9.",
    "funk": "Funk, C.; Peterson, P.; Landsfeld, M.; Pedreros, D.; Verdin, J.; Shukla, S.; Husak, G.; Rowland, J.; Harrison, L.; Hoell, A.; et al. The climate hazards infrared precipitation with stations—A new environmental record for monitoring extremes. <i>Sci. Data</i> <b>2015</b>, <i>2</i>, 150066. https://doi.org/10.1038/sdata.2015.66.",
    "neteler": "Neteler, M.; Bowman, M.H.; Landa, M.; Metz, M. GRASS GIS: A multi-purpose open source GIS. <i>Environ. Model. Softw.</i> <b>2012</b>, <i>31</i>, 124–130. https://doi.org/10.1016/j.envsoft.2011.11.014.",
    "qgis": "QGIS Development Team. <i>QGIS Geographic Information System</i>, version 3.44; Open Source Geospatial Foundation Project. Available online: https://qgis.org (accessed on 16 December 2026).",
}
ORDER = []


def cite(keys):
    nums = []
    for k in keys:
        assert k in REFS, k
        if k not in ORDER:
            ORDER.append(k)
        nums.append(ORDER.index(k) + 1)
    nums = sorted(set(nums))
    parts, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        parts.append(f"{nums[i]}–{nums[j]}" if j - i >= 2 else ",".join(str(x) for x in nums[i:j + 1]))
        i = j + 1
    return "[" + ",".join(parts) + "]"


# --------------------------------------------------------------------------- inline markup
TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\^.+?\^|~.+?~|\[\[.+?\]\]|\{@[^}]+\})")


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def run_xml(text, b=False, i=False, sup=False, sub=False, hl=False, mono=False):
    rpr = ""
    if mono:
        rpr += '<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/><w:sz w:val="17"/>'
    if b:
        rpr += "<w:b/>"
    if i:
        rpr += "<w:i/>"
    if hl:
        rpr += '<w:highlight w:val="yellow"/>'
    if sup:
        rpr += '<w:vertAlign w:val="superscript"/>'
    if sub:
        rpr += '<w:vertAlign w:val="subscript"/>'
    return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def runs(text, **base):
    out = []
    for tok in TOKEN.split(text):
        if not tok:
            continue
        if tok.startswith("**"):
            out.append(run_xml(tok[2:-2], b=True, **base))
        elif tok.startswith("[["):
            out.append(run_xml("[" + tok[2:-2] + "]", hl=True, **base))
        elif tok.startswith("*"):
            out.append(run_xml(tok[1:-1], i=True, **base))
        elif tok.startswith("^"):
            out.append(run_xml(tok[1:-1], sup=True, **base))
        elif tok.startswith("~"):
            out.append(run_xml(tok[1:-1], sub=True, **base))
        elif tok.startswith("{@"):
            out.append(run_xml(cite([k.strip() for k in tok[2:-1].split(",")]), **base))
        else:
            out.append(run_xml(tok, **base))
    return "".join(out)


def html_runs(text):
    """References use <i>/<b> tags plus [[...]] highlights."""
    out = []
    for tok in re.split(r"(<i>.+?</i>|<b>.+?</b>|\[\[.+?\]\])", text):
        if not tok:
            continue
        if tok.startswith("<i>"):
            out.append(run_xml(tok[3:-4], i=True))
        elif tok.startswith("<b>"):
            out.append(run_xml(tok[3:-4], b=True))
        elif tok.startswith("[["):
            out.append(run_xml("[" + tok[2:-2] + "]", hl=True))
        else:
            out.append(run_xml(tok))
    return "".join(out)


def P(style, text="", extra_ppr="", raw_runs=None):
    r = raw_runs if raw_runs is not None else runs(text)
    return f'<w:p {W}><w:pPr><w:pStyle w:val="{style}"/>{extra_ppr}</w:pPr>{r}</w:p>'


BODY = []


def add(xml):
    BODY.append(xml)


def h1(t): add(P("MDPI21heading1", t))
def h2(t): add(P("MDPI22heading2", t))
def txt(t): add(P("MDPI31text", t))
def txt_noind(t): add(P("MDPI32textnoindent", t))
def bullet(t): add(P("MDPI38bullet", t))


# --------------------------------------------------------------------------- OMML helpers
def mr(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    return f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">{esc(t)}</m:t></m:r>'


def msub(base, sub):
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"


def msup(base, sup):
    return f"<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>"


def mfrac(num, den):
    return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"


def msum(lo, hi, body):
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/></m:naryPr>'
            f"<m:sub>{lo}</m:sub><m:sup>{hi}</m:sup><m:e>{body}</m:e></m:nary>")


def msqrt(body):
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{body}</m:e></m:rad>'


def mdelim(body, l="(", r=")"):
    return f'<m:d><m:dPr><m:begChr m:val="{l}"/><m:endChr m:val="{r}"/></m:dPr><m:e>{body}</m:e></m:d>'


def mhat(body):
    return f'<m:acc><m:accPr><m:chr m:val="̂"/></m:accPr><m:e>{body}</m:e></m:acc>'


EQN = [0]


def equation(omml):
    EQN[0] += 1
    add(f'''<w:tbl {W}><w:tblPr><w:tblW w:w="{TEXT_COL}" w:type="dxa"/><w:jc w:val="left"/><w:tblInd w:w="2608" w:type="dxa"/>
<w:tblLayout w:type="fixed"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>
<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>
<w:tblGrid><w:gridCol w:w="7427"/><w:gridCol w:w="430"/></w:tblGrid><w:tr>
<w:tc><w:tcPr><w:tcW w:w="7427" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr><w:p><w:pPr><w:pStyle w:val="MDPI39equation"/></w:pPr>
<m:oMath>{omml}</m:oMath></w:p></w:tc>
<w:tc><w:tcPr><w:tcW w:w="430" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr><w:p><w:pPr><w:pStyle w:val="MDPI3aequationnumber"/></w:pPr>{run_xml(f"({EQN[0]})")}</w:p></w:tc>
</w:tr></w:tbl>''')
    return EQN[0]


# --------------------------------------------------------------------------- tables & figures
TBL = [0]
FIG = [0]


def table(caption, header, rows, widths=None, footer=None, first_col_left=True):
    TBL[0] += 1
    add(P("MDPI41tablecaption", extra_ppr="<w:keepNext/>", raw_runs=run_xml(f"Table {TBL[0]}. ", b=True) + runs(caption)))
    n = len(header)
    widths = widths or [TEXT_COL // n] * n
    widths[-1] += TEXT_COL - sum(widths)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in widths)

    def cell(t, w, hdr, last, left):
        bd = '<w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tcBorders>' if hdr else ""
        jc = ("" if last else "<w:keepNext/>") + ('<w:jc w:val="left"/>' if left else "")
        r = runs(t, b=True) if hdr else runs(t)
        return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{bd}<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:pStyle w:val="MDPI42tablebody"/>{jc}</w:pPr>{r}</w:p></w:tc>')

    trs = []
    for ri, row in enumerate([header] + rows):
        hdr = ri == 0
        cells = "".join(cell(str(c), widths[ci], hdr, ri == len(rows), first_col_left and ci == 0)
                        for ci, c in enumerate(row))
        trh = '<w:trPr><w:tblHeader/></w:trPr>' if hdr else '<w:trPr><w:cantSplit/></w:trPr>'
        trs.append(f"<w:tr>{trh}{cells}</w:tr>")
    add(f'''<w:tbl {W}><w:tblPr><w:tblW w:w="{TEXT_COL}" w:type="dxa"/><w:jc w:val="left"/><w:tblInd w:w="2608" w:type="dxa"/>
<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="auto"/><w:bottom w:val="single" w:sz="8" w:space="0" w:color="auto"/></w:tblBorders>
<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="57" w:type="dxa"/><w:right w:w="57" w:type="dxa"/></w:tblCellMar>
<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>
<w:tblGrid>{grid}</w:tblGrid>{"".join(trs)}</w:tbl>''')
    if footer:
        add(P("MDPI43tablefooter", footer))
    else:
        add(P("MDPI31text", "", extra_ppr='<w:spacing w:before="0" w:after="0" w:line="120" w:lineRule="exact"/>'))
    return TBL[0]


def caption(text):
    add(P("MDPI51figurecaption", raw_runs=run_xml(f"Figure {FIG[0]}. ", b=True) + runs(text)))


def map_placeholder(what, panels, height_in=3.6):
    """Empty dashed box the authors paste their QGIS map into."""
    FIG[0] += 1
    h = int(height_in * 1440)
    lines = [P("MDPI52figure", raw_runs=run_xml(f"[ Paste Figure {FIG[0]} here — {what} ]", b=True, hl=True))]
    if panels:
        lines.append(P("MDPI52figure", raw_runs=run_xml(panels, i=True), extra_ppr='<w:spacing w:before="60" w:after="0"/>'))
    lines.append(P("MDPI52figure", raw_runs=run_xml(
        "Export from QGIS Print Layout at ≥300 dpi; replace this whole box with the image (keep the caption below).",
        i=False), extra_ppr='<w:spacing w:before="60" w:after="0"/>'))
    dashed = '<w:top w:val="dashed" w:sz="8" w:space="0" w:color="808080"/><w:left w:val="dashed" w:sz="8" w:space="0" w:color="808080"/><w:bottom w:val="dashed" w:sz="8" w:space="0" w:color="808080"/><w:right w:val="dashed" w:sz="8" w:space="0" w:color="808080"/>'
    add(f'''<w:tbl {W}><w:tblPr><w:tblW w:w="{FULL_COL}" w:type="dxa"/><w:jc w:val="center"/>
<w:tblBorders>{dashed}</w:tblBorders><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid><w:gridCol w:w="{FULL_COL}"/></w:tblGrid>
<w:tr><w:trPr><w:trHeight w:val="{h}" w:hRule="exact"/></w:trPr><w:tc><w:tcPr><w:tcW w:w="{FULL_COL}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="F4F4F4"/><w:vAlign w:val="center"/></w:tcPr>
{"".join(lines)}</w:tc></w:tr></w:tbl>''')
    return FIG[0]


PENDING_IMAGES = []


def image_figure(path, width_twips=FULL_COL):
    FIG[0] += 1
    marker = f"__IMG_{FIG[0]}__"
    add(P("MDPI52figure", extra_ppr="<w:keepNext/>", raw_runs=run_xml(marker)))
    PENDING_IMAGES.append((marker, path, width_twips))
    return FIG[0]


# =========================================================================== CONTENT
C = {}  # figure / table numbers for cross-referencing are fixed by build order below

# ---------------- 1. Introduction
h1("1. Introduction")
txt("Groundwater is the largest store of accessible liquid freshwater and a central component of the "
    "water–energy–environment nexus: it supplies roughly half of the water withdrawn for domestic use worldwide, "
    "sustains baseflow to rivers and wetlands, and buffers societies against drought {@wwdr}. At the global scale, "
    "however, abstraction in many aquifers now exceeds natural replenishment. The groundwater footprint of the world’s "
    "aquifers has been estimated at about 3.5 times their actual area, driven by a small number of heavily "
    "over-exploited systems {@gleeson}, and groundwater depletion has been described as a far greater threat to global "
    "water security than is commonly acknowledged {@famiglietti}. A recent synthesis of measurements from about 170,000 "
    "monitoring wells in more than 40 countries reported widespread and, in about 30% of regional aquifers, "
    "accelerating water-level declines during the 21st century, alongside some cases of recovery where recharge was "
    "deliberately managed {@jasechko}. Urban areas add a distinctive layer of complexity: sealed surfaces reduce "
    "direct infiltration, whereas leaking supply mains, sewers and drainage channels create new and poorly quantified "
    "recharge pathways {@lerner}.")
txt("India is the world’s largest user of groundwater and one of the clearest examples of this global pressure. "
    "Satellite gravimetry revealed a net groundwater loss of about 109 km^3^ in north-western India between 2002 and 2008, "
    "largely attributable to irrigation pumping {@rodell}, while subsequent work showed that long-term changes in "
    "monsoon precipitation, together with abstraction, control groundwater-storage variability across much of the "
    "country {@asoka}. A national review identified irrigation pumping as the primary driver of depletion and "
    "emphasised the need for improved recharge assessment and aquifer-level management {@dangar}. The most recent "
    "national assessment places the total annual groundwater recharge at 446.90 billion cubic metres (bcm) and annual "
    "extraction at 245.64 bcm, corresponding to a national stage of extraction of about 60.5% {@cgwb2024}. Because "
    "these averages conceal sharp local contrasts, spatially explicit tools that identify where groundwater is most "
    "likely to occur and be replenished are required for planning at the city scale.")
txt("Groundwater potential zone (GWPZ) mapping addresses this need by combining the surface and subsurface factors "
    "that govern infiltration, storage and transmission of water {@diaz}. Among the multi-criteria decision analysis "
    "(MCDA) techniques used in a geographic information system (GIS), the Analytical Hierarchy Process (AHP) "
    "{@saaty77,saaty80} remains the most widely applied, because it converts expert pairwise judgements into "
    "explicit, reproducible criterion weights and provides a consistency check on those judgements {@malczewski}. "
    "AHP–GIS approaches have been applied to semi-arid, hard-rock, mining-affected and tropical river-basin settings "
    "in India and elsewhere {@machiwal,rahmati,kumar,arulbalaji,pinto,murmu,doke,ghosh,jhariya}, including the hard-rock terrain of southern Madhya Pradesh, where AHP-derived zones were used to guide groundwater development {@dwivedi}. A recurring weakness in this literature, "
    "however, is validation: many studies stop at the classified map, or compare it with a small number of well yields, "
    "and few urban applications test the zonation against independently observed groundwater levels {@diaz}.")
txt("Bhopal, the capital of Madhya Pradesh in central India, is a rapidly growing city whose water supply relies on "
    "a combination of surface reservoirs and groundwater. The Central Ground Water Board (CGWB) has recently prepared a "
    "dedicated aquifer-mapping and management plan for the Bhopal urban agglomerate, which covers about 416 km^2^ in the "
    "southern part of Bhopal district and includes an artificial-recharge component {@naquim}. Heterogeneous terrain, "
    "contrasting hard-rock aquifer units and continuing urban expansion make the spatial distribution of groundwater "
    "potential within the city uneven, yet an open, GIS-based GWPZ assessment for the city that integrates terrain, "
    "climatic and aquifer information and is checked against independent groundwater-level observations has not, to our "
    "knowledge, been reported. The area is underlain mainly by Deccan Trap basalt flows, with Vindhyan sandstone and "
    "shale and minor alluvium; in the basalt, groundwater occurs under water-table conditions in the weathered and "
    "vesicular zone, generally within about 15 m bgl, and under semi-confined to confined conditions at depth where "
    "massive and vesicular flows alternate, whereas the compact Vindhyan sandstone has poor primary permeability. The "
    "stage of groundwater extraction in the assessment unit that contains the city is about 71%, placing it in the "
    "semi-critical category {@naquim}, and a 22-year statistical analysis of groundwater monitoring records for Bhopal "
    "has identified significant trends in several groundwater-quality parameters {@mishra}.")
add(P("MDPI35textbeforelist", "Against this background, the objectives of this study are:"))
add(P("MDPI37itemize", "to prepare standardised thematic layers for Bhopal city from authentic public sources—four "
      "weighted criteria (distance to drainage, slope, elevation and rainfall) and two supporting hydrogeological "
      "layers (aquifer type and aquifer thickness);"))
add(P("MDPI37itemize", "to derive criterion weights with the AHP and integrate the four reclassified criteria through a "
      "weighted overlay (raster calculation) in QGIS to delineate five groundwater-potential zones; and"))
add(P("MDPI37itemize", "to evaluate the resulting zonation against independent groundwater-level observations from "
      "urban monitoring wells, and to discuss its use for recharge prioritisation and urban groundwater planning."))

# ---------------- 2. Materials and Methods
h1("2. Materials and Methods")
txt_noind("The workflow comprised five stages (Figure 1): (i) data acquisition, (ii) preparation of thematic layers, (iii) clipping to the study area, "
          "(iv) reclassification to a common five-class suitability scale, and (v) AHP weighting and weighted overlay, "
          "followed by an independent check against observed groundwater levels. All processing was performed in QGIS "
          "{@qgis} version 3.44, in the WGS 84 / UTM Zone 43N projected coordinate system (EPSG:32643).")
image_figure(ROOT / "figures" / "Fig_methodology_flowchart.png")
caption("Methodological workflow adopted for the AHP–GIS delineation and evaluation of groundwater potential zones in "
        "Bhopal city. Surface data (Google Earth Engine) yield the four weighted criteria; India-WRIS aquifer type and "
        "thickness are reclassified as supporting layers but are not weighted in the overlay (grey); the "
        "groundwater-level observations from CGWB and Bhuvan–UWIS are used only for the independent evaluation.")
C["fig_flow"] = FIG[0]

h2("2.1. Study Area")
txt("The study area is the urban area of Bhopal city (approximately centred on 23.25° N, 77.41° E) in central India "
    "(Figure 2). The hill-shade and contours show a broadly gentle surface interrupted by a ridge-and-scarp belt that "
    "runs through the centre of the city and along its south-western margin, while the river network drains mainly "
    "towards the south and south-east. After clipping and the removal of background pixels (Section 2.4), the valid analysis area of the final "
    "groundwater-potential raster is 408.25 km^2^, close to the ≈416 km^2^ reported by CGWB for the Bhopal urban "
    "agglomerate {@naquim}. The city boundary used for clipping was digitised by the authors in QGIS.")
image_figure(MAP_TERRAIN)
caption("Study area and terrain context of Bhopal city: contour lines derived from the SRTM DEM (top left); groundwater-"
        "level monitoring stations used for evaluation (January, pre-monsoon and November 2022) and the river network "
        "(top right); and hill-shade derived from the SRTM DEM (bottom left; shading values 110–233). The blue outline "
        "is the city boundary used for clipping.")
C["fig_study"] = FIG[0]

h2("2.2. Data Acquisition")
txt("All inputs were obtained from authentic, publicly accessible government or open sources (Table 1). "
    "Hydrogeological information—aquifer type and aquifer thickness—was obtained from the Water Resources Information "
    "System of India (India-WRIS) {@wris}. Independent groundwater-level observations, expressed as depth to water in "
    "metres below ground level (m bgl), were compiled from the groundwater monitoring data of the Central Ground Water "
    "Board (CGWB) and the Urban Water Information System (UWIS) of the Bhuvan geoportal operated by NRSC–ISRO {@uwis} "
    "for January 2022, the 2022 pre-monsoon season (May) and November 2022. "
    "The Shuttle Radar Topography Mission (SRTM) DEM {@farr} at 1 arc-second (GEE collection USGS/SRTMGL1_003) and "
    "the Climate Hazards Group InfraRed Precipitation with Station data (CHIRPS) {@funk} daily rainfall (GEE collection "
    "UCSB-CHG/CHIRPS/DAILY) were accessed and exported through Google Earth Engine {@gee}; the daily CHIRPS values "
    "were summed to the 2022 annual total. Contours and a hill-shade derived from the DEM (Figure 2) were used only for terrain interpretation and visual quality control, not as "
    "weighted criteria.")
table("Datasets, sources and derived thematic layers.",
      ["Dataset", "Source", "Native format / resolution", "Derived layer"],
      [["Digital Elevation Model", "SRTM {@farr} via Google Earth Engine {@gee}", "Raster; 1 arc-second (≈30 m)", "Elevation (DEM); slope; drainage"],
       ["Drainage network", "Derived from the SRTM DEM with GRASS GIS {@neteler} in QGIS", "Raster → vector; 30 m", "Distance to drainage"],
       ["Rainfall", "CHIRPS daily {@funk} via Google Earth Engine {@gee}; 2022 annual total", "Raster; 0.05° (≈5.5 km)", "Annual rainfall (2022)"],
       ["Aquifer type", "India-WRIS {@wris}", "Vector; analysed on ≈1.02 km cells", "Aquifer class (supporting)"],
       ["Aquifer thickness", "India-WRIS {@wris}", "Vector; analysed on ≈1.02 km cells", "Thickness class (supporting)"],
       ["Groundwater level", "CGWB monitoring data; Bhuvan UWIS, NRSC–ISRO {@uwis}", "Point observations (m bgl)", "Independent evaluation data"],
       ["Study-area boundary", "Digitised by the authors in QGIS", "Vector polygon", "Clip mask"]],
      widths=[1750, 2350, 1900, 1857])
C["tab_data"] = TBL[0]

h2("2.3. Preparation of Thematic Layers in QGIS")
txt("All layers were projected to a common coordinate system and snapped to the 30 m grid of the DEM so that every "
    "cell of the overlay referred to the same ground location. The four weighted criteria and the two supporting "
    "layers were prepared as follows:")
bullet("**Elevation (DEM):** the DEM exported from GEE was mosaicked (Raster ▸ Miscellaneous ▸ Merge) and reprojected "
       "(Warp) to the common grid. Low-lying terrain favours the accumulation of runoff and infiltration;")
bullet("**Slope:** slope in degrees was computed from the DEM with Raster ▸ Analysis ▸ Slope. Gentle slopes retain "
       "runoff for longer and favour infiltration, whereas steep slopes promote rapid surface runoff;")
bullet("**Distance to drainage:** the stream network was extracted from the DEM with the GRASS GIS {@neteler} "
       "modules r.watershed and r.stream.extract run in QGIS, rasterised, and the Euclidean distance from every "
       "cell to the nearest channel was computed with Raster ▸ Analysis ▸ Proximity (Raster Distance). Cells close to "
       "channels receive more recharge from streamflow;")
bullet("**Rainfall:** the 2022 annual CHIRPS total was resampled directly to the common 30 m grid, without "
       "interpolation. Because the native CHIRPS grid (0.05°, ≈5.5 km) is far coarser than the analysis grid, the "
       "resampled layer keeps the blocky structure of the source cells; the 30 m cell size of this layer therefore "
       "reflects resampling, not the resolution of the rainfall information. Rainfall is the principal input of recharge;")
bullet("**Aquifer type and aquifer thickness:** the WRIS aquifer polygons were converted to rasters with Rasterize "
       "(vector to raster) on their own attribute fields. Their class statistics are reported on cells of ≈1.02 km "
       "(≈1.043 km^2^ per cell), reflecting the coarse scale of the source mapping. Both layers were reclassified and "
       "mapped as supporting hydrogeological evidence (Section 3.1) but were not entered in the weighted overlay, so their "
       "coarse grid does not propagate into the groundwater-potential map.")

h2("2.4. Clipping to the Study Area")
txt("Each prepared raster was clipped to the study-area boundary with Raster ▸ Extraction ▸ Clip Raster by Mask Layer, "
    "using the same boundary polygon, target resolution and alignment for every layer, and with cells outside the "
    "boundary written as NoData. In the final groundwater-potential raster, 130 cells (0.117 km^2^) carry the value 0; "
    "these were treated as background and excluded from all area statistics, leaving 453,611 valid 30 m cells "
    "(408.25 km^2^). The excluded cells amount to 0.03% of the clipped raster, so their treatment does not "
    "materially affect the reported class shares.")

h2("2.5. Reclassification")
txt(f"Because the layers are measured in different units, each was reclassified (Raster ▸ Analysis ▸ "
    f"Reclassify by Table / r.reclass) onto a common ordinal scale from 1 (very low) to 5 (very high) suitability for "
    f"groundwater occurrence. The direction of each reclassification follows the hydrogeological reasoning in Section "
    f"2.3 and is summarised in Table {TBL[0] + 1}. The layers exported from GEE carried natural-breaks (Jenks) classes; "
    f"during reclassification in QGIS these were adjusted to five equal intervals spanning the range of each clipped "
    f"layer, so that every criterion is scored on the same 1–5 scale.")
table("Reclassification scheme of the thematic layers (5 = highest groundwater potential).",
      ["Criterion", "Direction of suitability", "Class 5 (very high)", "Class 1 (very low)", "Class limits"],
      [["Elevation (DEM)", "Lower → higher", "Lowest terrain", "Highest terrain", "Equal interval"],
       ["Slope", "Gentler → higher", "Gentlest slopes", "Steepest slopes", "Equal interval"],
       ["Distance to drainage", "Nearer → higher", "Nearest to channels", "Farthest from channels", "Equal interval"],
       ["Rainfall (2022)", "Wetter → higher", "Highest total", "Lowest total", "Equal interval"],
       ["Aquifer type", "More productive → higher", "Most productive unit", "Least productive unit", "Ranked units"],
       ["Aquifer thickness", "Thicker → higher", "Thickest section", "Thinnest section", "Equal interval"]],
      widths=[1600, 1757, 1550, 1550, 1400],
      footer="Classes 2–4 are intermediate. Aquifer type and thickness are supporting layers and are not weighted in "
             "the overlay.")
C["tab_reclass"] = TBL[0]

h2("2.6. Analytical Hierarchy Process (AHP)")
txt("Criterion weights for the four surface criteria were derived with the AHP {@saaty77,saaty80}. Each pair of "
    "criteria was compared on Saaty’s 1–9 scale, where 1 indicates equal importance and 9 the extreme importance of one "
    "criterion over another, to build a reciprocal pairwise comparison matrix **A** = [*a*~ij~] with")
equation(msub(mr("a"), mr("ji")) + mr("=") + mfrac(mr("1"), msub(mr("a"), mr("ij"))) + mr(",") + mr(" ")
         + msub(mr("a"), mr("ii")) + mr("=1"))
txt_noind("Each column of **A** was normalised by its column sum,")
equation(msub(mr("n"), mr("ij")) + mr("=") + mfrac(msub(mr("a"), mr("ij")),
         msum(mr("i=1"), mr("n"), msub(mr("a"), mr("ij")))))
txt_noind("and the weight of criterion *i* was taken as the mean of its normalised row,")
equation(msub(mr("W"), mr("i")) + mr("=") + mfrac(mr("1"), mr("n")) + msum(mr("j=1"), mr("n"), msub(mr("n"), mr("ij")))
         + mr(",") + mr(" ") + msum(mr("i=1"), mr("n"), msub(mr("W"), mr("i"))) + mr("=1"))
txt_noind("which approximates the normalised principal eigenvector of **A**. The logical coherence of the judgements is "
          "expressed by the consistency index (CI) and the consistency ratio (CR),")
equation(mr("CI", True) + mr("=") + mfrac(msub(mr("λ"), mr("max", True)) + mr("−") + mr("n"), mr("n") + mr("−1")))
equation(mr("CR", True) + mr("=") + mfrac(mr("CI", True), mr("RI", True)))
txt_noind("where λ~max~ is the principal eigenvalue of **A**, *n* = 4 is the number of weighted criteria and RI = 0.90 is "
          "Saaty’s random consistency index for *n* = 4 {@saaty80}; judgements are acceptable when CR < 0.10. "
          "The resulting weights (Table "
          f"{TBL[0] + 1}) give distance to drainage the largest influence, followed by slope, with elevation and rainfall "
          "weighted equally. Distance to drainage was judged twice as important as slope and four times as important as "
          "elevation and rainfall, slope twice as important as elevation and rainfall, and elevation and rainfall equally "
          "important. These judgements are mutually consistent (λ~max~ = 4.00, CI = 0.00, CR = 0.00), and the derived "
          "weights (0.50, 0.25, 0.125 and 0.125) were rounded to two decimals for the overlay, with distance to drainage "
          "set to 0.49 so that the weights sum to one.")
table("Pairwise comparison matrix and AHP weights of the four groundwater-potential criteria.",
      ["Criterion", "R~D~", "R~S~", "R~DEM~", "R~P~", "Weight (W~i~)", "Weight used"],
      [["Distance to drainage (R~D~)", "1", "2", "4", "4", "0.500", "0.49"],
       ["Slope (R~S~)", "1/2", "1", "2", "2", "0.250", "0.25"],
       ["Elevation (R~DEM~)", "1/4", "1/2", "1", "1", "0.125", "0.13"],
       ["Rainfall (R~P~)", "1/4", "1/2", "1", "1", "0.125", "0.13"],
       ["Column sum", "2", "4", "8", "8", "1.000", "1.00"]],
      widths=[2257, 800, 800, 900, 800, 1200, 1100], first_col_left=True,
      footer="λ~max~ = 4.00; CI = 0.00; RI = 0.90; CR = 0.00. Aquifer type and aquifer thickness were reclassified as "
             "supporting layers (Figure 4) and carry no weight.")
C["tab_ahp"] = TBL[0]

h2("2.7. Weighted Overlay through Raster Calculation")
txt("The reclassified criteria were integrated by weighted linear combination in the QGIS Raster Calculator to obtain a "
    "groundwater-potential index (GWP) for every cell *x*,")
equation(mr("GWP", True) + mdelim(mr("x")) + mr("=") + msum(mr("i=1"), mr("n"), msub(mr("W"), mr("i"))
         + msub(mr("R"), mr("i")) + mdelim(mr("x"))))
EQ_GEN = EQN[0]
txt_noind("where *W*~i~ is the AHP weight and *R*~i~(*x*) the reclassified score (1–5) of criterion *i* at cell *x*. With "
          f"the weights of Table {C['tab_ahp']}, Equation ({EQ_GEN}) becomes")
equation(mr("GWP", True) + mdelim(mr("x")) + mr("=0.49") + msub(mr("R"), mr("D")) + mdelim(mr("x"))
         + mr("+0.25") + msub(mr("R"), mr("S")) + mdelim(mr("x")) + mr("+0.13") + msub(mr("R"), mr("DEM", True))
         + mdelim(mr("x")) + mr("+0.13") + msub(mr("R"), mr("P")) + mdelim(mr("x")))
txt_noind("where *R*~D~, *R*~S~, *R*~DEM~ and *R*~P~ are the reclassified distance-to-drainage, slope, elevation and "
          "rainfall scores. In the QGIS Raster Calculator this was entered in the form")
add(P("MDPI32textnoindent", extra_ppr='<w:ind w:left="2835"/><w:jc w:val="left"/>', raw_runs=run_xml(
    '("DRN_rc@1"*0.49) + ("SLP_rc@1"*0.25) + ("DEM_rc@1"*0.13) + ("RNF_rc@1"*0.13)', mono=True)))
txt_noind("Because the weights sum "
          "to one and every input lies between 1 and 5, GWP also lies between 1 and 5. The continuous index was finally "
          "reclassified into five groundwater-potential zones—very low (1), low (2), moderate (3), high (4) and very high "
          "(5)—with five equal-interval class limits, the same scheme used for the input layers.")

h2("2.8. Evaluation against Independent Groundwater-Level Observations")
txt("The zonation was evaluated with groundwater-level observations that played no part in its construction. Depth "
    "to water decreases where infiltration and storage are favourable, so a valid zonation should show shallower water "
    "levels in higher-potential classes, i.e., a negative association between GWPZ class and depth to water. The GWPZ "
    "class at each monitoring location was extracted with the Sample Raster Values tool, and the association was "
    "quantified with Pearson’s correlation coefficient (*r*), Spearman’s rank correlation (ρ) with its two-sided "
    "*p*-value—appropriate for an ordinal predictor—and an ordinary least-squares regression of depth to water on GWPZ "
    "class, whose fit was summarised by the coefficient of determination (*R*^2^), the root-mean-square error (RMSE) and "
    "the mean absolute error (MAE):")
yk = msub(mr("y"), mr("k"))
yhk = msub(mhat(mr("y")), mr("k"))
equation(mr("RMSE", True) + mr("=") + msqrt(mfrac(mr("1"), mr("N")) + msum(mr("k=1"), mr("N"),
         msup(mdelim(yk + mr("−") + yhk), mr("2")))))
equation(mr("MAE", True) + mr("=") + mfrac(mr("1"), mr("N")) + msum(mr("k=1"), mr("N"), mdelim(yk + mr("−") + yhk, "|", "|")))
txt_noind("where *y*~k~ is the observed and *ŷ*~k~ the regression-predicted depth to water at observation *k*, and *N* is "
          "the number of observations. Class-wise mean depths to water were also compared, and depths in the high and "
          "very high zones were compared with those in the remaining zones with a one-sided Mann–Whitney *U* test. "
          "Because some locations were observed in more than one period, the rank correlation was also computed on "
          "location means. Because this comparison uses "
          "a single, non-probabilistic set of monitoring wells, it is treated as a consistency check of the zonation "
          "against field evidence, not as a classification-accuracy assessment.")
import csv as _csv
_wl = list(_csv.DictReader(open(ROOT / "data" / "derived_water_levels_15_locations_2022.csv")))
txt("The groundwater-level observations come from 15 monitoring locations inside the city boundary (Figure 2), "
    "mostly dug wells labelled ‘Bhopal Urban’ in the source records, plus wells at Ahmedpur and Chichli and the Misrod "
    "deep bore-well piezometer. Three 2022 periods are available (Table "
    f"{TBL[0] + 1}; Figure {FIG[0] + 1}). January 2022 values exist for all 15 locations (16 readings, because one "
    "location carries two different readings, 2.8 and 1.8 m bgl). The pre-monsoon (May) 2022 values cover 7 locations, "
    "and the November 2022 value covers 1 (the Misrod piezometer). A November reading of 6.12 m bgl at Chichli was "
    "excluded because it is identical to the Berasia value in the November source sheet and is inconsistent with the "
    "pre-monsoon reading at the same well; the evaluation therefore uses 24 observations at 15 locations. January values were taken from the January sheet of the "
    "groundwater workbook and matched to the locations by their exact coordinates. Mean depth to water was 3.54 m bgl in "
    "January (range 1.00–7.90 m; n = 16), 3.56 m bgl in the pre-monsoon season (1.51–5.11 m; n = 7) and 3.28 m bgl in "
    "November (n = 1). At all seven wells observed in both January and the pre-monsoon season, the water table was deeper "
    "before the monsoon, by 0.31–2.51 m (mean 1.31 m). This is consistent with dry-season abstraction and the absence of "
    "recharge between January and May. The district-wide records outside the city (the 2019 August sheet and the November "
    "2022 India-WRIS sheet, which has no coordinates) were not used.")
table("Groundwater-level observations (depth to water, m bgl) at the 15 monitoring locations inside Bhopal city, 2022.",
      ["ID", "Station", "Lat. (°N)", "Long. (°E)", "Jan. 2022", "Pre-monsoon 2022", "Nov. 2022"],
      [[r["Loc"], r["Station"], r["Latitude"], r["Longitude"], r["Jan_2022"] or "—",
        r["PreMonsoon_2022"] or "—", r["Nov_2022"] or "—"] for r in _wl],
      widths=[620, 1330, 1150, 1150, 1000, 1377, 1230],
      footer="L08 has two January readings in the source sheet. Missing values (—) indicate no observation in that "
             "period; the Chichli (L14) November value was excluded (see text). Sources: CGWB groundwater monitoring data (2022); Bhuvan UWIS, NRSC–ISRO.")
C["tab_wl"] = TBL[0]
image_figure(ROOT / "figures" / "Fig_water_levels_2022_by_period.png")
caption("Observed depth to groundwater at the 15 monitoring locations in January, pre-monsoon (May) and November 2022. "
        "Dots are individual observations (jittered horizontally only), black bars are period means, and grey lines join "
        "the same location across periods. The depth axis increases downward.")
C["fig_wl"] = FIG[0]

# ---------------- 3. Results
h1("3. Results")
h2("3.1. Thematic Layers")
txt(f"The reclassified hydrogeological layers are mapped in Figure {FIG[0] + 1} and the four reclassified surface "
    f"layers in Figure {FIG[0] + 2} (left panels). In the elevation layer, the lower terrain of the south and east is "
    "rated very high, whereas the higher ground of the centre and north-west is rated moderate to low, with isolated "
    "very-low hill tops. The distance-to-drainage layer forms continuous high-to-very-high corridors along the channel "
    "network. The rainfall layer is coarse and blocky, reflecting the resolution of the source grid; it rates the north "
    "and north-east higher and the west lower. The slope layer is predominantly very high (gentle slopes), with low and "
    "very-low classes confined to the central and south-western scarps. "
    f"Summary statistics of the reclassified layers (Figure {FIG[0] + 3}d) show that slope is the most uniformly favourable "
    "criterion (mean class 4.58 ± 0.71), consistent with the generally gentle relief of the city, whereas aquifer "
    "thickness is the least favourable (2.69 ± 0.97); distance to drainage (3.46 ± 1.13) and rainfall (2.90 ± 0.79) "
    "occupy intermediate positions. These means and standard deviations describe the distribution of the ordinal 1–5 "
    "codes rather than physical slope, thickness or rainfall values; they are used here only to compare how favourable "
    "each criterion is across the city, and the same caveat applies to the class-code statistics reported later.")
txt(f"The two hydrogeological layers differ markedly (Figure {FIG[0] + 1}; Table {TBL[0] + 1}). Aquifer-type classes 4–5 occupy 81.68% of "
    "the valid aquifer area, indicating that most of the city is underlain by aquifer units rated as favourable, whereas "
    "thickness classes 4–5 account for only 18.78%, with classes 2–3 dominating (74.11%). Thus, favourable aquifer "
    "material is widespread, but thick saturated sections are confined to a limited part of the city. Spatially, the "
    "aquifer-type layer is least favourable along the western margin and most favourable in the north and in a large "
    "block in the south-centre, whereas the thickness layer is most favourable in the south-west and least favourable "
    "in the north and in a block in the south-east, so the two layers are partly complementary rather than redundant. "
    "Both maps show the ≈1 km cell structure of the source data. Because these layers were not weighted in the "
    "overlay, they serve here as independent hydrogeological context for interpreting the zonation rather than as inputs "
    "to it.")
image_figure(MAP_AQUIFER)
caption("Reclassified hydrogeological layers of Bhopal city on the five-class scale (1 = very low, 5 = very high "
        "groundwater potential): aquifer type (left) and aquifer thickness (right), derived from India-WRIS aquifer data "
        "and processed in QGIS 3.44. The blocky pattern reflects the ≈1 km cells of the source data.")
C["fig_aq"] = FIG[0]
table("Area distribution of the reclassified hydrogeological layers (≈1.02 km cells; valid cells only).",
      ["Class", "Aquifer type: area (km²)", "Aquifer type: share (%)", "Thickness: area (km²)", "Thickness: share (%)"],
      [["1", "10.43", "2.54", "29.21", "7.11"],
       ["2", "31.30", "7.63", "167.97", "40.86"],
       ["3", "33.39", "8.14", "136.67", "33.25"],
       ["4", "209.71", "51.15", "55.30", "13.45"],
       ["5", "125.20", "30.53", "21.91", "5.33"],
       ["Total", "410.02", "100.00", "411.06", "100.00"]],
      widths=[1257, 1650, 1650, 1650, 1650], first_col_left=False,
      footer="Aquifer type: one 0-valued cell (1.04 km²) excluded. Totals differ slightly from the 408.25 km² GWPZ area "
             "because of the coarser cell size of these layers.")
C["tab_aq"] = TBL[0]

h2("3.2. Groundwater Potential Zones")
txt(f"The final groundwater-potential map (Figure {FIG[0] + 1}, right) and its area statistics (Table {TBL[0] + 1}; "
    f"Figure {FIG[0] + 2}) show that potential is generally favourable across the city. The very high zone is the largest "
    "class, covering 128.09 km^2^ (31.38%), followed by the high (110.44 km^2^; 27.05%) and moderate (104.81 km^2^; "
    "25.67%) zones. Together, the high and very high zones account for 58.43% (238.52 km^2^) of the valid area, whereas "
    "the low and very low zones cover 15.90% (64.92 km^2^), of which the very low class occupies only 7.58 km^2^ (1.86%). "
    "The mean of the GWPZ class codes is 3.72 ± 1.11.")
txt("Spatially, the very high zone forms elongated, continuous belts that follow the drainage corridors, most "
    "extensively in the north, east and south-east of the city and along a west–east band in the west-centre. The low "
    "zone dominates the western part of the city, where the rainfall layer is least favourable, and a central tract "
    "that coincides with the ridge-and-scarp belt visible in the hill-shade (Figure 2). Very-low cells are scattered as "
    "narrow strips along these central and south-western scarps and as small patches on the western and south-western "
    "margins. Moderate and high classes occupy the transitional areas between drainage corridors. This banded, "
    "corridor-following pattern is the direct expression of the weighting: distance to drainage carries almost half of "
    "the total weight (0.49), so the drainage buffers largely set the class boundaries, while slope (0.25) lowers the "
    "potential along the scarps and elevation and rainfall (0.13 each) modulate it more broadly.")
image_figure(MAP_SURFACE_GWPZ)
caption("AHP–GIS delineation of groundwater potential zones in Bhopal city. Left: reclassified surface criteria—"
        "elevation (DEM), distance to drainage, rainfall and slope—on the five-class scale (red = very low, dark green = "
        "very high). Right: final groundwater potential zones (very low to very high), with north arrow and scale bar.")
C["fig_gwpz"] = FIG[0]
table("Area statistics of the groundwater potential zones (30 m cells; 0-valued background excluded).",
      ["GWPZ class", "Raster value", "Pixel count", "Area (km²)", "Share of valid area (%)"],
      [["Very low", "1", "8,426", "7.58", "1.86"],
       ["Low", "2", "63,707", "57.34", "14.04"],
       ["Moderate", "3", "116,451", "104.81", "25.67"],
       ["High", "4", "122,707", "110.44", "27.05"],
       ["Very high", "5", "142,320", "128.09", "31.38"],
       ["Total (valid area)", "—", "453,611", "408.25", "100.00"]],
      widths=[1857, 1300, 1500, 1500, 1700],
      footer="Shares are computed from pixel counts (pixel area 900 m²) and rounded to two decimals so that they sum "
             "to 100%.")
C["tab_gwpz"] = TBL[0]
image_figure(DASH)
caption("Analytical dashboard of the groundwater-potential assessment, generated from the authors’ QGIS raster "
        "statistics: headline indicators (valid area; shares of high + very high and low + very low potential; share of "
        "aquifer-type classes 4–5); (a) area of each groundwater-potential class; (b) class distribution of the "
        "reclassified aquifer-type and aquifer-thickness layers (supporting layers); (c) final AHP weights of the four "
        "criteria used in the weighted overlay; (d) mean ± 1 standard deviation of the reclassified class codes of each "
        "layer (supporting layers in grey) and of the GWPZ output.")
C["fig_dash"] = FIG[0]

h2("3.3. Evaluation against Observed Groundwater Levels")
txt(f"The GWPZ classes show a negative, but weak and statistically non-significant, association with observed depth to "
    f"water (Table {TBL[0] + 1}; Figure {FIG[0] + 1}). Across the 24 observations at 15 locations, Spearman’s rank "
    "correlation is ρ = −0.368 (*p* = 0.077) and Pearson’s correlation is *r* = −0.261 (*p* = 0.218). The regression of "
    "depth on class (depth = 4.80 − 0.38 × class) gives *R*^2^ = 0.068, RMSE = 1.65 m and MAE = 1.31 m. The clearest "
    "contrast lies at the upper end of the scale: the five observations in the very high zone have the shallowest mean "
    "depth, 1.90 m bgl (range 1.00–3.11 m), compared with 2.81 m bgl in the very low zone (n = 2). The intermediate "
    "classes do not form a monotonic sequence (low 4.67 m, moderate 3.77 m and high 4.37 m bgl), and the deepest reading "
    "(7.90 m) falls in the high zone. Wells in the high and very high zones had a mean depth of 3.13 m bgl (n = 10), "
    "against 3.82 m bgl (n = 14) in the other zones (one-sided Mann–Whitney *U* test, *p* = 0.089). When repeat "
    "observations are averaged per location, the association weakens further (ρ = −0.268, *p* = 0.334; n = 15). The "
    "direction of the association agrees with the zonation, but with this small and unevenly distributed sample it is "
    "not significant at the 0.05 level.")
table("Statistical evaluation of the GWPZ classes against observed depth to groundwater.",
      ["Metric", "Value", "Interpretation"],
      [["Observations / locations", "24 / 15", "Jan. (16), pre-monsoon (7) and Nov. (1) 2022"],
       ["Pearson’s *r* (*p*-value)", "−0.261 (0.218)", "Weak negative linear association"],
       ["Spearman’s ρ (*p*-value)", "−0.368 (0.077)", "Weak negative monotonic association; not significant at 0.05"],
       ["Spearman’s ρ, location means (*p*-value)", "−0.268 (0.334)", "15 locations; repeat visits averaged"],
       ["*R*^2^ (linear regression)", "0.068", "≈7% of variance explained"],
       ["RMSE / MAE", "1.65 m / 1.31 m", "Typical / mean absolute prediction error"],
       ["Mean depth, very high zone", "1.90 m bgl (n = 5)", "Shallowest class mean"],
       ["Mean depth, very low zone", "2.81 m bgl (n = 2)", "Small sample"],
       ["Mean depth, zones 4–5 vs. 1–3", "3.13 vs. 3.82 m bgl", "Mann–Whitney *U*, one-sided *p* = 0.089"]],
      widths=[2700, 1700, 3457],
      footer="GWPZ class at each well extracted with the QGIS Sample Raster Values tool.")
C["tab_val"] = TBL[0]
image_figure(VALFIG)
caption("Observed depth to groundwater (m bgl) against the GWPZ class at the monitoring wells (24 observations at 15 "
        "locations, 2022). Points are coloured by observation period and jittered horizontally only; black bars mark "
        "class means (with the number of observations), and the dashed line is the ordinary least-squares fit. The depth "
        "axis increases downward.")
C["fig_val"] = FIG[0]

# ---------------- 4. Discussion
h1("4. Discussion")
txt("The AHP weighting assigns the largest influence to distance to drainage (0.49), followed by slope (0.25), "
    "with elevation and rainfall contributing equally (0.13 each). Emphasising proximity to surface-water pathways and "
    "gentle terrain agrees with the factors that dominate groundwater potential in many Indian hard-rock and basaltic "
    "settings {@machiwal,kumar,arulbalaji,doke}. Because drainage carries almost half of the weight, the zonation is "
    "strongly structured by the channel network, and the distribution—most of the city in the moderate-to-very-high "
    "classes and less than 2% in the very low class—mainly reflects the dense drainage network and gentle relief. "
    "The supporting hydrogeological layers add context that the surface criteria cannot provide: favourable aquifer "
    "units underlie most of the city (classes 4–5 = 81.68%), but thick aquifer sections are limited (classes 4–5 = "
    "18.78%), suggesting that storage capacity, rather than infiltration opportunity, may limit groundwater availability "
    "in parts of the city that the surface-based zonation rates highly.")
txt("The evaluation offers limited, though directionally consistent, support for the zonation. The shallowest water "
    "levels occur in the very high zone and the rank correlation between class and depth is negative, but it is not "
    "significant at the 0.05 level and the regression explains only about 7% of the variance. Weak agreement of this kind "
    "is not unexpected for urban water levels, which also respond to pumping, to leakage from supply and sewer networks "
    "{@lerner} and to the timing of observation, and the sample is small and uneven across classes, with only two "
    "observations in the very low zone. The map should therefore be read as a relative screening tool rather than a "
    "predictor of water-level depth. Similar AHP–GIS studies likewise recommend that GWPZ maps complement, rather than replace, field "
    "investigation {@diaz,pinto}. For urban planning, the high and very high zones (≈239 km^2^) are candidates for "
    "protecting recharge areas from further sealing and for siting recharge structures, while the low and very low zones "
    "indicate where groundwater development should be cautious—consistent with the recharge-oriented management "
    "approach of the CGWB plan for the Bhopal urban agglomerate {@naquim}.")
add(P("MDPI35textbeforelist", "Several limitations should be acknowledged:"))
bullet("the weighted overlay uses surface criteria only; aquifer type and thickness were mapped as supporting layers "
       "but not weighted, partly because their ≈1 km source grid is much coarser than the 30 m analysis grid, so subsurface "
       "storage is not represented in the zone boundaries;")
bullet("the criteria set omits factors often used elsewhere—geology/lithology, geomorphology, lineament density, soil "
       "and land use/land cover—which are particularly relevant where urban sealing alters infiltration;")
bullet("AHP weights reflect expert judgement and depend strongly on one criterion (distance to drainage, 0.49); a sensitivity analysis (e.g., single-parameter or map-removal) would "
       "show how robust the zonation is to the weighting;")
bullet("the evaluation relies on 24 observations at 15 monitoring wells, unevenly distributed across the classes, combines several seasons, and uses depth to water, "
       "which in a city is also controlled by pumping; well yield, recharge estimates or a larger, seasonally stratified "
       "sample would strengthen the assessment.")

# ---------------- 5. Conclusions
h1("5. Conclusions")
txt("This study delineated groundwater potential zones for Bhopal city by integrating four AHP-weighted criteria—"
    "distance to drainage (0.49), slope (0.25), elevation (0.13) and rainfall (0.13)—derived from SRTM and rainfall data "
    "accessed through Google Earth Engine and processed in QGIS through clipping, reclassification and raster "
    "calculation. Aquifer type and thickness from India-WRIS were reclassified as supporting layers. Of the 408.25 km^2^ "
    "valid area, 31.38% falls in the very high, 27.05% in the high, 25.67% in the moderate, 14.04% in the low and 1.86% "
    "in the very low potential zone. An independent comparison with observed groundwater levels showed a weak negative "
    "association between potential class and depth to water (Spearman ρ = −0.368, *p* = 0.077; *R*^2^ = 0.068), with the "
    "shallowest mean depth in the very high zone; the direction is consistent with the zonation, but the association is "
    "not significant at the 0.05 level with the available wells. The workflow is transparent and built on openly available data and "
    "software, and it offers a practical basis for prioritising recharge-area protection and groundwater development in "
    "Bhopal and in other rapidly urbanising cities facing groundwater stress. Future work should bring the aquifer layers "
    "into the weighting at a compatible resolution, add lithological, lineament and land-use controls, test weight "
    "sensitivity, and extend the evaluation with a denser, seasonally stratified monitoring data set.")

# ---------------- Back matter
def back(label, text):
    add(P("MDPI62backmatter", raw_runs=run_xml(label + " ", b=True) + runs(text)))


back("Author Contributions:", "Conceptualisation, M.M.; methodology, M.M.; software, M.M.; validation, M.M.; formal "
     "analysis, M.M.; data curation, M.M.; writing—original draft preparation, M.M.; writing—review and editing, J.P. and "
     "B.D.; visualisation, M.M.; supervision, J.P. All authors have read and agreed to "
     "the published version of the manuscript.")
back("Funding:", "This research received no external funding.")
back("Institutional Review Board Statement:", "Not applicable.")
back("Informed Consent Statement:", "Not applicable.")
back("Data Availability Statement:", "The source data are publicly available from India-WRIS, CGWB, the Bhuvan UWIS "
     "geoportal and Google Earth Engine (see References). The derived rasters and the well-level evaluation table are "
     "available from the corresponding author on reasonable request.")
back("Acknowledgements:", "The authors thank the Department of Geography, Indira Gandhi National Tribal University, "
     "Amarkantak, for facilities, and acknowledge India-WRIS, CGWB and NRSC–ISRO for open data access.")
add(P("MDPI62backmatter", "Declaration of LLM use: Large language model tools (OpenAI and Anthropic) were used during "
      "this study for coding guidance, data-processing support and troubleshooting, and to assist with drafting and "
      "language editing of the manuscript. The authors reviewed and revised all content; all interpretations and "
      "conclusions are the authors’ own, and the authors take full responsibility for the manuscript."))
back("Conflicts of Interest:", "The authors declare no conflicts of interest.")

h1("Abbreviations")
txt_noind("The following abbreviations are used in this manuscript:")
abbr = [("AHP", "Analytical Hierarchy Process"), ("CGWB", "Central Ground Water Board"), ("CHIRPS", "Climate Hazards Group InfraRed Precipitation with Station data"), ("CI / CR", "Consistency index / consistency ratio"),
        ("DEM", "Digital Elevation Model"), ("GIS", "Geographic Information System"), ("GEE", "Google Earth Engine"), ("GWP", "Groundwater potential index"), ("GWPZ", "Groundwater potential zone"), ("m bgl", "Metres below ground level"), ("MAE", "Mean absolute error"),
        ("MCDA", "Multi-criteria decision analysis"), ("NRSC", "National Remote Sensing Centre"), ("RMSE", "Root-mean-square error"), ("SRTM", "Shuttle Radar Topography Mission"),
        ("UWIS", "Urban Water (Body) Information System"), ("WRIS", "Water Resources Information System")]
rows_xml = "".join(
    f'<w:tr><w:tc><w:tcPr><w:tcW w:w="1500" w:type="dxa"/></w:tcPr><w:p><w:pPr><w:pStyle w:val="MDPI42tablebody"/><w:jc w:val="left"/></w:pPr>{run_xml(a)}</w:p></w:tc>'
    f'<w:tc><w:tcPr><w:tcW w:w="{TEXT_COL - 1500}" w:type="dxa"/></w:tcPr><w:p><w:pPr><w:pStyle w:val="MDPI42tablebody"/><w:jc w:val="left"/></w:pPr>{run_xml(b)}</w:p></w:tc></w:tr>'
    for a, b in abbr)
add(f'<w:tbl {W}><w:tblPr><w:tblW w:w="{TEXT_COL}" w:type="dxa"/><w:tblInd w:w="2608" w:type="dxa"/><w:tblLayout w:type="fixed"/></w:tblPr>'
    f'<w:tblGrid><w:gridCol w:w="1500"/><w:gridCol w:w="{TEXT_COL - 1500}"/></w:tblGrid>{rows_xml}</w:tbl>')

h1("References")
REF_PLACE = len(BODY)

# =========================================================================== ASSEMBLE
doc = Document(str(TEMPLATE))
body = doc.element.body
ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
WNS = "{%s}" % ns["w"]
children = list(body)


def ptext(el):
    return "".join(t.text or "" for t in el.iter(WNS + "t"))


def pstyle(el):
    s = el.find("w:pPr/w:pStyle", ns)
    return s.get(WNS + "val") if s is not None else None


# keep: everything up to and including the MDPI19line paragraph, plus the final sectPr and the
# template's disclaimer note paragraph (MDPI63notes); grab one reference paragraph to clone its numbering.
line_idx = next(i for i, el in enumerate(children) if pstyle(el) == "MDPI19line")
ref_proto = next(el for el in children if pstyle(el) == "MDPI81references")
notes = next(el for el in children if pstyle(el) == "MDPI63notes")
sectPr = children[-1]
for el in children[line_idx + 1:]:
    if el is not notes and el is not sectPr:
        body.remove(el)

# ---- front matter edits
fm = [el for el in body if el.tag == WNS + "p"]


def set_runs(p_el, rxml):
    for r in list(p_el):
        if r.tag != WNS + "pPr":
            p_el.remove(r)
    for r in parse_xml(f"<w:wrap {W}>{rxml}</w:wrap>"):
        p_el.append(r)


by_style = {}
for el in body.iter(WNS + "p"):
    by_style.setdefault(pstyle(el), []).append(el)

set_runs(by_style["MDPI11articletype"][0], run_xml("Proceeding Paper"))
set_runs(by_style["MDPI12title"][0], run_xml(
    "Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: A Hydrogeological Assessment of Bhopal City, India") +
    run_xml("†", sup=True))
set_runs(by_style["MDPI13authornames"][0],
         run_xml("Mukul Maravi ") + run_xml("*", sup=True) + run_xml(", Janki Prasad and Bikash Das"))
hist = by_style["MDPI14history"]
set_runs(hist[0], run_xml("Academic Editor: Firstname Lastname"))
for el, lab in zip(hist[1:], ["Received: date", "Revised: date", "Accepted: date", "Published: date"]):
    set_runs(el, run_xml(lab))
set_runs(by_style["MDPI72copyright"][0], run_xml("Copyright: ", b=True) + run_xml(
    "© 2026 by the authors. Submitted for possible open access publication under the terms and conditions of the "
    "Creative Commons Attribution (CC BY) license (https://creativecommons.org/licenses/by/4.0/)."))
aff = by_style["MDPI16affiliation"]
set_runs(aff[0], run_xml("Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, "
                         "Amarkantak 484887, Madhya Pradesh, India; janki.prasad@igntu.ac.in (J.P.); ") +
         run_xml("research.bikash.das@igntu.ac.in") + run_xml(" (B.D.)"))
set_runs(aff[1], run_xml("*", b=True) + "<w:r><w:tab/></w:r>" +
         run_xml("Correspondence: research.mukul.maravi@igntu.ac.in"))
set_runs(aff[2], run_xml("†", b=True) + "<w:r><w:tab/></w:r>" +
         run_xml("Presented at the 7th International Electronic Conference on Applied Sciences (ASEC2026), ") +
         run_xml("14–16 December 2026; Available online: https://sciforum.net/event/ASEC2026."))
# affiliation 1 has a superscript "1" run in the template; we removed numbering (single affiliation)

absp = by_style["MDPI17abstract"]
# template: [0] Featured Application heading, [1] FA text, [2] Abstract heading, [3] abstract text
for el in absp[:2]:
    body.remove(el)
set_runs(absp[3], run_xml("Abstract: ", b=True) + runs(
    "Groundwater is central to urban water security, yet its spatial potential in fast-growing Indian cities is rarely "
    "mapped and tested against field observations. This study delineates groundwater potential zones (GWPZs) for Bhopal "
    "city, central India, with an Analytical Hierarchy Process (AHP)–GIS framework. Distance to drainage, slope, "
    "elevation (SRTM) and rainfall, accessed through Google Earth Engine, were prepared, clipped and reclassified in QGIS, "
    "weighted by AHP (0.49, 0.25, 0.13 and 0.13) and integrated by raster calculation; aquifer type and thickness from "
    "India-WRIS were reclassified as supporting layers. Of the 408.25 km² valid area, "
    "31.38% is classed as very high, 27.05% as high, 25.67% as moderate, 14.04% as low and 1.86% as very low potential. "
    "Evaluation against independent groundwater levels from CGWB and Bhuvan-UWIS (NRSC–ISRO; 24 observations at 15 locations, "
    "2022) showed a weak negative association between potential class and depth to water (Spearman ρ = −0.368, "
    "p = 0.077; R² = 0.068; RMSE = 1.65 m), with the shallowest mean depth in the very high zone (1.90 m bgl, against "
    "2.81 m bgl in the very low zone); the direction is consistent with the zonation, although it is not significant at "
    "the 0.05 level. The framework offers an open, reproducible basis for recharge prioritisation and sustainable urban "
    "groundwater planning."))
body.remove(absp[2])
set_runs(by_style["MDPI18keywords"][0], run_xml("Keywords: ", b=True) + run_xml(
    "groundwater potential zones; analytical hierarchy process; GIS; multi-criteria decision analysis; aquifer "
    "thickness; India-WRIS; urban hydrogeology; Bhopal"))

# ---- body
anchor = notes  # insert our content before the disclaimer note
ref_xml = []
for k in ORDER:
    p = copy.deepcopy(ref_proto)
    set_runs(p, html_runs(REFS[k]))
    ref_xml.append(p)
for i, x in enumerate(BODY):
    if i == REF_PLACE:
        for p in ref_xml:
            anchor.addprevious(p)
    anchor.addprevious(parse_xml(x))
if REF_PLACE == len(BODY):
    for p in ref_xml:
        anchor.addprevious(p)
unused = [k for k in REFS if k not in ORDER]
assert not unused, f"uncited references: {unused}"

# ---- images
for marker, path, wtw in PENDING_IMAGES:
    para = next(p for p in doc.paragraphs if p.text == marker)
    for r in para.runs:
        r._r.getparent().remove(r._r)
    iw, ih = Image.open(path).size
    width = Emu(int(wtw / 1440 * 914400))
    height = Emu(int(width * ih / iw))
    para.add_run().add_picture(str(path), width=width, height=height)

# ---- cleanup of LibreOffice conversion artefacts: RTL section/table flags
xml_body = body
for el in xml_body.iter(WNS + "bidiVisual"):
    el.getparent().remove(el)
sp = sectPr.find("w:bidi", ns)
if sp is not None:
    sectPr.remove(sp)

# ---- document properties (no tool/template author metadata leaking)
cp = doc.core_properties
cp.title = "Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: Bhopal City, India"
cp.author = "Mukul Maravi; Janki Prasad; Bikash Das"
cp.last_modified_by = ""
cp.comments = ""
cp.keywords = ""
cp.subject = ""
cp.category = ""
import datetime as _dt
cp.created = cp.modified = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0, tzinfo=None)
cp.revision = 1
doc.save(str(OUT))
import zipfile
# neutral extended properties: no conversion-tool name or stale page/word counts
APP = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.org/'
       'officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/'
       'docPropsVTypes"><Template>applsci-template.dot</Template></Properties>')
tmp = OUT.with_suffix(".tmp")
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for it in zin.infolist():
        zout.writestr(it, APP if it.filename == "docProps/app.xml" else zin.read(it.filename))
tmp.replace(OUT)
with zipfile.ZipFile(OUT) as z:
    docxml = z.read("word/document.xml").decode("utf8")
for bad in ("w:highlight", "[[", "AUTHOR", "Paste Figure", "w:commentReference", "w:ins ", "w:del ", "w:bookmarkStart"):
    assert bad not in docxml, f"leftover mark in final document: {bad}"
print("saved", OUT, "| equations", EQN[0], "| tables", TBL[0], "| figures", FIG[0], "| refs", len(ORDER))
