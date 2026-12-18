"""Second ASEC2026 GWPZ cover letter, following the layout of the co-author's ECRS2026 letter.

Usage: python3 build_cover_letter_v2.py <layout.docx>
Every paragraph keeps its paragraph properties and the formatting of its first run; its text is replaced.
Metadata and the Grammarly custom property are removed.
"""
import copy
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Covering_Letter_ASEC2026_GWPZ_v2.docx"

TITLE = ("Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: "
         "A Hydrogeological Assessment of Bhopal City, India")
KEEP = None  # paragraph left exactly as in the layout

TEXT = [
    "Cover letter for the 7th International ASEC2026 conference proceedings paper submission",
    KEEP,  # To / The Editorial Board/Organizer Team
    "The 7th International Electronic Conference on Applied Sciences (ASEC2026), MDPI",
    "Engineering Proceedings",
    "[Sub: ASEC2026 proceedings paper submission; Dated 18/12/2026]",
    "[Sciforum Number: Sciforum 209473]",
    "Dear Editor-in-Chief,",
    KEEP,  # blank line
    f"We are pleased to submit our manuscript entitled “{TITLE}” for consideration in Engineering Proceedings.",
    "This study delineates groundwater potential zones for Bhopal city, central India, by integrating distance to "
    "drainage, slope, elevation and rainfall through an Analytical Hierarchy Process (AHP)–GIS framework, with "
    "aquifer type and thickness from India-WRIS as supporting layers. The zonation is evaluated against independent "
    "2022 groundwater-level observations from CGWB groundwater monitoring data and Bhuvan-UWIS, which show the "
    "shallowest mean depth to water in the very high potential zone. The findings provide a spatial basis for "
    "groundwater recharge prioritisation and sustainable urban water management.",
    "We believe this manuscript is well suited to the scope of Engineering Proceedings because it demonstrates the "
    "application of open geospatial data, multi-criteria decision analysis and GIS to a practical problem of urban "
    "water security. By combining terrain, drainage, rainfall and aquifer information with field groundwater levels, "
    "the study offers readers a reproducible framework built entirely on freely available datasets. Its findings may "
    "be valuable to researchers, hydrogeologists and urban planners seeking evidence-based approaches to groundwater "
    "assessment and recharge planning, particularly in fast-growing cities with limited monitoring data.",
    "The manuscript follows our presentation at ASEC2026 (14–16 December 2026) and has been prepared in the "
    "Engineering Proceedings template. The agreement between the potential zones and the observed water levels is "
    "reported as a consistency check, and its limitations are stated in the paper. We have verified all the results "
    "presented, and all the authors agree with the current version of the manuscript.",
    "We confirm that this manuscript is original, has not been published previously, and is not under consideration "
    "elsewhere. All authors have approved the submission. Conflict of Interest: The authors declare no conflicts of "
    "interest. Funding: This research received no external funding. Thank you very much for your time and "
    "consideration.",
    "Sincerely,",
    "Corresponding author",
    "Mukul Maravi",
    "Department of Geography, Faculty of Earth Science",
    "Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India, 484887",
    "Email- research.mukul.maravi@igntu.ac.in; ORCID ID: https://orcid.org/0009-0004-4960-9666",
]


def set_text(p, text):
    el = p._p
    first = el.find(qn("w:r"))
    rpr = first.find(qn("w:rPr")) if first is not None else None
    lead = re.match(r"^ *", first.findtext(qn("w:t")) or "").group(0) if first is not None else ""
    for child in list(el):
        if child.tag != qn("w:pPr"):
            el.remove(child)
    r = p.add_run(lead + text)
    if rpr is not None:
        r._r.insert(0, copy.deepcopy(rpr))


def main(layout):
    doc = Document(layout)
    paras = doc.paragraphs
    assert len(paras) == len(TEXT), (len(paras), len(TEXT))
    for p, t in zip(paras, TEXT):
        if t is not KEEP:
            set_text(p, t)
    # the paper title is bold, as in the layout letter
    p8 = paras[8]
    head, tail = p8.runs[0].text.split(f"“{TITLE}”")
    p8.runs[0].text = head
    for txt, bold in ((f"“{TITLE}”", True), (tail, None)):
        r = p8.add_run(txt)
        r._r.insert(0, copy.deepcopy(p8.runs[0]._r.find(qn("w:rPr"))))
        r.bold = bold
    cp = doc.core_properties
    cp.author = "Mukul Maravi; Janki Prasad; Bikash Das"
    cp.last_modified_by = ""
    cp.title = cp.comments = cp.keywords = cp.subject = cp.category = ""
    now = datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
    cp.created = cp.modified = now
    cp.revision = 1
    tmp = OUT.with_suffix(".tmp.docx")
    doc.save(tmp)
    app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Properties xmlns="http://schemas.openxmlformats.'
           'org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/'
           '2006/docPropsVTypes"><Template>Normal.dotm</Template></Properties>')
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
    tmp.unlink()
    with zipfile.ZipFile(OUT) as z:
        assert "docProps/custom.xml" not in z.namelist()
        xml = z.read("word/document.xml").decode()
        for bad in ("w:highlight", "w:commentReference", "<w:ins ", "<w:del ", "w:bookmarkStart",
                    "ECRS", "Kolkata", "157989", "ressch", "Qingjuan", "highlighted"):
            assert bad not in xml, bad
    print("saved", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
