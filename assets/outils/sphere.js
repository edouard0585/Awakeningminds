/* MeditaDream · « inspirer expirer » (08-12-2026 ; femme à la bulle de chewing-gum du 11-12-2026 au soir). Dépend de commun.js
   (window.MDO), de respiration/femme.js (window.MDFemme) et de respiration/voix.js (window.MDVoix). Même moteur que assets/outils/sphere/bulle-de-verre.js (rythmes,
   durées, consignes vocales, note douce, bol de fin, pause, plein écran, mémoire des réglages) : seul le dessin change.
   La jeune femme dessinée par Edouard tient une bulle de chewing-gum rose aux lèvres. La bulle gonfle quand on expire et
   dégonfle quand on inspire, sans jamais quitter les lèvres ; la poitrine, les épaules et la cape suivent le souffle
   (WebGL, femme.js). Derrière elle, un halo qui respire et l'anneau du cycle (trait : inspire et expire ; perles :
   rétentions ; losange doré au début de chaque temps), où une petite comète avance. Les mots du souffle et le décompte
   sont écrits sous elle, jamais sur son visage.
   11-12, 23 h (demande d'Edouard) : la femme est montrée 9 % plus petite (fenêtre C.femme.vue, écrite par sphere.py) et sa
   bulle grossit jusqu'à 1,25 fois sa taille dessinée (KMAX) ; l'onde part du vrai centre de la bulle (bulle()).
   Fin de séance : la bulle enfle une dernière fois puis lui éclate dans la figure (« pop » : morceaux de la bulle, petits
   traits, un petit bruit si le son est choisi) ; la gomme reste collée sur le nez, les joues et le menton, elle sourit,
   et le bloc de fin arrive une seconde et demie plus tard.
   États : repos → cours ⇄ pause → fin.
   Minutage : tout se déduit de l'horloge (performance.now), jamais d'un compteur : un onglet ralenti retrouve la bonne
   phase. Une expiration de 3 s ouvre la séance (vider les poumons), puis les cycles s'enchaînent ; une durée en minutes
   est arrondie au cycle entier (on ne s'arrête jamais au milieu d'un souffle).
   Son : consignes de la voix de l'app (inspire, retiens, expire, « puis relâche » après une rétention, « maintiens »
   aussi poumons vides depuis le 11-12) ou note douce, programmées sur l'horloge audio 2,2 s à l'avance (70 s quand
   l'onglet est caché : ses minuteries ralentissent), annulées à la pause. Fin : un bol chantant. Les consignes passent
   par respiration/voix.js (11-12, 23 h) : le mot part pile au début de sa phase (silence du fichier sauté, latence de
   sortie comptée), il s'éteint avant la phase suivante, et les fichiers sont décodés dès que la page est au calme.
   Mouvement réduit (MDO.reduit) : image fixe (la femme et sa bulle ne bougent plus), les consignes sont écrites et dites,
   l'anneau avance par paliers d'une seconde ; à la fin, la gomme apparaît sans éclats.
   Vitesse (12-12, Edouard : « que cela ne soit pas trop rapide !! ») : trois crans pour les rythmes prêts (C.vitesses,
   écrits par sphere.py : Très lent, Lent par défaut, Classique). Elle change aussi pendant la séance : on garde la phase
   en cours et la part déjà faite, l'horloge (t0) est recalée sur le nouveau rythme, les sons prévus sont reprogrammés et
   le temps restant ne bouge pas (au cycle entier le plus proche, jamais avant la fin du cycle en cours). Le rythme libre garde
   ses secondes (le réglage est caché).
   Réglages gardés dans ce navigateur (mdo_sphere) ; un lien #46 (ou #478…) règle le rythme.
   12-12, tour 2 : « Yeux fermés » (case .sp-yeux, éteinte par défaut, mémorisée par ecran-sombre.js : mdo_sphere_yeux) :
   pendant la séance, l'écran passe au noir après 4 s sans geste (window.MDO_SOMBRE), et une note douce marque chaque temps
   du souffle (sonore() : même avec « Silence » ; sous la voix, la note est plus basse). « Ambiance » : une boucle CC0 du
   site sous la voix (C.ambiances : pluie, rivière, feu ; MDO.boucle), aucune par défaut ; elle part avec la séance,
   se tait en pause, s'éteint en 6 s à la fin ; au repos, choisir une ambiance la fait entendre 4 s. Jours d'affilée et
   rappel : assets/outils/sphere/suite.js.
   25-12 (Edouard : « choisir combien de secondes entre chaque inspiration/expiration », avec « une phase d'apnée ») : le rythme
   libre a quatre cases, inspire, apnée poumons pleins, expire, apnée poumons vides (0 = « sans »), et dit combien de
   respirations cela fait par minute. Dans l'app, où l'outil s'appelle « Respire à ton rythme » (modeApp()), ces cases sont en
   haut et montrent aussi les secondes d'un rythme prêt ; + ou − en fait un rythme libre. L'app s'ouvre sur le rythme libre.
   Mesure : MDO.mesure('debut' | 'fin' | 'stop', {rythme, minutes}). */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.sp'); if (!root) return;
  var C = M.D.sphere || {}, T = M.D.t || {};
  var $ = function (s) { return root.querySelector(s); };
  var el = {
    scene: $('.sp-scene'), cv: $('.sp-cv'), gl: $('.sp-gl'), femme: $('.sp-femme'), centre: $('.sp-centre'), mot: $('.sp-mot'), compte: $('.sp-compte'), pe: $('.sp-pe'),
    i1: $('.sp-i1'), i2: $('.sp-i2'), go: $('.sp-go'), stop: $('.sp-stop'), dire: $('.sp-dire'), libre: $('.sp-libre'), cycle: $('.sp-cycle'), apnee: $('.sp-apnee'),
    fin: $('.sp-fin'), finT: $('.sp-fin-t'), s1: $('.sp-s1'), s2: $('.sp-s2'), s3: $('.sp-s3'), encore: $('.sp-encore'),
    fr: $('.sp-f-rythme'), fd: $('.sp-f-duree'), fv: $('.sp-f-vitesse'), vd: $('.sp-f-vitesse .sp-v-detail'), yeux: $('.sp-yeux')
  };
  var g = el.cv.getContext && el.cv.getContext('2d'); if (!g || !C.rythmes) return;
  var PREP = 3, TAU = 6.2832, titre0 = document.title;

  // ───────────── réglages (gardés dans ce navigateur) ─────────────
  var R0 = M.lit('sphere', {}) || {};
  function borne(v, i) { var b = C.bornes[i]; return Math.max(b[0], Math.min(b[1], Math.round(+v || 0))); }
  var reg = {
    rythme: (C.rythmes[R0.rythme] || R0.rythme === 'libre') ? R0.rythme : C.defaut.rythme,
    // 25-12 : [4, 2, 6, 0] était le départ d'avant, gardé même sans y avoir touché : il laisse la place au nouveau (sans apnée)
    libre: (R0.libre && R0.libre.length === 4 && (R0.v === 2 || R0.libre.join() !== '4,2,6,0')) ? R0.libre.map(borne) : C.libre.slice(),
    duree: C.durees.indexOf(R0.duree) >= 0 ? R0.duree : C.defaut.duree,
    guide: C.guides.indexOf(R0.guide) >= 0 ? R0.guide : C.defaut.guide,
    theme: C.themes[R0.theme] ? R0.theme : C.defaut.theme,
    vitesse: (C.vitesses && C.vitesses.rythmes[R0.vitesse]) ? R0.vitesse : (C.defaut.vitesse || 'classique'),
    ambiance: (C.ambiances && C.ambiances[R0.ambiance]) ? R0.ambiance : 'aucune',
    v: 2
  };
  var h0 = (location.hash || '').match(/^#(\d{2,4}|libre)$/);
  if (h0) reg.rythme = h0[1] === 'libre' ? 'libre' : (C.codes[h0[1]] || reg.rythme);
  // 26-12 : un rythme ouvert par un lien de l'Oracle n'est gardé que si elle y touche (un rythme choisi, un + ou un −, un lien du texte) ;
  // sinon son rythme à elle l'attend la fois suivante
  var lien = !!h0;
  function garde() {
    var r = reg;
    if (lien) { r = {}; for (var c in reg) r[c] = reg[c]; r.rythme = R0.rythme; r.v = R0.v; }
    M.garde('sphere', r);
  }

  // ───────────── rythme : phases d'un cycle ─────────────
  var phases = [], cycle = 0;
  function secs() {             // les secondes du rythme choisi, à la vitesse choisie (le rythme libre garde les siennes)
    if (reg.rythme === 'libre') return reg.libre;
    var v = C.vitesses && C.vitesses.rythmes[reg.vitesse];
    return (v && v[reg.rythme]) || C.rythmes[reg.rythme];
  }
  function nb(x) { return String(x).replace('.', C.decimale || ','); }   // « 8,5 »
  function code() {             // « 5-7 », « 4-7-8 » ; avec une apnée poumons vides, les quatre temps restent (« 5-0-7-3 »)
    var s = secs(); return (s[3] > 0 ? s : s[1] > 0 ? s.slice(0, 3) : [s[0], s[2]]).map(nb).join('-');
  }
  function construit() {
    var s = secs(), debut = 0; phases = [];
    C.temps.forEach(function (n, i) { if (s[i] > 0) { phases.push({ n: n, d: s[i], debut: debut }); debut += s[i]; } });
    cycle = debut;
  }
  function doux(f) { f = f < 0 ? 0 : f > 1 ? 1 : f; return 0.5 - 0.5 * Math.cos(Math.PI * f); }
  function position(e) {      // phase où l'on est à e secondes (e < 0 : l'expiration d'ouverture)
    if (e < 0) return { k: -1, n: 'expire', d: PREP, dans: Math.max(0, e + PREP), f: Math.max(0, e + PREP) / PREP };
    var c = Math.floor(e / cycle), w = e - c * cycle, i = 0;
    while (i < phases.length - 1 && w >= phases[i].debut + phases[i].d) i++;
    var p = phases[i], dans = w - p.debut;
    return { k: c * phases.length + i, n: p.n, d: p.d, dans: dans, f: dans / p.d };
  }
  function niveau(p) {        // 0 = poumons vides, 1 = poumons pleins
    var x = doux(p.f);
    if (p.k < 0) return L0 * (1 - x);
    return p.n === 'inspire' ? x : p.n === 'retiens' ? 1 : p.n === 'expire' ? 1 - x : 0;
  }
  function debutK(k) { return k < 0 ? -PREP : Math.floor(k / phases.length) * cycle + phases[k % phases.length].debut; }

  // ───────────── état ─────────────
  var etat = 'repos', t0 = 0, pauseA = 0, total = Infinity, eVis = 0, Ld = 0.5, L0 = 0.5, vu = {}, vuK = null;
  var raf = 0, minut = 0, last = 0, visible = true, W = 0, dpr = 1;
  function ecoule(now) { return ((etat === 'pause' ? pauseA : now) - t0) / 1000; }
  function ecrit(k, n, v) { if (vu[k] !== v) { vu[k] = v; n.textContent = v; } }
  function dire(t) { el.dire.textContent = ''; setTimeout(function () { el.dire.textContent = t; }, 60); }
  function pluriel(n) { return M.lang === 'fr' ? n > 1 : n !== 1; }

  // ───────────── son : consignes et note douce, sur l'horloge audio ─────────────
  var prevus = [], prochain = -1, bolPrevu = false, apercu = null, gesteA = -1e9;
  var V = window.MDVoix ? window.MDVoix(M.lang) : null;   // les consignes, communes avec l'exercice de respiration
  // 12-12 : yeux fermés (écran noir pendant la séance, une note à chaque temps)
  var sombre = window.MDO_SOMBRE && el.yeux ? window.MDO_SOMBRE({ cle: 'sphere_yeux', bouton: el.yeux, actif: function () { return etat === 'cours'; }, delai: 4 })
    : { maj: function () {}, fin: function () {} };
  function yeux() { return !!(el.yeux && el.yeux.checked); }
  function sonore() { return reg.guide !== 'aucun' || yeux(); }   // un son à chaque temps : le guide choisi, ou les yeux fermés
  function consigne(k) {     // la consigne d'une phase : « puis relâche » après une rétention, « maintiens » poumons vides
    if (k < 0) return 'expire';
    var i = k % phases.length, n = phases[i].n;
    if (n === 'pause') return 'retiens';
    if (n === 'expire' && i > 0 && phases[i - 1].n === 'retiens') return 'relache';
    return n;
  }
  var HZ = { inspire: 523.25, retiens: 659.25, expire: 392, relache: 392 };
  function note(nom, quand, force) {  // une note de bol, très douce (partiels inharmoniques, extinction lente)
    var c = M.ac(), os = []; if (!c) return { stop: function () {} };
    var f = HZ[nom] || 440, t = Math.max(quand, c.currentTime + 0.005), out = c.createGain();
    out.gain.value = 0.09 * (force || 1); out.connect(c.destination);
    [[1, 1, 2.6], [2.76, 0.2, 1.2], [5.4, 0.05, 0.6]].forEach(function (p) {
      var o = c.createOscillator(), a = c.createGain();
      o.type = 'sine'; o.frequency.value = f * p[0];
      a.gain.setValueAtTime(0.0001, t); a.gain.exponentialRampToValueAtTime(p[1], t + 0.03); a.gain.exponentialRampToValueAtTime(0.0001, t + p[2]);
      o.connect(a); a.connect(out); o.start(t); o.stop(t + p[2] + 0.05); os.push(o);
    });
    return { stop: function () { os.forEach(function (o) { try { o.stop(); } catch (e) {} }); } };
  }
  function joue(nom, quand, fin) {   // quand, fin : heures audio du début de la phase et du début de la suivante
    var dit = false;
    if (reg.guide === 'voix' && V && V.etat(nom) !== 'echec') {
      var h = V.dit(M.ac(), nom, quand, fin, 1);
      if (h) { prevus.push({ t: quand, h: h }); dit = true; }
    }
    if (!dit && sonore()) prevus.push({ t: quand, n: note(nom, quand) });   // la note, si la voix manque, ou les yeux fermés en silence
    else if (dit && yeux()) prevus.push({ t: quand, n: note(nom, quand, 0.6) });   // 12-12 : yeux fermés, la note marque le temps sous la voix
  }
  function eteins(x) {   // 12-12 : fondu de 0,3 s au lieu d'un arrêt net (une cloche coupée en plein son claquait)
    try {
      var c = x.gain.context, t = c.currentTime, g = x.gain.gain;
      if (c.state !== 'running') { x.source.stop(); return; }   // horloge audio arrêtée (app en pause) : rien ne repartira au retour
      g.cancelScheduledValues(t); g.setValueAtTime(g.value, t); g.linearRampToValueAtTime(0, t + 0.3);
      x.source.stop(t + 0.32);
    } catch (e) { try { x.source.stop(); } catch (e2) {} }
  }
  function annule(tout) {    // retire les sons programmés (tout : aussi celui qui joue)
    var c = M.ac(), m = c ? c.currentTime : 0, garde = [];
    prevus.forEach(function (x) {
      var attend = x.h && !x.h.src;   // une consigne qui attend encore son fichier ne partira plus
      if (!tout && !attend && x.t <= m + 0.02) { if (x.t > m - 30) garde.push(x); return; }
      if (x.h) x.h.stop();
      if (x.p) x.p.then(function (s) { if (s && s.source) { eteins(s); } });
      if (x.n) x.n.stop();
    });
    prevus = garde;
  }
  // 12-12 (revue B3) : séance finie, ce qui n'est pas encore parti ne partira plus. Seul reste ce qui part à l'heure (le bol
  // final), et seulement si l'horloge audio tourne.
  function finSons() {
    if (!prevus.length) return;
    var c = M.ac(), ok = c && c.state === 'running', m = c ? c.currentTime : 0, garde = [];
    prevus.forEach(function (x) {
      if (ok && x.t <= m + 0.35 && !(x.h && !x.h.src)) { garde.push(x); return; }
      if (x.h) x.h.stop();
      if (x.p) x.p.then(function (s) { if (s && s.source) { eteins(s); } });
      if (x.n) x.n.stop();
    });
    prevus = garde;
  }
  // 12-12 (revue B3) : au retour (app qui reprend la main, onglet rendu, son qui repart), les consignes se recalent sur
  // l'horloge réelle. Si l'horloge audio a perdu du temps (x.tard), tout ce qui était programmé partirait en retard : tout
  // est retiré, même ce qui jouait. Une consigne dépassée de plus de 0,25 s est abandonnée. Une séance finie ne sonne plus.
  function recale(x) {
    if (x.tard) annule(true);
    if (etat !== 'cours' || !sonore()) return;
    var now = performance.now(), e = ecoule(now);
    if (e >= total) { tic(now); return; }        // finie pendant l'absence : la fin, sans un son
    if (!x.marche) return;                       // le son n'a pas encore repris : un nouvel appel suivra
    if (x.tard || x.cause === 'visible') {
      if (!x.tard) annule(false);                // onglet rendu : les sons à venir sont reprogrammés, celui qui joue finit
      prochain = position(e).k + (x.tard ? 0 : 1);   // après une coupure : la consigne en cours, si elle vient de partir
      bolPrevu = prevus.some(function (y) { return !!y.p; });
    }
    programme(now);
  }
  if (M.surReprise) M.surReprise(recale);
  function tais() { if (apercu) { apercu.stop(); apercu = null; } }   // l'essai du guide sonore (au repos)
  // 12-12 : ambiance sous la voix (boucles CC0 du site), sur l'horloge de commun.js (MDO.boucle : fondu enchaîné sans coupure)
  var amb = null, essaiA = null, essaiT = 0;
  function essaiStop() { clearTimeout(essaiT); if (essaiA) { essaiA.stop(1.2); essaiA = null; } }
  function essai() {   // au repos : l'ambiance choisie, 4 s
    essaiStop();
    var a = C.ambiances && C.ambiances[reg.ambiance]; if (!a) return;
    M.debloque(); essaiA = M.boucle(a[0], a[1]); essaiT = setTimeout(essaiStop, 4000);
  }
  function ambiance(quoi) {   // 'part' (début ou changement), 'reprend', 'pause', 'stop', 'fin'
    var a = C.ambiances && C.ambiances[reg.ambiance];
    if (quoi === 'part' || quoi === 'reprend') {
      essaiStop();
      if (amb && (!a || amb.id !== reg.ambiance)) { amb.stop(1.5); amb = null; }
      if (!a) return;
      if (!amb) { amb = M.boucle(a[0], a[1]); amb.id = reg.ambiance; } else amb.volume(a[1]);
    } else if (quoi === 'pause') { if (amb) amb.volume(0); }
    else if (amb) { amb.stop(quoi === 'fin' ? 6 : 1.5); amb = null; }
  }
  function precharge() { if (reg.guide === 'voix' && V) V.charge(); }  // les consignes, décodées sans rien jouer
  function programme(now) {
    if (etat !== 'cours' || !sonore()) return;
    var c = M.ac(); if (!c) return;
    var ot = null; try { ot = c.getOutputTimestamp ? c.getOutputTimestamp() : null; } catch (er) { ot = null; }
    // le son de l'appareil démarre encore (40 ms environ) : son horloge n'est pas encore calée sur celle de la page
    if (!c.currentTime || (c.currentTime < 0.3 && ot && !(ot.contextTime > 0 && ot.performanceTime > 0))) return;
    // 12-12 (revue B3) : horloge audio arrêtée (app en pause, téléphone verrouillé) : rien n'est programmé, sinon tout partirait
    // d'un coup au retour. Le retour recale les consignes (recale). Juste après un geste, elle repart : on programme.
    if (c.state !== 'running' && now - gesteA > 1500) return;
    var e = ecoule(now), avance = document.hidden ? 70 : 2.2, n = 0;
    var heure = function (x) {   // heure audio où un son s'entend à l'instant x de la séance (latence de sortie comptée)
      return V ? V.heure(c, now + (x - e) * 1000) : c.currentTime + Math.max(0, x - e);
    };
    while (n++ < 400) {
      var t = debutK(prochain);
      if (t >= total - 0.01 || t > e + avance) break;
      var nom = consigne(prochain);
      if (nom && t >= e - 0.25) joue(nom, heure(t), heure(Math.min(debutK(prochain + 1), total)));
      prochain++;
    }
    if (!bolPrevu && isFinite(total) && total - e <= avance) {
      bolPrevu = true;
      var hb = Math.max(heure(total), c.currentTime);
      prevus.push({ t: hb, p: M.son(M.base + 'gongs/bol.mp3', { gain: 0.5, quand: hb }) });
    }
  }

  // ───────────── dessin : la femme à la bulle de chewing-gum ─────────────
  // Deux toiles : derrière, le halo et l'anneau du cycle (canvas 2D) ; devant, la femme, sa bulle, les éclats et la gomme
  // (WebGL, respiration/femme.js). Tant que la seconde n'est pas prête, l'image fixe de la page reste visible.
  var spr = {}, BLANC = [255, 255, 255], KMIN = 0.48, KMAX = 1.25, ENFLE = 0.45;   // 11-12, 23 h : avant 0,44 et 1
  var VU = (C.femme && C.femme.vue) || [-20, -28, 1231, 1348], GB = (C.femme && C.femme.geo && C.femme.geo.bulle) ? C.femme.geo.bulle.b : [693, 170, 880, 365];
  function bulle(k) {            // la bulle à la taille k (fractions de la largeur de la toile) : centre et rayon
    var ax = GB[0] + 4, ay = (GB[1] + GB[3]) / 2;   // son attache aux lèvres (comme dans femme.js)
    return { x: (ax + k * ((GB[0] + GB[2]) / 2 - ax) - VU[0]) / VU[2], y: (ay - VU[1]) / VU[2], r: k * (GB[2] - GB[0] + GB[3] - GB[1]) / 4 / VU[2] };
  }
  var F = null, popA = 0, popDit = false, tVie = 0, Hh = 0;
  function rgba(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + (a < 0 ? 0 : a > 1 ? 1 : a).toFixed(3) + ')'; }
  function mix(a, b, f) { return [Math.round(a[0] + (b[0] - a[0]) * f), Math.round(a[1] + (b[1] - a[1]) * f), Math.round(a[2] + (b[2] - a[2]) * f)]; }
  function toile(n) { var c = document.createElement('canvas'); c.width = c.height = n; return c; }
  function sprite(c) {           // point de lumière, dessiné une fois par couleur
    var k = String(c); if (spr[k]) return spr[k];
    var cv = toile(64), x = cv.getContext('2d'), q = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(0.14, rgba(c, 0.95)); q.addColorStop(0.38, rgba(c, 0.26)); q.addColorStop(1, rgba(c, 0));
    x.fillStyle = q; x.fillRect(0, 0, 64, 64);
    return (spr[k] = cv);
  }
  function taille() {
    var w = el.scene.clientWidth; if (!w) return;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    var px = Math.round(w * dpr), py = Math.round(el.scene.clientHeight * dpr);
    if (el.cv.width !== px || el.cv.height !== py) { el.cv.width = px; el.cv.height = py; }
    W = px; Hh = py;
    if (F) F.taille();
    dessine(performance.now() / 1000);
  }
  function losange(x, y, a, O) { // repère doré au début de chaque temps du cycle
    var z = 2.5 * dpr;
    g.save(); g.translate(x, y); g.rotate(a);
    g.fillStyle = rgba(O, 0.75); g.beginPath(); g.moveTo(0, -z); g.lineTo(z * 0.75, 0); g.lineTo(0, z); g.lineTo(-z * 0.75, 0); g.closePath(); g.fill();
    g.restore();
  }
  function anneau(cx, cy, r, A, B, O) {
    var i, k, gap = phases.length > 1 ? 0.05 : 0;
    g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
    g.lineWidth = 1 * dpr; g.strokeStyle = rgba(A, 0.06); g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke();
    for (i = 0; i < phases.length; i++) {
      var p = phases[i], tenu = p.n === 'retiens' || p.n === 'pause', c = p.n === 'inspire' ? A : B;
      var a0 = -Math.PI / 2 + TAU * p.debut / cycle + gap, a1 = -Math.PI / 2 + TAU * (p.debut + p.d) / cycle - gap;
      if (tenu) {                // rétention : une rangée de perles de lumière
        var nb = Math.max(2, Math.round((a1 - a0) * r / (7.5 * dpr)));
        g.fillStyle = rgba(B, 0.55);
        for (k = 0; k <= nb; k++) { var aa = a0 + (a1 - a0) * k / nb; g.beginPath(); g.arc(cx + Math.cos(aa) * r, cy + Math.sin(aa) * r, 1.25 * dpr, 0, TAU); g.fill(); }
      } else {
        g.lineWidth = 5 * dpr; g.strokeStyle = rgba(c, 0.05); g.beginPath(); g.arc(cx, cy, r, a0, Math.max(a0 + 0.02, a1)); g.stroke();
        g.lineWidth = 1.6 * dpr; g.strokeStyle = rgba(c, p.n === 'inspire' ? 0.42 : 0.28); g.beginPath(); g.arc(cx, cy, r, a0, Math.max(a0 + 0.02, a1)); g.stroke();
      }
      if (phases.length > 1) losange(cx + Math.cos(a0 - gap) * r, cy + Math.sin(a0 - gap) * r, a0 - gap, O);
    }
    if (etat !== 'cours' && etat !== 'pause') { g.globalCompositeOperation = 'source-over'; return; }
    var w = eVis < 0 ? 0 : eVis - Math.floor(eVis / cycle) * cycle;
    if (M.reduit) w = Math.floor(w);
    var ang = -Math.PI / 2 + TAU * w / cycle, x = cx + Math.cos(ang) * r, y = cy + Math.sin(ang) * r;
    if (w > 0.05) {              // le chemin parcouru, puis une traîne plus claire près de la tête
      g.lineWidth = 6 * dpr; g.strokeStyle = rgba(A, 0.07); g.beginPath(); g.arc(cx, cy, r, -Math.PI / 2, ang); g.stroke();
      g.lineWidth = 1.8 * dpr; g.strokeStyle = rgba(A, 0.5); g.beginPath(); g.arc(cx, cy, r, -Math.PI / 2, ang); g.stroke();
      var tr = Math.min(0.55, ang + Math.PI / 2), cl = mix(A, BLANC, 0.5);
      for (k = 0; k < 8; k++) {
        g.lineWidth = (2.8 - k * 0.22) * dpr; g.strokeStyle = rgba(cl, 0.34 * (1 - k / 8));
        g.beginPath(); g.arc(cx, cy, r, ang - tr * (k + 1) / 8, ang - tr * k / 8); g.stroke();
      }
    }
    var z = 16 * dpr; g.drawImage(sprite(A), x - z, y - z, 2 * z, 2 * z);
    z = 6.5 * dpr; g.drawImage(sprite(O), x - z, y - z, 2 * z, 2 * z);
    g.globalCompositeOperation = 'source-over';
  }
  function onde(cx, cy, R, Rout, A, H) {   // une onde à chaque souffle : elle part de la bulle à l'expiration, y revient à l'inspiration
    if ((etat !== 'cours' && etat !== 'pause') || M.reduit) return;
    var p = position(eVis); if (p.n !== 'inspire' && p.n !== 'expire') return;
    var f = (eVis - debutK(p.k)) / Math.min(2.8, p.d); if (f < 0 || f >= 1) return;
    var r = p.n === 'expire' ? R + (Rout - R) * Math.pow(f, 0.7) : Rout - (Rout - R * 1.06) * doux(f);
    var a = p.n === 'expire' ? 0.3 * (1 - f) * (1 - f) : 0.2 * Math.sin(Math.PI * f), c = p.n === 'expire' ? H : A;
    g.globalCompositeOperation = 'lighter';
    g.lineWidth = (5 + 9 * (1 - f)) * dpr; g.strokeStyle = rgba(c, a * 0.16); g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke();
    g.lineWidth = (0.8 + 1.4 * (1 - f)) * dpr; g.strokeStyle = rgba(c, a); g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.stroke();
    g.globalCompositeOperation = 'source-over';
  }
  function pop(t) {               // secondes depuis l'éclatement (< 0 : la bulle est encore là)
    return etat === 'fin' && popA ? t - popA : -1;
  }
  function dessine(t) {
    if (!W) return;
    var th = C.themes[reg.theme], A = th[0], B = th[1], D = th[2], H = th[3], O = th[4] || [255, 228, 178];
    var s = W, cx = s / 2, cy = s * 0.47, calme = M.reduit, L = calme ? 0.5 : Ld, lum = 0.5 + 0.5 * L, q;
    if (reg.theme === 'nuit') lum *= 0.9;
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, s, Hh);
    // halo : une lumière qui respire derrière elle (plus claire poumons pleins)
    q = g.createRadialGradient(cx, cy * 0.92, s * 0.06, cx, cy, s * 0.5);
    q.addColorStop(0, rgba(mix(H, A, 0.35), 0.3 * lum)); q.addColorStop(0.4, rgba(H, 0.17 * lum)); q.addColorStop(0.75, rgba(mix(H, D, 0.5), 0.07 * lum)); q.addColorStop(1, rgba(D, 0));
    g.fillStyle = q; g.fillRect(0, 0, s, Hh);
    anneau(cx, cy, s * 0.445, A, B, O);
    // l'onde part de la bulle (à droite du visage), de son bord
    var p = pop(t), k = KMIN + (KMAX - KMIN) * (calme ? 0.55 : 1 - L), bb = bulle(k);
    onde(s * bb.x, s * bb.y, s * bb.r, s * 0.4, A, H);
    if (!F || !F.ok) return;
    if (etat === 'fin' && popA) {                       // la bulle enfle une dernière fois, puis éclate
      var e = Math.min(1, Math.max(0, (t - (popA - ENFLE)) / ENFLE)); k = kFin * (1 + 0.17 * e * e);
      if (p >= 0 && !popDit) { popDit = true; ecrit('mot', el.mot, M.t('pop')); }
    }
    var fini = etat === 'fin' && (calme || !popA);      // fin sans animation : la gomme est déjà là
    F.dessine({ L: L, t: calme ? 0 : tVie, bulle: fini ? null : k, pop: fini ? 9 : p,
      gomme: fini ? 1 : p < 0.13 ? 0 : Math.min(1, (p - 0.13) / 0.1), sourire: fini ? 1 : p < 0.3 ? 0 : Math.min(1, (p - 0.3) / 0.6) });
  }
  var kFin = 1;
  function bruitPop(dans) {       // un petit « pop » (seulement si un guide sonore est choisi)
    var c = M.ac(); if (!c || !sonore() || c.state !== 'running') return;   // 12-12 (B3) : jamais au retour d'une pause
    try {
      var q0 = c.currentTime + dans, o = c.createOscillator(), a = c.createGain();
      o.type = 'sine'; o.frequency.setValueAtTime(540, q0); o.frequency.exponentialRampToValueAtTime(70, q0 + 0.09);
      a.gain.setValueAtTime(0.0001, q0); a.gain.exponentialRampToValueAtTime(0.2, q0 + 0.006); a.gain.exponentialRampToValueAtTime(0.0001, q0 + 0.15);
      o.connect(a); a.connect(c.destination); o.start(q0); o.stop(q0 + 0.2);
    } catch (e) {}
  }

  // ───────────── boucle : horloge, textes, sons, image ─────────────
  function tic(now) {
    if (etat !== 'cours') return;
    var e = ecoule(now);
    if (e >= total) { termine(); return; }
    var p = position(e); eVis = e;
    var mot = T.phases[p.n];
    ecrit('mot', el.mot, mot); el.mot.classList.toggle('sp-l', mot.length > 8);
    ecrit('compte', el.compte, String(Math.min(Math.ceil(p.d), Math.floor(p.dans) + 1)));
    if (p.k !== vuK) { vuK = p.k; if (reg.guide !== 'voix') dire(mot); }
    infos(e);
    programme(now);
  }
  function infos(e) {
    var r = isFinite(total) ? M.horloge(Math.ceil(total - Math.max(0, e))) : M.horloge(Math.max(0, e));
    ecrit('i1', el.i1, isFinite(total) ? M.t('reste', { t: r }) : M.t('ecoule', { t: r }));
    var n = e > 0 ? Math.floor(e / cycle) : 0;
    ecrit('i2', el.i2, n ? M.t(pluriel(n) ? 'respn' : 'resp1', { n: n }) : '');
    if (isFinite(total)) { var tt = r + ' · ' + titre0; if (document.title !== tt) document.title = tt; }
  }
  function cible(t) {
    if (etat === 'cours') { var p = position(eVis); return niveau(p); }
    if (etat === 'repos') return M.reduit ? 0.55 : 0.5 + 0.07 * Math.sin(t * TAU / 8);
    if (etat === 'fin') return M.reduit ? 0.5 : 0.45 + 0.1 * Math.sin(t * TAU / 8);
    return Ld;
  }
  function boucle(now) {
    raf = 0;
    var dt = last ? Math.min(0.1, (now - last) / 1000) : 0.016; last = now;
    tic(now);
    var t = now / 1000, k = cible(t), tau = etat === 'cours' ? 0.05 : 0.7;
    Ld += (k - Ld) * (1 - Math.exp(-dt / tau));
    var pv = etat === 'cours' ? position(eVis).n : '';
    tVie += dt * (pv === 'retiens' || pv === 'pause' || etat === 'pause' ? 0.12 : 1);
    if (visible) dessine(t);
    if (actif()) raf = requestAnimationFrame(boucle);
  }
  function actif() { return !document.hidden && (etat === 'cours' || (visible && (!M.reduit || (etat === 'fin' && popA && performance.now() / 1000 - popA < 1.4)))); }
  function lance() {
    if (!raf && actif()) { last = 0; raf = requestAnimationFrame(boucle); }
    if (etat === 'cours' && !minut) minut = setInterval(function () { tic(performance.now()); }, 250);
    if (etat !== 'cours' && minut) { clearInterval(minut); minut = 0; }
  }

  // ───────────── états ─────────────
  function mode(e) {
    etat = e; root.setAttribute('data-etat', e);
    el.go.textContent = e === 'cours' ? M.t('pauser') : e === 'pause' ? M.t('reprendre') : M.t('commencer');
    el.stop.hidden = e === 'repos' || e === 'fin';
    el.go.hidden = e === 'fin';
    el.fr.disabled = el.fd.disabled = e === 'cours' || e === 'pause';
    if (e !== 'cours') el.mot.classList.remove('sp-l');
    if (e === 'pause') { ecrit('mot', el.mot, M.t('en_pause')); ecrit('compte', el.compte, ''); }   // 26-12 : sans la seconde où l'on s'est arrêté (« En pause 2 »)
    if (e === 'repos') { ecrit('mot', el.mot, M.t('repos')); ecrit('compte', el.compte, ''); ecrit('i1', el.i1, ''); ecrit('i2', el.i2, ''); }
    if (e === 'fin') { ecrit('mot', el.mot, popA && !M.reduit ? '' : M.t('pop')); ecrit('compte', el.compte, ''); }
    if (e !== 'fin') { popA = 0; popDit = false; root.classList.remove('sp-finie'); }
    calmeFs();
    if (e === 'fin') sombre.fin(); else sombre.maj();   // 12-12 : l'écran noir ne couvre que la séance en cours
    lance();
  }
  function demarre() {
    M.debloque(); tais(); ambiance('part'); gesteA = performance.now();
    if (reg.guide === 'voix' && V) V.prepare(M.ac());
    if (sonore()) M.prepare([M.base + 'gongs/bol.mp3']);
    construit();
    total = reg.duree ? Math.ceil(reg.duree * 60 / cycle) * cycle : Infinity;
    L0 = Ld; t0 = performance.now() + (PREP + 0.15) * 1000; eVis = -PREP - 0.15;
    prochain = -1; bolPrevu = false; vuK = null; prevus = [];
    el.fin.hidden = true;
    M.eveil(true);
    M.mesure('debut', { rythme: code(), minutes: reg.duree });
    mode('cours'); dire(M.t('dire_debut'));
    tic(performance.now());
    attendSon(0);
  }
  function attendSon(n) {       // la première consigne (dans 150 ms) est programmée dès que l'horloge audio tourne
    if (etat !== 'cours' || prochain > -1 || !sonore() || n > 20) return;
    programme(performance.now());
    if (prochain === -1) setTimeout(function () { attendSon(n + 1); }, 15);
  }
  // 26-12 : en pause, l'écran est rendu au téléphone (comme le mandala et la respiration guidée) ; il est repris à la reprise
  function pause() { pauseA = performance.now(); annule(false); bolPrevu = false; ambiance('pause'); mode('pause'); M.eveil(false); dire(M.t('dire_pause')); }
  function reprend() {
    M.debloque(); ambiance('reprend'); gesteA = performance.now();
    var now = performance.now(); t0 += now - pauseA;
    etat = 'cours'; var e = ecoule(now);
    prochain = e < 0 ? 0 : position(e).k + 1;
    mode('cours'); M.eveil(true); tic(now);
  }
  function stop() {
    var e = ecoule(performance.now());
    annule(true); M.eveil(false); document.title = titre0; ambiance('stop');
    M.mesure('stop', { rythme: code(), minutes: Math.round(Math.max(0, e) / 60) });
    mode('repos');
  }
  function termine() {
    var n = Math.round(total / cycle), S = M.lit('sphere_stats', { n: 0, m: 0 }) || { n: 0, m: 0 };
    S.n += 1; S.m += Math.round(total / 60); M.garde('sphere_stats', S);
    var tardif = ecoule(performance.now()) - total > 1;   // 12-12 (B3) : finie pendant une absence
    finSons(); M.eveil(false); document.title = titre0; eVis = total; ambiance('fin');
    el.finT.textContent = M.t(pluriel(n) ? 'fin_tn' : 'fin_t1', { n: n });
    el.s1.textContent = M.t('stats_min', { n: Math.max(1, Math.round(total / 60)) });
    el.s2.textContent = M.t('stats_rythme', { r: code() });
    el.s3.textContent = M.t('stats_ici', { n: S.n });
    var it = (C.intention || {})[reg.rythme] || 'calme';
    Array.prototype.forEach.call(root.querySelectorAll('.sp-med'), function (x) { x.hidden = x.getAttribute('data-i') !== it; });
    ecrit('i1', el.i1, ''); ecrit('i2', el.i2, '');
    kFin = KMIN + (KMAX - KMIN) * (1 - Ld); popDit = false;
    popA = M.reduit ? 0 : performance.now() / 1000 + ENFLE;      // la bulle enfle 0,45 s puis éclate
    if (popA && !tardif) bruitPop(ENFLE);
    mode('fin');
    var montre = function () {
      if (etat !== 'fin') return;
      root.classList.add('sp-finie');
      if (root.classList.contains('sp-fs')) pleinEcran(false);
      el.fin.hidden = false;
      try { el.fin.focus({ preventScroll: true }); } catch (e) {}
      try { var r = el.fin.getBoundingClientRect(); if (r.top > window.innerHeight || r.bottom < 0) el.fin.scrollIntoView({ block: 'nearest', behavior: M.reduit ? 'auto' : 'smooth' }); } catch (e) {}
    };
    if (M.reduit) montre(); else setTimeout(montre, root.classList.contains('sp-fs') ? 3000 : 1900);   // le temps de voir la bulle éclater
    dire(M.t('dire_fin'));
    M.mesure('fin', { rythme: code(), minutes: Math.round(total / 60) });
  }

  // ───────────── plein écran (vrai, sinon fenêtre entière en CSS : iPhone) ─────────────
  var calmeT = 0;
  function pleinEcran(on) {
    var doc = document, fe = doc.fullscreenElement || doc.webkitFullscreenElement;
    if (on) {
      var f = root.requestFullscreen || root.webkitRequestFullscreen;
      if (f && !fe) { try { var r = f.call(root); if (r && r.catch) r.catch(function () {}); } catch (e) {} }
    } else if (fe) { try { var x = (doc.exitFullscreen || doc.webkitExitFullscreen).call(doc); if (x && x.catch) x.catch(function () {}); } catch (e) {} }
    classeFs(on);
  }
  function classeFs(on) {
    root.classList.toggle('sp-fs', on);
    document.documentElement.classList.toggle('sp-fs-on', on);
    el.pe.setAttribute('aria-pressed', on ? 'true' : 'false');
    var t = on ? M.t('quitter') : M.t('plein'); el.pe.setAttribute('aria-label', t); el.pe.title = t;
    setTimeout(taille, 60); calmeFs();
  }
  function calmeFs() {          // en plein écran, pendant la séance, les commandes s'effacent après 3 s sans geste
    clearTimeout(calmeT); root.classList.remove('sp-calme');
    if (etat === 'cours' && root.classList.contains('sp-fs')) calmeT = setTimeout(function () { if (etat === 'cours') root.classList.add('sp-calme'); }, 3000);
  }
  ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (ev) {
    document.addEventListener(ev, function () {
      var fe = document.fullscreenElement || document.webkitFullscreenElement;
      if (!fe && root.classList.contains('sp-fs')) classeFs(false);
    });
  });
  ['pointermove', 'pointerdown', 'keydown'].forEach(function (ev) { root.addEventListener(ev, function () { if (root.classList.contains('sp-fs')) calmeFs(); }); });

  // ───────────── réglages : affichage et gestes ─────────────
  function coche(nom, v) { var x = root.querySelector('input[name=sp-' + nom + '][value="' + v + '"]'); if (x) x.checked = true; }
  var app = false, touche = false;   // dans l'app (modeApp) ; un doigt s'est déjà posé sur l'outil
  function valeur(v) { return v ? nb(v) + '\u00a0s' : M.t('sans'); }
  function libre() {            // les quatre temps ; sur le site seulement avec le rythme libre, dans l'app toujours
    var s = secs(), montre = app || reg.rythme === 'libre', n = Math.round(600 / cycle) / 10;
    el.libre.hidden = el.cycle.hidden = !montre;
    el.apnee.hidden = !app && !(montre || s[1] || s[3]);
    Array.prototype.forEach.call(el.libre.querySelectorAll('.sp-pas'), function (d) {
      var i = +d.getAttribute('data-i'), b = C.bornes[i];
      d.querySelector('output').textContent = valeur(s[i]);
      d.classList.toggle('sans', !s[i]); d.classList.toggle('on', i % 2 === 1 && s[i] > 0);
      d.querySelector('.sp-m').disabled = s[i] <= b[0];
      d.querySelector('.sp-p').disabled = s[i] >= b[1];
    });
    el.cycle.textContent = M.t((M.lang === 'fr' ? n < 2 : n === 1) ? 'cycle1' : 'cyclen', { s: nb(cycle), n: nb(n) });
    tient(true);
  }
  /* Grand texte ou petit écran, rien n'est coupé et les boutons restent ronds : la durée passe au-dessus de ses deux
     boutons (sp-serre), les rythmes prêts vont par deux (sp-deux), les durées par trois (sp-trois). `plus` : sans revenir en
     arrière, au fil des appuis. */
  function trop(sel) {          // un texte arrive à moins de 5 points d'un bord de sa case
    var L = root.querySelectorAll(sel), g = document.createRange();
    for (var i = 0; i < L.length; i++) if (L[i].clientWidth) {
      g.selectNodeContents(L[i]);
      if (g.getBoundingClientRect().width > L[i].clientWidth - 10) return true;
    }
    return false;
  }
  function tient(plus) {
    var c = root.classList, i;
    if (!plus) c.remove('sp-serre', 'sp-deux', 'sp-trois');
    var L = root.querySelectorAll('.sp-pas div');
    if (!c.contains('sp-serre')) for (i = 0; i < L.length; i++) {
      var k = L[i].children, w = 8; for (var j = 0; j < k.length; j++) w += k[j].offsetWidth;
      if (L[i].clientWidth && w > L[i].clientWidth + 1) { c.add('sp-serre'); break; }
    }
    if (!c.contains('sp-deux') && trop('.sp-rythmes label')) c.add('sp-deux');
    if (!c.contains('sp-trois') && trop('.sp-f-duree label')) c.add('sp-trois');
  }
  function modeApp() {          // les cases en premier, puis les rythmes prêts, « Libre » en tête
    if (app || !M.app || etat !== 'repos') return;
    app = true; root.classList.add('sp-app');
    var r = $('.sp-rythmes'), i = $('#sp-r-libre'), l = i.nextElementSibling;
    r.insertBefore(l, r.firstChild); r.insertBefore(i, l);
    [el.libre, el.cycle, el.apnee].forEach(function (x) { r.parentNode.insertBefore(x, r); });
    if (!h0 && !touche && R0.v !== 2) rythme('libre'); else libre();
  }
  function theme() {
    root.setAttribute('data-theme', reg.theme);
    root.style.setProperty('--sp-h', C.themes[reg.theme][3].join(','));
  }
  function rythme(k) { reg.rythme = k; coche('rythme', k); construit(); libre(); detail(); garde(); dessine(performance.now() / 1000); }
  function detail() {           // « Inspire 5 s · Expire 7 s » sous la vitesse ; le réglage est caché pour le rythme libre
    if (el.fv) el.fv.hidden = reg.rythme === 'libre';
    if (el.vd) el.vd.textContent = phases.map(function (p) { return T.phases[p.n] + '\u00a0' + nb(p.d) + '\u00a0s'; }).join(' · ');
  }
  /* La vitesse, au repos comme pendant la séance. En séance : même phase, même part déjà faite de cette phase, sur le
     nouveau rythme ; les sons prévus sont retirés (le mot en cours finit) puis reprogrammés depuis la phase suivante.
     Le temps restant ne bouge pas (au cycle entier le plus proche, jamais avant la fin du cycle en cours). Pendant
     l'expiration d'ouverture, la durée est recomptée sur le nouveau rythme. */
  function vitesse(v) {
    if (!C.vitesses || !C.vitesses.rythmes[v] || v === reg.vitesse) return;
    var now = performance.now(), seance = etat === 'cours' || etat === 'pause', e = seance ? ecoule(now) : 0;
    var p = seance && e >= 0 ? position(e) : null, n0 = phases.length, reste = total - Math.max(0, e);
    reg.vitesse = v; coche('vitesse', v); garde();
    construit(); libre(); detail();
    if (seance) {
      if (p) {
        var c = Math.floor(p.k / n0), i = p.k % n0, e2 = c * cycle + phases[i].debut + p.f * phases[i].d;
        t0 = (etat === 'pause' ? pauseA : now) - e2 * 1000;
        if (isFinite(total)) total = Math.max(c + 1, Math.round((e2 + reste) / cycle)) * cycle;
      } else if (reg.duree) total = Math.ceil(reg.duree * 60 / cycle) * cycle;
      if (etat === 'cours') {
        annule(false); bolPrevu = false;
        prochain = p ? p.k + 1 : Math.min(prochain, 0);   // -1 : la première consigne attend encore l'horloge audio
        tic(now);
      } else {
        infos(eVis = ecoule(now));      // en pause, pas de seconde affichée : elle revient à la reprise
      }
    }
    dessine(now / 1000);
  }
  coche('duree', reg.duree); coche('guide', reg.guide); coche('theme', reg.theme); coche('vitesse', reg.vitesse); coche('ambiance', reg.ambiance);
  rythme(reg.rythme); theme();

  root.addEventListener('change', function (e) {
    var x = e.target; if (!x || !x.name) return;
    if (x.name === 'sp-rythme') { lien = false; rythme(x.value); }
    else if (x.name === 'sp-duree') { reg.duree = +x.value; garde(); }
    else if (x.name === 'sp-vitesse') vitesse(x.value);
    else if (x.name === 'sp-guide') {
      reg.guide = x.value; garde();
      tais();
      if (etat === 'cours') { annule(false); M.debloque(); prochain = position(ecoule(performance.now())).k + 1; bolPrevu = false; programme(performance.now()); }
      else if (x.value === 'voix') {     // au repos : on l'entend une fois (« Inspire »)
        M.debloque(); var c = M.ac();
        if (V && c) { V.prepare(c); apercu = V.dit(c, 'inspire', V.heure(c, performance.now()), c.currentTime + 6, 0.9, null, 3); }
        else M.voix('inspire', 0.9);
      }
      else if (x.value === 'note') { M.debloque(); apercu = note('inspire', 0); }
    }
    else if (x.name === 'sp-ambiance') {   // 12-12 : en séance, la nouvelle boucle prend la place ; au repos, on l'entend 4 s
      reg.ambiance = x.value; garde();
      if (etat === 'cours') ambiance('part');
      else if (etat === 'pause') { if (amb) { amb.stop(1); amb = null; } }
      else essai();
    }
    else if (x.name === 'sp-theme') { reg.theme = x.value; garde(); theme(); dessine(performance.now() / 1000); }
  });
  el.libre.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button'); if (!b || b.disabled) return;
    // le temps touché va à la seconde entière d'après ou d'avant (8,5 → 9 ou 8) ; un rythme prêt devient ainsi un rythme libre
    var d = b.closest('.sp-pas'), i = +d.getAttribute('data-i'), s = secs().slice();
    s[i] = b.classList.contains('sp-p') ? Math.floor(s[i]) + 1 : Math.ceil(s[i]) - 1;
    reg.libre = s.map(borne); lien = false; rythme('libre');
    dire(d.getAttribute('data-n') + (M.lang === 'fr' ? '\u00a0: ' : ': ') + valeur(reg.libre[i]));
  });
  el.go.addEventListener('click', function () {
    if (etat === 'repos') demarre(); else if (etat === 'cours') pause(); else if (etat === 'pause') reprend();
  });
  el.stop.addEventListener('click', stop);
  el.encore.addEventListener('click', function () {
    el.fin.hidden = true; mode('repos');
    try { el.go.focus({ preventScroll: true }); } catch (e) {}
  });
  el.pe.addEventListener('click', function () { pleinEcran(!root.classList.contains('sp-fs')); });
  if (el.yeux) el.yeux.addEventListener('change', function () {   // 12-12 : yeux fermés en pleine séance, les notes suivent aussitôt
    if (etat !== 'cours') return;
    var now = performance.now(), e = ecoule(now);
    annule(false); M.debloque(); prochain = e < 0 ? 0 : position(e).k + 1; bolPrevu = false; programme(now);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && root.classList.contains('sp-fs')) { pleinEcran(false); return; }
    if (e.code !== 'Space' || etat === 'fin' || (e.target.closest && e.target.closest('input,button,a,textarea,select,label,summary'))) return;
    var r = root.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) return;
    e.preventDefault(); el.go.click();
  });
  // liens du texte (« Essayer… ») : ils règlent le rythme
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-ot]'); if (!a) return;
    var v = a.getAttribute('data-ot'), k = v === 'libre' ? 'libre' : C.codes[v];
    if (k && (etat === 'repos' || etat === 'fin')) { if (etat === 'fin') { el.fin.hidden = true; mode('repos'); } lien = false; rythme(k); }
  });
  // les consignes (60 à 80 Ko) sont chargées quand la page est au calme, ou au premier geste dans l'outil : la première
  // part à l'heure dès le clic sur Commencer
  root.addEventListener('pointerdown', precharge, { passive: true });
  root.addEventListener('pointerdown', function () { touche = true; }, { passive: true });
  var auCalme = function () { if ('requestIdleCallback' in window) requestIdleCallback(precharge, { timeout: 4000 }); else setTimeout(precharge, 1500); };
  if (document.readyState === 'complete') auCalme(); else window.addEventListener('load', auCalme);
  // retour au premier plan : les sons à venir sont reprogrammés (l'iPhone met en sommeil l'horloge audio d'un téléphone
  // verrouillé, elle a pu prendre du retard). 12-12 : c'est recale() qui le fait, appelée par commun.js. M.ac() relance le son.
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) {
      if (etat === 'cours') {
        var now = performance.now();
        if (sonore() && M.ac() && !M.surReprise) { annule(false); var e = ecoule(now); prochain = e < 0 ? 0 : position(e).k + 1; bolPrevu = false; }
        tic(now); if (etat === 'cours') M.eveil(true);   // 26-12 : finie pendant l'absence, l'écran reste rendu
      }
      lance();
    }
    else if (etat === 'cours') programme(performance.now());
  });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) lance(); }).observe(el.scene);
  }
  if ('ResizeObserver' in window) new ResizeObserver(function () { taille(); }).observe(el.scene);
  else window.addEventListener('resize', taille);
  if (window.MDFemme && C.femme) {
    try {
      F = window.MDFemme({ cv: el.gl, img: el.femme, atlas: C.femme.atlas, geo: C.femme.geo, vue: C.femme.vue,
        pret: function () { root.classList.add('sp-ok'); dessine(performance.now() / 1000); lance(); },
        perdu: function () { root.classList.remove('sp-ok'); } });
    } catch (e) { F = null; }
  }
  if ('ResizeObserver' in window) new ResizeObserver(function () { tient(); }).observe($('.sp-r'));
  else window.addEventListener('resize', function () { tient(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { tient(); });
  taille(); mode('repos');
  // l'app se fait connaître avant la page (iPhone) ou jusqu'à 1 s après son chargement (Android)
  modeApp(); document.addEventListener('DOMContentLoaded', modeApp);
  window.addEventListener('load', function () { modeApp(); setTimeout(modeApp, 1100); });
})();
