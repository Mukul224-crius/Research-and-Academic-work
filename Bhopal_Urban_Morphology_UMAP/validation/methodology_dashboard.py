"""
Methodology pipeline figure, redesigned in the style of a journal graphical
abstract / methods figure (Nature / MDPI / Elsevier conventions): light
background, muted colorblind-safe palette, flat line-art icons, generous
whitespace, no large text blocks, text wrapped and boxes auto-sized so
nothing overflows.
"""
import textwrap
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle, Polygon, Wedge
from matplotlib.lines import Line2D

# ---- palette: muted, colorblind-safe, print-journal style ----
BG = "#FFFFFF"
INK = "#1B2430"          # near-black for text
MUTED = "#5B6B7C"         # secondary text / captions
LINE = "#C9D2DC"          # neutral box borders / connectors
GROUP_BG = "#F4F7FA"      # faint group panel background

C_DATA = "#2E6E8E"        # slate blue  - data
C_FEAT = "#3D8C86"        # teal        - feature engineering
C_MODEL = "#A6631B"       # ochre/amber - modelling (UMAP/K-Means)
C_VALID = "#5E6B8C"       # indigo-gray - validation
C_OUT = "#1B2430"         # ink         - output

FONT = "DejaVu Sans"

fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 192)
ax.set_ylim(0, 108)
ax.axis("off")

# ---------------------------------------------------------------------
# text wrapping + auto-sized box helper
# ---------------------------------------------------------------------
CHAR_W_TITLE = 0.95   # approx width (in grid units) per character at title size
CHAR_W_BODY = 0.80

def wrap(text, width_units, char_w):
    max_chars = max(10, int(width_units / char_w))
    return textwrap.wrap(text, width=max_chars)

def icon_badge(cx, cy, r, color, kind):
    """Simple flat line-art icon inside a circular badge."""
    ax.add_patch(Circle((cx, cy), r, facecolor="white", edgecolor=color, linewidth=1.8, zorder=5))
    lw = 1.6
    if kind == "data":
        # stacked database cylinder
        for dy in (-0.45, 0, 0.45):
            ax.add_patch(mpatches.Ellipse((cx, cy + dy * r), r * 1.1, r * 0.35, facecolor="none", edgecolor=color, linewidth=lw, zorder=6))
        ax.plot([cx - r * 0.55, cx - r * 0.55], [cy - 0.45 * r, cy + 0.45 * r], color=color, linewidth=lw, zorder=6)
        ax.plot([cx + r * 0.55, cx + r * 0.55], [cy - 0.45 * r, cy + 0.45 * r], color=color, linewidth=lw, zorder=6)
    elif kind == "grid":
        s = r * 0.8
        for i in (-1, 0, 1):
            ax.plot([cx - s, cx + s], [cy + i * s / 1.5, cy + i * s / 1.5], color=color, linewidth=lw, zorder=6)
            ax.plot([cx + i * s / 1.5, cx + i * s / 1.5], [cy - s, cy + s], color=color, linewidth=lw, zorder=6)
    elif kind == "sigma":
        ax.text(cx, cy, "Σ", color=color, fontsize=r * 16, ha="center", va="center", weight="bold", zorder=6)
    elif kind == "normalize":
        ax.text(cx, cy, "Z", color=color, fontsize=r * 14, ha="center", va="center", weight="bold", family="monospace", zorder=6)
    elif kind == "scatter":
        import numpy as np
        rng = np.random.default_rng(3)
        pts = rng.uniform(-0.6, 0.6, size=(7, 2)) * r
        ax.scatter(cx + pts[:, 0], cy + pts[:, 1], s=14, color=color, zorder=6)
    elif kind == "cluster":
        import numpy as np
        centers = [(-0.35, 0.25), (0.35, 0.15), (0, -0.4)]
        for i, (dx, dy) in enumerate(centers):
            ax.add_patch(Circle((cx + dx * r, cy + dy * r), r * 0.32, facecolor=color, edgecolor="none", alpha=0.85, zorder=6))
    elif kind == "check_ruler":
        ax.plot([cx - 0.5 * r, cx - 0.1 * r, cx + 0.55 * r], [cy - 0.05 * r, cy - 0.45 * r, cy + 0.45 * r], color=color, linewidth=lw * 1.3, zorder=6, solid_capstyle="round")
    elif kind == "map_pin":
        pin = Polygon([(cx - 0.4 * r, cy + 0.15 * r), (cx + 0.4 * r, cy + 0.15 * r), (cx, cy - 0.55 * r)], closed=True, facecolor="none", edgecolor=color, linewidth=lw, zorder=6)
        ax.add_patch(pin)
        ax.add_patch(Circle((cx, cy + 0.35 * r), r * 0.38, facecolor="none", edgecolor=color, linewidth=lw, zorder=6))
    elif kind == "flag":
        ax.plot([cx - 0.3 * r, cx - 0.3 * r], [cy - 0.5 * r, cy + 0.5 * r], color=color, linewidth=lw, zorder=6)
        ax.add_patch(Polygon([(cx - 0.3 * r, cy + 0.5 * r), (cx + 0.5 * r, cy + 0.25 * r), (cx - 0.3 * r, cy)], closed=True, facecolor=color, edgecolor="none", alpha=0.9, zorder=6))

def box(x, y, w, color, title, lines, icon_kind=None, title_size=13.5, body_size=11, min_h=15):
    """Auto-sized rounded box; returns (x, y, w, h) actually used (y is BOTTOM)."""
    pad_top = 3.0
    title_lines = wrap(title, w - 3.0, CHAR_W_TITLE / title_size * 13.5)
    body_wrapped = []
    for ln in lines:
        body_wrapped.extend(wrap(ln, w - 3.0, CHAR_W_BODY / body_size * 11)) if False else None
    # simpler: wrap each line independently at body width
    body_wrapped = []
    for ln in lines:
        body_wrapped.extend(textwrap.wrap(ln, width=max(14, int((w - 3.2) / 0.62))))
    icon_h = 10 if icon_kind else 0
    content_h = pad_top + icon_h + len(title_lines) * 2.0 + 1.2 + len(body_wrapped) * 1.85 + 2.2
    h = max(min_h, content_h)

    b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.8",
                        linewidth=1.3, edgecolor=color, facecolor="white", zorder=3)
    ax.add_patch(b)
    top = y + h
    if icon_kind:
        icon_badge(x + w / 2, top - icon_h / 2 - 1.0, 3.6, color, icon_kind)
    ty = top - pad_top - icon_h
    for ln in title_lines:
        ax.text(x + w / 2, ty, ln, color=INK, fontsize=title_size, weight="bold", ha="center", va="top", family=FONT)
        ty -= 2.0
    ty -= 0.8
    for ln in body_wrapped:
        ax.text(x + w / 2, ty, ln, color=MUTED, fontsize=body_size, ha="center", va="top", family=FONT)
        ty -= 1.85
    return (x, y, w, h)

def arrow(p1, p2, color=LINE, lw=2.2):
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14,
                         linewidth=lw, color=color, zorder=2, shrinkA=1, shrinkB=1,
                         connectionstyle="arc3,rad=0.0")
    ax.add_patch(a)

def step_badge(x, y, n, color):
    ax.add_patch(Circle((x, y), 2.0, facecolor=color, edgecolor="none", zorder=7))
    ax.text(x, y, str(n), color="white", fontsize=12, weight="bold", ha="center", va="center", zorder=8, family=FONT)

def section_label(x, y, label, color):
    """Plain italic section label placed in clear whitespace above a row."""
    ax.text(x, y, label, color=color, fontsize=13, weight="bold",
            ha="left", va="bottom", family=FONT, style="italic")
    ax.plot([x, x + 46], [y - 0.8, y - 0.8], color=color, linewidth=1.2, alpha=0.4, zorder=2)

# ---------------------------------------------------------------------
# Title
# ---------------------------------------------------------------------
ax.text(96, 105.5, "Methodology Overview", color=INK, fontsize=24, weight="bold",
        ha="center", va="top", family=FONT)
ax.text(96, 102.2, "Urban Morphological Signature Mapping in Bhopal, India — Open Building Footprints + World Settlement Footprint → UMAP → K-Means → Validation",
        color=MUTED, fontsize=12.5, ha="center", va="top", family=FONT, style="italic")

# ---------------------------------------------------------------------
# Row 1 : Data & feature engineering
# ---------------------------------------------------------------------
section_label(14, 99.0, "DATA & FEATURE ENGINEERING", C_DATA)
row1_y = 72
_, _, w1, h1 = box(8, row1_y, 40, C_DATA, "1. Data Acquisition", [
    "OBF v3 polygons via GEE",
    "143,864 building footprints",
    "WSF 2015 settlement mask (DLR)",
], icon_kind="data")

_, _, w2, h2 = box(54, row1_y, 40, C_DATA, "2. Grid Integration (QGIS)", [
    "1 km × 1 km grid, UTM 43N",
    "495 cells total",
    "423 populated / 72 zero-filled",
], icon_kind="grid")

_, _, w3, h3 = box(100, row1_y, 42, C_FEAT, "3. Field-Level Indicators", [
    "Building count & density (Eq. 1–6)",
    "Mean / max / SD footprint area",
    "OBF%, WSF, UMI, UMIᵥ (Eq. 7–9)",
], icon_kind="sigma")

_, _, w4, h4 = box(148, row1_y, 38, C_FEAT, "4. Standardization", [
    "Z-score across 495 cells (Eq. 12)",
    "5 indicators → feature matrix (n×5)",
], icon_kind="normalize")

arrow((8 + w1, row1_y + h1 / 2), (54, row1_y + h1 / 2), C_DATA)
arrow((54 + w2, row1_y + h2 / 2), (100, row1_y + h3 / 2), C_DATA)
arrow((100 + w3, row1_y + h3 / 2), (148, row1_y + h4 / 2), C_FEAT)

step_badge(8, row1_y + h1 + 1.6, 1, C_DATA)
step_badge(54, row1_y + h2 + 1.6, 2, C_DATA)
step_badge(100, row1_y + h3 + 1.6, 3, C_FEAT)
step_badge(148, row1_y + h4 + 1.6, 4, C_FEAT)

# connector down into row 2
arrow((167, row1_y), (167, 65), C_MODEL)

# ---------------------------------------------------------------------
# Row 2 : UMAP + K-Means
# ---------------------------------------------------------------------
section_label(8, 67.5, "DIMENSIONALITY REDUCTION & CLUSTERING", C_MODEL)
row2_y = 42
_, _, w5, h5 = box(124, row2_y, 62, C_MODEL, "5. UMAP Projection", [
    "n_neighbors=15, min_dist=0.10",
    "n_components=2, metric=Euclidean (Eq. 13)",
    "X(n×5) → Y(n×2) embedding",
], icon_kind="scatter")

_, _, w6, h6 = box(60, row2_y, 56, C_MODEL, "6. K-Means Clustering (k = 6)", [
    "Minimizes within-cluster sum of squares (Eq. 14)",
    "Chosen for typological interpretability,",
    "not statistical optimality (k=9/10 score higher)",
], icon_kind="cluster")

arrow((124, row2_y + h5 / 2), (60 + w6, row2_y + h6 / 2), C_MODEL)
step_badge(124 + w5 / 2 + 0, row2_y + h5 + 1.6, 5, C_MODEL)
step_badge(60 + w6 / 2, row2_y + h6 + 1.6, 6, C_MODEL)

# connector down into validation row
arrow((88, row2_y), (88, 33), C_VALID)
ax.text(88, 34.2, "VALIDATION", color=C_VALID, fontsize=9.5, ha="center", va="center",
        style="italic", family=FONT, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=C_VALID, lw=1.0), zorder=6)

# ---------------------------------------------------------------------
# Row 3 : Validation (two branches)
# ---------------------------------------------------------------------
section_label(8, 37.5, "VALIDATION", C_VALID)
row3_y = 11
_, _, w7, h7 = box(10, row3_y, 82, C_VALID, "7A. Cluster-Internal Validity", [
    "Silhouette + Davies-Bouldin, two feature spaces",
    "k-scan (k=2–10): k=6 not silhouette-optimal",
    "Stability: 10 seeds + 9 UMAP settings (ARI ≈ 0.78–0.79)",
    "Raw-space K-Means baseline: ARI = 0.29 vs. UMAP",
], icon_kind="check_ruler", min_h=24)

_, _, w8, h8 = box(100, row3_y, 82, C_VALID, "7B. Spatial Autocorrelation Validation", [
    "Global Moran's I, rook contiguity: I = 0.432, p = 0.001",
    "Local Moran's I (LISA), KNN k=5, 999-permutation",
    "Urban Core ∩ LISA High-High = 62.5% overlap",
    "(validates the Urban Core cluster specifically)",
], icon_kind="map_pin", min_h=24)

arrow((51, row2_y), (51, row3_y + h7), C_VALID)
arrow((141, row2_y), (141, row3_y + h8), C_VALID)

# ---------------------------------------------------------------------
# Output banner
# ---------------------------------------------------------------------
out_y = 2.6
ax.add_patch(FancyBboxPatch((10, out_y), 172, 4.2, boxstyle="round,pad=0.3,rounding_size=1.5",
                             linewidth=0, facecolor=C_OUT, zorder=4))
ax.text(96, out_y + 2.1, "Output: Six validated Urban Morphological Signatures — a replicable, low-cost framework for other data-scarce Indian cities",
        color="white", fontsize=12.5, weight="bold", ha="center", va="center", family=FONT, zorder=5)

arrow((51, row3_y), (60, out_y + 4.2), C_VALID)
arrow((141, row3_y), (132, out_y + 4.2), C_VALID)

ax.text(96, 0.6, "Source: Maravi, Prasad & Das (2026), IEEE AGERS 2026, Paper #1571358824",
        color=MUTED, fontsize=8.5, ha="center", va="bottom", style="italic", family=FONT)

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
out = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/figures/methodology_dashboard_fullHD.png"
plt.savefig(out, dpi=100, facecolor=BG, bbox_inches=None)
print("Wrote", out)
