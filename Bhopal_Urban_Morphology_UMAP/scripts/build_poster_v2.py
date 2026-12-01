"""
AGERS 2026 poster, v2 -- rebuilt from the author's own draft poster
(extracted from a flattened PPTX: 1 background image + 5 embedded
figures). Per explicit instruction: written content and all
maps/charts are kept the same as the source draft (only obvious
typos/garbled OCR-style text are corrected for spelling, not meaning
or claims); layout is reorganized to be clean, aligned, and
non-overlapping. The 5 embedded images are the author's own real
figures and are used as-is, unmodified.
"""
import textwrap
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.patches import FancyBboxPatch, Rectangle

ASSETS = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/poster_v2_assets"
OUT_DIR = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP"

BG = "#FFFFFF"
INK = "#1B2430"
MUTED = "#5B6B7C"
LINE = "#9FB0C2"
NAVY = "#122A4A"
CREAM = "#F3EFE2"
TEAL = "#2E6E8E"
ACCENT = "#5E6B8C"
FONT = "DejaVu Sans"

W, H = 127.3, 121.0
fig, ax = plt.subplots(figsize=(33.1, 31.4), dpi=150)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

MARGIN = 4
GUTTER = 3.2

FIG_W_IN = 33.1
PT_PER_UNIT = (FIG_W_IN / W) * 72.0
CHAR_WIDTH_PER_PT = 0.62

def wrap_to_width(text, w, fontsize):
    width_per_char = (CHAR_WIDTH_PER_PT * fontsize) / PT_PER_UNIT
    max_chars = max(8, int(w / width_per_char))
    return textwrap.wrap(text, width=max_chars)

def heading_box(x, y_top, w, color, title, bullets, title_size=19, body_size=15, min_h=0):
    pad = 1.7
    title_gap = (title_size / PT_PER_UNIT) * 1.3
    bullet_gap = (body_size / PT_PER_UNIT) * 1.32
    title_lines = wrap_to_width(title, w - 2 * pad, title_size)
    lines = []
    for b in bullets:
        wrapped = wrap_to_width(b, w - 2 * pad - 2.0, body_size)
        for i, ln in enumerate(wrapped):
            lines.append(("▪  " if i == 0 else "    ") + ln)
    h_title = len(title_lines) * title_gap + 0.6
    h_body = len(lines) * bullet_gap
    h = max(min_h, pad + h_title + 0.9 + h_body + pad)
    y_bottom = y_top - h
    ax.add_patch(FancyBboxPatch((x, y_bottom), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                                 linewidth=1.6, edgecolor=color, facecolor="white", zorder=3))
    ty = y_top - pad - title_size / PT_PER_UNIT
    for ln in title_lines:
        ax.text(x + pad, ty, ln, color=color, fontsize=title_size, weight="bold", ha="left", va="top", family=FONT)
        ty -= title_gap
    ty -= 0.9
    for ln in lines:
        ax.text(x + pad, ty, ln, color=INK, fontsize=body_size, ha="left", va="top", family=FONT)
        ty -= bullet_gap
    return y_bottom

def subhead(x, y_top, text, color, fontsize=16):
    ax.text(x, y_top, text, color=color, fontsize=fontsize, weight="bold", ha="left", va="top", family=FONT)
    return y_top - (fontsize / PT_PER_UNIT) * 1.25

def para(x, y_top, w, text, fontsize=13.5, color=INK, bullet=False):
    lines = wrap_to_width(text, w, fontsize)
    gap = (fontsize / PT_PER_UNIT) * 1.3
    ty = y_top
    prefix = "▪  " if bullet else ""
    cont = "    " if bullet else ""
    for i, ln in enumerate(lines):
        ax.text(x, ty, (prefix if i == 0 else cont) + ln, color=color, fontsize=fontsize, ha="left", va="top", family=FONT)
        ty -= gap
    return ty

def eq(x, y_top, w, tex, caption, fontsize=15, h_factor=3.6):
    # h_factor is tuned per-equation: a plain single fraction needs ~3.6x
    # fontsize-units; nested sums with sub/superscripts or a fraction of
    # fractions (Moran's I) need considerably more -- pass a bigger
    # h_factor explicitly for those rather than guessing one global value.
    eq_h = (fontsize / PT_PER_UNIT) * h_factor
    ax.text(x + w / 2, y_top, tex, color=INK, fontsize=fontsize, ha="center", va="top")
    cap_y = y_top - eq_h
    ax.text(x + w / 2, cap_y, caption, color=MUTED, fontsize=11.5, style="italic", ha="center", va="top", family=FONT)
    return cap_y - (11.5 / PT_PER_UNIT) * 1.3 - 0.6

def image_panel(x, y_top, w, img_path, caption, max_h=None, border=LINE):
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
    ax.add_patch(Rectangle((x + x_off, y_bottom_img), w_used, h, fill=False, edgecolor=border, linewidth=1.1, zorder=4))
    cap_lines = wrap_to_width(caption, w, 11.5)
    ty = y_bottom_img - 1.3
    for ln in cap_lines:
        ax.text(x + w / 2, ty, ln, color=MUTED, fontsize=11.5, ha="center", va="top", family=FONT)
        ty -= 1.55
    return ty - 0.6

# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
HEADER_H = 17.0
header_y0 = H - HEADER_H
ax.add_patch(Rectangle((0, header_y0 + 6.5), W, HEADER_H - 6.5, facecolor=CREAM, edgecolor="none", zorder=1))
ax.add_patch(Rectangle((0, header_y0), W, 6.5, facecolor=NAVY, edgecolor="none", zorder=1))

ax.text(MARGIN, H - 2.0, "(Paper ID #1571358824)", color=INK, fontsize=12, weight="bold", ha="left", va="top", family=FONT)
ax.text(W / 2, H - 1.5, "2026 IEEE Asia-Pacific Conference on Geoscience, Electronics and\nRemote Sensing Technology (AGERS 2026)",
        color=NAVY, fontsize=15.5, weight="bold", ha="center", va="top", family=FONT, linespacing=1.3)
ax.text(W - MARGIN, H - 2.0, "IEEE Conference No. #73408", color=MUTED, fontsize=10.5, ha="right", va="top",
        style="italic", family=FONT)
ax.text(W - MARGIN, H - 3.4, "[IEEE / AESS / ADGERS-2026 / MRRS / MAPIN logos]", color=MUTED, fontsize=8.5,
        ha="right", va="top", style="italic", family=FONT)

title_text = ("Machine Learning-Based Urban Morphological Signature Mapping Using Open Building\n"
              "Footprints and UMAP Clustering: A Grid-Based Assessment in Bhopal City")
ax.text(W / 2, header_y0 + 6.0, title_text, color="white", fontsize=21, weight="bold",
        ha="center", va="top", family=FONT, linespacing=1.3)
ax.text(W / 2, header_y0 + 2.6,
        "1. Mukul Maravi (research.mukul.maravi@igntu.ac.in | ORCID: 0009-0004-4960-9666)   •   "
        "2. Dr. Janki Prasad (janki.prasad@igntu.ac.in | ORCID: 0009-0003-8682-4405)",
        color="#D7E6F5", fontsize=11.5, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 + 1.3,
        "3. Bikash Das (IEEE Member) (ressch.bikash.das@igntu.ac.in | ORCID: 0009-0004-8767-7643)",
        color="#D7E6F5", fontsize=11.5, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 - 0.1,
        "Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India – 484887",
        color="#9FC3E8", fontsize=10.5, ha="center", va="top", family=FONT, style="italic")

y_body_top = header_y0 - 2.0

# ---------------------------------------------------------------------
# Two-column body
# ---------------------------------------------------------------------
LEFT_W = (W - 2 * MARGIN - GUTTER) * 0.52
RIGHT_W = (W - 2 * MARGIN - GUTTER) * 0.48
LEFT_X = MARGIN
RIGHT_X = MARGIN + LEFT_W + GUTTER

# ---- LEFT COLUMN: 1. Introduction, 2. Datasets & Methodology ----
y = y_body_top
y = subhead(LEFT_X, y, "1. Introduction", TEAL, fontsize=19)
y -= 0.8
y = para(LEFT_X, y, LEFT_W,
         "The central challenge is monitoring rapid, heterogeneous urban expansion in developing countries using "
         "building-level data rather than coarse land-use/land-cover classification alone.", fontsize=13.5)
y -= 1.0
y = para(LEFT_X, y, LEFT_W,
         "Tier-II and Tier-III cities, such as Bhopal (the capital of Madhya Pradesh), remain understudied compared "
         "to major metropolitan centers, despite experiencing sprawling, heterogeneous urban growth.", fontsize=13.5, bullet=True)
y -= 0.3
y = para(LEFT_X, y, LEFT_W,
         "Study objective: develop a low-cost, repeatable machine-learning-based framework to identify and validate "
         "urban morphological signatures within a 1 km analytical grid.", fontsize=13.5, bullet=True)

y -= 2.3
y = subhead(LEFT_X, y, "2. Datasets & Methodology", TEAL, fontsize=19)
y -= 0.8
y = para(LEFT_X, y, LEFT_W, "Datasets", fontsize=14.5)
y -= 0.3
y = para(LEFT_X, y, LEFT_W, "143,864 OBF structures (Open Building Footprints)", fontsize=13, bullet=True)
y = para(LEFT_X, y, LEFT_W, "World Settlement Footprint (WSF 2015)", fontsize=13, bullet=True)
y -= 1.2
y = para(LEFT_X, y, LEFT_W, "Analytical Grid", fontsize=14.5)
y -= 0.3
y = para(LEFT_X, y, LEFT_W, "1 km × 1 km resolution (495 cells, 411 km² municipal extent, UTM Zone 43N)",
         fontsize=13, bullet=True)
y -= 1.2
y = para(LEFT_X, y, LEFT_W, "Field-Level GIS Calculations", fontsize=14.5)
y -= 1.3
y = eq(LEFT_X, y, LEFT_W, r"$D_i=\dfrac{Built\mathrm{-}up\ area_i}{Grid\ cell\ area_i}\times100\%$", "Built-up density (Dᵢ)", fontsize=14.5, h_factor=4.2)
y -= 0.5
y = eq(LEFT_X, y, LEFT_W, r"$UMI_i=\dfrac{OBF_{n,i}+bld_{n,i}+WSF_{n,i}}{3}$", "Urban Morphological Index (UMI)", fontsize=14.5, h_factor=4.4)
y -= 0.5
y = eq(LEFT_X, y, LEFT_W, r"$UMI_{w,i}=0.4\,OBF_{n,i}+0.4\,bld_{n,i}+0.2\,WSF_{n,i}$", "Weighted UMI (UMIᵥ)", fontsize=14.5)
y -= 0.8
y = para(LEFT_X, y, LEFT_W, "ML Pipeline & Validation", fontsize=14.5)
y -= 0.3
y = para(LEFT_X, y, LEFT_W, "Standardization (z-scores)", fontsize=13, bullet=True)
y -= 1.3
y = eq(LEFT_X, y, LEFT_W, r"$Z_{ij}=\dfrac{X_{ij}-\mu_j}{\sigma_j}$", "Eq.", fontsize=14.5, h_factor=4.2)
y -= 0.3
y = para(LEFT_X, y, LEFT_W, "Dimensionality Reduction (UMAP: 15 neighbors, min_dist = 0.10)", fontsize=13, bullet=True)
y -= 0.3
y = para(LEFT_X, y, LEFT_W, "X(n×5) → Y(n×2) embedding", fontsize=13, bullet=True)
y -= 0.3
y = para(LEFT_X, y, LEFT_W, "Clustering (K-Means with k = 6)", fontsize=13, bullet=True)
y -= 1.3
y = eq(LEFT_X, y, LEFT_W, r"$\min\;\sum_{k=1}^{6}\sum_{x_i \in C_k}\Vert x_i-\mu_k\Vert^2$", "K-Means clustering objective", fontsize=14.5, h_factor=5.8)
y -= 0.6
y = para(LEFT_X, y, LEFT_W, "Global Moran's I & Local LISA:", fontsize=13, bullet=True)
y -= 1.3
y = eq(LEFT_X, y, LEFT_W, r"$I=\dfrac{n}{W}\cdot\dfrac{\sum_i\sum_j w_{ij}(x_i-\bar x)(x_j-\bar x)}{\sum_i(x_i-\bar x)^2}$", "Global Moran's I  (and local Iᵢ = zᵢ Σⱼ wᵢⱼ zⱼ)", fontsize=13.5, h_factor=7.0)
left_bottom = y

# ---- RIGHT COLUMN: 3. Results & Discussion + MAP1-5 ----
y = y_body_top
y = subhead(RIGHT_X, y, "3. Results & Discussion", TEAL, fontsize=19)
y -= 0.8
y = para(RIGHT_X, y, RIGHT_W, "Numerical Cluster Profiles", fontsize=14.5)
y -= 0.3
y = para(RIGHT_X, y, RIGHT_W, "Cluster 2 (Urban Core): 962.3 buildings/cell, 0.32 density", fontsize=13, bullet=True)
y = para(RIGHT_X, y, RIGHT_W, "Cluster 5 (Compact Urban Fabric): largest mean footprint (417 m²) and most variable footprint size (SD 736 m²)", fontsize=13, bullet=True)
y -= 1.0
y = para(RIGHT_X, y, RIGHT_W, "Cluster Validity & Validation", fontsize=14.5)
y -= 0.3
y = para(RIGHT_X, y, RIGHT_W, "Silhouette Score: 0.567 (UMAP space) vs. 0.229 (raw indicator space) — the lower raw-space score highlights a limitation of the embedding-based approach", fontsize=13, bullet=True)
y = para(RIGHT_X, y, RIGHT_W, "k-scan analysis: k=6 was selected for morphological interpretability, despite k=9 or k=10 having marginally higher silhouette scores", fontsize=13, bullet=True)
y -= 1.0
y = para(RIGHT_X, y, RIGHT_W, "Spatial Autocorrelation", fontsize=14.5)
y -= 0.3
y = para(RIGHT_X, y, RIGHT_W, "Global Moran's I = 0.4324 (Z = 12.05, p = 0.001)", fontsize=13, bullet=True)
y = para(RIGHT_X, y, RIGHT_W, "62.5% overlap between the Urban Core cluster and the Local Moran's I High-High cluster, confirming a non-random, concentric structure", fontsize=13, bullet=True)
y -= 1.0
y = para(RIGHT_X, y, RIGHT_W, "Discussion", fontsize=14.5)
y -= 0.3
y = para(RIGHT_X, y, RIGHT_W, "Limitations include the cross-sectional design, possible ecological fallacy at the grid-cell level, and one unverified source expression (UMIᵥ weighting)", fontsize=13, bullet=True)

y -= 2.0
map_top = y
map_col_w = (RIGHT_W - GUTTER) / 2
map_col_x = [RIGHT_X, RIGHT_X + map_col_w + GUTTER]

y_l = map_top
y_l = image_panel(map_col_x[0], y_l, map_col_w, f"{ASSETS}/map1_data_grid.png",
                   "MAP 1: 1-km Analytical Grid, WSF Mask, & OBF", max_h=30)
y_l -= 1.6
y_l = image_panel(map_col_x[0], y_l, map_col_w, f"{ASSETS}/map3_cluster_profiles.png",
                   "MAP 3: Cluster Profiles Dashboard (Mean Building Count, Density, Mean/Max/SD Footprint Area, Cell Count)", max_h=26)
y_l -= 1.6
y_l = image_panel(map_col_x[0], y_l, map_col_w, f"{ASSETS}/map5_validity_dashboard.png",
                   "MAP 5: Cluster Validity Dashboard (Silhouette Score, Silhouette vs. k, Global Moran's I)", max_h=15)

y_r = map_top
y_r = image_panel(map_col_x[1], y_r, map_col_w, f"{ASSETS}/map2_umap_scatter.png",
                   "MAP 2: UMAP Dimension 1 vs. Dimension 2 Scatter Plot", max_h=38)
y_r -= 1.6
y_r = image_panel(map_col_x[1], y_r, map_col_w, f"{ASSETS}/map4_lisa.png",
                   "MAP 4: Local Moran's I (LISA) Cluster Map (High-High, Low-Low)", max_h=26)

right_bottom = min(y_l, y_r)
y = min(left_bottom, right_bottom)

# ---------------------------------------------------------------------
# Conclusion & References (two-column footer band)
# ---------------------------------------------------------------------
y -= 2.2
half_w = (W - 2 * MARGIN - GUTTER) / 2
yL = heading_box(MARGIN, y, half_w, NAVY, "4. Conclusion", [
    "This study demonstrated a replicable, low-cost machine-learning framework for mapping urban morphological "
    "signatures using open-source data (Open Building Footprints and World Settlement Footprint data), from dense "
    "historic core to sparse peri-urban fringes.",
    "A strong global Moran's I (I = 0.4324, p = 0.001) and a 62.5% spatial overlap between the UMAP-space Urban "
    "Core cluster and the LISA High-High hotspot, confirming a non-random, concentric structure, provide planners "
    "with a quantitative tool for tracking rapid physical growth where traditional GIS maps are outdated.",
], title_size=18, body_size=13)

refs = [
    "[1] W. C. Jochem et al., \"Classifying settlement types from multi-scale spatial patterns of building footprints,\" Environ. Plan. B: Urban Anal. City Sci., vol. 48, no. 5, pp. 1161–1179, 2021.",
    "[2] L. McInnes, J. Healy, J. Melville, \"UMAP: Uniform Manifold Approximation and Projection for Dimension Reduction,\" arXiv:1802.03426, 2018.",
    "[3] L. Anselin, \"Local Indicators of Spatial Association—LISA,\" Geogr. Anal., vol. 27, no. 2, pp. 93–115, 1995.",
    "[4] M. Marconcini et al., \"Outlining where humans live: the World Settlement Footprint 2015,\" Sci. Data, vol. 7, 242, 2020.",
]
rx0 = MARGIN + half_w + GUTTER
ax.text(rx0, y, "5. References", color=NAVY, fontsize=18, weight="bold", ha="left", va="top", family=FONT)
ty = y - (18 / PT_PER_UNIT) * 1.3 - 0.8
for r in refs:
    for i, ln in enumerate(wrap_to_width(r, half_w, 12)):
        ax.text(rx0, ty, ln, color=INK, fontsize=12, ha="left", va="top", family=FONT)
        ty -= 1.65
    ty -= 0.4
yR = ty

y = min(yL, yR) - 1.0
print("Final content bottom (0 = page bottom):", round(y, 2), "of", H)

plt.savefig(f"{OUT_DIR}/figures/AGERS2026_Poster_v2.png", dpi=150, facecolor=BG)
plt.savefig(f"{OUT_DIR}/AGERS2026_Poster_v2.pdf", dpi=150, facecolor=BG)
print("done")
