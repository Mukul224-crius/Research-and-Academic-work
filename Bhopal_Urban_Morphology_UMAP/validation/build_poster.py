"""
Conference poster for IEEE AGERS 2026, Paper #1571358824.
A0 landscape, journal/graphical-abstract visual style (light background,
muted colorblind-safe palette) matching methodology_dashboard.py.
Text sizes are poster-legible (readable from ~1.5-2 m). The methodology
pipeline figure is embedded directly; the author's own maps/figures/charts
(Fig. 1-4) are left as clearly labeled blank placeholders for the author
to paste in afterward. Content drawn only from the manuscript and the
project's own validation scripts -- nothing fabricated.
"""
import textwrap
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.patches import FancyBboxPatch, Rectangle

FIG_DIR = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/figures"

BG = "#FFFFFF"
INK = "#1B2430"
MUTED = "#5B6B7C"
LINE = "#9FB0C2"
C_DATA = "#2E6E8E"
C_FEAT = "#3D8C86"
C_MODEL = "#A6631B"
C_VALID = "#5E6B8C"
C_OUT = "#1B2430"
PLACEHOLDER_BG = "#F2F6FA"
FONT = "DejaVu Sans"

# A0 portrait proportions (33.1 x 46.8 in) mapped to a 127.3x180 coordinate grid
W, H = 127.3, 180
fig = plt.figure(figsize=(33.1, 46.8), dpi=150)
fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

MARGIN = 4
GUTTER = 3.5
COL_W = (W - 2 * MARGIN - 2 * GUTTER) / 3
COL_X = [MARGIN, MARGIN + COL_W + GUTTER, MARGIN + 2 * (COL_W + GUTTER)]

# ---------------------------------------------------------------------
# helpers -- text-wrap width is derived from the figure's actual
# inch-per-data-unit scale (46.8in / 180 units = 0.26 in/unit =
# 18.72 pt/unit), so it stays correct at ANY font size used below.
# ---------------------------------------------------------------------
FIG_W_IN = 33.1
PT_PER_UNIT = (FIG_W_IN / W) * 72.0
CHAR_WIDTH_PER_PT = 0.50  # average (bold-safe) character width, in points, per pt of fontsize

def wrap_to_width(text, w, fontsize):
    width_per_char_units = (CHAR_WIDTH_PER_PT * fontsize) / PT_PER_UNIT
    max_chars = max(8, int(w / width_per_char_units))
    return textwrap.wrap(text, width=max_chars)

def heading_box(x, y_top, w, color, title, bullets, title_size=20, body_size=17, bullet_gap=None):
    """Draws a titled bullet panel with the top at y_top; returns new cursor y (bottom)."""
    pad = 1.8
    bullet_gap = bullet_gap or (body_size / PT_PER_UNIT) * 1.32
    title_gap = (title_size / PT_PER_UNIT) * 1.3
    title_lines = wrap_to_width(title, w - 2 * pad, title_size)
    lines = []
    for b in bullets:
        wrapped = wrap_to_width(b, w - 2 * pad - 2.2, body_size)
        for i, ln in enumerate(wrapped):
            lines.append(("▪  " if i == 0 else "    ") + ln)
    h_title = len(title_lines) * title_gap + 0.6
    h_body = len(lines) * bullet_gap
    h = pad + h_title + 1.0 + h_body + pad
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.4,rounding_size=1.0",
                                 linewidth=1.6, edgecolor=color, facecolor="white", zorder=3))
    ty = y_top - pad - title_size / PT_PER_UNIT
    for ln in title_lines:
        ax.text(x + pad, ty, ln, color=color, fontsize=title_size, weight="bold", ha="left", va="top", family=FONT)
        ty -= title_gap
    ty -= 1.0
    for ln in lines:
        ax.text(x + pad, ty, ln, color=INK, fontsize=body_size, ha="left", va="top", family=FONT)
        ty -= bullet_gap
    return y_bottom

def placeholder_box(x, y_top, w, h, color, label, sublabel=""):
    """Blank, clearly labeled box for the author to paste their own figure into."""
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.4,rounding_size=1.0",
                                 linewidth=2.0, edgecolor=color, facecolor=PLACEHOLDER_BG,
                                 linestyle=(0, (6, 4)), zorder=3))
    cy = y_bottom + h / 2
    ax.text(x + w / 2, cy + (1.6 if sublabel else 0), label, color=color, fontsize=16.5, weight="bold",
            ha="center", va="center", family=FONT)
    if sublabel:
        for i, ln in enumerate(wrap_to_width(sublabel, w - 4, 13)):
            ax.text(x + w / 2, cy - 1.8 - i * 1.7, ln, color=MUTED, fontsize=13, style="italic",
                    ha="center", va="center", family=FONT)
    return y_bottom

def image_box(x, y_top, w, color, img_path, caption, max_h=None):
    img = mpimg.imread(img_path)
    ih, iw = img.shape[0], img.shape[1]
    h = w * (ih / iw)
    if max_h and h > max_h:
        h = max_h
        w_used = h * (iw / ih)
        x_off = (w - w_used) / 2
    else:
        w_used = w
        x_off = 0
    y_bottom_img = y_top - h
    ax.imshow(img, extent=(x + x_off, x + x_off + w_used, y_bottom_img, y_top), zorder=3, aspect="auto")
    ax.add_patch(Rectangle((x + x_off, y_bottom_img), w_used, h, fill=False, edgecolor=LINE, linewidth=1.2, zorder=4))
    cap_lines = wrap_to_width(caption, w, 13)
    ty = y_bottom_img - 1.6
    for ln in cap_lines:
        ax.text(x + w / 2, ty, ln, color=MUTED, fontsize=13, style="italic", ha="center", va="top", family=FONT)
        ty -= 1.9
    return ty - 0.8

# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
HEADER_H = 18.5
header_y0 = H - HEADER_H
ax.add_patch(Rectangle((0, header_y0), W, HEADER_H, facecolor="#0B2436", edgecolor="none", zorder=1))

ax.add_patch(FancyBboxPatch((MARGIN, header_y0 + 3.5), 15, 11.5, boxstyle="round,pad=0.3,rounding_size=0.8",
                             linewidth=1.2, edgecolor="#9FC3E8", facecolor="#13344A", zorder=2))
ax.text(MARGIN + 7.5, header_y0 + 9.25, "IGNTU\nLOGO", color="#CFE2F3", fontsize=14, weight="bold", ha="center", va="center", family=FONT)

ax.add_patch(FancyBboxPatch((W - MARGIN - 15, header_y0 + 3.5), 15, 11.5, boxstyle="round,pad=0.3,rounding_size=0.8",
                             linewidth=1.2, edgecolor="#9FC3E8", facecolor="#13344A", zorder=2))
ax.text(W - MARGIN - 7.5, header_y0 + 10.6, "IEEE", color="white", fontsize=17, weight="bold", ha="center", va="center", family=FONT)
ax.text(W - MARGIN - 7.5, header_y0 + 7.4, "AGERS 2026", color="#CFE2F3", fontsize=13, weight="bold", ha="center", va="center", family=FONT)
ax.text(W - MARGIN - 7.5, header_y0 + 4.8, "[insert official logo]", color="#7FA5C7", fontsize=9.5, style="italic", ha="center", va="center", family=FONT)

title_text = ("Machine Learning-Based Urban Morphological Signature Mapping Using Open Building\n"
              "Footprints and UMAP Clustering: A Grid-Based Assessment in Bhopal City, India")
ax.text(W / 2, header_y0 + 16.3, title_text, color="white", fontsize=27, weight="bold",
        ha="center", va="top", family=FONT, linespacing=1.32)
ax.text(W / 2, header_y0 + 6.9,
        "Mukul Maravi   •   Dr. Janki Prasad   •   Bikash Das (IEEE Member)",
        color="#D7E6F5", fontsize=19, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 + 4.3,
        "Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India",
        color="#9FC3E8", fontsize=14.5, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 + 1.8,
        "IEEE AGERS 2026  —  Paper #1571358824  —  research.mukul.maravi@igntu.ac.in",
        color="#7FA5C7", fontsize=13, ha="center", va="top", family=FONT, style="italic")

# ---------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------
FOOTER_H = 18.5
ax.add_patch(Rectangle((0, 0), W, FOOTER_H, facecolor="#F4F7FA", edgecolor="none", zorder=1))
ax.plot([0, W], [FOOTER_H, FOOTER_H], color=LINE, linewidth=1.2)

refs = [
    "[1] Jochem et al. Environ. Plan. B 2021, 48, 1161–1179.",
    "[2] McInnes, Healy & Melville. UMAP. arXiv:1802.03426, 2018.",
    "[3] Anselin. LISA. Geogr. Anal. 1995, 27, 93–115.",
    "[4] Marconcini et al. WSF 2015. Sci. Data 2020, 7, 242.",
    "[5] MacQueen. K-Means. 1967.",
    "[7] Rousseeuw. Silhouettes. 1987, 20, 53–65.",
    "[8] Davies & Bouldin. IEEE TPAMI 1979, 1, 224–227.",
    "[9] Sirko et al. Open Buildings. arXiv:2107.12283, 2021.",
    "[12] Moran. Biometrika 1950, 37, 17–23.",
]
ax.text(MARGIN, FOOTER_H - 2.6, "REFERENCES (selected)", color=C_DATA, fontsize=18, weight="bold",
        ha="left", va="top", family=FONT)
ty0 = FOOTER_H - 5.4
col_split = 5
for i, r in enumerate(refs):
    cx = MARGIN if i < col_split else MARGIN + COL_W + GUTTER
    cy = ty0 - (i if i < col_split else i - col_split) * 1.95
    ax.text(cx, cy, r, color=INK, fontsize=13.5, ha="left", va="top", family=FONT)

ack_x = MARGIN + 2 * (COL_W + GUTTER)
ax.text(ack_x, FOOTER_H - 2.6, "ACKNOWLEDGMENTS", color=C_DATA, fontsize=18, weight="bold",
        ha="left", va="top", family=FONT)
ack_text = ("The authors thank the GIS Lab, Department of Geography, Faculty of Earth Science, IGNTU, "
            "and the developers of the Google Research Open Buildings and World Settlement Footprint "
            "datasets for making them openly available.")
for i, ln in enumerate(wrap_to_width(ack_text, COL_W, 13.5)):
    ax.text(ack_x, FOOTER_H - 5.4 - i * 1.95, ln, color=INK, fontsize=13.5, ha="left", va="top", family=FONT)
ax.text(ack_x, FOOTER_H - 13.8,
        "Full paper, supplementary data and code available on request from the corresponding author.",
        color=MUTED, fontsize=12, style="italic", ha="left", va="top", family=FONT)

# ---------------------------------------------------------------------
# Methodology Pipeline Overview -- full-width, embedded directly
# ---------------------------------------------------------------------
BODY_TOP = header_y0 - 2.2
meth_img = mpimg.imread(f"{FIG_DIR}/methodology_dashboard_fullHD.png")
ih, iw = meth_img.shape[0], meth_img.shape[1]
meth_h = 42.0
meth_w = meth_h * (iw / ih)
meth_x = (W - meth_w) / 2
meth_y_bottom = BODY_TOP - meth_h
ax.imshow(meth_img, extent=(meth_x, meth_x + meth_w, meth_y_bottom, BODY_TOP), zorder=3, aspect="auto")
ax.add_patch(Rectangle((meth_x, meth_y_bottom), meth_w, meth_h, fill=False, edgecolor=LINE, linewidth=1.3, zorder=4))

# ---------------------------------------------------------------------
# Body columns
# ---------------------------------------------------------------------
COLS_TOP = meth_y_bottom - 2.6
BODY_BOTTOM = FOOTER_H + 2.5

# ---- Column 1: Abstract, Introduction, placeholder for Fig. 1 ----
x = COL_X[0]
y = COLS_TOP
y = heading_box(x, y, COL_W, C_DATA, "Abstract", [
    "A machine-learning framework integrating Open Building Footprints (143,864 structures) and World "
    "Settlement Footprint data across a 1 km grid (495 cells) in Bhopal, India — deriving six urban "
    "morphological signatures via UMAP and K-Means, validated with cluster-internal indices and global/local Moran's I.",
], title_size=21, body_size=16)
y -= 2.2
y = heading_box(x, y, COL_W, C_DATA, "1. Introduction", [
    "India's urban population: 31.8% (2011) → 38.2% by 2036, concentrated in understudied Tier-II/III cities.",
    "LULC tells you land-use category — not building density, footprint size, or spatial variability.",
    "Bhopal lacks a quantitative, grid-based characterization of its morphological heterogeneity.",
])
y -= 2.2
y = placeholder_box(x, y, COL_W, 26, C_DATA, "PASTE FIG. 1 HERE",
                     "1 km grid, WSF mask, and OBF footprints integrated in QGIS")

# ---- Column 2: Study Area & Data, Six Signatures, placeholders for Fig. 2 & 3 ----
x = COL_X[1]
y = COLS_TOP
y = heading_box(x, y, COL_W, C_FEAT, "2. Study Area & Data", [
    "Bhopal Municipal Corporation (~411 km²); 1 km × 1 km grid, UTM 43N, 495 cells.",
    "OBF v3 (Google Research, via GEE): 143,864 building polygons. WSF 2015 (DLR, 10 m): complementary mask.",
    "423/495 cells populated; 72 boundary cells zero-filled, not discarded.",
], title_size=21, body_size=16)
y -= 2.2
y = placeholder_box(x, y, COL_W, 16, C_FEAT, "PASTE FIG. 2 HERE", "UMAP projection of the six signature clusters")
y -= 2.2
y = heading_box(x, y, COL_W, C_MODEL, "3. Six Morphological Signatures", [
    "Open Land/Water, Sparse Peri-Urban, Low- and Medium-Density Residential.",
    "Urban Core / High-Intensity Built-Up: highest mean building count (962/cell) and density (0.32).",
    "Compact Urban Fabric: largest (417 m²) and most variable (SD 736 m²) footprint size.",
])
y -= 2.2
y = placeholder_box(x, y, COL_W, 20, C_MODEL, "PASTE FIG. 3 HERE", "Cluster profile dashboard (building count, density, footprint area by cluster)")

# ---- Column 3: Validity, Spatial validation, placeholder for Fig. 4, Conclusion ----
x = COL_X[2]
y = COLS_TOP
y = heading_box(x, y, COL_W, C_VALID, "4. Cluster Validity", [
    "Silhouette / Davies-Bouldin: UMAP space 0.567 / 0.554; raw indicator space 0.229 / 1.090 (reported transparently).",
    "k=6 is not silhouette-optimal (k=9/10 score higher) — chosen for typological interpretability.",
    "Stability: 10 seeds + 9 UMAP settings, mean ARI ≈ 0.78–0.79.",
], title_size=21, body_size=16)
y -= 2.2
y = heading_box(x, y, COL_W, C_VALID, "5. Spatial Autocorrelation", [
    "Global Moran's I: I = 0.432, p = 0.001 (999-permutation) — strong, significant spatial structure.",
    "62.5% of the Urban Core cluster overlaps the significant LISA High-High hotspot — the strongest validation result.",
])
y -= 2.2
y = placeholder_box(x, y, COL_W, 20, C_VALID, "PASTE FIG. 4 HERE", "Local Moran's I (LISA) cluster map of the Urban Morphological Index")
y -= 2.2
y = heading_box(x, y, COL_W, C_OUT, "6. Limitations & Conclusion", [
    "250 m grid and independent ground-truth validation not tested this round — priority future work.",
    "A replicable, low-cost framework designed for extension to other data-scarce Indian cities.",
], title_size=21, body_size=16)

plt.savefig(f"{FIG_DIR}/AGERS2026_Poster_A0.png", dpi=150, facecolor=BG)
plt.savefig(f"/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/AGERS2026_Poster_A0.pdf", dpi=150, facecolor=BG)
print("done")
