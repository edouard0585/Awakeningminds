/* MeditaDream · test de stress (08-12-2026, revu le 11-12). Dépend de commun.js (window.MDO) ; parcours.js lit window.MDO_PC.
   Le palier, les conseils et les séances sont déjà écrits dans chaque modèle de résultat ; ce script anime la jauge (arc et
   point lumineux jusqu'au score, chiffre qui monte) et rappelle le résultat précédent gardé dans ce navigateur
   (mdo_stress_dernier, écrit par parcours.js juste après). Quand on « revoit » le dernier résultat, ce rappel se tait
   (il se comparerait à lui-même). Rien n'est envoyé ailleurs. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var Z = ((M.D || {}).stress || {}).zones || [[0, 7], [8, 14], [15, 22], [23, 30]];

  // chaque palier occupe un quart de la jauge : le point tombe toujours dans la zone de son palier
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
    var j = jours(p.t), d = r.score - p.score;
    var q = j <= 0 ? M.t('auj') : j === 1 ? M.t('hier') : M.t('jours', { n: j });
    var u = Math.abs(d) === 1 ? M.t('pt') : M.t('pts');
    x.textContent = M.t('avant', { quand: q, s: p.score, m: p.max }) + ' '
      + (d < 0 ? M.t('baisse', { n: -d, u: u }) : d > 0 ? M.t('hausse', { n: d, u: u }) : M.t('egal'));
    x.hidden = false;
  }

  // « revoir » (écran d'accueil) remontre le dernier résultat : on le note avant que parcours.js ne l'affiche
  var revu = false;
  document.addEventListener('click', function (e) {
    if (e.target && e.target.closest && e.target.closest('.ot-pc-revoir')) revu = true;
  }, true);

  window.MDO_PC = {
    apres: function (el, r) {
      var av = el.querySelector('.st-avant'); if (av) av.hidden = true;
      if (!revu) avant(el, r, M.lit((M.D.cle || 'stress') + '_dernier', null));
      revu = false;
      var prog = el.querySelector('.st-prog'), pt = el.querySelector('.st-pt'), n = el.querySelector('.st-n');
      if (!prog || !pt) return;
      var f = fraction(r.score), dash = String(Math.round(1000 * (1 - f))), rot = 'rotate(' + (-90 + 180 * f).toFixed(1) + 'deg)';
      if (M.reduit) { prog.style.strokeDashoffset = dash; pt.style.transform = rot; return; }
      if (n) n.textContent = '0';
      // parcours.js montre l'écran du résultat juste après ce crochet : un instant plus tard, on lit la jauge à zéro
      // (le navigateur note ce départ), puis on fixe l'arrivée et la transition CSS fait le chemin
      var D = 1800;
      setTimeout(function () {
        void prog.getBoundingClientRect();
        prog.style.strokeDashoffset = dash; pt.style.transform = rot;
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
