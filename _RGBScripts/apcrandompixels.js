/*
  APC Random pixels: every step one random pixel becomes Color 1, Color 2 or off. Runs as long as the matrix runs.

  Why this works on QLC+ 4.14.1: that version renders scripts that receive their colors through
  rgbMapSetColors (API 3) black. This script uses API 2 and only reads the step color QLC+ passes in.
  With 2 steps QLC+ passes Color 1 on even steps and Color 2 on odd steps, so the script learns both
  colors from the step color and keeps a choice (1, 2 or off) per pixel. A palette change shows on
  every lit pixel within two steps.

  Install: run install.bat (Windows) or copy this file to ~/.qlcplus/rgbscripts, then restart QLC+.
*/

// Development tool access
var testAlgo;

(function() {
  var algo = new Object;
  algo.apiVersion = 2;
  algo.name = "APC Random pixels";
  algo.author = "QLC4 project";
  algo.acceptColors = 2;
  algo.properties = new Array();

  var color = [0, 0];   // learned from the step color
  var choice = [];      // per pixel: 0 off, 1 Color 1, 2 Color 2

  algo.rgbMapStepCount = function(width, height) {
    return 2;
  };

  algo.rgbMap = function(width, height, rgb, step) {
    var n = width * height;
    if (choice.length !== n) {
      choice = [];
      for (var i = 0; i < n; i++) choice.push(0);
    }
    color[step % 2] = rgb;
    choice[Math.floor(Math.random() * n)] = Math.floor(Math.random() * 3);
    var map = new Array(height);
    for (var y = 0; y < height; y++) {
      map[y] = new Array(width);
      for (var x = 0; x < width; x++) {
        var c = choice[y * width + x];
        map[y][x] = (c === 0) ? 0 : color[c - 1];
      }
    }
    return map;
  };

  testAlgo = algo;
  return algo;
})();
