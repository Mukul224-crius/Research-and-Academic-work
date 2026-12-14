"""Cut the individual map frames out of the user's QGIS layout exports (PNG, 3507x2480 px).
Keeps the largest connected map object (raster + boundary outline), makes everything outside
its filled outline transparent (drops panel titles, compass, legends). No pixel inside the map is altered.
Usage: python3 crop_qgis_maps.py <folder with exports>
"""
import sys, pathlib, numpy as np
from PIL import Image
from scipy import ndimage

SRC = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(__file__).resolve().parents[1] / "figures" / "map_panels"; OUT.mkdir(exist_ok=True)

def cut(fname, box, name, blank=None):
    im = Image.open(SRC / fname).convert("RGB")
    if blank:                       # white-out a neighbouring layout item (e.g. scale-bar frame)
        im.paste((255, 255, 255), blank)
    x0, y0, x1, y1 = box
    a = np.asarray(im.crop(box)).astype(int)
    nonwhite = a.min(2) < 200
    lab, n = ndimage.label(ndimage.binary_dilation(nonwhite, iterations=3))
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    main = lab == (np.argmax(sizes) + 1)
    filled = ndimage.binary_fill_holes(main)
    filled = ndimage.binary_dilation(filled, iterations=2)
    ys, xs = np.where(filled)
    pad = 6
    sy0, sy1 = max(ys.min() - pad, 0), ys.max() + pad
    sx0, sx1 = max(xs.min() - pad, 0), xs.max() + pad
    rgba = np.dstack([a, np.where(filled, 255, 0)]).astype(np.uint8)[sy0:sy1, sx0:sx1]
    Image.fromarray(rgba, "RGBA").save(OUT / f"{name}.png")
    print(name, rgba.shape)

AQ = "Air quality parameters (2).png"
jobs = [("LCZ new .png", (60, 90, 1700, 1505), "LULC2018"),
        ("LCZ new .png", (1740, 100, 3480, 1600), "LCZ", (1740, 1512, 2560, 1600)),
        (AQ, (300, 270, 1100, 960), "px_SO2"), (AQ, (1380, 270, 2150, 960), "px_PM25"),
        (AQ, (2360, 290, 3120, 960), "px_O3"), (AQ, (370, 1020, 1120, 1720), "px_NO2"),
        (AQ, (1380, 1040, 2150, 1720), "px_CO"), (AQ, (2370, 1060, 3120, 1720), "px_AOD"),
        ("output result 1.png", (30, 110, 1770, 1690), "avg_SO2"),
        ("output result 1.png", (1765, 120, 3490, 1690), "avg_NO2"),
        ("Output result 2.png", (30, 110, 1790, 1690), "avg_CO"),
        ("Output result 2.png", (1800, 120, 3500, 1690), "avg_PM25"),
        ("Output result 3.png", (30, 110, 1770, 1690), "avg_O3"),
        ("Output result 3.png", (1765, 120, 3490, 1690), "avg_AOD")]
for job in jobs:
    cut(*job)
