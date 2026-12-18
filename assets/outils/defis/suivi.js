/* MeditaDream · suivi commun des défis (18-12-2026) : défis 30 et 21 jours (defis.js), défis 7 et 14 jours (defi7.js).
   Dépend de commun.js (window.MDO). Se charge avant le moteur du défi. Rien n'est envoyé : tout reste dans ce navigateur,
   ou sur le téléphone dans l'app. Format écrit pour l'app : travail/contrat-pont-v2/FORMAT-DEFIS.md.
   Défi en cours : {…, faits, notes, id, auto, decoches, seances, choix}
     id        le même dans l'archive ; auto : jours cochés tout seuls ; decoches : jours décochés à la main, jamais recochés ;
     seances   méditations terminées dans l'app un jour du défi, {id, t, c, min, d, j}, de la plus ancienne à la plus récente ;
               18-12 (soir) : deb (son début) en plus quand elle a passé minuit et compte pour la veille (jourDe).
     choix     18-12 (soir) : {jour: id} la méditation choisie par la personne pour un jour ; absent s'il n'y en a pas.
   Défis passés, communs aux quatre pages : mdo_defis_archive = {v: 1, liste: […]}, le plus récent d'abord, 30 au plus.
   Taille : 90 000 caractères au plus par valeur (l'app en refuse plus de 100 000). Les séances les plus anciennes partent
   d'abord, jamais une note ni un jour fait.
   Hors de l'app, ou dans une app sans pont v2, MDO.seancesApp() est vide : rien ne se coche seul.

   MDO_DEFIS.prepare(etat, cle, n)          complète et nettoie un état gardé
   MDO_DEFIS.garde(cle, etat)               garde le défi (taille tenue)
   MDO_DEFIS.coche(etat, j, oui)            case cochée ou décochée à la main
   MDO_DEFIS.synchro(etat, n)               séances de l'app → etat.seances, et [jours cochés tout seuls]
   MDO_DEFIS.phrase([jours])                « Jour 3 coché : ta méditation compte. »
   MDO_DEFIS.seances(etat, de, a)           toutes les séances des jours de → a (tout le défi sans de) ; 18-12 (soir) : titres dans la
                                            langue de l'app, aussi pour un défi passé, sinon ceux gardés ; une séance sans titre
                                            (monde, séance créée puis effacée) compte aussi, sous un nom commun
   MDO_DEFIS.etape(etat, j, n)              le nom de l'étape que ce jour apporte à la plante (defis/scenes.js) : toujours celui de
                                            l'image, même quand un jour a été sauté
   MDO_DEFIS.total(liste)                   « 3 méditations · 35 min »
   MDO_DEFIS.minutes(etat, prevu, a)        minutes passées (jusqu'au jour a) : celles des méditations faites dans l'app, et prevu(j) pour un
                                            jour fait sans elles
   MDO_DEFIS.jour(etat, j)                  méditations faites ce jour-là (.sv-jour), caché s'il n'y en a pas
   MDO_DEFIS.histoire(etat, n)              « L'historique de ton défi » (.sv-hist) : un jour par ligne, le plus récent d'abord
   MDO_DEFIS.choisit(etat, jour, apres)     « Choisir une autre méditation » : etat() et jour() donnent le défi et le jour affichés ; apres()
                                            quand un choix est fait ou retiré. Catalogue : MDO.D.defisMeds
   MDO_DEFIS.choisie(etat, j) / .titre(id)  la méditation choisie pour ce jour, ou '' ; son titre
   MDO_DEFIS.choisieH(etat, j) / .choisirH()   son bloc, avec « Retirer ce choix » ; le bouton qui ouvre le catalogue
   MDO_DEFIS.carte(id)                      <li> d'une séance, dessinée dans la page ou non ; .plusTheme(th) et .plusJour(cle, j) : celles que
                                            l'app seule connaît (MDO.autresApp : dragon, mondes) et qui vont avec un thème, ou avec un jour
   MDO_DEFIS.ouverte(id) / .mentions(bloc)  séance pas verrouillée ; « Écoutée le 3 décembre » sous les séances citées
   MDO_DEFIS.archive(etat, fiche, raison)   garde le défi dans les défis passés s'il est fini, terminé ou quitté (raison)
   MDO_DEFIS.passes(id)                     « Tes défis passés » (.sv-passes), sans le défi affiché (id), avec « Refaire ce défi » ; chacun
                                            montre sa plante au jour de ses jours faits : lotus, bambou, arbre, jardin
   MDO_DEFIS.note                           {MAX, propre(texte), compte(champ, compteur), hauteur(champ)}
   MDO_DEFIS.retour(cle, fn)                fn() au retour sur la page, ou quand un autre écran a changé ce défi
   MDO_DEFIS.entete(oui)                    un défi s'affiche → l'en-tête de la page se replie ; on le quitte → il revient
                                            (_tools/outils_ui/defis_entete.py). La carte reste à sa place à l'écran
   MDO_DEFIS.carteMeds(x, etat, dispo, plus) / .peinsMeds(x, m, cx, y)   toutes les méditations sur la carte à télécharger
   MDO_DEFIS.decor                          dessin de la carte du défi (lotus, bambou, arbre, jardin), null tant que personne ne le pose :
        MDO_DEFIS.decor = function (o, rendre) { … rendre(image ou canvas, ou null) ; }
        o = {cle, faits, jours, theme, largeur, hauteur} : la place réservée, en pixels de la carte (4:5 ; posé par
        defis/scenes.js : la plante du jour, encadrée d'un filet doré). Sans réponse au bout de 5 s, la carte se fait sans elle. */
(function () {
  'use strict';
  var M = window.MDO; if (!M || window.MDO_DEFIS) return;
  var NOTE = 2000, POIDS = 90000, SEANCES = 300, DEFIS = 30, ARCH = 'defis_archive';
  var lang = M.lang || document.documentElement.lang || 'fr', P = (M.D || {}).defisPasses || {}, affiche = '';

  // ───────────── petits outils ─────────────
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function mots(t) { return E(t).replace(/[^\s<>]+-[^\s<>]+/g, '<i class="sv-nc">$&</i>'); }   // jamais de mot coupé au trait d'union
  function deux(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + deux(d.getMonth() + 1) + '-' + deux(d.getDate()); }
  function jourOk(s) { return /^\d{4}-\d\d-\d\d$/.test(s || ''); }
  function lit(s) { var p = String(s).split('-'); return new Date(+p[0], +p[1] - 1, +p[2], 12); }   // à midi : jamais décalé par l'heure d'été
  function ajoute(s, j) { var d = lit(s); d.setDate(d.getDate() + j); return iso(d); }
  function ecart(a, b) { return Math.round((lit(b) - lit(a)) / 864e5); }
  function nb(n) { try { return new Intl.NumberFormat(lang).format(n); } catch (e) { return String(n); } }
  function date(d) { var s = new Intl.DateTimeFormat(lang, { day: 'numeric', month: 'long' }).format(d); return lang === 'fr' ? s.replace(/^1 /, '1er ') : s; }
  function heure(d) { return new Intl.DateTimeFormat(lang, { hour: 'numeric', minute: '2-digit' }).format(d); }
  function plage(a, b) {
    var f = new Intl.DateTimeFormat(lang, { day: 'numeric', month: 'long', year: 'numeric' });
    var t = f.format(lit(a));
    if (a !== b) try { t = f.formatRange(lit(a), lit(b)); } catch (e) { t += ' – ' + f.format(lit(b)); }
    if (lang === 'fr') t = t.replace(/(^|\D)1(?=[\s–])/g, function (m, a) { return a + '1er'; });
    return t.replace(/(\d|\bde|1er) (?=[^\d\s–])/g, '$1\u00a0').replace(/([a-z]) (?=\d{1,2}(?!\d))/g, '$1\u00a0');   // le jour reste avec son mois
  }
  function duree(mn) {
    var h = Math.floor(mn / 60), m = mn % 60;
    if (!h) return m + '\u00a0min';
    return h + '\u00a0h' + (!m ? '' : lang === 'fr' ? '\u00a0' + deux(m) : '\u00a0' + m + '\u00a0min');
  }
  function tn(k, n) { return M.t(k + (n === 1 ? '_1' : '_n'), { n: nb(n) }); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function jours(l, n) {   // numéros de jours : 1 à n, triés, sans doublon
    return (Array.isArray(l) ? l : []).map(Number).filter(function (j, i, t) { return j >= 1 && j <= n && j % 1 === 0 && t.indexOf(j) === i; })
      .sort(function (a, b) { return a - b; });
  }
  function ote(l, j) { var i = l.indexOf(j); if (i >= 0) l.splice(i, 1); }
  function pose(l, j) { if (l.indexOf(j) < 0) { l.push(j); l.sort(function (a, b) { return a - b; }); } }

  // ───────────── le défi en cours ─────────────
  function prepare(e, cle, n) {
    if (typeof e.id !== 'string' || !e.id) e.id = cle + '-' + e.debut.replace(/-/g, '') + '-' + Date.now().toString(36);
    e.faits = jours(e.faits, n);
    e.auto = jours(e.auto, n).filter(function (j) { return e.faits.indexOf(j) >= 0; });
    e.decoches = jours(e.decoches, n).filter(function (j) { return e.faits.indexOf(j) < 0; });
    e.seances = (Array.isArray(e.seances) ? e.seances : []).filter(function (s) { return s && s.d && s.j >= 1 && s.j <= n; });
    var c = e.choix, k = {}; delete e.choix;
    if (c && typeof c === 'object') Object.keys(c).forEach(function (j) { if (+j >= 1 && +j <= n && typeof c[j] === 'string' && c[j]) k[+j] = c[j]; });
    if (Object.keys(k).length) e.choix = k;
    return e;
  }
  function allege(x, max) {   // les séances les plus anciennes partent d'abord ; jamais une note ni un jour fait
    var t = JSON.stringify(x).length;
    while (t > max && x.seances && x.seances.length) t -= JSON.stringify(x.seances.shift()).length + 1;
    return x;
  }
  // 18-12 (nuit) : mémoire refusée ou pleine (navigation privée, téléphone plein) : le défi ne vit que dans la page ouverte. perdu(cle) le
  // dit au moteur, qui ne croit plus, au retour sur la page, que le défi a été effacé ailleurs.
  var perdus = {};
  function garde(cle, e) { var ok = M.garde(cle, allege(e, POIDS)); perdus[cle] = ok === false; return ok; }
  function perdu(cle) { return !!perdus[cle]; }
  function coche(e, j, oui) {
    ote(e.faits, j); ote(e.auto, j); ote(e.decoches, j);
    pose(oui ? e.faits : e.decoches, j);
  }
  function app() { try { return M.seancesApp ? M.seancesApp() : []; } catch (e) { return []; } }   // séances terminées dans l'app
  // 18-12 (soir) : le jour d'une méditation est celui où elle finit. Finie avant 4 h du matin, c'est celui où elle a commencé (deb, donné
  // par l'app), au plus la veille : lancée à 23 h 50 et finie à 0 h 10, elle coche le jour d'hier. Même règle dans l'app
  // (src/lib/defisSite.ts, jourDeSeance). Sans deb (app plus ancienne) : le jour de la fin, comme avant.
  function jourDe(s) {
    var j = M.jourLocal ? M.jourLocal(s.d) : '', f = new Date(s.d), d = new Date(s.deb || s.d), v;
    if (!jourOk(j) || f.getHours() >= 4 || !(d < f)) return j;
    v = ajoute(j, -1);
    return iso(d) > v ? iso(d) : v;
  }
  function ouverte(id) { return !M.seanceOuverte || M.seanceOuverte(id) !== false; }   // faux seulement si l'app dit qu'elle est verrouillée
  function dejaComptees(e) {   // séances d'un essai précédent du même défi (relancé, changé, refait) : elles ne cochent pas deux fois
    var v = {}, cle = e.id.split('-')[0];   // même règle dans l'app : src/lib/defisSite.ts, suiviDuDefi
    lis().forEach(function (x) { if (x.cle === cle && x.id !== e.id) (x.seances || []).forEach(function (s) { if (s) v[s.id + '|' + s.d] = 1; }); });
    return v;
  }
  function synchro(e, n) {
    var liste = app(), vus = {}, faits = {}, auj = iso(new Date()), out = [], avant = liste.length ? dejaComptees(e) : {};
    e.seances.forEach(function (s) { vus[s.id + '|' + s.d] = s; });
    liste.forEach(function (s) {
      if (!s || !s.d) return;
      var v = vus[s.id + '|' + s.d];
      if (v) { if (s.t) { v.t = String(s.t); v.c = String(s.c || ''); } faits[v.j] = 1; return; }   // le titre suit la langue de l'app
      if (avant[s.id + '|' + s.d]) return;
      var jl = jourDe(s); if (!jourOk(jl) || jl > auj) return;
      var j = ecart(e.debut, jl) + 1; if (j < 1 || j > n) return;
      vus[s.id + '|' + s.d] = v = { id: String(s.id || ''), t: String(s.t || ''), c: String(s.c || ''), min: Math.max(1, Math.round(+s.min) || 1), d: s.d, j: j };
      if (jl !== M.jourLocal(s.d)) v.deb = s.deb;   // elle a passé minuit : les listes montrent son début
      e.seances.push(v); faits[j] = 1;
    });
    e.seances.sort(function (a, b) { return new Date(a.d) - new Date(b.d); });
    if (e.seances.length > SEANCES) e.seances = e.seances.slice(-SEANCES);
    allege(e, POIDS);
    Object.keys(faits).map(Number).sort(function (a, b) { return a - b; }).forEach(function (j) {
      if (e.faits.indexOf(j) >= 0 || e.decoches.indexOf(j) >= 0) return;
      pose(e.faits, j); pose(e.auto, j); out.push(j);
    });
    return out;
  }
  function phrase(l) { return l.length === 1 ? M.t('sv_coche_1', { n: l[0] }) : M.t('sv_coche_n', { n: l.length }); }

  // ───────────── méditations faites ─────────────
  var TITRES = null;   // 18-12 (soir) : {id: titre} des séances que l'app donne, dans sa langue du moment
  function titres() {
    if (!TITRES) { TITRES = {}; app().forEach(function (s) { if (s && s.id && s.t && !TITRES[s.id]) TITRES[s.id] = String(s.t); }); }
    return TITRES;
  }
  function seances(e, de, a) {   // le défi n'est pas modifié ; une séance que l'app ne donne plus garde son titre
    var T = titres();
    return (e.seances || []).filter(function (s) { return !de || s.j >= de && s.j <= (a || de); })
      .map(function (s) { var t = T[s.id] || s.t || titre(s.id) || M.t('sv_sans'); return t && t !== s.t ? Object.assign({}, s, { t: t }) : s; });
  }
  function total(l) { return tn('sv_med', l.length) + ' · ' + duree(l.reduce(function (n, s) { return n + s.min; }, 0)); }
  function minutes(e, prevu, a) {   // le temps passé jusqu'au jour a : les méditations de l'app ; un jour fait sans elles compte sa pratique, prevu(j) minutes
    var par = {}, t = 0;
    (e.seances || []).forEach(function (s) { if (!a || s.j <= a) { par[s.j] = 1; t += s.min; } });
    return e.faits.reduce(function (n, j) { return n + (par[j] || a && j > a ? 0 : prevu(j)); }, t);
  }
  function lignes(l, quand) {
    return l.map(function (s) { return '<li><b>' + mots(s.t) + '</b><span>' + E(quand(new Date(s.deb || s.d)) + ' · ' + duree(s.min)) + '</span></li>'; }).join('');
  }
  function jour(e, j) {
    var b = $$('.sv-jour')[0], l = e ? seances(e, j) : []; if (!b) return;
    b.hidden = !l.length;
    b.innerHTML = l.length ? '<p class="sv-t">' + E(M.t(l.length === 1 ? 'sv_jour_1' : 'sv_jour_n')) + '</p><ul class="sv-l">' + lignes(l, heure) + '</ul>' : '';
  }
  // Le pas de la plante que ce jour apporte : son rang parmi les jours faits, sinon le prochain. Sans jour sauté, c'est le jour lui-même.
  function etape(e, j, n) {
    n = n || e.n; var sc = window.MDO_SCENES, f = jours(e.faits, n), i = f.indexOf(j), a = Math.max(1, Math.min(n, ecart(e.debut, iso(new Date())) + 1));
    if (!sc || !sc.etape) return '';
    return sc.etape(i >= 0 ? i + 1 : Math.min(n, f.length + (j <= a ? 1 : (f.indexOf(a) >= 0 ? 0 : 1) + j - a)), n);
  }
  function histoire(e, n) {   // un jour par ligne, du plus récent au premier : son étape, sa date, fait ou non, ses méditations, sa note
    var b = $$('.sv-hist')[0]; if (!b) return;
    b.hidden = !e; if (!e) return;
    n = n || e.n; var a = ecart(e.debut, iso(new Date())) + 1, l = seances(e), N = e.notes || {}, h = '';
    for (var j = Math.max(1, Math.min(n, a)); j >= 1; j--) {
      var ok = e.faits.indexOf(j) >= 0, d = lit(ajoute(e.debut, j - 1)), nom = etape(e, j, n);
      h += '<li class="' + (ok ? 'ok' : '') + (j === a ? ' auj' : '') + '"><b>' + E(M.t('sv_jour_k', { n: j })) + (nom ? ' · ' + mots(nom) : '') + '</b><span>' + E((j === a ? M.t('sv_h_auj') : date(d)) + ' · ' + M.t(ok ? 'sv_h_fait' : 'sv_h_pas')) + '</span>'
        + l.filter(function (s) { return s.j === j; }).map(function (s) { return '<span class="sv-hm">' + mots(s.t) + ' · <span class="sv-nb">' + E(heure(new Date(s.deb || s.d)) + ' · ' + duree(s.min)) + '</span></span>'; }).join('')
        + (N[j] ? '<span class="sv-nt">' + E(N[j]) + '</span>' : '') + '</li>';
    }
    b.querySelector('summary em').textContent = l.length ? total(l) : e.faits.length + '/' + n;
    b.querySelector('.sv-l').innerHTML = h;
  }

  // ───────────── une autre méditation, prise dans tout le catalogue ─────────────
  var CAT = (M.D || {}).defisMeds || [], qui = null;   // qui : {etat, jour, apres}, posé par le moteur du défi
  function minutesDe(id, m) { return M.minutesDe ? M.minutesDe(id, m) : m; }   // celles de l'app, quand elle les donne
  function autres() { return M.autresApp ? M.autresApp() : []; }   // celles de l'app seule : dragon, mondes, « Mes méditations »
  function tout() {   // le catalogue entier : celui du site, puis celui de l'app, rangé par catégorie
    var vu = {}, l = CAT.map(function (g) { return { c: g.c, n: g.n, l: g.l.map(function (m) { vu[m[0]] = 1; return [m[0], m[1], minutesDe(m[0], m[2])]; }) }; });
    autres().forEach(function (a) {
      var neuves = a.l.filter(function (x) { return !vu[x.id]; }).map(function (x) { return [x.id, x.t, Math.max(1, Math.round(+x.min) || 1)]; }), g = l.filter(function (y) { return y.c === a.c; })[0];
      if (!neuves.length) return;
      if (g) g.l = g.l.concat(neuves); else { g = { c: a.c, n: a.n, l: neuves }; if (a.r >= 0) l.splice(a.r, 0, g); else l.push(g); }
      g.l = g.l.slice().sort(function (p, q) { return p[2] - q[2]; });
    });
    return l;
  }
  function fiche(id) {
    var f = null;
    CAT.forEach(function (c) { if (!f) c.l.forEach(function (m) { if (m[0] === id) f = { t: m[1], min: minutesDe(id, m[2]), c: c.n, h: c.h + '#' + id }; }); });
    if (!f) autres().forEach(function (g) { g.l.forEach(function (x) { if (x.id === id) f = { t: x.t, min: Math.max(1, Math.round(+x.min) || 1), c: g.n, h: x.h }; }); });
    return f;
  }
  function carte(id) {   // <li> d'une séance : celle déjà dessinée dans la page, sinon une carte simple (médaillon « lecture »)
    var t = document.querySelector('template[data-s="' + id + '"]'), li = t ? t.content.querySelector('li') : document.querySelector('.dj-med[data-s="' + id + '"] li'), f = fiche(id);
    return li ? li.outerHTML : f ? '<li><a href="' + E(f.h) + '">' + (M.dessinApp ? M.dessinApp(id).outerHTML : '<span></span>') + '<span><b>' + E(f.t) + '</b><em>' + E(duree(f.min) + ' · ' + f.c) + '</em></span></a></li>' : '';
  }
  function plus(ok) { var r = []; autres().forEach(function (g) { g.l.forEach(function (x) { if (ok(x)) r.push({ id: x.id, min: Math.max(1, Math.round(+x.min) || 1) }); }); }); return r; }
  function plusTheme(th) { return plus(function (x) { return Array.isArray(x.th) && x.th.indexOf(th) >= 0; }); }   // celles qui vont avec un thème (21 et 30 jours)
  function plusJour(cle, j) { return plus(function (x) { var l = (x.j || {})[cle]; return Array.isArray(l) && l.indexOf(j) >= 0; }).map(function (x) { return x.id; }); }   // avec la pratique d'un jour (7 et 14)
  function titre(id) { var f = fiche(id); return f ? f.t : ''; }
  function choisie(e, j) { var id = (e.choix || {})[j]; return id && fiche(id) && ouverte(id) ? id : ''; }
  function choisieH(e, j) {
    var id = choisie(e, j); if (!id) return '';
    return '<div class="sv-ch"><p class="df-mt">' + E(M.t('sv_choisie')) + '</p><ul class="ot-med">' + carte(id)
      + '</ul><button type="button" class="sv-lien" data-sv="retire">' + E(M.t('sv_retirer')) + '</button></div>';
  }
  function choisirH() { return CAT.length && $$('.sv-choix').length ? '<button type="button" class="ot-btn2 sv-autre" data-sv="autre">' + E(M.t('sv_autre')) + '</button>' : ''; }
  function plat(t) { return String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’']/g, ' ').toLowerCase(); }
  function cherche(b) {   // la liste, selon le mot, la catégorie et la durée
    var q = plat(b.querySelector('input').value).split(/\s+/).filter(Boolean), s = b.querySelectorAll('select'), c = s[0].value, d = +s[1].value, oui = choisie(qui.etat(), qui.jour()), h = '';
    tout().forEach(function (g) {
      if (c && g.c !== c) return;
      var l = g.l.filter(function (m) {
        var t = plat(m[1] + ' ' + g.n), mn = m[2];
        return ouverte(m[0]) && (!d || (d === 1 ? mn <= 5 : d === 2 ? mn > 5 && mn <= 10 : d === 3 ? mn > 10 && mn <= 15 : mn > 15)) && q.every(function (w) { return t.indexOf(w) >= 0; });
      });
      if (l.length) h += '<h3>' + E(g.n) + '</h3>' + l.map(function (m) { return '<button type="button" data-id="' + E(m[0]) + '"' + (m[0] === oui ? ' class="oui" aria-pressed="true"' : '') + '><span>' + mots(m[1]) + '</span><em>' + E(duree(m[2])) + '</em></button>'; }).join('');
    });
    b.querySelector('.sv-cr').innerHTML = h || '<p>' + E(M.t('sv_aucune')) + '</p>'; b.querySelector('.sv-cl').scrollTop = 0;
  }
  function ferme(b) { if (b.close) b.close(); else b.removeAttribute('open'); }
  function ouvre() {
    var b = $$('.sv-choix')[0]; if (!b || !qui || !qui.etat()) return;
    if (!b.firstChild) {
      var L = M.t('sv_durees').split('|');
      b.innerHTML = '<div class="sv-ct"><h2>' + E(M.t('sv_autre_t')) + '</h2></div><div class="sv-cl"><p class="sv-cp">' + E(M.t(M.app ? 'sv_autre_p' : 'sv_autre_ps')) + '</p><div class="sv-cf"><input type="search" placeholder="' + E(M.t('sv_cherche')) + '" aria-label="' + E(M.t('sv_cherche')) + '" autocomplete="off">'
        + '<select aria-label="' + E(M.t('sv_cats')) + '"><option value="">' + E(M.t('sv_cats')) + '</option>' + tout().map(function (g) { return '<option value="' + E(g.c) + '">' + E(g.n) + '</option>'; }).join('') + '</select>'
        + '<select aria-label="' + E(L[0]) + '">' + L.map(function (t, i) { return '<option value="' + (i || '') + '">' + E(t) + '</option>'; }).join('') + '</select></div><div class="sv-cr"></div></div><button type="button" class="sv-cx" aria-label="' + E(M.t('sv_fermer')) + '">×</button>';
      b.addEventListener('input', function () { cherche(b); });
      b.addEventListener('click', function (ev) {
        var t = ev.target, o = t.closest && t.closest('button'), id = o && o.getAttribute('data-id'), e = qui.etat();
        if (t === b || o && o.classList.contains('sv-cx')) { ferme(b); return; }   // à côté de la fenêtre, ou la croix
        if (!id || !e) return;
        (e.choix = e.choix || {})[qui.jour()] = id; ferme(b); qui.apres(); M.mesure('choix', { seance: id });
        var z = $$('.sv-ch')[0]; if (z && z.scrollIntoView) z.scrollIntoView({ block: 'nearest', behavior: M.reduit ? 'auto' : 'smooth' });
      });
    }
    cherche(b);
    if (b.showModal) b.showModal(); else b.setAttribute('open', '');
    b.querySelector('.sv-cx').focus();   // pas le champ : le clavier du téléphone cacherait la liste
  }
  function choisit(etat, jour, apres) { qui = { etat: etat, jour: jour, apres: apres }; }
  function page(h) { return String(h).split(/[?#]/)[0].split('/').pop().replace(/\.html$/, ''); }
  document.addEventListener('click', function (ev) {   // « Refaire ce défi », déjà sur sa page : la page revient au départ, sans se recharger
    var a = ev.target.closest && ev.target.closest('a.sv-re'), h = a && a.getAttribute('href'); if (!h || h.indexOf('#') >= 0 || page(h) !== page(location.pathname)) return;
    ev.preventDefault(); ev.stopPropagation(); document.dispatchEvent(new CustomEvent('df:refais'));
  }, true);
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('[data-sv]'), e = qui && qui.etat(); if (!b || !e) return;
    if (b.getAttribute('data-sv') === 'autre') ouvre();
    else if (e.choix) { delete e.choix[qui.jour()]; if (!Object.keys(e.choix).length) delete e.choix; qui.apres(); }
  });

  function mentions(r) {   // « Écoutée le 3 décembre » sous chaque séance de l'app citée dans r
    var vues = {};
    app().forEach(function (s) { if (s && s.id && s.d && !vues[s.id]) vues[s.id] = jourDe(s); });   // le jour de la plus récente
    $$('.ot-med a', r).forEach(function (a) {
      var h = (a.getAttribute('href') || '').split('#')[1], d = vues[h] || vues['world_' + h], z = a.querySelector('.sv-ec');   // la séance d'un monde : world_<monde>
      if (!d) { if (z) z.parentNode.removeChild(z); return; }
      if (!z) { z = document.createElement('span'); z.className = 'sv-ec'; a.lastElementChild.appendChild(z); }
      z.textContent = d === iso(new Date()) ? M.t('sv_ec_auj') : M.t('sv_ec', { d: date(lit(d)) });
    });
    $$('.ot-med b', r).forEach(function (b) { if (!b.children.length && b.textContent.indexOf('-') > 0) b.innerHTML = mots(b.textContent); });
  }

  // ───────────── carte à télécharger : toutes les méditations du défi ─────────────
  var SERIF = 'px "Cormorant Garamond", Georgia, serif';
  function coupe(x, t, w) {   // un titre trop long passe à la ligne entre deux mots, au tiret s'il ne faut pas une ligne de plus
    t = t.replace(/ (?=[:;!?»—–×])/g, '\u00a0');
    function lignes(t, v) {
      var L = [], cur = '';
      t.split(' ').forEach(function (m) { if (cur && x.measureText(cur + ' ' + m).width > v) { L.push(cur); cur = m; } else cur += (cur ? ' ' : '') + m; });
      return L.concat(cur);
    }
    function bloc(t) {   // lignes de longueurs proches, sans mot seul en bas
      var out = lignes(t, w), b, v;
      for (v = w * 0.95; out.length > 1 && v > w * 0.5 && (b = lignes(t, v)).length === out.length; v *= 0.95) out = b;
      return out;
    }
    var out = bloc(t), i = t.indexOf('— '), b = i > 0 && out.length > 1 ? bloc(t.slice(0, i + 1)).concat(bloc(t.slice(i + 2))) : null;
    return b && b.length <= out.length ? b : out;
  }
  // Titres entiers, tous de la même taille, dans l'ordre du défi, « × 3 » pour une méditation faite 3 fois → {t, cols, px, reste, h}.
  // Sans « plus » : en une colonne dans « dispo » px, ou null si tout n'y tient pas. Avec « plus » : une colonne, sinon deux, dans
  // dispo + plus px (la carte grandit) ; au-delà, les plus écoutées, puis « et n autres ». null sans méditation.
  function carteMeds(x, e, dispo, plus) {
    var l = seances(e), par = {}, T = [], vus = {}, m = null, k; if (!l.length) return null;   // vus : titres déjà mesurés, par taille
    l.forEach(function (s) { var c = s.id || s.t, o = par[c]; if (!o) T.push(o = par[c] = { n: 0, i: T.length }); o.t = s.t; o.n++; });
    T.sort(function (a, b) { return b.n - a.n || a.i - b.i; });
    function essai(nb, px, w, h, k) {   // k titres en nb colonnes, ou null
      var hl = px * 1.12, hb = px * 1.46, reste = T.length - k, place = h - 60 - (reste ? hb : 0), tot = 0, haut = 0, col, B;
      x.font = '600 ' + px + SERIF;
      B = T.slice(0, k).sort(function (a, b) { return a.i - b.i; }).map(function (o) {
        var q = px + '|' + o.i, t = vus[q] || (vus[q] = coupe(x, o.n > 1 ? o.t + '\u00a0×\u00a0' + o.n : o.t, w)), hh = hb + hl * (t.length - 1); tot += hh; haut = Math.max(haut, hh); return { l: t, h: hh };
      });
      for (haut = Math.max(haut, tot / nb); haut <= place + 1; haut += 4) {   // colonnes les plus égales possible
        col = [[]]; var y = 0, ok = true;
        B.forEach(function (b) { if (y + b.h > haut + 1) { col.push([]); y = 0; } col[col.length - 1].push({ l: b.l, y: y }); y += b.h; ok = ok && col.length <= nb; });
        if (ok) return { t: total(l), cols: col, px: px, reste: reste, h: 60 + haut + (reste ? hb : 0) };
      }
      return null;
    }
    x.save();
    m = essai(1, 35, 940, dispo, T.length);
    if (!m && plus) for (m = essai(2, 31, 480, dispo, T.length), k = T.length; !m && k > 0; k--) m = essai(2, 31, 480, dispo + plus, k);
    x.restore();
    return m;
  }
  function peinsMeds(x, m, cx, y) {
    x.save(); x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    x.fillStyle = '#F3D9A4'; x.font = '600 33px "Avenir Next", "Segoe UI", system-ui, sans-serif'; x.fillText(m.t, cx, y + 38);
    x.fillStyle = 'rgba(255,247,232,.92)'; x.font = '600 ' + m.px + SERIF;
    m.cols.forEach(function (c, i) {
      var mx = m.cols.length > 1 ? cx + (i ? 250 : -250) : cx;
      c.forEach(function (b) { b.l.forEach(function (t, j) { x.fillText(t, mx, y + 60 + b.y + m.px + m.px * 1.12 * j); }); });
    });
    if (m.reste) x.fillText(tn('sv_plus', m.reste), cx, y + m.h - m.px * 0.46);
    x.restore();
  }

  // ───────────── défis passés ─────────────
  function lis() {
    var a = M.lit(ARCH, null);
    return (a && Array.isArray(a.liste) ? a.liste : []).filter(function (x) { return x && x.id && x.cle && x.jours > 0 && jourOk(x.debut) && jourOk(x.arret) && Array.isArray(x.faits); });
  }
  function ecris(l) {
    l = l.slice(0, DEFIS);
    while (l.length > 1 && JSON.stringify({ v: 1, liste: l }).length > POIDS) l.pop();   // les plus anciens partent d'abord
    M.garde(ARCH, { v: 1, liste: l });
  }
  function retire(id) { var l = lis(), r = l.filter(function (x) { return x.id !== id; }); if (r.length < l.length) ecris(r); }
  function efface(id) {   // 18-12 (nuit) : effacé pour de bon, aussi là où sa page le garde encore (sinon il revenait en la rouvrant)
    var x = lis().filter(function (y) { return y.id === id; })[0], e = x && M.lit(x.cle, null);
    if (e && e.id === id) M.garde(x.cle, null);
    retire(id);
  }
  function archive(e, f, raison) {   // f : {cle, jours, theme, minutes, minutesJours, titre}
    var auj = iso(new Date()), fin = ajoute(e.debut, f.jours - 1), bout = e.faits.length >= f.jours ? 'fini' : auj > fin ? 'termine' : '', r = bout || raison;
    var vide = !e.faits.length && !e.seances.length && !Object.keys(e.notes || {}).length;
    if (!r || vide) { retire(e.id); return; }   // encore en cours (une case décochée le dernier jour), ou rien à garder
    var x = { id: e.id, cle: f.cle, titre: f.titre, lang: lang, theme: f.theme || null, jours: f.jours, minutes: f.minutes || null };
    if (f.minutesJours) x.minutesJours = f.minutesJours;
    x.debut = e.debut; x.fin = fin; x.arret = bout ? fin : auj; x.raison = r;
    x.faits = e.faits.slice(); x.auto = e.auto.slice(); x.notes = e.notes || {}; x.seances = e.seances.slice(); x.maj = '';
    allege(x, POIDS - 100);
    var l = lis(), a = l.filter(function (y) { return y.id === x.id; })[0];
    if (a) { var m = a.maj; a.maj = ''; if (JSON.stringify(a) === JSON.stringify(x)) return; a.maj = m; l.splice(l.indexOf(a), 1); }
    x.maj = new Date().toISOString();
    l.unshift(x);
    l.sort(function (p, q) { return p.arret < q.arret ? 1 : p.arret > q.arret ? -1 : p.maj < q.maj ? 1 : p.maj > q.maj ? -1 : 0; });
    ecris(l);
  }
  function vignette(x) {   // la plante du défi, au jour atteint ; décorative : le nom et les jours faits sont écrits à côté
    var d = (P.vignettes || {})[x.jours], k; if (!d) return '';   // d : [jours de la plante, planche : un jour par image, six par rangée]
    k = Math.round(Math.min(1, x.faits.length / x.jours) * d[0]);
    return '<i class="sv-pi"><img src="' + E(d[1]) + '" style="width:600%;height:' + Math.ceil((d[0] + 1) / 6) * 100 + '%;left:' + -100 * (k % 6) + '%;top:' + -100 * Math.floor(k / 6) + '%" alt="" loading="lazy" decoding="async"></i>';
  }
  function refais(x) {   // le même défi, sur sa page : réglé d'avance pour 21 et 30 jours (thème et minutes) ; sur la page même : df:refais
    var u = (P.pages || {})[x.jours]; if (!u) return '';
    if (x.theme && (x.jours === 21 || x.jours === 30)) u += '#' + x.theme + '-' + x.jours + '-' + (x.minutes || 5);
    return '<a class="ot-btn2 sv-re" href="' + E(u) + '">' + E(M.t('sv_refaire')) + '</a>';
  }
  function passe(x, ouvert) {
    var nom = String((P.noms || {})[x.cle] || x.titre || '').replace('{n}', x.jours).replace('{theme}', (P.themes || {})[x.theme] || x.theme || '');
    var f = x.faits.length, l = seances(x), N = x.notes || {}, h = '', pts = '';
    for (var j = 1; j <= x.jours; j++) pts += '<i' + (x.faits.indexOf(j) >= 0 ? ' class="ok"' : '') + '>' + j + '</i>';
    var notes = Object.keys(N).filter(function (k) { return +k >= 1 && typeof N[k] === 'string' && N[k]; }).sort(function (a, b) { return a - b; });
    if (l.length) h += '<p class="sv-t">' + E(M.t('sv_meds')) + '</p><p class="sv-tot">' + E(total(l)) + '</p><ul class="sv-l">' + lignes(l, date) + '</ul>';
    if (notes.length) h += '<p class="sv-t">' + E(M.t('sv_notes')) + '</p><ul class="sv-n">' + notes.map(function (k) { return '<li><b>' + E(M.t('sv_jour_k', { n: k })) + '</b><span>' + E(N[k]) + '</span></li>'; }).join('') + '</ul>';
    return '<details class="sv-p" data-id="' + E(x.id) + '"' + (ouvert ? ' open' : '') + '><summary>' + vignette(x) + '<span><b>' + E(nom) + '</b><small>' + E(plage(x.debut, x.arret < x.debut ? x.debut : x.arret)) + '</small></span><em>' + f + '/' + x.jours + '</em></summary>'
      + '<div class="sv-pd"><p class="sv-pr">' + E(M.t('sv_r_' + x.raison)) + (x.minutes ? ' · ' + E(M.t('sv_min', { m: x.minutes })) : '') + '</p>'
      + '<p class="sv-pts" role="img" aria-label="' + E(M.t('sv_faits', { f: f, n: x.jours })) + '">' + pts + '</p>' + h
      + refais(x) + '<button type="button" class="sv-x">' + E(M.t('sv_effacer')) + '</button></div></details>';
  }
  function passes(id) {
    var b = $$('.sv-passes')[0]; if (!b) return;
    affiche = id || '';
    var l = lis().filter(function (x) { return x.id !== affiche; }), ouverts = $$('.sv-p[open]', b).map(function (d) { return d.getAttribute('data-id'); });
    b.hidden = false; b.querySelector('.sv-p0').hidden = !!l.length;
    b.querySelector('summary em').textContent = l.length || '';
    b.querySelector('.sv-pl').innerHTML = l.map(function (x) { return passe(x, ouverts.indexOf(x.id) >= 0); }).join('');
  }
  if (M.surSeancesApp) M.surSeancesApp(function () {   // sur Android, l'app peut donner ses séances (et leurs titres) après la page
    var avant = JSON.stringify(TITRES || {}); TITRES = null;
    if (JSON.stringify(titres()) !== avant) passes(affiche);
  });
  document.addEventListener('click', function (ev) {   // effacer un défi passé : deux touchers
    var b = ev.target.closest && ev.target.closest('.sv-x'); if (!b) return;
    if (!b.getAttribute('data-ok')) {
      b.setAttribute('data-ok', '1'); b.textContent = M.t('sv_effacer_ok');
      setTimeout(function () { b.removeAttribute('data-ok'); b.textContent = M.t('sv_effacer'); }, 4000);
      return;
    }
    efface(b.closest('.sv-p').getAttribute('data-id')); passes(affiche);
    window.dispatchEvent(new Event('mdo-reprise'));   // la page relit son défi : il a pu être effacé avec
  });

  // ───────────── note du jour ─────────────
  var note = {
    MAX: NOTE,
    propre: function (v) {   // retours à la ligne gardés, espaces en trop enlevés
      var s = String(v == null ? '' : v).replace(/\r\n?/g, '\n').replace(/[ \t\u00a0]+\n/g, '\n').replace(/\n{3,}/g, '\n\n').trim().slice(0, NOTE);
      return /[\ud800-\udbff]$/.test(s) ? s.slice(0, -1) : s;   // jamais un emoji coupé en deux
    },
    compte: function (t, c) { c.textContent = nb(t.value.length) + ' / ' + nb(NOTE); },
    hauteur: function (t) {   // le champ grandit avec le texte, sans faire sauter la page
      if (!t.offsetParent) return;
      var y = window.pageYOffset;
      t.style.height = 'auto';
      t.style.height = (t.scrollHeight + t.offsetHeight - t.clientHeight) + 'px';
      if (window.pageYOffset !== y) window.scrollTo(0, y);
    }
  };

  // ───────────── retour sur la page ─────────────
  function retour(cle, fn) {
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') fn(); });
    window.addEventListener('pageshow', function (ev) { if (ev.persisted) fn(); });
    window.addEventListener('mdo-reprise', fn);
    window.addEventListener('storage', function (ev) { if (!ev.key || ev.key === 'mdo_' + cle || ev.key === 'mdo_' + ARCH) fn(); });
  }

  // ───────────── en-tête de la page ─────────────
  function entete(oui) {
    var c = document.querySelector('.ot-card'), y = c ? c.getBoundingClientRect().top : 0;
    if (!window.mdEntete || !window.mdEntete(oui) || !c || !window.pageYOffset) return;
    window.scrollBy(0, c.getBoundingClientRect().top - y);
  }

  window.MDO_DEFIS = {
    prepare: prepare, garde: garde, perdu: perdu, coche: coche, synchro: synchro, phrase: phrase, seances: seances, total: total, minutes: minutes, duree: duree,
    jour: jour, histoire: histoire, etape: etape, choisit: choisit, choisie: choisie, choisieH: choisieH, choisirH: choisirH, titre: titre, carte: carte, plusTheme: plusTheme, plusJour: plusJour, archive: archive, passes: passes, note: note, retour: retour, entete: entete,
    ouverte: ouverte, mentions: mentions, carteMeds: carteMeds, peinsMeds: peinsMeds, decor: null
  };
})();
