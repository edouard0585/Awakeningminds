/* « Pour t'endormir » (18-12-2026) : bas des deux outils du sommeil, calcsommeil et sommeil (_tools/outils_ui/pour_dormir.py).
   - Cinq séances visibles, le reste sur demande (bouton dans la grille).
   - Après le test de sommeil, une séance proposée par le bilan n'est pas répétée ici.
   - Dans l'app : les séances ouvertes d'abord ; les mondes seulement si l'app sait les ouvrir : __mdApp.mondes, la liste de
     leurs identifiants ; un monde écouté rejoint alors « Tes séances sur ce thème » (commun.js, .ot-sea). Redessiné à chaque
     « mdo-seances » (sur Android, l'app arrive parfois après la page).
     Une séance du sommeil que l'app seule connaît (__mdApp.autres, méditations avec le dragon) est ajoutée en deuxième.
   Rien n'est gardé ni mesuré. Sans ce script, tout est visible. */
(function () {
  'use strict';
  var M = window.MDO || {}, bloc = document.querySelector('.pd');
  if (!bloc) return;
  var ul = bloc.querySelector('.pd-l'), lp = ul.querySelector('.pd-lp'), b = lp.querySelector('button'), res = document.querySelector('.ot-pc-res');
  var LI = Array.prototype.slice.call(ul.querySelectorAll('li[data-id]')), N = 5, tout = false, vu = '';
  var sea = document.querySelector('.ot-sea'), histo = false;
  var m = bloc.querySelector('.pd-m'), MO = Array.prototype.slice.call(m.children), g = bloc.querySelector('.pd-g'), fl = bloc.querySelectorAll('.pd-fl button');

  function bilan() {   // les séances montrées par le bilan affiché
    var ids = {};
    if (res && !res.hidden) Array.prototype.forEach.call(res.querySelectorAll('[data-medis] li[data-id]'), function (x) { if (!x.hidden) ids[x.getAttribute('data-id')] = 1; });
    return ids;
  }
  // 18-12 (soir) : une séance du sommeil que l'app seule connaît (MDO.autresApp, « Le sommeil du petit dragon ») rejoint la liste
  function ajoute() {
    var cle = (window.__mdApp || {}).cle;
    (M.autresApp ? M.autresApp() : []).forEach(function (g) { g.l.forEach(function (x) {
      if (!Array.isArray(x.o) || x.o.indexOf(cle) < 0 || LI.some(function (li) { return li.getAttribute('data-id') === x.id; })) return;
      var li = document.createElement('li'), a = document.createElement('a'), s = document.createElement('span'), t = document.createElement('b'), e = document.createElement('em'), q = document.createElement('span');
      li.setAttribute('data-id', x.id); a.href = x.h; t.textContent = x.t; e.textContent = Math.max(1, Math.round(+x.min) || 1) + ' min'; q.textContent = x.q || g.n;
      s.appendChild(t); s.appendChild(e); s.appendChild(q); a.appendChild(M.dessinApp(x.id)); a.appendChild(s); li.appendChild(a);
      LI.splice(Math.min(1, LI.length), 0, li);
    }); });
  }
  function dessine() {
    ajoute();
    var app = window.__mdApp, ids = bilan(), R = [], cle;
    LI.forEach(function (li, k) {
      var id = li.getAttribute('data-id');
      if (!ids[id]) R.push({ li: li, k: k, f: app && M.seanceOuverte && M.seanceOuverte(id) === false ? 1 : 0 });
    });
    R.sort(function (x, y) { return x.f - y.f || x.k - y.k; });
    cle = tout + R.map(function (r) { return r.k; }).join();
    if (cle !== vu) {
      vu = cle;
      LI.forEach(function (li) { if (li.parentNode) ul.removeChild(li); });
      R.forEach(function (r) { ul.insertBefore(r.li, lp); });
      ul.classList.toggle('tout', tout);
      lp.hidden = R.length <= N + 1;                       // une seule de plus : elle est montrée, sans bouton
      if (lp.hidden) ul.classList.add('tout');
      b.setAttribute('aria-expanded', String(tout));
      b.textContent = tout ? ul.getAttribute('data-moins') : ul.getAttribute('data-plus').replace('{n}', R.length - N);
    }
    var L = app ? (Array.isArray(app.mondes) ? app.mondes : []) : null, n = 0;
    MO.forEach(function (li) { var oui = !L || L.indexOf(li.getAttribute('data-monde')) >= 0; li.hidden = !oui; if (oui) n++; });
    g.hidden = !n;
    if (app && n && !histo && sea && sea.mdoBloc && M.blocs) {   // les séances d'un monde portent l'identifiant world_<monde>
      histo = true;
      MO.forEach(function (li) { if (!li.hidden) sea.mdoBloc.L['world_' + li.getAttribute('data-monde')] = li.querySelector('a').getAttribute('href'); });
      M.blocs(document.body);   // 18-12 (nuit) : sans rien, il ne refaisait rien, et un monde écouté manquait dans « Tes séances »
    }
    fleches();
  }
  b.addEventListener('click', function () {
    tout = !tout; dessine();
    if (tout) { var a = ul.children[N] && ul.children[N].querySelector('a'); if (a) a.focus({ preventScroll: true }); }
    else if (ul.getBoundingClientRect().top < 0) bloc.scrollIntoView({ block: 'start' });
  });

  /* la rangée des mondes : deux flèches à la souris, le doigt ailleurs */
  function fleches() {
    var x = Math.abs(m.scrollLeft), max = m.scrollWidth - m.clientWidth;
    if (fl[0]) { fl[0].disabled = x < 6; fl[1].disabled = x > max - 6; fl[0].parentNode.hidden = max < 6; }
  }
  Array.prototype.forEach.call(fl, function (f) {
    f.addEventListener('click', function () {
      var doux = !(window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches);
      m.scrollBy({ left: +f.getAttribute('data-d') * Math.max(180, m.clientWidth * .72), behavior: doux ? 'smooth' : 'auto' });
    });
  });
  m.addEventListener('scroll', fleches, { passive: true });
  window.addEventListener('resize', fleches);

  if (res && window.MutationObserver) {
    var t = 0, o = new MutationObserver(function () { if (!t) t = setTimeout(function () { t = 0; dessine(); }, 60); });
    o.observe(res, { attributes: true, attributeFilter: ['hidden'], childList: true, subtree: true });
  }
  if (M.surSeancesApp) M.surSeancesApp(dessine);
  dessine();
  window.addEventListener('load', dessine);
})();
