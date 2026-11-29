const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, HeadingLevel } = require("docx");

function h1(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 300, after: 120 }, children: [new TextRun({ text, bold: true, size: 26 })] });
}
function p(text, opts = {}) {
  return new Paragraph({ spacing: { after: 100 }, children: [new TextRun({ text, size: 21, ...opts })] });
}
function bullet(text) {
  return new Paragraph({ bullet: { level: 0 }, spacing: { after: 60 }, children: [new TextRun({ text, size: 21 })] });
}

const doc = new Document({
  styles: { default: { document: { run: { font: "Calibri", size: 21 } } } },
  sections: [{
    properties: { page: { margin: { top: 1080, bottom: 1080, left: 1080, right: 1080 } } },
    children: [
      new Paragraph({ spacing: { after: 100 }, children: [new TextRun({ text: "Paper Gist — For Your Own Reference (Presentation Prep)", bold: true, size: 30 })] }),
      p("Machine Learning-Based Urban Morphological Signature Mapping Using Open Building Footprints and UMAP Clustering: A Grid-Based Assessment in Bhopal City", { italics: true }),
      p("Paper ID #1571358824 — IEEE AGERS 2026", { bold: true }),

      h1("1. What problem does this paper solve?"),
      p("Land-use/land-cover (LULC) classification tells you what category a patch of land falls into (residential, commercial, vacant), but it does NOT tell you the physical shape/intensity of the built form — how many buildings, how big, how densely packed. Bhopal (a Tier-II Indian city) has never had this kind of building-level, grid-based morphological characterization. This paper fills that gap using only free, open satellite-derived data."),

      h1("2. What data did we use, and how did we get it?"),
      bullet("Open Building Footprints (OBF) v3 — Google Research, pulled via Google Earth Engine (GEE): 143,864 individual building polygons for Bhopal."),
      bullet("World Settlement Footprint (WSF) 2015 — DLR, 10 m resolution settlement mask, also pulled via GEE: used as a complementary settlement-extent layer, NOT the primary building source."),
      bullet("Both layers were integrated in QGIS with a 1 km × 1 km analytical grid (495 cells total, UTM Zone 43N) covering the Bhopal Municipal Corporation boundary (~411 km²)."),
      bullet("423 of 495 cells (85.5%) had buildings in them; the remaining 72 boundary-margin cells (mostly open land/water) were zero-filled rather than discarded, so every one of the 495 cells gets a cluster label."),
      bullet("Buildings that cross a cell boundary were joined using an “intersects” rule — counted fully in EVERY cell they touch (not split or assigned to one cell by centroid). This can inflate counts/area at cell edges — an acknowledged limitation."),

      h1("3. How do the maps/figures connect? (the pipeline, step by step)"),
      p("This is the single most important thing to have in your head when presenting — it's one continuous pipeline, not separate unrelated analyses:"),
      bullet("Fig. 1 (map): shows the raw ingredients — the 1 km grid, the WSF mask, and the OBF footprints, all clipped to the Bhopal boundary. This is just the INPUT."),
      bullet("From Fig. 1's data, we compute 5 indicators per grid cell: building count, built-up density, and mean/max/standard-deviation of footprint area (Equations 1–6). We also compute 3 composite indices — OBF%, a normalized building-count term, a normalized WSF term, and from those the Urban Morphological Index (UMI) and its weighted version (UMIᵥ) (Equations 7–11)."),
      bullet("The 5 indicators (not UMI/UMIᵥ — those are separate composite indices used later for the spatial-autocorrelation check) are z-score standardized (Eq. 12) and fed into UMAP (Eq. 13), which compresses the 5-dimensional indicator space down to a 2-D embedding you can actually plot — this 2-D embedding IS Fig. 2 (the UMAP scatter plot)."),
      bullet("K-Means (k=6) is then run on that 2-D UMAP embedding (Eq. 14) to assign each of the 495 cells to one of 6 clusters — these are the colored dots in Fig. 2, and the bar-chart summaries of each cluster's average indicator values are Fig. 3 (the cluster-profile dashboard)."),
      bullet("Fig. 4 (the red/blue checkerboard map) is a COMPLETELY SEPARATE analysis from the clustering — it's Local Moran's I (LISA), a geography-based test (uses k=5 nearest-neighbor spatial weights) that finds where the Urban Morphological Index (UMI) is unusually HIGH next to other HIGH cells (red, “High-High”) or unusually LOW next to other LOW cells (blue, “Low-Low”), completely independent of the UMAP/K-Means clustering."),
      bullet("Fig. 5 (3-panel dashboard) ties everything together: panel (a) and (b) are the CLUSTER VALIDITY checks (silhouette scores — did K-Means actually find real separated groups, and is k=6 the best choice?); panel (c) is the GLOBAL Moran's I permutation test (a third, separate statistical check, using rook/4-neighbor contiguity, confirming the UMI surface overall is NOT randomly arranged in space: I=0.432, p=0.001)."),
      bullet("The one place the clustering (Fig. 2/3) and the spatial analysis (Fig. 4) are cross-checked against EACH OTHER: 45 of the 72 cells K-Means put in the “Urban Core” cluster (62.5%) also fall inside the significant LISA “High-High” hotspot from Fig. 4. This is presented as evidence that the Urban Core cluster specifically is real and spatially coherent — NOT proof that all six clusters are correct."),

      h1("4. Key formulas/indices to know cold"),
      bullet("Eq. 6 — Built-up density: Dᵢ = BAᵢ / A_grid,ᵢ × 100% (built-up area ÷ cell area)."),
      bullet("Eq. 10 — UMI (simple mean): UMIᵢ = (OBF_n,ᵢ + bld_n,ᵢ + WSF_n,ᵢ) / 3"),
      bullet("Eq. 11 — Weighted UMI: UMIᵥ,ᵢ = 0.4·OBF_n,ᵢ + 0.4·bld_n,ᵢ + 0.2·WSF_n,ᵢ  (weights recovered via regression, not a value confirmed from the original processing script — say this if asked)."),
      bullet("Eq. 12 — Z-score standardization: Z_ij = (X_ij − μ_j) / σ_j"),
      bullet("Eq. 14 — K-Means objective: minimize ΣΣ ||xᵢ − μ_k||² for K=6 clusters"),
      bullet("Eq. 15/16 — Moran's I (global form and local/LISA form): spatial autocorrelation — “do similar values cluster together in space, more than random chance would produce?”"),
      bullet("Silhouette coefficient: how well-separated a cluster is (−1 to 1, higher = better). Davies-Bouldin index: lower = better separation."),

      h1("5. Headline results (have these numbers ready)"),
      bullet("Six clusters: Open Land/Water (n=73), Sparse Peri-Urban (n=85), Low-Density Residential (n=70), Medium-Density Residential (n=62), Urban Core/High-Intensity Built-Up (n=72, highest density 0.32 & 962 buildings/cell), Compact Urban Fabric (n=133, largest avg. footprint 417 m²)."),
      bullet("Silhouette score (UMAP space, k=6) = 0.567. In the ORIGINAL (non-UMAP) indicator space it drops to 0.229 — reported honestly as a limitation, not hidden."),
      bullet("k=6 was chosen for INTERPRETABILITY, not because it's statistically optimal — k=9 and k=10 actually score higher on silhouette. Say this proactively if asked “why 6 clusters?”"),
      bullet("Stability check: re-ran the whole UMAP+K-Means pipeline across 10 random seeds and 9 UMAP hyperparameter settings — moderate-to-high agreement with original clusters (mean ARI ≈ 0.78–0.79), confirming the six-cluster structure isn't a fluke of one specific run."),
      bullet("Global Moran's I = 0.432 (Z=12.05, p=0.001) — strong, significant evidence the urban form is spatially clustered, not randomly scattered."),
      bullet("62.5% spatial overlap between the K-Means Urban Core cluster and the independently-computed LISA High-High hotspot — the paper's strongest single validation result."),

      h1("6. What this paper does NOT claim (be ready for this question)"),
      bullet("This is NOT an accuracy-validated classification against ground truth — no field survey or independent high-res imagery check was done on all 6 clusters (only the Urban Core got the LISA cross-check)."),
      bullet("It's cross-sectional (one time snapshot) — no change-over-time analysis."),
      bullet("A finer 250 m grid was NOT tested (named explicitly as future work, not done)."),
      bullet("The UMIᵥ formula's exact weights (0.4/0.4/0.2) were recovered through regression, not confirmed from original project files."),

      h1("7. Essential references/databases to remember"),
      bullet("Google Open Buildings v3 (Sirko et al., 2021, arXiv:2107.12283) — the building footprint source."),
      bullet("World Settlement Footprint 2015 (Marconcini et al., 2020, Scientific Data) — the settlement mask."),
      bullet("UMAP (McInnes, Healy & Melville, 2018, arXiv:1802.03426) — the dimensionality-reduction method."),
      bullet("K-Means (MacQueen, 1967) — the clustering algorithm."),
      bullet("Silhouette coefficient (Rousseeuw, 1987) and Davies-Bouldin index (Davies & Bouldin, 1979) — the two cluster-validity metrics."),
      bullet("Local Indicators of Spatial Association / LISA (Anselin, 1995); Moran's I (Moran, 1950); distance-based spatial association (Getis & Ord, 1992) — the spatial-autocorrelation methods."),
      bullet("Ghosh (2019) and National Commission on Population (2020) — Bhopal/India urban-growth context cited in the Introduction."),

      new Paragraph({ spacing: { before: 300 }, children: [new TextRun({ text: "This summary is drawn only from your own manuscript, supplementary file, and validation scripts — no outside sources were used.", italics: true, size: 19 })] }),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  const out = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/Paper_Gist_Summary_AGERS2026.docx";
  fs.writeFileSync(out, buf);
  console.log("Wrote", out);
});
