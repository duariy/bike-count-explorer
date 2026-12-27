/* Bike count explorer: the page. All the sums were done in Python at build time and
   live in data/rides.js, so this only has to draw them and follow the slider. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var D = RIDES;   /* data/rides.js */
  var BANDS = Object.keys(D.curve).map(Number).sort(function (a, b) { return a - b; });
  var LOW = BANDS[0], HIGH = BANDS[BANDS.length - 1];
  var MAX = Math.max.apply(null, BANDS.map(function (b) { return D.curve[b]; }));
  var scored = D.counters.filter(function (c) { return c.kept !== null; });
  var BIGGEST = Math.max.apply(null, scored.map(function (c) {
    return Math.max.apply(null, Object.keys(c.curve).map(function (k) { return c.curve[k]; }));
  }));

  var fmt = function (n) { return Math.round(n).toLocaleString('en-CA'); };
  var sign = function (t) { return (t > 0 ? '+' : t < 0 ? '\u2212' : '') + Math.abs(t); };
  var label = function (t) { return t >= HIGH ? sign(t) + ' and up' : sign(t) + ' to ' + sign(t + 5); };

  /* How well a counter holds up: amber keeps its riders, ice empties out. */
  function hold(k) {
    /* Scaled against the best few rather than the single best, so the middle
       of the pack is still told apart instead of all washing out to one grey. */
    var sortd = scored.map(function (c) { return c.kept; }).sort(function (a, b) { return b - a; });
    var top = sortd[Math.min(3, sortd.length - 1)];
    var f = Math.pow(Math.min(k / top, 1), 0.8);
    return 'rgb(' + [Math.round(168 + (224 - 168) * f), Math.round(200 + (128 - 200) * f),
                     Math.round(230 + (58 - 230) * f)].join(',') + ')';
  }

  /* Warm amber through pale grey to cold blue. */
  function colour(t) {
    var stops = [[-35, 47, 95, 158], [-10, 143, 179, 216], [0, 199, 211, 227],
                 [10, 233, 199, 156], [25, 224, 128, 58]];
    for (var i = 1; i < stops.length; i++) {
      if (t <= stops[i][0]) {
        var a = stops[i - 1], b = stops[i], k = (t - a[0]) / (b[0] - a[0]);
        return 'rgb(' + [1, 2, 3].map(function (j) {
          return Math.round(a[j] + (b[j] - a[j]) * k);
        }).join(',') + ')';
      }
    }
    return 'rgb(224,128,58)';
  }

  /* What one counter sees at a band. Thin bands were dropped in Python, so fall
     back to the nearest band it does have rather than inventing a number. */
  function at(counter, band) {
    if (counter.curve[band] !== undefined) return counter.curve[band];
    var near = null, gap = Infinity;
    for (var k in counter.curve) {
      var d = Math.abs(Number(k) - band);
      if (d < gap) { gap = d; near = counter.curve[k]; }
    }
    return gap <= 10 ? near : null;
  }

  /* ---- the map ------------------------------------------------------- */
  var map = $('map'), W = 560, H = 520, pad = 34;
  var lats = scored.map(function (c) { return c.lat; });
  var lons = scored.map(function (c) { return c.lon; });
  var la0 = Math.min.apply(null, lats), la1 = Math.max.apply(null, lats);
  var lo0 = Math.min.apply(null, lons), lo1 = Math.max.apply(null, lons);
  var X = function (lon) { return pad + (lon - lo0) / (lo1 - lo0) * (W - pad * 2); };
  var Y = function (lat) { return H - pad - (lat - la0) / (la1 - la0) * (H - pad * 2); };
  var ns = 'http://www.w3.org/2000/svg';
  var dots = scored.map(function (c) {
    var el = document.createElementNS(ns, 'circle');
    el.setAttribute('cx', X(c.lon).toFixed(1));
    el.setAttribute('cy', Y(c.lat).toFixed(1));
    el.setAttribute('r', 3);
    var t = document.createElementNS(ns, 'title');
    el.appendChild(t);
    map.appendChild(el);
    return { el: el, title: t, c: c };
  });

  /* ---- the curve ----------------------------------------------------- */
  var rows = BANDS.slice().reverse().map(function (b) {
    var row = document.createElement('div');
    row.className = 'row';
    row.dataset.band = b;
    row.innerHTML = '<span>' + sign(b) + '</span><i class="bar"></i><b>' + fmt(D.curve[b]) + '</b>';
    var bar = row.querySelector('.bar');
    bar.style.width = (D.curve[b] / MAX * 100).toFixed(1) + '%';
    bar.style.setProperty('--c', colour(b));
    $('bars').appendChild(row);
    return row;
  });

  /* ---- the routes ---------------------------------------------------- */
  var best = Math.max.apply(null, scored.map(function (c) { return c.kept; }));
  var body = document.querySelector('#routes tbody');
  var ranked = scored.slice().sort(function (a, b) { return b.kept - a.kept; });
  var trs = ranked.map(function (c) {
    var tr = document.createElement('tr');
    tr.innerHTML = '<td>' + c.name + '</td><td>' + fmt(c.warm) + '</td><td>' + fmt(c.cold) +
      '</td><td><span class="pct"><i></i><b>' + Math.round(c.kept * 100) + '%</b></span></td>';
    tr.querySelector('.pct i').style.width = (c.kept / best * 46 + 2).toFixed(1) + 'px';
    body.appendChild(tr);
    return { tr: tr, c: c };
  });

  /* ---- the slider ---------------------------------------------------- */
  BANDS.slice().forEach(function (b) {
    var li = document.createElement('li');
    li.textContent = sign(b);
    li.dataset.band = b;
    $('ticks').appendChild(li);
  });

  function show(band) {
    var col = colour(band);
    document.documentElement.style.setProperty('--c', col);
    $('tempOut').textContent = sign(band);
    $('tempNote').textContent = band >= HIGH ? 'and warmer' : band <= LOW ? 'and colder' : 'to ' + sign(band + 5);
    $('totalOut').textContent = fmt(D.curve[band]);
    $('shareOut').textContent = band >= HIGH ? '' :
      '(' + Math.round(D.curve[band] / MAX * 100) + '% of the busiest weather)';

    /* One scale for every temperature, so the circles really do shrink as it
       gets colder instead of being re-stretched to fill the map each time. */
    dots.forEach(function (d) {
      var v = at(d.c, band);
      d.el.setAttribute('r', v === null ? 2 : (1.6 + Math.sqrt(v / BIGGEST) * 21).toFixed(1));
      d.el.setAttribute('fill', v === null ? '#dde3ec' : hold(d.c.kept));
      d.el.setAttribute('fill-opacity', v === null ? 0.5 : 0.85);
      d.title.textContent = d.c.name + ' \u2014 ' +
        (v === null ? 'not enough days at this temperature' : fmt(v) + ' bikes, keeps ' + Math.round(d.c.kept * 100) + '% of a warm day');
    });

    rows.forEach(function (r) { r.classList.toggle('on', Number(r.dataset.band) === band); });
    Array.prototype.forEach.call($('ticks').children, function (li) {
      li.dataset.on = Number(li.dataset.band) === band;
    });
    trs.forEach(function (t) { t.tr.classList.toggle('hi', band <= -10); });
  }

  $('temp').addEventListener('input', function () { show(Number(this.value)); });

  /* ---- the written findings, from the same numbers ------------------- */
  var warm = D.curve[20] !== undefined ? D.curve[20] : D.curve[HIGH];
  var zero = D.curve[0], ten = D.curve[-10], deep = D.curve[LOW];
  $('findCliff').textContent = 'A typical +20 day brings ' + fmt(warm) + ' bikes past these counters. ' +
    'By freezing it is ' + fmt(zero) + ' so ' + Math.round((1 - zero / warm) * 100) + '% of the riders have already gone. ' +
    'Most of that happens in the ten degrees between +10 and 0. ' +
    'Everything below \u221210 the whole way down to ' + sign(LOW) + ' is the last ' +
    Math.round(ten / warm * 100) + '% of a warm day. The cold keeps biting down there and ' +
    sign(-30) + ' is about half of ' + sign(-20) + '. By then there are few enough people left that the bars barely move.';

  if (D.rain) {
    $('findRain').textContent = 'On a warm dry day a counter sees about ' + fmt(D.rain.dry) +
      ' bikes. In real rain it sees ' + fmt(D.rain.wet) + '. That is a drop of ' +
      Math.round((1 - D.rain.wet / D.rain.dry) * 100) + '% and it is more than the whole way from +20 to +10. ' +
      'This only uses days of +10 or warmer so the cold is not doing the work.';
  }

  var top3 = ranked.slice(0, 3), bot = ranked.slice(-6);
  var avgTop = top3.reduce(function (s, c) { return s + c.kept; }, 0) / top3.length;
  var avgBot = bot.reduce(function (s, c) { return s + c.kept; }, 0) / bot.length;
  $('findSplit').textContent = 'The counters that hold up best keep ' + Math.round(avgTop * 100) +
    '% of their warm day riders in deep cold. The quietest six keep ' + Math.round(avgBot * 100) +
    '%. The ones that hold up are downtown streets and the roads around the university. ' +
    'The ones that empty out are river valley trails and that includes the busiest summer path of the lot. ' +
    'People ride to work in the cold. They do not ride for fun in it.';

  $('panelN').textContent = D.panel.length;
  $('panelN2').textContent = D.panel.length;
  $('droppedN').textContent = fmt(D.dropped);
  $('stationN').textContent = D.station;
  $('span').textContent = D.days.toLocaleString('en-CA') + ' days of counts, ' +
    D.first + ' to ' + D.last + '. Built ' + D.built + '.';

  show(20);
})();
