"""Verification report for the author-edited Eng. Proc. manuscript (uploaded 18 Dec 2026)."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "verification" / "Verification_Report_GWPZ_EngProc.docx"

doc = Document()
s = doc.sections[0]
s.page_width, s.page_height = Cm(21.0), Cm(29.7)
s.left_margin = s.right_margin = Cm(2.0)
s.top_margin = s.bottom_margin = Cm(2.0)
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(4)


def p(text, size=11, bold=False, center=False, after=4, before=0):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    para.paragraph_format.space_after, para.paragraph_format.space_before = Pt(after), Pt(before)
    r = para.add_run(text)
    r.font.size, r.bold = Pt(size), (True if bold else None)


def table(header, rows, widths):
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t._tbl.tblPr.append(parse_xml('<w:tblBorders %s>' % nsdecls("w") + "".join(
        f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        for e in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"))
    for i, row in enumerate([header] + rows):
        for j, v in enumerate(row):
            c = t.rows[i].cells[j]
            c.width = Cm(widths[j])
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            r = c.paragraphs[0].add_run(v)
            r.font.size = Pt(9.5)
            if i == 0:
                c._tc.get_or_add_tcPr().append(parse_xml(
                    f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="D9E2F3"/>'))
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


p("Verification report", 14, True, True, 2)
p("Eng. Proc. manuscript: Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones (Sciforum-209473)",
  center=True, after=2)
p("File checked: the version uploaded on 18 December 2026. Corrected file: "
  "Bhopal_GWPZ_AHP_ASEC2026_EngProc_FINAL_verified.docx (all of your own edits kept).", center=True, after=10)

p("1. What was checked and found correct", 12, before=4)
table(["Item", "How it was checked", "Result"], [
    ["Abstract and text numbers", "Recomputed from the source data files (QGIS area table, water-level CSVs, "
     "validation script)", "All correct: 408.25 km²; 31.38 / 27.05 / 25.67 / 14.04 / 1.86%; 58.43% (238.52 km²); "
     "15.90%; 81.68% and 18.78%; 130 cells (0.117 km²); 453,611 cells"],
    ["AHP", "Matrix, weights and consistency recomputed", "λmax 4.00, CI 0.00, CR 0.00; weights 0.50/0.25/0.125/"
     "0.125, used 0.49/0.25/0.13/0.13"],
    ["Evaluation statistics", "SciPy recomputation, 24 observations at 15 locations", "r −0.261 (p 0.218); ρ −0.368 "
     "(p 0.077); location ρ −0.268 (p 0.334); R² 0.068; RMSE 1.65 m; MAE 1.31 m; class means 1.90 and 2.81 m; "
     "Mann–Whitney p 0.089"],
    ["Seasonal statistics", "Recomputed", "January 3.54 m (1.00–7.90, n 16); pre-monsoon 3.56 m (1.51–5.11, n 7); "
     "November 3.28 m (n 1); deepening 0.31–2.51 m, mean 1.31 m"],
    ["Tables 1, 2, 4", "Compared with source data", "Correct"],
    ["Reference metadata", "All 16 DOIs looked up on Crossref", "Authors, titles, journals, years, volumes and pages "
     "all match"],
    ["Figures and tables", "Numbering and cross-references", "Figures 1–7 and Tables 1–5 numbered in order and all "
     "referred to in the text"],
    ["Equations", "Document structure", "Three equations are real editable Word equations"],
    ["Drafting marks", "Document XML", "No comments, tracked changes, highlights, bookmarks or heading outline "
     "levels"],
], [3.5, 5.5, 8.0])

p("2. Errors found and corrected in the verified file", 12, before=4)
table(["#", "Problem in the uploaded file", "Correction"], [
    ["1", "Citation numbers no longer matched the reference list. Six references had been deleted (Saaty, Murmu, the "
     "CGWB Bhopal aquifer plan, SRTM/Farr, QGIS, GRASS) but the text still used the old numbers, so [9] pointed to "
     "Machiwal instead of Saaty, [17] to India-WRIS instead of Dwivedi, [18] to Funk instead of the CGWB Bhopal "
     "plan, [19] to Gorelick instead of Mishra, and India-WRIS and SRTM were both [20]. Funk, Gorelick and UWIS were "
     "listed but no longer cited.",
     "Restored the three references the text needs for specific facts: Saaty (AHP method, RI = 0.90), the CGWB "
     "Bhopal plan (71% stage of extraction, 416 km², aquifer description) and Farr (SRTM). Renumbered every citation; "
     "re-cited CHIRPS [21], GEE [22] and UWIS [23]. Now 23 references, all cited, numbered in order of first "
     "citation. Murmu, QGIS and GRASS stay removed as you wanted."],
    ["2", "Table 3 longitudes were cut to four decimals (e.g. 77.34667 became 77.3466, which is not even correctly "
     "rounded), while latitudes kept five.", "Restored the five-decimal values from the source data and widened the "
     "column so they fit on one line."],
    ["3", "Table 5: zones 4–5 mean given as 3.13 m.", "The exact mean is 3.135 m; with the same rounding used for the "
     "very-low zone (2.805 → 2.81) it is 3.14 m."],
    ["4", "Section 3.2 body paragraph had the heading style.", "Changed to the normal text style."],
    ["5", "Section 3.3: the Table 5 caption was inserted in the middle of a sentence, in body style and without a "
     "full stop; the table floated before the section heading.", "Sentence rejoined; caption given the table-caption "
     "style and a full stop; Table 5 placed directly under its caption and kept with it."],
    ["6", "Table 3 footer had drifted below the Figure 3 caption and lacked a full stop.", "Moved directly under "
     "Table 3; full stop added."],
    ["7", "Conclusions: “—distance to drainage, slope, elevation and rainfall with aquifer type…” (closing dash "
     "missing).", "“…elevation and rainfall—with aquifer type…”"],
    ["8", "Supplementary Materials line incomplete (“https://www. mdpi.com/article/”) and supplement not named; "
     "Discussion ended with “(Supplementary file)” after the limitations sentence, which the supplement does not "
     "cover.", "MDPI wording with S1 named (Tables S1–S9); the supplement is now cited in Section 3.3, where the "
     "statistics are reported."],
    ["9", "Data Availability said the well-level table was only available on request, although it is now in the "
     "supplement.", "States that the observations and all statistics are in Supplementary Material S1; rasters on "
     "request."],
    ["10", "Bold also covered the word “The” after “Data Availability Statement:” and “Acknowledgements:”.",
     "Bold limited to the labels."],
    ["11", "“Hill-shade” in Section 2.1 but “hillshade” in the Figure 1 caption; full stop after the last keyword.",
     "Made consistent; full stop removed (MDPI keyword style)."],
    ["12", "File properties: last modified by another person’s name, a Grammarly document ID, a shortened title.",
     "Scrubbed: authors only, Grammarly ID removed, full title."],
], [0.7, 8.0, 8.3])

p("3. Decisions for you (not changed)", 12, before=4)
table(["#", "Item", "Note"], [
    ["A", "Declaration of LLM use was removed.", "MDPI’s policy asks authors to disclose the use of AI tools in "
     "preparing a manuscript (in Methods or Acknowledgements). Removing the declaration is your decision, but "
     "omitting it could be a policy problem if the editors ask."],
    ["B", "Author Contributions were rewritten.", "MDPI uses the CRediT format, e.g. “Conceptualisation, M.M. and "
     "B.D.; methodology, …”. Your text also uses American “conceptualization” while the paper uses British spelling "
     "(“digitised”, “prioritisation”)."],
    ["C", "Abbreviations section removed.", "Fine for Engineering Proceedings; all abbreviations are defined at "
     "first use."],
    ["D", "Headings and back-matter labels are bold again.", "Matches the MDPI template; it differs from your earlier "
     "“no bold except the title” preference, so it is left as you set it."],
    ["E", "Figures were changed to floating (wrapped) pictures.", "Left as you set them; please check in Word that "
     "none of them moves onto a heading or caption after these edits."],
    ["F", "“Academic Editor: First name Lastname”, “Published: date”.", "Template placeholders filled in by the "
     "editorial office; leave as they are."],
    ["G", "Page count.", "Word showed 12 pages for your file; the corrections add about half a page (three references "
     "and wider tables), well within the limit."],
], [0.7, 5.3, 11.0])

cp = doc.core_properties
cp.author = "Mukul Maravi; Janki Prasad; Bikash Das"
cp.last_modified_by = ""
cp.title = "Verification report"
doc.save(OUT)
print("saved", OUT)
