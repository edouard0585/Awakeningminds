/* MeditaDream · test de stress (08-12-2026, vingt questions et cinq zones le 11-12). Dépend de commun.js (window.MDO) ;
   parcours.js lit window.MDO_PC.
   - Au chargement : les blocs communs aux quatre paliers (<template data-st-commun> : portrait de la zone, conseils,
     premier pas, outils, séances) sont recopiés dans chaque modèle de résultat, à la place de leurs repères data-st
     (une liste reçoit les éléments communs avant ses replis). Le moteur choisit ensuite le contenu (data-si).
   - resultat : total, sous-scores des cinq zones, leur rang (rang:zone=1 = la zone qui pèse le plus ; à égalité, l'ordre
     des zones départage) et le palier, calculé sur 60 points : un ancien passage à 10 questions (sur 30) reste juste.
   - etape : la zone de la question affichée (son libellé s'éclaire quand la zone change ; depuis le 11-12 au soir,
     l'icône peinte de chaque question est posée par le moteur au-dessus du titre).
   - apres : la jauge peinte s'allume jusqu'au score, la perle roule, le chiffre monte ; rappel du résultat précédent
     gardé dans ce navigateur (mdo_stress_dernier), muet quand on « revoit » ce même résultat ou si le test a changé.
   Rien n'est envoyé ailleurs. Animations coupées avec « réduire les animations ». */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var S = (M.D || {}).stress || {};
  var Z = S.zones || [[0, 14], [15, 29], [30, 44], [45, 60]], REF = +S.max || 60;

  // ───── blocs communs recopiés dans les quatre modèles de résultat ─────
  function complete() {
    var c = document.querySelector('template[data-st-commun]'); if (!c || !c.content) return;
    var parts = c.content.querySelectorAll('[data-st]');
    Array.prototype.forEach.call(document.querySelectorAll('template[data-r]'), function (t) {
      if (!t.content || t.getAttribute('data-st-ok')) return;
      Array.prototype.forEach.call(parts, function (p) {
        var x = t.content.querySelector('[data-st="' + p.getAttribute('data-st') + '"]');
        if (!x) return;
        if (x.tagName === 'UL' || x.tagName === 'OL') {
          var avant = x.firstChild;
          Array.prototype.forEach.call(p.children, function (li) { x.insertBefore(li.cloneNode(true), avant); });
        } else x.parentNode.replaceChild(p.cloneNode(true), x);
      });
      t.setAttribute('data-st-ok', '1');
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', complete); else complete();

  // chaque palier occupe un quart de la jauge : le point tombe toujours dans la zone de son palier (score ramené à 60)
  function fraction(s) {
    for (var k = 0; k < Z.length; k++) {
      var lo = Z[k][0], hi = Z[k][1];
      if (s <= hi || k === Z.length - 1) return Math.min(1, (k + (Math.max(lo, Math.min(hi, s)) - lo + 0.5) / (hi - lo + 1)) / Z.length);
    }
    return 0;
  }
  function jours(t) {   // jours de calendrier écoulés depuis t
    var a = new Date(t), b = new Date(); a.setHours(0, 0, 0, 0); b.setHours(0, 0, 0, 0);
    return Math.round((b - a) / 864e5);
  }
  function avant(el, r, p) {
    var x = el.querySelector('.st-avant');
    if (!x || !p || p.score == null || !p.t) return;
    if (p.max != null && r.max != null && +p.max !== +r.max) return;   // test changé depuis (autre nombre de questions) : aucune comparaison
    var j = jours(p.t), d = r.score - p.score;
    var q = j <= 0 ? M.t('auj') : j === 1 ? M.t('hier') : M.t('jours', { n: j });
    var u = Math.abs(d) === 1 ? M.t('pt') : M.t('pts');
    x.textContent = M.t('avant', { quand: q, s: p.score, m: p.max }) + ' '
      + (d < 0 ? M.t('baisse', { n: -d, u: u }) : d > 0 ? M.t('hausse', { n: d, u: u }) : M.t('egal'));
    x.hidden = false;
  }

  var zone = null;
  window.MDO_PC = {
    resultat: function (R, cfg, Q) {
      var A = cfg.axes || {}, ks = Object.keys(A), ax = {}, score = 0, max = 0;
      ks.forEach(function (k) { ax[k] = { score: 0, max: 0 }; });
      Q.forEach(function (q, n) {
        var v = 0, m = 0;
        (R[n] || []).forEach(function (j) { v += +((q.options[j] || {}).v) || 0; });
        q.options.forEach(function (o) { m = Math.max(m, +o.v || 0); });
        score += v; max += m;
        if (q.axe && ax[q.axe]) { ax[q.axe].score += v; ax[q.axe].max += m; }
      });
      var ordre = ks.filter(function (k) { return ax[k].max > 0; });
      ordre.forEach(function (k) { ax[k].pc = Math.min(100, Math.round(ax[k].score / ax[k].max * 100)); });
      ordre.sort(function (a, b) { return ax[b].pc - ax[a].pc || ax[b].score - ax[a].score || ks.indexOf(a) - ks.indexOf(b); });
      var axes = {}, pc = {};
      ordre.forEach(function (k) { axes[k] = ax[k]; pc[k] = ax[k].pc; });   // dans l'ordre du rang : les barres « tri » suivent
      var s = max ? score * REF / max : 0, P = cfg.paliers || [];
      var pal = P.filter(function (p) { return s <= p.max; })[0] || P[P.length - 1] || {};
      return { cle: pal.cle, resultat: pal.nom || (score + '/' + max), score: score, max: max, axes: axes, ordre: ordre, pc: pc, classement: [] };
    },
    etape: function (i, R, Q) {
      var q = Q[i], el = document.querySelector('.st [data-ecran=q]');
      if (!q || !el) return;
      el.setAttribute('data-axe', q.axe || '');
      if (q.axe !== zone && !M.reduit) { el.classList.remove('st-zone'); void el.offsetWidth; el.classList.add('st-zone'); }
      zone = q.axe;
    },
    apres: function (el, r, R, Q, info) {
      var av = el.querySelector('.st-avant'); if (av) av.hidden = true;
      if (!(info && info.revoir)) avant(el, r, M.lit((M.D.cle || 'stress') + '_dernier', null));
      zone = null;
      var vif = el.querySelector('.st-g-vif'), pt = el.querySelector('.st-pt'), n = el.querySelector('.st-n');
      if (!vif || !pt) return;
      var f = fraction(r.max ? r.score * REF / r.max : 0), rot = 'rotate(' + (-90 + 180 * f).toFixed(1) + 'deg)';
      if (M.reduit) { vif.style.setProperty('--f', f.toFixed(4)); pt.style.transform = rot; return; }
      if (n) n.textContent = '0';
      // parcours.js montre l'écran du résultat juste après ce crochet : un instant plus tard, on lit la jauge à zéro
      // (le navigateur note ce départ), puis on fixe l'arrivée et la transition CSS fait le chemin
      var D = 1800;
      setTimeout(function () {
        void vif.getBoundingClientRect();
        vif.style.setProperty('--f', f.toFixed(4)); pt.style.transform = rot;
        var t0 = Date.now();
        (function pas() {
          var x = Math.min(1, (Date.now() - t0) / D), e = 1 - Math.pow(1 - x, 3);
          if (n) n.textContent = String(Math.round(r.score * e));
          if (x < 1) requestAnimationFrame(pas);
        })();
        // onglet en arrière-plan (aucune image dessinée) : le chiffre final est là quand même
        setTimeout(function () { if (n) n.textContent = String(r.score); }, D + 120);
      }, 40);
    }
  };
})();
