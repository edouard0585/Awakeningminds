/* Relaxation musculaire progressive (méthode Jacobson) — MeditaDream, 11-12-2026. Lecteur commun : guide-audio.js (MDO_GA).
   La phase dite par la voix (contracte, tiens, relâche, ressens…) pilote la scène : pendant la contraction la zone se serre
   et rougeoie, la jauge monte jusqu'à la bande « légère » et les secondes de la contraction sont comptées ; au relâchement
   la zone s'élargit et s'adoucit. Données : MDO.D.jc = {phases: {phase: mot}, tenues: …} ; 18-12 : en 15 et 20 min, chaque groupe se
   contracte deux ou trois fois : le temps de la contraction se lit dans les phrases en cours (tenue), plus dans « tenues ». */
(function () {
  'use strict';
  var M = window.MDO, J = M && M.D && M.D.jc;
  if (!window.MDO_GA || !J) return;
  var mot, sec, ph = 'repos';
  function phase(p, P) {
    if (p === ph) return;
    ph = p;
    P.root.setAttribute('data-ph', p);
    mot.textContent = J.phases[p] || '';
    if (!M.reduit) { mot.classList.remove('neuf'); void mot.offsetWidth; mot.classList.add('neuf'); }
  }
  // 19-12 (essai iPhone) : quand la voix dit elle-même combien de temps (« Maintiens deux secondes. »), le compteur part à la fin de
  // sa phrase et s'arrête à ce nombre ; il montait à 6, 7 ou 8 s pendant qu'elle disait deux.
  var DIT = { deux: 2, two: 2, dos: 2, trois: 3, three: 3, tres: 3, quatre: 4, four: 4, cuatro: 4, cinq: 5, five: 5, cinco: 5 };
  function dites(x) { var m = /(\S+) (?:secondes|seconds|segundos)/i.exec(x[2] || ''); return m && DIT[m[1].toLowerCase()] || 0; }
  function tenue(i, L) {   // [début du compte, début de « relâche », le plus haut chiffre] autour de la phrase i
    var a = i, r = i + 1, k;
    while (a >= 0 && L[a][4] !== 'tension') a--;
    while (r < L.length && L[r][4] !== 'relache') r++;
    if (a < 0 || !L[r] || L[a][3] !== L[i][3]) return null;
    for (k = a; k < r; k++) if (dites(L[k])) return [L[k][1], L[r][0], dites(L[k])];
    return [L[a][1], L[r][0], 99];
  }
  window.MDO_GA({
    exclu: { corps: 1, souffle: 1 },
    init: function (P) { mot = P.root.querySelector('.jc-mot'); sec = P.root.querySelector('.jc-sec'); },
    ligne: function (i, x, P) { phase(x ? x[4] : 'installation', P); },
    temps: function (t, i, P) {
      var x = i >= 0 ? P.L[i] : null, s = '', T = x && (x[4] === 'tension' || x[4] === 'maintien') ? tenue(i, P.L) : null;
      if (T && t >= T[0] && t < T[1]) s = M.t('sec', { n: Math.min(T[2], Math.floor(t - T[0]) + 1) });
      if (s !== sec.textContent) sec.textContent = s;
    },
    etat: function (e, P) { if (e === 'fin') { phase('fin', P); sec.textContent = ''; } }
  });
})();
