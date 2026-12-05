// Draw a rectangle in the Earth Engine Code Editor and keep its name "geometry".
var area = geometry;
var scenes = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
  .filterBounds(area).filterDate('2023-01-01', '2026-01-01')
  .filter(ee.Filter.eq('PROCESSING_LEVEL', 'L2SP'));
Map.centerObject(area);
print('Available scenes', scenes.size());

var samples = scenes.map(function(image) {
  var good = image.select('QA_PIXEL').bitwiseAnd(63).eq(0)
    .and(image.select('QA_RADSAT').eq(0));
  var features = image.select(['SR_B4', 'SR_B5', 'SR_B6'], ['red', 'nir', 'swir'])
    .multiply(0.0000275).subtract(0.2);
  var lst = image.select('ST_B10').multiply(0.00341802).add(149 - 273.15).rename('lst_c');
  return features.addBands(lst).updateMask(good)
    .sample({region: area, scale: 100, numPixels: 500, seed: 42, tileScale: 4})
    .map(function(row) { return row.set('date', image.date().format('YYYY-MM-dd')); });
}).flatten();
Export.table.toDrive({collection: samples, description: 'urbanheat_area', fileFormat: 'CSV',
  selectors: ['date', 'red', 'nir', 'swir', 'lst_c']});
