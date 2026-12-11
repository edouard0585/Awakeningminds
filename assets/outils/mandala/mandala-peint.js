/* MeditaDream · outil « mandala animé », dessiné à l'encre et colorié aux crayons de couleur (11-12-2026, soir).
   Remplace assets/outils/mandala.js (gardé tel quel). La version en matières de l'après-midi reste dans ce fichier
   (construitMatieres et ses familles : ardoise, papier, velours, sable, toile) ; elle n'est plus tirée.
   Chaque graine tire maintenant un papier (blanc, crème, ou noir avec contours au stylo blanc) et un dessin à l'encre
   colorié au crayon : le crayon n'accroche que les bosses du papier, ce qui est devant cache ce qui est derrière.
   Mêmes fonctions qu'avant : modes méditatif, transe et dessin, nouveau mandala, lien #m=<graine>.<palette>[.<couleurs>],
   image PNG sur demande, minuterie et sons, plein écran, vitesse ×0,5 à ×4, mouvement réduit (image fixe).
   Chaque graine tire un mandala fait de matières dessinées par ce code (rien n'est téléchargé) : points de peinture en
   relief sur ardoise, aquarelle et encre sur papier, pierres en cabochon et perles sur velours, poudres colorées des
   mandalas de sable, acrylique sur toile. Chaque anneau a sa matière, chaque mandala en mêle plusieurs.
   Les couleurs sont celles que la personne choisit : 1 à 10 parmi 20 (une palette remplit le choix d'un coup).
   En mode Dessin, le trait se répète en symétrie dans la matière choisie : points, perles, pierres, poudre, or ou pinceau.
   Quatre couronnes sont peintes une seule fois (canvas hors écran), puis tournées à chaque image : fluide sur téléphone.
   La lumière vient d'au-dessus du centre : reflets tournés vers le cœur, ombres vers le bord ; juste quand tout tourne. */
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
    cpt: $('.md-cpt'), cdire: $('.md-cdire'), nu: $('.md-nu')
  };
  var nuB = Array.prototype.slice.call(root.querySelectorAll('.md-co'));
  var g = el.cv.getContext && el.cv.getContext('2d'); if (!g || !C.palettes || !window.Path2D) return;
  var TAU = Math.PI * 2, U = 0.94, titre0 = document.title, VITS = C.vitesses || [1];
  var NU = C.nuancier || [], NK = NU.map(function (q) { return q.k; }), MAXC = C.max_couleurs || 10;

  // ───────────── réglages (gardés dans ce navigateur) ─────────────
  var R0 = M.lit('mandala', {}) || {};
  function parmi(v, l, d) { return l.indexOf(v) >= 0 ? v : d; }
  function nettoie(l) {          // des couleurs connues, sans doublon, dans l'ordre du nuancier, 10 au plus
    var vu = {}; (Array.isArray(l) ? l : []).forEach(function (k) { vu[k] = 1; });
    return NK.filter(function (k) { return vu[k]; }).slice(0, MAXC);
  }
  function deLaPalette(k) { return nettoie(C.palettes[k].coul); }
  var reg = {
    mode: parmi(R0.mode, C.modes, C.defaut.mode), pal: C.palettes[R0.pal] ? R0.pal : C.defaut.pal,
    duree: parmi(+R0.duree, C.durees, C.defaut.duree), son: parmi(R0.son, C.sons, C.defaut.son),
    vol: typeof R0.vol === 'number' ? Math.max(0, Math.min(1, R0.vol)) : 0.7,
    sym: parmi(+R0.sym, C.syms, C.defaut.sym), miroir: R0.miroir !== false, trait: parmi(R0.trait, C.traits, C.defaut.trait),
    graine: typeof R0.graine === 'number' ? R0.graine >>> 0 : C.graine, vit: parmi(+R0.vit, VITS, 1),
    mat: parmi(R0.mat, C.matieres || [], C.defaut.mat)
  };
  reg.coul = nettoie(R0.coul);       // première visite : la sélection de départ (8 couleurs), sinon la palette gardée
  if (!reg.coul.length) reg.coul = reg.pal === C.defaut.pal && C.coul_defaut ? nettoie(C.coul_defaut) : deLaPalette(reg.pal);
  function masque(l) { var m = 0; l.forEach(function (k) { m += Math.pow(2, NK.indexOf(k)); }); return m.toString(36); }
  function demasque(s) { var m = parseInt(s, 36) || 0, l = []; for (var i = 0; i < NK.length && m > 0; i++) { if (m % 2) l.push(NK[i]); m = Math.floor(m / 2); } return nettoie(l); }
  var h0 = (location.hash || '').match(/^#m=([0-9a-z]{1,8})(?:\.([a-z]+))?(?:\.([0-9a-z]{1,5}))?$/);
  if (h0) {
    reg.graine = parseInt(h0[1], 36) >>> 0;
    if (h0[2] && C.palettes[h0[2]]) { reg.pal = h0[2]; reg.coul = deLaPalette(reg.pal); }
    var hc = h0[3] ? demasque(h0[3]) : []; if (hc.length) reg.coul = hc;
    if (reg.mode === 'dessin') reg.mode = 'meditatif';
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

  // ───────────── textures dessinées une fois : grain, poudre, feuille d'or, trame de toile ─────────────
  var grainCv = null;
  function grain() {
    if (grainCv) return grainCv;
    var n = 192, cv = toile0(n), x = cv.getContext('2d'), r = alea(20261211), i;
    var p = toile0(24), px = p.getContext('2d'), im = px.createImageData(24, 24), d = im.data;
    for (i = 0; i < d.length; i += 4) { var v = r() < 0.5; d[i] = v ? 255 : 20; d[i + 1] = v ? 240 : 12; d[i + 2] = v ? 214 : 6; d[i + 3] = Math.round(r() * 70); }
    px.putImageData(im, 0, 0); x.imageSmoothingEnabled = true; x.drawImage(p, 0, 0, n, n);
    im = x.getImageData(0, 0, n, n); d = im.data;
    for (i = 0; i < d.length; i += 4) {
      var a = r();
      if (a < 0.2) { d[i] = 16; d[i + 1] = 9; d[i + 2] = 4; d[i + 3] = Math.min(255, d[i + 3] + Math.round(r() * 120)); }
      else if (a > 0.95) { d[i] = 255; d[i + 1] = 246; d[i + 2] = 226; d[i + 3] = Math.min(255, d[i + 3] + Math.round(r() * 60)); }
    }
    x.putImageData(im, 0, 0);
    return (grainCv = cv);
  }
  function motif(x, tuile, sc) {         // un motif répété à l'échelle des pixels, quelle que soit la transformation en cours
    var p = x.createPattern(tuile, 'repeat');
    if (p && p.setTransform && window.DOMMatrix) { try { p.setTransform(new DOMMatrix([sc, 0, 0, sc, 0, 0])); } catch (e) {} }
    return p;
  }
  function couvre(cv, tuile, force, sc) {   // poser une texture sur ce qui est déjà peint (et seulement là)
    var x = cv.getContext('2d'); x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-atop'; x.globalAlpha = force;
    x.fillStyle = motif(x, tuile, sc || 1); x.fillRect(0, 0, cv.width, cv.height); x.restore();
  }
  function grene(cv, force, k) { couvre(cv, grain(), force, k > 1.25 ? k * 0.8 : 1); }
  var TUI = {};
  function tuile(cle, n, f) { if (TUI[cle]) return TUI[cle]; var cv = toile0(n), x = cv.getContext('2d'); f(x, n, alea(hash(cle))); return (TUI[cle] = cv); }
  function tuilePoudre(c) {              // poudre colorée : chaque grain a sa nuance, quelques grains clairs, quelques ombres
    return tuile('pd' + c, 64, function (x, n, r) {
      var im = x.createImageData(n, n), d = im.data, cl = mix(c, BLANC, 0.3), so = mix(c, NOIR, 0.36);
      for (var i = 0; i < d.length; i += 4) {
        var v = r(), q = v < 0.12 ? mix(c, so, 0.5 + r() * 0.5) : v > 0.975 ? mix(cl, BLANC, r() * 0.35) : mix(c, v < 0.55 ? so : cl, r() * 0.45);
        d[i] = q[0]; d[i + 1] = q[1]; d[i + 2] = q[2]; d[i + 3] = 255;
      }
      x.putImageData(im, 0, 0);
    });
  }
  function tuileEparse(c) {              // des grains égarés autour d'une forme de poudre
    return tuile('pe' + c, 64, function (x, n, r) {
      var im = x.createImageData(n, n), d = im.data;
      for (var i = 0; i < d.length; i += 4) { if (r() < 0.13) { var q = mix(c, r() < 0.5 ? BLANC : NOIR, r() * 0.35); d[i] = q[0]; d[i + 1] = q[1]; d[i + 2] = q[2]; d[i + 3] = 255; } }
      x.putImageData(im, 0, 0);
    });
  }
  function tuileTrous() {                // pour effranger le bord d'une forme de poudre
    return tuile('trous', 64, function (x, n, r) {
      var im = x.createImageData(n, n), d = im.data;
      for (var i = 0; i < d.length; i += 4) d[i + 3] = r() < 0.3 ? 255 : 0;
      x.putImageData(im, 0, 0);
    });
  }
  function tuileOr() {                   // la feuille d'or : carrés posés à la main, joints, craquelures, paillettes
    return tuile('or', 120, function (x, n, r) {
      var c = 30, i, j, px, py;
      x.fillStyle = rgba(OR[1], 1); x.fillRect(0, 0, n, n);
      for (i = 0; i < 4; i++) for (j = 0; j < 4; j++) {
        var t = r(), col = t < 0.5 ? mix(OR[1], OR[0], (0.5 - t) * 0.7) : mix(OR[1], OR[2], (t - 0.5) * 1.2);
        x.fillStyle = rgba(col, 1); x.fillRect(i * c + (r() - 0.5) * 3, j * c + (r() - 0.5) * 3, c + 2, c + 2);
      }
      for (i = 0; i < 12; i++) { var gx = r() * n, gy = r() * n, q = x.createRadialGradient(gx, gy, 0, gx, gy, 10 + r() * 20); q.addColorStop(0, 'rgba(255,246,210,.35)'); q.addColorStop(1, 'rgba(255,246,210,0)'); x.fillStyle = q; x.fillRect(0, 0, n, n); }
      x.lineWidth = 1; x.strokeStyle = rgba(OR[0], 0.5);
      for (i = 0; i <= 4; i++) { x.beginPath(); x.moveTo(i * c, 0); x.lineTo(i * c + (r() - 0.5) * 2, n); x.moveTo(0, i * c); x.lineTo(n, i * c + (r() - 0.5) * 2); x.stroke(); }
      x.lineWidth = 0.6;
      for (i = 0; i < 28; i++) { x.beginPath(); px = r() * n; py = r() * n; x.moveTo(px, py); for (j = 0; j < 4; j++) { px += (r() - 0.5) * 12; py += (r() - 0.5) * 12; x.lineTo(px, py); } x.strokeStyle = rgba(OR[0], 0.32); x.stroke(); }
      for (i = 0; i < 110; i++) { x.fillStyle = r() < 0.55 ? 'rgba(255,250,228,.75)' : rgba(OR[0], 0.4); x.fillRect(r() * n, r() * n, 1, 1); }
    });
  }
  function tuileTrame() {                // la trame d'une toile de peintre : fils croisés
    return tuile('trame', 8, function (x, n) {
      x.fillStyle = 'rgba(255,255,255,.55)'; x.fillRect(0, 0, n, 1); x.fillRect(0, 4, n, 1);
      x.fillStyle = 'rgba(0,0,0,.5)'; x.fillRect(1, 0, 1, n); x.fillRect(5, 0, 1, n);
      x.fillStyle = 'rgba(0,0,0,.18)'; x.fillRect(0, 2, n, 1); x.fillRect(0, 6, n, 1);
    });
  }

  // ───────────── le pinceau du mandala en cours ─────────────
  var B = null;   // palette, échelle (u : rayon en px, k : finesse), hasard, taille du grain, éclats (rehauts qui scintillent)
  function lin(x, a, b, st) { var q = x.createLinearGradient(a, 0, b, 0); for (var i = 0; i < st.length; i++) q.addColorStop(st[i][0], st[i][1]); return q; }
  function rad(x, cx, cy, r0, r1, st) { var q = x.createRadialGradient(cx, cy, r0, cx, cy, r1); for (var i = 0; i < st.length; i++) q.addColorStop(st[i][0], st[i][1]); return q; }
  function orRond(x, cx, cy, r) { return rad(x, cx - r * 0.3, cy - r * 0.15, 0, r * 1.15, [[0, rgba(mix(OR[2], BLANC, 0.3), 1)], [0.35, rgba(OR[2], 1)], [0.7, rgba(OR[1], 1)], [1, rgba(OR[0], 1)]]); }
  function cercleP(r) { var c = new Path2D(); c.arc(0, 0, r, 0, TAU); return c; }
  function anneauP(r0, r1) { var c = new Path2D(); c.arc(0, 0, r1, 0, TAU); if (r0 > 0) { c.moveTo(r0, 0); c.arc(0, 0, r0, 0, TAU, true); } return c; }
  function eclat(a, r) { B.eclats.push({ c: B.ci, a: a, r: r }); }
  function dpx(d) { return Math.max(3, Math.round(d * B.u)); }

  // ───────────── objets en relief, dessinés une fois (petit canvas) puis posés ─────────────
  // Dans leur petit canvas, le reflet est à gauche (−x) et l'ombre tombe à droite (+x) : posés tournés vers le bord
  // (x.rotate(angle)), leur reflet regarde le centre du mandala et leur ombre tombe vers l'extérieur.
  var SPR = {}, nSPR = 0;
  function cache(cle, f) { if (SPR[cle]) return SPR[cle]; if (++nSPR > 1400) { SPR = {}; nSPR = 1; } return (SPR[cle] = f()); }
  function feuille(d, marge) { var n = Math.ceil(d * (marge || 1.9)) + 4, cv = toile0(n); return { cv: cv, x: cv.getContext('2d'), m: n / 2, r: d / 2 }; }
  function ombre(x, f, col, k) {
    x.save(); x.shadowColor = 'rgba(0,0,0,' + (k || 0.6) + ')'; x.shadowBlur = Math.max(1, f.r * 0.48); x.shadowOffsetX = Math.max(0.6, f.r * 0.24);
    x.fillStyle = col; x.beginPath(); x.arc(f.m, f.m, f.r, 0, TAU); x.fill(); x.restore();
  }
  function sPoint(c, d) {                // un point de peinture en relief : dôme, reflet brillant, ombre portée
    return cache('p' + c + '|' + d, function () {
      var f = feuille(d), x = f.x, m = f.m, r = f.r;
      ombre(x, f, rgba(mix(c, NOIR, 0.3), 1), 0.62);
      x.fillStyle = rad(x, m - r * 0.3, m, r * 0.06, r * 1.05, [[0, rgba(mix(c, BLANC, 0.3), 1)], [0.55, rgba(c, 1)], [1, rgba(mix(c, NOIR, 0.32), 1)]]);
      x.beginPath(); x.arc(m, m, r, 0, TAU); x.fill();
      x.fillStyle = rad(x, m - r * 0.44, m - r * 0.08, 0, r * 0.46, [[0, 'rgba(255,255,255,.95)'], [0.3, 'rgba(255,255,255,.55)'], [1, 'rgba(255,255,255,0)']]);
      x.beginPath(); x.arc(m, m, r, 0, TAU); x.fill();
      x.lineWidth = Math.max(0.5, r * 0.1); x.strokeStyle = rgba(mix(c, BLANC, 0.5), 0.4); x.beginPath(); x.arc(m, m, r * 0.84, -0.8, 0.8); x.stroke();
      return { cv: f.cv, d: d };
    });
  }
  function sPerle(d, mode, c) {          // une perle : nacre aux reflets rose et vert, perle d'or, ou nacre teintée d'une couleur
    mode = mode || 'nacre';
    return cache('l' + mode + (c || '') + '|' + d, function () {
      var f = feuille(d), x = f.x, m = f.m, r = f.r, or = mode === 'or', te = mode === 'teinte';
      ombre(x, f, or ? rgba(OR[0], 1) : te ? rgba(mix(c, NOIR, 0.4), 1) : '#9d907c', 0.6);
      x.fillStyle = rad(x, m - r * 0.35, m - r * 0.05, r * 0.05, r, or
        ? [[0, '#fffbe6'], [0.25, rgba(OR[2], 1)], [0.65, rgba(OR[1], 1)], [1, rgba(OR[0], 1)]]
        : te ? [[0, rgba(mix(c, BLANC, 0.82), 1)], [0.35, rgba(mix(c, BLANC, 0.36), 1)], [0.8, rgba(c, 1)], [1, rgba(mix(c, NOIR, 0.38), 1)]]
          : [[0, '#ffffff'], [0.35, '#f6efe2'], [0.8, '#d9ccb6'], [1, '#a99a82']]);
      x.beginPath(); x.arc(m, m, r, 0, TAU); x.fill();
      if (!or) {                         // l'orient de la nacre : rose d'un côté, vert de l'autre, un voile lilas
        x.save(); x.beginPath(); x.arc(m, m, r, 0, TAU); x.clip(); x.globalCompositeOperation = 'source-atop';
        var ir = x.createLinearGradient(m, m - r, m, m + r);
        ir.addColorStop(0, 'rgba(110,228,186,.3)'); ir.addColorStop(0.42, 'rgba(255,255,255,0)'); ir.addColorStop(0.62, 'rgba(255,255,255,0)'); ir.addColorStop(1, 'rgba(255,140,186,.34)');
        x.fillStyle = ir; x.fillRect(m - r, m - r, 2 * r, 2 * r);
        x.fillStyle = rad(x, m + r * 0.42, m, 0, r * 0.7, [[0, 'rgba(186,166,255,.24)'], [1, 'rgba(186,166,255,0)']]); x.fillRect(m - r, m - r, 2 * r, 2 * r);
        x.restore();
      }
      x.fillStyle = rad(x, m - r * 0.4, m - r * 0.12, 0, r * 0.34, [[0, 'rgba(255,255,255,1)'], [0.4, 'rgba(255,255,255,.7)'], [1, 'rgba(255,255,255,0)']]);
      x.beginPath(); x.arc(m, m, r, 0, TAU); x.fill();
      x.lineWidth = Math.max(0.5, r * 0.1); x.strokeStyle = or ? 'rgba(255,240,190,.5)' : 'rgba(255,255,255,.5)'; x.beginPath(); x.arc(m, m, r * 0.82, -0.75, 0.75); x.stroke();
      return { cv: f.cv, d: d };
    });
  }
  // les pierres polies en cabochon, de la couleur choisie ; la texture est celle de la pierre la plus proche
  function genre(c) {
    var q = tsl(c), h = q[0] * 360, s = q[1], l = q[2];
    if (l > 0.8) return 'lune';                          // ivoire : pierre de lune
    if (h >= 30 && h < 46 && s < 0.75) return 'soie';    // or : œil-de-tigre
    if (h >= 160 && h < 200) return 'veines';            // turquoise
    if (h >= 200 && h < 245) return l > 0.6 ? 'vagues' : 'pyrite';   // larimar, lapis-lazuli
    if (h >= 245 && h < 300) return 'chevrons';          // améthyste
    if (h >= 70 && h < 160) return 'jade';
    if ((h < 14 || h >= 352) && l > 0.4) return 'pores'; // corail
    return 'nuages';                                     // cornaline, citrine, grenat, quartz rose
  }
  function sPierre(c, d, v) {
    var gn = genre(c);
    return cache('s' + gn + c + '|' + d + '|' + v, function () {
      var f = feuille(d, 1.8), x = f.x, m = f.m, r = f.r, g = alea(hash(gn + c + v) + d), i, j, px, py, lw = Math.max(0.5, d * 0.024);
      var cs = [mix(c, NOIR, 0.5), c, mix(c, BLANC, 0.55)];
      ombre(x, f, rgba(cs[0], 1), 0.65);
      x.save(); x.beginPath(); x.arc(m, m, r, 0, TAU); x.clip();
      x.fillStyle = rad(x, m - r * 0.25, m - r * 0.05, r * 0.05, r * 1.05, [[0, rgba(mix(cs[1], cs[2], 0.35), 1)], [0.55, rgba(cs[1], 1)], [1, rgba(cs[0], 1)]]);
      x.fillRect(m - r, m - r, 2 * r, 2 * r);
      if (gn === 'veines') {             // les veines brunes de la matrice
        for (i = 0; i < 7; i++) {
          x.beginPath(); px = m + (g() - 0.5) * 2 * r; py = m + (g() - 0.5) * 2 * r; x.moveTo(px, py);
          for (j = 0; j < 7; j++) { px += (g() - 0.5) * r * 0.6; py += (g() - 0.5) * r * 0.6; x.lineTo(px, py); }
          x.strokeStyle = 'rgba(62,42,26,' + (0.35 + g() * 0.4).toFixed(2) + ')'; x.lineWidth = lw * (0.5 + g()); x.stroke();
        }
      } else if (gn === 'pyrite') {      // paillettes de pyrite et voiles de calcite
        for (i = 0; i < 3; i++) { x.fillStyle = rad(x, m + (g() - 0.5) * r, m + (g() - 0.5) * r, 0, r * 0.4, [[0, 'rgba(220,230,255,.2)'], [1, 'rgba(220,230,255,0)']]); x.fillRect(m - r, m - r, 2 * r, 2 * r); }
        for (i = 0; i < 18 + d * 0.6; i++) { var s = Math.max(0.7, d * (0.012 + g() * 0.022)); x.fillStyle = g() < 0.7 ? 'rgba(242,204,108,.95)' : 'rgba(255,242,196,.95)'; x.fillRect(m + (g() - 0.5) * 1.8 * r, m + (g() - 0.5) * 1.8 * r, s, s); }
      } else if (gn === 'pores') {       // stries claires et petits pores
        for (i = 0; i < 8; i++) {
          var yy = m - r + (i + g()) * 2 * r / 8; x.beginPath(); x.moveTo(m - r, yy);
          x.bezierCurveTo(m - r * 0.3, yy + (g() - 0.5) * r * 0.3, m + r * 0.3, yy + (g() - 0.5) * r * 0.3, m + r, yy + (g() - 0.5) * r * 0.2);
          x.strokeStyle = rgba(cs[2], 0.2); x.lineWidth = lw * 1.6; x.stroke();
        }
        for (i = 0; i < 14; i++) { x.fillStyle = rgba(mix(c, NOIR, 0.6), 0.26); x.beginPath(); x.arc(m + (g() - 0.5) * 1.7 * r, m + (g() - 0.5) * 1.7 * r, Math.max(0.4, d * 0.013), 0, TAU); x.fill(); }
      } else if (gn === 'chevrons') {    // zones de couleur en chevrons
        for (i = 0; i < 4; i++) { var rr = r * (0.3 + i * 0.24); x.beginPath(); x.moveTo(m - rr, m + rr * 0.6); x.lineTo(m, m - rr * 0.45); x.lineTo(m + rr, m + rr * 0.6); x.strokeStyle = rgba(mix(c, NOIR, 0.6), 0.24); x.lineWidth = lw * 2.2; x.stroke(); }
      } else if (gn === 'soie') {        // œil-de-tigre : fibres fines et une bande de lumière soyeuse
        x.save(); x.translate(m, m); x.rotate(0.5 + g() * 0.6);
        for (i = 0; i < 26; i++) {
          var y1 = -r + (i + g()) * 2 * r / 26; x.beginPath(); x.moveTo(-r, y1);
          x.bezierCurveTo(-r * 0.3, y1 + (g() - 0.5) * r * 0.25, r * 0.3, y1 + (g() - 0.5) * r * 0.25, r, y1);
          x.strokeStyle = g() < 0.5 ? rgba(cs[0], 0.4) : rgba(cs[2], 0.3); x.lineWidth = lw * (0.6 + g()); x.stroke();
        }
        var bd = x.createLinearGradient(0, -r * 0.55, 0, r * 0.35); bd.addColorStop(0, 'rgba(255,240,200,0)'); bd.addColorStop(0.5, 'rgba(255,240,200,.45)'); bd.addColorStop(1, 'rgba(255,240,200,0)');
        x.fillStyle = bd; x.fillRect(-r, -r * 0.55, 2 * r, r * 0.9); x.restore();
      } else if (gn === 'vagues') {      // larimar : un réseau de vagues blanches
        for (i = 0; i < 9; i++) {
          var y0 = m - r + (i + g() * 0.5) * 2 * r / 9; x.beginPath(); x.moveTo(m - r, y0);
          for (j = 1; j <= 6; j++) x.quadraticCurveTo(m - r + (j - 0.5) * r / 3, y0 + (g() - 0.5) * r * 0.35, m - r + j * r / 3, y0 + (g() - 0.5) * r * 0.12);
          x.strokeStyle = 'rgba(255,255,255,' + (0.18 + g() * 0.25).toFixed(2) + ')'; x.lineWidth = lw * (0.8 + g() * 1.6); x.stroke();
        }
      } else if (gn === 'lune') {        // pierre de lune : laiteuse, une lueur bleue qui flotte
        x.fillStyle = rad(x, m + r * 0.12, m - r * 0.22, 0, r * 0.72, [[0, 'rgba(160,200,255,.6)'], [1, 'rgba(160,200,255,0)']]); x.fillRect(m - r, m - r, 2 * r, 2 * r);
      } else {                           // jade, cornaline, citrine, grenat : nuages laiteux
        for (i = 0; i < 6; i++) { var bx = m + (g() - 0.5) * 1.4 * r, by = m + (g() - 0.5) * 1.4 * r, cl = g() < 0.55 ? cs[2] : cs[0]; x.fillStyle = rad(x, bx, by, 0, r * (0.25 + g() * 0.4), [[0, rgba(cl, gn === 'jade' ? 0.3 : 0.22)], [1, rgba(cl, 0)]]); x.fillRect(m - r, m - r, 2 * r, 2 * r); }
      }
      if (gn !== 'veines' && gn !== 'pyrite' && gn !== 'pores' && gn !== 'soie') {   // la lumière qui traverse la pierre et ressort en face
        x.fillStyle = rad(x, m + r * 0.42, m, 0, r * 0.72, [[0, rgba(cs[2], 0.5)], [1, rgba(cs[2], 0)]]); x.fillRect(m - r, m - r, 2 * r, 2 * r);
      }
      x.fillStyle = rad(x, m, m, r * 0.55, r, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,.4)']]); x.fillRect(m - r, m - r, 2 * r, 2 * r);
      x.restore();
      x.fillStyle = rad(x, m - r * 0.42, m - r * 0.1, 0, r * 0.38, [[0, 'rgba(255,255,255,.9)'], [0.35, 'rgba(255,255,255,.42)'], [1, 'rgba(255,255,255,0)']]);
      x.beginPath(); x.arc(m, m, r, 0, TAU); x.fill();
      x.fillStyle = 'rgba(255,255,255,.88)'; x.beginPath(); x.ellipse(m - r * 0.5, m - r * 0.14, r * 0.1, r * 0.17, 0, 0, TAU); x.fill();
      x.lineWidth = Math.max(0.5, r * 0.08); x.strokeStyle = 'rgba(255,255,255,.3)'; x.beginPath(); x.arc(m, m, r * 0.86, -0.7, 0.7); x.stroke();
      return { cv: f.cv, d: d };
    });
  }
  function pose(x, s, cx, cy, r) { var e = r * s.cv.width / s.d; x.drawImage(s.cv, cx - e, cy - e, 2 * e, 2 * e); }
  function poseEn(x, s, cx, cy, r) {     // posé là où l'on est, tourné pour que le reflet regarde le centre
    x.save(); x.translate(cx, cy); x.rotate(Math.atan2(cy, cx)); pose(x, s, 0, 0, r); x.restore();
  }
  function pierre(x, c, cx, cy, rx, ry, o) {   // une pierre polie, sertie d'or (o.serti), entourée de grains d'or (o.grains)
    o = o || {};
    var m = Math.max(rx, ry), e = o.serti ? m * 0.26 + 0.9 * B.k * B.px : 0, i;
    if (e) {
      var ch = new Path2D(); ch.ellipse(cx, cy, rx + e, ry + e, 0, 0, TAU);
      x.save(); x.shadowColor = 'rgba(0,0,0,.55)'; x.shadowBlur = 3 * B.k; x.fillStyle = orRond(x, cx, cy, m + e); x.fill(ch); x.restore();
      x.lineWidth = 0.7 * B.k * B.px; x.strokeStyle = 'rgba(46,28,6,.85)'; x.stroke(ch);
      if (o.grains) {
        var n = Math.max(8, Math.round(TAU * (m + e * 1.7) / (e * 1.05))), sp = sPerle(dpx(e * 0.8), 'or');
        for (i = 0; i < n; i++) { var a = i * TAU / n; pose(x, sp, cx + (rx + e * 1.55) * Math.cos(a), cy + (ry + e * 1.55) * Math.sin(a), e * 0.4); }
      }
    }
    var s = sPierre(c, dpx(2 * m), o.v || 0), k = s.cv.width / s.d;
    x.drawImage(s.cv, cx - rx * k, cy - ry * k, 2 * rx * k, 2 * ry * k);
  }
  function rangPoints(x, r, d, o) {      // un rang de points (ou de perles) tout autour : o.coul(i, angle) donne la couleur
    o = o || {};
    var n = o.n || Math.max(6, Math.round(TAU * r / (d * (o.pas || 1.45)))), base = dpx(d), i;
    for (i = 0; i < n; i++) {
      var a = (i + (o.dec || 0)) * TAU / n, dd = d * (1 + (B.r() - 0.5) * (o.egal ? 0 : 0.14));
      var s = o.perle ? sPerle(base, o.perle === 'or' || (o.perle === 'mele' && i % 4 === 2) ? 'or' : 'nacre') : sPoint(o.coul ? o.coul(i, a) : o.c, base);
      x.save(); x.rotate(a); pose(x, s, r, 0, dd / 2); x.restore();
      if (o.eclat && B.r() < o.eclat) eclat(a, r);
    }
  }
  function pointSur(x, r, d1, c1, d2, c2, d3, c3) {   // des points posés les uns sur les autres, comme le font les peintres de points
    pose(x, sPoint(c1, dpx(d1)), r, 0, d1 / 2);
    if (d2) pose(x, sPoint(c2, dpx(d2)), r - d1 * 0.06, 0, d2 / 2);
    if (d3) pose(x, sPoint(c3, dpx(d3)), r - d1 * 0.1, 0, d3 / 2);
  }
  function goutte(x, rt, rh, R, c, cur) {   // une goutte tirée à l'outil : tête ronde en (rh, 0), la queue file vers rt, courbée de cur
    var L = rh - rt, ch = new Path2D();
    ch.moveTo(rt, cur * L);
    ch.bezierCurveTo(rt + L * 0.45, cur * L * 0.45 - R * 0.25, rh - R * 1.3, -R * 1.02, rh, -R);
    ch.arc(rh, 0, R, -Math.PI / 2, Math.PI / 2);
    ch.bezierCurveTo(rh - R * 1.3, R * 1.02, rt + L * 0.45, cur * L * 0.45 + R * 0.12, rt, cur * L);
    ch.closePath();
    x.save(); x.shadowColor = 'rgba(0,0,0,.55)'; x.shadowBlur = Math.max(1, R * B.u * 0.55);
    x.fillStyle = lin(x, rt, rh + R, [[0, rgba(mix(c, NOIR, 0.3), 1)], [0.72, rgba(c, 1)], [1, rgba(mix(c, BLANC, 0.12), 1)]]); x.fill(ch); x.restore();
    x.save(); x.clip(ch);
    x.fillStyle = rad(x, rh - R * 0.42, -R * 0.12, 0, R * 0.55, [[0, 'rgba(255,255,255,.92)'], [0.35, 'rgba(255,255,255,.45)'], [1, 'rgba(255,255,255,0)']]);
    x.fillRect(rh - 2 * R, -2 * R, 4 * R, 4 * R);
    var lg = new Path2D(); lg.moveTo(rt + L * 0.25, cur * L * 0.75 - R * 0.05); lg.quadraticCurveTo(rt + L * 0.62, cur * L * 0.3 - R * 0.32, rh - R * 0.9, -R * 0.42);
    x.lineWidth = Math.max(0.4 * B.px, R * 0.18); x.strokeStyle = 'rgba(255,255,255,.32)'; x.stroke(lg);
    x.restore();
  }

  // ───────────── matières peintes : poudre, or, aquarelle, acrylique ─────────────
  function poudre(x, ch, c, o) {         // une forme remplie de poudre colorée : grain visible, bord un peu dispersé
    o = o || {};
    var sc = B.gr / B.u, regle = o.regle || 'nonzero';
    x.save(); x.imageSmoothingEnabled = false;
    if (o.ombre !== 0) { x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 1.6 * B.k; }
    x.fillStyle = motif(x, tuilePoudre(c), sc); x.fill(ch, regle);
    x.shadowColor = 'rgba(0,0,0,0)';
    x.globalCompositeOperation = 'destination-out'; x.strokeStyle = motif(x, tuileTrous(), sc); x.lineWidth = 1.8 * B.gr * B.px; x.stroke(ch);
    x.globalCompositeOperation = 'source-over'; x.strokeStyle = motif(x, tuileEparse(c), sc); x.lineWidth = 4.5 * B.gr * B.px; x.stroke(ch);
    x.restore();
  }
  function contourPoudre(x, ch, c, w) {  // un fin cerne de poudre claire, comme les traits versés au chak-pur
    x.save(); x.imageSmoothingEnabled = false; x.lineJoin = 'round'; x.strokeStyle = motif(x, tuilePoudre(c), B.gr / B.u); x.lineWidth = w; x.stroke(ch); x.restore();
  }
  function poudreTrait(x, ch, w, pats) {   // un trait de poudre versée : les grains qui débordent, le tas, son arête claire
    x.save(); x.imageSmoothingEnabled = false; x.lineCap = 'round'; x.lineJoin = 'round';
    x.strokeStyle = pats[1]; x.lineWidth = w * 1.9; x.stroke(ch);
    x.shadowColor = 'rgba(0,0,0,.45)'; x.shadowBlur = 1.6 * B.k;
    x.strokeStyle = pats[0]; x.lineWidth = w; x.stroke(ch);
    x.shadowColor = 'rgba(0,0,0,0)'; x.globalAlpha = 0.5; x.strokeStyle = pats[2]; x.lineWidth = w * 0.36; x.stroke(ch);
    x.restore();
  }
  function feuilleOr(x, ch, o) {         // de la feuille d'or posée sur une forme, avec son reflet et un trait sombre
    o = o || {};
    var regle = o.regle || 'nonzero';
    x.save(); x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 3 * B.k;
    x.fillStyle = motif(x, tuileOr(), Math.max(0.7, B.gr * 0.7) / B.u); x.fill(ch, regle); x.restore();
    x.save(); x.clip(ch, regle);
    x.fillStyle = rad(x, 0, 0, o.r0 || 0, o.r1 || 1, [[0, 'rgba(60,36,8,.28)'], [0.45, 'rgba(255,248,220,.26)'], [1, 'rgba(60,36,8,.3)']]);
    x.fill(ch, regle); x.restore();
    x.lineWidth = 0.8 * B.k * B.px; x.strokeStyle = 'rgba(52,32,8,.85)'; x.stroke(ch);
  }
  function fil(x, ch, w) {               // un fil d'or torsadé, posé sur la peinture
    x.save(); x.lineCap = 'round'; x.lineJoin = 'round';
    x.lineWidth = w + 1.4 * B.k * B.px; x.strokeStyle = 'rgba(28,16,4,.7)'; x.stroke(ch);
    x.lineWidth = w; x.strokeStyle = rgba(OR[1], 1); x.stroke(ch);
    x.setLineDash([w * 0.9, w * 0.8]); x.lineWidth = w * 0.6; x.strokeStyle = rgba(OR[2], 1); x.stroke(ch);
    x.setLineDash([w * 0.3, w * 1.4]); x.lineWidth = w * 0.28; x.strokeStyle = 'rgba(255,252,236,.85)'; x.stroke(ch);
    x.restore();
  }
  function aquarelle(x, ch, c1, c2, a, b, w, o) {   // un pétale à l'aquarelle : lavis de deux couleurs, fleurs d'eau, bord foncé, encre
    o = o || {};
    var i;
    x.save();
    x.fillStyle = lin(x, a, b, [[0, rgba(c1, 0.86)], [0.5, rgba(mix(c1, c2, 0.5), 0.8)], [1, rgba(c2, 0.88)]]); x.fill(ch);
    x.clip(ch);
    for (i = 0; i < 3; i++) {
      var bx = a + (b - a) * (0.25 + 0.55 * B.r()), by = (B.r() - 0.5) * w, br = (b - a) * (0.14 + 0.16 * B.r());
      x.fillStyle = rad(x, bx, by, 0, br, [[0, rgba(mix(i ? c2 : c1, BLANC, 0.55), 0.42)], [1, rgba(BLANC, 0)]]); x.fillRect(a - w, -2 * w - b, b + 2 * w, 4 * w + 2 * b);
    }
    x.shadowColor = rgba(mix(c2, NOIR, 0.4), 0.65); x.shadowBlur = 2.6 * B.k;
    x.lineWidth = 1.7 * B.k * B.px; x.strokeStyle = rgba(mix(c1, NOIR, 0.35), 0.5); x.stroke(ch);
    x.shadowColor = 'rgba(0,0,0,0)';
    if (o.lignes) {                      // de fines lignes d'encre en éventail, comme dans les mandalas dessinés à la plume
      x.lineWidth = 0.55 * B.k * B.px; x.strokeStyle = rgba(B.p.encre, 0.5);
      for (i = 1; i < o.lignes; i++) {
        var t = i / o.lignes - 0.5; x.beginPath(); x.moveTo(a + (b - a) * 0.06, t * w * 0.3);
        x.quadraticCurveTo(a + (b - a) * 0.5, t * w * 1.9, a + (b - a) * (0.92 - Math.abs(t) * 0.55), t * w * 2.1); x.stroke();
      }
    }
    x.restore();
    x.lineWidth = 1.05 * B.k * B.px; x.strokeStyle = rgba(B.p.encre, 0.9); x.stroke(ch);
    if (o.blanc) for (i = 0; i < 3; i++) { var bp = a + (b - a) * (0.55 + i * 0.12); x.fillStyle = 'rgba(255,255,255,.85)'; x.beginPath(); x.arc(bp, 0, w * 0.06 * (1 - i * 0.2), 0, TAU); x.fill(); }
  }
  function acrylique(x, ch, c, a, b, w, o) {   // un pétale à l'acrylique : couleur pleine, traces du pinceau, contour
    o = o || {};
    x.save(); x.shadowColor = 'rgba(0,0,0,.42)'; x.shadowBlur = 3 * B.k;
    x.fillStyle = lin(x, a, b, [[0, rgba(mix(c, NOIR, 0.24), 1)], [0.55, rgba(c, 1)], [1, rgba(mix(c, BLANC, 0.2), 1)]]); x.fill(ch); x.restore();
    x.save(); x.clip(ch);
    for (var i = 0, n = o.traces || 0; i < n; i++) {
      var y0 = (B.r() - 0.5) * 2.1 * w, cl = B.r() < 0.5;
      x.beginPath(); x.moveTo(a, y0 * 0.5); x.quadraticCurveTo((a + b) / 2, y0 * 1.05 + (B.r() - 0.5) * w * 0.2, b, y0 * 0.15);
      x.lineWidth = (0.5 + B.r() * 1.7) * B.k * B.px; x.strokeStyle = rgba(cl ? mix(c, BLANC, 0.42) : mix(c, NOIR, 0.36), 0.1 + B.r() * 0.15); x.stroke();
    }
    x.fillStyle = rad(x, a + (b - a) * 0.4, -w * 0.25, 0, (b - a) * 0.5, [[0, 'rgba(255,255,255,.16)'], [1, 'rgba(255,255,255,0)']]); x.fill(ch);
    x.restore();
    if (o.trait !== 'aucun') { x.lineWidth = (o.lw || 1.8) * B.k * B.px; x.strokeStyle = rgba(B.p.encre, 0.95); x.stroke(ch); }
  }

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
  function pArche(r0, rs, r1, ph) {      // arc brisé : deux côtés jusqu'à rs, puis deux arcs de cercle qui se rejoignent en pointe
    var c = new Path2D(), a = [r0 * Math.cos(-ph), r0 * Math.sin(-ph)], bx = rs * Math.cos(ph), hw = rs * Math.sin(ph), e = [r0 * Math.cos(ph), r0 * Math.sin(ph)];
    var h = Math.max(hw * 1.02, r1 - bx), R = (h * h + hw * hw) / (2 * hw), ax = bx + Math.sqrt(Math.max(0, 2 * R * hw - hw * hw));
    c.moveTo(a[0], a[1]); c.lineTo(bx, -hw);
    c.arc(bx, -hw + R, R, -Math.PI / 2, Math.atan2(hw - R, ax - bx));
    c.arc(bx, hw - R, R, Math.atan2(R - hw, ax - bx), Math.PI / 2);
    c.lineTo(e[0], e[1]); c.arc(0, 0, r0, ph, -ph, true); c.closePath(); return c;
  }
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
  function motifR(x, t, sc, an) {        // la texture du crayon, à l'échelle des pixels, tournée de an et décalée au hasard
    var p = x.createPattern(t, 'repeat'), n = t.width * sc;
    if (p && p.setTransform && window.DOMMatrix) { try { p.setTransform(new DOMMatrix().rotate(an * 180 / Math.PI).translate(CR.rt() * n, CR.rt() * n).scale(sc)); } catch (e) {} }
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
    var x = L.c, Z = CR.z, d = CR.P.dens, ang = (o.ang == null ? 0.7 : o.ang) + (CR.rt() - 0.5) * 0.3, regle = o.regle || 'nonzero';
    if (o.cache) masque(L, ch, regle, o.cache === 2);
    x.save(); if (o.clip) x.clip(o.clip); x.clip(ch, regle);
    x.fillStyle = motifR(x, tuileCrayon(o.c, d), Z, ang); x.fill(ch, regle);
    x.globalAlpha = 0.6; x.fillStyle = motifR(x, tuileCrayon(o.c, d), Z * 1.1, ang + 0.5); x.fill(ch, regle); x.globalAlpha = 1;
    if (o.c2) {
      var cx = o.vers === 'pointe' ? o.b : o.a, L0 = Math.max(0.004, Math.abs(o.b - o.a));
      x.fillStyle = motifR(x, tuileCrayon(o.c2, d), Z * 0.96, ang - 1.1);
      [[0.36, 0.6], [0.52, 0.42], [0.7, 0.26]].forEach(function (q) { x.globalAlpha = q[1]; x.beginPath(); x.arc(cx, 0, L0 * q[0], 0, TAU); x.fill(); });
      x.globalAlpha = 1;
    }
    if (o.lw !== 0) {
      var lw = o.lw || 0.016;
      x.strokeStyle = motifR(x, tuileCrayon(fonce(o.c), d), Z, ang + 1.25);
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
      x.save(); x.globalAlpha = 0.5; x.strokeStyle = motifR(x, tuileCrayon(o.c, d), Z, ang); x.lineWidth = 3.4 * CR.px; x.stroke(ch); x.restore();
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

  function construitCrayon(S, graine, p, avecSpirale, unique) {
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
      S: S, n: N, type: type, e: [], spi: null, bras: N, clair: CR.P.clair, lueur: 0, crayon: true,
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
  function papierFond(S, f) {            // la feuille : papier à dessin blanc, crème ou noir, son grain, la lumière, les traits de construction
    var P = PAP[f] || PAP.blanc, cv = toile0(S), x = cv.getContext('2d'), m = S / 2, k = Math.max(0.6, S / 800), u = m * U, gs = Math.max(0.8, S / 1000), j;
    x.save(); x.beginPath(); x.arc(m, m, m, 0, TAU); x.clip();
    var c0 = P.fond, cL = P.clair ? mix(c0, BLANC, 0.4) : mix(c0, BLANC, 0.05), cD = P.clair ? mix(c0, [150, 128, 104], 0.18) : mix(c0, NOIR, 0.4);
    x.fillStyle = rad(x, m * 0.8, m * 0.68, 0, m * 1.45, [[0, rgba(cL, 1)], [0.5, rgba(c0, 1)], [1, rgba(cD, 1)]]); x.fillRect(0, 0, S, S);
    x.globalCompositeOperation = P.clair ? 'multiply' : 'screen';
    x.fillStyle = motif(x, tuileDents(P.clair), gs); x.fillRect(0, 0, S, S);
    x.globalCompositeOperation = 'source-over';
    var rr = alea(77 + hash(f));
    x.lineWidth = 0.9 * k;                   // les traits de construction, au crayon, à peine visibles
    [0.056, 0.165, 0.243, 0.462, 0.497, 0.5, 0.765, 0.79, 0.83, 0.965].forEach(function (q) {
      x.strokeStyle = rgba(P.guide, (P.clair ? 0.1 : 0.11) + rr() * 0.05); x.beginPath(); x.arc(m, m, q * u, 0, TAU); x.stroke();
    });
    for (j = 0; j < 16; j++) {
      var ab = j * TAU / 16 + 0.0001; x.strokeStyle = rgba(P.guide, (P.clair ? 0.08 : 0.09) + rr() * 0.05);
      x.beginPath(); x.moveTo(m + 0.03 * u * Math.cos(ab), m + 0.03 * u * Math.sin(ab)); x.lineTo(m + u * 1.03 * Math.cos(ab), m + u * 1.03 * Math.sin(ab)); x.stroke();
    }
    x.restore();
    x.fillStyle = rad(x, m, m, m * 0.84, m, [[0, 'rgba(0,0,0,0)'], [1, P.clair ? 'rgba(80,60,40,.16)' : 'rgba(0,0,0,.4)']]); x.beginPath(); x.arc(m, m, m, 0, TAU); x.fill();
    return cv;
  }

  // ───────────── les familles : chaque anneau a sa matière, chaque mandala en mêle plusieurs ─────────────
  // ardoise : points de peinture en relief et gouttes tirées sur ardoise noire, perles, fil d'or ; papier : aquarelle et
  // encre, perles, perles d'or ; velours : pierres en cabochon serties d'or, perles, feuille d'or ; sable : poudres des
  // mandalas de sable, palais à quatre portes, fil d'or, une pierre au cœur ; toile : acrylique, points, pierres, perles.
  var TYPES = PAPIERS;
  var FONDS = { ardoise: 'ardoise', papier: 'papier', velours: 'velours', sable: 'planche', toile: 'toile' };
  function typeDe(graine) { return TYPES[Math.floor(alea(graine)() * TYPES.length)]; }
  function construit(S, graine, p, avecSpirale, unique) { return construitCrayon(S, graine, p, avecSpirale, unique); }
  function construitMatieres(S, graine, p, avecSpirale, unique) {
    var r = alea(graine), type = TYPES[Math.floor(r() * TYPES.length)], u = S / 2 * U, k = Math.max(0.6, S / 800);
    var pick = function (a) { return a[Math.floor(r() * a.length)]; }, ent = function (a, b) { return a + (b - a) * r(); };
    B = { p: p, u: u, k: k, px: 1 / u, r: r, gr: Math.max(1, S / 560), eclats: [], ci: 0 };
    var dec = Math.floor(r() * p.teintes.length), s0 = r(), i, j, s, a, x, N;
    var Tn = function (i) { return teinte(p, i + dec); }, Sw = function (f) { return balaie(p, f + s0); };
    function toile(rmax) {
      var cs = Math.ceil(2 * rmax * u + 34 * k), cv = toile0(cs);
      var cx = cv.getContext('2d'); cx.translate(cs / 2, cs / 2); cx.scale(u, u); cx.lineJoin = 'round'; cx.lineCap = 'round';
      return { cv: cv, x: cx };
    }
    var c = [toile(0.27), toile(0.5), toile(0.78), toile(1.02)], v = [0.55, -0.8, 0.62, -0.42];
    function couronne(n) { B.ci = n; return c[n].x; }
    if (type === 'ardoise') {
      N = pick([8, 12, 16]);
      x = couronne(3);
      rangPoints(x, 0.972, 0.026, { coul: function (i, a) { return Sw(a / TAU); } });
      rangPoints(x, 0.938, 0.011, { c: BL, pas: 1.75 });
      for (i = 0; i < 2 * N; i++) {          // les plumes : une rangée de points qui diminuent, entre deux gouttes tirées
        a = (i + 0.5) * TAU / (2 * N); var cc = Sw(a / TAU), c2 = Sw(a / TAU + 0.5);
        x.save(); x.rotate(a);
        for (s = -1; s <= 1; s += 2) { x.save(); x.rotate(s * Math.PI / (2 * N) * 0.5); goutte(x, 0.79, 0.895, 0.0155, c2, -s * 0.2); x.restore(); }
        var rr = 0.8, dd = 0.03;
        for (j = 0; j < 5; j++) { pose(x, sPoint(cc, dpx(dd)), rr, 0, dd / 2); var d2 = dd * 0.78; rr += (dd + d2) / 2 * 1.18; dd = d2; }
        pose(x, sPoint(BL, dpx(0.009)), rr + 0.008, 0, 0.0045);
        x.restore();
      }
      x = couronne(2);
      for (i = 0; i < 2 * N; i++) {          // grandes gouttes par paires, comme des pétales, et des points posés sur des points
        a = i * TAU / (2 * N); x.save(); x.rotate(a);
        var cg = Sw(a / TAU + 0.33);
        for (s = -1; s <= 1; s += 2) { x.save(); x.rotate(s * Math.PI / (2 * N) * 0.44); goutte(x, 0.565, 0.728, 0.022, cg, -s * 0.18); x.restore(); }
        pointSur(x, 0.75, 0.03, Sw(a / TAU + 0.66), 0.016, BL, 0.007, Sw(a / TAU + 0.66));
        x.restore();
      }
      rangPoints(x, 0.536, 0.021, { perle: 'mele', pas: 1.04, eclat: 0.08 });
      fil(x, cercleP(0.778), 0.0062);
      x = couronne(1);
      [[0.305, 0.021], [0.344, 0.025], [0.388, 0.029], [0.436, 0.033]].forEach(function (q, j) {
        rangPoints(x, q[0], q[1], { coul: function (i, a) { return Sw(a / TAU + j * 0.11); }, pas: 1.3 });
      });
      for (i = 0; i < N; i++) { a = (i + 0.5) * TAU / N; x.save(); x.rotate(a); pointSur(x, 0.478, 0.034, BL, 0.02, Tn(i), 0.008, BL); x.restore(); }
      x = couronne(0);
      if (r() < 0.5) { pierre(x, Tn(0), 0, 0, 0.075, 0.075, { serti: true, grains: true, v: 1 }); eclat(0, 0); }
      else { pose(x, sPoint(Tn(0), dpx(0.11)), 0, 0, 0.055); pose(x, sPoint(BL, dpx(0.06)), -0.005, 0, 0.03); pose(x, sPoint(Tn(1), dpx(0.028)), -0.008, 0, 0.014); }
      rangPoints(x, 0.128, 0.03, { n: N, coul: function (i) { return Tn(i); }, egal: true });
      rangPoints(x, 0.178, 0.032, { n: 2 * N, coul: function (i, a) { return Sw(a / TAU + 0.5); } });
      rangPoints(x, 0.227, 0.022, { coul: function (i, a) { return Sw(a / TAU + 0.2); } });
      rangPoints(x, 0.258, 0.01, { c: BL, pas: 1.7 });
    } else if (type === 'papier') {
      N = pick([8, 8, 10, 12]);
      x = couronne(3);
      var wA = largeur(0.74, N, 1.22), wB = largeur(0.66, N, 1.05);
      for (i = 0; i < N; i++) { x.save(); x.rotate((i + 0.5) * TAU / N); aquarelle(x, pLotus(0.5, 0.985, wA, 0.95), Tn(i), Tn(i + 3), 0.5, 0.985, wA, { lignes: 11, blanc: true }); x.restore(); }
      for (i = 0; i < N; i++) {
        x.save(); x.rotate(i * TAU / N);
        aquarelle(x, pLotus(0.46, 0.865, wB, 0.8), Tn(i + 5), Tn(i + 1), 0.46, 0.865, wB, { lignes: 9 });
        aquarelle(x, pLotus(0.5, 0.75, wB * 0.46, 0.8), Tn(i + 2), Tn(i + 6), 0.5, 0.75, wB * 0.46, { lignes: 5 });
        pose(x, sPerle(dpx(0.026)), 0.79, 0, 0.013);
        x.restore();
      }
      x = couronne(2);
      var w2 = largeur(0.46, N, 1.25);
      for (i = 0; i < N; i++) { x.save(); x.rotate((i + 0.5) * TAU / N); aquarelle(x, pRond(0.3, 0.62, w2), Tn(i + 2), Tn(i + 4), 0.3, 0.62, w2, { lignes: 9, blanc: true }); x.restore(); }
      for (i = 0; i < N; i++) { x.save(); x.rotate(i * TAU / N); aquarelle(x, pLotus(0.33, 0.52, w2 * 0.42, 0.8), Tn(i + 7), Tn(i + 3), 0.33, 0.52, w2 * 0.42, { lignes: 4 }); x.restore(); }
      rangPoints(x, 0.312, 0.011, { perle: 'or', pas: 1.5, eclat: 0.05 });
      x = couronne(1);
      var w1 = largeur(0.27, 2 * N, 1.3);
      for (i = 0; i < 2 * N; i++) { x.save(); x.rotate(i * TAU / (2 * N)); aquarelle(x, pLotus(0.14, 0.4, w1, 0.85), Tn(i), Tn(i + 5), 0.14, 0.4, w1, { lignes: 5 }); x.restore(); }
      x = couronne(0);
      var dq = cercleP(0.15);
      x.save(); x.fillStyle = rad(x, 0, 0, 0, 0.15, [[0, rgba(Tn(6), 0.85)], [0.6, rgba(Tn(1), 0.8)], [1, rgba(Tn(3), 0.88)]]); x.fill(dq); x.restore();
      x.lineWidth = 0.55 * k / u; x.strokeStyle = rgba(p.encre, 0.55);
      for (i = 0; i < 36; i++) { a = i * TAU / 36; x.beginPath(); x.moveTo(0.035 * Math.cos(a), 0.035 * Math.sin(a)); x.lineTo(0.145 * Math.cos(a), 0.145 * Math.sin(a)); x.stroke(); }
      x.lineWidth = 1.05 * k / u; x.strokeStyle = rgba(p.encre, 0.9); x.stroke(dq); x.stroke(cercleP(0.06));
      pose(x, sPerle(dpx(0.05), 'or'), 0, 0, 0.025); eclat(0, 0);
    } else if (type === 'velours') {
      N = pick([8, 12, 12]);
      x = couronne(3);
      feuilleOr(x, anneauP(0.902, 0.944), { r0: 0.902, r1: 0.944 });
      var nS = N * 3;
      for (i = 0; i < nS; i++) {
        a = i * TAU / nS; x.save(); x.rotate(a); pierre(x, Tn(i), 0.973, 0, 0.0145, 0.02, { serti: true, v: i % 3 }); x.restore();
        x.save(); x.rotate(a + Math.PI / nS); pose(x, sPerle(dpx(0.016), 'or'), 0.973, 0, 0.008); x.restore();
        if (r() < 0.25) eclat(a, 0.973);
      }
      var nA = 2 * N;
      for (i = 0; i < nA; i++) {
        a = (i + 0.5) * TAU / nA; x.save(); x.rotate(a);
        feuilleOr(x, pArche(0.79, 0.83, 0.9, Math.PI / nA * 0.86), { r0: 0.79, r1: 0.9 });
        x.save(); x.fillStyle = rgba(mix(p.fond[0], p.fond[1], 0.45), 1); x.fill(pArche(0.8, 0.832, 0.884, Math.PI / nA * 0.6)); x.restore();
        pierre(x, Tn(i + 2), 0.84, 0, 0.022, 0.016, { serti: true, v: (i + 1) % 3 });
        pose(x, sPerle(dpx(0.016)), 0.905, 0, 0.008);
        x.restore(); if (r() < 0.3) eclat(a, 0.846);
      }
      rangPoints(x, 0.776, 0.015, { perle: 'nacre', pas: 1.04, eclat: 0.05 });
      fil(x, cercleP(0.763), 0.005);
      x = couronne(2);
      var wM = largeur(0.645, N, 0.5);
      for (i = 0; i < N; i++) {              // de grandes pierres en navette, serties de feuille d'or, comme des pétales
        x.save(); x.rotate(i * TAU / N);
        feuilleOr(x, pLotus(0.525, 0.768, wM * 1.36, 0.85), { r0: 0.525, r1: 0.768 });
        x.save(); x.clip(pLotus(0.545, 0.748, wM, 0.85));
        var sm = sPierre(Tn(i + 1), dpx(0.2), i % 3), km = sm.cv.width / sm.d;
        x.drawImage(sm.cv, 0.6465 - 0.1 * km, -wM * 1.05 * km, 0.2 * km, 2 * wM * 1.05 * km);
        x.restore(); x.restore();
        x.save(); x.rotate((i + 0.5) * TAU / N);
        pierre(x, Tn(i + 4), 0.71, 0, 0.021, 0.021, { serti: true, v: i % 3 });
        pose(x, sPerle(dpx(0.024)), 0.6, 0, 0.012);
        x.restore(); if (r() < 0.5) eclat(i * TAU / N, 0.65);
      }
      rangPoints(x, 0.512, 0.0135, { perle: 'or', pas: 1.12, eclat: 0.05 });
      x = couronne(1);
      feuilleOr(x, anneauP(0.33, 0.44), { r0: 0.33, r1: 0.44 });
      var nR = 2 * N;
      for (i = 0; i < nR; i++) { a = i * TAU / nR; x.save(); x.rotate(a); pierre(x, Tn(i % 2 ? 3 : 0), 0.385, 0, 0.03, 0.03, { serti: true, grains: true, v: i % 3 }); x.restore(); if (r() < 0.3) eclat(a, 0.385); }
      rangPoints(x, 0.318, 0.016, { perle: 'nacre', pas: 1.04 });
      rangPoints(x, 0.453, 0.017, { perle: 'nacre', pas: 1.04 });
      x = couronne(0);
      pierre(x, Tn(5), 0, 0, 0.085, 0.085, { serti: true, grains: true, v: 2 }); eclat(0, 0);
      for (i = 0; i < 8; i++) { a = i * TAU / 8; x.save(); x.rotate(a); pierre(x, Tn(i % 2 ? 2 : 7), 0.17, 0, 0.019, 0.019, { serti: true, v: i % 3 }); x.restore(); }
      rangPoints(x, 0.216, 0.016, { perle: 'nacre', pas: 1.04, eclat: 0.06 });
      rangPoints(x, 0.248, 0.011, { perle: 'or', pas: 1.2 });
    } else if (type === 'sable') {
      N = pick([8, 16]);
      var cerne = BL, wc = 0.0055, ch2;
      x = couronne(3);
      for (j = 0; j < 5; j++) poudre(x, anneauP(0.9 + j * 0.02, 0.922 + j * 0.02), Tn(j * 2), { ombre: 0 });   // l'anneau de feu
      poudre(x, anneauP(0.846, 0.902), mix(Tn(4), NOIR, 0.55), { ombre: 0 });
      contourPoudre(x, cercleP(0.9), cerne, wc * 0.6); contourPoudre(x, cercleP(0.847), cerne, wc * 0.6);
      var nV = N * 3;
      for (i = 0; i < nV; i++) {             // la clôture de vajras, en fil d'or
        x.save(); x.rotate((i + 0.5) * TAU / nV);
        var vz = new Path2D(), L2 = Math.min(TAU * 0.874 / nV * 0.4, 0.036);
        vz.moveTo(0.874, -L2); vz.lineTo(0.874, L2); vz.moveTo(0.86, -L2 * 0.8); vz.quadraticCurveTo(0.874, -L2 * 0.2, 0.888, -L2 * 0.8); vz.moveTo(0.86, L2 * 0.8); vz.quadraticCurveTo(0.874, L2 * 0.2, 0.888, L2 * 0.8);
        fil(x, vz, 0.0038); pose(x, sPerle(dpx(0.011), 'or'), 0.874, 0, 0.0055);
        x.restore();
      }
      poudre(x, anneauP(0.73, 0.848), mix(Tn(8), BLANC, 0.25), { ombre: 0 });
      var nL = N * 4, wL = largeur(0.79, nL, 0.8);
      for (i = 0; i < nL; i++) {             // le cercle de lotus : pétales de deux couleurs, cernés de poudre claire
        x.save(); x.rotate(i * TAU / nL);
        ch2 = pLotus(0.735, 0.85, wL, 0.85); poudre(x, ch2, Tn(i % 2 ? 1 : 6));
        poudre(x, pLotus(0.745, 0.815, wL * 0.5, 0.85), Tn(i % 2 ? 6 : 1), { ombre: 0 }); contourPoudre(x, ch2, cerne, wc * 0.5);
        x.restore();
      }
      x = couronne(2);
      poudre(x, cercleP(0.742), mix(Tn(3), NOIR, 0.5), { ombre: 0 });
      contourPoudre(x, cercleP(0.742), cerne, wc * 0.7);
      var aP = 0.39, hP = 0.075, q, e0, e1;
      for (q = 0; q < 4; q++) { x.save(); x.rotate(q * TAU / 4); ch2 = pPoly([[0, 0], [aP, -aP], [aP, aP]]); poudre(x, ch2, Tn(q * 2 + 1), { ombre: 0 }); contourPoudre(x, ch2, cerne, wc * 0.5); x.restore(); }   // les quatre quartiers du palais
      for (j = 0; j < 5; j++) { e0 = aP + hP * j / 5; e1 = aP + hP * (j + 1) / 5; poudre(x, carreP(e0, e1 + 0.001), Tn(j * 2 + 3), { regle: 'evenodd', ombre: 0 }); }   // ses murs de cinq couleurs
      fil(x, rectP(-aP, -aP, aP, aP), 0.0045); fil(x, rectP(-aP - hP, -aP - hP, aP + hP, aP + hP), 0.0045);
      for (q = 0; q < 4; q++) {              // les quatre portes en T
        x.save(); x.rotate(q * TAU / 4);
        var A2 = aP + hP, gw = 0.06;
        ch2 = rectP(aP - 0.004, -gw, A2 + 0.045, gw); poudre(x, ch2, Tn(q * 2 + 1)); contourPoudre(x, ch2, cerne, wc * 0.5);
        ch2 = rectP(A2 + 0.045, -gw * 1.7, A2 + 0.085, gw * 1.7); poudre(x, ch2, Tn(q * 2 + 4)); fil(x, ch2, 0.0035);
        pose(x, sPerle(dpx(0.024), 'or'), A2 + 0.11, 0, 0.012);
        x.restore();
      }
      x = couronne(1);
      poudre(x, cercleP(0.345), Tn(7), { ombre: 0 });
      var w8 = largeur(0.25, 8, 1.15);
      for (i = 0; i < 8; i++) { x.save(); x.rotate((i + 0.5) * TAU / 8); ch2 = pLotus(0.12, 0.33, w8, 0.8); poudre(x, ch2, Tn(i % 2 ? 0 : 5)); contourPoudre(x, ch2, cerne, wc * 0.55); x.restore(); }
      for (i = 0; i < 8; i++) { x.save(); x.rotate(i * TAU / 8); ch2 = pLotus(0.12, 0.27, w8 * 0.72, 0.8); poudre(x, ch2, Tn(i % 2 ? 2 : 8)); contourPoudre(x, ch2, cerne, wc * 0.5); x.restore(); }
      fil(x, cercleP(0.348), 0.0045);
      x = couronne(0);
      poudre(x, cercleP(0.118), Tn(4), { ombre: 0 });
      for (i = 0; i < 8; i++) { x.save(); x.rotate(i * TAU / 8); poudre(x, pPoly([[0.03, -0.012], [0.105, 0], [0.03, 0.012]]), BL, { ombre: 0 }); x.restore(); }
      fil(x, cercleP(0.12), 0.004);
      pierre(x, Tn(9), 0, 0, 0.036, 0.036, { serti: true, v: 0 }); eclat(0, 0);
    } else {
      N = pick([10, 12, 16]);
      x = couronne(3);
      var wT = largeur(0.8, N, 0.95), wU = largeur(0.72, N, 0.8);
      for (i = 0; i < N; i++) {              // derrière, de grands pétales pointus ; devant, décalés, d'autres pétales, tous cernés de noir
        x.save(); x.rotate((i + 0.5) * TAU / N);
        acrylique(x, pLotus(0.6, 0.99, wT, 0.9), Tn(i), 0.6, 0.99, wT, { traces: 22, lw: 2 });
        acrylique(x, pLotus(0.66, 0.93, wT * 0.52, 0.9), Tn(i + 3), 0.66, 0.93, wT * 0.52, { traces: 10, lw: 1.4 });
        for (j = 0; j < 4; j++) { var dj = 0.012 - j * 0.0018; pose(x, sPoint(BL, dpx(dj)), 0.71 + j * 0.052, 0, dj / 2); }
        x.restore();
      }
      for (i = 0; i < N; i++) {
        x.save(); x.rotate(i * TAU / N);
        var fp = pLotus(0.56, 0.87, wU, 0.9);
        acrylique(x, fp, Tn(i + 6), 0.56, 0.87, wU, { traces: 18, lw: 2 });
        acrylique(x, pLotus(0.6, 0.8, wU * 0.5, 0.9), Tn(i + 1), 0.6, 0.8, wU * 0.5, { traces: 8, lw: 1.3 });
        for (j = 0; j < 9; j++) { var tj = j / 8, aj = 0.585 + tj * 0.26, yj = wU * 0.82 * Math.sin(Math.PI * Math.min(1, tj * 1.05 + 0.02)) * (1 - tj * 0.35); pose(x, sPoint(BL, dpx(0.008)), aj, yj, 0.004); pose(x, sPoint(BL, dpx(0.008)), aj, -yj, 0.004); }
        pierre(x, Tn(i + 8), 0.655, 0, 0.017, 0.017, { serti: true, v: i % 3 });
        x.restore();
      }
      x = couronne(2);
      acrylique(x, anneauP(0.5, 0.565), Tn(2), 0.5, 0.565, 0.1, { lw: 1.6 });
      rangPoints(x, 0.532, 0.017, { c: [24, 20, 22], pas: 1.5 });
      var wP = largeur(0.42, 2 * N, 1.15);
      for (i = 0; i < 2 * N; i++) {
        x.save(); x.rotate(i * TAU / (2 * N));
        acrylique(x, pLotus(0.31, 0.505, wP, 0.85), Tn(i + 1), 0.31, 0.505, wP, { traces: 12 });
        acrylique(x, pLotus(0.33, 0.46, wP * 0.45, 0.85), Tn(i + 5), 0.33, 0.46, wP * 0.45, { traces: 4, lw: 1.1 });
        pose(x, sPoint(BL, dpx(0.013)), 0.478, 0, 0.0065);
        x.restore();
      }
      x = couronne(1);
      var wS = largeur(0.24, 2 * N, 1.15);
      for (i = 0; i < 2 * N; i++) {
        x.save(); x.rotate((i + 0.5) * TAU / (2 * N));
        acrylique(x, pRond(0.16, 0.32, wS), Tn(i + 6), 0.16, 0.32, wS, { traces: 8, lw: 1.4 });
        pierre(x, Tn(i + 3), 0.262, 0, 0.0145, 0.0145, { serti: true, v: i % 3 });
        x.restore();
      }
      rangPoints(x, 0.165, 0.016, { perle: 'nacre', pas: 1.04, eclat: 0.08 });
      x = couronne(0);
      var wC = largeur(0.1, 8, 1.3);
      for (i = 0; i < 8; i++) { x.save(); x.rotate(i * TAU / 8); acrylique(x, pRond(0.025, 0.15, wC), Tn(i % 2 ? 3 : 7), 0.025, 0.15, wC, { traces: 6, lw: 1.4 }); x.restore(); }
      pose(x, sPerle(dpx(0.052), 'or'), 0, 0, 0.026); eclat(0, 0);
    }
    if (type === 'papier' || type === 'toile') for (i = 0; i < 4; i++) grene(c[i].cv, 0.3, k);
    else if (type !== 'sable') for (i = 0; i < 4; i++) grene(c[i].cv, 0.12, k);
    if (type === 'toile') for (i = 0; i < 4; i++) couvre(c[i].cv, tuileTrame(), 0.16, Math.max(1, S / 700));
    var e = B.eclats.sort(function () { return r() - 0.5; }).slice(0, 26);
    for (i = 0; e.length < 14 && i < 14; i++) e.push({ c: i % 4, a: r() * TAU, r: [ent(0.05, 0.15), ent(0.25, 0.4), ent(0.55, 0.72), ent(0.78, 0.95)][i % 4] });
    e.forEach(function (q) { q.w = ent(0.6, 1.1); q.ph = r() * TAU; q.z = ent(0.7, 1.3); });
    var clair = type === 'papier' || type === 'toile';
    var res = {
      S: S, n: N, type: type, e: e, spi: null, bras: N, clair: clair, lueur: { ardoise: 0.07, papier: 0, velours: 0.12, sable: 0.05, toile: 0 }[type],
      c: c.map(function (t, i) { return { cv: t.cv, v: v[i] }; }), fond: toileDeFond(S, p, FONDS[type], unique)
    };
    if (res.lueur) res.c.forEach(function (q) { q.fl = flou(q.cv); });
    B = null;
    if (avecSpirale) spirale(res, p);
    return res;
  }
  function flou(cv) {           // une copie très floue (réduite puis agrandie) : la lueur d'une couronne, faite une seule fois
    var a = toile0(Math.max(8, Math.round(cv.width / 4))); a.getContext('2d').drawImage(cv, 0, 0, a.width, a.width);
    var b = toile0(Math.max(4, Math.round(cv.width / 12))); b.getContext('2d').drawImage(a, 0, 0, b.width, b.width);
    return b;
  }

  // ───────────── le fond : ardoise, papier d'aquarelle, toile, velours, planche du mandala de sable ─────────────
  var fonds = {}, fondsCles = [];
  function taches(x, S, r, n, cs) { for (var i = 0; i < n; i++) { var px = r() * S, py = r() * S, rr = (0.08 + r() * 0.22) * S, cl = cs[i % cs.length]; x.fillStyle = rad(x, px, py, 0, rr, [[0, cl], [1, 'rgba(0,0,0,0)']]); x.fillRect(0, 0, S, S); } }
  function toileDeFond(S, p, f, unique) {
    var key = S + '|' + f + (f === 'dessin' || f === 'ardoise' || PAP[f] ? '' : '|' + p.cle);
    if (fonds[key]) return fonds[key];
    if (PAP[f]) {
      var cv0 = papierFond(S, f);
      if (!unique) { fonds[key] = cv0; fondsCles.push(key); while (fondsCles.length > 3) delete fonds[fondsCles.shift()]; }
      return cv0;
    }
    var cv = toile0(S), x = cv.getContext('2d'), m = S / 2, r = alea(7 + S + hash(f)), k = Math.max(0.6, S / 800), u = m * U, i, j;
    function rond() { x.save(); x.beginPath(); x.arc(m, m, m, 0, TAU); x.clip(); }
    rond();
    if (f === 'ardoise' || f === 'dessin') {
      x.fillStyle = rad(x, m, m * 0.9, 0, m * 1.06, [[0, '#2c2d33'], [0.65, '#1f2025'], [1, '#141519']]); x.fillRect(0, 0, S, S);
      taches(x, S, r, 34, ['rgba(255,255,255,.035)', 'rgba(0,0,0,.2)', 'rgba(120,130,150,.04)']);
      x.lineWidth = 0.6 * k;
      for (i = 0; i < 46; i++) { var sx = r() * S, sy = r() * S, sa = r() * TAU, sl = (0.03 + r() * 0.12) * S; x.strokeStyle = 'rgba(255,255,255,' + (0.02 + r() * 0.04).toFixed(3) + ')'; x.beginPath(); x.moveTo(sx, sy); x.lineTo(sx + Math.cos(sa) * sl, sy + Math.sin(sa) * sl); x.stroke(); }
      x.restore(); grene(cv, 0.4, k); rond();
      if (f === 'ardoise') {                 // les repères à la craie, tracés avant de poser les points
        x.strokeStyle = 'rgba(236,236,226,.09)'; x.lineWidth = 0.9 * k;
        for (j = 1; j <= 6; j++) { x.beginPath(); for (i = 0; i <= 120; i++) { var aa = i / 120 * TAU, rr = u * j / 6 * (1 + (r() - 0.5) * 0.004); if (i) x.lineTo(m + rr * Math.cos(aa), m + rr * Math.sin(aa)); else x.moveTo(m + rr * Math.cos(aa), m + rr * Math.sin(aa)); } x.stroke(); }
        for (j = 0; j < 16; j++) { var ab = j * TAU / 16; x.beginPath(); x.moveTo(m + 0.06 * u * Math.cos(ab), m + 0.06 * u * Math.sin(ab)); x.lineTo(m + u * 1.02 * Math.cos(ab), m + u * 1.02 * Math.sin(ab)); x.stroke(); }
      }
    } else if (f === 'papier') {
      x.fillStyle = rad(x, m, m * 0.95, 0, m, [[0, '#f8f3e9'], [0.78, '#f0e7d7'], [1, '#e1d4bf']]); x.fillRect(0, 0, S, S);
      taches(x, S, r, 20, ['rgba(200,180,150,.08)', 'rgba(255,255,255,.18)']);
      x.restore(); grene(cv, 0.28, k); rond();
      for (j = 0; j < 5; j++) {              // des éclaboussures de peinture, par petits groupes
        var ga = r() * TAU, gd = m * (0.55 + r() * 0.4), gx = m + Math.cos(ga) * gd, gy = m + Math.sin(ga) * gd, cs = teinte(p, Math.floor(r() * 10));
        for (i = 0; i < 14; i++) { x.fillStyle = rgba(cs, 0.35 + r() * 0.4); x.beginPath(); x.arc(gx + (r() - 0.5) * m * 0.25, gy + (r() - 0.5) * m * 0.25, (0.6 + r() * r() * 3.2) * k, 0, TAU); x.fill(); }
      }
    } else if (f === 'toile') {
      var t1 = mix(teinte(p, 1), [232, 204, 178], 0.8), t2 = mix(teinte(p, 4), [214, 178, 156], 0.82);
      x.fillStyle = rad(x, m, m, 0, m, [[0, rgba(mix(t1, BLANC, 0.15), 1)], [1, rgba(t2, 1)]]); x.fillRect(0, 0, S, S);
      for (i = 0; i < 40; i++) { x.strokeStyle = rgba(r() < 0.5 ? t1 : t2, 0.18); x.lineWidth = (10 + r() * 40) * k; x.beginPath(); var hx = r() * S, hy = r() * S; x.moveTo(hx - 60 * k, hy); x.quadraticCurveTo(hx, hy + (r() - 0.5) * 30 * k, hx + 80 * k, hy + (r() - 0.5) * 20 * k); x.stroke(); }
      x.restore(); couvre(cv, tuileTrame(), 0.22, Math.max(1, S / 700)); grene(cv, 0.2, k); rond();
    } else if (f === 'velours') {
      x.fillStyle = rad(x, m, m * 0.9, 0, m * 1.05, [[0, rgba(mix(p.fond[0], BLANC, 0.06), 1)], [0.6, rgba(mix(p.fond[0], p.fond[1], 0.5), 1)], [1, rgba(p.fond[1], 1)]]); x.fillRect(0, 0, S, S);
      taches(x, S, r, 26, ['rgba(255,255,255,.04)', 'rgba(0,0,0,.22)']);
      x.restore(); grene(cv, 0.45, k); rond();
    } else {                                 // la planche d'un mandala de sable : bleu nuit, poussière de grains colorés
      x.fillStyle = rad(x, m, m, 0, m, [[0, '#24304c'], [1, '#0f1526']]); x.fillRect(0, 0, S, S);
      var gs = Math.max(1, S / 560);
      for (i = 0; i < 2200; i++) { x.fillStyle = rgba(teinte(p, Math.floor(r() * 10)), 0.18 + r() * 0.3); x.fillRect(r() * S, r() * S, gs, gs); }
    }
    x.restore();
    var clair = f === 'papier' || f === 'toile';
    x.fillStyle = rad(x, m, m, m * 0.86, m, [[0, 'rgba(0,0,0,0)'], [1, clair ? 'rgba(60,40,20,.22)' : 'rgba(0,0,0,.35)']]); x.beginPath(); x.arc(m, m, m, 0, TAU); x.fill();
    if (!clair) { x.lineWidth = 1.2 * k; x.strokeStyle = rgba(OR[1], 0.5); x.beginPath(); x.arc(m, m, m * 0.985, 0, TAU); x.stroke(); }
    if (!unique) { fonds[key] = cv; fondsCles.push(key); while (fondsCles.length > 3) delete fonds[fondsCles.shift()]; }
    return cv;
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

  // ───────────── le nuancier : chaque pastille est peinte dans la matière choisie ─────────────
  function echantillon(x, mat, c) {      // x est en unités : la pastille a un rayon d'environ 0,82
    var i;
    if (mat === 'perles') pose(x, sPerle(dpx(1.64), 'teinte', c), 0, 0, 0.82);
    else if (mat === 'pierres') pierre(x, c, 0, 0, 0.64, 0.64, { serti: true });
    else if (mat === 'poudre') {
      var ch = new Path2D();
      for (i = 0; i <= 30; i++) { var a = i * TAU / 30, rr = 0.8 + 0.06 * Math.sin(a * 3 + 1) + 0.035 * Math.sin(a * 7 + 2); if (i) ch.lineTo(rr * Math.cos(a), rr * Math.sin(a)); else ch.moveTo(rr * Math.cos(a), rr * Math.sin(a)); }
      poudre(x, ch, c);
      x.save(); x.fillStyle = rad(x, -0.25, -0.3, 0, 0.7, [[0, 'rgba(255,255,255,.3)'], [1, 'rgba(255,255,255,0)']]); x.fill(ch);
      x.fillStyle = rad(x, 0.25, 0.3, 0, 0.75, [[0, 'rgba(0,0,0,.18)'], [1, 'rgba(0,0,0,0)']]); x.fill(ch); x.restore();
    } else if (mat === 'or') {
      feuilleOr(x, anneauP(0.5, 0.86), { r0: 0.5, r1: 0.86 });
      pose(x, sPoint(c, dpx(1.06)), 0, 0, 0.53);
    } else if (mat === 'pinceau') {       // une touche de pinceau, peinte comme les traits du dessin
      var tp = { p: [], c: 3 }; for (i = 0; i <= 14; i++) { var t = i / 14; tp.p.push([-0.74 + 1.48 * t, 0.3 * Math.sin(Math.PI * t) - 0.1 - 0.12 * t]); }
      x.save(); x.rotate(-Math.PI / 4 - 0.35); peintRuban(x, ruban(tp, 1.1), tp.p, c, 1.1); x.restore();
    } else pose(x, sPoint(c, dpx(1.64)), 0, 0, 0.82);
  }
  function peintPastilles() {
    var mat = reg.mode === 'dessin' ? reg.mat : 'points', B0 = B;
    nuB.forEach(function (b, i) {
      var cv = b.querySelector('canvas'), q = NU[NK.indexOf(b.getAttribute('data-c'))]; if (!cv || !q) return;
      var n = cv.width, x = cv.getContext('2d'), u = n * 0.4;
      x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, n, n); x.translate(n / 2, n / 2); x.rotate(Math.PI / 4); x.scale(u, u);
      B = { p: pal(), u: u, k: n / 72, px: 1 / u, r: alea(11 + i), gr: Math.max(1, n / 52), eclats: [], ci: 0 };
      echantillon(x, mat, q.c);
      x.setTransform(1, 0, 0, 1, 0, 0);
      b.classList.add('md-peint');
    });
    B = B0;
  }

  // ───────────── dessin : chaque trait se répète en symétrie, dans la matière choisie ─────────────
  // points posés un à un (chaque charge de peinture donne 8 points qui diminuent), perles enfilées, pierres serties, poudre
  // versée, fil d'or orné d'émaux, pinceau. La couleur change à chaque trait, parmi les couleurs choisies.
  var traits = [], gardeEfface = null, enCours = null, couche = null, angD = 0, geste = 0;
  var TAILLES = { points: [7, 11, 17], perles: [6, 9.5, 14], pierres: [9, 14, 21], poudre: [5, 9, 16], or: [3, 4.8, 7.4], pinceau: [7, 12, 19] };
  function placements(tr, d0) {          // où se posent les points, les perles, les pierres ou les émaux le long du trait
    var pts = tr.p, L = [0], i, res = [], s = 0, j = 0, seg = 1;
    for (i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    var tot = L[L.length - 1];
    function en(sv) {
      if (pts.length < 2) return pts[0];
      while (seg < L.length - 1 && L[seg] < sv) seg++;
      var a = pts[seg - 1], b = pts[seg], t = Math.max(0, Math.min(1, (sv - L[seg - 1]) / Math.max(1e-9, L[seg] - L[seg - 1])));
      return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    }
    if (tr.mat === 'points') {
      var tc = function (q) { return 1 - 0.58 * ((q % 8) / 7); };
      while (s <= tot + 1e-9 && j < 400) { var q = en(s), dd = d0 * 1.15 * tc(j); res.push({ x: q[0], y: q[1], d: dd, j: j }); s += (dd + d0 * 1.15 * tc(j + 1)) / 2 * 1.3; j++; }
    } else {
      var pas = tr.mat === 'perles' ? d0 * 1.04 : tr.mat === 'or' ? d0 * 10 : d0 * 1.6, d1 = tr.mat === 'or' ? d0 * 2.4 : d0;
      if (tr.mat === 'or') s = Math.min(d0 * 5, tot / 2);
      for (; s <= tot + 1e-9 && j < 400; s += pas, j++) { var q2 = en(s); res.push({ x: q2[0], y: q2[1], d: d1, j: j }); }
    }
    return res;
  }
  function ruban(tr, lw) {              // le trait de pinceau : un ruban qui s'affine aux deux bouts, et les traces des poils
    if (tr.rb && tr.rbw === lw && tr.rbn === tr.p.length) return tr.rb;
    var pts = tr.p, n = pts.length, L = [0], i, j, nx = [], ny = [], w = [], corps = new Path2D(), poils = [];
    for (i = 1; i < n; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    var tot = L[n - 1];
    if (n < 2 || tot < lw * 0.4) corps.arc(pts[0][0], pts[0][1], lw * 0.5, 0, TAU);
    else {
      for (i = 0; i < n; i++) {
        var a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], dl = Math.hypot(dx, dy) || 1;
        nx.push(-dy / dl); ny.push(dx / dl);
        w.push(lw * 0.5 * (0.3 + 0.7 * Math.pow(Math.sin(Math.PI * (0.05 + 0.9 * L[i] / tot)), 0.5)));   // demi-largeur
      }
      var e = n - 1, th = Math.atan2(ny[e], nx[e]), th0 = Math.atan2(ny[0], nx[0]);
      corps.moveTo(pts[0][0] + nx[0] * w[0], pts[0][1] + ny[0] * w[0]);
      for (i = 1; i < n; i++) corps.lineTo(pts[i][0] + nx[i] * w[i], pts[i][1] + ny[i] * w[i]);
      corps.arc(pts[e][0], pts[e][1], w[e], th, th - Math.PI, true);
      for (i = n - 1; i >= 0; i--) corps.lineTo(pts[i][0] - nx[i] * w[i], pts[i][1] - ny[i] * w[i]);
      corps.arc(pts[0][0], pts[0][1], w[0], th0 + Math.PI, th0, true);
      corps.closePath();
      var gq = alea(hash('poils' + (tr.c || 0)));
      for (j = 0; j < 9; j++) {          // neuf poils : des traces claires et sombres, pas toutes aussi longues ; au bout, le pinceau sèche
        var o = (j / 8 - 0.5) * 1.6, sec = j % 3 === 1, i0 = sec ? Math.floor(n * (0.62 + gq() * 0.12)) : Math.floor(gq() * n * 0.12), i1 = n - 1 - Math.floor(gq() * n * 0.1), ch = new Path2D();
        for (i = i0; i <= i1; i++) { var px = pts[i][0] + nx[i] * w[i] * o, py = pts[i][1] + ny[i] * w[i] * o; if (i === i0) ch.moveTo(px, py); else ch.lineTo(px, py); }
        poils.push({ ch: ch, sec: sec, clair: j % 2 === 0, a: sec ? 0.5 : 0.22 + gq() * 0.26, l: sec ? 0.05 + gq() * 0.04 : 0.05 + gq() * 0.08 });
      }
    }
    tr.rbw = lw; tr.rbn = n;
    return (tr.rb = { corps: corps, poils: poils });
  }
  function peintRuban(x, rb, pts, c0, d0) {   // pinceau : le corps de peinture en léger relief, plus chargé au départ, les poils, un bord plus sombre
    var a = pts[0], b = pts[pts.length - 1], q = x.createLinearGradient(a[0], a[1], b[0] + 1e-4, b[1]);
    q.addColorStop(0, rgba(mix(c0, NOIR, 0.08), 1)); q.addColorStop(1, rgba(mix(c0, BLANC, 0.16), 1));
    x.save(); x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 2.4 * B.k; x.fillStyle = q; x.fill(rb.corps); x.restore();
    for (var i = 0; i < rb.poils.length; i++) { var po = rb.poils[i]; x.strokeStyle = po.sec ? 'rgba(31,32,37,' + po.a + ')' : rgba(po.clair ? mix(c0, BLANC, 0.45) : mix(c0, NOIR, 0.35), po.a); x.lineWidth = d0 * po.l; x.stroke(po.ch); }
    x.lineWidth = 0.9 * B.k * B.px; x.strokeStyle = rgba(mix(c0, NOIR, 0.45), 0.5); x.stroke(rb.corps);
  }
  function trace(x, tr, u, k) {          // x est déjà centré ; le trait est en unités du mandala
    var mat = TAILLES[tr.mat] ? tr.mat : 'pinceau', p = tr.pal || pal(), iw = Math.max(0, C.traits.indexOf(tr.w)), d0 = TAILLES[mat][iw] * k / u;
    var c0 = teinte(p, tr.c || 0), i, j, mi, it = null, ch = null, pats = null, spr = [], rb = null, bez = null, grn = null, bout = null;
    var B0 = B; B = { p: p, u: u, k: k, px: 1 / u, r: alea(7), gr: Math.max(1, u / (280 * U)), eclats: [], ci: 0 };
    x.save(); x.scale(u, u); x.lineJoin = 'round'; x.lineCap = 'round';
    if (mat === 'pinceau') rb = ruban(tr, d0);
    else if (mat === 'poudre') { ch = tr.ch || chemin(tr.p); var sc = B.gr / u; pats = [motif(x, tuilePoudre(c0), sc), motif(x, tuileEparse(c0), sc), motif(x, tuilePoudre(mix(c0, BLANC, 0.35)), sc)]; }
    else {
      if (!tr.it || tr.itd !== d0) { tr.it = placements(tr, d0); tr.itd = d0; }
      it = tr.it;
      for (i = 0; i < it.length; i++) {    // le petit objet de chaque place, dessiné une fois
        var q = it[i], n = dpx(mat === 'or' ? q.d * 0.84 : q.d);
        if (mat === 'points') spr.push(sPoint(teinte(p, (tr.c || 0) + Math.floor(q.j / 8)), n));
        else if (mat === 'perles') spr.push(q.j % 5 === 4 ? sPerle(n, 'or') : sPerle(n, 'teinte', c0));
        else if (mat === 'pierres') spr.push(sPierre(teinte(p, (tr.c || 0) + q.j), n, q.j % 3));
        else spr.push(sPoint(teinte(p, (tr.c || 0) + q.j), n));
      }
      if (mat === 'pierres') { bez = sPerle(dpx(d0 * 1.2), 'or'); grn = sPerle(dpx(d0 * 0.34), 'or'); }
      if (mat === 'or') { ch = tr.ch || chemin(tr.p); bez = sPerle(dpx(d0 * 2.9), 'or'); bout = sPerle(dpx(d0 * 2.2), 'or'); }
    }
    for (j = 0; j < tr.s; j++) for (mi = 0; mi < (tr.m ? 2 : 1); mi++) {
      x.save(); x.rotate(j * TAU / tr.s); if (mi) x.scale(1, -1);
      if (rb) peintRuban(x, rb, tr.p, c0, d0);
      else if (pats) poudreTrait(x, ch, d0, pats);
      else {
        if (mat === 'or') {
          fil(x, ch, d0);
          if (tr.p.length > 2) { var a0 = tr.p[0], b0 = tr.p[tr.p.length - 1]; poseEn(x, bout, a0[0], a0[1], d0 * 1.1); poseEn(x, bout, b0[0], b0[1], d0 * 1.1); }
        }
        for (i = 0; i < it.length; i++) {
          var z = it[i];
          if (bez) poseEn(x, bez, z.x, z.y, mat === 'or' ? z.d * 0.6 : z.d * 0.6);
          poseEn(x, spr[i], z.x, z.y, mat === 'or' ? z.d * 0.42 : z.d / 2);
          if (grn && i) { var y = it[i - 1]; poseEn(x, grn, (y.x + z.x) / 2, (y.y + z.y) / 2, z.d * 0.17); }
        }
      }
      x.restore();
    }
    x.restore(); B = B0;
  }
  function refaitCouche() {
    if (!couche) return;
    var x = couche.getContext('2d'), S2 = couche.width;
    x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, S2, S2); x.translate(S2 / 2, S2 / 2);
    traits.forEach(function (tr) { trace(x, tr, S2 / 2 * U, Math.max(0.6, S2 / 800)); });
    x.setTransform(1, 0, 0, 1, 0, 0);
  }
  function composeDessin(x, S, avecReperes, unique) {
    var u = S / 2 * U, k = Math.max(0.6, S / 800);
    x.drawImage(toileDeFond(S, null, 'dessin', unique), 0, 0, S, S);
    x.save(); x.translate(S / 2, S / 2); x.rotate(angD);
    if (avecReperes) {                     // les axes de symétrie, à la craie
      var vide = !traits.length && !enCours;
      x.strokeStyle = 'rgba(240,238,228,' + (vide ? 0.3 : 0.12) + ')'; x.lineWidth = k; x.setLineDash([2 * k, 7 * k]); x.beginPath(); x.arc(0, 0, u, 0, TAU);
      for (var i = 0; i < reg.sym; i++) { var a = i * TAU / reg.sym; x.moveTo(0, 0); x.lineTo(Math.cos(a) * u, Math.sin(a) * u); }
      x.stroke(); x.setLineDash([]);
    }
    if (couche) x.drawImage(couche, -S / 2, -S / 2, S, S);
    if (enCours) trace(x, enCours, u, k);
    x.restore();
  }
  function point(e) {
    var b = el.cv.getBoundingClientRect(), x = ((e.clientX - b.left) / b.width * 2 - 1) / U, y = ((e.clientY - b.top) / b.height * 2 - 1) / U;
    var c = Math.cos(-angD), s = Math.sin(-angD); return [x * c - y * s, x * s + y * c];
  }
  el.cv.addEventListener('pointerdown', function (e) {
    if (reg.mode !== 'dessin' || e.button > 0) return;
    e.preventDefault(); try { el.cv.setPointerCapture(e.pointerId); } catch (er) {}
    enCours = { p: [point(e)], s: reg.sym, m: reg.miroir, w: reg.trait, c: traits.length, mat: reg.mat, pal: pal() }; geste = performance.now() / 1000;
    el.aide.hidden = true; demande();
  });
  el.cv.addEventListener('pointermove', function (e) {
    if (!enCours) return;
    var lst = (e.getCoalescedEvents && e.getCoalescedEvents()) || []; if (!lst.length) lst = [e];
    for (var i = 0; i < lst.length; i++) {
      var q = point(lst[i]), l = enCours.p[enCours.p.length - 1];
      if (Math.abs(q[0] - l[0]) + Math.abs(q[1] - l[1]) > 0.004) { enCours.p.push(q); enCours.ch = null; enCours.it = null; }
    }
    demande();
  });
  function lache() {
    if (!enCours || !couche) { enCours = null; return; }
    var tr = enCours; enCours = null; tr.ch = chemin(tr.p); traits.push(tr); gardeEfface = null;
    var x = couche.getContext('2d'); x.setTransform(1, 0, 0, 1, couche.width / 2, couche.height / 2);
    trace(x, tr, couche.width / 2 * U, Math.max(0.6, couche.width / 800)); x.setTransform(1, 0, 0, 1, 0, 0);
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
  var mand = null, angs = [0, 0, 0, 0], angS = 0, tb = 0, kT = reg.mode === 'transe' ? 1 : 0, raf = 0, last = 0, visible = true, S = 0, ancien = null, fondu0 = 0, tRe = 0, aRefaire = false;
  function image(now) {
    raf = 0;
    var t = now / 1000, dt = last ? Math.min(0.1, t - last) : 0.016;
    if (last && dt < 0.028 && etat !== 'cours' && reg.mode !== 'dessin' && !ancien && !root.classList.contains('md-fs')) { raf = requestAnimationFrame(image); return; }  // ~30 images/s au repos
    last = t;
    var cible = reg.mode === 'transe' ? 1 : 0;
    kT = M.reduit ? cible : kT + (cible - kT) * (1 - Math.exp(-dt / 1.6));
    if (kT > 0.01 && mand && !mand.spi) spirale(mand, pal());
    if (!M.reduit) {
      var vit = reg.vit, v = TAU / 240 * (1 + 1.3 * kT) * vit;
      for (var i = 0; i < 4; i++) angs[i] += mand ? mand.c[i].v * v * dt : 0;
      angS += TAU / 40 * dt * vit;
      tb += dt * Math.sqrt(vit);                // la respiration et les rehauts suivent la vitesse, plus doucement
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
      mand = construit(S, reg.graine, pal(), kT > 0.01 || reg.mode === 'transe'); aRefaire = false;
      if (!couche) couche = document.createElement('canvas');
      couche.width = couche.height = S; refaitCouche(); aria(); dessine(); demande();
    };
    if (premier || !mand) refait(); else { dessine(); tRe = setTimeout(refait, 160); }
  }
  function regenere() { if (!S) return; mand = construit(S, reg.graine, pal(), kT > 0.01 || reg.mode === 'transe'); aRefaire = false; aria(); }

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
  function nomsCouleurs() { return reg.coul.map(function (k) { return String(NU[NK.indexOf(k)].n).toLocaleLowerCase(); }).join(', '); }
  function aria() {
    if (!mand) return;
    el.cv.setAttribute('aria-label', reg.mode === 'dessin' ? M.t('aria_d', { n: reg.sym }) : M.t('aria_m', { n: mand.n, p: nomsCouleurs() }));
  }
  function couleurs() { root.style.setProperty('--md-h', (C.palettes[reg.pal].halo || OR[1]).join(',')); }
  function modeUI() {
    root.setAttribute('data-mode', reg.mode); boutons(); aria(); calmeFs(); peintPastilles();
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
  function ancre() {            // #m=<graine>.<palette>, et les couleurs choisies si elles ne sont pas celles de la palette
    var l = deLaPalette(reg.pal);
    return '#m=' + reg.graine.toString(36) + '.' + reg.pal + (l.join() === reg.coul.join() ? '' : '.' + masque(reg.coul));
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
    clearTimeout(tCoul);
    if (reg.mode === 'dessin') { aRefaire = true; return; }      // le mandala du générateur se refera en quittant le dessin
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
    else if (nom === 'mat') { reg.mat = v; peintPastilles(); }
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
  function nouveau() {
    instantane();
    var a = new Uint32Array(1), t0 = typeDe(reg.graine), essai = 0;
    do {                         // un mandala vraiment différent : une autre famille que celle qu'on regarde
      if (window.crypto && crypto.getRandomValues) crypto.getRandomValues(a); else a[0] = Math.floor(Math.random() * 4294967296);
    } while (typeDe(a[0] >>> 0) === t0 && ++essai < 12);
    reg.graine = a[0] >>> 0; garde(); regenere(); lien(); demande(); M.mesure('nouveau', {});
  }
  function enregistre() {       // une image PNG de 2048 px, créée seulement maintenant, à la demande
    if (reg.mode === 'dessin' && !traits.length) { M.bulle(M.t('rien')); return; }
    var Z = 2048, cv = document.createElement('canvas'); cv.width = cv.height = Z;
    var x = cv.getContext('2d');
    x.fillStyle = '#08070f'; x.fillRect(0, 0, Z, Z);
    if (reg.mode === 'dessin') {
      x.drawImage(toileDeFond(Z, null, 'dessin', true), 0, 0); x.save(); x.translate(Z / 2, Z / 2); x.rotate(angD);
      traits.forEach(function (tr) { trace(x, tr, Z / 2 * U, Z / 800); }); x.restore();
    } else compose(x, Z, tb, construit(Z, reg.graine, pal(), kT > 0.01, true), angs, angS, kT);
    SPR = {}; nSPR = 0;          // les grands objets peints pour l'image ne servent plus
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
    else if (b.classList.contains('md-co')) { nuB.forEach(function (q) { q.tabIndex = q === b ? 0 : -1; }); basculeCouleur(b.getAttribute('data-c')); }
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
  ['mode', 'pal', 'duree', 'son', 'sym', 'trait', 'mat'].forEach(function (n) { coche(n, reg[n]); });
  el.miroir.checked = reg.miroir;
  couleurs(); volUI(); vitUI(); nuUI(false); root.setAttribute('data-mode', reg.mode); etatUI('repos'); boutons(); peintPastilles();
  taille(); demande();
})();
