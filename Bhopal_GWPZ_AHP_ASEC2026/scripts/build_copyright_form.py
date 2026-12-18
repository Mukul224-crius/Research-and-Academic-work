"""Authors' copyright and licence agreement for the ASEC2026 GWPZ proceeding paper (Engineering Proceedings, MDPI).

MDPI publishes open access under CC BY 4.0 and authors keep their copyright, so this is a licence and warranty
statement signed by the authors, not a transfer of copyright. Times New Roman 12 pt, matching the cover letters.
"""
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Copyright_Licence_Agreement_ASEC2026_GWPZ.docx"
TITLE = ("Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: "
         "A Hydrogeological Assessment of Bhopal City, India")
DATE = "18/12/2026"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(1.8)
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.0


def para(text="", bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6, size=None):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(after)
    if text:
        r = p.add_run(text)
        r.bold = bold or None
        if size:
            r.font.size = Pt(size)
    return p


def label(label_text, value):
    p = para(after=2)
    p.add_run(label_text).bold = True
    p.add_run(value)


para("Copyright and Licence Agreement", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=2, size=14)
para("Proceeding paper submitted to Engineering Proceedings (MDPI)", align=WD_ALIGN_PARAGRAPH.CENTER, after=12)

label("Manuscript title: ", TITLE)
label("Submission ID: ", "Sciforum-209473")
label("Conference: ", "7th International Electronic Conference on Applied Sciences (ASEC2026), 14–16 December 2026")
label("Authors: ", "Mukul Maravi (corresponding author), Janki Prasad and Bikash Das")
label("Affiliation: ", "Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, "
                       "Amarkantak 484887, Madhya Pradesh, India")
doc.paragraphs[-1].paragraph_format.space_after = Pt(10)
clauses = [
    ("Copyright. ", "The authors retain the copyright of the manuscript named above, including all text, tables, "
                    "figures and supplementary material."),
    ("Licence. ", "If the manuscript is accepted, the authors agree that it will be published open access under the "
                  "Creative Commons Attribution 4.0 International licence (CC BY 4.0, "
                  "https://creativecommons.org/licenses/by/4.0/), which allows anyone to copy, distribute, adapt and "
                  "reuse the work, provided that the original article is properly cited."),
    ("Publication rights. ", "The authors grant MDPI the non-exclusive right to publish, reproduce, distribute and "
                             "archive the article and its supplementary material in all formats and media, and to "
                             "deposit it in indexing and archiving services."),
    ("Originality. ", "The authors confirm that the manuscript is their original work, has not been published "
                      "previously, and is not under consideration for publication elsewhere."),
    ("Third-party material. ", "All figures and tables were prepared by the authors from openly available data "
                               "(SRTM DEM, CHIRPS rainfall, India-WRIS, CGWB groundwater monitoring data and "
                               "Bhuvan-UWIS of NRSC–ISRO), each of which is credited in the manuscript. No material "
                               "protected by third-party copyright has been reproduced without permission."),
    ("Rights of others. ", "To the best of the authors’ knowledge, the manuscript does not infringe any copyright or "
                           "other right of any third party and contains no defamatory or unlawful statement."),
    ("Authority to sign. ", "All authors have read and approved the final manuscript and agree to the terms above. "
                            "The corresponding author signs this agreement on behalf of all authors."),
]
for i, (head, body) in enumerate(clauses, 1):
    p = para(after=6)
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.75)
    p.add_run(f"{i}.\t")
    p.add_run(head).bold = True
    p.add_run(body)
    tabs = p.paragraph_format.tab_stops
    tabs.add_tab_stop(Cm(0.75))

para("Signatures of the authors", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=4)
t = doc.add_table(rows=4, cols=4)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
t.style = "Table Grid"
widths = [Cm(4.4), Cm(4.4), Cm(4.0), Cm(3.0)]
rows = [["Name", "Role", "Signature", "Date"],
        ["Mukul Maravi", "Corresponding author", "", DATE],
        ["Janki Prasad", "Co-author", "", DATE],
        ["Bikash Das", "Co-author", "", DATE]]
for i, row in enumerate(rows):
    tr = t.rows[i]
    tr.height = Cm(0.7 if i == 0 else 1.1)
    for j, v in enumerate(row):
        c = tr.cells[j]
        c.width = widths[j]
        c.paragraphs[0].paragraph_format.space_after = Pt(0)
        r = c.paragraphs[0].add_run(v)
        r.bold = (i == 0) or None

para(after=4)
for line, b in [("Corresponding author", True), ("Mukul Maravi", False),
                ("Department of Geography, Faculty of Earth Science", False),
                ("Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India, 484887", False),
                ("Email: research.mukul.maravi@igntu.ac.in; ORCID ID: https://orcid.org/0009-0004-4960-9666", False)]:
    para(line, bold=b, align=WD_ALIGN_PARAGRAPH.LEFT, after=2)

cp = doc.core_properties
cp.author = "Mukul Maravi; Janki Prasad; Bikash Das"
cp.last_modified_by = ""
cp.title = "Copyright and Licence Agreement"
cp.comments = cp.keywords = cp.subject = cp.category = ""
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
        zout.writestr(item, app.encode() if item.filename == "docProps/app.xml" else zin.read(item.filename))
tmp.unlink()
with zipfile.ZipFile(OUT) as z:
    xml = z.read("word/document.xml").decode()
    for bad in ("w:highlight", "w:commentReference", "<w:ins ", "<w:del ", "w:bookmarkStart"):
        assert bad not in xml, bad
print("saved", OUT)
