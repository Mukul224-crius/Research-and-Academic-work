"""Re-typeset the Haldia multi-index IEEE conference paper (Das, Prasad & Maravi) in the house
style of the Bhopal LCZ paper (Maravi, Prasad & Das).

Content source : source/IEEE_Conference-SAM__MD_GeoAI-ML_paper_1.docx (text transcribed in
                 reading order; wording unchanged apart from layout conventions listed below)
Style source   : source/Bhopal_LCZ_Composition_Paper_DRAFT_2_style_reference.docx
                 (the LCZ .docx itself is opened, its body is cleared and the new body is written
                 with the exact paragraph/run/table/equation formatting used there; its page
                 setup, styles, footer and footnote machinery are kept)

Style conversions applied (LCZ conventions):
  * single column A4, 2.5 cm margins, Times New Roman 11 pt, justified, first-line indent
  * bold 15 pt title; authors with numbered footnotes (affiliation, ORCID, e-mail);
    italic affiliation line; corresponding-author line
  * "Abstract" heading + paragraph; "Keywords:" line (no trailing full stop)
  * sentence-case numbered headings "1. Introduction", bold-italic "2.1. Study area"
  * equations as native, editable Word (OMML) objects with right-aligned numbers
  * figure captions "Fig. n." below figures; in-text "Fig. n"
  * numbered IEEE citations [n] converted to APA author-year citations and an alphabetical
    APA reference list (bibliographic details exactly as given by the authors)
Text in [[...]] is yellow-highlighted: author checks that must be resolved before submission.

Run from the project folder:  python3 scripts/build_figures.py && python3 scripts/build_paper.py
"""
import re
from pathlib import Path

from docx import Document
from docx.oxml import parse_xml
from docx.shared import Emu
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
STYLE = ROOT / "source" / "Bhopal_LCZ_Composition_Paper_DRAFT_2_style_reference.docx"
OUT = ROOT / "Haldia_MultiIndex_Paper_LCZ_style.docx"
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
TEXT_W = 11906 - 2 * 1418  # twips

# ------------------------------------------------------------------ references (as given)
# key: (in-text label, APA entry with <i>..</i> for italics, [[flag]] optional)
REFS = {
    1: ("Firozjaei et al., 2019", "Firozjaei, M. K., Sedighi, A., Kiavarz, M., Qureshi, S., Haase, D., & Alavipanah, S. K. (2019). Automated built-up extraction index: A new technique for mapping surface built-up areas using LANDSAT 8 OLI imagery. <i>Remote Sensing, 11</i>(17), 1966. https://doi.org/10.3390/rs11171966"),
    2: ("Sinha et al., 2020", "Sinha, S., Santra, A., & Mitra, S. S. (2020). Semi-automated impervious feature extraction using built-up indices developed from space-borne optical and SAR remotely sensed sensors. <i>Advances in Space Research, 66</i>(6), 1372–1385. https://doi.org/10.1016/j.asr.2020.05.040"),
    3: ("Chen et al., 2024", "Chen, Y., Xie, L., Liu, X., Qi, Y., & Ji, X. (2024). Identification of high-quality vegetation areas in Hubei Province based on an optimized vegetation health index. <i>Forests, 15</i>(9), 1576. https://doi.org/10.3390/f15091576"),
    4: ("Das & Prasad, 2025", "Das, B., & Prasad, J. (2025). Cellular automata (CA) and AI-based recurrent neural networks (RNNs) approaches in land use land cover (LULC) change dynamics using multi-spectral and multi-decadal Landsat data in Haldia, India. <i>Remote Sensing in Earth Systems Sciences, 8</i>(4), 1223–1243. https://doi.org/10.1007/s41976-025-00246-z"),
    5: ("Rahman et al., 2010", "Rahman, A., Krakauer, N., Roytman, L., Goldberg, M., & Kogan, F. (2010). Application of advanced very high resolution radiometer (AVHRR)-based vegetation health indices for estimation of malaria cases. <i>American Journal of Tropical Medicine and Hygiene, 82</i>(6), 1004–1009. https://doi.org/10.4269/ajtmh.2010.09-0201"),
    6: ("Isikdogan et al., 2017", "Isikdogan, F., Bovik, A. C., & Passalacqua, P. (2017). Surface water mapping by deep learning. <i>IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing, 10</i>(11), 4909–4918. https://doi.org/10.1109/JSTARS.2017.2735443"),
    7: ("Xian et al., 2026", "Xian, Z., Zhang, X., & Wang, L. (2026). SADA-Net: A shape feature optimization and multiscale context network for water body extraction from remote sensing images. <i>IEEE Transactions on Geoscience and Remote Sensing, 64</i>, 1–15. https://doi.org/10.1109/TGRS.2026.3571297 [[CHECK: a paper with this title was found by Wang, B., Chen, Z., Wu, L., Yang, X., & Zhou, Y. (2022), IEEE JSTARS, 15, 1744–, https://doi.org/10.1109/JSTARS.2022.3146275 — authors, journal, year and DOI differ]]"),
    8: ("Ait Lahcen et al., 2026", "Ait Lahcen, M., Chehbouni, A., & Bouabid, R. O. (2026). A Landsat 8, XGBoost, and SHAP approach under semi-arid conditions: Unveiling the drivers of surface urban heat islands. In <i>Proceedings of the International Conference on Circuit, Systems and Communication (ICCSC)</i> (pp. 1–6). https://doi.org/10.1109/ICCSC64953.2026.11650453 [[CHECK: not found in a web search — verify in IEEE Xplore]]"),
    9: ("Elbzioui et al., 2025", "Elbzioui, S., Elyousfi, A., & El Amrani, N. (2025). Comparative performance of Random Forest and Support Vector Machine for land use and land cover mapping using Sentinel-2 imagery. In <i>Proceedings of the IEEE International Multi-Conference on Smart Systems and Green Process (IMC-SSGP)</i> (pp. 1–5). https://doi.org/10.1109/IMC-SSGP65148.2025.11474212 [[CHECK: not found in a web search — verify in IEEE Xplore]]"),
    10: ("Wang et al., 2024", "Wang, J., Liu, X., & Ge, Y. (2024). Estimation of all-sky high-resolution gross primary productivity using optical and environmental data. <i>IEEE Transactions on Geoscience and Remote Sensing, 62</i>, 1–14. https://doi.org/10.1109/TGRS.2024.3412060 [[CHECK: the closest published paper is Chen, J., & Zhang, Z. (2024), IEEE JSTARS, https://doi.org/10.1109/JSTARS.2024.3422795, with a different title and authors]]"),
    11: ("Zhang et al., 2021", "Zhang, H., Zhou, L., & Li, Q. (2021). Effects of satellite revisit rate and time-series smoothing on crop green-up detection precision. <i>IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing, 15</i>, 245–258. https://doi.org/10.1109/JSTARS.2021.3132011 [[CHECK: the published paper with this opening title is Myers et al. (2021), “Effects of satellite revisit rate and time-series smoothing method on throughout-season maize yield correlation accuracy”, IEEE JSTARS — authors and title differ]]"),
    12: ("Baret & Guyot, 1991", "Baret, G., & Guyot, F. (1991). TSAVI: A vegetation index which minimizes soil brightness. In <i>Proceedings of the IEEE International Geoscience and Remote Sensing Symposium (IGARSS)</i> (pp. 1355–1358). https://doi.org/10.1109/IGARSS.1991.576128 [[CHECK: the TSAVI paper is Baret, F., Guyot, G., & Major, D. (1989), “TSAVI: A vegetation index which minimizes soil brightness effects on LAI and APAR estimation”, IGARSS’89 — initials swapped, third author and year differ; confirm the DOI]]"),
    13: ("Wardana et al., 2023", "Wardana, R. S. K., Buono, A., & Sukoco, H. (2023). Prediction of oil palm conditions using deep learning based on visible atmospherically resistant index on unmanned aerial vehicle images. In <i>Proceedings of the International Conference on Computer Science and Computational Intelligence (ICCSCI)</i> (pp. 312–317). https://doi.org/10.1109/ICCSCI59871.2023.10396901 [[CHECK: not found in a web search — verify in IEEE Xplore]]"),
    14: ("Khank Shahabeddini et al., 2013", "Khank Shahabeddini, M., Abkar, A. A., & Alimohammadi, A. (2013). Evaluating the performance of Automated Water Extraction Index (AWEI) in suppressing shadows and mapping surface water. In <i>Proceedings of the IEEE International Geoscience and Remote Sensing Symposium (IGARSS)</i> (pp. 1222–1225). https://doi.org/10.1109/IGARSS.2013.6723011 [[CHECK: not found in a web search; the AWEI source paper is Feyisa, G. L., Meilby, H., Fensholt, R., & Proud, S. R. (2014), Remote Sensing of Environment, 140, 23–35]]"),
    15: ("Ginting et al., 2022", "Ginting, S. G. R. S. L., Trisasongko, B. H., & Panuju, D. R. (2022). Comparative assessment of spectral indices for chlorophyll estimation and physiological mapping. <i>IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing, 15</i>, 3105–3114. https://doi.org/10.1109/JSTARS.2022.3161104 [[CHECK: not found in a web search — verify in IEEE Xplore]]"),
}
CITED = set()


def cite(nums):
    """IEEE numbers -> APA parenthetical citation, authors in alphabetical order."""
    CITED.update(nums)
    labels = sorted((REFS[n][0] for n in nums), key=lambda s: s.lower())
    return "(" + "; ".join(labels) + ")"


def C(spec):
    """'2-5' / '2, 3' / '1' -> citation string."""
    nums = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            nums += range(int(a), int(b) + 1)
        else:
            nums.append(int(part))
    return cite(nums)


# ------------------------------------------------------------------ run / paragraph XML (LCZ formats)
def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def run(t, b=False, i=False, sz=None, sup=False, sub=False, hl=False):
    rp = ""
    if b: rp += "<w:b/><w:bCs/>"
    if i: rp += "<w:i/><w:iCs/>"
    if hl: rp += '<w:highlight w:val="yellow"/>'
    if sz: rp += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    if sup: rp += '<w:vertAlign w:val="superscript"/>'
    if sub: rp += '<w:vertAlign w:val="subscript"/>'
    return f'<w:r>{"<w:rPr>" + rp + "</w:rPr>" if rp else ""}<w:t xml:space="preserve">{esc(t)}</w:t></w:r>'


TOK = re.compile(r"(\[\[.*?\]\]|\*[^*]+\*|\^[^^]+\^|~[^~]+~|<i>.*?</i>)")


def runs(text, sz=None, b=False):
    out = []
    for part in TOK.split(text):
        if not part:
            continue
        if part.startswith("[["):
            out.append(run(part[2:-2], sz=sz, hl=True, b=b))
        elif part.startswith("<i>"):
            out.append(run(part[3:-4], i=True, sz=sz, b=b))
        elif part.startswith("*") and len(part) > 2:
            out.append(run(part[1:-1], i=True, sz=sz, b=b))
        elif part.startswith("^") and len(part) > 2:
            out.append(run(part[1:-1], sup=True, sz=sz, b=b))
        elif part.startswith("~") and len(part) > 2:
            out.append(run(part[1:-1], sub=True, sz=sz, b=b))
        else:
            out.append(run(part, sz=sz, b=b))
    return "".join(out)


BODY = []


def para(ppr, rxml):
    BODY.append(f"<w:p {NS}><w:pPr>{ppr}</w:pPr>{rxml}</w:p>")


def title(t): para('<w:spacing w:after="240"/><w:jc w:val="both"/>', run(t, b=True, sz=30))
def h1(t): para('<w:keepNext/><w:spacing w:before="280" w:after="120"/><w:jc w:val="both"/>', run(t, b=True, sz=24))
def h2(t): para('<w:keepNext/><w:spacing w:before="180" w:after="80"/><w:jc w:val="both"/>', run(t, b=True, i=True))
def txt(t): para('<w:spacing w:after="140" w:line="300" w:lineRule="auto"/><w:ind w:firstLine="360"/><w:jc w:val="both"/>', runs(t))
def txt_noind(t): para('<w:spacing w:after="140" w:line="300" w:lineRule="auto"/><w:jc w:val="both"/>', runs(t))


FIG = [0]
IMAGES = []


def figure(path, caption):
    FIG[0] += 1
    marker = f"@@IMG{FIG[0]}@@"
    IMAGES.append((marker, path))
    para('<w:keepNext/><w:spacing w:after="140"/><w:jc w:val="center"/>', run(marker))
    para('<w:spacing w:before="80" w:after="240"/><w:jc w:val="both"/>',
         run(f"Fig. {FIG[0]}. ", b=True, sz=20) + runs(caption, sz=20))


# ------------------------------------------------------------------ OMML helpers
CM = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
CTRL = f"<m:ctrlPr>{CM}</m:ctrlPr>"


def r(t, plain=False):
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    return f'<m:r>{sty}{CM}<m:t xml:space="preserve">{esc(t)}</m:t></m:r>'


def p(t): return r(t, True)                       # upright text (names, operators, numbers)
def sub(b, s): return f"<m:sSub><m:sSubPr>{CTRL}</m:sSubPr><m:e>{b}</m:e><m:sub>{s}</m:sub></m:sSub>"
def sup(b, s): return f"<m:sSup><m:sSupPr>{CTRL}</m:sSupPr><m:e>{b}</m:e><m:sup>{s}</m:sup></m:sSup>"
def subsup(b, s, t): return f"<m:sSubSup><m:sSubSupPr>{CTRL}</m:sSubSupPr><m:e>{b}</m:e><m:sub>{s}</m:sub><m:sup>{t}</m:sup></m:sSubSup>"
def frac(n, d): return f"<m:f><m:fPr>{CTRL}</m:fPr><m:num>{n}</m:num><m:den>{d}</m:den></m:f>"
def bar(e): return f'<m:bar><m:barPr><m:pos m:val="top"/>{CTRL}</m:barPr><m:e>{e}</m:e></m:bar>'
def sqrt(e): return f'<m:rad><m:radPr><m:degHide m:val="1"/>{CTRL}</m:radPr><m:deg/><m:e>{e}</m:e></m:rad>'
def paren(e, l="(", rr=")"): return f'<m:d><m:dPr><m:begChr m:val="{l}"/><m:endChr m:val="{rr}"/>{CTRL}</m:dPr><m:e>{e}</m:e></m:d>'


def nsum(e, lo=None, hi=None):
    lims = (f"<m:sub>{lo}</m:sub><m:sup>{hi}</m:sup>" if lo is not None
            else '<m:sub/><m:sup/>')
    hide = "" if lo is not None else '<m:subHide m:val="1"/><m:supHide m:val="1"/>'
    return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/>{hide}{CTRL}</m:naryPr>'
            f"{lims}<m:e>{e}</m:e></m:nary>")


EQN = [0]


def equation(omml, numbered=True, indent=2160):
    if numbered:
        EQN[0] += 1
        tail = f"<w:r><w:tab/><w:t>({EQN[0]})</w:t></w:r>"
    else:
        tail = ""
    para(f'<w:keepLines/><w:tabs><w:tab w:val="right" w:pos="9000"/></w:tabs><w:spacing w:before="80" w:after="120"/>'
         f'<w:ind w:left="{indent}"/><w:jc w:val="both"/>', f"<m:oMath>{omml}</m:oMath>{tail}")
    return EQN[0]


def name(t): return p(t)


def mean_sd(idx):
    """Eqs. for the spatial mean and standard deviation of an index's per-pixel values."""
    xi = sub(name(idx), p("mean") + r("i"))
    s = nsum(xi, r("i") + p("=1"), r("n"))
    equation(bar(name(idx)) + p("=") + frac(s, r("n")), indent=2880)
    dev = sup(paren(xi + p("−") + bar(name(idx))), p("2"))
    equation(sub(name(idx), r("σ")) + p("=") + sqrt(frac(nsum(dev, r("i") + p("=1"), r("n")), r("n"))), indent=2880)


# =================================================================== CONTENT
title("Advanced Multi-Spectral Biophysical Index Analysis for Cross-Sensor Landsat TM/ETM+/OLI-TIRS "
      "Monitoring of Urban-Environmental Landscape Transformation")
para('<w:spacing w:after="60"/><w:jc w:val="both"/>',
     run("Bikash Das") + '<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteReference w:id="1"/></w:r>'
     + run("*, Janki Prasad") + '<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteReference w:id="2"/></w:r>'
     + run(", Mukul Maravi") + '<w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteReference w:id="3"/></w:r>')
para('<w:spacing w:after="60"/><w:jc w:val="both"/>', run(
    "Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, "
    "Madhya Pradesh, India", i=True, sz=20))
para('<w:spacing w:after="240"/><w:jc w:val="both"/>', run("*Corresponding author: ressch.bikash.das@igntu.ac.in ", sz=20)
     + run("[confirm the corresponding author and the ‘ressch.’ spelling of the e-mail]", sz=20, hl=True))

para('<w:spacing w:after="80"/><w:jc w:val="both"/>', run("Abstract", b=True))
para('<w:spacing w:after="140" w:line="276" w:lineRule="auto"/><w:jc w:val="both"/>', runs(
    "Rapid urban-industrial expansion across South and Southeast Asia is intensifying land-surface heterogeneity, "
    "necessitating remote-sensing frameworks capable of resolving coupled responses among built-up, vegetation, soil, "
    "and water. Existing studies frequently rely on individual conventional indices, limiting multidimensional "
    "characterization of complex urban-industrial environments. This study develops a cross-sensor Landsat multi-index "
    "framework to characterize spatiotemporal environmental dynamics in Haldia, a rapidly transforming port-industrial "
    "region of eastern India. Landsat-5 TM (1991, 2011), Landsat-7 ETM+ (2001), and Landsat-8 OLI/TIRS (2021) "
    "Collection-2 Level-2 data were harmonized using sensor-specific spectral correspondence, quality masking, common "
    "projection, and spatial alignment. Spectral biophysical indices, ABEI, VHI, AWEI, BSI, GCI, TSAVI, and VARI, were "
    "derived and evaluated using spatial statistics, pixel-wise Pearson correlation, temporal trajectories, standardized "
    "responses, and trajectory-similarity analysis. Results demonstrate increasing spatial differentiation of "
    "anthropogenic and environmental components: ABEI maximum increased from 0.34 to 0.39, while BSI maximum increased "
    "from 0.31 to 0.50. Mean VHI ranged from 44.19% to 48.53%, while GCI mean increased from 0.75 to 0.99. ABEI-VHI "
    "correlation strengthened from *r* = −0.807 to −0.833, whereas ABEI-VARI changed from −0.226 to −0.529. A "
    "persistently negative AWEI (−0.77 to −0.64) further captures the enduring aquatic component. The integrated "
    "framework provides multidimensional environmental evidence supporting sustainability-oriented urban-industrial "
    "monitoring and geospatial decision-making for sustainable planning."))
para('<w:spacing w:after="240"/><w:jc w:val="both"/>', run("Keywords: ", b=True) + run(
    "Urban-environmental monitoring; Multi-index remote sensing; Landsat; Environmental heterogeneity; Visible "
    "atmospherically resistant; Sustainable urban planning"))

# ---- 1. Introduction
h1("1. Introduction")
txt("Urban and industrial expansion is progressively modifying the spectral, biophysical, and spatial characteristics "
    "of terrestrial surfaces, particularly across rapidly transforming regions of South and Southeast Asia. The "
    "expansion of impervious infrastructure is often accompanied by changes in vegetation, agricultural land, exposed "
    "soil, and surface-water systems, resulting in complex and spatially heterogeneous land-surface conditions. "
    "Characterizing these transformations requires spatially explicit, temporally consistent, and spectrally "
    "informative observations. Satellite remote sensing provides such capability through repetitive, synoptic, "
    "multispectral measurements, while the multi-decadal Landsat archive offers an important basis for monitoring "
    f"long-term environmental dynamics across successive stages of urban development {C('1')}.")
txt("Spectral indices provide an efficient means of transforming multispectral observations into interpretable "
    "indicators of specific surface properties. Conventional indices such as the Normalized Difference Vegetation Index "
    "(NDVI), Normalized Difference Built-up Index (NDBI), and Normalized Difference Water Index (NDWI) have been "
    "extensively applied to vegetation, built-up, and water mapping, respectively. However, heterogeneous "
    "urban-industrial environments contain closely interspersed industrial and residential surfaces, vegetation, "
    "cropland, exposed soil, and water, whose spectral responses cannot be adequately represented through a single "
    "environmental dimension. Therefore, rather than considering conventional indices inadequate, this study adopts "
    "complementary application-specific indices to increase the dimensionality of remote-sensing-based environmental "
    "characterization. The framework incorporates the Automatic Built-up Extraction Index (ABEI), Vegetation Health "
    "Index (VHI), Automatic Water Extraction Index (AWEI), Bare Soil Index (BSI), Green Chlorophyll Index (GCI), "
    "Transformed Soil Adjusted Vegetation Index (TSAVI), and Visible Atmospherically Resistant Index (VARI), "
    "representing distinct built-up impervious surface, chlorophyll, water, soil, and spectral vegetation "
    f"characteristics {C('2-5')}.")
txt("Despite extensive applications of individual indices, their coordinated use within a consistent cross-sensor "
    "framework for long-term urban-industrial environmental characterization remains comparatively limited. In "
    "particular, multi-temporal Landsat analysis requires appropriate spectral-band correspondence and preprocessing "
    "across different sensor generations to ensure meaningful temporal comparison. Moreover, deriving multiple indices "
    "alone does not establish how their spatial patterns and temporal trajectories collectively describe environmental "
    "transformation. A technically integrated framework is therefore required to examine the complementary information "
    "content of multiple indices through spatial statistics, inter-index relationships, and temporal trajectory "
    f"analysis {C('2, 3')}.")
txt("Accordingly, this study develops and demonstrates a cross-sensor, Landsat-based, multi-index remote sensing "
    "framework for characterizing the spatiotemporal dynamics of heterogeneous urban-industrial environments. Landsat-5 "
    "TM observations from 1991 and 2011, Landsat-7 ETM+ from 2001, and Landsat-8 OLI/TIRS from 2021 are processed using "
    "sensor-appropriate spectral bands and a common spatial framework. All indices are derived using raster-based "
    "geospatial processing, followed by minimum, maximum, mean, and standard deviation (S.D.) analyses to quantify "
    "spatial variability. Pixel-wise spatial correlation is then used to examine associations among environmental "
    "dimensions, while temporal trajectories, standardized trajectories, and trajectory-similarity analysis are "
    f"employed to identify coherent and contrasting temporal responses {C('5, 6')}.")
txt("The principal contribution is the integration of established application-specific indices into a reproducible "
    "spatiotemporal analytical framework, without introducing new spectral indices. By jointly representing multiple "
    "environmental dimensions and their spatial and temporal relationships, the approach extends conventional "
    "single-indicator assessment toward multidimensional remote-sensing-based monitoring of complex urban-industrial "
    "landscapes. The framework provides a technically reproducible basis for environmental monitoring, geospatial "
    "assessment, and sustainability-oriented urban analysis, directly aligning with advanced remote sensing and "
    "geospatial data analytics applications.")

# ---- 2. Materials and methods
h1("2. Materials and methods")
h2("2.1. Study area")
txt("The study focuses on the Haldia urban-industrial region, a major port- and petrochemical-based industrial complex "
    "in eastern India, extending from 22°01′00″ to 22°08′43″ North and 88°01′21″ to 88°11′43″ East. The region is "
    "situated at the confluence of the Haldi and Hooghly rivers, close to the northern Bay of Bengal, and has "
    "experienced sustained industrial and urban expansion owing to its strategic coastal and port location. Major "
    "industrial facilities, including Indian Oil Corporation, HPL, Tata Chemicals, MCC PTA, and the Haldia Dock "
    "Complex, form a concentrated industrial landscape interspersed with residential areas, transportation "
    "infrastructure, agricultural land, patches of vegetation, exposed surfaces, and riverine environments. This "
    "pronounced land-surface heterogeneity produces substantial spectral mixing at medium spatial resolution, making "
    "Haldia a suitable representative urban-industrial test environment for evaluating a multi-index Landsat framework "
    f"for multidimensional environmental characterization and long-term remote-sensing-based monitoring {C('4')}.")
h2("2.2. Remotely sensed spectral datasets")
txt("Multi-sensor and multi-temporal Landsat-5 TM, 2% cloud coverage, station identifier ISP and BKT, sensor mode "
    "spectral angle mapping (SAM) and BUMPER, spectral range 0.4–2.5 μm, spatial resolution 30 m, with L2-TM-L2SP data "
    "type, 185 km swath, and 138/45 path/row, satellite images used for 1991 and 2011 respectively, Landsat-7 ETM+, "
    "0% cloud coverage, station identifier SGS, spectral range 0.4–2.5 μm, spatial resolution 15 m, with ETM-L2SP "
    "data type, image used for 2001, and Landsat-8 OLI/TIRS, 2.07% cloud coverage, and station identifier LGN, "
    "spectral range 0.4–2.5 μm, spatial resolution 30 m, with OLI-TIRS-L2SP data type image used for 2021, acquired "
    f"from the US Geological Survey (USGS) earth explorer (earthexplorer.usgs.gov) {C('4')}. "
    "[[CHECK: 15 m is the ETM+ panchromatic band; the ETM+ reflectance bands used for the indices are 30 m]]")
h2("2.3. Landsat spectral bands preprocessing")
txt("Collection-2 Level-2 surface reflectance products are atmospherically corrected. Required bands were selected "
    "based on their spectral correspondence across sensors, spatially subset to the study area, and masked for clouds, "
    "cloud shadows, and invalid pixels using Landsat quality-assessment information. All datasets were standardized to "
    "WGS 1984 UTM Zone 45N with a common spatial extent, pixel size, and grid alignment. Since the 2001 ETM+ "
    "acquisition predates the Landsat-7 Scan Line Corrector failure, no SLC-gap correction was required. Surface "
    "reflectance was converted to physical reflectance using the product-provided scale factor (Eq. 1).")
equation(sub(r("ρ"), r("λ")) + p("=") + subsup(r("ρ"), r("λ"), p("DN")) + p("×") + sub(r("M"), r("ρ"))
         + p("+") + sub(r("A"), r("ρ")))
txt_noind("where *ρ*~λ~ is surface reflectance, *M*~ρ~ is the multiplicative reflectance scale factor, and *A*~ρ~ is "
          "the additive offset. The harmonized spectral bands were subsequently used for all multi-index calculations.")
h2("2.4. Multi-spectral biophysical indices derivation")
txt("ABEI applied to enhance built-up and impervious surfaces by exploiting their distinctive spectral response "
    "relative to vegetation and other land-cover components. It provides an indicator of the spatial intensity and "
    "expansion of urban-industrial surfaces, calculated as the ABEI formulation (Eq. 2) for Landsat 5-7 and (Eq. 3) for "
    "Landsat 8-9, along with mean and S.D., extracted from (Eq. 4) and (Eq. 5) with the help of the spectral bands "
    f"coefficient {C('1, 2')}.")


def B(k): return sub(r("B"), p(str(k)))


equation(name("ABEI") + p("=0.312") + B(1) + p("+0.513") + B(2) + p("−0.086") + B(3) + p("−0.441") + B(4)
         + p("+0.052") + B(5) + p("+0.198") + B(7), indent=720)
equation(name("ABEI") + p("=0.312") + B(2) + p("+0.513") + B(3) + p("−0.086") + B(4) + p("−0.441") + B(5)
         + p("+0.052") + B(6) + p("+0.198") + B(7), indent=720)
mean_sd("ABEI")
txt("VHI integrates vegetation greenness and thermal conditions to represent vegetation stress/health rather than "
    "vegetation abundance alone derived from the vegetation Condition Index (VCI) and Temperature Condition Index "
    "(TCI), along with the conventional equal-weight VHI formulation (Eq. 6), associated mean (Eq. 7), and S.D. "
    "(Eq. 8) were extracted.")
equation(name("VHI") + p("=") + paren(p("0.5×VCI")) + p("+") + paren(p("0.5×TCI")))
mean_sd("VHI")
txt_noind("where")
equation(name("VCI") + p("=") + frac(p("NDVI−") + sub(p("NDVI"), p("min")),
                                    sub(p("NDVI"), p("max")) + p("−") + sub(p("NDVI"), p("min"))) + p("×100;")
         + p(" ") + name("TCI") + p("=100×") + frac(sub(p("LST"), p("max")) + p("−LST"),
                                                         sub(p("LST"), p("max")) + p("−") + sub(p("LST"), p("min"))),
         numbered=False, indent=1440)
txt_noind("VHI provides an integrated indicator of vegetation condition under changing surface thermal environments "
          f"{C('3, 5')}.")
txt("AWEI was used to enhance surface-water responses while suppressing confusion from built-up and dark non-water "
    "surfaces. It enables characterization of the spatial persistence and transformation of water-related surface "
    "environments. The non-shadow formulated as (Eq. 9), (Eq. 10), and (Eq. 11) with the help of the spectral bands "
    f"coefficient {C('6, 7')}.")
equation(name("AWEI") + p("=4") + paren(p("Green−SWIR")) + p("−") + paren(p("0.25NIR+2.75SWIR2")), indent=1440)
mean_sd("AWEI")
txt("BSI represents exposed and sparsely vegetated surfaces, which are particularly relevant to construction zones, "
    "industrial land conversion, and exposed soil within urban-industrial landscapes (Eq. 12), (Eq. 13), and "
    f"(Eq. 14) {C('8, 9')}.")
equation(name("BSI") + p("=") + frac(paren(p("SWIR+Red")) + p("−") + paren(p("NIR+Blue")),
                                    paren(p("SWIR+Red")) + p("+") + paren(p("NIR+Blue"))))
mean_sd("BSI")
txt("GCI provides sensitivity to chlorophyll-related vegetation conditions and complements structural vegetation "
    "indicators. Its spatial distribution provides information on vegetation biochemical condition and intensity "
    f"(Eq. 15), (Eq. 16), and (Eq. 17) {C('9-10')}.")
equation(name("GCI") + p("=") + frac(p("NIR"), p("Green")) + p("−1"), indent=2880)
mean_sd("GCI")
txt("TSAVI minimizes soil-background effects and is therefore useful for heterogeneous landscapes containing sparse "
    f"vegetation and exposed soil, as shown in (Eq. 18), (Eq. 19), and (Eq. 20) {C('12')}.")
equation(name("TSAVI") + p("=") + frac(r("s") + paren(p("NIR−") + r("s") + p("×Red−") + r("a")),
                                      r("a") + p("×NIR+Red−") + r("a") + p("×") + r("s") + p("+") + r("X")
                                      + paren(p("1+") + sup(r("s"), p("2")))))
mean_sd("TSAVI")
txt_noind("where *a* and *b* are the slope and intercept of the soil line, respectively, and *X* is the "
          "soil-adjustment parameter. [[CHECK: Eq. 18 uses s and a, but the text defines a and b; in "
          "the standard TSAVI, s is the soil-line slope, a the intercept and X = 0.08]]")
txt("VARI exploits visible-band relationships to emphasize vegetation while reducing sensitivity to atmospheric "
    f"effects (Eq. 21), (Eq. 22), and (Eq. 23) {C('13')}.")
equation(name("VARI") + p("=") + frac(p("Green−Red"), p("Green+Red−Blue")))
mean_sd("VARI")
h2("2.5. Cross-index spatiotemporal analytical approaches")
txt("All valid pixels were statistically characterized using the minimum, maximum, mean, and SD, which quantify the "
    "observed range, central tendency, and spatial heterogeneity of each environmental indicator. The cross-index "
    "consistency and spatial heterogeneity were assessed using the coefficient of variation (CV). The spatial "
    "inter-index, associated with the pixel-wise Pearson correlation, was calculated for every pair of indices "
    "(Eq. 24).")
xi, yi = sub(r("x"), r("i")), sub(r("y"), r("i"))
dx, dy = paren(xi + p("−") + bar(r("x"))), paren(yi + p("−") + bar(r("y")))
lim = (r("i") + p("=1"), r("n"))
equation(r("r") + p("=") + frac(nsum(dx + dy, *lim),
                                sqrt(nsum(sup(dx, p("2")), *lim) + nsum(sup(dy, p("2")), *lim))))
txt_noind("Positive and negative coefficients indicate spatial co-variation and contrasting spatial distributions, "
          "respectively; the correlations were interpreted as associations rather than causal relationships. The "
          "four-year temporal trajectory analysis for each index. [[CHECK: incomplete sentence in the original]] The "
          "directional similarity between two standardized trajectories, *Z*~X~ and *Z*~Y~, was then quantified using "
          "cosine similarity (Eq. 25).")
equation(p("CosSim") + p("=") + frac(sub(r("Z"), r("X")) + p("·") + sub(r("Z"), r("Y")),
                                     paren(sub(r("Z"), r("X")), "‖", "‖") + paren(sub(r("Z"), r("Y")), "‖", "‖")))
txt_noind("Values approaching +1 indicate similar temporal direction, values approaching −1 indicate opposing "
          "trajectories, and values near zero indicate weak directional similarity. Because only four temporal "
          "observations are available, this analysis is treated as descriptive trajectory analysis rather than "
          "inferential temporal prediction.")

# ---- 3. Results and discussion
h1("3. Results and discussion")
txt("The multi-spectral indices analysis indicates that Haldia’s urban-industrial transformation is characterized by "
    "spatial differentiation among anthropogenic, vegetated, exposed-soil, and aquatic surfaces, rather than a uniform "
    "land-surface transition. ABEI decreased in mean response from 0.03 (1991) to 0.01 (2021), while its maximum "
    "increased from 0.34 to 0.39, indicating concentration of stronger built-up spectral responses within specific "
    "locations rather than spatially uniform intensification. BSI showed a similar pattern: its mean changed from 0.02 "
    "to 0.01, whereas the maximum increased from 0.31 to 0.50. The contrasting mean–maximum behavior suggests "
    "increasingly localized exposed and anthropogenically disturbed surfaces, consistent with Haldia’s industrial "
    "plots, construction areas, infrastructure, and sparsely vegetated land.")
txt("Vegetation-related indices provide evidence of corresponding environmental differentiation. VHI remained within "
    "a moderate-to-high condition range, with mean values of 44.51%, 45.96%, 44.19%, and 48.53% for 1991, 2001, 2011, "
    "and 2021, respectively. The increase in VHI standard deviation from 8.74% to 10.96% indicates greater spatial "
    "variability in vegetation condition by 2021, rather than a uniform vegetation response. This is consistent with "
    "Haldia’s heterogeneous arrangement of agricultural land, managed green spaces, residential vegetation, industrial "
    "premises, and disturbed surfaces. GCI further identified a shift in vegetation spectral characteristics, with the "
    "mean increasing from 0.75 to 0.99 and the SD from 0.31 to 0.52, indicating stronger chlorophyll-related responses "
    "in some areas but greater spatial differentiation overall. TSAVI decreased in mean from 0.10 to 0.08, while SD "
    "increased from 0.09 to 0.14, suggesting stronger spatial contrasts in vegetation response after accounting for "
    "soil-background effects. VARI similarly increased in maximum response from 0.30 to 0.43, while its mean shifted "
    "from −0.01 to approximately 0.00, reinforcing the increasing separation between vegetated and non-vegetated "
    f"surfaces {C('10-14')}.")
txt("AWEI retained predominantly negative mean responses, ranging from −0.77 to −0.64, demonstrating the persistent "
    "spectral contribution of water surfaces. This is particularly relevant to Haldia because the Hooghly-Haldi river "
    "system and associated water bodies form a permanent environmental component within the urban-industrial mosaic. "
    "Thus, AWEI provides a complementary aquatic dimension against which anthropogenic and terrestrial transformations "
    "can be interpreted (Fig. 1).")
figure(ROOT / "figures" / "Fig1.png", "Spatiotemporal variation of spectral biophysical parameters. "
       "[[CHECK: the TSAVI row is ordered 1991, 2001, 2021, 2011, and the 2021 GCI legend reads ‘CGI’]]")
txt("The spatial correlations demonstrate that the indices are not simply reproducing the same land-surface signal. "
    "The strongest relationship is between ABEI and VHI, with Pearson's *r* changing from −0.807 in 1991 to −0.833 in "
    "2021 (*p* < 0.001). The persistently strong negative association indicates a pronounced spatial separation between "
    "high built-up spectral responses and favorable vegetation health responses. In the context of Haldia, this is "
    "consistent with the spatial organization of impervious industrial/residential infrastructure and vegetated or "
    "less-developed zones.")
txt("The strengthening of this relationship suggests increasing spatial differentiation between anthropogenically "
    "dominated and vegetation-supported portions of the landscape. ABEI also exhibited a negative association with "
    "AWEI, although weaker than with VHI, changing from −0.351 to −0.232. This relationship indicates partial spatial "
    "separation between built-up and water-dominated surfaces. Its weakening toward 2021 may reflect increasing "
    "complexity along developed waterfronts, port-industrial interfaces, drainage corridors, and mixed land-cover "
    "boundaries rather than a simple loss of water influence. Thus, AWEI helps identify the land-water interface within "
    "the expanding urban-industrial mosaic.")
txt("The ABEI–VARI relationship strengthened substantially, from −0.226 to −0.529, indicating increasing spatial "
    "opposition between the responses of built-up and visible vegetation. This is consistent with increasing spatial "
    "differentiation between anthropogenic surfaces and vegetated patches. Conversely, the ABEI–BSI correlation "
    "increased from 0.249 to 0.322, indicating that high built-up responses increasingly co-occurred with exposed or "
    "sparsely vegetated surfaces. Together, these relationships suggest a transition toward a more spatially "
    "differentiated anthropogenic landscape in which developed surfaces, exposed ground, and vegetation occupy "
    "increasingly distinct spatial domains. The relationship between ABEI and TSAVI remained negative but relatively "
    "weak, changing from −0.145 to −0.251. This weaker coupling than that of VHI and VARI is scientifically meaningful. "
    "ABEI-VARI strengthened from −0.226 to −0.529 (*R*^2^ = 0.051–0.280, *p* < 0.001). [[CHECK: this repeats the "
    "ABEI–VARI result given at the start of the paragraph and interrupts the TSAVI explanation]] Soil-adjusted "
    "vegetation behavior is influenced not only by urbanization but also by soil background and vegetation–soil "
    "interactions. Similarly, ABEI-GCI remained negative (−0.170 in 1991; −0.279 in 2021), suggesting that "
    "chlorophyll-rich vegetation is increasingly spatially differentiated from high built-up responses. These "
    "relationships collectively indicate that the indices provide complementary environmental dimensions rather than "
    f"redundant representations (Fig. 2) {C('12-15')}.")
figure(ROOT / "figures" / "Fig2.png", "Deep inter-relationship among those spectral biophysical parameters: Dynamical "
       "state space paths; Non-linear correlation; Dynamic conditional correlation; Multi-layer complex "
       "inter-relationship analysis. [[CHECK: these four analyses (UMAP, copula, cross-wavelet, mutual-information "
       "network) are not described in the Methods, and the panels contain inconsistent labels (e.g., years ‘2991’ and "
       "‘1907’, VARI listed twice); see the author notes]]")
txt("Taken together, the multi-index evidence indicates that Haldia's environmental transformation is characterized "
    "less by a uniform land-surface transition and more by increasing spatial differentiation among anthropogenic, "
    "vegetated, exposed-soil, and aquatic environments. The key analytical result is therefore the convergence of "
    "independent spectral dimensions: ABEI identifies anthropogenic concentration; BSI captures exposed surfaces "
    "associated with development and disturbance; VHI characterizes vegetation condition; GCI resolves "
    "chlorophyll-related vegetation vigor; TSAVI isolates vegetation response while reducing soil-background influence; "
    "VARI strengthens visible-spectrum vegetation discrimination; and AWEI delineates the persistent aquatic component "
    "(Fig. 3).")
figure(ROOT / "figures" / "Fig3.png", "Linear regression analysis (Scatter plot) among those biophysical indices by the "
       "least square methods with the best fit line.")
txt("The contrasting temporal responses of these indices demonstrate why a single-index approach would provide an "
    "incomplete representation of Haldia's urban-industrial environment. In particular, the coexistence of increasing "
    "upper-end ABEI/BSI responses, stronger ABEI-vegetation contrasts, greater GCI/TSAVI spatial dispersion, and "
    "persistent AWEI signatures indicates a heterogeneous environmental restructuring rather than a simple "
    "urban-versus-nonurban conversion. This spatial complexity is expected in Haldia because industrial development, "
    "port activities, planned settlements, agricultural land, green spaces, exposed surfaces, and riverine systems are "
    "spatially interwoven. The proposed multi-index framework consequently translates multispectral observations into "
    "a multidimensional representation of the urban-industrial system, providing a more informative basis for "
    "remote-sensing-based environmental monitoring and sustainability-oriented assessment than isolated index "
    f"trajectories {C('11-15')}.")

# ---- 4. Conclusion
h1("4. Conclusion")
txt("This study demonstrates the utility of an integrated cross-sensor Landsat multi-index framework for "
    "characterizing the heterogeneous environmental dynamics of an urban-industrial landscape. By combining ABEI, VHI, "
    "AWEI, BSI, GCI, TSAVI, and VARI, the analysis captured complementary dimensions of anthropogenic development, "
    "vegetation condition, chlorophyll response, exposed surfaces, soil–vegetation interactions, and aquatic "
    "environments that cannot be adequately represented by a single spectral indicator. The temporal statistics and "
    "spatial associations revealed increasing differentiation among these environmental components across Haldia, "
    "with localized strengthening of built-up and exposed-surface responses and increasing spatial contrasts with "
    "vegetation. The strong negative ABEI-VHI and ABEI-VARI relationships further demonstrate the spatial separation "
    "between anthropogenic and vegetated environments, while persistent AWEI responses confirm the continuing "
    "influence of the riverine system. The principal contribution is a reproducible analytical framework that "
    "integrates established spectral indices with spatial and temporal analysis rather than proposing another "
    "standalone index. This approach provides a scalable basis for multidimensional remote-sensing-based environmental "
    "monitoring of complex urban-industrial regions. Future extensions incorporating higher-resolution observations "
    "and field-based instrumental surveys can further strengthen operational monitoring and support evidence-based, "
    "sustainability-oriented urban-industrial planning.")

# ---- back matter (LCZ headings)
h1("Acknowledgments")
txt("The authors would like to thank the Chairman and CEO of HMC and the Planning and Development Department of the "
    "HDA for providing the study area datasets, and also thank the GIS Lab of the Department of Geography, Faculty of "
    "Earth Science, IGNTU, India. The authors also thank the USGS and the Survey of India (SOI) for their freely "
    "available satellite images and datasets. The authors would also like to express sincere gratitude to the entire "
    "editorial board and reviewers for their insightful comments and suggestions, which have significantly improved "
    "the manuscript.")
h1("References")
assert CITED == set(REFS), f"uncited: {set(REFS) - CITED}"
for n in sorted(REFS, key=lambda k: REFS[k][1].lower()):
    para('<w:spacing w:after="100"/><w:ind w:left="720" w:hanging="720"/><w:jc w:val="both"/>', runs(REFS[n][1], sz=20))

# =================================================================== ASSEMBLE into the LCZ document
doc = Document(str(STYLE))
body = doc.element.body
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
sectPr = body.find(W + "sectPr")
for el in list(body):
    if el is not sectPr:
        body.remove(el)
for x in BODY:
    sectPr.addprevious(parse_xml(x))

# images (sized to the text width, true aspect ratio)
for marker, path in IMAGES:
    para_el = next(pp for pp in doc.paragraphs if pp.text == marker)
    for rr in para_el.runs:
        rr._r.getparent().remove(rr._r)
    iw, ih = Image.open(path).size
    width = Emu(int(TEXT_W / 1440 * 914400))
    height = Emu(int(width * ih / iw))
    max_h = Emu(int(8.6 * 914400))           # keep tall Figure 1 + caption on one page
    if height > max_h:
        width, height = Emu(int(width * max_h / height)), max_h
    para_el.add_run().add_picture(str(path), width=width, height=height)

# drop the LCZ paper's own images (no longer referenced)
xml = body.xml
for rid, rel in list(doc.part.rels.items()):
    if rel.reltype.endswith("/image") and f'"{rid}"' not in xml:
        doc.part.drop_rel(rid)

# footnotes: author details in the LCZ footnote format
FN = {1: "Bikash Das (IEEE Member): Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal "
         "University, Amarkantak, India; ORCID: https://orcid.org/0009-0004-8767-7643; ressch.bikash.das@igntu.ac.in",
      2: "Janki Prasad: Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, "
         "Amarkantak, India; ORCID: https://orcid.org/0009-0003-8682-4405; janki.prasad@igntu.ac.in",
      3: "Mukul Maravi: Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, "
         "Amarkantak, India; ORCID: https://orcid.org/0009-0004-4960-9666; research.mukul.maravi@igntu.ac.in"}
fpart = next(rel.target_part for rel in doc.part.rels.values() if rel.reltype.endswith("/footnotes"))
fx = fpart.blob.decode("utf8")
for k, t in FN.items():
    new = (f'<w:footnote w:id="{k}"><w:p><w:r><w:rPr><w:rStyle w:val="FootnoteReference"/></w:rPr><w:footnoteRef/></w:r>'
           f'<w:r><w:rPr><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr><w:t xml:space="preserve">{esc(t)}</w:t></w:r></w:p></w:footnote>')
    fx, nsub = re.subn(rf'<w:footnote w:id="{k}">.*?</w:footnote>', new, fx, flags=re.S)
    assert nsub == 1
if hasattr(fpart, "_element"):
    fpart._element = parse_xml(fx.encode("utf8"))
else:
    fpart._blob = fx.encode("utf8")

cp = doc.core_properties
cp.title = "Advanced Multi-Spectral Biophysical Index Analysis for Cross-Sensor Landsat Monitoring (Haldia)"
cp.author = "Bikash Das; Janki Prasad; Mukul Maravi"
cp.last_modified_by = "Bikash Das"
cp.comments = cp.subject = cp.keywords = ""
doc.save(str(OUT))
print("saved", OUT.name, "| equations", EQN[0], "| figures", FIG[0], "| refs", len(REFS))
