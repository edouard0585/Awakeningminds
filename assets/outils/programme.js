/* MeditaDream · programme de méditation sur 7 jours (11-12-2026). Dépend de commun.js (window.MDO).
   Les séances candidates sont écrites dans la page (template[data-pg-t], format de c.seances, avec durée, niveau et moment
   conseillé) ; ce fichier en choisit sept, une par jour : jamais deux fois la même, chacune proche d'un temps visé qui
   monte de 60 % à 100 % du temps choisi, dans l'ordre de l'intention (de la plus douce à la plus profonde), sans séance
   avancée pour qui débute, rien pour s'endormir le matin. Le même choix donne toujours le même plan : l'adresse #pg=…
   le refait à l'identique. « Fait » remplit une lune (MDO.garde, clé « programme »). Le fichier d'agenda (.ics) est
   construit ici, dans le navigateur : sept rendez-vous, un rappel doux à l'heure choisie. Rien n'est envoyé ailleurs.
   11-12 (soir) : douze questions posées une par une. Les sept nouvelles (frein, lieu, posture, voix, sons, sommeil, jour 7)
   voyagent dans l'adresse en sept chiffres de plus (calme-10-0-soir-1900-2013120) et changent le plan : séances préférées ou
   écartées, séance du jour 7, mini-pratiques, suite de la séance, conseil du jour, lignes « pourquoi ce plan ». Un plan
   d'avant (cinq champs) se relit et se redessine exactement comme avant.
   12-12 (tour 3) : l'adresse peut aussi s'écrire #pg-… (le test méditation l'envoie ainsi : l'app ne laisse passer une
   ancre que faite de lettres, de chiffres et de tirets).
   12-12 (tour 3) : « Et après le jour 7 ? » sous les sept jours : une deuxième semaine (#pg-… du même plan, un temps de
   plus, ou au temps le plus long un niveau de plus) et le défi de 21 jours du thème voisin (#calme-21-10). « Continuer sur
   un autre appareil » : #pg-<plan>-r<aaaammjj>f<jours faits, sept 0 ou 1> ; à l'ouverture, ce lien reprend le plan, sa date
   et ses jours faits (ajoutés à ceux déjà gardés pour le même plan et la même date), puis l'adresse redevient #pg=<plan>.
   Partage du téléphone (ou de l'app), sinon lien copié ; aucune mesure d'audience pour ces deux ajouts.
   18-12 (soir, relecture) : la pastille « aujourd'hui » suit le jour quand la page reste ouverte (aujourdhui). */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = (M.D || {}).pg || {};
  var pg = document.querySelector('.pg'); if (!pg || !D.pools) return;
  var form = pg.querySelector('[data-pg-form]'), vue = pg.querySelector('[data-pg-plan]'), tpl = pg.querySelector('template[data-pg-t]');
  if (!form || !vue || !tpl) return;
  var LANG = (document.documentElement.getAttribute('lang') || 'fr').slice(0, 2);
  var F = [0.6, 0.7, 0.8, 0.85, 0.95, 1, 1];   // temps visé chaque jour, en part du temps choisi
  var S = {};
  [].forEach.call((tpl.content || tpl).querySelectorAll('li[data-id]'), function (li) {
    S[li.getAttribute('data-id')] = { min: +li.getAttribute('data-min') || 10, niv: +li.getAttribute('data-niv') || 0, g: li.getAttribute('data-g') || '', li: li };
  });
  var cur = null, touche = { mo: false, h: false };
  var QK = ['qf', 'ql', 'qp', 'qv', 'qs', 'qd', 'qe'], QV = D.q || {};   // nouvelles questions : ordre des chiffres de l'adresse
  function plus(v) {   // « 2013120 » → { qf: 'oubli', ql: 'maison', … } ; null pour un plan d'avant
    if (!v || !v.x) return null;
    var o = {};
    QK.forEach(function (k, i) { o[k] = (QV[k] || [])[+v.x.charAt(i)]; });
    return o;
  }

  function t(k, x) { return M.t(k, x); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function jour(s, k) { var p = s.split('-'); return new Date(+p[0], +p[1] - 1, +p[2] + (k || 0)); }
  function fmt(o) {
    try { var f = new Intl.DateTimeFormat(LANG, o); return function (d) { var s = f.format(d); return /^fr/.test(LANG) ? s.replace(/(^|\s)1(?=\s[a-zéû])/, function (m, a) { return a + '1er'; }) : s; }; }
    catch (e) { return function (d) { return d.toLocaleDateString(); }; }
  }
  function heure(h) {   // « 19:00 » à la façon de la langue (7:00 PM en anglais)
    var p = h.split(':'), m = +p[1];
    if (/^fr/.test(LANG)) return +p[0] + '\u00a0h' + (m ? '\u00a0' + pad(m) : '');   // « 7 h 30 », comme les autres outils
    return fmt({ hour: 'numeric', minute: '2-digit' })(new Date(2026, 0, 1, +p[0], +p[1]));
  }
  function base() {
    var c = document.querySelector('link[rel="canonical"]');
    return (c && c.href ? c.href : location.origin + location.pathname).split('#')[0];
  }
  function abs(h) { try { return new URL(h, base()).href; } catch (e) { return h; } }
  function vers(el) {   // amène el sous l'en-tête fixe du site
    var top = el.getBoundingClientRect().top + window.pageYOffset - 84;
    window.scrollTo({ top: Math.max(0, top), behavior: M.reduit ? 'auto' : 'smooth' });
  }

  // ----- le choix -----
  function code(v) { return [v.o, v.m, v.n, v.mo, v.h.replace(':', '')].join('-') + (v.x ? '-' + v.x : ''); }
  function lis(s) {
    var m = /^([a-z]+)-(\d+)-([0-2])-([a-z]+)-([0-2]\d)([0-5]\d)(?:-(\d{7}))?$/.exec(s || '');
    if (!m || D.objectifs.indexOf(m[1]) < 0 || D.minutes.indexOf(+m[2]) < 0 || !(D.heures || {})[m[4]] || +m[5] > 23) return null;
    var x = m[7] || null;
    if (x && !QK.every(function (k, i) { return +x.charAt(i) < (QV[k] || []).length; })) x = null;   // chiffres inconnus : plan de base
    return { o: m[1], m: +m[2], n: +m[3], mo: m[4], h: m[5] + ':' + m[6], x: x };
  }
  function choisir(v) {
    var pool = (D.pools[v.o] || []).filter(function (id) { return S[id]; });
    var tous = pool.concat((D.secours || []).filter(function (id) { return S[id] && pool.indexOf(id) < 0; }));
    var pris = {}, out = [];
    // les sept nouvelles réponses : séances préférées (B) ou écartées (P), séances du jour 7 (FI)
    var x = plus(v), B = {}, P = {}, FI = [];
    if (x) {
      var ajoute = function (T, l, w) { (l || []).forEach(function (id) { if (S[id]) T[id] = (T[id] || 0) + w; }); };
      var bo = D.bonus || {}, ma = D.malus || {}, soir = v.mo === 'soir' || v.mo === 'coucher';
      ajoute(B, (bo.qf || {})[x.qf], 0.7); ajoute(B, (bo.ql || {})[x.ql], 0.7); ajoute(B, (bo.qp || {})[x.qp], 0.7);
      ajoute(B, (bo.qv || {})[x.qv], 0.5);
      if (soir) ajoute(B, (bo.qd || {})[x.qd], 0.7);
      if (x.qf === 'endors' && v.mo !== 'coucher') ajoute(P, ma.endors, 2);
      if (x.ql === 'travail' || x.ql === 'dehors') ajoute(P, ma.dehors, 3);
      FI = ((D.fin || {})[x.qe] || []).filter(function (id) { return S[id]; });
      Object.keys(B).concat(FI).forEach(function (id) { if (tous.indexOf(id) < 0) tous.push(id); });
    }
    for (var d = 0; d < 7; d++) {
      var cible = Math.max(3, v.m * F[d]), best = null, bc = Infinity;
      var cands = d === 0 && v.n === 0 ? (D.debut || []).filter(function (id) { return S[id]; }) : tous;
      if (!cands.length) cands = tous;
      cands.forEach(function (id) {
        if (pris[id]) return;
        var s = S[id], dm = s.min - cible, u = -dm / cible;
        var c = dm > 0 ? dm / cible * 1.6 : u * 0.9 + Math.max(0, u - 0.5) * 1.5;   // bien plus court : de moins en moins bon
        if (s.min > v.m * 1.25 + 1) c += 5;                                   // bien plus long que le temps choisi
        if (v.n === 0) c += s.niv === 2 ? 4 : s.niv === 1 ? (d < 3 ? 0.4 : 0.15) : 0;
        else if (v.n === 1) c += s.niv === 2 ? 1.2 : 0;
        else c += s.niv === 0 ? (d < 3 ? 0.2 : 0.4) : 0;
        var p = pool.indexOf(id);
        c += p >= 0 ? 0.7 * Math.abs(p / Math.max(1, pool.length - 1) - d / 6) : (x && (B[id] || FI.indexOf(id) >= 0) ? 0.5 : 1.2);   // l'ordre de l'intention
        if (x) {
          c += (P[id] || 0) - (B[id] || 0);
          if (x.qf === 'temps' && s.min > v.m) c += 3;                         // manque de temps : jamais plus long que le temps choisi
          if (FI.indexOf(id) >= 0) c += d === 6 ? -2.5 : 0.9;                  // gardée pour le jour 7
        }
        if ((v.mo === 'matin' || v.mo === 'midi') && s.g.indexOf('n') >= 0) c += 6;
        if (v.mo === 'coucher' && s.g.indexOf('e') >= 0) c += v.o === 'energie' ? 0.6 : 1.5;
        if (v.mo === 'coucher' && s.g.indexOf('n') >= 0) c -= 0.3;
        if (c < bc - 1e-9) { bc = c; best = id; }
      });
      if (!best) break;
      pris[best] = 1; out.push(best);
    }
    return out;
  }
  function micro(o, d, x) {
    var ov = (D.ovr || {})[o] || {}, k = ov[d] || ov[String(d)] || (D.arc || [])[d];
    if (!x) return k;
    if (d === 0 && x.qf === 'pensees') k = 'respiration';                      // pensées qui s'emballent : le souffle d'abord
    if (d === 1 && x.qd === 'mal') k = 'calcsommeil';                          // nuits difficiles : l'heure du coucher
    var dejaJ = Object.keys(ov).some(function (j) { return ov[j] === 'jacobson'; });
    if (d === 2 && x.qf === 'agite' && k === 'bodyscan' && !dejaJ) k = 'jacobson';   // du mal à rester en place : contracter, relâcher
    if (k === 'bodyscan' && (x.ql === 'travail' || x.ql === 'dehors')) k = x.qf === 'pensees' ? 'sphere' : 'respiration';   // rien à faire au sol hors de chez soi
    if (k === 'sons' && x.qs === 'sans') k = 'chrono';                         // aucun son : méditer librement
    return k;
  }
  function microTexte(k, x) {
    var mi = (D.micro || {})[k] || {};
    var t = k === 'sons' && x && (D.micro_sons || {})[x.qs] ? D.micro_sons[x.qs] : mi.t;
    return { t: t, h: mi.h };
  }
  function suite(p, x, plusMin) {   // ce qui suit une séance plus courte que le temps choisi
    if (plusMin < 5) return '';
    if (!x) return t(p.mo === 'coucher' ? 'pg_plus_nuit' : 'pg_plus', { n: plusMin });
    if (x.qf === 'temps') return '';
    var silence = x.qv === 'silence' || x.qs === 'sans', sons = !silence && (x.qv === 'guidee' || p.mo === 'coucher');
    if (!sons) return t('pg_plus', { n: plusMin });
    var g = (D.plus_sons || {})[x.qs];
    return g ? g.replace('{n}', plusMin) : t('pg_plus_nuit', { n: plusMin });
  }
  var TIPJ = ['qp', 'qf', 'ql', 'qv', 'qs', 'qd', 'qe'];   // le conseil de chaque jour reprend une réponse
  function conseil(p, x, d) {
    if (!x) return '';
    var k = TIPJ[d], T = (D.tips || {})[k] || {}, v = x[k];
    if (k === 'qf' && v === 'endors' && p.mo === 'coucher' && T.endors_nuit) return T.endors_nuit;
    return T[v] || '';
  }
  function pourquoi(p, x) {   // quatre lignes au plus : ce que les réponses ont changé
    var Q = D.pq || {}, L = [], g = function (k, v) { return (Q[k] || {})[v] || ''; };
    if ((Q.niv || [])[p.n]) L.push(Q.niv[p.n].replace('{min}', p.m));
    if (!x) return L;
    var f = x.qf === 'endors' && p.mo === 'coucher' ? g('qf', 'endors_nuit') : g('qf', x.qf);
    var vx = x.qf === 'temps' || (x.qv === 'guidee' && x.qs === 'sans') ? '' : g('qv', x.qv);
    [f, g('qd', x.qd), g('qe', x.qe), x.qf === 'endors' && x.qp === 'marche' && p.mo !== 'coucher' ? '' : g('qp', x.qp), g('ql', x.ql), vx].forEach(function (l) { if (l && L.length < 4) L.push(l); });
    return L;
  }

  // ----- le formulaire -----
  function groupe(n) { return form.querySelectorAll('input[name^="pg-' + n + '-"]'); }
  function val(n) { var r = null; [].forEach.call(groupe(n), function (i) { if (i.checked) r = i.value; }); return r; }
  function coche(n, v) { [].forEach.call(groupe(n), function (i) { i.checked = String(i.value) === String(v); }); marque(); }
  function marque() { [].forEach.call(form.querySelectorAll('label'), function (l) { var i = l.querySelector('input[type=radio]'); if (i) l.classList.toggle('on', i.checked); }); }
  var hIn = form.querySelector('input[type=time]');
  function valeurs() {
    var h = hIn && /^\d{2}:\d{2}/.test(hIn.value) ? hIn.value.slice(0, 5) : (D.heures || {})[val('mo')] || '19:00';
    var x = QK.map(function (k) { return val(k); });
    return { o: val('o'), m: +val('m') || 10, n: +(val('n') || 0), mo: val('mo') || 'soir', h: h, dem: val('d') === '1',
      x: x.every(function (c) { return c != null; }) ? x.join('') : null };
  }
  function remplis(v) {
    coche('o', v.o); coche('m', v.m); coche('n', v.n); coche('mo', v.mo);
    QK.forEach(function (k, i) { coche(k, v.x ? v.x.charAt(i) : '\u0000'); });   // plan d'avant : ces questions restent à répondre
    if (hIn) hIn.value = v.h;
    touche = { mo: true, h: v.h !== (D.heures || {})[v.mo] };   // heure restée celle du moment : elle suit encore le moment choisi
  }
  // ----- douze écrans, un par question -----
  var ECR = [].slice.call(form.querySelectorAll('fieldset[data-pg-q]')), pas = 0, tPointeur = 0, tSuite = 0, tPre = 0;
  var intro = form.querySelector('[data-pg-intro]'), bRet = form.querySelector('[data-pg-ret]'), bSuiv = form.querySelector('[data-pg-suiv]'),
    bCreer = form.querySelector('[data-pg-creer]'), msg = form.querySelector('[data-pg-msg]'), nTxt = form.querySelector('[data-pg-n]');
  function repondu(i) { return !!ECR[i].querySelector('input[type=radio]:checked'); }
  function ecran(i, aller) {
    clearTimeout(tSuite);
    pas = Math.max(0, Math.min(ECR.length - 1, i));
    ECR.forEach(function (f, j) { f.hidden = j !== pas; });
    if (intro) intro.hidden = pas !== 0;
    if (bRet) bRet.hidden = pas === 0;
    if (bSuiv) bSuiv.hidden = pas === ECR.length - 1;
    if (bCreer) bCreer.hidden = pas !== ECR.length - 1;
    if (msg) msg.hidden = true;
    [].forEach.call(form.querySelectorAll('.pg-pas li'), function (li, j) { li.classList.toggle('on', j <= pas); });
    if (nTxt) nTxt.textContent = t('pg_etape', { n: pas + 1, t: ECR.length });
    clearTimeout(tPre);   // les icônes peintes de l'écran suivant chargées d'avance (12-12) : il s'ouvre avec ses images
    tPre = setTimeout(function () {
      var n = ECR[pas + 1]; if (n) [].forEach.call(n.querySelectorAll('img[loading="lazy"]'), function (im) { im.loading = 'eager'; });
    }, 150);
    if (aller) {
      vers(pg.closest('.ot-card') || pg);
      try { ECR[pas].querySelector('legend').focus({ preventScroll: true }); } catch (e) { /* rien */ }
    }
  }
  function avance() {
    if (!repondu(pas)) { if (msg) msg.hidden = false; return; }
    if (pas < ECR.length - 1) ecran(pas + 1, true);
  }
  form.addEventListener('pointerdown', function () { tPointeur = Date.now(); }, true);
  form.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button') : null;
    if (b && b === bSuiv) { avance(); return; }
    if (b && b === bRet) { ecran(pas - 1, true); return; }
    var i = e.target;   // un toucher sur une réponse passe à la question suivante (sauf l'heure du rappel et le dernier écran)
    if (i && i.type === 'radio' && Date.now() - tPointeur < 900 && pas < ECR.length - 1 && !ECR[pas].querySelector('input[type=time]')) {
      clearTimeout(tSuite); var ici = pas;
      tSuite = setTimeout(function () { if (pas === ici && !form.hidden) ecran(ici + 1, true); }, M.reduit ? 140 : 380);
    }
  });
  form.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && e.target && e.target.type === 'radio') { e.preventDefault(); if (pas < ECR.length - 1) avance(); else if (bCreer) bCreer.click(); }
  });
  form.addEventListener('change', function (e) {
    var i = e.target;
    if (i === hIn) { touche.h = true; return; }
    if (!i || i.type !== 'radio') return;
    var n = (i.name || '').split('-')[1];
    if (msg) msg.hidden = true;
    if (n === 'o') {
      if (i.value === 'sommeil' && !touche.mo) { coche('mo', 'coucher'); if (!touche.h && hIn) hIn.value = D.heures.coucher; }
    }
    if (n === 'mo') { touche.mo = true; if (!touche.h && hIn) hIn.value = (D.heures || {})[i.value] || hIn.value; }
    marque();
  });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var v = valeurs(), manque = -1;
    ECR.forEach(function (f, j) { if (manque < 0 && !repondu(j)) manque = j; });
    if (manque >= 0 || !v.o) {   // une question sans réponse : on y retourne
      ecran(Math.max(0, manque), true);
      if (msg) msg.hidden = false;
      return;
    }
    var d0 = new Date(); if (v.dem) d0.setDate(d0.getDate() + 1);
    cree(v, iso(d0), []);
    sauve();
    try { history.replaceState(null, '', '#pg=' + cur.code); } catch (err) { /* adresse inchangée */ }
    montre('plan', true);
    M.mesure('creer', { objectif: v.o, minutes: v.m });
  });

  // ----- le plan -----
  function cree(v, debut, fait) {
    cur = { o: v.o, m: v.m, n: v.n, mo: v.mo, h: v.h, x: v.x || null, debut: debut, code: code(v), ids: choisir(v), fait: [] };
    for (var d = 0; d < 7; d++) cur.fait.push(fait && fait[d] ? 1 : 0);
    dessine();
  }
  function dessine() {
    var p = cur, ol = vue.querySelector('[data-pg-jours]'), lunes = vue.querySelectorAll('[data-pg-lunes] .pg-ln');
    var nom = (D.noms || {})[p.o] || '', court = fmt({ weekday: 'short', day: 'numeric', month: 'short' });
    vue.querySelector('[data-pg-titre]').textContent = t('pg_plan_t', { obj: nom, min: p.m });
    vue.querySelector('[data-pg-sous]').textContent = t('pg_plan_s', { moment: (D.moments || {})[p.mo] || '', heure: heure(p.h),
      date: fmt({ weekday: 'long', day: 'numeric', month: 'long' })(jour(p.debut, 0)) });
    var h = '', x = plus(p);
    var pq = vue.querySelector('[data-pg-pq]');
    if (pq) {
      var L = pourquoi(p, x);
      pq.hidden = !L.length;
      pq.innerHTML = '<li class="pg-pq-k">' + esc(t('pg_pq_k')) + '</li>' + L.map(function (l) { return '<li>' + esc(l) + '</li>'; }).join('');
    }
    p.ids.forEach(function (id, d) {
      var s = S[id], dj = jour(p.debut, d), mi = microTexte(micro(p.o, d, x), x);
      var apres = suite(p, x, Math.floor((p.m - s.min) / 5) * 5), tip = conseil(p, x, d);
      var ln = lunes[d] ? lunes[d].querySelector('svg').outerHTML : '';
      h += '<li class="pg-j" data-j="' + d + '"><div class="pg-j-n">' + ln + '</div><div class="pg-j-c">'
        + '<div class="pg-j-tete"><p class="pg-j-d"><b>' + esc(t('pg_jour', { n: d + 1 })) + '</b><span>' + esc(court(dj)) + '</span></p>'
        + '<button type="button" class="pg-fait" aria-pressed="false" data-pg-fait="' + d + '">'
        + '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.6l4.4 4.4L19 7.4"/></svg><span></span></button></div>'
        + '<p class="pg-j-e">' + esc((D.etapes || [])[d] || '') + '</p><ul class="ot-med pg-med"></ul>'
        + (apres ? '<p class="pg-plus">' + esc(apres) + '</p>' : '')
        + (tip ? '<p class="pg-tip"><b>' + esc(t('pg_tip_k')) + '</b> ' + esc(tip) + '</p>' : '')
        + (mi.t ? '<p class="pg-micro"><span class="pg-micro-k"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.2 7.3 7.3 2.2-7.3 2.2-2.2 7.3-2.2-7.3L2.5 12l7.3-2.2z"/></svg>'
          + esc(t('pg_micro_k')) + '</span>' + (mi.h ? '<a href="' + esc(mi.h) + '">' + esc(mi.t) + '</a>' : '<span>' + esc(mi.t) + '</span>') + '</p>' : '')
        + '</div></li>';
    });
    ol.innerHTML = h;
    p.ids.forEach(function (id, d) { ol.querySelector('[data-j="' + d + '"] .pg-med').appendChild(S[id].li.cloneNode(true)); });
    aujourdhui();
    etat();
    apres();
  }
  function aujourdhui() {   // 18-12 (soir) : la pastille « aujourd'hui », remise sur le bon jour quand la page est restée ouverte
    if (!cur) return;
    var auj = iso(new Date()), lunes = vue.querySelectorAll('[data-pg-lunes] .pg-ln');
    [].forEach.call(vue.querySelectorAll('.pg-j'), function (li) {
      var d = +li.getAttribute('data-j'), oui = iso(jour(cur.debut, d)) === auj, p = li.querySelector('.pg-j-d'), em = p.querySelector('.pg-auj');
      li.classList.toggle('auj', oui);
      if (lunes[d]) lunes[d].classList.toggle('auj', oui);
      if (oui && !em) p.insertAdjacentHTML('beforeend', '<em class="pg-auj">' + esc(t('pg_auj')) + '</em>');
      else if (!oui && em) p.removeChild(em);
    });
  }
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') aujourdhui(); });
  window.addEventListener('pageshow', function (ev) { if (ev.persisted) aujourdhui(); });
  window.addEventListener('mdo-reprise', aujourdhui);   // retour sur l'outil, dans l'app
  // ----- tour 3 : « Et après le jour 7 ? » -----
  function apres() {
    var box = vue.querySelector('[data-pg-apres]'); if (!box || !cur) return;
    var li1 = box.querySelector('[data-pg-suite]'), li2 = box.querySelector('[data-pg-defi]');
    var mi = D.minutes || [], i = mi.indexOf(cur.m), v2 = null;
    if (i >= 0 && i < mi.length - 1) v2 = { o: cur.o, m: mi[i + 1], n: cur.n, mo: cur.mo, h: cur.h, x: cur.x };
    else if (cur.n < 2) v2 = { o: cur.o, m: cur.m, n: cur.n + 1, mo: cur.mo, h: cur.h, x: cur.x };
    if (li1) {
      li1.hidden = !v2;
      if (v2) {
        li1.querySelector('a').setAttribute('href', '#pg-' + code(v2));
        li1.querySelector('em').textContent = v2.m !== cur.m ? t('pg_suite_p', { min: v2.m }) : t('pg_suite_pn');
      }
    }
    var th = (D.defi_th || {})[cur.o], dm = ((D.defi_min || {})[cur.o] || {})[String(cur.m)], a2 = li2 && li2.querySelector('a');
    if (li2) {
      li2.hidden = !(th && dm && a2 && a2.getAttribute('href'));
      if (!li2.hidden) {
        a2.setAttribute('href', a2.getAttribute('href').split('#')[0] + '#' + th + '-21-' + dm);
        li2.querySelector('b').textContent = t('pg_defi_t', { th: (D.defi_noms || {})[th] || th });
        li2.querySelector('em').textContent = t('pg_defi_p', { min: dm });
      }
    }
    box.hidden = li1 && li2 ? li1.hidden && li2.hidden : false;
  }
  // ----- tour 3 : « Continuer sur un autre appareil » (sans mesure d'audience) -----
  function ailleurs() {
    if (!cur) return;
    var u = base() + '#pg-' + cur.code + '-r' + cur.debut.replace(/-/g, '') + 'f' + cur.fait.map(function (f) { return f ? 1 : 0; }).join('');
    var tact = !!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches);
    if (navigator.share && (tact || M.app)) { navigator.share({ title: document.title, text: t('pg_ail_texte'), url: u }).catch(function () {}); return; }
    M.copie(u).then(function (ok) { M.bulle(ok ? t('pg_ail_ok') : u); });
  }
  function etat(pop) {
    var n = 0, lunes = vue.querySelectorAll('[data-pg-lunes] .pg-lune');
    cur.fait.forEach(function (f, d) {
      if (f) n++;
      var li = vue.querySelector('.pg-j[data-j="' + d + '"]');
      if (li) {
        li.classList.toggle('fait', !!f);
        var b = li.querySelector('.pg-fait'); b.setAttribute('aria-pressed', f ? 'true' : 'false');
        b.querySelector('span').textContent = t(f ? 'pg_fait_ok' : 'pg_fait');
        var lj = li.querySelector('.pg-lune'); if (lj) lj.classList.toggle('on', !!f);
      }
      if (lunes[d]) lunes[d].classList.toggle('on', !!f);
    });
    if (pop != null && !M.reduit && cur.fait[pop] && lunes[pop]) {
      lunes[pop].classList.remove('pg-pop'); void lunes[pop].getBoundingClientRect(); lunes[pop].classList.add('pg-pop');
    }
    vue.querySelector('[data-pg-prog]').textContent = n === 0 ? t('pg_prog0') : n === 1 ? t('pg_prog1') : t('pg_progN', { n: n });
    var fini = vue.querySelector('[data-pg-fini]'); if (fini) fini.hidden = n < 7;
  }
  function sauve() { M.garde('programme', { code: cur.code, debut: cur.debut, fait: cur.fait, t: Date.now() }); }
  function montre(x, aller) {
    form.hidden = x !== 'form'; vue.hidden = x !== 'plan';
    var dn = form.querySelector('[data-pg-dern]');
    if (dn) {
      dn.hidden = !(x === 'form' && cur);
      if (cur && x === 'form') {
        dn.innerHTML = esc(t('pg_dern', { obj: (D.noms || {})[cur.o] || '' })) + ' <button type="button" class="ot-pc-revoir" data-pg-reprendre'
          + ' style="margin:0 0 0 4px;padding:8px 6px;min-height:40px;border:0;background:none;color:var(--gold);font:inherit;font-weight:600;'
          + 'text-decoration:underline;text-underline-offset:3px;cursor:pointer">' + esc(t('pg_reprendre')) + '</button>';
      }
    }
    if (aller) {
      var el = x === 'plan' ? vue : form;
      vers(el);
      try { (x === 'plan' ? vue : form.querySelector('.pg-h')).focus({ preventScroll: true }); } catch (e) { /* rien */ }
    }
  }
  form.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('[data-pg-reprendre]')) montre('plan', true);
  });
  vue.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button') : null; if (!b || !cur) return;
    if (b.hasAttribute('data-pg-fait')) {
      var d = +b.getAttribute('data-pg-fait');
      cur.fait[d] = cur.fait[d] ? 0 : 1;
      sauve(); etat(d);
      if (cur.fait[d]) M.mesure('fait', { jour: d + 1 });
    } else if (b.hasAttribute('data-pg-ics')) {
      telecharge(ics(), t('pg_ics_fichier') || 'meditadream.ics');
      M.mesure('agenda', { objectif: cur.o });
    } else if (b.hasAttribute('data-pg-partage')) {
      M.partage({ titre: document.title, texte: t('pg_partage', { obj: (D.noms || {})[cur.o] || '', min: cur.m }), url: base() + '#pg=' + cur.code });
    } else if (b.hasAttribute('data-pg-modifier')) {
      remplis(cur); ecran(0, false); montre('form', true);
    } else if (b.hasAttribute('data-pg-ailleurs')) {
      ailleurs();
    }
  });

  // ----- l'agenda (.ics, RFC 5545) -----
  function z(d) {
    return d.getUTCFullYear() + pad(d.getUTCMonth() + 1) + pad(d.getUTCDate()) + 'T' + pad(d.getUTCHours()) + pad(d.getUTCMinutes()) + pad(d.getUTCSeconds()) + 'Z';
  }
  function e5(s) { return String(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
  function plie(l) {   // 75 octets au plus par ligne ; la suite commence par une espace
    var out = '', n = 0;
    for (var i = 0; i < l.length; i++) {
      var ch = l.charAt(i), c = l.charCodeAt(i);
      if (c >= 0xd800 && c <= 0xdbff && i + 1 < l.length) ch += l.charAt(++i);
      var b = ch.length > 1 ? 4 : c < 0x80 ? 1 : c < 0x800 ? 2 : 3;
      if (n + b > 75) { out += '\r\n '; n = 1; }
      out += ch; n += b;
    }
    return out;
  }
  function ics() {
    var p = cur, L = [], now = z(new Date()), url = base() + '#pg=' + p.code, hm = p.h.split(':'), x = plus(p);
    L.push('BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MeditaDream//Programme 7 jours//' + LANG.toUpperCase(), 'CALSCALE:GREGORIAN',
      'METHOD:PUBLISH', 'X-WR-CALNAME:MeditaDream');
    p.ids.forEach(function (id, d) {
      var s = S[id], dj = jour(p.debut, d), deb = new Date(dj.getFullYear(), dj.getMonth(), dj.getDate(), +hm[0], +hm[1]);
      var fin = new Date(deb.getTime() + Math.max(p.m, s.min) * 60000);
      var b = s.li.querySelector('b'), titre = t('pg_ics_titre', { n: d + 1, titre: b ? b.textContent : '' });
      var mi = microTexte(micro(p.o, d, x), x), em = s.li.querySelector('em'), tip = conseil(p, x, d);
      var desc = [(em ? em.textContent : s.min + ' min') + ' · ' + ((D.etapes || [])[d] || '')];
      if (mi.t) desc.push(t('pg_ics_micro', { t: mi.t }) + (mi.h ? ' ' + abs(mi.h) : ''));
      if (tip) desc.push(t('pg_ics_tip', { t: tip }));
      desc.push(t('pg_ics_plan', { url: url }));
      L.push('BEGIN:VEVENT', 'UID:pg-' + p.code + '-' + p.debut + '-j' + (d + 1) + '@meditadream.com', 'DTSTAMP:' + now,
        'DTSTART:' + z(deb), 'DTEND:' + z(fin), 'SUMMARY:' + e5(titre), 'DESCRIPTION:' + e5(desc.join('\n')), 'URL:' + url,
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + e5(titre), 'TRIGGER:PT0S', 'END:VALARM', 'END:VEVENT');
    });
    L.push('END:VCALENDAR');
    return L.map(plie).join('\r\n') + '\r\n';
  }
  function telecharge(txt, nom) {
    var u = URL.createObjectURL(new Blob([txt], { type: 'text/calendar;charset=utf-8' })), a = document.createElement('a');
    a.href = u; a.download = nom; a.rel = 'noopener'; a.style.display = 'none';
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(u); a.remove(); }, 2000);
  }

  // ----- au chargement : un plan partagé (#pg=…), sinon le plan gardé, sinon le formulaire -----
  function demarre() {
    var hm = /^#pg[=-]([a-z0-9-]+)$/.exec(location.hash || ''), st = M.lit('programme', null);
    var brut = hm ? hm[1] : '', rp = /-r(\d{4})(\d{2})(\d{2})f([01]{7})$/.exec(brut);
    if (rp) brut = brut.slice(0, rp.index);
    var v = brut ? lis(brut) : null;
    if (v && rp && iso(jour(rp[1] + '-' + rp[2] + '-' + rp[3])) === rp[1] + '-' + rp[2] + '-' + rp[3]) {
      // tour 3 : un plan repris d'un autre appareil : sa date et ses jours faits (plus ceux déjà gardés ici pour ce plan)
      var dr = rp[1] + '-' + rp[2] + '-' + rp[3], meme = st && st.code === code(v) && st.debut === dr && st.fait;
      remplis(v);
      cree(v, dr, rp[4].split('').map(function (f, d) { return +f || (meme && st.fait[d]) ? 1 : 0; }));
      sauve();
      try { history.replaceState(null, '', '#pg=' + cur.code); } catch (err) { /* adresse inchangée */ }
      montre('plan', false);
      setTimeout(function () { vers(pg.closest('.ot-card') || pg); M.bulle(t('pg_repris')); }, 60);
      return;
    }
    if (v) {
      var memo = st && st.code === code(v) && /^\d{4}-\d{2}-\d{2}$/.test(st.debut || '');
      remplis(v); cree(v, memo ? st.debut : iso(new Date()), memo ? st.fait : []);
      montre('plan', false);
      setTimeout(function () { vers(pg.closest('.ot-card') || pg); }, 60);
      return;
    }
    v = st && lis(st.code);
    if (v && /^\d{4}-\d{2}-\d{2}$/.test(st.debut || '')) { remplis(v); cree(v, st.debut, st.fait); montre('plan', false); return; }
    marque(); ecran(0, false); montre('form', false);
  }
  window.addEventListener('hashchange', function () { if (/^#pg[=-]/.test(location.hash)) demarre(); });
  ecran(0, false);
  demarre();
  pg.classList.add('pret');
})();
