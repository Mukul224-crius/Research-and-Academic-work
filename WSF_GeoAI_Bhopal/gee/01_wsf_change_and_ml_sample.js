// =====================================================================
// Bhopal WSF GeoAI paper - Script 1
// WSF 2015 -> 2019 change, area check, and ML training sample export
// Run in the Google Earth Engine Code Editor (code.earthengine.google.com)
//
// OUTPUTS (all small CSVs to Google Drive folder "Bhopal_GeoAI"):
//   1. bhopal_wsf_change_areas.csv  - km2 per change class (re-checks 82.46 / 89.82 / 7.36)
//   2. bhopal_ml_sample.csv         - pixel sample for the growth-driver ML model
//
// BEFORE RUNNING - set the three USER INPUTS below.
// =====================================================================

// ---------------- USER INPUTS ----------------
// (a) Your BMC boundary, uploaded as an asset (Assets > NEW > Shape files,
//     upload the .shp/.shx/.dbf/.prj together).
var boundary = ee.FeatureCollection('users/YOUR_USERNAME/BMC_boundary');

// (b) Major roads for Bhopal, uploaded as an asset (e.g. OSM roads exported from
//     QGIS QuickOSM: highway = motorway/trunk/primary/secondary/tertiary).
//     NOTE: OSM is a present-day layer; say this in the paper (roads built after
//     2015 can make "distance to road" look more predictive than it was in 2015).
var roads = ee.FeatureCollection('users/YOUR_USERNAME/Bhopal_major_roads');

// (c) City-centre reference point. New Market approx. - CHECK and correct on the map.
var cbd = ee.Geometry.Point([77.4005, 23.2340]);
// ---------------------------------------------

var aoi = boundary.geometry();
var utm = 'EPSG:32643';   // WGS 84 / UTM 43N, same as the proceedings paper
Map.centerObject(aoi, 11);

// ---------------- WSF layers ----------------
// WSF 2015 (official GEE catalog). Settlement = 255, otherwise masked/0.
var wsf15 = ee.Image('DLR/WSF/WSF2015/v1').select(0);
// WSF 2019 (awesome-gee-community-catalog). VERIFY the asset ID in the
// community catalog before running; if it differs, replace the path only.
var wsf19 = ee.ImageCollection('projects/sat-io/open-datasets/WSF/WSF_2019')
              .filterBounds(aoi).mosaic().select(0);

var b15 = wsf15.unmask(0).gt(0).rename('b15');
var b19 = wsf19.unmask(0).gt(0).rename('b19');

// Change classes: 0 stable non-built, 1 stable built, 2 new built-up, 3 loss
var change = ee.Image(0)
  .where(b15.eq(1).and(b19.eq(1)), 1)
  .where(b15.eq(0).and(b19.eq(1)), 2)
  .where(b15.eq(1).and(b19.eq(0)), 3)
  .rename('change').clip(aoi);

Map.addLayer(change, {min: 0, max: 3, palette: ['eeeeee', '888888', 'e41a1c', '377eb8']},
             'WSF change 2015-2019');

// ---------------- 1. Area per change class (km2) ----------------
var areaImg = ee.Image.pixelArea().divide(1e6).addBands(change);
var areas = areaImg.reduceRegion({
  reducer: ee.Reducer.sum().group({groupField: 1, groupName: 'change_class'}),
  geometry: aoi, scale: 10, crs: utm, maxPixels: 1e11, tileScale: 4
});
var areaFc = ee.FeatureCollection(ee.List(areas.get('groups')).map(function (g) {
  g = ee.Dictionary(g);
  return ee.Feature(null, {change_class: g.get('change_class'), area_km2: g.get('sum')});
}));
print('Area per change class (0 stable non, 1 stable built, 2 new, 3 loss)', areaFc);
Export.table.toDrive({collection: areaFc, description: 'bhopal_wsf_change_areas',
                      folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});

// ---------------- 2. Predictors (all at or before 2015) ----------------
// IMPORTANT: Google Open Buildings v3 (c. 2023 imagery) is NOT used as a
// predictor - it already contains buildings constructed 2015-2019 (data leakage).

// Helper: Euclidean distance (metres) to the nearest non-zero pixel of `mask`,
// computed on an explicit `scale` m grid so pixel units -> metres is exact.
// Pixels farther than the search window are capped at that window distance.
function distanceTo(mask, scale, windowPx) {
  var d = mask.selfMask()
    .fastDistanceTransform(windowPx, 'pixels', 'squared_euclidean')
    .sqrt().multiply(scale);
  return d.unmask(windowPx * scale).reproject({crs: utm, scale: scale});
}

// 2a. Neighbourhood built-up fraction in 2015 (500 m and 1 km radius), on a 30 m grid
var b15_30 = b15.reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 64})
  .reproject({crs: utm, scale: 30});
var bu500  = b15_30.focalMean(500, 'circle', 'meters').rename('bu15_500m');
var bu1000 = b15_30.focalMean(1000, 'circle', 'meters').rename('bu15_1km');

// 2b. Distance to existing (2015) built-up, metres (30 m grid, window 512 px = 15.4 km)
var distBuilt = distanceTo(b15_30.gt(0), 30, 512).rename('dist_built15_m');

// 2c. Distance to major roads and to the city centre, metres
var distRoad = roads.distance(30000).rename('dist_road_m');
var distCbd  = ee.FeatureCollection([ee.Feature(cbd)]).distance(40000).rename('dist_cbd_m');

// 2d. Distance to permanent water (JRC GSW occurrence >= 50 %), metres
var water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence').gte(50);
var distWater = distanceTo(water.unmask(0), 30, 1024).rename('dist_water_m'); // cap 30.7 km

// 2e. Terrain (SRTM 30 m)
var dem = ee.Image('USGS/SRTMGL1_003');
var elev  = dem.rename('elev_m');
var slope = ee.Terrain.slope(dem).rename('slope_deg');

// 2f. Landsat-8 2015 dry-season composite -> NDVI, NDBI
function maskL8(img) {
  var qa = img.select('QA_PIXEL');
  var clear = qa.bitwiseAnd(1 << 3).eq(0).and(qa.bitwiseAnd(1 << 4).eq(0));
  var sr = img.select('SR_B.').multiply(0.0000275).add(-0.2);
  return sr.updateMask(clear);
}
var l8 = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
  .filterBounds(aoi).filterDate('2015-01-01', '2015-05-31').map(maskL8).median();
var ndvi = l8.normalizedDifference(['SR_B5', 'SR_B4']).rename('ndvi15');
var ndbi = l8.normalizedDifference(['SR_B6', 'SR_B5']).rename('ndbi15');

// 2g. Night-time lights 2015 (VIIRS annual V2.1, average radiance)
var ntl = ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21')
  .filterDate('2015-01-01', '2016-01-01').first().select('average').rename('ntl15');

// 2h. Population 2015 (WorldPop 100 m, persons per pixel)
var pop = ee.ImageCollection('WorldPop/GP/100m/pop')
  .filter(ee.Filter.eq('country', 'IND')).filter(ee.Filter.eq('year', 2015))
  .mosaic().rename('pop15');

// 2i. Spatial block ID (2 km x 2 km) for spatial cross-validation + coordinates
var coords = ee.Image.pixelCoordinates(ee.Projection(utm));
var blockId = coords.select('x').divide(2000).floor().multiply(100000)
  .add(coords.select('y').divide(2000).floor()).toInt64().rename('block_id');

// ---------------- 3. Label and sample ----------------
// Candidate pixels = non-built in 2015 (only these can become "new built-up").
// Label 1 = became built-up by 2019, 0 = stayed non-built. Loss pixels are excluded.
var label = b19.rename('label');
var stack = ee.Image.cat([
  label, bu500, bu1000, distBuilt, distRoad, distCbd, distWater,
  elev, slope, ndvi, ndbi, ntl, pop, blockId, coords
]).updateMask(b15.eq(0)).clip(aoi);

var sample = stack.stratifiedSample({
  numPoints: 5000,              // per class -> ~10,000 points total
  classBand: 'label',
  region: aoi,
  scale: 10,
  projection: utm,
  seed: 42,
  dropNulls: true,
  tileScale: 8,
  geometries: false
});
print('Sample size', sample.size());
print('First rows', sample.limit(5));

Export.table.toDrive({collection: sample, description: 'bhopal_ml_sample',
                      folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});

// ---------------- 4. Wall-to-wall predictor grid for the susceptibility map ----------------
// 100 m grid of predictors (non-built-in-2015 pixels) so the trained model can map
// growth probability for the whole city in Python. Kept small by sampling at 100 m.
var fullGrid = stack.select(stack.bandNames().remove('label'))
  .sample({region: aoi, scale: 100, projection: utm, dropNulls: true, tileScale: 8,
           geometries: false});
Export.table.toDrive({collection: fullGrid, description: 'bhopal_predict_grid_100m',
                      folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});
