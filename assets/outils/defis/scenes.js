/* MeditaDream · la plante qui grandit avec le défi (18-12-2026) : un lotus pour le défi de 7 jours, un bosquet de bambous pour celui
   de 14 jours, un arbre pour celui de 21 jours, un jardin pour celui de 30 jours. Un seul dessin par page, tout en haut. Elle
   pousse vraiment, d'un jour à l'autre : defis/vivant.js (MDO_VIVANT, WebGL 2) la dessine image par image dans un décor à l'encre
   et à l'aquarelle. Ici, on lui dit où aller et quand.
   Dépend de commun.js (window.MDO), de defis/suivi.js (window.MDO_DEFIS) et de defis/vivant.js. Se charge AVANT le moteur du défi
   (defis.js : racine .df ; defi7.js : racine .dj), pour recevoir son premier « df:maj ». Textes, adresses et style :
   _tools/outils_ui/defis_scenes.py. Aucune donnée lue ni gardée.
   Réglages : MDO.D.defisScenes = {'arbre-vivant': {n: 21, jours: [21], plante: 'arbre', decor, vignettes : adresses entières,
   annonce, alt, revoir, voir : textes, e: [le nom de l'étape de chaque jour], p: [sa phrase]}, …} ; 0 : avant le premier jour.
   Libellés : MDO.t('sc_jour' | 'sc_faits_0' | 'sc_faits_1' | 'sc_faits_n' | 'sc_bientot').
   Le jour de la plante suit les jours faits, sans arrondi : jours faits ÷ jours du défi × n.

   Dans la page (.df-scene, avec le compteur .df-sc-k et sa barre .df-sc-tr, un trait par jour) :
   - avant le départ : le film du défi, du jour 0 au dernier jour, en boucle (FOIS tours, puis la dernière image reste vivante). « Jour
     5 sur 7 » et la barre avancent avec la plante. Hors de l'écran, il attend. Il reprend quand on revient ;
   - le défi commence : la plante redevient graine, puis pousse à chaque jour fait ;
   - un jour fait de plus → elle pousse, quand la scène est à l'écran ; un jour décoché → elle revient ;
   - scène hors de l'écran (bouton « C'est fait » plus bas, sur téléphone) → une petite plante grandit dans un cadre en bas de
     l'écran, puis s'en va ; la grande attend qu'on la regarde ;
   - le nom de l'étape et sa phrase disent toujours le jour montré ;
   - dernier jour : un bouton la fait repousser depuis la graine ;
   - moins d'animations demandé → le dernier jour avant le départ, sans film ; ensuite elle change d'un coup, et le bouton montre
     les jours l'un après l'autre ;
   - pas de WebGL 2 → une image par jour, qui fond sur la suivante (jours-<plante>.webp, ou les vignettes si elle manque).
   Événement lu sur la racine : « df:maj » {faits, jours, jour, id} ; jours : 0 → pas de défi à l'écran, le film d'accueil.
   Posé par ce script : MDO_DEFIS.decor, la plante du jour pour la carte à télécharger.

   Pour un autre script ou un essai (MDO_SCENES) :
   pour(jours)                  nom de la scène d'un défi de cette durée, ou ''
   temps(nom, faits, jours)     jour de la plante (0 : la graine), à virgule
   phrase(faits, jours)         la phrase de ce jour, ou ''
   etape(faits, jours)          le nom de l'étape de ce jour, ou ''
   plante()                     la plante du grand cadre, ou null : jour(), va(t), rejoue(t, fin, ms), fige(t), image(t, largeur, fin) */
(function () {
  'use strict';
  var M = window.MDO, S = window.MDO_DEFIS; if (!M || !S || window.MDO_SCENES) return;
  var D = (M.D || {}).defisScenes || {}, MINI = 7000, FOIS = 8, PAUSE = 3600;   // MINI : temps du petit cadre ; PAUSE : la dernière image du film d'accueil, avant de repartir (ms)
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function calme() { return !!(M.reduit || (mq && mq.matches)); }
  function borne(x, a, b) { return Math.max(a, Math.min(b, x)); }

  // ───────────── le jour de la plante ─────────────
  function pour(jours) { for (var k in D) if (D[k].jours.indexOf(jours) >= 0) return k; return ''; }
  function temps(nom, faits, jours) { return borne(faits, 0, jours) / jours * D[nom].n; }
  function mot(quoi, nom, faits, jours) { return D[nom][quoi][Math.floor(temps(nom, faits, jours) + 0.02)]; }
  function phrase(faits, jours) { var k = pour(jours); return k ? mot('p', k, faits, jours) : ''; }
  function etape(faits, jours) { var k = pour(jours); return k ? mot('e', k, faits, jours) : ''; }
  function compte(f, n) { return M.t(f ? f === 1 ? 'sc_faits_1' : 'sc_faits_n' : 'sc_faits_0', { k: f, n: n }); }

  // ───────────── une plante dans un cadre ─────────────
  function plante(boite, nom, o) {   // o : {jour, petite, pret(), suit(t), rate()}. Celle de vivant.js ; si elle ne peut pas, une image par jour
    var s = D[nom], V = window.MDO_VIVANT, p = null, prete = false, mort = false, file = [];
    function pret() { if (mort) return; prete = true; file.splice(0).forEach(function (f) { f(); }); if (o.pret) o.pret(); }
    function secours() {
      if (mort) return;
      var j = p ? p.jour() : o.jour; if (p) p.detruit(); prete = false;
      p = images(boite, o.petite ? [s.vignettes] : [s.decor.replace('/decor-', '/jours-'), s.vignettes], { n: s.n, jour: j, pret: pret, suit: o.suit });
      if (o.rate) o.rate();
    }
    if (V && V.cree) p = V.cree(boite, s.plante, { fond: s.decor, jour: o.jour, calme: !!M.reduit, pret: pret, suit: o.suit, rate: secours });
    if (!p) secours();
    return {
      jour: function () { return p.jour(); },
      va: function (t) { p.va(t); },
      rejoue: function (t, fin, ms) { p.rejoue(t, { fin: fin, ms: ms }); },
      fige: function (t) { p.fige(t); },
      image: function (t, l, fin) {   // fin(canvas, ou null)
        function go() { try { p.image(t, l, fin); } catch (e) { fin(null); } }
        if (prete) go(); else file.push(go);
      },
      detruit: function () { mort = true; p.detruit(); }
    };
  }
  function images(boite, srcs, o) {   // les mêmes gestes avec une planche (la première qui arrive) : un jour par image, six par rangée, chacune fond sur la suivante
    var im = new Image(), cv = document.createElement('canvas'), x = cv.getContext('2d'), t = o.jour, w = 0, a = null, id = 0, mort = false;
    cv.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;opacity:0;transition:opacity .45s'; boite.appendChild(cv);
    function peins(c, j, l) {
      var k = Math.floor(j + 0.001), u = j - k, h = w * 1.25;
      function un(i) { c.drawImage(im, i % 6 * w, Math.floor(i / 6) * h, w, h, 0, 0, l, l * 1.25); }
      un(k); if (u > 0.004 && k < o.n) { c.globalAlpha = u; un(k + 1); c.globalAlpha = 1; }
    }
    function montre() { if (w && !mort) { peins(x, t, w); if (o.suit) o.suit(t); } }
    function tour(ms) {
      id = 0; if (mort || !a) return;
      if (a.d === null) a.d = ms;
      var u = borne((ms - a.d) / a.ms, 0, 1), f; t = a.de + (a.a - a.de) * (0.5 - 0.5 * Math.cos(Math.PI * u));
      if (u >= 1) { t = a.a; f = a.fin; a = null; }
      montre(); if (a) relance(); if (f) f();
    }
    function relance() { if (!id && w && a) id = window.requestAnimationFrame(tour); }
    function pars(j, ms, fin) {
      if (calme()) { t = j; a = null; montre(); if (fin) fin(); return; }
      a = { de: t, a: j, ms: ms, d: null, fin: fin }; relance();
    }
    im.onload = function () {
      if (mort) return;
      w = Math.round(im.naturalWidth / 6); cv.width = w; cv.height = w * 1.25; montre(); cv.style.opacity = 1; relance(); if (o.pret) o.pret();
    };
    im.onerror = function () { if (srcs.length && !mort) im.src = srcs.shift(); };   // hors ligne dans l'app : les vignettes y sont, pas les grandes
    im.src = srcs.shift();
    return {
      jour: function () { return a ? a.a : t; },
      va: function (j) { pars(j, j < t ? 1000 : 2600); },
      rejoue: function (j, p) { t = 0; pars(j, p.ms || borne(2600 + 400 * j, 2800, 13500), p.fin); },
      fige: function (j) { a = null; t = j; montre(); },
      image: function (j, l, fin) { var c = document.createElement('canvas'), y = c.getContext('2d'); c.width = l; c.height = l * 1.25; y.imageSmoothingQuality = 'high'; peins(y, j, l); fin(c); },
      detruit: function () { mort = true; if (id) window.cancelAnimationFrame(id); if (cv.parentNode) cv.parentNode.removeChild(cv); }
    };
  }

  // ───────────── dans la page ─────────────
  var root = document.querySelector('.df[data-v],.dj[data-v]'), fig = root && root.querySelector('.df-scene'), P = null;
  window.MDO_SCENES = { pour: pour, temps: temps, phrase: phrase, etape: etape, plante: function () { return P; } };
  if (!fig) return;
  var cadre = fig.querySelector('.df-sc-cadre'), tk = fig.querySelector('.df-sc-k'), tr = fig.querySelector('.df-sc-tr'), tn = fig.querySelector('.df-sc-n'), tp = fig.querySelector('.df-sc-p'), rv = fig.querySelector('.df-sc-rv');
  var N0 = +fig.getAttribute('data-n') || 0, nom = '', id = null, d = {}, ici = 0, neuf = false, film = 0, films = 0, accueil = false, tours = 0, petit = null, petitT = 0, petitVu = -1;
  // N0 : la durée propre à la page ; nom : la scène montrée ; d : dernier « df:maj » ; ici : le jour de la plante à l'écran ; neuf : elle
  // n'a pas encore poussé depuis l'arrivée ; film : numéro du film en cours (0 : aucun) ; accueil : avant le départ ; petitVu : le jour
  // déjà montré dans le petit cadre

  function met(el, x) { if (el.textContent !== x) el.textContent = x; }
  function traits(k, n) {   // un trait par jour, doré quand il est fait
    if (tr.children.length !== n) { tr.innerHTML = new Array(n + 1).join('<i></i>'); }
    tr.classList.toggle('dru', n > 21);
    for (var i = 0; i < n; i++) tr.children[i].className = i < k ? 'on' : '';
  }
  function jours(k, n) { met(tk, M.t('sc_jour', { k: k, n: n })); traits(k, n); }
  function ecris() { met(tk, compte(d.faits, d.jours)); traits(d.faits, d.jours); met(tn, mot('e', nom, d.faits, d.jours)); met(tp, mot('p', nom, d.faits, d.jours)); }
  function dis() {   // les mots changent avec la plante, en fondu ; la barre avance tout de suite
    if (calme() || tp.textContent === mot('p', nom, d.faits, d.jours)) { ecris(); return; }
    traits(d.faits, d.jours); met(tk, compte(d.faits, d.jours)); fig.classList.add('df-sc-change');
    setTimeout(function () { if (nom && !film && !accueil) ecris(); fig.classList.remove('df-sc-change'); }, 360);
  }
  function visible() {
    if (document.visibilityState === 'hidden') return false;
    var r = cadre.getBoundingClientRect(), h = window.innerHeight || 800;
    return r.height > 0 && Math.min(r.bottom, h) - Math.max(r.top, 0) > Math.min(r.height * 0.45, h * 0.6);   // 0,6 : téléphone couché
  }
  function partie() { var r = cadre.getBoundingClientRect(); return document.visibilityState === 'hidden' || r.bottom <= 0 || r.top >= (window.innerHeight || 800); }
  function suis() {   // amène la plante au jour du défi, quand on la regarde
    if (!nom || accueil) return;
    var t = temps(nom, d.faits, d.jours), vu = visible();
    if (film) { if (!partie()) return; film = 0; P.fige(ici); ecris(); }   // parti pendant le film : il s'arrête
    if (t > ici && !vu && !calme()) { if (!neuf && document.visibilityState !== 'hidden') cadrePetit(t); return; }
    neuf = false; petitVu = -1; range();
    if (t === ici) { ecris(); return; }
    ici = t; dis();
    if (vu) P.va(t); else P.fige(t);
  }
  function monte(j) {   // une plante neuve dans le grand cadre ; le décor de la page reste dessous tant qu'elle n'est pas prête
    var vieux = Array.prototype.slice.call(cadre.children);
    if (P) { P.detruit(); P = null; }
    P = plante(cadre, nom, {
      jour: j, suit: suit, rate: function () { film = 0; if (accueil) joue(); else ecris(); },
      pret: function () { setTimeout(function () { vieux.splice(0).forEach(function (e) { if (e.parentNode === cadre && e.tagName !== 'IMG') cadre.removeChild(e); }); }, 600); }
    });
  }
  function pose() {   // un défi s'ouvre : sa plante, à la veille du dernier jour fait ; elle poussera sous les yeux
    neuf = true; ici = temps(nom, calme() ? d.faits : Math.max(0, d.faits - 1), d.jours); ecris(); monte(ici);
  }

  // avant le départ : le défi entier, jour après jour, en boucle
  function joue() {
    if (!accueil || !P) return;
    var moi = film = ++films, p = P, n = N0;
    function suite() { if (accueil && film === moi && P === p) { if (tours < FOIS) joue(); else film = 0; } }
    if (calme()) { p.fige(D[nom].n); jours(n, n); film = 0; return; }
    tours++; jours(0, n);
    p.rejoue(D[nom].n, function () { if (film === moi) { jours(n, n); setTimeout(suite, PAUSE); } }, borne(7000 + 260 * n, 9000, 14500));
  }
  function arrive() {   // pas de défi à l'écran : le film d'accueil
    var k = pour(N0); if (!k) { fig.hidden = true; return; }
    if (accueil && nom === k) { if (!film && tours < FOIS) joue(); return; }
    accueil = true; film = 0; tours = 0; id = null; d = {}; range(); rv.hidden = true; fig.hidden = false;
    fig.classList.add('df-sc-film'); met(tn, D[k].annonce); met(tp, ''); jours(0, N0);
    if (nom !== k || !P) { decor(k); nom = k; monte(0); }
    joue();
  }
  function decor(k) {   // le décor de la page, si la scène change (ancien défi d'une autre durée)
    var im = cadre.querySelector('img'); if (!im) return;
    if (im.getAttribute('src') !== D[k].decor) im.src = D[k].decor;
    im.alt = im.title = D[k].alt;
  }

  // petit cadre en bas de l'écran : la même pousse, là où se trouve la personne
  function range() {
    clearTimeout(petitT); if (!petit) return;
    document.documentElement.classList.remove('df-mini-la');
    var p = petit; petit = null; p.classList.remove('on');
    setTimeout(function () { p.dfP.detruit(); if (p.parentNode) p.parentNode.removeChild(p); }, 450);
  }
  function cadrePetit(t) {
    var p = petit, n = nom;
    if (t === petitVu) return;   // déjà montré : il ne revient pas pendant qu'on remonte vers la scène
    petitVu = t;
    if (!p) {
      p = petit = document.createElement('button'); p.type = 'button'; p.className = 'df-sc-mini';
      p.innerHTML = '<span class="df-sc-cadre"></span><span><em></em><b></b><small></small><u></u></span>';
      p.querySelector('u').textContent = D[n].voir;
      p.addEventListener('click', function () { range(); fig.scrollIntoView({ behavior: calme() ? 'auto' : 'smooth', block: 'start' }); });
      document.body.appendChild(p); document.documentElement.classList.add('df-mini-la');   // un message de la page monte au-dessus
      p.dfP = plante(p.querySelector('.df-sc-cadre'), n, { jour: ici, petite: true, pret: function () {
        if (petit !== p) return;
        void p.offsetWidth; p.classList.add('on');
        setTimeout(function () { if (petit === p) p.dfP.va(p.dfT); }, 500);
        clearTimeout(petitT); petitT = setTimeout(range, MINI);
      } });
      petitT = setTimeout(range, 2 * MINI);   // rien n'arrive : on ne l'attend pas sans fin
    } else { p.dfP.va(t); clearTimeout(petitT); petitT = setTimeout(range, MINI); }   // un autre jour coché pendant qu'il est là
    p.dfT = t; p.querySelector('em').textContent = compte(d.faits, d.jours); p.querySelector('b').textContent = mot('e', n, d.faits, d.jours); p.querySelector('small').textContent = mot('p', n, d.faits, d.jours);
  }

  // le film du dernier jour : de la graine à aujourd'hui, en quelques secondes
  function suit(t) {   // le compteur et la barre avancent avec la plante
    if (!film) return;
    var n = accueil ? N0 : d.jours, k = Math.floor(t / D[nom].n * n + 0.02);
    if (tk.dfK !== k) { tk.dfK = k; jours(k, n); }
  }
  function rejoue() {
    if (!P || accueil) return;
    var p = P, t = temps(nom, d.faits, d.jours), k = 0, moi = film = ++films;
    range(); tk.dfK = -1; tn.textContent = tp.textContent = '\u00a0'; M.mesure('revoir', { jours: d.jours });
    if (!visible()) fig.scrollIntoView({ behavior: calme() ? 'auto' : 'smooth', block: 'start' });
    function fin() { if (film === moi && P === p) { film = 0; ici = t; neuf = false; dis(); suis(); } }
    function pas() {   // sans animation : un jour après l'autre
      if (film !== moi || P !== p) return;
      p.fige(Math.min(k, t)); if (k++ < t) setTimeout(pas, k === 1 ? 900 : 420); else setTimeout(fin, 900);
    }
    if (calme()) pas(); else p.rejoue(t, fin);
  }
  rv.addEventListener('click', rejoue);

  // la carte à télécharger : la plante du jour, entière, sur sa feuille de papier ; coins arrondis, fin filet doré
  function encadre(im, w, h) {
    var cv = document.createElement('canvas'), x = cv.getContext('2d'), e = Math.max(2, Math.round(w / 270)), r = w / 22;
    function feuille(m) { x.beginPath(); x.moveTo(m + r, m); x.arcTo(w - m, m, w - m, h - m, r); x.arcTo(w - m, h - m, m, h - m, r); x.arcTo(m, h - m, m, m, r); x.arcTo(m, m, w - m, m, r); x.closePath(); }
    cv.width = w; cv.height = h;
    x.save(); feuille(0); x.clip(); x.fillStyle = '#FBFAF6'; x.fillRect(0, 0, w, h); x.drawImage(im, 0, 0, w, h); x.restore();
    feuille(e / 2); x.lineWidth = e; x.strokeStyle = '#E3C486'; x.stroke();
    return cv;
  }
  S.decor = function (o, rendre) {
    if (!P || pour(o.jours) !== nom) { rendre(null); return; }
    P.image(temps(nom, o.faits, o.jours), o.largeur, function (c) { rendre(c && encadre(c, o.largeur, o.hauteur)); });
  };

  function seul() {   // dans l'app, pas de menu du site : la scène peut monter plus haut
    var m = document.querySelector('body>header'); root.classList.toggle('df-seul', !(m && m.getClientRects().length));
  }
  window.addEventListener('load', seul);

  root.addEventListener('df:maj', function (ev) {
    var x = ev.detail || {}, k = pour(x.jours); seul();
    if (!k) { arrive(); return; }   // rien de commencé
    var autre = x.id !== id || k !== nom || accueil, meme = accueil && k === nom && P && !x.faits;
    if (x.faits !== d.faits) neuf = false;
    d = x; id = x.id; accueil = false; fig.hidden = false; fig.classList.remove('df-sc-film');
    if (autre) { range(); film = 0; }
    if (k !== nom) { nom = k; decor(k); if (P) P.detruit(); P = null; }
    rv.textContent = D[nom].revoir;
    rv.hidden = !((x.faits >= x.jours || x.jour >= x.jours) && temps(nom, x.faits, x.jours) > 1);
    if (meme) { ici = 0; neuf = false; ecris(); P.va(0); return; }   // le défi commence : la plante redevient graine, sous les yeux
    if (autre) pose();
    suis();
  });
  if (window.IntersectionObserver) new IntersectionObserver(function () { if (accueil) { if (!film && visible()) { tours = Math.min(tours, FOIS - 1); arrive(); } } else suis(); }, { threshold: [0, 0.1, 0.2, 0.3, 0.4, 0.46, 0.6] }).observe(cadre);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') setTimeout(suis, 400); });
})();
