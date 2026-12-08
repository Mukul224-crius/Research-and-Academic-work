// =====================================================================
// BHOPAL: six air-quality layers for 2018, matched to the 2018 LCZ map
// Google Earth Engine Code Editor script (JavaScript). One script, all layers.
//
//   CO     Sentinel-5P TROPOMI          total column          -> mmol/m2
//   NO2    Sentinel-5P TROPOMI          tropospheric column   -> umol/m2
//   SO2    Sentinel-5P TROPOMI          total column          -> umol/m2
//   O3     Sentinel-5P TROPOMI          total column          -> Dobson Units
//   PM2.5  WashU ACAG satellite-derived surface PM2.5, annual 2018 -> ug/m3
//   PM10   *** no 2018 PM10 grid exists in Earth Engine ***  (see Section 6)
//          MODIS MAIAC AOD 550 nm (1 km, full 2018) is exported instead as
//          the particulate (aerosol) layer. It is AOD, NOT PM10.
//
// WHY "SYNTHETIC" 2018 FOR THE FOUR GASES
//   Sentinel-5P has no data before mid-2018 (GEE catalog first dates):
//     NO2, CO  OFFL from 28 Jun 2018
//     O3       NRTI from 10 Jul 2018 (assets 10-18 Jul missing), OFFL from 8 Sep 2018
//     SO2      NRTI from 10 Jul 2018,                           OFFL from 5 Dec 2018
//   So January-June 2018 does not exist for any gas. The script builds:
//     (a) OBSERVED 2018  = mean of the monthly means Jul-Dec 2018 (real 2018 only)
//     (b) SYNTHETIC 2018 ANNUAL = 12 monthly means, Jul-Dec from 2018 and
//         Jan-Jun from 2019 (the nearest available same months), averaged
//         with equal weight per month so no season dominates.
//   Report (b) as "synthetic annual (Jul 2018-Jun 2019)" and (a) as the
//   strictly-2018 check. Never call (b) "observed 2018".
//
// RESAMPLING
//   Every layer is resampled (bilinear) and reprojected onto the LCZ grid:
//   WGS 84 / UTM 43N (EPSG:32643), 100 m. This makes the layers overlay the
//   LCZ map cell by cell in QGIS with no further processing. Bilinear
//   resampling SMOOTHS the coarse pixels (TROPOMI ~3.5 x 7 km in 2018); it
//   does NOT add real 100 m detail. Native-grid copies are exported too.
//
// =====================================================================


// ---------- 0. STUDY AREA: BHOPAL ----------

// Your existing Bhopal study-area asset
var studyArea = ee.FeatureCollection(
  'projects/seraphic-plexus-492407-m0/assets/Reproject'
);

// Use the boundary geometry for clipping, filtering and exports
var aoi = studyArea.geometry();

// Print study-area information
print('Bhopal Study Area:', studyArea);
print('Number of features:', studyArea.size());
print('Study Area Area (km²):',
  aoi.area(1).divide(1000000)
);
// Check: the LCZ paper reports 411.49 km2 of valid LCZ pixels inside the
// boundary. The printed area should be close to that.

// Display study-area boundary
Map.centerObject(studyArea, 11);

Map.addLayer(
  studyArea.style({
    color: 'cyan',
    fillColor: '00000000',
    width: 2
  }),
  {},
  'Bhopal Study Area Boundary'
);


// ---------- 1. SETTINGS ----------
var CRS = 'EPSG:32643';
var SCALE = 100;                      // LCZ grid, metres
var DRIVE_FOLDER = 'Bhopal_AQ_2018';
var RESAMPLE = 'bilinear';            // or 'bicubic'


// ---------- 2. LCZ 2018 (reference grid) ----------
var lcz = ee.ImageCollection('RUB/RUBCLIM/LCZ/global_lcz_map/latest')
  .mosaic().select('LCZ_Filter').rename('LCZ').clip(aoi);
var lczPalette = ['8c0000','d10000','ff0000','bf4d00','ff6600','ff9955',
  'faee05','bcbcbc','ffccaa','555555','006a00','00aa00','648525',
  'b9db79','000000','fbf7ae','6a6aff'];


// ---------- 3. Sentinel-5P gases: monthly means and annual composites ----------
// Each gas: which collection to use before/after the OFFL start date.
var GASES = {
  CO: {
    nrti: null, offl: 'COPERNICUS/S5P/OFFL/L3_CO', offlStart: '2018-06-28',
    band: 'CO_column_number_density', factor: 1e3, unit: 'mmol_m2',
    vis: {min: 30, max: 50}
  },
  NO2: {
    nrti: null, offl: 'COPERNICUS/S5P/OFFL/L3_NO2', offlStart: '2018-06-28',
    band: 'tropospheric_NO2_column_number_density', factor: 1e6, unit: 'umol_m2',
    vis: {min: 20, max: 120}
  },
  SO2: {
    nrti: 'COPERNICUS/S5P/NRTI/L3_SO2', offl: 'COPERNICUS/S5P/OFFL/L3_SO2', offlStart: '2018-12-05',
    band: 'SO2_column_number_density', factor: 1e6, unit: 'umol_m2',
    vis: {min: 0, max: 300}
  },
  O3: {
    nrti: 'COPERNICUS/S5P/NRTI/L3_O3', offl: 'COPERNICUS/S5P/OFFL/L3_O3', offlStart: '2018-09-08',
    band: 'O3_column_number_density', factor: 2241.15, unit: 'DU',   // 1 DU = 4.4615e-4 mol/m2
    vis: {min: 240, max: 300}
  }
};

// OFFL from its start date onward; NRTI (if any) only before that date.
// Resampling is set on every source image HERE, before averaging: in Earth
// Engine, .resample() has no effect on a composite (mean) image.
function withResample(img) { return img.resample(RESAMPLE); }
function gasCollection(g) {
  var offl = ee.ImageCollection(g.offl).select(g.band).filterDate(g.offlStart, '2030-01-01');
  if (g.nrti === null) return offl.map(withResample);
  var nrti = ee.ImageCollection(g.nrti).select(g.band).filterDate('2018-01-01', g.offlStart);
  return nrti.merge(offl).map(withResample);
}

// Monthly mean for year y, month m (1-12), in final units.
function monthlyMean(col, g, y, m) {
  var start = ee.Date.fromYMD(y, m, 1);
  var sub = col.filterDate(start, start.advance(1, 'month')).filterBounds(aoi);
  // A fully masked dummy image is merged in, so an empty month gives a
  // masked image that simply drops out of the annual mean (no server-side If).
  var empty = ee.Image.constant(0).rename(g.band).toFloat().updateMask(ee.Image.constant(0));
  var img = sub.merge(ee.ImageCollection([empty])).mean().multiply(g.factor);
  return img.rename('v').toFloat()
    .set('year', y).set('month', m).set('n_scenes', sub.size());
}

function composites(name) {
  var g = GASES[name];
  var col = gasCollection(g);

  // (a) observed 2018: Jul-Dec 2018 only
  var obsMonths = ee.ImageCollection([7, 8, 9, 10, 11, 12].map(function (m) {
    return monthlyMean(col, g, 2018, m);
  }));
  // (b) synthetic annual: Jul-Dec 2018 + Jan-Jun 2019
  var synMonths = ee.ImageCollection(
    [1, 2, 3, 4, 5, 6].map(function (m) { return monthlyMean(col, g, 2019, m); })
      .concat([7, 8, 9, 10, 11, 12].map(function (m) { return monthlyMean(col, g, 2018, m); })));

  print(name + ': scenes per month used in the synthetic annual',
    synMonths.aggregate_array('year'), synMonths.aggregate_array('month'),
    synMonths.aggregate_array('n_scenes'));

  var obs = obsMonths.mean().rename(name + '_' + g.unit + '_obs2018JulDec');
  var syn = synMonths.mean().rename(name + '_' + g.unit + '_syn2018annual');
  var nMonths = synMonths.count().rename(name + '_n_months');   // months with data, per pixel
  return {obs: obs.clip(aoi), syn: syn.clip(aoi), nMonths: nMonths.clip(aoi)};
}

var CO  = composites('CO');
var NO2 = composites('NO2');
var SO2 = composites('SO2');
var O3  = composites('O3');


// ---------- 4. PM2.5: satellite-derived surface PM2.5, annual 2018 ----------
// GEE community catalog (Washington University ACAG estimates), ~0.01 deg.
// The catalog page says 2000-2019. Check the version/DOI on the provider's
// page before citing, and check the band name printed below.
var pmCol = ee.ImageCollection('projects/sat-io/open-datasets/GLOBAL-SATELLITE-PM25/ANNUAL');
print('PM2.5 collection (first 3 images, check dates and band name):', pmCol.limit(3));
var pm25_2018 = pmCol.filterDate('2018-01-01', '2019-01-01');
print('PM2.5 images found for 2018 (should be 1):', pm25_2018.size());
var PM25 = ee.Image(pm25_2018.first()).select(0).resample(RESAMPLE)
  .rename('PM25_ugm3_2018').toFloat().clip(aoi);
// If size is 0, the images may not carry dates: print pmCol.aggregate_array('system:index')
// and select the 2018 image by its index instead.


// ---------- 5. Aerosol optical depth (MODIS MAIAC, NASA), full year 2018 ----------
// Mask to best-quality retrievals: AOD_QA bits 8-11 (QA for AOD) == 0000 "best quality".
// Confirm the bit definition on the catalog page before the final run.
function maiacBest(img) {
  var qa = img.select('AOD_QA');
  var best = qa.rightShift(8).bitwiseAnd(15).eq(0);
  return img.select('Optical_Depth_055').updateMask(best).resample(RESAMPLE);
}
var AOD = ee.ImageCollection('MODIS/061/MCD19A2_GRANULES')
  .filterDate('2018-01-01', '2019-01-01').filterBounds(aoi)
  .map(maiacBest).mean().multiply(0.001)
  .rename('AOD550_2018').toFloat().clip(aoi);


// ---------- 6. PM10 ----------
// No gridded PM10 for 2018 is available in Earth Engine at a scale useful
// for one city: CAMS NRT (ECMWF/CAMS/NRT, ~44 km) only carries PM10 from
// July 2021, and a 44 km cell is larger than Bhopal itself.
// Options for the chapter: (1) CPCB / MPPCB station PM10 for Bhopal 2018
// (point data, use as a ground reference); (2) report AOD550_2018 above as
// the particulate layer and say clearly it is AOD, not PM10.
// Nothing is exported as "PM10" by this script on purpose.


// ---------- 7. Resample everything to the LCZ 100 m grid ----------
// Bilinear resampling is already attached to the source images (Section 3-5).
// The 100 m UTM grid is applied by the crs/scale of the statistics and the
// exports below. No .reproject() is used: forcing a reprojection of whole
// multi-month Sentinel-5P composites is what caused
// "Earth Engine memory capacity exceeded" in the map preview.
function toLczGrid(img) {
  return img.clip(aoi);
}

var stack100 = ee.Image.cat([
  toLczGrid(CO.syn),  toLczGrid(CO.obs),
  toLczGrid(NO2.syn), toLczGrid(NO2.obs),
  toLczGrid(SO2.syn), toLczGrid(SO2.obs),
  toLczGrid(O3.syn),  toLczGrid(O3.obs),
  toLczGrid(PM25),
  toLczGrid(AOD)
]);
print('Bands at 100 m:', stack100.bandNames());


// ---------- 8. Map preview ----------
// Layers start switched off: tick one at a time in the Layers panel so the
// map computes only one composite at once.
Map.addLayer(lcz, {min: 1, max: 17, palette: lczPalette}, 'LCZ 2018', true);
var pal = ['black', 'blue', 'purple', 'cyan', 'green', 'yellow', 'red'];
['CO', 'NO2', 'SO2', 'O3'].forEach(function (n) {
  var v = GASES[n].vis;
  var img = {CO: CO, NO2: NO2, SO2: SO2, O3: O3}[n].syn;
  Map.addLayer(toLczGrid(img), {min: v.min, max: v.max, palette: pal}, n + ' synthetic 2018', false);
});
Map.addLayer(toLczGrid(PM25), {min: 30, max: 80, palette: pal}, 'PM2.5 2018', false);
Map.addLayer(toLczGrid(AOD), {min: 0.2, max: 1.0, palette: pal}, 'AOD 2018', false);
// The min/max values above are first guesses: adjust after looking at
// the printed statistics in Section 9.


// ---------- 9. Summary statistics (Console) and per-LCZ table ----------
print('Study-area min/mean/max of every band (100 m):', stack100.reduceRegion({
  reducer: ee.Reducer.minMax().combine({reducer2: ee.Reducer.mean(), sharedInputs: true}),
  geometry: aoi, scale: SCALE, crs: CRS, maxPixels: 1e10, tileScale: 4
}));

// Mean, SD and pixel count of every band in every LCZ class.
// Pixel values come from the resampled grid; class means are therefore
// smoothed estimates, not 100 m measurements.
var bandNames = stack100.bandNames();
var perLcz = ee.FeatureCollection(bandNames.map(function (b) {
  var res = stack100.select([b]).addBands(lcz).reduceRegion({
    reducer: ee.Reducer.mean()
      .combine({reducer2: ee.Reducer.stdDev(), sharedInputs: true})
      .combine({reducer2: ee.Reducer.count(), sharedInputs: true})
      .group({groupField: 1, groupName: 'LCZ'}),
    geometry: aoi, scale: SCALE, crs: CRS, maxPixels: 1e10, tileScale: 4
  });
  return ee.List(res.get('groups')).map(function (gr) {
    return ee.Feature(null, ee.Dictionary(gr).set('variable', b));
  });
}).flatten());
print('Per-LCZ statistics (first 20 rows):', perLcz.limit(20));


// ---------- 10. Export tasks (run each from the Tasks tab) ----------
// 10a. One multi-band GeoTIFF on the LCZ grid (100 m, EPSG:32643)
Export.image.toDrive({
  image: stack100, description: 'Bhopal_AQ_2018_stack_100m', folder: DRIVE_FOLDER,
  fileNamePrefix: 'Bhopal_AQ_2018_stack_100m',
  region: aoi, scale: SCALE, crs: CRS, maxPixels: 1e10
});

// 10b. One GeoTIFF per layer at 100 m (easier to style one by one in QGIS)
var singles = {
  'CO_syn2018_100m': toLczGrid(CO.syn),   'CO_obs2018JulDec_100m': toLczGrid(CO.obs),
  'NO2_syn2018_100m': toLczGrid(NO2.syn), 'NO2_obs2018JulDec_100m': toLczGrid(NO2.obs),
  'SO2_syn2018_100m': toLczGrid(SO2.syn), 'SO2_obs2018JulDec_100m': toLczGrid(SO2.obs),
  'O3_syn2018_100m': toLczGrid(O3.syn),   'O3_obs2018JulDec_100m': toLczGrid(O3.obs),
  'PM25_2018_100m': toLczGrid(PM25),
  'AOD550_2018_100m': toLczGrid(AOD)
};
Object.keys(singles).forEach(function (k) {
  Export.image.toDrive({
    image: singles[k], description: 'Bhopal_' + k, folder: DRIVE_FOLDER,
    fileNamePrefix: 'Bhopal_' + k,
    region: aoi, scale: SCALE, crs: CRS, maxPixels: 1e10
  });
});

// 10c. Native-grid copies (no resampling), to show the true pixel size in
//      the chapter and for any statistic that should not use smoothed values
var natives = {
  'CO_syn2018_native': CO.syn, 'NO2_syn2018_native': NO2.syn,
  'SO2_syn2018_native': SO2.syn, 'O3_syn2018_native': O3.syn,
  'PM25_2018_native': PM25
};
Object.keys(natives).forEach(function (k) {
  Export.image.toDrive({
    image: natives[k], description: 'Bhopal_' + k, folder: DRIVE_FOLDER,
    fileNamePrefix: 'Bhopal_' + k,
    region: aoi, scale: 1113.2, crs: 'EPSG:4326', maxPixels: 1e10
  });
});
Export.image.toDrive({
  image: AOD, description: 'Bhopal_AOD550_2018_native', folder: DRIVE_FOLDER,
  fileNamePrefix: 'Bhopal_AOD550_2018_native',
  region: aoi, scale: 1000, crs: CRS, maxPixels: 1e10
});

// 10d. Months with data per pixel (coverage check for the synthetic annual)
Export.image.toDrive({
  image: ee.Image.cat([CO.nMonths, NO2.nMonths, SO2.nMonths, O3.nMonths]).toFloat(),
  description: 'Bhopal_S5P_months_with_data', folder: DRIVE_FOLDER,
  fileNamePrefix: 'Bhopal_S5P_months_with_data',
  region: aoi, scale: 1113.2, crs: 'EPSG:4326', maxPixels: 1e10
});

// 10e. LCZ 2018 on the same grid, and the per-LCZ statistics table
Export.image.toDrive({
  image: lcz.toByte(), description: 'Bhopal_LCZ_2018_100m', folder: DRIVE_FOLDER,
  fileNamePrefix: 'Bhopal_LCZ_2018_100m',
  region: aoi, scale: SCALE, crs: CRS, maxPixels: 1e10
});
Export.table.toDrive({
  collection: perLcz, description: 'Bhopal_AQ_2018_by_LCZ', folder: DRIVE_FOLDER,
  fileNamePrefix: 'Bhopal_AQ_2018_by_LCZ', fileFormat: 'CSV'
});
