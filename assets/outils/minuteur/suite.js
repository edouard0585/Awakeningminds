/* Minuteur, fin de séance (12-12-2026) : jours d'affilée et rappel dans l'agenda. Ajouts seulement : minuteur.js et
   montre.js ne changent pas, l'écran de séance non plus. Suit l'état par l'attribut data-etat de .mi (posé par minuteur.js).
   - Jours d'affilée : chaque séance menée au bout note le jour (mdo_minuteur_jours, 400 jours au plus) ; la pastille
     « 3 jours d'affilée » s'ajoute aux deux autres dès 2 jours de suite, aujourd'hui compris.
   - « Me le rappeler chaque jour » : fichier d'agenda fait dans le navigateur (window.MDO_RAPPEL, assets/outils/rappel.js),
     rien n'est envoyé ; rappel quotidien à l'heure où la séance a commencé, arrondie à 5 minutes, pour la durée choisie. */
(function () {
  'use strict';
  var M = window.MDO, r = document.querySelector('.mi');
  if (!M || !r) return;
  var s3 = r.querySelector('.mi-s3'), b = r.querySelector('.mi-agenda'), p = r.querySelector('.mi-agenda-p');
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var jour = function (d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
  var maintenant = function () { var d = new Date(); return Math.round((d.getHours() * 60 + d.getMinutes()) / 5) * 5; };
  var debut = null, avant = r.getAttribute('data-etat');
  if (b && !window.MDO_RAPPEL) b.hidden = true;

  function suite() {   // jours de suite, aujourd'hui compris
    var J = M.lit('minuteur_jours', []) || [];
    if (!Array.isArray(J)) J = [];
    var auj = jour(new Date());
    if (J.indexOf(auj) < 0) J.push(auj);
    J = J.slice(-400); M.garde('minuteur_jours', J);
    var n = 0, d = new Date();
    while (J.indexOf(jour(d)) >= 0) { n++; d.setDate(d.getDate() - 1); }
    return n;
  }
  new MutationObserver(function () {
    var e = r.getAttribute('data-etat');
    if (e === avant) return;
    if ((avant === 'repos' || avant === 'fin') && (e === 'prepare' || e === 'cours')) { debut = maintenant(); if (p) p.textContent = ''; }
    if (e === 'fin' && s3) {
      var n = suite();
      s3.textContent = n >= 2 ? M.t('stats_suite', { n: n }) : '';
      s3.hidden = n < 2;
    }
    avant = e;
  }).observe(r, { attributes: true, attributeFilter: ['data-etat'] });

  if (b) b.addEventListener('click', function () {
    var R = window.MDO_RAPPEL; if (!R) return;
    var v = debut == null ? maintenant() : debut, m = M.minuteur ? Math.round(M.minuteur.duree() / 60) : 10;
    R.ics({ min: v, duree: m, titre: M.t('agenda_titre', { m: m }), texte: M.t('agenda_desc'), fichier: M.t('agenda_fichier') });
    if (!p) return;
    p.textContent = '';
    setTimeout(function () { p.textContent = M.t('agenda_ok', { h: R.heure(v) }); }, 60);
  });
})();
