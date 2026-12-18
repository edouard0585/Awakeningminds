/* MeditaDream · lumières des défis 30 et 21 jours et du programme de 7 jours (11-12-2026).
   Défis (defis.js lance « df:allume » sur .df) : un jour fait laisse monter quelques braises de sa lanterne ; le dernier jour
   fait, des lanternes célestes montent doucement. Quand la scène grandit (scenes.js lance « df:pousse »), un peu de pollen doré
   s'élève dans l'image, et des lanternes le dernier jour.
   Programme (programme.js reste tel quel : on regarde ses boutons « fait ») : la lune du jour s'illumine, quelques braises
   montent ; la semaine accomplie fait monter des lanternes (autour de la pleine lune, ou de la carte du jour si elle est hors vue).
   Canvas éphémère posé sur l'élément (requestAnimationFrame) : le temps s'arrête quand l'onglet est caché, et rien ne bouge si
   la personne préfère moins d'animations. Aucune donnée lue ni gardée. */
(function () {
  'use strict';
  var M = window.MDO || {};
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function calme() { return !!(M.reduit || (mq && mq.matches)); }
  function hasard(a, b) { return a + Math.random() * (b - a); }
  // lanterne céleste peinte (papier éclairé par sa flamme, 2 Ko) : chargée au premier jour coché, dessin de secours en attendant
  var SPR = null;
  function sprite() {
    if (!SPR) { SPR = new Image(); SPR.decoding = 'async'; SPR.src = '/assets/outils/defis/lanterne-celeste-64.webp'; }
    return SPR.complete && SPR.naturalWidth ? SPR : null;
  }
  function visible(el) { if (!el) return false; var r = el.getBoundingClientRect(); return r.width > 0 && r.bottom > 0 && r.top < (window.innerHeight || 800); }

  // ───────────── une scène : canvas au-dessus d'un élément, particules jusqu'à extinction ─────────────
  var actives = 0;   // garde-fou : peu de scènes à la fois, même si l'on coche et décoche très vite
  function scene(dans, hote, marge, parts, dessine) {
    if (calme() || !hote || !dans || !window.requestAnimationFrame || actives >= 6) return;
    var rh = hote.getBoundingClientRect(), rd = dans.getBoundingClientRect();
    if (!rh.width) return;
    var W = Math.round(rh.width + marge[1] + marge[3]), H = Math.round(rh.height + marge[0] + marge[2]);
    var dpr = Math.min(2, window.devicePixelRatio || 1), cv = document.createElement('canvas'), x = cv.getContext('2d');
    if (!x) return;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cv.setAttribute('aria-hidden', 'true');
    cv.style.cssText = 'position:absolute;z-index:6;pointer-events:none;width:' + W + 'px;height:' + H + 'px;left:'
      + Math.round(rh.left - rd.left - marge[3]) + 'px;top:' + Math.round(rh.top - rd.top - marge[0]) + 'px';
    dans.appendChild(cv); actives++;
    var ps = parts(W, H, marge), t0 = 0, t = 0;
    function image(now) {
      var dt = t0 ? Math.min(0.05, (now - t0) / 1000) : 0; t0 = now;
      if (!document.hidden) t += dt;
      x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, W, H);
      var vivants = 0;
      ps.forEach(function (p) {
        var age = t - p.d; if (age < 0) { vivants++; return; }
        if (age > p.vie) return;
        vivants++;
        if (!document.hidden) { p.x += (p.vx + Math.sin((t + p.ph) * p.fq) * p.ox) * dt; p.y += p.vy * dt; p.vy *= p.fr || 1; }
        dessine(x, p, age / p.vie, t);
      });
      if (vivants) requestAnimationFrame(image); else { actives--; if (cv.parentNode) cv.parentNode.removeChild(cv); }
    }
    requestAnimationFrame(image);
  }
  // fondu d'entrée et de sortie d'une particule (k = âge / vie)
  function fondu(k, a, b) { return k < a ? k / a : k > 1 - b ? Math.max(0, (1 - k) / b) : 1; }

  // braises : petits points chauds qui montent d'une lanterne qu'on vient d'allumer
  function braises(dans, hote, n, coul) {
    scene(dans, hote, [70, 16, 10, 16], function (W, H, m) {
      var out = [];
      for (var i = 0; i < n; i++) out.push({ x: m[3] + hasard(0.25, 0.75) * (W - m[1] - m[3]), y: m[0] + hasard(0.35, 0.7) * (H - m[0] - m[2]),
        vx: hasard(-8, 8), vy: -hasard(28, 62), fr: 0.985, ox: hasard(4, 10), fq: hasard(2, 4), ph: hasard(0, 6), r: hasard(1, 2.3), vie: hasard(0.9, 1.7), d: hasard(0, 0.35) });
      return out;
    }, function (x, p, k) {
      var a = fondu(k, 0.15, 0.55) * (0.75 + 0.25 * Math.sin(p.ph + k * 20)), r = p.r * 4;
      var g = x.createRadialGradient(p.x, p.y, 0, p.x, p.y, r);
      g.addColorStop(0, 'rgba(' + (coul || '255,236,190') + ',' + a + ')'); g.addColorStop(0.3, 'rgba(255,180,90,' + a * 0.55 + ')'); g.addColorStop(1, 'rgba(255,150,60,0)');
      x.fillStyle = g; x.beginPath(); x.arc(p.x, p.y, r, 0, 7); x.fill();
    });
  }
  // pollen doré qui s'élève dans la scène, en dérivant
  function pollen(dans, hote) {
    scene(dans, hote, [0, 0, 0, 0], function (W, H) {
      var out = [];
      for (var i = 0; i < 26; i++) out.push({ x: hasard(0.14, 0.86) * W, y: hasard(0.35, 0.92) * H,
        vx: hasard(-7, 7), vy: -hasard(16, 44), ox: hasard(8, 18), fq: hasard(1.2, 2.4), ph: hasard(0, 6), r: hasard(0.8, 1.9), vie: hasard(1.9, 3.2), d: hasard(0, 1.2) });
      return out;
    }, function (x, p, k) {
      var a = fondu(k, 0.2, 0.5) * 0.9, r = p.r * 3.4;
      var g = x.createRadialGradient(p.x, p.y, 0, p.x, p.y, r);
      g.addColorStop(0, 'rgba(255,246,200,' + a + ')'); g.addColorStop(0.35, 'rgba(236,214,120,' + a * 0.5 + ')'); g.addColorStop(1, 'rgba(220,200,100,0)');
      x.fillStyle = g; x.beginPath(); x.arc(p.x, p.y, r, 0, 7); x.fill();
    });
  }
  // lanternes célestes : papier chaud éclairé du dedans, halo, léger balancement ; elles montent puis s'effacent
  function celestes(dans, hote, n) {
    scene(dans, hote, [170, 30, 30, 30], function (W, H, m) {
      var out = [];
      for (var i = 0; i < n; i++) {
        var s = hasard(10, 17);
        out.push({ x: m[3] + (i + hasard(0.2, 0.8)) / n * (W - m[1] - m[3]), y: H - m[2] - hasard(0, 0.35) * (H - m[0] - m[2]),
          vx: hasard(-4, 4), vy: -hasard(24, 40) * (0.8 + s / 40), ox: hasard(4, 9), fq: hasard(0.8, 1.6), ph: hasard(0, 6), s: s, vie: hasard(4.2, 5.8), d: hasard(0, 1.6) });
      }
      return out;
    }, function (x, p, k, t) {
      var a = fondu(k, 0.14, 0.35), s = p.s, fl = 0.9 + 0.1 * Math.sin(t * 9 + p.ph * 3);
      var h = x.createRadialGradient(p.x, p.y, 0, p.x, p.y, s * 3.2);
      h.addColorStop(0, 'rgba(255,190,110,' + 0.38 * a * fl + ')'); h.addColorStop(1, 'rgba(255,160,70,0)');
      x.fillStyle = h; x.beginPath(); x.arc(p.x, p.y, s * 3.2, 0, 7); x.fill();
      x.save(); x.translate(p.x, p.y); x.rotate(Math.sin(t * p.fq + p.ph) * 0.07); x.globalAlpha = a;
      var im = sprite();
      if (im) { x.drawImage(im, -s * 0.8, -s, s * 1.6, s * 2); x.restore(); return; }
      var w1 = s * 0.95, w2 = s * 0.62, hh = s * 1.25;
      var g = x.createLinearGradient(0, -hh / 2, 0, hh / 2);
      g.addColorStop(0, '#ffe8b4'); g.addColorStop(0.55, '#ffbf6a'); g.addColorStop(1, '#f08a3c');
      x.fillStyle = g; x.beginPath();
      x.moveTo(-w1 / 2, -hh / 2 + s * 0.18); x.quadraticCurveTo(-w1 / 2, -hh / 2, -w1 / 2 + s * 0.18, -hh / 2);
      x.lineTo(w1 / 2 - s * 0.18, -hh / 2); x.quadraticCurveTo(w1 / 2, -hh / 2, w1 / 2, -hh / 2 + s * 0.18);
      x.lineTo(w2 / 2, hh / 2); x.lineTo(-w2 / 2, hh / 2); x.closePath(); x.fill();
      var c = x.createRadialGradient(0, hh / 2 - s * 0.1, 0, 0, hh / 2 - s * 0.1, s * 0.5);
      c.addColorStop(0, 'rgba(255,252,228,' + fl + ')'); c.addColorStop(1, 'rgba(255,220,150,0)');
      x.fillStyle = c; x.beginPath(); x.arc(0, hh / 2 - s * 0.1, s * 0.5, 0, 7); x.fill();
      x.restore();
    });
  }

  // ───────────── défis 30 et 21 jours ─────────────
  var df = document.querySelector('.df[data-v]');
  if (df) df.addEventListener('df:allume', function (ev) {
    if (!calme()) sprite();
    var d = ev.detail || {}, b = df.querySelector('.df-fait'), c = df.querySelector('.df-grille button[data-j="' + d.j + '"]');
    if (visible(c)) braises(df, c, 9);
    if (visible(b)) braises(df, b, 7);
    var m = df.querySelector('.df-medaille');
    if (d.fini) {   // dernier jour : des lanternes montent au-dessus de la carte du jour, puis autour de la médaille
      var fin = df.querySelector('.df-fin');
      if (visible(fin)) celestes(df, fin, 9);
      if (visible(m)) setTimeout(function () { celestes(df, m, 4); }, 700);
    }
  });
  if (df) df.addEventListener('df:pousse', function (ev) {
    var d = ev.detail || {}; if (!visible(d.hote)) return;
    pollen(d.hote, d.hote);
    if (d.fini) { sprite(); setTimeout(function () { celestes(d.hote, d.hote, 6); }, 900); }
  });

  // ───────────── programme de 7 jours ─────────────
  var pg = document.querySelector('.pg');
  if (pg) pg.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('.pg-fait'); if (!b) return;
    if (!calme()) sprite();
    var avant = b.getAttribute('aria-pressed') === 'true', fini = pg.querySelector('[data-pg-fini]'), cache = !fini || fini.hidden, d = b.getAttribute('data-pg-fait');
    setTimeout(function () {   // après programme.js : l'état du jour est à jour
      var b2 = pg.querySelector('.pg-fait[data-pg-fait="' + d + '"]') || b;
      if (avant || b2.getAttribute('aria-pressed') !== 'true') return;
      var ln = pg.querySelectorAll('[data-pg-lunes] .pg-lune')[+d], lj = pg.querySelector('.pg-j[data-j="' + d + '"] .pg-lune');
      [ln, lj].forEach(function (l) { if (!l || calme()) return; l.classList.remove('pg-eclat'); void l.getBoundingClientRect(); l.classList.add('pg-eclat'); });
      if (visible(lj)) braises(pg, lj, 8, '255,244,214');
      if (visible(b2)) braises(pg, b2, 6);
      if (cache && fini && !fini.hidden) {   // semaine accomplie : la pleine lune s'éclaire, des lanternes montent d'où l'on est
        if (!calme()) { fini.classList.remove('pg-fete'); void fini.offsetWidth; fini.classList.add('pg-fete'); }
        var jc = b2.closest ? b2.closest('.pg-j') : null;
        if (visible(fini)) celestes(pg, fini, 8); else if (visible(jc)) celestes(pg, jc, 7);
      }
    }, 30);
  }, true);
})();
