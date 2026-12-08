# Before submitting (v2 manuscript): APC waiver requires submission by 31 Dec 2026

File: `manuscript_v2/out/Manuscript_Bhopal_UrbanFabric_GeodataAI.docx`. It has 17 pages now and will have about 18 with Fig. 1.

## You must do
1. **Fig. 1 (QGIS location map):** (a) India with MP highlighted, (b) MP with Bhopal district, (c) the BMC boundary over a basemap with major roads and the Upper Lake. Add a scale bar, north arrow and graticule, and export at 300 dpi or more. Replace the boxed placeholder on page 3.
2. **Check the locality windows in Fig. 5.** They are 800 m squares centred at approximate coordinates (see `LOCALITIES` in `python/make_figures_v2.py`): New Market 77.4010, 23.2335; MACT Square 77.4060, 23.2170; Arera Colony 77.4300, 23.2150; Saket Nagar 77.4530, 23.2120; BHEL 77.4650, 23.2420. If a box is in the wrong place, give the correct coordinates and the figure and Table 6 will be regenerated.
3. **Corresponding author and e-mail:** the old paper put the asterisk on Mukul but gave Bikash's e-mail, spelled two different ways ("ressch." and "resch."). Fix the author block.
4. **Table 1, last row:** add the source and date of the BMC boundary.
5. **Data Availability:** add the repository or Zenodo link.
6. **Author Contributions and the AI statement:** confirm or edit them.

## Please check
- References marked [VERIFY]: the GHSL dataset DOI (ref. 8), the page range of Singh et al. 2024 (the old paper had "3061–30722"), and the volume of Kumar & Vyas 2025.
- **Built-up area differs from the old paper.** The old paper gave WSF 2015 = 82.46 km². Its mean values imply it was computed over about 570 km², not the 411 km² boundary (see `REVIEWER_ISSUES_AND_FIXES.md`). The new value over the exact 411 km² boundary is 140.10 km². WSF 2019 is 82.15 km², close to the old figure.
- **Building count:** 479,947 (Open Buildings v3, confidence ≥ 0.65), reproducible from the script. The old paper's 138,745 and the UMAP package's 143,864 cannot be reproduced.
- The layout follows the old paper's style, but without the MDPI logo, because this is an Elsevier journal. Elsevier accepts any clear format at first submission.

## Rebuild after edits
```
python python/make_figures_v2.py
node manuscript_v2/build.js
```
