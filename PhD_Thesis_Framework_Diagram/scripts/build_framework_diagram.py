"""
High-resolution redraw of the PhD thesis methodology framework diagram
(Data Acquisition & Pre-processing -> Modelling & Analysis -> Synthesis &
Output), with a consistent, colorblind-safe, international-journal-style
color palette and flat icon set. All box text/structure/logic is kept
faithful to the original diagram supplied; only the visual execution
(resolution, color coding, icons, typography) is upgraded.
"""
import textwrap
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle, Polygon

# ---------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------
BG = "#FFFFFF"
INK = "#1B2430"
MUTED = "#4A5A6A"
NAVY = "#16304A"       # top-level headers / final output
TEAL = "#2E6E8E"       # primary/secondary dataset + analysis headers
GREEN = "#3F8F82"      # industrial-track sub-headers (fallback)
PURPLE = "#6B5B95"     # industrial-track detail boxes
RED = "#B0453A"        # final accent arrow
WHITE_BORDER = "#9FB0C2"
BAND1_BG = "#EAF1F8"
BAND2_BG = "#E7F3EF"
BAND3_BG = "#EAF1F8"
LABEL_BG = "#D7E3EF"
FONT = "DejaVu Sans"

# richer per-section palette, echoing the original diagram's color identity
CREAM = "#FBF3DF"          # band-1 content boxes
PALE_BLUE = "#E3EEF8"      # LULC-track sub-boxes
PALE_LAV = "#E2E1EF"       # physical-extension-track sub-boxes
OLIVE = "#7C8B3E"          # "Industrial Evolution"
FOREST = "#4D6E52"         # "Role of HDC in industrial development"
GOLD = "#C8972A"           # "AMRUT 2.0 ..."
DEEP_PURPLE = "#4B3B6B"    # "Industrial and economic development"
SLATE_TEAL = "#4A7A7E"     # band-3 top headers
OLIVE_TEAL = "#79936B"     # "Analysis of Urban Expansion" / morphology bar
MAUVE = "#9B7FB0"          # "Analysis of Industrial Development"
IMPACT_FILLS = ["white", "#DCEAD1", "#F3DCC9", "#F6CDAE", "#DCE6F2", "#E3DCF0"]

W, H = 176, 100
fig, ax = plt.subplots(figsize=(28, 16), dpi=200)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")

# ---------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------
PT_PER_UNIT = (28 / W) * 72.0
CHAR_WIDTH_PER_PT = 0.50

def fit_font(text, w, h, max_fs, min_fs=6.5, bold=False):
    """Shrink font size until the wrapped text fits the box height."""
    pad = 0.6
    for fs in [max_fs - i * 0.5 for i in range(int((max_fs - min_fs) / 0.5) + 1)]:
        width_per_char = (CHAR_WIDTH_PER_PT * fs) / PT_PER_UNIT
        max_chars = max(6, int((w - 2 * pad) / width_per_char))
        lines = textwrap.wrap(text, width=max_chars)
        line_h = (fs / PT_PER_UNIT) * 1.28
        if line_h * len(lines) <= (h - 2 * pad):
            return lines, fs, line_h
    return lines, min_fs, (min_fs / PT_PER_UNIT) * 1.28

def box(cx, cy, w, h, text, fc, ec, tc, max_fs=9.5, bold=False, icon=None, zorder=3,
        rounding=0.6, lw=1.3, italic=False):
    x, y = cx - w / 2, cy - h / 2
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.15,rounding_size={rounding}",
                                 linewidth=lw, edgecolor=ec, facecolor=fc, zorder=zorder))
    icon_h = h * 0.34 if icon else 0
    lines, fs, line_h = fit_font(text, w, h - icon_h, max_fs)
    total_text_h = line_h * len(lines)
    ty = cy + (icon_h / 2 if icon else 0) + total_text_h / 2 - line_h / 2
    for ln in lines:
        ax.text(cx, ty, ln, color=tc, fontsize=fs, weight="bold" if bold else "normal",
                ha="center", va="center", family=FONT, style="italic" if italic else "normal", zorder=zorder + 1)
        ty -= line_h
    if icon:
        icon_badge(cx, cy - total_text_h / 2 - icon_h * 0.35, icon_h * 0.42, ec, icon, zorder + 1)
    return (x, y, w, h)

def icon_badge(cx, cy, r, color, kind, zorder=5):
    ax.add_patch(Circle((cx, cy), r, facecolor="white", edgecolor=color, linewidth=1.3, zorder=zorder))
    lw = 1.3
    if kind == "scatter":
        import numpy as np
        rng = np.random.default_rng(1)
        pts = rng.uniform(-0.55, 0.55, size=(6, 2)) * r
        ax.scatter(cx + pts[:, 0], cy + pts[:, 1], s=5, color=color, zorder=zorder + 1)
    elif kind == "building":
        for dx, hh in [(-0.35, 0.5), (0, 0.8), (0.35, 0.35)]:
            ax.add_patch(Rectangle((cx + dx * r - 0.12 * r, cy - 0.5 * r), 0.24 * r, hh * r,
                                    facecolor=color, edgecolor="none", zorder=zorder + 1))
    elif kind == "map":
        s = r * 0.6
        for i in (-1, 0, 1):
            ax.plot([cx - s, cx + s], [cy + i * s / 1.4, cy + i * s / 1.4], color=color, linewidth=lw, zorder=zorder + 1)
            ax.plot([cx + i * s / 1.4, cx + i * s / 1.4], [cy - s, cy + s], color=color, linewidth=lw, zorder=zorder + 1)
    elif kind == "factory":
        ax.add_patch(Rectangle((cx - 0.5 * r, cy - 0.45 * r), r, 0.6 * r, facecolor="none", edgecolor=color, linewidth=lw, zorder=zorder + 1))
        ax.add_patch(Polygon([(cx - 0.3 * r, cy + 0.15 * r), (cx - 0.3 * r, cy - 0.15 * r), (cx + 0.05 * r, cy + 0.15 * r),
                               (cx + 0.05 * r, cy - 0.15 * r), (cx + 0.35 * r, cy + 0.2 * r), (cx + 0.35 * r, cy - 0.45 * r),
                               (cx - 0.5 * r, cy - 0.45 * r)], closed=True, facecolor="none", edgecolor=color, linewidth=lw, zorder=zorder + 1))
    elif kind == "satellite":
        ax.plot([cx - 0.5 * r, cx + 0.5 * r], [cy - 0.4 * r, cy + 0.4 * r], color=color, linewidth=lw * 1.2, zorder=zorder + 1)
        ax.add_patch(Rectangle((cx - 0.15 * r, cy - 0.15 * r), 0.3 * r, 0.3 * r, facecolor="none", edgecolor=color, linewidth=lw, zorder=zorder + 1))
    elif kind == "document":
        ax.add_patch(Rectangle((cx - 0.35 * r, cy - 0.5 * r), 0.7 * r, r, facecolor="none", edgecolor=color, linewidth=lw, zorder=zorder + 1))
        for dy in (0.2, 0, -0.2):
            ax.plot([cx - 0.2 * r, cx + 0.2 * r], [cy + dy * r, cy + dy * r], color=color, linewidth=lw * 0.8, zorder=zorder + 1)
    elif kind == "chart":
        import numpy as np
        xs = np.linspace(-0.5, 0.5, 5) * r
        ys = np.array([-0.2, 0.1, -0.1, 0.35, 0.0]) * r
        ax.plot(cx + xs, cy + ys, color=color, linewidth=lw * 1.3, zorder=zorder + 1)
        ax.scatter(cx + xs, cy + ys, s=4, color=color, zorder=zorder + 1)
    elif kind == "sun":
        ax.add_patch(Circle((cx, cy), r * 0.35, facecolor="none", edgecolor=color, linewidth=lw, zorder=zorder + 1))
        import numpy as np
        for ang in np.linspace(0, 2 * 3.14159, 8, endpoint=False):
            x0, y0 = cx + 0.42 * r * np.cos(ang), cy + 0.42 * r * np.sin(ang)
            x1, y1 = cx + 0.62 * r * np.cos(ang), cy + 0.62 * r * np.sin(ang)
            ax.plot([x0, x1], [y0, y1], color=color, linewidth=lw, zorder=zorder + 1)

def arrow(p1, p2, color=MUTED, lw=1.5, style="-|>"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=11,
                                  linewidth=lw, color=color, zorder=2, shrinkA=1, shrinkB=1))

def band_bg(y0, y1, color):
    ax.add_patch(Rectangle((0, y0), W, y1 - y0, facecolor=color, edgecolor="none", zorder=0))

def vlabel(x, y0, y1, text, color):
    ax.add_patch(Rectangle((x, y0), 5, y1 - y0, facecolor=LABEL_BG, edgecolor="none", zorder=1))
    ax.text(x + 2.5, (y0 + y1) / 2, text, color=color, fontsize=11, weight="bold", ha="center", va="center",
            rotation=90, family=FONT)

# ---------------------------------------------------------------------
# Band backgrounds + vertical labels
# ---------------------------------------------------------------------
band_bg(70, 100, BAND1_BG)
band_bg(32, 70, BAND2_BG)
band_bg(0, 32, BAND3_BG)
vlabel(0, 70, 100, "DATA ACQUISITION\n& PRE-PROCESSING", NAVY)
vlabel(0, 32, 70, "MODELLING &\nANALYSIS", GREEN)
vlabel(0, 0, 32, "SYNTHESIS &\nOUTPUT", TEAL)

# ---------------------------------------------------------------------
# BAND 1 -- Data Acquisition & Pre-processing
# ---------------------------------------------------------------------
ds = box(92, 96, 22, 5, "Data Sources", NAVY, NAVY, "white", max_fs=12, bold=True)
pd1 = box(35, 88, 20, 4.5, "Primary Datasets", TEAL, TEAL, "white", max_fs=10.5, bold=True, italic=True)
sd = box(92, 88, 20, 4.5, "Secondary Datasets", TEAL, TEAL, "white", max_fs=10.5, bold=True, italic=True)
pd2 = box(150, 88, 20, 4.5, "Primary Datasets", TEAL, TEAL, "white", max_fs=10.5, bold=True, italic=True)
arrow((92, 93.5), (35, 90.3)); arrow((92, 93.5), (92, 90.3)); arrow((92, 93.5), (150, 90.3))

fo1 = box(35, 78, 26, 9, "Field Observation, Spatial Investigation, Ground Truth Verification",
          CREAM, TEAL, INK, max_fs=9.5, icon="scatter")
ustd = box(68, 78, 22, 9, "Urban spatial Temporal Datasets", PALE_BLUE, TEAL, INK, max_fs=9.5, icon="building")
topo = box(95, 78, 22, 9, "Topo Sheets F-45/5/16 and OSM data", PALE_BLUE, TEAL, INK, max_fs=9.5, icon="map")
ind_ds = box(122, 78, 23, 9, "Industrial Datasets HMC, HDA, HDC", CREAM, TEAL, INK, max_fs=9.5, icon="factory")
fo2 = box(150, 78, 26, 9, "Field Observation, Spatial Investigation, Ground Truth Verification",
          CREAM, TEAL, INK, max_fs=9.5, icon="factory")

arrow((35, 85.7), (35, 82.5)); arrow((92, 85.7), (68, 82.5)); arrow((150, 85.7), (150, 82.5))
arrow((48, 78), (57, 78)); arrow((79, 78), (84, 78)); arrow((106, 78), (110.5, 78))
arrow((137, 78), (110.5, 78.6))

# ---------------------------------------------------------------------
# BAND 2 -- Modelling & Analysis
# ---------------------------------------------------------------------
lulc_h = box(40, 66, 27, 4.5, "Urban LULC Simulation", NAVY, NAVY, "white", max_fs=11, bold=True)
phys_h = box(95, 66, 30, 4.5, "Urban Physical Extension", NAVY, NAVY, "white", max_fs=11, bold=True)
arrow((68, 73.5), (40, 68.3)); arrow((95, 73.5), (95, 68.3))

existing = box(30, 58, 17, 6, "Urban existing LULC", PALE_BLUE, TEAL, INK, max_fs=9)
geoai = box(51, 58.5, 19, 9, "LULC simulation by Geo-AI", PALE_BLUE, TEAL, INK, max_fs=9, icon="satellite")
landsat = box(30, 50, 17, 5, "Landsat 5TM/7ETM+8OLI-TIRS", PALE_BLUE, TEAL, INK, max_fs=8)
chg = box(30, 42.5, 17, 6, "Change detection and land transformation", PALE_BLUE, TEAL, INK, max_fs=8.5)
ca_ann = box(51, 47, 19, 10, "CA-ANN & AI-LSTM (RNN) simulation for future urban LULC and built-up estimation and extraction",
             PALE_BLUE, TEAL, INK, max_fs=8)
lulc_out = box(41, 35, 36, 5, "Urban LULC estimation, classification, and extraction", "white", NAVY, INK, max_fs=9.5)

arrow((40, 63.5), (30, 61)); arrow((40, 63.5), (51, 63))
arrow((30, 55), (30, 52.5)); arrow((30, 47.5), (30, 45.5))
arrow((51, 54), (51, 52))
arrow((30, 39.5), (35, 37.5)); arrow((51, 42), (46, 37.5))

ntl = box(84, 58, 20, 7, "NTL DMSP-OLS (2015-2013) and VIIRS-DRS-SNPP (2015-2023)", PALE_LAV, TEAL, INK, max_fs=8)
frag = box(106, 58, 17, 7, "Urban FRAGMENT and LEI", PALE_LAV, TEAL, INK, max_fs=8.5)
ais = box(126, 58, 18, 7, "Urban multi-dimensional AIS", PALE_LAV, TEAL, INK, max_fs=8.5)
arrow((95, 63.5), (84, 61.5)); arrow((95, 63.5), (106, 61.5)); arrow((95, 63.5), (126, 61.5))

ntl_sp = box(79, 48, 11, 5, "NTL spatial dynamics", PALE_LAV, TEAL, INK, max_fs=7.5)
econ = box(91, 48, 11, 5, "Economic & electrification", PALE_LAV, TEAL, INK, max_fs=7.5)
spdyn = box(106, 48, 16, 5, "Spatial dynamics indices", PALE_LAV, TEAL, INK, max_fs=8)
mtli = box(122, 50, 16, 6, "Multi-temporal landscape indices", PALE_LAV, TEAL, INK, max_fs=8)
ghsl = box(122, 42, 16, 7, "GHSL, WSF, GUF, GAIA, GISA, GISD90, GHF, HFI, WFE", PALE_LAV, TEAL, INK, max_fs=7)
arrow((84, 54.5), (79, 50.5)); arrow((84, 54.5), (91, 50.5))
arrow((106, 54.5), (106, 50.5)); arrow((126, 54.5), (122, 53)); arrow((126, 54.5), (122, 45.5))

phys_out = box(100, 35, 58, 5, "Urban Physical spatiotemporal dynamics", "white", NAVY, INK, max_fs=9.5)
arrow((85, 45.5), (95, 37.5)); arrow((106, 45.5), (100, 37.5)); arrow((122, 44), (110, 37.5))
arrow((79, 45.5), (85, 37.5)); arrow((91, 45.5), (95, 37.5))

# Industrial track (right)
ind_headers = ["Industrial Evolution", "Role of HDC in industrial development", "AMRUT 2.0, LUDCPs and 3D planning"]
ind_header_fs = [8, 7.5, 7]
ind_header_colors = [OLIVE, FOREST, GOLD]
ind_details = [
    "Industrial Advancement and Economic Development [Haldia Industrial Park (HIP) and spatial development (WBIDC; WBIIDC; WBSIDC; WBEIDC) and others.]",
    "Role of HDC in Industrial Development [SAGARMALA Master Plan; and Proposed second dock basin. HDC land use; transport corridor; berth-Jetty-terminal system.]",
    "AMRUT 2.0, LUDCPs, and Master plans: Industrial development [Proposed Haldia 3D urban planning.]",
]
ind_x = [148, 159, 170]
for x, htext, dtext, hfs, hcol in zip(ind_x, ind_headers, ind_details, ind_header_fs, ind_header_colors):
    box(x, 65, 10.2, 7.5, htext, hcol, hcol, "white", max_fs=hfs, bold=True)
    box(x, 51, 10.2, 18, dtext, "#F1EEF7", PURPLE, INK, max_fs=7.5)
    arrow((x, 61), (x, 60))
arrow((122, 78), (148, 68.5)); arrow((150, 73.5), (159, 68.5))
ind_econ = box(159, 35, 28, 5, "Industrial and economic development", DEEP_PURPLE, DEEP_PURPLE, "white", max_fs=9, bold=True)
for x in ind_x:
    arrow((x, 42), (159, 37.5))

# ---------------------------------------------------------------------
# BAND 3 -- Synthesis & Output
# ---------------------------------------------------------------------
vis_map = box(62, 29.5, 28, 4, "Urban Landscape Visualization and Mapping", SLATE_TEAL, SLATE_TEAL, "white", max_fs=9, bold=True)
idx_an = box(100, 29.5, 28, 4, "Urban Spatiotemporal Index Analysis", SLATE_TEAL, SLATE_TEAL, "white", max_fs=9, bold=True)
arrow((50, 32.5), (62, 31.5)); arrow((100, 32.5), (100, 31.5)); arrow((159, 32.5), (100, 31.7))

data_an_l = box(8, 21, 7, 15, "Data\nAnalysis", NAVY, NAVY, "white", max_fs=9, bold=True)
data_an_r = box(168, 21, 7, 15, "Data\nAnalysis", NAVY, NAVY, "white", max_fs=9, bold=True)

exp_an = box(62, 24.5, 28, 4, "Analysis of Urban Expansion", OLIVE_TEAL, OLIVE_TEAL, "white", max_fs=9, bold=True)
ind_an = box(100, 24.5, 28, 4, "Analysis of Industrial Development", MAUVE, MAUVE, "white", max_fs=9, bold=True)
arrow((62, 27.5), (62, 26.5)); arrow((100, 27.5), (100, 26.5))
arrow((11.5, 21), (48, 24.5)); arrow((164.5, 21), (114, 24.5))

impact_texts = [
    ("Urban-industrial driven Geo-environmental changes & impacts", "scatter"),
    ("Changes spectral parameters & its impacts on biophysical environment", "sun"),
    ("Changes spectral thermal parameters & impacts on its Geo-thermal environment", "sun"),
    ("Surface warming & energy flux alternation & surface energy balance", None),
    ("Lower atmospheric chemical transformation & generating sulfurous and photo-chemical Fog-smog", None),
    ("Local climate stability & variability", "chart"),
]
ix0 = 22
iw = 20
for i, (t, ic) in enumerate(impact_texts):
    cx = ix0 + i * (iw + 1.4)
    box(cx, 13, iw, 10, t, IMPACT_FILLS[i], WHITE_BORDER, INK, max_fs=8, icon=ic)
ctrl = box(146, 13, 9, 10, "Controlling factors & mechanisms of the changes and impacts", NAVY, NAVY, "white", max_fs=7.5, bold=True)
arrow((62, 22.5), (ix0 + 1 * (iw + 1.4), 18.2)); arrow((100, 22.5), (ix0 + 4 * (iw + 1.4), 18.2))
arrow((139.2, 15), (141.3, 15))

morph = box(62, 5, 42, 4.5, "Transformation of urban morphology", OLIVE_TEAL, OLIVE_TEAL, "white", max_fs=10, bold=True, icon="building")
result = box(107, 5, 35, 4.5, "Result, Discussion and Data Interpretation", CREAM, TEAL, INK, max_fs=9, icon="document")
thesis = box(148, 5, 22, 4.5, "The Thesis Writing", NAVY, NAVY, "white", max_fs=10.5, bold=True)
for i in range(6):
    cx = ix0 + i * (iw + 1.4)
    arrow((cx, 8), (62, 7.3))
arrow((124.5, 5), (89.5, 5))
arrow((124.5, 5), (137, 5), color=RED, lw=2.2)

ax.text(W / 2, -2, "Framework diagram redrawn at high resolution — structure, text and flow preserved from the original.",
        ha="center", va="top", fontsize=9, style="italic", color=MUTED)

plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.03)
out = "/home/user/Research-and-Academic-work/PhD_Thesis_Framework_Diagram/output/Thesis_Framework_Diagram_HD.png"
plt.savefig(out, dpi=200, facecolor=BG)
print("Wrote", out)
