/*
  ================================================================
  CHAPTER II - THE STUDY AREA (Bhopal City)
  Geospatial Analysis of Urban Morphology in Bhopal City, India
  ================================================================
  Generates the physical/environmental background layers typically
  needed for a "Study Area" chapter:
    1. Location / administrative boundary
    2. Topography (elevation)
    3. Slope
    4. Drainage pattern (stream network derived from HydroSHEDS)
    5. Soil texture class
    6. Climate - rainfall (CHIRPS) and land surface temperature (MODIS)
    7. Land cover context (ESA WorldCover)
    8. Population distribution (WorldPop)

  NOTE ON GEOLOGY: There is no reliable global bedrock-geology raster
  in the GEE public data catalog. For the "Geological structure"
  section, digitize/georeference the Geological Survey of India (GSI)
  toposheet or district geology map in QGIS and upload it as an Earth
  Engine asset, then add it the same way studyArea is added below.

  Replace/extend symbology and export scale as needed for print maps.
  ================================================================
*/

// ---------------------------------------------------------------
// 0. STUDY AREA
// ---------------------------------------------------------------
var studyArea = ee.FeatureCollection(
  'projects/seraphic-plexus-492407-m0/assets/Reproject'
);
var studyAreaGeom = studyArea.geometry();

Map.centerObject(studyArea, 10);
Map.addLayer(studyArea, {color: 'black'}, 'Bhopal Study Area Boundary');

// ---------------------------------------------------------------
// 1. LOCATION MAP LAYER (boundary only, styled for a location map)
// ---------------------------------------------------------------
var boundaryOutline = ee.Image().byte().paint({
  featureCollection: studyArea,
  color: 1,
  width: 2
});
Map.addLayer(boundaryOutline, {palette: ['red']}, '1. Location - Boundary Outline');

// ---------------------------------------------------------------
// 2. TOPOGRAPHY - ELEVATION (SRTM 30m)
// ---------------------------------------------------------------
var srtm = ee.Image('USGS/SRTMGL1_003').clip(studyAreaGeom);
var elevation = srtm.select('elevation');

var elevationVis = {
  min: 400,
  max: 600,
  palette: [
    '006633', 'E5FFCC', '662A00', 'D8D8D8', 'F5F5F5'
  ]
};
Map.addLayer(elevation, elevationVis, '2. Topography - Elevation (m)');

// Hillshade for cartographic relief
var hillshade = ee.Terrain.hillshade(elevation);
Map.addLayer(hillshade, {min: 0, max: 255}, '2b. Hillshade', false);

// ---------------------------------------------------------------
// 3. SLOPE (derived from SRTM)
// ---------------------------------------------------------------
var slope = ee.Terrain.slope(srtm);
var slopeVis = {min: 0, max: 25, palette: ['ffffcc', 'a1dab4', '41b6c4', '2c7fb8', '253494']};
Map.addLayer(slope, slopeVis, '3. Slope (degrees)');

// Slope classified into standard morphology-relevant classes
var slopeClasses = ee.Image(0)
  .where(slope.gt(0).and(slope.lte(3)), 1)   // Nearly level
  .where(slope.gt(3).and(slope.lte(8)), 2)   // Gentle
  .where(slope.gt(8).and(slope.lte(15)), 3)  // Moderate
  .where(slope.gt(15), 4)                    // Steep
  .clip(studyAreaGeom)
  .updateMask(slope.mask());
Map.addLayer(slopeClasses,
  {min: 1, max: 4, palette: ['1a9850', '91cf60', 'fc8d59', 'd73027']},
  '3b. Slope Classes', false);

// ---------------------------------------------------------------
// 4. DRAINAGE PATTERN (HydroSHEDS flow accumulation -> stream network)
// ---------------------------------------------------------------
var flowAccum = ee.Image('WWF/HydroSHEDS/15ACC').clip(studyAreaGeom);
var flowDir = ee.Image('WWF/HydroSHEDS/15DIR').clip(studyAreaGeom);

// Threshold flow accumulation to extract a stream network
// (raise/lower threshold to match local drainage density)
var streamThreshold = 200;
var streams = flowAccum.gt(streamThreshold).selfMask();
Map.addLayer(streams, {palette: ['0000FF']}, '4. Drainage Pattern (Streams)');
Map.addLayer(flowAccum, {min: 0, max: 5000, palette: ['ffffff', '0000ff']},
  '4b. Flow Accumulation', false);

// Vectorize streams for a cleaner cartographic drainage-pattern layer
var streamsVector = streams.reduceToVectors({
  geometry: studyAreaGeom,
  scale: 90,
  geometryType: 'polygon',
  eightConnected: true,
  maxPixels: 1e9
});
Map.addLayer(streamsVector, {color: 'blue'}, '4c. Drainage Pattern (Vector)', false);

// ---------------------------------------------------------------
// 5. SOILS (OpenLandMap soil texture class, 0-20 cm depth)
// ---------------------------------------------------------------
var soilTexture = ee.Image('OpenLandMap/SOL/SOL_TEXTURE-CLASS_USDA-TT_M/v02')
  .select('b0')
  .clip(studyAreaGeom);
Map.addLayer(soilTexture,
  {min: 1, max: 12, palette: [
    'd5c36b', 'b96947', '9d3706', 'ae868f', 'f86714', '46d143',
    '368f20', '3e5a14', 'ffd557', 'fff5ba', '2b9151', '166f4d'
  ]},
  '5. Soil Texture Class');

// ---------------------------------------------------------------
// 6. CLIMATE
// ---------------------------------------------------------------
// 6a. Mean annual rainfall (CHIRPS, long-term)
var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY')
  .filterDate('2010-01-01', '2023-01-01')
  .filterBounds(studyAreaGeom);
var annualRainfall = chirps.select('precipitation').sum()
  .divide(13) // approx. mean annual total over the filtered period
  .clip(studyAreaGeom);
Map.addLayer(annualRainfall,
  {min: 800, max: 1600, palette: ['ffffcc', 'a1dab4', '41b6c4', '2c7fb8', '253494']},
  '6a. Climate - Mean Annual Rainfall (mm)');

// 6b. Land Surface Temperature (MODIS, long-term mean, day)
var modisLST = ee.ImageCollection('MODIS/061/MOD11A2')
  .filterDate('2018-01-01', '2023-01-01')
  .filterBounds(studyAreaGeom)
  .select('LST_Day_1km')
  .mean()
  .multiply(0.02).subtract(273.15) // Kelvin -> Celsius
  .clip(studyAreaGeom);
Map.addLayer(modisLST,
  {min: 25, max: 40, palette: ['040274', '30eb5b', 'f9d902', 'ff0000']},
  '6b. Climate - Mean LST (deg C)');

// ---------------------------------------------------------------
// 7. LAND COVER CONTEXT (ESA WorldCover 2021, 10m)
// ---------------------------------------------------------------
var worldCover = ee.ImageCollection('ESA/WorldCover/v200').first()
  .clip(studyAreaGeom);
Map.addLayer(worldCover, {}, '7. Land Cover Context (ESA WorldCover 2021)');

// ---------------------------------------------------------------
// 8. POPULATION DISTRIBUTION (WorldPop, 100m)
// ---------------------------------------------------------------
var worldPop = ee.ImageCollection('WorldPop/GP/100m/pop')
  .filterBounds(studyAreaGeom)
  .filter(ee.Filter.eq('country', 'IND'))
  .filter(ee.Filter.eq('year', 2020))
  .mosaic()
  .clip(studyAreaGeom);
Map.addLayer(worldPop,
  {min: 0, max: 200, palette: ['ffffcc', 'fed976', 'fd8d3c', 'e31a1c', '800026']},
  '8. Population Distribution (2020)');

// ---------------------------------------------------------------
// 9. EXPORTS (uncomment the ones needed, run from the Tasks tab)
// ---------------------------------------------------------------
Export.image.toDrive({
  image: elevation,
  description: 'Bhopal_Elevation_SRTM30m',
  folder: 'Bhopal_StudyArea_Layers',
  region: studyAreaGeom,
  scale: 30,
  maxPixels: 1e9
});

Export.image.toDrive({
  image: slope,
  description: 'Bhopal_Slope_SRTM30m',
  folder: 'Bhopal_StudyArea_Layers',
  region: studyAreaGeom,
  scale: 30,
  maxPixels: 1e9
});

Export.image.toDrive({
  image: soilTexture,
  description: 'Bhopal_SoilTextureClass',
  folder: 'Bhopal_StudyArea_Layers',
  region: studyAreaGeom,
  scale: 250,
  maxPixels: 1e9
});

Export.image.toDrive({
  image: annualRainfall,
  description: 'Bhopal_MeanAnnualRainfall_CHIRPS',
  folder: 'Bhopal_StudyArea_Layers',
  region: studyAreaGeom,
  scale: 5000,
  maxPixels: 1e9
});

Export.image.toDrive({
  image: modisLST,
  description: 'Bhopal_MeanLST_MODIS',
  folder: 'Bhopal_StudyArea_Layers',
  region: studyAreaGeom,
  scale: 1000,
  maxPixels: 1e9
});

Export.image.toDrive({
  image: worldCover,
  description: 'Bhopal_LandCover_ESAWorldCover',
  folder: 'Bhopal_StudyArea_Layers',
  region: studyAreaGeom,
  scale: 10,
  maxPixels: 1e9
});

Export.image.toDrive({
  image: worldPop,
  description: 'Bhopal_Population_WorldPop2020',
  folder: 'Bhopal_StudyArea_Layers',
  region: studyAreaGeom,
  scale: 100,
  maxPixels: 1e9
});

Export.table.toDrive({
  collection: streamsVector,
  description: 'Bhopal_DrainagePattern_Vector',
  folder: 'Bhopal_StudyArea_Layers',
  fileFormat: 'SHP'
});
