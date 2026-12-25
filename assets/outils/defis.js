/* MeditaDream · défi 30 jours et défi 21 jours (11-12-2026). Dépend de commun.js (window.MDO), de defis/suivi.js (window.MDO_DEFIS) et de
   defis/scenes.js (window.MDO_SCENES), chargés avant.
   Composer (thème, minutes par jour, date de début) → le défi : carte du jour (l'étape de la plante, le geste, des méditations à
   choisir, pourquoi ça marche, ce que tu entraînes), note du jour, bilans (jours 7, 14, 21 et dernier jour), grille à cocher,
   compétences acquises, série en cours (flamme), partage, carte image (canvas), rappels d'agenda (.ics fabriqué ici), dragon de l'app.
   Réglages (MDO.D.defis) : cle (mdo_<cle>), n (durée de la page), anciennes (durées choisies ici avant le 18-12 : ces défis continuent),
   nFixe (21, ou 0), modele (ordre des cartes du défi 21 jours), semaines (grille en trois semaines), habitudes, etapes, questions.
   Même choix = même défi : tirage à graine (MDO.melange) ; les défis déjà commencés gardent leurs cartes.
   L'adresse #calme-30-5 prépare ce défi-là (une ancienne adresse #calme-14-5 garde son thème et ses minutes).
   Ce navigateur seulement : mdo_<cle> = {th, n, m, debut:'2026-12-11', faits:[1,2,4], notes:{'2':'…'}, id, auto, decoches, seances, choix} ;
   mdo_<cle>_choix = dernier choix.
   Mesure : MDO.mesure('debut' | 'jour' | 'fin' | 'ics' | 'carte' | 'note' | 'lien', {jours, theme, minutes}).
   12-12 : jour de grâce (une fois par semaine, un oubli ne casse pas la série : chaine) ; défi suivant à la fin (suiteChoix : 21 → 30
   même thème, 30 → un autre thème ; #thème-30-min aussi sans recharger la page) ; carte « Défi 21 jours réussi » quand tout est fait ;
   liens d'outils déjà réglés (reglage).
   Dessins peints (images dans les <template> de la page, alt et titres dans sa langue) ; cases en lanternes de papier qui s'allument ;
   carte à partager peinte avec ces images. Les lumières (braises, lanternes célestes) sont dans defis/lumieres.js : événement
   « df:allume » sur la racine.
   18-12 : suivi commun (defis/suivi.js).
   - Chaque jour propose 2 ou 3 méditations du thème et du temps choisis (proposees, medits) ; 20 et 30 min selon le thème. On peut en
     choisir une autre dans tout le catalogue (etat.choix, panneau de suivi.js) : elle passe en tête.
   - Une méditation terminée dans l'app, quelle qu'elle soit, coche son jour (synchro) ; un jour décoché à la main ne se recoche jamais seul.
   - Reprise : l'état gardé est relu au retour sur la page (relire) ; une ancre #thème-jours-min n'efface jamais un défi en cours.
   - Défi fini, terminé, changé ou recommencé → mdo_defis_archive et « Tes défis passés ».
   - La plante (defis/scenes.js) suit l'événement « df:maj » sur la racine, à chaque changement : {faits, jours, jour, cle, theme, id} (jour :
     le jour d'aujourd'hui, qui peut être < 1 ou > jours ; autre défi = autre id) ; jours : 0 → on compose, elle joue le film du défi.
     data-faits, data-jours et --df-f (de 0 à 1) sont aussi sur la racine. Sur la carte à télécharger : MDO_DEFIS.decor.
   - Le nom d'un jour est celui de ce qui pousse ce jour-là (S.etape) ; le geste à faire vient ensuite (.df-jp).
   18-12 (soir, relecture) : la note est gardée presque à chaque frappe (noteVite) ; la date de départ proposée suit le jour quand
   la page reste ouverte (debutDuJour) ; le fichier d'agenda saute les jours déjà cochés (ics).
   24-12 : « Mettre en pause » (metEnPause) : le défi attend, un autre peut commencer. Il revient au même jour (reprendre), depuis « Tes
   défis en pause » (suivi.js) ou par l'adresse #reprendre-<id>. Composer un autre défi met aussi en pause celui qui est en cours. « Changer
   de thème » ne reste que pour un défi terminé. Les dates des jours se demandent à S.dateDe, qui connaît les pauses. */
(function () {
  'use strict';
  var M = window.MDO, S = window.MDO_DEFIS; if (!M || !S) return;
  var root = document.querySelector('.df[data-v]'); if (!root) return;
  var D = M.D.defis || {}, B = D.banque || {}, lang = M.lang || document.documentElement.lang || 'fr';
  var KEY = D.cle || 'defis', FIXE = +D.nFixe || 0, N = FIXE || +D.n || 30, DUREES = [N].concat(D.anciennes || []), MOD = D.modele || null, ET = D.etapes || [], QS = D.questions || [];
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var BAS = { 3: 3, 5: 3, 10: 5, 15: 10, 20: 15, 30: 20 };   // première étape : un palier plus doux
  var etat = null, plan = [], sel = 1, chgT = 0, creT = 0, refT = 0, noteT = 0, noteJ = 0, vuJ = 0;
  var noteV = null, viteT = 0, debutMis = '';   // note d'avant la frappe (null : rien en attente) ; date de départ mise par la page
  var CREER = $('.df-creer').textContent;
  if (M.reduit) root.classList.add('df-fixe');

  // ───────────── petits outils ─────────────
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function deux(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + deux(d.getMonth() + 1) + '-' + deux(d.getDate()); }
  function lit(s) { var p = String(s || '').split('-'); return new Date(+p[0], (+p[1] || 1) - 1, +p[2] || 1, 12); }
  function ajoute(d, j) { var x = new Date(d.getTime()); x.setDate(x.getDate() + j); return x; }
  function er(s) { return lang === 'fr' ? String(s).replace(/(^|\s)1(?=\s[a-zéû])/, function (m, a) { return a + '1er'; }) : s; }   // « 1er janvier »
  function jourAuj() { return Math.round((lit(iso(new Date())) - lit(etat.debut)) / 864e5) + 1; }
  function graine(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function dateJ(j, long) { return date(lit(S.dateDe(etat, j)), long); }
  function date(d, jour) { return er(new Intl.DateTimeFormat(lang, jour ? { weekday: 'long', day: 'numeric', month: 'long' } : { day: 'numeric', month: 'long' }).format(d)); }
  function titreS(id) { var t = $('template[data-s="' + id + '"]'), b = t && t.content.querySelector('b'); return b ? b.textContent : M.t('app_t'); }
  function nom(th) { return ((B.themes || {})[th] || {}).nom || th; }
  function slug(s) { return String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  function cle() { return etat.th + '-' + etat.n + '-' + etat.m; }
  function val(n) { var x = $('input[name=' + n + ']:checked'); return x ? x.value : ''; }
  function coche(n, v) { var x = $('input[name=' + n + '][value="' + v + '"]'); if (x) x.checked = true; }
  function dire(t) { var d = $('.df-dire'); d.textContent = ''; setTimeout(function () { d.textContent = t; }, 60); }
  function fait(j) { return etat.faits.indexOf(j) >= 0; }
  function boucle() { return etat.faits.length >= etat.n || jourAuj() >= etat.n; }   // dernier jour atteint : carte et partage de fin
  function fiche() { return { cle: KEY, jours: etat.n, theme: etat.th, minutes: etat.m, titre: titreDefi() }; }
  function titreDefi() { return M.t('titre_defi', { n: etat.n, theme: nom(etat.th) }); }
  function clos() { return etat.faits.length >= etat.n || jourAuj() > etat.n; }   // tous les jours faits, ou dernier jour passé
  function garde() { S.garde(KEY, etat); S.archive(etat, fiche()); }   // 18-12 : défi terminé → aussi dans les défis passés
  function tt(k, v, d) { var s = M.t(k, v); return s === k ? (d == null ? '' : d) : s; }   // libellé facultatif
  function pop(el) { if (M.reduit || !el) return; el.classList.remove('df-pop'); void el.offsetWidth; el.classList.add('df-pop'); }
  function valide(x) {
    return x && (B.themes || {})[x.th] && DUREES.indexOf(+x.n) >= 0 && (D.minutes || []).indexOf(+x.m) >= 0 && /^\d{4}-\d\d-\d\d$/.test(x.debut || '');
  }
  function propres(n, x) {   // notes gardées : jours du défi, 2 000 signes au plus
    var out = {};
    if (x && typeof x === 'object') Object.keys(x).forEach(function (k) { var j = +k, v = x[k]; if (j >= 1 && j <= n && typeof v === 'string' && v.trim()) out[j] = S.note.propre(v); });
    return out;
  }
  function charge(x) {   // défi gardé → état complet, champs toujours dans le même ordre ; null s'il n'y en a pas
    if (!valide(x)) return null;
    return S.prepare({ th: x.th, n: +x.n, m: +x.m, debut: x.debut, faits: x.faits, notes: propres(+x.n, x.notes), id: x.id, auto: x.auto, decoches: x.decoches, seances: x.seances, choix: x.choix, pauses: x.pauses }, KEY, +x.n);
  }
  function telecharge(blob, nomFichier) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nomFichier;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
  }
  function nomJour(j) { return S.etape(etat, j); }   // l'étape de la plante que ce jour apporte
  function etapeH(p) {   // on voit « 1 Les premières pousses », un lecteur d'écran dit « Étape 1 · … »
    if (etat && etat.n !== N && ET[p]) return '<span>' + E(M.t('etape_k', { n: p + 1, nom: '' }).replace(/[\s·:–—-]+$/, '')) + '</span>';   // 18-12 (nuit) : un défi d'avant de 7, 14 ou 21 jours a une autre plante : « Étape 2 », sans le nom du jardin
    return ET[p] ? '<i class="df-no" aria-hidden="true">' + (p + 1) + '</i><span><span class="ot-sr">' + E(M.t('etape_k', { n: p + 1, nom: '' })) + '</span>' + E(ET[p]) + '</span>' : '';
  }

  // ───────────── le défi : même choix, même défi ─────────────
  function fabrique(th, n, m) {
    var T = (B.themes || {})[th] || {}, cartes = T.cartes || [], g = graine(th + '|' + n + '|' + m);
    var phases = [[0, 1, 2], [3, 4, 5, 6], [7, 8, 9]].map(function (ix, k) { return M.melange(ix.filter(function (i) { return cartes[i]; }), g + k + 1); });
    var commun = M.melange((B.commun || []).map(function (_, i) { return i; }), g + 5);
    var outs = M.melange(((D.outilsTheme || {})[th] || []).filter(function (k) { return (D.outils || {})[k] && (B.outils || {})[k]; }), g + 7);
    var tout = minApp((D.seances || {})[th]).filter(function (s) { return $('template[data-s="' + s.id + '"]'); });
    var ses = m > 15 ? bassin(th, m) : tout.filter(function (s) { return s.min <= m + (m <= 5 ? 2 : 3); });   // 18-12 : 20 et 30 min
    if (!ses.length) ses = tout.slice().sort(function (a, b) { return a.min - b.min; }).slice(0, 2);
    ses = M.melange(ses, g + 9);
    var rang = {}, p0 = Math.ceil(n * 0.3), io = 0, is = 0, ic = 0, out = [], mod = MOD && MOD.length === n ? MOD : null, H = D.habitudes || [];
    function carteDe(ph) { return phases[ph].length ? cartes[phases[ph].shift()] : (B.commun || [])[commun[ic++ % Math.max(1, commun.length)]]; }
    for (var j = 0; j < n; j++) {
      // défi 21 jours : une étape par semaine, ordre fixé par le modèle ; sinon l'ordre d'origine (cartes inchangées)
      var ph = mod ? Math.min(2, Math.floor(j / 7)) : j < p0 ? 0 : j < n - p0 ? 1 : 2;
      var t = mod ? mod[j] : j === 0 ? 'intro' : j === n - 1 ? 'fin' : j % 3 === 2 && ses.length ? 'app' : j % 4 === 1 ? 'outil' : 't';
      var x = { j: j + 1, ph: ph, min: ph === 0 ? (BAS[m] || m) : m, k: 'pratique' };
      x.m0 = x.min; x.i = rang[x.m0] = x.m0 in rang ? rang[x.m0] + 1 : 0;   // temps voulu ce jour-là, et rang parmi les jours de ce temps
      if (t === 'intro') x.c = T.intro;
      else if (t === 'fin') x.c = T.fin;
      else if (t === 'app' && ses.length) { x.k = 'app'; x.s = ses[is++ % ses.length]; x.min = x.s.min; x.pa = (B.app || [])[ph]; }
      else if (t === 'outil' && outs.length) { x.k = 'outil'; x.o = outs[io++ % outs.length]; x.c = B.outils[x.o]; }
      else if (t.charAt(0) === 'h' && H[+t.charAt(1)]) { x.k = 'habitude'; x.c = H[+t.charAt(1)]; }
      else x.c = carteDe(ph);
      if (!x.c && x.k !== 'app') x.c = ['', ''];
      out.push(x);
    }
    return out;
  }
  // 18-12 : 2 ou 3 méditations proposées chaque jour, du thème et du temps choisis, prises dans tout le catalogue (D.choix).
  // Même défi = mêmes propositions, qui tournent de jour en jour ; dans l'app, les séances ouvertes passent d'abord.
  // La première a le temps choisi ; les deux autres viennent d'un choix plus large, pour varier pendant tout le défi.
  function minApp(l) { return (l || []).map(function (s) { return { id: s.id, min: M.minutesDe(s.id, s.min) }; }); }   // 18-12 (nuit) : la durée que l'app donne à cette séance, dans sa langue
  function bassin(th, m, varie) {   // durées qui vont avec m minutes (D.fenetres), plus larges s'il y a moins de 3 séances (ou de `varie`)
    var f = (D.fenetres || {})[m] || [m - 3, m + 3], C = minApp((D.choix || {})[th]).filter(function (s) { return $('template[data-s="' + s.id + '"]'); }).concat(S.plusTheme(th)), l = [];
    for (var k = 0; k < (varie ? m < 10 ? 5 : m < 30 ? 4 : 8 : 15) && l.length < Math.min(varie || 3, C.length); k++) l = C.filter(function (s) { return s.min >= f[0] - k && s.min <= f[1] + k; });
    return l;
  }
  function proposees(x) {
    var g = graine(cle() + '|' + x.m0), L = melees(bassin(etat.th, x.m0), g), O = L.filter(S.ouverte), V = melees(bassin(etat.th, x.m0, 10), g + 1).filter(S.ouverte), out = [], i;
    function melees(l, n) { return M.melange(l, n).map(function (s) { return s.id; }); }
    function met(id) { if (out.length < 3 && out.indexOf(id) < 0) out.push(id); }
    if (x.k === 'app' && S.ouverte(x.s.id)) met(x.s.id);
    else if (O.length) met(O[x.i % O.length]);
    for (i = 0; i < V.length; i++) met(V[(x.i * 2 + i) % V.length]);
    O.forEach(met);
    if (out.length < 2) minApp((D.choix || {})[etat.th]).filter(function (s) { return S.ouverte(s.id) && $('template[data-s="' + s.id + '"]'); })   // trop de séances verrouillées : les plus proches en durée
      .sort(function (a, b) { return Math.abs(a.min - x.m0) - Math.abs(b.min - x.m0); }).forEach(function (s) { met(s.id); });
    if (out.length < 2) L.forEach(met);
    return out;
  }
  function medits() {   // les méditations du jour affiché
    var b = $('.df-med'), x = plan[sel - 1], l = proposees(x), tete = x.k === 'app' && l[0] === x.s.id, ch = S.choisie(etat, sel), h = '';
    if (ch) { l = l.filter(function (id) { return id !== ch; }).slice(0, 2); tete = false; h = S.choisieH(etat, sel); }
    function titre(k) { return '<p class="df-mt">' + E(M.t(k)) + '</p>'; }
    if (tete) h = '<ul class="ot-med">' + S.carte(l.shift()) + '</ul>';
    if (l.length) h += titre(tete || ch ? 'sv_ou' : 'sv_choisis') + '<ul class="ot-med">' + l.map(S.carte).join('') + '</ul>';
    h += S.choisirH();
    if (sel === jourAuj() && !fait(sel) && etat.decoches.indexOf(sel) < 0 && (window.__mdApp || {}).v >= 2) h += '<p class="df-ma">' + E(M.t('sv_seule')) + '</p>';
    b.innerHTML = h; b.hidden = !h;
    S.mentions(b);
  }
  function bilans(n) { var b = []; for (var j = 7; j <= n - 7; j += 7) b.push(j); b.push(n); return b; }
  function pq(x) { return x.k === 'app' ? (x.pa || [])[0] || '' : (x.c || [])[2] || ''; }
  function aq(x) { return x.k === 'app' ? (x.pa || [])[1] || '' : (x.c || [])[3] || ''; }
  function acquis(de, a, seulFaits) {   // compétences des jours de → a : [{t, ok, ph}], sans doublon
    var vus = {}, out = [];
    plan.slice(de - 1, a).forEach(function (x) {
      var t = aq(x), k = t.toLowerCase(); if (!t) return;
      if (!(k in vus)) { vus[k] = out.length; out.push({ t: t, ok: false, ph: x.ph }); }
      if (fait(x.j)) out[vus[k]].ok = true;
    });
    return seulFaits ? out.filter(function (c) { return c.ok; }) : out;
  }
  function notesDe(de, a) {
    var out = [];
    for (var j = de; j <= a; j++) if ((etat.notes || {})[j]) out.push({ j: j, t: etat.notes[j] });
    return out;
  }
  // 12-12 : un jour de grâce par semaine du défi (jours 1-7, 8-14…) : un seul oubli dans la semaine ne casse pas la série,
  // deux oublis de suite si. Le jour de grâce ne compte pas comme fait. chaine(a) remonte depuis le jour a :
  // {s : jours faits de la série, g : jour de grâce qui la relie, le plus récent}.
  function chaine(a) {
    var s = 0, pris = {}, att = 0, g = 0;
    for (var j = a; j >= 1; j--) {
      if (fait(j)) { s++; if (att && !g) g = att; att = 0; continue; }
      var w = Math.floor((j - 1) / 7);
      if (pris[w] || att) break;
      pris[w] = 1; att = j;
    }
    return { s: s, g: g };
  }
  function depart(n) { var a = Math.min(jourAuj(), n); return fait(a) ? a : a - 1; }
  function record() { var r = 0; for (var j = 1; j <= etat.n; j++) if (fait(j)) r = Math.max(r, chaine(j).s); return r; }
  function kLib(x) {
    return x.k === 'app' ? M.t('k_app') : x.k === 'outil' ? M.t('k_outil') : x.k === 'habitude' ? tt('k_habitude', null, M.t('k_pratique')) : M.t('k_pratique');
  }

  // ───────────── affichage ─────────────
  function vue(v) {
    var la = v === 'defi' && !$('.df-defi').hidden;   // déjà à l'écran
    root.setAttribute('data-v', v);
    $('.df-compo').hidden = v !== 'compo'; $$('.df-defi').forEach(function (e) { e.hidden = v !== 'defi'; });
    S.entete(v === 'defi'); if (la) return;
    var el = v === 'compo' ? $('.df-compo') : $('.df-defi');
    el.classList.remove('df-v'); void el.offsetWidth; el.classList.add('df-v');
  }
  function versHaut() {
    var r = root.getBoundingClientRect();
    if (r.top < 60 || r.top > window.innerHeight * 0.45) window.scrollTo({ top: Math.max(0, window.pageYOffset + r.top - 76), behavior: M.reduit ? 'auto' : 'smooth' });
  }
  function majMinutes() {   // 18-12 : 20 et 30 min seulement si le thème a assez de séances de cette longueur
    var ok = (D.minutesTheme || {})[val('df-th')] || D.minutes || [], v = +val('df-m');
    $$('input[name=df-m]').forEach(function (i) { i.disabled = ok.indexOf(+i.value) < 0; $('label[for="' + i.id + '"]').hidden = i.disabled; });
    if (ok.indexOf(v) < 0) coche('df-m', Math.max.apply(null, ok.filter(function (m) { return m < v; }).concat(ok[0] || 5)));
  }
  function compo() {   // 18-12 : un défi en cours reste à portée de main, tout en haut
    vue('compo'); majMinutes(); root.setAttribute('data-faits', 0);
    try { root.dispatchEvent(new CustomEvent('df:maj', { detail: { faits: 0, jours: 0 } })); } catch (e) {}   // la scène joue le film du défi
    var b = $('.df-reprendre'); b.hidden = !etat;
    if (etat) b.innerHTML = '<b>' + E(M.t(clos() ? 'sv_revoir' : 'reprendre')) + '</b><small>' + E(titreDefi() + ' · ' + etape()) + '</small>';
    avertit(); S.passes('');
  }
  function choixPareil() { return !!etat && etat.th === val('df-th') && etat.n === N && etat.m === +val('df-m'); }
  function attendra() { return !!etat && S.rempli(etat) && S.pausable(etat, etat.n) && !choixPareil(); }   // composer ce défi-ci met l'autre en pause
  function avertit() { $('.sv-pe').hidden = !attendra(); }
  function medaille() {   // dessin du thème
    var m = $('.df-medaille'), t0 = $('template[data-i="' + etat.th + '"]'); if (m.getAttribute('data-k') === etat.th) return;
    m.innerHTML = t0 ? t0.innerHTML : ''; m.setAttribute('data-k', etat.th); m.title = nom(etat.th);
  }
  function afficheDefi(focus) {
    plan = fabrique(etat.th, etat.n, etat.m);
    var auj = jourAuj();
    sel = Math.max(1, Math.min(etat.n, auj));
    medaille();
    $('.df-titre').innerHTML = E(titreDefi()).replace(/^(.+?)\s·\s(.+)$/, '<span>$1</span><i> · </i><span>$2</span>');   // le thème passe dessous, en entier
    $('.df-sous').textContent = M.t('sous', { m: etat.m, d1: dateJ(1), d2: dateJ(etat.n) });
    var total = plan.reduce(function (s, x) { return s + x.min; }, 0);
    $('.df-dp').textContent = M.t('dragon_p', { total: total });
    $$('.df-stades li').forEach(function (li) { li.classList.toggle('ok', total >= +li.getAttribute('data-min')); });
    noteJ = 0; vuJ = auj; vue('defi'); maj(); S.passes(etat.id);
    if (focus) {
      versHaut();
      var h = $('.df-titre'); h.setAttribute('tabindex', '-1');
      try { h.focus({ preventScroll: true }); } catch (e) { h.focus(); }
    }
  }
  function etape() { var a = jourAuj(); return clos() ? M.t('termine') : a < 1 ? M.t('commence', { d: date(lit(etat.debut)) }) : M.t('jour_x', { n: a, t: etat.n }); }
  function serie() { return chaine(depart(etat.n)).s; }
  function grace() {   // le jour de grâce de cette semaine tient la série en cours
    var c = chaine(depart(etat.n)), a = Math.min(jourAuj(), etat.n);
    return c.s > 0 && c.g > 0 && Math.floor((c.g - 1) / 7) === Math.floor((a - 1) / 7);
  }
  function maj() {   // en-tête, progression, carte du jour, grille, compétences
    var auj = jourAuj(), f = etat.faits.length, s = serie();
    $('.df-k').textContent = auj < 1 ? M.t('commence', { d: date(lit(etat.debut)) }) : auj > etat.n ? M.t('termine') : M.t('jour_x', { n: auj, t: etat.n });
    $('.df-sn').textContent = s;
    $('.df-sl').textContent = s === 0 ? M.t('serie_0') : s === 1 ? M.t('serie_1') : M.t('serie_n', { n: s });
    $('.df-serie').classList.toggle('zero', s === 0);
    var gr = $('.df-grace'); if (gr) { gr.hidden = !(auj >= 1 && auj <= etat.n && grace()); gr.textContent = gr.hidden ? '' : tt('grace_ok').replace(/:\s+/, ':\n'); }
    root.style.setProperty('--df-f', (f / etat.n).toFixed(3)); root.classList.toggle('df-gagne', f >= etat.n);
    S.histoire(etat);
    var pz = S.pausable(etat, etat.n);   // plus de jour à vivre : rien à mettre en pause, « Changer de thème » revient
    $('.df-pauser').hidden = $('.sv-pa').hidden = !pz; $('.df-changer').hidden = pz;
    $('.df-rl').parentNode.hidden = !aVenir().length;   // plus aucun jour à rappeler : le bloc des rappels s'en va
    jour(sel);
    root.setAttribute('data-faits', f); root.setAttribute('data-jours', etat.n);
    try { root.dispatchEvent(new CustomEvent('df:maj', { detail: { faits: f, jours: etat.n, jour: auj, cle: KEY, theme: etat.th, id: etat.id } })); } catch (e) {}
  }
  function etiquette(x, auj) {
    var e = fait(x.j) ? 'etat_ok' : x.j === auj ? 'etat_auj' : x.j < auj ? 'etat_passe' : 'etat_futur';
    return M.t('cell', { n: x.j, etat: M.t(e), k: nomJour(x.j) + ', ' + kLib(x) }) + (bilans(etat.n).indexOf(x.j) >= 0 ? tt('cell_bilan') : '');
  }
  function semaines() { return D.semaines && etat.n % 7 === 0; }
  function grille() {
    var g = $('.df-grille'), auj = jourAuj(), wk = semaines(), cols = wk || etat.n !== 30 ? 7 : 10, h = '', bs = bilans(etat.n);
    plan.forEach(function (x) {
      if (wk && (x.j - 1) % 7 === 0) {   // en-tête de semaine : étape et jours faits
        var w = (x.j - 1) / 7, f = 0, p = Math.min(2, w);
        for (var i = x.j; i < x.j + 7; i++) if (fait(i)) f++;
        h += '<li class="df-wk' + (f === 7 ? ' plein' : '') + '"><b>' + E(M.t('semaine', { n: w + 1 })) + '</b>'
          + (ET[p] ? '<span>· ' + E(ET[p]) + '</span>' : '') + '<i>' + f + '/7</i></li>';
      }
      var cls = (fait(x.j) ? 'ok' : x.j === auj ? 'auj' : x.j < auj ? 'passe' : 'futur')
        + (x.k === 'app' ? ' k-a' : x.k === 'outil' ? ' k-o' : x.k === 'habitude' ? ' k-h' : '') + (x.j === sel ? ' sel' : '');
      h += '<li><button type="button" class="' + cls + '" data-j="' + x.j + '" aria-label="' + E(etiquette(x, auj)) + '"' + (x.j === sel ? ' aria-current="true"' : '') + '>'
        + '<i class="df-cg" aria-hidden="true"></i><i class="df-cl" aria-hidden="true"></i><span class="df-cn">' + x.j + '</span>'
        + (bs.indexOf(x.j) >= 0 ? '<i class="df-bs" aria-hidden="true"></i>' : '') + '</button></li>';
    });
    g.innerHTML = h;
    g.style.setProperty('--c', cols); g.style.setProperty('--cm', !wk && etat.n === 30 ? 6 : 7);
  }
  function acqBande() {   // tout ce que les jours faits ont entraîné
    var l = acquis(1, etat.n, true), ul = $('.df-acql');
    ul.innerHTML = l.map(function (c) { return '<li>' + puce(c.t) + '</li>'; }).join('');
    ul.hidden = !l.length; $('.df-acq0').hidden = !!l.length;
    $('.df-acqn').textContent = !l.length ? '' : l.length === 1 ? M.t('acq_1') : M.t('acq_n', { n: l.length });
  }
  function puce(t) { return '<span>' + E(t).replace(/[^\s<>]+-[^\s<>]+/g, '<span class="df-nw">$&</span>') + '</span>'; }   // jamais de mot coupé au trait d'union ; un seul bloc dans la pastille
  function chips(l) {
    return '<ul class="df-chips">' + l.map(function (c) {
      return c.ok ? '<li>' + puce(c.t) + '</li>' : '<li class="off">' + puce(c.t) + '<span class="ot-sr"> (' + E(M.t('bilan_rattraper')) + ')</span></li>';
    }).join('') + '</ul>';
  }
  function dessin(g) { var t = $('template[data-g="' + g + '"]'); return t ? t.innerHTML : ''; }
  function lanternes(de, a) {   // une lanterne par jour : allumée si le jour est fait
    var h = ''; for (var j = de; j <= a; j++) h += dessin(fait(j) ? 'on' : 'off');
    return '<span class="df-blr" aria-hidden="true">' + h + '</span>';
  }
  function noteLi(n) { return '<li><b>' + E(M.t('note_jour', { n: n.j })) + '</b><span class="sv-nt">' + E(n.t) + '</span></li>'; }
  function medit(de, a) { var l = S.seances(etat, de, a); return l.length ? '<p class="df-blm">' + E(S.total(l)) + '</p>' : ''; }   // 18-12 : méditations faites dans l'app
  function question(q) { return q ? '<div class="df-blq"><p class="df-blt">' + E(M.t('bilan_q')) + '</p><p>' + E(q) + '</p></div>' : ''; }
  // 12-12 : l'outil déjà réglé pour la carte du jour (adresses comprises par chaque outil)
  var SONS = { sommeil: 'pluie=60,nuit=25', calme: 'riviere=60', gratitude: 'oiseaux=45,riviere=35' };
  function reglage(o, min) {
    if (o === 'minuteur') return '#' + min;
    if (o === 'respiration') return '#coherence';
    if (o === 'sons') return '#' + (SONS[etat.th] || 'pluie=60');
    return '#outil';
  }
  function suiteChoix(bl) {   // 12-12 : le défi suivant selon la durée faite, avec le même thème et le même temps
    var ul = bl.querySelector('.df-suite'); if (!ul) return;
    var veut = { 7: 'defi14', 14: 'defi21', 21: 'defis30', 30: 'nouveau' }[etat.n], T = Object.keys(B.themes || {});
    $$('li[data-k]', ul).forEach(function (li) {
      var k = li.getAttribute('data-k'), a = li.querySelector('a'), base = a ? a.getAttribute('href').split('#')[0] : '';
      if (/^(defi14|defi21|defis30|nouveau)$/.test(k) && !FIXE && k !== veut) { li.parentNode.removeChild(li); return; }
      if (a && (k === 'defis30' || k === 'defis')) a.setAttribute('href', base + '#' + etat.th + '-30-' + etat.m);
      if (a && k === 'nouveau') a.setAttribute('href', base + '#' + (T[(T.indexOf(etat.th) + 1) % T.length] || etat.th) + '-30-' + etat.m);
    });
  }
  function bilan() {   // bilan de la semaine (jours 7, 14, 21) ou bilan final (dernier jour), sous la carte du jour
    var bl = $('.df-bilan'), bs = bilans(etat.n), i = bs.indexOf(sel);
    if (i < 0 || !ET.length) { bl.hidden = true; bl.innerHTML = ''; return; }
    var fin = sel === etat.n, auj = jourAuj(), h;
    bl.hidden = false; bl.classList.toggle('futur', sel > auj);
    if (sel > auj) {
      var d = dateJ(sel, true);
      bl.innerHTML = '<p class="df-blk">' + E(fin ? M.t('final_k') : M.t('bilan_k', { n: i + 1 })) + '</p>'
        + '<p class="df-blf" id="df-blh">' + E(fin ? M.t('final_futur', { d: d }) : M.t('bilan_futur', { n: i + 1, d: d })) + '</p>';
      return;
    }
    if (!fin) {
      var de = i ? bs[i - 1] + 1 : 1, l = acquis(de, sel), f = 0, N = notesDe(de, sel);
      for (var j = de; j <= sel; j++) if (fait(j)) f++;
      h = '<p class="df-blk">' + E(M.t('bilan_k', { n: i + 1 })) + '</p><h4 class="df-blh" id="df-blh">' + E(M.t('bilan_h')) + '</h4>'
        + (l.length ? chips(l) : '') + '<div class="df-bll">' + lanternes(de, sel) + '<p class="df-blf">' + E(M.t('bilan_jours', { f: f, t: sel - de + 1 })) + '</p></div>' + medit(de, sel)
        + '<div class="df-bln"><p class="df-blt">' + E(M.t('bilan_notes')) + '</p>'
        + (N.length ? '<ul>' + N.map(noteLi).join('') + '</ul>' : '<p class="df-bl0">' + E(M.t('bilan_sans_note')) + '</p>') + '</div>'
        + question(QS[Math.min(i, 2)]);
    } else {
      var tous = acquis(1, etat.n), ok = tous.filter(function (c) { return c.ok; }), NN = notesDe(1, etat.n), tpl = $('.df-suite-tpl');
      var stats = [[etat.faits.length + '/' + etat.n, M.t('final_faits'), 'faits'], [record(), M.t('final_record'), 'record'], [NN.length, M.t(NN.length === 1 ? 'final_note_1' : 'final_notes'), 'notes'], [ok.length, M.t(ok.length === 1 ? 'final_acq_1' : 'final_acq'), 'acq']];
      var bc = $('.df-act .df-carte'), bp = $('.df-act .df-partage');
      h = '<p class="df-blk">' + E(M.t('final_k')) + '</p><h4 class="df-blh" id="df-blh">' + E(M.t('final_h', { n: etat.n })) + '</h4>'
        + '<ul class="df-stats">' + stats.map(function (s) { return '<li>' + dessin(s[2]) + '<b>' + E(s[0]) + '</b><span>' + E(s[1]) + '</span></li>'; }).join('') + '</ul>' + medit()
        + '<p class="df-blt">' + E(M.t('final_toutes')) + '</p>'
        + [0, 1, 2].map(function (p) {
          var l = tous.filter(function (c) { return c.ph === p; });
          return l.length ? '<div class="df-blg"><p>' + etapeH(p) + '</p>' + chips(l) + '</div>' : '';
        }).join('')
        + (NN.length ? '<div class="df-bln"><p class="df-blt">' + E(M.t('final_notes_t')) + '</p><ul>'
          + (NN.length > 1 ? [NN[0], NN[NN.length - 1]] : NN).map(noteLi).join('') + '</ul></div>' : '')
        + '<p class="df-blv">' + E(M.t('final_honnete')) + '</p>' + question(QS[3] || QS[QS.length - 1])
        + (tpl ? '<p class="df-blt">' + E(M.t('suite_t')) + '</p>' + tpl.innerHTML : '')
        + '<div class="df-bla"><button type="button" class="ot-btn df-carte">' + E(bc ? bc.textContent : '') + '</button>'
        + '<button type="button" class="ot-btn2 df-partage">' + E(bp ? bp.textContent : '') + '</button></div>';
    }
    bl.innerHTML = h;
    if (fin) suiteChoix(bl);
  }
  function compte() { S.note.compte($('.df-nt'), $('.df-nn')); S.note.hauteur($('.df-nt')); }
  function noteVite() {   // les derniers mots sont gardés tout de suite, sans rien afficher : on peut quitter la page aussitôt
    clearTimeout(viteT); viteT = 0;
    if (!etat || !noteJ) return;
    var v = S.note.propre($('.df-nt').value), a = (etat.notes = etat.notes || {})[noteJ] || '';
    if (v === a) return;
    if (noteV === null) noteV = a;
    if (v) etat.notes[noteJ] = v; else delete etat.notes[noteJ];
    S.garde(KEY, etat);
  }
  function noteSauve(rendu) {   // note du jour : gardée dans ce navigateur
    clearTimeout(noteT); noteT = 0;
    noteVite();
    var avant = noteV, v; noteV = null;
    if (avant === null || !etat || !noteJ) return;
    v = etat.notes[noteJ] || '';
    if (v === avant) return;
    garde(); S.histoire(etat);   // elle rejoint aussitôt « L'historique de ton défi »
    if (!avant && v) M.mesure('note', { jours: etat.n, theme: etat.th, minutes: etat.m, jour: noteJ });
    if (noteJ === sel) { $('.df-ns').textContent = M.t('note_ok'); if (rendu) bilan(); }
  }
  function jour(j) {
    if (noteT) noteSauve(false);
    sel = Math.max(1, Math.min(etat.n, j));
    var x = plan[sel - 1], auj = jourAuj(), ok = fait(sel), app = x.k === 'app', k = kLib(x);
    $('.df-jk').innerHTML = E(M.t('jour_k', { n: sel, t: etat.n })) + ' <i>' + E(app ? k : M.t('min_jour', { m: x.min }) + ' · ' + k) + '</i>';
    var et = $('.df-et'); et.hidden = !ET.length; et.innerHTML = etapeH(x.ph);
    $('.df-jt').textContent = nomJour(sel);
    $('.df-jp').textContent = app ? M.t('app_t') : x.c[0];
    $('.df-jc').textContent = app ? M.t('app_c') : x.c[1];
    var jx = $('.df-jx'); jx.innerHTML = '';
    if (x.k === 'outil') {
      var u = D.outils[x.o] + reglage(x.o, x.min);
      jx.innerHTML = '<p class="df-lien"><a class="ot-btn2" href="' + E(u) + '">' + E(M.t('ouvrir_outil')) + ' →</a></p>';
    }
    medits();
    var p = pq(x), a = aq(x);
    $('.df-pq').hidden = !p; $('.df-pqt').textContent = p;
    $('.df-aq').hidden = !a; $('.df-aqt').textContent = a;
    $('.df-ap').hidden = !p && !a;
    var b = $('.df-fait'), futur = sel > auj;
    b.disabled = futur;
    b.setAttribute('aria-pressed', ok ? 'true' : 'false');
    b.textContent = futur ? M.t('avenir') : ok ? M.t('c_defait') : M.t('c_fait');
    $('.df-fs').textContent = dateJ(sel, true);
    $('.df-jour').classList.toggle('fait', ok);
    $('.sv-auto').hidden = !(ok && etat.auto.indexOf(sel) >= 0);
    S.jour(etat, sel);
    $('.df-prec').disabled = sel <= 1; $('.df-suiv').disabled = sel >= etat.n;
    var nt = $('.df-nt');
    $('.df-note').hidden = futur;
    if (noteJ !== sel) { nt.value = (etat.notes || {})[sel] || ''; noteJ = sel; $('.df-ns').textContent = ''; }
    compte();
    bilan();
    var fini = $('.df-fini'); fini.hidden = etat.faits.length < etat.n;
    if (!fini.hidden) fini.textContent = M.t('fini', { n: etat.n });
    grille(); acqBande();
  }
  function fete(l, t) {   // jours qui viennent d'être cochés : mesure, phrase, lanternes qui s'allument
    var tout = etat.faits.length === etat.n, j = l[l.length - 1], bs = bilans(etat.n), sc = window.MDO_SCENES ? window.MDO_SCENES.phrase(etat.faits.length, etat.n) : '';
    l.forEach(function (k) { M.mesure('jour', { jours: etat.n, theme: etat.th, minutes: etat.m, jour: k }); });
    if (tout) M.mesure('fin', { jours: etat.n, theme: etat.th, minutes: etat.m });
    if (sel === etat.n && j === sel && ET.length) t += ' ' + tt('dire_final');   // dernier jour : le bilan final s'ouvre sous la carte
    else if (j === sel && bs.indexOf(sel) >= 0 && ET.length) t += ' ' + tt('dire_bilan');
    else if (tout) t += ' ' + M.t('fini', { n: etat.n });   // dernier jour manqué rattrapé
    if (sc) t += ' ' + sc;   // la plante a poussé : la phrase de son nouveau jour
    dire(t);
    pop($('.df-serie'));
    if (!M.reduit) l.forEach(function (k) { var c = $('.df-grille button[data-j="' + k + '"]'); if (c) c.classList.add('df-allume'); });
    try { root.dispatchEvent(new CustomEvent('df:allume', { detail: { j: j, fini: tout } })); } catch (e) {}
  }
  function bascule() {
    if (sel > jourAuj()) return;
    var oui = !fait(sel);
    S.coche(etat, sel, oui);
    garde(); maj();
    if (oui) { fete([sel], M.t('dire_fait', { n: sel, s: serie() })); return; }
    var c = $('.df-grille button[data-j="' + sel + '"]');
    if (c && !M.reduit) c.classList.add('df-eteint');
  }
  function synchro() {   // 18-12 : méditations terminées dans l'app → gardées avec le défi, et leur jour se coche tout seul
    if (!etat) return;
    var avant = JSON.stringify(etat), l = S.synchro(etat, etat.n);
    var vu = root.getAttribute('data-v') === 'defi';
    if (JSON.stringify(etat) === avant) { if (vu) medits(); return; }   // séances ouvertes ou écoutées : propositions à jour
    garde();
    if (!vu) return;
    maj();
    if (l.length) { var t = S.phrase(l); M.bulle(t); fete(l, t); }
  }

  // ───────────── partager : texte, carte image, rappels d'agenda ─────────────
  function adresse() { return location.origin + location.pathname + '#' + cle(); }
  function partage() {
    var fini = boucle();
    M.partage({ titre: document.title, texte: M.t(fini && tt('partage_fin') ? 'partage_fin' : 'partage_txt', { n: etat.n, theme: nom(etat.th), m: etat.m }), url: adresse() });
  }
  function accent() {
    var v = String(getComputedStyle(root).getPropertyValue('--acc-rgb') || '').split(',').map(function (s) { return +s; });
    return v.length === 3 && v.every(function (n) { return n >= 0 && n <= 255; }) ? v : [230, 120, 80];
  }
  function rgba(c, a) { return 'rgba(' + c.join(',') + ',' + a + ')'; }
  function arrondi(x, px, py, w, h, r) { x.beginPath(); x.moveTo(px + r, py); x.arcTo(px + w, py, px + w, py + h, r); x.arcTo(px + w, py + h, px, py + h, r); x.arcTo(px, py + h, px, py, r); x.arcTo(px, py, px + w, py, r); x.closePath(); }
  function pilule(x, px, py, w, h) { var r = h / 2; x.beginPath(); x.moveTo(px + r, py); x.lineTo(px + w - r, py); x.arc(px + w - r, py + r, r, -Math.PI / 2, Math.PI / 2); x.lineTo(px + r, py + h); x.arc(px + r, py + r, r, Math.PI / 2, Math.PI * 1.5); x.closePath(); }
  function images(l, fin) {   // charge les dessins de la carte (même site), puis dessine ; une image manquante ou lente n'empêche rien
    var n = l.length, out = {}, pret = false;
    function go() { if (!pret) { pret = true; fin(out); } }
    if (!n) return go();
    setTimeout(go, 5000);
    l.forEach(function (u) {
      var im = new Image(); im.decoding = 'async';
      im.onload = function () { out[u] = im; if (--n === 0) go(); };
      im.onerror = function () { if (--n === 0) go(); };
      im.src = u;
    });
  }
  function src(sel) { var t = $(sel), im = t && t.content.querySelector('img'); return im ? im.getAttribute('data-c') || im.getAttribute('src') : ''; }
  function carte() {   // carte à partager : 1080 de large, 1350 de haut sans dessin, jusqu'à 1920 avec ; sans marque ni adresse
    var W = 1080, H = 1350, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var x = cv.getContext('2d'); if (!x || !cv.toBlob) return;
    var IM = '/assets/outils/defis/', wk = semaines();
    var U = { on: IM + 'lanterne-papier-allumee-128.webp', off: IM + 'lanterne-papier-eteinte-128.webp', etoile: IM + 'etoile-de-cristal-32.webp',
      flamme: src('template[data-g="record"]') };
    var liste = Object.keys(U).map(function (k) { return U[k]; }).filter(Boolean);
    M.mesure('carte', { jours: etat.n, theme: etat.th, minutes: etat.m });
    decor(function (deco) { images(liste, function (I) { peins(x, cv, W, H, wk, function (k) { return I[U[k]] || null; }, deco); }); });
  }
  function decor(fin) {   // 18-12 : le dessin du défi, entier et encadré (MDO_DEFIS.decor, posé par defis/scenes.js), facultatif
    var vu = false;
    function go(im) { if (!vu) { vu = true; fin(im && im.width && im.height ? im : null); } }
    if (!S.decor) { go(null); return; }
    setTimeout(go, 5000);
    try { S.decor({ cle: KEY, faits: etat.faits.length, jours: etat.n, theme: etat.th, largeur: 1080, hauteur: 1350 }, go); } catch (e) { go(null); }
  }
  function peins(x, cv, W, H, wk, img, deco) {
    var serif = '"Cormorant Garamond", Georgia, serif', sans = '"Avenir Next", "Segoe UI", system-ui, sans-serif';
    var A = accent(), clair = A.map(function (n) { return Math.round(n + (255 - n) * 0.35); });
    var cols = wk || etat.n !== 30 ? 7 : 10, rows = Math.ceil(etat.n / cols), c = deco ? 56 : 66, gap = deco ? 14 : 20, gw = cols * c + (cols - 1) * gap;
    var auj = jourAuj(), best = clos() && tt('carte_record'), s = best ? record() : serie(), fini = boucle(), acq = acquis(1, etat.n, true).map(function (a) { return a.t; });
    x.font = '500 30px ' + sans;
    function range(l) {   // pastilles en lignes de 920 px au plus
      var L = [], cur = [], w = 0;
      l.forEach(function (t) { var cw = x.measureText(t).width + 56; if (cur.length && w + 14 + cw > 920) { L.push(cur); cur = []; w = 0; } w += (cur.length ? 14 : 0) + cw; cur.push(t); });
      if (cur.length) L.push(cur); return L;
    }
    // 18-12 : la place se partage entre le dessin (entier, encadré ; il prend la place des compétences), la grille et les
    // méditations faites. Le dessin est le plus grand possible sans que la carte dépasse le format d'une story (1080 × 1920)
    var aMed = S.seances(etat).length > 0, hG = rows * (c + gap) - gap, hT = deco ? 366 : 470, hZ = 0, hB = deco || aMed ? 160 : 260;
    var lg = 0, hd = 0, nL = deco ? 0 : aMed ? (rows > 2 ? 1 : 2) : 3, nv = nL ? Math.min(6, acq.length) : 0, L = [], med = null;
    if (!nL) acq = [];
    while (acq.length) {
      var plus = acq.length - nv; L = range(plus ? acq.slice(0, nv).concat(M.t('carte_plus', { n: plus })) : acq.slice(0, nv));
      if (L.length <= nL || nv <= 1) break; nv--;
    }
    var hA = acq.length ? 110 + 70 * L.length : 0, libre = H - 60 - hT - hZ - hG - hB;
    if (deco) [760, 720, 680, 640, 600, 560, 520, 480, 440, 400].some(function (w) {   // jusqu'à ce que toutes les méditations tiennent
      lg = w; hd = Math.round(w * deco.height / deco.width); hZ = hd + 48; libre = H - 60 - hT - hZ - hG - hB;
      if (aMed) med = S.carteMeds(x, etat, libre + 530, w > 600 ? 0 : 1);
      return !aMed || med && !med.reste;
    }); else if (aMed) {   // d'abord toutes les méditations ; les compétences seulement s'il reste de la place
      med = S.carteMeds(x, etat, libre - hA - 40, 0);
      if (!med) { acq = []; hA = 0; med = S.carteMeds(x, etat, libre - 40, 570); }
    }
    var hM = med ? Math.ceil(med.h) + 40 : 0; libre -= hA + hM;
    if (libre < 0) { H -= libre; cv.height = H; libre = 0; }
    var T = 30 + Math.round(libre / 2), gy = T + hT + hZ, my = gy + hG, gb = my + hM, ay = gb + hA;
    // ciel de nuit peint : dégradé, lumière chaude du thème, voile d'étoiles, quelques étoiles de cristal
    var g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#221c3c'); g.addColorStop(0.55, '#14112a'); g.addColorStop(1, '#0a0916'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    var r = x.createRadialGradient(W / 2, T + 200, 10, W / 2, T + 200, 760); r.addColorStop(0, rgba(A, 0.42)); r.addColorStop(0.45, rgba(A, 0.12)); r.addColorStop(1, rgba(A, 0)); x.fillStyle = r; x.fillRect(0, 0, W, H);
    var v = x.createRadialGradient(W * 0.78, H * 0.92, 10, W * 0.78, H * 0.92, 620); v.addColorStop(0, 'rgba(110,90,190,.22)'); v.addColorStop(1, 'rgba(110,90,190,0)'); x.fillStyle = v; x.fillRect(0, 0, W, H);
    var pts = M.melange(Array.apply(null, Array(120)).map(function (_, i) { return i; }), graine(cle()));
    pts.forEach(function (p, i) {
      var px = (p * 157 + i * 61) % W, py = (p * 89 + i * 37) % H, rr = 0.8 + (p % 4) * 0.55, a = 0.18 + (p % 7) / 14;
      var hg = x.createRadialGradient(px, py, 0, px, py, rr * 4); hg.addColorStop(0, 'rgba(255,244,220,' + a + ')'); hg.addColorStop(1, 'rgba(255,244,220,0)');
      x.fillStyle = hg; x.beginPath(); x.arc(px, py, rr * 4, 0, 7); x.fill();
    });
    var et = img('etoile');
    if (et) [[0.11, 0.08, 34], [0.9, 0.13, 26], [0.83, 0.05, 16], [0.06, 0.46, 18], [0.95, 0.52, 22]].forEach(function (e) { x.globalAlpha = 0.85; x.drawImage(et, W * e[0] - e[2] / 2, H * e[1] - e[2] / 2, e[2], e[2]); });
    x.globalAlpha = 1;
    x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    if ('letterSpacing' in x) x.letterSpacing = '8px';
    x.fillStyle = '#F3D9A4'; x.font = '600 30px ' + sans; x.fillText((etat.faits.length >= etat.n && tt('carte_k_reussi') ? M.t('carte_k_reussi', { n: etat.n })
      : fini ? tt('carte_k_ok', null, M.t('carte_k')) : M.t('carte_k')).toUpperCase(), W / 2, T + 50);
    if ('letterSpacing' in x) x.letterSpacing = '0px';
    x.save(); x.shadowColor = 'rgba(255,200,130,.45)'; x.shadowBlur = 40;
    x.fillStyle = '#fff7e8'; x.font = '600 ' + (deco ? 122 : 150) + 'px ' + serif; x.fillText(M.t('carte_nom', { n: etat.n }), W / 2, T + (deco ? 170 : 210)); x.restore();
    x.fillStyle = 'rgb(' + clair.join(',') + ')'; x.font = 'italic 500 ' + (deco ? 76 : 92) + 'px ' + serif; x.fillText(nom(etat.th), W / 2, T + (deco ? 258 : 320));
    x.fillStyle = 'rgba(255,247,232,.78)'; x.font = '500 ' + (deco ? 33 : 36) + 'px ' + sans; x.fillText(M.t('carte_m', { m: etat.m }) + ' · ' + M.t('carte_faits', { f: etat.faits.length, n: etat.n }), W / 2, T + (deco ? 318 : 395));
    if (deco) {   // le dessin du défi, comme une feuille posée sur la nuit
      x.save(); x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 54; x.shadowOffsetY = 22; x.imageSmoothingQuality = 'high';
      x.drawImage(deco, (W - lg) / 2, T + hT, lg, hd); x.restore();
    }
    // la grille : lanternes en papier, allumées les jours faits
    var on = img('on'), off = img('off');
    for (var j = 1; j <= etat.n; j++) {
      var cx = (W - gw) / 2 + ((j - 1) % cols) * (c + gap) + c / 2, cy = gy + Math.floor((j - 1) / cols) * (c + gap) + c / 2, ok = fait(j);
      if (ok) { var hl = x.createRadialGradient(cx, cy, 4, cx, cy, c); hl.addColorStop(0, 'rgba(255,196,110,.5)'); hl.addColorStop(1, 'rgba(255,170,80,0)'); x.fillStyle = hl; x.fillRect(cx - c, cy - c, c * 2, c * 2); }
      var tu = ok ? on : off;
      if (tu) x.drawImage(tu, cx - c / 2, cy - c / 2, c, c);
      else { x.beginPath(); x.arc(cx, cy, c / 2 - 3, 0, 7); x.fillStyle = ok ? '#f7c77e' : 'rgba(255,255,255,.08)'; x.fill(); }
      if (j === auj && !ok) { x.lineWidth = 4; x.strokeStyle = '#F3D9A4'; x.shadowColor = 'rgba(243,217,164,.8)'; x.shadowBlur = 14; arrondi(x, cx - c / 2 + 1, cy - c / 2 + 1, c - 2, c - 2, 15); x.stroke(); x.shadowBlur = 0; }
      x.fillStyle = ok ? '#4a2810' : 'rgba(255,247,232,.72)'; x.font = '600 ' + (deco ? 25 : 28) + 'px ' + serif; x.fillText(String(j), cx, cy + (deco ? 9 : 10));
    }
    if (wk) for (var w = 0; w < rows; w++) {   // les trois étapes, à gauche de chaque semaine
      x.fillStyle = 'rgba(255,247,232,.78)'; x.font = '600 21px ' + sans; var el = (ET[Math.min(2, w)] || '').replace(/\s+(\S+)$/, '\n$1').split('\n');   // en deux lignes, à gauche de la grille
      el.forEach(function (l, i) { x.fillText(l, (W - gw) / 2 - 104, gy + w * (c + gap) + c / 2 + 8 + (i - (el.length - 1) / 2) * 26); });
    }
    if (med) S.peinsMeds(x, med, W / 2, my + 36);   // 18-12 : méditations faites pendant le défi
    if (acq.length) {   // ce que j'ai entraîné
      if ('letterSpacing' in x) x.letterSpacing = '6px';
      x.fillStyle = '#F3D9A4'; x.font = '600 26px ' + sans; x.fillText(M.t('carte_acq').toUpperCase(), W / 2, gb + 80);
      if ('letterSpacing' in x) x.letterSpacing = '0px';
      x.font = '500 30px ' + sans; x.textBaseline = 'middle';
      L.forEach(function (ligne, li) {
        var ws = ligne.map(function (t) { return x.measureText(t).width + 56; }), tot = ws.reduce(function (a, b) { return a + b; }, 0) + 14 * (ligne.length - 1), px = (W - tot) / 2, py = gb + 110 + li * 70;
        ligne.forEach(function (t, k) {
          var pg = x.createLinearGradient(0, py, 0, py + 54); pg.addColorStop(0, 'rgba(255,232,190,.2)'); pg.addColorStop(1, rgba(A, 0.14));
          pilule(x, px, py, ws[k], 54); x.fillStyle = pg; x.fill(); x.lineWidth = 2; x.strokeStyle = rgba(A, 0.7); x.stroke();
          x.fillStyle = '#fff7e8'; x.fillText(t, px + ws[k] / 2, py + 28); px += ws[k] + 14;
        });
      });
      x.textBaseline = 'alphabetic';
    }
    // en bas : la flamme sur son lotus, puis la série
    var fl = img('flamme'), sy = ay + hB - 80;
    if (hB < 200) fl = null;   // la place va au dessin ou aux méditations
    if (fl) {
      var fh = 112, fw = fh * fl.width / fl.height;
      var hf = x.createRadialGradient(W / 2, ay + 60, 4, W / 2, ay + 60, 110); hf.addColorStop(0, 'rgba(255,170,90,' + (s ? 0.45 : 0.12) + ')'); hf.addColorStop(1, 'rgba(255,150,70,0)'); x.fillStyle = hf; x.fillRect(W / 2 - 120, ay - 50, 240, 240);
      x.globalAlpha = s ? 1 : 0.4; x.drawImage(fl, W / 2 - fw / 2, ay + 14, fw, fh); x.globalAlpha = 1;
    }
    x.fillStyle = '#fff7e8'; x.font = '600 46px ' + serif; x.fillText(M.t(best ? 'carte_record' : 'carte_serie', { n: s }), W / 2, sy);   // défi terminé : sa meilleure série
    x.fillStyle = 'rgba(255,247,232,.5)'; x.font = '500 30px ' + sans; x.fillText(dateJ(1) + ' – ' + dateJ(etat.n), W / 2, sy + 56);
    cv.toBlob(function (b) { if (b) { telecharge(b, slug(M.t('ics_nom', { theme: nom(etat.th), n: etat.n })) + '.jpg'); if (tt('carte_ok')) M.bulle(M.t('carte_ok')); } }, 'image/jpeg', 0.92);
  }
  function aVenir() { var a = jourAuj(); return plan.filter(function (x) { return !fait(x.j) && x.j >= a; }); }   // jours à rappeler : ni déjà cochés, ni passés
  function ics() {
    var hm = ($('.df-heure').value || '08:00').split(':'), hh = Math.min(23, +hm[0] || 0), mi = Math.min(59, +hm[1] || 0);
    var enc = window.TextEncoder ? new TextEncoder() : null;
    function octets(ch) { return enc ? enc.encode(ch).length : unescape(encodeURIComponent(ch)).length; }
    function esc(s) { return String(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
    function plie(l) {   // RFC 5545 : 75 octets par ligne au plus, sans couper un caractère
      var out = [], cur = '', n = 0;
      Array.from(l).forEach(function (ch) { var b = octets(ch); if (n + b > (out.length ? 74 : 75)) { out.push(cur); cur = ''; n = 0; } cur += ch; n += b; });
      out.push(cur); return out.join('\r\n ');
    }
    function loc(d) { return d.getFullYear() + deux(d.getMonth() + 1) + deux(d.getDate()) + 'T' + deux(d.getHours()) + deux(d.getMinutes()) + '00'; }
    var titre = M.t('titre_defi', { n: etat.n, theme: nom(etat.th) }), url = adresse();
    var stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d{3}/, '');
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MeditaDream//Defi//' + lang.toUpperCase(), 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:' + esc(titre)];
    function quand(x) { var d = lit(S.dateDe(etat, x.j)); d.setHours(hh, mi, 0, 0); return d; }
    var or = S.origine(etat).replace(/-/g, ''), seq = S.arrets(etat);   // après une pause, les mêmes rendez-vous changent de date dans l'agenda
    var tous = aVenir(), reste = tous.filter(function (x) { return quand(x) > new Date(); });   // aujourd'hui, l'heure choisie est peut-être passée
    (reste.length ? reste : tous).forEach(function (x) {
      var d = quand(x);
      var f = new Date(d.getTime() + Math.max(3, x.min) * 60000);
      var t = nomJour(x.j) + ' · ' + (S.choisie(etat, x.j) ? S.titre(S.choisie(etat, x.j)) : x.k === 'app' ? titreS(x.s.id) : x.c[0]), c = x.k === 'app' ? M.t('app_c') : x.c[1], p = pq(x);
      var resume = M.t('ics_titre', { theme: nom(etat.th), j: x.j, titre: t });
      L.push('BEGIN:VEVENT', 'UID:' + (KEY === 'defis' ? '' : KEY + '-') + cle() + '-' + or + '-' + x.j + '@' + (location.hostname || 'meditadream.com'), 'DTSTAMP:' + stamp);
      if (seq) L.push('SEQUENCE:' + seq);
      L.push(
        'DTSTART:' + loc(d), 'DTEND:' + loc(f), 'SUMMARY:' + esc(resume), 'DESCRIPTION:' + esc(c + (p && tt('ics_pq') ? '\n\n' + M.t('ics_pq', { t: p }) : '') + '\n\n' + url), 'URL:' + url,
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + esc(resume), 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT');
    });
    L.push('END:VCALENDAR');
    telecharge(new Blob([L.map(plie).join('\r\n') + '\r\n'], { type: 'text/calendar;charset=utf-8' }), slug(M.t('ics_nom', { theme: nom(etat.th), n: etat.n })) + '.ics');
    M.garde(KEY + '_agenda', etat.id);   // au retour d'une pause, la page rappellera de les remettre
    M.bulle(M.t('ics_ok'));
    M.mesure('ics', { jours: etat.n, theme: etat.th, minutes: etat.m });
  }
  function quitte(raison) {   // 18-12 : rien ne se perd, le défi va dans « Tes défis passés »
    S.archive(etat, fiche(), raison);
    try { if (window.__mdApp && window.__mdApp.annuleRappels) window.__mdApp.annuleRappels(); } catch (e) {}   // 12-12 : dans l'app, les rappels déjà programmés partent avec le défi
  }
  function debutDuJour(neuf) {   // la date proposée reste « aujourd'hui », même page ouverte depuis la veille ; une date choisie ne bouge pas
    var c = $('.df-debut'), a = iso(new Date());
    if (neuf || !c.value || c.value === debutMis) c.value = debutMis = a;
  }
  function changer(b) {
    if (etat && (etat.faits.length || Object.keys(etat.notes).length) && !chgT) {   // deux touchers : on ne quitte pas son défi par mégarde
      b.textContent = M.t('changer_ok');
      chgT = setTimeout(function () { chgT = 0; b.textContent = M.t('changer'); }, 4000);
      return;
    }
    clearTimeout(chgT); chgT = 0; b.textContent = M.t('changer');
    noteSauve(false); noteJ = 0;
    coche('df-th', etat.th); coche('df-m', etat.m);
    quitte('change'); etat = null; M.garde(KEY, null);
    debutDuJour(true);
    compo(); versHaut();
  }
  function refaire(b) {   // le même défi, depuis le jour 1, aujourd'hui ; celui-ci rejoint les défis passés
    if ((etat.faits.length || Object.keys(etat.notes).length) && !clos() && !refT) {   // deux touchers, sauf s'il est terminé
      b.textContent = M.t('recommencer_ok');
      refT = setTimeout(function () { refT = 0; b.textContent = M.t('recommencer'); }, 4000);
      return;
    }
    clearTimeout(refT); refT = 0; b.textContent = M.t('recommencer');
    noteSauve(false); noteJ = 0;
    commence(etat.th, etat.n, etat.m, iso(new Date()), 'recommence');
  }
  function metEnPause() {   // 24-12 : un seul toucher, rien ne se perd ; il attend tout en haut du composeur
    noteSauve(false);
    if (!S.pause(etat, fiche())) { M.bulle(M.t('sv_p_echec')); return; }
    noteJ = 0; etat = null; debutDuJour(true); compo();
    $('.df-compo .sv-pauses').scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'center' });
    M.bulle(M.t('sv_p_ok'));
  }
  function reprendre(id) {   // un défi en pause revient au même jour ; celui d'ici attend à son tour
    noteSauve(false);
    var r = S.reprends(id, KEY, etat, etat && fiche(), charge);
    if (!r) { S.passes(etat && root.getAttribute('data-v') === 'defi' ? etat.id : ''); if (r === null) M.bulle(M.t('sv_p_echec')); return false; }
    noteJ = 0; etat = r.etat;
    afficheDefi(true);
    M.bulle(r.mot);
    synchro();
    return true;
  }
  function parReprise() {   // #reprendre-<id> : depuis la page d'un autre défi
    var h = (location.hash || '').match(/^#reprendre-([\w-]+)$/); if (!h) return false;
    try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {}
    return reprendre(h[1]);
  }
  document.addEventListener('df:reprends', function (ev) { reprendre(ev.detail.id); });
  function commence(th, n, m, d, raison) {
    var neuf = charge({ th: th, n: n, m: m, debut: d }); if (!neuf) return;
    noteSauve(false); noteJ = 0;
    if (etat && raison === 'pause') { if (!S.pause(etat, fiche())) { M.bulle(M.t('sv_p_echec')); return; } etat = null; }
    else if (etat && raison) { quitte(raison); etat = null; }
    if (!etat) etat = neuf;   // même défi, même départ : on le retrouve tel quel
    garde(); M.garde(KEY + '_choix', { th: th, n: n, m: m });
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);   // 18-12 : en revenant, c'est ce défi qui s'ouvre
    M.mesure('debut', { jours: n, theme: th, minutes: m });
    afficheDefi(true);
    dire(M.t('dire_cree', { n: n, theme: nom(th) }));
    synchro();   // une méditation déjà faite aujourd'hui compte
  }

  // ───────────── événements ─────────────
  $('.df-compo').addEventListener('change', function () { majMinutes(); avertit(); });
  $('.df-compo').addEventListener('submit', function (ev) {
    ev.preventDefault(); debutDuJour();
    var n = N, th = val('df-th'), m = +val('df-m'), d = $('.df-debut').value || iso(new Date());
    if (!/^\d{4}-\d\d-\d\d$/.test(d)) d = iso(new Date());
    var raison = '', pareil = choixPareil(), cb = $('.df-creer');
    if (attendra()) raison = 'pause';   // 24-12 : l'autre attend en pause, rien à confirmer
    else if (etat && !(pareil && etat.debut === d)) {   // le même défi, à une autre date (lien « défi suivant », Oracle de l'app)
      if (!creT && !clos() && (etat.faits.length || Object.keys(etat.notes).length)) {   // encore en cours : deux touchers
        cb.textContent = M.t('sv_remplace');
        creT = setTimeout(function () { creT = 0; cb.textContent = CREER; }, 4000);
        return;
      }
      clearTimeout(creT); creT = 0; cb.textContent = CREER;
      raison = pareil ? 'recommence' : 'change';
    }
    commence(th, n, m, d, raison);
  });
  root.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('button'); if (!b || !root.contains(b)) return;
    if (b.hasAttribute('data-j')) { jour(+b.getAttribute('data-j')); var c = $('.df-grille button[data-j="' + sel + '"]'); if (c) c.focus(); }
    else if (b.classList.contains('df-fait')) bascule();
    else if (b.classList.contains('df-prec')) jour(sel - 1);
    else if (b.classList.contains('df-suiv')) jour(sel + 1);
    else if (b.classList.contains('df-partage')) partage();
    else if (b.classList.contains('df-carte')) carte();
    else if (b.classList.contains('df-ics')) ics();
    else if (b.classList.contains('df-changer')) changer(b);
    else if (b.classList.contains('df-refaire')) refaire(b);
    else if (b.classList.contains('df-pauser')) metEnPause();
    else if (b.classList.contains('df-reprendre')) { if (etat) { history.replaceState(null, '', location.pathname + location.search); afficheDefi(true); } }
  });
  $('.df-grille').addEventListener('keydown', function (ev) {   // flèches dans la grille (de jour en jour, une semaine en haut ou en bas)
    var cols = (getComputedStyle(this).gridTemplateColumns || '').split(' ').length || 7;
    var d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols }[ev.key]; if (!d || !etat) return;
    ev.preventDefault(); jour(sel + d); var c = $('.df-grille button[data-j="' + sel + '"]'); if (c) c.focus();
  });
  root.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('.df-jx a, .df-med a, .df-suite a');
    if (a) M.mesure('lien', { vers: a.closest('.df-suite') ? 'suite' : a.closest('.ot-med') ? 'seance' : 'outil' });
  });
  var nt = $('.df-nt');
  nt.addEventListener('input', function () {
    compte(); $('.df-ns').textContent = '';
    clearTimeout(viteT); viteT = setTimeout(noteVite, 120);
    clearTimeout(noteT); noteT = setTimeout(function () { noteSauve(true); }, 600);
  });
  nt.addEventListener('blur', function (ev) { if (noteT) noteSauve(!(ev.relatedTarget && $('.df-bilan').contains(ev.relatedTarget))); });
  window.addEventListener('pagehide', function () { if (noteT) noteSauve(false); });
  window.addEventListener('resize', function () { S.note.hauteur(nt); });
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden' && noteT) noteSauve(false); });   // app quittée en pleine note

  // ───────────── au chargement ─────────────
  debutDuJour(true);
  var rx = new RegExp('^#([a-z]+)-(\\d+)-(' + (D.minutes || []).join('|') + ')$');
  function reprend() {   // défi gardé → état ; terminé depuis la dernière visite, il rejoint les défis passés
    var x = M.lit(KEY, null); etat = charge(x);
    if (etat && JSON.stringify(etat) !== JSON.stringify(x)) S.garde(KEY, etat);
    if (etat) S.archive(etat, fiche());
  }
  function parLien() {   // #thème-jours-minutes : le défi en cours si c'est le même, sinon le composeur déjà réglé
    var x = (location.hash || '').match(rx); if (!x || !(B.themes || {})[x[1]]) return false;
    try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {}   // 18-12 (nuit) : lu ; le même lien, touché une deuxième fois, sert encore
    if (etat && !clos() && '#' + cle() === x[0]) { afficheDefi(false); return true; }
    coche('df-th', x[1]); coche('df-m', x[3]); compo(); return true;
  }
  function relire() {   // retour sur la page : un autre écran a pu changer le défi, ou le jour a changé
    debutDuJour();
    var defi = root.getAttribute('data-v') === 'defi', avait = !!etat, autre = !S.perdu(KEY) && JSON.stringify(M.lit(KEY, null)) !== JSON.stringify(etat);
    if (autre) reprend();
    if (etat && (defi ? autre || vuJ !== jourAuj() : autre && !avait)) afficheDefi(false);
    else if (autre) compo();
    else S.passes(defi ? etat.id : '');
    synchro();
  }
  reprend();
  if (!parReprise() && !parLien()) {
    if (etat) afficheDefi(false);
    else { var ch = M.lit(KEY + '_choix', null); if (ch) { coche('df-th', ch.th); coche('df-m', ch.m); } compo(); }
  }
  window.addEventListener('hashchange', function () { if (parReprise() || parLien()) versHaut(); });   // 12-12 : lien « défi suivant » vers cette même page
  /* 25-12 : grand texte sur petit écran : quand le nom d'un thème (« Concentration ») sort de sa case, les thèmes vont l'un sous l'autre,
     l'icône à gauche. Mesuré sur la page : le téléphone peut agrandir le texte sans le dire à la feuille de style. */
  function tient() {
    var T = $('.df-themes'), g = document.createRange(); if (!T || !T.clientWidth) return;
    T.classList.remove('df-une');
    if ($$('label', T).some(function (l) {
      var a = l.getBoundingClientRect(), b = l.querySelector('b'); if (!b) return false;
      g.selectNodeContents(b); var r = g.getBoundingClientRect(); return r.left < a.left + 2 || r.right > a.right - 2;
    })) T.classList.add('df-une');
  }
  tient();
  if ('ResizeObserver' in window) new ResizeObserver(function () { tient(); }).observe($('.df-compo'));
  else window.addEventListener('resize', tient);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(tient);
  S.retour(KEY, relire);
  S.choisit(function () { return etat; }, function () { return sel; }, function () { garde(); medits(); });   // une autre méditation, prise dans tout le catalogue
  if (M.surSeancesApp) M.surSeancesApp(synchro);
  window.addEventListener('load', synchro);   // sur Android, l'app peut donner ses séances après ce script
  synchro();
})();
