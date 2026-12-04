"""Build the ASEC2026 (MDPI Applied Sciences template) full paper for the Bhopal AHP-GIS GWPZ study.

Approach: open the real MDPI applsci template (converted .dot -> .docx with LibreOffice, kept in
template/), keep its front matter, floating history box, headers/footers/logo, styles and the
reference numbering definition, delete the sample body, and append our content using the template's
own MDPI_* paragraph styles. Equations are native OMML (editable Word equations) laid out in the
template's 2-column borderless equation/number table. Map figures that the authors will paste are
left as clearly marked placeholder boxes. Text runs marked [[...]] are yellow-highlighted author
checks that must be resolved before submission.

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
OUT = ROOT / "Bhopal_GWPZ_AHP_ASEC2026_FullPaper_DRAFT.docx"
DASH = ROOT / "figures" / "Fig_UWPZ_analytical_dashboard.png"
MAP_TERRAIN = ROOT / "figures" / "maps" / "Fig_terrain_contour_stations_hillshade.png"
MAP_SURFACE_GWPZ = ROOT / "figures" / "maps" / "Fig_reclassified_surface_layers_and_GWPZ.png"
MAP_AQUIFER = ROOT / "figures" / "maps" / "Fig_reclassified_aquifer_thickness.png"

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
    "naquim": "Central Ground Water Board (CGWB). <i>National Aquifer Mapping and Management Plan of Bhopal Urban Agglomerate</i>; CGWB North Central Region: Bhopal, India, 2024. Available online: https://www.cgwb.gov.in/cgwbpnm/publication-detail/1660 (accessed on [[day month year]]).",
    "diaz": "Díaz-Alcaide, S.; Martínez-Santos, P. Review: Advances in groundwater potential mapping. <i>Hydrogeol. J.</i> <b>2019</b>, <i>27</i>, 2307–2324. https://doi.org/10.1007/s10040-019-02001-3.",
    "saaty77": "Saaty, T.L. A scaling method for priorities in hierarchical structures. <i>J. Math. Psychol.</i> <b>1977</b>, <i>15</i>, 234–281. https://doi.org/10.1016/0022-2496(77)90033-5.",
    "saaty80": "Saaty, T.L. <i>The Analytic Hierarchy Process: Planning, Priority Setting, Resource Allocation</i>; McGraw-Hill: New York, NY, USA, 1980.",
    "malczewski": "Malczewski, J. GIS-based multicriteria decision analysis: A survey of the literature. <i>Int. J. Geogr. Inf. Sci.</i> <b>2006</b>, <i>20</i>, 703–726. https://doi.org/10.1080/13658810600661508.",
    "machiwal": "Machiwal, D.; Jha, M.K.; Mal, B.C. Assessment of groundwater potential in a semi-arid region of India using remote sensing, GIS and MCDM techniques. <i>Water Resour. Manag.</i> <b>2011</b>, <i>25</i>, 1359–1386. https://doi.org/10.1007/s11269-010-9749-y.",
    "rahmati": "Rahmati, O.; Nazari Samani, A.; Mahdavi, M.; Pourghasemi, H.R.; Zeinivand, H. Groundwater potential mapping at Kurdistan region of Iran using analytic hierarchy process and GIS. <i>Arab. J. Geosci.</i> <b>2015</b>, <i>8</i>, 7059–7071. https://doi.org/10.1007/s12517-014-1668-4.",
    "kumar": "Kumar, A.; Krishna, A.P. Assessment of groundwater potential zones in coal mining impacted hard-rock terrain of India by integrating geospatial and analytic hierarchy process (AHP) approach. <i>Geocarto Int.</i> <b>2018</b>, <i>33</i>, 105–129. https://doi.org/10.1080/10106049.2016.1232314.",
    "arulbalaji": "Arulbalaji, P.; Padmalal, D.; Sreelash, K. GIS and AHP techniques based delineation of groundwater potential zones: A case study from southern Western Ghats, India. <i>Sci. Rep.</i> <b>2019</b>, <i>9</i>, 2082. https://doi.org/10.1038/s41598-019-38567-x.",
    "pinto": "Pinto, D.; Shrestha, S.; Babel, M.S.; Ninsawat, S. Delineation of groundwater potential zones in the Comoro watershed, Timor Leste using GIS, remote sensing and analytic hierarchy process (AHP) technique. <i>Appl. Water Sci.</i> <b>2017</b>, <i>7</i>, 503–519. https://doi.org/10.1007/s13201-015-0270-6.",
    "wris": "India-WRIS. Water Resources Information System of India; National Water Informatics Centre, Ministry of Jal Shakti, Government of India. Available online: https://indiawris.gov.in (accessed on [[day month year]]).",
    "uwis": "National Remote Sensing Centre (NRSC), ISRO. Urban Water Body Information System (UWIS), Bhuvan Geoportal. Available online: https://bhuvan-app3.nrsc.gov.in/jjm_ver2/ (accessed on [[day month year]]).",
    "farr": "Farr, T.G.; Rosen, P.A.; Caro, E.; Crippen, R.; Duren, R.; Hensley, S.; Kobrick, M.; Paller, M.; Rodriguez, E.; Roth, L.; et al. The Shuttle Radar Topography Mission. <i>Rev. Geophys.</i> <b>2007</b>, <i>45</i>, RG2004. https://doi.org/10.1029/2005RG000183.",
    "qgis": "QGIS Development Team. <i>QGIS Geographic Information System</i>, version 3.44; Open Source Geospatial Foundation Project. Available online: https://qgis.org (accessed on [[day month year]]).",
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
    add(P("MDPI52figure", raw_runs=run_xml(marker)))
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
    "in India and elsewhere {@machiwal,rahmati,kumar,arulbalaji,pinto}. A recurring weakness in this literature, "
    "however, is validation: many studies stop at the classified map, or compare it with a small number of well yields, "
    "and few urban applications test the zonation against independently observed groundwater levels {@diaz}.")
txt("Bhopal, the capital of Madhya Pradesh in central India, is a rapidly growing city whose water supply relies on "
    "a combination of surface reservoirs and groundwater. The Central Ground Water Board (CGWB) has recently prepared a "
    "dedicated aquifer-mapping and management plan for the Bhopal urban agglomerate, which covers about 416 km^2^ in the "
    "southern part of Bhopal district and includes an artificial-recharge component {@naquim}. Heterogeneous terrain, "
    "contrasting hard-rock aquifer units and continuing urban expansion make the spatial distribution of groundwater "
    "potential within the city uneven, yet an open, GIS-based GWPZ assessment for the city that integrates terrain, "
    "climatic and aquifer information and is checked against independent groundwater-level observations has not, to our "
    "knowledge, been reported. [[AUTHOR: add 1–2 sentences on Bhopal’s geology (e.g., Deccan Trap basalt / Vindhyan "
    "sandstone units) and current water-supply mix, citing the CGWB report]]")
add(P("MDPI35textbeforelist", "Against this background, the objectives of this study are:"))
add(P("MDPI37itemize", "to prepare six standardised thematic layers—elevation (DEM), slope, distance to drainage, "
      "rainfall, aquifer type and aquifer thickness—from authentic public sources for Bhopal city;"))
add(P("MDPI37itemize", "to derive criterion weights with the AHP and integrate the reclassified layers through a "
      "weighted overlay (raster calculation) in QGIS to delineate five groundwater-potential zones; and"))
add(P("MDPI37itemize", "to evaluate the resulting zonation against independent groundwater-level observations from "
      "urban monitoring wells, and to discuss its use for recharge prioritisation and urban groundwater planning."))

# ---------------- 2. Materials and Methods
h1("2. Materials and Methods")
txt_noind("The workflow comprised five stages (Figure 1 is reserved for the authors’ methodology flowchart from the "
          "poster): (i) data acquisition, (ii) preparation of thematic layers, (iii) clipping to the study area, "
          "(iv) reclassification to a common five-class suitability scale, and (v) AHP weighting and weighted overlay, "
          "followed by an independent check against observed groundwater levels. All processing was performed in QGIS "
          "{@qgis} version 3.44, in the WGS 84 / UTM Zone 43N projected coordinate system "
          "[[AUTHOR: confirm EPSG:32643]].")
map_placeholder("Methodology flowchart (from poster)",
                "Data acquisition → thematic layers → clip → reclassify → AHP weights → raster calculator → GWPZ → validation")
caption("Methodological workflow adopted for the AHP–GIS delineation and evaluation of groundwater potential zones "
        "in Bhopal city.")
C["fig_flow"] = FIG[0]

h2("2.1. Study Area")
txt("The study area is the urban area of Bhopal city (approximately centred on 23.25° N, 77.41° E) in central India "
    "(Figure 2). The hill-shade and contours show a broadly gentle surface interrupted by a ridge-and-scarp belt that "
    "runs through the centre of the city and along its south-western margin, while the river network drains mainly "
    "towards the south and south-east. After clipping and the removal of background pixels (Section 2.4), the valid analysis area of the final "
    "groundwater-potential raster is 408.25 km^2^, close to the ≈416 km^2^ reported by CGWB for the Bhopal urban "
    "agglomerate {@naquim}. [[AUTHOR: state the exact boundary used — dataset name, provider, version/date — e.g., "
    "Bhopal Municipal Corporation ward boundary; add elevation range, climate, mean annual rainfall and the main lakes]]")
image_figure(MAP_TERRAIN)
caption("Study area and terrain context of Bhopal city: contour lines derived from the SRTM DEM (top left); groundwater-"
        "level monitoring stations used for evaluation (January, pre-monsoon and November 2022) and the river network "
        "(top right); and hill-shade derived from the SRTM DEM (bottom left; shading values 110–233). The blue outline "
        "is the city boundary used for clipping. [[AUTHOR: add a scale bar and, if possible, an India/Madhya Pradesh "
        "locator inset to this map]]")
C["fig_study"] = FIG[0]

h2("2.2. Data Acquisition")
txt("All inputs were obtained from authentic, publicly accessible government or open sources (Table 1). "
    "Hydrogeological information—aquifer type and aquifer thickness—was obtained from the Water Resources Information "
    "System of India (India-WRIS) {@wris}. Independent groundwater-level observations, expressed as depth to water in "
    "metres below ground level (m bgl), were compiled from the Urban Water Information System (UWIS) of the Bhuvan "
    "geoportal operated by NRSC–ISRO {@uwis} for January 2022, the 2022 pre-monsoon season (May) and November 2022 "
    "[[AUTHOR: the map credits ‘CGWB groundwater monitoring data (2022)’ and the workbook sheet is labelled "
    "‘Nov_2022_WRIS’ — state the provider and the portal consistently]]. Terrain was represented by the Shuttle Radar "
    "Topography Mission (SRTM) DEM {@farr}. Contours and a hill-shade derived from the DEM (Figure 2) were used only for terrain interpretation and visual quality control, not as "
    "weighted criteria.")
table("Datasets, sources and derived thematic layers.",
      ["Dataset", "Source", "Native format / resolution", "Derived layer"],
      [["Digital Elevation Model", "SRTM {@farr} [[AUTHOR: version, e.g., 1 arc-second]]", "Raster; 30 m analysis grid", "Elevation (DEM); slope; drainage"],
       ["Drainage network", "[[AUTHOR: derived from DEM in QGIS, or WRIS vector]]", "Vector / raster", "Distance to drainage"],
       ["Rainfall", "[[AUTHOR: e.g., IMD gridded / CHIRPS, period]]", "[[grid / stations]]", "Annual rainfall surface"],
       ["Aquifer type", "India-WRIS {@wris}", "Vector; analysed on ≈1.02 km cells", "Aquifer suitability class"],
       ["Aquifer thickness", "India-WRIS {@wris}", "Vector; analysed on ≈1.02 km cells", "Thickness suitability class"],
       ["Groundwater level", "Bhuvan UWIS, NRSC–ISRO {@uwis}", "Point observations (m bgl)", "Independent evaluation data"],
       ["Study-area boundary", "[[AUTHOR: name, provider, version]]", "Vector polygon", "Clip mask"]],
      widths=[1750, 2350, 1900, 1857])
C["tab_data"] = TBL[0]

h2("2.3. Preparation of Thematic Layers in QGIS")
txt("All layers were projected to a common coordinate system and snapped to the 30 m grid of the DEM so that every "
    "cell of the overlay referred to the same ground location. The six criteria were prepared as follows:")
bullet("**Elevation (DEM):** the DEM tiles were mosaicked (Raster ▸ Miscellaneous ▸ Merge), reprojected (Warp) and "
       "depressions were filled [[AUTHOR: confirm tool, e.g., SAGA Fill sinks]] to obtain a hydrologically consistent "
       "surface. Low-lying terrain favours the accumulation of runoff and infiltration;")
bullet("**Slope:** slope in degrees was computed from the DEM with Raster ▸ Analysis ▸ Slope. Gentle slopes retain "
       "runoff for longer and favour infiltration, whereas steep slopes promote rapid surface runoff;")
bullet("**Distance to drainage:** the stream network was [[AUTHOR: extracted from the DEM with r.watershed / "
       "r.stream.extract (threshold = … cells) / obtained from WRIS]], rasterised, and the Euclidean distance from every "
       "cell to the nearest channel was computed with Raster ▸ Analysis ▸ Proximity (Raster Distance). Cells close to "
       "channels receive more recharge from streamflow;")
bullet("**Rainfall:** mean annual rainfall [[AUTHOR: period and source]] was interpolated to a continuous surface "
       "[[AUTHOR: e.g., IDW, power = 2]] on the common grid. Rainfall is the principal input of recharge;")
bullet("**Aquifer type and aquifer thickness:** the WRIS aquifer polygons were converted to rasters with Rasterize "
       "(vector to raster) on their own attribute fields. Their class statistics are reported on cells of ≈1.02 km "
       "(≈1.043 km^2^ per cell), reflecting the coarse scale of the source mapping; for the overlay they were resampled to "
       "the common 30 m grid by nearest neighbour [[AUTHOR: confirm]], which aligns the layers but adds no spatial detail.")

h2("2.4. Clipping to the Study Area")
txt("Each prepared raster was clipped to the study-area boundary with Raster ▸ Extraction ▸ Clip Raster by Mask Layer, "
    "using the same boundary polygon, target resolution and alignment for every layer, and with cells outside the "
    "boundary written as NoData. In the final groundwater-potential raster, 130 cells (0.117 km^2^) carry the value 0; "
    "these were treated as background along the mask edge and excluded, leaving 453,611 valid 30 m cells (408.25 km^2^). "
    "[[AUTHOR: state what was checked — e.g., that all 0-valued cells fall outside or on the boundary, via a "
    "boundary-vs-mask overlay — rather than assuming it]]")

h2("2.5. Reclassification")
txt(f"Because the six criteria are measured in different units, each was reclassified (Raster ▸ Analysis ▸ "
    f"Reclassify by Table / r.reclass) onto a common ordinal scale from 1 (very low) to 5 (very high) suitability for "
    f"groundwater occurrence. The direction of each reclassification follows the hydrogeological reasoning in Section "
    f"2.3 and is summarised in Table {TBL[0] + 1}; class limits were set by [[AUTHOR: natural breaks (Jenks) / equal "
    f"interval / expert thresholds]].")
table("Reclassification scheme of the thematic layers (5 = highest groundwater potential).",
      ["Criterion", "Direction of suitability", "Class 1 (very low)", "Class 3 (moderate)", "Class 5 (very high)"],
      [["Elevation (DEM)", "Lower → higher", "[[> … m]]", "[[… – … m]]", "[[< … m]]"],
       ["Slope", "Gentler → higher", "[[> …°]]", "[[… – …°]]", "[[< …°]]"],
       ["Distance to drainage", "Nearer → higher", "[[> … m]]", "[[… – … m]]", "[[< … m]]"],
       ["Rainfall", "Wetter → higher", "[[< … mm]]", "[[… – … mm]]", "[[> … mm]]"],
       ["Aquifer type", "More productive → higher", "[[unit]]", "[[unit]]", "[[unit]]"],
       ["Aquifer thickness", "Thicker → higher", "[[< … m]]", "[[… – … m]]", "[[> … m]]"]],
      widths=[1600, 1757, 1500, 1500, 1500],
      footer="Classes 2 and 4 are intermediate; complete the limits from the QGIS reclassification tables.")
C["tab_reclass"] = TBL[0]

h2("2.6. Analytical Hierarchy Process (AHP)")
txt("Criterion weights were derived with the AHP {@saaty77,saaty80}. Each pair of criteria was compared on Saaty’s "
    "1–9 scale, where 1 indicates equal importance and 9 the extreme importance of one criterion over another, to build "
    "a reciprocal pairwise comparison matrix **A** = [*a*~ij~] whose lower-triangle judgements determine the upper "
    "triangle through")
equation(msub(mr("a"), mr("ji")) + mr("=") + mfrac(mr("1"), msub(mr("a"), mr("ij"))) + mr(",") + mr("\u2003")
         + msub(mr("a"), mr("ii")) + mr("=1"))
txt_noind("The normalised principal eigenvector **w** of **A** gives the criterion weights,")
equation(mr("A") + mr("w") + mr("=") + msub(mr("λ"), mr("max", True)) + mr("w") + mr(",") + mr("\u2003")
         + msum(mr("i=1"), mr("n"), msub(mr("w"), mr("i"))) + mr("=1"))
txt_noind("and the logical coherence of the judgements is expressed by the consistency index (CI) and the consistency "
          "ratio (CR),")
equation(mr("CI", True) + mr("=") + mfrac(msub(mr("λ"), mr("max", True)) + mr("−") + mr("n"), mr("n") + mr("−1")))
equation(mr("CR", True) + mr("=") + mfrac(mr("CI", True), mr("RI", True)))
txt_noind("where *n* = 6 is the number of criteria and RI = 1.24 is Saaty’s random consistency index for *n* = 6 "
          "{@saaty80}. Judgements are considered acceptable when CR < 0.10.")

table("Pairwise comparison matrix of the six criteria and the resulting AHP weights (entries as recorded; "
      "row criterion compared with column criterion).",
      ["Criterion", "DEM", "SLP", "DRN", "RNF", "THK", "AQF", "Weight"],
      [["Elevation (DEM)", "1", "1/3", "1/7", "1/5", "1/5", "1/4", "0.036"],
       ["Slope (SLP)", "3", "1", "1/5", "1/3", "1/3", "1/2", "0.072"],
       ["Distance to drainage (DRN)", "7", "5", "1", "1/3", "1", "2", "0.211"],
       ["Rainfall (RNF)", "5", "3", "3", "1", "3.33", "5", "0.399"],
       ["Aquifer thickness (THK)", "5", "3", "1", "0.3", "1", "1/2", "0.144"],
       ["Aquifer type (AQF)", "4", "2", "1/2", "1/5", "2", "1", "0.138"]],
      widths=[2257, 700, 700, 700, 700, 700, 700, 1400],
      footer="λ~max~ = 6.519; CI = 0.104; RI = 1.24; CR = 0.084 (< 0.10). Weights are the normalised principal "
             "eigenvector of the matrix as recorded in the authors’ worksheet (the RNF–THK judgement was entered as "
             "0.3 ≈ 1/3). [[AUTHOR CHECK: the worksheet also lists a separate four-criterion weight set (DRN 0.49, "
             "SLP 0.25, DEM 0.13, RNF 0.13) that does not follow from this matrix and omits the two aquifer layers. "
             "Confirm which weights were typed into the Raster Calculator and keep Table 3/Eq. 6 consistent with it. Note that the GWPZ map figure displays only the four surface criteria beside it, and the ≈1 km aquifer/thickness blocks are not visible in the GWPZ pattern. "
             "Also confirm that ‘DEP’ in the worksheet denotes the aquifer-type layer.]]")
C["tab_ahp"] = TBL[0]

h2("2.7. Weighted Overlay through Raster Calculation")
txt("The reclassified layers were integrated by weighted linear combination in the QGIS Raster Calculator to obtain a "
    "groundwater potential index (GWPZI) for every cell,")
equation(mr("GWPZI", True) + mr("=") + msum(mr("i=1"), mr("n"), msub(mr("w"), mr("i")) + mr("×") + msub(mr("R"), mr("i"))))
txt_noind("where *w*~i~ is the AHP weight and *R*~i~ the reclassified score (1–5) of criterion *i*. With the weights of "
          f"Table {C['tab_ahp']}, Equation (5) becomes")
line1 = (mr("GWPZI", True) + mr("=0.036") + msub(mr("R"), mr("DEM", True)) + mr("+0.072") + msub(mr("R"), mr("SLP", True))
         + mr("+0.211") + msub(mr("R"), mr("DRN", True)))
line2 = (mr("+0.399") + msub(mr("R"), mr("RNF", True)) + mr("+0.144") + msub(mr("R"), mr("THK", True))
         + mr("+0.138") + msub(mr("R"), mr("AQF", True)))
equation(f"<m:eqArr><m:e>{line1}</m:e><m:e>{line2}</m:e></m:eqArr>")
txt_noind("which was entered in the QGIS Raster Calculator as")
add(P("MDPI32textnoindent", extra_ppr='<w:ind w:left="2835"/><w:jc w:val="left"/>', raw_runs=run_xml(
    '("DEM_rc@1"*0.036) + ("SLP_rc@1"*0.072) + ("DRN_rc@1"*0.211) + ("RNF_rc@1"*0.399) + '
    '("THK_rc@1"*0.144) + ("AQF_rc@1"*0.138)', mono=True)))
txt_noind("[[AUTHOR: replace with your exact expression and layer names]]. Because the weights sum "
          "to one and every input lies between 1 and 5, GWPZI also lies between 1 and 5. The continuous index was finally "
          "reclassified into five groundwater-potential zones—very low (1), low (2), moderate (3), high (4) and very high "
          "(5)—using [[AUTHOR: class limits / method]].")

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
          "the number of observations. Class-wise mean depths to water were also compared. Because this comparison uses "
          "a single, non-probabilistic set of monitoring wells, it is treated as a consistency check of the zonation "
          "against field evidence, not as a classification-accuracy assessment.")
import csv as _csv
_wl = list(_csv.DictReader(open(ROOT / "data" / "derived_water_levels_15_locations_2022.csv")))
txt("The groundwater-level observations come from 15 monitoring locations inside the city boundary (Figure 2), "
    "mostly dug wells labelled ‘Bhopal Urban’ in the source records, plus wells at Ahmedpur and Chichli and the Misrod "
    "deep bore-well piezometer. Three 2022 periods are available (Table "
    f"{TBL[0] + 1}; Figure {FIG[0] + 1}). January 2022 values exist for all 15 locations (16 readings, because one "
    "location carries two different readings, 2.8 and 1.8 m bgl). The pre-monsoon (May) 2022 values cover 7 locations, "
    "and November 2022 values cover 2 (Chichli and Misrod). January values were taken from the January sheet of the "
    "groundwater workbook and matched to the locations by their exact coordinates. Mean depth to water was 3.54 m bgl in "
    "January (range 1.00–7.90 m; n = 16), 3.56 m bgl in the pre-monsoon season (1.51–5.11 m; n = 7) and 4.70 m bgl in "
    "November (n = 2). At all seven wells observed in both January and the pre-monsoon season, the water table was deeper "
    "before the monsoon, by 0.31–2.51 m (mean 1.31 m). This is consistent with dry-season abstraction and the absence of "
    "recharge between January and May. The district-wide records outside the city (the 2019 August sheet and the November "
    "2022 India-WRIS sheet, which has no coordinates) were not used. "
    "[[AUTHOR: these files give 25 observations (16 + 7 + 2), not the 36 quoted in the abstract — confirm the count used "
    "for the validation statistics; also check the Chichli November value (6.12 m), which is identical to the Berasia "
    "value in the November sheet and deeper than its pre-monsoon value]]")
table("Groundwater-level observations (depth to water, m bgl) at the 15 monitoring locations inside Bhopal city, 2022.",
      ["ID", "Station", "Lat. (°N)", "Long. (°E)", "Jan. 2022", "Pre-monsoon 2022", "Nov. 2022"],
      [[r["Loc"], r["Station"], r["Latitude"], r["Longitude"], r["Jan_2022"] or "—",
        r["PreMonsoon_2022"] or "—", r["Nov_2022"] or "—"] for r in _wl],
      widths=[480, 1250, 1300, 1300, 1050, 1327, 1150],
      footer="L08 has two January readings in the source sheet. Missing values (—) indicate no observation in that "
             "period. Sources: authors’ 2022 water-level layer and the January sheet of the groundwater workbook.")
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
    "Both maps show the ≈1 km cell structure of the source data.")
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
    "class, covering 128.09 km^2^ (31.37%), followed by the high (110.44 km^2^; 27.05%) and moderate (104.81 km^2^; "
    "25.67%) zones. Together, the high and very high zones account for 58.43% (238.52 km^2^) of the valid area, whereas "
    "the low and very low zones cover 15.90% (64.92 km^2^), of which the very low class occupies only 7.58 km^2^ (1.86%). "
    "The mean of the GWPZ class codes is 3.72 ± 1.11.")
txt("Spatially, the very high zone forms elongated, continuous belts that follow the drainage corridors, most "
    "extensively in the north, east and south-east of the city and along a west–east band in the west-centre. The low "
    "zone dominates the western part of the city, where the rainfall layer is least favourable, and a central tract "
    "that coincides with the ridge-and-scarp belt visible in the hill-shade (Figure 2). Very-low cells are scattered as "
    "narrow strips along these central and south-western scarps and as small patches on the western and south-western "
    "margins. Moderate and high classes occupy the transitional areas between drainage corridors.")
image_figure(MAP_SURFACE_GWPZ)
caption("AHP–GIS delineation of groundwater potential zones in Bhopal city. Left: reclassified surface criteria—"
        "elevation (DEM), distance to drainage, rainfall and slope—on the five-class scale (red = very low, dark green = "
        "very high). Right: final groundwater potential zones (very low to very high), with north arrow and scale bar.")
C["fig_gwpz"] = FIG[0]
table("Area statistics of the groundwater potential zones (30 m cells; 0-valued background excluded).",
      ["GWPZ class", "Raster value", "Pixel count", "Area (km²)", "Share of valid area (%)"],
      [["Very low", "1", "8426", "7.58", "1.86"],
       ["Low", "2", "63,707", "57.34", "14.04"],
       ["Moderate", "3", "116,451", "104.81", "25.67"],
       ["High", "4", "122,707", "110.44", "27.05"],
       ["Very high", "5", "142,320", "128.09", "31.37"],
       ["Total (valid area)", "—", "453,611", "408.25", "100.00"]],
      widths=[1857, 1300, 1500, 1500, 1700],
      footer="Shares are computed from pixel counts (pixel area 900 m²). [[AUTHOR: the abstract quotes 31.38% and "
             "14.05%, obtained from the rounded km² values; use one convention throughout]]")
C["tab_gwpz"] = TBL[0]
image_figure(DASH)
caption("Analytical dashboard of the groundwater-potential assessment, generated from the authors’ QGIS raster "
        "statistics: headline indicators (valid area; shares of high + very high and low + very low potential; share of "
        "aquifer-type classes 4–5); (a) area of each groundwater-potential class; (b) class distribution of the "
        "reclassified aquifer-type and aquifer-thickness layers; (c) AHP pairwise comparison matrix (log-scaled colour; "
        "blue = row more important, red = column more important); (d) mean ± 1 standard deviation of the reclassified "
        "class codes of each input layer and of the GWPZ output.")
C["fig_dash"] = FIG[0]

h2("3.3. Evaluation against Observed Groundwater Levels")
txt(f"The GWPZ classes show the expected negative association with observed depth to water (Table {TBL[0] + 1}; "
    f"Figure {FIG[0] + 1}). Spearman’s rank correlation is ρ = −0.401 (*p* = 0.015) and Pearson’s correlation is "
    "*r* = −0.328, so wells in higher-potential classes tend to have shallower water levels. The linear regression of "
    "depth on class gives *R*^2^ = 0.107, RMSE = 2.39 m and MAE = 1.95 m. The mean observed depth to water is 1.79 m bgl "
    "in the very high zone, compared with 2.81 m bgl in the very low zone. The association is statistically significant "
    "but moderate: the zonation explains about 11% of the variance in observed depth to water, which is expected given "
    "the small sample, the mixing of seasons and the influence of local pumping on urban water levels (Section 4).")
table("Statistical evaluation of the GWPZ classes against observed depth to groundwater.",
      ["Metric", "Value", "Interpretation"],
      [["Observations / locations", "36 / 15 [[confirm; files hold 25]]", "Jan., pre-monsoon (May) and Nov. 2022"],
       ["Pearson’s *r*", "−0.328", "Negative linear association"],
       ["Spearman’s ρ (*p*-value)", "−0.401 (0.015)", "Significant monotonic association"],
       ["*R*^2^ (linear regression)", "0.107", "≈11% of variance explained"],
       ["RMSE", "2.39 m", "Typical prediction error"],
       ["MAE", "1.95 m", "Mean absolute prediction error"],
       ["Mean depth, very high zone", "1.79 m bgl", "Shallowest water levels"],
       ["Mean depth, very low zone", "2.81 m bgl", "Deeper water levels"]],
      widths=[2700, 1800, 3357],
      footer="Values as computed by the authors in the validation worksheet [[AUTHOR: attach the point table "
             "(well, date, depth, sampled GWPZ class) as supplementary material so the statistics can be reproduced]].")
C["tab_val"] = TBL[0]
map_placeholder("Validation figure",
                "(a) monitoring wells over the GWPZ map; (b) depth to water vs GWPZ class (box/scatter with regression line)",
                height_in=3.4)
caption("Evaluation of the zonation: (a) groundwater-level monitoring locations overlaid on the GWPZ map; "
        "(b) observed depth to water (m bgl) by GWPZ class, with the fitted regression line.")
C["fig_val"] = FIG[0]

# ---------------- 4. Discussion
h1("4. Discussion")
txt("The AHP weighting assigns the largest influence to rainfall (0.399) and distance to drainage (0.211), followed by "
    "the two aquifer layers (0.144 and 0.138), with slope and elevation contributing least. This ranking agrees with the "
    "common finding that recharge input and proximity to surface-water pathways dominate groundwater potential in "
    "Indian hard-rock and semi-arid terrains {@machiwal,kumar,arulbalaji}, while the explicit inclusion of aquifer type "
    "and thickness adds a subsurface control that many surface-only applications lack {@diaz}. The judgements were "
    "internally consistent (CR = 0.084). The resulting distribution—most of the city in the moderate-to-very-high "
    "classes, and less than 2% in the very low class—reflects the gentle relief, the dense drainage network and the "
    "favourable aquifer-type rating across most of the area; the much smaller extent of thick aquifer sections "
    "(classes 4–5 = 18.78%) indicates that storage capacity, rather than infiltration opportunity, is the more limiting "
    "factor in parts of the city.")
txt("The evaluation provides independent support for the direction of the zonation: higher-potential classes coincide "
    "with shallower observed water levels, and the rank correlation is statistically significant. The modest *R*^2^, "
    "however, shows that the map should be read as a relative screening tool rather than a predictor of water-level "
    "depth. Similar AHP–GIS studies likewise recommend that GWPZ maps complement, rather than replace, field "
    "investigation {@diaz,pinto}. For urban planning, the high and very high zones (≈239 km^2^) are candidates for "
    "protecting recharge areas from further sealing and for siting recharge structures, while the low and very low zones "
    "indicate where groundwater development should be cautious—consistent with the recharge-oriented management "
    "approach of the CGWB plan for the Bhopal urban agglomerate {@naquim}.")
add(P("MDPI35textbeforelist", "Several limitations should be acknowledged:"))
bullet("the aquifer-type and aquifer-thickness layers derive from regional mapping on ≈1 km cells; resampling them to "
       "30 m aligns the grids but cannot recover sub-kilometre heterogeneity;")
bullet("the criteria set omits factors often used elsewhere—geology/lithology, geomorphology, lineament density, soil "
       "and land use/land cover—which are particularly relevant where urban sealing alters infiltration;")
bullet("AHP weights reflect expert judgement; a sensitivity analysis (e.g., single-parameter or map-removal) would "
       "show how robust the zonation is to the weighting;")
bullet("the evaluation relies on a small number of monitoring wells, combines several seasons, and uses depth to water, "
       "which in a city is also controlled by pumping; well yield, recharge estimates or a larger, seasonally stratified "
       "sample would strengthen the assessment.")

# ---------------- 5. Conclusions
h1("5. Conclusions")
txt("This study delineated groundwater potential zones for Bhopal city by integrating six thematic layers—elevation, "
    "slope, distance to drainage, rainfall, aquifer type and aquifer thickness—prepared from India-WRIS and other public "
    "data in QGIS, weighted with the AHP (CR = 0.084) and combined through raster calculation. Of the 408.25 km^2^ "
    "valid area, 31.37% falls in the very high, 27.05% in the high, 25.67% in the moderate, 14.04% in the low and 1.86% "
    "in the very low potential zone. An independent comparison with observed groundwater levels showed the expected "
    "negative association between potential class and depth to water (Spearman ρ = −0.401, *p* = 0.015), with a "
    "moderate explanatory power (*R*^2^ = 0.107). The workflow is transparent and built on openly available data and "
    "software, and it offers a practical basis for prioritising recharge-area protection and groundwater development in "
    "Bhopal and in other rapidly urbanising cities facing groundwater stress. Future work should add lithological, "
    "lineament and land-use controls, test weight sensitivity, and extend the evaluation with a denser, seasonally "
    "stratified monitoring data set.")

# ---------------- Back matter
def back(label, text):
    add(P("MDPI62backmatter", raw_runs=run_xml(label + " ", b=True) + runs(text)))


back("Author Contributions:", "Conceptualization, M.M.; methodology, M.M.; software, M.M.; validation, M.M.; formal "
     "analysis, M.M.; data curation, M.M.; writing—original draft preparation, M.M.; writing—review and editing, J.P. and "
     "B.D.; visualization, M.M.; supervision, J.P. [[AUTHOR: confirm CRediT roles]] All authors have read and agreed to "
     "the published version of the manuscript.")
back("Funding:", "This research received no external funding.")
back("Institutional Review Board Statement:", "Not applicable.")
back("Informed Consent Statement:", "Not applicable.")
back("Data Availability Statement:", "The source data are publicly available from India-WRIS and the Bhuvan UWIS "
     "geoportal (see References). [[AUTHOR: state where the derived rasters and the validation point table are "
     "provided — e.g., as supplementary material — and claim availability only for files that are ready to share]]")
back("Acknowledgments:", "The authors thank the Department of Geography, Indira Gandhi National Tribal University, "
     "Amarkantak, for facilities, and acknowledge India-WRIS and NRSC–ISRO for open data access. During the preparation "
     "of this manuscript, the authors used Claude (Anthropic) to assist with drafting text and generating the dashboard "
     "figure from their own data; the authors have reviewed and edited the output and take full responsibility for the "
     "content of this publication. [[AUTHOR: keep/adjust the GenAI disclosure as required by MDPI]]")
back("Conflicts of Interest:", "The authors declare no conflicts of interest.")

h1("Abbreviations")
txt_noind("The following abbreviations are used in this manuscript:")
abbr = [("AHP", "Analytical Hierarchy Process"), ("CGWB", "Central Ground Water Board"), ("CI / CR", "Consistency index / consistency ratio"),
        ("DEM", "Digital Elevation Model"), ("GIS", "Geographic Information System"), ("GWPZ", "Groundwater potential zone"),
        ("GWPZI", "Groundwater potential index"), ("m bgl", "Metres below ground level"), ("MAE", "Mean absolute error"),
        ("MCDA", "Multi-criteria decision analysis"), ("NRSC", "National Remote Sensing Centre"), ("RMSE", "Root-mean-square error"),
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
         run_xml("ressch.bikash.das@igntu.ac.in", hl=True) + run_xml(" (B.D.)"))
set_runs(aff[1], run_xml("*", b=True) + "<w:r><w:tab/></w:r>" +
         run_xml("Correspondence: research.mukul.maravi@igntu.ac.in"))
set_runs(aff[2], run_xml("†", b=True) + "<w:r><w:tab/></w:r>" +
         run_xml("Presented at the 7th International Electronic Conference on Applied Sciences (ASEC2026), ") +
         run_xml("[dates; online event page — confirm]", hl=True) + run_xml("."))
# affiliation 1 has a superscript "1" run in the template; we removed numbering (single affiliation)

absp = by_style["MDPI17abstract"]
# template: [0] Featured Application heading, [1] FA text, [2] Abstract heading, [3] abstract text
for el in absp[:2]:
    body.remove(el)
set_runs(absp[3], run_xml("Abstract: ", b=True) + runs(
    "Groundwater is central to urban water security, yet its spatial potential in fast-growing Indian cities is rarely "
    "mapped and tested against field observations. This study delineates groundwater potential zones (GWPZs) for Bhopal "
    "city, central India, with an Analytical Hierarchy Process (AHP)–GIS framework. Elevation, slope, distance to "
    "drainage, rainfall, and aquifer type and thickness from India-WRIS were prepared, clipped and reclassified in QGIS, "
    "weighted by AHP (consistency ratio = 0.084) and integrated by raster calculation. Of the 408.25 km² valid area, "
    "31.37% is classed as very high, 27.05% as high, 25.67% as moderate, 14.04% as low and 1.86% as very low potential. "
    "Evaluation against independent groundwater levels from Bhuvan-UWIS (NRSC–ISRO; 36 observations at 15 locations, "
    "2022) showed the expected negative association between potential class and depth to water (Spearman ρ = −0.401, "
    "p = 0.015; R² = 0.107; RMSE = 2.39 m), with a mean depth of 1.79 m bgl in the very high zone versus 2.81 m bgl in the "
    "very low zone. The framework offers an open, reproducible basis for recharge prioritisation and sustainable urban "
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
cp.last_modified_by = "Mukul Maravi"
cp.comments = ""
doc.save(str(OUT))
print("saved", OUT, "| equations", EQN[0], "| tables", TBL[0], "| figures", FIG[0], "| refs", len(ORDER))
