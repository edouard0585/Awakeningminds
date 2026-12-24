/* MeditaDream · consignes de souffle dites par la voix de l'app (11-12-2026). Module commun au guide de respiration
   (respiration.js) et à « inspirer expirer » (sphere.js). Aucune dépendance.
   Fichiers : /assets/outils/voix/<langue>/inspire.mp3 (« Inspire. »), retiens.mp3 (« Maintiens… »), expire.mp3 (« Expire. »)
   et relache.mp3 (« Puis relâche. », après une rétention), pris dans les séances de l'app (fr Lucie, en Peter, es Karolina),
   16 à 23 Ko chacun. 18-12 : encore.mp3 (« Puis encore un peu. »), gauche.mp3 (« À gauche. ») et droite.mp3, prises dans les
   mêmes séances, chargées seulement quand la respiration choisie les demande. Ils sont sur le même site que la page : décodés par Web Audio et programmés sur l'horloge audio,
   jamais sur une minuterie.
   - 24-12 : dans l'app, les consignes sont dites par la voix que la personne a choisie (window.__mdApp.voix). Lucie, Peter et Karolina
     sont les voix du site (voix/<langue>/) ; les autres ont leur dossier (voix/<langue>/<voix>/), coupé dans leurs propres séances.
     Un fichier qui ne vient pas : celui de la voix du site.
   - Chargement : V.charge(ctx, noms) télécharge et décode ces fichiers (les quatre premiers par défaut) sans rien jouer, dans un contexte hors ligne
     (OfflineAudioContext : ni geste ni avertissement du navigateur). L'outil l'appelle quand la page est au calme : la
     première consigne part à l'heure dès le clic sur Commencer. V.prepare(ctx) fait de même puis redécode à la fréquence
     du contexte de l'outil (aucun rééchantillonnage pendant la lecture).
   - Mesure : début et fin de la parole dans chaque fichier (enveloppe par fenêtres de 10 ms, seuil à 2 % de la crête, 40 ms
     de marge avant, 60 ms après). La lecture saute le silence du début : le mot part pile au début de sa phase.
   - Jamais de débordement : une consigne s'éteint au plus tard à la fin de sa phase (fondu de 50 ms, qui ne touche que le
     souffle après le mot). Si la phase est plus courte que la parole entière plus 0,05 s, la consigne est sautée et le mot
     reste écrit à l'écran. Avec les fichiers et les rythmes d'aujourd'hui, cela n'arrive jamais : la plus longue des
     rétentions dites (« Mantén… », 0,91 s) tient dans la plus courte des phases (1 s, rythme libre de la bulle) et
     « Luego suelta » (1,18 s) dans la plus courte des expirations (2 s). Une consigne en retard de plus de 0,35 s est
     sautée aussi : la suivante viendra à l'heure.
   - Heure juste : V.heure(ctx, t) donne l'heure du contexte audio où un son programmé s'entend à l'instant t de
     performance.now() (getOutputTimestamp, sinon currentTime moins la latence de sortie).
   var V = MDVoix('fr');
   V.dit(ctx, nom, debut, fin, gain, sortie, retard) → {t, fin, nom, src, stop()} | null    (debut, fin : heures du contexte
   audio ; src reste vide tant que le son n'est pas programmé)
   V.etat(nom) → '' | 'charge' | 'pret' | 'echec' ;  V.parole(nom) → durée de la parole (s) ;  V.journal et MDVoix.journal
   (toutes les instances) : les consignes programmées ou sautées, avec leurs heures audio (pour vérifier le minutage). */
(function () {
  'use strict';
  var NOMS = ['inspire', 'retiens', 'expire', 'relache'], TOUS = NOMS.concat(['encore', 'gauche', 'droite']);
  var MARGE = 0.05, FONDU = 0.05, RETARD = 0.35;
  var AUTRES = { fr: ['marie', 'francois'], en: ['brittney', 'jenna'], es: ['alejo'] };   // 24-12 : les autres voix de l'app

  function mesure(b) {          // début et fin de la parole (s)
    var d = b.getChannelData(0), w = Math.max(1, Math.round(b.sampleRate / 100)), env = [], max = 0, i, j;
    for (i = 0; i < d.length; i += w) {
      var s = 0, m = Math.min(d.length, i + w);
      for (j = i; j < m; j++) s += d[j] * d[j];
      s = Math.sqrt(s / (m - i)); env.push(s); if (s > max) max = s;
    }
    var a = 0, z = env.length - 1;
    while (a < z && env[a] < max * 0.02) a++;
    while (z > a && env[z] < max * 0.02) z--;
    return { a: Math.max(0, a * w / b.sampleRate - 0.04), z: Math.min(b.duration, (z + 1) * w / b.sampleRate + 0.06) };
  }

  window.MDVoix = function (lang, base) {
    var dossier = (base || '/assets/outils/voix/') + lang + '/';
    var octets = {}, decodes = {}, natifs = {}, tampons = {}, mesures = {}, etats = {}, adresses = {}, journal = [];

    function lit(n, sienne) {     // le fichier de la voix choisie dans l'app ; s'il ne vient pas, celui de la voix du site
      var v = window.__mdApp && window.__mdApp.voix, d = sienne && (AUTRES[lang] || []).indexOf(v) >= 0 ? v + '/' : '', a = dossier + d + n + '.mp3';
      return fetch(a).then(function (r) { if (!r.ok) throw new Error(r.status); adresses[n] = a; return r.arrayBuffer(); })
        .catch(function (e) { if (d) return lit(n, false); throw e; });
    }

    var hors = null;            // contexte hors ligne qui décode sans geste
    function decodeur() {
      if (hors === null) {
        var O = window.OfflineAudioContext || window.webkitOfflineAudioContext;
        try { hors = O ? new O(1, 1, 44100) : false; } catch (e) { hors = false; }
      }
      return hors;
    }
    function decode(ctx, ab) {
      return new Promise(function (ok, ko) {
        try { var p = ctx.decodeAudioData(ab.slice(0), ok, ko); if (p && p.then) p.then(ok, ko); } catch (e) { ko(e); }
      });
    }
    function telecharge(n) {
      if (!octets[n]) {
        etats[n] = etats[n] === 'pret' ? 'pret' : 'charge';
        octets[n] = lit(n, true);
        octets[n].catch(function () { delete octets[n]; if (etats[n] !== 'pret') etats[n] = 'echec'; });
      }
      return octets[n];
    }
    function charge(ctx, noms) {
      (noms || NOMS).forEach(function (n) {
        var d = decodeur() || ctx;
        if (decodes[n] || !d) { if (!d) telecharge(n); return; }
        decodes[n] = telecharge(n).then(function (ab) { return decode(d, ab); })
          .then(function (b) { tampons[n] = b; mesures[n] = mesure(b); etats[n] = 'pret'; return b; });
        decodes[n].catch(function () { delete decodes[n]; etats[n] = 'echec'; });
      });
    }
    function prepare(ctx, noms) {
      if (!ctx) return;
      charge(ctx, noms);
      (noms || NOMS).forEach(function (n) {   // à la fréquence du contexte : la lecture n'a plus à rééchantillonner
        if (natifs[n] || !decodes[n]) return;
        natifs[n] = decodes[n].then(function (b) {
          if (b.sampleRate === ctx.sampleRate) return b;
          return telecharge(n).then(function (ab) { return decode(ctx, ab); }).then(function (c) { tampons[n] = c; return c; });
        });
        natifs[n].catch(function () { delete natifs[n]; });
      });
    }
    function note(x) {          // journal de l'instance, et journal commun MDVoix.journal (vérification du minutage)
      [journal, window.MDVoix.journal].forEach(function (j) { j.push(x); if (j.length > 500) j.shift(); });
    }

    function dit(ctx, nom, debut, fin, gain, sortie, retard) {
      if (!ctx || TOUS.indexOf(nom) < 0) return null;
      var tol = retard == null ? RETARD : retard, vol = gain == null ? 1 : gain;
      var h = { t: debut, fin: fin, nom: nom, src: null, g: null, mort: false };
      h.stop = function () {
        h.mort = true;
        if (!h.src) return;
        var n = ctx.currentTime, gg = h.g.gain;
        if (n >= h.fin) return;
        if (h.x) h.x.arrete = n < h.t ? 'avant de partir' : 'coupée en cours';   // trace dans le journal
        try {
          // 12-12 (revue B3) : horloge audio arrêtée (app en pause) : arrêt net, la voix ne repartira pas au retour
          if (ctx.state !== 'running') { h.src.stop(); h.fin = n; return; }
          if (gg.cancelAndHoldAtTime) gg.cancelAndHoldAtTime(n); else gg.cancelScheduledValues(n);
          gg.setTargetAtTime(0, n, 0.012);
          h.src.stop(n + 0.08);
          h.fin = Math.min(h.fin, n + 0.08);
        } catch (e) {}
      };
      function lance() {
        if (h.mort) return;
        var b = tampons[nom], m = mesures[nom], n = ctx.currentTime, t = Math.max(debut, n + 0.005);
        var x = { nom: nom, url: adresses[nom] || dossier + nom + '.mp3', debut: debut, fin: fin, t: t, a: m.a, parole: m.z - m.a };
        if (t - debut > tol) { x.saute = 'retard'; note(x); return; }
        if (fin - t < (m.z - m.a) + MARGE) { x.saute = 'phase courte'; note(x); return; }
        var s = ctx.createBufferSource(), g = ctx.createGain();
        s.buffer = b; g.gain.value = vol;
        s.connect(g); g.connect(sortie || ctx.destination);
        s.start(t, m.a);
        var bout = t + b.duration - m.a;
        if (bout > fin) {         // le fichier dépasse la phase : il s'éteint avant la suivante
          g.gain.setValueAtTime(vol, fin - FONDU);
          g.gain.linearRampToValueAtTime(0.0001, fin);
          s.stop(fin + 0.005);
          bout = fin;
        }
        s.onended = function () { try { g.disconnect(); } catch (e) {} };
        h.src = s; h.g = g; h.t = t; h.fin = bout; h.x = x; x.arret = bout;
        note(x);
      }
      if (tampons[nom]) lance();
      else {
        prepare(ctx, NOMS.indexOf(nom) < 0 ? NOMS.concat(nom) : NOMS);
        if (decodes[nom]) decodes[nom].then(lance, function () {});
        else return null;
      }
      return h;
    }

    function heure(ctx, t) {    // heure du contexte audio où un son programmé s'entend à l'instant t (ms de performance.now)
      var n = performance.now(), o = null;
      try { o = ctx.getOutputTimestamp ? ctx.getOutputTimestamp() : null; } catch (e) { o = null; }
      if (o && o.contextTime > 0 && o.performanceTime > 0 && Math.abs(n - o.performanceTime) < 500) return o.contextTime + (t - o.performanceTime) / 1000;
      return ctx.currentTime + (t - n) / 1000 - Math.min(0.2, Math.max(0, ctx.outputLatency || 0));
    }

    return {
      lang: lang, charge: charge, prepare: prepare, dit: dit, heure: heure, journal: journal,
      etat: function (n) { return etats[n] || ''; },
      parole: function (n) { return mesures[n] ? mesures[n].z - mesures[n].a : 0; }
    };
  };
  window.MDVoix.journal = [];
})();
