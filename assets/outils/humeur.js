/* MeditaDream · météo intérieure (11-12-2026). Dépend de commun.js (window.MDO).
   Parcours : ciel → mot → intensité → sept questions (corps, origine, énergie, nuit, entourage, temps, ce qui aide) → besoin
   → programme en trois temps (maintenant, aujourd'hui, ce soir). Chaque réponse change le bilan : voir resultat().
   Les météos notées avant le 11-12 au soir n'ont pas ces réponses (co, de, en, nu, au, tp, ai) : elles se relisent comme avant.
   Un toucher passe à l'étape suivante ; au clavier, les flèches choisissent, Entrée ou « Continuer » avance.
   Historique dans ce navigateur seulement : mdo_humeur = [{d:'2026-12-11', c:'pluie', e:'tristesse', f:6, b:'reconforter', co:'poitrine', de:'relation', en:'basse',
   nu:'courte', au:'personne', tp:'5', ai:'ecrire'}] (60 jours au plus).
   Mesure : MDO.mesure('debut' | 'fin' | 'souffle' | 'lien') ; aucune réponse (ciel, mot, besoin) n'est envoyée.
   Tour 3 (12-12) : sous la semaine du bilan, « Me le rappeler chaque soir » : un rappel chaque jour (rappel.js, RRULE:FREQ=DAILY),
   à l'heure de maintenant si c'est le soir (18 h à 22 h 30, arrondie à 5 min), sinon à 21 h. Aucune mesure de plus. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.hu[data-e]'); if (!root) return;
  var H = M.D.humeur || {}, X = H.txt || {};
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var ETAPES = H.etapes || ['ciel', 'emo', 'force', 'besoin', 'res'], NQ = ETAPES.length - 1;
  var CLES = H.cles || {}, PLUS = Object.keys(CLES).map(function (k) { return CLES[k]; });   // étape → clé du stockage (corps → co…)
  var TEINTE = { soleil: '243,200,110', eclaircies: '240,186,120', arcenciel: '206,164,240', nuages: '168,180,204',
    brouillard: '190,186,214', pluie: '118,160,226', orage: '152,118,226', vent: '130,204,190' };
  var lang = M.lang || document.documentElement.lang || 'fr';
  var S = { c: null, e: null, f: 5, b: null }, ici = 'ciel', parti = false, tPointeur = 0, suite = 0, sf = null, effT = 0, souffleB = null, preT = 0;
  function complet() { return PLUS.length > 0 && PLUS.every(function (k) { return !!S[k]; }); }
  function remplis(gab, o) { return String(gab || '').replace(/\{(\w+)\}/g, function (m, k) { return o[k] == null ? '' : o[k]; }); }
  if (M.reduit) root.classList.add('hu-fixe');
  // dans l'app, ni quiz, ni programme (Edouard, 18-12) : elle a la respiration et les défis ; 25-12 : la bulle est revenue dans l'app
  if (window.__mdApp && H.outils) ['stress', 'programme'].forEach(function (k) { delete H.outils[k]; });

  // ───────────── petits outils ─────────────
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function jour(d) { d = d || new Date(); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function numJour() { var d = new Date(); return Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate())) / 864e5); }
  function niveau(f) { return Math.max(1, Math.min(5, Math.ceil(f / 2))); }
  function ciel(k, i) { var c = (X.ciels || {})[k]; return c ? c[i || 0] : ''; }
  function dessin(k, n, f) {   // copie d'un ciel dessiné, au niveau d'intensité n (1 à 5) ; f : la note sur 10, quand on la connaît
    var tp = $('template[data-c="' + k + '"]');
    var svg = tp && tp.content && tp.content.firstElementChild ? tp.content.firstElementChild.cloneNode(true) : document.createElement('span');
    if (svg.classList) svg.classList.add('hu-n' + (n || 3));
    intensite(svg, f);
    return svg;
  }
  function niveauDe(svg, n) { if (svg && svg.classList) for (var i = 1; i <= 5; i++) svg.classList.toggle('hu-n' + i, i === n); }
  // 25-12 : chaque cran du curseur change le ciel (--hi, de 0 à 1, lu par le CSS du module) ; sans note, le dessin d'avant (.5)
  function intensite(svg, f) { if (svg && svg.style && f) svg.style.setProperty('--hi', ((Math.max(1, Math.min(10, +f)) - 1) / 9).toFixed(3)); }
  function teinte(k) { root.style.setProperty('--hu-rgb', TEINTE[k] || '240,170,70'); root.classList.remove('hu-teinte'); void root.offsetWidth; root.classList.add('hu-teinte'); }
  function dire(txt) { var d = $('.hu-dire'); d.textContent = ''; setTimeout(function () { d.textContent = txt; }, 60); }
  function histo() {
    var h = M.lit('humeur', []);
    return Array.isArray(h) ? h.filter(function (x) { return x && x.d && (X.ciels || {})[x.c] && (H.emos || {})[x.e]; }) : [];
  }
  function duJour() { var a = jour(), h = histo(); for (var i = h.length - 1; i >= 0; i--) if (h[i].d === a) return h[i]; return null; }

  // ───────────── étapes ─────────────
  function montre(cible, focus) {
    ici = cible;
    var i = ETAPES.indexOf(cible);
    $$('.hu-e[data-e]').forEach(function (x) { x.hidden = x.getAttribute('data-e') !== cible; });
    root.setAttribute('data-e', cible);
    $$('.hu-pas li').forEach(function (li, j) { li.classList.toggle('on', j <= Math.min(i, NQ - 1)); });
    $('.hu-n').textContent = i < NQ ? M.t('etape', { n: i + 1, t: NQ }) : '';
    $('.hu-ret').hidden = i === 0;
    if (cible !== 'res') arreteSouffle();
    clearTimeout(preT);   // icônes peintes de l'étape suivante chargées d'avance (12-12) : elle s'ouvre nette, sans icône qui arrive après
    preT = setTimeout(function () {
      var n = ETAPES[i + 1]; if (n) $$('.hu-e[data-e="' + n + '"] img[loading="lazy"]').forEach(function (im) { im.loading = 'eager'; });
    }, 150);
    if (focus === false) return;
    var el = $('.hu-e[data-e="' + cible + '"]');
    try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); }
    var r = root.getBoundingClientRect();
    if (r.top < 0 || r.top > window.innerHeight * 0.45) window.scrollTo({ top: Math.max(0, window.pageYOffset + r.top - 76), behavior: M.reduit ? 'auto' : 'smooth' });
  }
  function aller(v) {
    clearTimeout(suite);
    if (v === 'force') scene();
    if (v === 'res') { resultat(); montre('res'); dire(M.t('dire_res')); return; }
    montre(v);
  }
  function bouton(etape) { return $('.hu-e[data-e="' + etape + '"] .hu-suite'); }
  function pret(etape) {
    var b = bouton(etape); if (b) b.disabled = false;
    if (!parti) { parti = true; M.mesure('debut'); }
    if (Date.now() - tPointeur < 900 && b) { clearTimeout(suite); suite = setTimeout(function () { if (ici === etape) b.click(); }, M.reduit ? 140 : 420); }
  }

  // 1. le ciel
  function choisitCiel(k) {
    if (S.c === k && $('.hu-tete').firstChild) return;
    S.c = k; teinte(k);
    var tete = $('.hu-tete'); tete.innerHTML = '';
    tete.appendChild(dessin(k, 3));
    var sp = document.createElement('span'); sp.textContent = ciel(k); tete.appendChild(sp);
    rangeMots();
  }
  // 2. le mot : les mots proches du ciel d'abord, les autres derrière « Autres mots »
  function rangeMots() {
    var box = $('.hu-mots'), autres = $('.hu-mots2', box);
    if (!autres) { autres = document.createElement('div'); autres.className = 'hu-mots2'; box.appendChild(autres); }
    var sugg = (H.sugg || {})[S.c] || [], paires = {};
    $$('input[name=hu-emo]', box).forEach(function (inp) { paires[inp.value] = [inp, inp.nextElementSibling]; });
    sugg.forEach(function (k) { var p = paires[k]; if (p) { p[0].classList.add('s'); box.insertBefore(p[0], autres); box.insertBefore(p[1], autres); } });
    Object.keys(H.emos || {}).forEach(function (k) { var p = paires[k]; if (p && sugg.indexOf(k) < 0) { p[0].classList.remove('s'); autres.appendChild(p[0]); autres.appendChild(p[1]); } });
    ouvreAutres(!!(S.e && sugg.indexOf(S.e) < 0));
  }
  function ouvreAutres(oui) {
    var b = $('.hu-autres'), a = $('.hu-mots2'); if (!a) return;
    a.hidden = !oui; b.setAttribute('aria-expanded', oui ? 'true' : 'false');
    b.textContent = M.t(oui ? 'moins_mots' : 'autres_mots');
  }
  // 3. l'intensité : le ciel se charge (ou s'illumine) avec le curseur
  function scene() {
    var box = $('.hu-scene-f'); box.innerHTML = '';
    box.appendChild(dessin(S.c, niveau(S.f)));
    majForce();
  }
  function majForce() {
    var r = $('#hu-fr'); S.f = +r.value || 5;
    r.style.setProperty('--v', ((S.f - 1) / 9 * 100).toFixed(1) + '%');
    var n = niveau(S.f), mot = (X.forces || [])[n - 1] || '', txt = M.t('force_v', { n: S.f, mot: mot });
    niveauDe($('.hu-scene-f svg'), n); intensite($('.hu-scene-f svg'), S.f);
    $('.hu-fv').textContent = txt;
    r.setAttribute('aria-valuetext', txt);
  }

  // ───────────── le programme ─────────────
  var ICO = {
    now: '<path d="M3 9.5c3-3 6-3 9 0s6 3 9 0M3 15.5c3-3 6-3 9 0s6 3 9 0"/>',
    day: '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.8v2.4M12 18.8v2.4M2.8 12h2.4M18.8 12h2.4M5.5 5.5l1.7 1.7M16.8 16.8l1.7 1.7M5.5 18.5l1.7-1.7M16.8 7.2l1.7-1.7"/>',
    eve: '<path d="M19.5 14.6A8 8 0 0 1 9.4 4.5a8 8 0 1 0 10.1 10.1z"/>'
  };
  function ico(k) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + ICO[k] + '</svg>'; }
  function seances(em, be, plein) {
    var a = (em.ids || []).slice(), b = (be.ids || []).slice(), out = [], MIN = H.mins || {}, ferme = false;
    var reste = a.slice(1), dec = reste.length ? numJour() % reste.length : 0;
    reste = reste.slice(dec).concat(reste.slice(0, dec));   // une autre séance chaque jour, la plus juste reste en tête
    // 18-12 (nuit) : dans l'app, une séance encore verrouillée ne passe qu'après toutes les ouvertes de cette émotion et de ce besoin
    function ok(m) { return m && out.indexOf(m) < 0 && $('template[data-s="' + m + '"]') && (ferme || !M.seanceOuverte || M.seanceOuverte(m) !== false); }
    var cand = [a[0], reste[0], b[0], reste[1], b[1], b[2]];
    if (plein) {
      // l'énergie puis l'endroit du corps proposent chacun une séance ; une nuit courte ou agitée ouvre la soirée ;
      // le temps disponible décide de la durée de la suivante (courte, ou plus longue avec un quart d'heure)
      var ctx = ((H.energie_ids || {})[S.en] || []).concat((H.corps_ids || {})[S.co] || []);
      cand = [a[0], ctx[0], b[0], reste[0], ctx[1], reste[1], b[1], b[2]];
      ((H.nuit_ids || {})[S.nu] || []).some(function (m) { if (ok(m)) { out.push(m); return true; } return false; });
      var court = S.tp !== '15';
      cand.some(function (m) { var mn = MIN[m] && M.minutesDe(m, MIN[m]); if (ok(m) && mn && (court ? mn <= 7 : mn >= 10)) { out.push(m); return true; } return false; });
    }
    cand = cand.concat(a, b);
    function prend() { cand.forEach(function (m) { if (out.length < 3 && ok(m)) out.push(m); }); }
    prend(); ferme = true; prend();
    var ul = document.createElement('ul'); ul.className = 'ot-med';
    out.forEach(function (m) { var li = $('template[data-s="' + m + '"]').content.querySelector('li'); if (li) ul.appendChild(li.cloneNode(true)); });
    return ul;
  }
  function pourquoi() {   // deux phrases : les réponses qui ont mené à ces conseils
    var P = X.pq || {}, g = function (k, v) { return (P[k] || {})[v] || ''; };
    var etat = g('nuit', S.nu) || g('energie', S.en);
    return remplis(P.s1, { corps: g('corps', S.co), temps: g('temps', S.tp), autour: g('autour', S.au) }) + ' '
      + remplis(P.s2, { decl: g('decl', S.de), etat: etat, aide: g('aide', S.ai) });
  }
  function resultat() {
    var em = (H.emos || {})[S.e] || {}, be = (H.besoins || {})[S.b] || {}, n = niveau(S.f), plein = complet();
    var outil = S.b === 'calmer' && em.cal && H.outils[em.cal] ? em.cal : be.o, outil2 = '', outil3 = '';
    souffleB = S.b;
    if (!H.outils[outil]) outil = Object.keys(H.outils || {})[0];   // un outil que cette version n'a pas
    if (plein) {
      // ce qui aide d'habitude choisit l'outil ; une énergie débordante ne reçoit rien de tonique ; avec du monde ou dehors, rien à écouter ni à faire au sol
      var pa = (H.aide_o || {})[S.ai];
      if (pa === 'respiration' && S.b === 'energie' && H.outils.sphere) pa = 'sphere';
      if (pa && H.outils[pa]) outil = pa;
      if (S.en === 'vive') { if (outil === 'sphere') outil = 'respiration'; if (souffleB === 'energie') souffleB = 'calmer'; }
      if ((S.au === 'monde' || S.au === 'dehors') && (outil === 'sons' || outil === 'bodyscan' || outil === 'jacobson'))
        outil = S.b === 'energie' && S.en !== 'vive' && H.outils.sphere ? 'sphere' : 'respiration';
      // la suite : le programme de 7 jours sur le site, le défi de 7 jours dans l'app ; un moment lourd y reçoit un geste doux, jamais un défi
      var suite2 = H.outils.programme ? 'programme' : em.l ? (outil === 'respiration' ? 'mandala' : 'respiration') : 'defi7';
      outil2 = em.p ? suite2 : (H.decl_o || {})[S.de] || '';
      if (outil2 === outil || !H.outils[outil2]) outil2 = H.outils[suite2] ? suite2 : '';
      outil3 = (H.nuit_o || {})[S.nu] || '';
      if (!H.outils[outil3]) outil3 = '';
    }
    var T = (X.maintenant || {})[outil] || {}, cons = (X.conseils || {})[em.th] || {}, cc = cons.c || [];
    var date = new Intl.DateTimeFormat(lang, { weekday: 'long', day: 'numeric', month: 'long' }).format(new Date()).replace(/\s1(?=\s[a-zéû])/, lang === 'fr' ? ' 1er' : '$&');
    var lourd = em.l ? (S.f >= 8 ? 'lourd2' : 'lourd') : (!em.p && S.f >= 9 ? 'lourd' : '');
    var emo = (X.emos || {})[S.e] || '';
    var G = plein ? (X.gestes || {})[S.co] || {} : {}, tail = plein ? (X.autour_g || {})[S.au] || '' : '';
    var Tp = T.p || '';
    if (plein && S.tp === '1') Tp = M.t('now_1'); else if (plein && S.tp === '15') Tp += ' ' + M.t('now_15');
    var dg = plein ? ((X.decl_g || {})[S.de] || {})[em.p ? 'p' : 'n'] || '' : '', ag = plein ? (X.aide_g || {})[S.ai] || '' : '';
    var SN = plein ? (X.soir_nuit || {})[S.nu] : null, O2 = X.outil2 || {};
    var h = '<div class="hu-r-tete"><div class="hu-scene hu-scene-r"></div><div>'
      + '<p class="ot-k">' + E(M.t('res_k', { date: date })) + '</p>'
      + '<h2 class="ot-r-h">' + E(ciel(S.c)) + ' <em>· ' + E(emo) + '</em></h2>'
      + '<p class="hu-r-f">' + E(M.t('res_force', { n: S.f, mot: (X.forces || [])[n - 1] || '' })) + '</p></div></div>'
      + '<blockquote class="hu-oracle"><p>' + E((X.messages || {})[S.e] || '') + '</p><cite>' + E(M.t('oracle_cite')) + '</cite></blockquote>'
      + (lourd ? '<p class="hu-doux">' + E(M.t(lourd)) + '</p>' : '')
      + '<p class="ot-k hu-prog-t">' + E(M.t('prog_t')) + '</p>'
      + (plein ? '<p class="hu-pq"><b>' + E(M.t('pq_t')) + '</b>' + E(pourquoi()) + '</p>' : '')
      + '<ol class="hu-prog">'
      // maintenant : le geste du corps (là où l'émotion se loge), une minute de souffle ici, puis l'outil du site
      + '<li class="hu-p1"><span class="hu-num">' + ico('now') + '</span><p class="hu-pk">' + E(M.t('p_now')) + ' <span>· '
      + E(plein ? (X.temps_d || {})[S.tp] || M.t('p_now_d') : M.t('p_now_d')) + '</span></p>'
      + (G.t ? '<b class="hu-pt">' + E(G.t) + '</b><p class="hu-pp">' + E(G.p + (tail ? ' ' + tail : '')) + '</p>'
        : '<b class="hu-pt">' + E(T.t) + '</b><p class="hu-pp">' + E(Tp) + '</p>')
      + '<div class="hu-souffle"><div class="hu-scene"></div><div><p class="hu-sp" aria-live="polite">1:00</p>'
      + '<p class="hu-sa">' + E((X.souffle_aide || {})[souffleB] || '') + '</p><div class="ot-barre" aria-hidden="true"><i></i></div>'
      + '<div class="hu-pb"><button type="button" class="ot-btn hu-sb" aria-pressed="false">' + E(M.t('souffle_b')) + '</button></div></div></div>'
      + (G.t ? '<b class="hu-pt2">' + E(T.t) + '</b><p class="hu-pp">' + E(Tp) + '</p>' : '')
      + '<div class="hu-pb"><a class="ot-btn2 hu-lien" href="' + E(H.outils[outil] || '#') + '">' + E(window.__mdApp && T.b_app || T.b) + '\u00a0→</a></div></li>'
      // aujourd'hui : un geste selon l'origine de l'émotion et ce qui aide d'habitude, puis le conseil de l'Oracle pour ce thème
      + '<li><span class="hu-num">' + ico('day') + '</span><p class="hu-pk">' + E(M.t('p_day')) + ' <span>· ' + E(M.t('p_day_d')) + '</span></p>'
      + '<b class="hu-pt">' + E(cons.t || '') + '</b>'
      + (dg ? '<p class="hu-pp">' + E(dg + (ag ? ' ' + ag : '')) + '</p>' : '')
      + '<p class="hu-pp' + (dg ? ' hu-pp-o' : '') + '">' + E(cc[numJour() % Math.max(1, cc.length)] || '') + '</p>'
      + (outil2 && O2[outil2] ? '<div class="hu-pb"><a class="ot-btn2 hu-lien" href="' + E(H.outils[outil2]) + '">' + E(O2[outil2]) + '\u00a0→</a></div>' : '')
      + '</li>'
      // ce soir : trois séances de l'app (la première prépare la nuit si la dernière a été courte ou agitée)
      + '<li class="hu-p3"><span class="hu-num">' + ico('eve') + '</span><p class="hu-pk">' + E(M.t('p_eve')) + ' <span>· ' + E(M.t('p_eve_d')) + '</span></p>'
      + '<b class="hu-pt">' + E(SN ? SN.t : M.t('p_eve_t')) + '</b><p class="hu-pp">' + E(SN ? SN.p : M.t('p_eve_p', { emo: emo })) + '</p></li></ol>'
      + '<div class="hu-sem hu-sem1"></div>';
    var box = $('.hu-r-in'); box.innerHTML = h;
    $('.hu-scene-r', box).appendChild(dessin(S.c, n, S.f));
    var mini = dessin(S.c, 2); mini.classList.add('hu-fixe'); $('.hu-souffle .hu-scene', box).appendChild(mini);
    var p3 = $('.hu-p3', box);
    p3.appendChild(seances(em, be, plein));
    if (outil3 && O2[outil3]) {
      var d3 = document.createElement('div'); d3.className = 'hu-pb'; d3.style.marginTop = '12px';
      d3.innerHTML = '<a class="ot-btn2 hu-lien" href="' + E(H.outils[outil3]) + '">' + E(O2[outil3]) + '\u00a0→</a>';
      p3.appendChild(d3);
    }
    note();
    semaine($('.hu-sem1', box));
    M.mesure('fin');
  }

  // ───────────── une minute de souffle, ici ─────────────
  function souffle() {
    var box = $('.hu-souffle'); if (!box) return;
    if (sf) { arreteSouffle(); return; }
    var r = ((H.besoins || {})[souffleB || S.b] || {}).r || [4, 6], cyc = r[0] + r[1], total = Math.max(1, Math.round(60 / cyc)) * cyc;
    var btn = $('.hu-sb', box), sp = $('.hu-sp', box), bar = $('.ot-barre i', box), svg = $('.hu-scene svg', box);
    sf = { t0: Date.now(), total: total, tm: 0, iv: 0 };
    btn.textContent = M.t('souffle_stop'); btn.setAttribute('aria-pressed', 'true');
    M.eveil && M.eveil(true);
    M.mesure('souffle');
    (function phase(i) {
      if (!sf) return;
      if ((Date.now() - sf.t0) / 1000 >= total - 0.3) { finSouffle(); return; }
      var ins = i % 2 === 0, d = r[ins ? 0 : 1];
      sp.textContent = M.t(ins ? 'inspire' : 'expire');
      if (svg && !M.reduit) { svg.style.transitionDuration = d + 's'; svg.style.setProperty('--s', ins ? '1.06' : '.78'); }
      sf.tm = setTimeout(function () { phase(i + 1); }, d * 1000);
    })(0);
    sf.iv = setInterval(function () { if (sf) bar.style.width = Math.min(100, (Date.now() - sf.t0) / 10 / sf.total) + '%'; }, 250);
  }
  function remet(fin) {
    var box = $('.hu-souffle'); if (!box) return;
    var btn = $('.hu-sb', box), svg = $('.hu-scene svg', box);
    btn.textContent = M.t(fin ? 'souffle_encore' : 'souffle_b'); btn.setAttribute('aria-pressed', 'false');
    $('.hu-sp', box).textContent = fin ? M.t('souffle_fin') : '1:00';
    if (!fin) $('.ot-barre i', box).style.width = '0';
    if (svg) { svg.style.transitionDuration = '1.2s'; svg.style.removeProperty('--s'); }
  }
  function stopTimers() { if (sf) { clearTimeout(sf.tm); clearInterval(sf.iv); } sf = null; M.eveil && M.eveil(false); }
  function arreteSouffle() { if (!sf) return; stopTimers(); remet(false); }
  function finSouffle() {
    stopTimers(); remet(true);
    var bar = $('.hu-souffle .ot-barre i'); if (bar) bar.style.width = '100%';
    var li = $('.hu-p1'); if (li) li.classList.add('fait');
    dire(M.t('souffle_fin'));
  }

  // ───────────── la semaine (ce navigateur seulement) ─────────────
  function note() {
    var a = jour(), h = histo().filter(function (x) { return x.d !== a; });
    var x = { d: a, c: S.c, e: S.e, f: S.f, b: S.b };
    PLUS.forEach(function (k) { if (S[k]) x[k] = S[k]; });
    h.push(x);
    M.garde('humeur', h.slice(-60));
  }
  function semaine(box) {
    if (!box) return;
    var h = histo(), par = {}, n = 0, li = '';
    if (!h.length) { box.hidden = true; box.innerHTML = ''; return; }
    h.forEach(function (x) { par[x.d] = x; });
    var court = new Intl.DateTimeFormat(lang, { weekday: 'short' }), long = new Intl.DateTimeFormat(lang, { weekday: 'long' });
    for (var i = 6; i >= 0; i--) {
      var d = new Date(); d.setHours(12, 0, 0, 0); d.setDate(d.getDate() - i);
      var k = jour(d), x = par[k]; if (x) n++;
      li += '<li' + (i === 0 ? ' class="auj"' : '') + ' data-d="' + k + '"><span aria-hidden="true">' + E(court.format(d).replace(/\.$/, '')) + '</span>'
        + (x ? '' : '<i aria-hidden="true"></i>') + '<b class="ot-sr">' + E(M.t('jour_ciel', { jour: long.format(d), ciel: x ? ciel(x.c, 2) : M.t('vide_j') })) + '</b></li>';
    }
    box.hidden = false;
    box.innerHTML = '<div class="hu-sem-h"><p class="ot-k">' + E(M.t('semaine_t')) + '</p><span>'
      + E(n === 0 ? M.t('semaine_0') : n === 1 ? M.t('semaine_1') : M.t('semaine_n', { n: n })) + '</span></div><ol class="hu-fixe">' + li + '</ol>'
      + '<p>' + E(M.t('semaine_aide')) + ' <button type="button" class="hu-eff">' + E(M.t('effacer')) + '</button></p>';
    $$('li[data-d]', box).forEach(function (el) { var x = par[el.getAttribute('data-d')]; if (x) el.insertBefore(dessin(x.c, niveau(x.f), x.f), el.children[1]); });
    if (box.classList.contains('hu-sem1') && window.MDO_RAPPEL) {   // tour 3 : le rappel du soir, au bilan seulement
      var z = document.createElement('div'); z.className = 'hu-rap-z';
      z.innerHTML = '<button type="button" class="ot-btn2 hu-rap"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
        + 'stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/><path d="M17 3.5v3M15.5 5h3"/></svg>'
        + E(M.t('rap_b')) + '</button><p class="hu-rap-p" aria-live="polite"></p>';
      box.appendChild(z);
    }
  }
  function rappel(b) {
    var R = window.MDO_RAPPEL; if (!R || !R.ics) return;
    var d = new Date(), v = Math.round((d.getHours() * 60 + d.getMinutes()) / 5) * 5;
    if (v < 1080 || v > 1350) v = 1260;   // le soir (18 h à 22 h 30) : l'heure de maintenant ; sinon 21 h
    R.ics({ min: v, duree: 5, titre: M.t('rap_titre'), texte: M.t('rap_desc'), fichier: M.t('rap_fichier') });
    var p = b.parentNode && b.parentNode.querySelector('.hu-rap-p');
    if (p) p.textContent = M.t('rap_ok', { h: R.heure(v) });
  }
  function accueil() {   // en revenant : la météo déjà notée aujourd'hui et la semaine
    var x = duJour(), p = $('.hu-deja');
    if (x) {
      p.innerHTML = E(M.t('deja', { ciel: ciel(x.c, 2) })) + ' <button type="button" class="hu-revoir">' + E(M.t('revoir')) + '</button>';
      p.hidden = false;
    } else p.hidden = true;
    semaine($('.hu-sem0'));
  }
  function efface(b) {
    if (!effT) {   // deux touchers : on ne perd pas sa semaine par mégarde
      b.textContent = M.t('effacer_ok');
      effT = setTimeout(function () { effT = 0; $$('.hu-eff').forEach(function (x) { x.textContent = M.t('effacer'); }); }, 4000);
      return;
    }
    clearTimeout(effT); effT = 0;
    M.garde('humeur', []);
    $$('.hu-sem').forEach(function (s) { s.hidden = true; s.innerHTML = ''; });
    $('.hu-deja').hidden = true;
    M.bulle(M.t('efface'));
  }
  function revoir() {
    var x = duJour(); if (!x) return;
    S = { c: x.c, e: x.e, f: x.f || 5, b: x.b };
    coche('hu-ciel', x.c); choisitCiel(x.c); coche('hu-emo', x.e); coche('hu-besoin', x.b);
    Object.keys(CLES).forEach(function (q) {   // réponses des sept questions (absentes d'une météo d'avant le 11-12 au soir)
      var k = CLES[q], v = x[k] && $('input[name="hu-' + q + '"][value="' + x[k] + '"]');
      $$('input[name="hu-' + q + '"]').forEach(function (i) { i.checked = false; });
      if (v) { S[k] = x[k]; v.checked = true; }
      var b = bouton(q); if (b) b.disabled = !v;
    });
    $('#hu-fr').value = S.f; majForce();
    ['ciel', 'emo', 'besoin'].forEach(function (k) { var b = bouton(k); if (b) b.disabled = false; });
    parti = true; aller('res');
  }
  function coche(nom, v) { var x = $('input[name=' + nom + '][value="' + v + '"]'); if (x) x.checked = true; }
  function refaire() {
    arreteSouffle();
    S = { c: null, e: null, f: 5, b: null };
    $$('input[type=radio]').forEach(function (x) { x.checked = false; });
    ETAPES.forEach(function (k) { var b = k !== 'force' && k !== 'res' && bouton(k); if (b) b.disabled = true; });
    var r = $('#hu-fr'); r.value = 5; r.style.setProperty('--v', '44.4%');
    $('.hu-tete').innerHTML = ''; root.style.removeProperty('--hu-rgb');
    accueil(); montre('ciel');
  }

  // ───────────── événements ─────────────
  root.addEventListener('pointerdown', function () { tPointeur = Date.now(); }, true);
  function choix(t) {
    if (!t || t.type !== 'radio' || !t.checked) return;
    if (t.name === 'hu-ciel') { choisitCiel(t.value); pret('ciel'); }
    else if (t.name === 'hu-emo') { S.e = t.value; pret('emo'); }
    else if (t.name === 'hu-besoin') { S.b = t.value; pret('besoin'); }
    else if (CLES[t.name.slice(3)]) { S[CLES[t.name.slice(3)]] = t.value; pret(t.name.slice(3)); }
  }
  root.addEventListener('change', function (ev) { choix(ev.target); });
  root.addEventListener('click', function (ev) {
    var t = ev.target;
    if (t && t.type === 'radio') { if (Date.now() - tPointeur < 900) choix(t); return; }   // même choix retouché : on avance aussi
    var b = t.closest && t.closest('button'); if (!b || !root.contains(b)) return;
    if (b.classList.contains('hu-suite')) aller(b.getAttribute('data-vers'));
    else if (b.classList.contains('hu-ret')) { var i = ETAPES.indexOf(ici); if (i > 0) aller(ETAPES[i - 1]); }
    else if (b.classList.contains('hu-autres')) ouvreAutres(b.getAttribute('aria-expanded') !== 'true');
    else if (b.classList.contains('hu-sb')) souffle();
    else if (b.classList.contains('hu-partage')) M.partage({ titre: document.title, texte: M.t('partage', { ciel: ciel(S.c, 2) }) });
    else if (b.classList.contains('hu-refaire')) refaire();
    else if (b.classList.contains('hu-eff')) efface(b);
    else if (b.classList.contains('hu-revoir')) revoir();
    else if (b.classList.contains('hu-rap')) rappel(b);
  });
  root.addEventListener('keydown', function (ev) {
    var t = ev.target;
    if (ev.key === 'Enter' && t && t.type === 'radio') { ev.preventDefault(); choix(t); var b = bouton(ici); if (b && !b.disabled) b.click(); }
  });
  root.addEventListener('input', function (ev) { if (ev.target && ev.target.id === 'hu-fr') majForce(); });
  root.addEventListener('click', function (ev) { var a = ev.target.closest && ev.target.closest('a.hu-lien, .ot-med a'); if (a) M.mesure('lien', { vers: a.classList.contains('hu-lien') ? 'outil' : 'seance' }); });

  accueil();
  montre('ciel', false);
})();
