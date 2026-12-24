/* MeditaDream · la plante du défi, dessinée à l'encre et à l'aquarelle et recalculée à chaque instant (18-12-2026).
   Rien n'est une suite d'images : la tige s'allonge, les feuilles s'ouvrent, le feuillage gonfle, les racines avancent.
   Deux formes seulement, tracées par la carte graphique (WebGL 2) :
   - le ruban : tige, branche, racine, feuille, pétale, brin d'herbe, trait de plume ;
   - la touffe : une bosse de feuillage au bord en petits lobes.
   Couleurs, lavis et traits viennent des dessins d'Edouard (outils/encre.py). Le décor peint est une image posée dessous.
   Une scène : MDO_VIVANT.scene(nom, {n, sol, prepare(), dessine(t, g)}) ; t est compté en jours, de 0 à n.
   MDO_VIVANT.cree(boite, nom, {fond, dessus}) → {va(jour, o), fige(t), rejoue(jour), image(t, largeur), detruit()} ou null sans WebGL 2. */
(function () {
  'use strict';
  if (window.MDO_VIVANT) return;
  var W = 1080, H = 1350, SCENES = {}, PI = Math.PI;

  // ───────────── outils ─────────────
  function borne(x, a, b) { return x < a ? a : x > b ? b : x; }
  function ss(x, a, b) { var t = borne((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
  function mix(a, b, t) { return a + (b - a) * t; }
  function hasard(g) { var s = (Math.imul(g + 1, 2654435761) >>> 0) || 7; return function (a, b) { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; var v = s / 4294967296; return b === undefined ? v : a + (b - a) * v; }; }
  function suite(X, Y) {   // courbe sans à-coup qui passe par les points et ne redescend jamais toute seule
    var n = X.length, d = [], m = [], i;
    for (i = 0; i < n - 1; i++) d[i] = (Y[i + 1] - Y[i]) / (X[i + 1] - X[i]);
    m[0] = d[0]; m[n - 1] = d[n - 2];
    for (i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]);
    return function (x) {
      if (x <= X[0]) return Y[0]; if (x >= X[n - 1]) return Y[n - 1];
      var i = 0; while (x > X[i + 1]) i++;
      var h = X[i + 1] - X[i], t = (x - X[i]) / h, u = t * t, v = u * t;
      return (2 * v - 3 * u + 1) * Y[i] + (v - 2 * u + t) * h * m[i] + (3 * u - 2 * v) * Y[i + 1] + (v - u) * h * m[i + 1];
    };
  }
  function eclot(t, a, b) {   // 0 avant a, 1 après b, avec un léger élan à l'arrivée
    var x = borne((t - a) / (b - a), 0, 1), c = 1.1; if (x <= 0) return 0; if (x >= 1) return 1;
    return Math.max(0, 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2));
  }
  function courbe(P, n) {   // passe par P ([x, y, r]…) ; rend n points [x, y, r, longueur parcourue]
    var K = P.length - 1, o = [], i, j, s = 0, px, py;
    function pt(i) { return i < 0 ? [2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1], P[0][2]] : i > K ? [2 * P[K][0] - P[K - 1][0], 2 * P[K][1] - P[K - 1][1], P[K][2]] : P[i]; }
    for (j = 0; j < n; j++) {
      var u = j / (n - 1) * K, t; i = Math.min(K - 1, Math.floor(u)); t = u - i;
      var a = pt(i - 1), b = pt(i), c = pt(i + 1), d = pt(i + 2), q = [0, 0, 0], k;
      for (k = 0; k < 3; k++) q[k] = .5 * ((2 * b[k]) + (-a[k] + c[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * t * t * t);
      if (j) s += Math.hypot(q[0] - px, q[1] - py);
      px = q[0]; py = q[1]; o.push([q[0], q[1], Math.max(0, q[2]), s]);
    }
    return o;
  }

  function lire(S, s) { var a = 0, b = S.length - 1; while (b - a > 1) { var m = (a + b) >> 1; if (S[m][3] <= s) a = m; else b = m; } var p = S[a], q = S[b], u = q[3] > p[3] ? borne((s - p[3]) / (q[3] - p[3]), 0, 1) : 0; return [mix(p[0], q[0], u), mix(p[1], q[1], u), mix(p[2], q[2], u)]; }

  // ───────────── couleurs relevées sur ses dessins ─────────────
  var RAMPES = {
    bois: [0, 52, 38, 27, .28, 86, 66, 48, .52, 126, 99, 71, .74, 168, 138, 98, 1, 203, 175, 128],
    vert: [0, 50, 62, 30, .25, 80, 94, 44, .5, 118, 128, 62, .72, 158, 162, 82, .88, 190, 186, 104, 1, 212, 206, 130],
    jeune: [0, 62, 84, 34, .25, 96, 120, 48, .5, 140, 160, 66, .72, 178, 190, 90, .88, 206, 208, 116, 1, 224, 222, 146],
    tige: [0, 70, 84, 36, .4, 118, 134, 62, .75, 168, 180, 96, 1, 206, 210, 136],
    racine: [0, 120, 92, 62, .45, 176, 144, 102, .8, 214, 188, 146, 1, 236, 218, 184],
    graine: [0, 78, 48, 26, .35, 132, 84, 46, .65, 182, 126, 72, .88, 214, 166, 106, 1, 236, 202, 150],
    rose: [0, 132, 44, 72, .26, 196, 90, 114, .5, 226, 138, 154, .74, 245, 188, 196, .9, 253, 222, 223, 1, 255, 240, 238],
    sepale: [0, 70, 84, 40, .4, 118, 134, 66, .75, 172, 180, 108, 1, 216, 214, 156],
    or: [0, 140, 82, 18, .4, 210, 144, 38, .7, 240, 192, 82, 1, 255, 234, 164],
    bambou: [0, 58, 74, 36, .3, 98, 119, 56, .55, 141, 159, 80, .78, 184, 195, 116, 1, 220, 224, 163],
    cerisier: [0, 168, 74, 98, .3, 222, 132, 150, .55, 242, 176, 188, .8, 252, 214, 219, 1, 255, 238, 238],
    erable: [0, 112, 30, 20, .28, 168, 52, 30, .52, 206, 84, 44, .76, 232, 130, 70, 1, 246, 180, 112],
    lampe: [0, 120, 44, 20, .3, 186, 72, 32, .55, 228, 116, 50, .8, 248, 186, 104, 1, 255, 232, 170],
    blanc: [0, 170, 160, 140, .4, 222, 214, 198, .75, 246, 242, 230, 1, 255, 253, 247],
    koi: [0, 176, 66, 30, .35, 226, 108, 48, .6, 246, 164, 100, .82, 253, 226, 198, 1, 255, 248, 238],
    aile: [0, 120, 160, 176, .5, 188, 216, 222, 1, 240, 249, 249],
    paon: [0, 24, 66, 78, .5, 58, 128, 140, 1, 120, 186, 192],
    lame: [0, 56, 70, 32, .28, 90, 106, 50, .52, 128, 144, 70, .76, 168, 179, 98, 1, 206, 211, 140],
    iris: [0, 54, 46, 98, .32, 92, 84, 158, .6, 138, 132, 202, .84, 190, 186, 234, 1, 228, 226, 248],
    gaine: [0, 92, 62, 34, .35, 146, 108, 62, .6, 188, 152, 92, .82, 214, 190, 128, 1, 232, 216, 164],
    soleil: [0, 243, 210, 120, .5, 249, 226, 146, 1, 253, 238, 180],
    drapb: [0, 31, 57, 77, .35, 51, 94, 128, .6, 64, 118, 160, 1, 169, 193, 212],
    drapr: [0, 96, 30, 22, .35, 160, 50, 37, .6, 200, 62, 46, 1, 230, 168, 161],
    drapv: [0, 44, 64, 35, .35, 74, 107, 58, .6, 92, 134, 72, 1, 182, 200, 173],
    drapj: [0, 111, 88, 34, .35, 186, 147, 56, .6, 232, 184, 70, 1, 245, 223, 172],
    tuile: [0, 50, 42, 30, .35, 92, 82, 54, .65, 136, 126, 84, 1, 190, 182, 134],
    ecaille: [0, 52, 42, 24, .3, 96, 80, 42, .55, 142, 122, 66, .78, 184, 162, 96, 1, 222, 204, 146],
    peau: [0, 62, 74, 40, .35, 110, 124, 66, .65, 158, 168, 98, 1, 208, 210, 148],
    encre: [0, 22, 18, 14, .5, 50, 44, 38, 1, 104, 96, 86],
    ocre: [0, 150, 92, 30, .4, 214, 150, 62, .75, 240, 190, 100, 1, 252, 220, 150],
    eau: [0, 46, 78, 90, .28, 86, 124, 134, .52, 130, 166, 172, .76, 178, 205, 207, 1, 236, 245, 243]
  }, RANG = {}, NR = 0;
  Object.keys(RAMPES).forEach(function (k) { RANG[k] = NR++; });

  // ───────────── le bruit du papier et des lavis (motif de 512, sans couture) ─────────────
  var BRUIT = null;
  function dUnCoup(g) { var r; do r = g.next(); while (!r.done); return r.value; }
  function bruit() { return BRUIT || dUnCoup(bruitPas()); }
  function* bruitPas() {   // 24-12 : un canal par pas, voir prepare()
    var n = 512, B = new Uint8Array(n * n * 4), can = [[12, 24, 48], [36, 72], [20, 40], [5, 10, 20]], j;
    function canal(oct, c) {
      var F = new Float32Array(n * n), amp = 1, i, x, y;
      oct.forEach(function (m, o) {
        var r = hasard(91 + c * 17 + o * 5), G = new Float32Array(m * m); for (i = 0; i < m * m; i++) G[i] = r();
        var xi = new Int32Array(n), xf = new Float32Array(n); for (x = 0; x < n; x++) { var u = x * m / n, f = u - Math.floor(u); xi[x] = Math.floor(u); xf[x] = f * f * f * (f * (f * 6 - 15) + 10); }
        for (y = 0; y < n; y++) {
          var y0 = xi[y] * m, y1 = ((xi[y] + 1) % m) * m, fy = xf[y], l = y * n;
          for (x = 0; x < n; x++) { var a = xi[x], b = (a + 1) % m, fx = xf[x]; F[l + x] += amp * ((G[y0 + a] * (1 - fx) + G[y0 + b] * fx) * (1 - fy) + (G[y1 + a] * (1 - fx) + G[y1 + b] * fx) * fy); }
        }
        amp *= .5;
      });
      var s = 0, v = 0; for (i = 0; i < n * n; i++) s += F[i]; s /= n * n; for (i = 0; i < n * n; i++) v += (F[i] - s) * (F[i] - s); v = Math.sqrt(v / (n * n));
      for (i = 0; i < n * n; i++) B[i * 4 + c] = borne((.5 + (F[i] - s) / (v * 5)) * 255, 0, 255);
    }
    for (j = 0; j < 4; j++) { canal(can[j], j); yield; }
    return (BRUIT = B);
  }
  function lisBruit(c, x, y) { return BRUIT[(((y | 0) & 511) * 512 + ((x | 0) & 511)) * 4 + c] / 255; }

  // ───────────── douze formes de touffes : distance au bord et petits arcs de plume ─────────────
  var TUILE = 256, COL = 4, LIG = 3, ETENDUE = 300;   // une tuile couvre 300 points pour une touffe de demi-largeur 100
  function touffes() { return dUnCoup(touffesPas()); }
  function* touffesPas() {   // 24-12 : une forme par pas, voir prepare()
    bruit();
    var w = TUILE * COL, h = TUILE * LIG, D = new Float32Array(w * h * 2), k, e = ETENDUE / TUILE;
    var cv = document.createElement('canvas'); cv.width = w; cv.height = h; var c = cv.getContext('2d', { willReadFrequently: true });
    c.fillStyle = '#000'; c.fillRect(0, 0, w, h); c.strokeStyle = '#fff'; c.lineCap = 'round';
    for (k = 0; k < COL * LIG; k++) { (function (k) {
      var r = hasard(400 + k * 13), a = 100, b = 71, rho = 15.5, X = [], th = 0, ph = [r(0, 9), r(0, 9), r(0, 9)], am = [r(.05, .13), r(.05, .13), r(.04, .10)];
      function forme(t) { return 1 + am[0] * Math.sin(2 * t + ph[0]) + am[1] * Math.sin(3 * t + ph[1]) + am[2] * .8 * Math.sin(5 * t + ph[2]); }
      while (th < 2 * PI) {
        var q = r(), R = rho * (q < .14 ? .55 : q < .42 ? .8 : q < .7 ? 1 : q < .9 ? 1.25 : 1.5), f = forme(th) * r(.94, 1.07), x = a * f * Math.cos(th), y = b * f * Math.sin(th);
        X.push([x, y, R]); if (r() < .5) { var d = Math.atan2(y, x) + r(-.6, .6); X.push([x + Math.cos(d) * R * .85, y + Math.sin(d) * R * .85, R * r(.5, .85)]); }
        th += R * 1.5 / Math.max(20, Math.hypot(a * Math.sin(th), b * Math.cos(th)));
      }
      var ox = (k % COL) * TUILE, oy = Math.floor(k / COL) * TUILE, i, j, m;
      for (j = 0; j < TUILE; j++) for (i = 0; i < TUILE; i++) {
        var px = (i + .5 - TUILE / 2) * e + (lisBruit(2, i * e + k * 71, j * e) - .5) * 11, py = (j + .5 - TUILE / 2) * e + (lisBruit(2, i * e + k * 71 + 256, j * e + 200) - .5) * 11;
        D[((oy + j) * w + ox + i) * 2] = (forme(Math.atan2(py / b, px / a)) - Math.hypot(px / a, py / b)) * b;
      }
      for (m = 0; m < X.length; m++) {
        var C = X[m], g = C[2] + 22, i0 = Math.max(0, Math.floor((C[0] - g) / e + TUILE / 2)), i1 = Math.min(TUILE, Math.ceil((C[0] + g) / e + TUILE / 2)), j0 = Math.max(0, Math.floor((C[1] - g) / e + TUILE / 2)), j1 = Math.min(TUILE, Math.ceil((C[1] + g) / e + TUILE / 2));
        for (j = j0; j < j1; j++) for (i = i0; i < i1; i++) {
          px = (i + .5 - TUILE / 2) * e + (lisBruit(2, i * e + k * 71, j * e) - .5) * 11; py = (j + .5 - TUILE / 2) * e + (lisBruit(2, i * e + k * 71 + 256, j * e + 200) - .5) * 11;
          var sd = C[2] - Math.hypot(px - C[0], py - C[1]), ix = ((oy + j) * w + ox + i) * 2; if (sd > D[ix]) D[ix] = sd;
        }
      }
      c.save(); c.beginPath(); c.rect(ox, oy, TUILE, TUILE); c.clip(); c.translate(ox + TUILE / 2, oy + TUILE / 2); c.scale(1 / e, 1 / e);
      for (m = 0; m < 23; m++) {   // petits arcs en chapelet, plus nombreux en bas, à l'ombre
        var rr = Math.sqrt(r()) * .84, t = r(0, 2 * PI), u = rr * Math.cos(t), v = rr * Math.sin(t); if (r() > .52 + .40 * v) continue;
        x = a * u; y = b * v; var a0 = [-1.57, -1.57, -1.1, -2.1, -2.7, -.5, 1.5][Math.floor(r() * 7)], nb = 1 + Math.floor(r() * r() * 4), lg = r(2.0, 3.0), ra = rho * r(.55, .95), n;
        for (n = 0; n < nb; n++) {
          R = ra * r(.75, 1.2); var dt = r(1.7, 2.7), s;
          for (s = 0; s < 6; s++) { c.lineWidth = lg * (.35 + .65 * Math.sin(PI * (s + .5) / 6)); c.beginPath(); c.arc(x, y, R, a0 - dt / 2 + dt * s / 6, a0 - dt / 2 + dt * (s + 1.15) / 6); c.stroke(); }
          var ex = x + R * Math.cos(a0 + dt / 2), ey = y + R * Math.sin(a0 + dt / 2), qq = a0 + PI / 2 + r(-.35, .35); x = ex + R * .92 * Math.cos(qq); y = ey + R * .92 * Math.sin(qq);
        }
      }
      c.restore();
      var I = c.getImageData(ox, oy, TUILE, TUILE).data; for (j = 0; j < TUILE; j++) for (i = 0; i < TUILE; i++) D[((oy + j) * w + ox + i) * 2 + 1] = I[(j * TUILE + i) * 4] / 255;
    })(k); yield; }
    return { w: w, h: h, d: D };
  }

  // ───────────── le dessin par la carte graphique ─────────────
  var VENT = 'uniform vec4 uV;vec2 vent(vec2 p){float h=max(0.,uV.z-p.y)/900.,T=uV.x;return uV.y*vec2(h*h*17.*sin(T*.83)+h*h*5.*sin(T*1.71+p.y*.011)+h*2.2*sin(T*2.3+p.x*.013),h*2.*sin(T*1.31+p.x*.009));}';
  var COMMUN = '#version 300 es\nprecision highp float;precision highp int;uniform sampler2D uN,uR,uA;uniform float uPx;uniform int uPasse;out vec4 o;' +
    'const vec3 E=vec3(.094,.071,.047);' +
    'float S(float x,float a,float b){float t=clamp((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t);}' +
    'vec4 N(vec2 p){return texture(uN,p/512.);}' +
    'vec3 R(float T,float k){return texture(uR,vec2(clamp(T,0.,1.)*.984+.008,(k+.5)/' + NR + '.)).rgb;}' +
    'vec3 lavis(float T,float k,float g,float b){T=clamp(T,0.,1.);float q=T*5.,f=fract(q),e=(f-.5)/.16;return R(.45*T+.55*(floor(q)+S(f,.3,.7))/5.,k)*(1.-b*.5*exp(-e*e))*(1.+.08*(g-.5));}' +
    'float plein(float d){return clamp(d/uPx+.5,0.,1.);}' +                                                  // couverture d'une surface, d : distance au bord
    'float plume(float x,float w){return clamp((w*.5+uPx*.5-abs(x))/uPx,0.,min(1.,w/uPx));}';                 // trait de plume de largeur w
  var VR = '#version 300 es\nprecision highp float;layout(location=0)in vec4 a0;layout(location=1)in vec4 a1;layout(location=2)in vec4 a2;layout(location=3)in vec4 a3;out vec4 v0,v1,v2;out vec2 vP;uniform int uPasse;' + VENT +
    'void main(){vec2 p=a0.xy;if(uPasse==2)p.y+=4.;p+=a1.zw*a2.w*a1.y*a1.y*uV.y*sin(uV.x*(1.7+fract(a2.y*.37))+a2.y*6.283);p+=vent(p);v0=vec4(a0.zw,a1.xy);v1=vec4(a1.zw,a2.xy);v2=vec4(a2.z,a3.xyz);vP=vec2(a0.x,a3.w);gl_Position=vec4(p.x/540.-1.,1.-p.y/675.,0.,1.);}';
  // ruban : v0 = écart à l'axe, demi-largeur, longueur, 0→1 ; v1 = normale, matière, graine ; v2 = ton, contour, opacité, rampe ; vP.y = réglage propre à la matière
  var FR = COMMUN + 'uniform vec4 uV;in vec4 v0,v1,v2;in vec2 vP;void main(){float V=v0.x,r=v0.y,A=v0.z,u=v0.w,d=r-abs(V),ton=v2.x,lg=v2.y,al=v2.z,k=floor(v2.w+.5),sd=v1.w,x=vP.y;int m=int(v1.z+.5);vec2 n2=v1.xy;' +
    'if(m==9){float X=2.*u-1.,Y=V/max(r,.5)*sqrt(max(0.,1.-X*X));n2=vec2(X,Y);if(x<6.5){float t=atan(Y,X)-x,b=abs(t-6.28319*floor(t/6.28319+.5))-.15,g=length(vec2(dFdx(b),dFdy(b)));if(length(n2)>.15)d=min(d,b/max(g,1e-4)*uPx);}}' +          // entaille du nénuphar
    'if(m==10){float L=abs(x),e=A-1.07*L;if(e>0.)d=min(d,(abs(V)-e*.62)*.85);}' +                                                                       // queue fourchue de la carpe
    'if(m==7){float f=2.*u-1.,e=1.-min(1.,f*f+V*V/(vP.y*vP.y));float a=e*e*al;vec3 c=R(ton,k);o=vec4(c*a,a);return;}' +                                        // halo
    'if(m==4){float a=plein(d)*min(1.,2.*max(r,0.)/uPx)*al;vec3 c=k<.5?E:R(ton,k-1.);o=vec4(c*a,a);return;}' +                                         // trait de plume
    'vec4 n=N(vec2(A,V)+sd*vec2(137.,211.));float g=N(vec2(A,V)*4.7+sd*31.).g,q=clamp(V/max(r,.6),-1.,1.),z=sqrt(max(0.,1.-q*q)),T,bw=.12,go=0.;vec3 C;float ink=0.;' +
    'float lw=lg*(.5+1.*n.b);' +
    'if(uPasse==2){float s=S(d,-9.,7.)*al*.34;o=vec4(0.,0.,0.,s);return;}' +                                                                             // ombre portée
    'if(m==0){lw=lg*(.55+.85*n.b)*(.5+.5*S(r,3.,20.));}' +
    'if(uPasse==0){float a=plein(d+lw*.5)*al;o=vec4(E*a,a);return;}' +                                                                                    // contour commun d'un groupe
    'if(m==0){float lum=dot(n2*q,vec2(-.62,-.5))+z*.36,I=sd*37.3;T=mix(.40,.46,S(r,26.,46.))+ton-.12*tanh((vP.x-548.)/70.)*S(r,14.,34.)+mix(.46,.27,S(r,26.,46.))*lum+.10*(1.-exp(-max(d,0.)/16.))+.34*(n.r-.5)+.16*(n.g-.5);' +
      'float ph=V/10.+(n.a-.5)*3.+(n.r-.5)*.8+.8*sin(A/95.+I)+I,kk=floor(ph+.5),h=fract(sin(kk*12.99+I)*437.5);T+=.18*(h-.5)*S(r,8.,20.);' +
      'float co=.5+.5*sin(A/66.*(.7+.6*h)+h*40.+I),fi=plume((ph-kk)*10.,(1.1+1.6*n.b)*S(co,.25,.65)*(.55+.55*S(r,5.,30.)))*S(r,3.2,7.)*S(d,1.,5.);' +
      'float p2=V/4.1+(n.a-.5)*7.+(n.r-.5)*2.+I*1.7,k2=floor(p2+.5),h2=fract(sin(k2*78.2+I)*937.1),c2=.5+.5*sin(A/22.*(.8+.5*h2)+h2*60.);' +
      'float fn=plume((p2-k2)*4.1,.85*S(c2,.35,.75))*S(.5-T,-.10,.22)*.75*S(r,5.,12.);' +
      'ink=max(max(fi,fn),plume(d,lw*1.5)*S(n.b*.5+n.r*.5+x,.44,.62));bw=.10;}' +                                                                          // x : netteté des plis entre branches
    'else if(m==1){float c=dot(n2,vec2(-.7,-.7));T=.62+ton+.15*tanh(V/2.2)*sign(c)+.30*(n.r-.5)+.16*(n.g-.5);' +
      'ink=plume(V,1.8*(1.-.8*u))*step(u,.94);float w=abs(q),L=x;if(x<0.)ink=plume(V,1.5*(1.-.75*u))*.72*step(u,.92)*step(-1.5,x);else for(int i=0;i<4;i++){float b=.24+.157*float(i);ink=max(ink,plume((u-b-.15*w)*L*.85,1.15)*.75*step(w,.80));}}' +   // feuille : nervures
    'else if(m==2){float f=x;T=.64-f+ton+(f+.06)*S(u,.02,.80)+.15*pow(abs(q),1.5)-.055*q+.22*(n.r-.5)+.12*(n.g-.5)-.10*exp(-q*q/.0196)*(1.-S(u,.5,.95));' +
      'for(int i=0;i<4;i++){float b=float(i)*.24,e=i==0?.74:.42+.22*fract(sd*7.3+float(i)*.37);ink=max(ink,plume((abs(q)-b)*r,i==0?1.7:1.25)*.58*S(u,.05,.12)*(1.-S(u,e-.12,e)));}bw=.10;}' +                     // pétale
    'else if(m==3){T=.5+ton+.20*(n.r-.5)-.10*q;}' +                                                                                                        // brin d'herbe, pied de fleur
    'else if(m==5){float f=mod(A,x)/x,e=min(f,1.-f)*x;T=.55+ton+.42*(dot(n2*q,vec2(-.62,-.5))+z*.5-.25)+.22*(n.r-.5)+.10*(n.g-.5)-.16*S(f,.80,.99)+.10*(1.-S(f,.0,.14));' +
      'ink=max(plume(e-1.6-1.4*z,2.1*(.6+.8*n.b)),plume(e-5.2-1.2*z,1.2)*.55)*S(r,2.5,5.);float ph=V/5.2+(n.a-.5)*1.6+sd*3.,kk=floor(ph+.5),h=fract(sin(kk*12.9+sd*9.)*437.5);ink=max(ink,plume((ph-kk)*5.2,.9*S(.5+.5*sin(A/30.+h*40.),.55,.85))*.5*S(r,7.,12.));}' +  // bambou : nœuds
    'else if(m==9){T=.60+ton-.12*n2.x-.10*n2.y+.30*(n.r-.5)+.14*(n.g-.5);vec2 c=n2-vec2(.06,-.06);float ph=atan(c.y,c.x)/.5712,k=floor(ph+.5),g=length(vec2(dFdx(ph),dFdy(ph))),R0=length(c);ink=plume((ph-k)/max(g,1e-4)*uPx,1.6)*.72*S(R0,.04,.10)*(1.-S(R0,.74,.90));}' +      // feuille de lotus : nervures en étoile
    'else if(m==10){float L=abs(x),sg=u;vec4 p=N(vec2(A,V)*(L<130.?91./L:.95)+sd*vec2(71.,33.));T=.97+ton-.80*S(p.r*.8+p.g*.2,.53,.57)*(1.-S(A/L,.96,1.02))-.15*S(-V*sg/(L*.12),-.2,1.);' +
      'float ro=min(2.5,L*.019);ink=max(max(plein(ro-length(vec2(A-.085*L,V-L*(.022+.045*(1.-sg))))),plein(ro-length(vec2(A-.085*L,V+L*(.022+.045*(1.+sg)))))),plume(A-L*(.235-.05*q*q),1.7)*.8*step(abs(q),.82));if(A>1.0*L){float ph=q*3.,k=floor(ph+.5);ink=max(ink,plume((ph-k)/3.*r,1.)*.5);}bw=.06;}' +      // carpe
    'else if(m==11){float e=q*n2.x,ph=(asin(e)+uV.w+sd*6.28)/.7854,X=(ph-floor(ph+.5))*.7854*r,Y=abs((u-.5)*x),s=min(abs(X)*1.25+Y*.55-x*.135,length(vec2(X,Y-.27*x))-.052*x),w=s/max(length(vec2(dFdx(s),dFdy(s))),1e-4)*uPx,b=min(u,1.-u)*x-.13*x;' +
      'T=.56+ton+.46*(z*.6-.45*e-.22)+.18*(n.r-.5);go=max(plein(-w),plein(-b));ink=max(max(plume(w,1.2)*.8,plume(b,1.7)),plume(b+.065*x,1.)*.6)*S(r,3.,9.);}' +      // moulin à prière : le cylindre tourne, ses motifs dorés passent de droite à gauche
    'else if(m==8){T=.62+ton-.16*q+.16*(n.r-.5)+.08*(n.g-.5);for(int i=0;i<3;i++){float b=.34+.20*float(i);ink=max(ink,plume((u-b)*x*1.22,1.2)*.55*step(abs(q),.56));}bw=.10;}' +      // drapeau de prière
    'else{float cal=x<0.?.22:1.;T=.60+ton+(.30*(dot(n2*q,vec2(-.62,-.5))+z*.36)+.26*(n.r-.5)+.12*(n.g-.5))*cal;if(x>0.){float ph=q*x,kk=floor(ph+.5);ink=plume((ph-kk)/x*r,1.5)*.75*S(u,.06,.16)*(1.-S(u,.84,.94))*step(abs(kk),x-.5);}bw=.16;}' +     // graine, lampion, caillou
    'C=lavis(T,k,g,bw);if(go>0.)C=mix(C,lavis(T+.10,' + RANG.or + '.,g,.06),go);float a;if(m==0){a=plein(d);}else{ink=max(ink*plein(d-.5),lg>0.?plume(d,lw):0.);a=lg>0.?plein(d+lw*.5):plein(d);}' +
    'C=mix(C,E,ink*.94);a*=al;o=vec4(C*a,a);}';
  var VT = '#version 300 es\nprecision highp float;layout(location=0)in vec4 a0;layout(location=1)in vec4 a1;layout(location=2)in vec4 a2;layout(location=3)in vec4 a3;out vec4 v0,v1;out vec3 v2;' + VENT +
    // a0 : centre, demi-tailles ; a1 : coin (unités), tuile ; a2 : graine, ton, contour, rampe ; a3 : miroir, balancement, opacité, ombre
    'uniform int uPasse;void main(){vec2 c=a0.xy,q=a1.xy;float s=a2.x*6.283,T=uV.x,f=a3.y*uV.y*sin(T*1.6+s)*.022;if(uPasse==2)c+=vec2(3.,15.)*a0.z/85.;vec2 e=q*a0.zw*vec2(a3.x,1.);e=vec2(e.x-e.y*f,e.y+e.x*f);vec2 p=c+e;p+=vent(c)+a3.y*uV.y*vec2(1.6*sin(T*1.9+s),1.2*sin(T*2.3+s*1.7));' +
    'v0=vec4((a1.zw+.5+q/3.)/vec2(' + COL + '.,' + LIG + '.),q);v1=vec4(a0.z,a2.xyz);v2=vec3(a2.w,a3.z,a3.x);gl_Position=vec4(p.x/540.-1.,1.-p.y/675.,0.,1.);}';
  var FT = COMMUN + 'in vec4 v0,v1;in vec3 v2;void main(){vec2 t=texture(uA,v0.xy).rg;float a=v1.x,e=a/100.,d=t.r*e,sd=v1.y,al=v2.y;vec2 l=v0.zw*vec2(v2.z,.71);vec2 pl=l*a+sd*vec2(977.,613.);vec4 n=N(pl);float uy=v0.w,ux=v0.z*v2.z;' +
    'float lw=v1.w*(.5+1.*n.b);if(uPasse==2){float s=S(d,-6.,7.)*S(.55+.9*(n.r-.5),.30,.75)*.36*al;o=vec4(0.,0.,0.,s);return;}if(uPasse==0){float c=plein(d+lw*.5)*al;o=vec4(E*c,c);return;}' +
    'float T=.57+v1.z-.30*clamp(uy,-1.2,1.2)-.15*clamp(ux,-1.2,1.2)+.70*(n.r-.5)+.20*(n.g-.5);vec3 C=lavis(T,v2.x,N(pl*4.7).g,.20);' +
    'float ca=S(n.b*.65+n.r*.35+.20*clamp(uy,-1.,1.),.50,.63),tr=plume(d,lw)*ca,c=max(plein(d),tr);C=mix(C,E,max(t.g*.92*S(a,16.,40.)*plein(d-1.),tr));c*=al;o=vec4(C*c,c);}';

  var VM = '#version 300 es\nprecision highp float;layout(location=0)in vec4 a0;out vec2 vT;void main(){vT=a0.zw;gl_Position=vec4(a0.x/540.-1.,1.-a0.y/675.,0.,1.);}';
  var FM = '#version 300 es\nprecision highp float;uniform sampler2D uM;uniform float uAl;in vec2 vT;out vec4 o;void main(){o=texture(uM,vT,-.4)*uAl;}';

  function lance(gl, v, f) {   // la carte graphique traduit le dessinateur de son côté ; programme() attend qu'elle ait fini
    var p = gl.createProgram(), S = [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]].map(function (x) { var s = gl.createShader(x[0]); gl.shaderSource(s, x[1]); gl.compileShader(s); gl.attachShader(p, s); return s; });
    gl.linkProgram(p); return { p: p, S: S };
  }
  function programme(gl, l) {
    var p = l.p; if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(l.S.map(function (s) { return gl.getShaderInfoLog(s); }).join('') + gl.getProgramInfoLog(p));
    var u = {}; ['uV', 'uN', 'uR', 'uA', 'uPx', 'uPasse', 'uM', 'uAl'].forEach(function (k) { u[k] = gl.getUniformLocation(p, k); }); return { p: p, u: u };
  }
  function texture(gl, unite, w, h, interne, format, type, donnees, repete, mip) {
    var t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unite); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texImage2D(gl.TEXTURE_2D, 0, interne, w, h, 0, format, type, donnees); var b = repete ? gl.REPEAT : gl.CLAMP_TO_EDGE;
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, b); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, b); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); if (mip) gl.generateMipmap(gl.TEXTURE_2D);
  }

  // ───────────── le carnet : la scène y note ses formes, dans l'ordre où elles se recouvrent ─────────────
  function Carnet() { this.r = { v: new Float32Array(1 << 18), n: 0, i: new Uint32Array(1 << 17), m: 0 }; this.t = { v: new Float32Array(1 << 15), n: 0, i: new Uint32Array(1 << 12), m: 0 }; this.lots = []; }
  Carnet.prototype = {
    vide: function () { this.r.n = this.r.m = this.t.n = this.t.m = 0; this.lots.length = 0; },
    place: function (b, v, i) {
      if (b.n + v > b.v.length) { var V = new Float32Array(b.v.length * 2 + v); V.set(b.v); b.v = V; } if (b.m + i > b.i.length) { var I = new Uint32Array(b.i.length * 2 + i); I.set(b.i); b.i = I; }
    },
    lot: function (p, passe, a, n) { var l = this.lots[this.lots.length - 1]; if (n <= 0) return; if (l && l.p === p && l.passe === passe && l.a + l.n === a) l.n += n; else this.lots.push({ p: p, passe: passe, a: a, n: n }); },
    /* P : [[x, y, demi-largeur, longueur]…] ; o : mat, graine, ton, rampe, souple, contour, al, x (réglage de la matière), noue (dans un groupe : rien n'est tracé tout de suite) */
    ruban: function (P, o) {
      var n = P.length; if (n < 2) return; var b = this.r, lg = o.contour === undefined ? 2.6 : o.contour, w = lg * 1.6 + 1.5, tot = P[n - 1][3] || 1, K = n + 2, a = b.m, base, i;
      this.place(b, K * 32, (K - 1) * 6); base = b.n / 16; var v = b.v, c = b.n;
      for (i = -1; i <= n; i++) {
        var j = borne(i, 0, n - 1), p = P[j], q0 = P[Math.max(0, j - 1)], q1 = P[Math.min(n - 1, j + 1)], tx = q1[0] - q0[0], ty = q1[1] - q0[1], l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
        var x = p[0], y = p[1], r = p[2], A = p[3]; if (i < 0) { x -= tx * w; y -= ty * w; r = Math.min(r, 0) - w; A -= w; } else if (i === n) { x += tx * w; y += ty * w; r = -w; A += w; }
        if (i < 0 && o.coupe) { x = p[0]; y = p[1]; r = p[2]; A = p[3]; }   // départ caché sous une autre forme : pas de pointe
        var e = Math.max(p[2], 0) + w, s, pe = (P[Math.min(n - 1, j + 1)][2] - P[Math.max(0, j - 1)][2]) / Math.max(1e-3, l), kk = Math.max(.42, 1 / Math.sqrt(1 + pe * pe));
        for (s = -1; s < 2; s += 2) {
          v[c++] = x - ty * e * s; v[c++] = y + tx * e * s; v[c++] = e * s * kk; v[c++] = r * kk;
          v[c++] = A + (o.a0 || 0); v[c++] = o.u === undefined ? borne(p[3] / tot, 0, 1) : o.u; v[c++] = -ty; v[c++] = tx;
          v[c++] = o.mat || 0; v[c++] = o.graine || 0; v[c++] = o.ton || 0; v[c++] = o.souple || 0;
          v[c++] = lg; v[c++] = o.al === undefined ? 1 : o.al; v[c++] = o.mat === 4 ? (o.rampe ? RANG[o.rampe] + 1 : 0) : RANG[o.rampe || 'bois']; v[c++] = o.x || 0;
        }
      }
      b.n = c; for (i = 0; i < K - 1; i++) { var z = base + i * 2, I = b.i; I[b.m++] = z; I[b.m++] = z + 1; I[b.m++] = z + 2; I[b.m++] = z + 1; I[b.m++] = z + 3; I[b.m++] = z + 2; }
      if (o.ombre) this.lot('r', 2, a, b.m - a); if (!o.noue) this.lot('r', 1, a, b.m - a);
    },
    vivant: function (nom, f) { this.lots.push({ p: 'v', nom: nom, f: f }); },   // f(g, T) : T, secondes de vie depuis son arrivée ; 0 sur une image fixe
    portrait: function (o) { this.lots.push({ p: 'm', o: o }); },   // le méditant, posé à son rang : {x, y, l, h, al}
    groupe: function (f) {   // plusieurs rubans soudés : un seul contour autour de leur réunion
      var a = this.r.m; f(); this.lot('r', 0, a, this.r.m - a); this.lots.push({ p: 'r', passe: 1, a: a, n: this.r.m - a });
    },
    feuillage: function (T, o) {   // T : [x, y, demi-largeur, rapport, ton, graine, opacité] du plus bas au plus haut ; une touffe pas encore née garde son rang, à taille nulle
      var b = this.t, a = b.m, par = o.par || 7, G = [], i, k; if (!T.length) return; this.place(b, T.length * 64, T.length * 6);
      for (i = 0; i < T.length; i++) {
        var t = T[i], v = b.v, c = b.n, z = c / 16, f = t[5] % (COL * LIG), mi = (t[5] * 7) % 3 ? 1 : -1, gr = Math.floor(i / par); if (t[2] < .6) continue;
        for (k = 0; k < 4; k++) {
          v[c++] = t[0]; v[c++] = t[1]; v[c++] = t[2]; v[c++] = t[2] * t[3] / .71; v[c++] = (k & 1 ? 1 : -1) * 1.5; v[c++] = (k & 2 ? 1 : -1) * 1.5; v[c++] = f % COL; v[c++] = Math.floor(f / COL);
          v[c++] = (t[5] * .618) % 1; v[c++] = t[4]; v[c++] = (o.contour || 2.6) * Math.min(1, .38 + t[2] / 75); v[c++] = RANG[o.rampe || 'vert']; v[c++] = mi; v[c++] = o.souple === undefined ? 1 : o.souple; v[c++] = t[6] === undefined ? 1 : t[6]; v[c++] = 0;
        }
        if (!G[gr]) G[gr] = [b.m, 0]; G[gr][1] += 6; b.n = c; b.i.set([z, z + 1, z + 2, z + 1, z + 3, z + 2], b.m); b.m += 6;
      }
      this.lot('t', 0, a, b.m - a); G.forEach(function (g) { if (o.ombre !== 0) this.lots.push({ p: 't', passe: 2, a: g[0], n: g[1] }); this.lots.push({ p: 't', passe: 1, a: g[0], n: g[1] }); }, this);
    }
  };

  // ───────────── formes communes ─────────────
  function feuille(g, x, y, L, l, a, gr, ton, sp, rampe) {
    if (L < 2) return; var P = [], i, t, s = Math.sin(a) / Math.sqrt(Math.sin(a) * Math.sin(a) + .03), ux = Math.sin(a), uy = -Math.cos(a), nx = Math.cos(a), ny = Math.sin(a), b, w;
    for (i = 0; i < 14; i++) { t = i / 13; b = .16 * L * s * Math.sin(t * PI) * .62; w = l * 1.04 * Math.pow(Math.max(0, Math.sin(PI * Math.pow(t, .7))), .86) * (1 - .3 * t * t * t) * (1 + .025 * Math.sin(t * 9 + gr)); P.push([x + t * L * ux - nx * b, y + t * L * uy - ny * b, w, t * L]); }
    g.ruban(P, { mat: 1, rampe: rampe || 'jeune', graine: gr, ton: ton || 0, contour: mix(1.6, 2.5, borne(L / 50, 0, 1)), x: L, souple: sp === undefined ? 3 : sp });
  }
  function trait(g, P, l, q) { var S = courbe(P.map(function (p) { return [p[0], p[1], l / 2 * (p[2] === undefined ? 1 : p[2])]; }), 12); q = q || {}; q.mat = 4; g.ruban(S, q); }
  function rond(g, x, y, a, b, an, q, n) { var P = [], i, c = Math.cos(an || 0), s = Math.sin(an || 0); n = n || 26; for (i = 0; i < n; i++) { var u = -Math.cos(PI * i / (n - 1)); P.push([x + u * a * c, y + u * a * s, b * Math.sqrt(Math.max(0, 1 - u * u)) * (1 - (q.oeuf || 0) * u), (u + 1) * a]); } g.ruban(P, q); }
  function brins(g, x, y, h, n, gr, l) {
    var r = hasard(gr), L = [], k; for (k = 0; k < n; k++) { var q = n > 1 ? (k - (n - 1) / 2) / ((n - 1) / 2) : 0; L.push([-Math.abs(q) + r(-.2, .2), q + r(-.18, .18), r(.72, 1.08), r(-.16, .22)]); } L.sort(function (a, b) { return a[0] - b[0]; });
    L.forEach(function (z, i) { var q = z[1], H = h * z[2] * (1 - .28 * Math.abs(q)), dx = q * h * .62, b = x + q * n * 1.1; g.ruban(courbe([[b, y + 1, l / 2], [b + dx * .25, y - H * .55, l * .42], [b + dx, y - H * (.98 - .25 * Math.abs(q)), .05]], 8), { mat: 3, rampe: 'vert', contour: 1.6, ton: z[3], graine: gr + i, souple: 2.4 }); });
  }
  function fleur(g, x, y, h, r, ouv, rampe, gr) {
    var q = hasard(gr), dx = q(-5, 5), X = x + dx, Y = y - h, a0 = q(0, 1.2), k; g.ruban(courbe([[x, y, 1.2], [x + dx * .3, y - h * .5, 1.1], [X, Y, .9]], 8), { mat: 3, rampe: 'tige', contour: 1.5, ton: 0, graine: gr, souple: 1.6 });
    for (k = 0; k < 5; k++) { var a = a0 + k * 2 * PI / 5, R = r * ouv; if (R > 1) rond(g, X + R * .78 * Math.cos(a), Y + R * .7 * Math.sin(a), R * .62, R * .46, a, { mat: 3, rampe: rampe, contour: 1.5, ton: .12, graine: gr + k }, 9); } if (ouv > .1) rond(g, X, Y, r * .34 * ouv, r * .3 * ouv, 0, { mat: 3, rampe: 'or', contour: 1.4, ton: .1, graine: gr }, 8);
  }
  function champignon(g, x, y, t, i) {
    g.ruban([[x - .5, y, t * .30, 0], [x, y - t * .4, t * .25, t * .4], [x, y - t * .95, t * .20, t * .95]], { mat: 3, rampe: 'blanc', contour: 1.9, ton: .02, graine: i });
    g.ruban(courbe([[x - t * .9, y - t * .80, .1], [x - t * .62, y - t * 1.04, t * .34], [x, y - t * 1.16, t * .44], [x + t * .62, y - t * 1.04, t * .34], [x + t * .9, y - t * .80, .1]], 16), { mat: 6, rampe: 'lampe', contour: 2.2, ton: -.22, graine: i });
    trait(g, [[x - t * .34, y - t * 1.26], [x - t * .20, y - t * 1.30]], 2.4, { rampe: 'blanc', ton: 1 }); trait(g, [[x + t * .14, y - t * 1.36], [x + t * .28, y - t * 1.34]], 2.2, { rampe: 'blanc', ton: 1 });
  }
  function oiseau(g, x, y, s, a, al, i) {
    var c = Math.cos(a), n = Math.sin(a); function R(L) { return L.map(function (p) { return [x + (p[0] * c - p[1] * n) * s, y + (p[0] * n + p[1] * c) * s, p[2]]; }); }
    trait(g, R([[0, .08, 1], [-.12, -.06, 1], [-.55, -.50, 1], [-1, -.28, .3]]), 2.6, { al: al, souple: -s * .32, graine: i * .31 }); trait(g, R([[0, .08, 1], [.14, -.08, 1], [.55, -.48, 1], [1, -.22, .3]]), 2.6, { al: al, souple: s * .32, graine: i * .31 });
  }
  function petale(g, x, y, deg, L, l, cb, ton, gr, q) {   // pétale : sombre à la base, clair vers la pointe ; cb : courbure (radians)
    if (L < 4 || l < 1) return; var n = 22, P = [], a0 = deg * PI / 180, px = x, py = y, i; q = q || {};
    for (i = 0; i < n; i++) {
      var t = i / (n - 1), a = a0 + cb * (t - .25), w = l * Math.pow(Math.max(0, Math.sin(PI * Math.pow(t, .92))), .72) * (1 - .20 * ss(t, .80, 1)) * (1 + .02 * Math.sin(t * 11 + gr));
      w = Math.max(w, l * .30 * (1 - ss(t, 0, .35))); if (i === n - 1) w = 0; P.push([px, py, w, t * L]); px += Math.sin(a) * L / (n - 1); py -= Math.cos(a) * L / (n - 1);
    }
    g.ruban(P, { mat: 2, rampe: q.rampe || 'rose', graine: gr, ton: ton, contour: q.contour || 3, x: q.fonce === undefined ? .30 : q.fonce, souple: q.souple === undefined ? 1.2 : q.souple, al: q.al, ombre: q.ombre === undefined ? 1 : q.ombre });
  }
  function lampion(g, x, y, r, fil, lueur, gr) {   // x, y : accroche ; fil : longueur du fil
    var i, L = [], Y = y + fil + r * 1.15; g.ruban([[x, y - 2, 1, 0], [x + .4, y + fil / 2, 1, fil / 2], [x, Y - r, 1, fil]], { mat: 4 }); if (r < 2) return;
    if (lueur > 0) rond(g, x, Y, r * 2.6, r * 2.6, 0, { mat: 7, rampe: 'lampe', contour: 0, al: .5 * lueur, ton: .8, x: r * 2.6 }, 24);
    for (i = 0; i < 20; i++) { var q = -1 + 2 * i / 19; L.push([x, Y + q * r * 1.1, r * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(q), 2.5)), .5), (q + 1) * r]); } g.ruban(L, { mat: 6, rampe: 'lampe', contour: 2.5, ton: .10, graine: gr, x: 2.5 });
    [-1, 1].forEach(function (d) { var z = Y + d * r * 1.14; g.ruban([[x - r * .42, z, r * .13, 0], [x + r * .42, z, r * .13, r * .84]], { mat: 3, rampe: 'bois', contour: 1.8, ton: -.2, graine: 3 }); });
    [-.14, .02, .17].forEach(function (d) { trait(g, [[x + r * d, Y + r * 1.28], [x + r * d * 1.4, Y + r * 1.7], [x + r * d * 1.7, Y + r * 2.05]], 1.6, { rampe: 'drapr', ton: .5, souple: 1.4 }); });
  }
  var FORMES = { lampion: lampion, feuille: feuille, trait: trait, rond: rond, brins: brins, fleur: fleur, champignon: champignon, oiseau: oiseau, petale: petale };

  // ───────────── une plante dans sa boîte ─────────────
  var V_MOINE = { f: [] }, MW = 10, MH = 26, FILET = new Float32Array((MW + 1) * (MH + 1) * 4);
  function Plante(nom, toile, doux) {   // doux(ok) : installée en plusieurs fois, la page répond entre deux ; sans doux : tout de suite
    var gl = toile.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, preserveDrawingBuffer: false, powerPreference: 'low-power' });
    if (!gl) return;
    var sc = SCENES[nom], g = new Carnet(), moi = this; if (sc.prepare && !sc.pret) { sc.prepare(); sc.pret = true; }
    this.gl = gl; this.sc = sc; this.g = g; this.gv = new Carnet(); this.nes = {}; this.tour = 0; this.toile = toile; this.t = -1;
    this.charge = function () { var F = Plante.formes || (Plante.formes = touffes()); texture(gl, 2, F.w, F.h, gl.RG16F, gl.RG, gl.FLOAT, F.d, false, false); moi.aF = true; };
    this.lance = function () { moi.l = [lance(gl, VR, FR), lance(gl, VT, FT), lance(gl, VM, FM)]; };
    this.installe = function () {
      if (!moi.l) moi.lance(); var l = moi.l; moi.l = null; moi.R = programme(gl, l[0]); moi.T = programme(gl, l[1]);
      var r = new Uint8Array(64 * NR * 4); Object.keys(RAMPES).forEach(function (k) { var P = RAMPES[k], y = RANG[k], x, c, i; for (x = 0; x < 64; x++) { var u = x / 63; i = 0; while (i + 8 < P.length && u > P[i + 4]) i += 4; var f = borne((u - P[i]) / (P[i + 4] - P[i]), 0, 1); for (c = 0; c < 3; c++) r[(y * 64 + x) * 4 + c] = mix(P[i + 1 + c], P[i + 5 + c], f); r[(y * 64 + x) * 4 + 3] = 255; } });
      texture(gl, 0, 512, 512, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, bruit(), true, true); texture(gl, 1, 64, NR, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, r, false, false);
      moi.aF = false; if (sc.touffes) moi.charge();   // les touffes : seulement pour les plantes qui en ont
      [moi.R, moi.T].forEach(function (p) { gl.useProgram(p.p); gl.uniform1i(p.u.uN, 0); gl.uniform1i(p.u.uR, 1); gl.uniform1i(p.u.uA, 2); });
      moi.M = programme(gl, l[2]); gl.useProgram(moi.M.p); gl.uniform1i(moi.M.u.uM, 3); moi.moine = null; if (V_MOINE.ok) moi.portrait(); else if (V_MOINE.i) { V_MOINE.f.push(function () { if (!moi.perdu && !moi.moine) { moi.portrait(); if (moi.vu !== undefined) moi.peins(moi.vu, moi.tv || 0, 0); } }); }
      var fm = gl.createVertexArray(); gl.bindVertexArray(fm); var vm = gl.createBuffer(), xm = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vm); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, xm); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 16, 0); var im = [], a, b; for (b = 0; b < MH; b++) for (a = 0; a < MW; a++) { var z = b * (MW + 1) + a; im.push(z, z + 1, z + MW + 1, z + 1, z + MW + 2, z + MW + 1); } gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(im), gl.STATIC_DRAW); moi.bm = { a: fm, v: vm, n: im.length };
      ['r', 't', 'w'].forEach(function (k) { var a = gl.createVertexArray(), i; gl.bindVertexArray(a); var v = gl.createBuffer(), x = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, v); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, x); for (i = 0; i < 4; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 64, i * 16); } moi['b' + k] = { a: a, v: v, x: x }; });
      gl.enable(gl.BLEND); gl.clearColor(0, 0, 0, 0); moi.t = -1;
    };
    var nee = !doux; function nait(ok) { if (!nee) { nee = true; doux(ok); } }
    function pose() { try { moi.installe(); return true; } catch (e) { if (window.console) console.error(e); moi.gl = null; return false; } }
    if (!doux) pose();
    else {
      this.lance(); var fini = gl.getExtension('KHR_parallel_shader_compile'), tours = 0;
      (function attends() {
        if (moi.perdu) return;
        if (fini && ++tours < 150 && moi.l && moi.l.some(function (l) { return !gl.getProgramParameter(l.p, fini.COMPLETION_STATUS_KHR); })) { window.setTimeout(attends, 16); return; }
        if (!pose()) { nait(false); return; } window.setTimeout(function () { if (!moi.perdu) nait(true); }, 0);
      })();
    }
    toile.addEventListener('webglcontextlost', function (e) { e.preventDefault(); moi.perdu = true; moi.l = null; }); toile.addEventListener('webglcontextrestored', function () { moi.perdu = false; moi.installe(); if (moi.vu !== undefined) moi.peins(moi.vu, 0, 0); nait(true); });
  }
  /* 19-12 : sur iPhone, l'image n'arrive pas toujours dans la carte graphique (rectangle noir) : relue en tout petit, puis renvoyée par une copie ; sans elle, le moine n'est pas dessiné. */
  Plante.prototype.portrait = function () {
    var I = V_MOINE.i, c, moi = this; this.envoie(I); if (this.vientBien(I)) { this.ratesM = 0; return; }
    c = document.createElement('canvas'); c.width = I.naturalWidth || I.width; c.height = I.naturalHeight || I.height; c.getContext('2d').drawImage(I, 0, 0); this.envoie(c); if (this.vientBien(I)) { this.ratesM = 0; return; }
    this.moine = null; this.ratesM = (this.ratesM || 0) + 1; if (this.ratesM < 6) setTimeout(function () { if (!moi.perdu && !moi.moine) { moi.portrait(); if (moi.moine && moi.vu !== undefined) moi.peins(moi.vu, moi.tv || 0, 0); } }, 140 * this.ratesM);
  };
  Plante.prototype.vientBien = function (I) {
    var gl = this.gl, n = 0, w = I.naturalWidth || I.width, h = I.naturalHeight || I.height, f = gl.createFramebuffer(), p, i, mi = 255, ma = 0; while (Math.max(w, h) >> n > 32) n++; w = Math.max(1, w >> n); h = Math.max(1, h >> n);
    gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, this.moine, n);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE) { p = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, p); for (i = 3; i < p.length; i += 4) { if (p[i] < mi) mi = p[i]; if (p[i] > ma) ma = p[i]; } }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteFramebuffer(f); return ma - mi > 60;
  };
  Plante.prototype.envoie = function (source) { if (this.moine) this.gl.deleteTexture(this.moine); var gl = this.gl; gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); var t = this.moine = gl.createTexture(); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, source); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); };
  /* Le méditant respire : le ventre et la poitrine se gonflent, les épaules et la tête montent un peu ; les jambes ne bougent pas. b : souffle, 0 (vide) à 1 (plein) ; n : léger salut de la tête */
  Plante.prototype.medite = function (o, b, n) {
    var F = FILET, c = 0, i, j, gl = this.gl; for (j = 0; j <= MH; j++) {
      var v = j / MH, haut = 1 - ss(v, .36, .72), buste = ss(v, .28, .42) * (1 - ss(v, .58, .76)), tete = 1 - ss(v, .26, .36);
      for (i = 0; i <= MW; i++) { var u = i / MW, x = (u + (u - .44) * .030 * b * buste) * o.l, y = (v - .0165 * b * haut) * o.h, dx = x - .42 * o.l, dy = y - .31 * o.h; F[c++] = o.x + x - dy * n * tete; F[c++] = o.y + y + dx * n * tete; F[c++] = u; F[c++] = v; }
    }
    gl.useProgram(this.M.p); gl.uniform1f(this.M.u.uAl, o.al); gl.bindVertexArray(this.bm.a); gl.bindBuffer(gl.ARRAY_BUFFER, this.bm.v); gl.bufferData(gl.ARRAY_BUFFER, F, gl.DYNAMIC_DRAW); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.drawElements(gl.TRIANGLES, this.bm.n, gl.UNSIGNED_SHORT, 0);
  };
  Plante.prototype.peins = function (t, temps, force) {   // t : jours ; temps : secondes, pour le vent ; force : 0 (calme) à 1
    var gl = this.gl, g = this.g, w = this.toile.width, h = this.toile.height, moi = this; if (this.perdu) return; this.vu = t;
    this.tour = (this.tour || 0) + force * (this.tv === undefined ? temps : borne(temps - this.tv, 0, .1)); this.tv = temps;   // ce qui tourne avance avec le vent et s'arrête avec lui
    if (t !== this.t) {
      g.vide(); this.sc.dessine(t, g); this.t = t; if (g.t.m && !this.aF) this.charge(); var la_ = {}; g.lots.forEach(function (l) { if (l.p === 'v') la_[l.nom] = moi.nes[l.nom] === undefined ? moi.tour : moi.nes[l.nom]; }); this.nes = la_;   // chaque être garde le moment de son arrivée ; s'il n'est pas encore né, il repartira de zéro
      ['r', 't'].forEach(function (k) { var b = g[k], B = moi['b' + k]; gl.bindVertexArray(B.a); gl.bindBuffer(gl.ARRAY_BUFFER, B.v); gl.bufferData(gl.ARRAY_BUFFER, b.v.subarray(0, b.n), gl.DYNAMIC_DRAW); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, b.i.subarray(0, b.m), gl.DYNAMIC_DRAW); });
    }
    var gv = this.gv; gv.vide(); g.lots.forEach(function (l) { if (l.p !== 'v') return; gv.lots.push({ p: 'x', n: 0 }); l.d = gv.lots.length; l.f(gv, moi.tour - moi.nes[l.nom], moi); l.k = gv.lots.length; });
    if (gv.r.m) { var bw = this.bw, vr = gv.r; gl.bindVertexArray(bw.a); gl.bindBuffer(gl.ARRAY_BUFFER, bw.v); gl.bufferData(gl.ARRAY_BUFFER, vr.v.subarray(0, vr.n), gl.DYNAMIC_DRAW); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, vr.i.subarray(0, vr.m), gl.DYNAMIC_DRAW); }
    gl.viewport(0, 0, w, h); gl.clear(gl.COLOR_BUFFER_BIT); var la = null, om = null;
    [this.R, this.T].forEach(function (p) { gl.useProgram(p.p); gl.uniform4f(p.u.uV, temps, force, moi.sc.sol, moi.tour * .75); gl.uniform1f(p.u.uPx, W / w); });
    function lot(l, vif) {
      if (l.p === 'x') return; if (l.p === 'v') { for (var i = l.d; i < l.k; i++) lot(gv.lots[i], 1); return; }
      if (l.p === 'm') { if (moi.moine && l.o.al > 0) { var T = moi.tour - (moi.nes.souffle === undefined ? moi.tour : moi.nes.souffle); moi.medite(l.o, V_souffle(T), .011 * Math.sin(T * .43) * ss(T, 0, 6)); la = om = null; } return; }
      var p = l.p === 'r' ? moi.R : moi.T, o = l.passe === 2, cle = vif ? 'w' : l.p; if (la !== cle) { gl.useProgram(p.p); gl.bindVertexArray(moi['b' + cle].a); la = cle; }
      if (o !== om) { if (o) gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); else gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); om = o; }   // une ombre ne tombe que sur la plante, jamais sur le ciel
      gl.uniform1i(p.u.uPasse, l.passe); gl.drawElements(gl.TRIANGLES, l.n, gl.UNSIGNED_INT, l.a * 4);
    }
    g.lots.forEach(function (l) { lot(l, 0); });
  };
  Plante.prototype.image = function (t) { var n = this.nes, r = this.tour, v = this.tv; this.nes = {}; this.t = -1; this.peins(t, v || 0, 0); this.nes = n; this.tour = r; this.tv = v; this.t = -1; };   // une image fixe du jour t : chacun est à sa place du jour, puis la vie reprend son fil
  function portrait(src) { var i = V_MOINE.i = new Image(); i.onload = function () { V_MOINE.ok = true; V_MOINE.f.splice(0).forEach(function (f) { f(); }); }; i.src = src; }   // le méditant, décodé dès la lecture du fichier
  function V_souffle(T) { if (T <= 0) return 0; var q = T % 8.4 / 8.4; return q < .40 ? ss(q, 0, .40) : 1 - ss(q, .46, .96); }   // inspire 3,4 s, une courte pause, expire 4,2 s

  /* 24-12 (Edouard : « augmente significativement vitesse ») : ce que la plante doit calculer avant de naître se fait par morceaux de quelques
     millièmes de seconde, l'un après l'autre. La page répond entre deux. Une seule préparation à la fois : la suivante trouve tout prêt. */
  var FILE = [], enRoute = false, port = window.MessageChannel ? new window.MessageChannel() : null, apres = null;
  if (port) port.port1.onmessage = function () { var f = apres; apres = null; if (f) f(); };
  function cede(f) { if (port) { apres = f; port.port2.postMessage(0); } else window.setTimeout(f, 0); }   // la page passe devant, puis le calcul reprend
  function* pas(sc) {
    if (sc.prepare && !sc.pret) { sc.prepare(); sc.pret = true; yield; }
    if (!BRUIT) yield* bruitPas();
    if (sc.touffes && !Plante.formes) Plante.formes = yield* touffesPas();
  }
  function prepare(nom, fin) {
    FILE.push([pas(SCENES[nom]), fin]); if (enRoute) return; enRoute = true; cede(suite);
    function suite() {
      var q = FILE[0], d = window.performance.now(), r; if (!q) { enRoute = false; return; }
      try { do r = q[0].next(); while (!r.done && window.performance.now() - d < 6); } catch (e) { if (window.console) console.error(e); r = { done: true }; }
      if (r.done) { FILE.shift(); q[1](); } cede(suite);
    }
  }

  window.MDO_VIVANT = { scene: function (nom, s) { SCENES[nom] = s; }, scenes: SCENES, Plante: Plante, prepare: prepare, W: W, H: H, o: { borne: borne, ss: ss, mix: mix, hasard: hasard, suite: suite, eclot: eclot, courbe: courbe, lire: lire, souffle: V_souffle }, formes: FORMES, portrait: portrait };
})();

/* Le méditant des dessins d'Edouard (fonds/moine.webp). */
MDO_VIVANT.portrait("data:image/webp;base64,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");

/* Les êtres vivants des défis (18-12-2026, demande d'Edouard) : les carpes nagent, la tortue avance, les oiseaux et la grue traversent le ciel,
   la libellule et les papillons volettent, le méditant respire. Ils bougent sans cesse tant que le vent souffle ; la plante, elle, ne change qu'avec les jours.
   T : secondes de vie depuis l'arrivée de l'animal. À T = 0, chacun est à la place qu'il a sur l'image du jour. */
(function () {
  'use strict';
  var V = window.MDO_VIVANT, o = V.o, ss = o.ss, mix = o.mix, borne = o.borne, lire = o.lire, courbe = o.courbe, PI = Math.PI, DEG = PI / 180;
  var f_ = V.formes, trait = f_.trait, rond = f_.rond, petale = f_.petale;
  function mod(a, n) { return ((a % n) + n) % n; }

  // ───────────── chemins ─────────────
  // un circuit fermé, mesuré : deux lignes droites et deux demi-tours dont la courbure monte et descend doucement. sens : 1 tourne à droite, -1 à gauche ; e : écrasement (perspective)
  // avant le départ (s < 0), l'animal arrive de loin par une courbe douce (kk)
  function circuit(x, y, cap, droit, virage, sens, e, kk, d0) {
    var H = droit + virage, n = Math.round(2 * H / 4), ds = 2 * H / n, S = [], a = cap, X = x, Y = y, s = 0, i, q, k;
    for (i = 0; i <= n; i++) { S.push([X, Y, 0, 0]); q = ((d0 || 0) + s + ds / 2) % H; k = sens * (q < droit ? .0010 * Math.sin(2 * PI * q / droit) : PI / virage * (1 - Math.cos(2 * PI * (q - droit) / virage))) * ds / 2; a += k; X += Math.cos(a) * ds; Y += Math.sin(a) * ds; a += k; s += ds; }
    s = 0; S.forEach(function (p, i) { p[1] = y + (p[1] - y) * e; if (i) s += Math.hypot(p[0] - S[i - 1][0], p[1] - S[i - 1][1]); p[3] = s; });
    var ux = S[1][0] - x, uy = S[1][1] - y, l = Math.hypot(ux, uy); ux /= l; uy /= l;
    return { S: S, L: s, lit: function (q) { if (q >= 0) return lire(S, q % s); q = -q; return [x - ux * q, y - uy * q + (kk || 0) * q * q]; } };
  }
  function allure(T, v, f) { return v * (T + .34 * (Math.sin(.41 * T + f) - Math.sin(f)) / .41 + .16 * (Math.sin(.97 * T + 2 * f) - Math.sin(2 * f)) / .97); }   // une nage qui accélère puis se laisse glisser
  // un va-et-vient de x0 à x1 : rend la place, l'orientation c (1 vers la droite, -1 vers la gauche, entre les deux l'animal se tourne vers nous) et le chemin fait
  function vaEtVient(T, x0, x1, v, tv) {
    var d = Math.abs(x1 - x0) / v, P = d + tv, n = Math.floor(T / P), q = T - n * P, c0 = (x1 > x0 ? 1 : -1) * (n % 2 ? -1 : 1), a = n % 2 ? x1 : x0, w = borne((q - d) / tv, 0, 1), I = tv * (w - 2 * (w * w * w - w * w * w * w / 2));
    return { x: a + c0 * v * (Math.min(q, d) + I), c: c0 * (1 - 2 * ss(w, 0, 1)), d: n * (P * v - tv * v * .4) + v * (Math.min(q, d) + tv * w * .6) };
  }

  // ───────────── la carpe : son échine suit le chemin de sa tête, son corps ondule, elle roule d'un flanc sur l'autre dans les virages ─────────────
  function carpe(g, lit, s, L, gr, al, T, ton) {
    var n = 34, K = 1.26, Q = [], P = [], N = [], i, u, w, p, a, om = s / (L * .60) * 2 * PI + T * .9, tx, ty, l, tc, ch;
    for (i = 0; i < n; i++) Q.push(lit(s - i / (n - 1) * K * L));
    for (i = 0; i < n; i++) {
      p = Q[Math.max(0, i - 1)]; a = Q[Math.min(n - 1, i + 1)]; tx = a[0] - p[0]; ty = a[1] - p[1]; l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l; u = i / (n - 1) * K; N.push([-ty, tx, tx, ty]);
      w = L * (.008 + .060 * Math.pow(u / K, 1.7)) * Math.sin(u * 5.6 - om + .4); P.push([Q[i][0] - ty * w, Q[i][1] + tx * w, 0, u * L]);
      var t = Math.min(1, u); P[i][2] = L * .135 * Math.pow(Math.sin(PI * borne(t * .86 + .10, 0, 1)), .75) * (1 - .5 * ss(t, .45, 1)) * Math.sqrt(borne(t / .10, 0, 1)); if (u > .96) P[i][2] = Math.max(P[i][2], L * (.022 + .135 * Math.pow(borne((u - .96) / .27, 0, 1), .8)));
    }
    tc = N[Math.round(.34 / K * (n - 1))]; ch = -tc[2]; var ro = borne(ch * 1.9, -1, 1), cap;   // ch : 1 quand elle nage vers la droite
    function nageoire(u, b, da, l, w, gg) { var k = Math.round(u / K * (n - 1)), q = P[k], m = N[k]; cap = Math.atan2(-m[2], m[3]) / DEG; petale(g, q[0] + m[0] * b * ro, q[1] + m[1] * b * ro, cap + 180 + da * ro, l, w, 0, .30, gg, { rampe: 'koi', contour: L < 130 ? 1.6 : 1.9, fonce: .10, ombre: 0, al: al, souple: 0 }); }
    nageoire(.40, L * .10, 28 + 5 * Math.sin(om * .5), L * .30 * mix(.55, 1, Math.abs(ro)), L * .075, gr + 5);
    g.ruban(P, { mat: 10, rampe: 'koi', graine: gr, ton: ton || 0, contour: L < 60 ? 1.5 : L < 130 ? 1.9 : 2.5, al: al, x: L, u: ro, souple: 0 });
    nageoire(.30, -L * .085, -50 + 15 * Math.sin(om * .5 + 1.2), L * .20, L * .05, gr + 6);
  }

  // ───────────── la tortue ─────────────
  // x, y : milieu du dessous de la carapace ; R : demi-longueur ; c : orientation (1 droite, -1 gauche) ; d : chemin fait ; mode 'nage' ou 'marche' ; sol : fonction du sol sous les pattes
  function tortue(g, x, y, R, c, d, T, mode, al, pente) {
    var nage = mode === 'nage', ac = Math.abs(c), sg = c < 0 ? -1 : 1, a = R * Math.sqrt(c * c + .44 * (1 - c * c)), H = R * .80, ca = Math.cos(pente || 0), sa = Math.sin(pente || 0), ct = borne(R / 16, 1.1, 2.4), ph = d / (R * 1.5) * 2 * PI, k, i, P, q;
    function pt(X, Y) { return [x + (X * ca - Y * sa * sg) , y - (Y * ca + X * sa * sg)]; }   // X vers la droite de l'écran, Y vers le haut
    function bande(F, opt) { var L = F.map(function (f) { var z = pt(f[0], f[1]); return [z[0], z[1], f[2]]; }), s = 0; if (L.length < 8) L = courbe(L, 14); else L.forEach(function (z, i) { if (i) s += Math.hypot(z[0] - L[i - 1][0], z[1] - L[i - 1][1]); z[3] = s; }); opt.al = al; opt.souple = 0; g.ruban(L, opt); }
    function ligne(F, e, opt) { opt = opt || {}; opt.al = (opt.al || 1) * al; trait(g, F.map(function (z) { var q = pt(z[0], z[1]); return [q[0], q[1], z[2]]; }), e, opt); }
    function patte(av, pres, dph) {   // av : 1 devant, -1 derrière ; pres : de notre côté
      var f = ph + dph, hx = c * av * R * .58 + (pres ? 1 : -1) * (1 - ac) * R * .34, dx, lv;
      if (nage) {
        var b = Math.sin(T * (av > 0 ? 1.7 : 1.5) + (pres ? 0 : .5) + (av > 0 ? 0 : 1.8)), lg = R * (av > 0 ? .92 : .56), an = (av > 0 ? -38 : -62) + (av > 0 ? 30 : 20) * b;   // palmes : angle sous l'horizontale, vers l'arrière
        var X = -Math.cos(an * DEG) * lg * (c === 0 ? .01 : mix(.25, 1, ac)) * sg, Y = Math.sin(an * DEG) * lg; bande([[hx, R * .20, R * .10], [hx + X * .35, R * .20 + Y * .30, R * .17], [hx + X * .75, R * .20 + Y * .72, R * .13], [hx + X, R * .20 + Y, R * .02]], { mat: 3, rampe: 'peau', contour: ct, ton: pres ? .06 : -.10, graine: 11 + av }); return;
      }
      dx = c * R * .20 * Math.sin(f); lv = Math.max(0, Math.cos(f)) * R * .11;
      bande([[hx - c * R * .03, R * .22, R * .14], [hx + dx * .55, R * .03 + lv * .6, R * .15], [hx + dx + c * R * .04, -R * .10 + lv, R * .15], [hx + dx + c * R * .07, -R * .20 + lv, R * .05]], { mat: 3, rampe: 'peau', contour: ct, ton: pres ? .06 : -.10, graine: 11 + av, coupe: 1 });
    }
    function tete() {
      var rr = R * (.30 + .05 * Math.sin(T * .7)), hx = c * (R * 1.04 + rr), hy = R * (nage ? .40 : .58) + R * .035 * Math.sin(T * 1.1), w = pt(hx, hy), l = 1 - ac;
      bande([[c * R * .62, R * .26, R * .17], [c * R * .98, R * (nage ? .30 : .36), R * .155], [hx - c * R * .06, hy - R * .04, R * .15]], { mat: 3, rampe: 'peau', contour: ct, ton: .02, graine: 5, coupe: 1 });
      rond(g, w[0], w[1], R * .27, R * .215, (nage ? .02 : -.10) * -sg, { mat: 3, rampe: 'peau', contour: ct, ton: .10, graine: 6, al: al }, 18);
      [1, -1].forEach(function (z) { if (z < 0 && l < .25) return; var e = pt(hx + c * R * .09 + z * l * R * .12, hy + R * .055); rond(g, e[0], e[1], R * .052, R * .058, 0, { mat: 4, contour: 0, al: al }, 8); });
      if (l < .7) ligne([[hx + c * R * .25, hy - R * .05, .5], [hx + c * R * .15, hy - R * .095, 1], [hx + c * R * .02, hy - R * .075, .4]], ct * .75);
    }
    if (nage) { patte(1, 0, PI); patte(-1, 0, 0); } else { patte(1, 0, PI); patte(-1, 0, 0); }
    ligne([[-c * R * .9, R * .20, 1], [-c * R * 1.14, R * .12, .7], [-c * R * 1.26, R * .03, .2]], R * .13, { rampe: 'peau', ton: .5 }); if (ac > .72) tete();
    // la carapace : un dôme, un bord clair, des écailles à la plume
    P = []; for (i = 0; i < 30; i++) { q = -1 + 2 * i / 29; var yt = R * .16 + H * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(q), 2.35)), .62), yb = R * .13 - R * .05 * (1 - q * q); P.push([q * a, (yt + yb) / 2, Math.max(.4, (yt - yb) / 2)]); } bande(P, { mat: 6, rampe: nage ? 'ecaille' : 'gaine', contour: ct * 1.15, ton: nage ? .02 : .12, graine: 3, x: 0 });
    function dome(q, h) { return R * .16 + H * h * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(q), 2.35)), .62); }
    P = []; for (i = 0; i <= 10; i++) { q = -.90 + 1.80 * i / 10; P.push([q * a, dome(q, .50), i % 10 ? 1 : .4]); } ligne(P, ct * .85);
    [-.56, -.19, .19, .56].forEach(function (z) { ligne([[z * a, dome(z, .50)], [z * a * .93, dome(z * .93, .74)], [z * a * .74, dome(z * .74, .97), .5]], ct * .75); });
    [-.72, -.38, 0, .38, .72].forEach(function (z) { ligne([[z * a, dome(z, .50), .8], [z * a * 1.06, R * .20, .6]], ct * .65); });
    if (nage) [-.38, 0, .38].forEach(function (z) { ligne([[z * a - R * .08, dome(z, .80), .3], [z * a + R * .01, dome(z, .84), 1], [z * a + R * .09, dome(z, .79), .3]], ct * 1.1, { rampe: 'ecaille', ton: .95, al: .8 }); });
    else [[-.375, .70, .11], [0, .71, .125], [.375, .70, .11], [-.56, .37, .085], [-.19, .37, .10], [.19, .37, .10], [.56, .37, .085]].forEach(function (z) { var q = pt(z[0] * a, dome(z[0], z[1])); rond(g, q[0], q[1], R * z[2] * Math.max(.5, a / R), R * z[2] * .82, 0, { mat: 3, rampe: 'bois', contour: 0, ton: -.14, al: .80 * al, graine: 9 }, 10); });
    P = []; for (i = 0; i < 16; i++) { q = -1 + 2 * i / 15; P.push([q * a * 1.06, R * .135 + R * .07 * Math.pow(Math.abs(q), 3), R * .075]); } bande(P, { mat: 5, rampe: nage ? 'gaine' : 'ocre', contour: ct * .9, x: R * .30, ton: nage ? .05 : -.02, graine: 4 });
    if (ac <= .72) tete(); patte(-1, 1, PI); patte(1, 1, 0);
  }

  // ───────────── la grue blanche, ailes bordées de noir ─────────────
  function grue(g, x, y, s, sens, T, al) {
    var ba = T * 2 * PI * .92, vol = .55 + .45 * ss(Math.sin(T * .52 + .6), -.55, .1), fi = (12 + 38 * Math.sin(ba) * vol) * DEG, pli = -30 * Math.cos(ba) * vol * DEG, i, k; y += s * 4.5 * Math.cos(ba) * vol;
    function R(X, Y) { return [x + sens * X * s, y - Y * s]; } var ct = borne(s * 1.9, 1.2, 2.3);
    function bande(F, opt) { var L = courbe(F.map(function (z) { var q = R(z[0], z[1]); return [q[0], q[1], z[2] * s]; }), F.length < 4 ? 7 : 16); opt.al = al; opt.souple = 0; g.ruban(L, opt); }
    function ligne(F, e, opt) { opt = opt || {}; opt.al = al; trait(g, F.map(function (z) { var q = R(z[0], z[1]); return [q[0], q[1], z[2]]; }), e, opt); }
    function aile(pres) {
      var X = pres ? 3 : 9, Y = 5, n = 12, lg = 0, A = [], d = 70 / (n - 1), h = pres ? -.46 : .34, t; for (i = 0; i < n; i++) { t = i / (n - 1); var th = fi + pli * t; A.push([X, Y, th]); var ex = d * (h * Math.cos(th) - .16), ey = d * (Math.sin(th) + (pres ? -.15 : .16) * Math.cos(th)); X += ex; Y += ey; if (i < n - 1) lg += Math.hypot(ex, ey); }
      var mo = A[n - 1][1] - A[0][1], cote = mo < 0 ? -1 : 1, pl = mix(.22, 1, ss(Math.abs(mo) / 70, .03, .34)), fe = mix(.34, 1, ss(lg / 70, .18, .62)) * pl, fw = mix(.34, 1, ss(lg / 70, .18, .62)) * mix(.55, 1, pl);   // aile vue par la tranche : elle s'amincit, puis montre son autre côté
      function arriere(k) { var p = A[Math.max(0, k - 1)], q = A[Math.min(n - 1, k + 1)], tx = q[0] - p[0], ty = q[1] - p[1], l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l; return [-ty * cote, tx * cote, tx, ty]; }   // vers le bord de fuite
      [[2, 22, .15], [3, 24, .3], [5, 26, .5], [6, 27, .7], [8, 28, 1], [9, 28, 1.5], [10, 27, 2.2], [11, 25, 3.4]].forEach(function (z, m) { k = z[0]; var b = arriere(k), vx = b[0] + b[2] * z[2] * .5, vy = b[1] + b[3] * z[2] * .5, l = Math.hypot(vx, vy); vx *= fe / l; vy *= fe / l; bande([[A[k][0], A[k][1], 3.4], [A[k][0] + vx * z[1] * .5, A[k][1] + vy * z[1] * .5, 4.4], [A[k][0] + vx * z[1], A[k][1] + vy * z[1], .4]], { mat: 3, rampe: 'encre', contour: ct * .55, ton: pres ? .06 : .16, graine: m }); });
      var B = A.map(function (p, i) { var b = arriere(i), t = i / (n - 1), w = fw * mix(8.5, 9.5, ss(t, 0, .4)) * Math.pow(Math.max(0, 1 - Math.pow(t, 5)), .6); return [p[0] + b[0] * w * .62, p[1] + b[1] * w * .62, w]; }); bande(B, { mat: 3, rampe: 'blanc', contour: ct * .9, ton: pres ? .22 : .06, graine: 8, coupe: 1 });
      [4, 6, 8].forEach(function (k) { var b = arriere(k), p = A[k]; if (fe > .8) ligne([[p[0] + b[0] * 5, p[1] + b[1] * 5, .3], [p[0] + b[0] * 14, p[1] + b[1] * 14, 1]], ct * .5); });
    }
    aile(0); ligne([[-20, 1, 1], [-42, -3, .9], [-66, -5, .6]], s * 2.2); ligne([[-20, -1, 1], [-41, -6, .9], [-63, -9, .6]], s * 2);
    bande([[-30, 2, .6], [-24, 1.6, 4.6], [-10, .6, 8.6], [6, .6, 9.2], [18, 2.4, 6.2], [26, 5, 3.6]], { mat: 3, rampe: 'blanc', contour: ct, ton: .22, graine: 1 }); bande([[-36, 2.6, .4], [-28, 2.4, 3.8], [-17, 1.6, 4.6]], { mat: 3, rampe: 'encre', contour: ct * .6, ton: .05, graine: 2 });
    bande([[20, 3.4, 4.6], [33, 6.4, 3.1], [46, 7.2, 2.6], [58, 9.6, 2.5]], { mat: 3, rampe: 'blanc', contour: ct * .9, ton: .22, graine: 3, coupe: 1 }); ligne([[30, 4.6, .4], [42, 6, 1], [54, 7.6, .6]], s * 3, { rampe: 'encre', ton: .1 });
    var h = R(62, 10.6), c = R(62.5, 13.6); rond(g, h[0], h[1], 5.4 * s, 4 * s, -sens * .16, { mat: 3, rampe: 'blanc', contour: ct * .9, ton: .24, al: al }, 12); rond(g, c[0], c[1], 3.4 * s, 1.7 * s, -sens * .1, { mat: 3, rampe: 'drapr', contour: ct * .5, ton: .1, al: al }, 8);
    ligne([[66, 10.4, 1], [74, 10.2, .9], [84, 9.2, .3]], s * 2.6, { rampe: 'gaine', ton: .5 }); ligne([[66, 9.3, .5], [75, 9, .8], [84, 8.8, .3]], ct * .55); var e = R(63.6, 11.4); rond(g, e[0], e[1], .95 * s, .95 * s, 0, { mat: 4, contour: 0, al: al }, 6);
    aile(1);
  }
  /* La grue passe : elle entre d'un côté, traverse, revient plus tard dans l'autre sens. H : [hauteur aller, hauteur retour] ; v : vitesse en points par seconde */
  function passage(g, T, a, v, pause, H, s, al) {
    var D = 1080 + 260, P = D / v + pause, q = T - a; if (q < 0) return; var n = Math.floor(q / P), w = q - n * P, sens = n % 2 ? -1 : 1, u = w * v; if (u > D) return;
    grue(g, sens > 0 ? -130 + u : 1210 - u, H[n % 2] - 26 * Math.sin(PI * u / D) + 5 * Math.sin(w * .9), s, sens, w + n * 1.7, al);
  }

  // ───────────── les petits oiseaux au trait ─────────────
  function oiseau(g, x, y, s, a, al, i, bat) {   // bat : -1 ailes hautes (repos), 1 ailes basses
    var c = Math.cos(a), n = Math.sin(a), b = (bat + 1) / 2, ym = mix(-.50, .14, b), yt = mix(-.28, .50, b), xt = mix(1, .86, b); function R(L) { return L.map(function (p) { return [x + (p[0] * c - p[1] * n) * s, y + (p[0] * n + p[1] * c) * s, p[2]]; }); }
    trait(g, R([[0, .08, 1], [-.12, -.06, 1], [-.55, ym, 1], [-xt, yt, .3]]), 2.6, { al: al, graine: i * .31 }); trait(g, R([[0, .08, 1], [.14, -.08, 1], [.55, ym + .02, 1], [xt, yt + .06, .3]]), 2.6, { al: al, graine: i * .31 });
  }
  function battement(T, i) { var q = Math.sin(T * .62 + i * 1.9 + 1.2), b = ss(q, -.35, .25); return -1 + (1 - Math.cos(T * 2 * PI * (2.1 + .23 * i))) * b; }   // quelques coups d'ailes, puis un vol plané
  /* Une petite troupe : L : [[x, y, taille, naissance de 0 à 1]…], elle file vers la droite (v > 0) ou la gauche, sort de l'image et revient */
  function troupe(g, T, L, v) {
    L.forEach(function (z, i) { if (z[3] <= 0) return; var D = 1260, x = z[0] + v * T, n = Math.floor((x + 90) / D), X = mod(x + 90, D) - 90, d = Math.abs(v) * T; oiseau(g, X + 7 * Math.sin(T * .7 + i) - 7 * Math.sin(i), z[1] - 20 * (Math.cos(i * .2) - Math.cos(d / 190 + i * .2)) + 4 * (Math.sin(T * 1.1 + i * 2) - Math.sin(i * 2)) + (n ? [0, 38, -22, 16][Math.abs(n) % 4] : 0), z[2], -.1 + .05 * Math.sin(T * .6 + i), z[3], i, battement(T, i)); });
  }
  // aller d'un point à l'autre, se poser un moment sur place, repartir : rend [x, y, élan de 0 à 1, direction du trajet]
  function etapes(T, W, vol, pose) { var P = vol + pose, n = Math.floor((T + vol) / P), q = T + vol - n * P, a = W[mod(n - 1, W.length)], b = W[mod(n, W.length)], u = n ? ss(q, 0, vol) : 1; if (!n) b = W[0]; return [mix(a[0], b[0], u), mix(a[1], b[1], u) - 34 * Math.sin(PI * u) * (n ? 1 : 0), n ? Math.sin(PI * borne(q / vol, 0, 1)) : 0, Math.atan2(b[1] - a[1], b[0] - a[0])]; }

  /* La libellule vole de place en place ; ses ailes vibrent. W : places ; an : inclinaison au repos */
  function libellule(g, T, W, t, an, vol, pose) {
    var E = etapes(T, W, vol, pose), u = E[2], b = .10 + .16 * u, bat = b * Math.sin(T * 40), x = E[0] + 3 * Math.sin(T * 1.3), y = E[1] + 4 * Math.sin(T * 1.9), a = an + (mod(E[3] - an + PI, 2 * PI) - PI) * ss(u, 0, .7), c = Math.cos(a), s = Math.sin(a); function R(p, q) { return [x + (p * c - q * s) * t, y + (p * s + q * c) * t]; } if (T <= 0) { x = W[0][0]; y = W[0][1]; }
    [-1, 1].forEach(function (z) { [[1.18, 1, .16], [1.86, .90, .17]].forEach(function (w, i) { var p = R(i ? -.06 : .12, 0), d = a + z * (w[0] + bat * (i ? -1 : 1)); petale(g, p[0], p[1], (d + PI / 2) / DEG, w[1] * t, w[2] * t, 0, .22, i, { rampe: 'aile', contour: 1.8, fonce: .08, ombre: 0, al: .92, souple: 0 }); }); });
    var C = [], i; for (i = 0; i < 9; i++) { var v = i / 8, p = R(mix(.2, -1.15, v), .03 * Math.sin(v * 3) + .05 * v * v * Math.sin(T * 1.6)); C.push([p[0], p[1], t * .055 * (1 - .4 * v), v * t]); } g.ruban(C, { mat: 5, rampe: 'paon', contour: 1.9, ton: 0, x: t * .2 }); p = R(.28, 0); rond(g, p[0], p[1], t * .13, t * .12, 0, { mat: 6, rampe: 'paon', contour: 1.9, ton: .1 }, 12);
  }
  /* Le papillon : ses ailes battent en vol, puis s'ouvrent et se ferment doucement quand il se pose */
  function papillon(g, T, W, s, an, rampe, gr, vol, pose, f) {
    var E = etapes(T, W, vol, pose), u = E[2], k = T <= 0 ? 1 : mix(mix(1, .62, ss(T, 0, 1) * (.5 - .5 * Math.cos(T * 1.7 + f))), .58 + .42 * Math.cos(T * 2 * PI * 3.1 + f), ss(u, 0, .35)), x = E[0] + 15 * u * Math.sin(T * 5.1 + f), y = E[1] + 13 * u * Math.sin(T * 6.7 + f), a = an + borne(mod(E[3] / DEG + 90 - an + 180, 360) - 180, -75, 75) * u * .7, c = Math.cos(a * DEG), n = Math.sin(a * DEG);
    function R(p, q) { return [x + p * c - q * n, y + p * n + q * c]; }
    [[-42, 1, .40], [42, 1, .40], [-118, .70, .34], [118, .70, .34]].forEach(function (z, i) { var w = z[0] * DEG, X = Math.sin(w) * k, Y = Math.cos(w); petale(g, x, y, a + Math.atan2(X, Y) / DEG, s * z[1] * Math.hypot(X, Y), s * z[2] * mix(.62, 1, k), z[0] / 160, .06 - .05 * (i > 1) - .10 * (1 - k), gr + i, { rampe: rampe, contour: 1.6, fonce: .22, ombre: 0, souple: 0 }); });
    trait(g, [R(0, s * .34), R(0, 0), R(0, -s * .30)], 3.2); trait(g, [R(0, -s * .28), R(-s * .10, -s * .52), R(-s * .24, -s * .66)], 1.1); trait(g, [R(0, -s * .28), R(s * .10, -s * .52), R(s * .24, -s * .66)], 1.1);
  }

  // une lumière douce derrière le méditant, au rythme de son souffle (nulle sur une image fixe)
  function souffle(g, m, al) { return function (g, T) { var b = o.souffle(T) * ss(T, 0, 5); if (b > .01) rond(g, m.x + m.l * .46, m.y + m.h * .42, m.l * (.78 + .12 * b), m.l * (.78 + .12 * b), 0, { mat: 7, rampe: 'soleil', contour: 0, al: .62 * b * al, ton: .55, x: m.l * (.78 + .12 * b) }, 26); }; }
  function moine(g, t, m) { var al = ss(t, m.de, m.a); if (al <= 0) return; g.vivant('souffle', souffle(g, m, al)); g.portrait({ x: m.x, y: m.y, l: m.l, h: m.h, al: al }); }

  f_.circuit = circuit; f_.allure = allure; f_.vaEtVient = vaEtVient; f_.carpeVive = carpe; f_.tortue = tortue; f_.grue = grue; f_.passage = passage; f_.troupe = troupe; f_.oiseauVif = oiseau; f_.etapes = etapes; f_.moine = moine; f_.libelluleVive = libellule; f_.papillonVif = papillon;
})();

/* Défi de 21 jours : une graine devient un arbre majestueux. Voir croissance.js. */
(function () {
  'use strict';
  var V = window.MDO_VIVANT, o = V.o, ss = o.ss, mix = o.mix, borne = o.borne, suite = o.suite, eclot = o.eclot, courbe = o.courbe, PI = Math.PI, f_ = V.formes, feuille = f_.feuille, trait = f_.trait, rond = f_.rond, brins = f_.brins, fleur = f_.fleur, champignon = f_.champignon, oiseau = f_.oiseau;
  var X0 = 540, Y0 = 1000, GY = 1088, D = {"der":[[502.8,401.5,80.0,0.66,-0.212],[424.1,384.4,76.4,0.727,-0.153],[677.8,414.5,86.0,0.769,-0.261],[629.4,247.5,89.6,0.671,-0.129],[827.5,366.9,78.9,0.769,-0.206],[435.0,241.2,70.6,0.773,-0.085],[291.1,341.3,74.9,0.792,-0.133],[517.7,538.4,75.9,0.695,-0.294],[740.3,297.2,90.7,0.744,-0.237],[618.2,501.2,90.8,0.766,-0.253],[345.3,432.6,91.8,0.74,-0.135],[520.9,236.9,80.1,0.699,-0.08],[445.6,492.7,72.5,0.695,-0.249],[756.6,419.0,70.9,0.719,-0.229],[597.5,426.2,94.9,0.726,-0.258],[363.5,269.0,85.3,0.67,-0.126],[472.9,335.3,92.2,0.754,-0.132],[574.6,289.1,75.3,0.751,-0.101],[694.7,481.2,84.4,0.681,-0.311],[371.6,341.1,97.6,0.785,-0.169],[533.3,474.0,88.5,0.666,-0.2],[705.9,354.7,94.0,0.634,-0.168],[656.9,305.7,78.8,0.646,-0.198],[617.3,366.9,96.7,0.64,-0.163],[289.4,557.1,67.5,0.713,-0.289],[828.9,481.6,95.3,0.797,-0.326],[632.5,558.1,82.2,0.774,-0.321],[216.5,392.1,79.9,0.75,-0.151],[414.0,553.2,73.4,0.666,-0.311],[927.7,494.3,84.0,0.69,-0.392],[726.2,581.2,81.5,0.653,-0.32],[868.3,569.2,95.9,0.641,-0.36],[206.3,527.7,95.0,0.757,-0.23],[280.0,479.8,83.0,0.751,-0.244],[349.1,508.3,73.2,0.626,-0.266],[765.0,517.1,89.9,0.624,-0.293],[868.2,425.4,79.7,0.781,-0.296],[198.2,454.4,91.2,0.648,-0.156]],"dev":[[525.9,276.4,80.1,0.631,0.148],[365.1,332.2,65.9,0.712,0.089],[745.9,332.9,62.5,0.711,0.094],[688.1,145.2,60.5,0.703,0.184],[351.7,160.2,83.5,0.681,0.21],[616.8,427.6,84.7,0.673,-0.007],[347.6,482.3,84.6,0.621,0.009],[750.6,483.0,60.3,0.798,-0.025],[563.8,134.3,69.4,0.78,0.199],[455.6,401.3,81.9,0.665,0.093],[781.6,202.6,76.2,0.632,0.071],[653.3,278.1,67.7,0.766,0.076],[272.6,287.9,63.0,0.658,0.169],[438.2,241.3,62.7,0.627,0.188],[815.3,383.9,73.8,0.793,-0.036],[431.4,132.5,74.3,0.717,0.258],[533.9,419.9,83.6,0.748,0.005],[613.5,194.8,71.7,0.623,0.161],[294.5,426.0,60.3,0.667,0.099],[828.9,313.5,77.9,0.74,0.006],[716.1,229.5,72.8,0.657,0.069],[482.7,331.8,80.5,0.723,0.149],[498.8,159.9,67.3,0.783,0.195],[368.2,227.4,60.8,0.632,0.186],[705.8,430.5,77.9,0.691,-0.033],[272.4,362.1,81.8,0.688,0.163],[545.3,215.5,62.1,0.708,0.115],[569.8,368.4,88.8,0.656,0.099],[373.8,427.9,68.1,0.662,0.081],[664.4,386.5,66.4,0.768,0.079],[633.8,332.2,83.5,0.699,0.06],[786.2,258.1,80.0,0.684,0.129],[426.3,187.8,71.8,0.751,0.224],[253.3,480.7,85.7,0.73,0.063],[826.3,479.7,64.9,0.622,-0.014],[285.7,208.6,70.4,0.754,0.192],[947.7,567.1,60.1,0.725,-0.148],[171.6,605.9,71.5,0.71,0.031],[903.6,368.1,82.7,0.769,0.004],[199.2,359.3,63.1,0.774,0.116],[321.3,568.4,80.8,0.711,-0.03],[852.5,592.9,75.1,0.786,-0.085],[892.0,522.9,62.3,0.751,-0.097],[257.7,599.0,89.0,0.656,-0.033],[211.3,430.2,71.9,0.648,0.101],[806.8,550.0,62.4,0.8,-0.139],[149.9,549.7,62.5,0.793,0.098],[875.2,419.1,85.1,0.666,0.009],[243.3,544.0,73.0,0.671,0.046],[497.0,124.0,61.3,0.68,0.271]]};
  function sol(x) { return 1004 + 6 * Math.sin(x / 170 + .6) + 3 * Math.sin(x / 53); }
  var J = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21];
  var haut = suite([0, .35, 1, 1.6].concat(J.slice(2)), [-88, -84, -38, 6, 40, 104, 172, 246, 322, 386, 424, 452, 480, 507, 534, 560, 586, 612, 637, 660, 682, 702, 720, 738]);   // hauteur de la tige
  var large = suite(J, [.04, .05, .06, .09, .13, .18, .24, .31, .38, .435, .49, .54, .585, .635, .68, .725, .77, .815, .86, .905, .95, 1]);   // largeur de l'arbre
  var gros = suite(J, [.06, .09, .12, .135, .15, .165, .18, .195, .215, .25, .29, .335, .385, .44, .50, .565, .63, .70, .775, .85, .925, 1]);   // épaisseur du bois
  // cinq faisceaux, de la pointe de la racine au bout de la branche : ils se soudent dans le tronc
  var F = [[[512, 1262, 3], [528, 1196, 9], [522, 1130, 17], [545, 1048, 32], [552, 960, 46], [556, 850, 44], [550, 755, 40], [556, 660, 35], [572, 580, 29], [556, 500, 23], [540, 420, 17], [556, 340, 11], [548, 262, 6]],
    [[322, 1250, 3], [352, 1186, 9], [420, 1142, 16], [466, 1060, 28], [514, 970, 42], [530, 855, 40], [522, 760, 37], [500, 680, 33], [470, 610, 28], [420, 545, 22], [384, 470, 17], [340, 400, 11], [318, 336, 6]],
    [[800, 1252, 3], [744, 1190, 9], [684, 1140, 16], [632, 1062, 28], [586, 970, 42], [582, 855, 40], [590, 770, 36], [612, 690, 32], [642, 620, 27], [692, 560, 21], [718, 480, 16], [764, 420, 11], [784, 346, 6]],
    [[112, 1146, 3], [196, 1134, 9], [286, 1084, 17], [392, 1058, 26], [474, 992, 38], [506, 900, 36], [510, 820, 31], [490, 762, 27], [430, 722, 22], [360, 702, 17], [292, 668, 12], [226, 636, 7]],
    [[964, 1156, 3], [884, 1124, 9], [800, 1092, 17], [692, 1060, 26], [618, 992, 38], [602, 900, 35], [604, 820, 30], [640, 752, 25], [704, 722, 20], [772, 700, 16], [830, 660, 11], [896, 636, 6]]];
  var NAIT = [0, 6.7, 7.1, 10.2, 11.2], PLEIN = [8, 13, 14, 16.5, 17.5], RNAIT = [.15, 4.4, 5.2, 8, 9], RPLEIN = [9, 12.5, 13.5, 17, 18], FOURCHE = [0, 800, 805, 800, 800];
  // branches secondaires : jour de naissance, points
  var ENF = [[10, [[565, 610, 15], [572, 560, 15], [604, 500, 12], [590, 430, 8], [612, 372, 5]]], [11, [[486, 650, 16], [474, 600, 18], [500, 530, 15], [488, 465, 11], [452, 410, 7]]], [12, [[628, 650, 16], [640, 600, 17], [616, 535, 14], [636, 465, 10], [610, 400, 6]]], [13, [[440, 572, 15], [408, 536, 15], [352, 520, 12], [304, 478, 9], [252, 462, 5]]], [14, [[672, 590, 14], [706, 552, 14], [760, 540, 11], [812, 498, 9], [866, 484, 5]]], [15, [[392, 711, 12], [350, 690, 12], [322, 636, 9], [276, 598, 5]]], [16, [[740, 711, 12], [782, 690, 11], [800, 634, 8], [850, 588, 5]]]];
  // racines secondaires
  var RAC = [[12, [[466, 1060, 10], [420, 1096, 11], [380, 1086, 8], [318, 1120, 5], [268, 1190, 2.5]]], [13, [[632, 1062, 10], [690, 1092, 11], [748, 1110, 8], [790, 1160, 5], [872, 1230, 2.5]]], [10, [[522, 1130, 9], [560, 1170, 9], [604, 1192, 6], [628, 1262, 2.5]]], [16, [[286, 1084, 9], [236, 1080, 8], [170, 1068, 5], [60, 1080, 2.5]]], [17, [[800, 1092, 9], [860, 1082, 8], [930, 1072, 5], [1034, 1060, 2.5]]]];
  var RADICELLES = [[.30, 1, 92, .55, 1.6], [.40, -1, 98, .50, 1.9], [.54, 1, 76, .62, 2.4], [.66, -1, 66, .70, 2.9], [.20, -1, 78, .34, 3.4], [.16, 1, 70, .30, 3.9]];   // le long de la première racine : place, côté, longueur, pente, jour
  var NOEUDS = [[109, 58, 19, 2.75], [180, 84, 27, 3.8], [251, 80, 25, 4.7], [320, 70, 22, 5.55], [378, 58, 19, 6.3]];   // paires de feuilles de la jeune pousse : hauteur, longueur, largeur, jour
  var RAMEAUX = [[-1, 150, 92, .78], [1, 196, 102, .74], [-1, 238, 92, .66], [1, 272, 88, .62], [-1, 312, 74, .52], [1, 340, 62, .46]];
  var T = [], E = [], R = [], PIED = [], H = {};

  function monde(p, t, e) {   // de l'arbre adulte à l'arbre du jour
    var x = p[0], y = p[1], k, b = Math.min(e.lx, e.kr * 1.18);
    if (y <= Y0) { var w = ss(y, 650, 850); k = e.lx * (1 - w) + b * w; return [X0 + (x - X0) * k, Y0 - (Y0 - y) * e.ly]; }
    k = mix(b, e.rx, ss(y, 1000, 1120)); return [X0 + (x - X0) * k, y];
  }
  function tronc(S, i, t, e) {   // un faisceau : la part souterraine s'enfonce, la part aérienne monte depuis la fourche
    var L = S[S.length - 1][3], sb = H.base[i], sf = H.fourche[i], lam = ss(t, NAIT[i], PLEIN[i]) * .75 + .25 * borne((t - NAIT[i]) / (PLEIN[i] - NAIT[i]), 0, 1), mu = borne((t - RNAIT[i]) / (RPLEIN[i] - RNAIT[i]), 0, 1), P = [], j;
    mu = 1 - Math.pow(1 - mu, 1.6); var bas = sb * (1 - mu), hauts = i ? sf + (L - sf) * lam : L, ep = i ? ss(t, NAIT[i] - .4, NAIT[i] + 4) : 1, re = ss(t, RNAIT[i], RNAIT[i] + 5), ry = e.ry;
    function met(s) {
      var p = H.lire(S, s), r = p[2], k = e.kr, m = monde(p, t, e);
      if (s > sb) { r *= i && s < sf ? ep : 1; r = r * k * Math.pow(borne((hauts - s) / ((L - (i ? sf : sb)) * .42) + (i ? .10 : .34), 0, 1), .8); if (i) r *= mix(.6, 1, lam); r = Math.max(r, i ? 1.1 * Math.min(1, ep * 3) : e.rt * (1 - .45 * (s - sb) / (L - sb))); }
      else { var q = (s - bas) / Math.max(30, sb - bas); r = Math.max(r * k * (i ? re : 1), i ? 1.2 : ry * Math.min(1, .25 + .75 * q)); r *= Math.pow(borne((s - bas) / 46, 0, 1), .55); }
      P.push([m[0], m[1], r, s - sb]);
    }
    if (i && t < RNAIT[i] && t < NAIT[i] - .4) return null;
    var debut = i && mu <= 0 ? sb : bas, fin = i && t < NAIT[i] - .4 ? sb : hauts, n = 64;
    for (j = 0; j < n; j++) met(debut + (fin - debut) * j / (n - 1));
    return P;
  }
  function prepare() {
    H.lire = o.lire;
    H.F = F.map(function (P) { return courbe(P, 120); }); H.base = []; H.fourche = [];
    H.F.forEach(function (S, i) { var b = 0, f = 0, j; for (j = 0; j < S.length; j++) { if (S[j][1] > 1000) b = S[j][3]; if (S[j][1] > FOURCHE[i]) f = S[j][3]; } H.base.push(b); H.fourche.push(f); });
    H.E = ENF.map(function (e) { return courbe(e[1], 34); }); H.R = RAC.map(function (e) { return courbe(e[1], 34); });
    // jour de naissance de chaque touffe : d'abord le cœur, puis les bords
    var jour = suite([0, .10, .18, .26, .33, .41, .49, .57, .65, .72, .79, .86, .92, .97, 1], [7.1, 7.6, 8.1, 8.9, 10.0, 11.3, 12.3, 13.3, 14.3, 15.3, 16.3, 17.3, 18.3, 19.3, 20.2]);
    ['der', 'dev'].forEach(function (k) { T.push(D[k].map(function (p, i) { return { x: p[0], y: p[1], a: p[2], b: p[3], c: p[4], j: jour((i + .5) / D[k].length), g: k === 'dev' ? (i === 49 ? 129 : i + 40) : i }; }).sort(function (a, b) { return b.y - a.y; })); });
    var r = o.hasard(31), x; for (x = 352; x < 730; x += 3.4) PIED.push([x + r(-1.5, 1.5), r(7, 20), r(-7, 7), r(-.18, .34), r()]);
  }
  function dessine(t, g) {
    var h = haut(t), e = { lx: large(t), ly: Math.max(0, h) / 738, kr: gros(t), rx: mix(.62, 1, ss(t, 1, 16)), ry: suite([0, 1, 2, 4, 7, 12], [2.5, 5.2, 6.6, 7.2, 6.4, 3])(t), rt: suite([0, 1, 2, 4, 7, 10], [3, 4.4, 4.6, 4.8, 4.6, 2.5])(t) }, i, k, p;
    // le soleil se lève derrière l'arbre
    var so = ss(t, 15, 20.6); if (so > 0) rond(g, 884, mix(500, 214, so), 84, 84, 0, { mat: 6, rampe: 'soleil', contour: 0, al: .9 * ss(t, 15, 17.5), ton: -.06, graine: 2, x: -1 }, 34);
    // les oiseaux passent derrière l'arbre et devant le soleil
    if (t > 11.4) g.vivant('oiseaux', function (g, T) { var v = borne((t - 12) / 9, 0, 1), L = [[258, 330, 15, 11.4], [300, 300, 11, 12.2], [214, 296, 9, 13]].map(function (z) { var u = ss(t, z[3], z[3] + 1); return [z[0] - 150 * v, z[1] - 165 * v, z[2] * mix(.5, 1, u), u]; }); f_.troupe(g, T, L, 30); });
    // feuillage du fond
    var q = Math.pow(Math.max(.2, e.ly), .75) * mix(1.34, 1, ss(t, 8, 15));
    function touffes(L, plus) {
      var Z = []; L.forEach(function (z) { var u = eclot(t, z.j - .9, z.j + mix(2.6, .9, ss(z.j, 7.4, 11))); if (u <= .02) { Z.push([0, 0, 0, 1, 0, 0, 0, z.y]); return; } { var w = ss(u, 0, 1), f = mix(mix(.12, .55, ss(z.j, 7.4, 10)), 1, w), v = mix(mix(.90, .94, ss(z.j, 7.4, 10)), 1, w); Z.push([X0 + (z.x - X0) * e.lx * f, Y0 - (Y0 - z.y) * e.ly * v, z.a * q * u, z.b, z.c + .10 * (1 - ss(t, 8, 17)) + .10 * (1 - ss(t, z.j, z.j + 2)), z.g, 1, z.y]); } });
      if (plus) { Z = Z.concat(plus); Z.sort(function (a, b) { return b[7] - a[7]; }); } return Z;
    }
    g.feuillage(touffes(T[0]), { contour: 2.9 });
    // racines, tronc, branches : un seul contour
    // au bout de chaque branche, une touffe : sa place dans l'ordre du dessin est fixée d'avance, pour que rien ne saute
    var bouts = [], axe = null; F.forEach(function (f, i) { var y = f[f.length - 1][1]; bouts[i] = [0, 0, 0, 1, 0, 0, 0, y]; bouts[5 + i] = [0, 0, 0, 1, 0, 0, 0, y + 16]; }); ENF.forEach(function (z, i) { bouts[10 + i] = [0, 0, 0, 1, 0, 0, 0, z[1][z[1].length - 1][1]]; });
    if (t > .12) g.groupe(function () {
      for (i = 0; i < 5; i++) {
        var P = null; if (i || h > 0) { P = tronc(H.F[i], i, t, e); } else { P = []; var S = H.F[0], bas = H.base[0] * Math.pow(1 - borne((t - RNAIT[0]) / (RPLEIN[0] - RNAIT[0]), 0, 1), 1.6), j, yf = Y0 - h; for (j = 0; j < 40; j++) { var s = bas + (H.base[0] - bas) * j / 39, z = H.lire(S, s), m = monde(z, t, e); if (z[1] < yf) break; P.push([m[0], m[1], Math.max(1.2, e.ry * Math.min(1, .25 + .75 * (s - bas) / Math.max(30, H.base[0] - bas))) * Math.pow(borne((s - bas) / 46, 0, 1), .55), s - H.base[0]]); } }
        if (!P || P.length < 2) continue; if (!i) axe = P; g.ruban(P, { mat: 0, rampe: 'bois', graine: i, contour: mix(2.3, 3.1, e.kr), noue: 1, x: i ? mix(-.5, 0, ss(t, NAIT[i], NAIT[i] + 5)) : -.5, ton: 0 });
        if (i) { p = P[P.length - 1]; var la = borne((t - NAIT[i]) / (PLEIN[i] - NAIT[i]), 0, 1), u2 = i < 3 ? ss(la, .45, .95) : .25 * ss(la, .02, .12) + .75 * ss(la, .12, .72); bouts[i] = [p[0], p[1] - 6 * e.ly, 66 * q * u2, .72, .06, 60 + i, 1, F[i][F[i].length - 1][1]]; if (i > 2) bouts[5 + i] = [p[0] + (i === 3 ? -34 : 34) * e.lx, p[1] + 16 * e.ly, 58 * q * u2, .70, .02, 70 + i, 1, F[i][F[i].length - 1][1] + 16]; }
      }
      function petite(S, j0, i, sorte) {
        if (t < j0) return; var lam = Math.pow(borne((t - j0) / 4.5, 0, 1), .8), L = S[S.length - 1][3], f = L * lam, P = [], n = 26, j; if (f < 3) return;
        for (j = 0; j < n; j++) { var s = f * j / (n - 1), z = H.lire(S, s), m = monde(z, t, e); P.push([m[0], m[1], Math.max(1.1, z[2] * e.kr * Math.min(1, .45 + s / 40) * Math.pow(borne((f - s) / (L * .42) + .14, 0, 1), .8)), s]); }
        g.ruban(P, { mat: 0, rampe: 'bois', graine: 8 + i + (sorte ? 10 : 0), contour: mix(2.2, 3, e.kr), noue: 1, x: .06, coupe: 1 });
        if (!sorte) { p = P[n - 1]; bouts[10 + i] = [p[0], p[1] - 6 * e.ly, 60 * q * ss(t, j0 + .2, j0 + 3), .72, .06, 80 + i, 1, S[S.length - 1][1]]; }
      }
      RAC.forEach(function (z, i) { petite(H.R[i], z[0], i, 1); }); ENF.forEach(function (z, i) { petite(H.E[i], z[0], i, 0); });
      if (axe && t < 12) RADICELLES.forEach(function (z, i) {   // fines racines blanches de la germination
        var u = ss(t, z[4], z[4] + 2.2); if (u <= 0) return; var B = H.base[0], s = B * (1 - z[0]) , c = H.lire(H.F[0], s); if (axe[0][3] + B > s - 12) return; var m = monde(c, t, e), L = z[2] * u, d = z[1];
        g.ruban(courbe([[m[0], m[1], 2.6 * u + .6], [m[0] + d * L * .45, m[1] + L * z[3] * .38, 2.2 * u + .4], [m[0] + d * L, m[1] + L * z[3] + 3, .5]], 14), { mat: 0, rampe: 'bois', graine: 30 + i, contour: 2, noue: 1, coupe: 1, ton: .2 });
      });
    });
    // l'écorce tendre de la jeunesse s'efface à mesure que le bois vient
    var vert = 1 - ss(t, 5, 7.6), pale = 1 - ss(t, 5.5, 9);
    if (axe) {
      var A0 = axe.filter(function (p) { return p[1] >= GY - 14; }), A1 = axe.filter(function (p) { return p[1] <= GY; });
      if (pale > 0 && A0.length > 1) g.ruban(A0, { mat: 0, rampe: 'racine', graine: 0, contour: 0, al: pale, coupe: 1, ton: .2 });
      if (vert > 0 && A1.length > 1) g.ruban(A1, { mat: 0, rampe: 'tige', graine: 0, contour: 0, al: vert, coupe: 1, ton: .10 });
    }
    if (t > .2 && t < 12) RADICELLES.forEach(function (z, i) { var u = ss(t, z[4], z[4] + 2.2); if (u <= 0 || pale <= 0 || !axe) return; var s = H.base[0] * (1 - z[0]), c = H.lire(H.F[0], s); if (axe[0][3] + H.base[0] > s - 12) return; var m = monde(c, t, e), L = z[2] * u, d = z[1]; g.ruban(courbe([[m[0], m[1], 2.6 * u + .6], [m[0] + d * L * .45, m[1] + L * z[3] * .38, 2.2 * u + .4], [m[0] + d * L, m[1] + L * z[3] + 3, .5]], 14), { mat: 0, rampe: 'racine', graine: 30 + i, contour: 0, al: pale, coupe: 1, ton: .2 }); });
    // la pousse : d'abord courbée, puis elle se redresse et ouvre ses feuilles
    var cime = axe ? axe[axe.length - 1] : null, dir = 0;
    if (cime && h > -40 && t < 3.4) {
      var cr = (1 - ss(t, 2.05, 3.05)) * ss(h, -40, 4), ro = 12.5, al = cr * 3.25, C = [[cime[0], cime[1] + 8, e.rt * 1.02], [cime[0], cime[1], e.rt]];
      for (i = 1; i <= 7; i++) { var a = al * i / 7; C.push([cime[0] + ro * (1 - Math.cos(a)), cime[1] - ro * Math.sin(a), e.rt * (1 - .05 * i)]); }
      var f = C[C.length - 1], lg = 10 * cr; f = [f[0] + Math.sin(al) * lg, f[1] - Math.cos(al) * lg, e.rt * .6]; C.push(f);
      if (cr > .01) { g.groupe(function () { g.ruban(courbe(C, 26), { mat: 0, rampe: 'tige', graine: 0, contour: 2.4, noue: 1, coupe: 1, ton: .12, x: -.5 }); }); cime = f; dir = al; }
    }
    function surtige(y) { var A = axe, j = A.length - 1; while (j > 0 && A[j][1] < y) j--; var p = A[j], q = A[Math.min(A.length - 1, j + 1)], u = p[1] === q[1] ? 0 : borne((p[1] - y) / (p[1] - q[1]), 0, 1); return [mix(p[0], q[0], u), mix(p[1], q[1], u), p[2]]; }
    if (axe && h > -30 && t < 10) {
      RAMEAUX.forEach(function (z, i) {   // petits rameaux du septième jour ; le feuillage les couvre ensuite
        var j0 = 5.9 + i * .10, u = ss(t, j0, j0 + 1.1) * (1 - ss(t, 8.6, 9.6)); if (u <= 0) return; var y = Y0 - z[1] * mix(1, 1.06, ss(t, 7, 9)); if (Y0 - h > y) return; var b = surtige(y), L = z[2] * u, sg = z[0], m = z[3], X = [b[0] + sg * L * Math.sin(m * 1.45), b[1] - L * Math.cos(m * 1.45)], M = [(b[0] + X[0]) / 2 + sg * 5, (b[1] + X[1]) / 2 + 8 * u], C = courbe([[b[0] - sg * 2, b[1] + 6, 4.2 * u + .6], [M[0], M[1], 3 * u + .5], [X[0], X[1], 1.6 * u + .4]], 14);
        g.ruban(C, { mat: 0, rampe: 'bois', graine: 50 + i, contour: 2.2, ton: .12, coupe: 1, x: -.5 });
        var an = Math.atan2(X[0] - M[0], -(X[1] - M[1]));
        [[.34, 1.05], [.50, -.95], [.62, 1], [.76, -.85], [.88, .80], [1, -.42], [1, .30]].forEach(function (f, k) { var v = eclot(t, j0 + .25 + f[0] * .7, j0 + 1.15 + f[0] * .7) * (1 - ss(t, 7.9 + k * .07, 9 + k * .07)), c = C[Math.min(13, Math.round(f[0] * 13))]; feuille(g, c[0], c[1], (40 - 5 * (k === 0)) * (.9 + .2 * ((i * 37 + k * 11) % 10) / 10) * v, 12.6 * v, an + f[1] * sg, i * 10 + k, .05 * ((i + k) % 3 - 1) + .03, 2.4); });
      });
      NOEUDS.forEach(function (z, i) {
        var j0 = z[3], u = eclot(t, j0 - 1.15, j0 + .9) * (1 - ss(t, 7.3 + i * .12, 8.7 + i * .12)); if (u <= 0.01) return; var y = Math.max(Y0 - h + 1, Y0 - z[0] * mix(1, 1.05, ss(t, j0, j0 + 4))), b = dir > .02 ? cime : surtige(y), ou = mix(.10, [1.45, 1.22, 1.15, 1.08, .85][i], ss(t, j0 - .25, j0 + 1.5)), s;
        for (s = -1; s < 2; s += 2) feuille(g, b[0] + s * Math.min(3, b[2]) * Math.cos(dir), b[1] + 2, z[1] * u * (s > 0 ? 1 : .94), z[2] * Math.pow(u, 1.25) * mix(.55, 1, ss(t, j0 - .4, j0 + 1.1)), dir + s * ou + (i % 2 ? .05 : -.04), i * 2 + (s > 0 ? 1 : 0) + 3, .03 * i - .02, 3.4);
      });
      if (t > 6 && t < 9.4) [-1.15, 1.1, -.62, .66, -.05].forEach(function (a, k) { var v = eclot(t, 6.1 + k * .12, 7.1 + k * .12) * (1 - ss(t, 8, 9.2)); feuille(g, cime[0], cime[1] + 3, 42 * v, 13 * v, a, 90 + k, .03, 2.4); });
    }
    // la graine s'ouvre, nourrit la pousse, puis disparaît
    var gr = 1 - ss(t, 5.4, 8); if (gr > 0) {
      var a1 = 50 * (1 + .12 * ss(t, 0, 1.6)) * mix(.3, 1, gr), b1 = 33 * (1 + .12 * ss(t, 0, 1.6)) * mix(.3, 1, gr), an = -.32, hal = (1 - ss(t, .6, 3)) * .42;
      if (hal > 0) rond(g, 540, GY, 128, 128, 0, { mat: 7, rampe: 'ocre', contour: 0, al: hal, ton: .95, x: 128 }, 30);
      rond(g, 540, GY, a1, b1, an, { mat: 6, rampe: 'graine', contour: 3.1, graine: 4, x: 2.6, al: ss(gr, 0, .35), oeuf: .10, ton: .02 }, 30);
      trait(g, [[540 - a1 * .45, GY - b1 * .42, .2], [540 - a1 * .1, GY - b1 * .66], [540 + a1 * .22, GY - b1 * .66, .2]], 3.4, { rampe: 'graine', ton: .96, al: .8 * gr });
      var fe = ss(t, .15, 1.2); if (fe > 0) trait(g, [[534, GY - b1 * .97, 1], [543, GY - b1 * .35, .9], [536, GY + b1 * .2, .8], [544, GY + b1 * .95, .7]].slice(0, 4).map(function (p, i) { return [p[0], mix(GY - b1 * .97, p[1], fe), p[2]]; }), 2 + 3.6 * fe, { al: gr });
    }
    // un œil dans l'écorce, quand le tronc est assez large
    var oe = ss(t, 12.5, 15); if (oe > 0) { var c0 = monde([566, 866], t, e), oa = 13 * Math.pow(e.kr, .8), ob = 20 * Math.pow(e.kr, .8); rond(g, c0[0], c0[1], ob, oa, PI / 2 + .15, { mat: 6, rampe: 'bois', contour: 2.4 * oe, al: oe, ton: -.50, graine: 5 }, 18); [[1.5, 2.0, 4.2], [1.5, 5.4, 7]].forEach(function (z) { var Q = [], n; for (n = 0; n < 6; n++) { var a = mix(z[1], z[2], n / 5); Q.push([c0[0] + oa * z[0] * Math.cos(a), c0[1] + ob * z[0] * Math.sin(a)]); } trait(g, Q, 1.9, { al: .85 * oe }); }); }
    // feuillage de devant
    g.feuillage(touffes(T[1], bouts), { contour: 3 });
    fete(t, g, e);
    // l'herbe devant le pied
    var lh = suite([1.1, 2, 8, 21], [0, 30, 62, 188])(t); if (lh > .5) {
      var B = [], x; for (i = 0; i <= 18; i++) { x = 540 - lh + 2 * lh * i / 18; B.push([x, sol(x) - .5, 7.5 * Math.sqrt(Math.max(0, 1 - Math.pow(i / 9 - 1, 6))) * ss(lh, .5, 26), i * 10]); } g.ruban(B, { mat: 3, rampe: 'vert', contour: 0, ton: .10, graine: 6, al: .9 });
      PIED.forEach(function (z) { var u = ss(lh - Math.abs(z[0] - 540), 0, 16); if (u <= 0) return; var y = sol(z[0]), hh = z[1] * u; g.ruban([[z[0], y + 3, 1.5, 0], [z[0] + z[2] * .12, y - hh * .35, 1.4, hh * .35], [z[0] + z[2] * .45, y - hh * .7, 1, hh * .7], [z[0] + z[2], y - hh, .1, hh]], { mat: 3, rampe: 'vert', contour: .8, ton: z[3] + .12, graine: z[4] * 9, souple: 1.6 }); });
      [[-lh - 6, 30, 5], [lh + 4, 26, 5], [-lh * .52, 20, 4], [lh * .5, 22, 4]].forEach(function (z, i) { brins(g, 540 + z[0], sol(540 + z[0]) + 3, z[1] * mix(.35, 1.1, ss(t, 1.5, 12)) * ss(t, 1.1, 2.2), z[2], 60 + i, 3.6); });
    }
    // champignons, fleurs : ils sortent de terre les derniers jours
    [[676, 1007, 17, 15.4], [702, 1009, 12, 15.9], [654, 1010, 10, 16.3]].forEach(function (z, i) { var u = eclot(t, z[3], z[3] + 1.4); if (u > .02) champignon(g, z[0], z[1], z[2] * u, i); });
    [[744, 30, 0], [770, 20, 1], [796, 34, 2], [836, 24, 0], [872, 31, 1], [1030, 28, 2], [160, 26, 1], [196, 33, 0], [58, 24, 2], [446, 24, 2], [372, 28, 0], [410, 20, 1]].forEach(function (z, i) { var j0 = 16.4 + i * .30, u = eclot(t, j0, j0 + 1.3); if (u > .02) fleur(g, z[0], sol(z[0]) + 2, z[1] * u, 8.5, ss(t, j0 + .4, j0 + 1.6), ['cerisier', 'blanc', 'ocre'][z[2]], 30 + i); });
    // les oiseaux
    f_.moine(g, t, { x: 202.5, y: 775, l: 195, h: 237, de: 20.15, a: 20.95 });
    if (t > 13.6) g.vivant('tortue', function (g, T) { var q = f_.vaEtVient(T, 1135, -60, 17, 4); f_.tortue(g, q.x, sol(q.x) - 2, 40, q.c, q.d, T, 'marche', 1, 0); });
    if (t > 17.6) g.vivant('grue', function (g, T) { f_.passage(g, T, 4, 88, 16, [404, 268], 1.45, 1); });   // blanche devant le feuillage : les petits oiseaux, eux, passent derrière l'arbre
  }
  function fete(t, g, e) {   // les derniers jours : drapeaux de prière et lampions
    var a = ss(t, 18.1, 19), k, i; if (a > 0) {
      var A = monde([316, 690], t, e), B = [-16, 744], pt = function (u) { return [mix(A[0], B[0], u), mix(A[1], B[1], u) + 26 * 4 * u * (1 - u) * a]; }, C = [], co = ['drapb', 'blanc', 'drapr', 'drapv', 'drapj'], l = 27;
      for (k = 0; k < 9; k++) { var u = .07 + .86 * (k + .5) / 9, w = eclot(t, 18.3 + k * .13, 18.9 + k * .13); if (w <= .02 || u > a) continue; var p = pt(u), q = pt(u + .01), an = Math.atan2(q[1] - p[1], q[0] - p[0]) - PI, dx = -Math.sin(an) * .35 * 33, D = [], h = l * 1.22 * w; for (i = 0; i < 6; i++) D.push([p[0] + dx * i / 5 * w, p[1] + h * i / 5, l / 2 * (1 - .03 * Math.sin(i * 1.7)), h * i / 5]); g.ruban(D, { mat: 8, rampe: co[k % 5], contour: 2, graine: 20 + k, souple: 4, x: l }); }
      for (i = 0; i <= 16; i++) { var v = pt(a * i / 16); C.push([v[0], v[1], 1.05, i * 20]); } g.ruban(C, { mat: 4 });
    }
    [[728, 714, 72, 19, 19.0], [806, 678, 92, 17, 19.5]].forEach(function (z, n) {
      var u = ss(t, z[4], z[4] + .8), v = eclot(t, z[4] + .35, z[4] + 1.3); if (u <= 0) return; var p = monde([z[0], z[1]], t, e), x = p[0], y = p[1] + z[2] * u, r = z[3] * Math.max(0, v), s = { souple: 2 };
      g.ruban([[x, p[1] - 3, 1, 0], [x + .6, mix(p[1], y, .5), 1, z[2] * u / 2], [x, y - r * 1.1, 1, z[2] * u]], { mat: 4 }); if (r < 2) return;
      rond(g, x, y, r * 2.6, r * 2.6, 0, { mat: 7, rampe: 'lampe', contour: 0, al: .5 * ss(t, z[4] + 1, z[4] + 1.5), ton: .8, x: r * 2.6 }, 24);
      var L = []; for (i = 0; i < 20; i++) { var q = -1 + 2 * i / 19; L.push([x, y + q * r * 1.1, r * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(q), 2.5)), .5), (q + 1) * r]); } g.ruban(L, { mat: 6, rampe: 'lampe', contour: 2.5, ton: .10, graine: 70 + n, x: 2.5 });
      [-1, 1].forEach(function (d) { var Y = y + d * r * 1.14; g.ruban([[x - r * .42, Y, r * .13, 0], [x + r * .42, Y, r * .13, r * .84]], { mat: 3, rampe: 'bois', contour: 1.8, ton: -.2, graine: 3 }); });
      [-.14, .02, .17].forEach(function (d) { trait(g, [[x + r * d, y + r * 1.28], [x + r * d * 1.4, y + r * 1.7], [x + r * d * 1.7, y + r * 2.05]], 1.6, { rampe: 'drapr', ton: .5, souple: 1.4 }); });
    });
  }
  V.scene('arbre', { n: 21, sol: 1004, touffes: true, prepare: prepare, dessine: dessine });
})();

/* Défi de 7 jours : une graine germe dans la vase, sa tige traverse l'eau, le bouton gonfle et chaque pétale s'ouvre. Voir croissance.js. */
(function () {
  'use strict';
  var V = window.MDO_VIVANT, o = V.o, ss = o.ss, mix = o.mix, borne = o.borne, suite = o.suite, eclot = o.eclot, courbe = o.courbe, lire = o.lire, PI = Math.PI;
  var f_ = V.formes, trait = f_.trait, rond = f_.rond, petale = f_.petale, oiseau = f_.oiseau, EAU = 752, T7 = [0, 1, 2, 3, 4, 5, 6, 7], H = {};
  function bord(x) { return 752 + 4 * Math.sin(x / 96 + .4) + 2 * Math.sin(x / 37 + 2); }
  // la fleur ouverte : angle, longueur, largeur, décalages, clarté, courbure, angle fermé, début et fin d'ouverture ; dans l'ordre du dessin
  var DERRIERE = [], DEVANT = [];
  function couche(L, A, l, kx, dy, cl, kc, ferme, a, b) { A.forEach(function (z) { (z[0] ? [-1, 1] : [1]).forEach(function (s) { L.push({ d: z[0] * s, L: z[1], l: l, x: z[0] * s * kx, y: dy, c: cl, k: kc ? -z[0] * s / kc : 0, f: ferme[0] + ferme[1] * z[0] / 100, s: s, a: a, b: b }); }); }); }
  couche(DERRIERE, [[60, 262], [38, 284], [14, 298]], 62, .5, -14, -.10, 190, [1, 24], 5.0, 6.95);
  couche(DERRIERE, [[76, 272], [50, 276], [25, 284], [0, 292]], 64, .55, -8, -.04, 170, [0, 26], 4.9, 6.9);
  couche(DEVANT, [[92, 280]], 56, .32, 0, 0, 120, [0, 24], 4.8, 6.85); DERRIERE.concat(DEVANT).forEach(function (z) { z.cache = 1; });   // ces pétales sont rangés dans le bouton fermé : leur trait n'apparaît qu'en s'ouvrant
  couche(DEVANT, [[66, 232]], 60, .42, 4, .04, 95, [0, 26], 4.9, 6.9);
  couche(DEVANT, [[110, 214]], 50, .22, 8, -.02, 150, [0, 21], 4.7, 6.8);
  couche(DEVANT, [[40, 176]], 56, .5, 10, .07, 62, [0, 25], 5.1, 7);
  couche(DEVANT, [[0, 128]], 64, 0, 16, .10, 0, [0, 0], 5.2, 7);
  couche(DEVANT, [[84, 170]], 42, .12, 18, .06, 80, [0, 23], 4.8, 6.7);
  var BOUTON = suite([1.2, 2, 3, 4, 5, 6, 7], [0, 46, 100, 158, 236, 274, 292]), GAINE = suite([1.2, 2, 3, 4, 5, 6, 7], [0, 56, 94, 96, 108, 84, 60]), ECART = suite([1, 3, 4, 5, 6, 7], [6, 11, 23, 46, 92, 138]);
  // feuilles flottantes : place, taille, entaille, jour où la feuille touche la surface, départ de la tige
  var PADS = [[318, 724, 98, 19, .5, 2.6, 446], [756, 727, 92, 18, 2.6, 3.0, 640], [440, 741, 66, 13, .2, 5.6, 480], [150, 717, 84, 16, .9, 3.8, 364], [948, 719, 86, 16, 2.4, 4.6, 724]];
  var DRESSEES = [[208, 600, 122, 40, 4.6, 400, [[330, 1010], [250, 800], [214, 612]]], [890, 632, 106, 33, 5.5, 690, [[770, 1010], [850, 820], [884, 640]]]];
  var RHIZ = [[540, 1224, 62, 19, 1.5, 0], [446, 1232, 50, 17, 2.0, 1], [640, 1230, 52, 17, 2.2, -1], [364, 1226, 40, 14, 2.9, 1], [724, 1224, 42, 14, 3.4, -1]];

  function prepare() { H.S = courbe([[544, 1212, 9], [528, 1090, 8.6], [550, 950, 8.2], [532, 800, 8], [540, 612, 8.2]], 120); H.L = H.S[119][3]; }
  function tige(g, P, e, gr, al, eau) {   // sous l'eau la tige prend un peu la couleur de l'eau ; au-dessus elle est franche
    var A = [], B = [], i; eau = eau || EAU; for (i = 0; i < P.length; i++) { if (P[i][1] >= eau - 3) A.push(P[i]); if (P[i][1] <= eau + 3) B.push(P[i]); }
    if (A.length > 1) g.ruban(A, { mat: 0, rampe: 'tige', graine: gr, contour: 2.3, al: .80 * (al || 1), ton: .06, x: -.5 }); if (B.length > 1) g.ruban(B, { mat: 0, rampe: 'tige', graine: gr, contour: 2.6, al: al || 1, ton: .08, x: -.5, coupe: 1 });
  }
  function monte(S, u, r) { var L = S[S.length - 1][3] * u, P = [], i, n = 36; for (i = 0; i < n; i++) { var s = L * i / (n - 1), p = lire(S, s); P.push([p[0], p[1], Math.max(.6, (r || p[2]) * (1 - .25 * i / (n - 1)) * Math.min(1, .35 + u)), s]); } return P; }
  function base(x, t) { return mix(540, x, ss(t, 1.5, 2.5 + Math.abs(x - 540) / 95)); }   // les tiges partent de la graine, puis s'écartent avec la racine qui s'allonge

  function nenuphar(g, x, y, a, b, ent, gr, rel, ton) {
    if (a < 2) return; var P = [], i, n = 34, p0 = gr * 1.7 % 6, p1 = gr * 2.9 % 6; if (!rel) rond(g, x + 4, y + b * .55, a * 1.12, b * 1.5, 0, { mat: 7, rampe: 'eau', contour: 0, al: .55, ton: 0, x: b * 1.5 }, 20);
    for (i = 0; i < n; i++) { var X = -Math.cos(PI * i / (n - 1)), w = Math.sqrt(Math.max(0, 1 - X * X)); P.push([x + a * X, y + rel * (6 * Math.sin(4.4 * X + p0) + 3 * Math.sin(9 * X + p1)) * Math.min(1, a / 60), b * w * (1 + (.02 + .07 * rel) * Math.sin(8 * X + p1)), (X + 1) * a]); }
    g.ruban(P, { mat: 9, rampe: 'vert', graine: gr, ton: ton, contour: 2.8, x: rel ? 9 : ent });
  }
  function boutonVert(g, x, y, L, deg, gr) { petale(g, x, y, deg, L, L * .15, -deg / 60, .08, gr, { rampe: 'sepale', contour: 2.4, fonce: .16, ombre: 0 }); }

  function laFleur(g, t, x, y, s, gr) {   // t : jour propre à cette fleur (4 : bouton, 7 : ouverte)
    var Lb = BOUTON(t), ct = Math.max(1.5, 3.1 * Math.pow(s, .35)) * Math.min(1, .5 + Lb * s / 160), n = gr * 40; if (Lb * s < 4) return;
    function pose(z, k) {
      var u = ss(t, z.a, z.b), fr = Math.sin((gr + 1) * 12.9 + k * 4.7), d = mix(z.s * z.f, z.d, u) + 1.4 * fr * u, L = mix(Lb * (1 - .12 * Math.abs(z.f) / 24), z.L * (1 + .02 * fr), u), l = mix(Lb * .255, z.l, u);
      petale(g, x + mix(z.s * z.f * .35, z.x, u) * s, y + mix(0, z.y, u) * s, d, L * s, l * s, mix(-z.s * z.f / 25, z.k, u), z.c + .03 * (1 - u), n + k, { contour: ct * (z.cache ? mix(.12, 1, ss(u, 0, .18)) : 1), souple: 1.1 * s, ombre: z.cache && u < .02 ? 0 : 1 });
    }
    DERRIERE.forEach(pose);
    var c = ss(t, 5.5, 6.9) * s; if (c > .03) {   // le cœur d'or
      var cx = x, cy = y - 118 * s, a = 78 * c, b = 34 * c, k, m = s > .6 ? 46 : 22, q = o.hasard(gr + 5);
      for (k = 0; k < m; k++) { var th = 2 * PI * k / m + q(-.06, .06), e = q(1.22, 1.62), X = cx + a * e * Math.cos(th), Y = cy + b * e * 1.1 * Math.sin(th) - 13 * c, e1 = Math.max(.5, 1.1 * Math.sqrt(c)); g.ruban([[cx + a * .8 * Math.cos(th), cy + b * .7 * Math.sin(th), e1, 0], [cx + a * e * .95 * Math.cos(th), cy + b * e * Math.sin(th) - 7 * c, e1, 12], [X, Y, e1, 20]], { mat: 3, rampe: 'or', contour: 1.2, ton: .24, graine: k }); rond(g, X, Y, 3.1 * Math.sqrt(c), 2.9 * Math.sqrt(c), 0, { mat: 3, rampe: 'or', contour: 1.4, ton: .05, graine: k }, 6); }
      rond(g, cx, cy, a, b, 0, { mat: 6, rampe: 'or', contour: 2.6 * Math.sqrt(c), ton: .02, graine: 3 }, 30);
      for (k = 0; k < (s > .6 ? 34 : 12); k++) { var w = Math.sqrt(q()) * .84, v = q(0, 6.3); rond(g, cx + a * w * Math.cos(v), cy + b * w * Math.sin(v), 2 * Math.sqrt(c), 1.7 * Math.sqrt(c), 0, { mat: 4, contour: 0 }, 5); }
    }
    DEVANT.forEach(function (z, k) { pose(z, 20 + k); });
    var G = GAINE(t) * s, e0 = ECART(t), f0 = ss(t, 6.2, 6.9);   // les sépales verts enveloppent le bouton, puis retombent
    [[-1, 1], [1, 1], [-.34, .84], [.34, .84]].forEach(function (z, i) { var L = G * z[1] * (i > 1 ? 1 - f0 : 1); if (L > 4) petale(g, x + z[0] * e0 * .16 * s, y + 10 * s * ss(t, 3.5, 5), z[0] * e0, L, L * mix(.34, .28, ss(t, 3, 5)), -z[0] * e0 / 60, .05, n + 60 + i, { rampe: 'sepale', contour: ct * .9, fonce: .18, souple: 1.1 * s }); });
  }

  function carpe(g, x, y, L, sens, gr, pente, al, ton) {
    var P = [], i, n = 34, c = Math.cos(pente), s = Math.sin(pente); function pt(a, b) { return [x + sens * (a * c - b * s), y + (a * s + b * c)]; }
    function nageoire(a, b, dg, l, w, gg) { var p = pt(a, b), d = (sens > 0 ? -dg : dg); petale(g, p[0], p[1], d, l, w, 0, .30, gg, { rampe: 'koi', contour: 1.9, fonce: .10, ombre: 0, al: al, souple: 1.6 }); }
    nageoire(L * .10, -L * .10, 62, L * .30, L * .075, gr + 5);
    for (i = 0; i < n; i++) {
      var u = i / (n - 1) * 1.26, t = Math.min(1, u), w = L * .135 * Math.pow(Math.sin(PI * borne(t * .86 + .10, 0, 1)), .75) * (1 - .5 * ss(t, .45, 1)) * Math.sqrt(borne(t / .10, 0, 1)); if (u > .96) w = Math.max(w, L * (.022 + .135 * Math.pow(borne((u - .96) / .27, 0, 1), .8)));
      var p = pt((.5 - u) * L, Math.sin(u * 3 + .4) * L * .045); P.push([p[0], p[1], w, u * L]);
    }
    g.ruban(P, { mat: 10, rampe: 'koi', graine: gr, ton: ton || 0, contour: L < 130 ? 1.9 : 2.5, al: al, x: L * sens, souple: 7 * Math.min(1, L / 130) });
    nageoire(L * .20, L * .085, 140, L * .20, L * .05, gr + 6);
  }
  function libellule(g, x, y, t, an, al) {
    var c = Math.cos(an), s = Math.sin(an), k; function R(a, b) { return [x + (a * c - b * s) * t, y + (a * s + b * c) * t]; }
    [-1, 1].forEach(function (z) { [[1.18, 1, .16], [1.86, .90, .17]].forEach(function (w, i) { var b = R(i ? -.06 : .12, 0), a = an + z * w[0]; petale(g, b[0], b[1], (a + PI / 2) * 180 / PI, w[1] * t, w[2] * t, 0, .22, i, { rampe: 'aile', contour: 1.8, fonce: .08, ombre: 0, al: al * .92, souple: 5 }); }); });
    var C = [], i; for (i = 0; i < 9; i++) { var u = i / 8, p = R(mix(.2, -1.15, u), .03 * Math.sin(u * 3)); C.push([p[0], p[1], t * .055 * (1 - .4 * u), u * t]); } g.ruban(C, { mat: 5, rampe: 'paon', contour: 1.9, ton: 0, al: al, x: t * .2 }); p = R(.28, 0); rond(g, p[0], p[1], t * .13, t * .12, 0, { mat: 6, rampe: 'paon', contour: 1.9, ton: .1, al: al }, 12);
  }

  var NAGE = [f_.circuit(379.6, 875.2, -.10, 250, 330, 1, .60, .00015, 175), f_.circuit(748.2, 1013.8, PI + .08, 235, 300, -1, .55, .00009, 150)];   // les deux carpes : d'où elles viennent, puis le tour qu'elles font
  function dessine(t, g) {
    var i, k, p, u;
    // brume claire et lumière derrière la fleur
    u = ss(t, 4.2, 6.2); if (u > 0) rond(g, 540, 440, 400, 400, 0, { mat: 7, rampe: 'blanc', contour: 0, al: .78 * u, ton: .6, x: 330 }, 40);
    u = ss(t, 5.6, 7); if (u > 0) rond(g, 540, 400, 470, 470, 0, { mat: 7, rampe: 'soleil', contour: 0, al: .66 * u, ton: .62, x: 470 }, 40);
    // les oiseaux passent derrière la fleur, une grue traverse le ciel du dernier jour
    if (t > 3.6) g.vivant('oiseaux', function (g, T) { f_.troupe(g, T, [[300, 176, 13, 3.6], [344, 150, 10, 4.4], [262, 140, 9, 5.2]].map(function (z) { var u = ss(t, z[3], z[3] + 1.2); return [z[0] - 60 * (1 - u), z[1] + 34 * (1 - u), z[2], u]; }), 27); });
    if (t > 6.8) g.vivant('grue', function (g, T) { f_.passage(g, T, 5, 84, 16, [196, 146], 1.25, 1); });
    // la racine s'allonge en chapelet
    for (i = 4; i >= 0; i--) { var z = RHIZ[i]; u = eclot(t, z[4], z[4] + 1.3); if (u <= .02) continue; var cx = z[0] + z[5] * 46 * (1 - ss(t, z[4], z[4] + 1.3)); [-.5, .1, .55].forEach(function (q) { trait(g, [[cx + z[2] * q * u, z[1] + z[3] * .8 * u], [cx + z[2] * q * 1.15 * u + 3, z[1] + (z[3] + 9) * u], [cx + z[2] * q * 1.3 * u - 2, z[1] + (z[3] + 19) * u, .3]], 2, { rampe: 'racine', ton: .7 }); }); rond(g, cx, z[1], z[2] * u, z[3] * u, 0, { mat: 6, rampe: 'racine', contour: 2.5, ton: .06, graine: i, x: 0 }, 22); }
    // tiges des feuilles
    PADS.forEach(function (z, i) {
      var v = ss(t, z[5] - 1.5, z[5] - .05) * .6 + .4 * borne((t - z[5] + 1.5) / 1.45, 0, 1); if (v <= .01) return; var b = base(z[6], t), S = courbe([[b, 1214, 5], [(b * 2 + z[0]) / 3, 1030, 4.6], [(b + z[0] * 2) / 3 - 8, 870, 4.4], [z[0] + 4, z[1] + 5, 4.2]], 40), P = monte(S, v); tige(g, P, t, 20 + i);
      var q = 1 - ss(t, z[5] - .15, z[5] + .35); if (q > .02) { p = P[P.length - 1]; var dp = P[P.length - 4]; boutonVert(g, p[0], p[1] + 3, 54 * q * Math.min(1, v * 2.2), Math.atan2(p[0] - dp[0], dp[1] - p[1]) * 180 / PI, 70 + i); }
    });
    DRESSEES.forEach(function (z, i) {
      var v = ss(t, z[4] - 2, z[4]); if (v <= .01) return; var b = base(z[5], t), S = courbe([[b, 1214, 6]].concat(z[6].map(function (q) { return [q[0], q[1], 5.4]; })), 50), P = monte(S, v); tige(g, P, t, 30 + i);
      var q = 1 - ss(t, z[4] - .15, z[4] + .4); p = P[P.length - 1]; if (q > .02) boutonVert(g, p[0], p[1] + 3, 84 * q * Math.min(1, v * 2), (i ? 8 : -8), 80 + i);
      u = eclot(t, z[4] - .2, z[4] + 1.5); if (u > .02) nenuphar(g, p[0] + (z[0] - 214 * (1 - i) - 884 * i), p[1] - 12 * u, z[2] * u, z[3] * mix(1.1, 1, u) * Math.min(1, u * 1.6), 9, 61 + i, 1, .02 - .04 * i);
    });
    // les carpes arrivent quand le lotus a grandi
    if (t > 3.6) { var s1 = -530 * Math.pow(1 - ss(t, 3.6, 7), 1.8); g.vivant('carpe1', function (g, T) { f_.carpeVive(g, NAGE[0].lit, s1 + f_.allure(T, 36, 1), 176, 21, .96, T); }); }
    if (t > 4.6) { var xt = 70 * (1 - ss(t, 4.6, 5)); g.vivant('tortue', function (g, T) { var q = f_.vaEtVient(T, -100, 430, 21, 3.4), a = T * .36; f_.tortue(g, q.x - xt, 1082 + 15 * Math.sin(a), 46, q.c, q.d, T, 'nage', .97, -.10 * Math.cos(a)); }); }
    if (t > 4.8) { var s2 = -520 * Math.pow(1 - ss(t, 4.8, 7), 1.8); g.vivant('carpe2', function (g, T) { f_.carpeVive(g, NAGE[1].lit, s2 + f_.allure(T, 30, 4), 156, 24, .96, T); }); }
    // graine, petites racines, tige de la fleur
    u = (1 - ss(t, .5, 2)) * .42; if (u > 0) rond(g, 540, 1222, 120, 120, 0, { mat: 7, rampe: 'ocre', contour: 0, al: u, ton: .95, x: 120 }, 30);
    var gr = 1 - ss(t, 2.2, 3.4), r1 = ss(t, .3, 1.4) * (1 - ss(t, 3, 4)); if (r1 > 0) [[[540, 1236, 3], [548, 1258, 2.2], [540, 1286, .6]], [[546, 1250, 1.8], [584, 1262, 1.4], [608, 1264, .4]], [[541, 1254, 1.8], [508, 1268, 1.4], [484, 1266, .4]]].forEach(function (R, i) { var S = courbe(R, 16), m = Math.max(2, Math.ceil(16 * ss(r1, i * .2, .6 + i * .2))); if (m > 2) g.ruban(S.slice(0, m), { mat: 0, rampe: 'racine', graine: 40 + i, contour: 2, ton: .2, x: -.5 }); });
    var he = suite([.25, .7, 1, 2, 3, 4, 5, 6, 7], [0, 40, 98, 246, 366, 572, 592, 598, 600])(t), P = null, tp = null; if (t > .25) {
      var v = Math.min(1, he / H.L); P = monte(H.S, v); var cr = 1 - ss(t, .9, 1.9); tp = P[P.length - 1]; var dir = 0;
      tige(g, P, t, 1); if (cr > .02 && he > 8) { var C = [[tp[0], tp[1] + 6, tp[2]], [tp[0], tp[1], tp[2]]], al = cr * 2.9, ro = 13; for (i = 1; i <= 6; i++) { var a = al * i / 6; C.push([tp[0] + ro * (1 - Math.cos(a)), tp[1] - ro * Math.sin(a), tp[2] * (1 - .06 * i)]); } g.ruban(courbe(C, 22), { mat: 0, rampe: 'tige', graine: 1, contour: 2.3, ton: .10, al: .85, coupe: 1, x: -.5 }); tp = C[C.length - 1]; dir = al; }
      if (t < 1.9) boutonVert(g, tp[0], tp[1], (22 + 18 * ss(t, .6, 1.6)) * ss(t, .35, .8) * (1 - ss(t, 1.5, 1.9)), dir * 180 / PI, 90);
    }
    if (gr > 0) { var kk = 1 + .10 * ss(t, 0, 1.4); rond(g, 540, 1222, 35 * kk * mix(.4, 1, gr), 24 * kk * mix(.4, 1, gr), 0, { mat: 6, rampe: 'graine', contour: 3, ton: -.04, graine: 2, x: 2.6, al: ss(gr, 0, .3) }, 26); trait(g, [[522, 1211, .4], [536, 1206], [552, 1208, .4]], 3, { rampe: 'graine', ton: .96, al: .8 * gr }); u = ss(t, .1, .9); if (u > 0) trait(g, [[537, 1198, 1], [543, 1198 + 14 * u, .9], [537, 1198 + 27 * u, .5]], 3.4, { al: gr }); }
    // feuilles posées sur l'eau
    PADS.forEach(function (z, i) { u = eclot(t, z[5] - .1, z[5] + 1.2); if (u > .02) nenuphar(g, z[0], z[1], z[2] * u, z[3] * Math.min(1, .25 + u), z[4], 50 + i, 0, .04); });
    // petites fleurs de part et d'autre, puis la grande
    if (t > 4.95) { laFleur(g, 2.2 + ss(t, 4.95, 7) * 4.7, 884, 729, .33, 7); onde(g, 884, 738, 46, ss(t, 5.2, 5.8)); } if (t > 4.7) { laFleur(g, 2.2 + ss(t, 4.7, 7) * 3.9, 196, 733, .27, 11); onde(g, 196, 740, 38, ss(t, 5.1, 5.7)); }
    if (tp && t > 1.2) laFleur(g, t, tp[0], tp[1] + 2, 1, 0);
    onde(g, 543, 757, 46, ss(t, 3.2, 3.8)); onde(g, 214, 752, 24, ss(t, 3.8, 4.3)); onde(g, 866, 752, 24, ss(t, 4.6, 5.1));
    // bulles
    for (k = 0; k < 14; k++) { var ph = (t * .55 + k * .381) % 1, x = 540 + Math.sin(k * 5.3) * (60 + 22 * k) * .8, y = mix(1140, 775, ph), q = (2.6 + (k * 7 % 5) * .8) * ss(t, .8 + k * .3, 1.8 + k * .3) * ss(ph, 0, .1) * (1 - ss(ph, .9, 1)); if (q > .8) { rond(g, x, y, q + .6, q + .6, 0, { mat: 3, rampe: 'eau', contour: 1.5, ton: .34, al: .75, souple: 3, graine: k }, 10); } }
    // libellule et oiseaux
    u = ss(t, 5.9, 7); if (u > 0 && u < 1) libellule(g, mix(1150, 846, u), mix(180, 316, u) - 46 * Math.sin(PI * u), 50, mix(-2.6, -.55, ss(u, .3, 1)) - .0, 1); else if (u === 1) g.vivant('libellule', function (g, T) { f_.libelluleVive(g, T, [[846, 316], [930, 520], [790, 372], [884, 690], [980, 400]], 50, -.55, 2.6, 5); });
  }
  function onde(g, x, y, l, u) { if (u <= 0) return; trait(g, [[x - l, y + 2, .2], [x - l * .45, y - 2], [x - l * .1, y + 1]], 2, { al: .7 * u }); trait(g, [[x + l * .15, y + 1], [x + l * .5, y - 2], [x + l, y + 3, .2]], 2, { al: .7 * u }); }
  f_.nenuphar = nenuphar; f_.lotus = laFleur; f_.carpe = carpe; f_.libellule = libellule; f_.onde = onde; f_.tigeEau = tige; f_.monte = monte; f_.boutonVert = boutonVert;
  V.scene('lotus', { n: 7, sol: 1166, prepare: prepare, dessine: dessine });
})();

/* Défi de 14 jours : sous terre la racine avance, la pousse perce le sol, puis le bambou monte d'un segment chaque jour. Voir croissance.js. */
(function () {
  'use strict';
  var V = window.MDO_VIVANT, o = V.o, ss = o.ss, mix = o.mix, borne = o.borne, suite = o.suite, eclot = o.eclot, courbe = o.courbe, lire = o.lire, PI = Math.PI, DEG = PI / 180;
  var f_ = V.formes, rond = f_.rond, petale = f_.petale, brins = f_.brins, fleur = f_.fleur, oiseau = f_.oiseau, RY = 1092;
  function sol(x) { return 1004 + 6 * Math.sin((1080 - x) / 170 + .6) + 3 * Math.sin((1080 - x) / 53); }
  function rac(x) { return RY + 7 * Math.sin((x - 540) / 62) - 3 * Math.sin((x - 540) / 23); }
  // une canne : pied, hauteur, inclinaison, cambrure, rayon, jour où elle perce le sol, jour où elle est complète, segments, premier nœud à rameaux, taille des feuilles ; de l'arrière vers l'avant
  var CANNES = [
    { x: 592, h: 770, i: 34, c: 10, r: 9.5, j: 8.0, f: 12.9, n: 11, b: 5, l: .84 },
    { x: 488, h: 720, i: -40, c: 10, r: 10, j: 7.3, f: 12.8, n: 10, b: 4, l: .84 },
    { x: 396, h: 610, i: -112, c: 22, r: 10, j: 6.2, f: 12.6, n: 9, b: 3, l: .88 },
    { x: 692, h: 660, i: 122, c: -24, r: 10.5, j: 6.8, f: 12.8, n: 9, b: 3, l: .90 },
    { x: 442, h: 835, i: -78, c: 18, r: 12.5, j: 4.1, f: 12.5, n: 12, b: 5, l: .96 },
    { x: 640, h: 800, i: 86, c: -18, r: 13, j: 5.2, f: 12.7, n: 11, b: 4, l: .98 },
    { x: 540, h: 862, i: 18, c: -10, r: 16, j: 1.55, f: 12.5, n: 14, b: 5, l: 1.06 }
  ], RAC = [], BRINS = [];

  function rameau0(r, i, s, L) {   // un rameau : longueur, départ et fin de l'arc, éventails de feuilles le long de l'arc
    var E = [[.40, 2], [.62, 3], [.82, 3], [1, 5]].map(function (z, k) {
      var N = z[1], F = [], m, cote = k === 3 ? 0 : (k % 2 ? 1 : -1); for (m = 0; m < N; m++) { var q = N > 1 ? m / (N - 1) * 2 - 1 : 0; F.push([q * (k === 3 ? 54 : 30) + r(-7, 7), (1.06 - .24 * q * q) * r(.86, 1.10) * (k === 3 ? 1 : .86), r(-.07, .13), r()]); }
      F.sort(function (a, b) { return Math.abs(b[0]) - Math.abs(a[0]); }); return { p: z[0], d: cote * r(34, 52), F: F };
    });
    return { i: i, s: s, L: L, a: r(24, 40), z: r(98, 122), E: E };
  }
  function prepare() {
    CANNES.forEach(function (c, k) { c.ys = sol(c.x); c.yr = rac(c.x); c.fin = 14; plante(c, k); });
    var r = o.hasard(5), x; for (x = 156; x < 930; x += 27) RAC.push([x + r(-7, 7), r(24, 66), r(-20, 20), r(1.1, 2.1), r(-8, 8)]);
    for (x = 330; x < 760; x += 4) BRINS.push([x + r(-1.5, 1.5), r(8, 22), r(-7, 7), r(-.1, .4), r()]);
  }
  function plante(c, k) {   // le squelette d'une canne, fixé d'avance
      var P = [], i, w = [], t = 0, r = o.hasard(70 + k * 9); for (i = 0; i <= 10; i++) { var s = i / 10; P.push([c.x + c.i * Math.pow(s, 1.6) + c.i * .75 * Math.pow(s, 6) + c.c * Math.sin(PI * s), c.ys + 2 - c.h * s, 1]); } c.S = courbe(P, 100); c.L = c.S[99][3];
      for (i = 0; i < c.n; i++) { w[i] = .40 + .9 * Math.sin(PI * Math.pow((i + .7) / (c.n + .6), .85)); t += w[i]; } c.e = w.map(function (q) { return q / t * c.L; });
      var pas = (c.f - c.j - 1.2) / (c.n - 1); c.t = w.map(function (q, i) { return c.j + pas * i; }); c.d = Math.max(1.5, pas * 1.8);
      c.B = []; for (i = c.b; i < c.n; i += k < 2 ? 2 : 1) (k === 6 && i % 2 ? [1, -1] : [(i + k) % 2 ? 1 : -1]).forEach(function (s) { c.B.push(rameau0(r, i, s, r(104, 146) * (1 - .04 * (i - c.b)) * c.l)); });
      c.H = rameau0(r, c.n, c.i < 0 ? -1 : 1, 118 * c.l); c.H.z = r(100, 118);
      c.G = []; for (i = c.b; i < c.n; i += k < 2 ? 3 : 2) c.G.push(rameau0(r, i, (i + k) % 2 ? -1 : 1, r(120, 168) * c.l));   // feuilles pâles, au lavis, derrière tout le reste
  }
  function lame(g, x, y, a, L, l, gr, ton, sp, rampe, pale) {   // feuille de bambou : longue, fine, un peu retombante ; a en radians depuis la verticale
    if (L < 3) return; var P = [], i, n = 10, cb = Math.sin(a) * .40, px = x, py = y; for (i = 0; i < n; i++) { var t = i / (n - 1), b = a + cb * t; P.push([px, py, l * Math.pow(Math.max(0, Math.sin(PI * Math.pow(t, .60))), .86) * (1 - .22 * t), t * L]); px += Math.sin(b) * L / (n - 1); py -= Math.cos(b) * L / (n - 1); }
    g.ruban(P, { mat: 1, rampe: rampe, graine: gr, ton: ton + (pale ? .16 : 0), contour: pale ? 0 : mix(1.1, 1.9, borne(L / 60, 0, 1)), x: pale ? -2 : -1, al: pale ? .42 : 1, souple: sp });
  }
  function rameau(g, b, x, y, de, t, j, l, gr, pale, dern) {   // l'arc s'allonge et ploie, puis chaque éventail s'ouvre comme une main ; toujours fini au dernier jour
    dern = dern || 14; j = Math.min(j, dern - 1.2); t = (t - j) / Math.min(2.8, dern - .03 - j) * 2.8; j = 0; var u = ss(t, 0, 2); if (u <= 0) return; var n = 16, P = [], A = [], i, L = b.L * u, px = x, py = y, z = mix(46, b.z, u), r0 = 2.5 * l; for (i = 0; i < n; i++) { var q = i / (n - 1), a = de + b.s * mix(b.a, z, Math.pow(q, 1.25)) * DEG; A.push(a); P.push([px, py, r0 * (1 - .66 * q), q * L]); px += Math.sin(a) * L / (n - 1); py -= Math.cos(a) * L / (n - 1); }
    if (!pale) g.ruban(P, { mat: 3, rampe: 'lame', graine: gr, contour: 1.7, ton: -.10, souple: 1.2 });
    b.E.forEach(function (e, k) {
      var v = eclot(t, j + .45 + e.p * 1.05, j + 1.75 + e.p * 1.05); if (v < .03) return; var m = Math.min(n - 1, Math.round(e.p * (n - 1))), p = P[m], a = A[m] + e.d * DEG, w = (e.d ? 15 : 2) * l * Math.min(1, v), ex = p[0] + Math.sin(a) * w, ey = p[1] - Math.cos(a) * w; if (e.d && !pale) g.ruban([[p[0], p[1], 1.4, 0], [(p[0] + ex) / 2, (p[1] + ey) / 2, 1.2, w / 2], [ex, ey, 1, w]], { mat: 3, rampe: 'lame', contour: 1.3, ton: -.1, graine: k, souple: 1.2 });
      e.F.forEach(function (f, q) { var e1 = pale ? 1.35 : 1; lame(g, ex, ey, a + f[0] * DEG * mix(.25, 1, v), 80 * l * f[1] * v * e1, 7.0 * l * Math.min(1, v) * e1 * e1, gr * 7 + k * 5 + q, f[2] + .12 * (1 - ss(t, j + 1.4, j + 4)), 4.5, f[3] < .22 ? 'jeune' : 'lame', pale); });
    });
  }
  function racine(g, t) {
    var lg = mix(30, 392, suite([0, 1, 3, 7, 12], [0, .10, .32, .70, 1])(borne((t - .2) * 1.06, 0, 12))), ld = mix(30, 388, suite([0, 1, 3, 7, 12], [0, .10, .30, .68, 1])(borne((t - .6) * 1.02, 0, 12)));
    RAC.forEach(function (c, k) { var d = c[0] - 540, u = ss((d < 0 ? lg : ld) - Math.abs(d), 6, 110); if (u <= 0) return; var y = rac(c[0]) + 5, l = c[1] * u; g.ruban(courbe([[c[0], y, c[3]], [c[0] + c[4] * u, y + l * .45, c[3] * .8], [c[0] + c[2] * u, y + l, .3]], 9), { mat: 0, rampe: 'racine', graine: k, contour: 1.4, ton: .12, x: -.5 }); });
    var P = [], i, n = 54; for (i = 0; i < n; i++) { var x = mix(540 - lg, 540 + ld, i / (n - 1)), d = x < 540 ? x - 540 + lg : 540 + ld - x, b = x < 540 ? (540 - x) / 392 : (x - 540) / 388; P.push([x, rac(x), 10.5 * (1 - .42 * b) * Math.pow(borne(d / 30, 0, 1), .55), x - 540 + lg]); }
    g.ruban(P, { mat: 5, rampe: 'racine', graine: 3, contour: 2.6, ton: .04, x: 36, a0: 3600 - lg });
  }
  function pointe(g, x, y, deg, L, r, gr, al) {   // la pousse serrée dans ses gaines
    if (L < 3) return; petale(g, x, y + 2, deg, L, r * 1.06, 0, .02, gr, { rampe: 'gaine', contour: 2.5, fonce: .16, ombre: 0, souple: 0, al: al }); petale(g, x - r * .18, y + 3, deg - 5, L * .74, r * .92, .10, -.03, gr + 1, { rampe: 'gaine', contour: 2.2, fonce: .18, souple: 0, al: al }); petale(g, x + r * .2, y + 4, deg + 6, L * .50, r * .86, -.12, .05, gr + 2, { rampe: 'gaine', contour: 2.2, fonce: .18, souple: 0, al: al });
  }
  function souche(g, c, t, k) {   // sous la terre : la tige blanche qui monte vers la lumière
    var m = ss(t, c.j - 1.3, c.j); if (t < c.j - 1.3) return m; var yb = c.yr - 4, yt = mix(yb - 2, c.ys + 1, m), U = [], i; for (i = 0; i < 8; i++) { var v = i / 7; U.push([c.x + 3 * Math.sin(v * 3 + k), mix(yb, yt, v), mix(c.r * .62, c.r * .90, v) * Math.min(1, .5 + m), (yb - yt) * v]); }
    g.ruban(U, { mat: 5, rampe: 'racine', graine: k + 9, contour: 2.6, ton: .08, x: 29, coupe: 1, al: ss(m, 0, .06) }); return m;
  }
  function canne(g, c, t, k) {
    var m = souche(g, c, t, k), r0 = c.r, i, p, q, w, a0, l; if (t < c.j - 1.3) return; if (t < c.j) { pointe(g, c.x, mix(c.yr - 6, c.ys, m) + 2, 0, mix(10, 76, Math.pow(m, .6)) * (.62 + r0 / 42), r0 * .88 * 1.04 * mix(.3, 1, ss(m, 0, .4)), k * 5, ss(m, 0, .06)); return; }
    var s = 0, N = [], R = [], bout = c.f - .9; for (i = 0; i < c.n; i++) { N.push(s); R.push(r0 * (1 - .70 * Math.pow(i / c.n, 1.7)) * (.88 + .12 * ss(t, c.t[i], c.t[i] + 3))); s += c.e[i] * ss(t, c.t[i], c.t[i] + c.d); } N.push(s); R.push(r0 * .28);
    function dir(a) { var A = lire(c.S, Math.max(0, a - 4)), B = lire(c.S, a + 4); return Math.atan2(B[0] - A[0], A[1] - B[1]); }
    function branche(b, z) { var j = c.t[b.i] + .85 * c.d, p = lire(c.S, N[b.i]); rameau(g, b, p[0], p[1], dir(N[b.i]), t, j, c.l, k * 40 + z * 3, 0, c.fin); }
    c.B.forEach(function (b, z) { if (z % 2) branche(b, z); });
    for (i = 0; i < c.n; i++) {
      a0 = N[i]; l = N[i + 1] - a0; if (l < 2) break; var P = [], n = 8, h; for (h = 0; h < n; h++) { w = h / (n - 1); p = lire(c.S, a0 + l * w); P.push([p[0], p[1], mix(R[i], R[i + 1], w) * (.98 + .08 * Math.pow(Math.abs(2 * w - 1), 4)), l * w]); }
      g.ruban(P, { mat: 5, rampe: 'bambou', graine: k * 17 + i, contour: mix(2, 2.7, borne(R[i] / 12, 0, 1)), x: l, coupe: 1, ton: -.02 + .08 * (1 - ss(t, c.t[i], c.t[i] + 4)) });
      if (i) { p = lire(c.S, a0); rond(g, p[0], p[1], R[i] * 1.15, 2.6, dir(a0), { mat: 3, rampe: 'bambou', contour: 1.8, ton: .18, graine: i, al: ss(l, 2, 16) }, 10); }
      var g0 = Math.min(c.t[i] + c.d * .75, bout - .3), g1 = Math.min(g0 + 1.5, bout + .7); q = 1 - ss(t, g0, g1); if (q > .02 && i) { var sd = i % 2 ? 1 : -1; p = lire(c.S, a0); petale(g, p[0], p[1] + 2, dir(a0) / DEG + sd * (1 - q) * 34, Math.min(c.e[i] * .86, l * .9 + 10) * mix(.5, 1, q), R[i] * 1.02, sd * .1, .02, k * 40 + i, { rampe: 'gaine', contour: 2.1, fonce: .16, souple: 0, al: ss(q, 0, .3) * ss(l, 2, 26) }); }
    }
    c.B.forEach(function (b, z) { if (!(z % 2)) branche(b, z); });
    // le sommet : la pointe tant que la canne monte, puis un dernier rameau qui ploie
    p = lire(c.S, s); var de = dir(s), fin = ss(t, bout - .2, bout + .9); rameau(g, c.H, p[0], p[1], de, t, bout - 1.1, c.l, k * 90 + 7, 0, c.fin);
    pointe(g, p[0], p[1], de / DEG, (.62 + r0 / 42) * suite([0, .8, 3, 8], [76, 86, 72, 60])(t - c.j) * (1 - fin), mix(R[Math.min(c.n, i)], R[c.n], ss(t, bout - 2, bout)) * 1.04, k * 5, ss(1 - fin, 0, .2));
  }

  // les moulins à prière : un abri de bois sort de l'herbe, son toit s'ouvre, puis trois moulins s'y installent et tournent
  function moulins(g, t) {
    var cx = 838, hb = 858, bb = 970, u, i, P, v, X;
    function poutre(x0, x1, y, r, gr) { var Q = [], n = 14; for (i = 0; i < n; i++) Q.push([mix(x0, x1, i / (n - 1)), y, r, (x1 - x0) * i / (n - 1)]); g.ruban(Q, { mat: 0, rampe: 'bois', graine: gr, contour: 2.1, coupe: 1, x: -.2, ton: -.04 }); }
    [-94, 94].forEach(function (d, k) { u = ss(t, 10.02 + k * .07, 10.58 + k * .07); if (u <= 0) return; var x = cx + d, y0 = sol(x) + 5, y1 = mix(y0, hb - 6, u); P = []; for (i = 0; i < 12; i++) P.push([x, mix(y0, y1, i / 11), 6.8, (y0 - y1) * i / 11]); g.ruban(P, { mat: 0, rampe: 'bois', graine: 60 + k, contour: 2.3, coupe: 1, x: -.2 }); });
    u = ss(t, 10.42, 10.82); if (u > .01) { poutre(cx - 94, cx - 94 + 188 * u, hb + 7, 4.6, 63); poutre(cx + 94 - 188 * u, cx + 94, bb, 5.2, 64); }
    [-56, 0, 56].forEach(function (d, k) {
      var j = 11.18 + k * .14, x = cx + d, r, yt, yb; v = eclot(t, j, j + .52); u = ss(t, j - .16, j + .08); if (u > 0) f_.trait(g, [[x, hb + 10], [x, mix(hb + 10, bb - 3, u)]], 2.6); if (v < .04) return; r = 22 * v; yt = 915 - 33 * v; yb = 915 + 33 * v;
      f_.trait(g, [[x, yb + 8], [x + 1.5, yb + 17], [x, yb + 27]], 2.4 * Math.min(1, v), { rampe: 'drapr', ton: .5, souple: 1.8 });
      function coiffe(y, s, gr, to) {   // capuchon doré : un bord droit, un dôme qui se referme
        var C = [], m = 12, z; for (z = 0; z < m; z++) { var w = z / (m - 1); C.push([x, y + s * w * 14 * v, r * 1.10 * Math.pow(Math.max(0, 1 - Math.pow(w, 1.7)), .62) + .8, w * 14]); } g.ruban(C, { mat: 6, rampe: 'or', contour: 1.9, graine: gr, x: -1, ton: to, coupe: 1 });
        f_.trait(g, [[x - r * 1.14, y], [x, y], [x + r * 1.14, y]], 4.6 * Math.min(1, v)); f_.trait(g, [[x - r * 1.06, y], [x, y], [x + r * 1.06, y]], 1.9 * Math.min(1, v), { rampe: 'or', ton: .72 });
      }
      P = []; for (i = 0; i < 8; i++) P.push([x, mix(yt, yb, i / 7), r, (yb - yt) * i / 7]); g.ruban(P, { mat: 11, rampe: 'drapr', graine: 74 + k * 7, contour: 2.2, x: yb - yt, coupe: 1 }); coiffe(yb, 1, 70 + k, -.04); coiffe(yt, -1, 80 + k, .02);
    });
    v = eclot(t, 10.42, 10.98); if (v > .02) {   // le toit de tuiles, relevé aux deux bouts
      var B = [], n = 34, H = 42 * Math.min(1, v); P = []; for (i = 0; i < n; i++) { var q = -1 + 2 * i / (n - 1), a = Math.abs(q), yb = hb + 3 - 15 * Math.pow(a, 3.4), yh = mix(hb + 3 - H, yb - 3, Math.pow(borne((a - .44) / .56, 0, 1), .70)); X = cx + q * 130 * v; P.push([X, (yb + yh) / 2, (yb - yh) / 2, (q + 1) * 130]); B.push([X, yb + 1.5]); }
      g.ruban(P, { mat: 5, rampe: 'tuile', graine: 71, contour: 2.3, x: 13, ton: .02 }); f_.trait(g, B, 5); f_.trait(g, B, 2.4, { rampe: 'bois', ton: .62 });
      P = []; for (i = 0; i < 12; i++) { q = -1 + 2 * i / 11; P.push([cx + q * 64 * v, hb + 1 - H - 5 * Math.pow(Math.abs(q), 4), 4.2, (q + 1) * 64]); } g.ruban(P, { mat: 3, rampe: 'bois', graine: 72, contour: 2.1, ton: -.16 }); rond(g, cx, hb - 6 - H, 7 * v, 7.6 * v, 0, { mat: 6, rampe: 'or', contour: 1.9, x: -1, graine: 73 }, 14);
    }
    [cx - 94, cx + 94].forEach(function (x, k) { u = ss(t, 10.1 + k * .07, 10.9); if (u > 0) { brins(g, x - 8, sol(x) + 5, 22 * u, 4, 66 + k, 3.4); brins(g, x + 9, sol(x) + 5, 18 * u, 4, 68 + k, 3.4); } });
  }

  function dessine(t, g) {
    var u; u = (1 - ss(t, .6, 2.4)) * .45; if (u > 0) rond(g, 540, RY, 130, 130, 0, { mat: 7, rampe: 'ocre', contour: 0, al: u, ton: .95, x: 130 }, 30);
    if (t > 6.4) g.vivant('oiseaux', function (g, T) { var L = [[210, 250, 15, 6.4], [252, 220, 11, 7.6], [166, 216, 9, 9], [900, 190, 12, 11]].map(function (z, i) { var w = borne((t - z[3]) / 8, 0, 1); return [z[0] + (i === 3 ? -40 : 60) * (1 - w), z[1] + 46 * (1 - w), z[2], ss(t, z[3], z[3] + 1.2)]; }); f_.troupe(g, T, L, -25); });
    CANNES.forEach(function (c, k) { if (t > c.j) c.G.forEach(function (b, z) { var j = c.t[b.i] + 1.0 * c.d, h = 0, i; if (t < Math.min(j, 12.8)) return; for (i = 0; i < b.i; i++) h += c.e[i] * ss(t, c.t[i], c.t[i] + c.d); var p = lire(c.S, h), q = lire(c.S, h + 5); rameau(g, b, p[0], p[1], Math.atan2(q[0] - p[0], p[1] - q[1]), t, j, c.l, k * 50 + z * 5 + 400, 1); }); });
    CANNES.forEach(function (c, k) { if (k < 6) canne(g, c, t, k); }); racine(g, t); canne(g, CANNES[6], t, 6);
    moulins(g, t);
    // guirlande de lampions entre les cannes
    u = ss(t, 12.02, 12.5); if (u > 0) {
      var A = [434, 742], B = [648, 730], C = [], i; for (i = 0; i <= 16; i++) { var v = u * i / 16; C.push([mix(A[0], B[0], v), mix(A[1], B[1], v) + 30 * 4 * v * (1 - v), 1.05, i * 12]); } g.ruban(C, { mat: 4 });
      [[.22, 18], [.78, 18]].forEach(function (z, n) { var w = eclot(t, 12.3 + n * .16, 12.8 + n * .16); if (w < .05) return; f_.lampion(g, mix(A[0], B[0], z[0]), mix(A[1], B[1], z[0]) + 30 * 4 * z[0] * (1 - z[0]), z[1] * w, 12 * w, ss(t, 12.6, 13), 80 + n); });
    }
    // l'herbe revient au pied des cannes
    CANNES.forEach(function (c, k) { u = ss(t, c.j + .2, c.j + 2); if (u > 0) { brins(g, c.x - c.r - 3, sol(c.x) + 4, 24 * u, 4, 40 + k, 3.4); brins(g, c.x + c.r + 3, sol(c.x) + 4, 21 * u, 4, 50 + k, 3.4); } });
    BRINS.forEach(function (z) { var d = 1e9; CANNES.forEach(function (c) { if (t > c.j) d = Math.min(d, Math.abs(z[0] - c.x) / (c.r + 6) + 2 * (1 - ss(t, c.j, c.j + 1.2))); }); var h = z[1] * (1 - ss(d, .8, 2)); if (h > 1) { var y = sol(z[0]); g.ruban([[z[0], y + 3, 1.5, 0], [z[0] + z[2] * .12, y - h * .35, 1.4, h * .35], [z[0] + z[2] * .45, y - h * .7, 1, h * .7], [z[0] + z[2], y - h, .1, h]], { mat: 3, rampe: 'vert', contour: .9, ton: z[3], graine: z[4] * 9, souple: 1.6 }); } });
    [[352, 30, 0], [372, 21, 1], [122, 25, 2], [806, 29, 1], [866, 24, 2], [776, 22, 0], [588, 22, 2], [418, 23, 1], [668, 25, 0]].forEach(function (z, i) { var j = 9.6 + i * .38, v = eclot(t, j, j + 1.2); if (v > .02) fleur(g, z[0], sol(z[0]) + 2, z[1] * v, 8.5, ss(t, j + .4, j + 1.5), ['blanc', 'cerisier', 'ocre'][z[2]], 30 + i); });
    // la grue passe devant les bambous, la tortue traverse l'herbe, le méditant respire
    if (t > 11.6) g.vivant('grue', function (g, T) { f_.passage(g, T, 4, 88, 18, [400, 296], 1.5, 1); });
    f_.moine(g, t, { x: 146, y: 796, l: 177, h: 215, de: 13.05, a: 13.9 });
    if (t > 8.6) g.vivant('tortue', function (g, T) { var q = f_.vaEtVient(T, 1130, -60, 17, 4); f_.tortue(g, q.x, sol(q.x) - 2, 39, q.c, q.d, T, 'marche', 1, 0); });
  }
  f_.plante = plante; f_.canne = canne; f_.lame = lame;
  V.scene('bambou', { n: 14, sol: 1004, prepare: prepare, dessine: dessine });
})();

/* Défi de 30 jours : le jardin vivant. Des graines dorment dans la terre, chaque jour en réveille une. Au milieu, une pierre plate attend. Voir croissance.js. */
(function () {
  'use strict';
  var V = window.MDO_VIVANT, o = V.o, ss = o.ss, mix = o.mix, borne = o.borne, suite = o.suite, eclot = o.eclot, courbe = o.courbe, lire = o.lire, PI = Math.PI, DEG = PI / 180;
  var f_ = V.formes, feuille = f_.feuille, trait = f_.trait, rond = f_.rond, petale = f_.petale, brins = f_.brins;
  function sol(x) { return 1004 + 6 * Math.sin(x / 170 + .6) + 3 * Math.sin(x / 53); }
  function fond(x) { var u = Math.min(1, Math.abs((x - 800) / 186)); return 1009 + 140 * Math.sqrt(Math.max(0, 1 - Math.pow(u, 3.2))); }

  // ───────────── deux petits arbres : squelette adulte depuis le pied, branches et touffes avec leur jour de naissance ─────────────
  var CERISIER = {
    x: 224, e: 1.32, rampe: 'cerisier', graine: [21, 14, 60], j: 1, fane: [17.6, 20.6], feuille: 'jeune',
    haut: suite([1, 2, 4, 7, 11, 16, 22, 28, 30], [.03, .10, .21, .35, .53, .72, .88, .98, 1]), gros: suite([0, 2, 5, 9, 14, 20, 26, 30], [.12, .14, .19, .28, .47, .70, .92, 1]),
    tronc: [[0, 0, 19], [-5, -46, 15.5], [9, -104, 13.5], [1, -166, 11.5], [-14, -224, 9], [-8, -284, 6.5], [6, -332, 3.6]],
    racines: [[4, 0, 19], [9, 40, 12], [-2, 92, 8], [8, 150, 4.5], [0, 196, 1.2]],
    rac2: [[2.5, 12, [[0, 8, 11], [-40, 34, 9], [-92, 46, 6], [-140, 84, 2]]], [4, 13, [[2, 10, 11], [44, 40, 9], [104, 48, 6], [152, 92, 2]]], [9, 12, [[0, 60, 6], [-36, 92, 5], [-66, 148, 1.6]]], [11, 12, [[2, 64, 6], [38, 104, 5], [60, 162, 1.6]]]],
    branches: [[.40, 7.5, 9, [[0, 0, 9], [-36, -24, 8], [-78, -36, 6], [-120, -64, 3]]], [.50, 8.7, 9, [[0, 0, 9], [38, -20, 8], [82, -48, 6], [126, -60, 3]]], [.67, 10.8, 8, [[0, 0, 7.5], [-28, -34, 6.4], [-56, -72, 4.6], [-92, -100, 2.6]]], [.75, 12, 8, [[0, 0, 7], [30, -30, 6], [62, -68, 4.4], [80, -108, 2.6]]]],
    // touffes : branche (-1 : tronc), place, décalage, demi-largeur, rapport, clarté, jour ; D : derrière le bois
    der: [[-1, .70, -44, 0, 52, .74, -.04, 18.2], [-1, .72, 46, -4, 52, .74, -.05, 18.6], [0, .62, 4, -34, 46, .72, -.03, 18.0], [1, .6, 2, -40, 46, .72, -.04, 18.4], [-1, .9, -30, -16, 50, .74, -.03, 19.2], [-1, .9, 36, -18, 48, .74, -.03, 19.6]],
    dev: [[0, 1, -2, -6, 54, .70, .05, 16.5], [0, .74, -8, 20, 40, .68, -.02, 17.2], [0, .5, -2, -14, 38, .70, .04, 17.9], [1, 1, 6, -6, 56, .70, .05, 16.8], [1, .74, 8, 22, 40, .68, -.02, 17.5], [1, .48, 4, -14, 38, .70, .03, 18.2], [2, 1, -4, -8, 54, .72, .06, 17.0], [2, .6, -14, 6, 42, .70, .02, 18.1], [3, 1, 6, -10, 54, .72, .06, 17.3], [3, .6, 16, 4, 42, .70, .02, 18.4], [-1, 1, 0, -14, 60, .74, .09, 16.9], [-1, .80, -6, -4, 46, .72, .04, 18.8], [-1, .93, 38, 6, 42, .72, .06, 19.2], [-1, .93, -40, 4, 44, .72, .05, 19.5]]
  };
  var ERABLE = {
    x: 566, e: 1.14, rampe: 'erable', graine: [13, 9, 48], j: 7, fane: [20.2, 23], feuille: 'erable',
    haut: suite([7, 8, 10, 13, 17, 22, 27, 30], [.04, .14, .29, .47, .67, .86, .97, 1]), gros: suite([6, 9, 13, 18, 23, 28, 30], [.14, .19, .31, .52, .78, .96, 1]),
    tronc: [[0, 0, 14], [6, -40, 11.5], [-6, -84, 10], [10, -130, 8], [30, -172, 5.5], [44, -214, 3]],
    racines: [[0, 0, 14], [-4, 34, 9], [6, 80, 6], [-2, 138, 1.2]],
    rac2: [[9, 11, [[0, 8, 8], [-34, 30, 6.5], [-78, 40, 4], [-112, 72, 1.6]]], [11, 11, [[0, 10, 8], [24, 42, 6], [34, 92, 4], [52, 140, 1.4]]], [14, 11, [[0, 44, 5], [-30, 78, 4], [-48, 124, 1.4]]]],
    branches: [[.45, 12.5, 9, [[0, 0, 7], [34, -16, 6], [74, -18, 4.6], [112, -34, 2.4]]], [.52, 13.5, 9, [[0, 0, 6.5], [-24, -24, 5.4], [-48, -44, 4], [-64, -74, 2.2]]], [.74, 15.5, 8, [[0, 0, 5.4], [26, -18, 4.4], [56, -32, 3.4], [84, -56, 2]]]],
    der: [[-1, .72, -34, 4, 40, .60, -.05, 20.8], [0, .6, 0, -26, 42, .58, -.04, 21.2], [-1, .9, 28, -2, 42, .58, -.04, 21.6]],
    dev: [[0, 1, 6, -2, 46, .56, .04, 19.0], [0, .66, 6, 16, 38, .54, -.02, 19.7], [0, .4, 4, -10, 32, .56, .03, 20.4], [1, 1, -2, -6, 46, .58, .05, 19.3], [1, .6, -14, 8, 36, .56, 0, 20.1], [2, 1, 8, -6, 44, .56, .06, 19.6], [2, .55, 10, 10, 34, .54, .01, 20.7], [-1, 1, 0, -10, 48, .60, .08, 19.2], [-1, .78, -18, -6, 38, .58, .04, 21.2]]
  };
  var CANNES = [{ x: 1020, h: 520, i: -70, c: 10, r: 8.2, j: 9.5, f: 23, n: 9, b: 4, l: .66 }, { x: 1066, h: 480, i: 4, c: -4, r: 8, j: 14, f: 25, n: 8, b: 3, l: .64 }, { x: 1044, h: 650, i: -40, c: -6, r: 10.4, j: 3, f: 20, n: 10, b: 4, l: .74 }];

  // ───────────── les fleurs : place, profondeur de la graine, hauteur, sorte, jour de levée, jours jusqu'à la fleur, taille, couleur ─────────────
  var FLEURS = [
    [292, 34, 52, 'marguerite', 2, 3.2, 15, 'blanc'], [314, 44, 62, 'tulipe', 5, 3.4, 15, 'drapr'], [270, 28, 40, 'marguerite', 8, 3, 13, 'blanc'],
    [102, 36, 50, 'coquelicot', 11, 3.4, 14, 'drapr'], [126, 42, 62, 'coquelicot', 12.4, 3.4, 15, 'drapr'], [30, 40, 78, 'lavande', 13, 4, 15, 'iris'], [50, 30, 92, 'lavande', 14, 4, 15, 'iris'], [72, 44, 72, 'lavande', 15, 4, 14, 'iris'],
    [522, 32, 46, 'marguerite', 16, 3, 14, 'blanc'], [540, 44, 58, 'tulipe', 17.4, 3.4, 14, 'cerisier'], [334, 30, 42, 'tulipe', 19, 3.2, 13, 'or'], [84, 30, 34, 'marguerite', 20.4, 3, 12, 'blanc'], [594, 34, 40, 'marguerite', 21.5, 3, 12, 'blanc'], [1000, 34, 42, 'coquelicot', 22.6, 3.2, 12, 'drapr'], [12, 44, 46, 'marguerite', 23.6, 3, 12, 'blanc']
  ];
  var IRIS = [[652, 112, 10, 4, 13], [670, 138, 11.2, 4, 14], [636, 84, 12.6, 4, 12]];   // dans l'eau, près du bord
  var PADS = [[712, 998, 46, 9, .5, 4, 734], [890, 996, 44, 8.6, 2.6, 7.5, 866], [816, 984, 30, 6, .2, 12, 806], [946, 1002, 25, 5.4, 1.2, 15.5, 912], [768, 1005, 27, 5.8, 2.2, 18.5, 772]];
  var HERBES = [[248, 30, 5, 1.5], [346, 22, 4, 3], [156, 26, 5, 4.5], [500, 24, 4, 6], [584, 30, 5, 8.5], [8, 30, 5, 7], [1008, 28, 5, 10], [1078, 30, 5, 11], [228, 22, 4, 12], [548, 22, 4, 14]];

  var GONFLE = suite([0, .12, .45, .8, 1], [0, .17, .58, .92, 1]);
  function prepare() {
    [CERISIER, ERABLE].forEach(function (A, n) {
      function gr(P, m) { return P.map(function (p) { return [p[0] * A.e, p[1] * A.e, p[2] * m]; }); } A.tronc = gr(A.tronc, Math.pow(A.e, .6)); A.branches.forEach(function (z) { z[3] = gr(z[3], Math.pow(A.e, .6)); }); A.der.concat(A.dev).forEach(function (z) { z[2] *= A.e; z[3] *= A.e; z[4] *= Math.pow(A.e, .85); });
      A.n = n; A.S = courbe(A.tronc, 60); A.L = A.S[59][3]; A.R = courbe(A.racines, 50); A.RL = A.R[49][3]; A.r2 = A.rac2.map(function (z) { return { j: z[0], d: z[1], S: courbe(z[2], 24) }; }); A.B = A.branches.map(function (z) { return { f: z[0], j: z[1], d: z[2], S: courbe(z[3], 24) }; });
      ['der', 'dev'].forEach(function (k, m) { A[k] = A[k].map(function (z, i) { var p = z[0] < 0 ? lire(A.S, z[1] * A.L) : null, b, q; if (!p) { b = A.B[z[0]]; p = lire(A.S, b.f * A.L); q = lire(b.S, z[1] * b.S[23][3]); p = [p[0] + q[0], p[1] + q[1]]; } return { b: z[0], f: z[1], dx: z[2], dy: z[3], a: z[4], r: z[5], t: z[6], j: z[7], g: n * 50 + m * 25 + i, y: p[1] + z[3] }; }).sort(function (a, b) { return b.y - a.y; }); });
    });
    CANNES.forEach(function (c, k) { c.ys = sol(c.x); c.yr = 1070 + 3 * Math.sin(c.x / 14); c.fin = 27; f_.plante(c, 10 + k); });
  }

  // ───────────── un arbre à son jour ─────────────
  function arbre(g, A, t) {
    var ys = sol(A.x), k = A.haut(t), kr = A.gros(t), kl = Math.pow(k, .86), dg = A.graine[2], m = ss(t, A.j - .85, A.j), bas = dg + (A.RL - dg) * (1 - Math.pow(1 - borne((t - A.j + 1) / 15, 0, 1), 1.7)), P = [], i, s, p, BR = [], gr = 1 - ss(t, A.j + 3, A.j + 5.5), v;
    if (gr > 0) { var h = (1 - ss(t, A.j + .2, A.j + 1.6)) * ss(t, A.j - 2.2, A.j - 1) * .5; if (A.n === 0) h = (1 - ss(t, .5, 2)) * .5; if (h > 0) rond(g, A.x, ys + dg, 78, 78, 0, { mat: 7, rampe: 'ocre', contour: 0, al: h, ton: .95, x: 78 }, 26); }
    function pose(q) { return [A.x + q[0] * kl, ys + q[1] * k]; }
    if (t > A.j - 1) {
      for (i = 0; i < 26; i++) { s = mix(bas, m < 1 ? dg * (1 - m) : 0, i / 25); p = lire(A.R, s); P.push([A.x + p[0] * mix(.5, 1, kr), ys + p[1], Math.max(2.1, p[2] * kr) * Math.pow(borne((bas - s) / 40, 0, 1), .55), -s]); } var nb = P.length;
      if (m >= 1) for (i = 1; i < 34; i++) { s = A.L * i / 33; p = lire(A.S, s); var z = pose(p); P.push([z[0], z[1], Math.max(1.9, p[2] * kr), s]); }
      A.B.forEach(function (b, n) {
        v = 1 - Math.pow(1 - borne((t - b.j) / b.d, 0, 1), 1.7); BR[n] = null; if (v <= .01) return; var p0 = pose(lire(A.S, b.f * A.L)), Lb = b.S[23][3], Q = [], q; for (i = 0; i < 18; i++) { s = Lb * v * i / 17; q = lire(b.S, s); Q.push([p0[0] + q[0] * kl, p0[1] + q[1] * k, Math.max(1.2, q[2] * kr * Math.pow(borne((Lb * v - s) / (Lb * .45) + .14, 0, 1), .8)), s]); } BR[n] = Q;
      });
      function touffes(L) { return L.map(function (z) { var u = GONFLE((t - z.j) / 7.4), q = null; if (u > .02) { if (z.b < 0) q = pose(lire(A.S, z.f * A.L)); else if (BR[z.b]) q = BR[z.b][Math.round(z.f * 17)]; } return q ? [q[0] + z.dx * kl * mix(.4, 1, u), q[1] + z.dy * k * mix(.4, 1, u), z.a * u * mix(.7, 1, k), z.r, z.t + .05 * (1 - ss(t, z.j, z.j + 5)), z.g, 1] : [0, 0, 0, 1, 0, 0, 0]; }); }
      g.feuillage(touffes(A.der), { contour: 2.4, rampe: A.rampe });
      g.groupe(function () {
        A.r2.forEach(function (b, n) { v = 1 - Math.pow(1 - borne((t - b.j) / b.d, 0, 1), 1.6); if (v <= .01) return; var Lb = b.S[23][3], Q = [], q; for (i = 0; i < 16; i++) { s = Lb * v * i / 15; q = lire(b.S, s); Q.push([A.x + q[0] * mix(.6, 1, kr), ys + q[1], Math.max(1.2, q[2] * kr * Math.pow(borne((Lb * v - s) / (Lb * .5) + .06, 0, 1), .7)), s]); } g.ruban(Q, { mat: 0, rampe: 'bois', graine: 20 + n, contour: mix(2, 2.6, kr), noue: 1, coupe: 1, x: -.3 }); });
        g.ruban(P, { mat: 0, rampe: 'bois', graine: 3 + A.n, contour: mix(2.1, 2.8, kr), noue: 1, x: mix(-.5, -.05, kr) });
        BR.forEach(function (Q, n) { if (Q) g.ruban(Q, { mat: 0, rampe: 'bois', graine: 10 + n, contour: mix(1.8, 2.6, kr), noue: 1, coupe: 1, x: -.1 }); });
      });
      // l'écorce tendre de la jeunesse
      var ve = 1 - ss(t, A.j + 5, A.j + 9), pa = 1 - ss(t, A.j + 6, A.j + 11); if (pa > 0) g.ruban(P.slice(0, nb), { mat: 0, rampe: 'racine', graine: 3, contour: 0, al: pa, coupe: 1, ton: .2, x: -.5 }); if (ve > 0 && m >= 1) g.ruban(P.slice(nb - 2), { mat: 0, rampe: 'tige', graine: 3, contour: 0, al: ve, coupe: 1, ton: .1, x: -.5 });
      // feuilles de la jeune pousse, puis le long des rameaux ; les fleurs ou le feuillage les remplacent
      var fa = 1 - ss(t, A.fane[0], A.fane[1]), H = A.L * k; if (m >= 1 && fa > 0) {
        [[34, 27, 9.4, .1], [66, 31, 10.4, 1.7], [98, 30, 10, 3.2], [132, 29, 9.6, 4.8], [168, 27, 9, 6.4], [206, 25, 8.6, 8]].forEach(function (z, n) { if (z[0] > A.L * .9) return; var u = eclot(t, A.j + z[3], A.j + z[3] + 1.7) * fa, c; if (u < .02) return; c = pose(lire(A.S, A.L * Math.min(1, z[0] / H))); [-1, 1].forEach(function (d) { feuille(g, c[0] + d * 1.5, c[1], z[1] * u, z[2] * u, d * mix(.35, [1.2, 1.1, 1.02, .95, .9, .85][n], ss(t, A.j + z[3], A.j + z[3] + 2)), n * 3 + d + 7, .03 * (n % 3), 3, A.feuille); }); });
        [.74, .82, .90, .96, 1].forEach(function (f, n) { var u = eclot(t, A.j + 7.4 + n * .7, A.j + 9.4 + n * .7) * fa; if (u < .02) return; var c = pose(lire(A.S, A.L * f)), d = n % 2 ? 1 : -1; feuille(g, c[0], c[1] + (n === 4 ? 3 : 0), 26 * u, 8.8 * u, n === 4 ? .05 : d * .98, n + 40, .04 * (n % 3), 3, A.feuille); });
        BR.forEach(function (Q, n) { if (!Q) return; var b = A.B[n]; [.34, .52, .70, .86, 1].forEach(function (f, q) { var u = eclot(t, b.j + .8 + f * 2.4, b.j + 2.6 + f * 2.4) * fa; if (u < .02) return; var c = Q[Math.round(f * 17)], a = Math.atan2(Q[17][0] - Q[12][0], Q[12][1] - Q[17][1]), d = q % 2 ? 1 : -1; feuille(g, c[0], c[1], 25 * u, 8.6 * u, a + (f < 1 ? d * .95 : 0), n * 9 + q, .04 * (q % 3), 3, A.feuille); }); });
      }
      g.feuillage(touffes(A.dev), { contour: 2.6, rampe: A.rampe });
    }
    if (gr > 0) { var e = mix(.35, 1, gr) * (1 + .1 * ss(t, A.j - 1.5, A.j)); rond(g, A.x, ys + dg, A.graine[0] * e, A.graine[1] * e, -.3, { mat: 6, rampe: 'graine', contour: 2.5, graine: 4 + A.n, x: 2.6, al: ss(gr, 0, .35), ton: .02 }, 24); }
    return BR;
  }

  // ───────────── une fleur, de la graine à la corolle ─────────────
  function corolle(g, x, y, r, q, sorte, rampe, gr, pe) {
    var k, z; if (q <= .02) return;
    if (sorte === 'marguerite') { for (k = 0; k < 11; k++) { z = (k - 5) / 5.5; petale(g, x, y, z * mix(22, 180, q) + pe, r * mix(.55, 1, q), r * .19, 0, .10, gr + k, { rampe: rampe, contour: 1.4, fonce: .10, ombre: 0, souple: .6 }); } rond(g, x, y, r * .34 * q, r * .30 * q, 0, { mat: 6, rampe: 'or', contour: 1.6, ton: .04, graine: gr }, 12); }
    else if (sorte === 'tulipe') [[-15, 1.42, .40, -.06], [15, 1.42, .40, -.06], [-24, 1.36, .46, .02], [24, 1.36, .46, .04], [0, 1.28, .52, .10]].forEach(function (p, i) { petale(g, x + p[0] * .10 * q, y + 2, p[0] * mix(.35, 1.2, q) + pe, r * p[1] * mix(.6, 1, q), r * p[2] * mix(.55, 1, q), -p[0] / 70, p[3], gr + i, { rampe: rampe, contour: 1.7, fonce: .16, ombre: 0, souple: .6 }); });
    else if (sorte === 'coquelicot') { [[-62, 1.1], [62, 1.1], [-18, 1.18], [22, 1.14], [0, .9]].forEach(function (p, i) { petale(g, x, y + 2, p[0] * mix(.3, 1.15, q) + pe, r * p[1] * mix(.6, 1, q), r * .62 * mix(.4, 1, q), 0, .06 * (i % 2), gr + i, { rampe: rampe, contour: 1.6, fonce: .12, ombre: 0, souple: .8 }); }); rond(g, x, y - r * .18, r * .24 * q, r * .2 * q, 0, { mat: 4, contour: 0, al: .85 }, 10); }
    else if (sorte === 'iris') { [[-14, 1.2, .40, .1], [16, 1.2, .40, .06], [0, 1.28, .42, .12]].forEach(function (p, i) { petale(g, x, y, p[0] * mix(.4, 1.3, q) + pe, r * p[1] * mix(.7, 1, q), r * p[2] * mix(.5, 1, q), -p[0] / 40, p[3], gr + i, { rampe: rampe, contour: 1.6, fonce: .14, ombre: 0, souple: .8 }); }); [[-112, 1.25], [112, 1.25], [176, .95]].forEach(function (p, i) { petale(g, x, y + 1, p[0] * mix(.25, 1, ss(q, .2, 1)) + pe, r * p[1] * ss(q, .15, 1), r * .44 * ss(q, .15, 1), p[0] / 200, -.02, gr + 5 + i, { rampe: rampe, contour: 1.6, fonce: .10, ombre: 0, souple: .8 }); }); rond(g, x, y + 2, r * .2 * q, r * .26 * q, 0, { mat: 3, rampe: 'or', contour: 1.2, ton: .1 }, 8); }
  }
  function tigeFleur(g, t, x, y0, ys, h, j, d, gr) {   // sous la terre puis à l'air ; rend le sommet
    var m = ss(t, j - .7, j), v = suite([0, .3, .75, 1], [0, .36, .92, 1])(borne((t - j) / d, 0, 1)), q = o.hasard(gr + 3), dx = q(-7, 7), P = [], i, n = 14, Y = m < 1 ? mix(y0, ys, m) : ys - h * v, L = y0 - Y; if (L < 1) return null;
    for (i = 0; i < n; i++) { var s = i / (n - 1), y = mix(y0, Y, s), e = borne((ys - y) / h, 0, 1); P.push([x + dx * e * e + 2 * Math.sin(e * 4 + gr), y, mix(2.3, 1.5, s), L * s]); }
    var B = P.filter(function (p) { return p[1] >= ys - 3; }); g.ruban(P, { mat: 3, rampe: 'tige', contour: 1.7, ton: .02, graine: gr, souple: m < 1 ? 0 : 1.3 }); if (B.length > 1) g.ruban(B, { mat: 3, rampe: 'racine', contour: 0, ton: .14, graine: gr }); return { P: P, v: v, x: P[n - 1][0], y: Y, dx: dx };
  }
  function pousse(g, z, t, i) {
    var x = z[0], ys = sol(x), y0 = ys + z[1] * .72, j = z[4], d = z[5], gr = 200 + i * 13, se = 1 - ss(t, j + 1, j + 2.8), u = ss(t, j - 1, j + 2.4), r = z[6];
    if (u > 0) [[.35, 30], [-.9, 19], [.95, 15], [-.3, 22]].forEach(function (q, k) { if ((i + k) % 4 === 3) return; var l = q[1] * u * (.7 + .5 * ((i * 7 + k * 5) % 10) / 10), e = q[0] * (i % 2 ? 1 : -1) + ((i * 3 + k) % 5 - 2) * .10; g.ruban(courbe([[x, y0 + 2, 1.5], [x + e * l * .35, y0 + l * .55, 1], [x + e * l, y0 + l, .3]], 8), { mat: 0, rampe: 'racine', graine: k, contour: 1.3, ton: .14, x: -.5 }); });
    var T = t > j - .7 ? tigeFleur(g, t, x, y0, ys, z[2], j, d, gr) : null; if (se > 0) rond(g, x, y0, 7.2 * mix(.4, 1, se), 5.2 * mix(.4, 1, se), (i * 37 % 10 - 5) * .12, { mat: 6, rampe: 'graine', contour: 1.9, graine: i, x: 0, al: ss(se, 0, .3), ton: .04 }, 14);
    if (!T || t < j) return;
    if (z[3] === 'lavande') {
      [[-.5, .5], [.5, .42], [-.22, .6]].forEach(function (f, k) { f_.lame(g, x, ys + 1, f[0], z[2] * f[1] * T.v, 3.2, gr + k, .1, 2, 'lame'); });
      for (var k = 0; k < 15; k++) { var s = k / 14, w = eclot(t, j + d * (.42 + .40 * s), j + d * (.62 + .40 * s)); if (w < .05) continue; var p = T.P[Math.round(mix(13, 7.4, s))], e = mix(13, 7.4, s) - Math.round(mix(13, 7.4, s)); rond(g, p[0] + (k % 2 ? 1 : -1) * r * .20 * w, p[1] - e * 4, r * .23 * w, r * .19 * w, (k % 2 ? -.6 : .6), { mat: 3, rampe: 'iris', contour: 1.3, ton: .05 + .16 * (k % 3 - 1), graine: k, souple: 1 }, 8); } return;
    }
    [[-1, .12, .62], [1, .24, .52]].forEach(function (f, k) { var w = eclot(t, j + .2 + k * .5, j + 1.8 + k * .5), p = T.P[Math.min(13, 4 + k * 2)]; if (w > .03) { if (z[3] === 'tulipe') f_.lame(g, x + f[0] * 2, ys + 2, f[0] * .34, z[2] * .86 * w, 5.4 * w, gr + k, .06, 2, 'vert'); else feuille(g, p[0], Math.min(ys, ys - z[2] * T.v * f[1]), 19 * w, 6.2 * w, f[0] * 1.02, gr + k, .02, 2); } });
    var q = ss(t, j + d * .58, j + d), b = ss(t, j + d * .30, j + d * .6) * (1 - ss(q, .1, .5)); if (b > .03) petale(g, T.x, T.y + 3, T.dx, r * .95 * b, r * .36 * b, 0, .05, gr, { rampe: 'sepale', contour: 1.6, fonce: .14, ombre: 0, souple: 1 });
    corolle(g, T.x, T.y, r * mix(.6, 1, q), q, z[3], z[7], gr, T.dx);
  }

  // ───────────── la fougère se déroule ─────────────
  function crosse(g, x, y, a0, L, u, gr) {
    if (u <= 0) return; var Lg = L * (.22 + .78 * ss(u, 0, .92)), n = 36, P = [], F = [], a = a0 * .30, sg = a0 < 0 ? -1 : 1, px = x, py = y, w = u * 1.16, ds = Lg / (n - 1), i;
    for (i = 0; i < n; i++) { var s = i / (n - 1), ro = ss(s, w - .05, w + .08); P.push([px, py, 2.3 * (1 - .72 * s) + .3, s * Lg]); F.push([px, py, a, s]); a += mix(a0 * 1.25 / (n - 1), sg * (.26 + .34 * borne((s - w) / .5, 0, 1)), ro); px += Math.sin(a) * ds; py -= Math.cos(a) * ds; }
    g.ruban(P, { mat: 3, rampe: 'tige', contour: 1.6, ton: -.02, graine: gr, souple: 1.4 });
    F.forEach(function (f, i) { if (i < 6 || i > n - 2 || i % 2) return; var ou = ss(w - f[3], .03, .26); if (ou < .05) return; var l = L * .25 * Math.pow(Math.sin(PI * Math.pow(f[3], .72)), .85) * ou; [-1, 1].forEach(function (d) { var b = f[2] + d * mix(.5, 1.12, ou), X = f[0] + Math.sin(b) * l, Y = f[1] - Math.cos(b) * l + l * .10; g.ruban([[f[0], f[1], .5, 0], [mix(f[0], X, .35), mix(f[1], Y, .35), l * .105, l * .35], [mix(f[0], X, .7), mix(f[1], Y, .7), l * .08, l * .7], [X, Y, .1, l]], { mat: 3, rampe: i % 4 ? 'lame' : 'jeune', contour: 1.1, ton: .08 + .07 * (d > 0), graine: gr + i, souple: 2 }); }); });
  }
  function papillon(g, x, y, s, an, rampe, gr) {
    [[-42, 1, .40], [42, 1, .40], [-118, .70, .34], [118, .70, .34]].forEach(function (z, i) { petale(g, x, y, an + z[0], s * z[1], s * z[2], z[0] / 160, .06 - .05 * (i > 1), gr + i, { rampe: rampe, contour: 1.6, fonce: .22, ombre: 0, souple: 4.5 }); });
    var c = Math.cos(an * DEG), n = Math.sin(an * DEG); function R(a, b) { return [x + a * c - b * n, y + a * n + b * c]; } trait(g, [R(0, s * .34), R(0, 0), R(0, -s * .30)], 3.2); trait(g, [R(0, -s * .28), R(-s * .10, -s * .52), R(-s * .24, -s * .66)], 1.1); trait(g, [R(0, -s * .28), R(s * .10, -s * .52), R(s * .24, -s * .66)], 1.1);
  }

  // ───────────── le bassin ─────────────
  function bassin(g, t) {
    var P, p, u, v;
    // deux alevins deviennent des carpes
    [[13, 27, 96, 50], [18, 29.5, 76, 22]].forEach(function (z, n) { if (t > z[0]) { var L = z[2] * mix(.16, 1, ss(t, z[0], z[1])), al = .95 * ss(t, z[0], z[0] + 1.2); g.vivant('carpe' + n, function (g, T) { f_.carpeVive(g, NAGE[n].lit, f_.allure(T, 6 + .15 * L, n * 3), L, z[3], al, T); }); } });
    IRIS.forEach(function (z, i) {
      var x = z[0], j = z[2], yb = fond(x) - 3, he = suite([0, .35, 1], [0, .45, 1])(borne((t - j + 1.4) / (z[3] + 1), 0, 1)), top = mix(yb, 1004 - z[1], he); if (he <= .01) return; var S = courbe([[x + 10, yb, 2.8], [x + 4, 1040, 2.6], [x, 1000, 2.5], [x - 6 + i * 6, 1004 - z[1], 1.9]], 40); P = f_.monte(S, he); f_.tigeEau(g, P, t, 120 + i, 1, 1010);
      [[-.30, .92], [.26, 1.02], [-.10, 1.12]].forEach(function (f, k) { v = ss(t, j - .6 + k * .3, j + 3 + k * .3); if (v > .03) f_.lame(g, x + (k - 1) * 4, 1008, f[0], z[1] * f[1] * v, 5.6, 130 + i * 5 + k, .04, 2.2, 'vert'); });
      p = P[P.length - 1]; var q = ss(t, j + z[3] * .62, j + z[3] + .8), b = ss(t, j + 1.4, j + 2.6) * (1 - ss(q, .1, .5)); if (b > .03) petale(g, p[0], p[1] + 3, 3, z[4] * 1.2 * b, z[4] * .34 * b, 0, .02, 140 + i, { rampe: q > 0 ? 'iris' : 'sepale', contour: 1.6, fonce: .14, ombre: 0 }); corolle(g, p[0], p[1], z[4] * mix(.6, 1, q), q, 'iris', 'iris', 150 + i * 9, 0);
    });
    PADS.forEach(function (z, i) {
      v = .6 * ss(t, z[5] - 2.6, z[5]) + .4 * borne((t - z[5] + 2.6) / 2.6, 0, 1); if (v <= .01) return; P = f_.monte(courbe([[z[6], fond(z[6]) - 3, 3], [mix(z[6], z[0], .5) + 4, 1070, 2.8], [z[0] + 3, z[1] + 4, 2.5]], 30), v); f_.tigeEau(g, P, t, 160 + i, 1, 1008); var q = 1 - ss(t, z[5] - .2, z[5] + .7); p = P[P.length - 1]; if (q > .02) f_.boutonVert(g, p[0], p[1] + 2, 24 * q * Math.min(1, v * 2), 4, 170 + i);
    });
    var L = [[806, 808, 898, .31, 11, suite([11, 14, 17, 20.5], [1.2, 3.2, 4.9, 7]), 0], [878, 908, 946, .19, 19, suite([19, 21, 23, 25.5], [1.2, 3.2, 4.9, 7]), 7], [764, 726, 954, .165, 22, suite([22, 24, 26, 28.5], [1.2, 3.2, 4.9, 7]), 11]].map(function (z, i) {
      he = suite([0, 3, 6, 9], [0, .62, .93, 1])(t - z[4] + .9); var he; if (t < z[4] - .9) return null; P = f_.monte(courbe([[z[0], fond(z[0]) - 3, 4.4 * Math.sqrt(z[3] * 2.4)], [z[0] - 5, 1070, 3.4], [z[1] + 4, 1000, 3.3], [z[1], z[2], 3.2]], 44), Math.max(.02, he)); f_.tigeEau(g, P, t, 180 + i, 1, 1008); return [z, P[P.length - 1]];
    });
    PADS.forEach(function (z, i) { u = eclot(t, z[5] - .1, z[5] + 2); if (u > .02) f_.nenuphar(g, z[0], z[1], z[2] * u, z[3] * Math.min(1, .25 + u), z[4], 150 + i, 0, .17); });
    L.forEach(function (z) { if (z) f_.lotus(g, z[0][5](t), z[1][0], z[1][1] + 1, z[0][3], z[0][6]); });
    f_.onde(g, 808, 1006, 26, ss(t, 14, 15)); f_.onde(g, 908, 1007, 18, ss(t, 21, 22));
    for (var k = 0; k < 7; k++) { var ph = (t * .42 + k * .381) % 1, r = (1.8 + (k * 7 % 4) * .6) * ss(t, 5 + k, 6 + k) * ss(ph, 0, .1) * (1 - ss(ph, .88, 1)); if (r > .6) rond(g, 716 + k * 29 + 4 * Math.sin(k * 5 + ph * 5), mix(1120, 1022, ph), r + .5, r + .5, 0, { mat: 3, rampe: 'eau', contour: 1.2, ton: .34, al: .8, souple: 2, graine: k }, 8); }
  }

  var NAGE = [f_.circuit(809, 1054, -.06, 110, 190, 1, .42, 0, 50), f_.circuit(806, 1101, PI + .06, 66, 150, -1, .40, 0, 30)];
  var VOLS = [[[348, 868], [292, 820], [536, 900], [470, 780]], [[506, 924], [600, 896], [430, 770], [344, 900]], [[132, 892], [60, 860], [290, 900], [200, 780]]];
  function dessine(t, g) {
    var u, i, BC, BE;
    // les oiseaux au loin, puis une grue
    if (t > 12) g.vivant('oiseaux', function (g, T) { var L = [[470, 250, 13, 12], [512, 222, 10, 13.2], [434, 218, 9, 14.4]].map(function (z) { var w = borne((t - z[3]) / 16, 0, 1); return [z[0] - 70 * (1 - w), z[1] + 50 * (1 - w), z[2], ss(t, z[3], z[3] + 1.4)]; }); f_.troupe(g, T, L, 24); });
    if (t > 26.6) g.vivant('grue', function (g, T) { f_.passage(g, T, 5, 80, 17, [176, 120], 1.2, 1); });
    u = ss(t, 22, 29.6); if (u > 0) rond(g, 420, 860, 330, 330, 0, { mat: 7, rampe: 'soleil', contour: 0, al: .42 * u, ton: .7, x: 250 }, 34);   // une lumière douce se pose sur la pierre
    // le bambou, à droite du bassin
    u = ss(t, 1.2, 14); if (u >= 0) { var R = [], l = mix(9, 36, u); for (i = 0; i < 16; i++) { var x = mix(1044 - l, 1044 + l, i / 15), d = Math.min(x - 1044 + l, 1044 + l - x); R.push([x, 1070 + 3 * Math.sin(x / 14), 7.4 * Math.pow(borne(d / 18, 0, 1), .55), x - 1044 + l]); } g.ruban(R, { mat: 5, rampe: 'racine', graine: 3, contour: 2.2, ton: .04, x: 22, a0: 2200 - l }); }
    CANNES.forEach(function (c, k) { f_.canne(g, c, t, 20 + k); });
    FLEURS.forEach(function (z, i) { if (i % 2) pousse(g, z, t, i); });
    BE = arbre(g, ERABLE, t); BC = arbre(g, CERISIER, t);
    // la fougère, puis les champignons
    [[150, 6, 104], [1006, 17, 60]].forEach(function (z, n) { [-1, 1, -.50, .52, .05].forEach(function (q, k) { u = borne((t - z[1] - k * .7) / 6, 0, 1); crosse(g, z[0] + q * 5, sol(z[0]) + 2, q * 1.15, z[2] * (1 + .10 * Math.abs(q)), u, 300 + n * 40 + k); }); });
    [[240, 16, 9], [258, 11, 9.8], [228, 10, 10.6], [556, 12, 18], [544, 9, 18.8]].forEach(function (z, n) { u = eclot(t, z[2], z[2] + 1.8); if (u > .02) f_.champignon(g, z[0], sol(z[0]) + 2, z[1] * u, n); });
    bassin(g, t);
    FLEURS.forEach(function (z, i) { if (!(i % 2)) pousse(g, z, t, i); });
    HERBES.forEach(function (z, i) { u = eclot(t, z[3], z[3] + 3); if (u > .02) brins(g, z[0], sol(z[0]) + 3, z[1] * u, z[2], 400 + i, 3.4); });
    // lampions aux branches
    [[BC[1], .62, 24.6, 15, 22], [BE[0], .70, 25.6, 13, 18]].forEach(function (z, n) { if (!z[0]) return; var p = z[0][Math.round(z[1] * 17)], v = eclot(t, z[2], z[2] + 1.4); u = ss(t, z[2] - .6, z[2] + .4); if (u > 0) f_.lampion(g, p[0], p[1] + 6, z[3] * v, z[4] * u, ss(t, z[2] + 1, z[2] + 2), 90 + n); });
    // libellule, papillons, oiseaux
    u = ss(t, 18.5, 20.5); if (u > 0 && u < 1) f_.libellule(g, mix(1120, 704, u), mix(640, 846, u) - 40 * Math.sin(PI * u), 25, mix(-2.6, -.5, ss(u, .3, 1)), 1); else if (u === 1) g.vivant('libellule', function (g, T) { f_.libelluleVive(g, T, [[704, 846], [760, 900], [900, 852], [806, 770], [660, 866]], 25, -.5, 2.2, 4.4); });
    [[21.5, -60, 700, 348, 868, 17, 24, 'ocre'], [23.5, 700, 560, 506, 924, 14, -28, 'iris'], [26, -60, 820, 132, 892, 13, 18, 'cerisier']].forEach(function (z, n) { u = ss(t, z[0], z[0] + 2); if (u === 1) g.vivant('papillon' + n, function (g, T) { f_.papillonVif(g, T, VOLS[n], z[5], z[6], z[7], 500 + n * 7, 3.4, 4 + n * 1.3, n * 2); }); else if (u > 0) papillon(g, mix(z[1], z[3], u) + 26 * Math.sin(u * 7) * (1 - u), mix(z[2], z[4], u) + 24 * Math.sin(u * 9) * (1 - u), z[5], z[6] + 40 * (1 - u) * Math.sin(u * 8), z[7], 500 + n * 7); });
    f_.moine(g, t, { x: 335, y: 805, l: 166, h: 202, de: 29.05, a: 29.9 });
    if (t > 19.6) g.vivant('tortue', function (g, T) { var q = f_.vaEtVient(T, -50, 566, 15, 4); f_.tortue(g, q.x, sol(q.x) - 1, 31, q.c, q.d, T, 'marche', 1, 0); });
    // les pétales du cerisier s'envolent
    for (i = 0; i < 20; i++) { var ph = (t * .30 + i * .381) % 1, al = ss(t, 25 + i * .16, 26.4 + i * .16) * ss(ph, 0, .12) * (1 - ss(ph, .88, 1)); if (al < .03) continue; var px = 92 + (i * 83 % 300) + 120 * ph + 16 * Math.sin(ph * 9 + i), py = mix(690 + (i * 47 % 120), 1000, ph); rond(g, px, py, 5.6, 3.1, ph * 9 + i, { mat: 3, rampe: 'cerisier', contour: 1.2, ton: .14, al: al, graine: i, souple: 5 }, 8); }
    for (i = 0; i < 22; i++) { u = ss(t, 26 + i * .14, 27 + i * .14); if (u > 0) { var qx = 40 + (i * 97 % 350) + (i * 13 % 17); rond(g, qx, sol(qx) - 2 - (i * 7 % 11) * 5.2, 4.8, 2.4, (i % 5 - 2) * .2, { mat: 3, rampe: 'cerisier', contour: 1.1, ton: .12, al: u, graine: i }, 7); } }
  }
  V.scene('jardin', { n: 30, sol: 1004, touffes: true, prepare: prepare, dessine: dessine });
})();

/* Le lecteur : pose une plante vivante dans une boîte et la fait pousser de jour en jour. Voir croissance.js.
   MDO_VIVANT.possible()            vrai si la carte graphique sait dessiner (WebGL 2)
   MDO_VIVANT.cree(boite, nom, o)   o : {fond : adresse du décor ; jour : jour montré ; pret(plante) ; suit(t) à chaque image} ; rend null sans WebGL 2
     .va(jour, o)      pousse du jour montré jusqu'à ce jour (o.ms, o.fin) ; hors de l'écran, la pousse attend qu'on la regarde
     .rejoue(jour, o)  repart de la graine jusqu'à ce jour
     .fige(t)          montre un instant sans bouger
     .image(t, l, fin) fin(canvas de largeur l) : fond et dessin réunis, pour une carte ou une image
     .detruit()        rend la mémoire de la carte graphique
   Au repos un vent léger remue les feuilles, les carpes nagent, les oiseaux passent, le méditant respire (voir vie.js). Tout s'apaise après trois minutes
   sans toucher l'écran, pour ménager la batterie, et repart au premier geste. Moins d'animations demandé : tout est fixe. */
(function () {
  'use strict';
  var V = window.MDO_VIVANT; if (!V || V.cree) return;
  var ss = V.o.ss, borne = V.o.borne, mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null, PLEIN = 'position:absolute;left:0;top:0;width:100%;height:100%;display:block;pointer-events:none;';
  V.possible = function () { return !!window.WebGL2RenderingContext; };
  V.cree = function (boite, nom, o) {
    o = o || {}; var sc = V.scenes[nom]; if (!sc || !V.possible()) return null;
    var t = o.jour || 0, id = 0, avant = 0, anim = null, attend = null, repos = 0, vu = true, mort = false, q = 1, qb = 1, lent = 17, vus = 0, qr = 1, lr = 33, nr = 0, immobile = false, pret = false, fond = new Image(), toile = document.createElement('canvas'), P, ro, io;
    function calme() { return o.calme || !!(mq && mq.matches); }
    if (getComputedStyle(boite).position === 'static') boite.style.position = 'relative';
    fond.alt = ''; fond.decoding = 'async'; fond.style.cssText = PLEIN; toile.style.cssText = PLEIN + 'opacity:0;transition:opacity .45s;'; toile.setAttribute('aria-hidden', 'true'); boite.appendChild(fond); boite.appendChild(toile);
    function taille() { var w = boite.clientWidth || 360, l = Math.max(240, Math.round(Math.min(1080, w * Math.min(window.devicePixelRatio || 1, 2.5)) * q)); if (Math.abs(toile.width - l) > 2) { toile.width = l; toile.height = Math.round(l * 1.25); return true; } return false; }
    function peins(ms, force) { if (!P || mort) return; P.peins(t, ms / 1000 % 3600, force); if (o.suit) o.suit(t); }
    function souffle(ms) { return calme() ? 0 : anim ? .95 * (immobile ? 1 - ss(anim.u || 0, .7, 1) : 1) : immobile ? 0 : .95 * (1 - ss(ms - repos, 180000, 184000)); }   // appareil vraiment trop lent au repos (voir veille) : l'image reste fine et fixe
    function mesure(d) {   // moins de 24 images par seconde : la pousse se dessine moins fin, puis la finesse revient à l'arrivée. 30 par seconde (iPhone en économie d'énergie) est normal
      if (d < 4 || d > 250) return; lent = lent * .85 + d * .15; if (++vus > 12 && lent > 42 && qb > .46) { q = qb = Math.max(.45, qb * .74); vus = 0; lent = 30; taille(); }
    }
    function veille(d) {   // au repos, une image coûte bien moins qu'en pousse : même un appareil lent garde ses animaux en vie, un peu moins finement s'il le faut
      if (d < 4 || d > 250) return; lr = lr * .85 + d * .15; if (++nr < 16 || lr < 58) return; nr = 0; lr = 33; if (qr > .6) qr *= .74; else { immobile = true; qr = 1; } q = qr; taille();
    }
    function tour(ms) {
      id = 0; if (mort || !vu || !pret) return; var d = ms - avant; if (!anim && d < 30) { relance(); return; } if (anim && anim.d !== null && avant && d > 400) anim.d += d - 16; avant = ms;   // page cachée un moment : la pousse reprend où elle en était
      if (anim) {
        if (anim.d === null) { anim.d = ms; if (q !== qb) { q = qb; taille(); } } var u = anim.u = borne((ms - anim.d) / anim.ms, 0, 1), f; t = anim.a + (anim.b - anim.a) * (.5 - .5 * Math.cos(Math.PI * u)); mesure(d);
        if (u >= 1) { t = anim.b; f = anim.fin; anim = null; repos = ms; nr = 0; lr = 33; if (q !== qr) { q = qr; taille(); } if (f) f(); }
      } else veille(d);
      var s = souffle(ms); peins(ms, s); if (anim || s > .002) relance();
    }
    function relance() { if (!id && !mort) id = window.requestAnimationFrame(tour); }
    function pars(b, ms, fin) { if (calme()) { t = b; anim = null; if (pret) peins(0, 0); if (fin) fin(); return; } if (!vu || !pret) { attend = [b, ms, fin]; return; } attend = null; anim = { a: t, b: b, ms: ms, d: null, fin: fin }; avant = 0; relance(); }
    function reveille() { if (attend) pars(attend[0], attend[1], attend[2]); repos = window.performance.now(); relance(); }
    function touche() { if (pret && vu && !mort && !anim) { var m = window.performance.now(); if (m - repos > 4000) { repos = m; relance(); } } }   // un geste n'importe où : la vie repart
    ['pointerdown', 'scroll'].forEach(function (e) { window.addEventListener(e, touche, { passive: true }); });
    var moi = {
      nom: nom, n: sc.n, toile: toile,
      jour: function () { return anim ? anim.b : attend ? attend[0] : t; },
      va: function (j, p) { p = p || {}; j = borne(j, 0, sc.n); var e = Math.abs(j - t); pars(j, p.ms || (j < t ? Math.min(2600, 700 + 160 * e) : borne(2200 + 420 * e, 2600, 9000)), p.fin); },
      rejoue: function (j, p) { p = p || {}; j = j === undefined ? sc.n : borne(j, 0, sc.n); t = 0; pars(j, p.ms || borne(2600 + 400 * j, 2800, 13500), p.fin); },
      fige: function (j) { anim = attend = null; if (q !== qr) { q = qr; taille(); } t = borne(j, 0, sc.n); repos = window.performance.now(); avant = 0; if (pret) relance(); },
      image: function (j, l, fin) {
        if (!pret) { fin(null); return; } l = l || 1080; var c = document.createElement('canvas'), x = c.getContext('2d'), w = toile.width, h = toile.height, m = t; c.width = l; c.height = Math.round(l * 1.25); x.drawImage(fond, 0, 0, c.width, c.height);
        toile.width = c.width; toile.height = c.height; P.image(j); x.drawImage(toile, 0, 0); toile.width = w; toile.height = h; t = m; peins(window.performance.now(), 0); relance(); fin(c);
      },
      detruit: function () { mort = true; if (id) window.cancelAnimationFrame(id); ['pointerdown', 'scroll'].forEach(function (e) { window.removeEventListener(e, touche); }); if (ro) ro.disconnect(); if (io) io.disconnect(); if (P && P.gl) { var x = P.gl.getExtension('WEBGL_lose_context'); P.perdu = true; if (x) x.loseContext(); } [fond, toile].forEach(function (e) { if (e && e.parentNode) e.parentNode.removeChild(e); }); }
    };
    var decor = false, calcul = false;   // la plante se prépare pendant que le décor arrive ; elle naît quand les deux sont là
    V.prepare(nom, function () { calcul = true; if (decor) naissance(); });
    fond.onload = function () { decor = true; if (calcul) naissance(); };
    function naissance() {
      window.setTimeout(function () {
        if (mort || P) return; taille(); P = new V.Plante(nom, toile, function (ok) {
          if (mort) return; if (!ok) { rate(); return; } pret = true; repos = window.performance.now(); peins(0, 0); toile.style.opacity = 1; reveille(); if (o.pret) o.pret(moi);
        });
        if (!P.gl) rate();
      }, 0);
    }
    function rate() { P = null; if (o.rate) o.rate(); }
    fond.onerror = function () { if (o.rate) o.rate(); }; fond.src = o.fond;
    if (window.ResizeObserver) { ro = new window.ResizeObserver(function () { if (pret && taille()) { peins(window.performance.now(), souffle(window.performance.now())); relance(); } }); ro.observe(boite); }
    if (window.IntersectionObserver) { io = new window.IntersectionObserver(function (e) { var v = e[e.length - 1].isIntersecting; if (v && !vu) { vu = true; reveille(); } else if (!v) vu = false; }, { threshold: .25 }); io.observe(boite); }
    return moi;
  };
})();
