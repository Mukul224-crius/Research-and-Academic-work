// =====================================================================
// Bhopal: air quality by Local Climate Zone, nominal year 2018
// Google Earth Engine Code Editor script (JavaScript)
//
// What it does
//   1. Loads the global LCZ map (Demuzere et al., 2022; nominal year 2018),
//      band LCZ_Filter, and clips it to your Bhopal boundary.
//   2. Builds 2018 period means of:
//        - Sentinel-5P TROPOMI tropospheric NO2   (OFFL L3, from 28 Jun 2018)
//        - Sentinel-5P TROPOMI CO total column    (OFFL L3, from 28 Jun 2018)
//        - Sentinel-5P TROPOMI UV aerosol index   (OFFL L3, from 4 Jul 2018)
//        - MODIS MAIAC AOD at 550 nm, 1 km        (NASA, full year 2018)
//   3. Computes mean, SD, median and pixel count of every pollutant
//      inside every LCZ class (grouped reducer at the LCZ 100 m grid).
//   4. Exports the tables (CSV) and the rasters (GeoTIFF) to Google Drive
//      for the final maps in QGIS.
//
// IMPORTANT
//   - Sentinel-5P does NOT exist before 28 June 2018. "2018" for TROPOMI
//     therefore means Jul-Dec 2018 only. MAIAC AOD covers all of 2018.
//   - TROPOMI's real footprint in 2018 was about 3.5 x 7 km. The GEE L3
//     grid (~1.1 km) is a resampled grid, not finer detail.
//   - This script has NOT been run by Claude (no Earth Engine access in
//     that environment). Run it, read the console, and check every number.
// =====================================================================

// ---------- 0. SETTINGS: change these ----------
// Upload your Bhopal study boundary (the same one used in the LCZ paper)
// as an Earth Engine table asset and paste its path here.
var boundary = ee.FeatureCollection('users/YOUR_USERNAME/Bhopal_boundary');
var aoi = boundary.geometry();

var YEAR_START = '2018-01-01';
var YEAR_END   = '2019-01-01';   // end date is exclusive
var CRS        = 'EPSG:32643';   // WGS 84 / UTM 43N, as in the LCZ paper
var LCZ_SCALE  = 100;            // native LCZ grid
var DRIVE_FOLDER = 'Bhopal_LCZ_AQ_2018';

// Seasons used in the chapter (TROPOMI only has Jul-Dec 2018)
var SEASONS = {
  'Monsoon_JAS':     ['2018-07-01', '2018-10-01'],
  'PostMonsoon_ON':  ['2018-10-01', '2018-12-01'],
  'EarlyWinter_D':   ['2018-12-01', '2019-01-01'],
  'TROPOMI_JulDec':  ['2018-06-28', '2019-01-01']
};

// ---------- 1. LCZ 2018 ----------
var lcz = ee.ImageCollection('RUB/RUBCLIM/LCZ/global_lcz_map/latest')
  .mosaic()
  .select('LCZ_Filter')
  .clip(aoi)
  .rename('LCZ');

// Standard LCZ colours (1-17) for display only
var lczPalette = ['8c0000','d10000','ff0000','bf4d00','ff6600','ff9955',
  'faee05','bcbcbc','ffccaa','555555','006a00','00aa00','648525',
  'b9db79','000000','fbf7ae','6a6aff'];
Map.centerObject(aoi, 11);
Map.addLayer(lcz, {min: 1, max: 17, palette: lczPalette}, 'LCZ 2018');

// Pixel count per LCZ class inside the boundary: compare with Table 1 of
// the LCZ paper (13 classes, 45,442 pixels after reprojection to 95.16 m;
// counts here are at the native 100 m grid, so they will differ slightly).
var lczCounts = lcz.reduceRegion({
  reducer: ee.Reducer.frequencyHistogram(),
  geometry: aoi, scale: LCZ_SCALE, crs: CRS, maxPixels: 1e10
});
print('LCZ pixel counts (native 100 m):', lczCounts);

// ---------- 2. Pollutant layers ----------
function s5pMean(collectionId, band, start, end) {
  return ee.ImageCollection(collectionId)
    .filterDate(start, end)
    .filterBounds(aoi)
    .select(band)
    .mean()
    .clip(aoi);
}
function s5pCount(collectionId, band, start, end) {
  // number of valid daily observations per pixel (coverage check)
  return ee.ImageCollection(collectionId)
    .filterDate(start, end)
    .filterBounds(aoi)
    .select(band)
    .count()
    .clip(aoi);
}

var NO2_ID = 'COPERNICUS/S5P/OFFL/L3_NO2';
var NO2_B  = 'tropospheric_NO2_column_number_density';   // mol/m2
var CO_ID  = 'COPERNICUS/S5P/OFFL/L3_CO';
var CO_B   = 'CO_column_number_density';                 // mol/m2
var AI_ID  = 'COPERNICUS/S5P/OFFL/L3_AER_AI';
var AI_B   = 'absorbing_aerosol_index';                  // unitless

// Convert mol/m2 to micromol/m2 so the numbers are readable
var no2 = s5pMean(NO2_ID, NO2_B, SEASONS.TROPOMI_JulDec[0], SEASONS.TROPOMI_JulDec[1])
  .multiply(1e6).rename('NO2_umol_m2');
var co  = s5pMean(CO_ID, CO_B, SEASONS.TROPOMI_JulDec[0], SEASONS.TROPOMI_JulDec[1])
  .multiply(1e3).rename('CO_mmol_m2');
var aai = s5pMean(AI_ID, AI_B, SEASONS.TROPOMI_JulDec[0], SEASONS.TROPOMI_JulDec[1])
  .rename('UVAI');

// MAIAC AOD 550 nm, 1 km, full year 2018. Scale factor 0.001.
// Keep only best-quality retrievals: check the AOD_QA bit definitions on
// the catalog page and add a mask here before final use.
var aod = ee.ImageCollection('MODIS/061/MCD19A2_GRANULES')
  .filterDate(YEAR_START, YEAR_END)
  .filterBounds(aoi)
  .select('Optical_Depth_055')
  .mean()
  .multiply(0.001)
  .clip(aoi)
  .rename('AOD550');

var no2N = s5pCount(NO2_ID, NO2_B, SEASONS.TROPOMI_JulDec[0], SEASONS.TROPOMI_JulDec[1]).rename('NO2_nobs');
print('NO2 valid observations per pixel (min/max):',
  no2N.reduceRegion({reducer: ee.Reducer.minMax(), geometry: aoi, scale: 1113.2, maxPixels: 1e10}));

Map.addLayer(no2, {min: 20, max: 120, palette: ['000080','0000ff','00ffff','ffff00','ff0000']}, 'NO2 Jul-Dec 2018 (umol/m2)');
Map.addLayer(aod, {min: 0.2, max: 1.0, palette: ['ffffcc','fd8d3c','bd0026']}, 'AOD550 2018');

// ---------- 3. Zonal statistics by LCZ ----------
// The pollutant value of the overlapping coarse pixel is assigned to every
// 100 m LCZ pixel, so each class mean is an area-weighted mean.
function statsByLCZ(img, label) {
  var reducer = ee.Reducer.mean()
    .combine({reducer2: ee.Reducer.stdDev(), sharedInputs: true})
    .combine({reducer2: ee.Reducer.median(), sharedInputs: true})
    .combine({reducer2: ee.Reducer.count(), sharedInputs: true})
    .group({groupField: 1, groupName: 'LCZ'});
  var res = img.addBands(lcz).reduceRegion({
    reducer: reducer, geometry: aoi, scale: LCZ_SCALE, crs: CRS, maxPixels: 1e10
  });
  var rows = ee.List(res.get('groups')).map(function (g) {
    g = ee.Dictionary(g);
    return ee.Feature(null, g.set('variable', label));
  });
  return ee.FeatureCollection(rows);
}

var table = statsByLCZ(no2, 'NO2_umol_m2_JulDec2018')
  .merge(statsByLCZ(co,  'CO_mmol_m2_JulDec2018'))
  .merge(statsByLCZ(aai, 'UVAI_JulDec2018'))
  .merge(statsByLCZ(aod, 'AOD550_2018'));

// Seasonal NO2 and AOD by LCZ (same months for both)
Object.keys(SEASONS).forEach(function (k) {
  if (k === 'TROPOMI_JulDec') return;
  var s = SEASONS[k];
  var n = s5pMean(NO2_ID, NO2_B, s[0], s[1]).multiply(1e6).rename('NO2');
  var a = ee.ImageCollection('MODIS/061/MCD19A2_GRANULES')
    .filterDate(s[0], s[1]).filterBounds(aoi)
    .select('Optical_Depth_055').mean().multiply(0.001).clip(aoi).rename('AOD');
  table = table.merge(statsByLCZ(n, 'NO2_umol_m2_' + k))
               .merge(statsByLCZ(a, 'AOD550_' + k));
});
print('Per-LCZ statistics (first rows):', table.limit(20));

// ---------- 4. Exports ----------
Export.table.toDrive({
  collection: table,
  description: 'Bhopal_LCZ_AQ_stats_2018',
  folder: DRIVE_FOLDER,
  fileFormat: 'CSV'
});

function exportImg(img, name, scale) {
  Export.image.toDrive({
    image: img.toFloat(), description: name, folder: DRIVE_FOLDER,
    region: aoi, scale: scale, crs: CRS, maxPixels: 1e10
  });
}
exportImg(lcz.toByte(), 'Bhopal_LCZ_2018_100m', LCZ_SCALE);
// Pollutants exported at their own grid (not upsampled to 100 m), so the
// maps show the true coarseness of the data.
exportImg(no2, 'Bhopal_NO2_JulDec2018', 1113.2);
exportImg(no2N, 'Bhopal_NO2_nobs_JulDec2018', 1113.2);
exportImg(co,  'Bhopal_CO_JulDec2018', 1113.2);
exportImg(aai, 'Bhopal_UVAI_JulDec2018', 1113.2);
exportImg(aod, 'Bhopal_AOD550_2018', 1000);
