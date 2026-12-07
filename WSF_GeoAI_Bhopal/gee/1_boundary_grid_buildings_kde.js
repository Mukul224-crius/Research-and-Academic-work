/********************************************************
 BHOPAL WSF GeoAI  -  SCRIPT 1 of 3
 Boundary totals, 1 km grid stats, building centroids, KDE points
 Run FIRST. After Run: Tasks tab -> click RUN on all 4 tasks.
*********************************************************/

// 1. Study area (your asset)
var studyArea = ee.FeatureCollection('projects/seraphic-plexus-492407-m0/assets/Reproject');
var MIN_CONF = 0.65;                      // Open Buildings confidence threshold

var aoi = studyArea.geometry();
var utm = ee.Projection('EPSG:32643');    // WGS 84 / UTM 43N

Map.centerObject(studyArea, 10);
Map.addLayer(studyArea.style({color: 'cyan', fillColor: '00000000', width: 2}), {},
             'Bhopal Study Area');
print('Feature count:', studyArea.size());
var areaKm2 = aoi.area(1, utm).divide(1e6);
print('Study area (km2, UTM 43N):', areaKm2);
// The paper uses 411 km2 (same as the UMAP paper grid). Check the asset agrees:
print('Matches 411 km2 (within 1 km2)?', areaKm2.subtract(411).abs().lt(1));

// 2. WSF 2015 and 2019 (1 = settlement, 0 = not)
var b15 = ee.Image('DLR/WSF/WSF2015/v1').select(0).unmask(0).gt(0);
var wsf19 = ee.ImageCollection('projects/sat-io/open-datasets/WSF/WSF_2019')
              .filterBounds(aoi).mosaic().select(0);
var b19 = wsf19.unmask(0).gt(0);

var km2 = ee.Image.pixelArea().divide(1e6);
var areas = ee.Image.cat([
  km2.rename('cell_km2'),
  km2.multiply(b15).rename('built15_km2'),
  km2.multiply(b19).rename('built19_km2'),
  km2.multiply(b15.not().and(b19)).rename('new_km2'),
  km2.multiply(b15.and(b19.not())).rename('loss_km2')
]);

// 3. Totals over the study area
var tot = areas.reduceRegion({reducer: ee.Reducer.sum(), geometry: aoi, scale: 10,
  crs: utm, maxPixels: 1e11, tileScale: 4});
print('WSF totals over study area (km2):', tot);
var summary = ee.FeatureCollection([ee.Feature(null, tot)
  .set('boundary_area_km2_vector', aoi.area(1, utm).divide(1e6))]);
Export.table.toDrive({collection: summary, description: 'bhopal_boundary_summary',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});

// 4. 1 km grid clipped to the study area
var grid = aoi.coveringGrid(utm.atScale(1000)).map(function (c) {
  var b = ee.List(c.geometry().bounds(1, utm).coordinates().get(0));
  var ll = ee.List(b.get(0));
  return ee.Feature(c.geometry().intersection(aoi, 1))
    .set({cell_x0: ee.Number(ll.get(0)).round(), cell_y0: ee.Number(ll.get(1)).round()});
});
var gridStats = areas.reduceRegions({collection: grid, reducer: ee.Reducer.sum(),
  scale: 10, crs: utm, tileScale: 4});
Export.table.toDrive({collection: gridStats, description: 'bhopal_grid_1km_stats',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV',
  selectors: ['cell_x0', 'cell_y0', 'cell_km2', 'built15_km2', 'built19_km2',
              'new_km2', 'loss_km2']});

// 5. Google Open Buildings v3 centroids (confidence >= MIN_CONF, inside study area)
var obf = ee.FeatureCollection('GOOGLE/Research/open-buildings/v3/polygons')
  .filterBounds(aoi).filter(ee.Filter.gte('confidence', MIN_CONF));
var cents = obf.map(function (f) {
  var c = f.geometry().centroid(1, utm).coordinates();
  return ee.Feature(f.geometry().centroid(1), {
    x: c.get(0), y: c.get(1),
    area_m2: f.get('area_in_meters'), confidence: f.get('confidence')});
}).filterBounds(aoi);
print('Buildings (centroid inside study area, conf >= ' + MIN_CONF + '):', cents.size());
Export.table.toDrive({collection: cents, description: 'bhopal_obf_centroids',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV',
  selectors: ['x', 'y', 'area_m2', 'confidence']});

// 6. 100 m cell-centre points where the KDE will be calculated
var kdePts = ee.Image.constant(1).rename('one').clip(aoi)
  .sample({region: aoi, scale: 100, projection: utm.atScale(100),
           geometries: true, tileScale: 4})
  .map(function (f) {
    var c = f.geometry().transform(utm, 1).coordinates();
    return f.set({x: c.get(0), y: c.get(1)});
  });
Export.table.toDrive({collection: kdePts, description: 'bhopal_kde_points_100m',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV', selectors: ['x', 'y']});
