# Bhopal AHP-GIS Groundwater Potential Zones — ASEC2026 full paper

**Title:** Applied AHP–GIS-Driven Analysis of Urban Groundwater Potential Zones: A Hydrogeological
Assessment of Bhopal City, India. Authors: Mukul Maravi, Janki Prasad and Bikash Das (Dept. of Geography, IGNTU).
**Venue:** 7th International Electronic Conference on Applied Sciences (ASEC2026), Session S6. The paper uses the MDPI *Applied Sciences* template.

## Files

| Path | What |
|---|---|
| `Bhopal_GWPZ_AHP_ASEC2026_FullPaper_DRAFT.docx` | Full paper draft (MDPI applsci template, 8 native equations, 6 tables, 7 figures, 22 references) |
| `figures/Fig_UWPZ_analytical_dashboard.png` | Figure 6, the analytical dashboard built from `data/UWPZ.xlsx` (400 dpi) |
| `scripts/build_uwpz_dashboard.py` | Rebuilds the dashboard |
| `scripts/build_paper.py` | Rebuilds the paper from `template/applsci-template.docx` |
| `data/` | Author inputs: UWPZ.xlsx, groundwater workbook, 2022 water-level CSV, abstract |
| `template/` | Original `applsci-template.dot` and its LibreOffice `.docx` conversion |

Rebuild (from this folder): `python3 scripts/build_uwpz_dashboard.py && python3 scripts/build_paper.py`.
Equations only render in a LibreOffice PDF preview when `libreoffice-math` is installed. Word always shows them.

## Figures
| Fig | Content | Status |
|---|---|---|
| 1 | Methodology flowchart | placeholder (from poster) |
| 2 | Contour, monitoring stations + river, hill-shade | author map (`figures/maps/`) |
| 3 | Depth to water by period, 15 locations, 2022 | built from data (`scripts/build_water_level_figure.py`) |
| 4 | Reclassified aquifer type and thickness | author map |
| 5 | Reclassified DEM/drainage/rainfall/slope + final GWPZ map | author map |
| 6 | Analytical dashboard (UWPZ.xlsx) | built from data |
| 7 | Validation (wells on GWPZ map; depth vs class) | placeholder |

The author maps are 2000 × 1414 px (≈275 dpi at full page width). Re-export them from QGIS at 300 dpi or more for the final version.

## Groundwater-level observations used (15 locations inside the city)
`data/derived_water_levels_15_locations_2022.csv` (Table 4 in the paper):
- January 2022: all 15 locations, 16 readings (L08 has two: 2.8 and 1.8). Mean 3.54 m bgl.
- Pre-monsoon 2022: 7 locations. Mean 3.56 m. Every paired well is deeper than in January, by 0.31–2.51 m (mean 1.31 m).
- November 2022: 2 locations (Chichli 6.12, Misrod 3.28).
- Total: 25 observations, not the 36 quoted in the abstract.
- Not used: the August 2019 sheet (other year, mostly outside the city) and the November 2022 WRIS sheet (district-wide, no coordinates).
- `data/Bhopal_GW_Quality_Monitoring_Stations_Preliminary_Coordinates.csv`: 19 water-quality stations in 4 corridors.
  The coordinates were approximately digitised and the file holds no measurements, so it is kept for future work and is not used in the paper.

## Verified numbers (from data files)
- GWPZ (30 m, 900 m² per pixel): VL 8,426 px / 7.58 km²; L 63,707 / 57.34; M 116,451 / 104.81; H 122,707 / 110.44;
  VH 142,320 / 128.09. Total 453,611 px = 408.25 km². The 130 px with value 0 (0.117 km²) are excluded.
- Shares from pixel counts: 1.86 / 14.04 / 25.67 / 27.05 / 31.37 %. H+VH = 58.43 %. L+VL = 15.90 %.
- Aquifer classes 4–5 = 81.68 %. Thickness classes 4–5 = 18.78 %. Both layers sit on ≈1.02 km cells (1.043 km² per cell).
- AHP: the 6×6 matrix as recorded gives eigenvector weights DEM 0.036, SLP 0.072, DRN 0.211, RNF 0.399,
  THK 0.144, AQF 0.138. λmax = 6.519, CI = 0.104, CR = 0.084 (RI = 1.24).

## Discrepancies flagged for the authors (also highlighted yellow in the docx)
1. **AHP weights.** UWPZ.xlsx also lists a separate 4-criterion weight set (DRN 0.49, SLP 0.25, DEM 0.13, RNF 0.13).
   That set does not follow from the pairwise matrix, which gives the weights above, and it leaves out both aquifer layers.
   Confirm which weights went into the Raster Calculator.
2. Matrix column "DEP" is assumed to mean the aquifer-type layer. The RNF–THK entry was typed as 0.3 (≈1/3).
3. Abstract percentages 31.38 % and 14.05 % come from the rounded km² values. The pixel counts give 31.37 % and 14.04 %.
4. **Validation sample.** The abstract reports 36 observations at 15 locations. `Bhopal_2022_Water_Level_layer.csv` holds
   16 records (7 Jan, 7 pre-monsoon, 2 Nov 2022). These sit at exactly 15 distinct locations. The validation statistics
   (r, ρ, R², RMSE, MAE, class means) could not be recomputed because the sampled GWPZ class per well is not in the files.
5. The covering letter names August 2019 plus three 2022 periods. The abstract names only Jan/May/Nov 2022.
6. In the Nov-2022 sheet, Berasia and Chichli both read 6.12 m. The Jan-2022 sheet has two different readings
   (2.8 m and 1.8 m) at the same coordinate (23.21389, 77.475).
7. Author block: Mukul's ORCID differs between the cover letter (0009-0004-8767-7643) and the author list
   (0009-0004-4960-9666). The cover-letter ID also appears as Bikash Das's ORCID. Bikash's e-mail `ressch.` may be a typo.
9. **Maps vs. method.** Map 2 shows only DEM/drainage/rainfall/slope beside the GWPZ map. Its pattern follows the
   drainage buffers, and the ≈1 km aquifer/thickness blocks are not visible. This suggests the 4-criterion weights (point 1)
   were the ones actually used.
10. Map typos and fixes: "Potenstial" (map 2 title) and "Lagends" (map 3) need correcting. Map 1 has no scale bar. Map 1 credits CGWB
    monitoring data while the text cites Bhuvan-UWIS. Map 1 confirms the DEM is SRTM, and map 3 confirms QGIS 3.44; both are now in the paper.
8. QGIS band statistics for the DEM include 0-valued background (valid = 100 %), so the DEM class mean (2.11) is not used.
