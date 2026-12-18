# -*- coding: utf-8 -*-
"""Quel type de méditation te correspond ? (11-12-2026) : vingt-deux situations concrètes, une carte du ciel à huit branches
(une par style) dont la constellation se dessine à chaque réponse. Moteur : assets/outils/parcours.js (mode « profil »,
pourcent « accord ») ; décor : assets/outils/types.js (window.MDO_PC). Textes : _tools/outils/types_<langue>.json (« outil »).

Refonte du 11-12 (Edouard : « plus de questions, pour donner des conseils plus précis », « des bilans bien plus qualitatifs »,
« refais vraiment tous les dessins […] bien plus joli, coloré, réaliste ») :
- 22 questions au lieu de 11 : les onze d'origine (mêmes id, mêmes réponses) et onze nouvelles (attente, point d'appui, fond
  sonore, bord de mer, frein, immobilité, phrase, sacré, puis temps, lieu et expérience, qui ne donnent aucun point mais
  règlent les conseils) ; chacune a son « Le savais-tu ? » et son titre court (« Ce que tu as appris ») ;
- bilan sur mesure (data-si du moteur, conditions écrites ici une fois, textes dans le JSON) : deux phrases qui reprennent tes
  réponses les plus parlantes (ECHOS), ton style complémentaire quand il talonne le premier (types.js retire la phrase
  sinon), trois conseils (l'astuce du style puis ceux de tes réponses : CONSEILS), ton premier pas de ce soir (version
  courte si tu as peu de temps ou si tu médites dans les transports), des séances et des outils choisis selon tes réponses ;
- dessins refaits dans le style peint de l'app : carte du ciel en astrolabe (anneau d'or gravé et perlé, disque de la
  galaxie du monde « galaxy » qui tourne très lentement, étoiles qui scintillent, une étoile filante), huit médaillons d'or
  sertis des images de l'app, constellation lumineuse aux pointes en étoile, barres du classement dorées avec médaillons,
  petites icônes peintes du bilan et des cartes « Les huit styles ». Images : assets/outils/types/ (générées par
  ~/Documents/outils-meditadream-0812/travail/quiz-types/images.py). Rien ne bouge en mouvement réduit.
Tour 3 (12-12) : « Tout de suite », une carte « Essayer ton style » en haut du résultat (l'outil du site qui lui va, déjà
réglé quand il le peut : minuteur 3 min, bulle 4-6, sons de nature) ; « Comparer deux styles » sous le classement : tes deux
premiers côte à côte (ton accord, l'astuce, le premier pas), deux listes pour en choisir d'autres (modèle <template
data-ty-cmp>, posé par types.js).
ATTENTION : « types » est aussi un module de Python ; outils.ui() ne trouve ce fichier que grâce au contournement installé
par test.py et programme.py (_charge_types)."""
import math, random, sys
import seances_quiz as sq

JS = ['commun', 'types', 'parcours']
# Les huit styles, dans l'ordre de la carte (pleine conscience en haut, puis sens des aiguilles d'une montre, 45° chacun)
STYLES = ['attention', 'zen', 'mantra', 'coeur', 'visualisation', 'voyage', 'corps', 'souffle']
COUL = {'attention': '122,208,170', 'zen': '196,206,236', 'mantra': '240,190,100', 'coeur': '242,140,162',
        'visualisation': '172,152,244', 'voyage': '214,140,222', 'corps': '236,160,110', 'souffle': '120,192,232'}
# Questions (dans l'ordre) : id et points de chaque réponse par style. Textes : outil.questions du JSON, même ordre.
# Les trois dernières ne donnent aucun point : elles règlent seulement les conseils, les séances et les outils.
# Équilibre : python3 ~/Documents/outils-meditadream-0812/travail/types/simu.py (lit ce fichier).
QUESTIONS = [
    ('dimanche', [{'attention': 2, 'corps': 1}, {'zen': 3}, {'mantra': 3}, {'coeur': 3}, {'visualisation': 2, 'voyage': 1}, {'corps': 3}]),
    ('attente', [{'souffle': 2, 'corps': 1}, {'visualisation': 1, 'corps': 1, 'souffle': 1}, {'coeur': 3}, {'voyage': 2, 'mantra': 1},
                 {'attention': 2, 'mantra': 1}, {'zen': 1, 'voyage': 1, 'visualisation': 1}]),
    ('avant', [{'souffle': 3}, {'attention': 3}, {'mantra': 3}, {'visualisation': 3}, {'corps': 3}, {'coeur': 3}]),
    ('lieu', [{'zen': 3}, {'corps': 2, 'souffle': 1}, {'mantra': 2, 'voyage': 1}, {'visualisation': 2, 'souffle': 1}, {'voyage': 3},
              {'attention': 2, 'souffle': 1}]),
    ('voix', [{'visualisation': 2, 'coeur': 1}, {'attention': 2, 'souffle': 1}, {'zen': 3}, {'mantra': 3}, {'corps': 3}]),
    ('ancre', [{'souffle': 3}, {'attention': 2, 'zen': 1}, {'mantra': 3}, {'visualisation': 3}, {'corps': 3}, {'coeur': 3}]),
    ('yeux', [{'souffle': 3}, {'corps': 3}, {'visualisation': 3}, {'mantra': 1, 'attention': 2}, {'attention': 1, 'zen': 2},
              {'zen': 1, 'voyage': 2}]),
    ('son', [{'attention': 2, 'zen': 1}, {'mantra': 3}, {'visualisation': 3}, {'voyage': 3}, {'zen': 3}, {'souffle': 3}]),
    ('emotion', [{'attention': 2, 'zen': 1}, {'souffle': 3}, {'coeur': 3}, {'corps': 3}, {'visualisation': 2, 'coeur': 1}, {'voyage': 2, 'coeur': 1}]),
    ('plage', [{'visualisation': 2, 'voyage': 1}, {'mantra': 2, 'attention': 1}, {'corps': 3}, {'souffle': 3}, {'coeur': 3},
               {'zen': 2, 'attention': 1}]),
    ('developper', [{'attention': 3}, {'zen': 3}, {'coeur': 3}, {'visualisation': 3}, {'corps': 2, 'souffle': 1}, {'mantra': 2, 'souffle': 1}]),
    ('obstacle', [{'mantra': 2, 'souffle': 1}, {'attention': 2, 'corps': 1}, {'corps': 2, 'mantra': 1}, {'visualisation': 2, 'coeur': 1},
                  {'voyage': 3}, {'zen': 2, 'attention': 1}]),
    ('figure', [{'zen': 3}, {'corps': 3}, {'voyage': 3}, {'souffle': 3}, {'coeur': 3}, {'mantra': 2, 'coeur': 1}]),
    ('immobile', [{'zen': 3}, {'attention': 1, 'souffle': 1, 'mantra': 1}, {'corps': 3}, {'visualisation': 1, 'voyage': 2}]),
    ('repetition', [{'mantra': 3}, {'souffle': 2, 'corps': 1}, {'visualisation': 2}, {'zen': 2}, {'attention': 2}]),
    ('parole', [{'coeur': 3}, {'attention': 2, 'zen': 1}, {'souffle': 2, 'corps': 1}, {'corps': 2, 'souffle': 1}, {'voyage': 2, 'visualisation': 1},
                {'mantra': 2, 'coeur': 1}]),
    ('explorer', [{'voyage': 3}, {'visualisation': 2, 'voyage': 1}, {'corps': 2, 'attention': 1}, {'zen': 2, 'attention': 1}]),
    ('sacre', [{'mantra': 2, 'coeur': 1}, {'voyage': 3}, {'souffle': 2, 'corps': 1}, {'attention': 2, 'souffle': 1}, {'zen': 3}]),
    ('rythme', [{'souffle': 2, 'attention': 1}, {'zen': 3}, {'corps': 3}, {'coeur': 2, 'mantra': 1}, {'visualisation': 2, 'voyage': 1},
                {'mantra': 3}]),
    ('temps', [{}, {}, {}, {}]),               # moins de 5 min, une dizaine, une vingtaine, une demi-heure ou plus
    ('endroit', [{}, {}, {}, {}, {}]),         # au lit, chez soi, transports ou travail, dehors, partout
    ('niveau', [{}, {}, {}, {}]),              # jamais, quelques fois, de temps en temps, presque chaque jour
]

# Icônes peintes (assets/outils/icones/, présentation commune décrite dans parcours.js) : une par question (q-*, 11-12 soir)
# et, depuis le 12-12 (demande d'Edouard), une par réponse (r-*, choisie pour son sens ; durée en lunes, expérience de la
# pousse à l'arbre) ; aucune ne reprend un médaillon de la constellation (feuille rosée, jardin zen, mala, cœur de quartz,
# mains de lumière, plume). Table et planches : ~/Documents/outils-meditadream-0812/travail/quiz-icones-reponses/.
ICONES = {'dimanche': 'q-soleil-dore', 'attente': 'q-boussole', 'avant': 'q-tourbillon-eau', 'lieu': 'q-ile-pagode',
          'voix': 'q-mains-bol-chantant', 'ancre': 'q-empreintes-bouddha', 'yeux': 'q-buste-serein', 'son': 'q-carillon',
          'emotion': 'q-mains-sur-coeur', 'plage': 'q-coquillage-nacre', 'developper': 'q-bonsai', 'obstacle': 'q-pousse-sur-rocher',
          'figure': 'q-meditant-halo', 'immobile': 'q-tortue', 'repetition': 'q-moulin-a-prieres', 'parole': 'q-pinceau-encre',
          'explorer': 'q-montgolfiere-lotus', 'sacre': 'q-pagode-doree', 'rythme': 'q-roue-du-dharma', 'temps': 'q-sablier',
          'endroit': 'q-porte-de-lune', 'niveau': 'q-escalier-lanternes'}
ICONES_OPTIONS = {
    'dimanche': ['r-empreintes-bouddha', 'r-fenetre-pleine-lune', 'r-conque', 'r-grues-en-coeur', 'r-montgolfiere-lotus',
                 'r-etirement'],
    'attente': ['r-galets', 'r-lune-sur-nuage', 'r-grues-en-coeur', 'r-etoile-sur-lotus', 'r-bougie-etoilee',
                'r-cle-lotus'],
    'avant': ['r-souffle-profil', 'r-hibou', 'r-mains-mala', 'r-carte-pleine-lune', 'r-mains-feuille-envol',
              'r-mains-sur-coeur'],
    'lieu': ['r-jardin-zen-lanterne', 'r-cerf', 'r-grotte-bouddha', 'r-globe-mer-couchant', 'r-feu-de-pierre',
             'r-coussin-bleu-nuit'],
    'voix': ['r-lanterne-allumee', 'r-yin-yang', 'r-enso', 'r-mains-mala', 'r-etirement'],
    'ancre': ['r-souffle-profil', 'r-miroir-orne', 'r-mains-mala', 'r-carte-pleine-lune', 'r-corps-allonge',
              'r-grues-en-coeur'],
    'yeux': ['r-souffle-profil', 'r-main-effleure-lotus', 'r-carte-pleine-lune', 'r-carillon', 'r-tourbillon-eau',
             'r-planete-anneaux'],
    'son': ['r-moineau-cerisier', 'r-conque', 'r-boite-a-musique', 'r-tambour-chamane', 'r-enso', 'r-vague-rocher'],
    'emotion': ['r-hibou', 'r-souffle-profil', 'r-mains-jointes', 'r-marcheur', 'r-pinceau-encre', 'r-parchemin'],
    'plage': ['r-montgolfiere-lotus', 'r-mains-mala', 'r-empreintes-bouddha', 'r-souffle-profil', 'r-plume-encrier',
              'r-vague-rocher'],
    'developper': ['r-clochette', 'r-colombe', 'r-grues-en-coeur', 'r-papillon-lotus', 'r-flamme-sur-lotus',
                   'r-bougie-etoilee'],
    'obstacle': ['r-tourbillon-eau', 'r-chat-endormi', 'r-libellule', 'r-labyrinthe', 'r-sablier', 'r-escalier-lanternes'],
    'figure': ['r-moine-robe-grise', 'r-personne-debout', 'r-tambour-chamane', 'r-doigt-sur-narine',
               'r-femme-mains-jointes', 'r-deux-meditants'],
    'immobile': ['r-femme-en-blanc', 'r-souffle-profil', 'r-marcheur', 'r-montgolfiere-lotus'],
    'repetition': ['r-vague-rocher', 'r-souffle-profil', 'r-trois-cartes', 'r-enso', 'r-clochette'],
    'parole': ['r-colombe', 'r-oeil-amulette', 'r-souffle-profil', 'r-main-sur-ventre', 'r-porte-nuit-de-lune',
               'r-mains-mala'],
    'explorer': ['r-porte-nuit-de-lune', 'r-lanterne-allumee', 'r-main-touche-la-terre', 'r-enso'],
    'sacre': ['r-mains-jointes', 'r-brule-encens-fumant', 'r-souffle-profil', 'r-theiere-fonte', 'r-temple-montagne'],
    'rythme': ['r-clochette', 'r-coussin-zafu', 'r-marcheur', 'r-lanterne-papier', 'r-montgolfiere-lotus', 'r-mains-mala'],
    'temps': ['r-lune-1', 'r-lune-3', 'r-lune-5', 'r-lune-7'],
    'endroit': ['r-masque-de-nuit', 'r-pavillon', 'r-sac-de-voyage', 'r-ruisseau', 'r-chemin-de-pierre'],
    'niveau': ['r-pousse-debut', 'r-boule-de-mousse', 'r-bonsai', 'r-arbre'],
}

# ───── bilan sur mesure (conditions du moteur ; les textes sont dans le JSON, même ordre) ─────
# Ce que disent tes réponses : les réponses les plus parlantes pour chaque style, de la plus forte à la moins forte
# (outil.styles[k].echos ; le bilan en garde deux, sinon outil.styles[k].repli). Une phrase vaut pour toutes les
# réponses de sa condition.
ECHOS = {
    'attention': ['o:avant=1', 'o:developper=0', 'o:parole=1', 'o:yeux=3|o:ancre=1', 'o:attente=4'],
    'zen': ['o:voix=2|o:son=4', 'o:immobile=0', 'o:dimanche=1', 'o:figure=0|o:lieu=0|o:sacre=4', 'o:developper=1'],
    'mantra': ['o:repetition=0', 'o:avant=2', 'o:voix=3|o:ancre=2', 'o:son=1|o:dimanche=2|o:figure=5', 'o:rythme=5'],
    'coeur': ['o:attente=2', 'o:avant=5', 'o:emotion=2', 'o:dimanche=3|o:plage=4', 'o:parole=0|o:figure=4'],
    'visualisation': ['o:avant=3', 'o:yeux=2|o:ancre=3', 'o:developper=3', 'o:voix=0|o:explorer=1', 'o:emotion=4|o:plage=0|o:son=2'],
    'voyage': ['o:explorer=0', 'o:attente=3', 'o:figure=2|o:son=3', 'o:lieu=4|o:sacre=1', 'o:yeux=5|o:emotion=5'],
    'corps': ['o:immobile=2|o:obstacle=2', 'o:voix=4|o:rythme=2', 'o:emotion=3|o:avant=4', 'o:ancre=4|o:yeux=1',
              'o:figure=1|o:dimanche=5|o:plage=2'],
    'souffle': ['o:avant=0', 'o:emotion=1', 'o:ancre=0|o:yeux=0', 'o:son=5|o:plage=3', 'o:attente=0'],
}
# Conseils (outil.conseils) : l'astuce du style vient toujours en premier, puis les deux premiers dont la condition est
# vraie, du plus utile au moins utile. Sans aucun, le conseil de repli ; TOUJOURS complète la liste quand une seule
# réponse donne un conseil (trois conseils dans tous les cas).
CONSEILS = [
    ('pensees', 'o:obstacle=0'), ('endort', 'o:obstacle=1'), ('bouger', 'o:obstacle=2|o:immobile=2'), ('vide', 'o:obstacle=3'),
    ('ennui', 'o:obstacle=4'), ('court', 'o:temps=0'), ('debut', 'o:niveau=0'), ('lit', 'o:endroit=0'), ('transports', 'o:endroit=2'),
    ('sommeil', 'o:attente=1'), ('stress', 'o:attente=0'), ('dehors', 'o:endroit=3'), ('long', 'o:temps=3'), ('regulier', 'o:niveau=3'),
    ('silence', 'o:son=4'), ('nature', 'o:son=0'), ('laique', 'o:sacre=3'),
]
REPLI_CONSEILS = ['defaut2']
TOUJOURS = 'defaut1'
EXCLUS = {'corps': {'bouger'}, 'souffle': {'stress'}}   # déjà dit par l'astuce du style
COURT = 'o:temps=0|o:endroit=2'   # « ce soir » en version courte
PROCHE = 0.85                     # style complémentaire : sa part vaut au moins 85 % de celle du premier

# 18-12 : une réponse écarte le style qui la contredit (« répéter m'ennuie » ne mène jamais au mantra, « je préfère garder les
# pieds sur terre » jamais au voyage, « mon corps a besoin de bouger » jamais au zen immobile)
EXCLUS_STYLES = [('o:repetition=2,3', 'mantra'), ('o:explorer=2,3', 'voyage'), ('o:immobile=2 | o:obstacle=2', 'zen')]
# Séances de fin de quiz (18-12, seances_quiz.py) : réponse → séances, de la plus importante à la moins importante ; chaque
# séance porte la clé de sa phrase (outil.medis du JSON). D'abord ce dont tu as besoin (dormir, première fois, ce qui te
# freine), puis une réponse qui va avec le style obtenu (cle:…), puis où et comment tu médites, puis le reste.
NIVEAUX = [0, 1, 1, 2]      # 0 = jamais, 1 = quelques fois ou de temps en temps, 2 = presque tous les jours
# « temps » → minutes visées, au moins, au plus. « Moins de cinq minutes » : des séances de 3 à 5 minutes.
PLAGES = [(4, 0, 5)] + sq.PLAGES[1:]
# Séances de fin de quiz (12-12 ; 18-12 : le temps choisi compte ; seances_quiz.py). Pour chaque réponse, des séances courtes,
# moyennes et longues, de la plus importante à la moins importante. « id=clé » : phrase écrite (outil.medis) ; « id » seul :
# la réponse, puis ce que fait la séance ; « + » : séance de sommeil.
S = {
    'dormir': 'corpsc03=dormir+ 4minut05 corps04 lieux02 appren01 lieux04 corps05 cons02 tradi10 reves02=dormir_voyage+ guides01 visual07',
    'premiere': 'appren08=premiere appren02 appren06 appren01 appren05 appren07 appren04 learnFirstSilence',
    'pensees_deja': 'appren05=pensees_deja 4minut04 tradi02 appren04 buddhi03 chi02 consci06',
    'pensees_trains': 'appren05=pensees_trains buddhi03=pensees_epee 4minut04 tradi02 4minut03 tradi01 appren04 chi02 consci06 consci03',
    'endort_yeux': 'appren04=endort_yeux chi03=endort_arbre 4minut04 tradi05 visual03 appren06 appren07 chi04 miniav04',
    'bouger_qi': 'chi04=bouger_qi~ tradi05=bouger_marche~ 4minut05 appren06 corps03=double_marche chi01 miniav04',
    'plusloin_nondual': 'cosmiq01=plusloin_nondual trance07 3emeoe03 cosmiq02 tradi06 consci06 corps03',
    'plusloin_vide': 'consci06=plusloin_vide tradi06 corps03 consci05 buddhi01 shaman01',
    'vide_planete': 'miniav02=vide_planete appren08=vide_comprendre 4minut04 tradi02 4minut02 appren02 visual03 guides05 miniav01 shaman02',
    'ennui_planete': 'miniav02=ennui_planete visual02=ennui_papillon 4minut02 lieux06 appren06 miniav01 shaman02 visual06 miniav04 miniav03',
    'temple': 'lieux02=temple lieux03 learnFirstSilence tradi06 lieux01 buddhi01',
    'silence_temple': 'lieux03=silence_temple learnFirstSilence tradi06 lieux06 lieux02 lieux01 consci06',
    'immobile_plaisir': 'chi03=immobile_plaisir learnFirstSilence tradi02 tradi06 lieux01 consci06 corpsc04',
    'paix_arbre': 'lieux01=paix_arbre 4minut01 cons06 lieux04 lieux02 guides05 guides01',
    'tambour_feu': 'trance02=tambour_avance shaman02=tambour_feu shaman01',
    'mondes_archives': 'savoir01=mondes_archives guides04=mondes_signe corps03 consci04 consci05 shaman02 microd01 astr08 consci01 trance03',
    'figure_chamane': 'shaman03=figure_chamane shaman02 shaman01 shaman04 trance02',
    'rituels': 'shaman03=rituels lieux05 shaman02 lieux07',
    'feu': 'shaman02=feu lieux07 lieux05 visual06',
    'figure_qi': 'chi01=figure_qi chi02 tradi07 chi03 chi04',
    'emotion_bouger': 'chi04=emotion_bouger~ tradi05~ 4minut05 ombre02',
    'energie': 'chi01=energie chi02 corps04 4minut10 chi03 chi04',
    'corps_tete': 'appren03=corps_tete 4minut05 tradi07 appren01 corpsc01 chi02',
    'phrase': 'ombre01=phrase 4minut07 cons06 cons02 buddhi06 consci03',
    'priere': 'tradi08=priere tradi09=priere_mots ombre01 cons06 guides01',
    'ami': 'cons06=ami croiss02 ombre08 ombre04 4minut07 guides03',
    'emotion_coeur': 'croiss04=emotion_coeur ombre07=coeur_main cons06 guides03',
    'ecrire': 'guides01=ecrire savoir02 tradi04 cons06 4minut03',
    'scene_epreuve': '4minut07=scene_epreuve croiss07=scene_gares croiss09 consci07',
    'grotte': 'lieux06=grotte visual04 4minut01',
    'plage': 'lieux04=plage corps05 4minut01',
    'imagination': 'visual02=imagination 4minut02 lieux06 miniav02 consci05 miniav01 visual05 visual06 miniav03',
    'voyage_train': 'miniav01=voyage_train miniav02 lieux05 guides05 lieux07',
    'expire': 'corps01=expire 4minut05 corps04 corps02 chi02',
    'emotion_souffle': 'croiss01=emotion_souffle tradi03 corps04 buddhi02',
    'vagues': 'lieux04=vagues corps05 chi02 visual04',
    'emotion_nuage': 'appren05=emotion_nuage tradi01 croiss01 consci06',
    'presence_bouchee': 'appren06=presence_bouchee 4minut04 4minut03 appren04 appren07 visual03 tradi01',
    'terre_sens': 'appren07=terre_sens 4minut04 tradi05 4minut05 appren06 visual03 chi04',
    'calmer_objet': '4minut04=calmer_objet 4minut05=calmer_corps 4minut01 corps07 corps04 lieux04 corps05 guides05 shaman03 consci03',
    'douceur_paix': 'cons06=douceur_paix tradi07=douceur_sourire 4minut03 croiss02 ombre04 croiss04 guides01 guides03 buddhi02',
    'conscience_reve': 'consci05=conscience_reve guides04=conscience_signe corps03 consci04 savoir01 tradi06 shaman02 reves01 consci01',
    'concentrer_point': 'tradi02=concentrer_point appren02=concentrer_souffle 4minut04 4minut03 appren04 visual03 visual04 chi02 corpsc04',
    'curiosite': 'lieux05 tradi06 4minut01 miniav02 appren06 appren07 savoir01 miniav01 buddhi01',
    'lit': 'corpsc03=lit+ 4minut05 corps04 lieux02 tradi10 corps05 reves02+ visual07 guides01',
    'transports_refuge': '4minut01=transports_refuge appren04=transports_yeux 4minut04 4minut03 tradi02 appren07 visual03',
    'dehors_foret': 'tradi05=dehors_foret appren04 4minut04 appren07 chi03 shaman01',
    'emotion_accueil': 'croiss01=emotion_accueil ombre06=emotion_dire appren03 tradi01 ombre03 buddhi05',
    'emotion_forme': 'ombre02 ombre06 buddhi04 buddhi05',
    'epaules': '4minut05=epaules tradi07 corps04 corps05 4minut07 chi04',
    'observe': 'tradi01 4minut04 appren05=observe_trains appren03 learnFirstSilence croiss01 consci06',
    'sacre_souffle': 'learnFirstSilence=sacre_air corps01 tradi03 corps04 chi02',
    'chant': 'visual04 ombre01',
    'silence': 'learnFirstSilence tradi06 lieux03 lieux06 consci06 chi03',
    'oiseaux': 'tradi05=oiseaux visual02 lieux04 shaman01',
    'bienveillance': 'cons06 4minut03 tradi03 croiss04 guides01 croiss02 buddhi02',
    'concentration': 'tradi02 4minut04 appren02 visual03 4minut03 chi02 corpsc04',
    'foret': 'tradi05=foret visual02 4minut01 shaman01',
    'chambre': 'visual07 4minut01 appren01 lieux02 tradi07',
    'voix_guide': 'guides05 guides04 corps03 miniav02 shaman02 miniav01 consci05 4minut02',
    # les autres questions : une raison de plus pour chaque séance
    'court_debut': '4minut01 4minut05 4minut03 cons06',
    'dim_marche': 'tradi05 appren04 miniav04 shaman01 chi04',
    'dim_silence': 'learnFirstSilence tradi06 lieux03 lieux01 consci06',
    'dim_chants': 'visual04 ombre01',
    'dim_proche': 'guides01 cons06 tradi04 4minut03 savoir02',
    'dim_reve': '4minut02 lieux03 consci05 visual02 lieux04 visual06',
    'dim_etirer': 'chi04 chi01 tradi05 4minut05',
    'voix_debut': 'guides05 lieux04 4minut02 lieux02 miniav01 corps05',
    'consignes': 'learnFirstSilence tradi02 tradi01 tradi06 lieux01 consci06',
    'silence_complet': 'learnFirstSilence tradi06 lieux06 consci06 chi03',
    'mot_repete': 'ombre01 visual04 cons06 cons02 consci03',
    'mouvements': 'chi01 chi04 tradi05',
    'appui_souffle': 'corps01 learnFirstSilence=appui_air appren02 corps04 corps02 chi02',
    'appui_tout': 'tradi01 appren04 appren07 4minut04 appren03 consci06',
    'appui_mot': 'ombre01 cons06 cons02 consci03',
    'appui_image': 'lieux06 visual02 4minut02 4minut01 lieux04 miniav01 visual05',
    'appui_corps': 'appren01 4minut05 corps05 tradi07 chi02 corps04 corpsc01',
    'appui_proche': 'guides01 cons06 4minut03 tradi04 savoir02',
    'yeux_souffle': 'appren02 learnFirstSilence=yeux_air corps01 corps02 chi02',
    'yeux_corps': 'appren01 4minut05 tradi07 corps05 chi02 corpsc01',
    'yeux_images': 'visual02 4minut02 lieux06 savoir01 consci05 lieux07 visual06',
    'yeux_sons': 'visual04 appren07 lieux02 tradi05 lieux04',
    'yeux_pensees': 'appren05 tradi01 4minut04 buddhi03 tradi02 consci06',
    'yeux_espace': 'lieux04 learnFirstSilence lieux03 consci06 visual06 lieux07',
    'mer_horizon': 'lieux04 4minut02 consci05 visual06 miniav02',
    'mer_compte': 'consci03 tradi02 appren02 lieux04',
    'mer_sable': 'tradi05 appren07 4minut04 chi04',
    'mer_souffle': 'chi02 corps01 lieux04 corps04',
    'mer_rien': 'learnFirstSilence lieux04 consci06 tradi06',
    'fig_moine': 'tradi06 learnFirstSilence lieux01 consci06 buddhi01',
    'fig_yogi': 'corps02 corps01 corps04 chi02 consci02',
    'fig_gentil': 'cons06 4minut03 tradi03 buddhi02 croiss04 guides03',
    'fig_choeur': 'ombre01 visual04 cons06',
    'immo_repere': 'tradi02 appren02 visual03 chi02 4minut04 corpsc04',
    'immo_voyage': 'miniav02 corps03 4minut02 lieux05 miniav01 guides04 shaman02 consci05 visual06',
    'rep_vague': 'ombre01 visual04 cons02 lieux04',
    'rep_souffle': 'corps01 appren02 chi02 corps04',
    'rep_images': 'visual02 miniav02 4minut02 lieux06 visual05 miniav03 miniav01',
    'rep_silence': 'learnFirstSilence tradi06 lieux03 consci06 chi03',
    'rep_instant': 'tradi02 appren08 appren06 4minut04 appren02',
    'par_paix': 'cons06 buddhi02 tradi03 4minut03',
    'par_voir': 'tradi01 appren04 4minut04 appren03 buddhi03 consci06',
    'par_souffle': 'appren02 corps04 corps01 chi02',
    'par_mondes': 'corps03 savoir01 consci05 guides04 shaman02 consci01',
    'par_mot': 'ombre01 cons06 4minut01 cons02',
    'concret': 'appren06 4minut04 4minut05 visual03 appren04 tradi01 appren07',
    'petites_fois': '4minut01 4minut03 4minut05 tradi02',
    'longue': 'guides01 lieux02 visual07 chakra01 consci06 buddhi01',
    'rythme_mvt': 'tradi05 chi04 chi01',
    'soir_coeur': 'croiss03 guides01 4minut03 cons06 tradi10',
    'recitation': 'ombre01 cons02 cons06',
    'coin_calme': 'lieux02 visual07 appren06 visual04 learnFirstSilence',
    'partout': '4minut01 appren04 4minut04 4minut05 appren07',
    'musique': 'lieux07 lieux06 visual06 visual04',
}
REGLES = sq.regles([(si, k, S[k]) for si, k in [
    ('o:attente=1', 'dormir'),
    ('o:niveau=0', 'premiere'),
    ('o:obstacle=0 & o:avant=1', 'pensees_deja'), ('o:obstacle=0 & !o:avant=1', 'pensees_trains'),
    ('o:obstacle=1 & !o:attente=1', 'endort_yeux'),
    ('o:obstacle=2 | o:immobile=2', 'bouger_qi'),
    ('o:obstacle=5 & o:niveau=3', 'plusloin_nondual'), ('o:obstacle=5 & !o:niveau=0 & !o:niveau=3', 'plusloin_vide'),
    ('o:obstacle=3', 'vide_planete'), ('o:obstacle=4', 'ennui_planete'),
    ('o:endroit=0 & !o:attente=1 & !o:obstacle=1', 'lit'),
    # ce que tu attends, l'endroit, ton premier réflexe
    ('o:attente=0', 'calmer_objet'), ('o:attente=2', 'douceur_paix'), ('o:attente=3', 'conscience_reve'), ('o:attente=4', 'concentrer_point'),
    ('o:emotion=5', 'emotion_accueil'), ('o:emotion=3', 'emotion_bouger'), ('o:emotion=2', 'emotion_coeur'), ('o:emotion=4', 'emotion_forme'),
    ('o:emotion=1', 'emotion_souffle'), ('o:emotion=0', 'emotion_nuage'),
    ('o:avant=0', 'expire'), ('o:avant=2', 'phrase'), ('o:avant=3', 'scene_epreuve'), ('o:avant=4', 'epaules'), ('o:avant=5', 'ami'),
    ('o:avant=1 & !o:obstacle=0', 'observe'),
    ('o:endroit=2', 'transports_refuge'), ('o:endroit=3', 'dehors_foret'),
    ('o:explorer=0', 'mondes_archives'), ('o:explorer=1', 'voix_guide'), ('o:explorer=2', 'terre_sens'),
    ('o:developper=0', 'presence_bouchee'), ('o:developper=1', 'paix_arbre'), ('o:developper=2 & !o:attente=2', 'bienveillance'),
    ('o:developper=3', 'imagination'), ('o:developper=4', 'energie'), ('o:developper=5 & !o:attente=4', 'concentration'),
    ('o:figure=0', 'fig_moine'), ('o:figure=1', 'figure_qi'), ('o:figure=2', 'figure_chamane'), ('o:figure=3', 'fig_yogi'), ('o:figure=4', 'fig_gentil'),
    ('o:figure=5', 'fig_choeur'),
    ('o:son=3', 'tambour_feu'), ('o:son=5', 'vagues'), ('o:son=0', 'oiseaux'), ('o:son=1', 'chant'), ('o:son=4', 'silence'), ('o:son=2', 'musique'),
    ('o:lieu=0', 'temple'), ('o:lieu=1', 'foret'), ('o:lieu=2', 'grotte'), ('o:lieu=3', 'plage'), ('o:lieu=4', 'feu'), ('o:lieu=5', 'chambre'),
    ('o:sacre=0', 'priere'), ('o:sacre=1', 'rituels'), ('o:sacre=2', 'sacre_souffle'), ('o:sacre=3', 'concret'), ('o:sacre=4 & !o:lieu=0', 'silence_temple'),
    ('o:ancre=0', 'appui_souffle'), ('o:ancre=1', 'appui_tout'), ('o:ancre=2', 'appui_mot'), ('o:ancre=3', 'appui_image'), ('o:ancre=4', 'appui_corps'),
    ('o:ancre=5', 'appui_proche'),
    ('o:parole=0', 'par_paix'), ('o:parole=1 & !o:avant=1', 'par_voir'), ('o:parole=2 & !o:sacre=2', 'par_souffle'), ('o:parole=3', 'corps_tete'),
    ('o:parole=4 & !o:explorer=0', 'par_mondes'), ('o:parole=5 & !o:ancre=2', 'par_mot'),
    ('o:plage=0', 'mer_horizon'), ('o:plage=1', 'mer_compte'), ('o:plage=2', 'mer_sable'), ('o:plage=3 & !o:son=5', 'mer_souffle'), ('o:plage=4', 'ecrire'),
    ('o:plage=5', 'mer_rien'),
    ('o:immobile=0 & !o:obstacle=2', 'immobile_plaisir'), ('o:immobile=1 & !o:obstacle=2', 'immo_repere'), ('o:immobile=3 & !o:obstacle=2', 'immo_voyage'),
    ('o:dimanche=0', 'dim_marche'), ('o:dimanche=1', 'dim_silence'), ('o:dimanche=2', 'dim_chants'), ('o:dimanche=3', 'dim_proche'),
    ('o:dimanche=4', 'dim_reve'), ('o:dimanche=5', 'dim_etirer'),
    ('o:yeux=0 & !o:ancre=0', 'yeux_souffle'), ('o:yeux=1 & !o:ancre=4', 'yeux_corps'), ('o:yeux=2 & !o:ancre=3', 'yeux_images'), ('o:yeux=3', 'yeux_sons'),
    ('o:yeux=4 & !o:obstacle=0', 'yeux_pensees'), ('o:yeux=5', 'yeux_espace'),
    ('o:rythme=0', 'petites_fois'), ('o:rythme=1 & o:temps=2,3', 'longue'), ('o:rythme=2', 'rythme_mvt'), ('o:rythme=3', 'soir_coeur'),
    ('o:rythme=4', 'voyage_train'), ('o:rythme=5', 'recitation'),
    ('o:repetition=0 & !o:ancre=2', 'rep_vague'), ('o:repetition=1 & !o:ancre=0', 'rep_souffle'), ('o:repetition=2', 'rep_images'),
    ('o:repetition=3 & !o:voix=2', 'rep_silence'), ('o:repetition=4', 'rep_instant'),
    ('o:voix=0 & !o:explorer=1', 'voix_debut'), ('o:voix=1', 'consignes'), ('o:voix=2', 'silence_complet'), ('o:voix=3 & !o:ancre=2', 'mot_repete'),
    ('o:voix=4 & !o:rythme=2', 'mouvements'),
    ('o:attente=5', 'curiosite'), ('o:endroit=1', 'coin_calme'), ('o:endroit=4', 'partout'), ('o:niveau=0', 'court_debut'),
]] + [
    # en réserve : le temps choisi, quand les autres réponses n'ont pas assez de séances de cette durée
    ('o:temps=0', 'court_refuge', '4minut01=court_refuge 4minut05=court_corps 4minut02=court_souvenir 4minut03=court_gratitude 4minut04=court_objet learnFirstSilence=court_silence'),
    ('o:temps=0 & !o:niveau=0', 'pause_courte', '4minut03 4minut05 4minut01 4minut04 4minut02'),
    ('o:temps=1', 'temps_10', 'lieux04 appren04 corps03 appren06 lieux05 corps04'),
    ('o:temps=2', 'temps_20', 'lieux02 corps05 chi01 visual03 guides05'),
    ('o:temps=3', 'temps_30', 'guides01 chi02 miniav01 shaman03 savoir01 savoir02 shaman02 chakra01'),
])
# Les séances de chaque style, courtes et longues : l'une d'elles ouvre la liste, ou la suit
BASES = sq.bases({
    'attention': ('attention_1', 'tradi01=attention_1 appren04=attention_2 appren02=attention_3 4minut04 learnFirstSilence 4minut03 appren06 appren05 appren07 visual03 tradi02 appren01 chi02 consci06 corpsc04'),
    'zen': ('zen_1', 'learnFirstSilence=zen_1 tradi06=zen_2 lieux02=zen_3 lieux06 lieux03 lieux01 tradi02 consci06 chi03 buddhi01'),
    'mantra': ('mantra_c', 'visual04=mantra_1 ombre01=mantra_2 cons06 cons02 tradi08 consci03 trance02'),
    'coeur': ('coeur_1', 'cons06=coeur_1 tradi03=coeur_2 croiss03=coeur_3 4minut03 tradi04 croiss04 croiss02 ombre01 guides01 savoir02 guides03 buddhi02'),
    'visualisation': ('visualisation_1', 'visual02=visualisation_1 lieux05=visualisation_2 miniav02=visualisation_3 4minut01 4minut02 lieux06 lieux04 lieux02 miniav01 lieux07 visual06 visual05 miniav03 visual07'),
    'voyage': ('voyage_1', 'corps03 consci05=voyage_1 shaman03=voyage_2 consci04=voyage_3 guides04 savoir01 shaman02 microd01 astr08 consci01 shaman04 shaman01 reves01 trance03 trance02 guides02 guides05'),
    'corps': ('corps_1', 'chi01=corps_1 corps05=corps_2 chi04=corps_3 4minut05 tradi05 corps04 tradi07 chi02 appren01 chi03 corpsc01'),
    'souffle': ('souffle_1', 'corps01=souffle_1 corps04=souffle_2 corps02=souffle_3 learnFirstSilence=souffle_5 tradi02=souffle_6 tradi03=souffle_7 appren02=souffle_4 chi02'),
})
# Une réponse écarte des séances : pas de séance de sommeil ni d'immobilité pour qui s'endort ou s'agite, pas de voyage
# intérieur pour qui préfère la terre ou le silence, pas de prière pour qui ne la cherche pas, pas de marche au lit ni au
# bureau. '@lit' : au lit pour mieux dormir, seulement les séances calmes (sq.CALMES), et une seule qui réveille (« ~ »).
EXCLUS_SEANCES = [
    ('o:attente=1 & o:endroit=0', '@lit'),
    ('o:obstacle=1 & !o:attente=1', 'corpsc03 reves02 consci02 learnFirstSilence'),
    ('o:obstacle=2 | o:immobile=2', 'chi03 learnFirstSilence'),
    ('o:explorer=2,3', 'guides02 guides03 guides04 guides05 savoir01 savoir02 shaman01 shaman02 shaman03 shaman04 consci01 consci03 consci04 '
                       'consci05 consci07 reves01 trance02 trance03 trance07 3emeoe03 cosmiq01 cosmiq02 microd01 astr08 corps03'),
    ('!o:sacre=0', 'tradi08 tradi09'),
    ('o:sacre=3', 'guides03 buddhi06'),
    ('o:niveau=3', 'appren08 learnFirstSilence'),   # les « premières » séances, pas pour une habitude
    ('o:endroit=0,2 & !o:obstacle=2 & !o:immobile=2', 'tradi05 chi03 chi04 shaman01'),
]
# Deux réponses reliées par une phrase (outil.liens_rep), dans la carte « Ce que disent tes réponses » ; deux au plus.
# « !cle:X » : le style X le dit déjà avec ses deux phrases (ECHOS), inutile de le répéter.
LIENS = [
    ('o:attente=1 & o:obstacle=0', 'pensees_dormir'), ('o:obstacle=0 & o:avant=1', 'pensees_observe'),
    ('o:obstacle=1 & o:endroit=0', 'endort_lit'), ('o:explorer=0 & o:niveau=0', 'mondes_debut'),
    ('o:obstacle=5 & o:niveau=3', 'plusloin'), ('o:obstacle=3 & o:voix=0', 'voix_vide'),
    ('!cle:corps & o:emotion=3 & o:immobile=2 | !cle:corps & o:emotion=3 & o:obstacle=2', 'corps_mouvement'), ('o:immobile=2 & o:temps=2,3', 'bouger_long'),
    ('!cle:souffle & o:attente=0 & o:avant=0', 'souffle_stress'), ('!cle:coeur & o:attente=2 & o:avant=5', 'douceur_ami'),
    ('o:attente=4 & o:obstacle=4', 'concentrer_ennui'), ('o:obstacle=4 & o:temps=0', 'ennui_court'),
    ('o:endroit=2 & o:obstacle=0', 'transports_pensees'), ('o:son=4 & o:obstacle=0', 'silence_pensees'),
    ('o:avant=1 & o:emotion=5', 'dire_observe'), ('!cle:voyage & o:yeux=5 & o:explorer=0', 'espace_mondes'),
    ('!cle:mantra & o:avant=2 & o:parole=5', 'phrase_refuge'), ('o:attente=0 & o:temps=0', 'calmer_court'),
    ('o:niveau=0 & o:temps=2,3', 'long_debut'), ('o:temps=0 & o:rythme=0', 'court_souvent'),
    ('o:son=0 & o:endroit=3', 'nature_dehors'), ('!cle:souffle & o:son=5 & o:plage=3', 'mer_souffle'),
    ('!cle:corps & o:yeux=1 & o:parole=3', 'corps_premier'), ('!cle:visualisation & o:voix=0 & o:yeux=2', 'voix_images'),
    ('o:voix=1 & o:son=4', 'voix_silence'), ('!cle:mantra & o:dimanche=2 & o:figure=5', 'chant_choeur'),
    ('o:sacre=3 & o:developper=0', 'concret_present'), ('o:rythme=3 & o:endroit=0', 'soir_lit'),
]
# « Ton premier pas » : l'endroit où tu médites, et la séance de la liste qui va avec ({m})
PREMIER = [('o:attente=1', 'lit', 'dormir,dormir_voyage'), ('o:endroit=0 & o:obstacle=1', 'lit_assis'), ('o:endroit=0', 'lit', 'lit'),
           ('o:endroit=2', 'trajet', 'transports_refuge,calmer_objet,calmer_corps,epaules,court_gratitude,transports_yeux'),
           ('o:endroit=3', 'dehors', 'dehors_foret,bouger_marche,oiseaux,foret,dim_marche'), ('o:endroit=1', 'coin'), ('o:endroit=4', 'partout')]
# Outils du site selon tes réponses (libellés : outil.outils_t), après les deux liens du style ; quatre liens au plus
LIENS_SI = [('o:temps=0|o:attente=0', 'sphere'), ('o:attente=1|o:endroit=0', 'calcsommeil'), ('o:obstacle=2|o:immobile=2', 'jacobson'),
            ('o:niveau=0|o:niveau=1', 'programme'), ('o:son=4', 'minuteur'), ('o:son=0', 'sons'), ('o:obstacle=0', 'mandala'),
            ('o:niveau=3', 'defis')]

# ───── images (assets/outils/types/, 1x et 2x ; textes alternatifs et titres : outil.images du JSON) ─────
IMG = '/assets/outils/types/'
MEDAILLONS = {'attention': 'medaillon-feuille-rosee', 'zen': 'medaillon-jardin-zen', 'mantra': 'medaillon-mala-perles',
              'coeur': 'medaillon-coeur-quartz', 'visualisation': 'medaillon-sphere-cristal', 'voyage': 'medaillon-portail-etoile',
              'corps': 'medaillon-mains-lumiere', 'souffle': 'medaillon-plume-galet'}
PETITES = {'conseils': 'carnet-cuir-dore', 'traditions': 'parchemin-mandala-peint', 'soir': 'lanterne-lune-etoiles'}
# tour 3 (12-12) : « Essayer ton style » : l'outil du site et son réglage. Dans l'app, une ancre avec « = » ne passe pas :
# les sons s'ouvrent alors sans mélange choisi
ESSAI = {'attention': ('minuteur', '#3'), 'zen': ('minuteur', '#3'), 'mantra': ('minuteur', '#3'), 'coeur': ('minuteur', '#3'),
         'visualisation': ('sons', '#oiseaux=55,riviere=35'), 'voyage': ('mandala', ''), 'corps': ('bodyscan', ''), 'souffle': ('sphere', '#46')}
ACC_ESSAI = {'minuteur': '212,175,106', 'sons': '110,200,230', 'mandala': '214,140,222', 'bodyscan': '160,140,255', 'sphere': '120,190,235'}
_DISQUE = f"image-set(url({IMG}ciel-galaxie-spirale-256.webp) 1x,url({IMG}ciel-galaxie-spirale-512.webp) 2x)"
_ANNEAU = f"image-set(url({IMG}anneau-astrolabe-dore-320.webp) 1x,url({IMG}anneau-astrolabe-dore-640.webp) 2x)"

# Forme de la constellation sur l'accueil (avant la première réponse)
REPOS = [.78, .5, .7, .46, .86, .56, .72, .5]
C0, R0, R1, RM = 160, 26, 118, 141   # centre, rayon d'une valeur nulle, d'une valeur pleine, des médaillons
DOSSIER = {'fr': 'outils', 'en': 'tools', 'es': 'herramientas'}
PLAN = {'minuteur': ('minuteur-en-ligne', 'meditation-timer-online', 'temporizador-online'),
        'sons': ('bruit-blanc-sons-relaxants', 'white-noise-nature-sounds', 'ruido-blanco-sonidos-relajantes'),
        'symboles': ('symboles-spirituels', 'spiritual-symbols', 'simbolos-budistas'),
        'test': ('test-meditation', 'meditation-quiz', 'test-de-meditacion'),
        'programme': ('programme-de-meditation', 'meditation-program', 'programa-de-meditacion'),
        'mandala': ('mandala-anime', 'mandala-meditation', 'mandala-animado'),
        'bodyscan': ('body-scan-guide', 'guided-body-scan', 'body-scan-guiado'),
        'sphere': ('inspirer-expirer', 'breathing-bubble', 'inhala-exhala')}

_CSS = """
.ty{position:relative}
.ty .ot-pc{max-width:none;margin:0}
.ty-ciel{position:relative;display:flex;flex-direction:column;align-items:center;margin:0 auto;width:100%}
.ty-halo{position:absolute;left:50%;top:-4%;width:min(112%,360px);aspect-ratio:1;transform:translateX(-50%);border-radius:50%;pointer-events:none;
 background:radial-gradient(closest-side,rgba(var(--w,243,200,130),.30),rgba(var(--w,243,200,130),.07) 58%,rgba(10,10,20,0));
 transition:background .8s;animation:ty-halo 9s ease-in-out infinite}
@keyframes ty-halo{0%,100%{opacity:.6;transform:translateX(-50%) scale(.95)}50%{opacity:1;transform:translateX(-50%) scale(1.04)}}
.ty-carte{position:relative;width:min(100%,320px);aspect-ratio:1;isolation:isolate}
.ty-carte::before{content:"";position:absolute;inset:3%;border-radius:50%;box-shadow:0 26px 40px -12px rgba(0,0,0,.8),0 0 60px -10px rgba(226,186,118,.35);z-index:-1}
.ty-disque{position:absolute;inset:9.4%;border-radius:50%;background:#15132b url(§IMG§ciel-galaxie-spirale-512.webp) center/100% 100% no-repeat;
 background-image:-webkit-§DISQUE§;background-image:§DISQUE§;animation:ty-tourne 420s linear infinite}
.ty-anneau{position:absolute;inset:0;pointer-events:none;background:url(§IMG§anneau-astrolabe-dore-640.webp) center/100% 100% no-repeat;
 background-image:-webkit-§ANNEAU§;background-image:§ANNEAU§}
.ty-c{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.ty-oc{fill:none;stroke:rgba(243,217,164,.13);stroke-width:.8}.ty-oc.b{stroke:rgba(243,217,164,.32);stroke-width:1}
.ty-ax{stroke:rgba(243,217,164,.14);stroke-width:.8;stroke-dasharray:1.5 4}
.ty-et{transform-origin:160px 160px;animation:ty-tourne 300s linear infinite}
.ty-et circle{fill:#fff8e6;animation:ty-scint 4.6s ease-in-out infinite}
@keyframes ty-scint{0%,100%{opacity:.15}50%{opacity:.95}}
@keyframes ty-tourne{to{transform:rotate(360deg)}}
.ty-fil{opacity:0;animation:ty-fil 13s ease-in 4s infinite}
@keyframes ty-fil{0%{opacity:0;transform:translate(0,0)}2%{opacity:1}9%{opacity:0;transform:translate(-120px,78px)}100%{opacity:0;transform:translate(-120px,78px)}}
.ty-forme{transform-origin:160px 160px}
.ty-poly{fill:url(#ty-g-poly);stroke:#F6DEAA;stroke-width:1.3;stroke-linejoin:round;
 filter:drop-shadow(0 0 6px rgba(var(--w,243,200,130),.9)) drop-shadow(0 0 16px rgba(var(--w,243,200,130),.45))}
.ty-pt-h{fill:url(#ty-g-pt);opacity:.75;transition:opacity .5s}
.ty-pt-e{fill:#fffaf0;transform:scale(.62);transform-box:fill-box;transform-origin:center;transition:transform .5s}
.ty-pt.on .ty-pt-e{transform:scale(1.15)}.ty-pt.on .ty-pt-h{opacity:1}
.ty-md{position:absolute;width:13.75%;aspect-ratio:1;transform:translate(-50%,-50%);border-radius:50%;
 transition:opacity .6s,transform .9s cubic-bezier(.3,1.45,.5,1),filter .6s}
.ty-md img{position:relative;display:block;width:100%;height:100%;margin:0;border:0;filter:drop-shadow(0 3px 4px rgba(0,0,0,.55))}
.ty-md::before{content:"";position:absolute;inset:-30%;border-radius:50%;pointer-events:none;opacity:0;transition:opacity .6s;
 background:radial-gradient(closest-side,rgba(var(--c),.8),rgba(var(--c),.22) 55%,rgba(var(--c),0))}
.ty-md.on{transform:translate(-50%,-50%) scale(1.14)}
.ty-md.on::before{opacity:1;animation:ty-pouls 2.6s ease-in-out infinite}
@keyframes ty-pouls{0%,100%{opacity:.6}50%{opacity:1}}
.ty[data-etat=res] .ty-md:not(.on){opacity:.55;filter:saturate(.55) brightness(.85)}
.ty[data-etat=res] .ty-md.on{transform:translate(-50%,-50%) scale(1.24)}
.ty[data-etat=intro] .ty-forme{animation:ty-respire 9s ease-in-out infinite}
@keyframes ty-respire{0%,100%{transform:rotate(-7deg) scale(.93)}50%{transform:rotate(7deg) scale(1.04)}}
.ty[data-etat=intro] .ty-md::before{animation:ty-phare 16s linear infinite}
.ty[data-etat=intro] .ty-md:nth-of-type(2)::before{animation-delay:2s}.ty[data-etat=intro] .ty-md:nth-of-type(3)::before{animation-delay:4s}
.ty[data-etat=intro] .ty-md:nth-of-type(4)::before{animation-delay:6s}.ty[data-etat=intro] .ty-md:nth-of-type(5)::before{animation-delay:8s}
.ty[data-etat=intro] .ty-md:nth-of-type(6)::before{animation-delay:10s}.ty[data-etat=intro] .ty-md:nth-of-type(7)::before{animation-delay:12s}
.ty[data-etat=intro] .ty-md:nth-of-type(8)::before{animation-delay:14s}
@keyframes ty-phare{0%{opacity:1}12%{opacity:0}94%{opacity:0}100%{opacity:1}}
.ty-cap{margin:14px 0 0;text-align:center;min-height:3.2em}
.ty-cap-k{display:block;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.ty-cap-n{display:block;margin-top:6px;font:600 clamp(22px,2.6vw,27px)/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.ty-cap-n::first-letter{text-transform:uppercase}
.ty[data-etat=res] .ty-cap{display:none}
.ty .ot-pc-intro .ot-h{font-size:clamp(28px,3.4vw,40px)}
.ty .ot-cl li{grid-template-columns:minmax(0,1.25fr) minmax(0,2fr) 48px}
.ty .ot-cl li>span{display:flex;align-items:center;gap:9px;min-width:0}
.ty .ot-cl .ty-cl-ic{flex:none;width:30px;height:30px;margin:0;border:0}
.ty .ot-cl i{height:10px;background:linear-gradient(180deg,rgba(0,0,0,.38),rgba(255,255,255,.05));
 box-shadow:inset 0 1px 2px rgba(0,0,0,.65),0 0 0 1px rgba(243,217,164,.16)}
.ty .ot-cl b{position:relative;background:linear-gradient(90deg,rgba(var(--acc-rgb),.45),rgb(var(--acc-rgb)) 72%,#fff3d6);
 box-shadow:0 0 12px rgba(var(--acc-rgb),.55)}
.ty .ot-cl b::after{content:"";position:absolute;left:4px;right:4px;top:1.5px;height:2.5px;border-radius:9px;background:rgba(255,255,255,.38)}
.ty-r .ot-r-h{font-size:clamp(31px,3.9vw,43px)}
.ty-r .ot-r-p{font-size:17px;color:var(--ink)}
.ty-pq{display:flex;gap:14px;align-items:flex-start;margin:16px 0 8px;padding:14px 16px;border-radius:18px;border:1px solid rgba(var(--acc-rgb),.32);
 background:radial-gradient(120% 140% at 0% 0%,rgba(var(--acc-rgb),.14),rgba(255,255,255,.015) 60%)}
.ty-pq>img{flex:none;width:54px;height:54px;margin:2px 0 0;border:0;filter:drop-shadow(0 4px 8px rgba(0,0,0,.5))}
.ty-pq-k{margin:0 0 5px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:rgb(var(--acc-rgb))}
.ty-pq-p{margin:0;font-size:15.5px;line-height:1.6;color:var(--ink)}
.ty-duo{position:relative;margin:-6px 0 14px;padding:10px 14px 10px 36px;border-radius:14px;font-size:14.5px;line-height:1.55;color:var(--ink);
 background:linear-gradient(90deg,rgba(243,217,164,.10),rgba(243,217,164,0))}
.ty-duo::before{content:"✦";position:absolute;left:13px;top:9px;color:var(--gold);text-shadow:0 0 8px rgba(243,217,164,.8)}
.ty-trio{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:18px 0 6px}
.ty-trio section:first-child{grid-column:1/-1}
.ty-trio section{padding:15px 16px;border-radius:18px;border:1px solid rgba(var(--acc-rgb),.3);
 background:linear-gradient(180deg,rgba(var(--acc-rgb),.09),rgba(255,255,255,.01))}
.ty-trio h3{display:flex;align-items:center;gap:9px;margin:0 0 10px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;
 text-transform:uppercase;color:rgb(var(--acc-rgb))}
.ty-trio h3 img{flex:none;width:28px;height:28px;margin:0;border:0;filter:drop-shadow(0 2px 4px rgba(0,0,0,.5))}
.ty-trio ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.ty-trio li,.ty-trio p{position:relative;margin:0;font-size:14.5px;line-height:1.55;color:var(--ink)}
.ty-trio li{padding-left:16px}
.ty-trio li::before{content:"";position:absolute;left:2px;top:.62em;width:5px;height:5px;border-radius:50%;background:rgb(var(--acc-rgb));box-shadow:0 0 6px rgb(var(--acc-rgb))}
.ty-trio section:first-child li{padding-left:22px}
.ty-trio section:first-child li::before{content:"✦";width:auto;height:auto;top:0;left:0;background:none;box-shadow:none;font-size:13px;
 color:rgb(var(--acc-rgb));text-shadow:0 0 8px rgb(var(--acc-rgb))}
.ty-liens{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.ty-liens a{display:flex;align-items:center;gap:12px;min-height:58px;box-sizing:border-box;height:100%;padding:9px 16px 9px 10px;border-radius:16px;
 text-decoration:none;border:1px solid rgba(var(--acc-rgb),.3);background:rgba(255,255,255,.02);font:600 17px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;
 transition:border-color .15s,background .15s}
.ty-liens a:hover{border-color:rgba(var(--acc-rgb),.75);background:rgba(var(--acc-rgb),.08)}
.ty-liens a img{flex:none;width:38px;height:38px;margin:0;border:0;border-radius:10px}
.ty-liens a b{flex:1;font-weight:600;min-width:0}
.ty-liens a span{flex:none;color:rgb(var(--acc-rgb));font-family:'Avenir Next',sans-serif}
#huit-styles .pl-cards b,#eight-styles .pl-cards b,#ocho-estilos .pl-cards b{display:flex;align-items:center;gap:12px}
#huit-styles .pl-cards b::before,#eight-styles .pl-cards b::before,#ocho-estilos .pl-cards b::before{content:"";flex:none;width:46px;height:46px;background:center/100% 100% no-repeat;filter:drop-shadow(0 3px 5px rgba(0,0,0,.5))}
§CARTES§
.ty-r .ot-med a>span:first-child:empty{width:50px;height:50px;background:center/100% 100% no-repeat;filter:drop-shadow(0 3px 5px rgba(0,0,0,.45))}
§SANSICONE§
/* tour 3 (12-12) : « Essayer ton style » et « Comparer deux styles » */
.ty-essai{list-style:none;padding:0;margin:0 0 6px}
.ty-essai a{display:flex;align-items:center;gap:12px;box-sizing:border-box;padding:12px 14px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(var(--o),.4);background:linear-gradient(180deg,rgba(var(--o),.1),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.ty-essai a:hover{border-color:rgba(var(--o),.8);background:rgba(var(--o),.14)}
.ty-ei{flex:0 0 46px;display:flex;align-items:center;justify-content:center;width:46px;height:46px;border-radius:50%;
 border:1px solid rgba(var(--o),.5);background:radial-gradient(circle at 50% 35%,rgba(var(--o),.26),rgba(var(--o),.03) 70%)}
.ty-ei img.ot-ic{width:40px;height:40px}
.ty-essai b{display:block;font:600 19px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.ty-essai em{display:block;margin-top:3px;font:normal 13.5px/1.4 'Avenir Next',sans-serif;color:var(--muted)}
.ty-essai a>span:last-child{flex:1;min-width:0}
.ty-cmp{margin:22px 0 6px;padding:16px 16px 14px;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.02)}
.ty-cmp>.ot-r-t{margin:0 0 4px}
.ty-cmp-p{margin:0 0 12px;font-size:14px;line-height:1.5;color:var(--muted)}
.ty-cmp-g{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.ty-cmp-ch{position:relative;display:flex;align-items:center;justify-content:center;gap:7px;min-height:40px;box-sizing:border-box;padding:0 12px;
 border-radius:12px;border:1px dashed rgba(212,175,106,.5);background:rgba(212,175,106,.05);color:var(--gold,#D4AF6A);
 font:600 13px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:border-color .15s,background .15s}
.ty-cmp-ch::after{content:"";flex:none;width:7px;height:7px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:translateY(-2px) rotate(45deg)}
.ty-cmp-ch:hover{border-color:rgba(212,175,106,.85);background:rgba(212,175,106,.1)}
.ty-cmp-ch:focus-within{outline:2px solid #F3D9A4;outline-offset:2px}
/* la liste du téléphone ou du navigateur s'ouvre sur toute la pastille ; le style choisi se lit sur la carte (rien de coupé) */
.ty-cmp-s{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer;font-size:16px;-webkit-appearance:none;appearance:none}
.ty-cmp-c{margin-top:10px;padding:12px 12px 12px;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.35);border-top:2px solid rgba(var(--acc-rgb),.8);
 background:radial-gradient(130% 60% at 50% 0%,rgba(var(--acc-rgb),.14),rgba(var(--acc-rgb),.02) 65%,rgba(10,10,20,.25))}
.ty-cmp-c>img{display:block;width:48px;height:48px;margin:0 0 6px}
.ty-cmp-n{margin:0;font:600 18px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.ty-cmp-pc{display:flex;align-items:center;gap:8px;margin:8px 0 2px;font:500 12.5px/1.2 'Avenir Next',sans-serif;color:var(--muted)}
.ty-cmp-pc b{font-weight:600;color:#fff7e8;font-variant-numeric:tabular-nums}
.ty-cmp-bar{display:block;height:4px;margin:0 0 10px;border-radius:99px;background:rgba(255,255,255,.1);overflow:hidden}
.ty-cmp-bar i{display:block;height:100%;width:0;border-radius:99px;background:rgb(var(--acc-rgb));box-shadow:0 0 8px rgba(var(--acc-rgb),.7);transition:width .6s ease}
.ty-cmp-c dl{margin:0;display:grid;gap:8px}
.ty-cmp-c dt{font:600 10.5px/1.3 'Avenir Next',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:rgb(var(--acc-rgb))}
.ty-cmp-c dd{margin:3px 0 0;font-size:14px;line-height:1.5;color:var(--ink)}
@media(max-width:400px){.ty-cmp{padding:14px 12px 12px}.ty-cmp-g{gap:8px}.ty-cmp-c{padding:10px 10px 11px}.ty-cmp-c dd{font-size:13.5px}
}
@media(max-width:349px){.ty-cmp-c{padding:12px 6px}.ty-cmp-n{font-size:15px}}
@media(prefers-reduced-motion:reduce){.ty-cmp-bar i{transition:none}}
@media(min-width:861px){
 .ty{display:grid;grid-template-columns:minmax(270px,340px) minmax(0,1fr);gap:clamp(26px,4vw,48px);align-items:start}
 .ty-ciel{position:sticky;top:92px;padding:4px 0}
 .ty[data-etat=intro]{align-items:center}
 .ty .ot-pc-intro{text-align:left}
 .ty .ot-pc-intro .ot-p{margin-left:0}
 .ty .ot-pc-meta{justify-content:flex-start}
 .ty .ot-pc fieldset{margin-top:14px}
}
@media(max-width:860px){
 .ty-ciel{width:min(100%,270px);margin-bottom:6px}
 .ty[data-etat=q] .ty-ciel{width:132px;margin:2px auto 0}
 .ty[data-etat=q] .ty-cap,.ty[data-etat=q] .ty-halo,.ty[data-etat=q] .ty-fil{display:none}
 .ty[data-etat=res] .ty-ciel{width:min(100%,220px);margin-bottom:12px}
 .ty-trio{grid-template-columns:1fr}
}
@media(max-width:560px){.ty-liens{grid-template-columns:1fr}.ty-pq>img{width:44px;height:44px}
 .ty .ot-cl li{grid-template-columns:minmax(0,1fr) 46px;row-gap:7px}.ty .ot-cl li>i{grid-column:1/-1;grid-row:2}}
@media(prefers-reduced-motion:reduce){.ty-halo,.ty-et,.ty-et circle,.ty-disque,.ty-fil,.ty[data-etat] .ty-forme,.ty .ty-md::before{animation:none}
 .ty-fil{display:none}.ty-md,.ty-pt-e,.ty-pt-h{transition:none}}
"""
# Cartes « Les huit styles » de l'article (même ordre que STYLES ; id de la section dans chaque langue) : le médaillon du
# style devant chaque titre
HUIT = ('#huit-styles', '#eight-styles', '#ocho-estilos')
_CARTES = ''.join(
    ','.join(f'{h} .pl-cards li:nth-child({i + 1}) b::before' for h in HUIT) + f'{{background-image:url({IMG}{MEDAILLONS[k]}-96.webp);'
    f'background-image:image-set(url({IMG}{MEDAILLONS[k]}-48.webp) 1x,url({IMG}{MEDAILLONS[k]}-96.webp) 2x)}}\n'
    for i, k in enumerate(STYLES)).rstrip()
# Séance de l'app sans icône dans le catalogue (_tools/icones_meditations.json : séances « tradi » et appren08) : le
# médaillon du style à sa place, plutôt qu'une case vide
_SANS_ICONE = ''.join(f'.ty-r[data-ty-r="{k}"] .ot-med a>span:first-child:empty{{background-image:url({IMG}{MEDAILLONS[k]}-96.webp)}}\n'
                      for k in STYLES).rstrip()
CSS = (_CSS.replace('§DISQUE§', _DISQUE).replace('§ANNEAU§', _ANNEAU).replace('§IMG§', IMG).replace('§CARTES§', _CARTES)
       .replace('§SANSICONE§', _SANS_ICONE))


def _pt(a, r, c=C0):
    t = math.radians(a)
    return c + r * math.sin(t), c - r * math.cos(t)


def medaillon(c, k, t, charge='lazy', sizes=None):
    """Médaillon d'or d'un style (image de l'app sertie), décrit dans la langue de la page."""
    f = IMG + MEDAILLONS[k]
    alt, ti = c.o['images'][k]
    return (f'<img src="{f}-48.webp" srcset="{f}-48.webp 48w, {f}-96.webp 96w" sizes="{sizes or str(t) + "px"}" width="{t}" height="{t}" '
            f'alt="{c.E(alt)}" title="{c.E(ti)}" loading="{charge}" decoding="async" data-nosm>')


def petite(c, k):
    """Petite icône peinte d'un titre du bilan (carnet, parchemin, lanterne)."""
    f = IMG + PETITES[k]
    alt, ti = c.o['images'][k]
    return (f'<img src="{f}-28.webp" srcset="{f}-28.webp 28w, {f}-56.webp 56w" sizes="28px" width="28" height="28" '
            f'alt="{c.E(alt)}" title="{c.E(ti)}" loading="lazy" decoding="async" data-nosm>')


def carte(c):
    """Carte du ciel en astrolabe : disque de galaxie (tourne lentement), cercles et axes, étoiles qui scintillent, une étoile
    filante, la constellation (polygone et pointes en étoile, déplacée par types.js), l'anneau d'or et les huit médaillons."""
    g = random.Random(23)
    et = ''
    for _ in range(34):
        x, y = _pt(g.uniform(0, 360), g.uniform(16, 122))
        et += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{g.uniform(.45, 1.25):.2f}" '
               f'style="animation-delay:-{g.uniform(0, 6):.1f}s;animation-duration:{g.uniform(3.2, 7.5):.1f}s"/>')
    oc = ''.join(f'<circle class="ty-oc{" b" if r == R1 else ""}" cx="160" cy="160" r="{r:.1f}"/>' for r in (R0 + (R1 - R0) * k / 4 for k in (1, 2, 3, 4)))
    ax = ''.join('<line class="ty-ax" x1="160" y1="160" x2="%.1f" y2="%.1f"/>' % _pt(i * 45, R1) for i in range(8))
    pts = [_pt(i * 45, R0 + (R1 - R0) * v) for i, v in enumerate(REPOS)]
    poly = ' '.join('%.1f,%.1f' % p for p in pts)
    etoile = 'M0-7C.9-1.6 1.6-.9 7 0 1.6.9.9 1.6 0 7-.9 1.6-1.6.9-7 0-1.6-.9-.9-1.6 0-7z'
    dots = ''.join(f'<g class="ty-pt" data-ty-p="{i}" transform="translate({x:.1f} {y:.1f})"><circle class="ty-pt-h" r="9"/>'
                   f'<path class="ty-pt-e" d="{etoile}"/></g>' for i, (x, y) in enumerate(pts))
    defs = ('<radialGradient id="ty-g-poly" gradientUnits="userSpaceOnUse" cx="160" cy="160" r="118">'
            '<stop offset="0" style="stop-color:rgb(var(--w,243,200,130));stop-opacity:.06"/>'
            '<stop offset=".72" style="stop-color:rgb(var(--w,243,200,130));stop-opacity:.26"/>'
            '<stop offset="1" style="stop-color:rgb(var(--w,243,200,130));stop-opacity:.5"/></radialGradient>'
            '<radialGradient id="ty-g-pt"><stop offset="0" stop-color="#fff3d0" stop-opacity=".95"/>'
            '<stop offset=".35" style="stop-color:rgb(var(--w,243,200,130));stop-opacity:.55"/>'
            '<stop offset="1" style="stop-color:rgb(var(--w,243,200,130));stop-opacity:0"/></radialGradient>'
            '<linearGradient id="ty-g-fil" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff8e0"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<clipPath id="ty-clip"><circle cx="160" cy="160" r="126"/></clipPath>')
    svg = (f'<svg class="ty-c" viewBox="0 0 320 320" focusable="false"><defs>{defs}</defs>'
           f'<g class="ty-et">{et}</g><g clip-path="url(#ty-clip)"><g class="ty-fil"><line x1="262" y1="45" x2="216" y2="74" '
           f'stroke="url(#ty-g-fil)" stroke-width="1.6" stroke-linecap="round"/></g></g>{oc}{ax}'
           f'<g class="ty-forme"><polygon class="ty-poly" points="{poly}"/>{dots}</g></svg>')
    md = ''
    for i, k in enumerate(STYLES):
        x, y = _pt(i * 45, RM)
        md += (f'<span class="ty-md" data-ty-s="{k}" style="left:{x / 3.2:.2f}%;top:{y / 3.2:.2f}%;--c:{COUL[k]}">'
               + medaillon(c, k, 48, 'eager', '(max-width: 860px) 30px, 44px') + '</span>')
    return f'<div class="ty-carte"><div class="ty-disque"></div>{svg}<div class="ty-anneau"></div>{md}</div>'


def acc(k):
    for m in list(sys.modules.values()):
        a = getattr(m, 'ACC', None)
        if isinstance(a, dict) and getattr(m, 'page_outil', None) and k in a: return a[k]
    return '212,175,106'


def lien(c, h):
    """Adresse d'un lien du résultat : « outil:<clé> » → page de l'outil (adresse du plan si elle n'est pas encore construite)."""
    if not h.startswith('outil:'): return h
    k = h[6:]
    if c.chemin(k): return c.chemin(k)
    s = PLAN.get(k)
    return f'/{c.lang}/{DOSSIER[c.lang]}/{s[("fr", "en", "es").index(c.lang)]}.html' if s else None


def _si(c, cond):
    return f' data-si="{c.E(cond)}"' if cond else ''


def _lien_li(c, h, texte, img, cond=None):
    u = lien(c, h)
    if not u: return ''
    return f'<li{_si(c, cond)}><a href="{u}">{img}<b>{c.E(texte)}</b><span aria-hidden="true">→</span></a></li>'


def essai_html(c, k):
    """Tour 3 (12-12) : « Tout de suite » : une carte vers l'outil qui va avec le style, déjà réglé quand il le peut."""
    o, E = c.o, c.E
    t, h = ESSAI[k]
    u = c.chemin(t)
    if not u: return ''
    return (f'<p class="ot-r-t">{E(o["suite_t"])}</p><ul class="ty-essai"><li><a href="{u}{h}" style="--o:{ACC_ESSAI.get(t, "212,175,106")}" data-ty-essai="{t}">'
            f'<span class="ty-ei">{c.icone(t, "", 40, c.lang)}</span><span><b>{E(o["essai_b"])}</b><em>{E(o["essais"][k])}</em></span></a></li></ul>')


def comparer_html(c):
    """Tour 3 (12-12) : « Comparer deux styles », une seule fois dans la page (types.js le pose dans le résultat affiché) :
    deux listes des huit styles et, pour chacun, sa colonne (médaillon, titre, accord rempli par types.js, astuce, premier
    pas court)."""
    o, E, R = c.o, c.E, c.R
    opts = ''.join(f'<option value="{k}">{E(o["styles"][k]["nom"][:1].upper() + o["styles"][k]["nom"][1:])}</option>' for k in STYLES)
    sel = ''.join(f'<div><label class="ty-cmp-ch"><span aria-hidden="true">{E(o["cmp_changer"])}</span>'
                  f'<select class="ty-cmp-s" aria-label="{E(o[a])}">{opts}</select></label><div class="ty-cmp-z"></div></div>' for a in ('cmp_a', 'cmp_b'))
    cols = ''.join(f'<div class="ty-cmp-c" data-ty-c="{k}" style="--acc-rgb:{COUL[k]}">{medaillon(c, k, 48)}'
                   f'<p class="ty-cmp-n">{E(o["styles"][k]["titre"])}</p>'
                   f'<p class="ty-cmp-pc"><span>{E(o["cmp_accord"])}</span><b data-ty-pc></b></p><span class="ty-cmp-bar" aria-hidden="true"><i></i></span>'
                   f'<dl><div><dt>{E(o["cmp_astuce"])}</dt><dd>{R(o["styles"][k]["astuce"])}</dd></div>'
                   f'<div><dt>{E(o["cmp_debut"])}</dt><dd>{R(o["styles"][k]["soir_court"])}</dd></div></dl></div>' for k in STYLES)
    return (f'<template data-ty-cmp><section class="ty-cmp" aria-labelledby="ty-cmp-t"><p class="ot-r-t" id="ty-cmp-t">{E(o["cmp_t"])}</p>'
            f'<p class="ty-cmp-p">{E(o["cmp_p"])}</p><div class="ty-cmp-g">{sel}</div>{cols}</section></template>')


def resultat(c, k):
    o, E, R = c.o, c.E, c.R
    s = o['styles'][k]
    # ce que disent tes réponses : deux phrases au plus, sinon le repli
    ech = ''.join(f'<span{_si(c, cond)}>{R(t)}</span> ' for cond, t in zip(ECHOS[k], s['echos'])) + f'<span data-sinon>{R(s["repli"])}</span>'
    pq = (f'<div class="ty-pq">{medaillon(c, k, 54)}<div><p class="ty-pq-k">{E(o["pq_t"])}</p>'
          f'<p class="ty-pq-p" data-garde="2" data-echo="2">{ech}</p>{sq.liens_html(c, LIENS, "")}</div></div>')
    # style complémentaire : seul celui qui est 2e reste (rang), et types.js le retire s'il ne talonne pas le premier
    duo = ''.join(f'<p class="ty-duo"{_si(c, "rang:" + y + "=2")} data-ty-duo>{R(o["styles"][y]["duo"])}</p>' for y in STYLES if y != k)
    # trois conseils, les traditions, ce soir
    cs = ([f'<li>{R(s["astuce"])}</li>']
          + [f'<li{_si(c, cond)} data-echo="1">{R(o["conseils"][cid])}</li>' for cid, cond in CONSEILS if cid not in EXCLUS.get(k, ())]
          + [f'<li data-sinon>{R(o["conseils"][x])}</li>' for x in REPLI_CONSEILS] + [f'<li>{R(o["conseils"][TOUJOURS])}</li>'])
    trio = (f'<div class="ty-trio"><section><h3>{petite(c, "conseils")}<span>{E(o["conseils_t"])}</span></h3><ul data-garde="3">{"".join(cs)}</ul></section>'
            f'<section><h3>{petite(c, "traditions")}<span>{E(o["trad_t"])}</span></h3><ul>' + ''.join(f'<li>{R(x)}</li>' for x in s['traditions']) + '</ul></section>'
            f'<section><h3>{petite(c, "soir")}<span>{E(o["soir_t"])}</span></h3><p{_si(c, COURT)}>{R(s["soir_court"])}</p>'
            f'<p data-sinon>{R(s["soir"])}</p></section></div>')
    essai = 'outil:' + ESSAI[k][0]   # tour 3 : l'outil de « Essayer ton style » n'est pas répété ici
    base = [h for _, h in s['liens']] + [essai]
    ls = ''.join(_lien_li(c, h, t, c.icone(h[6:], '', 38, c.lang) if h.startswith('outil:') else medaillon(c, k, 38)) for t, h in s['liens'] if h != essai)
    ls += ''.join(_lien_li(c, 'outil:' + tk, o['outils_t'][tk], c.icone(tk, '', 38, c.lang), cond)
                  for cond, tk in LIENS_SI if 'outil:' + tk not in base)
    liens = f'<p class="ot-r-t">{E(o["liens_t"])}</p><ul class="ty-liens" data-garde="4">{ls}</ul>' if ls else ''
    # 18-12 : ce qui parle de toi d'abord (réponses, séances choisies, premier pas), puis l'outil, la constellation et les conseils
    extra = (f'{pq}{sq.bloc_html(c, o["seances_t"])}{sq.premier_html(c, PREMIER, o["premier_t"])}{essai_html(c, k)}'
             f'<p class="ot-r-t">{E(o["cl_t"])}</p><div data-classement></div>{duo}<div data-ty-cmp></div>'
             f'{trio}<div data-appris hidden></div>{liens}')
    h = c.resultat(f'<em>{E(s["titre"])}</em>', R(s['portrait']), (), (), None, app_texte=o['app'], extra=extra, eyebrow=o['res_k'])
    return f'<div class="ty-r" data-ty-r="{k}" style="--acc-rgb:{COUL[k]};--accc:rgb({COUL[k]})">{h}</div>'


def widget(c):
    o, E = c.o, c.E
    html = c.parcours(o['intro_t'], o['intro_p'], o['commencer'], {k: resultat(c, k) for k in STYLES}, o['meta'])
    ciel = (f'<div class="ty-ciel" aria-hidden="true"><div class="ty-halo"></div>{carte(c)}'
            f'<p class="ty-cap"><span class="ty-cap-k">{E(o["cap"][0])}</span><b class="ty-cap-n">{E(o["cap"][1])}</b></p></div>')
    return f'<div class="ty" data-etat="intro">{ciel}{html}{comparer_html(c)}{sq.liste_html(c, REGLES, BASES)}</div>'



def descriptions_icones(c, qs, extra=None):
    """alt et title des icônes peintes de la page (parcours.js les lit dans « icones ») : outil.icones du JSON de la
    langue, une courte description de l'objet peint. Une icône sans description arrête la construction."""
    D = c.o.get('icones') or {}
    noms = sorted({q['ic'] for q in qs if q.get('ic')} | {o['ic'] for q in qs for o in q['options'] if o.get('ic')})
    out = {**(extra or {})}
    for n in noms:
        if n in out: continue
        if not D.get(n): raise ValueError(f'icône sans description ({c.lang}) : {n}')
        out[n] = D[n]
    return out


def donnees(c):
    o = c.o
    if len(o['questions']) != len(QUESTIONS):
        raise ValueError(f'types : {len(o["questions"])} questions dans le JSON ({c.lang}), {len(QUESTIONS)} ici')
    qs = []
    for n, (qid, pts) in enumerate(QUESTIONS):
        q = o['questions'][n]
        if len(q['options']) != len(pts): raise ValueError(f'types : question {qid} ({c.lang}) : {len(q["options"])} réponses, {len(pts)} ici')
        ops = [{'t': t, 'p': p} for t, p in zip(q['options'], pts)]
        for j, op in enumerate(ops):
            op['ic'] = ICONES_OPTIONS[qid][j]
        x = {'id': qid, 'q': q['q'], 'ic': ICONES[qid], 'options': ops}
        for cle in ('aide', 'savais', 'court'):
            if q.get(cle): x[cle] = q[cle]
        qs.append(x)
    cap = o['cap']
    ic = {k: [f'{IMG}{MEDAILLONS[k]}-48.webp', f'{IMG}{MEDAILLONS[k]}-96.webp', o['images'][k][0], o['images'][k][1]] for k in STYLES}
    return {'parcours': {'mode': 'profil', 'pourcent': 'accord', 'n_classement': 3, 'questions': qs, 'partage': o['partage'],
                         'icones': descriptions_icones(c, qs),
                         'medis': sq.config(c, REGLES, BASES, niv=('niveau', NIVEAUX), minutes=('temps', PLAGES), exclus=EXCLUS_SEANCES),
                         'exclus': [list(x) for x in EXCLUS_STYLES],
                         'profils': {k: {'nom': o['styles'][k]['nom']} for k in STYLES}},
            'ty': {'styles': STYLES, 'couleurs': COUL, 'repos': REPOS, 'geo': [C0, R0, R1], 'icones': ic, 'proche': PROCHE},
            't': {'voir_resultat': o['voir_resultat'], 'revoir': o['revoir'], 'ty_k1': cap[2], 'ty_n1': cap[3], 'ty_kq': cap[4],
                  **libelles_savais(o)}}


def libelles_savais(o):
    """« Le savais-tu ? » et « Ce que tu as appris » : le JSON de l'outil peut remplacer les libellés communs (COMMUN)."""
    return {k: o[k] for k in ('savais_t', 'appris_t', 'appris_p') if o.get(k)}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
