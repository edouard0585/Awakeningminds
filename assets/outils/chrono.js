/* MeditaDream · chronomètre en ligne (11-12-2026). Dépend de commun.js (window.MDO).
   Le temps se calcule depuis l'heure de départ : il reste juste si l'onglet dort ou si l'écran se verrouille, et l'état est
   gardé (mdo_chrono_etat) : fermer la page ne perd rien. Anneau : un tour par minute ; l'arc se dessine une minute et
   s'efface la suivante. Cloche facultative toutes les N minutes, programmée sur l'horloge audio jusqu'à 150 s à l'avance
   (un onglet en arrière-plan n'a plus que des minuteries lentes). Journal de méditation local (mdo_chrono_journal) : chaque
   séance terminée, de 1 min à 6 h. Raccourcis : Espace, L (tour), R (zéro, en pause), F (plein écran).
   Mesure : MDO.mesure('debut' | 'fin' | 'plein', …). */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.ch'); if (!root) return;
  var C = M.D.chrono || {};
  var lang = (document.documentElement.getAttribute('lang') || 'fr').slice(0, 2);
  var SEP = M.t('sep'), MOINS = '−';
  var $ = function (s) { return root.querySelector(s); };
  var el = {
    g: $('.ch-g'), arc: $('.ch-arc'), perle: $('.ch-perle'), etat: $('.ch-etat'), hms: $('.ch-hms'), cs: $('.ch-cs'), sous: $('.ch-sous'),
    go: $('.ch-go'), goL: $('.ch-go .ch-bl'), gauche: $('.ch-gauche'), gaucheL: $('.ch-gauche .ch-bl'), stop: $('.ch-stop'), pl: $('.ch-pl'),
    tours: $('.ch-tours'), tbody: $('.ch-tours tbody'),
    fin: $('.ch-fin'), finD: $('.ch-fin-d'), finC: $('.ch-fin-c'), nouv: $('.ch-nouv'), noter1: $('.ch-noter1'), part: $('.ch-part'), fermer: $('.ch-fermer'),
    sonf: $('.ch-sonf'), noter: $('.ch-noter'),
    j: $('.ch-j'), jt: $('.ch-jt'), jb: $('.ch-jb'), jvide: $('.ch-jvide'), jl: $('.ch-jl'), jtout: $('.ch-jtout'), jeff: $('.ch-jeff'),
    jconf: $('.ch-jconf'), jconfP: $('.ch-jconf p'), joui: $('.ch-joui'), jnon: $('.ch-jnon'),
    dire: $('.ch-dire')
  };
  var CROIX = el.jl.getAttribute('data-x') || '×';
  var titre0 = document.title;
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var p2 = function (n) { return (n < 10 ? '0' : '') + n; };

  // ───── réglages, journal, état gardés ─────
  var reg = M.lit('chrono', {}) || {};
  if ((C.cloches || []).indexOf(reg.c) < 0) reg.c = 0;
  if ((C.sons || []).indexOf(reg.s) < 0) reg.s = (C.sons || ['bol'])[0];
  if (typeof reg.j !== 'boolean') reg.j = true;
  var J = M.lit('chrono_journal', []);
  J = Array.isArray(J) ? J.filter(function (e) { return e && e.d > 0 && e.s > 0; }) : [];
  var etat = 'repos', debut = 0, cumul = 0, tours = [];
  var E0 = M.lit('chrono_etat', null);
  if (E0 && (E0.e === 'cours' || E0.e === 'pause')) {
    etat = E0.e; debut = +E0.b || 0; cumul = +E0.c || 0;
    tours = Array.isArray(E0.t) ? E0.t.filter(function (x) { return typeof x === 'number' && x > 0; }) : [];
    var x0 = ecoule(); if (!(x0 >= 0 && x0 < 864e5)) { etat = 'repos'; debut = cumul = 0; tours = []; }   // plus d'un jour : oublié
  }
  function ecoule() { return Math.max(0, cumul + (etat === 'cours' ? Date.now() - debut : 0)); }
  function sauve() { M.garde('chrono_etat', etat === 'repos' ? null : { e: etat, b: debut, c: cumul, t: tours }); }
  function gardeReg() { M.garde('chrono', reg); }

  // ───── formats ─────
  function fmt(ms) {   // 1:02,45 · 1:02:03,45
    var s = Math.floor(ms / 1000), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return (h ? h + ':' + p2(m) + ':' + p2(x) : m + ':' + p2(x)) + SEP + p2(Math.floor(ms / 10) % 100);
  }
  function ecart(d) {  // +0,52 · −1:02,10
    var a = Math.abs(d), s = Math.floor(a / 1000);
    return (d < 0 ? MOINS : '+') + (s < 60 ? s + SEP + p2(Math.floor(a / 10) % 100) : fmt(a));
  }
  function duree(s, precis) {   // 45 s · 12 min · 12 min 30 s · 1 h 05
    s = Math.round(s);
    if (s < 60) return M.t('d_s', { s: s });
    if (s < 3600 && (!precis || !(s % 60))) return M.t('d_m0', { m: Math.round(s / 60) });
    if (s < 3600) return M.t('d_m', { m: Math.floor(s / 60), s: s % 60 });
    var m = Math.round(s / 60);
    return M.t('d_h', { h: Math.floor(m / 60), m: p2(m % 60) });
  }

  // ───── affichage du cadran ─────
  var vu = { hms: '', cs: '', sous: null, h: null };
  function dessine() {
    var ms = ecoule(), s = Math.floor(ms / 1000), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    var hms = h ? h + ':' + p2(m) + ':' + p2(x) : p2(m) + ':' + p2(x);
    if (hms !== vu.hms) { el.hms.textContent = hms; vu.hms = hms; }
    var cs = SEP + p2(Math.floor(ms / 10) % 100);
    if (cs !== vu.cs) { el.cs.textContent = cs; vu.cs = cs; }
    if (!!h !== vu.h) { vu.h = !!h; root.classList.toggle('ch-h', !!h); }
    var f = etat === 'repos' ? 0 : (ms % 60000) / 60000, impaire = etat !== 'repos' && Math.floor(ms / 60000) % 2 === 1;
    el.arc.setAttribute('stroke-dasharray', ((impaire ? 1 - f : f) * 1000).toFixed(1) + ' 1000');
    el.arc.setAttribute('stroke-dashoffset', impaire ? (-f * 1000).toFixed(1) : '0');
    el.perle.setAttribute('transform', 'rotate(' + (f * 360).toFixed(2) + ' 100 100)');
    var sous = tours.length ? M.t('tour_n', { n: tours.length + 1 }) + ' · ' + fmt(ms - tours[tours.length - 1]) : '';
    if (sous !== vu.sous) { el.sous.textContent = sous; el.sous.hidden = !sous; vu.sous = sous; }
  }
  var raf = 0;
  function boucle() { raf = 0; dessine(); if (etat === 'cours' && !M.reduit) raf = requestAnimationFrame(boucle); }
  function anime() { if (!raf && !M.reduit) raf = requestAnimationFrame(boucle); }

  // ───── cloche (horloge audio) ─────
  var ouvert = false, prevues = {}, sources = [];
  function urlCloche() { return M.base + 'gongs/' + reg.s + '.mp3'; }
  function annule() {
    sources.forEach(function (p) { if (p && p.then) p.then(function (x) { if (x && x.source) { try { x.source.stop(); } catch (e) {} } }); });
    sources = []; prevues = {};
  }
  function cloches() {
    if (etat !== 'cours' || !reg.c || !ouvert) return;
    var c = M.ac(); if (!c || c.state !== 'running') return;
    var pas = reg.c * 60000, ms = ecoule();
    for (var k = Math.floor(ms / pas) + 1; k * pas <= ms + 150000; k++) {
      if (prevues[k]) continue;
      prevues[k] = 1;
      sources.push(M.son(urlCloche(), { gain: reg.s === 'gong' ? 0.72 : 0.62, quand: c.currentTime + (k * pas - ms) / 1000 }));
    }
    if (sources.length > 30) sources = sources.slice(-12);   // les plus anciennes ont sonné depuis longtemps
  }
  function ouvre() { if (ouvert) return; ouvert = true; M.debloque(); setTimeout(cloches, 60); }
  ['pointerdown', 'keydown', 'touchend'].forEach(function (ev) { document.addEventListener(ev, ouvre, { passive: true }); });

  // ───── titre de l'onglet, cloches à venir ─────
  var tic = 0;
  function tique() {
    document.title = etat === 'repos' ? titre0 : M.horloge(Math.floor(ecoule() / 1000)) + ' · ' + titre0;
    if (M.reduit) dessine();
    cloches();
  }
  function lanceTic() { clearInterval(tic); tic = setInterval(tique, 250); tique(); }

  // ───── commandes ─────
  var mesure = false;
  function dire(t) { el.dire.textContent = ''; setTimeout(function () { el.dire.textContent = t; }, 60); }
  function maj() {
    root.setAttribute('data-etat', etat);
    el.etat.textContent = M.t(etat === 'cours' ? 'etat_cours' : etat === 'pause' ? 'etat_pause' : 'etat_pret');
    el.goL.textContent = M.t(etat === 'cours' ? 'pauser' : etat === 'pause' ? 'reprendre' : 'demarrer');
    el.gauche.disabled = etat === 'repos';
    el.gaucheL.textContent = M.t(etat === 'pause' ? 'zero' : 'tour');
    if (etat === 'pause') el.gauche.setAttribute('aria-label', M.t('zero_a')); else el.gauche.removeAttribute('aria-label');
    el.stop.disabled = etat === 'repos';
  }
  function go() {
    if (etat === 'cours') { pause(); return; }
    ouvre(); M.debloque();
    if (reg.c) M.prepare([urlCloche()]);
    cacheFin();
    if (etat === 'repos') {
      cumul = 0; tours = []; rendTours();
      if (!mesure) { mesure = true; M.mesure('debut', { cloche: reg.c }); }
    }
    dire(M.t(etat === 'repos' ? 'dire_debut' : 'reprendre'));
    etat = 'cours'; debut = Date.now();
    sauve(); maj(); anime(); lanceTic(); M.eveil(true);
  }
  function pause() {
    if (etat !== 'cours') return;
    cumul = ecoule(); etat = 'pause';
    annule(); clearInterval(tic); tique(); sauve(); maj(); dessine(); M.eveil(false);
    dire(M.t('dire_pause', { t: M.horloge(Math.floor(cumul / 1000)) }));
  }
  function zero() {
    if (etat !== 'pause') return;
    etat = 'repos'; cumul = 0; tours = [];
    annule(); clearInterval(tic); tique(); sauve(); maj(); dessine(); rendTours();
    dire(M.t('dire_zero'));
  }
  function tour() {
    if (etat !== 'cours') return;
    var ms = ecoule(), avant = tours.length ? tours[tours.length - 1] : 0;
    if (ms - avant < 250) return;   // double frappe
    tours.push(ms); sauve(); rendTours(); dessine();
    dire(M.t('dire_tour', { n: tours.length, t: fmt(ms - avant) }));
  }
  function termine() {
    if (etat === 'repos') return;
    var ms = ecoule(), s = Math.round(ms / 1000), n = tours.length;
    if (estPlein()) sortPlein();
    etat = 'repos'; cumul = 0; tours = [];
    annule(); clearInterval(tic); tique(); sauve(); maj(); dessine(); rendTours(); M.eveil(false);
    var note = reg.j ? noter(s) : false;
    montreFin({ s: s, n: n, note: note });
    M.mesure('fin', { minutes: Math.round(s / 60), tours: n, note: note ? 1 : 0 });
  }

  // ───── tours ─────
  function rendTours() {
    var n = tours.length;
    el.tours.hidden = !n;
    if (!n) { el.tbody.innerHTML = ''; return; }
    var d = tours.map(function (t, i) { return t - (i ? tours[i - 1] : 0); });
    var mi = Math.min.apply(null, d), ma = Math.max.apply(null, d), h = '';
    for (var i = n - 1; i >= 0; i--) {
      var cl = n >= 3 && mi !== ma ? (d[i] === mi ? 'rapide' : d[i] === ma ? 'lent' : '') : '';
      h += '<tr' + (cl ? ' class="ch-' + cl + '"' : '') + '><th scope="row">' + (i + 1) + '</th><td>'
        + (cl ? '<em>' + esc(M.t(cl)) + '</em>' : '') + fmt(d[i])
        + (i ? '<small class="' + (d[i] <= d[i - 1] ? 'moins' : 'plus') + '">' + ecart(d[i] - d[i - 1]) + '</small>' : '<small></small>')
        + '</td><td>' + fmt(tours[i]) + '</td></tr>';
    }
    el.tbody.innerHTML = h;
  }

  // ───── journal de méditation ─────
  var fCourt = new Intl.DateTimeFormat(lang, { weekday: 'narrow' });
  var fLong = new Intl.DateTimeFormat(lang, { weekday: 'long', day: 'numeric', month: 'long' });
  var fDate = new Intl.DateTimeFormat(lang, { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
  var tout = false, conf = false;
  function minuit(t) { var d = new Date(t); d.setHours(0, 0, 0, 0); return d.getTime(); }
  function semaine() {   // les 7 derniers jours, aujourd'hui compris
    var auj = new Date(minuit(Date.now())), js = [], n = 0, s = 0;
    for (var i = 6; i >= 0; i--) { var d = new Date(auj); d.setDate(auj.getDate() - i); js.push({ t: d.getTime(), s: 0 }); }
    J.forEach(function (e) {
      var m = minuit(e.d);
      for (var k = 0; k < 7; k++) if (js[k].t === m) { js[k].s += e.s; n++; s += e.s; break; }
    });
    return { jours: js, n: n, s: s };
  }
  function noter(s) {
    if (s < 60 || s > 6 * 3600) return false;
    J.push({ d: Date.now(), s: s });
    if (J.length > 1000) J = J.slice(-1000);
    M.garde('chrono_journal', J); rendJournal();
    return true;
  }
  function rendJournal() {
    var w = semaine(), max = 0;
    w.jours.forEach(function (j) { if (j.s > max) max = j.s; });
    el.jb.innerHTML = w.jours.map(function (j, i) {
      var p = max ? Math.max(5, Math.round(j.s / max * 100)) : 0;
      return '<li class="' + (j.s ? '' : 'vide') + (i === 6 ? ' auj' : '') + '" style="--h:' + p + '%"><span class="b" aria-hidden="true"></span>'
        + '<span class="l" aria-hidden="true">' + esc(fCourt.format(j.t)) + '</span>'
        + '<span class="ot-sr">' + esc(M.t('j_jour', { j: fLong.format(j.t), t: j.s ? duree(j.s) : '0' })) + '</span></li>';
    }).join('');
    el.jvide.hidden = !!J.length;
    el.jt.hidden = !J.length;
    el.jt.textContent = w.n ? M.t(w.n === 1 ? 'j_total1' : 'j_total', { t: duree(w.s), n: w.n }) : M.t('j_rien7');
    var idx = []; for (var i = J.length - 1; i >= 0 && idx.length < (tout ? 60 : 4); i--) idx.push(i);
    el.jl.innerHTML = idx.map(function (i) {
      return '<li><span>' + esc(fDate.format(J[i].d)) + '</span><b>' + esc(duree(J[i].s)) + '</b>'
        + '<button type="button" class="ch-jx" data-i="' + i + '" aria-label="' + esc(M.t('j_suppr')) + '" title="' + esc(M.t('j_suppr')) + '">' + CROIX + '</button></li>';
    }).join('');
    el.jtout.hidden = J.length <= 4 || conf;
    el.jtout.textContent = M.t(tout ? 'j_moins' : 'j_tout');
    el.jeff.hidden = !J.length || conf;
    el.jconf.hidden = !conf;
    if (conf) el.jconfP.textContent = M.t('j_confirme', { n: J.length });
  }
  el.j.addEventListener('click', function (e) {
    var b = e.target && e.target.closest && e.target.closest('button'); if (!b) return;
    if (b.classList.contains('ch-jx')) {
      var i = +b.getAttribute('data-i');
      if (J[i]) { J.splice(i, 1); M.garde('chrono_journal', J); rendJournal(); try { (el.jl.querySelector('.ch-jx') || el.j).focus(); } catch (x) {} }
    } else if (b === el.jtout) { tout = !tout; rendJournal(); }
    else if (b === el.jeff) { conf = true; rendJournal(); el.joui.focus(); }
    else if (b === el.jnon) { conf = false; rendJournal(); el.jeff.focus(); }
    else if (b === el.joui) { J = []; conf = false; tout = false; M.garde('chrono_journal', J); rendJournal(); dire(M.t('j_efface')); }
  });
  el.j.setAttribute('tabindex', '-1');

  // ───── fin de séance ─────
  var dernier = null;
  function montreFin(x) {
    dernier = x;
    el.finD.textContent = duree(x.s, true);
    var w = semaine(), puces = [];
    puces.push('<li' + (x.note ? ' class="ok"' : '') + '>' + esc(M.t(x.note ? 'fin_note' : x.s < 60 ? 'fin_court' : 'fin_pas')) + '</li>');
    if (x.n) puces.push('<li>' + esc(M.t(x.n === 1 ? 'fin_tours1' : 'fin_tours', { n: x.n })) + '</li>');
    if (w.n) puces.push('<li>' + esc(M.t('fin_semaine', { t: duree(w.s) })) + '</li>');
    el.finC.innerHTML = puces.join('');
    el.noter1.hidden = x.note || x.s < 60 || x.s > 6 * 3600;
    var pour = x.s < 600 ? 'court' : 'long';
    Array.prototype.forEach.call(el.fin.querySelectorAll('[data-pour]'), function (d) { d.hidden = d.getAttribute('data-pour') !== pour; });
    el.fin.hidden = false;
    try { el.fin.focus({ preventScroll: true }); } catch (e) {}
    var r = el.fin.getBoundingClientRect();
    if (r.top < 70 || r.top > window.innerHeight * 0.75) el.fin.scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'start' });
    dire(M.t('fin_k') + ' : ' + duree(x.s, true));
  }
  function cacheFin() { el.fin.hidden = true; }
  el.nouv.addEventListener('click', function () { cacheFin(); go(); try { el.go.focus({ preventScroll: true }); } catch (e) {} });
  el.fermer.addEventListener('click', function () { cacheFin(); try { el.go.focus({ preventScroll: true }); } catch (e) {} });
  el.noter1.addEventListener('click', function () { if (dernier && !dernier.note && noter(dernier.s)) { dernier.note = true; montreFin(dernier); } });
  el.part.addEventListener('click', function () {
    M.partage({ titre: titre0, texte: dernier ? M.t('partage_t', { t: duree(dernier.s, true) }) : '', url: location.origin + location.pathname });
  });

  // ───── plein écran (API Fullscreen, sinon plein écran de la page : iPhone) ─────
  function natif() { return document.fullscreenElement || document.webkitFullscreenElement || null; }
  function estPlein() { return !!natif() || el.g.classList.contains('ch-plein'); }
  function pseudo(on) {
    el.g.classList.toggle('ch-plein', on);
    var st = root.closest('.ot-stage'); if (st) st.style.zIndex = on ? '100' : '';   // passe devant l'en-tête collant du site
    document.documentElement.style.overflow = on ? 'hidden' : '';
    document.body.style.overflow = on ? 'hidden' : '';
    majPlein();
  }
  var attente = 0;
  function entrePlein() {
    var f = el.g.requestFullscreen || el.g.webkitRequestFullscreen;
    var ok = document.fullscreenEnabled || document.webkitFullscreenEnabled;
    if (f && ok) {
      var fini = false, repli = function () { if (!fini) { fini = true; if (!natif()) pseudo(true); } };
      try {
        var p = f.call(el.g);
        if (p && p.then) p.then(function () { fini = true; }, repli);
        clearTimeout(attente); attente = setTimeout(repli, 700);   // certains navigateurs intégrés ne répondent jamais
      } catch (e) { repli(); }
    } else pseudo(true);
    M.mesure('plein');
  }
  function sortPlein() {
    if (natif()) { var f = document.exitFullscreen || document.webkitExitFullscreen; if (f) try { f.call(document); } catch (e) {} }
    if (el.g.classList.contains('ch-plein')) pseudo(false);
  }
  function majPlein() {
    var p = estPlein();
    root.setAttribute('data-plein', p ? '1' : '0');
    el.pl.setAttribute('aria-label', M.t(p ? 'quitter_plein' : 'plein'));
    el.pl.setAttribute('title', M.t(p ? 'quitter_plein' : 'plein'));
  }
  function change() {   // le vrai plein écran a pris le relais : le repli s'efface
    if (natif()) { clearTimeout(attente); if (el.g.classList.contains('ch-plein')) pseudo(false); }
    majPlein();
  }
  document.addEventListener('fullscreenchange', change);
  document.addEventListener('webkitfullscreenchange', change);
  el.pl.addEventListener('click', function () { if (estPlein()) sortPlein(); else entrePlein(); });

  // ───── événements ─────
  el.go.addEventListener('click', go);
  el.gauche.addEventListener('click', function () { if (etat === 'pause') zero(); else tour(); });
  el.stop.addEventListener('click', termine);
  el.noter.addEventListener('click', function () {
    reg.j = !reg.j; el.noter.setAttribute('aria-checked', reg.j ? 'true' : 'false'); gardeReg();
  });
  root.addEventListener('change', function (e) {
    var x = e.target; if (!x || !x.name) return;
    if (x.name === 'ch-cl') {
      reg.c = +x.value; gardeReg(); annule(); el.sonf.disabled = !reg.c;
      if (reg.c) { ouvre(); M.prepare([urlCloche()]); }
      cloches();
    } else if (x.name === 'ch-son') {
      reg.s = x.value; gardeReg(); annule(); ouvre(); M.debloque();
      M.son(urlCloche(), { gain: 0.6 });   // on entend le son choisi
      cloches();
    }
  });
  // « ↑ Lancer le chrono » dans l'article
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[data-ot]'); if (!a) return;
    if (a.getAttribute('data-ot') === 'go' && etat !== 'cours') go();
  });
  document.addEventListener('keydown', function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
    var x = e.target;
    if (x && x.closest && x.closest('input,textarea,select,[contenteditable="true"]')) return;
    var plein = estPlein();
    if (!plein) { var r = root.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) return; }
    if (e.code === 'Space') {
      if (x && x.closest && x.closest('button,a,summary,label')) return;
      e.preventDefault(); go();
    } else if (e.code === 'KeyL') { if (etat === 'cours') { e.preventDefault(); tour(); } }
    else if (e.code === 'KeyR') { if (etat === 'pause') { e.preventDefault(); zero(); } }
    else if (e.code === 'KeyF') { e.preventDefault(); if (plein) sortPlein(); else entrePlein(); }
    else if (e.code === 'Escape' && el.g.classList.contains('ch-plein')) { pseudo(false); }
  });
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible') { dessine(); if (etat === 'cours') { anime(); M.eveil(true); } }
  });

  // ───── départ ─────
  function coche(nom, v) { var r = root.querySelector('input[name="' + nom + '"][value="' + v + '"]'); if (r) r.checked = true; }
  coche('ch-cl', reg.c); coche('ch-son', reg.s);
  el.sonf.disabled = !reg.c;
  el.noter.setAttribute('aria-checked', reg.j ? 'true' : 'false');
  maj(); rendTours(); rendJournal(); dessine(); majPlein();
  if (etat !== 'repos') tique();
  if (etat === 'cours') { anime(); lanceTic(); M.eveil(true); }
})();
