# ECRS-2026 rejection (eesp-4695472): what went wrong and how the journal version fixes it

## Q1. Density classes with an upper bound of 1734 (Sect. 2.3.2)

**Diagnosis.** 1734.70 is the **KDE maximum** in Table 2. The density classes were cut on the
KDE surface, but Eq. 5 defines density as the **% of a cell that is built-up** (0–100). The
classes therefore mixed two different variables. The revised PDF made this worse by replacing the
intervals with placeholders ("[specify the actual classification method]").

**Fix.** Density classes are now built **only** on Eq. 5 built-up density (%), with stated
fixed intervals: very low <10, low 10–<25, medium 25–<50, high ≥50 % (`--breaks`; to be
confirmed by the authors). The KDE is reported separately, in physical units (buildings/km²),
and is never used for class breaks. The 42.3 / 31.7 / 15.6 / 10.4 % shares are recomputed from
`density_class_table.csv`. → `python/descriptive_stats_and_kde.py`

## Q2. WSF raster means differ between the supplement and the text, and the mean falls while built-up area rises

**Diagnosis (arithmetic check, 7 Dec 2026).** For a 0/255 raster, mean = 255 × built fraction.
Working backwards from the paper's own numbers:

| Year | Built-up area (km²) | Reported mean | Extent implied by the mean |
|---|---|---|---|
| 2015 | 82.46 | 36.91 | 255 × 82.46 / 36.91 = **569.7 km²** |
| 2019 | 89.82 | 29.73 | 255 × 89.82 / 29.73 = **770.4 km²** |

So the two means were computed over **different extents, and neither is the BMC boundary**
(stated as 413.5–463 km²). The drop in the mean is an artefact of the extent and NoData
handling, not a real change. This matches the "valid pixels 100 % vs 54.1 %" in Fig. 4. It is
an inference from the reported numbers and must be confirmed by recomputing on the boundary.

**Fix.** The mean and SD of the 0/255 class codes are dropped completely. They describe the
coding, not urban form (CLAUDE.md lesson). The paper reports built-up **area (km²)** and **built-up
fraction (%)** for both years over the **same** boundary, plus gross new, loss and net change
separately. → `gee/1_boundary_grid_buildings_kde.js` (boundary totals) and `numbers_ledger.json`

## Q3. KDE SD 341.45 or 342.45?

**Diagnosis.** One of them is a typo. It cannot be decided from the PDF, and the old KDE was in
"native GIS units" that cannot be reproduced.

**Fix.** The KDE is recomputed by script (quartic kernel, h = 1000 m, 100 m grid), in buildings/km²,
with the kernel integral checked to equal 1. A bandwidth sensitivity table (500–2000 m) answers
the "bandwidth fixed a priori" limitation. Every reported value comes from one file.

## Wider issue: "mathematical, statistical and graphical inconsistencies"

| Problem | Fix in the journal version |
|---|---|
| Numbers typed by hand into text, tables and figures | All numbers come from `outputs/stats/numbers_ledger.json` and ML/accuracy outputs. The manuscript quotes only these. |
| Fig. 4 infographic (violins 40–100 against a 0–255 range, "Valid pixels 2024", typo) | Removed. Figures are rebuilt with matplotlib from the output CSVs. |
| "Expansion" used for net change | Report gross new built-up, loss and net change separately. |
| Accuracy never assessed | Blind stratified reference sample and Olofsson error matrix (`gee/3_accuracy_points.js`, `python/accuracy_assessment.py`). |
| Reference numbering off by 1–2 | Rebuild the reference list. |
| Placeholders, typos, "Kernel KDE", "aerial", locality names | Full language edit. One fixed term list: *built-up area*, *built-up density*, *KDE intensity*, *new built-up*, *loss*. |
| Claimed revisions not visible in the manuscript | The response letter cites exact line numbers in the new manuscript for every change. |

## Note for the new submission

This is a rejected proceedings paper, so submitting an extended version to a journal is
permitted. The cover letter should still mention the earlier ECRS submission if the journal asks
about prior submissions. The journal version differs substantially: it adds ML, an accuracy
assessment and the recomputed statistics.
