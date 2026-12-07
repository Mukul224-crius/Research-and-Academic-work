// =====================================================================
// Bhopal WSF GeoAI paper - Script 3
// One consistent source for every descriptive number in the paper.
// Everything is computed over the SAME BMC boundary, so the WSF statistics
// no longer mix different extents (the problem the reviewer found).
//
// OUTPUTS to Google Drive folder "Bhopal_GeoAI":
//   bhopal_obf_centroids.csv  - x, y (UTM 43N), area_m2, confidence of every
//                               Open Buildings v3 polygon (confidence >= 0.65)
//                               whose centroid falls inside the BMC boundary
//   bhopal_grid_1km_stats.csv - per 1 km cell (clipped to boundary): cell area,
//                               WSF built-up area 2015 / 2019, new built-up, loss
//   bhopal_kde_points_100m.csv - x, y of every 100 m grid cell inside the boundary
//                               (where Python evaluates the KDE)
//   bhopal_boundary_summary.csv - boundary area and WSF totals (cross-check)
// =====================================================================

// ---------------- USER INPUT ----------------
var boundary = ee.FeatureCollection('users/YOUR_USERNAME/BMC_boundary');
var MIN_CONF = 0.65;
// --------------------------------------------

var aoi = boundary.geometry();
var utm = ee.Projection('EPSG:32643');

// ---------- WSF (same definitions as Script 1) ----------
var b15 = ee.Image('DLR/WSF/WSF2015/v1').select(0).unmask(0).gt(0);
var wsf19 = ee.ImageCollection('projects/sat-io/open-datasets/WSF/WSF_2019')
              .filterBounds(aoi).mosaic().select(0);       // verify asset ID
var b19 = wsf19.unmask(0).gt(0);
var km2 = ee.Image.pixelArea().divide(1e6);
var areas = ee.Image.cat([
  km2.rename('cell_km2'),
  km2.multiply(b15).rename('built15_km2'),
  km2.multiply(b19).rename('built19_km2'),
  km2.multiply(b15.not().and(b19)).rename('new_km2'),
  km2.multiply(b15.and(b19.not())).rename('loss_km2')
]);

// ---------- Boundary totals ----------
var tot = areas.reduceRegion({reducer: ee.Reducer.sum(), geometry: aoi, scale: 10,
  crs: utm, maxPixels: 1e11, tileScale: 4});
var summary = ee.FeatureCollection([ee.Feature(null, tot)
  .set('boundary_area_km2_vector', aoi.area(1, utm).divide(1e6))]);
print('Boundary totals (km2)', summary);
Export.table.toDrive({collection: summary, description: 'bhopal_boundary_summary',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});

// ---------- 1 km grid, aligned to UTM metres, clipped to boundary ----------
var grid = aoi.coveringGrid(utm.atScale(1000)).map(function (c) {
  var b = ee.List(c.geometry().bounds(1, utm).coordinates().get(0));
  var ll = ee.List(b.get(0));      // lower-left corner in UTM
  return ee.Feature(c.geometry().intersection(aoi, 1))
    .set({cell_x0: ee.Number(ll.get(0)).round(), cell_y0: ee.Number(ll.get(1)).round()});
});
var gridStats = areas.reduceRegions({collection: grid, reducer: ee.Reducer.sum(),
  scale: 10, crs: utm, tileScale: 4});
Export.table.toDrive({collection: gridStats, description: 'bhopal_grid_1km_stats',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV',
  selectors: ['cell_x0', 'cell_y0', 'cell_km2', 'built15_km2', 'built19_km2',
              'new_km2', 'loss_km2']});

// ---------- Open Buildings v3 centroids ----------
var obf = ee.FeatureCollection('GOOGLE/Research/open-buildings/v3/polygons')
  .filterBounds(aoi).filter(ee.Filter.gte('confidence', MIN_CONF));
var cents = obf.map(function (f) {
  var c = f.geometry().centroid(1, utm).coordinates();   // UTM metres
  return ee.Feature(f.geometry().centroid(1), {
    x: c.get(0), y: c.get(1),
    area_m2: f.get('area_in_meters'), confidence: f.get('confidence')});
}).filterBounds(aoi);          // keep only centroids inside the boundary
print('OBF buildings (centroid inside boundary, conf >= ' + MIN_CONF + ')', cents.size());
Export.table.toDrive({collection: cents, description: 'bhopal_obf_centroids',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV',
  selectors: ['x', 'y', 'area_m2', 'confidence']});

// ---------- 100 m evaluation points for the KDE ----------
// sample() with geometries:true returns each 100 m cell's centre point;
// its UTM coordinates are written out explicitly.
var kdePts = ee.Image.constant(1).rename('one').clip(aoi)
  .sample({region: aoi, scale: 100, projection: utm.atScale(100),
           geometries: true, tileScale: 4})
  .map(function (f) {
    var c = f.geometry().transform(utm, 1).coordinates();
    return f.set({x: c.get(0), y: c.get(1)});
  });
Export.table.toDrive({collection: kdePts, description: 'bhopal_kde_points_100m',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV', selectors: ['x', 'y']});
