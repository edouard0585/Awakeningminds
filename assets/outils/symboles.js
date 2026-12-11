/* Symboles spirituels (09-12-2026) — MeditaDream.
   Six questions sur ce que tu ressens (moteur parcours.js, mode « profil ») → ton symbole parmi 12, dessiné au trait doré.
   - MDO_PC.resultat : somme des points ; à égalité, l'image choisie (question « image »), puis la forme, puis le besoin
     (le moteur départagerait par l'ordre de la liste, toujours au profit du lotus).
   - MDO_PC.apres : le dessin se trace sous tes yeux, Recommencer / Partager remontent sous la fiche, deux symboles proches.
   - MDO_PC.etape : derrière les questions, en filigrane, le symbole qui prend forme avec tes réponses.
   - Accueil : la ronde des 12 symboles ; au centre, chacun se dessine à son tour (seulement quand on le voit).
   - Bibliothèque de l'article : chaque dessin se trace quand il arrive à l'écran.
   « Réduire les animations » : tous les dessins sont immobiles et complets. Données : MDO.D.symboles {ordre, titres}. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = M.D.symboles || {}, ORDRE = D.ordre || [], TIT = D.titres || {};
  var reduit = !!M.reduit || !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var NS = 'http://www.w3.org/2000/svg', IO = 'IntersectionObserver' in window;
  var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var chaque = function (xs, f) { Array.prototype.forEach.call(xs, f); };

  // ───── dessin au trait ─────
  function statique(svg, cle) {   // l'image complète, immobile
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var u = document.createElementNS(NS, 'use'); u.setAttribute('href', '#sy-s-' + cle); svg.appendChild(u);
    svg.setAttribute('data-sy', cle);
  }
  function prepare(svg, cle) {   // copie les tracés du symbole dans l'image, invisibles, prêts à se dessiner
    var s = document.getElementById('sy-s-' + cle); if (!s) return null;
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    chaque(s.childNodes, function (n) { svg.appendChild(n.cloneNode(true)); });
    svg.setAttribute('data-sy', cle);
    var x = { traits: [], points: [], total: 0 };
    chaque(svg.querySelectorAll('path'), function (p) {
      p.style.transition = 'none';
      if (p.getAttribute('stroke') === 'none') { p.style.opacity = '0'; x.points.push(p); return; }
      var L = 0; try { L = p.getTotalLength(); } catch (e) {}
      if (!(L > 0)) return;
      p.style.strokeDasharray = L.toFixed(2) + 'px ' + (L + 8).toFixed(2) + 'px';
      p.style.strokeDashoffset = (L + 4).toFixed(2) + 'px';
      x.traits.push({ p: p, L: L }); x.total += L;
    });
    if (!x.total) x.total = 1;
    return x;
  }
  function trace(x, T, fini) {   // les traits l'un après l'autre (chacun selon sa longueur), puis les points
    var acc = 0;
    x.traits.forEach(function (t) {
      var debut = acc / x.total * T * 0.8, duree = Math.max(0.3, t.L / x.total * T * 1.3);
      acc += t.L;
      t.p.style.transition = 'stroke-dashoffset ' + duree.toFixed(2) + 's cubic-bezier(.42,.05,.3,1) ' + debut.toFixed(2) + 's';
      t.p.style.strokeDashoffset = '0px';
    });
    x.points.forEach(function (p, n) {
      p.style.transition = 'opacity .6s ease ' + (T * 0.78 + n * 0.05).toFixed(2) + 's';
      p.style.opacity = '1';
    });
    if (fini) setTimeout(fini, (T + 0.6) * 1000);
  }
  function dessine(svg, cle, T, fini) {
    if (reduit) { statique(svg, cle); if (fini) fini(); return; }
    var x = prepare(svg, cle);
    if (!x) { statique(svg, cle); return; }
    svg.getBoundingClientRect();   // l'état « invisible » est posé avant le départ
    requestAnimationFrame(function () { requestAnimationFrame(function () { trace(x, T, fini); }); });
  }

  // ───── calcul : points des réponses ; à égalité, l'image, puis la forme, puis le besoin ─────
  var RANG = { image: 3, forme: 2, besoin: 1 };
  function calcul(R, QQ) {
    var pts = {}, pref = {}, total = 0;
    ORDRE.forEach(function (k) { pts[k] = 0; pref[k] = 0; });
    QQ.forEach(function (q, n) {
      var o = q && q.options[(R[n] || [])[0]]; if (!o) return;
      var p = o.p || {}, haut = null;
      for (var k in p) {
        var v = +p[k] || 0;
        pts[k] = (pts[k] || 0) + v; total += Math.max(0, v);
        if (haut === null || v > +p[haut]) haut = k;
      }
      if (RANG[q.id] && haut) pref[haut] = Math.max(pref[haut] || 0, RANG[q.id]);
    });
    if (!total) return null;
    var ks = Object.keys(pts).sort(function (a, b) { return pts[b] - pts[a] || (pref[b] || 0) - (pref[a] || 0) || ORDRE.indexOf(a) - ORDRE.indexOf(b); });
    return { cle: ks[0], ks: ks, pts: pts, total: total };
  }

  // ───── en filigrane derrière les questions : le symbole qui prend forme ─────
  var fili = null, filiCle = null;
  function filigrane(i, R, QQ) {
    if (!fili) {
      var ecran = document.querySelector('.sy [data-ecran=q]'); if (!ecran) return;
      fili = document.createElementNS(NS, 'svg');
      fili.setAttribute('viewBox', '0 0 100 100'); fili.setAttribute('class', 'sy-i sy-fili vide');
      fili.setAttribute('aria-hidden', 'true'); fili.setAttribute('focusable', 'false');
      ecran.appendChild(fili);
    }
    var x = i > 0 ? calcul(R.slice(0, i), QQ.slice(0, i)) : null;
    if (!x) { fili.classList.add('vide'); filiCle = null; return; }
    fili.classList.remove('vide');
    if (x.cle !== filiCle) { filiCle = x.cle; dessine(fili, x.cle, 1.6); }
  }

  window.MDO_PC = {
    resultat: function (R, cfg, QQ) {
      var x = calcul(R, QQ); if (!x) return null;
      var prof = cfg.profils || {}, nom = function (k) { return (prof[k] || {}).nom || k; };
      return {
        cle: x.cle, resultat: nom(x.cle), score: x.pts[x.cle], max: x.total, points: x.pts,
        classement: x.ks.slice(0, 3).filter(function (k, n) { return n === 0 || x.pts[k] > 0; })
          .map(function (k) { return { cle: k, nom: nom(k), pc: Math.round(x.pts[k] / x.total * 100) }; })
      };
    },
    etape: function (i, R, QQ) { filigrane(i, R, QQ); },
    apres: function (el, r) {
      var fiche = el.querySelector('.sy-r'); if (!fiche) return;
      var fin = el.querySelector('.ot-pc-fin'), dl = fiche.querySelector('.sy-fiche');
      if (fin && dl) dl.parentNode.insertBefore(fin, dl.nextSibling);
      var pr = fiche.querySelector('[data-proches]'), ul = pr && pr.querySelector('ul');
      var autres = (r.classement || []).slice(1);
      if (ul && autres.length) {
        ul.innerHTML = autres.map(function (c) {
          return '<li><a href="#sy-' + E(c.cle) + '"><svg class="sy-i" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><use href="#sy-s-'
            + E(c.cle) + '"/></svg><span>' + E(TIT[c.cle] || c.nom) + '</span></a></li>';
        }).join('');
        pr.hidden = false;
      }
      if (fili) { fili.classList.add('vide'); filiCle = null; }
      var img = fiche.querySelector('.sy-grand');
      if (img) requestAnimationFrame(function () { dessine(img, r.cle, 3.4); });   // l'écran du résultat est alors visible
    }
  };

  // ───── accueil : la ronde des 12 ; au centre, chacun se dessine à son tour ─────
  function accueil() {
    var scene = document.querySelector('.sy-scene'), coeur = scene && scene.querySelector('.sy-coeur');
    if (!coeur || reduit || !ORDRE.length) return;
    var lis = scene.querySelectorAll('.sy-ronde li'), n = 0, vu = !IO, tourne = false, minuterie = 0;
    var allume = function (k) { chaque(lis, function (li, j) { li.classList.toggle('on', j === k); }); };
    var actif = function () { return vu && !document.hidden && !!scene.offsetParent; };
    function cycle(attente) {   // le symbole reste « attente » ms, s'efface, et le suivant se dessine
      clearTimeout(minuterie);
      minuterie = setTimeout(function () {
        if (!actif()) { tourne = false; return; }
        coeur.style.transition = 'opacity .7s ease'; coeur.style.opacity = '0';
        minuterie = setTimeout(function () {
          n = (n + 1) % ORDRE.length; allume(n);
          coeur.style.transition = 'none'; coeur.style.opacity = '1';
          dessine(coeur, ORDRE[n], 2.6);
          cycle(5600);
        }, 760);
      }, attente);
    }
    function relance() { if (!tourne && actif()) { tourne = true; cycle(2600); } }
    allume(0);
    if (IO) new IntersectionObserver(function (es) { vu = es[0].isIntersecting; relance(); }, { threshold: 0.35 }).observe(scene);
    document.addEventListener('visibilitychange', relance);
    relance();
  }

  // ───── bibliothèque : chaque dessin se trace quand il arrive à l'écran ─────
  function bibliotheque() {
    var imgs = document.querySelectorAll('.sy-bib svg[data-sy]');
    if (!imgs.length || reduit || !IO) return;
    var obs = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting || !e.target._sy) return;
        obs.unobserve(e.target);
        trace(e.target._sy, 2.2); e.target._sy = null;
      });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.35 });
    chaque(imgs, function (svg) {
      var b = svg.getBoundingClientRect();
      if (b.top < window.innerHeight && b.bottom > 0) return;   // déjà à l'écran : il reste tel quel
      svg._sy = prepare(svg, svg.getAttribute('data-sy'));
      if (svg._sy) obs.observe(svg);
    });
  }

  function init() { accueil(); bibliotheque(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
