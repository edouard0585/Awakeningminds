/* MeditaDream · test méditation (11-12-2026). Dépend de commun.js (window.MDO) ; chargé avant parcours.js, qui lit
   window.MDO_PC. La boussole : à chaque question, l'aiguille prend la direction moyenne des réponses déjà données
   (chaque famille tire vers son médaillon avec ses points), puis pointe vers la famille gagnante. Le résultat : la
   première phrase du « pourquoi » reprend tes réponses, et cinq séances sont choisies parmi celles de la famille selon
   ton temps et ton expérience. Sur téléphone, la boussole se glisse dans l'écran affiché. Rien n'est envoyé ailleurs. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = (M.D || {}).te || {}, P = ((M.D || {}).parcours || {}).profils || {};
  var F = D.familles || [];
  var te = document.querySelector('.te'); if (!te || !F.length) return;
  var bo = te.querySelector('.te-bo'), ai = te.querySelector('.te-ai'), ai2 = te.querySelector('.te-ai2');
  var capK = te.querySelector('.te-cap-k'), capN = te.querySelector('.te-cap-n');
  var md = {};
  [].forEach.call(te.querySelectorAll('[data-te-f]'), function (g) { md[g.getAttribute('data-te-f')] = g; });
  var mq = window.matchMedia ? window.matchMedia('(max-width: 860px)') : { matches: false };
  var etat = 'intro', angle = 0;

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

  // reprend l'angle de l'aiguille qui tournait sur l'accueil, pour partir de là sans saut
  function fige() {
    if (!ai || !ai2) return;
    var a = 0, m = getComputedStyle(ai2).transform, v = m && m.match(/matrix\(([^)]+)\)/);
    if (v) { var p = v[1].split(','); a = Math.atan2(+p[1], +p[0]) * 180 / Math.PI; }
    ai.style.transition = 'none'; angle = a; ai.style.transform = 'rotate(' + a.toFixed(1) + 'deg)';
    void ai.getBoundingClientRect();
    ai.style.transition = '';
  }
  function passe(x) {   // place() même sans changement d'état : l'écran du résultat a pu être réécrit
    if (x !== etat) {
      if (etat === 'intro') fige();
      etat = x; te.setAttribute('data-etat', x);
    }
    place();
  }
  function vise(a) {   // tourne par le plus court chemin
    var d = ((a - angle) % 360 + 540) % 360 - 180;
    angle += d;
    if (ai) ai.style.transform = 'rotate(' + angle.toFixed(1) + 'deg)';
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

  // coût d'une séance pour un temps visé t et une expérience nv (plus petit = mieux)
  function cout(m, lv, t, nv) {
    var d = m - t, c = d > 0 ? d / t * 1.4 : -d / t;
    if (nv === 0) c += lv === 2 ? 3 : lv === 1 ? 0.15 : 0;
    else if (nv === 1) c += lv === 2 ? 0.8 : 0;
    else c += lv === 0 ? 0.25 : 0;
    return c;
  }

  window.MDO_PC = {
    etape: function (i, rep, Q) {
      passe('q');
      var p = points(rep, Q, i), x = 0, y = 0, tete = null;
      F.forEach(function (f) {
        var a = cap(f) * Math.PI / 180;
        x += p[f] * Math.sin(a); y += p[f] * Math.cos(a);
        if (tete === null || p[f] > p[tete]) tete = f;
      });
      if (tete && p[tete] > 0) {
        if (x * x + y * y > 0.01) vise(Math.atan2(x, y) * 180 / Math.PI); else vise(cap(tete));
        allume(tete); legende(M.t('te_kq'), nom(tete));
      } else { allume(null); legende(M.t('te_k1'), M.t('te_n1')); }
    },
    apres: function (el, r, rep, Q) {
      passe('res');
      vise(cap(r.cle)); allume(r.cle); legende(M.t('te_kr'), nom(r.cle));
      var p = points(rep, Q, Q.length), mx = possibles(Q);
      F.forEach(function (f) { if (md[f]) md[f].style.setProperty('--k', (0.8 + 0.45 * (mx[f] ? p[f] / mx[f] : 0)).toFixed(3)); });
      // classement : chaque barre dans la couleur de sa famille
      var cl = D.couleurs || {};
      [].forEach.call(el.querySelectorAll('.ot-cl li'), function (li) {
        var s = li.querySelector('span'), t = s ? s.textContent : '';
        F.forEach(function (f) { if (nom(f) === t && cl[f]) li.style.setProperty('--acc-rgb', cl[f]); });
      });
      // pourquoi : ce que tu cherches et ce qui t'aide
      var b = choix(rep, Q, 'but'), a = choix(rep, Q, 'aide'), pq = el.querySelector('[data-te-pq]');
      if (pq && b >= 0 && a >= 0 && D.but && D.aide) pq.textContent = M.t('te_pq', { but: D.but[b], aide: D.aide[a] });
      // cinq séances selon ton temps et ton expérience
      var ul = el.querySelector('[data-te-seances]');
      if (ul) {
        var tc = choix(rep, Q, 'temps'), nc = choix(rep, Q, 'niveau');
        var t = (D.temps || [])[tc] || 10, nv = nc >= 0 ? (D.niveaux || [])[nc] : 1;
        var li = [].slice.call(ul.children);
        li.forEach(function (x, rang) { x._c = cout(+x.getAttribute('data-min') || t, +x.getAttribute('data-niv'), t, nv) + rang * 0.02; });
        li.sort(function (u, v) { return u._c - v._c; });
        li.forEach(function (x, n) { x.hidden = n >= 5; ul.appendChild(x); });
      }
    }
  };
  place();
})();
