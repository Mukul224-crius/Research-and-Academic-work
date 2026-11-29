const fs = require("fs");
const { Document, Packer, Paragraph, TextRun } = require("docx");

function p(text, opts = {}) {
  return new Paragraph({ spacing: { after: 140 }, children: [new TextRun({ text, size: 22, ...opts })] });
}
function tag(text) {
  return new Paragraph({
    spacing: { before: 160, after: 40 },
    children: [new TextRun({ text, bold: true, italics: true, size: 19, color: "2E6E8E" })],
  });
}

const doc = new Document({
  styles: { default: { document: { run: { font: "Calibri", size: 22 } } } },
  sections: [{
    properties: { page: { margin: { top: 720, bottom: 720, left: 900, right: 900 } } },
    children: [
      new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: "4–5 Minute Presentation Script", bold: true, size: 30 })] }),
      new Paragraph({ spacing: { after: 180 }, children: [new TextRun({
        text: "Speak this in front of the camera, in your own words — it follows your PPT slide order and runs about 4.5 minutes at a natural pace. Timings are approximate.",
        italics: true, size: 18, color: "5B6B7C",
      })] }),

      tag("[Slide 1 — Title | ~15 sec]"),
      p("Good [morning/afternoon], everyone. My name is Mukul Maravi, presenting joint work with Dr. Janki Prasad and Bikash Das, from the Department of Geography, Indira Gandhi National Tribal University, Amarkantak. Our paper is titled “Machine Learning-Based Urban Morphological Signature Mapping Using Open Building Footprints and UMAP Clustering: A Grid-Based Assessment in Bhopal City, India.”"),

      tag("[Slide 2 — Introduction | ~30 sec]"),
      p("Rapid and often unplanned urban expansion has outpaced conventional planning tools in developing-country cities. Land-use and land-cover classification tells us what category a patch of land falls into, but not its physical morphology — how dense the buildings are, how large, or how that varies across the city. Bhopal, the capital of Madhya Pradesh, is a Tier-two Indian city that combines a dense historic core with rapidly expanding peri-urban fringes, yet it has never had a quantitative, grid-based characterization of its morphological heterogeneity. Our objective was to build a replicable, low-cost, machine-learning framework — using only free, open data — to map and validate these urban morphological signatures."),

      tag("[Slide 3 — Study Area & Data Acquisition | ~35 sec]"),
      p("We worked with two open datasets. First, Google’s Open Building Footprints version 3 — 143,864 individual building polygons for Bhopal, pulled directly through Google Earth Engine. Second, the World Settlement Footprint 2015, a 10-meter settlement mask from DLR, used as a complementary layer. We integrated both into a 1 kilometer by 1 kilometer analytical grid in QGIS — 495 grid cells covering the Bhopal Municipal Corporation boundary. Of these, 423 cells actually contained buildings; the remaining 72 boundary cells were zero-filled rather than discarded, so every one of the 495 cells gets a result."),

      tag("[Slide 4 — Methodology Pipeline | ~55 sec]"),
      p("From that data, we computed five morphological indicators per grid cell: building count, built-up density, and the mean, maximum, and standard deviation of footprint area. These five indicators were standardized using z-scores, and then fed into UMAP — a dimensionality-reduction technique — which compressed that five-dimensional indicator space down into a two-dimensional embedding we could actually visualize and cluster. We then ran K-Means clustering with six clusters on that embedding, which gave us six interpretable urban morphological signatures across the city. I want to highlight one point here: the number six was chosen for typological interpretability — it matches recognizable urban-form categories — not because it was the mathematically optimal number of clusters. We say this explicitly in the paper rather than hiding it."),

      tag("[Slide 5 — Six Urban Morphological Signatures | ~25 sec]"),
      p("Those six signatures range from Open Land and Water, through Sparse Peri-Urban and Low- and Medium-Density Residential areas, to an Urban Core / High-Intensity Built-Up cluster — with the highest building density in the city — and a Compact Urban Fabric cluster, with the largest and most variable footprint sizes, representing large institutional and commercial structures."),

      tag("[Slides 6–7 — Headline Validation Results | ~55 sec]"),
      p("To validate this, we ran two independent checks. First, cluster-validity metrics — silhouette score and Davies-Bouldin index — computed in two different feature spaces, plus a stability test across ten random seeds and nine different UMAP settings. Second, and more importantly, a completely independent spatial test: Global Moran’s I on our composite Urban Morphological Index came out to 0.432, with a p-value of 0.001 — meaning the urban form is genuinely spatially clustered, not randomly scattered. And when we compared our Urban Core cluster against a separate, geography-based hotspot analysis called Local Moran’s I, 62.5% of the cells overlapped — which is, honestly, the single strongest validation result in this paper."),

      tag("[Slide 8 — Conclusion | ~20 sec]"),
      p("In short, we’ve built a transparent, replicable, low-cost framework for mapping urban morphology using only free satellite-derived data — one that’s designed to be extended to other data-scarce Indian cities. Thank you."),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => {
  const out = "/home/user/Research-and-Academic-work/Bhopal_Urban_Morphology_UMAP/Paper_Gist_Summary_AGERS2026.docx";
  fs.writeFileSync(out, buf);
  console.log("Wrote", out);
});
