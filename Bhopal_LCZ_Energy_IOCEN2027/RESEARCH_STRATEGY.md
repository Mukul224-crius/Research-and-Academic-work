# IOCEN 2027 – S5 Energy and Buildings: research strategy for Bhopal (2019)

Prepared 6 Dec 2026. Conference: 4th International Online Conference on Energies, 11–14 May 2027 (online).

## 0. Conference facts that shape the plan (checked on the official Sciforum pages)

| Item | Requirement |
|---|---|
| Abstract | Abstract only, no template; **deadline 11 Jan 2027**; notification 15 Feb 2027 |
| Proceedings paper | Optional and peer-reviewed, in *Engineering Proceedings* (ISSN 2673-4591), **"ideally 4–8 pages"**, deadline **28 Jun 2027**, official `.dot` template |
| Longer version | Selected papers are invited to *Energies* with a 20% discount. This is the route for a 12–14-page paper. |

**Recommendation.** Do the analysis at full depth now, but write two outputs:
- an **8-page proceedings paper** (hard target);
- the **12–14-page version** later, for *Energies*.

A 12–14-page proceedings paper goes against the "ideally 4–8" guidance and risks being sent back.

---

## 1. Which datasets you have and which you don't

| # | Dataset | Status | Where / notes |
|---|---|---|---|
| 1 | **LCZ, Bhopal** (global 100 m LCZ map, Demuzere et al. 2022, `LCZ_Filter` band, reprojected to 95.16 m, 13 classes, 411.49 km²) | ✅ **Have** (processed in your LCZ paper) | The raster is on your computer, not in this repo. ⚠️ The product's **nominal year is ~2018, not 2019**, so state it as "circa 2018". |
| 2 | Esri 10 m LULC 2017 | ✅ Have | Used in the LCZ paper. Useful as a land-cover control. |
| 3 | **Building footprints (OBF) and WSF on a 1 km grid** (495 cells, UTM 43N, ~411 km²) | ✅ **Have** | Data in the repo: `Bhopal_Urban_Morphology_UMAP/data/`, i.e. `Bhopal_umi-grid.csv`, `bhopal_umap_clusters.csv` and shapefile `Bhopal_UMI_Grid.zip`. Per-cell fields: building count, footprint area, density, UMI. Raw footprint polygons are **not** in the repo (needed to re-aggregate, see §4). OBF/WSF provider and year are still unconfirmed. |
| 4 | Bhopal boundary (BMC) | ✅ Have | Used in both papers. Record its exact name and source. |
| 5 | **LST 2019** | ❌ **Not yet** | Make from Landsat 8 Collection 2 Level-2 (ST_B10), April–May 2019. |
| 6 | **Population 2019** | ❌ **Not yet** | WorldPop 2019, 100 m, population **count** (not density) |
| 7 | **Electricity consumption 2019** | ❌ **Not yet** | Chen et al. (2022) gridded EC, 1 km, kWh; figshare (CC BY 4.0) or the GEE community catalog |
| 8 | Validation data | ❌ **Not yet** | MODIS LST for the same dates; Census 2011 ward population; discom/MPERC sales figures for Bhopal FY 2019-20; Google Earth reference points for LCZ (§6) |

So you have the urban form side (LCZ and buildings). You still need the thermal, population and energy layers.

---

## 2. Three problems in the earlier (pasted) strategy, and how this plan fixes them

1. **The electricity layer is built from night-time lights.**
   - Chen et al. (2022) share national/provincial electricity totals out to 1 km cells in proportion to calibrated DMSP/VIIRS night-time light.
   - So *inside Bhopal*, the EC map is essentially a brightness map. It will correlate strongly with built-up LCZs and population **by construction**.
   - Reporting "EC is highest in compact LCZs" is therefore not a finding. Reviewers in *Energies* will notice.
   - The EC layer **contains no temperature information**. Any EC–LST relationship can only come through built form. This is the one non-trivial link to test, and it must be tested *after controlling* for built mass and population.
2. **Daytime Landsat LST may show a cool island.**
   - Your own LCZ paper cites Mistry & Mehrotra (2023): urban LCZs in Bhopal were *cooler* than rural ones in daytime Landsat LST.
   - Bare and fallow surroundings heat up more in April–May. So "hot areas use more electricity" may come out **negative** with day LST.
   - Treat it as a hypothesis, not an expected result. Add **MODIS night-time LST** (1 km, so it matches the EC grid). The urban heat island and evening cooling demand show up at night.
3. **Your strongest "Buildings" variable was missing.**
   - Your OBF footprint data lets you express electricity **per m² of building footprint**. That is a proxy for energy-use intensity (EUI), the standard metric in energy-and-buildings research.
   - This is what makes the paper fit S5 rather than a generic urban-climate session.

---

## 3. Research framing

**Working title:** *Heat exposure and modelled electricity intensity of the building stock across Local Climate Zones: a 1 km assessment of Bhopal, India (2019)*

**Aim.** Test whether thermal exposure explains part of the spatial variation in modelled electricity use that building stock and population do not, and how this differs between LCZ types.

**Research questions**
1. How do modelled electricity use (EC), **EC per m² of building footprint** (EUI proxy) and **EC per person** differ across LCZ types?
2. After controlling for building footprint area and population, is EC (or EUI) related to daytime LST (Landsat) and night-time LST (MODIS)? Which way, and how strongly?
3. Where are the statistically significant clusters of high heat exposure and high electricity intensity? Which LCZs and building forms do they fall in?

**Contribution (stated modestly).**
- A reproducible 1 km framework that links LCZ composition, building-footprint stock, population, day and night surface temperature, and modelled electricity, for a tier-2 Indian city.
- Its distinctive features are the building-normalised intensity measure and a test of the heat link with built form controlled.
- No causal claim: these are spatial associations in one year.

---

## 4. QGIS workflow (QGIS 3.44; all layers in EPSG:32643, WGS 84 / UTM 43N)

**Key decision: the analysis unit is the electricity product's own pixel grid.** EC is native 1 km (30 arc-second, geographic). Your existing 1 km UMI grid is a separate fishnet that does not line up with the EC pixels.
- Resampling EC onto it would mix values from neighbouring cells.
- Making EC finer (e.g. 30 m) would invent detail it doesn't have.

| Step | QGIS tool | Output field |
|---|---|---|
| 1. Clip EC 2019 to a buffered boundary *in its native CRS* | Clip Raster by Mask Layer | — |
| 2. Turn each EC pixel into a polygon, keeping its value | **Raster pixels to polygons**, then **Reproject layer** to EPSG:32643 | `EC_2019` (kWh); cell `area_km2` |
| 3. Keep cells mostly inside Bhopal | Intersection with boundary; keep share inside ≥ 50% | `in_share` |
| 4. LST (day): Landsat 8 C2 L2, Apr–May 2019, median of clear scenes | Raster Calculator: `ST_B10*0.00341802+149.0−273.15` (°C); mask with QA_PIXEL; then **Zonal statistics** | `LSTd_mean`, `LSTd_sd`, `LSTd_p90` |
| 5. LST (night): MODIS Aqua MYD11A2, Apr–May 2019 average | Zonal statistics (mean) | `LSTn_mean` |
| 6. Population: WorldPop 2019 count | Zonal statistics (**sum**) | `POP_2019` |
| 7. LCZ composition (not just the dominant class) | **Zonal histogram** on the LCZ raster, then divide by the cell's pixel count | `LCZ2_pct` … `LCZG_pct` (only classes present) |
| 8. Building stock: raw OBF polygons | Intersection with cells, then sum area/count. *Fallback:* WSF built-up fraction via Zonal histogram (if your WSF is WSF2019) | `BLD_m2`, `BLD_n`, `BLD_frac` |
| 9. Derived indicators | Field Calculator | `EUI_p = EC_2019 / BLD_m2` (kWh/m²); `EC_pc = EC_2019 / POP_2019`; `EC_dens = EC_2019 / area_km2` |

**Guards on the derived indicators**
- Leave `EUI_p` empty where `BLD_m2` is near 0, and `EC_pc` where `POP_2019` < 50, so ratios don't explode.
- Report how many cells were excluded.
- Final table: one row per EC cell (expect about 450–520 cells for ~411 km²), saved as a GeoPackage with geometry.

---

## 5. Analysis plan (four blocks, all reproducible)

| Block | Method | Tool | Goes into |
|---|---|---|---|
| A. Description | Maps and summary statistics of EC, EUI_p, EC_pc, LSTd, LSTn, POP, building area | QGIS + Python | 1 figure panel and 1 table |
| B. Differences by LCZ | EC, EUI_p, LST by **dominant LCZ** (with ≥ 50% share); Kruskal–Wallis test with Dunn post-hoc test | Python (scipy) | Box-plot panel; table |
| C. The heat link, with controls | Spearman correlations, then **partial** correlation of LST with EC or EUI_p controlling for BLD_m2 and POP. Then OLS: `log(EC) ~ log(BLD_m2) + log(POP+1) + LSTd + LSTn + LCZ shares (one reference class left out)`. Checks: VIF, Moran's I of residuals; if significant, a **spatial error or spatial lag model** | Python (statsmodels, PySAL) or GeoDa | Coefficient table; residual map |
| D. Priority areas | **Bivariate local Moran's I** of LSTn × EUI_p (or LSTd), with FDR correction | GeoDa (free) or PySAL | Cluster map with LCZ outlines |

- **Why log values:** EC and population are strongly right-skewed.
- **Why spatial models:** your UMI grid already shows strong autocorrelation (Moran's I = 0.43). Without accounting for it, ordinary p-values will be too optimistic.

---

## 6. Validation: what each check proves, and what it does not

Do not report one overall "accuracy" for the whole study (CLAUDE.md lesson). Validate each input separately, then test how robust the results are.

| Component | Check | Reported as | Feasibility |
|---|---|---|---|
| LCZ | **Stratified reference sample**: ~25–40 points per class present, labelled from Google Earth historical imagery 2018–19, independent of the map → confusion matrix, OA, PA, UA, F1 | Accuracy (true reference sample) | Medium effort (~2 days). If skipped, cite the product's published accuracy and keep your LULC *consistency check*; don't call it validation. |
| LST (day) | Landsat LST aggregated to 1 km vs **MODIS Terra MOD11A1 on the same dates** (similar ~10:30 overpass) → r, bias, RMSE | Inter-sensor consistency | Easy (GEE) |
| Population | WorldPop summed to **Census 2011 wards** vs Census counts; optionally vs GHS-POP | Consistency (state the 2011 vs 2019 year gap) | Easy if ward boundaries are available |
| Electricity | Sum of EC inside Bhopal vs **Bhopal city electricity sales FY 2019-20** (MPMKVVCL / MPERC tariff documents) → ratio | Overall level check only; it cannot validate the *spatial* pattern | Depends on finding the document. Never validate against night-time lights, which are the model's own input. |
| Model | **Spatial block cross-validation** (e.g. 5 × 5 km blocks): out-of-block R² and RMSE; residual Moran's I | How well the model predicts | Easy |
| Sensitivity | Re-run C and D with (i) the in-share threshold at 75%, (ii) dominant-class LCZ instead of shares, (iii) a single clear-sky LST date instead of the median | Robustness | Easy |

If no discom figure can be found, say so plainly. Present EC as a *modelled* indicator; that is acceptable when stated honestly.

---

## 7. Page plan

| Section | 8-page proceedings paper | 12–14-page *Energies* version |
|---|---|---|
| Introduction (global → India → Bhopal; gap; RQs) | 1 | 2 |
| Study area and data (1 table) | 0.75 | 1.5 |
| Methods (workflow figure, equations for EUI_p/EC_pc, models, validation) | 1.5 | 3 |
| Results (4-map panel, LCZ box plots, model table, priority map) | 2.5 | 4 |
| Discussion and limitations | 1.25 | 2.5 |
| Conclusions and references | 1 | 1.5 |

At most **4 figures and 3 tables** in the proceedings paper. Put the validation tables in the *Energies* version or supplementary material.

---

## 8. Timeline

| Dates | Task |
|---|---|
| 6–14 Dec 2026 | Download LST (Landsat + MODIS day and night), WorldPop 2019, EC 2019. Confirm OBF/WSF vintages and the boundary. |
| 15–24 Dec | Build the EC-pixel grid and run all zonal statistics (§4); QA the table |
| 26 Dec–5 Jan 2027 | Blocks A–C; preliminary block D |
| 6–10 Jan | Write the 200–300-word abstract **from the real preliminary numbers** |
| **11 Jan** | **Submit abstract** (S5 Energy and Buildings) |
| Jan–Mar | Validation (§6), spatial models, sensitivity runs; register by 30 Mar |
| Apr–May | Presentation (11–14 May) |
| **by 28 Jun** | **Proceedings paper** (≤ 8 pages, official template), then decide on the *Energies* extension |

---

## 9. Limitations to state in the paper (not in the abstract)

- EC is a top-down, night-time-light-based estimate covering all sectors. It is not metered and not residential-only.
- The layers come from different years: LCZ circa 2018, OBF vintage to be confirmed, LST April–May 2019, EC and WorldPop annual 2019.
- At 1 km and with roughly 500 cells, results are city-scale associations, not building-level effects.

## Key sources
- IOCEN 2027 instructions for authors: https://sciforum.net/event/IOCEN2027/instructions-for-authors
- IOCEN 2027 publication opportunities: https://sciforum.net/event/IOCEN2027/publication-opportunities
- Chen, J. et al. (2022). Global 1 km × 1 km gridded revised real GDP and electricity consumption during 1992–2019 based on calibrated nighttime light data. *Scientific Data*, 9. https://doi.org/10.1038/s41597-022-01322-5 (dataset: https://doi.org/10.6084/m9.figshare.17004523.v1)
