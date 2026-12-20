# -*- coding: utf-8 -*-
"""Mandala animé (11-12-2026) : « mandala animé » (fr), « mandala meditation » (en), « mandala animado » (es).
Tout est dessiné par le code (aucune image téléchargée), à l'encre fine et colorié aux crayons de couleur : le crayon
n'accroche que les bosses du papier, ce qui est devant cache ce qui est derrière.
Deuxième tour (12-12-2026, demande d'Edouard), livré en trois étapes (ETAPE ci-dessous) :
  La Méditation garde exactement ses formes, ses palettes et ses papiers du premier tour (Edouard : « parfait »).
  2a : en dessin, la couleur ne change jamais seule : elle reste celle qu'on a touchée, dans un petit panneau juste
       au-dessus du mandala (visible avec lui sans défiler, même sur 360 × 640). Vitesse ×0,5 à ×20, toujours 60
       images/s, jamais plus de 3 éclairs par seconde. L'image enregistrée est un JPEG de 2048 px (qualité 0,92).
  2b : la transe a les quatre vrais mandalas (Joyau, Tibétain, Rangoli, Henné), ses quatre formes (Spirale, Tourbillon,
       Ondes, Cristal) et ses palettes sur papier noir teinté, avec leur lueur (Feu, Aurore boréale, Cosmos, Néon) ;
       « Au hasard » choisit parmi les formes du mode.
  2c : trois outils de plus pour créer dans le même style : Motifs, Couronne, Colorier. Dix mandalas à colorier : Joyau,
       Tibétain et Rangoli (à la place du Soleil), Lotus, Étoile, Entrelacs, et les quatre de la transe. Le Henné n'y est
       pas : tout en traits fins, il ne se colorie pas zone par zone au doigt.
  2e : en Dessin, tous les outils prennent ta couleur (l'Encre aussi) ; l'encre du papier est une couleur de plus du panneau ;
       toucher une couleur du nuancier la prend pour dessiner. La Métamorphose marche dans les trois modes, au même endroit
       (juste sous le Mode), sans jamais changer de style ; en Dessin, elle ne change que l'affichage, et ton dessin revient
       tel quel dès que tu le touches.
  2f : la Métamorphose activée d'office (sa clé à elle : mdo_mandala_evo), bien plus rapide, pendant que le mandala tourne :
       forme et couleurs changent à chaque pas, toutes les 5,5 s à ×1 et 2,4 s à ×20, en fondus de 1,5 à 2,5 s ; le premier
       pas 1,5 s après « Commencer » ou la case (en Dessin, 1,5 s après ton dernier geste). « Enregistrer » garde ton dessin
       tel que tu l'as fait.
  2g : Annuler et Rétablir sur le dessin même (en bas à gauche, comme le plein écran à droite), visibles en plein écran et
       dans l'app ; Ctrl/⌘+Z et Maj+Ctrl/⌘+Z ; chaque geste se défait et se refait pas à pas, « Effacer » compris.
  2h : la place sert (Edouard : « beaucoup d'espace vide sur le côté »). Sur ordinateur, le mandala grand à gauche, entier à
       l'écran avec ses boutons, les réglages en deux colonnes à droite ; sur tablette debout, deux colonnes sous le mandala ;
       le téléphone ne change pas. Toutes les cibles font au moins 44 px.
  En plus (12-12) : la Technique (crayon, pastel ou peinture) ; l'outil « Trait libre » (ex-Crayon) ; la Métamorphose (formes et
  couleurs qui changent seules, en fondus lents) ; les aides « Approfondir » : trataka guidé (1 min sur le centre, 45 s les yeux
  fermés sur un écran noir), respiration 5-5 avec le mandala, point au centre.
Les anciens liens restent bons : leurs palettes sont toujours là (ANCIENNES sert si l'une d'elles change un jour).
Lien #m=<graine>.<palette>[.<couleurs>]-<forme> ; la palette (sinon la forme) dit le mode.
Minuterie de 3 à 20 min (3, 5, 10, 15, 20 ; 15 et 20 depuis le 12-12) avec bols, monocorde ou aum en boucle (MDO.boucle) ; plein écran ; mouvement réduit : image fixe.
Script : assets/outils/mandala/mandala-peint.js. Atelier : ~/Documents/outils-meditadream-0812/travail/mandala-styles
(js/ : les blocs neufs, assemble.py les réunit avec les parties gardées de l'ancien script).
Textes : _tools/outils/mandala_<langue>.json (clé « outil ») ; les libellés de l'outil ajoutés depuis le 11-12 sont ici."""

ETAPE = '2h'
T2B = ETAPE >= '2b'                                   # les formes de la transe
T2C = ETAPE >= '2c'                                   # motifs, couronne, colorier

SEANCES_THEME = ['thirdEye', 'visualisation', 'trance', 'corpsc04', 'appren04', 'tradi02']   # 18-12 : le regard, les images intérieures, l’attention (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'mandala/mandala-peint']
MODES = ['meditatif', 'transe', 'dessin']
# le nuancier : chacun choisit de 1 à 10 couleurs. L'ordre de cette liste ne change jamais (les liens partagés notent les
# couleurs par leur rang) : les couleurs ajoutées le 12-12 sont à la fin. NU_ORDRE est l'ordre d'affichage (par teinte).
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
    ('mousse', [70, 104, 46], {'fr': 'Vert mousse', 'en': 'Moss green', 'es': 'Verde musgo'}),
    ('sauge', [140, 168, 118], {'fr': 'Vert sauge', 'en': 'Sage green', 'es': 'Verde salvia'}),
    ('menthe', [118, 216, 172], {'fr': 'Menthe', 'en': 'Mint', 'es': 'Menta'}),
    ('peche', [248, 170, 128], {'fr': 'Pêche', 'en': 'Peach', 'es': 'Melocotón'}),
    ('prune', [106, 40, 94], {'fr': 'Prune', 'en': 'Plum', 'es': 'Ciruela'}),
    ('cyan', [40, 212, 236], {'fr': 'Cyan', 'en': 'Cyan', 'es': 'Cian'}),
    ('indigo', [70, 60, 176], {'fr': 'Indigo', 'en': 'Indigo', 'es': 'Índigo'}),
    ('argent', [202, 208, 222], {'fr': 'Argent', 'en': 'Silver', 'es': 'Plata'}),
    ('fuchsia', [255, 48, 168], {'fr': 'Fuchsia', 'en': 'Fuchsia', 'es': 'Fucsia'}),
    ('citron', [236, 248, 64], {'fr': 'Jaune citron', 'en': 'Lemon yellow', 'es': 'Amarillo limón'}),
    ('vertneon', [86, 248, 98], {'fr': 'Vert néon', 'en': 'Neon green', 'es': 'Verde neón'}),
    ('electrique', [38, 122, 255], {'fr': 'Bleu électrique', 'en': 'Electric blue', 'es': 'Azul eléctrico'}),
    ('violetneon', [178, 66, 255], {'fr': 'Violet néon', 'en': 'Neon violet', 'es': 'Violeta neón'}),
]
NU_ORDRE = ['bordeaux', 'vermillon', 'corail', 'rose', 'fuchsia', 'magenta',
            'orange', 'peche', 'safran', 'or', 'jaune', 'citron',
            'tilleul', 'vertneon', 'sauge', 'mousse', 'emeraude', 'menthe',
            'turquoise', 'cyan', 'paon', 'ciel', 'electrique', 'roi', 'marine', 'indigo',
            'violet', 'violetneon', 'lavande', 'prune', 'sienne', 'ivoire', 'argent']
NU_T1 = [k for k, _, _ in NUANCIER[:20]]               # les 20 du premier tour, dans leur ordre (la méditation les garde)
NU_AFF = NU_ORDRE if T2B else NU_T1                   # le nuancier affiché (les nouvelles couleurs arrivent avec la transe)
NU = {k: c for k, c, _ in NUANCIER}
MAX_COUL = 10
# les palettes. Méditation : celles du premier tour, inchangées (8 à 10 couleurs du nuancier, halo de l'interface ;
# le papier, blanc, crème ou noir, vient de la graine, et la lueur reste l'or). Transe (2b) : chacune a sa famille de
# couleurs, son papier noir teinté (fond, encre, traits de construction), sa lueur (la lumière de la transe, la
# spirale, les anneaux) et son halo. « anneaux: teintes » : les anneaux prennent ses couleurs.
PALETTES = {
    'or': {'coul': ['vermillon', 'corail', 'orange', 'turquoise', 'ciel', 'roi', 'marine', 'or', 'ivoire'],
           'fond': [[26, 30, 70], [8, 10, 24]], 'encre': [16, 18, 40], 'halo': [212, 175, 106]},
    'aurore': {'coul': ['vermillon', 'orange', 'safran', 'jaune', 'tilleul', 'emeraude', 'turquoise', 'roi', 'violet', 'magenta'],
               'fond': [[56, 20, 46], [16, 6, 14]], 'encre': [24, 14, 20], 'halo': [236, 128, 110]},
    'ocean': {'coul': ['safran', 'tilleul', 'emeraude', 'paon', 'turquoise', 'marine', 'magenta', 'ivoire'],
              'fond': [[12, 40, 60], [4, 12, 20]], 'encre': [10, 24, 30], 'halo': [60, 186, 176]},
    'amethyste': {'coul': ['corail', 'orange', 'safran', 'turquoise', 'ciel', 'violet', 'lavande', 'rose'],
                  'fond': [[44, 22, 72], [10, 6, 20]], 'encre': [30, 16, 36], 'halo': [190, 120, 220]},
    'feu': {'coul': ['bordeaux', 'vermillon', 'orange', 'safran', 'jaune', 'ivoire'], 'halo': [246, 128, 40],
            'lueur': [[130, 30, 10], [250, 112, 30], [255, 222, 140]],
            'papier': {'base': 'noir', 'fond': [32, 15, 12], 'encre': [255, 232, 206], 'guide': [250, 186, 146]}},
    'boreale': {'coul': ['emeraude', 'menthe', 'turquoise', 'cyan', 'violet', 'lavande'], 'halo': [80, 220, 170],
                'lueur': [[10, 80, 70], [60, 224, 170], [210, 255, 236]],
                'papier': {'base': 'noir', 'fond': [8, 25, 29], 'encre': [222, 250, 240], 'guide': [168, 240, 220]}},
    'cosmos': {'coul': ['indigo', 'roi', 'ciel', 'violet', 'lavande', 'rose', 'argent'], 'halo': [150, 132, 240],
               'lueur': [[44, 32, 120], [140, 120, 240], [232, 226, 255]],
               'papier': {'base': 'noir', 'fond': [14, 13, 34], 'encre': [232, 234, 255], 'guide': [190, 190, 250]}},
    'neon': {'coul': ['fuchsia', 'violetneon', 'electrique', 'vertneon', 'citron'], 'halo': [255, 70, 200],
             'lueur': [[70, 20, 90], [255, 64, 200], [255, 226, 250]], 'anneaux': 'teintes',
             'papier': {'base': 'noir', 'fond': [9, 8, 13], 'encre': [250, 248, 255], 'guide': [230, 200, 255]}},
}
PAL_MED, PAL_TR = ['or', 'aurore', 'ocean', 'amethyste'], ['feu', 'boreale', 'cosmos', 'neon']
PAL_AFF = PAL_MED + (PAL_TR if T2B else [])           # les palettes de la page (avant 2b : celles du premier tour)
PAL_MODES = {'meditatif': PAL_MED, 'transe': PAL_TR if T2B else PAL_MED, 'dessin': PAL_AFF}
ANCIENNES = {}                                        # une palette retirée un jour : la plus proche
# le choix des couleurs : titre, aide, compteur lu à voix haute, messages
COUL_TXT = {
    'fr': {'palettes': 'Palettes', 'titre': 'Tes couleurs', 'aide': 'Touche une couleur pour l’ajouter ou la retirer, jusqu’à 10. Une palette remplit tout d’un coup.',
           'aide_d': 'Touche une couleur pour dessiner avec. Elle rejoint les couleurs au-dessus du cercle.',
           'un': '1 couleur choisie sur 10', 'n': '{n} couleurs choisies sur 10', 'max': '10 couleurs au plus : retire d’abord une couleur.',
           'min': 'Garde au moins une couleur.'},
    'en': {'palettes': 'Palettes', 'titre': 'Your colors', 'aide': 'Tap a color to add or remove it, up to 10. A palette fills them all at once.',
           'aide_d': 'Tap a color to draw with it. It joins the colors above the circle.',
           'un': '1 color chosen out of 10', 'n': '{n} colors chosen out of 10', 'max': '10 colors at most: remove one first.',
           'min': 'Keep at least one color.'},
    'es': {'palettes': 'Paletas', 'titre': 'Tus colores', 'aide': 'Toca un color para añadirlo o quitarlo, hasta 10. Una paleta los elige todos de una vez.',
           'aide_d': 'Toca un color para dibujar con él. Se suma a los colores sobre el círculo.',
           'un': '1 color elegido de 10', 'n': '{n} colores elegidos de 10', 'max': 'Como máximo 10 colores: quita uno antes.',
           'min': 'Deja al menos un color.'},
}
# leurs noms : chaque nom dit la couleur (écrits ici, chaque langue pour elle-même)
PAL_NOMS = {
    'fr': {'or': 'Marine et or', 'aurore': 'Arc-en-ciel', 'ocean': 'Paon', 'amethyste': 'Couchant',
           'feu': 'Feu', 'boreale': 'Aurore boréale', 'cosmos': 'Cosmos', 'neon': 'Néon'},
    'en': {'or': 'Navy and gold', 'aurore': 'Rainbow', 'ocean': 'Peacock', 'amethyste': 'Sunset',
           'feu': 'Fire', 'boreale': 'Northern lights', 'cosmos': 'Cosmos', 'neon': 'Neon'},
    'es': {'or': 'Marino y oro', 'aurore': 'Arcoíris', 'ocean': 'Pavo real', 'amethyste': 'Atardecer',
           'feu': 'Fuego', 'boreale': 'Aurora boreal', 'cosmos': 'Cosmos', 'neon': 'Neón'},
}
# les formes : celles de la méditation, celles de la transe (jusqu'à l'étape 2b, la transe garde celles de la méditation)
# 12-12 (Edouard : « tes styles ne ressemblent pas à de vrais mandalas, enlève Soleil ») : quatre vrais mandalas en tête,
# Joyau par défaut ; Lotus, Étoile et Entrelacs restent. Un ancien lien « soleil » ouvre le Rangoli (FAM_ANCIENNES).
FAM_VRAIS = ['joyau', 'tibetain', 'rangoli', 'henne']
FAM_MED = FAM_VRAIS + ['lotus', 'etoile', 'entrelacs']
FAM_ANCIENNES = {'soleil': 'rangoli'}
# 12-12 (Edouard : « respecte le style crayon, rajoute pastel, peinture avec trait pinceau visible ») : la technique du rendu,
# pour tous les styles et les trois modes, gardée d'une visite à l'autre
TECHNIQUES = ['crayon', 'pastel', 'peinture']
TECH_NOMS = {
    'fr': {'titre': 'Technique', 'aide': 'Le même mandala, au crayon de couleur, au pastel ou au pinceau.',
           'crayon': 'Crayon', 'pastel': 'Pastel', 'peinture': 'Peinture', 'dire': 'Technique : {t}.'},
    'en': {'titre': 'Technique', 'aide': 'The same mandala, in colored pencil, soft pastel or brush paint.',
           'crayon': 'Pencil', 'pastel': 'Pastel', 'peinture': 'Paint', 'dire': 'Technique: {t}.'},
    'es': {'titre': 'Técnica', 'aide': 'El mismo mandala, con lápiz de color, pastel o pincel.',
           'crayon': 'Lápiz', 'pastel': 'Pastel', 'peinture': 'Pintura', 'dire': 'Técnica: {t}.'},
}
# 12-12 (2g, Edouard : « qu'il puisse revenir en arrière s'il fait une erreur ») : annuler et rétablir, sur le dessin même
HIST_TXT = {
    'fr': {'groupe': 'Annuler ou rétablir', 'retablir': 'Rétablir', 'maj': 'Maj', 'annule': 'Dernier geste annulé.', 'retabli': 'Geste rétabli.'},
    'en': {'groupe': 'Undo or redo', 'retablir': 'Redo', 'maj': 'Shift', 'annule': 'Last step undone.', 'retabli': 'Step redone.'},
    'es': {'groupe': 'Deshacer o rehacer', 'retablir': 'Rehacer', 'maj': 'Mayús', 'annule': 'Último paso deshecho.', 'retabli': 'Paso rehecho.'},
}
# 12-12 (2a bis, Edouard : « option où forme et couleur changent automatiquement ») : la métamorphose, en Méditation et en Transe
EVO_TXT = {     # 2e : la même case dans les trois modes, juste sous le Mode ; l'aide dit ce qui se passe en Dessin
    'fr': {'titre': 'Métamorphose', 'case': 'Le mandala se transforme seul',
           'aide': 'Formes et couleurs changent en fondu pendant que le mandala tourne, sans quitter le style choisi.',
           'aide_d': 'Dès que tu t’arrêtes, ton dessin change de formes et de couleurs. Touche-le et il revient tel quel.',
           'on': 'Métamorphose activée. Le mandala va se transformer en tournant.',
           'on_d': 'Métamorphose activée. Ton dessin changera dès que tu t’arrêtes.', 'off': 'Métamorphose arrêtée.'},
    'en': {'titre': 'Metamorphosis', 'case': 'Let the mandala transform',
           'aide': 'Shapes and colors fade into new ones as the mandala turns, always in the style you chose.',
           'aide_d': 'As soon as you stop, your drawing changes its shapes and colors. Touch it and it comes back as it was.',
           'on': 'Metamorphosis on. The mandala will transform as it turns.',
           'on_d': 'Metamorphosis on. Your drawing will change as soon as you stop.', 'off': 'Metamorphosis off.'},
    'es': {'titre': 'Metamorfosis', 'case': 'El mandala se transforma solo',
           'aide': 'Formas y colores cambian en un fundido mientras el mandala gira, sin salir del estilo elegido.',
           'aide_d': 'En cuanto paras, tu dibujo cambia de formas y colores. Tócalo y vuelve tal como era.',
           'on': 'Metamorfosis activada. El mandala se transformará mientras gira.',
           'on_d': 'Metamorfosis activada. Tu dibujo cambiará en cuanto pares.', 'off': 'Metamorfosis detenida.'},
}
# 12-12 (2a ter, Edouard : « fonctionnalité mandala pour intensifier transe et méditation ») : les trois aides les plus fortes.
# Le trataka guidé (1 min sur le centre, 45 s les yeux fermés sur un écran noir, un retour doux), la respiration 5-5, le point au centre.
AIDES_TXT = {
    'fr': {'apf_titre': 'Approfondir', 'apf_souf': 'Respirer avec le mandala', 'apf_bindu': 'Point au centre',
           'apf_aide': 'Le mandala s’ouvre 5 s quand tu inspires et se referme 5 s quand tu expires. Le point au centre retient le regard.',
           'trk_bouton': 'Trataka guidé', 'trk_arreter': 'Arrêter le trataka', 'trk_x': 'Arrêter',
           'trk_debut': 'Trataka : fixe le point au centre, sans forcer. Cligne des yeux si besoin.',
           'trk_ferme': 'Ferme les yeux. Garde l’image du mandala en toi.', 'trk_ouvre': 'Ouvre doucement les yeux.',
           'trk_finit': 'Trataka terminé.', 'trk_stop': 'Trataka arrêté.',
           'trk_i_fixe': 'Fixe le centre · {t}', 'trk_i_yeux': 'Yeux fermés · {t}', 'trk_i_ouvre': 'Ouvre doucement les yeux',
           'souf_in': 'Inspire', 'souf_out': 'Expire',
           'souf_on': 'Respiration guidée : inspire quand le mandala s’ouvre, expire quand il se referme.', 'souf_off': 'Respiration guidée arrêtée.',
           'bindu_on': 'Point au centre affiché.', 'bindu_off': 'Point au centre retiré.'},
    'en': {'apf_titre': 'Go deeper', 'apf_souf': 'Breathe with the mandala', 'apf_bindu': 'Center point',
           'apf_aide': 'The mandala opens for 5 s as you breathe in and closes for 5 s as you breathe out. The center point holds your gaze.',
           'trk_bouton': 'Guided trataka', 'trk_arreter': 'Stop the trataka', 'trk_x': 'Stop',
           'trk_debut': 'Trataka: rest your gaze on the center point, without strain. Blink whenever you need.',
           'trk_ferme': 'Close your eyes. Keep the image of the mandala within you.', 'trk_ouvre': 'Gently open your eyes.',
           'trk_finit': 'Trataka complete.', 'trk_stop': 'Trataka stopped.',
           'trk_i_fixe': 'Gaze at the center · {t}', 'trk_i_yeux': 'Eyes closed · {t}', 'trk_i_ouvre': 'Gently open your eyes',
           'souf_in': 'Breathe in', 'souf_out': 'Breathe out',
           'souf_on': 'Guided breathing: breathe in as the mandala opens, breathe out as it closes.', 'souf_off': 'Guided breathing off.',
           'bindu_on': 'Center point on.', 'bindu_off': 'Center point off.'},
    'es': {'apf_titre': 'Profundizar', 'apf_souf': 'Respirar con el mandala', 'apf_bindu': 'Punto central',
           'apf_aide': 'El mandala se abre 5 s cuando inhalas y se cierra 5 s cuando exhalas. El punto central sostiene la mirada.',
           'trk_bouton': 'Trataka guiado', 'trk_arreter': 'Detener el trataka', 'trk_x': 'Detener',
           'trk_debut': 'Trataka: posa la mirada en el punto central, sin forzar. Parpadea cuando lo necesites.',
           'trk_ferme': 'Cierra los ojos. Guarda dentro de ti la imagen del mandala.', 'trk_ouvre': 'Abre los ojos con suavidad.',
           'trk_finit': 'Trataka terminado.', 'trk_stop': 'Trataka detenido.',
           'trk_i_fixe': 'Mira el centro · {t}', 'trk_i_yeux': 'Ojos cerrados · {t}', 'trk_i_ouvre': 'Abre los ojos con suavidad',
           'souf_in': 'Inhala', 'souf_out': 'Exhala',
           'souf_on': 'Respiración guiada: inhala cuando el mandala se abre, exhala cuando se cierra.', 'souf_off': 'Respiración guiada detenida.',
           'bindu_on': 'Punto central activado.', 'bindu_off': 'Punto central desactivado.'},
}
# 12-12 (retour sur la 2a) : en Dessin, « Commencer » dit ce qu'il fait
GO_DESSIN = {'fr': 'Lancer le son et le minuteur', 'en': 'Start sound and timer', 'es': 'Iniciar sonido y temporizador'}
FAM_TR8 = ['spirale', 'tourbillon', 'ondes', 'cristal']
FAMILLES = {'meditatif': FAM_MED, 'transe': FAM_VRAIS + FAM_TR8 if T2B else FAM_MED}   # 2b : les quatre vrais mandalas, puis les quatre formes de la transe
GABARITS = ['joyau', 'tibetain', 'rangoli', 'lotus', 'etoile', 'entrelacs'] + FAM_TR8   # les dix mandalas à colorier (2c)
STY_NOMS = {
    'fr': {'titre': 'Style', 'aide': 'Chaque nouveau mandala est une variante neuve du style choisi.',
           'joyau': 'Joyau', 'tibetain': 'Tibétain', 'rangoli': 'Rangoli', 'henne': 'Henné',
           'lotus': 'Lotus', 'etoile': 'Étoile', 'entrelacs': 'Entrelacs', 'soleil': 'Soleil',
           'spirale': 'Spirale', 'tourbillon': 'Tourbillon', 'ondes': 'Ondes', 'cristal': 'Cristal', 'hasard': 'Au hasard',
           'dire': 'Nouveau mandala, style {f}.'},
    'en': {'titre': 'Style', 'aide': 'Every new mandala is a fresh design in the style you pick.',
           'joyau': 'Jewel', 'tibetain': 'Tibetan', 'rangoli': 'Rangoli', 'henne': 'Henna',
           'lotus': 'Lotus', 'etoile': 'Star', 'entrelacs': 'Knotwork', 'soleil': 'Sun',
           'spirale': 'Spiral', 'tourbillon': 'Swirl', 'ondes': 'Ripples', 'cristal': 'Crystal', 'hasard': 'Surprise me',
           'dire': 'New mandala in {f} style.'},
    'es': {'titre': 'Estilo', 'aide': 'Cada mandala nuevo es una variante distinta del estilo elegido.',
           'joyau': 'Joya', 'tibetain': 'Tibetano', 'rangoli': 'Rangoli', 'henne': 'Henna',
           'lotus': 'Loto', 'etoile': 'Estrella', 'entrelacs': 'Entrelazado', 'soleil': 'Sol',
           'spirale': 'Espiral', 'tourbillon': 'Remolino', 'ondes': 'Ondas', 'cristal': 'Cristal', 'hasard': 'Al azar',
           'dire': 'Mandala nuevo, estilo {f}.'},
}
# le papier du dessin
PAPIERS = ['creme', 'blanc', 'noir']
PAP_NOMS = {
    'fr': {'titre': 'Papier', 'creme': 'Crème', 'blanc': 'Blanc', 'noir': 'Noir'},
    'en': {'titre': 'Paper', 'creme': 'Cream', 'blanc': 'White', 'noir': 'Black'},
    'es': {'titre': 'Papel', 'creme': 'Crema', 'blanc': 'Blanco', 'noir': 'Negro'},
}
# les outils du dessin : chaque trait se répète en symétrie, à l'encre et au crayon de couleur
OUTILS = ['encre', 'crayon', 'forme', 'ruban', 'petales', 'points'] + (['motifs', 'couronne', 'colorier'] if T2C else [])
OUT_NOMS = {
    'fr': {'titre': 'Outil', 'encre': 'Encre', 'crayon': 'Trait libre', 'forme': 'Forme', 'ruban': 'Ruban', 'petales': 'Pétales', 'points': 'Points',
           'motifs': 'Motifs', 'couronne': 'Couronne', 'colorier': 'Colorier'},
    'en': {'titre': 'Tool', 'encre': 'Ink', 'crayon': 'Freehand', 'forme': 'Shape', 'ruban': 'Ribbon', 'petales': 'Petals', 'points': 'Dots',
           'motifs': 'Motifs', 'couronne': 'Circle', 'colorier': 'Color in'},
    'es': {'titre': 'Herramienta', 'encre': 'Tinta', 'crayon': 'Trazo libre', 'forme': 'Forma', 'ruban': 'Cinta', 'petales': 'Pétalos', 'points': 'Puntos',
           'motifs': 'Motivos', 'couronne': 'Corona', 'colorier': 'Colorear'},
}
OUT_AIDE = {
    'fr': {'encre': 'Un trait d’encre de ta couleur, fin aux deux bouts', 'crayon': 'Un trait de couleur à main levée',
           'forme': 'Ta boucle, coloriée et cernée d’encre', 'ruban': 'Une bande coloriée et cernée d’encre',
           'petales': 'Une guirlande de feuilles', 'points': 'Des points qui diminuent',
           'motifs': 'Une forme posée en symétrie', 'couronne': 'Tout un rang d’un seul toucher', 'colorier': 'Un mandala à l’encre à colorier'},
    'en': {'encre': 'An ink line in your color, tapering at both ends', 'crayon': 'A freehand stroke of color',
           'forme': 'Your loop, colored in and outlined in ink', 'ruban': 'A colored band outlined in ink',
           'petales': 'A garland of leaves', 'points': 'Dots that get smaller',
           'motifs': 'A shape placed in symmetry', 'couronne': 'A whole ring in one tap', 'colorier': 'An ink mandala to color in'},
    'es': {'encre': 'Un trazo de tinta de tu color, fino en los extremos', 'crayon': 'Un trazo de color a mano alzada',
           'forme': 'Tu lazo, coloreado y perfilado en tinta', 'ruban': 'Una cinta coloreada y perfilada en tinta',
           'petales': 'Una guirnalda de hojas', 'points': 'Puntos que se hacen pequeños',
           'motifs': 'Una forma colocada en simetría', 'couronne': 'Toda una vuelta de un solo toque', 'colorier': 'Un mandala en tinta para colorear'},
}
# motifs (2c) : huit formes posées en symétrie ; couronnes (2c) : tout un rang d'un toucher
MOTIFS = ['lotus', 'goutte', 'feuille', 'pointe', 'anneau', 'rayon', 'vague', 'cristal']
MOT_NOMS = {
    'fr': {'lotus': 'Pétale de lotus', 'goutte': 'Goutte', 'feuille': 'Feuille', 'pointe': 'Pointe d’étoile', 'anneau': 'Anneau',
           'rayon': 'Rayon de soleil', 'vague': 'Vague', 'cristal': 'Cristal'},
    'en': {'lotus': 'Lotus petal', 'goutte': 'Drop', 'feuille': 'Leaf', 'pointe': 'Star point', 'anneau': 'Ring',
           'rayon': 'Sun ray', 'vague': 'Wave', 'cristal': 'Crystal'},
    'es': {'lotus': 'Pétalo de loto', 'goutte': 'Gota', 'feuille': 'Hoja', 'pointe': 'Punta de estrella', 'anneau': 'Anillo',
           'rayon': 'Rayo de sol', 'vague': 'Ola', 'cristal': 'Cristal'},
}
COURONNES = ['perles', 'petales', 'anneaux']
COU_NOMS = {
    'fr': {'perles': 'Perles', 'petales': 'Pétales', 'anneaux': 'Anneaux'},
    'en': {'perles': 'Beads', 'petales': 'Petals', 'anneaux': 'Rings'},
    'es': {'perles': 'Perlas', 'petales': 'Pétalos', 'anneaux': 'Anillos'},
}
DES_TXT = {
    'fr': {'motif': 'Motif', 'couronne': 'Couronne', 'gab': 'Mandala à colorier', 'csym': 'Colorier les zones pareilles ensemble',
           'motif_cn': 'Le réglage Trait change aussi sa taille.',
           'aide_motifs': 'Touche le cercle pour poser ton motif. Plus il est loin du centre, plus il est grand.',
           'aide_couronne': 'Touche le cercle : toute une couronne apparaît à cette distance du centre.',
           'aide_colorier': 'Touche une zone pour la colorier.', 'gab_dire': 'Mandala à colorier : {f}.'},
    'en': {'motif': 'Motif', 'couronne': 'Circle', 'gab': 'Mandala to color', 'csym': 'Fill matching areas together',
           'motif_cn': 'The Stroke setting changes its size too.',
           'aide_motifs': 'Tap the circle to place your motif. The farther from the center, the bigger it gets.',
           'aide_couronne': 'Tap the circle: a whole ring appears at that distance from the center.',
           'aide_colorier': 'Tap an area to color it in.', 'gab_dire': 'Mandala to color: {f}.'},
    'es': {'motif': 'Motivo', 'couronne': 'Corona', 'gab': 'Mandala para colorear', 'csym': 'Colorear juntas las zonas iguales',
           'motif_cn': 'El ajuste Trazo también cambia su tamaño.',
           'aide_motifs': 'Toca el círculo para colocar tu motivo. Cuanto más lejos del centro, más grande.',
           'aide_couronne': 'Toca el círculo: aparece una corona entera a esa distancia del centro.',
           'aide_colorier': 'Toca una zona para colorearla.', 'gab_dire': 'Mandala para colorear: {f}.'},
}
# la couleur du crayon (dessin) : toujours visible sous le dessin ; elle ne change que si on en touche une autre
PC_TXT = {
    'fr': {'titre': 'Ta couleur', 'aide': 'Elle ne change que si tu en touches une autre.', 'encre': 'Encre',
           'dire': 'Ta couleur : {c}.', 'pk': 'Ta couleur : {c}. Aller aux couleurs'},
    'en': {'titre': 'Your color', 'aide': 'It only changes when you tap another one.', 'encre': 'Ink',
           'dire': 'Your color: {c}.', 'pk': 'Your color: {c}. Go to the colors'},
    'es': {'titre': 'Tu color', 'aide': 'Solo cambia si tocas otro.', 'encre': 'Tinta',
           'dire': 'Tu color: {c}.', 'pk': 'Tu color: {c}. Ir a los colores'},
}
DUREES = [3, 5, 10, 15, 20]   # 12-12 (Edouard) : 15 et 20 min ; 5 min par défaut (DEFAUT)
SONS = ['aucun', 'bols', 'monocorde', 'aum']
SYMS = [6, 8, 12, 16]
TRAITS = ['fin', 'moyen', 'large']
VITESSES = [0.5, 0.75, 1, 1.5, 2, 3, 4, 6, 8, 10, 15, 20]
DEFAUT = {'mode': 'meditatif', 'duree': 5, 'son': 'bols', 'sym': 8, 'trait': 'moyen', 'mat': 'petales', 'papier': 'creme',
          'pals': {'meditatif': 'aurore', 'transe': 'cosmos' if T2B else 'aurore', 'dessin': 'aurore'}, 'style': 'joyau',
          'motif': 'lotus', 'couronne': 'perles', 'gab': 'joyau', 'tech': 'crayon'}
# la sélection de la première visite (premier tour) : l'Arc-en-ciel sans safran ni violet, les deux teintes les plus
# proches de leurs voisines à l'œil ; 8 couleurs sur 10. Le bouton « Arc-en-ciel » remplit toujours ses 10 couleurs.
# La transe (2b) prend toutes les couleurs de sa palette.
DEFAUT_COUL = ['vermillon', 'orange', 'jaune', 'tilleul', 'emeraude', 'turquoise', 'roi', 'magenta']
COUL_DEFAUT = {'meditatif': DEFAUT_COUL, 'transe': [] if T2B else DEFAUT_COUL, 'dessin': DEFAUT_COUL}
# séances de l'app proposées à la fin, selon le mode
SEANCES = {'meditatif': ['3emeoe05', 'appren04', 'tradi02'], 'transe': ['consci03', '3emeoe05', 'corpsc04'],
           'dessin': ['3emeoe05', 'corpsc04', 'appren04']}

# la vitesse : chaque langue écrite pour elle-même
VIT = {
    'fr': {'titre': 'Vitesse du mouvement', 'lent': 'Lent', 'vite': 'Rapide',
           'txt': ['×0,5', '×0,75', '×1', '×1,5', '×2', '×3', '×4', '×6', '×8', '×10', '×15', '×20'],
           'dire': ['deux fois plus lent', 'un peu plus lent', 'vitesse normale', '1,5 fois plus vite', '2 fois plus vite',
                    '3 fois plus vite', '4 fois plus vite', '6 fois plus vite', '8 fois plus vite', '10 fois plus vite',
                    '15 fois plus vite', '20 fois plus vite']},
    'en': {'titre': 'Motion speed', 'lent': 'Slow', 'vite': 'Fast',
           'txt': ['×0.5', '×0.75', '×1', '×1.5', '×2', '×3', '×4', '×6', '×8', '×10', '×15', '×20'],
           'dire': ['half speed', 'a little slower', 'normal speed', '1.5 times faster', 'twice as fast', '3 times faster', '4 times faster',
                    '6 times faster', '8 times faster', '10 times faster', '15 times faster', '20 times faster']},
    'es': {'titre': 'Velocidad del movimiento', 'lent': 'Lento', 'vite': 'Rápido',
           'txt': ['×0,5', '×0,75', '×1', '×1,5', '×2', '×3', '×4', '×6', '×8', '×10', '×15', '×20'],
           'dire': ['a mitad de velocidad', 'un poco más lento', 'velocidad normal', '1,5 veces más rápido', 'el doble de rápido',
                    '3 veces más rápido', '4 veces más rápido', '6 veces más rápido', '8 veces más rápido', '10 veces más rápido',
                    '15 veces más rápido', '20 veces más rápido']},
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
.md-cv{position:absolute;inset:0;width:100%;height:100%;display:block;border-radius:50%;transition:opacity .3s ease}
.md-prep .md-cv{opacity:.62;transition:opacity .35s ease .12s}
.md button,.md label{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
.md .ot-seg label{transition:transform .09s,background .15s,border-color .15s,color .15s}
.md .ot-seg label:active{transform:scale(.95);border-color:#d4af6a;background:rgba(212,175,106,.28)}
.md button:active{filter:brightness(1.35)}
.md-enr[aria-busy=true]{opacity:.55}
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
.md-ur{position:absolute;left:2%;bottom:2%;display:flex;gap:8px}
.md-ur button{display:flex;align-items:center;justify-content:center;width:44px;height:44px;padding:0;border-radius:50%;cursor:pointer;
 border:1px solid rgba(243,217,164,.38);background:radial-gradient(circle at 40% 30%,rgba(255,236,196,.14),rgba(12,11,26,.62) 62%);color:#fff7e8;
 -webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);box-shadow:0 4px 14px rgba(0,0,0,.5),inset 0 1px 0 rgba(255,240,206,.14);transition:border-color .15s,background .15s,opacity .15s}
.md-ur button:hover:not(:disabled){border-color:var(--gold);background:radial-gradient(circle at 40% 30%,rgba(255,236,196,.26),rgba(40,30,20,.66) 62%)}
.md-ur button:disabled{opacity:.45;cursor:default;box-shadow:0 2px 8px rgba(0,0,0,.35)}
.md-ur svg{width:22px;height:22px;filter:drop-shadow(0 1px 1px rgba(0,0,0,.6))}
.md-ur button:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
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
.md:not([data-mode=meditatif]) .md-cm,.md:not([data-mode=transe]) .md-ct,.md[data-mode=dessin] .md-apf,.md[data-mode=dessin] .md-trk{display:none!important}
.md-r{display:grid;gap:18px;min-width:0}
.md-r fieldset{border:0;margin:0;padding:0;min-width:0}
.md-r legend{padding:0;margin:0 0 9px}
.md-modes label{padding-left:7px}
.md-modes label img,.md-sons label img{width:28px;height:28px;margin:0;border:0;border-radius:0;flex:none;object-fit:contain;filter:drop-shadow(0 1px 2px rgba(0,0,0,.55))}
.md-sons label img{width:30px;height:30px}
.md-sons label img:not(.md-ic){border-radius:50%;object-fit:cover}
.md-modes input:checked+label img,.md-sons input:checked+label img.md-ic{filter:drop-shadow(0 1px 2px rgba(0,0,0,.55)) drop-shadow(0 0 6px rgba(243,217,164,.45))}
.md-prudence{margin:9px 0 0;font-size:13px;line-height:1.45;color:var(--dim)}
.md-pals label,.md-styles label,.md-techs label,.md-paps label,.md-outs label,.md-mots label,.md-cous label,.md-gabs label{padding-left:7px}
.md-pals [hidden]{display:none!important}
.md-st,.md-pp,.md-ou,.md-mo,.md-cr{width:22px;height:22px;flex:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}
.md-r input:checked+label .md-st,.md-paps input:checked+label svg,.md-outs input:checked+label svg,.md-mots input:checked+label svg,.md-cous input:checked+label svg{filter:drop-shadow(0 1px 2px rgba(0,0,0,.6)) drop-shadow(0 0 5px rgba(var(--md-h),.6))}
.md-styles+.md-cn,.md-techs+.md-cn,.md-aides+.md-cn,.md-evos~.md-cn{margin:9px 0 0}
.md-pt{width:22px;height:22px;flex:none;filter:drop-shadow(0 1px 2px rgba(0,0,0,.6))}
.md-pals input:checked+label .md-pt{filter:drop-shadow(0 1px 2px rgba(0,0,0,.6)) drop-shadow(0 0 5px rgba(var(--md-h),.6))}
.md-cpt{display:inline-block;margin-left:6px;padding:3px 8px;border:1px solid rgba(var(--md-h),.45);border-radius:99px;background:rgba(var(--md-h),.1);
 font:600 12px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:0;text-transform:none;color:#fff7e8;font-variant-numeric:tabular-nums;vertical-align:1px}
.md-cn{margin:0 0 10px;font-size:13px;line-height:1.45;color:var(--dim)}
.md-nu{display:flex;flex-wrap:wrap;gap:5px;max-width:450px}
.md-co{position:relative;width:40px;height:40px;padding:0;border:0;border-radius:50%;background:none;cursor:pointer;-webkit-tap-highlight-color:transparent;
 transition:transform .15s,opacity .15s,filter .15s}
.md-co::before{content:"";position:absolute;inset:7px;border-radius:50%;background:var(--c);box-shadow:inset 0 -3px 5px rgba(0,0,0,.35)}
.md-co canvas{position:absolute;inset:0;width:100%;height:100%;transition:transform .15s}
.md-co[aria-pressed=false]{opacity:.72}.md-co[aria-pressed=false] canvas,.md-co[aria-pressed=false]::before{transform:scale(.84)}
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
.md-om{display:none}
.md[data-mat=motifs] .md-om-motifs,.md[data-mat=couronne] .md-om-couronne,.md[data-mat=colorier] .md-om-colorier{display:block}
.md[data-mat=colorier] .md-o-tr{display:none}
.md-evos label{padding:6px 15px;white-space:normal;text-align:center;line-height:1.2}
.md-tr{display:inline-block;width:var(--s);height:var(--s);border-radius:50%;flex:none;
 background:radial-gradient(circle at 34% 30%,#fffdf6 0,#f4e8cc 28%,#cfae6c 70%,#7c5a26 100%);box-shadow:0 1px 2px rgba(0,0,0,.65),0 0 5px rgba(243,217,164,.35)}
.md-sons label{padding-left:6px}
.md-pc{display:flex;flex-direction:column;align-items:center;gap:2px;width:min(100%,480px);margin:0 0 -6px}
.md-pc-t{display:flex;align-items:baseline;justify-content:center;flex-wrap:wrap;gap:0 8px;margin:0;min-width:0;text-align:center}
.md-pc-t .ot-k{margin:0}
.md-pcn{font:600 15px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#fff7e8}
.md-pcl{display:flex;flex-wrap:wrap;justify-content:center;gap:0;max-width:100%}
.md-pk{position:relative;width:40px;height:40px;padding:0;border:0;border-radius:50%;background:none;cursor:pointer;-webkit-tap-highlight-color:transparent}
.md-pk canvas{position:absolute;inset:4px;width:32px;height:32px;transition:transform .15s}
.md-pk[aria-checked=false] canvas{transform:scale(.86)}
.md-pk[aria-checked=false]:hover canvas{transform:scale(.96)}
.md-pk[aria-checked=true]::after{content:"";position:absolute;inset:1px;border-radius:50%;border:2.5px solid #F3D9A4;box-shadow:0 0 8px rgba(243,217,164,.6)}
.md .md-pk:focus-visible{outline:2px solid #F3D9A4;outline-offset:1px}
.md-pulse .md-pk[aria-checked=true] canvas{animation:md-pulse .5s ease-out}
@keyframes md-pulse{0%{transform:scale(.8)}60%{transform:scale(1.07)}100%{transform:scale(1)}}
.md[data-pap=clair] .md-aide{color:rgba(56,34,24,.88);text-shadow:0 1px 8px rgba(255,248,234,.95)}
.md .ot-range{height:44px}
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
.md.md-fs{position:fixed;inset:0;z-index:150;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;gap:10px;padding:max(14px,env(safe-area-inset-top)) 14px max(14px,env(safe-area-inset-bottom));
 background:radial-gradient(70% 60% at 50% 45%,rgba(var(--md-h),.12),rgba(6,6,16,0) 70%),#07060f;overflow-x:hidden;overflow-y:auto;overscroll-behavior:contain}
.md.md-fs .md-r,.md.md-fs .md-fin{display:none!important}
.md.md-fs .md-g{gap:12px;width:100%}
.md.md-fs>.md-g{margin:auto 0}
.md.md-fs .md-scene{width:min(96vw,calc(100vh - var(--md-reste,176px)));width:min(96vw,calc(100dvh - var(--md-reste,176px)))}
.md.md-fs[data-mode=dessin] .md-scene{width:min(96vw,max(200px,calc(100vh - var(--md-reste,300px))));width:min(96vw,max(200px,calc(100dvh - var(--md-reste,300px))))}
.md.md-fs[data-mode=dessin][data-etat=repos] .md-info{display:none}
.md[data-mode=dessin]:not([data-etat=cours]):not([data-etat=pause]):not([data-mat=colorier]) .md-info{display:none}
.md.md-fs .md-pc{margin:0}
@media(max-width:600px){.md.md-fs[data-mode=dessin] .md-enr{width:44px;min-height:44px;padding:0;gap:0;justify-content:center;font-size:0}}
.md.md-fs .md-pe{position:fixed;top:max(14px,env(safe-area-inset-top));right:14px;bottom:auto}
.md.md-fs.md-calme .md-cmd,.md.md-fs.md-calme .md-act,.md.md-fs.md-calme .md-info,.md.md-fs.md-calme .md-pe,.md.md-fs.md-calme .md-ur{opacity:0;pointer-events:none}
.md.md-fs.md-calme{cursor:none}
.md.md-fs .md-cmd,.md.md-fs .md-act,.md.md-fs .md-info,.md.md-fs .md-pe,.md.md-fs .md-ur{transition:opacity .6s}
html.md-fs-on{overflow:hidden}
html.md-fs-on .ot-card.ot-mandala{z-index:150}
.md:fullscreen{width:100%;height:100%}
@media(min-width:821px){.md-g{position:sticky;top:76px}.md.md-fs .md-g{position:static}}
@media(max-width:820px){.md{grid-template-columns:1fr;gap:22px}.md-scene,.md-pc{width:min(92vw,430px)}.md-fin{grid-column:1;grid-row:auto}}
@media(max-width:380px){.md-mini{padding:0 12px 0 8px;font-size:13px}}
@media(prefers-reduced-motion:reduce){.md.md-fs .md-cmd,.md.md-fs .md-act,.md.md-fs .md-info,.md.md-fs .md-pe,.md.md-fs .md-ur{transition:none}.md-vit{display:none}.md-pulse .md-pk canvas{animation:none}.md-pk canvas,.md-co canvas{transition:none}}
.md-i2{display:block;color:var(--gold);font-weight:600}
.md-i1:empty+.md-i2{margin-top:0}
.md-souffle{position:absolute;left:50%;bottom:7%;transform:translateX(-50%);margin:0;padding:5px 15px;border-radius:999px;background:rgba(12,9,22,.62);border:1px solid rgba(243,217,164,.28);
 color:#f6e7c6;font:600 12.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;white-space:nowrap;opacity:0;transition:opacity .8s;pointer-events:none}
.md-souffle.on{opacity:1}
.md-noir{position:fixed;inset:0;z-index:2147483000;background:#000;opacity:0;transition:opacity 3s ease;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:14px;
 padding:0 16px max(28px,env(safe-area-inset-bottom))}
.md-noir.on{opacity:1}
.md-noir:not(.on){pointer-events:none}
.md-noir>*{opacity:0;transition:opacity .4s}
.md-noir.on>*{opacity:1;transition:opacity 1s 2.4s}
.md-noir[hidden]{display:none}
.md-noir-t{margin:0;min-height:20px;color:#8a847a;font:14px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;font-variant-numeric:tabular-nums}
.md-noir-x{min-height:44px;padding:0 22px;border-radius:999px;border:1px solid rgba(255,255,255,.26);background:transparent;color:#a39d92;font:600 14px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer}
.md-noir-x:hover{border-color:rgba(255,255,255,.45);color:#cfc8bb}
.md-noir-x:focus-visible{outline:2px solid #a39d92;outline-offset:3px}
@media (prefers-reduced-motion:reduce){.md-souffle{transition:none}}
/* 2h (12-12) : la place sert. Ordinateur : le mandala grand à gauche, entier à l'écran avec ses boutons (même taille dans les
   trois modes : rien ne bouge quand on change de mode) ; les réglages en deux colonnes à droite (Mode, puis la Métamorphose
   juste dessous). Tablette debout : deux colonnes sous le mandala. Téléphone : la même page, les couleurs du crayon en deux
   rangées égales. Toutes les cibles font au moins 44 px. */
.md .ot-seg>label{min-height:44px;min-width:44px}
.md-dur{container-type:inline-size}
.md .ot-seg.md-durs{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px;max-width:440px}
.md .ot-seg.md-durs>label{grid-column:span 2;padding:0 2px;white-space:nowrap}
.md .ot-seg.md-durs>input:nth-of-type(n+4)+label{grid-column:span 3}
@container (min-width:310px){.md .ot-seg.md-durs{grid-template-columns:repeat(5,minmax(0,1fr))}.md .ot-seg.md-durs>label,.md .ot-seg.md-durs>input:nth-of-type(n+4)+label{grid-column:auto}}
.md-mini{min-height:44px}
.md-co,.md-pk{width:44px;height:44px}
.md-pk canvas{inset:5px;width:34px;height:34px}
@media(min-width:601px){
 .md-r{display:block;columns:2 250px;column-gap:32px}
 .md-r fieldset{break-inside:avoid;margin:0 0 18px}
 .md-dessin{display:contents}
}
@media(min-width:601px) and (max-width:820px){.md-scene{width:clamp(300px,min(92vw,100vh - 220px),560px)}}
@media(min-width:821px){
 #outil.ot-stage{max-width:1680px}
 .md{--md-s:clamp(380px,min(100vh - 315px,46vw),820px);grid-template-columns:var(--md-s) minmax(0,1fr);align-items:start;gap:26px 44px}
 .md-g{gap:10px}
 .md-g .md-scene{width:100%}
}
@media(max-width:600px){.md-pcl{max-width:230px}}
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
CADENAS = (_riche('M7.6 10.6V7.2a4.4 4.4 0 0 1 8.5-1.6l-1.9.8A2.4 2.4 0 0 0 9.6 7.2v3.4zM5.4 10.6h13.2v10H5.4z', 'md-or-lk1', 'o', 'M6.6 12v7.4')
           + _riche('M7.6 10.6V7.6a4.4 4.4 0 0 1 8.8 0v3h-2v-3a2.4 2.4 0 0 0-4.8 0v3zM5.4 10.6h13.2v10H5.4z', 'md-or-lk2', 'q', 'M6.6 12v7.4'))
ANNULER = _riche('M9.5 4.5 3.5 10l6 5.5V12h4.1c2.3 0 4 1.5 4 3.5s-1.7 3.5-4 3.5H11v3h2.6c4.1 0 7.2-2.8 7.2-6.5S17.7 9 13.6 9H9.5z',
                 'md-or-an', reflet='M5 10l3.6-3.3M10.6 10h3')
# 2g : rétablir, la même flèche tournée vers la droite (le dégradé est vertical : le miroir ne le change pas)
RETABLIR = ANNULER.replace('md-or-an', 'md-or-re').replace('<path d=', '<path transform="matrix(-1 0 0 1 24 0)" d=')


# les petites images des styles, des papiers et des outils : encre et couleurs franches sur un rond de papier crème, 22 px
_EN = '#3a2418'                                        # l'encre
_DISQUE = f'<circle cx="12" cy="12" r="11.2" fill="#f1e2c4" stroke="{_EN}" stroke-width=".8"/>'


def _svg(cls, corps, defs=''):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            + (f'<defs>{defs}</defs>' if defs else '') + _DISQUE + corps + '</svg>')


def _anneaux():
    """Trois anneaux entrelacés : chacun passe sur un autre et sous le troisième (anneaux borroméens)."""
    import math
    R, d0, f = 4.4, 3.3, lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')
    cs = [(12 + d0 * math.cos(math.radians(a)), 12 + d0 * math.sin(math.radians(a))) for a in (-90, 30, 150)]
    cols = ['#e0563c', '#2a5ecc', '#2e9a5c']
    bande = lambda d, c: (f'<path d="{d}" fill="none" stroke="{_EN}" stroke-width="3.2"/>'
                          f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.9"/>')
    rond = lambda q: f'M{f(q[0] - R)} {f(q[1])}a{R} {R} 0 1 0 {f(2 * R)} 0a{R} {R} 0 1 0 {f(-2 * R)} 0'
    out = bande(rond(cs[2]), cols[2]) + bande(rond(cs[1]), cols[1]) + bande(rond(cs[0]), cols[0])
    (ax, ay), (cx, cy) = cs[0], cs[2]                  # le troisième repasse sur le premier, à leurs deux croisements
    dx, dy = cx - ax, cy - ay
    d = math.hypot(dx, dy)
    h = math.sqrt(R * R - d * d / 4)
    mx, my = (ax + cx) / 2, (ay + cy) / 2
    for s in (1, -1):
        px, py = mx - s * h * dy / d, my + s * h * dx / d
        a = math.atan2(py - cy, px - cx)
        p0 = (cx + R * math.cos(a - 0.42), cy + R * math.sin(a - 0.42))
        p1 = (cx + R * math.cos(a + 0.42), cy + R * math.sin(a + 0.42))
        out += bande(f'M{f(p0[0])} {f(p0[1])}A{R} {R} 0 0 1 {f(p1[0])} {f(p1[1])}', cols[2])
    return out


def _spirale():
    import math
    pts = []
    for i in range(43):
        th = i / 42 * 3.2 * math.pi
        r = 0.25 + 0.3 * th
        pts.append(f'{12 + r * math.cos(th):.2f} {12 + r * math.sin(th):.2f}')
    return 'M' + 'L'.join(pts)


STY_ICONES = {
    'lotus': _svg('md-st',
                  ''.join(f'<use href="#md-st-lc" transform="rotate({22.5 + i * 45} 12 12)" fill="#2a5ecc" stroke="{_EN}" stroke-width=".6"/>' for i in range(8))
                  + ''.join(f'<use href="#md-st-lp" transform="rotate({i * 45} 12 12)" fill="{("#e0563c", "#f2a52a")[i % 2]}" stroke="{_EN}" stroke-width=".65"/>' for i in range(8))
                  + f'<circle cx="12" cy="12" r="2.3" fill="#22a8a4" stroke="{_EN}" stroke-width=".65"/><circle cx="11.3" cy="11.3" r=".7" fill="#fffaf0" opacity=".85"/>',
                  '<path id="md-st-lp" d="M12 11.4C10.3 9.6 10.1 6.5 12 3.4c1.9 3.1 1.7 6.2 0 8z"/>'
                  '<path id="md-st-lc" d="M12 11.4C10.9 10 10.8 8.2 12 6.2c1.2 2 1.1 3.8 0 5.2z"/>'),
    'etoile': _svg('md-st',
                   f'<circle cx="12" cy="12" r="7.6" fill="none" stroke="{_EN}" stroke-width=".5"/>'
                   + ''.join(f'<g transform="rotate({45 + i * 90} 12 12)"><use href="#md-st-sl" fill="#d0811a"/><use href="#md-st-sr" fill="#f6c457"/></g>' for i in range(4))
                   + ''.join(f'<g transform="rotate({i * 90} 12 12)"><use href="#md-st-el" fill="#1f4fae"/><use href="#md-st-er" fill="#6d9be6"/></g>' for i in range(4))
                   + f'<circle cx="12" cy="12" r="1.5" fill="#e0563c" stroke="{_EN}" stroke-width=".55"/>',
                   f'<path id="md-st-el" d="M12 12 10.3 10.3 12 2.4z" stroke="{_EN}" stroke-width=".55" stroke-linejoin="round"/>'
                   f'<path id="md-st-er" d="M12 12 13.7 10.3 12 2.4z" stroke="{_EN}" stroke-width=".55" stroke-linejoin="round"/>'
                   f'<path id="md-st-sl" d="M12 12 10.6 10.6 12 5.2z" stroke="{_EN}" stroke-width=".55" stroke-linejoin="round"/>'
                   f'<path id="md-st-sr" d="M12 12 13.4 10.6 12 5.2z" stroke="{_EN}" stroke-width=".55" stroke-linejoin="round"/>'),
    'entrelacs': _svg('md-st', _anneaux()),
    'soleil': _svg('md-st',
                   ''.join(f'<use href="#md-st-rs" transform="rotate({22.5 + i * 45} 12 12)"/>' for i in range(8))
                   + ''.join(f'<use href="#md-st-rl" transform="rotate({i * 45} 12 12)"/>' for i in range(8))
                   + f'<circle cx="12" cy="12" r="4.7" fill="#f6b52a" stroke="{_EN}" stroke-width=".7"/>'
                   + f'<path d="{_spirale()}" fill="none" stroke="{_EN}" stroke-width=".6" stroke-linecap="round"/>',
                   f'<path id="md-st-rl" d="M10.6 7.2 12 1.3l1.4 5.9z" fill="#e0563c" stroke="{_EN}" stroke-width=".55" stroke-linejoin="round"/>'
                   f'<path id="md-st-rs" d="M10.9 7.3 12 3.6l1.1 3.7z" fill="#f2a52a" stroke="{_EN}" stroke-width=".55" stroke-linejoin="round"/>'),
    'hasard': _svg('md-st',
                   f'<g transform="rotate(-14 12 12)"><rect x="6.1" y="6.1" width="11.8" height="11.8" rx="2.4" fill="#fffaf0" stroke="{_EN}" stroke-width=".85"/>'
                   + ''.join(f'<circle cx="{x}" cy="{y}" r="1.3" fill="{c}" stroke="{_EN}" stroke-width=".4"/>' for x, y, c in [
                       (8.9, 8.9, '#e0563c'), (15.1, 8.9, '#2a5ecc'), (12, 12, '#f2a52a'), (8.9, 15.1, '#2e9a5c'), (15.1, 15.1, '#d23c8c')])
                   + '</g>'),
}


def _feuille(fond, bord, hach):
    return (f'<svg class="md-pp" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            f'<path d="M5.5 3h9.2L19 7.3V21H5.5z" fill="{fond}" stroke="{bord}" stroke-width=".9" stroke-linejoin="round"/>'
            f'<path d="M14.7 3v4.3H19" fill="none" stroke="{bord}" stroke-width=".9" stroke-linejoin="round"/>'
            f'<path d="M8.2 17.6l3.1-5.5M10.3 18.2l3.3-5.9M12.6 18.3l3-5.3" stroke="{hach}" stroke-width="1.5" stroke-linecap="round"/></svg>')


PAP_ICONES = {'creme': _feuille('#efdcb6', _EN, '#e0563c'), 'blanc': _feuille('#fbf8f1', _EN, '#2a5ecc'), 'noir': _feuille('#1c1a20', '#efe8d8', '#f2a52a')}
_FEUILLE = 'M0 0c1.1-1.5 3.3-1.7 4.8 0-1.5 1.7-3.7 1.5-4.8 0z'
OUT_ICONES = {
    'encre': _svg('md-ou', '<path d="M5.2 16.6c2.7-.3 4.6-2.6 6.4-5.3 1.8-2.6 3.8-4.6 7.4-5-2.9 1.4-4.5 3.4-6.1 5.9-1.7 2.6-3.9 4.4-7.7 4.4z" fill="#241510"/>'),
    'crayon': _svg('md-ou', '<path d="M6.6 16.8 10 9.8M9.1 17.6l3.5-7.2M11.7 18.1l3.5-7.2M14.4 18.1l3-6.1" stroke="#ee7a26" stroke-width="1.7" stroke-linecap="round"/>'
                            '<path d="M7.9 17.4l3.1-6.4M10.5 17.9l3.2-6.6M13.1 18.2l3-6.1" stroke="#f6b05a" stroke-width=".8" stroke-linecap="round" opacity=".85"/>'),
    'forme': _svg('md-ou', f'<path d="M7.2 9.2c1.6-3.2 6.4-4.2 9.3-1.9 2.8 2.2 2.5 6.7-.5 8.7-3 2-7.4 1.5-9-1.3-.9-1.6-.7-3.7.2-5.5z" fill="#22a8a4" stroke="{_EN}" stroke-width=".9"/>'
                           '<ellipse cx="11" cy="9.4" rx="2.3" ry="1.2" fill="#fffaf0" opacity=".5"/>'),
    'ruban': _svg('md-ou', f'<path d="M3.9 13.6c2.6-3.5 5.2-3.5 7.8 0s5.2 3.5 7.8 0l.9 2.4c-2.9 3.6-5.8 3.6-8.7 0s-5-3.4-7.4-.2z" fill="#d23c8c" stroke="{_EN}" stroke-width=".8" stroke-linejoin="round"/>'
                           f'<path d="M4.5 14.8c2.5-3.2 4.9-3.1 7.4.1s4.9 3.3 7.8.1" fill="none" stroke="{_EN}" stroke-width=".45" opacity=".6"/>'),
    'petales': _svg('md-ou', f'<path d="M6.2 18.2C9 15.6 12.4 11.4 17.8 6.6" fill="none" stroke="{_EN}" stroke-width=".8" stroke-linecap="round"/>'
                             + ''.join(f'<path d="{_FEUILLE}" transform="translate({x} {y}) rotate({a})" fill="{c}" stroke="{_EN}" stroke-width=".55"/>' for x, y, a, c in [
                                 (9.1, 15.4, -100, '#2e9a5c'), (11.3, 13.1, 8, '#8cc850'), (13.6, 10.8, -100, '#2e9a5c'), (15.8, 8.5, 8, '#8cc850'), (17.6, 6.8, -45, '#2e9a5c')])),
    'points': _svg('md-ou', ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{_EN}" stroke-width=".7"/><circle cx="{x - r * .35:.2f}" cy="{y - r * .35:.2f}" r="{r * .3:.2f}" fill="#fffaf0" opacity=".85"/>'
                                    for x, y, r, c in [(7.4, 15.8, 2.9, '#e0402e'), (12.4, 11.7, 2.3, '#f2a52a'), (16.6, 8.2, 1.7, '#2a5ecc')])),
}


def _img(c, cle, cls=''):
    nom, t, txt = ICONES[cle]
    alt, titre = txt[c.lang]
    b = IMG + nom
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{b}-{t}.webp" srcset="{b}-{t}.webp 1x, {b}-{2 * t}.webp 2x" '
            f'width="{t}" height="{t}" alt="{c.E(alt)}" title="{c.E(titre)}" loading="lazy" decoding="async" data-nosm>')



def pastille(k):
    """La pastille d'une palette : une petite rosace de 8 pétales de ses couleurs, sur son papier et à son encre, cerclée d'or.
    Un seul pétale et un seul modelé (clair à la pointe, sombre au cœur) servent aux huit : le SVG reste léger."""
    v = PALETTES[k]
    t = [NU[q] for q in v['coul']]
    hx = lambda c: '#%02x%02x%02x' % tuple(max(0, min(255, int(q))) for q in c)
    cs = [t[(i * len(t)) // 8] for i in range(8)]
    fond, encre = (hx(v['papier']['fond']), hx(v['papier']['encre'])) if 'papier' in v else ('#140f22', '#24140a')   # premier tour
    p = f'md-pt-{k}'
    defs = (f'<path id="{p}-p" d="M12 11.6C10.1 9.6 9.9 6.2 12 2.6c2.1 3.6 1.9 7 0 9z"/>'
            f'<linearGradient id="{p}-s" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/>'
            f'<stop offset=".55" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".4"/></linearGradient>'
            f'<radialGradient id="{p}-o" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#FFF6DA"/><stop offset=".45" stop-color="#E4BC6C"/>'
            f'<stop offset="1" stop-color="#7E5420"/></radialGradient>')
    petales = ''.join(f'<g transform="rotate({i * 45} 12 12)"><use href="#{p}-p" fill="{hx(c)}"/>'
                      f'<use href="#{p}-p" fill="url(#{p}-s)" stroke="{encre}" stroke-width=".45"/></g>' for i, c in enumerate(cs))
    return (f'<svg class="md-pt" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs>{defs}</defs>'
            f'<circle cx="12" cy="12" r="11.2" fill="{fond}" stroke="url(#{p}-o)" stroke-width="1.2"/>{petales}'
            f'<circle cx="12" cy="12" r="2.7" fill="url(#{p}-o)" stroke="{encre}" stroke-width=".45"/>'
            f'<circle cx="11.2" cy="11.2" r=".8" fill="#fffbe9" opacity=".85"/></svg>')


# ── les petites images ajoutées le 12-12 : formes de la transe (papier noir), motifs, couronnes, nouveaux outils ──
import math as _m

_EC = '#f4ead6'                                          # l'encre claire (papier noir)
_DISQUE_N = f'<circle cx="12" cy="12" r="11.2" fill="#17121f" stroke="{_EC}" stroke-width=".8"/>'


def _n(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def _poly(pts, ferme=True):
    return 'M' + 'L'.join(f'{_n(x)} {_n(y)}' for x, y in pts) + ('Z' if ferme else '')


def _svgN(cls, corps, defs=''):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            + (f'<defs>{defs}</defs>' if defs else '') + _DISQUE_N + corps + '</svg>')


def _effile(centre, w0, w1=0.08):
    """Une forme effilée le long d'une ligne (tête ronde au début, pointe au bout) : la virgule, la goutte qui s'enroule."""
    n = len(centre)
    g, d = [], []
    for i, (x, y) in enumerate(centre):
        a, b = centre[max(0, i - 1)], centre[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = _m.hypot(dx, dy) or 1
        t = i / (n - 1)
        w = w1 + (w0 - w1) * (1 - t) ** 0.8
        g.append((x - dy / l * w, y + dx / l * w))
        d.append((x + dy / l * w, y - dx / l * w))
    x0, y0 = centre[0]
    a0 = _m.atan2(g[0][1] - y0, g[0][0] - x0)
    tete = [(x0 + w0 * _m.cos(a0 + k * _m.pi / 10), y0 + w0 * _m.sin(a0 + k * _m.pi / 10)) for k in range(1, 10)]
    return _poly(g[::-1][:-1] + [g[0]] + tete + d)


def _lotusP(x0, y0, L, w, a=0.0, k=0.95):
    """Le pétale de lotus des mandalas (mêmes courbes), la base en (x0, y0), pointé vers le haut puis tourné de a degrés."""
    ca, sa = _m.cos(_m.radians(a)), _m.sin(_m.radians(a))
    P = lambda u, v: (x0 + v * ca + u * sa, y0 + v * sa - u * ca)   # u : le long de l'axe, v : en travers
    pts = [(0.02, 0.72), (0.22, 1.08), (0.5, 1), (0.74, 0.93), (0.86, 0.42 * k), (1, 0)]
    q = [P(u * L, v * w) for u, v in pts]
    r = [P(u * L, -v * w) for u, v in pts]
    f = lambda p: f'{_n(p[0])} {_n(p[1])}'
    return (f'M{f(P(0, 0))}C{f(q[0])} {f(q[1])} {f(q[2])}C{f(q[3])} {f(q[4])} {f(q[5])}'
            f'C{f(r[4])} {f(r[3])} {f(r[2])}C{f(r[1])} {f(r[0])} {f(P(0, 0))}Z')


def _spiraleT():
    cols = ['#ff8a3c', '#e2509c', '#46c6f0']
    out = ''
    for j in range(3):
        pts = []
        for i in range(31):
            th = i / 30 * 5.3
            r = 0.9 + 1.6 * th
            a = th + j * 2 * _m.pi / 3
            pts.append((12 + r * _m.cos(a), 12 + r * _m.sin(a)))
        d = _poly(pts, False)
        out += (f'<path d="{d}" fill="none" stroke="{_EC}" stroke-width="2.7" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="{cols[j]}" stroke-width="1.6" stroke-linecap="round"/>')
    return out + f'<circle cx="12" cy="12" r="1.6" fill="#ffd36a" stroke="{_EC}" stroke-width=".5"/>'


def _tourbillonT():
    cols = ['#ff7a3c', '#ffc94a', '#e2509c']
    out = ''
    for j in range(6):
        a0 = j * _m.pi / 3
        ctr = []
        for i in range(19):
            t = i / 18
            r, a = 3.0 + 7.0 * t, a0 + 1.05 * t ** 1.3
            ctr.append((12 + r * _m.cos(a), 12 + r * _m.sin(a)))
        out += f'<path d="{_effile(ctr, 1.75, 0.12)}" fill="{cols[j % 3]}" stroke="{_EC}" stroke-width=".55" stroke-linejoin="round"/>'
    return out + f'<circle cx="12" cy="12" r="1.7" fill="#46c6f0" stroke="{_EC}" stroke-width=".5"/>'


def _ondesT():
    out = ''
    for R, A, k, c in [(3.3, 0.45, 6, '#ffd36a'), (6.2, 0.6, 8, '#3cd3c8'), (9.1, 0.65, 10, '#c86cf0')]:
        pts = [((12 + (R + A * _m.sin(k * th)) * _m.cos(th)), (12 + (R + A * _m.sin(k * th)) * _m.sin(th)))
               for th in [i / 120 * 2 * _m.pi for i in range(120)]]
        d = _poly(pts)
        out += (f'<path d="{d}" fill="none" stroke="{_EC}" stroke-width="2.6"/>'
                f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.5"/>')
    return out


def _cristalT():
    O = [(12 + 9.6 * _m.cos(_m.radians(-90 + 60 * i)), 12 + 9.6 * _m.sin(_m.radians(-90 + 60 * i))) for i in range(6)]
    I = [(12 + 5.0 * _m.cos(_m.radians(-60 + 60 * i)), 12 + 5.0 * _m.sin(_m.radians(-60 + 60 * i))) for i in range(6)]
    out = ''
    for i in range(6):
        out += f'<path d="{_poly([O[i], O[(i + 1) % 6], I[i]])}" fill="{("#9fd8ff", "#3c7fd8")[i % 2]}"/>'
        out += f'<path d="{_poly([O[i], I[i], I[i - 1]])}" fill="{("#6a4fd0", "#c8b6ff")[i % 2]}"/>'
    out += f'<path d="{_poly(I)}" fill="#e8f4ff"/>'
    lignes = ''.join(f'M{_n(O[i][0])} {_n(O[i][1])}L{_n(I[i][0])} {_n(I[i][1])}M{_n(O[i][0])} {_n(O[i][1])}L{_n(I[i - 1][0])} {_n(I[i - 1][1])}' for i in range(6))
    return out + (f'<path d="{_poly(O)}{_poly(I)}{lignes}" fill="none" stroke="{_EC}" stroke-width=".6" stroke-linejoin="round"/>'
                  f'<circle cx="10.6" cy="10.4" r=".9" fill="#fff" opacity=".9"/>')


# ── les quatre vrais mandalas (12-12) ──
def _rot(n, corps, dec=0):
    return ''.join(f'<g transform="rotate({dec + i * 360 / n:.2f} 12 12)">{corps}</g>' for i in range(n))


_PT = 'M12 11.2C10.5 9.6 10.3 6.6 12 2.9c1.7 3.7 1.5 6.7 0 8.3z'        # pétale pointu, base au centre, pointe en haut
_PC = 'M12 10.8C11.1 9.7 11 8 12 6.1c1 1.9.9 3.6 0 4.7z'                 # petit pétale
_LB = 'M12 11.6C9.6 10.6 8.6 7.4 9.6 5.4c.7-1.3 1.6-1.9 2.4-1.9s1.7.6 2.4 1.9c1 2-.1 5.2-2.4 6.2z'   # lobe arrondi
STY_ICONES['joyau'] = _svg('md-st',
    _rot(8, f'<path d="{_PT}" fill="#7a3fc0" stroke="{_EN}" stroke-width=".55"/>', 22.5)
    + _rot(8, f'<path d="{_PT}" fill="#d0307e" stroke="{_EN}" stroke-width=".55"/><path d="M12 9.6C11.4 8.6 11.3 6.9 12 5.3c.7 1.6.6 3.3 0 4.3z" fill="#f6c6dc"/>')
    + _rot(8, f'<path d="{_PC}" fill="#22a8a4" stroke="{_EN}" stroke-width=".45"/>', 22.5)
    + f'<circle cx="12" cy="12" r="2.1" fill="#26b3ad" stroke="{_EN}" stroke-width=".6"/><circle cx="11.3" cy="11.3" r=".7" fill="#fffaf0" opacity=".9"/>')
STY_ICONES['tibetain'] = ('<svg class="md-st" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
    '<circle cx="12" cy="12" r="11.2" fill="#151a3e" stroke="#e8c47c" stroke-width=".8"/>'
    '<circle cx="12" cy="12" r="9.7" fill="none" stroke="#d6a848" stroke-width="1.5"/>'
    '<path d="M12 12 6.6 6.6h10.8z" fill="#d9372e"/><path d="M12 12l5.4-5.4v10.8z" fill="#2a9a58"/>'
    '<path d="M12 12l5.4 5.4H6.6z" fill="#f1e8d4"/><path d="M12 12 6.6 17.4V6.6z" fill="#f2c233"/>'
    '<path d="M6.6 6.6h3.9v-.9h3v.9h3.9v3.9h.9v3h-.9v3.9h-3.9v.9h-3v-.9H6.6v-3.9h-.9v-3h.9z" fill="none" stroke="#e8c47c" stroke-width=".75" stroke-linejoin="round"/>'
    '<circle cx="12" cy="12" r="2.5" fill="#2c5ccc" stroke="#e8c47c" stroke-width=".6"/><circle cx="12" cy="12" r=".9" fill="#e8c47c"/></svg>')
STY_ICONES['rangoli'] = _svg('md-st',
    _rot(8, f'<path d="{_LB}" fill="#1f9c98" stroke="{_EN}" stroke-width=".6"/>')
    + _rot(8, f'<path d="M12 11.4 10.9 8.2 12 4.1l1.1 4.1z" fill="#e0402e" stroke="{_EN}" stroke-width=".5" stroke-linejoin="round"/>', 22.5)
    + f'<circle cx="12" cy="12" r="2.6" fill="#f2922a" stroke="{_EN}" stroke-width=".6"/><circle cx="12" cy="12" r="1" fill="#e0402e"/>')
STY_ICONES['henne'] = _svg('md-st',
    _rot(8, f'<path d="{_LB}" fill="none" stroke="{_EN}" stroke-width=".6"/><path d="M12 9.8c-1.1-.6-1.5-2.2-1-3.2.3-.6.6-.8 1-.8s.7.2 1 .8c.5 1-.1 2.6-1 3.2z" fill="none" stroke="{_EN}" stroke-width=".4"/>')
    + _rot(8, f'<path d="M12 3.3c-.6.9-.9 1.5-.9 2 0 .5.4.9.9.9s.9-.4.9-.9c0-.5-.3-1.1-.9-2z" fill="#2a7ad0" stroke="{_EN}" stroke-width=".35"/>', 22.5)
    + f'<circle cx="12" cy="12" r="2.3" fill="none" stroke="{_EN}" stroke-width=".6"/><circle cx="12" cy="12" r=".9" fill="{_EN}"/>')
# ── la technique (12-12) : un crayon de couleur, un bâton de pastel et sa trace, un pinceau et son coup de peinture ──
TECH_ICONES = {
    'crayon': _svg('md-st',
        '<g transform="rotate(40 12 12)"><rect x="10" y="3.2" width="4" height="12.3" rx=".5" fill="#2a7ad0" stroke="' + _EN + '" stroke-width=".6"/>'
        '<path d="M10 15.5h4L12 20.6z" fill="#f2d9a8" stroke="' + _EN + '" stroke-width=".6" stroke-linejoin="round"/><path d="M11.3 18.9h1.4L12 20.6z" fill="#1d4f8c"/>'
        '<path d="M10 5.2h4" stroke="' + _EN + '" stroke-width=".45"/></g>'),
    'pastel': _svg('md-st',
        '<path d="M4.2 17.9c2.8-2 6.6-2.4 10-1.6" fill="none" stroke="#e9839f" stroke-width="3.8" stroke-linecap="round" opacity=".45"/>'
        '<path d="M5 17.5c2.4-1.5 5.6-1.9 8.6-1.3" fill="none" stroke="#e05a86" stroke-width="1.7" stroke-linecap="round" opacity=".45"/>'
        '<circle cx="5.9" cy="17.4" r=".32" fill="#fff6ee"/><circle cx="7.6" cy="16.6" r=".3" fill="#fff6ee"/><circle cx="9.3" cy="17.3" r=".34" fill="#fff6ee"/>'
        '<circle cx="10.8" cy="16.2" r=".3" fill="#fff6ee"/><circle cx="12.4" cy="16.9" r=".3" fill="#fff6ee"/><circle cx="8.4" cy="18.4" r=".28" fill="#fff6ee"/>'
        '<g transform="rotate(-38 13.5 9.5)"><path d="M7.6 8h11.6v3H7.6c-.9 0-1.4-.7-1.4-1.5S6.7 8 7.6 8z" fill="#e05a86" stroke="' + _EN + '" stroke-width=".6"/>'
        '<rect x="11.8" y="8" width="5.8" height="3" fill="#f3e6c8" stroke="' + _EN + '" stroke-width=".45"/>'
        '<path d="M12.7 9h4M12.7 10.1h2.9" stroke="#b99a62" stroke-width=".4"/><path d="M7.8 8.7h3.3" stroke="#f6c6dc" stroke-width=".55" stroke-linecap="round"/></g>'),
    'peinture': _svg('md-st',
        '<path d="M4.6 17.6c2.6-2.2 5.4-1.4 8-3.1" fill="none" stroke="#d9372e" stroke-width="2.7" stroke-linecap="round"/>'
        '<path d="M5.4 17.2c2.3-1.7 4.8-1.1 7-2.5" fill="none" stroke="#f08a70" stroke-width=".6" stroke-linecap="round"/>'
        '<g transform="rotate(42 14 10)"><rect x="13.1" y="2" width="1.9" height="8.6" rx=".8" fill="#8a5a2b" stroke="' + _EN + '" stroke-width=".5"/>'
        '<rect x="12.7" y="10.4" width="2.7" height="2.3" fill="#cfcfcf" stroke="' + _EN + '" stroke-width=".5"/>'
        '<path d="M12.7 12.7h2.7c0 2.3-.6 4-1.35 5-.75-1-1.35-2.7-1.35-5z" fill="#d9372e" stroke="' + _EN + '" stroke-width=".5"/></g>'),
}
STY_ICONES['spirale'] = _svgN('md-st', _spiraleT())
STY_ICONES['tourbillon'] = _svgN('md-st', _tourbillonT())
STY_ICONES['ondes'] = _svgN('md-st', _ondesT())
STY_ICONES['cristal'] = _svgN('md-st', _cristalT())
STY_ICONES['hasardT'] = _svgN('md-st',
                              f'<g transform="rotate(-14 12 12)"><rect x="6.1" y="6.1" width="11.8" height="11.8" rx="2.4" fill="#2a2236" stroke="{_EC}" stroke-width=".85"/>'
                              + ''.join(f'<circle cx="{x}" cy="{y}" r="1.3" fill="{c}"/>' for x, y, c in [
                                  (8.9, 8.9, '#ff7a3c'), (15.1, 8.9, '#46c6f0'), (12, 12, '#ffd36a'), (8.9, 15.1, '#56f862'), (15.1, 15.1, '#ff30a8')])
                              + '</g>')


def _goutteP(cx, yb, yt, R):
    """Une goutte : ronde en bas (centre cx, bas yb), pointue en haut (yt)."""
    cy = yb - R
    return (f'M{_n(cx)} {_n(yt)}C{_n(cx + R * 0.42)} {_n(yt + (cy - yt) * 0.5)} {_n(cx + R)} {_n(cy - R * 0.75)} {_n(cx + R)} {_n(cy)}'
            f'A{_n(R)} {_n(R)} 0 0 1 {_n(cx - R)} {_n(cy)}C{_n(cx - R)} {_n(cy - R * 0.75)} {_n(cx - R * 0.42)} {_n(yt + (cy - yt) * 0.5)} {_n(cx)} {_n(yt)}Z')


_TR = f'stroke="{_EN}" stroke-width=".7" stroke-linejoin="round"'
_REF = lambda x, y, r=.7: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fffaf0" opacity=".85"/>'
MOT_ICONES = {
    'lotus': _svg('md-mo', f'<path d="{_lotusP(12, 19.6, 15, 4.6)}" fill="#e0563c" {_TR}/><path d="{_lotusP(12, 17.4, 9.6, 2.1)}" fill="#f4a08c" {_TR}/>'),
    'goutte': _svg('md-mo', f'<path d="{_goutteP(12, 19.4, 4.4, 4.4)}" fill="#2a5ecc" {_TR}/><path d="{_goutteP(12, 17.4, 9.4, 2.1)}" fill="#6d9be6" {_TR}/>' + _REF(10.6, 14.2)),
    'feuille': _svg('md-mo', f'<path d="{_lotusP(12, 19.8, 15.4, 3.9, 0, 0.75)}" fill="#2e9a5c" {_TR}/>'
                             f'<path d="M12 18.6V6.6M12 15.6l-2.2-2.1M12 15.6l2.2-2.1M12 12.4l-1.9-1.9M12 12.4l1.9-1.9M12 9.4l-1.4-1.4M12 9.4l1.4-1.4" fill="none" stroke="{_EN}" stroke-width=".55" stroke-linecap="round"/>'),
    'pointe': _svg('md-mo', f'<path d="M12 19.6 8.4 11.4 12 4.2z" fill="#f6c457" {_TR}/><path d="M12 19.6 15.6 11.4 12 4.2z" fill="#d0811a" {_TR}/>'),
    'anneau': _svg('md-mo', f'<path d="M12 5.2a6.8 6.8 0 1 0 0 13.6a6.8 6.8 0 1 0 0-13.6zM12 8.1a3.9 3.9 0 1 1 0 7.8a3.9 3.9 0 1 1 0-7.8z" fill="#22a8a4" fill-rule="evenodd" {_TR}/>'
                            f'<circle cx="12" cy="12" r="1.7" fill="#f2a52a" {_TR}/>' + _REF(8.8, 8.6, .8)),
    'rayon': _svg('md-mo', f'<path d="M9.3 19.4 12 7.4l2.7 12z" fill="#f2a52a" {_TR}/><path d="M12 18.4V9.6" stroke="{_EN}" stroke-width=".5"/>'
                           f'<circle cx="12" cy="5.4" r="1.6" fill="#e0563c" {_TR}/>'),
    'vague': _svg('md-mo', f'<path d="{_effile([(10.2 + 5.2 * _m.sin(t * 1.9) * t, 17.4 - 12.4 * t) for t in [i / 16 for i in range(17)]], 2.5, 0.15)}" fill="#7a48c4" {_TR}/>' + _REF(9.6, 16.6, .8)),
    'cristal': _svg('md-mo', f'<path d="M12 19.6 8.7 15.2 12 13z" fill="#c8b6ff" {_TR}/><path d="M8.7 15.2 9.1 7.8 12 4.4 12 13z" fill="#7a48c4" {_TR}/>'
                             f'<path d="M12 19.6 15.3 15.2 12 13z" fill="#4a2a90" {_TR}/><path d="M15.3 15.2 14.9 7.8 12 4.4 12 13z" fill="#5a36a8" {_TR}/>' + _REF(10.4, 9.4, .6)),
}
_PERLES = ''.join(f'<circle cx="{_n(12 + 7.2 * _m.cos(i * _m.pi / 5))}" cy="{_n(12 + 7.2 * _m.sin(i * _m.pi / 5))}" r="1.9" fill="{("#e0563c", "#f2a52a")[i % 2]}" {_TR}/>'
                  + _REF(_n(12 + 7.2 * _m.cos(i * _m.pi / 5) - .6), _n(12 + 7.2 * _m.sin(i * _m.pi / 5) - .6), .55) for i in range(10))
COU_ICONES = {
    'perles': _svg('md-cr', _PERLES),
    'petales': _svg('md-cr', ''.join(f'<path d="{_lotusP(12, 12, 9.6, 2.7, i * 45 + 22.5)}" fill="#f084ac" {_TR}/>' for i in range(8))
                    + ''.join(f'<path d="{_lotusP(12, 12, 10.4, 3.0, i * 45)}" fill="#d23c8c" {_TR}/>' for i in range(8))
                    + f'<circle cx="12" cy="12" r="2" fill="#f2a52a" {_TR}/>'),
    'anneaux': _svg('md-cr', ''.join(f'<circle cx="{_n(12 + 6.1 * _m.cos(i * _m.pi / 3))}" cy="{_n(12 + 6.1 * _m.sin(i * _m.pi / 3))}" r="3.6" fill="none" stroke="{_EN}" stroke-width="2.6"/>'
                                     f'<circle cx="{_n(12 + 6.1 * _m.cos(i * _m.pi / 3))}" cy="{_n(12 + 6.1 * _m.sin(i * _m.pi / 3))}" r="3.6" fill="none" stroke="{("#2a5ecc", "#22a8a4")[i % 2]}" stroke-width="1.5"/>' for i in range(6))),
}
OUT_ICONES['motifs'] = _svg('md-ou', f'<path d="{_lotusP(12, 19.4, 10.4, 2.6, -52)}" fill="#f2a52a" {_TR}/><path d="{_lotusP(12, 19.4, 10.4, 2.6, 52)}" fill="#f2a52a" {_TR}/>'
                                     f'<path d="{_lotusP(12, 19.6, 15, 4.2)}" fill="#e0563c" {_TR}/>')
# 12-12 : l'outil « Trait libre » (ex-Crayon, pour ne plus le confondre avec la technique) : une boucle de couleur à main levée
OUT_ICONES['crayon'] = _svg('md-ou', '<path d="M4.6 16.6C7.6 15.6 11.6 11.2 11.6 8 11.6 5.7 9 5.9 8.8 8.1 8.5 11.1 11.8 16 15.4 15.3 17.5 14.9 18.9 12.9 19.8 10.8" '
                             'fill="none" stroke="#ee7a26" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>'
                             '<path d="M5.6 15.7C7.9 14.7 10.6 11.6 10.9 9" fill="none" stroke="#f6b05a" stroke-width=".8" stroke-linecap="round" opacity=".85"/>')
OUT_ICONES['couronne'] = _svg('md-ou', f'<circle cx="12" cy="12" r="7.2" fill="none" stroke="{_EN}" stroke-width=".45" opacity=".7"/>' + _PERLES)
OUT_ICONES['colorier'] = _svg('md-ou', f'<path d="{_lotusP(12, 19.6, 15, 5)}" fill="#fffaf0"/>'
                                       f'<g clip-path="url(#md-ou-cl)"><rect x="5" y="3" width="7" height="18" fill="#2a5ecc" opacity=".85"/>'
                                       f'<path d="M5 9.5 12 4M5 13 12 7.5M5 16.5 12 11M5 20 12 14.5M6 22.5 12 18" stroke="#6d9be6" stroke-width=".8"/></g>'
                                       f'<path d="{_lotusP(12, 19.6, 15, 5)}" fill="none" {_TR}/>',
                              f'<clipPath id="md-ou-cl"><path d="{_lotusP(12, 19.6, 15, 5)}"/></clipPath>')


def _radios(E, nom, vals, sel, txt, extra=lambda v: '', titre=lambda v: ''):
    return ''.join(
        f'<input type="radio" name="md-{nom}" id="md-{nom}-{v}" value="{v}"' + (' checked' if v == sel else '') + extra(v)
        + f'><label for="md-{nom}-{v}"' + (f' title="{E(titre(v))}"' if titre(v) else '') + f'>{txt(v)}</label>' for v in vals)


def widget(c):
    o, E = c.o, c.E
    d0 = DEFAUT
    md0 = d0['mode']
    vt = VIT[c.lang]
    radios = lambda *a, **k: _radios(E, *a, **k)
    modes = radios('mode', MODES, md0, lambda v: _img(c, v) + E(o['modes'][v]))
    pal0, pm0 = d0['pals'][md0], PAL_MODES[md0]
    pals = ''.join(                                    # toutes les palettes ; chaque mode montre les siennes (le script)
        f'<input type="radio" name="md-pal" id="md-pal-{v}" value="{v}"' + (' checked' if v == pal0 else '') + ('' if v in pm0 else ' hidden disabled')
        + f'><label for="md-pal-{v}"' + ('' if v in pm0 else ' hidden') + f'>{pastille(v)}{E(PAL_NOMS[c.lang][v])}</label>'
        for v in PAL_AFF)
    sn, pn, on, oa, pc, dt = STY_NOMS[c.lang], PAP_NOMS[c.lang], OUT_NOMS[c.lang], OUT_AIDE[c.lang], PC_TXT[c.lang], DES_TXT[c.lang]
    styles_m = radios('style', FAMILLES['meditatif'] + ['hasard'], d0['style'], lambda v: STY_ICONES[v] + E(sn[v]))
    tn, ev, ap = TECH_NOMS[c.lang], EVO_TXT[c.lang], AIDES_TXT[c.lang]
    techs = radios('tech', TECHNIQUES, d0['tech'], lambda v: TECH_ICONES[v] + E(tn[v]))
    styles_t = radios('styleT', FAMILLES['transe'] + ['hasard'], d0['style'] if d0['style'] in FAMILLES['transe'] else 'hasard', lambda v: STY_ICONES['hasardT' if v == 'hasard' and T2B else v] + E(sn[v]))
    papiers = radios('papier', PAPIERS, d0['papier'], lambda v: PAP_ICONES[v] + E(pn[v]))
    ct = COUL_TXT[c.lang]
    choix0 = COUL_DEFAUT[md0] or PALETTES[pal0]['coul']
    hx = lambda q: '#%02x%02x%02x' % tuple(q)
    noms = {k: nm for k, _, nm in NUANCIER}
    nu = ''.join(
        f'<button type="button" class="md-co" data-c="{k}" aria-pressed="{"true" if k in choix0 else "false"}" tabindex="{0 if i == 0 else -1}" '
        f'aria-label="{E(noms[k][c.lang])}" title="{E(noms[k][c.lang])}" style="--c:{hx(NU[k])}"><canvas width="64" height="64" aria-hidden="true"></canvas></button>'
        for i, k in enumerate(NU_AFF))
    couls = (f'<fieldset class="md-cf"><legend class="ot-k" id="md-cl">{E(ct["titre"])} '
             f'<span class="md-cpt" aria-hidden="true">{len(choix0)}/{MAX_COUL}</span></legend>'
             f'<p class="md-cn md-c" id="md-cn">{E(ct["aide"])}</p><p class="md-cn md-d" id="md-cn-d">{E(ct["aide_d"])}</p>'
             f'<div class="md-nu" role="toolbar" aria-labelledby="md-cl" aria-describedby="{"md-cn-d" if md0 == "dessin" else "md-cn"}">{nu}</div>'
             '<span class="ot-sr md-cdire" aria-live="polite"></span></fieldset>')
    outils = radios('mat', OUTILS, d0['mat'], lambda v: OUT_ICONES[v] + E(on[v]), titre=lambda v: oa[v])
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
    neufs = ''
    if T2C:                                            # motifs, couronne, colorier : leurs réglages, visibles avec leur outil
        mn, cn = MOT_NOMS[c.lang], COU_NOMS[c.lang]
        neufs = (f'<fieldset class="md-om md-om-motifs"><legend class="ot-k">{E(dt["motif"])}</legend>'
                 f'<div class="ot-seg md-mots" role="radiogroup">{radios("motif", MOTIFS, d0["motif"], lambda v: MOT_ICONES[v] + E(mn[v]))}</div>'
                 f'<p class="md-cn" style="margin:9px 0 0">{E(dt["motif_cn"])}</p></fieldset>'
                 f'<fieldset class="md-om md-om-couronne"><legend class="ot-k">{E(dt["couronne"])}</legend>'
                 f'<div class="ot-seg md-cous" role="radiogroup">{radios("couronne", COURONNES, d0["couronne"], lambda v: COU_ICONES[v] + E(cn[v]))}</div></fieldset>'
                 f'<fieldset class="md-om md-om-colorier"><legend class="ot-k">{E(dt["gab"])}</legend>'
                 f'<div class="ot-seg md-gabs" role="radiogroup">{radios("gab", GABARITS, d0["gab"], lambda v: STY_ICONES[v] + E(sn[v]))}</div>'
                 f'<div class="ot-seg" style="margin-top:8px"><input type="checkbox" id="md-csym" checked><label for="md-csym">{E(dt["csym"])}</label></div></fieldset>')
    return (
        f'<div class="md" data-etat="repos" data-mode="{md0}" data-mat="{d0["mat"]}">'
        '<div class="md-g">'
        # la couleur du crayon (dessin) : un petit panneau juste au-dessus du mandala, visible avec lui sans défiler
        f'<div class="md-pc md-d" role="group" aria-labelledby="md-pc-k">'
        f'<p class="md-pc-t"><span class="ot-k" id="md-pc-k">{E(pc["titre"])}</span><strong class="md-pcn"></strong>'
        f'<span class="ot-sr" id="md-pc-a">{E(pc["aide"])}</span></p>'
        '<div class="md-pcl" role="radiogroup" aria-labelledby="md-pc-k" aria-describedby="md-pc-a"></div>'
        '<span class="ot-sr md-pdire" aria-live="polite" aria-atomic="true"></span></div>'
        f'<div class="md-scene"><canvas class="md-cv" role="img" aria-label="{E(o["aria"])}"></canvas>'
        f'<p class="md-aide" hidden>{E(o["aide_dessin"])}</p><p class="md-souffle" aria-hidden="true"></p>'
        f'<button type="button" class="md-pe" aria-pressed="false" aria-label="{E(o["plein"])}" title="{E(o["plein"])}">{PE}</button>'
        # 2g : annuler et rétablir sur le dessin même, en bas à gauche (visibles en plein écran et dans l'app)
        f'<div class="md-ur md-d" role="group" aria-label="{E(HIST_TXT[c.lang]["groupe"])}">'
        f'<button type="button" class="md-annuler" aria-label="{E(o["annuler"])}" title="{E(o["annuler"])}" disabled>{ANNULER}</button>'
        f'<button type="button" class="md-retablir" aria-label="{E(HIST_TXT[c.lang]["retablir"])}" title="{E(HIST_TXT[c.lang]["retablir"])}" disabled>{RETABLIR}</button></div></div>'
        '<p class="md-info"><span class="md-i1"></span><span class="md-i2" hidden></span></p>'
        f'<div class="md-cmd"><button type="button" class="ot-btn md-go">{E(o["commencer"])}</button>'
        f'<button type="button" class="ot-btn2 md-stop" hidden>{E(o["arreter"])}</button>'
        f'<button type="button" class="ot-btn2 md-trk"><span class="md-trk-t">{E(ap["trk_bouton"])}</span></button></div>'
        '<div class="md-act">'
        + mini('md-nouveau md-c', 'nouveau', o['nouveau'])
        + mini('md-effacer md-d', 'effacer', o['effacer'], ' disabled')
        + mini('md-enr', 'enr', o['enregistrer'])
        + mini('md-part md-c', 'part', o['partager_m']) +
        '</div>'
        '<span class="ot-sr md-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        '<div class="md-r">'
        f'<fieldset><legend class="ot-k">{E(o["mode"])}</legend><div class="ot-seg md-modes" role="radiogroup">{modes}</div>'
        f'<p class="md-prudence">{E(o["prudence"])}</p></fieldset>'
        f'<fieldset class="md-evo"><legend class="ot-k">{E(ev["titre"])}</legend>'       # 2e : la même case dans les trois modes, juste sous le Mode
        f'<div class="ot-seg md-evos"><input type="checkbox" id="md-evo" checked><label for="md-evo">{E(ev["case"])}</label></div>'
        f'<p class="md-cn md-c">{E(ev["aide"])}</p><p class="md-cn md-d">{E(ev["aide_d"])}</p></fieldset>'
        f'<fieldset class="md-apf"><legend class="ot-k">{E(ap["apf_titre"])}</legend><div class="ot-seg md-aides">'
        f'<input type="checkbox" id="md-souf"><label for="md-souf">{E(ap["apf_souf"])}</label>'
        f'<input type="checkbox" id="md-bindu"><label for="md-bindu">{E(ap["apf_bindu"])}</label></div>'
        f'<p class="md-cn">{E(ap["apf_aide"])}</p></fieldset>'
        f'<fieldset class="md-cm"><legend class="ot-k">{E(sn["titre"])}</legend><div class="ot-seg md-styles" role="radiogroup">{styles_m}</div>'
        f'<p class="md-cn">{E(sn["aide"])}</p></fieldset>'
        f'<fieldset class="md-ct"><legend class="ot-k">{E(sn["titre"])}</legend><div class="ot-seg md-styles" role="radiogroup">{styles_t}</div>'
        f'<p class="md-cn">{E(sn["aide"])}</p></fieldset>'
        f'<fieldset class="md-tech"><legend class="ot-k">{E(tn["titre"])}</legend><div class="ot-seg md-techs" role="radiogroup">{techs}</div>'
        f'<p class="md-cn">{E(tn["aide"])}</p></fieldset>'
        f'<fieldset><legend class="ot-k">{E(ct["palettes"])}</legend><div class="ot-seg md-pals" role="radiogroup">{pals}</div></fieldset>'
        + couls + vit +
        '<div class="md-dessin md-d">'
        f'<fieldset><legend class="ot-k">{E(on["titre"])}</legend><div class="ot-seg md-outs" role="radiogroup">{outils}</div></fieldset>'
        + neufs +
        f'<fieldset><legend class="ot-k">{E(pn["titre"])}</legend><div class="ot-seg md-paps" role="radiogroup">{papiers}</div></fieldset>'
        f'<fieldset class="md-o-tr"><legend class="ot-k">{E(o["symetrie"])}</legend><div class="ot-seg" role="radiogroup">{syms}</div></fieldset>'
        f'<fieldset class="md-o-tr"><legend class="ot-k">{E(o["trait"])}</legend><div class="ot-seg" role="radiogroup">{traits}</div>'
        f'<div class="ot-seg" style="margin-top:8px"><input type="checkbox" id="md-miroir" checked><label for="md-miroir">{E(o["miroir"])}</label></div></fieldset>'
        '</div>'
        f'<fieldset class="md-dur"><legend class="ot-k">{E(o["duree"])}</legend><div class="ot-seg md-durs" role="radiogroup">{durees}</div></fieldset>'
        f'<fieldset><legend class="ot-k">{E(o["son"])}</legend><div class="ot-seg md-sons" role="radiogroup">{sons}</div>'
        f'<label class="md-vol"><span>{E(o["volume"])}</span><input type="range" class="ot-range" min="0" max="100" value="70"></label></fieldset>'
        '</div>'
        f'<div class="md-fin" tabindex="-1" hidden><p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h md-fin-t"></p>'
        '<ul class="md-stats"><li class="md-s1"></li><li class="md-s2"></li><li class="md-s3"></li></ul>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><div class="md-cmd"><button type="button" class="ot-btn2 md-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button></div>'
        + meds + c.bloc_app(o['fin_app'], 'fin') + '</div>'
        f'<div class="md-noir" hidden><p class="md-noir-t" aria-hidden="true"></p><button type="button" class="md-noir-x">{E(ap["trk_x"])}</button></div></div>')


def donnees(c):
    o = c.o
    pals = {k: {q: v[q] for q in ('coul', 'halo', 'encre', 'lueur', 'papier', 'anneaux') if q in v} for k, v in PALETTES.items() if k in PAL_AFF}
    ct, vt = COUL_TXT[c.lang], VIT[c.lang]
    sn, pc, dt = STY_NOMS[c.lang], PC_TXT[c.lang], DES_TXT[c.lang]
    return {'mandala': {'modes': MODES, 'palettes': pals, 'pal_modes': PAL_MODES, 'anciennes': ANCIENNES, 'coul_defaut': COUL_DEFAUT,
                        'fam_anciennes': FAM_ANCIENNES, 'techniques': TECHNIQUES, 'durees': DUREES,
                        'sons': SONS, 'syms': SYMS, 'traits': TRAITS, 'defaut': DEFAUT, 'vitesses': VITESSES, 'familles': FAMILLES,
                        'outils': OUTILS, 'papiers': PAPIERS, 'motifs': MOTIFS, 'couronnes': COURONNES, 'gabarits': GABARITS, 'max_couleurs': MAX_COUL,
                        'nuancier': [{'k': k, 'c': rgb, 'n': nm[c.lang]} for k, rgb, nm in (NUANCIER if T2B else NUANCIER[:20])],
                        'vit_txt': vt['txt'], 'vit_dire': vt['dire']},
            't': dict({k: o[k] for k in ('commencer', 'reprendre', 'pauser', 'en_pause', 'reste', 'plein', 'quitter', 'fin_tn',
                                          'stats_min', 'stats_mode', 'stats_ici', 'image_ok', 'efface_ok', 'rien', 'aria_m', 'aria_d',
                                          'partage_m', 'dire_debut', 'dire_fin', 'dire_pause')},
                      modes=o['modes'], palettes=PAL_NOMS[c.lang], consignes=o['consignes'], commencer_d=GO_DESSIN[c.lang],
                      techs={k: TECH_NOMS[c.lang][k] for k in TECHNIQUES}, tech_dire=TECH_NOMS[c.lang]['dire'],
                      annuler=o['annuler'], retablir=HIST_TXT[c.lang]['retablir'], maj=HIST_TXT[c.lang]['maj'],
                      annule_dire=HIST_TXT[c.lang]['annule'], retabli_dire=HIST_TXT[c.lang]['retabli'],
                      evo_on=EVO_TXT[c.lang]['on'], evo_on_d=EVO_TXT[c.lang]['on_d'], evo_off=EVO_TXT[c.lang]['off'], encre=pc['encre'],
                      **{k: v for k, v in AIDES_TXT[c.lang].items() if k.startswith(('trk_', 'souf_', 'bindu_'))},
                      coul_1=ct['un'], coul_n=ct['n'], coul_max=ct['max'], coul_min=ct['min'],
                      styles={f: sn[f] for f in FAM_MED + FAM_TR8 + ['hasard']}, dire_style=sn['dire'],
                      pc_dire=pc['dire'], pk_aria=pc['pk'], gab_dire=dt['gab_dire'],
                      aides={'trait': o['aide_dessin'], 'motifs': dt['aide_motifs'], 'couronne': dt['aide_couronne'], 'colorier': dt['aide_colorier']})}
