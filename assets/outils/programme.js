/* MeditaDream · programme de méditation sur 7 jours (11-12-2026). Dépend de commun.js (window.MDO).
   Les séances candidates sont écrites dans la page (template[data-pg-t], format de c.seances, avec durée, niveau et moment
   conseillé) ; ce fichier en choisit sept, une par jour : jamais deux fois la même, chacune proche d'un temps visé qui
   monte de 60 % à 100 % du temps choisi, dans l'ordre de l'intention (de la plus douce à la plus profonde), sans séance
   avancée pour qui débute, rien pour s'endormir le matin. Le même choix donne toujours le même plan : l'adresse #pg=…
   le refait à l'identique. « Fait » remplit une lune (MDO.garde, clé « programme »). Le fichier d'agenda (.ics) est
   construit ici, dans le navigateur : sept rendez-vous, un rappel doux à l'heure choisie. Rien n'est envoyé ailleurs. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = (M.D || {}).pg || {};
  var pg = document.querySelector('.pg'); if (!pg || !D.pools) return;
  var form = pg.querySelector('[data-pg-form]'), vue = pg.querySelector('[data-pg-plan]'), tpl = pg.querySelector('template[data-pg-t]');
  if (!form || !vue || !tpl) return;
  var LANG = (document.documentElement.getAttribute('lang') || 'fr').slice(0, 2);
  var F = [0.6, 0.7, 0.8, 0.85, 0.95, 1, 1];   // temps visé chaque jour, en part du temps choisi
  var S = {};
  [].forEach.call((tpl.content || tpl).querySelectorAll('li[data-id]'), function (li) {
    S[li.getAttribute('data-id')] = { min: +li.getAttribute('data-min') || 10, niv: +li.getAttribute('data-niv') || 0, g: li.getAttribute('data-g') || '', li: li };
  });
  var cur = null, touche = { mo: false, h: false };

  function t(k, x) { return M.t(k, x); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  function jour(s, k) { var p = s.split('-'); return new Date(+p[0], +p[1] - 1, +p[2] + (k || 0)); }
  function fmt(o) {
    try { var f = new Intl.DateTimeFormat(LANG, o); return function (d) { return f.format(d); }; }
    catch (e) { return function (d) { return d.toLocaleDateString(); }; }
  }
  function heure(h) {   // « 19:00 » à la façon de la langue (7:00 PM en anglais)
    var p = h.split(':');
    return fmt({ hour: 'numeric', minute: '2-digit' })(new Date(2026, 0, 1, +p[0], +p[1]));
  }
  function base() {
    var c = document.querySelector('link[rel="canonical"]');
    return (c && c.href ? c.href : location.origin + location.pathname).split('#')[0];
  }
  function abs(h) { try { return new URL(h, base()).href; } catch (e) { return h; } }
  function vers(el) {   // amène el sous l'en-tête fixe du site
    var top = el.getBoundingClientRect().top + window.pageYOffset - 84;
    window.scrollTo({ top: Math.max(0, top), behavior: M.reduit ? 'auto' : 'smooth' });
  }

  // ----- le choix -----
  function code(v) { return [v.o, v.m, v.n, v.mo, v.h.replace(':', '')].join('-'); }
  function lis(s) {
    var m = /^([a-z]+)-(\d+)-([0-2])-([a-z]+)-([0-2]\d)([0-5]\d)$/.exec(s || '');
    if (!m || D.objectifs.indexOf(m[1]) < 0 || D.minutes.indexOf(+m[2]) < 0 || !(D.heures || {})[m[4]] || +m[5] > 23) return null;
    return { o: m[1], m: +m[2], n: +m[3], mo: m[4], h: m[5] + ':' + m[6] };
  }
  function choisir(v) {
    var pool = (D.pools[v.o] || []).filter(function (id) { return S[id]; });
    var tous = pool.concat((D.secours || []).filter(function (id) { return S[id] && pool.indexOf(id) < 0; }));
    var pris = {}, out = [];
    for (var d = 0; d < 7; d++) {
      var cible = Math.max(3, v.m * F[d]), best = null, bc = Infinity;
      var cands = d === 0 && v.n === 0 ? (D.debut || []).filter(function (id) { return S[id]; }) : tous;
      if (!cands.length) cands = tous;
      cands.forEach(function (id) {
        if (pris[id]) return;
        var s = S[id], dm = s.min - cible, u = -dm / cible;
        var c = dm > 0 ? dm / cible * 1.6 : u * 0.9 + Math.max(0, u - 0.5) * 1.5;   // bien plus court : de moins en moins bon
        if (s.min > v.m * 1.25 + 1) c += 5;                                   // bien plus long que le temps choisi
        if (v.n === 0) c += s.niv === 2 ? 4 : s.niv === 1 ? (d < 3 ? 0.4 : 0.15) : 0;
        else if (v.n === 1) c += s.niv === 2 ? 1.2 : 0;
        else c += s.niv === 0 ? (d < 3 ? 0.2 : 0.4) : 0;
        var p = pool.indexOf(id);
        c += p >= 0 ? 0.7 * Math.abs(p / Math.max(1, pool.length - 1) - d / 6) : 1.2;   // l'ordre de l'intention
        if ((v.mo === 'matin' || v.mo === 'midi') && s.g.indexOf('n') >= 0) c += 6;
        if (v.mo === 'coucher' && s.g.indexOf('e') >= 0) c += v.o === 'energie' ? 0.6 : 1.5;
        if (v.mo === 'coucher' && s.g.indexOf('n') >= 0) c -= 0.3;
        if (c < bc - 1e-9) { bc = c; best = id; }
      });
      if (!best) break;
      pris[best] = 1; out.push(best);
    }
    return out;
  }
  function micro(o, d) { var x = (D.ovr || {})[o] || {}; return x[d] || x[String(d)] || (D.arc || [])[d]; }

  // ----- le formulaire -----
  function groupe(n) { return form.querySelectorAll('input[name^="pg-' + n + '-"]'); }
  function val(n) { var r = null; [].forEach.call(groupe(n), function (i) { if (i.checked) r = i.value; }); return r; }
  function coche(n, v) { [].forEach.call(groupe(n), function (i) { i.checked = String(i.value) === String(v); }); marque(); }
  function marque() { [].forEach.call(form.querySelectorAll('label'), function (l) { var i = l.querySelector('input[type=radio]'); if (i) l.classList.toggle('on', i.checked); }); }
  var hIn = form.querySelector('input[type=time]');
  function valeurs() {
    var h = hIn && /^\d{2}:\d{2}/.test(hIn.value) ? hIn.value.slice(0, 5) : (D.heures || {})[val('mo')] || '19:00';
    return { o: val('o'), m: +val('m') || 10, n: +(val('n') || 0), mo: val('mo') || 'soir', h: h, dem: val('d') === '1' };
  }
  function remplis(v) {
    coche('o', v.o); coche('m', v.m); coche('n', v.n); coche('mo', v.mo);
    if (hIn) hIn.value = v.h;
    touche = { mo: true, h: true };
  }
  form.addEventListener('change', function (e) {
    var i = e.target;
    if (i === hIn) { touche.h = true; return; }
    if (!i || i.type !== 'radio') return;
    var n = (i.name || '').split('-')[1];
    if (n === 'o') {
      var m = form.querySelector('[data-pg-msg]'); if (m) m.hidden = true;
      if (i.value === 'sommeil' && !touche.mo) { coche('mo', 'coucher'); if (!touche.h && hIn) hIn.value = D.heures.coucher; }
    }
    if (n === 'mo') { touche.mo = true; if (!touche.h && hIn) hIn.value = (D.heures || {})[i.value] || hIn.value; }
    marque();
  });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var v = valeurs();
    if (!v.o) {
      var m = form.querySelector('[data-pg-msg]'); if (m) m.hidden = false;
      var f = form.querySelector('[data-pg-obj]'); if (f) vers(f);
      var i0 = groupe('o')[0]; if (i0) i0.focus({ preventScroll: true });
      return;
    }
    var d0 = new Date(); if (v.dem) d0.setDate(d0.getDate() + 1);
    cree(v, iso(d0), []);
    sauve();
    try { history.replaceState(null, '', '#pg=' + cur.code); } catch (err) { /* adresse inchangée */ }
    montre('plan', true);
    M.mesure('creer', { objectif: v.o, minutes: v.m });
  });

  // ----- le plan -----
  function cree(v, debut, fait) {
    cur = { o: v.o, m: v.m, n: v.n, mo: v.mo, h: v.h, debut: debut, code: code(v), ids: choisir(v), fait: [] };
    for (var d = 0; d < 7; d++) cur.fait.push(fait && fait[d] ? 1 : 0);
    dessine();
  }
  function dessine() {
    var p = cur, ol = vue.querySelector('[data-pg-jours]'), lunes = vue.querySelectorAll('[data-pg-lunes] .pg-ln');
    var nom = (D.noms || {})[p.o] || '', court = fmt({ weekday: 'short', day: 'numeric', month: 'short' });
    vue.querySelector('[data-pg-titre]').textContent = t('pg_plan_t', { obj: nom, min: p.m });
    vue.querySelector('[data-pg-sous]').textContent = t('pg_plan_s', { moment: (D.moments || {})[p.mo] || '', heure: heure(p.h),
      date: fmt({ weekday: 'long', day: 'numeric', month: 'long' })(jour(p.debut, 0)) });
    var auj = iso(new Date()), h = '';
    p.ids.forEach(function (id, d) {
      var s = S[id], dj = jour(p.debut, d), k = micro(p.o, d), mi = (D.micro || {})[k] || {};
      var plus = Math.floor((p.m - s.min) / 5) * 5, today = iso(dj) === auj;
      var ln = lunes[d] ? lunes[d].querySelector('svg').outerHTML : '';
      h += '<li class="pg-j' + (today ? ' auj' : '') + '" data-j="' + d + '"><div class="pg-j-n">' + ln + '</div><div class="pg-j-c">'
        + '<div class="pg-j-tete"><p class="pg-j-d"><b>' + esc(t('pg_jour', { n: d + 1 })) + '</b><span>' + esc(court(dj)) + '</span>'
        + (today ? '<em class="pg-auj">' + esc(t('pg_auj')) + '</em>' : '') + '</p>'
        + '<button type="button" class="pg-fait" aria-pressed="false" data-pg-fait="' + d + '">'
        + '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.6l4.4 4.4L19 7.4"/></svg><span></span></button></div>'
        + '<p class="pg-j-e">' + esc((D.etapes || [])[d] || '') + '</p><ul class="ot-med pg-med"></ul>'
        + (plus >= 5 ? '<p class="pg-plus">' + esc(t(p.mo === 'coucher' ? 'pg_plus_nuit' : 'pg_plus', { n: plus })) + '</p>' : '')
        + (mi.t ? '<p class="pg-micro"><span class="pg-micro-k"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.2 7.3 7.3 2.2-7.3 2.2-2.2 7.3-2.2-7.3L2.5 12l7.3-2.2z"/></svg>'
          + esc(t('pg_micro_k')) + '</span>' + (mi.h ? '<a href="' + esc(mi.h) + '">' + esc(mi.t) + '</a>' : '<span>' + esc(mi.t) + '</span>') + '</p>' : '')
        + '</div></li>';
    });
    ol.innerHTML = h;
    p.ids.forEach(function (id, d) { ol.querySelector('[data-j="' + d + '"] .pg-med').appendChild(S[id].li.cloneNode(true)); });
    [].forEach.call(lunes, function (l, d) { l.classList.toggle('auj', iso(jour(p.debut, d)) === auj); });
    etat();
  }
  function etat(pop) {
    var n = 0, lunes = vue.querySelectorAll('[data-pg-lunes] .pg-lune');
    cur.fait.forEach(function (f, d) {
      if (f) n++;
      var li = vue.querySelector('.pg-j[data-j="' + d + '"]');
      if (li) {
        li.classList.toggle('fait', !!f);
        var b = li.querySelector('.pg-fait'); b.setAttribute('aria-pressed', f ? 'true' : 'false');
        b.querySelector('span').textContent = t(f ? 'pg_fait_ok' : 'pg_fait');
        var lj = li.querySelector('.pg-lune'); if (lj) lj.classList.toggle('on', !!f);
      }
      if (lunes[d]) lunes[d].classList.toggle('on', !!f);
    });
    if (pop != null && !M.reduit && cur.fait[pop] && lunes[pop]) {
      lunes[pop].classList.remove('pg-pop'); void lunes[pop].getBoundingClientRect(); lunes[pop].classList.add('pg-pop');
    }
    vue.querySelector('[data-pg-prog]').textContent = n === 0 ? t('pg_prog0') : n === 1 ? t('pg_prog1') : t('pg_progN', { n: n });
    var fini = vue.querySelector('[data-pg-fini]'); if (fini) fini.hidden = n < 7;
  }
  function sauve() { M.garde('programme', { code: cur.code, debut: cur.debut, fait: cur.fait, t: Date.now() }); }
  function montre(x, aller) {
    form.hidden = x !== 'form'; vue.hidden = x !== 'plan';
    var dn = form.querySelector('[data-pg-dern]');
    if (dn) {
      dn.hidden = !(x === 'form' && cur);
      if (cur && x === 'form') {
        dn.innerHTML = esc(t('pg_dern', { obj: (D.noms || {})[cur.o] || '' })) + ' <button type="button" class="ot-pc-revoir" data-pg-reprendre'
          + ' style="margin:0 0 0 4px;padding:8px 6px;min-height:40px;border:0;background:none;color:var(--gold);font:inherit;font-weight:600;'
          + 'text-decoration:underline;text-underline-offset:3px;cursor:pointer">' + esc(t('pg_reprendre')) + '</button>';
      }
    }
    if (aller) {
      var el = x === 'plan' ? vue : form;
      vers(el);
      try { (x === 'plan' ? vue : form.querySelector('.pg-h')).focus({ preventScroll: true }); } catch (e) { /* rien */ }
    }
  }
  form.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('[data-pg-reprendre]')) montre('plan', true);
  });
  vue.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button') : null; if (!b || !cur) return;
    if (b.hasAttribute('data-pg-fait')) {
      var d = +b.getAttribute('data-pg-fait');
      cur.fait[d] = cur.fait[d] ? 0 : 1;
      sauve(); etat(d);
      if (cur.fait[d]) M.mesure('fait', { jour: d + 1 });
    } else if (b.hasAttribute('data-pg-ics')) {
      telecharge(ics(), t('pg_ics_fichier') || 'meditadream.ics');
      M.mesure('agenda', { objectif: cur.o });
    } else if (b.hasAttribute('data-pg-partage')) {
      M.partage({ titre: document.title, texte: t('pg_partage', { obj: (D.noms || {})[cur.o] || '', min: cur.m }), url: base() + '#pg=' + cur.code });
    } else if (b.hasAttribute('data-pg-modifier')) {
      remplis(cur); montre('form', true);
    }
  });

  // ----- l'agenda (.ics, RFC 5545) -----
  function z(d) {
    return d.getUTCFullYear() + pad(d.getUTCMonth() + 1) + pad(d.getUTCDate()) + 'T' + pad(d.getUTCHours()) + pad(d.getUTCMinutes()) + pad(d.getUTCSeconds()) + 'Z';
  }
  function e5(s) { return String(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
  function plie(l) {   // 75 octets au plus par ligne ; la suite commence par une espace
    var out = '', n = 0;
    for (var i = 0; i < l.length; i++) {
      var ch = l.charAt(i), c = l.charCodeAt(i);
      if (c >= 0xd800 && c <= 0xdbff && i + 1 < l.length) ch += l.charAt(++i);
      var b = ch.length > 1 ? 4 : c < 0x80 ? 1 : c < 0x800 ? 2 : 3;
      if (n + b > 75) { out += '\r\n '; n = 1; }
      out += ch; n += b;
    }
    return out;
  }
  function ics() {
    var p = cur, L = [], now = z(new Date()), url = base() + '#pg=' + p.code, hm = p.h.split(':');
    L.push('BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MeditaDream//Programme 7 jours//' + LANG.toUpperCase(), 'CALSCALE:GREGORIAN',
      'METHOD:PUBLISH', 'X-WR-CALNAME:MeditaDream');
    p.ids.forEach(function (id, d) {
      var s = S[id], dj = jour(p.debut, d), deb = new Date(dj.getFullYear(), dj.getMonth(), dj.getDate(), +hm[0], +hm[1]);
      var fin = new Date(deb.getTime() + Math.max(p.m, s.min) * 60000);
      var b = s.li.querySelector('b'), titre = t('pg_ics_titre', { n: d + 1, titre: b ? b.textContent : '' });
      var mi = (D.micro || {})[micro(p.o, d)] || {}, em = s.li.querySelector('em');
      var desc = [(em ? em.textContent : s.min + ' min') + ' · ' + ((D.etapes || [])[d] || '')];
      if (mi.t) desc.push(t('pg_ics_micro', { t: mi.t }) + (mi.h ? ' ' + abs(mi.h) : ''));
      desc.push(t('pg_ics_plan', { url: url }));
      L.push('BEGIN:VEVENT', 'UID:pg-' + p.code + '-' + p.debut + '-j' + (d + 1) + '@meditadream.com', 'DTSTAMP:' + now,
        'DTSTART:' + z(deb), 'DTEND:' + z(fin), 'SUMMARY:' + e5(titre), 'DESCRIPTION:' + e5(desc.join('\n')), 'URL:' + url,
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + e5(titre), 'TRIGGER:PT0S', 'END:VALARM', 'END:VEVENT');
    });
    L.push('END:VCALENDAR');
    return L.map(plie).join('\r\n') + '\r\n';
  }
  function telecharge(txt, nom) {
    var u = URL.createObjectURL(new Blob([txt], { type: 'text/calendar;charset=utf-8' })), a = document.createElement('a');
    a.href = u; a.download = nom; a.rel = 'noopener'; a.style.display = 'none';
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(u); a.remove(); }, 2000);
  }

  // ----- au chargement : un plan partagé (#pg=…), sinon le plan gardé, sinon le formulaire -----
  function demarre() {
    var hm = /^#pg=([a-z0-9-]+)$/.exec(location.hash || ''), v = hm ? lis(hm[1]) : null, st = M.lit('programme', null);
    if (v) {
      var memo = st && st.code === code(v) && /^\d{4}-\d{2}-\d{2}$/.test(st.debut || '');
      remplis(v); cree(v, memo ? st.debut : iso(new Date()), memo ? st.fait : []);
      montre('plan', false);
      setTimeout(function () { vers(pg.closest('.ot-card') || pg); }, 60);
      return;
    }
    v = st && lis(st.code);
    if (v && /^\d{4}-\d{2}-\d{2}$/.test(st.debut || '')) { remplis(v); cree(v, st.debut, st.fait); montre('plan', false); return; }
    marque(); montre('form', false);
  }
  window.addEventListener('hashchange', function () { if (/^#pg=/.test(location.hash)) demarre(); });
  demarre();
  pg.classList.add('pret');
})();
