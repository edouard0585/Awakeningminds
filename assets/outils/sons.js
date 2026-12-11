/* MeditaDream · bruit blanc et sons relaxants : mélangeur d'ambiances (08-12-2026). Dépend de commun.js (window.MDO).
   16 sons : 13 boucles du dépôt (MDO.boucle, assets/outils/sons/) et 3 bruits fabriqués ici en Web Audio, sans fichier :
   blanc (uniforme), rose (filtre de Paul Kellet), brun (intégration avec fuite). Tampons stéréo de 10 s, cousus par un
   fondu enchaîné à puissance constante puis joués en boucle : aucun clic.
   Niveaux : chaque son vaut -18 LUFS à plein volume (corrections mesurées dans sons.py), le curseur suit une courbe v^1,5
   et un mélange très chargé est ramené à la puissance de deux sons à fond (pas de saturation).
   Mélange partageable par l'adresse (#pluie=60,feu=40), dernier mélange gardé (mdo_sons), minuterie d'arrêt qui finit
   par un fondu de 30 s. Mesure : MDO.mesure('debut' | 'melange' | 'fin', …). */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.so'); if (!root) return;
  var C = M.D.sons || {}, T = M.D.t || {};
  var BRUITS = C.bruits || [], TOUS = BRUITS.concat(C.boucles || []);
  var NIV = C.niv || {}, ECH = C.echelle || {}, DEF = C.defaut || 60, MEL = C.melanges || {};
  var FONDU = 30;
  var $ = function (s) { return root.querySelector(s); };
  var el = {
    play: $('.so-play'), st: $('.so-st'), min: $('.so-min'), mv: $('.so-mv'), part: $('.so-part'), raz: $('.so-raz'),
    fin: $('.so-fin'), finK: $('.so-fin-k'), finT: $('.so-fin-t'), finP: $('.so-fin-p'), relance: $('.so-relance'),
    fermer: $('.so-fermer'), dire: $('.so-dire')
  };
  var tu = {};
  Array.prototype.forEach.call(root.querySelectorAll('.so-t'), function (t) {
    tu[t.getAttribute('data-s')] = { el: t, b: t.querySelector('.so-b'), r: t.querySelector('.so-v') };
  });
  var mels = root.querySelectorAll('.so-m');
  var nom = function (id) { return (T.noms || {})[id] || id; };
  var borne = function (v) { v = Math.round(+v || 0); return v < 0 ? 0 : v > 100 ? 100 : v; };
  var est = function (id) { return Object.prototype.hasOwnProperty.call(tu, id); };

  // ───── état (dernier mélange gardé, ou celui de l'adresse) ─────
  var G = M.lit('sons', {}) || {};
  var vol = {}, sel = {};
  TOUS.forEach(function (id) { vol[id] = DEF; });
  if (G.v) for (var k in G.v) if (est(k)) vol[k] = borne(G.v[k]);
  (G.s || []).forEach(function (id) { if (est(id) && vol[id] > 0) sel[id] = true; });
  var maitre = G.m == null ? (C.maitre || 80) : borne(G.m);
  var minuterie = [0, 15, 30, 60, 90].indexOf(G.t) >= 0 ? G.t : 0;
  var joue = false, h = {}, fin = 0, reste = 0, fondu = 1, debut = 0, ecoute = 0, tic = null, partage = false, mesure = false;

  function liste() { return TOUS.filter(function (id) { return sel[id]; }); }
  function chaine() { return liste().map(function (id) { return id + '=' + vol[id]; }).join(','); }
  function garde() {
    var v = {}; TOUS.forEach(function (id) { if (vol[id] !== DEF) v[id] = vol[id]; });
    M.garde('sons', { s: liste(), v: v, m: maitre, t: minuterie });
  }
  function lireAdresse() {
    var m = (location.hash || '').slice(1);
    if (!/^[a-z0-9]+=\d{1,3}(,[a-z0-9]+=\d{1,3})*$/i.test(m)) return false;
    var s = {}, n = 0;
    m.split(',').forEach(function (p) {
      var kv = p.split('='), id = kv[0].toLowerCase(), x = borne(kv[1]);
      if (est(id) && x > 0) { s[id] = x; n++; }
    });
    if (!n) return false;
    if (joue) pauseTout(0.6);
    sel = {}; for (var id in s) { sel[id] = true; vol[id] = s[id]; }
    return true;
  }
  function oublieAdresse() {   // après un changement, l'adresse ne doit plus imposer l'ancien mélange partagé
    if (partage && history.replaceState) { try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {} }
    partage = false;
  }

  // ───── bruits fabriqués (aucun fichier) ─────
  var tampons = {};
  function source(n) {
    var r = Math.random;
    if (n === 'rose') {
      var b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
      return function () {
        var w = r() * 2 - 1;
        b0 = 0.99886 * b0 + w * 0.0555179; b1 = 0.99332 * b1 + w * 0.0750759; b2 = 0.969 * b2 + w * 0.153852;
        b3 = 0.8665 * b3 + w * 0.3104856; b4 = 0.55 * b4 + w * 0.5329522; b5 = -0.7616 * b5 - w * 0.016898;
        var p = b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362; b6 = w * 0.115926;
        return p * 0.11;
      };
    }
    if (n === 'brun') { var l = 0; return function () { l = (l + 0.02 * (r() * 2 - 1)) / 1.02; return l * 3.5; }; }
    return function () { return r() * 2 - 1; };
  }
  function tampon(n, c) {
    if (tampons[n]) return tampons[n];
    var sr = c.sampleRate, N = Math.round(sr * 10), X = Math.round(sr * 0.5), b = c.createBuffer(2, N, sr), e = ECH[n] || 0.1;
    for (var ch = 0; ch < 2; ch++) {
      var d = b.getChannelData(ch), t = new Float32Array(N + X), f = source(n), i;
      for (i = 0; i < 4096; i++) f();                  // filtres mis en route avant d'écouter
      for (i = 0; i < N + X; i++) t[i] = f() * e;
      d.set(t.subarray(0, N));
      for (i = 0; i < X; i++) {                        // couture : la suite du tampon se fond dans son début
        var a = i / X * Math.PI / 2;
        d[i] = t[i] * Math.sin(a) + t[N + i] * Math.cos(a);
      }
    }
    return (tampons[n] = b);
  }
  function bruit(n, g) {
    var c = M.ac(), mort = { pret: Promise.resolve(false), volume: function () {}, stop: function () {} };
    if (!c) return mort;
    var s, v, actif = true;
    try {
      s = c.createBufferSource(); v = c.createGain();
      s.buffer = tampon(n, c); s.loop = true; v.gain.value = 0;
      s.connect(v); v.connect(c.destination);
      s.start(c.currentTime + 0.03, Math.random() * 9.4);
      v.gain.setTargetAtTime(g, c.currentTime, 0.5);
    } catch (e) { return mort; }
    return {
      pret: Promise.resolve(true),
      volume: function (x) { if (actif) v.gain.setTargetAtTime(x, c.currentTime, 0.12); },
      stop: function (f) {
        if (!actif) return; actif = false;
        f = f == null ? 1.2 : f;
        v.gain.cancelScheduledValues(c.currentTime);
        v.gain.setTargetAtTime(0, c.currentTime, Math.max(0.02, f / 4));
        setTimeout(function () { try { s.stop(); } catch (e) {} try { v.disconnect(); } catch (e) {} }, f * 1000 + 300);
      }
    };
  }

  // ───── niveaux ─────
  function courbe(v) { return Math.pow(borne(v) / 100, 1.5); }
  function facteur() {
    var P = 0; for (var id in sel) { var a = courbe(vol[id]); P += a * a; }
    return (P > 2 ? Math.sqrt(2 / P) : 1) * courbe(maitre) * fondu;
  }
  function gain(id, k) { return courbe(vol[id]) * k * (BRUITS.indexOf(id) >= 0 ? 1 : Math.pow(10, (NIV[id] || 0) / 20)); }
  function applique() { var k = facteur(); for (var id in h) h[id].volume(gain(id, k)); }
  function lance(id) {
    if (h[id]) return;
    var g = gain(id, facteur());
    var x = BRUITS.indexOf(id) >= 0 ? bruit(id, g) : M.boucle(M.base + 'sons/' + id + '.mp3', g);
    h[id] = x;
    var t = tu[id]; if (t) t.el.classList.add('charge');
    x.pret.then(function (ok) {
      if (t) t.el.classList.remove('charge');
      if (!ok && h[id] === x) {   // fichier introuvable ou réseau coupé
        delete h[id]; delete sel[id]; rendu(); garde(); M.bulle(M.t('erreur'));
        if (!liste().length && joue) pauseTout();
      }
    });
  }
  function coupe(id, f) { if (h[id]) { h[id].stop(f); delete h[id]; } }

  // ───── lecture, pause, minuterie ─────
  function joueTout() {
    if (!liste().length) return;
    M.debloque();
    joue = true; debut = Date.now(); fondu = 1;
    if (minuterie) { fin = Date.now() + (reste || minuterie * 60000); reste = 0; }
    for (var id in sel) lance(id);
    applique(); cache(); rendu(); horloge();
    clearInterval(tic); tic = setInterval(horloge, 250);
    if (!mesure) { mesure = true; M.mesure('debut', { sons: liste().length }); }
  }
  function pauseTout(f) {
    if (!joue) return;
    joue = false; ecoute += Date.now() - debut;
    for (var id in h) coupe(id, f == null ? 0.8 : f);
    if (fin) { reste = fondu < 1 ? 0 : Math.max(0, fin - Date.now()); fin = 0; }
    fondu = 1; clearInterval(tic); el.min.hidden = true; rendu();
  }
  function horloge() {
    if (!joue || !fin) { el.min.hidden = true; return; }
    var r = fin - Date.now();
    el.min.hidden = false;
    el.min.textContent = r > FONDU * 1000 ? M.t('arret_dans', { t: M.horloge(Math.ceil(r / 1000)) }) : M.t('fondu');
    if (r <= FONDU * 1000) { fondu = Math.pow(Math.max(0, r / (FONDU * 1000)), 1.6); applique(); }
    if (r <= 0) termine();
  }
  function termine() {
    var m = Math.max(1, Math.round((ecoute + Date.now() - debut) / 60000));
    pauseTout(0.3); reste = 0;
    montre(M.t('fin_k'), M.t('fin_t'), m);
    M.mesure('fin', { minutes: m, via: 'minuterie' });
  }
  function duree(m) {
    if (m < 60) return M.t('duree_m', { m: m });
    var r = m % 60;
    return M.t(r ? 'duree_hm' : 'duree_h', { h: Math.floor(m / 60), m: (r < 10 ? '0' : '') + r });
  }
  function montre(k, t, m) {
    el.finK.textContent = k; el.finT.textContent = t;
    el.finP.textContent = M.t('ecoute_de', { t: duree(m) });
    el.fin.hidden = false; ecoute = 0;
    try { el.fin.focus({ preventScroll: true }); } catch (e) {}
    var r = el.fin.getBoundingClientRect();
    if (r.top < 0 || r.top > window.innerHeight * 0.8) el.fin.scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'center' });
    dire(t);
  }
  function cache() { el.fin.hidden = true; }

  // ───── affichage ─────
  function dire(t) { el.dire.textContent = ''; setTimeout(function () { el.dire.textContent = t; }, 60); }
  function rendu() {
    var n = liste().length;
    TOUS.forEach(function (id) {
      var t = tu[id]; if (!t) return;
      var on = !!sel[id];
      t.el.classList.toggle('on', on);
      t.b.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (+t.r.value !== vol[id]) t.r.value = vol[id];
      t.r.style.setProperty('--v', vol[id] + '%');
      t.r.setAttribute('aria-valuetext', vol[id] + ' %');
      t.el.style.setProperty('--niv', on ? (vol[id] / 100).toFixed(2) : '0');
    });
    root.setAttribute('data-joue', joue ? '1' : '0');
    root.setAttribute('data-attend', !joue && n ? '1' : '0');
    el.play.disabled = !n;
    el.play.setAttribute('aria-label', joue ? M.t('pauser') : M.t('ecouter'));
    el.st.textContent = !n ? M.t('st_vide')
      : joue ? M.t(n === 1 ? 'st_joue1' : 'st_joue', { n: n })
      : partage ? M.t('st_partage')
      : debut ? M.t('st_pause')
      : M.t(n === 1 ? 'st_pret1' : 'st_pret', { n: n });
    el.part.disabled = !n; el.raz.disabled = !n;
    Array.prototype.forEach.call(mels, function (b) {
      var mx = MEL[b.getAttribute('data-m')] || {};
      var s = Object.keys(mx).filter(function (id) { return est(id); });
      var meme = s.length && s.length === n && s.every(function (id) { return sel[id] && vol[id] === mx[id]; });
      b.setAttribute('aria-pressed', meme ? 'true' : 'false');
    });
  }

  // ───── actions ─────
  function bascule(id) {
    M.debloque(); oublieAdresse();
    if (sel[id]) {
      delete sel[id]; coupe(id);
      if (!liste().length) pauseTout(); else applique();
      dire(M.t('eteint', { s: nom(id) }));
    } else {
      sel[id] = true; if (vol[id] < 5) vol[id] = DEF;
      if (joue) { lance(id); applique(); } else joueTout();
      dire(M.t('allume', { s: nom(id) }));
    }
    rendu(); garde();
  }
  function choisit(mid) {
    var mx = MEL[mid]; if (!mx) return;
    M.debloque(); oublieAdresse();
    var nouv = {};
    for (var id in mx) if (est(id)) { nouv[id] = true; vol[id] = borne(mx[id]); }
    for (var x in h) if (!nouv[x]) coupe(x, 1.5);
    sel = nouv;
    if (joue) { for (var y in sel) lance(y); applique(); } else joueTout();
    rendu(); garde();
    dire(M.t('dire_melange', { m: (T.melanges || {})[mid] || mid }));
    M.mesure('melange', { nom: mid });
  }

  function seul(id) {   // « Écouter le bruit brun » dans l'article : ce son seul
    M.debloque(); oublieAdresse();
    for (var x in h) if (x !== id) coupe(x, 1.2);
    sel = {}; sel[id] = true; if (vol[id] < 5) vol[id] = DEF;
    if (joue) { lance(id); applique(); } else joueTout();
    rendu(); garde();
    dire(M.t('allume', { s: nom(id) }));
  }

  Object.keys(tu).forEach(function (id) {
    var t = tu[id];
    t.b.addEventListener('click', function () { bascule(id); });
    t.r.addEventListener('input', function () {
      var v = borne(t.r.value); vol[id] = v; oublieAdresse();
      if (!sel[id] && v > 0) {
        sel[id] = true; M.debloque();
        if (joue) lance(id); else joueTout();
      } else if (sel[id] && v === 0) {
        delete sel[id]; coupe(id);
        if (!liste().length) pauseTout();
      }
      applique(); rendu();
    });
    t.r.addEventListener('change', garde);
  });
  Array.prototype.forEach.call(mels, function (b) { b.addEventListener('click', function () { choisit(b.getAttribute('data-m')); }); });
  el.play.addEventListener('click', function () {
    if (joue) {
      var m = Math.round((ecoute + Date.now() - debut) / 60000);
      pauseTout();
      if (m >= 10) { montre(M.t('pause_k'), M.t('pause_t'), m); M.mesure('fin', { minutes: m, via: 'pause' }); }
    } else joueTout();
  });
  el.mv.addEventListener('input', function () { maitre = borne(el.mv.value); el.mv.style.setProperty('--v', maitre + '%'); applique(); });
  el.mv.addEventListener('change', garde);
  root.addEventListener('change', function (e) {
    var x = e.target; if (!x || x.name !== 'so-min') return;
    minuterie = +x.value; reste = 0; fondu = 1;
    fin = joue && minuterie ? Date.now() + minuterie * 60000 : 0;
    applique(); horloge(); garde();
  });
  el.raz.addEventListener('click', function () {
    oublieAdresse(); pauseTout(0.6); sel = {}; reste = 0; cache(); rendu(); garde();
  });
  el.part.addEventListener('click', function () {
    var ids = liste(); if (!ids.length) return;
    M.partage({ titre: document.title, texte: M.t('partage_t', { liste: ids.map(nom).join(', ') }), url: location.origin + location.pathname + '#' + chaine() });
  });
  el.relance.addEventListener('click', function () { joueTout(); });
  // boutons de l'article (« ↑ Écouter… ») : une ambiance toute prête ou un son seul, puis l'outil
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[data-ot]'); if (!a) return;
    var v = a.getAttribute('data-ot');
    if (MEL[v]) choisit(v); else if (est(v)) seul(v);
  });
  el.fermer.addEventListener('click', function () { cache(); try { el.play.focus({ preventScroll: true }); } catch (e) {} });
  // l'iPhone n'ouvre le son que dans un geste : le premier toucher de l'outil le débloque (un curseur glissé suffit)
  var ouvert = false;
  ['pointerdown', 'touchend', 'keydown'].forEach(function (ev) {
    root.addEventListener(ev, function () { if (!ouvert) { ouvert = true; M.debloque(); } }, { passive: true });
  });
  document.addEventListener('keydown', function (e) {
    if (e.code !== 'Space' || e.ctrlKey || e.metaKey || e.altKey) return;
    var x = e.target; if (x && x.closest && x.closest('input,button,a,textarea,select,label,summary')) return;
    var r = root.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) return;
    if (!liste().length) return;
    e.preventDefault(); el.play.click();
  });
  window.addEventListener('hashchange', function () {
    if (lireAdresse()) { partage = true; cache(); rendu(); garde(); }
  });

  // ───── départ ─────
  if (lireAdresse()) partage = true;
  el.mv.value = maitre; el.mv.style.setProperty('--v', maitre + '%');
  var r0 = root.querySelector('input[name=so-min][value="' + minuterie + '"]'); if (r0) r0.checked = true;
  rendu();
})();
