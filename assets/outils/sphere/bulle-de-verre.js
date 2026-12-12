/* MeditaDream · sphère de respiration « inspirer expirer » (08-12-2026 ; bulle de verre du 11-12-2026). Dépend de commun.js
   (window.MDO). Remplace assets/outils/sphere.js (même comportement, même minutage, mêmes sons) : seul le dessin change.
   Une bulle de verre (canvas 2D) grandit à l'inspiration, se tient pendant la rétention et se vide à l'expiration : verre
   teinté profond, brume lumineuse qui tourne lentement dedans, film irisé, reflets (croissant, fenêtre, éclat), caustique
   au fond, bulles d'air qui montent, halo qui respire, poussières de lumière autour. L'anneau montre tout le cycle (trait :
   inspire et expire ; perles : rétentions ; losange doré au début de chaque temps) et une petite comète y avance.
   États : repos → cours ⇄ pause → fin.
   Minutage : tout se déduit de l'horloge (performance.now), jamais d'un compteur : un onglet ralenti retrouve la bonne
   phase. Une expiration de 3 s ouvre la séance (vider les poumons), puis les cycles s'enchaînent ; une durée en minutes
   est arrondie au cycle entier (on ne s'arrête jamais au milieu d'un souffle).
   Son : consignes de la voix de l'app (inspire, retiens, expire, « puis relâche » après une rétention) ou note douce,
   programmées sur l'horloge audio 2,2 s à l'avance (70 s quand l'onglet est caché : ses minuteries ralentissent),
   annulées à la pause. Fin : un bol chantant, la sphère se pose, puis le bloc de fin et les séances de l'app.
   Mouvement réduit (MDO.reduit) : la sphère garde sa taille ; sa lumière monte et descend, l'anneau avance par paliers
   d'une seconde. Réglages gardés dans ce navigateur (mdo_sphere) ; un lien #46 (ou #478…) règle le rythme.
   Mesure : MDO.mesure('debut' | 'fin' | 'stop', {rythme, minutes}). */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.sp'); if (!root) return;
  var C = M.D.sphere || {}, T = M.D.t || {};
  var $ = function (s) { return root.querySelector(s); };
  var el = {
    scene: $('.sp-scene'), cv: $('.sp-cv'), centre: $('.sp-centre'), mot: $('.sp-mot'), compte: $('.sp-compte'), pe: $('.sp-pe'),
    i1: $('.sp-i1'), i2: $('.sp-i2'), go: $('.sp-go'), stop: $('.sp-stop'), dire: $('.sp-dire'), libre: $('.sp-libre'),
    fin: $('.sp-fin'), finT: $('.sp-fin-t'), s1: $('.sp-s1'), s2: $('.sp-s2'), s3: $('.sp-s3'), encore: $('.sp-encore'),
    fr: $('.sp-f-rythme'), fd: $('.sp-f-duree')
  };
  var g = el.cv.getContext && el.cv.getContext('2d'); if (!g || !C.rythmes) return;
  var PREP = 3, TAU = 6.2832, titre0 = document.title;

  // ───────────── réglages (gardés dans ce navigateur) ─────────────
  var R0 = M.lit('sphere', {}) || {};
  function borne(v, i) { var b = C.bornes[i]; return Math.max(b[0], Math.min(b[1], Math.round(+v || 0))); }
  var reg = {
    rythme: (C.rythmes[R0.rythme] || R0.rythme === 'libre') ? R0.rythme : C.defaut.rythme,
    libre: (R0.libre && R0.libre.length === 4) ? R0.libre.map(borne) : C.libre.slice(),
    duree: C.durees.indexOf(R0.duree) >= 0 ? R0.duree : C.defaut.duree,
    guide: C.guides.indexOf(R0.guide) >= 0 ? R0.guide : C.defaut.guide,
    theme: C.themes[R0.theme] ? R0.theme : C.defaut.theme
  };
  var h0 = (location.hash || '').match(/^#(\d{2,4}|libre)$/);
  if (h0) reg.rythme = h0[1] === 'libre' ? 'libre' : (C.codes[h0[1]] || reg.rythme);
  function garde() { M.garde('sphere', reg); }

  // ───────────── rythme : phases d'un cycle ─────────────
  var phases = [], cycle = 0;
  function secs() { return reg.rythme === 'libre' ? reg.libre : C.rythmes[reg.rythme]; }
  function code() { return secs().filter(function (x) { return x > 0; }).join('-'); }
  function construit() {
    var s = secs(), debut = 0; phases = [];
    C.temps.forEach(function (n, i) { if (s[i] > 0) { phases.push({ n: n, d: s[i], debut: debut }); debut += s[i]; } });
    cycle = debut;
  }
  function doux(f) { f = f < 0 ? 0 : f > 1 ? 1 : f; return 0.5 - 0.5 * Math.cos(Math.PI * f); }
  function position(e) {      // phase où l'on est à e secondes (e < 0 : l'expiration d'ouverture)
    if (e < 0) return { k: -1, n: 'expire', d: PREP, dans: Math.max(0, e + PREP), f: Math.max(0, e + PREP) / PREP };
    var c = Math.floor(e / cycle), w = e - c * cycle, i = 0;
    while (i < phases.length - 1 && w >= phases[i].debut + phases[i].d) i++;
    var p = phases[i], dans = w - p.debut;
    return { k: c * phases.length + i, n: p.n, d: p.d, dans: dans, f: dans / p.d };
  }
  function niveau(p) {        // 0 = poumons vides, 1 = poumons pleins
    var x = doux(p.f);
    if (p.k < 0) return L0 * (1 - x);
    return p.n === 'inspire' ? x : p.n === 'retiens' ? 1 : p.n === 'expire' ? 1 - x : 0;
  }
  function debutK(k) { return k < 0 ? -PREP : Math.floor(k / phases.length) * cycle + phases[k % phases.length].debut; }

  // ───────────── état ─────────────
  var etat = 'repos', t0 = 0, pauseA = 0, total = Infinity, eVis = 0, Ld = 0.5, L0 = 0.5, vu = {}, vuK = null;
  var raf = 0, minut = 0, last = 0, visible = true, W = 0, dpr = 1;
  function ecoule(now) { return ((etat === 'pause' ? pauseA : now) - t0) / 1000; }
  function ecrit(k, n, v) { if (vu[k] !== v) { vu[k] = v; n.textContent = v; } }
  function dire(t) { el.dire.textContent = ''; setTimeout(function () { el.dire.textContent = t; }, 60); }
  function pluriel(n) { return M.lang === 'fr' ? n > 1 : n !== 1; }

  // ───────────── son : consignes et note douce, sur l'horloge audio ─────────────
  var prevus = [], prochain = -1, bolPrevu = false;
  function voixUrl(n) { return M.base + 'voix/' + M.lang + '/' + n + '.mp3'; }
  function consigne(k) {     // la consigne d'une phase (null : rien à dire)
    if (k < 0) return 'expire';
    var i = k % phases.length, n = phases[i].n;
    if (n === 'pause') return null;
    if (n === 'expire' && i > 0 && phases[i - 1].n === 'retiens') return 'relache';
    return n;
  }
  var HZ = { inspire: 523.25, retiens: 659.25, expire: 392, relache: 392 };
  function note(nom, quand) {  // une note de bol, très douce (partiels inharmoniques, extinction lente)
    var c = M.ac(), os = []; if (!c) return { stop: function () {} };
    var f = HZ[nom] || 440, t = Math.max(quand, c.currentTime + 0.005), out = c.createGain();
    out.gain.value = 0.09; out.connect(c.destination);
    [[1, 1, 2.6], [2.76, 0.2, 1.2], [5.4, 0.05, 0.6]].forEach(function (p) {
      var o = c.createOscillator(), a = c.createGain();
      o.type = 'sine'; o.frequency.value = f * p[0];
      a.gain.setValueAtTime(0.0001, t); a.gain.exponentialRampToValueAtTime(p[1], t + 0.03); a.gain.exponentialRampToValueAtTime(0.0001, t + p[2]);
      o.connect(a); a.connect(out); o.start(t); o.stop(t + p[2] + 0.05); os.push(o);
    });
    return { stop: function () { os.forEach(function (o) { try { o.stop(); } catch (e) {} }); } };
  }
  function joue(nom, quand) {
    if (reg.guide === 'voix') prevus.push({ t: quand, p: M.son(voixUrl(nom), { gain: 1, quand: quand }) });
    else if (reg.guide === 'note') prevus.push({ t: quand, n: note(nom, quand) });
  }
  function eteins(x) {   // 12-12 : fondu de 0,3 s au lieu d'un arrêt net (une cloche coupée en plein son claquait)
    try {
      var t = x.gain.context.currentTime, g = x.gain.gain;
      g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0, t + 0.3);
      x.source.stop(t + 0.32);
    } catch (e) { try { x.source.stop(); } catch (e2) {} }
  }
  function annule(tout) {    // retire les sons programmés (tout : aussi celui qui joue)
    var c = M.ac(), m = c ? c.currentTime : 0, garde = [];
    prevus.forEach(function (x) {
      if (!tout && x.t <= m + 0.02) { if (x.t > m - 30) garde.push(x); return; }
      if (x.p) x.p.then(function (s) { if (s && s.source) { eteins(s); } });
      if (x.n) x.n.stop();
    });
    prevus = garde;
  }
  function programme(now) {
    if (etat !== 'cours' || reg.guide === 'aucun') return;
    var c = M.ac(); if (!c) return;
    var e = ecoule(now), avance = document.hidden ? 70 : 2.2, n = 0;
    while (n++ < 400) {
      var t = debutK(prochain);
      if (t >= total - 0.01 || t > e + avance) break;
      var nom = consigne(prochain);
      if (nom && t >= e - 0.25) joue(nom, c.currentTime + Math.max(0, t - e));
      prochain++;
    }
    if (!bolPrevu && isFinite(total) && total - e <= avance) {
      bolPrevu = true;
      prevus.push({ t: c.currentTime + Math.max(0, total - e), p: M.son(M.base + 'gongs/bol.mp3', { gain: 0.5, quand: c.currentTime + Math.max(0, total - e) }) });
    }
  }

  // ───────────── dessin : une bulle de verre ─────────────
  // Trois textures sont préparées une seule fois par thème et par taille : la brume lumineuse du verre (deux voiles),
  // le film irisé du bord et les reflets fixes (croissant de lumière, fenêtre, éclat, reflet bas). À chaque image, on
  // les pose avec une rotation lente, puis la lumière qui respire (halo, caustique, bord), l'anneau et les poussières.
  var parts = [], bulles = [], spr = {}, tex = { cle: '' }, FLOU = null, BLANC = [255, 255, 255], NUIT = [13, 12, 30];
  function hasard(graine) {      // suite pseudo-aléatoire fixe : la même bulle à chaque visite
    var a = graine >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function rgba(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a < 0 ? 0 : a > 1 ? 1 : a).toFixed(3) + ')'; }
  function mix(a, b, f) { return [Math.round(a[0] + (b[0] - a[0]) * f), Math.round(a[1] + (b[1] - a[1]) * f), Math.round(a[2] + (b[2] - a[2]) * f)]; }
  function toile(n) { var c = document.createElement('canvas'); c.width = c.height = n; return c; }
  function flou(x, px) {         // flou du navigateur pendant la préparation seulement (jamais à chaque image)
    if (FLOU === null) FLOU = typeof x.filter === 'string';
    if (FLOU) x.filter = px > 0 ? 'blur(' + px.toFixed(1) + 'px)' : 'none';
    return FLOU;
  }
  function teinte(h) {           // une couleur pastel de l'arc-en-ciel (h en degrés)
    h = ((h % 360) + 360) % 360 / 60;
    var x = 1 - Math.abs(h % 2 - 1), c = h < 1 ? [1, x, 0] : h < 2 ? [x, 1, 0] : h < 3 ? [0, 1, x] : h < 4 ? [0, x, 1] : h < 5 ? [x, 0, 1] : [1, 0, x];
    return [Math.round(140 + 115 * c[0]), Math.round(140 + 115 * c[1]), Math.round(140 + 115 * c[2])];
  }
  function particules() {
    var petit = window.innerWidth < 640, R = hasard(17), n = petit ? 46 : 80, m = petit ? 6 : 11, i;
    parts = [];
    for (i = 0; i < n + m; i++) {
      var b = i >= n;            // b : grand disque flou de premier plan (comme un reflet d'objectif), très pâle
      parts.push({ a: R() * TAU, w: (R() < 0.5 ? -1 : 1) * (0.016 + R() * 0.06) * (b ? 0.5 : 1), d: Math.pow(R(), 0.85),
        s: b ? 5 + R() * 8 : (R() < 0.09 ? 1.8 + R() * 1.3 : 0.55 + R() * 1.1), tw: 0.35 + R() * 1.2, ph: R() * TAU,
        k: 0.35 + R() * 0.8, c: R() < 0.16 ? 2 : (R() < 0.55 ? 0 : 1), b: b, o: 0.55 + R() * 0.45 });
    }
    bulles = [];                 // bulles d'air prises dans le verre : elles montent très lentement
    for (i = 0; i < (petit ? 8 : 13); i++) bulles.push({ x: R() * 1.5 - 0.75, y: R() * 2 - 1, v: 0.016 + R() * 0.03, s: 0.5 + R() * 1.1, ph: R() * TAU, o: 0.4 + R() * 0.6 });
  }
  function sprite(c, genre) {    // point de lumière (0) ou disque flou au bord plus clair (1), dessinés une fois par couleur
    var k = genre + ':' + c; if (spr[k]) return spr[k];
    var cv = toile(64), x = cv.getContext('2d'), q = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    if (genre) {
      q.addColorStop(0, rgba(c, 0.34)); q.addColorStop(0.64, rgba(c, 0.28)); q.addColorStop(0.85, rgba(mix(c, BLANC, 0.35), 0.44));
      q.addColorStop(0.94, rgba(c, 0.12)); q.addColorStop(1, rgba(c, 0));
    } else {
      q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(0.14, rgba(c, 0.95)); q.addColorStop(0.38, rgba(c, 0.26)); q.addColorStop(1, rgba(c, 0));
    }
    x.fillStyle = q; x.fillRect(0, 0, 64, 64);
    return (spr[k] = cv);
  }
  function textures(th, Rmax) {
    var T = Math.max(128, Math.min(1024, Math.ceil(Rmax * 2 / 64) * 64)), cle = reg.theme + ':' + T;
    if (tex.cle === cle) return tex;
    var A = th[0], B = th[1], D = th[2], H = th[3], O = th[4] || [255, 228, 178];
    tex = { cle: cle, n1: nebuleuse(T, 11, [B, H, mix(B, A, 0.4)], O), n2: nebuleuse(T, 23, [H, mix(D, B, 0.6), B], O), iri: irise(T, A, O), verre: verre(T, A, O) };
    return tex;
  }
  function nebuleuse(T, graine, cs, O) {   // brume lumineuse et poussière d'étoiles, plus dense en bas et vers le bord
    var cv = toile(T), x = cv.getContext('2d'), R = hasard(graine), r = T / 2, z = T / 640, i, q;
    x.globalCompositeOperation = 'lighter';
    for (i = 0; i < 32; i++) {   // 12 nappes douces, puis 20 filaments couchés le long du tour (la brume semble tourner)
      var voile = i >= 12, an = R() * TAU, di = (voile ? 0.3 + 0.62 * R() : Math.sqrt(R()) * 0.84) * r, px = r + Math.cos(an) * di, py = r + Math.sin(an) * di * 0.9 + r * 0.08;
      var rr = r * (voile ? 0.2 + R() * 0.3 : 0.18 + R() * 0.3), c = R() < 0.12 ? O : cs[Math.floor(R() * cs.length)];
      var al = (voile ? 0.07 + R() * 0.1 : 0.035 + R() * 0.06) * (0.4 + 0.6 * di / r);
      x.save(); x.translate(px, py); x.rotate(voile ? an + Math.PI / 2 + (R() - 0.5) * 0.6 : R() * TAU); x.scale(1, voile ? 0.1 + R() * 0.16 : 0.35 + R() * 0.55);
      q = x.createRadialGradient(0, 0, 0, 0, 0, rr);
      q.addColorStop(0, rgba(c, al)); q.addColorStop(0.5, rgba(c, al * 0.45)); q.addColorStop(1, rgba(c, 0));
      x.fillStyle = q; x.beginPath(); x.arc(0, 0, rr, 0, TAU); x.fill(); x.restore();
    }
    for (i = 0; i < 46; i++) {
      var a2 = R() * TAU, d2 = Math.sqrt(R()) * r * 0.9;
      x.fillStyle = rgba(R() < 0.25 ? O : BLANC, 0.22 + R() * 0.5);
      x.beginPath(); x.arc(r + Math.cos(a2) * d2, r + Math.sin(a2) * d2, (0.5 + R() * 1.3) * z, 0, TAU); x.fill();
    }
    x.globalCompositeOperation = 'destination-in';     // bord fondu : rien ne sort de la sphère
    q = x.createRadialGradient(r, r, 0, r, r, r);
    q.addColorStop(0, 'rgba(0,0,0,1)'); q.addColorStop(0.8, 'rgba(0,0,0,.9)'); q.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = q; x.fillRect(0, 0, T, T);
    return cv;
  }
  function irise(T, A, O) {      // film irisé très fin près du bord, inégal comme sur une vraie bulle
    var cv = toile(T), x = cv.getContext('2d'), r = T / 2, n = 144, i, q;
    for (i = 0; i < n; i++) {
      x.fillStyle = rgba(mix(teinte(i / n * 720), i % 3 ? A : O, 0.3), 1);
      x.beginPath(); x.moveTo(r, r); x.arc(r, r, r, i / n * TAU - 0.012, (i + 1) / n * TAU + 0.012); x.closePath(); x.fill();
    }
    x.globalCompositeOperation = 'destination-in';
    q = x.createRadialGradient(r, r, r * 0.6, r, r, r);
    q.addColorStop(0, 'rgba(0,0,0,0)'); q.addColorStop(0.6, 'rgba(0,0,0,.3)'); q.addColorStop(0.88, 'rgba(0,0,0,1)'); q.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = q; x.fillRect(0, 0, T, T);
    x.globalCompositeOperation = 'destination-out';
    q = x.createLinearGradient(0, T * 0.15, T, T * 0.85);
    q.addColorStop(0, 'rgba(0,0,0,.2)'); q.addColorStop(0.45, 'rgba(0,0,0,.85)'); q.addColorStop(0.7, 'rgba(0,0,0,.3)'); q.addColorStop(1, 'rgba(0,0,0,.75)');
    x.fillStyle = q; x.fillRect(0, 0, T, T);
    return cv;
  }
  function croissant(x, r1, dx, dy, r2) {   // la zone d'un cercle qui n'est pas dans un autre, un peu décalé
    x.beginPath(); x.moveTo(r1, 0); x.arc(0, 0, r1, 0, TAU); x.moveTo(dx + r2, dy); x.arc(dx, dy, r2, 0, TAU); x.fill('evenodd');
  }
  function verre(T, A, O) {      // reflets fixes du verre (lumière venue d'en haut à gauche)
    var cv = toile(T), x = cv.getContext('2d'), r = T / 2, f = T / 512, q, i, fl;
    x.translate(r, r);
    // 1. le grand croissant de lumière qui suit la courbe du verre
    fl = flou(x, 6 * f);
    for (i = fl ? 0 : 3; i >= 0; i--) {   // sans flou du navigateur : quatre passes de plus en plus larges et pâles
      var e = fl ? 0 : i * 0.016, al = fl ? 0.78 : [0.46, 0.2, 0.11, 0.06][i];
      q = x.createLinearGradient(-r * 0.78, -r * 0.82, r * 0.1, r * 0.12);
      q.addColorStop(0, 'rgba(255,255,255,' + al + ')'); q.addColorStop(0.5, 'rgba(255,255,255,' + (al * 0.4).toFixed(3) + ')'); q.addColorStop(1, 'rgba(255,255,255,0)');
      x.fillStyle = q; croissant(x, r * (0.9 + e), r * (0.075 - e), r * (0.1 - e), r * (0.92 - e));
    }
    // 2. la fenêtre : une tache de lumière douce, couchée le long du croissant
    flou(x, 9 * f);
    x.save(); x.translate(-r * 0.36, -r * 0.43); x.rotate(-0.78); x.scale(1, 0.5);
    q = x.createRadialGradient(0, 0, 0, 0, 0, r * 0.3);
    q.addColorStop(0, 'rgba(255,255,255,.34)'); q.addColorStop(0.55, 'rgba(255,255,255,.14)'); q.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = q; x.beginPath(); x.arc(0, 0, r * 0.3, 0, TAU); x.fill(); x.restore();
    // 3. reflet bas à droite : la lumière qui ressort du verre, teintée
    fl = flou(x, 3 * f);
    for (i = fl ? 0 : 2; i >= 0; i--) {
      var e2 = fl ? 0 : i * 0.012;
      q = x.createLinearGradient(r * 0.9, r * 0.9, 0, 0);
      q.addColorStop(0, rgba(mix(A, BLANC, 0.4), fl ? 0.5 : [0.34, 0.16, 0.08][i])); q.addColorStop(0.6, rgba(A, 0));
      x.fillStyle = q; croissant(x, r * (0.965 + e2), -r * (0.05 + e2), -r * (0.065 + e2), r * (0.97 - e2));
    }
    flou(x, 0);
    // 4. l'éclat : le point le plus brillant, net au centre
    q = x.createRadialGradient(-r * 0.5, -r * 0.53, 0, -r * 0.5, -r * 0.53, r * 0.075);
    q.addColorStop(0, 'rgba(255,255,255,.95)'); q.addColorStop(0.35, 'rgba(255,255,255,.5)'); q.addColorStop(1, 'rgba(255,255,255,0)');
    x.fillStyle = q; x.beginPath(); x.arc(-r * 0.5, -r * 0.53, r * 0.075, 0, TAU); x.fill();
    return cv;
  }
  function tourne(img, cx, cy, R, a) { g.save(); g.translate(cx, cy); g.rotate(a); g.drawImage(img, -R, -R, 2 * R, 2 * R); g.restore(); }
  function taille() {
    var w = el.scene.clientWidth; if (!w) return;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    var px = Math.round(w * dpr);
    if (el.cv.width !== px) { el.cv.width = px; el.cv.height = px; }
    W = px; dessine(performance.now() / 1000);
  }
  function losange(x, y, a, O) { // repère doré au début de chaque temps du cycle
    var z = 2.5 * dpr;
    g.save(); g.translate(x, y); g.rotate(a);
    g.fillStyle = rgba(O, 0.75); g.beginPath(); g.moveTo(0, -z); g.lineTo(z * 0.75, 0); g.lineTo(0, z); g.lineTo(-z * 0.75, 0); g.closePath(); g.fill();
    g.restore();
  }
  function anneau(cx, cy, r, A, B, O) {
    var i, k, gap = phases.length > 1 ? 0.05 : 0;
    g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
    g.lineWidth = 1 * dpr; g.strokeStyle = rgba(A, 0.06); g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke();
    for (i = 0; i < phases.length; i++) {
      var p = phases[i], tenu = p.n === 'retiens' || p.n === 'pause', c = p.n === 'inspire' ? A : B;
      var a0 = -Math.PI / 2 + TAU * p.debut / cycle + gap, a1 = -Math.PI / 2 + TAU * (p.debut + p.d) / cycle - gap;
      if (tenu) {                // rétention : une rangée de perles de lumière
        var nb = Math.max(2, Math.round((a1 - a0) * r / (7.5 * dpr)));
        g.fillStyle = rgba(B, 0.55);
        for (k = 0; k <= nb; k++) { var aa = a0 + (a1 - a0) * k / nb; g.beginPath(); g.arc(cx + Math.cos(aa) * r, cy + Math.sin(aa) * r, 1.25 * dpr, 0, TAU); g.fill(); }
      } else {
        g.lineWidth = 5 * dpr; g.strokeStyle = rgba(c, 0.05); g.beginPath(); g.arc(cx, cy, r, a0, Math.max(a0 + 0.02, a1)); g.stroke();
        g.lineWidth = 1.6 * dpr; g.strokeStyle = rgba(c, p.n === 'inspire' ? 0.42 : 0.28); g.beginPath(); g.arc(cx, cy, r, a0, Math.max(a0 + 0.02, a1)); g.stroke();
      }
      if (phases.length > 1) losange(cx + Math.cos(a0 - gap) * r, cy + Math.sin(a0 - gap) * r, a0 - gap, O);
    }
    if (etat !== 'cours' && etat !== 'pause') { g.globalCompositeOperation = 'source-over'; return; }
    var w = eVis < 0 ? 0 : eVis - Math.floor(eVis / cycle) * cycle;
    if (M.reduit) w = Math.floor(w);
    var ang = -Math.PI / 2 + TAU * w / cycle, x = cx + Math.cos(ang) * r, y = cy + Math.sin(ang) * r;
    if (w > 0.05) {              // le chemin parcouru, puis une traîne plus claire près de la tête
      g.lineWidth = 6 * dpr; g.strokeStyle = rgba(A, 0.07); g.beginPath(); g.arc(cx, cy, r, -Math.PI / 2, ang); g.stroke();
      g.lineWidth = 1.8 * dpr; g.strokeStyle = rgba(A, 0.5); g.beginPath(); g.arc(cx, cy, r, -Math.PI / 2, ang); g.stroke();
      var tr = Math.min(0.55, ang + Math.PI / 2), cl = mix(A, BLANC, 0.5);
      for (k = 0; k < 8; k++) {
        g.lineWidth = (2.8 - k * 0.22) * dpr; g.strokeStyle = rgba(cl, 0.34 * (1 - k / 8));
        g.beginPath(); g.arc(cx, cy, r, ang - tr * (k + 1) / 8, ang - tr * k / 8); g.stroke();
      }
    }
    var z = 16 * dpr; g.drawImage(sprite(A, 0), x - z, y - z, 2 * z, 2 * z);
    z = 6.5 * dpr; g.drawImage(sprite(O, 0), x - z, y - z, 2 * z, 2 * z);
    g.globalCompositeOperation = 'source-over';
  }
  function onde(cx, cy, R, Rout, A, H) {   // une onde à chaque souffle : elle s'éloigne à l'expiration, revient à l'inspiration
    if ((etat !== 'cours' && etat !== 'pause') || M.reduit) return;
    var p = position(eVis); if (p.n !== 'inspire' && p.n !== 'expire') return;
    var f = (eVis - debutK(p.k)) / Math.min(2.8, p.d); if (f < 0 || f >= 1) return;
    var r = p.n === 'expire' ? R + (Rout - R) * Math.pow(f, 0.7) : Rout - (Rout - R * 1.06) * doux(f);
    var a = p.n === 'expire' ? 0.42 * (1 - f) * (1 - f) : 0.3 * Math.sin(Math.PI * f), c = p.n === 'expire' ? H : A;
    g.globalCompositeOperation = 'lighter';
    g.lineWidth = (5 + 9 * (1 - f)) * dpr; g.strokeStyle = rgba(c, a * 0.16); g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke();
    g.lineWidth = (0.8 + 1.4 * (1 - f)) * dpr; g.strokeStyle = rgba(c, a); g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke();
    g.globalCompositeOperation = 'source-over';
  }
  function poussiere(cx, cy, Rmin, Rmax, Rout, L, lum, tt, calme, A, H, O, devant) {
    // serrées contre la sphère poumons pleins, dispersées poumons vides ; elles tournent lentement et scintillent
    var Lp = calme ? 0.66 : L, i, p;
    g.globalCompositeOperation = 'lighter';
    for (i = 0; i < parts.length; i++) {
      p = parts[i]; if (p.b !== devant) continue;
      var a = p.a + p.w * tt + (calme ? 0 : p.k * L * 0.9);
      var r0 = Rmin + 10 * dpr + p.d * (Rout - Rmin - 10 * dpr), r1 = Rmax + 5 * dpr + p.d * (Rout - Rmax - 5 * dpr) * 0.42;
      var r = r0 + (r1 - r0) * Lp + (calme ? 0 : Math.sin(tt * p.tw + p.ph) * 2.5 * dpr);
      var vif = calme ? 0.75 : 0.6 + 0.4 * Math.sin(tt * p.tw * 1.6 + p.ph), al, z, sp;
      if (p.b) { al = p.o * (0.13 + 0.09 * lum) * (0.7 + 0.3 * vif) * (1 - 0.45 * p.d); z = p.s * dpr * (1 + 0.25 * Lp); sp = sprite(p.c === 2 ? O : p.c ? H : A, 1); }
      else { al = (0.22 + 0.6 * (1 - p.d)) * vif * (0.5 + 0.5 * lum) * (p.s > 1.8 ? 0.4 : 1) * p.o; z = p.s * dpr * (p.s > 1.8 ? 2.5 : 3.3 + 1.4 * Lp); sp = sprite(p.c === 2 ? O : p.c ? H : A, 0); }
      g.globalAlpha = al < 0 ? 0 : al > 1 ? 1 : al;
      g.drawImage(sp, cx + Math.cos(a) * r - z, cy + Math.sin(a) * r - z, 2 * z, 2 * z);
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  }
  function eclat(x, y, R, tt, O, lum) {   // une petite étoile très douce sur l'éclat, qui respire à peine
    var v = 0.8 + 0.2 * Math.sin(tt * 0.8), z = R * 0.13 * v, q, k;
    g.save(); g.translate(x, y); g.globalCompositeOperation = 'lighter';
    q = g.createRadialGradient(0, 0, 0, 0, 0, R * 0.12);
    q.addColorStop(0, rgba(BLANC, 0.5 + 0.3 * lum)); q.addColorStop(0.3, rgba(O, 0.3)); q.addColorStop(1, rgba(O, 0));
    g.fillStyle = q; g.beginPath(); g.arc(0, 0, R * 0.12, 0, TAU); g.fill();
    g.rotate(-0.4);
    for (k = 0; k < 2; k++) {
      if (k) g.rotate(Math.PI / 2);
      q = g.createLinearGradient(-z, 0, z, 0);
      q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(0.5, 'rgba(255,255,255,' + (0.3 * v).toFixed(3) + ')'); q.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = q; g.fillRect(-z, -0.55 * dpr, 2 * z, 1.1 * dpr);
    }
    g.restore();
  }
  function dessine(t) {
    if (!W) return;
    var th = C.themes[reg.theme], A = th[0], B = th[1], D = th[2], H = th[3], O = th[4] || [255, 228, 178];
    var s = W, cx = s / 2, cy = s / 2, Rmax = s * 0.33, Rmin = Rmax * 0.5, Rout = s * 0.49;
    var calme = M.reduit, L = Ld, tl = calme ? 0.66 : L, lum = calme ? 0.3 + 0.7 * L : 0.55 + 0.45 * L;
    var R = Rmin + (Rmax - Rmin) * tl, tt = calme ? 0 : t, X = textures(th, Rmax), q, i;
    if (reg.theme === 'nuit') lum *= 0.88;
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, s, s);
    // halo lointain : la lumière respire autour de la bulle
    q = g.createRadialGradient(cx, cy, R * 0.5, cx, cy, Math.min(Rout, R * 2.5));
    q.addColorStop(0, rgba(H, 0.34 * lum)); q.addColorStop(0.3, rgba(H, 0.15 * lum)); q.addColorStop(0.62, rgba(mix(H, D, 0.4), 0.05 * lum)); q.addColorStop(1, rgba(H, 0));
    g.fillStyle = q; g.fillRect(0, 0, s, s);
    poussiere(cx, cy, Rmin, Rmax, Rout, L, lum, tt, calme, A, H, O, false);
    anneau(cx, cy, s * 0.435, A, B, O);
    onde(cx, cy, R, Rout, A, H);
    // lueur proche (la bulle éclaire l'air autour d'elle)
    g.globalCompositeOperation = 'lighter';
    q = g.createRadialGradient(cx, cy, R * 0.9, cx, cy, R * 1.5);
    q.addColorStop(0, rgba(H, 0.3 * lum)); q.addColorStop(0.35, rgba(H, 0.1 * lum)); q.addColorStop(1, rgba(H, 0));
    g.fillStyle = q; g.beginPath(); g.arc(cx, cy, R * 1.5, 0, TAU); g.fill();
    g.globalCompositeOperation = 'source-over';
    // corps : un verre teinté profond, plus clair vers le bord (le texte reste lisible au centre)
    q = g.createRadialGradient(cx - R * 0.12, cy - R * 0.18, R * 0.05, cx, cy, R);
    q.addColorStop(0, rgba(mix(D, NUIT, 0.36), 0.84)); q.addColorStop(0.6, rgba(mix(D, NUIT, 0.22), 0.88)); q.addColorStop(0.86, rgba(mix(D, B, 0.22), 0.9));
    q.addColorStop(0.955, rgba(mix(D, B, 0.55), 0.93)); q.addColorStop(1, rgba(B, 0.96));
    g.fillStyle = q; g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill();
    // le haut du verre plus sombre, le bas plus clair : l'image du ciel s'y retourne
    q = g.createLinearGradient(cx, cy - R, cx, cy + R);
    q.addColorStop(0, rgba(mix(D, NUIT, 0.6), 0.45)); q.addColorStop(0.45, rgba(D, 0.06)); q.addColorStop(1, rgba(D, 0));
    g.fillStyle = q; g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill();
    // dans le verre : deux voiles de brume qui tournent en sens contraire, la lumière tombée au fond, des bulles d'air
    g.save(); g.beginPath(); g.arc(cx, cy, R * 0.995, 0, TAU); g.clip();
    g.globalCompositeOperation = 'lighter';
    g.globalAlpha = 0.3 + 0.4 * lum; tourne(X.n1, cx, cy, R, tt * 0.045);
    g.globalAlpha = 0.2 + 0.3 * lum; tourne(X.n2, cx, cy, R * 1.04, 1.7 - tt * 0.03);
    g.globalAlpha = 1;
    g.save(); g.translate(cx + R * 0.3, cy + R * 0.52); g.rotate(-0.52); g.scale(1.7, 0.85);
    q = g.createRadialGradient(0, 0, 0, 0, 0, R * 0.42);
    q.addColorStop(0, rgba(mix(A, O, 0.15 + 0.3 * L), 0.08 + 0.3 * lum)); q.addColorStop(0.45, rgba(B, 0.12 * lum + 0.03)); q.addColorStop(1, rgba(B, 0));
    g.fillStyle = q; g.beginPath(); g.arc(0, 0, R * 0.42, 0, TAU); g.fill(); g.restore();
    var sb = sprite(mix(A, BLANC, 0.5), 0);
    for (i = 0; i < bulles.length; i++) {
      var b = bulles[i], y = ((b.y - tt * b.v + 1) % 2 + 2) % 2 - 1, x = b.x + (calme ? 0 : Math.sin(tt * 0.6 + b.ph) * 0.03), z = b.s * dpr * 2.2;
      var bord = 1 - Math.sqrt(x * x + y * y);
      if (bord <= 0) continue;
      g.globalAlpha = Math.min(1, bord * 3) * b.o * (0.22 + 0.3 * lum) * (y < -0.55 ? (y + 1) / 0.45 : 1);
      g.drawImage(sb, cx + x * R - z, cy + y * R - z, 2 * z, 2 * z);
    }
    g.globalAlpha = 1;
    q = g.createRadialGradient(cx, cy, R * 0.82, cx, cy, R);      // le bord s'allume (plus fort poumons pleins)
    q.addColorStop(0, rgba(B, 0)); q.addColorStop(0.7, rgba(B, 0.04 + 0.06 * lum)); q.addColorStop(0.9, rgba(mix(A, B, 0.5), 0.12 + 0.14 * lum)); q.addColorStop(1, rgba(A, 0.5 + 0.3 * lum));
    g.fillStyle = q; g.fillRect(cx - R, cy - R, 2 * R, 2 * R);
    g.globalCompositeOperation = 'source-over';                   // l'épaisseur du verre : une bande plus sombre juste avant le bord
    q = g.createRadialGradient(cx, cy, R * 0.8, cx, cy, R);
    q.addColorStop(0, rgba(NUIT, 0)); q.addColorStop(0.55, rgba(NUIT, 0.14)); q.addColorStop(0.8, rgba(NUIT, 0.06)); q.addColorStop(1, rgba(NUIT, 0));
    g.fillStyle = q; g.fillRect(cx - R, cy - R, 2 * R, 2 * R);
    g.globalCompositeOperation = 'screen'; g.globalAlpha = 0.14 + 0.1 * lum;
    tourne(X.iri, cx, cy, R, tt * 0.07 + 0.6);
    g.restore();
    // reflets du verre, bord net, éclat
    g.globalAlpha = 0.84 + 0.16 * lum; g.drawImage(X.verre, cx - R, cy - R, 2 * R, 2 * R); g.globalAlpha = 1;
    g.globalCompositeOperation = 'lighter';
    g.lineWidth = 1.2 * dpr; g.strokeStyle = rgba(mix(A, BLANC, 0.3), 0.3 + 0.35 * lum); g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.stroke();
    eclat(cx - R * 0.5, cy - R * 0.53, R, tt, O, lum);
    poussiere(cx, cy, Rmin, Rmax, Rout, L, lum, tt, calme, A, H, O, true);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    if (!calme) el.centre.style.transform = 'scale(' + (0.9 + 0.16 * L).toFixed(3) + ')';
  }

  // ───────────── boucle : horloge, textes, sons, image ─────────────
  function tic(now) {
    if (etat !== 'cours') return;
    var e = ecoule(now);
    if (e >= total) { termine(); return; }
    var p = position(e); eVis = e;
    var mot = T.phases[p.n];
    ecrit('mot', el.mot, mot); el.mot.classList.toggle('sp-l', mot.length > 8);
    ecrit('compte', el.compte, String(Math.min(p.d, Math.floor(p.dans) + 1)));
    if (p.k !== vuK) { vuK = p.k; if (reg.guide !== 'voix') dire(mot); }
    infos(e);
    programme(now);
  }
  function infos(e) {
    var r = isFinite(total) ? M.horloge(Math.ceil(total - Math.max(0, e))) : M.horloge(Math.max(0, e));
    ecrit('i1', el.i1, isFinite(total) ? M.t('reste', { t: r }) : M.t('ecoule', { t: r }));
    var n = e > 0 ? Math.floor(e / cycle) : 0;
    ecrit('i2', el.i2, n ? M.t(pluriel(n) ? 'respn' : 'resp1', { n: n }) : '');
    if (isFinite(total)) { var tt = r + ' · ' + titre0; if (document.title !== tt) document.title = tt; }
  }
  function cible(t) {
    if (etat === 'cours') { var p = position(eVis); return niveau(p); }
    if (etat === 'repos') return M.reduit ? 0.55 : 0.5 + 0.07 * Math.sin(t * TAU / 8);
    if (etat === 'fin') return 0.58;
    return Ld;
  }
  function boucle(now) {
    raf = 0;
    var dt = last ? Math.min(0.1, (now - last) / 1000) : 0.016; last = now;
    tic(now);
    var t = now / 1000, k = cible(t), tau = etat === 'cours' ? 0.05 : 0.7;
    Ld += (k - Ld) * (1 - Math.exp(-dt / tau));
    if (visible) dessine(t);
    if (actif()) raf = requestAnimationFrame(boucle);
  }
  function actif() { return !document.hidden && (etat === 'cours' || (visible && (!M.reduit || Math.abs(cible(0) - Ld) > 0.002))); }
  function lance() {
    if (!raf && actif()) { last = 0; raf = requestAnimationFrame(boucle); }
    if (etat === 'cours' && !minut) minut = setInterval(function () { tic(performance.now()); }, 250);
    if (etat !== 'cours' && minut) { clearInterval(minut); minut = 0; }
  }

  // ───────────── états ─────────────
  function mode(e) {
    etat = e; root.setAttribute('data-etat', e);
    el.go.textContent = e === 'cours' ? M.t('pauser') : e === 'pause' ? M.t('reprendre') : M.t('commencer');
    el.stop.hidden = e === 'repos' || e === 'fin';
    el.go.hidden = e === 'fin';
    el.fr.disabled = el.fd.disabled = e === 'cours' || e === 'pause';
    if (e !== 'cours') el.mot.classList.remove('sp-l');
    if (e === 'pause') { ecrit('mot', el.mot, M.t('en_pause')); }
    if (e === 'repos') { ecrit('mot', el.mot, M.t('repos')); ecrit('compte', el.compte, ''); ecrit('i1', el.i1, ''); ecrit('i2', el.i2, ''); }
    if (e === 'fin') { ecrit('mot', el.mot, '✦'); ecrit('compte', el.compte, ''); }
    calmeFs();
    lance();
  }
  function demarre() {
    M.debloque();
    if (reg.guide === 'voix') M.prepare(['inspire', 'retiens', 'expire', 'relache'].map(voixUrl));
    if (reg.guide !== 'aucun') M.prepare([M.base + 'gongs/bol.mp3']);
    construit();
    total = reg.duree ? Math.ceil(reg.duree * 60 / cycle) * cycle : Infinity;
    L0 = Ld; t0 = performance.now() + (PREP + 0.15) * 1000; eVis = -PREP - 0.15;
    prochain = -1; bolPrevu = false; vuK = null; prevus = [];
    el.fin.hidden = true;
    M.eveil(true);
    M.mesure('debut', { rythme: code(), minutes: reg.duree });
    mode('cours'); dire(M.t('dire_debut'));
    tic(performance.now());
  }
  function pause() { pauseA = performance.now(); annule(false); bolPrevu = false; mode('pause'); dire(M.t('dire_pause')); }
  function reprend() {
    M.debloque();
    var now = performance.now(); t0 += now - pauseA;
    etat = 'cours'; var e = ecoule(now);
    prochain = e < 0 ? 0 : position(e).k + 1;
    mode('cours'); tic(now);
  }
  function stop() {
    var e = ecoule(performance.now());
    annule(true); M.eveil(false); document.title = titre0;
    M.mesure('stop', { rythme: code(), minutes: Math.round(Math.max(0, e) / 60) });
    mode('repos');
  }
  function termine() {
    var n = Math.round(total / cycle), S = M.lit('sphere_stats', { n: 0, m: 0 }) || { n: 0, m: 0 };
    S.n += 1; S.m += Math.round(total / 60); M.garde('sphere_stats', S);
    prevus = []; M.eveil(false); document.title = titre0; eVis = total;
    el.finT.textContent = M.t(pluriel(n) ? 'fin_tn' : 'fin_t1', { n: n });
    el.s1.textContent = M.t('stats_min', { n: Math.max(1, Math.round(total / 60)) });
    el.s2.textContent = M.t('stats_rythme', { r: code() });
    el.s3.textContent = M.t('stats_ici', { n: S.n });
    var it = (C.intention || {})[reg.rythme] || 'calme';
    Array.prototype.forEach.call(root.querySelectorAll('.sp-med'), function (x) { x.hidden = x.getAttribute('data-i') !== it; });
    ecrit('i1', el.i1, ''); ecrit('i2', el.i2, '');
    mode('fin');
    var montre = function () {
      if (root.classList.contains('sp-fs')) pleinEcran(false);
      el.fin.hidden = false;
      try { el.fin.focus({ preventScroll: true }); } catch (e) {}
      try { var r = el.fin.getBoundingClientRect(); if (r.top > window.innerHeight || r.bottom < 0) el.fin.scrollIntoView({ block: 'nearest', behavior: M.reduit ? 'auto' : 'smooth' }); } catch (e) {}
    };
    if (root.classList.contains('sp-fs')) setTimeout(montre, 2600); else montre();
    dire(M.t('dire_fin'));
    M.mesure('fin', { rythme: code(), minutes: Math.round(total / 60) });
  }

  // ───────────── plein écran (vrai, sinon fenêtre entière en CSS : iPhone) ─────────────
  var calmeT = 0;
  function pleinEcran(on) {
    var doc = document, fe = doc.fullscreenElement || doc.webkitFullscreenElement;
    if (on) {
      var f = root.requestFullscreen || root.webkitRequestFullscreen;
      if (f && !fe) { try { var r = f.call(root); if (r && r.catch) r.catch(function () {}); } catch (e) {} }
    } else if (fe) { try { var x = (doc.exitFullscreen || doc.webkitExitFullscreen).call(doc); if (x && x.catch) x.catch(function () {}); } catch (e) {} }
    classeFs(on);
  }
  function classeFs(on) {
    root.classList.toggle('sp-fs', on);
    document.documentElement.classList.toggle('sp-fs-on', on);
    el.pe.setAttribute('aria-pressed', on ? 'true' : 'false');
    var t = on ? M.t('quitter') : M.t('plein'); el.pe.setAttribute('aria-label', t); el.pe.title = t;
    setTimeout(taille, 60); calmeFs();
  }
  function calmeFs() {          // en plein écran, pendant la séance, les commandes s'effacent après 3 s sans geste
    clearTimeout(calmeT); root.classList.remove('sp-calme');
    if (etat === 'cours' && root.classList.contains('sp-fs')) calmeT = setTimeout(function () { if (etat === 'cours') root.classList.add('sp-calme'); }, 3000);
  }
  ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (ev) {
    document.addEventListener(ev, function () {
      var fe = document.fullscreenElement || document.webkitFullscreenElement;
      if (!fe && root.classList.contains('sp-fs')) classeFs(false);
    });
  });
  ['pointermove', 'pointerdown', 'keydown'].forEach(function (ev) { root.addEventListener(ev, function () { if (root.classList.contains('sp-fs')) calmeFs(); }); });

  // ───────────── réglages : affichage et gestes ─────────────
  function coche(nom, v) { var x = root.querySelector('input[name=sp-' + nom + '][value="' + v + '"]'); if (x) x.checked = true; }
  function libre() {
    el.libre.hidden = reg.rythme !== 'libre';
    Array.prototype.forEach.call(el.libre.querySelectorAll('.sp-pas'), function (d) {
      var i = +d.getAttribute('data-i'), b = C.bornes[i];
      d.querySelector('output').textContent = reg.libre[i] + ' s';
      d.querySelector('.sp-m').disabled = reg.libre[i] <= b[0];
      d.querySelector('.sp-p').disabled = reg.libre[i] >= b[1];
    });
  }
  function theme() {
    root.setAttribute('data-theme', reg.theme);
    root.style.setProperty('--sp-h', C.themes[reg.theme][3].join(','));
  }
  function rythme(k) { reg.rythme = k; coche('rythme', k); construit(); libre(); garde(); dessine(performance.now() / 1000); }
  coche('duree', reg.duree); coche('guide', reg.guide); coche('theme', reg.theme);
  rythme(reg.rythme); theme();

  root.addEventListener('change', function (e) {
    var x = e.target; if (!x || !x.name) return;
    if (x.name === 'sp-rythme') rythme(x.value);
    else if (x.name === 'sp-duree') { reg.duree = +x.value; garde(); }
    else if (x.name === 'sp-guide') {
      reg.guide = x.value; garde();
      if (etat === 'cours') { annule(false); M.debloque(); prochain = position(ecoule(performance.now())).k + 1; bolPrevu = false; programme(performance.now()); }
      else if (x.value === 'voix') { M.debloque(); M.voix('inspire', 0.9); }
      else if (x.value === 'note') { M.debloque(); note('inspire', 0); }
    }
    else if (x.name === 'sp-theme') { reg.theme = x.value; garde(); theme(); dessine(performance.now() / 1000); }
  });
  el.libre.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button'); if (!b || b.disabled) return;
    var d = b.closest('.sp-pas'), i = +d.getAttribute('data-i');
    reg.libre[i] = borne(reg.libre[i] + (b.classList.contains('sp-p') ? 1 : -1), i);
    libre(); construit(); garde(); dessine(performance.now() / 1000);
  });
  el.go.addEventListener('click', function () {
    if (etat === 'repos') demarre(); else if (etat === 'cours') pause(); else if (etat === 'pause') reprend();
  });
  el.stop.addEventListener('click', stop);
  el.encore.addEventListener('click', function () {
    el.fin.hidden = true; mode('repos');
    try { el.go.focus({ preventScroll: true }); } catch (e) {}
  });
  el.pe.addEventListener('click', function () { pleinEcran(!root.classList.contains('sp-fs')); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && root.classList.contains('sp-fs')) { pleinEcran(false); return; }
    if (e.code !== 'Space' || etat === 'fin' || (e.target.closest && e.target.closest('input,button,a,textarea,select,label,summary'))) return;
    var r = root.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) return;
    e.preventDefault(); el.go.click();
  });
  // liens du texte (« Essayer… ») : ils règlent le rythme
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-ot]'); if (!a) return;
    var v = a.getAttribute('data-ot'), k = v === 'libre' ? 'libre' : C.codes[v];
    if (k && (etat === 'repos' || etat === 'fin')) { if (etat === 'fin') { el.fin.hidden = true; mode('repos'); } rythme(k); }
  });
  // le son des consignes se prépare au premier geste dans l'outil (rien n'est chargé avant)
  root.addEventListener('pointerdown', function () { if (reg.guide === 'voix' && M.ac()) M.prepare(['inspire', 'retiens', 'expire', 'relache'].map(voixUrl)); }, { once: true });
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) { if (etat === 'cours') { tic(performance.now()); M.eveil(true); } lance(); }
    else if (etat === 'cours') programme(performance.now());
  });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) lance(); }).observe(el.scene);
  }
  if ('ResizeObserver' in window) new ResizeObserver(function () { taille(); }).observe(el.scene);
  else window.addEventListener('resize', taille);
  particules(); taille(); mode('repos');
})();
