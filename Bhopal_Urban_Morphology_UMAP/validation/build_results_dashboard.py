"""
Results Statistical Dashboard for the AGERS 2026 UMAP paper poster/PPT.
A 2x3 panel of real validation statistics already computed in this project
(stability_*.csv, k_scan_silhouette.csv, Cluster_Profile_Table.csv, and the
manuscript's own Moran's I / overlap figures) -- styled to match an
IEEE-standard scientific dashboard look (light background, consistent
categorical palette, clean typography). Nothing here is estimated or
invented; every number traces to an existing CSV or the manuscript text.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge, Circle
import matplotlib.gridspec as gridspec

OUT = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/figures/results_statistical_dashboard.png"

BG = "#FFFFFF"
INK = "#1B2430"
MUTED = "#5B6B7C"
GRID = "#E3E9EF"
ACCENT = "#2E6E8E"

# Cluster identity -- same names/colors already used for Fig. 2 (UMAP scatter)
cluster_names = ["Low-Density\nResidential", "Open Land/\nWater", "Urban Core/\nHigh-Intensity",
                  "Medium-Density\nResidential", "Sparse\nPeri-Urban", "Compact\nUrban Fabric"]
cluster_colors = ["#4DAF4A", "#A6D854", "#377EB8", "#F781BF", "#FFDB6F", "#6A3D9A"]
n_cells = np.array([70, 73, 72, 62, 85, 133])
bld_count = np.array([71.6, 2.0, 962.3, 403.8, 31.0, 315.0])
density = np.array([0.02, 0.00, 0.32, 0.08, 0.01, 0.12])
mean_area = np.array([247.16, 10.43, 343.92, 179.76, 107.07, 416.92])
max_area = np.array([1940.45, 17.00, 5317.01, 2115.31, 381.57, 6674.99])
sd_area = np.array([348.67, 6.56, 482.23, 231.87, 83.41, 735.70])

# Stability scan data (validation/stability_seed_scan.csv, stability_umap_hyperparam_scan.csv)
seed_ari = np.array([0.9280214202757666, 0.9242105889402299, 0.7030130987557535, 0.7772933599684848,
                     0.7964326754321243, 0.7893550072015049, 0.6966314109857367, 0.8005406946977953,
                     0.8007893550268879, 0.6911121801472946])
hyper_ari = np.array([0.8209628038079573, 0.9358727180495998, 0.8802502102805982, 0.6755718534325655,
                      0.7539758498384521, 0.6961265220625773, 0.7166637149450069, 0.8049986838058693,
                      0.7429849387713776])

# k-scan (validation/k_scan_silhouette.csv)
k_vals = np.array([2, 3, 4, 5, 6, 7, 8, 9, 10])
k_sil = np.array([0.8436, 0.5883, 0.5516, 0.5099, 0.5669, 0.5784, 0.5803, 0.5979, 0.5923])

plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.edgecolor": GRID})

fig = plt.figure(figsize=(19.2, 11.5), dpi=150)
fig.patch.set_facecolor(BG)
gs = gridspec.GridSpec(2, 3, figure=fig, wspace=0.32, hspace=0.55,
                        left=0.045, right=0.98, top=0.83, bottom=0.11)

fig.text(0.5, 0.975, "Results Statistical Dashboard", ha="center", fontsize=24, weight="bold", color=INK)
fig.text(0.5, 0.945, "Cluster validity, stability, profile and spatial-validation statistics — Bhopal UMAP + K-Means framework",
         ha="center", fontsize=13.5, style="italic", color=MUTED)

def panel_title(ax, text):
    ax.set_title(text, fontsize=14.5, weight="bold", color=ACCENT, loc="left", pad=10)

# ---- (a) Clustering stability: ARI distribution ----
ax = fig.add_subplot(gs[0, 0])
panel_title(ax, "3.1  Clustering Stability (ARI)")
parts = ax.violinplot([seed_ari, hyper_ari], showmeans=True, showextrema=True)
for pc, c in zip(parts['bodies'], ["#2E6E8E", "#A6631B"]):
    pc.set_facecolor(c); pc.set_alpha(0.55); pc.set_edgecolor(c)
for key in ("cmeans", "cmaxes", "cmins", "cbars"):
    parts[key].set_color("#444444"); parts[key].set_linewidth(1.2)
ax.set_xticks([1, 2]); ax.set_xticklabels(["10 random seeds", "9 UMAP settings"], fontsize=12)
ax.set_ylabel("Adjusted Rand Index vs.\noriginal k=6 labeling", fontsize=11.5)
ax.axhline(0.29, color="#B0453A", linestyle="--", linewidth=1.3)
ax.text(1.5, 0.235, "raw-space K-Means baseline (ARI = 0.29)", fontsize=9.5, color="#B0453A",
        ha="center", va="center", bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none"))
ax.set_ylim(0.2, 1.02)
ax.grid(axis="y", color=GRID, linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)

# ---- (b) Cluster validity metrics table ----
ax = fig.add_subplot(gs[0, 1]); ax.axis("off")
panel_title(ax, "3.2  Cluster Validity Metrics")
rows = [
    ["Metric", "UMAP space\n(n=495)", "Raw indicator\nspace (n=422)"],
    ["Silhouette", "0.567", "0.229"],
    ["Davies-Bouldin", "0.554", "1.090"],
]
tbl = ax.table(cellText=rows, loc="center", cellLoc="center", bbox=[0.0, 0.42, 1.0, 0.46])
tbl.auto_set_font_size(False); tbl.set_fontsize(14.5)
for (r, c), cell in tbl.get_celld().items():
    cell.set_edgecolor(GRID)
    cell.set_height(cell.get_height() * 1.15)
    if r == 0:
        cell.set_facecolor("#E9EEF3"); cell.set_text_props(weight="bold", color=INK)
    else:
        cell.set_facecolor("white")
ax.text(0.5, 0.20, "k-scan (k=2–10): k=6 is NOT silhouette-optimal\n(k=9: 0.598, k=10: 0.592) — chosen for\ntypological interpretability over statistical\noptimality.",
        ha="center", va="center", fontsize=13, color=MUTED, transform=ax.transAxes,
        bbox=dict(boxstyle="round,pad=0.6", fc="#F4F7FA", ec=GRID))

# ---- (c) Cluster profile constellation (radar) ----
ax = fig.add_subplot(gs[0, 2], projection="polar")
panel_title(ax, "3.3  Cluster Profile Constellation")
indicators = ["Building\nCount", "Density", "Mean\nArea", "Max\nArea", "SD\nArea"]
data_matrix = np.vstack([bld_count, density, mean_area, max_area, sd_area])
norm = (data_matrix - data_matrix.min(axis=1, keepdims=True)) / (data_matrix.max(axis=1, keepdims=True) - data_matrix.min(axis=1, keepdims=True))
angles = np.linspace(0, 2 * np.pi, len(indicators), endpoint=False).tolist()
angles += angles[:1]
ax.set_theta_offset(np.pi / 2); ax.set_theta_direction(-1)
ax.set_xticks(angles[:-1]); ax.set_xticklabels(indicators, fontsize=10.5)
ax.set_yticks([0.25, 0.5, 0.75, 1.0]); ax.set_yticklabels(["0.25", "0.5", "0.75", "1.0"], fontsize=8, color=MUTED)
ax.set_ylim(0, 1)
for i in range(6):
    vals = norm[:, i].tolist(); vals += vals[:1]
    ax.plot(angles, vals, color=cluster_colors[i], linewidth=1.8, label=cluster_names[i].replace("\n", " "))
    ax.fill(angles, vals, color=cluster_colors[i], alpha=0.05)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, fontsize=8.6, frameon=False)
ax.grid(color=GRID)

# ---- (d) k-scan: silhouette vs k ----
ax = fig.add_subplot(gs[1, 0])
panel_title(ax, "3.4  Silhouette vs. k (k-scan)")
ax.plot(k_vals, k_sil, color="#2E6E8E", linewidth=1.8, zorder=2)
ax.scatter(k_vals, k_sil, color="#2E6E8E", s=55, zorder=3)
k6_idx = list(k_vals).index(6)
ax.scatter([6], [k_sil[k6_idx]], color="#A6631B", s=140, zorder=4, edgecolor="white", linewidth=1.2)
ax.annotate("k = 6 (used)", (6, k_sil[k6_idx]), textcoords="offset points", xytext=(10, -16),
            fontsize=11, color="#A6631B", weight="bold")
ax.annotate("k = 9 (max—not used)", (9, k_sil[7]), textcoords="offset points", xytext=(-15, 10),
            fontsize=10, color=MUTED)
ax.set_xlabel("k (number of clusters)", fontsize=11.5); ax.set_ylabel("Silhouette score (UMAP space)", fontsize=11.5)
ax.set_xticks(k_vals)
ax.grid(color=GRID, linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)

# ---- (e) Cluster size distribution (donut) ----
ax = fig.add_subplot(gs[1, 1])
ax.set_aspect("equal")
panel_title(ax, "3.5  Cluster Size Distribution")
wedges, _ = ax.pie(n_cells, colors=cluster_colors, startangle=90, counterclock=False,
                    wedgeprops=dict(width=0.42, edgecolor="white", linewidth=1.5))
for w, n, c in zip(wedges, n_cells, cluster_names):
    ang = np.deg2rad((w.theta1 + w.theta2) / 2)
    ax.annotate(f"{n}\n({n/495*100:.0f}%)", (0.78 * np.cos(ang), 0.78 * np.sin(ang)),
                ha="center", va="center", fontsize=9.5, weight="bold", color="white" if c not in ("#A6D854", "#FFDB6F") else INK)
ax.text(0, 0, "495\ngrid cells", ha="center", va="center", fontsize=13, weight="bold", color=INK)
ax.legend(wedges, [n.replace("\n", " ") for n in cluster_names], loc="upper center",
          bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=8.6, frameon=False)

# ---- (f) Summary stat rings ----
ax = fig.add_subplot(gs[1, 2]); ax.axis("off")
panel_title(ax, "3.6  Summary / Validation")
# Size the data range to this subplot's own physical box so equal-aspect
# circles fill the full panel with no letterboxing or distortion.
pos = ax.get_position()
fig_w_in, fig_h_in = fig.get_size_inches()
box_w_in, box_h_in = pos.width * fig_w_in, pos.height * fig_h_in
ar = box_w_in / box_h_in
ax.set_xlim(0, ar); ax.set_ylim(0, 1.0); ax.set_aspect("equal")

def stat_ring(ax, cx, cy, r, frac, color, big_text, label):
    ax.add_patch(Wedge((cx, cy), r, 90, 90 - 360, width=r * 0.30, facecolor=GRID, zorder=1))
    ax.add_patch(Wedge((cx, cy), r, 90, 90 - 360 * frac, width=r * 0.30, facecolor=color, zorder=2,
                        edgecolor="white", linewidth=0.5))
    ax.text(cx, cy + 0.01, big_text, ha="center", va="center", fontsize=16.5, weight="bold", color=INK, zorder=3)
    ax.text(cx, cy - r - 0.10, label, ha="center", va="top", fontsize=11.5, color=MUTED)

cx_positions = [ar * 0.19, ar * 0.5, ar * 0.81]
r_ring = min(0.40, ar * 0.16)
cy_ring = 0.70
stat_ring(ax, cx_positions[0], cy_ring, r_ring, 423 / 495, "#2E6E8E", "85.5%", "Populated cells\n(423 / 495)")
stat_ring(ax, cx_positions[1], cy_ring, r_ring, 0.625, "#A6631B", "62.5%", "Urban Core ∩ LISA\nHigh-High overlap")
stat_ring(ax, cx_positions[2], cy_ring, r_ring, 0.432, "#5E6B8C", "I = 0.432", "Global Moran's I\n(p = 0.001)")
ax.text(ar / 2, 0.08, "71 High-High / 58 Low-Low significant\nLISA cells (999-permutation test)",
        ha="center", va="center", fontsize=11.5, color=MUTED)

fig.text(0.5, 0.025, "Source: Maravi, Prasad & Das (2026), IEEE AGERS 2026, Paper #1571358824 — validation/*.csv",
         ha="center", fontsize=9.5, style="italic", color=MUTED)

plt.savefig(OUT, dpi=150, facecolor=BG)
print("Wrote", OUT)
