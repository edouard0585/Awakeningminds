/* Exercice de respiration guidé de meditadream.com (27-11-2026). Aucune dépendance.
   La page fournit le balisage (#outil) et les réglages (#resp-donnees, JSON : techniques, ordre, libellés), tous deux
   écrits par _tools/outils.py. Ce script s'occupe du minutage, du dessin, du son et de l'accessibilité.

   Minutage : tout se déduit de l'horloge (heure courante − heure de départ). Aucun compteur de tics : un onglet passé à
     l'arrière-plan, un téléphone verrouillé ou une page ralentie retrouvent la bonne phase et le bon temps restant.
     L'horloge suivie est l'horloge monotone du navigateur (performance.now) : un réglage de l'heure du système pendant
     l'exercice ne le décale pas. Comme elle s'arrête quand l'appareil dort, l'heure du système sert à rattraper la veille.
   Dessin (11-12) : la femme dessinée par Edouard respire au rythme exact de l'exercice (assets/outils/respiration/femme.js,
     WebGL). Inspiration : la poitrine, les épaules et la cape montent, un ruban de souffle léger revient vers le nez.
     Rétention : elle reste immobile, une lueur douce derrière elle. Expiration : son ruban de souffle bleu sort du nez
     puis se dissout. Avec « mouvement réduit » (prefers-reduced-motion), l'image reste fixe : restent le mot, le
     décompte et une barre qui avance par paliers d'une seconde.
   Son (11-12, demande d'Edouard : « la voix breathe in breathe out pour chaque outil de respiration ») : trois choix,
     la voix par défaut. Voix : les consignes de l'app (« Inspire. », « Maintiens… », « Expire. », « Puis relâche. » après
     une rétention, « Maintiens… » aussi poumons vides dans la respiration carrée), module respiration/voix.js. Note douce :
     une note fabriquée par WebAudio, plus aiguë pour inspirer, plus grave pour expirer. Silence. Chaque son part au début
     de sa phase, programmé sur l'horloge audio jusqu'à 1,5 s d'avance (70 s quand l'onglet est caché) ; une consigne ne
     déborde jamais sur la phase suivante. Le son s'ouvre dans le clic sur Démarrer (iPhone) ; les quatre fichiers de voix
     (60 à 80 Ko) sont téléchargés quand la page est au calme, pour que la première consigne parte à l'heure.
     Pause : plus rien n'est programmé, le mot en cours finit. Reprise : la consigne de la phase en cours, si elle a le
     temps d'être dite. Quand la voix guide, la zone lue par les lecteurs d'écran ne répète pas chaque temps.
   Vitesse (12-12, Edouard : « que cela ne soit pas trop rapide !! ») : trois crans, Très lent, Lent (par défaut) et
     Classique (le rythme d'origine de chaque technique). Les temps de chaque vitesse viennent de la page (C.techniques[…].v,
     arrondis à la demi-seconde par _tools/outils.py), comme le nombre de cycles des durées en minutes (choix[…].cv). La
     vitesse peut changer pendant l'exercice : on garde le cycle, la phase et la part déjà faite de cette phase, l'horloge
     repart de ce point du nouveau rythme, et les sons déjà prévus sont reprogrammés (le mot en cours finit). Le temps
     restant ne bouge pas (au demi-cycle près) ; avec un nombre de cycles (4-7-8), c'est le nombre qui reste.
   Écran : gardé allumé pendant l'exercice quand navigator.wakeLock existe (sinon rien, sans erreur).
   Mesure : gtag('event', 'outil_respiration', {technique, etape: 'debut' | 'fin', duree}) au départ et à la fin. Rien d'autre.
   Mémoire : la dernière technique choisie (localStorage, clé mdo_resp_technique), le son choisi (mdo_resp_son) et la
     vitesse (mdo_resp_vitesse : avec le préfixe mdo_, l'app la garde aussi quand l'outil s'ouvre dans sa vue web).
   Tour 2 (12-12) : « Yeux fermés » (assets/outils/ecran-sombre.js, éteint par défaut, mdo_resp_yeux) : pendant l'exercice,
     l'écran passe au noir après 4 s sans geste, et une note douce marque chaque temps, sous la voix (plus bas) et même
     en Silence ; le dessin ne se peint plus sous le voile. Ambiance sous la voix (mdo_resp_ambiance, « aucune » par
     défaut) : boucles CC0 du site (C.ambiances), par window.MDO.boucle (commun.js), muette en pause, éteinte en 6 s à la
     fin. Jours d'affilée (mdo_resp_jours) : « 3 jours d'affilée » à la fin, dès 2 jours. « Trois rappels par jour » :
     fichier d'agenda, matin, midi et soir (assets/outils/rappel.js). Sans ces scripts, rien de tout cela.
   18-12 (Edouard : « tous les exercices de respiration », « 10, 15 et 20 minutes ») : neuf respirations. La séance entière est
     maintenant une liste de temps (« etapes », du premier au dernier), au lieu d'un cycle répété : chaque temps sait son
     début, sa durée, son cycle, sa narine. Cela permet trois choses. Respiration alternée : la narine est dite (« Inspire. À
     gauche. »), le son passe un peu de ce côté, et un petit nez la montre. Soupir : une seconde petite inspiration (« Puis
     encore un peu. »). 4-7-8 de 10 à 20 minutes : huit cycles, puis un souffle simple sans rétention (C.techniques[…].puis).
     Une pause de moins de 2 s n'est pas annoncée par la voix (2-1-4-1) : le mot s'écrit, l'oreille reste tranquille.
   Ni cookie ni autre stockage. */
(function () {
  'use strict';
  var racine = document.getElementById('outil'), brut = document.getElementById('resp-donnees');
  if (!racine || !brut) return;
  var C;
  try { C = JSON.parse(brut.textContent); } catch (e) { return; }
  var TECH = C.techniques, T = C.t;
  var q = function (s) { return racine.querySelector(s); };
  var el = {
    tech: q('.resp-tech'), duree: q('.resp-duree'), rythme: q('.resp-rythme'), scene: q('.resp-scene'), cv: q('.resp-cv'), femme: q('.resp-femme'), lueur: q('.resp-lueur'),
    mot: q('.resp-mot'), compte: q('.resp-compte'), phase: q('.resp-phase i'), restant: q('.resp-restant'), cycle: q('.resp-cycle'),
    total: q('.resp-total i'), go: q('.resp-go'), re: q('.resp-re'), son: q('.resp-son'), fin: q('.resp-fin'), dire: q('.resp-dire')
  };
  for (var k0 in el) { if (!el[k0]) return; }
  el.vit = q('.resp-vit');                     // le réglage de vitesse (12-12)
  el.plus = q('.resp-plus'); el.yeux = q('.resp-yeux'); el.amb = q('.resp-amb');   // tour 2 (12-12)
  el.geste = q('.resp-geste'); el.sous = q('.resp-sous'); el.nom = q('.resp-nom'); el.nez = q('.resp-nez');   // 18-12 : ce qu'il faut faire, petite ligne sous le mot, petit nez
  el.suite = q('.resp-suite'); el.rap = q('.resp-rap'); el.rapP = q('.resp-rap-p');

  var CLE = 'mdo_resp_technique', AVANT = {technique: 'md_resp_technique', son: 'md_resp_son'};   // 26-12 : « mdo_ », que l'app garde aussi ; les anciens noms sont encore lus
  var NOTES = {inspire: 440, encore: 554.37, retiens: 554.37, expire: 329.63, pause: 277.18};   // la, do dièse, mi, do dièse grave
  var tech = C.ordre[0], choix = TECH[tech].defaut;
  var etat = 'repos';                          // repos | cours | pause | fin
  var acquis = 0;                              // temps écoulé (ms), gardé pendant une pause
  var base = 0, mono0 = 0, mur0 = 0, sommeil = 0;  // écoulé avant ce départ ; départ sur chaque horloge ; sommeil de l'appareil rattrapé
  var SOMMEIL = 2000;                          // écart entre les deux horloges (ms) qui signe une mise en veille de l'appareil
  var etapes = [], totalMs = 0, nCycles = 0;   // tous les temps de la séance, dans l'ordre (18-12)
  var vu = {};                                 // dernier texte écrit, pour ne toucher à la page que quand il change
  var image = 0, reveil = 0;                   // requestAnimationFrame et minuterie de secours en attente
  var MODES = ['voix', 'note', 'aucun'], CLE_SON = 'mdo_resp_son', mode = 'voix';   // son : voix (par défaut), note douce, silence
  try { var m0 = localStorage.getItem(CLE_SON) || localStorage.getItem(AVANT.son); if (MODES.indexOf(m0) >= 0) mode = m0; } catch (e) {}
  var V = window.MDVoix ? window.MDVoix((document.documentElement.getAttribute('lang') || 'fr').slice(0, 2)) : null;
  var audio = null, sortie = null, prevus = [], prochain = 0;   // contexte audio ; sons programmés ; rang de la prochaine phase à sonner
  var gesteA = -1e9;                           // 12-12 (B3) : dernier geste qui ouvre le son (son horloge repart alors)
  var VITS = C.vitesses || [], CLE_VIT = 'mdo_resp_vitesse', vitesse = C.vitesse || 'classique';   // très lent, lent (par défaut), classique
  try { var v0 = localStorage.getItem(CLE_VIT); if (VITS.indexOf(v0) >= 0) vitesse = v0; } catch (e) {}
  var verrou = null, verrouDemande = false;
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var calme = function () { return !!(mq && mq.matches); };
  /* tour 2 (12-12) : yeux fermés, ambiance (mémoire mdo_ comme commun.js : l'app la garde aussi) */
  var M = window.MDO || null;
  var relit = function (k, d) { try { var v = localStorage.getItem('mdo_' + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  var sauve = function (k, v) { try { localStorage.setItem('mdo_' + k, JSON.stringify(v)); } catch (e) {} };
  var AMB = C.ambiances || {}, ambiance = relit('resp_ambiance', 'aucune'), fond = null, fondNom = '', essai = 0;
  if (!AMB[ambiance]) ambiance = 'aucune';
  var cache = false, cacheT = 0;               // sous le voile, le dessin ne se peint plus (batterie)
  var sombre = window.MDO_SOMBRE && el.yeux ? window.MDO_SOMBRE({cle: 'resp_yeux', bouton: el.yeux, delai: 4,
    actif: function () { return etat === 'cours'; },
    quand: function (c) {
      clearTimeout(cacheT);
      if (c) cacheT = setTimeout(function () { cache = true; }, 2600); else { cache = false; animer(); }
    }}) : null;
  function yeux() { return !!(sombre && sombre.on()); }
  function sonore() { return mode !== 'aucun' || yeux(); }   // les yeux fermés, une note marque chaque temps

  /* ---------- le rythme ---------- */
  function secondes(t) { return (t.v && t.v[vitesse]) || t.phases.map(function (p) { return p[1]; }); }   // les temps à la vitesse choisie
  function cycleMs(t) { return secondes(t).reduce(function (a, b) { return a + Math.round(b * 1000); }, 0); }
  /* Ajoute n cycles de t à la séance. « de » et « a » : l'air dans les poumons au début et à la fin du temps (0 à 1). */
  function ajouter(t, n) {
    var s = secondes(t), c, x;
    for (c = 0; c < n; c++) {
      t.phases.forEach(function (p, i) {
        var de = etapes.length ? etapes[etapes.length - 1].a : 0, a = t.niveaux ? t.niveaux[i] : p[0] === 'inspire' || p[0] === 'encore' ? 1 : p[0] === 'expire' ? 0 : de;
        x = {nom: p[0], ms: Math.round(s[i] * 1000), debut: totalMs, de: de, a: a, c: nCycles, i: i, cote: (t.cotes && t.cotes[i]) || '', sous: (t.sous && t.sous[i]) || ''};
        etapes.push(x); totalMs += x.ms;
      });
      nCycles++;
    }
  }
  /* La séance : n cycles de la technique, puis m cycles de sa suite (4-7-8 de 10 à 20 minutes : un souffle sans rétention). */
  function composer(n, m) { etapes = []; totalMs = 0; nCycles = 0; ajouter(TECH[tech], n); if (m && TECH[tech].puis) ajouter(TECH[tech].puis, m); }
  function compte(c) { return (c.cv && c.cv[vitesse]) || c.c; }
  function preparer() { var c = TECH[tech].choix[choix]; composer(compte(c), c.p ? c.p[vitesse] : 0); }
  /* Temps écoulé depuis le départ, pauses déduites. Deux horloges :
     - l'horloge monotone (performance.now) donne le rythme : elle avance toujours à la même allure, même si l'heure du
       système est réglée pendant l'exercice (synchronisation automatique, changement à la main) ;
     - l'heure du système (Date.now) sert de témoin : sur un téléphone verrouillé ou un ordinateur en veille, l'horloge
       monotone s'arrête alors que l'heure continue. Plus de 2 s d'écart entre les deux = l'appareil a dormi : l'écart est
       rattrapé, l'exercice a continué pendant ce temps (comme pour un onglet resté à l'arrière-plan). */
  function tic() { return window.performance && performance.now ? performance.now() : Date.now(); }
  function caler() { base = acquis; mono0 = tic(); mur0 = Date.now(); sommeil = 0; }
  function ecoule() {
    if (etat !== 'cours') return acquis;
    var m = tic() - mono0, mur = Date.now() - mur0;
    if (mur - (m + sommeil) > SOMMEIL) sommeil = mur - m;
    var e = base + m + sommeil;
    if (e > acquis) acquis = e;
    return acquis;
  }
  /* Le temps en cours : k = rang dans la séance, x = le temps, dans = ms depuis son début. */
  function position(e) {
    if (e > totalMs - 1) e = totalMs - 1;
    if (e < 0) e = 0;
    var b = 0, h = etapes.length - 1, m;
    while (b < h) { m = (b + h + 1) >> 1; if (etapes[m].debut <= e) b = m; else h = m - 1; }
    return {k: b, x: etapes[b], dans: e - etapes[b].debut};
  }
  function horloge(ms) {
    var s = Math.max(0, Math.ceil(ms / 1000)), r = s % 60;
    return Math.floor(s / 60) + ':' + (r < 10 ? '0' : '') + r;
  }
  function doux(f) { return 0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, Math.max(0, f))); }

  /* ---------- l'affichage ---------- */
  function ecrire(cle, noeud, texte) { if (vu[cle] !== texte) { vu[cle] = texte; noeud.textContent = texte; } }
  function style(cle, noeud, prop, valeur) { if (vu[cle] !== valeur) { vu[cle] = valeur; noeud.style[prop] = valeur; } }
  function attribut(cle, noeud, nom, valeur) { if (vu[cle] !== valeur) { vu[cle] = valeur; noeud.setAttribute(nom, valeur); } }
  function dire(texte) { ecrire('dire', el.dire, texte); }
  function afficher() {
    var e = ecoule();
    if (etat === 'cours' && e >= totalMs) { finir(); return; }
    var p = position(e), ph = p.x, sec = Math.ceil((ph.ms - p.dans) / 1000);
    var actif = etat === 'cours' || etat === 'pause';
    // le mot et le décompte (quand la voix guide, la zone des lecteurs d'écran ne répète pas chaque temps)
    if (etat === 'cours') {
      ecrire('mot', el.mot, T.phases[ph.nom]);
      if (!voix()) dire(T.phases[ph.nom] + (ph.cote ? ' ' + T.cotes[ph.cote] : ''));
    } else if (etat === 'pause') ecrire('mot', el.mot, T.en_pause);
    else ecrire('mot', el.mot, etat === 'fin' ? '✦' : T.pret);
    ecrire('compte', el.compte, etat === 'cours' ? String(sec) : '');   // 26-12 : en pause, « En pause » seul (« En pause 2 » ne voulait rien dire)
    if (el.sous) ecrire('sous', el.sous, etat === 'cours' ? ph.sous : '');                 // 18-12 : « narine gauche », « par la bouche »
    if (el.nez && ph.cote) {                                                                // 18-12 : respiration alternée, le petit nez
      attribut('cote', el.nez, 'data-cote', ph.cote); attribut('sens', el.nez, 'data-sens', ph.nom === 'expire' ? 'out' : 'in');
    }
    // barre de la phase (mouvement réduit) : un palier par seconde
    style('phase', el.phase, 'width', actif ? Math.round(100 * Math.min(1, (Math.floor(p.dans / 1000) + 1) / (ph.ms / 1000))) + '%' : '0');
    // temps restant, cycle, avancement de la séance (une fois par seconde)
    var reste = etat === 'fin' ? 0 : totalMs - e;
    ecrire('restant', el.restant, horloge(reste));
    ecrire('cycle', el.cycle, T.cycle.replace('{i}', String(ph.c + 1)).replace('{n}', String(nCycles)));
    style('total', el.total, 'width', (etat === 'fin' ? 100 : Math.floor(e / 1000) * 1000 / totalMs * 100).toFixed(2) + '%');
    if (etat === 'cours') planifier();
  }
  function boutons() {
    racine.setAttribute('data-etat', etat);
    el.go.textContent = etat === 'cours' ? T.pause : etat === 'pause' ? T.reprendre : T.demarrer;
    el.go.hidden = etat === 'fin';
    el.re.hidden = etat === 'repos';
    el.son.hidden = etat === 'fin';
    el.fin.hidden = etat !== 'fin';
    if (el.plus) el.plus.hidden = etat === 'fin';
    if (sombre) { if (etat === 'fin') sombre.fin(); else sombre.maj(); }
  }
  /* ---------- le dessin : la femme respire ---------- */
  /* Sa boucle d'images est à part : elle relit la même horloge que les textes (aucun décalage possible), tourne aussi au
     repos (elle respire doucement en attendant) et s'arrête quand le dessin n'est plus à l'écran. */
  var femme = null, peint = 0, tPeint = 0, tVie = 0, Ld = 0.4, Lu = 0.3, Ve = 0, visible = true;
  function peindre(now) {
    peint = 0;
    if (!femme || !femme.ok || calme()) return;
    var t = now / 1000, dt = tPeint ? Math.min(0.1, t - tPeint) : 0.016, cible, lueur, ruban = null, vie = 1;
    tPeint = t;
    if (etat === 'cours' || etat === 'pause') {
      var p = position(ecoule()), ph = p.x, f = p.dans / ph.ms;
      cible = ph.de + (ph.a - ph.de) * doux(f);
      if (etat === 'cours') {
        if (ph.nom === 'expire') ruban = {sens: 1, f: f}; else if (ph.nom === 'inspire' || ph.nom === 'encore') ruban = {sens: -1, f: f};
      }
      lueur = ph.nom === 'retiens' ? 1 : ph.nom === 'pause' ? 0.5 : 0.18 + 0.3 * cible;
      if (ph.nom === 'retiens' || ph.nom === 'pause') vie = 0.12;          // poumons tenus : presque plus rien ne bouge
    } else { cible = 0.4 + 0.13 * Math.sin(t * 6.2832 / 9); lueur = 0.3; }
    Ld += (cible - Ld) * (1 - Math.exp(-dt / (etat === 'cours' ? 0.05 : 0.6)));
    Lu += (lueur - Lu) * (1 - Math.exp(-dt / 0.45));
    Ve += ((TECH[tech].ventre ? 1 : 0) - Ve) * (1 - Math.exp(-dt / 0.6));   // 18-12 : respiration abdominale, le ventre plutôt que les épaules
    tVie += dt * vie;
    femme.dessine({L: Ld, t: tVie, ruban: ruban, ventre: Ve < 0.01 ? 0 : Ve});
    el.lueur.style.opacity = Lu.toFixed(3);
    if (visible && !document.hidden && !cache) peint = requestAnimationFrame(peindre);
  }
  function animer() {
    var ok = !!(femme && femme.ok) && !calme();
    if (ok && !peint) { tPeint = 0; peindre(tic()); }      // une première image tout de suite : la toile n'est jamais montrée vide
    racine.classList.toggle('resp-gl', ok);
    if (!ok) el.lueur.style.opacity = '';
  }
  if (window.MDFemme && C.femme) {
    try { femme = window.MDFemme({cv: el.cv, img: el.femme, atlas: C.femme.atlas, geo: C.femme.geo, pret: animer, perdu: animer}); } catch (e) { femme = null; }
    if (femme) {
      if ('ResizeObserver' in window) new ResizeObserver(function () { femme.taille(); }).observe(el.cv);
      else window.addEventListener('resize', function () { femme.taille(); });
      if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; animer(); }).observe(el.scene);
    }
  }

  /* Deux réveils pendant l'exercice : l'image suivante (textes à l'heure) et, en secours, une minuterie vers la prochaine
     seconde (un onglet à l'arrière-plan n'a plus d'images). Les deux ne font que relire l'horloge. */
  function tourner() {
    image = 0;
    if (etat !== 'cours') return;
    afficher();
    if (etat === 'cours' && !document.hidden) image = requestAnimationFrame(tourner);
  }
  function veiller() {
    reveil = 0;
    if (etat !== 'cours') return;
    afficher();
    if (etat === 'cours') reveil = setTimeout(veiller, 1000 - (ecoule() % 1000) + 3);
  }
  function lancer() {
    if (!image && !document.hidden) image = requestAnimationFrame(tourner);
    if (!reveil) reveil = setTimeout(veiller, 1000 - (ecoule() % 1000) + 3);
  }
  function arreter() {
    if (image) cancelAnimationFrame(image);
    if (reveil) clearTimeout(reveil);
    image = 0; reveil = 0;
  }

  /* ---------- les états ---------- */
  function mesurer(etape) {
    try {
      if (window.gtag) window.gtag('event', 'outil_respiration', {technique: tech, etape: etape, duree: Math.round(totalMs / 1000)});
    } catch (e) {}
  }
  function demarrer() {
    if ((etat === 'cours' || etat === 'pause') && ecoule() >= 60000) noteJour();   // « Recommencer » après une minute : le jour compte
    arreter(); taire(true);
    preparer();
    vu = {};
    acquis = 0; caler(); etat = 'cours'; prochain = 0;
    boutons();
    mesurer('debut');
    if (sonore()) debloquer();             // dans le clic : l'iPhone n'ouvre le son qu'ainsi
    fondPart();                            // l'ambiance aussi
    if (el.rapP) el.rapP.textContent = '';
    verrouiller();
    afficher();                            // programme aussitôt le son de la première phase
    lancer();
    montrer();
  }
  function pause() {
    if (etat !== 'cours') return;
    ecoule();
    etat = 'pause';
    arreter(); taire(false); liberer();
    if (fond) fond.volume(0);              // l'ambiance se tait, elle revient à la reprise
    boutons(); afficher();
    dire(T.dire_pause);
  }
  function reprendre() {
    if (etat !== 'pause') return;
    caler(); etat = 'cours';
    var p = position(acquis);
    prochain = p.k + 1;
    if (sonore() && debloquer()) { taire(true); maintenant(p.k, p.x.ms - p.dans); }   // on sait tout de suite où l'on en est
    fondPart();
    boutons();
    verrouiller();
    afficher();
    lancer();
  }
  function finir() {
    var dedans = racine.contains(document.activeElement);
    etat = 'fin'; acquis = totalMs;
    arreter(); liberer();
    // 12-12 (revue B3) : ce qui n'est pas encore parti ne partira plus. L'accord final reste s'il part à l'heure, son en marche.
    if (audio && audio.state === 'running') taire(false, 0.35); else toutTaire();
    fondStop(6);                           // l'ambiance s'éteint doucement
    var n = noteJour();
    if (el.suite && T.suite) { el.suite.textContent = n >= 2 ? T.suite.replace('{n}', String(n)) : ''; el.suite.hidden = n < 2; }
    boutons(); afficher();
    dire(T.dire_fin);
    mesurer('fin');
    // le message de fin : il reçoit le focus si l'on était dans l'outil, et il est amené à l'écran si l'outil s'y trouve
    if (dedans) { try { el.fin.focus({preventScroll: true}); } catch (e) { el.fin.focus(); } }
    try {
      var r = racine.getBoundingClientRect(), h = window.innerHeight || document.documentElement.clientHeight;
      if (r.bottom > 0 && r.top < h) el.fin.scrollIntoView({behavior: calme() ? 'auto' : 'smooth', block: 'nearest'});
    } catch (e) {}
  }
  function repos() {
    if ((etat === 'cours' || etat === 'pause') && ecoule() >= 60000) noteJour();   // arrêté après une minute : le jour compte
    fondStop(1.5);
    arreter(); taire(true); liberer();
    etat = 'repos'; acquis = 0;
    preparer();
    vu = {};
    boutons(); afficher();
    dire('');
  }
  /* Au départ, tout ce qui sert pendant l'exercice doit être à l'écran, sous l'en-tête collant du site : les boutons, le
     cercle, le temps restant et le son, et la vitesse quand tout tient. Le bloc est centré s'il tient dans la fenêtre,
     sinon calé sous l'en-tête. */
  function montrer() {
    try {
      var h = window.innerHeight || document.documentElement.clientHeight, entete = 68;
      var a = el.scene.getBoundingClientRect(), b = el.go.getBoundingClientRect(), c = el.son.getBoundingClientRect();
      var haut = Math.min(a.top, b.top), bas = Math.max(a.bottom, c.bottom), libre = h - entete;
      var v = el.vit ? el.vit.getBoundingClientRect() : null;   // la vitesse aussi, si tout tient : elle change en cours de route
      if (v && v.height && bas - Math.min(haut, v.top) <= libre) haut = Math.min(haut, v.top);
      if (haut >= entete && bas <= h) return;
      var cible = bas - haut <= libre ? entete + (libre - (bas - haut)) / 2 : entete + 6;
      if ('scrollBehavior' in document.documentElement.style) window.scrollBy({top: haut - cible, behavior: calme() ? 'auto' : 'smooth'});
      else window.scrollBy(0, haut - cible);
    } catch (e) {}
  }

  /* ---------- technique et durée ---------- */
  function dessinerChoix() {
    var h = '';
    TECH[tech].choix.forEach(function (c, i) {
      h += '<input type="radio" name="resp-duree" id="resp-d-' + i + '" value="' + i + '"' + (i === choix ? ' checked' : '') + '><label for="resp-d-' + i + '"></label>';
    });
    el.duree.innerHTML = h;
    var l = el.duree.querySelectorAll('label');
    TECH[tech].choix.forEach(function (c, i) { l[i].textContent = c.t; });
  }
  function choisir(nom, retenir, rang) {
    if (!TECH[nom]) return;
    tech = nom; choix = rang >= 0 ? rang : TECH[nom].defaut;
    marque('data-nez', TECH[nom].cotes); marque('data-sous', TECH[nom].sous);   // 18-12
    var r = document.getElementById('resp-t-' + nom);
    if (r) r.checked = true;
    dessinerChoix();
    ecrireRythme();
    ecrireGeste();
    repos();
    precharger(true);
    if (retenir) { try { localStorage.setItem(CLE, nom); } catch (e) {} }
  }

  /* Le rythme en mots, à la vitesse choisie : « Inspire 6 s », « Expire 6 s » (« 8,5 s » : virgule de la langue). */
  function ecrireRythme() {
    var t = TECH[tech], s = secondes(t);
    el.rythme.textContent = '';
    t.phases.forEach(function (p, i) {
      if (t.cotes && i >= t.phases.length / 2) return;      // alternée : les deux côtés ont le même rythme, une seule ligne suffit
      var x = document.createElement('span');
      x.textContent = T.phases[p[0]] + '\u00a0' + String(s[i]).replace('.', C.decimale || ',') + '\u00a0s';
      el.rythme.appendChild(x);
    });
  }
  function marque(nom, oui) { if (oui) racine.setAttribute(nom, ''); else racine.removeAttribute(nom); }
  /* Ce qu'il faut faire, en une ou deux phrases. 4-7-8 de 10 à 20 minutes : la phrase dit ce qui suit les huit cycles. */
  function ecrireGeste() {
    var t = TECH[tech], c = t.choix[choix];
    if (el.geste) el.geste.textContent = (c.p && t.puis ? t.puis.geste : t.geste) || '';
    if (el.nom) el.nom.textContent = t.nom;   // 18-12 (soir) : le nom de la respiration choisie, sous la femme
  }
  /* La vitesse, gardée pour la prochaine visite. Au repos ou à la fin : le nouveau rythme est prêt. Pendant l'exercice (ou
     en pause) : même cycle, même phase, même part déjà faite de la phase, sur le nouveau rythme. Une durée en minutes
     garde son temps restant (au cycle entier le plus proche) ; un nombre de cycles (4-7-8) reste ce nombre.
     L'exercice ne finit jamais avant la fin du cycle en cours. */
  function changerVitesse(v) {
    if (VITS.indexOf(v) < 0 || v === vitesse) return;
    var avant = null;
    if (etat === 'cours' || etat === 'pause') {
      var e = ecoule(), p = position(e);
      avant = {k: p.k, c: p.x.c, f: p.dans / p.x.ms, reste: totalMs - e};
    }
    vitesse = v;
    try { localStorage.setItem(CLE_VIT, v); } catch (er) {}
    ecrireRythme();
    if (!avant) { repos(); return; }
    var t = TECH[tech], ch = t.choix[choix], n = compte(ch), m = ch.p ? ch.p[v] : 0;
    if (ch.p) {                                // deux rythmes : la première partie garde ses cycles, la suite s'ajuste
      composer(n, Math.max(m, avant.c + 1 - n)); caleSur(avant);
      m = Math.max(1, avant.c + 1 - n, Math.round((acquis + avant.reste - n * cycleMs(t)) / cycleMs(t.puis)));
    } else if (ch.min) {
      composer(Math.max(n, avant.c + 1), 0); caleSur(avant);
      n = Math.max(avant.c + 1, Math.round((acquis + avant.reste) / cycleMs(t)));
    }
    composer(n, m); caleSur(avant);
    if (etat === 'cours') {
      caler();                                 // l'horloge repart de ce point du nouveau rythme
      taire(false);                            // les sons prévus sur l'ancien rythme sont retirés, le mot en cours finit
      prochain = avant.k + 1;
    }
    var d = vu.dire; vu = {}; vu.dire = d;     // tout est réécrit, sauf ce que lit le lecteur d'écran
    afficher();
  }
  function caleSur(x) { acquis = etapes[x.k].debut + x.f * etapes[x.k].ms; }   // même temps de la séance, même part déjà faite
  function cocherVitesse() {
    var r = document.getElementById('resp-v-' + vitesse);
    if (r) r.checked = true;
  }

  /* ---------- le son : voix (par défaut), note douce ou silence ---------- */
  function voix() { return mode === 'voix' && !!V; }
  function reveillerSon() {
    if (!audio) {
      var A = window.AudioContext || window.webkitAudioContext;
      if (!A) return null;
      try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) {}   // iPhone : le son passe même en mode silencieux
      try {
        audio = new A();
        sortie = audio.createGain();
        sortie.gain.value = 0.9;
        sortie.connect(audio.destination);
      } catch (e) { audio = null; return null; }
      if (M && M.suit) M.suit(audio);      // 12-12 (B3) : commun.js voit quand son horloge s'arrête et repart
    }
    try { if (audio.state !== 'running') audio.resume(); } catch (e) {}
    return audio;
  }
  /* À appeler dans un geste (clic) : ouvre le son (un instant de silence joué, comme le veut l'iPhone) et décode la voix. */
  function debloquer() {
    var a = reveillerSon();
    if (!a) return null;
    gesteA = tic();
    try { var b = a.createBuffer(1, 1, 22050), s = a.createBufferSource(); s.buffer = b; s.connect(a.destination); s.start(0); } catch (e) {}
    if (voix()) V.prepare(a, consignesUtiles());
    return a;
  }
  /* Les quatre consignes de toujours, et celles que demande la respiration choisie (18-12 : encore, gauche, droite). */
  function consignesUtiles() {
    var l = ['inspire', 'retiens', 'expire', 'relache'], t = TECH[tech];
    if (t.phases.some(function (p) { return p[0] === 'encore'; })) l.push('encore');
    if (t.cotes) l.push('gauche', 'droite');
    return l;
  }
  var calmeVenu = false;                       // la page est au calme (ou l'outil touché) : les consignes d'une nouvelle technique se chargent aussitôt
  function precharger(suite) { if (suite === true && !calmeVenu) return; calmeVenu = true; if (voix()) V.charge(null, consignesUtiles()); }      // les quatre consignes, décodées sans rien jouer (page au calme, premier geste)
  /* Heure de l'horloge audio où un son s'entend dans « dans » ms (latence de sortie comprise quand le navigateur la donne). */
  function heure(dans) { return V ? V.heure(audio, tic() + dans) : audio.currentTime + Math.max(0, dans) / 1000; }
  /* 18-12, respiration alternée : le son passe un peu du côté de la narine (casque ou écouteurs). Sans StereoPanner : au centre. */
  var bords = {};
  function vers(cote) {
    if (!cote || !audio.createStereoPanner) return sortie;
    if (!bords[cote]) { bords[cote] = audio.createStereoPanner(); bords[cote].pan.value = cote === 'g' ? -0.6 : 0.6; bords[cote].connect(sortie); }
    return bords[cote];
  }
  /* Une note de bol, très douce : une sinusoïde et son octave, attaque de 40 ms, extinction lente. « quand » : heure audio. */
  function note(hz, quand, force, duree, cote) {
    var a = audio;
    if (!a) return;
    try {
      var t = Math.max(quand, a.currentTime + 0.005), d = duree || 1.7, f = force || 0.075;
      var g = a.createGain();
      g.gain.setValueAtTime(0.0001, t);
      g.gain.linearRampToValueAtTime(f, t + 0.04);
      g.gain.exponentialRampToValueAtTime(0.0001, t + d);
      g.connect(vers(cote));
      var sources = [[hz, 1], [hz * 2, 0.22]].map(function (h) {
        var o = a.createOscillator(), v = a.createGain();
        o.type = 'sine'; o.frequency.value = h[0]; v.gain.value = h[1];
        o.connect(v); v.connect(g);
        o.start(t); o.stop(t + d + 0.05);
        return o;
      });
      prevus.push({t: t, fin: t + d + 0.05, stop: function () { try { g.disconnect(); sources.forEach(function (o) { o.stop(); }); } catch (e) {} }});
    } catch (e) {}
  }
  /* La consigne d'un temps : « Puis relâche » après une rétention ; poumons vides (respiration carrée), « Maintiens ». Une
     rétention de moins de 2 s ne se dit pas (2-1-4-1) : rien à cet instant, et l'expiration se dit « Expire ». */
  function retenue(x) { return x.nom === 'retiens' || x.nom === 'pause'; }
  function breve(x) { return retenue(x) && x.ms < 2000; }
  function consigne(k) {
    var x = etapes[k], av = etapes[k - 1];
    if (breve(x)) return '';
    if (x.nom === 'pause') return 'retiens';
    if (x.nom === 'expire' && av && av.nom === 'retiens' && !breve(av)) return 'relache';
    return x.nom;
  }
  /* Dit le temps k entre « a » et « b » (heures audio) : sa consigne, puis sa narine (« Inspire. À gauche. »). */
  function dit(k, a, b) {
    var x = etapes[k], nom = consigne(k), h = V.dit(audio, nom, a, b, 1, vers(x.cote));
    if (!h) return false;
    prevus.push(h);
    if (x.cote) {
      var g = V.dit(audio, x.cote === 'g' ? 'gauche' : 'droite', a + (V.parole(nom) || 1) + 0.12, b, 1, vers(x.cote));
      if (g) prevus.push(g);
    }
    return true;
  }
  /* Le son du temps k, qui commence dans « dans » ms : sa consigne (bornée à ce temps) ou sa note.
     Une consigne introuvable (fichier qui ne se charge pas) laisse la place à la note. */
  function sonner(k, dans) {
    var x = etapes[k], nom = consigne(k);
    if (voix() && !nom) { if (yeux()) note(NOTES[x.nom], heure(dans), 0.045, 0, x.cote); return; }
    if (voix() && V.etat(nom) !== 'echec' && dit(k, heure(dans), heure(dans + x.ms))) {
      if (yeux()) note(NOTES[x.nom], heure(dans), 0.045, 0, x.cote);                 // yeux fermés : la note, plus bas
      return;
    }
    note(NOTES[x.nom], heure(dans), 0, 0, x.cote);
  }
  /* Tout de suite (reprise, son changé en cours d'exercice) : le temps en cours, s'il lui en reste assez. */
  function maintenant(k, reste) {
    var x = etapes[k];
    if (voix()) { if (consigne(k)) dit(k, heure(0), heure(reste)); if (yeux()) note(NOTES[x.nom], heure(0), 0.045, 0, x.cote); }
    else note(NOTES[x.nom], heure(0), 0, 0, x.cote);
  }
  /* Les sons des phases qui commencent dans les 1,5 s (70 s quand l'onglet est caché : ses minuteries ralentissent) sont
     programmés sur l'horloge audio : chacun part pile au début de sa phase, même si l'affichage prend du retard. */
  function planifier() {
    if (etat !== 'cours' || !sonore() || !audio) return;
    // 12-12 (revue B3) : horloge audio arrêtée (app en pause, téléphone verrouillé) : rien n'est programmé, sinon tout partirait
    // d'un coup au retour (recaler s'en charge). Avant son tout premier départ, ou juste après un geste, elle repart : on programme.
    if (audio.state !== 'running' && audio.currentTime > 0 && tic() - gesteA > 1500) return;
    var e = ecoule(), total = etapes.length, avance = document.hidden ? 70000 : 1500, garde = 0;
    while (prochain <= total && garde++ < 800) {
      var debut = prochain < total ? etapes[prochain].debut : totalMs;
      if (debut > e + avance) break;
      var dans = debut - e;
      if (prochain === total) {                       // la fin : un accord qui s'éteint lentement
        var q = heure(dans);
        note(329.63, q, 0.05, 3); note(440, q, 0.05, 3); note(659.25, q + 0.18, 0.035, 3);
      } else if (dans > -250) sonner(prochain, dans);
      prochain++;
    }
  }
  /* Les sons programmés mais pas encore partis sont retirés (pause, arrêt, son changé), comme une consigne qui attend
     encore son fichier. Ceux qui jouent finissent seuls, sauf avec « coupe » (départ, reprise, technique ou son changé) :
     une voix en cours s'éteint alors en 40 ms. */
  function taire(coupe, marge) {          // marge (12-12) : un son qui part dans moins de « marge » s est gardé
    if (!audio) { prevus = []; return; }
    var m = audio.currentTime, a = marge || 0.01;
    prevus = prevus.filter(function (x) {
      if (x.t > m + a || (x.nom && (coupe || !x.src))) { x.stop(); return false; }
      return x.fin > m;
    });
  }
  function toutTaire() { prevus.forEach(function (x) { x.stop(); }); prevus = []; }   // 12-12 (B3) : tout, même ce qui joue
  /* 12-12 (revue B3) : au retour (app qui reprend la main, onglet rendu, son qui repart), les sons se recalent sur l'horloge
     réelle. Si l'horloge audio a perdu du temps (x.tard), tout ce qui était programmé partirait en retard : tout est retiré,
     même la voix en cours. Un son dépassé de plus de 250 ms est abandonné. Un exercice fini ne sonne plus. */
  function recaler(x) {
    if (x.tard) toutTaire();
    if (etat !== 'cours' || !audio || !sonore()) return;
    if (ecoule() >= totalMs) { afficher(); return; }   // fini pendant l'absence : la fin, sans un son
    if (!x.marche) return;                             // le son n'a pas encore repris : un nouvel appel suivra
    if (x.tard || x.cause === 'visible') {
      if (!x.tard) taire(false);                       // onglet rendu : les sons à venir sont reprogrammés, ceux qui jouent finissent
      var p = position(ecoule());
      prochain = p.k + (x.tard ? 0 : 1);   // après une coupure : la phase en cours, si elle vient de commencer
    }
    planifier();
  }
  if (M && M.surReprise) M.surReprise(recaler, function () { return audio; });
  /* Le choix du son (voix, note douce, silence), gardé pour la prochaine visite. En cours d'exercice, le nouveau son
     prend la phase en cours ; au repos, on l'entend une fois (« Inspire » ou sa note) pour savoir à quoi s'attendre. */
  function changerSon(m) {
    if (MODES.indexOf(m) < 0 || m === mode) return;
    mode = m;
    try { localStorage.setItem(CLE_SON, m); } catch (e) {}
    taire(true);
    vu.dire = null;
    if (!sonore()) return;                 // Silence, sauf les yeux fermés : la note continue
    var a = debloquer();
    if (!a) return;
    if (etat === 'cours') {
      var p = position(ecoule());
      prochain = p.k + 1;
      maintenant(p.k, p.x.ms - p.dans);
      planifier();
    } else if (etat !== 'fin' && m !== 'aucun') {
      if (voix()) { var h = V.dit(a, 'inspire', heure(0), a.currentTime + 6, 1, null, 3); if (h) prevus.push(h); }
      else note(NOTES.inspire, heure(0));
    }
  }
  function cocherSon() {
    var r = document.getElementById('resp-s-' + mode);
    if (r) r.checked = true;
  }

  /* ---------- tour 2 (12-12) : ambiance, jours d'affilée, rappels ---------- */
  /* L'ambiance passe par window.MDO.boucle (commun.js) : à lancer dans un geste (Démarrer, Reprendre, choix), iOS n'ouvre
     le son qu'ainsi. Pendant l'exercice, un autre choix remplace la boucle en fondu ; au repos, on l'entend 4 s. */
  function fondPart() {
    clearTimeout(essai);
    if (!M || !AMB[ambiance]) { fondStop(1.5); return; }
    M.debloque();
    if (fond && fondNom === ambiance) { fond.volume(AMB[ambiance][1]); return; }
    fondStop(1.5);
    fond = M.boucle(AMB[ambiance][0], AMB[ambiance][1]); fondNom = ambiance;
  }
  function fondStop(f) {
    clearTimeout(essai);
    if (fond) { fond.stop(f); fond = null; fondNom = ''; }
  }
  function changerAmbiance(a) {
    if (a !== 'aucune' && !AMB[a]) return;
    ambiance = a; sauve('resp_ambiance', a);
    if (etat === 'cours') { fondPart(); return; }
    if (etat === 'pause') { if (fondNom !== a) fondStop(1.5); return; }   // la nouvelle part à la reprise
    fondStop(0.8);
    if (!M || !AMB[a]) return;
    M.debloque();
    fond = M.boucle(AMB[a][0], AMB[a][1]); fondNom = a;
    essai = setTimeout(function () { if (etat !== 'cours') fondStop(1.2); }, 4000);
  }
  /* Jours d'affilée : une séance finie, ou arrêtée après une minute, note le jour (400 jours au plus). */
  function jour(d) { return d.getFullYear() + '-' + (d.getMonth() < 9 ? '0' : '') + (d.getMonth() + 1) + '-' + (d.getDate() < 10 ? '0' : '') + d.getDate(); }
  function noteJour() {
    var J = relit('resp_jours', []), d = new Date(), n = 0;
    if (!Array.isArray(J)) J = [];
    if (J.indexOf(jour(d)) < 0) J.push(jour(d));
    J = J.slice(-400); sauve('resp_jours', J);
    while (J.indexOf(jour(d)) >= 0) { n++; d.setDate(d.getDate() - 1); }
    return n;
  }
  /* « Trois rappels par jour », matin, midi et soir (C.rappels, minutes depuis minuit) : un fichier
     d'agenda fait ici (assets/outils/rappel.js) ; le lien rouvre la même technique et la même durée. Rien n'est envoyé. */
  function rappeler() {
    var R = window.MDO_RAPPEL, H = C.rappels || [];
    if (!R || H.length < 3) return;
    var m = Math.max(1, Math.round(totalMs / 60000));
    R.ics({min: H, duree: m, titre: T.rappel_titre.replace('{nom}', TECH[tech].nom).replace('{m}', String(m)), texte: T.rappel_desc,
      fichier: T.rappel_fichier, url: location.origin + location.pathname + '#' + tech + '-' + codeDuree(TECH[tech].choix[choix])});
    if (!el.rapP) return;
    el.rapP.textContent = '';
    setTimeout(function () { el.rapP.textContent = T.rappel_ok.replace('{h1}', R.heure(H[0])).replace('{h2}', R.heure(H[1])).replace('{h3}', R.heure(H[2])); }, 60);
  }

  /* ---------- l'écran reste allumé ---------- */
  function verrouiller() {
    if (!('wakeLock' in navigator) || verrou || verrouDemande || document.visibilityState !== 'visible') return;
    try {
      verrouDemande = true;
      navigator.wakeLock.request('screen').then(function (v) {
        verrouDemande = false;
        if (etat !== 'cours') { v.release().catch(function () {}); return; }
        verrou = v;
        v.addEventListener('release', function () { if (verrou === v) verrou = null; });
      }).catch(function () { verrouDemande = false; });
    } catch (e) { verrouDemande = false; }
  }
  function liberer() {
    var v = verrou;
    verrou = null;
    if (v) { try { v.release().catch(function () {}); } catch (e) {} }
  }

  /* ---------- les gestes ---------- */
  el.go.addEventListener('click', function () {
    if (etat === 'cours') pause(); else if (etat === 'pause') reprendre(); else demarrer();
  });
  el.re.addEventListener('click', function () { demarrer(); });
  /* Le choix du son : le clic ouvre le son (iPhone : seulement dans un geste), le changement fait le reste. */
  el.son.addEventListener('click', function (ev) {
    if (ev.target && ev.target.name === 'resp-son' && ev.target.value !== 'aucun') reveillerSon();
  });
  el.son.addEventListener('change', function (ev) {
    if (ev.target && ev.target.name === 'resp-son') changerSon(ev.target.value);
  });
  if (el.amb) el.amb.addEventListener('change', function (ev) {
    if (ev.target && ev.target.name === 'resp-amb') changerAmbiance(ev.target.value);
  });
  /* Yeux fermés cochés ou décochés pendant l'exercice : les notes suivent dès la phase suivante. */
  if (el.yeux) el.yeux.addEventListener('change', function () {
    if (etat !== 'cours') return;
    if (yeux() && !debloquer()) return;
    if (!audio) return;
    taire(false);
    var p = position(ecoule());
    prochain = p.k + 1;
    planifier();
  });
  if (el.rap) { if (!window.MDO_RAPPEL) el.rap.hidden = true; el.rap.addEventListener('click', rappeler); }
  /* Les consignes sont prêtes avant le premier clic : chargées quand la page est au calme, ou dès que l'on touche l'outil.
     À la souris, le son s'ouvre dès que le bouton s'enfonce : l'appareil audio a démarré au moment du clic, la première
     consigne part à l'heure (sinon elle a 40 à 50 ms de retard, le temps qu'il démarre). Au doigt, le son ne peut
     s'ouvrir qu'au clic. */
  racine.addEventListener('pointerdown', function (ev) {
    precharger();
    if (ev.pointerType === 'mouse' && sonore() && etat !== 'fin') reveillerSon();
  }, {passive: true});
  racine.addEventListener('keydown', precharger);
  var auCalme = function () { if ('requestIdleCallback' in window) requestIdleCallback(precharger, {timeout: 4000}); else setTimeout(precharger, 1500); };
  if (document.readyState === 'complete') auCalme(); else window.addEventListener('load', auCalme);
  el.tech.addEventListener('change', function (ev) {
    if (ev.target && ev.target.name === 'resp-tech') choisir(ev.target.value, true);
  });
  if (el.vit) el.vit.addEventListener('change', function (ev) {
    if (ev.target && ev.target.name === 'resp-vit') changerVitesse(ev.target.value);
  });
  el.duree.addEventListener('change', function (ev) {
    if (!ev.target || ev.target.name !== 'resp-duree') return;
    var i = parseInt(ev.target.value, 10);
    if (!TECH[tech].choix[i]) return;
    choix = i;
    ecrireGeste();
    repos();
  });
  /* Boutons « Lancer … » du texte de la page : ils règlent l'outil sur la technique et y ramènent. */
  document.addEventListener('click', function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('[data-resp]') : null;
    if (!a) return;
    var nom = a.getAttribute('data-resp');
    if (!TECH[nom]) return;
    ev.preventDefault();
    if (nom !== tech || etat === 'fin') choisir(nom, true);
    try { racine.scrollIntoView({behavior: calme() ? 'auto' : 'smooth', block: 'start'}); } catch (e) { racine.scrollIntoView(); }
    try { el.go.focus({preventScroll: true}); } catch (e) {}
  });
  /* Retour au premier plan : l'affichage rattrape l'horloge d'un coup, l'écran est de nouveau gardé allumé. Les sons à
     venir sont reprogrammés : l'iPhone met en sommeil l'horloge audio d'un téléphone verrouillé, elle a pu prendre du
     retard. À l'arrière-plan, le prochain passage programme d'un coup les 70 s suivantes. */
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) animer();
    if (etat !== 'cours') return;
    if (document.hidden) { planifier(); return; }
    afficher();
    if (etat !== 'cours') return;
    if (audio && sonore()) {
      reveillerSon();                      // 12-12 : le son repart s'il le peut, et commun.js appelle alors recaler()
      if (!(M && M.surReprise)) {
        taire(false);
        var p = position(ecoule());
        prochain = p.k + 1;
        planifier();
      }
    }
    verrouiller();
    lancer();
  });
  if (mq) {
    var change = function () { vu = {}; afficher(); animer(); };
    if (mq.addEventListener) mq.addEventListener('change', change); else if (mq.addListener) mq.addListener(change);
  }

  /* ---------- départ ---------- */
  try { var m = localStorage.getItem(CLE) || localStorage.getItem(AVANT.technique); if (m && TECH[m]) tech = m; } catch (e) {}
  /* 11-12 : une adresse #coherence, #478, #carree, #soupir (liens des outils et du blog) ouvre directement cette technique.
     19-12 : #soupir-1min, #478-4cycles (rappels) l'ouvre sur cette durée ; une durée inconnue laisse celle d'habitude. */
  function codeDuree(c) { return c.min ? c.min + 'min' : c.c + 'cycles'; }
  function lireAdresse() {
    var m = /^#([a-z0-9]+)(?:-(\d+(?:min|cycles)))?$/i.exec(location.hash || ''), t = m && TECH[m[1]], rang = -1;
    if (!t) return null;
    if (m[2]) t.choix.forEach(function (c, i) { if (codeDuree(c) === m[2].toLowerCase()) rang = i; });
    return {nom: m[1], rang: rang};
  }
  var ha = lireAdresse();
  if (ha) tech = ha.nom;
  choisir(tech, false, ha ? ha.rang : -1);
  cocherSon();
  cocherVitesse();
  /* 19-12 : texte agrandi au maximum : si les trois colonnes des techniques débordent de la carte, elles passent à deux. */
  function ranger() { el.tech.classList.remove('deux'); if (el.tech.scrollWidth > el.tech.clientWidth + 1) el.tech.classList.add('deux'); }
  if (el.tech) { ranger(); window.addEventListener('resize', ranger); if (document.fonts && document.fonts.ready) document.fonts.ready.then(ranger); }
  // le décompte a sa propre graisse : lue dès l'ouverture, sinon le premier chiffre s'écrit un instant dans une autre police
  if (document.fonts && document.fonts.load) document.fonts.load('500 44px "Cormorant Garamond"', '0').catch(function () {});
  var ra = document.getElementById('resp-a-' + ambiance); if (ra) ra.checked = true;   // tour 2 (12-12)
  window.addEventListener('hashchange', function () {
    var x = lireAdresse();
    if (x && (x.nom !== tech || etat === 'fin' || (x.rang >= 0 && x.rang !== choix && etat === 'repos'))) {
      choisir(x.nom, true, x.rang); try { racine.scrollIntoView({block: 'start'}); } catch (e) {}
    }
  });
})();
