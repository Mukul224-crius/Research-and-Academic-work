const pptxgen = require("pptxgenjs");
const path = require("path");

const THEME = {
  name: "AGERS2026-Bhopal",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "16233B", lt1: "FFFFFF", dk2: "0B3C5D", lt2: "EAF1F8",
    accent1: "1E6FB8", accent2: "33A1A1", accent3: "FFB347",
    accent4: "FF5C8A", accent5: "5CE1A8", accent6: "8E7CFF",
    hlink: "1E6FB8", folHlink: "8E7CFF",
  },
};

const FIG_DIR = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/figures";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.3 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------------------------------------------------------------------
// Slide layouts (masters)
// ---------------------------------------------------------------------
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: "0B1220" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.9, y: 2.9, w: 11.3, h: 1.8, fontFace: THEME.headFontFace, fontSize: 32, bold: true, color: "FFFFFF", align: "left", valign: "top" }, text: "" } },
    { placeholder: { options: { name: "subtitle", type: "body", x: 0.9, y: 4.85, w: 11.5, h: 0.5, fontFace: THEME.bodyFontFace, fontSize: 16, color: "9FC3E8", align: "left", valign: "top" }, text: "" } },
  ],
});

pres.defineSlideMaster({
  title: "CONTENT_LIGHT",
  background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.9, fontFace: THEME.headFontFace, fontSize: 30, bold: true, color: "0B3C5D", align: "left", valign: "top" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.4, w: 12.1, h: 5.5, fontFace: THEME.bodyFontFace, fontSize: 16, color: "222222", align: "left", valign: "top" }, text: "" } },
    { text: { options: { x: 0.6, y: 7.1, w: 9, h: 0.3, fontFace: THEME.bodyFontFace, fontSize: 9, color: "8A8A8A" }, text: "IEEE AGERS 2026  —  Paper #1571358824" } },
    { text: { options: { x: 12.3, y: 7.1, w: 0.6, h: 0.3, fontFace: THEME.bodyFontFace, fontSize: 9, color: "8A8A8A", align: "right" }, text: "" } },
  ],
  slideNumber: { x: 12.7, y: 7.1, fontFace: THEME.bodyFontFace, fontSize: 9, color: "8A8A8A" },
});

pres.defineSlideMaster({
  title: "FIGURE_SLOT",
  background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.8, fontFace: THEME.headFontFace, fontSize: 28, bold: true, color: "0B3C5D", align: "left", valign: "top" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.2, w: 4.6, h: 5.6, fontFace: THEME.bodyFontFace, fontSize: 14.5, color: "222222", align: "left", valign: "top" }, text: "" } },
  ],
  slideNumber: { x: 12.7, y: 7.1, fontFace: THEME.bodyFontFace, fontSize: 9, color: "8A8A8A" },
});

pres.defineSlideMaster({
  title: "SECTION_DARK",
  background: { color: "0B3C5D" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.9, y: 3.1, w: 11.5, h: 1.3, fontFace: THEME.headFontFace, fontSize: 32, bold: true, color: "FFFFFF", align: "left", valign: "top" }, text: "" } },
  ],
});

// helper: bullet list
function bullets(items, opts = {}) {
  return items.map((t, i) => ({
    text: t,
    options: { bullet: { code: "25AA" }, breakLine: i < items.length - 1, paraSpaceAfter: 10, fontSize: opts.fontSize || 14.5, color: opts.color || "222222" },
  }));
}

function placeholderBox(slide, label, x, y, w, h) {
  slide.addShape("rect", { x, y, w, h, fill: { color: "F2F6FA" }, line: { color: "9FC3E8", width: 1.25, dashType: "dash" } });
  slide.addText(label, { x, y, w, h, align: "center", valign: "middle", fontFace: THEME.bodyFontFace, fontSize: 13, italic: true, color: "5A7A98", isTextBox: true });
}

// ---------------------------------------------------------------------
// Slide 1 - Title
// ---------------------------------------------------------------------
let s = pres.addSlide({ masterName: "TITLE_DARK" });
s.addText("Machine Learning-Based Urban Morphological Signature Mapping Using Open Building Footprints and UMAP Clustering", { placeholder: "title" });
s.addText("A Grid-Based Assessment in Bhopal City, India", { placeholder: "subtitle" });
s.addText([
  { text: "Mukul Maravi", options: { bold: true, breakLine: true } },
  { text: "Dr. Janki Prasad  •  Bikash Das (IEEE Member)", options: { breakLine: true } },
  { text: "Department of Geography, Faculty of Earth Science", options: { breakLine: true } },
  { text: "Indira Gandhi National Tribal University, Amarkantak, Madhya Pradesh, India", options: {} },
], { x: 0.9, y: 5.65, w: 9.5, h: 1.3, fontFace: THEME.bodyFontFace, fontSize: 14, color: "EAF1F8", isTextBox: true, lineSpacingMultiple: 1.15 });
s.addText("Paper #1571358824", { x: 0.9, y: 7.0, w: 4, h: 0.35, fontFace: THEME.bodyFontFace, fontSize: 12, color: "9FC3E8", isTextBox: true });
// IEEE AGERS 2026 styled text block (no official logo file available -- placeholder noted)
s.addShape("roundRect", { x: 9.8, y: 0.6, w: 3.0, h: 1.5, rectRadius: 0.1, fill: { color: "0B3C5D" }, line: { color: "1E6FB8", width: 1.5 } });
s.addText([
  { text: "IEEE", options: { bold: true, fontSize: 20, color: "FFFFFF", breakLine: true } },
  { text: "AGERS 2026", options: { bold: true, fontSize: 16, color: "9FC3E8" } },
], { x: 9.8, y: 0.6, w: 3.0, h: 1.5, align: "center", valign: "middle", isTextBox: true, fontFace: THEME.headFontFace });
s.addText("[Insert official IEEE AGERS 2026 logo here — not embedded automatically]", { x: 9.6, y: 2.2, w: 3.4, h: 0.5, fontSize: 9, italic: true, color: "5A7A98", align: "center", isTextBox: true });
s.addNotes("Welcome the audience. State your name, affiliation, and the paper title clearly. Mention this is a camera-ready presentation for IEEE AGERS 2026 (Paper #1571358824). Insert the official conference/journal logo into the top-right box before presenting.");

// ---------------------------------------------------------------------
// Slide 2 - Introduction / Problem Statement
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT_LIGHT" });
s.addText("Introduction — Why This Study?", { placeholder: "title" });
s.addText(bullets([
  "Rapid, often unplanned urban expansion has outpaced conventional planning tools in developing-country cities.",
  "Land-use/land-cover (LULC) classification captures coarse functional categories, but not physical morphology — building density, footprint size, or their spatial variability.",
  "India's urban population is projected to rise from 31.8% (2011) to 38.2% by 2036, with growth concentrated in understudied Tier-II/III cities.",
  "Bhopal, capital of Madhya Pradesh, combines a dense historic core with rapidly expanding peri-urban fringes — yet lacks a quantitative, grid-based characterization of its morphological heterogeneity.",
  "Objective: build a replicable, low-cost, machine-learning framework using only open building-footprint and settlement data to map and validate urban morphological signatures.",
]), { placeholder: "body" });
s.addNotes("Set up the gap: LULC tells you category, not physical form. Bhopal is representative of understudied Tier-II cities. State the objective clearly as the closing line.");

// ---------------------------------------------------------------------
// Slide 3 - Study Area & Data Acquisition
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "FIGURE_SLOT" });
s.addText("Study Area and Data Acquisition", { placeholder: "title" });
s.addText(bullets([
  "Study area: Bhopal Municipal Corporation, central Madhya Pradesh (~411 km²).",
  "1 km × 1 km analytical grid, UTM Zone 43N (WGS 84) — 495 grid cells total.",
  "Open Building Footprints (OBF) v3, Google Research — 143,864 building polygons, acquired via Google Earth Engine.",
  "World Settlement Footprint (WSF) 2015, DLR — 10 m settlement mask, used as a complementary layer.",
  "423 of 495 cells (85.5%) contain buildings; the remaining 72 boundary-margin cells are zero-filled (treated as the minimum, not discarded).",
  "Buildings crossing a cell boundary are joined using an “intersects” rule (counted in every cell touched).",
], { fontSize: 13.5 }), { placeholder: "body" });
placeholderBox(s, "[Insert Fig. 1: 1 km grid, WSF mask, and OBF footprints map]", 5.5, 1.2, 7.2, 5.6);
s.addNotes("This slide covers where the data came from and how it was prepared. Emphasize: 143,864 buildings, GEE acquisition, 495-cell grid, and the zero-fill / boundary-join handling as deliberate, documented choices.");

// ---------------------------------------------------------------------
// Slide 4 - Methodology Pipeline (full dashboard image)
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT_LIGHT" });
s.addText("Methodology Pipeline", { placeholder: "title" });
s.addImage({ path: path.join(FIG_DIR, "methodology_dashboard_fullHD.png"), x: 2.94, y: 1.3, w: 7.42, h: 5.8 });
s.addNotes("Walk through the 8-step pipeline left to right, top to bottom: data acquisition -> grid integration -> 5 field-level indicators (Eq. 1-9) -> standardization (Eq. 12) -> UMAP (Eq. 13) -> K-Means k=6 (Eq. 14) -> two independent validation branches (cluster-internal and spatial) -> six validated signatures as output.");

// ---------------------------------------------------------------------
// Slide 5 - Cluster Profiles / Six Signatures
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "FIGURE_SLOT" });
s.addText("Six Urban Morphological Signatures", { placeholder: "title" });
s.addText(bullets([
  "K-Means (k=6) on the 2-D UMAP embedding delineates six interpretable signatures.",
  "Open Land/Water (n=73) — near-zero building count and density.",
  "Sparse Peri-Urban (n=85) — low building count, small footprints.",
  "Low-Density Residential (n=70) — moderate footprint, low density.",
  "Medium-Density Residential (n=62) — intermediate on all indicators.",
  "Urban Core / High-Intensity Built-Up (n=72) — highest mean building count (962/cell) and density (0.32).",
  "Compact Urban Fabric (n=133) — largest mean (417 m²) and most variable (SD 736 m²) footprint size — large institutional/commercial structures.",
], { fontSize: 13 }), { placeholder: "body" });
placeholderBox(s, "[Insert Fig. 2: UMAP scatter plot]  +  [Insert Fig. 3: Cluster profile dashboard]", 5.5, 1.2, 7.2, 5.6);
s.addNotes("Name all six clusters and their one standout characteristic each. Urban Core and Compact Urban Fabric are the two to describe most confidently — they carry the paper's two headline numbers (962 buildings/cell; 417 m2 mean footprint).");

// ---------------------------------------------------------------------
// Slide 6 - Cluster Validity
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "FIGURE_SLOT" });
s.addText("Cluster Validity Assessment", { placeholder: "title" });
s.addText(bullets([
  "Silhouette + Davies-Bouldin computed in two independent feature spaces.",
  "UMAP embedding (n=495): silhouette = 0.567, Davies-Bouldin = 0.554.",
  "Original standardized 5-indicator space (n=422): silhouette drops to 0.229, Davies-Bouldin = 1.090 — reported transparently as a limitation.",
  "k-scan (k=2–10): k=6 is NOT the silhouette-maximizing solution — k=9 (0.598) and k=10 (0.592) score higher; k=6 is justified on typological interpretability, not statistical optimality.",
  "Stability check: 10 random seeds + 9 UMAP hyperparameter combinations — mean ARI ≈ 0.78–0.79 against the original labeling (moderate-to-high, imperfect agreement).",
  "Plain K-Means without UMAP (raw indicator space, k=6): silhouette = 0.406, agrees only weakly with the UMAP-based clustering (ARI = 0.29) — confirms UMAP materially reshapes the partition.",
], { fontSize: 13 }), { placeholder: "body" });
placeholderBox(s, "[Insert Fig. 5a/5b: Silhouette-by-cluster and silhouette-vs-k panels]", 5.5, 1.2, 7.2, 5.6);
s.addNotes("Be ready to explain WHY k=6 if asked: it is chosen for interpretability and correspondence with known urban-morphology classes, explicitly not because it is the statistically optimal k.");

// ---------------------------------------------------------------------
// Slide 7 - Spatial Autocorrelation Validation
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "FIGURE_SLOT" });
s.addText("Spatial Autocorrelation Validation", { placeholder: "title" });
s.addText(bullets([
  "Two independent Moran's I analyses, kept separate because they use different spatial-weights definitions.",
  "Global Moran's I (rook/4-neighbor contiguity) on the composite UMI surface: I = 0.432, Z = 12.05, p = 0.001 (999-permutation test) — strong, significant positive spatial autocorrelation.",
  "Local Moran's I / LISA (k = 5 nearest-neighbor weights): 71 cells form a significant High-High cluster (mean UMI = 0.462) in the historic core; 58 cells form a Low-Low cluster (mean UMI = 0.208) at the periphery.",
  "Cross-validation: 45 of 72 cells in the K-Means Urban Core cluster (62.5%) also fall within the significant LISA High-High hotspot.",
  "This corroborates the Urban Core cluster specifically as a genuine, spatially coherent concentration — it is NOT an independent accuracy assessment of the full six-cluster classification.",
], { fontSize: 13.5 }), { placeholder: "body" });
placeholderBox(s, "[Insert Fig. 4: LISA cluster map]  +  [Insert Fig. 5c: Global Moran's I permutation test]", 5.5, 1.2, 7.2, 5.6);
s.addNotes("Keep the two Moran's I analyses clearly separate when explaining: global = 'is the whole surface spatially structured' (yes); local/LISA = 'where specifically are the hot and cold spots'. The 62.5% number is the paper's single strongest validation result — state it precisely.");

// ---------------------------------------------------------------------
// Slide 8 - Limitations, Conclusion & Future Work
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT_LIGHT" });
s.addText("Limitations, Conclusion and Future Work", { placeholder: "title" });
s.addText(bullets([
  "Cross-sectional analysis — does not capture temporal morphological change.",
  "A finer 250 m grid was not evaluated in this round — identified as priority future work, together with a multi-resolution sensitivity analysis.",
  "Boundary-crossing buildings are attributed to every intersecting cell, which can inflate counts/area at cell edges.",
  "k=6 is typologically motivated, not a uniquely determined ground truth — stability analysis shows moderate-to-high but imperfect agreement across seeds/hyperparameters.",
  "Cluster labels have not yet been validated against independent ground-truth imagery or socioeconomic data — named explicitly as priority future work.",
  "Conclusion: a replicable, transparently validated, low-cost framework for morphology-based urban monitoring — designed for extension to other data-scarce Indian cities, pending independent testing in those settings.",
]), { placeholder: "body" });
s.addNotes("Close by restating the honest scope: favorable results (global Moran's I, 62.5% overlap) AND unfavorable ones (weaker raw-space silhouette, k=6 not silhouette-optimal) are both reported. This transparency is a strength, not a weakness — say so if asked.");

// ---------------------------------------------------------------------
// Slide 9 - References
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT_LIGHT" });
s.addText("References", { placeholder: "title" });
const refs = [
  "[1] Jochem, W.C. et al. Classifying settlement types from multi-scale spatial patterns of building footprints. Environ. Plan. B 2021, 48, 1161–1179.",
  "[2] McInnes, L.; Healy, J.; Melville, J. UMAP: Uniform Manifold Approximation and Projection. arXiv:1802.03426, 2018.",
  "[3] Anselin, L. Local Indicators of Spatial Association—LISA. Geogr. Anal. 1995, 27, 93–115.",
  "[4] Marconcini, M. et al. Outlining where humans live: the World Settlement Footprint 2015. Sci. Data 2020, 7, 242.",
  "[5] MacQueen, J. Some methods for classification and analysis of multivariate observations. 1967.",
  "[6] Ghosh, S. A city growth and LULC change: a case study of Bhopal, India. Model. Earth Syst. Environ. 2019, 5, 1569–1578.",
  "[7] Rousseeuw, P.J. Silhouettes: interpretation and validation of cluster analysis. J. Comput. Appl. Math. 1987, 20, 53–65.",
  "[8] Davies, D.L.; Bouldin, D.W. A Cluster Separation Measure. IEEE TPAMI 1979, 1, 224–227.",
  "[9] Sirko, W. et al. Continental-Scale Building Detection from High Resolution Satellite Imagery. arXiv:2107.12283, 2021.",
  "[10] National Commission on Population. Population Projections for India and States 2011–2036. 2020.",
  "[11] Getis, A.; Ord, J.K. The Analysis of Spatial Association by Use of Distance Statistics. Geogr. Anal. 1992, 24, 189–206.",
  "[12] Moran, P.A.P. Notes on Continuous Stochastic Phenomena. Biometrika 1950, 37, 17–23.",
  "[13] Wu, C.; Wang, J.; Wang, M.; Kraak, M.-J. Machine learning-based characterization of urban morphology with the street pattern. Comput. Environ. Urban Syst. 2024, 109, 102078.",
  "[14] Al-Oqab, K.T.; Genovese, P.V. Morphometric Signatures of Urban Blocks in Sana'a Old City. Buildings 2026, 16, 3334.",
  "[15] Das, B.; Prasad, J. Cellular Automata (CA) and AI-based RNN Approaches to LULC Dynamics using Landsat Data in Haldia, India. Remote Sens. Earth Syst. Sci. 2025, 8, 1223–1243.",
];
s.addText(refs.map((t, i) => ({ text: t, options: { breakLine: i < refs.length - 1, paraSpaceAfter: 6, fontSize: 11.5 } })), { placeholder: "body", fontSize: 11.5, valign: "top" });
s.addNotes("You don't need to read every reference aloud — mention the 5 or 6 that ground the core method (OBF/Sirko, WSF/Marconcini, UMAP/McInnes, K-Means/MacQueen, Silhouette/Rousseeuw, LISA/Anselin) if asked about the methodological basis.");

// ---------------------------------------------------------------------
// Slide 10 - Thank You
// ---------------------------------------------------------------------
s = pres.addSlide({ masterName: "SECTION_DARK" });
s.addText("Thank You", { placeholder: "title" });
s.addText([
  { text: "Questions and discussion welcome.", options: { breakLine: true, fontSize: 16 } },
  { text: "Mukul Maravi  •  research.mukul.maravi@igntu.ac.in", options: { breakLine: true, fontSize: 13 } },
  { text: "Department of Geography, Faculty of Earth Science, IGNTU, Amarkantak, India", options: { fontSize: 13 } },
], { x: 0.9, y: 4.6, w: 11.5, h: 1.6, color: "EAF1F8", fontFace: THEME.bodyFontFace, isTextBox: true, lineSpacingMultiple: 1.2 });
s.addNotes("Thank the organizers, reviewers, and audience. Invite questions.");

(async () => {
  const out = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/AGERS2026_Presentation.pptx";
  await pres.writeFile({ fileName: out });
  const { applyTheme } = require("/root/.claude/skills/synced/6fa76c2c-77b3-4f43-8365-b1b200434ad2_afc6c8bc-122b-44dd-a9e5-c9448de209bc/pptx/scripts/apply_theme.js");
  await applyTheme(out, THEME);
  console.log("Wrote", out);
})();
