// =====================================================================
// Bhopal WSF GeoAI paper - Script 2
// Stratified random reference sample for an independent accuracy assessment
// of the WSF 2015->2019 change map (Olofsson et al. 2014 good practice).
//
// OUTPUTS to Google Drive folder "Bhopal_GeoAI":
//   bhopal_accuracy_points.csv  - point list to fill in (no map class shown)
//   bhopal_accuracy_key.csv     - pt_id -> map_class (do not open while labelling)
//   bhopal_accuracy_points_kml.kml - open in Google Earth Pro, use the
//                                 historical-imagery slider (clock icon) to
//                                 check each point in ~2015 and ~2019.
//
// HOW TO LABEL: for every point add two columns in the CSV:
//   ref_2015 = 1 if a building/paved built-up surface is at the point in 2015, else 0
//   ref_2019 = same for 2019
//   (leave a note column for unclear cases; do NOT look at the WSF map while labelling)
// Then run python/accuracy_assessment.py on the filled CSV.
// =====================================================================

// ---------------- USER INPUT (same boundary asset as Script 1) ----------------
var boundary = ee.FeatureCollection('users/YOUR_USERNAME/BMC_boundary');
// -----------------------------------------------------------------------------

var aoi = boundary.geometry();
var utm = 'EPSG:32643';

var wsf15 = ee.Image('DLR/WSF/WSF2015/v1').select(0);
var wsf19 = ee.ImageCollection('projects/sat-io/open-datasets/WSF/WSF_2019')
              .filterBounds(aoi).mosaic().select(0);   // verify asset ID (see Script 1)
var b15 = wsf15.unmask(0).gt(0);
var b19 = wsf19.unmask(0).gt(0);

// 0 stable non-built, 1 stable built, 2 new built-up, 3 loss
var change = ee.Image(0)
  .where(b15.eq(1).and(b19.eq(1)), 1)
  .where(b15.eq(0).and(b19.eq(1)), 2)
  .where(b15.eq(1).and(b19.eq(0)), 3)
  .rename('map_class').clip(aoi).toInt();

// Allocation: rare classes (new, loss) get enough points for stable
// user's-accuracy estimates; large classes get more. Total = 500.
var points = change.stratifiedSample({
  numPoints: 0,
  classBand: 'map_class',
  classValues: [0, 1, 2, 3],
  classPoints: [150, 125, 150, 75],
  region: aoi,
  scale: 10,
  projection: utm,
  seed: 2026,
  geometries: true,
  tileScale: 4
});

// Add id and lon/lat columns (helps when labelling in a spreadsheet)
var list = points.toList(points.size());
points = ee.FeatureCollection(ee.List.sequence(0, points.size().subtract(1)).map(function (i) {
  var f = ee.Feature(list.get(i));
  var c = f.geometry().coordinates();
  return f.set({pt_id: ee.Number(i).add(1), lon: c.get(0), lat: c.get(1),
                ref_2015: '', ref_2019: '', note: ''});
}));

print('Points per mapped class', points.aggregate_histogram('map_class'));
Map.centerObject(aoi, 11);
Map.addLayer(change, {min: 0, max: 3, palette: ['eeeeee', '888888', 'e41a1c', '377eb8']}, 'change');
Map.addLayer(points, {color: 'yellow'}, 'reference points');

// Blind labelling: the sheet and KML you label do NOT contain map_class.
// The key file (pt_id -> map_class) is joined back only in Python.
Export.table.toDrive({collection: points, description: 'bhopal_accuracy_points',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV',
  selectors: ['pt_id', 'lon', 'lat', 'ref_2015', 'ref_2019', 'note']});
Export.table.toDrive({collection: points, description: 'bhopal_accuracy_key',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV', selectors: ['pt_id', 'map_class']});
Export.table.toDrive({collection: points, description: 'bhopal_accuracy_points_kml',
  folder: 'Bhopal_GeoAI', fileFormat: 'KML', selectors: ['pt_id']});
// Class areas (needed for area-adjusted accuracy) come from
// bhopal_wsf_change_areas.csv exported by Script 1.
