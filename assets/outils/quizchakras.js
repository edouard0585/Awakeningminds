/* Quiz chakras de la semaine (09-12-2026) — MeditaDream.
   - MDO_PC.questions : les 10 questions de la semaine, une par famille (nom, sens, lieu, ordre, couleur, élément, mantra,
     symbole, histoire, notion), à tour de rôle d'une semaine à l'autre : les mêmes pour tout le monde du lundi au dimanche,
     jamais deux fois la même question d'une semaine sur l'autre ; ordre des questions et des réponses remélangé chaque semaine.
     (Le tirage du moteur, au hasard dans les 48, pourrait reprendre une question de la semaine d'avant.)
   - MDO_PC.resultat : score, rang (paliers), et « 8/10 · semaine 50 » gardé pour le rappel de l'accueil.
   - MDO_PC.apres : score qui monte, anneau aux couleurs des chakras, lotus du rang qui se dessine, corrigé avec ta réponse
     et l'explication (le corrigé du moteur ne donne que la bonne réponse), Recommencer / Partager sous le score.
   Rien de coloré pendant les questions : une rangée aux couleurs des chakras donnerait la réponse des questions de couleur.
   Accueil : « Quiz de la semaine n° 50 » et les dates de la semaine. Données : MDO.D.quizchakras {familles, epoque, couleurs}. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = M.D.quizchakras || {}, T = M.D.t || {}, COUL = D.couleurs || [];
  var reduit = !!M.reduit || !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var chaque = function (xs, f) { Array.prototype.forEach.call(xs, f); };
  var mod = function (a, b) { return ((a % b) + b) % b; };
  var tx = function (k, o) { var s = String(T[k] || ''); for (var c in o) s = s.split('{' + c + '}').join(o[c]); return s; };

  // ───── la semaine (lundi → dimanche, heure locale) ─────
  function lundi(d) { var x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() - (x.getDay() + 6) % 7); return x; }
  function iso(d) {   // numéro de semaine ISO
    var x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() - (x.getDay() + 6) % 7 + 3);
    var a = new Date(x.getFullYear(), 0, 4);
    return 1 + Math.round(((x - a) / 864e5 - 3 + (a.getDay() + 6) % 7) / 7);
  }
  var ep = D.epoque || [2026, 12, 7], L0 = lundi(new Date());
  var W = Math.round((L0 - new Date(ep[0], ep[1] - 1, ep[2])) / 6048e5), NUM = iso(L0);
  function plage() {
    var fin = new Date(L0.getFullYear(), L0.getMonth(), L0.getDate() + 6);
    try {
      var f = new Intl.DateTimeFormat(M.lang, { day: 'numeric', month: 'long' });
      return f.formatRange ? f.formatRange(L0, fin) : f.format(L0) + ' – ' + f.format(fin);
    } catch (e) { return ''; }
  }
  function prochain() {
    var x = new Date(L0.getFullYear(), L0.getMonth(), L0.getDate() + 7);
    try {
      var s = x.toLocaleDateString(M.lang, { weekday: 'long', day: 'numeric', month: 'long' });
      return M.lang === 'es' ? s.replace(', ', ' ') : s;   // « el lunes 14 de diciembre », sans virgule
    } catch (e) { return ''; }
  }
  function hache(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }

  function semaine(cfg) {
    var par = {};
    (cfg.questions || []).forEach(function (q) { (par[q.slot] = par[q.slot] || []).push(q); });
    var xs = (D.familles || []).map(function (f) { var l = par[f] || []; return l.length ? l[mod(W, l.length)] : null; }).filter(Boolean);
    if (xs.length < 5) return null;   // banque inattendue : le moteur tire lui-même
    return M.melange(xs, mod(W * 7919 + 104729, 4294967296)).map(function (q) {
      return { id: q.id, q: q.q, expl: q.expl, ch: q.ch, options: M.melange(q.options, mod(hache(q.id) + W * 31, 4294967296)) };
    });
  }

  // ───── dessin au trait (lotus du rang) ─────
  function prepare(svg) {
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
  function trace(x, T) {
    var acc = 0;
    x.traits.forEach(function (t) {
      var debut = acc / x.total * T * 0.8, duree = Math.max(0.3, t.L / x.total * T * 1.3);
      acc += t.L;
      t.p.style.transition = 'stroke-dashoffset ' + duree.toFixed(2) + 's cubic-bezier(.42,.05,.3,1) ' + debut.toFixed(2) + 's';
      t.p.style.strokeDashoffset = '0px';
    });
    x.points.forEach(function (p, n) { p.style.transition = 'opacity .6s ease ' + (T * 0.75 + n * 0.03).toFixed(2) + 's'; p.style.opacity = '1'; });
  }
  function complet(x) {   // état final, sans animation
    x.traits.forEach(function (t) { t.p.style.transition = 'none'; t.p.style.strokeDashoffset = '0px'; });
    x.points.forEach(function (p) { p.style.transition = 'none'; p.style.opacity = '1'; });
  }

  window.MDO_PC = {
    questions: function (cfg) { return semaine(cfg); },
    resultat: function (R, cfg, QQ) {
      var score = 0;
      QQ.forEach(function (q, n) { var o = q.options[(R[n] || [])[0]]; if (o && o.ok) score++; });
      var max = QQ.length, pals = cfg.paliers || [];
      var pal = pals.filter(function (p) { return score <= p.max; })[0] || pals[pals.length - 1] || {};
      return { cle: pal.cle, score: score, max: max, resultat: tx('resultat_court', { score: score, max: max, n: NUM }) || (score + '/' + max) };
    },
    apres: function (el, r, R, QQ) {
      var res = el.querySelector('.qc-r'); if (!res) return;
      var sem = res.querySelector('[data-qc-sem]'); if (sem && T.semaine) sem.textContent = tx('semaine', { n: NUM });
      var lu = res.querySelector('[data-qc-lundi]'), d = prochain(); if (lu && d && T.lundi) lu.textContent = tx('lundi', { date: d });
      var fin = el.querySelector('.ot-pc-fin'), tete = res.querySelector('.qc-tete');
      if (fin && tete) tete.parentNode.insertBefore(fin, tete.nextSibling);
      var rc = res.querySelector('[data-recap]');
      if (rc) rc.innerHTML = QQ.map(function (q, n) {
        var bon = q.options.filter(function (o) { return o.ok; })[0] || {}, mien = q.options[(R[n] || [])[0]] || {}, ok = !!mien.ok;
        return '<li class="' + (ok ? 'bon' : 'faux') + '"' + (q.ch != null && COUL[q.ch] ? ' style="--qc:' + COUL[q.ch] + '"' : '') + '><b>' + E(q.q) + '</b>'
          + (ok ? '' : '<span class="qc-ta">' + E(tx('ta_rep', { r: mien.t || '' })) + '</span>')
          + '<span class="qc-ok">' + E(tx('bonne_rep', { r: bon.t || '' })) + '</span>'
          + (q.expl ? '<span class="qc-ex">' + E(q.expl) + '</span>' : '') + '</li>';
      }).join('');
      // score qui monte, anneau, lotus du rang
      var nb = res.querySelector('[data-qc-nb]'), plein = res.querySelector('.qc-anneau .plein'), lotus = res.querySelector('[data-qc-lotus]');
      var pc = r.max ? Math.round(r.score / r.max * 100) : 0, x = null, fini = false, parti = false;
      function final() { if (fini) return; fini = true; if (nb) nb.textContent = r.score; if (plein) plein.style.strokeDashoffset = String(100 - pc); if (x) complet(x); }
      if (reduit) { final(); return; }
      if (nb) nb.textContent = '0';
      if (lotus) x = prepare(lotus);
      requestAnimationFrame(function () { requestAnimationFrame(function () {
        if (fini) return;
        parti = true;
        if (plein) plein.style.strokeDashoffset = String(100 - pc);
        if (x) trace(x, 2.8);
        var t0 = performance.now();
        (function compte(t) {
          var k = Math.min(1, (t - t0) / 1300), v = Math.round(r.score * (1 - Math.pow(1 - k, 3)));
          if (nb && !fini) nb.textContent = v;
          if (k < 1 && !fini) requestAnimationFrame(compte);
        })(t0);
      }); });
      setTimeout(function () { if (!parti || (nb && nb.textContent !== String(r.score))) final(); }, 2600);   // images bloquées (page en arrière-plan) : état final
    }
  };

  function accueil() {
    var s = document.querySelector('[data-qc-semaine]'); if (!s || !T.semaine) return;
    var p = plage();
    s.innerHTML = '<b>' + E(tx('semaine', { n: NUM })) + '</b>' + (p ? '<span>' + E(p) + '</span>' : '');
    s.hidden = false;
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', accueil); else accueil();
})();
