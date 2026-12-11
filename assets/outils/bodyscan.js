/* Body scan guidé — MeditaDream, 11-12-2026. Lecteur commun : guide-audio.js (MDO_GA).
   Une lampe d'attention glisse d'une zone à l'autre en suivant la voix (de la tête aux pieds) ; les zones parcourues restent
   teintées ; quand la voix rassemble le corps (des pieds à la tête), une vague de lumière monte ; « tout le corps » :
   vagues lentes et répétées. Données : MDO.D.bs = {lampe: {zone: [cx, cy, sx, sy, angle]}, vague: {groupe: y}, zones: {zone: nom}}. */
(function () {
  'use strict';
  var M = window.MDO, B = M && M.D && M.D.bs;
  if (!window.MDO_GA || !B) return;
  var lampe, vague, pill, nom;
  function place(l) { lampe.style.transform = 'translate(' + l[0] + 'px,' + l[1] + 'px) rotate(' + l[4] + 'deg) scale(' + l[2] + ',' + l[3] + ')'; }
  window.MDO_GA({
    exclu: { corps: 1, appuis: 1, dos: 1 },
    init: function (P) {
      lampe = P.root.querySelector('.bs-lampe'); vague = P.root.querySelector('.bs-vague');
      pill = P.root.querySelector('.bs-zone'); nom = pill.querySelector('span');
      place(B.lampe.crane);
    },
    ligne: function (i, x, P) {
      var z = x ? x[3] : '', l = B.lampe[z], y = B.vague[z];
      if (l) { place(l); lampe.classList.add('on'); } else lampe.classList.remove('on');
      if (y != null) { vague.style.transform = 'translateY(' + y + 'px)'; vague.classList.add('on'); } else vague.classList.remove('on');
      var n = x && P.etat() !== 'repos' ? B.zones[z] || '' : '';
      if (n) nom.textContent = n;
      pill.classList.toggle('on', !!n);
    },
    etat: function (e) {
      if (e !== 'fin') return;
      lampe.classList.remove('on'); vague.classList.remove('on'); pill.classList.remove('on');
    }
  });
})();
