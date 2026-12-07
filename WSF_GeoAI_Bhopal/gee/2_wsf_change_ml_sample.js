/********************************************************
 BHOPAL WSF GeoAI  -  SCRIPT 2 of 3
 WSF change 2015-2019 + machine-learning sample
 Run SECOND. After Run: Tasks tab -> click RUN on all 3 tasks.
*********************************************************/

// 1. Inputs
var studyArea = ee.FeatureCollection('projects/seraphic-plexus-492407-m0/assets/Reproject');

// Roads: set USE_ROADS = true only after uploading the roads shapefile
// as asset 'Bhopal_major_roads' in the same project.
var USE_ROADS = false;
var roadsPath = 'projects/seraphic-plexus-492407-m0/assets/Bhopal_major_roads';

var cbd = ee.Geometry.Point([77.4005, 23.2340]);   // New Market (approx.) - check yellow dot

var aoi = studyArea.geometry();
var utm = 'EPSG:32643';
Map.centerObject(studyArea, 11);

// 2. WSF layers and change map
var b15 = ee.Image('DLR/WSF/WSF2015/v1').select(0).unmask(0).gt(0).rename('b15');
var b19 = ee.ImageCollection('projects/sat-io/open-datasets/WSF/WSF_2019')
            .filterBounds(aoi).mosaic().select(0).unmask(0).gt(0).rename('b19');

// 0 stable non-built, 1 stable built, 2 new built-up, 3 loss
var change = ee.Image(0)
  .where(b15.eq(1).and(b19.eq(1)), 1)
  .where(b15.eq(0).and(b19.eq(1)), 2)
  .where(b15.eq(1).and(b19.eq(0)), 3)
  .rename('change').clip(aoi);
Map.addLayer(change, {min: 0, max: 3, palette: ['eeeeee', '888888', 'e41a1c', '377eb8']},
             'WSF change (grey=stable, red=new, blue=loss)');
Map.addLayer(studyArea.style({color: 'cyan', fillColor: '00000000', width: 2}), {}, 'Study area');
Map.addLayer(ee.FeatureCollection([ee.Feature(cbd)]), {color: 'yellow'}, 'City centre point');

// 3. Area per change class
var areas = ee.Image.pixelArea().divide(1e6).addBands(change).reduceRegion({
  reducer: ee.Reducer.sum().group({groupField: 1, groupName: 'change_class'}),
  geometry: aoi, scale: 10, crs: utm, maxPixels: 1e11, tileScale: 4});
var areaFc = ee.FeatureCollection(ee.List(areas.get('groups')).map(function (g) {
  g = ee.Dictionary(g);
  return ee.Feature(null, {change_class: g.get('change_class'), area_km2: g.get('sum')});
}));
print('Area per change class (0 stable non, 1 stable built, 2 new, 3 loss):', areaFc);
Export.table.toDrive({collection: areaFc, description: 'bhopal_wsf_change_areas',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});

// 4. Predictors (2015 or earlier)
function distanceTo(mask, scale, windowPx) {
  return mask.selfMask()
    .fastDistanceTransform(windowPx, 'pixels', 'squared_euclidean')
    .sqrt().multiply(scale).unmask(windowPx * scale)
    .reproject({crs: utm, scale: scale});
}
var b15_30 = b15.reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 64})
  .reproject({crs: utm, scale: 30});
var bu500  = b15_30.focalMean(500, 'circle', 'meters').rename('bu15_500m');
var bu1000 = b15_30.focalMean(1000, 'circle', 'meters').rename('bu15_1km');
var distBuilt = distanceTo(b15_30.gt(0), 30, 512).rename('dist_built15_m');
var distCbd = ee.FeatureCollection([ee.Feature(cbd)]).distance(40000).rename('dist_cbd_m');
var water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence').gte(50);
var distWater = distanceTo(water.unmask(0), 30, 1024).rename('dist_water_m');
var dem = ee.Image('USGS/SRTMGL1_003');
var elev = dem.rename('elev_m');
var slope = ee.Terrain.slope(dem).rename('slope_deg');

function maskL8(img) {
  var qa = img.select('QA_PIXEL');
  var clear = qa.bitwiseAnd(1 << 3).eq(0).and(qa.bitwiseAnd(1 << 4).eq(0));
  return img.select('SR_B.').multiply(0.0000275).add(-0.2).updateMask(clear);
}
var l8 = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
  .filterBounds(aoi).filterDate('2015-01-01', '2015-05-31').map(maskL8).median();
var ndvi = l8.normalizedDifference(['SR_B5', 'SR_B4']).rename('ndvi15');
var ndbi = l8.normalizedDifference(['SR_B6', 'SR_B5']).rename('ndbi15');
var ntl = ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21')
  .filterDate('2015-01-01', '2016-01-01').first().select('average').rename('ntl15');
var pop = ee.ImageCollection('WorldPop/GP/100m/pop')
  .filter(ee.Filter.eq('country', 'IND')).filter(ee.Filter.eq('year', 2015))
  .mosaic().rename('pop15');
var coords = ee.Image.pixelCoordinates(ee.Projection(utm));
var blockId = coords.select('x').divide(2000).floor().multiply(100000)
  .add(coords.select('y').divide(2000).floor()).toInt64().rename('block_id');

var bands = [b19.rename('label'), bu500, bu1000, distBuilt, distCbd, distWater,
             elev, slope, ndvi, ndbi, ntl, pop, blockId, coords];
if (USE_ROADS) {
  var roads = ee.FeatureCollection(roadsPath);
  bands.push(roads.distance(30000).rename('dist_road_m'));
  Map.addLayer(roads, {color: 'orange'}, 'Major roads');
}
var stack = ee.Image.cat(bands).updateMask(b15.eq(0)).clip(aoi);
var tag = USE_ROADS ? '_with_roads' : '_no_roads';

// 5. Sample: 5000 pixels that became built-up + 5000 that stayed non-built
var sample = stack.stratifiedSample({
  numPoints: 5000, classBand: 'label', region: aoi, scale: 10, projection: utm,
  seed: 42, dropNulls: true, tileScale: 8, geometries: false});
print('Sample size (should be ~10000):', sample.size());
Export.table.toDrive({collection: sample, description: 'bhopal_ml_sample' + tag,
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});

// 6. 100 m grid of predictors for the growth-susceptibility map
var fullGrid = stack.select(stack.bandNames().remove('label'))
  .sample({region: aoi, scale: 100, projection: utm, dropNulls: true, tileScale: 8,
           geometries: false});
Export.table.toDrive({collection: fullGrid, description: 'bhopal_predict_grid_100m' + tag,
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});
