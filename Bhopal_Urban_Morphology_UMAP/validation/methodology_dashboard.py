"""
Methodology pipeline dashboard for the AGERS 2026 UMAP paper presentation.
Advanced scientific / ML-style flow diagram, full-HD export (1920x1080 @150 dpi
upscale equiv., saved at 1920x1080 px, 300 dpi for crisp text on a projector).
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.path import Path
import matplotlib.patheffects as pe

# ---- palette (dark, scientific/ML dashboard) ----
BG = "#0B1220"
PANEL = "#121B2E"
GRID = "#1E2A42"
TEXT = "#E8EEF9"
MUTED = "#8CA0C4"
C_DATA = "#3DA5FF"      # data acquisition - blue
C_FEAT = "#33D1C9"      # feature engineering - teal
C_STD = "#8E7CFF"       # standardization - violet
C_UMAP = "#FFB347"      # UMAP - amber
C_CLUSTER = "#FF5C8A"   # clustering - pink/red
C_VALID1 = "#5CE1A8"    # internal validation - green
C_VALID2 = "#FFD15C"    # spatial validation - yellow
C_OUT = "#FFFFFF"       # output

fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 192)
ax.set_ylim(0, 108)
ax.axis("off")

def box(x, y, w, h, color, title, lines, fontsize_title=13, fontsize_body=10.5, title_color=None):
    b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=2.2",
                        linewidth=1.6, edgecolor=color, facecolor=PANEL, zorder=3)
    ax.add_patch(b)
    tc = title_color or color
    ax.text(x + w / 2, y + h - 3.4, title, color=tc, fontsize=fontsize_title, weight="bold",
            ha="center", va="top", family="DejaVu Sans")
    ty = y + h - 7.2
    for ln in lines:
        ax.text(x + w / 2, ty, ln, color=TEXT, fontsize=fontsize_body, ha="center", va="top",
                family="DejaVu Sans")
        ty -= 3.9
    return (x, y, w, h)

def arrow(x1, y1, x2, y2, color=MUTED, lw=2.0, style="-|>"):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=16,
                         linewidth=lw, color=color, zorder=2, shrinkA=2, shrinkB=2)
    ax.add_patch(a)

def connector_label(x, y, text, color):
    ax.text(x, y, text, color=color, fontsize=9.5, ha="center", va="center",
            style="italic", family="DejaVu Sans",
            bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec=color, lw=1.0))

# ---- title ----
ax.text(96, 104, "URBAN MORPHOLOGICAL SIGNATURE MAPPING — METHODOLOGY PIPELINE", color=TEXT,
        fontsize=21, weight="bold", ha="center", va="top")
ax.text(96, 100.3, "Open Building Footprints (OBF) + World Settlement Footprint (WSF) → UMAP → K-Means → Validation  |  Bhopal, India",
        color=MUTED, fontsize=12.5, ha="center", va="top", style="italic")

row1_y = 82
row2_y = 60
row3_y = 38
row4_y = 14

# Row 1: Data acquisition -> Grid integration -> Field indicators
box(6, row1_y, 40, 16, C_DATA, "1. DATA ACQUISITION", [
    "OBF v3 polygons (GEE)",
    "143,864 building footprints",
    "WSF 2015 settlement mask",
    "(DLR, 10 m resolution)",
])
box(52, row1_y, 40, 16, C_DATA, "2. GRID INTEGRATION (QGIS)", [
    "1 km × 1 km analytical grid",
    "495 cells, UTM Zone 43N",
    "423 populated / 72 zero-filled",
    "“intersects” spatial join",
])
box(98, row1_y, 42, 16, C_FEAT, "3. FIELD-LEVEL INDICATORS (Eq. 1–9)", [
    "Building count & density",
    "Mean / Max / SD footprint area",
    "OBF%, WSF, UMI, UMIᵥ indices",
])
box(146, row1_y, 40, 16, C_STD, "4. STANDARDIZATION (Eq. 12)", [
    "Z-score across 495 cells",
    "5 indicators → standardized",
    "feature matrix (n×5)",
])

arrow(46, row1_y + 8, 52, row1_y + 8, C_DATA)
arrow(92, row1_y + 8, 98, row1_y + 8, C_DATA)
arrow(140, row1_y + 8, 146, row1_y + 8, C_FEAT)

# connector down to row 2
arrow(166, row1_y, 166, row2_y + 16, C_STD)

# Row 2: UMAP -> KMeans
box(126, row2_y, 60, 16, C_UMAP, "5. UMAP PROJECTION (Eq. 13)", [
    "n_neighbors=15, min_dist=0.10",
    "n_components=2, metric=Euclidean",
    "X(n×5) → Y(n×2) embedding",
])
box(66, row2_y, 54, 16, C_CLUSTER, "6. K-MEANS CLUSTERING (Eq. 14)", [
    "k = 6 (typologically justified,",
    "not silhouette-optimal — k=9/10 score higher)",
    "Six urban morphological signatures",
])
arrow(126, row2_y + 8, 120, row2_y + 8, C_UMAP)

# connector down to row 3 (two validation branches)
arrow(93, row2_y, 93, row3_y + 16, C_CLUSTER)
connector_label(93, (row2_y + row3_y + 16) / 2 + 1, "VALIDATION", C_CLUSTER)

# Row 3: two validation branches
box(10, row3_y, 72, 16, C_VALID1, "7A. CLUSTER-INTERNAL VALIDITY", [
    "Silhouette + Davies-Bouldin, 2 feature spaces",
    "k-scan (k=2–10): k=6 not optimal",
    "Stability: 10 seeds + 9 UMAP hyperparams (ARI≈0.78–0.79)",
    "Raw-space K-Means baseline (ARI=0.29 vs UMAP)",
])
box(94, row3_y, 72, 16, C_VALID2, "7B. SPATIAL AUTOCORRELATION VALIDATION", [
    "Global Moran's I, rook contiguity: I=0.432, p=0.001",
    "Local Moran's I (LISA), KNN k=5, 999-permutation",
    "Urban Core cluster ∩ LISA High-High = 62.5% overlap",
    "(validates Urban Core cluster specifically)",
])

# connector down to row 4 (output)
arrow(46, row3_y, 46, row4_y + 16, C_VALID1)
arrow(130, row3_y, 130, row4_y + 16, C_VALID2)

# Row 4: Output
box(28, row4_y, 136, 16, "#FFFFFF", "8. OUTPUT", [
    "Six validated Urban Morphological Signatures (Open Land/Water, Sparse Peri-Urban,",
    "Low-/Medium-Density Residential, Urban Core/High-Intensity Built-Up, Compact Urban Fabric)",
    "— replicable, low-cost framework designed for extension to other data-scarce Indian cities",
], fontsize_title=14, title_color="#FFFFFF")

# footer
ax.text(96, 3, "Source: Maravi, Prasad & Das (2026), IEEE AGERS 2026, Paper #1571358824",
        color=MUTED, fontsize=9.5, ha="center", va="bottom", style="italic")

plt.tight_layout()
out = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/figures/methodology_dashboard_fullHD.png"
plt.savefig(out, dpi=100, facecolor=BG, bbox_inches="tight", pad_inches=0.3)
print("Wrote", out)
