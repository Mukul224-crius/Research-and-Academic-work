"""Copyright and licence agreement for the ASEC2026 GWPZ paper, laid out like the co-author's ECRS2026 letter.

Usage: python3 build_copyright_letter.py <layout.docx>
MDPI publishes under CC BY 4.0 and authors keep copyright, so this is a licence and warranty statement signed by
the authors. Paragraph formatting comes from the layout letter; a signature table for all authors is appended.
"""
import copy
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Copyright_Licence_Agreement_ASEC2026_GWPZ.docx"
TITLE = ("Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: "
         "A Hydrogeological Assessment of Bhopal City, India")
DATE = "18/12/2026"
KEEP = None

TEXT = [
    "Copyright and licence agreement for the 7th International ASEC2026 conference proceedings paper",
    KEEP,  # To / The Editorial Board/Organizer Team
    "The 7th International Electronic Conference on Applied Sciences (ASEC2026), MDPI",
    "Engineering Proceedings",
    "[Sub: Copyright and licence agreement; Dated 18/12/2026]",
    "[Sciforum Number: Sciforum 209473]",
    "Dear Editor-in-Chief,",
    KEEP,  # blank line
    f"We, the authors of the manuscript entitled “{TITLE}”, submitted for publication in Engineering Proceedings, "
    "hereby agree to the following copyright and licence terms.",
    "The authors retain the copyright of the manuscript, including its text, tables, figures and supplementary "
    "material. If the manuscript is accepted, the authors agree that it will be published open access under the "
    "Creative Commons Attribution 4.0 International licence (CC BY 4.0), which allows anyone to copy, distribute, "
    "adapt and reuse the work, provided that the original article is properly cited. The authors grant MDPI the "
    "non-exclusive right to publish, reproduce, distribute and archive the article and its supplementary material "
    "in all formats and media.",
    "We confirm that the manuscript is our original work, has not been published previously, and is not under "
    "consideration for publication elsewhere. All figures and tables were prepared by the authors from openly "
    "available data (SRTM DEM, CHIRPS rainfall, India-WRIS, CGWB groundwater monitoring data and Bhuvan-UWIS of "
    "NRSC–ISRO), each of which is credited in the manuscript, and no material protected by third-party copyright "
    "has been reproduced without permission.",
    "To the best of our knowledge, the manuscript does not infringe any copyright or other right of any third "
    "party. All authors have read and approved the final manuscript and agree to these terms, and the "
    "corresponding author signs this agreement on behalf of all authors, whose signatures are given below. Thank "
    "you very much for your time and consideration.",
    "",  # removed below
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
    # right-align the Sub / Sciforum lines instead of padding them with spaces
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    for k in (4, 5):
        paras[k].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        paras[k].runs[0].text = paras[k].runs[0].text.lstrip()
    paras[12]._p.getparent().remove(paras[12]._p)
    paras = doc.paragraphs
    # paper title in bold, as in the layout letter
    p8 = paras[8]
    head, tail = p8.runs[0].text.split(f"“{TITLE}”")
    rpr = p8.runs[0]._r.find(qn("w:rPr"))
    p8.runs[0].text = head
    for txt, bold in ((f"“{TITLE}”", True), (tail, None)):
        r = p8.add_run(txt)
        if rpr is not None:
            r._r.insert(0, copy.deepcopy(rpr))
        r.bold = bold

    # signature table for all authors, after the corresponding author's details
    ref = paras[-1]
    font_rpr = ref.runs[0]._r.find(qn("w:rPr"))
    t = doc.add_table(rows=4, cols=4)
    tblpr = t._tbl.tblPr
    tblpr.append(parse_xml('<w:tblBorders %s>' % nsdecls("w") + "".join(
        f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        for e in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [Cm(4.2), Cm(4.4), Cm(4.6), Cm(3.0)]
    rows = [["Author", "Role", "Signature", "Date"],
            ["Mukul Maravi", "Corresponding author", "", DATE],
            ["Janki Prasad", "Co-author", "", DATE],
            ["Bikash Das", "Co-author", "", DATE]]
    for i, row in enumerate(rows):
        tr = t.rows[i]
        tr.height = Cm(0.6 if i == 0 else 0.85)
        for j, v in enumerate(row):
            c = tr.cells[j]
            c.width = widths[j]
            pp = c.paragraphs[0]
            pp.paragraph_format.space_after = Pt(0)
            pp.paragraph_format.space_before = Pt(0)
            r = pp.add_run(v)
            if font_rpr is not None:
                r._r.insert(0, copy.deepcopy(font_rpr))
            r.bold = True if i == 0 else None
    gap = copy.deepcopy(ref._p)
    for child in list(gap):
        if child.tag != qn("w:pPr"):
            gap.remove(child)
    ref._p.addnext(t._tbl)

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
        xml = z.read("word/document.xml").decode()
        for bad in ("w:highlight", "w:commentReference", "<w:ins ", "<w:del ", "w:bookmarkStart",
                    "ECRS", "Kolkata", "157989", "ressch", "Qingjuan", "highlighted"):
            assert bad not in xml, bad
    print("saved", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
