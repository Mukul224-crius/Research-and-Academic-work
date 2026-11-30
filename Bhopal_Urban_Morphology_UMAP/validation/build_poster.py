"""
Conference poster for IEEE AGERS 2026, Paper #1571358824.
A0 portrait. Structural style (full-width colored section bands, a
left-to-right equation-driven methodology workflow, a results block with
statistics followed by a figures strip, and a final conclusion+references
band) modeled on a reference MDPI/ASEC poster layout the author supplied
-- for STRUCTURE ONLY. All text, numbers and equations below are drawn
solely from this paper's own manuscript, supplementary file and the
project's validation scripts; nothing is copied from the reference poster.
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
BAND = "#163A52"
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
GUTTER = 3.2
COL_W = (W - 2 * MARGIN - 3 * GUTTER) / 4  # 4-up grid for Results sub-panels / figure strip
COL3_W = (W - 2 * MARGIN - 2 * GUTTER) / 3  # 3-up grid for Introduction & Aims

FIG_W_IN = 33.1
PT_PER_UNIT = (FIG_W_IN / W) * 72.0
CHAR_WIDTH_PER_PT = 0.50

def wrap_to_width(text, w, fontsize):
    width_per_char_units = (CHAR_WIDTH_PER_PT * fontsize) / PT_PER_UNIT
    max_chars = max(8, int(w / width_per_char_units))
    return textwrap.wrap(text, width=max_chars)

def band_header(y_top, label, color=BAND, h=4.6, fontsize=19):
    ax.add_patch(Rectangle((0, y_top - h), W, h, facecolor=color, edgecolor="none", zorder=2))
    ax.text(W / 2, y_top - h / 2, label, color="white", fontsize=fontsize, weight="bold",
            ha="center", va="center", family=FONT)
    return y_top - h

def heading_box(x, y_top, w, color, title, bullets, title_size=18, body_size=14.5, bullet_gap=None, min_h=0):
    pad = 1.6
    bullet_gap = bullet_gap or (body_size / PT_PER_UNIT) * 1.3
    title_gap = (title_size / PT_PER_UNIT) * 1.28
    title_lines = wrap_to_width(title, w - 2 * pad, title_size)
    lines = []
    for b in bullets:
        wrapped = wrap_to_width(b, w - 2 * pad - 2.0, body_size)
        for i, ln in enumerate(wrapped):
            lines.append(("▪  " if i == 0 else "    ") + ln)
    h_title = len(title_lines) * title_gap + 0.5
    h_body = len(lines) * bullet_gap
    h = max(min_h, pad + h_title + 0.9 + h_body + pad)
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                                 linewidth=1.5, edgecolor=color, facecolor="white", zorder=3))
    ty = y_top - pad - title_size / PT_PER_UNIT
    for ln in title_lines:
        ax.text(x + pad, ty, ln, color=color, fontsize=title_size, weight="bold", ha="left", va="top", family=FONT)
        ty -= title_gap
    ty -= 0.9
    for ln in lines:
        ax.text(x + pad, ty, ln, color=INK, fontsize=body_size, ha="left", va="top", family=FONT)
        ty -= bullet_gap
    return y_bottom

def placeholder_box(x, y_top, w, h, color, label, sublabel=""):
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                                 linewidth=1.8, edgecolor=color, facecolor=PLACEHOLDER_BG,
                                 linestyle=(0, (6, 4)), zorder=3))
    cy = y_bottom + h / 2
    ax.text(x + w / 2, cy + (1.5 if sublabel else 0), label, color=color, fontsize=13.5, weight="bold",
            ha="center", va="center", family=FONT)
    if sublabel:
        for i, ln in enumerate(wrap_to_width(sublabel, w - 3, 10.5)):
            ax.text(x + w / 2, cy - 1.6 - i * 1.4, ln, color=MUTED, fontsize=10.5, style="italic",
                    ha="center", va="center", family=FONT)
    return y_bottom

def mini_table(x, y_top, w, color, title, headers, rows, col_fracs, title_size=16, body_size=11.5):
    pad = 1.4
    title_gap = (title_size / PT_PER_UNIT) * 1.3
    row_gap = (body_size / PT_PER_UNIT) * 1.55
    h = pad + title_gap + 0.5 + row_gap * (len(rows) + 1) + pad
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                                 linewidth=1.5, edgecolor=color, facecolor="white", zorder=3))
    ty = y_top - pad - title_size / PT_PER_UNIT
    for ln in wrap_to_width(title, w - 2 * pad, title_size):
        ax.text(x + pad, ty, ln, color=color, fontsize=title_size, weight="bold", ha="left", va="top", family=FONT)
        ty -= title_gap
    ty -= 0.5
    col_x = [x + pad]
    for f in col_fracs[:-1]:
        col_x.append(col_x[-1] + f * (w - 2 * pad))
    for ci, htext in enumerate(headers):
        ax.text(col_x[ci], ty, htext, color=INK, fontsize=body_size, weight="bold", ha="left", va="top", family=FONT)
    ty -= row_gap
    ax.plot([x + pad, x + w - pad], [ty + row_gap * 0.35, ty + row_gap * 0.35], color=LINE, linewidth=1.0)
    for row in rows:
        for ci, cell in enumerate(row):
            ax.text(col_x[ci], ty, str(cell), color=MUTED if ci == 0 else INK, fontsize=body_size, ha="left", va="top", family=FONT)
        ty -= row_gap
    return y_bottom

def stat_tile(x, y_top, w, h, color, big_text, label):
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                                 linewidth=0, facecolor=color, zorder=3))
    ax.text(x + w / 2, y_bottom + h * 0.62, big_text, color="white", fontsize=24, weight="bold",
            ha="center", va="center", family=FONT)
    for i, ln in enumerate(wrap_to_width(label, w - 3, 11)):
        ax.text(x + w / 2, y_bottom + h * 0.30 - i * 1.5, ln, color="#D7E6F5", fontsize=11,
                ha="center", va="center", family=FONT)
    return y_bottom

def equation_panel(x, y_top, w, color, title, eqs, title_size=16):
    """eqs: list of (eq_tex, eq_label, slot_height, label_offset)."""
    pad = 1.6
    title_gap = (title_size / PT_PER_UNIT) * 1.3
    total_slots = sum(e[2] for e in eqs)
    h = pad + title_gap + 1.0 + total_slots + pad
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                                 linewidth=1.5, edgecolor=color, facecolor="white", zorder=3))
    ty = y_top - pad - title_size / PT_PER_UNIT
    ax.text(x + pad, ty, title, color=color, fontsize=title_size, weight="bold", ha="left", va="top", family=FONT)
    ty -= title_gap + 1.0
    for eq_tex, eq_label, slot_h, label_offset in eqs:
        ax.text(x + w / 2, ty, eq_tex, color=INK, fontsize=14.5, ha="center", va="top")
        ax.text(x + w / 2, ty - label_offset, eq_label, color=MUTED, fontsize=10.5, style="italic", ha="center", va="top", family=FONT)
        ty -= slot_h
    return y_bottom

# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
HEADER_H = 15.0
header_y0 = H - HEADER_H
ax.add_patch(Rectangle((0, header_y0), W, HEADER_H, facecolor="#0B2436", edgecolor="none", zorder=1))

ax.add_patch(FancyBboxPatch((MARGIN, header_y0 + 2.2), 15, 10.4, boxstyle="round,pad=0.3,rounding_size=0.8",
                             linewidth=1.2, edgecolor="#9FC3E8", facecolor="#13344A", zorder=2))
ax.text(MARGIN + 7.5, header_y0 + 7.4, "IGNTU\nLOGO", color="#CFE2F3", fontsize=14, weight="bold", ha="center", va="center", family=FONT)

ax.add_patch(FancyBboxPatch((W - MARGIN - 15, header_y0 + 2.2), 15, 10.4, boxstyle="round,pad=0.3,rounding_size=0.8",
                             linewidth=1.2, edgecolor="#9FC3E8", facecolor="#13344A", zorder=2))
ax.text(W - MARGIN - 7.5, header_y0 + 9.3, "IEEE", color="white", fontsize=16, weight="bold", ha="center", va="center", family=FONT)
ax.text(W - MARGIN - 7.5, header_y0 + 6.5, "AGERS 2026", color="#CFE2F3", fontsize=12.5, weight="bold", ha="center", va="center", family=FONT)
ax.text(W - MARGIN - 7.5, header_y0 + 4.2, "[insert official logo]", color="#7FA5C7", fontsize=9, style="italic", ha="center", va="center", family=FONT)

title_text = ("Machine Learning-Based Urban Morphological Signature Mapping Using Open Building\n"
              "Footprints and UMAP Clustering: A Grid-Based Assessment in Bhopal City, India")
ax.text(W / 2, header_y0 + 14.4, title_text, color="white", fontsize=19.5, weight="bold",
        ha="center", va="top", family=FONT, linespacing=1.3)
ax.text(W / 2, header_y0 + 6.9,
        "Mukul Maravi   •   Dr. Janki Prasad   •   Bikash Das (IEEE Member)",
        color="#D7E6F5", fontsize=15, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 + 4.6,
        "Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India",
        color="#9FC3E8", fontsize=11.5, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 + 2.5,
        "IEEE AGERS 2026  —  Paper #1571358824  —  research.mukul.maravi@igntu.ac.in",
        color="#7FA5C7", fontsize=10.5, ha="center", va="top", family=FONT, style="italic")

y = header_y0 - 1.6

# ---------------------------------------------------------------------
# BAND 1: INTRODUCTION & AIMS  (Introduction | Background | Research Gap | Objectives)
# ---------------------------------------------------------------------
y = band_header(y, "INTRODUCTION & AIMS")
y -= 1.2
row_top = y
cx = [MARGIN + i * (COL_W + GUTTER) for i in range(4)]
y0 = heading_box(cx[0], row_top, COL_W, C_DATA, "1. Introduction", [
    "Rapid, often unplanned urban expansion has outpaced conventional planning tools in developing-country cities.",
    "LULC classification captures coarse land-use category, not physical morphology — building density, footprint size, or its spatial variability.",
    "Bhopal combines a dense historic core with rapidly expanding peri-urban fringes.",
], title_size=15.5, body_size=11.5)
y1 = heading_box(cx[1], row_top, COL_W, C_FEAT, "2. Background", [
    "Open Building Footprints (OBF) uses deep learning on high-resolution imagery to delineate individual building polygons at continental scale.",
    "Coupling building-level footprints with dimensionality reduction and clustering enables data-driven settlement typing directly from building geometry, not spectral land-cover classes alone.",
], title_size=15.5, body_size=11.5)
y2 = heading_box(cx[2], row_top, COL_W, C_MODEL, "3. Research Gap", [
    "Prior LULC studies document areal and morphological change in Bhopal over recent decades.",
    "A quantitative, grid-based characterization of internal morphological heterogeneity — as distinct from a functional LULC classification — has not been established.",
], title_size=15.5, body_size=11.5)
y3 = heading_box(cx[3], row_top, COL_W, C_VALID, "4. Objectives of the Study", [
    "Compute building-level morphological indicators per 1 km grid cell from OBF and WSF data.",
    "Reduce and cluster this indicator space using UMAP and K-Means into interpretable signatures.",
    "Independently validate clusters via internal indices and global/local Moran's I.",
    "Report both favorable and unfavorable validation outcomes transparently.",
], title_size=15.5, body_size=11.5)
y = min(y0, y1, y2, y3)

# ---------------------------------------------------------------------
# BAND 2: METHODS & METHODOLOGY  (data sources | workflow chart | key equations)
# ---------------------------------------------------------------------
y -= 1.1
y = band_header(y, "METHODS & METHODOLOGY")
y -= 1.2
row_top = y
dx = [MARGIN, MARGIN + COL3_W + GUTTER, MARGIN + 2 * (COL3_W + GUTTER)]
yd0 = heading_box(dx[0], row_top, COL3_W, C_DATA, "2.1 Open Building Footprints", [
    "Google Research Open Buildings v3, acquired via Google Earth Engine.",
    "143,864 individual building polygons for the Bhopal study area.",
], title_size=14.5, body_size=11)
yd1 = heading_box(dx[1], row_top, COL3_W, C_FEAT, "2.1 World Settlement Footprint", [
    "WSF 2015 (DLR), 10 m resolution settlement mask.",
    "Used as a complementary settlement-extent layer, not the primary building source.",
], title_size=14.5, body_size=11)
yd2 = heading_box(dx[2], row_top, COL3_W, C_MODEL, "2.1 Analytical Grid", [
    "1 km × 1 km grid, UTM Zone 43N, 495 cells over the Bhopal Municipal Corporation boundary (~411 km²).",
    "423 cells populated; 72 boundary cells zero-filled, not discarded.",
], title_size=14.5, body_size=11)
y = min(yd0, yd1, yd2) - 1.6

ax.text(W / 2, y, "2.2  Methodological Workflow", color=C_VALID, fontsize=17, weight="bold", ha="center", va="top", family=FONT)
y -= 2.6
meth_img = mpimg.imread(f"{FIG_DIR}/methodology_dashboard_fullHD.png")
ih, iw = meth_img.shape[0], meth_img.shape[1]
meth_h = 19.5
meth_w = meth_h * (iw / ih)
meth_x = (W - meth_w) / 2
meth_y_bottom = y - meth_h
ax.imshow(meth_img, extent=(meth_x, meth_x + meth_w, meth_y_bottom, y), zorder=3, aspect="auto")
ax.add_patch(Rectangle((meth_x, meth_y_bottom), meth_w, meth_h, fill=False, edgecolor=LINE, linewidth=1.2, zorder=4))
y = meth_y_bottom - 2.0

y = equation_panel(MARGIN, y, W - 2 * MARGIN, C_VALID, "2.3 Key Mathematical Formulations", [
    (r"$Z_{ij}=\dfrac{X_{ij}-\mu_j}{\sigma_j}$", "Eq. (12) — Z-score standardization of the five morphological indicators", 4.4, 2.3),
    (r"$\min\;\sum_{k=1}^{6}\sum_{x_i \in C_k}\Vert x_i-\mu_k\Vert^2$", "Eq. (14) — K-Means clustering objective, k = 6", 4.4, 2.3),
    (r"$I=\dfrac{n}{W}\cdot\dfrac{\sum_i\sum_j w_{ij}(x_i-\bar x)(x_j-\bar x)}{\sum_i(x_i-\bar x)^2}$", "Eq. (15) — Global Moran's I (spatial autocorrelation)", 6.6, 3.6),
], title_size=17)

# ---------------------------------------------------------------------
# BAND 3: RESULTS & DISCUSSION
# ---------------------------------------------------------------------
y -= 1.2
y = band_header(y, "RESULTS & DISCUSSION")
y -= 1.2
res_img = mpimg.imread(f"{FIG_DIR}/results_statistical_dashboard.png")
ih, iw = res_img.shape[0], res_img.shape[1]
res_h = 34.0
res_w = res_h * (iw / ih)
res_x = (W - res_w) / 2
res_y_bottom = y - res_h
ax.imshow(res_img, extent=(res_x, res_x + res_w, res_y_bottom, y), zorder=3, aspect="auto")
ax.add_patch(Rectangle((res_x, res_y_bottom), res_w, res_h, fill=False, edgecolor=LINE, linewidth=1.2, zorder=4))
y = res_y_bottom - 1.8
rx = [MARGIN + i * (COL_W + GUTTER) for i in range(4)]

# Figures strip (author's own maps/charts)
row_top = y
labels = [
    ("PASTE FIG. 1", "1 km grid, WSF mask & OBF footprints (QGIS)"),
    ("PASTE FIG. 2", "UMAP projection of the six signature clusters"),
    ("PASTE FIG. 3", "Cluster profile dashboard"),
    ("PASTE FIG. 4", "Local Moran's I (LISA) cluster map"),
]
ph_bottoms = []
colors = [C_DATA, C_FEAT, C_MODEL, C_VALID]
for i, (lab, sub) in enumerate(labels):
    ph_bottoms.append(placeholder_box(rx[i], row_top, COL_W, 15, colors[i], lab, sub))
y = min(ph_bottoms)

# ---------------------------------------------------------------------
# BAND 4: CONCLUSION & FUTURE WORKS  |  REFERENCES & ACKNOWLEDGEMENT
# ---------------------------------------------------------------------
y -= 1.2
half_w = (W - 2 * MARGIN - GUTTER) / 2
band_y_top = y
ax.add_patch(Rectangle((0, y - 4.6), half_w + MARGIN, 4.6, facecolor=BAND, edgecolor="none", zorder=2))
ax.text(MARGIN + half_w / 2, y - 2.3, "CONCLUSION & FUTURE WORKS", color="white", fontsize=16.5, weight="bold",
        ha="center", va="center", family=FONT)
ax.add_patch(Rectangle((MARGIN + half_w + GUTTER, y - 4.6), half_w + MARGIN, 4.6, facecolor=BAND, edgecolor="none", zorder=2))
ax.text(MARGIN + half_w + GUTTER + half_w / 2, y - 2.3, "REFERENCES & ACKNOWLEDGEMENT", color="white", fontsize=16.5, weight="bold",
        ha="center", va="center", family=FONT)
y = band_y_top - 4.6 - 1.6

yL = heading_box(MARGIN, y, half_w, C_OUT, "", [
    "A replicable, low-cost, machine-learning framework for morphology-based urban monitoring, using only free, open satellite-derived data.",
    "250 m grid resolution and independent ground-truth validation were not tested this round — named explicitly as priority future work.",
    "k = 6 is typologically motivated, not a uniquely determined ground truth; designed for extension to other data-scarce Indian cities.",
], title_size=1, body_size=13.5)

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
rx0 = MARGIN + half_w + GUTTER
ref_col_w = (half_w - GUTTER) / 2
ty = y
for i, r in enumerate(refs):
    cx_ = rx0 if i < 5 else rx0 + ref_col_w + GUTTER
    cy = ty - (i if i < 5 else i - 5) * 1.85
    ax.text(cx_, cy, r, color=INK, fontsize=11.5, ha="left", va="top", family=FONT)

ack_y = ty - 5 * 1.85 - 2.4
ax.text(rx0, ack_y, "Acknowledgments:", color=C_DATA, fontsize=13, weight="bold", ha="left", va="top", family=FONT)
ack_text = ("The authors thank the GIS Lab, Department of Geography, Faculty of Earth Science, IGNTU, and the "
            "developers of the Google Research Open Buildings and World Settlement Footprint datasets.")
ty2 = ack_y - 1.9
for ln in wrap_to_width(ack_text, half_w - 2, 11.5):
    ax.text(rx0, ty2, ln, color=INK, fontsize=11.5, ha="left", va="top", family=FONT)
    ty2 -= 1.7
yR = ty2 - 0.8

y = min(yL, yR) - 1.5
ax.plot([0, W], [y, y], color=LINE, linewidth=1.0)

print("Final content bottom (data units, 0 = page bottom):", round(y, 2), "of", H)

plt.savefig(f"{FIG_DIR}/AGERS2026_Poster_A0.png", dpi=150, facecolor=BG)
plt.savefig(f"/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/AGERS2026_Poster_A0.pdf", dpi=150, facecolor=BG)
print("done")
