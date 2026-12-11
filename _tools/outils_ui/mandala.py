# -*- coding: utf-8 -*-
"""Mandala animé (11-12-2026) : « mandala animé » (fr), « mandala meditation » (en), « mandala animado » (es).
Depuis le 11-12 au soir (demande d'Edouard, « comme si dessin avait été fait au crayon de couleur ») : le mandala est
dessiné à l'encre fine et colorié aux crayons de couleur, tout entier par le code (aucune image téléchargée).
Chaque graine tire un papier (blanc, crème, ou noir avec contours au stylo blanc) et un dessin : fleur à deux rangs au
cœur, gouttes et cœurs ou éventails, grands pétales ornés devant des triangles à bandes ou d'autres pétales, bande
sombre semée de points, bordure de pétales, spirales et points. Le crayon n'accroche que les bosses du papier (grain
visible) ; chaque forme a ses traits, une deuxième couleur fondue, un bord plus appuyé ; ce qui est devant cache ce
qui est derrière. Atelier : ~/Documents/outils-meditadream-0812/travail/mandala-ancien (module-crayon.js, assemble.py).
Avant (11-12 après-midi, gardé dans le script mais plus tiré) : une famille par graine, chacune avec son fond et ses
matières, anneau par anneau :
points en relief sur ardoise (gouttes tirées, plumes de points qui diminuent, perles nacrées, fil d'or),
aquarelle sur papier (lotus en couches lavées, traits d'encre, perles d'or), pierres et or sur velours marine
(cabochons polis turquoise, lapis, corail, jade, améthyste, cornaline, feuille d'or, perles de nacre),
sable coloré tibétain (poudre au grain visible, bords dispersés, palais à quatre portes, cernes de poudre blanche)
ou acrylique sur toile (pétales en couches, traces de pinceau, bords de points blancs, pierres serties).
Couleurs : un nuancier de 20 couleurs ; chacun en choisit de 1 à 10 (pastilles peintes dans la matière, aria-pressed,
compteur « 4/10 », gardées dans le navigateur) ; les 4 palettes multicolores remplissent la sélection d'un coup.
Le générateur et le dessin n'emploient que ces couleurs (le blanc des points et l'or sont des matières).
Quatre couronnes peintes une seule fois par graine tournent chacune à leur vitesse et respirent doucement.
Modes : méditatif (très lent), transe (spirale d'or et anneaux qui s'éloignent lentement, jamais de clignotement rapide),
dessin (kaléidoscope : chaque trait se répète en symétrie dans la matière choisie : points, perles, pierres, poudre,
or ou pinceau ; effacer, annuler). « Nouveau mandala » tire une graine d'une autre famille (lien partageable
#m=<graine>.<palette>.<couleurs>) ; l'image PNG (2048 px) n'est créée que sur demande et garde les matières.
Vitesse du mouvement ×0,5 à ×4 (gardée dans le navigateur, cachée en mouvement réduit).
Minuterie 3, 5 ou 10 min avec bols, monocorde ou aum en boucle (MDO.boucle) ; plein écran ; mouvement réduit : image fixe.
Script : assets/outils/mandala/mandala-peint.js (l'ancien assets/outils/mandala.js n'est plus chargé).
Textes : _tools/outils/mandala_<langue>.json (clé « outil ») ; les libellés ajoutés le 11-12 (vitesse, images,
couleurs, palettes, matières) sont ici."""

JS = ['commun', 'mandala/mandala-peint']
MODES = ['meditatif', 'transe', 'dessin']
# le nuancier : 20 couleurs peintes ; chacun en choisit de 1 à 10 (leurs noms, écrits ici pour chaque langue)
NUANCIER = [
    ('vermillon', [222, 52, 44], {'fr': 'Vermillon', 'en': 'Vermilion', 'es': 'Bermellón'}),
    ('corail', [240, 112, 96], {'fr': 'Corail', 'en': 'Coral', 'es': 'Coral'}),
    ('orange', [246, 128, 30], {'fr': 'Orange', 'en': 'Orange', 'es': 'Naranja'}),
    ('safran', [250, 176, 32], {'fr': 'Safran', 'en': 'Saffron', 'es': 'Azafrán'}),
    ('jaune', [246, 214, 60], {'fr': 'Jaune soleil', 'en': 'Sun yellow', 'es': 'Amarillo sol'}),
    ('tilleul', [150, 200, 70], {'fr': 'Vert tilleul', 'en': 'Lime green', 'es': 'Verde lima'}),
    ('emeraude', [30, 150, 90], {'fr': 'Émeraude', 'en': 'Emerald', 'es': 'Esmeralda'}),
    ('paon', [14, 108, 122], {'fr': 'Bleu paon', 'en': 'Peacock blue', 'es': 'Azul pavo real'}),
    ('turquoise', [34, 182, 178], {'fr': 'Turquoise', 'en': 'Turquoise', 'es': 'Turquesa'}),
    ('ciel', [110, 172, 232], {'fr': 'Bleu ciel', 'en': 'Sky blue', 'es': 'Azul cielo'}),
    ('roi', [42, 94, 204], {'fr': 'Bleu roi', 'en': 'Royal blue', 'es': 'Azul real'}),
    ('marine', [24, 38, 104], {'fr': 'Bleu marine', 'en': 'Navy blue', 'es': 'Azul marino'}),
    ('violet', [122, 72, 196], {'fr': 'Violet', 'en': 'Violet', 'es': 'Violeta'}),
    ('lavande', [176, 146, 228], {'fr': 'Lavande', 'en': 'Lavender', 'es': 'Lavanda'}),
    ('magenta', [210, 46, 140], {'fr': 'Magenta', 'en': 'Magenta', 'es': 'Magenta'}),
    ('rose', [240, 132, 172], {'fr': 'Rose', 'en': 'Pink', 'es': 'Rosa'}),
    ('bordeaux', [140, 26, 56], {'fr': 'Bordeaux', 'en': 'Burgundy', 'es': 'Burdeos'}),
    ('sienne', [170, 86, 42], {'fr': 'Terre de Sienne', 'en': 'Sienna', 'es': 'Siena'}),
    ('or', [214, 166, 72], {'fr': 'Or', 'en': 'Gold', 'es': 'Oro'}),
    ('ivoire', [244, 232, 206], {'fr': 'Ivoire', 'en': 'Ivory', 'es': 'Marfil'}),
]
NU = {k: c for k, c, _ in NUANCIER}
MAX_COUL = 10
# 4 palettes multicolores, points de départ du choix (8 à 10 couleurs du nuancier chacune), avec leur fond (velours),
# l'encre des contours et la lueur de l'interface. Les clés restent celles des liens #m=<graine>.<clé>.
PALETTES = {
    'or': {'coul': ['vermillon', 'corail', 'orange', 'turquoise', 'ciel', 'roi', 'marine', 'or', 'ivoire'],
           'fond': [[26, 30, 70], [8, 10, 24]], 'encre': [16, 18, 40], 'halo': [212, 175, 106]},
    'aurore': {'coul': ['vermillon', 'orange', 'safran', 'jaune', 'tilleul', 'emeraude', 'turquoise', 'roi', 'violet', 'magenta'],
               'fond': [[56, 20, 46], [16, 6, 14]], 'encre': [24, 14, 20], 'halo': [236, 128, 110]},
    'ocean': {'coul': ['safran', 'tilleul', 'emeraude', 'paon', 'turquoise', 'marine', 'magenta', 'ivoire'],
              'fond': [[12, 40, 60], [4, 12, 20]], 'encre': [10, 24, 30], 'halo': [60, 186, 176]},
    'amethyste': {'coul': ['corail', 'orange', 'safran', 'turquoise', 'ciel', 'violet', 'lavande', 'rose'],
                  'fond': [[44, 22, 72], [10, 6, 20]], 'encre': [30, 16, 36], 'halo': [190, 120, 220]},
}
# le choix des couleurs : titre, aide, compteur lu à voix haute, messages
COUL_TXT = {
    'fr': {'palettes': 'Palettes', 'titre': 'Tes couleurs', 'aide': 'Touche une couleur pour l’ajouter ou la retirer, jusqu’à 10. Une palette remplit tout d’un coup.',
           'un': '1 couleur choisie sur 10', 'n': '{n} couleurs choisies sur 10', 'max': '10 couleurs au plus : retire d’abord une couleur.',
           'min': 'Garde au moins une couleur.'},
    'en': {'palettes': 'Palettes', 'titre': 'Your colors', 'aide': 'Tap a color to add or remove it, up to 10. A palette fills them all at once.',
           'un': '1 color chosen out of 10', 'n': '{n} colors chosen out of 10', 'max': '10 colors at most: remove one first.',
           'min': 'Keep at least one color.'},
    'es': {'palettes': 'Paletas', 'titre': 'Tus colores', 'aide': 'Toca un color para añadirlo o quitarlo, hasta 10. Una paleta los elige todos de una vez.',
           'un': '1 color elegido de 10', 'n': '{n} colores elegidos de 10', 'max': 'Como máximo 10 colores: quita uno antes.',
           'min': 'Deja al menos un color.'},
}
# leurs noms (écrits ici, chaque langue pour elle-même)
PAL_NOMS = {
    'fr': {'or': 'Marine et or', 'aurore': 'Arc-en-ciel', 'ocean': 'Paon', 'amethyste': 'Couchant'},
    'en': {'or': 'Navy and gold', 'aurore': 'Rainbow', 'ocean': 'Peacock', 'amethyste': 'Sunset'},
    'es': {'or': 'Marino y oro', 'aurore': 'Arcoíris', 'ocean': 'Pavo real', 'amethyste': 'Atardecer'},
}
# les matières du mode Dessin : le trait se répète en symétrie dans cette matière
MATIERES = ['points', 'perles', 'pierres', 'poudre', 'or', 'pinceau']
MAT_NOMS = {
    'fr': {'titre': 'Matière', 'points': 'Points', 'perles': 'Perles', 'pierres': 'Pierres', 'poudre': 'Poudre', 'or': 'Or',
           'pinceau': 'Pinceau'},
    'en': {'titre': 'Material', 'points': 'Dots', 'perles': 'Pearls', 'pierres': 'Stones', 'poudre': 'Powder', 'or': 'Gold',
           'pinceau': 'Brush'},
    'es': {'titre': 'Material', 'points': 'Puntos', 'perles': 'Perlas', 'pierres': 'Piedras', 'poudre': 'Polvo', 'or': 'Oro',
           'pinceau': 'Pincel'},
}
DUREES = [3, 5, 10]
SONS = ['aucun', 'bols', 'monocorde', 'aum']
SYMS = [6, 8, 12, 16]
TRAITS = ['fin', 'moyen', 'large']
VITESSES = [0.5, 0.75, 1, 1.5, 2, 3, 4]
GRAINE = 7                                             # le mandala montré à la première visite : points en relief sur ardoise
DEFAUT = {'mode': 'meditatif', 'pal': 'aurore', 'duree': 5, 'son': 'bols', 'sym': 8, 'trait': 'moyen', 'mat': 'points'}
# la sélection de la première visite : l'Arc-en-ciel sans safran ni violet, les deux teintes les plus proches de leurs
# voisines à l'œil (écart CIEDE2000) ; 8 couleurs sur 10, la personne peut en ajouter tout de suite.
# Le bouton « Arc-en-ciel » remplit toujours ses 10 couleurs.
DEFAUT_COUL = ['vermillon', 'orange', 'jaune', 'tilleul', 'emeraude', 'turquoise', 'roi', 'magenta']
# séances de l'app proposées à la fin, selon le mode
SEANCES = {'meditatif': ['3emeoe05', 'appren04', 'tradi02'], 'transe': ['consci03', '3emeoe05', 'corpsc04'],
           'dessin': ['3emeoe05', 'corpsc04', 'appren04']}

# libellés ajoutés le 11-12 : chaque langue écrite pour elle-même
VIT = {
    'fr': {'titre': 'Vitesse du mouvement', 'lent': 'Lent', 'vite': 'Rapide', 'txt': ['×0,5', '×0,75', '×1', '×1,5', '×2', '×3', '×4'],
           'dire': ['deux fois plus lent', 'un peu plus lent', 'vitesse normale', '1,5 fois plus vite', '2 fois plus vite',
                    '3 fois plus vite', '4 fois plus vite']},
    'en': {'titre': 'Motion speed', 'lent': 'Slow', 'vite': 'Fast', 'txt': ['×0.5', '×0.75', '×1', '×1.5', '×2', '×3', '×4'],
           'dire': ['half speed', 'a little slower', 'normal speed', '1.5 times faster', 'twice as fast', '3 times faster', '4 times faster']},
    'es': {'titre': 'Velocidad del movimiento', 'lent': 'Lento', 'vite': 'Rápido', 'txt': ['×0,5', '×0,75', '×1', '×1,5', '×2', '×3', '×4'],
           'dire': ['a mitad de velocidad', 'un poco más lento', 'velocidad normal', '1,5 veces más rápido', 'el doble de rápido',
                    '3 veces más rápido', '4 veces más rápido']},
}
IMG = '/assets/outils/mandala/'
# images de l'app : (fichier, taille, {langue: (texte alternatif, titre)})
ICONES = {
    'meditatif': ('meditant-aureole-doree', 28, {
        'fr': ('Silhouette de bronze en méditation devant une auréole dorée', 'Méditer en douceur'),
        'en': ('Bronze figure meditating before a golden halo', 'Gentle meditation'),
        'es': ('Figura de bronce meditando ante un halo dorado', 'Meditar con calma')}),
    'transe': ('spirale-d-eau-bleue', 28, {
        'fr': ('Spirale d’eau bleue qui tourbillonne', 'Spirale hypnotique'),
        'en': ('Swirling spiral of blue water', 'Hypnotic spiral'),
        'es': ('Espiral de agua azul en remolino', 'Espiral hipnótica')}),
    'dessin': ('pinceau-et-encrier', 28, {
        'fr': ('Pinceau de calligraphie posé sur une pierre à encre', 'Dessiner ton mandala'),
        'en': ('Calligraphy brush resting on an inkstone', 'Draw your own mandala'),
        'es': ('Pincel de caligrafía sobre una piedra de tinta', 'Dibuja tu mandala')}),
    'nouveau': ('rosace-de-nacre', 24, {
        'fr': ('Rosace de nacre sertie d’or', 'Un nouveau mandala'),
        'en': ('Mother-of-pearl rosette set in gold', 'A new mandala'),
        'es': ('Rosetón de nácar engastado en oro', 'Un mandala nuevo')}),
    'enr': ('rouleau-peint-mandala', 24, {
        'fr': ('Rouleau déroulé où est peint un mandala', 'Garder l’image'),
        'en': ('Unrolled scroll with a painted mandala', 'Keep the picture'),
        'es': ('Rollo desenrollado con un mandala pintado', 'Guardar la imagen')}),
    'part': ('theiere-de-partage', 24, {
        'fr': ('Théière turquoise fleurie et sa tasse de thé', 'Partager avec un proche'),
        'en': ('Turquoise teapot with flowers and a cup of tea', 'Share with someone close'),
        'es': ('Tetera turquesa con flores y su taza de té', 'Compartir con alguien cercano')}),
    'effacer': ('jardin-zen-ratisse', 24, {
        'fr': ('Jardin zen au sable fraîchement ratissé', 'Repartir d’une page blanche'),
        'en': ('Zen garden with freshly raked sand', 'Start again from a blank page'),
        'es': ('Jardín zen con la arena recién rastrillada', 'Empezar de nuevo desde cero')}),
    'aucun': ('plume-sur-galet', 30, {
        'fr': ('Plume blanche posée sur un galet moussu', 'Silence, sans son'),
        'en': ('White feather resting on a mossy pebble', 'Silence, no sound'),
        'es': ('Pluma blanca sobre un guijarro con musgo', 'Silencio, sin sonido')}),
}

CSS = """
.md{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:26px 40px;align-items:center;--md-h:212,175,106}
.md-g{display:flex;flex-direction:column;align-items:center;gap:14px;min-width:0}
.md-scene{position:relative;width:min(100%,480px);aspect-ratio:1;touch-action:manipulation}
.md-scene::before{content:"";position:absolute;inset:2%;border-radius:50%;box-shadow:0 24px 60px -18px rgba(0,0,0,.9),0 0 70px 4px rgba(var(--md-h),.14);pointer-events:none}
.md-cv{position:absolute;inset:0;width:100%;height:100%;display:block;border-radius:50%}
.md[data-mode=dessin] .md-scene{touch-action:none}
.md[data-mode=dessin] .md-cv{cursor:crosshair}
.md-aide{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:58%;margin:0;text-align:center;pointer-events:none;
 font:500 15px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgba(255,247,232,.82);text-shadow:0 1px 10px rgba(8,8,24,.95)}
.md-pe{position:absolute;right:2%;bottom:2%;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;cursor:pointer;
 border:1px solid rgba(243,217,164,.38);background:radial-gradient(circle at 40% 30%,rgba(255,236,196,.14),rgba(12,11,26,.62) 62%);color:#fff7e8;
 -webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);box-shadow:0 4px 14px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,240,206,.14);transition:border-color .15s,background .15s}
.md-pe:hover{border-color:var(--gold);background:radial-gradient(circle at 40% 30%,rgba(255,236,196,.26),rgba(40,30,20,.66) 62%)}
.md-pe svg{width:21px;height:21px;filter:drop-shadow(0 1px 1px rgba(0,0,0,.6))}.md-pe .q{display:none}
.md.md-fs .md-pe .o{display:none}.md.md-fs .md-pe .q{display:block}
.md-info{margin:0;min-height:21px;text-align:center;font:14px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);font-variant-numeric:tabular-nums;text-wrap:balance}
.md-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.md-cmd .ot-btn{min-width:178px}
.md-act{display:flex;flex-wrap:wrap;justify-content:center;gap:8px}
.md-mini{display:inline-flex;align-items:center;gap:7px;min-height:40px;padding:0 14px 0 9px;border:1px solid rgba(255,255,255,.16);border-radius:99px;background:rgba(255,255,255,.03);
 color:var(--ink);font:500 13.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer;transition:border-color .15s,background .15s,color .15s;-webkit-tap-highlight-color:transparent}
.md-mini:hover{border-color:rgba(212,175,106,.55);background:rgba(212,175,106,.08);color:#fff7e8}
.md-mini:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.md-mini[disabled]{opacity:.38;cursor:default;border-color:rgba(255,255,255,.12);background:none;color:var(--muted)}
.md-mini img,.md-mini svg{width:24px;height:24px;margin:0;border:0;border-radius:0;flex:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}
.md-mini[disabled] img{filter:grayscale(.7)}
.md[data-mode=dessin] .md-c,.md:not([data-mode=dessin]) .md-d{display:none!important}
.md-r{display:grid;gap:18px;min-width:0}
.md-r fieldset{border:0;margin:0;padding:0;min-width:0}
.md-r legend{padding:0;margin:0 0 9px}
.md-modes label{padding-left:7px}
.md-modes label img,.md-sons label img{width:28px;height:28px;margin:0;border:0;border-radius:0;flex:none;object-fit:contain;filter:drop-shadow(0 1px 2px rgba(0,0,0,.55))}
.md-sons label img{width:30px;height:30px}
.md-sons label img:not(.md-ic){border-radius:50%;object-fit:cover}
.md-modes input:checked+label img,.md-sons input:checked+label img.md-ic{filter:drop-shadow(0 1px 2px rgba(0,0,0,.55)) drop-shadow(0 0 6px rgba(243,217,164,.45))}
.md-prudence{margin:9px 0 0;font-size:13px;line-height:1.45;color:var(--dim)}
.md-pals label,.md-mats label{padding-left:7px}
.md-mt{width:22px;height:22px;flex:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}
.md-mats input:checked+label .md-mt{filter:drop-shadow(0 1px 2px rgba(0,0,0,.6)) drop-shadow(0 0 5px rgba(var(--md-h),.6))}
.md-pt{width:22px;height:22px;flex:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}
.md-pals input:checked+label .md-pt{filter:drop-shadow(0 1px 2px rgba(0,0,0,.6)) drop-shadow(0 0 5px rgba(var(--md-h),.6))}
.md-cpt{display:inline-block;margin-left:6px;padding:3px 8px;border:1px solid rgba(var(--md-h),.45);border-radius:99px;background:rgba(var(--md-h),.1);
 font:600 12px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:0;text-transform:none;color:#fff7e8;font-variant-numeric:tabular-nums;vertical-align:1px}
.md-cn{margin:0 0 10px;font-size:13px;line-height:1.45;color:var(--dim)}
.md-nu{display:flex;flex-wrap:wrap;gap:6px;max-width:400px}
.md-co{position:relative;width:34px;height:34px;padding:0;border:0;border-radius:50%;background:none;cursor:pointer;-webkit-tap-highlight-color:transparent;
 transition:transform .15s,opacity .15s,filter .15s}
.md-co::before{content:"";position:absolute;inset:6px;border-radius:50%;background:var(--c);box-shadow:inset 0 -3px 5px rgba(0,0,0,.35)}
.md-co canvas{position:absolute;inset:0;width:100%;height:100%}
.md-co[aria-pressed=false]{transform:scale(.84);opacity:.72}
.md-co[aria-pressed=true]::after{content:"";position:absolute;inset:-1px;border-radius:50%;border:2px solid rgba(var(--md-h),.95);box-shadow:0 0 7px rgba(var(--md-h),.55)}
.md-co[aria-disabled=true]{opacity:.3;filter:grayscale(.85);cursor:not-allowed}
.md-co:hover:not([aria-disabled=true]){transform:scale(1.06);opacity:1}
.md-co:focus-visible{outline:2px solid #F3D9A4;outline-offset:3px}
.md-co.md-peint::before{display:none}
.md-vit-l{display:flex;align-items:center;gap:10px;max-width:360px}
.md-vit-l .ot-range{flex:1;min-width:0}
.md-vit-b{font:500 12.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim)}
.md-vit-v{min-width:44px;padding:7px 0;border:1px solid rgba(var(--md-h),.45);border-radius:99px;background:rgba(var(--md-h),.1);text-align:center;
 font:600 13.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#fff7e8;font-variant-numeric:tabular-nums}
.md-dessin{display:grid;gap:18px}
.md-tr{display:inline-block;width:var(--s);height:var(--s);border-radius:50%;flex:none;
 background:radial-gradient(circle at 34% 30%,#fffdf6 0,#f4e8cc 28%,#cfae6c 70%,#7c5a26 100%);box-shadow:0 1px 2px rgba(0,0,0,.65),0 0 5px rgba(243,217,164,.35)}
.md-sons label{padding-left:6px}
.md-vol{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:13.5px;color:var(--muted)}
.md-vol .ot-range{flex:1;max-width:220px}
.md-vol[hidden]{display:none}
.md-fin{grid-column:2;grid-row:1;text-align:center;padding:4px 0 0;min-width:0;outline:none}
.md-fin .ot-h{font-size:clamp(27px,3.2vw,34px)}
.md-stats{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.md-stats li{font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(var(--md-h),.45);background:rgba(var(--md-h),.09);border-radius:99px;padding:8px 13px;font-variant-numeric:tabular-nums}
.md-fin .ot-med{grid-template-columns:1fr;text-align:left;margin:0 0 4px}
.md-fin .ot-r-t,.md-fin .ot-r-app{text-align:left}
.md[data-etat=fin] .md-r{display:none}
.md.md-fs{position:fixed;inset:0;z-index:150;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:max(14px,env(safe-area-inset-top)) 14px max(14px,env(safe-area-inset-bottom));
 background:radial-gradient(70% 60% at 50% 45%,rgba(var(--md-h),.12),rgba(6,6,16,0) 70%),#07060f;overflow:hidden}
.md.md-fs .md-r,.md.md-fs .md-fin{display:none!important}
.md.md-fs .md-g{gap:12px;width:100%}
.md.md-fs .md-scene{width:min(96vw,calc(100vh - 176px),calc(100dvh - 176px))}
.md.md-fs .md-pe{position:fixed;top:max(14px,env(safe-area-inset-top));right:14px;bottom:auto}
.md.md-fs.md-calme .md-cmd,.md.md-fs.md-calme .md-act,.md.md-fs.md-calme .md-info,.md.md-fs.md-calme .md-pe{opacity:0;pointer-events:none}
.md.md-fs.md-calme{cursor:none}
.md.md-fs .md-cmd,.md.md-fs .md-act,.md.md-fs .md-info,.md.md-fs .md-pe{transition:opacity .6s}
html.md-fs-on{overflow:hidden}
html.md-fs-on .ot-card.ot-mandala{z-index:150}
.md:fullscreen{width:100%;height:100%}
@media(min-width:821px){.md-g{position:sticky;top:76px}.md.md-fs .md-g{position:static}}
@media(max-width:820px){.md{grid-template-columns:1fr;gap:22px}.md-scene{width:min(92vw,430px)}.md-fin{grid-column:1;grid-row:auto}}
@media(max-width:380px){.md-mini{padding:0 12px 0 8px;font-size:13px}}
@media(prefers-reduced-motion:reduce){.md.md-fs .md-cmd,.md.md-fs .md-act,.md.md-fs .md-info,.md.md-fs .md-pe{transition:none}.md-vit{display:none}}
"""

# icônes dessinées (plein écran, annuler) : or en dégradé, cerné d'encre, un reflet
_OR = ('<linearGradient id="{id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF2CC"/><stop offset=".45" stop-color="#E6BE6E"/>'
       '<stop offset="1" stop-color="#94642A"/></linearGradient>')
_COINS_O = 'M3 9.5V3h6.5v2.7H5.7v3.8zM21 9.5V3h-6.5v2.7h3.8v3.8zM3 14.5V21h6.5v-2.7H5.7v-3.8zM21 14.5V21h-6.5v-2.7h3.8v-3.8z'
_COINS_Q = 'M9.5 3v6.5H3V6.8h3.8V3zM14.5 3v6.5H21V6.8h-3.8V3zM9.5 21v-6.5H3v2.7h3.8V21zM14.5 21v-6.5H21v2.7h-3.8V21z'


def _riche(d, gid, cls='', reflet=''):
    return (f'<svg{" class=" + chr(34) + cls + chr(34) if cls else ""} viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            f'<defs>{_OR.format(id=gid)}</defs><path d="{d}" fill="url(#{gid})" stroke="#2e1b0a" stroke-width=".85" stroke-linejoin="round"/>'
            + (f'<path d="{reflet}" fill="none" stroke="#FFF8E4" stroke-width=".7" stroke-linecap="round" opacity=".75"/>' if reflet else '') + '</svg>')


PE = (_riche(_COINS_O, 'md-or-pe1', 'o', 'M4.2 8.6V4.2h4.4M15.4 4.2h4.4v4.4') + _riche(_COINS_Q, 'md-or-pe2', 'q', 'M8.4 4v4.3H4M15.6 4v4.3H20'))
ANNULER = _riche('M9.5 4.5 3.5 10l6 5.5V12h4.1c2.3 0 4 1.5 4 3.5s-1.7 3.5-4 3.5H11v3h2.6c4.1 0 7.2-2.8 7.2-6.5S17.7 9 13.6 9H9.5z',
                 'md-or-an', reflet='M5 10l3.6-3.3M10.6 10h3')


def pastille(k):
    """La pastille d'une palette : une petite rosace de 8 pétales, chacun d'une de ses teintes, cerclée d'or.
    Un seul pétale et un seul modelé (clair à la pointe, sombre au cœur) servent aux huit : le SVG reste léger."""
    t = [NU[q] for q in PALETTES[k]['coul']]
    hx = lambda c: '#%02x%02x%02x' % tuple(max(0, min(255, int(v))) for v in c)
    cs = [t[(i * len(t)) // 8] for i in range(8)]
    p = f'md-pt-{k}'
    defs = (f'<path id="{p}-p" d="M12 11.6C10.1 9.6 9.9 6.2 12 2.6c2.1 3.6 1.9 7 0 9z"/>'
            f'<linearGradient id="{p}-s" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/>'
            f'<stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient>'
            f'<radialGradient id="{p}-o" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#FFF6DA"/><stop offset=".45" stop-color="#E4BC6C"/>'
            f'<stop offset="1" stop-color="#7E5420"/></radialGradient>')
    petales = ''.join(f'<g transform="rotate({i * 45} 12 12)"><use href="#{p}-p" fill="{hx(c)}"/>'
                      f'<use href="#{p}-p" fill="url(#{p}-s)" stroke="#24140a" stroke-width=".45"/></g>' for i, c in enumerate(cs))
    return (f'<svg class="md-pt" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs>{defs}</defs>'
            f'<circle cx="12" cy="12" r="11.2" fill="#140f22" stroke="url(#{p}-o)" stroke-width="1.2"/>{petales}'
            f'<circle cx="12" cy="12" r="2.7" fill="url(#{p}-o)" stroke="#24140a" stroke-width=".45"/>'
            f'<circle cx="11.2" cy="11.2" r=".8" fill="#fffbe9" opacity=".85"/></svg>')


# les petites images des matières (SVG peints : dégradés, reflets), 22 px
_MT = 'class="md-mt" viewBox="0 0 24 24" aria-hidden="true" focusable="false"'
MAT_ICONES = {
    'points': (f'<svg {_MT}><defs>'
               + ''.join(f'<radialGradient id="md-mt-p{i}" cx=".38" cy=".36" r=".7"><stop offset="0" stop-color="{a}"/><stop offset=".6" stop-color="{b}"/>'
                         f'<stop offset="1" stop-color="{c}"/></radialGradient>'
                         for i, (a, b, c) in enumerate([('#ffb3a6', '#e0363c', '#8a1420'), ('#ffe08a', '#f2a51e', '#9a5a08'), ('#9ef0e6', '#1fb0b4', '#0b5c66')]))
               + '</defs><circle cx="6" cy="16.6" r="4.3" fill="url(#md-mt-p0)"/><circle cx="13" cy="11.2" r="3.6" fill="url(#md-mt-p1)"/>'
               '<circle cx="18.8" cy="6.4" r="2.9" fill="url(#md-mt-p2)"/><circle cx="4.7" cy="15.2" r="1.2" fill="#fff" opacity=".85"/>'
               '<circle cx="12" cy="10.1" r="1" fill="#fff" opacity=".85"/><circle cx="18" cy="5.5" r=".8" fill="#fff" opacity=".85"/></svg>'),
    'perles': (f'<svg {_MT}><defs><radialGradient id="md-mt-n" cx=".36" cy=".34" r=".72"><stop offset="0" stop-color="#ffffff"/>'
               '<stop offset=".45" stop-color="#f3ead8"/><stop offset=".85" stop-color="#cdbfa8"/><stop offset="1" stop-color="#a8977e"/></radialGradient>'
               '<linearGradient id="md-mt-i" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fe8c8" stop-opacity=".45"/>'
               '<stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#ffb0c8" stop-opacity=".5"/></linearGradient>'
               '<radialGradient id="md-mt-o" cx=".36" cy=".34" r=".72"><stop offset="0" stop-color="#fff4cf"/><stop offset=".5" stop-color="#dcae55"/>'
               '<stop offset="1" stop-color="#7c5218"/></radialGradient></defs>'
               '<circle cx="10" cy="12" r="7" fill="url(#md-mt-n)"/><circle cx="10" cy="12" r="7" fill="url(#md-mt-i)"/>'
               '<circle cx="7.6" cy="9.4" r="1.7" fill="#fff" opacity=".95"/><circle cx="19.2" cy="16.4" r="3.4" fill="url(#md-mt-o)"/>'
               '<circle cx="18.2" cy="15.3" r=".9" fill="#fffbe8"/></svg>'),
    'pierres': (f'<svg {_MT}><defs><radialGradient id="md-mt-t" cx=".4" cy=".36" r=".72"><stop offset="0" stop-color="#b8f2e6"/>'
                '<stop offset=".5" stop-color="#33b2a8"/><stop offset="1" stop-color="#0c5c5c"/></radialGradient>'
                '<linearGradient id="md-mt-b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff0c4"/><stop offset=".5" stop-color="#d4a24a"/>'
                '<stop offset="1" stop-color="#6e4612"/></linearGradient></defs>'
                '<ellipse cx="12" cy="12" rx="10" ry="7.6" fill="url(#md-mt-b)"/><ellipse cx="12" cy="12" rx="8.2" ry="5.9" fill="url(#md-mt-t)"/>'
                '<path d="M5.6 13.4c1.6-.4 2.2.9 3.8.4s1.4-2.3 3.2-2.2 2 1.6 3.4 1.2M9.4 8.6c.6 1 .2 1.9 1 2.6" fill="none" stroke="#3b2a1a" stroke-width=".55" opacity=".7"/>'
                '<ellipse cx="8.8" cy="9.6" rx="2.2" ry="1.3" fill="#fff" opacity=".8"/></svg>'),
    'poudre': (f'<svg {_MT}><defs><radialGradient id="md-mt-h" cx=".5" cy=".7" r=".6"><stop offset="0" stop-color="#f08a3c"/>'
               '<stop offset="1" stop-color="#c2352c"/></radialGradient></defs>'
               '<path d="M2 19.5c2.4-5.6 6.2-9.4 10-9.4s7.6 3.8 10 9.4c-6.6 1.4-13.4 1.4-20 0z" fill="url(#md-mt-h)"/>'
               + ''.join(f'<circle cx="{x}" cy="{y}" r=".75" fill="{c}"/>' for x, y, c in [
                   (5, 18, '#ffd84a'), (7.5, 16, '#ffe9a0'), (9, 18.6, '#ff6a4a'), (11, 14.5, '#ffd84a'), (12.6, 17.2, '#fff3cc'),
                   (14.4, 15.4, '#ffb03a'), (16, 18.4, '#ffd84a'), (18.2, 17, '#fff3cc'), (13.2, 12.4, '#ffe9a0'), (10.2, 12.8, '#ff8a4a'),
                   (3.2, 21.2, '#e8563a'), (20.6, 21, '#e8563a'), (21.8, 19.6, '#f08a3c'), (1.6, 20.4, '#f08a3c'), (8, 21.2, '#c2352c')])
               + '</svg>'),
    'or': (f'<svg {_MT}><defs><linearGradient id="md-mt-g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff2c8"/>'
           '<stop offset=".45" stop-color="#e2b25c"/><stop offset="1" stop-color="#8a5a18"/></linearGradient></defs>'
           '<path d="M2.5 15.5c3.2-6.4 6.4-6.4 9.5 0s6.3 6.4 9.5 0" fill="none" stroke="#3a2406" stroke-width="4.4" stroke-linecap="round" opacity=".6"/>'
           '<path d="M2.5 15.5c3.2-6.4 6.4-6.4 9.5 0s6.3 6.4 9.5 0" fill="none" stroke="url(#md-mt-g)" stroke-width="3.2" stroke-linecap="round"/>'
           '<path d="M2.5 15.5c3.2-6.4 6.4-6.4 9.5 0s6.3 6.4 9.5 0" fill="none" stroke="#fffbe8" stroke-width="1" stroke-linecap="round" stroke-dasharray="1.4 2.2" opacity=".9"/></svg>'),
    'pinceau': (f'<svg {_MT}><defs><linearGradient id="md-mt-r" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#7a2bb0"/>'
                '<stop offset=".5" stop-color="#e0367a"/><stop offset="1" stop-color="#f6a23a"/></linearGradient></defs>'
                '<path d="M2.6 20.2C6 13.4 11.4 8.6 21.2 3.4c-6.4 6.8-11.6 12.6-17 17.6-.6.5-1.9-.1-1.6-.8z" fill="url(#md-mt-r)" stroke="#2a1236" stroke-width=".5"/>'
                '<path d="M5 17.6c3.4-4.2 7.2-7.6 12.6-11.4M6.8 18c3-3.4 6.4-6.6 11-9.8" fill="none" stroke="#fff" stroke-width=".55" opacity=".45"/></svg>'),
}


def _img(c, cle, cls=''):
    nom, t, txt = ICONES[cle]
    alt, titre = txt[c.lang]
    b = IMG + nom
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{b}-{t}.webp" srcset="{b}-{t}.webp 1x, {b}-{2 * t}.webp 2x" '
            f'width="{t}" height="{t}" alt="{c.E(alt)}" title="{c.E(titre)}" loading="lazy" decoding="async" data-nosm>')


def widget(c):
    o, E = c.o, c.E
    d0 = DEFAUT
    vt = VIT[c.lang]
    radios = lambda nom, vals, sel, txt, extra=lambda v: '': ''.join(
        f'<input type="radio" name="md-{nom}" id="md-{nom}-{v}" value="{v}"' + (' checked' if v == sel else '') + extra(v)
        + f'><label for="md-{nom}-{v}">{txt(v)}</label>' for v in vals)
    modes = radios('mode', MODES, d0['mode'], lambda v: _img(c, v) + E(o['modes'][v]))
    pals = radios('pal', list(PALETTES), d0['pal'], lambda v: pastille(v) + E(PAL_NOMS[c.lang][v]))
    mn = MAT_NOMS[c.lang]
    ct = COUL_TXT[c.lang]
    choix0 = DEFAUT_COUL
    hx = lambda q: '#%02x%02x%02x' % tuple(q)
    nu = ''.join(
        f'<button type="button" class="md-co" data-c="{k}" aria-pressed="{"true" if k in choix0 else "false"}" tabindex="{0 if i == 0 else -1}" '
        f'aria-label="{E(nm[c.lang])}" title="{E(nm[c.lang])}" style="--c:{hx(rgb)}"><canvas width="64" height="64" aria-hidden="true"></canvas></button>'
        for i, (k, rgb, nm) in enumerate(NUANCIER))
    couls = (f'<fieldset class="md-cf"><legend class="ot-k" id="md-cl">{E(ct["titre"])} '
             f'<span class="md-cpt" aria-hidden="true">{len(choix0)}/{MAX_COUL}</span></legend>'
             f'<p class="md-cn" id="md-cn">{E(ct["aide"])}</p>'
             f'<div class="md-nu" role="toolbar" aria-labelledby="md-cl" aria-describedby="md-cn">{nu}</div>'
             '<span class="ot-sr md-cdire" aria-live="polite"></span></fieldset>')
    mats = radios('mat', MATIERES, d0['mat'], lambda v: MAT_ICONES[v] + E(mn[v]))
    syms = radios('sym', SYMS, d0['sym'], lambda v: str(v), lambda v: f' aria-label="{E(o["branches"].replace("{n}", str(v)))}"')
    traits = radios('trait', TRAITS, d0['trait'], lambda v: f'<i class="md-tr" aria-hidden="true" style="--s:{ {"fin": 5, "moyen": 8, "large": 12}[v] }px"></i>' + E(o['traits'][v]))
    durees = radios('duree', DUREES, d0['duree'], lambda v: f'{v} {E(o["min"])}')
    sons = radios('son', SONS, d0['son'], lambda v: (
        _img(c, 'aucun', 'md-ic') if v == 'aucun' else c.icone_son(v, o['sons'][v], 30)) + E(o['sons'][v]))
    mini = lambda cls, ic, txt, extra='': f'<button type="button" class="md-mini {cls}"{extra}>{ANNULER if ic == "annuler" else _img(c, ic)}{E(txt)}</button>'
    meds = ''.join(f'<div class="md-med" data-i="{k}" hidden><p class="ot-r-t">{E(o["fin_seances"])}</p>{c.seances(ids, o.get("pourquoi_fin", {}))}</div>'
                   for k, ids in SEANCES.items())
    iv = VITESSES.index(1)
    vit = (f'<fieldset class="md-vit"><legend class="ot-k" id="md-vit-k">{E(vt["titre"])}</legend><div class="md-vit-l">'
           f'<span class="md-vit-b" aria-hidden="true">{E(vt["lent"])}</span>'
           f'<input type="range" class="ot-range md-vitr" min="0" max="{len(VITESSES) - 1}" step="1" value="{iv}" aria-labelledby="md-vit-k" '
           f'aria-valuetext="{E(vt["dire"][iv])}" style="--v:{iv / (len(VITESSES) - 1) * 100:.1f}%">'
           f'<span class="md-vit-b" aria-hidden="true">{E(vt["vite"])}</span><output class="md-vit-v" aria-hidden="true">{E(vt["txt"][iv])}</output></div></fieldset>')
    return (
        f'<div class="md" data-etat="repos" data-mode="{d0["mode"]}">'
        '<div class="md-g">'
        f'<div class="md-scene"><canvas class="md-cv" role="img" aria-label="{E(o["aria"])}"></canvas>'
        f'<p class="md-aide" hidden>{E(o["aide_dessin"])}</p>'
        f'<button type="button" class="md-pe" aria-pressed="false" aria-label="{E(o["plein"])}" title="{E(o["plein"])}">{PE}</button></div>'
        '<p class="md-info"><span class="md-i1"></span></p>'
        f'<div class="md-cmd"><button type="button" class="ot-btn md-go">{E(o["commencer"])}</button>'
        f'<button type="button" class="ot-btn2 md-stop" hidden>{E(o["arreter"])}</button></div>'
        '<div class="md-act">'
        + mini('md-nouveau md-c', 'nouveau', o['nouveau'])
        + mini('md-annuler md-d', 'annuler', o['annuler'], ' disabled')
        + mini('md-effacer md-d', 'effacer', o['effacer'], ' disabled')
        + mini('md-enr', 'enr', o['enregistrer'])
        + mini('md-part md-c', 'part', o['partager_m']) +
        '</div>'
        '<span class="ot-sr md-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        '<div class="md-r">'
        f'<fieldset><legend class="ot-k">{E(o["mode"])}</legend><div class="ot-seg md-modes" role="radiogroup">{modes}</div>'
        f'<p class="md-prudence">{E(o["prudence"])}</p></fieldset>'
        f'<fieldset><legend class="ot-k">{E(ct["palettes"])}</legend><div class="ot-seg md-pals" role="radiogroup">{pals}</div></fieldset>'
        + couls + vit +
        '<div class="md-dessin md-d">'
        f'<fieldset><legend class="ot-k">{E(mn["titre"])}</legend><div class="ot-seg md-mats" role="radiogroup">{mats}</div></fieldset>'
        f'<fieldset><legend class="ot-k">{E(o["symetrie"])}</legend><div class="ot-seg" role="radiogroup">{syms}</div></fieldset>'
        f'<fieldset><legend class="ot-k">{E(o["trait"])}</legend><div class="ot-seg" role="radiogroup">{traits}</div>'
        f'<div class="ot-seg" style="margin-top:8px"><input type="checkbox" id="md-miroir" checked><label for="md-miroir">{E(o["miroir"])}</label></div></fieldset>'
        '</div>'
        f'<fieldset><legend class="ot-k">{E(o["duree"])}</legend><div class="ot-seg" role="radiogroup">{durees}</div></fieldset>'
        f'<fieldset><legend class="ot-k">{E(o["son"])}</legend><div class="ot-seg md-sons" role="radiogroup">{sons}</div>'
        f'<label class="md-vol"><span>{E(o["volume"])}</span><input type="range" class="ot-range" min="0" max="100" value="70"></label></fieldset>'
        '</div>'
        f'<div class="md-fin" tabindex="-1" hidden><p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h md-fin-t"></p>'
        '<ul class="md-stats"><li class="md-s1"></li><li class="md-s2"></li><li class="md-s3"></li></ul>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><div class="md-cmd"><button type="button" class="ot-btn2 md-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button></div>'
        + meds + c.bloc_app(o['fin_app'], 'fin') + '</div></div>')


def donnees(c):
    o = c.o
    pals = {k: {'fond': v['fond'], 'encre': v['encre'], 'halo': v['halo'], 'coul': v['coul']} for k, v in PALETTES.items()}
    ct = COUL_TXT[c.lang]
    vt = VIT[c.lang]
    return {'mandala': {'modes': MODES, 'palettes': pals, 'durees': DUREES, 'sons': SONS, 'syms': SYMS, 'traits': TRAITS,
                        'graine': GRAINE, 'defaut': DEFAUT, 'vitesses': VITESSES, 'matieres': MATIERES, 'max_couleurs': MAX_COUL, 'coul_defaut': DEFAUT_COUL,
                        'nuancier': [{'k': k, 'c': rgb, 'n': nm[c.lang]} for k, rgb, nm in NUANCIER],
                        'vit_txt': vt['txt'], 'vit_dire': vt['dire']},
            't': dict({k: o[k] for k in ('commencer', 'reprendre', 'pauser', 'en_pause', 'reste', 'plein', 'quitter', 'fin_tn',
                                          'stats_min', 'stats_mode', 'stats_ici', 'image_ok', 'efface_ok', 'rien', 'aria_m', 'aria_d',
                                          'partage_m', 'dire_debut', 'dire_fin', 'dire_pause')},
                      modes=o['modes'], palettes=PAL_NOMS[c.lang], consignes=o['consignes'],
                      coul_1=ct['un'], coul_n=ct['n'], coul_max=ct['max'], coul_min=ct['min'])}
