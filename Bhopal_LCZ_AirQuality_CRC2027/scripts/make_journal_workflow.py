"""Workflow diagram for the Discover Geoscience manuscript (figures/journal/Fig_workflow.png, 600 dpi).
Top-down stages: inputs -> Google Earth Engine -> QGIS -> Python statistics -> outputs.
"""
import pathlib, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "figures/journal"; OUT.mkdir(parents=True, exist_ok=True)
INK, INK2 = "#191919", "#555555"
FILL = {"in": "#e8f0fb", "gee": "#fdf1e3", "qgis": "#e9f6ee", "py": "#f3ecfa", "out": "#f2f2f2"}
EDGE = {"in": "#1757ac", "gee": "#b35f00", "qgis": "#1e7d45", "py": "#6a3fb0", "out": "#444444"}
plt.rcParams.update({"font.family": "DejaVu Sans"})
FS, FT = 7.0, 7.6

fig, ax = plt.subplots(figsize=(7.2, 7.4))
ax.set_xlim(0, 100); ax.set_ylim(0, 103); ax.axis("off")

def rbox(x, y, w, h, kind):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1.0",
                                fc=FILL[kind], ec=EDGE[kind], lw=0.9))

def arrow(x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=10,
                                 color=INK2, lw=1.0, shrinkA=0, shrinkB=0))

# ---- 1 inputs (3 x 2)
ax.text(0.5, 102.5, "1  Inputs (all 2018 or nominal 2018)", fontsize=8.4, fontweight="bold", va="top")
ins = [("Global LCZ map", "LCZ_Filter band, ~100 m\n(Demuzere et al. 2022)"),
       ("Esri Sentinel-2 LULC", "10 m annual land cover\n(Karra et al. 2021)"),
       ("Sentinel-5P TROPOMI L3", "NO₂, CO, SO₂, O₃ columns\nJul 2018–Jun 2019"),
       ("WashU ACAG PM₂.₅", "satellite-derived surface\nPM₂.₅, annual 2018"),
       ("MODIS MAIAC MCD19A2", "AOD 550 nm, 2018,\nbest-quality retrievals"),
       ("MPPCB manual stations", "six sites, 24 h samples,\nFeb and Sep 2018")]
w, h = 32.2, 11.0
for i, (t, d) in enumerate(ins):
    x = 0.5 + (i % 3) * (w + 1.2); y = 97.5 - h - (i // 3) * (h + 1.6)
    rbox(x, y, w, h, "in")
    ax.text(x + 1.2, y + h - 1.4, t, fontsize=FT, fontweight="bold", color=EDGE["in"], va="top")
    ax.text(x + 1.2, y + h - 4.9, d, fontsize=FS, color=INK, va="top", linespacing=1.3)

def stage(y, h, kind, label, col1, col2):
    rbox(0.5, y, 99, h, kind)
    ax.text(1.7, y + h - 1.4, label, fontsize=FT + 0.6, fontweight="bold", color=EDGE[kind], va="top")
    for x, lines in ((1.7, col1), (51.0, col2)):
        ax.text(x, y + h - 5.4, "\n".join("• " + l for l in lines), fontsize=FS, color=INK,
                va="top", linespacing=1.45)

stage(56.0, 15.0, "gee", "2  Google Earth Engine: harmonise and summarise",
      ["monthly means → equal-weight synthetic annual", "SO₂: 9 valid months (Oct 2018–Jun 2019)",
       "AOD: best-quality QA, water bodies masked"],
      ["reproject to WGS 84 / UTM 43N (EPSG:32643)", "bilinear resampling to a common 100 m grid",
       "per-LCZ mean, SD and cell count (41,982 cells)"])
stage(37.5, 15.0, "qgis", "3  QGIS 3.44: clip, tabulate and map",
      ["clip all layers with the study-boundary mask", "LCZ (nearest neighbour): 95.16 m cells, 411.49 km²",
       "unique-values reports for LCZ and LULC"],
      ["pixel maps with a 2–98% colour stretch", "LCZ-average maps (table join, Jenks breaks)",
       "standard LCZ and Esri LULC colour keys"])
stage(19.0, 15.0, "py", "4  Python: statistics",
      ["class areas and shares (Eqs 1–2)", "Shannon H, evenness J, Gini–Simpson D, Hill N₁, N₂",
       "LCZ–LULC overlap O and Jensen–Shannon divergence"],
      ["area-weighted LCZ means and % departures", "η² (between-class share) and built−natural d",
       "station monthly means against NAAQS limits"])
rbox(0.5, 0.5, 99, 15.0, "out")
ax.text(1.7, 14.1, "5  Outputs", fontsize=FT + 0.6, fontweight="bold", color=EDGE["out"], va="top")
ax.text(1.7, 9.1, "• LCZ and LULC composition   • six pollutant surfaces   • LCZ-average pollutant maps\n"
        "• LCZ air-quality profiles and fingerprints   • explanatory power   • ground-station context\n"
        "• planning reading for SDG 11.6 (urban air quality) and 11.3/11.7 (urban form, open space)",
        fontsize=FS, color=INK, va="top", linespacing=1.45)

for y0, y1 in ((73.0, 71.3), (55.8, 52.8), (37.3, 34.3), (18.8, 15.8)):
    arrow(50, y0, 50, y1)
fig.savefig(OUT / "Fig_workflow.png", dpi=600, bbox_inches="tight", facecolor="white")
print("saved", OUT / "Fig_workflow.png")
