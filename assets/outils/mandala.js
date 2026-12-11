/* MeditaDream · outil « mandala animé » (11-12-2026) : mandala génératif et kaléidoscope à dessiner. Aucune dépendance.
   Quatre couronnes sont dessinées une seule fois par graine (canvas hors écran), puis tournées, agrandies et éclairées à
   chaque image : très peu de calcul, fluide sur téléphone. Modes : méditatif (très lent), transe (spirale et anneaux qui
   s'éloignent lentement, aucun clignotement), dessin (chaque trait se répète en symétrie). Mouvement réduit : image fixe.
   Lien partageable : #m=<graine en base 36>.<palette>. L'image PNG n'est créée que sur demande (bouton « Enregistrer »). */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.md'); if (!root) return;
  var C = M.D.mandala || {}, T = M.D.t || {};
  var $ = function (s) { return root.querySelector(s); };
  var el = {
    scene: $('.md-scene'), cv: $('.md-cv'), aide: $('.md-aide'), i1: $('.md-i1'), go: $('.md-go'), stop: $('.md-stop'),
    pe: $('.md-pe'), fin: $('.md-fin'), dire: $('.md-dire'), vol: $('.md-vol input'), volb: $('.md-vol'),
    annuler: $('.md-annuler'), effacer: $('.md-effacer'), miroir: $('#md-miroir')
  };
  var g = el.cv.getContext && el.cv.getContext('2d'); if (!g || !C.palettes) return;
  var TAU = Math.PI * 2, U = 0.94, titre0 = document.title;

  // ───────────── réglages (gardés dans ce navigateur) ─────────────
  var R0 = M.lit('mandala', {}) || {};
  function parmi(v, l, d) { return l.indexOf(v) >= 0 ? v : d; }
  var reg = {
    mode: parmi(R0.mode, C.modes, C.defaut.mode), pal: C.palettes[R0.pal] ? R0.pal : C.defaut.pal,
    duree: parmi(+R0.duree, C.durees, C.defaut.duree), son: parmi(R0.son, C.sons, C.defaut.son),
    vol: typeof R0.vol === 'number' ? Math.max(0, Math.min(1, R0.vol)) : 0.7,
    sym: parmi(+R0.sym, C.syms, C.defaut.sym), miroir: R0.miroir !== false, trait: parmi(R0.trait, C.traits, C.defaut.trait),
    graine: typeof R0.graine === 'number' ? R0.graine >>> 0 : C.graine
  };
  var h0 = (location.hash || '').match(/^#m=([0-9a-z]{1,8})(?:\.([a-z]+))?$/);
  if (h0) { reg.graine = parseInt(h0[1], 36) >>> 0; if (h0[2] && C.palettes[h0[2]]) reg.pal = h0[2]; if (reg.mode === 'dessin') reg.mode = 'meditatif'; }
  function garde() { M.garde('mandala', reg); }

  // ───────────── outils de dessin ─────────────
  function alea(s) {
    return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
  }
  function rgba(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a < 0 ? 0 : a > 1 ? 1 : a).toFixed(3) + ')'; }
  var spr = {};
  function sprite(c) {          // un point de lumière flou, dessiné une seule fois par couleur
    var k = String(c); if (spr[k]) return spr[k];
    var cv = document.createElement('canvas'); cv.width = cv.height = 64;
    var x = cv.getContext('2d'), q = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(0.16, rgba(c, 0.9)); q.addColorStop(0.42, rgba(c, 0.22)); q.addColorStop(1, rgba(c, 0));
    x.fillStyle = q; x.fillRect(0, 0, 64, 64);
    return (spr[k] = cv);
  }
  function petale(x, f, r0, r1, w) {   // un pétale couché sur l'axe des x, de r0 à r1, demi-largeur w
    var L = r1 - r0; x.beginPath(); x.moveTo(r0, 0);
    if (f === 'lotus') { x.bezierCurveTo(r0 + 0.2 * L, w * 1.3, r0 + 0.72 * L, w * 0.95, r1, 0); x.bezierCurveTo(r0 + 0.72 * L, -w * 0.95, r0 + 0.2 * L, -w * 1.3, r0, 0); }
    else if (f === 'amande') { x.quadraticCurveTo(r0 + 0.5 * L, w * 1.9, r1, 0); x.quadraticCurveTo(r0 + 0.5 * L, -w * 1.9, r0, 0); }
    else if (f === 'goutte') { var q = Math.min(w, L * 0.38); x.quadraticCurveTo(r0 + 0.5 * L, q * 1.05, r1 - q, q); x.arc(r1 - q, 0, q, Math.PI / 2, -Math.PI / 2, true); x.quadraticCurveTo(r0 + 0.5 * L, -q * 1.05, r0, 0); }
    else { x.bezierCurveTo(r0 + 0.45 * L, w * 1.7, r0 + 0.62 * L, w * 0.15, r1, 0); x.bezierCurveTo(r0 + 0.62 * L, -w * 0.15, r0 + 0.45 * L, -w * 1.7, r0, 0); }
    x.closePath();
  }
  function cercle(x, r, lw, st) { x.beginPath(); x.arc(0, 0, r, 0, TAU); x.lineWidth = lw; x.strokeStyle = st; x.stroke(); }
  function perles(x, n, r, ra, fs, dec) {
    x.fillStyle = fs; x.beginPath();
    for (var i = 0; i < n; i++) { var a = (i + dec) * TAU / n, px = Math.cos(a) * r, py = Math.sin(a) * r; x.moveTo(px + ra, py); x.arc(px, py, ra, 0, TAU); }
    x.fill();
  }
  function arches(x, n, r, lw, st, dec) {      // une dentelle de demi-cercles posés sur un cercle
    var h = r * Math.sin(Math.PI / n), b = r * Math.cos(Math.PI / n); x.beginPath();
    for (var i = 0; i < n; i++) {
      var a = (i + dec + 0.5) * TAU / n, cx = Math.cos(a) * b, cy = Math.sin(a) * b;
      x.moveTo(cx + Math.cos(a - Math.PI / 2) * h, cy + Math.sin(a - Math.PI / 2) * h); x.arc(cx, cy, h, a - Math.PI / 2, a + Math.PI / 2);
    }
    x.lineWidth = lw; x.strokeStyle = st; x.stroke();
  }
  function etoile(x, n, r, k, lw, st, dec) {   // polygone étoilé {n/k}
    x.beginPath();
    for (var i = 0; i < n; i++) { var a = (i + dec) * TAU / n, b = (i + k + dec) * TAU / n; x.moveTo(Math.cos(a) * r, Math.sin(a) * r); x.lineTo(Math.cos(b) * r, Math.sin(b) * r); }
    x.lineWidth = lw; x.strokeStyle = st; x.stroke();
  }
  function rosace(x, m, rho, lw, st, fs) {     // des cercles qui se croisent au centre : une fleur
    x.beginPath();
    for (var i = 0; i < m; i++) { var a = i * TAU / m, cx = Math.cos(a) * rho, cy = Math.sin(a) * rho; x.moveTo(cx + rho, cy); x.arc(cx, cy, rho, 0, TAU); }
    x.fillStyle = fs; x.fill(); x.lineWidth = lw; x.strokeStyle = st; x.stroke();
  }
  function rayons(x, n, r0, r1, lw, st, dec) {
    x.beginPath();
    for (var i = 0; i < n; i++) { var a = (i + dec) * TAU / n; x.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); x.lineTo(Math.cos(a) * r1, Math.sin(a) * r1); }
    x.lineWidth = lw; x.strokeStyle = st; x.stroke();
  }

  // ───────────── le mandala d'une graine : 4 couronnes (+ la spirale de la transe) ─────────────
  var FORMES = ['lotus', 'amande', 'goutte', 'dome'];
  function construit(S, graine, pal, avecSpirale) {
    var r = alea(graine), pick = function (a) { return a[Math.floor(r() * a.length)]; }, ent = function (a, b) { return a + (b - a) * r(); };
    var p = C.palettes[pal], u = S / 2 * U, k = Math.max(0.6, S / 800), px = 1 / u;
    var N = pick([6, 8, 8, 9, 10, 12, 12, 12, 14, 16]), N2 = N < 10 ? N * 2 : N, d2 = N2 === N ? 0.5 : 0;
    var f = [pick(FORMES), pick(FORMES), pick(FORMES), pick(FORMES), pick(FORMES)], deco = pick(['etoile', 'arches', 'feuilles']), ray = r() < 0.6;
    var lg = [ent(0.75, 1.1), ent(0.8, 1.1), ent(0.85, 1.25), ent(0.7, 1.05), ent(0.8, 1.1)];
    var rr = [ent(0.15, 0.19), ent(0.33, 0.37), ent(0.41, 0.46), ent(0.65, 0.71), ent(0.86, 0.9)], rho = ent(0.05, 0.072), kk = N2 >= 12 ? pick([2, 3]) : 2;
    function toile(rmax) {
      var cs = Math.ceil(2 * rmax * u + 24 * k), cv = document.createElement('canvas'); cv.width = cv.height = cs;
      var x = cv.getContext('2d'); x.translate(cs / 2, cs / 2); x.scale(u, u); x.lineJoin = 'round'; x.lineCap = 'round';
      return { cv: cv, x: x };
    }
    function ronde(x, o) {
      var w = Math.sin(Math.PI / o.n) * (o.r0 + o.r1) / 2 * o.w, L = o.r1 - o.r0, q = x.createLinearGradient(o.r0, 0, o.r1, 0);
      q.addColorStop(0, rgba(p[o.c[0]], o.a[0])); q.addColorStop(0.55, rgba(p[o.c[1]], o.a[1])); q.addColorStop(1, rgba(p[o.c[2]], o.a[2]));
      for (var i = 0; i < o.n; i++) {
        x.save(); x.rotate((i + (o.dec || 0)) * TAU / o.n);
        petale(x, o.f, o.r0, o.r1, w); x.fillStyle = q; x.fill();
        if (o.lueur) { x.shadowColor = rgba(p[2], 0.85); x.shadowBlur = 7 * k; }
        x.lineWidth = o.lw * k * px; x.strokeStyle = rgba(p[o.t], o.ta); x.stroke(); x.shadowBlur = 0;
        if (o.inte) { petale(x, o.f, o.r0 + L * 0.14, o.r0 + L * 0.68, w * 0.42); x.lineWidth = o.lw * 0.7 * k * px; x.strokeStyle = rgba(p[4], o.inte); x.stroke(); }
        if (o.bout) { x.beginPath(); x.arc(o.r1 + o.bout * 2.2, 0, o.bout, 0, TAU); x.fillStyle = rgba(p[4], 0.9); x.fill(); }
        x.restore();
      }
    }
    // 0 · le cœur : une rosace de cercles et une première fleur
    var c0 = toile(0.27), x = c0.x, m = N % 2 ? N : (N > 8 ? N / 2 : N);
    rosace(x, m, rho, 1.1 * k * px, rgba(p[3], 0.7), rgba(p[1], 0.1));
    ronde(x, { n: N, r0: 0.03, r1: rr[0], w: lg[0], f: f[0], c: [1, 2, 3], a: [0.25, 0.55, 0.85], t: 4, ta: 0.85, lw: 1.2, lueur: 1, inte: 0.45 });
    cercle(x, rr[0] + 0.02, 1 * k * px, rgba(p[3], 0.55));
    perles(x, N * 2, rr[0] + 0.048, 0.0065, rgba(p[4], 0.9), 0.5);
    // 1 · deux rangs de pétales, l'un derrière l'autre
    var c1 = toile(0.5); x = c1.x;
    ronde(x, { n: N, r0: 0.17, r1: rr[1], w: lg[1], f: f[1], dec: 0.5, c: [0, 1, 2], a: [0.08, 0.42, 0.62], t: 2, ta: 0.6, lw: 1 });
    ronde(x, { n: N, r0: 0.18, r1: rr[2], w: lg[2], f: f[2], c: [1, 2, 3], a: [0.12, 0.5, 0.8], t: 4, ta: 0.9, lw: 1.3, lueur: 1, inte: 0.5, bout: 0.007 });
    cercle(x, 0.48, 0.9 * k * px, rgba(p[3], 0.5)); cercle(x, 0.493, 0.7 * k * px, rgba(p[3], 0.32));
    // 2 · une géométrie (étoile, arches ou feuilles) sous une couronne de pétales
    var c2 = toile(0.76); x = c2.x;
    if (deco === 'etoile') etoile(x, N2, 0.6, kk, 0.9 * k * px, rgba(p[3], 0.42), d2);
    else if (deco === 'arches') { arches(x, N2, 0.56, 1 * k * px, rgba(p[3], 0.55), d2); perles(x, N2, 0.56, 0.006, rgba(p[4], 0.85), d2); }
    else for (var i = 0; i < N2; i++) {
      x.save(); x.rotate((i + d2 + 0.5) * TAU / N2); x.translate(0.585, 0); x.rotate(Math.PI / 2); petale(x, 'amande', -0.04, 0.04, 0.016);
      x.fillStyle = rgba(p[2], 0.45); x.fill(); x.lineWidth = 0.8 * k * px; x.strokeStyle = rgba(p[3], 0.8); x.stroke(); x.restore();
    }
    ronde(x, { n: N2, r0: 0.5, r1: rr[3], w: lg[3], f: f[3], dec: d2, c: [0, 1, 2], a: [0.04, 0.46, 0.8], t: 3, ta: 0.88, lw: 1.1, lueur: 1, inte: 0.38 });
    if (ray) rayons(x, N2 * 2, 0.505, 0.54, 0.8 * k * px, rgba(p[3], 0.4), 0.25);
    perles(x, N2 * 2, rr[3] + 0.03, 0.005, rgba(p[4], 0.8), 0.25);
    // 3 · la grande couronne et sa dentelle
    var c3 = toile(1); x = c3.x;
    var na = N2 * 2, ra = 0.985 / (Math.cos(Math.PI / na) + Math.sin(Math.PI / na));
    ronde(x, { n: N2, r0: 0.7, r1: rr[4], w: lg[4], f: f[4], dec: d2 ? 0 : 0.5, c: [0, 1, 2], a: [0.05, 0.36, 0.66], t: 3, ta: 0.85, lw: 1.2, lueur: 1, inte: 0.42, bout: 0.006 });
    arches(x, na, ra, 0.9 * k * px, rgba(p[3], 0.5), 0.25);
    cercle(x, ra * Math.cos(Math.PI / na), 0.8 * k * px, rgba(p[3], 0.36));
    perles(x, na, ra, 0.0048, rgba(p[4], 0.75), 0.25);
    // étincelles (posées sur les couronnes, elles tournent avec elles)
    var e = [];
    for (i = 0; i < 22; i++) e.push({ c: i % 4, a: r() * TAU, r: [ent(0.08, 0.22), ent(0.25, 0.46), ent(0.5, 0.74), ent(0.76, 0.97)][i % 4], w: ent(0.7, 1.25), ph: r() * TAU, z: ent(0.8, 1.6) });
    var res = { S: S, n: N, c: [{ cv: c0.cv, v: 0.55 }, { cv: c1.cv, v: -0.8 }, { cv: c2.cv, v: 0.62 }, { cv: c3.cv, v: -0.42 }], e: e, spi: null, bras: N2 };
    res.c.forEach(function (c) { c.fl = flou(c.cv); });
    if (avecSpirale) spirale(res, p);
    return res;
  }
  function flou(cv) {           // une copie très floue (réduite puis agrandie) : le halo d'une couronne, fait une seule fois
    var a = document.createElement('canvas'), w = Math.max(8, Math.round(cv.width / 4)); a.width = a.height = w; a.getContext('2d').drawImage(cv, 0, 0, w, w);
    var b = document.createElement('canvas'), w2 = Math.max(4, Math.round(cv.width / 12)); b.width = b.height = w2; b.getContext('2d').drawImage(a, 0, 0, w2, w2);
    return b;
  }
  function spirale(m, p) {        // la spirale de la transe : des bras logarithmiques, du cœur vers le bord
    var S = m.S, u = S / 2 * U, k = Math.max(0.6, S / 800), cs = Math.ceil(2 * u + 24 * k), cv = document.createElement('canvas');
    cv.width = cv.height = cs; var x = cv.getContext('2d'); x.translate(cs / 2, cs / 2); x.scale(u, u); x.lineCap = 'round';
    var q = x.createRadialGradient(0, 0, 0.04, 0, 0, 1);
    q.addColorStop(0, rgba(p[3], 0)); q.addColorStop(0.2, rgba(p[4], 0.8)); q.addColorStop(0.62, rgba(p[3], 0.62)); q.addColorStop(1, rgba(p[2], 0));
    x.strokeStyle = q; x.lineWidth = 2.3 * k / u;
    for (var i = 0; i < m.bras; i++) {
      x.beginPath();
      for (var j = 0; j <= 96; j++) { var th = j / 96 * 5.2, ra = 0.04 * Math.exp(0.62 * th), a = i * TAU / m.bras + th; if (j) x.lineTo(Math.cos(a) * ra, Math.sin(a) * ra); else x.moveTo(Math.cos(a) * ra, Math.sin(a) * ra); }
      x.stroke();
    }
    m.spi = cv; m.spiFl = flou(cv);
  }

  // ───────────── une image ─────────────
  function fond(x, S, p, f) {
    var h = x.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    h.addColorStop(0, rgba(p[1], 0.26 * f)); h.addColorStop(0.55, rgba(p[0], 0.16 * f)); h.addColorStop(1, rgba(p[0], 0));
    x.fillStyle = h; x.fillRect(0, 0, S, S);
  }
  function compose(x, S, t, m, an, aS, kt) {
    var p = C.palettes[reg.pal], u = S / 2 * U, k = Math.max(0.6, S / 800), z = S / m.S, calme = M.reduit, i, w;
    var amp = calme ? 0 : 0.022 + 0.016 * kt, per = 11 - 2 * kt;
    fond(x, S, p, 1 + 0.35 * kt);
    x.save(); x.translate(S / 2, S / 2); x.globalCompositeOperation = 'screen';
    if (kt > 0.01 && m.spi) {
      x.save(); x.rotate(aS); w = m.spi.width * z;
      x.globalCompositeOperation = 'lighter'; x.globalAlpha = 0.5 * kt; x.drawImage(m.spiFl, -w / 2, -w / 2, w, w);
      x.globalCompositeOperation = 'screen'; x.globalAlpha = 0.85 * kt; x.drawImage(m.spi, -w / 2, -w / 2, w, w); x.restore();
    }
    for (i = m.c.length - 1; i >= 0; i--) {    // de l'extérieur vers le cœur ; chaque couronne respire avec un léger retard
      var c = m.c[i], s = 1 + amp * Math.sin(TAU * t / per - i * 0.9);
      var al = calme ? 1 : 0.86 + 0.14 * Math.sin(TAU * t / 13 + i * 1.7);
      w = c.cv.width * z * s; x.save(); x.rotate(an[i]);
      x.globalCompositeOperation = 'lighter'; x.globalAlpha = al * 0.55; x.drawImage(c.fl, -w / 2, -w / 2, w, w);
      x.globalCompositeOperation = 'screen'; x.globalAlpha = al; x.drawImage(c.cv, -w / 2, -w / 2, w, w); x.restore();
    }
    if (kt > 0.01 && !calme) {                 // anneaux qui s'éloignent très lentement du centre
      for (i = 0; i < 5; i++) {
        var f = (t / 16 + i / 5) % 1;
        x.lineWidth = (1 + 1.4 * f) * k; x.strokeStyle = rgba(p[3], 0.3 * kt * Math.sin(Math.PI * f));
        x.beginPath(); x.arc(0, 0, (0.06 + 0.94 * Math.pow(f, 1.35)) * u, 0, TAU); x.stroke();
      }
    }
    x.globalCompositeOperation = 'lighter';
    var sa = sprite(p[4]);
    for (i = 0; i < m.e.length; i++) {          // étincelles : elles s'allument et s'éteignent sur plusieurs secondes
      var e = m.e[i], al = calme ? 0.35 : Math.pow(Math.max(0, Math.sin(t * e.w * 0.9 + e.ph)), 3) * 0.8;
      if (al < 0.02) continue;
      var aa = e.a + an[e.c], d = e.r * u, zz = e.z * 5 * k;
      x.globalAlpha = al; x.drawImage(sa, Math.cos(aa) * d - zz, Math.sin(aa) * d - zz, 2 * zz, 2 * zz);
    }
    x.globalAlpha = 1;
    var pul = calme ? 0.5 : 0.5 + 0.5 * Math.sin(TAU * t / per), rb = (0.06 + 0.018 * pul) * u, b = x.createRadialGradient(0, 0, 0, 0, 0, rb);
    b.addColorStop(0, rgba(p[4], 0.95)); b.addColorStop(0.28, rgba(p[3], 0.5 + 0.2 * pul)); b.addColorStop(1, rgba(p[3], 0));
    x.fillStyle = b; x.beginPath(); x.arc(0, 0, rb, 0, TAU); x.fill();
    x.restore(); x.globalCompositeOperation = 'source-over';
  }

  // ───────────── kaléidoscope : chaque trait se répète en symétrie ─────────────
  var traits = [], gardeEfface = null, enCours = null, couche = null, angD = 0, geste = 0;
  function chemin(pts) {
    var c = new Path2D(), n = pts.length, i; c.moveTo(pts[0][0], pts[0][1]);
    if (n < 3) { c.lineTo(pts[n - 1][0] + 0.0006, pts[n - 1][1] + 0.0006); return c; }
    for (i = 1; i < n - 1; i++) c.quadraticCurveTo(pts[i][0], pts[i][1], (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2);
    c.lineTo(pts[n - 1][0], pts[n - 1][1]); return c;
  }
  function trace(x, tr, u, k, p) {             // x est déjà centré ; le trait est en unités du mandala
    var ch = tr.ch || chemin(tr.p), lw = C.epaisseurs[tr.w] * k / u, q = x.createRadialGradient(0, 0, 0, 0, 0, 1);
    q.addColorStop(0, rgba(p[4], 1)); q.addColorStop(0.3, rgba(p[3], 1)); q.addColorStop(0.68, rgba(p[2], 1)); q.addColorStop(1, rgba(p[3], 1));
    x.save(); x.scale(u, u); x.lineJoin = 'round'; x.lineCap = 'round'; x.strokeStyle = q;
    for (var j = 0; j < tr.s; j++) for (var mi = 0; mi < (tr.m ? 2 : 1); mi++) {
      x.save(); x.rotate(j * TAU / tr.s); if (mi) x.scale(1, -1);
      x.globalCompositeOperation = 'lighter'; x.globalAlpha = 0.13; x.lineWidth = lw * 3.4; x.stroke(ch);
      x.globalCompositeOperation = 'source-over'; x.globalAlpha = 0.95; x.lineWidth = lw; x.stroke(ch);
      x.restore();
    }
    x.restore();
  }
  function refaitCouche() {
    if (!couche) return;
    var x = couche.getContext('2d'), S2 = couche.width, p = C.palettes[reg.pal];
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, S2, S2); x.translate(S2 / 2, S2 / 2);
    traits.forEach(function (tr) { trace(x, tr, S2 / 2 * U, Math.max(0.6, S2 / 800), p); });
    x.setTransform(1, 0, 0, 1, 0, 0);
  }
  function composeDessin(x, S, avecReperes) {
    var p = C.palettes[reg.pal], u = S / 2 * U, k = Math.max(0.6, S / 800);
    fond(x, S, p, 0.6);
    x.save(); x.translate(S / 2, S / 2); x.rotate(angD);
    if (avecReperes) {
      var vide = !traits.length && !enCours;
      x.strokeStyle = rgba(p[3], vide ? 0.24 : 0.09); x.lineWidth = k; x.setLineDash([2 * k, 7 * k]); x.beginPath(); x.arc(0, 0, u, 0, TAU);
      for (var i = 0; i < reg.sym; i++) { var a = i * TAU / reg.sym; x.moveTo(0, 0); x.lineTo(Math.cos(a) * u, Math.sin(a) * u); }
      x.stroke(); x.setLineDash([]);
    }
    if (couche) x.drawImage(couche, -S / 2, -S / 2, S, S);
    if (enCours) trace(x, enCours, u, k, p);
    x.restore();
  }
  function point(e) {
    var b = el.cv.getBoundingClientRect(), x = ((e.clientX - b.left) / b.width * 2 - 1) / U, y = ((e.clientY - b.top) / b.height * 2 - 1) / U;
    var c = Math.cos(-angD), s = Math.sin(-angD); return [x * c - y * s, x * s + y * c];
  }
  el.cv.addEventListener('pointerdown', function (e) {
    if (reg.mode !== 'dessin' || e.button > 0) return;
    e.preventDefault(); try { el.cv.setPointerCapture(e.pointerId); } catch (er) {}
    enCours = { p: [point(e)], s: reg.sym, m: reg.miroir, w: reg.trait }; geste = performance.now() / 1000;
    el.aide.hidden = true; demande();
  });
  el.cv.addEventListener('pointermove', function (e) {
    if (!enCours) return;
    var lst = (e.getCoalescedEvents && e.getCoalescedEvents()) || []; if (!lst.length) lst = [e];
    for (var i = 0; i < lst.length; i++) {
      var q = point(lst[i]), l = enCours.p[enCours.p.length - 1];
      if (Math.abs(q[0] - l[0]) + Math.abs(q[1] - l[1]) > 0.004) enCours.p.push(q);
    }
    demande();
  });
  function lache() {
    if (!enCours || !couche) { enCours = null; return; }
    var tr = enCours; enCours = null; tr.ch = chemin(tr.p); traits.push(tr); gardeEfface = null;
    var x = couche.getContext('2d'); x.setTransform(1, 0, 0, 1, couche.width / 2, couche.height / 2);
    trace(x, tr, couche.width / 2 * U, Math.max(0.6, couche.width / 800), C.palettes[reg.pal]); x.setTransform(1, 0, 0, 1, 0, 0);
    geste = performance.now() / 1000; boutons(); demande();
  }
  el.cv.addEventListener('pointerup', lache); el.cv.addEventListener('pointercancel', lache);
  function annule() { if (traits.length) traits.pop(); else if (gardeEfface) { traits = gardeEfface; gardeEfface = null; } refaitCouche(); boutons(); demande(); }
  function efface() { if (!traits.length) return; gardeEfface = traits; traits = []; refaitCouche(); boutons(); M.bulle(M.t('efface_ok')); demande(); }
  function boutons() {
    el.annuler.disabled = !traits.length && !gardeEfface; el.effacer.disabled = !traits.length;
    el.aide.hidden = !(reg.mode === 'dessin' && !traits.length && !enCours);
  }

  // ───────────── boucle d'animation ─────────────
  var mand = null, angs = [0, 0, 0, 0], angS = 0, kT = reg.mode === 'transe' ? 1 : 0, raf = 0, last = 0, visible = true, S = 0, ancien = null, fondu0 = 0, tRe = 0;
  function image(now) {
    raf = 0;
    var t = now / 1000, dt = last ? Math.min(0.1, t - last) : 0.016;
    if (last && dt < 0.028 && etat !== 'cours' && reg.mode !== 'dessin' && !ancien && !root.classList.contains('md-fs')) { raf = requestAnimationFrame(image); return; }  // ~30 images/s au repos
    last = t;
    var cible = reg.mode === 'transe' ? 1 : 0;
    kT = M.reduit ? cible : kT + (cible - kT) * (1 - Math.exp(-dt / 1.6));
    if (kT > 0.01 && mand && !mand.spi) spirale(mand, C.palettes[reg.pal]);
    if (!M.reduit) {
      var v = TAU / 240 * (1 + 1.3 * kT);
      for (var i = 0; i < 4; i++) angs[i] += mand ? mand.c[i].v * v * dt : 0;
      angS += TAU / 40 * dt;
      if (reg.mode === 'dessin' && traits.length && !enCours && t - geste > 1.2) angD += TAU / 150 * dt;
    }
    dessine(t);
    if (actif()) raf = requestAnimationFrame(image);
  }
  function dessine(t) {
    if (!S || !mand) return;
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, S, S);
    if (reg.mode === 'dessin') composeDessin(g, S, true); else compose(g, S, t, mand, angs, angS, kT);
    if (ancien) {
      var f = (performance.now() - fondu0) / 900;
      if (f >= 1 || M.reduit) ancien = null; else { g.globalAlpha = 1 - f * f * (3 - 2 * f); g.drawImage(ancien, 0, 0, S, S); g.globalAlpha = 1; }
    }
  }
  function actif() { return !M.reduit && !document.hidden && visible; }
  function demande() { if (!raf) raf = requestAnimationFrame(image); }
  function instantane() {        // l'image d'avant, pour un fondu enchaîné
    if (M.reduit || !S) return;
    var c = document.createElement('canvas'); c.width = c.height = S; c.getContext('2d').drawImage(el.cv, 0, 0);
    ancien = c; fondu0 = performance.now();
  }
  function taille() {
    var w = el.scene.clientWidth; if (!w) return;
    var s = Math.min(1800, Math.round(w * Math.min(window.devicePixelRatio || 1, 2)));
    if (s === S) return;
    var premier = !S; S = s; el.cv.width = el.cv.height = S; ancien = null;
    clearTimeout(tRe);
    var refait = function () {
      mand = construit(S, reg.graine, reg.pal, kT > 0.01 || reg.mode === 'transe');
      if (!couche) couche = document.createElement('canvas');
      couche.width = couche.height = S; refaitCouche(); aria(); dessine(performance.now() / 1000); demande();
    };
    if (premier || !mand) refait(); else { dessine(performance.now() / 1000); tRe = setTimeout(refait, 160); }
  }
  function regenere() { mand = construit(S, reg.graine, reg.pal, kT > 0.01 || reg.mode === 'transe'); aria(); }

  // ───────────── séance : minuterie, son, fin ─────────────
  var etat = 'repos', t0 = 0, pauseA = 0, minut = 0, loop = null;
  function ecrit(n, v) { if (n.textContent !== v) n.textContent = v; }
  function dire(t) { el.dire.textContent = ''; setTimeout(function () { el.dire.textContent = t; }, 60); }
  function ecoule() { return ((etat === 'pause' ? pauseA : performance.now()) - t0) / 1000; }
  function son(on) {
    if (loop) { loop.stop(on ? 0.8 : 1.5); loop = null; }
    if (on && etat === 'cours' && reg.son !== 'aucun') loop = M.boucle(M.base + 'sons/' + reg.son + '.mp3', reg.vol * 0.9);
  }
  function tic() {
    if (etat !== 'cours') return;
    var e = ecoule(), tot = reg.duree * 60;
    if (e >= tot) { termine(); return; }
    var h = M.horloge(Math.max(0, Math.ceil(tot - e)));
    ecrit(el.i1, M.t('reste', { t: h })); var tt = h + ' · ' + titre0; if (document.title !== tt) document.title = tt;
  }
  function etatUI(e) {
    etat = e; root.setAttribute('data-etat', e);
    el.go.textContent = M.t(e === 'cours' ? 'pauser' : e === 'pause' ? 'reprendre' : 'commencer');
    el.stop.hidden = !(e === 'cours' || e === 'pause');
    if (e === 'repos' || e === 'fin') { ecrit(el.i1, (T.consignes || {})[reg.mode] || ''); document.title = titre0; }
    if (e === 'pause') ecrit(el.i1, M.t('en_pause'));
    if (e !== 'fin') el.fin.hidden = true;
    calmeFs();
  }
  function demarre() {
    M.debloque(); t0 = performance.now(); etatUI('cours'); son(true); M.eveil(true); M.prepare([M.base + 'gongs/bol.mp3']);
    clearInterval(minut); minut = setInterval(tic, 500); tic(); dire(M.t('dire_debut')); demande();
    M.mesure('debut', { mode: reg.mode, son: reg.son, duree: reg.duree });
  }
  function pause() { pauseA = performance.now(); etatUI('pause'); son(false); M.eveil(false); clearInterval(minut); minut = 0; dire(M.t('dire_pause')); }
  function reprend() { t0 += performance.now() - pauseA; etatUI('cours'); son(true); M.eveil(true); minut = setInterval(tic, 500); tic(); }
  function arrete() { clearInterval(minut); minut = 0; etatUI('repos'); son(false); M.eveil(false); }
  function termine() {
    clearInterval(minut); minut = 0; if (loop) { loop.stop(4); loop = null; }
    M.son(M.base + 'gongs/bol.mp3', { gain: 0.5 }); M.eveil(false);
    var st = M.lit('mandala_stats', null) || { n: 0, m: 0 }; st.n = (st.n || 0) + 1; st.m = (st.m || 0) + reg.duree; M.garde('mandala_stats', st);
    $('.md-fin-t').textContent = M.t('fin_tn', { n: reg.duree });
    $('.md-s1').textContent = M.t('stats_min', { n: reg.duree }); $('.md-s2').textContent = M.t('stats_mode', { m: (T.modes || {})[reg.mode] || reg.mode });
    $('.md-s3').textContent = M.t('stats_ici', { n: st.n });
    Array.prototype.forEach.call(root.querySelectorAll('.md-med'), function (x) { x.hidden = x.getAttribute('data-i') !== reg.mode; });
    etatUI('fin'); dire(M.t('dire_fin'));
    var montre = function () { el.fin.hidden = false; try { el.fin.focus({ preventScroll: true }); } catch (e) {} if (el.fin.scrollIntoView) el.fin.scrollIntoView({ block: 'nearest', behavior: M.reduit ? 'auto' : 'smooth' }); };
    if (root.classList.contains('md-fs')) setTimeout(function () { pleinEcran(false); setTimeout(montre, 400); }, 2600); else setTimeout(montre, 900);
    M.mesure('fin', { mode: reg.mode, duree: reg.duree });
  }

  // ───────────── plein écran (vrai, sinon simulé : iPhone) ─────────────
  var calmeT = 0;
  function pleinEcran(on) {
    var d = document, fe = d.fullscreenElement || d.webkitFullscreenElement;
    if (on) {
      classeFs(true);
      var f = root.requestFullscreen || root.webkitRequestFullscreen;
      if (f && !fe) { try { var r = f.call(root); if (r && r.catch) r.catch(function () {}); } catch (e) {} }
    } else {
      classeFs(false);
      if (fe) { try { var x = (d.exitFullscreen || d.webkitExitFullscreen).call(d); if (x && x.catch) x.catch(function () {}); } catch (e) {} }
    }
  }
  function classeFs(on) {
    root.classList.toggle('md-fs', on); document.documentElement.classList.toggle('md-fs-on', on);
    var l = M.t(on ? 'quitter' : 'plein'); el.pe.setAttribute('aria-pressed', on ? 'true' : 'false'); el.pe.setAttribute('aria-label', l); el.pe.title = l;
    calmeFs(); last = 0; demande();
  }
  function calmeFs() {          // en plein écran, pendant la séance, les commandes s'effacent après 3 s sans geste
    clearTimeout(calmeT); root.classList.remove('md-calme');
    if (etat === 'cours' && reg.mode !== 'dessin' && root.classList.contains('md-fs')) calmeT = setTimeout(function () { if (etat === 'cours' && reg.mode !== 'dessin') root.classList.add('md-calme'); }, 3000);
  }
  ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (ev) {
    document.addEventListener(ev, function () { if (!(document.fullscreenElement || document.webkitFullscreenElement) && root.classList.contains('md-fs')) classeFs(false); });
  });
  ['pointermove', 'pointerdown', 'keydown'].forEach(function (ev) { root.addEventListener(ev, function () { if (root.classList.contains('md-calme') || root.classList.contains('md-fs')) calmeFs(); }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && root.classList.contains('md-fs')) pleinEcran(false); });

  // ───────────── réglages ─────────────
  function coche(nom, v) { var x = root.querySelector('input[name=md-' + nom + '][value="' + v + '"]'); if (x) x.checked = true; }
  function aria() {
    if (!mand) return;
    el.cv.setAttribute('aria-label', reg.mode === 'dessin' ? M.t('aria_d', { n: reg.sym }) : M.t('aria_m', { n: mand.n, p: (T.palettes || {})[reg.pal] || '' }));
  }
  function couleurs() { root.style.setProperty('--md-h', C.palettes[reg.pal][2].join(',')); }
  function modeUI() {
    root.setAttribute('data-mode', reg.mode); boutons(); aria(); calmeFs();
    if (etat === 'repos' || etat === 'fin') ecrit(el.i1, (T.consignes || {})[reg.mode] || '');
  }
  function volUI() { el.volb.hidden = reg.son === 'aucun'; el.vol.value = Math.round(reg.vol * 100); el.vol.style.setProperty('--v', Math.round(reg.vol * 100) + '%'); }
  function lien() { try { history.replaceState(null, '', location.pathname + location.search + '#m=' + reg.graine.toString(36) + '.' + reg.pal); } catch (e) {} }
  function change(nom, v) {
    if (nom === 'mode') { if (v === reg.mode) return; instantane(); reg.mode = v; modeUI(); }
    else if (nom === 'pal') { instantane(); reg.pal = v; couleurs(); regenere(); refaitCouche(); if (/^#m=/.test(location.hash)) lien(); }
    else if (nom === 'duree') { reg.duree = +v; tic(); }
    else if (nom === 'son') { reg.son = v; volUI(); if (etat === 'cours') son(true); }
    else if (nom === 'sym') { reg.sym = +v; aria(); }
    else if (nom === 'trait') reg.trait = v;
    else return;
    garde(); demande();
  }
  root.addEventListener('change', function (e) {
    var t = e.target;
    if (t === el.miroir) { reg.miroir = t.checked; garde(); return; }
    if (t.name && t.name.indexOf('md-') === 0) change(t.name.slice(3), t.value);
  });
  el.vol.addEventListener('input', function () { reg.vol = el.vol.value / 100; el.vol.style.setProperty('--v', el.vol.value + '%'); if (loop) loop.volume(reg.vol * 0.9); garde(); });
  function nouveau() {
    instantane();
    var a = new Uint32Array(1);
    if (window.crypto && crypto.getRandomValues) crypto.getRandomValues(a); else a[0] = Math.floor(Math.random() * 4294967296);
    reg.graine = a[0] >>> 0; garde(); regenere(); lien(); demande(); M.mesure('nouveau', {});
  }
  function enregistre() {       // une image PNG de 2048 px, créée seulement maintenant, à la demande
    if (reg.mode === 'dessin' && !traits.length) { M.bulle(M.t('rien')); return; }
    var Z = 2048, cv = document.createElement('canvas'); cv.width = cv.height = Z;
    var x = cv.getContext('2d'), p = C.palettes[reg.pal];
    x.fillStyle = '#08070f'; x.fillRect(0, 0, Z, Z);
    if (reg.mode === 'dessin') {
      fond(x, Z, p, 0.6); x.save(); x.translate(Z / 2, Z / 2); x.rotate(angD);
      traits.forEach(function (tr) { trace(x, tr, Z / 2 * U, Z / 800, p); }); x.restore();
    } else compose(x, Z, performance.now() / 1000, construit(Z, reg.graine, reg.pal, kT > 0.01), angs, angS, kT);
    var nom = (reg.mode === 'dessin' ? 'kaleidoscope' : 'mandala-' + reg.graine.toString(36)) + '-meditadream.png';
    cv.toBlob(function (b) {
      if (!b) return;
      var url = URL.createObjectURL(b), a = document.createElement('a'); a.href = url; a.download = nom;
      document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(url); }, 8000);
      M.bulle(M.t('image_ok'));
    }, 'image/png');
    M.mesure('image', { mode: reg.mode });
  }
  root.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button'); if (!b || !root.contains(b)) return;
    if (b === el.go) { if (etat === 'cours') pause(); else if (etat === 'pause') reprend(); else demarre(); }
    else if (b === el.stop) arrete();
    else if (b === el.pe) pleinEcran(!root.classList.contains('md-fs'));
    else if (b.classList.contains('md-nouveau')) nouveau();
    else if (b.classList.contains('md-enr')) enregistre();
    else if (b.classList.contains('md-part')) M.partage({ titre: document.title, texte: M.t('partage_m'), url: location.origin + location.pathname + '#m=' + reg.graine.toString(36) + '.' + reg.pal });
    else if (b === el.annuler) annule();
    else if (b === el.effacer) efface();
    else if (b.classList.contains('md-encore')) { etatUI('repos'); el.go.focus(); }
  });
  // liens du texte de la page : « essayer le mode transe », « dessiner un mandala »…
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-ot]'); if (!a) return;
    var v = a.getAttribute('data-ot');
    if (C.modes.indexOf(v) >= 0) { coche('mode', v); change('mode', v); } else if (v === 'nouveau') nouveau();
  });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) { last = 0; demande(); if (etat === 'cours') { tic(); M.eveil(true); } } });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) { last = 0; demande(); } }).observe(el.scene);
  if ('ResizeObserver' in window) new ResizeObserver(function () { taille(); }).observe(el.scene);
  else window.addEventListener('resize', taille);

  // ───────────── départ ─────────────
  ['mode', 'pal', 'duree', 'son', 'sym', 'trait'].forEach(function (n) { coche(n, reg[n]); });
  el.miroir.checked = reg.miroir;
  couleurs(); volUI(); root.setAttribute('data-mode', reg.mode); etatUI('repos'); boutons();
  taille(); demande();
})();
