/* Inspirer, expirer, fin de séance (12-12-2026) : jours d'affilée et rappel dans l'agenda. Ajouts seulement : suit l'état
   par l'attribut data-etat de .sp (posé par sphere.js : repos → cours ⇄ pause → fin).
   - Jours d'affilée : une séance menée au bout, ou arrêtée après au moins une minute (le rythme « sans fin » ne finit
     jamais seul), note le jour (mdo_sphere_jours, 400 jours au plus) ; la pastille « 3 jours d'affilée » s'ajoute aux
     trois autres de l'écran de fin dès 2 jours de suite, aujourd'hui compris.
   - « Me le rappeler chaque jour » : fichier d'agenda fait dans le navigateur (window.MDO_RAPPEL, assets/outils/rappel.js),
     rien n'est envoyé ; rappel quotidien à l'heure où la séance a commencé, arrondie à 5 minutes, pour la durée choisie. */
(function () {
  'use strict';
  var M = window.MDO, r = document.querySelector('.sp');
  if (!M || !r) return;
  var s4 = r.querySelector('.sp-s4'), b = r.querySelector('.sp-rap'), p = r.querySelector('.sp-rap-p');
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var jour = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
  var maintenant = function () { var d = new Date(); return Math.round((d.getHours() * 60 + d.getMinutes()) / 5) * 5; };
  var debut = null, t0 = 0, avant = r.getAttribute('data-etat');
  if (b && !window.MDO_RAPPEL) b.hidden = true;

  function suite() {   // note aujourd'hui, puis compte les jours de suite (aujourd'hui compris)
    var J = M.lit('sphere_jours', []) || [];
    if (!Array.isArray(J)) J = [];
    var auj = jour(new Date());
    if (J.indexOf(auj) < 0) J.push(auj);
    J = J.slice(-400); M.garde('sphere_jours', J);
    var n = 0, d = new Date();
    while (J.indexOf(jour(d)) >= 0) { n++; d.setDate(d.getDate() - 1); }
    return n;
  }
  new MutationObserver(function () {
    var e = r.getAttribute('data-etat');
    if (e === avant) return;
    if ((avant === 'repos' || avant === 'fin') && e === 'cours') { debut = maintenant(); t0 = Date.now(); if (p) p.textContent = ''; }
    if (e === 'fin' && s4) {
      var n = suite();
      s4.textContent = n >= 2 ? M.t('stats_suite', { n: n }) : '';
      s4.hidden = n < 2;
    }
    if (e === 'repos' && (avant === 'cours' || avant === 'pause') && t0 && Date.now() - t0 >= 60000) suite();   // arrêtée après une minute
    avant = e;
  }).observe(r, { attributes: true, attributeFilter: ['data-etat'] });

  if (b) b.addEventListener('click', function () {
    var R = window.MDO_RAPPEL; if (!R) return;
    var v = debut == null ? maintenant() : debut, m = (M.lit('sphere', {}) || {}).duree || 5;
    R.ics({ min: v, duree: m, titre: (window.__mdApp || {}).nom ? window.__mdApp.nom + (M.lang === 'fr' ? '\u00a0: ' : ': ') + m + '\u00a0min' : M.t('rappel_titre', { m: m }), texte: M.t('rappel_desc'), fichier: M.t('rappel_fichier') });
    if (!p) return;
    p.textContent = '';
    setTimeout(function () { p.textContent = M.t('rappel_ok', { h: R.heure(v) }); }, 60);
  });
})();
