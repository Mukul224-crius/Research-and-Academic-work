# Air quality across Local Climate Zones in Bhopal (2018): chapter plan

**Target:** CRC Press / Science Publishers book *Monitoring Climate from the Sky: Using Deep Learning
and Aerial Platforms*, Part V, Chapter 14 "Air Quality and Pollution Mapping".
Abstract due **30 Dec 2026**; acceptance 15 Jan 2027; full chapter **30 Jan 2027**; final 15 Mar 2027.
Rules that matter here: no publication fee; chapter must be original and not under consideration
elsewhere; plagiarism < 10%; **AI-generated abstracts and chapters are not accepted**; figures 300 dpi (B&W)
and 600 dpi (colour); template and reference style from the call's QR code.

## 1. Facts fixed by the LCZ paper (Maravi, Prasad & Das, draft 2)

| Item | Value |
|---|---|
| LCZ product | Demuzere et al. (2022) global LCZ map, GEE `RUB/RUBCLIM/LCZ/global_lcz_map/latest`, band `LCZ_Filter` |
| LCZ nominal year | **2018** (GEE catalog: availability 2018-01-01 to 2019-01-01) |
| Dataset DOI / article DOI | 10.5281/zenodo.6364594 / 10.5194/essd-14-3835-2022 |
| Classes present in Bhopal | **13 of 17** (LCZ 2, 3, 5, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17); LCZ 1, 4, 7, 10 absent |
| Valid area | 411.49 km², EPSG:32643, 95.16 m after reprojection |

**Correction to the idea as stated:** the paper identifies **13** LCZ classes in Bhopal, not 15.
The chapter must say 13 (of the 17-class scheme).

## 2. The year problem and how to solve it

The LCZ map is 2018, so the air-quality layers must be 2018. But:

- **Sentinel-5P TROPOMI starts on 28 June 2018** (NO2 and CO; UV aerosol index from 4 July 2018).
  There is no TROPOMI data for January–June 2018. A "2018 annual" TROPOMI mean is impossible;
  it can only be **July–December 2018**.
- July–September is the monsoon (cloud gaps, low pollution); October–December is the post-monsoon
  and early-winter season when pollution in central India is highest. Reporting by season is
  therefore both honest and informative.
- **NASA MODIS MAIAC AOD (MCD19A2, 1 km)** is available for all of 2018 (and long before), at a
  finer grid than TROPOMI. It is from NASA Earthdata and is in GEE as `MODIS/061/MCD19A2_GRANULES`.

**Recommended set (all 2018, same year as the LCZ map):**

| Layer | Source | 2018 coverage | Grid in GEE | Role |
|---|---|---|---|---|
| Tropospheric NO2 | Sentinel-5P TROPOMI OFFL L3 | 28 Jun–Dec | ~1.1 km (native footprint ~3.5 × 7 km) | traffic/combustion |
| CO total column | Sentinel-5P TROPOMI OFFL L3 | 28 Jun–Dec | ~1.1 km | combustion, burning |
| UV aerosol index | Sentinel-5P TROPOMI OFFL L3 | 4 Jul–Dec | ~1.1 km | absorbing aerosol (smoke, dust) |
| AOD 550 nm | NASA MODIS MAIAC MCD19A2 | full year | 1 km | particulate loading (PM proxy) |

All four are column or optical quantities, **not ground-level concentrations**. They must not be
reported as "PM2.5" or "NO2 concentration in µg/m³". If ground-level PM2.5 is wanted, use a published
satellite-derived surface PM2.5 product for 2018 and cite its own dataset DOI (check the exact product
and version before use).

### 2a. Six-pollutant script (`gee/bhopal_air_pollutants_2018_synthetic_annual.js`)

| Pollutant | Source | 2018 data in GEE | What the script exports |
|---|---|---|---|
| CO | S5P OFFL | from 28 Jun 2018 | observed Jul–Dec 2018 + synthetic annual |
| NO2 | S5P OFFL | from 28 Jun 2018 | same |
| SO2 | S5P NRTI (10 Jul–4 Dec 2018) then OFFL | from 10 Jul 2018 | same |
| O3 | S5P NRTI (10 Jul–7 Sep 2018) then OFFL | from 10 Jul 2018 (10–18 Jul assets missing) | same |
| PM2.5 | WashU ACAG satellite-derived surface PM2.5 (GEE community catalog) | full-year 2018 annual | 2018 annual |
| PM10 | none usable | CAMS NRT carries PM10 only from Jul 2021, at ~44 km | nothing; MAIAC AOD 2018 exported as the particulate layer instead |

"Synthetic 2018 annual" = equal-weight mean of 12 monthly means: Jul–Dec 2018 plus Jan–Jun 2019 (the nearest
available same months). It must be described that way in the chapter. The strictly-2018 Jul–Dec mean is exported
alongside it. All layers are bilinear-resampled to the LCZ grid (EPSG:32643, 100 m); native-grid copies are also
exported. Resampling smooths, it does not add detail.

## 3. The scale problem (the main methodological risk)

Bhopal's valid area (411 km²) holds only about 15–20 native TROPOMI footprints. Overlaying a ~5 km
signal on a 100 m LCZ map means that:

- every LCZ pixel inherits the value of a much larger cell, so class means are smoothed;
- differences between LCZ classes partly reflect **where** each class lies (central LCZ 3 vs peripheral
  LCZ 14), not the class itself.

How the chapter handles this, and what it can claim:

1. Report per-LCZ means **with SD and pixel count**, and the number of valid TROPOMI days per pixel.
2. Compare TROPOMI NO2 (coarse) with MAIAC AOD (1 km) to show how the pattern changes with resolution.
3. Test whether differences between classes are larger than chance with a **spatial permutation test**
   (shift/rotate the LCZ map against the pollutant layer) rather than a plain ANOVA, because
   neighbouring pixels are not independent.
4. Add a simple distance-to-city-centre gradient, to separate the "location" effect from the "class" effect.
5. Word conclusions as associations at a coarse scale ("LCZ 3 areas coincide with the highest NO2
   columns"), not as "LCZ 3 causes higher pollution".

## 4. Novelty (what is actually new)

- First mapping of satellite air-quality indicators **by LCZ class for Bhopal**, using the standard
  global LCZ legend, so it can be repeated for any Indian city.
- Built vs land-cover LCZs, and compact vs open built forms, compared on NO2, CO, aerosol index and AOD
  for the same year (2018), by season.
- An explicit, quantified account of the scale mismatch between TROPOMI and LCZ, which most
  LCZ–air-quality papers do not report.

**Fit with a deep-learning book.** Chapter 14 sits in a book about deep learning. Two honest options:
(a) state that the LCZ map itself is a machine-learning product (random forest) and discuss where deep
learning fits (e.g., downscaling TROPOMI); or (b) add a small random-forest or neural-network model that
predicts MAIAC AOD or NO2 from LCZ fractions, distance to centre and season, with spatial block
cross-validation. Option (b) adds about a week of work; decide before writing the abstract, because the
abstract must not promise what the chapter will not deliver.

## 5. Workflow

1. **GEE** (`gee/bhopal_lcz_airquality_2018.js`): upload the Bhopal boundary as an asset, set its path,
   run, and start the exports in the Tasks tab. Outputs: per-LCZ statistics CSV and GeoTIFFs
   (LCZ 100 m; NO2, CO, UV AI at ~1.1 km; AOD at 1 km; NO2 observation count).
2. **QGIS** final maps: LCZ 2018 base layer with the pollutant layer drawn over it at partial
   transparency, or side-by-side panels (LCZ | NO2 | AOD), one map per season. Keep the pollutant
   pixels visibly coarse; do not smooth them to look like 100 m data.
3. **Python** (to be written once the CSV exists): bar/box plots per LCZ, seasonal panels, permutation
   test, distance gradient. All charts rebuilt from the exported numbers.

## 6. Checks before anything is written

- The LCZ pixel counts printed by the script match the classes in the LCZ paper (13 classes).
- NO2 valid-observation count per pixel: if some pixels have very few days in Jul–Sep, report only
  Oct–Dec for NO2, or say so.
- Add the MAIAC QA mask (best-quality retrievals) before the final run; the script marks where.
- Ground check (supporting only, not validation of the satellite product): CPCB/MPPCB monitoring
  stations in Bhopal for 2018, if their data can be obtained. Compare seasonal patterns, not absolute
  values, because column amounts and surface concentrations are different quantities.

## 7. The abstract

The call rejects AI-generated abstracts, so the abstract should be written by the authors. Points it
should contain: study area and year (Bhopal, 2018); the 13 LCZ classes from the global LCZ map; the four
satellite indicators and their periods (TROPOMI Jul–Dec 2018; MAIAC full year); the zonal approach; the
main result (fill in only after the GEE run); the scale caveat; and the relevance for urban air-quality
planning. Do not put any number in the abstract that has not come out of the GEE run.

## Sources

- GEE catalog, global LCZ map: https://developers.google.com/earth-engine/datasets/catalog/RUB_RUBCLIM_LCZ_global_lcz_map_latest
- Demuzere et al. 2022, ESSD 14, 3835–3873: https://essd.copernicus.org/articles/14/3835/2022/
- GEE catalog, Sentinel-5P OFFL NO2: https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S5P_OFFL_L3_NO2
- GEE catalog, Sentinel-5P OFFL UV aerosol index: https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S5P_OFFL_L3_AER_AI
- GEE catalog, MODIS MAIAC MCD19A2: https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MCD19A2_GRANULES
