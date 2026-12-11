/* MeditaDream · test sommeil (11-12-2026). Dépend de commun.js (window.MDO) ; parcours.js lit window.MDO_PC.
   Pendant le quiz : l'icône et le nom de l'habitude de chaque question (crochet « etape »).
   Au résultat : la carte du sommeil (une lune par habitude : nouvelle lune 0 → pleine lune 3), trois points forts
   (réponses à 2 ou 3, les meilleures d'abord), trois pistes (réponses à 0 ou 1, les plus faibles d'abord, complétées
   par des réponses à 2 s'il en manque) et le rappel du résultat précédent gardé dans ce navigateur (mdo_sommeil_dernier,
   écrit par parcours.js juste après ; muet quand on « revoit » ce même résultat). Rien n'est envoyé ailleurs. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var S = (M.D || {}).sommeil || {}, H = S.habitudes || {}, L = S.lunes || [], ET = S.etats || [];
  var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  function valeur(q, r) {
    var o = q && q.options && q.options[(r || [])[0]];
    return o ? (+o.v || 0) : 0;
  }
  function jours(t) {   // jours de calendrier écoulés depuis t
    var a = new Date(t), b = new Date(); a.setHours(0, 0, 0, 0); b.setHours(0, 0, 0, 0);
    return Math.round((b - a) / 864e5);
  }
  function avant(el, r, p) {
    var x = el.querySelector('.sm-avant');
    if (!x || !p || p.score == null || !p.t) return;
    var j = jours(p.t), d = r.score - p.score;
    var q = j <= 0 ? M.t('auj') : j === 1 ? M.t('hier') : M.t('jours', { n: j });
    var u = Math.abs(d) === 1 ? M.t('pt') : M.t('pts');
    x.textContent = M.t('avant', { quand: q, s: p.score, m: p.max }) + ' '
      + (d < 0 ? M.t('baisse', { n: -d, u: u }) : d > 0 ? M.t('hausse', { n: d, u: u }) : M.t('egal'));
    x.hidden = false;
  }
  function ligne(it, cle) {
    var h = H[it.id] || {};
    return '<li><span class="sm-lu">' + (L[it.v] || '') + '</span><span><b>' + E(h.court) + '</b>' + E(h[cle]) + '</span></li>';
  }

  // « revoir » (écran d'accueil) remontre le dernier résultat : on le note avant que parcours.js ne l'affiche
  var revu = false;
  document.addEventListener('click', function (e) {
    if (e.target && e.target.closest && e.target.closest('.ot-pc-revoir')) revu = true;
  }, true);

  window.MDO_PC = {
    etape: function (i, rep, Q) {
      var q = Q[i] || {}, d = document.querySelector('.sm-qd'); if (!d) return;
      Array.prototype.forEach.call(d.querySelectorAll('.sm-qi'), function (s) { s.classList.toggle('on', s.getAttribute('data-h') === q.id); });
      var l = d.querySelector('.sm-ql'); if (l) l.textContent = (H[q.id] || {}).court || '';
    },
    apres: function (el, r, rep, Q) {
      var av = el.querySelector('.sm-avant'); if (av) av.hidden = true;
      if (!revu) avant(el, r, M.lit((M.D.cle || 'sommeil') + '_dernier', null));
      revu = false;
      var its = (Q || []).map(function (q, n) { return { id: q.id, v: valeur(q, rep[n]), n: n }; });
      var carte = el.querySelector('[data-carte]');
      if (carte) carte.innerHTML = its.map(function (it, k) {
        return '<li style="--i:' + k + '"><span class="sm-lu">' + (L[it.v] || '') + '</span><span class="sm-c">' + E((H[it.id] || {}).court)
          + '<span class="sm-vh">' + E(S.dp || ': ') + E(String(ET[it.v] || '').toLowerCase()) + '</span></span></li>';
      }).join('');
      var forts = its.filter(function (it) { return it.v >= 2; })
        .sort(function (a, b) { return b.v - a.v || a.n - b.n; }).slice(0, 3);
      var pris = {}; forts.forEach(function (it) { pris[it.id] = 1; });
      var pistes = its.filter(function (it) { return it.v <= 1; }).sort(function (a, b) { return a.v - b.v || a.n - b.n; })
        .concat(its.filter(function (it) { return it.v === 2 && !pris[it.id]; })).slice(0, 3);
      var f = el.querySelector('[data-forts]'), p = el.querySelector('[data-pistes]');
      if (f) f.innerHTML = forts.length ? forts.map(function (it) { return ligne(it, 'fort'); }).join('') : '<li class="sm-vide">' + E(S.vide_forts) + '</li>';
      if (p) p.innerHTML = pistes.length ? pistes.map(function (it) { return ligne(it, 'piste'); }).join('') : '<li class="sm-vide">' + E(S.vide_pistes) + '</li>';
    }
  };
})();
