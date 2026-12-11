/* MeditaDream · minuteur : les ondes du gong (11-12-2026). Chargé après commun.js (window.MDO) et minuteur.js.
   Ne change rien au minuteur : il regarde les sons que le minuteur fait jouer par MDO (MDO.son et MDO.gong rendent la
   même promesse qu'avant) et, à l'instant exact où un gong ou un bol sonne (horloge audio), des ondes dorées partent du
   centre du cadran de bronze et le gong frémit. Un son annulé (pause, arrêt) ne fait aucune onde. À la fin de la séance,
   les ondes entourent le gong de l'écran de fin. La perle de lumière et le reflet suivent le bout de l'arc.
   Rien ne bouge en mouvement réduit ; aucune onde quand l'onglet est caché ou le cadran hors de l'écran. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.mi'); if (!root) return;
  var $ = function (s) { return root.querySelector(s); };
  var scene = $('.mi-scene'), ondes = $('.mi-scene .mi-ondes'), arc = $('.mi-arc'), reflet = $('.mi-arc2'), perle = $('.mi-perle'),
    finOndes = $('.mi-fin-gong .mi-ondes');
  if (!scene || !ondes || !arc) return;

  // ───── la perle et le reflet suivent l'arc (minuteur.js règle seulement stroke-dashoffset de .mi-arc) ─────
  function suit() {
    var d = arc.style.strokeDashoffset || '0';
    if (reflet && reflet.style.strokeDashoffset !== d) reflet.style.strokeDashoffset = d;
    if (perle) perle.setAttribute('transform', 'rotate(' + (360 * (1 - (parseFloat(d) || 0) / 1000)).toFixed(2) + ' 100 100)');
  }
  if ('MutationObserver' in window) new MutationObserver(suit).observe(arc, { attributes: true, attributeFilter: ['style'] });
  suit();

  // ───── visible ou non (onglet caché, cadran hors de l'écran) ─────
  var vu = true;
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { vu = es[es.length - 1].isIntersecting; root.classList.toggle('mi-hors', !vu); }).observe(scene);
  }
  function visible() { return vu && !document.hidden; }

  // ───── les ondes ─────
  // gong : sec et clair ; gong grave : plus lent, plus ample ; bol : long, doux, beaucoup d'ondes fines
  var STYLE = {
    gong: { n: 4, d: 5.2, pas: 0.42, s: 1.2, o: 0.8, v: 'mi-vibre' },
    'gong-grave': { n: 4, d: 6.8, pas: 0.6, s: 1.24, o: 0.85, v: 'mi-vibre2' },
    bol: { n: 5, d: 8.2, pas: 1.0, s: 1.16, o: 0.58, v: '' }
  };
  function fin(e) { if (e.target === this) this.remove(); }
  function onde(cible, nom, force, grand) {
    if (M.reduit || !cible) return;
    var st = STYLE[nom] || STYLE.gong, k = Math.max(0.4, Math.min(1, force || 1)), i, e;
    while (cible.children.length > 18) cible.removeChild(cible.firstChild);   // jamais d'accumulation
    for (i = 0; i < st.n; i++) {
      e = document.createElement('i');
      e.style.cssText = '--d:' + st.d + 's;--r:' + (i * st.pas).toFixed(2) + 's;--s:' + (grand ? 2.1 : st.s) + ';--o:' + (st.o * k * (1 - i * 0.13)).toFixed(3);
      e.addEventListener('animationend', fin);
      cible.appendChild(e);
    }
    e = document.createElement('b'); e.addEventListener('animationend', fin); cible.appendChild(e);
    if (st.v && cible === ondes) { scene.classList.remove('mi-vibre', 'mi-vibre2'); void scene.offsetWidth; scene.classList.add(st.v); }
  }
  scene.addEventListener('animationend', function (e) { if (e.target === scene) scene.classList.remove('mi-vibre', 'mi-vibre2'); });
  function vide(c) { if (c) while (c.firstChild) c.removeChild(c.firstChild); }

  // ───── écoute des sons joués par le minuteur ─────
  var RE = /\/gongs\/([\w-]+)\.mp3$/;
  function guette(p, url, quand) {
    var m = RE.exec(url || ''); if (!m || !p || !p.then) return;
    p.then(function (x) {
      if (!x || !x.source) return;
      var c = M.ac(); if (!c) return;
      var annule = false, src = x.source, stop0 = src.stop;
      try { src.stop = function () { annule = true; return stop0.apply(src, arguments); }; } catch (er) {}
      var t = Math.max(quand || 0, c.currentTime), k = x.gain && x.gain.gain ? x.gain.gain.value : 1;
      (function attend() {
        if (annule) return;
        var reste = t - c.currentTime;
        if (reste > 0.02) { setTimeout(attend, Math.min(reste * 1000, 30000)); return; }
        if (reste < -1.2 || !visible() || root.getAttribute('data-etat') === 'fin') return;   // trop tard (onglet endormi) ou rien à voir
        onde(ondes, m[1], k);
      })();
    });
  }
  var son0 = M.son, gong0 = M.gong;
  M.son = function (url, o) { var p = son0.apply(this, arguments); guette(p, url, o && o.quand); return p; };
  M.gong = function (nom) { var p = gong0.apply(this, arguments); guette(p, M.base + 'gongs/' + (nom || 'gong') + '.mp3', 0); return p; };

  // ───── fin de séance : le gong de l'écran de fin résonne ─────
  var etat0 = root.getAttribute('data-etat');
  if ('MutationObserver' in window) new MutationObserver(function () {
    var e = root.getAttribute('data-etat'); if (e === etat0) return;
    etat0 = e;
    if (e === 'fin' && finOndes && !document.hidden) {
      var g = root.querySelector('input[name=mi-gong]:checked');
      setTimeout(function () { onde(finOndes, g ? g.value : 'gong', 1, true); }, 60);
    } else if (e === 'repos') { vide(ondes); vide(finOndes); }
  }).observe(root, { attributes: true, attributeFilter: ['data-etat'] });
})();
