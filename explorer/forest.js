/* Random forest for regression. Used by bakery.html and, through node, by
   tools/bakery_results.js, so the numbers on the slides are the ones the page
   shows. The random numbers come from a fixed sequence: the same settings give
   the same forest on every device.

   A tree is a nested object {f, t, yes, no}: feature f less than t? A leaf is
   the mean of its days. */
(function (root) {
  'use strict';

  var MIN_LEAF = 5;           // days a leaf holds at least

  function random(seed) {     // mulberry32
    return function () {
      seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function mean(rows, y) {
    var sum = 0;
    for (var i = 0; i < rows.length; i++) sum += y[rows[i]];
    return sum / rows.length;
  }

  // The split that lowers the squared error most: nL nR / n (meanL - meanR)^2.
  function bestSplit(rows, X, y, features) {
    var best = null, n = rows.length;
    features.forEach(function (f) {
      var order = rows.slice().sort(function (a, b) { return X[a][f] - X[b][f] || a - b; });
      var total = 0, left = 0;
      for (var i = 0; i < n; i++) total += y[order[i]];
      for (var k = 1; k < n; k++) {
        left += y[order[k - 1]];
        if (k < MIN_LEAF || n - k < MIN_LEAF) continue;
        var a = X[order[k - 1]][f], b = X[order[k]][f];
        if (a === b) continue;
        var gap = left / k - (total - left) / (n - k);
        var gain = k * (n - k) / n * gap * gap;
        if (gain > 1e-9 && (!best || gain > best.gain + 1e-9)) best = { gain: gain, f: f, t: (a + b) / 2 };
      }
    });
    return best;
  }

  function grow(rows, X, y, depth, pick) {
    var split = depth > 0 && rows.length >= 2 * MIN_LEAF ? bestSplit(rows, X, y, pick()) : null;
    if (!split) return mean(rows, y);
    var yes = [], no = [];
    rows.forEach(function (i) { (X[i][split.f] < split.t ? yes : no).push(i); });
    return { f: split.f, t: split.t, yes: grow(yes, X, y, depth - 1, pick), no: grow(no, X, y, depth - 1, pick) };
  }

  /* X: rows of features, y: values, options: depth (Infinity: no limit), trees, seed.
     One tree is grown on all rows with all features. With more, each tree gets
     rows drawn with replacement and, at every question, half of the features. */
  function forest(X, y, options) {
    var next = random(options.seed || 1);
    var width = X[0].length, half = Math.ceil(width / 2);
    var all = Array.from({ length: width }, function (_, f) { return f; });
    var one = options.trees === 1;
    function pick() {
      if (one) return all;
      var pool = all.slice(), chosen = [];
      while (chosen.length < half) chosen.push(pool.splice(Math.floor(next() * pool.length), 1)[0]);
      return chosen;
    }
    var trees = [];
    for (var k = 0; k < options.trees; k++) {
      var rows = y.map(function (_, i) { return one ? i : Math.floor(next() * y.length); });
      trees.push(grow(rows, X, y, options.depth, pick));
    }
    return trees;
  }

  function predictTree(tree, x) {
    while (typeof tree === 'object') tree = x[tree.f] < tree.t ? tree.yes : tree.no;
    return tree;
  }

  function predict(trees, x) {
    return trees.reduce(function (sum, tree) { return sum + predictTree(tree, x); }, 0) / trees.length;
  }

  function error(guess, actual) {     // mean absolute error
    return guess.reduce(function (sum, g, i) { return sum + Math.abs(g - actual[i]); }, 0) / guess.length;
  }

  var api = { forest: forest, predict: predict, predictTree: predictTree, error: error };
  if (typeof module !== 'undefined') module.exports = api;
  else root.Forest = api;
})(this);
