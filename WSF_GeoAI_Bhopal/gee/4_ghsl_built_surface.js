/********************************************************
 BHOPAL WSF GeoAI  -  SCRIPT 4
 GHSL built-up surface 2015 and 2020 (one consistent method, 100 m)
 After Run: Tasks tab -> click RUN on all 3 tasks.
*********************************************************/

var studyArea = ee.FeatureCollection('projects/seraphic-plexus-492407-m0/assets/Reproject');
var aoi = studyArea.geometry();
var utm = ee.Projection('EPSG:32643');

// GHS-BUILT-S R2023A: built-up surface in m2 per 100 m cell.
// 2015 and 2020 are observed epochs (2025/2030 are model projections - not used).
var bs15 = ee.Image('JRC/GHSL/P2023A/GHS_BUILT_S/2015').select('built_surface');
var bs20 = ee.Image('JRC/GHSL/P2023A/GHS_BUILT_S/2020').select('built_surface');
var proj = bs15.projection();               // native GHSL grid (Mollweide, 100 m)

var km2 = ee.Image.cat([
  bs15.divide(1e6).rename('ghsl15_km2'),
  bs20.divide(1e6).rename('ghsl20_km2')
]);

Map.centerObject(studyArea, 11);
Map.addLayer(bs20.clip(aoi), {min: 0, max: 8000, palette: ['000000', 'ff4500', 'ffff00']},
             'GHSL built surface 2020 (m2 per cell)');
Map.addLayer(studyArea.style({color: 'cyan', fillColor: '00000000', width: 2}), {}, 'Study area');

// 1. Totals over the study area
var tot = km2.reduceRegion({reducer: ee.Reducer.sum(), geometry: aoi,
  crs: proj, scale: 100, maxPixels: 1e10});
print('GHSL built-up surface over study area (km2):', tot);
Export.table.toDrive({collection: ee.FeatureCollection([ee.Feature(null, tot)]),
  description: 'bhopal_ghsl_totals', folder: 'Bhopal_GeoAI', fileFormat: 'CSV'});

// 2. Per 1 km grid cell (same grid as Script 1)
var grid = aoi.coveringGrid(utm.atScale(1000)).map(function (c) {
  var b = ee.List(c.geometry().bounds(1, utm).coordinates().get(0));
  var ll = ee.List(b.get(0));
  return ee.Feature(c.geometry().intersection(aoi, 1))
    .set({cell_x0: ee.Number(ll.get(0)).round(), cell_y0: ee.Number(ll.get(1)).round()});
});
var gridStats = km2.reduceRegions({collection: grid, reducer: ee.Reducer.sum(),
  crs: proj, scale: 100});
Export.table.toDrive({collection: gridStats, description: 'bhopal_ghsl_grid_1km',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV',
  selectors: ['cell_x0', 'cell_y0', 'ghsl15_km2', 'ghsl20_km2']});

// 3. Values at the accuracy points (for the cross-product consistency check)
//    Uses the same 500 points as Script 3 (same seed), plus WSF 2019 and
//    Google Open Buildings presence within 10 m of each point.
var b15 = ee.Image('DLR/WSF/WSF2015/v1').select(0).unmask(0).gt(0);
var b19 = ee.ImageCollection('projects/sat-io/open-datasets/WSF/WSF_2019')
            .filterBounds(aoi).mosaic().select(0).unmask(0).gt(0);
var change = ee.Image(0)
  .where(b15.eq(1).and(b19.eq(1)), 1)
  .where(b15.eq(0).and(b19.eq(1)), 2)
  .where(b15.eq(1).and(b19.eq(0)), 3)
  .rename('map_class').clip(aoi).toInt();
var points = change.stratifiedSample({
  numPoints: 0, classBand: 'map_class',
  classValues: [0, 1, 2, 3], classPoints: [150, 125, 150, 75],
  region: aoi, scale: 10, projection: 'EPSG:32643', seed: 2026,
  geometries: true, tileScale: 4});

var obf = ee.FeatureCollection('GOOGLE/Research/open-buildings/v3/polygons')
  .filterBounds(aoi).filter(ee.Filter.gte('confidence', 0.65));
var vals = ee.Image.cat([bs15.rename('ghsl15_m2'), bs20.rename('ghsl20_m2')]);
var pv = vals.reduceRegions({collection: points, reducer: ee.Reducer.first(),
  crs: proj, scale: 100})
  .map(function (f) {
    var c = f.geometry().coordinates();
    var n = obf.filterBounds(f.geometry().buffer(10)).size();  // building within 10 m
    return f.set({lon: c.get(0), lat: c.get(1), obf_building: n.gt(0)});
  });
Export.table.toDrive({collection: pv, description: 'bhopal_points_cross_products',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV',
  selectors: ['lon', 'lat', 'map_class', 'ghsl15_m2', 'ghsl20_m2', 'obf_building']});
