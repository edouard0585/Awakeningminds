/* MeditaDream · bruit blanc et sons relaxants : animations (11-12-2026). Chargé après commun.js et sons.js, sans rien
   changer à leur fonctionnement (lecture, mélanges, minuterie, partage, clavier).
   1. Écoute : un analyseur Web Audio est branché en dérivation sur tout ce qui part vers les haut-parleurs (il ne touche
      pas au son). Sans lui (navigateur ancien), le mouvement suit seulement les volumes choisis.
   2. Visualiseur : des fils de soie dorés derrière l'état de la console, qui suivent le spectre réel ; halo du gong.
   3. Tuiles : chaque son qui joue a son petit monde, derrière son image (pluie, vagues, ruisseau, feuilles, oiseaux,
      lucioles, braises, ondes du bol, éclats des carillons, cordes, mandala, aurore, lumière dorée, neige, brume, fumée).
   Tout s'arrête quand l'onglet est caché, quand l'outil sort de l'écran ou quand rien ne joue ; rien ne bouge si le
   système demande des animations réduites (MDO.reduit). */
(function () {
  'use strict';
  var root = document.querySelector('.so'); if (!root) return;
  var M = window.MDO || {};
  var reduit = !!M.reduit || !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (reduit) return;   // les tuiles gardent leur lueur fixe (CSS)
  var DPR = Math.min(2, window.devicePixelRatio || 1);
  var R = Math.random, TAU = Math.PI * 2;

  // ───────────── 1. écoute ─────────────
  var AN = null, FREQ = null;
  (function () {
    var P = window.AudioNode && window.AudioNode.prototype, Dst = window.AudioDestinationNode;
    if (!P || !Dst || !P.connect || P.connect.mdoEcoute) return;
    var orig = P.connect;
    var f = function (d) {
      var r = orig.apply(this, arguments);
      if (d instanceof Dst) {
        try {
          if (!AN || AN.context !== d.context) {
            AN = d.context.createAnalyser(); AN.fftSize = 512; AN.smoothingTimeConstant = 0.8;
            AN.minDecibels = -92; AN.maxDecibels = -22;
            FREQ = new Uint8Array(AN.frequencyBinCount);
          }
          orig.call(this, AN, arguments[1] || 0);
        } catch (e) {}
      }
      return r;
    };
    f.mdoEcoute = true;
    try { P.connect = f; } catch (e) {}
  })();
  var NB = 24, bandes = new Float32Array(NB), niv = 0, pic = 0.12, muet = 0;
  function ecoute(dt, t) {
    var tot = 0, i;
    if (AN && FREQ) {
      AN.getByteFrequencyData(FREQ);
      var n = FREQ.length * 0.72;
      for (i = 0; i < NB; i++) {
        var a = 1 + Math.floor(Math.pow(i / NB, 1.7) * n), b = 1 + Math.floor(Math.pow((i + 1) / NB, 1.7) * n), m = 0, j;
        if (b <= a) b = a + 1;
        for (j = a; j < b; j++) m += FREQ[j];
        m /= (b - a) * 255;
        bandes[i] += (m - bandes[i]) * 0.3; tot += m;
      }
      tot /= NB;
      muet = tot < 0.004 ? muet + dt : 0;
    }
    if (!AN || muet > 1.5) {   // pas d'analyseur (ou rien n'y arrive) : un souffle qui suit les volumes
      tot = 0;
      for (var id in fx) tot += fx[id].niv * fx[id].vie;
      tot = Math.min(1, tot) * (0.32 + 0.1 * Math.sin(t * 1.3) + 0.06 * Math.sin(t * 3.7));
      for (i = 0; i < NB; i++) bandes[i] += (tot * (0.75 + 0.25 * Math.sin(t * 1.9 + i * 0.7)) - bandes[i]) * 0.08;
    }
    pic = Math.max(tot, pic - dt * 0.05, 0.12);   // le visuel reste vivant à faible volume, sans s'emballer
    niv += (Math.min(1.15, tot / pic) - niv) * Math.min(1, dt * 6);
  }

  // ───────────── outils de dessin ─────────────
  var lueurs = {};
  function lueur(rgb) {   // petite tache de lumière (pré-dessinée une fois par couleur)
    if (lueurs[rgb]) return lueurs[rgb];
    var s = document.createElement('canvas'); s.width = s.height = 48;
    var c = s.getContext('2d'), g = c.createRadialGradient(24, 24, 0, 24, 24, 24);
    g.addColorStop(0, 'rgba(' + rgb + ',1)'); g.addColorStop(0.22, 'rgba(' + rgb + ',.55)'); g.addColorStop(1, 'rgba(' + rgb + ',0)');
    c.fillStyle = g; c.fillRect(0, 0, 48, 48);
    return (lueurs[rgb] = s);
  }
  function tache(c, rgb, x, y, d, a) { if (a <= 0.004) return; c.globalAlpha = Math.min(1, a); c.drawImage(lueur(rgb), x - d / 2, y - d / 2, d, d); }
  function naissances(e, taux, dt, f) {
    e.acc += taux * dt;
    while (e.acc >= 1) { e.acc -= 1; if (e.p.length < 90) e.p.push(f()); }
  }
  function eclat(c, x, y, s, a, rgb) {   // étoile à quatre branches
    if (a <= 0.01) return;
    c.globalAlpha = Math.min(1, a); c.fillStyle = 'rgb(' + rgb + ')';
    c.beginPath(); c.moveTo(x, y - s); c.quadraticCurveTo(x, y, x + s, y); c.quadraticCurveTo(x, y, x, y + s);
    c.quadraticCurveTo(x, y, x - s, y); c.quadraticCurveTo(x, y, x, y - s); c.fill();
    tache(c, rgb, x, y, s * 3.2, a * 0.5);
  }
  function oublie(e, f) { for (var i = e.p.length - 1; i >= 0; i--) if (f(e.p[i])) e.p.splice(i, 1); }

  // ───────────── 3. les petits mondes des tuiles ─────────────
  // pas(e, dt, t, I) fait vivre, dessine(e, c, t, I) peint ; I = intensité (volume de la tuile × son réel)
  var MONDES = {
    pluie: {
      pas: function (e, dt, t, I) {
        naissances(e, 34 * I, dt, function () { return { x: R() * (e.w + 24), y: -6 - R() * 12, v: 150 + R() * 90, l: 6 + R() * 7, a: 0.28 + R() * 0.45, s: 0 }; });
        var sol = e.cy + 25;
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i];
          if (!p.s) { p.x -= p.v * 0.1 * dt; p.y += p.v * dt; if (p.y > sol + p.l * 0.6) { p.s = 1; p.vie = 0; p.y = sol + R() * 9; } }
          else p.vie += dt;
        }
        oublie(e, function (p) { return p.s && p.vie > 0.42; });
      },
      dessine: function (e, c) {
        c.lineCap = 'round';
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i];
          if (!p.s) {
            c.globalAlpha = p.a; c.strokeStyle = '#d6e8ff'; c.lineWidth = 1;
            c.beginPath(); c.moveTo(p.x, p.y); c.lineTo(p.x + p.l * 0.1, p.y - p.l); c.stroke();
          } else {
            var q = 1 - p.vie / 0.42, r = 1.5 + p.vie * 15;
            c.globalAlpha = 0.5 * q; c.strokeStyle = '#d6e8ff'; c.lineWidth = 0.8;
            c.beginPath(); c.ellipse(p.x, p.y, r, r * 0.28, 0, 0, TAU); c.stroke();
            if (p.vie < 0.2) { c.fillStyle = '#eaf3ff'; c.globalAlpha = 0.7 * q; c.fillRect(p.x - 3 - p.vie * 12, p.y - 2 - p.vie * 22 + p.vie * p.vie * 90, 1, 1); c.fillRect(p.x + 2 + p.vie * 12, p.y - 2 - p.vie * 18 + p.vie * p.vie * 90, 1, 1); }
          }
        }
      }
    },
    ocean: {
      dessine: function (e, c, t, I) {
        var houle = 0.75 + 0.25 * Math.sin(t * 0.55) + 0.25 * (niv - 0.5);
        for (var k = 2; k >= 0; k--) {
          var y0 = e.cy + 10 + k * 7, amp = (2 + 3.2 * I) * (1 - k * 0.22) * houle, sp = 0.9 + k * 0.35;
          c.beginPath(); c.moveTo(0, e.h);
          var pts = [];
          for (var x = 0; x <= e.w + 4; x += 4) {
            var y = y0 - amp * (Math.sin(x * 0.075 + t * sp + k * 2.1) + 0.45 * Math.sin(x * 0.19 - t * (sp * 0.7) + k));
            pts.push(x, y); c.lineTo(x, y);
          }
          c.lineTo(e.w, e.h); c.closePath();
          var g = c.createLinearGradient(0, y0 - amp * 1.5, 0, y0 + 26);
          g.addColorStop(0, 'rgba(' + (k ? '70,150,190' : '110,190,220') + ',' + (0.42 - k * 0.1) + ')'); g.addColorStop(1, 'rgba(20,50,90,0)');
          c.globalAlpha = 1; c.fillStyle = g; c.fill();
          c.beginPath();
          for (var j = 0; j < pts.length; j += 2) { if (j) c.lineTo(pts[j], pts[j + 1]); else c.moveTo(pts[j], pts[j + 1]); }
          c.strokeStyle = 'rgba(235,250,255,' + (0.55 - k * 0.15) + ')'; c.lineWidth = k ? 0.8 : 1.2; c.stroke();
          if (!k) for (j = 0; j < pts.length - 2; j += 2) {   // écume sur les crêtes
            if (pts[j + 1] < y0 - amp * 1.05) tache(c, '240,252,255', pts[j], pts[j + 1] + 0.5, 6, 0.4 + 0.25 * Math.sin(t * 5 + j));
          }
          if (k === 1) for (j = 0; j < 7; j++) {   // reflets de lune qui scintillent entre les vagues
            var sx = ((j * 0.141 + 0.07) % 1) * e.w, sy = y0 + 6 + (j % 3) * 4, sa = Math.pow(Math.max(0, Math.sin(t * 2.3 + j * 1.7)), 3);
            eclat(c, sx, sy, 1.8, sa * 0.9, '235,248,255');
          }
        }
      }
    },
    riviere: {
      pas: function (e, dt, t, I) {
        naissances(e, 9 * I, dt, function () { return { x: -26, y: e.cy + 14 + R() * 22, v: 28 + R() * 34, l: 8 + R() * 16, a: 0.25 + R() * 0.35, f: R() * TAU }; });
        for (var i = 0; i < e.p.length; i++) e.p[i].x += e.p[i].v * dt;
        oublie(e, function (p) { return p.x > e.w + 30; });
      },
      dessine: function (e, c, t) {
        c.lineCap = 'round';
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], y = p.y + Math.sin(t * 2 + p.f + p.x * 0.05) * 1.2;
          var g = c.createLinearGradient(p.x, 0, p.x + p.l, 0);
          g.addColorStop(0, 'rgba(190,235,255,0)'); g.addColorStop(0.5, 'rgba(210,242,255,' + p.a + ')'); g.addColorStop(1, 'rgba(190,235,255,0)');
          c.globalAlpha = 1; c.strokeStyle = g; c.lineWidth = 1.2;
          c.beginPath(); c.moveTo(p.x, y); c.quadraticCurveTo(p.x + p.l / 2, y - 1.5, p.x + p.l, y); c.stroke();
          eclat(c, p.x + p.l * 0.6, y - 1, 1.6, p.a * Math.max(0, Math.sin(t * 4 + p.f * 3)) * 0.9, '235,250,255');
        }
      }
    },
    foret: {
      pas: function (e, dt, t, I) {
        naissances(e, 1.6 * I, dt, function () { return { x0: R() * e.w, y: -8, v: 11 + R() * 12, f: R() * TAU, b: 6 + R() * 10, r: R() * TAU, vr: (R() - 0.5) * 3, s: 2.6 + R() * 2, c: R() < 0.3 ? '214,196,110' : (R() < 0.5 ? '120,180,90' : '150,200,110') }; });
        for (var i = 0; i < e.p.length; i++) { var p = e.p[i]; p.y += p.v * dt; p.r += p.vr * dt + Math.sin(t * 1.4 + p.f) * 0.02; }
        oublie(e, function (p) { return p.y > e.cy + 40; });
      },
      dessine: function (e, c, t, I) {
        var a = 0.06 + 0.03 * Math.sin(t * 0.45);   // rais de lumière à travers les feuillages
        c.globalAlpha = a * (0.6 + I * 0.6); c.fillStyle = '#fff1c4';
        c.beginPath(); c.moveTo(e.w * 0.18, 0); c.lineTo(e.w * 0.34, 0); c.lineTo(e.w * 0.62, e.h); c.lineTo(e.w * 0.38, e.h); c.fill();
        c.globalAlpha = a * 0.7 * (0.6 + I * 0.6);
        c.beginPath(); c.moveTo(e.w * 0.52, 0); c.lineTo(e.w * 0.6, 0); c.lineTo(e.w * 0.86, e.h); c.lineTo(e.w * 0.74, e.h); c.fill();
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], x = p.x0 + Math.sin(t * 1.2 + p.f) * p.b, q = Math.min(1, (e.cy + 40 - p.y) / 18);
          c.save(); c.translate(x, p.y); c.rotate(p.r + Math.sin(t * 1.2 + p.f) * 0.6);
          c.globalAlpha = 0.85 * q; c.fillStyle = 'rgb(' + p.c + ')';
          c.beginPath(); c.moveTo(-p.s, 0); c.quadraticCurveTo(0, -p.s * 0.75, p.s, 0); c.quadraticCurveTo(0, p.s * 0.75, -p.s, 0); c.fill();
          c.strokeStyle = 'rgba(60,90,40,.6)'; c.lineWidth = 0.5; c.beginPath(); c.moveTo(-p.s, 0); c.lineTo(p.s, 0); c.stroke();
          c.restore();
        }
      }
    },
    oiseaux: {
      pas: function (e, dt, t, I) {
        naissances(e, 0.32 + 0.3 * I, dt, function () { var g = R() < 0.5; return { x: g ? -12 : e.w + 12, d: g ? 1 : -1, y: 9 + R() * 22, v: 20 + R() * 14, f: R() * TAU, s: 0.75 + R() * 0.45, o: 0 }; });
        naissances(e.m || (e.m = { acc: 0, p: [] }), 3 * I, dt, function () { return { x: R() * e.w, y: e.cy + 20 + R() * 14, v: 4 + R() * 6, f: R() * TAU, vie: 0 }; });
        for (var i = 0; i < e.p.length; i++) { var p = e.p[i]; p.x += p.v * p.d * dt; p.y += Math.sin(t * 0.9 + p.f) * 3 * dt; }
        oublie(e, function (p) { return p.x < -20 || p.x > e.w + 20; });
        for (i = 0; i < e.m.p.length; i++) { e.m.p[i].y -= e.m.p[i].v * dt; e.m.p[i].vie += dt; }
        oublie(e.m, function (p) { return p.vie > 4; });
      },
      dessine: function (e, c, t) {
        c.lineCap = 'round'; c.lineJoin = 'round';
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], w = 6 * p.s, b = Math.sin(t * 9 + p.f) * 3.2 * p.s;
          c.globalAlpha = 0.8; c.strokeStyle = '#ffeccb'; c.lineWidth = 1.3;
          c.beginPath(); c.moveTo(p.x - w, p.y - b); c.quadraticCurveTo(p.x - w * 0.45, p.y - b * 0.2 - 2 * p.s, p.x, p.y);
          c.quadraticCurveTo(p.x + w * 0.45, p.y - b * 0.2 - 2 * p.s, p.x + w, p.y - b); c.stroke();
        }
        for (i = 0; i < e.m.p.length; i++) { var m = e.m.p[i]; tache(c, '255,226,160', m.x + Math.sin(t + m.f) * 4, m.y, 6, 0.5 * Math.sin(Math.PI * m.vie / 4)); }
      }
    },
    nuit: {
      pas: function (e, dt, t, I) {
        if (!e.p.length) for (var k = 0; k < 12; k++) e.p.push({ x: R() * e.w, y: 12 + R() * 70, vx: 0, vy: 0, f: R() * TAU, r: 0.7 + R() * 0.8 });
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i];
          p.vx += (R() - 0.5) * 40 * dt - (p.x - e.w / 2) * 0.12 * dt; p.vy += (R() - 0.5) * 40 * dt - (p.y - e.cy) * 0.18 * dt;
          p.vx *= 0.985; p.vy *= 0.985; p.x += p.vx * dt * (0.5 + I); p.y += p.vy * dt * (0.5 + I);
        }
      },
      dessine: function (e, c, t, I) {
        for (var s = 0; s < 6; s++) {   // quelques étoiles tout en haut
          var sx = (s * 0.17 + 0.08) * e.w, sy = 5 + (s * 37 % 17);
          tache(c, '235,240,255', sx, sy, 4, 0.35 + 0.35 * Math.sin(t * 1.5 + s * 2));
        }
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], a = Math.pow(Math.max(0, Math.sin(t * 1.6 + p.f)), 2) * (0.55 + 0.45 * I);
          tache(c, '200,255,120', p.x, p.y, 20 * p.r, a * 0.75);
          tache(c, '250,255,215', p.x, p.y, 5.5, Math.min(1, a * 1.3));
        }
      }
    },
    feu: {
      pas: function (e, dt, t, I) {
        naissances(e, 22 * I + 5 * niv, dt, function () { return { x: e.cx + (R() - 0.5) * 28, y: e.cy + 4 + R() * 6, vx: (R() - 0.5) * 12, vy: -(26 + R() * 40), vie: 0, d: 1.1 + R() * 1.4, s: 0.7 + R() * 1.3, f: R() * TAU }; });
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i]; p.vie += dt; p.vx += Math.sin(t * 3 + p.f) * 18 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy *= 0.995;
        }
        oublie(e, function (p) { return p.vie > p.d; });
      },
      dessine: function (e, c, t, I) {
        var fl = 0.55 + 0.25 * Math.sin(t * 7.3) * Math.sin(t * 3.1) + 0.2 * niv;   // lueur qui vacille
        tache(c, '255,140,50', e.cx, e.cy + 8, 78, 0.3 * fl * (0.5 + I));
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], q = p.vie / p.d, col = q < 0.35 ? '255,236,170' : q < 0.7 ? '255,166,72' : '220,80,40';
          tache(c, col, p.x, p.y, p.s * 9, (1 - q) * 0.75);
          c.globalAlpha = (1 - q) * 0.95; c.fillStyle = 'rgb(' + col + ')'; c.fillRect(p.x - p.s / 2, p.y - p.s / 2, p.s, p.s);
        }
      }
    },
    bols: {
      pas: function (e, dt, t, I) {
        naissances(e, 0.5 + 0.45 * I, dt, function () { return { vie: 0, d: 2.8 }; });
        for (var i = 0; i < e.p.length; i++) e.p[i].vie += dt;
        oublie(e, function (p) { return p.vie > p.d; });
      },
      dessine: function (e, c, t, I) {
        c.lineWidth = 1.1;
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], q = p.vie / p.d, r = 20 + q * 34;
          c.globalAlpha = Math.sin(Math.PI * Math.min(1, q * 1.4)) * (1 - q) * 0.8; c.strokeStyle = '#ffd9e6';
          c.beginPath(); c.ellipse(e.cx, e.cy + 10, r, r * 0.36, 0, 0, TAU); c.stroke();
        }
        for (var s = 0; s < 3; s++) eclat(c, e.cx + Math.sin(t * 0.7 + s * 2.1) * 24, e.cy - 22 + s * 5, 2, Math.max(0, Math.sin(t * 1.9 + s * 2.4)) * 0.8 * I, '255,236,244');
      }
    },
    carillons: {
      pas: function (e, dt, t, I) {
        naissances(e, 2.6 * I + niv, dt, function () { return { x: e.cx + (R() - 0.5) * 76, y: e.cy + (R() - 0.65) * 64, vie: 0, d: 0.9 + R() * 0.8, s: 2 + R() * 2.6 }; });
        for (var i = 0; i < e.p.length; i++) e.p[i].vie += dt;
        oublie(e, function (p) { return p.vie > p.d; });
      },
      dessine: function (e, c) {
        for (var i = 0; i < e.p.length; i++) { var p = e.p[i]; eclat(c, p.x, p.y, p.s, Math.sin(Math.PI * p.vie / p.d), '255,230,160'); }
      }
    },
    monocorde: {
      dessine: function (e, c, t, I) {
        c.lineWidth = 0.9;
        for (var k = 0; k < 5; k++) {
          var y0 = e.cy - 18 + k * 9, A = (0.8 + 2.6 * I) * (0.6 + 0.4 * niv) * (1 - Math.abs(k - 2) * 0.15), m = 1 + (k % 3), om = 9 + k * 2.3;
          c.strokeStyle = k % 2 ? '#e9c27a' : '#ffe3a8';
          c.beginPath();
          for (var x = 4; x <= e.w - 4; x += 4) {
            var y = y0 + A * Math.sin(Math.PI * (x - 4) / (e.w - 8) * m) * Math.sin(t * om + k);
            if (x === 4) c.moveTo(x, y); else c.lineTo(x, y);
          }
          c.globalAlpha = 0.07 + 0.05 * I; c.lineWidth = 5; c.stroke();   // halo de la corde qui vibre
          c.globalAlpha = 0.3 + 0.2 * I; c.lineWidth = 0.9; c.stroke();
        }
      }
    },
    aum: {
      pas: function (e, dt, t, I) {
        naissances(e, 0.42 + 0.3 * I, dt, function () { return { vie: 0, d: 3.4, r0: R() * TAU }; });
        for (var i = 0; i < e.p.length; i++) e.p[i].vie += dt;
        oublie(e, function (p) { return p.vie > p.d; });
      },
      dessine: function (e, c, t) {
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], q = p.vie / p.d, r = 24 + q * 36, a = Math.sin(Math.PI * q) * 0.75;
          for (var k = 0; k < 16; k++) {
            var an = p.r0 + k * TAU / 16 + t * 0.15;
            tache(c, '255,200,120', e.cx + Math.cos(an) * r, e.cy + Math.sin(an) * r, 5, a);
          }
        }
      }
    },
    f432: {
      dessine: function (e, c, t, I) {
        for (var k = 0; k < 2; k++) {
          c.beginPath();
          for (var x = 0; x <= e.w; x += 4) {
            var y = e.cy - 4 + k * 10 + (5 + 4 * I) * Math.sin(x * 0.045 + t * (0.7 + k * 0.25) + k * 2) + 3 * Math.sin(x * 0.11 - t * 0.5);
            if (x) c.lineTo(x, y); else c.moveTo(x, y);
          }
          var col = k ? '190,160,255' : '130,235,210';
          c.globalAlpha = 0.09 + 0.05 * I; c.strokeStyle = 'rgb(' + col + ')'; c.lineWidth = 9; c.stroke();
          c.globalAlpha = 0.32 + 0.12 * I; c.lineWidth = 1.1; c.stroke();
        }
      }
    },
    f528: {
      pas: function (e, dt, t, I) {
        naissances(e, 5 + 5 * I, dt, function () { return { x: e.cx + (R() - 0.5) * 44, y: e.cy + 16, v: 9 + R() * 14, vie: 0, d: 2.4 + R() * 1.6, f: R() * TAU }; });
        for (var i = 0; i < e.p.length; i++) { var p = e.p[i]; p.vie += dt; p.y -= p.v * dt; }
        oublie(e, function (p) { return p.vie > p.d; });
      },
      dessine: function (e, c, t, I) {
        tache(c, '255,214,120', e.cx, e.cy + 6, 70, (0.14 + 0.08 * Math.sin(t * 0.9)) * (0.6 + I));
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], a = Math.sin(Math.PI * p.vie / p.d) * (0.6 + 0.4 * Math.sin(t * 6 + p.f));
          tache(c, '255,220,130', p.x + Math.sin(t * 1.3 + p.f) * 3, p.y, 7, a * 0.8);
        }
      }
    },
    blanc: {
      pas: function (e, dt, t, I) {
        naissances(e, 20 * I, dt, function () { return { x0: R() * e.w, y: -4, v: 13 + R() * 18, f: R() * TAU, b: 4 + R() * 9, s: 0.7 + R() * 1.3, a: 0.45 + R() * 0.5 }; });
        for (var i = 0; i < e.p.length; i++) e.p[i].y += e.p[i].v * dt;
        oublie(e, function (p) { return p.y > e.h; });
      },
      dessine: function (e, c, t) {
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], x = p.x0 + Math.sin(t * 1.1 + p.f) * p.b;
          if (p.s > 1.4) tache(c, '255,255,255', x, p.y, p.s * 5, p.a * 0.45);
          c.globalAlpha = p.a; c.fillStyle = '#fff'; c.beginPath(); c.arc(x, p.y, p.s * 0.6, 0, TAU); c.fill();
        }
      }
    },
    rose: {
      pas: function (e, dt, t, I) {
        if (!e.p.length) for (var k = 0; k < 6; k++) e.p.push({ x: R() * e.w, y: 14 + R() * 64, r: 26 + R() * 22, vx: (R() - 0.5) * 8, f: R() * TAU });
        for (var i = 0; i < e.p.length; i++) { var p = e.p[i]; p.x += p.vx * dt * (0.6 + I); if (p.x < -20) p.x = e.w + 20; if (p.x > e.w + 20) p.x = -20; }
        naissances(e.m || (e.m = { acc: 0, p: [] }), 1.8 * I, dt, function () { return { x: R() * e.w, y: 10 + R() * 70, vie: 0, d: 1.4, s: 1.6 + R() * 1.4 }; });
        for (i = 0; i < e.m.p.length; i++) e.m.p[i].vie += dt;
        oublie(e.m, function (p) { return p.vie > p.d; });
      },
      dessine: function (e, c, t, I) {
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i];
          tache(c, '255,165,200', p.x, p.y + Math.sin(t * 0.6 + p.f) * 4, p.r * (1 + 0.12 * Math.sin(t * 0.8 + p.f)), (0.16 + 0.07 * Math.sin(t * 0.7 + p.f)) * (0.6 + I));
        }
        for (i = 0; i < e.m.p.length; i++) { var m = e.m.p[i]; eclat(c, m.x, m.y, m.s, Math.sin(Math.PI * m.vie / m.d) * 0.8, '255,232,240'); }
      }
    },
    brun: {
      pas: function (e, dt, t, I) {
        naissances(e, 1.4 + 1.2 * I, dt, function () { return { x: e.cx + (R() - 0.5) * 34, y: e.cy + 30, v: 6 + R() * 7, vie: 0, d: 4.5 + R() * 2, f: R() * TAU }; });
        for (var i = 0; i < e.p.length; i++) { var p = e.p[i]; p.vie += dt; p.y -= p.v * dt; p.x += Math.sin(t * 0.7 + p.f) * 5 * dt; }
        oublie(e, function (p) { return p.vie > p.d; });
      },
      dessine: function (e, c, t, I) {
        tache(c, '230,150,70', e.cx, e.cy + 4, 66, (0.13 + 0.05 * Math.sin(t * 0.5)) * (0.6 + I));
        for (var i = 0; i < e.p.length; i++) {
          var p = e.p[i], q = p.vie / p.d;
          tache(c, '205,135,72', p.x, p.y, 16 + q * 30, Math.sin(Math.PI * q) * 0.22 * (0.6 + I));
        }
      }
    }
  };

  // ───────────── tuiles : un calque par son qui joue ─────────────
  var tuiles = {}, fx = {};
  Array.prototype.forEach.call(root.querySelectorAll('.so-t[data-s]'), function (t) { tuiles[t.getAttribute('data-s')] = t; });
  function mesure(e) {
    var r = e.t.getBoundingClientRect(), ic = e.t.querySelector('.so-ic'), ri = ic ? ic.getBoundingClientRect() : r;
    var w = Math.round(r.width), h = 104;
    if (w !== e.w) { e.w = w; e.h = h; e.cv.width = Math.round(w * DPR); e.cv.height = Math.round(h * DPR); }
    e.cx = ri.left - r.left + ri.width / 2; e.cy = ri.top - r.top + ri.height / 2;
  }
  function cree(id) {
    var t = tuiles[id], cv = document.createElement('canvas');
    cv.className = 'so-cv'; cv.setAttribute('aria-hidden', 'true');
    t.insertBefore(cv, t.firstChild);
    var e = { id: id, t: t, cv: cv, c: cv.getContext('2d'), w: 0, h: 104, p: [], acc: 0, vie: 0, niv: 0.6, m: null };
    mesure(e);
    return (fx[id] = e);
  }
  function retire(e) { if (e.cv.parentNode) e.cv.parentNode.removeChild(e.cv); delete fx[e.id]; }
  var aMesurer = false;
  function animeTuiles(t, dt) {
    var vit = false, joue = root.getAttribute('data-joue') === '1';
    for (var id in tuiles) {
      var on = joue && tuiles[id].classList.contains('on');
      if (on && !fx[id]) cree(id);
      var e = fx[id]; if (!e) continue;
      if (aMesurer) mesure(e);
      e.vie += ((on ? 1 : 0) - e.vie) * Math.min(1, dt * (on ? 1.6 : 2.4));
      var nv = parseFloat(tuiles[id].style.getPropertyValue('--niv'));
      if (!isNaN(nv) && nv > 0) e.niv = nv;
      if (!on && e.vie < 0.02) { retire(e); continue; }
      var I = Math.min(1.2, (0.35 + 0.65 * e.niv) * (0.75 + 0.45 * niv)), Mo = MONDES[id] || {};
      if (Mo.pas) Mo.pas(e, dt * (on ? 1 : 0.6), t, I * e.vie);
      var c = e.c;
      c.setTransform(DPR, 0, 0, DPR, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
      c.clearRect(0, 0, e.w, e.h);
      c.globalCompositeOperation = /^(nuit|feu|f528|aum|carillons|monocorde|f432)$/.test(id) ? 'lighter' : 'source-over';
      if (Mo.dessine) Mo.dessine(e, c, t, I);
      if (e.vie < 0.999) {   // apparition et disparition en fondu
        c.globalCompositeOperation = 'destination-in'; c.globalAlpha = 1; c.fillStyle = 'rgba(0,0,0,' + e.vie.toFixed(3) + ')'; c.fillRect(0, 0, e.w, e.h);
      }
      c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
      vit = true;
    }
    aMesurer = false;
    return vit;
  }

  // ───────────── 2. visualiseur de la console ─────────────
  var con = root.querySelector('.so-console'), gong = root.querySelector('.so-play'), etat = root.querySelector('.so-etat'), vol = root.querySelector('.so-maitre');
  var V = null, FILS = ['243,217,164', '110,200,230', '255,240,210', '160,190,255', '236,196,130'];
  function prepareVisu() {
    if (V || !con || !gong || !etat) return V;
    var cv = document.createElement('canvas'); cv.className = 'so-vis'; cv.setAttribute('aria-hidden', 'true');
    con.insertBefore(cv, con.firstChild);
    V = { cv: cv, c: cv.getContext('2d'), w: 0, h: 0, en: 0 };
    mesureVisu();
    return V;
  }
  function mesureVisu() {
    var r = con.getBoundingClientRect(), w = Math.round(r.width), h = Math.round(r.height);
    if (w !== V.w || h !== V.h) { V.w = w; V.h = h; V.cv.width = Math.round(w * DPR); V.cv.height = Math.round(h * DPR); }
    var p = gong.getBoundingClientRect(), m = vol ? vol.getBoundingClientRect() : null;
    V.px = p.left - r.left + p.width / 2; V.py = p.top - r.top + p.height / 2; V.pr = p.width / 2;
    // les fils passent à droite des textes de l'état (jamais dessous), jusqu'au volume général s'il est sur la même ligne
    var st = etat.querySelector('.so-st'), ts = texte(st), droite = ts.right;
    Array.prototype.forEach.call(etat.children, function (n) { if (!n.hidden) droite = Math.max(droite, texte(n).right); });
    V.y = (ts.top + ts.bottom) / 2 - r.top;
    V.x0 = droite - r.left + 22;
    V.x1 = m && m.width && m.top < ts.bottom + 20 && m.bottom > ts.top - 20 ? m.left - r.left - 18 : w - 18;
    V.amp = Math.max(8, Math.min(20, V.y - 8, h - V.y - 8));
    if (V.x1 - V.x0 < 70) {
      // console étroite (téléphone) : les fils passent à droite de « Volume général », au-dessus de sa réglette
      var lab = vol ? vol.querySelector('span') : null, lb = lab ? texte(lab) : null;
      if (lb && lb.width && w - 18 - (lb.right - r.left + 18) >= 80) {
        V.x0 = lb.right - r.left + 18; V.x1 = w - 18; V.y = (lb.top + lb.bottom) / 2 - r.top; V.amp = 7;
      } else {   // sinon, un fin ruban le long du bas de la console
        V.x0 = p.right - r.left + 10; V.x1 = w - 18; V.y = h - 8; V.amp = 4;
      }
    }
  }
  function texte(n) {   // boîte du texte lui-même (pas de toute la colonne)
    var b = null;
    try { var rg = document.createRange(); rg.selectNodeContents(n); b = rg.getBoundingClientRect(); } catch (e) {}
    return b && b.width ? b : n.getBoundingClientRect();
  }
  function animeVisu(t, dt) {
    if (!prepareVisu()) return false;
    var on = root.getAttribute('data-joue') === '1';
    V.en += ((on ? 1 : 0) - V.en) * Math.min(1, dt * (on ? 1.2 : 1.8));
    var c = V.c;
    c.setTransform(DPR, 0, 0, DPR, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over';
    if (V.en < 0.01 && !on) { c.clearRect(0, 0, V.w, V.h); return false; }
    if (aMesurerV) { mesureVisu(); aMesurerV = false; }
    c.clearRect(0, 0, V.w, V.h);
    c.globalCompositeOperation = 'lighter';
    // halo du gong, qui suit le niveau du son
    tache(c, '243,217,164', V.px, V.py, V.pr * (3 + niv * 0.9), 0.32 * V.en * (0.35 + 0.65 * niv));
    var x0 = V.x0, L = V.x1 - V.x0, k, x;
    for (k = 0; k < 5; k++) {
      c.beginPath();
      for (x = 0; x <= L; x += 5) {
        var p = x / L, fb = p * (NB - 1), i0 = Math.floor(fb), i1 = Math.min(NB - 1, i0 + 1);
        var b = bandes[i0] + (bandes[i1] - bandes[i0]) * (fb - i0), en = Math.pow(Math.sin(Math.PI * p), 1.3);
        var a = en * V.en * (1.6 + Math.min(1.2, b / pic) * V.amp * (0.42 + k * 0.1));
        var y = V.y + a * Math.sin(p * Math.PI * (2.2 + k * 0.85) + t * (0.75 + k * 0.29) + k * 1.7) + en * 2.5 * Math.sin(t * 0.37 + k * 1.3);
        if (x) c.lineTo(x0 + x, y); else c.moveTo(x0 + x, y);
      }
      c.strokeStyle = 'rgb(' + FILS[k] + ')';
      c.globalAlpha = 0.05 * V.en; c.lineWidth = 6; c.stroke();
      c.globalAlpha = (0.2 + 0.08 * (k % 2) + 0.12 * niv) * V.en; c.lineWidth = k ? 0.9 : 1.3; c.stroke();
    }
    // poussières de lumière portées par les fils
    for (k = 0; k < 7; k++) {
      var q = (t * (0.05 + k * 0.013) + k * 0.37) % 1;
      tache(c, k % 2 ? '200,235,255' : '255,236,190', x0 + q * L, V.y + Math.sin(q * 9 + t + k) * V.amp * 0.4 * niv, 7, Math.sin(Math.PI * q) * 0.5 * V.en);
    }
    c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    return true;
  }

  // ───────────── boucle d'images : seulement quand il y a quelque chose à voir ─────────────
  var raf = 0, tp = 0, vu = true, montre = !document.hidden, aMesurerV = false;
  function boucle(ts) {
    raf = 0;
    var dt = tp ? Math.min(0.05, (ts - tp) / 1000) : 0.016, t = ts / 1000;
    tp = ts;
    ecoute(dt, t);
    var a = animeVisu(t, dt), b = animeTuiles(t, dt);
    if ((a || b) && vu && montre) raf = requestAnimationFrame(boucle);
    else tp = 0;
  }
  function reveil() {
    root.classList.toggle('so-pause', !(vu && montre));
    if (!raf && vu && montre) raf = requestAnimationFrame(boucle);
  }
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { vu = es[es.length - 1].isIntersecting; reveil(); }, { rootMargin: '80px' }).observe(root);
  }
  document.addEventListener('visibilitychange', function () { montre = !document.hidden; reveil(); });
  if ('MutationObserver' in window) {
    new MutationObserver(function () { aMesurerV = true; reveil(); }).observe(root, { attributes: true, subtree: true, attributeFilter: ['class', 'data-joue', 'hidden'] });
    if (etat) new MutationObserver(function () { aMesurerV = true; }).observe(etat, { childList: true, subtree: true, characterData: true });
  }
  var plus = function () { aMesurer = true; aMesurerV = true; reveil(); };
  if ('ResizeObserver' in window) new ResizeObserver(plus).observe(root);
  else window.addEventListener('resize', plus);
  reveil();
})();
