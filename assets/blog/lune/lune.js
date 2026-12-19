/* MeditaDream · article « phases de la lune » (19-12-2026). Tout se calcule dans le navigateur : rien n'est envoyé.
   1. la lune du soir, éclairée en direct (relief dans lune-relief.webp : clarté, pente est, pente nord) ;
   2. les dates des phases (Jean Meeus, Astronomical Algorithms, chap. 48 et 49 ; écart inférieur à une minute) ;
   3. les cartes qui se retournent, les lunes qui se remplissent, la petite lune qui suit la lecture. */
(function () {
  'use strict';
  var D = document, boite = D.getElementById('lune-ce-soir'), src = D.getElementById('lc-txt');
  if (!boite || !src) return;
  var T = JSON.parse(src.textContent), M = Math, RAD = M.PI / 180, JOUR = 864e5;
  var calme = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  var base = T.base, page = (D.documentElement.lang || 'fr').slice(0, 2);
  var lieu = (navigator.language || '').slice(0, 2) === page ? navigator.language : { fr: 'fr-FR', en: 'en-US', es: 'es-ES' }[page];

  /* ------------------------------------------------------------ dates des phases */
  function instant(k) {                       // k entier : nouvelle lune ; + .25 premier quartier ; + .5 pleine lune ; + .75 dernier quartier
    var t = k / 1236.85, t2 = t * t, t3 = t2 * t, t4 = t3 * t, f = ((M.round(k * 4) % 4) + 4) % 4, S = M.sin, C = M.cos;
    var J = 2451550.09766 + 29.530588861 * k + 0.00015437 * t2 - 1.5e-7 * t3 + 7.3e-10 * t4, E = 1 - 0.002516 * t - 7.4e-6 * t2;
    var m = (2.5534 + 29.1053567 * k - 1.4e-6 * t2 - 1.1e-7 * t3) * RAD, p = (201.5643 + 385.81693528 * k + 0.0107582 * t2 + 1.238e-5 * t3 - 5.8e-8 * t4) * RAD;
    var F = (160.7108 + 390.67050284 * k - 0.0016118 * t2 - 2.27e-6 * t3 + 1.1e-8 * t4) * RAD, O = (124.7746 - 1.56375588 * k + 0.0020672 * t2 + 2.15e-6 * t3) * RAD, c, w;
    if (f % 2 === 0) {
      var a = f ? [-0.40614, 0.17302, 0.01614, 0.01043, 0.00734, -0.00515, 0.00209] : [-0.4072, 0.17241, 0.01608, 0.01039, 0.00739, -0.00514, 0.00208];
      c = a[0] * S(p) + a[1] * E * S(m) + a[2] * S(2 * p) + a[3] * S(2 * F) + a[4] * E * S(p - m) + a[5] * E * S(p + m) + a[6] * E * E * S(2 * m)
        - 0.00111 * S(p - 2 * F) - 0.00057 * S(p + 2 * F) + 0.00056 * E * S(2 * p + m) - 0.00042 * S(3 * p) + 0.00042 * E * S(m + 2 * F) + 0.00038 * E * S(m - 2 * F) - 0.00024 * E * S(2 * p - m) - 0.00017 * S(O);
    } else {
      c = -0.62801 * S(p) + 0.17172 * E * S(m) - 0.01183 * E * S(p + m) + 0.00862 * S(2 * p) + 0.00804 * S(2 * F) + 0.00454 * E * S(p - m) + 0.00204 * E * E * S(2 * m)
        - 0.0018 * S(p - 2 * F) - 0.0007 * S(p + 2 * F) - 0.0004 * S(3 * p) - 0.00034 * E * S(2 * p - m) + 0.00032 * E * S(m + 2 * F) + 0.00032 * E * S(m - 2 * F) - 0.00028 * E * E * S(p + 2 * m) + 0.00027 * E * S(2 * p + m) - 0.00017 * S(O);
      w = 0.00306 - 0.00038 * E * C(m) + 0.00026 * C(p) - 0.00002 * C(p - m) + 0.00002 * C(p + m) + 0.00002 * C(2 * F);
      c += f === 1 ? w : -w;
    }
    [[299.77, 0.107408, 325], [251.88, 0.016321, 165], [251.83, 26.651886, 164], [349.42, 36.412478, 126], [84.66, 18.206239, 110], [141.74, 53.303771, 62], [207.14, 2.453732, 60],
     [154.84, 7.30686, 56], [34.52, 27.261239, 47], [207.19, 0.121824, 42], [291.34, 1.844379, 40], [161.72, 24.198154, 37], [239.56, 25.513099, 35], [331.55, 3.592518, 23]].forEach(function (x, i) {
      c += x[2] * 1e-6 * S((x[0] + x[1] * k - (i ? 0 : 0.009173 * t2)) * RAD);
    });
    return new Date(M.round(((J + c - 2440587.5) * JOUR - 69500) / 6e4) * 6e4);    // temps dynamique → temps universel (69,5 s), à la minute
  }
  function liste(de, n) {                     // les n phases qui suivent la date de : [{ q: 0..3, d: Date }]
    var k = M.floor((de - Date.UTC(2000, 0, 6, 18)) / JOUR / 29.530588861 * 4) / 4 - 0.5, out = [], d;
    for (; out.length < n; k += 0.25) { d = instant(k); if (d >= de) out.push({ q: ((M.round(k * 4) % 4) + 4) % 4, d: d }); }
    return out;
  }
  function age(d) {                           // angle de la lune : 0 nouvelle, 90 premier quartier, 180 pleine, 270 dernier quartier
    var t = (d / JOUR + 2440587.5 + 69.5 / 86400 - 2451545) / 36525, S = M.sin;
    var e = (297.8501921 + 445267.1114034 * t - 0.0018819 * t * t) * RAD, m = (357.5291092 + 35999.0502909 * t) * RAD, p = (134.9633964 + 477198.8675055 * t + 0.0087414 * t * t) * RAD;
    var x = e / RAD + 6.289 * S(p) - 2.1 * S(m) + 1.274 * S(2 * e - p) + 0.658 * S(2 * e) + 0.214 * S(2 * p) + 0.11 * S(e);
    return ((x % 360) + 360) % 360;
  }

  /* ------------------------------------------------------------ lune éclairée en direct */
  var OR = [[0, 7, 5, 18], [0.06, 23, 17, 34], [0.17, 66, 44, 34], [0.32, 128, 88, 48], [0.48, 183, 135, 67], [0.63, 218, 176, 98], [0.77, 237, 207, 140], [0.9, 249, 231, 189], [1, 255, 250, 234]];
  var LUT = new Uint8Array(768), POW = new Float32Array(1025), i, j, g;
  for (i = 0; i < 256; i++) {
    for (j = 1; j < 8 && OR[j][0] < i / 255; j++); g = (i / 255 - OR[j - 1][0]) / (OR[j][0] - OR[j - 1][0]);
    LUT[i * 3] = OR[j - 1][1] + g * (OR[j][1] - OR[j - 1][1]); LUT[i * 3 + 1] = OR[j - 1][2] + g * (OR[j][2] - OR[j - 1][2]); LUT[i * 3 + 2] = OR[j - 1][3] + g * (OR[j][3] - OR[j - 1][3]);
  }
  for (i = 0; i < 1025; i++) POW[i] = M.pow(i / 1024, 0.86);
  var tuile = null, attente = [], demande = false;
  function relief(f) {
    if (tuile) return f();
    attente.push(f);
    if (demande) return; demande = true;
    var im = new Image(); im.onload = function () { tuile = im; attente.splice(0).forEach(function (x) { x(); }); }; im.src = base + 'lune-relief.webp';
  }
  function moteur(cv) {                       // prépare le relief à la taille du dessin ; rend une fonction qui peint l'angle voulu
    var N = cv.width, cx = cv.getContext('2d'), o = D.createElement('canvas'); o.width = N * 3; o.height = N;
    var oc = o.getContext('2d', { willReadFrequently: true }); oc.imageSmoothingQuality = 'high'; oc.drawImage(tuile, 0, 0, N * 3, N);
    var px = oc.getImageData(0, 0, N * 3, N).data, n = N * N, A = new Float32Array(n), X = new Float32Array(n), Y = new Float32Array(n), Z = new Float32Array(n), U = new Float32Array(n), V = new Float32Array(n), B = new Uint8Array(n);
    var R = N * 760 / 1528, c = (N - 1) / 2, a, b, q, r, x, y;
    for (b = 0; b < N; b++) for (a = 0; a < N; a++) {
      q = b * N + a; x = (a - c) / R; y = (c - b) / R; r = M.sqrt(x * x + y * y);
      X[q] = x; Y[q] = y; Z[q] = M.sqrt(M.max(0, 1 - r * r)); B[q] = 255 * M.max(0, M.min(1, (1 - r) * R + 0.5));
      A[q] = px[(b * N * 3 + a) * 4] / 255 + 0.2; U[q] = px[(b * N * 3 + a + N) * 4] / 255 - 0.5; V[q] = px[(b * N * 3 + a + 2 * N) * 4] / 255 - 0.5;
    }
    var im = cx.createImageData(N, N), d = im.data;
    return function (deg) {
      var t = deg * RAD, lx = M.sin(t), lz = -M.cos(t), ly = 0.03 * lx, pl = M.pow(M.abs(M.sin(t / 2)), 6), rf = 1.55 - 0.95 * pl, w = 0.34 + 0.4 * pl, ex = 1.02 + 0.07 * (1 - pl);
      for (var q = 0, z = 0; q < n; q++, z += 4) {
        if (!B[q]) { d[z + 3] = 0; continue; }
        var zz = Z[q], s = (X[q] * lx + Y[q] * ly + zz * lz + 0.07) / 0.2, I = 0, nt, k, l3, lim;
        if (s > 0) {
          if (s > 1) s = 1;
          var nx = X[q] + rf * U[q], ny = Y[q] + rf * V[q], nz = 1 - nx * nx - ny * ny; nz = nz > 0 ? M.sqrt(nz) : 0;
          var mu = nx * lx + ny * ly + nz * lz;
          if (mu > 0) {
            mu *= s * s * (3 - 2 * s); if (mu > 1) mu = 1;
            var ls = 2 * mu / (mu + (zz > 0.08 ? zz : 0.08) + 1e-4); if (ls > 1.12) ls = 1.12;
            I = A[q] * ((1 - w) * 1.16 * POW[(mu * 1024) | 0] + w * ls) * ex;
            var J = (I - 0.48) * 1.18 + 0.5, K = I * 3.4; J = J < 0 ? 0 : J; I = J * (K < 1 ? K : 1); if (I > 1) I = 1;
          }
        }
        nt = (A[q] - 0.3) / 0.85; nt = nt > 0 ? nt * (0.45 + 0.55 * zz) * 1.2 : 0; if (nt > 1) nt = 1;
        k = I * 7; if (k > 1) k = 1; l3 = ((I * 255) | 0) * 3; lim = (0.3 - zz) / 0.3; lim = lim > 0 ? lim * k : 0;
        d[z] = ((11 + 21 * nt) * (1 - k) + LUT[l3] * k) * (1 - 0.05 * lim);
        d[z + 1] = ((10 + 19 * nt) * (1 - k) + LUT[l3 + 1] * k) * (1 - 0.13 * lim);
        d[z + 2] = ((26 + 38 * nt) * (1 - k) + LUT[l3 + 2] * k) * (1 - 0.26 * lim);
        d[z + 3] = B[q];
      }
      cx.putImageData(im, 0, 0);
    };
  }
  function glisse(de, a, ms, pas, fin) {      // de → a en ms, départ et arrivée en douceur
    var t0 = null, stop = false;
    if (calme || ms < 20) { pas(a); if (fin) fin(); return function () {}; }
    requestAnimationFrame(function f(t) {
      if (stop) return; if (t0 === null) t0 = t;
      var u = M.min(1, (t - t0) / ms), e = u < 0.5 ? 4 * u * u * u : 1 - M.pow(-2 * u + 2, 3) / 2;
      pas(de + (a - de) * e); if (u < 1) requestAnimationFrame(f); else if (fin) fin();
    });
    return function () { stop = true; };
  }

  /* ------------------------------------------------------------ écriture des dates */
  function fmt(d, o) { try { return new Intl.DateTimeFormat(lieu, o).format(d); } catch (e) { return d.toDateString(); } }
  function un(s) { return page === 'fr' ? s.replace(/\b1(?= (?:janv|févr|mars|avr|mai|juin|juil|août|sept|oct|nov|déc))/, '1er') : page === 'es' ? s.replace(', ', ' ') : s; }
  function heure(d) { var s = fmt(d, { hour: 'numeric', minute: '2-digit' }); return page === 'fr' ? s.replace(/^0(?=\d)/, '').replace(':', '\u00a0h\u00a0') : s; }
  var longue = function (d) { return un(fmt(d, { weekday: 'long', day: 'numeric', month: 'long' })); };
  var courte = function (d) { return un(fmt(d, { weekday: 'short', day: 'numeric', month: 'short' })); };
  var ms0 = new Date(), memeJour = function (a, b) { return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate(); };
  var soir = function (n) { return new Date(ms0.getFullYear(), ms0.getMonth(), ms0.getDate() + n, 21, 0, 0); };
  var ecart = function (d) { return M.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(ms0.getFullYear(), ms0.getMonth(), ms0.getDate())) / JOUR); };
  var minuit = new Date(ms0.getFullYear(), ms0.getMonth(), ms0.getDate());
  var avant = liste(new Date(minuit - 9 * JOUR), 8), suite = avant.filter(function (x) { return x.d >= minuit; }), phases = avant.concat(liste(new Date(+avant[7].d + JOUR), 3));
  function proche(q) { for (var i = 0; i < phases.length; i++) if (phases[i].q === q && phases[i].d >= minuit) return phases[i].d; }

  $$('.lc-proch').forEach(function (e) { var d = proche(+e.getAttribute('data-lc')); if (d) e.textContent = memeJour(d, ms0) ? T.ce_jour : T.prochaine.replace('{d}', longue(d)); });
  var fin = $('.lc-suite'); if (fin && proche(0)) { fin.textContent = T.suite.replace('{d}', longue(proche(0))); fin.hidden = false; }
  $$('.lc-2027 time').forEach(function (e) { var d = new Date(e.getAttribute('datetime')); e.textContent = un(fmt(d, { day: 'numeric', month: 'short' })) + ', ' + heure(d); });
  var nt = $('.lc-note'); if (nt) nt.textContent = T.note;

  /* ------------------------------------------------------------ hémisphère : la lune se voit à l'envers dans le sud */
  var zone = ''; try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  var sud = /^(Australia\/|Antarctica\/|America\/(Argentina|Buenos_Aires|Santiago|Punta_Arenas|Coyhaique|Montevideo|Asuncion|La_Paz|Lima|Sao_Paulo|Bahia|Campo_Grande|Cuiaba|Porto_Velho|Rio_Branco|Recife|Maceio|Araguaina)|Africa\/(Johannesburg|Maputo|Harare|Lusaka|Windhoek|Gaborone|Maseru|Mbabane|Blantyre|Luanda|Lubumbashi|Kinshasa)|Indian\/(Reunion|Mauritius|Antananarivo|Mayotte|Comoro)|Pacific\/(Auckland|Chatham|Noumea|Tahiti|Marquesas|Gambier|Wallis|Fiji|Tongatapu|Apia|Efate|Port_Moresby|Guadalcanal|Easter))/.test(zone);

  /* ------------------------------------------------------------ la lune ce soir */
  var vif = $('.lc-vif', boite), rail = $('.lc-rail', boite), curseur = $('input', rail), actuel = null, cible = 0, peint = null, arret = null, hemi = $('.lc-hemi', boite);
  vif.hidden = false;
  var e1 = { date: $('.lc-date', boite), nom: $('.lc-nom', boite), eclat: $('.lc-eclat span', boite), jauge: $('.lc-jauge', boite), sem: $('.lc-sem', boite), cv: $('canvas', boite) };
  function dire(n) {
    var d = soir(n), a = age(d), q = null, dern = phases[0];
    phases.forEach(function (x) { if (memeJour(x.d, d)) q = x.q; if (x.d <= new Date(+d + 3 * 36e5)) dern = x; });      // la phase du jour garde son nom toute la journée
    if (q === null) { var v = [null, 1, null, 3, null, 5, null, 7]; q = a < 90 ? 1 : a < 180 ? 3 : a < 270 ? 5 : 7; } else q *= 2;
    var pc = M.round((1 - M.cos(a * RAD)) / 2 * 100), s = q % 2 === 0 ? q / 2 : dern.q, lit = T.eclat.replace('{n}', pc);
    var quand = longue(d);
    e1.date.textContent = quand; e1.nom.textContent = T.noms[q]; e1.eclat.textContent = lit; e1.jauge.style.setProperty('--p', M.max(2, pc) + '%');
    e1.sem.href = '#s' + (s + 3); $('b', e1.sem).textContent = T.semaine[s]; var im = $('img', e1.sem), u = base + T.img[s] + '-300.webp'; if (im.getAttribute('src') !== u) im.src = u;
    curseur.setAttribute('aria-valuetext', quand + ', ' + T.noms[q] + ', ' + lit); e1.cv.setAttribute('aria-label', T.noms[q] + ', ' + lit);
    boutons.forEach(function (b) { b.setAttribute('aria-pressed', +b.getAttribute('data-n') === n ? 'true' : 'false'); });
  }
  function va(n, doux) {
    n = M.max(0, M.min(30, n)); dire(n);
    if (!peint) { actuel = n; cible = n; return; }
    if (arret) arret(); cible = n; var de = actuel === null ? n : actuel;
    arret = glisse(de, n, doux ? M.min(1700, 500 + M.abs(n - de) * 60) : 260, function (v) { actuel = v; peint(age(new Date(+soir(0) + v * JOUR))); });
  }
  var ul = $('.lc-dates', boite), boutons = [];
  suite.slice(0, 4).forEach(function (x) {
    var n = ecart(x.d), li = D.createElement('li'), b = D.createElement('button'), r = D.createElement('i');
    b.type = 'button'; b.setAttribute('data-n', n); b.setAttribute('aria-pressed', 'false');
    b.innerHTML = '<img class="lc-l" src="' + base + T.lunes[x.q] + '-280.webp" width="42" height="42" alt=""><b></b><span></span><span></span>';
    $('b', b).textContent = T.q[x.q]; $$('span', b)[0].textContent = courte(x.d); $$('span', b)[1].textContent = heure(x.d);
    b.addEventListener('click', function () { curseur.value = n; va(n, true); });
    li.appendChild(b); ul.appendChild(li); boutons.push(b);
    r.className = 'lc-repere lc-l'; r.style.left = 'calc(13px + (100% - 26px) * ' + (n / 30) + ')'; r.style.backgroundImage = 'url(' + base + T.lunes[x.q] + '-280.webp)'; r.setAttribute('aria-hidden', 'true'); rail.appendChild(r);
  });
  curseur.value = 0; curseur.addEventListener('input', function () { va(+curseur.value); });
  function tourne(v) { sud = v; D.documentElement.classList.toggle('lc-sud', v); hemi.textContent = T.hemi[v ? 1 : 0]; }
  tourne(sud); hemi.addEventListener('click', function () { tourne(!sud); });
  va(0);

  /* les quatre soirs dans l'agenda : un fichier .ics fabriqué ici */
  $('.lc-agenda', boite).addEventListener('click', function () {
    var p = function (n) { return (n < 10 ? '0' : '') + n; }, e = function (s) { return s.replace(/\\/g, '\\\\').replace(/([;,])/g, '\\$1'); }, url = location.origin + location.pathname, z = new Date().toISOString().replace(/[-:]|\.\d+/g, '');
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MeditaDream//Lune//' + page.toUpperCase(), 'CALSCALE:GREGORIAN'];
    suite.slice(0, 4).forEach(function (x, i) {
      var j = x.d.getFullYear() + p(x.d.getMonth() + 1) + p(x.d.getDate()) + 'T210000';
      L.push('BEGIN:VEVENT', 'UID:lune-' + j + '-' + i + '@meditadream.com', 'DTSTAMP:' + z, 'DTSTART:' + j, 'DURATION:PT20M', 'SUMMARY:' + e(T.agenda[x.q]), 'DESCRIPTION:' + url + '#s' + (x.q + 3), 'URL:' + url, 'TRANSP:TRANSPARENT',
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + e(T.agenda[x.q]), 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT');
    });
    L.push('END:VCALENDAR');
    var u = URL.createObjectURL(new Blob([L.join('\r\n') + '\r\n'], { type: 'text/calendar;charset=utf-8' })), a = D.createElement('a');
    a.href = u; a.download = T.fichier + '.ics'; a.hidden = true; D.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 15000);
  });

  /* ------------------------------------------------------------ à l'arrivée dans l'écran */
  if (!window.IntersectionObserver) { relief(function () { peint = moteur(e1.cv); va(0); }); return; }
  var vue = new IntersectionObserver(function (l) {
    l.forEach(function (x) { if (x.isIntersecting) { vue.unobserve(x.target); relief(function () { peint = moteur(e1.cv); peint(age(soir(actuel || 0))); }); } });
  }, { rootMargin: '700px 0px' });
  vue.observe(boite);

  var scenes = $$('.lc-scene');
  if (!calme) {
    scenes.forEach(function (f) { if (f.getBoundingClientRect().top > innerHeight * 0.8) f.classList.add('lc-attend'); });
    var appro = new IntersectionObserver(function (l) {    // la lune de la phase se dessine en direct, à partir de la phase d'avant
      l.forEach(function (x) {
        if (!x.isIntersecting) return; appro.unobserve(x.target);
        var f = x.target, q = +f.getAttribute('data-lc'), im = $('.lc-astre img', f);
        if (!f.classList.contains('lc-attend')) return;
        relief(function () {
          if (!f.classList.contains('lc-attend')) return;      // déjà à l'écran : l'image fixe suffit
          var cv = D.createElement('canvas'); cv.width = cv.height = 400; cv.className = 'lc-l'; cv.setAttribute('aria-hidden', 'true');
          var p = moteur(cv); p(q * 90 - 90 + (q ? 0 : 360)); im.parentNode.appendChild(cv); im.style.opacity = 0; f.lcLune = { cv: cv, p: p, im: im };
        });
      });
    }, { rootMargin: '500px 0px' });
    var entre = new IntersectionObserver(function (l) {
      l.forEach(function (x) {
        if (!x.isIntersecting) return; entre.unobserve(x.target);
        var f = x.target, q = +f.getAttribute('data-lc'), o = f.lcLune;
        f.classList.remove('lc-attend');
        if (o) glisse(q ? q * 90 - 90 : 270, q ? q * 90 : 360, 2400, o.p, function () { o.im.style.opacity = ''; setTimeout(function () { o.cv.style.opacity = 0; setTimeout(function () { o.cv.remove(); }, 700); }, 120); });
      });
    }, { threshold: 0.45 });
    scenes.forEach(function (f) { appro.observe(f); entre.observe(f); });
  }

  /* ------------------------------------------------------------ la petite lune qui suit la lecture */
  if (matchMedia('(min-width:1220px)').matches) {
    var fil = D.createElement('div'), petit = null, prevu = false, etape = -1; fil.className = 'lc-fil'; fil.setAttribute('aria-hidden', 'true');
    fil.innerHTML = '<canvas class="lc-l" width="172" height="172"></canvas><span></span>'; D.body.appendChild(fil);
    var corps = $('article.post .body'), reps = [0, 1, 2, 3].map(function (k) { return D.getElementById('s' + (k + 3)); });
    var suis = function () {
      prevu = false; var h = innerHeight * 0.42, b = corps.getBoundingClientRect(), y = reps.map(function (e) { return e.getBoundingClientRect().top - h; }), a, k;
      fil.classList.toggle('vu', !!petit && b.top < h && b.bottom > h * 1.1);
      if (y[0] > 0) { a = 290 + 70 * M.max(0, M.min(1, 1 - y[0] / (y[0] - b.top + h))); k = -1; }        // avant la première phase : dernier croissant
      else { for (k = 3; k > 0 && y[k] > 0; k--); a = k * 90 + 90 * M.max(0, M.min(1, (-y[k] / M.max(1, (k === 3 ? b.bottom - h : y[k + 1]) - y[k]) - 0.36) / 0.64)); }      // la phase reste entière devant son dessin, puis avance
      if (petit) petit(a % 360);
      a = (a % 360 + 360) % 360; k = M.round(a / 90) % 4; k = M.abs(a - M.round(a / 90) * 90) < 9 ? k * 2 : M.floor(a / 90) * 2 + 1;      // son nom exact
      if (k !== etape) { etape = k; $('span', fil).textContent = T.noms[k]; }
    };
    var bouge = function () { if (!prevu) { prevu = true; requestAnimationFrame(suis); } };
    addEventListener('scroll', bouge, { passive: true }); addEventListener('resize', bouge, { passive: true });
    setTimeout(function () { relief(function () { petit = moteur($('canvas', fil)); suis(); }); }, 900);
  }
})();
