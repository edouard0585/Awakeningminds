# -*- coding: utf-8 -*-
"""Symboles spirituels (09-12-2026) : 6 questions sur ce que tu ressens (moteur parcours.js, mode « profil »), puis TON symbole
parmi 12, dessiné au trait doré qui se trace sous tes yeux, avec son sens, son origine, une intention pour la journée et des
séances de l'app. La page porte aussi une « bibliothèque des symboles » (les 12 dessins, sens et origine) dans l'article.
Script : assets/outils/symboles.js. Textes : _tools/outils/symboles_<langue>.json (clé « outil »).

Dessins au trait des 12 symboles, dans un carré 0..100.
Chaque symbole = liste de tracés dans l'ordre où ils se dessinent : (d, genre) avec genre
  'trait'  : un trait (épaisseur = variable CSS --syw de l'image),
  'trait*.7' / 'trait*.4' … : un trait plus fin (fraction de --syw, pour un pinceau qui s'effile),
  'point'  : un point plein (il apparaît à la fin du dessin).
Rien d'autre que des <path> : le script mesure leur longueur (getTotalLength) pour les dessiner trait après trait.
Utilisé par symboles.py (sprite <symbol>, bibliothèque, résultats)."""
import math
import re


def n(x):
    s = f'{x:.1f}'
    if s.endswith('.0'): s = s[:-2]
    return '0' if s == '-0' else s


def pt(p):
    return f'{n(p[0])} {n(p[1])}'


def cercle(cx, cy, r, depart=-90):
    """Cercle entier en deux arcs, commencé à l'angle « depart » (degrés, sens des aiguilles d'une montre)."""
    a = math.radians(depart)
    x0, y0 = cx + r * math.cos(a), cy + r * math.sin(a)
    x1, y1 = cx - r * math.cos(a), cy - r * math.sin(a)
    return f'M{n(x0)} {n(y0)}A{n(r)} {n(r)} 0 1 1 {n(x1)} {n(y1)}A{n(r)} {n(r)} 0 1 1 {n(x0)} {n(y0)}'


def point(cx, cy, r):
    return (f'M{n(cx - r)} {n(cy)}A{n(r)} {n(r)} 0 1 0 {n(cx + r)} {n(cy)}A{n(r)} {n(r)} 0 1 0 {n(cx - r)} {n(cy)}Z', 'point')


def lisse(pts):
    """Courbe douce passant par tous les points (Catmull-Rom → Bézier)."""
    d = f'M{pt(pts[0])}'
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{pt(c1)} {pt(c2)} {pt(p2)}'
    return d


def miroir(d):
    """Symétrique gauche-droite (x → 100 − x) d'un tracé en commandes absolues M L C Q S (sans arcs)."""
    out = []
    for cmd, args in re.findall(r'([MLCQSZ])([^MLCQSZ]*)', d):
        xs = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', args)]
        out.append(cmd + ' '.join(n(100 - v) if k % 2 == 0 else n(v) for k, v in enumerate(xs)))
    return ''.join(out)


def polaire(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


# ───────────────────────────── les douze symboles ─────────────────────────────
def lotus():
    centre = 'M50 69C39 57 38 35 50 17C62 35 61 57 50 69Z'
    inter = 'M49 68C36 65 27.5 51 28.5 31.5C38 37 46 48 49 68'
    exter = 'M48 69C33 70 19 62 12 47C25 46 39 54 48 69'
    return [(centre, 'trait'), (inter, 'trait'), (miroir(inter), 'trait'), (exter, 'trait'), (miroir(exter), 'trait'),
            ('M27 74C40 79.5 60 79.5 73 74', 'trait'), ('M21 85C35 81 65 81 79 85', 'trait*.7'), ('M33 91C43 88.5 57 88.5 67 91', 'trait*.5')]


def roue():
    t = [(cercle(50, 50, 31), 'trait'), (cercle(50, 50, 26.5), 'trait*.7'), (cercle(50, 50, 7), 'trait')]
    for k in range(8):
        a = -90 + 45 * k
        p, q = polaire(50, 50, 7, a), polaire(50, 50, 26.5, a)
        t.append((f'M{pt(p)}L{pt(q)}', 'trait'))
    for k in range(8):
        a = -90 + 45 * k
        p, q = polaire(50, 50, 31, a), polaire(50, 50, 38.5, a)
        c = polaire(50, 50, 41.8, a)
        t.append((f'M{pt(p)}L{pt(q)}', 'trait'))
        t.append((cercle(c[0], c[1], 3.3, a + 180), 'trait*.7'))
    t.append(point(50, 50, 2.3))
    return t


def noeud():
    """Nœud sans fin : treillis 3 × 3 tourné de 45°, boucles sur les côtés, deux oreilles (haut et bas), un seul trait fermé."""
    s = 14.6; a = 1.5 * s; k = 2 * s / 3; e = 1.8 * s
    seg = [  # (départ, contrôle 1, contrôle 2, arrivée) dans le repère du carré (u vers la droite, v vers le haut)
        ((-a, -s), None, None, (a, -s)),
        ((a, -s), (a + k, -s), (a + k, 0), (a, 0)),
        ((a, 0), None, None, (-a, 0)),
        ((-a, 0), (-a - k, 0), (-a - k, s), (-a, s)),
        ((-a, s), None, None, (a, s)),
        ((a, s), (a + e, s), (s, a + e), (s, a)),
        ((s, a), None, None, (s, -a)),
        ((s, -a), (s, -a - k), (0, -a - k), (0, -a)),
        ((0, -a), None, None, (0, a)),
        ((0, a), (0, a + k), (-s, a + k), (-s, a)),
        ((-s, a), None, None, (-s, -a)),
        ((-s, -a), (-s, -a - e), (-a - e, -s), (-a, -s)),
    ]
    r2 = math.sqrt(2)
    T = lambda p: (50 + (p[0] - p[1]) / r2, 50 - (p[0] + p[1]) / r2 + 0.5)
    d = f'M{pt(T(seg[0][0]))}'
    for p0, c1, c2, p1 in seg:
        d += f'L{pt(T(p1))}' if c1 is None else f'C{pt(T(c1))} {pt(T(c2))} {pt(T(p1))}'
    return [(d + 'Z', 'trait')]


def enso():
    def arc(a0, a1, dr=0.0, pas=8):
        pts = []
        a = a0
        while a <= a1 + 0.01:
            r = 31 + 1.1 * math.sin(math.radians(a * 2.3)) + dr
            pts.append(polaire(50, 51, r, a)); a += pas
        return lisse(pts)
    return [(arc(122, 392), 'trait*1.9'), (arc(392, 420, 0.3, 6), 'trait*1.25'), (arc(420, 442, 0.6, 5), 'trait*.7'),
            (arc(442, 452, 0.9, 5), 'trait*.35'), (arc(196, 300, 3.4, 10), 'trait*.3'), (arc(140, 170, -3, 10), 'trait*.25')]


def unalome():
    pts = []
    tmax = 2.5 * math.pi
    for i in range(0, 41):   # spirale : du centre vers l'extérieur, finit en haut en partant vers la droite
        th = tmax * i / 40
        r = 9.5 * th / tmax
        pts.append(polaire(47.2, 83, r, math.degrees(th) + 270 - math.degrees(tmax)))
    x0, y0 = pts[-1]
    c = 2.35; fin = 6.5 * math.pi
    for i in range(1, 91):   # trois boucles qui rapetissent
        t = fin * i / 90
        d = 10.5 - 6.8 * t / fin
        pts.append((x0 + d * math.sin(t), y0 - c * t + d * (math.cos(t) - 1)))
    xe, ye = pts[-1]
    pts.append((xe, ye - 4)); pts.append((xe, 21))
    return [(lisse(pts), 'trait'), point(xe, 15, 1.8), point(xe, 9.6, 1.5), point(xe, 4.8, 1.2)]


def om():
    return [('M22 33C28 23.5 45 24 45.5 34.5C46 43 37.5 48.5 29.5 49', 'trait'),
            ('M29.5 49C47 47.5 57.5 56 56 69C54.5 81 37 85.5 24.5 77', 'trait'),
            ('M46.5 54.5C58 45 73.5 48 75 61C76.5 73 66 81 59 76.5', 'trait'),
            ('M57 25.5C61.5 33.5 74.5 33.5 79 25.5', 'trait'), point(68, 16.5, 2.7)]


def mandala():
    t = [(cercle(50, 50, 4.2), 'trait')]
    def petales(nb, r0, r1, larg, decal):
        out = []
        for k in range(nb):
            a = decal + 360 * k / nb
            p0, p1 = polaire(50, 50, r0, a), polaire(50, 50, r1, a)
            m = (r0 + r1) / 2
            c1, c2 = polaire(50, 50, m, a - larg), polaire(50, 50, m, a + larg)
            out.append((f'M{pt(p0)}Q{pt(c1)} {pt(p1)}Q{pt(c2)} {pt(p0)}', 'trait*.7'))
        return out
    t += petales(8, 6, 19, 17, -90)
    t.append((cercle(50, 50, 21), 'trait'))
    t += petales(16, 21, 31, 9, -90 + 11.25)
    t.append((cercle(50, 50, 33), 'trait'))
    # bordure festonnée
    d = ''
    nb = 32
    for k in range(nb + 1):
        a = -90 + 360 * k / nb
        p = polaire(50, 50, 33, a)
        if k == 0: d = f'M{pt(p)}'
        else:
            cm = polaire(50, 50, 40.5, a - 180 / nb)
            d += f'Q{pt(cm)} {pt(p)}'
    t.append((d, 'trait*.7'))
    for k in range(16):
        c = polaire(50, 50, 43.6, -90 + 360 * k / 16 + 360 / 32)
        t.append(point(c[0], c[1], 0.9))
    t.append(point(50, 50, 1.6))
    return t


def arbre():
    R = 38
    t = [(cercle(50, 50, R, 90), 'trait'), ('M50 72C48.6 64 51.4 57 50 47', 'trait*1.7')]
    def sur(deg): return polaire(50, 50, R, deg)
    def courbe(p0, p1, bomb):
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy) or 1
        return f'M{pt(p0)}Q{n(mx - dy / L * bomb)} {n(my + dx / L * bomb)} {pt(p1)}'
    G, D, H = (38.5, 37), (61.5, 37), (50, 30)
    t += [(courbe((50, 49), G, -2.5), 'trait*1.25'), (courbe((50, 49), D, 2.5), 'trait*1.25'), ('M50 47L50 30', 'trait*1.15')]
    for deg, o in ((-172, G), (-154, G), (-136, G), (-112, H), (-90, H), (-68, H), (-44, D), (-26, D), (-8, D)):
        t.append((courbe(o, sur(deg), 3 if deg < -90 else (-3 if deg > -90 else 0)), 'trait*.75'))
    for deg in (36, 56, 74, 90, 106, 124, 144):   # racines : elles plongent puis s'écartent jusqu'au cercle
        q = sur(deg)
        t.append((f'M50 71Q{n(50 + (q[0] - 50) * .22)} {n(83 if deg != 90 else 80)} {pt(q)}', 'trait*.75'))
    for deg in (-163, -145, -124, -101, -79, -56, -35, -17):
        p = polaire(50, 50, R - 6.5, deg)
        t.append(point(p[0], p[1], 1.25))
    return t


def fleur():
    r = 11.6
    t = [(cercle(50, 50, r), 'trait*.7')]
    for k in range(6):
        c = polaire(50, 50, r, -90 + 60 * k)
        t.append((cercle(c[0], c[1], r, -90 + 60 * k + 180), 'trait*.7'))
    for k in range(6):
        c = polaire(50, 50, r * math.sqrt(3), -60 + 60 * k)
        t.append((cercle(c[0], c[1], r, -60 + 60 * k + 180), 'trait*.7'))
        c = polaire(50, 50, 2 * r, -90 + 60 * k)
        t.append((cercle(c[0], c[1], r, -90 + 60 * k + 180), 'trait*.7'))
    t.append((cercle(50, 50, 3 * r), 'trait'))
    t.append((cercle(50, 50, 3 * r + 2.6), 'trait*.5'))
    return t


def hamsa():
    gauche = ('M37 89L37 81C29.5 78.5 21.5 71.5 20.5 61C20 55.5 22.5 52 25.5 53.5C28.5 55 29.5 60.5 33.5 63L33.5 31'
              'C33.5 24.5 44.5 24.5 44.5 30C45 21.5 55 21.5 55.5 30')
    contour = gauche + 'C' + miroir('M44.5 24.5 33.5 24.5 33.5 31')[1:] + 'L' + miroir('M33.5 63')[1:] + 'C' + miroir(
        'M29.5 60.5 28.5 55 25.5 53.5C22.5 52 20 55.5 20.5 61C21.5 71.5 29.5 78.5 37 81L37 89')[1:] + 'C57 91.5 43 91.5 37 89Z'
    return [(contour, 'trait'), ('M44.5 30L44.5 45', 'trait*.5'), ('M55.5 30L55.5 45', 'trait*.5'),
            ('M38 62C43.5 54.5 56.5 54.5 62 62C56.5 69.5 43.5 69.5 38 62Z', 'trait'), (cercle(50, 62, 3.6), 'trait*.7'),
            point(50, 62, 1.3), point(50, 76, 1.1)]


def lune():
    c1, r1 = (46, 51), 30.0
    c2, r2 = (58.5, 44.5), 25.5
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    dd = math.hypot(dx, dy)
    a = (r1 * r1 - r2 * r2 + dd * dd) / (2 * dd)
    h = math.sqrt(r1 * r1 - a * a)
    mx, my = c1[0] + a * dx / dd, c1[1] + a * dy / dd
    pA = (mx + h * dy / dd, my - h * dx / dd)
    pB = (mx - h * dy / dd, my + h * dx / dd)
    d = f'M{pt(pA)}A{n(r1)} {n(r1)} 0 1 0 {pt(pB)}A{n(r2)} {n(r2)} 0 1 1 {pt(pA)}Z'
    def etoile(x, y, s):
        return (f'M{n(x)} {n(y - s)}Q{n(x)} {n(y)} {n(x + s)} {n(y)}Q{n(x)} {n(y)} {n(x)} {n(y + s)}'
                f'Q{n(x)} {n(y)} {n(x - s)} {n(y)}Q{n(x)} {n(y)} {n(x)} {n(y - s)}Z', 'trait*.5')
    return [(d, 'trait'), etoile(77, 30, 5.5), etoile(83, 55, 3.6), etoile(70, 72, 2.8), point(64, 21, 0.9)]


def triskele():
    t = []
    for k in range(3):
        phi = -90 + 120 * k
        C = polaire(50, 51, 19.5, phi)
        pts = []
        tours = 1.18
        for i in range(0, 61):
            f = i / 60
            ang = phi + 180 - 360 * tours * f      # on tourne autour du centre de la spirale
            r = 19.5 * (1 - f) ** 1.05 + 1.4 * f
            pts.append(polaire(C[0], C[1], r, ang))
        t.append((lisse(pts), 'trait'))
    t.append(point(50, 51, 1.6))
    return t


ORDRE = ['lotus', 'roue', 'noeud', 'enso', 'unalome', 'om', 'mandala', 'arbre', 'fleur', 'hamsa', 'lune', 'triskele']
DESSINS = {k: globals()[k]() for k in ORDRE}


def elements(cle):
    """Les <path> d'un symbole (pour un <symbol> ou une image), sans couleur : le trait suit la couleur du texte."""
    out = []
    for d, g in DESSINS[cle]:
        if g == 'point':
            out.append(f'<path d="{d}" fill="currentColor" stroke="none"/>')
        elif g == 'trait':
            out.append(f'<path d="{d}"/>')
        else:
            out.append(f'<path d="{d}" style="stroke-width:calc(var(--syw,2px) * {g.split("*")[1]})"/>')
    return ''.join(out)


# ───────────────────────────── l'outil ─────────────────────────────
JS = ['commun', 'symboles', 'parcours']
# Séances de l'app proposées avec chaque symbole (identifiants du catalogue, visibles dans les trois langues)
SEANCES = {
    'lotus': ['lieux02', 'buddhi07'], 'roue': ['lieux01', 'buddhi01'], 'noeud': ['cons06', 'tradi03'],
    'enso': ['tradi06', 'learnFirstSilence'], 'unalome': ['tradi01', 'appren05'], 'om': ['visual04', 'tradi02'],
    'mandala': ['3emeoe05', 'corpsc04'], 'arbre': ['chi03', 'croiss07'], 'fleur': ['corpsc04', 'corpsc02'],
    'hamsa': ['shaman03', '4minut01'], 'lune': ['corpsc03', 'lieux07'], 'triskele': ['lieux04', 'lieux05'],
}
# Questions (textes : outil.questions[i], dans le même ordre) : points donnés à chaque symbole par chaque réponse.
# Répartition vérifiée sur les 92 160 combinaisons de réponses : chaque symbole sort de 6,7 % à 9,9 % des fois.
QUESTIONS = [
    ('besoin', [{'om': 3, 'enso': 1}, {'triskele': 3, 'roue': 1}, {'hamsa': 3, 'mandala': 1}, {'unalome': 3, 'om': 1},
                {'noeud': 3, 'fleur': 1}, {'arbre': 3, 'mandala': 1}, {'lotus': 3, 'triskele': 1}, {'lune': 3, 'enso': 1}]),
    ('apaise', [{'enso': 3, 'om': 1}, {'arbre': 3, 'triskele': 1}, {'lune': 3, 'om': 1}, {'noeud': 3, 'hamsa': 1},
                {'fleur': 3, 'mandala': 1}, {'mandala': 3, 'roue': 1}, {'roue': 3, 'unalome': 1}, {'lotus': 3, 'enso': 1}]),
    ('image', [{'lotus': 3.2}, {'arbre': 3.2}, {'lune': 3.2}, {'hamsa': 3.2}, {'triskele': 3.2}, {'enso': 3.2}]),
    ('forme', [{'roue': 3.2}, {'noeud': 3.2}, {'unalome': 3.2}, {'mandala': 3.2}, {'fleur': 3.2}, {'om': 3.2}]),
    ('couleur', [{'roue': 2.5, 'om': 1}, {'lotus': 1.5, 'fleur': 1.5}, {'lune': 2, 'om': 1}, {'arbre': 2, 'triskele': 1},
                 {'noeud': 2, 'triskele': 1}, {'hamsa': 2.5, 'fleur': 1}, {'mandala': 2, 'unalome': 1}, {'enso': 2, 'unalome': 1}]),
    ('element', [{'arbre': 1.5, 'hamsa': 1.5, 'mandala': 1}, {'lotus': 1.5, 'lune': 1.5}, {'triskele': 2.5, 'roue': 1, 'unalome': 1},
                 {'fleur': 2, 'noeud': 1, 'enso': 1}, {'om': 2, 'unalome': 1.5, 'mandala': 1}]),
]
BIB = 'bibliotheque'   # id de la section d'article qui reçoit la bibliothèque des 12 symboles (jamais la 2e section : photo)

CSS = """
.sy-sprite{position:absolute;width:0;height:0;overflow:hidden}
.sy svg.sy-i,.sy-bib svg,.sy-pr svg{fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;stroke-width:var(--syw)}
.sy-scene{position:relative;width:min(100%,330px);aspect-ratio:1;margin:0 auto 10px;color:#E2C285}
.sy-scene::before{content:"";position:absolute;inset:9%;border-radius:50%;border:1px dashed rgba(212,175,106,.26)}
.sy-halo{position:absolute;inset:22%;border-radius:50%;background:radial-gradient(circle at 50% 45%,rgba(243,217,164,.26),rgba(212,175,106,.07) 55%,rgba(10,10,20,0) 72%);animation:sy-souffle 9s ease-in-out infinite}
.sy-ronde{list-style:none;margin:0;padding:0;position:absolute;inset:0;animation:sy-tour 150s linear infinite}
.sy-ronde li{position:absolute;left:50%;top:50%;width:12.5%;aspect-ratio:1;margin:-6.25%;transform:rotate(var(--a)) translateY(-332%) rotate(calc(-1 * var(--a)))}
.sy-ronde svg{display:block;width:100%;height:100%;--syw:4px;opacity:.62;animation:sy-tour 150s linear infinite reverse;filter:drop-shadow(0 0 3px rgba(243,217,164,.4));transition:opacity .8s,filter .8s}
.sy-ronde li.on svg{opacity:1;filter:drop-shadow(0 0 7px rgba(243,217,164,.95))}
.sy-coeur{position:absolute;inset:25%;width:50%;height:50%;--syw:1.7px;filter:drop-shadow(0 0 6px rgba(243,217,164,.55))}
@keyframes sy-tour{to{transform:rotate(360deg)}}
.sy-ronde li svg{transform-origin:50% 50%}
@keyframes sy-souffle{0%,100%{transform:scale(.9);opacity:.8}50%{transform:scale(1.06);opacity:1}}
.sy .ot-pc-intro .ot-h{font-size:clamp(27px,3.6vw,38px)}
.sy .ot-pc-q{position:relative;isolation:isolate}
.sy-fili{position:absolute;z-index:-1;right:-8px;top:34px;width:min(46%,250px);aspect-ratio:1;color:#E2C285;opacity:.13;pointer-events:none;--syw:1.4px;transition:opacity .6s}
.sy-fili.vide{opacity:0}
.sy-r{max-width:820px}
.sy-r-tete{display:grid;grid-template-columns:minmax(0,250px) minmax(0,1fr);gap:10px 30px;align-items:center}
.sy-r-img{position:relative;aspect-ratio:1;color:#E2C285}
.sy-r-img::before{content:"";position:absolute;inset:6%;border-radius:50%;background:radial-gradient(circle,rgba(243,217,164,.22),rgba(212,175,106,.05) 58%,rgba(10,10,20,0) 72%)}
.sy-r-img::after{content:"";position:absolute;inset:0;border-radius:50%;border:1px solid rgba(212,175,106,.28)}
.sy-grand{position:relative;display:block;width:100%;height:100%;--syw:1.5px;filter:drop-shadow(0 0 7px rgba(243,217,164,.5))}
.sy-r .ot-r-h{font-size:clamp(34px,4.4vw,48px)}
.sy-trad{font:600 12px/1.3 'Avenir Next',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--dim);margin:-4px 0 12px}
.sy-fiche{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:22px 0 0}
.sy-fiche>div{padding:16px 18px;border-radius:18px;border:1px solid var(--line);background:rgba(255,255,255,.025)}
.sy-fiche dt{font:600 11.5px/1.25 'Avenir Next',sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin:0 0 8px}
.sy-fiche dd{margin:0;font-size:15.5px;line-height:1.6;color:var(--ink)}
.sy-fiche .sy-int{border-color:rgba(212,175,106,.5);background:radial-gradient(120% 120% at 0% 0%,rgba(212,175,106,.14),rgba(212,175,106,.03) 70%)}
.sy-fiche .sy-int dd{font:500 clamp(20px,2.3vw,23px)/1.35 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sy-r .ot-pc-fin{justify-content:flex-start;margin:18px 0 0}
.sy-pr{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.sy-pr a{display:inline-flex;align-items:center;gap:10px;min-height:44px;padding:4px 16px 4px 6px;border-radius:99px;border:1px solid var(--line);color:var(--ink)!important;text-decoration:none;font-size:14.5px}
.sy-pr a:hover{border-color:var(--gold)}
.sy-pr svg{width:34px;height:34px;color:#E2C285;--syw:4.2px}
.sy-pr em{font-style:normal;color:var(--dim);font-size:13px}
.pl-art .sy-bib{list-style:none;padding:0;margin:20px 0 26px;display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:12px}
.pl-art .sy-bib li{position:relative;margin:0;padding:18px 18px 16px;border-radius:20px;border:1px solid var(--line);background:radial-gradient(90% 70% at 50% 0%,rgba(212,175,106,.09),rgba(255,255,255,.015) 70%);scroll-margin-top:90px}
.pl-art .sy-bib li:target{border-color:var(--gold);box-shadow:0 0 0 1px rgba(212,175,106,.4)}
.sy-bib svg{display:block;width:84px;height:84px;margin:0 0 10px;color:#E2C285;--syw:2.3px;filter:drop-shadow(0 0 4px rgba(243,217,164,.4))}
.pl-art .sy-bib h3{font:600 23px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;margin:0 0 4px}
.pl-art .sy-bib .sy-trad{margin:0 0 10px}
.pl-art .sy-bib p{font-size:15px;line-height:1.6;margin:0 0 8px}
.pl-art .sy-bib p b{color:var(--ink);font-weight:600}
@media(max-width:700px){.sy-r-tete{grid-template-columns:1fr;justify-items:center;text-align:center}.sy-r-img{width:min(68vw,240px)}
 .sy-fiche{grid-template-columns:1fr}.sy-r .ot-pc-fin{justify-content:center}.sy-fili{right:50%;transform:translateX(50%);top:70px;width:78%;opacity:.08}}
@media(max-width:420px){.sy-scene{width:min(100%,290px)}}
@media(prefers-reduced-motion:reduce){.sy-halo,.sy-ronde,.sy-ronde svg{animation:none}.sy-fili{transition:none}}
@media print{.sy-bib svg path{stroke-dashoffset:0!important;opacity:1!important}}
"""


def sprite():
    return ('<svg class="sy-sprite" aria-hidden="true" focusable="false"><defs>'
            + ''.join(f'<symbol id="sy-s-{k}" viewBox="0 0 100 100">{elements(k)}</symbol>' for k in ORDRE) + '</defs></svg>')


def image(cle, cls='sy-i', label=None):
    a = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true" focusable="false"'
    return f'<svg class="{cls}" viewBox="0 0 100 100" data-sy="{cle}"{a}><use href="#sy-s-{cle}"/></svg>'


def resultat(c, cle):
    o, E, ty = c.o, c.E, c.ty
    x = o['symboles'][cle]
    return (f'<div class="ot-r sy-r" data-sy="{cle}"><div class="sy-r-tete"><div class="sy-r-img">{image(cle, "sy-i sy-grand", E(x["titre"]))}</div>'
            f'<div><p class="ot-k">{E(o["eyebrow"])}</p><p class="ot-r-h"><em>{E(x["titre"])}</em></p><p class="sy-trad">{E(x["trad"])}</p>'
            f'<p class="ot-r-p">{c.R(x["sens"])}</p></div></div>'
            f'<dl class="sy-fiche"><div><dt>{E(o["origine_t"])}</dt><dd>{c.R(x["origine"])}</dd></div>'
            f'<div class="sy-int"><dt>{E(o["intention_t"])}</dt><dd>{E(x["intention"])}</dd></div></dl>'
            f'<div class="sy-proches" data-proches hidden><p class="ot-r-t">{E(o["proches_t"])}</p><ul class="sy-pr"></ul></div>'
            f'<p class="ot-r-t">{E(o["seances_t"])}</p>{c.seances(SEANCES[cle], dict(zip(SEANCES[cle], x.get("seances", []))))}'
            f'{c.bloc_app(o["app"])}</div>')


def bibliotheque(c):
    o, E = c.o, c.E
    cartes = ''.join(
        f'<li id="sy-{k}">{image(k, "sy-i", None)}<h3>{E(o["symboles"][k]["titre"])}</h3><p class="sy-trad">{E(o["symboles"][k]["trad"])}</p>'
        f'<p>{c.R(o["symboles"][k]["sens"])}</p><p><b>{E(o["origine_t"])}{" :" if c.lang == "fr" else ":"}</b> {c.R(o["symboles"][k]["origine"])}</p></li>'
        for k in ORDRE)
    return f'<ul class="sy-bib">{cartes}</ul>'


def widget(c):
    o, E = c.o, c.E
    # la bibliothèque des 12 symboles se pose dans la section d'article « bibliotheque » (avant ses paragraphes « p »)
    for i, x in enumerate(c.d.get('sections', [])):
        if x.get('id') == BIB and i != 1:
            x['_avant'] = (f'<p>{c.R(x["bib_intro"])}</p>' if x.get('bib_intro') else '') + bibliotheque(c)
    ronde = ''.join(f'<li style="--a:{round(360 * i / 12)}deg">{image(k)}</li>' for i, k in enumerate(ORDRE))
    scene = (f'<div class="sy-scene" aria-hidden="true"><span class="sy-halo"></span><ol class="sy-ronde">{ronde}</ol>'
             f'<svg class="sy-i sy-coeur" viewBox="0 0 100 100" data-sy="lotus"><use href="#sy-s-lotus"/></svg></div>')
    pc = c.parcours(o['intro_t'], o['intro_p'], o['go'], {k: resultat(c, k) for k in ORDRE}, o.get('meta', ()))
    marque = 'data-ecran="intro">'
    pc = pc.replace(marque, marque + scene, 1) if marque in pc else scene + pc
    return f'<div class="sy">{sprite()}{pc}</div>'


def donnees(c):
    o = c.o
    qs = []
    for (qid, pts), x in zip(QUESTIONS, o['questions']):
        qs.append({'id': qid, 'q': x['q'], **({'aide': x['aide']} if x.get('aide') else {}),
                   'options': [{'t': t, 'p': p} for t, p in zip(x['o'], pts)]})
    return {'parcours': {'mode': 'profil', 'questions': qs, 'profils': {k: {'nom': o['symboles'][k]['nom']} for k in ORDRE},
                         'partage': o['partage'], 'n_classement': 3},
            'symboles': {'ordre': ORDRE, 'titres': {k: o['symboles'][k]['titre'] for k in ORDRE}},
            't': {k: o[k] for k in ('voir_resultat', 'revoir') if k in o}}
