"""Word version of Supplementary Material S1 (all statistical data of the ASEC2026 GWPZ paper).

Reads the workbook written by build_supplementary.py: number formats from that file, calculated values from a copy
recalculated by LibreOffice (formulas are evaluated there). Each sheet becomes Table S1-S9 with its notes.
Times New Roman; no bold or italic except the document title (author's formatting preference).

Usage: python3 build_supplementary_docx.py
"""
import subprocess
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import openpyxl
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "Supplementary_Material_S1_GWPZ_Bhopal.xlsx"
OUT = ROOT / "Supplementary_Material_S1_GWPZ_Bhopal.docx"
TITLE = ("Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: "
         "A Hydrogeological Assessment of Bhopal City, India")
FONT = "Times New Roman"

tmpdir = Path(tempfile.mkdtemp())
subprocess.run(["soffice", "--headless", "--convert-to", "xlsx", "--outdir", str(tmpdir), str(XLSX)],
               check=True, capture_output=True)
fmt_wb = openpyxl.load_workbook(XLSX)
val_wb = openpyxl.load_workbook(tmpdir / XLSX.name, data_only=True)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
TEXT_W = 21.0 - 4.4
st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.0


def para(text, size=12, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6, before=0, keep=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_after, pf.space_before = Pt(after), Pt(before)
    pf.keep_with_next = keep
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = True if bold else None
    return p


def fmt(value, number_format):
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, float)):
        f = number_format or "General"
        if f == "#,##0":
            s = f"{value:,.0f}"
        elif f.startswith("0.") and set(f[2:]) == {"0"}:
            s = f"{value:.{len(f) - 2}f}"
        elif f == "0":
            s = f"{value:.0f}"
        else:
            s = f"{value:g}" if isinstance(value, float) else str(value)
        return s.replace("-", "−")
    return str(value)


def has_border(cell):
    return cell.border is not None and cell.border.left is not None and cell.border.left.style is not None


def add_table(rows, header_rows):
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t._tbl.tblPr.append(parse_xml('<w:tblBorders %s>' % nsdecls("w") + "".join(
        f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        for e in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"))
    # column widths proportional to content length, within the text width
    lens = [max(8, min(24, max(max((len(w) for w in r[j].split()), default=0) * 1.6 if i in header_rows else len(r[j])
                                  for i, r in enumerate(rows) if j < len(r))))
            for j in range(ncol)]
    tot = sum(lens)
    tw = [int(TEXT_W / 2.54 * 1440 * l / tot) for l in lens]
    tblpr = t._tbl.tblPr
    tblpr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{sum(tw)}" w:type="dxa"/>'))
    tblpr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), tw):
        g.set(qn("w:w"), str(w))
    for i, r in enumerate(rows):
        tr = t.rows[i]
        if i in header_rows:
            trpr = tr._tr.get_or_add_trPr()
            trpr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        trpr = tr._tr.get_or_add_trPr()
        trpr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for j in range(ncol):
            c = tr.cells[j]
            c.width = Cm(TEXT_W * lens[j] / tot)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            text = r[j] if j < len(r) else ""
            run = p.add_run(text)
            run.font.size = Pt(10)
            if i in header_rows:
                c._tc.get_or_add_tcPr().append(parse_xml(
                    f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="D9E2F3"/>'))
            numeric = text.replace("−", "").replace(",", "").replace(".", "").isdigit()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (numeric or i in header_rows) and j > 0 else \
                WD_ALIGN_PARAGRAPH.LEFT
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ---------------------------------------------------------------- front matter
para("Supplementary Material S1", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
para(TITLE, align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
para("Mukul Maravi, Janki Prasad and Bikash Das", align=WD_ALIGN_PARAGRAPH.CENTER, after=2)
para("Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak 484887, "
     "Madhya Pradesh, India", size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=12)

readme_v = val_wb["README"]
items = [(r[0].value, r[1].value) for r in readme_v.iter_rows(min_row=5) if r[0].value]
para("This document contains all statistical data underlying the tables, figures and text of the paper. The same "
     "data are provided as an Excel workbook (Supplementary_Material_S1_GWPZ_Bhopal.xlsx), in which the "
     "calculations are kept as spreadsheet formulas.", after=6)
para("Contents", after=4, before=4, keep=True)
contents = [[a, b] for a, b in items if a.startswith("S") and "_" in a]
names = {}
for k, (a, b) in enumerate(contents, 1):
    names[a] = k
add_table([["Table", "Content"]] + [[f"Table S{names[a]}", b] for a, b in contents], {0})
general = [[a, b] for a, b in items if not (a.startswith("S") and "_" in a) and a != "Content"]
para("General information", after=4, before=4, keep=True)
add_table([["Item", "Description"]] + general, {0})

# ---------------------------------------------------------------- one section per sheet
for sname in names:
    fws, vws = fmt_wb[sname], val_wb[sname]
    title = vws["A1"].value
    num, rest = title.split(". ", 1)
    para(f"Table {num}. {rest}", before=8, after=4, keep=True)
    merged_starts = {(m.min_row, m.min_col) for m in fws.merged_cells.ranges}
    block, header_rows = [], set()

    def flush():
        global block, header_rows
        if block:
            add_table(block, header_rows)
        block, header_rows = [], set()

    for r in range(2, fws.max_row + 1):
        first = fws.cell(r, 1)
        vals = [vws.cell(r, c).value for c in range(1, fws.max_column + 1)]
        if sname == "S8_Evaluation" and isinstance(vals[0], str) and vals[0].startswith("(d)"):
            break
        if all(v in (None, "") for v in vals):
            flush()
            continue
        if (r, 1) in merged_starts:  # note
            flush()
            text = str(vals[0])
            if sname == "S7_Observations":
                text = ("Remark: QGIS layer = reading in the QGIS water-level layer; January sheet = January reading "
                        "from the groundwater workbook. The Chichli November reading (6.12 m) was excluded because it "
                        "duplicates another station’s value (Berasia) in the source sheet and contradicts the "
                        "pre-monsoon reading at the same well. " + text)
            para(text, size=10, after=6)
            continue
        if not has_border(first):  # sub-heading inside a sheet
            flush()
            para(str(vals[0]), after=3, before=4, keep=True)
            continue
        last = max(c for c in range(1, fws.max_column + 1) if has_border(fws.cell(r, c)))
        row = [fmt(vws.cell(r, c).value, fws.cell(r, c).number_format) for c in range(1, last + 1)]
        if sname == "S7_Observations" and len(row) == 9 and r > 3:
            row[8] = ("Excluded (see note)" if row[8].startswith("Excluded") else
                      "January sheet" if row[8].startswith("January") else "QGIS layer")
        if fws.cell(r, 1).fill is not None and fws.cell(r, 1).fill.fgColor.rgb in ("00D9E2F3", "FFD9E2F3"):
            header_rows.add(len(block))
        block.append(row)
    flush()
    if sname == "S8_Evaluation":
        para("Pearson’s r, R², the regression coefficients, RMSE and MAE are reproduced by spreadsheet formulas in the "
             "Excel version of this material (sheet S8_Evaluation, part d).", size=10, after=6)

# remove empty columns created by blank header cells (e.g. S8 spacer columns)
for t in doc.tables:
    ncol = len(t.columns)
    empty = [j for j in range(ncol) if all(not t.cell(i, j).text.strip() for i in range(len(t.rows)))]
    for j in reversed(empty):
        for row in t.rows:
            tc = row.cells[j]._tc
            tc.getparent().remove(tc)
        grid = t._tbl.tblGrid
        grid.remove(grid.findall(qn("w:gridCol"))[j])

cp = doc.core_properties
cp.author = "Mukul Maravi; Janki Prasad; Bikash Das"
cp.last_modified_by = ""
cp.title = "Supplementary Material S1"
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
    assert "#NAME" not in xml and "#VALUE" not in xml and "#DIV" not in xml
    assert xml.count("<w:b/>") <= 2 and "<w:i/>" not in xml
    for bad in ("w:highlight", "w:commentReference", "<w:ins ", "<w:del ", "w:bookmarkStart"):
        assert bad not in xml, bad
print("saved", OUT, "| tables", len(doc.tables))
