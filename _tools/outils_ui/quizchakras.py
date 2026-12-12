# -*- coding: utf-8 -*-
"""Quiz chakras de la semaine (09-12-2026, refait le 11-12) : 20 questions tirées chaque lundi dans une banque de 102 (moteur
parcours.js, mode « quiz »), les mêmes pour tout le monde du lundi au dimanche. Après chaque réponse, une carte : le verdict,
l'explication et un « Le savais-tu ? » (clé « savais » de chaque question).
Résultat : le score, entouré d'un mala de 20 perles aux couleurs des chakras (une perle allumée par bonne réponse) et du lotus
peint du rang (de la graine de lotus au lotus aux mille pétales) ; le bilan chakra par chakra (barres du moteur, data-axes) ;
trois conseils choisis par data-si (la notion à revoir, une pratique pour le chakra le moins connu, une méditation de l'app) ;
« Ta progression » (scores des semaines passées, gardés dans ce navigateur seulement) ; « Ce que tu as appris » (le corrigé) ;
la fiche des 7 chakras (un seul <template data-qc-fiche>, posé dans le résultat par le script) et des séances de l'app.
Images peintes dans assets/outils/quizchakras/ (webp 1x et 2x). Script : assets/outils/quizchakras.js.
Textes : _tools/outils/quizchakras_<langue>.json (clé « outil », questions par identifiant).
Tour 3 (12-12) : « Me le rappeler chaque lundi » sous le score (les 8 prochains lundis, datés : rappel.js) ; « Mes semaines » à
l'accueil, seulement pour qui a déjà joué (une perle par semaine, et « Ta progression » en dépliant) ; « Le savais-tu ? » dans le
résultat : les faits de la semaine en cartes à faire défiler, repliés au départ (modèles <template data-qc-rap> et data-qc-sv).

Tirage : une question par famille (20 familles : deux par chakra, six pour l'histoire et le yoga), à tour de rôle d'une
semaine à l'autre (semaine 0 = lundi 7 décembre 2026) : 6 semaines pour faire le tour des questions de chakras, 3 pour
celles d'histoire et de yoga. L'ordre des questions dans chaque famille a été cherché pour qu'aucune question, aucune
explication ni aucun « savais » ne donne la réponse d'une autre question de la même semaine, et pour mêler les notions et
les difficultés (travail/quiz-chakras/assembler.py). Si le script ne trouve pas la banque, le moteur tire 20 questions
lui-même."""
import random
import re

JS = ['commun', 'rappel', 'quizchakras', 'parcours']   # rappel.js : le rappel du lundi (12-12)
EPOQUE = [2026, 12, 7]
CHAKRAS = ['racine', 'sacre', 'plexus', 'coeur', 'gorge', 'oeil', 'couronne']
# notions des questions : l'ordre départage deux notions aussi mal réussies pour le conseil « à revoir »
NOTIONS = ['noms', 'lieux', 'couleurs', 'elements', 'mantras', 'symboles', 'figures', 'pratiques', 'qualites', 'yoga', 'histoire']
FAMILLES = ['racine-a', 'racine-b', 'sacre-a', 'sacre-b', 'plexus-a', 'plexus-b', 'coeur-a', 'coeur-b', 'gorge-a', 'gorge-b',
            'oeil-a', 'oeil-b', 'couronne-a', 'couronne-b', 'tradition-1', 'tradition-2', 'tradition-3', 'tradition-4',
            'tradition-5', 'tradition-6']
# (identifiant, famille, chakra : 0 racine … 6 couronne, None pour l'histoire et le yoga, notion) — dans l'ordre de rotation
BANQUE = [
    ('s4', 'racine-a', 0, 'noms'), ('l5', 'racine-a', 0, 'lieux'), ('y4', 'racine-a', 0, 'symboles'), ('e1', 'racine-a', 0, 'elements'), ('c4', 'racine-a', 0, 'couleurs'), ('qu0', 'racine-a', 0, 'qualites'),
    ('m1', 'racine-b', 0, 'mantras'), ('pe0', 'racine-b', 0, 'symboles'), ('n1', 'racine-b', 0, 'noms'), ('an0', 'racine-b', 0, 'figures'), ('se0', 'racine-b', 0, 'figures'), ('pr0', 'racine-b', 0, 'pratiques'),
    ('an1', 'sacre-a', 1, 'figures'), ('c1', 'sacre-a', 1, 'couleurs'), ('qu1', 'sacre-a', 1, 'qualites'), ('mt1', 'sacre-a', 1, 'mantras'), ('n5', 'sacre-a', 1, 'noms'), ('e2', 'sacre-a', 1, 'elements'),
    ('l3', 'sacre-b', 1, 'lieux'), ('sn1', 'sacre-b', 1, 'noms'), ('y5', 'sacre-b', 1, 'symboles'), ('o4', 'sacre-b', 1, 'lieux'), ('se1', 'sacre-b', 1, 'figures'), ('pt1', 'sacre-b', 1, 'symboles'),
    ('or2', 'plexus-a', 2, 'lieux'), ('y3', 'plexus-a', 2, 'symboles'), ('nm2', 'plexus-a', 2, 'noms'), ('se2', 'plexus-a', 2, 'figures'), ('pt2', 'plexus-a', 2, 'symboles'), ('s2', 'plexus-a', 2, 'noms'),
    ('e3', 'plexus-b', 2, 'elements'), ('qu2', 'plexus-b', 2, 'qualites'), ('m3', 'plexus-b', 2, 'mantras'), ('l1', 'plexus-b', 2, 'lieux'), ('c5', 'plexus-b', 2, 'couleurs'), ('an2', 'plexus-b', 2, 'figures'),
    ('y1', 'coeur-a', 3, 'symboles'), ('s3', 'coeur-a', 3, 'noms'), ('c2', 'coeur-a', 3, 'couleurs'), ('m2', 'coeur-a', 3, 'mantras'), ('qu3', 'coeur-a', 3, 'pratiques'), ('li3', 'coeur-a', 3, 'lieux'),
    ('se3', 'coeur-b', 3, 'figures'), ('e4', 'coeur-b', 3, 'elements'), ('an3', 'coeur-b', 3, 'figures'), ('n2', 'coeur-b', 3, 'noms'), ('o1', 'coeur-b', 3, 'lieux'), ('fo3', 'coeur-b', 3, 'symboles'),
    ('e5', 'gorge-a', 4, 'elements'), ('se4', 'gorge-a', 4, 'figures'), ('uj4', 'gorge-a', 4, 'pratiques'), ('fo4', 'gorge-a', 4, 'symboles'), ('qu4', 'gorge-a', 4, 'qualites'), ('m4', 'gorge-a', 4, 'mantras'),
    ('n3', 'gorge-b', 4, 'noms'), ('pr4', 'gorge-b', 4, 'pratiques'), ('o3', 'gorge-b', 4, 'lieux'), ('sn4', 'gorge-b', 4, 'noms'), ('pt4', 'gorge-b', 4, 'symboles'), ('co4', 'gorge-b', 4, 'couleurs'),
    ('y2', 'oeil-a', 5, 'symboles'), ('sh5', 'oeil-a', 5, 'figures'), ('n4', 'oeil-a', 5, 'noms'), ('qu5', 'oeil-a', 5, 'qualites'), ('or5', 'oeil-a', 5, 'lieux'), ('c3', 'oeil-a', 5, 'couleurs'),
    ('sn5', 'oeil-b', 5, 'noms'), ('m5', 'oeil-b', 5, 'mantras'), ('bi5', 'oeil-b', 5, 'figures'), ('re5', 'oeil-b', 5, 'pratiques'), ('el5', 'oeil-b', 5, 'elements'), ('l2', 'oeil-b', 5, 'lieux'),
    ('br6', 'couronne-a', 6, 'yoga'), ('sm6', 'couronne-a', 6, 'pratiques'), ('l4', 'couronne-a', 6, 'lieux'), ('qu6', 'couronne-a', 6, 'qualites'), ('un6', 'couronne-a', 6, 'yoga'), ('s1', 'couronne-a', 6, 'noms'),
    ('co6', 'couronne-b', 6, 'couleurs'), ('or6', 'couronne-b', 6, 'lieux'), ('el6', 'couronne-b', 6, 'elements'), ('lr6', 'couronne-b', 6, 'symboles'), ('nm6', 'couronne-b', 6, 'noms'), ('si6', 'couronne-b', 6, 'mantras'),
    ('o2', 'tradition-1', None, 'histoire'), ('su1', 'tradition-1', None, 'histoire'), ('dc1', 'tradition-1', None, 'histoire'),
    ('k4', 'tradition-2', None, 'histoire'), ('nd1', 'tradition-2', None, 'yoga'), ('kt1', 'tradition-2', None, 'yoga'),
    ('k1', 'tradition-3', None, 'yoga'), ('yo1', 'tradition-3', None, 'histoire'), ('k3', 'tradition-3', None, 'yoga'),
    ('le1', 'tradition-4', None, 'symboles'), ('h3', 'tradition-4', None, 'histoire'), ('h2', 'tradition-4', None, 'histoire'),
    ('k2', 'tradition-5', None, 'yoga'), ('h1', 'tradition-5', None, 'histoire'), ('h4', 'tradition-5', None, 'histoire'),
    ('s5', 'tradition-6', None, 'histoire'), ('id1', 'tradition-6', None, 'yoga'), ('h5', 'tradition-6', None, 'histoire'),
]
# Icônes peintes des questions (11-12 soir, assets/outils/icones/, présentation commune décrite dans parcours.js) :
# jamais une qui souffle la réponse (aucune couleur, aucun symbole de chakra), toutes différentes dans chacune des six
# séries de la semaine (famille de 6 questions → semaine mod 6, de 3 → semaine mod 3).
ICONES = {
    's4': 'q-pinceau-encre', 'l5': 'q-personne-debout', 'y4': 'q-pierre-spirale', 'e1': 'q-yin-yang', 'c4': 'q-cristal', 'qu0': 'q-medaillon-bouddha',
    'm1': 'q-cloche-bronze', 'pe0': 'q-mandala-tibetain', 'n1': 'q-parchemin', 'an0': 'q-livre-ouvert-paysage', 'se0': 'q-buste-serein', 'pr0': 'q-etirement',
    'an1': 'q-livre-ouvert-paysage', 'c1': 'q-cristal', 'qu1': 'q-feuille-bodhi-doree', 'mt1': 'q-moulin-a-prieres', 'n5': 'q-etui-parchemin', 'e2': 'q-noeud-sans-fin',
    'l3': 'q-meditant', 'sn1': 'q-carnet-cuir', 'y5': 'q-livre-et-plume', 'o4': 'q-escalier-lanternes', 'se1': 'q-meditant-halo', 'pt1': 'q-mandala-tibetain',
    'or2': 'q-escalier-lanternes', 'y3': 'q-pierre-spirale', 'nm2': 'q-plume-encrier', 'se2': 'q-buste-serein', 'pt2': 'q-mandala-tibetain', 's2': 'q-pinceau-encre',
    'e3': 'q-yin-yang', 'qu2': 'q-medaillon-bouddha', 'm3': 'q-cloche-bronze', 'l1': 'q-personne-debout', 'c5': 'q-drapeaux-de-priere', 'an2': 'q-livre-ouvert-paysage',
    'y1': 'q-mandala-tibetain', 's3': 'q-coffre-parchemins', 'c2': 'q-drapeaux-de-priere', 'm2': 'q-conque', 'qu3': 'q-mains-sur-coeur', 'li3': 'q-meditant',
    'se3': 'q-buste-serein', 'e4': 'q-noeud-sans-fin', 'an3': 'q-livre-ouvert-paysage', 'n2': 'q-etui-parchemin', 'o1': 'q-chemin-de-pierre', 'fo3': 'q-pierre-spirale',
    'e5': 'q-noeud-sans-fin', 'se4': 'q-buste-serein', 'uj4': 'q-souffle-profil', 'fo4': 'q-livre-et-plume', 'qu4': 'q-feuille-bodhi-doree', 'm4': 'q-cloche-bronze',
    'n3': 'q-parchemin', 'pr4': 'q-etirement', 'o3': 'q-escalier-lanternes', 'sn4': 'q-pinceau-encre', 'pt4': 'q-sceau-lotus-jade', 'co4': 'q-drapeaux-de-priere',
    'y2': 'q-sceau-lotus-jade', 'sh5': 'q-oeil-amulette', 'n4': 'q-etui-parchemin', 'qu5': 'q-medaillon-bouddha', 'or5': 'q-escalier-lanternes', 'c3': 'q-cristal',
    'sn5': 'q-etui-parchemin', 'm5': 'q-moulin-a-prieres', 'bi5': 'q-oeil-amulette', 're5': 'q-meditant-halo', 'el5': 'q-yin-yang', 'l2': 'q-personne-debout',
    'br6': 'q-meditant-halo', 'sm6': 'q-lotus-dore', 'l4': 'q-meditant', 'qu6': 'q-feuille-bodhi-doree', 'un6': 'q-mains-lumiere', 's1': 'q-etui-parchemin',
    'co6': 'q-drapeaux-de-priere', 'or6': 'q-chemin-de-pierre', 'el6': 'q-noeud-sans-fin', 'lr6': 'q-carnet-cuir', 'nm6': 'q-parchemin', 'si6': 'q-bol-chantant',
    'o2': 'q-coffre-parchemins', 'su1': 'q-pile-de-livres', 'dc1': 'q-carnet-cuir', 'k4': 'q-boussole', 'nd1': 'q-ruisseau', 'kt1': 'q-tourbillon-eau',
    'k1': 'q-mains-lumiere', 'yo1': 'q-pinceau-encre', 'k3': 'q-plume-blanche', 'le1': 'q-plume-encrier', 'h3': 'q-livre-et-plume', 'h2': 'q-coffre-parchemins',
    'k2': 'q-ruisseau', 'h1': 'q-plume-encrier', 'h4': 'q-trois-cartes', 's5': 'q-pile-de-livres', 'id1': 'q-carpes-koi', 'h5': 'q-village-montagne',
}
# Icône de chaque réponse (12-12, demande d'Edouard : une petite icône à côté de chaque réponse, en lien avec elle) :
# [la bonne, puis les fausses dans l'ordre du JSON], posée sur l'option avant le mélange, elle la suit donc partout.
# Jamais un indice : une icône parlante seulement quand la réponse dit son sens en clair (un lieu du corps, un élément,
# une couleur, un sens, une forme…), le même mot gardant la même icône partout ; sinon toute la question prend une
# famille neutre (images anciennes, symboles porte-bonheur, outils de pratique, savoirs). Rangs : lunes r-lune-1…7.
# Table et planches : ~/Documents/outils-meditadream-0812/travail/quiz-icones-reponses/.
ICONES_REPONSES = {
    's4': ['r-arbre', 'r-soleil-dore', 'r-cascade-roche', 'r-medaillon-montagne'],
    'l5': ['r-posture-enfant', 'r-main-sur-ventre', 'r-mains-sur-coeur', 'r-souffle-profil'],
    'y4': ['r-jardin-sable-carre', 'r-enso', 'r-petite-bougie', 'r-etoile-cristal'],
    'e1': ['r-mousse-pousse', 'r-feu-de-pierre', 'r-plume-blanche', 'r-cascade'],
    'c4': ['r-torii-rouge', 'r-lotus-cristal-bleu', 'r-geode-amethyste', 'r-feuilles-ginkgo'],
    'qu0': ['r-galets', 'r-pinceau-repose', 'r-cristal', 'r-conque'],
    'm1': ['r-cymbales-tingsha', 'r-diapason', 'r-handpan', 'r-cloche-vajra'],
    'pe0': ['r-lotus-dore', 'r-fleur-magnolia', 'r-nenuphar-blanc', 'r-orchidee-pot'],
    'n1': ['r-liasse-manuscrite', 'r-rouleau-bouddha', 'r-livre-arbre', 'r-livre-ancien'],
    'an0': ['r-carte-pleine-lune', 'r-thangka-bouddha', 'r-carte-riviere', 'r-carte-montagne'],
    'se0': ['r-cone-encens', 'r-coupe-de-fruits', 'r-oeil-amulette', 'r-carillon'],
    'pr0': ['r-poisson-de-bois', 'r-baton-encens', 'r-cloche-verte', 'r-brule-encens-lotus'],
    'an1': ['r-carte-riviere', 'r-thangka-bouddha', 'r-carte-pleine-lune', 'r-carte-montagne'],
    'c1': ['r-robe-orange', 'r-lotus-cristal-bleu', 'r-geode-amethyste', 'r-bambou'],
    'qu1': ['r-pinceau-repose', 'r-lion-gardien-blanc', 'r-cristal', 'r-galets'],
    'mt1': ['r-cloche-vajra', 'r-cymbales-tingsha', 'r-gong', 'r-diapason'],
    'n5': ['r-mains-jointes', 'r-arbre', 'r-soleil-dore', 'r-souffle-profil'],
    'e2': ['r-cascade', 'r-mousse-pousse', 'r-feu-de-pierre', 'r-planete-anneaux'],
    'l3': ['r-main-sur-ventre', 'r-souffle-profil', 'r-buste-serein', 'r-mains-sur-coeur'],
    'sn1': ['r-pavillon', 'r-fontaine-bambou', 'r-lune-sur-nuage', 'r-torii-rouge'],
    'y5': ['r-croissant-argente', 'r-soleil-dore', 'r-jardin-sable-carre', 'r-flamme-sur-lotus'],
    'o4': ['r-mains-jointes', 'r-coeur-quartz', 'r-souffle-profil', 'r-oeil-amulette'],
    'se1': ['r-coupe-de-fruits', 'r-cone-encens', 'r-main-effleure-lotus', 'r-oeil-amulette'],
    'pt1': ['r-fleur-magnolia', 'r-lotus-dore', 'r-lotus-rose-feuille', 'r-orchidee-pot'],
    'or2': ['r-lune-3', 'r-lune-2', 'r-lune-4', 'r-lune-5'],
    'y3': ['r-feuille-bodhi-doree', 'r-jardin-sable-carre', 'r-croissant-argente', 'r-etoile-sur-lotus'],
    'nm2': ['r-rouleau-bouddha', 'r-liasse-manuscrite', 'r-livre-pavillon', 'r-livre-ancien'],
    'se2': ['r-oeil-amulette', 'r-coupe-de-fruits', 'r-carillon', 'r-cone-encens'],
    'pt2': ['r-lotus-rose-feuille', 'r-fleur-magnolia', 'r-orchidee-pot', 'r-bol-de-fleurs'],
    's2': ['r-trois-joyaux', 'r-flamme-sur-lotus', 'r-porte-ouverte', 'r-soleil-dore'],
    'e3': ['r-feu-de-pierre', 'r-cascade', 'r-plume-blanche', 'r-mousse-pousse'],
    'qu2': ['r-lion-gardien-blanc', 'r-grues-en-coeur', 'r-cristal', 'r-pinceau-repose'],
    'm3': ['r-gong', 'r-cloche-vajra', 'r-diapason', 'r-cymbales-tingsha'],
    'l1': ['r-main-sur-ventre', 'r-mains-sur-coeur', 'r-souffle-profil', 'r-posture-enfant'],
    'c5': ['r-feuilles-ginkgo', 'r-coussin-bleu-nuit', 'r-bambou', 'r-torii-rouge'],
    'an2': ['r-carte-pleine-lune', 'r-carte-riviere', 'r-thangka-bouddha', 'r-carte-montagne'],
    'y1': ['r-orchidee-pot', 'r-lotus-dore', 'r-fleur-magnolia', 'r-bol-de-fleurs'],
    's3': ['r-bol-cristal-blanc', 'r-soleil-dore', 'r-roue-dharma-doree', 'r-souffle-profil'],
    'c2': ['r-bambou', 'r-torii-rouge', 'r-coussin-bleu-nuit', 'r-robe-orange'],
    'm2': ['r-handpan', 'r-gong', 'r-cymbales-tingsha', 'r-bol-chantant'],
    'qu3': ['r-poisson-de-bois', 'r-brule-encens-lotus', 'r-deux-maillets', 'r-baton-encens'],
    'li3': ['r-mains-sur-coeur', 'r-coeur-quartz', 'r-souffle-profil', 'r-main-sur-ventre'],
    'se3': ['r-main-effleure-lotus', 'r-oeil-amulette', 'r-coupe-de-fruits', 'r-cone-encens'],
    'e4': ['r-plume-blanche', 'r-feu-de-pierre', 'r-mousse-pousse', 'r-cascade'],
    'an3': ['r-carte-montagne', 'r-carte-pleine-lune', 'r-thangka-bouddha', 'r-carte-riviere'],
    'n2': ['r-livre-arbre', 'r-livre-pavillon', 'r-rouleau-grue', 'r-livre-turquoise'],
    'o1': ['r-lune-4', 'r-lune-2', 'r-lune-5', 'r-lune-7'],
    'fo3': ['r-etoile-sur-lotus', 'r-jardin-sable-carre', 'r-croissant-argente', 'r-enso'],
    'e5': ['r-planete-anneaux', 'r-feu-de-pierre', 'r-mousse-pousse', 'r-cascade'],
    'se4': ['r-carillon', 'r-main-effleure-lotus', 'r-oeil-amulette', 'r-coupe-de-fruits'],
    'uj4': ['r-deux-maillets', 'r-baton-encens', 'r-brule-encens-lotus', 'r-poisson-de-bois'],
    'fo4': ['r-lune-7', 'r-jardin-sable-carre', 'r-feuille-bodhi-doree', 'r-etoile-sur-lotus'],
    'qu4': ['r-conque', 'r-galets', 'r-lion-gardien-blanc', 'r-cristal'],
    'm4': ['r-diapason', 'r-handpan', 'r-gong', 'r-cymbales-tingsha'],
    'n3': ['r-souffle-profil', 'r-coeur-quartz', 'r-mains-jointes', 'r-stupa-dore'],
    'pr4': ['r-baton-encens', 'r-poisson-de-bois', 'r-cloche-verte', 'r-deux-maillets'],
    'o3': ['r-souffle-profil', 'r-soleil-dore', 'r-stupa-dore', 'r-mains-jointes'],
    'sn4': ['r-cristal', 'r-conque', 'r-porte-nuit-de-lune', 'r-plume-blanche'],
    'pt4': ['r-bol-de-fleurs', 'r-nenuphar-blanc', 'r-lotus-rose-feuille', 'r-orchidee-pot'],
    'co4': ['r-lotus-cristal-bleu', 'r-robe-orange', 'r-feuilles-ginkgo', 'r-torii-rouge'],
    'y2': ['r-fleur-de-nacre', 'r-nenuphar-blanc', 'r-lotus-rose-feuille', 'r-bol-de-fleurs'],
    'sh5': ['r-banniere-victoire', 'r-vase-du-tresor', 'r-parasol-turquoise', 'r-deux-poissons-or'],
    'n4': ['r-livre-turquoise', 'r-liasse-manuscrite', 'r-rouleau-bouddha', 'r-livre-arbre'],
    'qu5': ['r-cristal', 'r-galets', 'r-pinceau-repose', 'r-grues-en-coeur'],
    'or5': ['r-oeil-amulette', 'r-souffle-profil', 'r-coeur-quartz', 'r-soleil-dore'],
    'c3': ['r-coussin-bleu-nuit', 'r-feuilles-ginkgo', 'r-torii-rouge', 'r-bambou'],
    'sn5': ['r-baton-pelerin', 'r-mains-lumiere', 'r-oeil-amulette', 'r-colombe'],
    'm5': ['r-bol-chantant', 'r-cloche-vajra', 'r-cymbales-tingsha', 'r-gong'],
    'bi5': ['r-deux-poissons-or', 'r-banniere-victoire', 'r-parasol-turquoise', 'r-vase-du-tresor'],
    're5': ['r-deux-maillets', 'r-brule-encens-lotus', 'r-poisson-de-bois', 'r-baton-encens'],
    'el5': ['r-buste-serein', 'r-mousse-pousse', 'r-feu-de-pierre', 'r-cascade'],
    'l2': ['r-buste-serein', 'r-meditant-halo', 'r-mains-sur-coeur', 'r-face-a-la-montagne'],
    'br6': ['r-baton-encens', 'r-poisson-de-bois', 'r-brule-encens-lotus', 'r-deux-maillets'],
    'sm6': ['r-deux-maillets', 'r-poisson-de-bois', 'r-brule-encens-lotus', 'r-baton-encens'],
    'l4': ['r-meditant-halo', 'r-buste-serein', 'r-souffle-profil', 'r-main-sur-ventre'],
    'qu6': ['r-anneaux-lies', 'r-galets', 'r-pinceau-repose', 'r-lion-gardien-blanc'],
    'un6': ['r-deux-maillets', 'r-poisson-de-bois', 'r-cloche-verte', 'r-baton-encens'],
    's1': ['r-lotus-cristal-lumineux', 'r-feu-de-pierre', 'r-porte-nuit-de-lune', 'r-nenuphar-blanc'],
    'co6': ['r-amethyste-croissant', 'r-torii-rouge', 'r-robe-orange', 'r-bambou'],
    'or6': ['r-lune-7', 'r-lune-6', 'r-lune-5', 'r-lune-1'],
    'el6': ['r-enso', 'r-plume-blanche', 'r-cascade', 'r-mousse-pousse'],
    'lr6': ['r-parasol', 'r-sceau-lotus-jade', 'r-feu-de-pierre', 'r-branche-cerisier'],
    'nm6': ['r-livre-ancien', 'r-rouleau-grue', 'r-livre-pavillon', 'r-rouleau-bouddha'],
    'si6': ['r-bol-cristal-blanc', 'r-cymbales-tingsha', 'r-handpan', 'r-gong'],
    'o2': ['r-roue-dharma-doree', 'r-tambour-languettes', 'r-moulin-bronze', 'r-grand-moulin-prieres'],
    'su1': ['r-moulin-bronze', 'r-grand-moulin-prieres', 'r-roue-dharma-doree', 'r-roue-du-dharma'],
    'dc1': ['r-vase-du-tresor', 'r-deux-poissons-or', 'r-banniere-victoire', 'r-parasol-turquoise'],
    'k4': ['r-vase-cloisonne', 'r-galet-de-jade', 'r-coffret-a-the', 'r-noeud-de-jade'],
    'nd1': ['r-deux-maillets', 'r-brule-encens-lotus', 'r-poisson-de-bois', 'r-baton-encens'],
    'kt1': ['r-encens-spirale', 'r-coquillage-nacre', 'r-spirale-de-pierre', 'r-conque-blanche'],
    'k1': ['r-deux-maillets', 'r-brule-encens-lotus', 'r-baton-encens', 'r-poisson-de-bois'],
    'yo1': ['r-anneaux-lies', 'r-souffle-profil', 'r-etirement', 'r-enso'],
    'k3': ['r-brule-encens-lotus', 'r-baton-encens', 'r-vase-du-tresor', 'r-cloche-verte'],
    'le1': ['r-deux-maillets', 'r-baton-encens', 'r-brule-encens-lotus', 'r-poisson-de-bois'],
    'h3': ['r-bouddha-naga', 'r-mandala-tibetain', 'r-cle-lotus', 'r-statue-bouddha'],
    'h2': ['r-elephant-blanc', 'r-mortier-herbes', 'r-pierre-spirale', 'r-lutrin-livre'],
    'k2': ['r-deux-maillets', 'r-baton-encens', 'r-brule-encens-lotus', 'r-poisson-de-bois'],
    'h1': ['r-liasse-manuscrite', 'r-drapeaux-de-priere', 'r-pinceau-encre', 'r-parchemin'],
    'h4': ['r-livre-et-plume', 'r-liasse-manuscrite', 'r-moine-robe-grise', 'r-oeil-amulette'],
    's5': ['r-roue-dharma-doree', 'r-lanterne-allumee', 'r-souffle-profil', 'r-lotus-rose'],
    'id1': ['r-croissant-argente', 'r-soleil-dore', 'r-planete-anneaux', 'r-etoile-cristal'],
    'h5': ['r-tambour-languettes', 'r-moulin-bronze', 'r-grand-moulin-prieres', 'r-enso'],
}
# couleurs des chakras de la page pilier, de la racine à la couronne
COULEURS = ['#E0524F', '#F08A3C', '#F2C94C', '#5DBB7A', '#4FA3E0', '#5B5FD6', '#A66BE0']
OR = '#E2C285'
# rangs sur 20 (un passage plus court, gardé d'avant le 11-12, est ramené sur 20 par le script)
RANGS = [('r1', 7), ('r2', 13), ('r3', 17), ('r4', 20)]
SEANCES = ['chakra01', 'chakra02', 'cons02', 'corpsc01', '3emeoe04']
# « À écouter » : une méditation de l'app pour le chakra le moins connu, sinon l'alignement des sept chakras
ECOUTER = {'racine': 'chi03', 'sacre': 'corps05', 'plexus': 'croiss09', 'coeur': 'croiss04', 'gorge': 'visual04', 'oeil': '3emeoe01',
           'couronne': 'learnFirstSilence', 'sinon': 'chakra02'}
B = '/assets/outils/quizchakras/'
IMG = {   # clé : (fichier sans « .webp », côté de la version 1x ; la version 2x s'appelle <fichier>-2x.webp)
    'meditant': ('meditant-sept-chakras', 220),
    'r1': ('lotus-rang-graine', 150), 'r2': ('lotus-rang-bouton', 150), 'r3': ('lotus-rang-fleur', 150), 'r4': ('lotus-rang-mille-petales', 150),
    'racine': ('embleme-chakra-racine-muladhara', 96), 'sacre': ('embleme-chakra-sacre-svadhisthana', 96),
    'plexus': ('embleme-chakra-plexus-solaire-manipura', 96), 'coeur': ('embleme-chakra-coeur-anahata', 96),
    'gorge': ('embleme-chakra-gorge-vishuddha', 96), 'oeil': ('embleme-chakra-troisieme-oeil-ajna', 96),
    'couronne': ('embleme-chakra-couronne-sahasrara', 96),
    'revoir': ('icone-conseil-revoir', 32), 'pratiquer': ('icone-conseil-pratiquer', 32), 'ecouter': ('icone-conseil-ecouter', 32),
}
# les sept chakras sur le méditant peint (en % de l'image), de la racine à la couronne
POINTS = [(49.2, 77.5), (49.2, 72.5), (49.3, 63.5), (49.6, 57.0), (49.7, 46.5), (49.9, 36.0), (49.8, 30.5)]
ETOILE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" '
          'd="M12 1.8l2.1 7.1 7.1 2.1-7.1 2.1L12 20.2l-2.1-7.1L2.8 11l7.1-2.1z"/></svg>')
FLECHE = {-1: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M15 5l-7 7 7 7"/></svg>',
          1: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg>'}
# cloche dorée du rappel du lundi (la même que celle du test de stress)
CLOCHE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="qc-cloche-or" cx="34%" cy="30%" r="78%">'
          '<stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#e3b96a"/><stop offset="1" stop-color="#7d551c"/></radialGradient></defs>'
          '<circle cx="12" cy="2.9" r="1.2" fill="#e3b96a"/><path d="M12 3.6c-3.3 0-5.6 2.5-5.6 5.9v3.4c0 1.2-.5 2.3-1.4 3.1l-.6.5'
          'c-.4.4-.1 1.1.4 1.1h14.4c.5 0 .8-.7.4-1.1l-.6-.5c-.9-.8-1.4-1.9-1.4-3.1V9.5c0-3.4-2.3-5.9-5.6-5.9z" fill="url(#qc-cloche-or)"/>'
          '<path d="M9.5 18.5a2.5 2.5 0 0 0 5 0z" fill="#a7783a"/>'
          '<ellipse cx="9.5" cy="8.6" rx="1.3" ry="2.7" fill="#fff" opacity=".38" transform="rotate(18 9.5 8.6)"/></svg>')


def rgb(col):
    return ','.join(str(int(col[i:i + 2], 16)) for i in (1, 3, 5))


def img(c, k, taille, cls='', principale=False):
    """Image peinte : 1x et 2x, dimensions, texte alternatif et titre dans la langue de la page. Les images de l'interface
    (lotus, emblèmes, icônes) restent hors du sitemap ; le méditant de l'accueil est l'image principale de la page."""
    f, _ = IMG[k]
    a = c.o['images'][k]
    cl = f' class="{cls}"' if cls else ''
    fin = 'fetchpriority="high" decoding="async"' if principale else 'loading="lazy" decoding="async" data-nosm'
    return (f'<img{cl} src="{B}{f}.webp" srcset="{B}{f}.webp 1x, {B}{f}-2x.webp 2x" width="{taille}" height="{taille}" '
            f'alt="{c.E(a["alt"])}" title="{c.E(a["titre"])}" {fin}>')


# ───────────────────────────── l'outil ─────────────────────────────
CSS = """
.qc-art{margin:-4px auto 8px;max-width:300px}
.qc-sem{display:flex;flex-direction:column;align-items:center;gap:4px;margin:0 0 2px;font:600 12px/1.3 'Avenir Next',sans-serif;letter-spacing:.15em;text-transform:uppercase;color:var(--gold)}
.qc-sem span{font-weight:500;letter-spacing:.06em;text-transform:none;font-size:13.5px;color:var(--muted)}
/* accueil : le méditant peint, ses sept chakras qui s'allument de la racine à la couronne et un fil de lumière qui monte */
.qc-fig{position:relative;width:min(100%,240px);aspect-ratio:1;margin:2px auto 0}
.qc-fig::before{content:"";position:absolute;inset:6%;border-radius:50%;background:radial-gradient(circle,rgba(243,217,164,.2),rgba(166,107,224,.08) 56%,rgba(10,10,20,0) 72%);animation:qc-souffle 9s ease-in-out infinite}
.qc-fig>img{position:relative;display:block;width:100%;height:100%;filter:drop-shadow(0 12px 22px rgba(0,0,0,.45))}
.qc-fil{position:absolute;left:49.5%;top:30.5%;width:2px;height:47%;margin-left:-1px;border-radius:2px;overflow:hidden;opacity:.85;
 background:linear-gradient(0deg,rgba(224,82,79,.55),rgba(240,138,60,.55) 17%,rgba(242,201,76,.55) 33%,rgba(93,187,122,.55) 50%,rgba(79,163,224,.55) 67%,rgba(91,95,214,.55) 83%,rgba(166,107,224,.55))}
.qc-fil::after{content:"";position:absolute;left:0;right:0;top:0;height:28%;background:linear-gradient(0deg,rgba(255,248,236,0),#fff8ec 50%,rgba(255,248,236,0));animation:qc-monte 4.8s cubic-bezier(.45,0,.55,1) infinite}
.qc-pt{position:absolute;left:var(--x);top:var(--y);width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;
 background:radial-gradient(circle at 36% 34%,#fffdf7 0 16%,var(--c) 46%,rgba(var(--cr),.85) 100%);
 box-shadow:0 0 0 1.5px rgba(var(--cr),.35),0 0 10px 3px rgba(var(--cr),.75),0 0 22px 6px rgba(var(--cr),.3);
 animation:qc-pouls 7s ease-in-out infinite;animation-delay:calc(var(--i) * .55s)}
@keyframes qc-souffle{0%,100%{transform:scale(.93);opacity:.8}50%{transform:scale(1.04);opacity:1}}
@keyframes qc-pouls{0%,100%{opacity:.7;transform:scale(.82)}9%{opacity:1;transform:scale(1.5)}24%{opacity:.92;transform:scale(1)}}
@keyframes qc-monte{from{transform:translateY(360%)}to{transform:translateY(-110%)}}
.qc .ot-pc-intro .ot-h{font-size:clamp(27px,3.6vw,38px)}
.qc-r{max-width:860px}
.qc-tete{display:grid;grid-template-columns:minmax(0,236px) minmax(0,1fr);gap:12px 34px;align-items:center}
/* le score : un mala de perles aux couleurs des chakras autour du lotus peint du rang */
.qc-med{position:relative;aspect-ratio:1}
.qc-med::before{content:"";position:absolute;inset:11%;border-radius:50%;background:radial-gradient(circle,rgba(243,217,164,.24),rgba(166,107,224,.09) 58%,rgba(10,10,20,0) 72%)}
.qc-anneau{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.qc-anneau .fil{fill:none;stroke:rgba(226,194,133,.42);stroke-width:.6}
.qc-pl{transform-box:fill-box;transform-origin:center}
.qc-eclot .qc-pl{animation:qc-perle .6s cubic-bezier(.2,.8,.3,1.3) backwards;animation-delay:calc(.2s + var(--k) * 65ms)}
@keyframes qc-perle{from{opacity:0;transform:scale(.15)}}
.qc-lotus{position:absolute;left:18%;top:18%;width:64%;height:64%;object-fit:contain;filter:blur(0) brightness(1) drop-shadow(0 0 14px rgba(243,217,164,.3))}
.qc-eclot .qc-lotus{animation:qc-eclot 1.7s cubic-bezier(.2,.7,.3,1) .1s backwards}
@keyframes qc-eclot{from{opacity:0;transform:scale(.82) translateY(8px);filter:blur(5px) brightness(1.8) drop-shadow(0 0 14px rgba(243,217,164,0))}}
.qc-nb{margin:0 0 6px;font:600 clamp(56px,7.4vw,78px)/.95 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums tabular-nums;background:linear-gradient(180deg,#fff9ec 30%,#E2C285);-webkit-background-clip:text;background-clip:text;color:transparent}
.qc-nb small{font-size:.42em;margin-left:4px;color:transparent}
.qc-r .ot-r-h{margin-bottom:10px}
.qc-lundi{margin:0;font-size:14.5px;line-height:1.5;color:var(--muted)}
.qc-lundi::before{content:"✦";color:var(--gold);margin-right:8px}
.qc-r .ot-pc-fin{justify-content:flex-start;margin:22px 0 4px}
/* le bilan chakra par chakra (barres du moteur) et les trois conseils, côte à côte sur grand écran */
.qc-bc{display:grid;gap:6px 36px;margin:26px 0 4px}
.qc-bc .ot-r-t{display:flex;align-items:center;gap:9px;margin:0 0 8px}
.qc-bc .ot-r-t svg{flex:none;width:16px;height:16px}
.qc-bilan-p{margin:0 0 12px;font-size:14px;line-height:1.5;color:var(--muted)}
.qc-ax .ot-cl{margin:0 0 10px;gap:9px}
.qc-ax .ot-cl li{grid-template-columns:minmax(0,1.55fr) minmax(0,1.2fr) 34px;gap:10px}
.qc-ax .ot-cl li>span{display:flex;align-items:center;gap:9px;min-width:0;line-height:1.25}
.qc-ax .ot-cl li>span::before{content:"";flex:none;width:28px;height:28px;background:var(--qce) center/contain no-repeat;filter:drop-shadow(0 0 5px rgba(var(--qcr),.6))}
.qc-ax .ot-cl i{height:9px;background:rgba(255,255,255,.07);box-shadow:inset 0 1px 2px rgba(0,0,0,.55)}
.qc-ax .ot-cl b{background:linear-gradient(90deg,rgba(var(--qcr),.5),var(--qc) 62%,rgba(255,251,240,.9));box-shadow:0 0 10px rgba(var(--qcr),.6)}
.qc-ax .ot-cl em{color:#fff7e8;font-weight:600}
.qc-ax .ot-cl li.vide>span::before{filter:grayscale(.8) brightness(.55)}
.qc-ax .ot-cl li.vide em{color:var(--muted);font-weight:500}
.qc-co{display:grid;grid-template-columns:32px minmax(0,1fr);gap:4px 12px;align-items:start;padding:12px 0;border-top:1px solid var(--line)}
.qc-cons>.qc-co:nth-child(2){border-top:0;padding-top:2px}
.qc-co>img{width:32px;height:32px;margin-top:1px;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5)) drop-shadow(0 0 8px rgba(243,217,164,.2))}
.qc-co-k{margin:0 0 3px;font:600 10.5px/1.3 'Avenir Next',sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.qc-co-t p{margin:0;font-size:15px;line-height:1.55;color:var(--ink)}
.qc-co-t strong{color:#fff7e8;font-weight:600}
.qc-co-t a{color:var(--gold)}
.qc-co .ot-med{grid-template-columns:minmax(0,1fr);margin:5px 0 0}
@media(min-width:760px){.qc-bc{grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);align-items:start}}
/* « Ce que tu as appris » : le corrigé, un liseré à la couleur du chakra de chaque question */
.qc-recap li{border-left:3px solid var(--qc,var(--line))}
/* Ta progression : des colonnes de verre qui prennent les couleurs des chakras en montant */
.qc-prog{margin:26px 0 4px;padding:18px 20px 16px;border-radius:22px;border:1px solid var(--line);background:rgba(255,255,255,.02)}
.qc-prog[hidden]{display:none}
.qc-prog>.ot-r-t{margin:0 0 14px}
.qc-prog-g{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:18px 28px;align-items:end}
.qc-barres{list-style:none;margin:0;padding:0;display:flex;align-items:flex-end;gap:8px;height:150px}
.qc-barres li{flex:1 1 0;max-width:48px;height:100%;margin:0;padding:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:6px}
.qc-barres li::before{display:none}
.qc-barres b{font:600 13px/1 'Avenir Next',sans-serif;font-variant-numeric:tabular-nums;color:var(--ink)}
.qc-barres i{position:relative;display:block;width:100%;height:var(--h);min-height:4px;border-radius:10px 10px 4px 4px;overflow:hidden;opacity:.6;
 background:linear-gradient(0deg,#E0524F,#F08A3C 17%,#F2C94C 33%,#5DBB7A 50%,#4FA3E0 67%,#5B5FD6 83%,#A66BE0) bottom/100% var(--g,100%) no-repeat;
 box-shadow:inset 0 1px 0 rgba(255,255,255,.4);transform-origin:50% 100%;transition:transform .9s cubic-bezier(.2,.7,.3,1) var(--d,0s)}
.qc-barres i::after{content:"";position:absolute;top:0;bottom:0;left:14%;width:30%;background:linear-gradient(90deg,rgba(255,255,255,.32),rgba(255,255,255,0))}
.qc-barres li.on i{opacity:1;box-shadow:0 0 18px -2px rgba(243,217,164,.6),inset 0 1px 0 rgba(255,255,255,.55)}
.qc-barres li.on b{color:#fff7e8}
.qc-barres span{font:500 11px/1 'Avenir Next',sans-serif;letter-spacing:.04em;color:var(--muted)}
.qc-barres.pousse i{transform:scaleY(0)}
.qc-stats{margin:0;display:grid;gap:10px}
.qc-stats div{display:flex;align-items:baseline;justify-content:space-between;gap:12px;padding:0 0 10px;border-bottom:1px solid var(--line)}
.qc-stats div:last-child{display:block;padding:0;border:0}
.qc-stats dt{font-size:14px;line-height:1.35;color:var(--muted)}
.qc-stats dd{margin:0;font:600 24px/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums tabular-nums;color:#fff7e8;white-space:nowrap}
.qc-stats div:last-child dd{margin-top:6px}
.qc-stats dd small{margin-left:6px;font:500 13px/1 'Avenir Next',sans-serif;color:var(--muted)}
.qc-jauge{display:block;height:7px;margin-top:9px;border-radius:9px;background:rgba(255,255,255,.08);box-shadow:inset 0 1px 2px rgba(0,0,0,.5);overflow:hidden}
.qc-jauge i{display:block;width:var(--p);height:100%;border-radius:inherit;background:linear-gradient(90deg,#E0524F,#F08A3C,#F2C94C,#5DBB7A,#4FA3E0,#5B5FD6,#A66BE0);box-shadow:0 0 8px rgba(243,217,164,.45)}
.qc-prog-m{margin:14px 0 0;font-size:14.5px;line-height:1.5;color:var(--ink)}
.qc-prog-m::before{content:"✦";color:var(--gold);margin-right:8px}
.qc-prog-l{margin:10px 0 0;font-size:13px;line-height:1.45;color:var(--muted)}
/* la fiche des 7 chakras : défile sur téléphone, grille sur grand écran */
.qc-fiche{margin:26px 0 4px}
.qc-fiche-h{display:flex;align-items:flex-end;justify-content:space-between;gap:14px}
.qc-fiche-h .ot-r-t{margin:0 0 6px}
.qc-fiche-p{margin:0 0 12px;font-size:14.5px;line-height:1.55;color:var(--muted)}
.qc-fiche-nav{flex:none;display:flex;gap:8px;margin:0 0 12px}
.qc-fiche-nav button{width:42px;height:42px;padding:0;border-radius:50%;border:1px solid rgba(212,175,106,.5);background:rgba(212,175,106,.06);color:var(--gold);
 display:flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}
.qc-fiche-nav button:hover{background:rgba(212,175,106,.14)}
.qc-fiche-nav button:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.qc-fiche-nav button[aria-disabled=true]{opacity:.35;cursor:default}
.qc-fiche-nav svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.qc-fiche-l{overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scroll-padding:0 4px;overscroll-behavior-x:contain;-webkit-overflow-scrolling:touch;scrollbar-width:thin;
 scrollbar-color:rgba(212,175,106,.4) transparent;margin:0 -4px;padding:4px 4px 12px;border-radius:20px}
.qc-fiche-l:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.qc-fiche-l ol{list-style:none;margin:0;padding:0;display:grid;grid-auto-flow:column;grid-auto-columns:max(218px,80%);gap:12px}
.qc-fc{scroll-snap-align:start;position:relative;margin:0;padding:14px 16px 14px;border-radius:18px;border:1px solid rgba(255,255,255,.09);border-top:2px solid rgba(var(--qcr),.75);
 background:radial-gradient(130% 70% at 50% 0%,rgba(var(--qcr),.19),rgba(var(--qcr),.03) 62%,rgba(10,10,20,.32))}
.qc-fc::before{display:none}
.qc-fc-em{display:block;width:84px;height:84px;margin:2px auto 6px;filter:drop-shadow(0 0 9px rgba(var(--qcr),.5))}
.qc-fc-n{display:flex;align-items:center;justify-content:center;gap:9px;margin:0;font:600 22px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-align:center}
.qc-fc-n i{flex:none;display:inline-flex;align-items:center;justify-content:center;width:21px;height:21px;border-radius:50%;font:600 11.5px/1 'Avenir Next',sans-serif;font-style:normal;
 color:#fff7e8;background:rgba(var(--qcr),.28);box-shadow:0 0 0 1px rgba(var(--qcr),.65)}
.qc-fc-sk{margin:4px 0 0;text-align:center;font-size:14px;line-height:1.4;color:var(--muted)}
.qc-fc-sk b{display:block;font-weight:600;letter-spacing:.02em;color:var(--gold)}
.qc-fc-pe{margin:8px 0 10px;text-align:center;font:600 10.5px/1.3 'Avenir Next',sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.qc-fc dl{margin:0;display:grid;gap:7px}
.qc-fc dl div{display:grid;grid-template-columns:auto minmax(0,1fr);gap:10px;align-items:baseline;padding-top:7px;border-top:1px solid rgba(255,255,255,.07)}
.qc-fc dt{font:600 10.5px/1.3 'Avenir Next',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.qc-fc dd{margin:0;text-align:right;font-size:14.5px;line-height:1.35;color:var(--ink)}
.qc-fc-pt{display:inline-block;width:9px;height:9px;margin:0 7px 1px 0;border-radius:50%;vertical-align:middle;background:var(--qc);box-shadow:0 0 7px rgba(var(--qcr),.85)}
@media(min-width:560px){.qc-fiche-l ol{grid-auto-columns:max(218px,42%)}}
@media(min-width:900px){.qc-fiche-nav{display:none}.qc-fiche-l{overflow:visible;margin:0;padding:4px 0 0}
 .qc-fiche-l ol{display:flex;flex-wrap:wrap;justify-content:center}
 .qc-fc{flex:0 0 calc((100% - 36px) / 4);min-width:0}
 .qc-fc dl div{grid-template-columns:minmax(0,1fr);gap:3px;justify-items:center;text-align:center}
 .qc-fc dd{text-align:center}}
@media(max-width:700px){.qc-tete{grid-template-columns:1fr;justify-items:center;text-align:center}.qc-med{width:min(66vw,236px)}
 .qc-r .ot-pc-fin{justify-content:center}}
@media(max-width:620px){.qc-prog{padding:16px 16px 14px}.qc-prog-g{grid-template-columns:1fr}.qc-barres{height:124px}
 .qc-ap.ot-pc-ap{padding:16px 12px 14px}.qc-ap .qc-recap li{padding:10px 12px 12px 40px}.qc-ap .qc-recap li::before{left:10px}}
@media(max-width:560px){.qc-ax .ot-cl li{grid-template-columns:minmax(0,1fr) 72px 30px;gap:9px}
 .qc-co{align-items:center;gap:6px 12px}.qc-co>div{display:contents}.qc-co-k{margin:0}.qc-co-t,.qc-co .ot-med{grid-column:1/-1}}
@media(prefers-reduced-motion:reduce){.qc-fig::before,.qc-pt,.qc-fil::after{animation:none}.qc-fil{display:none}
 .qc-eclot .qc-pl,.qc-eclot .qc-lotus{animation:none}.qc-barres i{transition:none}}
/* tour 3 (12-12) : rappel du lundi, « Mes semaines » à l'accueil, « Le savais-tu ? » de la semaine */
.qc-rap{max-width:100%;padding:8px 18px;border-radius:23px;line-height:1.25;text-align:center;text-wrap:balance}   /* sur deux lignes à 320 px, sans pilule écrasée */
.qc-rap svg{flex:none;width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.qc-rap-p{max-width:34em;margin:10px 0 0;font-size:13.5px;line-height:1.5;color:var(--dim)}
.qc-rap-p:empty{display:none}
.qc-mes{margin:16px 0 0;text-align:center}
.qc-mes[hidden]{display:none}
.qc-mes-b{display:inline-flex;align-items:center;gap:10px;min-height:40px;padding:0 16px;border-radius:99px;border:1px solid rgba(212,175,106,.35);
 background:rgba(212,175,106,.05);color:var(--gold);font:600 11.5px/1 'Avenir Next',sans-serif;letter-spacing:.13em;text-transform:uppercase;
 cursor:pointer;-webkit-tap-highlight-color:transparent}
.qc-mes-b:hover{background:rgba(212,175,106,.12)}
.qc-mes-b:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.qc-mes-b::after{content:"";width:6px;height:6px;margin:-3px 0 0 2px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:rotate(45deg);transition:transform .2s}
.qc-mes-b[aria-expanded=true]::after{margin:3px 0 0 2px;transform:rotate(225deg)}
.qc-mes-pl{display:inline-flex;align-items:center;gap:5px}
.qc-mes-pl i{display:block;width:9px;height:9px;border-radius:50%;background:radial-gradient(circle at 35% 32%,#fffaf0,#e3b96a 45%,#7d551c)}
.qc-mes-pl i.on{box-shadow:0 0 0 1.5px rgba(243,217,164,.85),0 0 8px rgba(243,217,164,.65)}
.qc-mes-p{text-align:left}
.qc-sv{margin:26px 0 4px}
.qc-sv-h{display:flex;align-items:flex-end;justify-content:space-between;gap:14px}
.qc-sv-h .ot-r-t{display:flex;align-items:center;gap:9px;margin:0 0 6px}
.qc-sv-h .ot-r-t svg{flex:none;width:16px;height:16px}
.qc-sv-nav[hidden]{display:none}
.qc-sv-l{overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scroll-padding:0 4px;overscroll-behavior-x:contain;-webkit-overflow-scrolling:touch;
 scrollbar-width:thin;scrollbar-color:rgba(212,175,106,.4) transparent;margin:14px -4px 0;padding:4px 4px 12px;border-radius:20px}
.qc-sv-l[hidden]{display:none}
.qc-sv-l:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.qc-sv-l ol{list-style:none;margin:0;padding:0;display:grid;grid-auto-flow:column;grid-auto-columns:max(218px,80%);gap:12px}
.qc-svc{scroll-snap-align:start;position:relative;margin:0;padding:14px 16px 16px;border-radius:18px;border:1px solid rgba(255,255,255,.09);
 border-top:2px solid rgba(var(--qcr),.75);background:radial-gradient(130% 70% at 50% 0%,rgba(var(--qcr),.17),rgba(var(--qcr),.03) 62%,rgba(10,10,20,.32))}
.qc-svc::before{display:none}
.qc-svc img{display:block;width:56px;height:56px;margin:0 0 10px;filter:drop-shadow(0 4px 10px rgba(0,0,0,.45))}
.qc-svc-k{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 7px;font:600 10.5px/1.3 'Avenir Next',sans-serif;
 letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}
.qc-svc-k b{font-weight:600;letter-spacing:.04em;color:var(--dim)}
.qc-svc-x{margin:0;font-size:15px;line-height:1.55;color:var(--ink)}
.qc-svc-x strong{color:#fff7e8}
@media(min-width:560px){.qc-sv-l ol{grid-auto-columns:max(218px,42%)}}
@media(min-width:900px){.qc-sv-l ol{grid-auto-columns:calc((100% - 24px) / 3)}}
@media(max-width:700px){.qc-rap-p{margin:10px auto 0;text-align:center}}
""" + ''.join(f".qc-ax .ot-cl li[data-axe={k}]{{--qc:{col};--qcr:{rgb(col)};--qce:url({B}{IMG[k][0]}.webp)}}\n"
              for k, col in zip(CHAKRAS, COULEURS)) \
    + f".qc-ax .ot-cl li[data-axe=tradition]{{--qc:{OR};--qcr:{rgb(OR)};--qce:url({B}{IMG['revoir'][0]}-2x.webp)}}\n"


ANCRE = re.compile(r'\[([^\]]+)\]\((#[A-Za-z0-9_-]+)\)')


def riche(c, s):
    """c.R, plus les liens vers une partie de la page ([texte](#ancre)) que c.R laisse tels quels : on reste dans la page,
    le résultat ne se perd pas."""
    return ANCRE.sub(r'<a href="\2">\1</a>', c.R(s))


def si(c, cond):
    return f' data-si="{c.E(cond)}"'


def med_li(c, mid, pq, attr):
    """Une méditation de l'app, dessinée comme les séances du résultat (c.seances), avec sa condition."""
    x = c.seance(mid)
    if not x: raise ValueError(f'quizchakras : séance {mid} introuvable en {c.lang}')
    return (f'<li{attr}><a href="{x["h"]}">{x["icone"] or "<span></span>"}<span><b>{c.E(x["titre"])}</b>'
            f'<em>{x["min"]} {c.E(c.cm["min"])} · {c.E(x["niveau"])} · {c.E(x["cat"])}</em><span>{c.E(pq)}</span></span></a></li>')


def bilan_html(c, cle):
    """Le bilan chakra par chakra (barres des axes, dessinées par le moteur) et les trois conseils. Le script rend r.ordre :
    les 7 chakras du moins réussi au mieux réussi, puis les notions de la plus ratée à la mieux réussie (rang 8 = la notion
    à revoir) ; r.pc donne la réussite de chaque notion. Un seul conseil par ligne (data-garde), un repli sinon."""
    o, E = c.o, c.E
    K, A, P, X = o['co_k'], o['a_revoir'], o['pratique'], o['ecouter']
    rev = ''.join(f'<p{si(c, f"rang:{g}=8 & p:{g}<100")}>{riche(c, A[g])}</p>' for g in NOTIONS) + f'<p data-sinon>{riche(c, A["sinon"])}</p>'
    pra = ''.join(f'<p{si(c, f"rang:{k}=1 & axe:{k}<100")}>{riche(c, P[k])}</p>' for k in CHAKRAS) + f'<p data-sinon>{riche(c, P["sinon"])}</p>'
    eco = ''.join(med_li(c, ECOUTER[k], X[k], si(c, f'rang:{k}=1 & axe:{k}<100')) for k in CHAKRAS) + med_li(c, ECOUTER['sinon'], X['sinon'], ' data-sinon')

    def ligne(k, corps):
        return f'<div class="qc-co">{img(c, k, 32)}<div><p class="qc-co-k">{E(K[k])}</p>{corps}</div></div>'
    return (f'<div class="qc-bc"><section class="qc-bilan" aria-labelledby="qc-bi-{cle}">'
            f'<p class="ot-r-t" id="qc-bi-{cle}">{ETOILE}<span>{E(o["bilan_t"])}</span></p><p class="qc-bilan-p">{E(o["bilan_p"])}</p>'
            f'<div class="qc-ax" data-axes hidden></div></section>'
            f'<section class="qc-cons" aria-labelledby="qc-co-{cle}"><p class="ot-r-t" id="qc-co-{cle}">{ETOILE}<span>{E(o["conseils_t"])}</span></p>'
            + ligne('revoir', f'<div class="qc-co-t" data-garde="1">{rev}</div>')
            + ligne('pratiquer', f'<div class="qc-co-t" data-garde="1">{pra}</div>')
            + ligne('ecouter', f'<ul class="ot-med" data-garde="1">{eco}</ul>')
            + '</section></div>')


def resultat(c, cle):
    o, E = c.o, c.E
    x = o['rangs'][cle]
    return (f'<div class="ot-r qc-r" data-rang="{cle}"><div class="qc-tete"><div class="qc-med" aria-hidden="true">'
            f'<svg class="qc-anneau" viewBox="0 0 120 120" data-qc-perles><circle class="fil" cx="60" cy="60" r="54"/></svg>'
            f'{img(c, cle, 150, "qc-lotus")}</div>'
            f'<div><p class="ot-k" data-qc-sem>{E(o["eyebrow"])}</p>'
            f'<p class="qc-nb" aria-hidden="true"><b data-qc-nb>{{score}}</b><small>/{{max}}</small></p><p class="ot-sr">{E(o["score_sr"])}</p>'
            f'<p class="ot-r-h"><em>{E(x["nom"])}</em></p><p class="ot-r-p">{c.R(x["texte"])}</p><p class="qc-lundi" data-qc-lundi>{E(o["lundi_court"])}</p></div></div>'
            f'{bilan_html(c, cle)}'
            f'<section class="qc-prog" data-qc-prog hidden></section>'
            f'<section class="ot-pc-ap qc-ap" aria-labelledby="qc-ap-{cle}"><p class="ot-r-t" id="qc-ap-{cle}">{ETOILE}<span>{E(libelle(c, "appris_t"))}</span></p>'
            f'<p class="ot-pc-ap-p">{E(libelle(c, "appris_p"))}</p><ol class="ot-recap qc-recap" data-recap></ol></section>'
            f'<div data-qc-fiche></div>'
            f'<p class="ot-r-t">{E(o["seances_t"])}</p>{c.seances(SEANCES, o.get("pourquoi"))}{c.bloc_app(o["app"])}</div>')


def libelle(c, k):
    """Libellé propre au quiz (JSON de l'outil), sinon le libellé commun (COMMUN)."""
    return c.o.get(k) or c.cm[k]


def fiche_html(c):
    """La fiche des 7 chakras, une seule fois dans la page : quizchakras.js la pose dans le résultat affiché."""
    o, E = c.o, c.E
    F = o['fiche']
    cles = F['cles']
    lis = ''
    for k, x in enumerate(F['chakras']):
        col = COULEURS[k]
        lis += (f'<li class="qc-fc" style="--qc:{col};--qcr:{rgb(col)}">{img(c, CHAKRAS[k], 84, "qc-fc-em")}'
                f'<p class="qc-fc-n"><i aria-hidden="true">{k + 1}</i>{E(x["nom"])}</p>'
                f'<p class="qc-fc-sk"><b>{E(x["sk"])}</b>{E(x["sens"])}</p><p class="qc-fc-pe">{E(x["petales"])}</p><dl>'
                f'<div><dt>{E(cles[0])}</dt><dd>{E(x["ou"])}</dd></div>'
                f'<div><dt>{E(cles[1])}</dt><dd><i class="qc-fc-pt" aria-hidden="true"></i>{E(x["couleur"])}</dd></div>'
                f'<div><dt>{E(cles[2])}</dt><dd>{E(x["element"])}</dd></div>'
                f'<div><dt>{E(cles[3])}</dt><dd>{E(x["mantra"])}</dd></div></dl></li>')
    nav = ''.join(f'<button type="button" data-qc-dir="{d}" aria-label="{E(F[l])}" aria-controls="qc-fiche-l">{FLECHE[d]}</button>'
                  for d, l in ((-1, 'prec'), (1, 'suiv')))
    return (f'<template data-qc-fiche><section class="qc-fiche" aria-labelledby="qc-fiche-t">'
            f'<div class="qc-fiche-h"><div><p class="ot-r-t" id="qc-fiche-t">{E(F["t"])}</p><p class="qc-fiche-p">{E(F["p"])}</p></div>'
            f'<div class="qc-fiche-nav">{nav}</div></div>'
            f'<div class="qc-fiche-l" id="qc-fiche-l" role="region" aria-label="{E(F["aria"])}"><ol>{lis}</ol></div></section></template>')


def suite_html(c):
    """Tour 3 (12-12) : deux modèles posés par quizchakras.js dans le résultat. Le bouton « Me le rappeler chaque lundi » (les 8
    prochains lundis, datés : l'app ne reprend que des dates fixes ou un rappel de chaque jour) et la pile des « Le savais-tu ? »
    de la semaine, repliée au départ."""
    o, E = c.o, c.E
    rap = (f'<template data-qc-rap><button type="button" class="ot-btn2 qc-rap">{CLOCHE}{E(o["rap_b"])}</button>'
           '<p class="qc-rap-p" aria-live="polite"></p></template>')
    nav = ''.join(f'<button type="button" data-qc-sd="{d}" aria-label="{E(o[l])}" aria-controls="qc-sv-l">{FLECHE[d]}</button>'
                  for d, l in ((-1, 'sv_prec'), (1, 'sv_suiv')))
    sv = (f'<template data-qc-sv><section class="qc-sv" aria-labelledby="qc-sv-t">'
          f'<div class="qc-sv-h"><div><p class="ot-r-t" id="qc-sv-t">{ETOILE}<span>{E(libelle(c, "savais_t"))}</span></p>'
          f'<p class="qc-fiche-p">{E(o["sv_p"])}</p></div><div class="qc-fiche-nav qc-sv-nav" hidden>{nav}</div></div>'
          f'<button type="button" class="ot-btn2 qc-sv-b" aria-expanded="false" aria-controls="qc-sv-l"></button>'
          f'<div class="qc-sv-l" id="qc-sv-l" role="region" aria-label="{E(o["sv_aria"])}" hidden><ol></ol></div></section></template>')
    return rap + sv


def widget(c):
    o = c.o
    pts = ''.join(f'<span class="qc-pt" style="--x:{x}%;--y:{y}%;--c:{COULEURS[k]};--cr:{rgb(COULEURS[k])};--i:{k}"></span>'
                  for k, (x, y) in enumerate(POINTS))
    art = (f'<div class="qc-art"><p class="qc-sem" data-qc-semaine hidden></p><div class="qc-fig">{img(c, "meditant", 240, principale=True)}'
           f'<span class="qc-fil" aria-hidden="true"></span><span aria-hidden="true">{pts}</span></div></div>')
    pc = c.parcours(o['intro_t'], o['intro_p'], o['go'], {k: resultat(c, k) for k, _ in RANGS}, o.get('meta', ()))
    marque = 'data-ecran="intro">'
    pc = pc.replace(marque, marque + art, 1) if marque in pc else art + pc
    return f'<div class="qc">{pc}{fiche_html(c)}{suite_html(c)}</div>'


def questions(c):
    """Les 102 questions, réponses mélangées une fois pour toutes (le script les remélange chaque semaine)."""
    out = []
    for qid, fam, ch, g in BANQUE:
        x = c.o['questions'][qid]
        opts = [{'t': x['ok'], 'ok': True}] + [{'t': f} for f in x['faux']]
        if len(ICONES_REPONSES[qid]) != len(opts): raise ValueError(f'icônes de réponse : {qid} en attend {len(opts)}')
        for op, ic in zip(opts, ICONES_REPONSES[qid]): op['ic'] = ic
        random.Random('qc-' + qid).shuffle(opts)
        out.append({'id': qid, 'slot': fam, 'ch': ch, 'g': g, 'axe': CHAKRAS[ch] if ch is not None else 'tradition',
                    'q': x['q'], 'ic': ICONES[qid], 'options': opts, 'expl': x['expl'], **({'savais': x['savais']} if x.get('savais') else {})})
    return out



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
    axes = {k: {'nom': o['fiche']['chakras'][i]['nom']} for i, k in enumerate(CHAKRAS)}
    axes['tradition'] = {'nom': o['axe_tradition']}
    qs = questions(c)
    return {'parcours': {'mode': 'quiz', 'questions': qs, 'tirage': {'n': 20, 'graine': 'semaine'}, 'axes': axes,
                         'icones': descriptions_icones(c, qs),
                         'paliers': [{'max': m, 'cle': k, 'nom': o['rangs'][k]['nom']} for k, m in RANGS], 'partage': o['partage']},
            'quizchakras': {'familles': FAMILLES, 'epoque': EPOQUE, 'couleurs': COULEURS, 'chakras': CHAKRAS, 'notions': NOTIONS,
                            'total': len(BANQUE), 'sur': o.get('sur', '/'), 'prog': o.get('prog', {})},
            't': {k: o[k] for k in ('valider', 'voir_resultat', 'revoir', 'semaine', 'lundi', 'ta_rep', 'bonne_rep', 'resultat_court',
                                    'savais_t', 'appris_t', 'appris_p', 'appris_plus', 'appris_moins',
                                    'rap_titre', 'rap_desc', 'rap_fichier', 'rap_ok', 'mes_b', 'sv_b', 'sv_moins') if o.get(k)}}


def ld(c):
    """schema.org Quiz : les 102 questions de la banque et leurs réponses."""
    o = c.o
    return [{'@type': 'Quiz', 'name': c.d['h1'], 'inLanguage': c.lang, 'educationalLevel': o.get('niveau', ''),
             'about': {'@type': 'Thing', 'name': 'Chakra'}, 'numberOfQuestions': len(BANQUE),
             'hasPart': [{'@type': 'Question', 'eduQuestionType': 'Multiple choice', 'text': o['questions'][i]['q'],
                          'acceptedAnswer': {'@type': 'Answer', 'text': o['questions'][i]['ok']},
                          'suggestedAnswer': [{'@type': 'Answer', 'text': f} for f in o['questions'][i]['faux']]} for i, _, _, _ in BANQUE]}]
