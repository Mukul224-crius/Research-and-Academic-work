"""Apply the verified corrections to the author-edited Eng. Proc. manuscript, keeping all of the author's own edits.

Usage: python3 fix_user_manuscript.py <author_edited.docx> <output.docx>

Corrections (see verification/Verification_Report_GWPZ_EngProc.docx):
 - in-text citation numbers re-aligned with the reference list; Saaty (1980), the CGWB Bhopal aquifer plan and the
   SRTM paper restored because the text cites them for specific facts; CHIRPS, GEE and UWIS references re-cited;
 - Table 3 longitudes restored to five decimals (they had been truncated, not rounded);
 - Table 5 zones 4-5 mean 3.135 m reported as 3.14 m (same rounding rule as 2.805 -> 2.81);
 - body paragraph in Section 3.2 had the heading-2 style; Table 5 caption had body style and split a sentence;
 - Table 3 footer moved directly under Table 3; floating Table 5 made inline after its caption;
 - smaller text fixes, Supplementary Materials and Data Availability statements, metadata scrub.
"""
import copy
import os
import re
import sys
import zipfile
from datetime import datetime, timezone

from docx import Document
from docx.oxml.ns import qn

SRC, OUT = sys.argv[1], sys.argv[2]
doc = Document(SRC)
P = doc.paragraphs
W = qn


def replace(p, old, new, count=1):
    """Replace text inside a paragraph even when it spans several runs (text goes to the first run touched)."""
    for _ in range(count):
        runs = p.runs
        full = "".join(r.text for r in runs)
        i = full.find(old)
        assert i >= 0, (old, full[:120])
        j = i + len(old)
        pos = 0
        first = True
        for r in runs:
            a, b = pos, pos + len(r.text)
            pos = b
            if b <= i or a >= j:
                continue
            s, e = max(i, a) - a, min(j, b) - a
            if first:
                r.text = r.text[:s] + new + r.text[e:]
                first = False
            else:
                r.text = r.text[:s] + r.text[e:]


def para_by_start(start):
    hits = [p for p in doc.paragraphs if p.text.startswith(start)]
    assert len(hits) == 1, (start, len(hits))
    return hits[0]


# ---------------------------------------------------------------- citations
intro3 = para_by_start("Groundwater potential zone (GWPZ) mapping")
replace(intro3, "[10–16]", "[10–15]")
replace(intro3, "[17]", "[16]")
intro4 = para_by_start("Bhopal, the capital of Madhya Pradesh")
replace(intro4, "[19]", "[18]")
replace(intro4, "[18]", "[17]")
s21 = para_by_start("The study area is the urban area")
replace(s21, "[18]", "[17]")
replace(s21, "Hill-shade", "Hillshade")
data = para_by_start("The input data and their sources")
replace(data, "India-WRIS [20].", "India-WRIS [19].")
replace(data, "daily rainfall (", "daily rainfall [21] (")
replace(data, "(GEE).", "(GEE) [22].")
replace(data, "Bhuvan geoportal for", "Bhuvan geoportal [23] for")
disc1 = para_by_start("The weighting gives most influence")
replace(disc1, "[10,11,14,17]", "[10,11,13,16]")
disc2 = para_by_start("The comparison with observed water levels")
replace(disc2, "[18]", "[17]")
replace(disc2, " (Supplementary file)", "")

# reference list: restore the three references the text depends on, in order of first citation
refs = [p for p in doc.paragraphs if p.style.style_id == "MDPI81references"]
assert len(refs) == 20


def new_ref_after(anchor, text):
    el = copy.deepcopy(anchor._p)
    for r in el.findall(W("w:r"))[1:]:
        el.remove(r)
    for h in el.findall(W("w:hyperlink")):
        el.remove(h)
    el.find(W("w:r")).find(W("w:t")).text = text
    anchor._p.addnext(el)


def ref_starting(s):
    return next(p for p in refs if p.text.startswith(s))


new_ref_after(ref_starting("Díaz-Alcaide"),
              "Saaty, T.L. The Analytic Hierarchy Process: Planning, Priority Setting, Resource Allocation; "
              "McGraw-Hill: New York, NY, USA, 1980.")
new_ref_after(ref_starting("Dwivedi"),
              "Central Ground Water Board (CGWB). National Aquifer Mapping and Management Plan of Bhopal Urban "
              "Agglomerate; CGWB North Central Region: Bhopal, India, 2024. Available online: "
              "https://www.cgwb.gov.in/cgwbpnm/publication-detail/1660 (accessed on 16 December 2026).")
new_ref_after(ref_starting("India-WRIS"),
              "Farr, T.G.; Rosen, P.A.; Caro, E.; Crippen, R.; Duren, R.; Hensley, S.; Kobrick, M.; Paller, M.; "
              "Rodriguez, E.; Roth, L.; et al. The Shuttle Radar Topography Mission. Rev. Geophys. 2007, 45, RG2004. "
              "https://doi.org/10.1029/2005RG000183")
refs = [p for p in doc.paragraphs if p.style.style_id == "MDPI81references"]
assert len(refs) == 23
order = ["United Nations", "Gleeson", "Jasechko", "Lerner", "Rodell", "Dangar", "Central Ground Water Board (CGWB). "
         "National Compilation", "Díaz-Alcaide", "Saaty", "Machiwal", "Kumar", "Arulbalaji", "Doke", "Ghosh",
         "Jhariya", "Dwivedi", "Central Ground Water Board (CGWB). National Aquifer", "Mishra", "India-WRIS", "Farr",
         "Funk", "Gorelick", "National Remote Sensing Centre"]
for p, start in zip(refs, order):
    assert p.text.startswith(start), (p.text[:40], start)

# ---------------------------------------------------------------- tables
t3 = next(t for t in doc.tables if t.rows[0].cells[0].text == "ID")
full_lon = {"L01": "77.46806", "L02": "77.34667", "L03": "77.42333", "L04": "77.43667", "L05": "77.48333",
            "L06": "77.35167", "L07": "77.40417", "L08": "77.475", "L09": "77.40667", "L10": "77.39833",
            "L11": "77.43333", "L12": "77.37639", "L13": "77.40444", "L14": "77.37556", "L15": "77.46889"}
for row in t3.rows[1:]:
    cell = row.cells[3]
    old = cell.text
    new = full_lon[row.cells[0].text]
    if old != new:
        replace(cell.paragraphs[0], old, new)
t5 = next(t for t in doc.tables if t.rows[0].cells[0].text == "Metric")
for row in t5.rows:
    if row.cells[1].text == "3.13 vs. 3.82 m bgl":
        replace(row.cells[1].paragraphs[0], "3.13", "3.14")



def set_widths(t, widths, ref=None):
    """Set grid, table and cell widths (twips); optionally copy the indent/alignment of a reference table."""
    tbl = t._tbl
    for g, w in zip(tbl.tblGrid.findall(W("w:gridCol")), widths):
        g.set(W("w:w"), str(w))
    tbl.tblPr.find(W("w:tblW")).set(W("w:w"), str(sum(widths)))
    tbl.tblPr.find(W("w:tblW")).set(W("w:type"), "dxa")
    for tr in tbl.findall(W("w:tr")):
        for tc, w in zip(tr.findall(W("w:tc")), widths):
            tcw = tc.find(W("w:tcPr") + "/" + W("w:tcW"))
            if tcw is not None:
                tcw.set(W("w:w"), str(w))
                tcw.set(W("w:type"), "dxa")
    if ref is not None:
        for tag in ("w:tblInd", "w:jc"):
            old = tbl.tblPr.find(W(tag))
            if old is not None:
                tbl.tblPr.remove(old)
            new = ref._tbl.tblPr.find(W(tag))
            if new is not None:
                tbl.tblPr.append(copy.deepcopy(new))


# five-decimal longitudes need a wider column (taken from the Station column)
set_widths(t3, [620, 1500, 1150, 1150, 790, 1300, 1347])

# Table 3 footer directly below Table 3 (it had drifted below the Figure 3 caption)
foot3 = para_by_start("L08 has two January readings")
if not foot3.text.endswith("."):
    foot3.runs[-1].text = foot3.runs[-1].text.rstrip() + "."
t3._tbl.addnext(foot3._p)

# ---------------------------------------------------------------- Section 3.2 / 3.3 structure
body_style = para_by_start("Distance to drainage forms continuous").style
p32 = para_by_start("High and very high potential together cover")
p32.style = body_style
p33 = para_by_start("Depth to water decreases weakly")
cap5 = para_by_start("Table 5. Statistical evaluation")
tail = para_by_start("lies in the high zone.")
replace(p33, "(Table 5; Figure 7)", "(Table 5; Figure 7; Supplementary Material S1)")
p33.runs[-1].text = p33.runs[-1].text.rstrip() + " " + tail.text.strip()
# remove the split tail and the empty body paragraphs between caption and tail
el = cap5._p.getnext()
while el is not None and el is not tail._p:
    nxt = el.getnext()
    if el.tag == W("w:p") and not "".join(t.text or "" for t in el.iter(W("w:t"))).strip() \
            and not el.findall(".//" + W("w:drawing")):
        el.getparent().remove(el)
    el = nxt
tail._p.getparent().remove(tail._p)
cap5.style = para_by_start("Table 4. Area").style
if not cap5.text.endswith("."):
    cap5.runs[-1].text = cap5.runs[-1].text.rstrip() + "."
p33._p.addnext(cap5._p)
tblpr = t5._tbl.tblPr
fp = tblpr.find(W("w:tblpPr"))
if fp is not None:
    tblpr.remove(fp)
ov = tblpr.find(W("w:tblOverlap"))
if ov is not None:
    tblpr.remove(ov)
cap5._p.addnext(t5._tbl)
cap5.paragraph_format.keep_with_next = True
t4 = next(t for t in doc.tables if t.rows[0].cells[0].text == "GWPZ class")
set_widths(t5, [2700, 1700, 3457], ref=t3)
for tr in t5._tbl.findall(W("w:tr"))[:-1]:
    for tc in tr.findall(W("w:tc")):
        for p in tc.findall(W("w:p")):
            ppr = p.find(W("w:pPr"))
            if ppr is None:
                ppr = p.makeelement(W("w:pPr"), {})
                p.insert(0, ppr)
            if ppr.find(W("w:keepNext")) is None:
                ppr.insert(0, ppr.makeelement(W("w:keepNext"), {}))

# ---------------------------------------------------------------- other text fixes
concl = para_by_start("An AHP–GIS framework built on open data")
replace(concl, "rainfall with aquifer", "rainfall—with aquifer")
kw = para_by_start("Keywords:")
if kw.text.endswith("."):
    kw.runs[-1].text = kw.runs[-1].text.rstrip(".")
supp = para_by_start("Supplementary Materials:")
supp.runs[-1].text = (" The following supporting information can be downloaded at: https://www.mdpi.com/article/doi/s1, "
                      "Supplementary Material S1: Water-level observations and statistical data of the groundwater "
                      "potential assessment (Tables S1–S9).")
dav = para_by_start("Data Availability Statement:")
dav.runs[0].text = "Data Availability Statement:"
dav.runs[1].text = (" The source data are publicly available from India-WRIS, CGWB, the Bhuvan UWIS geoportal and "
                    "Google Earth Engine (see References). The well-level observations and all statistics of the "
                    "evaluation are provided in Supplementary Material S1; the derived rasters are available from the "
                    "corresponding author on reasonable request.")
ack = para_by_start("Acknowledgements:")
ack.runs[0].text = "Acknowledgements:"
ack.runs[1].text = " The" + ack.runs[1].text

# drop an empty back-matter paragraph before Supplementary Materials, if any
prev = supp._p.getprevious()
if prev is not None and prev.tag == W("w:p") and not "".join(t.text or "" for t in prev.iter(W("w:t"))).strip():
    prev.getparent().remove(prev)

# ---------------------------------------------------------------- metadata
cp = doc.core_properties
cp.title = ("Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: A Hydrogeological Assessment of "
            "Bhopal City, India")
cp.author = "Mukul Maravi; Janki Prasad; Bikash Das"
cp.last_modified_by = ""
cp.comments = cp.keywords = cp.subject = cp.category = ""
cp.revision = 1
now = datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
cp.modified = now
lp = cp._element.find(qn("cp:lastPrinted"))
if lp is not None:
    cp._element.remove(lp)
tmp = OUT + ".tmp"
doc.save(tmp)
app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.'
       'org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/'
       '2006/docPropsVTypes"><Template>engproc-template.dot</Template></Properties>')
with zipfile.ZipFile(tmp) as zin, zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        name = item.filename
        if name == "docProps/custom.xml":
            continue
        data = zin.read(name)
        if name == "docProps/app.xml":
            data = app.encode()
        elif name == "[Content_Types].xml":
            data = re.sub(rb'<Override PartName="/docProps/custom.xml"[^>]*/>', b"", data)
        elif name == "_rels/.rels":
            data = re.sub(rb'<Relationship [^>]*Target="docProps/custom.xml"[^>]*/>', b"", data)
        zout.writestr(item, data)
os.remove(tmp)

# ---------------------------------------------------------------- checks
d2 = Document(OUT)
text = "\n".join(p.text for p in d2.paragraphs)
cited = set()
for grp in re.findall(r"\[(\d+(?:[–,]\d+)*)\]", text):
    for part in grp.split(","):
        if "–" in part:
            a, b = map(int, part.split("–"))
            cited.update(range(a, b + 1))
        else:
            cited.add(int(part))
nref = sum(1 for p in d2.paragraphs if p.style.style_id == "MDPI81references")
assert cited == set(range(1, nref + 1)), (sorted(cited), nref)
mx = 0
for g in re.findall(r"\[(\d+(?:[–,]\d+)*)\]", text):  # numbered in order of first citation
    nums = [int(n) for n in re.split(r"[–,]", g)]
    assert min(nums) <= mx + 1, (g, mx)
    mx = max(mx, max(nums))
with zipfile.ZipFile(OUT) as z:
    x = z.read("word/document.xml").decode()
    for bad in ("w:highlight", "w:commentReference", "<w:ins ", "<w:del ", "w:bookmarkStart", "w:outlineLvl",
                "<w:i/>", "Supplementary file", "3.13 vs"):
        assert bad not in x, bad
    assert "docProps/custom.xml" not in z.namelist()
print("saved", OUT, "| references", nref, "| all cited in order")
