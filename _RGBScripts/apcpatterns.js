/*
  APC Patterns: color patterns for the APC grid show that QLC+ has no built-in script for.
  Install: run install.bat (Windows) or copy this file to ~/.qlcplus/rgbscripts (Linux / Raspberry Pi).

  Roll          Color 2 block (half the width) rolls one pixel per step over Color 1.
  White accent  All white on step 1, Color 1 on steps 2-4 (one step per beat = white on beat 1 of each bar).
*/

// Development tool access
var testAlgo;

(function() {
  var algo = new Object;
  algo.apiVersion = 3;
  algo.name = "APC Patterns";
  algo.author = "QLC4 project";
  algo.acceptColors = 2;
  algo.properties = new Array();

  algo.pattern = 0;
  var PATTERNS = ["Roll", "White accent"];
  algo.properties.push("name:pattern|type:list|display:Pattern|values:" + PATTERNS.join(",") +
    "|write:setPattern|read:getPattern");
  algo.setPattern = function(v) {
    var i = PATTERNS.indexOf(v);
    algo.pattern = (i < 0) ? 0 : i;
  };
  algo.getPattern = function() { return PATTERNS[algo.pattern]; };

  var colors = [0xff0000, 0x4c0000];
  algo.rgbMapSetColors = function(raw) {
    if (!Array.isArray(raw)) return;
    for (var i = 0; i < 2; i++) colors[i] = (i < raw.length && raw[i]) ? raw[i] : 0;
  };

  algo.rgbMapStepCount = function(width, height) {
    return (algo.pattern === 0) ? width : 4;
  };

  algo.rgbMap = function(width, height, rgb, step) {
    var map = new Array(height);
    var half = Math.max(1, Math.floor(width / 2));
    for (var y = 0; y < height; y++) {
      map[y] = new Array(width);
      for (var x = 0; x < width; x++) {
        if (algo.pattern === 0) {
          map[y][x] = (((x - step) % width + width) % width < half) ? colors[1] : colors[0];
        } else {
          map[y][x] = (step === 0) ? 0xffffff : colors[0];
        }
      }
    }
    return map;
  };

  testAlgo = algo;
  return algo;
})();
