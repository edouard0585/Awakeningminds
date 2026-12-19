/* MeditaDream · la femme qui respire (11-12-2026). Module commun à l'exercice de respiration et à « inspirer expirer ».
   Le dessin d'Edouard (crayons de couleur, fond transparent) est posé sur un maillage WebGL et déformé en douceur :
   à l'inspiration la poitrine, les épaules et la cape montent et s'élargissent, la tête se lève un peu, les mèches et
   les feuilles bougent à peine. Par-dessus, des calques pris dans un atlas, qui suivent la même déformation :
   - le ruban de souffle bleu (le sien, détaché du dessin) : il sort du nez à l'expiration puis se dissout au grain du
     crayon ; à l'inspiration un ruban plus léger revient vers le nez (carte du trajet rangée à côté du ruban) ;
   - la bulle de chewing-gum, tenue aux lèvres, qui change de taille ; à la fin elle éclate (morceaux de la bulle,
     petits traits) : ses lambeaux claquent en arrière et se plaquent sur son visage, où un film de gomme reste
     collé (bout du nez, tour de la bouche, menton, joues, fils qui pendent), et la femme sourit.
   Sans WebGL : la même scène, sans déformation, sur un canvas 2D. Aucune dépendance.

   var f = MDFemme({cv: <canvas>, img: <img déjà dans la page>, atlas: url, geo: {...}, vue: [x, y, l, h] (facultatif), pret: function () {}});
   « vue » : la fenêtre du dessin montrée dans la toile, en pixels du dessin (par défaut VUE ; « inspirer expirer » en
   prend une plus grande depuis le 11-12 : la femme y paraît plus petite et sa bulle a la place de grossir).
   f.dessine({L: 0..1 (poumons), t: secondes, ruban: null | {sens: 1 expire | -1 inspire, f: 0..1},
              bulle: null | taille 0..1, pop: secondes depuis l'éclatement (< 0 : pas encore), gomme: 0..1, sourire: 0..1});
   « ventre » (18-12) : 0..1, la respiration descend dans le ventre (respiration abdominale).
   f.taille() après un changement de taille ; f.ok (prête à dessiner) ; f.gl (vrai avec WebGL). */
(function () {
  'use strict';
  var VUE = [-20, -28, 1231, 1348];          // fenêtre montrée, en pixels du dessin (marge pour la tête qui se lève)
  // 18-12 : « ventre » (0 à 1, respiration abdominale) : les épaules et la poitrine ne montent presque plus, le bas de la
  // blouse et la ceinture se gonflent vers l'avant, comme un ventre qui se remplit. À 0 (par défaut), rien ne change.
  var VS = [
    'attribute vec2 aP,aU,aQ;attribute float aO;',
    'uniform vec2 uI,uAn,uEc,uDe;uniform vec4 uV,uS;uniform float uL,uT,uTe,uOn,uB;',
    'varying vec2 vU,vS;varying float vO;',
    'float gauss(float x){return exp(-x*x);}',
    'vec2 plie(vec2 p){',
    ' float e=uL*(1.-.78*uB);vec2 q=p;',
    ' float m=1.-smoothstep(620.,1150.,p.y);q.y-=17.*e*m;',                                  // tout le buste monte
    ' q.x+=(p.x-640.)*.036*e*gauss((p.y-770.)/230.);',                                // la poitrine et la cape s'élargissent
    ' q.y-=8.*e*smoothstep(140.,420.,abs(p.x-640.))*gauss((p.y-640.)/130.);',         // les épaules
    ' float h=1.-smoothstep(430.,575.,p.y);float a=(-.034*e+uTe)*h;',                         // la tête se lève autour du cou
    ' vec2 n=vec2(655.,520.-17.*e);vec2 d=q-n;float c=cos(a),s=sin(a);q=n+vec2(c*d.x-s*d.y,s*d.x+c*d.y);',
    ' float f=smoothstep(140.,300.,distance(p,vec2(650.,240.)))*(1.-smoothstep(540.,720.,p.y));',   // mèches, feuilles
    ' q.x+=(sin(uT*.8+p.y*.013)*1.7+e*2.2*sign(p.x-650.))*f;q.y+=cos(uT*.63+p.x*.011)*1.1*f;',
    ' if(uB>.001){vec2 v=p-vec2(655.,985.);float w=uB*(uL+.4)*gauss(v.x/215.)*gauss(v.y/165.);q+=v*.22*w;q.y+=11.*w;}',   // le ventre se gonfle
    ' return q;}',
    'void main(){',
    ' vec2 p=uAn+(aP-uAn)*uEc+uDe;',
    ' p.y+=sin(aQ.x*7.-uT*2.4)*uOn*aQ.x;p.x+=uOn*1.6*aQ.x*aQ.x;',
    ' vec2 q=plie(p);',
    ' gl_Position=vec4((q.x-uV.x)/uV.z*2.-1.,1.-(q.y-uV.y)/uV.w*2.,0.,1.);',
    ' vU=aU;vS=aU+uS.xy;vO=aO;}'
  ].join('\n');
  var FS = [
    'precision mediump float;',
    'uniform sampler2D uX;uniform float uMo,uAl;uniform vec4 uK,uC;',
    'varying vec2 vU,vS;varying float vO;',
    'void main(){',
    ' vec4 c=texture2D(uX,vU);',
    ' if(uMo>.5&&uMo<1.5){',
    '  float s=texture2D(uX,vS).r;',
    '  float n=fract(sin(dot(floor(gl_FragCoord.xy/2.),vec2(12.9898,78.233)))*43758.5453);',
    '  float m=(1.-smoothstep(uK.x-uK.z,uK.x,s))*smoothstep(uK.y-uK.z,uK.y,s);',
    '  c*=clamp(m*(1.+uK.w)-n*uK.w,0.,1.);}',
    ' if(uMo>1.5)c=uC;',
    ' gl_FragColor=c*uAl*vO;}'
  ].join('\n');

  function hasard(g) { var a = g >>> 0; return function () { a = (a + 0x6D2B79F5) >>> 0; var t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function lisse(a, b, x) { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }

  window.MDFemme = function (o) {
    var cv = o.cv, G = o.geo, IW = G.img[0], IH = G.img[1], V = o.vue && o.vue.length === 4 ? o.vue : VUE, api = { ok: false, gl: false, vue: V };
    var gl = null, prog, U = {}, A = {}, texF = null, texA = null, tampons = {}, dyn = null, imgA = null, g2 = null, dernier = null;
    var morceaux = null, monte = false, rates = 0;

    // ───── maillages ─────
    function grille(b, a, nx, ny, tw, th) {       // b : boîte dans le dessin ; a : boîte dans la texture (x, y, l, h)
      var v = [], i, j, k;
      var P = function (i, j) {
        var fx = i / nx, fy = j / ny;
        return [b[0] + (b[2] - b[0]) * fx, b[1] + (b[3] - b[1]) * fy, (a[0] + a[2] * fx) / tw, (a[1] + a[3] * fy) / th, fx, fy, 1];
      };
      for (j = 0; j < ny; j++) for (i = 0; i < nx; i++) {
        var q = [P(i, j), P(i + 1, j), P(i, j + 1), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)];
        for (k = 0; k < 6; k++) Array.prototype.push.apply(v, q[k]);
      }
      return new Float32Array(v);
    }
    function tampon(d, dynamique) {
      var t = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, t); gl.bufferData(gl.ARRAY_BUFFER, d, dynamique ? gl.DYNAMIC_DRAW : gl.STATIC_DRAW);
      return { t: t, n: d.length / 7 };
    }
    function texture(img) {
      var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      if (api.gl2) { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
      else gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      return t;
    }
    // 19-12 : sur iPhone, l'image n'arrive pas toujours dans la carte graphique et se dessinait alors en rectangle noir (une
    // ouverture sur deux). Chaque image envoyée est relue en tout petit : absente ou toute unie, elle est renvoyée par une copie.
    function bonne(t, w, h) {
      var n = 0, p, i, mi = 255, ma = 0, f = gl.createFramebuffer(), bon = false;
      if (api.gl2) while (Math.max(w, h) >> n > 32) n++;
      w = Math.max(1, w >> n); h = Math.max(1, h >> n);
      gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, n);
      if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE) {
        p = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, p);
        for (i = 3; i < p.length; i += 4) { if (p[i] < mi) mi = p[i]; if (p[i] > ma) ma = p[i]; }
        bon = ma - mi > 60;                          // les deux images ont du vide et du plein
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(f);
      return bon;
    }
    function envoie(img) {
      var t, i, c, w = img.naturalWidth, h = img.naturalHeight;
      for (i = 0; i < 2; i++) {
        if (i) { c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(img, 0, 0); }
        t = texture(i ? c : img); t.w = w; t.h = h;
        if (bonne(t, w, h)) return t;
        gl.deleteTexture(t);
      }
      return null;
    }
    function oublie() { texF = texA = dyn = null; tampons = {}; rates = 0; }
    function montage() {
      var opt = { alpha: true, premultipliedAlpha: true, antialias: true, depth: false, stencil: false, powerPreference: 'low-power' };
      try { gl = cv.getContext('webgl2', opt); api.gl2 = !!gl; if (!gl) gl = cv.getContext('webgl', opt) || cv.getContext('experimental-webgl', opt); } catch (e) { gl = null; }
      if (!gl) return false;
      var sh = function (type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null; };
      var a = sh(gl.VERTEX_SHADER, VS), b = sh(gl.FRAGMENT_SHADER, FS); if (!a || !b) return false;
      prog = gl.createProgram(); gl.attachShader(prog, a); gl.attachShader(prog, b); gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return false;
      gl.useProgram(prog);
      ['uI', 'uAn', 'uEc', 'uDe', 'uV', 'uS', 'uL', 'uT', 'uTe', 'uOn', 'uB', 'uX', 'uMo', 'uAl', 'uK', 'uC'].forEach(function (n) { U[n] = gl.getUniformLocation(prog, n); });
      ['aP', 'aU', 'aQ', 'aO'].forEach(function (n) { A[n] = gl.getAttribLocation(prog, n); gl.enableVertexAttribArray(A[n]); });
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.disable(gl.DEPTH_TEST);
      gl.clearColor(0, 0, 0, 0);
      return true;
    }
    function charge() {              // 1 : tout est là ; 0 : une image manque encore ; -1 : impossible
      try {
        if (!texF) { texF = envoie(o.img); if (!texF) return 0; }
        tampons.femme = tampons.femme || tampon(grille([0, 0, IW, IH], [0, 0, 1, 1], 26, 30, 1, 1));
        if (imgA && !texA) {
          texA = envoie(imgA);
          if (!texA) return rates < 5 ? 0 : 1;       // au dernier essai : elle respire sans le ruban de souffle
          var aw = G.atlas[0], ah = G.atlas[1];
          ['ruban', 'bulle', 'gomme', 'sourire'].forEach(function (k) { if (G[k]) tampons[k] = tampon(grille(G[k].b, G[k].a, k === 'ruban' ? 24 : 8, 8, aw, ah)); });
          dyn = tampon(new Float32Array(7 * 6 * 80), true);
        }
        return 1;
      } catch (e) { return -1; }
    }
    function pose(t) {
      gl.bindBuffer(gl.ARRAY_BUFFER, t.t);
      gl.vertexAttribPointer(A.aP, 2, gl.FLOAT, false, 28, 0); gl.vertexAttribPointer(A.aU, 2, gl.FLOAT, false, 28, 8);
      gl.vertexAttribPointer(A.aQ, 2, gl.FLOAT, false, 28, 16); gl.vertexAttribPointer(A.aO, 1, gl.FLOAT, false, 28, 24);
    }
    function trace(t, tex, r) {     // r : {mo, al, an, ec, de, on, k, s, n}
      pose(t); gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.uniform1f(U.uMo, r.mo || 0); gl.uniform1f(U.uAl, r.al == null ? 1 : r.al);
      var an = r.an || [0, 0], ec = r.ec || [1, 1], de = r.de || [0, 0], k = r.k || [0, 0, 0, 0], s = r.s || [0, 0];
      gl.uniform2f(U.uAn, an[0], an[1]); gl.uniform2f(U.uEc, ec[0], ec[1]); gl.uniform2f(U.uDe, de[0], de[1]);
      gl.uniform1f(U.uOn, r.on || 0); gl.uniform4f(U.uK, k[0], k[1], k[2], k[3]); gl.uniform4f(U.uS, s[0], s[1], 0, 0);
      var c = r.c || [0, 0, 0, 0]; gl.uniform4f(U.uC, c[0], c[1], c[2], c[3]);
      gl.drawArrays(gl.TRIANGLES, 0, r.n == null ? t.n : r.n);
    }

    // ───── éclatement : la bulle se déchire en lambeaux souples qui claquent en arrière et se plaquent sur le visage ─────
    // La bulle est découpée en bandes, de ses lèvres (u = 0) au point où elle crève (u = 1), comme une peau qu'on pèle.
    // Chaque bande part de sa place dans la bulle et finit à sa place dans le film de gomme, autour de la bouche.
    var NB = 7, NU = 6, CF = [708, 252], DUREE = 0.16;
    var RAYON = [104, 88, 72, 68, 58, 60, 60, 66, 89, 88, 85, 90, 104];      // rayon du film tous les 30°, de −180° à 180°
    function rayonFilm(a) { var x = (a + Math.PI) / (Math.PI / 6), i = Math.max(0, Math.min(11, Math.floor(x))), f = x - i; return RAYON[i] * (1 - f) + RAYON[i + 1] * f; }
    function prepareMorceaux() {
      var R = hasard(23), i, j, v = -1, bords = [-1];
      for (i = 1; i < NB; i++) bords.push(-1 + 2 * (i + (R() - 0.5) * 0.5) / NB);
      bords.push(1);
      morceaux = { b: [], t: [] };
      for (i = 0; i < NB; i++) {
        var bande = { v0: bords[i], v1: bords[i + 1], retard: 0.05 * R(), bout: 0.84 + 0.16 * R(), phase: R() * 6.28, sens: R() < 0.5 ? -1 : 1, j: [] };
        for (j = 0; j <= NU; j++) bande.j.push([(R() - 0.5) * 0.11, (R() - 0.5) * 0.11]);      // bords irréguliers
        morceaux.b.push(bande);
      }
      for (i = 0; i < 13; i++) morceaux.t.push({ a: i / 13 * 6.2832 + (R() - 0.5) * 0.3, l: 13 + 16 * R(), r: 1.02 + 0.2 * R(), e: 2.6 + 2.2 * R(), rose: R() < 0.4 });
    }
    function sommet(d, n, B, ju, cote, t, k0, an) {          // un sommet d'une bande : ju = rang le long de la bande, cote = 0 ou 1
      var b = G.bulle.b, a = G.bulle.a, u = ju / NU * B.bout, vm = (B.v0 + B.v1) / 2;
      var ouvert = 0.05 + 0.27 * Math.sin(Math.PI * Math.min(1, t / 0.24));       // la déchirure s'ouvre entre les bandes, puis tout se plaque
      var v = (cote ? B.v1 : B.v0) + B.j[ju][cote]; v = vm + (v - vm) * (1 - ouvert); v = v < -1 ? -1 : v > 1 ? 1 : v;
      // sa place dans la bulle
      var ry = (b[3] - b[1]) / 2, cy = (b[1] + b[3]) / 2, hy = Math.sqrt(Math.max(0, 1 - (2 * u - 1) * (2 * u - 1)));
      var bx = b[0] + u * (b[2] - b[0]), by = cy + v * ry * hy;
      var x = an[0] + (bx - an[0]) * k0, y = an[1] + (by - an[1]) * k0;
      // sa place sur le visage
      var th = v * 3.0, rf = rayonFilm(th) * (0.1 + 0.86 * u), fx = CF[0] + Math.cos(th) * rf, fy = CF[1] + Math.sin(th) * rf;
      // le claquement : le bout crevé part le premier, tout arrive en dépassant un peu puis se pose
      var z = (t - B.retard - 0.035 * (1 - u)) / DUREE; z = z < 0 ? 0 : z > 1 ? 1 : z;
      var m = 1 + 2.3 * Math.pow(z - 1, 3) + 1.3 * Math.pow(z - 1, 2);
      var px = x + (fx - x) * m, py = y + (fy - y) * m;
      var dx = fx - x, dy = fy - y, l = Math.sqrt(dx * dx + dy * dy) || 1, onde = Math.sin(Math.PI * z) * Math.sin(u * 5 + B.phase + z * 4) * 15 * B.sens * u;
      px += -dy / l * onde; py += dx / l * onde;                                // lambeau souple, courbe
      d[n] = px; d[n + 1] = py; d[n + 2] = (a[0] + u * a[2]) / G.atlas[0]; d[n + 3] = (a[1] + (0.5 + v * hy * 0.5) * a[3]) / G.atlas[1];
      d[n + 4] = 0; d[n + 5] = 0; d[n + 6] = 1 - lisse(0.16, 0.3, t - B.retard);
    }
    var COINS = [[-1, -1], [1, -1], [-1, 1], [1, 1]], TRI = [0, 1, 2, 1, 3, 2];
    function quad(d, k, cx, cy, ux, uy, vx, vy, al) {      // un trait (centre, deux demi-axes), 6 sommets
      for (var i = 0; i < 6; i++) {
        var q = TRI[i], s = COINS[q][0], t = COINS[q][1], n = (k * 6 + i) * 7;
        d[n] = cx + s * ux + t * vx; d[n + 1] = cy + s * uy + t * vy; d[n + 2] = 0; d[n + 3] = 0; d[n + 4] = 0; d[n + 5] = 0; d[n + 6] = al;
      }
    }
    var SOM = [[0, 0], [1, 0], [0, 1], [1, 0], [1, 1], [0, 1]];
    function eclats(t, k0) {
      if (!morceaux) prepareMorceaux();
      var d = new Float32Array(7 * 6 * 80), k = 0, M = morceaux, i, j, q, b = G.bulle.b;
      var an = [b[0] + 4, (b[1] + b[3]) / 2];
      if (t < 0.37) {
        for (i = 0; i < NB; i++) for (j = 0; j < NU; j++) {
          for (q = 0; q < 6; q++) sommet(d, (k * 6 + q) * 7, M.b[i], j + SOM[q][0], SOM[q][1], t, k0, an);
          k++;
        }
        gl.bindBuffer(gl.ARRAY_BUFFER, dyn.t); gl.bufferSubData(gl.ARRAY_BUFFER, 0, d);
        trace(dyn, texA, { n: k * 6 });
      }
      var ft = t / 0.34;
      if (ft < 1) {                         // petits traits autour, comme dans une bande dessinée
        var k2 = 0, e = 1 - Math.pow(1 - ft, 3), rx = (b[2] - b[0]) / 2, cx = an[0] + ((b[0] + b[2]) / 2 - an[0]) * k0, cy = an[1], al = 1 - ft * ft;
        gl.bindBuffer(gl.ARRAY_BUFFER, dyn.t);
        for (var pass = 0; pass < 2; pass++) {
          k2 = 0;
          for (i = 0; i < M.t.length; i++) {
            var T = M.t[i]; if (T.rose !== !!pass || Math.cos(T.a) < -0.35) continue;      // aucun trait sur son visage
            var rr = rx * k0 * (T.r + 0.45 * e), ca = Math.cos(T.a), sa = Math.sin(T.a), l = T.l * (1 - 0.5 * ft);
            quad(d, k2++, cx + ca * (rr + l), cy + sa * (rr + l), ca * l, sa * l, -sa * T.e / 2, ca * T.e / 2, al);
          }
          gl.bufferSubData(gl.ARRAY_BUFFER, 0, d);
          if (k2) trace(dyn, texA, { n: k2 * 6, mo: 2, c: pass ? [0.94, 0.5, 0.58, 1] : [1, 0.95, 0.9, 1] });
        }
      }
    }

    // ───── une image ─────
    function dessineGL(s) {
      gl.viewport(0, 0, cv.width, cv.height); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.uniform2f(U.uI, IW, IH); gl.uniform4f(U.uV, V[0], V[1], V[2], V[3]);
      gl.uniform1f(U.uL, (s.L == null ? 0.4 : s.L) - 0.4); gl.uniform1f(U.uT, s.t || 0); gl.uniform1f(U.uB, s.ventre || 0);
      var pop = s.pop == null ? -1 : s.pop;
      var choc = (pop - 0.15) / 0.16;                 // la gomme arrive sur le visage : toute petite secousse de la tête (150 ms)
      gl.uniform1f(U.uTe, choc > 0 && choc < 1 ? -0.036 * Math.sin(Math.PI * choc) * (1 - 0.35 * choc) : 0);
      gl.uniform1i(U.uX, 0); gl.activeTexture(gl.TEXTURE0);
      trace(tampons.femme, texF, {});
      if (!texA) return;
      var aw = G.atlas[0];
      if (tampons.sourire && s.sourire > 0.003) trace(tampons.sourire, texA, { al: s.sourire });
      if (tampons.gomme && s.gomme > 0.003) {
        var z = 1 + 0.07 * Math.pow(1 - Math.min(1, s.gomme), 2);
        trace(tampons.gomme, texA, { al: Math.min(1, s.gomme * 1.4), an: CF, ec: [z, z] });
      }
      if (tampons.ruban && s.ruban) {
        var R = G.ruban, f = s.ruban.f, ds = (R.s[0] - R.a[0]) / aw, k, al, on;
        if (s.ruban.sens > 0) { k = [f * 2.3 + 0.03, (f - 0.56) / 0.44 * 1.25 - 0.02, 0.16, 0.55]; al = 0.96 * (1 - lisse(0.9, 1, f)); on = 2 + 5 * f; }
        else { var c = 1.15 - f * 1.45; k = [c + 0.3, c - 0.12, 0.2, 0.7]; al = 0.5 * lisse(0, 0.12, f) * (1 - lisse(0.82, 1, f)); on = 3; }
        trace(tampons.ruban, texA, { mo: 1, al: al, k: k, s: [ds, 0], on: on, de: s.ruban.sens > 0 ? [6 * f, -5 * f] : [0, 0] });
      }
      if (tampons.bulle && s.bulle != null && pop < 0) {
        var b = G.bulle.b, w = 0.012 * Math.sin((s.t || 0) * 2.1), kb = s.bulle;
        trace(tampons.bulle, texA, { an: [b[0] + 4, (b[1] + b[3]) / 2], ec: [kb * (1 + w), kb * (1 - w)] });
      }
      if (tampons.bulle && pop >= 0 && pop < 1.1) eclats(pop, s.bulle || 1);
    }
    function dessine2D(s) {               // secours sans WebGL : la même scène, sans déformation
      var W = cv.width, H = cv.height, k = W / V[2], pop = s.pop == null ? -1 : s.pop;
      g2.setTransform(1, 0, 0, 1, 0, 0); g2.clearRect(0, 0, W, H); g2.setTransform(k, 0, 0, k, -V[0] * k, -V[1] * k);
      g2.globalAlpha = 1; g2.drawImage(o.img, 0, 0, IW, IH);
      if (!imgA) return;
      var cal = function (n, al, z, an) {
        var c = G[n]; if (!c || al <= 0.003) return;
        var b = c.b, a = c.a, x = b[0], y = b[1], w = b[2] - b[0], h = b[3] - b[1];
        if (an) { x = an[0] + (x - an[0]) * z; y = an[1] + (y - an[1]) * z; w *= z; h *= z; }
        g2.globalAlpha = Math.min(1, al); g2.drawImage(imgA, a[0], a[1], a[2], a[3], x, y, w, h);
      };
      cal('sourire', s.sourire || 0); cal('gomme', s.gomme || 0);
      if (s.ruban && s.ruban.sens > 0) cal('ruban', Math.sin(Math.PI * s.ruban.f));
      if (G.bulle && s.bulle != null && pop < 0) cal('bulle', 1, s.bulle, [G.bulle.b[0] + 4, (G.bulle.b[1] + G.bulle.b[3]) / 2]);
    }
    api.dessine = function (s) {
      if (!api.ok) return;
      dernier = s;
      if (api.gl) dessineGL(s); else dessine2D(s);
    };
    api.taille = function () {
      var w = cv.clientWidth; if (!w) return;
      var d = Math.min(window.devicePixelRatio || 1, 2.5), px = Math.round(w * d), py = Math.round(px * V[3] / V[2]);
      if (cv.width !== px || cv.height !== py) { cv.width = px; cv.height = py; }
      if (dernier) api.dessine(dernier);
    };

    // ───── chargement : l'image de la page (déjà là) puis l'atlas des calques ─────
    function pret() {
      if (api.ok) return;
      if (!monte) monte = montage();
      var r = monte ? charge() : -1;
      if (!r) { if (rates++ < 5) setTimeout(pret, 140 * rates); return; }       // en attendant, l'image fixe de la page reste affichée
      api.gl = r > 0;
      if (!api.gl) { gl = null; try { g2 = cv.getContext('2d'); } catch (e) { g2 = null; } if (!g2) return; }
      api.ok = true; api.taille();
      if (o.pret) o.pret(api);
    }
    function attends(img, suite) {
      if (img.complete && img.naturalWidth) { suite(); return; }
      img.addEventListener('load', suite, { once: true });
    }
    cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); api.ok = false; if (o.perdu) o.perdu(); });
    cv.addEventListener('webglcontextrestored', function () { monte = false; oublie(); pret(); });
    document.addEventListener('visibilitychange', function () {       // au retour dans l'app : les images sont-elles toujours là ?
      if (document.hidden || !api.ok || !api.gl || gl.isContextLost()) return;
      if (bonne(texF, texF.w, texF.h) && (!texA || bonne(texA, texA.w, texA.h))) return;
      api.ok = false; if (o.perdu) o.perdu(); oublie(); pret();
    });
    attends(o.img, function () {
      var dec = o.img.decode ? o.img.decode().catch(function () {}) : Promise.resolve();
      dec.then(function () {
        if (!o.atlas) { pret(); return; }
        imgA = new Image(); imgA.decoding = 'async';
        imgA.onload = pret; imgA.onerror = function () { imgA = null; pret(); };
        imgA.src = o.atlas;
      });
    });
    return api;
  };
})();
