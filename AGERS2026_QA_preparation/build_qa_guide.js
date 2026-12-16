// Builds the AGERS 2026 conference Q&A preparation guide (Word). Facts checked against the revised
// manuscript, Supplementary File, narration script and Bhopal_Urban_Morphology_UMAP/data.
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
        AlignmentType, LevelFormat, BorderStyle, Footer, PageNumber } = require("docx");

const FONT = "Arial", W = 9638; // A4 with 2 cm margins
const ACC = "1F4E79", SOFT = "EAF1F8", WARN = "FFF4E5", OK = "EAF6EC";
const r = (t, o = {}) => new TextRun({ text: t, font: FONT, size: 22, ...o });
const p = (runs, o = {}) => new Paragraph({ children: Array.isArray(runs) ? runs : [r(runs)], spacing: { after: 120, line: 276 }, ...o });
const h1 = t => new Paragraph({ children: [r(t, { bold: true, size: 32, color: ACC })], spacing: { before: 360, after: 160 }, keepNext: true,
  border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: ACC, space: 4 } } });
const h2 = t => new Paragraph({ children: [r(t, { bold: true, size: 26, color: ACC })], spacing: { before: 240, after: 100 }, keepNext: true });
const bullet = (runs) => new Paragraph({ numbering: { reference: "b", level: 0 }, children: Array.isArray(runs) ? runs : [r(runs)], spacing: { after: 60, line: 276 } });
const label = (t, color) => r(t + "  ", { bold: true, color, size: 20 });

function box(children, fill) {
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W], rows: [new TableRow({ children: [
    new TableCell({ width: { size: W, type: WidthType.DXA }, shading: { type: ShadingType.CLEAR, fill, color: "auto" },
      margins: { top: 120, bottom: 120, left: 180, right: 180 },
      borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE },
                 left: { style: BorderStyle.SINGLE, size: 24, color: ACC } }, children })] })] });
}
function table(head, rows, widths) {
  const cell = (t, i, hdr) => new TableCell({ width: { size: widths[i], type: WidthType.DXA },
    shading: hdr ? { type: ShadingType.CLEAR, fill: ACC, color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({ children: [r(String(t), { size: 20, bold: hdr, color: hdr ? "FFFFFF" : "000000" })] })] });
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: head.map((t, i) => cell(t, i, true)) }),
           ...rows.map(row => new TableRow({ cantSplit: true, children: row.map((t, i) => cell(t, i, false)) }))] });
}
const gap = () => new Paragraph({ children: [], spacing: { after: 80 } });

// Q&A block: question, likelihood, answer (spoken), optional notes
function qa(n, q, likely, answer, notes = [], warn = null) {
  const out = [new Paragraph({ keepNext: true, spacing: { before: 240, after: 80 }, children: [
    r(typeof n === "number" ? `Q${n}. ` : `${n}. `, { bold: true, color: ACC, size: 24 }), r(q, { bold: true, size: 24 }),
    ...(likely ? [r(`   ${likely}`, { size: 18, color: "B45F06", bold: true })] : [])] })];
  out.push(box([p([label("SAY", ACC), r(answer, { italics: true })], { spacing: { after: 40, line: 276 } }),
                ...notes.map(t => p([label("KNOW", "385723"), r(t)], { spacing: { after: 40, line: 276 } }))], SOFT));
  if (warn) out.push(gap(), box([p([label("AVOID", "B45F06"), r(warn)], { spacing: { after: 0 } })], WARN));
  return out;
}

const C = [];
// ---------------- cover
C.push(new Paragraph({ children: [r("AGERS 2026 · Conference Q&A Preparation", { bold: true, size: 40, color: ACC })], spacing: { after: 120 } }));
C.push(p([r("Machine Learning-Based Urban Morphological Signature Mapping Using Open Building Footprints and UMAP Clustering: A Grid-Based Assessment in Bhopal City", { size: 24 })]));
C.push(p([r("Paper ID 1571358824 · Mukul Maravi", { color: "595959" })]));
C.push(box([
  p([r("How to use this document", { bold: true, color: ACC })]),
  bullet("Read the 'Numbers to memorise' card first; most questions are answered by one of those numbers."),
  bullet("Practise each SAY answer aloud until you can give it in about 30 seconds without reading."),
  bullet("KNOW notes are background facts for follow-up questions; AVOID boxes are statements that would be wrong."),
  bullet("Every number here was checked against your revised manuscript, Supplementary File and project data."),
], SOFT));

// ---------------- what the audience will focus on
C.push(h1("1. Where the questions will come from"));
C.push(p("A technically experienced audience will mostly probe five decisions in your work:"));
[["Method choice", "Why UMAP and K-Means (not PCA, DBSCAN, hierarchical)?"],
 ["Indicators", "How the five morphological indicators were derived from building footprints."],
 ["k = 6", "Why six clusters when the silhouette score is higher at k = 2, 9 and 10?"],
 ["Validation", "Whether your validation is truly independent of the clustering."],
 ["Meaning", "What the six signatures actually tell us about Bhopal."]].forEach(([a, b]) =>
  C.push(bullet([r(a + ": ", { bold: true }), r(b)])));

// ---------------- numbers card
C.push(h1("2. Numbers to memorise"));
C.push(table(["Item", "Value"], [
  ["Grid", "1 km × 1 km over the Bhopal Municipal Corporation boundary; 495 cells"],
  ["Populated / empty cells", "423 populated (85.5%); 72 with no buildings (zero-filled)"],
  ["Buildings", "143,864 Open Buildings v3 polygons (Google Research, via GEE)"],
  ["Settlement data", "World Settlement Footprint (WSF) 2015 (DLR)"],
  ["Clustering inputs", "5 indicators: building count, built-up density, mean, max and SD of footprint area (z-scored)"],
  ["UMAP", "n_neighbors 15, min_dist 0.10, 2 components, Euclidean, random_state 42"],
  ["K-Means", "k = 6, random_state 42, n_init 10"],
  ["Silhouette / DB (UMAP space)", "0.567 / 0.554 (n = 495)"],
  ["Silhouette / DB (original space)", "0.229 / 1.090 (n = 422)"],
  ["k-scan silhouettes", "k = 2: 0.844 · k = 6: 0.567 · k = 9: 0.598 · k = 10: 0.592"],
  ["Stability (ARI)", "Seeds: mean 0.791 (0.691–0.928) · Parameters: mean 0.781 (0.676–0.936)"],
  ["K-Means without UMAP", "Silhouette 0.406, DB 0.963, ARI 0.294 vs your clusters"],
  ["Global Moran's I (UMI, rook)", "I = 0.432, Z = 12.05, p = 0.001 (999 permutations)"],
  ["LISA (k = 5 nearest neighbours)", "71 High–High (mean UMI 0.462), 58 Low–Low (0.208), 4 Low–High; 133 significant, 61 after FDR"],
  ["Urban Core ∩ High–High", "45 of 72 cells = 62.5%"],
  ["UMI", "Mean of obf_n, bld_n, wsf_n; weighted UMI = 0.4·obf_n + 0.4·bld_n + 0.2·wsf_n"],
], [3300, 6338]));

// ---------------- Q&A
C.push(h1("3. The 15 most likely questions"));
const Q = [
 ["What is the main research gap in your study?", "Very likely",
  "Conventional land-use and land-cover classification identifies functional categories such as residential, vegetation and water, but it does not describe the physical structure of the built environment. Our study fills that gap with a grid-based framework that uses building-footprint characteristics to identify distinct urban morphological signatures, demonstrated for Bhopal with open data and machine learning.",
  ["Your contribution is morphological characterisation, not building detection or LULC classification."]],
 ["Why did you select Bhopal as your study area?", "",
  "Bhopal is a fast-growing Tier-II city with a dense historic core, several large lakes, expanding residential areas and peri-urban growth. These contrasting settlement structures make it a good test of spatial heterogeneity in urban form, and quantitative grid-based characterisation of its morphology has been limited.", []],
 ["Why did you use a 1 km × 1 km grid?", "Very likely",
  "A regular 1 km grid gives a consistent spatial unit for aggregating building characteristics and comparing them across the municipal area, and it gives most cells enough buildings for stable statistics such as the standard deviation of footprint area. We acknowledge that 1 km averages out neighbourhood-scale variation; a multi-resolution sensitivity analysis is planned future work.",
  ["Follow-up 'Why not 250 m?': it was not evaluated. At finer resolution many peripheral cells would contain very few buildings, so indicators such as footprint-area variability would become unreliable.",
   "Density is normalised by each cell's own (possibly clipped) area, so boundary cells are compared by density rather than raw count."]],
 ["Why Open Building Footprints rather than satellite LULC data?", "",
  "We are interested in physical building morphology, not just land-cover categories. Open Buildings gives individual building polygons, so we can derive building count, footprint area, density and footprint-size variability, which describe settlement structure far more directly than LULC classes.", []],
 ["What is the role of the World Settlement Footprint 2015?", "",
  "WSF is a complementary settlement-extent layer. Open Buildings provides individual building geometry, while WSF adds a settlement-level view. WSF enters the composite Urban Morphological Index used in the spatial-autocorrelation analysis; it is not one of the five clustering inputs.",
  ["OBF and WSF differ in date, resolution and detection method, so the study is cross-sectional and makes no claim about change over time."]],
 ["Which morphological indicators did you use for clustering?", "Very likely",
  "Five indicators per grid cell: building count, built-up density, and the mean, maximum and standard deviation of building footprint area. Together they capture building abundance, spatial coverage and footprint-size character. We z-score standardised them before UMAP.",
  ["The UMI and weighted UMI are separate composites used for Moran's I and LISA. Never describe the UMI as a sixth clustering input."]],
 ["Why did you use UMAP instead of PCA?", "Very likely",
  "PCA is linear and captures directions of maximum variance. UMAP is non-linear and preserves local neighbourhood relationships. Building density and footprint characteristics relate non-linearly, so we used UMAP to represent the five-dimensional indicator space in two dimensions before clustering.",
  ["If asked 'Is UMAP always better?': No. It depends on the data and the objective; a formal comparison with PCA is useful future work."]],
 ["What UMAP parameters did you use?", "",
  "Fifteen nearest neighbours, a minimum distance of 0.10, two output dimensions, Euclidean distance and random state 42.",
  ["Sensitivity was tested over n_neighbors 10, 15, 30 and min_dist 0.0, 0.1, 0.3 (nine combinations)."]],
 ["Why did you select K-Means with six clusters?", "Extremely likely",
  "We scanned k from 2 to 10. The silhouette score did not identify six as statistically optimal: k = 2 scores highest but only splits urban from non-urban, and k = 9 and 10 score slightly higher than six. We chose six because it gives the most interpretable typology of Bhopal's urban form, consistent with established morphology classes. So the choice is based on interpretability, and we say so explicitly in the paper.",
  ["k = 2: 0.844 · k = 6: 0.567 · k = 9: 0.598 · k = 10: 0.592."],
  "Never say six clusters were chosen because they gave the highest silhouette score; that is false."],
 ["How did you validate the clustering results?", "Extremely likely",
  "We used three complementary checks. First, internal validity: silhouette and Davies–Bouldin indices in both the UMAP embedding and the original standardised indicator space. Second, stability: the adjusted Rand index across ten random seeds and nine UMAP parameter combinations. Third, spatial coherence: global and local Moran's I. Together these show internal separation, stability and spatial structure, but they do not replace independent ground-truth validation, which is future work.",
  ["Describe these as 'internal validity, stability and spatial-coherence assessments', not as accuracy."]],
 ["Why is the silhouette score lower in the original feature space?", "",
  "In the two-dimensional UMAP embedding the silhouette is 0.567; with the same labels in the original five-indicator space it falls to 0.229, and Davies–Bouldin rises from 0.554 to 1.090. So the clusters are more clearly separated in the UMAP representation, and part of the apparent separation comes from the dimensionality reduction. We report this openly as a limitation.",
  ["The original-space check used 422 cells; see the difficult question on 422 vs 423 below."]],
 ["What does the adjusted Rand index tell us?", "",
  "The adjusted Rand index measures agreement between two clusterings, corrected for chance. We used it to see whether the six-cluster solution stays the same when the random seed or UMAP parameters change. Mean ARI was 0.79 across ten seeds and 0.78 across nine parameter combinations, which indicates moderate-to-high but imperfect stability.",
  ["ARI here compares runs with your own original labels. It is not an accuracy percentage against ground truth."]],
 ["What is Moran's I, and why did you use it?", "Very likely",
  "Moran's I measures spatial autocorrelation, that is, whether similar values sit next to each other. Global Moran's I on the Urban Morphological Index was 0.432, with Z = 12.05 and a permutation p-value of 0.001, so high and low values form contiguous clusters. Local Moran's I identified significant High–High clusters in the historic core and Low–Low clusters at the periphery.",
  ["71 High–High and 58 Low–Low cells; 133 nominally significant, 61 after FDR correction.",
   "The two analyses use different neighbourhoods: global Moran's I used rook contiguity (4 neighbours); LISA used k = 5 nearest neighbours."]],
 ["Does the 62.5% overlap prove that all six clusters are accurate?", "Very likely",
  "No. The 62.5% applies only to the Urban Core cluster: 45 of its 72 cells also fall within the significant LISA High–High hotspot. That corroborates the Urban Core cluster spatially, but it does not validate the whole six-cluster classification; that needs independent reference data.", []],
 ["What is the practical application of your research?", "",
  "The framework helps planners see where different physical settlement structures occur, such as compact built-up areas, low-density residential areas and emerging peri-urban zones. That supports preliminary urban monitoring, infrastructure assessment and spatial planning. Before specific planning decisions it should be combined with land-use, socioeconomic and infrastructure data.", []],
];
Q.forEach((q, i) => qa(i + 1, ...q).forEach(x => C.push(x)));

// ---------------- signatures
C.push(h1("4. The six morphological signatures"));
C.push(p("Be able to describe each cluster without looking at the slide."));
C.push(table(["Cluster", "Name", "Cells", "Mean bldg count", "Mean density", "Mean footprint (m²)", "SD footprint (m²)"], [
  ["0", "Low-Density Residential", "70", "71.6", "0.02", "247.16", "348.67"],
  ["1", "Open Land / Water", "73", "2.0*", "0.00", "10.43*", "6.56*"],
  ["2", "Urban Core / High-Intensity Built-Up", "72", "962.3", "0.32", "343.92", "482.23"],
  ["3", "Medium-Density Residential", "62", "403.8", "0.08", "179.76", "231.87"],
  ["4", "Sparse Peri-Urban", "85", "31.0", "0.01", "107.07", "83.41"],
  ["5", "Compact Urban Fabric", "133", "315.0", "0.12", "416.92", "735.70"],
], [1000, 2338, 800, 1400, 1100, 1500, 1500]));
C.push(p([r("* Cluster 1 footprint statistics come from a single populated cell (grid id 1009, 2 buildings); its other 72 cells have no buildings. If asked, say the cluster is essentially empty and these figures describe one cell.", { size: 18, color: "595959" })], { spacing: { before: 60, after: 160 } }));
C.push(h2("Three results to highlight"));
C.push(bullet([r("Urban Core: ", { bold: true }), r("highest building count (≈962 per cell) and highest density (0.32).")]));
C.push(bullet([r("Compact Urban Fabric: ", { bold: true }), r("largest mean footprint (416.92 m²) and greatest footprint variability (SD 735.70 m²); the largest cluster (133 cells) and the least well separated (mean silhouette 0.308).")]));
C.push(bullet([r("Open Land / Water: ", { bold: true }), r("near-zero buildings; the best separated cluster (mean silhouette 0.983).")]));
qa("Follow-up", "Why is Compact Urban Fabric different from Urban Core?", "Likely follow-up",
  "Urban Core is defined by the highest building count and density. Compact Urban Fabric has fewer buildings per cell but the largest and most variable footprints. So the two represent different physical characters: concentration of many buildings versus larger, more heterogeneous buildings.").forEach(x => C.push(x));

// ---------------- difficult questions
C.push(h1("5. Difficult questions to prepare carefully"));
C.push(p("These probe specific technical decisions. They are less likely than the questions in Section 3, but harder to answer on the spot."));
const D = [
 ["Why do you report 422 cells for the original-space check when 423 cells have buildings?", "",
  "The original-space check used only the 423 cells that have buildings, because the 72 empty cells have no real footprint values. One of those 423 cells, grid cell 1009 with just two buildings, was assigned to the Open Land/Water cluster, whose other members are all empty cells. Among the populated cells it was therefore the only member of its cluster, and a silhouette value cannot be computed for a single-member cluster, so the script excluded it. That leaves 422.",
  ["Checked directly in your data (bhopal_umap_clusters.csv) and in validation/silhouette_validation.py, which prints 'dropped 1 cell(s) in singleton clusters'."]],
 ["Why were 72 cells zero-filled rather than removed?", "",
  "Seventy-two cells had no intersecting building footprints, so their footprint statistics were undefined. We set them to zero instead of discarding them, so the complete 495-cell grid receives a cluster label and these cells identify open or water-dominated areas.",
  ["They form the Open Land/Water cluster, which is why that cluster is so well separated (silhouette 0.983)."]],
 ["Why were boundary-crossing buildings counted in every cell they intersect?", "",
  "We used the 'intersects' spatial predicate, so a building that crosses a grid line is counted in each cell it touches rather than split or assigned by centroid. We acknowledge this can slightly inflate counts and footprint sums at cell edges, especially next to dense cells.", []],
 ["Why max-normalisation instead of min–max normalisation for the UMI components?", "",
  "The normalised fields in the attribute table were verified to be max-normalised: each value divided by the maximum across cells. Because all three raw quantities have a natural zero, dividing by the maximum keeps zero meaning 'none' and scales the most intense cell to one, which suits a composite index of building intensity.",
  ["The manuscript reports this was checked against every cell (maximum residual 0.0005)."]],
 ["Why does the UMI use different variables from the five clustering indicators?", "",
  "They serve different purposes. The five building indicators describe morphology for clustering. The UMI is a composite intensity surface combining building coverage, building count and WSF settlement likelihood, and we use it only for the spatial-autocorrelation analysis. Comparing the two is what lets the Urban Core / High–High overlap act as a cross-check between attribute-space and geographic clustering.", []],
 ["How were the weighted-UMI weights (0.4, 0.4, 0.2) chosen?", "",
  "The weighted UMI was already a field in our attribute table. To report its formula exactly, we recovered the weights by least-squares regression across all 423 valid cells: 0.4 for building coverage, 0.4 for building count and 0.2 for WSF, reproducing the field to within rounding. A sensitivity analysis of these weights would be useful future work.",
  ["Be honest that the weights were recovered from the table, not optimised."]],
 ["Plain K-Means without UMAP agrees only weakly with your clusters (ARI 0.294). Which one is right?", "",
  "Neither is 'right' in an absolute sense; they are different partitions of the same data. K-Means on the raw standardised indicators groups cells by overall Euclidean distance across all five variables, whereas UMAP first preserves local neighbourhood structure. We used the UMAP-based solution because it gave more interpretable and more stable groups, and we report the weak agreement openly as evidence that the result depends partly on the embedding.",
  ["Raw-space K-Means at k = 6: silhouette 0.406, Davies–Bouldin 0.963."]],
 ["How can you claim validation without independent ground truth?", "",
  "We don't claim accuracy. We report internal validity, stability across seeds and parameters, and spatial coherence. These show that the clusters are internally consistent, reproducible and spatially structured. Independent validation against field data, imagery or socioeconomic data is the next step.", []],
];
D.forEach((q, i) => qa(`D${i + 1}`, ...q).forEach(x => C.push(x)));

// ---------------- issues to know
C.push(h1("6. Things to fix or be ready for"));
C.push(box([
  p([r("1. 'Validated' wording in your talk.  ", { bold: true }), r("Slide 4's narration ends 'six validated urban morphological signatures', slide 8 says 'cross-validation', and the conclusion says 'transparently validated'. If asked, say 'internally validated and spatially corroborated; independent ground-truth validation is future work'.")]),
  p([r("2. Figure 4 caption in the revised manuscript.  ", { bold: true }), r("It still reads '(spatial-weights definition per Section III-F, to be confirmed)'. Before the camera-ready version, change it to state k = 5 nearest-neighbour weights, 999 permutations.")]),
  p([r("3. Two different Moran's I neighbourhoods.  ", { bold: true }), r("Global I used rook contiguity; LISA used k = 5 nearest neighbours. Never imply they used the same weights.")]),
  p([r("4. The 422 / 423 / 495 counts.  ", { bold: true }), r("495 total, 423 with buildings, 72 empty; 422 in the original-space silhouette (one singleton excluded, Section 5).")]),
  p([r("5. Data vintages.  ", { bold: true }), r("Open Buildings v3 and WSF 2015 differ in date, resolution and method; the study is a cross-sectional snapshot, not a change analysis.")], { spacing: { after: 0 } }),
], WARN));

// ---------------- concepts
C.push(h1("7. Concepts to revise"));
C.push(table(["Concept", "What to be able to say in one or two sentences"], [
  ["Open Buildings v3", "Building polygons detected from high-resolution satellite imagery by a deep-learning model; can miss small or occluded buildings and merge adjacent ones."],
  ["World Settlement Footprint 2015", "Global settlement-extent mask derived from Landsat and Sentinel-1 imagery; shows where settlement exists, not individual buildings."],
  ["Spatial join (intersects)", "Assigns a polygon to every grid cell it touches; boundary-crossing buildings are counted more than once."],
  ["Z-score standardisation", "Subtract the mean and divide by the standard deviation so variables in different units contribute equally."],
  ["UMAP", "Non-linear dimensionality reduction that builds a neighbour graph in high dimensions and lays it out in 2-D, preserving local structure."],
  ["K-Means", "Assigns points to k centroids to minimise within-cluster squared Euclidean distance; needs k in advance and favours compact, round clusters."],
  ["Silhouette coefficient", "From −1 to 1: how close each point is to its own cluster versus the nearest other cluster; higher is better."],
  ["Davies–Bouldin index", "Average similarity between each cluster and its most similar neighbour; lower is better."],
  ["Adjusted Rand index", "Agreement between two clusterings corrected for chance; 1 = identical, about 0 = random."],
  ["Global Moran's I", "One number for overall spatial autocorrelation; positive means similar values cluster together."],
  ["Local Moran's I (LISA)", "Per-cell statistic that finds local clusters (High–High, Low–Low) and outliers (High–Low, Low–High)."],
  ["FDR correction", "Adjusts many simultaneous significance tests to limit false positives; 133 significant cells drop to 61."],
], [2600, 7038]));

// ---------------- phrases
C.push(h1("8. Safer phrasing"));
C.push(table(["Instead of…", "Say…"], [
  ["“We validated the six clusters.”", "“We assessed internal validity, stability and spatial coherence.”"],
  ["“k = 6 is optimal.”", "“k = 6 was chosen for interpretability; it is not the silhouette maximum.”"],
  ["“62.5% accuracy.”", "“62.5% of Urban Core cells coincide with the High–High hotspot.”"],
  ["“UMAP is better than PCA.”", "“UMAP suits non-linear structure; a PCA comparison is future work.”"],
  ["“Open Land has no buildings.”", "“Open Land/Water is almost entirely cells with no detected buildings.”"],
], [4400, 5238]));
C.push(p([r("Good luck with the presentation.", { italics: true, color: "595959" })], { spacing: { before: 240 } }));

const doc = new Document({
  creator: "Mukul Maravi", title: "AGERS 2026 Q&A preparation",
  styles: { default: { document: { run: { font: FONT, size: 22 } } } },
  numbering: { config: [{ reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
      r("AGERS 2026 Q&A preparation · page ", { size: 16, color: "808080" }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: "808080" })] })] }) },
    children: C }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(__dirname + "/AGERS2026_QA_Preparation_Guide.docx", b); console.log("ok"); });
