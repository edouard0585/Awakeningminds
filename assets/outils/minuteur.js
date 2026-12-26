/* MeditaDream · minuteur en ligne avec gong (08-12-2026). Dépend de commun.js (window.MDO).
   États : repos → prepare (10 s pour s'installer, si choisi) → cours ⇄ pause → fin.
   11-12 : le cadran est une montre à gousset ; ses aiguilles et son secteur doré sont animés par minuteur/montre.js,
   qui lit l'état exposé ici dans MDO.minuteur (etat, total, ecoule, duree). La montre reste visible à la fin.
   Les gongs sont programmés sur l'horloge audio (justes à la milliseconde, même si l'onglet ralentit) et annulés à la pause.
   Réglages gardés dans ce navigateur (mdo_minuteur) ; #10 dans l'adresse règle 10 minutes.
   Mesure : MDO.mesure('debut' | 'fin' | 'stop', {minutes}). */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.mi'); if (!root) return;
  var C = M.D.minuteur || {};
  var $ = function (s) { return root.querySelector(s); };
  var el = {
    temps: $('.mi-temps'), etat: $('.mi-etat'), go: $('.mi-go'), stop: $('.mi-stop'), dire: $('.mi-dire'),
    val: $('.mi-val'), moins: $('.mi-moins'), plus: $('.mi-plus'), vol: $('.mi-vol'), volr: $('.mi-volr'),
    debut: $('.mi-debut'), prep: $('.mi-prep'), fin: $('.mi-fin'), encore: $('.mi-encore'), s1: $('.mi-s1'), s2: $('.mi-s2'),
    f: root.querySelectorAll('.mi-r fieldset:not(.mi-f-fond)')
  };
  var titre0 = document.title;
  var R = M.lit('minuteur', {}) || {};
  var reg = {
    min: R.min || C.defaut || 10, gong: R.gong || 'gong', rappel: R.rappel || 0, fond: R.fond || 'aucun',
    vol: R.vol == null ? 55 : R.vol, debut: R.debut !== false, prep: R.prep !== false
  };
  var h = (location.hash || '').match(/^#(\d{1,3})$/);
  if (h && +h[1] >= 1 && +h[1] <= 180) reg.min = +h[1];

  var etat = 'repos', total = 0, restant = 0, t0 = 0, prepFin = 0, boucle = null, prevus = [], tic = null, raf = 0;
  var joues = [];   // 12-12 (revue B3) : gongs déjà partis à l'heure (départ, fin), coupés si l'horloge audio perd du temps
  var urlGong = function (n) { return M.base + 'gongs/' + n + '.mp3'; };

  function garde() { M.garde('minuteur', reg); }
  function coche(nom, v) { var x = root.querySelector('input[name=mi-' + nom + '][value="' + v + '"]'); if (x) x.checked = true; }
  function affiche(s) { el.temps.textContent = M.horloge(Math.ceil(s)); }
  function minutes(v) {
    reg.min = Math.max(1, Math.min(180, v));
    el.val.textContent = reg.min + ' ' + M.t('min');
    Array.prototype.forEach.call(root.querySelectorAll('input[name=mi-duree]'), function (x) { x.checked = +x.value === reg.min; });
    if (etat === 'repos') affiche(reg.min * 60);
    garde();
  }
  function bascule(b, v) { b.setAttribute('aria-checked', v ? 'true' : 'false'); }
  function volume() { var v = +el.volr.value; el.volr.style.setProperty('--v', v + '%'); reg.vol = v; if (boucle) boucle.volume(v / 100 * 0.9); garde(); }

  // état initial depuis les réglages gardés
  coche('gong', reg.gong); coche('rappel', reg.rappel); coche('fond', reg.fond);
  el.volr.value = reg.vol; el.volr.style.setProperty('--v', reg.vol + '%');
  el.vol.hidden = reg.fond === 'aucun';
  bascule(el.debut, reg.debut); bascule(el.prep, reg.prep);
  minutes(reg.min);

  function dire(t) { el.dire.textContent = ''; setTimeout(function () { el.dire.textContent = t; }, 60); }
  function eteins(x) {   // 12-12 : fondu de 0,3 s au lieu d'un arrêt net (une cloche coupée en plein son claquait)
    try {
      var c = x.gain.context, t = c.currentTime, g = x.gain.gain;
      if (c.state !== 'running') { x.source.stop(); return; }   // horloge audio arrêtée (app en pause) : rien ne repartira au retour
      g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0, t + 0.3);
      x.source.stop(t + 0.32);
    } catch (e) { try { x.source.stop(); } catch (e2) {} }
  }
  function annule() { prevus.forEach(function (p) { p.then(function (x) { if (x && x.source) { eteins(x); } }); }); prevus = []; }
  function programme(tol) {   // gongs de rappel et de fin sur l'horloge audio (tol, 12-12 : un rappel dépassé de moins de tol s sonne aussitôt)
    annule();
    var c = M.ac(); if (!c) return;
    var maintenant = c.currentTime;
    if (reg.rappel) {
      var pas = reg.rappel * 60, ecoule = total - restant;
      for (var k = Math.max(1, Math.floor((ecoule - (tol || 0)) / pas) + 1); k * pas < total - 1; k++) {
        prevus.push(M.son(urlGong('bol'), { gain: 0.55, quand: maintenant + Math.max(0, k * pas - ecoule) }));
      }
    }
    prevus.push(M.son(urlGong(reg.gong), { gain: 0.95, quand: maintenant + restant }));
  }
  function fond(on) {   // 12-12 : 'fin' éteint l'ambiance en 8 s (avant, 'fin' comptait comme « allumé » : elle jouait encore après « Terminé »)
    if (on && on !== 'fin' && reg.fond !== 'aucun') {
      if (!boucle) boucle = M.boucle(M.base + 'sons/' + reg.fond + '.mp3', reg.vol / 100 * 0.9);
    } else if (boucle) { boucle.stop(on === 'fin' ? 8 : 1.2); boucle = null; }
  }
  function boucleTemps() {
    var maintenant = performance.now();
    if (etat === 'prepare') {
      var r = (prepFin - maintenant) / 1000;
      affiche(Math.max(0, r));
      if (r <= 0) lance();
    } else if (etat === 'cours') {
      restant = Math.max(0, total - (maintenant - t0) / 1000);
      affiche(restant);
      document.title = M.horloge(Math.ceil(restant)) + ' · ' + titre0;
      if (restant <= 0) termine();
    }
  }
  function anime() { boucleTemps(); if (etat === 'prepare' || etat === 'cours') raf = requestAnimationFrame(anime); }
  function demarreBoucle() { cancelAnimationFrame(raf); clearInterval(tic); raf = requestAnimationFrame(anime); tic = setInterval(boucleTemps, 250); }
  function arreteBoucle() { cancelAnimationFrame(raf); clearInterval(tic); }
  function regle(on) { Array.prototype.forEach.call(el.f, function (f) { f.disabled = on; }); }
  function mode(e) {
    etat = e; root.setAttribute('data-etat', e);
    el.go.textContent = e === 'cours' || e === 'prepare' ? M.t('pauser') : e === 'pause' ? M.t('reprendre') : M.t('demarrer');
    el.stop.hidden = e === 'repos' || e === 'fin';
    el.etat.textContent = e === 'prepare' ? M.t('prepare') : e === 'cours' ? M.t('medite') : e === 'pause' ? M.t('pause') : e === 'fin' ? M.t('fin_etat') : M.t('pret');
    regle(e !== 'repos');
  }

  function depart() {
    M.debloque();
    M.prepare([urlGong(reg.gong), urlGong('bol')]);
    total = reg.min * 60; restant = total;
    M.eveil(true);
    M.mesure('debut', { minutes: reg.min });
    if (reg.prep && C.prep) {
      mode('prepare'); prepFin = performance.now() + C.prep * 1000; fond(true);
      dire(M.t('prepare')); demarreBoucle();
    } else lance();
  }
  function lance() {
    mode('cours'); t0 = performance.now() - (total - restant) * 1000;
    if (reg.debut && restant === total) joues = [M.gong(reg.gong, 0.85)];   // 12-12 (B3) : gardé, coupé si l'horloge perd du temps
    fond(true); programme(); dire(M.t('dire_debut')); demarreBoucle();
  }
  function pause() {
    arreteBoucle(); annule(); mode('pause'); M.eveil(false);   // 26-12 : en pause, l'écran est rendu au téléphone
    if (boucle) boucle.volume(0);
    document.title = M.horloge(Math.ceil(restant)) + ' · ' + titre0;
    dire(M.t('dire_pause'));
  }
  function reprend() {
    M.debloque(); M.eveil(true);
    if (boucle) boucle.volume(reg.vol / 100 * 0.9); else fond(true);
    if (restant === total) { lance(); return; }   // 18-12 (nuit) : pause pendant les 10 secondes d'installation : la séance commence, avec son gong
    mode('cours'); t0 = performance.now() - (total - restant) * 1000;
    programme(); demarreBoucle();
  }
  function stop(mesure) {
    arreteBoucle(); annule(); fond(false); M.eveil(false);
    if (mesure) M.mesure('stop', { minutes: Math.round((total - restant) / 60) });
    document.title = titre0; mode('repos'); restant = 0; affiche(reg.min * 60);
  }
  // 12-12 (revue B3) : séance finie, un gong qui n'est pas encore parti ne partira plus. Seul reste celui qui part à l'heure
  // (le gong de fin), et seulement si l'horloge audio tourne. Avant, le gong sonnait après « Terminé » au retour d'une pause.
  function finSons() {
    var c = M.ac(), ok = c && c.state === 'running', m = c ? c.currentTime : 0;
    prevus.forEach(function (p) {
      p.then(function (x) {
        if (!x || !x.source) return;
        if (ok && !(x.quand > m + 0.35)) joues.push(p); else eteins(x);
      });
    });
    prevus = [];
  }
  function termine() {
    arreteBoucle(); finSons(); fond('fin'); M.eveil(false);
    document.title = titre0; restant = 0; affiche(0);
    var S = M.lit('minuteur_stats', { n: 0, m: 0 }) || { n: 0, m: 0 };
    S.n += 1; S.m += reg.min; M.garde('minuteur_stats', S);
    el.s1.textContent = M.t('stats_seances', { n: S.n });
    el.s2.textContent = M.t('stats_minutes', { n: S.m });
    mode('fin'); el.fin.hidden = false;
    try { el.fin.focus({ preventScroll: true }); } catch (e) {}
    dire(M.t('dire_fin'));
    M.mesure('fin', { minutes: reg.min });
  }

  // 12-12 (revue B3) : au retour (app qui reprend la main, onglet rendu, son qui repart), si l'horloge audio a perdu du temps,
  // les gongs programmés partiraient en retard : retirés, comme ceux qui jouaient. Ceux à venir sont reprogrammés sur
  // l'horloge réelle. Un rappel dépassé de plus de 0,35 s est abandonné. Une séance finie ne sonne plus.
  if (M.surReprise) M.surReprise(function (x) {
    if (!x.tard) return;                          // l'horloge audio a suivi : les gongs restent à leur heure
    joues.forEach(function (p) { p.then(function (s) { if (s && s.source) eteins(s); }); }); joues = [];
    annule();
    if (etat !== 'cours') return;                 // séance finie, en pause ou en préparation
    if (!x.marche) { M.ac(); return; }            // le son repart (s'il le peut) : un nouvel appel suivra
    boucleTemps();                                // l'heure réelle : la séance a pu finir pendant l'absence
    if (etat === 'cours') programme(x.tol);
  });

  // état lu par la montre (minuteur/montre.js) : secondes écoulées de la séance, durée prévue
  M.minuteur = {
    etat: function () { return etat; },
    total: function () { return total; },
    duree: function () { return reg.min * 60; },
    ecoule: function () {
      if (etat === 'cours') return Math.max(0, Math.min(total, (performance.now() - t0) / 1000));
      if (etat === 'pause') return Math.max(0, total - restant);
      return etat === 'fin' ? total : 0;
    }
  };

  el.go.addEventListener('click', function () {
    if (etat === 'repos') depart();
    else if (etat === 'cours' || etat === 'prepare') { if (etat === 'prepare') { restant = total; } pause(); }
    else if (etat === 'pause') reprend();
  });
  el.stop.addEventListener('click', function () { stop(true); });
  el.encore.addEventListener('click', function () {
    el.fin.hidden = true; mode('repos'); affiche(reg.min * 60);
    try { el.go.focus({ preventScroll: true }); } catch (e) {}
  });
  el.moins.addEventListener('click', function () { minutes(reg.min - 1); });
  el.plus.addEventListener('click', function () { minutes(reg.min + 1); });
  root.addEventListener('change', function (e) {
    var x = e.target; if (!x || !x.name) return;
    if (x.name === 'mi-duree') minutes(+x.value);
    else if (x.name === 'mi-gong') { reg.gong = x.value; garde(); if (etat === 'repos') { M.debloque(); M.gong(reg.gong, 0.8); } }
    else if (x.name === 'mi-rappel') { reg.rappel = +x.value; garde(); }
    else if (x.name === 'mi-fond') {
      reg.fond = x.value; el.vol.hidden = reg.fond === 'aucun'; garde();
      if (etat === 'cours' || etat === 'prepare') { if (boucle) { boucle.stop(1.5); boucle = null; } M.debloque(); fond(true); }
    }
  });
  el.volr.addEventListener('input', volume);
  el.debut.addEventListener('click', function () { reg.debut = !reg.debut; bascule(el.debut, reg.debut); garde(); });
  el.prep.addEventListener('click', function () { reg.prep = !reg.prep; bascule(el.prep, reg.prep); garde(); });
  document.addEventListener('keydown', function (e) {
    if (e.code !== 'Space' || e.target.closest('input,button,a,textarea,select,label') || etat === 'fin') return;
    var r = root.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) return;
    e.preventDefault(); el.go.click();
  });
  // un lien « #15 » vers cette page depuis la page elle-même (boutons du texte)
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-ot]'); if (!a) return;
    var v = +a.getAttribute('data-ot'); if (v && etat === 'repos') minutes(v);
  });
})();
