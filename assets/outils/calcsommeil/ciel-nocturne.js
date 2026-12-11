/* MeditaDream · calculateur de sommeil : la frise de la nuit peinte (11-12-2026). Chargé après calcsommeil.js, sans rien
   changer à son fonctionnement ni à ses calculs. Chaque fois que calcsommeil.js redessine la frise (SVG), ce script :
   - peint le ciel derrière elle (de la nuit profonde à l'aube du réveil, voie lactée peinte, nuages roses près de l'aube,
     montagnes au loin éclairées par le soleil levant, sol), avec des étoiles qui scintillent et parfois une étoile filante ;
   - pose la lune sur son nuage et le soleil doré de l'app, fait briller la vague des cycles (une lueur la parcourt, du
     coucher au réveil) et pose les numéros des cycles sur des perles de lune.
   En pause hors de l'écran et quand l'onglet est caché ; image fixe, sans mouvement, si « animations réduites ». */
(function () {
  'use strict';
  var nuit = document.querySelector('.cs-nuit[data-nuit]'); if (!nuit) return;
  var M = window.MDO || {};
  var reduit = !!M.reduit || !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var DPR = Math.min(2, window.devicePixelRatio || 1);
  var BASE = '/assets/outils/calcsommeil/', NS = 'http://www.w3.org/2000/svg', XL = 'http://www.w3.org/1999/xlink';
  var TAU = Math.PI * 2, R = Math.random;
  var cv = document.createElement('canvas'); cv.className = 'cs-peint'; cv.setAttribute('aria-hidden', 'true');
  var c = cv.getContext && cv.getContext('2d'); if (!c) return;
  nuit.classList.add('cs-peinte');

  var G = null, fond = null, etoiles = [], filante = null, prochaine = 0;
  var chemin = null, lueur = null, L = 0, pouls = null, nCycles = 0, entre = false, t0 = 0;
  var lacte = new Image();
  lacte.onload = function () { fond = null; peint(performance.now()); };
  lacte.src = BASE + 'voie-lactee-ciel-nuit.webp';

  function hasard(s) { return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function el(n, a) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); return e; }
  function image(src, a) { var e = el('image', a); e.setAttribute('href', src); try { e.setAttributeNS(XL, 'xlink:href', src); } catch (er) {} return e; }
  function stops(g, l) { l.forEach(function (s) { g.appendChild(el('stop', { offset: s[0], 'stop-color': s[1], 'stop-opacity': s[2] == null ? 1 : s[2] })); }); return g; }
  var lueurs = {};
  function tache(x, rgb, px, py, d, a) {   // petite tache de lumière pré-dessinée
    if (a <= 0.004) return;
    var s = lueurs[rgb];
    if (!s) {
      s = lueurs[rgb] = document.createElement('canvas'); s.width = s.height = 48;
      var k = s.getContext('2d'), g = k.createRadialGradient(24, 24, 0, 24, 24, 24);
      g.addColorStop(0, 'rgba(' + rgb + ',1)'); g.addColorStop(0.2, 'rgba(' + rgb + ',.5)'); g.addColorStop(1, 'rgba(' + rgb + ',0)');
      k.fillStyle = g; k.fillRect(0, 0, 48, 48);
    }
    x.globalAlpha = Math.min(1, a); x.drawImage(s, px - d / 2, py - d / 2, d, d);
  }

  // ───────────── la frise de calcsommeil.js, habillée ─────────────
  function habille() {
    var svg = nuit.querySelector('svg');
    if (cv.parentNode !== nuit || nuit.firstChild !== cv) nuit.insertBefore(cv, nuit.firstChild);
    if (!svg || svg.mdoPeint) return;
    svg.mdoPeint = true;
    var vb = (svg.getAttribute('viewBox') || '').split(/[\s,]+/).map(Number);
    var W = vb[2] || svg.clientWidth || 640, H = vb[3] || svg.clientHeight || 214;
    var sol = svg.querySelector('rect[fill="#070920"]'), disque = svg.querySelector('circle[fill="#ffd7a1"]');
    var lune = svg.querySelector('circle[cy="28"][r="10"]'), cres = svg.querySelector('path[fill="#f5e6bd"]');
    var axe = sol ? +sol.getAttribute('y') : H - 32, xs = disque ? +disque.getAttribute('cx') : W * 0.85, xl = lune ? +lune.getAttribute('cx') : 30;
    var g = { W: W, H: H, axe: axe, xs: xs, xl: xl, etroit: W < 520 };
    if (!G || G.W !== W || G.H !== H || G.axe !== axe || Math.abs(G.xs - xs) > 0.5) { fond = null; etoiles = ciel(g); }
    G = g;
    var w = Math.round(W * DPR), h = Math.round(H * DPR);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }

    // dégradés et lueurs
    var defs = svg.querySelector('defs') || svg.insertBefore(el('defs', {}), svg.firstChild);
    var f = el('filter', { id: 'cs-f-lueur', x: '-30%', y: '-80%', width: '160%', height: '260%' });
    f.appendChild(el('feGaussianBlur', { stdDeviation: '2.2', result: 'b' }));
    var mg = el('feMerge', {}); mg.appendChild(el('feMergeNode', { in: 'b' })); mg.appendChild(el('feMergeNode', { in: 'SourceGraphic' })); f.appendChild(mg);
    defs.appendChild(f);
    defs.appendChild(stops(el('radialGradient', { id: 'cs-perle', cx: '36%', cy: '32%', r: '72%' }),
      [['0', '#ffffff'], ['.42', '#ecebff'], ['.82', '#aeabea'], ['1', '#7b76c6']]));
    defs.appendChild(stops(el('radialGradient', { id: 'cs-g-pouls' }), [['0', '#fffaf0', 0.95], ['.3', '#e9e2ff', 0.45], ['1', '#c9c2ff', 0]]));
    var clip = el('clipPath', { id: 'cs-clip-ciel' }); clip.appendChild(el('rect', { x: 0, y: 0, width: W, height: axe })); defs.appendChild(clip);
    // la vague des cycles : clair de lune bleuté qui se réchauffe vers l'aube
    var ts = svg.querySelectorAll('#cs-trait stop'), coul = ['#bcc6ff', '#e6dcff', '#ffd9a2'];
    for (var i = 0; i < ts.length && i < 3; i++) ts[i].setAttribute('stop-color', coul[i]);
    var rp = svg.querySelectorAll('#cs-rempli stop');
    if (rp[0]) { rp[0].setAttribute('stop-color', '#aab3ff'); rp[0].setAttribute('stop-opacity', '.32'); }
    if (rp[1]) { rp[1].setAttribute('stop-color', '#5b4fc4'); rp[1].setAttribute('stop-opacity', '.04'); }
    chemin = svg.querySelector('path[stroke="url(#cs-trait)"][stroke-width="2.2"]');
    lueur = svg.querySelector('path[stroke="url(#cs-trait)"][stroke-width="7"]');
    if (chemin) { chemin.setAttribute('filter', 'url(#cs-f-lueur)'); chemin.setAttribute('stroke-width', '2.5'); }
    if (lueur) { lueur.setAttribute('stroke-width', '10'); lueur.setAttribute('opacity', '.2'); }
    Array.prototype.forEach.call(svg.querySelectorAll('circle[r="3.6"]'), function (p) { p.setAttribute('r', '4'); p.setAttribute('filter', 'url(#cs-f-lueur)'); });
    // le soleil doré de l'app qui se lève sur l'horizon, la lune sur son nuage
    if (disque) {
      var rs = g.etroit ? 18 : 23;
      disque.parentNode.insertBefore(image(BASE + 'soleil-levant-dore-80.webp', { x: xs - rs, y: axe - rs, width: 2 * rs, height: 2 * rs, 'clip-path': 'url(#cs-clip-ciel)' }), disque.nextSibling);
    }
    if (cres) cres.parentNode.insertBefore(image(BASE + 'lune-croissant-nuage-80.webp', { x: xl - 17, y: 10, width: 34, height: 34, filter: 'url(#cs-f-lueur)' }), cres.nextSibling);
    // numéros des cycles sur des perles de lune
    var n = 0;
    Array.prototype.forEach.call(svg.querySelectorAll('text.cs-tl'), function (t) {
      var y = +t.getAttribute('y');
      if (!/^\d$/.test(t.textContent) || y > axe) return;
      n++;
      t.setAttribute('class', 'cs-tl cs-num');
      t.parentNode.insertBefore(el('circle', { cx: t.getAttribute('x'), cy: (y - 3.8).toFixed(1), r: '7.8', fill: 'url(#cs-perle)', filter: 'url(#cs-f-lueur)' }), t);
    });
    // une lueur qui parcourt la nuit, du premier cycle au réveil
    pouls = null; L = 0;
    if (chemin && !reduit) {
      pouls = el('g', { class: 'cs-pouls', opacity: '0' });
      pouls.appendChild(el('circle', { r: '10', fill: 'url(#cs-g-pouls)' }));
      pouls.appendChild(el('circle', { r: '2.2', fill: '#fffaf0' }));
      chemin.parentNode.insertBefore(pouls, chemin.nextSibling);
      try { L = chemin.getTotalLength(); } catch (er) { L = 0; }
    }
    // la vague se dessine quand le nombre de cycles change (et la première fois qu'on la voit)
    if (entre && n !== nCycles) trace();
    nCycles = n;
    peint(performance.now());
  }
  function trace() {
    if (reduit) return;
    [chemin, lueur].forEach(function (p) {
      if (!p || !p.animate) return;
      var l = 0; try { l = p.getTotalLength(); } catch (er) {}
      if (!l) return;
      p.style.strokeDasharray = l + ' ' + l;
      p.animate([{ strokeDashoffset: l }, { strokeDashoffset: 0 }], { duration: 1700, easing: 'cubic-bezier(.45,0,.2,1)' });
    });
    t0 = performance.now() + 1500;   // la lueur part une fois la vague tracée
  }

  // ───────────── le ciel peint (calque fixe, refait seulement quand la frise change) ─────────────
  var CRETES = [0, 1].map(function (k) {
    var r = hasard(31 + k * 17), o = [];
    for (var i = 0; i < 6; i++) o.push([(1.1 + i * 1.75) * (0.8 + 0.5 * r()) * (k ? 1.5 : 1), r() * TAU, Math.pow(0.55, i)]);
    return o;
  });
  function hauteur(k, u) { var s = 0, t = 0; CRETES[k].forEach(function (q) { s += q[2] * Math.sin(u * q[0] * TAU + q[1]); t += q[2]; }); return 0.5 + 0.5 * s / t; }
  function ciel(g) {   // étoiles : toujours les mêmes pour une largeur, plus rares près de l'aube
    var r = hasard(7 + Math.round(g.W)), n = Math.round(g.W / 5), out = [];
    for (var i = 0; i < n; i++) {
      var x = r() * g.W, y = 3 + Math.pow(r(), 1.3) * (g.axe - 24), b = r(), col = r();
      var nf = Math.max(0, Math.min(1, (g.xs - 36 - x) / (g.W * 0.28)));
      if (nf < 0.03) continue;
      var gros = b > 0.94;
      out.push({ x: x, y: y, r: gros ? 1.1 + r() * 0.7 : 0.4 + r() * 0.75, a: (0.3 + 0.7 * r()) * nf, f: 0.5 + r() * 1.7, p: r() * TAU, gros: gros,
        c: col < 0.14 ? '255,224,186' : col < 0.32 ? '196,210,255' : '255,255,255' });
    }
    return out;
  }
  function montagnes(x, g, k) {
    var W = g.W, axe = g.axe, fw = Math.min(0.98, g.xs / W), b = k ? [3, 9] : [7, 17], pts = [];
    for (var px = -4; px <= W + 4; px += 3) pts.push(px, axe - (b[0] + b[1] * Math.pow(hauteur(k, px / 620 + (k ? 2.7 : 0.3)), 1.6)));
    x.beginPath(); x.moveTo(-4, axe + 2);
    for (var i = 0; i < pts.length; i += 2) x.lineTo(pts[i], pts[i + 1]);
    x.lineTo(W + 4, axe + 2); x.closePath();
    var gr = x.createLinearGradient(0, 0, W, 0);
    if (k) { gr.addColorStop(0, '#090b27'); gr.addColorStop(Math.max(0.1, fw - 0.22), '#0e0f30'); gr.addColorStop(fw, '#261c3d'); gr.addColorStop(1, '#33243f'); }
    else { gr.addColorStop(0, '#171b4a'); gr.addColorStop(Math.max(0.1, fw - 0.25), '#20235a'); gr.addColorStop(fw, '#5a4676'); gr.addColorStop(1, '#6c5076'); }
    x.globalAlpha = 1; x.fillStyle = gr; x.fill();
    // l'aube allume les crêtes près du soleil
    var lg = x.createRadialGradient(g.xs, axe, 0, g.xs, axe, Math.max(120, W * 0.34));
    lg.addColorStop(0, 'rgba(255,206,150,' + (k ? 0.45 : 0.7) + ')'); lg.addColorStop(1, 'rgba(255,206,150,0)');
    x.beginPath();
    for (i = 0; i < pts.length; i += 2) { if (i) x.lineTo(pts[i], pts[i + 1]); else x.moveTo(pts[i], pts[i + 1]); }
    x.strokeStyle = lg; x.lineWidth = k ? 0.8 : 1.1; x.stroke();
  }
  function fondPeint(g) {
    var W = g.W, H = g.H, axe = g.axe, xs = g.xs, fw = Math.min(0.97, xs / W), r = hasard(11);
    var f = document.createElement('canvas'); f.width = cv.width; f.height = cv.height;
    var x = f.getContext('2d'); x.setTransform(DPR, 0, 0, DPR, 0, 0);
    // 1. de la nuit profonde à l'aube, plus sombre au zénith
    var gh = x.createLinearGradient(0, 0, W, 0);
    gh.addColorStop(0, '#060920'); gh.addColorStop(Math.max(0.06, fw - 0.5), '#0b1033'); gh.addColorStop(Math.max(0.14, fw - 0.27), '#171f58');
    gh.addColorStop(Math.max(0.22, fw - 0.11), '#383a7d'); gh.addColorStop(Math.max(0.28, fw - 0.03), '#7c5f90'); gh.addColorStop(Math.min(0.99, fw + 0.04), '#d79a86'); gh.addColorStop(1, '#efbf90');
    x.fillStyle = gh; x.fillRect(0, 0, W, axe + 1);
    var gv = x.createLinearGradient(0, 0, 0, axe);
    gv.addColorStop(0, 'rgba(3,4,18,.55)'); gv.addColorStop(0.6, 'rgba(3,4,18,.08)'); gv.addColorStop(1, 'rgba(3,4,18,0)');
    x.fillStyle = gv; x.fillRect(0, 0, W, axe + 1);
    // 2. la voie lactée, du côté de la nuit
    if (lacte.complete && lacte.naturalWidth) {
      var v = document.createElement('canvas'); v.width = f.width; v.height = f.height;
      var y = v.getContext('2d'); y.setTransform(DPR, 0, 0, DPR, 0, 0);
      y.drawImage(lacte, -W * 0.03, -axe * 0.08, Math.max(W * 0.72, xs * 1.02), axe * 1.12);
      y.globalCompositeOperation = 'destination-in';
      var m = y.createLinearGradient(0, 0, W, 0);
      m.addColorStop(0, 'rgba(0,0,0,.95)'); m.addColorStop(Math.max(0.2, fw - 0.36), 'rgba(0,0,0,.8)'); m.addColorStop(Math.max(0.3, fw - 0.1), 'rgba(0,0,0,0)'); m.addColorStop(1, 'rgba(0,0,0,0)');
      y.fillStyle = m; y.fillRect(0, 0, W, H);
      x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'screen'; x.globalAlpha = 0.62; x.drawImage(v, 0, 0); x.restore();
    }
    // 3. l'aube autour du soleil, l'horizon qui s'éclaire
    var ra = x.createRadialGradient(xs, axe, 0, xs, axe, Math.max(W * 0.45, 190));
    ra.addColorStop(0, 'rgba(255,218,156,.8)'); ra.addColorStop(0.16, 'rgba(252,172,128,.45)'); ra.addColorStop(0.48, 'rgba(196,120,164,.17)'); ra.addColorStop(1, 'rgba(120,90,170,0)');
    x.fillStyle = ra; x.fillRect(0, 0, W, axe + 1);
    var gb = x.createLinearGradient(0, axe - 56, 0, axe);
    gb.addColorStop(0, 'rgba(140,120,220,0)'); gb.addColorStop(1, 'rgba(150,132,226,.2)');
    x.fillStyle = gb; x.fillRect(0, axe - 56, W, 56);
    // 4. longs nuages roses éclairés par dessous, près de l'aube
    for (var i = 0; i < 5; i++) {
      var cx = xs - W * (0.05 + 0.09 * i) + (r() - 0.5) * 40, cy = axe * (0.28 + 0.12 * i) + (r() - 0.5) * 10, rw = 50 + r() * 70, rh = 2.6 + r() * 3.4;
      var proche = Math.max(0, 1 - Math.abs(cx - xs) / (W * 0.5));
      x.save(); x.translate(cx, cy); x.scale(rw / rh, 1);
      var nu = x.createRadialGradient(0, 0, 0, 0, 0, rh);
      nu.addColorStop(0, 'rgba(255,' + Math.round(176 + 30 * proche) + ',' + Math.round(170 - 20 * proche) + ',' + (0.12 + 0.3 * proche).toFixed(2) + ')');
      nu.addColorStop(1, 'rgba(255,180,170,0)');
      x.fillStyle = nu; x.fillRect(-rh, -rh, 2 * rh, 2 * rh); x.restore();
    }
    // 5. montagnes au loin (deux plans), puis le sol
    montagnes(x, g, 0); montagnes(x, g, 1);
    var gs = x.createLinearGradient(0, axe, 0, H);
    gs.addColorStop(0, '#0b0c2a'); gs.addColorStop(1, '#04051a');
    x.globalAlpha = 1; x.fillStyle = gs; x.fillRect(0, axe, W, H - axe);
    var rf = x.createRadialGradient(xs, axe, 0, xs, axe, W * 0.3);
    rf.addColorStop(0, 'rgba(255,196,140,.22)'); rf.addColorStop(1, 'rgba(255,196,140,0)');
    x.fillStyle = rf; x.fillRect(0, axe, W, H - axe);
    return f;
  }

  // ───────────── ce qui bouge : étoiles, étoile filante, lueur sur la vague ─────────────
  function eclat(x, px, py, s, a, rgb) {
    if (a <= 0.01) return;
    x.globalAlpha = Math.min(1, a); x.fillStyle = 'rgb(' + rgb + ')';
    x.beginPath(); x.moveTo(px, py - s); x.quadraticCurveTo(px, py, px + s, py); x.quadraticCurveTo(px, py, px, py + s);
    x.quadraticCurveTo(px, py, px - s, py); x.quadraticCurveTo(px, py, px, py - s); x.fill();
  }
  function peint(ts) {
    if (!G || !cv.width) return;
    if (!fond) fond = fondPeint(G);
    var t = ts / 1000;
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    c.drawImage(fond, 0, 0);
    c.setTransform(DPR, 0, 0, DPR, 0, 0); c.globalCompositeOperation = 'lighter';
    for (var i = 0; i < etoiles.length; i++) {
      var s = etoiles[i], a = s.a * (reduit ? 0.8 : 0.5 + 0.5 * Math.sin(t * s.f + s.p));
      if (s.gros) { tache(c, s.c, s.x, s.y, s.r * 9, a * 0.55); eclat(c, s.x, s.y, s.r * 3.4, a * 0.7, s.c); }
      c.globalAlpha = a; c.fillStyle = 'rgb(' + s.c + ')';
      c.beginPath(); c.arc(s.x, s.y, s.r, 0, TAU); c.fill();
    }
    if (!reduit) {   // une étoile filante de temps en temps, du côté de la nuit
      if (!prochaine) prochaine = t + 3 + R() * 5;
      if (!filante && t > prochaine && G.xs > 160) {
        var g = R() < 0.5 ? 1 : -1;
        filante = { x: 40 + R() * Math.max(60, G.xs - 140), y: 8 + R() * G.axe * 0.3, vx: g * (150 + R() * 80), vy: 55 + R() * 35, t: t, d: 0.85 + R() * 0.4 };
        prochaine = t + 8 + R() * 10;
      }
      if (filante) {
        var q = (t - filante.t) / filante.d;
        if (q >= 1) filante = null;
        else {
          var hx = filante.x + filante.vx * q * filante.d, hy = filante.y + filante.vy * q * filante.d, al = Math.sin(Math.PI * q);
          var lg = c.createLinearGradient(hx, hy, hx - filante.vx * 0.28, hy - filante.vy * 0.28);
          lg.addColorStop(0, 'rgba(255,250,235,' + (0.9 * al).toFixed(3) + ')'); lg.addColorStop(1, 'rgba(200,210,255,0)');
          c.globalAlpha = 1; c.strokeStyle = lg; c.lineWidth = 1.3; c.lineCap = 'round';
          c.beginPath(); c.moveTo(hx, hy); c.lineTo(hx - filante.vx * 0.28, hy - filante.vy * 0.28); c.stroke();
          tache(c, '255,250,235', hx, hy, 9, al);
        }
      }
    }
    c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    if (pouls && L) {   // la lueur suit la vague en 10 s, puis repart
      var u = ((ts - t0) / 10000) % 1;
      if (ts < t0 || u < 0) pouls.setAttribute('opacity', '0');
      else {
        var p = chemin.getPointAtLength(L * u);
        pouls.setAttribute('transform', 'translate(' + p.x.toFixed(1) + ' ' + p.y.toFixed(1) + ')');
        pouls.setAttribute('opacity', (Math.sin(Math.PI * u) * 0.95).toFixed(3));
      }
    }
  }

  // ───────────── seulement quand la frise est visible ─────────────
  var vu = true, montre = !document.hidden, raf = 0, dernier = 0;
  function boucle(ts) {
    raf = 0;
    if (!(vu && montre) || reduit) return;
    if (ts - dernier > 32) { dernier = ts; peint(ts); }
    raf = requestAnimationFrame(boucle);
  }
  function reveil() { if (!reduit && !raf && vu && montre) raf = requestAnimationFrame(boucle); }
  if ('IntersectionObserver' in window) {
    vu = false;
    new IntersectionObserver(function (es) {
      vu = es[es.length - 1].isIntersecting;
      if (vu && !entre) { entre = true; trace(); }
      reveil();
    }, { rootMargin: '40px' }).observe(nuit);
  } else entre = true;
  document.addEventListener('visibilitychange', function () { montre = !document.hidden; reveil(); });
  new MutationObserver(habille).observe(nuit, { childList: true });
  habille();
  reveil();
})();
