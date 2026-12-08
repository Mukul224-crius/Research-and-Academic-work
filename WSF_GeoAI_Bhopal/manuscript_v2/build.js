// Build the v2 manuscript (.docx) in the layout of the authors' earlier proceedings paper
// (Palatino 10 pt, body text in an indented column, continuous line numbers, numbered references),
// without any publisher branding. Tables are filled from the analysis outputs, not typed by hand.
//   node manuscript_v2/build.js      (from WSF_GeoAI_Bhopal/)
const fs = require("fs");
const path = require("path");
const D = require(path.join(require("child_process").execSync("npm root -g").toString().trim(), "docx"));
const { Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType,
  BorderStyle, Header, PageNumber, TabStopType, LineNumberRestartFormat, VerticalAlign, TableLayoutType,
  Math: OMath, MathRun, MathFraction, MathSubScript, MathSuperScript, MathSubSuperScript, MathSum,
  MathRoundBrackets, MathSquareBrackets } = D;

const HERE = __dirname, ROOT = path.join(HERE, "..");
const C = require("./content.js"), REFS = require("./refs.js");
const OUT = path.join(HERE, "out"); fs.mkdirSync(OUT, { recursive: true });

// ---------------------------------------------------------------- layout (twips; 1 cm = 567)
const CM = 567, FONT = "Palatino Linotype";
const PAGE_W = 11906, ML = Math.round(1.3 * CM), MR = Math.round(2.3 * CM);
const IND = Math.round(3.3 * CM);                 // body column indent
const FULL = PAGE_W - ML - MR, BODY = FULL - IND; // widths
const SZ = 20, SMALL = 18, TINY = 16;             // half-points

// ---------------------------------------------------------------- data
const R = (p) => fs.readFileSync(path.join(ROOT, p), "utf8");
const csv = (p) => { const [h, ...rows] = R(p).trim().split(/\r?\n/).map((l) => l.split(","));
  return rows.map((r) => Object.fromEntries(h.map((k, i) => [k, r[i]]))); };
const L = JSON.parse(R("outputs/stats/numbers_ledger.json"));
const f = (v, d = 2) => Number(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

// ---------------------------------------------------------------- citations
const order = [];
function cite(keys) {
  const nums = keys.map((k) => { k = k.trim().replace(/^@/, ""); if (!REFS[k]) throw new Error("missing ref " + k);
    if (!order.includes(k)) order.push(k); return order.indexOf(k) + 1; }).sort((a, b) => a - b);
  const parts = []; let i = 0;
  while (i < nums.length) { let j = i; while (j + 1 < nums.length && nums[j + 1] === nums[j] + 1) j++;
    parts.push(j - i >= 2 ? `${nums[i]}–${nums[j]}` : nums.slice(i, j + 1).join(",")); i = j + 1; }
  return `[${parts.join(",")}]`;
}

// ---------------------------------------------------------------- inline markup -> runs
function runs(text, o = {}) {
  const size = o.size || SZ, out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|_\{[^}]+\}|\^\{[^}]+\}|\[@[^\]]+\])/g;
  let last = 0, m;
  const push = (t, extra = {}) => t && out.push(new TextRun({ text: t, font: FONT, size, bold: o.bold, italics: o.italics, ...extra }));
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index)); const t = m[0];
    if (t.startsWith("**")) push(t.slice(2, -2), { bold: true });
    else if (t.startsWith("*")) push(t.slice(1, -1), { italics: true });
    else if (t.startsWith("_{")) push(t.slice(2, -1), { subScript: true });
    else if (t.startsWith("^{")) push(t.slice(2, -1), { superScript: true });
    else push(cite(t.slice(1, -1).split(";")));
    last = m.index + t.length;
  }
  push(text.slice(last));
  return out;
}

const P = (text, o = {}) => new Paragraph({
  children: runs(text, o), alignment: o.align ?? AlignmentType.JUSTIFIED,
  indent: { left: o.left ?? IND, firstLine: o.first ?? 0, hanging: o.hanging },
  spacing: { before: o.before ?? 0, after: o.after ?? 0, line: o.line ?? 228 }, keepNext: o.keepNext,
});
const body = (t) => P(t, { first: Math.round(0.75 * CM) });

// ---------------------------------------------------------------- equations (native OMML)
const mr = (t) => new MathRun(t);
const sub = (b, s) => new MathSubScript({ children: [mr(b)], subScript: [mr(s)] });
const EQ = {
  area: [sub("A", "k"), mr("="), new MathSum({ children: [sub("a", "i"), mr("·𝟙"), new MathSquareBrackets({ children: [sub("c", "i"), mr("=k")] })],
    subScript: [mr("i=1")], superScript: [mr("N")] })],
  density: [sub("D", "j"), mr("="), new MathFraction({ numerator: [sub("B", "j")], denominator: [sub("S", "j")] }), mr("×100")],
  consistency: [new MathSubSuperScript({ children: [mr("C")], subScript: [mr("k")], superScript: [mr("P")] }), mr("="),
    new MathFraction({ numerator: [mr("100")], denominator: [sub("n", "k")] }),
    new MathSum({ children: [mr("𝟙"), new MathSquareBrackets({ children: [sub("P", "i"), mr("=built")] })],
      subScript: [mr("i=1")], superScript: [sub("n", "k")] })],
  kde: [mr("f̂"), new MathRoundBrackets({ children: [mr("s")] }), mr("="),
    new MathSum({ children: [new MathFraction({ numerator: [mr("3")], denominator: [mr("π"), new MathSuperScript({ children: [mr("h")], superScript: [mr("2")] })] }),
      new MathSuperScript({ children: [new MathRoundBrackets({ children: [mr("1−"), new MathFraction({
        numerator: [new MathSubSuperScript({ children: [mr("d")], subScript: [mr("is")], superScript: [mr("2")] })],
        denominator: [new MathSuperScript({ children: [mr("h")], superScript: [mr("2")] })] })] })], superScript: [mr("2")] }),
      mr("×"), new MathSuperScript({ children: [mr("10")], superScript: [mr("6")] })],
      subScript: [mr("i:"), sub("d", "is"), mr("<h")] })],
  shap: [mr("g"), new MathRoundBrackets({ children: [mr("𝐱")] }), mr("="), sub("φ", "0"), mr("+"),
    new MathSum({ children: [sub("φ", "m"), new MathRoundBrackets({ children: [mr("𝐱")] })], subScript: [mr("m=1")], superScript: [mr("M")] })],
};
let eqNo = 0;
const NB = { top: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, bottom: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" },
  left: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, right: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" } };
function equation(key) {
  eqNo += 1; const w2 = Math.round(1.2 * CM), w1 = BODY - w2;
  return new Table({
    width: { size: BODY, type: WidthType.DXA }, columnWidths: [w1, w2], indent: { size: IND, type: WidthType.DXA },
    layout: TableLayoutType.FIXED,
    borders: { ...NB, insideHorizontal: NB.top, insideVertical: NB.top },
    rows: [new TableRow({ children: [
      new TableCell({ width: { size: w1, type: WidthType.DXA }, borders: NB, verticalAlign: VerticalAlign.CENTER,
        children: [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 60 }, children: [new OMath({ children: EQ[key] })] })] }),
      new TableCell({ width: { size: w2, type: WidthType.DXA }, borders: NB, verticalAlign: VerticalAlign.CENTER,
        children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: `(${eqNo})`, font: FONT, size: SZ })] })] }),
    ] })],
  });
}

// ---------------------------------------------------------------- tables
const LINE = (sz) => ({ style: BorderStyle.SINGLE, size: sz, color: "000000" });
function table(caption, head, rows, widths, fs = SMALL - 1) {
  tabNo += 1; const tot = widths.reduce((a, b) => a + b, 0), W = widths.map((w) => Math.round((w / tot) * BODY));
  const cell = (t, i, r, nRows) => new TableCell({
    width: { size: W[i], type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER,
    margins: { top: 30, bottom: 30, left: 60, right: 60 },
    borders: { left: NB.left, right: NB.right, top: r === 0 ? LINE(8) : NB.top,
      bottom: r === 0 ? LINE(4) : r === nRows - 1 ? LINE(8) : NB.bottom },
    children: [new Paragraph({ alignment: i === 0 ? AlignmentType.LEFT : AlignmentType.CENTER, keepNext: r < nRows - 1,
      children: runs(String(t), { size: fs, bold: r === 0 }) })] });
  const all = [head, ...rows];
  return [
    P(`**Table ${tabNo}.** ${caption}`, { size: SMALL, before: 120, after: 60, keepNext: true }),
    new Table({ width: { size: BODY, type: WidthType.DXA }, columnWidths: W, indent: { size: IND, type: WidthType.DXA },
      layout: TableLayoutType.FIXED,
      rows: all.map((r, ri) => new TableRow({ tableHeader: ri === 0, cantSplit: true, children: r.map((t, i) => cell(t, i, ri, all.length)) })) }),
    P("", { after: 100 }),
  ];
}
let tabNo = 0;

const TABLES = {
  datasets: () => table("Datasets used in this study. “Role” states whether a dataset is analysed directly, used for the consistency check, or used as a model predictor.",
    ["Dataset (Google Earth Engine ID)", "Resolution", "Date", "Role"], [
      ["WSF 2015 v1 (DLR/WSF/WSF2015/v1)", "10 m", "2014–2015", "Settlement extent, change target"],
      ["WSF 2019 (projects/sat-io/open-datasets/WSF/WSF_2019)", "10 m", "2019", "Settlement extent, change target"],
      ["GHS-BUILT-S R2023A (JRC/GHSL/P2023A/GHS_BUILT_S), band built_surface", "100 m", "2015, 2020", "Consistency check"],
      ["Google Open Buildings v3 polygons, confidence ≥ 0.65", "Vector", "v3 release", "KDE, localities, consistency"],
      ["Landsat-8 C2 L2 (LANDSAT/LC08/C02/T1_L2), Jan–May median", "30 m", "2015", "NDVI, NDBI predictors"],
      ["VIIRS DNB annual V2.1 (NOAA/VIIRS/DNB/ANNUAL_V21), band average", "~500 m", "2015", "Night-time lights predictor"],
      ["WorldPop population count (WorldPop/GP/100m/pop)", "100 m", "2015", "Population predictor"],
      ["SRTM 1 arc-second (USGS/SRTMGL1_003)", "30 m", "2000", "Elevation, slope"],
      ["JRC Global Surface Water v1.4, occurrence ≥ 50%", "30 m", "1984–2021", "Distance-to-water predictor"],
      ["OpenStreetMap roads (key highway, 2,078 features)", "Vector", "Extracted 2026", "Distance-to-road predictor"],
      ["BMC boundary [authors: add source and date]", "Vector", "–", "Study area (411.36 km²)"],
    ], [5.0, 1.6, 1.5, 2.6]),
  area: () => { const w = L.wsf, g = L.ghsl, o = L.obf, A = L.boundary.area_km2_raster;
    return table(`Built-up area within the BMC boundary (${f(A)} km²). WSF areas are settlement extent; GHSL and Open Buildings areas are built-up or footprint surface; “–” indicates that the measure is not defined for that product.`,
      ["Measure", "WSF 2015", "WSF 2019", "GHSL 2015", "GHSL 2020", "Open Buildings"], [
        ["Built-up area (km²)", f(w.built_2015_km2), f(w.built_2019_km2), f(g.built_surface_2015_km2), f(g.built_surface_2020_km2), f(o.total_footprint_km2)],
        ["Share of study area (%)", f(w.built_fraction_2015_pct), f(w.built_fraction_2019_pct), f(100 * g.built_surface_2015_km2 / A), f(100 * g.built_surface_2020_km2 / A), f(o.footprint_cover_pct_of_boundary)],
        ["New built-up (km²)", "–", f(w.new_builtup_km2), "–", "–", "–"],
        ["Loss (km²)", "–", f(w.loss_km2), "–", "–", "–"],
        ["Net change (km²)", "–", "−" + f(-w.net_change_km2), "–", "+" + f(g.change_km2), "–"],
      ], [3, 1.4, 1.4, 1.4, 1.4, 1.6]); },
  consistency: () => { const t = csv("outputs/consistency/point_consistency_by_wsf_class.csv");
    return table("Share of sample points in each WSF change class that the independent products mark as built-up (%). These values measure agreement between products, not accuracy; results at all GHSL thresholds are given in Supplementary Table S1.",
      ["WSF class", "n", "Building within 10 m", "GHSL 2015 ≥ 10%", "GHSL 2020 ≥ 10%", "GHSL increased", "GHSL 2020 median (% of cell)"],
      t.map((r) => [r["WSF class"], r.n, f(r["OBF building within 10 m (%)"], 1), f(r["GHSL 2015 built (>=10%) (%)"], 1), f(r["GHSL 2020 built (>=10%) (%)"], 1),
        f(r["GHSL increased 2015->2020 (%)"], 1), f(r["GHSL 2020 median built-up (% of cell)"], 1)]),
      [2.2, 0.7, 1.4, 1.3, 1.3, 1.3, 1.6]); },
  kde: () => { const t = csv("outputs/stats/kde_bandwidth_sensitivity.csv");
    return table("Sensitivity of the quartic kernel density surface of Open Buildings centroids (buildings per km², 41,142 cells of 100 m) to the bandwidth h.",
      ["h (m)", "Min", "Max", "Mean", "SD", "Median", "Cells > 0 (%)"],
      t.map((r) => [f(r.bandwidth_m, 0), f(r.min), f(r.max), f(r.mean), f(r.sd), f(r.median), f(r.pct_cells_gt0)]), [1, 1, 1.3, 1.3, 1.3, 1.3, 1.3]); },
  classes: () => { const t = csv("outputs/stats/density_class_table.csv");
    const rows = t.map((r) => [r.density_class, r.interval_builtup_pct_2019.replace("-<", " to <").replace(">=", "≥ "), r.cells, f(r.cell_area_km2), f(r.new_km2, 3), f(r.share_of_new_builtup_pct), f(r.loss_km2, 3)]);
    const s = (k) => t.reduce((a, r) => a + Number(r[k]), 0);
    rows.push(["Total", "", String(s("cells")), f(s("cell_area_km2")), f(s("new_km2"), 3), "100.00", f(s("loss_km2"), 3)]);
    return table("Built-up density classes (Equation (2), WSF 2019) on the 1 km grid, with the WSF new built-up and loss area in each class.",
      ["Class", "Built-up density (%)", "Cells", "Area (km²)", "New built-up (km²)", "Share of new (%)", "Loss (km²)"], rows, [1.3, 1.6, 0.8, 1.2, 1.4, 1.3, 1.2]); },
  localities: () => { const t = csv("outputs/stats/locality_metrics.csv");
    return table("Building-fabric metrics of the five localities (800 m × 800 m windows, Google Open Buildings v3).",
      ["Locality", "Buildings", "Buildings per km²", "Median footprint (m²)", "Mean footprint (m²)", "Footprint cover (%)"],
      t.map((r) => [r.locality, Number(r.buildings).toLocaleString("en-US"), f(r.density_per_km2, 0), f(r.median_area_m2, 1), f(r.mean_area_m2, 1), f(r.footprint_cover_pct, 1)]),
      [1.7, 1.3, 1.4, 1.5, 1.5, 1.4]); },
  ml: () => { const t = csv("outputs/ml_with_roads/model_comparison.csv");
    const pm = (r, k) => `${f(r[k + " mean"], 3)} ± ${f(r[k + " std"], 3)}`;
    return table("Five-fold cross-validated performance (mean ± SD across folds) of the three models predicting new WSF built-up land, 2015–2019 (n = 10,000; 0.5 cut-off).",
      ["Model", "CV scheme", "AUC", "F1", "Overall agreement", "Kappa"],
      t.map((r) => [r.model, r["CV scheme"].replace(" CV", ""), pm(r, "AUC"), pm(r, "F1"), pm(r, "Overall accuracy"), pm(r, "Kappa")]),
      [1.6, 1.0, 1.6, 1.6, 1.6, 1.6], 15); },
};

// ---------------------------------------------------------------- figures
let figNo = 0;
function pngSize(p) { const b = fs.readFileSync(p); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }
function figure(item) {
  figNo += 1; const out = [];
  if (item.fig === "FIG1_PLACEHOLDER") {
    out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, indent: { left: IND },
      border: { top: LINE(6), bottom: LINE(6), left: LINE(6), right: LINE(6) },
      children: [new TextRun({ text: "[Figure 1: study-area location map prepared by the authors in QGIS — insert here]", font: FONT, size: SZ, italics: true })] }));
  } else {
    const p = path.join(HERE, C.FIG, item.fig), [w, h] = pngSize(p);
    const wcm = Math.min(item.width || 16, FULL / CM), px = (wcm / 2.54) * 96;
    out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
      children: [new ImageRun({ type: "png", data: fs.readFileSync(p), transformation: { width: Math.round(px), height: Math.round((px * h) / w) } })] }));
  }
  out.push(P(`**Figure ${figNo}.** ${item.caption}`, { size: SMALL, after: 160 }));
  return out;
}

// ---------------------------------------------------------------- assemble
const kids = [];
const M = C.meta;
kids.push(P(M.type, { italics: true, align: AlignmentType.LEFT, after: 120 }));
kids.push(new Paragraph({ indent: { left: IND }, spacing: { after: 200, line: 400 },
  children: [new TextRun({ text: M.title, font: FONT, size: 36, bold: true })] }));
const au = []; M.authors.forEach(([n, s], i) => {
  au.push(new TextRun({ text: n, font: FONT, size: SZ, bold: true }), new TextRun({ text: " " + s, font: FONT, size: SZ, bold: true, superScript: true }));
  if (i < M.authors.length - 1) au.push(new TextRun({ text: i === M.authors.length - 2 ? " and " : ", ", font: FONT, size: SZ, bold: true })); });
kids.push(new Paragraph({ indent: { left: IND }, spacing: { after: 160 }, children: au }));
kids.push(P("^{1} " + M.affil, { size: TINY, align: AlignmentType.LEFT, hanging: 170, left: IND + 170 }));
kids.push(P("* " + M.corr, { size: TINY, align: AlignmentType.LEFT, hanging: 170, left: IND + 170, after: 200 }));
kids.push(P("**Abstract:** " + C.abstract[0], { size: SMALL, after: 120 }));
kids.push(P("**Keywords:** " + M.keywords, { size: SMALL, after: 240 }));

for (const item of C.body) {
  if (typeof item === "string") kids.push(body(item));
  else if (item.h1) kids.push(P(item.h1, { bold: true, align: AlignmentType.LEFT, before: 240, after: 120, keepNext: true }));
  else if (item.h2) kids.push(P(item.h2, { italics: true, align: AlignmentType.LEFT, before: 160, after: 80, keepNext: true }));
  else if (item.h3) kids.push(P(item.h3, { align: AlignmentType.LEFT, before: 120, after: 60, keepNext: true }));
  else if (item.eq) kids.push(equation(item.eq));
  else if (item.table) kids.push(...TABLES[item.table]());
  else if (item.fig) kids.push(...figure(item));
}
kids.push(P("", { after: 120 }));
for (const [k, v] of C.back) kids.push(P(`**${k}:** ${v}`, { size: SMALL, after: 80 }));
kids.push(P("References", { bold: true, align: AlignmentType.LEFT, before: 240, after: 120 }));
order.forEach((k, i) => kids.push(P(`${i + 1}.\t${REFS[k]}`, { size: SMALL - 1, align: AlignmentType.LEFT, left: IND + 425, hanging: 425, after: 40 })));
const unused = Object.keys(REFS).filter((k) => !order.includes(k));
if (unused.length) console.warn("Unused references:", unused);

const header = new Header({ children: [new Paragraph({
  tabStops: [{ type: TabStopType.RIGHT, position: FULL }],
  border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "808080" } },
  children: [new TextRun({ text: "Submitted to Geodata and AI", font: FONT, size: TINY, italics: true }),
    new TextRun({ children: ["\tFOR PEER REVIEW     ", PageNumber.CURRENT, " of ", PageNumber.TOTAL_PAGES], font: FONT, size: TINY })] })] });

const doc = new Document({
  creator: "", title: M.title, description: "",
  styles: { default: { document: { run: { font: FONT, size: SZ } } } },
  sections: [{
    properties: {
      page: { size: { width: PAGE_W, height: 16838 }, margin: { top: 1021, bottom: 1021, left: ML, right: MR, header: 454, footer: 454 } },
      lineNumbers: { countBy: 1, restart: LineNumberRestartFormat.CONTINUOUS, distance: 283 },
    },
    headers: { default: header },
    children: kids,
  }],
});
Packer.toBuffer(doc).then((b) => {
  const p = path.join(OUT, "Manuscript_Bhopal_UrbanFabric_GeodataAI.docx");
  fs.writeFileSync(p, b);
  console.log("written", p, "| equations", eqNo, "| tables", tabNo, "| figures", figNo, "| refs", order.length);
});
