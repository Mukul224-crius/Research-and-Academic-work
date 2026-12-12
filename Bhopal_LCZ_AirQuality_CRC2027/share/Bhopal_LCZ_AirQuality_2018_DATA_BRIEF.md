# Bhopal LCZ × Air Quality 2018 – data brief

Share this file together with `Bhopal_LCZ_AirQuality_2018_DATA_PACKAGE.xlsx`. All numbers are final values (no formulas).

## Context and caveats
- **Study:** Local Climate Zones (LCZ) and satellite air quality, Bhopal (Madhya Pradesh, India), year 2018. Book chapter in preparation.
- **Study area:** Bhopal city boundary, ~412 km2. 13 LCZ classes present (2,3,5,6,8,9 built; A-G = 11-17 land cover).
- **LCZ data:** Demuzere et al. (2022) global 100 m LCZ map, band LCZ_Filter, nominal year 2018 (GEE RUB/RUBCLIM/LCZ/global_lcz_map/latest).
- **Grid:** All satellite layers resampled (bilinear, in Google Earth Engine) to a 100 m grid, EPSG:32643; 41,982 valid pixels.
- **Satellite variables:** Sentinel-5P TROPOMI NO2 (tropospheric column), CO, SO2, O3 (total columns); WashU ACAG surface PM2.5; MODIS MAIAC AOD 550 nm.
- **Ground data:** MPPCB manual monitoring stations (6), daily values for February and September 2018 only.
- **Main finding:** NO2 follows urban form: built LCZs +7.7% vs land-cover LCZs; LCZ class explains eta2=0.40 of NO2 pixel variance. Other variables show weak or no LCZ signal.
- **Caveat 1:** TROPOMI native footprint ~3.5x7 km (gridded ~1.1 km); 100 m resampling smooths, it does not add detail.
- **Caveat 2:** Gas columns are not surface concentrations; only PM2.5 is a surface (model-based) estimate. AOD is not PM10.
- **Caveat 3:** SO2 is near the detection limit (only 9 months); its reversed LCZ pattern is treated as retrieval noise. O3 total column varies < 0.5 DU (below retrieval uncertainty).
- **Caveat 4:** Pixels are spatially autocorrelated: eta2 and d are descriptive; no significance tests. LCZ 2 and 5 are tiny (<0.4 km2).
- **Caveat 5:** Ground vs satellite is a 'ground comparison', not validation (6 stations, 2 months). NO2=4.5 and SO2=2.0 in ground data are likely below-detection reports.
- **Sheets:** Datasets, Layer_Stats_100m, LCZavg_Raster_Stats, Stats_by_LCZ, Stats_by_LCZ_wide, LCZ_Association, Class_Areas_Jenks, LCZ_Classes, Ground_Daily, Ground_Station_Month, NAAQS

## Same prompt for every AI (copy exactly)

```
Build an interactive analytical dashboard (a single self-contained HTML file) from the attached data package
"Bhopal LCZ x Air Quality 2018". Read the README sheet first and respect every caveat.
Requirements:
1. Overview: study facts, KPI tiles (area, 13 LCZ classes, 41,982 pixels, NO2 eta2 = 0.40, built vs natural NO2 +7.7%).
2. LCZ explorer: pick a pollutant -> class means with +/-1 SD by LCZ (standard LCZ colours from LCZ_Classes), city-mean line.
3. Comparison of all six variables across LCZ classes (standardized, e.g. % difference or z-score heatmap).
4. "Which pollutants follow urban form?": eta2 and built-vs-natural d (LCZ_Association).
5. Area: LCZ composition and area per graduated class (Class_Areas_Jenks).
6. Ground stations: daily PM10/PM2.5/NO2 by station and month vs Indian NAAQS (Ground_Daily, NAAQS).
7. Data quality panel: state the caveats (synthetic annual, SO2 9 months, O3 below uncertainty, column vs surface, autocorrelation).
Rules: use only the numbers in the file, do not invent data, no dual y-axes, label units, colour-blind-safe palettes
(except the standard LCZ colours), tooltips, filters, a table view, works offline. Never call the ground comparison "validation".
```

## Datasets

| variable   | source / GEE collection                                                 | band                                   | native resolution                          | period                              | unit           |
|:-----------|:------------------------------------------------------------------------|:---------------------------------------|:-------------------------------------------|:------------------------------------|:---------------|
| NO2        | COPERNICUS/S5P/OFFL/L3_NO2                                              | tropospheric_NO2_column_number_density | ~1.1 km (L3 grid)                          | Jul 2018-Jun 2019                   | umol/m2 (x1e6) |
| CO         | COPERNICUS/S5P/OFFL/L3_CO                                               | CO_column_number_density               | ~1.1 km                                    | Jul 2018-Jun 2019                   | mmol/m2 (x1e3) |
| SO2        | S5P NRTI to 4 Dec 2018 + OFFL L3_SO2                                    | SO2_column_number_density              | ~1.1 km                                    | Jul 2018-Jun 2019 (no Jul-Sep 2018) | umol/m2 (x1e6) |
| O3         | S5P NRTI to 7 Sep 2018 + OFFL L3_O3                                     | O3_column_number_density               | ~1.1 km                                    | Jul 2018-Jun 2019                   | DU (x2241.15)  |
| PM2.5      | projects/sat-io/open-datasets/GLOBAL-SATELLITE-PM25/ANNUAL (WashU ACAG) | band 0                                 | 0.01 deg                                   | 2018                                | ug/m3          |
| AOD550     | MODIS/061/MCD19A2_GRANULES                                              | Optical_Depth_055 (QA best, x0.001)    | 1 km                                       | Jan-Dec 2018                        | unitless       |
| LCZ        | RUB/RUBCLIM/LCZ/global_lcz_map/latest                                   | LCZ_Filter                             | 100 m (95.16 m after reprojection in QGIS) | nominal 2018                        | class code     |

## Layer statistics – 100 m pixel layers

| layer                                      | unit     |     min |     max |    mean |     sd |   valid_pixels_pct |   cv_pct |
|:-------------------------------------------|:---------|--------:|--------:|--------:|-------:|-------------------:|---------:|
| NO2                                        | umol/m2  |  25.395 |  37.309 |  32.13  |  2.334 |              57.34 |    7.263 |
| CO                                         | mmol/m2  |  34.966 |  36.614 |  35.814 |  0.296 |              57.34 |    0.827 |
| SO2                                        | umol/m2  |  29.565 | 177.85  |  93.557 | 30.445 |              57.34 |   32.542 |
| O3                                         | DU       | 262.971 | 263.44  | 263.2   |  0.082 |              57.34 |    0.031 |
| PM2.5                                      | ug/m3    |  37.473 |  44.082 |  42.566 |  0.716 |              57.34 |    1.682 |
| AOD550 (water masked)                      | unitless |   0.273 |   1.083 |   0.469 |  0.047 |              53.56 |    9.932 |
| LCZ code (categorical; incl. 0 background) | code     |   0     |  17     |   5.554 |  5.917 |             100    |  nan     |

## Layer statistics – rasterized LCZ class-mean layers

| layer                |     min |     max |    mean |     sd |   valid_pixels_pct |   sd_ratio_sq_vs_100m |
|:---------------------|--------:|--------:|--------:|-------:|-------------------:|----------------------:|
| NO2                  |  28.958 |  35.166 |  32.175 |  1.461 |              56.12 |                 0.392 |
| CO                   |  35.362 |  36.198 |  35.815 |  0.094 |              56.12 |                 0.101 |
| SO2                  |  56.965 | 126.08  |  93.347 | 13.941 |              56.12 |                 0.21  |
| O3                   | 263.165 | 263.311 | 263.2   |  0.018 |              56.12 |                 0.047 |
| PM2.5                |  40.967 |  42.866 |  42.568 |  0.326 |              56.12 |                 0.207 |
| AOD550 (incl. water) |   0.391 |   0.476 |   0.468 |  0.014 |              56.12 |                 0.089 |

## LCZ classes

|   lcz | code   | name               | type       |   pixels_95m |   area_km2 | standard_colour   |   share_pct |
|------:|:-------|:-------------------|:-----------|-------------:|-----------:|:------------------|------------:|
|     2 | 2      | Compact midrise    | built      |           26 |      0.235 | #d10000           |       0.057 |
|     3 | 3      | Compact low-rise   | built      |         4117 |     37.281 | #ff0000           |       9.06  |
|     5 | 5      | Open midrise       | built      |           45 |      0.407 | #ff6600           |       0.099 |
|     6 | 6      | Open low-rise      | built      |        14741 |    133.485 | #ff9955           |      32.439 |
|     8 | 8      | Large low-rise     | built      |         2112 |     19.125 | #bcbcbc           |       4.648 |
|     9 | 9      | Sparsely built     | built      |         3609 |     32.681 | #ffccaa           |       7.942 |
|    11 | A      | Dense trees        | land cover |          415 |      3.758 | #006a00           |       0.913 |
|    12 | B      | Scattered trees    | land cover |          183 |      1.657 | #00aa00           |       0.403 |
|    13 | C      | Bush, scrub        | land cover |          167 |      1.512 | #648525           |       0.367 |
|    14 | D      | Low plants         | land cover |        16184 |    146.552 | #b9db79           |      35.615 |
|    15 | E      | Bare rock or paved | land cover |          334 |      3.024 | #000000           |       0.735 |
|    16 | F      | Bare soil or sand  | land cover |          925 |      8.376 | #fbf7ae           |       2.036 |
|    17 | G      | Water              | land cover |         2584 |     23.399 | #6a6aff           |       5.686 |

## Class means by LCZ (main variables)

|   lcz | lcz_code   | lcz_name           | lcz_type   |   area_km2_95m_grid |   AOD550 |     CO |    NO2 |      O3 |   PM2.5 |     SO2 |
|------:|:-----------|:-------------------|:-----------|--------------------:|---------:|-------:|-------:|--------:|--------:|--------:|
|     2 | 2          | Compact midrise    | built      |               0.235 |    0.467 | 35.966 | 33.116 | 263.172 |  42.866 |  66.321 |
|     3 | 3          | Compact low-rise   | built      |              37.281 |    0.461 | 35.936 | 34.627 | 263.169 |  42.628 |  75.146 |
|     5 | 5          | Open midrise       | built      |               0.407 |    0.391 | 36.198 | 35.166 | 263.24  |  42.408 |  56.965 |
|     6 | 6          | Open low-rise      | built      |             133.485 |    0.472 | 35.872 | 33.284 | 263.2   |  42.706 |  84.656 |
|     8 | 8          | Large low-rise     | built      |              19.125 |    0.472 | 35.997 | 34.302 | 263.165 |  42.682 |  72.113 |
|     9 | 9          | Sparsely built     | built      |              32.681 |    0.457 | 35.686 | 31.006 | 263.207 |  42.626 |  95.394 |
|    11 | A          | Dense trees        | land cover |               3.758 |    0.399 | 35.647 | 31.22  | 263.236 |  41.986 | 103.057 |
|    12 | B          | Scattered trees    | land cover |               1.657 |    0.418 | 35.772 | 31.003 | 263.279 |  42.341 | 102.54  |
|    13 | C          | Bush, scrub        | land cover |               1.512 |    0.442 | 35.617 | 30.502 | 263.272 |  41.906 | 120.393 |
|    14 | D          | Low plants         | land cover |             146.552 |    0.476 | 35.778 | 30.736 | 263.204 |  42.644 | 109.611 |
|    15 | E          | Bare rock or paved | land cover |               3.024 |    0.437 | 35.362 | 28.958 | 263.311 |  40.967 | 126.08  |
|    16 | F          | Bare soil or sand  | land cover |               8.376 |    0.47  | 35.714 | 31.169 | 263.184 |  42.44  |  80.313 |
|    17 | G          | Water              | land cover |              23.399 |    0.43  | 35.692 | 31.898 | 263.212 |  41.44  |  81.942 |

## LCZ association metrics

| pollutant   |   eta2 |   city_mean |   city_sd |   built_mean |   natural_mean |   d_built_minus_natural |   pct_built_vs_natural |   n_pixels |
|:------------|-------:|------------:|----------:|-------------:|---------------:|------------------------:|-----------------------:|-----------:|
| NO2         |  0.395 |      32.148 |     2.326 |       33.257 |         30.876 |                   1.024 |                  7.71  |      41982 |
| SO2         |  0.21  |      93.588 |    30.496 |       83.532 |        105.128 |                  -0.708 |                -20.542 |      41982 |
| PM25        |  0.209 |      42.566 |     0.717 |       42.679 |         42.438 |                   0.337 |                  0.568 |      41982 |
| CO          |  0.102 |      35.814 |     0.296 |       35.866 |         35.753 |                   0.381 |                  0.315 |      41982 |
| AOD550      |  0.069 |       0.468 |     0.051 |        0.468 |          0.468 |                  -0.013 |                 -0.14  |      41044 |
| O3          |  0.048 |     263.2   |     0.082 |      263.193 |        263.208 |                  -0.185 |                 -0.006 |      41982 |

## Area per graduated (Jenks) class

| pollutant   |   class_no |   lower |   upper |   area_km2 |   share_pct | lcz_classes   |
|:------------|-----------:|--------:|--------:|-----------:|------------:|:--------------|
| NO2         |          1 |  28.958 |  28.958 |       3.02 |        0.74 | E             |
| NO2         |          2 |  28.958 |  31.22  |     194.54 |       47.28 | 9 A B C D F   |
| NO2         |          3 |  31.22  |  31.898 |      23.4  |        5.69 | G             |
| NO2         |          4 |  31.898 |  33.284 |     133.72 |       32.5  | 2 6           |
| NO2         |          5 |  33.284 |  35.166 |      56.81 |       13.81 | 3 5 8         |
| CO          |          1 |  35.362 |  35.362 |       3.02 |        0.74 | E             |
| CO          |          2 |  35.362 |  35.714 |      69.73 |       16.94 | 9 A C F G     |
| CO          |          3 |  35.714 |  35.872 |     281.69 |       68.46 | 6 B D         |
| CO          |          4 |  35.872 |  35.997 |      56.64 |       13.76 | 2 3 8         |
| CO          |          5 |  35.997 |  36.198 |       0.41 |        0.1  | 5             |
| SO2         |          1 |  56.965 |  56.965 |       0.41 |        0.1  | 5             |
| SO2         |          2 |  56.965 |  75.146 |      56.64 |       13.76 | 2 3 8         |
| SO2         |          3 |  75.146 |  84.656 |     165.26 |       40.16 | 6 F G         |
| SO2         |          4 |  84.656 | 109.611 |     184.65 |       44.87 | 9 A B D       |
| SO2         |          5 | 109.611 | 126.08  |       4.54 |        1.1  | C E           |
| O3          |          1 | 263.165 | 263.184 |      65.02 |       15.8  | 2 3 8 F       |
| O3          |          2 | 263.184 | 263.212 |     336.12 |       81.68 | 6 9 D G       |
| O3          |          3 | 263.212 | 263.24  |       4.17 |        1.01 | 5 A           |
| O3          |          4 | 263.24  | 263.279 |       3.17 |        0.77 | B C           |
| O3          |          5 | 263.279 | 263.311 |       3.02 |        0.74 | E             |
| PM25        |          1 |  40.967 |  40.967 |       3.02 |        0.74 | E             |
| PM25        |          2 |  40.967 |  41.44  |      23.4  |        5.69 | G             |
| PM25        |          3 |  41.44  |  41.986 |       5.27 |        1.28 | A C           |
| PM25        |          4 |  41.986 |  42.44  |      10.44 |        2.54 | 5 B F         |
| PM25        |          5 |  42.44  |  42.866 |     369.36 |       89.76 | 2 3 6 8 9 D   |
| AOD550      |          1 |   0.391 |   0.399 |       4.17 |        1.01 | 5 A           |
| AOD550      |          2 |   0.399 |   0.418 |       1.66 |        0.4  | B             |
| AOD550      |          3 |   0.418 |   0.442 |      27.94 |        6.79 | C E G         |
| AOD550      |          4 |   0.442 |   0.461 |      69.96 |       17    | 3 9           |
| AOD550      |          5 |   0.461 |   0.476 |     307.77 |       74.79 | 2 6 8 D F     |

## Ground station monthly means

| sid   | station            | zone        | month   |   NO2_mean |   NO2_count |   SO2_mean |   SO2_count |   PM10_mean |   PM10_count |   PM25_mean |   PM25_count |
|:------|:-------------------|:------------|:--------|-----------:|------------:|-----------:|------------:|------------:|-------------:|------------:|-------------:|
| S1    | Paryawaran Parisar | Residential | Feb     |       5.43 |          21 |       2    |          21 |       50.1  |           21 |       31.86 |           21 |
| S1    | Paryawaran Parisar | Residential | Sep     |       6.05 |           6 |       2    |           6 |       54.15 |            6 |       22.98 |            6 |
| S2    | Civil Hospital     | Commercial  | Feb     |      15.89 |          21 |       6.82 |          21 |      158.48 |           21 |       60.4  |           21 |
| S2    | Civil Hospital     | Commercial  | Sep     |      10.72 |           5 |       6.04 |           5 |       85.02 |            5 |       39.3  |            5 |
| S3    | CETP Govindpura    | Industrial  | Feb     |      12.08 |          22 |       3.25 |          22 |      136.41 |           22 |       55.25 |           22 |
| S3    | CETP Govindpura    | Industrial  | Sep     |       9.78 |           5 |       3.24 |           5 |       87.84 |            5 |       40.16 |            5 |
| S4    | Kolar Thana        | Residential | Feb     |      17.59 |          21 |       7.19 |          21 |      166.97 |           21 |       66.51 |           21 |
| S4    | Kolar Thana        | Residential | Sep     |       9.62 |           6 |       4.98 |           6 |       98.05 |            6 |       48.28 |            6 |
| S5    | Mrignayani         | Commercial  | Feb     |      18.61 |          21 |       8.3  |          21 |      171.14 |           21 |       71.88 |           21 |
| S5    | Mrignayani         | Commercial  | Sep     |      12.07 |           6 |       8.58 |           6 |       92.85 |            6 |       44.28 |            6 |
| S6    | University         | Commercial  | Feb     |      11.27 |          20 |       5.35 |          20 |      144.28 |           20 |       52.5  |           20 |
| S6    | University         | Commercial  | Sep     |       7.25 |           6 |       4.38 |           6 |       85.65 |            6 |       37.97 |            6 |

## Indian NAAQS 2009

| pollutant   | limit_24h_ug_m3   |   limit_annual_ug_m3 |
|:------------|:------------------|---------------------:|
| PM10        | 100               |                   60 |
| PM2.5       | 60                |                   40 |
| NO2         | 80                |                   40 |
| SO2         | 80                |                   50 |
| O3          | 100 (8 h)         |                  nan |
| CO          | 2 mg/m3 (8 h)     |                  nan |
| NH3         | 400               |                  100 |

## Long table: statistics by LCZ (incl. observed Jul–Dec 2018 check)

| variable   | unit     | period                                  |   lcz | lcz_code   | lcz_name           | lcz_type   |   pixels_100m |   area_km2 |    mean |     sd |   cv_pct |   city_mean |   pct_diff_from_city |
|:-----------|:---------|:----------------------------------------|------:|:-----------|:-------------------|:-----------|--------------:|-----------:|--------:|-------:|---------:|------------:|---------------------:|
| AOD550     | unitless | annual 2018                             |     2 | 2          | Compact midrise    | built      |            22 |       0.22 |   0.467 |  0.045 |    9.672 |       0.468 |               -0.266 |
| AOD550     | unitless | annual 2018                             |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 |   0.461 |  0.044 |    9.55  |       0.468 |               -1.464 |
| AOD550     | unitless | annual 2018                             |     5 | 5          | Open midrise       | built      |            34 |       0.34 |   0.391 |  0.052 |   13.39  |       0.468 |              -16.468 |
| AOD550     | unitless | annual 2018                             |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 |   0.472 |  0.042 |    8.848 |       0.468 |                0.792 |
| AOD550     | unitless | annual 2018                             |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 |   0.472 |  0.038 |    8.011 |       0.468 |                0.869 |
| AOD550     | unitless | annual 2018                             |     9 | 9          | Sparsely built     | built      |          3262 |      32.62 |   0.457 |  0.073 |   16.02  |       0.468 |               -2.352 |
| AOD550     | unitless | annual 2018                             |    11 | A          | Dense trees        | land cover |           376 |       3.76 |   0.399 |  0.068 |   17.102 |       0.468 |              -14.693 |
| AOD550     | unitless | annual 2018                             |    12 | B          | Scattered trees    | land cover |           165 |       1.65 |   0.418 |  0.074 |   17.611 |       0.468 |              -10.544 |
| AOD550     | unitless | annual 2018                             |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 |   0.442 |  0.054 |   12.261 |       0.468 |               -5.587 |
| AOD550     | unitless | annual 2018                             |    14 | D          | Low plants         | land cover |         14992 |     149.92 |   0.476 |  0.04  |    8.334 |       0.468 |                1.759 |
| AOD550     | unitless | annual 2018                             |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 |   0.437 |  0.062 |   14.246 |       0.468 |               -6.515 |
| AOD550     | unitless | annual 2018                             |    16 | F          | Bare soil or sand  | land cover |           821 |       8.21 |   0.47  |  0.047 |   10.022 |       0.468 |                0.568 |
| AOD550     | unitless | annual 2018                             |    17 | G          | Water              | land cover |          1860 |      18.6  |   0.43  |  0.098 |   22.745 |       0.468 |               -8.074 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |     2 | 2          | Compact midrise    | built      |            22 |       0.22 |  35.047 |  0.349 |    0.995 |      34.576 |                1.363 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 |  34.762 |  0.494 |    1.422 |      34.576 |                0.54  |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |     5 | 5          | Open midrise       | built      |            34 |       0.34 |  35.336 |  0.337 |    0.953 |      34.576 |                2.2   |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 |  34.585 |  0.501 |    1.448 |      34.576 |                0.028 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 |  34.873 |  0.351 |    1.006 |      34.576 |                0.861 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 |  34.527 |  0.454 |    1.316 |      34.576 |               -0.142 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |    11 | A          | Dense trees        | land cover |           385 |       3.85 |  34.4   |  0.351 |    1.02  |      34.576 |               -0.509 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |    12 | B          | Scattered trees    | land cover |           167 |       1.67 |  34.701 |  0.419 |    1.208 |      34.576 |                0.363 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 |  34.241 |  0.346 |    1.01  |      34.576 |               -0.966 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |    14 | D          | Low plants         | land cover |         15245 |     152.45 |  34.5   |  0.396 |    1.148 |      34.576 |               -0.219 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 |  34.015 |  0.199 |    0.586 |      34.576 |               -1.62  |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 |  34.579 |  0.358 |    1.036 |      34.576 |                0.009 |
| CO         | mmol/m2  | observed Jul-Dec 2018                   |    17 | G          | Water              | land cover |          2385 |      23.85 |  34.644 |  0.269 |    0.776 |      34.576 |                0.198 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |     2 | 2          | Compact midrise    | built      |            22 |       0.22 |  35.966 |  0.306 |    0.85  |      35.814 |                0.426 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 |  35.936 |  0.25  |    0.695 |      35.814 |                0.341 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |     5 | 5          | Open midrise       | built      |            34 |       0.34 |  36.198 |  0.164 |    0.453 |      35.814 |                1.073 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 |  35.872 |  0.265 |    0.739 |      35.814 |                0.162 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 |  35.997 |  0.2   |    0.555 |      35.814 |                0.511 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 |  35.686 |  0.303 |    0.849 |      35.814 |               -0.355 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |    11 | A          | Dense trees        | land cover |           385 |       3.85 |  35.647 |  0.254 |    0.714 |      35.814 |               -0.465 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |    12 | B          | Scattered trees    | land cover |           167 |       1.67 |  35.772 |  0.198 |    0.553 |      35.814 |               -0.115 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 |  35.617 |  0.275 |    0.772 |      35.814 |               -0.549 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |    14 | D          | Low plants         | land cover |         15245 |     152.45 |  35.778 |  0.322 |    0.9   |      35.814 |               -0.1   |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 |  35.362 |  0.132 |    0.374 |      35.814 |               -1.262 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 |  35.714 |  0.25  |    0.699 |      35.814 |               -0.278 |
| CO         | mmol/m2  | synthetic annual Jul2018-Jun2019        |    17 | G          | Water              | land cover |          2385 |      23.85 |  35.692 |  0.164 |    0.459 |      35.814 |               -0.339 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |     2 | 2          | Compact midrise    | built      |            22 |       0.22 |  32.706 |  0.788 |    2.41  |      31.569 |                3.601 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 |  33.548 |  2.208 |    6.582 |      31.569 |                6.271 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |     5 | 5          | Open midrise       | built      |            34 |       0.34 |  33.884 |  1.774 |    5.237 |      31.569 |                7.334 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 |  32.278 |  2.207 |    6.836 |      31.569 |                2.246 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 |  33.139 |  2.635 |    7.95  |      31.569 |                4.973 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 |  30.758 |  1.833 |    5.96  |      31.569 |               -2.569 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |    11 | A          | Dense trees        | land cover |           385 |       3.85 |  29.68  |  2.228 |    7.508 |      31.569 |               -5.984 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |    12 | B          | Scattered trees    | land cover |           167 |       1.67 |  29.437 |  2.035 |    6.914 |      31.569 |               -6.754 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 |  29.672 |  1.974 |    6.652 |      31.569 |               -6.008 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |    14 | D          | Low plants         | land cover |         15245 |     152.45 |  30.625 |  1.827 |    5.966 |      31.569 |               -2.989 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 |  28.157 |  1.106 |    3.926 |      31.569 |              -10.807 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 |  31.126 |  2.134 |    6.856 |      31.569 |               -1.403 |
| NO2        | umol/m2  | observed Jul-Dec 2018                   |    17 | G          | Water              | land cover |          2385 |      23.85 |  31.588 |  1.852 |    5.864 |      31.569 |                0.059 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |     2 | 2          | Compact midrise    | built      |            22 |       0.22 |  33.116 |  2.671 |    8.066 |      32.148 |                3.01  |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 |  34.627 |  1.625 |    4.694 |      32.148 |                7.71  |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |     5 | 5          | Open midrise       | built      |            34 |       0.34 |  35.166 |  0.977 |    2.778 |      32.148 |                9.387 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 |  33.284 |  1.928 |    5.791 |      32.148 |                3.534 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 |  34.302 |  1.767 |    5.152 |      32.148 |                6.7   |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 |  31.006 |  1.76  |    5.678 |      32.148 |               -3.555 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |    11 | A          | Dense trees        | land cover |           385 |       3.85 |  31.22  |  1.956 |    6.264 |      32.148 |               -2.887 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |    12 | B          | Scattered trees    | land cover |           167 |       1.67 |  31.003 |  1.414 |    4.562 |      32.148 |               -3.562 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 |  30.502 |  1.757 |    5.759 |      32.148 |               -5.122 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |    14 | D          | Low plants         | land cover |         15245 |     152.45 |  30.736 |  1.796 |    5.844 |      32.148 |               -4.393 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 |  28.958 |  0.828 |    2.859 |      32.148 |               -9.925 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 |  31.169 |  1.819 |    5.836 |      32.148 |               -3.047 |
| NO2        | umol/m2  | synthetic annual Jul2018-Jun2019        |    17 | G          | Water              | land cover |          2385 |      23.85 |  31.898 |  1.679 |    5.263 |      32.148 |               -0.78  |
| O3         | DU       | observed Jul-Dec 2018                   |     2 | 2          | Compact midrise    | built      |            22 |       0.22 | 265.144 |  0.188 |    0.071 |     265.224 |               -0.03  |
| O3         | DU       | observed Jul-Dec 2018                   |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 | 265.211 |  0.146 |    0.055 |     265.224 |               -0.005 |
| O3         | DU       | observed Jul-Dec 2018                   |     5 | 5          | Open midrise       | built      |            34 |       0.34 | 265.344 |  0.097 |    0.036 |     265.224 |                0.045 |
| O3         | DU       | observed Jul-Dec 2018                   |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 | 265.214 |  0.16  |    0.06  |     265.224 |               -0.004 |
| O3         | DU       | observed Jul-Dec 2018                   |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 | 265.204 |  0.117 |    0.044 |     265.224 |               -0.008 |
| O3         | DU       | observed Jul-Dec 2018                   |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 | 265.255 |  0.198 |    0.074 |     265.224 |                0.012 |
| O3         | DU       | observed Jul-Dec 2018                   |    11 | A          | Dense trees        | land cover |           385 |       3.85 | 265.348 |  0.138 |    0.052 |     265.224 |                0.047 |
| O3         | DU       | observed Jul-Dec 2018                   |    12 | B          | Scattered trees    | land cover |           167 |       1.67 | 265.394 |  0.107 |    0.04  |     265.224 |                0.064 |
| O3         | DU       | observed Jul-Dec 2018                   |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 | 265.327 |  0.111 |    0.042 |     265.224 |                0.039 |
| O3         | DU       | observed Jul-Dec 2018                   |    14 | D          | Low plants         | land cover |         15245 |     152.45 | 265.221 |  0.161 |    0.061 |     265.224 |               -0.001 |
| O3         | DU       | observed Jul-Dec 2018                   |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 | 265.363 |  0.088 |    0.033 |     265.224 |                0.052 |
| O3         | DU       | observed Jul-Dec 2018                   |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 | 265.178 |  0.209 |    0.079 |     265.224 |               -0.017 |
| O3         | DU       | observed Jul-Dec 2018                   |    17 | G          | Water              | land cover |          2385 |      23.85 | 265.246 |  0.149 |    0.056 |     265.224 |                0.009 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |     2 | 2          | Compact midrise    | built      |            22 |       0.22 | 263.172 |  0.063 |    0.024 |     263.2   |               -0.01  |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 | 263.169 |  0.074 |    0.028 |     263.2   |               -0.012 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |     5 | 5          | Open midrise       | built      |            34 |       0.34 | 263.24  |  0.042 |    0.016 |     263.2   |                0.015 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 | 263.2   |  0.08  |    0.03  |     263.2   |                0     |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 | 263.165 |  0.086 |    0.033 |     263.2   |               -0.013 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 | 263.207 |  0.092 |    0.035 |     263.2   |                0.003 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |    11 | A          | Dense trees        | land cover |           385 |       3.85 | 263.236 |  0.06  |    0.023 |     263.2   |                0.014 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |    12 | B          | Scattered trees    | land cover |           167 |       1.67 | 263.279 |  0.04  |    0.015 |     263.2   |                0.03  |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 | 263.272 |  0.054 |    0.02  |     263.2   |                0.027 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |    14 | D          | Low plants         | land cover |         15245 |     152.45 | 263.204 |  0.079 |    0.03  |     263.2   |                0.002 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 | 263.311 |  0.047 |    0.018 |     263.2   |                0.042 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 | 263.184 |  0.08  |    0.03  |     263.2   |               -0.006 |
| O3         | DU       | synthetic annual Jul2018-Jun2019        |    17 | G          | Water              | land cover |          2385 |      23.85 | 263.212 |  0.086 |    0.033 |     263.2   |                0.005 |
| PM2.5      | ug/m3    | annual 2018                             |     2 | 2          | Compact midrise    | built      |            22 |       0.22 |  42.866 |  0.543 |    1.267 |      42.566 |                0.703 |
| PM2.5      | ug/m3    | annual 2018                             |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 |  42.628 |  0.553 |    1.298 |      42.566 |                0.144 |
| PM2.5      | ug/m3    | annual 2018                             |     5 | 5          | Open midrise       | built      |            34 |       0.34 |  42.408 |  0.555 |    1.309 |      42.566 |               -0.371 |
| PM2.5      | ug/m3    | annual 2018                             |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 |  42.706 |  0.55  |    1.287 |      42.566 |                0.328 |
| PM2.5      | ug/m3    | annual 2018                             |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 |  42.682 |  0.745 |    1.746 |      42.566 |                0.272 |
| PM2.5      | ug/m3    | annual 2018                             |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 |  42.626 |  0.601 |    1.41  |      42.566 |                0.14  |
| PM2.5      | ug/m3    | annual 2018                             |    11 | A          | Dense trees        | land cover |           385 |       3.85 |  41.986 |  0.959 |    2.285 |      42.566 |               -1.365 |
| PM2.5      | ug/m3    | annual 2018                             |    12 | B          | Scattered trees    | land cover |           167 |       1.67 |  42.341 |  0.713 |    1.683 |      42.566 |               -0.529 |
| PM2.5      | ug/m3    | annual 2018                             |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 |  41.906 |  1.016 |    2.423 |      42.566 |               -1.551 |
| PM2.5      | ug/m3    | annual 2018                             |    14 | D          | Low plants         | land cover |         15245 |     152.45 |  42.644 |  0.51  |    1.196 |      42.566 |                0.182 |
| PM2.5      | ug/m3    | annual 2018                             |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 |  40.967 |  0.736 |    1.797 |      42.566 |               -3.756 |
| PM2.5      | ug/m3    | annual 2018                             |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 |  42.44  |  0.491 |    1.156 |      42.566 |               -0.296 |
| PM2.5      | ug/m3    | annual 2018                             |    17 | G          | Water              | land cover |          2385 |      23.85 |  41.44  |  1.389 |    3.352 |      42.566 |               -2.645 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |     2 | 2          | Compact midrise    | built      |            22 |       0.22 |  68.391 | 28.205 |   41.241 |      98.035 |              -30.239 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 |  75.579 | 54.289 |   71.831 |      98.035 |              -22.906 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |     5 | 5          | Open midrise       | built      |            34 |       0.34 |  87.416 | 40.87  |   46.754 |      98.035 |              -10.832 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 |  82.528 | 60.75  |   73.611 |      98.035 |              -15.818 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 |  61.799 | 54.164 |   87.647 |      98.035 |              -36.963 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 | 106.714 | 46.865 |   43.916 |      98.035 |                8.853 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |    11 | A          | Dense trees        | land cover |           385 |       3.85 | 111.83  | 44.744 |   40.011 |      98.035 |               14.071 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |    12 | B          | Scattered trees    | land cover |           167 |       1.67 | 145.496 | 21.278 |   14.624 |      98.035 |               48.412 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 | 122.442 | 34.294 |   28.008 |      98.035 |               24.897 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |    14 | D          | Low plants         | land cover |         15245 |     152.45 | 117.653 | 61.844 |   52.565 |      98.035 |               20.011 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 | 131.743 | 10.049 |    7.627 |      98.035 |               34.384 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 |  81.043 | 47.197 |   58.238 |      98.035 |              -17.333 |
| SO2        | umol/m2  | observed Oct-Dec 2018 (no Jul-Sep data) |    17 | G          | Water              | land cover |          2385 |      23.85 | 106.445 | 44.058 |   41.39  |      98.035 |                8.578 |
| SO2        | umol/m2  | synthetic annual (9 months)             |     2 | 2          | Compact midrise    | built      |            22 |       0.22 |  66.321 | 11.847 |   17.863 |      93.588 |              -29.135 |
| SO2        | umol/m2  | synthetic annual (9 months)             |     3 | 3          | Compact low-rise   | built      |          3726 |      37.26 |  75.146 | 23.992 |   31.927 |      93.588 |              -19.705 |
| SO2        | umol/m2  | synthetic annual (9 months)             |     5 | 5          | Open midrise       | built      |            34 |       0.34 |  56.965 | 12.474 |   21.897 |      93.588 |              -39.132 |
| SO2        | umol/m2  | synthetic annual (9 months)             |     6 | 6          | Open low-rise      | built      |         13321 |     133.21 |  84.656 | 30.077 |   35.529 |      93.588 |               -9.544 |
| SO2        | umol/m2  | synthetic annual (9 months)             |     8 | 8          | Large low-rise     | built      |          1962 |      19.62 |  72.113 | 15.771 |   21.87  |      93.588 |              -22.946 |
| SO2        | umol/m2  | synthetic annual (9 months)             |     9 | 9          | Sparsely built     | built      |          3369 |      33.69 |  95.394 | 21.102 |   22.121 |      93.588 |                1.931 |
| SO2        | umol/m2  | synthetic annual (9 months)             |    11 | A          | Dense trees        | land cover |           385 |       3.85 | 103.057 | 20.466 |   19.859 |      93.588 |               10.119 |
| SO2        | umol/m2  | synthetic annual (9 months)             |    12 | B          | Scattered trees    | land cover |           167 |       1.67 | 102.54  | 23.77  |   23.181 |      93.588 |                9.566 |
| SO2        | umol/m2  | synthetic annual (9 months)             |    13 | C          | Bush, scrub        | land cover |           167 |       1.67 | 120.393 | 16.019 |   13.305 |      93.588 |               28.642 |
| SO2        | umol/m2  | synthetic annual (9 months)             |    14 | D          | Low plants         | land cover |         15245 |     152.45 | 109.611 | 29.969 |   27.341 |      93.588 |               17.122 |
| SO2        | umol/m2  | synthetic annual (9 months)             |    15 | E          | Bare rock or paved | land cover |           336 |       3.36 | 126.08  |  6.486 |    5.144 |      93.588 |               34.719 |
| SO2        | umol/m2  | synthetic annual (9 months)             |    16 | F          | Bare soil or sand  | land cover |           863 |       8.63 |  80.313 | 21.463 |   26.724 |      93.588 |              -14.184 |
| SO2        | umol/m2  | synthetic annual (9 months)             |    17 | G          | Water              | land cover |          2385 |      23.85 |  81.942 |  9.893 |   12.074 |      93.588 |              -12.444 |

## Ground data – daily (MPPCB)

| station_id   | station                      | zone        | date       | month   |   NO2 |   SO2 |   PM10 |   PM25 |     O3 |   CO_mg_m3 |   NH3 |    AQI | category     | status                     |
|:-------------|:-----------------------------|:------------|:-----------|:--------|------:|------:|-------:|-------:|-------:|-----------:|------:|-------:|:-------------|:---------------------------|
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-09-05 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-09-07 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-09-12 | Sep     |   7   |   2   |   54.6 |   19.3 |   1.18 |     nan    |   9.1 |  54.6  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-09-14 | Sep     |   7.4 |   2   |   57.6 |   26.4 |   1.5  |     nan    |  11.8 |  57.6  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-09-19 | Sep     |   4.5 |   2   |   50.7 |   18.9 |   1.1  |     nan    |   8.6 |  50.7  | GOOD         | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-09-21 | Sep     |   4.5 |   2   |   51.2 |   15.6 |   1    |     nan    |   9.5 |  51.2  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-09-26 | Sep     |   8.4 |   2   |   55.7 |   38.7 |   1.1  |     nan    |   9.1 |  64.01 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-09-28 | Sep     |   4.5 |   2   |   55.1 |   19   |   1.3  |     nan    |   7.3 |  55.1  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-02 | Feb     |   4.5 |   2   |   56.6 |   45.8 |   1.5  |     nan    |  12.3 |  76    | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-06 | Feb     |   4.5 |   2   |   64.7 |   21.6 |   1.6  |     nan    |  13.2 |  64.7  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-07 | Feb     |   4.5 |   2   |   60.7 |   29.8 |   1.9  |     nan    |  10.1 |  60.7  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-08 | Feb     |   4.5 |   2   |   57.2 |   33.3 |   1.7  |     nan    |  13.7 |  57.2  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-09 | Feb     |   4.5 |   2   |   48.2 |   33   |   1.8  |     nan    |  14.1 |  54.38 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-10 | Feb     |   4.5 |   2   |   47.7 |   23.4 |   1.8  |     nan    |  15.5 |  47.7  | GOOD         | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-12 | Feb     |   6.8 |   2   |   52.8 |   34.3 |   1.6  |     nan    |  16.4 |  56.57 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-13 | Feb     |   9.4 |   2   |   57.3 |   42.7 |   1.7  |     nan    |  16.8 |  70.76 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-14 | Feb     |   7.3 |   2   |   50.7 |   36.2 |   1.9  |     nan    |  17.8 |  59.78 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-15 | Feb     |   4.5 |   2   |   39.8 |   35.7 |   1.8  |     nan    |  15.5 |  58.94 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-16 | Feb     |   4.5 |   2   |   54.5 |   31.8 |   1.8  |     nan    |  13.7 |  54.5  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-17 | Feb     |   4.5 |   2   |   54.4 |   34.9 |   1.6  |     nan    |  13.2 |  57.59 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-19 | Feb     |   6.8 |   2   |   56.5 |   31.3 |   1.6  |     nan    |  11.8 |  56.5  | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-20 | Feb     |   4.5 |   2   |   52.2 |   43.1 |   1.6  |     nan    |  10.5 |  71.44 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-21 | Feb     |   6.2 |   2   |   45.3 |   25.2 | nan    |     nan    | nan   |  45.3  | GOOD         | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-22 | Feb     |   6.3 |   2   |   46.7 |   38.7 |   1.8  |     nan    |  12.7 |  64.01 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-23 | Feb     |   4.5 |   2   |   43.8 |   32.5 |   1.6  |     nan    |  10.9 |  53.53 | SATISFACTORY | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-24 | Feb     |   8.3 |   2   |   38   |   27.9 |   1.8  |     nan    |  13.7 |  46.31 | GOOD         | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-26 | Feb     |   4.5 |   2   |   45.7 |   27.9 |   1.9  |     nan    |  12.3 |  46.31 | GOOD         | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-27 | Feb     |   4.5 |   2   |   40.8 |   21.3 |   2    |     nan    |  11.8 |  40.8  | GOOD         | measured                   |
| S1           | Paryawaran Parisar, Bhopal   | Residential | 2018-02-28 | Feb     |   4.5 |   2   |   38.5 |   18.6 |   1.7  |     nan    |  13.2 |  38.5  | GOOD         | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-09-01 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-09-05 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-09-08 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-09-12 | Sep     |   9.2 |   7.2 |   81.8 |   40.1 |  16    |     nan    |  14.6 |  81.8  | SATISFACTORY | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-09-15 | Sep     |  17.6 |   4.8 |   79.6 |   23.1 |  17    |     nan    |  15.5 |  79.6  | SATISFACTORY | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-09-19 | Sep     |   7.3 |   4.9 |   81   |   43.4 |  23.2  |     nan    |  14.1 |  81    | SATISFACTORY | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-09-26 | Sep     |   8.2 |   5.2 |   82.9 |   41.3 |  13.7  |     nan    |  13.2 |  82.9  | SATISFACTORY | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-09-29 | Sep     |  11.3 |   8.1 |   99.8 |   48.6 |  17    |     nan    |  14.6 |  99.8  | SATISFACTORY | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-03 | Feb     |  16.7 |   2   |  115   |   29.2 |  32.3  |     nan    |  18.7 | 110.24 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-06 | Feb     |  19.5 |   2   |  125   |   38.9 |  29.6  |     nan    |  19   | 116.84 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-07 | Feb     |  17   |   2   |  138   |   33.7 |  26.5  |     nan    |  18.7 | 125.42 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-08 | Feb     |  12.4 |   7.7 |  168.8 |   48.2 |  26.7  |     nan    |  20   | 145.75 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-09 | Feb     |   4.5 |   2   |  171.1 |   67.8 |  30.4  |     nan    |  19.1 | 147.27 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-10 | Feb     |   4.5 |   2   |  183.2 |   58   |  32.2  |     nan    |  21.4 | 155.25 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-12 | Feb     |  16.4 |   9.3 |  185.4 |   72   |  35.6  |     nan    |  22.3 | 156.7  | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-13 | Feb     |  26.6 |  12.8 |  185.6 |   83.6 |  32.7  |     nan    |  23.2 | 178.07 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-14 | Feb     |  17.9 |   8.1 |  167.1 |   65.7 |  34.6  |     nan    |  19.6 | 144.63 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-15 | Feb     |  14.7 |   7.1 |  174.4 |   62.7 |  31.3  |     nan    |  18.7 | 149.44 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-16 | Feb     |  16.6 |   4.4 |  167.1 |   72.8 |  30.4  |     nan    |  18.2 | 144.63 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-17 | Feb     |  16.3 |   9.5 |  155   |   76.1 |  29.4  |     nan    |  16.4 | 152.49 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-19 | Feb     |  16.4 |   9.5 |  174.1 |   79.9 |  27.4  |     nan    |  17.8 | 165.45 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-20 | Feb     |  16.5 |  11.4 |  179.6 |   73.3 |  30.4  |     nan    |  16.4 | 152.88 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-21 | Feb     |  13   |   8.3 |  164.3 |   59.1 | nan    |     nan    | nan   | 142.78 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-22 | Feb     |  25.5 |  10.9 |  166.3 |   57.8 |  37.9  |     nan    |  15.9 | 144.1  | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-23 | Feb     |  19.7 |   6.8 |  169.4 |   64.7 |  39.5  |     nan    |  16.4 | 146.14 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-24 | Feb     |  18.7 |   3.4 |  105.6 |   59.2 |  35.4  |     nan    |  16.4 | 104.04 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-26 | Feb     |  19.7 |  10.8 |  148.7 |   59.8 |  32.3  |     nan    |  18.7 | 132.48 | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-27 | Feb     |  12.2 |   6.5 |  141.6 |   55.1 |  29.1  |     nan    |  16.4 | 127.8  | MODERATE     | measured                   |
| S2           | Civil Hospital, Bairagrah    | Commercial  | 2018-02-28 | Feb     |   8.9 |   6.8 |  142.7 |   50.8 |  27.4  |     nan    |  15.9 | 128.52 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-09-01 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-09-03 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-09-08 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-09-10 | Sep     |   8.7 |   3.2 |   87   |   43.6 |  21.9  |     nan    |  14.5 |  87    | SATISFACTORY | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-09-15 | Sep     |   9.7 |   2   |   81.5 |   31.8 |  21.2  |     nan    |  10.5 |  81.5  | SATISFACTORY | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-09-17 | Sep     |  13.2 |   5.3 |   94   |   34.8 |  20.6  |     nan    |  10.9 |  94    | SATISFACTORY | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-09-24 | Sep     |  10.6 |   2   |   80.9 |   43.6 |  19.6  |     nan    |  10.5 |  80.9  | SATISFACTORY | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-09-29 | Sep     |   6.7 |   3.7 |   95.8 |   47   |  21.5  |     nan    |  11.4 |  95.8  | SATISFACTORY | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-03 | Feb     |  18   |   2   |  148.4 |   68.9 |  44.4  |     nan    |  19.2 | 132.28 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-05 | Feb     |  12   |   2   |  145.9 |   76.3 |  38.5  |     nan    |  27.8 | 153.17 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-06 | Feb     |  20.6 |   2   |  116.1 |   68.1 |  40.1  |     nan    |  30.1 | 125.21 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-07 | Feb     |  27.9 |   2   |  136.8 |   54.3 |  40.2  |     nan    |  31.1 | 124.63 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-08 | Feb     |  12   |   2   |  137.5 |   51.5 |  42.1  |     nan    |  31.9 | 125.09 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-09 | Feb     |   4.5 |   2   |  139.1 |   54.2 |  31.3  |     nan    |  28.7 | 126.15 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-10 | Feb     |   4.5 |   2   |  162.4 |   61.4 |  32.3  |     nan    |  31.5 | 141.52 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-12 | Feb     |  10.6 |   8.2 |  140.1 |   54.3 |  31.3  |     nan    |  30.5 | 126.81 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-13 | Feb     |  22   |  12.1 |  160.6 |   66.7 |  29.4  |     nan    |  28.7 | 140.34 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-14 | Feb     |   9.8 |   2   |  138.9 |   67.1 |  25.5  |     nan    |  26   | 126.01 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-15 | Feb     |  14.7 |   2   |  154.5 |   47.3 |  19.9  |     nan    |  19.5 | 136.31 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-16 | Feb     |   9.8 |   3.5 |  153.7 |   51.5 |  20.6  |     nan    |  19.6 | 135.78 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-17 | Feb     |   9.5 |   2   |  136   |   51.6 |  21.2  |     nan    |  21   | 124.1  | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-19 | Feb     |  11.9 |   3.1 |  155.4 |   55.1 |  22.5  |     nan    |  18.2 | 136.9  | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-20 | Feb     |  10.2 |   5.1 |  148.2 |   58.4 |  20.6  |     nan    |  16.8 | 132.15 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-21 | Feb     |   9.4 |   2   |  138.8 |   50   | nan    |     nan    | nan   | 125.95 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-22 | Feb     |  10.9 |   2   |  110   |   45   |  21.9  |     nan    |  15   | 106.94 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-23 | Feb     |   7.9 |   5.1 |  119.4 |   42.5 |  15.9  |     nan    |  26.4 | 113.14 | MODERATE     | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-24 | Feb     |  11.7 |   2   |   79.7 |   49.2 |  23.2  |     nan    |  13.2 |  81.74 | SATISFACTORY | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-26 | Feb     |   8.6 |   2   |   95.9 |   43   |  24.8  |     nan    |  13.7 |  95.9  | SATISFACTORY | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-27 | Feb     |   9.3 |   4.4 |  136.7 |   51.7 |  26.1  |     nan    |  14.6 |  95.9  | SATISFACTORY | measured                   |
| S3           | CETP Govindpura, Bhopal      | Industrial  | 2018-02-28 | Feb     |   9.9 |   2   |  147   |   47.4 |  29.6  |     nan    |  13.7 | 124.56 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-09-04 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-09-07 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-09-11 | Sep     |   8.8 |   5.8 |   95.5 |   47   |  22.5  |     nan    |  13.2 |  95.5  | SATISFACTORY | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-09-14 | Sep     |   7.2 |   4.5 |   90.1 |   50   |  23.2  |     nan    |  12.3 |  90.1  | SATISFACTORY | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-09-18 | Sep     |  15.5 |   4.8 |   99.1 |   49.8 |  24.8  |     nan    |  13.2 |  99.1  | SATISFACTORY | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-09-21 | Sep     |  10   |   3.1 |   98.5 |   37.8 |  21.9  |     nan    |  11.8 |  98.5  | SATISFACTORY | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-09-25 | Sep     |  11.7 |   9.7 |  101.2 |   51.3 |  31.9  |     nan    |  11.4 | 101.13 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-09-28 | Sep     |   4.5 |   2   |  103.9 |   53.8 |   2.9  |     nan    |  10.5 | 102.91 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-02 | Feb     |  15.3 |   2   |  166.1 |   66.6 |  28    |     nan    |  25.5 | 143.97 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-06 | Feb     |  20.9 |   3.5 |  132.5 |   36   |  27.4  |     nan    |  26.6 | 121.79 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-07 | Feb     |  19.1 |   2   |  137.5 |   39.1 |  24.3  |     nan    |  25.1 | 125.09 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-08 | Feb     |  14.4 |  10.6 |  160.8 |   56.4 |  36.9  |     nan    |  26   | 140.47 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-09 | Feb     |   4.5 |   2   |  192.3 |   76.5 |  33.6  |     nan    |  24.6 | 121.79 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-10 | Feb     |   4.5 |   2   |  181.6 |   78.1 |  37.9  |     nan    |  26.9 | 159.31 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-12 | Feb     |  15.7 |   9.6 |  182.8 |   72.6 |  34.9  |     nan    |  28.7 | 154.99 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-13 | Feb     |  28.7 |  14.4 |  192.8 |   89.6 |  35.6  |     nan    |  30.5 | 198.53 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-14 | Feb     |  22.6 |  11.6 |  169.9 |   78   |  31.3  |     nan    |  29.6 | 158.97 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-15 | Feb     |  18.5 |   2   |  172.5 |   71.2 |  30.4  |     nan    |  27.4 | 148.19 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-16 | Feb     |  21.9 |   8.1 |  177.8 |   77.5 |  32    |     nan    |  27.8 | 157.27 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-17 | Feb     |  22.5 |  10.2 |  175.6 |   70.5 |  30    |     nan    |  26.4 | 150.24 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-19 | Feb     |  21.8 |   7.2 |  176.6 |   78.2 |  31.3  |     nan    |  25.5 | 159.65 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-20 | Feb     |  25.8 |   6.9 |  175.8 |   81.8 |  29.4  |     nan    |  22.8 | 171.93 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-21 | Feb     |  14.7 |   8.6 |  169   |   67.1 | nan    |     nan    | nan   | 145.88 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-22 | Feb     |  21.4 |  10.1 |  167.3 |   67.4 |  36    |     nan    |  19.6 | 144.76 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-23 | Feb     |  16.4 |   9   |  168.9 |   71.1 |  36.9  |     nan    |  16.8 | 145.81 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-24 | Feb     |  12.6 |   9.6 |  127.1 |   60.8 |  33.6  |     nan    |  17.8 | 118.23 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-26 | Feb     |  19.7 |   8.7 |  153.5 |   55.4 |  29.4  |     nan    |  15.5 | 135.65 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-27 | Feb     |  13.9 |   6.7 |  162.3 |   52.5 |  30.4  |     nan    |  14.1 | 141.46 | MODERATE     | measured                   |
| S4           | Kolar Thana, Kolar Road      | Residential | 2018-02-28 | Feb     |  14.5 |   6.2 |  163.6 |   50.3 |  32.3  |     nan    |  16.8 | 142.32 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-09-04 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-09-06 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-09-11 | Sep     |  13.2 |  10.2 |   87.8 |   38.4 |  19.6  |       0.84 |  21.9 |  87.8  | SATISFACTORY | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-09-13 | Sep     |  11.8 |   9.8 |  101.9 |   51.7 |  19.2  |       0.78 |  21.9 | 101.59 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-09-18 | Sep     |  14.4 |   5.1 |   90.8 |   42.4 |  19.9  |       0.75 |  20.5 |  90.8  | SATISFACTORY | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-09-20 | Sep     |  10.2 |   9.1 |   89.9 |   44.4 |  22.2  |       0.63 |  19.6 |  89.9  | SATISFACTORY | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-09-25 | Sep     |  10.4 |   7.9 |   89.4 |   47.4 |  22.2  |       0.69 |  19.6 |  89.4  | SATISFACTORY | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-09-27 | Sep     |  12.4 |   9.4 |   97.3 |   41.4 |  21.9  |       0.89 |  19.8 |  97.3  | SATISFACTORY | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-01 | Feb     |  17.1 |   2   |  163.8 |   70.1 |  38.5  |       0.98 |  26   | 142.45 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-06 | Feb     |  21.6 |   3.9 |  153.8 |   32.6 |  37.9  |       0.76 |  27.8 | 135.85 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-07 | Feb     |  22.8 |   3.7 |  142.6 |   61.7 |  39.8  |       0.89 |  29.6 | 128.46 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-08 | Feb     |  16.4 |  11.5 |  176.4 |   60.8 |  38.5  |       0.51 |  27.8 | 150.76 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-09 | Feb     |   4.5 |   2   |  193.9 |   61.7 |  33.6  |       0.76 |  28.3 | 162.31 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-10 | Feb     |   4.5 |   2   |  188.9 |   74.5 |  38.2  |       0.99 |  28.7 | 159.01 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-12 | Feb     |  14.9 |   9.3 |  180.2 |   80.4 |  39.5  |       0.91 |  31.5 | 167.15 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-13 | Feb     |  29.9 |  14.8 |  201   |   93.6 |  42.6  |       0.76 |  31.9 | 209.87 | POOR         | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-14 | Feb     |  16.7 |   9.7 |  165.2 |   77.6 |  42.5  |       0.95 |  30.5 | 157.61 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-15 | Feb     |  20.9 |  14.3 |  178.9 |   81.6 |  34.6  |       0.93 |  28.7 | 171.25 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-16 | Feb     |  25.1 |   7.1 |  180.9 |   86.8 |  35.6  |       0.72 |  28.7 | 188.98 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-17 | Feb     |  22.8 |  12.3 |  173.4 |   81.9 |  36.9  |       0.69 |  30.1 | 172.27 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-19 | Feb     |  27.1 |   5.7 |  181.1 |   81.9 |  30.4  |       0.7  |  30.4 | 172.27 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-20 | Feb     |  19.1 |   9.8 |  185.9 |   82.8 |  29.4  |       0.93 |  24.6 | 175.34 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-21 | Feb     |  19.6 |  10   |  166.6 |   67.7 | nan    |     nan    | nan   | 144.3  | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-22 | Feb     |  24.9 |  10.1 |  161.9 |   78.9 |  36.9  |       0.86 |  24.5 | 162.04 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-23 | Feb     |  22.3 |  11.3 |  188.2 |   78.5 |  33.6  |       0.6  |  27.4 | 160.68 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-24 | Feb     |  15   |   7.7 |  107.5 |   58.1 |  36.9  |       0.76 |  21.9 | 105.29 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-26 | Feb     |  17.9 |  10.3 |  168.5 |   60.8 |  37.9  |       0.9  |  27.4 | 145.55 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-27 | Feb     |  15.4 |  10.9 |  174.8 |   70.1 |  39.2  |       0.53 |  28.3 | 149.71 | MODERATE     | measured                   |
| S5           | Mrignayani, Hamidia Road     | Commercial  | 2018-02-28 | Feb     |  12.3 |   5.8 |  160.4 |   67.3 |  37.9  |       0.6  |  28.7 | 140.2  | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-09-04 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S6           | University, Hoshangabad Road | Commercial  | 2018-09-07 | Sep     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | nan    | nan          | no sample (rain)           |
| S6           | University, Hoshangabad Road | Commercial  | 2018-09-11 | Sep     |   8.1 |   4.6 |   86.4 |   22.8 |  20.6  |     nan    |  14   |  86.4  | SATISFACTORY | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-09-14 | Sep     |   7.8 |   5.2 |   90.3 |   31.8 |  19.6  |     nan    |  13.7 |  90.3  | SATISFACTORY | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-09-18 | Sep     |   7.6 |   3.4 |   80.5 |   38.6 |  29.2  |     nan    |  14.6 |  80.5  | SATISFACTORY | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-09-21 | Sep     |   4.5 |   2   |   79.6 |   38.4 |  18.3  |     nan    |  12.3 |  79.6  | SATISFACTORY | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-09-25 | Sep     |  11   |   9.1 |   87   |   48.9 |  19.6  |     nan    |  13.7 |  87    | SATISFACTORY | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-09-28 | Sep     |   4.5 |   2   |   90.1 |   47.3 |  21.5  |     nan    |  14   |  90.1  | SATISFACTORY | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-02 | Feb     |   4.5 |   2   |  122.4 |   52.8 |  29.9  |     nan    |  14.1 | 115.12 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-06 | Feb     |  12.7 |   2   |  125   |   39.3 |  29.8  |     nan    |  22.3 | 116.84 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-07 | Feb     |  13.8 |   2   |  138   |   33.7 |  29.6  |     nan    |  26.3 | 125.42 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-08 | Feb     |   4.5 |   2   |  148.9 |   41.2 |  33.7  |     nan    |  24.2 | 132.61 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-09 | Feb     |   4.5 |   2   |  148.5 |   53.7 |  30.4  |     nan    |  25.5 | 132.35 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-10 | Feb     |   4.5 |   2   |  151.3 |   47.4 |  30    |     nan    |  26   | 134.2  | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-12 | Feb     |   9.9 |   2   |  144.3 |   50.5 |  29.5  |     nan    |  27.8 | 129.58 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-13 | Feb     |  19.5 |  10.4 |  178.4 |   78.1 |  34.6  |     nan    |  28.3 | 159.31 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-14 | Feb     |   9.4 |   7.7 |  146.6 |   54.8 |  33.6  |     nan    |  28.7 | 131.1  | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-15 | Feb     |  11.5 |   8.4 |  138.7 |   53.3 |  32.7  |     nan    |  27.4 | 125.88 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-16 | Feb     |  18   |   4   |  156   |   60.5 |  34.6  |     nan    |  27.8 | 137.3  | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-17 | Feb     |  13.3 |   7.5 |  160.7 |   57.8 |  38.5  |     nan    |  26.4 | 140.4  | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-19 | Feb     |  11.4 |   8.7 |  153.8 |   60.3 |  33.6  |     nan    |  25.5 | 135.85 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-20 | Feb     |  13.7 |   8.3 |  145.6 |   63.1 |  32.7  |     nan    |  21.9 | 130.44 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-21 | Feb     |  13.4 |   7.2 |  145.3 |   57.1 | nan    |     nan    | nan   | 130.24 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-22 | Feb     |  17.5 |   6.6 |  153.5 |   60.9 |  29.6  |     nan    |  18.2 | 135.65 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-23 | Feb     | nan   | nan   |  nan   |  nan   | nan    |     nan    | nan   | 125.62 | MODERATE     | incomplete row (check PDF) |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-24 | Feb     |  11.6 |   6.4 |  106.3 |   47.5 |  36.9  |     nan    |  21.9 | 104.5  | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-26 | Feb     |  12.3 |   7.1 |  137.9 |   46.8 |  37.9  |     nan    |  24.2 | 125.35 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-27 | Feb     |  10.2 |   4.6 |  133.5 |   47.4 |  38.9  |     nan    |  25.5 | 122.45 | MODERATE     | measured                   |
| S6           | University, Hoshangabad Road | Commercial  | 2018-02-28 | Feb     |   9.2 |   6   |  151   |   43.7 |  29.4  |     nan    |  24.6 | 134    | MODERATE     | measured                   |
