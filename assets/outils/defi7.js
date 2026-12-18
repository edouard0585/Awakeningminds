/* MeditaDream · défi 7 jours (arc-en-ciel) et défi 14 jours (carte de la montée), 11-12-2026. Dépend de commun.js (window.MDO).
   Racine : .dj[data-dj] (id stable « <clé>-outil »). Réglages : MDO.D.dj = {cle, mode: 'arc' | 'carte', n, mi, jours: [{j, min, t, c, f, h, ico}], arc | carte}.
   Accueil (programme + date de départ) → le défi : bandeau des jours (boutons), feuille du jour (étapes, pourquoi ça marche),
   minuteur intégré (bol tibétain au début et à la fin, le jour se coche à la fin), « c'est fait », note de 2 000 signes,
   bilan de mi-parcours (14 jours, jour 7), bilan final (dernier jour), partage, carte image (canvas), rappels d'agenda (.ics),
   « recommencer » en deux touchers. Jours à venir lisibles mais pas cochables ; jours passés rattrapables.
   Illustration : arc → calque des couleurs (canvas, multiplié par la page) colorié bande par bande ; carte → chemin, étapes et
   marcheur en SVG. MDO.reduit : aucune animation (état final dessiné d'un coup).
   Ce navigateur seulement : mdo_<clé> = {debut:'2026-12-11', faits:[1,2], notes:{'2':'…'}, porte:3, id, auto, decoches, seances}.
   Adresse #jour-3 : ouvre le jour 3 d'un défi commencé.
   Mesure : MDO.mesure('debut' | 'jour' | 'fin' | 'minuteur' | 'ics' | 'carte' | 'note' | 'lien', {jour}).
   12-12 : jour de grâce (une fois par semaine, un oubli ne casse pas la série : chaine) ; écran sombre pendant le
   minuteur intégré (case « Écran sombre pendant le minuteur », éteinte par défaut : window.MDO_SOMBRE, ecran-sombre.js).
   18-12 : suivi commun (defis/suivi.js, window.MDO_DEFIS) : une méditation terminée dans l'app coche son jour et rejoint
   l'historique ; un jour décoché à la main ne se recoche jamais seul ; défi fini ou recommencé → « Tes défis passés » ;
   au retour sur la page, l'état gardé est relu (relire).
   18-12 (soir) : la plante qui pousse, en haut d'un défi en cours (defis/scenes.js, chargé avant ce script) : le lotus de 7 jours,
   le bambou de 14 jours. Elle suit « df:maj » {faits, jours, jour, cle, id}, lancé sur la racine à chaque changement (jours : 0
   quand aucun défi n'est affiché), et « df:choix » {jours} à l'accueil, pour l'annonce. L'arc-en-ciel et la carte de la montée
   passent alors sous le jour. La carte à télécharger montre la plante du jour, encadrée (MDO_DEFIS.decor) ; sans elle, l'ancienne carte.
   18-12 (soir, relecture) : la note est gardée presque à chaque frappe (noteVite) ; la date de départ proposée suit le jour quand
   la page reste ouverte (debutDuJour) ; le fichier d'agenda saute les jours déjà cochés (ics). */
(function () {
  'use strict';
  var M = window.MDO, S = window.MDO_DEFIS; if (!M || !S) return;
  var root = document.querySelector('.dj[data-dj]'); if (!root) return;
  var D = M.D.dj || {}, KEY = D.cle || root.getAttribute('data-dj'), J = D.jours || [], N = J.length || +D.n || 7, MODE = D.mode || 'arc';
  var MI = +D.mi || 0, lang = M.lang || document.documentElement.lang || 'fr';
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var etat = null, sel = 1, noteT = 0, noteJ = 0, chgT = 0, vuJ = 0, ch = null, anim = null;
  var noteV = null, viteT = 0, debutMis = '';   // note d'avant la frappe (null : rien en attente) ; date de départ mise par la page
  var COUL = (D.arc || {}).couleurs || [], NOMS = Array.isArray((M.D.t || {}).couleurs) ? M.D.t.couleurs : [];
  if (M.reduit) root.classList.add('dj-fixe');
  var INTRO = { k: $('.dj-k').textContent, h: $('.dj-titre').textContent, p: $('.dj-sous').textContent };

  // ───────────── petits outils ─────────────
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function deux(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + deux(d.getMonth() + 1) + '-' + deux(d.getDate()); }
  function lit(s) { var p = String(s || '').split('-'); return new Date(+p[0], (+p[1] || 1) - 1, +p[2] || 1, 12); }
  function ajoute(d, j) { var x = new Date(d.getTime()); x.setDate(x.getDate() + j); return x; }
  function jourAuj() { return Math.round((lit(iso(new Date())) - lit(etat.debut)) / 864e5) + 1; }
  function dateJ(j, long) { return new Intl.DateTimeFormat(lang, long ? { weekday: 'long', day: 'numeric', month: 'long' } : { day: 'numeric', month: 'long' }).format(ajoute(lit(etat.debut), j - 1)); }
  function tt(k, v, d) { var s = M.t(k, v); return s === k ? (d == null ? '' : d) : s; }   // libellé facultatif
  function dire(t) { var d = $('.dj-dire'); d.textContent = ''; setTimeout(function () { d.textContent = t; }, 60); }
  function fait(j) { return etat.faits.indexOf(j) >= 0; }
  function ouvert(j) { return j <= jourAuj(); }
  function fiche() { return { cle: KEY, jours: N, minutesJours: J.map(function (x) { return x.min; }), titre: tt('aria', null, M.t('titre')) }; }
  function garde() { S.garde(KEY, etat); S.archive(etat, fiche()); }   // 18-12 : défi terminé → aussi dans les défis passés
  function pop(el) { if (M.reduit || !el) return; el.classList.remove('dj-pop'); void el.offsetWidth; el.classList.add('dj-pop'); }
  function jx(j) { return J[j - 1] || { j: j, min: 5, t: '', c: '', f: [] }; }
  function minutes() { return etat.faits.reduce(function (s, j) { return s + (jx(j).min || 0); }, 0); }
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
    return S.prepare({ debut: x.debut, faits: x.faits, notes: propres(x.notes), porte: +x.porte >= 1 && +x.porte <= N ? +x.porte : 0, id: x.id, auto: x.auto, decoches: x.decoches, seances: x.seances }, KEY, N);
  }
  function modele(k) { var t = $('template[data-i="' + k + '"]'); return t ? t.innerHTML : ''; }

  // ───────────── vues ─────────────
  function vue(v) {
    root.setAttribute('data-v', v);
    var d = v === 'defi';
    $('.dj-depart').hidden = d; $('.dj-encours').hidden = !d; $('.dj-fin2').hidden = !d; $('.dj-serie').hidden = !d; $('.dj-prog').hidden = !d;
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
    $('.dj-sous').textContent = (a < 1 ? M.t('sous_avant', { d: dateJ(1, true) }) : fini() ? M.t('sous_fini', { f: f, n: N })
      : M.t('sous_encours', { d: dateJ(1), j: a, n: N })).replace(/ · .+$/, function (s) { return '\u00a0· ' + s.slice(3).replace(/ /g, '\u00a0'); });   // « jour 6 sur 14 » reste entier
    var se = $('.dj-serie'); se.classList.toggle('zero', !s);
    $('.dj-sn').textContent = s; $('.dj-sl').textContent = s ? M.t(s > 1 ? 'serie_n' : 'serie_1') : M.t('serie_0');
    $('.dj-prog .ot-barre i').style.width = Math.round(f / N * 100) + '%';
    $('.dj-pc').textContent = M.t('pc', { f: f, n: N });
    var gr = $('.dj-grace'); if (gr) { gr.hidden = !(a >= 1 && a <= N && grace()); gr.textContent = gr.hidden ? '' : tt('grace_ok').replace(/:\s+/, ':\n'); }
    root.classList.toggle('dj-complet', f >= N);
    S.histoire(etat);
    signale('df:maj', { faits: f, jours: N, jour: a, cle: KEY, id: etat.id });
  }
  function etatJ(j) { return fait(j) ? 'ok' : j === jourAuj() ? 'auj' : j < jourAuj() ? 'passe' : 'futur'; }
  function bandeau() {
    $$('.dj-ol button').forEach(function (b) {
      var j = +b.getAttribute('data-j'), e = etatJ(j);
      b.className = e + (j === jourAuj() && e === 'ok' ? ' auj' : '') + (j === sel ? ' sel' : '');
      b.setAttribute('aria-label', M.t('cell', { j: j, t: jx(j).t, etat: M.t('etat_' + e) }));
      if (j === sel) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
    });
    $$('.dj-semn').forEach(function (s) {
      var k = +s.getAttribute('data-s'), f = 0; for (var j = k * 7 + 1; j <= k * 7 + 7; j++) if (fait(j)) f++;
      s.textContent = M.t('semn', { f: f, n: 7 });
    });
  }
  function maj() { entete(); bandeau(); dessin(); bilan(); }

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
    btns(); bandeau(); bilan(); S.jour(etat, j);
    if (annonce) dire(M.t('dire_jour', { j: j, t: jx(j).t }));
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
    entete(); bandeau(); btns(); bilan();
    if (oui) coches([j], M.t('dire_fait', { j: j, f: etat.faits.length, n: N, c: NOMS[j - 1] || '' }));
    else { dessin(); dire(M.t('dire_defait', { j: j })); }
  }
  function coches(l, t) {   // jours qui viennent d'être cochés : dessin, phrase, mesure
    var tout = etat.faits.length >= N;
    fete(l[l.length - 1]);
    l.forEach(function (j, i) { pop($('.dj-ol button[data-j="' + j + '"]')); M.mesure(tout && i === l.length - 1 ? 'fin' : 'jour', { jour: j, jours: N }); });
    dire(window.MDO_SCENES ? t + ' ' + window.MDO_SCENES.phrase(etat.faits.length, N) : t);   // avec la phrase du nouveau jour de la plante
    if (tout && tt('fete_fin')) M.bulle(M.t('fete_fin'));
  }
  function seances7() {   // 18-12 : « Écoutée le… » ; une séance plus longue encore verrouillée dans l'app ne se montre pas
    $$('.dj-long').forEach(function (d) { d.hidden = !S.ouverte(d.getAttribute('data-s')); });
    // la séance du jour attend encore des points : à sa place, une séance ouverte du même thème ; elle revient dès qu'elle s'ouvre
    $$('template.dj-ouv').forEach(function (m) {
      var ferme = !S.ouverte(m.getAttribute('data-s')), l = m.parentNode, g;
      if (ferme && !m.mdoUl) m.mdoUl = l.insertBefore(document.importNode(m.content.firstElementChild, true), m.nextSibling);
      m.previousElementSibling.hidden = ferme;
      if (m.mdoUl) m.mdoUl.hidden = !ferme;
      if (ferme && (g = l.querySelector('.dj-long[data-s="' + m.getAttribute('data-p') + '"]'))) g.hidden = true;
    });
    S.mentions(root);
  }
  function synchro() {   // 18-12 : méditations terminées dans l'app → gardées avec le défi, et leur jour se coche tout seul
    seances7();
    if (!etat) return;
    var avant = JSON.stringify(etat), l = S.synchro(etat, N);
    if (JSON.stringify(etat) === avant) return;
    garde();
    entete(); bandeau(); btns(); bilan(); S.jour(etat, sel);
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
    garde();
    if (rendu) { $('.dj-ns').textContent = M.t('note_ok'); if (noteJ === MI || noteJ === N) bilan(); }
    if (!avant && v) M.mesure('note', { jour: noteJ });
  }

  // ───────────── bilans ─────────────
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
    var de = final ? 1 : 1, f = 0, mn = 0;
    for (var x = de; x <= j; x++) if (fait(x)) { f++; mn += jx(x).min; }
    var h = '';
    if (!final) {   // camp de base (jour 7 du défi 14 jours)
      h = '<p class="dj-blk">' + E(M.t('mi_k')) + '</p><h3 class="dj-blh">' + modele('lanterne-de-pierre') + '<span>' + E(M.t('mi_h')) + '</span></h3>'
        + '<p class="dj-blp">' + E(M.t('mi_p')) + '</p>'
        + stats([[f + '/' + j, M.t('final_jours')], [mn, M.t('final_min')], [record7(), M.t('final_record')]]) + medit(j);
      var n7 = notesDe(1, j);
      h += '<p class="dj-blt">' + E(M.t('final_notes')) + '</p>' + (n7 || '<p class="dj-blf">' + E(M.t('final_sans_note')) + '</p>');
      h += '<div class="dj-blq"><p>' + E(M.t('mi_q')) + '</p></div>';
    } else {
      var tout = etat.faits.length >= N;
      h = '<p class="dj-blk">' + E(M.t('final_k')) + '</p><h3 class="dj-blh">' + modele(MODE === 'arc' ? 'porte-ouverte' : 'medaille-montagne') + '<span>'
        + E(M.t(tout ? 'final_h' : 'final_h0', { f: etat.faits.length, n: N })) + '</span></h3>'
        + '<p class="dj-blp">' + E(M.t('final_p')) + '</p>'
        + stats([[etat.faits.length + '/' + N, M.t('final_jours')], [minutes(), M.t('final_min')], [record(), M.t('final_record')]]) + medit(N);
      var nn = notesDe(1, N);
      h += '<p class="dj-blt">' + E(M.t('final_notes')) + '</p>' + (nn || '<p class="dj-blf">' + E(M.t('final_sans_note')) + '</p>');
      if (MODE === 'arc') {   // ta porte préférée
        h += '<p class="dj-blt">' + E(M.t('porte_t')) + '</p><fieldset class="dj-portes"><legend>' + E(M.t('porte_p')) + '</legend>'
          + J.map(function (x) {
            return '<input type="radio" name="' + KEY + '-porte" id="' + KEY + '-p' + x.j + '" value="' + x.j + '"' + (etat.porte === x.j ? ' checked' : '') + '>'
              + '<label for="' + KEY + '-p' + x.j + '" style="--c:' + (COUL[x.j - 1] || '#d4af6a') + '"><i></i>' + E(x.court || x.t) + '</label>';
          }).join('') + '</fieldset><p class="dj-pok" aria-live="polite"></p>';
      }
      var tpl = $('.dj-suite-tpl');
      h += '<p class="dj-blt">' + E(M.t('suite_t')) + '</p>' + (tpl ? tpl.innerHTML : '');
    }
    b.innerHTML = h;
    if (final && MODE === 'arc') porteTexte();
  }
  function record7() { var r = 0; for (var j = 1; j <= Math.min(7, N); j++) if (fait(j)) r = Math.max(r, chaine(j).s); return r; }
  function porteTexte() {
    var p = $('.dj-pok'); if (!p) return;
    var x = etat.porte ? jx(etat.porte) : null;
    if (!x) { p.innerHTML = ''; return; }
    p.innerHTML = E(M.t('porte_ok', { t: x.court || x.t, m: x.min })) + (x.h ? ' <a href="' + E(x.h) + '">' + E(M.t('porte_lien')) + ' →</a>' : '');
  }

  // ───────────── illustration : arc-en-ciel (calque des couleurs) ─────────────
  var cv = $('.dj-cv'), sv = $('.dj-sv'), A = D.arc || {}, C = D.carte || {}, coul = null, NS = 'http://www.w3.org/2000/svg';
  function el(n, at, par) { var e = document.createElementNS(NS, n); for (var k in at) if (Object.prototype.hasOwnProperty.call(at, k)) e.setAttribute(k, at[k]); if (par) par.appendChild(e); return e; }
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function bandeArc(x, s, j, t) {   // x : contexte, s : échelle image → canvas, j : jour (bande), t : part coloriée 0 → 1
    if (!coul || t <= 0) return;
    var i = j - 1, ro = (A.r0 - i * A.bande + 2) * s, ri = (A.r0 - (i + 1) * A.bande - 2) * s, cx = A.cx * s, cy = A.cy * s;
    var a0 = Math.PI - 0.32, a1 = a0 + (Math.PI + 0.64) * Math.min(1, t);
    x.save(); x.beginPath(); x.arc(cx, cy, ro, a0, a1); x.arc(cx, cy, ri, a1, a0, true); x.closePath(); x.clip();
    x.drawImage(coul, 0, 0, A.w * s, A.h * s);
    x.globalCompositeOperation = 'multiply'; x.globalAlpha = 0.6; x.drawImage(coul, 0, 0, A.w * s, A.h * s);   // deuxième couche de crayon : couleurs plus franches
    x.restore();
  }
  function tailleCv() {
    if (!cv) return 1;
    var r = cv.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1), w = Math.max(1, Math.min(A.w, Math.round(r.width * dpr)));
    if (cv.width !== w) { cv.width = w; cv.height = Math.round(w * A.h / A.w); }
    return w / A.w;
  }
  function peintArc(enCours) {   // enCours = {j, t} pendant l'animation d'une bande
    if (!cv || !etat) return;
    var s = tailleCv(), x = cv.getContext('2d');
    x.clearRect(0, 0, cv.width, cv.height);
    etat.faits.forEach(function (j) { if (!enCours || j !== enCours.j) bandeArc(x, s, j, 1); });
    if (enCours) bandeArc(x, s, enCours.j, enCours.t);
  }
  function chargeCouleurs(fin) {
    if (coul) { fin(); return; }
    var im = new Image(), l = A.img || [];
    im.decoding = 'async';
    im.onload = function () { coul = im; fin(); };
    im.src = (cv && cv.getBoundingClientRect().width * (window.devicePixelRatio || 1) > 700 ? l[1] : l[0]) || l[0];
  }
  function svArc() {   // bande du jour : pointillés à colorier
    if (!sv) return;
    sv.innerHTML = '';
    var a = jourAuj();
    if (a >= 1 && a <= N && !fait(a)) {
      var i = a - 1, r = A.r0 - (i + 0.5) * A.bande;
      el('path', { 'class': 'auj-b', d: 'M' + (A.cx - r) + ' ' + A.cy + ' A' + r + ' ' + r + ' 0 0 1 ' + (A.cx + r) + ' ' + A.cy, stroke: COUL[i] || '#a3301c', 'stroke-width': 9 }, sv);
    }
  }

  // ───────────── illustration : carte de la montée ─────────────
  var carte = null;
  function arr() { var a = C.arrivee || [C.sommet[0], C.sommet[1] + 30]; return { x: a[0], y: a[1] }; }   // le marcheur arrivé, sous le monastère
  function pt(j) { var a = (C.arrets || [])[j - 1]; return a ? { x: a[0], y: a[1] } : { x: 0, y: 0 }; }
  function prepareCarte() {
    if (carte || !sv) return;
    sv.innerHTML = '';
    var df = el('defs', {}, sv), g = el('radialGradient', { id: 'dj-lueur' }, df);
    el('stop', { offset: '0', 'stop-color': '#ffe7a8', 'stop-opacity': '.9' }, g); el('stop', { offset: '.45', 'stop-color': '#ffc764', 'stop-opacity': '.38' }, g);
    el('stop', { offset: '1', 'stop-color': '#ffb347', 'stop-opacity': '0' }, g);
    carte = {};
    carte.lueur = el('circle', { 'class': 'lueur', cx: C.camp[0], cy: C.camp[1], r: 86 }, sv);
    carte.lueurS = el('circle', { 'class': 'lueur', cx: C.sommet[0], cy: C.sommet[1] - 50, r: 150 }, sv);
    var tout = (C.arrets || []).map(function (a) { return a.join(','); }).join(' ');
    el('polyline', { 'class': 'chemin', points: tout + ' ' + arr().x + ',' + arr().y }, sv);
    carte.marche = el('polyline', { 'class': 'marche', points: '' }, sv);
    carte.seg = el('line', { 'class': 'marche', x1: 0, y1: 0, x2: 0, y2: 0, opacity: 0 }, sv);
    carte.arrets = (C.arrets || []).map(function (a, i) {
      var gg = el('g', {}, sv);
      var h = el('circle', { 'class': 'halo', cx: a[0], cy: a[1], r: 20 }, gg);
      var c = el('circle', { 'class': 'arret', cx: a[0], cy: a[1], r: 17 }, gg);
      var k = el('path', { 'class': 'coche', d: 'M' + (a[0] - 7.5) + ' ' + (a[1] + 0.5) + 'l5 5 10-11' }, gg);
      return { g: gg, h: h, c: c, k: k };
    });
    var ico = D.img && D.img.ico || '/assets/outils/defi7/icones/';
    carte.drap = el('image', { 'class': 'drap', href: ico + 'drapeaux-de-priere-160.webp', x: C.drapeaux[0] - 60, y: C.drapeaux[1] - 60, width: 120, height: 120 }, sv);
    carte.pas = el('g', { 'class': 'pas' }, sv);
    el('ellipse', { cx: 0, cy: -5, rx: 30, ry: 8, fill: 'rgba(40,25,10,.28)' }, carte.pas);
    el('image', { href: ico + 'marcheur-pieds-nus-160.webp', x: -60, y: -124, width: 120, height: 120 }, carte.pas);
  }
  function posCarte() {   // où se tient le marcheur : dernier jour fait (au sommet si tout est fait), sinon le départ
    if (etat.faits.length >= N) return arr();
    var m = etat.faits.length ? etat.faits[etat.faits.length - 1] : 1;
    return pt(m);
  }
  function peintCarte(nouveau) {
    if (!sv || !etat) return;
    prepareCarte();
    var a = jourAuj(), max = etat.faits.length ? etat.faits[etat.faits.length - 1] : 0, pts = [];
    for (var j = 1; j <= max; j++) { if (nouveau && j === nouveau && j === max && j > 1) break; pts.push(pt(j).x + ',' + pt(j).y); }
    if (etat.faits.length >= N && !(nouveau === N)) pts.push(arr().x + ',' + arr().y);
    carte.marche.setAttribute('points', pts.join(' '));
    carte.arrets.forEach(function (s, i) {
      var j = i + 1, ok = fait(j);
      s.c.setAttribute('class', 'arret' + (ok ? ' ok' : j === a ? ' auj' : ''));
      s.k.style.display = ok ? '' : 'none';
      s.h.style.display = !ok && j === a ? '' : 'none';
    });
    carte.lueur.classList.toggle('on', fait(7) || (MI && etat.faits.filter(function (j) { return j <= MI; }).length >= MI));
    carte.lueurS.classList.toggle('on', etat.faits.length >= N);
    carte.drap.classList.toggle('on', etat.faits.length >= N);
    pose(posCarte());
  }
  function pose(p) { carte.pas.style.transform = 'translate(' + p.x + 'px,' + p.y + 'px)'; }
  function introCarte() {   // accueil : le chemin à parcourir, le marcheur au bord du lac
    if (!sv) return;
    prepareCarte();
    carte.marche.setAttribute('points', '');
    carte.arrets.forEach(function (s) { s.c.setAttribute('class', 'arret'); s.k.style.display = 'none'; s.h.style.display = 'none'; });
    carte.lueur.classList.remove('on'); carte.lueurS.classList.remove('on'); carte.drap.classList.remove('on');
    pose(pt(1));
  }
  function segment(j, fin) {   // le chemin se trace du jour précédent au jour j, puis le marcheur avance
    var a = pt(Math.max(1, j - 1)), b = pt(j);
    var s = carte.seg, L = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    s.setAttribute('x1', a.x); s.setAttribute('y1', a.y); s.setAttribute('x2', b.x); s.setAttribute('y2', b.y);
    s.style.transition = 'none'; s.style.strokeDasharray = L; s.style.strokeDashoffset = L; s.setAttribute('opacity', 1);
    void s.getBoundingClientRect();
    s.style.transition = 'stroke-dashoffset .9s cubic-bezier(.4,.1,.3,1)'; s.style.strokeDashoffset = 0;
    setTimeout(function () { s.setAttribute('opacity', 0); fin(); }, 950);
  }

  // ───────────── dessin et fêtes ─────────────
  function dessin() {
    if (!etat) return;
    if (MODE === 'arc') { chargeCouleurs(function () { peintArc(anim); }); svArc(); }
    else peintCarte();
  }
  function fete(j) {
    if (MODE === 'arc') {
      svArc();
      if (M.reduit || !cv) { dessin(); return; }
      chargeCouleurs(function () {
        var t0 = performance.now(), d = 1500;
        anim = { j: j, t: 0 };
        (function pas(t) {
          if (!anim || anim.j !== j) return;
          anim.t = ease(Math.min(1, (t - t0) / d)); peintArc(anim);
          if (anim.t < 1) requestAnimationFrame(pas); else { anim = null; peintArc(); }
        })(t0);
      });
    } else {
      prepareCarte();
      if (M.reduit) { peintCarte(); return; }
      peintCarte(j);
      segment(j, function () { peintCarte(); });
    }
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
    var W = 1080, H = 1350, cvx = document.createElement('canvas'); cvx.width = W; cvx.height = H;
    var x = cvx.getContext('2d'), ico = D.img && D.img.ico || '/assets/outils/defi7/icones/';
    var U = MODE === 'arc' ? [(A.papier || [])[1], (A.img || [])[1]] : [(C.img || [])[1], ico + 'marcheur-pieds-nus-160.webp', ico + 'drapeaux-de-priere-160.webp'];
    var polices = document.fonts && document.fonts.load ? Promise.all([document.fonts.load('600 80px "Cormorant Garamond"'), document.fonts.load('600 30px "Avenir Next"')]).catch(function () {}) : Promise.resolve();
    polices.then(function () { decor(function (deco) {
      if (deco) images([papier()], function (I) { peinsScene(x, cvx, W, I[papier()], deco); });
      else images(U.filter(Boolean), function (I) { peinsCarte(x, cvx, W, H, I, U); });
    }); });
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
  function pastille(x, j, cx, cy, r, pap) {   // un jour fait : une touche d'aquarelle sur du papier ; sinon un cercle, doré aujourd'hui
    var ok = fait(j);
    x.save(); x.beginPath(); x.arc(cx, cy, ok ? r : r - 1.5, 0, 7);
    if (ok) {
      x.fillStyle = COUL[j - 1] || '#DE9A55'; x.fill(); x.clip();
      if (pap) { x.globalCompositeOperation = 'multiply'; x.drawImage(pap, cx - r, cy - r, r * 2, r * 2); }
    } else { x.lineWidth = 3; x.strokeStyle = j === jourAuj() ? '#F3D9A4' : 'rgba(255,247,232,.3)'; x.stroke(); }
    x.restore();
    x.fillStyle = ok ? ((D.arc || {}).texte || [])[j - 1] || '#2a1d10' : 'rgba(255,247,232,.6)'; x.textAlign = 'center'; x.textBaseline = 'middle';
    x.font = '600 ' + Math.round(r * 0.96) + 'px "Cormorant Garamond", Georgia, serif'; x.fillText(String(j), cx, cy + r * 0.04); x.textBaseline = 'alphabetic';
  }
  // 18-12 : le dessin entier, encadré, et les jours dessous. Il est le plus grand possible sans que la carte, avec toutes les
  // méditations faites, dépasse le format d'une story (1080 × 1920)
  function peinsScene(x, cvx, W, pap, deco) {
    var sans = '"Avenir Next", "Segoe UI", system-ui, sans-serif', r = N > 7 ? 35 : 46, pas = r * 2 + (N > 7 ? 24 : 28), hG = Math.ceil(N / 7) * pas;
    var aMed = S.seances(etat).length > 0, med = null, lg = 0, hd = 0, reste = 0;
    [760, 720, 680, 640, 600, 560, 520, 480, 440, 400].some(function (w) {
      lg = w; hd = Math.round(w * deco.height / deco.width); reste = 1920 - (30 + 214 + hd + 46 + hG + 132 + 130);
      if (aMed) med = S.carteMeds(x, etat, reste - 40, w > 600 ? 0 : 1);
      return !aMed || med && !med.reste;
    });
    var H = 1920 - reste + (med ? Math.ceil(med.h) + 40 : 0), y = 30; cvx.height = H;
    nuit(x, W, H);
    surtitre(x, W, y + 44);
    x.save(); x.shadowColor = 'rgba(255,200,130,.4)'; x.shadowBlur = 36; x.fillStyle = '#fff7e8'; x.font = '600 104px "Cormorant Garamond", Georgia, serif';
    x.fillText(M.t('carte_l1', { f: etat.faits.length, n: N }), W / 2, y + 150); x.restore();
    x.save(); x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 54; x.shadowOffsetY = 22; x.imageSmoothingQuality = 'high';
    x.drawImage(deco, (W - lg) / 2, y + 214, lg, hd); x.restore();
    y += 214 + hd + 46;
    for (var j = 1; j <= N; j++) pastille(x, j, W / 2 + ((j - 1) % 7 - 3) * pas, y + r + Math.floor((j - 1) / 7) * pas, r, pap);
    y += hG;
    x.fillStyle = '#d9ccb3'; x.font = '500 33px ' + sans; x.fillText(M.t('carte_l2', { m: minutes(), s: record() }), W / 2, y + 48);
    x.fillStyle = 'rgba(255,247,232,.5)'; x.font = '500 29px ' + sans; x.fillText(dateJ(1) + ' – ' + dateJ(N), W / 2, y + 102);
    if (med) S.peinsMeds(x, med, W / 2, y + 138);
    x.fillStyle = 'rgba(233,207,152,.75)'; x.font = '600 30px "Cormorant Garamond", Georgia, serif'; x.fillText('meditadream.com', W / 2, H - 56);
    fin2(cvx);
  }
  function peinsCarte(x, cvx, W, H, I, U) {
    // 18-12 : avec des méditations, tout remonte un peu ; la carte grandit s'il le faut, jusqu'au format d'une story (1080 × 1920)
    var libre = H - 110 - 238 - (MODE === 'arc' ? 66 + Math.round(960 * A.h / A.w) + 80 : 60 + 670 + 78), med = S.carteMeds(x, etat, libre, 570);
    if (med && med.h > libre) { H += Math.ceil(med.h - libre); cvx.height = H; }
    nuit(x, W, H);
    var fin = etat.faits.length >= N, bas;
    x.save(); x.shadowColor = 'rgba(0,0,0,.7)'; x.shadowBlur = 50; x.shadowOffsetY = 24;
    if (MODE === 'arc') {
      var w = 960, hh = Math.round(w * A.h / A.w), px = (W - w) / 2, py = med ? 66 : 130, pap = I[U[0]];
      if (pap) x.drawImage(pap, px, py, w, hh);
      x.restore();
      if (I[U[1]]) {   // les bandes faites, multipliées sur le papier
        var off = document.createElement('canvas'); off.width = w; off.height = hh;
        var o = off.getContext('2d'), s = w / A.w, cs = coul; coul = I[U[1]];
        etat.faits.forEach(function (j) { bandeArc(o, s, j, 1); }); coul = cs;
        x.save(); x.globalCompositeOperation = 'multiply'; x.drawImage(off, px, py); x.restore();
      }
      bas = py + hh + 80;
    } else {
      var ch2 = med ? 670 : 820, cw = Math.round(ch2 * C.w / C.h), qx = (W - cw) / 2, qy = med ? 60 : 90, k = cw / C.w;
      if (I[U[0]]) x.drawImage(I[U[0]], qx, qy, cw, ch2);
      x.restore();
      x.save(); x.translate(qx, qy); x.scale(k, k);
      var max = etat.faits.length ? etat.faits[etat.faits.length - 1] : 0;
      x.lineCap = 'round'; x.lineJoin = 'round';
      x.strokeStyle = 'rgba(122,90,58,.75)'; x.lineWidth = 5; x.setLineDash([2, 13]); x.beginPath();
      (C.arrets || []).forEach(function (a, i) { if (i) x.lineTo(a[0], a[1]); else x.moveTo(a[0], a[1]); }); x.lineTo(arr().x, arr().y); x.stroke();
      x.setLineDash([]); x.strokeStyle = '#a3301c'; x.lineWidth = 7; x.beginPath();
      for (var j = 1; j <= max; j++) { var p = pt(j); if (j === 1) x.moveTo(p.x, p.y); else x.lineTo(p.x, p.y); }
      if (fin) x.lineTo(arr().x, arr().y);
      x.stroke();
      (C.arrets || []).forEach(function (a, i) {
        var ok = fait(i + 1);
        x.beginPath(); x.arc(a[0], a[1], 17, 0, Math.PI * 2); x.fillStyle = ok ? '#a3301c' : '#f5ead2'; x.fill(); x.lineWidth = 4; x.strokeStyle = ok ? '#4a1a0e' : '#3d2c1d'; x.stroke();
        if (ok) { x.beginPath(); x.moveTo(a[0] - 7.5, a[1] + 0.5); x.lineTo(a[0] - 2.5, a[1] + 5.5); x.lineTo(a[0] + 7.5, a[1] - 5.5); x.strokeStyle = '#fff6e6'; x.lineWidth = 4.5; x.stroke(); }
      });
      if (fin && I[U[2]]) x.drawImage(I[U[2]], C.drapeaux[0] - 60, C.drapeaux[1] - 60, 120, 120);
      var q = posCarte(); if (I[U[1]]) x.drawImage(I[U[1]], q.x - 60, q.y - 124, 120, 120);
      x.restore();
      bas = qy + ch2 + 78;
    }
    surtitre(x, W, bas);
    x.fillStyle = '#fff7e8'; x.font = '600 84px "Cormorant Garamond", Georgia, serif';
    x.fillText(M.t('carte_l1', { f: etat.faits.length, n: N }), W / 2, bas + 96);
    x.fillStyle = '#d9ccb3'; x.font = '500 32px "Avenir Next", "Segoe UI", system-ui, sans-serif';
    var l2 = M.t('carte_l2', { m: minutes(), s: record() });
    if (med) { l2 = l2.split(' · ').pop(); l2 = l2.charAt(0).toUpperCase() + l2.slice(1); }   // le temps est écrit avec les méditations, plus bas
    x.fillText(l2, W / 2, bas + 152);
    x.fillStyle = 'rgba(255,247,232,.5)'; x.font = '500 28px "Avenir Next", "Segoe UI", system-ui, sans-serif';
    x.fillText(dateJ(1) + ' – ' + dateJ(N), W / 2, bas + 204);
    if (med) S.peinsMeds(x, med, W / 2, bas + 238);
    x.fillStyle = 'rgba(233,207,152,.75)'; x.font = '600 30px "Cormorant Garamond", Georgia, serif';
    x.fillText('meditadream.com', W / 2, H - 56);
    fin2(cvx);
  }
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
    var reste = J.filter(function (x) { return !fait(x.j); });   // 18-12 (soir) : un jour déjà coché n'a plus besoin de rappel
    (reste.length ? reste : J).forEach(function (x) {
      var d = ajoute(lit(etat.debut), x.j - 1); d.setHours(hh, mi, 0, 0);
      var f = new Date(d.getTime() + Math.max(3, x.min) * 60000), r = M.t('ics_titre', { j: x.j, t: x.t, m: x.min });
      var desc = x.c + '\n\n' + (x.f || []).map(function (e, i) { return (i + 1) + '. ' + e; }).join('\n') + '\n\n' + url + '#jour-' + x.j;
      L.push('BEGIN:VEVENT', 'UID:' + KEY + '-' + etat.debut.replace(/-/g, '') + '-' + x.j + '@' + (location.hostname || 'meditadream.com'), 'DTSTAMP:' + stamp,
        'DTSTART:' + loc(d), 'DTEND:' + loc(f), 'SUMMARY:' + esc(r), 'DESCRIPTION:' + esc(desc), 'URL:' + url + '#jour-' + x.j,
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + esc(r), 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT');
    });
    L.push('END:VCALENDAR');
    telecharge(new Blob([L.map(plie).join('\r\n') + '\r\n'], { type: 'text/calendar;charset=utf-8' }), slug(M.t('ics_nom')) + '.ics');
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

  // ───────────── démarrer, reprendre ─────────────
  function accueil() {   // aucun défi en cours : le programme et la date de départ
    root.classList.remove('dj-complet');
    if (cv) cv.getContext('2d').clearRect(0, 0, cv.width, cv.height);
    if (MODE === 'arc') { if (sv) sv.innerHTML = ''; } else introCarte();
    vue('intro'); S.passes('');
    signale('df:maj', { faits: 0, jours: 0, jour: 0, cle: KEY, id: '' }); signale('df:choix', { jours: N });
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
    var t = $('.df-scene'); t = t && !t.hidden ? t.parentNode : $('.dj-tete');   // pas la scène elle-même : sur ordinateur elle suit l'écran, la page resterait en bas
    if (t && t.scrollIntoView) t.scrollIntoView({ behavior: M.reduit ? 'auto' : 'smooth', block: 'start' });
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
  window.addEventListener('resize', function () { clearTimeout(rT); rT = setTimeout(function () { S.note.hauteur(nt); if (etat && MODE === 'arc' && !anim) peintArc(); }, 150); });
  window.addEventListener('hashchange', function () { var h = (location.hash || '').match(/^#jour-(\d+)$/); if (h && etat) jour(+h[1], true); });

  // ───────────── au chargement ─────────────
  debutDuJour(true);
  function reprend() {   // défi gardé → état ; terminé depuis la dernière visite, il rejoint les défis passés
    var x = M.lit(KEY, null); etat = charge(x);
    if (etat && JSON.stringify(etat) !== JSON.stringify(x)) S.garde(KEY, etat);
    if (etat) S.archive(etat, fiche());
  }
  function relire() {   // retour sur la page : un autre écran a pu changer le défi, ou le jour a changé
    if (ch) return;   // minuteur en route : on ne touche à rien
    debutDuJour();
    var autre = JSON.stringify(M.lit(KEY, null)) !== JSON.stringify(etat);
    if (autre) reprend();
    if (etat && (autre || vuJ !== jourAuj())) afficheDefi(0, false);
    else if (autre) accueil();
    else S.passes(etat ? etat.id : '');
    synchro();
  }
  reprend();
  if (etat) { var h = (location.hash || '').match(/^#jour-(\d+)$/); afficheDefi(h ? +h[1] : 0, false); }
  else accueil();
  S.retour(KEY, relire);
  if (M.surSeancesApp) M.surSeancesApp(synchro);
  window.addEventListener('load', synchro);   // sur Android, l'app peut donner ses séances après ce script
  synchro();
})();
