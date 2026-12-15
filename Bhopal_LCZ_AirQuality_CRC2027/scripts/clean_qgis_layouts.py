"""Tidy the authors' QGIS layout exports for journal use (pixel edits only; map content untouched).
- removes the in-layout descriptive text boxes (the figure captions carry this information)
- removes the in-map title of the air-quality layout
- moves the scale bar into the freed space
- replaces curly-brace panel labels {a} with (a)
- renames the QGIS layer label 'Reproject' to 'Boundary' in the air-quality legend
- corrects the LULC legend heading 'LULC Bhopal 2017' to 'LULC Bhopal 2018' (the panel shows the 2018 layer)
Box coordinates were measured from the 3507 x 2480 px (300 dpi) exports by detecting their border lines.
Output: figures/journal/Fig3_*.png, Fig4_*.png, Fig6-8_*.png
"""
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "figures/qgis_layouts", ROOT / "figures/journal"
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 96)
REG = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 50)
M = 7  # margin around a removed box (covers its border line)

def blank(im, box, fill=None):
    x0, y0, x1, y1 = box
    fill = fill or im.getpixel((x0 - M - 3, y0))
    ImageDraw.Draw(im).rectangle((x0 - M, y0 - M, x1 + M, y1 + M), fill=fill)

def move(im, box, dest):
    x0, y0, x1, y1 = box
    patch = im.crop((x0 - M, y0 - M, x1 + M + 1, y1 + M + 1))
    blank(im, box, (255, 255, 255))
    im.paste(patch, (dest[0] - M, dest[1] - M))

def relabel(im, box, text):
    blank(im, box, (255, 255, 255))
    ImageDraw.Draw(im).text((box[0], box[1] - 14), text, font=BOLD, fill=(0, 0, 0))

def centre(lo, hi, size):
    return int((lo + hi - size) / 2)

# ---- Fig 3: LULC 2018 | LCZ
im = Image.open(SRC / "LCZ new .png").convert("RGB")
blank(im, (1394, 1759, 3431, 2426), (255, 255, 255))                       # descriptive text box
sb = (1394, 1512, 2539, 1729)                                                # scale bar box
move(im, sb, (centre(1394, 3431, sb[2] - sb[0]), centre(1512, 2426, sb[3] - sb[1])))
bgc = im.getpixel((735, 1880))                                               # legend background
d = ImageDraw.Draw(im)
d.rectangle((728, 1806, 1150, 1882), fill=bgc)
d.text((738, 1814), "LULC Bhopal 2018", font=REG, fill=(0, 0, 0))
im.save(OUT / "Fig3_LULC_LCZ.png", dpi=(300, 300))

# ---- Fig 4: six air-quality layers
im = Image.open(SRC / "Air quality parameters (2).png").convert("RGB")
ImageDraw.Draw(im).rectangle((1100, 40, 2330, 215), fill=(255, 255, 255))   # in-map title
blank(im, (123, 1788, 1932, 2031), (255, 255, 255))                          # data text box
sb = (1965, 1828, 2982, 2031)
move(im, sb, (centre(123, 3057, sb[2] - sb[0]), sb[1]))
d = ImageDraw.Draw(im)                                                       # QGIS layer name -> plain label
d.rectangle((134, 2168, 352, 2240), fill=im.getpixel((140, 2160)))
d.text((138, 2180), "Boundary", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 43), fill=(0, 0, 0))
im.save(OUT / "Fig4_AQ_layers.png", dpi=(300, 300))

# ---- Figs 6-8: LCZ-mean maps
spec = [("output result 1.png", "Fig6_LCZmean_SO2_NO2.png", (1066, 1718, 3428, 2118), (1066, 2146, 2306, 2357),
         [((328, 190, 450, 270), "(a)"), ((2040, 195, 2165, 275), "(b)")]),
        ("Output result 2.png", "Fig7_LCZmean_CO_PM25.png", (1109, 1715, 3392, 2092), (1111, 2119, 2351, 2357),
         [((290, 195, 415, 275), "(c)"), ((2060, 195, 2180, 275), "(d)")]),
        ("Output result 3.png", "Fig8_LCZmean_O3_AOD.png", (1167, 1718, 3428, 2118), (1167, 2146, 2407, 2357),
         [((325, 195, 450, 275), "(e)"), ((2050, 190, 2155, 275), "(f)")])]
for src, dst, txt, sb, labels in spec:
    im = Image.open(SRC / src).convert("RGB")
    blank(im, txt, (255, 255, 255))
    move(im, sb, (centre(txt[0], txt[2], sb[2] - sb[0]), centre(1718, 2357, sb[3] - sb[1])))
    for box, t in labels:
        relabel(im, box, t)
    im.save(OUT / dst, dpi=(300, 300))
print("saved Fig3, Fig4, Fig6-8 to", OUT)
