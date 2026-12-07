# Bhopal WSF paper: full-length GeoAI version (target: *Geodata and AI*, Elsevier)

Target journal: **Geodata and AI** (ISSN 3050-483X). The APC is waived (100 %) for articles
**submitted by 31 Dec 2026** and accepted after peer review, according to the journal's
open-access page (checked 7 Dec 2026). Scopus indexing is still not verified. Check it
on scopus.com/sources. Scope fit is also still open: send a pre-submission enquiry to the editor.

## Why the workflow runs in GEE

The WSF rasters are too large to move around. All heavy raster work happens in Google
Earth Engine, and only small CSV tables come out of it. Python then runs on those CSVs.

## Steps

| # | Where | File | Produces |
|---|---|---|---|
| 1 | GEE: upload assets | the BMC boundary shapefile and a major-roads shapefile (OSM via QGIS QuickOSM) | `users/<you>/BMC_boundary`, `users/<you>/Bhopal_major_roads` |
| 2 | GEE | `gee/01_wsf_change_and_ml_sample.js` | `bhopal_wsf_change_areas.csv`, `bhopal_ml_sample.csv`, `bhopal_predict_grid_100m.csv` |
| 3 | GEE | `gee/02_accuracy_assessment_points.js` | `bhopal_accuracy_points.csv`, `bhopal_accuracy_key.csv`, `bhopal_accuracy_points_kml.kml` |
| 4 | Google Earth Pro, by hand | open the KML and use the historical-imagery slider | fill `ref_2015` and `ref_2019` (0/1) for each point, **without looking at the WSF map** |
| 3b | GEE | `gee/03_obf_centroids_and_grid_stats.js` | boundary totals, 1 km grid stats, OBF centroids, 100 m KDE points |
| 4b | Python | `python/descriptive_stats_and_kde.py` | `numbers_ledger.json`: **the only source of numbers for the manuscript**, plus density-class table and KDE bandwidth sensitivity |
| 5 | Python | `python/ml_growth_drivers.py` | spatial vs random CV comparison, SHAP drivers, susceptibility map |
| 6 | Python | `python/accuracy_assessment.py` | error matrix, user's/producer's/overall accuracy, area-adjusted areas with 95 % CI |

Put the exported CSVs in `data/`. Outputs go to `outputs/`.

```bash
pip install scikit-learn xgboost shap pandas matplotlib
python python/ml_growth_drivers.py --sample data/bhopal_ml_sample.csv --grid data/bhopal_predict_grid_100m.csv --out outputs/ml
python python/accuracy_assessment.py --points data/bhopal_accuracy_points.csv --key data/bhopal_accuracy_key.csv --areas data/bhopal_wsf_change_areas.csv --out outputs/accuracy
```

See `REVIEWER_ISSUES_AND_FIXES.md` for how each rejection point is addressed.

## Things to check in GEE before the run

- **WSF 2019 asset ID.** It comes from the awesome-gee-community-catalog and is written as
  `projects/sat-io/open-datasets/WSF/WSF_2019`. Confirm it in the catalog, and if it is
  different, change only that path in both scripts.
- **City-centre point.** It is set to New Market at about 77.4005 E, 23.2340 N. Correct it on the map.
- **Change areas.** Compare `bhopal_wsf_change_areas.csv` with the proceedings figures
  (82.46 / 89.82 / 7.36 km²). If they differ, use the GEE figures and record why.

## Design decisions (each must be stated in the paper)

- **Open Buildings v3 is not an ML predictor.** It is built from c. 2023 imagery, so it already
  contains buildings constructed in 2015–2019, which would leak the answer into the model.
  It is used only for the descriptive building-density and KDE part.
- **WSF 2015 and WSF 2019 come from different inputs.** WSF 2015 uses S1 + Landsat-8 and
  WSF 2019 uses S1 + S2. Part of the apparent change, especially "loss", may come from the
  change in method. The independent accuracy assessment (step 4) is how the paper measures this.
- **The training sample is class-balanced.** The model output is therefore *relative*
  susceptibility, not a calibrated probability.
- **OSM roads are present-day data.** This is a caveat for the "distance to road" predictor.
- **No overlap with the AGERS-2026 UMAP paper** (`../Bhopal_Urban_Morphology_UMAP`). That paper
  already clusters OBF morphology, so this paper's ML contribution is growth-driver
  prediction, and it cites the UMAP paper rather than repeating it.
- **Building count discrepancy.** The UMAP package gives 143,864 OBF buildings and the proceedings
  paper gives 138,745 (confidence ≥ 0.65). Both numbers must be reconciled and explained.

## Status

- The Python scripts were tested end to end on synthetic data only. No real results exist yet.
- The GEE scripts have not been run, because this environment has no Earth Engine access.
  Run them in the Code Editor and report any error message.
