/* Mesure d'audience Google Analytics 4 avec consentement (Consent Mode v2) — bandeau, choix gardé 13 mois,
   lien « Cookies » ajouté au pied de page, événements tel / e-mail / magasins d'applications (liens directs et liens
   internes /app-store/, /google-play/, /app/). Aucune dépendance.
   Réglages sur la balise <script> : data-ads="1" (consentement publicitaire aussi), data-politique (lien « En savoir plus »),
   data-fond, data-texte, data-accent, data-accent-texte (couleurs du site). */
(function () {
  var s = document.currentScript || {getAttribute: function () { return null; }};
  var A = function (k, d) { return s.getAttribute('data-' + k) || d; };
  /* 14-11 : data-ga (identifiant GA4), data-type (type de page), data-cf (jeton Cloudflare Web Analytics : sans cookie, tous
     les visiteurs, chargé sans bandeau), data-clarity (projet Microsoft Clarity : chargé SEULEMENT après « Accepter »). */
  var GA_ID = A('ga', ''), TYPE = A('type', ''), CF = A('cf', ''), CLARITY = A('clarity', '');
  var ADS = A('ads', '0') === '1', DUREE = 395 * 864e5;
  /* Avec Clarity, le choix est redemandé une fois à ceux qui avaient accepté Google Analytics seul ; un refus déjà donné reste valable. */
  var KEY = CLARITY ? 'consent_mesure_v2' : 'consent_mesure_v1', ANCIEN = 'consent_mesure_v1';
  var lang = (document.documentElement.lang || 'fr').slice(0, 2).toLowerCase();
  var TXT = {
    fr: {t: 'Mesure d’audience', p: ADS ? 'Avec ton accord, nous utilisons Google Analytics et Google Ads pour savoir quelles pages t’intéressent et mesurer l’efficacité de nos campagnes. Aucune revente de données.' : CLARITY ? 'Avec ton accord, nous utilisons Google Analytics pour savoir quelles pages sont lues, et Microsoft Clarity pour voir où l’on clique et jusqu’où l’on lit (ce que tu écris reste masqué). Le but : améliorer le site. Aucune publicité, aucune revente de données.' : 'Avec ton accord, nous utilisons Google Analytics pour savoir quelles pages sont lues et améliorer le site. Aucune publicité, aucune revente de données.',
         d: 'Ton choix est gardé 13 mois et modifiable à tout moment via « Cookies » en bas de page.', plus: 'En savoir plus sur les cookies', non: 'Refuser', oui: 'Accepter', lien: 'Cookies',
         moi: 'Tes visites ne sont plus comptées sur cet appareil.', toi: 'Tes visites sont de nouveau comptées sur cet appareil.'},
    en: {t: 'Audience measurement', p: ADS ? 'With your consent, we use Google Analytics and Google Ads to learn which pages interest you and measure our campaigns. Your data is never sold.' : CLARITY ? 'With your consent, we use Google Analytics to learn which pages are read, and Microsoft Clarity to see where people click and how far they read (anything you type stays hidden). The goal: a better site. No ads, your data is never sold.' : 'With your consent, we use Google Analytics to learn which pages are read and improve the site. No ads, your data is never sold.',
         d: 'Your choice is kept for 13 months and can be changed anytime via “Cookies” at the bottom of the page.', plus: 'Learn more about cookies', non: 'Decline', oui: 'Accept', lien: 'Cookies',
         moi: 'Your visits are no longer counted on this device.', toi: 'Your visits are counted again on this device.'},
    es: {t: 'Medición de audiencia', p: ADS ? 'Con tu permiso, usamos Google Analytics y Google Ads para saber qué páginas te interesan y medir nuestras campañas. Nunca vendemos tus datos.' : CLARITY ? 'Con tu permiso, usamos Google Analytics para saber qué páginas se leen, y Microsoft Clarity para ver dónde se hace clic y hasta dónde se lee (lo que escribes queda oculto). El objetivo: mejorar el sitio. Sin publicidad, nunca vendemos tus datos.' : 'Con tu permiso, usamos Google Analytics para saber qué páginas se leen y mejorar el sitio. Sin publicidad, nunca vendemos tus datos.',
         d: 'Tu elección se guarda 13 meses y puedes cambiarla cuando quieras en «Cookies», al pie de la página.', plus: 'Saber más sobre las cookies', non: 'Rechazar', oui: 'Aceptar', lien: 'Cookies',
         moi: 'Tus visitas ya no se cuentan en este dispositivo.', toi: 'Tus visitas vuelven a contarse en este dispositivo.'}
  };
  var T = TXT[lang] || TXT.en;
  /* Visites d'Edouard : ouvrir une page du site avec #ne-pas-compter les exclut sur cet appareil (Google Analytics,
     Cloudflare, Clarity), même si son adresse IP change ; #compter annule. */
  var MOI = false, BASCULE = '';
  try {
    if (location.hash === '#ne-pas-compter') { localStorage.setItem('md_ne_pas_compter', '1'); BASCULE = T.moi; }
    else if (location.hash === '#compter') { localStorage.removeItem('md_ne_pas_compter'); BASCULE = T.toi; }
    MOI = localStorage.getItem('md_ne_pas_compter') === '1';
  } catch (e) {}
  if (MOI && GA_ID) window['ga-disable-' + GA_ID] = true;
  function g() { if (window.gtag) window.gtag.apply(null, arguments); }
  /* 25-12 (Edouard, « MeditaDream Rapport Global » : temps passé et actions AVANT le clic de téléchargement) — mémoire de la visite,
     gardée dans l'onglet (sessionStorage), SEULEMENT après « Accepter » ; repart à zéro après 30 minutes sans activité, comme une visite
     de Google Analytics. Envoyée avec store_click : secondes, temps et pages en tranches, parcours (types de pages), actions. */
  var VISITE = 'md_visite', debutPage = Date.now() - (window.performance && performance.now ? Math.round(performance.now()) : 0), vue = false;
  var RUBRIQUES = {accueil: 'Accueil', accueil_langues: 'Accueil', blog_article: 'Article de blog', blog_index: 'Blog', blog_theme: 'Blog', outil: 'Outil', outils_index: 'Outils',
    technique: 'Technique', fonctionnalite: 'Fonctionnalité', categorie_meditation: 'Méditations', seance: 'Séance', objectif: 'Objectif', monde: 'Monde', formation: 'Formation', entreprise: 'Entreprise', legal: 'Infos légales',
    telechargement: 'Page de téléchargement', erreur_404: 'Page introuvable'};
  var OUTILS = {bodyscan: 'Body scan', sons: 'Sons relaxants', calcsommeil: 'Calculateur de sommeil', chrono: 'Chronomètre', defi7: 'Défi 7 jours', defi14: 'Défi 14 jours', defi21: 'Défi 21 jours',
    defis: 'Défi 30 jours', sphere: 'Bulle de respiration', mandala: 'Mandala', humeur: 'Météo des émotions', minuteur: 'Minuteur', programme: 'Programme de méditation', types: 'Quel type de méditation',
    respiration: 'Respiration guidée', quizchakras: 'Quiz chakras', jacobson: 'Relaxation musculaire', symboles: 'Symboles spirituels', stress: 'Test de stress', test: 'Test méditation', sommeil: 'Test sommeil'};
  /* 01-01-2027 (Edouard : Google Analytics complet, « ne collecter aucune réponse personnelle, donnée de santé, émotion, contenu de journal
     ou information spirituelle ») — PERSO : outils où l'on répond ou écrit quelque chose de personnel : Clarity n'y est jamais chargé.
     SENSIBLES : parmi eux, ceux dont on ne garde que « lancé » et « terminé » (ni durée, ni moment de la journée, ni lien suivi). Le résultat
     d'un questionnaire, l'objectif choisi et les notes ne partent JAMAIS, pour aucun outil. */
  var SUJET = A('sujet', ''), CONTENU = A('contenu', ''), OUTIL = A('outil', '');
  var PERSO = /^(humeur|stress|sommeil|quizchakras|symboles|test|types|programme|defi7|defi14|defi21|defis|chrono)$/, SENSIBLES = /^(humeur|stress|sommeil|quizchakras|symboles)$/;
  var TECHNIQUES = {coherence: 'Cohérence cardiaque', '478': 'Respiration 4-7-8', carree: 'Respiration carrée', abdominale: 'Respiration abdominale', soupir: 'Soupir', alternee: 'Respiration alternée',
    triangle: 'Respiration en triangle', '2141': 'Respiration 2-1-4-1', abeille: 'Respiration de l’abeille'};
  var SONS = {blanc: 'Bruit blanc', rose: 'Bruit rose', brun: 'Bruit brun', pluie: 'Pluie', ocean: 'Océan', riviere: 'Rivière', foret: 'Forêt', oiseaux: 'Oiseaux', nuit: 'Nuit d’été', feu: 'Feu de bois',
    bols: 'Bols chantants', carillons: 'Carillons', monocorde: 'Monocorde', aum: 'Aum', f432: 'Fréquence 432 Hz', f528: 'Fréquence 528 Hz'};
  var STYLES = {joyau: 'Joyau', tibetain: 'Tibétain', rangoli: 'Rangoli', henne: 'Henné', lotus: 'Lotus', etoile: 'Étoile', entrelacs: 'Entrelacs', spirale: 'Spirale', tourbillon: 'Tourbillon', ondes: 'Ondes',
    cristal: 'Cristal', hasard: 'Au hasard'}, MODES = {meditatif: 'Méditatif', transe: 'Transe', dessin: 'Dessin'};
  var THEMES_DEFI = {calme: 'Calme', sommeil: 'Sommeil', gratitude: 'Gratitude', concentration: 'Concentration', confiance: 'Confiance', energie: 'Énergie'};
  /* Le visiteur : date de la première visite, date de la dernière, nombre de visites. Gardé dans son navigateur SEULEMENT après
     « Accepter », effacé s'il refuse. Sert au retour (J1, J7, J30…) et au temps entre deux visites. */
  var VISITEUR = 'md_visiteur';
  function visiteur() { try { var o = JSON.parse(localStorage.getItem(VISITEUR)); if (o && o.p && o.d && o.n) return o; } catch (e) {} return null; }
  function jourNum(t) { var d = new Date(t); return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5); }
  function rangVisite(n) { return n < 2 ? '1. Première visite' : n === 2 ? '2. Deuxième visite' : n < 6 ? '3. De la 3e à la 5e visite' : n < 11 ? '4. De la 6e à la 10e visite' : '5. 11e visite ou plus'; }
  function delai(j) { return j < 1 ? '0. Le même jour' : j === 1 ? '1. Le lendemain' : j < 4 ? '2. Après 2 ou 3 jours' : j < 8 ? '3. Après 4 à 7 jours' : j < 15 ? '4. Après 8 à 14 jours' : j < 31 ? '5. Après 15 à 30 jours'
    : j < 61 ? '6. Après 31 à 60 jours' : j < 91 ? '7. Après 61 à 90 jours' : '8. Après plus de 90 jours'; }
  function palierJ(j) { return j < 1 ? 'J0 (même jour)' : j === 1 ? 'J1' : j < 4 ? 'J2 et J3' : j < 8 ? 'J4 à J7' : j < 15 ? 'J8 à J14' : j < 31 ? 'J15 à J30' : j < 61 ? 'J31 à J60' : j < 91 ? 'J61 à J90' : 'Plus de 90 jours'; }
  function dejaVenu() {   // visiteur qui avait accepté avant le 01-01-2027 : première visite et nombre de visites lus dans les cookies de Google Analytics
    var c = document.cookie, a = c.match(/(?:^|; )_ga=GA\d\.\d\.\d+\.(\d{10})/), b = c.match(/_ga_\w+=GS\d\.\d\.(?:s(\d{10})\$o(\d+)|(\d{10})\.(\d+))/);
    if (!a || Date.now() - a[1] * 1000 < 18e5) return null;
    return {p: a[1] * 1000, d: (b && +(b[1] || b[3]) || +a[1]) * 1000, n: b && +(b[2] || b[4]) || 1};
  }
  function nouvelleVisite() {   // appelée au début d'une visite, après « Accepter » (un autre onglet dans les 30 minutes = la même visite)
    var o = visiteur() || dejaVenu(), t = Date.now();
    if (!o) o = {p: t, d: t, n: 1};
    else if (t - o.d >= 18e5) {
      var d = jourNum(t) - jourNum(o.d), j = jourNum(t) - jourNum(o.p); o.n++;
      retour = {delai_retour: delai(d), jour_retour: palierJ(j), secondes: Math.max(1, Math.round((t - o.d) / 1000)), visite_numero: rangVisite(o.n)};
      o.d = t;
    }
    try { localStorage.setItem(VISITEUR, JSON.stringify(o)); } catch (e) {}
  }
  function vu() { var o = visiteur(); if (o) { o.d = Date.now(); try { localStorage.setItem(VISITEUR, JSON.stringify(o)); } catch (e) {} } }
  var retour = null, passage = null;
  function visite() {   // null tant que la mesure n'est pas acceptée
    if (MOI || lire() !== 'oui') return null;
    var v = null, t = Date.now();
    try { v = JSON.parse(sessionStorage.getItem(VISITE)); } catch (e) {}
    if (!v || !v.t || !v.p || !v.a || t - v.d > 18e5) { v = {t: debutPage, n: 0, p: [], a: [], s: 0, k: 0, ar: [], ou: []}; nouvelleVisite(); if (retour) { v.rt = retour; retour = null; } }
    if (!v.ar) { v.ar = []; v.ou = []; v.s = v.s || 0; v.k = v.k || 0; }   // visite commencée avant le 01-01-2027
    if (!vue) { vue = true; v.n++; var r = RUBRIQUES[TYPE] || 'Autre page'; if (v.r) passage = {passage: v.r + ' > ' + r}; v.r = r;
      if (TYPE === 'blog_article' && v.ar.indexOf(CONTENU) < 0 && v.ar.length < 4) { v.ar.push(CONTENU); if (v.ar.length === 2) plusieurs.push('plusieurs_articles'); }
      if (v.p[v.p.length - 1] !== r) v.p.push(r); if (v.p.length > 5) v.p = v.p.slice(-5); }
    v.d = t; return v;
  }
  var plusieurs = [];
  function garder(v) { try { sessionStorage.setItem(VISITE, JSON.stringify(v)); } catch (e) {} }
  function action(nom) { var v = visite(); if (!v) return; var i = v.a.indexOf(nom.replace(' (terminé)', '')); if (i >= 0) v.a[i] = nom; else if (v.a.indexOf(nom + ' (terminé)') < 0 && v.a.indexOf(nom) < 0 && v.a.length < 8) v.a.push(nom); garder(v); }
  function avantClic() {
    var v = visite(); if (!v) return {}; garder(v);
    var s2 = Math.max(0, Math.round((Date.now() - v.t) / 1000));
    var liste = function (l, sep) { var x = l.slice(); while (x.join(sep).length > 100) x.shift(); return x.join(sep); };   // 100 caractères au plus (limite de Google)
    return {secondes_avant_clic: s2,
      temps_avant_clic: s2 < 10 ? '1. Moins de 10 secondes' : s2 < 30 ? '2. De 10 à 30 secondes' : s2 < 60 ? '3. De 30 s à 1 minute' : s2 < 180 ? '4. De 1 à 3 minutes' : s2 < 600 ? '5. De 3 à 10 minutes' : '6. Plus de 10 minutes',
      pages_avant_clic: v.n < 2 ? '1 page' : v.n < 4 ? v.n + ' pages' : v.n < 7 ? '4 à 6 pages' : '7 pages ou plus',
      parcours_avant_clic: liste(v.p, ' > '), actions_avant_clic: liste(v.a, ', ') || 'Lecture seulement'};
  }
  /* ───── Les outils (commun.js, respiration.js) et le partage passent ici avant de partir : nom lisible, choix utiles (durée, technique, son,
     mandala, défi), départ et fin comptés, temps d'utilisation. Tout le reste est retiré : seules les lignes écrites ci-dessous partent. ───── */
  var brut = window.gtag, enCours = null;
  var FINI = {fin: 1}, LANCE = {debut: 1, creer: 1}, GARDE = {debut: 1, creer: 1, fin: 1, stop: 1, partage: 1, jour: 1, fait: 1, minuteur: 1, melange: 1, nouveau: 1, plein: 1};
  var FICHIERS = {ics: ['Rappels pour l’agenda', 'ics'], agenda: ['Programme pour l’agenda', 'ics'], carte: ['Carte du défi', 'png'], image: ['Image du mandala', 'png']};
  var SANS_TEMPS = /^(defi7|defi14|defi21|defis|programme|calcsommeil)$/;   // un défi dure des jours : pas de durée d'utilisation
  function envoyer(nom, x) { if (brut) brut('event', nom, x); }
  function choisi(nom) { var i = document.querySelector('input[name="' + nom + '"]:checked'); return i ? i.value : ''; }
  function minutes(m) { m = Math.round(+m || 0); return m > 0 ? (m < 10 ? '0' : '') + m + ' min' : ''; }
  function tranche(s2) { return s2 < 30 ? '1. Moins de 30 secondes' : s2 < 60 ? '2. De 30 s à 1 minute' : s2 < 180 ? '3. De 1 à 3 minutes' : s2 < 300 ? '4. De 3 à 5 minutes' : s2 < 600 ? '5. De 5 à 10 minutes'
    : s2 < 1200 ? '6. De 10 à 20 minutes' : s2 < 1800 ? '7. De 20 à 30 minutes' : '8. Plus de 30 minutes'; }
  function battre() {   // temps réel d'utilisation ; un téléphone endormi n'ajoute pas plus de 90 secondes
    if (!enCours) return; var t = Date.now(), pause = enCours.c === 'sons' && document.querySelector('[data-joue="0"]');
    if (!pause) enCours.s += Math.min(t - enCours.t, 9e4) / 1000; enCours.t = t;
  }
  function arreter(issue, s2) {
    if (!enCours) return; battre();
    var e = enCours; enCours = null; s2 = Math.min(Math.round(s2 || e.s), 14400); if (s2 < 1) return;
    var x = {outil: OUTILS[e.c], issue: issue, secondes: s2, duree_tranche: tranche(s2)}; if (issue !== 'Terminé') x.arrets = 1;
    if (e.x.duree_choisie) x.duree_choisie = e.x.duree_choisie; if (e.x.technique) x.technique = e.x.technique;
    envoyer('outil_temps', x);
  }
  function sonsJoues() { return [].map.call(document.querySelectorAll('.so-t.on[data-s]'), function (t) { return SONS[t.getAttribute('data-s')]; }).filter(Boolean); }
  var sonsVus = {};
  function noterSons() { sonsJoues().forEach(function (n) { if (!sonsVus[n]) { sonsVus[n] = 1; envoyer('son_ecoute', {outil: OUTILS.sons, son: n}); } }); }
  function outil(c, etape, x) {
    if (!OUTILS[c]) return;
    var sens = SENSIBLES.test(c);
    if (FICHIERS[etape] && !sens) { envoyer('file_download', {file_name: FICHIERS[etape][0], file_extension: FICHIERS[etape][1], outil: OUTILS[c]}); return; }
    if (!GARDE[etape]) return;
    var r = {outil: OUTILS[c], etape: etape};
    if (LANCE[etape]) { r.etape = 'debut'; r.debuts = 1; }
    if (FINI[etape]) r.fins = 1;
    if (!sens) {
      if (c === 'respiration') { r.technique = TECHNIQUES[x.technique] || 'Autre'; r.duree_choisie = minutes(x.duree / 60); }
      else if (c === 'mandala') { r.duree_choisie = minutes(x.duree); if (MODES[x.mode]) { var st = x.mode === 'dessin' ? '' : STYLES[choisi(x.mode === 'transe' ? 'md-styleT' : 'md-style')]; r.style_mandala = MODES[x.mode] + (st ? ' · ' + st : ''); } }
      else if (c === 'sphere') { r.duree_choisie = minutes(x.minutes); if (/^[\d.,-]{3,20}$/.test(x.rythme || '')) r.technique = 'Bulle ' + x.rythme; }
      else if (c !== 'sons' && c !== 'chrono') r.duree_choisie = minutes(x.minutes);
      if (/^defi/.test(c)) { var n = +x.jours || +(c.match(/\d+/) || [30])[0]; r.defi = n + ' jours' + (THEMES_DEFI[x.theme] ? ' · ' + THEMES_DEFI[x.theme] : ''); }
      if (!r.duree_choisie) delete r.duree_choisie;
    }
    envoyer('outil', r);
    if (LANCE[etape] || FINI[etape]) action(sens ? 'Questionnaire personnel' : OUTILS[c] + (FINI[etape] ? ' (terminé)' : ''));
    if (LANCE[etape]) {
      var v = visite();
      if (v) { if (!sens && v.ou.indexOf(c) < 0 && v.ou.length < 6) { v.ou.push(c); if (v.ou.length === 2) envoyer('plusieurs_outils', {outil: OUTILS[c]}); } garder(v); }
      arreter('Arrêté en cours'); if (!sens && !SANS_TEMPS.test(c)) enCours = {c: c, t: Date.now(), s: 0, x: r};
      if (c === 'sons') noterSons();
    } else if (FINI[etape]) arreter('Terminé', c === 'sons' || c === 'chrono' ? (+x.minutes || 0) * 60 : 0);
    else if (etape === 'stop') arreter('Arrêté en cours');
  }
  if (window.gtag && !window.gtag.md) {
    window.gtag = function (a, b, x) {
      if (a === 'event') {
        x = x || {};
        if (b === 'outil') { outil(x.outil || OUTIL, x.etape, x); return; }
        if (b === 'outil_respiration') { outil('respiration', x.etape, x); return; }
        if (b === 'share') action('Partage');
        else if (b === 'generate_lead') action('Formulaire envoyé');
      }
      return brut.apply(this, arguments);
    };
    window.gtag.md = 1;
  }
  /* ───── Ce qui accompagne chaque événement : contenu et thématique de la page (mêmes noms dans les trois langues), moment de la journée et type
     de jour à l'heure du visiteur, rang de la visite. Ajouté au réglage de la balise, qui attend gtag.js (chargé 1,5 s après la page). ───── */
  function joindre(p) {
    var parti = !!document.querySelector('script[src*="googletagmanager.com/gtag/js"]');
    if (!parti) [].forEach.call(window.dataLayer || [], function (a) { if (a && a[0] === 'config' && a[1] === GA_ID && a[2]) for (var k in p) a[2][k] = p[k]; });
    else if (brut) brut('set', p);
  }
  function contexte() {
    var d = new Date(), h = d.getHours(), j = d.getDay(), cache = SENSIBLES.test(OUTIL), p = {};
    if (SUJET) p.thematique = SUJET; if (OUTIL && OUTILS[OUTIL]) p.contenu = OUTILS[OUTIL]; else if (CONTENU) p.contenu = CONTENU;
    p.moment_journee = cache ? 'Non mesuré' : h < 5 ? '5. Nuit (23 h à 5 h)' : h < 9 ? '1. Début de matinée (5 h à 9 h)' : h < 12 ? '2. Matinée (9 h à midi)' : h < 18 ? '3. Après-midi (midi à 18 h)' : h < 23 ? '4. Soirée (18 h à 23 h)' : '5. Nuit (23 h à 5 h)';
    p.type_jour = cache ? 'Non mesuré' : j === 0 || j === 6 ? 'Week-end' : 'Semaine';
    joindre(p);
  }
  function debutVisite() {   // après « Accepter » : rang de la visite, retour, passage d'une rubrique à l'autre, plusieurs articles
    var o = visiteur(); if (o) joindre({visite_numero: rangVisite(o.n)});
    if (passage) { envoyer('passage', passage); passage = null; }
    plusieurs.splice(0).forEach(function (n) { envoyer(n, {}); });
    dire();
  }
  function dire() {   // « retour » part une seule fois, quand la balise Google est là : un visiteur pressé qui change de page avant n'est pas perdu
    var v = visite(); if (!v || !v.rt) return;
    if (!window.google_tag_manager || !window.google_tag_manager[GA_ID]) { setTimeout(dire, 700); return; }
    envoyer('retour_visite', v.rt); delete v.rt; garder(v);
  }
  /* Temps actif de la visite : page visible et visiteur présent (geste depuis moins de 2 minutes, outil ou extrait en marche). */
  var geste = Date.now(), PALIERS = [[10, 'actif_10s'], [30, 'actif_30s'], [60, 'actif_1min'], [180, 'actif_3min'], [300, 'actif_5min'], [600, 'actif_10min'], [1200, 'actif_20min'], [1800, 'actif_30min']];
  ['scroll', 'pointerdown', 'pointermove', 'keydown', 'touchstart'].forEach(function (n) { window.addEventListener(n, function () { geste = Date.now(); }, {passive: true, capture: true}); });
  var t0 = Date.now(), tours = 0;
  function compter() {
    var t = Date.now(), d = Math.min(t - t0, 1e4) / 1000; t0 = t; battre();
    if (t - geste > 12e4 && !enCours && !ecouteNow()) return;
    var v = visite(); if (!v) return;
    v.s += d; while (v.k < PALIERS.length && v.s >= PALIERS[v.k][0]) { envoyer(PALIERS[v.k][1], {}); v.k++; }
    garder(v); if (++tours % 6 === 0) vu();
  }
  function minuterie() {
    setInterval(function () { if (document.visibilityState === 'visible') compter(); else { t0 = Date.now(); battre(); } }, 5000);
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') compter(); else t0 = Date.now(); });
  }
  function cl() { if (window.clarity) window.clarity.apply(null, arguments); }
  /* Un événement part vers Google Analytics et, si le visiteur a accepté, vers Clarity (filtre des enregistrements). */
  function ev(nom, params) { g('event', nom, params); cl('event', nom); }
  function lire() {
    try { var c = JSON.parse(localStorage.getItem(KEY)); if (c && Date.now() - c.t < DUREE) return c.v; } catch (e) {}
    try { var o = JSON.parse(localStorage.getItem(ANCIEN)); if (KEY !== ANCIEN && o && o.v === 'non' && Date.now() - o.t < DUREE) return 'non'; } catch (e) {}
    return null;
  }
  function clarityCharger() {
    if (!CLARITY || MOI || window.clarity || PERSO.test(OUTIL)) return;
    (function (c, l, a, r, i, t, y) { c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments); };
      t = l.createElement(r); t.async = 1; t.src = 'https://www.clarity.ms/tag/' + i;
      y = l.getElementsByTagName(r)[0]; y.parentNode.insertBefore(t, y); })(window, document, 'clarity', 'script', CLARITY);
    cl('consentv2', {ad_Storage: 'denied', analytics_Storage: 'granted'});
    cl('set', 'langue', lang); if (TYPE) cl('set', 'type_page', TYPE);
  }
  function cfCharger() {
    if (!CF || MOI || document.querySelector('script[data-cf-beacon]')) return;
    var t = document.createElement('script'); t.type = 'module'; t.src = 'https://static.cloudflareinsights.com/beacon.min.js';
    t.setAttribute('data-cf-beacon', JSON.stringify({token: CF})); document.head.appendChild(t);
  }
  function effacerCookies() {
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim(); if (!/^(_ga|_gid|_gat|_gcl|_clck|_clsk)/.test(n)) return;
      var h = location.hostname.split('.'), dom = h.slice(-2).join('.');
      ['', '; domain=' + location.hostname, '; domain=.' + dom].forEach(function (d) { document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + d; });
    });
  }
  var box = null;
  function fermer() { if (box) { box.remove(); box = null; } }
  function choisir(v) {
    try { localStorage.setItem(KEY, JSON.stringify({v: v, t: Date.now()})); } catch (e) {}
    var on = v === 'oui' ? 'granted' : 'denied', u = {analytics_storage: on};
    if (ADS) { u.ad_storage = on; u.ad_user_data = on; u.ad_personalization = on; }
    g('consent', 'update', u);
    if (v === 'oui') { clarityCharger(); var v1 = visite(); if (v1) { garder(v1); debutVisite(); } }
    else { cl('consentv2', {ad_Storage: 'denied', analytics_Storage: 'denied'}); effacerCookies(); try { sessionStorage.removeItem(VISITE); localStorage.removeItem(VISITEUR); } catch (e) {} }
    fermer();
  }
  function ouvrir() {
    if (box) return;
    var fond = A('fond', '#1d1d1f'), texte = A('texte', '#ffffff'), acc = A('accent', '#ffe047'), acct = A('accent-texte', '#111111');
    box = document.createElement('div');
    box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', T.t);
    var PT = window.innerWidth < 600;   // 02-12 : sur téléphone, bandeau plus compact (il couvrait 38 % de l'écran), même texte, mêmes boutons
    box.style.cssText = 'position:fixed;left:' + (PT ? 8 : 16) + 'px;right:' + (PT ? 8 : 16) + 'px;bottom:' + (PT ? 8 : 16) + 'px;z-index:2147483000;max-width:560px;margin:0 auto;padding:' + (PT ? '12px 14px' : '18px 20px') + ';border-radius:14px;' +
      'background:' + fond + ';color:' + texte + ';box-shadow:0 10px 40px rgba(0,0,0,.35);font:' + (PT ? '13px/1.38' : '14px/1.5') + ' system-ui,-apple-system,Segoe UI,Roboto,sans-serif;text-align:left';
    var b = 'flex:1 1 0;min-width:120px;padding:' + (PT ? 9 : 11) + 'px 16px;border-radius:10px;font:600 15px system-ui,sans-serif;cursor:pointer;border:2px solid ' + acc + ';background:' + acc + ';color:' + acct;
    var pol = A('politique', '');
    box.innerHTML = '<p style="margin:0 0 ' + (PT ? 3 : 6) + 'px;font-weight:700;font-size:' + (PT ? 14 : 15) + 'px">' + T.t + '</p><p style="margin:0 0 6px">' + T.p + '</p>' +
      '<p style="margin:0 0 ' + (PT ? 9 : 14) + 'px;opacity:.8;font-size:' + (PT ? 12 : 13) + 'px">' + T.d + (pol ? ' <a href="' + pol + '" style="color:inherit;text-decoration:underline">' + T.plus + '</a>' : '') + '</p>' +
      '<div style="display:flex;gap:10px;flex-wrap:wrap"><button type="button" data-v="non" style="' + b + '">' + T.non + '</button><button type="button" data-v="oui" style="' + b + '">' + T.oui + '</button></div>';
    box.addEventListener('click', function (e) { var v = e.target.getAttribute && e.target.getAttribute('data-v'); if (v) choisir(v); });
    document.body.appendChild(box);
  }
  window.gererCookies = ouvrir;
  function lienPied() {
    var f = document.querySelector('footer'); if (!f || f.querySelector('[data-consent]')) return;
    var a = document.createElement('a'); a.href = '#'; a.setAttribute('data-consent', ''); a.textContent = T.lien;
    a.style.cssText = 'display:inline-block;margin:8px 0;color:inherit;opacity:.92;font-size:13px';
    var p = document.createElement('p'); p.style.cssText = 'margin:0;text-align:center'; p.appendChild(a);
    f.appendChild(p);
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a,[data-consent]'); if (!a) return;
    if (a.hasAttribute('data-consent')) { e.preventDefault(); ouvrir(); return; }
    var h = a.getAttribute('href') || '';
    var store = null;
    if (/^tel:/i.test(h)) ev('contact_tel', {link_url: h});
    else if (/^mailto:/i.test(h)) ev('contact_email', {link_url: h.split('?')[0]});
    else if (/(apps|itunes)\.apple\.com/.test(h)) store = 'app_store';
    else if (/play\.google\.com/.test(h)) store = 'google_play';
    else {
      var m = h.match(/^(?:https?:\/\/(?:www\.)?meditadream\.com)?\/(app-store|google-play|app)\/?(?:[?#].*)?$/i);
      if (m) store = {'app-store': 'app_store', 'google-play': 'google_play', app: 'auto'}[m[1].toLowerCase()];
      if (store === 'auto') {   // 26-11 : /app envoie l'iPhone/iPad vers l'App Store et Android vers Google Play (même test que la page /app,
        var ua = navigator.userAgent || '';   // qui ne recompte plus le clic venu du site) ; ordinateur = 'auto' (page aux deux boutons)
        if (/iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) store = 'app_store';
        else if (/Android/.test(ua)) store = 'google_play';
      }
    }
    var txt = (a.textContent || '').trim();
    if (/^(FR|EN|ES)$/.test(txt) && !a.classList.contains('on') && a.closest('header,nav,.langs,.lang,.lg')) {
      action('Changement de langue'); ev('lang_switch', {langue_choisie: txt.toLowerCase(), link_url: h});   // 26-11 : changement de langue
    } else if (/\bap-prat-p\b/.test(a.className || '')) {
      ev('clic_programme', {link_url: h});   // 26-11 : « Voir les séances » / programme depuis l'encadré d'un article
    }
    var bEc = a.closest('.ec-t');
    if (!store && !bEc && !/^(FR|EN|ES)$/.test(txt)) lienInterne(a, h, txt);
    if (store) {
      var e2 = emplacement(a);
      var x2 = avantClic(); x2.store = store; x2.link_url = h; x2.emplacement = e2;
      ev('store_click', x2);
      cl('set', 'magasin', store); cl('set', 'emplacement', e2); cl('upgrade', 'store_click');
    }
  }, true);
  /* 01-01-2027 — liens vers une autre page du site : d'où (menu, texte, contenus conseillés, pied de page) et vers quelle rubrique. */
  function rubriqueDe(u) {
    var q = u.replace(/index\.html$/, '');
    return /\/blog\/$/.test(q) ? 'Blog' : /\/blog\//.test(q) ? 'Article de blog' : /\/(outils|tools|herramientas)\/$/.test(q) ? 'Outils' : /\/(outils|tools|herramientas)\/|exercice-de-respiration|guided-breathing|ejercicios-de-respiracion/.test(q) ? 'Outil'
      : /\/(meditations|meditaciones)\//.test(q) ? 'Méditations' : /\/(seances|sessions|sesiones)\//.test(q) ? 'Séance' : /\/(objectifs|goals|objetivos)\//.test(q) ? 'Objectif' : /\/(mondes|worlds|mundos)\//.test(q) ? 'Monde'
      : /\/formation-meditation\//.test(q) ? 'Formation' : /(privacy|terms|legal|health|support)\.html$/.test(q) ? 'Infos légales' : /^\/(fr|en|es)?\/?$/.test(q) ? 'Accueil' : 'Page de présentation';
  }
  function zoneDe(a) {
    return a.closest('footer') ? 'Pied de page' : a.closest('.crumbs') ? 'Fil d’Ariane' : a.closest('header,.mnu,.mm-in') ? 'Menu' : a.closest('.otp,.ot-autres') ? 'Outils conseillés'
      : a.closest('.rel,.rel-l,.ap-blog,.df-suite,.dj-suite,.ot-med,.pd') ? 'Contenus conseillés' : a.closest('.ap-prat,.ot-app,.cta') ? 'Encadré' : a.closest('article,.body') ? 'Dans le texte' : 'Page';
  }
  function lienInterne(a, h, txt) {
    if (!h || h.charAt(0) === '#' || a.hasAttribute('download')) return;
    var u; try { u = new URL(h, location.href); } catch (e) { return; }
    if (u.hostname !== location.hostname && !/(^|\.)meditadream\.com$/.test(u.hostname)) return;
    if (u.pathname === location.pathname) return;
    var x = {zone_lien: zoneDe(a), destination: rubriqueDe(u.pathname)};
    if (!SENSIBLES.test(OUTIL)) { x.link_url = u.pathname; x.texte_lien = (txt || (a.querySelector('img') || {}).alt || '').replace(/\s+/g, ' ').slice(0, 100); }
    g('event', 'lien_interne', x);
  }
  document.addEventListener('click', function (e) {
    var t = e.target; if (!t || !t.closest) return;
    var c = t.closest('.ec-t'); if (c) { var im = c.querySelector('img'); action('Captures de l’application'); g('event', 'capture_vue', {ecran: ((im && (im.title || im.alt)) || '').slice(0, 100)}); }
    if (OUTIL === 'sons' && t.closest('.so-t,.so-m')) setTimeout(function () { if (enCours) noterSons(); }, 120);
    if (OUTIL === 'calcsommeil' && !calc && t.closest('[data-cs]')) { calc = true; outil('calcsommeil', 'debut', {}); }
  }, true);
  var calc = false;
  /* 14-11 (demande d'Edouard : tout le comportement des visiteurs) — quel bouton de téléchargement, profondeur de lecture,
     vidéo de présentation, questions de la FAQ ouvertes. Noms d'événements de Google (scroll, video_*) pour ses dimensions. */
  function emplacement(a) {
    if (a.closest('footer')) return 'pied_de_page';
    if (a.closest('aside.mdb')) return 'bandeau_haut';
    if (a.closest('#download')) return 'section_telecharger';
    if (a.closest('.cta')) return 'encadre_pratiquer';
    if (a.closest('.ap-prat') || /\bap-prat-/.test(a.className || '')) return 'encadre_haut_article';
    if (a.closest('header,.hero')) return 'haut_de_page';
    if (a.closest('article,main,section')) return 'contenu';
    return 'autre';
  }
  /* 26-11 (Edouard : statistiques utiles en plus du clic) — view_download : un bouton App Store / Google Play est apparu
     à l'écran (moitié visible), une fois par emplacement et par page ; store_click ÷ view_download = taux de clic. */
  /* 27-11 — extraits audio des méditations : extrait_audio quand un visiteur lance un extrait (une fois par extrait et par page),
     extrait_audio_fin quand il l'écoute jusqu'au bout. */
  var ecoutes = {};   // extrait → {s: secondes écoutées, t: départ en cours, fini}
  function ecouteNow() { for (var k in ecoutes) if (ecoutes[k].t) return true; return false; }
  function pauseExtrait(id) { var e = ecoutes[id]; if (e && e.t) { e.s += (Date.now() - e.t) / 1000; e.t = 0; } }
  function finExtrait(id, issue) {
    var e = ecoutes[id]; if (!e || e.fini) return; pauseExtrait(id); e.fini = 1; var n = Math.min(Math.round(e.s), 3600);
    if (n > 0) g('event', 'ecoute_temps', {extrait: id, issue: issue, secondes: n, duree_tranche: tranche(n)});
  }
  function extraitDe(e) { var a = e.target; return a && a.tagName === 'AUDIO' && a.getAttribute('data-extrait'); }
  document.addEventListener('play', function (e) {
    var id = extraitDe(e); if (!id) return;
    if (ecoutes[id]) { if (!ecoutes[id].t) ecoutes[id].t = Date.now(); return; }
    ecoutes[id] = {s: 0, t: Date.now()}; action('Extrait audio'); ev('extrait_audio', {extrait: id, debuts: 1});
  }, true);
  document.addEventListener('pause', function (e) { var id = extraitDe(e); if (id) pauseExtrait(id); }, true);
  document.addEventListener('ended', function (e) {
    var id = extraitDe(e); if (id) { ev('extrait_audio_fin', {extrait: id, fins: 1}); finExtrait(id, 'Terminé'); }
  }, true);
  window.addEventListener('pagehide', function () {   // départ de la page : l'outil ou l'extrait en cours est compté avec sa durée
    arreter('Arrêté en cours'); for (var k in ecoutes) finExtrait(k, 'Arrêté en cours');
    if (!MOI && document.visibilityState === 'visible') compter(); vu();
  });
  function boutonsVus() {
    if (!('IntersectionObserver' in window)) return;
    var vus = {}, rx = /(apps|itunes)\.apple\.com|play\.google\.com|^(?:https?:\/\/(?:www\.)?meditadream\.com)?\/(app-store|google-play|app)\/?(?:[?#].*)?$/i;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (!en.isIntersecting) return;
        var e3 = emplacement(en.target); io.unobserve(en.target);
        if (vus[e3]) return; vus[e3] = 1; g('event', 'view_download', {emplacement: e3});
      });
    }, {threshold: 0.5});
    [].forEach.call(document.querySelectorAll('a[href]'), function (a) { if (rx.test(a.getAttribute('href') || '')) io.observe(a); });
  }
  var paliers = {};
  function defil() {
    var d = document.documentElement, haut = d.scrollHeight - window.innerHeight;
    if (haut < 300) return;
    var p = (window.pageYOffset || d.scrollTop) / haut * 100;
    [25, 50, 75].forEach(function (x) { if (p >= x && !paliers[x]) { paliers[x] = 1; if (x === 75) action('Page lue à 75 %'); g('event', 'scroll', {percent_scrolled: x}); } });
  }
  window.addEventListener('scroll', defil, {passive: true});
  function videos() {
    [].forEach.call(document.querySelectorAll('video'), function (v) {
      if (v.getAttribute('data-mesure')) return; v.setAttribute('data-mesure', '1');
      var sec = v.closest('section'), h2 = sec && sec.querySelector('h2'), fait = {};
      var titre = v.getAttribute('title') || (h2 && h2.textContent.trim()) || v.id || 'video';
      var p = function (x) { var o = {video_title: titre, video_provider: 'meditadream', video_url: v.currentSrc || ''}; if (x) o.video_percent = x; return o; };
      v.addEventListener('play', function () { if (!fait.debut) { fait.debut = 1; action('Vidéo'); var q0 = p(); q0.debuts = 1; ev('video_start', q0); } });
      v.addEventListener('timeupdate', function () {
        if (!v.duration) return; var q = v.currentTime / v.duration * 100;
        [10, 25, 50, 75].forEach(function (x) { if (q >= x && !fait[x]) { fait[x] = 1; g('event', 'video_progress', p(x)); } });
      });
      v.addEventListener('ended', function () { if (!fait.fin) { fait.fin = 1; var q1 = p(100); q1.fins = 1; ev('video_complete', q1); } });
    });
  }
  document.addEventListener('toggle', function (e) {
    var d = e.target; if (!d || d.tagName !== 'DETAILS' || !d.open || d.className) return;
    var s = d.querySelector('summary'); if (s) action('Question lue'); if (s) ev('faq_open', {question: s.textContent.trim().slice(0, 100)});
  }, true);
  function avis(txt) {
    var d = document.createElement('div'); d.setAttribute('role', 'status'); d.textContent = txt;
    d.style.cssText = 'position:fixed;left:16px;right:16px;top:16px;z-index:2147483001;max-width:480px;margin:0 auto;padding:12px 16px;border-radius:12px;' +
      'background:' + A('fond', '#1d1d1f') + ';color:' + A('texte', '#ffffff') + ';border:1px solid ' + A('accent', '#ffe047') + ';font:600 14px/1.4 system-ui,sans-serif;text-align:center';
    document.body.appendChild(d); setTimeout(function () { d.remove(); }, 5000);
  }
  function init() {
    contexte();
    boutonsVus();
    lienPied(); videos();
    if (BASCULE) avis(BASCULE);
    var c = lire();
    if (c === 'oui') { clarityCharger(); var v0 = visite(); if (v0) { garder(v0); debutVisite(); vu(); } } else if (!c) ouvrir();
    if (!MOI) minuterie();
    if (document.readyState === 'complete') cfCharger(); else window.addEventListener('load', cfCharger);
  }
  function lance() { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); }
  /* 24-12 : une page ouverte d'avance par le navigateur (règles « prerender » de _tools/vitesse.py) n'est comptée qu'une fois vraiment affichée. */
  if (document.prerendering) document.addEventListener('prerenderingchange', lance, {once: true}); else lance();
})();
