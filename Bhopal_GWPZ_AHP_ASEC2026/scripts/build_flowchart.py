"""Figure 1 - methodology flowchart, redrawn as a vector-style figure from the six steps on the authors'
ASEC2026 poster (Data sources -> GIS layer generation -> Reclassification -> AHP weighting -> Raster
calculator -> Area calculation & validation). Weights are the 'Final Weights Used' shown on the poster.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "Fig_methodology_flowchart.png"
INK, INK2, LINE = "#191919", "#555555", "#8c8c8c"
BLUE_F, BLUE_E = "#e3effc", "#257de0"     # data / layers
ORNG_F, ORNG_E = "#fdeadf", "#f47230"     # AHP / overlay
AQUA_F, AQUA_E = "#dcf5ee", "#00a888"     # outputs / validation
GREY_F, GREY_E = "#f1f1f1", "#9c9c9c"     # supporting (not weighted)
plt.rcParams.update({"font.family": "Inter", "font.size": 10.5, "text.color": INK})

fig, ax = plt.subplots(figsize=(12, 7.2), dpi=400)
ax.set_xlim(0, 120); ax.set_ylim(0, 72); ax.axis("off")


def box(x, y, w, h, title, lines, fc, ec, tsize=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h - 2.3, title, ha="center", va="top", fontsize=tsize, weight="semibold")
    ax.text(x + w / 2, y + h - 6.0, "\n".join(lines), ha="center", va="top", fontsize=9.6, color=INK2,
            linespacing=1.45)


def arrow(x0, y0, x1, y1, style="-|>", ls="-", color=LINE):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=14, lw=1.6,
                                 color=color, linestyle=ls, shrinkA=0, shrinkB=0))


def step(x, n, label):
    ax.text(x, 69.5, f"{n}. {label}", ha="center", va="center", fontsize=11.5, weight="bold", color=INK)


# column headers (poster steps)
step(11, 1, "Data sources"); step(33, 2, "GIS layers"); step(55, 3, "Clip & reclassify")
step(76, 4, "AHP weighting"); step(97, 5, "Raster calculator"); step(113.5, 6, "Output")

# 1 data sources
box(1, 48, 20, 17, "Google Earth Engine", ["SRTM DEM (30 m)", "Rainfall data"], BLUE_F, BLUE_E)
box(1, 27, 20, 17, "India-WRIS (GoI)", ["Aquifer type", "Aquifer thickness"], BLUE_F, BLUE_E)
box(1, 5, 20, 18, "Bhuvan–UWIS", ["NRSC–ISRO", "Groundwater levels,", "monitoring stations"], AQUA_F, AQUA_E)

# 2 layers
box(24, 44, 18, 23, "Surface criteria", ["Elevation (DEM)", "Slope (from DEM)", "Distance to drainage",
                                          "Rainfall surface"], BLUE_F, BLUE_E)
box(24, 26, 18, 15, "Hydrogeological", ["Aquifer type", "Aquifer thickness", "(≈1 km cells)"], GREY_F, GREY_E)

# 3 clip & reclassify
box(45, 40, 20, 27, "Clip → Reclassify", ["Clip Raster by Mask", "(city boundary)", "Reclassify by table",
                                           "1 = very low …", "5 = very high"], BLUE_F, BLUE_E)
box(45, 21, 20, 16, "Reclassified 1–5", ["Aquifer type, thickness", "(supporting layers;", "not weighted)"],
    GREY_F, GREY_E, tsize=10.5)

# 4 AHP
box(68, 40, 17, 27, "AHP weights", ["Drainage  0.49", "Slope        0.25", "DEM          0.13",
                                     "Rainfall     0.13", "ΣW = 1.00"], ORNG_F, ORNG_E)
# 5 raster calculator
box(88, 40, 18, 27, "Weighted overlay", ["GWP(x) = Σ Wᵢ·Rᵢ(x)", "0.49 R_D + 0.25 R_S", "+ 0.13 R_DEM",
                                          "+ 0.13 R_P", "→ 5 GWPZ classes"], ORNG_F, ORNG_E)
# 6 outputs
box(108.5, 46, 10.5, 21, "GWPZ map", ["408.25 km²", "area per", "class"], AQUA_F, AQUA_E, tsize=10.5)
box(88, 5, 31, 22, "Evaluation (consistency check)", ["Sample GWPZ class at wells", "Pearson r, Spearman ρ, R²",
                                                       "RMSE, MAE, class-mean depth"], AQUA_F, AQUA_E)

# arrows
arrow(21.3, 56.5, 23.7, 56.5)                      # GEE -> surface
arrow(21.3, 35.5, 23.7, 33.5)                      # WRIS -> hydro
arrow(42.3, 55.5, 44.7, 55.5)                      # surface -> clip
arrow(42.3, 31.0, 44.7, 29.0)                      # hydro -> reclass supporting
arrow(65.3, 55.5, 67.7, 55.5)                      # clip -> AHP
arrow(85.3, 55.5, 87.7, 55.5)                      # AHP -> overlay
arrow(106.3, 56.5, 108.2, 56.5)                    # overlay -> map
arrow(113.7, 45.7, 113.7, 27.3)                    # map -> evaluation
arrow(21.3, 10.0, 87.7, 10.0)                      # wells -> evaluation
ax.text(54.5, 11.6, "independent groundwater-level observations (Jan., pre-monsoon, Nov. 2022)", ha="center",
        fontsize=9.4, color=INK2)

fig.savefig(OUT, dpi=400, facecolor="white", bbox_inches="tight", pad_inches=0.08)
print("saved", OUT)
