# Chapter II – The Study Area (Bhopal Municipal Corporation)

Thesis: *A Geospatial Analysis of Urban Morphology in Bhopal City, India*

Progress and sources are tracked in the **Chapter 2 Map Tracker** sheet
(https://claude.ai/artifact/91Z4vTckCH7yArz68K4pVG). Layer numbers in the
scripts match that sheet.

## Files

| File | What it is |
|---|---|
| `GEE_StudyArea_Background_Layers.js` | Original script from the 21 Sep 2026 session. It was committed locally there but never pushed; recovered unchanged from that session's transcript. Kept for the record. |
| `GEE_Ch2_StudyArea_Layers_v2.js` | Revised script. **Use this one.** Syntax-checked, but not yet run in the GEE Code Editor. |

Both scripts load the boundary from
`projects/seraphic-plexus-492407-m0/assets/Reproject`. Before using any output,
confirm that this asset is the BMC municipal limit. The script prints the
feature count and area (km²), so you can check them against the official BMC area.

## Review of the original script

### Errors

1. **Drainage too coarse.** `WWF/HydroSHEDS/15ACC` is 15 arc-second (~460 m)
   data. A 200-cell threshold therefore means roughly 40 km² of upstream area,
   so at city scale only a few blocky channels appear. Vectorising at
   `scale: 90` did not match the data's real resolution. `geometryType:
   'polygon'` also produces pixel-block polygons, not stream lines. `15DIR` was
   loaded but never used.
   → v2 uses **MERIT Hydro `upa`** (~90 m, upstream area in km²) and adds lakes
   from **JRC Global Surface Water**. Proper stream lines and Strahler order
   come from QGIS/SAGA run on the exported DEM.
2. **Slope classes mixed up units.** `ee.Terrain.slope` returns degrees, but the
   breaks 0–3–8–15 are percent-style classes. Pixels with slope exactly 0° were
   left as class 0, outside the legend.
   → v2 converts slope to percent and uses FAO (2006) classes (merged), with
   flat ground included in class 1.
3. **Soil depth was mislabelled.** Band `b0` of OpenLandMap texture is the
   surface (0 cm) layer, not "0–20 cm".
4. **Edge effects.** The DEM was clipped *before* slope and hillshade were
   computed, so boundary pixels had missing neighbours.
   → v2 computes terrain on the full DEM and clips afterwards.
5. **No export CRS.** Exports would have come out in geographic coordinates
   (EPSG:4326). → v2 exports everything in **EPSG:32643 (UTM 43N)**.
6. The geology note said "GSI toposheet". Toposheets are published by the
   Survey of India; GSI publishes geology maps (Bhukosh, District Resource Map).

### Scientific framing

- **MODIS LST was labelled "Climate".** LST is land surface temperature, not
  air temperature, so it cannot stand in for the temperature panel of the
  climate dashboard. v2 drops it. Use ERA5-Land air temperature here, and keep
  LST for the LST/UHI chapter.
- **Humidity was missing.** v2 derives RH from ERA5-Land temperature and
  dewpoint using the Magnus formula (Alduchov & Eskridge, 1996). Because it
  uses monthly means, the RH values are approximate; say so in the text.
- **Climate period.** 2010–2022 has been replaced by the WMO standard normal
  period, **1991–2020**. v2 also exports a monthly table (temperature, RH,
  rainfall from CHIRPS and ERA5-Land) as CSV for the dashboard figure. Build
  that figure from the CSV, and compare it against IMD station normals for
  Bhopal (Bairagarh).
- **WorldPop is a modelled grid.** Present it as supporting context only.
  Ward-level maps must come from the Census 2011 PCA.
- The rainfall map stretch is now 900–1300 mm (previously 800–1600). This is
  only a display range: adjust it after looking at the actual values.

### Added in v2 (from the Chapter 2 tracker)

Relief zones, aspect classes, DSM (Copernicus GLO-30), DTM (FABDEM, community
catalog), DSM−DTM height, NDVI (Sentinel-2, Oct–Nov) and WorldCover tree cover.

The relief class breaks (`RELIEF_BREAKS`) are placeholders. Set them after
reading the printed elevation statistics.

### Still outside GEE

Ward/zone map, geomorphology (NRSC Bhuvan), geology (GSI Bhukosh), contour
lines and curvature (QGIS/SAGA from the exported DEM), transport (OSM), and
Census demography. See the tracker for sources.

## New reference to add to the tracker

FAO. (2006). *Guidelines for soil description* (4th ed.). Food and Agriculture
Organization of the United Nations, Rome. (Used for the slope classes.)
