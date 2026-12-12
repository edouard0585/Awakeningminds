/* MeditaDream · défi 7, 14, 21 ou 30 jours et défi 21 jours (11-12-2026). Dépend de commun.js (window.MDO).
   Composer (durée, thème, minutes par jour, date de début) → le défi : carte du jour (le geste, pourquoi ça marche, ce que tu
   entraînes), note du jour, bilans (jours 7, 14, 21 et dernier jour), grille à cocher, compétences acquises, série en cours
   (flamme), partage, carte image (canvas), rappels d'agenda (.ics fabriqué ici), dragon de l'app.
   Réglages (MDO.D.defis) : cle (mdo_<cle>), nFixe (durée imposée, 21), modele (ordre des cartes du défi 21 jours), semaines
   (grille en trois semaines), plante (médaille graine → arbre en fleurs), habitudes, etapes, questions, plantes.
   Même choix = même défi : tirage à graine (MDO.melange) ; les défis déjà commencés gardent leurs cartes.
   L'adresse #calme-30-5 prépare ce défi-là.
   Ce navigateur seulement : mdo_<cle> = {th, n, m, debut:'2026-12-11', faits:[1,2,4], notes:{'2':'…'}} ; mdo_<cle>_choix = dernier choix.
   Mesure : MDO.mesure('debut' | 'jour' | 'fin' | 'ics' | 'carte' | 'note' | 'lien', {jours, theme, minutes}).
   12-12 : jour de grâce (une fois par semaine, un oubli ne casse pas la série : chaine) ; défi suivant à la fin
   (suiteChoix : 7 → 14, 14 → 21, 21 → 30 même thème, 30 → un autre thème ; #thème-30-min aussi sans recharger la page) ;
   carte « Défi 21 jours réussi » quand tout est fait ; liens d'outils déjà réglés (reglage).
   11-12 (soir) : dessins peints (images dans les <template> de la page, alt et titres dans sa langue) ; cases en lanternes de
   papier qui s'allument ; plante en calques (rocher fixe, plante qui grandit) ; carte à partager peinte avec ces images.
   Les lumières (braises, pollen, lanternes célestes) sont dans defis/lumieres.js : événement « df:allume » sur la racine. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.df[data-v]'); if (!root) return;
  var D = M.D.defis || {}, B = D.banque || {}, lang = M.lang || document.documentElement.lang || 'fr';
  var KEY = D.cle || 'defis', FIXE = +D.nFixe || 0, MOD = D.modele || null, ET = D.etapes || [], QS = D.questions || [];
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var BAS = { 3: 3, 5: 3, 10: 5, 15: 10 };   // première étape : un palier plus doux
  var etat = null, plan = [], sel = 1, chgT = 0, noteT = 0, noteJ = 0;
  if (M.reduit) root.classList.add('df-fixe');

  // ───────────── petits outils ─────────────
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function deux(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + deux(d.getMonth() + 1) + '-' + deux(d.getDate()); }
  function lit(s) { var p = String(s || '').split('-'); return new Date(+p[0], (+p[1] || 1) - 1, +p[2] || 1, 12); }
  function ajoute(d, j) { var x = new Date(d.getTime()); x.setDate(x.getDate() + j); return x; }
  function jourAuj() { return Math.round((lit(iso(new Date())) - lit(etat.debut)) / 864e5) + 1; }
  function graine(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function date(d, jour) { return new Intl.DateTimeFormat(lang, jour ? { weekday: 'long', day: 'numeric', month: 'long' } : { day: 'numeric', month: 'long' }).format(d); }
  function titreS(id) { var t = $('template[data-s="' + id + '"]'), b = t && t.content.querySelector('b'); return b ? b.textContent : M.t('app_t'); }
  function nom(th) { return ((B.themes || {})[th] || {}).nom || th; }
  function slug(s) { return String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''); }
  function cle() { return etat.th + '-' + etat.n + '-' + etat.m; }
  function val(n) { var x = $('input[name=' + n + ']:checked'); return x ? x.value : ''; }
  function coche(n, v) { var x = $('input[name=' + n + '][value="' + v + '"]'); if (x) x.checked = true; }
  function dire(t) { var d = $('.df-dire'); d.textContent = ''; setTimeout(function () { d.textContent = t; }, 60); }
  function fait(j) { return etat.faits.indexOf(j) >= 0; }
  function boucle() { return etat.faits.length >= etat.n || jourAuj() >= etat.n; }   // dernier jour atteint : carte et partage de fin
  function garde() { M.garde(KEY, etat); }
  function tt(k, v, d) { var s = M.t(k, v); return s === k ? (d == null ? '' : d) : s; }   // libellé facultatif
  function pop(el) { if (M.reduit || !el) return; el.classList.remove('df-pop'); void el.offsetWidth; el.classList.add('df-pop'); }
  function valide(x) {
    return x && (B.themes || {})[x.th] && (D.durees || []).indexOf(+x.n) >= 0 && (D.minutes || []).indexOf(+x.m) >= 0 && /^\d{4}-\d\d-\d\d$/.test(x.debut || '');
  }
  function propres(n, x) {   // notes gardées : jours du défi, texte court
    var out = {};
    if (x && typeof x === 'object') Object.keys(x).forEach(function (k) { var j = +k, v = x[k]; if (j >= 1 && j <= n && typeof v === 'string' && v.trim()) out[j] = v.slice(0, 140); });
    return out;
  }
  function telecharge(blob, nomFichier) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nomFichier;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
  }
  function ico(p) { var t = $('template[data-p="' + p + '"]'); return t ? t.innerHTML : ''; }
  function etapeK(p) { return ET[p] ? M.t('etape_k', { n: p + 1, nom: ET[p] }) : ''; }

  // ───────────── le défi : même choix, même défi ─────────────
  function fabrique(th, n, m) {
    var T = (B.themes || {})[th] || {}, cartes = T.cartes || [], g = graine(th + '|' + n + '|' + m);
    var phases = [[0, 1, 2], [3, 4, 5, 6], [7, 8, 9]].map(function (ix, k) { return M.melange(ix.filter(function (i) { return cartes[i]; }), g + k + 1); });
    var commun = M.melange((B.commun || []).map(function (_, i) { return i; }), g + 5);
    var outs = M.melange(((D.outilsTheme || {})[th] || []).filter(function (k) { return (D.outils || {})[k] && (B.outils || {})[k]; }), g + 7);
    var tout = ((D.seances || {})[th] || []).filter(function (s) { return $('template[data-s="' + s.id + '"]'); });
    var ses = tout.filter(function (s) { return s.min <= m + (m <= 5 ? 2 : 3); });
    if (!ses.length) ses = tout.slice().sort(function (a, b) { return a.min - b.min; }).slice(0, 2);
    ses = M.melange(ses, g + 9);
    var p0 = Math.ceil(n * 0.3), io = 0, is = 0, ic = 0, out = [], mod = MOD && MOD.length === n ? MOD : null, H = D.habitudes || [];
    function carteDe(ph) { return phases[ph].length ? cartes[phases[ph].shift()] : (B.commun || [])[commun[ic++ % Math.max(1, commun.length)]]; }
    for (var j = 0; j < n; j++) {
      // défi 21 jours : une étape par semaine, ordre fixé par le modèle ; sinon l'ordre d'origine (cartes inchangées)
      var ph = mod ? Math.min(2, Math.floor(j / 7)) : j < p0 ? 0 : j < n - p0 ? 1 : 2;
      var t = mod ? mod[j] : j === 0 ? 'intro' : j === n - 1 ? 'fin' : j % 3 === 2 && ses.length ? 'app' : j % 4 === 1 ? 'outil' : 't';
      var x = { j: j + 1, ph: ph, min: ph === 0 ? (BAS[m] || m) : m, k: 'pratique' };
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
  function stade() { var f = etat.faits.length; return f >= etat.n ? 3 : Math.floor(f * 3 / etat.n); }
  function kLib(x) {
    return x.k === 'app' ? M.t('k_app') : x.k === 'outil' ? M.t('k_outil') : x.k === 'habitude' ? tt('k_habitude', null, M.t('k_pratique')) : M.t('k_pratique');
  }

  // ───────────── affichage ─────────────
  function vue(v) {
    root.setAttribute('data-v', v);
    $('.df-compo').hidden = v !== 'compo'; $('.df-defi').hidden = v !== 'defi';
    var el = v === 'compo' ? $('.df-compo') : $('.df-defi');
    el.classList.remove('df-v'); void el.offsetWidth; el.classList.add('df-v');
  }
  function versHaut() {
    var r = root.getBoundingClientRect();
    if (r.top < 0 || r.top > window.innerHeight * 0.45) window.scrollTo({ top: Math.max(0, window.pageYOffset + r.top - 76), behavior: M.reduit ? 'auto' : 'smooth' });
  }
  function compo(depuisHash) {
    vue('compo');
    $('.df-reprendre').hidden = !(etat && depuisHash);
  }
  function medaille() {   // dessin du thème, ou plante qui grandit sur son rocher avec les jours faits (défi 21 jours)
    var m = $('.df-medaille'), st = stade(), k = D.plante ? 'p' + st : 't' + etat.th, avant = m.getAttribute('data-k');
    if (avant === k) return false;
    if (D.plante) {
      var pl = m.querySelector('.df-pl'), tp = $('template[data-pl="' + st + '"]'), roc = $('template[data-roc]');
      if (!pl) { m.innerHTML = '<span class="df-pl">' + (roc ? roc.innerHTML : '') + '</span>'; pl = m.querySelector('.df-pl'); }
      var vieux = pl.querySelector('.df-pla:not(.df-part)'), neuf = document.createElement('span');
      neuf.className = 'df-pla'; neuf.innerHTML = tp ? tp.innerHTML : ''; pl.appendChild(neuf);
      if (vieux) {
        if (avant && !M.reduit) {   // la nouvelle étape pousse depuis la fente du rocher, l'ancienne s'efface
          neuf.classList.add('df-grandit'); vieux.classList.add('df-part');
          setTimeout(function () { if (vieux.parentNode) vieux.parentNode.removeChild(vieux); neuf.classList.remove('df-grandit'); }, 1700);
        } else vieux.parentNode.removeChild(vieux);
      }
    } else { var tt0 = $('template[data-i="' + etat.th + '"]'); m.innerHTML = tt0 ? tt0.innerHTML : ''; }
    m.setAttribute('data-k', k);
    m.title = D.plante ? (D.plantes || [])[st] || '' : nom(etat.th);
    return true;
  }
  function afficheDefi(focus) {
    plan = fabrique(etat.th, etat.n, etat.m);
    var auj = jourAuj();
    sel = Math.max(1, Math.min(etat.n, auj));
    $('.df-medaille').removeAttribute('data-k'); medaille();
    $('.df-titre').textContent = M.t('titre_defi', { n: etat.n, theme: nom(etat.th) });
    $('.df-sous').textContent = M.t('sous', { m: etat.m, d1: date(lit(etat.debut)), d2: date(ajoute(lit(etat.debut), etat.n - 1)) });
    var total = plan.reduce(function (s, x) { return s + x.min; }, 0);
    $('.df-dp').textContent = M.t('dragon_p', { total: total });
    $$('.df-stades li').forEach(function (li) { li.classList.toggle('ok', total >= +li.getAttribute('data-min')); });
    noteJ = 0; vue('defi'); maj();
    if (focus) {
      versHaut();
      var h = $('.df-titre'); h.setAttribute('tabindex', '-1');
      try { h.focus({ preventScroll: true }); } catch (e) { h.focus(); }
    }
  }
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
    $('.df-prog .ot-barre i').style.width = (f / etat.n * 100).toFixed(1) + '%';
    root.style.setProperty('--df-f', (f / etat.n).toFixed(3)); root.classList.toggle('df-gagne', f >= etat.n);
    $('.df-pc').textContent = M.t('pc', { f: f, n: etat.n });
    medaille();
    jour(sel);
  }
  function etiquette(x, auj) {
    var e = fait(x.j) ? 'etat_ok' : x.j === auj ? 'etat_auj' : x.j < auj ? 'etat_passe' : 'etat_futur';
    return M.t('cell', { n: x.j, etat: M.t(e), k: kLib(x) }) + (bilans(etat.n).indexOf(x.j) >= 0 ? tt('cell_bilan') : '');
  }
  function semaines() { return D.semaines && etat.n % 7 === 0; }
  function grille() {
    var g = $('.df-grille'), auj = jourAuj(), wk = semaines(), cols = wk || etat.n !== 30 ? 7 : 10, h = '', bs = bilans(etat.n);
    plan.forEach(function (x) {
      if (wk && (x.j - 1) % 7 === 0) {   // en-tête de semaine : étape et jours faits
        var w = (x.j - 1) / 7, f = 0, p = Math.min(2, w);
        for (var i = x.j; i < x.j + 7; i++) if (fait(i)) f++;
        h += '<li class="df-wk' + (f === 7 ? ' plein' : '') + '">' + ico(p) + '<b>' + E(M.t('semaine', { n: w + 1 })) + '</b>'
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
  function puce(t) { return E(t).replace(/[^\s<>]+-[^\s<>]+/g, '<span class="df-nw">$&</span>'); }   // jamais de mot coupé au trait d'union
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
  function noteLi(n) { return '<li><b>' + E(M.t('note_jour', { n: n.j })) + '</b>' + E(n.t) + '</li>'; }
  function question(q) { return q ? '<div class="df-blq"><p class="df-blt">' + E(M.t('bilan_q')) + '</p><p>' + E(q) + '</p></div>' : ''; }
  // 12-12 : l'outil déjà réglé pour la carte du jour (adresses comprises par chaque outil)
  var SPH = { calme: '46', sommeil: '478', gratitude: '55', concentration: '4444', confiance: '55', energie: '44' };
  var SONS = { sommeil: 'pluie=60,nuit=25', calme: 'riviere=60', gratitude: 'oiseaux=45,riviere=35' };
  function reglage(o, min) {
    if (o === 'minuteur') return '#' + min;
    if (o === 'respiration') return '#coherence';
    if (o === 'sphere') return '#' + (SPH[etat.th] || '46');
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
      var d = date(ajoute(lit(etat.debut), sel - 1), true);
      bl.innerHTML = '<p class="df-blk">' + E(fin ? M.t('final_k') : M.t('bilan_k', { n: i + 1 })) + '</p>'
        + '<p class="df-blf" id="df-blh">' + E(fin ? M.t('final_futur', { d: d }) : M.t('bilan_futur', { n: i + 1, d: d })) + '</p>';
      return;
    }
    if (!fin) {
      var de = i ? bs[i - 1] + 1 : 1, l = acquis(de, sel), f = 0, N = notesDe(de, sel);
      for (var j = de; j <= sel; j++) if (fait(j)) f++;
      h = '<p class="df-blk">' + E(M.t('bilan_k', { n: i + 1 })) + '</p><h4 class="df-blh" id="df-blh">' + E(M.t('bilan_h')) + '</h4>'
        + (l.length ? chips(l) : '') + '<div class="df-bll">' + lanternes(de, sel) + '<p class="df-blf">' + E(M.t('bilan_jours', { f: f, t: sel - de + 1 })) + '</p></div>'
        + '<div class="df-bln"><p class="df-blt">' + E(M.t('bilan_notes')) + '</p>'
        + (N.length ? '<ul>' + N.map(noteLi).join('') + '</ul>' : '<p class="df-bl0">' + E(M.t('bilan_sans_note')) + '</p>') + '</div>'
        + question(QS[Math.min(i, 2)]);
    } else {
      var tous = acquis(1, etat.n), ok = tous.filter(function (c) { return c.ok; }), NN = notesDe(1, etat.n), tpl = $('.df-suite-tpl');
      var stats = [[etat.faits.length + '/' + etat.n, M.t('final_faits'), 'faits'], [record(), M.t('final_record'), 'record'], [NN.length, M.t('final_notes'), 'notes'], [ok.length, M.t('final_acq'), 'acq']];
      var bc = $('.df-act .df-carte'), bp = $('.df-act .df-partage');
      h = '<p class="df-blk">' + E(M.t('final_k')) + '</p><h4 class="df-blh" id="df-blh">' + E(M.t('final_h', { n: etat.n })) + '</h4>'
        + '<ul class="df-stats">' + stats.map(function (s) { return '<li>' + dessin(s[2]) + '<b>' + E(s[0]) + '</b><span>' + E(s[1]) + '</span></li>'; }).join('') + '</ul>'
        + '<p class="df-blt">' + E(M.t('final_toutes')) + '</p>'
        + [0, 1, 2].map(function (p) {
          var l = tous.filter(function (c) { return c.ph === p; });
          return l.length ? '<div class="df-blg"><p>' + ico(p) + E(etapeK(p)) + '</p>' + chips(l) + '</div>' : '';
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
  function compte() { var n = $('.df-nt').value.length; $('.df-nn').textContent = n + '/140'; }
  function noteSauve(rendu) {   // note du jour : gardée dans ce navigateur
    clearTimeout(noteT); noteT = 0;
    if (!etat || !noteJ) return;
    var v = $('.df-nt').value.replace(/\s+/g, ' ').trim().slice(0, 140), avant;
    etat.notes = etat.notes || {}; avant = etat.notes[noteJ] || '';
    if (v === avant) return;
    if (v) etat.notes[noteJ] = v; else delete etat.notes[noteJ];
    garde();
    if (!avant && v) M.mesure('note', { jours: etat.n, theme: etat.th, minutes: etat.m, jour: noteJ });
    if (noteJ === sel) { $('.df-ns').textContent = M.t('note_ok'); if (rendu) bilan(); }
  }
  function jour(j) {
    if (noteT) noteSauve(false);
    sel = Math.max(1, Math.min(etat.n, j));
    var x = plan[sel - 1], auj = jourAuj(), ok = fait(sel), app = x.k === 'app', k = kLib(x);
    $('.df-jk').innerHTML = E(M.t('jour_k', { n: sel, t: etat.n })) + ' <i>' + E(app ? k : M.t('min_jour', { m: x.min }) + ' · ' + k) + '</i>';
    var et = $('.df-et'); et.hidden = !ET.length; et.innerHTML = ico(x.ph) + '<span>' + E(etapeK(x.ph)) + '</span>';
    $('.df-jt').textContent = app ? M.t('app_t') : x.c[0];
    $('.df-jc').textContent = app ? M.t('app_c') : x.c[1];
    var jx = $('.df-jx'); jx.innerHTML = '';
    if (app) {
      var li = $('template[data-s="' + x.s.id + '"]').content.querySelector('li'), ul = document.createElement('ul');
      ul.className = 'ot-med'; if (li) ul.appendChild(li.cloneNode(true)); jx.appendChild(ul);
    } else if (x.k === 'outil') {
      var u = D.outils[x.o] + reglage(x.o, x.min);
      jx.innerHTML = '<p class="df-lien"><a class="ot-btn2" href="' + E(u) + '">' + E(M.t('ouvrir_outil')) + ' →</a></p>';
    }
    var p = pq(x), a = aq(x);
    $('.df-pq').hidden = !p; $('.df-pqt').textContent = p;
    $('.df-aq').hidden = !a; $('.df-aqt').textContent = a;
    $('.df-ap').hidden = !p && !a;
    var b = $('.df-fait'), futur = sel > auj;
    b.disabled = futur;
    b.setAttribute('aria-pressed', ok ? 'true' : 'false');
    b.textContent = futur ? M.t('avenir') : ok ? M.t('c_defait') : M.t('c_fait');
    $('.df-fs').textContent = date(ajoute(lit(etat.debut), sel - 1), true);
    $('.df-jour').classList.toggle('fait', ok);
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
  function bascule() {
    if (sel > jourAuj()) return;
    var i = etat.faits.indexOf(sel), p0 = stade();
    if (i < 0) {
      etat.faits.push(sel); etat.faits.sort(function (a, b) { return a - b; });
      M.mesure('jour', { jours: etat.n, theme: etat.th, minutes: etat.m, jour: sel });
      if (etat.faits.length === etat.n) M.mesure('fin', { jours: etat.n, theme: etat.th, minutes: etat.m });
    } else etat.faits.splice(i, 1);
    garde(); maj();
    if (i < 0) {
      var t = M.t('dire_fait', { n: sel, s: serie() });
      if (sel === etat.n && ET.length) t += ' ' + tt('dire_final');   // dernier jour : le bilan final s'ouvre sous la carte
      else if (bilans(etat.n).indexOf(sel) >= 0 && ET.length) t += ' ' + tt('dire_bilan');
      else if (etat.faits.length === etat.n) t += ' ' + M.t('fini', { n: etat.n });   // dernier jour manqué rattrapé
      if (D.plante && stade() > p0 && D.plantesDire) t += ' ' + D.plantesDire.replace('{nom}', (D.plantes || [])[stade()] || '');
      dire(t);
      pop($('.df-serie'));
    }
    var c = $('.df-grille button[data-j="' + sel + '"]');
    if (c && !M.reduit) c.classList.add(i < 0 ? 'df-allume' : 'df-eteint');
    if (i < 0) try { root.dispatchEvent(new CustomEvent('df:allume', { detail: { j: sel, fini: etat.faits.length === etat.n, plante: !!(D.plante && stade() > p0) } })); } catch (e) {}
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
  function carte() {   // carte à partager : 1080 × 1350, sans marque ni adresse, contenu centré verticalement
    var W = 1080, H = 1350, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var x = cv.getContext('2d'); if (!x || !cv.toBlob) return;
    var IM = '/assets/outils/defis/', wk = semaines(), st = stade();
    var U = { on: IM + 'lanterne-papier-allumee-128.webp', off: IM + 'lanterne-papier-eteinte-128.webp', etoile: IM + 'etoile-de-cristal-32.webp',
      flamme: src('template[data-g="record"]'), sujet: D.plante ? src('template[data-pl="' + st + '"]') : src('template[data-i="' + etat.th + '"]'),
      roc: D.plante ? src('template[data-roc]') : '', p0: wk ? src('template[data-p="0"]') : '', p1: wk ? src('template[data-p="1"]') : '', p2: wk ? src('template[data-p="2"]') : '' };
    var liste = Object.keys(U).map(function (k) { return U[k]; }).filter(Boolean);
    M.mesure('carte', { jours: etat.n, theme: etat.th, minutes: etat.m });
    images(liste, function (I) { peins(x, cv, W, H, wk, function (k) { return I[U[k]] || null; }); });
  }
  function peins(x, cv, W, H, wk, img) {
    var serif = '"Cormorant Garamond", Georgia, serif', sans = '"Avenir Next", "Segoe UI", system-ui, sans-serif';
    var A = accent(), clair = A.map(function (n) { return Math.round(n + (255 - n) * 0.35); });
    var cols = wk || etat.n !== 30 ? 7 : 10, rows = Math.ceil(etat.n / cols), c = 66, gap = 20, gw = cols * c + (cols - 1) * gap;
    var auj = jourAuj(), s = serie(), fini = boucle(), acq = acquis(1, etat.n, true).map(function (a) { return a.t; });
    x.font = '500 30px ' + sans;
    function range(l) {   // pastilles en lignes de 920 px au plus
      var L = [], cur = [], w = 0;
      l.forEach(function (t) { var cw = x.measureText(t).width + 56; if (cur.length && w + 14 + cw > 920) { L.push(cur); cur = []; w = 0; } w += (cur.length ? 14 : 0) + cw; cur.push(t); });
      if (cur.length) L.push(cur); return L;
    }
    var nv = Math.min(6, acq.length), L = [];
    while (acq.length) {
      var plus = acq.length - nv; L = range(plus ? acq.slice(0, nv).concat(M.t('carte_plus', { n: plus })) : acq.slice(0, nv));
      if (L.length <= 3 || nv <= 1) break; nv--;
    }
    var hG = rows * (c + gap) - gap, hA = acq.length ? 110 + 70 * L.length : 0, T = Math.max(30, Math.round((H - (470 + hG + hA + 260)) / 2));
    var gy = T + 470, gb = gy + hG, ay = gb + hA;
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
    x.fillStyle = '#fff7e8'; x.font = '600 150px ' + serif; x.fillText(M.t('carte_nom', { n: etat.n }), W / 2, T + 210); x.restore();
    x.fillStyle = 'rgb(' + clair.join(',') + ')'; x.font = 'italic 500 92px ' + serif; x.fillText(nom(etat.th), W / 2, T + 320);
    x.fillStyle = 'rgba(255,247,232,.78)'; x.font = '500 36px ' + sans; x.fillText(M.t('carte_m', { m: etat.m }) + ' · ' + M.t('carte_faits', { f: etat.faits.length, n: etat.n }), W / 2, T + 395);
    // la grille : lanternes en papier, allumées les jours faits
    var on = img('on'), off = img('off');
    for (var j = 1; j <= etat.n; j++) {
      var cx = (W - gw) / 2 + ((j - 1) % cols) * (c + gap) + c / 2, cy = gy + Math.floor((j - 1) / cols) * (c + gap) + c / 2, ok = fait(j);
      if (ok) { var hl = x.createRadialGradient(cx, cy, 4, cx, cy, c); hl.addColorStop(0, 'rgba(255,196,110,.5)'); hl.addColorStop(1, 'rgba(255,170,80,0)'); x.fillStyle = hl; x.fillRect(cx - c, cy - c, c * 2, c * 2); }
      var tu = ok ? on : off;
      if (tu) x.drawImage(tu, cx - c / 2, cy - c / 2, c, c);
      else { x.beginPath(); x.arc(cx, cy, c / 2 - 3, 0, 7); x.fillStyle = ok ? '#f7c77e' : 'rgba(255,255,255,.08)'; x.fill(); }
      if (j === auj && !ok) { x.lineWidth = 4; x.strokeStyle = '#F3D9A4'; x.shadowColor = 'rgba(243,217,164,.8)'; x.shadowBlur = 14; arrondi(x, cx - c / 2 + 1, cy - c / 2 + 1, c - 2, c - 2, 15); x.stroke(); x.shadowBlur = 0; }
      x.fillStyle = ok ? '#4a2810' : 'rgba(255,247,232,.72)'; x.font = '600 28px ' + serif; x.fillText(String(j), cx, cy + 10);
    }
    if (wk) for (var w = 0; w < rows; w++) {   // les trois étapes, à gauche de chaque semaine : la plante à chaque étape
      var ry = gy + w * (c + gap) + c / 2, rx = (W - gw) / 2 - 92, pi = img('p' + Math.min(2, w));
      if (pi) x.drawImage(pi, rx - 25, ry - 45, 50, 50);
      x.fillStyle = 'rgba(255,247,232,.78)'; x.font = '600 21px ' + sans; x.fillText(ET[Math.min(2, w)] || '', rx, ry + 28);
    }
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
    // en bas : la plante sur son rocher (défi 21 jours) ou la flamme sur son lotus, puis la série
    var sj = img('sujet'), rc = img('roc'), fl = img('flamme');
    if (D.plante && sj) {
      var ph = 132, pw = ph * sj.width / sj.height;
      var halo = x.createRadialGradient(W / 2, ay + 70, 4, W / 2, ay + 70, 120); halo.addColorStop(0, 'rgba(255,214,150,.35)'); halo.addColorStop(1, 'rgba(255,214,150,0)'); x.fillStyle = halo; x.fillRect(W / 2 - 130, ay - 60, 260, 260);
      if (rc) x.drawImage(rc, W / 2 - pw / 2, ay + 4, pw, ph);
      x.drawImage(sj, W / 2 - pw / 2, ay + 4, pw, ph);
    } else if (fl) {
      var fh = 112, fw = fh * fl.width / fl.height;
      var hf = x.createRadialGradient(W / 2, ay + 60, 4, W / 2, ay + 60, 110); hf.addColorStop(0, 'rgba(255,170,90,' + (s ? 0.45 : 0.12) + ')'); hf.addColorStop(1, 'rgba(255,150,70,0)'); x.fillStyle = hf; x.fillRect(W / 2 - 120, ay - 50, 240, 240);
      x.globalAlpha = s ? 1 : 0.4; x.drawImage(fl, W / 2 - fw / 2, ay + 14, fw, fh); x.globalAlpha = 1;
    }
    x.fillStyle = '#fff7e8'; x.font = '600 46px ' + serif; x.fillText(M.t('carte_serie', { n: s }), W / 2, ay + 180);
    x.fillStyle = 'rgba(255,247,232,.5)'; x.font = '500 30px ' + sans; x.fillText(date(lit(etat.debut)) + ' – ' + date(ajoute(lit(etat.debut), etat.n - 1)), W / 2, ay + 236);
    cv.toBlob(function (b) { if (b) { telecharge(b, slug(M.t('ics_nom', { theme: nom(etat.th), n: etat.n })) + '.jpg'); if (tt('carte_ok')) M.bulle(M.t('carte_ok')); } }, 'image/jpeg', 0.92);
  }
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
    plan.forEach(function (x) {
      var d = ajoute(lit(etat.debut), x.j - 1); d.setHours(hh, mi, 0, 0);
      var f = new Date(d.getTime() + Math.max(3, x.min) * 60000);
      var t = x.k === 'app' ? titreS(x.s.id) : x.c[0], c = x.k === 'app' ? M.t('app_c') : x.c[1], p = pq(x);
      var resume = M.t('ics_titre', { theme: nom(etat.th), j: x.j, titre: t });
      L.push('BEGIN:VEVENT', 'UID:' + (KEY === 'defis' ? '' : KEY + '-') + cle() + '-' + etat.debut.replace(/-/g, '') + '-' + x.j + '@' + (location.hostname || 'meditadream.com'), 'DTSTAMP:' + stamp,
        'DTSTART:' + loc(d), 'DTEND:' + loc(f), 'SUMMARY:' + esc(resume), 'DESCRIPTION:' + esc(c + (p && tt('ics_pq') ? '\n\n' + M.t('ics_pq', { t: p }) : '') + '\n\n' + url), 'URL:' + url,
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + esc(resume), 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT');
    });
    L.push('END:VCALENDAR');
    telecharge(new Blob([L.map(plie).join('\r\n') + '\r\n'], { type: 'text/calendar;charset=utf-8' }), slug(M.t('ics_nom', { theme: nom(etat.th), n: etat.n })) + '.ics');
    M.bulle(M.t('ics_ok'));
    M.mesure('ics', { jours: etat.n, theme: etat.th, minutes: etat.m });
  }
  function changer(b) {
    if (etat && etat.faits.length && !chgT) {   // deux touchers : on ne perd pas sa grille par mégarde
      b.textContent = M.t('changer_ok');
      chgT = setTimeout(function () { chgT = 0; b.textContent = M.t('changer'); }, 4000);
      return;
    }
    clearTimeout(chgT); chgT = 0; b.textContent = M.t('changer');
    noteSauve(false); noteJ = 0;
    coche('df-n', etat.n); coche('df-th', etat.th); coche('df-m', etat.m);
    etat = null; M.garde(KEY, null);
    try { if (window.__mdApp && window.__mdApp.annuleRappels) window.__mdApp.annuleRappels(); } catch (e) {}   // 12-12 : dans l'app, les rappels déjà programmés partent avec le défi
    $('.df-debut').value = iso(new Date());
    compo(false); versHaut();
  }

  // ───────────── événements ─────────────
  $('.df-compo').addEventListener('submit', function (ev) {
    ev.preventDefault();
    var n = FIXE || +val('df-n'), th = val('df-th'), m = +val('df-m'), d = $('.df-debut').value || iso(new Date());
    if (!/^\d{4}-\d\d-\d\d$/.test(d)) d = iso(new Date());
    var meme = etat && etat.th === th && etat.n === n && etat.m === m && etat.debut === d;
    if (etat && !meme) {   // un autre défi remplace celui-ci (lien « défi suivant ») : comme « Changer de défi »
      try { if (window.__mdApp && window.__mdApp.annuleRappels) window.__mdApp.annuleRappels(); } catch (e) {}   // 12-12 : dans l'app, les rappels déjà programmés partent avec le défi
    }
    etat = { th: th, n: n, m: m, debut: d, faits: meme ? etat.faits : [], notes: meme ? etat.notes || {} : {} };
    if (!valide(etat)) return;
    garde(); M.garde(KEY + '_choix', { th: th, n: n, m: m });
    M.mesure('debut', { jours: n, theme: th, minutes: m });
    afficheDefi(true);
    dire(M.t('dire_cree', { n: n, theme: nom(th) }));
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
    else if (b.classList.contains('df-reprendre')) { if (etat) { history.replaceState(null, '', location.pathname); afficheDefi(true); } }
  });
  $('.df-grille').addEventListener('keydown', function (ev) {   // flèches dans la grille (de jour en jour, une semaine en haut ou en bas)
    var cols = (getComputedStyle(this).gridTemplateColumns || '').split(' ').length || 7;
    var d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols }[ev.key]; if (!d || !etat) return;
    ev.preventDefault(); jour(sel + d); var c = $('.df-grille button[data-j="' + sel + '"]'); if (c) c.focus();
  });
  root.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('.df-jx a, .df-suite a');
    if (a) M.mesure('lien', { vers: a.closest('.df-suite') ? 'suite' : a.closest('.ot-med') ? 'seance' : 'outil' });
  });
  var nt = $('.df-nt');
  nt.addEventListener('input', function () {
    compte(); $('.df-ns').textContent = '';
    clearTimeout(noteT); noteT = setTimeout(function () { noteSauve(true); }, 600);
  });
  nt.addEventListener('blur', function (ev) { if (noteT) noteSauve(!(ev.relatedTarget && $('.df-bilan').contains(ev.relatedTarget))); });
  window.addEventListener('pagehide', function () { if (noteT) noteSauve(false); });

  // ───────────── au chargement ─────────────
  $('.df-debut').value = iso(new Date());
  var s = M.lit(KEY, null);
  if (valide(s)) { etat = s; etat.n = +s.n; etat.m = +s.m; etat.faits = (s.faits || []).filter(function (j) { return j >= 1 && j <= etat.n; }); etat.notes = propres(etat.n, s.notes); }
  var rx = new RegExp('^#([a-z]+)-(' + (D.durees || []).join('|') + ')-(' + (D.minutes || []).join('|') + ')$'), h = (location.hash || '').match(rx);
  if (h && (B.themes || {})[h[1]]) { coche('df-th', h[1]); coche('df-n', h[2]); coche('df-m', h[3]); compo(true); }
  else if (etat) afficheDefi(false);
  else { var ch = M.lit(KEY + '_choix', null); if (ch) { coche('df-th', ch.th); coche('df-n', ch.n); coche('df-m', ch.m); } compo(false); }
  window.addEventListener('hashchange', function () {   // 12-12 : lien « défi suivant » vers cette même page
    var x = (location.hash || '').match(rx);
    if (x && (B.themes || {})[x[1]]) { coche('df-th', x[1]); coche('df-n', x[2]); coche('df-m', x[3]); compo(true); versHaut(); }
  });
})();
