/* MeditaDream · test sommeil (11-12-2026, 20 questions). Dépend de commun.js (window.MDO) ; parcours.js lit window.MDO_PC.
   Calcul (crochet « resultat ») : le total, le profil, les sous-scores des quatre temps de la nuit (axes) et le classement
   r.ordre : les 4 temps du plus bas au plus haut (rang 1 = ce qui freine le plus), puis les habitudes à travailler
   (réponse à 2 ou moins), de la plus basse à la moins basse (rang 5 = le premier pas, rangs 5 à 7 = les trois conseils).
   Un ancien passage à 10 questions garde son profil : son total est ramené au barème complet.
   Pendant le quiz : l'illustration peinte et le nom de l'habitude (crochet « etape »).
   Au résultat (crochet « apres ») : la lune-jauge qui s'éclaire selon le score, la carte du sommeil (une lune peinte par
   habitude, rangée par temps), trois points forts, les conseils et le premier pas avec leur illustration, les outils du
   temps le plus bas d'abord, et le rappel du passage précédent (mdo_sommeil_dernier, écrit par parcours.js juste après ;
   muet quand on « revoit » ce même résultat). Rien n'est envoyé ailleurs.
   12-12 (tour 3) : « Refaire dans deux semaines » rejoint les boutons de fin : un rendez-vous daté dans quatorze jours
   (rappel.js, sans RRULE) ; au retour, la comparaison ci-dessus fait le reste. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = M.D || {}, S = D.sommeil || {}, H = S.habitudes || {}, IC = S.icones || {}, L = S.lunes || [], PR = S.priorite || [];
  var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var chaque = function (xs, f) { Array.prototype.forEach.call(xs || [], f); };
  var uid = 0;

  function valeur(q, js) {
    var o = q && q.options && q.options[(js || [])[0]];
    return o ? (+o.v || 0) : 0;
  }
  function maxQ(q) {
    var m = 0; chaque((q && q.options) || [], function (o) { m = Math.max(m, +o.v || 0); });
    return m;
  }
  function jours(t) {   // jours de calendrier écoulés depuis t
    var a = new Date(t), b = new Date(); a.setHours(0, 0, 0, 0); b.setHours(0, 0, 0, 0);
    return Math.round((b - a) / 864e5);
  }
  function avant(el, r, p) {   // « La dernière fois… » : seulement si le test avait le même nombre de questions
    var x = el.querySelector('.sm-avant');
    if (!x || !p || p.score == null || !p.t) return;
    if (p.max != null && r.max != null && +p.max !== +r.max) return;
    var j = jours(p.t), d = r.score - p.score;
    var q = j <= 0 ? M.t('auj') : j === 1 ? M.t('hier') : M.t('jours', { n: j });
    var u = Math.abs(d) === 1 ? M.t('pt') : M.t('pts');
    x.textContent = M.t('avant', { quand: q, s: p.score, m: p.max }) + ' '
      + (d < 0 ? M.t('baisse', { n: -d, u: u }) : d > 0 ? M.t('hausse', { n: d, u: u }) : M.t('egal'));
    x.hidden = false;
  }

  // ───── la lune-jauge : une ombre peinte recouvre la pleine lune ; la part éclairée (à droite) suit le score ─────
  var CX = 48.9, CY = 48.9, RL = 45.4;   // disque de la lune dans l'image (pleine-lune-doree), en unités du viewBox 100
  function ombre(k) {   // part sombre d'une lune éclairée à k (0 → 1) : moitié gauche ± demi-ellipse du terminateur
    var m = 9, rx = Math.abs(1 - 2 * k) * RL, s = k < 0.5 ? 0 : 1;
    return 'M' + CX + ' ' + (CY - RL - m).toFixed(1) + 'H' + (CX - RL - m).toFixed(1) + 'V' + (CY + RL + m).toFixed(1) + 'H' + CX
      + 'V' + (CY + RL).toFixed(1) + 'A' + rx.toFixed(2) + ' ' + RL + ' 0 0 ' + s + ' ' + CX + ' ' + (CY - RL).toFixed(1) + 'Z';
  }
  function jauge(el, k) {
    var box = el.querySelector('.sm-jl'), svg = box && box.querySelector('svg');
    if (!svg) return;
    k = Math.max(0, Math.min(1, k || 0));
    var id = 'sm-j' + (++uid);
    svg.innerHTML = '<defs><clipPath id="' + id + 'c"><circle cx="' + CX + '" cy="' + CY + '" r="' + (RL + 0.6) + '"/></clipPath>'
      + '<filter id="' + id + 'f" x="-25%" y="-25%" width="150%" height="150%"><feGaussianBlur stdDeviation="2.6"/></filter>'
      + '<radialGradient id="' + id + 'g" cx="40%" cy="42%" r="70%"><stop offset="0" stop-color="#202a5c"/><stop offset="1" stop-color="#080b22"/></radialGradient></defs>'
      + '<g clip-path="url(#' + id + 'c)"><path fill="url(#' + id + 'g)" fill-opacity=".84" filter="url(#' + id + 'f)"/></g>';
    var p = svg.querySelector('path');
    function pose(x) { p.setAttribute('d', ombre(x)); box.style.setProperty('--k', x.toFixed(3)); }
    if (M.reduit) { pose(k); return; }
    pose(0);
    var t0 = 0, duree = 1700;
    function pas() {   // minuterie (et non requestAnimationFrame) : la lune finit de s'éclairer même dans un onglet en arrière-plan
      var t = Date.now(); if (!t0) t0 = t;
      var u = Math.min(1, (t - t0) / duree), e = 1 - Math.pow(1 - u, 3);
      pose(k * e);
      if (u < 1) setTimeout(pas, 16);
    }
    setTimeout(pas, 380);
  }

  // tour 3 : « Refaire dans deux semaines » (le fichier d'agenda est fait ici, rien n'est envoyé)
  function rappel(el) {
    var fin = el.querySelector('.ot-pc-fin'), tr = document.querySelector('template[data-sm-rap]'), R = window.MDO_RAPPEL;
    if (!fin || !tr || !tr.content || !R || fin.querySelector('.sm-rap')) return;
    var fr = tr.content.cloneNode(true), bt = fr.querySelector('.sm-rap'), pp = fr.querySelector('.sm-rap-p');
    if (!bt || !pp) return;
    fin.appendChild(bt); fin.parentNode.insertBefore(pp, fin.nextSibling);
    bt.addEventListener('click', function () {
      var d = R.dans(14);
      R.ics({ dates: [d], duree: 10, titre: M.t('rap_titre'), texte: M.t('rap_desc'), fichier: M.t('rap_fichier') });
      pp.textContent = M.t('rap_ok', { date: R.date(d), h: R.heure(d.getHours() * 60 + d.getMinutes()) });
    });
  }

  window.MDO_PC = {
    resultat: function (R, cfg, Q) {
      var A = cfg.axes || {}, cles = Object.keys(A), ax = {}, faibles = {}, its = [], score = 0, max = 0, plein = 0;
      chaque(cfg.questions, function (q) { plein += maxQ(q); });
      chaque(Q, function (q, n) {
        if (!q) return;
        var v = valeur(q, R[n]), m = maxQ(q), k = q.axe;
        score += v; max += m;
        its.push({ id: q.id, v: v, n: n, axe: k });
        if (!k) return;
        if (!ax[k]) { ax[k] = { score: 0, max: 0 }; if (cles.indexOf(k) < 0) cles.push(k); }
        ax[k].score += v; ax[k].max += m;
        if (v <= 1) faibles[k] = (faibles[k] || 0) + 1;
      });
      var axes = {};
      cles.forEach(function (k) {
        if (!ax[k]) return;
        ax[k].pc = ax[k].max ? Math.min(100, Math.round(Math.max(0, ax[k].score) / ax[k].max * 100)) : 0;
        axes[k] = ax[k];
      });
      var t = max ? score * (plein || max) / max : 0;   // ancien passage (moins de questions) : même barème que le test complet
      var P = cfg.paliers || [], pal = P.filter(function (p) { return t <= p.max + 1e-9; })[0] || P[P.length - 1] || {};
      // les temps, du plus bas au plus haut ; à égalité, celui qui a le plus de réponses faibles passe devant
      var ordre = cles.slice().sort(function (a, b) {
        var x = axes[a], y = axes[b];
        if (!x || !y) return (x ? 0 : 1) - (y ? 0 : 1) || cles.indexOf(a) - cles.indexOf(b);
        return x.pc - y.pc || (faibles[b] || 0) - (faibles[a] || 0) || cles.indexOf(a) - cles.indexOf(b);
      });
      var rangAxe = function (k) { var i = ordre.indexOf(k); return i < 0 ? 9 : i; };
      var prio = function (id) { var i = PR.indexOf(id); return i < 0 ? 99 : i; };
      // les habitudes à travailler : la plus basse d'abord, puis celle du temps le plus bas, puis la plus simple à changer
      its.filter(function (it) { return it.v <= 2; }).sort(function (a, b) {
        return a.v - b.v || rangAxe(a.axe) - rangAxe(b.axe) || prio(a.id) - prio(b.id) || a.n - b.n;
      }).forEach(function (it) { ordre.push(it.id); });
      return { score: score, max: max, cle: pal.cle, resultat: pal.nom || (score + '/' + max), axes: axes, ordre: ordre, classement: [] };
    },
    etape: function (i, rep, Q) {
      var q = Q[i] || {}, d = document.querySelector('.sm-qd'); if (!d) return;
      chaque(d.querySelectorAll('.sm-qi'), function (s) { s.classList.toggle('on', s.getAttribute('data-h') === String(q.id)); });
      if (q.axe) d.setAttribute('data-axe', q.axe);
      var l = d.querySelector('.sm-ql'); if (l) l.textContent = q.court || (H[q.id] || {}).court || '';
    },
    apres: function (el, r, R, Q, info) {
      rappel(el);
      var O = r.ordre || [];
      var rang = function (k) { var i = O.indexOf(k); return i < 0 ? 99 : i + 1; };
      var its = (Q || []).map(function (q, n) { return { id: q.id, v: valeur(q, R[n]), n: n, axe: q.axe }; });
      var ico = function (id) { return '<span class="sm-hi">' + (IC[id] || '') + '</span>'; };
      // rappel du passage précédent (pas quand on revoit ce même résultat)
      var av = el.querySelector('.sm-avant'); if (av) av.hidden = true;
      if (!(info && info.revoir)) avant(el, r, M.lit((D.cle || 'sommeil') + '_dernier', null));
      jauge(el, r.max ? r.score / r.max : 0);
      // la carte : une lune par habitude, rangées par temps (ordre fixe, pour comparer d'un passage à l'autre)
      var A = (D.parcours || {}).axes || {}, carte = el.querySelector('[data-carte]'), n0 = 0;
      if (carte) carte.innerHTML = Object.keys(A).map(function (k) {
        var xs = its.filter(function (it) { return it.axe === k; });
        if (!xs.length) return '';
        return '<div class="sm-g" data-axe="' + E(k) + '"><p class="sm-gt">' + E(A[k].nom || k) + '</p><ul class="sm-lunes">'
          + xs.map(function (it) {
            return '<li class="v' + it.v + '" style="--i:' + (n0++) + '">' + (L[it.v] || '') + '<span class="sm-c">' + E((H[it.id] || {}).court) + '</span></li>';
          }).join('') + '</ul></div>';
      }).join('');
      // points forts : les meilleures réponses, du temps le plus solide d'abord, un temps différent pour chacune tant que
      // c'est possible ; jamais une habitude déjà en conseil
      var rA = function (k) { var i = O.indexOf(k); return i < 0 ? 0 : i; };
      var cand = its.filter(function (it) { return it.v >= 2 && rang(it.id) > 7; })
        .sort(function (a, b) { return b.v - a.v || rA(b.axe) - rA(a.axe) || a.n - b.n; });
      var forts = [], pris = {};
      cand.forEach(function (it) { if (forts.length < 3 && it.v === cand[0].v && !pris[it.axe]) { pris[it.axe] = 1; forts.push(it); } });
      cand.forEach(function (it) { if (forts.length < 3 && forts.indexOf(it) < 0) forts.push(it); });
      var f = el.querySelector('[data-forts]');
      if (f) f.innerHTML = forts.length ? forts.map(function (it) {
        var h = H[it.id] || {};
        return '<li>' + ico(it.id) + '<span><b>' + E(h.court) + '</b>' + E(h.fort) + '</span></li>';
      }).join('') : '<li class="sm-vide">' + E(S.vide_forts) + '</li>';
      // conseils (choisis par data-si) : dans l'ordre du classement, chacun avec son illustration
      var cs = el.querySelector('[data-conseils]');
      if (cs) {
        var lis = Array.prototype.slice.call(cs.querySelectorAll('li[data-h]'));
        lis.sort(function (a, b) { return rang(a.getAttribute('data-h')) - rang(b.getAttribute('data-h')); });
        lis.forEach(function (li) { li.insertAdjacentHTML('afterbegin', ico(li.getAttribute('data-h'))); cs.appendChild(li); });
      }
      chaque(el.querySelectorAll('[data-soir] p[data-h]'), function (p) { p.insertAdjacentHTML('afterbegin', ico(p.getAttribute('data-h'))); });
      // outils : celui du temps le plus bas d'abord
      var ou = el.querySelector('[data-outils]');
      if (ou) {
        var los = Array.prototype.slice.call(ou.querySelectorAll('li[data-axe]'));
        los.sort(function (a, b) { return rang(a.getAttribute('data-axe')) - rang(b.getAttribute('data-axe')); });
        los.forEach(function (li) { ou.appendChild(li); });
      }
    }
  };
})();
