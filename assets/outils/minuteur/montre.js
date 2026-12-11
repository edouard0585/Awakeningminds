/* MeditaDream · minuteur : la montre à gousset (11-12-2026). Chargé après commun.js (window.MDO) et minuteur.js.
   Ne change rien au minuteur : il lit son état (MDO.minuteur) et anime la montre d'Edouard.
   - Aiguilles d'acier bleui : au repos, 10 h 10 comme sur son dessin ; au départ, retour à midi puis la montre compte
     comme un chronographe (grande aiguille = minutes écoulées, petite = heures, trotteuse fine et fluide). Pause : tout
     s'arrête. Fin : la grande aiguille touche le repère doré. Arrêt ou nouvelle séance : retour à 10 h 10.
     Chaque aiguille vise le bon point de la minuterie peinte (ellipse mesurée sur l'image, centre du canon décalé).
   - Secteur doré translucide : le temps qui reste (au plus une heure), de la grande aiguille au repère de fin.
   - Quand un gong ou un bol sonne (essai, début, rappels, fin), des ondes dorées partent du cadran à l'instant exact
     du son (horloge audio) et le médaillon du couvercle montre son nom quelques secondes. À la fin, une lumière chaude
     s'ouvre sur le cadran puis reste autour de la montre et du médaillon (feuille de style, classe mi-fini).
   Mouvement réduit : ni trotteuse (cachée par la feuille de style), ni glissement, ni ondes ; les aiguilles se placent
   une fois par seconde.
   Rien ne tourne quand l'onglet est caché ou la montre hors de l'écran. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.mi'); if (!root) return;
  var G = (M.D.minuteur || {}).montre; if (!G) return;
  var $ = function (s) { return root.querySelector(s); };
  var scene = $('.mi-scene'), sect = $('.mi-sect'), sect2 = $('.mi-sect2'), repere = $('.mi-repere'),
    ondes = $('.mi-ondes'), son = $('.mi-son'), temps = $('.mi-temps');
  if (!scene || !sect) return;

  // une séance d'une heure ou plus (« 1:00:00 ») : chiffres un peu serrés pour rester dans le médaillon
  function longueur() { if (temps) temps.classList.toggle('mi-long', (temps.textContent || '').length > 5); }
  if (temps && 'MutationObserver' in window) new MutationObserver(longueur).observe(temps, { childList: true, characterData: true, subtree: true });
  longueur();
  var A = {};
  ['h', 'm', 's'].forEach(function (k) { A[k] = [$('.mi-a-' + k), $('.mi-ao-' + k)]; });
  var api = function () { return M.minuteur || null; };
  var reduit = !!M.reduit;
  var P = G.piv, CE = G.c, U = G.u, V = G.v, L = G.l, S = G.p;
  var REPOS = { h: 305, m: 60, s: 222 };          // 10 h 10 min 37 s : la pose de son dessin
  var GLISSE = 1500;                              // durée d'un retour à midi ou à 10 h 10 (ms)

  // ───── une aiguille à l'angle th (degrés, 0 = midi, sens horaire) : direction et longueur vers la minuterie peinte ─────
  function pose(k, th) {
    var r = th * Math.PI / 180, sn = Math.sin(r), cs = Math.cos(r), s = S[k];
    var x = CE[0] + s * (U[0] * sn + V[0] * cs) - P[0], y = CE[1] + s * (U[1] * sn + V[1] * cs) - P[1];
    var t = 'rotate(' + (Math.atan2(x, -y) * 180 / Math.PI).toFixed(3) + 'deg) scaleY(' + (Math.sqrt(x * x + y * y) / L[k]).toFixed(4) + ')';
    if (A[k][0]) A[k][0].style.transform = t;
    if (A[k][1]) A[k][1].style.transform = t;
  }

  // ───── ce que la montre doit montrer maintenant ─────
  function etat() { var m = api(); return m ? m.etat() : 'repos'; }
  function cible(e) {
    if (e === 'repos') return { h: REPOS.h, m: REPOS.m, s: REPOS.s };
    var t = e === 'prepare' ? 0 : api().ecoule();
    return { h: t / 120, m: t / 10, s: t * 6 };   // 30° par heure, 6° par minute, 6° par seconde
  }
  function reste(e) {
    var m = api(); if (!m) return 600;
    if (e === 'repos' || e === 'prepare') return m.duree();
    if (e === 'fin') return 0;
    return Math.max(0, m.total() - m.ecoule());
  }
  function fin(e) { var m = api(); if (!m) return 60; var tot = (e === 'repos' || e === 'prepare') ? m.duree() : m.total(); return ((tot / 60) % 60) * 6; }

  // ───── état affiché (avec glissements doux) ─────
  var vu = { h: REPOS.h, m: REPOS.m, s: REPOS.s }, glisse = null, e0 = null;
  var arc = { a: 0, l: 0, f: 60, la: -1, ll: -1, lf: -1 }, raf = 0;
  function court(de, a) { return de + ((((a - de) % 360) + 540) % 360 - 180); }
  function doux(u) { return u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }

  function rendu(now) {
    var e = etat(), c = cible(e), k, u;
    if (e !== e0) {
      if (e0 !== null && !reduit && (e === 'repos' || e0 === 'repos')) glisse = { de: { h: vu.h, m: vu.m, s: vu.s }, t0: now };
      if (e === 'fin') scene.classList.add('mi-fini'); else scene.classList.remove('mi-fini');
      e0 = e;
    }
    if (glisse) {
      u = Math.min(1, (now - glisse.t0) / GLISSE);
      var d = doux(u);
      for (k in c) vu[k] = glisse.de[k] + (court(glisse.de[k], c[k]) - glisse.de[k]) * d;
      if (u >= 1) glisse = null;
    } else for (k in c) vu[k] = c[k];
    pose('h', vu.h); pose('m', vu.m); if (!reduit) pose('s', vu.s);

    // secteur : début = grande aiguille (midi avant le départ), longueur = temps restant (au plus une heure)
    var debut = (e === 'repos' || e === 'prepare') ? 0 : c.m % 360,
      lg = Math.min(reste(e) / 60, 60) * 6, f = fin(e), lisse = (e === 'repos' || e === 'prepare') && !reduit;
    if (lisse && arc.la >= 0) {
      arc.l += (lg - arc.l) * .16; arc.a = debut;
      arc.f = arc.f + (court(arc.f, f) - arc.f) * .16;
      if (Math.abs(lg - arc.l) < .05) arc.l = lg;
      if (Math.abs(court(arc.f, f) - arc.f) < .05) arc.f = f;
    } else { arc.a = debut; arc.l = lg; arc.f = f; }
    if (Math.abs(arc.l - arc.ll) > .02 || Math.abs(arc.a - arc.la) > .02) {
      var dash = (arc.l / 360 * 1000).toFixed(2) + ' 1000', rot = 'rotate(' + (arc.a - 90).toFixed(3) + ')';
      sect.setAttribute('stroke-dasharray', dash); sect.setAttribute('transform', rot);
      if (sect2) { sect2.setAttribute('stroke-dasharray', dash); sect2.setAttribute('transform', rot); }
      arc.ll = arc.l; arc.la = arc.a;
    }
    if (repere && Math.abs(arc.f - arc.lf) > .02) { repere.setAttribute('transform', 'rotate(' + arc.f.toFixed(3) + ')'); arc.lf = arc.f; }
    return e === 'cours' || glisse || arc.l !== lg || arc.f !== f;
  }

  // ───── boucle : image par image tant qu'il y a du mouvement, sinon rien ─────
  var visible = true;
  function boucle(now) {
    raf = 0;
    if (!visible || document.hidden) return;
    var encore = rendu(now);
    if (encore && !(reduit && etat() === 'cours' && !glisse)) raf = requestAnimationFrame(boucle);
  }
  function reveille() { if (!raf && visible && !document.hidden) raf = requestAnimationFrame(boucle); }
  // mouvement réduit : pendant la séance, une mise en place par seconde
  if (reduit) setInterval(function () { if (etat() === 'cours' && visible && !document.hidden) rendu(performance.now()); }, 1000);
  if ('MutationObserver' in window) new MutationObserver(reveille).observe(root, { attributes: true, attributeFilter: ['data-etat'] });
  root.addEventListener('change', function () { setTimeout(reveille, 0); });
  root.addEventListener('click', function () { setTimeout(reveille, 0); });
  document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a[data-ot]')) setTimeout(reveille, 0); });
  document.addEventListener('visibilitychange', reveille);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      visible = es[es.length - 1].isIntersecting; root.classList.toggle('mi-hors', !visible); reveille();
    }).observe(scene);
  }
  rendu(performance.now()); arc.la = 0; reveille();

  // ───── ondes du gong et nom du son sur la plaque ─────
  var STYLE = {
    gong: { n: 4, d: 5.2, pas: .42, s: 1.16, o: .9 },
    'gong-grave': { n: 4, d: 6.8, pas: .6, s: 1.2, o: .95 },
    bol: { n: 5, d: 8.2, pas: 1, s: 1.12, o: .7 }
  };
  function fini(e) { if (e.target === this) this.remove(); }
  function onde(nom, force) {
    if (reduit || !ondes) return;
    var st = STYLE[nom] || STYLE.gong, k = Math.max(.4, Math.min(1, force || 1)), i, el;
    while (ondes.children.length > 18) ondes.removeChild(ondes.firstChild);
    for (i = 0; i < st.n; i++) {
      el = document.createElement('i');
      el.style.cssText = '--d:' + st.d + 's;--r:' + (i * st.pas).toFixed(2) + 's;--s:' + st.s + ';--o:' + (st.o * k * (1 - i * .13)).toFixed(3);
      el.addEventListener('animationend', fini); ondes.appendChild(el);
    }
    el = document.createElement('b'); el.addEventListener('animationend', fini); ondes.appendChild(el);
  }
  var minuterie = 0;
  function nomDuSon(nom) {
    if (!son) return;
    son.textContent = M.t('gong_' + nom) || '';
    scene.classList.add('mi-sonne');
    clearTimeout(minuterie);
    minuterie = setTimeout(function () { scene.classList.remove('mi-sonne'); }, 3200);
  }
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
        var r = t - c.currentTime;
        if (r > .02) { setTimeout(attend, Math.min(r * 1000, 30000)); return; }
        if (r < -1.2 || document.hidden) return;   // trop tard (onglet endormi)
        nomDuSon(m[1]);
        if (visible) onde(m[1], k);
      })();
    });
  }
  var son0 = M.son, gong0 = M.gong;
  M.son = function (url, o) { var p = son0.apply(this, arguments); guette(p, url, o && o.quand); return p; };
  M.gong = function (nom) { var p = gong0.apply(this, arguments); guette(p, M.base + 'gongs/' + (nom || 'gong') + '.mp3', 0); return p; };
  if ('MutationObserver' in window) new MutationObserver(function () {
    if (root.getAttribute('data-etat') === 'repos' && ondes) while (ondes.firstChild) ondes.removeChild(ondes.firstChild);
  }).observe(root, { attributes: true, attributeFilter: ['data-etat'] });
})();
