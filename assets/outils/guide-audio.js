/* Lecteur guidé commun : body scan et relaxation musculaire progressive — MeditaDream, 11-12-2026.
   La voix est un <audio preload="metadata"> (audio.meditadream.com, sans en-têtes CORS : jamais de Web Audio sur elle).
   L'ambiance facultative passe par MDO.boucle, à volume bas (curseur / 100 × 0,3), coupée à la pause, fondue à la fin.
   Données (MDO.D.ga) : cle, titre, src, duree, carte [[t0, t1, texte, zone ou groupe, phase?], …], chap [[t0, clé, nom], …],
   groupes {clé: [zones de base]}, cible {zone touchée: temps}, sons, vol.
   window.MDO_GA(H) branche le lecteur. Crochets facultatifs : H.init(P), H.ligne(i, ligne, P), H.temps(t, i, P), H.etat(etat, P) ;
   H.exclu = {groupe: 1} : groupes qui ne laissent pas de trace « déjà parcouru ».
   Mémoire : mdo_ga_<clé>_<langue> (position), mdo_ga_<clé>_n (séances finies), mdo_ga_st (sous-titres), mdo_ga_amb (ambiance).
   Mesure : MDO.mesure('debut' | 'fin').
   18-12-2026 : d'autres durées de la même séance (G.versions = {minutes: {src, duree, k, chap: [débuts], cible, l: [[t0, t1, rang du
   texte dans G.txt, zone ou groupe, phase?], …]}}) ; radios .ga-dur ; chaque durée garde sa position (mdo_ga_<clé>_<langue>_<minutes>),
   la durée choisie est gardée (mdo_ga_<clé>_duree, 0 : la séance d'origine). Changée en séance : même étape, autre durée.
   24-12-2026 : dans l'app, la voix que la personne a choisie (window.__mdApp.voix). Le paquet de l'app apporte ses séances
   (window.MDO_GUIDES = {voix: {minutes, 0 pour la séance d'origine: {src, duree, k (séance d'origine), t: [silence avant, durée de la
   phrase, …] en centièmes, chap, cible}}}, lues dans voix-<langue>-<voix>.json par _tools/paquet_outils.py) : mêmes phrases, mêmes
   étapes, autres instants ; chaque voix garde sa position. Sans elles, la voix du site ; sans réseau aussi, si elle seule est sur le téléphone.
   12-12-2026 : fin de séance, « Me le rappeler chaque jour » (window.MDO_RAPPEL, assets/outils/rappel.js) : rappel quotidien
   à l'heure où la séance a commencé, arrondie à 5 minutes. Aucune mesure nouvelle. */
(function () {
  'use strict';
  function unis(s) { return String(s).replace(/(\d) (?=(?:min|s)(?![a-z]))/g, '$1\u00a0').replace(/(min) (?=\d)/g, '$1\u00a0'); }   // 25-12 : « 17 min 24 s » ne se coupe jamais
  window.MDO_GA = function (H) {
    var M = window.MDO, G = M && M.D && M.D.ga, root = document.querySelector('.ga');
    if (!G || !root) return null;
    H = H || {};
    var NV = window.__mdApp && window.__mdApp.voix, GV = window.MDO_GUIDES && window.MDO_GUIDES[NV], PQ = window.__mdPaquet;
    var VG = [0].concat(Object.keys(G.versions || {}));
    if (GV && !VG.every(function (v) { return GV[v] && GV[v].t.length === 2 * (+v ? G.versions[v].l : G.carte).length; })) GV = null;
    if (GV && navigator.onLine === false && PQ && PQ.garde && !VG.some(function (v) { return PQ.garde(GV[v].src); })
        && VG.some(function (v) { return PQ.garde(+v ? G.versions[v].src : G.src); })) GV = null;
    if (GV) {
      var instants = function (X, l) { var t = 0; return l.map(function (x, n) { var a = t + X.t[2 * n]; t = a + X.t[2 * n + 1]; return [a / 100, t / 100].concat(x.slice(2)); }); };
      G.carte = instants(GV[0], G.carte); G.chap = G.chap.map(function (c, n) { return [GV[0].chap[n], c[1], c[2]]; });
      G.src = GV[0].src; G.duree = GV[0].duree; G.cible = GV[0].cible;
      VG.slice(1).forEach(function (v) { var X = GV[v], W = G.versions[v]; W.l = instants(X, W.l); W.src = X.src; W.duree = X.duree; W.chap = X.chap; W.cible = X.cible; });
    }
    var $ = function (s) { return root.querySelector(s); };
    var $$ = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
    var L = G.carte, CH = G.chap, DUR = G.duree, CLE = 'ga_' + G.cle + '_' + M.lang + (GV ? '_' + NV : ''), EXCLU = H.exclu || { corps: 1 };
    var el = {
      pan: $('.ga-pan'), k: $('.ga-k'), titre: $('.ga-titre'), st: $('.ga-st'), stx: $('.ga-st span'), cmd: $('.ga-pan .ga-cmd'),
      go: $('.ga-go'), goTxt: $('.ga-go span'), zero: $('.ga-zero'), ctl: $('.ga-ctl'), play: $('.ga-play'), prec: $('.ga-prec'),
      suiv: $('.ga-suiv'), rec: $('.ga-rec'), av: $('.ga-av'), err: $('.ga-err'), errb: $('.ga-encore-son'), rail: $('.ga-rail i'),
      pos: $('.ga-pos'), t: $('.ga-t'), son: $('.ga-son'), chs: $$('.ga-chap button'), sst: $('.ga-sst'), vol: $('.ga-vol'),
      volr: $('.ga-volr'), dire: $('.ga-dire'), fin: $('.ga-fin'), n: $('.ga-n'), encore: $('.ga-encore'), svg: $('.ga-svg'),
      rap: $('.ga-rap'), rapP: $('.ga-rap-p'), tt: $('.ga-tt')
    };
    var A = $('.ga-audio'), ZT = {}, ZG = {};
    $$('.ga-zt').forEach(function (p) { ZT[p.getAttribute('data-z')] = p; });
    $$('.ga-g').forEach(function (e) { ZG[e.getAttribute('data-g')] = e; });

    var etat = 'repos', i = -2, ch = -1, sec = -1, raf = 0, boucle = null, voulu = null, glisse = false, dernier = 0, tDer = 0,
        attT = 0, finT = 0, mesure = false, depart = '', vu = 0, debutMin = null;
    var amb = M.lit('ga_amb', null) || {};
    if (G.sons.indexOf(amb.son) < 0) amb.son = 'aucun';
    if (!(amb.vol >= 0 && amb.vol <= 100)) amb.vol = G.vol;
    var stOn = M.lit('ga_st', true) !== false;
    var P = { root: root, G: G, L: L, el: el, audio: A, allume: allume, etat: function () { return etat; } };

    // ───────────── autres durées de la séance (18-12) ─────────────
    var VS = G.versions || {}, SRC = G.src, CIBLE = G.cible, CLE0 = CLE, duree = 0, K0 = unis(el.k.textContent), TICKS = $$('.ga-tk');
    function pose(v) {                         // branche une durée : narration, phrases, étapes, position gardée
      var X = VS[v];
      duree = X ? v : 0;
      SRC = X ? X.src : G.src; DUR = X ? X.duree : G.duree; CIBLE = X ? X.cible : G.cible; CLE = X ? CLE0 + '_' + v : CLE0;
      if (X && !X.carte) X.carte = X.l.map(function (x) { return [x[0], x[1], G.txt[x[2]]].concat(x.slice(3)); });
      L = P.L = X ? X.carte : G.carte;
      CH = X ? G.chap.map(function (c, n) { return [X.chap[n], c[1], c[2]]; }) : G.chap;
      el.tt.textContent = M.horloge(DUR); el.pos.max = Math.floor(DUR);
      TICKS.forEach(function (e, n) { if (CH[n + 1]) e.style.left = (100 * CH[n + 1][0] / DUR).toFixed(2) + '%'; });
      el.chs.forEach(function (b, n) { b.querySelector('b').textContent = M.horloge(CH[n][0]); });
      i = -2; ch = -1; sec = -1; dernier = 0; voulu = null;
    }
    function choisitDuree(v) {
      if (v === duree) return;
      var avant = etat, k = avant === 'lecture' || avant === 'pause' ? chapA(A.currentTime || tDer) : -1;
      if (k >= 0) garde(A.currentTime || tDer);
      pose(v);
      M.garde('ga_' + G.cle + '_duree', v);
      el.err.hidden = true;
      if (k < 0) { tDer = 0; A.src = SRC; repos(); return; }
      var t = CH[k][0];                         // en séance : la même étape, dans l'autre durée
      voulu = t; A.src = SRC + (t > 0 ? '#t=' + t.toFixed(1) : '');
      if (avant === 'lecture') joue();
      maj(t, true);
    }
    function repos() {                         // au repos : reprendre là où cette durée s'est arrêtée, ou commencer
      var r = reprise();
      el.k.textContent = VS[duree] ? unis(VS[duree].k) : K0;
      el.goTxt.textContent = r > 0 ? M.t('reprendre', { t: M.horloge(Math.floor(r)) }) : M.t('commencer');
      el.zero.hidden = !(r > 0);
      if (r > 0) chapitre(r);
      else { ch = -1; el.chs.forEach(function (b) { b.removeAttribute('aria-current'); b.classList.remove('fait'); b.style.setProperty('--p', '0'); }); }
      temps(r, true);
    }

    // ───────────── recherche dans la carte ─────────────
    function ligneA(t) {                       // dernière ligne commencée à l'instant t (−1 avant la première)
      var a = 0, b = L.length - 1, r = -1;
      while (a <= b) { var m = (a + b) >> 1; if (L[m][0] <= t + 0.05) { r = m; a = m + 1; } else b = m - 1; }
      return r;
    }
    function chapA(t) { var r = 0; for (var k = 1; k < CH.length; k++) if (CH[k][0] <= t + 0.05) r = k; return r; }
    function borne(t) { return Math.max(0, Math.min(DUR - 0.25, t || 0)); }

    // ───────────── silhouette ─────────────
    function allume(k) {
      var on = {}, tout = k === 'corps';
      if (!tout) (G.groupes[k] || []).forEach(function (z) { on[z] = 1; });
      root.classList.toggle('ga-tout', tout);
      for (var z in ZT) { var o = !!on[z]; ZT[z].classList.toggle('on', o); if (ZG[z]) ZG[z].classList.toggle('on', o); }
      root.setAttribute('data-z', k || '');
    }
    function marque(j) {                       // zones déjà parcourues : la carte du corps se dessine
      var vu = {};
      for (var x = 0; x < j; x++) { var k = L[x][3]; if (!EXCLU[k]) (G.groupes[k] || []).forEach(function (z) { vu[z] = 1; }); }
      for (var z in ZT) ZT[z].classList.toggle('vu', !!vu[z]);
    }

    // ───────────── affichage ─────────────
    function montre(j, t) {
      if (j !== i) {
        i = j;
        var x = j >= 0 ? L[j] : null;
        el.st.classList.remove('aide', 'passe', 'neuf');
        el.stx.textContent = x ? x[2] : ' ';
        if (x && !M.reduit) { void el.st.offsetWidth; el.st.classList.add('neuf'); }
        allume(x ? x[3] : L[0][3]);
        marque(Math.max(0, j));
        if (H.ligne) H.ligne(j, x, P);
      }
      var passe = j >= 0 && t > L[j][1] + 1.5;
      if (passe !== el.st.classList.contains('passe')) el.st.classList.toggle('passe', passe);
    }
    function chapitre(t) {
      var k = chapA(t);
      if (k !== ch) {
        ch = k;
        el.chs.forEach(function (b, n) {
          if (n === k) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
          b.classList.toggle('fait', n < k);
          if (n !== k) b.style.setProperty('--p', n < k ? '1' : '0');
        });
        if (etat !== 'repos') { el.k.textContent = M.t('chapitre', { n: k + 1, t: CH.length }); el.titre.textContent = CH[k][2]; }
      }
      var a = CH[k][0], b = k + 1 < CH.length ? CH[k + 1][0] : DUR;
      el.chs[k].style.setProperty('--p', Math.max(0, Math.min(1, (t - a) / (b - a))).toFixed(3));
    }
    function temps(t, force) {
      var s = Math.floor(t);
      el.rail.style.transform = 'scaleX(' + Math.min(1, t / DUR).toFixed(4) + ')';
      if (s === sec && !force) return;
      sec = s;
      el.t.textContent = M.horloge(s);
      if (!glisse) el.pos.value = s;
      el.pos.setAttribute('aria-valuetext', M.t('sur', { a: M.horloge(s), b: M.horloge(DUR) }));
      if (etat === 'lecture' && Math.abs(s - dernier) >= 5) { dernier = s; garde(t); }
    }
    function maj(t, force) {
      tDer = t;
      var j = ligneA(t);
      montre(j, t); chapitre(t); temps(t, force);
      if (H.temps) H.temps(t, j, P);
    }
    function image() {
      raf = 0; vu = Date.now();
      if (voulu == null) maj(A.currentTime || 0);   // 18-12 : pas de retour au début pendant qu'une autre durée se charge
      if (etat === 'lecture') raf = requestAnimationFrame(image);
    }
    function dire(txt) { el.dire.textContent = txt; }

    // ───────────── mémoire ─────────────
    function garde(t) { M.garde(CLE, t > 15 && t < DUR - 30 ? Math.round(t) : 0); }
    function reprise() {
      var s = +M.lit(CLE, 0) || 0;
      if (!(s > 15 && s < DUR - 30)) return 0;
      var j = ligneA(s);
      return Math.max(0, (j >= 0 && s < L[j][1] + 1.5 ? L[j][0] : s - 1) - 0.3);
    }

    // ───────────── ambiance ─────────────
    function gain() { return amb.vol / 100 * 0.3; }
    function ambiance(oui) {
      if (amb.son === 'aucun') { if (boucle) { boucle.stop(1.5); boucle = null; } return; }
      if (oui) { if (boucle) boucle.volume(gain()); else boucle = M.boucle(M.base + 'sons/' + amb.son + '.mp3', gain()); }
      else if (boucle) boucle.volume(0);
    }

    // ───────────── états ─────────────
    function passe(e) {
      if (etat === e) return;
      var avant = etat;
      etat = e;
      root.setAttribute('data-etat', e);
      if (e === 'lecture') {
        el.cmd.hidden = true; el.ctl.hidden = false;
        el.play.setAttribute('aria-label', M.t('pause'));
        ambiance(true); M.eveil(true);
        if (avant === 'repos' || avant === 'fin') {
          ch = -1; i = -2;
          var dd = new Date(); debutMin = Math.round((dd.getHours() * 60 + dd.getMinutes()) / 5) * 5;   // l'heure du rappel
          if (el.rapP) el.rapP.textContent = '';
        }
        if (!raf) raf = requestAnimationFrame(image);
        if (!mesure) { mesure = true; M.mesure('debut', { depart: depart }); }
      } else if (e === 'pause') {
        el.play.setAttribute('aria-label', M.t('lecture'));
        ambiance(false); M.eveil(false); attente(false);
        garde(A.currentTime || tDer);
      }
      if (H.etat) H.etat(e, P);
      session();
    }
    function attente(oui) {
      clearTimeout(attT);
      if (oui) attT = setTimeout(function () { el.son.classList.add('on'); }, 350);
      else el.son.classList.remove('on');
    }
    function joue() {
      M.debloque();
      clearTimeout(finT);
      if (etat === 'fin') { el.fin.hidden = true; el.pan.hidden = false; }
      if (A.ended) A.src = SRC;   // 18-12 : WebKit (iPhone, Safari) déclare fini aussitôt un son terminé qu'on relance : on le recharge
      attente(true);
      var p;
      try { p = A.play(); } catch (e) { p = null; }
      if (p && p.then) p.then(function () { attente(false); }, function (e) { attente(false); if (e && e.name === 'NotAllowedError' && etat === 'lecture') passe('pause'); });
      passe('lecture');
    }
    function lance(t) {
      t = borne(t);
      el.err.hidden = true;
      if (A.readyState >= 1 && !A.ended) { try { A.currentTime = t; } catch (e) {} }
      else if (t > 0 || A.ended) { voulu = t > 0 ? t : null; A.src = SRC + (t > 0 ? '#t=' + t.toFixed(1) : ''); }   // iOS ne charge rien avant play() : on part de t
      joue();
      maj(t, true);
    }
    function saut(t, jouer) {
      t = borne(t);
      if (etat === 'repos' || etat === 'fin' || (jouer && etat === 'pause')) { lance(t); return; }
      if (A.readyState >= 1) { try { A.currentTime = t; } catch (e) {} } else voulu = t;
      dernier = Math.floor(t);
      maj(t, true);
      session();
    }
    function fin() {
      if (etat === 'fin') return;
      passe('fin');
      M.garde(CLE, 0);
      var n = (+M.lit('ga_' + G.cle + '_n', 0) || 0) + 1;
      M.garde('ga_' + G.cle + '_n', n);
      el.n.textContent = M.t('stats', { n: n });
      allume('corps');
      el.st.classList.add('passe');
      if (boucle) { boucle.stop(8); boucle = null; }
      M.eveil(false);
      dire(M.t('dire_fin'));
      M.mesure('fin', {});
      finT = setTimeout(function () {
        el.pan.hidden = true; el.fin.hidden = false;
        try { el.fin.focus({ preventScroll: true }); } catch (e) { el.fin.focus(); }
        var r = el.fin.getBoundingClientRect();
        if (r.top > window.innerHeight * 0.85 || r.bottom < 0) el.fin.scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'start' });
      }, M.reduit ? 200 : 1600);
    }

    // ───────────── l'élément audio ─────────────
    A.addEventListener('loadedmetadata', function () {
      if (voulu != null) { var t = voulu; voulu = null; if (Math.abs((A.currentTime || 0) - t) > 1) { try { A.currentTime = t; } catch (e) {} } }
    });
    A.addEventListener('play', function () { if (etat !== 'lecture' && etat !== 'fin') passe('lecture'); });
    A.addEventListener('pause', function () { if (!A.ended && etat === 'lecture') passe('pause'); });
    A.addEventListener('playing', function () { attente(false); el.err.hidden = true; });
    A.addEventListener('waiting', function () { if (etat === 'lecture') attente(true); });
    A.addEventListener('seeked', function () { if (etat !== 'repos') maj(A.currentTime, true); });
    // onglet en arrière-plan ou écran éteint : plus d'images, mais la position et l'état suivent quand même
    A.addEventListener('timeupdate', function () { if (etat === 'lecture' && Date.now() - vu > 500) maj(A.currentTime); });
    A.addEventListener('ended', fin);
    A.addEventListener('error', function () {
      attente(false);
      if (etat === 'repos' && !A.currentSrc) return;
      el.err.hidden = false;
      if (etat === 'lecture') passe('pause');
    });

    // ───────────── commandes ─────────────
    el.go.addEventListener('click', function () { var r = reprise(); depart = r ? 'reprise' : 'debut'; lance(r); dire(M.t('dire_lecture')); });
    el.zero.addEventListener('click', function () { depart = 'debut'; M.garde(CLE, 0); lance(0); dire(M.t('dire_lecture')); });
    el.play.addEventListener('click', function () {
      if (etat === 'lecture') { A.pause(); passe('pause'); dire(M.t('dire_pause')); }
      else { joue(); dire(M.t('dire_lecture')); }
    });
    el.rec.addEventListener('click', function () { saut((A.currentTime || tDer) - 15); });
    el.av.addEventListener('click', function () { saut((A.currentTime || tDer) + 15); });
    function versChap(n, jouer) { if (n < 0 || n >= CH.length) return; saut(CH[n][0], jouer); dire(M.t('dire_chap', { n: CH[n][2] })); }
    el.prec.addEventListener('click', function () {
      var t = A.currentTime || tDer, k = chapA(t);
      versChap(t - CH[k][0] > 3 || k === 0 ? k : k - 1);
    });
    el.suiv.addEventListener('click', function () { versChap(chapA(A.currentTime || tDer) + 1); });
    el.chs.forEach(function (b, n) { b.addEventListener('click', function () { depart = depart || 'chapitre'; versChap(n, true); }); });
    el.encore.addEventListener('click', function () { depart = 'encore'; M.garde(CLE, 0); lance(0); });
    if (el.rap && !window.MDO_RAPPEL) el.rap.hidden = true;
    if (el.rap) el.rap.addEventListener('click', function () {   // un rappel chaque jour, à l'heure où la séance a commencé
      var R = window.MDO_RAPPEL; if (!R) return;
      var d = new Date(), v = debutMin == null ? Math.round((d.getHours() * 60 + d.getMinutes()) / 5) * 5 : debutMin;
      R.ics({ min: v, duree: Math.ceil(DUR / 300) * 5, titre: M.t('rappel_titre', { s: G.court || G.titre }), texte: M.t('rappel_desc'),
        fichier: M.t('rappel_fichier') });
      el.rapP.textContent = '';
      setTimeout(function () { el.rapP.textContent = M.t('rappel_ok', { h: R.heure(v) }); }, 60);
    });
    el.errb.addEventListener('click', function () {
      el.err.hidden = true;
      var t = A.currentTime || tDer || 0;
      voulu = t > 0 ? t : null;
      A.src = SRC + (t > 0 ? '#t=' + t.toFixed(1) : '');
      joue();
    });
    el.svg.addEventListener('click', function (e) {     // toucher une zone du corps : la voix y va
      var p = e.target.closest ? e.target.closest('.ga-zt') : null;
      var t = p && CIBLE[p.getAttribute('data-z')];
      if (t == null) return;
      depart = depart || 'zone';
      saut(t, true);
      dire(M.t('dire_chap', { n: CH[chapA(t)][2] }));
    });
    // la barre de progression
    el.pos.addEventListener('input', function () {
      glisse = true;
      var v = +el.pos.value;
      el.t.textContent = M.horloge(v);
      el.rail.style.transform = 'scaleX(' + Math.min(1, v / DUR).toFixed(4) + ')';
    });
    el.pos.addEventListener('change', function () { glisse = false; depart = depart || 'barre'; saut(+el.pos.value); });
    el.pos.addEventListener('keydown', function (e) {
      var d = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5, PageDown: -30, PageUp: 30 }[e.key];
      if (!d) return;
      e.preventDefault();
      saut((etat === 'repos' ? 0 : A.currentTime || tDer) + d);
    });
    // sous-titres
    function sousTitres(on) { stOn = on; el.sst.setAttribute('aria-checked', on ? 'true' : 'false'); root.setAttribute('data-st', on ? 'oui' : 'non'); }
    el.sst.addEventListener('click', function () { sousTitres(!stOn); M.garde('ga_st', stOn); });
    // ambiance
    root.addEventListener('change', function (e) {
      if (e.target.name === 'ga-duree') { choisitDuree(+e.target.value); return; }
      if (e.target.name !== 'ga-amb') return;
      amb.son = e.target.value; M.garde('ga_amb', amb);
      el.vol.hidden = amb.son === 'aucun';
      if (boucle) { boucle.stop(1.5); boucle = null; }
      M.debloque();
      if (etat === 'lecture') ambiance(true);
    });
    el.volr.addEventListener('input', function () {
      amb.vol = +el.volr.value; el.volr.style.setProperty('--v', amb.vol + '%'); M.garde('ga_amb', amb);
      if (boucle && etat === 'lecture') boucle.volume(gain());
    });
    // barre d'espace : lecture / pause (quand le lecteur est à l'écran)
    document.addEventListener('keydown', function (e) {
      if (e.code !== 'Space' || e.target.closest('input,button,a,textarea,select,label,[contenteditable]') || etat === 'fin') return;
      var r = root.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) return;
      e.preventDefault();
      if (etat === 'repos') el.go.click(); else el.play.click();
    });
    // liens du texte vers un chapitre (« essayer » : data-ot = clé du chapitre)
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a.ot-go[data-ot]'); if (!a) return;
      var k = a.getAttribute('data-ot');
      for (var n = 0; n < CH.length; n++) if (CH[n][1] === k) { depart = depart || 'lien'; versChap(n, true); break; }
    });
    // garder la position en quittant la page
    function sauve() { if (etat === 'lecture' || etat === 'pause') garde(A.currentTime || tDer); }
    window.addEventListener('pagehide', sauve);
    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState === 'hidden') sauve();
      else if (etat === 'lecture' && !raf) raf = requestAnimationFrame(image);
    });

    // ───────────── écran verrouillé, casque, montre ─────────────
    var MS = navigator.mediaSession;
    function session() {
      if (!MS) return;
      try {
        MS.playbackState = etat === 'lecture' ? 'playing' : etat === 'pause' ? 'paused' : 'none';
        if (MS.setPositionState && A.duration > 0 && isFinite(A.duration)) MS.setPositionState({ duration: A.duration, playbackRate: A.playbackRate || 1, position: Math.min(A.currentTime || 0, A.duration) });
      } catch (e) {}
    }
    if (MS) {
      try {
        MS.metadata = new window.MediaMetadata({ title: window.__mdApp && window.__mdApp.nom || G.titre, artist: 'MeditaDream', artwork: [
          { src: '/assets/brand/icon-192.png', sizes: '192x192', type: 'image/png' }, { src: '/assets/brand/icon-512.png', sizes: '512x512', type: 'image/png' }] });
      } catch (e) {}
      var act = function (n, f) { try { MS.setActionHandler(n, f); } catch (e) {} };
      act('play', function () { if (etat === 'repos') el.go.click(); else joue(); });
      act('pause', function () { A.pause(); passe('pause'); });
      act('previoustrack', function () { el.prec.click(); });
      act('nexttrack', function () { el.suiv.click(); });
      act('seekbackward', function (d) { saut((A.currentTime || 0) - (d && d.seekOffset || 15)); });
      act('seekforward', function (d) { saut((A.currentTime || 0) + (d && d.seekOffset || 15)); });
      act('seekto', function (d) { if (d && d.seekTime != null) saut(d.seekTime); });
    }

    // ───────────── départ ─────────────
    sousTitres(stOn);
    var radio = root.querySelector('#ga-amb-' + amb.son); if (radio) radio.checked = true;
    el.vol.hidden = amb.son === 'aucun';
    el.volr.value = amb.vol; el.volr.style.setProperty('--v', amb.vol + '%');
    if (GV) {                                  // la page porte les temps de la voix du site : ceux de cette voix les remplacent
      var l0 = root.querySelector('label[for=ga-duree-0]');
      K0 = unis(GV[0].k); el.k.textContent = K0; if (l0) l0.textContent = Math.floor(G.duree / 60) + ' min';
      pose(0); A.src = SRC;
      // 26-12 : une même durée ne s'affiche qu'une fois (une voix peut dire la séance d'origine en 20 min, à côté du choix « 20 min »)
      var egale = Math.floor(G.duree / 60), dbl = VS[egale] && root.querySelector('#ga-duree-' + egale), ldbl = dbl && root.querySelector('label[for=ga-duree-' + egale + ']');
      if (dbl) { dbl.remove(); if (ldbl) ldbl.remove(); }
    }
    var d0 = +M.lit('ga_' + G.cle + '_duree', 0) || 0, rd = VS[d0] && root.querySelector('#ga-duree-' + d0);
    if (rd) { rd.checked = true; pose(d0); A.src = SRC; }
    if (rd || reprise() > 0) repos();
    if (H.init) H.init(P);
    return P;
  };
})();
