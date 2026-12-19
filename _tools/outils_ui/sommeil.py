# -*- coding: utf-8 -*-
"""Test sommeil (11-12-2026, refait le même jour : 10 → 20 questions). Vingt questions sur la nuit et ce qui la prépare,
chaque réponse vaut de 0 à 3 points, quatre profils nommés avec douceur. Quatre « temps » (axes) situent l'endroit où la nuit
coince : s'endormir, dormir d'une traite, rythme et réveil, journée et soirée.
Le bilan : une lune-jauge peinte qui s'éclaire selon le score, le frein principal (l'axe le plus bas) et ses causes, les
quatre barres des axes, la carte du sommeil (une lune peinte par habitude, rangées par axe), trois points forts, trois
conseils choisis selon les réponses, le premier pas du soir, une note (plus appuyée si les nuits sont très difficiles),
« Ce que tu as appris », trois outils du site et des séances de l'app.
18-12 : « Ce que tes réponses disent ensemble » (LIENS), cinq séances choisies selon les réponses, chacune avec la réponse qui
l'amène (seances_quiz.py), et la première des cinq juste après le premier pas du soir.
NON MÉDICAL : questions écrites pour le site (aucune échelle clinique reprise), rien n'est envoyé, seul le dernier résultat
reste dans le navigateur. Moteur : assets/outils/parcours.js (mode « score », bilan sur mesure data-si) ; calcul, jauge,
carte, forts et ordre des conseils : assets/outils/sommeil.js (MDO_PC). Textes : _tools/outils/sommeil_<langue>.json.
Images peintes (tirées des illustrations de l'app) : assets/outils/sommeil/ (1x et 2x), refaites par
~/Documents/outils-meditadream-0812/travail/quiz-sommeil/images.py.
Classement envoyé par sommeil.js (r.ordre) : les 4 axes du plus faible au plus fort (rang 1 = le frein), puis les
habitudes à travailler (réponse ≤ 2), de la plus basse à la moins basse → rang 5 = le premier pas, rangs 5 à 7 = les
trois conseils. Un ancien passage à 10 questions (max 30) garde son profil : le total est ramené au barème de 60.
12-12 (tour 3) : après le premier pas du soir, « Ta routine de ce soir » (calculateur de sommeil et son rappel, relaxation
Jacobson avec l'écran sombre déjà allumé par #sombre, body scan au lit ; ces trois outils quittent la liste des outils) ;
parmi les boutons de fin, « Refaire dans deux semaines » (un rendez-vous daté, rappel.js), qui ramène à la comparaison."""
import re
import pour_dormir as pd
import seances_quiz as sq

JS = ['commun', 'rappel', 'sommeil', 'parcours', 'pour-dormir']   # 12-12 (tour 3) : rappel.js pour « Refaire dans deux semaines »
SEANCES_THEME = pd.THEME['sommeil']   # 18-12 : « Tes séances sur ce thème », dans l'app
# Habitudes dans l'ordre du quiz ; dans chaque question, les quatre réponses vont de la plus favorable (3) à la moins (0)
QUESTIONS = ['horaires', 'duree', 'endormir', 'reveils', 'matin_tot', 'forme', 'lumiere', 'mouvement', 'siestes', 'cafeine',
             'repas', 'lumiere_soir', 'ecrans', 'rituel', 'tension', 'pensees', 'horloge', 'chambre', 'bruit', 'chaleur']
# Les quatre temps de la nuit (ordre des barres et de la carte) et leurs habitudes
AXES = {'endormissement': ['endormir', 'rituel', 'tension', 'pensees', 'horloge'],
        'continuite': ['reveils', 'matin_tot', 'chambre', 'bruit', 'chaleur'],
        'rythme': ['horaires', 'duree', 'forme', 'lumiere', 'siestes'],
        'jour': ['mouvement', 'cafeine', 'repas', 'lumiere_soir', 'ecrans']}
AXE = {h: a for a, hs in AXES.items() for h in hs}
# À réponse égale, les conseils les plus faciles à suivre passent devant (les ressentis de la nuit en dernier)
PRIORITE = ['horaires', 'ecrans', 'cafeine', 'pensees', 'lumiere', 'rituel', 'horloge', 'chambre', 'lumiere_soir', 'duree',
            'tension', 'repas', 'bruit', 'chaleur', 'siestes', 'mouvement', 'endormir', 'reveils', 'matin_tot', 'forme']
# Profils : (score maximal sur 60, clé)
PALIERS = [(22, 'chouchouter'), (38, 'consolider'), (50, 'bonnes'), (60, 'belles')]
# Nuits très difficiles (une réponse au plus bas sur un ressenti de la nuit) : note plus appuyée, invitation à consulter
DIFFICILE = 'v:endormir=0 | v:reveils=0 | v:matin_tot=0 | v:forme=0'
# Séances de fin de quiz (18-12, seances_quiz.py) : pour chaque habitude, la phrase quand elle est au plus bas (0), puis quand
# elle est fragile (1 ; 2 pour les « parfois »), et ses séances, courtes et longues. Tout se passe au lit : seulement des séances
# calmes (sq.CALMES). « ~ » : une séance pour la journée, une seule, en dernier, et sa phrase le dit.
_PENSEES = 'consci06 consci03 ombre01 chi02'
_TENSION, _RITUEL = '4minut05 appren01 corps05 tradi07 corps01', 'croiss03 tradi10 lieux02 guides01 cons06'
_REVEILS, _BRUIT, _CHALEUR = 'reves02+ lieux04 corps04 corps01 lieux01', 'lieux02 lieux04', 'lieux06 corps05'
SIGNES = {   # habitude : {valeurs: (clé, séances)}
    'endormir': {'0,1,2': ('endormir', 'corpsc03+ guides05 reves02+ consci03 corps04')},
    'pensees': {'0': ('pensees_0', 'appren05=trains_0 ' + _PENSEES), '1,2': ('pensees_1', 'appren05=trains_1 ' + _PENSEES)},
    'tension': {'0': ('tension_0', _TENSION), '1,2': ('tension_1', _TENSION)},
    'horloge': {'0': ('horloge_0', 'consci06=temps_0 lieux04=ocean_0 consci03=heures_0'), '1,2': ('horloge_1', 'consci06=temps_1 lieux04=ocean_1 consci03=heures_1')},
    'rituel': {'0': ('rituel_0', _RITUEL), '1': ('rituel_1', _RITUEL)},
    'reveils': {'0': ('reveils_0', _REVEILS), '1,2': ('reveils_1', _REVEILS)},
    'matin_tot': {'0': ('matin_0', 'lieux03=aube_0 tradi07=sourire_0'), '1,2': ('matin_1', 'lieux03=aube_1 tradi07=sourire_1')},
    'bruit': {'0': ('bruit_0', 'visual04=bol_0 ' + _BRUIT), '1,2': ('bruit_1', 'visual04=bol_1 ' + _BRUIT)},
    'chaleur': {'0': ('chaleur_0', _CHALEUR), '1,2': ('chaleur_1', _CHALEUR)},
    'chambre': {'0,1': ('chambre', '4minut01 visual07 shaman03')},
    'horaires': {'0': ('horaires_0', 'tradi10=repere_0 croiss03=repere_0 cons06=repere_0'), '1': ('horaires_1', 'tradi10=repere_1 croiss03=repere_1 cons06=repere_1')},
    'duree': {'0,1': ('duree', '4minut05=duree_courte tradi07 cons06 4minut01')},
    'forme': {'0': ('forme_0', 'corps04=eveil_0 chi01~'), '1': ('forme_1', 'corps04=eveil_1 chi01~')},
    'siestes': {'0': ('sieste_0', '4minut01=sieste_0'), '1': ('sieste_1', '4minut01=sieste_1')},
    'lumiere': {'0': ('lumiere', 'tradi05=dehors_0~'), '1': ('lumiere', 'tradi05=dehors_1~')},
    'mouvement': {'0': ('mouvement_0', 'tradi05=marche_0~ chi04~'), '1': ('mouvement_1', 'tradi05=marche_1~ chi04~')},
    'cafeine': {'0,1': ('cafe_elan', '4minut10=cafe_elan~')},
    'repas': {'0,1': ('repas_ventre', 'corps02=repas_ventre')},
    'lumiere_soir': {'0,1': ('lumiere_soir', 'visual07=nuit_tombe lieux07=aurore visual06=etoiles_soir')},
    'ecrans': {'0': ('ecrans_0', 'reves02+ miniav01=train_0 4minut02=souvenir_0 visual06=etoiles_0'), '1': ('ecrans_1', 'reves02+ miniav01=train_1 4minut02=souvenir_1 visual06=etoiles_1')},
}
assert sorted(SIGNES) == sorted(QUESTIONS)
# Dans chaque temps de la nuit, de ce qu'une séance aide le plus à ce qu'elle aide le moins
ORDRE_SIGNES = ['pensees', 'endormir', 'tension', 'horloge', 'rituel', 'reveils', 'bruit', 'chaleur', 'matin_tot', 'chambre',
                'duree', 'horaires', 'siestes', 'forme', 'lumiere', 'ecrans', 'lumiere_soir', 'mouvement', 'repas', 'cafeine']
assert sorted(ORDRE_SIGNES) == sorted(QUESTIONS)
_VAL = lambda v: [(h, x) for h in ORDRE_SIGNES for vs, x in SIGNES[h].items() if str(v) in vs.split(',')]
# Ce qui va déjà bien, pour les deux meilleurs profils : la séance prolonge une bonne habitude
FORTS = [('rituel', 'fort_rituel', 'croiss03 guides01 lieux02 cons06'), ('ecrans', 'fort_ecrans', 'visual07 guides01 miniav01 visual06 lieux01'),
         ('pensees', 'fort_pensees', 'lieux01 consci06 lieux03 learnFirstSilence'), ('horaires', 'fort_horaires', 'tradi10 croiss03 lieux04 4minut03'),
         ('tension', 'fort_tension', 'corps01 chi02 tradi07 corps04'), ('endormir', 'fort_endormir', '4minut03 learnFirstSilence tradi07 cons06'),
         ('duree', 'fort_duree', 'chi02 visual07 consci06 visual06')]
REGLES = sq.regles([(f'rang:{AXE[h]}=1 & v:{h}={v}', *x) for v in (0, 1) for h, x in _VAL(v)]   # d'abord le temps qui freine le plus
                   + [(f'v:{h}={v}', *x) for v in (0, 1, 2) for h, x in _VAL(v)]
                   + [(f'cle:belles & v:{h}=3 | cle:bonnes & v:{h}=3', k, s) for h, k, s in FORTS])
# Le profil du titre : toutes ces séances conviennent à la nuit, les plus simples d'abord quand les nuits sont difficiles
_NUIT = 'corpsc03+ reves02+ appren05 consci03 visual04 lieux06 appren01 corps01 ombre01 tradi10 lieux03 4minut01 visual07'
BASES = sq.bases({
    'chouchouter': ('nuit_douce', 'corps05 4minut05 lieux04 lieux02 corps04 tradi07 guides05 cons06 ' + _NUIT),
    'consolider': ('nuit_appuis', 'lieux02 corps04 tradi07 lieux04 guides05 4minut05 croiss03 corps05 cons06 ' + _NUIT),
    'bonnes': ('nuit_bonnes', 'croiss03 lieux02 tradi07 guides05 lieux04 corps04 cons06 4minut03 ' + _NUIT),
    'belles': ('nuit_belles', 'guides01 lieux01 4minut03 croiss03 visual06 cons06 lieux04 lieux02 corps04 ' + _NUIT),
})
EXCLUS_SEANCES = [('', '@lit'),   # au lit pour mieux dormir : rien qui réveille, sauf les « ~ »
                  # moins de six heures pour la nuit : pas de longue séance qui retarde encore le sommeil
                  ('v:duree=0', 'guides01 guides05 visual06 visual07 miniav01 consci03 consci06 chi02 shaman03')]
VISE = {'chouchouter': 13, 'consolider': 14, 'bonnes': 15, 'belles': 17}
MIX = [(0, 7), (20, 999)]   # dans chaque liste, une séance courte et une longue
# « Ce que tes réponses disent ensemble » : deux croisements au plus, les plus parlants d'abord
LIENS = [
    ('v:horloge<=1 & v:pensees<=1', 'heure_pensees'), ('v:cafeine<=1 & v:endormir<=1', 'cafe_endormir'),
    ('v:duree<=1 & v:forme<=1', 'duree_forme'), ('v:bruit<=1 & v:reveils<=1', 'bruit_reveils'),
    ('v:chaleur<=1 & v:reveils<=1', 'chaleur_reveils'), ('v:siestes<=1 & v:endormir<=1', 'sieste_endormir'),
    ('v:lumiere_soir<=1 & v:ecrans<=1', 'lumiere_ecrans'), ('v:horaires<=1 & v:forme<=1', 'horaires_forme'),
    ('v:pensees<=1 & v:rituel>=2', 'rituel_pensees'), ('v:tension<=1 & v:mouvement<=1', 'bouger_tension'),
    ('v:pensees<=1 & v:ecrans<=1', 'ecrans_pensees'), ('v:lumiere<=1 & v:endormir<=1', 'matin_soir'),
    ('v:rituel<=1 & v:tension<=1', 'rituel_tension'), ('v:duree>=2 & v:forme<=1', 'duree_qualite'),
    ('v:repas<=1 & v:reveils<=1', 'diner_reveils'), ('v:matin_tot<=1 & v:siestes<=1', 'matin_sieste'),
    ('v:chambre<=1 & v:reveils<=1', 'chambre_reveils'), ('v:horaires>=2 & v:forme=3', 'horaires_ok'),
    ('v:rituel>=2 & v:endormir=3', 'rituel_ok'), ('v:chambre=3 & v:reveils=3', 'chambre_ok'), ('v:mouvement>=2 & v:endormir=3', 'bouger_ok'),
]
# La séance qui suit le premier pas du soir : une phrase accordée au geste proposé (rang 5), sinon « une fois au lit »
SOIR_M = ['ecrans', 'endormir', 'reveils', 'duree', 'rituel', 'tension', 'pensees', 'horloge', 'lumiere_soir', 'bruit']
# Outils du site : un par axe (s'endormir : Jacobson si le corps est tendu, sinon la respiration 4-7-8) ; les 3 axes les plus bas
OUTILS = [('jacobson', 'endormissement', 'v:tension<=1'), ('respiration', 'endormissement', '!v:tension<=1'),
          ('sons', 'continuite', ''), ('calcsommeil', 'rythme', ''), ('bodyscan', 'jour', '')]
PLAN = {'bodyscan': {'fr': '/fr/outils/body-scan-guide.html', 'en': '/en/tools/guided-body-scan.html', 'es': '/es/herramientas/body-scan-guiado.html'},
        'sons': {'fr': '/fr/outils/bruit-blanc-sons-relaxants.html', 'en': '/en/tools/white-noise-nature-sounds.html',
                 'es': '/es/herramientas/ruido-blanco-sonidos-relajantes.html'},
        'calcsommeil': {'fr': '/fr/outils/calculateur-de-sommeil.html', 'en': '/en/tools/sleep-calculator.html',
                        'es': '/es/herramientas/calculadora-de-sueno.html'},
        'jacobson': {'fr': '/fr/outils/relaxation-musculaire-progressive.html', 'en': '/en/tools/progressive-muscle-relaxation.html',
                     'es': '/es/herramientas/relajacion-muscular-progresiva.html'}}
ACC = {'bodyscan': '160,140,255', 'sons': '110,200,230', 'calcsommeil': '142,167,255', 'respiration': '120,190,235', 'jacobson': '232,168,130'}
# 12-12 (tour 3) : « Ta routine de ce soir », dans l'ordre de la soirée (outil, ancre : #sombre allume l'écran sombre du lecteur)
ANCRES = {'respiration': '#478'}   # l'exercice du soir, ouvert d'office
ROUTINE = [('calcsommeil', ''), ('jacobson', '#sombre'), ('bodyscan', '')]
CLOCHE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="sm-cloche-or" cx="34%" cy="30%" r="78%">'
          '<stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#e3b96a"/><stop offset="1" stop-color="#7d551c"/></radialGradient></defs>'
          '<circle cx="12" cy="2.9" r="1.2" fill="#e3b96a"/><path d="M12 3.6c-3.3 0-5.6 2.5-5.6 5.9v3.4c0 1.2-.5 2.3-1.4 3.1l-.6.5'
          'c-.4.4-.1 1.1.4 1.1h14.4c.5 0 .8-.7.4-1.1l-.6-.5c-.9-.8-1.4-1.9-1.4-3.1V9.5c0-3.4-2.3-5.9-5.6-5.9z" fill="url(#sm-cloche-or)"/>'
          '<path d="M9.5 18.5a2.5 2.5 0 0 0 5 0z" fill="#a7783a"/>'
          '<ellipse cx="9.5" cy="8.6" rx="1.3" ry="2.7" fill="#fff" opacity=".38" transform="rotate(18 9.5 8.6)"/></svg>')
# Couleur de chaque temps (barres, carte, encadré du frein) et son illustration
COULEUR = {'endormissement': '183,162,255', 'continuite': '127,208,240', 'rythme': '243,217,164', 'jour': '255,172,140'}
ICONE_AXE = {'endormissement': 'endormir', 'continuite': 'reveils', 'rythme': 'horaires', 'jour': 'lumiere'}
# Images peintes (assets/outils/sommeil/<nom>-<taille>.webp)
DOSSIER = '/assets/outils/sommeil/'
FICHIER = {'horaires': 'yin-yang-jour-et-nuit', 'duree': 'croissant-de-lune-argente', 'endormir': 'enfant-dore-sur-un-nuage',
           'reveils': 'hibou-sur-une-branche', 'matin_tot': 'moineau-sur-un-cerisier', 'forme': 'papillon-sur-un-lotus',
           'lumiere': 'soleil-du-matin-dore', 'mouvement': 'marcheur-sur-un-sentier', 'siestes': 'chat-qui-dort-sur-un-coussin',
           'cafeine': 'theiere-et-tasse-de-the', 'repas': 'coupe-de-fruits-doree', 'lumiere_soir': 'lanterne-de-bronze-allumee',
           'ecrans': 'tableau-de-lune-sur-le-lac', 'rituel': 'bougie-bleue-etoilee', 'tension': 'plume-sur-un-galet',
           'pensees': 'tourbillon-d-eau-bleue', 'horloge': 'sablier-de-bois-et-laiton', 'chambre': 'fenetre-ronde-sur-la-nuit',
           'bruit': 'cloche-de-bronze-ciselee', 'chaleur': 'flamme-sur-un-lotus-dore', 'note': 'lanterne-et-lune-doree'}
# Lune de chaque valeur : 0 nouvelle lune (lumière cendrée) → 3 pleine lune
LUNES = ['lune-nouvelle-cendree', 'premier-croissant-dore', 'lune-doree-gibbeuse', 'pleine-lune-doree']
# Icône de chaque réponse (12-12, demande d'Edouard : une petite icône à côté de chaque réponse, en lien avec elle), dans
# l'ordre des options ; présentation commune dans parcours.js (assets/outils/icones/r-*.webp). Séries du site : galets
# empilés = fréquence (1 galet « jamais » → 4 « presque toujours »), lunes = durée ou quantité (plus pleine = plus long,
# plus tôt), petite bougie → flamme = énergie ; lapin → escargot = vite → lentement. Table et planches :
# ~/Documents/outils-meditadream-0812/travail/quiz-icones-reponses/.
ICONES_OPTIONS = {
    'horaires': ['r-galets-4', 'r-galets-3', 'r-galets-2', 'r-galets-1'],
    'duree': ['r-lune-7', 'r-lune-5', 'r-lune-3', 'r-lune-1'],
    'endormir': ['r-lapin-pleine-lune', 'r-cygne', 'r-tortue', 'r-escargot'],
    'reveils': ['r-galets-1', 'r-galets-2', 'r-galets-3', 'r-galets-4'],
    'matin_tot': ['r-galets-1', 'r-galets-2', 'r-galets-3', 'r-galets-4'],
    'forme': ['r-flamme-sur-lotus', 'r-bougie-dans-un-verre', 'r-lampe-a-beurre', 'r-petite-bougie'],
    'lumiere': ['r-galets-4', 'r-galets-3', 'r-galets-2', 'r-galets-1'],
    'mouvement': ['r-galets-4', 'r-galets-3', 'r-galets-2', 'r-galets-1'],
    'siestes': ['r-plume-blanche', 'r-coussin-bleu-nuit', 'r-renard-endormi', 'r-globe-mer-couchant'],
    'cafeine': ['r-moineau-cerisier', 'r-soleil-dore', 'r-globe-mer-couchant', 'r-lanterne-papier'],
    'repas': ['r-lune-7', 'r-lune-5', 'r-lune-3', 'r-lune-0'],
    'lumiere_soir': ['r-petite-bougie', 'r-lanterne-papier', 'r-lanterne-lune-doree', 'r-soleil-dore'],
    'ecrans': ['r-lune-7', 'r-lune-4', 'r-lune-1', 'r-lune-0'],
    'rituel': ['r-galets-4', 'r-galets-3', 'r-galets-2', 'r-galets-1'],
    'tension': ['r-galets-1', 'r-galets-2', 'r-galets-3', 'r-galets-4'],
    'pensees': ['r-galets-1', 'r-galets-2', 'r-galets-3', 'r-galets-4'],
    'horloge': ['r-galets-1', 'r-galets-2', 'r-galets-3', 'r-galets-4'],
    'chambre': ['r-lune-7', 'r-lune-5', 'r-lune-3', 'r-lune-0'],
    'bruit': ['r-galets-1', 'r-galets-2', 'r-galets-3', 'r-galets-4'],
    'chaleur': ['r-galets-1', 'r-galets-2', 'r-galets-3', 'r-galets-4'],
}
# Accueil : sept phases peintes sur un arc (x %, y px, taille px, phase, décroissante) et des étincelles (x %, y px, taille px)
ARC = [(8, 104, 26, 0, False), (22, 80, 32, 1, False), (36, 64, 40, 2, False), (50, 58, 64, 3, False),
       (64, 64, 40, 2, True), (78, 80, 32, 1, True), (92, 104, 26, 0, True)]
ETINCELLES = [(15, 30, 13), (29, 16, 9), (42, 26, 7), (60, 14, 11), (71, 34, 8), (85, 26, 13), (94, 56, 9), (6, 62, 10), (57, 112, 7)]

U = lambda n: f'url({DOSSIER}{n}.webp)'
CSS = """
.sm{position:relative}
.sm .ot-pc-intro{padding-top:0}
/* accueil : un ciel peint (lunes, nuages de rêve et étincelles de l'app), une étoile filante de temps en temps */
.sm-deco{position:relative;width:min(100%,440px);height:150px;margin:0 auto 4px;overflow:hidden;
 /* 19-12 : fondu en haut et en bas aussi (la lueur de la lune s'arrêtait net) */
 -webkit-mask-image:linear-gradient(90deg,transparent,#000 5%,#000 95%,transparent),linear-gradient(180deg,transparent,#000 15%,#000 95%,transparent);-webkit-mask-composite:source-in;
 mask-image:linear-gradient(90deg,transparent,#000 5%,#000 95%,transparent),linear-gradient(180deg,transparent,#000 15%,#000 95%,transparent);mask-composite:intersect}
.sm-deco i{position:absolute;display:block;background:center/contain no-repeat}
.sm-halo{left:50%;top:58px;width:170px;height:170px;margin:-85px 0 0 -85px;border-radius:50%;
 background:radial-gradient(circle,rgba(255,224,160,.34),rgba(255,224,160,.12) 36%,rgba(255,224,160,0) 68%)!important;animation:sm-respire 6s ease-in-out infinite}
.sm-l{left:var(--x);top:var(--y);width:var(--t);height:var(--t);margin:calc(var(--t) / -2) 0 0 calc(var(--t) / -2);
 animation:sm-flotte 7s ease-in-out infinite;animation-delay:var(--d,0s)}
.sm-l.sm-m{scale:-1 1}
.sm-p0{background-image:""" + U('lune-nouvelle-cendree-88') + """!important;opacity:.85}
.sm-p1{background-image:""" + U('premier-croissant-dore-88') + """!important;filter:drop-shadow(0 0 6px rgba(255,222,150,.3))}
.sm-p2{background-image:""" + U('lune-doree-gibbeuse-88') + """!important;filter:drop-shadow(0 0 8px rgba(255,222,150,.4))}
.sm-p3{background-image:""" + U('pleine-lune-doree-176') + """!important;filter:drop-shadow(0 0 16px rgba(255,222,150,.6))}
.sm-e{left:var(--x);top:var(--y);width:var(--t);height:var(--t);margin:calc(var(--t) / -2) 0 0 calc(var(--t) / -2);
 background-image:""" + U('etincelle-doree-48') + """!important;animation:sm-scint 4.6s ease-in-out infinite;animation-delay:var(--d,0s)}
.sm-n1{left:7%;bottom:-2px;width:150px;height:85px;background-image:""" + U('nuage-de-reve-etoile-240') + """!important;
 animation:sm-derive 17s ease-in-out infinite alternate}
.sm-n2{right:7%;bottom:6px;width:124px;height:60px;background-image:""" + U('nuage-de-reve-dore-220') + """!important;
 animation:sm-derive 21s ease-in-out infinite alternate-reverse}
.sm-fil{right:2%;top:4px;width:90px;height:47px;background-image:""" + U('etoile-filante-doree-180') + """!important;opacity:0;
 animation:sm-file 11s ease-in 2.5s infinite}
@keyframes sm-flotte{0%,100%{translate:0 0}50%{translate:0 -4px}}
@keyframes sm-respire{0%,100%{opacity:.7;transform:scale(.94)}50%{opacity:1;transform:scale(1.06)}}
@keyframes sm-derive{from{translate:-5px 0}to{translate:5px 0}}
@keyframes sm-scint{0%,100%{opacity:.12;scale:.65}50%{opacity:1;scale:1.08}}
@keyframes sm-file{0%{opacity:0;translate:50px -26px}3%{opacity:1}10%{opacity:0;translate:-190px 98px}100%{opacity:0;translate:-190px 98px}}
/* questions : l'illustration de l'habitude dans un médaillon de ciel peint, cerclé d'or ; une lune au bout de la barre */
.sm-qd{--qc:var(--acc-rgb);display:flex;align-items:center;gap:14px;margin:2px 0 14px}
.sm-qdisc{position:relative;flex:none;width:64px;height:64px;border-radius:50%;transition:box-shadow .5s ease;
 background:radial-gradient(circle at 50% 30%,rgba(var(--qc),.4),rgba(var(--qc),0) 64%),""" + U('ciel-de-nuit-peint-720') + """ center/cover,#141838;
 box-shadow:0 0 0 1.5px rgba(226,194,133,.75),0 0 0 5px rgba(226,194,133,.1),0 6px 20px rgba(0,0,0,.35),0 0 30px rgba(var(--qc),.34)}
.sm-qi{position:absolute;left:8px;top:8px;width:48px;height:48px;opacity:0;transform:scale(.82) translateY(3px);
 transition:opacity .45s ease,transform .45s ease;filter:drop-shadow(0 2px 4px rgba(0,0,0,.45))}
.sm-qi.on{opacity:1;transform:none}
.sm-ql{font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.sm .ot-pc-barre{height:6px;overflow:visible;background:rgba(255,255,255,.1)}
.sm .ot-pc-barre i{position:relative;background:linear-gradient(90deg,#6c5fd3,#a993f5 50%,#ecd093);box-shadow:0 0 10px rgba(236,208,147,.45)}
.sm .ot-pc-barre i::after{content:'';position:absolute;right:-9px;top:50%;width:18px;height:18px;margin-top:-9px;
 background:""" + U('croissant-de-lune-dore-48') + """ center/contain no-repeat;filter:drop-shadow(0 0 5px rgba(255,226,160,.85))}
@media(min-width:620px){.sm .ot-pc-opts{grid-template-columns:repeat(2,minmax(0,1fr))}.sm .ot-pc-opts label{min-height:64px}}
/* résultat : la lune-jauge, qui s'éclaire selon le score */
.sm-jauge{display:flex;align-items:center;gap:18px;margin:6px 0 18px;padding:16px 20px;border-radius:22px;border:1px solid rgba(226,194,133,.3);
 background:radial-gradient(80% 150% at 0% 50%,rgba(255,222,150,.15),rgba(255,222,150,0) 60%),linear-gradient(160deg,#1b1a3d,#101028)}
.sm-jl{--k:1;position:relative;flex:none;width:88px;height:88px}
.sm-jl img{display:block;width:88px;height:88px;box-sizing:content-box;max-width:none;padding:34px;margin:-34px;background:none;border:0;border-radius:0;filter:drop-shadow(0 0 calc(4px + 14px * var(--k)) rgba(255,222,150,.55))}
.sm-jl svg{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible}
.sm-jt{margin:0;min-width:0}
.sm-jk,.sm-fk,.sm-soir-t{font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.sm-jk,.sm-fk{display:block}
.sm-jn{display:block;margin:2px 0 0;font:500 15px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim)}
.sm-jn b{margin-right:3px;font:500 44px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums}
.sm-avant{display:block;margin:8px 0 0;font-size:14px;line-height:1.5;color:var(--dim)}
.sm-avant[hidden]{display:none}
/* le frein principal, aux couleurs de son temps */
.sm-frein{margin:0 0 18px}
.sm-fr{--c:226,194,133;display:flex;gap:14px;align-items:flex-start;padding:16px 18px;border-radius:20px;border:1px solid rgba(var(--c),.45);
 background:radial-gradient(120% 130% at 0% 0%,rgba(var(--c),.17),rgba(var(--c),0) 62%),rgba(14,16,40,.55)}
.sm-fi{flex:none;display:flex;align-items:center;justify-content:center;width:58px;height:58px;border-radius:50%;
 background:radial-gradient(circle at 50% 38%,rgba(var(--c),.32),rgba(16,18,44,.92) 72%);box-shadow:0 0 0 1px rgba(var(--c),.55),0 0 22px rgba(var(--c),.22)}
.sm-fi img{width:48px;height:48px}
.sm-fr p{margin:0;font-size:15px;line-height:1.55;color:var(--muted)}
.sm-fr b{display:block;margin:3px 0 4px;font:600 23px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
/* les quatre temps : des barres colorées qui se remplissent, chacune avec son illustration */
.sm-axes{margin:0 0 20px}
.sm-axes .ot-cl{gap:12px;margin:4px 0 0}
.sm-axes .ot-cl li{--c:226,194,133;grid-template-columns:minmax(0,1.3fr) minmax(0,2fr) 48px}
.sm-axes .ot-cl span{display:flex;align-items:center;gap:10px;min-width:0}
.sm-axes .ot-cl span::before{content:'';flex:none;width:36px;height:36px;border-radius:50%;
 background:var(--ic) center/30px no-repeat,radial-gradient(circle at 50% 38%,rgba(var(--c),.32),rgba(16,18,44,.92) 72%);box-shadow:0 0 0 1px rgba(var(--c),.5)}
.sm-axes .ot-cl i{height:10px;overflow:visible;background:rgba(255,255,255,.07);box-shadow:inset 0 1px 2px rgba(0,0,0,.45)}
.sm-axes .ot-cl b{position:relative;background:linear-gradient(90deg,rgba(var(--c),.4),rgb(var(--c)));box-shadow:0 0 12px rgba(var(--c),.45)}
.sm-axes .ot-cl b::after{content:'';position:absolute;right:-6px;top:50%;width:14px;height:14px;margin-top:-7px;border-radius:50%;
 background:radial-gradient(circle,#fff 0,rgba(255,255,255,.75) 30%,rgba(255,255,255,0) 72%)}
.sm-axes .ot-cl em{color:#fff7e8;font-weight:600}
/* la carte du sommeil : une lune peinte par habitude, rangées par temps, sur un ciel peint */
.sm-carte{position:relative;margin:0 0 20px;padding:18px 16px 16px;border-radius:22px;border:1px solid rgba(var(--acc-rgb),.3);overflow:hidden;
 background:radial-gradient(120% 70% at 50% 0%,rgba(var(--acc-rgb),.2),rgba(var(--acc-rgb),0) 60%),""" + U('ciel-de-nuit-peint-720') + """ center/cover,#0f1230}
.sm-carte::before,.sm-carte::after{content:'';position:absolute;pointer-events:none}
.sm-carte::before{inset:0;opacity:.75;background:""" + U('etincelle-doree-48') + """ 3% 9%/14px no-repeat,""" + U('etincelle-doree-48') + """ 96% 6%/11px no-repeat,
 """ + U('etincelle-doree-48') + """ 90% 44%/8px no-repeat,""" + U('etincelle-doree-48') + """ 6% 58%/9px no-repeat}
.sm-carte::after{right:-34px;bottom:-14px;width:170px;height:83px;opacity:.32;background:""" + U('nuage-de-reve-dore-220') + """ center/contain no-repeat}
.sm-carte>*{position:relative;z-index:1}
.sm-carte .ot-r-t{margin:0 0 14px;text-align:center}
.sm-groupes{display:grid;gap:16px}
.sm-g{--c:226,194,133}
.sm-gt{display:flex;align-items:center;gap:8px;margin:0 0 10px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;
 text-transform:uppercase;color:rgb(var(--c))}
.sm-gt::before{content:'';flex:none;width:8px;height:8px;border-radius:50%;background:rgb(var(--c));box-shadow:0 0 10px rgba(var(--c),.9)}
.sm-gt::after{content:'';flex:1;height:1px;background:linear-gradient(90deg,rgba(var(--c),.45),rgba(var(--c),0))}
.sm-lunes{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px 8px}
.sm-lunes li{display:flex;flex-direction:column;align-items:center;gap:7px;text-align:center;opacity:0;transform:translateY(6px);
 animation:sm-apparait .6s ease forwards;animation-delay:calc(var(--i,0) * 55ms + .15s)}
@keyframes sm-apparait{to{opacity:1;transform:none}}
.sm-lunes img{order:-1;display:block;flex:none;width:44px;height:44px}
.sm-lunes .v2 img{box-sizing:content-box;max-width:none;padding:10px;margin:-10px;background:none;border:0;border-radius:0;filter:drop-shadow(0 0 5px rgba(255,222,150,.35))}
.sm-lunes .v3 img{box-sizing:content-box;max-width:none;padding:20px;margin:-20px;background:none;border:0;border-radius:0;filter:drop-shadow(0 0 10px rgba(255,222,150,.65))}
.sm-c{font:500 12.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--ink)}
.sm-leg{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 16px;list-style:none;padding:14px 0 0;margin:16px 0 0;border-top:1px solid rgba(255,255,255,.1)}
.sm-leg li{display:inline-flex;align-items:center;gap:7px;font:500 12.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim)}
.sm-leg img{flex:none;width:20px;height:20px}
/* couleurs des quatre temps */
""" + ''.join(f".sm-fr[data-axe={a}],.sm-axes li[data-axe={a}],.sm-g[data-axe={a}]{{--c:{COULEUR[a]}}}.sm-qd[data-axe={a}]{{--qc:{COULEUR[a]}}}\n" for a in AXES) + ''.join(
    f".sm-axes li[data-axe={a}]{{--ic:{U(FICHIER[ICONE_AXE[a]] + '-96')}}}\n" for a in AXES) + """
/* points forts et conseils */
.sm-fp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:0 0 18px}
.sm-bloc{padding:4px 16px 16px;border-radius:18px;border:1px solid rgba(255,255,255,.09);background:rgba(255,255,255,.025)}
.sm-bloc.sm-f{border-color:rgba(245,230,189,.25);background:linear-gradient(180deg,rgba(245,230,189,.07),rgba(245,230,189,0))}
.sm-bloc.sm-p{border-color:rgba(var(--acc-rgb),.32);background:linear-gradient(180deg,rgba(var(--acc-rgb),.1),rgba(var(--acc-rgb),0))}
.sm-bloc .ot-r-t{margin:14px 0 12px}
.sm-bloc ul{list-style:none;padding:0;margin:0;display:grid;gap:14px}
.sm-bloc li{display:flex;gap:12px;align-items:flex-start;font-size:15px;line-height:1.55;color:var(--muted)}
.sm-bloc li b{display:block;color:#fff7e8;font-weight:600}
.sm-bloc li .ot-pc-ecos{margin:5px 0 7px}
.sm-bloc .sm-vide{font-size:14.5px;line-height:1.5;color:var(--dim)}
.sm-hi{flex:none;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;
 background:radial-gradient(circle at 50% 36%,rgba(255,236,200,.18),rgba(16,18,44,.9) 72%);box-shadow:0 0 0 1px rgba(226,194,133,.4)}
.sm-hi img{width:38px;height:38px}
/* le premier pas du soir */
.sm-soir{margin:0 0 18px;padding:16px 18px 18px;border-radius:20px;border:1px solid rgba(226,194,133,.4);
 background:radial-gradient(110% 130% at 100% 0%,rgba(255,214,140,.17),rgba(255,214,140,0) 55%),linear-gradient(160deg,#1d1b40,#111029)}
.sm-soir-t{display:flex;align-items:center;gap:9px;margin:0 0 10px}
.sm-soir-t img{flex:none;width:24px;height:24px;box-sizing:content-box;max-width:none;padding:12px;margin:-12px;background:none;border:0;border-radius:0;filter:drop-shadow(0 0 6px rgba(255,222,150,.75))}
.sm-soir [data-soir] p{display:flex;gap:14px;align-items:center;margin:0;font:500 20px/1.4 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sm-soir-m p{margin:12px 0 0;padding-top:11px;border-top:1px solid rgba(226,194,133,.22);font-size:15.5px;line-height:1.5;color:var(--ink)}
.sm-soir-m a{color:#f3d9a4;text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}
.sm-soir .sm-hi{width:54px;height:54px}.sm-soir .sm-hi img{width:46px;height:46px}
/* la note : une lanterne peinte ; plus appuyée quand les nuits sont très difficiles */
.sm-note{display:flex;gap:12px;align-items:center;margin:0 0 20px;padding:13px 16px;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.35);
 background:rgba(var(--acc-rgb),.07);font-size:14.5px;line-height:1.55;color:var(--ink)}
.sm-note img{flex:none;width:40px;height:40px;box-sizing:content-box;max-width:none;padding:16px;margin:-16px;background:none;border:0;border-radius:0;filter:drop-shadow(0 0 8px rgba(255,222,150,.45))}
.sm-note.sm-forte{border-color:rgba(255,186,150,.55);background:linear-gradient(135deg,rgba(255,170,130,.13),rgba(255,170,130,.03))}
/* outils du site */
.sm-outils{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}   /* tour 3 : deux outils au plus */
.sm-outils a{display:flex;align-items:center;gap:11px;height:100%;box-sizing:border-box;padding:11px 12px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(var(--acc-rgb),.32);background:linear-gradient(180deg,rgba(var(--acc-rgb),.08),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.sm-outils a:hover{border-color:rgba(var(--acc-rgb),.75);background:rgba(var(--acc-rgb),.12)}
.sm-oi{flex:0 0 44px;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;
 border:1px solid rgba(var(--acc-rgb),.45);background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.24),rgba(var(--acc-rgb),.03) 70%)}
.sm-oi img.ot-ic{width:38px;height:38px}
.sm-outils b{display:block;font:600 17.5px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sm-outils em{display:block;margin-top:2px;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--muted)}
@media(max-width:760px){.sm-outils,.sm-fp{grid-template-columns:1fr}}
/* tour 3 : ta routine de ce soir (trois étapes numérotées), bouton de rappel des boutons de fin */
.sm-rt{list-style:none;counter-reset:rt;display:grid;gap:10px;padding:0;margin:0 0 22px}
.sm-rt li{counter-increment:rt;margin:0;padding:0}
.sm-rt a{display:flex;align-items:center;gap:12px;padding:11px 14px 11px 12px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(var(--acc-rgb),.32);background:linear-gradient(180deg,rgba(var(--acc-rgb),.08),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.sm-rt a:hover{border-color:rgba(var(--acc-rgb),.75);background:rgba(var(--acc-rgb),.12)}
.sm-rt a::before{content:counter(rt);flex:none;display:flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;
 font:600 13px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#1d1733;background:linear-gradient(180deg,#f6e2b0,#c99a4c);box-shadow:0 0 10px rgba(243,217,164,.35)}
.sm-rt b{display:block;font:600 17.5px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sm-rt em{display:block;margin-top:2px;font:normal 13px/1.4 'Avenir Next',sans-serif;color:var(--muted)}
.sm-rap svg{flex:none;width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.sm-rap-p{max-width:32em;margin:10px auto 0;text-align:center;font-size:13.5px;line-height:1.5;color:var(--dim)}
.sm-rap-p:empty{display:none}
@media(max-width:560px){
 .sm-deco{height:136px}
 .sm-jauge{gap:14px;padding:14px 16px}.sm-jl,.sm-jl img{width:76px;height:76px}.sm-jn b{font-size:38px}
 .sm-fr{padding:14px 15px;gap:12px}.sm-fi{width:50px;height:50px}.sm-fi img{width:42px;height:42px}
 .sm-axes .ot-cl li{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"n p" "b b";row-gap:8px}
 .sm-axes .ot-cl span{grid-area:n}.sm-axes .ot-cl i{grid-area:b}.sm-axes .ot-cl em{grid-area:p}
 .sm-lunes{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
 .sm-carte{padding:16px 12px 14px}
 .sm-lunes li{flex-direction:row;text-align:left;gap:9px;min-width:0}
 .sm-lunes img{width:32px;height:32px}
 .sm-soir [data-soir] p{font-size:18.5px;gap:12px}}
@media(prefers-reduced-motion:reduce){.sm-deco i{animation:none!important}.sm-fil{display:none!important}
 .sm-lunes li{animation:none;opacity:1;transform:none}.sm-qi{transition:none}}
""" + pd.CSS


def img(c, nom, t, t2, taille, alt, titre, cls='', attrs=''):
    """Image peinte de assets/outils/sommeil : fichier 1x (nom-t) et 2x (nom-t2), décrite dans la langue de la page."""
    E = c.E
    return (f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{DOSSIER}{nom}-{t}.webp" srcset="{DOSSIER}{nom}-{t2}.webp 2x" '
            f'width="{taille}" height="{taille}" alt="{E(alt)}" title="{E(titre)}" loading="lazy" decoding="async" data-nosm{attrs}>')


def icone(c, h, taille, cls='', attrs='', titre=None):
    """Illustration peinte d'une habitude (ou de la note)."""
    o = c.o
    return img(c, FICHIER[h], 48, 96, taille, o['images'][h], titre or o['habitudes'].get(h, {}).get('court') or o['images'][h], cls, attrs)


def lune(c, v, taille, alt=None):
    """Lune peinte d'une valeur de 0 à 3 (nouvelle lune → pleine lune)."""
    o = c.o
    return img(c, LUNES[v], 44, 88, taille, alt or o['images']['lunes'][v], o['etats'][v])


def deco_html():
    """Accueil : lunes peintes sur un arc (croissante → pleine → décroissante), halo, étincelles, nuages, étoile filante."""
    e = ''.join(f'<i class="sm-e" style="--x:{x}%;--y:{y}px;--t:{t}px;--d:{-i * .7:.1f}s"></i>' for i, (x, y, t) in enumerate(ETINCELLES))
    m = ''.join(f'<i class="sm-l sm-p{p}{" sm-m" if dec else ""}" style="--x:{x}%;--y:{y}px;--t:{t}px;--d:{-i * .9:.1f}s"></i>'
                for i, (x, y, t, p, dec) in enumerate(ARC))
    return f'<div class="sm-deco" aria-hidden="true"><i class="sm-halo"></i><i class="sm-n1"></i><i class="sm-n2"></i>{e}{m}<i class="sm-fil"></i></div>'


def si(c, cond):
    return f' data-si="{c.E(cond)}"' if cond else ''


def jauge_html(c):
    o, E = c.o, c.E
    im = img(c, 'pleine-lune-doree', 88, 176, 88, o['images']['jauge'], o['jauge_k'])
    return (f'<div class="sm-jauge"><span class="sm-jl">{im}<svg class="sm-jo" viewBox="0 0 100 100" aria-hidden="true" focusable="false"></svg></span>'
            f'<p class="sm-jt"><span class="sm-jk">{E(o["jauge_k"])}</span><span class="sm-jn"><b>{{score}}</b> {E(c.cm["sur"])} {{max}}</span>'
            f'<span class="sm-avant" hidden></span></p></div>')


def frein_html(c):
    """Le temps le plus bas (rang 1, sous 75 %) et jusqu'à deux causes tirées des réponses ; sinon « rien ne se détache »."""
    o, E = c.o, c.E
    out = ''
    for a in AXES:
        x = o['axes'][a]
        causes = ' '.join(f'<span{si(c, f"v:{h}<=1")}>{E(t)}</span>' for h, t in x['causes'].items())
        out += (f'<div class="sm-fr" data-axe="{a}"{si(c, f"rang:{a}=1 & axe:{a}<75")}><span class="sm-fi">{icone(c, ICONE_AXE[a], 48, titre=x["nom"])}</span>'
                f'<p><span class="sm-fk">{E(o["frein_k"])}</span><b>{E(x["frein"])}</b><span data-garde="2">{causes} <span data-sinon>{E(x["sinon"])}</span></span></p></div>')
    out += (f'<div class="sm-fr" data-sinon><span class="sm-fi">{lune(c, 3, 48)}</span>'
            f'<p><span class="sm-fk">{E(o["frein_k"])}</span><b>{E(o["aucun_t"])}</b><span>{E(o["aucun_p"])}</span></p></div>')
    return f'<div class="sm-frein">{out}</div>'


def carte_html(c):
    o, E = c.o, c.E
    leg = ''.join(f'<li>{lune(c, v, 20)}{E(o["etats"][v])}</li>' for v in (3, 2, 1, 0))
    return (f'<div class="sm-carte"><p class="ot-r-t">{E(o["carte_t"])}</p><div class="sm-groupes" data-carte></div>'
            f'<ul class="sm-leg" aria-hidden="true">{leg}</ul></div>')


def fp_html(c):
    """Points forts (sommeil.js) et conseils : chaque conseil ne reste que s'il fait partie des trois premiers du classement."""
    o, E, H = c.o, c.E, c.o['habitudes']
    # pastille (parcours.js, data-echo) : sous le nom de l'habitude, la réponse donnée à sa question
    cs = ''.join(f'<li data-h="{h}"{si(c, f"rang:{h}<=7")} data-echo="1"><span><b>{E(H[h]["court"])}</b><span data-echo-ici></span>{c.R(H[h]["piste"])}</span></li>'
                 for h in QUESTIONS)
    return (f'<div class="sm-fp"><div class="sm-bloc sm-f"><p class="ot-r-t">{E(o["forts_t"])}</p><ul data-forts></ul></div>'
            f'<div class="sm-bloc sm-p"><p class="ot-r-t">{E(o["pistes_t"])}</p><ul data-conseils>{cs}'
            f'<li class="sm-vide" data-sinon>{E(o["vide_pistes"])}</li></ul></div></div>')


def soir_html(c):
    """Le premier pas du soir : celui du premier conseil (rang 5)."""
    o, E, H = c.o, c.E, c.o['habitudes']
    ps = ''.join(f'<p data-h="{h}"{si(c, f"rang:{h}=5")}><span>{E(H[h]["soir"])}</span></p>' for h in QUESTIONS)
    titre = img(c, 'croissant-de-lune-dore', 24, 48, 24, o['images']['croissant'], o['soir_t'])
    # 18-12 : puis la séance choisie pour ce soir (celle de cette habitude si elle est dans la liste, sinon la première)
    lien = lambda cles: '<a data-medis-lien' + (f' data-medis-cles="{E(",".join(cles))}"' if cles else '') + '></a>'
    cles = lambda h: sorted({y[1].lstrip('@') for x in SIGNES[h].values() for y in sq.suite(*x)})
    ms = ''.join(f'<p{si(c, f"rang:{h}=5")}>{c.R(o["soir_m"][h]).replace("{m}", lien(cles(h)))}</p>' for h in SOIR_M)
    ms = f'<div class="sm-soir-m" data-medis-un>{ms}<p data-sinon>{c.R(o["soir_m"]["lit"]).replace("{m}", lien([]))}</p></div>'
    return (f'<div class="sm-soir"><p class="sm-soir-t">{titre}<span>{E(o["soir_t"])}</span></p><div data-soir>{ps}'
            f'<p data-sinon><span class="sm-hi">{icone(c, "rituel", 46)}</span><span>{E(o["soir_vide"])}</span></p></div>{ms}</div>')


def note_html(c):
    o, E = c.o, c.E
    ic = icone(c, 'note', 40)
    return (f'<div class="sm-notes"><p class="sm-note sm-forte"{si(c, DIFFICILE)}>{ic}<span>{E(o["note_forte"])}</span></p>'
            f'<p class="sm-note" data-sinon>{ic}<span>{E(o["note"])}</span></p></div>')


def routine_html(c):
    """Tour 3 : « Ta routine de ce soir » : l'heure du coucher (et son rappel), Jacobson écran sombre, le body scan au lit."""
    o, E = c.o, c.E
    out = ''
    for k, ancre in ROUTINE:
        h = c.chemin(k) or PLAN.get(k, {}).get(c.lang)
        if not h: continue
        b, em = o['routine'][k]
        out += (f'<li><a href="{h}{ancre}" style="--acc-rgb:{ACC[k]}"><span class="sm-oi">{c.icone(k, taille=38, lang=c.lang)}</span>'
                f'<span><b>{E(b)}</b><em>{E(em)}</em></span></a></li>')
    return f'<p class="ot-r-t">{E(o["routine_t"])}</p><ol class="sm-rt">{out}</ol>' if out else ''


def outils_html(c):
    """Un outil par temps, pour les trois temps les plus bas (sommeil.js les range du plus bas au plus haut). Tour 3 : sans
    les outils de la routine ; le bloc disparaît quand aucun ne reste (data-si-bloc)."""
    o = c.o; out = ''
    for k, a, cond in OUTILS:
        if k in dict(ROUTINE): continue
        h = c.chemin(k) or PLAN.get(k, {}).get(c.lang)
        if not h: continue
        nom, ligne = o['outils'][k]
        out += (f'<li data-axe="{a}"{si(c, f"rang:{a}<=3" + (f" & {cond}" if cond else ""))}><a href="{h}{ANCRES.get(k, "")}" style="--acc-rgb:{ACC[k]}">'
                f'<span class="sm-oi">{c.icone(k, taille=38, lang=c.lang)}</span><span><b>{c.E(nom)}</b><em>{c.E(ligne)}</em></span></a></li>')
    return f'<div data-si-bloc><p class="ot-r-t">{c.E(o["outils_t"])}</p><ul class="sm-outils" data-outils>{out}</ul></div>' if out else ''


def titre_html(c, t):
    return re.sub(r'\*\*(.+?)\*\*', r'<em>\1</em>', c.E(t))


def resultat(c, k):
    o, E = c.o, c.E
    P = o['profils'][k]
    axes = f'<div class="sm-axes"><p class="ot-r-t">{E(o["axes_t"])}</p><div data-axes hidden></div></div>'
    extra = (f'<p class="ot-r-p">{c.R(P["texte"])}</p>' + jauge_html(c) + frein_html(c) + sq.liens_html(c, LIENS, o['liens_rep_t']) + axes
             + carte_html(c) + fp_html(c) + soir_html(c) + sq.bloc_html(c, o['seances_t'], o['seances_p'])
             + routine_html(c) + note_html(c) + '<div data-appris hidden></div>' + outils_html(c))
    return c.resultat(titre_html(c, P['titre']), '', (), (), None, app_texte=o['app'], extra=extra)


def widget(c):
    o = c.o
    html = c.parcours(o['intro_t'], o['intro_p'], o['commencer'], {k: resultat(c, k) for _, k in PALIERS}, o['meta'])
    ico = ''.join(icone(c, h, 48, cls='sm-qi', attrs=f' data-h="{h}"') for h in QUESTIONS)
    qd = f'<div class="sm-qd" aria-hidden="true"><span class="sm-qdisc">{ico}</span><span class="sm-ql"></span></div>'
    html = html.replace('data-ecran="intro">', 'data-ecran="intro">' + deco_html(), 1).replace('<fieldset>', qd + '<fieldset>', 1)
    # tour 3 : « Refaire dans deux semaines », que sommeil.js ajoute aux boutons de fin du résultat (un rendez-vous daté)
    rap = (f'<template data-sm-rap><button type="button" class="ot-btn2 sm-rap">{CLOCHE}{c.E(o["rap_b"])}</button>'
           '<p class="sm-rap-p" aria-live="polite"></p></template>')
    return '<div class="sm">' + html + sq.liste_html(c, REGLES, BASES) + rap + '</div>'


def apres(c):
    """18-12 : sous la carte, après le bilan et ses cinq séances : une méditation par sorte de soir, et les mondes (pour_dormir.py)."""
    return pd.html(c)


def donnees(c):
    o = c.o
    H = o['habitudes']
    qs = [{'id': q, 'q': H[q]['q'], 'court': H[q]['court'], 'axe': AXE[q], **({'savais': H[q]['savais']} if H[q].get('savais') else {}),
           'options': [{'t': t, 'v': 3 - i, 'ic': ICONES_OPTIONS[q][i]} for i, t in enumerate(H[q]['options'])]} for q in QUESTIONS]
    return {'parcours': {'mode': 'score', 'questions': qs, 'partage': o['partage'],
                         'axes': {a: {'nom': o['axes'][a]['nom']} for a in AXES},
                         'paliers': [{'max': hi, 'cle': k, 'nom': o['profils'][k]['nom']} for hi, k in PALIERS],
                         'icones': descriptions_icones(c),
                         'medis': sq.config(c, REGLES, BASES, vise=VISE, mix=MIX, exclus=EXCLUS_SEANCES)},
            'sommeil': {'habitudes': {q: {k: H[q][k] for k in ('court', 'fort')} for q in QUESTIONS},
                        'icones': {q: icone(c, q, 38) for q in QUESTIONS},
                        'lunes': [lune(c, v, 44, alt=o['etats'][v]) for v in range(4)],
                        'vide_forts': o['vide_forts'], 'priorite': PRIORITE},
            't': {**{k: o[k] for k in ('avant', 'auj', 'hier', 'jours', 'baisse', 'hausse', 'egal', 'pt', 'pts', 'voir_resultat', 'revoir',
                                       'rap_titre', 'rap_desc', 'rap_fichier', 'rap_ok')},
                  **libelles_savais(o)}}


def descriptions_icones(c):
    """alt et title des icônes de réponse (parcours.js les lit dans « icones ») : outil.icones du JSON de la langue, une
    courte description de l'objet peint. Une icône sans description arrête la construction."""
    D = c.o.get('icones') or {}
    out = {}
    for n in sorted({n for v in ICONES_OPTIONS.values() for n in v}):
        if not D.get(n): raise ValueError(f'icône sans description ({c.lang}) : {n}')
        out[n] = D[n]
    return out


def libelles_savais(o):
    """« Le savais-tu ? » et « Ce que tu as appris » : le JSON de l'outil peut remplacer les libellés communs (COMMUN)."""
    return {k: o[k] for k in ('savais_t', 'appris_t', 'appris_p') if o.get(k)}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}, pd.ld(c)]
