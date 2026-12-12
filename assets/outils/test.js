/* MeditaDream · test méditation (11-12-2026, quatorze questions). Dépend de commun.js (window.MDO) ; chargé avant
   parcours.js, qui lit window.MDO_PC. La boussole : dès qu'une réponse est choisie, l'aiguille prend la direction moyenne
   des réponses déjà données (chaque famille tire vers son médaillon avec ses points), puis pointe vers la famille
   gagnante ; elle y va comme une vraie aiguille aimantée (elle dépasse un peu, revient, se pose), sauf avec « réduire les
   animations ». Le résultat : la première phrase du « pourquoi » reprend tes réponses, le classement prend l'icône et la
   couleur de chaque famille, et cinq séances sont choisies parmi celles de la famille selon ton temps, ton expérience et
   tes réponses (étiquettes communes ; pas de séance qui réveille pour qui cherche le sommeil) ; une ligne dit pour quoi
   elles ont été choisies. Sur téléphone, la boussole se glisse dans l'écran affiché. Rien n'est envoyé ailleurs.
   12-12 (tour 3) : « Ton plan 7 jours » prend l'adresse du programme réglée sur tes réponses (#pg-intention-minutes-
   expérience-moment-heure) et sa ligne (« Moins de stress · 10 min · le soir ») ; au retour sur la page, l'aiguille se
   pose sur la famille de ton dernier résultat (gardé par parcours.js) au lieu de chercher. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = (M.D || {}).te || {}, P = ((M.D || {}).parcours || {}).profils || {};
  var F = D.familles || [];
  var te = document.querySelector('.te'); if (!te || !F.length) return;
  var bo = te.querySelector('.te-bo'), ai = te.querySelector('.te-ai'), ai2 = te.querySelector('.te-ai2');
  var capK = te.querySelector('.te-cap-k'), capN = te.querySelector('.te-cap-n');
  var md = {};
  [].forEach.call(te.querySelectorAll('.te-md[data-te-f]'), function (g) { md[g.getAttribute('data-te-f')] = g; });
  var mq = window.matchMedia ? window.matchMedia('(max-width: 860px)') : { matches: false };
  var etat = 'intro', angle = 0, anim = null;

  function nom(k) { return (P[k] || {}).nom || ''; }
  function legende(k, n) { if (capK) capK.textContent = k; if (capN) capN.textContent = n; }
  function allume(k) { for (var f in md) md[f].classList.toggle('on', f === k); }

  // Téléphone : la boussole vit dans l'écran affiché (accueil, sous la barre de progression, haut du résultat)
  function place() {
    var root = te.querySelector('.ot-pc'); if (!root || !bo) return;
    var cible = te, avant = te.firstChild;
    if (mq.matches) {
      var ec = root.querySelector('[data-ecran="' + etat + '"]');
      if (ec) {
        cible = ec;
        var top = etat === 'q' ? ec.querySelector('.ot-pc-top') : null;
        avant = top ? top.nextSibling : ec.firstChild;
      }
    }
    if (avant === bo || (bo.parentNode === cible && bo.nextSibling === avant)) return;
    cible.insertBefore(bo, avant || null);
  }
  if (mq.addEventListener) mq.addEventListener('change', place); else if (mq.addListener) mq.addListener(place);

  function lu(x) {   // angle affiché d'un élément tourné (degrés, entre -180 et 180)
    var m = x ? getComputedStyle(x).transform : '', v = m && m.match(/matrix\(([^)]+)\)/);
    if (!v) return 0;
    var p = v[1].split(',');
    return Math.atan2(+p[1], +p[0]) * 180 / Math.PI;
  }
  // reprend l'angle de l'aiguille qui tournait sur l'accueil, pour partir de là sans saut
  function fige() {
    if (!ai || !ai2 || te.hasAttribute('data-te-dernier')) return;   // posée sur la famille d'avant : elle part de là
    angle = lu(ai2);
    ai.style.transform = 'rotate(' + angle.toFixed(1) + 'deg)';
  }
  function passe(x) {   // place() même sans changement d'état : l'écran du résultat a pu être réécrit
    if (x !== etat) {
      if (etat === 'intro') fige();
      etat = x; te.setAttribute('data-etat', x);
    }
    place();
  }
  // tourne par le plus court chemin, en ressort amorti : l'aiguille dépasse un peu sa cible, revient, puis se pose
  function vise(a) {
    if (!ai) return;
    var d = ((a - angle) % 360 + 540) % 360 - 180, de = angle;
    if (Math.abs(d) < 0.4) return;   // même cible : l'aiguille finit tranquillement son mouvement
    if (anim) {   // une rotation en cours : on repart de l'angle réellement affiché
      var vu = lu(ai);
      de = angle + (((vu - angle) % 360 + 540) % 360 - 180);
      try { anim.cancel(); } catch (e) {}
      anim = null;
    }
    angle += d;
    ai.style.transform = 'rotate(' + angle.toFixed(1) + 'deg)';
    if (M.reduit || !ai.animate || Math.abs(angle - de) < 0.4) return;
    var k = [], N = 30, ec = angle - de;
    for (var n = 0; n <= N; n++) {
      var t = n / N, x = n === N ? 1 : 1 - Math.exp(-5.4 * t) * Math.cos(9.6 * t);
      k.push({ transform: 'rotate(' + (de + ec * x).toFixed(2) + 'deg)' });
    }
    anim = ai.animate(k, { duration: Math.min(1700, 900 + Math.abs(ec) * 4), easing: 'linear' });
    anim.onfinish = function () { anim = null; };
  }
  function cap(k) { return F.indexOf(k) * 360 / F.length; }

  function points(rep, Q, n) {   // points de chaque famille pour les n premières réponses
    var p = {};
    F.forEach(function (f) { p[f] = 0; });
    for (var i = 0; i < n && i < Q.length; i++) {
      (rep[i] || []).forEach(function (j) {
        var o = Q[i].options[j];
        if (o && o.p) for (var f in o.p) if (p[f] != null) p[f] += +o.p[f] || 0;
      });
    }
    return p;
  }
  function possibles(Q) {   // meilleur total possible de chaque famille (comme parcours.js, pourcent « accord »)
    var p = {};
    F.forEach(function (f) { p[f] = 0; });
    Q.forEach(function (q) {
      F.forEach(function (f) { p[f] += Math.max.apply(null, [0].concat(q.options.map(function (o) { return +((o.p || {})[f]) || 0; }))); });
    });
    return p;
  }
  function idx(Q, id) { for (var i = 0; i < Q.length; i++) if (Q[i].id === id) return i; return -1; }
  function choix(rep, Q, id) { var i = idx(Q, id); return i >= 0 && rep[i] && rep[i].length ? rep[i][0] : -1; }
  function etiquettes(rep, Q) {   // étiquettes de toutes les réponses choisies
    var e = {};
    Q.forEach(function (q, n) {
      (rep[n] || []).forEach(function (j) { var o = q.options[j]; ((o && o.tags) || []).forEach(function (g) { e[g] = 1; }); });
    });
    return e;
  }

  // coût d'une séance pour un temps visé t et une expérience nv (plus petit = mieux)
  function cout(m, lv, t, nv) {
    var d = m - t, c = d > 0 ? d / t * 1.4 : -d / t;
    if (nv === 0) c += lv === 2 ? 3 : lv === 1 ? 0.15 : 0;
    else if (nv === 1) c += lv === 2 ? 0.8 : 0;
    else c += lv === 0 ? 0.25 : 0;
    return c;
  }

  // l'aiguille suit les n premières réponses : direction moyenne (chaque famille tire vers son médaillon avec ses points)
  function oriente(rep, Q, n) {
    var p = points(rep, Q, n), x = 0, y = 0, tete = null;
    F.forEach(function (f) {
      var a = cap(f) * Math.PI / 180;
      x += p[f] * Math.sin(a); y += p[f] * Math.cos(a);
      if (tete === null || p[f] > p[tete]) tete = f;
    });
    if (tete && p[tete] > 0) {
      if (x * x + y * y > 0.01) vise(Math.atan2(x, y) * 180 / Math.PI); else vise(cap(tete));
      allume(tete); legende(M.t('te_kq'), nom(tete));
    } else { allume(null); legende(M.t('te_k1'), M.t('te_n1')); }
  }
  // dès qu'une réponse est choisie (sans attendre « Suivant ») : parcours.js a déjà noté la réponse, l'événement remonte
  var cour = null;
  te.addEventListener('change', function (e) {
    var t = e.target;
    if (!cour || etat !== 'q' || !t || !t.closest || !t.closest('.ot-pc-opts')) return;
    oriente(cour.rep, cour.Q, cour.i + 1);
  });

  window.MDO_PC = {
    etape: function (i, rep, Q) {
      passe('q');
      cour = { i: i, rep: rep, Q: Q };
      oriente(rep, Q, i);
    },
    apres: function (el, r, rep, Q) {
      passe('res');
      vise(cap(r.cle)); allume(r.cle); legende(M.t('te_kr'), nom(r.cle));
      var p = points(rep, Q, Q.length), mx = possibles(Q);
      F.forEach(function (f) { if (md[f]) md[f].style.setProperty('--k', (0.8 + 0.45 * (mx[f] ? p[f] / mx[f] : 0)).toFixed(3)); });
      // classement : chaque ligne prend l'icône et la couleur de sa famille
      var cl = D.couleurs || {};
      [].forEach.call(el.querySelectorAll('.ot-cl li'), function (li) {
        var s = li.querySelector('span'), t = s ? s.textContent : '';
        F.forEach(function (f) {
          if (nom(f) !== t) return;
          li.setAttribute('data-te-f', f);
          if (cl[f]) li.style.setProperty('--acc-rgb', cl[f]);
        });
      });
      // pourquoi : ce que tu cherches et ce qui t'aide
      var b = choix(rep, Q, 'but'), a = choix(rep, Q, 'aide'), pq = el.querySelector('[data-te-pq]');
      if (pq && b >= 0 && a >= 0 && D.but && D.aide) pq.textContent = M.t('te_pq', { but: D.but[b], aide: D.aide[a] });
      // cinq séances selon ton temps, ton expérience et tes réponses
      var tc = choix(rep, Q, 'temps'), nc = choix(rep, Q, 'niveau'), mc = choix(rep, Q, 'moment');
      var ul = el.querySelector('[data-te-seances]');
      if (ul) {
        var t = (D.temps || [])[tc] || 10, nv = nc >= 0 ? (D.niveaux || [])[nc] : 1, e = etiquettes(rep, Q);
        var li = [].slice.call(ul.children);
        li.forEach(function (x, rang) {
          var et = (x.getAttribute('data-tags') || '').split(/\s+/).filter(Boolean), commun = 0;
          et.forEach(function (g) { if (e[g]) commun++; });
          x._c = cout(+x.getAttribute('data-min') || t, +x.getAttribute('data-niv'), t, nv) + rang * 0.02 - 0.32 * Math.min(3, commun)
            + (e['sans-souffle'] && et.indexOf('souffle') >= 0 ? 0.9 : 0) + (e.sommeil && et.indexOf('eveil') >= 0 ? 0.6 : 0);
        });
        li.sort(function (u, v) { return u._c - v._c; });
        li.forEach(function (x, n) { x.hidden = n >= 5; ul.appendChild(x); });
      }
      // la ligne qui dit pour quoi ces séances ont été choisies
      var sl = el.querySelector('[data-te-sl]');
      if (sl && tc >= 0 && mc >= 0 && nc >= 0 && D.temps_f && D.moment_f && D.niveau_f) {
        sl.textContent = M.t('te_sl', { temps: D.temps_f[tc], moment: D.moment_f[mc], niveau: D.niveau_f[nc] });
        sl.hidden = false;
      }
      // tour 3 : « Ton plan 7 jours » réglé sur tes réponses (intention, temps, expérience, moment et son heure)
      var pl = D.plan || {}, pa = el.querySelector('[data-te-plan]');
      if (pa && pl.o && b >= 0 && tc >= 0 && nc >= 0 && mc >= 0) {
        var po = pl.o[b], pm = (D.temps || [])[tc], pn = (D.niveaux || [])[nc], pmo = (pl.mo || [])[mc], ph = (pl.h || {})[pmo];
        if (po && pm && pn != null && pmo && ph) {
          pa.setAttribute('href', pa.getAttribute('href').split('#')[0] + '#pg-' + [po, pm, pn, pmo, ph].join('-'));
          var pe = pa.querySelector('em');
          if (pe) pe.textContent = M.t('te_plan_l', { obj: (pl.noms || {})[po] || '', min: pm, moment: (pl.moments || {})[pmo] || '' });
        }
      }
    }
  };
  // tour 3 : résultat gardé. Au retour, l'aiguille se pose sur la famille de la dernière fois et frémit, son médaillon
  // brille, la légende le dit ; « Commencer » repart de là
  var dern = M.lit((M.D.cle || 'test') + '_dernier', null), dk = dern && F.indexOf(dern.cle) >= 0 ? dern.cle : null;
  if (dk && ai && nom(dk)) {
    te.setAttribute('data-te-dernier', '');
    angle = cap(dk); ai.style.transform = 'rotate(' + angle.toFixed(1) + 'deg)';
    allume(dk); legende(M.t('te_kd'), nom(dk));
  }
  place();
})();
