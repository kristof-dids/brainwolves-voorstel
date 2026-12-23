/* Brainwolves: rustige beweging. Niets vraagt aandacht; alles loopt traag, zoals de kleur in de banner van brainwolves.be. */
(function () {
  'use strict';
  var root = document.documentElement, TAU = Math.PI * 2;
  var stil = window.matchMedia('(prefers-reduced-motion: reduce)').matches, rust = false;

  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  /* meldt telkens of een element in beeld is */
  function volg(el, fn, opties) {
    if (!('IntersectionObserver' in window)) { fn(true); return; }
    new IntersectionObserver(function (es) { fn(es[es.length - 1].isIntersecting); }, opties || {}).observe(el);
  }

  /* ---------- het netwerk uit de oorspronkelijke site: punten die amper bewegen ---------- */
  var klok = 0, vorig = null, beeld = 0;
  var netten = $$('[data-netwerk]').map(function (c) {
    var ctx = c.getContext('2d'), n = { zicht: false, w: 0, h: 0, pt: [] };
    n.teken = function (t) {
      var w = n.w, h = n.h, ver = 132, lagen = [[], [], []], i, j;
      if (!w) return;
      var q = n.pt.map(function (p) {
        return [p[0] * w + p[2] * Math.sin(t / p[3] * TAU + p[4]), p[1] * h + p[2] * Math.cos(t / p[5] * TAU + p[4])];
      });
      ctx.clearRect(0, 0, w, h);
      for (i = 0; i < q.length; i++) {
        for (j = i + 1; j < q.length; j++) {
          var l = Math.hypot(q[i][0] - q[j][0], q[i][1] - q[j][1]);
          if (l < ver) lagen[Math.floor(l / ver * 3)].push([q[i], q[j]]);
        }
      }
      lagen.forEach(function (lijnen, k) {
        ctx.strokeStyle = 'rgba(255,255,255,' + [.1, .06, .025][k] + ')';
        ctx.lineWidth = 1;
        ctx.beginPath();
        lijnen.forEach(function (r) { ctx.moveTo(r[0][0], r[0][1]); ctx.lineTo(r[1][0], r[1][1]); });
        ctx.stroke();
      });
      ctx.fillStyle = 'rgba(255,255,255,.2)';
      ctx.beginPath();
      q.forEach(function (p) { ctx.moveTo(p[0] + 1.6, p[1]); ctx.arc(p[0], p[1], 1.6, 0, TAU); });
      ctx.fill();
    };
    /* elk punt heeft een vaste plaats, dus geen sprong bij herschalen */
    n.meet = function () {
      var r = c.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, 2);
      if (!r.width || !r.height) return;
      n.w = r.width; n.h = r.height;
      c.width = Math.round(r.width * d); c.height = Math.round(r.height * d);
      ctx.setTransform(d, 0, 0, d, 0, 0);
      var aantal = Math.max(30, Math.min(120, Math.round(n.w * n.h / 9500)));
      n.pt = [];
      for (var i = 1; i <= aantal; i++) {
        var a = Math.sin(i * 12.9898) * 43758.5, b = Math.sin(i * 78.233) * 12543.1, e = Math.sin(i * 39.42) * 9631.7;
        a -= Math.floor(a); b -= Math.floor(b); e -= Math.floor(e);
        n.pt.push([a, b, 9 + e * 13, 46 + e * 34, i * 2.4, 58 + a * 30]); /* uitslag in px, omlooptijd in seconden */
      }
      n.teken(klok);
    };
    new ResizeObserver(n.meet).observe(c);
    volg(c, function (z) { n.zicht = z; });
    return n;
  });
  function stap(ts) {
    requestAnimationFrame(stap);
    if (rust || document.hidden) { vorig = null; return; }
    if (ts - beeld < 30) return; /* zo traag dat dertig beelden per seconde volstaan */
    beeld = ts;
    if (vorig !== null) klok += Math.min(.1, (ts - vorig) / 1000);
    vorig = ts;
    netten.forEach(function (n) { if (n.zicht) n.teken(klok); });
  }
  if (netten.length && !stil) requestAnimationFrame(stap);

  /* ---------- het spoor wandelt enkel als het in beeld is ---------- */
  $$('[data-spoor]').forEach(function (el) { volg(el, function (z) { el.classList.toggle('loopt', z); }); });

  /* ---------- beweging stilzetten ---------- */
  var knoppen = $$('[data-rust]');
  function zetRust(aan) {
    rust = aan;
    root.classList.toggle('stil', aan);
    knoppen.forEach(function (k) { k.setAttribute('aria-pressed', aan ? 'true' : 'false'); });
    try { sessionStorage.setItem('bw-rust', aan ? '1' : ''); } catch (e) { /* geen opslag: dan geldt het voor deze pagina */ }
  }
  try { if (sessionStorage.getItem('bw-rust')) zetRust(true); } catch (e) { /* idem */ }
  knoppen.forEach(function (k) { k.addEventListener('click', function () { zetRust(!rust); }); });

  /* ---------- portretten: op een aanraakscherm komt de kleur zodra ze in het midden staan ---------- */
  if (window.matchMedia('(hover: none)').matches) {
    $$('.roedel li').forEach(function (li) {
      volg(li, function (z) { li.classList.toggle('is-kleur', z); }, { rootMargin: '-34% 0px -34% 0px' });
    });
  }

  /* ---------- balken: het denkwerk groeit traag naar zijn deel ---------- */
  $$('[data-balken]').forEach(function (el) {
    if (stil || !('IntersectionObserver' in window)) return;
    el.classList.add('wacht');
    volg(el, function (z) { if (z) el.classList.remove('wacht'); }, { threshold: .5 });
  });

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
    window.matchMedia('(min-width: 1140px)').addEventListener('change', function (e) { if (e.matches) zetMenu(false); });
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
