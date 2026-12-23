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

  var PLOT = '(min-width: 720px)';   // a narrower window (a phone) gets the cards
  var SIDE_BY_SIDE = 215;     // width a cluster needs in a single row, labels wrapped
  var COLUMN = 300;           // width of a cluster once there are several rows
  var GAP = 24;               // between two lectures of a cluster, at least
  var STAGGER = 90;           // extra height that lets neighbors stand at two levels
  var DOTS = 130;             // small dots in a large cluster
  var K = 5;
  var COLORS = 6;             // --c1 … --c6 in cluster-index.css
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

  // The normal cloud all dots come from: distance and angle from the center.
  function cloud(next) {      // Box-Muller
    return { r: Math.sqrt(-2 * Math.log(1 - next())), angle: 2 * Math.PI * next() };
  }

  // "title<br>（subject）" in index.qmd: the subject becomes a line of its own
  // without the brackets.
  function splitTopic(item) {
    var br = item.querySelector('br');
    if (!br) return;
    var topic = document.createElement('span');
    topic.className = 'topic';
    topic.textContent = item.textContent.slice(br.previousSibling.textContent.length).trim().replace(/^（(.+)）$/, '$1');
    var title = document.createElement('span');
    title.append(br.previousSibling, topic);
    item.replaceChildren(title);
  }

  // Dots on the band of a card in the list.
  function bandDots(name, i) {
    var svg = el('svg', { 'class': 'band-dots', viewBox: '0 0 150 46', preserveAspectRatio: 'xMaxYMid slice', 'aria-hidden': 'true' }, name);
    var next = random(i + 11);
    for (var k = 0; k < 34; k++) {
      var p = cloud(next);
      el('circle', { cx: (92 + p.r * Math.cos(p.angle) * 27).toFixed(1), cy: (23 + p.r * Math.sin(p.angle) * 12).toFixed(1), r: 2.6 }, svg);
    }
  }

  function setUp(root) {
    var clusters = Array.prototype.filter.call(root.querySelectorAll(':scope > .lec-group'), function (group) {
      return !group.querySelector('.grid.app');
    }).map(function (group, i) {
      var cluster = { name: group.querySelector('.sec'), items: Array.prototype.slice.call(group.querySelectorAll('.grid li > a')),
                      color: 'var(--c' + (i % COLORS + 1) + ')' };
      cluster.name.classList.add('cluster-name');
      cluster.items.forEach(function (item) {
        item.classList.add('cluster-item');
        splitTopic(item);
      });
      group.classList.add('cluster-card');
      group.style.setProperty('--c', cluster.color);
      bandDots(cluster.name, i);
      return cluster;
    });
    var svg = el('svg', { 'class': 'cluster-plot', 'aria-hidden': 'true' });
    root.insertBefore(svg, root.firstChild);
    var dots = [];
    var probe = null;
    var drawnFor = '';
    var wide = window.matchMedia(PLOT);

    // Clusters stand side by side while each has room for its labels, otherwise
    // in rows. Returns the rows with the height each of them needs.
    function rowsFor(width) {
      var n = clusters.length;
      var columns = width / n >= SIDE_BY_SIDE ? n : Math.max(1, Math.floor(width / COLUMN));
      var rows = [];
      for (var i = 0; i < n; i += columns) rows.push({ clusters: clusters.slice(i, i + columns) });
      return rows;
    }

    function measure(rows, width) {
      rows.forEach(function (row) {
        row.column = width / row.clusters.length;
        row.clusters.forEach(function (c) {
          c.items.forEach(function (item) {
            item.style.setProperty('--item-max', Math.min(240, Math.round(row.column * 0.8)) + 'px');
          });
        });
        row.need = Math.max.apply(null, row.clusters.map(function (c) {
          c.sizes = c.items.map(function (item) { return { w: item.offsetWidth, h: item.offsetHeight }; });
          c.title = { w: c.name.offsetWidth, h: c.name.offsetHeight };
          c.labels = c.sizes.reduce(function (sum, s) { return sum + s.h; }, 0);
          return c.labels + GAP * (c.sizes.length - 1) + c.title.h + 100;
        }));
      });
    }

    function place(rows, width, height) {
      var needed = rows.reduce(function (sum, row) { return sum + row.need; }, 0);
      var top = 0, index = 0;
      rows.forEach(function (row) {
        var tallRow = row.need + (height - needed) / rows.length;
        row.clusters.forEach(function (c, i) {
          var many = c.sizes.length > 1;
          var shift = many ? Math.min(74, row.column * 0.14) : 0;
          var gap = clamp((tallRow * 0.4 - c.labels) / c.sizes.length, GAP, 58);
          var tall = c.labels + gap * (c.sizes.length - 1);
          var wide = Math.max.apply(null, c.sizes.map(function (s) { return s.w; })) + shift;
          c.rx = clamp(Math.min(wide / 2 + 62, row.column * 0.56), row.column * 0.5, 270);
          c.ry = Math.max(tall / 2 + 50, Math.min(c.rx * 0.68, tallRow / 2 - 10));
          c.tilt = TILT[index++ % TILT.length];
          c.x = clamp(row.column * (i + 0.5), wide / 2 + 14, width - wide / 2 - 14);
          c.y = top + clamp(tallRow * (row.clusters.length > 1 ? LEVEL[i % LEVEL.length] : 0.52),
            tall / 2 + c.title.h + 34, tallRow - tall / 2 - 40);
          c.boxes = [];
          var y = c.y - tall / 2;
          c.items.forEach(function (item, j) {
            var x = c.x - wide / 2 + (j % 2 ? shift : 0);
            item.style.left = x + 'px';
            item.style.top = y + 'px';
            c.boxes.push([x - 7, y - 7, x + c.sizes[j].w + 7, y + c.sizes[j].h + 7]);
            y += c.sizes[j].h + gap;
          });
          var nameLeft = clamp(c.x - c.title.w / 2, 4, width - c.title.w - 4);
          var nameTop = c.y - tall / 2 - c.title.h - 26;
          c.name.style.left = nameLeft + 'px';
          c.name.style.top = nameTop + 'px';
          c.boxes.push([nameLeft, nameTop - 3, nameLeft + c.title.w, nameTop + c.title.h + 3]);
        });
        top += tallRow;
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

      var taken = [[0, height - 34, 330, height]];     // the note
      clusters.forEach(function (c) { taken = taken.concat(c.boxes); });
      clusters.forEach(function (c, i) {
        c.layer = el('g', { 'class': 'cluster-group', style: '--c:' + c.color }, svg);
        [1, 0.62].forEach(function (size) {      // two contours of the cloud
          el('ellipse', { 'class': 'area', rx: c.rx * size, ry: c.ry * size,
                          transform: 'translate(' + c.x + ' ' + c.y + ') rotate(' + c.tilt + ')' }, c.layer);
        });
        var next = random(i + 1);
        var tilt = c.tilt * Math.PI / 180;
        var count = Math.round(clamp(c.rx * c.ry / 300, 50, DOTS));
        for (var made = 0, tries = 0; made < count && tries < count * 40; tries++) {
          var p = cloud(next);
          var u = p.r * Math.cos(p.angle) * c.rx * 0.48;
          var v = p.r * Math.sin(p.angle) * c.ry * 0.48;
          var x = c.x + u * Math.cos(tilt) - v * Math.sin(tilt);
          var y = c.y + u * Math.sin(tilt) + v * Math.cos(tilt);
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

    function showList() {
      if (!root.classList.contains('cluster-on')) return;
      root.classList.remove('cluster-on', 'compact');
      root.style.paddingTop = '';
      clusters.forEach(function (c) {     // the coordinates of the plot
        c.items.concat(c.name).forEach(function (node) {
          ['left', 'top', '--item-max'].forEach(function (key) { node.style.removeProperty(key); });
        });
      });
      forget();
      focus(null);
      drawnFor = '';
    }

    function layOut() {
      var width = root.clientWidth;
      if (!width) return;     // hidden
      if (!wide.matches) { showList(); return; }
      var rows = rowsFor(width);
      root.classList.add('cluster-on');
      root.classList.toggle('compact', width / rows[0].clusters.length < COLUMN);
      measure(rows, width);
      var needed = rows.reduce(function (sum, row) { return sum + row.need; }, 0) + (rows.length === 1 ? STAGGER : 0);
      var scale = root.getBoundingClientRect().width / root.offsetWidth;
      var room = (window.innerHeight - root.getBoundingClientRect().top) / scale - 34;
      var height = Math.round(Math.max(needed, Math.min(room, 760)));
      var key = width + 'x' + height + ':' + clusters.map(function (c) { return JSON.stringify(c.sizes); }).join('|');
      if (key === drawnFor) return;
      drawnFor = key;
      root.style.paddingTop = height + 'px';
      place(rows, width, height);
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
    wide.addEventListener('change', layOut);
    document.fonts.ready.then(layOut);
  }

  setUp(document.getElementById('lecture-map'));
})();
