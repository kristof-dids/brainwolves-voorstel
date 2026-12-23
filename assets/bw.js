/* Brainwolves: één rode draad door de hele site.
   Ze begint als knoop, loopt door elk hoofdstuk en eindigt in de knop onderaan. */
(function () {
  'use strict';
  var root = document.documentElement;
  var stil = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var NACHT = '#0A0410', ROOD = '#CC0000', TAU = Math.PI * 2;
  /* rand, vulling, twijn, glans */
  var KLEUR = {
    licht: ['#8E0610', '#CC0A14', 'rgba(74,0,8,.52)', 'rgba(255,160,140,.34)'],
    donker: ['#8F0A16', '#E5131F', 'rgba(58,0,10,.6)', 'rgba(255,176,156,.4)'],
    ivoor: ['#B79F96', '#F5EDE6', 'rgba(96,24,24,.42)', 'rgba(255,255,255,.7)']
  };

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

  function trek(ctx, p, i0, i1) {
    ctx.beginPath(); ctx.moveTo(p[i0][0], p[i0][1]);
    for (var i = i0 + 1; i < i1; i++) ctx.quadraticCurveTo(p[i][0], p[i][1], (p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2);
    ctx.lineTo(p[i1][0], p[i1][1]);
  }
  /* alle plaatsen waar de draad zichzelf kruist: [i, j, hoek] */
  function kruisingen(p, n) {
    var uit = [], i, j;
    for (i = 0; i < n - 3; i++) {
      var ax = p[i][0], ay = p[i][1], bx = p[i + 1][0] - ax, by = p[i + 1][1] - ay;
      for (j = i + 3; j < n; j++) {
        var cx = p[j][0] - ax, cy = p[j][1] - ay, ver = Math.max(Math.abs(cx), Math.abs(cy));
        if (ver > 60) { j += Math.min(6, Math.floor(ver / 60)); continue; }
        var dx = p[j + 1][0] - p[j][0], dy = p[j + 1][1] - p[j][1], det = bx * dy - by * dx;
        if (!det) continue;
        var s = (cx * dy - cy * dx) / det, t = (cx * by - cy * bx) / det;
        if (s >= 0 && s < 1 && t >= 0 && t < 1) uit.push([i, j, Math.abs(det) / ((Math.hypot(bx, by) * Math.hypot(dx, dy)) || 1)]);
      }
    }
    return uit;
  }

  /* Getwijnde draad. dik: getal of functie van 0..1. tot: deel van de lengte dat al getrokken is.
     Bij een kruising gaat het stuk met de hoogste z erover; de opening wordt weggesneden,
     zodat ze ook op een verloop klopt. */
  function draad(ctx, p, dik, kleur, tot, alfa) {
    var m = p.length - 1, S = [0], i;
    for (i = 1; i <= m; i++) S.push(S[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
    var eind = S[m] * (tot === undefined ? 1 : tot), n = m;
    while (n > 0 && S[n - 1] >= eind) n--;
    if (n < 2) return;
    var kl = KLEUR[kleur], D = typeof dik === 'number' ? function () { return dik; } : function (k) { return dik(S[k] / S[m]); };
    var knopen = [];
    kruisingen(p, n).forEach(function (k) {
      var boven = (p[k[0]][2] || 0) >= (p[k[1]][2] || 0);
      knopen.push({ i: k[0], op: boven, h: k[2] }, { i: k[1], op: !boven, h: k[2] });
    });
    knopen.sort(function (a, b) { return a.i - b.i; });
    var stuk = [], van = 0;
    if (!knopen.length) stuk.push({ a: 0, b: n, z: 0 });
    knopen.forEach(function (k, q) {
      var volg = knopen[q + 1], tot = volg ? Math.max(van + 1, Math.round((k.i + volg.i) / 2)) : n;
      stuk.push({ a: van, b: Math.min(tot, n), z: p[k.i][2] || 0, k: k }); van = Math.min(tot, n - 1);
    });
    stuk.sort(function (a, b) { return a.z - b.z; });
    ctx.save(); ctx.lineJoin = 'round';
    stuk.forEach(function (st) {
      if (st.b <= st.a) return;
      var a, b, d;
      if (st.k && st.k.op) {
        a = b = st.k.i; d = D(a); var ver = d * clamp(1.05 / Math.max(st.k.h, .25), 1, 2.4);
        while (a > st.a && S[st.k.i] - S[a] < ver) a--;
        while (b < st.b && S[b] - S[st.k.i] < ver) b++;
        ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'destination-out'; ctx.lineCap = 'butt';
        ctx.lineWidth = d + clamp(d * .62, 5, 9); ctx.strokeStyle = '#000'; trek(ctx, p, a, b); ctx.stroke();
        ctx.globalCompositeOperation = 'source-over';
      }
      ctx.globalAlpha = alfa === undefined ? 1 : alfa;
      a = Math.max(0, st.a - 1); b = Math.min(n, st.b + 1);
      [[kl[0], 1], [kl[1], .78]].forEach(function (laag) {
        ctx.strokeStyle = laag[0]; ctx.lineCap = 'round';
        for (var q = a; q < b;) {
          var w = Math.round(D(q) * 2) / 2, r = q + 1;
          while (r < b && Math.round(D(r) * 2) / 2 === w) r++;
          ctx.lineWidth = Math.max(1, w * laag[1]); trek(ctx, p, q, r); ctx.stroke(); q = r;
        }
      });
      twijn(ctx, p, S, D, a, b, kl);
    });
    ctx.restore();
  }
  /* schuine slagen en losse vezels: dat maakt er garen van in plaats van een streep */
  function twijn(ctx, p, S, D, a, b, kl) {
    [0, 1].forEach(function (glans) {
      ctx.beginPath(); ctx.strokeStyle = kl[2 + glans]; ctx.lineCap = 'butt';
      var d = D(a), stap = Math.max(4.6, d * .74), s = Math.ceil(S[a] / stap) * stap, i = a;
      ctx.lineWidth = glans ? Math.max(.7, d * .07) : Math.max(1, d * .13);
      for (; s < S[b]; s += stap) {
        while (i < b - 1 && S[i + 1] < s) i++;
        d = D(i); if (d < 3.4) break;
        stap = Math.max(4.6, d * .74);
        var l = (S[i + 1] - S[i]) || 1, t = (s - S[i]) / l, tx = (p[i + 1][0] - p[i][0]) / l, ty = (p[i + 1][1] - p[i][1]) / l;
        var x = lerp(p[i][0], p[i + 1][0], t) + tx * glans * stap * .42, y = lerp(p[i][1], p[i + 1][1], t) + ty * glans * stap * .42;
        var r = d * (glans ? .28 : .47), v = d * (glans ? .2 : .34);
        ctx.moveTo(x - ty * r - tx * v, y + tx * r - ty * v); ctx.lineTo(x + ty * r + tx * v, y - tx * r + ty * v);
      }
      ctx.stroke();
    });
    ctx.beginPath(); ctx.strokeStyle = kl[1]; ctx.lineWidth = .8;
    for (var k = Math.ceil(S[a] / 47); k * 47 < S[b]; k++) {
      var j = a; while (j < b - 1 && S[j + 1] < k * 47) j++;
      var dd = D(j); if (dd < 6) continue;
      var ruis = Math.sin(k * 127.1) * 43758.5; ruis -= Math.floor(ruis);
      var L = (S[j + 1] - S[j]) || 1, ux = (p[j + 1][0] - p[j][0]) / L, uy = (p[j + 1][1] - p[j][1]) / L, kant = k % 2 ? 1 : -1, len = dd * (.35 + ruis * .6);
      var bx = p[j][0] - uy * kant * dd * .42, by = p[j][1] + ux * kant * dd * .42;
      ctx.moveTo(bx, by); ctx.quadraticCurveTo(bx + ux * len * .8 - uy * kant * len * .25, by + uy * len * .8 + ux * kant * len * .25, bx + ux * len * 1.2 - uy * kant * len * (.4 + ruis * .5), by + uy * len * 1.2 + ux * kant * len * (.4 + ruis * .5));
    }
    ctx.stroke();
  }

  /* punten gelijkmatig verdelen; q[i][2] is de hoogte bij een kruising */
  function verdeel(q, n) {
    var L = [0], i, tot = 0, uit = [], j = 0;
    for (i = 1; i < q.length; i++) { tot += Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]); L.push(tot); }
    n = n || Math.ceil(tot / 6);
    for (i = 0; i < n; i++) {
      var s = tot * i / (n - 1);
      while (j < q.length - 2 && L[j + 1] < s) j++;
      var t = (s - L[j]) / ((L[j + 1] - L[j]) || 1);
      uit.push([lerp(q[j][0], q[j + 1][0], t), lerp(q[j][1], q[j + 1][1], t), t < .5 ? q[j][2] || 0 : q[j + 1][2] || 0]);
    }
    uit.deel = function (k) { return L[k] / tot; };
    return uit;
  }

  /* De baan in de marge: links of rechts van de tekst loopt de draad van hoofdstuk naar hoofdstuk. */
  function goot() { return clamp(window.innerWidth * .05, 24, 76); }
  function baan(w) { return Math.max(goot() * (window.innerWidth < 1000 ? .36 : .5), w / 2 - 738); }
  function baandikte() { return clamp(window.innerWidth * .005, 5, 7); }
  function boog(q, cx, cy, r, a0, a1, z) { for (var i = 0; i <= 12; i++) { var a = lerp(a0, a1, i / 12); q.push([cx + r * Math.cos(a), cy + r * Math.sin(a), z || 0]); } }
  /* mid = de vorm van dit hoofdstuk; de draad komt boven binnen langs kant "van" en gaat onderaan weg langs "naar" */
  function omlijst(mid, w, h, van, naar, rad) {
    var L = baan(w), R = w - L, q = [], y0 = mid[0][1], y1 = mid[mid.length - 1][1], ra = Math.min(rad, y0), rb = Math.min(rad, h - y1), P = Math.PI;
    q.push([van === 'l' ? L : R, -8, 0]);
    if (van === 'l') boog(q, L + ra, y0 - ra, ra, P, P / 2); else boog(q, R - ra, y0 - ra, ra, 0, P / 2);
    var a = q.length; mid.forEach(function (m) { q.push(m); });
    var b = q.length - 1;
    if (naar === 'l') boog(q, L + rb, y1 + rb, rb, -P / 2, -P); else boog(q, R - rb, y1 + rb, rb, -P / 2, 0);
    q.push([naar === 'l' ? L : R, h + 8, 0]);
    q.a = a; q.b = b;
    return q;
  }
  /* dun in de marge, dikker in de tekening */
  function zwel(D) { var d = baandikte(); return function (u) { return lerp(d, D, glad(.02, .12, u) * (1 - glad(.88, .98, u))); }; }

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
  function hermite(q, a, ta, b, tb, n, z) {
    for (var i = 1; i <= n; i++) {
      var t = i / n, t2 = t * t, t3 = t2 * t, h1 = 2 * t3 - 3 * t2 + 1, h2 = t3 - 2 * t2 + t, h3 = -2 * t3 + 3 * t2, h4 = t3 - t2;
      q.push([h1 * a[0] + h2 * ta[0] + h3 * b[0] + h4 * tb[0], h1 * a[1] + h2 * ta[1] + h3 * b[1] + h4 * tb[1], z]);
    }
  }
  /* de knoop: komt van opzij binnen, raakt verward en zakt langs de marge naar het volgende hoofdstuk; op gsm gespiegeld */
  function knoop(w, h, cx, cy, U, V, spiegel) {
    var K = function (a) {
      return [cx - U * (.592 * Math.sin(5 * a - .192) - 1.087 * Math.cos(a + .061)), cy + V * (.344 * Math.sin(2 * a + .82) - .607 * Math.cos(5 * a - .071)), Math.sin(13 * a)];
    };
    var q = [[w + 40, cy - V * .95, .5]], a0 = .05, a1 = TAU - .5, e = .001, p0 = K(a0), p1 = K(a1);
    var r0 = K(a0 + e), r1 = K(a1 - e), f = U * .9, n0 = Math.hypot(r0[0] - p0[0], r0[1] - p0[1]), n1 = Math.hypot(p1[0] - r1[0], p1[1] - r1[1]);
    hermite(q, q[0], [-f * 1.2, 0], p0, [(r0[0] - p0[0]) / n0 * f, (r0[1] - p0[1]) / n0 * f], 40, -2);
    for (var i = 1; i < 520; i++) q.push(K(lerp(a0, a1, i / 520)));
    var x = w - baan(w), g = Math.max(120, h - p1[1]);
    hermite(q, p1, [(p1[0] - r1[0]) / n1 * f * 1.9, (p1[1] - r1[1]) / n1 * f * 1.9], [x, h + 8], [0, g * 1.2], 70, 2);
    return spiegel ? q.map(function (p) { return [w - p[0], p[1], p[2]]; }) : q;
  }

  /* zes lussen, elk met een eigen maat; hoogte[i] = 0..1 trekt een lus recht */
  var MAAT = [1, .74, 1.1, .84, 1.04, .68], HELT = [.1, -.32, .2, .34, -.16, -.3];
  function lussen(w, h, hoogte, marge) {
    var p = [], k = hoogte.length, L = baan(w), rad = 40, vak = (w - 2 * marge) / k, r = Math.min(h * .37, vak * .34), y0 = Math.min(h * .5 + r, h - rad - 6), n = 900;
    for (var i = n; i >= 0; i--) {
      var x = lerp(L + rad, w - L - rad, i / n), y = y0, z = 0, b = (x - marge) / vak, j = Math.floor(b), f = b - j;
      if (b >= 0 && j < k) {
        var m = r * hoogte[j] * MAAT[j % 6], u = glad(.08, .92, f) * TAU, op = 1 - Math.cos(u);
        x += m * (Math.sin(u) * 1.42 + HELT[j % 6] * op); y = y0 - m * (op + .1 * Math.sin(2 * u)); z = Math.cos(u / 2);
      }
      p.push([x, y, z]);
    }
    return omlijst(p, w, h, 'r', 'l', rad);
  }

  /* tuinhuis, villa, toren: één draad */
  function skyline(w, h, g, x0, x1) {
    var e = Math.min(w / 12, h * .3), c = w / 2, hs = g * .92;
    return [[x0, g], [c - 5 * e, g], [c - 5 * e, g - hs * .3], [c - 4.3 * e, g - hs * .42], [c - 3.6 * e, g - hs * .3], [c - 3.6 * e, g],
      [c - 2.2 * e, g], [c - 2.2 * e, g - hs * .52], [c - 1 * e, g - hs * .74], [c + .2 * e, g - hs * .52], [c + .2 * e, g - hs * .34], [c + 1.3 * e, g - hs * .34], [c + 1.3 * e, g],
      [c + 2.7 * e, g], [c + 2.7 * e, g - hs * .78], [c + 3.5 * e, g - hs * .78], [c + 3.5 * e, g - hs], [c + 4.6 * e, g - hs], [c + 4.6 * e, g], [x1, g]];
  }
  /* een dikke warboel die dunner wordt tot je ze niet meer ziet */
  function verdwijn(w, h, x0, x1) {
    var p = [], y = h * .5;
    for (var i = 0; i < 900; i++) {
      var u = i / 899, a = u * TAU * 10, in_ = glad(0, .07, u), mx = in_ * (1 - glad(.25, .36, u)), my = in_ * Math.pow(1 - glad(.1, .78, u), 1.4);
      p.push([lerp(x0, x1, u) + mx * Math.max(h * .3, w * .035) * Math.sin(a), y - my * h * .36 * Math.cos(a), Math.sin(a * .5 + .4)]);
    }
    return p;
  }
  function dikte(w, h) { return clamp(Math.min(w * .02, h * .05), 9, 16); }

  /* ---------- opening: de knoop ---------- */
  $$('[data-hero]').forEach(function (hero) {
    var t = stil ? 1 : 0, c = $('.hero__doek', hero), plek = $('.hero__plek', hero);
    var v = vlak(c, function (ctx, w, h) {
      var r = plek.getBoundingClientRect(), o = c.getBoundingClientRect(), smal = window.innerWidth < 1000;
      /* de knoop vult de ruimte tussen de tekst en de marge, en loopt nergens over de woorden */
      var a = smal ? baan(w) + 8 : r.left - o.left + 12, b = w - baan(w) - (smal ? 8 : 26);
      var U = Math.min((b - a) / 3.4, r.height * .52), V = Math.min(r.height * .52, U * 1.42);
      var q = knoop(w, h, (a + b) / 2, r.top - o.top + r.height * .5, U, V, smal);
      var d = baandikte(), D = clamp(U * .05, 9, 15);
      draad(ctx, verdeel(q), function (u) { return lerp(D, d, glad(.9, .985, u)); }, 'donker', t);
    });
    if (!stil) loop(2800, function (x) { t = 1 - Math.pow(1 - x, 2.2); v.teken(); });
  });

  /* ---------- het netwerk uit de oorspronkelijke site, even zacht; dooft uit na vijf seconden ---------- */
  $$('[data-netwerk]').forEach(function (c) {
    if (new URLSearchParams(location.search).get('netwerk') === 'uit') { c.style.display = 'none'; return; }
    var pt = [], muis = null, klok = 0, bezig = false;
    var v = vlak(c, function (ctx, w, h) {
      var n = clamp(Math.round(w * h / 9500), 34, 130), i, j;
      while (pt.length < n) { i = pt.length + 1; var r = Math.sin(i * 12.9898) * 43758.5, s = Math.sin(i * 78.233) * 12543.1; pt.push([r - Math.floor(r), s - Math.floor(s), i * 2.4]); }
      var q = pt.slice(0, n).map(function (p) { return [p[0] * w + 13 * Math.sin(klok * .5 + p[2]), p[1] * h + 13 * Math.cos(klok * .43 + p[2] * 1.3)]; });
      ctx.lineWidth = 1;
      for (i = 0; i < n; i++) {
        var bij = muis ? 1 - clamp(Math.hypot(q[i][0] - muis[0], q[i][1] - muis[1]) / 230, 0, 1) : 0;
        for (j = i + 1; j < n; j++) {
          var l = Math.hypot(q[i][0] - q[j][0], q[i][1] - q[j][1]);
          if (l > 150) continue;
          ctx.strokeStyle = 'rgba(255,255,255,' + ((1 - l / 150) * (.1 + bij * .22)).toFixed(3) + ')';
          ctx.beginPath(); ctx.moveTo(q[i][0], q[i][1]); ctx.lineTo(q[j][0], q[j][1]); ctx.stroke();
        }
        ctx.fillStyle = 'rgba(255,255,255,' + (.2 + bij * .4).toFixed(3) + ')';
        ctx.beginPath(); ctx.arc(q[i][0], q[i][1], 1.6, 0, TAU); ctx.fill();
      }
    });
    if (stil) return;
    loop(4900, function (x) { klok = 7 * (x - x * x / 2); v.teken(); });
    c.parentNode.addEventListener('pointermove', function (e) {
      if (e.pointerType === 'touch') return;
      var r = c.getBoundingClientRect(); muis = [e.clientX - r.left, e.clientY - r.top];
      if (!bezig) { bezig = true; requestAnimationFrame(function () { bezig = false; v.teken(); }); }
    });
    c.parentNode.addEventListener('pointerleave', function () { muis = null; v.teken(); });
  });

  /* ---------- omwegen: lussen die je recht trekt ---------- */
  $$('[data-omwegen]').forEach(function (el) {
    var kn = $$('button', el), a = kn.map(function () { return 1; }), doel = a.slice(), bezig = false, c = $('canvas', el), t = stil ? 1 : 0;
    var v = vlak(c, function (ctx, w, h) {
      if (h <= w) { draad(ctx, verdeel(lussen(w, h, a, (w - $('ol', el).getBoundingClientRect().width) / 2)), zwel(clamp(w * .009, 9, 13)), 'licht', t); return; }
      /* gsm: de draad zakt naast de zinnen */
      var q = [], top = c.getBoundingClientRect().top, L = baan(window.innerWidth), n = 1100;
      var mid = kn.map(function (b) { var r = b.getBoundingClientRect(); return r.top + r.height / 2 - top; });
      var r = Math.min(w * .27, 24), x0 = w * .3, vak = mid.length > 1 ? (mid[1] - mid[0]) : h / 6;
      for (var i = 0; i <= n; i++) {
        var u0 = i / n, y = lerp(-8, h + 8, u0), x = lerp(L, x0, glad(0, 46, y) * (1 - glad(h - 46, h, y))), z = 0;
        for (var j = 0; j < mid.length; j++) {
          var f = (y - mid[j]) / vak + .5;
          if (f >= 0 && f <= 1) {
            var u = glad(.1, .9, f) * TAU, m = r * a[j] * lerp(1, MAAT[j % 6], .6), op = 1 - Math.cos(u);
            y += m * (Math.sin(u) * 1.42 + HELT[j % 6] * op); x += m * op; z = Math.cos(u / 2); break;
          }
        }
        q.push([x, y, z]);
      }
      draad(ctx, verdeel(q), function (u) { return lerp(5, 8, glad(.01, .06, u) * (1 - glad(.94, .99, u))); }, 'licht', t);
    });
    function beweeg() {
      if (bezig) return; bezig = true; var vorig = null;
      requestAnimationFrame(function f(ts) {
        var rust = true, k = 1 - Math.pow(.86, vorig === null ? 1 : clamp((ts - vorig) / 16.7, .2, 4)); vorig = ts;
        for (var i = 0; i < a.length; i++) {
          var d = doel[i] - a[i];
          if (stil || Math.abs(d) < .004) a[i] = doel[i]; else { a[i] += d * k; rust = false; }
        }
        v.teken();
        if (rust) bezig = false; else requestAnimationFrame(f);
      });
    }
    kn.forEach(function (b, i) {
      b.addEventListener('click', function () {
        doel[i] = doel[i] ? 0 : 1; b.setAttribute('aria-pressed', doel[i] ? 'false' : 'true'); beweeg();
      });
    });
    if (!stil) inBeeld(c, function () { loop(1900, function (x) { t = ease(x); v.teken(); }); }, .15);
  });

  /* ---------- pakket tegenover maat ---------- */
  $$('[data-pakket]').forEach(function (el) {
    var namen = el.getAttribute('data-namen').split('|'), kn = $$('[data-kant]', el), tekst = $$('[data-kanttekst]', el);
    var t = 0, stand = 0, stop = null, c = $('canvas', el);
    c.style.cursor = 'pointer';
    var v = vlak(c, function (ctx, w, h) {
      var smal = w < 560, kol = smal ? 5 : 9, rij = smal ? 6 : 4, L = baan(w), R = w - L;
      var bin = Math.min(w - 2 * goot(), 1400), cel = Math.min(bin / kol, (h - 16) / rij), ox = (w - cel * kol) / 2, oy = (h - cel * rij) / 2;
      var ids = smal ? [[0, 1], [3, 0], [1, 3], [4, 4], [2, 5]] : [[1, 0], [3, 3], [4, 1], [6, 2], [7, 0]];
      function mid(q) { return [ox + (q[0] + .5) * cel, oy + (q[1] + .5) * cel]; }
      var P = ids.map(mid), hoek = [], i, M = [];
      P.forEach(function (q, i) { hoek.push(q); if (P[i + 1]) hoek.push(i % 2 ? [q[0], P[i + 1][1]] : [P[i + 1][0], q[1]]); });
      var strak = verdeel(omlijst(hoek, w, h, 'l', 'r', 26), 760);
      function kromme(u) {
        return smal ? [w * (.5 + .16 * Math.sin(u * 5.2 + .4)), lerp(34, h - 34, u)] : [lerp(L, R, u), h * (.5 - .15 * Math.sin(u * 5.6 - .5))];
      }
      for (i = 0; i < 5; i++) M.push(kromme(smal ? .06 + i * .22 : .13 + i * .185));
      var g = [[L, -8]];
      if (smal) { hermite(g, g[0], [0, 90], kromme(.03), [0, 60], 14, 0); for (i = 4; i <= 97; i++) g.push(kromme(i / 100)); hermite(g, kromme(.97), [60, 40], [R, h + 8], [0, 90], 14, 0); }
      else { hermite(g, g[0], [0, h * .8], kromme(.07), [w * .12, 0], 24, 0); for (i = 8; i <= 93; i++) g.push(kromme(i / 100)); hermite(g, kromme(.93), [w * .12, 0], [R, h + 8], [0, h * .8], 24, 0); }
      var u = ease(t), pad = meng(strak, verdeel(g, 760), t);
      /* het hele pakket */
      ctx.lineWidth = 1.25; ctx.strokeStyle = 'rgba(255,255,255,' + (.42 * (1 - glad(0, .55, t))) + ')';
      for (var r = 0; r < rij; r++) for (var k = 0; k < kol; k++) ctx.strokeRect(ox + k * cel + 3, oy + r * cel + 3, cel - 6, cel - 6);
      draad(ctx, pad, zwel(smal ? 8 : 12), 'ivoor');
      /* wat je er echt van gebruikt */
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      for (i = 0; i < 5; i++) {
        var x = lerp(P[i][0], M[i][0], u), y = lerp(P[i][1], M[i][1], u), b = lerp(cel - 6, smal ? 104 : clamp(w * .125, 92, 142), u), hh = lerp(cel - 6, smal ? 44 : 56, u);
        ctx.fillStyle = '#F5EDE6'; ctx.beginPath(); ctx.rect(x - b / 2, y - hh / 2, b, hh); ctx.fill();
        ctx.fillStyle = NACHT; ctx.font = '700 ' + (smal ? lerp(10, 14, u) : lerp(Math.min(14, cel * .165), 16, u)) + 'px Archivo, sans-serif';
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
    inBeeld(c, function () { setTimeout(function () { if (!zelf) zet(1); }, stil ? 0 : 1500); }, .6);
  });

  /* ---------- werkwijze: van buiten naar binnen, en er langs onder weer uit ---------- */
  $$('[data-spiraal]').forEach(function (el) {
    var c = $('canvas', el), plek = $('.spiraal__plek', el), st = $$('[data-stap]', el), n = st.length, nu = stil ? 1 : 0, uitloop = stil ? 1 : 0, stop = null, actief = -1;
    var buiten = c.getAttribute('data-buiten'), kern = c.getAttribute('data-kern');
    var stations = []; for (var i = 0; i < n; i++) stations.push(lerp(.075, .97, Math.pow(i / (n - 1), .92)));
    function maten() {
      var r = plek.getBoundingClientRect(), o = c.getBoundingClientRect();
      return { x: r.left - o.left + r.width / 2, y: r.top - o.top + r.height / 2, R: Math.min(r.width, r.height) / 2 - 20 };
    }
    function punt(u, m) {
      var r = lerp(m.R, m.R * (m.R < 190 ? .4 : .33), Math.pow(u, .92)), a = -Math.PI * .5 + u * TAU * 2.35;
      return [m.x + r * Math.cos(a), m.y + r * Math.sin(a), 1];
    }
    var v = vlak(c, function (ctx, w, h) {
      var m = maten(), q = [], i, k = 420, rad = 30, e = 4;
      for (i = 0; i <= k; i++) q.push(punt(i / k, m));
      var A = q[k], B = q[k - 1], s = Math.hypot(A[0] - B[0], A[1] - B[1]), yb = m.y + m.R + 34, xd = m.x + m.R * .02;
      hermite(q, A, [(A[0] - B[0]) / s * m.R * .5, (A[1] - B[1]) / s * m.R * .5], [xd, m.y + m.R * .66], [0, m.R * .5], 26, 0);
      boog(q, xd - rad, yb - rad, rad, 0, Math.PI / 2, 0);
      var pad = omlijst(q, w, h, 'l', 'l', rad), p = verdeel(pad), a0 = p.deel(pad.a), a1 = p.deel(pad.a + k);
      function deel(u) { return lerp(a0, a1, spi(u)); }
      function spi(u) { return (p.deel(pad.a + Math.round(u * k)) - a0) / (a1 - a0); }
      var d = clamp(m.R * .042, 8, 13), D = zwel(d), tot = uitloop > 0 && nu >= 1 ? lerp(a1, 1, uitloop) : nu <= 0 ? 0 : deel(nu);
      draad(ctx, p, D, 'donker', 1, .3);
      draad(ctx, p, D, 'donker', tot);
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      var f = clamp(m.R * .082, 12.5, 21), al = kern.split('|');
      ctx.fillStyle = '#fff'; ctx.font = '800 ' + f + 'px Archivo, sans-serif';
      al.forEach(function (z, k) { ctx.fillText(z, m.x - m.R * .035, m.y + (k - (al.length - 1) / 2) * f * 1.18 - m.R * .02); });
      ctx.font = '700 ' + clamp(m.R * .06, 14, 16) + 'px Archivo, sans-serif'; ctx.textAlign = 'right';
      ctx.fillText(buiten, m.x - m.R * .1, m.y - m.R - 24);
      ctx.textAlign = 'center';
      stations.forEach(function (u, k) {
        var q = punt(u, m), aan = nu >= u - .012, s = k === actief ? 19 : m.R < 190 ? 13 : 15;
        ctx.beginPath(); ctx.arc(q[0], q[1], s + 4, 0, TAU); ctx.fillStyle = '#0A0412'; ctx.fill();
        ctx.beginPath(); ctx.arc(q[0], q[1], s, 0, TAU); ctx.fillStyle = k === actief ? '#fff' : '#1B0E20'; ctx.fill();
        ctx.lineWidth = 2; ctx.strokeStyle = aan || k === actief ? '#fff' : 'rgba(255,255,255,.55)'; ctx.stroke();
        ctx.fillStyle = k === actief ? NACHT : '#fff'; ctx.font = '750 14px Archivo, sans-serif'; ctx.fillText(k + 1, q[0], q[1] + 1);
      });
    });
    function naar(u, duur, daarna) { if (stop) stop(); var a = nu; stop = loop(duur, function (x) { nu = lerp(a, u, ease(x)); v.teken(); }, daarna); }
    function eruit() { if (uitloop < 1) stop = loop(700, function (x) { uitloop = x; v.teken(); }); }
    function kies(k) {
      actief = k;
      st.forEach(function (s, j) { s.setAttribute('aria-expanded', j === k ? 'true' : 'false'); s.parentNode.classList.toggle('is-aan', j === k); });
      naar(k === n - 1 ? 1 : stations[k], 900, k === n - 1 ? eruit : null);
    }
    st.forEach(function (s, k) { s.addEventListener('click', function () { kies(k); }); });
    c.addEventListener('click', function (e) {
      var r = c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, b = -1, m = 34, mt = maten();
      stations.forEach(function (u, k) { var q = punt(u, mt), d = Math.hypot(q[0] - x, q[1] - y); if (d < m) { m = d; b = k; } });
      if (b >= 0) kies(b);
    });
    inBeeld(c, function () { if (actief < 0) { actief = 0; st[0].setAttribute('aria-expanded', 'true'); st[0].parentNode.classList.add('is-aan'); if (!stil) naar(1, 2600, eruit); else v.teken(); } }, .25);
  });

  /* ---------- de draad in de andere hoofdstukken en op de subpagina's ---------- */
  $$('canvas[data-lijn]').forEach(function (c) {
    var soort = c.getAttribute('data-lijn'), kleur = c.getAttribute('data-kleur') || 'donker', loopt = c.hasAttribute('data-loopt'), t = stil ? 1 : 0;
    var v = vlak(c, function (ctx, w, h) {
      var L = baan(w), rad = 38, D = dikte(w, h), q;
      if (soort === 'plan') {
        q = skyline(w, h, loopt ? h - rad - 4 : h * .86, loopt ? L + rad : -40, loopt ? w - L - rad : w + 40);
        if (loopt) q = omlijst(q.reverse(), w, h, 'r', 'l', rad);
        draad(ctx, verdeel(q), loopt ? zwel(D) : D, kleur, t); return;
      }
      q = verdwijn(w, h, loopt ? L + rad : -30, loopt ? w - L - rad : w + 30);
      if (loopt) q = omlijst(q, w, h, 'l', 'r', rad);
      var d = loopt ? baandikte() : D * 1.3;
      draad(ctx, verdeel(q), function (u) { return u < .12 ? lerp(d, D * 1.3, glad(.02, .1, u)) : lerp(D * 1.3, 2, glad(.1, .86, u)); }, kleur, t);
    });
    if (!stil) inBeeld(c, function () { loop(2200, function (x) { t = ease(x); v.teken(); }); }, .2);
  });

  /* ---------- portretten: kleur bij hover; op een aanraakscherm zodra ze in het midden staan ---------- */
  if (window.matchMedia('(hover: none)').matches && 'IntersectionObserver' in window) {
    var kijk = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle('is-kleur', e.isIntersecting); }); }, { rootMargin: '-34% 0px -34% 0px' });
    $$('.roedel li').forEach(function (li) { kijk.observe(li); });
  }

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
      r.setAttribute('aria-valuetext', r.getAttribute('data-stap-tekst').replace('%', s + 1));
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
    var zetMenu = function (open) {
      burger.setAttribute('aria-expanded', open ? 'true' : 'false'); root.classList.toggle('menu-open', open);
      $$('main, .voet').forEach(function (e) { e.inert = open; });
    };
    burger.addEventListener('click', function () { zetMenu(burger.getAttribute('aria-expanded') !== 'true'); });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) zetMenu(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && root.classList.contains('menu-open')) { zetMenu(false); burger.focus(); } });
    window.matchMedia('(min-width: 1081px)').addEventListener('change', function (e) { if (e.matches) zetMenu(false); });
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
