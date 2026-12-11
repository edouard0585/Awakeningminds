# -*- coding: utf-8 -*-
"""Body scan guidé (11-12-2026) : la séance « Le balayage corporel » de l'app (appren01, 17 à 20 min selon la langue), lue
par un lecteur guidé. Une silhouette dorée s'éclaire là où la voix pose l'attention ; une petite lampe glisse d'une zone à
l'autre, les zones déjà parcourues restent teintées (la carte du corps se dessine) ; quand la voix rassemble le corps, une
vague de lumière monte des pieds à la tête. Sous-titres, chapitres, saut à une zone touchée, reprise, ambiance facultative.

Ce module contient aussi le LECTEUR GUIDÉ COMMUN (silhouette, gabarit HTML, styles .ga-, données) : jacobson.py l'importe.
Scripts : assets/outils/guide-audio.js (commun) puis assets/outils/bodyscan.js (lampe, vague, nom de la zone).
Narration (CDN, lue par <audio>) : <AUDIO>/<langue>/bodyscan.mp3 ; découpage ligne par ligne copié de
~/audit-audio/meditadream/outils-site-0812/sortie/narration/<langue>/bodyscan.json dans assets/outils/bodyscan/carte-<langue>.json.
Textes : _tools/outils/bodyscan_<langue>.json (clé « outil »)."""
import json, os, re

JS = ['commun', 'guide-audio', 'bodyscan']
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
SONS = ['pluie', 'riviere', 'bols', 'f432']          # boucles CC0 (et 432 Hz d'Edouard) : aucun crédit obligatoire
VOL = 40                                              # volume de l'ambiance (0-100) ; gain = v / 100 × 0,3 (bien sous la voix)

# ───────────────────────────── silhouette (viewBox 0 0 240 500, vue de face, côté gauche à gauche comme dans un miroir) ─────────────────────────────
W = 240
GAUCHE = [   # moitié gauche du contour, du sommet du crâne (120, 12) à l'entrejambe (120, 260) : segments cubiques (c1, c2, fin)
    ((105.5, 12), (96, 23.5), (96, 39)), ((96, 52), (99, 60.5), (104, 66.5)), ((106.6, 69.6), (108.9, 72.6), (109.4, 76)),
    ((109.8, 80), (109.8, 84), (109, 87.5)), ((107, 93), (99, 96.4), (89, 99)), ((79.5, 101.4), (72.5, 104.6), (68.6, 110)),
    ((64.8, 116.4), (62.2, 124), (61.6, 133)), ((60.9, 150), (58.4, 171), (57.3, 190)), ((56.2, 210), (53.3, 233), (50.6, 255)),
    ((48.8, 267), (47.8, 283), (49.1, 295)), ((50.3, 303), (54.8, 308.6), (59.3, 306.9)), ((63.3, 305.3), (64.8, 299), (65, 292)),
    ((65.4, 285.6), (68.6, 281), (68.8, 274)), ((69, 266), (67.3, 260.6), (66.3, 256)), ((68.3, 236), (71.9, 213), (74.4, 191)),
    ((76.5, 171), (79, 151), (81.2, 136)), ((82.9, 147), (85, 160), (86.8, 172)), ((88.6, 183), (90.2, 192), (90.2, 201)),
    ((90.2, 214), (85.4, 226), (83.4, 239)), ((82.3, 248), (82.2, 257), (83, 266)), ((83.6, 290), (87.8, 320), (90.6, 345)),
    ((91.8, 356), (89.6, 368), (89.8, 381)), ((90.4, 402), (94.6, 432), (97, 457)), ((95.4, 467), (89.6, 473), (88.4, 478.5)),
    ((87.6, 482.6), (91.5, 483.6), (97, 483.6)), ((101, 483.6), (106, 483.6), (109, 483.6)), ((111.6, 483.6), (112.4, 480), (111.2, 475.5)),
    ((110, 470), (108.2, 466), (108.2, 460)), ((108.2, 440), (114, 410), (114, 388)), ((114, 372), (111.8, 362), (112.6, 350)),
    ((113.4, 320), (117, 292), (118.2, 272)), ((118.6, 265), (119.3, 261.5), (120, 260)),
]


def _f(p):
    return f'{p[0]:g} {p[1]:g}'


def contour():
    segs, p = [], (120, 12)
    for c1, c2, e in GAUCHE:
        segs.append((p, c1, c2, e)); p = e
    mir = lambda q: (round(W - q[0], 2), q[1])
    segs += [(mir(p3), mir(c2), mir(c1), mir(p0)) for (p0, c1, c2, p3) in reversed(segs)]
    return 'M' + _f(segs[0][0]) + ''.join(f'C{_f(a)} {_f(b)} {_f(c)}' for _, a, b, c in segs) + 'Z'


def _poly(pts):
    return 'M' + 'L'.join(_f(p) for p in pts) + 'Z'


# Zones : polygones découpés par le contour ; ensemble ils couvrent tout le corps, sans se chevaucher.
_ZG = {
    'brasG': [(20, 133), (61.6, 133), (81.2, 136), (81.4, 150), (82, 172), (82.6, 200), (78, 256), (20, 256)],
    'mainG': [(20, 256), (78, 256), (81, 330), (20, 330)],
    'jambeG': [(81.6, 250), (120, 264), (120, 461), (81.6, 461)],
    'piedG': [(81.6, 461), (120, 461), (120, 496), (81.6, 496)],
}
ZONES = {
    'crane': 'M80 0H160V27H80Z', 'front': 'M80 27H160V42H80Z', 'yeux': 'M80 42H160V55H80Z',
    'visage': 'M80 55H160V66.5L136 66.5C131 73.5 126 77 120 77C114 77 109 73.5 104 66.5L80 66.5Z',
    'gorge': 'M104 66.5C109 73.5 114 77 120 77C126 77 131 73.5 136 66.5L150 66.5V96H90V66.5Z',
    'epaules': 'M20 96H220V133H178.4L158.8 136C145 125.5 95 125.5 81.2 136L61.6 133H20Z',
    'poitrine': 'M81.2 136C95 125.5 145 125.5 158.8 136L158.6 150L158 178C140 182.5 100 182.5 82 178L81.4 150Z',
    'ventre': 'M82 178C100 182.5 140 182.5 158 178L157.4 200L157 224C140 227.5 100 227.5 83 224L82.6 200Z',
    'bassin': 'M83 224C100 227.5 140 227.5 157 224L158.4 250L120 264L81.6 250Z',
}
for _k, _pts in _ZG.items():
    ZONES[_k] = _poly(_pts)
    ZONES[_k[:-1] + 'D'] = _poly([(round(W - x, 2), y) for x, y in _pts])
BASE = list(ZONES)
# lueur de chaque zone : (cx, cy, rx, ry, angle)
LUEURS = {
    'crane': (120, 19, 20, 11, 0), 'front': (120, 34.5, 22, 9, 0), 'yeux': (120, 48.5, 23, 8.5, 0), 'visage': (120, 64, 18, 12, 0),
    'gorge': (120, 86, 12, 11, 0), 'epaules': (120, 115, 56, 15, 0), 'poitrine': (120, 154, 36, 24, 0), 'ventre': (120, 201, 31, 21, 0),
    'bassin': (120, 241, 35, 18, 0), 'brasG': (65.5, 194, 13, 62, 5.5), 'mainG': (57.5, 281, 12, 24, 2),
    'jambeG': (101, 360, 19, 98, -2.5), 'piedG': (100, 472, 15, 11, 0),
}
for _k in ('brasG', 'mainG', 'jambeG', 'piedG'):
    _cx, _cy, _rx, _ry, _a = LUEURS[_k]
    LUEURS[_k[:-1] + 'D'] = (W - _cx, _cy, _rx, _ry, -_a)
DETAILS = [   # frontières de la « carte » du corps, en pointillés très discrets
    'M81.2 136C95 125.5 145 125.5 158.8 136', 'M86.8 178C100 182.5 140 182.5 153.2 178', 'M88.6 224C100 227.5 140 227.5 151.4 224',
    'M84 250.5L120 263L156 250.5', 'M61.6 133C68 131 75 132 81.2 136', 'M178.4 133C172 131 165 132 158.8 136',
    'M50.6 255L66.3 256', 'M189.4 255L173.7 256', 'M97 457.5L108.2 460', 'M143 457.5L131.8 460', 'M104.6 67C110 74.5 130 74.5 135.4 67',
]
DOS = 'M70 104C92 95 148 95 170 104L166 200C150 214 90 214 74 200Z'   # lueur derrière le dos (halo autour du torse)
TOUT = BASE


def silhouette(defs='', dessous='', dedans='', dessus=''):
    """La silhouette : halo, corps, zones (teinte + lueur) découpées par le contour, frontières pointillées, trait doré."""
    B = contour()
    zt = ''.join(f'<path class="ga-zt" data-z="{k}" d="{d}"/>' for k, d in ZONES.items())
    gs = ''.join((f'<g transform="rotate({a} {cx} {cy})">' if a else '') + f'<ellipse class="ga-g" data-g="{k}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>'
                 + ('</g>' if a else '') for k, (cx, cy, rx, ry, a) in LUEURS.items())
    return ('<svg class="ga-svg" viewBox="0 0 240 500" width="240" height="500" aria-hidden="true" focusable="false"><defs>'
            f'<clipPath id="ga-clip"><path d="{B}"/></clipPath>'
            '<linearGradient id="ga-or" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7E3B5"/><stop offset=".55" stop-color="#E2C285"/><stop offset="1" stop-color="#b8934f"/></linearGradient>'
            '<linearGradient id="ga-chair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#27244b"/><stop offset=".6" stop-color="#1d1b3a"/><stop offset="1" stop-color="#16142c"/></linearGradient>'
            '<radialGradient id="ga-lum"><stop offset="0" stop-color="#FFF6DF" stop-opacity=".95"/><stop offset=".45" stop-color="#F3D9A4" stop-opacity=".5"/><stop offset="1" stop-color="#E2C285" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="ga-sol-g"><stop offset="0" stop-color="#F3D9A4" stop-opacity=".9"/><stop offset="1" stop-color="#F3D9A4" stop-opacity="0"/></radialGradient>'
            '<filter id="ga-flou" x="-40%" y="-20%" width="180%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>'
            f'{defs}</defs>'
            '<ellipse class="ga-sol" cx="120" cy="488" rx="74" ry="7"/>'
            f'<path class="ga-dos" d="{DOS}" filter="url(#ga-flou)"/><path class="ga-halo" d="{B}" filter="url(#ga-flou)"/>{dessous}'
            f'<path class="ga-corps" d="{B}"/><g clip-path="url(#ga-clip)"><g class="ga-zs">{zt}</g>{dedans}<g class="ga-gs">{gs}</g></g>'
            f'<g class="ga-det">{"".join(f"<path d={chr(34)}{d}{chr(34)}/>" for d in DETAILS)}</g><path class="ga-trait" d="{B}"/>{dessus}</svg>')


# ───────────────────────────── icônes des commandes (24 × 24, couleur du texte) ─────────────────────────────
ICO = {
    'prec': '<path d="M6 5v14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M19 5.8v12.4a.8.8 0 0 1-1.2.7L9 12.7a.8.8 0 0 1 0-1.4l8.8-6.2a.8.8 0 0 1 1.2.7z" fill="currentColor"/>',
    'suiv': '<path d="M18 5v14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M5 5.8v12.4a.8.8 0 0 0 1.2.7l8.8-6.2a.8.8 0 0 0 0-1.4L6.2 5.1A.8.8 0 0 0 5 5.8z" fill="currentColor"/>',
    'rec': '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M6.2 2.8v4.4h4.4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><text x="12" y="15.4" text-anchor="middle" font-size="7.6" font-weight="700" fill="currentColor" font-family="Avenir Next,Segoe UI,sans-serif">15</text>',
    'av': '<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M17.8 2.8v4.4h-4.4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><text x="12" y="15.4" text-anchor="middle" font-size="7.6" font-weight="700" fill="currentColor" font-family="Avenir Next,Segoe UI,sans-serif">15</text>',
    'lire': '<path class="l" d="M8 5.6v12.8a1 1 0 0 0 1.5.9l10-6.4a1 1 0 0 0 0-1.7l-10-6.4A1 1 0 0 0 8 5.6z" fill="currentColor"/>'
            '<g class="p" fill="currentColor"><rect x="6.5" y="5" width="4" height="14" rx="1.2"/><rect x="13.5" y="5" width="4" height="14" rx="1.2"/></g>',
}


def ico(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICO[k]}</svg>'


# ───────────────────────────── styles communs du lecteur (.ga-) ─────────────────────────────
GA_CSS = """
.ga{display:grid;grid-template-columns:minmax(0,.94fr) minmax(0,1.06fr);gap:22px 44px;align-items:center}
.ga-scene{position:relative;display:flex;align-items:center;justify-content:center;gap:14px;height:clamp(440px,66vh,610px);isolation:isolate;-webkit-tap-highlight-color:transparent}
.ga-scene::before{content:"";position:absolute;left:50%;top:50%;width:min(112%,470px);aspect-ratio:1;transform:translate(-50%,-50%) scale(.94);z-index:-1;border-radius:50%;
 background:radial-gradient(closest-side,rgba(var(--acc-rgb),.24),rgba(var(--acc-rgb),.07) 52%,rgba(10,10,20,0));opacity:.75;transition:opacity 1.6s,transform 2.4s ease}
.ga[data-etat=lecture] .ga-scene::before{opacity:1;transform:translate(-50%,-50%) scale(1)}
.ga-svg{display:block;flex:none;height:100%;width:auto;aspect-ratio:240/500;max-width:100%;overflow:visible}
.ga-corps{fill:url(#ga-chair)}
.ga-halo{fill:none;stroke:#E2C285;stroke-width:5;opacity:.2;transition:opacity 1.2s}
.ga-trait{fill:none;stroke:url(#ga-or);stroke-width:1.5;stroke-linejoin:round;pointer-events:none}
.ga-det{fill:none;stroke:#F3D9A4;stroke-width:.7;stroke-dasharray:1.6 3;opacity:.24;pointer-events:none}
.ga-zt{fill:#F3D9A4;fill-opacity:0;cursor:pointer;transition:fill-opacity .9s ease,fill .9s ease}
.ga-zt:hover{fill-opacity:.09}
.ga-zt.vu{fill-opacity:.06}
.ga-zt.on{fill-opacity:.17}
.ga-gs{pointer-events:none}
.ga-g{fill:url(#ga-lum);opacity:0;transform-box:fill-box;transform-origin:center;transition:opacity 1.1s ease,transform 1.5s cubic-bezier(.3,.7,.3,1)}
.ga-g.on{opacity:1}
.ga[data-etat=pause] .ga-gs{opacity:.6}
.ga-sol{fill:url(#ga-sol-g);opacity:.35;transition:opacity 1.2s}
.ga-dos{fill:#F3D9A4;opacity:0;pointer-events:none;transition:opacity 1.2s}
.ga[data-z=dos] .ga-dos{opacity:.8}
.ga[data-z=appuis] .ga-sol{opacity:1}.ga[data-z=appuis] .ga-halo{opacity:.55}
.ga-pan{display:grid;gap:16px;min-width:0}
.ga-tete{text-align:center}
.ga-tete .ot-k{margin:0 0 6px;font-variant-numeric:tabular-nums}
.ga-titre{font:600 clamp(25px,3vw,33px)/1.12 'Cormorant Garamond',Georgia,serif;color:#fff7e8;margin:0;text-wrap:balance}
.ga-st{display:flex;align-items:center;justify-content:center;min-height:calc(3.9em + 26px);margin:0;padding:12px 18px;border-radius:18px;border:1px solid rgba(255,255,255,.07);
 background:linear-gradient(180deg,rgba(255,255,255,.035),rgba(255,255,255,.01));font:500 clamp(21px,2.4vw,27px)/1.3 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-align:center;text-wrap:balance}
.ga-st span{transition:opacity .8s ease}
.ga-st.passe span{opacity:.5}
.ga-st.neuf span{animation:ga-in .8s ease both}
.ga-st.aide{font:15.5px/1.55 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted)}
.ga[data-st=non]:not([data-etat=repos]) .ga-st{display:none}
@keyframes ga-in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.ga-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.ga-cmd .ot-btn{min-width:230px}
.ga-cmd .ot-btn svg{width:20px;height:20px}
.ga-ctl{display:flex;align-items:center;justify-content:center;gap:10px}
.ga-b{flex:none;display:inline-flex;align-items:center;justify-content:center;width:46px;height:46px;padding:0;border-radius:50%;border:1px solid rgba(255,255,255,.16);
 background:rgba(255,255,255,.03);color:var(--ink);cursor:pointer;transition:border-color .15s,color .15s,background .15s}
.ga-b:hover{border-color:var(--gold);color:var(--gold);background:rgba(212,175,106,.07)}
.ga-b svg{width:22px;height:22px}
.ga-b.ga-play{width:68px;height:68px;border:0;background:linear-gradient(135deg,#E2C285,#b8934f);color:#161122;box-shadow:0 14px 32px -12px rgba(212,175,106,.85)}
.ga-b.ga-play:hover{color:#161122;filter:brightness(1.07)}
.ga-play svg{width:30px;height:30px}
.ga-play .p,.ga[data-etat=lecture] .ga-play .l{display:none}.ga[data-etat=lecture] .ga-play .p{display:inline}
.ga-prog{display:grid;gap:2px}
.ga-piste{position:relative;height:32px}
.ga-rail{position:absolute;left:0;right:0;top:14px;height:4px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden}
.ga-rail i{position:absolute;inset:0;transform-origin:0 50%;transform:scaleX(0);background:linear-gradient(90deg,#b8934f,#F3D9A4)}
.ga-tk{position:absolute;top:13px;width:3px;height:6px;margin-left:-1.5px;background:#141327;pointer-events:none}
.ga-pos{position:absolute;left:-9px;top:0;width:calc(100% + 18px);height:32px;margin:0;padding:0;background:transparent;-webkit-appearance:none;appearance:none;cursor:pointer}
.ga-pos::-webkit-slider-runnable-track{height:32px;background:transparent}
.ga-pos::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;margin-top:7px;border-radius:50%;background:#F5E6C8;border:2px solid #b8934f;box-shadow:0 2px 10px rgba(0,0,0,.55)}
.ga-pos::-moz-range-track{background:transparent}
.ga-pos::-moz-range-thumb{width:14px;height:14px;border-radius:50%;background:#F5E6C8;border:2px solid #b8934f}
.ga-pos:focus{outline:none}.ga-pos:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px;border-radius:10px}
.ga-tps{display:flex;justify-content:space-between;align-items:center;gap:10px;font:500 13px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim);font-variant-numeric:tabular-nums}
.ga-son{display:inline-flex;align-items:center;gap:7px;color:var(--gold);opacity:0;transition:opacity .3s}.ga-son.on{opacity:1}
.ga-son::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor;animation:ga-pouls 1.2s ease-in-out infinite}
@keyframes ga-pouls{50%{opacity:.25}}
.ga-err{margin:0;text-align:center;font-size:14.5px;line-height:1.5;color:#ffd0c4}
.ga-err button{margin-left:8px}
.ga-chs .ot-k{margin:0 0 9px}
.ga-chap{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
.ga-chap li{margin:0;padding:0}
.ga-chap button{position:relative;isolation:isolate;overflow:hidden;width:100%;display:flex;align-items:center;gap:10px;min-height:42px;padding:6px 12px;border-radius:12px;
 border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.02);color:var(--muted);font:500 14px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;text-align:left;cursor:pointer;
 transition:border-color .2s,color .2s,background .2s}
.ga-chap button::before{content:"";position:absolute;inset:0;z-index:-1;transform-origin:0 50%;transform:scaleX(var(--p,0));background:rgba(var(--acc-rgb),.16)}
.ga-chap button:hover{border-color:rgba(212,175,106,.55);color:var(--ink)}
.ga-chap b{flex:none;min-width:36px;font:600 12px/1 'Avenir Next','Segoe UI',sans-serif;color:var(--dim);font-variant-numeric:tabular-nums}
.ga-chap .fait{color:var(--ink)}.ga-chap .fait b{color:rgb(var(--acc-rgb))}
.ga-chap [aria-current]{border-color:var(--gold);color:#fff7e8;background:rgba(212,175,106,.06)}
.ga-chap [aria-current] b{color:var(--gold)}
.ga-opts{display:grid;gap:12px;padding-top:14px;border-top:1px solid var(--line)}
.ga-opts fieldset{border:0;margin:0;padding:0;min-width:0}
.ga-opts legend{padding:0;margin:0 0 8px}
.ga-amb label{padding-left:6px}
.ga-amb label img{width:28px;height:28px;margin:0;border:0;border-radius:50%;object-fit:cover}
.ga-amb label .no{display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:50%;border:1px dashed rgba(255,255,255,.3);font-size:12px}
.ga-vol{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:13.5px;color:var(--muted)}
.ga-vol .ot-range{flex:1;max-width:220px}
.ga-fin{text-align:center;padding:4px 0;outline:none}
.ga[data-etat=fin] .ga-pan{opacity:0;transition:opacity 1.4s ease}
.ga-fin:not([hidden]){animation:ga-in .9s ease both}
.ga.ga-tout .ga-zt{fill-opacity:.1}.ga.ga-tout .ga-halo{opacity:.45}
.ga-fin .ot-h{font-size:clamp(27px,3.2vw,35px)}
.ga-fin .ga-cmd{margin:4px 0 0}
.ga-fin .ot-r-app{margin:20px 0 0;text-align:left}
.ga-fin .ot-r-t{text-align:left;margin-top:22px}
.ga-stats{display:flex;justify-content:center;margin:0 0 14px;padding:0;list-style:none}
.ga-stats li{font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(212,175,106,.42);background:rgba(212,175,106,.08);border-radius:99px;padding:8px 13px;font-variant-numeric:tabular-nums}
@media(max-width:820px){.ga{grid-template-columns:1fr;gap:16px}.ga-scene{height:min(56vh,430px);min-height:340px}}
@media(max-width:420px){.ga-ctl{gap:7px}.ga-b{width:42px;height:42px}.ga-b.ga-play{width:62px;height:62px}.ga-chap button{gap:8px;padding:6px 9px;font-size:13.5px}.ga-chap b{min-width:32px}
 .ga-st{padding:10px 12px}.ga-cmd .ot-btn{min-width:0;width:100%}}
@media(prefers-reduced-motion:reduce){.ga-g,.ga-zt,.ga-st span,.ga-scene::before,.ga-halo{transition:none!important}.ga-st.neuf span,.ga-son::before{animation:none!important}}
"""


# ───────────────────────────── données communes ─────────────────────────────
def carte(cle, lang):
    """Découpage de la narration : {seance, duree, carte: [[t0, t1, texte, zone|groupe, phase?], …]}."""
    return json.load(open(os.path.join(RACINE, 'assets', 'outils', cle, f'carte-{lang}.json'), encoding='utf-8'))


def duree_txt(s, o):
    s = int(round(s))
    return o['duree_f'].replace('{m}', str(s // 60)).replace('{s}', str(s % 60))


def horloge(s):
    s = int(round(s))
    return f'{s // 60}:{s % 60:02d}'


def chapitres_html(c, chap):
    return ''.join(f'<li><button type="button" data-ch="{i}"><b>{horloge(t)}</b><span>{c.E(c.o["chap"][k])}</span></button></li>'
                   for i, (t, k) in enumerate(chap))


def lecteur(c, cle, chap, duree, scene_plus='', defs='', dessous='', dedans='', dessus='', avant_scene=''):
    """Gabarit HTML du lecteur guidé (état de départ : rien ne bouge au chargement)."""
    o, E = c.o, c.E
    src = f'{c.audio}/{c.lang}/{cle}.mp3'
    ticks = ''.join(f'<span class="ga-tk" style="left:{100 * t / duree:.2f}%"></span>' for t, _ in chap[1:])
    sons = ''.join(
        f'<input type="radio" name="ga-amb" id="ga-amb-{k}" value="{k}"' + (' checked' if k == 'aucun' else '') + f'><label for="ga-amb-{k}">'
        + ('<span class="no" aria-hidden="true">✕</span>' if k == 'aucun' else c.icone_son(k, o['sons'][k], 28))
        + f'{E(o["sons"][k])}</label>' for k in ['aucun'] + SONS)
    return (
        f'<div class="ga ga-{cle}" data-etat="repos" data-z="" data-ph="">'
        f'<div class="ga-scene">{avant_scene}{silhouette(defs, dessous, dedans, dessus)}{scene_plus}</div>'
        '<div class="ga-pan">'
        f'<div class="ga-tete"><p class="ot-k ga-k">{E(o["k_repos"].replace("{d}", duree_txt(duree, o)))}</p><p class="ga-titre">{E(o["t_repos"])}</p></div>'
        f'<p class="ga-st aide"><span>{E(o["intro"])}</span></p>'
        f'<div class="ga-cmd"><button type="button" class="ot-btn ga-go">{ico("lire")}<span>{E(o["commencer"])}</span></button>'
        f'<button type="button" class="ot-btn2 ga-zero" hidden>{E(o["debut"])}</button></div>'
        f'<div class="ga-ctl" hidden><button type="button" class="ga-b ga-prec" aria-label="{E(o["prec"])}">{ico("prec")}</button>'
        f'<button type="button" class="ga-b ga-rec" aria-label="{E(o["recul"])}">{ico("rec")}</button>'
        f'<button type="button" class="ga-b ga-play" aria-label="{E(o["pause"])}">{ico("lire")}</button>'
        f'<button type="button" class="ga-b ga-av" aria-label="{E(o["avance"])}">{ico("av")}</button>'
        f'<button type="button" class="ga-b ga-suiv" aria-label="{E(o["suiv"])}">{ico("suiv")}</button></div>'
        f'<p class="ga-err" role="alert" hidden><span>{E(o["erreur"])}</span><button type="button" class="ot-btn2 ga-encore-son">{E(o["reessayer"])}</button></p>'
        f'<div class="ga-prog"><div class="ga-piste"><div class="ga-rail"><i></i></div>{ticks}'
        f'<input class="ga-pos" type="range" min="0" max="{int(duree)}" step="1" value="0" aria-label="{E(o["position"])}"></div>'
        f'<div class="ga-tps"><span class="ga-t">0:00</span><span class="ga-son">{E(o["charge"])}</span><span>{horloge(duree)}</span></div></div>'
        f'<div class="ga-chs"><p class="ot-k" id="ga-chs-t">{E(o["chapitres"])}</p><ol class="ga-chap" aria-labelledby="ga-chs-t">{chapitres_html(c, chap)}</ol></div>'
        '<div class="ga-opts">'
        f'<button type="button" class="ot-switch ga-sst" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["soustitres"])}</button>'
        f'<fieldset><legend class="ot-k">{E(o["ambiance"])}</legend><div class="ot-seg ga-amb">{sons}</div>'
        f'<label class="ga-vol" hidden><span>{E(o["volume"])}</span><input class="ot-range ga-volr" type="range" min="0" max="100" value="{VOL}" style="--v:{VOL}%"></label></fieldset></div>'
        '</div>'
        f'<div class="ga-fin" tabindex="-1" hidden><p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h">{E(o["fin_t"])}</p>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><ul class="ga-stats"><li class="ga-n"></li></ul>'
        f'<div class="ga-cmd"><button type="button" class="ot-btn2 ga-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button></div>'
        + c.bloc_app(o['fin_app'], 'fin')
        + f'<p class="ot-r-t">{E(o["seances_t"])}</p>' + c.seances(c.d['app']['seances'], c.d['app'].get('pourquoi')) + '</div>'
        '<span class="ot-sr ga-dire" role="status" aria-live="polite" aria-atomic="true"></span>'
        f'<audio class="ga-audio" preload="metadata" src="{src}"></audio></div>')


def donnees_lecteur(c, cle, C, chap, groupes, cible, plus_t=()):
    """Réglages envoyés à guide-audio.js (MDO.D.ga) et libellés (MDO.D.t)."""
    o = c.o
    # règle d'Edouard : jamais « … » à l'écran (la voix dit « Maintiens… » : le sous-titre affiche « Maintiens. »)
    lignes = [[x[0], x[1], c.ty(re.sub(r'\s*…\s*$', '.', x[2]).replace('…', '.'))] + x[3:] for x in C['carte']]
    t = {k: o[k] for k in ('commencer', 'reprendre', 'debut', 'lecture', 'pause', 'chapitre', 'sur', 'charge', 'dire_lecture', 'dire_pause',
                           'dire_chap', 'dire_fin', 'stats') + tuple(plus_t)}
    return {'ga': {'cle': cle, 'titre': c.d['h1'], 'src': f'{c.audio}/{c.lang}/{cle}.mp3', 'duree': C['duree'], 'carte': lignes,
                   'chap': [[t0, k, o['chap'][k]] for t0, k in chap], 'groupes': groupes, 'cible': cible, 'sons': SONS, 'vol': VOL}, 't': t}


def audio_ld(c, cle, duree):
    s = int(round(duree))
    return [{'@type': 'AudioObject', 'name': c.d['h1'], 'description': c.ap.piliers.plain(c.d['lead']), 'contentUrl': f'{c.audio}/{c.lang}/{cle}.mp3',
             'encodingFormat': 'audio/mpeg', 'duration': f'PT{s // 60}M{s % 60}S', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'publisher': {'@type': 'Organization', 'name': 'MeditaDream'}}]


# ───────────────────────────── body scan ─────────────────────────────
CHAP = ['installation', 'appuis', 'tete', 'cou', 'bras', 'poitrine', 'ventre', 'jambes', 'entier', 'retour']
_CH = {'appuis': 'appuis', 'crane': 'tete', 'front': 'tete', 'yeux': 'tete', 'visage': 'tete', 'gorge': 'cou', 'epaules': 'cou',
       'brasG': 'bras', 'mainG': 'bras', 'brasD': 'bras', 'mainD': 'bras', 'poitrine': 'poitrine', 'dos': 'poitrine', 'ventre': 'ventre',
       'bassin': 'ventre', 'jambeG': 'jambes', 'piedG': 'jambes', 'jambeD': 'jambes', 'piedD': 'jambes'}
RETOUR = re.compile(r'^(Avant de terminer|Before finishing|Antes de terminar)')
COMPOSES = {'tete': ['crane', 'front', 'yeux', 'visage'], 'torse': ['epaules', 'poitrine', 'ventre'], 'bras': ['brasG', 'brasD'],
            'mains': ['mainG', 'mainD'], 'jambes': ['jambeG', 'jambeD'], 'pieds': ['piedG', 'piedD'], 'corps': TOUT,
            'appuis': ['bassin', 'jambeG', 'jambeD', 'piedG', 'piedD', 'mainG', 'mainD'], 'dos': []}
VAGUE = {'pieds': 472, 'jambes': 360, 'mains': 281, 'bras': 194, 'torse': 160, 'tete': 40}   # la vague monte des pieds à la tête


def chapitres(C):
    """[[début, clé]] : chapitres de la séance d'après les zones de la carte (dans l'ordre de la voix)."""
    out, vu, detail, fin = [], set(), False, False
    for x in C['carte']:
        t0, z = x[0], x[3]
        if RETOUR.search(x[2]): fin = True
        if fin: k = 'retour'
        elif z in VAGUE or (z == 'corps' and detail): k = 'entier'
        elif z == 'corps': k = 'installation'
        else: k = _CH[z]
        if k in ('tete', 'cou', 'bras', 'poitrine', 'ventre', 'jambes'): detail = True
        if k not in vu:
            vu.add(k); out.append([0 if not out else round(max(0, t0 - 0.3), 2), k])
    return out


def lampe():
    """La lampe d'attention : une ellipse un peu plus large que la zone → [cx, cy, échelle x, échelle y, angle] (rayon de base 40)."""
    out = {k: [cx, cy, round(rx * 1.3 / 40, 3), round(ry * 1.3 / 40, 3), a] for k, (cx, cy, rx, ry, a) in LUEURS.items()}
    out['dos'] = [120, 165, 1.25, 1.55, 0]
    return out


BS_DEFS = ('<radialGradient id="bs-lampe-g"><stop offset="0" stop-color="#FFF9EA" stop-opacity=".95"/><stop offset=".3" stop-color="#F7DFAE" stop-opacity=".55"/>'
           '<stop offset=".7" stop-color="#B9A6FF" stop-opacity=".14"/><stop offset="1" stop-color="#A08CFF" stop-opacity="0"/></radialGradient>'
           '<linearGradient id="bs-vague-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3D9A4" stop-opacity="0"/><stop offset=".5" stop-color="#FFF4DA" stop-opacity=".62"/>'
           '<stop offset="1" stop-color="#C9B8FF" stop-opacity="0"/></linearGradient>')
BS_DEDANS = ('<rect class="bs-flot" x="-20" y="-60" width="280" height="120" fill="url(#bs-vague-g)"/>'
             '<rect class="bs-vague" x="-20" y="-60" width="280" height="120" fill="url(#bs-vague-g)"/>'
             '<circle class="bs-lampe" cx="0" cy="0" r="40" fill="url(#bs-lampe-g)"/>')
CSS = GA_CSS + """
.ga-bodyscan .ga-zt.vu{fill:#C9B8FF;fill-opacity:.075}
.ga-bodyscan .ga-zt.on{fill:#F3D9A4;fill-opacity:.16}
.bs-lampe{opacity:0;pointer-events:none;transition:transform 2.2s cubic-bezier(.45,.05,.25,1),opacity 1.2s ease}
.bs-lampe.on{opacity:.95}
.bs-vague{opacity:0;pointer-events:none;transform:translateY(520px);transition:transform 2.8s cubic-bezier(.45,.05,.25,1),opacity 1.4s ease}
.bs-vague.on{opacity:1}
.bs-flot{opacity:0;pointer-events:none;transform:translateY(560px)}
.ga-bodyscan .ga-gs{display:none}
.ga[data-etat=repos] .bs-flot,.ga.ga-tout .bs-flot{animation:bs-monte 9s cubic-bezier(.45,.05,.55,.95) infinite}
.ga[data-etat=repos] .bs-flot{animation-duration:11s}
.ga[data-etat=pause] .bs-flot{animation-play-state:paused}
.ga-bodyscan.ga-tout .ga-zt{fill:#F3D9A4;fill-opacity:.1}
@keyframes bs-monte{0%{transform:translateY(560px);opacity:0}12%{opacity:.9}80%{opacity:.9}100%{transform:translateY(-70px);opacity:0}}
.bs-zone{position:absolute;left:0;top:6px;display:inline-flex;align-items:center;gap:7px;max-width:calc(50% - 22px);padding:6px 11px;border-radius:99px;border:1px solid rgba(var(--acc-rgb),.5);
 background:rgba(14,13,27,.7);font:600 12.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.03em;color:#fff7e8;opacity:0;transform:translateY(-4px);
 transition:opacity .6s,transform .6s;pointer-events:none}
.bs-zone.on{opacity:1;transform:none}
.bs-zone i{flex:none;width:7px;height:7px;border-radius:50%;background:#F3D9A4;box-shadow:0 0 10px #F3D9A4}
@media(prefers-reduced-motion:reduce){.bs-lampe,.bs-vague{transition:opacity .6s!important}.bs-flot{animation:none!important}}
"""


def widget(c):
    C = carte('bodyscan', c.lang)
    return lecteur(c, 'bodyscan', chapitres(C), C['duree'], scene_plus='<p class="bs-zone" aria-hidden="true"><i></i><span></span></p>',
                   defs=BS_DEFS, dedans=BS_DEDANS)


def donnees(c):
    C = carte('bodyscan', c.lang)
    chap = chapitres(C)
    groupes = {k: [k] for k in BASE}
    groupes.update(COMPOSES)
    cible = {}
    for x in C['carte']:   # toucher une zone → la première phrase qui la nomme
        if x[3] in BASE and x[3] not in cible: cible[x[3]] = round(max(0, x[0] - 0.3), 2)
    D = donnees_lecteur(c, 'bodyscan', C, chap, groupes, cible)
    D['bs'] = {'lampe': lampe(), 'vague': VAGUE, 'zones': c.o['zones']}
    return D


def ld(c):
    return audio_ld(c, 'bodyscan', carte('bodyscan', c.lang)['duree'])
