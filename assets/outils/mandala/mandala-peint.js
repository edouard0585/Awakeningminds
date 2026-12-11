/* MeditaDream · outil « mandala animé », dessiné à l'encre fine et colorié aux crayons de couleur.
   11-12-2026 (soir) : le mandala à l'encre et au crayon (le crayon n'accroche que les bosses du papier ; ce qui est devant
   cache ce qui est derrière ; papier blanc, crème, ou noir avec contours au stylo blanc). Edouard : « parfait ».
   11-12-2026 (nuit), demande d'Edouard : quatre styles au choix, en méditation comme en transe, chacun avec ses formes,
   et « Au hasard ». Chaque visite et chaque « Nouveau mandala » tirent une variante neuve dans le style choisi.
     Lotus : fleur à deux rangs, gouttes et cœurs ou éventails, grands pétales ornés, bordure de pétales (inchangé).
     Étoile : étoiles à facettes, losanges ou triangles gigognes, damier, cadre carré à quatre portes ou étoile à huit
       pointes, couronne de flammes.
     Entrelacs : anneaux et rubans qui passent tour à tour dessus et dessous, chaîne d'anneaux, tresses, lacs.
     Soleil : soleil à spirale, flammes ondulées, rayons fins, pales en tourbillon, couronne de dents ou d'aiguilles.
   Le mode Dessin est fait de la même façon : encre, crayon de couleur, grain du papier (crème, blanc ou noir), six outils
   (encre, crayon, forme, ruban, pétales, points) ; chaque trait se répète en symétrie, ce qui est devant cache le reste.
   Vitesse ×0,5 à ×10 : au-delà de ×1,5 l'image passe à 60 i/s, et la spirale de la transe ne fait jamais passer plus de
   deux bras par seconde au même endroit (aucun clignotement).
   Lien #m=<graine>.<palette>[.<couleurs>]-<style> ; un lien sans style (avant le 11-12 au soir) montre un lotus.
   Quatre couronnes dessinées une seule fois (canvas hors écran), puis tournées à chaque image : fluide sur téléphone. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.md'); if (!root) return;
  var C = M.D.mandala || {}, T = M.D.t || {};
  var $ = function (s) { return root.querySelector(s); };
  var el = {
    scene: $('.md-scene'), cv: $('.md-cv'), aide: $('.md-aide'), i1: $('.md-i1'), go: $('.md-go'), stop: $('.md-stop'),
    pe: $('.md-pe'), fin: $('.md-fin'), dire: $('.md-dire'), vol: $('.md-vol input'), volb: $('.md-vol'),
    annuler: $('.md-annuler'), effacer: $('.md-effacer'), miroir: $('#md-miroir'), vit: $('.md-vitr'), vitv: $('.md-vit-v'),
    cpt: $('.md-cpt'), cdire: $('.md-cdire'), nu: $('.md-nu'),
    pcb: $('.md-pc'), pcg: $('.md-pcg'), pcn: $('.md-pcn'), pcl: $('.md-pcl'), pclock: $('.md-pclock'), pdire: $('.md-pdire')
  };
  var nuB = Array.prototype.slice.call(root.querySelectorAll('.md-co'));
  var g = el.cv.getContext && el.cv.getContext('2d'); if (!g || !C.palettes || !window.Path2D) return;
  var TAU = Math.PI * 2, U = 0.94, titre0 = document.title, VITS = C.vitesses || [1];
  var NU = C.nuancier || [], NK = NU.map(function (q) { return q.k; }), MAXC = C.max_couleurs || 10;
  var FAMS = C.familles || ['lotus', 'etoile', 'entrelacs', 'soleil'], STYLES = FAMS.concat(['hasard']);
  var OUTILS = C.outils || ['encre', 'crayon', 'forme', 'ruban', 'petales', 'points'], PAPS = C.papiers || ['creme', 'blanc', 'noir'];

  // ───────────── réglages (gardés dans ce navigateur) ─────────────
  var R0 = M.lit('mandala', {}) || {};
  function parmi(v, l, d) { return l.indexOf(v) >= 0 ? v : d; }
  function nettoie(l) {          // des couleurs connues, sans doublon, dans l'ordre du nuancier, 10 au plus
    var vu = {}; (Array.isArray(l) ? l : []).forEach(function (k) { vu[k] = 1; });
    return NK.filter(function (k) { return vu[k]; }).slice(0, MAXC);
  }
  function deLaPalette(k) { return nettoie(C.palettes[k].coul); }
  var D0 = C.defaut || {};
  var reg = {
    mode: parmi(R0.mode, C.modes, D0.mode), pal: C.palettes[R0.pal] ? R0.pal : D0.pal,
    duree: parmi(+R0.duree, C.durees, D0.duree), son: parmi(R0.son, C.sons, D0.son),
    vol: typeof R0.vol === 'number' ? Math.max(0, Math.min(1, R0.vol)) : 0.7,
    sym: parmi(+R0.sym, C.syms, D0.sym), miroir: R0.miroir !== false, trait: parmi(R0.trait, C.traits, D0.trait),
    graine: 0, vit: parmi(+R0.vit, VITS, 1),
    mat: parmi(R0.mat, OUTILS, D0.mat || 'petales'), style: parmi(R0.style, STYLES, D0.style || 'hasard'),
    papier: parmi(R0.papier, PAPS, D0.papier || 'creme'), fam: parmi(R0.fam, FAMS, 'lotus'),
    prochaine: typeof R0.prochaine === 'string' ? R0.prochaine : '', verrou: R0.verrou === true   // la couleur du prochain trait (dessin), gardée ou non
  };
  reg.coul = nettoie(R0.coul);       // première visite : la sélection de départ (8 couleurs), sinon la palette gardée
  if (!reg.coul.length) reg.coul = reg.pal === D0.pal && C.coul_defaut ? nettoie(C.coul_defaut) : deLaPalette(reg.pal);
  function masqueCoul(l) { var m = 0; l.forEach(function (k) { m += Math.pow(2, NK.indexOf(k)); }); return m.toString(36); }
  function demasque(s) { var m = parseInt(s, 36) || 0, l = []; for (var i = 0; i < NK.length && m > 0; i++) { if (m % 2) l.push(NK[i]); m = Math.floor(m / 2); } return nettoie(l); }
  function tire() {             // un nombre au hasard sur 32 bits
    var a = new Uint32Array(1);
    if (window.crypto && crypto.getRandomValues) crypto.getRandomValues(a); else a[0] = Math.floor(Math.random() * 4294967296);
    return a[0] >>> 0;
  }
  function autreFam(sauf) { var l = FAMS.filter(function (f) { return f !== sauf; }); return l[tire() % l.length]; }
  var h0 = (location.hash || '').match(/^#m=([0-9a-z]{1,8})(?:\.([a-z]+))?(?:\.([0-9a-z]{1,5}))?(?:-([a-z]+))?$/);
  if (h0) {                      // un lien partagé : exactement le même mandala
    reg.graine = parseInt(h0[1], 36) >>> 0; reg.fam = parmi(h0[4], FAMS, 'lotus');
    if (h0[2] && C.palettes[h0[2]]) { reg.pal = h0[2]; reg.coul = deLaPalette(reg.pal); }
    var hc = h0[3] ? demasque(h0[3]) : []; if (hc.length) reg.coul = hc;
    if (reg.mode === 'dessin') reg.mode = 'meditatif';
  } else {                       // chaque visite : une variante neuve du style choisi (au hasard : un autre style que la dernière fois)
    reg.graine = tire(); reg.fam = reg.style === 'hasard' ? autreFam(reg.fam) : reg.style;
  }
  function garde() { M.garde('mandala', reg); }
  // ───────────── outils ─────────────
  function alea(s) {
    return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
  }
  function hash(t) { var h = 2166136261; t = String(t); for (var i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function rgba(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a < 0 ? 0 : a > 1 ? 1 : a).toFixed(3) + ')'; }
  function mix(a, b, t) { return [Math.round(a[0] + (b[0] - a[0]) * t), Math.round(a[1] + (b[1] - a[1]) * t), Math.round(a[2] + (b[2] - a[2]) * t)]; }
  function toile0(n) { var cv = document.createElement('canvas'); cv.width = cv.height = n; return cv; }
  var NOIR = [0, 0, 0], BLANC = [255, 255, 255], BL = [252, 250, 244], OR = [[120, 80, 24], [212, 164, 74], [255, 234, 168]];

  // ───────────── les couleurs choisies (1 à 10) ─────────────
  function tsl(c) {
    var r = c[0] / 255, g = c[1] / 255, b = c[2] / 255, mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2, h = 0, s = 0, d = mx - mn;
    if (d > 1e-6) {
      s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
      h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h /= 6;
    }
    return [h, s, l];
  }
  function pgcd(a, b) { while (b) { var t = b; b = a % b; a = t; } return a; }
  function pasDe(n) {            // un pas premier avec n, vers n × 0,38 : deux pétales voisins n'ont jamais des couleurs voisines
    var b = Math.max(1, Math.round(n * 0.38));
    for (var d = 0; d < n; d++) { if (b + d < n && pgcd(b + d, n) === 1) return b + d; if (b - d >= 1 && pgcd(b - d, n) === 1) return b - d; }
    return 1;
  }
  function prepare(p) {
    var n = p.teintes.length, rang = function (c) { var q = tsl(c); return q[2] > 0.8 ? 2 : (q[0] + 0.04) % 1; };
    p.ordre = p.teintes.slice().sort(function (a, b) { return rang(a) - rang(b); });
    p.pas = pasDe(n);
    return p;
  }
  function teinte(p, i) { var t = p.teintes, n = t.length; return t[(((Math.round(i) * p.pas) % n) + n) % n]; }
  function balaie(p, f) { var o = p.ordre, n = o.length; f = ((f % 1) + 1) % 1; return o[Math.min(n - 1, Math.floor(f * n))]; }   // tout le tour du cercle, teinte après teinte
  var PALS = {};
  function pal() {               // la palette en cours : fond, encre et lueur de la palette, et les couleurs choisies
    var cle = reg.pal + '.' + reg.coul.join('.');
    if (!PALS[cle]) {
      var b = C.palettes[reg.pal];
      PALS[cle] = prepare({ cle: cle, fond: b.fond, encre: b.encre, halo: b.halo, teintes: reg.coul.map(function (k) { return NU[NK.indexOf(k)].c; }) });
    }
    return PALS[cle];
  }

  // ───────────── textures : un motif répété à l'échelle des pixels, des tuiles dessinées une fois ─────────────
  function motif(x, tuile, sc) {         // un motif répété à l'échelle des pixels, quelle que soit la transformation en cours
    var p = x.createPattern(tuile, 'repeat');
    if (p && p.setTransform && window.DOMMatrix) { try { p.setTransform(new DOMMatrix([sc, 0, 0, sc, 0, 0])); } catch (e) {} }
    return p;
  }
  var TUI = {};
  function tuile(cle, n, f) { if (TUI[cle]) return TUI[cle]; var cv = toile0(n), x = cv.getContext('2d'); f(x, n, alea(hash(cle))); return (TUI[cle] = cv); }

  // ───────────── dégradés et formes de base ─────────────
  function lin(x, a, b, st) { var q = x.createLinearGradient(a, 0, b, 0); for (var i = 0; i < st.length; i++) q.addColorStop(st[i][0], st[i][1]); return q; }
  function rad(x, cx, cy, r0, r1, st) { var q = x.createRadialGradient(cx, cy, r0, cx, cy, r1); for (var i = 0; i < st.length; i++) q.addColorStop(st[i][0], st[i][1]); return q; }
  function cercleP(r) { var c = new Path2D(); c.arc(0, 0, r, 0, TAU); return c; }
  function anneauP(r0, r1) { var c = new Path2D(); c.arc(0, 0, r1, 0, TAU); if (r0 > 0) { c.moveTo(r0, 0); c.arc(0, 0, r0, 0, TAU, true); } return c; }

  // ───────────── formes ─────────────
  function pLotus(r0, r1, w, k) {        // pétale de lotus : ventre large, pointe effilée
    var L = r1 - r0, c = new Path2D(); k = k == null ? 1 : k;
    c.moveTo(r0, 0);
    c.bezierCurveTo(r0 + 0.02 * L, 0.72 * w, r0 + 0.22 * L, 1.08 * w, r0 + 0.5 * L, w);
    c.bezierCurveTo(r0 + 0.74 * L, 0.93 * w, r0 + 0.86 * L, 0.42 * w * k, r1, 0);
    c.bezierCurveTo(r0 + 0.86 * L, -0.42 * w * k, r0 + 0.74 * L, -0.93 * w, r0 + 0.5 * L, -w);
    c.bezierCurveTo(r0 + 0.22 * L, -1.08 * w, r0 + 0.02 * L, -0.72 * w, r0, 0);
    c.closePath(); return c;
  }
  function pRond(r0, r1, w) {            // pétale arrondi
    var L = r1 - r0, c = new Path2D();
    c.moveTo(r0, 0);
    c.bezierCurveTo(r0 + 0.08 * L, 0.9 * w, r0 + 0.5 * L, 1.12 * w, r0 + 0.8 * L, 0.86 * w);
    c.bezierCurveTo(r0 + 0.97 * L, 0.64 * w, r1, 0.3 * w, r1, 0);
    c.bezierCurveTo(r1, -0.3 * w, r0 + 0.97 * L, -0.64 * w, r0 + 0.8 * L, -0.86 * w);
    c.bezierCurveTo(r0 + 0.5 * L, -1.12 * w, r0 + 0.08 * L, -0.9 * w, r0, 0);
    c.closePath(); return c;
  }
  function pPoly(pts) { var c = new Path2D(); c.moveTo(pts[0][0], pts[0][1]); for (var i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); c.closePath(); return c; }
  function rectP(x0, y0, x1, y1) { var c = new Path2D(); c.rect(x0, y0, x1 - x0, y1 - y0); return c; }
  function carreP(e0, e1) { var c = new Path2D(); c.rect(-e1, -e1, 2 * e1, 2 * e1); c.rect(-e0, -e0, 2 * e0, 2 * e0); return c; }
  function largeur(r, n, f) { return r * Math.sin(Math.PI / n) * (f || 1); }
  function chemin(pts) {
    var c = new Path2D(); c.moveTo(pts[0][0], pts[0][1]);
    if (pts.length < 2) c.lineTo(pts[0][0] + 0.0006, pts[0][1] + 0.0006);
    for (var i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
    return c;
  }


  // ───────────── le mandala dessiné à l'encre et colorié aux crayons de couleur ─────────────
  // Comme un mandala fait à la main : le dessin à l'encre fine (au stylo blanc sur papier noir), puis chaque forme
  // coloriée au crayon de couleur. Le crayon n'accroche que les bosses du papier : appuyé, il couvre presque tout ;
  // léger, il laisse voir le blanc du papier entre les traits. Chaque forme a ses traits dans son propre sens, une
  // deuxième couleur fondue depuis la base ou la pointe, un bord plus appuyé, un endroit plus clair, un peu de couleur
  // qui dépasse. Ce qui est devant cache ce qui est derrière. Les traits de construction (cercles au compas, rayons)
  // restent visibles sur la feuille. Motifs des mandalas dessinés à la main : pétales en plusieurs couches, gouttes,
  // cœurs, éventails, triangles à bandes, rangs de points, bande sombre semée de points, spirales.
  var PAPIERS = ['blanc', 'noir', 'creme'];
  var PAP = {
    blanc: { fond: [250, 247, 240], encre: [30, 24, 30], ea: 0.95, dens: 1.3, k: 1.24, clair: true, guide: [90, 86, 96] },
    creme: { fond: [240, 225, 196], encre: [56, 34, 24], ea: 0.94, dens: 1.35, k: 1.24, clair: true, guide: [120, 92, 66] },
    noir: { fond: [24, 22, 27], encre: [246, 240, 226], ea: 0.93, dens: 1.75, k: 1.6, clair: false, guide: [236, 232, 220] }
  };
  var CR = null;
  function treillis(p, r) { var g = new Float32Array(p * p); for (var i = 0; i < g.length; i++) g[i] = r(); return { p: p, g: g }; }
  function vn(t, x, y) {        // bruit de valeurs périodique
    var p = t.p, x0 = Math.floor(x), y0 = Math.floor(y), tx = x - x0, ty = y - y0, g = t.g;
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
    x0 = ((x0 % p) + p) % p; y0 = ((y0 % p) + p) % p;
    var x1 = (x0 + 1) % p, y1 = (y0 + 1) % p, a = g[y0 * p + x0], b = g[y0 * p + x1], c = g[y1 * p + x0], d = g[y1 * p + x1];
    return a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty;
  }
  function lisse(a, b, v) { var t = (v - a) / (b - a); t = t < 0 ? 0 : t > 1 ? 1 : t; return t * t * (3 - 2 * t); }
  function egalise(a) {         // chaque valeur remplacée par la part des valeurs plus petites (0 à 1)
    var n = a.length, nb = 512, h = new Float32Array(nb), c = new Float32Array(nb + 1), mn = Infinity, mx = -Infinity, i, f, b;
    for (i = 0; i < n; i++) { if (a[i] < mn) mn = a[i]; if (a[i] > mx) mx = a[i]; }
    var s = nb / (mx - mn || 1);
    for (i = 0; i < n; i++) h[Math.min(nb - 1, Math.floor((a[i] - mn) * s))]++;
    for (i = 0; i < nb; i++) c[i + 1] = c[i] + h[i] / n;
    for (i = 0; i < n; i++) { f = Math.min(nb - 1e-6, (a[i] - mn) * s); b = Math.floor(f); a[i] = c[b] + (c[b + 1] - c[b]) * (f - b); }
    return a;
  }
  var DENT = null;
  function dents() {            // la hauteur du grain du papier, pixel par pixel (256 × 256, répétée), une seule fois
    if (DENT) return DENT;
    var n = 256, r = alea(9157), A = treillis(128, r), B2 = treillis(64, r), C2 = treillis(32, r), v = new Float32Array(n * n), x, y, i;
    for (y = 0; y < n; y++) for (x = 0; x < n; x++) v[y * n + x] = 0.4 * vn(A, x / 2, y / 2) + 0.3 * vn(B2, x / 4, y / 4) + 0.14 * vn(C2, x / 8, y / 8) + 0.16 * r();
    egalise(v); DENT = new Uint8Array(n * n);
    for (i = 0; i < n * n; i++) DENT[i] = Math.min(255, Math.round(v[i] * 255));
    return DENT;
  }
  var LUTS = {};
  function lutCrayon(k1) {      // pression du crayon × hauteur du grain → ce qui reste de couleur
    if (LUTS[k1]) return LUTS[k1];
    var L = new Uint8Array(65536), a, g, pa, t, f;
    for (a = 0; a < 256; a++) {
      pa = a / 255; t = 1 - pa * k1; f = Math.min(1, 0.5 + pa * 0.7);
      for (g = 0; g < 256; g++) L[(a << 8) | g] = Math.round(255 * f * lisse(t - 0.08, t + 0.08, g / 255));
    }
    return (LUTS[k1] = L);
  }
  function crayonne(cv, k1, gs) {   // le crayon n'accroche que les bosses du papier : plus on appuie, plus il descend dans les creux
    var w = cv.width, h = cv.height; if (w < 2) return;
    var x = cv.getContext('2d'), im = x.getImageData(0, 0, w, h), d = im.data, G = dents(), Lt = lutCrayon(k1), inv = 1 / Math.max(0.5, gs);
    var gx = new Int32Array(w), X, Y, p, a, row;
    for (X = 0; X < w; X++) gx[X] = (X * inv | 0) & 255;
    for (Y = 0; Y < h; Y++) {
      row = ((Y * inv | 0) & 255) << 8; p = Y * w * 4 + 3;
      for (X = 0; X < w; X++, p += 4) { a = d[p]; if (a) d[p] = Lt[(a << 8) | G[row | gx[X]]]; }
    }
    x.putImageData(im, 0, 0);
  }
  function tuileDents(clair) {   // le grain du papier lui-même, posé en « produit » (papier clair) ou en « écran » (papier noir)
    return tuile('dt' + (clair ? 1 : 0), 256, function (x, n) {
      var G = dents(), im = x.createImageData(n, n), d = im.data;
      for (var i = 0; i < n * n; i++) { var q = clair ? 255 - Math.round(24 * (1 - G[i] / 255)) : Math.round(18 * G[i] / 255); d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = q; d[i * 4 + 3] = 255; }
      x.putImageData(im, 0, 0);
    });
  }
  var nTUI = 0;
  function tuileCrayon(c, dens) {   // la pression du crayon : un voile léger, puis des traits presque parallèles qui s'effilent
    var cle = 'cr' + c + '|' + dens;
    if (!TUI[cle] && ++nTUI > 260) { for (var q in TUI) if (q.charAt(0) === 'c' && q.charAt(1) === 'r') delete TUI[q]; nTUI = 1; }
    return tuile(cle, 128, function (x, n, r) {
      var i, dx, dy;
      x.fillStyle = rgba(c, Math.min(0.9, 0.15 * dens)); x.fillRect(0, 0, n, n);
      x.lineCap = 'round';
      for (i = 0; i < 125; i++) {
        var an = (r() - 0.5) * 0.24, L = 24 + r() * 62, px = r() * n, py = r() * n, w = 1.5 + r() * 2.1;
        var al = Math.min(1, (0.16 + r() * 0.34) * dens), ca = Math.cos(an), sa = Math.sin(an), bend = (r() - 0.5) * 6;
        for (dx = -1; dx <= 1; dx++) for (dy = -1; dy <= 1; dy++) {
          var x0 = px + dx * n - ca * L / 2, y0 = py + dy * n - sa * L / 2, x1 = px + dx * n + ca * L / 2, y1 = py + dy * n + sa * L / 2;
          if (Math.max(x0, x1) < -4 || Math.min(x0, x1) > n + 4 || Math.max(y0, y1) < -4 || Math.min(y0, y1) > n + 4) continue;
          var g = x.createLinearGradient(x0, y0, x1, y1);
          g.addColorStop(0, rgba(c, 0)); g.addColorStop(0.16, rgba(c, al)); g.addColorStop(0.74, rgba(c, al)); g.addColorStop(1, rgba(c, 0));
          x.strokeStyle = g; x.lineWidth = w;
          x.beginPath(); x.moveTo(x0, y0); x.quadraticCurveTo((x0 + x1) / 2 - sa * bend, (y0 + y1) / 2 + ca * bend, x1, y1); x.stroke();
        }
      }
    });
  }
  function motifR(x, t, sc, an, rt) {    // la texture du crayon, à l'échelle des pixels, tournée de an et décalée au hasard (rt, sinon celui du mandala)
    rt = rt || CR.rt;
    var p = x.createPattern(t, 'repeat'), n = t.width * sc;
    if (p && p.setTransform && window.DOMMatrix) { try { p.setTransform(new DOMMatrix().rotate(an * 180 / Math.PI).translate(rt() * n, rt() * n).scale(sc)); } catch (e) {} }
    return p;
  }
  function degrade(p, f) {               // tout le tour du cercle : les couleurs choisies, fondues de l'une à la suivante
    var o = p.ordre, n = o.length; if (n === 1) return o[0];
    f = (((f % 1) + 1) % 1) * n; var i = Math.floor(f), t = f - i; t = Math.round(t * t * (3 - 2 * t) * 3) / 3;
    return mix(o[i % n], o[(i + 1) % n], t);
  }
  function fonce(c) {                     // la couleur qui appuie le bord : brun-orangé pour les couleurs claires, prune pour les autres
    var q = tsl(c); return q[2] > 0.62 ? mix(c, [168, 74, 34], 0.42) : mix(c, [36, 20, 44], 0.38);
  }
  function deuxCouches(rmax, u, k) {     // le dessin à l'encre (cv) et, dessous, le coloriage (co), dans le même repère
    var cs = Math.ceil(2 * rmax * u + 34 * k), a = toile0(cs), b = toile0(cs), t = a.getContext('2d'), c = b.getContext('2d');
    [t, c].forEach(function (x) { x.translate(cs / 2, cs / 2); x.scale(u, u); x.lineJoin = 'round'; x.lineCap = 'round'; });
    return { cv: a, co: b, t: t, c: c };
  }
  function tourne(L, a, f) { L.t.save(); L.c.save(); L.t.rotate(a); L.c.rotate(a); f(); L.t.restore(); L.c.restore(); }
  function masque(L, ch, regle, encreAussi) {   // ce qui est devant cache ce qui est derrière (le coloriage, et l'encre si demandé)
    (encreAussi ? [L.c, L.t] : [L.c]).forEach(function (x) { x.save(); x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; x.fill(ch, regle || 'nonzero'); x.restore(); });
  }
  // colorier une forme : o.c couleur, o.c2 deuxième couleur fondue depuis o.a (base) ou o.b (pointe), o.ang sens des traits,
  // o.lw largeur du bord appuyé (unités), o.lum [x, y, rayon] l'endroit laissé plus clair, o.clip une forme qui limite,
  // o.cache 1 : efface d'abord le coloriage dessous, 2 : le coloriage et l'encre
  function colorie(L, ch, o) {
    var x = L.c, Z = CR.z, d = CR.P.dens, rt = o.rt || CR.rt, ang = (o.ang == null ? 0.7 : o.ang) + (rt() - 0.5) * 0.3, regle = o.regle || 'nonzero';
    if (o.cache) masque(L, ch, regle, o.cache === 2);
    x.save(); if (o.clip) x.clip(o.clip); x.clip(ch, regle);
    x.fillStyle = motifR(x, tuileCrayon(o.c, d), Z, ang, rt); x.fill(ch, regle);
    x.globalAlpha = 0.6; x.fillStyle = motifR(x, tuileCrayon(o.c, d), Z * 1.1, ang + 0.5, rt); x.fill(ch, regle); x.globalAlpha = 1;
    if (o.c2) {
      var cx = o.vers === 'pointe' ? o.b : o.a, L0 = Math.max(0.004, Math.abs(o.b - o.a));
      x.fillStyle = motifR(x, tuileCrayon(o.c2, d), Z * 0.96, ang - 1.1, rt);
      [[0.36, 0.6], [0.52, 0.42], [0.7, 0.26]].forEach(function (q) { x.globalAlpha = q[1]; x.beginPath(); x.arc(cx, 0, L0 * q[0], 0, TAU); x.fill(); });
      x.globalAlpha = 1;
    }
    if (o.lw !== 0) {
      var lw = o.lw || 0.016;
      x.strokeStyle = motifR(x, tuileCrayon(fonce(o.c), d), Z, ang + 1.25, rt);
      x.globalAlpha = 0.45; x.lineWidth = lw * 2.4; x.stroke(ch);
      x.globalAlpha = 0.78; x.lineWidth = lw; x.stroke(ch);
      x.globalAlpha = 1;
    }
    if (o.lum) {
      var q = o.lum, gr = x.createRadialGradient(q[0], q[1], 0, q[0], q[1], q[2]);
      if (CR.P.clair) {                   // sur papier clair : moins appuyer, le papier se montre
        gr.addColorStop(0, 'rgba(0,0,0,.5)'); gr.addColorStop(0.55, 'rgba(0,0,0,.24)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
        x.globalCompositeOperation = 'destination-out';
      } else {                            // sur papier noir : la couleur éclaircie au crayon blanc
        var cl = mix(o.c, BLANC, 0.5); gr.addColorStop(0, rgba(cl, 0.6)); gr.addColorStop(0.55, rgba(cl, 0.28)); gr.addColorStop(1, rgba(cl, 0));
      }
      x.fillStyle = gr; x.fillRect(q[0] - q[2], q[1] - q[2], 2 * q[2], 2 * q[2]);
      x.globalCompositeOperation = 'source-over';
    }
    x.restore();
    if (o.deborde !== 0) {               // un peu de couleur qui dépasse le trait, comme quand on colorie vite
      x.save(); x.globalAlpha = 0.5; x.strokeStyle = motifR(x, tuileCrayon(o.c, d), Z, ang, rt); x.lineWidth = 3.4 * CR.px; x.stroke(ch); x.restore();
    }
  }
  function encre(L, ch, w, a) { var x = L.t; x.lineWidth = w * CR.px; x.strokeStyle = rgba(CR.P.encre, (a == null ? 1 : a) * CR.P.ea); x.stroke(ch); }
  function gel(L, cx, cy, rr, c, a) { L.t.fillStyle = rgba(c, a == null ? 0.95 : a); L.t.beginPath(); L.t.arc(cx, cy, rr, 0, TAU); L.t.fill(); }
  function trait(L, x0, y0, x1, y1, w, a) { var x = L.t; x.lineWidth = w * CR.px; x.strokeStyle = rgba(CR.P.encre, (a == null ? 1 : a) * CR.P.ea); x.beginPath(); x.moveTo(x0, y0); x.lineTo(x1, y1); x.stroke(); }
  function pGoutte(r0, r1, w) {          // une goutte : ronde vers r0, pointue en r1
    var R = Math.min(w, (r1 - r0) * 0.42), cx = r0 + R, c = new Path2D();
    c.moveTo(r1, 0);
    c.bezierCurveTo(r1 - (r1 - cx) * 0.5, R * 0.42, cx + R * 0.75, R, cx, R);
    c.arc(cx, 0, R, Math.PI / 2, 3 * Math.PI / 2);
    c.bezierCurveTo(cx + R * 0.75, -R, r1 - (r1 - cx) * 0.5, -R * 0.42, r1, 0);
    c.closePath(); return c;
  }
  function pCoeur(cx, s) {               // un petit cœur centré en (cx, 0), la pointe vers l'extérieur
    var c = new Path2D(), P = function (a, b) { return [cx + b * s, a * s]; };
    var t = P(0, 0.9), a1 = P(-1.12, 0.05), a2 = P(-0.62, -0.8), m0 = P(0, -0.28), b1 = P(0.62, -0.8), b2 = P(1.12, 0.05);
    c.moveTo(t[0], t[1]); c.bezierCurveTo(a1[0], a1[1], a2[0], a2[1], m0[0], m0[1]); c.bezierCurveTo(b1[0], b1[1], b2[0], b2[1], t[0], t[1]); c.closePath(); return c;
  }
  function pDemi(cx, R) { var c = new Path2D(); c.moveTo(cx, -R); c.arc(cx, 0, R, -Math.PI / 2, Math.PI / 2); c.closePath(); return c; }
  function spiraleP(cx, cy, R, tours, sens) {
    var c = new Path2D(), n = 40;
    for (var i = 0; i <= n; i++) { var t = i / n, a = sens * t * tours * TAU, rr = R * (1 - t * 0.85); if (i) c.lineTo(cx + rr * Math.cos(a), cy + rr * Math.sin(a)); else c.moveTo(cx + rr, cy); }
    return c;
  }

  function construitLotus(S, graine, p, avecSpirale, unique) {
    var r = alea(graine), type = TYPES[Math.floor(r() * TYPES.length)], u = S / 2 * U, k = Math.max(0.6, S / 800), gs = Math.max(0.8, S / 1000);
    var pick = function (a) { return a[Math.floor(r() * a.length)]; };
    B = { p: p, u: u, k: k, px: 1 / u, r: r, gr: Math.max(1, S / 560), eclats: [], ci: 0 };
    CR = { P: PAP[type], z: gs / u, px: gs / u, rt: alea(graine * 7 + 3) };
    var dec = Math.floor(r() * p.teintes.length), s0 = r(), N = pick([8, 10, 12, 12, 16]), i, j;
    var arc = r() < 0.55;                // les couleurs : en arc-en-ciel tout autour, ou alternées
    var Tn = function (i) { return teinte(p, i + dec); }, Sw = function (f) { return degrade(p, f + s0); };
    var Cc = function (i, n, dd) { return arc ? Sw(i / n + (dd || 0)) : Tn(i + Math.round((dd || 0) * 7)); };
    var Ls = [deuxCouches(0.27, u, k), deuxCouches(0.5, u, k), deuxCouches(0.78, u, k), deuxCouches(1.02, u, k)];
    var L, a0, ch, cc;
    var blancGel = [255, 252, 244], sombre = CR.P.clair ? [34, 28, 38] : [10, 8, 12];

    // ── le cœur : une fleur à deux rangs de pétales, un bouton au centre ──
    L = Ls[0];
    var nR = N <= 10 ? N : N / 2, wR = largeur(0.11, nR, 1.1);
    for (i = 0; i < nR; i++) tourne(L, (i + 0.5) * TAU / nR, function () {
      ch = pLotus(0.05, 0.212, wR * 0.8, 0.9); colorie(L, ch, { c: Cc(i, nR, 0.5), a: 0.05, b: 0.212, lw: 0.012, ang: 0.5 }); encre(L, ch, 1.9);
    });
    for (i = 0; i < nR; i++) tourne(L, i * TAU / nR, function () {
      ch = pRond(0.045, 0.165, wR); cc = Cc(i, nR);
      colorie(L, ch, { c: cc, c2: Cc(i + 1, nR, 0.25), a: 0.045, b: 0.165, vers: 'base', lw: 0.013, ang: 0.6, cache: 2, lum: [0.118, -wR * 0.28, wR * 0.5] });
      encre(L, ch, 2.1); encre(L, pRond(0.062, 0.14, wR * 0.5), 1.1);
      gel(L, 0.15, 0, 0.0055, blancGel, 0.9);
    });
    ch = cercleP(0.056); colorie(L, ch, { c: Tn(2), c2: Tn(5), a: 0, b: 0.056, vers: 'base', lw: 0.01, ang: 0.3, cache: 2, lum: [-0.015, -0.018, 0.03] }); encre(L, ch, 2.2);
    ch = cercleP(0.026); colorie(L, ch, { c: Tn(4), lw: 0.007, ang: 1.2, cache: 1 }); encre(L, ch, 1.6);
    gel(L, -0.008, -0.009, 0.0065, blancGel, 0.92);
    for (i = 0; i < 2 * nR; i++) { a0 = (i + 0.5) * TAU / (2 * nR); L.t.save(); L.t.rotate(a0); gel(L, 0.205, 0, 0.0075, Cc(i, 2 * nR, 0.3), 0.95); L.t.restore(); }
    ch = anneauP(0.228, 0.243); colorie(L, ch, { c: Tn(6), lw: 0, ang: 0.2, regle: 'evenodd', deborde: 0, cache: 1 });
    encre(L, cercleP(0.228), 1.6); encre(L, cercleP(0.243), 1.1);

    // ── la deuxième couronne : gouttes et cœurs, ou éventails ──
    L = Ls[1];
    var styleB = r() < 0.5 ? 'gouttes' : 'eventails', n1 = 2 * N > 20 ? N : 2 * N;
    if (styleB === 'gouttes') {
      var wg = largeur(0.36, n1, 0.62);
      for (i = 0; i < n1; i++) tourne(L, i * TAU / n1, function () {
        ch = pGoutte(0.265, 0.445, wg); cc = Cc(i, n1, 0.1);
        colorie(L, ch, { c: cc, c2: Cc(i + 3, n1, 0.45), a: 0.265, b: 0.445, vers: 'pointe', lw: 0.012, ang: 0.8, lum: [0.3, -wg * 0.3, wg * 0.75] });
        encre(L, ch, 2); encre(L, pGoutte(0.29, 0.415, wg * 0.55), 1);
        gel(L, 0.3, -wg * 0.25, 0.0045, blancGel, 0.92);
      });
      for (i = 0; i < n1; i++) tourne(L, (i + 0.5) * TAU / n1, function () {
        ch = pCoeur(0.405, 0.022); colorie(L, ch, { c: Cc(i, n1, 0.6), lw: 0.006, ang: 0.4 }); encre(L, ch, 1.4);
        gel(L, 0.355, 0, 0.0055, Cc(i, n1, 0.85), 0.95);
      });
    } else {
      var we = largeur(0.4, n1, 0.98);
      for (i = 0; i < n1; i++) tourne(L, i * TAU / n1, function () {
        ch = pRond(0.255, 0.455, we); cc = Cc(i, n1, 0.15);
        var dedans = pRond(0.255, 0.415, we * 0.8), bande = new Path2D(); bande.addPath(ch); bande.addPath(dedans);
        colorie(L, dedans, { c: mix(cc, BLANC, 0.2), a: 0.255, b: 0.415, lw: 0.008, ang: 0.6, deborde: 0 });
        colorie(L, bande, { c: cc, c2: Cc(i + 2, n1, 0.5), a: 0.255, b: 0.455, vers: 'pointe', lw: 0.008, ang: 1.1, regle: 'evenodd' });
        encre(L, ch, 2); encre(L, dedans, 1.2);
        L.t.save(); L.t.clip(pRond(0.255, 0.41, we * 0.78));
        for (j = 0; j < 9; j++) { var aj = (j / 8 - 0.5) * 1.9; trait(L, 0.262, 0, 0.262 + 0.2 * Math.cos(aj), 0.2 * Math.sin(aj), 0.8, 0.85); }
        L.t.restore();
        gel(L, 0.435, 0, 0.0055, blancGel, 0.9);
      });
    }
    // la bande sombre semée de points de couleur
    ch = anneauP(0.462, 0.497);
    colorie(L, ch, { c: sombre, lw: 0, ang: 0.3, regle: 'evenodd', deborde: 0 });
    colorie(L, ch, { c: sombre, lw: 0, ang: 1.6, regle: 'evenodd', deborde: 0 });
    encre(L, cercleP(0.462), 1.6); encre(L, cercleP(0.497), 1.6);
    var nd = Math.round(TAU * 0.48 / 0.03);
    for (i = 0; i < nd; i++) { a0 = i * TAU / nd; L.t.save(); L.t.rotate(a0); gel(L, 0.4795, 0, 0.0088, Sw(i / nd), 0.97); gel(L, 0.4795 - 0.0025, -0.0025, 0.0024, blancGel, 0.8); L.t.restore(); }

    // ── la troisième couronne : grands pétales ornés, et derrière eux des triangles à bandes ou d'autres pétales ──
    L = Ls[2];
    var wP = largeur(0.64, N, 0.88), derriere = r() < 0.5 ? 'triangles' : 'petales';
    for (i = 0; i < N; i++) tourne(L, (i + 0.5) * TAU / N, function () {
      if (derriere === 'triangles') {
        var tri = pPoly([[0.505, -wP * 0.62], [0.76, 0], [0.505, wP * 0.62]]), nb = 6, Lt = 0.255;
        for (j = 0; j < nb; j++) {
          var bd = rectP(0.505 + Lt * j / nb, -wP, 0.505 + Lt * (j + 1) / nb + 0.001, wP);
          colorie(L, bd, { c: j % 2 ? Cc(i + 4, N, 0.7) : Cc(i + 2, N, 0.35), clip: tri, lw: 0.006, ang: j % 2 ? 0.3 : 1.2, deborde: 0 });
        }
        L.t.save(); L.t.clip(tri); for (j = 1; j < nb; j++) trait(L, 0.505 + Lt * j / nb, -wP, 0.505 + Lt * j / nb, wP, 1); L.t.restore();
        encre(L, tri, 2);
        gel(L, 0.785, 0, 0.0075, Cc(i, N, 0.55), 0.95);
      } else {
        ch = pLotus(0.5, 0.785, wP * 1.05, 0.95);
        colorie(L, ch, { c: Cc(i + 3, N, 0.65), c2: Cc(i + 5, N, 0.2), a: 0.5, b: 0.785, vers: 'pointe', lw: 0.014, ang: 0.5 });
        encre(L, ch, 2); encre(L, pLotus(0.52, 0.755, wP * 0.66, 0.95), 1); encre(L, pLotus(0.54, 0.72, wP * 0.34, 0.95), 0.9);
      }
    });
    for (i = 0; i < N; i++) tourne(L, i * TAU / N, function () {
      ch = pLotus(0.5, 0.765, wP, 0.92); cc = Cc(i, N);
      colorie(L, ch, { c: cc, c2: Cc(i + 1, N, 0.3), a: 0.5, b: 0.765, vers: 'base', lw: 0.016, ang: 0.65, cache: 2, lum: [0.6, -wP * 0.4, wP * 0.62] });
      encre(L, ch, 2.3);
      var inn = pLotus(0.56, 0.735, wP * 0.46, 0.92);
      colorie(L, inn, { c: Cc(i + 2, N, 0.55), lw: 0.008, ang: 1.1, cache: 1 }); encre(L, inn, 1.3);
      trait(L, 0.6, 0, 0.71, 0, 0.9, 0.9);
      var sol = pDemi(0.502, 0.036); colorie(L, sol, { c: sombre, lw: 0, ang: 0.2, deborde: 0, cache: 1 }); encre(L, sol, 1.4);
      gel(L, 0.515, 0, 0.0085, Cc(i, N, 0.5), 0.97); gel(L, 0.512, -0.003, 0.0026, blancGel, 0.85);
      for (j = 0; j < 7; j++) { var ar = (j / 6 - 0.5) * 2.4; trait(L, 0.502 + 0.045 * Math.cos(ar), 0.045 * Math.sin(ar), 0.502 + 0.062 * Math.cos(ar), 0.062 * Math.sin(ar), 1); }
      gel(L, 0.745, 0, 0.0045, blancGel, 0.9);
    });

    // ── la couronne du bord : bande de points, pétales, spirales, points au bout ──
    L = Ls[3];
    var n3 = N * 3, wD = largeur(0.9, n3, 0.92);
    ch = anneauP(0.79, 0.83); colorie(L, ch, { c: Tn(7), c2: Tn(1), a: 0.79, b: 0.83, lw: 0, ang: 0.4, regle: 'evenodd', deborde: 0 });
    var n4 = Math.round(TAU * 0.81 / 0.026);
    for (i = 0; i < n4; i++) {
      a0 = (i + 0.5) * TAU / n4; ch = cercleP(0.0085);
      L.t.save(); L.c.save(); L.t.rotate(a0); L.c.rotate(a0); L.t.translate(0.81, 0); L.c.translate(0.81, 0);
      colorie(L, ch, { c: Sw(i / n4 + 0.5), lw: 0.003, ang: 0.6, deborde: 0, cache: 1 }); encre(L, ch, 1.1);
      L.t.restore(); L.c.restore();
    }
    encre(L, cercleP(0.79), 1.8); encre(L, cercleP(0.83), 1.8);
    for (i = 0; i < n3; i++) tourne(L, (i + 0.5) * TAU / n3, function () {
      ch = pLotus(0.845, 0.965, wD, 0.85); cc = Cc(i, n3, 0.05);
      colorie(L, ch, { c: cc, c2: Cc(i + 1, n3, 0.4), a: 0.845, b: 0.965, vers: 'pointe', lw: 0.009, ang: 0.7, lum: [0.885, -wD * 0.3, wD * 0.7] });
      encre(L, ch, 1.9); trait(L, 0.86, 0, 0.93, 0, 0.8, 0.85);
      gel(L, 0.988, 0, 0.0062, Cc(i, n3, 0.5), 0.97); gel(L, 0.9865, -0.0018, 0.0018, blancGel, 0.85);
    });
    for (i = 0; i < n3; i++) tourne(L, i * TAU / n3, function () {
      encre(L, spiraleP(0.858, 0, 0.012, 1.6, i % 2 ? 1 : -1), 1);
      if (CR.P.clair) gel(L, 0.94, 0, 0.0042, CR.P.encre, 0.9); else gel(L, 0.94, 0, 0.0042, blancGel, 0.85);
    });

    for (i = 0; i < 4; i++) finitCrayon(Ls[i], gs);
    var res = {
      S: S, n: N, fam: 'lotus', type: type, e: [], spi: null, bras: N, clair: CR.P.clair, lueur: 0, crayon: true,
      c: Ls.map(function (q, i) { return { cv: q.cv, v: [0.55, -0.8, 0.62, -0.42][i] }; }), fond: toileDeFond(S, p, type, unique)
    };
    B = null; CR = null;
    if (avecSpirale) spirale(res, p);
    return res;
  }
  function finitCrayon(L, gs) {          // le grain du papier dans le crayon (et un peu dans l'encre), puis le coloriage glissé sous l'encre
    crayonne(L.co, CR.P.k, gs);
    crayonne(L.cv, 1.7, gs);
    var t = L.t; t.save(); t.setTransform(1, 0, 0, 1, 0, 0); t.globalCompositeOperation = 'destination-over'; t.drawImage(L.co, 0, 0); t.restore();
    L.co.width = L.co.height = 1;
  }
  function papierFond(S, f, guides, rayons) {   // la feuille : papier blanc, crème ou noir, son grain, la lumière, les traits de construction (cercles guides, rayons)
    var P = PAP[f] || PAP.blanc, cv = toile0(S), x = cv.getContext('2d'), m = S / 2, k = Math.max(0.6, S / 800), u = m * U, gs = Math.max(0.8, S / 1000), j;
    x.save(); x.beginPath(); x.arc(m, m, m, 0, TAU); x.clip();
    var c0 = P.fond, cL = P.clair ? mix(c0, BLANC, 0.4) : mix(c0, BLANC, 0.05), cD = P.clair ? mix(c0, [150, 128, 104], 0.18) : mix(c0, NOIR, 0.4);
    x.fillStyle = rad(x, m * 0.8, m * 0.68, 0, m * 1.45, [[0, rgba(cL, 1)], [0.5, rgba(c0, 1)], [1, rgba(cD, 1)]]); x.fillRect(0, 0, S, S);
    x.globalCompositeOperation = P.clair ? 'multiply' : 'screen';
    x.fillStyle = motif(x, tuileDents(P.clair), gs); x.fillRect(0, 0, S, S);
    x.globalCompositeOperation = 'source-over';
    var rr = alea(77 + hash(f));
    x.lineWidth = 0.9 * k;                   // les traits de construction, au crayon, à peine visibles
    (guides || [0.056, 0.165, 0.243, 0.462, 0.497, 0.5, 0.765, 0.79, 0.83, 0.965]).forEach(function (q) {
      x.strokeStyle = rgba(P.guide, (P.clair ? 0.1 : 0.11) + rr() * 0.05); x.beginPath(); x.arc(m, m, q * u, 0, TAU); x.stroke();
    });
    var nr = rayons == null ? 16 : rayons;
    for (j = 0; j < nr; j++) {
      var ab = j * TAU / nr + 0.0001; x.strokeStyle = rgba(P.guide, (P.clair ? 0.08 : 0.09) + rr() * 0.05);
      x.beginPath(); x.moveTo(m + 0.03 * u * Math.cos(ab), m + 0.03 * u * Math.sin(ab)); x.lineTo(m + u * 1.03 * Math.cos(ab), m + u * 1.03 * Math.sin(ab)); x.stroke();
    }
    x.restore();
    x.fillStyle = rad(x, m, m, m * 0.84, m, [[0, 'rgba(0,0,0,0)'], [1, P.clair ? 'rgba(80,60,40,.16)' : 'rgba(0,0,0,.4)']]); x.beginPath(); x.arc(m, m, m, 0, TAU); x.fill();
    return cv;
  }

  // ───────────── les quatre styles : lotus (ci-dessus), étoile, entrelacs, soleil ─────────────
  // Chacun a ses propres formes, toutes dessinées à l'encre et coloriées au crayon comme le lotus. Chaque graine tire le
  // papier, le nombre de branches, la variante de chaque couronne et la façon de poser les couleurs.
  var B = null;                          // (le lotus le pose puis le retire ; il ne sert plus ailleurs)
  var TYPES = PAPIERS, BLANCGEL = [255, 252, 244];
  function rngFam(graine, fam) { return alea(fam === 'lotus' ? graine : (graine ^ hash(fam)) >>> 0); }
  function typeDe(graine, fam) { return TYPES[Math.floor(rngFam(graine, fam)() * TYPES.length)]; }
  function debut(S, graine, fam) {      // le hasard du mandala, son papier, son échelle
    var r = rngFam(graine, fam), type = TYPES[Math.floor(r() * TYPES.length)], u = S / 2 * U, k = Math.max(0.6, S / 800), gs = Math.max(0.8, S / 1000);
    CR = { P: PAP[type], z: gs / u, px: gs / u, rt: alea(((graine ^ hash(fam + '~')) >>> 0) * 7 + 3) };
    return { r: r, type: type, u: u, k: k, gs: gs, pick: function (a) { return a[Math.floor(r() * a.length)]; } };
  }
  function teintes(r, p) {               // les couleurs : en arc-en-ciel tout autour, ou alternées
    var dec = Math.floor(r() * p.teintes.length), s0 = r(), arc = r() < 0.55;
    var Tn = function (i) { return teinte(p, i + dec); }, Sw = function (f) { return degrade(p, f + s0); };
    return { Tn: Tn, Sw: Sw, Cc: function (i, n, dd) { return arc ? Sw(i / n + (dd || 0)) : Tn(i + Math.round((dd || 0) * 7)); } };
  }
  function termine4(S, q, Ls, N, p, avecSpirale, unique, fam, guides) {
    for (var i = 0; i < 4; i++) finitCrayon(Ls[i], q.gs);
    var res = {
      S: S, n: N, fam: fam, type: q.type, e: [], spi: null, bras: N, clair: CR.P.clair, lueur: 0, crayon: true,
      c: Ls.map(function (L, i) { return { cv: L.cv, v: [0.55, -0.8, 0.62, -0.42][i] }; }), fond: toileDeFond(S, p, q.type, unique, guides, fam)
    };
    CR = null;
    if (avecSpirale) spirale(res, p);
    return res;
  }
  function quatre(u, k, r2) { return [deuxCouches(0.27, u, k), deuxCouches(0.5, u, k), deuxCouches(r2 || 0.78, u, k), deuxCouches(1.02, u, k)]; }
  function sombreDe() { return CR.P.clair ? [34, 28, 38] : [10, 8, 12]; }
  function ombreDe(c) { return mix(c, fonce(c), 0.62); }
  function pale(c) { return CR.P.clair ? mix(c, BLANC, 0.5) : mix(c, BLANC, 0.18); }

  // ── formes communes ──
  function secteur(r0, r1, a0, a1) { var c = new Path2D(); c.arc(0, 0, r1, a0, a1); c.arc(0, 0, r0, a1, a0, true); c.closePath(); return c; }
  function polyReg(n, R, a0) { var t = []; for (var i = 0; i < n; i++) { var a = a0 + i * TAU / n; t.push([R * Math.cos(a), R * Math.sin(a)]); } return pPoly(t); }
  function pRayon(r0, r1, hw) { return pPoly([[r0, hw], [r1, 0], [r0, -hw]]); }
  function boucle(c, t) { c.moveTo(t[0][0], t[0][1]); for (var i = 1; i < t.length; i++) c.lineTo(t[i][0], t[i][1]); c.closePath(); }
  function rang(L, r, n, rr, coul, dec) {   // un rang de points de gel, chacun avec son petit reflet
    for (var i = 0; i < n; i++) {
      var a = (i + (dec || 0)) * TAU / n, ca = Math.cos(a), sa = Math.sin(a);
      gel(L, r * ca, r * sa, rr, coul(i), 0.96); gel(L, r * ca - rr * 0.3, r * sa - rr * 0.3, rr * 0.3, BLANCGEL, 0.8);
    }
  }
  function bandeRonde(L, r0, r1, c, w) {   // un anneau colorié entre deux cercles d'encre
    colorie(L, anneauP(r0, r1), { c: c, lw: 0, ang: 0.3, regle: 'evenodd', deborde: 0, cache: 1 });
    encre(L, cercleP(r0), w || 1.6); encre(L, cercleP(r1), w || 1.6);
  }
  function facettes(L, r0, rm, dm, r1, c1, c2, w, cache) {   // une pointe en deux faces : l'une claire, l'autre plus sombre
    var sx = rm * Math.cos(dm), sy = rm * Math.sin(dm), tout = pPoly([[r0, 0], [sx, sy], [r1, 0], [sx, -sy]]);
    if (cache) masque(L, tout, 'nonzero', true);
    colorie(L, pPoly([[r0, 0], [sx, sy], [r1, 0]]), { c: c1, a: r0, b: r1, lw: 0.007, ang: 0.4, deborde: 0, lum: [r0 + (r1 - r0) * 0.5, sy * 0.3, (r1 - r0) * 0.3] });
    colorie(L, pPoly([[r0, 0], [r1, 0], [sx, -sy]]), { c: c2, a: r0, b: r1, lw: 0.007, ang: 1.35, deborde: 0 });
    encre(L, tout, w || 1.9); trait(L, r0, 0, r1, 0, (w || 1.9) * 0.5, 0.85);
  }
  function triangle(L, P3, c, c2, ang) {   // un triangle et, dedans, un plus petit d'une autre couleur
    var ch = pPoly(P3), gx = (P3[0][0] + P3[1][0] + P3[2][0]) / 3, gy = (P3[0][1] + P3[1][1] + P3[2][1]) / 3;
    var rr = Math.hypot(P3[1][0] - gx, P3[1][1] - gy);
    colorie(L, ch, { c: c, lw: 0.007, ang: ang, deborde: 0, lum: [gx, gy, rr * 0.6] }); encre(L, ch, 1.9);
    var inn = pPoly(P3.map(function (q) { return [gx + (q[0] - gx) * 0.48, gy + (q[1] - gy) * 0.48]; }));
    colorie(L, inn, { c: c2, lw: 0.005, ang: ang + 1.1, deborde: 0, cache: 1 }); encre(L, inn, 1.1);
  }
  function pFlamme(r0, r1, hw, ond) {    // une flamme : base large, pointe effilée qui ondule
    var h = [], b = [], n = 18;
    for (var i = 0; i <= n; i++) {
      var t = i / n, x = r0 + (r1 - r0) * t, yc = ond * hw * 0.9 * Math.sin(Math.PI * 1.5 * t) * t, e = hw * Math.pow(1 - t, 0.85) * (0.85 + 0.25 * Math.sin(Math.PI * t));
      h.push([x, yc + e]); b.push([x, yc - e]);
    }
    return pPoly(h.concat(b.reverse()));
  }
  function pLame(r0, r1, hw, cb) {       // une pale qui tourne : elle part du centre et se courbe, toutes dans le même sens
    var h = [], b = [], m = [], n = 24;
    for (var i = 0; i <= n; i++) {
      var t = i / n, rr = r0 + (r1 - r0) * t, ph = cb * Math.pow(t, 1.4), e = hw * (1 - Math.pow(t, 1.6)) * (0.9 + 0.3 * Math.sin(Math.PI * t)) / rr;
      h.push([rr * Math.cos(ph + e), rr * Math.sin(ph + e)]); b.push([rr * Math.cos(ph - e), rr * Math.sin(ph - e)]);
      if (t > 0.06 && t < 0.86) m.push([rr * Math.cos(ph), rr * Math.sin(ph)]);
    }
    return { ch: pPoly(h.concat(b.reverse())), mi: chemin(m), bout: [r1 * Math.cos(cb), r1 * Math.sin(cb)] };
  }

  // ── l'étoile : pointes à facettes, losanges ou triangles gigognes, damier, cadre carré à quatre portes ──
  function contourPalais(e, gw, gh, gt, gb) {   // le carré et ses quatre portes en T, vus du dessus
    var t = [], s, i, cote = [[e, -e], [e, -gw], [e + gh, -gw], [e + gh, -gt], [e + gh + gb, -gt], [e + gh + gb, gt], [e + gh, gt], [e + gh, gw], [e, gw]];
    for (s = 0; s < 4; s++) {
      var a = s * Math.PI / 2, ca = Math.cos(a), sa = Math.sin(a);
      for (i = 0; i < cote.length; i++) t.push([cote[i][0] * ca - cote[i][1] * sa, cote[i][0] * sa + cote[i][1] * ca]);
    }
    return t;
  }
  function damier(L, rA, rC, nd, c1, c2) {      // un anneau de cases, deux rangs, deux couleurs
    var rB = (rA + rC) / 2, P1 = new Path2D(), P2 = new Path2D(), i, j;
    for (i = 0; i < nd; i++) for (j = 0; j < 2; j++) (((i + j) % 2) ? P2 : P1).addPath(secteur(j ? rB : rA, j ? rC : rB, i * TAU / nd, (i + 1) * TAU / nd));
    colorie(L, P1, { c: c1, lw: 0, ang: 0.3, deborde: 0, cache: 1 }); colorie(L, P2, { c: c2, lw: 0, ang: 1.2, deborde: 0, cache: 1 });
    encre(L, cercleP(rA), 1.6); encre(L, cercleP(rB), 0.9, 0.85); encre(L, cercleP(rC), 1.6);
    for (i = 0; i < nd; i++) { var a = i * TAU / nd; trait(L, rA * Math.cos(a), rA * Math.sin(a), rC * Math.cos(a), rC * Math.sin(a), 0.9, 0.85); }
  }
  function flammes(L, r0, r1, nf, Cc) {         // la couronne de flammes, tout autour
    var hw = largeur((r0 + r1) / 2, nf, 1.0);
    for (var i = 0; i < nf; i++) tourne(L, i * TAU / nf, function () {
      var ch = pFlamme(r0, r1, hw, i % 2 ? 1 : -1);
      colorie(L, ch, { c: Cc(i, nf, 0.1), c2: Cc(i + 2, nf, 0.6), a: r0, b: r1, vers: 'base', lw: 0.006, ang: 0.5, deborde: 0, cache: 1 });
      encre(L, ch, 1.5);
    });
  }
  function construitEtoile(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'etoile'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 12, 12, 16]), n0 = pick([6, 8, 8, 12]), v1 = pick(['losanges', 'triangles']), cadre = pick(['palais', 'palais', 'etoile8', 'aucun']);
    var libre = cadre === 'aucun', L2 = libre ? 0.765 : 0.618, Ls = quatre(q.u, q.k, L2 + 0.03), L, i, ch, sombre = sombreDe();
    var dm = Math.PI / n0;

    // ── le cœur : une étoile à facettes devant une autre, un polygone, le point central ──
    L = Ls[0];
    for (i = 0; i < n0; i++) tourne(L, (i + 0.5) * TAU / n0, function () {
      facettes(L, 0.05, 0.1, dm * 0.62, 0.178, Cc(i, n0, 0.5), ombreDe(Cc(i + 3, n0, 0.75)), 1.6);
    });
    for (i = 0; i < n0; i++) tourne(L, i * TAU / n0, function () {
      facettes(L, 0.04, 0.105, dm * 0.6, 0.245, Cc(i, n0), ombreDe(Cc(i, n0)), 2, true);
      gel(L, 0.253, 0, 0.0058, Cc(i, n0, 0.5), 0.96);
    });
    ch = polyReg(n0, 0.07, dm); colorie(L, ch, { c: Tn(2), c2: Tn(5), a: 0, b: 0.07, vers: 'base', lw: 0.008, ang: 0.3, cache: 2 }); encre(L, ch, 2);
    ch = cercleP(0.044); colorie(L, ch, { c: Tn(4), lw: 0.006, ang: 1.1, cache: 2, lum: [-0.012, -0.014, 0.026] }); encre(L, ch, 1.7);
    encre(L, polyReg(3, 0.034, -Math.PI / 2), 1); encre(L, polyReg(3, 0.034, Math.PI / 2), 1);
    gel(L, 0, 0, 0.0085, Tn(1), 0.97); gel(L, -0.0025, -0.0025, 0.0026, BLANCGEL, 0.85);

    // ── deuxième couronne : losanges à quatre facettes, ou triangles gigognes ──
    L = Ls[1];
    if (v1 === 'losanges') {
      var hw = largeur(0.385, N, 0.95);
      for (i = 0; i < N; i++) tourne(L, i * TAU / N, function () {
        var c = Cc(i, N, 0.2), cs = ombreDe(c), tout = pPoly([[0.285, 0], [0.385, hw], [0.49, 0], [0.385, -hw]]);
        colorie(L, pPoly([[0.285, 0], [0.385, hw], [0.385, 0]]), { c: c, lw: 0.006, ang: 0.3, deborde: 0, lum: [0.35, hw * 0.35, 0.05] });
        colorie(L, pPoly([[0.385, 0], [0.385, hw], [0.49, 0]]), { c: cs, lw: 0.006, ang: 1.2, deborde: 0 });
        colorie(L, pPoly([[0.385, 0], [0.49, 0], [0.385, -hw]]), { c: c, lw: 0.006, ang: 0.9, deborde: 0, lum: [0.42, -hw * 0.3, 0.045] });
        colorie(L, pPoly([[0.285, 0], [0.385, 0], [0.385, -hw]]), { c: cs, lw: 0.006, ang: 1.6, deborde: 0 });
        encre(L, tout, 2); trait(L, 0.285, 0, 0.49, 0, 1, 0.9); trait(L, 0.385, -hw, 0.385, hw, 1, 0.9);
        gel(L, 0.385, 0, 0.0075, Cc(i, N, 0.6), 0.97); gel(L, 0.3825, -0.0025, 0.0023, BLANCGEL, 0.85);
      });
      for (i = 0; i < N; i++) tourne(L, (i + 0.5) * TAU / N, function () {
        facettes(L, 0.415, 0.452, Math.PI / N * 0.42, 0.495, Cc(i + 1, N, 0.7), ombreDe(Cc(i + 1, N, 0.7)), 1.5);
        gel(L, 0.312, 0, 0.0068, Cc(i, N, 0.4), 0.96);
      });
    } else {
      var s0 = Math.PI / N, c0 = Math.cos(s0), z0 = Math.sin(s0);
      for (i = 0; i < N; i++) tourne(L, i * TAU / N, function () {
        triangle(L, [[0.29 * c0, 0.29 * z0], [0.488, 0], [0.29 * c0, -0.29 * z0]], Cc(i, N), Cc(i + 3, N, 0.6), 0.4);
      });
      for (i = 0; i < N; i++) tourne(L, (i + 0.5) * TAU / N, function () {
        triangle(L, [[0.49 * c0, 0.49 * z0], [0.292, 0], [0.49 * c0, -0.49 * z0]], Cc(i, N, 0.45), Cc(i + 2, N, 0.15), 1.2);
      });
      encre(L, cercleP(0.29), 1.6); encre(L, cercleP(0.49), 1.6);
    }

    // ── troisième couronne : un damier, puis de grandes pointes à facettes, longues et courtes ──
    L = Ls[2];
    var b0 = 0.505;
    if (libre) { damier(L, 0.505, 0.551, Math.round(TAU * 0.528 / 0.03 / 2) * 2, Tn(5), sombre); b0 = 0.551; }
    for (i = 0; i < N; i++) tourne(L, (i + 0.5) * TAU / N, function () {
      var lg = i % 2 === 0, r1 = lg ? L2 : b0 + (L2 - b0) * 0.62, cc = Cc(i, N, lg ? 0 : 0.5);
      facettes(L, b0, b0 + (L2 - b0) * (libre ? 0.23 : 0.28), Math.PI / N * (lg ? 0.8 : 0.62), r1, cc, ombreDe(cc), 2, true);
      gel(L, r1 + 0.0085, 0, 0.0058, Cc(i + 2, N, 0.3), 0.96);
    });
    if (!libre) rang(L, 0.503, Math.round(TAU * 0.503 / 0.024), 0.0042, function (j) { return Cc(j, 40, 0.5); });

    // ── la couronne du bord : un cadre carré à quatre portes, ou une étoile à huit pointes, ou des losanges ──
    L = Ls[3];
    var nf = Math.min(64, 4 * N), e0 = 0.662, e1 = 0.7, gw = 0.075, gh = 0.06, gt = 0.115, gb = 0.032;
    flammes(L, 0.918, 0.995, nf, Cc);
    encre(L, cercleP(0.918), 1.6);
    if (cadre === 'palais') {
      var dehors = new Path2D(); dehors.arc(0, 0, 0.918, 0, TAU); boucle(dehors, contourPalais(e1, gw, gh, gt, gb));
      colorie(L, dehors, { c: pale(Tn(6)), lw: 0, ang: 0.5, regle: 'evenodd', clip: cercleP(0.918), deborde: 0, cache: 1 });
      var cour = new Path2D(); cour.rect(-e0, -e0, 2 * e0, 2 * e0); cour.moveTo(0.655, 0); cour.arc(0, 0, 0.655, 0, TAU, true);
      colorie(L, cour, { c: pale(Tn(3)), lw: 0, ang: 1.1, regle: 'evenodd', deborde: 0, cache: 1 });
      for (i = 0; i < 4; i++) tourne(L, Math.PI / 4 + i * Math.PI / 2, function () {
        facettes(L, 0.72, 0.775, 0.12, 0.885, Tn(5), ombreDe(Tn(5)), 1.6);
        gel(L, 0.705, 0, 0.0075, Tn(0), 0.96);
      });
      ch = carreP(e0, e1); colorie(L, ch, { c: Tn(1), lw: 0.006, ang: 0.2, regle: 'evenodd', cache: 2, deborde: 0 }); encre(L, ch, 2);
      for (i = 0; i < 4; i++) tourne(L, i * Math.PI / 2, function () {
        var porte = pPoly([[e0, -gw], [e1 + gh, -gw], [e1 + gh, -gt], [e1 + gh + gb, -gt], [e1 + gh + gb, gt], [e1 + gh, gt], [e1 + gh, gw], [e0, gw]]);
        colorie(L, porte, { c: Tn(4), lw: 0.007, ang: 0.8, cache: 2, deborde: 0, lum: [e1 + gh * 0.5, 0, gt * 0.9] }); encre(L, porte, 2);
        var inn = rectP(e0 + 0.012, -gw * 0.52, e1 + gh - 0.012, gw * 0.52);
        colorie(L, inn, { c: Tn(7), lw: 0.005, ang: 1.4, cache: 1, deborde: 0 }); encre(L, inn, 1.1);
        gel(L, e1 + gh + gb * 0.5, 0, 0.0072, Tn(2), 0.96); gel(L, e1 + gh + gb * 0.5 - 0.002, -0.002, 0.0022, BLANCGEL, 0.85);
      });
    } else if (cadre === 'etoile8') {
      var tout8 = anneauP(0.655, 1.0), qA = new Path2D(); qA.rect(-e1, -e1, 2 * e1, 2 * e1);
      colorie(L, qA, { c: pale(Tn(6)), lw: 0, ang: 0.5, clip: tout8, deborde: 0, cache: 2 });
      tourne(L, Math.PI / 4, function () { colorie(L, qA, { c: pale(Tn(3)), lw: 0, ang: 0.9, clip: tout8, deborde: 0, cache: 2 }); });
      ch = carreP(e0, e1); colorie(L, ch, { c: Tn(1), lw: 0.006, ang: 0.2, regle: 'evenodd', cache: 2, deborde: 0 }); encre(L, ch, 2);
      tourne(L, Math.PI / 4, function () { colorie(L, ch, { c: Tn(4), lw: 0.006, ang: 1.0, regle: 'evenodd', cache: 2, deborde: 0 }); encre(L, ch, 2); });
      for (i = 0; i < 8; i++) tourne(L, i * Math.PI / 4, function () {
        gel(L, 0.9, 0, 0.0085, i % 2 ? Tn(2) : Tn(5), 0.96); gel(L, 0.8975, -0.0025, 0.0026, BLANCGEL, 0.85);
      });
    } else {
      var n3 = 2 * N;
      for (i = 0; i < n3; i++) tourne(L, i * TAU / n3, function () {
        facettes(L, 0.785, 0.84, Math.PI / n3 * 0.9, 0.9, Cc(i, n3, 0.3), ombreDe(Cc(i, n3, 0.3)), 1.8);
      });
      rang(L, 0.79, n3, 0.0058, function (j) { return Cc(j, n3, 0.8); }, 0.5);
    }
    if (!libre) damier(L, 0.632, 0.652, Math.round(TAU * 0.642 / 0.022 / 2) * 2, Tn(5), sombre);
    return termine4(S, q, Ls, N, p, avecSpirale, unique, 'etoile', [0.044, 0.07, 0.178, 0.245, 0.29, 0.385, 0.49, 0.505, L2, 0.918, 0.995]);
  }

  // ── les entrelacs : des rubans fermés qui passent tour à tour dessus et dessous ──
  // On cherche chaque croisement, on alterne dessus et dessous le long de chaque ruban (un parcours en largeur accorde
  // les rubans entre eux), puis là où le ruban du dessus a été dessiné le premier, on le redessine dans un petit disque :
  // les mêmes motifs de crayon (même graine), donc aucune couture.
  function cerclePts(cx, cy, R, n) { var t = []; for (var i = 0; i < n; i++) { var a = i / n * TAU; t.push([cx + R * Math.cos(a), cy + R * Math.sin(a)]); } return t; }
  function ondePts(R, a, kk, ph, n) { var t = []; for (var i = 0; i < n; i++) { var th = i / n * TAU, rr = R + a * Math.sin(kk * th + ph); t.push([rr * Math.cos(th), rr * Math.sin(th)]); } return t; }
  function ellipsePts(cx, cy, A, Bb, rot, n) {
    var t = [], c = Math.cos(rot), s = Math.sin(rot);
    for (var i = 0; i < n; i++) { var a = i / n * TAU, x = A * Math.cos(a), y = Bb * Math.sin(a); t.push([cx + x * c - y * s, cy + x * s + y * c]); }
    return t;
  }
  function bande(t, w) {                 // un ruban fermé : ses deux bords (règle pair-impair) et sa ligne du milieu
    var n = t.length, A = [], Bb = [], i;
    for (i = 0; i < n; i++) {
      var a = t[(i + n - 1) % n], b = t[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1;
      A.push([t[i][0] - dy / l * w / 2, t[i][1] + dx / l * w / 2]); Bb.push([t[i][0] + dy / l * w / 2, t[i][1] - dx / l * w / 2]);
    }
    var ch = new Path2D(), mi = new Path2D(); boucle(ch, A); boucle(ch, Bb); boucle(mi, t);
    return { ch: ch, mi: mi };
  }
  function croise(rb) {                  // tous les croisements entre deux rubans différents
    var X = [], a, b, i, j;
    rb.forEach(function (q) {
      var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      q.p.forEach(function (P) { if (P[0] < x0) x0 = P[0]; if (P[0] > x1) x1 = P[0]; if (P[1] < y0) y0 = P[1]; if (P[1] > y1) y1 = P[1]; });
      q.bb = [x0, y0, x1, y1]; q.x = [];
    });
    for (a = 0; a < rb.length; a++) for (b = a + 1; b < rb.length; b++) {
      var A = rb[a], Bq = rb[b];
      if (A.bb[2] < Bq.bb[0] || Bq.bb[2] < A.bb[0] || A.bb[3] < Bq.bb[1] || Bq.bb[3] < A.bb[1]) continue;
      var pa = A.p, pb = Bq.p, na = pa.length, nb = pb.length;
      for (i = 0; i < na; i++) {
        var p1 = pa[i], p2 = pa[(i + 1) % na], sx0 = Math.min(p1[0], p2[0]), sx1 = Math.max(p1[0], p2[0]), sy0 = Math.min(p1[1], p2[1]), sy1 = Math.max(p1[1], p2[1]);
        if (sx1 < Bq.bb[0] || sx0 > Bq.bb[2] || sy1 < Bq.bb[1] || sy0 > Bq.bb[3]) continue;
        for (j = 0; j < nb; j++) {
          var p3 = pb[j], p4 = pb[(j + 1) % nb];
          if (Math.max(p3[0], p4[0]) < sx0 || Math.min(p3[0], p4[0]) > sx1 || Math.max(p3[1], p4[1]) < sy0 || Math.min(p3[1], p4[1]) > sy1) continue;
          var d1x = p2[0] - p1[0], d1y = p2[1] - p1[1], d2x = p4[0] - p3[0], d2y = p4[1] - p3[1], den = d1x * d2y - d1y * d2x;
          if (Math.abs(den) < 1e-14) continue;
          var ex = p3[0] - p1[0], ey = p3[1] - p1[1], t = (ex * d2y - ey * d2x) / den, s = (ex * d1y - ey * d1x) / den;
          if (t < 0 || t >= 1 || s < 0 || s >= 1) continue;
          var an = Math.abs(Math.atan2(den, d1x * d2x + d1y * d2y));
          X.push({ a: a, b: b, sa: i + t, sb: j + s, x: p1[0] + t * d1x, y: p1[1] + t * d1y, al: Math.min(an, Math.PI - an) });
        }
      }
    }
    return X;
  }
  function alterne(rb, X) {              // dessus, dessous, dessus… le long de chaque ruban, accordés d'un ruban à l'autre
    X.forEach(function (x, k) { rb[x.a].x.push([x.sa, k, 0]); rb[x.b].x.push([x.sb, k, 1]); });
    rb.forEach(function (q) { q.x.sort(function (m, n) { return m[0] - n[0]; }); q.x.forEach(function (e, i) { if (e[2]) X[e[1]].ib = i; else X[e[1]].ia = i; }); });
    var f = rb.map(function () { return -1; }), adj = rb.map(function () { return []; }), s;
    X.forEach(function (x) { var par = (1 + x.ia + x.ib) % 2; adj[x.a].push([x.b, par]); adj[x.b].push([x.a, par]); });
    for (s = 0; s < rb.length; s++) {
      if (f[s] >= 0) continue;
      f[s] = 0; var file = [s];
      while (file.length) { var c = file.shift(); adj[c].forEach(function (e) { if (f[e[0]] < 0) { f[e[0]] = (f[c] + e[1]) % 2; file.push(e[0]); } }); }
    }
    X.forEach(function (x) { x.dessus = (x.ia + f[x.a]) % 2 === 0 ? x.a : x.b; });
  }
  function gomme(x, ch, lw) { x.save(); x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; x.fill(ch, 'evenodd'); if (lw) { x.lineWidth = lw; x.strokeStyle = '#000'; x.stroke(ch); } x.restore(); }
  function peintRuban(L, q, cache) {
    colorie(L, q.b.ch, { c: q.c, regle: 'evenodd', lw: 0.006, ang: q.ang, cache: cache ? 2 : 0, rt: alea(q.sd), deborde: 0 });
    encre(L, q.b.ch, 1.7); encre(L, q.b.mi, 0.7, 0.5);
  }
  function tisse(L, rb, w, r) {
    var X = croise(rb);
    alterne(rb, X);
    rb.forEach(function (q) { q.b = bande(q.p, w); q.sd = Math.floor(r() * 2147483647); q.ang = r() * Math.PI; });
    rb.forEach(function (q) { peintRuban(L, q, true); });
    X.forEach(function (x) {
      var o = rb[x.dessus], autre = x.dessus === x.a ? x.b : x.a;
      if (x.dessus > autre) return;                       // dessiné après l'autre : il est déjà dessus
      var R = w / (2 * Math.sin(Math.max(0.35, x.al) / 2)) + 0.3 * w, d = new Path2D(); d.arc(x.x, x.y, R, 0, TAU);
      L.c.save(); L.t.save(); L.c.clip(d); L.t.clip(d);
      gomme(L.c, o.b.ch, 0); gomme(L.t, o.b.ch, 1.7 * CR.px);
      peintRuban(L, o, false);
      L.c.restore(); L.t.restore();
    });
    return X.length;
  }
  function anneauxEnRond(R, n, rapport, w, rmax) {   // n anneaux en rond, chacun croise ses deux voisins
    var sn = Math.sin(Math.PI / n), ro = R * sn / rapport;
    if (rmax && R + ro + w / 2 > rmax) { R = (rmax - w / 2) / (1 + sn / rapport); ro = R * sn / rapport; }
    return { R: R, ro: ro };
  }
  function construitEntrelacs(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'entrelacs'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 10, 12, 12, 16]), n0 = pick([5, 6, 7, 8]), v1 = pick(['chaine', 'tresse']), v2 = pick(['lacs', 'tresse']), v3 = pick(['tresse', 'chaine']);
    var Ls = quatre(q.u, q.k), L, i, rb, w, ch, g0;

    // ── le cœur : des anneaux en rond, chacun passe dessus puis dessous ses voisins ──
    L = Ls[0]; w = 0.03;
    g0 = anneauxEnRond(0.13, n0, n0 === 5 ? 0.8 : pick([0.72, 0.8]), w, 0.236);
    rb = []; for (i = 0; i < n0; i++) { var a = i * TAU / n0; rb.push({ p: cerclePts(g0.R * Math.cos(a), g0.R * Math.sin(a), g0.ro, 120), c: Cc(i, n0) }); }
    tisse(L, rb, w, r);
    for (i = 0; i < n0; i++) { var a1 = i * TAU / n0; gel(L, g0.R * Math.cos(a1), g0.R * Math.sin(a1), 0.0085, Cc(i, n0, 0.5), 0.96); }
    var rc = g0.R - g0.ro - w / 2 - 0.008;
    if (rc > 0.016) { ch = cercleP(rc); colorie(L, ch, { c: Tn(4), lw: 0.006, ang: 0.8, cache: 2, lum: [-rc * 0.3, -rc * 0.35, rc * 0.6] }); encre(L, ch, 1.8); }
    gel(L, 0, 0, 0.0095, Tn(2), 0.97); gel(L, -0.003, -0.003, 0.0028, BLANCGEL, 0.85);
    bandeRonde(L, 0.246, 0.258, Tn(6), 1.4);

    // ── deuxième couronne : une chaîne d'anneaux, ou une tresse à trois brins ──
    L = Ls[1];
    if (v1 === 'chaine') {
      var n1 = pick([16, 20]), g1 = anneauxEnRond(0.383, n1, n1 === 16 ? 0.8 : 0.72, 0.03, 0.492);
      rb = []; for (i = 0; i < n1; i++) { var b1 = i * TAU / n1; rb.push({ p: cerclePts(g1.R * Math.cos(b1), g1.R * Math.sin(b1), g1.ro, 110), c: i % 2 ? Tn(1) : Tn(5) }); }
      tisse(L, rb, 0.03, r);
      for (i = 0; i < n1; i++) { var b2 = i * TAU / n1; gel(L, g1.R * Math.cos(b2), g1.R * Math.sin(b2), 0.0075, Cc(i, n1, 0.3), 0.96); }
    } else {
      var k1 = Math.min(6, N / 2);
      rb = [0, 1, 2].map(function (j) { return { p: ondePts(0.383, 0.075, k1, j * TAU / 3, 70 * k1), c: Tn(j * 3 + 1) }; });
      tisse(L, rb, 0.032, r);
    }

    // ── troisième couronne : des lacs pris entre deux cercles, ou une tresse à deux brins ──
    L = Ls[2];
    if (v2 === 'lacs') {
      var bl = Math.min(0.075, 0.45 * Math.PI * 0.64 / N);
      rb = [{ p: cerclePts(0, 0, 0.578, 300), c: Tn(2) }, { p: cerclePts(0, 0, 0.702, 360), c: Tn(6) }];
      for (i = 0; i < N; i++) { var b3 = (i + 0.5) * TAU / N; rb.push({ p: ellipsePts(0.64 * Math.cos(b3), 0.64 * Math.sin(b3), 0.118, bl, b3, 110), c: Cc(i, N, 0.3) }); }
      tisse(L, rb, 0.032, r);
      for (i = 0; i < N; i++) { var b4 = (i + 0.5) * TAU / N; gel(L, 0.64 * Math.cos(b4), 0.64 * Math.sin(b4), 0.0085, Cc(i + 2, N, 0.6), 0.96); }
      rang(L, 0.64, N, 0.006, function (j) { return Cc(j, N, 0.8); });
    } else {
      var k2 = N, a2 = Math.min(0.095, 0.4096 / (k2 * k2 * 0.026));
      rb = [{ p: ondePts(0.64, a2, k2, 0, 48 * k2), c: Tn(0) }, { p: ondePts(0.64, a2, k2, Math.PI, 48 * k2), c: Tn(4) }];
      tisse(L, rb, 0.034, r);
      rang(L, 0.64, k2, 0.0095, function (j) { return Cc(j, k2, 0.5); }, 0.25);
      rang(L, 0.64, k2, 0.0095, function (j) { return Cc(j + 3, k2, 0.5); }, 0.75);
    }

    // ── la couronne du bord : une tresse, ou une chaîne de petits anneaux, puis un rang de points ──
    L = Ls[3];
    if (v3 === 'tresse') {
      var k3 = Math.min(24, 2 * N);
      rb = [{ p: ondePts(0.888, 0.062, k3, 0, 30 * k3), c: Tn(3) }, { p: ondePts(0.888, 0.062, k3, Math.PI, 30 * k3), c: Tn(7) }];
      tisse(L, rb, 0.03, r);
      rang(L, 0.888, k3, 0.0085, function (j) { return Cc(j, k3, 0.4); }, 0.25);
      rang(L, 0.888, k3, 0.0085, function (j) { return Cc(j, k3, 0.9); }, 0.75);
    } else {
      var g3 = anneauxEnRond(0.89, 48, 0.777, 0.024, 0.978);
      rb = []; for (i = 0; i < 48; i++) { var b5 = i * TAU / 48; rb.push({ p: cerclePts(g3.R * Math.cos(b5), g3.R * Math.sin(b5), g3.ro, 90), c: i % 2 ? Tn(3) : Tn(7) }); }
      tisse(L, rb, 0.024, r);
      for (i = 0; i < 48; i++) { var b6 = i * TAU / 48; gel(L, g3.R * Math.cos(b6), g3.R * Math.sin(b6), 0.006, Cc(i, 48, 0.5), 0.96); }
    }
    rang(L, 0.988, 4 * N, 0.0058, function (j) { return Cc(j, 4 * N, 0.2); });
    return termine4(S, q, Ls, N, p, avecSpirale, unique, 'entrelacs', [g0.R, 0.236, 0.252, 0.383, 0.5, 0.578, 0.64, 0.702, 0.888, 0.988]);
  }

  // ── le soleil : un disque à spirale, des flammes qui ondulent, des rayons fins, des pales en tourbillon ──
  function construitSoleil(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'soleil'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 10, 12, 12, 16]), v1 = pick(['rayons', 'flammes']), v2 = pick(['tourbillon', 'tourbillon', 'rayons']), v3 = pick(['dents', 'aiguilles']);
    var ond = r() < 0.5 ? 1 : -1, sens = r() < 0.5 ? 1 : -1, cb = 0.5 + r() * 0.25;
    var Ls = quatre(q.u, q.k), L, i, ch, n0 = N <= 12 ? N : N / 2;

    // ── le cœur : des rayons fins, des flammes qui ondulent, le disque du soleil et sa spirale ──
    L = Ls[0];
    for (i = 0; i < n0; i++) tourne(L, (i + 0.5) * TAU / n0, function () {
      ch = pRayon(0.08, 0.25, largeur(0.1, n0, 0.42));
      colorie(L, ch, { c: Cc(i, n0, 0.5), c2: Cc(i + 2, n0, 0.8), a: 0.08, b: 0.25, vers: 'pointe', lw: 0.006, ang: 0.2 });
      encre(L, ch, 1.6); trait(L, 0.1, 0, 0.215, 0, 0.8, 0.8);
      gel(L, 0.258, 0, 0.0052, Cc(i, n0, 0.2), 0.96);
    });
    for (i = 0; i < n0; i++) tourne(L, i * TAU / n0, function () {
      ch = pFlamme(0.07, 0.232, largeur(0.1, n0, 0.95), ond);
      colorie(L, ch, { c: Cc(i, n0), c2: Cc(i + 1, n0, 0.3), a: 0.07, b: 0.232, vers: 'pointe', lw: 0.01, ang: 0.6, cache: 2, lum: [0.12, 0, 0.032] });
      encre(L, ch, 2); encre(L, pFlamme(0.095, 0.2, largeur(0.1, n0, 0.42), ond), 1, 0.9);
    });
    ch = cercleP(0.088); colorie(L, ch, { c: Tn(3), c2: Tn(1), a: 0, b: 0.088, vers: 'base', lw: 0.01, ang: 0.4, cache: 2, lum: [-0.025, -0.03, 0.045] }); encre(L, ch, 2.2);
    encre(L, cercleP(0.07), 1.1);
    rang(L, 0.079, 18, 0.0042, function (j) { return Cc(j, 18, 0.5); });
    encre(L, spiraleP(0, 0, 0.058, 2.6, ond), 1.4);
    gel(L, 0, 0, 0.007, Tn(6), 0.97);

    // ── deuxième couronne : des festons, puis des rayons longs et courts, ou des flammes ──
    L = Ls[1];
    var n1 = 2 * N > 24 ? N : 2 * N;
    if (v1 === 'rayons') {
      for (i = 0; i < n1; i++) tourne(L, i * TAU / n1, function () {
        var lg = i % 2 === 0, r1 = lg ? 0.495 : 0.43;
        ch = pRayon(0.3, r1, largeur(0.3, n1, 0.62));
        colorie(L, ch, { c: Cc(i, n1, lg ? 0 : 0.4), c2: Cc(i + 3, n1, 0.6), a: 0.3, b: r1, vers: 'pointe', lw: 0.007, ang: 0.3, cache: 1, lum: [0.33 + (r1 - 0.3) * 0.25, 0, 0.03] });
        encre(L, ch, 1.8); trait(L, 0.315, 0, r1 - 0.03, 0, 0.8, 0.75);
        if (!lg) gel(L, r1 + 0.013, 0, 0.0068, Cc(i, n1, 0.8), 0.96);
      });
    } else {
      for (i = 0; i < n1; i++) tourne(L, i * TAU / n1, function () {
        var lg = i % 2 === 0, r1 = lg ? 0.495 : 0.44;
        ch = pFlamme(0.3, r1, largeur(0.32, n1, lg ? 1.05 : 0.8), ond);
        colorie(L, ch, { c: Cc(i, n1, lg ? 0 : 0.5), c2: Cc(i + 2, n1, 0.7), a: 0.3, b: r1, vers: 'pointe', lw: 0.008, ang: 0.5, cache: 2, lum: [0.35, 0, 0.028] });
        encre(L, ch, 1.8); encre(L, pFlamme(0.33, r1 - 0.045, largeur(0.32, n1, lg ? 0.45 : 0.32), ond), 0.9, 0.85);
      });
    }
    for (i = 0; i < n1; i++) tourne(L, (i + 0.5) * TAU / n1, function () {
      ch = pDemi(0.272, largeur(0.272, n1, 0.98));
      colorie(L, ch, { c: Cc(i, n1, 0.7), lw: 0.006, ang: 0.4, deborde: 0, cache: 2 }); encre(L, ch, 1.6);
      gel(L, 0.284, 0, 0.0045, BLANCGEL, 0.85);
    });

    // ── troisième couronne : des pales qui tournent toutes dans le même sens, ou des rayons et des flammes ──
    L = Ls[2];
    if (v2 === 'tourbillon') {
      for (i = 0; i < N; i++) tourne(L, i * TAU / N, function () {
        var lm = pLame(0.512, 0.772, largeur(0.56, N, 1.0), sens * cb);
        colorie(L, lm.ch, { c: Cc(i, N), c2: Cc(i + 2, N, 0.4), a: 0.512, b: 0.772, vers: 'base', lw: 0.012, ang: 0.7, cache: 2, lum: [0.6, 0, 0.04] });
        encre(L, lm.ch, 2.1); encre(L, lm.mi, 0.9, 0.85);
        gel(L, lm.bout[0], lm.bout[1], 0.0062, Cc(i, N, 0.5), 0.96);
      });
      for (i = 0; i < N; i++) tourne(L, (i + 0.5) * TAU / N, function () { gel(L, 0.535, 0, 0.0075, Cc(i, N, 0.75), 0.96); gel(L, 0.5328, -0.0022, 0.0023, BLANCGEL, 0.85); });
    } else {
      for (i = 0; i < N; i++) tourne(L, (i + 0.5) * TAU / N, function () {
        ch = pFlamme(0.515, 0.7, largeur(0.56, N, 0.75), ond);
        colorie(L, ch, { c: Cc(i, N, 0.5), c2: Cc(i + 1, N, 0.9), a: 0.515, b: 0.7, vers: 'pointe', lw: 0.008, ang: 0.5, lum: [0.57, 0, 0.035] });
        encre(L, ch, 1.8);
      });
      for (i = 0; i < N; i++) tourne(L, i * TAU / N, function () {
        ch = pRayon(0.512, 0.775, largeur(0.512, N, 0.5));
        colorie(L, ch, { c: Cc(i, N), c2: Cc(i + 3, N, 0.4), a: 0.512, b: 0.775, vers: 'pointe', lw: 0.009, ang: 0.3, cache: 2, lum: [0.56, 0, 0.035] });
        encre(L, ch, 2); trait(L, 0.53, 0, 0.74, 0, 0.9, 0.8);
      });
    }
    rang(L, 0.508, Math.round(TAU * 0.508 / 0.026), 0.0042, function (j) { return Cc(j, 40, 0.3); });

    // ── la couronne du bord : une bande, puis des dents ou des aiguilles, et des points ──
    L = Ls[3];
    if (v3 === 'dents') {
      var n3 = 3 * N > 36 ? 2 * N : 3 * N, w3 = 0.805 * Math.sin(Math.PI / n3);
      for (i = 0; i < n3; i++) tourne(L, i * TAU / n3, function () {
        triangle(L, [[0.805, -w3], [0.948, 0], [0.805, w3]], Cc(i, n3), Cc(i + 2, n3, 0.5), 0.6);
        gel(L, 0.963, 0, 0.0058, Cc(i, n3, 0.5), 0.96);
      });
      for (i = 0; i < n3; i++) tourne(L, (i + 0.5) * TAU / n3, function () { gel(L, 0.83, 0, 0.0052, BLANCGEL, 0.8); });
    } else {
      var n4 = 4 * N;
      for (i = 0; i < n4; i++) tourne(L, i * TAU / n4, function () {
        var lg = i % 2 === 0, r1 = lg ? 0.985 : 0.9;
        ch = pRayon(0.805, r1, largeur(0.805, n4, lg ? 0.75 : 0.55));
        colorie(L, ch, { c: Cc(i, n4, lg ? 0 : 0.5), c2: Cc(i + 2, n4, 0.7), a: 0.805, b: r1, vers: 'pointe', lw: 0.006, ang: 0.4, cache: 1 });
        encre(L, ch, 1.6);
        if (!lg) gel(L, r1 + 0.012, 0, 0.0058, Cc(i, n4, 0.8), 0.96);
      });
    }
    bandeRonde(L, 0.784, 0.8, Tn(7), 1.6);
    return termine4(S, q, Ls, N, p, avecSpirale, unique, 'soleil', [0.07, 0.088, 0.232, 0.25, 0.272, 0.43, 0.495, 0.508, 0.772, 0.792, 0.948]);
  }

  var FAB = { lotus: construitLotus, etoile: construitEtoile, entrelacs: construitEntrelacs, soleil: construitSoleil };
  function construit(S, graine, fam, p, avecSpirale, unique) { return (FAB[fam] || FAB.lotus)(S, graine, p, avecSpirale, unique); }

  // ───────────── la feuille de papier (gardée pour les trois derniers mandalas) ─────────────
  var fonds = {}, fondsCles = [];
  function toileDeFond(S, p, f, unique, guides, cle, rayons) {
    var key = S + '|' + f + '|' + (cle || 'lotus');
    if (fonds[key]) return fonds[key];
    var cv = papierFond(S, f, guides, rayons);
    if (!unique) { fonds[key] = cv; fondsCles.push(key); while (fondsCles.length > 3) delete fonds[fondsCles.shift()]; }
    return cv;
  }

  function flou(cv) {           // une copie très floue (réduite puis agrandie) : la lueur d'une couronne, faite une seule fois
    var a = toile0(Math.max(8, Math.round(cv.width / 4))); a.getContext('2d').drawImage(cv, 0, 0, a.width, a.width);
    var b = toile0(Math.max(4, Math.round(cv.width / 12))); b.getContext('2d').drawImage(a, 0, 0, b.width, b.width);
    return b;
  }

  function spirale(m, p) {        // la spirale de la transe : des bras d'or fin, du cœur vers le bord
    var S = m.S, u = S / 2 * U, k = Math.max(0.6, S / 800), cs = Math.ceil(2 * u + 24 * k), cv = toile0(cs);
    var x = cv.getContext('2d'); x.translate(cs / 2, cs / 2); x.scale(u, u); x.lineCap = 'round'; x.lineJoin = 'round';
    for (var i = 0; i < m.bras; i++) {
      var pts = [];
      for (var j = 0; j <= 96; j++) { var th = j / 96 * 5.2, ra = 0.04 * Math.exp(0.62 * th), a = i * TAU / m.bras + th; pts.push([ra * Math.cos(a), ra * Math.sin(a)]); }
      for (var s = 0; s < 8; s++) {     // le trait s'épaissit vers le bord, comme un coup de pinceau
        var c = new Path2D(), j0 = s * 12, w = (0.6 + s * 0.42) * k / u;
        c.moveTo(pts[j0][0], pts[j0][1]); for (j = j0 + 1; j <= j0 + 12; j++) c.lineTo(pts[j][0], pts[j][1]);
        x.lineWidth = w + 1.6 * k / u; x.strokeStyle = rgba(p.encre, 0.5); x.stroke(c);
        x.lineWidth = w; x.strokeStyle = rgba(OR[1], 1); x.stroke(c);
        x.lineWidth = w * 0.4; x.strokeStyle = rgba(OR[2], 0.9); x.stroke(c);
      }
    }
    m.spi = cv; m.spiFl = flou(cv);
  }

  // ───────────── une image ─────────────
  function compose(x, S, t, m, an, aS, kt) {
    var u = S / 2 * U, k = Math.max(0.6, S / 800), z = S / m.S, calme = M.reduit, i, w;
    var amp = calme ? 0 : 0.011 + 0.01 * kt, per = 11 - 2 * kt;
    x.drawImage(m.fond, 0, 0, S, S);
    x.save(); x.translate(S / 2, S / 2);
    if (kt > 0.01) {                             // en transe, une lumière chaude monte du fond
      var lt = x.createRadialGradient(0, 0, 0, 0, 0, u); lt.addColorStop(0, rgba(OR[2], (m.clair ? 0.12 : 0.22) * kt)); lt.addColorStop(1, rgba(OR[1], 0));
      x.fillStyle = lt; x.fillRect(-S / 2, -S / 2, S, S);
    }
    for (i = m.c.length - 1; i >= 0; i--) {    // de l'extérieur vers le cœur ; chaque couronne respire avec un léger retard
      var c = m.c[i], s = 1 + amp * Math.sin(TAU * t / per - i * 0.9);
      var al = calme ? 0.7 : 0.7 + 0.3 * Math.sin(TAU * t / 13 + i * 1.7);
      w = c.cv.width * z * s; x.save(); x.rotate(an[i]);
      x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.drawImage(c.cv, -w / 2, -w / 2, w, w);
      if (c.fl && m.lueur) { x.globalCompositeOperation = 'screen'; x.globalAlpha = m.lueur * al; x.drawImage(c.fl, -w / 2, -w / 2, w, w); }
      x.restore();
    }
    x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
    if (kt > 0.01 && m.spi) {                    // la spirale d'or, puis sa lueur
      x.save(); x.rotate(aS); w = m.spi.width * z;
      x.globalAlpha = 0.62 * kt; x.drawImage(m.spi, -w / 2, -w / 2, w, w);
      x.globalCompositeOperation = 'screen'; x.globalAlpha = 0.45 * kt; x.drawImage(m.spiFl, -w / 2, -w / 2, w, w); x.restore();
      x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
    }
    if (kt > 0.01 && !calme) {                   // anneaux d'or qui s'éloignent très lentement du centre
      for (i = 0; i < 5; i++) {
        var f = (t / 16 + i / 5) % 1;
        x.lineWidth = (1 + 1.6 * f) * k; x.strokeStyle = rgba(m.clair ? OR[1] : OR[2], 0.34 * kt * Math.sin(Math.PI * f));
        x.beginPath(); x.arc(0, 0, (0.06 + 0.94 * Math.pow(f, 1.35)) * u, 0, TAU); x.stroke();
      }
    }
    x.globalCompositeOperation = m.clair ? 'source-over' : 'lighter';
    var sa = sprite0(OR[2]);
    for (i = 0; i < m.e.length; i++) {          // les reflets s'allument et s'éteignent sur plusieurs secondes, comme sur l'or et la nacre
      var e = m.e[i], al2 = calme ? 0.22 : Math.pow(Math.max(0, Math.sin(t * e.w * 0.9 + e.ph)), 3) * (m.clair ? 0.55 : 0.7);
      if (al2 < 0.02) continue;
      var aa = e.a + an[e.c], d = e.r * u, zz = e.z * 4.2 * k;
      x.globalAlpha = al2; x.drawImage(sa, Math.cos(aa) * d - zz, Math.sin(aa) * d - zz, 2 * zz, 2 * zz);
    }
    x.globalAlpha = 1;
    if (!m.clair && !m.crayon) {
      x.globalCompositeOperation = 'screen';
      var pul = calme ? 0.5 : 0.5 + 0.5 * Math.sin(TAU * t / per), rb = (0.05 + 0.014 * pul) * u, b = x.createRadialGradient(0, 0, 0, 0, 0, rb);
      b.addColorStop(0, rgba(mix(OR[2], BLANC, 0.4), 0.5)); b.addColorStop(0.35, rgba(OR[2], 0.2 + 0.1 * pul)); b.addColorStop(1, rgba(OR[2], 0));
      x.fillStyle = b; x.beginPath(); x.arc(0, 0, rb, 0, TAU); x.fill();
    }
    x.restore(); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
  }
  var spr0 = {};
  function sprite0(c) {          // un point de lumière flou, dessiné une seule fois par couleur
    var key = String(c); if (spr0[key]) return spr0[key];
    var cv = toile0(64), x = cv.getContext('2d'), q = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(0.14, rgba(c, 0.85)); q.addColorStop(0.4, rgba(c, 0.18)); q.addColorStop(1, rgba(c, 0));
    x.fillStyle = q; x.fillRect(0, 0, 64, 64);
    return (spr0[key] = cv);
  }


  // ───────────── les couleurs, en ronds coloriés au crayon sur un bout de papier ─────────────
  var nTG = 0;
  function tuileGrain(c, P) {            // le crayon déjà posé sur le grain du papier : le dessin n'a pas à repasser pixel par pixel
    var cle = 'g' + c + '|' + P.dens + '|' + P.k;
    if (TUI[cle]) return TUI[cle];
    if (++nTG > 48) { for (var q in TUI) if (q.charAt(0) === 'g') delete TUI[q]; nTG = 1; }
    var t = tuileCrayon(c, P.dens), cv = toile0(256), x = cv.getContext('2d');
    x.drawImage(t, 0, 0); x.drawImage(t, 128, 0); x.drawImage(t, 0, 128); x.drawImage(t, 128, 128);
    crayonne(cv, P.k, 1);
    return (TUI[cle] = cv);
  }
  function remplit(x, ch, c, P, Z, rt, regle, an, lw) {   // colorier une forme au crayon : deux passages croisés, un bord appuyé
    var a = an + (rt() - 0.5) * 0.3;
    x.save(); x.clip(ch, regle);
    x.fillStyle = motifR(x, tuileGrain(c, P), Z, a, rt); x.fill(ch, regle);
    x.globalAlpha = 0.6; x.fillStyle = motifR(x, tuileGrain(c, P), Z * 1.1, a + 0.5, rt); x.fill(ch, regle);
    if (lw) {
      x.strokeStyle = motifR(x, tuileGrain(fonce(c), P), Z, a + 1.25, rt);
      x.globalAlpha = 0.45; x.lineWidth = lw * 2.4; x.stroke(ch); x.globalAlpha = 0.78; x.lineWidth = lw; x.stroke(ch);
    }
    x.restore();
  }
  function peintRond(cv, c, P) {         // un rond colorié au crayon, sur un bout de papier, cerné d'encre
    var n = cv.width, x = cv.getContext('2d'), u = n * 0.46, rt = alea(hash(String(c)) + n), ch = new Path2D();
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, n, n); x.translate(n / 2, n / 2); x.scale(u, u);
    x.fillStyle = rgba(P.fond, 1); x.beginPath(); x.arc(0, 0, 1.06, 0, TAU); x.fill();
    ch.arc(0, 0, 0.8, 0, TAU);
    remplit(x, ch, c, P, 1 / u, rt, 'nonzero', 0.6, 0);
    x.lineWidth = Math.max(1, n / 42) / u; x.strokeStyle = rgba(P.encre, 0.9 * P.ea); x.stroke(ch);
    x.setTransform(1, 0, 0, 1, 0, 0);
  }
  function peintPastilles() {
    nuB.forEach(function (b) {
      var cv = b.querySelector('canvas'), q = NU[NK.indexOf(b.getAttribute('data-c'))]; if (!cv || !q) return;
      peintRond(cv, q.c, PAP.creme); b.classList.add('md-peint');
    });
  }

  // ───────────── la couleur du prochain trait : visible avant de poser, choisie d'un toucher, gardée si on veut ─────────────
  var pkB = [];
  function nomCoul(k) { var q = NU[NK.indexOf(k)]; return q ? String(q.n) : String(k); }
  function rgbCoul(k) { var q = NU[NK.indexOf(k)]; return q ? q.c : [128, 128, 128]; }
  function prochaineValide() { if (reg.coul.indexOf(reg.prochaine) < 0) reg.prochaine = reg.coul[0]; }
  function construitProchaine() {        // un rond par couleur choisie ; toucher l'un en fait la couleur du prochain trait
    if (!el.pcl) return;
    prochaineValide(); el.pcl.textContent = '';
    pkB = reg.coul.map(function (k) {
      var b = document.createElement('button'), cv = document.createElement('canvas');
      b.type = 'button'; b.className = 'md-pk'; b.setAttribute('role', 'radio'); b.setAttribute('data-c', k);
      b.setAttribute('aria-label', nomCoul(k)); b.title = nomCoul(k);
      cv.width = cv.height = 80; cv.setAttribute('aria-hidden', 'true'); b.appendChild(cv); el.pcl.appendChild(b);
      peintRond(cv, rgbCoul(k), papierDessin());
      return b;
    });
    prochaineUI(false);
  }
  function prochaineUI(dit) {
    prochaineValide();
    pkB.forEach(function (b) { var on = b.getAttribute('data-c') === reg.prochaine; b.setAttribute('aria-checked', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; });
    if (el.pcn) ecrit(el.pcn, nomCoul(reg.prochaine));
    if (el.pcg) peintRond(el.pcg, rgbCoul(reg.prochaine), PAP[reg.papier] || PAP.creme);
    if (el.pclock) el.pclock.setAttribute('aria-pressed', reg.verrou ? 'true' : 'false');
    if (!dit) return;
    if (el.pdire) { el.pdire.textContent = ''; setTimeout(function () { el.pdire.textContent = M.t(reg.verrou ? 'pc_garde' : 'pc_dire', { c: nomCoul(reg.prochaine) }); }, 60); }
    if (el.pcb && !M.reduit) { el.pcb.classList.remove('md-pulse'); void el.pcb.offsetWidth; el.pcb.classList.add('md-pulse'); }
  }
  function choisitProchaine(k) { if (reg.coul.indexOf(k) < 0) return; reg.prochaine = k; garde(); prochaineUI(true); }
  function avance() {                    // après un trait : la couleur suivante parmi les tiennes, sauf si tu gardes la même
    if (reg.verrou || reg.coul.length < 2) return;
    var i = reg.coul.indexOf(reg.prochaine); reg.prochaine = reg.coul[(i + 1) % reg.coul.length]; garde(); prochaineUI(true);
  }
  if (el.pcl) el.pcl.addEventListener('keydown', function (e) {   // les flèches passent d'une couleur à l'autre (boutons radio)
    var i = pkB.indexOf(document.activeElement); if (i < 0) return;
    var k = e.key, j = k === 'ArrowRight' || k === 'ArrowDown' ? i + 1 : k === 'ArrowLeft' || k === 'ArrowUp' ? i - 1 : k === 'Home' ? 0 : k === 'End' ? pkB.length - 1 : null;
    if (j === null) return;
    e.preventDefault(); j = (j + pkB.length) % pkB.length; choisitProchaine(pkB[j].getAttribute('data-c')); pkB[j].focus();
  });

  // ───────────── dessin : chaque trait se répète en symétrie, à l'encre et au crayon de couleur ─────────────
  // Six outils : encre (un trait de plume qui s'affine aux deux bouts), crayon (un trait de crayon de couleur), forme (la
  // boucle tracée, coloriée et cernée d'encre), ruban (une bande cernée d'encre), pétales (une guirlande de feuilles),
  // points (des points qui diminuent par huit). Ce qui est posé cache ce qui est dessous ; le grain du papier reste visible.
  // Toutes les copies d'un trait forment un seul chemin (deux avec l'effet miroir) : un remplissage par opération.
  // Le trait en cours est dessiné par la même fonction que le trait fini : ce qu'on voit en traçant est ce qui reste.
  var traits = [], gardeEfface = null, enCours = null, couche = null, vif = null, vifSale = true, angD = 0, geste = 0, nTr = 0;
  var TAILLES = { encre: [2.4, 4.2, 6.6], crayon: [8, 13, 20], forme: [1.5, 2.2, 3.2], ruban: [9, 14, 21], petales: [12, 17, 24], points: [7, 11, 17] };
  var ADD = !!(window.DOMMatrix && Path2D.prototype.addPath), MATS = {}, REMPLIT = { gomme: 1, remplit: 1, plein: 1 };
  function matrices(s, m) {              // les copies : tournées (d) et, avec l'effet miroir, retournées (m)
    var cle = s + '|' + (m ? 1 : 0); if (MATS[cle]) return MATS[cle];
    var r = { d: [], m: [] };
    for (var j = 0; j < s; j++) { r.d.push(new DOMMatrix().rotate(j * 360 / s)); if (m) r.m.push(new DOMMatrix().rotate(j * 360 / s).scale(1, -1)); }
    return (MATS[cle] = r);
  }
  function adoucit(t) {                  // un trait plus doux : chaque point rapproché de ses voisins, deux fois
    for (var k = 0; k < 2 && t.length >= 4; k++) {
      var q = [t[0]];
      for (var i = 1; i < t.length - 1; i++) q.push([(t[i - 1][0] + 2 * t[i][0] + t[i + 1][0]) / 4, (t[i - 1][1] + 2 * t[i][1] + t[i + 1][1]) / 4]);
      q.push(t[t.length - 1]); t = q;
    }
    return t;
  }
  function longueurs(t) { var L = [0]; for (var i = 1; i < t.length; i++) L.push(L[i - 1] + Math.hypot(t[i][0] - t[i - 1][0], t[i][1] - t[i - 1][1])); return L; }
  function normales(t) {
    var n = t.length, N = [];
    for (var i = 0; i < n; i++) { var a = t[Math.max(0, i - 1)], b = t[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; N.push([-dy / l, dx / l]); }
    return N;
  }
  function marche(t) {                   // le point et la direction à une distance s le long du trait (s toujours croissant)
    var L = longueurs(t), seg = 1;
    var f = function (s) {
      if (t.length < 2) return [t[0][0], t[0][1], Math.atan2(t[0][1], t[0][0])];
      while (seg < L.length - 1 && L[seg] < s) seg++;
      var a = t[seg - 1], b = t[seg], q = Math.max(0, Math.min(1, (s - L[seg - 1]) / Math.max(1e-9, L[seg] - L[seg - 1])));
      return [a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, Math.atan2(b[1] - a[1], b[0] - a[0])];
    };
    f.tot = L[L.length - 1]; return f;
  }
  function plume(t, w, egal) {           // un trait de plume qui s'affine aux deux bouts (ou un ruban de largeur égale)
    var n = t.length, L = longueurs(t), tot = L[n - 1], c = new Path2D(), i;
    if (n < 2 || tot < w * 0.5) { c.arc(t[0][0], t[0][1], w * 0.5, 0, TAU); return c; }
    var N = normales(t), hw = [], rc = [];
    for (i = 0; i < n; i++) {           // le rayon de courbure en chaque point : le bord ne s'y replie jamais sur lui-même
      if (!i || i === n - 1) { rc.push(Infinity); continue; }
      var a1 = Math.atan2(t[i][1] - t[i - 1][1], t[i][0] - t[i - 1][0]), a2 = Math.atan2(t[i + 1][1] - t[i][1], t[i + 1][0] - t[i][0]);
      var da = Math.abs(((a2 - a1 + 3 * Math.PI) % TAU) - Math.PI);
      rc.push(da < 1e-6 ? Infinity : 0.92 * (L[i + 1] - L[i - 1]) / 2 / da);
    }
    for (i = 0; i < n; i++) {
      var h0 = egal ? w / 2 : w * 0.5 * (0.28 + 0.72 * Math.pow(Math.sin(Math.PI * (0.04 + 0.92 * L[i] / tot)), 0.6));
      hw.push(Math.max(w * 0.12, Math.min(h0, rc[Math.max(0, i - 1)], rc[i], rc[Math.min(n - 1, i + 1)])));
    }
    c.moveTo(t[0][0] + N[0][0] * hw[0], t[0][1] + N[0][1] * hw[0]);
    for (i = 1; i < n; i++) c.lineTo(t[i][0] + N[i][0] * hw[i], t[i][1] + N[i][1] * hw[i]);
    var e = n - 1, th = Math.atan2(N[e][1], N[e][0]), th0 = Math.atan2(N[0][1], N[0][0]);
    c.arc(t[e][0], t[e][1], hw[e], th, th - Math.PI, true);
    for (i = n - 1; i >= 0; i--) c.lineTo(t[i][0] - N[i][0] * hw[i], t[i][1] - N[i][1] * hw[i]);
    c.arc(t[0][0], t[0][1], hw[0], th0 + Math.PI, th0, true);
    c.closePath(); return c;
  }
  function boucleFermee(t, w) {          // la boucle tracée, refermée ; un simple toucher donne un petit rond
    var c = new Path2D();
    if (t.length < 3 || longueurs(t)[t.length - 1] < 0.03) { c.arc(t[0][0], t[0][1], Math.max(0.018, w * 3), 0, TAU); return c; }
    boucle(c, t); return c;
  }
  function bz(c, a, b, d) { c.bezierCurveTo(a[0], a[1], b[0], b[1], d[0], d[1]); }
  function feuilleP(c, x0, y0, a, L, w) { // une feuille (le pétale de lotus) posée en (x0, y0), tournée de a, ajoutée au chemin c
    var ca = Math.cos(a), sa = Math.sin(a), P = function (x, y) { return [x0 + x * ca - y * sa, y0 + x * sa + y * ca]; }, k = 0.95;
    c.moveTo(x0, y0);
    bz(c, P(0.02 * L, 0.72 * w), P(0.22 * L, 1.08 * w), P(0.5 * L, w)); bz(c, P(0.74 * L, 0.93 * w), P(0.86 * L, 0.42 * w * k), P(L, 0));
    bz(c, P(0.86 * L, -0.42 * w * k), P(0.74 * L, -0.93 * w), P(0.5 * L, -w)); bz(c, P(0.22 * L, -1.08 * w), P(0.02 * L, -0.72 * w), P(0, 0));
    c.closePath();
  }
  function feuilles(t, d0) {             // une guirlande : une feuille à gauche, une à droite, et une au bout ; un toucher fait une fleur
    var en = marche(t), sp = d0 * 0.62, res = [], j = 0, s;
    if (en.tot < sp * 0.8) {
      var a0 = Math.atan2(t[0][1], t[0][0]);
      for (j = 0; j < 5; j++) res.push({ x: t[0][0], y: t[0][1], a: a0 + j * TAU / 5, j: j });
      res.fleur = true; return res;
    }
    for (s = sp * 0.5; s <= en.tot && j < 300; s += sp, j++) { var q = en(s); res.push({ x: q[0], y: q[1], a: q[2] + (j % 2 ? 0.75 : -0.75), j: j }); }
    var e = en(en.tot); res.push({ x: e[0], y: e[1], a: e[2], j: j });
    return res;
  }
  function pointsLe(t, d0) {             // des points le long du trait, qui diminuent par huit
    var en = marche(t), res = [], s = 0, j = 0, tc = function (q) { return 1 - 0.58 * ((q % 8) / 7); };
    while (s <= en.tot + 1e-9 && j < 400) { var q = en(s), dd = d0 * 1.15 * tc(j); res.push({ x: q[0], y: q[1], d: dd, j: j }); s += (dd + d0 * 1.15 * tc(j + 1)) / 2 * 1.3; j++; }
    return res;
  }
  function geoTrait(tr, mat, d0, q) {    // les opérations d'un trait, dans l'ordre : gommer dessous, colorier, encrer
    var t = adoucit(tr.p), c0 = tr.col, cl = mix(c0, BLANC, 0.26), ch, A, Bp, V, H, tout;
    if (mat === 'encre') return [{ op: 'plein', ch: plume(t, d0, false), c: 'encre' }];
    if (mat === 'crayon') return [{ op: 'raye', ch: chemin(t), c: c0, w: d0 }];
    if (mat === 'forme') { ch = boucleFermee(t, d0); return [{ op: 'gomme', ch: ch }, { op: 'remplit', ch: ch, c: c0, lw: 0.012 }, { op: 'encre', ch: ch, w: d0 }]; }
    if (mat === 'ruban') {
      ch = plume(t, d0, true);
      return [{ op: 'gomme', ch: ch }, { op: 'remplit', ch: ch, c: c0, lw: 0.005 }, { op: 'encre', ch: ch, w: 1.5 * q }, { op: 'encre', ch: chemin(t), w: 0.8 * q, a: 0.55 }];
    }
    A = new Path2D(); Bp = new Path2D(); V = new Path2D(); tout = new Path2D();
    if (mat === 'petales') {
      var fs = feuilles(t, d0), hw = d0 * 0.34;
      fs.forEach(function (f) {
        feuilleP(f.j % 2 ? Bp : A, f.x, f.y, f.a, d0, hw); feuilleP(tout, f.x, f.y, f.a, d0, hw);
        var ca = Math.cos(f.a), sa = Math.sin(f.a); V.moveTo(f.x + ca * d0 * 0.12, f.y + sa * d0 * 0.12); V.lineTo(f.x + ca * d0 * 0.7, f.y + sa * d0 * 0.7);
      });
      var ops = [{ op: 'gomme', ch: tout }];
      if (!fs.fleur) ops.push({ op: 'encre', ch: chemin(t), w: 1.3 * q });
      return ops.concat([{ op: 'remplit', ch: A, c: c0, lw: 0.004 }, { op: 'remplit', ch: Bp, c: cl, lw: 0.004 }, { op: 'encre', ch: tout, w: 1.5 * q }, { op: 'encre', ch: V, w: 0.8 * q, a: 0.8 }]);
    }
    H = new Path2D();
    pointsLe(t, d0).forEach(function (z) {
      var r = z.d / 2, c = Math.floor(z.j / 8) % 2 ? Bp : A;
      c.moveTo(z.x + r, z.y); c.arc(z.x, z.y, r, 0, TAU); tout.moveTo(z.x + r, z.y); tout.arc(z.x, z.y, r, 0, TAU);
      H.moveTo(z.x - r * 0.06, z.y - r * 0.3); H.arc(z.x - r * 0.3, z.y - r * 0.3, r * 0.24, 0, TAU);
    });
    return [{ op: 'gomme', ch: tout }, { op: 'remplit', ch: A, c: c0, lw: 0.003 }, { op: 'remplit', ch: Bp, c: cl, lw: 0.003 }, { op: 'encre', ch: tout, w: 1.2 * q }, { op: 'plein', ch: H, c: BLANCGEL, a: 0.8 }];
  }
  function applique(x, o, ch, P, Z, rt) {
    if (o.op === 'gomme') { x.save(); x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; x.fill(ch); x.restore(); }
    else if (o.op === 'remplit') remplit(x, ch, o.c, P, Z, rt, 'nonzero', 0.6, o.lw);
    else if (o.op === 'raye') {          // un trait de crayon : deux passages
      var a = 0.6 + (rt() - 0.5) * 0.3;
      x.save(); x.lineCap = 'round'; x.lineJoin = 'round';
      x.strokeStyle = motifR(x, tuileGrain(o.c, P), Z, a, rt); x.lineWidth = o.w; x.stroke(ch);
      x.globalAlpha = 0.55; x.strokeStyle = motifR(x, tuileGrain(o.c, P), Z * 1.1, a + 0.5, rt); x.lineWidth = o.w * 0.7; x.stroke(ch);
      x.restore();
    } else if (o.op === 'encre') { x.lineWidth = o.w; x.strokeStyle = rgba(P.encre, (o.a == null ? 1 : o.a) * P.ea); x.stroke(ch); }
    else { x.fillStyle = o.c === 'encre' ? rgba(P.encre, P.ea) : rgba(o.c, o.a == null ? 1 : o.a); x.fill(ch); }
  }
  function peintTrait(x, tr, u, k, P) {  // x est centré ; le trait est en unités du mandala
    var mat = TAILLES[tr.mat] ? tr.mat : 'petales', iw = Math.max(0, C.traits.indexOf(tr.w)), d0 = TAILLES[mat][iw] * k / u, q = k / u;
    if (!tr.geo || tr.geoN !== tr.p.length || tr.geoD !== d0) { tr.geo = geoTrait(tr, mat, d0, q); tr.geoN = tr.p.length; tr.geoD = d0; }
    var Z = Math.max(0.8, 2 * u / U / 1000) / u, base = hash('t' + tr.id), j, mi;
    x.save(); x.scale(u, u); x.lineJoin = 'round'; x.lineCap = 'round';
    tr.geo.forEach(function (o, i) {
      if (ADD) {
        var G = matrices(tr.s, tr.m);
        (REMPLIT[o.op] ? [G.d, G.m] : [G.d.concat(G.m)]).forEach(function (l) {
          if (!l.length) return;
          var t = new Path2D(); l.forEach(function (m) { t.addPath(o.ch, m); });
          applique(x, o, t, P, Z, alea(base + i * 7919));
        });
      } else for (j = 0; j < tr.s; j++) for (mi = 0; mi < (tr.m ? 2 : 1); mi++) {
        x.save(); x.rotate(j * TAU / tr.s); if (mi) x.scale(1, -1); applique(x, o, o.ch, P, Z, alea(base + i * 7919)); x.restore();
      }
    });
    x.restore();
  }
  function papierDessin() { return PAP[reg.papier] || PAP.creme; }
  function rendTrait(x, tr, S2) {
    x.setTransform(1, 0, 0, 1, S2 / 2, S2 / 2); peintTrait(x, tr, S2 / 2 * U, Math.max(0.6, S2 / 800), papierDessin()); x.setTransform(1, 0, 0, 1, 0, 0);
  }
  function refaitCouche() {
    if (!couche) return;
    var x = couche.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, couche.width, couche.height);
    traits.forEach(function (tr) { rendTrait(x, tr, couche.width); });
    vifSale = true;
  }
  function refaitVif() {                 // le dessin et, par-dessus, le trait en cours
    if (!vif) vif = document.createElement('canvas');
    if (vif.width !== S) vif.width = vif.height = S;
    var x = vif.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, S, S);
    if (couche) x.drawImage(couche, 0, 0);
    if (enCours) rendTrait(x, enCours, S);
    vifSale = false;
  }
  function composeDessin(x, S, avecReperes, unique) {
    var u = S / 2 * U, k = Math.max(0.6, S / 800), P = papierDessin();
    x.drawImage(toileDeFond(S, null, reg.papier, unique, [], 'dessin', 0), 0, 0, S, S);
    x.save(); x.translate(S / 2, S / 2); x.rotate(angD);
    if (avecReperes) {                     // les axes de symétrie, au crayon, à peine marqués
      var vide = !traits.length && !enCours;
      x.strokeStyle = rgba(P.guide, vide ? 0.36 : 0.14); x.lineWidth = k; x.setLineDash([2 * k, 7 * k]); x.beginPath(); x.arc(0, 0, u, 0, TAU);
      for (var i = 0; i < reg.sym; i++) { var a = i * TAU / reg.sym; x.moveTo(0, 0); x.lineTo(Math.cos(a) * u, Math.sin(a) * u); }
      x.stroke(); x.setLineDash([]);
    }
    if (enCours) { if (vifSale || !vif) refaitVif(); x.drawImage(vif, -S / 2, -S / 2, S, S); }
    else if (couche) x.drawImage(couche, -S / 2, -S / 2, S, S);
    x.restore();
  }
  function point(e) {
    var b = el.cv.getBoundingClientRect(), x = ((e.clientX - b.left) / b.width * 2 - 1) / U, y = ((e.clientY - b.top) / b.height * 2 - 1) / U;
    var c = Math.cos(-angD), s = Math.sin(-angD); return [x * c - y * s, x * s + y * c];
  }
  el.cv.addEventListener('pointerdown', function (e) {
    if (reg.mode !== 'dessin' || e.button > 0) return;
    e.preventDefault(); try { el.cv.setPointerCapture(e.pointerId); } catch (er) {}
    prochaineValide();
    enCours = { id: ++nTr, p: [point(e)], s: reg.sym, m: reg.miroir, w: reg.trait, k: reg.prochaine, col: rgbCoul(reg.prochaine), mat: reg.mat };
    geste = performance.now() / 1000; vifSale = true;
    el.aide.hidden = true; demande();
  });
  el.cv.addEventListener('pointermove', function (e) {
    if (!enCours) return;
    var lst = (e.getCoalescedEvents && e.getCoalescedEvents()) || []; if (!lst.length) lst = [e];
    for (var i = 0; i < lst.length; i++) {
      var q = point(lst[i]), l = enCours.p[enCours.p.length - 1];
      if (Math.abs(q[0] - l[0]) + Math.abs(q[1] - l[1]) > 0.004) { enCours.p.push(q); vifSale = true; }
    }
    demande();
  });
  function lache() {
    if (!enCours || !couche) { enCours = null; return; }
    var tr = enCours; enCours = null; traits.push(tr); gardeEfface = null;
    rendTrait(couche.getContext('2d'), tr, couche.width); vifSale = true;
    geste = performance.now() / 1000; boutons(); avance(); demande();
  }
  el.cv.addEventListener('pointerup', lache); el.cv.addEventListener('pointercancel', lache);
  function annule() { if (traits.length) traits.pop(); else if (gardeEfface) { traits = gardeEfface; gardeEfface = null; } refaitCouche(); boutons(); demande(); }
  function efface() { if (!traits.length) return; gardeEfface = traits; traits = []; refaitCouche(); boutons(); M.bulle(M.t('efface_ok')); demande(); }
  function boutons() {
    el.annuler.disabled = !traits.length && !gardeEfface; el.effacer.disabled = !traits.length;
    el.aide.hidden = !(reg.mode === 'dessin' && !traits.length && !enCours);
  }

  // ───────────── boucle d'animation ─────────────
  // Au repos et lentement : ~30 images/s. Au-delà de ×1,5, en séance ou en plein écran : 60 images/s (pas d'à-coups).
  // La spirale de la transe ne fait jamais passer plus de deux bras par seconde au même endroit, même à ×10.
  var mand = null, angs = [0, 0, 0, 0], angS = 0, tb = 0, kT = reg.mode === 'transe' ? 1 : 0, raf = 0, last = 0, visible = true, S = 0, ancien = null, fondu0 = 0, tRe = 0, aRefaire = false;
  function image(now) {
    raf = 0;
    var t = now / 1000, dt = last ? Math.min(0.1, t - last) : 0.016;
    if (last && dt < 0.028 && etat !== 'cours' && reg.mode !== 'dessin' && reg.vit <= 1.5 && !ancien && !root.classList.contains('md-fs')) { raf = requestAnimationFrame(image); return; }
    last = t;
    var cible = reg.mode === 'transe' ? 1 : 0;
    kT = M.reduit ? cible : kT + (cible - kT) * (1 - Math.exp(-dt / 1.6));
    if (kT > 0.01 && mand && !mand.spi) spirale(mand, pal());
    if (!M.reduit) {
      var vit = reg.vit, v = TAU / 240 * (1 + 1.3 * kT) * vit;
      for (var i = 0; i < 4; i++) angs[i] += mand ? mand.c[i].v * v * dt : 0;
      angS += TAU / 40 * dt * Math.min(vit, 80 / Math.max(8, mand ? mand.bras : 8));
      tb += dt * Math.sqrt(vit);                // la respiration suit la vitesse, plus doucement
      if (reg.mode === 'dessin' && traits.length && !enCours && t - geste > 1.2) angD += TAU / 150 * dt * vit;
    }
    dessine();
    if (actif()) raf = requestAnimationFrame(image);
  }
  function dessine() {
    if (!S || !mand) return;
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, S, S);
    if (reg.mode === 'dessin') composeDessin(g, S, true); else compose(g, S, tb, mand, angs, angS, kT);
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
      mand = construit(S, reg.graine, reg.fam, pal(), kT > 0.01 || reg.mode === 'transe'); aRefaire = false;
      if (!couche) couche = document.createElement('canvas');
      couche.width = couche.height = S; refaitCouche(); aria(); dessine(); demande();
    };
    if (premier || !mand) refait(); else { dessine(); tRe = setTimeout(refait, 160); }
  }
  function regenere() { if (!S) return; mand = construit(S, reg.graine, reg.fam, pal(), kT > 0.01 || reg.mode === 'transe'); aRefaire = false; aria(); }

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
    calmeFs(); ajusteFs();
  }
  function demarre() {
    M.debloque(); t0 = performance.now(); etatUI('cours'); son(true); M.eveil(true); M.prepare([M.base + 'gongs/bol.mp3']);
    clearInterval(minut); minut = setInterval(tic, 500); tic(); dire(M.t('dire_debut')); demande();
    M.mesure('debut', { mode: reg.mode, son: reg.son, duree: reg.duree, style: reg.fam });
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
    ajusteFs(); calmeFs(); last = 0; demande();
  }
  function ajusteFs() {          // en plein écran, le cercle prend toute la hauteur que les commandes laissent (mesurée, pas devinée)
    if (!root.classList.contains('md-fs')) { root.style.removeProperty('--md-reste'); return; }
    var g = el.scene.parentNode, h = 0, n = 0, cs = getComputedStyle(root);
    Array.prototype.forEach.call(g.children, function (c) {
      if (c === el.scene) return;
      var p = getComputedStyle(c).position, r = c.getBoundingClientRect();
      if (p === 'absolute' || p === 'fixed' || (!r.height && !r.width)) return;
      h += r.height; n++;
    });
    h += n * (parseFloat(getComputedStyle(g).rowGap) || 0) + (parseFloat(cs.paddingTop) || 0) + (parseFloat(cs.paddingBottom) || 0) + 6;
    root.style.setProperty('--md-reste', Math.ceil(h) + 'px');
  }
  window.addEventListener('resize', function () { if (root.classList.contains('md-fs')) ajusteFs(); });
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
  function nomsCouleurs() { return reg.coul.map(function (k) { return String(NU[NK.indexOf(k)].n).toLocaleLowerCase(); }).join(', '); }
  function nomStyle(f) { return String((T.styles || {})[f] || f).toLocaleLowerCase(); }   // dans une phrase : « style étoile »
  function aria() {
    if (!mand) return;
    el.cv.setAttribute('aria-label', reg.mode === 'dessin' ? M.t('aria_d', { n: reg.sym }) : M.t('aria_m', { n: mand.n, p: nomsCouleurs(), f: nomStyle(mand.fam || 'lotus') }));
  }
  function couleurs() { root.style.setProperty('--md-h', (C.palettes[reg.pal].halo || OR[1]).join(',')); }
  function papierUI() { root.setAttribute('data-pap', papierDessin().clair ? 'clair' : 'noir'); }
  function modeUI() {
    root.setAttribute('data-mode', reg.mode); boutons(); aria(); calmeFs();
    if (reg.mode === 'dessin' && !pkB.length) construitProchaine();
    ajusteFs();
    if (etat === 'repos' || etat === 'fin') ecrit(el.i1, (T.consignes || {})[reg.mode] || '');
  }
  function volUI() { el.volb.hidden = reg.son === 'aucun'; el.vol.value = Math.round(reg.vol * 100); el.vol.style.setProperty('--v', Math.round(reg.vol * 100) + '%'); }
  function vitUI() {
    if (!el.vit) return;
    var i = VITS.indexOf(reg.vit); if (i < 0) i = Math.max(0, VITS.indexOf(1));
    el.vit.value = i; el.vit.style.setProperty('--v', (VITS.length > 1 ? i / (VITS.length - 1) * 100 : 0) + '%');
    el.vit.setAttribute('aria-valuetext', (C.vit_dire || [])[i] || String(reg.vit));
    if (el.vitv) ecrit(el.vitv, (C.vit_txt || [])[i] || '×' + reg.vit);
  }
  function ancre() {            // #m=<graine>.<palette>[.<couleurs si ce ne sont pas celles de la palette>]-<style>
    var l = deLaPalette(reg.pal);
    return '#m=' + reg.graine.toString(36) + '.' + reg.pal + (l.join() === reg.coul.join() ? '' : '.' + masqueCoul(reg.coul)) + '-' + reg.fam;
  }
  function lien() { try { history.replaceState(null, '', location.pathname + location.search + ancre()); } catch (e) {} }
  // les couleurs choisies : pastilles pressées ou non, compteur, grisées à 10 ; le mandala se refait juste après
  var tCoul = 0;
  function nuUI(dit) {
    var n = reg.coul.length, plein = n >= MAXC;
    nuB.forEach(function (b) {
      var on = reg.coul.indexOf(b.getAttribute('data-c')) >= 0;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (!on && plein) b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled');
    });
    if (el.cpt) ecrit(el.cpt, n + '/' + MAXC);
    if (dit && el.cdire) { el.cdire.textContent = ''; setTimeout(function () { el.cdire.textContent = M.t(n === 1 ? 'coul_1' : 'coul_n', { n: n }); }, 60); }
  }
  function couleursChangent() {
    nuUI(true); garde(); if (/^#m=/.test(location.hash)) lien(); aria();
    if (pkB.length || reg.mode === 'dessin') construitProchaine();
    clearTimeout(tCoul);
    if (reg.mode === 'dessin') { aRefaire = true; return; }      // le mandala des styles se refera en quittant le dessin
    tCoul = setTimeout(function () { instantane(); regenere(); demande(); }, 140);
  }
  function basculeCouleur(k) {
    var i = reg.coul.indexOf(k);
    if (i >= 0) { if (reg.coul.length <= 1) { M.bulle(M.t('coul_min')); return; } reg.coul = reg.coul.filter(function (q) { return q !== k; }); }
    else { if (reg.coul.length >= MAXC) { M.bulle(M.t('coul_max')); return; } reg.coul = nettoie(reg.coul.concat([k])); }
    couleursChangent();
  }
  function focusCouleur(j) { nuB.forEach(function (b, i) { b.tabIndex = i === j ? 0 : -1; }); if (nuB[j]) nuB[j].focus(); }
  if (el.nu) el.nu.addEventListener('keydown', function (e) {   // les flèches passent d'une couleur à l'autre (une seule étape de tabulation)
    var i = nuB.indexOf(document.activeElement); if (i < 0) return;
    var k = e.key, j = k === 'ArrowRight' || k === 'ArrowDown' ? i + 1 : k === 'ArrowLeft' || k === 'ArrowUp' ? i - 1 : k === 'Home' ? 0 : k === 'End' ? nuB.length - 1 : null;
    if (j === null) return;
    e.preventDefault(); focusCouleur((j + nuB.length) % nuB.length);
  });
  function change(nom, v) {
    if (nom === 'mode') { if (v === reg.mode) return; instantane(); reg.mode = v; if (aRefaire && v !== 'dessin') regenere(); modeUI(); }
    else if (nom === 'pal') { reg.pal = v; reg.coul = deLaPalette(v); couleurs(); couleursChangent(); return; }
    else if (nom === 'duree') { reg.duree = +v; tic(); }
    else if (nom === 'son') { reg.son = v; volUI(); if (etat === 'cours') son(true); }
    else if (nom === 'sym') { reg.sym = +v; aria(); }
    else if (nom === 'trait') reg.trait = v;
    else if (nom === 'mat') reg.mat = v;
    else if (nom === 'style') { reg.style = v; garde(); if (v !== reg.fam) nouveau(); return; }   // un style déjà à l'écran reste tel quel
    else if (nom === 'papier') { reg.papier = v; papierUI(); refaitCouche(); if (pkB.length) construitProchaine(); }
    else return;
    garde(); demande();
  }
  root.addEventListener('change', function (e) {
    var t = e.target;
    if (t === el.miroir) { reg.miroir = t.checked; garde(); return; }
    if (t.name && t.name.indexOf('md-') === 0) change(t.name.slice(3), t.value);
  });
  root.addEventListener('click', function (e) {   // toucher la palette déjà choisie remet toutes ses couleurs
    var t = e.target;
    if (t && t.name === 'md-pal' && t.value === reg.pal && deLaPalette(reg.pal).join() !== reg.coul.join()) { reg.coul = deLaPalette(reg.pal); couleursChangent(); }
  });
  el.vol.addEventListener('input', function () { reg.vol = el.vol.value / 100; el.vol.style.setProperty('--v', el.vol.value + '%'); if (loop) loop.volume(reg.vol * 0.9); garde(); });
  if (el.vit) el.vit.addEventListener('input', function () { reg.vit = VITS[+el.vit.value] || 1; vitUI(); garde(); demande(); });
  function nouveau() {          // une variante neuve du style choisi (au hasard : un autre style) ; dans le même style, un autre papier aussi
    instantane();
    var fam = reg.style === 'hasard' ? autreFam(reg.fam) : reg.style, t0 = fam === reg.fam ? typeDe(reg.graine, fam) : null, s = tire(), essai = 0;
    while (t0 && typeDe(s, fam) === t0 && ++essai < 12) s = tire();
    reg.graine = s; reg.fam = fam; garde(); regenere(); lien(); demande();
    dire(M.t('dire_style', { f: nomStyle(fam) }));
    M.mesure('nouveau', { style: fam });
  }
  function enregistre() {       // une image PNG de 2048 px, créée seulement maintenant, à la demande
    if (reg.mode === 'dessin' && !traits.length) { M.bulle(M.t('rien')); return; }
    var Z = 2048, cv = document.createElement('canvas'); cv.width = cv.height = Z;
    var x = cv.getContext('2d');
    x.fillStyle = '#08070f'; x.fillRect(0, 0, Z, Z);
    if (reg.mode === 'dessin') {
      x.drawImage(toileDeFond(Z, null, reg.papier, true, [], 'dessin', 0), 0, 0); x.save(); x.translate(Z / 2, Z / 2); x.rotate(angD);
      var P = papierDessin(); traits.forEach(function (tr) { peintTrait(x, tr, Z / 2 * U, Z / 800, P); }); x.restore();
    } else compose(x, Z, tb, construit(Z, reg.graine, reg.fam, pal(), kT > 0.01, true), angs, angS, kT);
    var nom = (reg.mode === 'dessin' ? 'kaleidoscope' : 'mandala-' + reg.fam + '-' + reg.graine.toString(36)) + '-meditadream.png';
    cv.toBlob(function (b) {
      if (!b) return;
      var url = URL.createObjectURL(b), a = document.createElement('a'); a.href = url; a.download = nom;
      document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(url); }, 8000);
      M.bulle(M.t('image_ok'));
    }, 'image/png');
    M.mesure('image', { mode: reg.mode, style: reg.fam });
  }
  root.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button'); if (!b || !root.contains(b)) return;
    if (b === el.go) { if (etat === 'cours') pause(); else if (etat === 'pause') reprend(); else demarre(); }
    else if (b === el.stop) arrete();
    else if (b === el.pe) pleinEcran(!root.classList.contains('md-fs'));
    else if (b.classList.contains('md-co')) { nuB.forEach(function (q) { q.tabIndex = q === b ? 0 : -1; }); basculeCouleur(b.getAttribute('data-c')); }
    else if (b.classList.contains('md-pk')) choisitProchaine(b.getAttribute('data-c'));
    else if (b === el.pclock) { reg.verrou = !reg.verrou; garde(); prochaineUI(true); }
    else if (b.classList.contains('md-nouveau')) nouveau();
    else if (b.classList.contains('md-enr')) enregistre();
    else if (b.classList.contains('md-part')) M.partage({ titre: document.title, texte: M.t('partage_m'), url: location.origin + location.pathname + ancre() });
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
  ['mode', 'pal', 'duree', 'son', 'sym', 'trait', 'mat', 'style', 'papier'].forEach(function (n) { coche(n, reg[n]); });
  el.miroir.checked = reg.miroir;
  couleurs(); volUI(); vitUI(); nuUI(false); papierUI(); root.setAttribute('data-mode', reg.mode); etatUI('repos'); boutons();
  if (reg.mode === 'dessin') construitProchaine();
  taille(); demande();
  setTimeout(peintPastilles, 40);        // les pastilles coloriées viennent juste après le premier mandala
})();
