/* MeditaDream · défi 7, 14 ou 30 jours (11-12-2026). Dépend de commun.js (window.MDO).
   Composer (durée, thème, minutes par jour, date de début) → le défi : carte du jour, grille à cocher, série en cours (flamme),
   partage, carte image (canvas), rappels d'agenda (.ics fabriqué ici), dragon de l'app.
   Même choix = même défi : tirage à graine (MDO.melange). L'adresse #calme-30-5 prépare ce défi-là.
   Ce navigateur seulement : mdo_defis = {th, n, m, debut:'2026-12-11', faits:[1,2,4]} ; mdo_defis_choix = dernier choix.
   Mesure : MDO.mesure('debut' | 'jour' | 'fin' | 'ics' | 'carte', {jours, theme, minutes}). */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var root = document.querySelector('.df[data-v]'); if (!root) return;
  var D = M.D.defis || {}, B = D.banque || {}, lang = M.lang || document.documentElement.lang || 'fr';
  var $ = function (s, r) { return (r || root).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var BAS = { 3: 3, 5: 3, 10: 5, 15: 10 };   // première phase : un palier plus doux
  var etat = null, plan = [], sel = 1, chgT = 0;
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
  function garde() { M.garde('defis', etat); }
  function valide(x) {
    return x && (B.themes || {})[x.th] && (D.durees || []).indexOf(+x.n) >= 0 && (D.minutes || []).indexOf(+x.m) >= 0 && /^\d{4}-\d\d-\d\d$/.test(x.debut || '');
  }
  function telecharge(blob, nomFichier) {
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nomFichier;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
  }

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
    var p0 = Math.ceil(n * 0.3), io = 0, is = 0, ic = 0, out = [];
    for (var j = 0; j < n; j++) {
      var ph = j < p0 ? 0 : j < n - p0 ? 1 : 2, x = { j: j + 1, min: ph === 0 ? (BAS[m] || m) : m, k: 'pratique' };
      if (j === 0) x.c = T.intro;
      else if (j === n - 1) x.c = T.fin;
      else if (j % 3 === 2 && ses.length) { x.k = 'app'; x.s = ses[is++ % ses.length]; x.min = x.s.min; }
      else if (j % 4 === 1 && outs.length) { x.k = 'outil'; x.o = outs[io++ % outs.length]; x.c = B.outils[x.o]; }
      else x.c = phases[ph].length ? cartes[phases[ph].shift()] : (B.commun || [])[commun[ic++ % Math.max(1, commun.length)]];
      if (!x.c && x.k !== 'app') x.c = ['', ''];
      out.push(x);
    }
    return out;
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
  function afficheDefi(focus) {
    plan = fabrique(etat.th, etat.n, etat.m);
    var auj = jourAuj();
    sel = Math.max(1, Math.min(etat.n, auj));
    var tp = $('template[data-i="' + etat.th + '"]');
    $('.df-medaille').innerHTML = tp ? tp.innerHTML : '';
    $('.df-titre').textContent = M.t('titre_defi', { n: etat.n, theme: nom(etat.th) });
    $('.df-sous').textContent = M.t('sous', { m: etat.m, d1: date(lit(etat.debut)), d2: date(ajoute(lit(etat.debut), etat.n - 1)) });
    var total = plan.reduce(function (s, x) { return s + x.min; }, 0);
    $('.df-dp').textContent = M.t('dragon_p', { total: total });
    $$('.df-stades li').forEach(function (li) { li.classList.toggle('ok', total >= +li.getAttribute('data-min')); });
    vue('defi'); maj();
    if (focus) {
      versHaut();
      var h = $('.df-titre'); h.setAttribute('tabindex', '-1');
      try { h.focus({ preventScroll: true }); } catch (e) { h.focus(); }
    }
  }
  function serie() {
    var a = Math.min(jourAuj(), etat.n), s = 0, j = fait(a) ? a : a - 1;
    while (j >= 1 && fait(j)) { s++; j--; }
    return s;
  }
  function maj() {   // en-tête, progression, carte du jour, grille
    var auj = jourAuj(), f = etat.faits.length, s = serie();
    $('.df-k').textContent = auj < 1 ? M.t('commence', { d: date(lit(etat.debut)) }) : auj > etat.n ? M.t('termine') : M.t('jour_x', { n: auj, t: etat.n });
    $('.df-sn').textContent = s;
    $('.df-sl').textContent = s === 0 ? M.t('serie_0') : s === 1 ? M.t('serie_1') : M.t('serie_n', { n: s });
    $('.df-serie').classList.toggle('zero', s === 0);
    $('.df-prog .ot-barre i').style.width = (f / etat.n * 100).toFixed(1) + '%';
    $('.df-pc').textContent = M.t('pc', { f: f, n: etat.n });
    jour(sel);
  }
  function etiquette(x, auj) {
    var e = fait(x.j) ? 'etat_ok' : x.j === auj ? 'etat_auj' : x.j < auj ? 'etat_passe' : 'etat_futur';
    var k = x.k === 'app' ? M.t('k_app') : x.k === 'outil' ? M.t('k_outil') : M.t('k_pratique');
    return M.t('cell', { n: x.j, etat: M.t(e), k: k });
  }
  function grille() {
    var g = $('.df-grille'), auj = jourAuj(), cols = etat.n === 30 ? 10 : 7, h = '';
    plan.forEach(function (x) {
      var cls = (fait(x.j) ? 'ok' : x.j === auj ? 'auj' : x.j < auj ? 'passe' : 'futur') + (x.k === 'app' ? ' k-a' : x.k === 'outil' ? ' k-o' : '') + (x.j === sel ? ' sel' : '');
      h += '<li><button type="button" class="' + cls + '" data-j="' + x.j + '" aria-label="' + E(etiquette(x, auj)) + '"' + (x.j === sel ? ' aria-current="true"' : '') + '>' + x.j + '</button></li>';
    });
    g.innerHTML = h;
    g.style.setProperty('--c', cols); g.style.setProperty('--cm', etat.n === 30 ? 6 : 7);
  }
  function jour(j) {
    sel = Math.max(1, Math.min(etat.n, j));
    var x = plan[sel - 1], auj = jourAuj(), ok = fait(sel), app = x.k === 'app';
    var k = app ? M.t('k_app') : x.k === 'outil' ? M.t('k_outil') : M.t('k_pratique');
    $('.df-jk').innerHTML = E(M.t('jour_k', { n: sel, t: etat.n })) + ' <i>' + E(app ? k : M.t('min_jour', { m: x.min }) + ' · ' + k) + '</i>';
    $('.df-jt').textContent = app ? M.t('app_t') : x.c[0];
    $('.df-jc').textContent = app ? M.t('app_c') : x.c[1];
    var jx = $('.df-jx'); jx.innerHTML = '';
    if (app) {
      var li = $('template[data-s="' + x.s.id + '"]').content.querySelector('li'), ul = document.createElement('ul');
      ul.className = 'ot-med'; if (li) ul.appendChild(li.cloneNode(true)); jx.appendChild(ul);
    } else if (x.k === 'outil') {
      var u = D.outils[x.o] + (x.o === 'minuteur' ? '#' + x.min : '#outil');
      jx.innerHTML = '<p class="df-lien"><a class="ot-btn2" href="' + E(u) + '">' + E(M.t('ouvrir_outil')) + ' →</a></p>';
    }
    var b = $('.df-fait'), futur = sel > auj;
    b.disabled = futur;
    b.setAttribute('aria-pressed', ok ? 'true' : 'false');
    b.textContent = futur ? M.t('avenir') : ok ? M.t('c_defait') : M.t('c_fait');
    $('.df-fs').textContent = date(ajoute(lit(etat.debut), sel - 1), true);
    $('.df-jour').classList.toggle('fait', ok);
    $('.df-prec').disabled = sel <= 1; $('.df-suiv').disabled = sel >= etat.n;
    var fini = $('.df-fini'); fini.hidden = etat.faits.length < etat.n;
    if (!fini.hidden) fini.textContent = M.t('fini', { n: etat.n });
    grille();
  }
  function bascule() {
    if (sel > jourAuj()) return;
    var i = etat.faits.indexOf(sel);
    if (i < 0) {
      etat.faits.push(sel); etat.faits.sort(function (a, b) { return a - b; });
      M.mesure('jour', { jours: etat.n, theme: etat.th, minutes: etat.m, jour: sel });
      if (etat.faits.length === etat.n) M.mesure('fin', { jours: etat.n, theme: etat.th, minutes: etat.m });
    } else etat.faits.splice(i, 1);
    garde(); maj();
    if (i < 0) {
      dire(M.t('dire_fait', { n: sel, s: serie() }));
      if (!M.reduit) { var fl = $('.df-serie'); fl.classList.remove('df-pop'); void fl.offsetWidth; fl.classList.add('df-pop'); }
    }
  }

  // ───────────── partager : texte, carte image, rappels d'agenda ─────────────
  function adresse() { return location.origin + location.pathname + '#' + cle(); }
  function partage() { M.partage({ titre: document.title, texte: M.t('partage_txt', { n: etat.n, theme: nom(etat.th), m: etat.m }), url: adresse() }); }
  function carte() {   // carte à partager : 1080 × 1350, sans marque ni adresse, contenu centré verticalement
    var W = 1080, H = 1350, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    var x = cv.getContext('2d'); if (!x || !cv.toBlob) return;
    var serif = '"Cormorant Garamond", Georgia, serif', sans = '"Avenir Next", "Segoe UI", system-ui, sans-serif';
    var cols = etat.n === 30 ? 10 : 7, rows = Math.ceil(etat.n / cols), c = 66, gap = 20, gw = cols * c + (cols - 1) * gap;
    var T = Math.round((H - (685 + rows * (c + gap))) / 2), gy = T + 470, gb = gy + rows * (c + gap) - gap, auj = jourAuj(), s = serie();
    var g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#1d1935'); g.addColorStop(1, '#0b0a17'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    var r = x.createRadialGradient(W / 2, T + 220, 10, W / 2, T + 220, 760); r.addColorStop(0, 'rgba(230,120,80,.40)'); r.addColorStop(1, 'rgba(230,120,80,0)'); x.fillStyle = r; x.fillRect(0, 0, W, H);
    var pts = M.melange(Array.apply(null, Array(80)).map(function (_, i) { return i; }), graine(cle()));
    pts.forEach(function (p, i) { x.fillStyle = 'rgba(255,240,215,' + (0.12 + (p % 7) / 16) + ')'; x.beginPath(); x.arc((p * 157 + i * 61) % W, (p * 89 + i * 37) % (T + 430), 1 + p % 3 * 0.7, 0, 7); x.fill(); });
    x.textAlign = 'center'; x.textBaseline = 'alphabetic';
    if ('letterSpacing' in x) x.letterSpacing = '8px';
    x.fillStyle = '#F3D9A4'; x.font = '600 30px ' + sans; x.fillText(M.t('carte_k').toUpperCase(), W / 2, T + 50);
    if ('letterSpacing' in x) x.letterSpacing = '0px';
    x.fillStyle = '#fff7e8'; x.font = '600 150px ' + serif; x.fillText(M.t('carte_nom', { n: etat.n }), W / 2, T + 210);
    x.fillStyle = '#F4B38A'; x.font = 'italic 500 92px ' + serif; x.fillText(nom(etat.th), W / 2, T + 320);
    x.fillStyle = 'rgba(255,247,232,.78)'; x.font = '500 36px ' + sans; x.fillText(M.t('carte_m', { m: etat.m }) + ' · ' + M.t('carte_faits', { f: etat.faits.length, n: etat.n }), W / 2, T + 395);
    for (var j = 1; j <= etat.n; j++) {
      var cx = (W - gw) / 2 + ((j - 1) % cols) * (c + gap) + c / 2, cy = gy + Math.floor((j - 1) / cols) * (c + gap) + c / 2;
      x.beginPath(); x.arc(cx, cy, c / 2 - 3, 0, 7);
      if (fait(j)) { var gg = x.createLinearGradient(cx - c / 2, cy - c / 2, cx + c / 2, cy + c / 2); gg.addColorStop(0, '#fff1d0'); gg.addColorStop(1, '#E6784F'); x.fillStyle = gg; x.fill(); }
      else { x.lineWidth = j === auj ? 4 : 2; x.strokeStyle = j === auj ? '#F3D9A4' : 'rgba(255,255,255,.22)'; x.stroke(); }
      x.fillStyle = fait(j) ? '#1d1a33' : 'rgba(255,247,232,.6)'; x.font = '600 28px ' + serif; x.fillText(String(j), cx, cy + 10);
    }
    if (window.Path2D) {
      x.save(); x.translate(W / 2 - 24, gb + 60); x.scale(1.5, 1.5);
      var fg = x.createLinearGradient(0, 40, 0, 0); fg.addColorStop(0, '#E26A3A'); fg.addColorStop(0.55, '#F2A65A'); fg.addColorStop(1, '#FCE3A8');
      x.globalAlpha = s ? 1 : 0.35; x.fillStyle = fg;
      x.fill(new Path2D('M16 2c1 7 10 11 10 22a10 10 0 0 1-20 0c0-5 3-8 5-10 0 4 2 6 4 6 3 0 4-3 3-7-1-4-3-6-2-11z')); x.restore(); x.globalAlpha = 1;
    }
    x.fillStyle = '#fff7e8'; x.font = '600 46px ' + serif; x.fillText(M.t('carte_serie', { n: s }), W / 2, gb + 175);
    x.fillStyle = 'rgba(255,247,232,.5)'; x.font = '500 30px ' + sans; x.fillText(date(lit(etat.debut)) + ' – ' + date(ajoute(lit(etat.debut), etat.n - 1)), W / 2, gb + 235);
    cv.toBlob(function (b) { if (b) telecharge(b, slug(M.t('ics_nom', { theme: nom(etat.th), n: etat.n })) + '.jpg'); }, 'image/jpeg', 0.92);
    M.mesure('carte', { jours: etat.n, theme: etat.th, minutes: etat.m });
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
      var t = x.k === 'app' ? titreS(x.s.id) : x.c[0], c = x.k === 'app' ? M.t('app_c') : x.c[1];
      var resume = M.t('ics_titre', { theme: nom(etat.th), j: x.j, titre: t });
      L.push('BEGIN:VEVENT', 'UID:' + cle() + '-' + etat.debut.replace(/-/g, '') + '-' + x.j + '@' + (location.hostname || 'meditadream.com'), 'DTSTAMP:' + stamp,
        'DTSTART:' + loc(d), 'DTEND:' + loc(f), 'SUMMARY:' + esc(resume), 'DESCRIPTION:' + esc(c + '\n\n' + url), 'URL:' + url,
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
    coche('df-n', etat.n); coche('df-th', etat.th); coche('df-m', etat.m);
    etat = null; M.garde('defis', null);
    $('.df-debut').value = iso(new Date());
    compo(false); versHaut();
  }

  // ───────────── événements ─────────────
  $('.df-compo').addEventListener('submit', function (ev) {
    ev.preventDefault();
    var n = +val('df-n'), th = val('df-th'), m = +val('df-m'), d = $('.df-debut').value || iso(new Date());
    if (!/^\d{4}-\d\d-\d\d$/.test(d)) d = iso(new Date());
    var avant = etat && etat.th === th && etat.n === n && etat.m === m && etat.debut === d ? etat.faits : [];
    etat = { th: th, n: n, m: m, debut: d, faits: avant };
    if (!valide(etat)) return;
    garde(); M.garde('defis_choix', { th: th, n: n, m: m });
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
  $('.df-grille').addEventListener('keydown', function (ev) {   // flèches dans la grille
    var cols = (getComputedStyle(this).gridTemplateColumns || '').split(' ').length || 7;
    var d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols }[ev.key]; if (!d || !etat) return;
    ev.preventDefault(); jour(sel + d); var c = $('.df-grille button[data-j="' + sel + '"]'); if (c) c.focus();
  });
  root.addEventListener('click', function (ev) { var a = ev.target.closest && ev.target.closest('.df-jx a'); if (a) M.mesure('lien', { vers: a.closest('.ot-med') ? 'seance' : 'outil' }); });

  // ───────────── au chargement ─────────────
  $('.df-debut').value = iso(new Date());
  var s = M.lit('defis', null); if (valide(s)) { etat = s; etat.n = +s.n; etat.m = +s.m; etat.faits = (s.faits || []).filter(function (j) { return j >= 1 && j <= etat.n; }); }
  var h = (location.hash || '').match(/^#([a-z]+)-(7|14|30)-(3|5|10|15)$/);
  if (h && (B.themes || {})[h[1]]) { coche('df-th', h[1]); coche('df-n', h[2]); coche('df-m', h[3]); compo(true); }
  else if (etat) afficheDefi(false);
  else { var ch = M.lit('defis_choix', null); if (ch) { coche('df-th', ch.th); coche('df-n', ch.n); coche('df-m', ch.m); } compo(false); }
})();
