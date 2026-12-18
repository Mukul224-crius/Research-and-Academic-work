"""Build the ASEC2026 (MDPI Applied Sciences template) full paper for the Bhopal AHP-GIS GWPZ study.

Approach: open the real MDPI Engineering Proceedings template (converted .dot -> .docx with LibreOffice, kept in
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
TEMPLATE = ROOT / "template" / "engproc-template.docx"   # MDPI Engineering Proceedings template
OUT = ROOT / "Bhopal_GWPZ_AHP_ASEC2026_EngProc_FINAL.docx"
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
    "jasechko": "Jasechko, S.; Seybold, H.; Perrone, D.; Fan, Y.; Shamsudduha, M.; Taylor, R.G.; Fallatah, O.; Kirchner, J.W. Rapid groundwater decline and some cases of recovery in aquifers globally. <i>Nature</i> <b>2024</b>, <i>625</i>, 715–721. https://doi.org/10.1038/s41586-023-06879-8.",
    "lerner": "Lerner, D.N. Identifying and quantifying urban recharge: A review. <i>Hydrogeol. J.</i> <b>2002</b>, <i>10</i>, 143–152. https://doi.org/10.1007/s10040-001-0177-1.",
    "rodell": "Rodell, M.; Velicogna, I.; Famiglietti, J.S. Satellite-based estimates of groundwater depletion in India. <i>Nature</i> <b>2009</b>, <i>460</i>, 999–1002. https://doi.org/10.1038/nature08238.",
    "dangar": "Dangar, S.; Asoka, A.; Mishra, V. Causes and implications of groundwater depletion in India: A review. <i>J. Hydrol.</i> <b>2021</b>, <i>596</i>, 126103. https://doi.org/10.1016/j.jhydrol.2021.126103.",
    "cgwb2024": "Central Ground Water Board (CGWB). <i>National Compilation on Dynamic Ground Water Resources of India, 2024</i>; Ministry of Jal Shakti, Department of Water Resources, River Development and Ganga Rejuvenation, Government of India: Faridabad, India, 2024.",
    "naquim": "Central Ground Water Board (CGWB). <i>National Aquifer Mapping and Management Plan of Bhopal Urban Agglomerate</i>; CGWB North Central Region: Bhopal, India, 2024. Available online: https://www.cgwb.gov.in/cgwbpnm/publication-detail/1660 (accessed on 16 December 2026).",
    "diaz": "Díaz-Alcaide, S.; Martínez-Santos, P. Review: Advances in groundwater potential mapping. <i>Hydrogeol. J.</i> <b>2019</b>, <i>27</i>, 2307–2324. https://doi.org/10.1007/s10040-019-02001-3.",
    "saaty80": "Saaty, T.L. <i>The Analytic Hierarchy Process: Planning, Priority Setting, Resource Allocation</i>; McGraw-Hill: New York, NY, USA, 1980.",
    "machiwal": "Machiwal, D.; Jha, M.K.; Mal, B.C. Assessment of groundwater potential in a semi-arid region of India using remote sensing, GIS and MCDM techniques. <i>Water Resour. Manag.</i> <b>2011</b>, <i>25</i>, 1359–1386. https://doi.org/10.1007/s11269-010-9749-y.",
    "kumar": "Kumar, A.; Krishna, A.P. Assessment of groundwater potential zones in coal mining impacted hard-rock terrain of India by integrating geospatial and analytic hierarchy process (AHP) approach. <i>Geocarto Int.</i> <b>2018</b>, <i>33</i>, 105–129. https://doi.org/10.1080/10106049.2016.1232314.",
    "arulbalaji": "Arulbalaji, P.; Padmalal, D.; Sreelash, K. GIS and AHP techniques based delineation of groundwater potential zones: A case study from southern Western Ghats, India. <i>Sci. Rep.</i> <b>2019</b>, <i>9</i>, 2082. https://doi.org/10.1038/s41598-019-38567-x.",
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
    b = i = False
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
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>'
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
txt("Groundwater is the largest store of accessible liquid freshwater; it supplies roughly half of the water withdrawn "
    "for domestic use worldwide and buffers societies against drought {@wwdr}. In many aquifers, however, abstraction "
    "now exceeds natural replenishment {@gleeson}, and measurements from about 170,000 wells show widespread and often "
    "accelerating water-level declines during the 21st century {@jasechko}. Cities add a further complication: sealed "
    "surfaces reduce direct infiltration, whereas leaking mains, sewers and drains create new and poorly quantified "
    "recharge pathways {@lerner}.")
txt("India is the world’s largest user of groundwater. Satellite gravimetry revealed a loss of about 109 km^3^ of "
    "groundwater in north-western India between 2002 and 2008 {@rodell}, and irrigation pumping has been identified as "
    "the main driver of depletion across the country {@dangar}. The latest national assessment places annual recharge "
    "at 446.90 billion cubic metres (bcm) and extraction at 245.64 bcm, a stage of extraction of about 60.5% "
    "{@cgwb2024}. Such national averages hide sharp local contrasts, so planning at the city scale needs spatially "
    "explicit tools that show where groundwater is most likely to occur and be replenished.")
txt("Groundwater potential zone (GWPZ) mapping meets this need by combining the surface and subsurface factors that "
    "govern infiltration, storage and transmission {@diaz}. Within GIS-based multi-criteria decision analysis, the "
    "Analytical Hierarchy Process (AHP) {@saaty80} is the most widely used technique, because it turns expert pairwise "
    "judgements into explicit criterion weights and tests their consistency. AHP–GIS mapping has been applied in "
    "semi-arid, hard-rock, basaltic, mining-affected and river-basin settings in India "
    "{@machiwal,kumar,arulbalaji,murmu,doke,ghosh,jhariya}, including the hard-rock terrain of southern Madhya Pradesh "
    "{@dwivedi}. Most of these studies, however, end at the classified map, and few urban applications compare the "
    "zonation with independently observed groundwater levels {@diaz}.")
txt("Bhopal, the capital of Madhya Pradesh, is a fast-growing city that relies on both surface reservoirs and "
    "groundwater. It is underlain mainly by Deccan Trap basalt, with Vindhyan sandstone and shale and minor alluvium; in "
    "the basalt, groundwater occurs under water-table conditions in the weathered and vesicular zone, generally within "
    "about 15 m below ground level (bgl), and under semi-confined to confined conditions at depth, whereas the compact "
    "Vindhyan sandstone is poorly permeable. The stage of extraction in the assessment unit that contains the city is "
    "about 71% (semi-critical), and the Central Ground Water Board (CGWB) has prepared an aquifer management plan for "
    "the 416 km^2^ Bhopal urban agglomerate {@naquim}; long-term records also show significant trends in several "
    "groundwater-quality parameters {@mishra}. An open GIS-based GWPZ assessment of the city that is checked against "
    "observed water levels has not, to our knowledge, been reported. This study therefore aims (i) to prepare "
    "standardised thematic layers for Bhopal from public sources, (ii) to weight four surface criteria with the AHP and "
    "combine them by weighted overlay in QGIS to delineate five groundwater-potential zones, and (iii) to compare the "
    "zonation with independent groundwater-level observations and discuss its use for recharge planning.")

# ---------------- 2. Materials and Methods
h1("2. Materials and Methods")
h2("2.1. Study Area and Data")
txt("The study area is the urban area of Bhopal city (centred near 23.25° N, 77.41° E; Figure 1). Hill-shade and "
    "contours show a gentle surface crossed by a ridge-and-scarp belt through the centre of the city and along its "
    "south-western margin, with drainage mainly towards the south and south-east. The city boundary was digitised by "
    "the authors in QGIS; after clipping, the valid analysis area is 408.25 km^2^, close to the area reported by CGWB "
    "{@naquim}.")
image_figure(MAP_TERRAIN)
caption("Study area of Bhopal city: contours derived from the SRTM DEM (top left); groundwater-level monitoring stations "
        "and river network (top right); and hill-shade derived from the SRTM DEM (bottom left). The blue outline is the "
        "city boundary used for clipping.")
C["fig_study"] = FIG[0]
txt(f"The input data and their sources are listed in Table {TBL[0] + 1}. Aquifer type and aquifer thickness were "
    "obtained from India-WRIS {@wris}. The SRTM DEM {@farr} (GEE collection USGS/SRTMGL1_003) and CHIRPS daily rainfall "
    "{@funk} (UCSB-CHG/CHIRPS/DAILY), summed to the 2022 annual total, were exported from Google Earth Engine (GEE) "
    "{@gee}. Depth to groundwater, in metres below ground level (m bgl), was compiled from CGWB groundwater monitoring "
    "data and the Urban Water Information System (UWIS) of the Bhuvan geoportal {@uwis} for January, pre-monsoon (May) "
    "and November 2022. All processing was carried out in QGIS 3.44 {@qgis} in WGS 84 / UTM Zone 43N (EPSG:32643), "
    "following the workflow in Figure 2.")
table("Datasets, sources and derived thematic layers.",
      ["Dataset", "Source", "Native resolution", "Derived layer"],
      [["SRTM DEM", "USGS via GEE", "1 arc-second (≈30 m)", "Elevation; slope; drainage"],
       ["Rainfall", "CHIRPS daily via GEE", "0.05° (≈5.5 km)", "2022 annual rainfall"],
       ["Aquifer type and thickness", "India-WRIS", "Vector; ≈1 km cells", "Supporting layers"],
       ["Groundwater level", "CGWB; Bhuvan UWIS", "Points (m bgl)", "Evaluation data"],
       ["City boundary", "Digitised by the authors", "Vector polygon", "Clip mask"]],
      widths=[2000, 2100, 1800, 1957])
C["tab_data"] = TBL[0]
image_figure(ROOT / "figures" / "Fig_methodology_flowchart.png")
caption("Workflow for the AHP–GIS delineation and evaluation of groundwater potential zones in Bhopal city.")
C["fig_flow"] = FIG[0]

h2("2.2. Thematic Layers, Clipping and Reclassification")
txt("All layers were reprojected and aligned to the 30 m DEM grid. Elevation was taken from the DEM after merging and "
    "reprojection; lower terrain favours the accumulation of runoff. Slope (degrees) was computed with the QGIS Slope "
    "tool; gentle slopes retain runoff and favour infiltration. The stream network was extracted from the DEM with the "
    "GRASS GIS {@neteler} modules r.watershed and r.stream.extract, and the distance from every cell to the nearest "
    "channel was computed with the Proximity tool; cells near channels receive more recharge. The 2022 rainfall total "
    "was resampled directly to 30 m without interpolation, so the layer keeps the blocky pattern of the ≈5.5 km CHIRPS "
    "cells and its 30 m cell size reflects resampling, not the resolution of the rainfall information. The India-WRIS "
    "aquifer polygons were rasterised on their own ≈1 km grid and used only as supporting layers, outside the overlay.")
txt("Every layer was clipped to the city boundary with the same mask, resolution and alignment. In the final raster, "
    "130 cells (0.117 km^2^, 0.03% of the clipped raster) carry the value 0; they were treated as background and "
    "excluded, leaving 453,611 valid cells. The layers exported from GEE carried natural-breaks classes; these were "
    "adjusted during reclassification in QGIS to five equal intervals per layer, scored from 1 (very low) to 5 (very "
    "high) suitability: lower elevation, gentler slope, shorter distance to drainage and higher rainfall score higher, "
    "as do more productive and thicker aquifer units.")

h2("2.3. Analytical Hierarchy Process")
txt("The four criteria were compared pairwise on Saaty’s 1–9 scale {@saaty80} (Table "
    f"{TBL[0] + 1}). Distance to drainage was judged twice as important as slope and four times as important as "
    "elevation and rainfall, slope twice as important as elevation and rainfall, and elevation and rainfall equally "
    "important. Weights were obtained by normalising each column of the matrix and averaging the rows, and consistency "
    "was checked with the consistency index (CI) and consistency ratio (CR):")
equation(mr("CI") + mr("=") + mfrac(msub(mr("λ"), mr("max")) + mr("−") + mr("n"), mr("n") + mr("−1"))
         + mr(",") + mr("    ") + mr("CR") + mr("=") + mfrac(mr("CI"), mr("RI")))
txt_noind("where λ~max~ is the principal eigenvalue, n = 4 and RI = 0.90 {@saaty80}; judgements are acceptable when "
          "CR < 0.10. The matrix is fully consistent (λ~max~ = 4.00, CI = 0.00, CR = 0.00). The weights 0.50, 0.25, "
          "0.125 and 0.125 were rounded to two decimals, with distance to drainage set to 0.49 so that they sum to one.")
table("Pairwise comparison matrix and AHP weights.",
      ["Criterion", "R~D~", "R~S~", "R~DEM~", "R~P~", "Weight", "Used"],
      [["Distance to drainage (R~D~)", "1", "2", "4", "4", "0.500", "0.49"],
       ["Slope (R~S~)", "1/2", "1", "2", "2", "0.250", "0.25"],
       ["Elevation (R~DEM~)", "1/4", "1/2", "1", "1", "0.125", "0.13"],
       ["Rainfall (R~P~)", "1/4", "1/2", "1", "1", "0.125", "0.13"]],
      widths=[2657, 700, 700, 900, 700, 1100, 1100], first_col_left=True)
C["tab_ahp"] = TBL[0]

h2("2.4. Weighted Overlay")
txt_noind("The reclassified criteria were combined in the QGIS Raster Calculator by weighted linear combination:")
equation(mr("GWP") + mr("=0.49") + msub(mr("R"), mr("D")) + mr("+0.25") + msub(mr("R"), mr("S")) + mr("+0.13")
         + msub(mr("R"), mr("DEM")) + mr("+0.13") + msub(mr("R"), mr("P")))
txt_noind("where R~D~, R~S~, R~DEM~ and R~P~ are the 1–5 scores of distance to drainage, slope, elevation and rainfall. "
          "The resulting index, which also ranges from 1 to 5, was divided into five equal-interval zones: very low, "
          "low, moderate, high and very high.")

h2("2.5. Evaluation against Observed Groundwater Levels")
txt("Because favourable conditions for infiltration and storage should coincide with shallower water levels, a "
    "useful zonation should show a negative association between GWPZ class and depth to water. The class at each well "
    "was extracted with the Sample Raster Values tool. The 15 monitoring locations (mostly dug wells, plus the Misrod "
    "piezometer) provided 16 January, 7 pre-monsoon and 1 November reading; a November value of 6.12 m bgl at Chichli "
    "was excluded because it duplicates another station’s value in the source sheet and contradicts the pre-monsoon "
    "reading at the same well, leaving 24 observations. The association was measured with Pearson’s r, Spearman’s ρ "
    "and an ordinary least-squares regression of depth on class, summarised by R^2^ and by")
equation(mr("RMSE") + mr("=") + msqrt(mfrac(mr("1"), mr("N")) + msum(mr("k=1"), mr("N"),
         msup(mdelim(msub(mr("y"), mr("k")) + mr("−") + msub(mhat(mr("y")), mr("k"))), mr("2"))))
         + mr(",") + mr("    ") + mr("MAE") + mr("=") + mfrac(mr("1"), mr("N"))
         + msum(mr("k=1"), mr("N"), mdelim(msub(mr("y"), mr("k")) + mr("−") + msub(mhat(mr("y")), mr("k")), "|", "|")))
txt_noind("where y~k~ and ŷ~k~ are the observed and fitted depths and N is the number of observations. Depths in the "
          "high and very high zones were also compared with the other zones by a one-sided Mann–Whitney U test, and ρ "
          "was recomputed on location means. With a single, non-random set of wells, this is a consistency check of the "
          "zonation, not an accuracy assessment.")
import csv as _csv
_wl = list(_csv.DictReader(open(ROOT / "data" / "derived_water_levels_15_locations_2022.csv")))
txt(f"The observations by location and period are listed in Table {TBL[0] + 1} and plotted in Figure {FIG[0] + 1}. Mean "
    "depth to water was 3.54 m bgl in January (range 1.00–7.90 m; n = 16), 3.56 m bgl in the pre-monsoon season "
    "(1.51–5.11 m; n = 7) and 3.28 m bgl in November (n = 1). At all seven wells observed in both January and the "
    "pre-monsoon season, the water table was deeper before the monsoon, by 0.31–2.51 m (mean 1.31 m), consistent with "
    "dry-season abstraction and the absence of recharge between January and May.")
table("Groundwater-level observations (depth to water, m bgl) at the 15 monitoring locations inside Bhopal city, 2022.",
      ["ID", "Station", "Lat. (°N)", "Long. (°E)", "Jan. 2022", "Pre-monsoon 2022", "Nov. 2022"],
      [[r["Loc"], r["Station"], r["Latitude"], r["Longitude"], r["Jan_2022"] or "—",
        r["PreMonsoon_2022"] or "—", r["Nov_2022"] or "—"] for r in _wl],
      widths=[620, 1330, 1150, 1150, 1000, 1377, 1230],
      footer="L08 has two January readings in the source sheet. Missing values (—) indicate no observation in that "
             "period; the Chichli (L14) November value was excluded. Sources: CGWB groundwater monitoring data (2022); "
             "Bhuvan UWIS, NRSC–ISRO.")
C["tab_wl"] = TBL[0]
image_figure(ROOT / "figures" / "Fig_water_levels_2022_by_period.png")
caption("Observed depth to groundwater at the 15 monitoring locations in January, pre-monsoon (May) and November 2022. "
        "Dots are individual observations (jittered horizontally only), black bars are period means, and grey lines join "
        "the same location across periods. The depth axis increases downward.")
C["fig_wl"] = FIG[0]

# ---------------- 3. Results
h1("3. Results")
h2("3.1. Thematic Layers")
txt(f"Distance to drainage forms continuous high-scoring corridors along the channel network; slope is mostly very "
    f"favourable, except along the central and south-western scarps; elevation favours the lower south and east; and "
    f"the coarse rainfall layer favours the north and north-east (Figure {FIG[0] + 2}, left). Of the supporting layers "
    f"(Figure {FIG[0] + 1}), aquifer-type classes 4–5 cover 81.68% of the city, whereas aquifer-thickness classes 4–5 "
    "cover only 18.78%: favourable aquifer material is widespread, but thick saturated sections are limited and lie "
    "mainly in the south-west.")
image_figure(MAP_AQUIFER)
caption("Reclassified supporting layers on the five-class scale (1 = very low, 5 = very high potential): aquifer type "
        "(left) and aquifer thickness (right), from India-WRIS data; the blocky pattern reflects the ≈1 km source cells.")
C["fig_aq"] = FIG[0]

h2("3.2. Groundwater Potential Zones")
txt(f"High and very high potential together cover 58.43% (238.52 km^2^) of the city, whereas low and very low potential "
    f"cover 15.90% (Table {TBL[0] + 1}; Figure {FIG[0] + 1}, right). The very high zone forms elongated belts along the "
    "drainage corridors, most extensively in the north, east and south-east. The low zone dominates the west, where "
    "rainfall scores lowest, and the central ridge-and-scarp belt, along which very-low cells form narrow strips. This "
    "corridor-following pattern reflects the weighting, in which distance to drainage carries almost half of the total "
    f"weight. Figure {FIG[0] + 2} brings together the area, supporting-layer and weighting statistics of the assessment.")
image_figure(MAP_SURFACE_GWPZ)
caption("Left: reclassified criteria—elevation (DEM), distance to drainage, rainfall and slope (red = very low, dark green "
        "= very high). Right: final groundwater potential zones of Bhopal city.")
C["fig_gwpz"] = FIG[0]
table("Area of the groundwater potential zones (30 m cells; background excluded).",
      ["GWPZ class", "Pixel count", "Area (km²)", "Share (%)"],
      [["Very low", "8,426", "7.58", "1.86"],
       ["Low", "63,707", "57.34", "14.04"],
       ["Moderate", "116,451", "104.81", "25.67"],
       ["High", "122,707", "110.44", "27.05"],
       ["Very high", "142,320", "128.09", "31.38"],
       ["Total", "453,611", "408.25", "100.00"]],
      widths=[2157, 1900, 1900, 1900])
C["tab_gwpz"] = TBL[0]
image_figure(DASH)
caption("Analytical dashboard of the groundwater-potential assessment, generated from the authors’ QGIS raster "
        "statistics: headline indicators (valid area; shares of high + very high and low + very low potential; share of "
        "aquifer-type classes 4–5); (a) area of each groundwater-potential class; (b) class distribution of the "
        "reclassified aquifer-type and aquifer-thickness layers (supporting layers); (c) final AHP weights of the four "
        "criteria used in the weighted overlay; (d) mean ± 1 standard deviation of the reclassified class codes of each "
        "layer (supporting layers in grey) and of the GWPZ output.")
C["fig_dash"] = FIG[0]

h2("3.3. Comparison with Observed Groundwater Levels")
txt(f"Depth to water decreases weakly with GWPZ class (Table {TBL[0] + 1}; Figure {FIG[0] + 1}). The very high zone has "
    "the shallowest mean depth (1.90 m bgl), but the intermediate classes do not form a monotonic sequence, and the "
    "deepest reading (7.90 m) lies in the high zone. The negative association is not significant at the 0.05 level and "
    "weakens further when repeat observations are averaged per location.")
table("Statistical evaluation of the GWPZ classes against observed depth to groundwater.",
      ["Metric", "Value", "Interpretation"],
      [["Observations / locations", "24 / 15", "Jan. (16), pre-monsoon (7) and Nov. (1) 2022"],
       ["Pearson’s r (p-value)", "−0.261 (0.218)", "Weak negative linear association"],
       ["Spearman’s ρ (p-value)", "−0.368 (0.077)", "Weak negative monotonic association; not significant at 0.05"],
       ["Spearman’s ρ, location means (p-value)", "−0.268 (0.334)", "15 locations; repeat visits averaged"],
       ["R^2^ (linear regression)", "0.068", "≈7% of variance explained"],
       ["RMSE / MAE", "1.65 m / 1.31 m", "Typical / mean absolute prediction error"],
       ["Mean depth, very high zone", "1.90 m bgl (n = 5)", "Shallowest class mean"],
       ["Mean depth, very low zone", "2.81 m bgl (n = 2)", "Small sample"],
       ["Mean depth, zones 4–5 vs. 1–3", "3.14 vs. 3.82 m bgl", "Mann–Whitney U, one-sided p = 0.089"]],
      widths=[2700, 1700, 3457],
      footer="GWPZ class at each well extracted with the QGIS Sample Raster Values tool.")
C["tab_val"] = TBL[0]
image_figure(VALFIG)
caption("Observed depth to groundwater against GWPZ class at the monitoring wells, coloured by period; bars mark class "
        "means and the dashed line is the least-squares fit.")
C["fig_val"] = FIG[0]

# ---------------- 4. Discussion
h1("4. Discussion")
txt("The weighting gives most influence to distance to drainage and slope, in line with the factors that control "
    "groundwater potential in Indian hard-rock and basaltic terrain {@machiwal,kumar,doke,dwivedi}. Because drainage "
    "carries almost half of the weight, the dense channel network and gentle relief place most of the city in the "
    "moderate-to-very-high classes. The supporting layers add a caution: favourable aquifer units are widespread, but "
    "thick sections are not, so storage capacity rather than infiltration opportunity may limit groundwater in parts of "
    "the city that the surface-based map rates highly.")
txt("The comparison with observed water levels supports the direction of the zonation but not its precision. Urban "
    "water levels also respond to pumping, to leakage from supply and sewer networks {@lerner} and to the timing of "
    "observation, and the sample is small and uneven, with only two observations in the very low zone. The map is "
    "therefore best used as a relative screening tool. The high and very high zones (≈239 km^2^) are candidates for "
    "protecting recharge areas from further sealing and for siting recharge structures, while the low and very low "
    "zones call for cautious groundwater development, in line with the recharge-oriented CGWB plan for the city "
    "{@naquim}. The analysis is limited by the use of surface criteria only, the omission of lithology, lineaments, "
    "soil and land use, the dependence on expert weights without a sensitivity analysis, and the small, multi-season "
    "well sample; addressing these would strengthen future assessments.")

# ---------------- 5. Conclusions
h1("5. Conclusions")
txt("An AHP–GIS framework built on open data delineated groundwater potential zones for Bhopal city from four weighted "
    "criteria—distance to drainage, slope, elevation and rainfall—with aquifer type and thickness as supporting layers. "
    "More than half of the 408.25 km^2^ city area has high or very high potential, concentrated along drainage "
    "corridors, while low potential is confined mainly to the western margin and the central scarps. Observed water "
    "levels are shallowest in the very high zone, but the overall association between class and depth is weak and not "
    "significant at the 0.05 level. The map offers a transparent basis for prioritising recharge-area protection in "
    "Bhopal; future work should weight the aquifer layers at a compatible resolution, add lithological, lineament and "
    "land-use controls, test weight sensitivity and use a larger, seasonally stratified set of wells.")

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
abbr = [("AHP", "Analytical Hierarchy Process"), ("CGWB", "Central Ground Water Board"),
        ("CHIRPS", "Climate Hazards Group InfraRed Precipitation with Station data"),
        ("CI / CR", "Consistency index / consistency ratio"), ("DEM", "Digital Elevation Model"),
        ("GIS", "Geographic Information System"), ("GEE", "Google Earth Engine"), ("GWP", "Groundwater potential index"),
        ("GWPZ", "Groundwater potential zone"), ("m bgl", "Metres below ground level"), ("MAE", "Mean absolute error"),
        ("MCDA", "Multi-criteria decision analysis"), ("NRSC", "National Remote Sensing Centre"),
        ("RMSE", "Root-mean-square error"), ("SRTM", "Shuttle Radar Topography Mission"),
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
# Eng. Proc. side box (a floating table): Academic Editor / Published / Citation / Copyright kept as in the template
set_runs(by_style["MDPI72copyright"][0], run_xml("Copyright: ", b=True) + run_xml(
    "© 2026 by the authors. Submitted for possible open access publication under the terms and conditions of the "
    "Creative Commons Attribution (CC BY) license (https://creativecommons.org/licenses/by/4.0/)."))
aff = by_style["MDPI16affiliation"]
set_runs(aff[0], run_xml("Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, "
                         "Amarkantak 484887, Madhya Pradesh, India; janki.prasad@igntu.ac.in (J.P.); ") +
         run_xml("research.bikash.das@igntu.ac.in") + run_xml(" (B.D.)"))
# Eng. Proc. template: [0] affiliation 1, [1] affiliation 2 (not needed), [2] correspondence, [3] presented-at note
aff[1].getparent().remove(aff[1])
aff = [aff[0], aff[2], aff[3]]
set_runs(aff[1], run_xml("*", b=True) + "<w:r><w:tab/></w:r>" +
         run_xml("Correspondence: research.mukul.maravi@igntu.ac.in"))
set_runs(aff[2], run_xml("†", sup=True) + "<w:r><w:tab/></w:r>" +
         run_xml("Presented at the 7th International Electronic Conference on Applied Sciences (ASEC2026), ") +
         run_xml("14–16 December 2026; Available online: https://sciforum.net/event/ASEC2026."))
# affiliation 1 has a superscript "1" run in the template; we removed numbering (single affiliation)

absp = by_style["MDPI17abstract"]   # Eng. Proc. template: a single abstract paragraph
set_runs(absp[0], run_xml("Abstract: ", b=True) + runs(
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

# ---- user's formatting: Times New Roman 12 pt throughout; no bold/italic except the title; no heading
#      outline levels (removes Word's collapse triangles beside headings)
QN = lambda t: WNS + t
SIDEBOX = {"MDPI14history", "MDPI15academiceditor", "MDPI61citation", "MDPI72copyright"}  # fixed-size template box
styles_el = doc.styles.element
for st in styles_el.iter(QN("style")):
    sid = st.get(QN("styleId"))
    ppr = st.find(QN("pPr"))
    if ppr is not None:
        for ol in ppr.findall(QN("outlineLvl")):
            ppr.remove(ol)
    rpr = st.find(QN("rPr"))
    if rpr is None or not (sid or "").startswith("MDPI") or sid in SIDEBOX:
        continue  # page header/footer styles keep the template's look
    if sid != "MDPI12title":
        for t in ("b", "bCs", "i", "iCs"):
            for e in rpr.findall(QN(t)):
                rpr.remove(e)
    rf = rpr.find(QN("rFonts"))
    if rf is not None and rf.get(QN("ascii")) not in ("Cambria Math", "Symbol"):
        for a in ("ascii", "hAnsi", "cs"):
            rf.set(QN(a), "Times New Roman")
    for t in ("sz", "szCs"):
        e = rpr.find(QN(t))
        if e is not None:
            e.set(QN("val"), "36" if sid == "MDPI12title" else "24")  # title 18 pt, as in the template
dd = styles_el.find(QN("docDefaults") + "/" + QN("rPrDefault") + "/" + QN("rPr"))
rf = dd.find(QN("rFonts"))
for a in ("ascii", "hAnsi", "cs"):
    rf.set(QN(a), "Times New Roman")
for t in ("sz", "szCs"):
    e = dd.find(QN(t))
    if e is None:
        e = parse_xml(f'<w:{t} {W} w:val="24"/>'); dd.append(e)
    e.set(QN("val"), "24")
for p_el in body.iter(QN("p")):
    is_title = pstyle(p_el) == "MDPI12title"
    in_box = pstyle(p_el) in SIDEBOX
    for rpr in p_el.iter(QN("rPr")):
        if rpr.getparent().tag != QN("r"):
            continue
        if not is_title:
            for t in ("b", "bCs", "i", "iCs"):
                for e in rpr.findall(QN(t)):
                    rpr.remove(e)
        for t in ("sz", "szCs"):
            for e in rpr.findall(QN(t)):
                if not in_box:
                    e.set(QN("val"), "36" if is_title else "24")
        rf = rpr.find(QN("rFonts"))
        if rf is not None and rf.get(QN("ascii")) not in ("Cambria Math", "Consolas"):
            for a in ("ascii", "hAnsi", "cs"):
                rf.set(QN(a), "Times New Roman")
for bm in list(body.iter(QN("bookmarkStart"))) + list(body.iter(QN("bookmarkEnd"))):
    bm.getparent().remove(bm)
for ol in list(body.iter(QN("outlineLvl"))):
    ol.getparent().remove(ol)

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
       'docPropsVTypes"><Template>engproc-template.dot</Template></Properties>')
tmp = OUT.with_suffix(".tmp")
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for it in zin.infolist():
        zout.writestr(it, APP if it.filename == "docProps/app.xml" else zin.read(it.filename))
tmp.replace(OUT)
with zipfile.ZipFile(OUT) as z:
    docxml = z.read("word/document.xml").decode("utf8")
assert "<w:b/>" not in docxml.replace(docxml[docxml.find('MDPI12title'):docxml.find('MDPI13authornames')], "")
assert "<w:i/>" not in docxml and "outlineLvl" not in docxml
for bad in ("w:highlight", "[[", "AUTHOR", "Paste Figure", "w:commentReference", "w:ins ", "w:del ", "w:bookmarkStart"):
    assert bad not in docxml, f"leftover mark in final document: {bad}"
print("saved", OUT, "| equations", EQN[0], "| tables", TBL[0], "| figures", FIG[0], "| refs", len(ORDER))
