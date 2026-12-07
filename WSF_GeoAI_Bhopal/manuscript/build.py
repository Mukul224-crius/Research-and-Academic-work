"""Build the submission files from manuscript.md.

  python manuscript/build.py

Writes to manuscript/out/:
  Manuscript_GeodataAI_Bhopal_WSF.docx  (anonymised; figures embedded with captions;
                                         equations as editable Word equations; line numbers)
  Title_page.docx
  Supplementary_Table_S1.docx
"""
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import pandas as pd

M = Path(__file__).resolve().parent
ROOT = M.parent
OUT = M / "out"
OUT.mkdir(exist_ok=True)
FIG = ROOT / "outputs" / "figures"
FIGS = {2: "Fig2_workflow.png", 3: "Fig3_wsf_vs_ghsl_density.png",
        4: "Fig4_change_wsf_vs_ghsl.png", 5: "Fig5_cross_product_consistency.png",
        6: "Fig6_kde_and_density_classes.png", 7: "Fig7_model_comparison_and_shap.png",
        8: "Fig8_shap_dependence.png", 9: "Fig9_growth_susceptibility.png"}
WIDTH_CM = {5: 13, 9: 13, 2: 15}


def reference_docx():
    ref = OUT / "_reference.docx"
    with open(ref, "wb") as f:
        f.write(subprocess.run(["pandoc", "--print-default-data-file",
                                "reference.docx"], capture_output=True, check=True).stdout)
    tmp = OUT / "_ref2.docx"
    with zipfile.ZipFile(ref) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            d = zi.read(it.filename)
            if it.filename == "word/styles.xml":
                x = d.decode()
                # Times New Roman 12 pt, double spaced body; black headings
                x = re.sub(r"<w:rFonts [^>]*/>", '<w:rFonts w:ascii="Times New Roman" '
                           'w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" '
                           'w:cs="Times New Roman"/>', x)
                x = x.replace('<w:sz w:val="24" />', '<w:sz w:val="24"/>')
                x = re.sub(r'<w:color [^>]*/>', '<w:color w:val="000000"/>', x)
                x = re.sub(r"(<w:pPrDefault>\s*<w:pPr>)(.*?)(</w:pPr>)",
                           lambda m: m.group(1) + '<w:spacing w:after="120" w:line="480" '
                           'w:lineRule="auto"/>' + m.group(3), x, flags=re.S)
                d = x.encode()
            zo.writestr(it, d)
    shutil.move(tmp, ref)
    return ref


EQ_TBL = ('<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>'
          '<w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/>'
          '<w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
          '<w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid><w:gridCol w:w="8220"/>'
          '<w:gridCol w:w="850"/></w:tblGrid><w:tr>'
          '<w:tc><w:tcPr><w:tcW w:w="8220" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
          '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>{math}</w:p></w:tc>'
          '<w:tc><w:tcPr><w:tcW w:w="850" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
          '<w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:t>({n})</w:t></w:r></w:p></w:tc>'
          '</w:tr></w:tbl>')


def number_equations(x):
    """Each display equation -> 2-column borderless table: editable equation | (n)."""
    n = [0]

    def rep(m):
        n[0] += 1
        return EQ_TBL.format(math=m.group(1), n=n[0])
    x = re.sub(r"<w:p>(?:<w:pPr>(?:(?!</w:p>).)*?</w:pPr>)?(<m:oMathPara>.*?</m:oMathPara>)</w:p>",
               rep, x, flags=re.S)
    print("numbered equations:", n[0])
    return x


def add_line_numbers_and_margins(docx):
    tmp = docx.with_suffix(".tmp")
    with zipfile.ZipFile(docx) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            d = zi.read(it.filename)
            if it.filename == "word/document.xml":
                x = d.decode()
                sect = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                        '<w:pgMar w:top="1418" w:right="1418" w:bottom="1418" w:left="1418" '
                        'w:header="709" w:footer="709" w:gutter="0"/>'
                        '<w:lnNumType w:countBy="1" w:restart="continuous"/>'
                        '<w:pgNumType w:start="1"/></w:sectPr>')
                x = number_equations(x)
                x = re.sub(r"<w:sectPr\b.*?</w:sectPr>|<w:sectPr\b[^>]*/>", sect, x, flags=re.S)
                d = x.encode()
            zo.writestr(it, d)
    shutil.move(tmp, docx)


def manuscript(ref):
    md = (M / "manuscript.md").read_text()
    # embed each figure above its caption in the caption section
    def fig(m):
        n = int(m.group(1))
        if n not in FIGS:
            return m.group(0)
        w = WIDTH_CM.get(n, 16)
        return f"![]({FIG / FIGS[n]}){{width={w}cm}}\n\n" + m.group(0)
    head, caps = md.split("# Figure captions", 1)
    caps = re.sub(r"^\*\*Fig\. (\d)\.\*\*.*$", fig, caps, flags=re.M)
    md = head + "# Figures and captions" + caps
    src = OUT / "_manuscript_build.md"
    src.write_text(md)
    dst = OUT / "Manuscript_GeodataAI_Bhopal_WSF.docx"
    subprocess.run(["pandoc", str(src), "-o", str(dst), "--reference-doc", str(ref),
                    "--metadata", "author="], check=True)
    add_line_numbers_and_margins(dst)
    return dst


def title_page(ref):
    md = """---
title: "Separating product-version artefacts from real built-up growth: a cross-product consistency check and explainable machine learning of settlement expansion in Bhopal, India"
---

**Running title:** Product-version artefacts and built-up growth in Bhopal

**Authors:** Mukul Maravi^a,\\*^, [Co-author name]^a^ [add or remove co-authors]

^a^ [Department], Indira Gandhi National Tribal University (IGNTU), Amarkantak, Madhya Pradesh, India

^\\*^ Corresponding author. E-mail: [corresponding author e-mail]

**ORCID:** [add]

**Acknowledgements:** [Authors to complete.]

**Funding:** This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors. [Edit if not true.]

**Declaration of competing interest:** The authors declare that they have no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.
"""
    src = OUT / "_title.md"
    src.write_text(md)
    dst = OUT / "Title_page.docx"
    subprocess.run(["pandoc", str(src), "-o", str(dst), "--reference-doc", str(ref)], check=True)


def supplement(ref):
    t = pd.read_csv(ROOT / "outputs" / "consistency" / "point_consistency_by_wsf_class.csv")
    t = t.set_index("WSF class").T
    rows = ["| Measure (% of points unless stated) | " + " | ".join(t.columns) + " |",
            "|---|" + "---|" * len(t.columns)]
    for idx, r in t.iterrows():
        v = [f"{x:g}" for x in r]
        rows.append(f"| {idx.replace('>=', '≥').replace('->', '→')} | " + " | ".join(v) + " |")
    md = ("# Supplementary Table S1\n\nCross-product consistency of the WSF 2015–2019 change "
          "classes at 500 stratified points, for all GHSL thresholds. GHSL values are the "
          "built-up surface of the 100 m cell containing the point, as a percentage of the cell. "
          "\"OBF\" is a Google Open Buildings v3 polygon (confidence ≥ 0.65) within 10 m of the "
          "point. All values measure agreement between products, not accuracy.\n\n" + "\n".join(rows) + "\n")
    src = OUT / "_supp.md"
    src.write_text(md)
    subprocess.run(["pandoc", str(src), "-o", str(OUT / "Supplementary_Table_S1.docx"),
                    "--reference-doc", str(ref)], check=True)


if __name__ == "__main__":
    ref = reference_docx()
    d = manuscript(ref)
    title_page(ref)
    supplement(ref)
    for p in OUT.glob("_*"):
        p.unlink()
    print("built:", sorted(p.name for p in OUT.iterdir()))
