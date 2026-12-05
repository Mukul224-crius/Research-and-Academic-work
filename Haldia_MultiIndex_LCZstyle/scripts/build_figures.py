"""Rebuild Figures 1-3 of the Haldia multi-index paper as single images.

The source .docx (a PDF-to-Word conversion) stores each figure as a drawing group of small
image tiles. This script places every original tile at its recorded offset/size inside the
group (EMU units, from source/figure_tile_layout.json), so the layout is identical to the
authors' figure; no pixel content is altered. In the source, the GCI row (image22, image23)
sits at the top of the next page directly above the 'Figure 1' caption, so it is the 7th row
of Figure 1; Figure 2 is image24 alone.
Output canvas: 300 px per inch of the printed figure width (tiles are ~190 ppi natively,
so upsampling adds no detail - request original high-resolution exports for submission).
"""
import json, zipfile, io
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "source" / "IEEE_Conference-SAM__MD_GeoAI-ML_paper_1.docx"
z = zipfile.ZipFile(SRC)
groups = [g for g in json.load(open(ROOT / "source" / "figure_tile_layout.json")) if g["pics"]]
EMU_IN, PPI = 914400, 300


def tile(name):
    return Image.open(io.BytesIO(z.read("word/" + name))).convert("RGB")


def compose(g):
    W, H = int(g["ext"][0]), int(g["ext"][1])
    W = max(W, max(o[0] + o[2] for _, o in g["pics"])); H = max(H, max(o[1] + o[3] for _, o in g["pics"]))
    s = PPI / EMU_IN
    can = Image.new("RGB", (round(W * s), round(H * s)), "white")
    for name, (x, y, w, h) in g["pics"]:
        can.paste(tile(name).resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS), (round(x * s), round(y * s)))
    return can


main = compose(groups[0])
gci = compose(groups[1])
gap = round(0.04 * PPI)
w = max(main.width, gci.width)
fig1 = Image.new("RGB", (w, main.height + gap + gci.height), "white")
fig1.paste(main, (0, 0)); fig1.paste(gci, (0, main.height + gap))
fig2 = tile("media/image24.jpeg")
fig3 = compose(groups[2])
for i, im in enumerate([fig1, fig2, fig3], 1):
    out = ROOT / "figures" / f"Fig{i}.png"
    im.save(out, dpi=(PPI, PPI))
    print(out.name, im.size)
