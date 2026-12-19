/* Écran sombre du lecteur guidé (body scan, relaxation musculaire progressive) — MeditaDream, 12-12-2026.
   Interrupteur « Écran sombre pendant la séance » (.ga-sombre, éteint par défaut, mémorisé : mdo_ga_sombre).
   En séance, après 8 s sans geste, un voile noir couvre la page en 2,5 s : la voix et l'ambiance continuent, l'écran reste
   éveillé (MDO.eveil) mais n'éclaire plus la pièce, et les lueurs de la scène se mettent en pause (classe ga-voilee).
   Un toucher, un clic, la molette ou une touche retire le voile : ce premier geste ne fait rien d'autre (il est gardé par
   le voile 600 ms, la touche n'atteint pas la page). La pause et la fin de séance le retirent aussi, en douceur.
   Suit l'état du lecteur par l'attribut data-etat de .ga (posé par guide-audio.js). Rien n'est envoyé.
   12-12 (tour 3) : l'adresse #sombre (« Ta routine de ce soir » du test sommeil) allume l'interrupteur pour cette visite,
   sans changer la préférence gardée. */
(function () {
  'use strict';
  var M = window.MDO, r = document.querySelector('.ga'), b = r && r.querySelector('.ga-sombre');
  if (!M || !b) return;
  var on = M.lit('ga_sombre', false) === true || location.hash === '#sombre', T = 0, P = 0, H = 0, v = null;
  var tactile = window.matchMedia && matchMedia('(hover: none)').matches;
  function lecture() { return r.getAttribute('data-etat') === 'lecture'; }
  function couvert() { return !!v && v.classList.contains('on'); }
  function voile() {
    if (v) return v;
    v = document.createElement('div');
    v.className = 'ga-voile'; v.setAttribute('aria-hidden', 'true');
    var p = document.createElement('p');   // une phrase par ligne
    p.textContent = M.t(tactile ? 'sombre_t' : 'sombre_s').replace(/([.!?]) /, '$1\n'); v.appendChild(p);
    v.addEventListener('pointerdown', function (e) { e.preventDefault(); reveil(); });
    v.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); });
    v.addEventListener('wheel', function (e) { e.preventDefault(); reveil(); }, { passive: false });
    document.body.appendChild(v);
    return v;
  }
  function couvre() {
    if (!on || !lecture()) return;
    voile(); v.style.transitionDuration = ''; v.classList.remove('vu', 'part');
    void v.offsetWidth;   // la transition part de l'état visible
    v.classList.add('on'); r.classList.add('ga-voilee');
    document.documentElement.classList.add('md-noir');   // 19-12 : l'app éteint aussi son titre
    clearTimeout(H); H = setTimeout(function () { if (couvert()) v.classList.add('vu'); }, 7000);   // la consigne s'efface
  }
  function retire(lent) {
    clearTimeout(T); clearTimeout(H);
    r.classList.remove('ga-voilee');
    if (!v) return;
    v.style.transitionDuration = lent ? '3s' : '';
    v.classList.remove('on'); document.documentElement.classList.remove('md-noir');
  }
  function arme() { clearTimeout(T); if (on && lecture()) T = setTimeout(couvre, 8000); }
  function reveil() {
    if (!couvert()) { arme(); return; }
    retire(false);
    v.classList.add('part');   // le geste qui réveille ne va pas plus loin
    clearTimeout(P); P = setTimeout(function () { if (v) v.classList.remove('part'); }, 600);
    arme();
  }
  window.addEventListener('keydown', function (e) {
    if (!couvert()) { arme(); return; }
    e.preventDefault(); e.stopPropagation(); reveil();
  }, true);
  ['pointerdown', 'wheel', 'scroll', 'touchstart'].forEach(function (n) {
    window.addEventListener(n, function () { if (!couvert()) arme(); }, { passive: true, capture: true });
  });
  b.addEventListener('click', function () {
    on = !on; M.garde('ga_sombre', on);
    b.setAttribute('aria-checked', on ? 'true' : 'false');
    if (on) arme(); else retire(false);
  });
  b.setAttribute('aria-checked', on ? 'true' : 'false');
  var avant = r.getAttribute('data-etat');
  new MutationObserver(function () {
    var e = r.getAttribute('data-etat');
    if (e === avant) return;
    avant = e;
    if (e === 'lecture') arme(); else retire(e === 'fin');
  }).observe(r, { attributes: true, attributeFilter: ['data-etat'] });
})();
