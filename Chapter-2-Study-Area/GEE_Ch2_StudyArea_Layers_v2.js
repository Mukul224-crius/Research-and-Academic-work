/*
  ================================================================
  CHAPTER II - THE STUDY AREA: BHOPAL MUNICIPAL CORPORATION (BMC)
  Thesis: A Geospatial Analysis of Urban Morphology in Bhopal City, India
  ----------------------------------------------------------------
  Version 2. Revised from GEE_StudyArea_Background_Layers.js
  (see README.md in this folder for what was changed and why).

  Layer numbers follow the "Chapter 2 Map Tracker" sheet.

  Made here (GEE):  1 boundary, 6 relief, 7 DEM, 8 DTM, 9 DSM,
                    11 hillshade, 12 slope, 13 aspect, 15 soil (support),
                    16 vegetation, 17 drainage (raster + lakes),
                    19 climate (monthly normals table + rainfall map),
                    20b population grid (support only)
  NOT made here:    2 wards/zones, 4 geomorphology, 5 geology,
                    10 contour lines, 14 curvature, 18 transport,
                    20 census demography -> QGIS / Indian sources.

  Untested in the Code Editor at the time of writing: run it once and
  check the Console for errors before exporting.
  ================================================================
*/

// ---------------------------------------------------------------
// 0. SETTINGS
// ---------------------------------------------------------------
// Confirm this asset is the BMC municipal limit (not another polygon).
var BMC = ee.FeatureCollection('projects/seraphic-plexus-492407-m0/assets/Reproject');
var aoi = BMC.geometry();

var EXPORT_CRS = 'EPSG:32643';          // WGS 84 / UTM zone 43N (Bhopal ~77.4 E)
var FOLDER     = 'Bhopal_Ch2_Layers';   // Google Drive folder for exports

// Climate normal period (WMO standard normal 1991-2020)
var CLIM_START = '1991-01-01';
var CLIM_END   = '2021-01-01';          // end date is exclusive
var CLIM_YEARS = 30;

Map.centerObject(BMC, 11);

function exportImg(img, name, scale) {
  Export.image.toDrive({
    image: img, description: name, folder: FOLDER,
    region: aoi, scale: scale, crs: EXPORT_CRS, maxPixels: 1e10
  });
}

// ---------------------------------------------------------------
// 1. STUDY AREA BOUNDARY
// ---------------------------------------------------------------
var outline = ee.Image().byte().paint({featureCollection: BMC, color: 1, width: 2});
Map.addLayer(outline, {palette: ['000000']}, '1. BMC boundary');
print('Features in boundary asset:', BMC.size());
print('BMC area (km2):', aoi.area(10).divide(1e6));
// Location inset (India / MP / district): use the Survey of India boundary
// in QGIS, not FAO GAUL.

// ---------------------------------------------------------------
// 7. DEM (SRTM 1 arc-second, ~30 m)
// Terrain derivatives are computed on the unclipped DEM and clipped
// afterwards, so pixels on the boundary have proper neighbours.
// ---------------------------------------------------------------
var dem = ee.Image('USGS/SRTMGL1_003').select('elevation');
var demAoi = dem.clip(aoi);

var demStats = demAoi.reduceRegion({
  reducer: ee.Reducer.minMax()
    .combine(ee.Reducer.mean(), '', true)
    .combine(ee.Reducer.percentile([2, 98]), '', true),
  geometry: aoi, scale: 30, maxPixels: 1e10
});
print('Elevation statistics within BMC (m):', demStats);

var demPalette = ['006837', '78c679', 'ffffbf', 'd9a066', '8c510a', 'f5f5f5'];
demStats.evaluate(function (s) {
  // stretch to the 2nd-98th percentile actually found inside BMC
  Map.addLayer(demAoi, {min: s.elevation_p2, max: s.elevation_p98, palette: demPalette},
    '7. DEM - elevation (m)');
});

// ---------------------------------------------------------------
// 6. RELIEF ZONES (elevation classes)
// EDIT the breaks after reading the printed min/max above.
// ---------------------------------------------------------------
var RELIEF_BREAKS = [460, 500, 540, 580];   // placeholder breaks in metres
var relief = ee.Image(1);
RELIEF_BREAKS.forEach(function (b, i) {
  relief = relief.where(demAoi.gt(b), i + 2);
});
relief = relief.updateMask(demAoi.mask()).rename('relief_class').toByte();
Map.addLayer(relief, {min: 1, max: RELIEF_BREAKS.length + 1,
  palette: ['1a9850', '91cf60', 'fee08b', 'fc8d59', 'd73027']}, '6. Relief zones', false);

// ---------------------------------------------------------------
// 11. HILLSHADE
// ---------------------------------------------------------------
var hillshade = ee.Terrain.hillshade(dem, 315, 45).clip(aoi);   // azimuth 315, sun elevation 45
Map.addLayer(hillshade, {min: 0, max: 255}, '11. Hillshade (az 315, alt 45)', false);

// ---------------------------------------------------------------
// 12. SLOPE
// ee.Terrain.slope returns DEGREES. The classes below are in PERCENT,
// merged from FAO (2006) Guidelines for Soil Description.
// ---------------------------------------------------------------
var slopeDeg = ee.Terrain.slope(dem).clip(aoi).rename('slope_deg');
var slopePct = slopeDeg.multiply(Math.PI / 180).tan().multiply(100).rename('slope_pct');

var slopeCls = ee.Image(0)
  .where(slopePct.lt(2), 1)                          // level to very gently sloping (0-2 %)
  .where(slopePct.gte(2).and(slopePct.lt(5)), 2)     // gently sloping (2-5 %)
  .where(slopePct.gte(5).and(slopePct.lt(10)), 3)    // sloping (5-10 %)
  .where(slopePct.gte(10).and(slopePct.lt(15)), 4)   // strongly sloping (10-15 %)
  .where(slopePct.gte(15).and(slopePct.lt(30)), 5)   // moderately steep (15-30 %)
  .where(slopePct.gte(30), 6)                        // steep (>= 30 %)
  .updateMask(slopePct.mask()).rename('slope_class').toByte();

Map.addLayer(slopeDeg, {min: 0, max: 15, palette: ['ffffcc', 'a1dab4', '41b6c4', '2c7fb8', '253494']},
  '12. Slope (degrees)', false);
Map.addLayer(slopeCls, {min: 1, max: 6,
  palette: ['1a9850', '91cf60', 'd9ef8b', 'fee08b', 'fc8d59', 'd73027']}, '12b. Slope classes (%)', false);

// ---------------------------------------------------------------
// 13. ASPECT (8 directions + flat)
// 0 = flat (slope < 1 deg), 1 N, 2 NE, 3 E, 4 SE, 5 S, 6 SW, 7 W, 8 NW
// ---------------------------------------------------------------
var aspect = ee.Terrain.aspect(dem).clip(aoi);
var aspectCls = aspect.add(22.5).mod(360).divide(45).floor().add(1)
  .where(slopeDeg.lt(1), 0)
  .rename('aspect_class').toByte();
Map.addLayer(aspectCls, {min: 0, max: 8, palette: ['bdbdbd', 'e41a1c', 'ff7f00', 'ffff33',
  '4daf4a', '377eb8', '984ea3', 'a65628', 'f781bf']}, '13. Aspect classes', false);

// ---------------------------------------------------------------
// 9. DSM - Copernicus GLO-30 (a surface model: includes buildings/trees)
// 8. DTM - FABDEM (community catalog; GLO-30 with buildings & forests removed)
// Mosaics lose their native projection, so it is set back explicitly.
// ---------------------------------------------------------------
var glo30Col = ee.ImageCollection('COPERNICUS/DEM/GLO30');
var dsm = glo30Col.filterBounds(aoi).select('DEM').mosaic()
  .setDefaultProjection(glo30Col.first().select('DEM').projection())
  .clip(aoi).rename('DSM');

var fabCol = ee.ImageCollection('projects/sat-io/open-datasets/FABDEM');
var dtm = fabCol.filterBounds(aoi).mosaic()
  .setDefaultProjection(fabCol.first().projection())
  .clip(aoi).rename('DTM');

// Approximate above-ground height (buildings + trees), negatives set to 0.
// Both come from the same Copernicus source, so they are consistent.
var ndsm = dsm.subtract(dtm).max(0).rename('nDSM');

Map.addLayer(dsm,  {min: 440, max: 640, palette: demPalette}, '9. DSM - Copernicus GLO-30 (m)', false);
Map.addLayer(dtm,  {min: 440, max: 640, palette: demPalette}, '8. DTM - FABDEM (m)', false);
Map.addLayer(ndsm, {min: 0, max: 30, palette: ['ffffff', 'fdae6b', 'e6550d', '7f2704']},
  '9b. DSM minus DTM (m)', false);

// ---------------------------------------------------------------
// 17. DRAINAGE
// MERIT Hydro (3 arc-second, ~90 m) replaces HydroSHEDS 15ACC
// (15 arc-second, ~460 m, too coarse for a city).
// 'upa' = upstream drainage area in km2. Cells above the threshold are
// treated as channels. For proper stream LINES and Strahler order,
// export the DEM and use QGIS/SAGA (Channel network and drainage basins).
// ---------------------------------------------------------------
var merit = ee.Image('MERIT/Hydro/v1_0_1');
var upa = merit.select('upa').clip(aoi);
var UPA_THRESHOLD = 1;   // km2; raise for fewer, larger channels
var channels = upa.gte(UPA_THRESHOLD).selfMask().rename('channel');
Map.addLayer(channels, {palette: ['08519c']}, '17. Drainage channels (MERIT upa >= ' + UPA_THRESHOLD + ' km2)');

// Lakes and tanks (Upper Lake, Lower Lake, etc.): JRC Global Surface Water,
// pixels that held water in >= 50 % of observations 1984-2021.
var gswOcc = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence').clip(aoi);
var water = gswOcc.gte(50).selfMask().rename('water');
Map.addLayer(water, {palette: ['4292c6']}, '17b. Water bodies (JRC occurrence >= 50 %)');

var waterPolys = water.reduceToVectors({
  geometry: aoi, scale: 30, geometryType: 'polygon',
  eightConnected: false, maxPixels: 1e10, bestEffort: false
});

// ---------------------------------------------------------------
// 16. NATURAL VEGETATION (cover, not forest type)
// Sentinel-2 NDVI, post-monsoon (Oct-Nov) median, plus WorldCover tree cover.
// Forest TYPE description comes from FSI / Champion & Seth, not from GEE.
// ---------------------------------------------------------------
var NDVI_YEAR = 2024;
function maskS2(img) {
  var scl = img.select('SCL');
  // drop saturated (1), cloud shadow (3), cloud medium/high (8, 9), cirrus (10)
  var ok = scl.neq(1).and(scl.neq(3)).and(scl.neq(8)).and(scl.neq(9)).and(scl.neq(10));
  return img.updateMask(ok);
}
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterBounds(aoi)
  .filterDate(NDVI_YEAR + '-10-01', NDVI_YEAR + '-12-01')
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
  .map(maskS2);
print('Sentinel-2 scenes used for NDVI:', s2.size());
var ndvi = s2.median().normalizedDifference(['B8', 'B4']).rename('NDVI').clip(aoi);
Map.addLayer(ndvi, {min: 0, max: 0.8, palette: ['a50026', 'fdae61', 'ffffbf', 'a6d96a', '006837']},
  '16. NDVI (Sentinel-2, Oct-Nov ' + NDVI_YEAR + ')', false);

var worldCover = ee.ImageCollection('ESA/WorldCover/v200').first().select('Map').clip(aoi);
var treeCover = worldCover.eq(10).selfMask().rename('tree_cover');   // class 10 = tree cover
Map.addLayer(worldCover, {}, '16b. ESA WorldCover 2021 (all classes)', false);
Map.addLayer(treeCover, {palette: ['006400']}, '16c. Tree cover (WorldCover class 10)', false);

// ---------------------------------------------------------------
// 15. SOIL TEXTURE (support layer only; main soil map = NBSS&LUP)
// Band b0 = surface (0 cm). Other bands: b10, b30, b60, b100, b200 (cm).
// 250 m modelled global product.
// Classes 1-12 (check against the catalog page before writing the legend):
// 1 Cl, 2 SiCl, 3 SaCl, 4 ClLo, 5 SiClLo, 6 SaClLo, 7 Lo, 8 SiLo,
// 9 SaLo, 10 Si, 11 LoSa, 12 Sa
// ---------------------------------------------------------------
var soilTexture = ee.Image('OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02')
  .select('b0').clip(aoi).rename('soil_texture_0cm');
Map.addLayer(soilTexture, {min: 1, max: 12, palette: [
  'd5c36b', 'b96947', '9d3706', 'ae868f', 'f86714', '46d143',
  '368f20', '3e5a14', 'ffd557', 'fff5ba', '2b9151', '166f4d']},
  '15. Soil texture class, surface (OpenLandMap)', false);

// ---------------------------------------------------------------
// 19. CLIMATE - monthly normals 1991-2020, averaged over BMC
// Temperature and dewpoint: ERA5-Land (0.1 deg). Rainfall: ERA5-Land and CHIRPS.
// RH from monthly mean T and Td with the Magnus formula
// (Alduchov & Eskridge 1996); using monthly means makes RH approximate.
// The exported CSV is for building the dashboard figure outside GEE.
// ---------------------------------------------------------------
var era5 = ee.ImageCollection('ECMWF/ERA5_LAND/MONTHLY_AGGR').filterDate(CLIM_START, CLIM_END);
var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/PENTAD').filterDate(CLIM_START, CLIM_END);

var climate = ee.FeatureCollection(ee.List.sequence(1, 12).map(function (m) {
  m = ee.Number(m);
  var e = era5.filter(ee.Filter.calendarRange(m, m, 'month')).mean();
  var tC  = e.select('temperature_2m').subtract(273.15);
  var tdC = e.select('dewpoint_temperature_2m').subtract(273.15);
  var rh = tC.expression(
    '100 * exp(17.625 * td / (243.04 + td)) / exp(17.625 * t / (243.04 + t))',
    {td: tdC, t: tC}).rename('RH_pct');
  var pEra = e.select('total_precipitation_sum').multiply(1000).rename('P_era5_mm');  // m -> mm
  var pChirps = chirps.filter(ee.Filter.calendarRange(m, m, 'month')).sum()
    .divide(CLIM_YEARS).rename('P_chirps_mm');
  var img = tC.rename('T_mean_C').addBands(rh).addBands(pEra).addBands(pChirps);
  var v = img.reduceRegion({reducer: ee.Reducer.mean(), geometry: aoi, scale: 1000, maxPixels: 1e9});
  return ee.Feature(null, v).set('month', m);
}));
print('Monthly climate normals 1991-2020 (BMC mean):', climate);

print(ui.Chart.feature.byFeature(climate, 'month', ['T_mean_C'])
  .setOptions({title: 'Mean monthly air temperature (ERA5-Land, 1991-2020)', vAxis: {title: 'deg C'}}));
print(ui.Chart.feature.byFeature(climate, 'month', ['P_chirps_mm', 'P_era5_mm'])
  .setChartType('ColumnChart')
  .setOptions({title: 'Mean monthly rainfall (1991-2020)', vAxis: {title: 'mm'}}));
print(ui.Chart.feature.byFeature(climate, 'month', ['RH_pct'])
  .setOptions({title: 'Mean monthly relative humidity (ERA5-Land, derived)', vAxis: {title: '%'}}));

// Mean annual rainfall map (CHIRPS, ~5.5 km pixels: expect a blocky map)
var annualRain = chirps.select('precipitation').sum().divide(CLIM_YEARS).clip(aoi).rename('rain_mm');
Map.addLayer(annualRain, {min: 900, max: 1300, palette: ['ffffcc', 'a1dab4', '41b6c4', '2c7fb8', '253494']},
  '19. Mean annual rainfall 1991-2020 (CHIRPS, mm)', false);

// ---------------------------------------------------------------
// 20b. POPULATION GRID (support only; ward maps use Census 2011 PCA)
// WorldPop 2020 is a modelled estimate, not a census count.
// ---------------------------------------------------------------
var worldPop = ee.ImageCollection('WorldPop/GP/100m/pop')
  .filter(ee.Filter.eq('country', 'IND'))
  .filter(ee.Filter.eq('year', 2020))
  .mosaic().clip(aoi).rename('population');
Map.addLayer(worldPop, {min: 0, max: 200, palette: ['ffffcc', 'fed976', 'fd8d3c', 'e31a1c', '800026']},
  '20b. Population per 100 m cell (WorldPop 2020, modelled)', false);

// ---------------------------------------------------------------
// EXPORTS (all to EPSG:32643). Each appears in the Tasks tab; click Run
// only for the ones you need.
// ---------------------------------------------------------------
exportImg(demAoi.toInt16(),           'Ch2_07_DEM_SRTM30',            30);
exportImg(relief,                     'Ch2_06_ReliefZones',           30);
exportImg(hillshade,                  'Ch2_11_Hillshade',             30);
exportImg(slopeDeg.toFloat(),         'Ch2_12_Slope_deg',             30);
exportImg(slopeCls,                   'Ch2_12b_SlopeClasses_pct',     30);
exportImg(aspectCls,                  'Ch2_13_AspectClasses',         30);
exportImg(dsm.toFloat(),              'Ch2_09_DSM_GLO30',             30);
exportImg(dtm.toFloat(),              'Ch2_08_DTM_FABDEM',            30);
exportImg(ndsm.toFloat(),             'Ch2_09b_nDSM',                 30);
exportImg(upa.toFloat(),              'Ch2_17_MERIT_UpstreamArea',    90);
exportImg(ndvi.toFloat(),             'Ch2_16_NDVI_S2_' + NDVI_YEAR,  10);
exportImg(worldCover,                 'Ch2_16b_WorldCover2021',       10);
exportImg(soilTexture,                'Ch2_15_SoilTexture_OLM',      250);
exportImg(annualRain.toFloat(),       'Ch2_19_AnnualRain_CHIRPS',   5000);
exportImg(worldPop.toFloat(),         'Ch2_20b_WorldPop2020',        100);

Export.table.toDrive({
  collection: waterPolys, description: 'Ch2_17b_WaterBodies_JRC',
  folder: FOLDER, fileFormat: 'SHP'
});
Export.table.toDrive({
  collection: climate, description: 'Ch2_19_Climate_Monthly_1991_2020',
  folder: FOLDER, fileFormat: 'CSV',
  selectors: ['month', 'T_mean_C', 'RH_pct', 'P_era5_mm', 'P_chirps_mm']
});
