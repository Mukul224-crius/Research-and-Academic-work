"""Cover letter for the ASEC2026 GWPZ proceeding paper, built on the user's AGERS 2026 letter layout.

Usage: python3 build_cover_letter.py <layout.docx>
The layout file is the user's earlier cover letter; every paragraph's text is replaced while keeping its
paragraph and first-run formatting. Metadata is scrubbed.
"""
import re
import sys
import zipfile
import shutil
from datetime import datetime, timezone
from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Covering_Letter_ASEC2026_GWPZ.docx"

TITLE = ("Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: "
         "A Hydrogeological Assessment of Bhopal City, India")

TEXT = [
    "Covering Letter for ASEC2026 (7th International Electronic Conference on Applied Sciences), "
    "Full Proceeding Paper Submission",
    "To",
    "The Editorial Office / Organizing Committee",
    "ASEC2026 (7th International Electronic Conference on Applied Sciences), Engineering Proceedings (MDPI)",
    "[Sub: Submission of Full Proceeding Paper; Submission ID Sciforum-209473; Dated 18/12/2026]",
    "Dear ASEC2026 Organizing Committee,",
    f"We are pleased to submit the full proceeding paper of our contribution entitled “{TITLE}” "
    "(Submission ID Sciforum-209473), presented at ASEC2026 (14–16 December 2026), for consideration for "
    "publication in the conference proceedings in Engineering Proceedings. The manuscript has been prepared "
    "in the Engineering Proceedings template.",
    "This study delineates groundwater potential zones (GWPZs) for Bhopal city, central India, using an "
    "Analytical Hierarchy Process (AHP)–GIS framework. Four thematic criteria (distance to drainage, slope, "
    "elevation from SRTM, and CHIRPS rainfall), accessed through Google Earth Engine, were prepared and "
    "reclassified in QGIS, weighted through a consistent AHP pairwise comparison (weights 0.49, 0.25, 0.13 and "
    "0.13; CR = 0.00) and combined by weighted overlay, with aquifer type and thickness from India-WRIS used as "
    "supporting layers. Of the 408.25 km² valid area, 31.38% falls in the very high, 27.05% in the high, 25.67% "
    "in the moderate, 14.04% in the low and 1.86% in the very low potential zone.",
    "The zonation was evaluated against independent 2022 groundwater-level observations from CGWB groundwater "
    "monitoring data and Bhuvan-UWIS (NRSC–ISRO), comprising 24 observations at 15 locations. Depth to water "
    "showed a weak negative association with potential class (Spearman ρ = −0.368, p = 0.077; RMSE = 1.65 m), "
    "with the shallowest mean depth in the very high zone (1.90 m bgl); the direction agrees with the zonation, "
    "although it is not significant at the 0.05 level. We report this as a consistency check rather than an "
    "accuracy assessment, and the manuscript states its limitations, including the small number of wells and "
    "the single year of observations.",
    "We believe this study is well suited to ASEC2026 and Engineering Proceedings because it applies open "
    "geospatial data and a transparent multi-criteria decision method to a practical problem of urban water "
    "security in a fast-growing Indian city. The workflow is reproducible with freely available datasets and "
    "can support recharge prioritisation and groundwater planning in other data-scarce urban areas.",
    "We confirm that the manuscript is original, has not been published previously, and is not under "
    "consideration elsewhere. All authors have reviewed and approved this submission. Conflict of Interest: "
    "The authors declare no conflicts of interest. Funding: This research received no external funding.",
    "Thank you very much for your time and consideration.",
    "Sincerely,",
    "Corresponding author",
    "Mukul Maravi",
    "Department of Geography, Faculty of Earth Science",
    "Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India, 484887",
    "Email: ",  # the layout's e-mail hyperlink (same address) is kept after this run
    "ORCID ID: https://orcid.org/0009-0004-4960-9666",
    "",
]


def main(layout):
    doc = Document(layout)
    paras = doc.paragraphs
    assert len(paras) == len(TEXT), (len(paras), len(TEXT))
    for p, t in zip(paras, TEXT):
        runs = p.runs
        if not runs:
            assert t == ""
            continue
        runs[0].text = t
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
    cp = doc.core_properties
    cp.author = "Mukul Maravi; Janki Prasad; Bikash Das"
    cp.last_modified_by = ""
    cp.comments = cp.keywords = cp.subject = cp.category = ""
    cp.title = "Covering Letter, ASEC2026"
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
            data = app.encode() if item.filename == "docProps/app.xml" else zin.read(item.filename)
            zout.writestr(item, data)
    tmp.unlink()
    with zipfile.ZipFile(OUT) as z:
        xml = z.read("word/document.xml").decode()
        for bad in ("w:highlight", "w:commentReference", "<w:ins ", "<w:del ", "w:bookmarkStart",
                    "AGERS", "1571358824", "UMAP"):
            assert bad not in xml, bad
    print("saved", OUT)


if __name__ == "__main__":
    main(sys.argv[1])
