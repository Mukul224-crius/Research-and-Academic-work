/********************************************************
 BHOPAL WSF GeoAI  -  SCRIPT 3 of 3
 500 random points for the accuracy assessment of the WSF change map
 Run THIRD. After Run: Tasks tab -> click RUN on all 3 tasks.
 Label the points in Google Earth Pro (see instructions in chat / README).
*********************************************************/

var studyArea = ee.FeatureCollection('projects/seraphic-plexus-492407-m0/assets/Reproject');
var aoi = studyArea.geometry();
var utm = 'EPSG:32643';

var b15 = ee.Image('DLR/WSF/WSF2015/v1').select(0).unmask(0).gt(0);
var b19 = ee.ImageCollection('projects/sat-io/open-datasets/WSF/WSF_2019')
            .filterBounds(aoi).mosaic().select(0).unmask(0).gt(0);

// 0 stable non-built, 1 stable built, 2 new built-up, 3 loss
var change = ee.Image(0)
  .where(b15.eq(1).and(b19.eq(1)), 1)
  .where(b15.eq(0).and(b19.eq(1)), 2)
  .where(b15.eq(1).and(b19.eq(0)), 3)
  .rename('map_class').clip(aoi).toInt();

var points = change.stratifiedSample({
  numPoints: 0, classBand: 'map_class',
  classValues: [0, 1, 2, 3], classPoints: [150, 125, 150, 75],
  region: aoi, scale: 10, projection: utm, seed: 2026,
  geometries: true, tileScale: 4});

var list = points.toList(points.size());
points = ee.FeatureCollection(ee.List.sequence(0, points.size().subtract(1)).map(function (i) {
  var f = ee.Feature(list.get(i));
  var c = f.geometry().coordinates();
  return f.set({pt_id: ee.Number(i).add(1), lon: c.get(0), lat: c.get(1),
                ref_2015: '', ref_2019: '', note: ''});
}));

print('Points per class (should be 150 / 125 / 150 / 75):',
      points.aggregate_histogram('map_class'));
Map.centerObject(studyArea, 11);
Map.addLayer(studyArea.style({color: 'cyan', fillColor: '00000000', width: 2}), {}, 'Study area');
Map.addLayer(points, {color: 'yellow'}, 'Reference points');

// Labelling sheet + KML do NOT show the WSF class (blind labelling)
Export.table.toDrive({collection: points, description: 'bhopal_accuracy_points',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV',
  selectors: ['pt_id', 'lon', 'lat', 'ref_2015', 'ref_2019', 'note']});
Export.table.toDrive({collection: points, description: 'bhopal_accuracy_key',
  folder: 'Bhopal_GeoAI', fileFormat: 'CSV', selectors: ['pt_id', 'map_class']});
Export.table.toDrive({collection: points, description: 'bhopal_accuracy_points_kml',
  folder: 'Bhopal_GeoAI', fileFormat: 'KML', selectors: ['pt_id']});
