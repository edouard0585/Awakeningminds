/* MeditaDream · calculateur de sommeil (11-12-2026). Dépend de commun.js (window.MDO). Aucune dépendance externe.
   Deux onglets : « je veux me lever à » (heures de coucher) et « je me couche à » (heures de réveil). Chaque nuit compte
   6, 5 ou 4 cycles d'environ 90 minutes, plus le temps pour s'endormir. Plage conseillée selon l'âge (MDO.D.calcsommeil.ages).
   Sélecteur d'heure : flèches du clavier (pages : 3 pas), boutons maintenus, glisser vers le haut ou le bas ; 12 h AM/PM en
   anglais. La frise de la nuit (ciel, lune, cycles, soleil) est un SVG redessiné à chaque changement et à chaque largeur.
   Réglages gardés dans ce navigateur (mdo_calcsommeil_regl) ; liens a[data-ot="lever-0700" | "coucher-2300" |
   "coucher-maintenant"] de la page : règlent l'outil. Rien n'est envoyé ailleurs.
   12-12-2026 : « Me le rappeler chaque soir » écrit ici un fichier d'agenda (.ics) : rappel quotidien 15 min avant le
   coucher choisi (heure locale « flottante », sans fuseau), résumé de la nuit en description. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('[data-cs]'); if (!root) return;
  var D = (M.D || {}).calcsommeil || {}, X = D.textes || {};
  var CY = D.cycle || 90, NS = D.cycles || [6, 5, 4], AG = D.ages || { adulte: [420, 540] }, H12 = !!D.h12, LG = D.lang || 'fr';
  var LAT = [5, 15, 30];
  var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
  var tpl = function (s, o) { return String(s || '').replace(/\{(\w+)\}/g, function (_, k) { return o[k] != null ? o[k] : ''; }); };
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var mod = function (v) { return ((v % 1440) + 1440) % 1440; };

  function maintenant() { var d = new Date(); return mod(Math.ceil((d.getHours() * 60 + d.getMinutes()) / 5) * 5); }
  var ok5 = function (v) { return typeof v === 'number' && v >= 0 && v < 1440 && v % 5 === 0; };

  // ───── état (réglages gardés dans ce navigateur) ─────
  var S = { mode: 'lever', lever: D.lever || 420, coucher: null, age: 'adulte', lat: 15, n: null };
  var g = M.lit('calcsommeil_regl', null);
  if (g && typeof g === 'object') {
    if (g.mode === 'lever' || g.mode === 'coucher') S.mode = g.mode;
    if (ok5(g.lever)) S.lever = g.lever;
    if (ok5(g.coucher)) S.coucher = g.coucher;
    if (AG[g.age]) S.age = g.age;
    if (LAT.indexOf(+g.lat) >= 0) S.lat = +g.lat;
  }
  // l'onglet « je me couche à » part de maintenant le soir et la nuit, de 23 h le reste de la journée
  if (S.coucher == null) { var mn = maintenant(); S.coucher = (mn >= 1140 || mn < 240) ? mn : 1380; }
  var tps = function () { return S.mode === 'lever' ? S.lever : S.coucher; };
  function fixe(v) { v = mod(Math.round(v / 5) * 5); if (S.mode === 'lever') S.lever = v; else S.coucher = v; }
  function garder() { M.garde('calcsommeil_regl', { mode: S.mode, lever: S.lever, coucher: S.coucher, age: S.age, lat: S.lat }); }

  // ───── écriture des heures et des durées ─────
  function heure(v) {
    v = mod(v); var h = Math.floor(v / 60), m = v % 60;
    if (H12) return ((h % 12) || 12) + ':' + pad(m) + ' ' + (h < 12 ? 'AM' : 'PM');
    return LG === 'fr' ? h + ' h ' + pad(m) : h + ':' + pad(m);
  }
  function repere(v) {   // graduation de la frise
    var h = Math.floor(mod(v) / 60);
    if (H12) return ((h % 12) || 12) + (h < 12 ? ' AM' : ' PM');
    return LG === 'fr' ? h + ' h' : h + ':00';
  }
  function duree(mn) { var h = Math.floor(mn / 60), m = mn % 60; return tpl(m ? X.d_hm : X.d_h, { h: h, m: pad(m) }); }

  // ───── calcul : trois nuits, dans l'ordre des heures ─────
  function calcule() {
    var rg = AG[S.age] || [420, 540], mi = (rg[0] + rg[1]) / 2;
    var L = NS.map(function (n) {
      var d = n * CY, cou, rev;
      if (S.mode === 'lever') { rev = S.lever; cou = rev - d - S.lat; } else { cou = S.coucher; rev = cou + S.lat + d; }
      var ok = d >= rg[0] && d <= rg[1];
      return { n: n, d: d, cou: cou, rev: rev, ok: ok, k: ok ? 'plage' : (d < rg[0] ? 'courte' : 'longue') };
    });
    L.sort(function (a, b) { return S.mode === 'lever' ? b.n - a.n : a.n - b.n; });
    var best = null;
    L.forEach(function (x) { if (x.ok && (!best || Math.abs(x.d - mi) < Math.abs(best.d - mi))) best = x; });
    if (!best) best = L.reduce(function (a, b) { return Math.abs(b.d - mi) < Math.abs(a.d - mi) ? b : a; });
    return { L: L, best: best };
  }

  // ───── éléments ─────
  var tabs = $$('[data-mode]'), panel = $('#cs-p'), q = $('[data-q]'), grp = $('.cs-picker'), now = $('[data-now]');
  var vh = $('[data-v="h"]'), vm = $('[data-v="m"]'), resT = $('[data-res-t]'), plage = $('[data-plage]');
  var cartes = $$('.cs-c'), nuitEl = $('[data-nuit]'), resumeEl = $('[data-resume]');
  var cur = null, tAnnonce = null, rapB = $('.cs-rapb'), rapP = $('.cs-rap-p');

  function coche(sel, attr, val) {
    $$(sel).forEach(function (b) { var on = b.getAttribute(attr) === String(val); b.setAttribute('aria-checked', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; });
  }

  function rendre(annonce) {
    var r = calcule(), sel = (S.n && r.L.filter(function (x) { return x.n === S.n; })[0]) || r.best;
    cur = sel;
    tabs.forEach(function (b) { var on = b.getAttribute('data-mode') === S.mode; b.setAttribute('aria-selected', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; });
    if (panel) panel.setAttribute('aria-labelledby', 'cs-t-' + S.mode);
    var qt = S.mode === 'lever' ? X.q_lever : X.q_coucher;
    if (q) q.textContent = qt;
    if (grp) grp.setAttribute('aria-label', qt);
    if (now) now.hidden = S.mode !== 'coucher';
    var v = tps(), h = Math.floor(v / 60), m = v % 60, hv = H12 ? ((h % 12) || 12) : h;
    if (vh) { vh.textContent = pad(hv); vh.setAttribute('aria-valuenow', hv); vh.setAttribute('aria-valuetext', heure(v)); }
    if (vm) { vm.textContent = pad(m); vm.setAttribute('aria-valuenow', m); vm.setAttribute('aria-valuetext', heure(v)); }
    if (H12) coche('[data-ap]', 'data-ap', h < 12 ? 'am' : 'pm');
    coche('[data-age]', 'data-age', S.age);
    coche('[data-lat]', 'data-lat', S.lat);
    if (resT) resT.textContent = S.mode === 'lever' ? X.res_lever : X.res_coucher;
    r.L.forEach(function (x, i) {
      var b = cartes[i]; if (!b) return;
      b.setAttribute('data-n', x.n);
      b.setAttribute('aria-pressed', x === sel ? 'true' : 'false');
      b.querySelector('.cs-cy').textContent = tpl(X.cycles, { n: x.n });
      b.querySelector('.cs-h').textContent = heure(S.mode === 'lever' ? x.cou : x.rev);
      b.querySelector('.cs-d').textContent = tpl(X.sommeil, { d: duree(x.d) });
      var bd = b.querySelector('.cs-b'); bd.textContent = (X.badges || {})[x.k] || ''; bd.className = 'cs-b' + (x.ok ? ' ok' : '');
    });
    if (plage) plage.textContent = (X.plages || {})[S.age] || '';
    nuit(sel);
    var txt = tpl(S.mode === 'lever' ? X.resume_lever : X.resume_coucher,
      { t: heure(v), c: heure(S.mode === 'lever' ? sel.cou : sel.rev), n: sel.n, d: duree(sel.d) });
    clearTimeout(tAnnonce);
    if (annonce && resumeEl) tAnnonce = setTimeout(function () { resumeEl.textContent = txt; }, 450);
    if (annonce) garder();
    if (annonce && rapP) rapP.textContent = '';   // le message parlait des réglages d'avant
  }

  // ───── frise de la nuit (SVG à la largeur réelle) ─────
  function hasard(s) { return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  var f1 = function (n) { return (Math.round(n * 10) / 10).toString(); };
  function croissant(cx, cy, r) {   // lune croissante éclairée à droite (part éclairée 0,32)
    var rx = Math.abs(1 - 2 * 0.32) * r;
    return 'M' + f1(cx) + ' ' + f1(cy - r) + 'A' + r + ' ' + r + ' 0 0 1 ' + f1(cx) + ' ' + f1(cy + r) + 'A' + f1(rx) + ' ' + r + ' 0 0 0 ' + f1(cx) + ' ' + f1(cy - r) + 'Z';
  }
  function nuit(sel) {
    if (!nuitEl || !sel) return;
    var W = Math.max(280, Math.round(nuitEl.clientWidth || 640)), etroit = W < 520, H = etroit ? 190 : 214;
    var axe = H - 32, yA = etroit ? 60 : 62, yL = etroit ? 80 : 84, maxD = axe - 26 - yL, prof = [1, .84, .68, .55, .46, .4];
    var cou = sel.cou, end = sel.cou + S.lat, rev = sel.rev;
    var t0 = cou - 28, t1 = rev + 34, gx = 16, dx = 16;
    var x = function (t) { return gx + (t - t0) / (t1 - t0) * (W - gx - dx); };
    var fw = Math.min(.97, x(rev) / W), o = [];
    // ciel : nuit profonde, puis l'aube qui monte près du réveil
    o.push('<defs><linearGradient id="cs-ciel" x1="0" y1="0" x2="' + W + '" y2="0" gradientUnits="userSpaceOnUse">'
      + '<stop offset="0" stop-color="#080b22"/><stop offset="' + Math.max(.1, fw - .45).toFixed(3) + '" stop-color="#0e1236"/>'
      + '<stop offset="' + Math.max(.2, fw - .2).toFixed(3) + '" stop-color="#1a1f52"/><stop offset="' + Math.max(.3, fw - .07).toFixed(3) + '" stop-color="#3d3b75"/>'
      + '<stop offset="' + fw.toFixed(3) + '" stop-color="#8a6584"/><stop offset="1" stop-color="#e0a27e"/></linearGradient>'
      + '<linearGradient id="cs-voile" x1="0" y1="0" x2="0" y2="' + H + '" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#05061a" stop-opacity=".35"/>'
      + '<stop offset=".5" stop-color="#05061a" stop-opacity="0"/></linearGradient>'
      + '<linearGradient id="cs-trait" x1="' + f1(x(end)) + '" y1="0" x2="' + f1(x(rev)) + '" y2="0" gradientUnits="userSpaceOnUse">'
      + '<stop offset="0" stop-color="#aeb8ff"/><stop offset=".7" stop-color="#d9d3ff"/><stop offset="1" stop-color="#f5e6bd"/></linearGradient>'
      + '<linearGradient id="cs-rempli" x1="0" y1="' + yL + '" x2="0" y2="' + axe + '" gradientUnits="userSpaceOnUse">'
      + '<stop offset="0" stop-color="#9aa6ff" stop-opacity=".26"/><stop offset="1" stop-color="#9aa6ff" stop-opacity=".02"/></linearGradient>'
      + '<radialGradient id="cs-halo"><stop offset="0" stop-color="#ffd59a" stop-opacity=".75"/><stop offset=".45" stop-color="#f3a77c" stop-opacity=".28"/>'
      + '<stop offset="1" stop-color="#f3a77c" stop-opacity="0"/></radialGradient></defs>');
    o.push('<rect width="' + W + '" height="' + H + '" fill="url(#cs-ciel)"/><rect width="' + W + '" height="' + H + '" fill="url(#cs-voile)"/>');
    // étoiles (toujours les mêmes), surtout du côté de la nuit
    var rnd = hasard(7), ne = Math.round(W / 13);
    for (var i = 0; i < ne; i++) {
      var sx = rnd() * W * .8, sy = 6 + rnd() * (axe - 40), sr = .5 + rnd() * .9, sd = (rnd() * 5).toFixed(2);
      o.push('<circle class="cs-et" cx="' + f1(sx) + '" cy="' + f1(sy) + '" r="' + f1(sr) + '" style="animation-delay:-' + sd + 's"/>');
    }
    // soleil qui se lève à l'heure du réveil (à moitié caché par l'horizon)
    var xs = x(rev);
    o.push('<circle cx="' + f1(xs) + '" cy="' + axe + '" r="' + (etroit ? 52 : 64) + '" fill="url(#cs-halo)"/>');
    o.push('<circle cx="' + f1(xs) + '" cy="' + axe + '" r="11" fill="#ffd7a1"/>');
    // cycles : creux plus profonds en début de nuit, petite remontée à la fin de chaque cycle
    var d = 'M' + f1(x(end)) + ' ' + yL, xm, sep = '', num = '';
    for (var k = 0; k < sel.n; k++) {
      var xa = x(end + k * CY), xb = x(end + (k + 1) * CY), w = xb - xa, pr = yL + maxD * (prof[k] || .4);
      xm = xa + .48 * w;
      d += ' C' + f1(xa + .2 * w) + ' ' + yL + ' ' + f1(xm - .22 * w) + ' ' + f1(pr) + ' ' + f1(xm) + ' ' + f1(pr)
        + ' C' + f1(xm + .22 * w) + ' ' + f1(pr) + ' ' + f1(xb - .2 * w) + ' ' + (yL - 7) + ' ' + f1(xb) + ' ' + yL;
      if (k) sep += '<line x1="' + f1(xa) + '" y1="' + (yL - 12) + '" x2="' + f1(xa) + '" y2="' + axe + '" stroke="rgba(255,255,255,.09)" stroke-dasharray="2 4"/>';
      num += '<text class="cs-tl" x="' + f1(xm) + '" y="' + f1(pr + 17) + '" text-anchor="middle">' + (k + 1) + '</text>';
    }
    var xr = x(rev);
    o.push('<path d="' + d + ' L' + f1(xr) + ' ' + axe + ' L' + f1(x(end)) + ' ' + axe + 'Z" fill="url(#cs-rempli)"/>');
    o.push(sep);
    o.push('<path d="' + d + '" fill="none" stroke="url(#cs-trait)" stroke-width="7" stroke-linecap="round" opacity=".14"/>');
    o.push('<path d="' + d + ' C' + f1(xr + 5) + ' ' + yL + ' ' + f1(xr + 3) + ' ' + yA + ' ' + f1(xr + 12) + ' ' + yA
      + '" fill="none" stroke="url(#cs-trait)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>');
    // temps pour s'endormir : pointillés du coucher au premier cycle
    var xc = x(cou), xe = x(end);
    o.push('<path d="M' + f1(xc) + ' ' + yA + ' C' + f1(xc + (xe - xc) * .5) + ' ' + yA + ' ' + f1(xe - (xe - xc) * .4) + ' ' + yL + ' ' + f1(xe) + ' ' + yL
      + '" fill="none" stroke="#f5e6bd" stroke-opacity=".7" stroke-width="1.6" stroke-dasharray="1.5 4" stroke-linecap="round"/>');
    o.push('<circle cx="' + f1(xc) + '" cy="' + yA + '" r="3.6" fill="#f5e6bd"/><circle cx="' + f1(xr) + '" cy="' + yL + '" r="3.6" fill="#fff1cf"/>');
    o.push(num);
    // sol, horizon et graduations des heures
    o.push('<rect y="' + axe + '" width="' + W + '" height="' + (H - axe) + '" fill="#070920" fill-opacity=".82"/>');
    o.push('<line x1="0" y1="' + axe + '" x2="' + W + '" y2="' + axe + '" stroke="rgba(255,255,255,.16)"/>');
    var pas = etroit ? 120 : 60, tg = Math.ceil(t0 / pas) * pas;
    for (; tg <= t1; tg += pas) {
      var xg = x(tg); if (xg < 18 || xg > W - 18) continue;
      o.push('<line x1="' + f1(xg) + '" y1="' + axe + '" x2="' + f1(xg) + '" y2="' + (axe + 5) + '" stroke="rgba(255,255,255,.3)"/>'
        + '<text class="cs-tl" x="' + f1(xg) + '" y="' + (axe + 20) + '" text-anchor="middle">' + E(repere(tg)) + '</text>');
    }
    // lune et étiquettes « coucher » et « réveil »
    var xl = Math.min(Math.max(xc, 22), W - 150);
    o.push('<circle cx="' + f1(xl) + '" cy="28" r="17" fill="#f5e6bd" fill-opacity=".08"/><circle cx="' + f1(xl) + '" cy="28" r="10" fill="#10143a" stroke="rgba(214,222,255,.25)"/>'
      + '<path d="' + croissant(xl, 28, 9.4) + '" fill="#f5e6bd"/>');
    o.push('<text class="cs-tl or" x="' + f1(xl + 17) + '" y="25">' + E(X.tl_coucher) + '</text><text class="cs-tl fort" x="' + f1(xl + 17) + '" y="40">' + E(heure(cou)) + '</text>');
    var xt = Math.max(xr - 18, 150);
    o.push('<text class="cs-tl or" x="' + f1(xt) + '" y="25" text-anchor="end">' + E(X.tl_reveil) + '</text><text class="cs-tl fort" x="' + f1(xt) + '" y="40" text-anchor="end">' + E(heure(rev)) + '</text>');
    var aria = tpl(X.nuit_aria, { c: heure(cou), r: heure(rev), n: sel.n, d: duree(sel.d) });
    nuitEl.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '" role="img" aria-label="' + E(aria) + '" focusable="false">' + o.join('') + '</svg>';
  }
  var tRz = null;
  function redessine() { clearTimeout(tRz); tRz = setTimeout(function () { nuit(cur); }, 80); }
  if (window.ResizeObserver && nuitEl) new ResizeObserver(redessine).observe(nuitEl);
  else window.addEventListener('resize', redessine);

  // ───── gestes ─────
  function pas(u, s, f) { fixe(tps() + (u === 'h' ? 60 : 5) * s * (f || 1)); rendre(true); }
  [vh, vm].forEach(function (el) {
    if (!el) return;
    var u = el.getAttribute('data-v'), y0 = null;
    el.addEventListener('keydown', function (e) {
      var s = 0, f = 1;
      if (e.key === 'ArrowUp') s = 1; else if (e.key === 'ArrowDown') s = -1;
      else if (e.key === 'PageUp') { s = 1; f = 3; } else if (e.key === 'PageDown') { s = -1; f = 3; }
      if (!s) return;
      e.preventDefault(); pas(u, s, f);
    });
    // glisser vers le haut ou le bas : un pas tous les 18 pixels
    el.addEventListener('pointerdown', function (e) {
      if (e.button > 0) return;
      y0 = e.clientY; el.classList.add('bouge');
      try { el.setPointerCapture(e.pointerId); } catch (er) {}
    });
    el.addEventListener('pointermove', function (e) {
      if (y0 == null) return;
      var st = Math.trunc((y0 - e.clientY) / 18);
      if (st) { y0 -= st * 18; pas(u, st > 0 ? 1 : -1, Math.abs(st)); }
    });
    var fin = function () { y0 = null; el.classList.remove('bouge'); };
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (ev) { el.addEventListener(ev, fin); });
  });
  // flèches ▲▼ : un pas, puis la répétition si on garde le doigt dessus
  $$('[data-pas]').forEach(function (b) {
    var k = b.getAttribute('data-pas'), u = k.charAt(0), s = k.charAt(1) === '+' ? 1 : -1, t1 = null, t2 = null;
    var stop = function () { clearTimeout(t1); clearInterval(t2); };
    b.addEventListener('pointerdown', function (e) {
      if (e.button > 0) return;
      e.preventDefault(); stop(); pas(u, s);
      t1 = setTimeout(function () { t2 = setInterval(function () { pas(u, s); }, 85); }, 420);
    });
    ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (ev) { b.addEventListener(ev, stop); });
    b.addEventListener('click', function (e) { if (e.detail === 0) pas(u, s); });   // clic sans pointeur (lecteur d'écran)
  });
  // onglets (flèches gauche et droite entre les deux)
  tabs.forEach(function (b, i) {
    b.addEventListener('click', function () { if (S.mode !== b.getAttribute('data-mode')) { S.mode = b.getAttribute('data-mode'); S.n = null; rendre(true); } });
    b.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      e.preventDefault(); var o = tabs[(i + 1) % tabs.length]; o.focus(); o.click();
    });
  });
  // groupes de choix (âge, temps pour s'endormir, AM/PM) : clic, ou flèches qui passent au choix voisin
  function groupe(sel, attr, choisir) {
    var bs = $$(sel);
    bs.forEach(function (b, i) {
      b.addEventListener('click', function () { choisir(b.getAttribute(attr)); rendre(true); });
      b.addEventListener('keydown', function (e) {
        var s = (e.key === 'ArrowRight' || e.key === 'ArrowDown') ? 1 : (e.key === 'ArrowLeft' || e.key === 'ArrowUp') ? -1 : 0;
        if (!s) return;
        e.preventDefault(); var o = bs[(i + s + bs.length) % bs.length]; o.focus(); o.click();
      });
    });
  }
  groupe('[data-age]', 'data-age', function (v) { if (AG[v]) { S.age = v; S.n = null; } });
  groupe('[data-lat]', 'data-lat', function (v) { if (LAT.indexOf(+v) >= 0) S.lat = +v; });
  groupe('[data-ap]', 'data-ap', function (v) { var t = tps(), pm = t >= 720; if ((v === 'pm') !== pm) fixe(t + (pm ? -720 : 720)); });
  cartes.forEach(function (b) { b.addEventListener('click', function () { S.n = +b.getAttribute('data-n'); rendre(true); }); });
  // rappel chaque soir : un fichier d'agenda fait ici, ouvert par l'agenda du téléphone ou de l'ordinateur
  function texteIcs(s) { return String(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
  function plie(l) {   // lignes de 75 octets au plus (RFC 5545), sans couper un caractère
    var out = '', n = 0, enc = window.TextEncoder ? new TextEncoder() : null;
    Array.from(l).forEach(function (ch) {
      var b = enc ? enc.encode(ch).length : (ch.charCodeAt(0) < 128 ? 1 : 3);
      if (n + b > 74) { out += '\r\n '; n = 1; }
      out += ch; n += b;
    });
    return out;
  }
  function rappel() {
    if (!cur) return;
    var lit = S.mode === 'lever' ? cur.cou : S.coucher, r = mod(lit - 15), d = new Date();
    var c = new Date(d.getFullYear(), d.getMonth(), d.getDate(), Math.floor(r / 60), r % 60, 0);
    if (c <= d) c.setDate(c.getDate() + 1);   // déjà passé aujourd'hui : à partir de demain
    var f8 = function (x) { return x.getFullYear() + pad(x.getMonth() + 1) + pad(x.getDate()) + 'T' + pad(x.getHours()) + pad(x.getMinutes()) + '00'; };
    var z = d.toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
    var titre = tpl(X.rappel_titre, { h: heure(lit) }), url = location.origin + location.pathname;
    var resume = tpl(S.mode === 'lever' ? X.resume_lever : X.resume_coucher,
      { t: heure(tps()), c: heure(S.mode === 'lever' ? cur.cou : cur.rev), n: cur.n, d: duree(cur.d) });
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MeditaDream//Calculateur de sommeil//' + LG.toUpperCase(), 'CALSCALE:GREGORIAN',
      'BEGIN:VEVENT', 'UID:' + Date.now().toString(36) + Math.random().toString(36).slice(2, 10) + '@meditadream.com', 'DTSTAMP:' + z,
      'DTSTART:' + f8(c), 'DURATION:PT15M', 'RRULE:FREQ=DAILY', 'SUMMARY:' + texteIcs(titre),
      'DESCRIPTION:' + texteIcs(resume + '\n' + url), 'URL:' + url, 'TRANSP:TRANSPARENT',
      'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + texteIcs(titre), 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT', 'END:VCALENDAR'];
    var ics = L.map(plie).join('\r\n') + '\r\n';
    var u = URL.createObjectURL(new Blob([ics], { type: 'text/calendar;charset=utf-8' }));
    var a = document.createElement('a'); a.href = u; a.download = (X.rappel_fichier || 'rappel') + '.ics'; a.hidden = true;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(u); }, 15000);
    if (rapP) { rapP.textContent = ''; setTimeout(function () { rapP.textContent = tpl(X.rappel_ok, { r: heure(r) }); }, 60); }
  }
  if (rapB) rapB.addEventListener('click', rappel);
  if (now) now.addEventListener('click', function () { S.coucher = maintenant(); rendre(true); });
  // liens de la page qui règlent l'outil
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-ot]'); if (!a) return;
    var v = a.getAttribute('data-ot') || '', m = v.match(/^(lever|coucher)-(\d{2})(\d{2})$/);
    if (m) { S.mode = m[1]; fixe(+m[2] * 60 + +m[3]); }
    else if (v === 'coucher-maintenant') { S.mode = 'coucher'; S.coucher = maintenant(); }
    else return;
    S.n = null; rendre(true);
  });
  rendre(false);
})();
