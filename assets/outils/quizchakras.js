/* Quiz chakras de la semaine (09-12-2026, refait le 11-12) — MeditaDream.
   - MDO_PC.questions : les 20 questions de la semaine, une par famille (deux par chakra, six pour l'histoire et le yoga),
     à tour de rôle d'une semaine à l'autre : les mêmes pour tout le monde du lundi au dimanche, jamais deux fois la même
     question d'une semaine sur l'autre ; ordre des questions et des réponses remélangé chaque semaine. Chaque question garde
     son explication (expl) et son « Le savais-tu ? » (savais), que le moteur montre après la réponse.
   - MDO_PC.resultat : score, rang (paliers sur 20 ; un passage plus court, gardé d'avant le 11-12, est ramené sur 20),
     sous-scores par chakra et pour l'histoire et le yoga (r.axes), réussite de chaque notion (r.pc) et r.ordre : les 7
     chakras du moins réussi au mieux réussi, puis les notions de la plus ratée à la mieux réussie. Les conseils du résultat
     s'en servent (data-si) : « rang:K=1 » = le chakra le moins connu, « rang:N=8 » = la notion à revoir.
     Depuis le 18-12 : r.ordre finit par les paires de chakras confondus (étiquettes x01 à x56 des options, rangs 19, 20…, la plus
     fréquente d'abord, puis celle du chakra le moins connu) ; r.pc compte ces paires (p:x34), donne la réussite du bas, du haut et
     du milieu du corps (p:bas, p:haut, p:mil), des sept chakras (p:ch), et le nombre de questions de chaque notion (p:n_lieux) ;
     r.dit = le bilan en une ou deux phrases ; r.suite = ce qu'il manque pour le rang suivant ; r.nt = bonnes réponses par notion.
   - MDO_PC.apres : score qui monte, mala de perles aux couleurs des chakras (une perle par question, allumée si la réponse
     est juste), lotus peint du rang qui éclot, Recommencer / Partager sous le score ; « 1/2 » au bout de chaque barre du
     bilan ; « Ta progression » ; un liseré à la couleur du chakra sur chaque ligne de « Ce que tu as appris » (le corrigé,
     écrit par le moteur) ; la fiche des 7 chakras (template[data-qc-fiche] de la page), qui défile sur téléphone.
   Progression : MDO.garde / MDO.lit « quizchakras_prog » (localStorage « mdo_quizchakras_prog »), rien n'est envoyé :
     { v: 1, s: { "202650": { p: premier score, b: meilleur, m: sur combien, n: essais } }, vus: [questions déjà rencontrées] }.
     « Revoir mon score » n'ajoute rien (info.revoir). Une semaine jouée sur 10 puis sur 20 garde le meilleur taux.
   Rien de coloré pendant les questions : une rangée aux couleurs des chakras donnerait la réponse des questions de couleur.
   Accueil : « Quiz de la semaine n° 50 » et les dates de la semaine.
   Tour 3 (12-12) : « Me le rappeler chaque lundi » à côté de Recommencer / Partager (MDO_RAPPEL.ics, les 8 prochains lundis,
     datés, à l'heure de maintenant entre 8 h et 21 h 30, sinon 19 h) ; « Mes semaines » à l'accueil, seulement si une semaine
     est gardée : une perle par semaine (les 8 dernières, plus claire quand le score est haut), « Ta progression » en dépliant ;
     « Le savais-tu ? » dans le résultat : les faits des 20 questions en cartes, de la racine à la couronne puis l'histoire et le
     yoga, repliées au départ.
   Données : MDO.D.quizchakras {familles, epoque, couleurs, chakras, notions, total, sur, prog (libellés de la progression)}. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = M.D.quizchakras || {}, T = M.D.t || {}, COUL = D.couleurs || [], P = D.prog || {}, OR = '#E2C285';
  var CH = D.chakras || [], NO = D.notions || [], TOUS = null;
  var reduit = !!M.reduit || !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var chaque = function (xs, f) { Array.prototype.forEach.call(xs, f); };
  var mod = function (a, b) { return ((a % b) + b) % b; };
  var fmt = function (s, o) { s = String(s || ''); for (var c in o) s = s.split('{' + c + '}').join(o[c]); return s; };
  var tx = function (k, o) { return fmt(T[k], o); };
  var ent = function (v) { v = Math.round(+v); return isFinite(v) && v > 0 ? v : 0; };
  var riche = function (s) { return E(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>'); };   // comme le moteur : **gras**
  var rgbv = function (hex) { var n = parseInt(String(hex).slice(1), 16); return (n >> 16 & 255) + ',' + (n >> 8 & 255) + ',' + (n & 255); };

  // ───── la semaine (lundi → dimanche, heure locale) ─────
  function lundi(d) { var x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() - (x.getDay() + 6) % 7); return x; }
  function jeudi(d) { var x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() - (x.getDay() + 6) % 7 + 3); return x; }
  function iso(d) {   // numéro de semaine ISO (son année : celle de son jeudi)
    var x = jeudi(d), a = new Date(x.getFullYear(), 0, 4);
    return 1 + Math.round(((x - a) / 864e5 - 3 + (a.getDay() + 6) % 7) / 7);
  }
  var ep = D.epoque || [2026, 12, 7], L0 = lundi(new Date());
  var W = Math.round((L0 - new Date(ep[0], ep[1] - 1, ep[2])) / 6048e5), NUM = iso(L0);
  var CLE = String(jeudi(L0).getFullYear() * 100 + NUM);   // « 202650 » : la semaine dans la progression
  function plage() {
    var fin = new Date(L0.getFullYear(), L0.getMonth(), L0.getDate() + 6);
    try {
      var f = new Intl.DateTimeFormat(M.lang, { day: 'numeric', month: 'long' });
      var s = f.formatRange ? f.formatRange(L0, fin) : f.format(L0) + ' – ' + f.format(fin);
      return M.lang === 'fr' ? s.replace(/(^|\D)1(?=[\s–])/g, function (m, a) { return a + '1er'; }) : s;
    } catch (e) { return ''; }
  }
  function prochain() {
    var x = new Date(L0.getFullYear(), L0.getMonth(), L0.getDate() + 7);
    try {
      var s = x.toLocaleDateString(M.lang, { weekday: 'long', day: 'numeric', month: 'long' });
      return M.lang === 'es' ? s.replace(', ', ' ') : M.lang === 'fr' ? s.replace(/\s1(?=\s)/, ' 1er') : s;   // « el lunes 14 de diciembre », sans virgule ; « lundi 1er février »
    } catch (e) { return ''; }
  }
  function hache(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }

  function semaine(cfg) {
    var par = {};
    TOUS = {};
    (cfg.questions || []).forEach(function (q) { (par[q.slot] = par[q.slot] || []).push(q); if (q.id != null) TOUS[q.id] = 1; });
    var xs = (D.familles || []).map(function (f) { var l = par[f] || []; return l.length ? l[mod(W, l.length)] : null; }).filter(Boolean);
    if (xs.length < 5) return null;   // banque inattendue : le moteur tire lui-même
    return M.melange(xs, mod(W * 7919 + 104729, 4294967296)).map(function (q) {   // la question telle quelle (axe, notion…), réponses remélangées
      var x = {}; for (var k in q) if (Object.prototype.hasOwnProperty.call(q, k)) x[k] = q[k];
      x.options = M.melange(q.options, mod(hache(q.id) + W * 31, 4294967296));
      return x;
    });
  }

  // ───── Ta progression (ce navigateur seulement) ─────
  var PK = 'quizchakras_prog';
  function progLit() {
    var p = M.lit(PK, null);
    if (!p || typeof p !== 'object' || !p.s || typeof p.s !== 'object' || Array.isArray(p.s)) p = { v: 1, s: {}, vus: [] };
    if (!Array.isArray(p.vus)) p.vus = [];
    return p;
  }
  function progNote(r, QQ) {
    var p = progLit(), x = p.s[CLE];
    if (x && typeof x === 'object') {
      var m0 = ent(x.m), b0 = Math.min(ent(x.b), m0);
      if (m0 === r.max) x.b = Math.max(b0, r.score);
      else if (!m0 || r.score / r.max >= b0 / m0) { x.b = r.score; x.m = r.max; }   // semaine jouée sur 10 puis sur 20 : le meilleur taux
      x.n = ent(x.n) + 1;
    }
    else p.s[CLE] = { p: r.score, b: r.score, m: r.max, n: 1 };
    (QQ || []).forEach(function (q) { if (q && q.id && p.vus.indexOf(q.id) < 0) p.vus.push(q.id); });
    var ks = Object.keys(p.s).sort();
    while (ks.length > 104) delete p.s[ks.shift()];   // deux ans au plus
    M.garde(PK, p);
    return p;
  }
  function progHtml(p) {
    var ks = Object.keys(p.s).filter(function (k) { var x = p.s[k]; return /^\d{6}$/.test(k) && x && ent(x.m) > 0; }).sort();
    if (!ks.length) return '';
    var best = null;
    ks.forEach(function (k) { var x = p.s[k], v = Math.min(ent(x.b), ent(x.m)) / ent(x.m); if (!best || v > best.v) best = { v: v, b: Math.min(ent(x.b), ent(x.m)), m: ent(x.m) }; });
    var total = ent(D.total) || (TOUS ? Object.keys(TOUS).length : 0) || 1;
    var vus = Math.min(TOUS ? p.vus.filter(function (id) { return TOUS[id]; }).length : p.vus.length, total), pc = Math.round(vus / total * 100);
    var barres = ks.slice(-8).map(function (k, n) {
      var x = p.s[k], m = ent(x.m), s = Math.min(ent(x.b), m), h = Math.max(4, Math.round(s / m * 100)), w = +k.slice(4);
      return '<li' + (k === CLE ? ' class="on"' : '') + ' style="--d:' + (0.1 * n).toFixed(2) + 's"><b aria-hidden="true">' + s + '</b>'
        + '<i style="--h:' + h + '%;--g:' + Math.round(10000 / h) + '%"></i>'   // --g : le dégradé des sept couleurs garde la hauteur d'une colonne pleine
        + '<span aria-hidden="true">' + E(fmt(P.sem || '{n}', { n: w })) + '</span><span class="ot-sr">' + E(fmt(P.sem_l || '{n}: {s}/{m}', { n: w, s: s, m: m })) + '</span></li>';
    }).join('');
    return '<p class="ot-r-t" id="qc-prog-t">' + E(P.t) + '</p><div class="qc-prog-g">'
      + '<ol class="qc-barres' + (reduit ? '' : ' pousse') + '" aria-label="' + E(P.aria) + '">' + barres + '</ol>'
      + '<dl class="qc-stats"><div><dt>' + E(P.meilleur) + '</dt><dd>' + best.b + '<small>/' + best.m + '</small></dd></div>'
      + '<div><dt>' + E(P.semaines) + '</dt><dd>' + ks.length + '</dd></div>'
      + '<div><dt>' + E(P.notions) + '</dt><dd>' + vus + '<small>' + E(fmt(P.notions_v || '/ {t}', { t: total })) + '</small>'
      + '<span class="qc-jauge" aria-hidden="true"><i style="--p:' + pc + '%"></i></span></dd></div></dl></div>'
      + (ks.length === 1 && P.debut ? '<p class="qc-prog-m">' + E(P.debut) + '</p>' : '')
      + (P.local ? '<p class="qc-prog-l">' + E(P.local) + '</p>' : '');
  }
  function progression(res, r, QQ, info) {
    var sec = res.querySelector('[data-qc-prog]'); if (!sec || !P.t) return;
    var h = progHtml(info && info.revoir ? progLit() : progNote(r, QQ)); if (!h) return;
    sec.innerHTML = h; sec.setAttribute('aria-labelledby', 'qc-prog-t'); sec.hidden = false;
    var ol = sec.querySelector('.qc-barres.pousse');
    if (ol) setTimeout(function () { ol.classList.remove('pousse'); }, 80);   // les barres poussent (minuterie : marche aussi en arrière-plan)
  }

  // ───── la fiche des 7 chakras ─────
  var ficheEtat = null;
  function fiche(res) {
    var ph = res.querySelector('[data-qc-fiche]'), tpl = document.querySelector('template[data-qc-fiche]');
    if (!ph || !tpl || !tpl.content) return;
    ph.parentNode.replaceChild(document.importNode(tpl.content, true), ph);
    var l = res.querySelector('.qc-fiche-l'), bs = res.querySelectorAll('[data-qc-dir]'); if (!l) return;
    function etat() {   // flèches et clavier seulement quand la fiche défile (téléphone, tablette)
      var defile = l.scrollWidth > l.clientWidth + 2, max = l.scrollWidth - l.clientWidth - 6;
      if (defile) l.setAttribute('tabindex', '0'); else l.removeAttribute('tabindex');
      chaque(bs, function (b) { var d = +b.getAttribute('data-qc-dir'); b.setAttribute('aria-disabled', String(!defile || (d < 0 ? l.scrollLeft <= 6 : l.scrollLeft >= max))); });
    }
    chaque(bs, function (b) {
      b.addEventListener('click', function () {   // au bout de la fiche, le défilement ne bouge simplement pas
        var li = l.querySelector('li'), d = +b.getAttribute('data-qc-dir') * ((li ? li.getBoundingClientRect().width : l.clientWidth * 0.8) + 12);
        try { l.scrollBy({ left: d, behavior: reduit ? 'auto' : 'smooth' }); } catch (e) { l.scrollLeft += d; }
        setTimeout(etat, reduit ? 30 : 480);   // en plus de l'événement « scroll »
      });
    });
    var t = 0;
    l.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(etat, 90); }, { passive: true });
    ficheEtat = etat;
    setTimeout(etat, 0);   // le résultat s'affiche juste après ce crochet : on mesure une fois visible
  }
  window.addEventListener('resize', function () { if (ficheEtat) ficheEtat(); if (svEtat) svEtat(); });

  // ───── tour 3 (12-12) : « Me le rappeler chaque lundi » : les 8 prochains lundis, datés (l'app sait les reprendre) ─────
  function rappel(el) {
    var fin = el.querySelector('.ot-pc-fin'), tr = document.querySelector('template[data-qc-rap]'), R = window.MDO_RAPPEL;
    if (!fin || !tr || !tr.content || !R || !R.dans || fin.querySelector('.qc-rap')) return;
    var fr = tr.content.cloneNode(true), bt = fr.querySelector('.qc-rap'), pp = fr.querySelector('.qc-rap-p');
    if (!bt || !pp) return;
    fin.appendChild(bt); fin.parentNode.insertBefore(pp, fin.nextSibling);
    bt.addEventListener('click', function () {
      var h = R.dans(0), ds = [];
      for (var k = 1; k <= 8; k++) ds.push(new Date(L0.getFullYear(), L0.getMonth(), L0.getDate() + 7 * k, h.getHours(), h.getMinutes()));
      R.ics({ dates: ds, duree: 10, titre: M.t('rap_titre'), texte: M.t('rap_desc'), fichier: M.t('rap_fichier') });
      pp.textContent = M.t('rap_ok', { h: R.heure(h.getHours() * 60 + h.getMinutes()) });
    });
  }

  // ───── tour 3 (12-12) : « Le savais-tu ? » de la semaine, des cartes à faire défiler (repliées au départ) ─────
  var svEtat = null;
  function savais(res, QQ) {
    var tpl = document.querySelector('template[data-qc-sv]');
    if (!tpl || !tpl.content || res.querySelector('.qc-sv')) return;
    var xs = QQ.map(function (q, n) { return { q: q, c: q && q.ch != null && COUL[q.ch] ? q.ch : COUL.length, n: n }; })
      .filter(function (x) { return x.q && x.q.savais; })
      .sort(function (a, b) { return a.c - b.c || a.n - b.n; });   // de la racine à la couronne, puis l'histoire et le yoga
    if (!xs.length) return;
    var cfg = M.D.parcours || {}, AX = cfg.axes || {}, DSC = cfg.icones || {}, N = xs.length;
    var fr = document.importNode(tpl.content, true), sec = fr.querySelector('.qc-sv');
    var b = sec.querySelector('.qc-sv-b'), l = sec.querySelector('.qc-sv-l'), nav = sec.querySelector('.qc-sv-nav'), bs = sec.querySelectorAll('[data-qc-sd]');
    l.querySelector('ol').innerHTML = xs.map(function (x, i) {
      var q = x.q, col = x.c < COUL.length ? COUL[x.c] : OR, nom = (AX[q.axe] || {}).nom || '', d = E(DSC[q.ic] || '');
      var src = q.ic ? (String(q.ic).indexOf('/') >= 0 ? q.ic : '/assets/outils/icones/' + q.ic + '.webp') : '';
      return '<li class="qc-svc" style="--qc:' + col + ';--qcr:' + rgbv(col) + '">'
        + (src ? '<img src="' + E(src) + '" alt="' + d + '"' + (d ? ' title="' + d + '"' : '') + ' width="56" height="56" loading="lazy" decoding="async">' : '')
        + '<p class="qc-svc-k"><span><i class="qc-fc-pt" aria-hidden="true"></i>' + E(nom) + '</span>'
        + '<b><span aria-hidden="true">' + (i + 1) + '/' + N + '</span><span class="ot-sr">' + E((i + 1) + ' ' + (D.sur || '/') + ' ' + N) + '</span></b></p>'
        + '<p class="qc-svc-x">' + riche(q.savais) + '</p></li>';
    }).join('');
    function etat() {   // flèches : seulement quand les cartes défilent
      if (l.hidden) return;
      var defile = l.scrollWidth > l.clientWidth + 2, max = l.scrollWidth - l.clientWidth - 6;
      if (defile) l.setAttribute('tabindex', '0'); else l.removeAttribute('tabindex');
      nav.hidden = !defile;
      chaque(bs, function (x) { var d = +x.getAttribute('data-qc-sd'); x.setAttribute('aria-disabled', String(!defile || (d < 0 ? l.scrollLeft <= 6 : l.scrollLeft >= max))); });
    }
    function pose(ouvert) {
      b.setAttribute('aria-expanded', String(ouvert));
      b.textContent = ouvert ? tx('sv_moins') : tx('sv_b', { n: N });
      l.hidden = !ouvert;
      if (ouvert) setTimeout(etat, 0); else nav.hidden = true;
    }
    b.addEventListener('click', function () { pose(b.getAttribute('aria-expanded') !== 'true'); });
    chaque(bs, function (x) {
      x.addEventListener('click', function () {
        if (x.getAttribute('aria-disabled') === 'true') return;
        var li = l.querySelector('li'), d = +x.getAttribute('data-qc-sd') * ((li ? li.getBoundingClientRect().width : l.clientWidth * 0.8) + 12);
        try { l.scrollBy({ left: d, behavior: reduit ? 'auto' : 'smooth' }); } catch (e) { l.scrollLeft += d; }
        setTimeout(etat, reduit ? 30 : 480);
      });
    });
    var t = 0;
    l.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(etat, 90); }, { passive: true });
    pose(false);
    svEtat = etat;
    var ap = res.querySelector('.qc-ap');   // juste avant « Ce que tu as appris »
    if (ap && ap.parentNode) ap.parentNode.insertBefore(fr, ap); else res.appendChild(fr);
  }

  // ───── tour 3 (12-12) : « Mes semaines », à l'accueil, seulement pour qui a déjà joué ─────
  function mes() {
    var intro = document.querySelector('.qc [data-ecran="intro"]'); if (!intro || !T.mes_b || !P.t) return;
    var p = progLit(), ks = Object.keys(p.s).filter(function (k) { var x = p.s[k]; return /^\d{6}$/.test(k) && x && ent(x.m) > 0; }).sort();
    var box = intro.querySelector('.qc-mes');
    if (!ks.length) { if (box) box.hidden = true; return; }
    if (!box) {
      box = document.createElement('div'); box.className = 'qc-mes';
      box.innerHTML = '<button type="button" class="qc-mes-b" aria-expanded="false" aria-controls="qc-mes-p"><span>' + E(T.mes_b) + '</span>'
        + '<span class="qc-mes-pl" aria-hidden="true"></span></button><section class="qc-prog qc-mes-p" id="qc-mes-p" hidden></section>';
      var dr = intro.querySelector('[data-dernier]');
      intro.insertBefore(box, dr ? dr.nextSibling : null);
      var bt = box.querySelector('.qc-mes-b'), sec = box.querySelector('.qc-mes-p');
      bt.addEventListener('click', function () {
        var ouvert = bt.getAttribute('aria-expanded') !== 'true';
        bt.setAttribute('aria-expanded', String(ouvert));
        if (ouvert) {   // « Ta progression », la même que dans le résultat (un autre identifiant pour son titre)
          sec.innerHTML = progHtml(progLit()).replace('id="qc-prog-t"', 'id="qc-mes-t"');
          sec.setAttribute('aria-labelledby', 'qc-mes-t');
          var ol = sec.querySelector('.qc-barres.pousse');
          if (ol) setTimeout(function () { ol.classList.remove('pousse'); }, 80);
        }
        sec.hidden = !ouvert;
      });
    }
    box.hidden = false;
    box.querySelector('.qc-mes-pl').innerHTML = ks.slice(-8).map(function (k) {   // une perle par semaine, plus claire quand le score est haut
      var x = p.s[k], m = ent(x.m), v = Math.min(ent(x.b), m) / m;
      return '<i' + (k === CLE ? ' class="on"' : '') + ' style="opacity:' + (0.3 + 0.7 * v).toFixed(2) + '"></i>';
    }).join('');
  }

  // ───── le mala du score : une perle par question, rangées de la racine à la couronne puis l'histoire et le yoga (or) ─────
  function sombre(hex, k) {   // la couleur assombrie, pour le bord de la perle
    var n = parseInt(String(hex).slice(1), 16), f = function (v) { return Math.round(v * k); };
    return 'rgb(' + f(n >> 16 & 255) + ',' + f(n >> 8 & 255) + ',' + f(n & 255) + ')';
  }
  function perles(svg, R, QQ) {
    if (!svg) return;
    var xs = QQ.map(function (q, n) {
      var o = q && q.options[(R[n] || [])[0]];
      return { c: q && q.ch != null && COUL[q.ch] ? q.ch : COUL.length, ok: !!(o && o.ok), n: n };
    }).sort(function (a, b) { return a.c - b.c || a.n - b.n; });
    var cols = COUL.concat([OR]), N = xs.length, R0 = 54, r = Math.min(5.2, Math.PI * R0 / (N + 1) * 0.6), d = function (v) { return v.toFixed(2); };
    var pos = function (k) { var a = (-90 + 360 * k / (N + 1)) * Math.PI / 180; return 'cx="' + d(60 + R0 * Math.cos(a)) + '" cy="' + d(60 + R0 * Math.sin(a)) + '"'; };
    var h = '<defs>' + cols.map(function (c, k) {
      return '<radialGradient id="qc-pg' + k + '" cx=".36" cy=".32" r=".72"><stop offset="0" stop-color="#fffaf0"/><stop offset=".3" stop-color="' + c + '"/>'
        + '<stop offset="1" stop-color="' + sombre(c, 0.42) + '"/></radialGradient>'
        + '<radialGradient id="qc-ph' + k + '"><stop offset=".3" stop-color="' + c + '" stop-opacity=".6"/><stop offset="1" stop-color="' + c + '" stop-opacity="0"/></radialGradient>';
    }).join('') + '<radialGradient id="qc-pe" cx=".36" cy=".32" r=".75"><stop offset="0" stop-color="#6b6880"/><stop offset="1" stop-color="#1b1a28"/></radialGradient></defs>'
      + '<circle class="fil" cx="60" cy="60" r="54"/>'
      // la perle de tête du mala, dorée
      + '<g class="qc-pl" style="--k:0"><circle ' + pos(0) + ' r="' + d(r * 2.4) + '" fill="url(#qc-ph' + COUL.length + ')"/><circle ' + pos(0) + ' r="' + d(r * 1.3) + '" fill="url(#qc-pg' + COUL.length + ')"/></g>';
    xs.forEach(function (x, i) {
      var p = pos(i + 1);
      h += '<g class="qc-pl" style="--k:' + (i + 1) + '">' + (x.ok
        ? '<circle ' + p + ' r="' + d(r * 2.2) + '" fill="url(#qc-ph' + x.c + ')"/><circle ' + p + ' r="' + d(r) + '" fill="url(#qc-pg' + x.c + ')"/>'
        : '<circle ' + p + ' r="' + d(r * 0.85) + '" fill="url(#qc-pe)" stroke="' + cols[x.c] + '" stroke-opacity=".5" stroke-width=".6"/>') + '</g>';
    });
    svg.innerHTML = h;
  }

  // ───── le bilan en phrases (18-12) : « Tu connais bien la racine et le cœur. La gorge t'a donné du mal. » ─────
  var DIT = D.dit || {}, SR = D.suite_rang || {};
  function noms(ks, maj) {   // « la racine, le cœur et la couronne », en gras ; maj : en début de phrase
    var xs = ks.map(function (k, n) { var x = (DIT.noms || [])[CH.indexOf(k)] || ''; return '**' + (maj && !n ? x.charAt(0).toUpperCase() + x.slice(1) : x) + '**'; });
    return xs.length > 1 ? xs.slice(0, -1).join(', ') + DIT.et + xs[xs.length - 1] : xs[0] || '';
  }
  function portrait(axes, ordre) {
    if (!DIT.noms) return '';
    var bien = [], moitie = [], mal = [];
    CH.forEach(function (k) { var a = axes[k]; if (a) (a.score >= a.max ? bien : a.score ? moitie : mal).push(k); });
    var n = bien.length, reste = CH.filter(function (k) { return axes[k] && bien.indexOf(k) < 0; });
    if (!n && !reste.length) return '';
    if (!reste.length) return DIT.tous;
    if (n > 3) return fmt(DIT.presque, { n: (DIT.nombres || [])[n] || n, x: noms(reste) });
    if (!n) return DIT.aucun + ' ' + (mal.length ? fmt(DIT.commence0, { x: noms([ordre[0]]) }) : DIT.moitie0);
    return fmt(DIT.forts, { x: noms(bien) }) + ' ' + (!mal.length ? DIT.moitie
      : mal.length > 3 ? fmt(DIT.commence, { x: noms([ordre[0]]) }) : fmt(mal.length > 1 ? DIT.mal : DIT.mal1, { X: noms(mal, true) }));
  }
  function suivant(cle, score, max, pals) {   // « Encore 2 bonnes réponses et ton bouton s'ouvre. »
    if (!SR.n || max !== 20) return '';
    if (score >= max) return SR.r5 || '';
    var p = pals.filter(function (x) { return x.cle === cle; })[0], n = p ? Math.min(max, p.max + 1) - score : 0;
    return n > 0 && SR[cle] ? fmt(n > 1 ? SR.n : SR.une, { n: n, x: SR[cle] }) : '';
  }

  window.MDO_PC = {
    questions: function (cfg) { return semaine(cfg); },
    resultat: function (R, cfg, QQ) {
      var score = 0, A = {}, G = {}, X = {}, ox = [];
      QQ.forEach(function (q, n) {
        var o = q.options[(R[n] || [])[0]], ok = !!(o && o.ok), a = q.ch != null && CH[q.ch] ? CH[q.ch] : 'tradition';
        if (ok) score++;
        a = A[a] || (A[a] = { score: 0, max: 0 }); a.max++; if (ok) a.score++;
        if (q.g) { var g = G[q.g] || (G[q.g] = { score: 0, max: 0 }); g.max++; if (ok) g.score++; }
        ((o && o.tags) || []).forEach(function (t) { if (!X[t]) { X[t] = 0; ox.push(t); } X[t]++; });   // la réponse d'un autre chakra
      });
      var max = QQ.length, axes = {}, pc = {};
      Object.keys(cfg.axes || {}).forEach(function (k) { var x = A[k]; if (x) axes[k] = { score: x.score, max: x.max, pc: Math.round(x.score / x.max * 100) }; });
      NO.forEach(function (g) { var x = G[g]; pc[g] = x ? Math.round(x.score / x.max * 100) : 100; });
      var faux = function (g) { var x = G[g]; return x ? x.max - x.score : 0; };
      var ordre = CH.slice().sort(function (a, b) {   // chakras : le moins réussi d'abord (à égalité, de la racine à la couronne)
        return (axes[a] ? axes[a].pc : 101) - (axes[b] ? axes[b].pc : 101) || CH.indexOf(a) - CH.indexOf(b);
      }).concat(NO.slice().sort(function (a, b) {   // notions : la plus ratée d'abord (rang 8)
        return faux(b) - faux(a) || pc[a] - pc[b] || NO.indexOf(a) - NO.indexOf(b);
      }));
      NO.forEach(function (g) { pc['n_' + g] = G[g] ? G[g].max : 0; });
      [['bas', 0, 3], ['haut', 4, 7], ['mil', 1, 6], ['ch', 0, 7]].forEach(function (z) {   // bas, haut et milieu du corps, les sept chakras
        var s = 0, m = 0; CH.slice(z[1], z[2]).forEach(function (k) { if (axes[k]) { s += axes[k].score; m += axes[k].max; } });
        pc[z[0]] = m ? Math.round(s / m * 100) : 0;
      });
      var fort = function (t) { return Math.min(ordre.indexOf(CH[+t.charAt(1)]), ordre.indexOf(CH[+t.charAt(2)])); };   // le chakra le moins connu des deux
      ox.sort(function (a, b) { return X[b] - X[a] || fort(a) - fort(b) || (a < b ? -1 : 1); });
      ox.forEach(function (t) { pc[t] = X[t]; });
      var dit = portrait(axes, ordre);
      ordre = ordre.concat(ox);
      var s20 = max ? Math.round(score * 20 / max) : 0, pals = cfg.paliers || [];
      var pal = pals.filter(function (p) { return s20 <= p.max; })[0] || pals[pals.length - 1] || {};
      return { cle: pal.cle, score: score, max: max, axes: axes, pc: pc, ordre: ordre, dit: dit, suite: suivant(pal.cle, score, max, pals), nt: G,
        resultat: tx('resultat_court', { score: score, max: max, n: NUM }) || (score + '/' + max) };
    },
    apres: function (el, r, R, QQ, info) {
      var res = el.querySelector('.qc-r'); if (!res) return;
      var sem = res.querySelector('[data-qc-sem]'); if (sem && T.semaine) sem.textContent = tx('semaine', { n: NUM });
      var lu = res.querySelector('[data-qc-lundi]'), d = prochain(); if (lu && d && T.lundi) lu.textContent = tx('lundi', { date: d });
      var fin = el.querySelector('.ot-pc-fin'), tete = res.querySelector('.qc-tete');
      if (fin && tete) tete.parentNode.insertBefore(fin, tete.nextSibling);
      rappel(el);
      // le bilan en phrases, le rang suivant, et le compte de la notion à revoir (« 1 juste sur 3 »)
      var di = res.querySelector('[data-qc-dit]'); if (di && r.dit) { di.innerHTML = riche(r.dit); di.hidden = false; }
      var su = res.querySelector('[data-qc-suite]'); if (su && r.suite) { su.textContent = r.suite; su.hidden = false; }
      var rv = res.querySelector('[data-qc-rev]'), nt = (r.nt || {})[(r.ordre || [])[CH.length]];
      if (rv && nt && nt.score < nt.max && D.sur_n) { rv.textContent = fmt(D.sur_n, { a: nt.score, b: nt.max }); rv.hidden = false; }
      // deux chakras confondus : la bonne réponse après celle qui a été donnée (« HAM » puis LAM, avec une coche)
      chaque(res.querySelectorAll('.qc-lr li[data-echo]'), function (li) {
        var t = (/tag:(x\d\d)/.exec(li.getAttribute('data-si')) || [])[1], ps = li.querySelectorAll('.ot-pc-eco>span'), k = 0;
        QQ.forEach(function (q, n) {
          var o = q.options[(R[n] || [])[0]], bon = q.options.filter(function (x) { return x.ok; })[0];
          if (!o || !o.tags || o.tags.indexOf(t) < 0 || !bon || !ps[k]) return;
          ps[k++].insertAdjacentHTML('beforeend', ' <b class="qc-bon"><span class="ot-sr">' + E(M.t('bonne_rep', { r: '' })) + '</span>' + E(bon.t) + '</b>');
        });
      });
      // le bilan : « 1/2 » au bout de chaque barre (dessinée par le moteur), l'emblème éteint quand rien n'est juste
      chaque(res.querySelectorAll('[data-axes] li[data-axe]'), function (li) {
        var a = (r.axes || {})[li.getAttribute('data-axe')], em = li.querySelector('em'); if (!a) return;
        if (em) em.innerHTML = '<span aria-hidden="true">' + a.score + '/' + a.max + '</span><span class="ot-sr">' + E(a.score + ' ' + (D.sur || '/') + ' ' + a.max) + '</span>';
        if (!a.score) li.classList.add('vide');
      });
      // « Ce que tu as appris » (le corrigé du moteur) : un liseré à la couleur du chakra de chaque question
      var rc = res.querySelector('[data-recap]');
      if (rc) chaque(rc.querySelectorAll('li[data-n]'), function (li) {
        var q = QQ[+li.getAttribute('data-n')];
        if (q && q.ch != null && COUL[q.ch]) li.style.setProperty('--qc', COUL[q.ch]);
      });
      progression(res, r, QQ, info);
      mes();   // la semaine qui vient d'être jouée a sa perle, pour un retour à l'accueil
      savais(res, QQ);
      fiche(res);
      // score qui monte, perles qui s'allument une à une, lotus qui éclot
      var nb = res.querySelector('[data-qc-nb]'), med = res.querySelector('.qc-med'), fini = false, parti = false;
      perles(res.querySelector('[data-qc-perles]'), R, QQ);
      function final() { if (fini) return; fini = true; if (nb) nb.textContent = r.score; }
      if (reduit) { final(); return; }
      if (nb) nb.textContent = '0';
      if (med) med.classList.add('qc-eclot');
      requestAnimationFrame(function () { requestAnimationFrame(function () {
        if (fini) return;
        parti = true;
        var t0 = performance.now();
        (function compte(t) {
          var k = Math.min(1, (t - t0) / 1400), v = Math.round(r.score * (1 - Math.pow(1 - k, 3)));
          if (nb && !fini) nb.textContent = v;
          if (k < 1 && !fini) requestAnimationFrame(compte);
        })(t0);
      }); });
      setTimeout(function () { if (!parti || (nb && nb.textContent !== String(r.score))) final(); }, 2600);   // page en arrière-plan : état final
      setTimeout(function () { if (med) med.classList.remove('qc-eclot'); }, 3600);   // animations finies (ou jamais parties) : état final
    }
  };

  function accueil() {
    var s = document.querySelector('[data-qc-semaine]'); if (!s || !T.semaine) return;
    var p = plage();
    s.innerHTML = '<b>' + E(tx('semaine', { n: NUM })) + '</b>' + (p ? '<span>' + E(p) + '</span>' : '');
    s.hidden = false;
    mes();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', accueil); else accueil();
})();
