# -*- coding: utf-8 -*-
"""Minuteur en ligne avec gong (08-12-2026) : durée au choix (5 à 60 min, ou à la minute près), gong de fin et de début
(gong, gong grave ou bol chantant de l'app), rappel toutes les 5 ou 10 min, fond sonore de l'app (boucles de
assets/outils/sons/), 10 s pour s'installer. Réglages gardés dans le navigateur ; #10 dans l'adresse règle 10 minutes.
Script : assets/outils/minuteur.js. Textes : _tools/outils/minuteur_<langue>.json (clé « outil »).

11-12 au soir (Edouard : « pour le timer remplace par une montre comme celle-ci mais fais attention à où et comment tu
mets les chiffres et le texte sur la montre pour que cela soit joli et se voie bien ») : le cadran est sa montre à gousset
ancienne en bronze, dessinée aux crayons de couleur (assets/outils/minuteur/montre-gousset-{660,880}.webp). Ses aiguilles
peintes ont été effacées (rouages et cadran refaits à partir de l'image elle-même) et remplacées par de vraies aiguilles
d'acier bleui, dessinées ici comme les siennes (double anneau pour les heures, boule et olive pour les minutes) avec une
trotteuse fine ; son canon peint (canon-montre.webp) repasse par-dessus. Au repos, la montre marque 10 h 10 comme sur son
dessin ; au départ, les aiguilles reviennent à midi et la minuterie compte comme un chronographe : la grande aiguille
avance d'une minute par minute, le secteur doré translucide montre le temps qui reste jusqu'au repère doré de fin.
Le temps restant est gravé sur une plaque d'émail crème posée dans le couvercle ouvert, là où aucune aiguille ne passe.
Animation et sons : assets/outils/minuteur/montre.js. Travail, essais et captures : ~/Documents/outils-meditadream-0812/
travail/minuteur-montre/ (scripts/fabriquer.py refait l'image).

12-12-2026 : crédits des sons, obligation de la licence CC BY 4.0 des boucles « océan » (Luftrum) et « forêt »
(klankbeeld). Ils sont posés tout en bas des sections de l'article (section « credits », comme sur la page des sons
relaxants), à partir de la même liste (sons.CREDITS) : l'écran du minuteur ne change pas. Le gong et le gong grave
sont faits pour l'app (aucun son extérieur) ; le bol chantant vient de Monkay (Freesound 48325, CC0).

12-12-2026, ajouts en fin de séance seulement (l'écran de séance des vidéos ne change pas) : une pastille « 3 jours
d'affilée » à côté des deux autres dès 2 jours de suite, et « Me le rappeler chaque jour » à côté de « Partager » : un fichier
d'agenda fait dans le navigateur (assets/outils/rappel.js, rien n'est envoyé), rappel quotidien à l'heure où la séance a
commencé. Script : assets/outils/minuteur/suite.js (minuteur.js et montre.js ne changent pas)."""
import math

from sons import CREDITS, CC_BY, CC_0   # une seule liste des sources des boucles (_tools/outils_ui/sons.py)

SEANCES_THEME = ['learningBasics', 'worldMeditations', 'fourMin']   # 18-12 : le silence et l’attention (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'rappel', 'minuteur', 'minuteur/montre', 'minuteur/suite']
DUREES = [5, 10, 15, 20, 30, 45, 60]
DEFAUT = 10
GONGS = ['gong', 'bol', 'gong-grave']
# « Me le rappeler chaque jour » (fin de séance) : une clochette dorée, dégradé propre à ce bouton
CLOCHE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="mi-cloche-or" cx="34%" cy="30%" r="78%">'
          '<stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#e3b96a"/><stop offset="1" stop-color="#7d551c"/></radialGradient></defs>'
          '<circle cx="12" cy="2.9" r="1.2" fill="#e3b96a"/><path d="M12 3.6c-3.3 0-5.6 2.5-5.6 5.9v3.4c0 1.2-.5 2.3-1.4 3.1l-.6.5'
          'c-.4.4-.1 1.1.4 1.1h14.4c.5 0 .8-.7.4-1.1l-.6-.5c-.9-.8-1.4-1.9-1.4-3.1V9.5c0-3.4-2.3-5.9-5.6-5.9z" fill="url(#mi-cloche-or)"/>'
          '<path d="M9.5 18.5a2.5 2.5 0 0 0 5 0z" fill="#a7783a"/>'
          '<ellipse cx="9.5" cy="8.6" rx="1.3" ry="2.7" fill="#fff" opacity=".38" transform="rotate(18 9.5 8.6)"/></svg>')

RAPPELS = [0, 5, 10]
FONDS = ['aucun', 'pluie', 'ocean', 'foret', 'feu', 'bols']

IMG = '/assets/outils/minuteur/'
# Images de l'app (fichier, {langue: (texte alternatif, titre)}) : chaque langue écrite pour elle-même
ICONES_GONG = {
    'gong': ('gong-sur-portique', {
        'fr': ('Gong de bronze suspendu à un portique de bois sculpté', 'Gong de bronze'),
        'en': ('Bronze gong hanging from a carved wooden stand', 'Bronze gong'),
        'es': ('Gong de bronce colgado de un soporte de madera tallada', 'Gong de bronce')}),
    'bol': ('bol-chantant-bronze', {
        'fr': ('Bol chantant en bronze ciselé, posé sur un coussin rouge avec son maillet', 'Bol chantant tibétain'),
        'en': ('Engraved bronze singing bowl on a red cushion with its mallet', 'Tibetan singing bowl'),
        'es': ('Cuenco tibetano de bronce cincelado sobre un cojín rojo, con su mazo', 'Cuenco tibetano de bronce')}),
    'gong-grave': ('gong-grave-bronze-sombre', {
        'fr': ('Grand gong de bronze sombre suspendu à un cordon rouge', 'Gong grave en bronze sombre'),
        'en': ('Large dark bronze gong hanging from a red cord', 'Deep gong in dark bronze'),
        'es': ('Gran gong de bronce oscuro colgado de un cordón rojo', 'Gong grave de bronce oscuro')}),
}
SILENCE = ('plume-sur-galet', {
    'fr': ('Plume blanche posée sur un galet moussu', 'Silence, sans fond sonore'),
    'en': ('White feather resting on a mossy pebble', 'Silence, no background sound'),
    'es': ('Pluma blanca sobre un guijarro con musgo', 'Silencio, sin sonido de fondo')})
# le canon (centre des aiguilles) : décoratif pour les lecteurs d'écran (aria-hidden), mais décrit pour les moteurs d'images
CANON_TXT = {
    'fr': ('Centre doré des aiguilles de la montre à gousset', 'Aiguilles de la montre'),
    'en': ('Gold centre cap of the pocket watch hands', 'Pocket watch hands'),
    'es': ('Centro dorado de las agujas del reloj de bolsillo', 'Agujas del reloj')}
# la montre d'Edouard : texte alternatif et titre, chaque langue écrite pour elle-même
MONTRE = {
    'fr': ('Montre à gousset ancienne en bronze, couvercle gravé ouvert, cadran crème aux chiffres romains et rouages dorés',
           'Montre à gousset du minuteur'),
    'en': ('Antique bronze pocket watch with its engraved lid open, a cream dial with Roman numerals and golden gears',
           'Pocket watch meditation timer'),
    'es': ('Reloj de bolsillo antiguo de bronce con la tapa grabada abierta, esfera crema con números romanos y engranajes dorados',
           'Reloj de bolsillo del temporizador')}

# ───── géométrie de la montre (image recadrée 1196×1240 : x = x_origine − 36, y = y_origine + 2) ─────
# mesurée sur son dessin : centre du canon (pivot des aiguilles), ellipse de la minuterie (les 12 points des cinq minutes,
# moindres carrés) : P(θ) = CEN + U sin θ + V cos θ, θ = 0 à midi, sens des aiguilles d'une montre.
MW, MH = 1196, 1240
PIV = (540.5, 648.0)
CEN = (537.77, 659.22)
U = (264.48, 23.43)
V = (34.79, -277.75)
CANON = (504, 612, 72)
# bout de chaque aiguille, en fraction du rayon de la minuterie (1 = points des cinq minutes)
PORTEE = {'h': 0.655, 'm': 0.958, 's': 1.0}


def _longueur(s):
    x = CEN[0] + s * V[0] - PIV[0]; y = CEN[1] + s * V[1] - PIV[1]
    return math.hypot(x, y)


def _profil(pts):
    """Contour symétrique d'une aiguille dessinée pointe en haut, pivot en (0, 0) : pts = [(y, demi-largeur)] de la base
    vers la pointe ; la pointe est le dernier point (demi-largeur 0)."""
    d = [f'M{pts[0][1]:.2f} {pts[0][0]:.2f}']
    for y, w in pts[1:]: d.append(f'L{w:.2f} {y:.2f}')
    for y, w in reversed(pts[:-1]): d.append(f'L{-w:.2f} {y:.2f}')
    return ''.join(d) + 'Z'


def _bord(pts):
    """Filet de lumière le long du biseau gauche (acier poli)."""
    return 'M' + 'L'.join(f'{-max(w - 1.1, .2):.2f} {y:.2f}' for y, w in pts[1:-1])


def _anneau(cy, r0, r1):
    return (f'M{r1} {cy:.2f}a{r1} {r1} 0 1 0 {-2 * r1} 0a{r1} {r1} 0 1 0 {2 * r1} 0Z'
            f'M{r0} {cy:.2f}a{r0} {r0} 0 1 1 {-2 * r0} 0a{r0} {r0} 0 1 1 {2 * r0} 0Z')


def _disque(cy, r):
    return f'M{r} {cy:.2f}a{r} {r} 0 1 0 {-2 * r} 0a{r} {r} 0 1 0 {2 * r} 0Z'


def aiguilles():
    """Les trois aiguilles, comme celles de son dessin : heures à double anneau, minutes à boule et olive, trotteuse fine.
    Renvoie {cle: (corps, filets, ornements, demi-largeur, haut, bas, longueur)} en pixels de l'image."""
    Lh, Lm, Ls = _longueur(PORTEE['h']), _longueur(PORTEE['m']), _longueur(PORTEE['s'])
    f = Lm / 257.0
    m = [(12, 4.8), (-30, 4.3), (-56, 3.3), (-72, 3.1), (-176 * f, 2.4), (-184 * f, 5.0), (-190 * f, 6.3), (-196 * f, 5.0),
         (-203 * f, 2.3), (-211 * f, 3.6), (-221 * f, 3.3), (-238 * f, 1.8), (-Lm + 3.5, .55), (-Lm, 0)]
    m_orn = _disque(-63, 9.6)
    f = Lh / 173.0
    h = [(12, 5.4), (-30, 5.0), (-44, 4.3), (-58, 3.4), (-64, 3.3)]
    h_tete = [(-103 * f, 3.3), (-114 * f, 3.1)]
    h_pique = [(-136 * f, 3.8), (-142 * f, 4.9), (-150 * f, 4.3), (-161 * f, 2.4), (-Lh + 2.5, .5), (-Lh, 0)]
    h_orn = _disque(-50, 6.8) + _anneau(-84 * f, 13.0, 20.6) + _anneau(-125 * f, 6.9, 12.2)
    s = [(56, 1.5), (0, 2.0), (-40, 1.7), (-200, 1.15), (-Ls + 4, .45), (-Ls, 0)]
    s_orn = _anneau(60, 4.6, 8.2)
    corps_h = _profil(h + [(-64.5, 0)]) + _profil(h_tete) + _profil(h_pique)
    return {
        'h': (corps_h, _bord(h + [(-64.5, 0)]) + _bord(h_pique), h_orn, 25, Lh + 4, 16, Lh),
        'm': (_profil(m), _bord(m), m_orn, 14, Lm + 4, 16, Lm),
        's': (_profil(s), _bord(s), s_orn, 11, Ls + 4, 72, Ls),
    }


def _pc(v, tout):
    return f'{100 * v / tout:.3f}%'


def _svg_aiguille(cle, a, ombre=False):
    corps, filet, orn, hw, haut, bas, L = a
    box = (f'left:{_pc(PIV[0] - hw, MW)};top:{_pc(PIV[1] - haut, MH)};width:{_pc(2 * hw, MW)};height:{_pc(haut + bas, MH)};'
           f'transform-origin:50% {100 * haut / (haut + bas):.3f}%')
    vb = f'{-hw} {-haut:.2f} {2 * hw} {haut + bas:.2f}'
    if ombre:
        return (f'<svg class="mi-ao mi-ao-{cle}" viewBox="{vb}" style="{box}" aria-hidden="true" focusable="false">'
                f'<path d="{corps}{orn}" fill-rule="evenodd"/></svg>')
    return (f'<svg class="mi-a mi-a-{cle}" viewBox="{vb}" style="{box}" aria-hidden="true" focusable="false">'
            f'<path class="c" d="{corps}"/><path class="o" d="{orn}" fill-rule="evenodd"/>'
            f'<path class="f" d="{filet}"/></svg>')


def _defs():
    return ('<defs>'
            # acier bleui : biseau éclairé à gauche, bleu nuit au centre, presque noir à droite
            '<linearGradient id="mi-acier" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6d8cc8"/>'
            '<stop offset=".3" stop-color="#2d4b86"/><stop offset=".62" stop-color="#172a52"/><stop offset="1" stop-color="#0a1328"/></linearGradient>'
            '<radialGradient id="mi-acier2" cx=".34" cy=".3" r=".8"><stop offset="0" stop-color="#9db6e6"/>'
            '<stop offset=".35" stop-color="#2f4d88"/><stop offset=".8" stop-color="#14254a"/><stop offset="1" stop-color="#0a1328"/></radialGradient>'
            # secteur doré : plus dense vers la minuterie, transparent vers les rouages
            '<radialGradient id="mi-or" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1.04">'
            '<stop offset=".62" stop-color="#f2c76d" stop-opacity="0"/><stop offset=".8" stop-color="#eebf5e" stop-opacity=".30"/>'
            '<stop offset=".93" stop-color="#e6b04a" stop-opacity=".52"/><stop offset="1" stop-color="#f6d28a" stop-opacity=".62"/></radialGradient>'
            '<linearGradient id="mi-pip" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff2c8"/>'
            '<stop offset=".45" stop-color="#e3b862"/><stop offset="1" stop-color="#8a5f22"/></linearGradient>'
            '</defs>')


# Plaque du temps restant, posée au centre du couvercle ouvert (champ gravé : centre (356, 1062), demi-axes 318 × 100,
# incliné de 9,5°) : un médaillon d'émail crème serti d'or, là où aucune aiguille ne passe. Le temps y est gravé à l'encre
# (au moins 30 px sur un téléphone de 375 px) ; au-dessus, l'état en italique suit un arc parallèle au bord, et le nom du
# gong le remplace quelques secondes quand il sonne. Essais comparés (cadran, petit cadran, couvercle) : voir le dossier
# de travail, captures/essais/.
MED = (355.5, 1062.0, 9.5, 302.0, 85.0)            # centre, inclinaison, demi-axes de l'émail (sertissure : + 10 et + 9)
ARC_ETAT = (260.0, 34.0, 235.0)                    # arc de l'état : demi-axes de l'ellipse de base, demi-largeur utile
Y_ETAT, Y_TEMPS = -4.0, 60.0                       # décalage de l'arc de l'état, ligne de base du temps


def _arc_etat():
    a, b, w = ARC_ETAT
    y = -b * math.sqrt(1 - (w / a) ** 2) + Y_ETAT
    return f'M{-w:.1f} {y:.2f}A{a} {b} 0 0 1 {w:.1f} {y:.2f}'


def _plaque(o, E):
    mx, my, ma, rx, ry = MED
    return (f'<svg class="mi-plaque" viewBox="0 0 {MW} {MH}" focusable="false">'
            f'<defs><path id="mi-arc" d="{_arc_etat()}"/>'
            '<radialGradient id="mi-email" cx=".5" cy=".34" r=".74"><stop offset="0" stop-color="#fffaeb"/><stop offset=".5" stop-color="#f6e9c9"/>'
            '<stop offset=".86" stop-color="#e8d3a4"/><stop offset="1" stop-color="#d3b47a"/></radialGradient>'
            '<linearGradient id="mi-lunette" x1="0" y1="0" x2=".18" y2="1"><stop offset="0" stop-color="#fff0c2"/><stop offset=".28" stop-color="#dcb265"/>'
            '<stop offset=".62" stop-color="#9a6a2a"/><stop offset=".86" stop-color="#c79a4f"/><stop offset="1" stop-color="#f0cf88"/></linearGradient>'
            '<radialGradient id="mi-lueur-g"><stop offset=".55" stop-color="#ffe2a6" stop-opacity=".55"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>'
            '<filter id="mi-flou" x="-30%" y="-50%" width="160%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>'
            # grain de papier, comme le cadran dessiné aux crayons : bruit brun très léger, calculé une fois
            '<filter id="mi-grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".2 .24" numOctaves="2" seed="11"/>'
            '<feColorMatrix values="0 0 0 0 .45 0 0 0 0 .31 0 0 0 0 .14 0 0 0 -1.6 1.02"/><feComposite in2="SourceGraphic" operator="in"/></filter>'
            '<filter id="mi-grave" x="-4%" y="-10%" width="108%" height="130%"><feDropShadow dx="0" dy="2.4" stdDeviation=".25" flood-color="#fffdf4" flood-opacity=".9"/></filter>'
            '</defs>'
            f'<g class="mi-med" transform="translate({mx} {my}) rotate({ma})">'
            f'<ellipse class="mi-lueur" rx="{rx + 60}" ry="{ry + 44}"/>'
            f'<ellipse class="mi-med-ombre" cx="3" cy="8" rx="{rx + 10}" ry="{ry + 9}"/>'
            f'<ellipse class="mi-med-lunette" rx="{rx + 10}" ry="{ry + 9}"/>'
            f'<ellipse class="mi-med-filet" rx="{rx + 2.5}" ry="{ry + 2.5}"/>'
            f'<ellipse class="mi-med-email" rx="{rx}" ry="{ry}"/><ellipse class="mi-med-grain" rx="{rx}" ry="{ry}"/>'
            f'<ellipse class="mi-med-trait" rx="{rx - 8}" ry="{ry - 8}"/>'
            f'<text class="mi-ligne"><textPath href="#mi-arc" startOffset="50%" text-anchor="middle"><tspan class="mi-etat">{E(o["pret"])}</tspan></textPath></text>'
            '<text class="mi-ligne mi-ligne-son" aria-hidden="true"><textPath href="#mi-arc" startOffset="50%" text-anchor="middle"><tspan class="mi-son"></tspan></textPath></text>'
            f'<text class="mi-temps" y="{Y_TEMPS}" text-anchor="middle" filter="url(#mi-grave)" aria-hidden="true">{DEFAUT}:00</text></g>'
            '</svg>')


def scene(c):
    """La montre : image d'Edouard sans aiguilles, secteur doré, ombres, aiguilles, canon, ondes et plaque du couvercle."""
    o, E, lg = c.o, c.E, c.lang
    A = aiguilles()
    alt, titre = MONTRE[lg]
    mat = f'matrix({U[0]} {U[1]} {-V[0]} {-V[1]} {CEN[0]} {CEN[1]})'
    secteur = (f'<svg class="mi-secteur" viewBox="0 0 {MW} {MH}" aria-hidden="true" focusable="false">{_defs()}'
               f'<g transform="{mat}"><circle class="mi-sect" r=".835" pathLength="1000" stroke-dasharray="0 1000" transform="rotate(-90)"/>'
               '<circle class="mi-sect2" r=".957" pathLength="1000" stroke-dasharray="0 1000" transform="rotate(-90)"/>'
               '<g class="mi-repere" transform="rotate(60)"><path d="M0 -.962L.028 -1.044Q0 -1.032 -.028 -1.044Z"/></g></g></svg>')
    ombres = ''.join(_svg_aiguille(k, A[k], True) for k in ('h', 'm', 's'))
    mains = ''.join(_svg_aiguille(k, A[k]) for k in ('h', 'm', 's'))
    cx, cy, ct = CANON
    calt, ctit = CANON_TXT[lg]
    canon = (f'<img class="mi-canon" src="{IMG}canon-montre.webp" width="{ct}" height="{ct}" alt="{E(calt)}" title="{E(ctit)}" aria-hidden="true" decoding="async" data-nosm '
             f'style="left:{_pc(cx, MW)};top:{_pc(cy, MH)};width:{_pc(ct, MW)}">')
    # ondes du gong : ellipse de la minuterie (inclinée comme la montre)
    ru, rv = math.hypot(*U), math.hypot(*V)
    incl = math.degrees(math.atan2(V[0], -V[1]))
    pos = (f'left:{_pc(CEN[0] - ru, MW)};top:{_pc(CEN[1] - rv, MH)};width:{_pc(2 * ru, MW)};height:{_pc(2 * rv, MH)};'
           f'transform:rotate({incl:.2f}deg)')
    # ondes du gong, et lumière chaude qui s'ouvre sur le cadran au gong de fin
    ondes = f'<span class="mi-ondes" aria-hidden="true" style="{pos}"></span><span class="mi-aura" aria-hidden="true" style="{pos}"></span>'
    plaque = _plaque(o, E)
    return (f'<div class="mi-scene"><span class="mi-halo" aria-hidden="true"></span>'
            f'<img class="mi-montre" src="{IMG}montre-gousset-660.webp" srcset="{IMG}montre-gousset-660.webp 660w, {IMG}montre-gousset-880.webp 880w" '
            f'sizes="(max-width: 420px) calc(100vw - 56px), (max-width: 820px) min(92vw, 400px), 440px" width="{MW}" height="{MH}" '
            f'alt="{E(alt)}" title="{E(titre)}" decoding="async">'
            + secteur + plaque + f'<span class="mi-aig" aria-hidden="true">{ombres}{mains}</span>' + canon + ondes + '</div>')


CSS = """
.pl-art .mi-cred{list-style:none;padding:0;margin:14px 0;display:grid;gap:8px}
.pl-art .mi-cred li{margin:0;padding:10px 14px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.02);font-size:15px;line-height:1.55;overflow-wrap:anywhere}
.pl-art .mi-cred li::before{display:none}
.pl-art .mi-cred b{color:#fff7e8;font-weight:600}
.pl-art .mi-cred a{color:var(--gold)}
.mi{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:30px 40px;align-items:center}
.mi-g{display:flex;flex-direction:column;align-items:center;gap:16px;min-width:0}
.mi-scene{position:relative;width:min(100%,440px);aspect-ratio:1196/1240;isolation:isolate;margin:-6px 0 -2px;transition:width .9s ease}
.mi-montre{position:absolute;inset:0;width:100%;height:100%;margin:0;border:0;display:block;max-width:none;
 filter:drop-shadow(0 18px 22px rgba(0,0,0,.55)) drop-shadow(0 3px 5px rgba(0,0,0,.45))}
.mi-halo{position:absolute;left:8%;top:18%;width:74%;height:66%;border-radius:50%;pointer-events:none;z-index:-1;opacity:.75;
 background:radial-gradient(closest-side,rgba(255,214,150,.20),rgba(226,186,118,.08) 58%,rgba(10,10,20,0) 100%);transition:opacity 1.6s,transform 1.6s}
.mi[data-etat=cours] .mi-halo{animation:mi-respire 8s ease-in-out infinite}
@keyframes mi-respire{0%,100%{transform:scale(.94);opacity:.6}50%{transform:scale(1.04);opacity:1}}
.mi-secteur{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none;z-index:1}
.mi-sect{fill:none;stroke:url(#mi-or);stroke-width:.37;mix-blend-mode:multiply}
.mi-sect2{fill:none;stroke:#fff1c9;stroke-width:.011;opacity:.85;filter:drop-shadow(0 0 .006px #ffd98a)}
.mi-repere path{fill:url(#mi-pip);stroke:#5b3b12;stroke-width:.006;stroke-linejoin:round}
.mi-repere{transition:opacity .6s}
.mi[data-etat=fin] .mi-repere{opacity:0}
.mi-aig{position:absolute;inset:0;z-index:2;pointer-events:none}
.mi-aig svg{position:absolute;overflow:visible;will-change:transform}
.mi-ao{opacity:.5;filter:blur(1.1px);margin:.48% 0 0 .3%}.mi-ao-s{margin:.62% 0 0 .4%}
.mi-ao path{fill:#140a02}
.mi-a .c,.mi-a .o{fill:url(#mi-acier);stroke:#070d1c;stroke-width:1.1;stroke-linejoin:round}
.mi-a .o{fill:url(#mi-acier2)}
.mi-a .f{fill:none;stroke:#c3d4f4;stroke-width:1.05;stroke-linecap:round;opacity:.62}
.mi-a-s .c,.mi-a-s .o{stroke-width:.8}.mi-a-s .f{stroke-width:.7;opacity:.5}
.mi-canon{position:absolute;z-index:3;height:auto;margin:0;border:0;max-width:none;pointer-events:none}
.mi-ondes{position:absolute;z-index:2;pointer-events:none;border-radius:50%}
.mi-ondes i{position:absolute;inset:0;border-radius:50%;opacity:0;transform:scale(.1);will-change:transform,opacity;
 background:radial-gradient(closest-side,rgba(196,134,44,0) 60%,rgba(196,134,44,.2) 78%,rgba(160,100,26,.9) 91%,rgba(236,190,100,.55) 97%,rgba(196,134,44,0) 100%);
 animation:mi-onde var(--d,5s) cubic-bezier(.14,.62,.3,1) var(--r,0s) forwards}
@keyframes mi-onde{0%{opacity:0;transform:scale(.1)}8%{opacity:var(--o,.7)}55%{opacity:calc(var(--o,.7)*.4)}100%{opacity:0;transform:scale(var(--s,1.18))}}
.mi-ondes b{position:absolute;inset:6%;border-radius:50%;opacity:0;background:radial-gradient(circle,rgba(255,214,140,.38),rgba(255,204,120,.1) 50%,rgba(255,204,120,0) 70%);
 animation:mi-eclat 3.2s ease-out forwards}
@keyframes mi-eclat{0%{opacity:0;transform:scale(.7)}14%{opacity:1}100%{opacity:0;transform:scale(1.05)}}
.mi-aura{position:absolute;z-index:2;pointer-events:none;border-radius:50%;opacity:0;mix-blend-mode:screen;
 background:radial-gradient(closest-side,rgba(255,226,170,.5),rgba(255,208,134,.28) 46%,rgba(255,192,104,.1) 78%,rgba(255,192,104,0) 100%)}
.mi-scene.mi-fini .mi-aura{animation:mi-aura 6.5s cubic-bezier(.2,.7,.3,1) forwards}
@keyframes mi-aura{0%{opacity:0;scale:.82}14%{opacity:1}60%{opacity:.55}100%{opacity:0;scale:1.14}}
.mi.mi-hors .mi-halo,.mi.mi-hors .mi-ondes *,.mi.mi-hors .mi-aura{animation-play-state:paused}
/* médaillon d'émail crème serti dans le couvercle ouvert : le temps restant gravé à l'encre, l'état au-dessus */
.mi-plaque{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none;z-index:4}
.mi-med-ombre{fill:#120800;opacity:.5;filter:url(#mi-flou)}
.mi-med-grain{fill:#000;filter:url(#mi-grain);opacity:.32}
.mi-med-lunette{fill:url(#mi-lunette);stroke:#4a2f0c;stroke-width:2}
.mi-med-filet{fill:none;stroke:#5d3d13;stroke-width:3}
.mi-med-email{fill:url(#mi-email)}
.mi-med-trait{fill:none;stroke:#8a6430;stroke-width:1.6;opacity:.5}
.mi-lueur{fill:url(#mi-lueur-g);opacity:0;transition:opacity 2.4s ease}
.mi-ligne{font:italic 500 46px/1 'Cormorant Garamond',Georgia,serif;fill:#6b4416;letter-spacing:.02em;transition:opacity .6s}
.mi-ligne-son{opacity:0}
.mi-scene.mi-sonne .mi-ligne-son{opacity:1}.mi-scene.mi-sonne .mi-ligne:not(.mi-ligne-son){opacity:0}
.mi-temps{font:600 122px/1 'Cormorant Garamond','Cormorant Fallback',Georgia,serif;fill:#2c180a;font-variant-numeric:lining-nums tabular-nums;letter-spacing:.01em}
.mi-temps.mi-long{font-size:118px;letter-spacing:0}
.mi-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.mi-cmd .ot-btn{min-width:170px}
.mi-r{display:grid;gap:18px;min-width:0}
.mi-r fieldset{border:0;margin:0;padding:0;min-width:0}
.mi-r legend{padding:0;margin:0 0 9px}
.mi-r fieldset[disabled]{opacity:.45}
.mi-libre{display:inline-flex;align-items:center;gap:4px;margin-left:2px;border:1px solid rgba(255,255,255,.16);border-radius:99px;padding:2px}
.mi-libre button{width:38px;height:38px;border:0;border-radius:50%;color:#F3D9A4;font-size:20px;line-height:1;cursor:pointer;
 background:radial-gradient(circle at 40% 30%,rgba(255,236,196,.16),rgba(212,175,106,.05) 58%,rgba(0,0,0,.14));
 box-shadow:inset 0 0 0 1px rgba(212,175,106,.34),inset 0 1px 1px rgba(255,240,206,.18),inset 0 -2px 3px rgba(0,0,0,.35)}
.mi-libre button:hover{color:#fff7e8;background:radial-gradient(circle at 40% 30%,rgba(255,236,196,.28),rgba(212,175,106,.14) 58%,rgba(0,0,0,.1))}
.mi-libre output{min-width:64px;text-align:center;font:600 14.5px/1 'Avenir Next',sans-serif;color:#fff7e8;font-variant-numeric:tabular-nums}
.mi-gong label,.mi-fonds label{padding-left:6px}
.mi-gong label img,.mi-fonds label img{width:30px;height:30px;margin:0;border:0;flex:none}
.mi-gong label img,.mi-fonds label img.mi-ic{object-fit:contain;filter:drop-shadow(0 2px 3px rgba(0,0,0,.6))}
.mi-fonds label img:not(.mi-ic){border-radius:50%;object-fit:cover}
.mi-gong input:checked+label img,.mi-fonds input:checked+label img.mi-ic{filter:drop-shadow(0 2px 3px rgba(0,0,0,.6)) drop-shadow(0 0 6px rgba(243,217,164,.45))}
.mi-vol{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:13.5px;color:var(--muted)}
.mi-vol .ot-range{flex:1;max-width:220px}
.mi-opts{display:flex;flex-wrap:wrap;gap:4px 16px}
.mi-fin{text-align:center;padding:4px 0 0;outline:0}
.mi-fin .ot-h{font-size:clamp(28px,3.4vw,36px)}
.mi-stats{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.mi-stats li[hidden]{display:none}
.mi-agenda svg{flex:none;width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.mi-agenda-p{max-width:32em;margin:10px auto 0;font-size:13.5px;line-height:1.5;color:var(--dim)}
.mi-agenda-p:empty{display:none}
.mi-stats li{font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(212,175,106,.42);background:rgba(212,175,106,.08);border-radius:99px;padding:8px 13px;font-variant-numeric:tabular-nums}
.mi-fin .ot-r-app{max-width:640px;margin:16px auto 0;text-align:left}
.mi[data-etat=fin] .mi-r,.mi[data-etat=fin] .mi-g .mi-cmd{display:none}
/* fin de séance : la montre reste, une lumière chaude monte doucement autour d'elle et de la plaque */
.mi-scene.mi-fini .mi-halo{opacity:1;transform:scale(1.12);background:radial-gradient(closest-side,rgba(255,222,160,.34),rgba(236,196,120,.12) 60%,rgba(10,10,20,0) 100%)}
.mi-scene.mi-fini .mi-lueur{opacity:1}
@media(min-width:821px){.mi[data-etat=fin] .mi-fin{grid-column:2;grid-row:1}}
@media(max-width:820px){.mi{grid-template-columns:1fr;gap:22px}.mi-scene{width:min(100%,400px)}.mi-fin{grid-column:1}
 .mi[data-etat=fin] .mi-scene{width:min(78%,300px)}}
@media(max-width:420px){.mi-scene{width:calc(100% + 16px);margin:-8px -8px -2px}}
@media(prefers-reduced-motion:reduce){.mi[data-etat=cours] .mi-halo{animation:none}.mi-ondes,.mi-aura,.mi-a-s,.mi-ao-s{display:none}
 .mi-scene,.mi-halo,.mi-ligne,.mi-lueur,.mi-repere{transition:none}}
"""


def _img(c, nom, t, alt, titre, cls=''):
    E = c.E; b = IMG + nom
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{b}-{t}.webp" srcset="{b}-{t}.webp 1x, {b}-{2 * t}.webp 2x" '
            f'width="{t}" height="{t}" alt="{E(alt)}" title="{E(titre)}" loading="lazy" decoding="async" data-nosm>')


BOL = ('SingingBowl.wav', 'Monkay', 'Monkay/sounds/48325')   # gongs/bol.mp3 (CC0) ; gong et gong grave : faits pour l'app


def credits_html(c):
    """Crédits des sons (liens externes) pour la section « credits » de l'article. Océan et forêt : titre, auteur,
    source, licence et modification, comme le demande la licence CC BY 4.0."""
    o, E, L = c.o, c.E, c.lang
    lien = lambda h, t: f'<a href="{h}" rel="nofollow noopener" target="_blank">{E(t)}</a>'
    fs = lambda x: 'https://freesound.org/people/' + x + '/'
    dp = '\u00a0:' if L == 'fr' else ':'   # deux-points (insécable en français : ce texte ne passe pas par typo)
    lis = []
    for k in ('ocean', 'foret'):
        t, a, src, _ = CREDITS[k]
        lis.append(f'<li><b>{E(o["fonds"][k])}</b>{dp} {E(o["cred_ti"].format(t=t))} {E(o["cred_par"])} {E(a)}, '
                   f'{lien(fs(src), "Freesound")}, {lien(CC_BY[L], o["cred_by"])}. {E(o["cred_modif"])}</li>')
    zero = ', '.join(f'{E(o["fonds"][k])} ({lien(fs(CREDITS[k][2]), CREDITS[k][1])})' for k in ('pluie', 'feu', 'bols'))
    lis.append(f'<li><b>{E(o["cred_cc0_t"])}</b>{dp} {zero}, {lien(CC_0[L], o["cred_cc0"])}.</li>')
    lis.append(f'<li><b>{E(o["cred_cl_t"])}</b>{dp} {E(o["gongs"]["bol"])} ({lien(fs(BOL[2]), BOL[1])}, CC0). {E(o["cred_cl"])}</li>')
    return f'<p>{E(o["cred_p"])}</p><ul class="mi-cred">{"".join(lis)}</ul>'


def widget(c):
    o, E, lg = c.o, c.E, c.lang
    for x in c.d.get('sections', []):   # crédits des sons, en bas de l'article (voir l'en-tête du module)
        if x.get('id') == 'credits':
            x['_avant'] = credits_html(c)
    radios = lambda nom, vals, lab, sel, txt: ''.join(
        f'<input type="radio" name="mi-{nom}" id="mi-{nom}-{v}" value="{v}"' + (' checked' if v == sel else '')
        + f'><label for="mi-{nom}-{v}">{txt(v)}</label>' for v in vals)
    gong = lambda v: _img(c, ICONES_GONG[v][0], 30, *ICONES_GONG[v][1][lg]) + E(o['gongs'][v])
    fonds = ''.join(
        f'<input type="radio" name="mi-fond" id="mi-fond-{k}" value="{k}"' + (' checked' if k == 'aucun' else '') + f'><label for="mi-fond-{k}">'
        + (_img(c, SILENCE[0], 30, *SILENCE[1][lg], cls='mi-ic') if k == 'aucun' else c.icone_son(k, o['fonds'][k], 30))
        + f'{E(o["fonds"][k])}</label>' for k in FONDS)
    return (
        f'<div class="mi" data-etat="repos">'
        f'<div class="mi-g">' + scene(c) +
        f'<div class="mi-cmd"><button type="button" class="ot-btn mi-go">{E(o["demarrer"])}</button>'
        f'<button type="button" class="ot-btn2 mi-stop" hidden>{E(o["arreter"])}</button></div>'
        '<span class="ot-sr mi-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        f'<div class="mi-r">'
        f'<fieldset class="mi-f-duree"><legend class="ot-k">{E(o["duree"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('duree', DUREES, o['duree'], DEFAUT, lambda v: f'{v} {E(o["min"])}')
        + f'<span class="mi-libre"><button type="button" class="mi-moins" aria-label="{E(o["moins"])}">−</button>'
        f'<output class="mi-val" aria-live="polite">{DEFAUT} {E(o["min"])}</output>'
        f'<button type="button" class="mi-plus" aria-label="{E(o["plus"])}">+</button></span></div></fieldset>'
        f'<fieldset class="mi-f-gong"><legend class="ot-k">{E(o["gong"])}</legend><div class="ot-seg mi-gong">'
        + radios('gong', GONGS, o['gong'], GONGS[0], gong) + '</div></fieldset>'
        f'<fieldset class="mi-f-rappel"><legend class="ot-k">{E(o["rappel"])}</legend><div class="ot-seg">'
        + radios('rappel', RAPPELS, o['rappel'], 0, lambda v: E(o['rappels'][str(v)])) + '</div></fieldset>'
        f'<fieldset class="mi-f-fond"><legend class="ot-k">{E(o["fond"])}</legend><div class="ot-seg mi-fonds">{fonds}</div>'
        f'<label class="mi-vol" hidden><span>{E(o["volume"])}</span><input class="ot-range mi-volr" type="range" min="0" max="100" value="55" style="--v:55%"></label></fieldset>'
        f'<div class="mi-opts"><button type="button" class="ot-switch mi-debut" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["gong_debut"])}</button>'
        f'<button type="button" class="ot-switch mi-prep" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["preparation"])}</button></div>'
        '</div>'
        f'<div class="mi-fin" tabindex="-1" hidden>'
        f'<p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h">{E(o["fin_t"])}</p>'
        '<ul class="mi-stats"><li class="mi-s1"></li><li class="mi-s2"></li><li class="mi-s3" hidden></li></ul>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><div class="mi-cmd"><button type="button" class="ot-btn2 mi-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button>'
        f'<button type="button" class="ot-btn2 mi-agenda">{CLOCHE}{E(o["agenda"])}</button></div>'
        '<p class="mi-agenda-p" aria-live="polite"></p>'
        + c.bloc_app(o['fin_app'], 'fin') + '</div></div>')


def donnees(c):
    o = c.o
    A = aiguilles()
    return {'minuteur': {'durees': DUREES, 'defaut': DEFAUT, 'gongs': GONGS, 'fonds': FONDS[1:], 'prep': 10,
                         'montre': {'piv': list(PIV), 'c': list(CEN), 'u': list(U), 'v': list(V),
                                    'l': {k: round(A[k][6], 2) for k in A}, 'p': PORTEE}},
            't': {k: o[k] for k in ('pret', 'prepare', 'medite', 'pause', 'demarrer', 'reprendre', 'pauser', 'min', 'fin_t',
                                    'stats_seances', 'stats_minutes', 'dire_debut', 'dire_fin', 'dire_pause', 'fin_etat',
                                    'stats_suite', 'agenda_ok', 'agenda_titre', 'agenda_desc', 'agenda_fichier')}
                 | {'gong_' + g: o['gongs'][g] for g in GONGS}}
