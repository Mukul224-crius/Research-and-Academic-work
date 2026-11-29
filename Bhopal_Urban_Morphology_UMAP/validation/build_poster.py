"""
Conference poster for IEEE AGERS 2026, Paper #1571358824.
A0 landscape, journal/graphical-abstract visual style (light background,
muted colorblind-safe palette, flat icons) matching methodology_dashboard.py.
Content drawn only from the manuscript, supplementary file and the
project's own figures -- nothing fabricated.
"""
import textwrap
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle

FIG_DIR = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/figures"

BG = "#FFFFFF"
INK = "#1B2430"
MUTED = "#5B6B7C"
LINE = "#C9D2DC"
C_DATA = "#2E6E8E"
C_FEAT = "#3D8C86"
C_MODEL = "#A6631B"
C_VALID = "#5E6B8C"
C_OUT = "#1B2430"
FONT = "DejaVu Sans"

# A0 landscape proportions (46.8 x 33.1 in) mapped to a 180x127.3 coordinate grid
W, H = 180, 127.3
fig = plt.figure(figsize=(46.8, 33.1), dpi=150)
fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

MARGIN = 4
GUTTER = 3
COL_W = (W - 2 * MARGIN - 2 * GUTTER) / 3
COL_X = [MARGIN, MARGIN + COL_W + GUTTER, MARGIN + 2 * (COL_W + GUTTER)]

# ---------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------
CHAR_WIDTH_PER_PT = 0.46 / 12.5  # empirically calibrated data-units per (char * fontsize-pt)

def wrap_to_width(text, w, fontsize):
    width_per_char = CHAR_WIDTH_PER_PT * fontsize
    max_chars = max(10, int(w / width_per_char))
    return textwrap.wrap(text, width=max_chars)

def heading_box(x, y_top, w, color, title, bullets, title_size=15, body_size=12.5, bullet_gap=1.55):
    """Draws a titled bullet panel with the top at y_top; returns new cursor y (bottom)."""
    pad = 1.6
    title_lines = wrap_to_width(title, w - 2 * pad, title_size)
    lines = []
    for b in bullets:
        wrapped = textwrap.wrap(b, width=max(16, int((w - 2 * pad) / 0.46)))
        for i, ln in enumerate(wrapped):
            lines.append(("▪ " if i == 0 else "   ") + ln)
    h_title = len(title_lines) * 1.9 + 1.0
    h_body = len(lines) * bullet_gap
    h = pad + h_title + h_body + pad
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.35,rounding_size=1.0",
                                 linewidth=1.3, edgecolor=color, facecolor="white", zorder=3))
    ty = y_top - pad - 1.3
    for ln in title_lines:
        ax.text(x + pad, ty, ln, color=color, fontsize=title_size, weight="bold", ha="left", va="top", family=FONT)
        ty -= 1.9
    ty -= 0.6
    for ln in lines:
        ax.text(x + pad, ty, ln, color=INK, fontsize=body_size, ha="left", va="top", family=FONT)
        ty -= bullet_gap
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
    cap_lines = wrap_to_width(caption, w, 11)
    ty = y_bottom_img - 1.3
    for ln in cap_lines:
        ax.text(x + w / 2, ty, ln, color=MUTED, fontsize=11, style="italic", ha="center", va="top", family=FONT)
        ty -= 1.6
    return ty - 0.8

def section_rule(x, y, w, color):
    ax.plot([x, x + w], [y, y], color=color, linewidth=1.0, alpha=0.35)

# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
HEADER_H = 17.5
header_y0 = H - HEADER_H
ax.add_patch(Rectangle((0, header_y0), W, HEADER_H, facecolor="#0B2436", edgecolor="none", zorder=1))

# logo placeholders
ax.add_patch(FancyBboxPatch((MARGIN, header_y0 + 3.5), 14, 10.5, boxstyle="round,pad=0.3,rounding_size=0.8",
                             linewidth=1.2, edgecolor="#9FC3E8", facecolor="#13344A", zorder=2))
ax.text(MARGIN + 7, header_y0 + 8.75, "IGNTU\nLOGO", color="#9FC3E8", fontsize=10, ha="center", va="center", family=FONT)

ax.add_patch(FancyBboxPatch((W - MARGIN - 14, header_y0 + 3.5), 14, 10.5, boxstyle="round,pad=0.3,rounding_size=0.8",
                             linewidth=1.2, edgecolor="#9FC3E8", facecolor="#13344A", zorder=2))
ax.text(W - MARGIN - 7, header_y0 + 10.0, "IEEE", color="white", fontsize=13, weight="bold", ha="center", va="center", family=FONT)
ax.text(W - MARGIN - 7, header_y0 + 6.8, "AGERS 2026", color="#9FC3E8", fontsize=10, weight="bold", ha="center", va="center", family=FONT)
ax.text(W - MARGIN - 7, header_y0 + 2.0, "[insert official logo]", color="#6E8AA8", fontsize=7.5, style="italic", ha="center", va="center", family=FONT)

title_text = ("Machine Learning-Based Urban Morphological Signature Mapping Using Open Building\n"
              "Footprints and UMAP Clustering: A Grid-Based Assessment in Bhopal City, India")
ax.text(W / 2, header_y0 + 14.8, title_text, color="white", fontsize=23, weight="bold",
        ha="center", va="top", family=FONT, linespacing=1.3)
ax.text(W / 2, header_y0 + 6.6,
        "Mukul Maravi   •   Dr. Janki Prasad   •   Bikash Das (IEEE Member)",
        color="#D7E6F5", fontsize=14.5, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 + 4.2,
        "Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India",
        color="#9FC3E8", fontsize=11.5, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 + 1.9,
        "IEEE AGERS 2026  —  Paper #1571358824  —  research.mukul.maravi@igntu.ac.in",
        color="#7FA5C7", fontsize=10.5, ha="center", va="top", family=FONT, style="italic")

# ---------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------
FOOTER_H = 15.5
ax.add_patch(Rectangle((0, 0), W, FOOTER_H, facecolor="#F4F7FA", edgecolor="none", zorder=1))
ax.plot([0, W], [FOOTER_H, FOOTER_H], color=LINE, linewidth=1.2)

refs = [
    "[1] Jochem et al. Environ. Plan. B 2021, 48, 1161–1179.",
    "[2] McInnes, Healy & Melville. UMAP. arXiv:1802.03426, 2018.",
    "[3] Anselin. LISA. Geogr. Anal. 1995, 27, 93–115.",
    "[4] Marconcini et al. WSF 2015. Sci. Data 2020, 7, 242.",
    "[5] MacQueen. K-Means. 1967.",
    "[7] Rousseeuw. Silhouettes. J. Comput. Appl. Math. 1987, 20, 53–65.",
    "[8] Davies & Bouldin. IEEE TPAMI 1979, 1, 224–227.",
    "[9] Sirko et al. Open Buildings. arXiv:2107.12283, 2021.",
    "[12] Moran. Biometrika 1950, 37, 17–23.",
]
ax.text(MARGIN, FOOTER_H - 2.2, "REFERENCES (selected)", color=C_DATA, fontsize=13, weight="bold",
        ha="left", va="top", family=FONT)
ty = FOOTER_H - 4.4
col_split = 5
for i, r in enumerate(refs):
    cx = MARGIN if i < col_split else MARGIN + COL_W + GUTTER
    cy = ty - (i if i < col_split else i - col_split) * 1.55
    ax.text(cx, cy, r, color=INK, fontsize=10.5, ha="left", va="top", family=FONT)

ack_x = MARGIN + 2 * (COL_W + GUTTER)
ax.text(ack_x, FOOTER_H - 2.2, "ACKNOWLEDGMENTS", color=C_DATA, fontsize=13, weight="bold",
        ha="left", va="top", family=FONT)
ack_text = ("The authors thank the GIS Lab, Department of Geography, Faculty of Earth Science, IGNTU, "
            "and the developers of the Google Research Open Buildings and World Settlement Footprint "
            "datasets for making them openly available.")
for i, ln in enumerate(textwrap.wrap(ack_text, width=70)):
    ax.text(ack_x, FOOTER_H - 4.4 - i * 1.55, ln, color=INK, fontsize=10.5, ha="left", va="top", family=FONT)
ax.text(ack_x, FOOTER_H - 11.5,
        "Full paper, supplementary data tables, GEE/Python code and validation scripts available on request from the corresponding author.",
        color=MUTED, fontsize=10, style="italic", ha="left", va="top", family=FONT)

# ---------------------------------------------------------------------
# Body columns
# ---------------------------------------------------------------------
BODY_TOP = header_y0 - 2.0
BODY_BOTTOM = FOOTER_H + 2.0

# ---- Column 1: Abstract, Introduction, Study Area & Data, Fig.1 ----
x = COL_X[0]
y = BODY_TOP
y = heading_box(x, y, COL_W, C_DATA, "Abstract", [
    "Rapid, unplanned urban expansion outpaces conventional planning tools; LULC classification captures land-use "
    "category but not physical morphology. This study develops a machine-learning framework integrating Open Building "
    "Footprints (OBF, 143,864 structures) and World Settlement Footprint (WSF) data within a 1 km grid (495 cells) "
    "in Bhopal, India, deriving six interpretable urban morphological signatures via UMAP and K-Means, validated using "
    "cluster-internal indices and global/local Moran's I.",
], title_size=16, body_size=12)
y -= 1.8
y = heading_box(x, y, COL_W, C_DATA, "1. Introduction", [
    "India's urban population: 31.8% (2011) → 38.2% by 2036, concentrated in understudied Tier-II/III cities.",
    "LULC tells you category, not building density, footprint size, or spatial variability.",
    "Bhopal combines a dense historic core with rapidly expanding peri-urban fringes — lacks a quantitative, grid-based morphological characterization.",
])
y -= 1.8
y = heading_box(x, y, COL_W, C_DATA, "2. Study Area & Data Acquisition", [
    "Bhopal Municipal Corporation, Madhya Pradesh (~411 km²); 1 km × 1 km grid, UTM 43N, 495 cells.",
    "OBF v3 (Google Research, via GEE): 143,864 building polygons.",
    "WSF 2015 (DLR, 10 m): complementary settlement mask.",
    "423/495 cells populated; 72 boundary cells zero-filled (not discarded).",
])
y -= 1.8
y = image_box(x, y, COL_W, C_DATA, f"{FIG_DIR}/fig1_data_integration_map.png",
              "Fig. 1. 1 km grid, WSF mask, and OBF footprints integrated in QGIS, clipped to the Bhopal boundary.")

# ---- Column 2: Methodology, Fig.2, Six Signatures, Fig.3 ----
x = COL_X[1]
y = BODY_TOP
y = heading_box(x, y, COL_W, C_FEAT, "3. Methodology", [
    "5 indicators per cell: building count, density, mean/max/SD footprint area (Eq. 1–6).",
    "Composite indices: OBF%, UMI, weighted UMIᵥ (Eq. 7–11).",
    "Z-score standardization (Eq. 12) → UMAP (n_neighbors=15, min_dist=0.10, Eq. 13) → 2-D embedding.",
    "K-Means, k=6 (Eq. 14), chosen for typological interpretability — not the silhouette-optimal k (k=9/10 score higher).",
], title_size=16)
y -= 1.8
y = image_box(x, y, COL_W, C_FEAT, f"{FIG_DIR}/fig2_umap_projection.png",
              "Fig. 2. UMAP projection of the six urban morphological signature clusters.", max_h=34)
y -= 1.8
y = heading_box(x, y, COL_W, C_MODEL, "4. Six Urban Morphological Signatures", [
    "Open Land/Water (n=73); Sparse Peri-Urban (n=85); Low-Density Residential (n=70); Medium-Density Residential (n=62).",
    "Urban Core / High-Intensity Built-Up (n=72): highest mean building count (962/cell) and density (0.32).",
    "Compact Urban Fabric (n=133): largest (417 m²) and most variable (SD 736 m²) footprint size.",
])
y -= 1.8
y = image_box(x, y, COL_W, C_MODEL, f"{FIG_DIR}/dashboard1_cluster_profile.png",
              "Fig. 3. Cluster profile dashboard: mean building count, density, grid-cell count and footprint-area statistics by cluster.")

# ---- Column 3: Cluster validity, Spatial autocorrelation, Fig.4, Limitations/Conclusion ----
x = COL_X[2]
y = BODY_TOP
y = heading_box(x, y, COL_W, C_VALID, "5. Cluster Validity Assessment", [
    "Silhouette / Davies-Bouldin: UMAP space (n=495) 0.567 / 0.554; raw 5-indicator space (n=422) 0.229 / 1.090 (reported transparently).",
    "k-scan (k=2–10): k=6 not silhouette-maximizing (k=9: 0.598, k=10: 0.592).",
    "Stability: 10 seeds + 9 UMAP settings, mean ARI ≈ 0.78–0.79. Raw-space K-Means (no UMAP): ARI = 0.29 vs. UMAP labels.",
], title_size=16)
y -= 1.8
y = heading_box(x, y, COL_W, C_VALID, "6. Spatial Autocorrelation Validation", [
    "Global Moran's I (rook contiguity) on composite UMI surface: I = 0.432, Z = 12.05, p = 0.001 (999-permutation).",
    "Local Moran's I / LISA (KNN k=5): 71 cells High-High (historic core, mean UMI=0.462); 58 cells Low-Low (periphery).",
    "62.5% of Urban Core cluster cells fall within the significant LISA High-High hotspot — corroborates the Urban Core cluster specifically.",
])
y -= 1.8
y = image_box(x, y, COL_W, C_VALID, f"{FIG_DIR}/fig3_local_morans_i_map.png",
              "Fig. 4. Local Moran's I (LISA) cluster map of the Urban Morphological Index.", max_h=36)
y -= 1.8
y = heading_box(x, y, COL_W, C_OUT, "7. Limitations & Conclusion", [
    "Cross-sectional; 250 m grid and independent ground-truth validation not tested this round — named as priority future work.",
    "k=6 is typologically motivated, not a uniquely determined ground truth.",
    "A replicable, low-cost, transparently validated framework for morphology-based urban monitoring — designed for extension to other data-scarce Indian cities.",
], title_size=16)

plt.savefig(f"{FIG_DIR}/AGERS2026_Poster_A0.png", dpi=150, facecolor=BG)
plt.savefig(f"/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/AGERS2026_Poster_A0.pdf", dpi=150, facecolor=BG)
print("done")
