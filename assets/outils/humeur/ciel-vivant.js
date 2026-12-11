/* MeditaDream · météo des émotions (11-12-2026) : les ciels peints ne bougent que lorsqu'on peut les voir. Chargé après
   humeur.js, sans rien changer à son fonctionnement : la classe hu-pause (CSS du module) met leurs mouvements en pause quand
   l'outil sort de l'écran ou quand l'onglet est caché. Rien ne bouge de toute façon si le système demande moins d'animations. */
(function () {
  'use strict';
  var root = document.querySelector('.hu'); if (!root) return;
  var vu = true, montre = !document.hidden;
  function maj() { root.classList.toggle('hu-pause', !(vu && montre)); }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { vu = es[es.length - 1].isIntersecting; maj(); }, { rootMargin: '80px' }).observe(root);
  }
  document.addEventListener('visibilitychange', function () { montre = !document.hidden; maj(); });
  maj();
})();
