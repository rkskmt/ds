/* Lecture index as a scatter plot: each category of index.qmd is a cluster of
   dots, its lectures are the large numbered points inside.

   Only the Markdown list decides what is shown. Adding a lecture or a category
   there is enough: positions come from the measured size of the labels, and the
   small dots from a fixed pseudo-random sequence, so the picture is the same on
   every visit.

   The pointer is a new data point: it is joined to its K nearest dots and takes
   the color most of them have (k-NN). */
(function () {
  'use strict';

  var MIN_WIDTH = 900;        // narrower: leave the page to the theme's layout
  var MIN_HEIGHT = 470;
  var DOTS = 130;             // small dots per cluster
  var K = 5;
  var COLORS = 5;             // --c1 … --c5 in cluster-index.css
  var LEVEL = [0.37, 0.63];    // height of the cluster centers, in turn
  var TILT = [-20, 14, -10, 18];   // degrees, in turn
  var SVG_NS = 'http://www.w3.org/2000/svg';

  function el(name, attributes, parent) {
    var node = document.createElementNS(SVG_NS, name);
    Object.keys(attributes).forEach(function (key) { node.setAttribute(key, attributes[key]); });
    if (parent) parent.appendChild(node);
    return node;
  }

  function random(seed) {     // mulberry32
    return function () {
      seed = (seed + 0x6D2B79F5) | 0;
      var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function clamp(value, low, high) { return Math.max(low, Math.min(high, value)); }

  function setUp(root) {
    var clusters = Array.prototype.filter.call(root.querySelectorAll(':scope > .lec-group'), function (group) {
      return !group.querySelector('.grid.app');
    }).map(function (group, i) {
      var cluster = { name: group.querySelector('.sec'), items: Array.prototype.slice.call(group.querySelectorAll('.grid li > a')),
                      color: 'var(--c' + (i % COLORS + 1) + ')' };
      cluster.name.classList.add('cluster-name');
      cluster.items.forEach(function (item) { item.classList.add('cluster-item'); });
      group.style.setProperty('--c', cluster.color);
      return cluster;
    });
    var svg = el('svg', { 'class': 'cluster-plot', 'aria-hidden': 'true' });
    root.insertBefore(svg, root.firstChild);
    var dots = [];
    var probe = null;
    var drawnFor = '';

    function place(width, height) {
      var column = width / clusters.length;
      clusters.forEach(function (c, i) {
        var sizes = c.items.map(function (item) { return { w: item.offsetWidth, h: item.offsetHeight }; });
        var shift = Math.min(74, column * 0.16);
        var labels = sizes.reduce(function (sum, s) { return sum + s.h; }, 0);
        var gap = clamp((height * 0.4 - labels) / sizes.length, 30, 58);
        var tall = labels + gap * (sizes.length - 1);
        var wide = Math.max.apply(null, sizes.map(function (s) { return s.w; })) + (sizes.length > 1 ? shift : 0);
        var title = { w: c.name.offsetWidth, h: c.name.offsetHeight };
        c.rx = Math.max(Math.min(wide / 2 + 62, column * 0.56), column * 0.5);
        c.ry = Math.min(Math.max(tall / 2 + 60, c.rx * 0.68), height / 2 - title.h);
        c.tilt = TILT[i % TILT.length] * Math.PI / 180;
        c.x = clamp(column * (i + 0.5), wide / 2 + 14, width - wide / 2 - 14);
        c.y = clamp(height * (clusters.length > 1 ? LEVEL[i % LEVEL.length] : 0.5), c.ry + title.h + 8, height - c.ry - 6);
        c.boxes = [];
        var y = c.y - tall / 2;
        c.items.forEach(function (item, j) {
          var x = c.x - wide / 2 + (j % 2 ? shift : 0);
          item.style.left = x + 'px';
          item.style.top = y + 'px';
          c.boxes.push([x - 7, y - 7, x + sizes[j].w + 7, y + sizes[j].h + 7]);
          y += sizes[j].h + gap;
        });
        var left = clamp(c.x - title.w / 2, 0, width - title.w);
        var top = Math.max(4, c.y - tall / 2 - title.h - 26);
        c.name.style.left = left + 'px';
        c.name.style.top = top + 'px';
        c.boxes.push([left, top - 3, left + title.w, top + title.h + 3]);
      });
    }

    function draw(width, height) {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      dots = [];
      probe = null;
      focus(null);            // the highlighted layer is gone with the old drawing
      svg.setAttribute('width', width);
      svg.setAttribute('height', height);
      var step = 64;
      for (var gx = step; gx < width; gx += step) el('path', { 'class': 'grid-line', d: 'M' + gx + ' 0V' + height }, svg);
      for (var gy = height - step; gy > 0; gy -= step) el('path', { 'class': 'grid-line', d: 'M0 ' + gy + 'H' + width }, svg);
      el('path', { 'class': 'axis', d: 'M1 0V' + (height - 1) + 'H' + width }, svg);

      var taken = [];
      clusters.forEach(function (c) { taken = taken.concat(c.boxes); });
      clusters.forEach(function (c, i) {
        c.layer = el('g', { 'class': 'cluster-group', style: '--c:' + c.color }, svg);
        [1, 0.62].forEach(function (size) {      // two contours of the cloud
          el('ellipse', { 'class': 'area', rx: c.rx * size, ry: c.ry * size,
                          transform: 'translate(' + c.x + ' ' + c.y + ') rotate(' + TILT[i % TILT.length] + ')' }, c.layer);
        });
        var next = random(i + 1);
        for (var made = 0, tries = 0; made < DOTS && tries < DOTS * 40; tries++) {
          var r = Math.sqrt(-2 * Math.log(1 - next()));      // Box-Muller: a normal cloud
          var angle = 2 * Math.PI * next();
          var u = r * Math.cos(angle) * c.rx * 0.48;
          var v = r * Math.sin(angle) * c.ry * 0.48;
          var x = c.x + u * Math.cos(c.tilt) - v * Math.sin(c.tilt);
          var y = c.y + u * Math.sin(c.tilt) + v * Math.cos(c.tilt);
          var free = x > 8 && x < width - 8 && y > 8 && y < height - 8 && !taken.some(function (b) {
            return x > b[0] && x < b[2] && y > b[1] && y < b[3];
          });
          if (!free) continue;
          dots.push({ x: x, y: y, c: i, node: el('circle', { 'class': 'dot', cx: x.toFixed(1), cy: y.toFixed(1), r: 4 }, c.layer) });
          made++;
        }
      });
      el('text', { 'class': 'note', x: 12, y: height - 12 }, svg).textContent =
        'カーソルの色は、近い' + K + '点の多数決で決まる（k-NN）';
    }

    function forget() {
      if (!probe) return;
      probe.layer.remove();
      probe.near.forEach(function (d) { d.node.classList.remove('near'); });
      probe = null;
    }

    function classify(x, y) {
      forget();
      var near = dots.map(function (d) { return { d: d, r: (d.x - x) * (d.x - x) + (d.y - y) * (d.y - y) }; })
        .sort(function (a, b) { return a.r - b.r; }).slice(0, K).map(function (n) { return n.d; });
      var votes = clusters.map(function () { return 0; });
      near.forEach(function (d) { votes[d.c]++; });
      var top = Math.max.apply(null, votes);
      // On a tie the closest dot among the tied clusters decides.
      var winner = near.filter(function (d) { return votes[d.c] === top; })[0].c;
      var layer = el('g', {}, svg);
      near.forEach(function (d) {
        el('path', { 'class': 'link', style: '--c:' + clusters[d.c].color, d: 'M' + x + ' ' + y + 'L' + d.x + ' ' + d.y }, layer);
        d.node.classList.add('near');
      });
      el('circle', { 'class': 'probe', style: '--c:' + clusters[winner].color, cx: x, cy: y, r: 10 }, layer);
      probe = { layer: layer, near: near };
    }

    function focus(item) {
      root.classList.toggle('has-focus', !!item);
      clusters.forEach(function (c) {
        if (c.layer) c.layer.classList.toggle('in-focus', c.items.indexOf(item) >= 0);
      });
    }

    function layOut() {
      var width = root.clientWidth;
      if (!width) return;     // hidden
      if (width < MIN_WIDTH) {
        if (root.classList.contains('cluster-on')) {
          root.classList.remove('cluster-on');
          root.style.paddingTop = '';
          forget();
          focus(null);
          drawnFor = '';
        }
        return;
      }
      root.classList.add('cluster-on');
      root.style.setProperty('--item-max', Math.min(240, Math.round(width / clusters.length * 0.8)) + 'px');
      var need = Math.max.apply(null, clusters.map(function (c) {
        return c.items.reduce(function (sum, item) { return sum + item.offsetHeight + 30; }, 0) + 170;
      }));
      var scale = root.getBoundingClientRect().width / root.offsetWidth;
      var room = (window.innerHeight - root.getBoundingClientRect().top) / scale - 34;
      var height = Math.round(Math.max(MIN_HEIGHT, need, Math.min(room, 760)));
      var key = width + 'x' + height + ':' + clusters.map(function (c) {
        return c.items.map(function (item) { return item.offsetWidth + ',' + item.offsetHeight; }).join(' ');
      }).join('|');
      if (key === drawnFor) return;
      drawnFor = key;
      root.style.paddingTop = height + 'px';
      place(width, height);
      draw(width, height);
    }

    root.addEventListener('pointermove', function (e) {
      if (!root.classList.contains('cluster-on') || e.pointerType === 'touch') return;
      if (e.target.closest('a')) { forget(); return; }
      var box = svg.getBoundingClientRect();
      var scale = box.width / svg.clientWidth;
      var x = (e.clientX - box.left) / scale, y = (e.clientY - box.top) / scale;
      if (x < 0 || y < 0 || x > svg.clientWidth || y > svg.clientHeight) forget();
      else classify(x, y);
    });
    root.addEventListener('pointerleave', forget);
    ['mouseover', 'focusin'].forEach(function (type) {
      root.addEventListener(type, function (e) { focus(e.target.closest('a.cluster-item')); });
    });
    ['mouseleave', 'focusout'].forEach(function (type) {
      root.addEventListener(type, function () { focus(null); });
    });
    window.addEventListener('pagehide', function () { forget(); focus(null); });

    new ResizeObserver(layOut).observe(root);
    window.addEventListener('resize', layOut);
    document.fonts.ready.then(layOut);
  }

  document.querySelectorAll('.lectures.cluster').forEach(setUp);
})();
