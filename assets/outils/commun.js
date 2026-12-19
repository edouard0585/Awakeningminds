/* MeditaDream · outils en ligne : fonctions communes (08-12-2026). Aucune dépendance, aucun cookie.
   Chargé avant le script de chaque outil (attribut defer, même ordre). Expose window.MDO :
     MDO.D            réglages de la page (balise <script type="application/json" id="ot-donnees">)
     MDO.lang         langue de la page
     MDO.ac()         contexte Web Audio (créé au premier geste), MDO.debloque() à appeler dans un clic
     MDO.son(url, {gain, quand})        joue un fichier court (gong, voix) → Promise
     MDO.gong(nom, gain)                /assets/outils/gongs/<nom>.mp3
     MDO.voix(nom, gain)                /assets/outils/voix/<langue>/<nom>.mp3 (consignes de souffle)
     MDO.boucle(url, volume)            ambiance en boucle, fondu enchaîné sans coupure → {volume(v), stop(fondu)}
     MDO.eveil(oui)                     garde l'écran allumé pendant l'exercice (si le navigateur le permet)
     MDO.garde(cle, valeur) / MDO.lit(cle, defaut)   préférences dans ce navigateur seulement (clé « mdo_… »)
     MDO.partage({titre, texte, url})   réseaux sociaux (assets/partage.js), sinon partage natif ou copie du lien → Promise
     MDO.copie(texte)                   copie dans le presse-papiers → Promise
     MDO.bulle(texte)                   petit message en bas de l'écran
     MDO.mesure(etape, params)          événement Analytics « outil » (seulement si la mesure est acceptée)
     MDO.horloge(s)                     « 4:05 » ou « 1:02:03 »
     MDO.t(cle, {n: 3})                 libellé commun de la page, avec ses variables
     MDO.melange(tableau, graine)       ordre pseudo-aléatoire reproductible
     MDO.surReprise(fn, ctxFn)          au retour (onglet rendu, signal de l'app, son qui repart) : fn({retard, tard, marche,
                                        cause, tol}) ; l'outil y recale ses sons sur l'horloge réelle (12-12, voir plus bas)
     MDO.suit(ctx)                      un contexte audio propre à l'outil, suivi comme celui de MDO.ac (respiration.js)
     Signal de l'app à la reprise : window.dispatchEvent(new Event('mdo-reprise')).
     MDO.app                            vrai dans l'app MeditaDream (window.__mdApp, relu jusqu'à 1 s après load) : le texte
                                        y dit « l’app », pas « ce navigateur »
     « Arrêter mes rappels »            dans l'app seulement, sous le bouton de rappel des outils (12-12, voir plus bas)
     Pont v2 avec l'app (12-12, travail/contrat-pont-v2/CONTRAT.md) :
     MDO.seancesApp()                   copie des séances terminées dans l'app, {id, t, c, min, d}, la plus récente
                                        d'abord ; [] sur le site ou dans une app sans pont v2
     MDO.surSeancesApp(fn)              fn(liste) à chaque « mdo-seances » ; au chargement, la page lit MDO.seancesApp()
     MDO.seanceOuverte(id)              true ou false selon __mdApp.ouvertes, null si l'app ne le dit pas
     MDO.autresApp()                    les séances que l'app seule connaît, par catégorie (__mdApp.autres) ; [] sur le site
     MDO.jourLocal(iso)                 'AAAA-MM-JJ' à l'heure du téléphone (sans argument : aujourd'hui ; illisible : '')
     MDO.blocs(racine)                  dessine les blocs « Méditations sur ce thème » de racine (18-12, voir plus bas) ;
                                        dans l'app, ceux de la page et ceux que les outils ajoutent se dessinent seuls
*/
(function () {
  'use strict';
  var D = {};
  try { D = JSON.parse(document.getElementById('ot-donnees').textContent) || {}; } catch (e) { D = {}; }
  var lang = (document.documentElement.getAttribute('lang') || 'fr').slice(0, 2);
  var T = D.t || {};

  // ───────────── audio ─────────────
  var ctx = null, sortie = null, memo = {};
  function ac() {
    if (!ctx) {
      var C = window.AudioContext || window.webkitAudioContext;
      if (!C) return null;
      try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) {}   // iPhone : le son passe même en mode silencieux
      ctx = new C();
      sortie = ctx.createGain(); sortie.connect(ctx.destination);
      suit(ctx);
    }
    if (ctx.state === 'suspended') { try { ctx.resume(); } catch (e) {} }
    releve(ctx);
    return ctx;
  }
  var geste = -1e9;   // 12-12 (B3) : heure du dernier geste qui ouvre le son
  function debloque() {   // à appeler dans un geste (clic) : iOS n'ouvre le son qu'ainsi
    var c = ac(); if (!c) return;
    geste = performance.now();
    try { var b = c.createBuffer(1, 1, 22050), s = c.createBufferSource(); s.buffer = b; s.connect(c.destination); s.start(0); } catch (e) {}
    // le nom de l'outil, sauf si l'outil dit mieux (sons.js) ; dans l'app, celui qu'elle affiche en haut de l'écran
    if (!carteT) carte({ titre: window.__mdApp && window.__mdApp.nom || document.title.split(/ ?: | \| | · /)[0] });
  }
  // 19-12 (essai iPhone) : écran verrouillé, casque, montre. Le téléphone n'affichait que « meditadream.com », sans image ni bouton.
  // MDO.carte({titre, image, joue, lire, pause}) : ce qui joue, son image, et les boutons lecture et pause de l'outil.
  var MS = navigator.mediaSession, carteT = '', carteB = false;
  function carte(o) {
    if (!MS) return;
    try {
      if (o.titre && o.titre !== carteT && window.MediaMetadata) {
        carteT = o.titre;
        MS.metadata = new window.MediaMetadata({ title: o.titre, artist: 'MeditaDream', artwork: o.image ? [{ src: o.image }]
          : [{ src: '/assets/brand/icon-192.png', sizes: '192x192', type: 'image/png' }, { src: '/assets/brand/icon-512.png', sizes: '512x512', type: 'image/png' }] });
      }
      if (o.lire && !carteB) {
        carteB = true;
        [['play', o.lire], ['pause', o.pause], ['stop', o.pause]].forEach(function (x) { try { MS.setActionHandler(x[0], x[1]); } catch (e) {} });
      }
      if (o.joue != null) MS.playbackState = o.joue ? 'playing' : 'paused';
    } catch (e) {}
  }
  function tampon(url) {
    var c = ac(); if (!c) return Promise.reject(new Error('audio'));
    if (!memo[url]) {
      memo[url] = fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })
        .then(function (a) { return new Promise(function (ok, ko) { c.decodeAudioData(a, ok, ko); }); });
      memo[url].catch(function () { delete memo[url]; });
    }
    return memo[url];
  }
  function son(url, o) {
    o = o || {};
    var c = ac(); if (!c) return Promise.resolve(null);
    // 12-12 (revue B3) : un son « tout de suite » demandé quand l'horloge audio est arrêtée (app en pause, téléphone
    // verrouillé), hors d'un geste, partirait au retour, en retard : par exemple le bol de fin d'un exercice fini pendant
    // l'absence. Il est abandonné. Juste après un geste, ou avant le tout premier départ du son, il joue.
    if (!o.quand && c.state !== 'running' && c.currentTime > 0 && performance.now() - geste > 1500) return Promise.resolve(null);
    return tampon(url).then(function (b) {
      var s = c.createBufferSource(), g = c.createGain(), q = Math.max(o.quand || 0, c.currentTime);
      s.buffer = b; g.gain.value = o.gain == null ? 1 : o.gain;
      s.connect(g); g.connect(o.vers || sortie);
      s.start(o.quand || 0);
      return { source: s, gain: g, duree: b.duration, quand: q };   // quand : heure audio où il part (12-12)
    }).catch(function () { return null; });
  }
  var base = '/assets/outils/';
  function gong(nom, gain) { return son(base + 'gongs/' + (nom || 'gong') + '.mp3', { gain: gain == null ? 0.9 : gain }); }
  function voix(nom, gain) { return son(base + 'voix/' + lang + '/' + nom + '.mp3', { gain: gain == null ? 1 : gain }); }
  function prepare(urls) { if (ac()) urls.forEach(function (u) { tampon(u).catch(function () {}); }); }

  // ───────────── retour après une pause (12-12, revue B3) ─────────────
  // L'app met l'outil en pause (un écran par-dessus), ou l'onglet est caché : l'horloge audio peut s'arrêter, celle de la
  // page continue. Au retour, les sons déjà programmés partiraient en retard, ou tous ensemble. L'écart entre l'horloge de la
  // page et celle du son grandit du temps où le son est resté arrêté : c'est le retard. Deux horloges de la page, le plus
  // grand des deux écarts : performance.now (elle s'arrête quand l'appareil dort) et Date.now (elle continue).
  // Trois déclencheurs : l'onglet rendu (visibilitychange), le signal de l'app (événement « mdo-reprise » sur window) et le
  // son qui repart (statechange). Le dernier suffit sans le signal : l'app suspend l'horloge audio, puis la relance.
  // MDO.surReprise(fn, ctxFn) : fn({retard, tard, marche, cause, tol}) à chaque retour.
  //   retard : secondes perdues par l'horloge audio depuis l'appel précédent. tard : retard > tol (0,35 s).
  //   marche : l'horloge audio tourne. Sinon, un nouvel appel suivra quand elle repartira.
  //   cause : 'visible', 'app' ou 'son'. ctxFn : le contexte audio propre à l'outil, sinon celui de MDO.ac.
  // L'outil retire alors ses sons programmés et reprogramme ses repères à venir sur l'horloge réelle.
  var TOL = 0.35, reprises = [], suivis = [];
  function ecart(c) { var t = c.currentTime; return { m: performance.now() / 1000 - t, w: Date.now() / 1000 - t }; }
  function releve(c) {   // premier repère, pris dès que l'horloge audio tourne
    if (c && !c.__mdoBase && c.state === 'running' && c.currentTime > 0) c.__mdoBase = ecart(c);
  }
  function suit(c) {
    if (!c || c.__mdoSuivi) return c;
    c.__mdoSuivi = true; suivis.push(c); releve(c);
    try {
      c.addEventListener('statechange', function () {
        if (c.state === 'running') reprise('son');
        else if (!c.__mdoBase && c.currentTime > 0) c.__mdoBase = ecart(c);   // le son s'arrête avant le premier repère
      });
    } catch (e) {}
    return c;
  }
  function reprise(cause) {
    var vus = [], infos = [];
    function info(c) {
      var i = vus.indexOf(c);
      if (i < 0) {
        releve(c);
        var b = c.__mdoBase, e = ecart(c), r = b ? Math.max(e.m - b.m, e.w - b.w) : 0;
        vus.push(c); infos.push({ retard: r, tard: r > TOL, marche: c.state === 'running', cause: cause, tol: TOL });
        i = vus.length - 1;
      }
      return infos[i];
    }
    reprises.forEach(function (x) {
      var c = x.ctx ? x.ctx() : ctx;
      if (c && c.state !== 'closed') { try { x.fn(info(c)); } catch (e) {} }
    });
    vus.forEach(function (c) { if (c.state === 'running' && c.currentTime > 0) c.__mdoBase = ecart(c); });   // nouveau repère
  }
  function surReprise(fn, ctxFn) { if (typeof fn === 'function') reprises.push({ fn: fn, ctx: ctxFn || null }); }
  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible') reprise('visible');
    else suivis.forEach(function (c) {   // la page se cache : nouveau repère si le son tourne (l'écart d'avant ne compte plus)
      if (c.state === 'running' && c.currentTime > 0) c.__mdoBase = ecart(c);
    });
  });
  window.addEventListener('mdo-reprise', function () { reprise('app'); });

  // Courbes de fondu à puissance constante (aucun creux au milieu du fondu enchaîné)
  function courbe(monte) {
    var n = 64, a = new Float32Array(n);
    for (var i = 0; i < n; i++) { var x = i / (n - 1); a[i] = monte ? Math.sin(x * Math.PI / 2) : Math.cos(x * Math.PI / 2); }
    return a;
  }
  var MONTE = courbe(true), DESCEND = courbe(false);

  // Ambiance en boucle : chaque passage commence X s avant la fin du précédent, en fondu enchaîné.
  // (les boucles sont déjà cousues à la fabrication ; ce fondu efface en plus le silence qu'ajoute le format MP3)
  // 11-12 : une boucle décodée pèse ~23 Mo ; elle quitte la mémoire quand plus aucune boucle ne la joue (13 sons essayés
  // l'un après l'autre ne s'accumulent plus sur un téléphone). Les gongs et voix, courts, restent gardés.
  // 12-12 : les passages sont programmés au moins AVANCE s à l'avance (2 à 4 passages). Une minuterie freinée (onglet caché,
  // écran éteint, retour d'une autre app, temps virtuel d'un tournage) ne fait plus de trou. Un passage qui arrive quand même
  // en retard repart de maintenant, en fondu, au lieu d'une date passée : les deux courbes ne se chevauchent plus, et une
  // courbe refusée par le navigateur laisse ce passage à plein volume au lieu d'arrêter la boucle.
  var usage = {}, AVANCE = 150;
  function libere(url) { usage[url] = (usage[url] || 1) - 1; if (usage[url] <= 0) { delete usage[url]; delete memo[url]; } }
  function boucle(url, volume) {
    var c = ac();
    var faux = { volume: function () {}, stop: function () {}, pret: Promise.resolve(false) };
    if (!c) return faux;
    usage[url] = (usage[url] || 0) + 1;
    var out = c.createGain(), actif = true, minuterie = null, sources = [], X = 3;
    out.gain.value = 0; out.connect(sortie);
    out.gain.setTargetAtTime(volume == null ? 0.7 : volume, c.currentTime, 0.5);
    var pret = tampon(url).then(function (b) {
      var d = b.duration, premier = true, prochain = 0;
      if (!actif || !(d > 1)) return false;   // arrêtée entre-temps, ou fichier vide
      X = Math.min(X, d / 4);   // une boucle très courte garde ses deux fondus séparés
      function lance(t) {   // programme un passage à t (ou maintenant s'il est en retard) → début du passage suivant
        var mtn = c.currentTime;
        if (!(t >= mtn + 0.02)) t = mtn + 0.05;
        var s = c.createBufferSource(), g = c.createGain();
        s.buffer = b; s.connect(g); g.connect(out);
        try {
          if (premier) g.gain.setValueAtTime(1, t);
          else g.gain.setValueCurveAtTime(MONTE, t, X);
          g.gain.setValueCurveAtTime(DESCEND, t + d - X, X);
        } catch (e) { try { g.gain.cancelScheduledValues(0); g.gain.value = 1; } catch (e2) {} }
        premier = false;
        s.start(t); s.stop(t + d + 0.05);
        sources.push(s);
        s.onended = function () { var i = sources.indexOf(s); if (i >= 0) sources.splice(i, 1); try { g.disconnect(); } catch (e) {} };
        return t + d - X;
      }
      function suite() {   // complète la file, puis se réveille quand il ne reste que AVANCE s programmées
        if (!actif) return;
        for (var n = 0; n < 12 && prochain < c.currentTime + AVANCE + d - X; n++) prochain = lance(prochain);
        minuterie = setTimeout(suite, Math.max(1, prochain - AVANCE - c.currentTime) * 1000);
      }
      suite();
      return true;
    }).catch(function () { return false; });
    return {
      pret: pret,
      volume: function (v) { if (actif) out.gain.setTargetAtTime(v, c.currentTime, 0.12); },
      stop: function (fondu) {
        if (!actif) return; actif = false; clearTimeout(minuterie);
        var f = fondu == null ? 1.2 : fondu;
        function fin() { sources.forEach(function (s) { try { s.stop(); } catch (e) {} }); sources = []; try { out.disconnect(); } catch (e) {} libere(url); }
        if (c.state !== 'running') { fin(); return; }   // 12-12 (B3) : horloge audio arrêtée (app en pause) : rien ne repartira au retour
        out.gain.cancelScheduledValues(c.currentTime);
        out.gain.setTargetAtTime(0, c.currentTime, Math.max(0.02, f / 4));
        setTimeout(fin, f * 1000 + 300);
      }
    };
  }

  // ───────────── écran allumé ─────────────
  var verrou = null, veut = false, demande = false;   // demande : réponse attendue (18-12 : jamais deux verrous à la fois)
  function eveil(oui) {
    veut = !!oui;
    if (veut) {
      if ('wakeLock' in navigator && !verrou && !demande) {
        demande = true;
        navigator.wakeLock.request('screen').then(function (l) {
          demande = false;
          if (!veut) { try { l.release(); } catch (e) {} return; }   // arrêté entre-temps : l'écran peut s'éteindre
          verrou = l; l.addEventListener('release', function () { if (verrou === l) verrou = null; });
        }).catch(function () { demande = false; });
      }
    } else if (verrou) { try { verrou.release(); } catch (e) {} verrou = null; }
  }
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible' && veut) eveil(true); });

  // ───────────── préférences locales ─────────────
  function garde(k, v) { try { localStorage.setItem('mdo_' + k, JSON.stringify(v)); return true; } catch (e) { return false; } }   // faux : mémoire refusée ou pleine
  function lit(k, d) { try { var v = localStorage.getItem('mdo_' + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } }

  // ───────────── message, copie, partage ─────────────
  var bulleEl = null, bulleT = null;
  // 12-12 : une page sans style .ot-bulle (l'exercice de respiration guidé) montrait la bulle en texte brut, en bas de la
  // page, sans jamais l'effacer ; l'app y affiche pourtant ses messages par MDO.bulle. Si rien ne place la bulle, ce style
  // par défaut est posé une fois : les deux règles des pages d'outils (_tools/outils.py), à l'identique. Largeur : celle du
  // texte, 90 % de l'écran au plus (avant, left:50 % la bornait à la moitié droite : 180 px, 4 lignes sur téléphone).
  var BULLE_CSS = '.ot-bulle{position:fixed;left:50%;bottom:22px;z-index:200;transform:translate(-50%,16px);opacity:0;pointer-events:none;'
    + 'box-sizing:border-box;width:max-content;max-width:90vw;padding:12px 18px;border-radius:14px;border:1px solid rgba(212,175,106,.5);background:#1d1b33;'
    + 'color:#fff7e8;font:500 14.5px/1.4 \'Avenir Next\',\'Segoe UI\',system-ui,sans-serif;box-shadow:0 20px 40px -18px #000;'
    + 'transition:opacity .25s,transform .25s}.ot-bulle.on{opacity:1;transform:translate(-50%,0)}';
  function bulle(txt) {
    if (!bulleEl) {
      bulleEl = document.createElement('div'); bulleEl.className = 'ot-bulle';
      bulleEl.setAttribute('role', 'status'); bulleEl.setAttribute('aria-live', 'polite');
      document.body.appendChild(bulleEl);
      try {
        if (getComputedStyle(bulleEl).position !== 'fixed') {
          var st = document.createElement('style'); st.id = 'ot-bulle-css'; st.textContent = BULLE_CSS;
          (document.head || document.documentElement).appendChild(st);
        }
        void bulleEl.offsetWidth;   // style lu avant « on » : la bulle arrive en fondu dès la première fois
      } catch (e) {}
    }
    bulleEl.textContent = txt; bulleEl.classList.add('on');
    clearTimeout(bulleT); bulleT = setTimeout(function () { bulleEl.classList.remove('on'); }, 2600);
  }
  function copie(txt) {
    function secours() {
      var ta = document.createElement('textarea');
      ta.value = txt; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;top:-1000px;left:0;opacity:0';
      document.body.appendChild(ta); ta.select();
      var ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta); return ok;
    }
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(txt).then(function () { return true; }, function () { return secours(); });
    return Promise.resolve(secours());
  }
  function partage(o) {
    o = o || {};
    var url = o.url || (location.origin + location.pathname);
    if (window.MDPartage) {   // 11-12 : réseaux sociaux (feuille de partage sur ordinateur, partage du système sur téléphone)
      var tact = !!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches);
      mesure('partage', { via: navigator.share && tact ? 'natif' : 'feuille' });
      return window.MDPartage.partage({ titre: o.titre || document.title, texte: o.texte || '', url: url });
    }
    mesure('partage', { via: navigator.share ? 'natif' : 'copie' });
    if (navigator.share) {
      return navigator.share({ title: o.titre || document.title, text: o.texte || '', url: url }).catch(function () {});
    }
    return copie((o.texte ? o.texte + '\n' : '') + url).then(function (ok) { bulle(ok ? (T.copie || 'Lien copié') : url); });
  }

  // ───────────── mesure d'audience (rien sans accord du visiteur : gtag n'existe qu'après « Accepter ») ─────────────
  function mesure(etape, p) {
    try {
      var x = { outil: D.cle || '', etape: etape };
      if (p) for (var k in p) if (Object.prototype.hasOwnProperty.call(p, k)) x[k] = p[k];
      if (window.gtag) window.gtag('event', 'outil', x);
    } catch (e) {}
  }

  // ───────────── petits outils ─────────────
  function horloge(s) {
    s = Math.max(0, Math.round(s));
    var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return (h ? h + ':' + (m < 10 ? '0' : '') : '') + m + ':' + (x < 10 ? '0' : '') + x;
  }
  function t(cle, v) {
    var s = T[cle] == null ? cle : String(T[cle]);
    if (v) for (var k in v) if (Object.prototype.hasOwnProperty.call(v, k)) s = s.split('{' + k + '}').join(v[k]);
    return appVoit() ? appTexte(s) : s;
  }
  function melange(a, graine) {   // Fisher-Yates avec un générateur à graine (mulberry32)
    var g = graine >>> 0, r = a.slice();
    function rnd() { g |= 0; g = g + 0x6D2B79F5 | 0; var x = Math.imul(g ^ g >>> 15, 1 | g); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }
    for (var i = r.length - 1; i > 0; i--) { var j = Math.floor(rnd() * (i + 1)), y = r[i]; r[i] = r[j]; r[j] = y; }
    return r;
  }
  var reduit = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ───────────── dans l'app (12-12-2026) ─────────────
  // L'app MeditaDream pose window.__mdApp : avant la page sur iOS, parfois après les scripts sur Android (evaluateJavascript).
  // Il est donc relu ici, à DOMContentLoaded, à load et 1 s après load (appVoit). Le texte affiché n'y parle plus du navigateur :
  // « dans ce navigateur » → « dans l’app », "in this browser" → "in the app", « en este navegador » → « en la app »,
  // avec leurs variantes (ton / your / tu, par / by / por). Ni fichier ni agenda non plus (12-12) : « Ouvre le fichier pour
  // l’ajouter à ton agenda. » s'efface, « Télécharger les rappels » devient « Programmer les rappels », « Télécharger ma
  // carte » « Enregistrer ma carte » (l'app pose les rappels et range les images). Textes de la page, modèles <template>, libellés MDO.t,
  // puis tout ce que les outils ajoutent ensuite (MutationObserver). Scripts, styles et champs de saisie : jamais.
  // Sur le site (pas de window.__mdApp), rien ne change.
  var APP = false, RA = [], appParti = false;
  var REGLES = {
    fr: [[/\bdans le navigateur de ton téléphone ou de ton ordinateur\b/g, 'dans l’app'],   // exercice de respiration guidé
      [/\b([Dd])ans (?:ce|ton) navigateur\b/g, '$1ans l’app'], [/\bsur (?:ce|ton) navigateur\b/g, 'dans l’app'],
      [/\bpar ton navigateur\b/g, 'par l’app'], [/\bdans le navigateur de\b/g, 'dans l’app de'],
      [/\bCe navigateur\b/g, 'L’app'], [/\bce navigateur\b/g, 'l’app'],
      // 12-12 : dans l'app, ni fichier ni agenda. L'app pose elle-même les rappels du fichier .ics et range les images :
      // les phrases qui disent d'ouvrir le fichier s'effacent, les boutons « Télécharger » et « agenda » changent de nom
      [/\s*Ouvre le fichier pour (?:l’|l'|les )ajouter à ton agenda\./g, ''],
      [/\s*:\s*ouvre le fichier pour les ajouter à ton agenda\./g, '.'],   // « Rappels prêts. » (défis)
      [/Choisis l’heure, puis ouvre le fichier téléchargé\.\s+Ton agenda ajoute un rappel pour/g, 'Choisis l’heure. L’app t’envoie un rappel pour'],
      [/\bTélécharger les rappels\b/g, 'Programmer les rappels'], [/\bAjouter à mon agenda\b/g, 'Programmer les rappels'],
      [/\bUn rappel par jour dans ton agenda\b/g, 'Un rappel par jour sur ton téléphone'],
      [/\bSept rendez[-‑]vous dans ton agenda, avec un rappel doux à l’heure choisie\./g, 'Sept rappels doux sur ton téléphone, à l’heure choisie.'],
      [/\bTélécharger ma carte\b/g, 'Enregistrer ma carte'], [/\bCarte téléchargée\b/g, 'Carte prête'],
      [/\s*:\s*regarde dans tes téléchargements\./g, '.'],   // « Image créée. » (mandala)
      [/\bavec ton doigt ou ta souris\b/g, 'avec ton doigt'],   // 19-12 : pas de souris sur un téléphone
      // 19-12 (essai complet) : les phrases écrites pour un visiteur du site, qui n'a pas encore l'app
      [/\bl’Oracle de l’app MeditaDream\b/g, 'l’Oracle'], [/\s*Elles t’attendent dans l’app MeditaDream, gratuite et en français\./g, ''],
      [/^(\s*·?\s*)dans l’app$/, '$1une séance guidée'],   // météo des émotions, « Ce soir · … »
      [/\bouvre une séance de l’app sans attendre\b/g, 'ouvre une séance sans attendre'],
      [/\bDans l’app, ton Passeport Zen\b/g, 'Ton Passeport Zen'], [/\bcoute-la dans l’app, puis\b/g, 'coute-la, puis'],
      [/\bcoute cette méditation dans l’app MeditaDream\./g, 'coute cette méditation.'],
      [/\bUne séance guidée dans l’app\b/g, 'Une séance guidée'], [/\bséance de l’app\b/g, 'séance guidée'],
      [/\bséances de l’app choisies\b/g, 'séances choisies'], [/\bditation de l’app\b/g, 'ditation guidée'],
      [/\bLe body scan de l’app\b/g, 'Le body scan'], [/ à retrouver dans l’app avec /g, ' rangé avec '],
      [/^(\s*)Outil gratuit(\s*)$/, '$1Outil$2'], [/^(\s*)Dans l’app MeditaDream(\s*)$/, '$1Méditation guidée$2']],
    en: [[/\bin the browser on your phone or (?:on )?your computer\b/g, 'in the app'], [/\bwith your finger or mouse\b/g, 'with your finger'],
      [/\bthe Oracle in the MeditaDream app\b/g, 'the Oracle'], [/\s*They are waiting in the MeditaDream app, free with no account\./g, ''],
      [/^(\s*·?\s*)in the app$/, '$1a guided session'], [/\bopen a session in the app without waiting\b/g, 'open a session without waiting'],
      [/\bIn the app, your Zen Passport\b/g, 'Your Zen Passport'], [/\blisten to it in the app, then\b/g, 'listen to it, then'],
      [/\bListen to this meditation in the MeditaDream app\./g, 'Listen to this meditation.'],
      [/\bA guided session in the app\b/g, 'A guided session'], [/\bapp session\b/g, 'guided session'], [/\bApp sessions picked\b/g, 'Sessions picked'],
      [/\bApp meditation\b/g, 'Guided meditation'], [/\bThe app’s body scan\b/g, 'The body scan'],
      [/\bready in the app with your other sessions\b/g, 'ready with your other sessions'],
      [/^(\s*)Free tool(\s*)$/, '$1Tool$2'], [/^(\s*)In the MeditaDream app(\s*)$/, '$1Guided meditation$2'],
      [/\b([Ii])n (?:this|your) browser\b/g, '$1n the app'], [/\bon (?:this|your) browser\b/g, 'in the app'],
      [/\bby your browser\b/g, 'by the app'], [/\bin each person’s own browser\b/g, 'in each person’s own app'],
      [/\bThis browser\b/g, 'The app'], [/\bthis browser\b/g, 'the app'],
      [/\s*Open the file to add (?:it|them) to your calendar\./g, ''],
      [/:\s*open the file to add them to your calendar\./g, '.'],
      [/Pick a time, then open the downloaded file\.\s+Your calendar adds a reminder for/g, 'Pick a time. The app sends you a reminder for'],
      [/\bDownload (the )?reminders\b/g, 'Schedule $1reminders'], [/\bAdd to my calendar\b/g, 'Schedule reminders'],
      [/\bA daily reminder in your calendar\b/g, 'A daily reminder on your phone'],
      [/\bSeven events in your calendar, each with a gentle reminder at your chosen time\./g, 'Seven gentle reminders on your phone, at your chosen time.'],
      [/\bDownload my card\b/g, 'Save my card'], [/\bCard downloaded\b/g, 'Card ready'],
      [/:\s*check your downloads\./g, '.']],
    es: [[/\bcon el dedo o el ratón/g, 'con el dedo'],
      [/\bel Oráculo de la app MeditaDream\b/g, 'el Oráculo'], [/\s*Te esperan en la app MeditaDream, gratis y en español\./g, ''],
      [/^(\s*·?\s*)en la app$/, '$1una sesión guiada'], [/\babre una sesión de la app sin esperar\b/g, 'abre una sesión sin esperar'],
      [/\bEn la app, tu Pasaporte Zen\b/g, 'Tu Pasaporte Zen'], [/\bescúchala en la app y luego\b/g, 'escúchala y luego'],
      [/\bEscucha esta meditación en la app MeditaDream\./g, 'Escucha esta meditación.'],
      [/\bUna sesión guiada en la app\b/g, 'Una sesión guiada'], [/\bsesión de la app\b/g, 'sesión guiada'],
      [/\bSesiones de la app elegidas\b/g, 'Sesiones elegidas'], [/\bMeditación de la app\b/g, 'Meditación guiada'],
      [/\bEl escaneo corporal de la app\b/g, 'El escaneo corporal'], [/ en la app junto a tus otras sesiones\b/g, ' junto a tus otras sesiones'],
      [/^(\s*)Herramienta gratis(\s*)$/, '$1Herramienta$2'], [/^(\s*)En la app MeditaDream(\s*)$/, '$1Meditación guiada$2'],
      [/\ben el navegador de (?:tu teléfono o de cualquier otro dispositivo|cualquier dispositivo)\b/g, 'en la app'],
      [/\b([Ee])n (?:este|tu) navegador\b/g, '$1n la app'], [/\bpor tu navegador\b/g, 'por la app'],
      [/\ben el navegador de\b/g, 'en la app de'], [/\bEste navegador\b/g, 'La app'], [/\beste navegador\b/g, 'la app'],
      [/\s*Abre el archivo para añadir(?:lo|los) a tu calendario\./g, ''],
      [/:\s*abre el archivo para añadirlos a tu calendario\./g, '.'],
      [/Elige la hora y abre el archivo descargado\.\s+Tu calendario añade un recordatorio para/g, 'Elige la hora. La app te envía un recordatorio para'],
      [/\bDescargar los recordatorios\b/g, 'Programar recordatorios'], [/\bAñadir a mi calendario\b/g, 'Programar recordatorios'],
      [/\bUn recordatorio al día en tu calendario\b/g, 'Un recordatorio al día en tu móvil'],
      [/\bSiete citas en tu calendario, con un recordatorio suave a la hora elegida\./g, 'Siete recordatorios suaves en tu móvil, a la hora elegida.'],
      [/\bDescargar mi tarjeta\b/g, 'Guardar mi tarjeta'], [/\bTarjeta descargada\b/g, 'Tarjeta lista'],
      [/:\s*mira en tus descargas\./g, '.']]
  };
  function appVoit() {   // vrai dans l'app ; la première fois, le texte de la page change aussitôt
    if (!APP && window.__mdApp) {
      APP = true; RA = REGLES[lang] || [];
      if (document.body) appDemarre(); else document.addEventListener('DOMContentLoaded', appDemarre);
    }
    return APP;
  }
  function appTexte(s) {
    if (!APP || !s || !/navigateur|browser|navegador|fichier|file|archivo|agenda|calendar|charg|download|descarg|souris|mouse|ratón|\bapp\b|outil gratuit|free tool|herramienta gratis/i.test(s)) return s;
    for (var i = 0; i < RA.length; i++) s = s.replace(RA[i][0], RA[i][1]);
    return s;
  }
  var HORS = /^(SCRIPT|STYLE|TEXTAREA|NOSCRIPT|INPUT|SELECT)$/, ATTR = ['title', 'aria-label', 'placeholder', 'alt'];
  function appNoeudTexte(n) {
    if (HORS.test((n.parentNode && n.parentNode.nodeName) || '')) return;
    var v = appTexte(n.nodeValue); if (v !== n.nodeValue) n.nodeValue = v;
  }
  function appAttr(e) {
    for (var i = 0; i < ATTR.length; i++) {
      var a = e.getAttribute(ATTR[i]), v = a && appTexte(a);
      if (a && v !== a) e.setAttribute(ATTR[i], v);
    }
  }
  function appArbre(r) {   // élément, fragment (contenu d'un <template>) ou nœud texte
    if (r.nodeType === 3) { appNoeudTexte(r); return; }
    if ((r.nodeType !== 1 && r.nodeType !== 11) || (r.nodeType === 1 && HORS.test(r.nodeName))) return;
    var w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT, null), n, l, i;
    while ((n = w.nextNode())) appNoeudTexte(n);
    if (r.nodeType === 1) appAttr(r);
    l = r.querySelectorAll('[title],[aria-label],[placeholder],[alt]');
    for (i = 0; i < l.length; i++) appAttr(l[i]);
    l = r.querySelectorAll('template');
    for (i = 0; i < l.length; i++) appArbre(l[i].content);
  }
  // 18-12 (nuit) : les minutes d'une séance sont celles de l'app, dans sa langue (window.__mdApp.minutes : {id: minutes}) ; une app plus
  // ancienne ne les donne pas : celles de la page restent. Avant, la même séance faisait 30 min ici et 39 sur sa fiche (espagnol).
  function minutesDe(id, m) { var L = (window.__mdApp || {}).minutes, v = L && (L[id] || L['world_' + id]); return v > 0 ? Math.round(v) : m; }
  function minutesApp(r) {
    if (!(window.__mdApp || {}).minutes || !r || (r.nodeType !== 1 && r.nodeType !== 11)) return;
    var S = 'a[href*="#"]', l = Array.prototype.slice.call(r.querySelectorAll(S)), i, em, n, v;
    if (r.nodeType === 1 && r.matches(S)) l.push(r);
    for (i = 0; i < l.length; i++) {
      em = l[i].querySelector('em'); n = em && em.firstChild; if (!n || n.nodeType !== 3) continue;
      v = /^\s*(\d+)(?=\s*min)/.exec(n.nodeValue); if (!v) continue;
      var m = minutesDe(l[i].getAttribute('href').split('#')[1], +v[1]); if (m !== +v[1]) n.nodeValue = n.nodeValue.replace(/\d+/, m);
    }
    l = r.querySelectorAll('template'); for (i = 0; i < l.length; i++) minutesApp(l[i].content);
  }
  function appDemarre() {   // une seule fois : tout le body, puis ce qui s'ajoute
    if (appParti || !document.body) return;
    appParti = true;
    appArbre(document.body); minutesApp(document.body); arrets(document.body); blocs(document.body);
    try {
      new MutationObserver(function (ms) {
        for (var i = 0; i < ms.length; i++) {
          if (ms[i].type === 'characterData') appNoeudTexte(ms[i].target);
          else for (var j = 0; j < ms[i].addedNodes.length; j++) { appArbre(ms[i].addedNodes[j]); minutesApp(ms[i].addedNodes[j]); arrets(ms[i].addedNodes[j]); blocs(ms[i].addedNodes[j]); }
        }
      }).observe(document.body, { childList: true, subtree: true, characterData: true });
    } catch (e) {}
  }

  // « Arrêter mes rappels » (12-12) : dans l'app seulement, sous le bouton de rappel des outils qui posent un rappel quotidien
  // (respiration, minuteur, sphère, body scan, Jacobson, météo des émotions, calculateur de sommeil). Il demande à l'app
  // d'annuler les rappels de cet outil (window.__mdApp.annuleRappels : nombre annulé, ou null sans réponse en 5 s), puis le
  // dit par la bulle. Le petit texte « Rappel… à 8 h » de l'outil s'efface. App sans cette fonction (plus ancienne) : rien.
  // Les Réglages de l'app ont leur propre section : ce bouton la complète. Sur le site : rien ne change.
  var RAPPELS = [['.resp-rap', '.resp-rap-p'], ['.mi-agenda', '.mi-agenda-p'], ['.sp-rap', '.sp-rap-p'], ['.ga-rap', '.ga-rap-p'],
    ['.hu-rap', '.hu-rap-p'], ['.cs-rapb', '.cs-rap-p']];   // [bouton de rappel, petit texte qui le confirme]
  var ARRET = {   // bouton, rappels annulés, aucun rappel, pas de réponse
    fr: ['Arrêter mes rappels', 'Tes rappels de cet outil sont arrêtés.', 'Aucun rappel à arrêter pour cet outil.',
      'L’app n’a pas répondu. Réessaie dans un instant.'],
    en: ['Turn off my reminders', 'Your reminders for this tool are off.', 'No reminders to turn off for this tool.',
      'The app didn’t respond. Try again in a moment.'],
    es: ['Desactivar mis recordatorios', 'Tus recordatorios de esta herramienta están desactivados.',
      'No hay recordatorios que desactivar en esta herramienta.', 'La app no respondió. Inténtalo de nuevo en un momento.']
  };
  var ARRET_CSS = '.ot-arret{display:block;margin:6px auto 0;min-height:44px;padding:0 14px;background:none;border:0;'
    + 'color:var(--dim,currentColor);font:inherit;font-size:13.5px;line-height:1.3;text-decoration:underline;'
    + 'text-underline-offset:3px;cursor:pointer;-webkit-tap-highlight-color:transparent}'
    + '.ot-arret:focus-visible{outline:2px solid currentColor;outline-offset:2px;border-radius:8px}'
    + '.ot-arret[disabled]{opacity:.55;cursor:default}'
    + '.hu-rap-z .ot-arret{margin-left:0}';   // météo des émotions : son bouton de rappel est à gauche
  function arrets(r) {
    var A = window.__mdApp;
    if (!A || typeof A.annuleRappels !== 'function' || !r || r.nodeType !== 1 || r.className === 'ot-arret') return;
    for (var k = 0; k < RAPPELS.length; k++) {
      var l = r.matches && r.matches(RAPPELS[k][0]) ? [r] : r.querySelectorAll(RAPPELS[k][0]);
      for (var i = 0; i < l.length; i++) arret(l[i], RAPPELS[k][1]);
    }
  }
  function arret(b, sel) {
    if (b.__mdArret || !b.parentNode) return;
    b.__mdArret = true;
    var X = ARRET[lang] || ARRET.fr, p = null, e = b.parentNode;
    for (var n = 0; e && e.querySelector && n < 3 && !p; n++, e = e.parentNode) p = e.querySelector(sel);   // le petit texte, tout près
    if (!document.getElementById('ot-arret-css')) {
      var st = document.createElement('style'); st.id = 'ot-arret-css'; st.textContent = ARRET_CSS;
      (document.head || document.documentElement).appendChild(st);
    }
    var x = document.createElement('button');
    x.type = 'button'; x.className = 'ot-arret'; x.textContent = X[0];
    var la = p || b;
    la.parentNode.insertBefore(x, la.nextSibling);
    var voit = function () { x.hidden = !!b.hidden; };   // caché avec le bouton de rappel (outil sans rappel possible)
    voit();
    try { new MutationObserver(voit).observe(b, { attributes: true, attributeFilter: ['hidden'] }); } catch (er) {}
    x.addEventListener('click', function () {
      var A = window.__mdApp;
      if (x.disabled || !A || typeof A.annuleRappels !== 'function') return;
      x.disabled = true;
      var fin = function (n) {
        x.disabled = false;
        if (typeof n === 'number' && p) p.textContent = '';   // le rappel annoncé n'existe plus
        var M = window.MDO;   // celle de l'app quand elle l'a remplacée
        (M && typeof M.bulle === 'function' ? M.bulle : bulle)(typeof n !== 'number' ? X[3] : n > 0 ? X[1] : X[2]);
      };
      try { Promise.resolve(A.annuleRappels()).then(fin, function () { fin(null); }); } catch (er) { fin(null); }
    });
  }
  // ───────────── pont v2 avec l'app (12-12-2026, travail/contrat-pont-v2/CONTRAT.md, qui fait foi) ─────────────
  // L'app pose window.__mdApp.seances (séances terminées, de la plus récente à la plus ancienne, 400 jours et 500 séances au
  // plus : {id, t, c, min, d}) et __mdApp.ouvertes (id du catalogue ouverts pour cette personne). Au retour sur l'outil, ou
  // quand une séance se termine dessous, elle les remplace puis envoie « mdo-seances » (après « mdo-reprise »).
  // Rien n'est gardé ici : chaque appel relit window.__mdApp (posé parfois après les scripts sur Android).
  function seancesApp() {   // une copie : la page peut la trier ou la couper sans toucher à celle de l'app
    var A = window.__mdApp, s = A && Array.isArray(A.seances) ? A.seances : [], r = [];
    for (var i = 0; i < s.length; i++) {
      var x = s[i], y = {};
      if (!x || typeof x !== 'object') continue;
      for (var k in x) if (Object.prototype.hasOwnProperty.call(x, k)) y[k] = x[k];
      r.push(y);
    }
    return r;
  }
  var abonnesSeances = [];
  function surSeancesApp(fn) { if (typeof fn === 'function') abonnesSeances.push(fn); }
  window.addEventListener('mdo-seances', function () {
    if (document.body) minutesApp(document.body);   // sur Android, les minutes de l'app arrivent parfois après la page
    for (var i = 0; i < abonnesSeances.length; i++) { try { abonnesSeances[i](seancesApp()); } catch (e) {} }
    if (appVoit() && document.body) blocs(document.body);
  });
  // 18-12 (soir) : __mdApp.autres, les séances que l'app a et que le site ne présente pas (méditations avec le dragon, mondes, « Mes
  // méditations ») : [{c, n: nom de la catégorie, r: rang dans la liste, l: [{id, t, min, h: adresse que l'app sait ouvrir, f: 1 si elle est
  // verrouillée, q: sa phrase, th: [thèmes des défis], j: {défi: [jours]}, o: [outils où la proposer]}]}]. Vide sur le site.
  function autresApp() {
    var A = window.__mdApp, l = A && Array.isArray(A.autres) ? A.autres : [];
    return l.filter(function (g) { return g && g.n && Array.isArray(g.l); }).map(function (g) {
      return { c: String(g.c || ''), n: String(g.n), r: g.r, l: g.l.filter(function (x) { return x && x.id && x.t && x.h; }) };
    });
  }
  // Le dessin d'une séance de l'app, devant son titre : l'image d'Edouard pour une séance du dragon (une planche de 4 × 3 cases), sinon
  // un <span> vide, que la feuille de style montre en médaillon « lecture »
  // Sa planche passe par une Image : hors ligne, l'app met à sa place l'adresse gardée dans le téléphone, ce qu'elle ne peut pas faire
  // pour une adresse écrite dans un fond. 19-12 : une règle pour toutes les cartes, et non un fond posé sur chacune : les défis recopient
  // leurs cartes en texte, et celle recopiée avant l'arrivée de la planche restait vide.
  var planche = null;
  function dessinApp(id) {
    var s = document.createElement('span'), n = /^dragon(\d\d)$/.test(id) ? +id.slice(6) - 1 : -1;
    if (n >= 0 && n < 12) {
      s.className = 'ot-dr';
      s.style.backgroundPosition = n % 4 * 100 / 3 + '% ' + (n >> 2) * 50 + '%';
      if (!planche) {
        planche = new Image();
        planche.addEventListener('load', function () {
          var c = document.createElement('style');
          c.textContent = '.ot-dr{background-image:url("' + planche.src + '")!important}';
          document.head.appendChild(c);
        });
        planche.src = '/assets/outils/dragon-vignettes.webp';
      }
    }
    return s;
  }
  function seanceOuverte(id) {   // null : l'app ne le dit pas (site, ou app sans pont v2)
    var A = window.__mdApp, v = null;
    if (!A || !Array.isArray(A.ouvertes)) return null;
    autresApp().forEach(function (g) { g.l.forEach(function (x) { if (x.id === id) v = !x.f; }); });
    if (v !== null) return v;
    for (var i = 0; i < A.ouvertes.length; i++) if (String(A.ouvertes[i]) === String(id)) return true;
    return false;
  }
  function jourLocal(iso) {   // 'AAAA-MM-JJ' à l'heure du téléphone
    if (typeof iso === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(iso)) return iso;   // déjà un jour (sinon lu en UTC)
    var d = iso == null ? new Date() : new Date(iso);
    if (isNaN(d.getTime())) return '';
    var m = d.getMonth() + 1, j = d.getDate();
    return d.getFullYear() + '-' + (m < 10 ? '0' : '') + m + '-' + (j < 10 ? '0' : '') + j;
  }

  // ───────────── bas de l'outil : méditations du thème et séances déjà faites (18-12-2026) ─────────────
  // Edouard (12-12) : des outils « reliés à des méditations appropriées », avec « un historique des méditations déjà faites en
  // lien avec le thème de l'outil en bas de l'outil ». C.bloc_seances (_tools/outils.py) écrit <div class="ot-sea" data-liens
  // data-t hidden><template>…</template></div> ; data-liens : {catégorie: sa page, méditation: sa page#id}. Dans l'app seulement
  // (data-site : aussi sur le site, sans historique). Rien n'est gardé ni mesuré. Redessiné à chaque « mdo-seances » : sur Android,
  // les séances arrivent parfois après la page.
  //   « Méditations sur ce thème » : de 3 à 5 ; les ouvertes d'abord, puis celles qui ne sont pas encore faites. Une méditation
  //     déjà citée dans « Tes séances » n'est pas répétée, tant qu'il en reste trois.
  //   « Tes séances sur ce thème » : les 5 dernières méditations terminées du thème, une ligne chacune (date, minutes, nombre de
  //     fois, lien pour la réécouter). Cachée quand il n'y en a pas ; une séance sans titre n'est jamais montrée.
  var SEA_MAX = 5, SEA_MIN = 3;
  function seaDate(iso, X) {
    var j = jourLocal(iso), n = new Date(), d, h, o = { day: 'numeric', month: 'long' };
    if (!j) return '';
    if (j === jourLocal()) return X.auj;
    if (j === jourLocal(new Date(n.getFullYear(), n.getMonth(), n.getDate() - 1, 12).toISOString())) return X.hier;
    d = new Date(+j.slice(0, 4), +j.slice(5, 7) - 1, +j.slice(8), 12);
    if (d.getFullYear() !== n.getFullYear()) o.year = 'numeric';
    try { h = d.toLocaleDateString(lang, o); return lang === 'fr' ? h.replace(/^1(?=\s)/, '1er') : h; } catch (e) { return j; }
  }
  function seaLigne(f, X) {   // une méditation déjà faite
    var x = f.x, li = document.createElement('li'), a = document.createElement('a'), s = document.createElement('span'),
      b = document.createElement('b'), em = document.createElement('em'), i = document.createElement('i'), q = [seaDate(x.d, X)];
    if (+x.min > 0) q.push(Math.round(+x.min) + ' ' + X.min);
    if (f.n > 1) q.push(X.fois.replace('{n}', f.n));
    b.textContent = x.t; em.textContent = q.filter(Boolean).join(' · '); i.setAttribute('aria-hidden', 'true');
    a.href = f.h; a.setAttribute('aria-label', X.re.replace('{t}', x.t) + (em.textContent ? ', ' + em.textContent : ''));
    s.appendChild(b); s.appendChild(em); a.appendChild(s); a.appendChild(i); li.appendChild(a);
    return li;
  }
  function seaPlus(p, X) {   // une séance que l'app seule connaît, dessinée comme les autres (médaillon « lecture » à la place de l'icône)
    var li = document.createElement('li'), a = document.createElement('a'), s = document.createElement('span'), b = document.createElement('b'), em = document.createElement('em');
    li.setAttribute('data-id', p.x.id); a.href = p.x.h; b.textContent = p.x.t; em.textContent = Math.round(+p.x.min || 1) + '\u00a0' + X.min + ' · ' + p.n;
    s.appendChild(b); s.appendChild(em); a.appendChild(dessinApp(p.x.id)); a.appendChild(s); li.appendChild(a);
    return li;
  }
  // 19-12 (essai complet) : dans l'app, la fin de cinq outils (mandala, body scan, relaxation musculaire, chronomètre, sons)
  // montrait les mêmes méditations que « Méditations sur ce thème », juste au-dessous. Cette liste de fin s'efface avec son titre.
  // Le site garde la sienne : il ne montre pas le bloc du thème. Une recommandation seule (météo des émotions, défis) reste.
  function finSansDouble(ids) {
    Array.prototype.forEach.call(document.querySelectorAll('ul.ot-med'), function (u) {
      var a = Array.prototype.slice.call(u.querySelectorAll('a[href*="#"]')), t;
      if (a.length < 2 || !a.every(function (x) { return ids.indexOf(x.getAttribute('href').split('#')[1]) >= 0; })) return;
      u.style.setProperty('display', 'none', 'important');
      t = u.previousElementSibling || u.parentNode.previousElementSibling;   // chronomètre : la liste est dans un bloc à part
      if (t && t.classList.contains('ot-r-t')) t.style.setProperty('display', 'none', 'important');
    });
  }
  function bloc(el) {
    if (!APP && !el.hasAttribute('data-site')) return;
    var B = el.mdoBloc, m, s, i, x, h;
    if (!B) {
      m = el.querySelector('template'); if (!m) return;
      el.appendChild(document.importNode(m.content, true));
      B = el.mdoBloc = { L: {}, X: {}, m: el.querySelector('.ot-sea-m'), h: el.querySelector('.ot-sea-h') };
      try { B.L = JSON.parse(el.getAttribute('data-liens')) || {}; B.X = JSON.parse(el.getAttribute('data-t')) || {}; } catch (e) {}
      B.mu = B.m.querySelector('ul'); B.hu = B.h.querySelector('ul'); B.li = Array.prototype.slice.call(B.mu.children);
      if (APP) finSansDouble(B.li.map(function (li) { return li.getAttribute('data-id'); }));
    }
    var plus = {}, cle = (window.__mdApp || {}).cle;   // 18-12 (soir) : les séances de l'app à proposer avec cet outil
    if (APP) autresApp().forEach(function (g) { g.l.forEach(function (y) { if (Array.isArray(y.o) && y.o.indexOf(cle) >= 0) plus[y.id] = { x: y, n: g.n }; }); });
    if (!B.plus) { B.plus = {}; }
    Object.keys(plus).forEach(function (id) {
      if (!B.li.length || B.plus[id] || B.li.some(function (li) { return li.getAttribute('data-id') === id; })) return;
      B.li.splice(Math.min(2, B.li.length), 0, B.plus[id] = seaPlus(plus[id], B.X));
    });
    var faites = {}, F = [], cites = {};
    for (s = APP ? seancesApp() : [], i = 0; i < s.length; i++) {
      x = s[i]; h = x.id && (B.L[x.id] || (plus[x.id] ? plus[x.id].x.h : x.c && B.L[x.c] ? B.L[x.c] + '#' + encodeURIComponent(x.id) : ''));
      if (!h || !x.t) continue;
      if (faites[x.id]) faites[x.id].n++; else F.push(faites[x.id] = { x: x, h: h, n: 1 });
    }
    B.hu.textContent = '';
    F.slice(0, SEA_MAX).forEach(function (f) { cites[f.x.id] = 1; B.hu.appendChild(seaLigne(f, B.X)); });
    B.h.hidden = !F.length;
    var ordre = function (a, b) { return a.f - b.f || a.v - b.v || a.k - b.k; };
    var R = B.li.map(function (li, k) {
      var id = li.getAttribute('data-id');
      return { li: li, k: k, f: seanceOuverte(id) === false ? 1 : 0, v: faites[id] ? 1 : 0, c: cites[id] };
    }).sort(ordre);
    var choix = R.filter(function (r) { return !r.c; }).slice(0, SEA_MAX);
    choix = choix.concat(R.filter(function (r) { return r.c; }).slice(0, Math.max(0, SEA_MIN - choix.length))).sort(ordre);
    B.mu.textContent = '';
    choix.forEach(function (r) { B.mu.appendChild(r.li); });
    B.m.hidden = !choix.length;
    el.hidden = !choix.length && !F.length;
  }
  function blocs(r) {
    if (!r || (r.nodeType !== 1 && r.nodeType !== 9 && r.nodeType !== 11)) return;
    var l = Array.prototype.slice.call(r.querySelectorAll('.ot-sea'));
    if (r.nodeType === 1 && r.classList.contains('ot-sea')) l.push(r);
    for (var i = 0; i < l.length; i++) { try { bloc(l[i]); } catch (e) {} }
  }

  appVoit();
  document.addEventListener('DOMContentLoaded', appVoit);
  blocs(document);   // data-site : les blocs montrés aussi sur le site (le script est « defer », la page est lue)
  if (document.readyState === 'complete') setTimeout(appVoit, 1000);
  else window.addEventListener('load', function () { appVoit(); setTimeout(appVoit, 1000); });

  // Boutons « Partager » génériques : <button data-ot-partage data-texte="…">
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-ot-partage]');
    if (!b) return;
    e.preventDefault();
    partage({ texte: b.getAttribute('data-texte') || '', titre: document.title });
  });
  // Liens vers l'app : mesure du clic (le lien /app/ choisit le bon magasin)
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-ot-app]');
    if (a) mesure('app', { lien: a.getAttribute('data-ot-app') });
  });

  window.MDO = {
    D: D, lang: lang, ac: ac, debloque: debloque, carte: carte, son: son, gong: gong, voix: voix, prepare: prepare, boucle: boucle,
    eveil: eveil, garde: garde, lit: lit, bulle: bulle, copie: copie, partage: partage, mesure: mesure,
    horloge: horloge, t: t, melange: melange, reduit: reduit, base: base, surReprise: surReprise, suit: suit,
    seancesApp: seancesApp, surSeancesApp: surSeancesApp, seanceOuverte: seanceOuverte, autresApp: autresApp, minutesDe: minutesDe, dessinApp: dessinApp, jourLocal: jourLocal, blocs: blocs
  };
  try { Object.defineProperty(window.MDO, 'app', { get: appVoit, enumerable: true }); } catch (e) { window.MDO.app = appVoit(); }
})();
