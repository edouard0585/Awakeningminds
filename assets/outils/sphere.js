/* MeditaDream · sphère de respiration « inspirer expirer » (08-12-2026). Dépend de commun.js (window.MDO).
   La sphère (canvas 2D : dégradés, halo, particules) grandit à l'inspiration, se tient pendant la rétention et se vide à
   l'expiration. L'anneau autour montre tout le cycle (trait plein : inspire et expire ; pointillés : rétentions) et un
   point lumineux y avance. États : repos → cours ⇄ pause → fin.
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
  function annule(tout) {    // retire les sons programmés (tout : aussi celui qui joue)
    var c = M.ac(), m = c ? c.currentTime : 0, garde = [];
    prevus.forEach(function (x) {
      if (!tout && x.t <= m + 0.02) { if (x.t > m - 30) garde.push(x); return; }
      if (x.p) x.p.then(function (s) { if (s && s.source) { try { s.source.stop(); } catch (e) {} } });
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

  // ───────────── dessin ─────────────
  var parts = [];
  function particules() {
    var n = window.innerWidth < 640 ? 60 : 104; parts = [];
    for (var i = 0; i < n; i++) {
      var gros = Math.random() < 0.08;
      parts.push({ a: Math.random() * TAU, w: (Math.random() < 0.5 ? -1 : 1) * (0.025 + Math.random() * 0.08), d: Math.pow(Math.random(), 0.85),
        s: gros ? 2.2 + Math.random() * 1.6 : 0.5 + Math.random() * 1.2, tw: 0.5 + Math.random() * 1.4, ph: Math.random() * TAU, k: 0.35 + Math.random() * 0.8, c: Math.random() < 0.55 });
    }
  }
  var spr = {};
  function sprite(c) {          // un point de lumière flou, dessiné une seule fois par couleur
    var k = String(c); if (spr[k]) return spr[k];
    var cv = document.createElement('canvas'); cv.width = cv.height = 64;
    var x = cv.getContext('2d'), q = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(0.15, rgba(c, 0.95)); q.addColorStop(0.4, rgba(c, 0.26)); q.addColorStop(1, rgba(c, 0));
    x.fillStyle = q; x.fillRect(0, 0, 64, 64);
    return (spr[k] = cv);
  }
  function rgba(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a < 0 ? 0 : a > 1 ? 1 : a).toFixed(3) + ')'; }
  function taille() {
    var w = el.scene.clientWidth; if (!w) return;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    var px = Math.round(w * dpr);
    if (el.cv.width !== px) { el.cv.width = px; el.cv.height = px; }
    W = px; dessine(performance.now() / 1000);
  }
  function anneau(cx, cy, r, A, B) {
    var i, gap = phases.length > 1 ? 0.045 : 0;
    g.lineCap = 'round';
    for (i = 0; i < phases.length; i++) {
      var p = phases[i], tenu = p.n === 'retiens' || p.n === 'pause';
      var a0 = -Math.PI / 2 + TAU * p.debut / cycle + gap, a1 = -Math.PI / 2 + TAU * (p.debut + p.d) / cycle - gap;
      g.setLineDash(tenu ? [1.2 * dpr, 5.5 * dpr] : []);
      g.lineWidth = (tenu ? 2.4 : 2) * dpr;
      g.strokeStyle = rgba(p.n === 'inspire' ? A : B, p.n === 'inspire' ? 0.5 : tenu ? 0.55 : 0.32);
      g.beginPath(); g.arc(cx, cy, r, a0, Math.max(a0 + 0.02, a1)); g.stroke();
    }
    g.setLineDash([]);
    if (etat !== 'cours' && etat !== 'pause') return;
    var w = eVis < 0 ? 0 : eVis - Math.floor(eVis / cycle) * cycle;
    if (M.reduit) w = Math.floor(w);
    var ang = -Math.PI / 2 + TAU * w / cycle, x = cx + Math.cos(ang) * r, y = cy + Math.sin(ang) * r;
    if (w > 0.05) { g.lineWidth = 2.6 * dpr; g.strokeStyle = rgba(A, 0.8); g.beginPath(); g.arc(cx, cy, r, -Math.PI / 2, ang); g.stroke(); }
    var q = g.createRadialGradient(x, y, 0, x, y, 10 * dpr);
    q.addColorStop(0, rgba([255, 255, 255], 0.95)); q.addColorStop(0.3, rgba(A, 0.75)); q.addColorStop(1, rgba(B, 0));
    g.fillStyle = q; g.beginPath(); g.arc(x, y, 10 * dpr, 0, TAU); g.fill();
  }
  function onde(cx, cy, R, Rout, A, H) {   // une onde à chaque souffle : elle s’éloigne à l’expiration, revient à l’inspiration
    if ((etat !== 'cours' && etat !== 'pause') || M.reduit) return;
    var p = position(eVis); if (p.n !== 'inspire' && p.n !== 'expire') return;
    var f = (eVis - debutK(p.k)) / Math.min(2.8, p.d); if (f < 0 || f >= 1) return;
    var r = p.n === 'expire' ? R + (Rout - R) * Math.pow(f, 0.7) : Rout - (Rout - R * 1.06) * doux(f);
    var a = p.n === 'expire' ? 0.42 * (1 - f) * (1 - f) : 0.3 * Math.sin(Math.PI * f);
    g.lineWidth = (0.8 + 1.6 * (1 - f)) * dpr; g.strokeStyle = rgba(p.n === 'expire' ? H : A, a);
    g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke();
  }
  function dessine(t) {
    if (!W) return;
    var th = C.themes[reg.theme], A = th[0], B = th[1], D = th[2], H = th[3];
    var s = W, cx = s / 2, cy = s / 2, Rmax = s * 0.33, Rmin = Rmax * 0.5, Rout = s * 0.49;
    var calme = M.reduit, L = Ld, tl = calme ? 0.66 : L, lum = calme ? 0.3 + 0.7 * L : 0.55 + 0.45 * L;
    var R = Rmin + (Rmax - Rmin) * tl, i, q, x, y;
    if (reg.theme === 'nuit') lum *= 0.85;
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, s, s);
    // halo lointain, qui s’ouvre avec le souffle
    q = g.createRadialGradient(cx, cy, R * 0.6, cx, cy, Math.min(Rout, R * 2.4));
    q.addColorStop(0, rgba(H, 0.34 * lum)); q.addColorStop(0.4, rgba(H, 0.11 * lum)); q.addColorStop(1, rgba(H, 0));
    g.fillStyle = q; g.fillRect(0, 0, s, s);
    anneau(cx, cy, s * 0.435, A, B);
    onde(cx, cy, R, Rout, A, H);
    // corps : un verre profond, lumineux sur le bord (le texte reste lisible au centre)
    q = g.createRadialGradient(cx, cy + R * 0.08, R * 0.05, cx, cy, R);
    q.addColorStop(0, rgba(D, 0.58 + 0.14 * lum)); q.addColorStop(0.62, rgba(D, 0.7 + 0.12 * lum));
    q.addColorStop(0.9, rgba(B, 0.62 + 0.25 * lum)); q.addColorStop(1, rgba(A, 0.78 + 0.2 * lum));
    g.fillStyle = q; g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fill();
    // lumière vivante à l’intérieur, et lumière qui traverse le verre vers le bas
    g.save(); g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.clip(); g.globalCompositeOperation = 'lighter';
    for (i = 0; i < 3; i++) {
      var aa = (calme ? 0 : t * (0.08 + i * 0.035) * (i % 2 ? -1 : 1)) + i * 2.1, rr = R * (0.28 + 0.13 * i);
      x = cx + Math.cos(aa) * rr; y = cy + Math.sin(aa * 1.3) * rr * 0.8;
      q = g.createRadialGradient(x, y, 0, x, y, R * 0.75);
      q.addColorStop(0, rgba(i === 1 ? B : H, 0.17 * lum)); q.addColorStop(1, rgba(H, 0));
      g.fillStyle = q; g.fillRect(cx - R, cy - R, 2 * R, 2 * R);
    }
    q = g.createRadialGradient(cx + R * 0.12, cy + R * 0.62, 0, cx + R * 0.12, cy + R * 0.62, R * 0.62);
    q.addColorStop(0, rgba(A, 0.26 * lum)); q.addColorStop(0.5, rgba(B, 0.1 * lum)); q.addColorStop(1, rgba(B, 0));
    g.fillStyle = q; g.fillRect(cx - R, cy - R, 2 * R, 2 * R);
    g.restore();
    g.globalCompositeOperation = 'lighter';
    // bord net et halo proche
    g.lineWidth = 1.3 * dpr; g.strokeStyle = rgba(A, 0.35 + 0.4 * lum); g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.stroke();
    q = g.createRadialGradient(cx, cy, R * 0.97, cx, cy, R * 1.36);
    q.addColorStop(0, rgba(H, 0.34 * lum)); q.addColorStop(1, rgba(H, 0));
    g.fillStyle = q; g.beginPath(); g.arc(cx, cy, R * 1.36, 0, TAU); g.arc(cx, cy, R * 0.97, 0, TAU, true); g.fill();
    // reflet en croissant, en haut à gauche, et petit éclat
    q = g.createLinearGradient(cx - R * 0.75, cy - R * 0.75, cx - R * 0.05, cy - R * 0.05);
    q.addColorStop(0, 'rgba(255,255,255,' + (0.3 + 0.22 * lum).toFixed(3) + ')'); q.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = q; g.beginPath(); g.arc(cx, cy, R * 0.95, 0, TAU); g.arc(cx + R * 0.055, cy + R * 0.075, R * 0.95, 0, TAU); g.fill('evenodd');
    g.save(); g.translate(cx - R * 0.44, cy - R * 0.47); g.rotate(-0.75); g.scale(1, 0.48);
    q = g.createRadialGradient(0, 0, 0, 0, 0, R * 0.24); q.addColorStop(0, 'rgba(255,255,255,' + (0.22 + 0.16 * lum).toFixed(3) + ')'); q.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = q; g.beginPath(); g.arc(0, 0, R * 0.24, 0, TAU); g.fill(); g.restore();
    // particules : serrées contre la sphère poumons pleins, dispersées poumons vides
    var sa = sprite(A), sh = sprite(H);
    for (i = 0; i < parts.length; i++) {
      var p = parts[i], a = p.a + (calme ? 0 : p.w * t + p.k * L * 0.9);
      var r0 = Rmin + 10 * dpr + p.d * (Rout - Rmin - 10 * dpr), r1 = Rmax + 5 * dpr + p.d * (Rout - Rmax - 5 * dpr) * 0.42;
      var r = r0 + (r1 - r0) * (calme ? 0.5 : L) + (calme ? 0 : Math.sin(t * p.tw + p.ph) * 2.5 * dpr);
      var al = (0.22 + 0.6 * (1 - p.d)) * (calme ? 0.7 : 0.62 + 0.38 * Math.sin(t * p.tw * 1.6 + p.ph)) * (0.5 + 0.5 * lum) * (p.s > 2 ? 0.3 : 1);
      var z = p.s * dpr * (p.s > 2 ? 2.6 : 3.4 + 1.4 * L);
      g.globalAlpha = al < 0 ? 0 : al > 1 ? 1 : al;
      g.drawImage(p.c ? sa : sh, cx + Math.cos(a) * r - z, cy + Math.sin(a) * r - z, 2 * z, 2 * z);
    }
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
