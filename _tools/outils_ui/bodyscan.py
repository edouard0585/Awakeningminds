# -*- coding: utf-8 -*-
"""Body scan guidé (11-12-2026) : la séance « Le balayage corporel » de l'app (appren01, 17 à 20 min selon la langue), lue
par un lecteur guidé. Une silhouette dorée s'éclaire là où la voix pose l'attention ; une petite lampe glisse d'une zone à
l'autre, les zones déjà parcourues restent teintées (la carte du corps se dessine) ; quand la voix rassemble le corps, une
vague de lumière monte des pieds à la tête. Sous-titres, chapitres, saut à une zone touchée, reprise, ambiance facultative.

Ce module contient aussi le LECTEUR GUIDÉ COMMUN (silhouette, gabarit HTML, styles .ga-, données) : jacobson.py l'importe.
Scripts : assets/outils/guide-audio.js (commun) puis assets/outils/bodyscan.js (lampe, vague, nom de la zone).
Narration (CDN, lue par <audio>) : <AUDIO>/<langue>/bodyscan.mp3 ; découpage ligne par ligne copié de
~/audit-audio/meditadream/outils-site-0812/sortie/narration/<langue>/bodyscan.json dans assets/outils/bodyscan/carte-<langue>.json.
Textes : _tools/outils/bodyscan_<langue>.json (clé « outil »).

11-12-2026 (« bien plus joli, coloré, réaliste », dans le style peint de l'app) : le corps est peint
(assets/outils/bodyscan/corps-de-lumiere.webp, tiré de ce contour par ~/Documents/outils-meditadream-0812/travail/bodyscan/
peindre_corps.py : verre nocturne éclairé d'en haut à gauche, nébuleuse, poussière d'étoiles, liseré doré) ; aura et ciel étoilé
derrière lui ; la lampe est une lumière chaude qui balaie la zone ; les zones parcourues se couvrent d'étoiles ; frontières en
pointillés d'étoiles ; boutons dorés en relief ; chapitres (les étapes) et « Silence » illustrés par les images de l'app
(assets/outils/bodyscan/<nom>-30|60.webp, reprises de ~/MindExplorerOffline/assets/icones) ; animations en pause quand le
lecteur est hors de l'écran ou l'onglet caché (assets/outils/bodyscan/veille.js).

11-12-2026 au soir (« un corps plus grand, sur la gauche beaucoup d'espace vide ») : même dessin, seules la taille et la mise
en page changent. Le cadre du SVG est resserré sur le corps (CADRE, sans les marges vides) ; sa hauteur --h suit l'écran
(ordinateur : clamp(440px, 86vh, 800px) ; tablette : de 460 à 600 px ; téléphone jusqu'à 600 px de large : de 380 à 560 px,
calculée sur la hauteur visible (svh) pour que le bouton de lancement, le sous-titre et les boutons de lecture restent à l'écran) ; sur ordinateur la colonne
du corps prend juste sa largeur (--scw) et le panneau le reste ; sur téléphone le titre passe au-dessus du corps (.ga-pan en
display:contents) pour que la consigne et les boutons suivent le corps de près ; le nom de la zone (body scan) est posé sous les
pieds. Le corps peint est rendu en haute définition (720 × 1976, 4 px par unité) par
~/Documents/outils-meditadream-0812/travail/bodyscan/scripts-1112/peindre_corps_hd.py 4 80 <sortie> : mêmes tirages aléatoires que
l'original (à 2 px par unité, ce script redonne l'ancienne image à l'octet près), plus net sur les écrans Retina.

Vrai iPhone, barres de Safari déployées (environ 664 px utiles) : sur téléphone, le bouton de lancement (au repos) puis le bloc
sous-titre + boutons de lecture (.ga-bas, en séance) restent collés au bas de l'écran (position: sticky) tant que leur place est
plus bas, sur un fond sombre doux ; le minimum du corps (380 px) ne baisse pas. Quand ce bloc recouvre le nom de la zone,
bodyscan.js efface ce nom (classe .sous) : jamais un mot à moitié caché.

12-12-2026 : à la fin de la séance, « Me le rappeler chaque jour » (lecteur commun, donc aussi pour Jacobson) propose un
fichier d'agenda fait dans le navigateur (assets/outils/rappel.js, rien n'est envoyé) : un rappel quotidien à l'heure où
la séance a commencé, arrondie à 5 minutes.
« Écran sombre pendant la séance » (interrupteur sous « Sous-titres », éteint par défaut, mémorisé) : en séance, après 8 s
sans geste, un voile noir couvre la page ; la voix continue, le premier toucher le retire (assets/outils/bodyscan/sombre.js).

18-12-2026 (Edouard : « augmenter la possibilité de temps à 15 et 20 minutes ») : d'autres durées de la même séance, quand leur
carte existe (assets/outils/<clé>/carte-<langue>-<minutes>.json, narration <clé>-<minutes>.mp3) : versions(). Mêmes voix et mêmes
étapes, faites avec les clips de l'app : plus de tours, des repos plus longs, jamais plus de 20 s de silence. La durée d'origine
reste celle par défaut ; « Durée » se choisit sous le titre, et se change aussi pendant la séance (on garde la même étape)."""
import hashlib, json, os, re

SEANCES_THEME = ['calm', 'qigong', 'appren01', 'appren03', 'tradi07']   # 18-12 : le corps et les sensations (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'rappel', 'guide-audio', 'bodyscan', 'bodyscan/veille', 'bodyscan/sombre']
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
CORPS = ('/assets/outils/bodyscan/corps-de-lumiere.webp', 30, 2, 180, 494)   # le corps peint et sa place dans le viewBox (x, y, l, h)
# cadre affiché (11-12 au soir, « un corps plus grand ») : seulement le corps et sa lueur (x 38 → 202), sans les marges vides
# de part et d'autre ; les coordonnées des zones, lueurs, lampe et vague ne changent pas. Rapport largeur / hauteur : 164 / 500.
CADRE = (38, 0, 164, 500)


def empreinte(rel):
    """Empreinte d'un fichier du site (?v=… : l'adresse change quand le fichier change ; le corps peint a été refait en haute
    définition le 11-12 sous le même nom, le cache des navigateurs ne doit pas garder l'ancien)."""
    try:
        racine = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return hashlib.md5(open(os.path.join(racine, rel.lstrip('/')), 'rb').read()).hexdigest()[:8]
    except OSError:
        return '0'
# zones déjà parcourues : un voile chaud semé d'étoiles (motif de 47 × 53, continu d'une zone à l'autre)
ETOILES_VU = [(4, 6, .75, '#FFF3D6', .85), (17, 3, .5, '#FFF3D6', .6), (29, 11, .95, '#FFE2A8', .8), (41, 5, .55, '#E8DCFF', .65),
              (10, 21, .5, '#E8DCFF', .55), (23, 27, .8, '#FFF3D6', .75), (37, 24, .45, '#FFF3D6', .5), (6, 38, .9, '#FFE2A8', .7),
              (19, 45, .55, '#FFF3D6', .6), (33, 40, .7, '#E8DCFF', .6), (44, 48, .5, '#FFE2A8', .55)]
# illustrations de l'app (assets/outils/<outil>/<nom>-30.webp et -60.webp) : texte alternatif par langue
ALTS = {
    'allonge-sur-tapis': {'fr': 'Personne allongée sur un tapis, au repos', 'en': 'Person lying at rest on a mat',
                          'es': 'Persona tumbada en reposo sobre una esterilla'},
    'main-sur-la-mousse': {'fr': 'Main posée sur une pierre couverte de mousse', 'en': 'Hand resting on a mossy stone',
                           'es': 'Mano apoyada en una piedra cubierta de musgo'},
    'visage-serein': {'fr': 'Visage serein aux yeux fermés', 'en': 'Serene face with closed eyes', 'es': 'Rostro sereno con los ojos cerrados'},
    'etirement-du-cote': {'fr': 'Femme assise qui étire un bras au-dessus de la tête', 'en': 'Seated woman stretching one arm overhead',
                          'es': 'Mujer sentada que estira un brazo por encima de la cabeza'},
    'mains-au-repos': {'fr': 'Mains ouvertes posées l’une dans l’autre', 'en': 'Open hands resting one in the other',
                       'es': 'Manos abiertas apoyadas una sobre la otra'},
    'mains-sur-le-coeur': {'fr': 'Femme souriante, les mains sur le cœur', 'en': 'Smiling woman with her hands on her heart',
                           'es': 'Mujer sonriente con las manos sobre el corazón'},
    'main-sur-le-ventre': {'fr': 'Homme assis, une main posée sur le ventre', 'en': 'Seated man with one hand on his belly',
                           'es': 'Hombre sentado con una mano sobre el vientre'},
    'empreintes-de-pas': {'fr': 'Empreintes de pieds gravées dans la pierre', 'en': 'Footprints carved into stone',
                          'es': 'Huellas de pies grabadas en la piedra'},
    'meditant-aureole': {'fr': 'Silhouette en méditation dans un halo doré', 'en': 'Meditating figure inside a golden halo',
                         'es': 'Figura en meditación dentro de un halo dorado'},
    'soleil-dore': {'fr': 'Soleil doré aux rayons ciselés', 'en': 'Golden sun with finely carved rays', 'es': 'Sol dorado de rayos cincelados'},
    'meditant-assis': {'fr': 'Homme assis en tailleur, les yeux fermés', 'en': 'Man sitting cross-legged with his eyes closed',
                       'es': 'Hombre sentado con las piernas cruzadas y los ojos cerrados'},
    'souffle-expire': {'fr': 'Homme qui expire lentement, les yeux fermés', 'en': 'Man breathing out slowly with his eyes closed',
                       'es': 'Hombre que exhala despacio con los ojos cerrados'},
    'homme-qui-marche': {'fr': 'Homme qui marche pieds nus dans l’herbe', 'en': 'Man walking barefoot through the grass',
                         'es': 'Hombre que camina descalzo sobre la hierba'},
    'front-pose-au-sol': {'fr': 'Posture de l’enfant, le front posé sur le tapis', 'en': 'Child’s pose with the forehead resting on the mat',
                          'es': 'Postura del niño con la frente apoyada en la esterilla'},
    'plume-sur-galet': {'fr': 'Plume blanche posée sur un galet', 'en': 'White feather resting on a pebble', 'es': 'Pluma blanca sobre un guijarro'},
}


def _lueur(k, cx, cy, rx, ry):
    return f'<ellipse class="ga-g" data-g="{k}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>'


def silhouette(defs='', dessous='', dedans='', dessus='', lueur=None):
    """La silhouette : sol, halo, corps peint (image) posé sur un fond uni de secours, zones (teinte + lueur) découpées par le
    contour, frontières en pointillés d'étoiles, trait doré. lueur(k, cx, cy, rx, ry) : balisage de la lueur d'une zone."""
    B = contour()
    src, x0, y0, wu, hu = CORPS
    zt = ''.join(f'<path class="ga-zt" data-z="{k}" d="{d}"/>' for k, d in ZONES.items())
    gs = ''.join((f'<g transform="rotate({a} {cx} {cy})">' if a else '') + (lueur or _lueur)(k, cx, cy, rx, ry) + ('</g>' if a else '')
                 for k, (cx, cy, rx, ry, a) in LUEURS.items())
    vu = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity="{o}"/>' for x, y, r, c, o in ETOILES_VU)
    vx, vy, vw, vh = CADRE
    return (f'<svg class="ga-svg" viewBox="{vx} {vy} {vw} {vh}" width="{vw}" height="{vh}" aria-hidden="true" focusable="false"><defs>'
            f'<clipPath id="ga-clip"><path d="{B}"/></clipPath>'
            '<linearGradient id="ga-or" x1="0" y1="0" x2=".55" y2="1"><stop offset="0" stop-color="#FFF3D4"/><stop offset=".4" stop-color="#EBCB8C"/><stop offset="1" stop-color="#A9844A"/></linearGradient>'
            '<linearGradient id="ga-chair" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c2556"/><stop offset=".6" stop-color="#1f1d48"/><stop offset="1" stop-color="#171840"/></linearGradient>'
            '<radialGradient id="ga-lum"><stop offset="0" stop-color="#FFF8E6" stop-opacity=".95"/><stop offset=".35" stop-color="#FFE0A6" stop-opacity=".6"/>'
            '<stop offset=".7" stop-color="#F0A97E" stop-opacity=".18"/><stop offset="1" stop-color="#C9A0FF" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="ga-sol-g"><stop offset="0" stop-color="#FFF1CF" stop-opacity=".95"/><stop offset=".32" stop-color="#F3D9A4" stop-opacity=".55"/>'
            '<stop offset=".68" stop-color="#A88CFF" stop-opacity=".16"/><stop offset="1" stop-color="#A88CFF" stop-opacity="0"/></radialGradient>'
            '<filter id="ga-flou" x="-40%" y="-20%" width="180%" height="140%"><feGaussianBlur stdDeviation="5"/></filter>'
            f'<pattern id="ga-vu" width="47" height="53" patternUnits="userSpaceOnUse"><rect width="47" height="53" fill="#FFE2AE" fill-opacity=".07"/>{vu}</pattern>'
            f'{defs}</defs>'
            '<ellipse class="ga-sol" cx="120" cy="488" rx="80" ry="8"/>'
            f'<path class="ga-dos" d="{DOS}" filter="url(#ga-flou)"/><path class="ga-halo" d="{B}" filter="url(#ga-flou)"/>{dessous}'
            f'<path class="ga-corps" d="{B}"/><image class="ga-peint" href="{src}?v={empreinte(src)}" x="{x0}" y="{y0}" width="{wu}" height="{hu}" preserveAspectRatio="none"/>'
            f'<g clip-path="url(#ga-clip)"><g class="ga-zs">{zt}</g>{dedans}<g class="ga-gs">{gs}</g></g>'
            f'<g class="ga-det">{"".join(f"<path d={chr(34)}{d}{chr(34)}/>" for d in DETAILS)}</g><path class="ga-trait" d="{B}"/>{dessus}</svg>')


# ───────────────────────────── icônes des commandes (24 × 24) ─────────────────────────────
# Glyphes d'or en relief sur les boutons sombres (ombre portée + dégradé), glyphe gravé dans l'or sur les boutons dorés.
FORMES = {
    'prec': ('<g stroke="none"><rect x="5" y="5" width="2.4" height="14" rx="1.2"/>'
             '<path d="M19 5.8v12.4a.8.8 0 0 1-1.2.7L9 12.7a.8.8 0 0 1 0-1.4l8.8-6.2a.8.8 0 0 1 1.2.7z"/></g>'),
    'suiv': ('<g stroke="none"><rect x="16.6" y="5" width="2.4" height="14" rx="1.2"/>'
             '<path d="M5 5.8v12.4a.8.8 0 0 0 1.2.7l8.8-6.2a.8.8 0 0 0 0-1.4L6.2 5.1A.8.8 0 0 0 5 5.8z"/></g>'),
    'rec': ('<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3" fill="none" stroke-width="1.9" stroke-linecap="round"/>'
            '<path d="M6.2 2.8v4.4h4.4" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
            '<text x="12" y="15.5" text-anchor="middle" font-size="7.8" font-weight="700" stroke="none" font-family="Avenir Next,Segoe UI,sans-serif">15</text>'),
    'av': ('<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3" fill="none" stroke-width="1.9" stroke-linecap="round"/>'
           '<path d="M17.8 2.8v4.4h-4.4" fill="none" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
           '<text x="12" y="15.5" text-anchor="middle" font-size="7.8" font-weight="700" stroke="none" font-family="Avenir Next,Segoe UI,sans-serif">15</text>'),
}
LECTURE = 'M8 5.6v12.8a1 1 0 0 0 1.5.9l10-6.4a1 1 0 0 0 0-1.7l-10-6.4A1 1 0 0 0 8 5.6z'
PAUSE = '<rect x="6.5" y="5" width="4" height="14" rx="1.2"/><rect x="13.5" y="5" width="4" height="14" rx="1.2"/>'


def _deg(i, stops):
    return (f'<linearGradient id="{i}" x1="0" y1="0" x2=".35" y2="1">'
            + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + '</linearGradient>')


def ico(k, sfx=''):
    """Icône d'une commande ; sfx rend les identifiants uniques quand la même icône paraît deux fois."""
    i = f'ga-i-{k}{sfx}'
    if k == 'lire':   # gravé : creux sombre, arête claire en dessous
        tri, bar = f'<path d="{LECTURE}"/>', PAUSE
        return (f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs>{_deg(i, [(0, "#4a3214"), (1, "#1f1507")])}</defs>'
                f'<g class="l"><g fill="#FFF6DC" fill-opacity=".6" transform="translate(0 .8)">{tri}</g><g fill="url(#{i})">{tri}</g></g>'
                f'<g class="p"><g fill="#FFF6DC" fill-opacity=".6" transform="translate(0 .8)">{bar}</g><g fill="url(#{i})">{bar}</g></g></svg>')
    f = FORMES[k]
    return (f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs>{_deg(i, [(0, "#FFF6DE"), (.45, "#EFD39A"), (1, "#B3843F")])}</defs>'
            f'<g fill="#000" stroke="#000" opacity=".55" transform="translate(0 .9)">{f}</g>'
            f'<g fill="url(#{i})" stroke="url(#{i})">{f}</g></svg>')


# ───────────────────────────── styles communs du lecteur (.ga-) ─────────────────────────────
GA_CSS = """
.ga{--h:clamp(440px,86vh,800px);--sw:calc(var(--h) * .328);display:grid;grid-template-columns:var(--scw,calc(var(--sw) + 56px)) minmax(0,1fr);gap:22px 40px;align-items:start}
.ga-scene{position:relative;display:flex;align-items:center;justify-content:center;gap:14px;isolation:isolate;-webkit-tap-highlight-color:transparent}
.ga-scene::before{content:"";position:absolute;left:50%;top:50%;width:min(175%,560px);height:92%;transform:translate(-50%,-50%) scale(.96);z-index:-1;border-radius:50%;
 background:radial-gradient(closest-side,rgba(255,214,150,.2),rgba(255,214,150,.06) 46%,rgba(255,214,150,0) 72%),
 radial-gradient(closest-side at 36% 38%,rgba(150,118,255,.22),rgba(150,118,255,0) 72%),
 radial-gradient(closest-side at 66% 66%,rgba(70,190,220,.14),rgba(70,190,220,0) 70%),
 radial-gradient(closest-side at 62% 28%,rgba(255,140,190,.1),rgba(255,140,190,0) 70%);
 opacity:.8;animation:ga-aura 14s ease-in-out infinite}
.ga[data-etat=lecture] .ga-scene::before{animation-duration:10s}
@keyframes ga-aura{0%,100%{transform:translate(-50%,-50%) scale(.95);opacity:.72}50%{transform:translate(-50%,-50%) scale(1.03);opacity:1}}
.ga-scene::after{content:"";position:absolute;inset:1% -30%;z-index:-1;pointer-events:none;opacity:.85;
 background-image:radial-gradient(circle at 31% 63%,rgba(226,220,255,0.85) 0,rgba(226,220,255,0) 1.4px),
 radial-gradient(circle at 96% 13%,rgba(226,220,255,0.55) 0,rgba(226,220,255,0) 1.7px),
 radial-gradient(circle at 6% 28%,rgba(226,220,255,0.85) 0,rgba(226,220,255,0) 1px),
 radial-gradient(circle at 28% 47%,rgba(255,246,220,0.7) 0,rgba(255,246,220,0) 1px),
 radial-gradient(circle at 82% 15%,rgba(255,236,200,0.85) 0,rgba(255,236,200,0) 1.7px),
 radial-gradient(circle at 21% 92%,rgba(255,246,220,0.85) 0,rgba(255,246,220,0) 1.7px),
 radial-gradient(circle at 7% 65%,rgba(255,246,220,0.7) 0,rgba(255,246,220,0) 1.4px),
 radial-gradient(circle at 26% 74%,rgba(226,220,255,0.7) 0,rgba(226,220,255,0) 1px),
 radial-gradient(circle at 84% 64%,rgba(255,236,200,0.95) 0,rgba(255,236,200,0) 1.7px),
 radial-gradient(circle at 73% 70%,rgba(255,236,200,0.7) 0,rgba(255,236,200,0) 1px),
 radial-gradient(circle at 23% 30%,rgba(255,236,200,0.55) 0,rgba(255,236,200,0) 1px),
 radial-gradient(circle at 6% 17%,rgba(255,246,220,0.7) 0,rgba(255,246,220,0) 1px),
 radial-gradient(circle at 92% 67%,rgba(255,236,200,0.55) 0,rgba(255,236,200,0) 1.2px),
 radial-gradient(circle at 24% 6%,rgba(255,236,200,0.7) 0,rgba(255,236,200,0) 1.2px),
 radial-gradient(circle at 86% 39%,rgba(255,246,220,0.95) 0,rgba(255,246,220,0) 1px),
 radial-gradient(circle at 68% 54%,rgba(226,220,255,0.7) 0,rgba(226,220,255,0) 1.7px),
 radial-gradient(circle at 19% 73%,rgba(255,236,200,0.85) 0,rgba(255,236,200,0) 1px),
 radial-gradient(circle at 8% 65%,rgba(255,236,200,0.85) 0,rgba(255,236,200,0) 1px),
 radial-gradient(circle at 83% 81%,rgba(226,220,255,0.7) 0,rgba(226,220,255,0) 1.2px),
 radial-gradient(circle at 25% 79%,rgba(255,246,220,0.7) 0,rgba(255,246,220,0) 1px),
 radial-gradient(circle at 65% 28%,rgba(255,246,220,0.7) 0,rgba(255,246,220,0) 1px),
 radial-gradient(circle at 70% 41%,rgba(255,246,220,0.55) 0,rgba(255,246,220,0) 1.4px);
 -webkit-mask-image:radial-gradient(closest-side,#000 58%,transparent);mask-image:radial-gradient(closest-side,#000 58%,transparent)}
.ga-svg{display:block;flex:0 1 auto;min-width:0;height:var(--h);width:var(--sw);max-width:100%;overflow:visible}
.ga-corps{fill:url(#ga-chair)}
.ga-peint{pointer-events:none}
.ga-halo{fill:none;stroke:#E2C285;stroke-width:5;opacity:.2;transition:opacity 1.2s}
.ga-trait{fill:none;stroke:url(#ga-or);stroke-width:1.15;stroke-linejoin:round;pointer-events:none;opacity:.95}
.ga-det{fill:none;stroke:#FFF1CF;stroke-width:1.05;stroke-linecap:round;stroke-dasharray:0 3.4;opacity:.36;pointer-events:none}
.ga-zt{fill:#FFE2AE;fill-opacity:0;cursor:pointer;transition:fill-opacity .9s ease,fill .9s ease}
.ga-zt:hover{fill-opacity:.1}
.ga-zt.vu{fill:url(#ga-vu);fill-opacity:1}
.ga-zt.on{fill:#FFE2AE;fill-opacity:.18}
.ga-gs{pointer-events:none}
.ga-g{fill:url(#ga-lum);opacity:0;transform-box:fill-box;transform-origin:center;transition:opacity 1.1s ease,transform 1.5s cubic-bezier(.3,.7,.3,1)}
.ga-g.on{opacity:1}
.ga[data-etat=pause] .ga-gs{opacity:.6}
.ga-sol{fill:url(#ga-sol-g);opacity:.42;transition:opacity 1.2s}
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
.ga-bas{display:contents}
.ga-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.ga-cmd .ot-btn{min-width:230px}
.ga-cmd .ot-btn svg{width:22px;height:22px}
.ga-go .p{display:none}
.ga-ctl{display:flex;align-items:center;justify-content:center;gap:10px}
.ga-b{flex:none;display:inline-flex;align-items:center;justify-content:center;width:46px;height:46px;padding:0;border-radius:50%;border:1px solid rgba(226,194,133,.36);
 background:radial-gradient(circle at 50% 16%,rgba(255,236,190,.15),rgba(255,236,190,0) 58%),radial-gradient(circle,rgba(30,26,56,.92),rgba(12,11,26,.94) 76%);
 box-shadow:inset 0 1px 0 rgba(255,240,210,.16),inset 0 -2px 6px rgba(0,0,0,.45),0 6px 14px -8px rgba(0,0,0,.85);color:var(--ink);cursor:pointer;
 transition:border-color .2s,box-shadow .2s,transform .2s}
.ga-b:hover{border-color:var(--gold);box-shadow:inset 0 1px 0 rgba(255,240,210,.2),inset 0 -2px 6px rgba(0,0,0,.45),0 0 18px -4px rgba(226,194,133,.6)}
.ga-b:active{transform:translateY(1px)}
.ga-b svg{width:24px;height:24px}
.ga-b.ga-play{width:68px;height:68px;border:0;
 background:radial-gradient(circle at 36% 28%,#FFF5DA 0,#F3D798 20%,#D9B067 48%,#AE8443 76%,#8C6631 100%);
 box-shadow:inset 0 2px 3px rgba(255,251,238,.65),inset 0 -5px 10px rgba(92,60,18,.45),0 0 0 1px rgba(255,236,190,.4),0 14px 32px -12px rgba(212,175,106,.9),0 0 34px -10px rgba(255,214,150,.55)}
.ga-b.ga-play:hover{filter:brightness(1.06)}
.ga-play svg{width:31px;height:31px}
.ga-play .p,.ga[data-etat=lecture] .ga-play .l{display:none}.ga[data-etat=lecture] .ga-play .p{display:inline}
.ga-prog{display:grid;gap:2px}
.ga-piste{position:relative;height:32px}
.ga-rail{position:absolute;left:0;right:0;top:14px;height:4px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden}
.ga-rail i{position:absolute;inset:0;transform-origin:0 50%;transform:scaleX(0);background:linear-gradient(90deg,#9C7335,#E2C285 60%,#FFF1CF)}
.ga-tk{position:absolute;top:13px;width:3px;height:6px;margin-left:-1.5px;background:#141327;pointer-events:none}
.ga-pos{position:absolute;left:-9px;top:0;width:calc(100% + 18px);height:32px;margin:0;padding:0;background:transparent;-webkit-appearance:none;appearance:none;cursor:pointer}
.ga-pos::-webkit-slider-runnable-track{height:32px;background:transparent}
.ga-pos::-webkit-slider-thumb{-webkit-appearance:none;width:18px;height:18px;margin-top:7px;border-radius:50%;border:0;
 background:radial-gradient(circle at 36% 30%,#FFFBEF 0,#F5E1B4 30%,#D2A85E 70%,#9C7335 100%);box-shadow:0 0 0 1px rgba(255,240,205,.5),0 2px 10px rgba(0,0,0,.55),0 0 12px -2px rgba(243,217,164,.7)}
.ga-pos::-moz-range-track{background:transparent}
.ga-pos::-moz-range-thumb{width:16px;height:16px;border-radius:50%;border:0;background:radial-gradient(circle at 36% 30%,#FFFBEF 0,#F5E1B4 30%,#D2A85E 70%,#9C7335 100%);box-shadow:0 0 0 1px rgba(255,240,205,.5),0 2px 10px rgba(0,0,0,.55)}
.ga-pos:focus{outline:none}.ga-pos:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px;border-radius:10px}
.ga-tps{display:flex;justify-content:space-between;align-items:center;gap:10px;font:500 13px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim);font-variant-numeric:tabular-nums}
.ga-son{display:inline-flex;align-items:center;gap:7px;color:var(--gold);opacity:0;transition:opacity .3s}.ga-son.on{opacity:1}
.ga-son::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor;animation:ga-pouls 1.2s ease-in-out infinite}
@keyframes ga-pouls{50%{opacity:.25}}
.ga-err{margin:0;text-align:center;font-size:14.5px;line-height:1.5;color:#ffd0c4}
.ga-err button{margin-left:8px}
.ga-chs .ot-k{margin:0 0 9px}
/* deux par ligne ; seul sur la sienne quand son mot le plus long ne tient pas (texte agrandi, petit téléphone) */
.ga-chap{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px}
.ga-chap li{display:flex;flex:1 1 calc(50% - 3px);margin:0;padding:0}
.ga-chap button{position:relative;isolation:isolate;overflow:hidden;flex:1 1 auto;min-width:min-content;display:grid;grid-template-columns:30px minmax(min-content,1fr);grid-template-rows:auto auto;column-gap:10px;row-gap:2px;
 align-items:center;min-height:48px;padding:6px 12px 6px 8px;border-radius:12px;border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.02);color:var(--muted);
 font:500 14px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;text-align:left;cursor:pointer;transition:border-color .2s,color .2s,background .2s}
.ga-chap button::before{content:"";position:absolute;inset:0;z-index:-1;transform-origin:0 50%;transform:scaleX(var(--p,0));background:linear-gradient(90deg,rgba(var(--acc-rgb),.1),rgba(var(--acc-rgb),.2))}
.ga-chap button:hover{border-color:rgba(212,175,106,.55);color:var(--ink)}
.ga-ci{grid-column:1;grid-row:1/3;display:block;width:30px;height:30px;margin:0;filter:drop-shadow(0 2px 3px rgba(0,0,0,.6));transition:transform .35s cubic-bezier(.3,.7,.3,1),filter .35s}
.ga-chap button span{grid-column:2;grid-row:1;align-self:end;min-width:0}
.ga-chap b{grid-column:2;grid-row:2;align-self:start;font:600 11.5px/1 'Avenir Next','Segoe UI',sans-serif;color:var(--dim);font-variant-numeric:tabular-nums}
.ga-chap button:hover .ga-ci,.ga-chap [aria-current] .ga-ci{transform:scale(1.1)}
.ga-chap [aria-current] .ga-ci{filter:drop-shadow(0 2px 3px rgba(0,0,0,.6)) drop-shadow(0 0 7px rgba(243,217,164,.55))}
.ga-chap .fait{color:var(--ink)}.ga-chap .fait b{color:rgb(var(--acc-rgb))}
.ga-chap [aria-current]{border-color:var(--gold);color:#fff7e8;background:rgba(212,175,106,.06)}
.ga-chap [aria-current] b{color:var(--gold)}
/* 18-12 : la durée, sous le titre ; en séance, sur téléphone et tablette, elle rejoint les réglages (en bas) */
.ga-dur{border:0;margin:0;padding:0;min-width:0}
.ga-dur legend{padding:0;margin:0 0 8px}
.ga-dur .ot-seg label{min-width:70px;padding:0 10px}
@media(min-width:821px){.ga-pan .ga-tete{order:-2}.ga-pan .ga-dur{order:-1}}
@media(max-width:820px){.ga[data-etat=repos] .ga-dur{order:-1;justify-self:center;align-self:center}
 .ga[data-etat=repos] .ga-dur legend{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
 .ga[data-etat=repos] .ga-dur .ot-seg{justify-content:center}}
@media(max-width:600px){.ga[data-etat=repos] .ga-dur{order:-2}}
.ga-opts{display:grid;gap:12px;padding-top:14px;border-top:1px solid var(--line)}
.ga-opts fieldset{border:0;margin:0;padding:0;min-width:0}
.ga-opts legend{padding:0;margin:0 0 8px}
.ga-opts .ot-switch{text-align:left}
.ga-amb label{padding-left:6px}
.ga-amb label img{width:28px;height:28px;margin:0;border:0;border-radius:50%;object-fit:cover}
.ga-amb label img.ga-ai{border-radius:0;object-fit:contain;filter:drop-shadow(0 2px 3px rgba(0,0,0,.55))}
.ga-vol{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:13.5px;color:var(--muted)}
.ga-vol .ot-range{flex:1;max-width:220px}
.ga-fin{text-align:center;padding:4px 0;outline:none}
.ga[data-etat=fin] .ga-pan{opacity:0;transition:opacity 1.4s ease}
.ga-fin:not([hidden]){animation:ga-in .9s ease both}
.ga.ga-tout .ga-zt{fill-opacity:.1}.ga.ga-tout .ga-halo{opacity:.45}
.ga-fin .ot-h{font-size:clamp(27px,3.2vw,35px)}
.ga-fin .ga-cmd{margin:4px 0 0}
.ga-rap svg{flex:none;width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.ga-rap-p{max-width:32em;margin:10px auto 0;font-size:13.5px;line-height:1.5;color:var(--dim)}
.ga-rap-p:empty{display:none}
.ga-fin .ot-r-app{margin:20px 0 0;text-align:left}
.ga-fin .ot-r-t{text-align:left;margin-top:22px}
.ga-stats{display:flex;justify-content:center;margin:0 0 14px;padding:0;list-style:none}
.ga-stats li{display:inline-flex;align-items:center;gap:8px;font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(212,175,106,.42);
 background:linear-gradient(180deg,rgba(255,230,180,.12),rgba(212,175,106,.05));border-radius:99px;padding:6px 14px 6px 8px;font-variant-numeric:tabular-nums;box-shadow:0 0 18px -10px rgba(243,217,164,.6)}
.ga-stats li::before{content:"";flex:none;width:20px;height:20px;background:url(/assets/outils/bodyscan/lotus-dore-36.webp) center/contain no-repeat;filter:drop-shadow(0 1px 2px rgba(0,0,0,.55))}
.ga-veille .ga-scene,.ga-veille .ga-scene *,.ga-veille .ga-scene::before,.ga-veille .ga-scene::after{animation-play-state:paused!important}
.ga-voilee .ga-scene,.ga-voilee .ga-scene *,.ga-voilee .ga-scene::before,.ga-voilee .ga-scene::after{animation-play-state:paused!important}
.ga-sws{display:flex;flex-wrap:wrap;gap:0 22px}
.ga-voile{position:fixed;inset:0;z-index:2147482000;display:flex;align-items:flex-end;justify-content:center;padding:0 24px 18vh;background:#000;opacity:0;pointer-events:none;touch-action:none;transition:opacity .45s ease}
.ga-voile.on{opacity:1;pointer-events:auto;transition:opacity 2.5s ease}
.ga-voile.part{pointer-events:auto}
.ga-voile p{max-width:30em;margin:0;text-align:center;white-space:pre-line;font-size:15px;line-height:1.6;color:rgba(243,217,164,.5);transition:opacity 2.5s ease}
.ga-voile.vu p{opacity:0}
@media(min-width:821px) and (max-width:1023px){.ga{--h:clamp(440px,74vh,660px)}}
@media(max-width:820px){.ga{--h:clamp(460px,100vh - 240px,600px);grid-template-columns:minmax(0,1fr);gap:16px}
 .ga-pan{display:contents}.ga-tete{order:-1}.ga[data-etat=fin] .ga-pan>*{opacity:0;transition:opacity 1.4s ease}
 .ga-scene::before{width:min(118%,500px);height:90%}.ga-scene::after{inset:1% -4%}}
@supports(height:1svh){@media(max-width:820px){.ga{--h:clamp(460px,100svh - 240px,600px)}}}
/* téléphone (≤ 600 px, 11-12 au soir) : tout se voit sans chercher. La carte posée sous l'en-tête du site (ancre #outil, 80 px du haut),
   le corps prend toute la hauteur qui reste une fois comptés : marge de la carte 19, titre 48, écarts, nom de zone 24, sous-titre
   (3 lignes au plus), boutons de lecture et 6 px de marge (--hx). Au repos, le bouton de lancement passe juste sous le corps et la
   consigne dessous ; en séance, le sous-titre puis les boutons. */
@media(max-width:600px){.ga{--hx:383px;--h:clamp(380px,100vh - var(--hx),560px);display:flex;flex-direction:column;align-items:stretch;gap:12px}
 .ga-tete{order:-2}.ga-scene{order:-1;margin-top:-6px}.ga[data-etat=repos] .ga-cmd{order:-1}
 /* vrai iPhone, barres de Safari déployées (11-12 au soir) : au repos le lancement, en séance le sous-titre et la rangée de lecture
    (un seul bloc .ga-bas : rien ne masque le sous-titre) restent collés au bas de l'écran quand leur place est plus bas, et la
    reprennent quand on défile jusqu'à eux. .ga en flex et non en grille : un élément collant d'une grille reste prisonnier de sa case.
    Fonds sombres doux en ::before : ils débordent sans rien déplacer. */
 .ga-bas{display:flex;flex-direction:column;gap:12px}
 .ga-pan .ga-cmd,.ga:not([data-etat=repos]) .ga-bas{position:sticky;bottom:max(10px,env(safe-area-inset-bottom));z-index:3}
 .ga-pan .ga-cmd::before,.ga-ctl::before{content:'';position:absolute;z-index:-1;inset:-6px;border-radius:34px;pointer-events:none;
  background:rgba(12,11,28,.66);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);box-shadow:0 10px 26px -12px rgba(0,0,0,.9)}
 .ga-ctl{position:relative;isolation:isolate;align-self:center}.ga-ctl::before{inset:-6px -10px;border-radius:99px}
 .ga:not([data-etat=repos]) .ga-st{background:linear-gradient(180deg,rgba(26,23,52,.9),rgba(14,13,32,.93));-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}}
@media(min-width:421px) and (max-width:600px){.ga-pan .ga-cmd{align-self:center}}
@media(max-width:420px){.ga{--hx:371px}.ga-st{min-height:calc(3.9em + 20px)}}
@supports(height:1svh){@media(max-width:600px){.ga{--h:clamp(380px,100svh - var(--hx),560px)}}}
@media(max-width:420px){.ga-ctl{gap:7px}.ga-b{width:42px;height:42px}.ga-b.ga-play{width:62px;height:62px}.ga-chap button{grid-template-columns:26px minmax(min-content,1fr);column-gap:8px;padding:6px 8px 6px 7px;font-size:13.5px}
 .ga-ci{width:26px;height:26px}.ga-st{padding:10px 12px}.ga-cmd .ot-btn{min-width:0;width:100%}}
@media(prefers-reduced-motion:reduce){.ga-g,.ga-zt,.ga-st span,.ga-halo,.ga-ci{transition:none!important}.ga-st.neuf span,.ga-son::before,.ga-scene::before{animation:none!important}}
"""


# ───────────────────────────── données communes ─────────────────────────────
def carte(cle, lang):
    """Découpage de la narration : {seance, duree, carte: [[t0, t1, texte, zone|groupe, phase?], …]}."""
    return json.load(open(os.path.join(RACINE, 'assets', 'outils', cle, f'carte-{lang}.json'), encoding='utf-8'))


def versions(cle, lang):
    """Les autres durées de la séance : [(minutes, carte)], dans l'ordre (18-12)."""
    out = []
    for m in (10, 15, 20):
        f = os.path.join(RACINE, 'assets', 'outils', cle, f'carte-{lang}-{m}.json')
        if os.path.exists(f): out.append((m, json.load(open(f, encoding='utf-8'))))
    return out


def duree_txt(s, o):
    s = int(round(s))
    return o['duree_f'].replace('{m}', str(s // 60)).replace('{s}', str(s % 60))


def horloge(s):
    s = int(round(s))
    return f'{s // 60}:{s % 60:02d}'


def img(c, dossier, nom, t, titre, cls):
    """Petite illustration de l'app (décor : cachée aux lecteurs d'écran, hors plan des images du site)."""
    b = f'/assets/outils/{dossier}/{nom}'
    return (f'<img class="{cls}" src="{b}-{t}.webp" srcset="{b}-{2 * t}.webp 2x" width="{t}" height="{t}" alt="{c.E(ALTS[nom][c.lang])}" '
            f'title="{c.E(titre)}" loading="lazy" decoding="async" aria-hidden="true" data-nosm>')


def chapitres_html(c, chap, images=None, dossier='bodyscan'):
    """Les chapitres (les étapes de la séance), chacun avec son illustration quand il en a une."""
    images = images or {}
    return ''.join(f'<li><button type="button" data-ch="{i}">'
                   + (img(c, dossier, images[k], 30, c.o['chap'][k], 'ga-ci') if k in images else '')
                   + f'<b>{horloge(t)}</b><span>{c.E(c.o["chap"][k])}</span></button></li>' for i, (t, k) in enumerate(chap))


def lecteur(c, cle, chap, duree, scene_plus='', defs='', dessous='', dedans='', dessus='', avant_scene='', images=None, lueur=None):
    """Gabarit HTML du lecteur guidé (état de départ : rien ne bouge au chargement). images : {chapitre: illustration}
    (assets/outils/<cle>/) ; lueur : balisage des lueurs de zone (voir silhouette)."""
    o, E = c.o, c.E
    src = f'{c.audio}/{c.lang}/{cle}.mp3'
    ticks = ''.join(f'<span class="ga-tk" style="left:{100 * t / duree:.2f}%"></span>' for t, _ in chap[1:])
    sons = ''.join(
        f'<input type="radio" name="ga-amb" id="ga-amb-{k}" value="{k}"' + (' checked' if k == 'aucun' else '') + f'><label for="ga-amb-{k}">'
        + (img(c, 'bodyscan', 'plume-sur-galet', 28, o['sons'][k], 'ga-ai') if k == 'aucun' else c.icone_son(k, o['sons'][k], 28))
        + f'{E(o["sons"][k])}</label>' for k in ['aucun'] + SONS)
    vs = versions(cle, c.lang)
    durees = '' if not vs else (
        f'<fieldset class="ga-dur"><legend class="ot-k">{E(o["duree_l"])}</legend><div class="ot-seg" role="radiogroup">'
        + ''.join(f'<input type="radio" name="ga-duree" id="ga-duree-{v}" value="{v}"' + (' checked' if not v else '') + f'><label for="ga-duree-{v}">{m} min</label>'
                  for v, m in sorted([(0, int(duree // 60))] + [(m, m) for m, _ in vs], key=lambda x: x[1])) + '</div></fieldset>')   # 18-12 : de la plus courte à la plus longue
    return (
        f'<div class="ga ga-{cle}" data-etat="repos" data-z="" data-ph="">'
        f'<div class="ga-scene">{avant_scene}{silhouette(defs, dessous, dedans, dessus, lueur)}{scene_plus}</div>'
        '<div class="ga-pan">'
        f'<div class="ga-tete"><p class="ot-k ga-k">{E(o["k_repos"].replace("{d}", duree_txt(duree, o)))}</p><p class="ga-titre">{E(o["t_repos"])}</p></div>'
        f'<div class="ga-bas"><p class="ga-st aide"><span>{E(o["intro"])}</span></p>'
        f'<div class="ga-ctl" hidden><button type="button" class="ga-b ga-prec" aria-label="{E(o["prec"])}">{ico("prec")}</button>'
        f'<button type="button" class="ga-b ga-rec" aria-label="{E(o["recul"])}">{ico("rec")}</button>'
        f'<button type="button" class="ga-b ga-play" aria-label="{E(o["pause"])}">{ico("lire")}</button>'
        f'<button type="button" class="ga-b ga-av" aria-label="{E(o["avance"])}">{ico("av")}</button>'
        f'<button type="button" class="ga-b ga-suiv" aria-label="{E(o["suiv"])}">{ico("suiv")}</button></div></div>'
        f'<div class="ga-cmd"><button type="button" class="ot-btn ga-go">{ico("lire", "-go")}<span>{E(o["commencer"])}</span></button>'
        f'<button type="button" class="ot-btn2 ga-zero" hidden>{E(o["debut"])}</button></div>'
        f'<p class="ga-err" role="alert" hidden><span>{E(o["erreur"])}</span><button type="button" class="ot-btn2 ga-encore-son">{E(o["reessayer"])}</button></p>'
        f'<div class="ga-prog"><div class="ga-piste"><div class="ga-rail"><i></i></div>{ticks}'
        f'<input class="ga-pos" type="range" min="0" max="{int(duree)}" step="1" value="0" aria-label="{E(o["position"])}"></div>'
        f'<div class="ga-tps"><span class="ga-t">0:00</span><span class="ga-son">{E(o["charge"])}</span><span class="ga-tt">{horloge(duree)}</span></div></div>'
        f'<div class="ga-chs"><p class="ot-k" id="ga-chs-t">{E(o["chapitres"])}</p><ol class="ga-chap" aria-labelledby="ga-chs-t">{chapitres_html(c, chap, images, cle)}</ol></div>'
        + durees + '<div class="ga-opts">'
        f'<div class="ga-sws"><button type="button" class="ot-switch ga-sst" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["soustitres"])}</button>'
        f'<button type="button" class="ot-switch ga-sombre" role="switch" aria-checked="false"><i aria-hidden="true"></i>{E(o["sombre"])}</button></div>'
        f'<fieldset><legend class="ot-k">{E(o["ambiance"])}</legend><div class="ot-seg ga-amb">{sons}</div>'
        f'<label class="ga-vol" hidden><span>{E(o["volume"])}</span><input class="ot-range ga-volr" type="range" min="0" max="100" value="{VOL}" style="--v:{VOL}%"></label></fieldset></div>'
        '</div>'
        f'<div class="ga-fin" tabindex="-1" hidden><p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h">{E(o["fin_t"])}</p>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><ul class="ga-stats"><li class="ga-n"></li></ul>'
        f'<div class="ga-cmd"><button type="button" class="ot-btn2 ga-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button>'
        f'<button type="button" class="ot-btn2 ga-rap">{CLOCHE}{E(o["rappel"])}</button></div>'
        '<p class="ga-rap-p" aria-live="polite"></p>'
        + c.bloc_app(o['fin_app'], 'fin')
        + f'<p class="ot-r-t">{E(o["seances_t"])}</p>' + c.seances(c.d['app']['seances'], c.d['app'].get('pourquoi')) + '</div>'
        '<span class="ot-sr ga-dire" role="status" aria-live="polite" aria-atomic="true"></span>'
        f'<audio class="ga-audio" preload="metadata" src="{src}"></audio></div>')


# « Me le rappeler chaque jour » (fin de séance) : une clochette dorée, dégradé propre à ce bouton
CLOCHE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="ga-cloche-or" cx="34%" cy="30%" r="78%">'
          '<stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#e3b96a"/><stop offset="1" stop-color="#7d551c"/></radialGradient></defs>'
          '<circle cx="12" cy="2.9" r="1.2" fill="#e3b96a"/><path d="M12 3.6c-3.3 0-5.6 2.5-5.6 5.9v3.4c0 1.2-.5 2.3-1.4 3.1l-.6.5'
          'c-.4.4-.1 1.1.4 1.1h14.4c.5 0 .8-.7.4-1.1l-.6-.5c-.9-.8-1.4-1.9-1.4-3.1V9.5c0-3.4-2.3-5.9-5.6-5.9z" fill="url(#ga-cloche-or)"/>'
          '<path d="M9.5 18.5a2.5 2.5 0 0 0 5 0z" fill="#a7783a"/>'
          '<ellipse cx="9.5" cy="8.6" rx="1.3" ry="2.7" fill="#fff" opacity=".38" transform="rotate(18 9.5 8.6)"/></svg>')


def donnees_lecteur(c, cle, C, chap, groupes, cible, plus_t=(), vs=()):
    """Réglages envoyés à guide-audio.js (MDO.D.ga) et libellés (MDO.D.t). vs : autres durées [(minutes, carte, chapitres, cible)]."""
    o = c.o
    # règle d'Edouard : jamais « … » à l'écran (la voix dit « Maintiens… » : le sous-titre affiche « Maintiens. ») ;
    # l'anglais écrit « Hold... » en trois points : même traitement (11-12 au soir)
    propre = lambda s: c.ty(re.sub(r'\s*(…|\.\.\.)\s*$', '.', s).replace('…', '.').replace('...', '.'))
    lignes = [[x[0], x[1], propre(x[2])] + x[3:] for x in C['carte']]
    autres, txt, rang = {}, [], {}                         # 18-12 : textes écrits une seule fois (les tours les répètent)
    for m, V, ch, ci in vs:
        assert [k for _, k in ch] == [k for _, k in chap], (cle, c.lang, m, 'étapes différentes')
        l = []
        for x in V['carte']:
            s = propre(x[2])
            if s not in rang: rang[s] = len(txt); txt.append(s)
            l.append([x[0], x[1], rang[s]] + x[3:])
        autres[str(m)] = {'src': f'{c.audio}/{c.lang}/{cle}-{m}.mp3', 'duree': V['duree'], 'k': o['k_repos'].replace('{d}', f'{m} min'),
                          'chap': [t0 for t0, _ in ch], 'cible': ci, 'l': l}
    t = {k: o[k] for k in ('commencer', 'reprendre', 'debut', 'lecture', 'pause', 'chapitre', 'sur', 'charge', 'dire_lecture', 'dire_pause',
                           'dire_chap', 'dire_fin', 'stats', 'rappel_ok', 'rappel_titre', 'rappel_desc', 'rappel_fichier', 'sombre_t', 'sombre_s') + tuple(plus_t)}
    return {'ga': {'cle': cle, 'titre': c.d['h1'], 'court': c.d.get('court') or c.d['h1'], 'src': f'{c.audio}/{c.lang}/{cle}.mp3', 'duree': C['duree'], 'carte': lignes,
                   'chap': [[t0, k, o['chap'][k]] for t0, k in chap], 'groupes': groupes, 'cible': cible, 'sons': SONS, 'vol': VOL,
                   **({'versions': autres, 'txt': txt} if autres else {})}, 't': t}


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


# les étapes de la séance, illustrées par les images de l'app (assets/outils/bodyscan/<nom>-30|60.webp)
IMAGES = {'installation': 'allonge-sur-tapis', 'appuis': 'main-sur-la-mousse', 'tete': 'visage-serein', 'cou': 'etirement-du-cote',
          'bras': 'mains-au-repos', 'poitrine': 'mains-sur-le-coeur', 'ventre': 'main-sur-le-ventre', 'jambes': 'empreintes-de-pas',
          'entier': 'meditant-aureole', 'retour': 'soleil-dore'}
# la lampe : halo chaud (or au cœur, rose puis violet au bord), nappe de lumière qui balaie la zone de haut en bas, quelques étincelles
BS_DEFS = ('<radialGradient id="bs-lampe-g"><stop offset="0" stop-color="#FFF9EA" stop-opacity=".95"/><stop offset=".22" stop-color="#FFE4B0" stop-opacity=".66"/>'
           '<stop offset=".5" stop-color="#F2B484" stop-opacity=".24"/><stop offset=".76" stop-color="#B9A6FF" stop-opacity=".09"/><stop offset="1" stop-color="#A08CFF" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="bs-balai-g"><stop offset="0" stop-color="#FFFBEF" stop-opacity=".85"/><stop offset=".45" stop-color="#FFE0A8" stop-opacity=".32"/>'
           '<stop offset="1" stop-color="#FFC890" stop-opacity="0"/></radialGradient>'
           '<linearGradient id="bs-vague-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3D9A4" stop-opacity="0"/><stop offset=".42" stop-color="#FFE6B8" stop-opacity=".42"/>'
           '<stop offset=".5" stop-color="#FFF6DE" stop-opacity=".7"/><stop offset=".62" stop-color="#D9C8FF" stop-opacity=".3"/><stop offset="1" stop-color="#C9B8FF" stop-opacity="0"/></linearGradient>'
           '<linearGradient id="bs-crete-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF8E6" stop-opacity="0"/><stop offset=".5" stop-color="#FFF8E6" stop-opacity=".42"/>'
           '<stop offset="1" stop-color="#FFF8E6" stop-opacity="0"/></linearGradient>')
_VAGUE = '<rect x="-20" y="-60" width="280" height="120" fill="url(#bs-vague-g)"/><rect x="-20" y="-4.5" width="280" height="9" fill="url(#bs-crete-g)"/>'
BS_DEDANS = (f'<g class="bs-flot">{_VAGUE}</g><g class="bs-vague">{_VAGUE}</g>'
             '<g class="bs-lampe"><circle r="40" fill="url(#bs-lampe-g)"/><g class="bs-balai"><ellipse rx="40" ry="5.5" fill="url(#bs-balai-g)"/></g>'
             '<g class="bs-eti"><circle cx="-13" cy="-9" r="1.1"/><circle cx="11" cy="-15" r=".8"/><circle cx="17" cy="6" r="1"/>'
             '<circle cx="-6" cy="14" r=".75"/><circle cx="3" cy="-3" r=".6"/></g></g>')
CSS = GA_CSS + """
.ga-bodyscan .ga-zt.on{fill:#FFE2AE;fill-opacity:.14}
.bs-lampe{opacity:0;pointer-events:none;transition:transform 2.2s cubic-bezier(.45,.05,.25,1),opacity 1.2s ease}
.bs-lampe.on{opacity:1}
.bs-balai{animation:bs-balaie 4.6s ease-in-out infinite alternate}
.bs-eti circle{fill:#FFF6DC;opacity:0;animation:bs-scint 3.4s ease-in-out infinite}
.bs-eti circle:nth-child(2){animation-delay:-1.1s}.bs-eti circle:nth-child(3){animation-delay:-2.3s}.bs-eti circle:nth-child(4){animation-delay:-.5s}
.bs-eti circle:nth-child(5){animation-delay:-1.7s}
.bs-lampe:not(.on) .bs-balai,.bs-lampe:not(.on) .bs-eti circle,.ga[data-etat=pause] .bs-balai,.ga[data-etat=pause] .bs-eti circle{animation-play-state:paused}
@keyframes bs-balaie{from{transform:translateY(-22px)}to{transform:translateY(22px)}}
@keyframes bs-scint{0%,100%{opacity:0}50%{opacity:.95}}
.bs-vague{opacity:0;pointer-events:none;transform:translateY(520px);transition:transform 2.8s cubic-bezier(.45,.05,.25,1),opacity 1.4s ease}
.bs-vague.on{opacity:1}
.bs-flot{opacity:0;pointer-events:none;transform:translateY(560px)}
.ga-bodyscan .ga-gs{display:none}
.ga[data-etat=repos] .bs-flot,.ga.ga-tout .bs-flot{animation:bs-monte 9s cubic-bezier(.45,.05,.55,.95) infinite}
.ga[data-etat=repos] .bs-flot{animation-duration:11s}
.ga[data-etat=pause] .bs-flot{animation-play-state:paused}
.ga-bodyscan.ga-tout .ga-zt{fill:#FFE2AE;fill-opacity:.1}
@keyframes bs-monte{0%{transform:translateY(560px);opacity:0}12%{opacity:.9}80%{opacity:.9}100%{transform:translateY(-70px);opacity:0}}
.ga-bodyscan .ga-scene{padding-bottom:24px}
.bs-zone{position:absolute;left:50%;bottom:0;display:inline-flex;align-items:center;gap:8px;max-width:calc(100% - 8px);margin:0;padding:7px 13px 7px 10px;border-radius:99px;white-space:nowrap;
 border:1px solid transparent;background:linear-gradient(rgba(17,15,34,.88),rgba(17,15,34,.88)) padding-box,
 linear-gradient(120deg,rgba(255,240,205,.9),rgba(196,156,86,.55) 45%,rgba(150,118,255,.5)) border-box;
 box-shadow:0 10px 22px -12px rgba(0,0,0,.85),0 0 20px -10px rgba(243,217,164,.55);
 font:600 12.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.03em;color:#fff7e8;opacity:0;transform:translate(-50%,5px);
 transition:opacity .6s,transform .6s;pointer-events:none}
.bs-zone.on{opacity:1;transform:translate(-50%,0)}
.bs-zone.on.sous{opacity:0;transform:translate(-50%,5px)}
.bs-zone i{flex:none;width:9px;height:9px;border-radius:50%;background:radial-gradient(circle at 35% 32%,#fff 0,#FFE9B8 30%,#E0B062 70%,#9C7335 100%);
 box-shadow:0 0 10px 1px rgba(243,217,164,.75)}
@media(prefers-reduced-motion:reduce){.bs-lampe,.bs-vague{transition:opacity .6s!important}.bs-flot,.bs-balai,.bs-eti circle{animation:none!important}}
"""


def widget(c):
    C = carte('bodyscan', c.lang)
    return lecteur(c, 'bodyscan', chapitres(C), C['duree'], scene_plus='<p class="bs-zone" aria-hidden="true"><i></i><span></span></p>',
                   defs=BS_DEFS, dedans=BS_DEDANS, images=IMAGES)


def donnees(c):
    C = carte('bodyscan', c.lang)
    chap = chapitres(C)
    groupes = {k: [k] for k in BASE}
    groupes.update(COMPOSES)
    cible = {}
    for x in C['carte']:   # toucher une zone → la première phrase qui la nomme
        if x[3] in BASE and x[3] not in cible: cible[x[3]] = round(max(0, x[0] - 0.3), 2)
    vs = []
    for m, V in versions('bodyscan', c.lang):
        ci = {}
        for x in V['carte']:
            if x[3] in BASE and x[3] not in ci: ci[x[3]] = round(max(0, x[0] - 0.3), 2)
        vs.append((m, V, chapitres(V), ci))
    D = donnees_lecteur(c, 'bodyscan', C, chap, groupes, cible, vs=vs)
    D['bs'] = {'lampe': lampe(), 'vague': VAGUE, 'zones': c.o['zones']}
    return D


def ld(c):
    return audio_ld(c, 'bodyscan', carte('bodyscan', c.lang)['duree'])
