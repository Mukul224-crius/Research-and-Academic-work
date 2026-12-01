"""
AGERS 2026 poster, v3 -- same verified-correct content and real figures
as v2, restructured into a compact 4-column landscape layout (maps
embedded inline next to their related section, instead of segregated
into one column) for a more efficient, magazine-style arrangement.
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
FONT = "DejaVu Sans"

W, H = 180, 134.0
fig, ax = plt.subplots(figsize=(46.8, 34.8), dpi=150)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

MARGIN = 4
GUTTER = 3.0

FIG_W_IN = 46.8
PT_PER_UNIT = (FIG_W_IN / W) * 72.0
CHAR_WIDTH_PER_PT = 0.62

def wrap_to_width(text, w, fontsize):
    width_per_char = (CHAR_WIDTH_PER_PT * fontsize) / PT_PER_UNIT
    max_chars = max(8, int(w / width_per_char))
    return textwrap.wrap(text, width=max_chars)

def heading_box(x, y_top, w, color, title, bullets, title_size=23, body_size=16, min_h=0):
    pad = 1.6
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

def subhead(x, y_top, text, color, fontsize=21, w=None):
    lines = wrap_to_width(text, w, fontsize) if w else [text]
    gap = (fontsize / PT_PER_UNIT) * 1.28
    ty = y_top
    for ln in lines:
        ax.text(x, ty, ln, color=color, fontsize=fontsize, weight="bold", ha="left", va="top", family=FONT)
        ty -= gap
    return ty

def para(x, y_top, w, text, fontsize=16, color=INK, bullet=False):
    lines = wrap_to_width(text, w, fontsize)
    gap = (fontsize / PT_PER_UNIT) * 1.3
    ty = y_top
    prefix = "▪  " if bullet else ""
    cont = "    " if bullet else ""
    for i, ln in enumerate(lines):
        ax.text(x, ty, (prefix if i == 0 else cont) + ln, color=color, fontsize=fontsize, ha="left", va="top", family=FONT)
        ty -= gap
    return ty

def eq(x, y_top, w, tex, caption, fontsize=17, h_factor=3.6):
    eq_h = (fontsize / PT_PER_UNIT) * h_factor
    ax.text(x + w / 2, y_top, tex, color=INK, fontsize=fontsize, ha="center", va="top")
    cap_y = y_top - eq_h
    ax.text(x + w / 2, cap_y, caption, color=MUTED, fontsize=13.5, style="italic", ha="center", va="top", family=FONT)
    return cap_y - (10 / PT_PER_UNIT) * 1.3 - 0.5

def image_panel(x, y_top, w, img_path, caption, max_h=None, border=LINE, cap_fs=14):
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
    ax.add_patch(Rectangle((x + x_off, y_bottom_img), w_used, h, fill=False, edgecolor=border, linewidth=1.0, zorder=4))
    cap_lines = wrap_to_width(caption, w, cap_fs)
    ty = y_bottom_img - 1.1
    for ln in cap_lines:
        ax.text(x + w / 2, ty, ln, color=MUTED, fontsize=cap_fs, ha="center", va="top", family=FONT)
        ty -= 1.4
    return ty - 0.5

# ---------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------
HEADER_H = 19.0
NAVY_H = 9.0
header_y0 = H - HEADER_H
ax.add_patch(Rectangle((0, header_y0 + NAVY_H), W, HEADER_H - NAVY_H, facecolor=CREAM, edgecolor="none", zorder=1))
ax.add_patch(Rectangle((0, header_y0), W, NAVY_H, facecolor=NAVY, edgecolor="none", zorder=1))

ax.text(MARGIN, H - 1.8, "(Paper ID #1571358824)", color=INK, fontsize=14, weight="bold", ha="left", va="top", family=FONT)
ax.text(W / 2, H - 1.4, "2026 IEEE Asia-Pacific Conference on Geoscience, Electronics and Remote Sensing Technology (AGERS 2026)",
        color=NAVY, fontsize=18, weight="bold", ha="center", va="top", family=FONT)
ax.text(W - MARGIN, H - 1.8, "IEEE Conference No. #73408", color=MUTED, fontsize=12.5, ha="right", va="top",
        style="italic", family=FONT)
ax.text(W - MARGIN, H - 3.0, "[IEEE / AESS / ADGERS-2026 / MRRS / MAPIN logos]", color=MUTED, fontsize=10.5,
        ha="right", va="top", style="italic", family=FONT)

title_text = "Machine Learning-Based Urban Morphological Signature Mapping Using Open Building Footprints and\nUMAP Clustering: A Grid-Based Assessment in Bhopal City"
ax.text(W / 2, header_y0 + 8.3, title_text, color="white", fontsize=24, weight="bold",
        ha="center", va="top", family=FONT, linespacing=1.3)
ax.text(W / 2, header_y0 + 4.2,
        "1. Mukul Maravi (research.mukul.maravi@igntu.ac.in | ORCID: 0009-0004-4960-9666)   •   "
        "2. Dr. Janki Prasad (janki.prasad@igntu.ac.in | ORCID: 0009-0003-8682-4405)   •   "
        "3. Bikash Das (IEEE Member) (ressch.bikash.das@igntu.ac.in | ORCID: 0009-0004-8767-7643)",
        color="#D7E6F5", fontsize=12.5, ha="center", va="top", family=FONT)
ax.text(W / 2, header_y0 + 2.8,
        "Department of Geography, Faculty of Earth Science, Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India – 484887",
        color="#9FC3E8", fontsize=11.5, ha="center", va="top", family=FONT, style="italic")

y_body_top = header_y0 - 1.8

# ---------------------------------------------------------------------
# 4-column grid: A (text) | B (map1+eqs+map2) | C+D wide (Results+maps)
# ---------------------------------------------------------------------
content_w = W - 2 * MARGIN - 3 * GUTTER
COL_W = content_w / 4
A_X = MARGIN
B_X = A_X + COL_W + GUTTER
CD_X = B_X + COL_W + GUTTER
CD_W = COL_W * 2 + GUTTER

# ---- Column A: 1. Introduction, 2. Datasets & Methodology (text only) ----
y = y_body_top
y = subhead(A_X, y, "1. Introduction", TEAL, fontsize=20)
y -= 0.6
y = para(A_X, y, COL_W,
         "The central challenge is monitoring rapid, heterogeneous urban expansion in developing countries using "
         "building-level data rather than coarse land-use/land-cover classification alone.", fontsize=15)
y -= 0.8
y = para(A_X, y, COL_W,
         "Tier-II and Tier-III cities, such as Bhopal (the capital of Madhya Pradesh), remain understudied compared "
         "to major metropolitan centers, despite experiencing sprawling, heterogeneous urban growth.", fontsize=15, bullet=True)
y -= 0.3
y = para(A_X, y, COL_W,
         "Study objective: develop a low-cost, repeatable machine-learning-based framework to identify and validate "
         "urban morphological signatures within a 1 km analytical grid.", fontsize=15, bullet=True)

y -= 1.8
y = subhead(A_X, y, "2. Datasets & Methodology", TEAL, fontsize=20)
y -= 0.6
y = para(A_X, y, COL_W, "Datasets", fontsize=16)
y -= 0.2
y = para(A_X, y, COL_W, "143,864 OBF structures (Open Building Footprints)", fontsize=14.5, bullet=True)
y = para(A_X, y, COL_W, "World Settlement Footprint (WSF 2015)", fontsize=14.5, bullet=True)
y -= 0.9
y = para(A_X, y, COL_W, "Analytical Grid", fontsize=16)
y -= 0.2
y = para(A_X, y, COL_W, "1 km × 1 km resolution (495 cells, 411 km² municipal extent, UTM Zone 43N)",
         fontsize=14.5, bullet=True)
y -= 0.9
y = para(A_X, y, COL_W, "Field-Level GIS Calculations", fontsize=16)
y -= 1.1
y = eq(A_X, y, COL_W, r"$D_i=\dfrac{Built\mathrm{-}up\ area_i}{Grid\ cell\ area_i}\times100\%$", "Built-up density (Dᵢ)", fontsize=16, h_factor=4.0)
y -= 0.4
y = eq(A_X, y, COL_W, r"$UMI_i=\dfrac{OBF_{n,i}+bld_{n,i}+WSF_{n,i}}{3}$", "Urban Morphological Index (UMI)", fontsize=15.5, h_factor=4.2)
y -= 0.4
y = eq(A_X, y, COL_W, r"$UMI_{w,i}=0.4\,OBF_{n,i}+0.4\,bld_{n,i}+0.2\,WSF_{n,i}$", "Weighted UMI (UMIᵥ)", fontsize=14)
colA_bottom = y

# ---- Column B: Map 1, ML Pipeline & Validation (equations), Map 2 ----
y = y_body_top
y = image_panel(B_X, y, COL_W, f"{ASSETS}/map1_data_grid.png",
                "MAP 1: 1-km Analytical Grid, WSF Mask, & OBF", max_h=26)
y -= 1.4
y = para(B_X, y, COL_W, "ML Pipeline & Validation", fontsize=16)
y -= 0.2
y = para(B_X, y, COL_W, "Standardization (z-scores)", fontsize=14.5, bullet=True)
y -= 1.0
y = eq(B_X, y, COL_W, r"$Z_{ij}=\dfrac{X_{ij}-\mu_j}{\sigma_j}$", "Eq. (12)", fontsize=16, h_factor=4.0)
y -= 0.3
y = para(B_X, y, COL_W, "Dimensionality Reduction (UMAP: 15 neighbors, min_dist = 0.10); X(n×5) → Y(n×2)", fontsize=14.5, bullet=True)
y -= 0.2
y = para(B_X, y, COL_W, "Clustering (K-Means with k = 6)", fontsize=14.5, bullet=True)
y -= 1.0
y = eq(B_X, y, COL_W, r"$\min\;\sum_{k=1}^{6}\sum_{x_i \in C_k}\Vert x_i-\mu_k\Vert^2$", "K-Means clustering objective", fontsize=15.5, h_factor=5.4)
y -= 0.4
y = para(B_X, y, COL_W, "Global Moran's I & Local LISA:", fontsize=14.5, bullet=True)
y -= 1.0
y = eq(B_X, y, COL_W, r"$I=\dfrac{n}{W}\cdot\dfrac{\sum_i\sum_j w_{ij}(x_i-\bar x)(x_j-\bar x)}{\sum_i(x_i-\bar x)^2}$", "Global Moran's I  (local Iᵢ = zᵢ Σⱼ wᵢⱼ zⱼ)", fontsize=14, h_factor=6.6)
y -= 1.2
y = image_panel(B_X, y, COL_W, f"{ASSETS}/map2_umap_scatter.png",
                "MAP 2: UMAP Dimension 1 vs. Dimension 2 Scatter Plot", max_h=34)
colB_bottom = y

# ---- Columns C+D (wide): 3. Results & Discussion ----
y = y_body_top
y = subhead(CD_X, y, "3. Results & Discussion", TEAL, fontsize=20)
y -= 0.7
sub_w = (CD_W - GUTTER) / 2
C_X, D_X = CD_X, CD_X + sub_w + GUTTER

yc = y
yc = para(C_X, yc, sub_w, "Numerical Cluster Profiles", fontsize=16)
yc -= 0.2
yc = para(C_X, yc, sub_w, "Cluster 2 (Urban Core): 962.3 buildings/cell, 0.32 density", fontsize=14.5, bullet=True)
yc = para(C_X, yc, sub_w, "Cluster 5 (Compact Urban Fabric): largest mean footprint (417 m²), most variable (SD 736 m²)", fontsize=14.5, bullet=True)
yc -= 0.8
yc = para(C_X, yc, sub_w, "Cluster Validity & Validation", fontsize=16)
yc -= 0.2
yc = para(C_X, yc, sub_w, "Silhouette Score: 0.567 (UMAP space) vs. 0.229 (raw indicator space) — the lower raw-space score highlights a limitation of the embedding-based approach", fontsize=14.5, bullet=True)
yc = para(C_X, yc, sub_w, "k-scan analysis: k=6 selected for morphological interpretability, despite k=9/k=10 having marginally higher silhouette scores", fontsize=14.5, bullet=True)

yd = y
yd = para(D_X, yd, sub_w, "Spatial Autocorrelation", fontsize=16)
yd -= 0.2
yd = para(D_X, yd, sub_w, "Global Moran's I = 0.4324 (Z = 12.05, p = 0.001)", fontsize=14.5, bullet=True)
yd = para(D_X, yd, sub_w, "62.5% overlap between the Urban Core cluster and the Local Moran's I High-High cluster, confirming a non-random, concentric structure", fontsize=14.5, bullet=True)
yd -= 0.8
yd = para(D_X, yd, sub_w, "Discussion", fontsize=16)
yd -= 0.2
yd = para(D_X, yd, sub_w, "Limitations include the cross-sectional design, possible ecological fallacy at the grid-cell level, and one unverified source expression (UMIᵥ weighting)", fontsize=14.5, bullet=True)

y = min(yc, yd) - 1.3
y = image_panel(CD_X, y, CD_W, f"{ASSETS}/map3_cluster_profiles.png",
                "MAP 3: Cluster Profiles Dashboard (Mean Building Count, Density, Mean/Max/SD Footprint Area, Cell Count)",
                max_h=34, cap_fs=14.5)
y -= 1.4
y4 = image_panel(C_X, y, sub_w, f"{ASSETS}/map4_lisa.png",
                  "MAP 4: Local Moran's I (LISA) Cluster Map (High-High, Low-Low)", max_h=26)
y5 = image_panel(D_X, y, sub_w, f"{ASSETS}/map5_validity_dashboard.png",
                  "MAP 5: Cluster Validity Dashboard (Silhouette Score, Silhouette vs. k, Global Moran's I)", max_h=26)
colCD_bottom = min(y4, y5)

y = min(colA_bottom, colB_bottom, colCD_bottom)

# ---------------------------------------------------------------------
# Conclusion & References (two-column footer band)
# ---------------------------------------------------------------------
y -= 2.0
half_w = (W - 2 * MARGIN - GUTTER) / 2
yL = heading_box(MARGIN, y, half_w, NAVY, "4. Conclusion", [
    "This study demonstrated a replicable, low-cost machine-learning framework for mapping urban morphological "
    "signatures using open-source data (Open Building Footprints and World Settlement Footprint data), from dense "
    "historic core to sparse peri-urban fringes.",
    "A strong global Moran's I (I = 0.4324, p = 0.001) and a 62.5% spatial overlap between the UMAP-space Urban "
    "Core cluster and the LISA High-High hotspot, confirming a non-random, concentric structure, provide planners "
    "with a quantitative tool for tracking rapid physical growth where traditional GIS maps are outdated.",
], title_size=21, body_size=15)

refs = [
    "[1] W. C. Jochem et al., \"Classifying settlement types from multi-scale spatial patterns of building footprints,\" Environ. Plan. B: Urban Anal. City Sci., vol. 48, no. 5, pp. 1161–1179, 2021.",
    "[2] L. McInnes, J. Healy, J. Melville, \"UMAP: Uniform Manifold Approximation and Projection for Dimension Reduction,\" arXiv:1802.03426, 2018.",
    "[3] L. Anselin, \"Local Indicators of Spatial Association—LISA,\" Geogr. Anal., vol. 27, no. 2, pp. 93–115, 1995.",
    "[4] M. Marconcini et al., \"Outlining where humans live: the World Settlement Footprint 2015,\" Sci. Data, vol. 7, 242, 2020.",
]
rx0 = MARGIN + half_w + GUTTER
ax.text(rx0, y, "5. References", color=NAVY, fontsize=21, weight="bold", ha="left", va="top", family=FONT)
ty = y - (21 / PT_PER_UNIT) * 1.3 - 0.7
for r in refs:
    for i, ln in enumerate(wrap_to_width(r, half_w, 14)):
        ax.text(rx0, ty, ln, color=INK, fontsize=14, ha="left", va="top", family=FONT)
        ty -= 1.45
    ty -= 0.35
yR = ty

y = min(yL, yR) - 1.0
print("Final content bottom (0 = page bottom):", round(y, 2), "of", H)

plt.savefig(f"{OUT_DIR}/figures/AGERS2026_Poster_v3.png", dpi=150, facecolor=BG)
plt.savefig(f"{OUT_DIR}/AGERS2026_Poster_v3.pdf", dpi=150, facecolor=BG)
print("done")
