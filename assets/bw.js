/* Brainwolves: één rode lijn door de hele site.
   Alles wat beweegt, is dezelfde lijn: knoop, omwegen, spiraal, plan. */
(function () {
  'use strict';
  var root = document.documentElement;
  var stil = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ROOD = '#CC0000', NACHT = '#0A0410', GREIGE = '#E7E3DD', PAPIER = '#FCFBFA';
  var TAU = Math.PI * 2;

  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function glad(a, b, v) { var t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function ease(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }

  /* ---------- tekenvlak ---------- */
  function vlak(canvas, teken) {
    var ctx = canvas.getContext('2d'), v = { ctx: ctx, w: 0, h: 0 };
    v.teken = function () {
      if (!v.w) return;
      var d = Math.min(window.devicePixelRatio || 1, 2);
      ctx.setTransform(d, 0, 0, d, 0, 0);
      ctx.clearRect(0, 0, v.w, v.h);
      teken(ctx, v.w, v.h);
    };
    v.meet = function () {
      var r = canvas.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2);
      if (!r.width || !r.height) return;
      v.w = r.width; v.h = r.height;
      canvas.width = Math.round(r.width * d); canvas.height = Math.round(r.height * d);
      v.teken();
    };
    new ResizeObserver(v.meet).observe(canvas);
    v.meet();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(v.teken);
    return v;
  }

  /* Eén vloeiende lijn. Waar ze zichzelf kruist, gaat de streng met de hoogste z erover. */
  function trek(ctx, p, i0, i1) {
    ctx.beginPath(); ctx.moveTo(p[i0][0], p[i0][1]);
    for (var i = i0 + 1; i < i1; i++) ctx.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2);
    ctx.lineTo(p[i1][0], p[i1][1]);
  }
  function kruisingen(p, n) {
    var uit = [], i, j;
    for (i = 0; i < n - 3; i++) {
      var ax = p[i][0], ay = p[i][1], bx = p[i + 1][0] - ax, by = p[i + 1][1] - ay;
      for (j = i + 3; j < n; j++) {
        var cx = p[j][0] - ax, cy = p[j][1] - ay;
        if (Math.abs(cx) > 60 || Math.abs(cy) > 60) { j += Math.min(6, Math.floor(Math.max(Math.abs(cx), Math.abs(cy)) / 60)); continue; }
        var dx = p[j + 1][0] - p[j][0], dy = p[j + 1][1] - p[j][1], det = bx * dy - by * dx;
        if (!det) continue;
        var s = (cx * dy - cy * dx) / det, t = (cx * by - cy * bx) / det;
        if (s >= 0 && s < 1 && t >= 0 && t < 1) {
          var hoek = Math.abs(det) / ((Math.hypot(bx, by) * Math.hypot(dx, dy)) || 1);
          uit.push([(p[i][2] || 0) >= (p[j][2] || 0) ? i : j, hoek]);
        }
      }
    }
    return uit;
  }
  function lijn(ctx, p, dik, kleur, grond, tot) {
    var n = Math.floor((p.length - 1) * (tot === undefined ? 1 : tot));
    if (n < 2) return;
    ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.strokeStyle = kleur;
    var vast = typeof dik === 'number', d0 = dik;
    if (vast) { ctx.lineWidth = dik; trek(ctx, p, 0, n); ctx.stroke(); }
    else for (var q = 0; q < n; q++) { ctx.lineWidth = d0(q / (p.length - 1)); ctx.beginPath(); ctx.moveTo(p[q][0], p[q][1]); ctx.lineTo(p[q + 1][0], p[q + 1][1]); ctx.stroke(); }
    if (!grond) return;
    kruisingen(p, n).sort(function (a, b) { return (p[a[0]][2] || 0) - (p[b[0]][2] || 0); }).forEach(function (k) {
      var i = k[0], dik = vast ? d0 : d0(k[0] / (p.length - 1)), ver = dik * clamp(.95 / Math.max(k[1], .2), .95, 2.6), a = i, b = i + 1, la = 0, lb = 0;
      while (a > 0 && la < ver) { la += Math.hypot(p[a][0] - p[a - 1][0], p[a][1] - p[a - 1][1]); a--; }
      while (b < n && lb < ver) { lb += Math.hypot(p[b + 1][0] - p[b][0], p[b + 1][1] - p[b][1]); b++; }
      trek(ctx, p, a, b); ctx.lineCap = 'butt'; ctx.strokeStyle = grond; ctx.lineWidth = dik * 1.66; ctx.stroke();
      trek(ctx, p, Math.max(0, a - 2), Math.min(n, b + 2)); ctx.strokeStyle = kleur; ctx.lineWidth = dik; ctx.stroke();
    });
  }

  /* Hoekpunten gelijkmatig verdelen over n punten */
  function verdeel(q, n) {
    var L = [0], i, tot = 0, uit = [], j = 0;
    for (i = 1; i < q.length; i++) { tot += Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]); L.push(tot); }
    for (i = 0; i < n; i++) {
      var s = tot * i / (n - 1);
      while (j < q.length - 2 && L[j + 1] < s) j++;
      var t = (s - L[j]) / ((L[j + 1] - L[j]) || 1);
      uit.push([lerp(q[j][0], q[j + 1][0], t), lerp(q[j][1], q[j + 1][1], t), 0]);
    }
    return uit;
  }

  /* p en q mengen; de lijn trekt van links naar rechts los */
  function meng(p, q, t) {
    var n = p.length, uit = new Array(n), s = .55;
    for (var i = 0; i < n; i++) {
      var u = ease(clamp(t * (1 + s) - s * i / n, 0, 1));
      uit[i] = [lerp(p[i][0], q[i][0], u), lerp(p[i][1], q[i][1], u), u < .5 ? p[i][2] : q[i][2]];
    }
    return uit;
  }

  function loop(duur, stap, klaar) {
    if (stil) { stap(1); if (klaar) klaar(); return function () {}; }
    var t0 = null, id, uit = false;
    function f(ts) {
      if (uit) return;
      if (t0 === null) t0 = ts;
      var t = clamp((ts - t0) / duur, 0, 1);
      stap(t);
      if (t < 1) id = requestAnimationFrame(f); else if (klaar) klaar();
    }
    id = requestAnimationFrame(f);
    return function () { uit = true; cancelAnimationFrame(id); };
  }

  function inBeeld(el, fn, deel) {
    if (!('IntersectionObserver' in window)) { fn(); return; }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); fn(); } });
    }, { threshold: deel || .35 });
    io.observe(el);
  }

  /* ---------- vormen ---------- */
  var N = 640;

  function knoop(w, h) {
    var p = [], cx = w * .5, cy = h * .5, V = h * .455, U = Math.min(V * 1.2, w * .265);
    for (var i = 0; i < N; i++) {
      var t = i / (N - 1), s = clamp((t - .09) / .82, 0, 1), a = TAU * s;
      var m = glad(.04, .16, t) * (1 - glad(.84, .96, t));
      var kx = cx + U * (.592 * Math.sin(5 * a - .192) - 1.087 * Math.cos(a + .061));
      var ky = cy + V * (.344 * Math.sin(2 * a + .82) - .607 * Math.cos(5 * a - .071));
      p.push([lerp(lerp(-40, w + 40, t), kx, m), lerp(cy, ky, m), Math.sin(13 * a)]);
    }
    return p;
  }

  /* k lussen op een rij tussen twee marges; hoogte[i] = 0..1 trekt een lus recht */
  function lussen(w, h, hoogte, marge) {
    marge = marge || 0;
    var p = [], k = hoogte.length, vak = (w - 2 * marge) / k, r = Math.min(h * .4, vak * .36), y0 = h * .5 + r;
    for (var i = 0; i < N; i++) {
      var x = lerp(-40, w + 40, i / (N - 1)), y = y0, z = 0, b = (x - marge) / vak, j = Math.floor(b), f = b - j;
      if (b >= 0 && j < k) {
        var a = hoogte[j], u = glad(.1, .9, f) * TAU, m = r * a;
        x += m * Math.sin(u) * 1.42; y = y0 - m * (1 - Math.cos(u)); z = Math.cos(u / 2);
      }
      p.push([x, y, z]);
    }
    return p;
  }

  /* tuinhuis, villa, toren: één lijn */
  function skyline(w, h) {
    var g = h * .86, e = Math.min(w / 12, h * .26), c = w / 2, hs = h * .7;
    var q = [[-40, g], [c - 5 * e, g], [c - 5 * e, g - hs * .3], [c - 4.3 * e, g - hs * .42], [c - 3.6 * e, g - hs * .3], [c - 3.6 * e, g],
      [c - 2.2 * e, g], [c - 2.2 * e, g - hs * .52], [c - 1 * e, g - hs * .74], [c + .2 * e, g - hs * .52], [c + .2 * e, g - hs * .34], [c + 1.3 * e, g - hs * .34], [c + 1.3 * e, g],
      [c + 2.7 * e, g], [c + 2.7 * e, g - hs * .82], [c + 3.5 * e, g - hs * .82], [c + 3.5 * e, g - hs * 1.05], [c + 4.6 * e, g - hs * 1.05], [c + 4.6 * e, g], [w + 40, g]];
    return verdeel(q, N);
  }

  function dikte(w, h) { return clamp(Math.min(w * .022, h * .062), 9, 24); }

  /* ---------- hero: knoop → doorgronden → beslissen → bouwen ---------- */
  $$('[data-hero]').forEach(function (hero) {
    var knoppen = $$('[data-stand]', hero), uitleg = $$('[data-uitleg]', hero);
    var van = 0, naar = 0, t = 1, stop = null, timer = null;
    var v = vlak($('canvas', hero), function (ctx, w, h) {
      var vormen = [knoop, function (a, b) { return lussen(a, b, [1, 1, 1, 1, 1, 1, 1]); },
        function (a, b) { return lussen(a, b, [0, 1, 0, 0, 1, 0, 1]); }, skyline];
      var d = dikte(w, h), p = meng(vormen[van](w, h), vormen[naar](w, h), t);
      var schim = naar === 2 ? t : van === 2 ? 1 - t : 0;
      if (schim > .5) {
        var k = 7, vol = lussen(w, h, [1, 1, 1, 1, 1, 1, 1]);
        ctx.save(); ctx.globalAlpha = (schim - .5) * 2; ctx.strokeStyle = '#8d857d'; ctx.lineWidth = 1.5; ctx.setLineDash([5, 6]);
        [0, 2, 3, 5].forEach(function (i) {
          var van = Math.ceil((i / k * w + 40) / (w + 80) * (N - 1)) + 2, tot = Math.floor(((i + 1) / k * w + 40) / (w + 80) * (N - 1)) - 2;
          trek(ctx, vol, van, tot); ctx.stroke();
        });
        ctx.restore();
      }
      lijn(ctx, p, d, ROOD, GREIGE);
    });
    function zet(i, snel) {
      if (stop) stop();
      van = naar; naar = i; t = 0;
      knoppen.forEach(function (b, j) { b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
      uitleg.forEach(function (u, j) { u.classList.toggle('is-aan', j === i); });
      stop = loop(snel ? 1100 : 1500, function (x) { t = x; v.teken(); });
    }
    function speel(i) { if (i > 3) return; zet(i); timer = setTimeout(function () { speel(i + 1); }, 2700); }
    knoppen.forEach(function (b, i) { b.addEventListener('click', function () { clearTimeout(timer); zet(i, true); }); });
    if (!stil) timer = setTimeout(function () { speel(1); }, 1500);
  });

  /* ---------- omwegen: lussen die je recht trekt ---------- */
  $$('[data-omwegen]').forEach(function (el) {
    var kn = $$('button', el), a = kn.map(function () { return 1; }), doel = a.slice(), bezig = false;
    var v = vlak($('canvas', el), function (ctx, w, h) {
      var staand = h > w, p;
      if (staand) {
        /* gsm: de lijn loopt naar beneden, naast de zinnen */
        p = []; var top = $('canvas', el).getBoundingClientRect().top;
        var mid = kn.map(function (b) { var r = b.getBoundingClientRect(); return r.top + r.height / 2 - top; });
        var r = Math.min(w * .3, 26), x0 = w * .3, vak = mid.length > 1 ? (mid[1] - mid[0]) : h / 6;
        for (var i = 0; i < N * 1.4; i++) {
          var t = i / (N * 1.4 - 1), y = lerp(-20, h + 20, t), x = x0, z = 0;
          for (var j = 0; j < mid.length; j++) {
            var f = (y - mid[j]) / vak + .5;
            if (f >= 0 && f <= 1) {
              var u = glad(.1, .9, f) * TAU, m = r * a[j];
              y += m * Math.sin(u) * 1.42; x = x0 + m * (1 - Math.cos(u)); z = Math.cos(u / 2); break;
            }
          }
          p.push([x, y, z]);
        }
        lijn(ctx, p, 9, ROOD, PAPIER);
      } else lijn(ctx, lussen(w, h, a, (w - $('ol', el).getBoundingClientRect().width) / 2), clamp(w * .012, 10, 18), ROOD, PAPIER);
    });
    function beweeg() {
      if (bezig) return; bezig = true;
      (function f() {
        var rust = true;
        for (var i = 0; i < a.length; i++) {
          var d = doel[i] - a[i];
          if (stil || Math.abs(d) < .004) a[i] = doel[i]; else { a[i] += d * .14; rust = false; }
        }
        v.teken();
        if (rust) bezig = false; else requestAnimationFrame(f);
      })();
    }
    kn.forEach(function (b, i) {
      b.addEventListener('click', function () {
        doel[i] = doel[i] ? 0 : 1; b.setAttribute('aria-pressed', doel[i] ? 'false' : 'true'); beweeg();
      });
    });
  });

  /* ---------- pakket tegenover maat ---------- */
  $$('[data-pakket]').forEach(function (el) {
    var namen = el.getAttribute('data-namen').split('|'), kn = $$('[data-kant]', el), tekst = $$('[data-kanttekst]', el);
    var t = 0, stand = 0, stop = null, c = $('canvas', el);
    c.style.cursor = 'pointer';
    var v = vlak(c, function (ctx, w, h) {
      var smal = w < 560, kol = smal ? 5 : 9, rij = smal ? 6 : 4;
      var bin = Math.min(w - 2 * goot(), 1400), cel = Math.min(bin / kol, (h - 16) / rij), ox = (w - cel * kol) / 2, oy = (h - cel * rij) / 2;
      var ids = smal ? [[0, 1], [3, 0], [1, 3], [4, 4], [2, 5]] : [[1, 0], [3, 3], [4, 1], [6, 2], [7, 0]];
      function goot() { return clamp(window.innerWidth * .05, 20, 76); }
      function mid(q) { return [ox + (q[0] + .5) * cel, oy + (q[1] + .5) * cel]; }
      var P = ids.map(mid), hoek = [[-40, P[0][1]]];
      P.forEach(function (q, i) { hoek.push(q); if (P[i + 1]) { hoek.push(i % 2 ? [q[0], P[i + 1][1]] : [P[i + 1][0], q[1]]); } });
      hoek.push([w + 40, P[4][1]]);
      var golf = [], M = [], i;
      function kromme(u) {
        return smal ? [w * (.5 + .2 * Math.sin(u * 5.2 + .4)), lerp(-30, h + 30, u)] : [lerp(-40, w + 40, u), h * (.5 - .16 * Math.sin(u * 5.6 - .5))];
      }
      for (i = 0; i <= 160; i++) golf.push(kromme(i / 160));
      for (i = 0; i < 5; i++) M.push(kromme(smal ? .13 + i * .185 : .15 + i * .175));
      var u = ease(t), pad = meng(verdeel(hoek, N), verdeel(golf, N), t);
      if (smal && t < 1) pad[0][0] = lerp(-40, golf[0][0], u);
      /* het hele pakket */
      ctx.lineWidth = 1.25; ctx.strokeStyle = 'rgba(255,255,255,' + (.55 * (1 - glad(0, .55, t))) + ')';
      for (var r = 0; r < rij; r++) for (var k = 0; k < kol; k++) ctx.strokeRect(ox + k * cel + 3, oy + r * cel + 3, cel - 6, cel - 6);
      lijn(ctx, pad, smal ? 9 : 13, '#fff', ROOD);
      /* wat je er echt van gebruikt */
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      for (i = 0; i < 5; i++) {
        var x = lerp(P[i][0], M[i][0], u), y = lerp(P[i][1], M[i][1], u), b = lerp(cel - 6, smal ? 104 : clamp(w * .125, 92, 142), u), hh = lerp(cel - 6, smal ? 44 : 56, u);
        ctx.fillStyle = NACHT; ctx.beginPath(); ctx.rect(x - b / 2, y - hh / 2, b, hh); ctx.fill();
        ctx.fillStyle = '#fff'; ctx.font = '600 ' + (smal ? lerp(10, 14, u) : lerp(Math.min(14, cel * .165), 16, u)) + 'px Archivo, sans-serif';
        ctx.fillText(namen[i], x, y + 1);
      }
    });
    function zet(i) {
      if (stop) stop(); stand = i; var a = t;
      kn.forEach(function (b, j) { b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
      tekst.forEach(function (b, j) { b.classList.toggle('is-aan', j === i); });
      stop = loop(1300, function (x) { t = lerp(a, i, x); v.teken(); });
    }
    var zelf = false;
    kn.forEach(function (b, i) { b.addEventListener('click', function () { zelf = true; zet(i); }); });
    c.addEventListener('click', function () { zelf = true; zet(stand ? 0 : 1); });
    inBeeld(c, function () { setTimeout(function () { if (!zelf) zet(1); }, stil ? 0 : 1700); }, .6);
  });

  /* ---------- werkwijze: van buiten naar binnen ---------- */
  $$('[data-spiraal]').forEach(function (el) {
    var c = $('canvas', el), st = $$('[data-stap]', el), n = st.length, nu = 0, doel = 1, stop = null, actief = -1;
    var grond = el.getAttribute('data-grond') || PAPIER, buiten = c.getAttribute('data-buiten'), kern = c.getAttribute('data-kern');
    function punt(u, w, h) {
      var R = Math.min(w, h) / 2 - 34, r = lerp(R, R * .3, Math.pow(u, .92)), a = -Math.PI * .5 + u * TAU * 2.35;
      return [w / 2 + r * Math.cos(a), h / 2 + r * Math.sin(a), 0];
    }
    var stations = []; for (var i = 0; i < n; i++) stations.push(lerp(.075, .97, Math.pow(i / (n - 1), .92)));
    var v = vlak(c, function (ctx, w, h) {
      var p = [], i; for (i = 0; i < N; i++) p.push(punt(i / (N - 1), w, h));
      var d = clamp(Math.min(w, h) * .032, 10, 17);
      ctx.beginPath(); p.forEach(function (q, k) { if (k) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); });
      ctx.lineCap = 'round'; ctx.strokeStyle = 'rgba(10,4,16,.12)'; ctx.lineWidth = 2; ctx.stroke();
      lijn(ctx, p, d, ROOD, null, nu);
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var R = Math.min(w, h) / 2 - 34;
      ctx.fillStyle = nu > .96 ? ROOD : NACHT; ctx.font = '800 ' + clamp(R * .085, 11.5, 21) + 'px Archivo, sans-serif';
      kern.split('|').forEach(function (z, k, al) { ctx.fillText(z, w / 2 - R * .045, h / 2 + (k - (al.length - 1) / 2) * clamp(R * .1, 14, 25)); });
      ctx.fillStyle = NACHT; ctx.font = '700 ' + clamp(R * .066, 13, 16) + 'px Archivo, sans-serif';
      ctx.textAlign = 'left'; ctx.fillText(buiten, w / 2 - R * .02 - ctx.measureText(buiten).width - 16, 34);
      stations.forEach(function (u, k) {
        var q = punt(u, w, h), aan = nu >= u - .012, s = k === actief ? 19 : 14;
        ctx.beginPath(); ctx.arc(q[0], q[1], s, 0, TAU);
        ctx.fillStyle = k === actief ? NACHT : aan ? '#fff' : grond; ctx.fill();
        ctx.lineWidth = 2.5; ctx.strokeStyle = k === actief ? NACHT : aan ? ROOD : 'rgba(10,4,16,.3)'; ctx.stroke();
        ctx.fillStyle = k === actief ? '#fff' : NACHT; ctx.textAlign = 'center'; ctx.font = '700 14px Archivo, sans-serif'; ctx.fillText(k + 1, q[0], q[1] + 1);
      });
    });
    function naar(u, duur) { if (stop) stop(); var a = nu; stop = loop(duur, function (x) { nu = lerp(a, u, ease(x)); v.teken(); }); }
    function kies(k) {
      actief = k;
      st.forEach(function (s, j) { s.setAttribute('aria-expanded', j === k ? 'true' : 'false'); s.parentNode.classList.toggle('is-aan', j === k); });
      naar(k === n - 1 ? 1 : stations[k], 900);
    }
    st.forEach(function (s, k) { s.addEventListener('click', function () { kies(k); }); });
    c.addEventListener('click', function (e) {
      var r = c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, b = -1, m = 34;
      stations.forEach(function (u, k) { var q = punt(u, r.width, r.height), d = Math.hypot(q[0] - x, q[1] - y); if (d < m) { m = d; b = k; } });
      if (b >= 0) kies(b);
    });
    inBeeld(c, function () { if (actief < 0) { actief = 0; st[0].setAttribute('aria-expanded', 'true'); st[0].parentNode.classList.add('is-aan'); naar(1, 3000); } }, .4);
  });

  /* ---------- kleine lijnen op subpagina's ---------- */
  $$('canvas[data-lijn]').forEach(function (c) {
    var soort = c.getAttribute('data-lijn'), grond = c.getAttribute('data-grond') || GREIGE, t = stil ? 1 : 0;
    var v = vlak(c, function (ctx, w, h) {
      var p, i;
      if (soort === 'plan') { lijn(ctx, skyline(w, h), dikte(w, h), ROOD, grond, t); return; }
      if (soort === 'verdwijn') {
        /* de techniek wordt dunner tot je ze niet meer ziet */
        p = [];
        for (i = 0; i < 700; i++) {
          var u = i / 699, a = u * TAU * 10, mx = 1 - glad(.25, .34, u), my = Math.pow(1 - glad(.1, .78, u), 1.4);
          p.push([lerp(-30, w + 30, u) + mx * Math.max(h * .3, w * .035) * Math.sin(a), h * .5 - my * h * .36 * Math.cos(a), Math.sin(a * .5 + .4)]);
        }
        var D = dikte(w, h) * 1.15;
        lijn(ctx, p, function (u) { return lerp(D, 1.4, glad(.04, .84, u)); }, ROOD, grond, t);
      }
    });
    if (!stil) inBeeld(c, function () { loop(2200, function (x) { t = ease(x); v.teken(); }); }, .2);
  });

  /* ---------- balken ---------- */
  $$('[data-balken]').forEach(function (el) { if (!stil) { el.classList.add('wacht'); inBeeld(el, function () { el.classList.remove('wacht'); }, .5); } });

  /* ---------- stap voor stap vervangen ---------- */
  $$('[data-overgang]').forEach(function (el) {
    var r = $('input', el), oud = $$('[data-oud]', el), nieuw = $$('[data-nieuw]', el), tk = $$('[data-fase]', el);
    function toon() {
      var s = +r.value;
      oud.forEach(function (b) { b.classList.toggle('is-uit', s >= +b.getAttribute('data-oud')); });
      nieuw.forEach(function (b) { b.classList.toggle('is-aan', s >= +b.getAttribute('data-nieuw')); });
      tk.forEach(function (b, i) { b.classList.toggle('is-aan', i === s); });
      r.setAttribute('aria-valuetext', tk[s].textContent.trim());
      r.style.setProperty('--deel', (s / +r.max * 100) + '%');
    }
    r.addEventListener('input', toon); toon();
  });

  /* ---------- lagen (architectuur) ---------- */
  $$('[data-lagen]').forEach(function (el) {
    var b = $$('button', el);
    b.forEach(function (k) {
      k.addEventListener('click', function () {
        var open = k.getAttribute('aria-expanded') === 'true';
        b.forEach(function (x) { x.setAttribute('aria-expanded', 'false'); });
        k.setAttribute('aria-expanded', open ? 'false' : 'true');
      });
    });
  });

  /* ---------- menu ---------- */
  var burger = $('.burger'), menu = $('#menu');
  if (burger) {
    burger.addEventListener('click', function () {
      var open = burger.getAttribute('aria-expanded') === 'true';
      burger.setAttribute('aria-expanded', open ? 'false' : 'true'); root.classList.toggle('menu-open', !open);
    });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) { burger.setAttribute('aria-expanded', 'false'); root.classList.remove('menu-open'); } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && root.classList.contains('menu-open')) { burger.click(); burger.focus(); } });
  }

  /* onderwerp vooraf invullen vanaf een subpagina */
  var ond = new URLSearchParams(location.search).get('onderwerp'), sel = $('#f-onderwerp');
  if (ond && sel) $$('option', sel).forEach(function (o) { if (o.value === ond) sel.value = ond; });

  /* preview: formulieren versturen niets */
  document.addEventListener('submit', function (e) {
    e.preventDefault(); e.stopImmediatePropagation();
    var m = $('.formmsg', e.target); if (m) m.textContent = m.getAttribute('data-tekst');
  }, true);
})();
