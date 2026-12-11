/* MeditaDream · quel type de méditation te correspond ? (11-12-2026, dessins refaits le même jour). Dépend de commun.js
   (window.MDO) ; chargé avant parcours.js, qui lit window.MDO_PC. La carte du ciel est un astrolabe : huit médaillons d'or,
   un par style ; à chaque réponse, la constellation (polygone lumineux et pointes en étoile) prend la forme de tes points,
   et le médaillon du style en tête s'allume. Au résultat, chaque branche vaut ton accord avec le style (comme parcours.js,
   pourcent « accord »), la couleur du style gagnant baigne la carte, chaque barre du classement reçoit son médaillon, et
   la phrase du style complémentaire ne reste que s'il talonne le premier (MDO.D.ty.proche). Sur téléphone, la carte se
   glisse dans l'écran affiché. Rien n'est envoyé ailleurs ; rien ne bouge en mouvement réduit. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = (M.D || {}).ty || {}, P = ((M.D || {}).parcours || {}).profils || {};
  var S = D.styles || [], G = D.geo || [160, 26, 118], CL = D.couleurs || {}, IC = D.icones || {};
  var ty = document.querySelector('.ty'); if (!ty || !S.length) return;
  var ciel = ty.querySelector('.ty-ciel'), poly = ty.querySelector('.ty-poly');
  var pts = [].slice.call(ty.querySelectorAll('.ty-pt'));
  var capK = ty.querySelector('.ty-cap-k'), capN = ty.querySelector('.ty-cap-n');
  var md = {};
  [].forEach.call(ty.querySelectorAll('[data-ty-s]'), function (g) { md[g.getAttribute('data-ty-s')] = g; });
  var mq = window.matchMedia ? window.matchMedia('(max-width: 860px)') : { matches: false };
  var etat = 'intro', cur = (D.repos || []).slice(), anim = 0;
  while (cur.length < S.length) cur.push(0.5);

  function nom(k) { return (P[k] || {}).nom || ''; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function legende(k, n) { if (capK) capK.textContent = k; if (capN) capN.textContent = n; }
  function allume(k) {
    for (var f in md) md[f].classList.toggle('on', f === k);
    pts.forEach(function (p, i) { p.classList.toggle('on', S[i] === k); });
    if (k && CL[k]) ty.style.setProperty('--w', CL[k]); else ty.style.removeProperty('--w');
  }

  // Téléphone : la carte vit dans l'écran affiché (accueil, sous la barre de progression, haut du résultat)
  function place() {
    var root = ty.querySelector('.ot-pc'); if (!root || !ciel) return;
    var cible = ty, avant = ty.firstChild;
    if (mq.matches) {
      var ec = root.querySelector('[data-ecran="' + etat + '"]');
      if (ec) {
        cible = ec;
        var top = etat === 'q' ? ec.querySelector('.ot-pc-top') : null;
        avant = top ? top.nextSibling : ec.firstChild;
      }
    }
    if (avant === ciel || (ciel.parentNode === cible && ciel.nextSibling === avant)) return;
    cible.insertBefore(ciel, avant || null);
  }
  if (mq.addEventListener) mq.addEventListener('change', place); else if (mq.addListener) mq.addListener(place);
  function passe(x) { if (x !== etat) { etat = x; ty.setAttribute('data-etat', x); } place(); }   // place() aussi si l'écran a été réécrit

  // constellation : valeur v (0 à 1) de chaque branche → polygone et pointes en étoile, avec un fondu de forme
  function xy(i, v) {
    var a = i * 2 * Math.PI / S.length, r = G[1] + (G[2] - G[1]) * v;
    return [G[0] + r * Math.sin(a), G[0] - r * Math.cos(a)];
  }
  function dessine(vs) {
    if (!poly) return;
    poly.setAttribute('points', vs.map(function (v, i) {
      var p = xy(i, v), x = p[0].toFixed(1), y = p[1].toFixed(1);
      if (pts[i]) pts[i].setAttribute('transform', 'translate(' + x + ' ' + y + ')');
      return x + ',' + y;
    }).join(' '));
  }
  function forme(cible) {
    cancelAnimationFrame(anim);
    if (M.reduit || !window.requestAnimationFrame) { cur = cible.slice(); dessine(cur); return; }
    var de = cur.slice(), t0 = performance.now(), T = 900;
    (function pas(t) {
      var x = Math.min(1, Math.max(0, (t - t0) / T)), e = 1 - Math.pow(1 - x, 3);
      cur = de.map(function (v, i) { return v + (cible[i] - v) * e; });
      dessine(cur);
      if (x < 1) anim = requestAnimationFrame(pas);
    })(t0);
  }

  function points(rep, Q, n) {
    var p = {};
    S.forEach(function (s) { p[s] = 0; });
    for (var i = 0; i < n && i < Q.length; i++) {
      (rep[i] || []).forEach(function (j) {
        var o = Q[i].options[j];
        if (o && o.p) for (var s in o.p) if (p[s] != null) p[s] += +o.p[s] || 0;
      });
    }
    return p;
  }
  function possibles(Q) {
    var p = {};
    S.forEach(function (s) { p[s] = 0; });
    Q.forEach(function (q) {
      S.forEach(function (s) { p[s] += Math.max.apply(null, [0].concat(q.options.map(function (o) { return +((o.p || {})[s]) || 0; }))); });
    });
    return p;
  }
  // médaillon d'un style (image de l'app sertie d'or), décrit dans la langue de la page
  function icone(k, t, cls) {
    var x = IC[k]; if (!x) return '';
    return '<img class="' + cls + '" src="' + esc(x[0]) + '" srcset="' + esc(x[0]) + ' 48w, ' + esc(x[1]) + ' 96w" sizes="' + t + 'px" width="' + t
      + '" height="' + t + '" alt="' + esc(x[2]) + '" title="' + esc(x[3]) + '" loading="lazy" decoding="async">';
  }

  window.MDO_PC = {
    etape: function (i, rep, Q) {
      passe('q');
      var p = points(rep, Q, i), mx = 0, tete = null;
      S.forEach(function (s) { if (p[s] > mx) { mx = p[s]; tete = s; } });
      forme(S.map(function (s) { return mx ? 0.12 + 0.88 * p[s] / mx : 0.12; }));
      if (tete) { allume(tete); legende(M.t('ty_kq'), nom(tete)); }
      else { allume(null); legende(M.t('ty_k1'), M.t('ty_n1')); }
    },
    apres: function (el, r, rep, Q) {
      passe('res');
      var p = points(rep, Q, Q.length), ps = possibles(Q), mx = 0, f = {};
      S.forEach(function (s) { f[s] = ps[s] ? p[s] / ps[s] : 0; if (f[s] > mx) mx = f[s]; });
      forme(S.map(function (s) { return mx ? 0.08 + 0.92 * f[s] / mx : 0.08; }));
      allume(r.cle);
      // style complémentaire : la phrase du 2e (gardée par data-si « rang ») ne reste que s'il talonne le premier
      var o = r.ordre || [], pc = r.pc || {}, a = +pc[o[0]] || 0, b = +pc[o[1]] || 0;
      if (!(a > 0 && b / a >= (+D.proche || 0.85))) {
        [].forEach.call(el.querySelectorAll('[data-ty-duo]'), function (x) { if (x.parentNode) x.parentNode.removeChild(x); });
      }
      // classement : la couleur et le médaillon de chaque style, le nom avec sa majuscule
      [].forEach.call(el.querySelectorAll('.ot-cl li'), function (li) {
        var x = li.querySelector('span'), t = x ? x.textContent : '';
        S.forEach(function (s) {
          if (nom(s) !== t) return;
          if (CL[s]) li.style.setProperty('--acc-rgb', CL[s]);
          if (x && !x.querySelector('img')) x.innerHTML = icone(s, 30, 'ty-cl-ic') + '<span class="ty-cl-n">' + esc(t.charAt(0).toUpperCase() + t.slice(1)) + '</span>';
        });
      });
    }
  };
  place();
})();
