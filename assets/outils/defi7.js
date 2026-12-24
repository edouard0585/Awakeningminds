/* MeditaDream · défi 7 jours (un lotus) et défi 14 jours (un bosquet de bambous), 11-12-2026. Dépend de commun.js (window.MDO).
   Racine : .dj[data-dj] (id stable « <clé>-outil »). Réglages : MDO.D.dj = {cle, n, mi, jours: [{j, min, t, c, f, court, h, ico}], img, fin}.
   Accueil (date de départ, puis programme) → le défi : bandeau des jours (boutons), feuille du jour (étapes, pourquoi ça marche),
   minuteur intégré (bol tibétain au début et à la fin, le jour se coche à la fin), « c'est fait », note de 2 000 signes,
   bilan de mi-parcours (14 jours, jour 7), bilan final (dernier jour), partage, carte image (canvas), rappels d'agenda (.ics),
   « recommencer » en deux touchers. Jours à venir lisibles mais pas cochables ; jours passés rattrapables.
   Ce navigateur seulement : mdo_<clé> = {debut:'2026-12-11', faits:[1,2], notes:{'2':'…'}, porte:3, id, auto, decoches, seances, choix}.
   Adresse #jour-3 : ouvre le jour 3 d'un défi commencé.
   Mesure : MDO.mesure('debut' | 'jour' | 'fin' | 'minuteur' | 'ics' | 'carte' | 'note' | 'lien', {jour}).
   12-12 : jour de grâce (une fois par semaine, un oubli ne casse pas la série : chaine) ; écran sombre pendant le
   minuteur intégré (case « Écran sombre pendant le minuteur », éteinte par défaut : window.MDO_SOMBRE, ecran-sombre.js).
   18-12 : suivi commun (defis/suivi.js, window.MDO_DEFIS) : une méditation terminée dans l'app coche son jour et rejoint
   l'historique ; un jour décoché à la main ne se recoche jamais seul ; défi fini ou recommencé → « Tes défis passés » ;
   au retour sur la page, l'état gardé est relu (relire).
   18-12 (soir) : un seul dessin, la plante qui pousse tout en haut (defis/scenes.js, chargé avant ce script). Elle suit « df:maj »
   {faits, jours, jour, cle, id}, lancé sur la racine à chaque changement (jours : 0 → aucun défi, le film d'accueil). Le titre de
   chaque jour est le nom de ce qu'il apporte à la plante (nomJour) ; la pratique vient juste dessous. L'arc-en-ciel et la carte
   de la montée sont supprimés. Chaque jour propose trois méditations en lien avec sa pratique, ou une autre au choix (medits).
   Temps passé : les minutes des méditations faites dans l'app, et celles de la pratique pour les autres jours (S.minutes).
   18-12 (soir, relecture) : la note est gardée presque à chaque frappe (noteVite) ; la date de départ proposée suit le jour quand
   la page reste ouverte (debutDuJour) ; le fichier d'agenda saute les jours déjà cochés (ics).
   24-12 : « Mettre en pause » (metEnPause) : le défi attend, un autre peut commencer. Il revient au même jour (reprendre), depuis « Tes
   défis en pause » (suivi.js) ou par l'adresse #reprendre-<id>. Les dates des jours se demandent à S.dateDe, qui connaît les pauses. */
(function () {
  'use strict';
  var M = window.MDO, S = window.MDO_DEFIS; if (!M || !S) return;
  var root = document.querySelector('.dj[data-dj]'); if (!root) return;
  var D = M.D.dj || {}, KEY = D.cle || root.getAttribute('data-dj'), J = D.jours || [], N = J.length || +D.n || 7;
  var MI = +D.mi || 0, lang = M.lang || document.documentElement.lang || 'fr';
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var etat = null, sel = 1, noteT = 0, noteJ = 0, chgT = 0, vuJ = 0, ch = null;
  var noteV = null, viteT = 0, debutMis = '';   // note d'avant la frappe (null : rien en attente) ; date de départ mise par la page
  if (M.reduit) root.classList.add('dj-fixe');
  var INTRO = { k: $('.dj-k').textContent, h: $('.dj-titre').textContent, p: $('.dj-sous').textContent };

  // ───────────── petits outils ─────────────
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function deux(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + deux(d.getMonth() + 1) + '-' + deux(d.getDate()); }
  function lit(s) { var p = String(s || '').split('-'); return new Date(+p[0], (+p[1] || 1) - 1, +p[2] || 1, 12); }
  function ajoute(d, j) { var x = new Date(d.getTime()); x.setDate(x.getDate() + j); return x; }
  function er(s) { return lang === 'fr' ? String(s).replace(/(^|\s)1(?=\s[a-zéû])/, function (m, a) { return a + '1er'; }) : s; }   // « 1er janvier »
  function jourAuj() { return Math.round((lit(iso(new Date())) - lit(etat.debut)) / 864e5) + 1; }
  function dateJ(j, long) { return er(new Intl.DateTimeFormat(lang, long ? { weekday: 'long', day: 'numeric', month: 'long' } : { day: 'numeric', month: 'long' }).format(lit(S.dateDe(etat, j)))); }
  function tt(k, v, d) { var s = M.t(k, v); return s === k ? (d == null ? '' : d) : s; }   // libellé facultatif
  function dire(t) { var d = $('.dj-dire'); d.textContent = ''; setTimeout(function () { d.textContent = t; }, 60); }
  function fait(j) { return etat.faits.indexOf(j) >= 0; }
  function ouvert(j) { return j <= jourAuj(); }
  function fiche() { return { cle: KEY, jours: N, minutesJours: J.map(function (x) { return x.min; }), titre: tt('aria', null, M.t('titre')) }; }
  function garde() { S.garde(KEY, etat); S.archive(etat, fiche()); }   // 18-12 : défi terminé → aussi dans les défis passés
  function pop(el) { if (M.reduit || !el) return; el.classList.remove('dj-pop'); void el.offsetWidth; el.classList.add('dj-pop'); }
  function jx(j) { return J[j - 1] || { j: j, min: 5, t: '', c: '', f: [] }; }
  function nomJour(j) { return S.etape(etat, j, N) || jx(j).t; }   // ce que ce jour apporte à la plante ; sans elle, sa pratique
  function deuxNoms(j) { var e = nomJour(j), t = jx(j).t; return e === t ? t : e + ' · ' + t; }
  function minutes(a) { return S.minutes(etat, function (j) { return jx(j).min || 0; }, a); }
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
  function serie() { return chaine(depart(N)).s; }
  function grace() { var c = chaine(depart(N)), a = Math.min(jourAuj(), N); return c.s > 0 && c.g > 0 && Math.floor((c.g - 1) / 7) === Math.floor((a - 1) / 7); }
  function record() { var r = 0; for (var j = 1; j <= N; j++) if (fait(j)) r = Math.max(r, chaine(j).s); return r; }
  function fini() { return etat.faits.length >= N || jourAuj() > N; }
  function slug(s) { return String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  function telecharge(blob, nom) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nom;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
  }
  function valide(x) { return x && typeof x === 'object' && /^\d{4}-\d\d-\d\d$/.test(x.debut || '') && !isNaN(lit(x.debut)); }
  function propres(x) {
    var out = {};
    if (x && typeof x === 'object') Object.keys(x).forEach(function (k) { var j = +k, v = x[k]; if (j >= 1 && j <= N && typeof v === 'string' && v.trim()) out[j] = S.note.propre(v); });
    return out;
  }
  function charge(x) {   // défi gardé → état complet, champs toujours dans le même ordre ; null s'il n'y en a pas
    if (!valide(x)) return null;
    return S.prepare({ debut: x.debut, faits: x.faits, notes: propres(x.notes), porte: +x.porte >= 1 && +x.porte <= N ? +x.porte : 0, id: x.id, auto: x.auto, decoches: x.decoches, seances: x.seances, choix: x.choix, pauses: x.pauses }, KEY, N);
  }
  function modele(k) { var t = $('template[data-i="' + k + '"]'); return t ? t.innerHTML : ''; }

  // ───────────── vues ─────────────
  function vue(v) {
    root.setAttribute('data-v', v);
    var d = v === 'defi';
    $('.dj-depart').hidden = d; $('.dj-encours').hidden = !d; $('.dj-fin2').hidden = !d; $('.dj-serie').hidden = !d;
    if (!d && $('.dj-grace')) $('.dj-grace').hidden = true;
    S.entete(d);
    if (!d) { $('.dj-k').textContent = INTRO.k; $('.dj-titre').textContent = INTRO.h; $('.dj-sous').textContent = INTRO.p; }
    if (!M.reduit) { var m = d ? $('.dj-encours') : $('.dj-depart'); m.classList.remove('dj-v'); void m.offsetWidth; m.classList.add('dj-v'); }
  }
  function signale(nom, d) { try { root.dispatchEvent(new CustomEvent(nom, { detail: d })); } catch (e) {} }
  function entete() {
    var a = jourAuj(), f = etat.faits.length, s = serie();
    $('.dj-k').textContent = INTRO.k;
    $('.dj-titre').textContent = M.t('titre');
    $('.dj-sous').textContent = (a < 1 ? M.t('sous_avant', { d: dateJ(1, true) }) : fini() ? M.t('sous_fini', { f: f, n: N, s: f > 1 ? 's' : '' })
      : M.t('sous_encours', { d: dateJ(1), j: a, n: N })).replace(/ · .+$/, function (s) { return '\u00a0· ' + s.slice(3).replace(/ /g, '\u00a0'); });   // « jour 6 sur 14 » reste entier
    var se = $('.dj-serie'); se.classList.toggle('zero', !s);
    $('.dj-sn').textContent = s; $('.dj-sl').textContent = s ? M.t(s > 1 ? 'serie_n' : 'serie_1') : M.t('serie_0');
    var gr = $('.dj-grace'); if (gr) { gr.hidden = !(a >= 1 && a <= N && grace()); gr.textContent = gr.hidden ? '' : tt('grace_ok').replace(/:\s+/, ':\n'); }
    S.histoire(etat, N);
    $('.dj-pauser').hidden = $('.sv-pa').hidden = !S.pausable(etat, N);   // plus de jour à vivre : rien à mettre en pause
    $('.dj-rl').parentNode.hidden = !aVenir().length;   // plus aucun jour à rappeler : le bloc des rappels s'en va
    signale('df:maj', { faits: f, jours: N, jour: a, cle: KEY, id: etat.id });
  }
  function etatJ(j) { return fait(j) ? 'ok' : j === jourAuj() ? 'auj' : j < jourAuj() ? 'passe' : 'futur'; }
  function bandeau() {
    var t = $('.dj-jour[data-j="' + sel + '"] .dj-jt'); if (t) t.textContent = nomJour(sel);
    $$('.dj-ol button').forEach(function (b) {
      var j = +b.getAttribute('data-j'), e = etatJ(j);
      b.className = e + (j === jourAuj() && e === 'ok' ? ' auj' : '') + (j === sel ? ' sel' : '');
      b.setAttribute('aria-label', M.t('cell', { j: j, t: deuxNoms(j), etat: M.t('etat_' + e) }));
      if (j === sel) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
    });
    $$('.dj-semn').forEach(function (s) {
      var k = +s.getAttribute('data-s'), f = 0; for (var j = k * 7 + 1; j <= k * 7 + 7; j++) if (fait(j)) f++;
      s.textContent = M.t('semn', { f: f, n: 7 });
    });
  }
  function maj() { entete(); bandeau(); bilan(); }

  // ───────────── le jour choisi ─────────────
  function jour(j, annonce) {
    j = Math.max(1, Math.min(N, j));
    if (ch && ch.j !== j) arrete();
    if (noteT) noteSauve(false);
    sel = j;
    $$('.dj-jour').forEach(function (a) { a.hidden = +a.getAttribute('data-j') !== j; });
    var art = $('.dj-jour[data-j="' + j + '"]'), fe = $('.dj-fe', art), agir = $('.dj-agir');
    fe.insertBefore(agir, $('.dj-pq', fe));
    var a = jourAuj();
    $('.dj-jd', art).textContent = (j === a ? M.t('auj') + ' · ' : '') + dateJ(j, true);
    // note du jour
    noteJ = j; var nt = $('.dj-nt'); nt.value = etat.notes[j] || ''; compte(); $('.dj-ns').textContent = '';
    $('.dj-note').hidden = !ouvert(j);
    btns(); bandeau(); bilan(); medits(); S.jour(etat, j);
    if (annonce) dire(M.t('dire_jour', { j: j, t: deuxNoms(j) }));
  }
  function btns() {
    var j = sel, ok = fait(j), ouv = ouvert(j), b = $('.dj-fait'), l = $('.dj-lance');
    b.setAttribute('aria-pressed', ok ? 'true' : 'false');
    b.textContent = M.t(ok ? 'c_defait' : 'c_fait');
    b.disabled = !ouv;
    $('.sv-auto').hidden = !(ok && etat.auto.indexOf(j) >= 0);
    $('.dj-fs').textContent = !ouv ? M.t('avenir', { d: dateJ(j, true) }) : ok ? M.t(j === N ? 'fs_fin' : 'fs_ok', { j: j }) : j < jourAuj() ? M.t('fs_passe') : M.t('fs_auj');
    if (!ch) {
      l.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 4.5v11l9-5.5z" fill="currentColor"/></svg><span>' + E(M.t(ok ? 'relance' : 'lance', { m: jx(j).min })) + '</span>';
      l.disabled = !ouv;
    }
    $('.dj-son').hidden = !ouv;
  }
  function marque(j, oui) {   // coche ou décoche un jour à la main (ou par le minuteur)
    if (fait(j) === oui) return;
    S.coche(etat, j, oui);
    garde();
    entete(); bandeau(); btns(); bilan(); medits();
    if (oui) coches([j], M.t('dire_fait', { j: j, f: etat.faits.length, n: N }));
    else dire(M.t('dire_defait', { j: j }));
  }
  function coches(l, t) {   // jours qui viennent d'être cochés : phrase, mesure (la plante pousse toute seule, sur « df:maj »)
    var tout = etat.faits.length >= N;
    l.forEach(function (j, i) { pop($('.dj-ol button[data-j="' + j + '"]')); M.mesure(tout && i === l.length - 1 ? 'fin' : 'jour', { jour: j, jours: N }); });
    dire(window.MDO_SCENES ? t + ' ' + window.MDO_SCENES.phrase(etat.faits.length, N) : t);   // avec la phrase du nouveau jour de la plante
    if (tout && tt('fete_fin')) M.bulle(M.t('fete_fin'));
  }
  function medits() {   // les méditations du jour : trois en lien avec sa pratique ; s'il y en a une choisie, elle d'abord, puis deux des trois
    var art = $('.dj-jour[data-j="' + sel + '"]'); if (!art || !etat) return;
    var id = S.choisie(etat, sel), k = 0, h = S.choisirH(), t = $('.dj-mt', art),
      p = S.plusJour(N === 14 ? 'defi14' : 'defi7', sel).filter(function (x) { return x !== id && S.ouverte(x); })[0];   // p : une séance avec le dragon, dans l'app
    $$('.dj-med', art).forEach(function (d) {   // une séance encore verrouillée dans l'app ne se montre pas
      var m = d.getAttribute('data-s'); d.hidden = !S.ouverte(m) || m === id || k >= (id ? 2 : 3) - (p ? 1 : 0); if (!d.hidden) k++;
    });
    $('.dj-plus', art).innerHTML = p ? '<ul class="ot-med">' + S.carte(p) + '</ul>' : ''; if (p) k++;
    $('.dj-choix', art).innerHTML = S.choisieH(etat, sel);
    t.hidden = !k; t.textContent = M.t(id ? 'sv_ou' : 'sv_choisis');
    if (sel === jourAuj() && !fait(sel) && etat.decoches.indexOf(sel) < 0 && (window.__mdApp || {}).v >= 2) h += '<p class="dj-ma">' + E(M.t('sv_seule')) + '</p>';
    $('.dj-autre', art).innerHTML = h;
    S.mentions(art);
  }
  function synchro() {   // 18-12 : méditations terminées dans l'app → gardées avec le défi, et leur jour se coche tout seul
    if (!etat) return;
    var avant = JSON.stringify(etat), l = S.synchro(etat, N);
    if (JSON.stringify(etat) === avant) { medits(); return; }   // séances ouvertes ou écoutées : propositions à jour
    garde();
    entete(); bandeau(); btns(); bilan(); medits(); S.jour(etat, sel);
    if (l.length) { var t = S.phrase(l); M.bulle(t); coches(l, t); }
  }

  // ───────────── minuteur intégré ─────────────
  var sombre = window.MDO_SOMBRE ? MDO_SOMBRE({ cle: 'dj_sombre', bouton: $('.dj-noirc'), actif: function () { return !!ch && ch.pause == null; } })
    : { maj: function () {}, fin: function () {} };
  var CIRC = 326.7;
  function montre() {
    var r = Math.max(0, ch.pause != null ? ch.pause : (ch.fin - Date.now()) / 1000);
    $('.dj-temps').textContent = M.horloge(Math.ceil(r - 0.05));
    $('.dj-av').style.strokeDashoffset = (CIRC * r / ch.total).toFixed(1);
    if (r <= 0 && ch.pause == null) termine();
  }
  function lance() {
    var j = sel; if (!ouvert(j)) return;
    M.debloque();
    var tot = (jx(j).min || 5) * 60;
    ch = { j: j, total: tot, fin: Date.now() + tot * 1000, pause: null, son: $('.dj-sonc').checked };
    if (ch.son) M.gong('bol', 0.8);
    M.eveil(true);
    $('.dj-lance').hidden = true; $('.dj-chrono').hidden = false; $('.dj-pause').textContent = M.t('pause');
    $('.dj-av').style.transition = 'none'; $('.dj-av').style.strokeDashoffset = CIRC; void $('.dj-av').getBoundingClientRect(); $('.dj-av').style.transition = '';
    ch.t = setInterval(montre, 250); montre(); sombre.maj();
    dire(M.t('dire_lance', { m: jx(j).min }));
    M.mesure('minuteur', { jour: j, jours: N });
  }
  function pause() {
    if (!ch) return;
    if (ch.pause == null) { ch.pause = Math.max(0, (ch.fin - Date.now()) / 1000); $('.dj-pause').textContent = M.t('reprendre'); M.eveil(false); }
    else { ch.fin = Date.now() + ch.pause * 1000; ch.pause = null; $('.dj-pause').textContent = M.t('pause'); M.eveil(true); }
    montre(); sombre.maj();
  }
  function arrete() {
    if (!ch) return;
    clearInterval(ch.t); ch = null; M.eveil(false); sombre.maj();
    $('.dj-chrono').hidden = true; $('.dj-lance').hidden = false; btns();
  }
  function termine() {
    var j = ch.j, son = ch.son;
    clearInterval(ch.t); ch = null; M.eveil(false); sombre.fin();
    if (son) M.gong('bol', 0.9);
    $('.dj-chrono').hidden = true; $('.dj-lance').hidden = false;
    if (!fait(j)) marque(j, true); else btns();
    btns();
    dire(M.t('dire_fin', { j: j, m: jx(j).min }));
    if (tt('fini_min')) M.bulle(M.t('fini_min', { m: jx(j).min }));
  }

  // ───────────── note du jour ─────────────
  function compte() { S.note.compte($('.dj-nt'), $('.dj-nn')); S.note.hauteur($('.dj-nt')); }
  function noteVite() {   // les derniers mots sont gardés tout de suite, sans rien afficher : on peut quitter la page aussitôt
    clearTimeout(viteT); viteT = 0;
    if (!etat || !noteJ) return;
    var v = S.note.propre($('.dj-nt').value), a = etat.notes[noteJ] || '';
    if (v === a) return;
    if (noteV === null) noteV = a;
    if (v) etat.notes[noteJ] = v; else delete etat.notes[noteJ];
    S.garde(KEY, etat);
  }
  function noteSauve(rendu) {
    clearTimeout(noteT); noteT = 0;
    noteVite();
    var avant = noteV, v; noteV = null;
    if (avant === null || !etat || !noteJ) return;
    v = etat.notes[noteJ] || '';
    if (v === avant) return;
    garde(); S.histoire(etat, N);   // elle rejoint aussitôt « L'historique de ton défi »
    if (rendu) { $('.dj-ns').textContent = M.t('note_ok'); if (noteJ === MI || noteJ === N) bilan(); }
    if (!avant && v) M.mesure('note', { jour: noteJ });
  }

  // ───────────── bilans ─────────────
  var PREF = !!tt('porte_t');   // défi 7 jours : on choisit la pratique qu'on garde
  function notesDe(de, a) {
    var l = [];
    for (var j = de; j <= a; j++) if (etat.notes[j]) l.push('<li><b>' + E(M.t('note_jour', { j: j })) + '</b><span class="sv-nt">' + E(etat.notes[j]) + '</span></li>');
    return l.length ? '<ul class="dj-bln">' + l.join('') + '</ul>' : '';
  }
  function stats(l) { return '<ul class="dj-stats">' + l.map(function (s) { return '<li><b>' + E(s[0]) + '</b><span>' + E(s[1]) + '</span></li>'; }).join('') + '</ul>'; }
  function medit(a) { var l = S.seances(etat, 1, a); return l.length ? '<p class="dj-blm">' + E(S.total(l)) + '</p>' : ''; }   // 18-12 : méditations faites dans l'app
  function bilan() {
    var b = $('.dj-bilan'), j = sel, a = jourAuj();
    if (j !== N && j !== MI) { b.hidden = true; b.innerHTML = ''; return; }
    var final = j === N;
    b.hidden = false;
    if (a < j) {   // pas encore ouvert
      b.className = 'dj-bilan futur';
      b.innerHTML = '<p class="dj-blf">' + E(M.t(final ? 'final_futur' : 'mi_futur', { d: dateJ(j, true) })) + '</p>';
      return;
    }
    b.className = 'dj-bilan';
    var f = 0, h = '';
    for (var x = 1; x <= j; x++) if (fait(x)) f++;
    if (!final) {   // mi-parcours (jour 7 du défi 14 jours)
      h = '<p class="dj-blk">' + E(M.t('mi_k')) + '</p><h3 class="dj-blh">' + modele('lanterne-de-pierre') + '<span>' + E(M.t('mi_h')) + '</span></h3>'
        + '<p class="dj-blp">' + E(M.t('mi_p')) + '</p>'
        + stats([[f + '/' + j, M.t('final_jours')], [minutes(j), M.t('final_min')], [record7(), M.t('final_record')]]) + medit(j);
      var n7 = notesDe(1, j);
      h += '<p class="dj-blt">' + E(M.t('final_notes')) + '</p>' + (n7 || '<p class="dj-blf">' + E(M.t('final_sans_note')) + '</p>');
      h += '<div class="dj-blq"><p>' + E(M.t('mi_q')) + '</p></div>';
    } else {
      var tout = etat.faits.length >= N;
      h = '<p class="dj-blk">' + E(M.t('final_k')) + '</p><h3 class="dj-blh">' + modele(D.fin) + '<span>'
        + E(M.t(tout ? 'final_h' : 'final_h0', { f: etat.faits.length, n: N, s: etat.faits.length > 1 ? 's' : '' })) + '</span></h3>'
        + '<p class="dj-blp">' + E(M.t('final_p')) + '</p>'
        + stats([[etat.faits.length + '/' + N, M.t('final_jours')], [minutes(), M.t('final_min')], [record(), M.t('final_record')]]) + medit(N);
      var nn = notesDe(1, N);
      h += '<p class="dj-blt">' + E(M.t('final_notes')) + '</p>' + (nn || '<p class="dj-blf">' + E(M.t('final_sans_note')) + '</p>');
      if (PREF) {   // ta pratique préférée
        h += '<p class="dj-blt">' + E(M.t('porte_t')) + '</p><fieldset class="dj-portes"><legend>' + E(M.t('porte_p')) + '</legend>'
          + J.map(function (x) {
            return '<input type="radio" name="' + KEY + '-porte" id="' + KEY + '-p' + x.j + '" value="' + x.j + '"' + (etat.porte === x.j ? ' checked' : '') + '>'
              + '<label for="' + KEY + '-p' + x.j + '"><i></i>' + E(x.court || x.t) + '</label>';
          }).join('') + '</fieldset><p class="dj-pok" aria-live="polite"></p>';
      }
      var tpl = $('.dj-suite-tpl');
      h += '<p class="dj-blt">' + E(M.t('suite_t')) + '</p>' + (tpl ? tpl.innerHTML : '');
    }
    b.innerHTML = h;
    if (final && PREF) porteTexte();
  }
  function record7() { var r = 0; for (var j = 1; j <= Math.min(7, N); j++) if (fait(j)) r = Math.max(r, chaine(j).s); return r; }
  function porteTexte() {
    var p = $('.dj-pok'); if (!p) return;
    var x = etat.porte ? jx(etat.porte) : null;
    if (!x) { p.innerHTML = ''; return; }
    p.innerHTML = E(M.t('porte_ok', { t: x.court || x.t, m: x.min })) + (x.h ? ' <a href="' + E(x.h) + '">' + E(M.t('porte_lien')) + ' →</a>' : '');
  }

  // ───────────── partage, carte image, rappels ─────────────
  function adresse() { return location.origin + location.pathname; }
  function partage() {
    var fin = etat.faits.length >= N;
    M.partage({ titre: document.title, texte: M.t(fin ? 'partage_fin' : 'partage_txt', { f: etat.faits.length, n: N, m: minutes() }), url: adresse() });
  }
  function images(l, fin) {
    var out = {}, n = l.length, pret = false;
    function go() { if (!pret) { pret = true; fin(out); } }
    if (!n) { go(); return; }
    l.forEach(function (u) { var im = new Image(); im.onload = function () { out[u] = im; if (--n === 0) go(); }; im.onerror = function () { if (--n === 0) go(); }; im.src = u; });
    setTimeout(go, 6000);
  }
  function carteImage() {
    var W = 1080, cvx = document.createElement('canvas'); cvx.width = W; cvx.height = 1350;
    var x = cvx.getContext('2d');
    var polices = document.fonts && document.fonts.load ? Promise.all([document.fonts.load('600 80px "Cormorant Garamond"'), document.fonts.load('600 30px "Avenir Next"')]).catch(function () {}) : Promise.resolve();
    polices.then(function () { decor(function (deco) { images([papier()], function (I) { peinsScene(x, cvx, W, I[papier()], deco); }); }); });
    M.mesure('carte', { jours: N });
  }
  function papier() { return D.img && D.img.papier || '/assets/outils/defi7/papier-carte.webp'; }
  function decor(fin) {   // le dessin du défi, entier et encadré, ou null
    var vu = false;
    function go(im) { if (!vu) { vu = true; fin(im && im.width && im.height ? im : null); } }
    if (!S.decor) { go(null); return; }
    setTimeout(go, 5000);
    try { S.decor({ cle: KEY, faits: etat.faits.length, jours: N, theme: '', largeur: 1080, hauteur: 1350 }, go); } catch (e) { go(null); }
  }
  function nuit(x, W, H) {   // le fond de la carte
    var g = x.createLinearGradient(0, 0, 0, H), h = x.createRadialGradient(W / 2, 0, 40, W / 2, 0, 900);
    g.addColorStop(0, '#1b1934'); g.addColorStop(1, '#0c0b18'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    h.addColorStop(0, 'rgba(243,217,164,.2)'); h.addColorStop(1, 'rgba(243,217,164,0)'); x.fillStyle = h; x.fillRect(0, 0, W, H);
  }
  function surtitre(x, W, y) {   // « Mon défi 7 jours », en lettres espacées
    x.fillStyle = '#E9CF98'; x.font = '600 26px "Avenir Next", "Segoe UI", system-ui, sans-serif'; x.textBaseline = 'alphabetic'; x.textAlign = 'left';
    var kt = M.t(etat.faits.length >= N ? 'carte_k_ok' : 'carte_k').toUpperCase(), esp = 7, kw = 0;
    for (var i = 0; i < kt.length; i++) kw += x.measureText(kt[i]).width + esp;
    var kx = W / 2 - (kw - esp) / 2;
    for (var z = 0; z < kt.length; z++) { x.fillText(kt[z], kx, y); kx += x.measureText(kt[z]).width + esp; }
    x.textAlign = 'center';
  }
  function fin2(cvx) {
    cvx.toBlob(function (b) { if (b) { telecharge(b, slug(M.t('ics_nom')) + '.jpg'); M.bulle(M.t('carte_ok')); } }, 'image/jpeg', 0.92);
  }
  function pastille(x, j, cx, cy, r, pap) {   // un jour fait : une touche d'or sur du papier ; sinon un cercle, doré aujourd'hui
    var ok = fait(j);
    x.save(); x.beginPath(); x.arc(cx, cy, ok ? r : r - 1.5, 0, 7);
    if (ok) {
      x.fillStyle = '#E8B25C'; x.fill(); x.clip();
      if (pap) { x.globalCompositeOperation = 'multiply'; x.drawImage(pap, cx - r, cy - r, r * 2, r * 2); }
    } else { x.lineWidth = 3; x.strokeStyle = j === jourAuj() ? '#F3D9A4' : 'rgba(255,247,232,.3)'; x.stroke(); }
    x.restore();
    x.fillStyle = ok ? '#3a2410' : 'rgba(255,247,232,.6)'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.font = '600 ' + Math.round(r * 0.96) + 'px "Cormorant Garamond", Georgia, serif'; x.fillText(String(j), cx, cy + r * 0.04); x.textBaseline = 'alphabetic';
  }
  // 18-12 : la plante entière, encadrée, et les jours dessous (sans elle, la carte se fait quand même). Elle est la plus grande possible sans que la carte, avec toutes les
  // méditations faites, dépasse le format d'une story (1080 × 1920)
  function peinsScene(x, cvx, W, pap, deco) {
    var sans = '"Avenir Next", "Segoe UI", system-ui, sans-serif', r = N > 7 ? 35 : 46, pas = r * 2 + (N > 7 ? 24 : 28), hG = Math.ceil(N / 7) * pas;
    var aMed = S.seances(etat).length > 0, med = null, lg = 0, hd = 0, reste = 0;
    [760, 720, 680, 640, 600, 560, 520, 480, 440, 400].some(function (w) {
      lg = w; hd = deco ? Math.round(w * deco.height / deco.width) : 0; reste = 1920 - (30 + 214 + hd + 46 + hG + 132 + 70);
      if (aMed) med = S.carteMeds(x, etat, reste - 40, w > 600 ? 0 : 1);
      return !aMed || med && !med.reste;
    });
    var H = 1920 - reste + (med ? Math.ceil(med.h) + 40 : 0), y = 30; cvx.height = H;
    nuit(x, W, H);
    surtitre(x, W, y + 44);
    x.save(); x.shadowColor = 'rgba(255,200,130,.4)'; x.shadowBlur = 36; x.fillStyle = '#fff7e8'; x.font = '600 104px "Cormorant Garamond", Georgia, serif';
    x.fillText(M.t('carte_l1', { f: etat.faits.length, n: N, s: etat.faits.length > 1 ? 's' : '' }), W / 2, y + 150); x.restore();
    x.save(); x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 54; x.shadowOffsetY = 22; x.imageSmoothingQuality = 'high';
    if (deco) x.drawImage(deco, (W - lg) / 2, y + 214, lg, hd); x.restore();
    y += 214 + hd + 46;
    for (var j = 1; j <= N; j++) pastille(x, j, W / 2 + ((j - 1) % 7 - 3) * pas, y + r + Math.floor((j - 1) / 7) * pas, r, pap);
    y += hG;
    x.fillStyle = '#d9ccb3'; x.font = '500 33px ' + sans; x.fillText(M.t('carte_l2', { m: minutes(), s: record() }), W / 2, y + 48);
    x.fillStyle = 'rgba(255,247,232,.5)'; x.font = '500 29px ' + sans; x.fillText(dateJ(1) + ' – ' + dateJ(N), W / 2, y + 102);
    if (med) S.peinsMeds(x, med, W / 2, y + 138);
    fin2(cvx);
  }
  function aVenir() { var a = jourAuj(); return J.filter(function (x) { return !fait(x.j) && x.j >= a; }); }   // jours à rappeler : ni déjà cochés, ni passés
  function ics() {
    var hm = ($('.dj-heure').value || '08:00').split(':'), hh = Math.min(23, +hm[0] || 0), mi = Math.min(59, +hm[1] || 0);
    var enc = window.TextEncoder ? new TextEncoder() : null;
    function octets(c) { return enc ? enc.encode(c).length : unescape(encodeURIComponent(c)).length; }
    function esc(s) { return String(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
    function plie(l) {   // RFC 5545 : 75 octets par ligne au plus, sans couper un caractère
      var out = [], cur = '', n = 0;
      Array.from(l).forEach(function (c) { var b = octets(c); if (n + b > (out.length ? 74 : 75)) { out.push(cur); cur = ''; n = 0; } cur += c; n += b; });
      out.push(cur); return out.join('\r\n ');
    }
    function loc(d) { return d.getFullYear() + deux(d.getMonth() + 1) + deux(d.getDate()) + 'T' + deux(d.getHours()) + deux(d.getMinutes()) + '00'; }
    var url = adresse(), stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d{3}/, '');
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MeditaDream//' + KEY + '//' + lang.toUpperCase(), 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:' + esc(M.t('titre'))];
    function quand(x) { var d = lit(S.dateDe(etat, x.j)); d.setHours(hh, mi, 0, 0); return d; }
    var or = S.origine(etat).replace(/-/g, ''), seq = S.arrets(etat);   // après une pause, les mêmes rendez-vous changent de date dans l'agenda
    var tous = aVenir(), reste = tous.filter(function (x) { return quand(x) > new Date(); });   // aujourd'hui, l'heure choisie est peut-être passée
    (reste.length ? reste : tous).forEach(function (x) {
      var d = quand(x);
      var f = new Date(d.getTime() + Math.max(3, x.min) * 60000), r = M.t('ics_titre', { j: x.j, t: deuxNoms(x.j), m: x.min });
      var desc = x.c + '\n\n' + (x.f || []).map(function (e, i) { return (i + 1) + '. ' + e; }).join('\n') + '\n\n' + url + '#jour-' + x.j;
      L.push('BEGIN:VEVENT', 'UID:' + KEY + '-' + or + '-' + x.j + '@' + (location.hostname || 'meditadream.com'), 'DTSTAMP:' + stamp);
      if (seq) L.push('SEQUENCE:' + seq);
      L.push(
        'DTSTART:' + loc(d), 'DTEND:' + loc(f), 'SUMMARY:' + esc(r), 'DESCRIPTION:' + esc(desc), 'URL:' + url + '#jour-' + x.j,
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + esc(r), 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT');
    });
    L.push('END:VCALENDAR');
    telecharge(new Blob([L.map(plie).join('\r\n') + '\r\n'], { type: 'text/calendar;charset=utf-8' }), slug(M.t('ics_nom')) + '.ics');
    M.garde(KEY + '_agenda', etat.id);   // au retour d'une pause, la page rappellera de les remettre
    M.bulle(M.t('ics_ok'));
    M.mesure('ics', { jours: N });
  }
  function debutDuJour(neuf) {   // la date proposée reste « aujourd'hui », même page ouverte depuis la veille ; une date choisie ne bouge pas
    var c = $('.dj-debut'), a = iso(new Date());
    if (neuf || !c.value || c.value === debutMis) c.value = debutMis = a;
  }
  function changer(b) {
    if (etat && (etat.faits.length || Object.keys(etat.notes).length) && !chgT) {   // deux touchers : on ne perd pas son chemin par mégarde
      b.textContent = M.t('changer_ok');
      chgT = setTimeout(function () { chgT = 0; b.textContent = M.t('changer'); }, 4000);
      return;
    }
    clearTimeout(chgT); chgT = 0; b.textContent = M.t('changer');
    arrete(); noteSauve(false); noteJ = 0;
    S.archive(etat, fiche(), 'recommence');   // 18-12 : rien ne se perd, il va dans « Tes défis passés »
    etat = null; M.garde(KEY, null);
    try { if (window.__mdApp && window.__mdApp.annuleRappels) window.__mdApp.annuleRappels(); } catch (e) {}   // 12-12 : dans l'app, les rappels déjà programmés partent avec le défi
    debutDuJour(true);
    accueil();
    root.scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'start' });
  }

  function versHaut() {   // la scène ; pas elle-même : sur ordinateur elle suit l'écran, la page resterait en bas
    var t = $('.df-scene'); t = t && !t.hidden ? t.parentNode : $('.dj-tete');
    if (t && t.scrollIntoView) t.scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'start' });
  }
  function metEnPause() {   // 24-12 : un seul toucher, rien ne se perd ; il attend tout en haut du départ
    arrete(); noteSauve(false);
    if (!S.pause(etat, fiche())) { M.bulle(M.t('sv_p_echec')); return; }
    noteJ = 0; etat = null; debutDuJour(true); accueil();
    $('.dj-depart .sv-pauses').scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'center' });
    M.bulle(M.t('sv_p_ok'));
  }
  function reprendre(id) {   // un défi en pause revient au même jour ; celui d'ici attend à son tour
    arrete(); noteSauve(false);
    var r = S.reprends(id, KEY, etat, etat && fiche(), charge);
    if (!r) { S.passes(etat ? etat.id : ''); if (r === null) M.bulle(M.t('sv_p_echec')); return false; }
    noteJ = 0; etat = r.etat;
    afficheDefi(0, true); versHaut();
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

  document.addEventListener('df:refais', function () {   // « Refaire ce défi » d'un défi passé : le départ, ou la demande de « Recommencer »
    var b = etat ? $('.dj-changer') : $('.dj-go button'); if (!b) return;
    if (etat && !chgT) changer(b);   // un défi est en cours : un deuxième toucher le range dans les défis passés
    b.scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'center' }); b.focus({ preventScroll: true });
  });

  // ───────────── démarrer, reprendre ─────────────
  function accueil() {   // aucun défi en cours : le programme et la date de départ
    vue('intro'); S.passes('');
    signale('df:maj', { faits: 0, jours: 0, jour: 0, cle: KEY, id: '' });
  }
  function afficheDefi(j, focus) {
    vue('defi'); S.passes(etat.id);
    var a = vuJ = jourAuj();
    jour(j || Math.max(1, Math.min(N, a)), false);
    maj();
    if (focus) { var b = $('.dj-ol button[data-j="' + sel + '"]'); if (b) b.focus({ preventScroll: true }); }
  }
  $('.dj-go').addEventListener('submit', function (ev) {
    ev.preventDefault(); debutDuJour();
    var d = $('.dj-debut').value || iso(new Date());
    if (!/^\d{4}-\d\d-\d\d$/.test(d)) d = iso(new Date());
    etat = charge({ debut: d }); if (!etat) return;
    garde();
    M.mesure('debut', { jours: N });
    afficheDefi(1, true);
    dire(M.t('dire_cree', { d: dateJ(1, true) }));
    versHaut();
    synchro();   // une méditation déjà faite aujourd'hui compte
  });
  root.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('button'); if (!b || !root.contains(b) || !etat) return;
    if (b.hasAttribute('data-j')) { jour(+b.getAttribute('data-j'), true); b.focus(); }
    else if (b.classList.contains('dj-fait')) { if (ouvert(sel)) marque(sel, !fait(sel)); }
    else if (b.classList.contains('dj-lance')) lance();
    else if (b.classList.contains('dj-pause')) pause();
    else if (b.classList.contains('dj-stop')) arrete();
    else if (b.classList.contains('dj-partage')) partage();
    else if (b.classList.contains('dj-carteb')) carteImage();
    else if (b.classList.contains('dj-ics')) ics();
    else if (b.classList.contains('dj-changer')) changer(b);
    else if (b.classList.contains('dj-pauser')) metEnPause();
  });
  root.addEventListener('change', function (ev) {
    var t = ev.target;
    if (t && t.name === KEY + '-porte') { etat.porte = +t.value; garde(); porteTexte(); }
  });
  root.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('.dj-aide a, .dj-suite a, .dj-pok a');
    if (a) M.mesure('lien', { vers: a.closest('.dj-suite') ? 'suite' : a.closest('.ot-med') ? 'seance' : a.getAttribute('data-dj-lien') || 'porte', jour: sel });
  });
  $('.dj-jours').addEventListener('keydown', function (ev) {   // flèches : jour précédent ou suivant, une semaine plus haut ou plus bas
    var d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7, Home: -99, End: 99 }[ev.key]; if (!d || !etat) return;
    ev.preventDefault(); jour(sel + d, true); var b = $('.dj-ol button[data-j="' + sel + '"]'); if (b) b.focus();
  });
  var nt = $('.dj-nt');
  nt.addEventListener('input', function () { compte(); $('.dj-ns').textContent = ''; clearTimeout(viteT); viteT = setTimeout(noteVite, 120); clearTimeout(noteT); noteT = setTimeout(function () { noteSauve(true); }, 600); });
  nt.addEventListener('blur', function () { if (noteT) noteSauve(true); });
  window.addEventListener('pagehide', function () { if (noteT) noteSauve(false); });
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden' && noteT) noteSauve(false); });   // app quittée en pleine note
  var rT = 0;
  window.addEventListener('resize', function () { clearTimeout(rT); rT = setTimeout(function () { S.note.hauteur(nt); }, 150); });
  window.addEventListener('hashchange', function () { var h = (location.hash || '').match(/^#jour-(\d+)$/); if (h && etat) jour(+h[1], true); else parReprise(); });

  // ───────────── au chargement ─────────────
  S.choisit(function () { return etat; }, function () { return sel; }, function () { garde(); medits(); });   // une autre méditation, prise dans tout le catalogue
  debutDuJour(true);
  function reprend() {   // défi gardé → état ; terminé depuis la dernière visite, il rejoint les défis passés
    var x = M.lit(KEY, null); etat = charge(x);
    if (etat && JSON.stringify(etat) !== JSON.stringify(x)) S.garde(KEY, etat);
    if (etat) S.archive(etat, fiche());
  }
  function relire() {   // retour sur la page : un autre écran a pu changer le défi, ou le jour a changé
    if (ch) return;   // minuteur en route : on ne touche à rien
    debutDuJour();
    var autre = !S.perdu(KEY) && JSON.stringify(M.lit(KEY, null)) !== JSON.stringify(etat);
    if (autre) reprend();
    if (etat && (autre || vuJ !== jourAuj())) afficheDefi(0, false);
    else if (autre) accueil();
    else S.passes(etat ? etat.id : '');
    synchro();
  }
  reprend();
  if (parReprise()) { /* un défi en pause vient de revenir */ }
  else if (etat) { var h = (location.hash || '').match(/^#jour-(\d+)$/); afficheDefi(h ? +h[1] : 0, false); }
  else accueil();
  S.retour(KEY, relire);
  if (M.surSeancesApp) M.surSeancesApp(synchro);
  window.addEventListener('load', synchro);   // sur Android, l'app peut donner ses séances après ce script
  synchro();
})();
