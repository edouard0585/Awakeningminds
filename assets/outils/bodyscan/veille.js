/* Veille des animations du lecteur guidé (body scan, relaxation musculaire progressive) — MeditaDream, 11-12-2026.
   Les lueurs de la scène (aura, balayage de la lampe, étincelles, ondes) sont des animations CSS : elles se mettent en pause
   quand l'onglet est caché ou que la scène sort de l'écran (classe ga-veille sur .ga), et repartent à son retour. */
(function () {
  'use strict';
  var r = document.querySelector('.ga'), sc = r && r.querySelector('.ga-scene');
  if (!sc) return;
  var vu = true;
  function maj() { r.classList.toggle('ga-veille', document.hidden || !vu); }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (e) { vu = e[e.length - 1].isIntersecting; maj(); }, { rootMargin: '60px' }).observe(sc);
  }
  document.addEventListener('visibilitychange', maj);
})();
