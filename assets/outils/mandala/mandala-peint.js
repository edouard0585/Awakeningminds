/* MeditaDream · outil « mandala animé », dessiné à l'encre fine et colorié aux crayons de couleur.
   11-12-2026 (soir) : le mandala à l'encre et au crayon (le crayon n'accroche que les bosses du papier ; ce qui est devant
   cache ce qui est derrière). Edouard : « parfait ».
   11-12-2026 (nuit), demande d'Edouard : plusieurs styles vraiment différents, et le dessin dans le même style.
   12-12-2026 (deuxième tour) : chaque mode a ses formes et ses palettes, très différentes les unes des autres.
     Méditation, sur papier clair : Lotus, Étoile, Entrelacs, Soleil ; palettes Marine et or, Arc-en-ciel, Jardin, Couchant.
     Transe, sur papier noir avec sa lueur : Spirale, Tourbillon, Ondes, Cristal ; palettes Feu, Aurore boréale, Cosmos, Néon.
     Chaque palette a sa famille de couleurs, son papier, sa lueur. « Au hasard » choisit parmi les formes du mode.
   Le mode Dessin est fait de la même façon (encre, crayon, grain du papier) : neuf outils, dont Motifs (une forme posée en
   symétrie), Couronne (tout un rang d'un toucher) et Colorier (le dessin à l'encre d'un mandala, zone par zone).
   La couleur du dessin ne change jamais seule : elle reste celle qu'on a touchée.
   Vitesse ×0,5 à ×20, toujours 60 images/s ; jamais plus de 3 éclairs par seconde (la spirale ne fait jamais passer
   plus de deux bras par seconde au même endroit).
   Lien #m=<graine>.<palette>[.<couleurs>]-<forme> ; la forme dit le mode ; les anciennes palettes mènent à la plus proche.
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
    annuler: $('.md-annuler'), retablir: $('.md-retablir'), effacer: $('.md-effacer'), miroir: $('#md-miroir'), csym: $('#md-csym'), evo: $('#md-evo'), souf: $('#md-souf'), bindu: $('#md-bindu'), souf2: $('.md-souffle'),
    trk: $('.md-trk'), trkT: $('.md-trk-t'), i2: $('.md-i2'), noir: $('.md-noir'), noirT: $('.md-noir-t'), noirX: $('.md-noir-x'), vit: $('.md-vitr'), vitv: $('.md-vit-v'),
    cpt: $('.md-cpt'), cdire: $('.md-cdire'), nu: $('.md-nu'),
    pcb: $('.md-pc'), pcg: $('.md-pcg'), pcn: $('.md-pcn'), pcl: $('.md-pcl'), pdire: $('.md-pdire'), pk0: $('.md-pk0'), pk0c: $('.md-pk0 canvas')
  };
  var nuB = Array.prototype.slice.call(root.querySelectorAll('.md-co'));
  var g = el.cv.getContext && el.cv.getContext('2d'); if (!g || !C.palettes || !window.Path2D) return;
  var TAU = Math.PI * 2, U = 0.94, titre0 = document.title, VITS = C.vitesses || [1];
  var NU = C.nuancier || [], NK = NU.map(function (q) { return q.k; }), MAXC = C.max_couleurs || 10;
  var FAMS = C.familles || { meditatif: ['lotus', 'etoile', 'entrelacs', 'soleil'], transe: ['spirale', 'tourbillon', 'ondes', 'cristal'] };
  var PM = C.pal_modes || {}, ANC = C.anciennes || {}, CD = C.coul_defaut || {};
  var OUTILS = C.outils || ['encre', 'crayon', 'forme', 'ruban', 'petales', 'points'], PAPS = C.papiers || ['creme', 'blanc', 'noir'];
  var MOTIFS = C.motifs || ['lotus'], COURS = C.couronnes || ['perles'], GABS = C.gabarits || ['lotus'];   // 2c : la liste des dessins à colorier (avant : les formes des deux modes)

  // ───────────── réglages (gardés dans ce navigateur) ─────────────
  // Chaque mode garde sa palette et ses couleurs ; méditation et transe gardent aussi leur forme et leur graine.
  var R0 = M.lit('mandala', {}) || {};
  var EVO0 = M.lit('mandala_evo', null);   // 2f : la métamorphose a sa clé à elle : un ancien « éteint » (2a bis à 2e) ne compte plus
  function parmi(v, l, d) { return l.indexOf(v) >= 0 ? v : d; }
  function nettoie(l) {          // des couleurs connues, sans doublon, dans l'ordre du nuancier, 10 au plus
    var vu = {}; (Array.isArray(l) ? l : []).forEach(function (k) { vu[k] = 1; });
    return NK.filter(function (k) { return vu[k]; }).slice(0, MAXC);
  }
  function deLaPalette(k) { return nettoie(C.palettes[k].coul); }
  var D0 = C.defaut || {}, DP = D0.pals || {};
  function palDe(md, k) { k = ANC[k] || k; return (PM[md] || []).indexOf(k) >= 0 ? k : DP[md]; }   // une ancienne palette mène à la plus proche
  function mt(md) { return md === 'transe' ? 'transe' : 'meditatif'; }
  var FAMA = C.fam_anciennes || {};                // un style retiré (le Soleil, 12-12) : son remplaçant
  function famDe(f) { return FAMA[f] || f; }
  var reg = {
    mode: parmi(R0.mode, C.modes, D0.mode),
    duree: parmi(+R0.duree, C.durees, D0.duree), son: parmi(R0.son, C.sons, D0.son),
    vol: typeof R0.vol === 'number' ? Math.max(0, Math.min(1, R0.vol)) : 0.7,
    sym: parmi(+R0.sym, C.syms, D0.sym), miroir: R0.miroir !== false, trait: parmi(R0.trait, C.traits, D0.trait),
    vit: parmi(+R0.vit, VITS, 1), mat: parmi(R0.mat, OUTILS, D0.mat), papier: parmi(R0.papier, PAPS, D0.papier),
    motif: parmi(R0.motif, MOTIFS, D0.motif), couronne: parmi(R0.couronne, COURS, D0.couronne), gab: parmi(R0.gab, GABS, D0.gab),
    csym: R0.csym !== false, pk: typeof R0.pk === 'string' ? R0.pk : '', m: {},
    tech: parmi(R0.tech, C.techniques || ['crayon'], D0.tech || 'crayon'),  // crayon, pastel ou peinture : gardée d'une visite à l'autre
    evol: EVO0 === null ? !M.reduit : EVO0 === true,   // 2f : la métamorphose est là d'office (sauf mouvement réduit : image fixe)
    souffle: R0.souffle === true, bindu: R0.bindu === true   // les aides (2a ter) : respirer avec le mandala, le point au centre
  };
  TECH = reg.tech;
  ['meditatif', 'transe', 'dessin'].forEach(function (md) {
    var q = (R0.m && R0.m[md]) || {}, o = { pal: palDe(md, q.pal) };
    if (!R0.m && R0.pal) o.pal = palDe(md, R0.pal);                        // la version d'avant : une seule palette pour tout
    o.coul = R0.m ? nettoie(q.coul) : R0.pal && o.pal === (ANC[R0.pal] || R0.pal) ? nettoie(R0.coul) : [];   // et ses couleurs
    if (!o.coul.length) o.coul = CD[md] && CD[md].length ? nettoie(CD[md]) : deLaPalette(o.pal);   // première visite
    if (md !== 'dessin') {
      o.style = parmi(famDe(q.style), FAMS[md].concat(['hasard']), parmi(D0.style, FAMS[md], 'hasard'));
      o.fam = parmi(famDe(q.fam), FAMS[md], FAMS[md][0]); o.graine = 0;
    }
    reg.m[md] = o;
  });
  function cur() { return reg.m[reg.mode]; }               // la palette et les couleurs du mode en cours
  function masqueCoul(l) { var m = 0; l.forEach(function (k) { m += Math.pow(2, NK.indexOf(k)); }); return m.toString(36); }
  function demasque(s) { var m = parseInt(s, 36) || 0, l = []; for (var i = 0; i < NK.length && m > 0; i++) { if (m % 2) l.push(NK[i]); m = Math.floor(m / 2); } return nettoie(l); }
  function tire() {             // un nombre au hasard sur 32 bits
    var a = new Uint32Array(1);
    if (window.crypto && crypto.getRandomValues) crypto.getRandomValues(a); else a[0] = Math.floor(Math.random() * 4294967296);
    return a[0] >>> 0;
  }
  function autreFam(md, sauf) { var l = FAMS[md].filter(function (f) { return f !== sauf; }); return l[tire() % l.length]; }
  var h0 = (location.hash || '').match(/^#m=([0-9a-z]{1,8})(?:\.([a-z]+))?(?:\.([0-9a-z]{1,12}))?(?:-([a-z]+))?(?:~([0-9]{1,2}))?$/), ROT0 = null;
  ['meditatif', 'transe'].forEach(function (md) {          // chaque visite : une variante neuve de la forme choisie (au hasard : une autre forme du mode)
    var o = reg.m[md]; o.graine = tire(); o.fam = o.style === 'hasard' ? autreFam(md, o.fam) : o.style;
  });
  var LIEN = null;               // 2d : ce qu'un lien partagé a posé (mode, style, palette, couleurs) n'est pas une préférence du visiteur
  if (h0) {                      // un lien partagé : exactement le même mandala ; sa palette (sinon sa forme) dit le mode
    var fam0 = famDe(h0[4] || 'lotus'), pk0 = h0[2] ? ANC[h0[2]] || h0[2] : '';
    var aT = function (l, v) { return (l || []).indexOf(v) >= 0; };        // à la transe seule (palette, sinon forme)
    var md0 = (aT(PM.transe, pk0) && !aT(PM.meditatif, pk0)) || (!aT(PM.meditatif, pk0) && !aT(FAMS.meditatif, fam0) && aT(FAMS.transe, fam0)) ? 'transe' : 'meditatif', o0 = reg.m[md0];
    LIEN = { md: md0, mode: true, style: true, fam: true, pal: true, coul: true,
             p: { mode: reg.mode, style: o0.style, fam: o0.fam, pal: o0.pal, coul: o0.coul.slice() } };   // ce qu'il avait choisi avant
    o0.graine = parseInt(h0[1], 36) >>> 0; o0.fam = parmi(fam0, FAMS[md0], FAMS[md0][0]);
    if (h0[2]) { o0.pal = palDe(md0, h0[2]); o0.coul = deLaPalette(o0.pal); }
    var hc = h0[3] ? demasque(h0[3]) : []; if (hc.length) o0.coul = hc;
    if (h0[5]) ROT0 = { md: md0, r: +h0[5] };          // les couleurs déplacées par la métamorphose (« ~2 ») : le même dessin, exactement
    o0.style = o0.fam;           // 2d : le style coché est celui du mandala affiché ; « Nouveau mandala » le suit
    reg.mode = md0;
  }
  function garde() {             // 2d : tant que le visiteur n'y touche pas, le mode, le style et la palette du lien ne sont pas gardés :
    var r = reg, k, o, o2;       // à leur place, ceux qu'il avait avant d'ouvrir le lien
    if (LIEN) {
      r = {}; for (k in reg) r[k] = reg[k];
      r.m = {}; for (k in reg.m) r.m[k] = reg.m[k];
      o = reg.m[LIEN.md]; o2 = {}; for (k in o) o2[k] = o[k];
      ['style', 'fam', 'pal', 'coul'].forEach(function (c) { if (LIEN[c]) o2[c] = LIEN.p[c]; });
      if (LIEN.mode) r.mode = LIEN.p.mode;
      r.m[LIEN.md] = o2;
    }
    M.garde('mandala', r);
  }
  function choisi(c, md) {       // 2d : le visiteur a touché lui-même à ce réglage : il redevient sa préférence
    if (!LIEN || (md && md !== LIEN.md)) return;
    if (c === 'mode') LIEN.mode = false;
    else if (c === 'style') LIEN.style = LIEN.fam = false;
    else LIEN.pal = LIEN.coul = false;   // la palette et ses couleurs vont ensemble
  }

  // ───────────── outils ─────────────
  function alea(s) {
    return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
  }
  function hash(t) { var h = 2166136261; t = String(t); for (var i = 0; i < t.length; i++) { h ^= t.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function rgba(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a < 0 ? 0 : a > 1 ? 1 : a).toFixed(3) + ')'; }
  function mix(a, b, t) { return [Math.round(a[0] + (b[0] - a[0]) * t), Math.round(a[1] + (b[1] - a[1]) * t), Math.round(a[2] + (b[2] - a[2]) * t)]; }
  var TOILES = null;                     // les toiles du mandala en préparation, pour les rendre s'il est abandonné
  function toile0(n) { var cv = document.createElement('canvas'); cv.width = cv.height = n; if (TOILES) TOILES.push(cv); return cv; }
  var NOIR = [0, 0, 0], BLANC = [255, 255, 255], OR = [[120, 80, 24], [212, 164, 74], [255, 234, 168]];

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
  var PALS = {};
  function pal(md) {             // la palette d'un mode (méditation ou transe) : son papier s'il en a un, sa lueur, et les couleurs choisies
    md = mt(md || reg.mode);
    var o = reg.m[md], cle = md + '.' + o.pal + '.' + o.coul.join('.');
    if (!PALS[cle]) {
      var b = C.palettes[o.pal];
      PALS[cle] = prepare({ cle: cle, k: o.pal, encre: b.papier ? b.papier.encre : b.encre, halo: b.halo, lueur: b.lueur || OR, papier: b.papier ? 'pal-' + o.pal : null,
                            teintes: o.coul.map(function (k) { return NU[NK.indexOf(k)].c; }) });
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
  var RELU = { willReadFrequently: true };   // ces toiles restent en mémoire simple : relire leurs pixels ne fait plus attendre la carte graphique
  function tuile(cle, n, f) { if (TUI[cle]) return TUI[cle]; var cv = toile0(n), x = cv.getContext('2d', RELU); f(x, n, alea(hash(cle))); return (TUI[cle] = cv); }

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
    return tuile(cle, 128, function (x, n) {   // la couleur prend la forme des traits : même résultat que de les dessiner dans cette couleur
      x.drawImage(traitsCrayon(dens, hash(cle) % 4), 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = rgba(c, 1); x.fillRect(0, 0, n, n); x.globalCompositeOperation = 'source-over';
    });
  }
  function traitsCrayon(dens, v) {        // les traits eux-mêmes, en blanc, dessinés une seule fois : quatre variantes par pression
    var c = BLANC;
    return tuile('mc' + dens + '|' + v, 128, function (x, n, r) {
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
    var cs = Math.ceil(2 * rmax * u + 34 * k), a = toile0(cs), b = toile0(cs), t = a.getContext('2d', RELU), c = b.getContext('2d', RELU);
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
    var pz = zTech();
    x.fillStyle = motifR(x, tuileC(o.c, d), Z * pz, ang, rt); x.fill(ch, regle);
    if (TECH !== 'peinture') { x.globalAlpha = 0.6; x.fillStyle = motifR(x, tuileC(o.c, d), Z * 1.1, ang + 0.5, rt); x.fill(ch, regle); x.globalAlpha = 1; }
    if (o.c2) {
      var cx = o.vers === 'pointe' ? o.b : o.a, L0 = Math.max(0.004, Math.abs(o.b - o.a));
      x.fillStyle = motifR(x, tuileC(o.c2, d), Z * 0.96 * pz, angDeg(ang), rt);
      [[0.36, 0.6], [0.52, 0.42], [0.7, 0.26]].forEach(function (q) { x.globalAlpha = q[1]; x.beginPath(); x.arc(cx, 0, L0 * q[0], 0, TAU); x.fill(); });
      x.globalAlpha = 1;
    }
    if (o.lw !== 0) {
      var lw = o.lw || 0.016;
      x.strokeStyle = motifR(x, tuileC(fonce(o.c), d), Z, ang + 1.25, rt);
      x.globalAlpha = 0.45; x.lineWidth = lw * 2.4; x.stroke(ch);
      x.globalAlpha = 0.78; x.lineWidth = lw; x.stroke(ch);
      x.globalAlpha = 1;
    }
    if (o.lum && TECH === 'peinture') toucheClaire(x, o.lum[0], o.lum[1], o.lum[2], o.c, ang, rt);
    else if (o.lum) {
      var q = o.lum, gr = x.createRadialGradient(q[0], q[1], 0, q[0], q[1], q[2]);
      if (eclaircit()) {                  // sur papier clair : moins appuyer, le papier se montre (la peinture, elle, pose une touche plus claire)
        gr.addColorStop(0, 'rgba(0,0,0,.5)'); gr.addColorStop(0.55, 'rgba(0,0,0,.24)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
        x.globalCompositeOperation = 'destination-out';
      } else {                            // sur papier noir : la couleur éclaircie au crayon blanc
        var cl = mix(o.c, BLANC, 0.5); gr.addColorStop(0, rgba(cl, 0.6)); gr.addColorStop(0.55, rgba(cl, 0.28)); gr.addColorStop(1, rgba(cl, 0));
      }
      x.fillStyle = gr; x.fillRect(q[0] - q[2], q[1] - q[2], 2 * q[2], 2 * q[2]);
      x.globalCompositeOperation = 'source-over';
    }
    x.restore();
    if (TECH === 'peinture') { if (!o.clip) bordPeint(x, ch, o.c, ang, rt, o.deborde === 0 ? 0.6 : 1); }
    else if (o.deborde !== 0) {               // un peu de couleur qui dépasse le trait, comme quand on colorie vite
      x.save(); x.globalAlpha = 0.5; x.strokeStyle = motifR(x, tuileC(o.c, d), Z, ang, rt); x.lineWidth = 3.4 * CR.px; x.stroke(ch); x.restore();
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

  function* construitLotus(S, graine, p, avecSpirale, unique) {
    var r = alea(graine), type = TYPES[Math.floor(r() * TYPES.length)], u = S / 2 * U, k = Math.max(0.6, S / 800), gs = Math.max(0.8, S / 1000);
    var pick = function (a) { return a[Math.floor(r() * a.length)]; };
    B = { p: p, u: u, k: k, px: 1 / u, r: r, gr: Math.max(1, S / 560), eclats: [], ci: 0 }; yield;
    CR = { P: PAP[type], z: gs / u, px: gs / u, rt: alea(graine * 7 + 3) }; yield;
    var dec = Math.floor(r() * p.teintes.length), s0 = r(), N = pick([8, 10, 12, 12, 16]), i, j;
    var arc = r() < 0.55;                // les couleurs : en arc-en-ciel tout autour, ou alternées
    var Tn = function (i) { return teinte(p, i + dec); }, Sw = function (f) { return degrade(p, f + s0); };
    var Cc = function (i, n, dd) { return arc ? Sw(i / n + (dd || 0)) : Tn(i + Math.round((dd || 0) * 7)); };
    var Ls = [deuxCouches(0.27, u, k), deuxCouches(0.5, u, k), deuxCouches(0.78, u, k), deuxCouches(1.02, u, k)];
    var L, a0, ch, cc;
    var blancGel = [255, 252, 244], sombre = CR.P.clair ? [34, 28, 38] : [10, 8, 12];

    // ── le cœur : une fleur à deux rangs de pétales, un bouton au centre ──
    L = Ls[0]; yield;
    var nR = N <= 10 ? N : N / 2, wR = largeur(0.11, nR, 1.1);
    for (i = 0; i < nR; i++) { tourne(L, (i + 0.5) * TAU / nR, function () {
      ch = pLotus(0.05, 0.212, wR * 0.8, 0.9); colorie(L, ch, { c: Cc(i, nR, 0.5), a: 0.05, b: 0.212, lw: 0.012, ang: 0.5 }); encre(L, ch, 1.9);
    }); yield; } yield;
    for (i = 0; i < nR; i++) { tourne(L, i * TAU / nR, function () {
      ch = pRond(0.045, 0.165, wR); cc = Cc(i, nR);
      colorie(L, ch, { c: cc, c2: Cc(i + 1, nR, 0.25), a: 0.045, b: 0.165, vers: 'base', lw: 0.013, ang: 0.6, cache: 2, lum: [0.118, -wR * 0.28, wR * 0.5] });
      encre(L, ch, 2.1); encre(L, pRond(0.062, 0.14, wR * 0.5), 1.1);
      gel(L, 0.15, 0, 0.0055, blancGel, 0.9);
    }); yield; } yield;
    ch = cercleP(0.056); yield; colorie(L, ch, { c: Tn(2), c2: Tn(5), a: 0, b: 0.056, vers: 'base', lw: 0.01, ang: 0.3, cache: 2, lum: [-0.015, -0.018, 0.03] }); yield; encre(L, ch, 2.2); yield;
    ch = cercleP(0.026); yield; colorie(L, ch, { c: Tn(4), lw: 0.007, ang: 1.2, cache: 1 }); yield; encre(L, ch, 1.6); yield;
    gel(L, -0.008, -0.009, 0.0065, blancGel, 0.92); yield;
    for (i = 0; i < 2 * nR; i++) { a0 = (i + 0.5) * TAU / (2 * nR); L.t.save(); L.t.rotate(a0); gel(L, 0.205, 0, 0.0075, Cc(i, 2 * nR, 0.3), 0.95); L.t.restore();  yield; } yield;
    ch = anneauP(0.228, 0.243); yield; colorie(L, ch, { c: Tn(6), lw: 0, ang: 0.2, regle: 'evenodd', deborde: 0, cache: 1 }); yield;
    encre(L, cercleP(0.228), 1.6); yield; encre(L, cercleP(0.243), 1.1); yield;

    // ── la deuxième couronne : gouttes et cœurs, ou éventails ──
    L = Ls[1]; yield;
    var styleB = r() < 0.5 ? 'gouttes' : 'eventails', n1 = 2 * N > 20 ? N : 2 * N;
    if (styleB === 'gouttes') {
      var wg = largeur(0.36, n1, 0.62);
      for (i = 0; i < n1; i++) { tourne(L, i * TAU / n1, function () {
        ch = pGoutte(0.265, 0.445, wg); cc = Cc(i, n1, 0.1);
        colorie(L, ch, { c: cc, c2: Cc(i + 3, n1, 0.45), a: 0.265, b: 0.445, vers: 'pointe', lw: 0.012, ang: 0.8, lum: [0.3, -wg * 0.3, wg * 0.75] });
        encre(L, ch, 2); encre(L, pGoutte(0.29, 0.415, wg * 0.55), 1);
        gel(L, 0.3, -wg * 0.25, 0.0045, blancGel, 0.92);
      }); yield; }
      for (i = 0; i < n1; i++) { tourne(L, (i + 0.5) * TAU / n1, function () {
        ch = pCoeur(0.405, 0.022); colorie(L, ch, { c: Cc(i, n1, 0.6), lw: 0.006, ang: 0.4 }); encre(L, ch, 1.4);
        gel(L, 0.355, 0, 0.0055, Cc(i, n1, 0.85), 0.95);
      }); yield; }
    } else {
      var we = largeur(0.4, n1, 0.98);
      for (i = 0; i < n1; i++) { tourne(L, i * TAU / n1, function () {
        ch = pRond(0.255, 0.455, we); cc = Cc(i, n1, 0.15);
        var dedans = pRond(0.255, 0.415, we * 0.8), bande = new Path2D(); bande.addPath(ch); bande.addPath(dedans);
        colorie(L, dedans, { c: mix(cc, BLANC, 0.2), a: 0.255, b: 0.415, lw: 0.008, ang: 0.6, deborde: 0 });
        colorie(L, bande, { c: cc, c2: Cc(i + 2, n1, 0.5), a: 0.255, b: 0.455, vers: 'pointe', lw: 0.008, ang: 1.1, regle: 'evenodd' });
        encre(L, ch, 2); encre(L, dedans, 1.2);
        L.t.save(); L.t.clip(pRond(0.255, 0.41, we * 0.78));
        for (j = 0; j < 9; j++) { var aj = (j / 8 - 0.5) * 1.9; trait(L, 0.262, 0, 0.262 + 0.2 * Math.cos(aj), 0.2 * Math.sin(aj), 0.8, 0.85); }
        L.t.restore();
        gel(L, 0.435, 0, 0.0055, blancGel, 0.9);
      }); yield; }
    } yield;
    // la bande sombre semée de points de couleur
    ch = anneauP(0.462, 0.497); yield;
    colorie(L, ch, { c: sombre, lw: 0, ang: 0.3, regle: 'evenodd', deborde: 0 }); yield;
    colorie(L, ch, { c: sombre, lw: 0, ang: 1.6, regle: 'evenodd', deborde: 0 }); yield;
    encre(L, cercleP(0.462), 1.6); yield; encre(L, cercleP(0.497), 1.6); yield;
    var nd = Math.round(TAU * 0.48 / 0.03);
    for (i = 0; i < nd; i++) { a0 = i * TAU / nd; L.t.save(); L.t.rotate(a0); gel(L, 0.4795, 0, 0.0088, Sw(i / nd), 0.97); gel(L, 0.4795 - 0.0025, -0.0025, 0.0024, blancGel, 0.8); L.t.restore();  yield; } yield;

    // ── la troisième couronne : grands pétales ornés, et derrière eux des triangles à bandes ou d'autres pétales ──
    L = Ls[2]; yield;
    var wP = largeur(0.64, N, 0.88), derriere = r() < 0.5 ? 'triangles' : 'petales';
    for (i = 0; i < N; i++) { tourne(L, (i + 0.5) * TAU / N, function () {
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
    }); yield; } yield;
    for (i = 0; i < N; i++) { tourne(L, i * TAU / N, function () {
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
    }); yield; } yield;

    // ── la couronne du bord : bande de points, pétales, spirales, points au bout ──
    L = Ls[3]; yield;
    var n3 = N * 3, wD = largeur(0.9, n3, 0.92);
    ch = anneauP(0.79, 0.83); yield; colorie(L, ch, { c: Tn(7), c2: Tn(1), a: 0.79, b: 0.83, lw: 0, ang: 0.4, regle: 'evenodd', deborde: 0 }); yield;
    var n4 = Math.round(TAU * 0.81 / 0.026);
    for (i = 0; i < n4; i++) {
      a0 = (i + 0.5) * TAU / n4; ch = cercleP(0.0085);
      L.t.save(); L.c.save(); L.t.rotate(a0); L.c.rotate(a0); L.t.translate(0.81, 0); L.c.translate(0.81, 0);
      colorie(L, ch, { c: Sw(i / n4 + 0.5), lw: 0.003, ang: 0.6, deborde: 0, cache: 1 }); encre(L, ch, 1.1);
      L.t.restore(); L.c.restore();
     yield; } yield;
    encre(L, cercleP(0.79), 1.8); yield; encre(L, cercleP(0.83), 1.8); yield;
    for (i = 0; i < n3; i++) { tourne(L, (i + 0.5) * TAU / n3, function () {
      ch = pLotus(0.845, 0.965, wD, 0.85); cc = Cc(i, n3, 0.05);
      colorie(L, ch, { c: cc, c2: Cc(i + 1, n3, 0.4), a: 0.845, b: 0.965, vers: 'pointe', lw: 0.009, ang: 0.7, lum: [0.885, -wD * 0.3, wD * 0.7] });
      encre(L, ch, 1.9); trait(L, 0.86, 0, 0.93, 0, 0.8, 0.85);
      gel(L, 0.988, 0, 0.0062, Cc(i, n3, 0.5), 0.97); gel(L, 0.9865, -0.0018, 0.0018, blancGel, 0.85);
    }); yield; } yield;
    for (i = 0; i < n3; i++) { tourne(L, i * TAU / n3, function () {
      encre(L, spiraleP(0.858, 0, 0.012, 1.6, i % 2 ? 1 : -1), 1);
      if (CR.P.clair) gel(L, 0.94, 0, 0.0042, CR.P.encre, 0.9); else gel(L, 0.94, 0, 0.0042, blancGel, 0.85);
    }); yield; } yield;

    yield 3;                             // les traits finissent de se poser avant que l'on relise les pixels
    for (i = 0; i < 4; i++) { yield* finitEtapes(Ls[i], gs); yield; }
    var res = {
      S: S, n: N, fam: 'lotus', type: type, e: [], spi: null, bras: N, clair: CR.P.clair, lueur: 0, crayon: true,
      c: Ls.map(function (q, i) { return { cv: q.cv, v: [0.55, -0.8, 0.62, -0.42][i] }; }), fond: toileDeFond(S, p, type, unique)
    };
    B = null; yield; CR = null; yield;
    if (avecSpirale) spirale(res, p); yield;
    return res;
  }
  function finitCrayon(L, gs) { var g = finitEtapes(L, gs); while (!g.next().done); }
  function* finitEtapes(L, gs) {         // le grain du papier dans le crayon (et un peu dans l'encre), puis le coloriage glissé sous l'encre
    finitCouleur(L.co, gs); yield;        // selon la technique : crayon, pastel ou peinture
    crayonne(L.cv, 1.7, gs); yield;
    var a = toile0(L.cv.width), x = a.getContext('2d'); x.drawImage(L.co, 0, 0); x.drawImage(L.cv, 0, 0);
    L.co.width = L.co.height = L.cv.width = L.cv.height = 1; L.cv = a;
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

  // ───────────── les formes de la méditation : lotus (ci-dessus), étoile, entrelacs, soleil ─────────────
  // Chacune a ses propres formes, toutes dessinées à l'encre et coloriées au crayon comme le lotus. Chaque graine tire le
  // nombre de branches, la variante de chaque couronne et la façon de poser les couleurs ; le papier est celui de la palette.
  var B = null;                          // (le lotus le pose puis le retire ; il ne sert plus ailleurs)
  var TYPES = PAPIERS, BLANCGEL = [255, 252, 244];
  Object.keys(C.palettes).forEach(function (k) {   // le papier d'une palette qui a le sien (transe : noir teinté à sa couleur)
    if (!C.palettes[k].papier) return;
    var q = C.palettes[k].papier, b = PAP[q.base] || PAP.creme, o = {};
    for (var a in b) o[a] = b[a];
    if (q.fond) o.fond = q.fond; if (q.encre) o.encre = q.encre; if (q.guide) o.guide = q.guide;
    PAP['pal-' + k] = o;
  });
  function rngFam(graine, fam) { return alea(fam === 'lotus' ? graine : (graine ^ hash(fam)) >>> 0); }
  function typeDe(graine, fam) { return TYPES[Math.floor(rngFam(graine, fam)() * TYPES.length)]; }   // le papier qu'aura ce mandala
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
  function* termine4(S, q, Ls, N, p, avecSpirale, unique, fam, guides) {
    yield 3;                             // les traits finissent de se poser avant que l'on relise les pixels
    for (var i = 0; i < 4; i++) { yield* finitEtapes(Ls[i], q.gs); yield; }
    var res = {
      S: S, n: N, fam: fam, type: q.type, e: [], spi: null, bras: N, clair: CR.P.clair, lueur: 0, crayon: true,
      c: Ls.map(function (L, i) { return { cv: L.cv, v: [0.55, -0.8, 0.62, -0.42][i] }; }), fond: toileDeFond(S, p, q.type, unique, guides, fam)
    };
    CR = null;
    if (avecSpirale) { yield; spirale(res, p); }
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
  function* construitEtoile(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'etoile'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 12, 12, 16]), n0 = pick([6, 8, 8, 12]), v1 = pick(['losanges', 'triangles']), cadre = pick(['palais', 'palais', 'etoile8', 'aucun']);
    var libre = cadre === 'aucun', L2 = libre ? 0.765 : 0.618, Ls = quatre(q.u, q.k, L2 + 0.03), L, i, ch, sombre = sombreDe();
    var dm = Math.PI / n0;

    // ── le cœur : une étoile à facettes devant une autre, un polygone, le point central ──
    L = Ls[0]; yield;
    for (i = 0; i < n0; i++) { tourne(L, (i + 0.5) * TAU / n0, function () {
      facettes(L, 0.05, 0.1, dm * 0.62, 0.178, Cc(i, n0, 0.5), ombreDe(Cc(i + 3, n0, 0.75)), 1.6);
    }); yield; } yield;
    for (i = 0; i < n0; i++) { tourne(L, i * TAU / n0, function () {
      facettes(L, 0.04, 0.105, dm * 0.6, 0.245, Cc(i, n0), ombreDe(Cc(i, n0)), 2, true);
      gel(L, 0.253, 0, 0.0058, Cc(i, n0, 0.5), 0.96);
    }); yield; } yield;
    ch = polyReg(n0, 0.07, dm); yield; colorie(L, ch, { c: Tn(2), c2: Tn(5), a: 0, b: 0.07, vers: 'base', lw: 0.008, ang: 0.3, cache: 2 }); yield; encre(L, ch, 2); yield;
    ch = cercleP(0.044); yield; colorie(L, ch, { c: Tn(4), lw: 0.006, ang: 1.1, cache: 2, lum: [-0.012, -0.014, 0.026] }); yield; encre(L, ch, 1.7); yield;
    encre(L, polyReg(3, 0.034, -Math.PI / 2), 1); yield; encre(L, polyReg(3, 0.034, Math.PI / 2), 1); yield;
    gel(L, 0, 0, 0.0085, Tn(1), 0.97); yield; gel(L, -0.0025, -0.0025, 0.0026, BLANCGEL, 0.85); yield;

    // ── deuxième couronne : losanges à quatre facettes, ou triangles gigognes ──
    L = Ls[1]; yield;
    if (v1 === 'losanges') {
      var hw = largeur(0.385, N, 0.95);
      for (i = 0; i < N; i++) { tourne(L, i * TAU / N, function () {
        var c = Cc(i, N, 0.2), cs = ombreDe(c), tout = pPoly([[0.285, 0], [0.385, hw], [0.49, 0], [0.385, -hw]]);
        colorie(L, pPoly([[0.285, 0], [0.385, hw], [0.385, 0]]), { c: c, lw: 0.006, ang: 0.3, deborde: 0, lum: [0.35, hw * 0.35, 0.05] });
        colorie(L, pPoly([[0.385, 0], [0.385, hw], [0.49, 0]]), { c: cs, lw: 0.006, ang: 1.2, deborde: 0 });
        colorie(L, pPoly([[0.385, 0], [0.49, 0], [0.385, -hw]]), { c: c, lw: 0.006, ang: 0.9, deborde: 0, lum: [0.42, -hw * 0.3, 0.045] });
        colorie(L, pPoly([[0.285, 0], [0.385, 0], [0.385, -hw]]), { c: cs, lw: 0.006, ang: 1.6, deborde: 0 });
        encre(L, tout, 2); trait(L, 0.285, 0, 0.49, 0, 1, 0.9); trait(L, 0.385, -hw, 0.385, hw, 1, 0.9);
        gel(L, 0.385, 0, 0.0075, Cc(i, N, 0.6), 0.97); gel(L, 0.3825, -0.0025, 0.0023, BLANCGEL, 0.85);
      }); yield; }
      for (i = 0; i < N; i++) { tourne(L, (i + 0.5) * TAU / N, function () {
        facettes(L, 0.415, 0.452, Math.PI / N * 0.42, 0.495, Cc(i + 1, N, 0.7), ombreDe(Cc(i + 1, N, 0.7)), 1.5);
        gel(L, 0.312, 0, 0.0068, Cc(i, N, 0.4), 0.96);
      }); yield; }
    } else {
      var s0 = Math.PI / N, c0 = Math.cos(s0), z0 = Math.sin(s0);
      for (i = 0; i < N; i++) { tourne(L, i * TAU / N, function () {
        triangle(L, [[0.29 * c0, 0.29 * z0], [0.488, 0], [0.29 * c0, -0.29 * z0]], Cc(i, N), Cc(i + 3, N, 0.6), 0.4);
      }); yield; }
      for (i = 0; i < N; i++) { tourne(L, (i + 0.5) * TAU / N, function () {
        triangle(L, [[0.49 * c0, 0.49 * z0], [0.292, 0], [0.49 * c0, -0.49 * z0]], Cc(i, N, 0.45), Cc(i + 2, N, 0.15), 1.2);
      }); yield; }
      encre(L, cercleP(0.29), 1.6); encre(L, cercleP(0.49), 1.6);
    } yield;

    // ── troisième couronne : un damier, puis de grandes pointes à facettes, longues et courtes ──
    L = Ls[2]; yield;
    var b0 = 0.505;
    if (libre) { damier(L, 0.505, 0.551, Math.round(TAU * 0.528 / 0.03 / 2) * 2, Tn(5), sombre); b0 = 0.551; } yield;
    for (i = 0; i < N; i++) { tourne(L, (i + 0.5) * TAU / N, function () {
      var lg = i % 2 === 0, r1 = lg ? L2 : b0 + (L2 - b0) * 0.62, cc = Cc(i, N, lg ? 0 : 0.5);
      facettes(L, b0, b0 + (L2 - b0) * (libre ? 0.23 : 0.28), Math.PI / N * (lg ? 0.8 : 0.62), r1, cc, ombreDe(cc), 2, true);
      gel(L, r1 + 0.0085, 0, 0.0058, Cc(i + 2, N, 0.3), 0.96);
    }); yield; } yield;
    if (!libre) rang(L, 0.503, Math.round(TAU * 0.503 / 0.024), 0.0042, function (j) { return Cc(j, 40, 0.5); }); yield;

    // ── la couronne du bord : un cadre carré à quatre portes, ou une étoile à huit pointes, ou des losanges ──
    L = Ls[3]; yield;
    var nf = Math.min(64, 4 * N), e0 = 0.662, e1 = 0.7, gw = 0.075, gh = 0.06, gt = 0.115, gb = 0.032;
    flammes(L, 0.918, 0.995, nf, Cc); yield;
    encre(L, cercleP(0.918), 1.6); yield;
    if (cadre === 'palais') {
      var dehors = new Path2D(); dehors.arc(0, 0, 0.918, 0, TAU); boucle(dehors, contourPalais(e1, gw, gh, gt, gb));
      colorie(L, dehors, { c: pale(Tn(6)), lw: 0, ang: 0.5, regle: 'evenodd', clip: cercleP(0.918), deborde: 0, cache: 1 });
      var cour = new Path2D(); cour.rect(-e0, -e0, 2 * e0, 2 * e0); cour.moveTo(0.655, 0); cour.arc(0, 0, 0.655, 0, TAU, true);
      colorie(L, cour, { c: pale(Tn(3)), lw: 0, ang: 1.1, regle: 'evenodd', deborde: 0, cache: 1 });
      for (i = 0; i < 4; i++) { tourne(L, Math.PI / 4 + i * Math.PI / 2, function () {
        facettes(L, 0.72, 0.775, 0.12, 0.885, Tn(5), ombreDe(Tn(5)), 1.6);
        gel(L, 0.705, 0, 0.0075, Tn(0), 0.96);
      }); yield; }
      ch = carreP(e0, e1); colorie(L, ch, { c: Tn(1), lw: 0.006, ang: 0.2, regle: 'evenodd', cache: 2, deborde: 0 }); encre(L, ch, 2);
      for (i = 0; i < 4; i++) { tourne(L, i * Math.PI / 2, function () {
        var porte = pPoly([[e0, -gw], [e1 + gh, -gw], [e1 + gh, -gt], [e1 + gh + gb, -gt], [e1 + gh + gb, gt], [e1 + gh, gt], [e1 + gh, gw], [e0, gw]]);
        colorie(L, porte, { c: Tn(4), lw: 0.007, ang: 0.8, cache: 2, deborde: 0, lum: [e1 + gh * 0.5, 0, gt * 0.9] }); encre(L, porte, 2);
        var inn = rectP(e0 + 0.012, -gw * 0.52, e1 + gh - 0.012, gw * 0.52);
        colorie(L, inn, { c: Tn(7), lw: 0.005, ang: 1.4, cache: 1, deborde: 0 }); encre(L, inn, 1.1);
        gel(L, e1 + gh + gb * 0.5, 0, 0.0072, Tn(2), 0.96); gel(L, e1 + gh + gb * 0.5 - 0.002, -0.002, 0.0022, BLANCGEL, 0.85);
      }); yield; }
    } else if (cadre === 'etoile8') {
      var tout8 = anneauP(0.655, 1.0), qA = new Path2D(); qA.rect(-e1, -e1, 2 * e1, 2 * e1);
      colorie(L, qA, { c: pale(Tn(6)), lw: 0, ang: 0.5, clip: tout8, deborde: 0, cache: 2 });
      tourne(L, Math.PI / 4, function () { colorie(L, qA, { c: pale(Tn(3)), lw: 0, ang: 0.9, clip: tout8, deborde: 0, cache: 2 }); });
      ch = carreP(e0, e1); colorie(L, ch, { c: Tn(1), lw: 0.006, ang: 0.2, regle: 'evenodd', cache: 2, deborde: 0 }); encre(L, ch, 2);
      tourne(L, Math.PI / 4, function () { colorie(L, ch, { c: Tn(4), lw: 0.006, ang: 1.0, regle: 'evenodd', cache: 2, deborde: 0 }); encre(L, ch, 2); });
      for (i = 0; i < 8; i++) { tourne(L, i * Math.PI / 4, function () {
        gel(L, 0.9, 0, 0.0085, i % 2 ? Tn(2) : Tn(5), 0.96); gel(L, 0.8975, -0.0025, 0.0026, BLANCGEL, 0.85);
      }); yield; }
    } else {
      var n3 = 2 * N;
      for (i = 0; i < n3; i++) { tourne(L, i * TAU / n3, function () {
        facettes(L, 0.785, 0.84, Math.PI / n3 * 0.9, 0.9, Cc(i, n3, 0.3), ombreDe(Cc(i, n3, 0.3)), 1.8);
      }); yield; }
      rang(L, 0.79, n3, 0.0058, function (j) { return Cc(j, n3, 0.8); }, 0.5);
    } yield;
    if (!libre) damier(L, 0.632, 0.652, Math.round(TAU * 0.642 / 0.022 / 2) * 2, Tn(5), sombre); yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'etoile', [0.044, 0.07, 0.178, 0.245, 0.29, 0.385, 0.49, 0.505, L2, 0.918, 0.995]);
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
  function* construitEntrelacs(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'entrelacs'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 10, 12, 12, 16]), n0 = pick([5, 6, 7, 8]), v1 = pick(['chaine', 'tresse']), v2 = pick(['lacs', 'tresse']), v3 = pick(['tresse', 'chaine']);
    var Ls = quatre(q.u, q.k), L, i, rb, w, ch, g0;

    // ── le cœur : des anneaux en rond, chacun passe dessus puis dessous ses voisins ──
    L = Ls[0]; yield; w = 0.03; yield;
    g0 = anneauxEnRond(0.13, n0, n0 === 5 ? 0.8 : pick([0.72, 0.8]), w, 0.236); yield;
    rb = []; yield; for (i = 0; i < n0; i++) { var a = i * TAU / n0; rb.push({ p: cerclePts(g0.R * Math.cos(a), g0.R * Math.sin(a), g0.ro, 120), c: Cc(i, n0) });  yield; } yield;
    tisse(L, rb, w, r); yield;
    for (i = 0; i < n0; i++) { var a1 = i * TAU / n0; gel(L, g0.R * Math.cos(a1), g0.R * Math.sin(a1), 0.0085, Cc(i, n0, 0.5), 0.96);  yield; } yield;
    var rc = g0.R - g0.ro - w / 2 - 0.008;
    if (rc > 0.016) { ch = cercleP(rc); colorie(L, ch, { c: Tn(4), lw: 0.006, ang: 0.8, cache: 2, lum: [-rc * 0.3, -rc * 0.35, rc * 0.6] }); encre(L, ch, 1.8); } yield;
    gel(L, 0, 0, 0.0095, Tn(2), 0.97); yield; gel(L, -0.003, -0.003, 0.0028, BLANCGEL, 0.85); yield;
    bandeRonde(L, 0.246, 0.258, Tn(6), 1.4); yield;

    // ── deuxième couronne : une chaîne d'anneaux, ou une tresse à trois brins ──
    L = Ls[1]; yield;
    if (v1 === 'chaine') {
      var n1 = pick([16, 20]), g1 = anneauxEnRond(0.383, n1, n1 === 16 ? 0.8 : 0.72, 0.03, 0.492);
      rb = []; for (i = 0; i < n1; i++) { var b1 = i * TAU / n1; rb.push({ p: cerclePts(g1.R * Math.cos(b1), g1.R * Math.sin(b1), g1.ro, 110), c: i % 2 ? Tn(1) : Tn(5) });  yield; }
      tisse(L, rb, 0.03, r);
      for (i = 0; i < n1; i++) { var b2 = i * TAU / n1; gel(L, g1.R * Math.cos(b2), g1.R * Math.sin(b2), 0.0075, Cc(i, n1, 0.3), 0.96);  yield; }
    } else {
      var k1 = Math.min(6, N / 2);
      rb = [0, 1, 2].map(function (j) { return { p: ondePts(0.383, 0.075, k1, j * TAU / 3, 70 * k1), c: Tn(j * 3 + 1) }; });
      tisse(L, rb, 0.032, r);
    } yield;

    // ── troisième couronne : des lacs pris entre deux cercles, ou une tresse à deux brins ──
    L = Ls[2]; yield;
    if (v2 === 'lacs') {
      var bl = Math.min(0.075, 0.45 * Math.PI * 0.64 / N);
      rb = [{ p: cerclePts(0, 0, 0.578, 300), c: Tn(2) }, { p: cerclePts(0, 0, 0.702, 360), c: Tn(6) }];
      for (i = 0; i < N; i++) { var b3 = (i + 0.5) * TAU / N; rb.push({ p: ellipsePts(0.64 * Math.cos(b3), 0.64 * Math.sin(b3), 0.118, bl, b3, 110), c: Cc(i, N, 0.3) });  yield; }
      tisse(L, rb, 0.032, r);
      for (i = 0; i < N; i++) { var b4 = (i + 0.5) * TAU / N; gel(L, 0.64 * Math.cos(b4), 0.64 * Math.sin(b4), 0.0085, Cc(i + 2, N, 0.6), 0.96);  yield; }
      rang(L, 0.64, N, 0.006, function (j) { return Cc(j, N, 0.8); });
    } else {
      var k2 = N, a2 = Math.min(0.095, 0.4096 / (k2 * k2 * 0.026));
      rb = [{ p: ondePts(0.64, a2, k2, 0, 48 * k2), c: Tn(0) }, { p: ondePts(0.64, a2, k2, Math.PI, 48 * k2), c: Tn(4) }];
      tisse(L, rb, 0.034, r);
      rang(L, 0.64, k2, 0.0095, function (j) { return Cc(j, k2, 0.5); }, 0.25);
      rang(L, 0.64, k2, 0.0095, function (j) { return Cc(j + 3, k2, 0.5); }, 0.75);
    } yield;

    // ── la couronne du bord : une tresse, ou une chaîne de petits anneaux, puis un rang de points ──
    L = Ls[3]; yield;
    if (v3 === 'tresse') {
      var k3 = Math.min(24, 2 * N);
      rb = [{ p: ondePts(0.888, 0.062, k3, 0, 30 * k3), c: Tn(3) }, { p: ondePts(0.888, 0.062, k3, Math.PI, 30 * k3), c: Tn(7) }];
      tisse(L, rb, 0.03, r);
      rang(L, 0.888, k3, 0.0085, function (j) { return Cc(j, k3, 0.4); }, 0.25);
      rang(L, 0.888, k3, 0.0085, function (j) { return Cc(j, k3, 0.9); }, 0.75);
    } else {
      var g3 = anneauxEnRond(0.89, 48, 0.777, 0.024, 0.978);
      rb = []; for (i = 0; i < 48; i++) { var b5 = i * TAU / 48; rb.push({ p: cerclePts(g3.R * Math.cos(b5), g3.R * Math.sin(b5), g3.ro, 90), c: i % 2 ? Tn(3) : Tn(7) });  yield; }
      tisse(L, rb, 0.024, r);
      for (i = 0; i < 48; i++) { var b6 = i * TAU / 48; gel(L, g3.R * Math.cos(b6), g3.R * Math.sin(b6), 0.006, Cc(i, 48, 0.5), 0.96);  yield; }
    } yield;
    rang(L, 0.988, 4 * N, 0.0058, function (j) { return Cc(j, 4 * N, 0.2); }); yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'entrelacs', [g0.R, 0.236, 0.252, 0.383, 0.5, 0.578, 0.64, 0.702, 0.888, 0.988]);
  }

  // ── le soleil : un disque à spirale, des flammes qui ondulent, des rayons fins, des pales en tourbillon ──
  function* construitSoleil(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'soleil'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 10, 12, 12, 16]), v1 = pick(['rayons', 'flammes']), v2 = pick(['tourbillon', 'tourbillon', 'rayons']), v3 = pick(['dents', 'aiguilles']);
    var ond = r() < 0.5 ? 1 : -1, sens = r() < 0.5 ? 1 : -1, cb = 0.5 + r() * 0.25;
    var Ls = quatre(q.u, q.k), L, i, ch, n0 = N <= 12 ? N : N / 2;

    // ── le cœur : des rayons fins, des flammes qui ondulent, le disque du soleil et sa spirale ──
    L = Ls[0]; yield;
    for (i = 0; i < n0; i++) { tourne(L, (i + 0.5) * TAU / n0, function () {
      ch = pRayon(0.08, 0.25, largeur(0.1, n0, 0.42));
      colorie(L, ch, { c: Cc(i, n0, 0.5), c2: Cc(i + 2, n0, 0.8), a: 0.08, b: 0.25, vers: 'pointe', lw: 0.006, ang: 0.2 });
      encre(L, ch, 1.6); trait(L, 0.1, 0, 0.215, 0, 0.8, 0.8);
      gel(L, 0.258, 0, 0.0052, Cc(i, n0, 0.2), 0.96);
    }); yield; } yield;
    for (i = 0; i < n0; i++) { tourne(L, i * TAU / n0, function () {
      ch = pFlamme(0.07, 0.232, largeur(0.1, n0, 0.95), ond);
      colorie(L, ch, { c: Cc(i, n0), c2: Cc(i + 1, n0, 0.3), a: 0.07, b: 0.232, vers: 'pointe', lw: 0.01, ang: 0.6, cache: 2, lum: [0.12, 0, 0.032] });
      encre(L, ch, 2); encre(L, pFlamme(0.095, 0.2, largeur(0.1, n0, 0.42), ond), 1, 0.9);
    }); yield; } yield;
    ch = cercleP(0.088); yield; colorie(L, ch, { c: Tn(3), c2: Tn(1), a: 0, b: 0.088, vers: 'base', lw: 0.01, ang: 0.4, cache: 2, lum: [-0.025, -0.03, 0.045] }); yield; encre(L, ch, 2.2); yield;
    encre(L, cercleP(0.07), 1.1); yield;
    rang(L, 0.079, 18, 0.0042, function (j) { return Cc(j, 18, 0.5); }); yield;
    encre(L, spiraleP(0, 0, 0.058, 2.6, ond), 1.4); yield;
    gel(L, 0, 0, 0.007, Tn(6), 0.97); yield;

    // ── deuxième couronne : des festons, puis des rayons longs et courts, ou des flammes ──
    L = Ls[1]; yield;
    var n1 = 2 * N > 24 ? N : 2 * N;
    if (v1 === 'rayons') {
      for (i = 0; i < n1; i++) { tourne(L, i * TAU / n1, function () {
        var lg = i % 2 === 0, r1 = lg ? 0.495 : 0.43;
        ch = pRayon(0.3, r1, largeur(0.3, n1, 0.62));
        colorie(L, ch, { c: Cc(i, n1, lg ? 0 : 0.4), c2: Cc(i + 3, n1, 0.6), a: 0.3, b: r1, vers: 'pointe', lw: 0.007, ang: 0.3, cache: 1, lum: [0.33 + (r1 - 0.3) * 0.25, 0, 0.03] });
        encre(L, ch, 1.8); trait(L, 0.315, 0, r1 - 0.03, 0, 0.8, 0.75);
        if (!lg) gel(L, r1 + 0.013, 0, 0.0068, Cc(i, n1, 0.8), 0.96);
      }); yield; }
    } else {
      for (i = 0; i < n1; i++) { tourne(L, i * TAU / n1, function () {
        var lg = i % 2 === 0, r1 = lg ? 0.495 : 0.44;
        ch = pFlamme(0.3, r1, largeur(0.32, n1, lg ? 1.05 : 0.8), ond);
        colorie(L, ch, { c: Cc(i, n1, lg ? 0 : 0.5), c2: Cc(i + 2, n1, 0.7), a: 0.3, b: r1, vers: 'pointe', lw: 0.008, ang: 0.5, cache: 2, lum: [0.35, 0, 0.028] });
        encre(L, ch, 1.8); encre(L, pFlamme(0.33, r1 - 0.045, largeur(0.32, n1, lg ? 0.45 : 0.32), ond), 0.9, 0.85);
      }); yield; }
    } yield;
    for (i = 0; i < n1; i++) { tourne(L, (i + 0.5) * TAU / n1, function () {
      ch = pDemi(0.272, largeur(0.272, n1, 0.98));
      colorie(L, ch, { c: Cc(i, n1, 0.7), lw: 0.006, ang: 0.4, deborde: 0, cache: 2 }); encre(L, ch, 1.6);
      gel(L, 0.284, 0, 0.0045, BLANCGEL, 0.85);
    }); yield; } yield;

    // ── troisième couronne : des pales qui tournent toutes dans le même sens, ou des rayons et des flammes ──
    L = Ls[2]; yield;
    if (v2 === 'tourbillon') {
      for (i = 0; i < N; i++) { tourne(L, i * TAU / N, function () {
        var lm = pLame(0.512, 0.772, largeur(0.56, N, 1.0), sens * cb);
        colorie(L, lm.ch, { c: Cc(i, N), c2: Cc(i + 2, N, 0.4), a: 0.512, b: 0.772, vers: 'base', lw: 0.012, ang: 0.7, cache: 2, lum: [0.6, 0, 0.04] });
        encre(L, lm.ch, 2.1); encre(L, lm.mi, 0.9, 0.85);
        gel(L, lm.bout[0], lm.bout[1], 0.0062, Cc(i, N, 0.5), 0.96);
      }); yield; }
      for (i = 0; i < N; i++) { tourne(L, (i + 0.5) * TAU / N, function () { gel(L, 0.535, 0, 0.0075, Cc(i, N, 0.75), 0.96); gel(L, 0.5328, -0.0022, 0.0023, BLANCGEL, 0.85); }); yield; }
    } else {
      for (i = 0; i < N; i++) { tourne(L, (i + 0.5) * TAU / N, function () {
        ch = pFlamme(0.515, 0.7, largeur(0.56, N, 0.75), ond);
        colorie(L, ch, { c: Cc(i, N, 0.5), c2: Cc(i + 1, N, 0.9), a: 0.515, b: 0.7, vers: 'pointe', lw: 0.008, ang: 0.5, lum: [0.57, 0, 0.035] });
        encre(L, ch, 1.8);
      }); yield; }
      for (i = 0; i < N; i++) { tourne(L, i * TAU / N, function () {
        ch = pRayon(0.512, 0.775, largeur(0.512, N, 0.5));
        colorie(L, ch, { c: Cc(i, N), c2: Cc(i + 3, N, 0.4), a: 0.512, b: 0.775, vers: 'pointe', lw: 0.009, ang: 0.3, cache: 2, lum: [0.56, 0, 0.035] });
        encre(L, ch, 2); trait(L, 0.53, 0, 0.74, 0, 0.9, 0.8);
      }); yield; }
    } yield;
    rang(L, 0.508, Math.round(TAU * 0.508 / 0.026), 0.0042, function (j) { return Cc(j, 40, 0.3); }); yield;

    // ── la couronne du bord : une bande, puis des dents ou des aiguilles, et des points ──
    L = Ls[3]; yield;
    if (v3 === 'dents') {
      var n3 = 3 * N > 36 ? 2 * N : 3 * N, w3 = 0.805 * Math.sin(Math.PI / n3);
      for (i = 0; i < n3; i++) { tourne(L, i * TAU / n3, function () {
        triangle(L, [[0.805, -w3], [0.948, 0], [0.805, w3]], Cc(i, n3), Cc(i + 2, n3, 0.5), 0.6);
        gel(L, 0.963, 0, 0.0058, Cc(i, n3, 0.5), 0.96);
      }); yield; }
      for (i = 0; i < n3; i++) { tourne(L, (i + 0.5) * TAU / n3, function () { gel(L, 0.83, 0, 0.0052, BLANCGEL, 0.8); }); yield; }
    } else {
      var n4 = 4 * N;
      for (i = 0; i < n4; i++) { tourne(L, i * TAU / n4, function () {
        var lg = i % 2 === 0, r1 = lg ? 0.985 : 0.9;
        ch = pRayon(0.805, r1, largeur(0.805, n4, lg ? 0.75 : 0.55));
        colorie(L, ch, { c: Cc(i, n4, lg ? 0 : 0.5), c2: Cc(i + 2, n4, 0.7), a: 0.805, b: r1, vers: 'pointe', lw: 0.006, ang: 0.4, cache: 1 });
        encre(L, ch, 1.6);
        if (!lg) gel(L, r1 + 0.012, 0, 0.0058, Cc(i, n4, 0.8), 0.96);
      }); yield; }
    } yield;
    bandeRonde(L, 0.784, 0.8, Tn(7), 1.6); yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'soleil', [0.07, 0.088, 0.232, 0.25, 0.272, 0.43, 0.495, 0.508, 0.772, 0.792, 0.948]);
  }

  var FAB = { lotus: construitLotus, etoile: construitEtoile, entrelacs: construitEntrelacs, soleil: construitSoleil,
              spirale: construitSpirale, tourbillon: construitTourbillon, ondes: construitOndes, cristal: construitCristal,
              tibetain: construitTibetain, rangoli: construitRangoli, henne: construitHenne, joyau: construitJoyau };
  function papiersDe(p, fam) {   // le papier de la palette s'il est fixé ; sinon celui du style (vrais mandalas) ; sinon blanc, noir ou crème selon la graine
    return p.papier && PAP[p.papier] ? [p.papier] : PAPF[fam] || PAPIERS;
  }
  function construit(S, graine, fam, p, avecSpirale, unique) {   // d'un seul coup : l'image à enregistrer, ou « mouvement réduit »
    var g = etapes(S, graine, fam, p, avecSpirale, unique), r;
    do r = g.next(); while (!r.done);
    return r.value;
  }
  function* etapes(S, graine, fam, p, avecSpirale, unique) {     // le papier (s'il est fixé) et la lueur sont ceux de la palette
    TYPES = papiersDe(p, fam);
    var m = yield* (FAB[fam] || FAB.lotus)(S, graine, p, avecSpirale, unique);
    m.lu = p.lueur || OR; m.arc = C.palettes[p.k] && C.palettes[p.k].anneaux === 'teintes' ? p.ordre : null;
    return m;
  }

  // ───────────── la feuille de papier (gardée pour les trois derniers mandalas) ─────────────
  var fonds = {}, fondsCles = [];
  function toileDeFond(S, p, f, unique, guides, cle, rayons) {
    var key = S + '|' + f + '|' + (cle || 'lotus');
    if (fonds[key]) return fonds[key];
    var cv = papierFond(S, f, guides, rayons);
    if (!unique) { fonds[key] = cv; fondsCles.push(key); while (fondsCles.length > 3) delete fonds[fondsCles.shift()]; }
    return cv;
  }

  // ───────────── les quatre formes de la transe : spirale, tourbillon, ondes, cristal ─────────────
  // Toujours sur le papier noir de la palette, à l'encre blanche et au crayon de couleur, avec sa lueur. Chaque couronne
  // tourne dans son sens : la spirale s'enroule, le tourbillon aspire, les ondes glissent, le cristal scintille.
  function lot(L) {                      // des formes de même couleur coloriées d'un seul geste : même rendu, bien moins d'appels
    var gr = {}, ordre = [], ADDP = !!Path2D.prototype.addPath;
    return {
      add: function (cle, ch, o) {
        if (!ADDP) { colorie(L, ch, o); return; }
        var q = gr[cle]; if (!q) { q = gr[cle] = { ch: new Path2D(), o: o }; ordre.push(cle); }
        q.ch.addPath(ch);
      },
      fin: function () { ordre.forEach(function (k) { colorie(L, gr[k].ch, gr[k].o); }); gr = {}; ordre = []; }
    };
  }
  function polP(r, a) { return [r * Math.cos(a), r * Math.sin(a)]; }
  function perles(L, pts, rr, coul, encreW) {   // des perles coloriées au crayon, cernées d'encre, avec leur reflet
    var lt = lot(L), tout = new Path2D(), i;
    for (i = 0; i < pts.length; i++) {
      var c = new Path2D(); c.arc(pts[i][0], pts[i][1], rr, 0, TAU);
      var cc = coul(i); lt.add(String(cc), c, { c: cc, lw: rr * 0.3, ang: 0.6, deborde: 0, cache: 1 }); tout.addPath ? tout.addPath(c) : 0;
    }
    lt.fin(); encre(L, tout, encreW || 1.1);
    for (i = 0; i < pts.length; i++) gel(L, pts[i][0] - rr * 0.32, pts[i][1] - rr * 0.32, rr * 0.3, BLANCGEL, 0.8);
  }
  function cercleDe(r, n, dec) { var t = []; for (var i = 0; i < n; i++) t.push(polP(r, (i + (dec || 0)) * TAU / n)); return t; }

  // ── la spirale : des bandes qui s'enroulent du cœur vers le bord ──
  function bandeSp(K, j, r0, r1, tours, sens) {   // la j-ième de K bandes qui s'enroulent entre r0 et r1 (spirale d'Archimède)
    var n = Math.max(28, Math.round(70 * tours + 24)), a0 = j * TAU / K, da = TAU / K, e = sens * tours * TAU;
    var cote = function (b) { var q = []; for (var i = 0; i <= n; i++) { var t = i / n, rr = r0 + (r1 - r0) * t; q.push(polP(rr, b + sens * t * tours * TAU)); } return q; };
    var arc = function (rr, b0, b1) { var q = []; for (var i = 1; i < 16; i++) q.push(polP(rr, b0 + (b1 - b0) * i / 16)); return q; };
    var A = cote(a0), Bq = cote(a0 + da);
    var tout = A.concat(arc(r1, a0 + e, a0 + da + e), Bq.slice().reverse(), r0 > 0.001 ? arc(r0, a0 + da, a0) : []);
    return { ch: pPoly(tout), bord: chemin(A), mi: cote(a0 + da / 2) };
  }
  function* construitSpirale(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'spirale'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 10, 12, 12, 16]), K0 = pick([3, 4, 5, 6]), sens = r() < 0.5 ? 1 : -1, bord = pick(['volutes', 'volutes', 'gouttes']);
    var Ls = quatre(q.u, q.k), L, i, j, b, ch, n1 = N <= 10 ? N : N / 2;

    // ── le cœur : K0 larges bandes qui s'enroulent presque un tour, et un bouton au centre ──
    L = Ls[0]; yield;
    for (i = 0; i < K0; i++) {
      b = bandeSp(K0, i, 0.052, 0.245, 0.9, sens);
      colorie(L, b.ch, { c: Cc(i, K0, 0.1), lw: 0.012, ang: 0.4 + i * 0.7, deborde: 0, lum: polP(0.16, (i + 0.5) * TAU / K0 + sens * 0.55 * TAU).concat([0.05]) });
      encre(L, b.bord, 2);
      for (j = 2; j < b.mi.length - 2; j += 7) { gel(L, b.mi[j][0], b.mi[j][1], 0.0042 + 0.006 * j / b.mi.length, BLANCGEL, 0.75); yield; }
     yield; } yield;
    ch = cercleP(0.056); yield; colorie(L, ch, { c: Tn(2), lw: 0.01, ang: 0.3, cache: 2, lum: [-0.016, -0.018, 0.034] }); yield; encre(L, ch, 2.2); yield;
    encre(L, spiraleP(0, 0, 0.042, 2.2, sens), 1.3); yield;
    gel(L, -0.008, -0.009, 0.0065, BLANCGEL, 0.9); yield;
    bandeRonde(L, 0.247, 0.26, Tn(5), 1.5); yield;

    // ── deuxième couronne : des bandes plus serrées, semées de perles sur leur milieu ──
    L = Ls[1]; yield;
    for (i = 0; i < n1; i++) {
      b = bandeSp(n1, i, 0.275, 0.49, 0.34, sens);
      colorie(L, b.ch, { c: Cc(i, n1, 0.35), lw: 0.01, ang: 1.1 + i * 0.5, deborde: 0 });
      encre(L, b.bord, 1.8);
      perles(L, [b.mi[Math.round(b.mi.length * 0.3)], b.mi[Math.round(b.mi.length * 0.62)]], 0.0105, function () { return Cc(i + 3, n1, 0.7); }, 1.1);
     yield; } yield;
    encre(L, cercleP(0.275), 1.6); yield; encre(L, cercleP(0.49), 1.6); yield;

    // ── troisième couronne : N bandes fines, chacune avec sa ligne d'encre au milieu, puis un rang de perles ──
    L = Ls[2]; yield;
    for (i = 0; i < N; i++) {
      b = bandeSp(N, i, 0.505, 0.765, 0.22, sens);
      colorie(L, b.ch, { c: i % 2 ? Cc(i, N, 0.6) : Tn(Math.floor(i / 2) + 1), lw: 0.009, ang: 0.6 + i * 0.4, deborde: 0 });
      encre(L, b.bord, 1.8); encre(L, chemin(b.mi.slice(3, b.mi.length - 3)), 0.8, 0.7);
     yield; } yield;
    encre(L, cercleP(0.505), 1.6); yield; encre(L, cercleP(0.765), 1.6); yield;
    perles(L, cercleDe(0.5, Math.round(TAU * 0.5 / 0.03)), 0.0068, function (j) { return Cc(j, 24, 0.2); }, 1); yield;

    // ── le bord : un anneau sombre semé de points, puis des volutes (un rond, une spirale d'encre dedans) ou des gouttes enroulées ──
    L = Ls[3]; yield;
    bandeRonde(L, 0.785, 0.812, sombreDe(), 1.6); yield;
    perles(L, cercleDe(0.7985, Math.round(TAU * 0.8 / 0.028), 0.5), 0.0058, function (j) { return Cc(j, 30, 0.5); }, 0.9); yield;
    var n3 = 2 * N > 24 ? N + N / 2 : 2 * N, R3 = Math.min(0.068, 0.9 * Math.sin(Math.PI / n3) * 0.92);
    for (i = 0; i < n3; i++) { tourne(L, i * TAU / n3, function () {
      if (bord === 'volutes') {
        ch = new Path2D(); ch.arc(0.895, 0, R3, 0, TAU);
        colorie(L, ch, { c: Cc(i, n3, 0.15), lw: 0.008, ang: 0.5, deborde: 0, cache: 2, lum: [0.895 - R3 * 0.3, -R3 * 0.3, R3 * 0.6] });
        encre(L, ch, 1.8); encre(L, spiraleP(0.895, 0, R3 * 0.82, 2.1, sens), 1.1);
      } else {
        var vg = pVirgule(0.83, 0.985, R3 * 0.95, sens * 0.55);
        colorie(L, vg, { c: Cc(i, n3, 0.15), lw: 0.008, ang: 0.7, deborde: 0, cache: 2, lum: [0.86, 0, R3 * 0.6] });
        encre(L, vg, 1.8);
        gel(L, 0.858, 0, R3 * 0.32, BLANCGEL, 0.85);
      }
    }); yield; } yield;
    for (i = 0; i < n3; i++) { tourne(L, (i + 0.5) * TAU / n3, function () { gel(L, 0.975, 0, 0.0062, Cc(i, n3, 0.6), 0.96); gel(L, 0.973, -0.002, 0.002, BLANCGEL, 0.85); }); yield; } yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'spirale', [0.052, 0.245, 0.275, 0.49, 0.505, 0.765, 0.785, 0.812, 0.895, 0.975]);
  }

  // ── le tourbillon : des graines de tournesol au cœur, des virgules, des faucilles qui se chevauchent ──
  function pVirgule(r0, r1, w, cb) {     // une virgule : une tête ronde près de r0, une queue qui s'enroule vers r1
    var h = [], b = [], n = 30;
    for (var i = 0; i <= n; i++) {
      var t = i / n, rr = r0 + (r1 - r0) * t, ph = cb * Math.pow(t, 1.5);
      var f = t < 0.28 ? Math.sqrt(Math.max(0, 1 - Math.pow((0.28 - t) / 0.28, 2))) : Math.pow(1 - (t - 0.28) / 0.72, 1.25);
      var e = Math.max(0.0008, w * f) / rr;
      h.push(polP(rr, ph + e)); b.push(polP(rr, ph - e));
    }
    return pPoly(h.concat(b.reverse()));
  }
  function pFaucille(r0, r1, w, cb) {    // une faucille : pointue aux deux bouts, large au milieu, courbée
    var h = [], b = [], m = [], n = 30;
    for (var i = 0; i <= n; i++) {
      var t = i / n, rr = r0 + (r1 - r0) * t, ph = cb * t * t, e = Math.max(0.0006, w * Math.pow(Math.sin(Math.PI * t), 0.85)) / rr;
      h.push(polP(rr, ph + e * 0.35)); b.push(polP(rr, ph - e * 1.65));
      if (t > 0.12 && t < 0.88) m.push(polP(rr, ph - e * 0.6));
    }
    return { ch: pPoly(h.concat(b.reverse())), mi: chemin(m), bout: polP(r1, cb) };
  }
  function* construitTourbillon(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'tourbillon'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 10, 12, 12]), F = pick([8, 13, 13, 21]), sens = r() < 0.5 ? 1 : -1, v2 = pick(['faucilles', 'faucilles', 'double']);
    var Ls = quatre(q.u, q.k), L, i, ch;

    // ── le cœur : des graines de tournesol (angle d'or) ; leurs couleurs dessinent des spirales dans les deux sens ──
    L = Ls[0]; yield;
    var nS = 96, ga = Math.PI * (3 - Math.sqrt(5)), cR = 0.236 / Math.sqrt(nS + 0.6), pts = [], tailles = [];
    for (i = 0; i < nS; i++) { var rr0 = cR * Math.sqrt(i + 0.6), a = sens * i * ga; pts.push(polP(rr0, a)); tailles.push(cR * (0.4 + 0.12 * Math.sqrt(i / nS)));  yield; } yield;
    var lt = lot(L), tout = new Path2D();
    for (i = nS - 1; i >= 0; i--) {
      ch = new Path2D(); ch.arc(pts[i][0], pts[i][1], tailles[i], 0, TAU);
      var cc = Cc(i % F, F, 0.05); lt.add(String(cc), ch, { c: cc, lw: tailles[i] * 0.28, ang: 0.6, deborde: 0 });
      if (tout.addPath) tout.addPath(ch);
     yield; } yield;
    lt.fin(); yield; encre(L, tout, 1.1); yield;
    for (i = 0; i < nS; i++) { gel(L, pts[i][0] - tailles[i] * 0.3, pts[i][1] - tailles[i] * 0.3, tailles[i] * 0.28, BLANCGEL, 0.8); yield; } yield;
    bandeRonde(L, 0.248, 0.26, Tn(3), 1.5); yield;

    // ── deuxième couronne : des virgules qui s'enroulent toutes dans le même sens ──
    L = Ls[1]; yield;
    var wv = largeur(0.33, N, 0.62);
    for (i = 0; i < N; i++) { tourne(L, i * TAU / N, function () {
      ch = pVirgule(0.272, 0.492, wv, sens * 1.0);
      colorie(L, ch, { c: Cc(i, N, 0.2), lw: 0.011, ang: 0.5, deborde: 0, cache: 2, lum: [0.3, 0, wv * 0.8] });
      encre(L, ch, 2);
      var dedans = pVirgule(0.29, 0.44, wv * 0.45, sens * 0.92);
      colorie(L, dedans, { c: pale(Cc(i + 2, N, 0.6)), lw: 0.006, ang: 1.3, deborde: 0, cache: 1 }); encre(L, dedans, 1);
      gel(L, 0.3, 0, 0.0085, Cc(i + 4, N, 0.4), 0.96); gel(L, 0.2975, -0.0025, 0.0026, BLANCGEL, 0.85);
    }); yield; } yield;

    // ── troisième couronne : des faucilles qui se chevauchent (celle de devant cache l'autre), comme l'eau qui tourne ──
    L = Ls[2]; yield;
    var n2 = v2 === 'double' ? 2 * N : N + N / 2, wf = largeur(0.64, n2, v2 === 'double' ? 1.1 : 0.95);
    for (i = 0; i < n2; i++) { tourne(L, i * TAU / n2, function () {
      var f = pFaucille(0.508, 0.772, wf, sens * 1.05);
      colorie(L, f.ch, { c: i % 2 ? Cc(i, n2, 0.5) : Tn(Math.floor(i / 2) + 2), lw: 0.012, ang: 0.4 + i * 0.3, deborde: 0, cache: 2, lum: [0.62, 0, wf * 0.7] });
      encre(L, f.ch, 2); encre(L, f.mi, 0.8, 0.7);
      gel(L, f.bout[0], f.bout[1], 0.0058, Cc(i, n2, 0.8), 0.96);
    }); yield; } yield;
    perles(L, cercleDe(0.505, Math.round(TAU * 0.505 / 0.028)), 0.0064, function (j) { return Cc(j, 20, 0.4); }, 1); yield;

    // ── le bord : une bande, puis un rang de petites virgules, comme une vague qui court tout autour ──
    L = Ls[3]; yield;
    bandeRonde(L, 0.786, 0.808, Tn(6), 1.6); yield;
    var n3 = 3 * N, w3 = largeur(0.86, n3, 0.62);
    for (i = 0; i < n3; i++) { tourne(L, i * TAU / n3, function () {
      ch = pVirgule(0.83, 0.985, w3, sens * 0.62);
      colorie(L, ch, { c: Cc(i, n3, 0.3), lw: 0.008, ang: 0.6, deborde: 0, cache: 2, lum: [0.85, 0, w3 * 0.7] });
      encre(L, ch, 1.7); gel(L, 0.85, 0, w3 * 0.3, BLANCGEL, 0.85);
    }); yield; } yield;
    perles(L, cercleDe(0.797, n3, 0.5), 0.0055, function (j) { return Cc(j + 1, n3, 0.7); }, 0.9); yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'tourbillon', [0.06, 0.12, 0.18, 0.248, 0.272, 0.492, 0.508, 0.772, 0.797, 0.985]);
  }

  // ── les ondes : des anneaux qui ondulent, couleur après couleur, comme l'eau autour d'une pierre ──
  function onde(R, A, k, ph) { return A ? ondePts(R, A, k, ph, Math.max(160, 24 * k)) : cerclePts(0, 0, R, 200); }
  function entreOndes(c0, c1) { var ch = new Path2D(); boucle(ch, c0); boucle(ch, c1); return ch; }
  function anneauxOndes(L, cs, coul) {   // les bandes entre des courbes fermées successives, puis l'encre de chaque courbe
    for (var j = 0; j < cs.length - 1; j++) {
      colorie(L, entreOndes(cs[j], cs[j + 1]), { c: coul(j), regle: 'evenodd', lw: 0.007, ang: 0.3 + j * 0.9, deborde: 0, cache: 1 });
    }
    for (j = 0; j < cs.length; j++) { var c = new Path2D(); boucle(c, cs[j]); encre(L, c, j === 0 || j === cs.length - 1 ? 1.7 : 1.4); }
  }
  function sommets(R, A, k, ph, dec) { var t = []; for (var i = 0; i < k; i++) { var th = (i + (dec || 0)) * TAU / k - ph / k + Math.PI / 2 / k; t.push(polP(R + A, th)); } return t; }
  function* construitOndes(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'ondes'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([6, 8, 8, 10, 12]), acc = pick(['meme', 'oppose', 'oppose']), k2 = pick([N / 2, N, N]) | 0, v3 = pick(['festons', 'perles']);
    var Ls = quatre(q.u, q.k), L, ph1 = acc === 'meme' ? 0 : Math.PI, i;
    var D = function (j) { return Tn(j); };

    // ── le cœur : un disque, puis trois anneaux qui ondulent de plus en plus ──
    L = Ls[0]; yield;
    var n0 = Math.max(5, N - 2);
    var c0 = [onde(0.062, 0), onde(0.115, 0.012, n0, 0), onde(0.172, 0.016, n0, ph1), onde(0.226, 0.012, 2 * n0, 0), onde(0.249, 0)];
    anneauxOndes(L, c0, function (j) { return Cc(j, 4, 0.15); }); yield;
    var dq = cercleP(0.062); colorie(L, dq, { c: Tn(4), lw: 0.01, ang: 0.8, cache: 2, lum: [-0.018, -0.02, 0.04] }); yield; encre(L, dq, 2); yield;
    encre(L, cercleP(0.034), 1, 0.85); yield; gel(L, 0, 0, 0.0085, Tn(1), 0.96); yield; gel(L, -0.0026, -0.0026, 0.0026, BLANCGEL, 0.85); yield;
    perles(L, sommets(0.172, 0.016, n0, ph1), 0.0068, function (j) { return Cc(j + 2, n0, 0.7); }, 1); yield;

    // ── deuxième couronne : quatre ondes serrées, à N bosses ──
    L = Ls[1]; yield;
    var c1 = [onde(0.272, 0), onde(0.325, 0.02, N, 0), onde(0.382, 0.024, N, ph1), onde(0.44, 0.02, N, 0), onde(0.494, 0)];
    anneauxOndes(L, c1, function (j) { return Cc(j + 1, 4, 0.45); }); yield;
    perles(L, sommets(0.382, 0.024, N, ph1), 0.0075, function (j) { return Tn(j + 5); }, 1); yield;

    // ── troisième couronne : de grandes ondes ; en opposition, elles dessinent des chaînes de lentilles ──
    L = Ls[2]; yield;
    var c2 = [onde(0.506, 0), onde(0.585, 0.038, k2, 0), onde(0.668, 0.04, k2, ph1), onde(0.738, 0.03, k2, 0), onde(0.774, 0)];
    anneauxOndes(L, c2, function (j) { return j % 2 ? Cc(j + 2, 4, 0.7) : D(j + 3); }); yield;
    perles(L, sommets(0.627, 0, k2, 0, acc === 'meme' ? 0 : 0.5), 0.009, function (j) { return Cc(j, k2, 0.25); }, 1.1); yield;

    // ── le bord : deux ondes fines, puis des festons ou un rang de perles ──
    L = Ls[3]; yield;
    var n3 = 2 * N, c3 = [onde(0.786, 0), onde(0.84, 0.016, n3, 0), onde(0.895, 0.016, n3, Math.PI), onde(0.935, 0)];
    anneauxOndes(L, c3, function (j) { return Cc(j + 3, 3, 0.85); }); yield;
    if (v3 === 'festons') {
      for (i = 0; i < n3; i++) { tourne(L, (i + 0.5) * TAU / n3, function () {
        var fe = pDemi(0.935, largeur(0.935, n3, 0.98));
        colorie(L, fe, { c: Cc(i, n3, 0.4), lw: 0.006, ang: 0.4, deborde: 0, cache: 2, lum: [0.95, 0, 0.02] }); encre(L, fe, 1.6);
        gel(L, 0.953, 0, 0.005, BLANCGEL, 0.85);
      }); yield; }
    } else perles(L, cercleDe(0.958, Math.round(TAU * 0.958 / 0.04), 0.5), 0.0145, function (j) { return Cc(j, 24, 0.5); }, 1.3); yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'ondes', [0.062, 0.115, 0.172, 0.249, 0.272, 0.382, 0.494, 0.506, 0.627, 0.774, 0.786, 0.935]);
  }

  // ── le cristal : un kaléidoscope de facettes, une gemme taillée au cœur ──
  function mosaique(L, radii, n, dec, couleur) {   // un anneau de facettes : chaque case coupée en deux triangles, en miroir d'une colonne à l'autre
    var lt = lot(L), tout = new Path2D(), i, j;
    for (j = 0; j < radii.length - 1; j++) for (i = 0; i < n; i++) {
      var a0 = dec + i * TAU / n, a1 = dec + (i + 1) * TAU / n, r0 = radii[j], r1 = radii[j + 1];
      var A = polP(r0, a0), B2 = polP(r0, a1), C2 = polP(r1, a1), D2 = polP(r1, a0), m = (i + j) % 2;
      var t = m ? [[A, B2, C2], [A, C2, D2]] : [[A, B2, D2], [B2, C2, D2]];
      for (var s = 0; s < 2; s++) {
        var c = couleur(i, j, s), ch = pPoly(t[s]);
        lt.add(c.join(','), ch, { c: c, lw: 0.004, ang: s ? 1.3 : 0.4, deborde: 0, cache: 1 });
        if (tout.addPath) tout.addPath(ch);
      }
    }
    lt.fin(); encre(L, tout, 1.3);
  }
  function* construitCristal(S, graine, p, avecSpirale, unique) {
    var q = debut(S, graine, 'cristal'), r = q.r, pick = q.pick, K = teintes(r, p), Tn = K.Tn, Cc = K.Cc;
    var N = pick([8, 8, 12, 12]), n0 = pick([6, 8, 8]), v2 = pick(['eclats', 'prismes']), clair = function (c) { return mix(c, BLANC, 0.3); };
    var Ls = quatre(q.u, q.k), L, i, ch, sombre = sombreDe(), dm = Math.PI / n0;

    // ── le cœur : une gemme taillée vue de dessus (table, étoile, losanges, couronne de facettes) ──
    L = Ls[0]; yield;
    var rt = 0.08, rs = 0.158, rg = 0.244;
    for (i = 0; i < n0; i++) {
      var a = i * TAU / n0, Vi = polP(rt, a), Vj = polP(rt, a + 2 * dm), Si = polP(rs, a + dm), Sm = polP(rs, a - dm), Gi = polP(rg, a), Gh = polP(rg, a + dm), Gj = polP(rg, a + 2 * dm);
      var c1 = Cc(i, n0, 0.1), c2 = Cc(i + 2, n0, 0.55);
      colorie(L, pPoly([Vi, Si, Gi]), { c: clair(c2), lw: 0.005, ang: 0.3, deborde: 0, lum: [(Vi[0] + Si[0] + Gi[0]) / 3, (Vi[1] + Si[1] + Gi[1]) / 3, 0.03] });
      colorie(L, pPoly([Vi, Gi, Sm]), { c: ombreDe(c2), lw: 0.005, ang: 1.4, deborde: 0 });
      colorie(L, pPoly([Si, Gi, Gh]), { c: ombreDe(c1), lw: 0.005, ang: 1.1, deborde: 0 });
      colorie(L, pPoly([Si, Gh, Gj]), { c: clair(c1), lw: 0.005, ang: 0.2, deborde: 0 });
      colorie(L, pPoly([Vi, Vj, Si]), { c: Cc(i + 4, n0, 0.8), lw: 0.005, ang: 0.8, deborde: 0, cache: 1 });
      encre(L, pPoly([Vi, Si, Gi, Sm]), 1.4); encre(L, pPoly([Si, Gi, Gh]), 1.2); encre(L, pPoly([Si, Gh, Gj]), 1.2); encre(L, pPoly([Vi, Vj, Si]), 1.4);
     yield; } yield;
    ch = polyReg(n0, rt, 0); yield; colorie(L, ch, { c: Tn(1), lw: 0.008, ang: 0.5, cache: 1, lum: [-0.02, -0.025, 0.05] }); yield; encre(L, ch, 2); yield;
    encre(L, polyReg(n0, rt * 0.55, dm), 1, 0.8); yield;
    encre(L, polyReg(2 * n0, rg, 0), 2); yield;
    gel(L, -0.014, -0.018, 0.009, BLANCGEL, 0.85); yield; gel(L, 0.02, 0.012, 0.004, BLANCGEL, 0.7); yield;
    bandeRonde(L, 0.249, 0.261, sombre, 1.5); yield;

    // ── deuxième couronne : une mosaïque de triangles en miroir (losanges en chevrons) ──
    L = Ls[1]; yield;
    var n1 = 2 * N;
    mosaique(L, [0.272, 0.345, 0.418, 0.492], n1, 0, function (ii, jj, s) {
      var c = (Math.floor(ii / 2) + jj) % 2 ? Cc(ii, n1, 0.3) : Tn(jj + 2);
      return s ? ombreDe(c) : clair(c);
    }); yield;

    // ── troisième couronne : de grands éclats taillés (quatre facettes) ou des prismes à trois faces, et des pointes derrière ──
    L = Ls[2]; yield;
    var w2 = largeur(0.64, N, 0.62);
    for (i = 0; i < N; i++) { tourne(L, (i + 0.5) * TAU / N, function () {
      var c = Cc(i, N, 0.55), P0 = [0.53, 0], P1 = [0.69, w2 * 0.62], P2 = [0.735, 0], P3 = [0.69, -w2 * 0.62];
      colorie(L, pPoly([P0, P1, P2]), { c: clair(c), lw: 0.005, ang: 0.3, deborde: 0 });
      colorie(L, pPoly([P0, P2, P3]), { c: ombreDe(c), lw: 0.005, ang: 1.3, deborde: 0 });
      encre(L, pPoly([P0, P1, P2, P3]), 1.6); trait(L, P0[0], 0, P2[0], 0, 0.9, 0.85);
    }); yield; } yield;
    for (i = 0; i < N; i++) { tourne(L, i * TAU / N, function () {
      var c = Cc(i, N), E0 = [0.505, 0], E1 = [0.56, w2], E2 = [0.7, w2 * 0.9], E3 = [0.775, 0], E4 = [0.7, -w2 * 0.9], E5 = [0.56, -w2], Mx = [0.62, 0];
      masque(L, pPoly([E0, E1, E2, E3, E4, E5]), 'nonzero', true);
      if (v2 === 'eclats') {
        colorie(L, pPoly([E0, E1, Mx]), { c: clair(c), lw: 0.006, ang: 0.2, deborde: 0, lum: [0.56, w2 * 0.4, 0.03] });
        colorie(L, pPoly([E1, E2, E3, Mx]), { c: c, lw: 0.006, ang: 0.9, deborde: 0 });
        colorie(L, pPoly([E0, Mx, E5]), { c: ombreDe(c), lw: 0.006, ang: 1.5, deborde: 0 });
        colorie(L, pPoly([Mx, E3, E4, E5]), { c: mix(ombreDe(c), sombre, 0.3), lw: 0.006, ang: 0.6, deborde: 0 });
        encre(L, pPoly([E0, E1, E2, E3, E4, E5]), 2); encre(L, chemin([E1, Mx, E5]), 1.1); encre(L, chemin([E0, Mx, E3]), 1.1);
      } else {
        colorie(L, pPoly([E0, E1, E2, E3]), { c: clair(c), lw: 0.006, ang: 0.3, deborde: 0, lum: [0.6, w2 * 0.45, 0.035] });
        colorie(L, pPoly([E0, E3, E4, E5]), { c: ombreDe(c), lw: 0.006, ang: 1.4, deborde: 0 });
        var tb = pPoly([[0.58, 0], [0.66, w2 * 0.42], [0.72, 0], [0.66, -w2 * 0.42]]);
        colorie(L, tb, { c: Cc(i + 3, N, 0.4), lw: 0.005, ang: 0.8, deborde: 0, cache: 1 });
        encre(L, pPoly([E0, E1, E2, E3, E4, E5]), 2); trait(L, E0[0], 0, E3[0], 0, 1, 0.85); encre(L, tb, 1.2);
      }
      gel(L, 0.788, 0, 0.0068, Cc(i + 2, N, 0.3), 0.96); gel(L, 0.786, -0.002, 0.0021, BLANCGEL, 0.85);
    }); yield; } yield;

    // ── le bord : une mosaïque plus fine, puis des dents taillées ──
    L = Ls[3]; yield;
    var n3 = 4 * N;
    mosaique(L, [0.8, 0.862, 0.922], n3, 0, function (ii, jj, s) {
      var c = (ii + jj) % 4 < 2 ? Cc(ii, n3, 0.2) : Tn(jj + 5);
      return s ? ombreDe(c) : clair(c);
    }); yield;
    for (i = 0; i < n3; i++) { tourne(L, (i + 0.5) * TAU / n3, function () {
      var hw = 0.922 * Math.sin(Math.PI / n3) * 0.98;
      facettes(L, 0.922, 0.95, Math.atan2(hw * 0.6, 0.95), 0.99, Cc(i, n3, 0.6), ombreDe(Cc(i, n3, 0.6)), 1.3);
    }); yield; } yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'cristal', [rt, rs, rg, 0.272, 0.345, 0.418, 0.492, 0.505, 0.775, 0.8, 0.862, 0.922]);
  }

  // ───────────── les vrais mandalas (12-12, demande d'Edouard : « tes styles ne ressemblent pas à de vrais mandalas ») ─────────────
  // Quatre styles faits comme les mandalas qu'on dessine et qu'on peint vraiment : beaucoup de couronnes, un motif différent
  // à chacune, une symétrie d'ordre 8, 12 ou 16, des cernes d'épaisseurs variées, des points, des perles, des nervures.
  //   Tibétain : le palais carré à quatre portes en T, ses murs aux cinq couleurs, les quartiers aux couleurs des directions,
  //              le lotus au cœur, les anneaux de pétales, de vajras, de flammes, l'anneau d'or à volutes ; encre d'or, papier nuit.
  //   Rangoli :  des aplats francs cernés d'un trait sombre : pétales pointus, gouttes cachemire, bandes à rayures, éventails.
  //   Henné :    le dessin à l'encre fine (brune sur crème, noire sur blanc) : pétales festonnés, volutes, coquilles, gouttes,
  //              des zones pleines d'encre, et une seule couleur d'accent.
  //   Joyau :    des couronnes de pétales pointus à nervures, des bordures de perles, les couleurs qui alternent de couronne
  //              en couronne, plus foncées à la base, et une pierre au centre.
  // Chaque couronne est dessinée une seule fois (quatre calques qui tournent) et les formes d'une même couleur sont coloriées
  // d'un seul geste : construire reste rapide, l'animation ne redessine rien.
  PAP.nuit = { fond: [17, 21, 52], encre: [236, 200, 124], ea: 0.96, dens: 1.5, k: 1.5, clair: false, guide: [210, 186, 140] };
  var PAPF = { tibetain: ['nuit'], rangoli: ['blanc', 'creme', 'blanc'], henne: ['creme', 'blanc', 'creme'], joyau: ['blanc', 'blanc', 'noir'] };
  var ORV = [214, 168, 72], ORC = [250, 222, 150], ORF = [96, 62, 20];
  function vDebut(S, graine, fam) {      // le crayon du premier tour (celui qu'Edouard aime), un peu plus fin : les formes sont plus petites
    var q = debut(S, graine, fam); CR.z *= 0.8; return q;
  }
  function vDist(a, b) { return 0.3 * (a[0] - b[0]) * (a[0] - b[0]) + 0.59 * (a[1] - b[1]) * (a[1] - b[1]) + 0.11 * (a[2] - b[2]) * (a[2] - b[2]); }
  function vProche(p, cible, sauf) {      // la couleur choisie la plus proche d'une couleur voulue (sauf celles déjà prises, s'il en reste)
    var best = null, bd = Infinity;
    p.teintes.forEach(function (c) { if (sauf && sauf.indexOf(c) >= 0 && p.teintes.length > sauf.length) return; var d = vDist(c, cible); if (d < bd) { bd = d; best = c; } });
    return best || p.teintes[0];
  }
  function vClair(c, t) { return mix(c, BLANC, t == null ? 0.45 : t); }
  function vFonce(c, t) { return mix(c, fonce(c), t == null ? 0.6 : t); }

  // ── un tracé dans le repère d'une branche (x le long du rayon, y en travers), tourné de a ; plusieurs branches dans un seul tracé ──
  function vB(a) {
    var c = 1, s = 0, P = new Path2D(), b;
    function X(x, y) { return x * c - y * s; } function Y(x, y) { return x * s + y * c; }
    b = {
      p: P, a: 0,
      tourne: function (a2) { b.a = a2; c = Math.cos(a2); s = Math.sin(a2); return b; },
      m: function (x, y) { P.moveTo(X(x, y), Y(x, y)); return b; },
      l: function (x, y) { P.lineTo(X(x, y), Y(x, y)); return b; },
      c: function (x1, y1, x2, y2, x, y) { P.bezierCurveTo(X(x1, y1), Y(x1, y1), X(x2, y2), Y(x2, y2), X(x, y), Y(x, y)); return b; },
      q: function (x1, y1, x, y) { P.quadraticCurveTo(X(x1, y1), Y(x1, y1), X(x, y), Y(x, y)); return b; },
      arc: function (x, y, rr, a0, a1, ccw) { P.arc(X(x, y), Y(x, y), rr, a0 + b.a, a1 + b.a, !!ccw); return b; },
      rond: function (x, y, rr) { var X0 = X(x, y), Y0 = Y(x, y); P.moveTo(X0 + rr, Y0); P.arc(X0, Y0, rr, 0, TAU); return b; },
      pts: function (t, ferme) { b.m(t[0][0], t[0][1]); for (var i = 1; i < t.length; i++) b.l(t[i][0], t[i][1]); if (ferme) P.closePath(); return b; },
      z: function () { P.closePath(); return b; }
    };
    return b.tourne(a || 0);
  }
  // ── les formes (base vers le centre en r0, pointe vers le bord en r1) ──
  function fPetale(b, r0, r1, wb, w, k) {  // pétale pointu à base large ; k : la pointe (1 ronde, 0 effilée)
    var L = r1 - r0; k = k == null ? 0.5 : k;
    b.m(r0, -wb).c(r0 + 0.12 * L, -wb - (w - wb) * 0.9, r0 + 0.28 * L, -w, r0 + 0.46 * L, -w)
     .c(r0 + 0.66 * L, -w, r0 + 0.86 * L, -w * 0.5 * k, r1, 0)
     .c(r0 + 0.86 * L, w * 0.5 * k, r0 + 0.66 * L, w, r0 + 0.46 * L, w)
     .c(r0 + 0.28 * L, w, r0 + 0.12 * L, wb + (w - wb) * 0.9, r0, wb).z();
  }
  function fRond(b, r0, r1, wb, w) {      // pétale arrondi, feston
    var L = r1 - r0;
    b.m(r0, -wb).c(r0 + 0.2 * L, -w, r0 + 0.55 * L, -w * 1.04, r0 + 0.8 * L, -w * 0.82)
     .c(r0 + 0.96 * L, -w * 0.58, r1, -w * 0.28, r1, 0)
     .c(r1, w * 0.28, r0 + 0.96 * L, w * 0.58, r0 + 0.8 * L, w * 0.82)
     .c(r0 + 0.55 * L, w * 1.04, r0 + 0.2 * L, w, r0, wb).z();
  }
  function fGoutte(b, r0, r1, w) {         // goutte : ronde vers r0, pointue en r1
    var R = Math.min(w, (r1 - r0) * 0.42), cx = r0 + R;
    b.m(r1, 0).c(r1 - (r1 - cx) * 0.5, R * 0.42, cx + R * 0.75, R, cx, R).arc(cx, 0, R, Math.PI / 2, 3 * Math.PI / 2)
     .c(cx + R * 0.75, -R, r1 - (r1 - cx) * 0.5, -R * 0.42, r1, 0).z();
  }
  function fGoutteI(b, r0, r1, w) {        // goutte renversée : pointue en r0, ronde vers r1
    var R = Math.min(w, (r1 - r0) * 0.42), cx = r1 - R;
    b.m(r0, 0).c(r0 + (cx - r0) * 0.5, R * 0.42, cx - R * 0.75, R, cx, R).arc(cx, 0, R, Math.PI / 2, -Math.PI / 2, true)
     .c(cx - R * 0.75, -R, r0 + (cx - r0) * 0.5, -R * 0.42, r0, 0).z();
  }
  function fCachemire(b, r0, r1, w, sd) {  // goutte cachemire : un corps rond vers r0, la pointe qui se recourbe sur le côté sd
    var R = w, cx = r0 + R, L = r1 - cx, s = sd || 1;
    b.m(r1, s * 0.75 * w).c(r1 - 0.15 * L, s * 1.15 * w, cx + 0.55 * L, s * 1.05 * w, cx, s * R)
     .arc(cx, 0, R, s > 0 ? Math.PI / 2 : -Math.PI / 2, s > 0 ? 3 * Math.PI / 2 : Math.PI / 2, s < 0)
     .c(cx + 0.5 * L, -s * R, r1 - 0.3 * L, -s * 0.2 * w, r1, s * 0.75 * w).z();
  }
  function fCoquille(b, r0, r1, w) {       // coquille, éventail : un secteur posé sur sa pointe en r0
    var L = r1 - r0, t = Math.atan2(w, L);
    b.m(r0, 0).l(r0 + L * Math.cos(t), -L * Math.sin(t)).arc(r0, 0, L, -t, t).z();
  }
  function fFeuille(b, r0, r1, w) {        // feuille : pointue aux deux bouts
    var L = r1 - r0;
    b.m(r0, 0).c(r0 + 0.25 * L, w * 1.2, r0 + 0.7 * L, w, r1, 0).c(r0 + 0.7 * L, -w, r0 + 0.25 * L, -w * 1.2, r0, 0).z();
  }
  function fFlamme(b, r0, r1, hw, ond) {   // flamme : base large, pointe effilée qui ondule
    var h = [], d = [], n = 16, i;
    for (i = 0; i <= n; i++) {
      var t = i / n, x = r0 + (r1 - r0) * t, yc = ond * hw * 0.9 * Math.sin(Math.PI * 1.5 * t) * t, e = hw * Math.pow(1 - t, 0.85) * (0.85 + 0.25 * Math.sin(Math.PI * t));
      h.push([x, yc + e]); d.push([x, yc - e]);
    }
    b.pts(h.concat(d.reverse()), true);
  }
  function petalePts(r0, r1, wb, w, k, n) {  // des points le long du bord d'un pétale pointu (pour les rangs de perles qui le bordent)
    var L = r1 - r0, t = [], i, B3 = function (p0, p1, p2, p3, u2) { var v = 1 - u2; return v * v * v * p0 + 3 * v * v * u2 * p1 + 3 * v * u2 * u2 * p2 + u2 * u2 * u2 * p3; };
    var S1 = [[r0, -wb], [r0 + 0.12 * L, -wb - (w - wb) * 0.9], [r0 + 0.28 * L, -w], [r0 + 0.46 * L, -w]];
    var S2 = [[r0 + 0.46 * L, -w], [r0 + 0.66 * L, -w], [r0 + 0.86 * L, -w * 0.5 * k], [r1, 0]];
    for (i = 1; i <= n; i++) {
      var f = i / (n + 1) * 2, Sg = f < 1 ? S1 : S2, g = f < 1 ? f : f - 1;
      var x = B3(Sg[0][0], Sg[1][0], Sg[2][0], Sg[3][0], g), y = B3(Sg[0][1], Sg[1][1], Sg[2][1], Sg[3][1], g);
      t.push([x, y]); t.push([x, -y]);
    }
    return t;
  }
  // ── poser une couronne : n formes autour du centre, coloriées par couleur d'un seul geste ──
  function* vCouronne(L, n, dec, forme, coul, o) {   // o.c2(i) : une deuxième couleur fondue vers o.vers ('base' ou 'pointe'), entre o.r0 et o.r1 ;
    o = o || {}; yield;                                     // o.lum : un reflet [x, y, rayon] dans chaque forme
    var gr = {}, ordre = [], tout = vB(0), i, j = 0, pinceau = TECH === 'peinture';
    for (i = 0; i < n; i++) {
      var a = (i + (dec || 0)) * TAU / n, c = coul ? coul(i) : null, c2 = c && o.c2 ? o.c2(i) : null;
      tout.tourne(a); yield; forme(tout, i); yield;
      if (c) {
        var k = c + '|' + c2;
        if (!gr[k]) { gr[k] = { b: vB(0), c: c, c2: c2, an: [], ps: [] }; yield; ordre.push(k); yield; }
        if (pinceau) { var bi = vB(0).tourne(a); forme(bi, i); yield; gr[k].ps.push(bi.p); yield; }   // la peinture : chaque forme à part
        else { gr[k].b.tourne(a); yield; forme(gr[k].b, i); yield; }
        gr[k].an.push(a); yield;
      }
    }
    if (o.cache) masque(L, tout.p, 'nonzero', o.cache === 2);
    for (var io = 0; io < ordre.length; io++) {
      var g = gr[ordre[io]], an = (o.ang == null ? 0.5 : o.ang) + 0.7 * j++;
      if (pinceau) {                     // les coups de pinceau suivent chaque forme, de la base vers la pointe
        for (var m = 0; m < g.ps.length; m++) {
          var P = g.ps[m], am = g.an[m];
          colorie(L, P, { c: g.c, lw: o.lw == null ? 0.006 : o.lw, ang: am, deborde: o.deborde == null ? 0 : o.deborde, regle: o.regle, clip: o.clip }); yield;
          if (g.c2) vDeg(L, P, g.c2, o.r0, o.r1, o.vers, am);
          if (o.lum) vLum(L, P, [am], o.lum, g.c);
        }
        continue;
      }
      colorie(L, g.b.p, { c: g.c, lw: o.lw == null ? 0.006 : o.lw, ang: an, deborde: o.deborde == null ? 0 : o.deborde, regle: o.regle, clip: o.clip }); yield;
      if (g.c2) vDeg(L, g.b.p, g.c2, o.r0, o.r1, o.vers, an);
      if (o.lum) vLum(L, g.b.p, g.an, o.lum, g.c);
    }
    return tout.p;
  }
  function vDeg(L, P, c2, r0, r1, vers, ang) {   // la deuxième couleur, en trois passages de plus en plus larges depuis la base (ou la pointe)
    var x = L.c, Lr = r1 - r0;
    x.save(); x.clip(P);
    x.fillStyle = motifR(x, tuileC(c2, CR.P.dens), CR.z * 0.96 * zTech(), angDeg(ang), CR.rt);
    [[0.36, 0.6], [0.52, 0.42], [0.7, 0.26]].forEach(function (q) {
      x.globalAlpha = q[1];
      x.fill(vers === 'pointe' ? anneauP(r1 - Lr * q[0], r1 + 0.02) : anneauP(Math.max(0, r0 - 0.02), r0 + Lr * q[0]), 'evenodd');
    });
    x.restore();
  }
  function vLum(L, P, angles, lum, c) {  // un reflet dans chaque forme : moins de crayon sur papier clair, un voile clair sur papier sombre
    var x = L.c, rr = lum[2], cl = mix(c, BLANC, 0.5);
    x.save(); x.clip(P);
    if (TECH === 'peinture') {           // la peinture : une touche plus claire, en coups de pinceau dans le sens de la forme
      angles.forEach(function (a) { var ca = Math.cos(a), sa = Math.sin(a); toucheClaire(x, lum[0] * ca - lum[1] * sa, lum[0] * sa + lum[1] * ca, rr, c, a, CR.rt); });
      x.restore(); return;
    }
    var dx = eclaircit(); if (dx) x.globalCompositeOperation = 'destination-out';
    angles.forEach(function (a) {
      var ca = Math.cos(a), sa = Math.sin(a), cx = lum[0] * ca - lum[1] * sa, cy = lum[0] * sa + lum[1] * ca, gr = x.createRadialGradient(cx, cy, 0, cx, cy, rr);
      if (dx) { gr.addColorStop(0, 'rgba(0,0,0,.5)'); gr.addColorStop(0.55, 'rgba(0,0,0,.24)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); }
      else { gr.addColorStop(0, rgba(cl, 0.6)); gr.addColorStop(0.55, rgba(cl, 0.28)); gr.addColorStop(1, rgba(cl, 0)); }
      x.fillStyle = gr; x.fillRect(cx - rr, cy - rr, 2 * rr, 2 * rr);
    });
    x.restore();
  }
  function vTrace(n, dec, f) { var b = vB(0); for (var i = 0; i < n; i++) { b.tourne((i + (dec || 0)) * TAU / n); f(b, i); } return b.p; }
  function vSemis(L, n, dec, pts, rr, c, a) {   // les mêmes points dans chaque branche, d'un seul geste (encre, couleur ou blanc)
    var P = new Path2D(), i, j;
    for (i = 0; i < n; i++) {
      var t = (i + (dec || 0)) * TAU / n, ca = Math.cos(t), sa = Math.sin(t);
      for (j = 0; j < pts.length; j++) {
        var q = pts[j][2] || rr, x = pts[j][0] * ca - pts[j][1] * sa, y = pts[j][0] * sa + pts[j][1] * ca;
        P.moveTo(x + q, y); P.arc(x, y, q, 0, TAU);
      }
    }
    L.t.fillStyle = rgba(c || CR.P.encre, (a == null ? 1 : a) * (c ? 1 : CR.P.ea)); L.t.fill(P);
  }
  function vPoints(L, r, n, rr, c, a, dec) { vSemis(L, n, dec, [[r, 0]], rr, c, a); }
  function vBande(L, r0, r1, c, w0, w1) {   // un anneau colorié entre deux cercles d'encre
    colorie(L, anneauP(r0, r1), { c: c, lw: 0, ang: 0.3, regle: 'evenodd', deborde: 0, cache: 1 });
    encre(L, cercleP(r0), w0 == null ? 1.4 : w0); encre(L, cercleP(r1), w1 == null ? 1.4 : w1);
  }
  function vRayures(L, P, c, w) {           // des rayures de couleur posées au crayon (elles prennent le grain avec le coloriage)
    var x = L.c; x.save(); x.strokeStyle = rgba(c, 0.92); x.lineWidth = w; x.stroke(P); x.restore();
  }
  function vNoir(L, P, c, regle) { L.t.fillStyle = rgba(c || CR.P.encre, CR.P.ea); L.t.fill(P, regle || 'nonzero'); }   // une zone pleine d'encre
  function vVeine(b, r0, r1, nv, lg) {     // une nervure : le trait du milieu et ses petites barbes
    b.m(r0, 0).l(r1, 0);
    for (var i = 1; i <= nv; i++) { var x = r0 + (r1 - r0) * i / (nv + 1), e = lg * (1 - 0.5 * i / (nv + 1)); b.m(x, 0).l(x + e * 0.8, e); b.m(x, 0).l(x + e * 0.8, -e); }
  }
  function vRemap(a, b, a0, b0) { var s = (b - a) / (b0 - a0), R = function (v) { return a + (v - a0) * s; }; R.s = s; return R; }
  function vCompte(N, c0, a, b, a0, b0) { return N * Math.max(1, Math.min(2, Math.round(c0 * (a + b) / (a0 + b0) + 0.15))); }   // plus de formes plus loin du centre
  function vMelange(r, l) { l = l.slice(); for (var i = l.length - 1; i > 0; i--) { var j = Math.floor(r() * (i + 1)), x = l[i]; l[i] = l[j]; l[j] = x; } return l; }
  function vEclats(L, n, dec, pts, rr) { vSemis(L, n, dec, pts, rr, BLANCGEL, 0.85); }   // petits points blancs, reflets

  // ── Joyau : couronnes de pétales pointus à nervures, bordures de perles, une pierre au centre ──
  function vFenetre(p, r, m) {           // m couleurs voisines dans l'ordre des teintes (sans les très claires s'il en reste assez)
    var O = p.ordre.filter(function (c) { return tsl(c)[2] <= 0.8; }); if (O.length < 2) O = p.ordre;
    var n = O.length, d0 = Math.floor(r() * n), sd = r() < 0.5 ? 1 : -1, W = [];
    m = Math.min(n, m); for (var i = 0; i < m; i++) W.push(O[(((d0 + sd * i) % n) + n) % n]);
    return W;
  }
  function* construitJoyau(S, graine, p, avecSpirale, unique) {
    // des rangs de pétales pointus qui se chevauchent comme des écailles (le rang du dedans couvre la base du rang du dehors),
    // chacun avec son détail (pétale intérieur, goutte, nervure, cœur d'encre à points blancs, rayures), sur un fond pâle ou sombre
    var q = vDebut(S, graine, 'joyau'), r = q.r, pick = q.pick;
    var N = pick([12, 12, 16]), W = vFenetre(p, r, pick([3, 4, 4])), m = W.length, j0 = Math.floor(r() * 7);
    var Cj = function (j) { return W[((j % m) + m) % m]; }, pierre = vProche(p, [34, 182, 178]), clair = CR.P.clair;
    var pale = function (c) { return clair ? vClair(c, 0.82) : mix(c, CR.P.fond, 0.62); };
    var base = function (c) { return vFonce(c, 0.55); }, voisin = function (c) { var j = W.indexOf(c); return vClair(j < 0 ? c : Cj(j + 1), 0.3); };
    var Ls = [deuxCouches(0.25, q.u, q.k), deuxCouches(0.5, q.u, q.k), deuxCouches(0.775, q.u, q.k), deuxCouches(1.02, q.u, q.k)];
    var couronneF = function* (L2, nn, dec, forme, c, r0, r1, ang) {   // la forme entière, la pointe fondue vers la couleur voisine,
      var b = vB(0), an = [], k;                                     // la base appuyée deux fois, un reflet au milieu
      for (k = 0; k < nn; k++) { an.push((k + dec) * TAU / nn); yield; b.tourne(an[k]); yield; forme(b, k); yield; }
      masque(L2, b.p, 'nonzero', true); yield;
      colorie(L2, b.p, { c: c, lw: 0.006, ang: ang, deborde: 0 }); yield;
      vDeg(L2, b.p, voisin(c), r0, r1, 'pointe', ang); yield;
      colorie(L2, b.p, { c: base(c), lw: 0, ang: ang + 0.25, deborde: 0, clip: anneauP(0, r0 + 0.42 * (r1 - r0)) }); yield;
      colorie(L2, b.p, { c: base(c), lw: 0, ang: ang - 0.2, deborde: 0, clip: anneauP(0, r0 + 0.2 * (r1 - r0)) }); yield;
      vLum(L2, b.p, an, [r0 + 0.6 * (r1 - r0), 0, (r1 - r0) * 0.2], c); yield;
      return b.p;
    };
    var detail = function* (L2, o, wb, w, jc) {   // ce qu'il y a dans chaque pétale d'un rang
      var n = o.n, d = o.dec, r0 = o.r0, r1 = o.r1, k = o.k, Lr = r1 - r0, Pi;
      if (o.det === 'double' || o.det === 'triple') {
        Pi = vTrace(n, d, function (b) { fPetale(b, r0 + 0.1 * Lr, r1 - 0.09 * Lr, wb * 0.6, w * 0.58, k); }); yield;
        colorie(L2, Pi, { c: vClair(Cj(jc), 0.62), lw: 0.004, ang: 0.6, deborde: 0, cache: 1 }); yield; encre(L2, Pi, 0.9); yield;
        if (o.det === 'triple') {
          Pi = vTrace(n, d, function (b) { fPetale(b, r0 + 0.2 * Lr, r1 - 0.24 * Lr, wb * 0.3, w * 0.28, k); }); yield;
          colorie(L2, Pi, { c: Cj(jc + 2), lw: 0.004, ang: 0.2, deborde: 0, cache: 1 }); yield; encre(L2, Pi, 0.8); yield;
        } else encre(L2, vTrace(n, d, function (b) { vVeine(b, r0 + 0.2 * Lr, r1 - 0.2 * Lr, 3, w * 0.22); }), 0.7, 0.9);
      } else if (o.det === 'goutte') {
        Pi = vTrace(n, d, function (b) { fGoutte(b, r0 + 0.16 * Lr, r1 - 0.12 * Lr, w * 0.3); }); yield;
        colorie(L2, Pi, { c: Cj(jc + 1), lw: 0.004, ang: 1.1, deborde: 0, cache: 1 }); yield; encre(L2, Pi, 1); yield;
        vEclats(L2, n, d, [[r0 + 0.16 * Lr + Math.min(w * 0.3, 0.72 * Lr * 0.42) * 0.8, 0]], Math.max(0.0028, w * 0.07)); yield;
      } else if (o.det === 'noir') {
        Pi = vTrace(n, d, function (b) { fPetale(b, r0 + 0.1 * Lr, r1 - 0.13 * Lr, wb * 0.42, w * 0.4, k); }); yield;
        vNoir(L2, Pi); yield;
        vSemis(L2, n, d, [[r0 + 0.24 * Lr, 0, 0.0042], [r0 + 0.4 * Lr, 0, 0.0036], [r0 + 0.55 * Lr, 0, 0.003], [r0 + 0.68 * Lr, 0, 0.0024]], 0, BLANCGEL, 0.95); yield;
      } else if (o.det === 'rayures') {
        encre(L2, vTrace(n, d, function (b) { fPetale(b, r0, r1 - 0.13 * Lr, wb * 0.74, w * 0.72, k); fPetale(b, r0, r1 - 0.28 * Lr, wb * 0.48, w * 0.45, k); }), 0.85); yield;
        vEclats(L2, n, d, [[r1 - 0.2 * Lr, 0]], 0.0034); yield;
      } else encre(L2, vTrace(n, d, function (b) { vVeine(b, r0 + 0.08 * Lr, r1 - 0.1 * Lr, 4, w * 0.34); }), 0.75, 0.9);
    };
    var rang = function* (L2, o) {                 // un rang : n pétales entre r0 et r1, tournés de dec (en demi-pas)
      var wb = largeur(o.r0, o.n, o.fb || 0.96), w = largeur(o.r0 + 0.42 * (o.r1 - o.r0), o.n, o.fw || 0.95), jc = o.j;
      var P = yield* couronneF(L2, o.n, o.dec, function (b) { fPetale(b, o.r0, o.r1, wb, w, o.k); }, Cj(jc), o.r0, o.r1, 0.3 + 0.9 * r());
      encre(L2, P, o.ep || 1.8); yield;
      yield* detail(L2, o, wb, w, jc); yield;
      if (o.perles) vSemis(L2, o.n, o.dec, petalePts(o.r0, o.r1 + 0.011, wb, w + 0.01, o.k, o.perles), 0.0029);
    };
    var DETS = ['double', 'goutte', 'nervure', 'noir', 'triple', 'rayures'];
    var dets = DETS.slice().sort(function () { return r() - 0.5; });   // chaque rang a son détail, rarement deux fois le même
    var nd = 0, det = function () { return dets[nd++ % dets.length]; };
    var fond = function (L2, a, b, mode, c) {     // le fond d'une couronne : rien, pâle ou sombre (avec des points blancs dans les creux)
      if (mode === 'pale') colorie(L2, anneauP(a, b), { c: pale(c), lw: 0, ang: r() * 3, regle: 'evenodd', deborde: 0 });
      else if (mode === 'sombre') vNoir(L2, anneauP(a, b), clair ? vFonce(sombre, 0.75) : mix(sombre, CR.P.fond, 0.5), 'evenodd');
    };
    var sombre = p.teintes.reduce(function (s, c) { return tsl(c)[2] < tsl(s)[2] ? c : s; }, p.teintes[0]);
    var modes = [pick(['pale', 'pale', 'sombre']), pick(['pale', 'sombre', 'rien']), pick(['pale', 'pale', 'rien'])];
    if (!clair) modes = ['rien', 'rien', 'rien']; yield;              // sur papier noir, le papier fait le fond sombre
    var points = function (i) { return modes[i] === 'sombre' || !clair; };   // des points blancs dans les creux
    var k1 = pick([0.35, 0.5, 0.65]), L, n, k2;

    // ── calque 3 (le bord) : deux rangs de grands pétales, perles au bout, des points blancs dans les creux ──
    L = Ls[3]; yield; n = 2 * N; yield;
    fond(L, 0.777, 0.94, modes[0], Cj(j0 + 3)); yield; if (modes[0] !== 'rien') encre(L, cercleP(0.94), 1.4); yield;
    yield* rang(L, { r0: 0.825, r1: 0.972, n: n, dec: 0, k: k1, fw: 0.72, j: j0, det: det(), perles: 7, ep: 2 }); yield;
    yield* rang(L, { r0: 0.777, r1: 0.91, n: n, dec: 0.5, k: k1, fw: 0.86, j: j0 + 1, det: det(), ep: 1.8 }); yield;
    perles(L, cercleDe(0.981, n, 0), 0.0092, function () { return Cj(j0 + 2); }, 1.1); yield;
    if (points(0)) vSemis(L, n, 0.5, [[0.922, 0, 0.0042]], 0, BLANCGEL, 0.95); yield;
    vBande(L, 0.758, 0.777, Cj(j0 + 2), 1.3, 1.6); yield; vPoints(L, 0.7675, 3 * N, 0.0031, BLANCGEL, 0.9); yield;

    // ── calque 2 : trois rangs qui se chevauchent ──
    L = Ls[2]; yield; k2 = pick([0.3, 0.45, 0.6]); yield;
    fond(L, 0.497, 0.758, modes[1], Cj(j0)); yield;
    yield* rang(L, { r0: 0.6, r1: 0.752, n: n, dec: 0, k: k2, fw: 0.74, j: j0 + 2, det: det(), perles: 6, ep: 1.9 }); yield;
    yield* rang(L, { r0: 0.54, r1: 0.69, n: n, dec: 0.5, k: k2, fw: 0.88, j: j0 + 3, det: det(), ep: 1.7 }); yield;
    yield* rang(L, { r0: 0.497, r1: 0.6, n: n, dec: 0, k: k2, fw: 0.96, j: j0 + 1, det: 'nervure', ep: 1.5 }); yield;
    if (points(1)) vSemis(L, n, 0.5, [[0.715, 0, 0.0042], [0.735, 0, 0.003]], 0, BLANCGEL, 0.95); yield;
    vBande(L, 0.478, 0.497, vFonce(Cj(j0 + 3), 0.4), 1.3, 1.5); yield; vPoints(L, 0.4875, 4 * N, 0.0027, BLANCGEL, 0.9); yield;

    // ── calque 1 : deux rangs de pétales plus larges ──
    L = Ls[1]; yield;
    fond(L, 0.25, 0.478, modes[2], Cj(j0 + 1)); yield;
    yield* rang(L, { r0: 0.33, r1: 0.474, n: N, dec: 0.5, k: 0.45, fw: 0.78, j: j0, det: det(), perles: 6, ep: 1.9 }); yield;
    yield* rang(L, { r0: 0.25, r1: 0.42, n: N, dec: 0, k: 0.4, fw: 0.98, j: j0 + 2, det: det(), ep: 1.9 }); yield;
    vBande(L, 0.232, 0.25, vFonce(Cj(j0 + 1), 0.4), 1.3, 1.6); yield; vPoints(L, 0.241, 3 * N, 0.0027, BLANCGEL, 0.9); yield;

    // ── calque 0 (le cœur) : deux rangs de petits pétales, un anneau de points, la pierre ──
    L = Ls[0]; yield;
    var n0 = N > 12 ? N / 2 : N;
    yield* rang(L, { r0: 0.13, r1: 0.232, n: 2 * n0, dec: 0, k: 0.4, fw: 0.86, j: j0 + 3, det: 'nervure', ep: 1.4 }); yield;
    yield* rang(L, { r0: 0.056, r1: 0.172, n: n0, dec: 0.5, k: 0.55, fw: 0.96, j: j0 + 1, det: pick(['double', 'goutte', 'noir']), ep: 1.6 }); yield;
    var P = cercleP(0.056); colorie(L, P, { c: clair ? [252, 250, 244] : [40, 36, 46], lw: 0, deborde: 0, cache: 2 }); yield; encre(L, P, 1.3); yield;
    vPoints(L, 0.048, 2 * n0, 0.0032, null, 1); yield;
    P = cercleP(0.038); yield; colorie(L, P, { c: pierre, lw: 0.012, ang: 0.6, deborde: 0, cache: 2, lum: [-0.012, -0.013, 0.03] }); yield; encre(L, P, 2); yield;
    gel(L, -0.012, -0.013, 0.011, BLANCGEL, 0.75); yield; gel(L, 0.013, 0.012, 0.004, BLANCGEL, 0.6); yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'joyau', [0.038, 0.056, 0.13, 0.241, 0.4875, 0.7675, 0.981]);
  }

  // ── Rangoli : aplats francs cernés de sombre, pétales pointus, cachemire, bandes à rayures, éventails ──
  // Trois couronnes (ogives, éventails et festons, lobes à cachemire) qui changent de place d'un mandala à l'autre.
  function* construitRangoli(S, graine, p, avecSpirale, unique) {
    var q = vDebut(S, graine, 'rangoli'), r = q.r, pick = q.pick;
    var N = pick([8, 8, 12, 12, 16]), R1 = vProche(p, [214, 40, 44]), T = vProche(p, [30, 162, 160], [R1]), Or = vProche(p, [246, 140, 30], [R1, T]);
    var rl = [R1, T, Or], pm = pick([[0, 1, 2], [1, 0, 2], [0, 2, 1], [2, 1, 0], [1, 2, 0]]);   // qui joue quel rôle
    R1 = rl[pm[0]]; yield; T = rl[pm[1]]; yield; Or = rl[pm[2]]; yield;
    var Y = vProche(p, [246, 210, 70], [R1, T, Or]), CRM = CR.P.clair ? [244, 226, 186] : [226, 206, 166], enc = CR.P.encre;
    var Ls = [deuxCouches(0.27, q.u, q.k), deuxCouches(0.51, q.u, q.k), deuxCouches(0.78, q.u, q.k), deuxCouches(1.02, q.u, q.k)], L, P, wb, w;
    var o1 = { lw: 0.007, ang: 0.5 };
    var mOgives = function* (L, a, b) {          // pétales en ogive (pétale intérieur, goutte), feuilles entre eux, une bande jaune dessous
      var R = vRemap(a, b, 0.755, 0.988), n = vCompte(N, 2, a, b, 0.755, 0.988), wb = largeur(R(0.775), n, 1.0), w = largeur(R(0.85), n, 0.98), P;
      P = yield* vCouronne(L, n, 0.5, function (bb) { fFeuille(bb, R(0.79), R(0.955), largeur(R(0.86), n, 0.42)); }, function () { return T; }, o1); yield;
      encre(L, P, 1.6); yield; encre(L, vTrace(n, 0.5, function (bb) { bb.m(R(0.8), 0).l(R(0.94), 0); }), 0.8, 0.9); yield;
      P = yield* vCouronne(L, n, 0, function (bb) { fPetale(bb, R(0.775), R(0.975), wb, w, 0.12); }, function () { return R1; }, { lw: 0.008, ang: 0.4, cache: 2 }); yield;
      encre(L, P, 2.2); yield;
      P = vTrace(n, 0, function (bb) { fPetale(bb, R(0.795), R(0.93), wb * 0.66, w * 0.62, 0.12); }); yield;
      colorie(L, P, { c: Or, lw: 0.005, ang: 1.2, deborde: 0, cache: 1 }); yield; encre(L, P, 1.3); yield;
      P = vTrace(n, 0, function (bb) { fGoutte(bb, R(0.81), R(0.905), w * 0.3); }); yield;
      colorie(L, P, { c: T, lw: 0.004, ang: 0.2, deborde: 0, cache: 1 }); yield; encre(L, P, 1.1); yield;
      vSemis(L, n, 0, [[R(0.835), 0]], 0.0048, CRM, 1); yield;
      vSemis(L, n, 0, [[R(0.988), 0]], 0.0055); yield;
      vBande(L, a, R(0.775), Y, 1.4, 1.8); yield;
      vPoints(L, R(0.765), 2 * n, 0.0034, enc, 1, 0.5); yield;
    };
    var mEventails = function* (L, a, b) {       // un fond pâle, grandes ogives à éventail, devant elles les festons crème à rayures
      var R = vRemap(a, b, 0.475, 0.757), s = R.s, n = vCompte(N, 1, a, b, 0.475, 0.757), wb, w, P;
      colorie(L, anneauP(R(0.497), R(0.757)), { c: CR.P.clair ? vClair(Y, 0.72) : mix(Y, CR.P.fond, 0.5), lw: 0, ang: 0.3, regle: 'evenodd', deborde: 0 }); yield;
      wb = largeur(R(0.495), n, 0.98); yield; w = largeur(R(0.62), n, 0.98); yield;
      P = yield* vCouronne(L, n, 0.5, function (bb) { fPetale(bb, R(0.495), R(0.755), wb, w, 0.12); }, function () { return Or; }, { lw: 0.008, ang: 0.7 }); yield;
      encre(L, P, 2.2); yield;
      var f0 = R(0.62), fl = 0.11 * s, ov = Math.min(0.085, 0.8 * w / fl / 5);
      encre(L, vTrace(n, 0.5, function (bb) { for (var k = -5; k <= 5; k++) { var t2 = k * ov; bb.m(f0, 0).l(f0 + fl * Math.cos(t2), fl * Math.sin(t2)); } }), 0.9, 0.9); yield;
      P = vTrace(n, 0.5, function (bb) { fGoutte(bb, R(0.6), R(0.735), w * 0.2); }); yield;
      colorie(L, P, { c: T, lw: 0.004, ang: 0.3, deborde: 0, cache: 1 }); yield; encre(L, P, 1.2); yield;
      vSemis(L, n, 0.5, [[R(0.625), 0]], 0.006, CRM, 1); yield;
      wb = largeur(R(0.495), 2 * n, 0.98); yield; w = largeur(R(0.56), 2 * n, 0.98); yield;
      P = vTrace(2 * n, 0, function (bb) { fRond(bb, R(0.495), R(0.64), wb, w); }); yield;
      colorie(L, P, { c: CRM, lw: 0.005, ang: 0.4, deborde: 0, cache: 2 }); yield;
      var Rr = vTrace(2 * n, 0, function (bb) { fRond(bb, R(0.495), R(0.615), wb * 0.78, w * 0.76); fRond(bb, R(0.495), R(0.585), wb * 0.54, w * 0.52); fRond(bb, R(0.495), R(0.555), wb * 0.3, w * 0.28); });
      vRayures(L, Rr, R1, 0.011); yield;
      encre(L, P, 2); yield; encre(L, Rr, 0.7, 0.8); yield;
      vBande(L, a, R(0.497), vFonce(R1, 0.3), 1.6, 1.6); yield;
      vPoints(L, R(0.486), 4 * n, 0.0042, CRM, 1); yield;
    };
    var mLobes = function* (L, a, b) {           // grands lobes à cachemire, pétales pointus à rayures entre eux
      var R = vRemap(a, b, 0.237, 0.475), n = vCompte(N, 1, a, b, 0.237, 0.475), wb, w, P;
      wb = largeur(R(0.255), n, 0.7); yield; w = largeur(R(0.36), n, 0.5); yield;
      P = yield* vCouronne(L, n, 0.5, function (bb) { fPetale(bb, R(0.255), R(0.475), wb, w, 0.3); }, function () { return Or; }, o1); yield;
      encre(L, P, 1.9); yield;
      vRayures(L, vTrace(n, 0.5, function (bb) { bb.m(R(0.29), -wb * 0.4).l(R(0.44), 0); bb.m(R(0.29), wb * 0.4).l(R(0.44), 0); bb.m(R(0.275), 0).l(R(0.455), 0); }), R1, 0.006); yield;
      wb = largeur(R(0.255), n, 0.98); yield; w = largeur(R(0.37), n, 1.02); yield;
      P = yield* vCouronne(L, n, 0, function (bb) { fRond(bb, R(0.255), R(0.47), wb, w); }, function () { return T; }, { lw: 0.008, ang: 0.4, cache: 2 }); yield;
      encre(L, P, 2.2); yield;
      encre(L, vTrace(n, 0, function (bb) { fRond(bb, R(0.27), R(0.452), wb * 0.86, w * 0.86); }), 0.9); yield;
      var sd = r() < 0.5 ? 1 : -1, wc = Math.min(w * 0.36, (R(0.43) - R(0.29)) * 0.4), xc = R(0.29) + wc;
      P = vTrace(n, 0, function (bb) { fCachemire(bb, R(0.29), R(0.43), wc, sd); }); yield;
      colorie(L, P, { c: R1, lw: 0.006, ang: 0.9, deborde: 0, cache: 1 }); yield; encre(L, P, 1.4); yield;
      P = vTrace(n, 0, function (bb) { bb.rond(xc, 0, wc * 0.47); }); yield;
      colorie(L, P, { c: Y, lw: 0.004, ang: 0.2, deborde: 0, cache: 1 }); yield; encre(L, P, 1); yield;
      vSemis(L, n, 0, [[xc, 0, wc * 0.17]], 0, enc, 1); yield;
      vSemis(L, n, 0, petalePts(R(0.272), R(0.452), wb * 0.86, w * 0.86 - 0.012, 0.9, 7), 0.0032, CRM, 1); yield;
      vBande(L, a, R(0.257), Y, 1.5, 1.8); yield;
      vPoints(L, R(0.247), 3 * n, 0.0036, R1, 1); yield;
    };
    var bandes = [[0.755, 0.988, 3], [0.475, 0.757, 2], [0.237, 0.475, 1]], mots = vMelange(r, [mOgives, mEventails, mLobes]);
    for (var ib = 0; ib < 3; ib++) { yield* mots[ib](Ls[bandes[ib][2]], bandes[ib][0], bandes[ib][1]); yield; } yield;

    // ── calque 0 (le cœur) : couronne de pétales à goutte, petits pétales, rosace ──
    L = Ls[0]; yield;
    wb = largeur(0.098, N, 0.6); yield; w = largeur(0.15, N, 0.45); yield;
    P = yield* vCouronne(L, N, 0.5, function (b) { fPetale(b, 0.098, 0.2, wb, w, 0.4); }, function () { return Or; }, o1); yield;
    encre(L, P, 1.6); yield;
    wb = largeur(0.098, N, 0.98); yield; w = largeur(0.15, N, 0.98); yield;
    P = yield* vCouronne(L, N, 0, function (b) { fPetale(b, 0.098, 0.225, wb, w, 0.45); }, function () { return T; }, { lw: 0.007, ang: 0.3, cache: 2 }); yield;
    encre(L, P, 2); yield;
    P = vTrace(N, 0, function (b) { fGoutte(b, 0.12, 0.2, w * 0.34); }); yield;
    colorie(L, P, { c: R1, lw: 0.004, ang: 1.1, deborde: 0, cache: 1 }); yield; encre(L, P, 1.1); yield;
    vSemis(L, N, 0, [[0.11, 0]], 0.0045, CRM, 1); yield;
    vBande(L, 0.08, 0.098, R1, 1.4, 1.8); yield;
    vPoints(L, 0.089, 2 * N, 0.0034, CRM, 1); yield;
    var nr = pick([6, 8, 8]);
    P = vTrace(nr, 0, function (b) { fRond(b, 0.028, 0.08, largeur(0.028, nr, 0.95), largeur(0.052, nr, 1.02)); }); yield;
    colorie(L, P, { c: Y, lw: 0.006, ang: 0.6, deborde: 0, cache: 2 }); yield; encre(L, P, 1.6); yield;
    encre(L, vTrace(nr, 0, function (b) { fRond(b, 0.036, 0.068, largeur(0.036, nr, 0.5), largeur(0.05, nr, 0.5)); }), 0.8); yield;
    P = cercleP(0.028); yield; colorie(L, P, { c: Or, lw: 0.006, deborde: 0, cache: 2 }); yield; encre(L, P, 1.7); yield;
    vPoints(L, 0, 1, 0.009, R1, 1); yield; gel(L, -0.004, -0.004, 0.003, BLANCGEL, 0.8); yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'rangoli', [0.028, 0.089, 0.247, 0.486, 0.765, 0.975]);
  }

  // ── Henné : l'encre fine, des zones pleines d'encre, une seule couleur d'accent ──
  // Trois couronnes (arches à éventail, grands pétales à nervure, festons à coquille) qui changent de place d'un mandala à l'autre.
  function* construitHenne(S, graine, p, avecSpirale, unique) {
    var q = vDebut(S, graine, 'henne'), r = q.r, pick = q.pick;
    var N = pick([12, 12, 16]), note = function (c) { var h = tsl(c); return h[1] * (1.15 - h[2]); };   // une couleur franche et assez foncée
    var tri = p.teintes.slice().sort(function (a, b) { return note(b) - note(a); });
    var A = tri[Math.floor(r() * Math.min(3, tri.length))], papier = CR.P.fond;
    var Ls = [deuxCouches(0.27, q.u, q.k), deuxCouches(0.51, q.u, q.k), deuxCouches(0.78, q.u, q.k), deuxCouches(1.02, q.u, q.k)], L, P, wb, w;
    var blancs = function (L2, n, dec, pts, rr) { vSemis(L2, n, dec, pts, rr, papier, 1); };
    var volute = function (b, cx, cy, R0, tours, s) { b.m(cx + R0, cy); for (var k2 = 1; k2 <= 28; k2++) { var t2 = k2 / 28, a = t2 * tours * TAU, rr = R0 * (1 - t2 * 0.86); b.l(cx + rr * Math.cos(a), cy + s * rr * Math.sin(a)); } };
    var rayons = function (b, x0, R, nr, ouv) { for (var k2 = 0; k2 < nr; k2++) { var t2 = (k2 / (nr - 1) - 0.5) * ouv; b.m(x0, 0).l(x0 + R * Math.cos(t2), R * Math.sin(t2)); } };
    var mArches = function* (L, a, b) {          // arches à éventail, gouttes d'accent entre elles, une frise de festons au-dessus
      var R = vRemap(a, b, 0.764, 1.0), s = R.s, n = vCompte(N, 2, a, b, 0.764, 1.0), n4 = 2 * n, wb, w, P;
      encre(L, vTrace(n4, 0, function (bb) { fRond(bb, R(0.958), R(0.99), largeur(R(0.958), n4, 1.0), largeur(R(0.97), n4, 1.0)); }), 1.4); yield;
      vSemis(L, n4, 0, [[R(0.972), 0]], 0.0034); yield; vSemis(L, n4, 0.5, [[R(0.998), 0]], 0.0026); yield;
      encre(L, cercleP(R(0.958)), 1.6); yield;
      wb = largeur(R(0.775), n, 1.0); yield; w = largeur(R(0.85), n, 1.0); yield;
      P = vTrace(n, 0, function (bb) { fRond(bb, R(0.775), R(0.935), wb, w); }); yield; masque(L, P, 'nonzero', true); yield; encre(L, P, 2.2); yield;
      encre(L, vTrace(n, 0, function (bb) { fRond(bb, R(0.775), R(0.905), wb * 0.8, w * 0.78); }), 1.1); yield;
      encre(L, vTrace(n, 0, function (bb) { rayons(bb, R(0.782), 0.1 * s, 9, Math.min(1.3, 1.5 * w / (0.1 * s))); }), 0.75, 0.95); yield;
      vNoir(L, vTrace(n, 0, function (bb) { fCoquille(bb, R(0.776), R(0.812), w * 0.36); })); yield;
      vSemis(L, n, 0, [[R(0.92), 0]], 0.0042); yield;
      P = vTrace(n, 0.5, function (bb) { fGoutteI(bb, R(0.9), R(0.952), 0.012 * s); }); yield;
      colorie(L, P, { c: A, lw: 0.004, ang: 0.6, deborde: 0, cache: 1 }); yield; encre(L, P, 1.3); yield;
      vSemis(L, n, 0.5, [[R(0.888), 0]], 0.0028); yield;
      encre(L, cercleP(R(0.775)), 2.2); yield; encre(L, cercleP(R(0.764)), 1); yield;
      vPoints(L, R(0.7695), n4, 0.0024); yield;
    };
    var mPetales = function* (L, a, b) {         // grands pétales (cœur d'accent, nervure, deux rangs de points), petits pétales d'encre derrière
      var R = vRemap(a, b, 0.5, 0.77), s = R.s, n = vCompte(N, 1, a, b, 0.5, 0.77), wb, w, P, k;
      wb = largeur(R(0.5), n, 0.62); yield; w = largeur(R(0.6), n, 0.42); yield;
      P = vTrace(n, 0.5, function (bb) { fPetale(bb, R(0.5), R(0.672), wb, w, 0.3); }); yield; vNoir(L, P); yield;
      blancs(L, n, 0.5, [[R(0.53), 0, 0.0062], [R(0.56), 0, 0.005], [R(0.587), 0, 0.004], [R(0.61), 0, 0.0032], [R(0.63), 0, 0.0025]]); yield;
      encre(L, vTrace(n, 0.5, function (bb) { volute(bb, R(0.715), 0.018 * s, 0.016 * s, 1.5, 1); volute(bb, R(0.715), -0.018 * s, 0.016 * s, 1.5, -1); }), 1.2); yield;
      vSemis(L, n, 0.5, [[R(0.69), 0, 0.0042], [R(0.745), 0, 0.0034]], 0); yield;
      wb = largeur(R(0.5), n, 0.98); yield; w = largeur(R(0.61), n, 0.96); yield;
      P = vTrace(n, 0, function (bb) { fPetale(bb, R(0.5), R(0.755), wb, w, 0.3); }); yield;
      masque(L, P, 'nonzero', true); yield; encre(L, P, 2.2); yield;
      var Pi = vTrace(n, 0, function (bb) { fPetale(bb, R(0.528), R(0.7), wb * 0.6, w * 0.58, 0.3); });
      colorie(L, Pi, { c: A, lw: 0.005, ang: 0.8, deborde: 0 }); yield; encre(L, Pi, 1.2); yield;
      encre(L, vTrace(n, 0, function (bb) { vVeine(bb, R(0.545), R(0.685), 5, 0.012 * s); }), 0.8, 0.95); yield;
      var dots = []; for (k = 0; k < 8; k++) { var x = R(0.532 + k * 0.024), e = (w * 0.79) * Math.sin(Math.PI * (k + 1) / 9.4); dots.push([x, e]); yield; dots.push([x, -e]); yield; }
      vSemis(L, n, 0, dots, 0.0033); yield;
      vSemis(L, n, 0, petalePts(R(0.5), R(0.77), wb, w + 0.012, 0.3, 9), 0.0026); yield;
      encre(L, cercleP(R(0.5)), 2.2); yield;
    };
    var mFestons = function* (L, a, b) {         // pétales festonnés à coquille, volutes entre eux, bande d'encre semée de points, gouttes
      var R = vRemap(a, b, 0.255, 0.5), s = R.s, n = vCompte(N, 1, a, b, 0.255, 0.5), n2 = 2 * n, wb, w, P;
      P = vTrace(n2, 0, function (bb) { fGoutte(bb, R(0.473), R(0.5), 0.0098 * s); }); yield;
      vNoir(L, vTrace(n, 0, function (bb) { fGoutte(bb, R(0.473), R(0.5), 0.0098 * s); })); yield; encre(L, P, 1.2); yield;
      vNoir(L, anneauP(R(0.446), R(0.468)), null, 'evenodd'); yield; vPoints(L, R(0.457), n2 * 2, 0.0034, papier, 1, 0.25); yield;
      encre(L, cercleP(R(0.468)), 1.2); yield;
      wb = largeur(R(0.255), n, 0.98); yield; w = largeur(R(0.35), n, 0.98); yield;
      P = vTrace(n, 0, function (bb) { fRond(bb, R(0.255), R(0.442), wb, w); }); yield; masque(L, P, 'nonzero', true); yield; encre(L, P, 2.2); yield;
      encre(L, vTrace(n, 0, function (bb) { fRond(bb, R(0.255), R(0.418), wb * 0.84, w * 0.84); }), 1.2); yield;
      encre(L, vTrace(n, 0, function (bb) { fRond(bb, R(0.255), R(0.392), wb * 0.68, w * 0.68); }), 0.9); yield;
      encre(L, vTrace(n, 0, function (bb) { rayons(bb, R(0.262), 0.115 * s, 11, Math.min(1.7, 1.6 * w / (0.115 * s))); }), 0.6, 0.9); yield;
      vNoir(L, vTrace(n, 0, function (bb) { fCoquille(bb, R(0.256), R(0.3), w * 0.34); })); yield;
      vSemis(L, n, 0, [[R(0.405), 0, 0.0055], [R(0.43), 0, 0.0034]], 0); yield;
      encre(L, vTrace(n, 0.5, function (bb) { volute(bb, R(0.405), 0.016 * s, 0.017 * s, 1.6, 1); volute(bb, R(0.405), -0.016 * s, 0.017 * s, 1.6, -1); }), 1.2); yield;
      vNoir(L, vTrace(n, 0.5, function (bb) { fGoutte(bb, R(0.33), R(0.378), 0.011 * s); })); yield;
      vSemis(L, n, 0.5, [[R(0.312), 0, 0.0045], [R(0.296), 0, 0.003]], 0); yield;
      encre(L, cercleP(R(0.255)), 2.2); yield;
    };
    var bandes = [[0.764, 1.0, 3], [0.5, 0.77, 2], [0.255, 0.5, 1]], mots = vMelange(r, [mArches, mPetales, mFestons]);
    for (var ib = 0; ib < 3; ib++) { yield* mots[ib](Ls[bandes[ib][2]], bandes[ib][0], bandes[ib][1]); yield; } yield;

    // ── calque 0 (le cœur) : lotus de face, pétales pleins d'encre, festons, rangs de points ──
    L = Ls[0]; yield;
    wb = largeur(0.195, N, 0.98); yield; w = largeur(0.228, N, 0.86); yield;
    P = vTrace(N, 0, function (b) { fPetale(b, 0.195, 0.262, wb, w, 0.35); }); yield; vNoir(L, P); yield;
    P = vTrace(N, 0, function (b) { fGoutte(b, 0.208, 0.25, w * 0.34); }); yield;
    L.t.fillStyle = rgba(papier, 1); yield; L.t.fill(P); yield;
    vSemis(L, N, 0, [[0.229, 0, 0.0038]], 0); yield;
    encre(L, cercleP(0.186), 2.2); yield; encre(L, cercleP(0.195), 0.9); yield;
    var n1 = 2 * N;
    P = vTrace(n1, 0, function (b) { fRond(b, 0.152, 0.183, largeur(0.152, n1, 0.98), largeur(0.165, n1, 0.98)); }); yield; encre(L, P, 1.3); yield;
    vSemis(L, n1, 0, [[0.165, 0]], 0.0038); yield;
    encre(L, cercleP(0.152), 1.2); yield; vPoints(L, 0.142, n1, 0.0036); yield; encre(L, cercleP(0.131), 2); yield;
    var nc = pick([6, 8, 8]);
    P = vTrace(nc, 0.5, function (b) { fPetale(b, 0.042, 0.128, largeur(0.042, nc, 0.6), largeur(0.085, nc, 0.85), 0.35); }); yield;
    colorie(L, P, { c: A, lw: 0.006, ang: 0.6, deborde: 0 }); yield; encre(L, P, 1.6); yield;
    encre(L, vTrace(nc, 0.5, function (b) { b.m(0.06, 0).l(0.11, 0); }), 0.9); yield;
    P = vTrace(nc, 0, function (b) { fRond(b, 0.036, 0.104, largeur(0.036, nc, 0.98), largeur(0.07, nc, 1.02)); }); yield;
    masque(L, P, 'nonzero', true); yield; encre(L, P, 1.9); yield;
    encre(L, vTrace(nc, 0, function (b) { fRond(b, 0.036, 0.088, largeur(0.036, nc, 0.66), largeur(0.065, nc, 0.66)); fRond(b, 0.036, 0.072, largeur(0.036, nc, 0.36), largeur(0.055, nc, 0.36)); }), 0.9); yield;
    vSemis(L, nc, 0, [[0.094, 0, 0.0034]], 0); yield;
    encre(L, cercleP(0.036), 1.7); yield; vPoints(L, 0.027, 10, 0.0032); yield; vPoints(L, 0, 1, 0.014); yield;
    return yield* termine4(S, q, Ls, N, p, avecSpirale, unique, 'henne', [0.036, 0.131, 0.186, 0.255, 0.446, 0.5, 0.775, 0.958]);
  }

  // ── Tibétain : le lotus au cœur, le palais carré à quatre portes, les anneaux de pétales, de vajras, de flammes, d'or ──
  function* construitTibetain(S, graine, p, avecSpirale, unique) {
    var q = vDebut(S, graine, 'tibetain'), r = q.r, pick = q.pick;
    var Bl = vProche(p, [36, 84, 196]), Rd = vProche(p, [212, 44, 40], [Bl]), Ye = vProche(p, [246, 198, 48], [Bl, Rd]), Gr = vProche(p, [38, 150, 84], [Bl, Rd, Ye]);
    var Wh = [244, 236, 216], nuit = CR.P.fond, d0 = Math.floor(r() * 4), dir = [Rd, Gr, Wh, Ye].slice(d0).concat([Rd, Gr, Wh, Ye].slice(0, d0));   // haut, droite, bas, gauche
    var nf = pick([48, 60, 72]), feu = r() < 0.35, nl = pick([24, 32, 32, 40]), nj = pick([16, 24, 24, 32]), nv = pick([32, 40, 48]);
    var vajraDehors = r() < 0.6, coeur = pick(['lotus', 'lotus', 'roue', 'joyaux']), ng = pick([7, 9, 11]);
    var Ls = [deuxCouches(0.205, q.u, q.k), deuxCouches(0.64, q.u, q.k), deuxCouches(0.8, q.u, q.k), deuxCouches(1.02, q.u, q.k)], L, P, i, j, k;
    var e = 0.395, gw = 0.082, gh = 0.032, gt = 0.128, gb = 0.034, dw = 0.0105;
    var orR = function (L2, Pp, w) { var x = L2.t; x.save(); x.lineWidth = w * CR.px; x.strokeStyle = rgba(ORF, 0.92); x.stroke(Pp); x.restore(); };

    // ── calque 3 (le bord) : l'anneau de flammes, l'anneau d'or à volutes ──
    L = Ls[3]; yield;
    P = anneauP(0.935, 0.998); yield; colorie(L, P, { c: ORV, lw: 0, ang: 0.3, regle: 'evenodd', deborde: 0 }); yield;
    colorie(L, P, { c: ORC, lw: 0, ang: 1.4, regle: 'evenodd', deborde: 0, clip: anneauP(0.955, 0.978) }); yield;
    var Pv = new Path2D();
    for (i = 0; i < nv; i++) {
      var a = i * TAU / nv, cx = 0.9665 * Math.cos(a), cy = 0.9665 * Math.sin(a), s2 = i % 2 ? 1 : -1, R0 = 0.022;
      for (k = 0; k <= 26; k++) {
        var t = k / 26, an = a + Math.PI / 2 * s2 + s2 * t * 1.7 * TAU, rr = R0 * (1 - t * 0.82), x = cx + rr * Math.cos(an), y = cy + rr * Math.sin(an);
        if (k) Pv.lineTo(x, y); else Pv.moveTo(x, y);
       yield; }
     yield; } yield;
    orR(L, Pv, 1.5); yield;
    encre(L, cercleP(0.935), 1.6); yield; encre(L, cercleP(0.998), 2); yield;
    var cf = feu ? [Rd, vProche(p, [240, 120, 30], [Rd]), Ye, vProche(p, [240, 120, 30], [Rd])] : [Rd, Ye, Gr, Bl];
    colorie(L, anneauP(0.8, 0.935), { c: vFonce(Rd, 0.55), lw: 0, ang: 0.6, regle: 'evenodd', deborde: 0 }); yield;
    P = yield* vCouronne(L, nf, 0.5, function (b, i2) { fFlamme(b, 0.8, 0.915, largeur(0.84, nf, 0.85), i2 % 2 ? -1 : 1); }, function (i2) { return vClair(cf[(i2 + 2) % 4], 0.25); }, { lw: 0.005, ang: 1.1 }); yield;
    encre(L, P, 1); yield;
    P = yield* vCouronne(L, nf, 0, function (b, i2) { fFlamme(b, 0.8, 0.936, largeur(0.85, nf, 1.05), i2 % 2 ? 1 : -1); }, function (i2) { return cf[i2 % 4]; }, { lw: 0.006, ang: 0.5, cache: 2 }); yield;
    encre(L, P, 1.3); yield;
    P = vTrace(nf, 0, function (b, i2) { fFlamme(b, 0.805, 0.885, largeur(0.82, nf, 0.42), i2 % 2 ? 1 : -1); }); yield;
    colorie(L, P, { c: Ye, lw: 0, ang: 0.2, deborde: 0 }); yield;
    vBande(L, 0.785, 0.8, Wh, 1.4, 1.4); yield;

    // ── calque 2 : l'anneau de pétales de lotus, celui des vajras ──
    L = Ls[2]; yield;
    var v0 = vajraDehors ? 0.7 : 0.625, v1 = v0 + 0.072, l0 = vajraDehors ? 0.625 : 0.7, l1 = l0 + 0.075, vx = (v0 + v1) / 2;
    P = anneauP(v0, v1); yield; colorie(L, P, { c: vFonce(Bl, 0.35), lw: 0, ang: 0.3, regle: 'evenodd', deborde: 0, cache: 2 }); yield;
    encre(L, cercleP(v0), 1.5); yield; encre(L, cercleP(v1), 1.5); yield;
    var Pj = vTrace(nj, 0, function (b) {
      var x = vx;
      b.rond(x, 0, 0.0065);
      [1, -1].forEach(function (s3) {
        b.m(x, s3 * 0.0065).l(x, s3 * 0.034);
        b.m(x, s3 * 0.009).c(x + 0.016, s3 * 0.014, x + 0.014, s3 * 0.026, x, s3 * 0.034);
        b.m(x, s3 * 0.009).c(x - 0.016, s3 * 0.014, x - 0.014, s3 * 0.026, x, s3 * 0.034);
        b.m(x - 0.008, s3 * 0.011).l(x + 0.008, s3 * 0.011);
      });
    });
    encre(L, Pj, 1.4); yield;
    vSemis(L, nj, 0.5, [[vx, 0, 0.0042]], 0, ORV, 1); yield;
    var cl = [Rd, Wh, Bl, Wh, Ye, Wh, Gr, Wh];
    var wbl = largeur(l0, nl, 0.98), wl = largeur(l0 + 0.035, nl, 1.0);
    P = yield* vCouronne(L, nl, 0.5, function (b) { fPetale(b, l0, l1 - 0.01, wbl * 0.8, wl * 0.8, 0.4); }, function (i2) { return vClair(cl[(i2 + 1) % 8], 0.45); }, { lw: 0.005, ang: 1.0 }); yield;
    encre(L, P, 1.1); yield;
    P = yield* vCouronne(L, nl, 0, function (b) { fPetale(b, l0, l1, wbl, wl, 0.5); }, function (i2) { return i2 % 2 ? Wh : vClair(cl[i2 % 8], 0.12); }, { lw: 0.006, ang: 0.4, cache: 2 }); yield;
    encre(L, P, 1.5); yield; encre(L, vTrace(nl, 0, function (b) { fPetale(b, l0 + 0.007, l1 - 0.016, wbl * 0.55, wl * 0.55, 0.5); }), 0.8); yield;
    encre(L, cercleP(l0), 1.8); yield;

    // ── calque 1 : le palais (quartiers, portes, murs aux cinq couleurs, frise de guirlandes), nuages et arches ──
    L = Ls[1]; yield;
    for (j = 0; j < 4; j++) {                    // le jardin autour du palais : un quart de cercle par direction, plus sombre
      var a0 = -Math.PI / 2 + j * Math.PI / 2;
      colorie(L, secteur(0.2, 0.6, a0 - Math.PI / 4, a0 + Math.PI / 4), { c: mix(dir[j], nuit, dir[j] === Wh ? 0.22 : 0.42), lw: 0, ang: 0.4 + j, deborde: 0 });
     yield; } yield;
    var nuages = new Path2D(), volutes = new Path2D();
    for (j = 0; j < 8; j++) {                    // huit nuages, de part et d'autre des portes
      var an2 = j * Math.PI / 4 + Math.PI / 8 * (j % 2 ? -1 : 1) * 0.0 + Math.PI / 8, rc = 0.505, ncx = rc * Math.cos(an2), ncy = rc * Math.sin(an2), sc = 0.03;
      [[0, 0, 1], [0.95, 0.25, 0.72], [-0.95, 0.25, 0.72], [0.45, -0.7, 0.66], [-0.45, -0.7, 0.66]].forEach(function (c3) {
        var ca = Math.cos(an2 + Math.PI / 2), sa = Math.sin(an2 + Math.PI / 2), px = ncx + (c3[0] * ca - c3[1] * Math.cos(an2)) * sc, py = ncy + (c3[0] * sa - c3[1] * Math.sin(an2)) * sc;
        nuages.moveTo(px + c3[2] * sc, py); nuages.arc(px, py, c3[2] * sc, 0, TAU);
        var R2 = c3[2] * sc * 0.6; volutes.moveTo(px + R2, py);
        for (k = 1; k <= 16; k++) { var t2 = k / 16, a3 = t2 * 1.4 * TAU, r3 = R2 * (1 - t2 * 0.8); volutes.lineTo(px + r3 * Math.cos(a3), py + r3 * Math.sin(a3)); }
      });
     yield; } yield;
    colorie(L, nuages, { c: [236, 240, 248], lw: 0.006, ang: 0.3, deborde: 0 }); yield;
    colorie(L, nuages, { c: vClair(Bl, 0.35), lw: 0, ang: 1.2, deborde: 0, clip: anneauP(0.505, 0.6) }); yield;
    encre(L, nuages, 1.1); yield; encre(L, volutes, 0.8); yield;
    var arches = vTrace(4, 0, function (b) {   // au-dessus de chaque porte : une arche, et la roue au milieu
      var x = e + gh + gb;
      b.m(x, -gt * 0.92).c(x + 0.05, -gt * 0.9, x + 0.095, -gt * 0.45, x + 0.1, 0).c(x + 0.095, gt * 0.45, x + 0.05, gt * 0.9, x, gt * 0.92).z();
    });
    colorie(L, arches, { c: ORV, lw: 0.006, ang: 0.5, deborde: 0, cache: 1 }); yield; encre(L, arches, 1.5); yield;
    var roues = vTrace(4, 0, function (b) { var x = e + gh + gb + 0.045; b.rond(x, 0, 0.022); });
    colorie(L, roues, { c: Rd, lw: 0.004, ang: 0.2, deborde: 0, cache: 1 }); yield; encre(L, roues, 1.2); yield;
    encre(L, vTrace(4, 0, function (b) { var x = e + gh + gb + 0.045; for (k = 0; k < 8; k++) { var a4 = k * Math.PI / 4; b.m(x, 0).l(x + 0.02 * Math.cos(a4), 0.02 * Math.sin(a4)); } b.rond(x, 0, 0.006); }), 0.8); yield;
    // les murs : cinq bandes de couleur qui suivent le contour du palais (blanc, jaune, rouge, vert, bleu), puis la frise
    var mur = function (d) { return contourPalais(e - d, gw - d, gh + 0, gt - d, gb); };
    var cmur = [Wh, Ye, Rd, Gr, Bl];
    for (j = 0; j < 5; j++) {
      var Pm = new Path2D(); boucle(Pm, mur(j * dw)); boucle(Pm, mur((j + 1) * dw).slice().reverse());
      colorie(L, Pm, { c: cmur[j], lw: 0, ang: 0.3 + j * 0.6, regle: 'evenodd', deborde: 0, cache: 1 });
     yield; } yield;
    var dF = 5 * dw, dF2 = dF + 0.046, Pf = new Path2D(); boucle(Pf, mur(dF)); yield; boucle(Pf, mur(dF2).slice().reverse()); yield;
    colorie(L, Pf, { c: vFonce(Rd, 0.25), lw: 0, ang: 0.9, regle: 'evenodd', deborde: 0, cache: 1 }); yield;
    var g = new Path2D(), e2 = e - dF - 0.006;      // les guirlandes de perles blanches, festons qui pendent sous le mur
    for (j = 0; j < 4; j++) {
      var ca2 = Math.cos(j * Math.PI / 2), sa2 = Math.sin(j * Math.PI / 2);
      for (k = 0; k < ng; k++) {
        var y0 = -e2 + 0.02 + k * (2 * e2 - 0.04) / ng, y1 = y0 + (2 * e2 - 0.04) / ng, ym = (y0 + y1) / 2;
        if (Math.abs(ym) < gw + 0.01) continue;
        var X0 = e2, X1 = e2 - 0.028;
        var P0 = [X0 * ca2 - y0 * sa2, X0 * sa2 + y0 * ca2], Pmid = [X1 * ca2 - ym * sa2, X1 * sa2 + ym * ca2], P1 = [X0 * ca2 - y1 * sa2, X0 * sa2 + y1 * ca2];
        g.moveTo(P0[0], P0[1]); g.quadraticCurveTo(2 * Pmid[0] - (P0[0] + P1[0]) / 2, 2 * Pmid[1] - (P0[1] + P1[1]) / 2, P1[0], P1[1]);
       yield; }
     yield; } yield;
    L.t.save(); yield; L.t.lineWidth = 2.2 * CR.px; yield; L.t.strokeStyle = rgba(Wh, 0.95); yield; L.t.setLineDash([0.0001, 3.2 * CR.px]); yield; L.t.stroke(g); yield; L.t.restore(); yield;
    for (j = 0; j < 6; j++) { encre(L, pPoly(mur(j * dw)), j === 0 || j === 5 ? 1.6 : 0.7); yield; } yield;
    encre(L, pPoly(mur(dF2)), 1.4); yield;
    var e3 = e - dF2, Pq;                     // l'intérieur : quatre triangles aux couleurs des directions, et les diagonales
    for (j = 0; j < 4; j++) {
      var aa = -Math.PI / 2 + j * Math.PI / 2, c1 = Math.cos(aa - Math.PI / 4) * e3 * Math.SQRT2, s1 = Math.sin(aa - Math.PI / 4) * e3 * Math.SQRT2;
      var c2 = Math.cos(aa + Math.PI / 4) * e3 * Math.SQRT2, s4 = Math.sin(aa + Math.PI / 4) * e3 * Math.SQRT2;
      Pq = pPoly([[0, 0], [c1, s1], [c2, s4]]);
      colorie(L, Pq, { c: dir[j], lw: 0.008, ang: 0.4 + j * 0.8, deborde: 0, clip: anneauP(0.19, 2) });
     yield; } yield;
    encre(L, vTrace(4, 0.5, function (b) { b.m(0.2, 0).l(e3 * Math.SQRT2, 0); }), 1.3); yield;
    encre(L, vTrace(4, 0, function (b) {         // les portes : marches et linteaux
      for (k = 1; k <= 3; k++) b.m(e - dF2 + 0.004, -gw + k * 0.004).l(e + gh + gb - 0.006 * k, -gw + k * 0.004);
      b.m(e + gh, -gt + 0.012).l(e + gh, gt - 0.012);
    }), 0.8); yield;
    encre(L, cercleP(0.6), 2); yield; encre(L, cercleP(0.612), 1); yield;
    encre(L, cercleP(0.2), 1.6); yield;

    // ── calque 0 (le cœur) : le lotus à huit pétales, la roue d'or ──
    L = Ls[0]; yield;
    P = cercleP(0.196); yield; colorie(L, P, { c: Bl, lw: 0.01, ang: 0.4, deborde: 0, cache: 2 }); yield;
    var nlc = 8, cc = [dir[2], dir[3], dir[0], dir[1]], Pr;
    if (coeur === 'roue') {                      // la roue à huit rayons, d'or, sur un lotus de seize pétales
      P = yield* vCouronne(L, 16, 0.5, function (b) { fPetale(b, 0.1, 0.178, largeur(0.1, 16, 0.9), largeur(0.13, 16, 0.98), 0.5); }, function (i2) { return vClair(cc[i2 % 4], 0.15); }, { lw: 0.006, ang: 0.6 });
      encre(L, P, 1.3);
      P = cercleP(0.11); colorie(L, P, { c: ORV, lw: 0.01, ang: 0.5, deborde: 0, cache: 2, lum: [-0.03, -0.035, 0.07] }); encre(L, P, 1.7);
      P = vTrace(8, 0, function (b) { fFeuille(b, 0.03, 0.098, 0.012); });
      colorie(L, P, { c: ORC, lw: 0.004, ang: 0.2, deborde: 0 }); orR(L, P, 1.2);
      Pr = new Path2D(); Pr.arc(0, 0, 0.098, 0, TAU); Pr.moveTo(0.03, 0); Pr.arc(0, 0, 0.03, 0, TAU); orR(L, Pr, 1.4);
      vSemis(L, 8, 0.5, [[0.105, 0, 0.0045]], 0, ORF, 0.9);
      P = cercleP(0.022); colorie(L, P, { c: Rd, lw: 0.004, deborde: 0, cache: 2 }); orR(L, P, 1.2);
    } else {
      P = yield* vCouronne(L, nlc, 0, function (b) { fRond(b, 0.062, 0.17, largeur(0.062, nlc, 0.95), largeur(0.115, nlc, 1.02)); }, function (i2) { return cc[i2 % 4]; }, { lw: 0.008, ang: 0.6 });
      encre(L, P, 1.6);
      encre(L, vTrace(nlc, 0, function (b) { fRond(b, 0.075, 0.148, largeur(0.062, nlc, 0.55), largeur(0.11, nlc, 0.6)); }), 0.9);
      vSemis(L, nlc, 0.5, [[0.15, 0, 0.007]], 0, ORV, 1);
      if (coeur === 'joyaux') {                  // cinq joyaux : un au centre, un vers chaque direction
        P = cercleP(0.062); colorie(L, P, { c: Wh, lw: 0.008, ang: 0.5, deborde: 0, cache: 2 }); encre(L, P, 1.5);
        for (j = 0; j < 5; j++) {
          var aj = -Math.PI / 2 + j * Math.PI / 2, rj = j < 4 ? 0.034 : 0, Pjx = new Path2D();
          Pjx.arc(rj * Math.cos(aj), rj * Math.sin(aj), j < 4 ? 0.017 : 0.019, 0, TAU);
          colorie(L, Pjx, { c: j < 4 ? dir[j] : Bl, lw: 0.004, ang: 0.3 + j, deborde: 0, cache: 1, lum: [rj * Math.cos(aj) - 0.005, rj * Math.sin(aj) - 0.005, 0.012] });
          orR(L, Pjx, 1.1);
         yield; }
      } else {
        P = cercleP(0.062); colorie(L, P, { c: ORV, lw: 0.01, ang: 0.5, deborde: 0, cache: 2, lum: [-0.018, -0.02, 0.04] }); encre(L, P, 1.7);
        orR(L, vTrace(8, 0, function (b) { b.m(0.012, 0).l(0.05, 0); }), 1.3);
        Pr = new Path2D(); Pr.arc(0, 0, 0.05, 0, TAU); Pr.moveTo(0.013, 0); Pr.arc(0, 0, 0.013, 0, TAU); orR(L, Pr, 1.2);
      }
    } yield;
    vPoints(L, 0.183, 32, 0.0032, ORC, 0.95); yield;
    encre(L, cercleP(0.196), 1.8); yield;
    return yield* termine4(S, q, Ls, 16, p, avecSpirale, unique, 'tibetain', [0.062, 0.196, 0.6, 0.625, 0.7, 0.772, 0.8, 0.935]);
  }

  // ───────────── la technique (12-12, demande d'Edouard : « respecte le style crayon, rajoute pastel, peinture avec trait pinceau visible ») ─────────────
  // Le même mandala, rendu de trois façons. Tout se décide à la construction (une fois par couronne) : l'animation ne refait rien.
  //   Crayon :   le crayon de couleur du premier tour, ses traits presque parallèles, le grain du papier dans la couleur.
  //   Pastel :   une poudre douce posée à plat, estompée d'une couleur à l'autre, un peu de poudre au-delà du trait, un grain très marqué.
  //   Peinture : une couche couvrante, des coups de pinceau dont on voit les poils, un léger relief, des bords un peu irréguliers.
  var TECH;                              // réglée au départ par l'interface (la technique gardée), puis à chaque choix (déclarée sans valeur : ce bloc vient après)
  function tuileTech(c, d) { return TECH === 'pastel' ? tuilePastel(c, d) : TECH === 'peinture' ? tuilePinceau(c, d) : tuileCrayon(c, d); }
  function oublieTuiles() {              // en changeant de technique : les textures des deux autres ne servent plus, la mémoire du téléphone respire
    var garde = { crayon: 'cr', pastel: 'ps', peinture: 'pn' }[TECH];
    for (var q in TUI) {
      var p2 = q.slice(0, 2);
      if (((p2 === 'cr' || p2 === 'ps' || p2 === 'pn') && p2 !== garde) || (q.charAt(0) === 'g' && q.indexOf('g' + TECH) !== 0)) delete TUI[q];
    }
    nTUI = nPAS = nPIN = nTG = 0;
  }
  function videTuiles(p2, n) { for (var q in TUI) if (q.charAt(0) === p2.charAt(0) && q.charAt(1) === p2.charAt(1)) delete TUI[q]; return n; }
  var nPAS = 0, nPIN = 0;
  var PAST = null;
  function structurePastel() {           // la poudre, dessinée une seule fois en gris : son ton (128 la couleur même) et sa couverture
    if (PAST) return PAST;
    var n = 128, cv = toile0(n), x = cv.getContext('2d'), r = alea(7717), i, dx, dy;
    var gris = function (v, a) { var g = Math.round(128 + 127 * v); return 'rgba(' + g + ',' + g + ',' + g + ',' + a + ')'; };
    x.fillStyle = gris(0, 0.65); x.fillRect(0, 0, n, n);
    for (i = 0; i < 80; i++) {           // des taches rondes et floues, plus claires ou plus sombres
      var px = r() * n, py = r() * n, R = 5 + r() * 13, t = r(), v = t < 0.45 ? 1 : t < 0.75 ? -1 : 0, a = (0.1 + r() * 0.2) * 1.25;
      for (dx = -1; dx <= 1; dx++) for (dy = -1; dy <= 1; dy++) {
        var X = px + dx * n, Y = py + dy * n; if (X < -R || X > n + R || Y < -R || Y > n + R) continue;
        var g = x.createRadialGradient(X, Y, 0, X, Y, R); g.addColorStop(0, gris(v, a)); g.addColorStop(1, gris(v, 0));
        x.fillStyle = g; x.fillRect(X - R, Y - R, 2 * R, 2 * R);
      }
    }
    x.lineCap = 'round';
    for (i = 0; i < 18; i++) {           // les traces larges du bâton couché
      var an = (r() - 0.5) * 0.3, L = 40 + r() * 60, w = 7 + r() * 8, qx = r() * n, qy = r() * n, a2 = (0.08 + r() * 0.12) * 1.25, v3 = r() < 0.5 ? 1 : 0;
      var ca = Math.cos(an), sa = Math.sin(an);
      for (dx = -1; dx <= 1; dx++) for (dy = -1; dy <= 1; dy++) {
        var x0 = qx + dx * n - ca * L / 2, y0 = qy + dy * n - sa * L / 2, x1 = qx + dx * n + ca * L / 2, y1 = qy + dy * n + sa * L / 2;
        if (Math.max(x0, x1) < -w || Math.min(x0, x1) > n + w || Math.max(y0, y1) < -w || Math.min(y0, y1) > n + w) continue;
        var g2 = x.createLinearGradient(x0, y0, x1, y1);
        g2.addColorStop(0, gris(v3, 0)); g2.addColorStop(0.25, gris(v3, a2)); g2.addColorStop(0.75, gris(v3, a2)); g2.addColorStop(1, gris(v3, 0));
        x.strokeStyle = g2; x.lineWidth = w; x.beginPath(); x.moveTo(x0, y0); x.lineTo(x1, y1); x.stroke();
      }
    }
    var d = x.getImageData(0, 0, n, n).data, V = new Float32Array(n * n), A = new Float32Array(n * n);
    for (i = 0; i < n * n; i++) { V[i] = (d[i * 4] - 128) / 127; A[i] = d[i * 4 + 3] / 255; }
    cv.width = cv.height = 1;
    return (PAST = { v: V, a: A });
  }
  function tuilePastel(c, dens) {        // la poudre dans une couleur : plus ou moins couvrante selon le papier
    var cle = 'ps' + c + '|' + dens;
    if (TUI[cle]) return TUI[cle];
    if (++nPAS > 160) nPAS = videTuiles('ps', 1);
    var S0 = structurePastel(), V = S0.v, A = S0.a, n = 128, cv = toile0(n), x = cv.getContext('2d'), im = x.createImageData(n, n), d = im.data;
    var cl = mix(c, BLANC, 0.32), cs = mix(c, fonce(c), 0.4), tr = (1 - Math.min(0.9, 0.5 * dens)) / 0.35, i, p, v, q;
    for (i = 0, p = 0; i < n * n; i++, p += 4) {
      v = V[i]; q = v >= 0 ? cl : cs; if (v < 0) v = -v;
      d[p] = c[0] + (q[0] - c[0]) * v; d[p + 1] = c[1] + (q[1] - c[1]) * v; d[p + 2] = c[2] + (q[2] - c[2]) * v;
      d[p + 3] = 255 * Math.max(0, 1 - (1 - A[i]) * tr);
    }
    x.putImageData(im, 0, 0);
    return (TUI[cle] = cv);
  }
  var PINS = null;
  function structurePinceau() {          // les coups de pinceau, dessinés une seule fois en gris : 128 la couleur même, plus clair ou plus sombre autour
    if (PINS) return PINS;
    var n = 128, cv = toile0(n), x = cv.getContext('2d'), r = alea(48611), i, k, dx, dy;
    var gris = function (v, a) { var g = Math.round(128 + 127 * Math.max(-1, Math.min(1, v))); return 'rgba(' + g + ',' + g + ',' + g + ',' + a + ')'; };
    x.fillStyle = 'rgb(128,128,128)'; x.fillRect(0, 0, n, n); x.lineCap = 'round';
    for (i = 0; i < 26; i++) {           // chaque coup d'un ton voisin, fait de poils, une arête claire d'un côté, une ombre de l'autre
      var px = r() * n, py = r() * n, L = 52 + r() * 72, w = 9 + r() * 10, an = (r() - 0.5) * 0.12, bend = (r() - 0.5) * 9, nb = Math.max(6, Math.round(w / 1.25));
      var tv = r() < 0.5 ? 0.12 + r() * 0.3 : -(0.1 + r() * 0.32), poils = [];
      for (k = 0; k < nb; k++) {
        var v = r(), pv = v < 0.3 ? tv + (-1 - tv) * (0.18 + r() * 0.25) : v > 0.78 ? tv + (1 - tv) * (0.2 + r() * 0.25) : tv;
        poils.push([(k / (nb - 1) - 0.5) * w, r() * 0.16, r() * 0.26, 0.6 + r() * 0.38, pv, 1.3 + r() * 1.1]);
      }
      var ca = Math.cos(an), sa = Math.sin(an), hl = 0.5 + r() * 0.25, ho = 0.38 + r() * 0.2;
      for (dx = -1; dx <= 1; dx++) for (dy = -1; dy <= 1; dy++) {
        var cx = px + dx * n, cy = py + dy * n, m2 = L / 2 + w;
        if (cx + m2 < 0 || cx - m2 > n || cy + m2 < 0 || cy - m2 > n) continue;
        var trace = function (o, d0, d1) {
          var x0 = cx - ca * L * (0.5 - d0) - sa * o, y0 = cy - sa * L * (0.5 - d0) + ca * o, x1 = cx + ca * L * (0.5 - d1) - sa * o, y1 = cy + sa * L * (0.5 - d1) + ca * o;
          x.beginPath(); x.moveTo(x0, y0); x.quadraticCurveTo((x0 + x1) / 2 - sa * bend, (y0 + y1) / 2 + ca * bend, x1, y1); x.stroke();
        };
        for (k = 0; k < nb; k++) { var q = poils[k]; x.strokeStyle = gris(q[4], q[3]); x.lineWidth = q[5]; trace(q[0], q[1], q[2]); }
        x.strokeStyle = gris(-1, ho); x.lineWidth = 1.5; trace(w / 2 + 0.6, poils[nb - 1][1], poils[nb - 1][2]);        // l'ombre sous le bord du coup
        x.strokeStyle = gris(1, hl); x.lineWidth = 1.2; trace(-w / 2 - 0.3, poils[0][1], poils[0][2]);                 // la lumière sur l'arête de la pâte
      }
    }
    var d = x.getImageData(0, 0, n, n).data, V = new Float32Array(n * n);
    for (i = 0; i < n * n; i++) V[i] = (d[i * 4] - 128) / 127;
    cv.width = cv.height = 1;
    return (PINS = V);
  }
  function tuilePinceau(c) {             // les coups de pinceau dans une couleur : vers son ton clair (au-dessus de 0) ou son ton sombre (en dessous)
    var cle = 'pn' + c;
    if (TUI[cle]) return TUI[cle];
    if (++nPIN > 160) nPIN = videTuiles('pn', 1);
    var V = structurePinceau(), n = 128, cv = toile0(n), x = cv.getContext('2d'), im = x.createImageData(n, n), d = im.data;
    var cl = mix(c, BLANC, 0.4), cs = mix(c, fonce(c), 0.62), i, p, v, q;
    for (i = 0, p = 0; i < n * n; i++, p += 4) {
      v = V[i]; q = v >= 0 ? cl : cs; if (v < 0) v = -v;
      d[p] = c[0] + (q[0] - c[0]) * v; d[p + 1] = c[1] + (q[1] - c[1]) * v; d[p + 2] = c[2] + (q[2] - c[2]) * v; d[p + 3] = 255;
    }
    x.putImageData(im, 0, 0);
    return (TUI[cle] = cv);
  }
  function estompe(cv, f) {              // le pastel estompé au doigt : les couleurs fondues entre elles, un peu de poudre au-delà du bord
    var w = cv.width, h = cv.height; if (w < 8 || h < 8) return;
    var src = cv, tw = w, th = h, t;
    while (tw / 2 >= w / f && tw > 8) {  // des réductions de moitié : un flou propre, partout pareil
      tw = Math.round(tw / 2); th = Math.round(th / 2);
      t = document.createElement('canvas'); t.width = tw; t.height = th;
      var tx = t.getContext('2d'); tx.imageSmoothingEnabled = true; tx.drawImage(src, 0, 0, tw, th);
      if (src !== cv) src.width = src.height = 1;
      src = t;
    }
    if (src === cv) return;
    var x = cv.getContext('2d'); x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.imageSmoothingEnabled = true;
    x.globalCompositeOperation = 'source-atop'; x.globalAlpha = 0.5; x.drawImage(src, 0, 0, w, h);
    x.globalCompositeOperation = 'destination-over'; x.globalAlpha = 0.4; x.drawImage(src, 0, 0, w, h);
    x.restore(); src.width = src.height = 1;
  }
  var DPAS = null, LPAS = {};
  function dentsPastel() {               // le grain du papier à pastel : plus fin et plus serré que celui du papier à dessin
    if (DPAS) return DPAS;
    var n = 256, r = alea(5303), A = treillis(128, r), B2 = treillis(64, r), v = new Float32Array(n * n), x, y, i;
    for (y = 0; y < n; y++) for (x = 0; x < n; x++) v[y * n + x] = 0.42 * vn(A, x / 2, y / 2) + 0.18 * vn(B2, x / 4, y / 4) + 0.4 * r();
    egalise(v); DPAS = new Uint8Array(n * n);
    for (i = 0; i < n * n; i++) DPAS[i] = Math.min(255, Math.round(v[i] * 255));
    return DPAS;
  }
  function lutPastel(k1, m) {            // la poudre couvre les bosses du papier et n'entre qu'un peu dans les creux (m : ce qu'il en reste au fond)
    var cle = k1 + '|' + m; if (LPAS[cle]) return LPAS[cle];
    var L = new Uint8Array(65536), a, g, pa, t, f;
    for (a = 0; a < 256; a++) {
      pa = a / 255; t = 1 - pa * k1; f = Math.min(1, pa * 1.12);
      for (g = 0; g < 256; g++) L[(a << 8) | g] = Math.round(255 * f * (m + (1 - m) * lisse(t - 0.16, t + 0.16, g / 255)));
    }
    return (LPAS[cle] = L);
  }
  function poudre(cv, P, gs) {           // le pastel sur le grain : un semis fin et serré de papier entre les grains de poudre
    var w = cv.width, h = cv.height; if (w < 2) return;
    var x = cv.getContext('2d'), im = x.getImageData(0, 0, w, h), d = im.data, G = dentsPastel(), Lt = lutPastel(0.9, P.clair ? 0.14 : 0.3), inv = 1 / Math.max(0.5, gs);
    var gx = new Int32Array(w), X, Y, p, a, row;
    for (X = 0; X < w; X++) gx[X] = (X * inv | 0) & 255;
    for (Y = 0; Y < h; Y++) {
      row = ((Y * inv | 0) & 255) << 8; p = Y * w * 4 + 3;
      for (X = 0; X < w; X++, p += 4) { a = d[p]; if (a) d[p] = Lt[(a << 8) | G[row | gx[X]]]; }
    }
    x.putImageData(im, 0, 0);
  }
  function finitCouleur(co, gs) {        // le grain du papier dans la couleur, selon la technique
    if (TECH === 'pastel') { estompe(co, 4); poudre(co, CR.P, gs); }   // estompé au doigt, puis le grain du papier à pastel
    else if (TECH === 'peinture') relief(co, gs);                     // la peinture couvre le grain ; la pâte prend un peu de relief
    else crayonne(co, CR.P.k, gs);
  }
  function relief(cv, gs) {              // l'empâtement : la lumière vient d'en haut à gauche, chaque crête de pâte s'éclaire d'un côté et s'ombre de l'autre
    var w = cv.width, h = cv.height; if (w < 8 || h < 8) return;
    var x = cv.getContext('2d'), im = x.getImageData(0, 0, w, h), d = im.data, o = Math.max(1, Math.round(gs)), s = new Uint8ClampedArray(d);
    var dp = (o * w + o) * 4, X, Y, p, q, r2, e;
    for (Y = o; Y < h - o; Y++) {
      p = (Y * w + o) * 4;
      for (X = o; X < w - o; X++, p += 4) {
        if (s[p + 3] < 200) continue;
        q = p - dp; r2 = p + dp; if (s[q + 3] < 200 || s[r2 + 3] < 200) continue;
        e = ((s[q] + s[q + 1] + s[q + 2]) - (s[r2] + s[r2 + 1] + s[r2 + 2])) * 0.16;
        e = e > 20 ? 20 : e < -20 ? -20 : e;
        d[p] = s[p] + e; d[p + 1] = s[p + 1] + e; d[p + 2] = s[p + 2] + e;
      }
    }
    x.putImageData(im, 0, 0);
  }
  function zTech() { return TECH === 'peinture' ? 1.25 : 1; }                   // les coups de pinceau, plus larges que les traits du crayon
  function angDeg(a) { return TECH === 'peinture' ? a + 0.06 : a - 1.1; }      // la deuxième couleur : le crayon croise ses traits, le pinceau suit les siens
  function eclaircit() { return CR.P.clair && TECH !== 'peinture'; }           // le reflet : sur papier clair le crayon appuie moins ; la peinture couvre, elle pose du clair
  function toucheClaire(x, cx, cy, rr, c, ang, rt) {   // le reflet peint : une touche plus claire, en coups de pinceau, plus dense au milieu
    x.save(); x.fillStyle = motifR(x, tuileC(mix(c, BLANC, 0.42), CR.P.dens), CR.z * zTech(), ang, rt || CR.rt);
    [[0.92, 0.18], [0.64, 0.24], [0.38, 0.3]].forEach(function (q) { x.globalAlpha = q[1]; x.beginPath(); x.arc(cx, cy, rr * q[0], 0, TAU); x.fill(); });
    x.restore();
  }
  function bordPeint(x, ch, c, ang, rt, f) {   // le bord d'un aplat peint : le pinceau dépasse un peu, par endroits, et plus ou moins (f : moins près d'un voisin)
    var px = CR.px * (f || 1), d = [], e = [], i;
    for (i = 0; i < 6; i++) { d.push((3 + rt() * 12) * px, (2 + rt() * 9) * px); e.push((2 + rt() * 6) * px, (4 + rt() * 14) * px); }
    x.save(); x.lineCap = 'round'; x.lineJoin = 'round';
    x.strokeStyle = motifR(x, tuileC(c, CR.P.dens), CR.z * zTech(), ang, rt);
    x.globalAlpha = 0.9; x.lineWidth = 3 * px; x.stroke(ch);                                         // le bord couvert
    x.setLineDash(d); x.lineDashOffset = rt() * 40 * px; x.lineWidth = 5.2 * px; x.stroke(ch);      // ici et là, la peinture dépasse
    x.setLineDash(e); x.lineDashOffset = rt() * 40 * px; x.lineWidth = 7 * px; x.globalAlpha = 0.75; x.stroke(ch);
    x.restore();
  }

  function flou(cv) {           // une copie très floue (réduite puis agrandie) : la lueur d'une couronne, faite une seule fois
    var a = toile0(Math.max(8, Math.round(cv.width / 4))); a.getContext('2d').drawImage(cv, 0, 0, a.width, a.width);
    var b = toile0(Math.max(4, Math.round(cv.width / 12))); b.getContext('2d').drawImage(a, 0, 0, b.width, b.width);
    return b;
  }


  function spirale(m, p) {        // la spirale de la transe : des bras fins, du cœur vers le bord, dans la lueur de la palette
    var S = m.S, u = S / 2 * U, k = Math.max(0.6, S / 800), cs = Math.ceil(2 * u + 24 * k), cv = toile0(cs), L3 = p.lueur || OR;
    var x = cv.getContext('2d'); x.translate(cs / 2, cs / 2); x.scale(u, u); x.lineCap = 'round'; x.lineJoin = 'round';
    for (var i = 0; i < m.bras; i++) {
      var pts = [];
      for (var j = 0; j <= 96; j++) { var th = j / 96 * 5.2, ra = 0.04 * Math.exp(0.62 * th), a = i * TAU / m.bras + th; pts.push([ra * Math.cos(a), ra * Math.sin(a)]); }
      for (var s = 0; s < 8; s++) {     // le trait s'épaissit vers le bord, comme un coup de pinceau
        var c = new Path2D(), j0 = s * 12, w = (0.6 + s * 0.42) * k / u;
        c.moveTo(pts[j0][0], pts[j0][1]); for (j = j0 + 1; j <= j0 + 12; j++) c.lineTo(pts[j][0], pts[j][1]);
        x.lineWidth = w + 1.6 * k / u; x.strokeStyle = rgba(p.encre, 0.5); x.stroke(c);
        x.lineWidth = w; x.strokeStyle = rgba(L3[1], 1); x.stroke(c);
        x.lineWidth = w * 0.4; x.strokeStyle = rgba(L3[2], 0.9); x.stroke(c);
      }
    }
    m.spi = cv; m.spiFl = flou(cv);
  }

  // ───────────── une image ─────────────
  function compose(x, S, t, m, an, aS, kt) {
    var u = S / 2 * U, k = Math.max(0.6, S / 800), z = S / m.S, calme = M.reduit, L3 = m.lu || OR, i, w;
    var amp = calme ? 0 : 0.011 + 0.01 * kt, per = 11 - 2 * kt, ks = calme ? 0 : kS;   // ks : la respiration 5-5 (2a ter) remplace le souffle ordinaire
    x.drawImage(m.fond, 0, 0, S, S);
    x.save(); x.translate(S / 2, S / 2);
    if (kt > 0.01) {                             // en transe, la lumière de la palette monte du fond
      var lt = x.createRadialGradient(0, 0, 0, 0, 0, u); lt.addColorStop(0, rgba(L3[2], (m.clair ? 0.12 : 0.22) * kt)); lt.addColorStop(1, rgba(L3[1], 0));
      x.fillStyle = lt; x.fillRect(-S / 2, -S / 2, S, S);
    }
    for (i = m.c.length - 1; i >= 0; i--) {    // de l'extérieur vers le cœur ; chaque couronne respire avec un léger retard
      var c = m.c[i], s = 1 + (1 - ks) * amp * Math.sin(TAU * t / per - i * 0.9) + 0.05 * ks * bSouf;
      w = c.cv.width * z * s; x.save(); x.rotate(an[i]);
      x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.drawImage(c.cv, -w / 2, -w / 2, w, w);
      x.restore();
    }
    x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
    if (kt > 0.01 && m.spi) {                    // la spirale, puis sa lueur
      x.save(); x.rotate(aS); w = m.spi.width * z;
      x.globalAlpha = 0.62 * kt; x.drawImage(m.spi, -w / 2, -w / 2, w, w);
      x.globalCompositeOperation = 'screen'; x.globalAlpha = 0.45 * kt; x.drawImage(m.spiFl, -w / 2, -w / 2, w, w); x.restore();
      x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
    }
    if (kt > 0.01 && !calme) {                   // des anneaux de lumière qui s'éloignent lentement du centre (Néon : de toutes ses couleurs)
      for (i = 0; i < 5; i++) {
        var g0 = t / 16 + i / 5, f = g0 % 1, cl = m.arc ? m.arc[((Math.floor(g0) * 5 - i) % m.arc.length + m.arc.length) % m.arc.length] : (m.clair ? L3[1] : L3[2]);
        x.lineWidth = (1 + 1.6 * f) * k; x.strokeStyle = rgba(cl, 0.34 * kt * Math.sin(Math.PI * f));
        x.beginPath(); x.arc(0, 0, (0.06 + 0.94 * Math.pow(f, 1.35)) * u, 0, TAU); x.stroke();
      }
    }
    x.restore(); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1;
  }

  // ───────────── les couleurs, en ronds coloriés au crayon sur un bout de papier ─────────────
  var nTG = 0;
  function tuileGrain(c, P) {            // la couleur déjà posée sur le grain du papier, selon la technique : le dessin n'a pas à repasser pixel par pixel
    var cle = 'g' + TECH + c + '|' + P.dens + '|' + P.k;
    if (TUI[cle]) return TUI[cle];
    if (++nTG > 48) { for (var q in TUI) if (q.charAt(0) === 'g') delete TUI[q]; nTG = 1; }
    var t = tuileTech(c, P.dens), cv = toile0(256), x = cv.getContext('2d');
    x.drawImage(t, 0, 0); x.drawImage(t, 128, 0); x.drawImage(t, 0, 128); x.drawImage(t, 128, 128);
    if (TECH === 'pastel') poudre(cv, P, 1); else if (TECH !== 'peinture') crayonne(cv, P.k, 1);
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
  function peintRond(cv, c, P, plein) {  // un rond colorié au crayon, sur un bout de papier, cerné d'encre (plein : l'encre elle-même)
    var n = cv.width, x = cv.getContext('2d'), u = n * 0.46, rt = alea(hash(String(c)) + n), ch = new Path2D();
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, n, n); x.translate(n / 2, n / 2); x.scale(u, u);
    x.fillStyle = rgba(P.fond, 1); x.beginPath(); x.arc(0, 0, 1.06, 0, TAU); x.fill();
    ch.arc(0, 0, 0.8, 0, TAU);
    if (plein) { x.fillStyle = rgba(c, P.ea); x.fill(ch); }
    else remplit(x, ch, c, P, 1 / u, rt, 'nonzero', 0.6, 0);
    x.lineWidth = Math.max(1, n / 42) / u; x.strokeStyle = rgba(P.encre, 0.9 * P.ea); x.stroke(ch);
    x.setTransform(1, 0, 0, 1, 0, 0);
  }
  function peintPastilles() {
    nuB.forEach(function (b) {
      var cv = b.querySelector('canvas'), q = NU[NK.indexOf(b.getAttribute('data-c'))]; if (!cv || !q) return;
      peintRond(cv, q.c, PAP.creme); b.classList.add('md-peint');
    });
  }

  // ───────────── la couleur du dessin : elle reste celle qu'on a touchée, jusqu'à ce qu'on en touche une autre ─────────────
  // 2e (12-12, Edouard : « certains outils ne marchent pas avec le changement de couleur ») : tous les outils prennent ta couleur,
  // l'encre comprise. L'encre du papier est une couleur de plus, la première du panneau : elle garde le trait d'encre d'avant et
  // vaut pour tous les outils. En Dessin, toucher une couleur du nuancier la prend pour dessiner (elle entre dans le panneau).
  var pkB = [], ENC = 'encre', recents = [];
  function nomCoul(k) { if (k === ENC) return String(T.encre || 'Encre'); var q = NU[NK.indexOf(k)]; return q ? String(q.n) : String(k); }
  function rgbCoul(k) { if (k === ENC) return papierDessin().encre; var q = NU[NK.indexOf(k)]; return q ? q.c : [128, 128, 128]; }
  function coulDe(tr) { return tr.k === ENC ? papierDessin().encre : tr.col; }   // l'encre suit le papier (même s'il change après)
  function coulD() { return reg.m.dessin.coul; }
  function pkValide() {                  // si la couleur touchée n'est plus parmi tes couleurs (autre palette), la plus proche d'elle
    var l = coulD(); if (reg.pk === ENC || l.indexOf(reg.pk) >= 0) return;
    var c0 = NK.indexOf(reg.pk) >= 0 ? rgbCoul(reg.pk) : null, best = l[0], bd = Infinity;
    if (c0) l.forEach(function (k) { var c = rgbCoul(k), d = 0.3 * Math.pow(c[0] - c0[0], 2) + 0.59 * Math.pow(c[1] - c0[1], 2) + 0.11 * Math.pow(c[2] - c0[2], 2); if (d < bd) { bd = d; best = k; } });
    reg.pk = best;
  }
  function construitBarre() {            // un rond par couleur choisie ; toucher l'un en fait la couleur du dessin
    if (!el.pcl) return;
    pkValide(); el.pcl.textContent = '';
    pkB = [ENC].concat(coulD()).map(function (k) {
      var b = document.createElement('button'), cv = document.createElement('canvas');
      b.type = 'button'; b.className = 'md-pk'; b.setAttribute('role', 'radio'); b.setAttribute('data-c', k);
      b.setAttribute('aria-label', nomCoul(k)); b.title = nomCoul(k);
      cv.width = cv.height = 80; cv.setAttribute('aria-hidden', 'true'); b.appendChild(cv); el.pcl.appendChild(b);
      peintRond(cv, rgbCoul(k), papierDessin(), k === ENC);
      return b;
    });
    barreUI(false);
  }
  function barreUI(dit) {
    pkValide();
    pkB.forEach(function (b) { var on = b.getAttribute('data-c') === reg.pk; b.setAttribute('aria-checked', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; });
    var c = rgbCoul(reg.pk), P = papierDessin(), nom = nomCoul(reg.pk);
    if (el.pcn) ecrit(el.pcn, nom);
    if (el.pcg) peintRond(el.pcg, c, P, reg.pk === ENC);
    if (el.pk0c) peintRond(el.pk0c, c, P, reg.pk === ENC);
    if (el.pk0) { var l = M.t('pk_aria', { c: nom }); el.pk0.setAttribute('aria-label', l); el.pk0.title = l; }
    if (!dit) return;
    if (el.pdire) { el.pdire.textContent = ''; setTimeout(function () { el.pdire.textContent = M.t('pc_dire', { c: nom }); }, 60); }
    if (el.pcb && !M.reduit) { el.pcb.classList.remove('md-pulse'); void el.pcb.offsetWidth; el.pcb.classList.add('md-pulse'); }
  }
  function choisitCouleur(k) {
    if (k !== ENC && coulD().indexOf(k) < 0) return;
    var i = recents.indexOf(k); if (i >= 0) recents.splice(i, 1); recents.push(k);
    reg.pk = k; garde(); barreUI(true); evoTouche();
  }
  function prendCouleur(k) {             // en Dessin, une couleur du nuancier devient ta couleur ; absente du panneau, elle y entre
    var o = reg.m.dessin, l = o.coul.slice();
    if (NK.indexOf(k) < 0) return;
    if (l.indexOf(k) < 0) {
      if (l.length >= MAXC) {            // panneau plein : la couleur touchée il y a le plus longtemps laisse sa place (jamais celle en cours)
        var part = l.filter(function (q) { return q !== reg.pk && recents.indexOf(q) < 0; })[0] ||
                   recents.filter(function (q) { return q !== reg.pk && l.indexOf(q) >= 0; })[0];
        l = l.filter(function (q) { return q !== part; });
      }
      o.coul = nettoie(l.concat([k])); nuUI(false); construitBarre();
    }
    choisitCouleur(k);
  }
  function versBarre() {                 // le petit rond du coin mène à la barre des couleurs, la couleur en cours prête au clavier
    if (!el.pcb) return;
    var b = pkB.filter(function (q) { return q.getAttribute('aria-checked') === 'true'; })[0];
    if (el.pcb.scrollIntoView) el.pcb.scrollIntoView({ block: 'nearest', behavior: M.reduit ? 'auto' : 'smooth' });
    if (b) setTimeout(function () { try { b.focus({ preventScroll: true }); } catch (e) { b.focus(); } }, M.reduit ? 0 : 320);
  }
  if (el.pcl) el.pcl.addEventListener('keydown', function (e) {   // les flèches passent d'une couleur à l'autre (boutons radio)
    var i = pkB.indexOf(document.activeElement); if (i < 0) return;
    var k = e.key, j = k === 'ArrowRight' || k === 'ArrowDown' ? i + 1 : k === 'ArrowLeft' || k === 'ArrowUp' ? i - 1 : k === 'Home' ? 0 : k === 'End' ? pkB.length - 1 : null;
    if (j === null) return;
    e.preventDefault(); j = (j + pkB.length) % pkB.length; choisitCouleur(pkB[j].getAttribute('data-c')); pkB[j].focus();
  });

  // ───────────── dessin : chaque trait se répète en symétrie, à l'encre et au crayon de couleur ─────────────
  // Six outils de trait : encre (un trait de plume qui s'affine aux deux bouts), crayon, forme (la boucle tracée, coloriée et
  // cernée d'encre), ruban, pétales (une guirlande de feuilles), points (des points qui diminuent par huit). Et trois outils
  // de plus : motifs, couronne, colorier (plus bas). Ce qui est posé cache ce qui est dessous ; le grain du papier reste visible.
  // L'historique garde tout dans l'ordre (traits, motifs, couronnes, dessin à colorier, zones coloriées) : « Annuler » retire
  // toujours le dernier geste.
  // 2g : l'historique. Chaque geste (un trait, un motif, une couronne, une zone coloriée, un autre dessin à colorier) et chaque
  // « Effacer » y entre ; « Annuler » le défait pas à pas, « Rétablir » le refait. Un geste neuf efface ce qui restait à rétablir.
  var traits = [], histo = [], refaire = [], enCours = null, couche = null, vif = null, vifSale = true, angD = 0, geste = 0, nTr = 0;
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
  function geoTrait(tr, mat, d0, q, c0) {   // les opérations d'un trait, dans l'ordre : gommer dessous, colorier, encrer
    var t = adoucit(tr.p), cl = mix(c0, BLANC, 0.26), ch, A, Bp, V, H, tout;
    if (mat === 'encre') return [{ op: 'plein', ch: plume(t, d0, false), c: tr.k === ENC ? 'encre' : c0 }];   // 2e : la plume prend ta couleur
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
    if (tr.mat === 'motifs' || tr.mat === 'couronne') { peintPose(x, tr, u); return; }
    if (!TAILLES[tr.mat]) return;        // le dessin à colorier et ses zones ne sont pas des traits (voir plus bas)
    var mat = tr.mat, iw = Math.max(0, C.traits.indexOf(tr.w)), d0 = TAILLES[mat][iw] * k / u, q = k / u, c0 = coulDe(tr), cc = String(c0);
    if (!tr.geo || tr.geoN !== tr.p.length || tr.geoD !== d0 || tr.geoC !== cc) { tr.geo = geoTrait(tr, mat, d0, q, c0); tr.geoN = tr.p.length; tr.geoD = d0; tr.geoC = cc; }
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
    evoRazD(0);                          // le dessin change (annuler, effacer, papier, technique, taille) : la métamorphose repart de lui
    if (!couche) return;
    var x = couche.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, couche.width, couche.height);
    traits.forEach(function (tr) { rendTrait(x, tr, couche.width); });
    vifSale = true; gabSale = true;
  }
  function refaitVif() {                 // le dessin et, par-dessus, le geste en cours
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
    var gb = gabarit(), fv = fonduD();     // le dessin à colorier, sous tout le reste ; fv : l'image d'avant, pendant un fondu
    if (avecReperes && !gb) {              // les axes de symétrie, au crayon, à peine marqués (sous le dessin, qu'il soit transformé ou non)
      var vide = !traits.length && !enCours;
      x.strokeStyle = rgba(P.guide, vide ? 0.36 : 0.14); x.lineWidth = k; x.setLineDash([2 * k, 7 * k]); x.beginPath(); x.arc(0, 0, u, 0, TAU);
      for (var i = 0; i < reg.sym; i++) { var a = i * TAU / reg.sym; x.moveTo(0, 0); x.lineTo(Math.cos(a) * u, Math.sin(a) * u); }
      x.stroke(); x.setLineDash([]);
    }
    // 2e : un vrai fondu enchaîné. Les images sont transparentes hors des traits : l'image de maintenant vient (1 - fv) pendant que
    // celle d'avant s'en va (fv). Sinon les traits nouveaux paraîtraient d'un coup entre les anciens. Un trait en cours se voit tout de suite.
    if (EVD.cv && !enCours) { x.globalAlpha = 1 - fv; x.drawImage(EVD.cv, -S / 2, -S / 2, S, S); x.globalAlpha = 1; finitFondu(x, S, fv); x.restore(); return; }   // la métamorphose
    var av = enCours ? 1 : 1 - fv;
    x.globalAlpha = av;
    if (gb) { var gw = gb.width * S / gb.S0; x.drawImage(gb, -gw / 2, -gw / 2, gw, gw); }
    if (enCours) { if (vifSale || !vif) refaitVif(); x.drawImage(vif, -S / 2, -S / 2, S, S); }
    else if (couche) x.drawImage(couche, -S / 2, -S / 2, S, S);
    x.globalAlpha = 1;
    finitFondu(x, S, fv);
    x.restore();
  }
  function point(e) {
    var b = el.cv.getBoundingClientRect(), x = ((e.clientX - b.left) / b.width * 2 - 1) / U, y = ((e.clientY - b.top) / b.height * 2 - 1) / U;
    var c = Math.cos(-angD), s = Math.sin(-angD); return [x * c - y * s, x * s + y * c];
  }
  function ajoute(tr) { evoRazD(0); traits.push(tr); histo.push({ tr: tr }); refaire = []; }
  el.cv.addEventListener('pointerdown', function (e) {
    if (reg.mode !== 'dessin' || e.button > 0) return;
    e.preventDefault(); try { el.cv.setPointerCapture(e.pointerId); } catch (er) {}
    evoRazD(600);                        // 2e : pendant la métamorphose, toucher le dessin le fait revenir tel que tu l'as fait
    pkValide(); geste = performance.now() / 1000;
    var p = point(e), col = rgbCoul(reg.pk);
    if (reg.mat === 'colorier') { colorieZone(p, e); return; }
    if (reg.mat === 'motifs') enCours = { id: ++nTr, mat: 'motifs', motif: reg.motif, p: [p], s: reg.sym, m: reg.miroir, w: reg.trait, k: reg.pk, col: col };
    else if (reg.mat === 'couronne') enCours = { id: ++nTr, mat: 'couronne', type: reg.couronne, p: [p], s: reg.sym, w: reg.trait, k: reg.pk, col: col };
    else enCours = { id: ++nTr, p: [p], s: reg.sym, m: reg.miroir, w: reg.trait, k: reg.pk, col: col, mat: reg.mat };
    vifSale = true; el.aide.hidden = true; demande();
  });
  el.cv.addEventListener('pointermove', function (e) {
    if (!enCours) return;
    if (enCours.mat === 'motifs' || enCours.mat === 'couronne') { enCours.p = [point(e)]; vifSale = true; demande(); return; }   // le motif suit le doigt jusqu'au lâcher
    var lst = (e.getCoalescedEvents && e.getCoalescedEvents()) || []; if (!lst.length) lst = [e];
    for (var i = 0; i < lst.length; i++) {
      var q = point(lst[i]), l = enCours.p[enCours.p.length - 1];
      if (Math.abs(q[0] - l[0]) + Math.abs(q[1] - l[1]) > 0.004) { enCours.p.push(q); vifSale = true; }
    }
    demande();
  });
  function lache() {
    if (!enCours || !couche) { enCours = null; return; }
    var tr = enCours; enCours = null; ajoute(tr);
    rendTrait(couche.getContext('2d'), tr, couche.width); vifSale = true;
    geste = performance.now() / 1000; boutons(); demande();
  }
  el.cv.addEventListener('pointerup', lache); el.cv.addEventListener('pointercancel', lache);
  function annule() {                    // 2g : défait le dernier geste, ou « Effacer » (le dessin revient)
    if (enCours) return;
    var op = histo.pop() || (traits.length ? { tr: traits[traits.length - 1] } : null);
    if (!op) return;
    evoTouche();                         // pendant la métamorphose : le dessin revient en fondu, sans le geste défait
    if (op.efface) traits = op.efface; else traits.pop();
    refaire.push(op); apresHisto('annule_dire');
  }
  function retablit() {                  // 2g : refait le dernier geste défait
    if (enCours || !refaire.length) return;
    var op = refaire.pop();
    evoTouche();
    if (op.efface) { op.efface = traits; traits = []; } else traits.push(op.tr);
    histo.push(op); apresHisto('retabli_dire');
  }
  function apresHisto(cle) {
    refaitCouche();
    var e = etatGab();                   // le dessin à colorier revenu par « Annuler » : le choix du panneau le suit
    if (e.fam && e.fam !== reg.gab) { reg.gab = e.fam; var r = $('#md-gab-' + e.fam); if (r) r.checked = true; garde(); }
    outilsUI(); boutons(); dire(M.t(cle)); demande();
  }
  function efface() { if (!traits.length) return; histo.push({ efface: traits }); refaire = []; traits = []; refaitCouche(); outilsUI(); boutons(); M.bulle(M.t('efface_ok')); demande(); }
  function boutons() {
    el.annuler.disabled = !traits.length && !histo.length; if (el.retablir) el.retablir.disabled = !refaire.length; el.effacer.disabled = !traits.length;
    var vide = !traits.length && !enCours;
    el.aide.hidden = !(reg.mode === 'dessin' && vide && reg.mat !== 'colorier');
    var a = (T.aides || {})[reg.mat === 'motifs' || reg.mat === 'couronne' ? reg.mat : 'trait']; if (a) ecrit(el.aide, a);
  }

  // ───────────── motifs et couronnes : peints par le même crayon que les mandalas ─────────────
  // Même fonction « colorie » que les mandalas de méditation et de transe : deux passages de crayon croisés, une deuxième
  // nuance fondue depuis la base ou la pointe, un bord plus appuyé, un endroit plus clair, puis l'encre, les détails et les
  // reflets. Sur le dessin, le crayon est déjà posé sur le grain du papier (aucun passage pixel par pixel à chaque toucher).
  function tuileC(c, d) { return CR.tuile ? CR.tuile(c) : tuileTech(c, d); }   // le dessin a sa tuile ; sinon celle de la technique
  function crayonDessin(u) {             // le crayon du dessin : le papier choisi, et le crayon déjà posé sur son grain
    var P = papierDessin(), gs = Math.max(0.8, u * 2 / U / 1000);
    return { P: P, z: gs / u, px: gs / u, rt: alea(7), tuile: function (c) { return tuileGrain(c, P); } };
  }
  function teinteDe(c, t) { return t === 1 ? ombreDe(c) : t === 2 ? mix(c, BLANC, 0.3) : t === 3 ? mix(ombreDe(c), sombreDe(), 0.3) : c; }
  function peintZone(L, z, c, rt, net) {   // une forme : ce qui est dessous s'efface, le crayon (si elle a sa couleur), l'encre, les détails
    var o = z.o || {}, cache = o.cache == null ? 2 : o.cache, w = z.w || 1.8;
    if (c && z.parts) {
      if (cache) masque(L, z.ch, o.regle, cache === 2);
      z.parts.forEach(function (q, i) { colorie(L, q.ch, { c: teinteDe(c, q.t), lw: o.lw == null ? 0.006 : o.lw, ang: (o.ang || 0.5) + i * 0.9, deborde: 0, rt: rt, lum: q.lum }); });
    } else if (c) {
      colorie(L, z.ch, { c: c, c2: o.c2 ? (o.c2 === 'f' ? ombreDe(c) : mix(c, BLANC, 0.38)) : null, a: o.a, b: o.b, vers: o.vers, lw: o.lw, ang: o.ang,
                         lum: o.lum, regle: o.regle, cache: cache, deborde: net ? 0 : o.deborde, rt: rt });
    } else if (cache) masque(L, z.ch, o.regle, cache === 2);
    encre(L, z.ch, w);
    (z.det || []).forEach(function (d) { encre(L, d, w * 0.55, 0.9); });
    if (c) (z.pts || []).forEach(function (q) { gel(L, q[0], q[1], q[2], BLANCGEL, 0.85); });
  }
  function rotP(t, a) { var ca = Math.cos(a), sa = Math.sin(a); return t.map(function (q) { return [q[0] * ca - q[1] * sa, q[0] * sa + q[1] * ca]; }); }
  function zoneFacette(r0, rm, dm, r1, a, w) {   // une pointe d'étoile à deux faces (claire, sombre) : une seule zone
    var sx = rm * Math.cos(dm), sy = rm * Math.sin(dm), P = rotP([[r0, 0], [sx, sy], [r1, 0], [sx, -sy]], a || 0);
    return { ch: pPoly(P), parts: [{ ch: pPoly([P[0], P[1], P[2]]), t: 2 }, { ch: pPoly([P[0], P[2], P[3]]), t: 1 }], o: { lw: 0.007, ang: 0.4 }, w: w || 1.9, det: [chemin([P[0], P[2]])] };
  }
  // les huit motifs, entre r0 et r1 le long de l'axe (la base vers le centre) ; wmax : la demi-largeur qui reste libre
  function zonesMotif(nom, r0, r1, wmax) {
    var L = r1 - r0, w, i, Z = [];
    if (nom === 'lotus') {
      w = Math.min(L * 0.38, wmax);
      Z.push({ ch: pLotus(r0, r1, w, 0.9), o: { c2: 'f', a: r0, b: r1, vers: 'base', lw: 0.012, ang: 0.6, lum: [r0 + L * 0.42, -w * 0.35, w * 0.6] }, w: 2,
               det: [pLotus(r0 + L * 0.14, r1 - L * 0.12, w * 0.46, 0.9), chemin([[r0 + L * 0.24, 0], [r1 - L * 0.3, 0]])], pts: [[r1 - L * 0.1, 0, Math.max(0.004, w * 0.1)]] });
    } else if (nom === 'goutte') {
      w = Math.min(L * 0.34, wmax);
      Z.push({ ch: pGoutte(r0, r1, w), o: { c2: 'c', a: r0, b: r1, vers: 'pointe', lw: 0.012, ang: 0.8, lum: [r0 + w * 0.85, -w * 0.3, w * 0.75] }, w: 2,
               det: [pGoutte(r0 + L * 0.13, r1 - L * 0.15, w * 0.5)], pts: [[r0 + w * 0.7, -w * 0.32, Math.max(0.004, w * 0.16)]] });
    } else if (nom === 'feuille') {
      w = Math.min(L * 0.3, wmax);
      var fe = new Path2D(), nv = new Path2D(); feuilleP(fe, r0, 0, 0, L, w);
      nv.moveTo(r0 + L * 0.05, 0); nv.lineTo(r1 - L * 0.1, 0);
      for (i = 0; i < 3; i++) { var xn = r0 + L * (0.22 + 0.19 * i); nv.moveTo(xn, 0); nv.lineTo(xn + L * 0.13, w * 0.62); nv.moveTo(xn, 0); nv.lineTo(xn + L * 0.13, -w * 0.62); }
      Z.push({ ch: fe, o: { c2: 'f', a: r0, b: r1, vers: 'base', lw: 0.01, ang: 0.5, lum: [r0 + L * 0.5, -w * 0.4, w * 0.6] }, w: 1.9, det: [nv] });
    } else if (nom === 'pointe') {
      w = Math.min(L * 0.3, wmax);
      Z.push(zoneFacette(r0, r0 + L * 0.38, Math.atan2(w, r0 + L * 0.38), r1, 0, 1.9));
      Z[0].pts = [[r0 + L * 0.42, w * 0.3, Math.max(0.004, w * 0.12)]];
    } else if (nom === 'anneau') {
      var R = Math.min(L / 2, wmax * 1.2), bw = R * 0.4, m = r0 + L / 2, an = new Path2D(), mi = new Path2D();
      an.arc(m, 0, R, 0, TAU); an.moveTo(m + R - bw, 0); an.arc(m, 0, R - bw, 0, TAU, true);
      mi.arc(m, 0, R - bw / 2, 0, TAU);
      Z.push({ ch: an, o: { regle: 'evenodd', lw: 0.006, ang: 0.7, lum: [m - R * 0.55, -R * 0.55, bw * 0.9] }, w: 1.8, det: [mi], pts: [[m - R * 0.6, -R * 0.6, bw * 0.18]] });
      var cq = new Path2D(); cq.arc(m, 0, Math.max(0.006, (R - bw) * 0.42), 0, TAU);
      Z.push({ ch: cq, o: { lw: 0.004, ang: 1.2, cache: 1 }, w: 1.3, pts: [[m - R * 0.12, -R * 0.12, Math.max(0.003, R * 0.08)]] });
    } else if (nom === 'rayon') {
      w = Math.min(L * 0.17, wmax);
      Z.push({ ch: pRayon(r0, r1, w), o: { c2: 'c', a: r0, b: r1, vers: 'pointe', lw: 0.008, ang: 0.3, lum: [r0 + L * 0.22, 0, w * 0.9] }, w: 1.8,
               det: [chemin([[r0 + L * 0.08, 0], [r1 - L * 0.16, 0]])] });
      var bo = new Path2D(); bo.arc(r1 + L * 0.06, 0, Math.max(0.006, w * 0.42), 0, TAU);
      Z.push({ ch: bo, o: { lw: 0.004, ang: 0.6 }, w: 1.4, pts: [[r1 + L * 0.06 - w * 0.13, -w * 0.13, Math.max(0.003, w * 0.13)]] });
    } else if (nom === 'vague') {
      w = Math.min(L * 0.32, wmax);
      var cb = Math.min(1.2, 0.7 * L / Math.max(0.12, r0 + L / 2));
      Z.push({ ch: pVirgule(r0, r1, w, cb), o: { lw: 0.011, ang: 0.6, lum: [r0 + L * 0.15, 0, w * 0.8] }, w: 2,
               det: [pVirgule(r0 + L * 0.06, r0 + L * 0.7, w * 0.42, cb * 0.62)], pts: [[r0 + L * 0.13, -w * 0.3, Math.max(0.004, w * 0.16)]] });
    } else {                             // cristal : un prisme taillé, quatre faces
      w = Math.min(L * 0.26, wmax);
      var E0 = [r0, 0], E1 = [r0 + L * 0.26, w], E2 = [r1 - L * 0.22, w * 0.9], E3 = [r1, 0], E4 = [r1 - L * 0.22, -w * 0.9], E5 = [r0 + L * 0.26, -w], Mx = [r0 + L * 0.44, 0];
      Z.push({ ch: pPoly([E0, E1, E2, E3, E4, E5]), parts: [{ ch: pPoly([E0, E1, Mx]), t: 2, lum: [r0 + L * 0.25, w * 0.4, w * 0.5] }, { ch: pPoly([E1, E2, E3, Mx]), t: 0 },
               { ch: pPoly([E0, Mx, E5]), t: 1 }, { ch: pPoly([Mx, E3, E4, E5]), t: 3 }], o: { lw: 0.006, ang: 0.3 }, w: 2,
               det: [chemin([E1, Mx, E5]), chemin([E0, Mx, E3])], pts: [[r0 + L * 0.3, w * 0.42, Math.max(0.004, w * 0.13)]] });
    }
    return Z;
  }
  var TRF = { fin: 0.78, moyen: 1, large: 1.3 };
  function peintPose(x, tr, u) {         // un motif posé en symétrie, ou toute une couronne ; x est centré, en pixels
    var sv = CR, Lp = { c: x, t: x }, p = tr.p[tr.p.length - 1], rho = Math.hypot(p[0], p[1]), th = Math.atan2(p[1], p[0]), f = TRF[tr.w] || 1, i, n, c0 = coulDe(tr);
    CR = crayonDessin(u);
    x.save(); x.scale(u, u); x.lineJoin = 'round'; x.lineCap = 'round';
    if (tr.mat === 'motifs') {           // la taille suit la distance au centre (et le réglage Trait) ; pointé vers le bord
      var Lm = Math.min(0.32, 0.08 + 0.17 * rho) * f, r0 = Math.max(0.025, Math.min(rho - Lm / 2, 1 - Lm)), r1 = r0 + Lm;
      var wmax = Math.max(0.016, (r0 + Lm * 0.45) * Math.sin(Math.PI / tr.s) * 0.98), Z = zonesMotif(tr.motif, r0, r1, wmax), mm = tr.m ? 2 : 1;
      for (i = 0; i < tr.s * mm; i++) {
        x.save(); x.rotate(Math.floor(i / mm) * TAU / tr.s); if (i % mm) x.scale(1, -1); x.rotate(th);
        var rt = alea(hash('m' + tr.id + '.' + i));
        Z.forEach(function (z, zi) { peintZone(Lp, z, zi ? mix(c0, BLANC, 0.3) : c0, rt); });   // la petite pièce d'un motif : un ton plus clair
        x.restore();
      }
    } else {                             // une couronne au rayon touché : perles, pétales ou anneaux entrelacés
      var R = Math.max(0.07, Math.min(rho, 0.965)), c = c0, cl = mix(c, BLANC, 0.3);
      if (tr.type === 'perles') {
        var rb = Math.min(0.045, 0.016 + 0.024 * R) * f; n = Math.max(6, Math.round(TAU * R / (rb * 2.7)));
        rb = Math.min(rb, R * Math.sin(Math.PI / n) * 0.9);
        var tout = new Path2D(), pts = [];
        for (i = 0; i < n; i++) { var a = th + i * TAU / n, px = R * Math.cos(a), py = R * Math.sin(a); tout.moveTo(px + rb, py); tout.arc(px, py, rb, 0, TAU); pts.push([px, py]); }
        colorie(Lp, tout, { c: c, lw: rb * 0.3, ang: 0.6, cache: 2, deborde: 0, rt: alea(hash('c' + tr.id)) });
        encre(Lp, tout, 1.5);
        pts.forEach(function (q) { gel(Lp, q[0] - rb * 0.32, q[1] - rb * 0.32, rb * 0.3, BLANCGEL, 0.85); });
      } else if (tr.type === 'petales') {
        var Lq = Math.min(0.2, 0.07 + 0.1 * R) * f; n = tr.s * Math.max(1, Math.round(TAU * R / (Lq * 0.85) / tr.s));
        var wq = Math.min(Lq * 0.4, R * Math.sin(Math.PI / n) * 1.05), q0 = Math.max(0.02, Math.min(R - Lq / 2, 1 - Lq)), Zq = zonesMotif('lotus', q0, q0 + Lq, wq);
        for (i = 0; i < n; i++) {
          x.save(); x.rotate(th + i * TAU / n); var rq = alea(hash('c' + tr.id + '.' + i));
          Zq.forEach(function (z) { peintZone(Lp, z, i % 2 ? cl : c, rq); }); x.restore();
        }
      } else {
        var w3 = Math.min(0.032, 0.012 + 0.018 * R) * f; n = Math.max(5, Math.round(TAU * R / (0.12 * f)));
        var ro = R * Math.sin(Math.PI / n) / 0.78, rb3 = [];
        for (i = 0; i < n; i++) { var b3 = th + i * TAU / n; rb3.push({ p: cerclePts(R * Math.cos(b3), R * Math.sin(b3), ro, 90), c: i % 2 ? cl : c }); }
        tisse(Lp, rb3, w3, alea(hash('c' + tr.id)));
      }
    }
    x.restore(); CR = sv;
  }

  // ───────────── colorier : le dessin à l'encre d'un des dix mandalas, zone par zone ─────────────
  // Chaque dessin à colorier reprend les formes de son mandala (méditation ou transe), en plus grand : chaque zone se
  // touche du doigt sur un téléphone. Toucher une zone la colorie au crayon, dans la couleur choisie ; en symétrie, toutes
  // les zones pareilles du même rang se colorient ensemble. Le rendu passe par le même chemin que les mandalas animés
  // (deux couches, encre et crayon, puis le grain du papier) : une fois colorié, il leur ressemble trait pour trait.
  // L'état (quel dessin, quelles zones de quelle couleur) est rejoué depuis l'historique : « Annuler » défait pas à pas.
  // Tant que rien n'est colorié, le dessin choisi s'affiche seulement (aperçu) ; la première zone touchée le pose.
  var gabCv = null, gabCle = '', gabSale = true, GEO = {}, ETAT = { fam: null, rempli: {} }, CTX = null, GABMAX = 1400;
  function etatGab() {
    var e = { fam: null, rempli: {} };
    traits.forEach(function (a) {
      if (a.mat === 'gabarit') { e.fam = a.fam; e.rempli = {}; }
      else if (a.mat === 'remplir') {
        if (a.fam) { e.fam = a.fam; e.rempli = {}; }            // la première zone coloriée pose aussi le dessin
        if (e.fam) a.cles.forEach(function (c) { e.rempli[c] = a.k; });
      }
    });
    return e;
  }
  function famGab() { return ETAT.fam || (reg.mode === 'dessin' && reg.mat === 'colorier' ? reg.gab : null); }
  function gabarit() {                   // le dessin à colorier, peint à la taille de l'écran (refait seulement s'il a changé)
    if (gabSale) {
      ETAT = etatGab(); gabSale = false;
      var fam = famGab(), S2 = Math.min(S, GABMAX);
      if (!fam || !S) { gabCv = null; gabCle = ''; }
      else {
        var r = ETAT.fam ? ETAT.rempli : {}, cle = fam + '|' + S2 + '|' + reg.papier + '|' + TECH + '|' + JSON.stringify(r);   // 2e : la technique aussi
        if (cle !== gabCle) { gabCv = rendGabarit(fam, r, S2, false); gabCle = cle; }
      }
    }
    return gabCv;
  }
  function rendGabarit(fam, rempli, S2, unique) {
    var u = S2 / 2 * U, k = Math.max(0.6, S2 / 800), gs = Math.max(0.8, S2 / 1000), G = geoGab(fam), sv = CR;
    CR = { P: papierDessin(), z: gs / u, px: gs / u, rt: alea(hash(fam)) };
    var L = deuxCouches(1.02, u, k);
    G.elems.forEach(function (it, e) {
      if (it.rb) { tisseG(L, it, e, rempli, fam); return; }
      for (var j = 0; j < it.n; j++) tourne(L, it.dec + j * TAU / it.n, function () {
        it.z.forEach(function (z, zi) { var key = e + '.' + zi + '.' + j, kc = rempli[key]; peintZone(L, z, kc ? rgbCoul(kc) : null, alea(hash(fam + key)), true); });
      });
    });
    (G.cercles || []).forEach(function (q) { encre(L, cercleP(q[0]), q[1] || 1.4); });
    (G.points || []).forEach(function (q) { gel(L, q[0], q[1], q[2], CR.P.encre, 0.85); });
    finitCrayon(L, gs);
    var cv = L.cv; cv.S0 = S2; CR = sv;
    return cv;
  }
  function prepareTisse(it, e, fam) {    // les croisements d'un tissage, calculés une fois (en unités)
    var rb = it.rb, w = it.w;
    it.X = croise(rb); alterne(rb, it.X);
    rb.forEach(function (q, i) { q.b = bande(q.p, w); q.sd = hash(fam + '.' + e + '.' + i); q.ang = (i * 0.618 % 1) * Math.PI; });
    it.X.forEach(function (x) { x.R = w / (2 * Math.sin(Math.max(0.35, x.al) / 2)) + 0.3 * w; });
  }
  function tisseG(L, it, e, rempli) {    // un tissage à colorier : chaque ruban est une zone ; dessus, dessous, comme les entrelacs
    var rb = it.rb;
    var peint = function (q, cache) {
      var k = rempli[e + '.' + q.g + '.' + q.j], c = k ? rgbCoul(k) : null;
      if (c) colorie(L, q.b.ch, { c: c, regle: 'evenodd', lw: 0.006, ang: q.ang, cache: cache ? 2 : 0, rt: alea(q.sd), deborde: 0 });
      else if (cache) masque(L, q.b.ch, 'evenodd', true);
      encre(L, q.b.ch, 1.8); encre(L, q.b.mi, 0.7, 0.5);
    };
    rb.forEach(function (q) { peint(q, true); });
    it.X.forEach(function (x) {
      var o = rb[x.dessus], autre = x.dessus === x.a ? x.b : x.a;
      if (x.dessus > autre) return;                       // dessiné après l'autre : il est déjà dessus
      var d = new Path2D(); d.arc(x.x, x.y, x.R, 0, TAU);
      L.c.save(); L.t.save(); L.c.clip(d); L.t.clip(d);
      gomme(L.c, o.b.ch, 0); gomme(L.t, o.b.ch, 1.8 * CR.px);
      peint(o, false);
      L.c.restore(); L.t.restore();
    });
  }
  function dans(ch, x, y, regle) { if (!CTX) CTX = toile0(4).getContext('2d'); return CTX.isPointInPath(ch, x, y, regle || 'nonzero'); }
  function zoneEn(fam, p) {              // la zone sous le doigt : celle de devant d'abord
    var G = geoGab(fam), rho = Math.hypot(p[0], p[1]), th = Math.atan2(p[1], p[0]), e, zi, j, i;
    if (rho > 1.03) return null;
    for (e = G.elems.length - 1; e >= 0; e--) {
      var it = G.elems[e];
      if (it.rb) {
        for (i = 0; i < it.X.length; i++) { var x = it.X[i]; if (Math.hypot(p[0] - x.x, p[1] - x.y) < x.R && dans(it.rb[x.dessus].b.ch, p[0], p[1], 'evenodd')) return { e: e, q: it.rb[x.dessus] }; }
        for (i = it.rb.length - 1; i >= 0; i--) if (dans(it.rb[i].b.ch, p[0], p[1], 'evenodd')) return { e: e, q: it.rb[i] };
        continue;
      }
      for (zi = it.z.length - 1; zi >= 0; zi--) for (j = 0; j < it.n; j++) {
        var a = th - (it.dec + j * TAU / it.n);
        if (dans(it.z[zi].ch, rho * Math.cos(a), rho * Math.sin(a), it.z[zi].o && it.z[zi].o.regle)) return { e: e, zi: zi, j: j, n: it.n };
      }
    }
    return null;
  }
  function zoneProche(fam, p, tol) {     // un peu de tolérance autour du doigt (un toucher sur un trait d'encre compte)
    var z = zoneEn(fam, p); if (z) return z;
    for (var s = 1; s <= 2; s++) for (var i = 0; i < 8; i++) {
      var a = i * TAU / 8; z = zoneEn(fam, [p[0] + Math.cos(a) * tol * s / 2, p[1] + Math.sin(a) * tol * s / 2]); if (z) return z;
    }
    return null;
  }
  function placeGab(fam) {               // un autre dessin à colorier remplace celui qui est posé (un geste de l'historique)
    if (etatGab().fam === fam) return false;
    ajoute({ id: ++nTr, mat: 'gabarit', fam: fam }); gabSale = true; boutons(); demande();
    return true;
  }
  function colorieZone(p) {
    var e = etatGab(), fam = e.fam || reg.gab, b = el.cv.getBoundingClientRect(), tol = 12 / Math.max(40, b.width / 2 * U), z = zoneProche(fam, p, tol), cles = [], G = geoGab(fam);
    if (!z) return;
    if (z.q) G.elems[z.e].rb.forEach(function (q) { if (q.g === z.q.g && (reg.csym || q.j === z.q.j)) cles.push(z.e + '.' + q.g + '.' + q.j); });
    else if (reg.csym) for (var j = 0; j < z.n; j++) cles.push(z.e + '.' + z.zi + '.' + j);
    else cles.push(z.e + '.' + z.zi + '.' + z.j);
    if (e.fam && cles.every(function (c) { return e.rempli[c] === reg.pk; })) return;
    ajoute({ id: ++nTr, mat: 'remplir', fam: e.fam ? null : fam, cles: cles, k: reg.pk }); gabSale = true; boutons(); demande();
  }

  // ── les dix dessins à colorier (en unités : le cercle a un rayon de 1) ; 2c : Joyau, Tibétain et Rangoli à la place du Soleil ──
  function zn(ch, o, w, det, pts) { return { ch: ch, o: o || {}, w: w, det: det, pts: pts }; }
  function geoGab(fam) {
    if (GEO[fam]) return GEO[fam];
    var G = (GABS_GEO[fam] || GABS_GEO.lotus)();
    G.elems.forEach(function (it, e) { if (it.rb) prepareTisse(it, e, fam); });
    return (GEO[fam] = G);
  }
  var GABS_GEO = {
    lotus: function () {
      var w1 = largeur(0.21, 8, 0.98), w3 = largeur(0.45, 12, 0.6), w5 = largeur(0.74, 8, 0.86), w7 = largeur(0.935, 16, 0.86);
      return { elems: [
        { n: 8, dec: TAU / 16, z: [zn(pLotus(0.09, 0.335, w1 * 0.9, 0.9), { c2: 'f', a: 0.09, b: 0.335, vers: 'base', lw: 0.012, ang: 0.5 }, 1.9, [pLotus(0.13, 0.3, w1 * 0.4, 0.9)])] },
        { n: 8, dec: 0, z: [zn(pRond(0.085, 0.3, w1), { c2: 'f', a: 0.085, b: 0.3, vers: 'base', lw: 0.013, ang: 0.6, lum: [0.2, -w1 * 0.3, w1 * 0.5] }, 2.1, [pRond(0.115, 0.262, w1 * 0.42)], [[0.272, 0, 0.007]])] },
        { n: 1, dec: 0, z: [zn(cercleP(0.1), { c2: 'f', a: 0, b: 0.1, vers: 'base', lw: 0.01, ang: 0.3, lum: [-0.03, -0.035, 0.05] }, 2.2, [cercleP(0.05)], [[-0.022, -0.026, 0.009]])] },
        { n: 12, dec: 0, z: [zn(pGoutte(0.35, 0.56, w3), { c2: 'c', a: 0.35, b: 0.56, vers: 'pointe', lw: 0.012, ang: 0.8, lum: [0.39, -w3 * 0.3, w3 * 0.7] }, 2, [pGoutte(0.38, 0.52, w3 * 0.5)], [[0.387, -w3 * 0.32, 0.008]])] },
        { n: 8, dec: TAU / 16, z: [zn(pLotus(0.6, 0.875, w5, 0.95), { c2: 'c', a: 0.6, b: 0.875, vers: 'pointe', lw: 0.014, ang: 0.5 }, 2, [pLotus(0.635, 0.84, w5 * 0.55, 0.95)])] },
        { n: 8, dec: 0, z: [
          zn(pLotus(0.6, 0.855, w5 * 0.92, 0.92), { c2: 'f', a: 0.6, b: 0.855, vers: 'base', lw: 0.016, ang: 0.65, lum: [0.7, -w5 * 0.4, w5 * 0.6] }, 2.3),
          zn(pLotus(0.655, 0.815, w5 * 0.44, 0.92), { lw: 0.008, ang: 1.1, cache: 1 }, 1.3, [chemin([[0.68, 0], [0.785, 0]])], [[0.8, 0, 0.006]])] },
        { n: 16, dec: TAU / 32, z: [zn(pLotus(0.872, 0.995, w7, 0.85), { c2: 'c', a: 0.872, b: 0.995, vers: 'pointe', lw: 0.009, ang: 0.7 }, 1.9, [chemin([[0.89, 0], [0.96, 0]])])] }
      ], cercles: [[0.573, 1.6], [0.59, 1.1]], points: cercleDe(0.5815, 56).map(function (q) { return [q[0], q[1], 0.0042]; }) };
    },
    etoile: function () {
      var hw = largeur(0.5, 8, 0.9), P = [[0.4, 0], [0.5, hw], [0.6, 0], [0.5, -hw]];
      return { elems: [
        { n: 8, dec: TAU / 16, z: [zoneFacette(0.09, 0.16, Math.PI / 8 * 0.6, 0.3, 0, 1.7)] },
        { n: 8, dec: 0, z: [zoneFacette(0.07, 0.165, Math.PI / 8 * 0.62, 0.37, 0, 2)] },
        { n: 1, dec: 0, z: [zn(polyReg(8, 0.105, Math.PI / 8), { c2: 'f', a: 0, b: 0.1, vers: 'base', lw: 0.009, ang: 0.3, lum: [-0.03, -0.03, 0.05] }, 2, [cercleP(0.055)], [[-0.022, -0.026, 0.009]])] },
        { n: 8, dec: TAU / 16, z: [zoneFacette(0.44, 0.5, Math.PI / 8 * 0.5, 0.585, 0, 1.6)] },
        { n: 8, dec: 0, z: [{ ch: pPoly(P), parts: [{ ch: pPoly([P[0], P[1], [0.5, 0]]), t: 2, lum: [0.46, hw * 0.35, 0.05] }, { ch: pPoly([[0.5, 0], P[1], P[2]]), t: 1 },
                                                    { ch: pPoly([[0.5, 0], P[2], P[3]]), t: 0 }, { ch: pPoly([P[0], [0.5, 0], P[3]]), t: 1 }],
                              o: { lw: 0.006, ang: 0.3 }, w: 2, det: [chemin([P[0], P[2]]), chemin([P[1], P[3]])], pts: [[0.5, 0, 0.008]] }] },
        { n: 8, dec: 0, z: [zoneFacette(0.62, 0.71, Math.PI / 8 * 0.78, 0.86, Math.PI / 8, 2), zoneFacette(0.62, 0.7, Math.PI / 8 * 0.6, 0.78, 0, 1.8)] },
        { n: 16, dec: 0, z: [zn(pFlamme(0.885, 0.995, largeur(0.94, 16, 0.95), 1), { c2: 'f', a: 0.885, b: 0.995, vers: 'base', lw: 0.007, ang: 0.5 }, 1.6)] }
      ], cercles: [[0.385, 1.6], [0.61, 1.6], [0.875, 1.7]] };
    },
    entrelacs: function () {
      var rb1 = [], rb3 = [], i, g1 = anneauxEnRond(0.2, 6, 0.75, 0.07, 0.37);
      for (i = 0; i < 6; i++) { var a = i * TAU / 6; rb1.push({ p: cerclePts(g1.R * Math.cos(a), g1.R * Math.sin(a), g1.ro, 120), g: 0, j: i }); }
      var rb2 = [0, 1].map(function (j) { return { p: ondePts(0.47, 0.055, 6, j * Math.PI, 360), g: j, j: 0 }; });
      rb3.push({ p: cerclePts(0, 0, 0.62, 300), g: 0, j: 0 }, { p: cerclePts(0, 0, 0.79, 360), g: 1, j: 0 });
      for (i = 0; i < 8; i++) { var b = (i + 0.5) * TAU / 8; rb3.push({ p: ellipsePts(0.705 * Math.cos(b), 0.705 * Math.sin(b), 0.14, 0.085, b, 110), g: 2, j: i }); }
      var rb4 = [0, 1].map(function (j) { return { p: ondePts(0.905, 0.045, 12, j * Math.PI, 480), g: j, j: 0 }; });
      return { elems: [
        { n: 1, dec: 0, z: [zn(cercleP(0.09), { c2: 'f', a: 0, b: 0.09, vers: 'base', lw: 0.01, ang: 0.4, lum: [-0.025, -0.03, 0.045] }, 2.1, [cercleP(0.045)], [[-0.02, -0.024, 0.008]])] },
        { rb: rb1, w: 0.068 }, { rb: rb2, w: 0.075 }, { rb: rb3, w: 0.07 }, { rb: rb4, w: 0.062 }
      ] };
    },
    joyau: function () {           // le Joyau à colorier : rangs de pétales pointus qui se chevauchent, bandes de perles, la pierre au cœur
      var w1 = largeur(0.9, 16, 0.86), w2 = largeur(0.83, 16, 0.84), w4 = largeur(0.61, 16, 0.92), w5 = largeur(0.545, 16, 0.86);
      var w7 = largeur(0.355, 12, 0.92), w8 = largeur(0.31, 12, 0.9), w0 = largeur(0.135, 8, 0.95);
      return { elems: [
        { n: 16, dec: 0, z: [zn(pLotus(0.8, 0.995, w1, 0.5), { c2: 'c', a: 0.8, b: 0.995, vers: 'pointe', lw: 0.01, ang: 0.6 }, 1.9, [pLotus(0.845, 0.955, w1 * 0.4, 0.5)])] },
        { n: 16, dec: TAU / 32, z: [
          zn(pLotus(0.74, 0.915, w2, 0.55), { c2: 'f', a: 0.74, b: 0.915, vers: 'base', lw: 0.011, ang: 0.4, lum: [0.85, -w2 * 0.3, w2 * 0.5] }, 2),
          zn(pGoutte(0.77, 0.865, w2 * 0.34), { c2: 'c', a: 0.77, b: 0.865, vers: 'pointe', lw: 0.006, ang: 1.1, cache: 1 }, 1.4, null, [[0.795, -0.012, 0.0065]])] },
        { n: 1, dec: 0, z: [zn(anneauP(0.7, 0.74), { regle: 'evenodd', lw: 0.006, ang: 0.3 }, 1.5)] },
        { n: 16, dec: 0, z: [zn(pLotus(0.52, 0.7, w4, 0.5), { c2: 'c', a: 0.52, b: 0.7, vers: 'pointe', lw: 0.01, ang: 0.8 }, 1.9, [pLotus(0.555, 0.67, w4 * 0.44, 0.5)])] },
        { n: 16, dec: TAU / 32, z: [zn(pLotus(0.47, 0.625, w5, 0.55), { c2: 'f', a: 0.47, b: 0.625, vers: 'base', lw: 0.01, ang: 0.3, lum: [0.56, -w5 * 0.3, w5 * 0.5] }, 1.9,
                                      [chemin([[0.49, 0], [0.59, 0]])], [[0.6, 0, 0.0055]])] },
        { n: 1, dec: 0, z: [zn(anneauP(0.43, 0.47), { regle: 'evenodd', lw: 0.006, ang: 1.0 }, 1.5)] },
        { n: 12, dec: TAU / 24, z: [zn(pLotus(0.28, 0.43, w7, 0.45), { c2: 'c', a: 0.28, b: 0.43, vers: 'pointe', lw: 0.01, ang: 0.5 }, 1.9, [pLotus(0.31, 0.405, w7 * 0.42, 0.45)])] },
        { n: 12, dec: 0, z: [zn(pRond(0.235, 0.385, w8), { c2: 'f', a: 0.235, b: 0.385, vers: 'base', lw: 0.011, ang: 0.7, lum: [0.33, -w8 * 0.3, w8 * 0.6] }, 2,
                               [pRond(0.255, 0.35, w8 * 0.5)])] },
        { n: 1, dec: 0, z: [zn(anneauP(0.2, 0.235), { regle: 'evenodd', lw: 0.006, ang: 0.4 }, 1.5)] },
        { n: 8, dec: TAU / 16, z: [zn(pLotus(0.07, 0.2, w0, 0.55), { c2: 'f', a: 0.07, b: 0.2, vers: 'base', lw: 0.011, ang: 0.6 }, 1.9, [pLotus(0.095, 0.175, w0 * 0.42, 0.55)])] },
        { n: 1, dec: 0, z: [zn(cercleP(0.07), { c2: 'f', a: 0, b: 0.07, vers: 'base', lw: 0.012, ang: 0.6, lum: [-0.02, -0.022, 0.04] }, 2.2, [cercleP(0.045)], [[-0.02, -0.022, 0.009]])] }
      ], points: cercleDe(0.72, 48, 0).concat(cercleDe(0.45, 40, 0.5), cercleDe(0.2175, 24, 0.5)).map(function (q, i) { return [q[0], q[1], i < 48 ? 0.0048 : i < 88 ? 0.0044 : 0.0038]; }) };
    },
    rangoli: function () {         // le Rangoli à colorier : ogives et feuilles, éventails et festons, lobes à cachemire, la rosace au cœur
      var wo = largeur(0.87, 12, 0.8), we = largeur(0.62, 12, 0.9), ws = largeur(0.56, 24, 0.98), wl = largeur(0.37, 8, 0.72), wp = largeur(0.36, 8, 0.34), wc = largeur(0.16, 8, 0.8);
      var fe = new Path2D(), ev = new Path2D(), k;
      feuilleP(fe, 0.79, 0, 0, 0.165, largeur(0.86, 12, 0.42));
      for (k = -3; k <= 3; k++) { ev.moveTo(0.63, 0); ev.lineTo(0.63 + 0.08 * Math.cos(k * 0.12), 0.08 * Math.sin(k * 0.12)); }
      return { elems: [
        { n: 12, dec: TAU / 24, z: [zn(fe, { c2: 'f', a: 0.79, b: 0.955, vers: 'base', lw: 0.008, ang: 0.5 }, 1.6, [chemin([[0.8, 0], [0.94, 0]])])] },
        { n: 12, dec: 0, z: [
          zn(pLotus(0.775, 0.99, wo, 0.3), { lw: 0.009, ang: 0.4 }, 2.2),
          zn(pLotus(0.8, 0.935, wo * 0.62, 0.3), { lw: 0.006, ang: 1.2, cache: 1 }, 1.4),
          zn(pGoutte(0.83, 0.9, wo * 0.22), { lw: 0.005, ang: 0.2, cache: 1 }, 1.2, null, [[0.85, -0.008, 0.006]])] },
        { n: 1, dec: 0, z: [zn(anneauP(0.745, 0.775), { regle: 'evenodd', lw: 0.006, ang: 0.3 }, 1.5)] },
        { n: 12, dec: TAU / 24, z: [zn(pLotus(0.495, 0.745, we, 0.3), { c2: 'c', a: 0.495, b: 0.745, vers: 'pointe', lw: 0.009, ang: 0.7 }, 2.1, [ev], [[0.63, 0, 0.0065]])] },
        { n: 24, dec: 0, z: [zn(pRond(0.495, 0.64, ws), { lw: 0.006, ang: 0.4 }, 1.9, [pRond(0.495, 0.612, ws * 0.74), pRond(0.495, 0.582, ws * 0.5)])] },
        { n: 1, dec: 0, z: [zn(anneauP(0.475, 0.495), { regle: 'evenodd', lw: 0.006, ang: 0.9 }, 1.4)] },
        { n: 8, dec: TAU / 16, z: [
          zn(pRond(0.255, 0.47, wl), { c2: 'f', a: 0.255, b: 0.47, vers: 'base', lw: 0.01, ang: 0.5 }, 2.1),
          zn(pVirgule(0.29, 0.435, wl * 0.42, 0.15), { lw: 0.006, ang: 1.0, cache: 1 }, 1.4, null, [[0.31, -0.008, 0.0065]])] },
        { n: 8, dec: 0, z: [zn(pLotus(0.27, 0.46, wp, 0.3), { c2: 'c', a: 0.27, b: 0.46, vers: 'pointe', lw: 0.007, ang: 0.2 }, 1.8, [pLotus(0.3, 0.42, wp * 0.45, 0.3)])] },
        { n: 1, dec: 0, z: [zn(anneauP(0.235, 0.255), { regle: 'evenodd', lw: 0.006, ang: 0.6 }, 1.4)] },
        { n: 8, dec: TAU / 16, z: [zn(pRond(0.09, 0.18, largeur(0.14, 8, 0.62)), { lw: 0.008, ang: 0.8 }, 1.6)] },
        { n: 8, dec: 0, z: [
          zn(pLotus(0.09, 0.235, wc, 0.4), { c2: 'f', a: 0.09, b: 0.235, vers: 'base', lw: 0.01, ang: 0.5 }, 2),
          zn(pGoutte(0.115, 0.19, wc * 0.45), { lw: 0.005, ang: 1.2, cache: 1 }, 1.2)] },
        { n: 1, dec: 0, z: [zn(cercleP(0.09), { c2: 'f', a: 0, b: 0.09, vers: 'base', lw: 0.01, ang: 0.4, lum: [-0.025, -0.03, 0.045] }, 2.1,
                              [polyReg(8, 0.062, TAU / 16), cercleP(0.032)], [[-0.022, -0.026, 0.008]])] }
      ], points: cercleDe(0.76, 36, 0.5).concat(cercleDe(0.485, 48, 0), cercleDe(0.245, 24, 0.5)).map(function (q, i) { return [q[0], q[1], i < 36 ? 0.0048 : i < 84 ? 0.004 : 0.0036]; }) };
    },
    tibetain: function () {        // le palais carré du mandala tibétain (2c, à la place du Soleil retiré) : quatre portes en T, la cour,
      // un cercle de lotus, l'anneau des vajras, un cercle de feu. Au cœur : un lotus à huit pétales et le bindu.
      var s0 = 0.28, sm = 0.34, s1 = 0.4, g0 = 0.11, g1 = 0.16, gx = 0.46, gy = 0.53, rc = 0.62, ri = 0.235, rj = 0.19, d45 = Math.PI / 4;
      var cour = new Path2D();
      cour.moveTo(s1, -s1); cour.lineTo(s1, -g0); cour.lineTo(gx, -g0); cour.lineTo(gx, -g1); cour.lineTo(gy, -g1); cour.lineTo(gy, g1);
      cour.lineTo(gx, g1); cour.lineTo(gx, g0); cour.lineTo(s1, g0); cour.lineTo(s1, s1); cour.lineTo(rc * Math.cos(d45), rc * Math.sin(d45));
      cour.arc(0, 0, rc, d45, -d45, true); cour.closePath();
      var porte = pPoly([[s1, -g0], [gx, -g0], [gx, -g1], [gy, -g1], [gy, g1], [gx, g1], [gx, g0], [s1, g0]]);
      var sol = new Path2D();
      sol.moveTo(ri * Math.cos(d45), -ri * Math.sin(d45)); sol.lineTo(s0, -s0); sol.lineTo(s0, s0); sol.lineTo(ri * Math.cos(d45), ri * Math.sin(d45));
      sol.arc(0, 0, ri, d45, -d45, true); sol.closePath();
      var anneau = anneauP(rj, ri), wc = largeur(0.14, 8, 0.95), wl = largeur(0.69, 24, 0.95), wd = largeur(0.8135, 24, 0.42);
      return { elems: [
        { n: 1, dec: 0, z: [zn(cercleP(0.08), { c2: 'f', a: 0, b: 0.08, vers: 'base', lw: 0.01, ang: 0.4, lum: [-0.024, -0.028, 0.045] }, 2.1, [cercleP(0.042)], [[-0.02, -0.024, 0.008]])] },
        { n: 8, dec: TAU / 16, z: [zn(pLotus(0.08, 0.185, wc, 0.9), { c2: 'f', a: 0.08, b: 0.185, vers: 'base', lw: 0.011, ang: 0.6 }, 1.9, [pLotus(0.1, 0.165, wc * 0.42, 0.9)])] },
        { n: 1, dec: 0, z: [zn(anneau, { regle: 'evenodd', lw: 0.007, ang: 1.1 }, 1.6)] },
        { n: 4, dec: 0, z: [zn(sol, { c2: 'c', a: ri, b: s0, vers: 'pointe', lw: 0.01, ang: 0.35, lum: [0.26, 0, 0.03] }, 1.9)] },
        { n: 4, dec: 0, z: [
          zn(pPoly([[s0, -s0], [sm, -sm], [sm, sm], [s0, s0]]), { lw: 0.007, ang: 0.9 }, 1.7),
          zn(pPoly([[sm, -sm], [s1, -s1], [s1, s1], [sm, sm]]), { lw: 0.007, ang: 0.2 }, 1.9)] },
        { n: 4, dec: 0, z: [zn(porte, { c2: 'f', a: s1, b: gy, vers: 'base', lw: 0.009, ang: 0.5, lum: [0.5, -0.1, 0.03] }, 2,
                               [chemin([[s1, -0.06], [gx - 0.015, -0.06], [gx - 0.015, 0.06], [s1, 0.06]])], [[gy - 0.035, 0, 0.007]])] },
        { n: 4, dec: 0, z: [zn(cour, { c2: 'f', a: s1, b: rc, vers: 'pointe', lw: 0.012, ang: 0.75 }, 1.9)] },
        { n: 24, dec: TAU / 48, z: [zn(pLotus(0.635, 0.75, wl, 0.55), { c2: 'c', a: 0.635, b: 0.75, vers: 'pointe', lw: 0.009, ang: 0.55 }, 1.8, [chemin([[0.655, 0], [0.72, 0]])])] },
        { n: 1, dec: 0, z: [zn(anneauP(0.76, 0.872), { regle: 'evenodd', lw: 0.007, ang: 0.9 }, 1.6)] },   // l'anneau des vajras : une bande, les vajras devant
        { n: 24, dec: 0, z: [zoneFacette(0.775, 0.8135, Math.atan2(wd, 0.8135), 0.858, 0, 1.7)] },
        { n: 24, dec: TAU / 48, z: [zn(pFlamme(0.872, 0.995, largeur(0.94, 24, 0.95), 1), { c2: 'f', a: 0.872, b: 0.995, vers: 'base', lw: 0.007, ang: 0.5 }, 1.6)] }
      ], cercles: [[rj, 1.4], [ri, 1.6], [rc, 1.8]] };
    },
    spirale: function () {
      var b1 = bandeSp(4, 0, 0.078, 0.31, 0.85, 1), b2 = bandeSp(8, 0, 0.33, 0.56, 0.3, 1), b3 = bandeSp(12, 0, 0.58, 0.8, 0.2, 1), vo = new Path2D(); vo.arc(0.9, 0, 0.074, 0, TAU);
      return { elems: [
        { n: 4, dec: 0, z: [zn(b1.ch, { lw: 0.012, ang: 0.5 }, 2)] },
        { n: 1, dec: 0, z: [zn(cercleP(0.078), { c2: 'f', a: 0, b: 0.078, vers: 'base', lw: 0.01, ang: 0.3, lum: [-0.022, -0.026, 0.04] }, 2.2, [spiraleP(0, 0, 0.055, 2.2, 1)], [[-0.02, -0.024, 0.008]])] },
        { n: 8, dec: 0, z: [zn(b2.ch, { lw: 0.01, ang: 1.1 }, 1.9)] },
        { n: 12, dec: 0, z: [zn(b3.ch, { lw: 0.009, ang: 0.6 }, 1.9, [chemin(b3.mi.slice(3, b3.mi.length - 3))])] },
        { n: 12, dec: 0, z: [zn(vo, { lw: 0.008, ang: 0.5, lum: [0.875, -0.022, 0.045] }, 1.9, [spiraleP(0.9, 0, 0.06, 2.1, 1)], [[0.876, -0.024, 0.008]])] }
      ], cercles: [[0.32, 1.6], [0.57, 1.6], [0.81, 1.6]] };
    },
    tourbillon: function () {
      var f2 = pFaucille(0.36, 0.62, largeur(0.49, 12, 1.0), 1.0);
      return { elems: [
        { n: 1, dec: 0, z: [zn(cercleP(0.1), { c2: 'f', a: 0, b: 0.1, vers: 'base', lw: 0.01, ang: 0.4, lum: [-0.028, -0.032, 0.05] }, 2.2, [cercleP(0.05)], [[-0.024, -0.028, 0.009]])] },
        { n: 8, dec: 0, z: [zn(pVirgule(0.1, 0.345, largeur(0.22, 8, 0.85), 1.0), { lw: 0.011, ang: 0.5, lum: [0.15, 0, 0.05] }, 2, [pVirgule(0.12, 0.29, largeur(0.22, 8, 0.36), 0.9)], [[0.14, -0.02, 0.008]])] },
        { n: 12, dec: 0, z: [zn(f2.ch, { lw: 0.012, ang: 0.4, lum: [0.47, 0, 0.05] }, 2, [f2.mi])] },
        { n: 16, dec: 0, z: [zn(pVirgule(0.64, 0.845, largeur(0.7, 16, 0.7), 0.8), { lw: 0.01, ang: 0.6, lum: [0.68, 0, 0.04] }, 1.9, null, [[0.675, -0.02, 0.007]])] },
        { n: 24, dec: 0, z: [zn(pVirgule(0.862, 0.995, largeur(0.9, 24, 0.72), 0.6), { lw: 0.008, ang: 0.6 }, 1.7, null, [[0.89, -0.016, 0.006]])] }
      ], cercles: [[0.352, 1.5], [0.632, 1.5], [0.855, 1.6]] };
    },
    ondes: function () {
      var cs = [onde(0.1, 0), onde(0.205, 0.02, 6, 0), onde(0.325, 0.022, 6, Math.PI / 2), onde(0.45, 0.025, 8, 0), onde(0.575, 0.025, 8, Math.PI), onde(0.7, 0.03, 8, 0), onde(0.8, 0.022, 16, 0), onde(0.875, 0)];
      var el0 = [{ n: 1, dec: 0, z: [zn(cercleP(0.1), { c2: 'f', a: 0, b: 0.1, vers: 'base', lw: 0.01, ang: 0.4, lum: [-0.028, -0.032, 0.05] }, 2.2, [cercleP(0.05)], [[-0.024, -0.028, 0.009]])] }];
      for (var j = 0; j < cs.length - 1; j++) el0.push({ n: 1, dec: 0, z: [zn(entreOndes(cs[j], cs[j + 1]), { regle: 'evenodd', lw: 0.007, ang: 0.3 + j * 0.9, cache: 1 }, 1.6)] });
      el0.push({ n: 16, dec: TAU / 32, z: [zn(pDemi(0.875, 0.112), { c2: 'f', a: 0.875, b: 0.987, vers: 'base', lw: 0.007, ang: 0.4, lum: [0.92, 0, 0.04] }, 1.8, [pDemi(0.875, 0.055)], [[0.93, -0.03, 0.007]])] });
      return { elems: el0 };
    },
    cristal: function () {
      var n0 = 6, dm = Math.PI / n0, rt = 0.12, rs = 0.232, rg = 0.34;
      var V = polP(rt, 0), Vj = polP(rt, 2 * dm), Si = polP(rs, dm), Sm = polP(rs, -dm), Gi = polP(rg, 0), Gh = polP(rg, dm), Gj = polP(rg, 2 * dm);
      var mos = [], rr = [0.36, 0.48, 0.6], n1 = 12, i, j, s;
      for (j = 0; j < 2; j++) for (i = 0; i < 2; i++) {
        var a0 = i * TAU / n1, a1 = (i + 1) * TAU / n1, A = polP(rr[j], a0), B = polP(rr[j], a1), Cq = polP(rr[j + 1], a1), D = polP(rr[j + 1], a0), m = (i + j) % 2;
        var tt = m ? [[A, B, Cq], [A, Cq, D]] : [[A, B, D], [B, Cq, D]];
        for (s = 0; s < 2; s++) mos.push({ ch: pPoly(tt[s]), parts: [{ ch: pPoly(tt[s]), t: s ? 1 : 2 }], o: { lw: 0.005, ang: s ? 1.3 : 0.4, cache: 1 }, w: 1.5 });
      }
      var w2 = largeur(0.74, 8, 0.6), E = [[0.62, 0], [0.68, w2], [0.8, w2 * 0.9], [0.88, 0], [0.8, -w2 * 0.9], [0.68, -w2]], Mx = [0.725, 0];
      return { elems: [
        { n: n0, dec: 0, z: [
          { ch: pPoly([V, Sm, Gi, Si]), parts: [{ ch: pPoly([V, Gi, Si]), t: 2, lum: [0.2, 0.05, 0.04] }, { ch: pPoly([V, Sm, Gi]), t: 1 }], o: { lw: 0.006, ang: 0.4 }, w: 1.6, det: [chemin([V, Gi])] },
          { ch: pPoly([Si, Gi, Gh]), parts: [{ ch: pPoly([Si, Gi, Gh]), t: 1 }], o: { lw: 0.005, ang: 1.1 }, w: 1.4 },
          { ch: pPoly([Si, Gh, Gj]), parts: [{ ch: pPoly([Si, Gh, Gj]), t: 2 }], o: { lw: 0.005, ang: 0.2 }, w: 1.4 },
          { ch: pPoly([V, Vj, Si]), parts: [{ ch: pPoly([V, Vj, Si]), t: 0 }], o: { lw: 0.005, ang: 0.8, cache: 1 }, w: 1.6 }] },
        { n: 1, dec: 0, z: [zn(polyReg(n0, rt, 0), { c2: 'f', a: 0, b: rt, vers: 'base', lw: 0.008, ang: 0.5, cache: 1, lum: [-0.03, -0.035, 0.055] }, 2, [polyReg(n0, rt * 0.55, dm)], [[-0.03, -0.034, 0.01]])] },
        { n: n1 / 2, dec: 0, z: mos },
        { n: 8, dec: TAU / 16, z: [zoneFacette(0.63, 0.7, Math.PI / 8 * 0.55, 0.82, 0, 1.6)] },
        { n: 8, dec: 0, z: [{ ch: pPoly(E), parts: [{ ch: pPoly([E[0], E[1], Mx]), t: 2, lum: [0.67, w2 * 0.4, 0.04] }, { ch: pPoly([E[1], E[2], E[3], Mx]), t: 0 },
                                                    { ch: pPoly([E[0], Mx, E[5]]), t: 1 }, { ch: pPoly([Mx, E[3], E[4], E[5]]), t: 3 }],
                              o: { lw: 0.006, ang: 0.3 }, w: 2, det: [chemin([E[1], Mx, E[5]]), chemin([E[0], Mx, E[3]])], pts: [[0.68, w2 * 0.42, 0.008]] }] },
        { n: 24, dec: TAU / 48, z: [zoneFacette(0.9, 0.93, Math.atan2(0.9 * Math.sin(Math.PI / 24) * 0.9, 0.93), 0.995, 0, 1.5)] }
      ], cercles: [[rg, 1.8], [0.6, 1.6], [0.895, 1.6]] };
    }
  };

  // ───────────── boucle d'animation ─────────────
  // Toujours 60 images/s (jamais d'à-coups, même au plus vite). La spirale de la transe ne fait jamais passer plus de
  // deux bras par seconde au même endroit, même à ×20. Méditation et transe ont chacune leur mandala (gardé tout prêt).
  var mands = {}, mand = null, angs = [0, 0, 0, 0], angS = 0, tb = 0, kT = reg.mode === 'transe' ? 1 : 0, raf = 0, last = 0, visible = true, S = 0, ancien = null, fondu0 = 0, tRe = 0;
  function image(now) {
    raf = 0;
    var t = now / 1000, dt = last ? Math.min(0.1, t - last) : 0.016;
    last = t;
    var cible = reg.mode === 'transe' ? 1 : 0;
    kT = M.reduit ? cible : kT + (cible - kT) * (1 - Math.exp(-dt / 1.6));
    if (kT > 0.01 && mand && !mand.spi && reg.mode === 'transe') spirale(mand, palVue('transe'));
    if (!M.reduit) {
      aidesPas(dt);                             // le point au centre, le ralenti du trataka, le souffle
      var vit = reg.vit, v = TAU / 240 * (1 + 1.3 * kT) * vit * kR;
      for (var i = 0; i < 4; i++) angs[i] += mand ? mand.c[i].v * v * dt : 0;
      angS += TAU / 40 * dt * Math.min(vit, 80 / Math.max(8, mand ? mand.bras : 8)) * kR;
      tb += dt * Math.sqrt(vit);                // la respiration suit la vitesse, plus doucement
      evoPas(dt);                               // la métamorphose, si elle est choisie
      if (reg.mode === 'dessin' && !enCours && (reg.mat !== 'colorier' ? traits.length && t - geste > 1.2 : reg.evol && t - geste > EVO_1 && aDessin())) angD += TAU / 150 * dt * vit;   // 2e : le mandala colorié tourne aussi pendant la métamorphose (pas pendant qu'on colorie)
    }
    dessine();
    if (actif()) raf = requestAnimationFrame(image);
  }
  function dessine() {
    if (!S || (reg.mode !== 'dessin' && !mand)) return;
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, S, S);
    if (reg.mode === 'dessin') composeDessin(g, S, true); else { compose(g, S, tb, mand, angs, angS, kT); evoDessine(); }
    if (ancien) {
      var f = (performance.now() - fondu0) / 420;
      if (f >= 1 || M.reduit) { ancien.width = ancien.height = 1; ancien = null; } else { g.globalAlpha = 1 - f * f * (3 - 2 * f); g.drawImage(ancien, 0, 0, S, S); g.globalAlpha = 1; }
    }
    if (reg.mode !== 'dessin') aideDessine();
  }
  function actif() { return !M.reduit && !document.hidden && visible && !noirPlein; }
  function demande() { if (!raf) raf = requestAnimationFrame(image); }
  function instantane() {        // l'image d'avant, pour un fondu enchaîné
    if (M.reduit || !S) return;
    var c = document.createElement('canvas'); c.width = c.height = S; c.getContext('2d').drawImage(el.cv, 0, 0);
    if (ancien) ancien.width = ancien.height = 1;   // 2f : l'image d'avant rend sa mémoire tout de suite
    ancien = c; fondu0 = performance.now();
  }
  function mandDe(md) {          // le mandala d'un mode, refait seulement si sa forme, sa graine, sa palette ou la taille ont changé
    md = mt(md);
    var o = reg.m[md], p = palVue(md), cle = S + '|' + o.fam + '|' + o.graine + '|' + p.cle + '|' + reg.tech, m = mands[md];
    if (!m || m.cle !== cle) {
      var vieux = m; m = construit(S, o.graine, o.fam, p, md === 'transe'); m.cle = cle; mands[md] = m;
      if (vieux && vieux !== evoA) libereMand(vieux);   // 2f : l'ancien mandala rend sa mémoire tout de suite (sauf pendant son fondu)
    }
    return m;
  }
  // Le mandala se prépare par petits morceaux (20-12, Edouard : « le temps de réponse est lent »). Il demande de 100 ms à plus
  // d'une seconde de dessin selon le téléphone. Avant, tout se faisait d'un coup et la page restait figée. Maintenant il se
  // prépare entre deux images : le bouton répond tout de suite, le mandala affiché continue de tourner, et le dernier choix
  // l'emporte. Le prochain « Nouveau mandala » et celui de l'autre mode sont prêts d'avance : ils viennent aussitôt.
  var TACHE = null, nPasse = 0, PRETS = {}, SUIV = {}, tApres = 0;
  function dansTache(t, f) {             // le hasard, le crayon et la technique du mandala en préparation, le temps d'un morceau
    var a = CR, b = B, c = TYPES, d = TECH, e = TOILES;
    CR = t.CR; B = t.B; TYPES = t.TYPES; TECH = t.tech; TOILES = t.toiles;
    try { return f(); } finally { t.CR = CR; t.B = B; t.TYPES = TYPES; CR = a; B = b; TYPES = c; TECH = d; TOILES = e; }
  }
  function prochaine() {                 // le morceau suivant : à la prochaine image, ou un peu plus tard si la page n'en dessine pas
    var n = ++nPasse, f = function () { if (n === nPasse) { nPasse++; morceau(); } };
    requestAnimationFrame(f); setTimeout(f, 90);
  }
  function morceau() {
    var t = TACHE, m = null; if (!t) return;
    var vide = !mand;            // rien n'est encore affiché : de plus grands morceaux, sans attendre
    if (t.attend > 0 && !vide) { t.attend--; prochaine(); return; }
    try {
      dansTache(t, function () {
        var d = performance.now(), r;
        do { r = t.g.next(); if (r.done) m = r.value; else if (r.value && !vide) { t.attend = r.value; break; } } while (!r.done && performance.now() - d < (vide ? 60 : 8));
      });
    } catch (e) { arreteTache(); if (window.console) console.error(e); return; }
    if (!m) { prochaine(); return; }
    TACHE = null; m.cle = t.cle; t.fin(m);
  }
  function lanceTache(t) {               // une seule préparation à la fois : la plus récente
    arreteTache(); TACHE = t; t.tech = TECH; t.TYPES = TYPES; t.CR = t.B = null; t.toiles = []; t.attend = 1;   // une image d'abord : le bouton se montre pressé
    t.g = etapes(S, t.graine, t.fam, t.p, t.md === 'transe'); prochaine();
  }
  function arreteTache() {               // un choix plus récent : le mandala abandonné rend la mémoire de ses toiles
    var t = TACHE; TACHE = null; nPasse++; el.scene.classList.remove('md-prep');
    if (t) rend(t.toiles);
  }
  function cleDe(md, fam, graine, p) { return S + '|' + fam + '|' + graine + '|' + p.cle + '|' + reg.tech; }
  function cleMand(md) { var o = reg.m[md]; return cleDe(md, o.fam, o.graine, palVue(md)); }
  function demandeMand() {               // le mandala du mode affiché : tout de suite s'il est prêt, sinon par morceaux
    if (!S) return;
    clearTimeout(tApres);
    if (reg.mode === 'dessin') { arreteTache(); aria(); return; }
    var md = reg.mode, cle = cleMand(md), m = mands[md], o = reg.m[md];
    if (m && m.cle === cle) { arreteTache(); if (mand !== m) { instantane(); finEvoA(); mand = m; } aria(); demande(); apres(); return; }
    if (M.reduit) { mand = mandDe(md); aria(); demande(); return; }
    if (PRETS[cle]) { m = PRETS[cle]; delete PRETS[cle]; arreteTache(); montreMand(md, m); return; }
    if (TACHE && TACHE.cle === cle) TACHE.fin = function (m) { montreMand(md, m); };   // déjà en route
    else lanceTache({ cle: cle, md: md, fam: o.fam, graine: o.graine, p: palVue(md), fin: function (m) { montreMand(md, m); } });
    el.scene.classList.add('md-prep');   // le mandala affiché se retire un peu : on voit que le choix est pris
  }
  function montreMand(md, m) {           // le mandala prêt prend la place de l'ancien, en fondu
    var vieux = mands[md];
    el.scene.classList.remove('md-prep');
    if (reg.mode === md) { instantane(); finEvoA(); mand = m; }
    mands[md] = m;
    if (vieux && vieux !== m && vieux !== evoA) libereMand(vieux);
    aria(); demande(); apres();
  }
  function tireSuivant(md) {             // une variante neuve de la forme choisie (au hasard : une autre forme du même mode)
    var o = reg.m[md], fam = o.style === 'hasard' ? autreFam(md, o.fam) : o.style, s = tire(), essai = 0;
    TYPES = papiersDe(pal(md), fam);                // dans le même style, la variante neuve prend aussi un autre papier (s'il y a le choix)
    var t0 = fam === o.fam && TYPES.length > 1 ? typeDe(o.graine, fam) : null;
    while (t0 && typeDe(s, fam) === t0 && ++essai < 12) s = tire();
    var r = EVO[md] ? EVO[md].r : 0, p = palEvo(pal(md), r);
    return { fam: fam, graine: s, r: r, p: p, cle: cleDe(md, fam, s, p), bon: o.style + '|' + pal(md).cle + '|' + reg.tech + '|' + S };
  }
  function suivantBon(md) { var n = SUIV[md]; return n && n.bon === reg.m[md].style + '|' + pal(md).cle + '|' + reg.tech + '|' + S ? n : null; }
  function jette(cle) { var m = PRETS[cle]; delete PRETS[cle]; if (m) libereMand(m); }
  function apres() {                     // au calme : le mandala de l'autre mode, puis le prochain « Nouveau mandala »
    clearTimeout(tApres); if (M.reduit || reg.mode === 'dessin') return;
    tApres = setTimeout(function () {
      if (!S || document.hidden || !visible || TACHE || ancien || evoA) { apres(); return; }
      var md = reg.mode, au = md === 'transe' ? 'meditatif' : 'transe', n, cle;
      for (cle in PRETS) if (!(suivantBon(md) && SUIV[md].cle === cle)) jette(cle);
      if (C.modes.indexOf(au) >= 0 && !(mands[au] && mands[au].cle === cleMand(au))) {
        cle = cleMand(au);
        lanceTache({ cle: cle, md: au, fam: reg.m[au].fam, graine: reg.m[au].graine, p: palVue(au), fin: function (m) {
          var v = mands[au]; mands[au] = m; if (v && v !== evoA) libereMand(v); apres();
        } });
      } else if (!suivantBon(md)) {
        n = SUIV[md] = tireSuivant(md);
        lanceTache({ cle: n.cle, md: md, fam: n.fam, graine: n.graine, p: n.p, fin: function (m) { PRETS[n.cle] = m; } });
      }
    }, 600);
  }
  function apresPeinture(f) { requestAnimationFrame(function () { setTimeout(f, 0); }); }   // le bouton se montre pressé avant un long calcul
  function taille() {
    var w = el.scene.clientWidth; if (!w) return;
    var s = Math.min(1800, Math.round(w * Math.min(window.devicePixelRatio || 1, 2)));
    if (s === S) return;
    var premier = !S; S = s; el.cv.width = el.cv.height = S; ancien = null;
    clearTimeout(tRe);
    var refait = function () {
      mands = {}; mand = null; PRETS = {}; SUIV = {}; demandeMand();
      if (!couche) couche = document.createElement('canvas');
      couche.width = couche.height = S; refaitCouche(); aria(); dessine(); demande();
    };
    if (premier || (!mand && reg.mode !== 'dessin')) refait(); else { dessine(); tRe = setTimeout(refait, 160); }
  }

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
  function consigne() {          // la consigne sous le cercle ; en coloriage : « touche une zone »
    if (etat !== 'repos' && etat !== 'fin') return;
    ecrit(el.i1, reg.mode === 'dessin' && reg.mat === 'colorier' ? ((T.aides || {}).colorier || '') : (T.consignes || {})[reg.mode] || '');
  }
  function etatUI(e) {
    etat = e; root.setAttribute('data-etat', e);
    goTxt();
    el.stop.hidden = !(e === 'cours' || e === 'pause');
    if (e === 'repos' || e === 'fin') { consigne(); document.title = titre0; }
    if (e === 'pause') ecrit(el.i1, M.t('en_pause'));
    if (e !== 'fin') el.fin.hidden = true;
    calmeFs(); ajusteFs();
  }
  function famEnCours() { return reg.mode === 'dessin' ? 'dessin' : cur().fam; }
  function demarre() {
    M.debloque(); t0 = performance.now(); etatUI('cours'); son(true); M.eveil(true); M.prepare([M.base + 'gongs/bol.mp3']);
    clearInterval(minut); minut = setInterval(tic, 500); tic(); dire(M.t('dire_debut')); evoBientot(); demande();
    M.mesure('debut', { mode: reg.mode, son: reg.son, duree: reg.duree, style: famEnCours() });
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
  var palIn = Array.prototype.slice.call(root.querySelectorAll('input[name=md-pal]'));
  function coche(nom, v) { var x = root.querySelector('input[name=md-' + nom + '][value="' + v + '"]'); if (x) x.checked = true; }
  function nomsCouleurs() { return cur().coul.map(function (k) { return nomCoul(k).toLocaleLowerCase(); }).join(', '); }
  function nomStyle(f) { return String((T.styles || {})[f] || f).toLocaleLowerCase(); }   // dans une phrase : « style étoile »
  function aria() {
    if (reg.mode === 'dessin') { el.cv.setAttribute('aria-label', M.t('aria_d', { n: reg.sym })); return; }
    if (!mand) return;
    el.cv.setAttribute('aria-label', M.t('aria_m', { n: mand.n, p: nomsCouleurs(), f: nomStyle(mand.fam || 'lotus') }));
  }
  function couleurs() { var b = C.palettes[cur().pal] || {}; root.style.setProperty('--md-h', (b.halo || OR[1]).join(',')); }
  function papierUI() { root.setAttribute('data-pap', papierDessin().clair ? 'clair' : 'noir'); }
  function palUI() {             // chaque mode montre ses palettes (le dessin : toutes) ; celle du mode est cochée
    var l = PM[reg.mode] || [];
    palIn.forEach(function (x) { var on = l.indexOf(x.value) >= 0, lb = x.nextElementSibling; x.hidden = !on; x.disabled = !on; if (lb) lb.hidden = !on; });
    coche('pal', cur().pal);
  }
  function outilsUI() {          // l'outil du dessin : ses réglages à lui ; le dessin à colorier affiché est celui de l'historique
    root.setAttribute('data-mat', reg.mat); gabSale = true; vifSale = true;
    var e = etatGab(); if (e.fam && e.fam !== reg.gab) { reg.gab = e.fam; coche('gab', reg.gab); garde(); }
    consigne();
  }
  function goTxt() {             // en Dessin, le bouton dit ce qu'il lance : le son et le minuteur
    el.go.textContent = etat === 'cours' ? M.t('pauser') : etat === 'pause' ? M.t('reprendre') : reg.mode === 'dessin' && T.commencer_d ? T.commencer_d : M.t('commencer');
  }
  function modeUI() {
    root.setAttribute('data-mode', reg.mode); palUI(); nuUI(false); couleurs(); boutons(); aria(); calmeFs(); goTxt();
    if (el.nu && document.getElementById('md-cn-d')) el.nu.setAttribute('aria-describedby', reg.mode === 'dessin' ? 'md-cn-d' : 'md-cn');   // l'aide du nuancier selon le mode
    if (reg.mode === 'dessin') { if (!pkB.length) construitBarre(); else barreUI(false); outilsUI(); }
    ajusteFs(); consigne();
  }
  function volUI() { el.volb.hidden = reg.son === 'aucun'; el.vol.value = Math.round(reg.vol * 100); el.vol.style.setProperty('--v', Math.round(reg.vol * 100) + '%'); }
  function vitUI() {
    if (!el.vit) return;
    var i = VITS.indexOf(reg.vit); if (i < 0) i = Math.max(0, VITS.indexOf(1));
    el.vit.value = i; el.vit.style.setProperty('--v', (VITS.length > 1 ? i / (VITS.length - 1) * 100 : 0) + '%');
    el.vit.setAttribute('aria-valuetext', (C.vit_dire || [])[i] || String(reg.vit));
    if (el.vitv) ecrit(el.vitv, (C.vit_txt || [])[i] || '×' + reg.vit);
  }
  function ancre() {            // #m=<graine>.<palette>[.<couleurs si ce ne sont pas celles de la palette>]-<forme>[~<couleurs déplacées par la métamorphose>]
    var o = reg.m[mt(reg.mode)], l = deLaPalette(o.pal), r = rotEvo();
    return '#m=' + o.graine.toString(36) + '.' + o.pal + (l.join() === o.coul.join() ? '' : '.' + masqueCoul(o.coul)) + '-' + o.fam + (r ? '~' + r : '');
  }
  function lien() { if (reg.mode === 'dessin') return; try { history.replaceState(null, '', location.pathname + location.search + ancre()); } catch (e) {} }
  // les couleurs choisies du mode : pastilles pressées ou non, compteur, grisées à 10 ; le mandala se refait juste après
  var tCoul = 0;
  function nuUI(dit) {                   // en Dessin, aucune couleur n'est grisée : toucher une couleur la prend (2e)
    var l = cur().coul, n = l.length, plein = n >= MAXC && reg.mode !== 'dessin';
    nuB.forEach(function (b) {
      var on = l.indexOf(b.getAttribute('data-c')) >= 0;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (!on && plein) b.setAttribute('aria-disabled', 'true'); else b.removeAttribute('aria-disabled');
    });
    if (el.cpt) ecrit(el.cpt, n + '/' + MAXC);
    if (dit && el.cdire) { el.cdire.textContent = ''; setTimeout(function () { el.cdire.textContent = M.t(n === 1 ? 'coul_1' : 'coul_n', { n: n }); }, 60); }
  }
  function couleursChangent() {
    nuUI(true); garde(); if (/^#m=/.test(location.hash)) lien(); aria();
    clearTimeout(tCoul);
    if (reg.mode === 'dessin') { construitBarre(); return; }   // le dessin : la barre des couleurs suit tout de suite
    tCoul = setTimeout(function () { evoRaz(true); demandeMand(); }, 30);
  }
  function basculeCouleur(k) {
    if (reg.mode === 'dessin') { prendCouleur(k); return; }   // 2e : en Dessin, toucher une couleur la prend pour dessiner
    var o = cur(), i = o.coul.indexOf(k);
    if (i >= 0) { if (o.coul.length <= 1) { M.bulle(M.t('coul_min')); return; } o.coul = o.coul.filter(function (q) { return q !== k; }); }
    else { if (o.coul.length >= MAXC) { M.bulle(M.t('coul_max')); return; } o.coul = nettoie(o.coul.concat([k])); }
    choisi('coul', reg.mode); couleursChangent();
  }
  function focusCouleur(j) { nuB.forEach(function (b, i) { b.tabIndex = i === j ? 0 : -1; }); if (nuB[j]) nuB[j].focus(); }
  if (el.nu) el.nu.addEventListener('keydown', function (e) {   // les flèches passent d'une couleur à l'autre (une seule étape de tabulation)
    var i = nuB.indexOf(document.activeElement); if (i < 0) return;
    var k = e.key, j = k === 'ArrowRight' || k === 'ArrowDown' ? i + 1 : k === 'ArrowLeft' || k === 'ArrowUp' ? i - 1 : k === 'Home' ? 0 : k === 'End' ? nuB.length - 1 : null;
    if (j === null) return;
    e.preventDefault(); focusCouleur((j + nuB.length) % nuB.length);
  });
  function change(nom, v) {
    var o;
    if (nom === 'mode') {
      if (v === reg.mode) return;
      choisi('mode');
      if (TRK && v === 'dessin') trkFin(true);
      evoRaz(); evoRazD(0); libereD(); instantane(); finEvoA(); reg.mode = v; kT = v === 'transe' ? 1 : 0;   // le fondu enchaîné fait la transition d'un mandala à l'autre
      if (v !== 'dessin') mand = mands[v] && mands[v].cle === cleMand(v) ? mands[v] : null;   // pas encore prêt : l'image d'avant reste le temps de le préparer
      demandeMand(); modeUI(); if (/^#m=/.test(location.hash)) lien();
    }
    else if (nom === 'pal') { o = cur(); if (o.pal === v) return; choisi('pal', reg.mode); o.pal = v; o.coul = deLaPalette(v); couleurs(); couleursChangent(); return; }
    else if (nom === 'duree') { reg.duree = +v; tic(); }
    else if (nom === 'son') { reg.son = v; volUI(); if (etat === 'cours') son(true); }
    else if (nom === 'sym') { reg.sym = +v; aria(); }
    else if (nom === 'trait') reg.trait = v;
    else if (nom === 'mat') { reg.mat = v; outilsUI(); boutons(); }
    else if (nom === 'motif') reg.motif = v;
    else if (nom === 'couronne') reg.couronne = v;
    else if (nom === 'gab') {                // un autre dessin à colorier : il remplace celui qui est là (« Annuler » le fait revenir)
      reg.gab = v; gabSale = true; if (etatGab().fam && etatGab().fam !== v) placeGab(v);
      dire(M.t('gab_dire', { f: nomStyle(v) }));
    }
    else if (nom === 'style' || nom === 'styleT') {   // un style déjà à l'écran reste tel quel
      var md = nom === 'style' ? 'meditatif' : 'transe'; choisi('style', md); o = reg.m[md]; o.style = v; garde();
      if (md === reg.mode && v !== o.fam) nouveau();
      return;
    }
    else if (nom === 'papier') { reg.papier = v; papierUI(); refaitCouche(); if (pkB.length) construitBarre(); }
    else if (nom === 'tech') {               // la technique : le même mandala (ou le même dessin) refait au crayon, au pastel ou au pinceau
      if (v === reg.tech) return;
      reg.tech = TECH = v; oublieTuiles(); garde(); root.setAttribute('data-tech', v);
      dire(M.t('tech_dire', { t: (T.techs || {})[v] || v }));
      setTimeout(peintPastilles, 40);
      if (reg.mode === 'dessin') { refaitCouche(); if (pkB.length) construitBarre(); demande(); return; }
      evoRaz(); demandeMand(); return;
    }
    else return;
    garde(); demande();
  }
  root.addEventListener('change', function (e) {
    var t = e.target;
    if (t === el.miroir || t === el.csym || /^md-(mat|gab|sym|trait|motif|couronne)$/.test(t.name || '')) evoTouche();   // 2e
    if (t === el.miroir) { reg.miroir = t.checked; garde(); return; }
    if (t === el.evo) { reg.evol = t.checked; M.garde('mandala_evo', reg.evol); garde(); evoUI(true); return; }
    if (t === el.souf) { reg.souffle = t.checked; if (reg.souffle && kS < 0.01) souf0 = performance.now(); garde(); aidesUI('souf'); return; }
    if (t === el.bindu) { reg.bindu = t.checked; garde(); aidesUI('bindu'); return; }
    if (t === el.csym) { reg.csym = t.checked; garde(); return; }
    if (t.name && t.name.indexOf('md-') === 0) change(t.name.slice(3), t.value);
  });
  root.addEventListener('click', function (e) {   // toucher la palette déjà choisie remet toutes ses couleurs
    var t = e.target, o = cur();
    if (t && t.name === 'md-pal' && t.value === o.pal && deLaPalette(o.pal).join() !== o.coul.join()) { choisi('pal', reg.mode); o.coul = deLaPalette(o.pal); couleursChangent(); }
  });
  el.vol.addEventListener('input', function () { reg.vol = el.vol.value / 100; el.vol.style.setProperty('--v', el.vol.value + '%'); if (loop) loop.volume(reg.vol * 0.9); garde(); });
  if (el.vit) el.vit.addEventListener('input', function () { reg.vit = VITS[+el.vit.value] || 1; vitUI(); garde(); demande(); });
  function nouveau() {          // une variante neuve de la forme choisie (au hasard : une autre forme du même mode)
    if (reg.mode === 'dessin') return;
    evoRaz();
    var md = mt(reg.mode), o = reg.m[md], n = suivantBon(md);   // préparé d'avance, il vient aussitôt
    if (!n || (n.fam === o.fam && n.graine === o.graine)) n = tireSuivant(md);
    SUIV[md] = null; o.fam = n.fam; o.graine = n.graine; if (EVO[md]) EVO[md].r = n.r;
    garde(); demandeMand(); if (TACHE && TACHE.cle === cleMand(md)) TACHE.neuf = true; lien();
    dire(M.t('dire_style', { f: nomStyle(o.fam) }));
    M.mesure('nouveau', { style: o.fam });
  }
  var SAUVE = null;
  function enregistre(bt) {     // une image JPEG de 2048 px (qualité 0,92), créée seulement maintenant, à la demande
    if (SAUVE) return;          // une image se prépare déjà
    if (reg.mode === 'dessin' && !traits.length) { M.bulle(M.t('rien')); return; }
    if (reg.mode === 'dessin') evoTouche();   // 2f : un toucher : la métamorphose s'arrête et ton dessin revient tel quel
    var Z = 2048, cv = toile0(Z), x = cv.getContext('2d');
    x.fillStyle = '#08070f'; x.fillRect(0, 0, Z, Z);
    if (reg.mode === 'dessin') {
      x.drawImage(toileDeFond(Z, null, reg.papier, true, [], 'dessin', 0), 0, 0); x.save(); x.translate(Z / 2, Z / 2); x.rotate(angD);
      var e = etatGab(), et = { n: 0 };     // 2f : ton dessin tel que tu l'as fait (la métamorphose ne change que l'affichage)
      if (e.fam) { var gb = rendGabarit(e.fam, vueRempli(e, et), Z, true); x.drawImage(gb, -gb.width / 2, -gb.width / 2); }
      var P = papierDessin(); vueTraits(et).forEach(function (tr) { peintTrait(x, tr, Z / 2 * U, Z / 800, P); }); x.restore();
    }
    var nom = (reg.mode === 'dessin' ? 'kaleidoscope' : 'mandala-' + cur().fam + '-' + cur().graine.toString(36)) + '-meditadream.jpg';
    if (reg.mode === 'dessin') livreImage(cv, nom);
    else {                      // le mandala tel qu'il est à cet instant, refait en grand entre deux images : la page ne se fige plus
      var o = reg.m[mt(reg.mode)], vue = [tb, angs.slice(), angS, kT];
      var t = SAUVE = { g: etapes(Z, o.graine, o.fam, palVue(), kT > 0.01, true), tech: TECH, TYPES: TYPES, CR: null, B: null, toiles: [] };
      if (bt) bt.setAttribute('aria-busy', 'true');
      var finit = function () { SAUVE = null; if (bt) bt.removeAttribute('aria-busy'); rend(t.toiles); };
      var suite = function () {
        var m = null;
        try { dansTache(t, function () { var d = performance.now(), r; do { r = t.g.next(); if (r.done) m = r.value; } while (!r.done && performance.now() - d < 24); }); }
        catch (e) { finit(); cv.width = cv.height = 1; if (window.console) console.error(e); return; }
        if (!m) { setTimeout(suite, 4); return; }
        compose(x, Z, vue[0], m, vue[1], vue[2], vue[3]); livreImage(cv, nom); finit();
      };
      suite();
    }
    M.mesure('image', { mode: reg.mode, style: famEnCours() });
  }
  function livreImage(cv, nom) {
    cv.toBlob(function (b) {
      cv.width = cv.height = 1;
      if (!b) return;
      var url = URL.createObjectURL(b), a = document.createElement('a'); a.href = url; a.download = nom;
      document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(url); }, 8000);
      M.bulle(M.t('image_ok'));
    }, 'image/jpeg', 0.92);
  }
  root.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button'); if (!b || !root.contains(b)) return;
    if (b === el.go) { if (etat === 'cours') pause(); else if (etat === 'pause') reprend(); else demarre(); }
    else if (b === el.stop) arrete();
    else if (b === el.trk) trataka();
    else if (b === el.pe) pleinEcran(!root.classList.contains('md-fs'));
    else if (b === el.pk0) versBarre();
    else if (b.classList.contains('md-co')) { nuB.forEach(function (q) { q.tabIndex = q === b ? 0 : -1; }); basculeCouleur(b.getAttribute('data-c')); }
    else if (b.classList.contains('md-pk')) choisitCouleur(b.getAttribute('data-c'));
    else if (b.classList.contains('md-nouveau')) { if (!(TACHE && TACHE.neuf)) nouveau(); }   // touché deux fois : le nouveau se prépare déjà, il arrive
    else if (b.classList.contains('md-enr')) apresPeinture(function () { enregistre(b); });
    else if (b.classList.contains('md-part')) M.partage({ titre: document.title, texte: M.t('partage_m'), url: location.origin + location.pathname + ancre() });
    else if (b === el.annuler) annule();
    else if (b === el.retablir) retablit();
    else if (b === el.effacer) efface();
    else if (b.classList.contains('md-encore')) { etatUI('repos'); el.go.focus(); }
  });
  // 2g : au clavier, Ctrl+Z (⌘Z sur Mac) annule, Maj+Ctrl+Z ou Ctrl+Y rétablit, en Dessin (jamais dans un champ de texte)
  document.addEventListener('keydown', function (e) {
    if (reg.mode !== 'dessin' || !visible || !(e.ctrlKey || e.metaKey) || e.altKey) return;   // seulement quand l'outil est à l'écran
    var k = String(e.key || '').toLowerCase(), c = e.target || {};
    if (k !== 'z' && k !== 'y') return;
    if (c.isContentEditable || /^(TEXTAREA|SELECT)$/.test(c.tagName || '') || (c.tagName === 'INPUT' && !/^(checkbox|radio|range|button|submit)$/.test(c.type))) return;
    e.preventDefault();
    if (k === 'y' || e.shiftKey) retablit(); else annule();
  });
  (function () {                 // 2g : le raccourci dans l'infobulle des deux boutons
    var mac = /Mac|iPhone|iPad|iPod/.test(navigator.platform || '');
    if (el.annuler) el.annuler.title = M.t('annuler') + ' (' + (mac ? '⌘Z' : 'Ctrl+Z') + ')';
    if (el.retablir) el.retablir.title = M.t('retablir') + ' (' + (mac ? '⇧⌘Z' : M.t('maj') + '+Ctrl+Z') + ')';
  })();
  // liens du texte de la page : « essayer le mode transe », « dessiner un mandala »…
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-ot]'); if (!a) return;
    var v = a.getAttribute('data-ot');
    if (C.modes.indexOf(v) >= 0) { coche('mode', v); change('mode', v); }
    else if (v === 'nouveau') { if (reg.mode === 'dessin') { coche('mode', 'meditatif'); change('mode', 'meditatif'); } nouveau(); }
  });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) { last = 0; demande(); if (etat === 'cours') { tic(); if (etat === 'cours') M.eveil(true); } } });   // 26-12 : fini pendant l'absence, l'écran reste rendu
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) { last = 0; demande(); } }).observe(el.scene);
  if ('ResizeObserver' in window) new ResizeObserver(function () { taille(); }).observe(el.scene);
  else window.addEventListener('resize', taille);

  // ───────────── la métamorphose (12-12, Edouard : « option où forme et couleur changent automatiquement ») ─────────────
  // 2e (12-12, Edouard : « que le mandala évolue tout en bougeant, en méditation, en transe ou en dessin, en restant dans le même
  // style ») : la même case, au même endroit, dans les trois modes. Tour à tour, une forme neuve puis des couleurs qui glissent
  // d'un cran : chaque couleur prend la place de sa voisine dans l'ordre des teintes. Toujours le même style (même avec « Au
  // hasard »), le même papier, la même technique et les mêmes couleurs. Chaque pas se fond lentement dans le suivant pendant que
  // le mandala tourne : un pas toutes les 24 s (×1), toutes les 10 s au plus vite (×20), un fondu de 5 s au moins, jamais
  // d'éclair. Le premier pas vient 6 s après avoir coché la case : on voit tout de suite qu'elle marche.
  // 2f (12-12, Edouard : « qu'il se transforme plus rapidement en changeant de couleur et de forme pendant qu'il tourne ») :
  // chaque pas change la forme ET les couleurs, toutes les 6 s à ×1 et toutes les 2,4 s à ×20, en fondus de 1,5 à 3 s, sans
  // que le mandala cesse de tourner. Le premier pas vient 1,5 s après la case ; en Dessin, 1,5 s après ton dernier geste.
  // 2f bis (Edouard : « quand le mandala tourne, il doit pouvoir changer seul ses couleurs et ses formes ») : activée d'office,
  // sauf « mouvement réduit » (image fixe). Sa clé à elle (mdo_mandala_evo) : un ancien « éteint » ne cache pas ce défaut.
  // Le premier pas vient 1,5 s après que le mandala se met à tourner, et 1,5 s après « Commencer » ; puis toutes les 5,5 s à ×1.
  // En Dessin, ton dessin change quand tu ne dessines pas (1,5 s sans geste depuis 2f) : ses branches (6, 8, 12 ou 16) et ses couleurs ;
  // un mandala colorié fait passer ses couleurs d'une couronne à l'autre. Ce n'est que l'affichage : les traits, les motifs et
  // les zones coloriées ne changent jamais. Dès que tu touches le dessin (ou décoches la case), il revient tel que tu l'as fait.
  // « Enregistrer » garde ton dessin tel que tu l'as fait, et le fait revenir à l'écran (2f) ; le lien partagé (méditation,
  // transe) donne le mandala affiché.
  var EVO = { meditatif: { r: 0, n: 0 }, transe: { r: 0, n: 0 } }, tEvo = 0, evoA = null, evo0 = 0, evoD = 0, voile = null, tEvoR = 0, tEvoR1 = 0, evoKn = 0, evoDt = 1 / 60;
  var EVO_1 = 1.5;                       // le premier pas, en secondes après avoir coché la case (2f)
  if (ROT0 && EVO[ROT0.md]) EVO[ROT0.md].r = ROT0.r;      // un lien partagé pendant une métamorphose
  function periodeEvo() { return Math.max(2.4, 5.5 / Math.pow(reg.vit || 1, 0.3)); }        // 2f : ×1 5,5 s, ×4 3,6 s, ×20 2,4 s
  function fonduEvo() { return Math.min(3, Math.max(1.5, periodeEvo() * 0.45)) * 1000; }    // 2f : ×1 2,5 s, ×20 1,5 s
  function palEvo(p, r) {                // la même palette, chaque couleur remplacée r fois par sa voisine (dans l'ordre des teintes)
    var n = p.ordre.length; r = ((r % n) + n) % n; if (!r) return p;
    var cle = p.cle + '|e' + r; if (PALS[cle]) return PALS[cle];
    var q = {}, k; for (k in p) q[k] = p[k];
    q.cle = cle;
    q.teintes = p.teintes.map(function (c) { var j = p.ordre.indexOf(c); return p.ordre[((j < 0 ? 0 : j) + r) % n]; });
    q.ordre = p.ordre.map(function (c, j) { return p.ordre[(j + r) % n]; });
    return (PALS[cle] = q);
  }
  function palVue(md) { md = mt(md || reg.mode); var e = EVO ? EVO[md] : null; return palEvo(pal(md), e ? e.r : 0); }   // la palette telle qu'on la voit
  function rotEvo() {                    // le déplacement des couleurs du mode, pour le lien (0 : les couleurs à leur place)
    var md = mt(reg.mode), e = EVO ? EVO[md] : null, n = e ? pal(md).ordre.length : 0;
    return n > 1 ? ((e.r % n) + n) % n : 0;
  }
  function evolue() {                    // un pas de la métamorphose
    if (reg.mode === 'dessin') { evolueD(); return; }
    if (!mand || !S) return;
    var md = mt(reg.mode), o = reg.m[md], e = EVO[md];
    var fam = o.fam, s = tire(), essai = 0;   // une forme neuve du même style (jamais un autre, même « Au hasard »), sur le même papier
    TYPES = papiersDe(pal(md), fam); var t0 = typeDe(o.graine, fam);
    while (typeDe(s, fam) !== t0 && ++essai < 40) s = tire();
    var r = pal(md).ordre.length > 1 ? e.r + 1 : e.r, p = palEvo(pal(md), r), cle = cleDe(md, fam, s, p);   // 2f : et, dans le même pas, les couleurs glissent d'un cran
    var fin = function (m) {
      var vieux = mands[md];
      m.cle = cle; e.n++; e.r = r; o.graine = s; garde();
      if (evoA) finEvoA();
      if (!M.reduit) { evoA = mand; evo0 = performance.now(); evoD = fonduEvo(); }
      mands[md] = mand = m; if (vieux && vieux !== m && vieux !== evoA) libereMand(vieux);
      aria(); if (/^#m=/.test(location.hash)) lien(); demande(); apres();
    };
    if (M.reduit) fin(construit(S, s, fam, p, md === 'transe'));
    else { clearTimeout(tApres); lanceTache({ cle: cle, md: md, fam: fam, graine: s, p: p, evo: true, fin: fin }); }
  }
  function evoRaz(couleurs) {            // un choix de la personne : la métamorphose repart de là (et ses couleurs, si elle vient de les choisir)
    tEvo = 0; if (TACHE && TACHE.evo) arreteTache();   // un fondu commencé va au bout, ou le prochain mandala part de lui
    if (couleurs && EVO[mt(reg.mode)]) EVO[mt(reg.mode)].r = 0;
  }
  function libereVoile() { if (voile) { voile.width = voile.height = 1; voile = null; } }
  // 2f : un pas toutes les 2 à 6 s. Chaque mandala remplacé rend aussitôt la mémoire de ses toiles, au lieu d'attendre le
  // ramasse-miettes : sans cela, sur un téléphone, les toiles s'accumulent et l'animation ralentit (iPhone : plafond des toiles).
  function finEvoA() {                   // le fondu fini (ou arrêté) : l'ancien mandala n'est plus dessiné
    var a = evoA; evoA = null; libereVoile();
    if (a && a !== mands.meditatif && a !== mands.transe) libereMand(a);
  }
  function libereMand(m) {               // ses toiles, sauf celles qui servent encore (mandalas gardés, papiers, textures)
    var l = []; toilesDe(m, l); rend(l, m);
  }
  function rend(l, m) {
    var garde = [], k;
    for (k in mands) toilesDe(mands[k], garde);
    for (k in PRETS) toilesDe(PRETS[k], garde);
    if (evoA && evoA !== m) toilesDe(evoA, garde);
    for (k in fonds) garde.push(fonds[k]);
    for (k in TUI) garde.push(TUI[k]);
    l.forEach(function (cv) { if (garde.indexOf(cv) < 0) cv.width = cv.height = 1; });
  }
  function toilesDe(m, l, d) {           // les toiles d'un mandala : ses couronnes, leurs lueurs, sa spirale
    d = d || 0;
    for (var k in m) {
      var v = m[k];
      if (!v || typeof v !== 'object') continue;
      if (v instanceof HTMLCanvasElement) { if (l.indexOf(v) < 0) l.push(v); }
      else if (d < 3 && (Array.isArray(v) || Object.getPrototypeOf(v) === Object.prototype)) toilesDe(v, l, d + 1);
    }
  }
  function evoPas(dt) {                  // à chaque image : le temps file seulement quand la métamorphose est choisie
    if (dt > 0) evoDt = dt;
    if (!reg.evol || TRK) return;        // pendant le trataka, le mandala ne change pas
    if (reg.mode === 'dessin') { evoPasD(dt); return; }
    tEvo += dt;
    if (tEvo >= periodeEvo() && !evoA && !TACHE) { tEvo = 0; evolue(); }
  }
  function evoDessine() {                // pendant le fondu : l'ancien mandala, qui tourne encore, s'efface sur le nouveau
    if (!evoA) return;
    var f = (performance.now() - evo0) / evoD;
    if (f >= 1 || reg.mode === 'dessin' || M.reduit) { finEvoA(); return; }
    var neuf = !voile || voile.width !== S;
    if (neuf) { libereVoile(); voile = toile0(S); }
    if (neuf || ++evoKn >= pasVoile()) {   // l'ancien mandala n'est redessiné que lorsqu'il a bougé d'un demi-pixel
      evoKn = 0;
      var vx = voile.getContext('2d');
      vx.setTransform(1, 0, 0, 1, 0, 0); vx.globalCompositeOperation = 'source-over'; vx.globalAlpha = 1; vx.clearRect(0, 0, S, S);
      compose(vx, S, tb, evoA, angs, angS, kT);
    }
    g.globalAlpha = 1 - f * f * (3 - 2 * f); g.drawImage(voile, 0, 0); g.globalAlpha = 1;
  }
  function pasVoile() {                 // combien d'images l'ancien mandala peut servir tel quel : en méditation lente, jusqu'à 4
    if (kT > 0.01) return 1;            // en transe, la spirale tourne trop vite
    var r = S / 2 * U, px = (TAU / 240 * reg.vit * 0.8 + 0.0063) * r * evoDt;   // la couronne la plus rapide, plus la respiration
    return Math.max(1, Math.min(4, Math.floor(0.5 / Math.max(1e-6, px))));
  }
  function evoBientot() {                // 2f : « Commencer » : le premier changement vient 1,5 s après (méditation et transe)
    if (reg.evol && reg.mode !== 'dessin') tEvo = Math.max(tEvo, periodeEvo() - EVO_1);
  }
  function evoUI(dit) {                  // la case, le temps qui repart ; sans mouvement (réglage du système), un changement net toutes les 45 s
    if (el.evo) el.evo.checked = reg.evol;
    root.setAttribute('data-evo', reg.evol ? '1' : '0');
    clearInterval(tEvoR); clearTimeout(tEvoR1); tEvoR = tEvoR1 = 0;
    tEvo = reg.evol ? Math.max(0, periodeEvo() - EVO_1) : 0; tEvoD = 0;   // 2f : 1,5 s après la case, ou dès que le mandala tourne
    if (dit && reg.evol) evoCase = performance.now() / 1000;
    if (!reg.evol) { finEvoA(); if (TACHE && TACHE.evo) arreteTache(); evoRazD(1200); }
    else if (M.reduit) {
      var pas = function () { if (!document.hidden && visible && !TRK && (reg.mode !== 'dessin' || pretD())) { evolue(); dessine(); } };
      if (dit) tEvoR1 = setTimeout(pas, EVO_1 * 1000 + 60);
      tEvoR = setInterval(pas, 45000);
    }
    if (dit) dire(M.t(!reg.evol ? 'evo_off' : reg.mode === 'dessin' && T.evo_on_d ? 'evo_on_d' : 'evo_on'));
  }

  // ── en Dessin : seul l'affichage se transforme ; les traits, les motifs et le mandala colorié restent tels quels ──
  var EVD = { cv: null, cvA: null, f0: 0, fD: 1, et: { n: 0, r: 0, s: 0 } }, EVJ = null, tEvoD = 0, etD = { n: 0, r: 0, s: 0 };
  function aDessin() {                   // quelque chose à transformer : un trait, un motif, une couronne ou une zone coloriée
    for (var i = 0; i < traits.length; i++) { var m = traits[i].mat; if (TAILLES[m] || m === 'motifs' || m === 'couronne') return true; }
    var r = ETAT.fam ? ETAT.rempli : {}; for (var k in r) return true;   // ETAT : l'état du mandala colorié, à jour à chaque image
    return false;
  }
  function evoTouche() {                 // régler un outil du dessin, c'est s'apprêter à dessiner : le dessin revient tel quel
    if (reg.mode !== 'dessin') return;
    geste = performance.now() / 1000; evoRazD(600);
  }
  var evoCase = 0;                       // 2f : quand la case a été cochée (le premier pas attend 1,5 s, sans arrêter la rotation)
  function pretD() { return reg.mode === 'dessin' && !enCours && aDessin() && performance.now() / 1000 - Math.max(geste, evoCase) > EVO_1; }
  function evoPasD(dt) {                 // 2f : le premier pas 1,5 s après ton dernier geste (ou après la case), puis un pas par période
    if (EVJ) { chantierD(false); return; }
    if (!pretD()) { tEvoD = 0; return; }
    tEvoD += dt;
    if ((!etD.n || tEvoD >= periodeEvo()) && !EVD.cvA) { tEvoD = 0; evolueD(); }   // 2f : le premier pas tout de suite
  }
  function ordreD() {                    // tes couleurs dans l'ordre des teintes (les très claires à la fin), comme pour les mandalas
    var rang = function (k) { var q = tsl(rgbCoul(k)); return q[2] > 0.8 ? 2 : (q[0] + 0.04) % 1; };
    return coulD().slice().sort(function (a, b) { return rang(a) - rang(b); });
  }
  function coulEvo(k, O, r) {            // la couleur k, r crans plus loin dans l'ordre des teintes (l'encre reste l'encre)
    if (k === ENC || O.length < 2 || !r) return k;
    var i = O.indexOf(k);
    if (i < 0) { var c0 = rgbCoul(k), bd = Infinity; O.forEach(function (q, j) { var d = vDist(rgbCoul(q), c0); if (d < bd) { bd = d; i = j; } }); }
    return O[(i + r) % O.length];
  }
  function symEvo(s, n) { var l = C.syms || [s], i = l.indexOf(s); return i < 0 || !n ? s : l[(i + n) % l.length]; }   // 6, 8, 12, 16
  function vueTraits(et) {               // les traits tels qu'on les voit : des copies (l'original ne change jamais)
    if (!et.n) return traits;
    var O = ordreD();
    return traits.map(function (tr) {
      if (!TAILLES[tr.mat] && tr.mat !== 'motifs' && tr.mat !== 'couronne') return tr;
      var q = {}, k; for (k in tr) q[k] = tr[k];
      q.geo = null; q.k = coulEvo(tr.k, O, et.r); q.col = rgbCoul(q.k); q.s = symEvo(tr.s, et.s);
      return q;
    });
  }
  function vueRempli(e, et) {            // le mandala colorié tel qu'on le voit : les couleurs passent d'une couronne à l'autre, puis glissent d'un cran
    if (!et.n || !e.fam) return e.rempli;
    var G = geoGab(e.fam), O = ordreD(), un = {}, noms = [], r = {}, k;
    for (k in e.rempli) { var p = k.split('.'), u = p[0] + '.' + p[1]; if (!un[u]) { un[u] = {}; noms.push(u); } un[u][p[2]] = e.rempli[k]; }
    noms.sort(function (a, b) { var A = a.split('.'), B = b.split('.'); return (A[0] - B[0]) || (A[1] - B[1]); });
    var nb = function (u) { var p = u.split('.'), it = G.elems[+p[0]]; return it.rb ? it.rb.filter(function (q) { return q.g === +p[1]; }).length : it.n; };
    noms.forEach(function (u, i) {       // chaque couronne prend les couleurs de celle d'avant (s crans), ramenées à son nombre de zones
      var src = noms[((i - et.s) % noms.length + noms.length) % noms.length], ns = nb(src), nd = nb(u), cs = un[src];
      for (var j = 0; j < nd; j++) { var kc = cs[Math.floor(j * ns / nd)]; if (kc) r[u + '.' + j] = coulEvo(kc, O, et.r); }
    });
    return r;
  }
  function evolueD() {                   // un pas en Dessin : les branches (et les couronnes coloriées), puis les couleurs
    if (!S || !aDessin()) return;
    var O = ordreD(), n = etD.n + 1;
    etD = { n: n, s: etD.s + 1, r: etD.r + (O.length > 1 ? 1 : 0) };   // 2f : les branches et les couleurs à chaque pas
    if (EVJ) EVJ.cv.width = EVJ.cv.height = 1;
    var e = etatGab(); if (!e.fam) e = { fam: famGab(), rempli: {} };   // le mandala à colorier affiché sans zone coloriée (aperçu) reste visible
    EVJ = { cv: toile0(S), l: vueTraits(etD), i: -1, e: e, et: etD };
    if (M.reduit) chantierD(true);       // sans mouvement : tout de suite, sans fondu
  }
  function chantierD(tout) {             // le dessin transformé, peint par morceaux (10 ms par image au plus) : l'animation reste fluide
    var J = EVJ, t0 = performance.now(), x = J.cv.getContext('2d');
    while (EVJ === J && (tout || performance.now() - t0 < 10)) {
      if (J.i < 0) {                     // d'abord le mandala colorié, s'il y en a un
        J.i = 0;
        if (J.e.fam) { var gb = rendGabarit(J.e.fam, vueRempli(J.e, J.et), Math.min(S, GABMAX), true), gw = gb.width * S / gb.S0; x.drawImage(gb, (S - gw) / 2, (S - gw) / 2, gw, gw); gb.width = gb.height = 1; }
      } else if (J.i < J.l.length) { try { rendTrait(x, J.l[J.i], S); } catch (er) {} J.i++; }   // un trait qui échoue ne bloque jamais la suite
      else {                             // fini : l'image d'avant s'efface lentement sur la nouvelle
        EVJ = null; libereD();
        if (!M.reduit) { EVD.cvA = EVD.cv || imageD(); EVD.f0 = performance.now(); EVD.fD = fonduEvo(); }
        else if (EVD.cv) EVD.cv.width = EVD.cv.height = 1;
        EVD.cv = J.cv; EVD.et = J.et; demande();
      }
    }
  }
  function imageD() {                    // le dessin tel que tu l'as fait (le mandala colorié, puis les traits), pour le fondu
    var cv = toile0(S), x = cv.getContext('2d'), gb = gabarit();
    if (gb) { var gw = gb.width * S / gb.S0; x.drawImage(gb, (S - gw) / 2, (S - gw) / 2, gw, gw); }
    if (couche) x.drawImage(couche, 0, 0, S, S);
    return cv;
  }
  function libereD() { if (EVD.cvA) { EVD.cvA.width = EVD.cvA.height = 1; EVD.cvA = null; } }
  function fonduD() {                    // la part de l'image d'avant qui reste (0 : le fondu est fini)
    if (!EVD.cvA) return 0;
    var f = (performance.now() - EVD.f0) / EVD.fD;
    if (f >= 1 || M.reduit || EVD.cvA.width !== S) { libereD(); return 0; }
    return 1 - f * f * (3 - 2 * f);
  }
  function finitFondu(x, S2, f) { if (f > 0 && EVD.cvA) { x.globalAlpha = f; x.drawImage(EVD.cvA, -S2 / 2, -S2 / 2, S2, S2); x.globalAlpha = 1; } }
  function evoRazD(fondu) {              // le dessin revient tel que tu l'as fait (en fondu de « fondu » ms) ; la métamorphose repartira de lui
    if (EVJ) { EVJ.cv.width = EVJ.cv.height = 1; EVJ = null; }
    tEvoD = 0; etD = { n: 0, r: 0, s: 0 };
    var vu = EVD.cv, f = fonduD(); EVD.cv = null; EVD.et = etD;
    if (!vu) return;
    if (f > 0 && EVD.cvA && vu.width === S) {   // en plein fondu : le retour part de l'image vue à cet instant (aucun saut)
      var xv = vu.getContext('2d'); xv.setTransform(1, 0, 0, 1, 0, 0);
      xv.globalCompositeOperation = 'destination-in'; xv.fillStyle = 'rgba(0,0,0,' + (1 - f) + ')'; xv.fillRect(0, 0, S, S);   // 2f : l'image neuve telle
      xv.globalCompositeOperation = 'source-over'; xv.globalAlpha = f; xv.drawImage(EVD.cvA, 0, 0, S, S); xv.globalAlpha = 1;   // qu'elle se voyait (1 - f), puis l'ancienne (f)
    }
    libereD();
    if (fondu && !M.reduit && vu.width === S) { EVD.cvA = vu; EVD.f0 = performance.now(); EVD.fD = fondu; }
    else vu.width = vu.height = 1;
    demande();
  }

  // ───────────── les aides (12-12, 2a ter) : le trataka guidé, la respiration 5-5, le point au centre ─────────────
  // Le trataka : 1 min le regard posé sur le point du centre (le mandala ralentit), une cloche, 45 s les yeux fermés sur un écran
  // noir qui vient en 3 s, une cloche, puis le retour en 8 s. La respiration : le mandala grandit 5 s puis revient 5 s, en temps réel
  // (la vitesse choisie n'y change rien) ; les trois premiers souffles sont nommés sous le cercle. Le point au centre : un bindu et des
  // bords plus sombres. La cloche passe par une balise audio. Rien ne clignote : chaque changement est un fondu lent.
  var TRK = null, TRK_D = [60, 45, 10], kB = 0, kR = 1, kS = 0, souf0 = 0, bSouf = 0, aideCv = null, aideCle = '', cloche = null,
      tSoufR = 0, soufTxt = null, noirPlein = false, tNoir = 0;
  function phSouffle() { return (((performance.now() - souf0) / 10000) % 1 + 1) % 1; }   // de 0 à 0,5 : inspire ; de 0,5 à 1 : expire
  function aidesPas(dt) {                // à chaque image : les fondus du point, du ralenti et du souffle
    var vers = function (k, c, tau) { return k + (c - k) * (1 - Math.exp(-dt / tau)); };
    kB = vers(kB, reg.bindu || TRK ? 1 : 0, 0.8);
    kR = vers(kR, TRK && TRK.ph < 2 ? 0.35 : 1, 2.5);
    kS = vers(kS, reg.souffle ? 1 : 0, 0.9);
    if (reg.souffle || kS > 0.001) { var ph = phSouffle(); bSouf = (1 - Math.cos(TAU * ph)) / 2; legende(ph); }
  }
  function legende(ph) {                 // « Inspire », « Expire » : les trois premiers souffles (toujours, sans mouvement)
    if (!el.souf2) return;
    var vu = reg.souffle && reg.mode !== 'dessin' && !(TRK && TRK.ph === 1) && (M.reduit || performance.now() - souf0 < 30000);
    var w = vu ? M.t(ph < 0.5 ? 'souf_in' : 'souf_out') : '';
    if (w === soufTxt) return;
    soufTxt = w;
    if (w) el.souf2.textContent = w;
    el.souf2.classList.toggle('on', !!w);
  }
  function aideImage() {                 // le point au centre et les bords plus sombres, dessinés une fois pour cette taille et ce papier
    var clair = !!mand.clair, L = mand.lu || OR, cle = S + '|' + clair + '|' + L[1].join() + '|' + L[2].join();
    if (aideCv && aideCle === cle) return aideCv;
    if (!aideCv) aideCv = toile0(S); else if (aideCv.width !== S) aideCv.width = aideCv.height = S;
    var x = aideCv.getContext('2d'), m = S / 2, sombre = clair ? [44, 26, 12] : [0, 0, 0], v, h, rb = Math.max(2.5, m * 0.018);
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, S, S); x.translate(m, m);
    v = x.createRadialGradient(0, 0, m * 0.4, 0, 0, m);
    v.addColorStop(0, rgba(sombre, 0)); v.addColorStop(0.6, rgba(sombre, clair ? 0.1 : 0.16)); v.addColorStop(1, rgba(sombre, clair ? 0.38 : 0.55));
    x.fillStyle = v; x.beginPath(); x.arc(0, 0, m, 0, TAU); x.fill();
    h = x.createRadialGradient(0, 0, 0, 0, 0, rb * 6);
    if (clair) { h.addColorStop(0, rgba([255, 249, 235], 0.85)); h.addColorStop(0.4, rgba(L[1], 0.25)); h.addColorStop(1, rgba(L[1], 0)); }
    else { h.addColorStop(0, rgba(L[2], 0.8)); h.addColorStop(0.35, rgba(L[1], 0.28)); h.addColorStop(1, rgba(L[1], 0)); }
    x.fillStyle = h; x.beginPath(); x.arc(0, 0, rb * 6, 0, TAU); x.fill();
    if (clair) { x.strokeStyle = rgba([255, 248, 230], 0.8); x.lineWidth = rb * 0.35; x.beginPath(); x.arc(0, 0, rb * 1.25, 0, TAU); x.stroke(); }
    x.fillStyle = clair ? rgba([36, 16, 8], 0.92) : rgba([255, 250, 236], 0.97); x.beginPath(); x.arc(0, 0, rb, 0, TAU); x.fill();
    aideCle = cle; return aideCv;
  }
  function aideDessine() {               // par-dessus tout le reste : le point ne bouge jamais
    if (kB < 0.004 || reg.mode === 'dessin' || !mand || !S) return;
    g.globalAlpha = Math.min(1, kB); g.drawImage(aideImage(), 0, 0); g.globalAlpha = 1;
  }
  function aidesUI(dit) {                // les deux cases ; sans mouvement (réglage du système), le souffle est nommé à chaque fois
    if (el.souf) el.souf.checked = reg.souffle;
    if (el.bindu) el.bindu.checked = reg.bindu;
    clearInterval(tSoufR); tSoufR = 0;
    if (reg.souffle && M.reduit) { legende(phSouffle()); tSoufR = setInterval(function () { legende(phSouffle()); }, 250); }
    if (!reg.souffle) legende(0);
    if (M.reduit) { kB = reg.bindu || TRK ? 1 : 0; kS = 0; dessine(); }
    if (dit) dire(M.t(dit === 'souf' ? (reg.souffle ? 'souf_on' : 'souf_off') : (reg.bindu ? 'bindu_on' : 'bindu_off')));
    last = 0; demande();
  }
  function prepareCloche() {             // la cloche du trataka : une balise audio, ouverte par le clic (iOS ne la laisse jouer qu'ainsi)
    try {
      if (!cloche) { cloche = new Audio(M.base + 'gongs/bol.mp3'); cloche.preload = 'auto'; }
      cloche.muted = true;
      var p = cloche.play(), fin = function () { cloche.pause(); cloche.currentTime = 0; cloche.muted = false; };
      if (p && p.then) p.then(fin).catch(function () { cloche.muted = false; }); else fin();
    } catch (e) {}
  }
  function sonne() {
    if (!cloche) return;
    try {
      cloche.pause(); cloche.currentTime = 0; cloche.muted = false; cloche.volume = Math.max(0.3, Math.min(0.8, reg.vol * 0.75));
      var p = cloche.play(); if (p && p.catch) p.catch(function () {});
    } catch (e) {}
  }
  function noir(on, duree) {             // l'écran noir des yeux fermés : il vient en 3 s, repart en 8 s
    var n = el.noir; if (!n) return;
    clearTimeout(tNoir); noirPlein = false;
    var d = duree || (on ? (M.reduit ? 1.2 : 3) : (M.reduit ? 2 : 8));
    n.style.transitionDuration = d + 's';
    if (on) {                            // posé au plus haut de la page (ou dans le plein écran) : rien ne passe par-dessus, pas même l'en-tête
      var hote = document.fullscreenElement || document.webkitFullscreenElement || document.body;
      if (n.parentNode !== hote) hote.appendChild(n);
      n.hidden = false; void n.offsetWidth; n.classList.add('on');
      tNoir = setTimeout(function () { noirPlein = true; }, d * 1000 + 300);          // tout noir : le mandala cesse de se dessiner
    } else {
      n.classList.remove('on'); last = 0; demande();
      tNoir = setTimeout(function () { n.hidden = true; ecrit(el.noirT, ''); }, d * 1000 + 100);
    }
  }
  function trataka() {                   // le bouton : commence le trataka, ou l'arrête
    if (TRK) { trkFin(true); return; }
    if (reg.mode === 'dessin') return;
    evoRaz(); prepareCloche(); M.eveil(true);
    TRK = { ph: 0, t0: performance.now(), iv: 0 };
    ecrit(el.trkT, M.t('trk_arreter'));
    dire(M.t('trk_debut'));
    if (el.scene.scrollIntoView) el.scene.scrollIntoView({ block: 'center', behavior: M.reduit ? 'auto' : 'smooth' });
    if (M.reduit) { kB = 1; dessine(); }
    TRK.iv = setInterval(trkTic, 250); trkTic();
    last = 0; demande();
    M.mesure('trataka', { mode: reg.mode });
  }
  function trkTic() {                    // les trois temps, et ce qu'il reste sous le cercle (et sur l'écran noir)
    if (!TRK) return;
    M.eveil(true);                       // l'écran reste allumé jusqu'au bout, même si une séance finit pendant le trataka
    var e = (performance.now() - TRK.t0) / 1000, d0 = TRK_D[0], d1 = d0 + TRK_D[1], d2 = d1 + TRK_D[2], txt;
    if (TRK.ph === 0 && e >= d0) { TRK.ph = 1; sonne(); dire(M.t('trk_ferme')); noir(true); legende(phSouffle()); }
    if (TRK.ph === 1 && e >= d1) { TRK.ph = 2; sonne(); dire(M.t('trk_ouvre')); noir(false); ecrit(el.noirT, ''); }
    if (TRK.ph === 2 && e >= d2) { trkFin(false); return; }
    txt = TRK.ph === 0 ? M.t('trk_i_fixe', { t: M.horloge(Math.max(0, Math.ceil(d0 - e))) })
        : TRK.ph === 1 ? M.t('trk_i_yeux', { t: M.horloge(Math.max(0, Math.ceil(d1 - e))) }) : M.t('trk_i_ouvre');
    el.i2.hidden = false; ecrit(el.i2, txt);
    if (TRK.ph === 1) ecrit(el.noirT, txt);
  }
  function trkFin(arret) {               // la fin, ou l'arrêt (bouton, Échap, passage au Dessin) : le retour reste un fondu
    if (!TRK) return;
    var ph = TRK.ph;
    clearInterval(TRK.iv); TRK = null;
    if (ph === 1 || (el.noir && !el.noir.hidden && el.noir.classList.contains('on'))) noir(false, arret ? 1.5 : null);
    ecrit(el.trkT, M.t('trk_bouton'));
    el.i2.hidden = true; ecrit(el.i2, '');
    if (etat !== 'cours') M.eveil(false);
    dire(M.t(arret ? 'trk_stop' : 'trk_finit'));
    if (M.reduit) { kB = reg.bindu ? 1 : 0; dessine(); }
    if (reg.souffle) legende(phSouffle());
    tEvo = 0; last = 0; demande();
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && TRK) trkFin(true); });
  if (el.noirX) el.noirX.addEventListener('click', function () { trkFin(true); });   // l'écran noir peut quitter la page du mandala

  // ───────────── départ ─────────────
  ['mode', 'duree', 'son', 'sym', 'trait', 'mat', 'papier', 'motif', 'couronne', 'gab'].forEach(function (n) { coche(n, reg[n]); });
  coche('style', reg.m.meditatif.style); coche('styleT', reg.m.transe.style); coche('tech', reg.tech); root.setAttribute('data-tech', reg.tech);
  el.miroir.checked = reg.miroir; if (el.csym) el.csym.checked = reg.csym; evoUI(false); souf0 = performance.now(); aidesUI(false);
  root.setAttribute('data-mode', reg.mode); root.setAttribute('data-mat', reg.mat);
  palUI(); couleurs(); volUI(); vitUI(); nuUI(false); papierUI(); etatUI('repos'); boutons();
  if (el.nu && document.getElementById('md-cn-d')) el.nu.setAttribute('aria-describedby', reg.mode === 'dessin' ? 'md-cn-d' : 'md-cn');
  if (reg.mode === 'dessin') construitBarre();
  root.addEventListener('touchstart', function () {}, { passive: true });   // iPhone : le bouton se montre pressé dès qu'on le touche
  taille(); demande();
  setTimeout(peintPastilles, 40);        // les pastilles coloriées viennent juste après le premier mandala
})();
