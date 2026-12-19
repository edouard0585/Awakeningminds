#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Page « Nos partenaires » (français seulement), demandée par Edouard le 2026-12-19 : « accessible par le footer et peu visible
mais je veux qu'elle ait un beau design ».

  /fr/partenaires.html      un ciel de nuit, le pont rouge, une constellation qui prend des postures de yoga, une carte par partenaire

Données : _tools/partenaires_fr.json (textes, liste des partenaires, logos dans assets/partenaires/). Pour en ajouter un : une
entrée de plus dans « partenaires » ; « dessin » : "france" pour la carte en étoiles, sinon rien. Comme les formations par ville, la
page reste discrète : un lien en pied de page (blog_build.footer_html), rien dans les menus. Appelé par app_pages.build()."""
import json, math, os, random

NOM_PIED = 'Partenaires'
ICI = os.path.dirname(os.path.abspath(__file__))
DECOR = '/assets/partenaires/pont-rouge-pavillon-lotus.webp'


def donnees():
    f = os.path.join(ICI, 'partenaires_fr.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None


def lien_pied(lang):
    """Lien discret du pied de page, en français seulement."""
    d = donnees() if lang == 'fr' else None
    return f'<a href="/fr/{d["slug"]}.html">{NOM_PIED}</a>' if d else ''


# ───────────────────────── la constellation : seize étoiles, quatre postures (repère 400 × 400) ─────────────────────────
# tête, cou, épaule, coude, main (gauche), épaule, coude, main (droite), cœur, bassin, hanche, genou, pied (g.), hanche, genou, pied (d.)
POSES = [
    ('L’arbre', [(200, 113), (200, 143), (172, 151), (159, 103), (196, 57), (228, 151), (241, 103), (204, 57), (200, 182), (200, 224),
                 (185, 228), (189, 299), (194, 366), (216, 228), (276, 262), (207, 285)]),
    ('Le guerrier', [(191, 144), (196, 174), (168, 182), (118, 184), (68, 184), (224, 182), (275, 184), (325, 184), (196, 212), (196, 256),
                     (180, 260), (110, 282), (105, 353), (212, 260), (263, 306), (318, 354)]),
    ('La demi-lune', [(83, 246), (114, 240), (117, 211), (116, 161), (116, 112), (119, 269), (119, 318), (121, 365), (150, 234), (194, 227),
                      (190, 235), (184, 301), (181, 366), (205, 219), (272, 202), (341, 188)]),
    ('Le lotus', [(200, 164), (200, 195), (171, 203), (145, 249), (131, 291), (229, 203), (255, 249), (269, 291), (200, 234), (200, 279),
                  (183, 284), (126, 304), (207, 318), (217, 284), (274, 304), (193, 318)]),
]
TRAITS = [(0, 1), (2, 1), (1, 5), (2, 3), (3, 4), (5, 6), (6, 7), (1, 8), (8, 9), (10, 9), (9, 13), (10, 11), (11, 12), (13, 14), (14, 15)]
BRAS, JAMBES = [(2, 3, 4), (5, 6, 7)], [(10, 11, 12), (13, 14, 15)]
ECLAT = [1.25, .5, .62, .74, 1.05, .62, .74, 1.05, 1.15, .5, .55, .82, 1, .55, .82, 1]


def n(v): return f'{v:.1f}'.rstrip('0').rstrip('.')
def traits(p): return ''.join(f'M{n(p[a][0])} {n(p[a][1])}L{n(p[b][0])} {n(p[b][1])}' for a, b in TRAITS)
def suite(p, gr): return ''.join('M' + 'L'.join(f'{n(p[i][0])} {n(p[i][1])}' for i in g) for g in gr)
def torse(p): return 'M' + 'L'.join(f'{n(p[i][0])} {n(p[i][1])}' for i in (2, 1, 5, 13, 10)) + 'Z'


def yogi():
    p = POSES[0][1]
    corps = ''
    for l, o in ((15, .07), (7, .09), (0, .13)):      # silhouette de lumière : trois épaisseurs, de la plus large à la plus fine
        corps += (f'<g opacity="{o}"><use href="#pa-b" stroke-width="{11 + l}"/><use href="#pa-j" stroke-width="{16 + l}"/>'
                  f'<use href="#pa-t" fill="url(#pa-c)" stroke-width="{18 + l}"/><use href="#pa-h" fill="url(#pa-c)" stroke-width="{l}"/></g>')
    et = ''.join(f'<g class="pa-e" transform="translate({n(x)} {n(y)})"><g transform="scale({ECLAT[i]})"><use href="#pa-{"r" if i == 8 else "s"}" style="animation-delay:-{i * .37:.2f}s"/></g></g>'
                 for i, (x, y) in enumerate(p))
    grad = ''.join(f'<circle cx="{n(200 + 172 * math.sin(a * math.pi / 30))}" cy="{n(212 - 172 * math.cos(a * math.pi / 30))}" r="{1.5 if a % 5 == 0 else .7}"/>' for a in range(60))
    return (f'<svg class="pa-yogi" viewBox="0 0 400 400" aria-hidden="true" focusable="false"><defs>'
            '<linearGradient id="pa-c" gradientUnits="userSpaceOnUse" x1="200" y1="50" x2="200" y2="370"><stop offset="0" stop-color="#ffe9b8"/><stop offset=".5" stop-color="#fca3ff"/><stop offset="1" stop-color="#9d8aff"/></linearGradient>'
            '<radialGradient id="pa-g"><stop offset="0" stop-color="#fff3cf" stop-opacity=".95"/><stop offset=".28" stop-color="#f3d694" stop-opacity=".5"/><stop offset="1" stop-color="#d4af6a" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="pa-k"><stop offset="0" stop-color="#ffe3ff" stop-opacity=".95"/><stop offset=".3" stop-color="#fca3ff" stop-opacity=".55"/><stop offset="1" stop-color="#fca3ff" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="pa-a"><stop offset="0" stop-color="#fca3ff" stop-opacity=".2"/><stop offset=".55" stop-color="#8d7bff" stop-opacity=".1"/><stop offset="1" stop-color="#8d7bff" stop-opacity="0"/></radialGradient>'
            '<g id="pa-s"><circle r="13" fill="url(#pa-g)"/><path d="M0-10Q.7-.7 10 0Q.7.7 0 10Q-.7.7-10 0Q-.7-.7 0-10Z" fill="#fff6dc"/><circle r="2.5" fill="#fffdf4"/></g>'
            '<g id="pa-r"><circle r="17" fill="url(#pa-k)"/><path d="M0-11Q.8-.8 11 0Q.8.8 0 11Q-.8.8-11 0Q-.8-.8 0-11Z" fill="#ffd9ff"/><circle r="2.8" fill="#fff"/></g>'
            f'<path id="pa-b" d="{suite(p, BRAS)}"/><path id="pa-j" d="{suite(p, JAMBES)}"/><path id="pa-t" d="{torse(p)}"/><circle id="pa-h" cx="{p[0][0]}" cy="{p[0][1]}" r="17"/></defs>'
            '<circle cx="200" cy="212" r="196" fill="url(#pa-a)"/>'
            f'<g class="pa-anneau" fill="#f0d9a4">{grad}<circle cx="200" cy="212" r="160" fill="none" stroke="#d4af6a" stroke-opacity=".28" stroke-width=".8"/></g>'
            f'<g class="pa-corps" fill="none" stroke="url(#pa-c)" stroke-linecap="round" stroke-linejoin="round">{corps}</g>'
            f'<path class="pa-fils" d="{traits(p)}" pathLength="1"/>{et}</svg>')


JS = """(function(){var s=document.querySelector('.pa-yogi');if(!s||!window.requestAnimationFrame||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
var P=%s,N=%s,T=%s,$=function(q){return s.querySelector(q)},b=$('#pa-b'),j=$('#pa-j'),t=$('#pa-t'),h=$('#pa-h'),f=$('.pa-fils'),E=[].slice.call(s.querySelectorAll('.pa-e')),
L=document.querySelector('.pa-pose'),k=0,vu=true,att=0;
function c(q,g){return g.map(function(a){return'M'+a.map(function(i){return q[i][0].toFixed(1)+' '+q[i][1].toFixed(1)}).join('L')}).join('')}
function pose(q){b.setAttribute('d',c(q,[[2,3,4],[5,6,7]]));j.setAttribute('d',c(q,[[10,11,12],[13,14,15]]));t.setAttribute('d',c(q,[[2,1,5,13,10]])+'Z');
h.setAttribute('cx',q[0][0]);h.setAttribute('cy',q[0][1]);f.setAttribute('d',c(q,T));E.forEach(function(e,i){e.setAttribute('transform','translate('+q[i][0].toFixed(1)+' '+q[i][1].toFixed(1)+')')})}
function va(){att=0;if(!vu||document.hidden){return}var A=P[k],n=(k+1)%%P.length,B=P[n],d=performance.now(),D=2600;L.classList.add('pa-cache');
setTimeout(function(){L.textContent=N[n];L.classList.remove('pa-cache')},1500);
(function pas(x){var u=Math.min(1,Math.max(0,(x-d)/D));pose(A.map(function(a,i){var r=Math.min(1,Math.max(0,u*1.28-(i%%5)*.07)),e=r<.5?4*r*r*r:1-Math.pow(2-2*r,3)/2;
return[a[0]+(B[i][0]-a[0])*e,a[1]+(B[i][1]-a[1])*e]}));if(u<1)requestAnimationFrame(pas);else{k=n;prochain()}})(d)}
function prochain(){if(!att)att=setTimeout(va,4800)}
if('IntersectionObserver'in window)new IntersectionObserver(function(e){vu=e[0].isIntersecting;if(vu)prochain()}).observe(s);
document.addEventListener('visibilitychange',function(){if(!document.hidden)prochain()});prochain()})();"""


def script():
    c = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))
    return '<script>' + JS % (c([p for _, p in POSES]), c([x for x, _ in POSES]), c(TRAITS)) + '</script>'


def etoiles():
    r = random.Random(1912); o = ''
    for i in range(170):
        x, y = r.random() * 1600, r.random() ** 1.25 * 820
        t = r.random(); ray = .6 + t ** 4 * 1.7
        o += f'<circle cx="{n(x)}" cy="{n(y)}" r="{ray:.2f}" opacity="{.28 + t * .6:.2f}"' + (f' class="pa-sc" style="animation-delay:-{r.random() * 6:.1f}s"' if i % 5 == 0 else '') + '/>'
    return f'<svg class="pa-etoiles" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMin slice" fill="#fff4d6" aria-hidden="true" focusable="false">{o}</svg>'


# ───────────────────────── la France en étoiles : contour tracé ici d'après des points du littoral et des frontières ─────────────────────────
COTES = [(51.05, 2.38), (50.97, 1.85), (50.73, 1.6), (50.2, 1.55), (49.93, 1.08), (49.71, .2), (49.46, .12), (49.3, -.25), (49.38, -1.1), (49.67, -1.25), (49.72, -1.93), (49.2, -1.62),
         (48.84, -1.57), (48.63, -1.6), (48.68, -2.1), (48.55, -2.7), (48.87, -3.15), (48.7, -3.95), (48.6, -4.65), (48.37, -4.75), (48.28, -4.35), (48.04, -4.7), (47.81, -4.33), (47.8, -3.75),
         (47.6, -3.1), (47.5, -2.6), (47.27, -2.2), (47.05, -2.02), (46.72, -2.0), (46.48, -1.78), (46.2, -1.2), (45.7, -1.2), (45.45, -1.1), (44.65, -1.22), (43.9, -1.38), (43.4, -1.75),
         (43.05, -1.3), (42.85, -.6), (42.7, .05), (42.8, .68), (42.6, 1.45), (42.45, 1.95), (42.4, 2.6), (42.45, 3.15), (42.95, 3.04), (43.28, 3.45), (43.5, 4.0), (43.4, 4.6),
         (43.35, 5.05), (43.2, 5.4), (43.05, 5.95), (43.17, 6.6), (43.55, 7.0), (43.77, 7.5), (44.12, 7.55), (44.35, 6.95), (44.85, 6.95), (45.12, 6.75), (45.4, 7.1), (45.9, 6.95),
         (46.35, 6.8), (46.3, 6.15), (46.55, 6.15), (46.95, 6.5), (47.35, 7.0), (47.58, 7.55), (48.1, 7.6), (48.6, 7.85), (48.97, 8.2), (49.1, 7.4), (49.2, 6.7), (49.47, 6.3),
         (49.52, 5.75), (49.75, 5.1), (50.1, 4.85), (49.97, 4.3), (50.3, 4.05), (50.5, 3.4), (50.75, 3.05), (50.9, 2.6)]
CORSE = [(43.0, 9.42), (42.65, 9.47), (42.1, 9.56), (41.65, 9.38), (41.38, 9.2), (41.6, 8.85), (41.9, 8.62), (42.3, 8.57), (42.57, 8.75), (42.7, 9.25)]
VILLES = {   # nom : latitude, longitude, éclat, côté du nom (None : étoile sans nom)
    'Lille': (50.63, 3.06, .95, 'd'), 'Paris': (48.86, 2.35, 1.35, 'd'), 'Strasbourg': (48.58, 7.75, .95, 'h'), 'Rennes': (48.11, -1.68, .9, 'h'), 'Nantes': (47.22, -1.55, .95, 'd'),
    'Lyon': (45.76, 4.84, 1.1, 'g'), 'Bordeaux': (44.84, -.58, 1, 'd'), 'Toulouse': (43.6, 1.44, 1, 'h'), 'Marseille': (43.3, 5.37, 1.1, 'h'), 'Nice': (43.7, 7.27, .9, 'h'), 'Ajaccio': (41.92, 8.74, .7, 'g'),
    'Brest': (48.39, -4.49, .6, None), 'Caen': (49.18, -.37, .5, None), 'Rouen': (49.44, 1.1, .55, None), 'Reims': (49.26, 4.03, .6, None), 'Nancy': (48.69, 6.18, .6, None), 'Dijon': (47.32, 5.04, .7, None),
    'Tours': (47.39, .69, .6, None), 'Orléans': (47.9, 1.91, .5, None), 'Limoges': (45.83, 1.26, .55, None), 'Clermont-Ferrand': (45.78, 3.08, .65, None), 'Grenoble': (45.19, 5.72, .75, None),
    'Montpellier': (43.61, 3.88, .75, None), 'Perpignan': (42.7, 2.9, .55, None), 'Bayonne': (43.49, -1.47, .55, None), 'Bastia': (42.7, 9.45, .5, None), 'La Rochelle': (46.16, -1.15, .55, None)}
ROUTES = [('Brest', 'Rennes', 'Nantes', 'Tours', 'Orléans', 'Paris', 'Lille'), ('Caen', 'Rouen', 'Paris', 'Reims', 'Nancy', 'Strasbourg'), ('Paris', 'Dijon', 'Lyon', 'Grenoble', 'Nice', 'Marseille', 'Montpellier', 'Toulouse', 'Bordeaux', 'La Rochelle', 'Nantes'),
          ('Strasbourg', 'Dijon'), ('Lyon', 'Clermont-Ferrand', 'Limoges', 'Bordeaux', 'Bayonne'), ('Montpellier', 'Perpignan'), ('Bastia', 'Ajaccio')]


def xy(la, lo): return 190 + (lo - 1.9) * 46 * .687, 222 + (46.7 - la) * 46


def courbe(pts):
    """contour arrondi (Catmull-Rom) passant par tous les points"""
    q = [xy(*p) for p in pts]; m = len(q); o = f'M{n(q[0][0])} {n(q[0][1])}'
    for i in range(m):
        a, b, c, d = q[i - 1], q[i], q[(i + 1) % m], q[(i + 2) % m]
        o += 'C' + ' '.join(n(v) for v in (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1]))
    return o + 'Z'


def france(E):
    V = {k: xy(v[0], v[1]) for k, v in VILLES.items()}
    fils = ''.join('M' + 'L'.join(f'{n(V[k][0])} {n(V[k][1])}' for k in r) for r in ROUTES)
    pts = noms = ''
    for i, (k, (_, _, e, cote)) in enumerate(VILLES.items()):
        x, y = V[k]
        pts += f'<g transform="translate({n(x)} {n(y)}) scale({n(e * .86)})"><use href="#pa-{"r" if k == "Paris" else "s"}" class="pa-v" style="animation-delay:-{i * .53 % 6:.2f}s"/></g>'
        if cote:
            dx, dy, an = {'d': (11, 4.5, 'start'), 'g': (-11, 4.5, 'end'), 'h': (0, -12, 'middle')}[cote]
            noms += f'<text x="{n(x + dx)}" y="{n(y + dy)}" text-anchor="{an}">{E(k)}</text>'
    return ('<svg class="pa-fr" viewBox="-18 8 468 470" role="img" aria-label="Carte de la France en étoiles, une étoile par ville"><defs><linearGradient id="pa-f" x1="0" y1="0" x2="1" y2="1">'
            '<stop offset="0" stop-color="#8d7bff" stop-opacity=".3"/><stop offset="1" stop-color="#fca3ff" stop-opacity=".13"/></linearGradient></defs>'
            f'<path class="pa-cote" d="{courbe(COTES)}{courbe(CORSE)}"/><path class="pa-route" d="{fils}"/>{pts}<g class="pa-noms">{noms}</g></svg>')


CSS = """
/* page « Nos partenaires » (19-12-2026) */
main.wrap{max-width:none;padding:0;overflow-x:clip}
.pa{--encre:#2a2340;--papier:#f8f0e0}
.pa-ciel{position:relative;isolation:isolate;overflow:hidden;padding:24px 20px 0;text-align:center;
 background:radial-gradient(46% 34% at 50% 60%,rgba(252,163,255,.17),transparent 72%),radial-gradient(70% 52% at 12% 34%,rgba(92,82,196,.34),transparent 72%),radial-gradient(66% 52% at 90% 26%,rgba(54,92,176,.28),transparent 72%),
 linear-gradient(#0a0a14 0,#100e27 26%,#191541 58%,#2a1e50 78%,#1a1436 90%,#0a0a14 100%)}
.pa-etoiles{position:absolute;inset:0;width:100%;height:100%;z-index:-2;-webkit-mask-image:radial-gradient(ellipse 400px 196px at 50% 118px,transparent 64%,#000);mask-image:radial-gradient(ellipse 400px 196px at 50% 118px,transparent 64%,#000)}
.pa-ciel .crumbs{justify-content:center;margin:0 0 22px}
.pa h1{margin:0 auto 10px;font-size:clamp(40px,6.2vw,66px);line-height:1.05;color:#fff7e8;text-wrap:balance}
.pa-lead{margin:0 auto;max-width:560px;font-size:clamp(16.5px,1.5vw,18.5px);line-height:1.6;color:rgba(245,230,200,.84);text-wrap:balance}
.pa-scene{position:relative;width:clamp(700px,88vw,1120px);aspect-ratio:1376/532;left:50%;transform:translateX(-49.64%);margin-top:clamp(84px,7.2vw,96px)}
.pa-scene>img{position:absolute;inset:0;width:100%;height:100%;display:block;filter:drop-shadow(0 0 26px rgba(255,214,140,.07))}
.pa-lanterne{position:absolute;left:12%;top:71.5%;width:15%;aspect-ratio:1;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(circle,rgba(255,196,92,.5),rgba(255,170,70,.14) 42%,transparent 70%);mix-blend-mode:screen;animation:pa-l 5.2s ease-in-out infinite}
.pa-yogi{position:absolute;left:49.64%;bottom:43%;width:clamp(262px,31.5%,352px);height:auto;transform:translateX(-50%);overflow:visible;z-index:-1}
.pa-corps{animation:pa-r 7.4s ease-in-out infinite;transform-origin:200px 230px}
.pa-fils{fill:none;stroke:#e9cf93;stroke-opacity:.82;stroke-width:1.35;stroke-linecap:round;stroke-dasharray:1;animation:pa-t 2.4s ease-out both}
.pa-anneau{transform-origin:200px 212px;animation:pa-o 240s linear infinite;opacity:.6}
.pa-e use,.pa-v{animation:pa-s 4.6s ease-in-out infinite}
.pa-sc{animation:pa-s 5.4s ease-in-out infinite}
.pa-pose{position:absolute;left:calc(49.64% + clamp(88px,11.6%,130px));top:-6%;margin:0;font:italic 500 clamp(17px,1.7vw,21px)/1.2 'Cormorant Garamond',Georgia,serif;color:#f3dba6;white-space:nowrap;transition:opacity .9s}
.pa-cache{opacity:0}
.pa-lu{position:absolute;width:5px;height:5px;border-radius:50%;background:#ffe9a8;box-shadow:0 0 9px 3px rgba(255,220,120,.55);opacity:0;animation:pa-f 9s ease-in-out infinite}
.pa-cartes{position:relative;z-index:2;max-width:1040px;margin:clamp(-34px,-2.4vw,-18px) auto 0;padding:0 20px;display:grid;gap:26px}
.pa-carte{position:relative;display:grid;grid-template-columns:minmax(0,1.12fr) minmax(0,.88fr);border-radius:28px;overflow:hidden;color:var(--encre);
 background:radial-gradient(120% 90% at 0 0,#fffaf0,transparent 60%),linear-gradient(160deg,#fbf4e6,#f1e5cd);box-shadow:0 50px 90px -40px rgba(0,0,0,.95),0 0 70px -18px rgba(252,163,255,.28);transition:transform .5s cubic-bezier(.2,.7,.2,1),box-shadow .5s}
.pa-carte:hover{transform:translateY(-4px);box-shadow:0 60px 100px -40px #000,0 0 90px -14px rgba(252,163,255,.42)}
.pa-carte::before{content:"";position:absolute;inset:10px;border:1px solid rgba(178,136,62,.42);border-radius:20px;pointer-events:none;z-index:2}
.pa-carte.pa-seule{grid-template-columns:1fr}
.pa-texte{padding:46px 44px 44px 48px;text-align:left}
.pa-genre{display:flex;align-items:center;gap:9px;margin:0 0 22px;font:600 11.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#8d6a2a}
.pa-genre::before{content:"";width:13px;height:13px;background:#c793c9;clip-path:polygon(50% 0,60% 40%,100% 50%,60% 60%,50% 100%,40% 60%,0 50%,40% 40%)}
.pa-logo{display:block;width:min(100%,330px);position:relative;z-index:3}
.pa-logo img{display:block;width:100%;height:auto}
.pa h2{margin:26px 0 10px;font:500 clamp(29px,3vw,36px)/1.12 'Cormorant Garamond',Georgia,serif;color:var(--encre);text-wrap:balance}
.pa-texte p:not(.pa-genre){margin:0 0 10px;font:16.5px/1.62 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgba(42,35,64,.84)}
.pa-bouton{display:inline-flex;align-items:center;gap:10px;margin-top:16px;padding:14px 26px;border-radius:99px;background:#2a2340;color:#fff3d9;font:600 15.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;text-decoration:none;box-shadow:0 14px 26px -14px rgba(42,35,64,.9);transition:background .3s}
.pa-bouton::after{content:"";position:absolute;inset:0;z-index:2}
.pa-carte:hover .pa-bouton{background:#43346e}
.pa-bouton svg{width:15px;height:15px;transition:transform .35s}.pa-carte:hover .pa-bouton svg{transform:translate(2px,-2px)}
.pa a:focus-visible{outline:2px solid #b2883e;outline-offset:4px;border-radius:12px}.pa a.pa-bouton:focus-visible{border-radius:99px}
.pa-dessin{display:flex;align-items:center;justify-content:center;padding:26px 24px 24px 18px;background:radial-gradient(80% 64% at 46% 42%,rgba(141,123,255,.34),transparent 74%),linear-gradient(165deg,#17133a,#0d0b20)}
.pa-fr{display:block;width:100%;max-width:430px;height:auto;overflow:visible}
.pa-cote{fill:url(#pa-f);stroke:#d4af6a;stroke-opacity:.62;stroke-width:1.1;stroke-linecap:round;stroke-dasharray:.1 4.2}
.pa-route{fill:none;stroke:#e9cf93;stroke-opacity:.34;stroke-width:.9}
.pa-noms{font:500 13px 'Avenir Next','Segoe UI',system-ui,sans-serif;fill:#fff3d9;paint-order:stroke;stroke:#15112f;stroke-width:3.4px;stroke-linejoin:round}
.pa-suite{max-width:1040px;margin:54px auto 10px;padding:0 20px;text-align:center}
.pa .pa-suite h2{margin:0 0 20px;color:var(--gold);font-size:clamp(27px,3vw,33px)}
.pa-suite ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.pa-suite a{display:flex;flex-direction:column;align-items:center;height:100%;padding:24px 20px 24px;border:1px solid var(--line);border-radius:22px;background:linear-gradient(180deg,rgba(141,123,255,.1),rgba(255,255,255,.015));text-decoration:none;color:inherit;transition:border-color .3s,transform .4s}
.pa-suite a:hover{border-color:rgba(212,175,106,.6);transform:translateY(-3px)}
.pa-suite img{display:block;width:74px;height:74px;margin:0 0 12px}
.pa-suite em{font:600 11px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.pa-suite b{margin:6px 0 6px;font:500 23px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.pa-suite span{font:14.5px/1.5 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);text-wrap:balance}
@keyframes pa-s{50%{opacity:.5}}@keyframes pa-t{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}@keyframes pa-o{to{transform:rotate(360deg)}}@keyframes pa-r{50%{transform:scale(1.022);opacity:.8}}
@keyframes pa-l{0%,100%{opacity:.85}38%{opacity:1}52%{opacity:.7}}@keyframes pa-f{0%,100%{opacity:0;transform:translate(0,0)}30%{opacity:.9}60%{opacity:.25;transform:translate(18px,-26px)}80%{opacity:.8;transform:translate(-8px,-38px)}}
@media(max-width:820px){.pa-carte{grid-template-columns:1fr}.pa-texte{padding:38px 32px 34px;text-align:center}.pa-genre{justify-content:center}.pa-logo{margin:0 auto}.pa-dessin{padding:22px 22px 26px}.pa-fr{max-width:400px}}
@media(max-width:820px){.pa-scene>img{-webkit-mask-image:linear-gradient(#000 84%,transparent);mask-image:linear-gradient(#000 84%,transparent)}}
@media(max-width:640px){.pa-ciel .crumbs{margin-bottom:16px}.pa-pose{top:-11%}.pa-cartes,.pa-suite{padding:0 14px}.pa-texte{padding:36px 26px 32px}.pa-texte p:not(.pa-genre){font-size:16px}.pa-suite{margin-top:42px}.pa-suite ul{grid-template-columns:1fr;gap:10px}
 .pa-suite a{display:grid;grid-template-columns:62px minmax(0,1fr);column-gap:16px;align-items:start;padding:16px 18px;text-align:left}.pa-suite img{width:62px;height:62px;margin:0;grid-row:1/4}.pa-suite b{margin:4px 0 3px;font-size:21px}.pa-suite span{text-wrap:wrap}}
@media(prefers-reduced-motion:reduce){.pa *{animation:none!important;transition:none!important}}
"""
FLECHE = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4.5 11.5l7-7M6 4.5h5.5V10"/></svg>'
LUCIOLES = [(31, 62, 0), (38, 40, 2.6), (60, 47, 5.1), (70, 70, 1.4), (22, 30, 6.3), (82, 55, 3.7), (47, 84, 7.4)]


def carte(x, E):
    ext = f'href="{E(x["url"])}" target="_blank" rel="noopener"'
    d = f'<div class="pa-dessin">{france(E)}</div>' if x.get('dessin') == 'france' else ''
    return (f'<section class="pa-carte{"" if d else " pa-seule"}"><div class="pa-texte"><p class="pa-genre">{E(x["genre"])}</p>'
            f'<a class="pa-logo" {ext}><img src="{E(x["logo"])}" alt="{E(x["alt"])}" title="{E(x["nom"])}" width="{x["w"]}" height="{x["h"]}" decoding="async" data-nosm="1"></a>'
            f'<h2>{E(x["h2"])}</h2>' + ''.join(f'<p>{E(q)}</p>' for q in x['p']) + f'<a class="pa-bouton" {ext}>{E(x["bouton"])}{FLECHE}</a></div>{d}</section>')


def build(bb, ap):
    """Écrit la page ; rend [(chemin, {'fr': chemin})] pour le plan du site."""
    D = donnees()
    if not D: return []
    E = ap.E; path = f'/fr/{D["slug"]}.html'
    bc = [(ap.L['fr']['home'], '/fr/'), (D['h1'], None)]
    su = D['suite']
    body = ('<div class="pa"><div class="pa-ciel">' + etoiles() + ap.crumbs('fr', bc) + f'<h1>{E(D["h1"])}</h1><p class="pa-lead">{E(D["lead"])}</p>'
            '<div class="pa-scene">' + yogi() +
            f'<img src="{DECOR}" srcset="{DECOR[:-5]}-900.webp 900w, {DECOR} 1376w" sizes="clamp(700px,88vw,1120px)" alt="{E(D["decor"]["alt"])}" title="{E(D["decor"]["titre"])}" width="1376" height="532" fetchpriority="high" decoding="async">'
            '<i class="pa-lanterne" aria-hidden="true"></i>' + ''.join(f'<i class="pa-lu" aria-hidden="true" style="left:{a}%;top:{b}%;animation-delay:{c}s"></i>' for a, b, c in LUCIOLES)
            + f'<p class="pa-pose" aria-hidden="true">{E(POSES[0][0])}</p></div></div>'
            '<div class="pa-cartes">' + ''.join(carte(x, E) for x in D['partenaires']) + '</div>'
            f'<section class="pa-suite"><h2>{E(su["h2"])}</h2><ul>' + ''.join(
                f'<li><a href="{E(x["url"])}"><img src="{E(x["icone"])}.webp" srcset="{E(x["icone"])}-96.webp 96w, {E(x["icone"])}.webp 160w" sizes="74px" alt="{E(x["alt"])}" title="{E(x["titre"])}" width="74" height="74" loading="lazy" decoding="async" data-nosm="1">'
                f'<em>{E(x["quand"])}</em><b>{E(x["titre"])}</b><span>{E(x["texte"])}</span></a></li>' for x in su['liens']) + '</ul></section></div>' + script())
    ld = ap.ld_tag({'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', 'name': D['h1'], 'description': D['desc'], 'url': bb.BASE + path, 'inLanguage': 'fr', 'primaryImageOfPage': bb.BASE + DECOR,
         'isPartOf': {'@type': 'WebSite', 'name': 'MeditaDream', 'url': bb.BASE + '/'},
         'mentions': [{'@type': 'Organization', 'name': x['nom'], 'url': x['url']} for x in D['partenaires']]}, ap.bc_ld(bb, bc)]})
    h = ap.page(bb, 'fr', D['seo'], D['desc'], path, {'fr': path}, DECOR, ld, body, D['decor']['alt'])
    ap._write(path, h.replace('</style>', CSS + '</style>', 1))
    return [(path, {'fr': path})]
