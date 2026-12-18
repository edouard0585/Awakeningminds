# -*- coding: utf-8 -*-
"""Test méditation (« Quelle méditation choisir ? », 11-12-2026) : quatorze questions courtes et une boussole ancienne en
laiton dont l'aiguille s'oriente à chaque réponse vers six familles de séances, tirées du catalogue de l'app.
Résultat : la famille qui te ressemble, pourquoi (tes réponses nommées), deux ou trois conseils sur mesure choisis selon
tes réponses (data-si, du plus important au moins important), le classement des trois premières familles, cinq séances
de l'app choisies selon ton temps, ton moment, ton expérience et tes réponses (comme le premier lancement de l'app :
séances ouvertes dès le départ, pas de séance avancée pour qui débute), un premier pas pour ce soir, ce que tu as appris
et trois outils du site choisis selon tes réponses.
Moteur : assets/outils/parcours.js (mode « profil », pourcent « accord ») ; boussole, première phrase du pourquoi, ligne et
choix des séances : assets/outils/test.js (window.MDO_PC). Textes : _tools/outils/test_<langue>.json (clé « outil »).
Images : assets/outils/test/ (cadran de laiton rendu à part, icônes peintes de l'app recadrées pour les médaillons).
Ce module installe aussi le contournement du nom « types » (voir _charge_types).
12-12 (tour 3) : en haut du résultat, « Tout de suite » : essayer l'outil du site le plus proche de ta famille (ESSAI) et
ton plan de 7 jours déjà réglé sur tes réponses (programme, adresse #pg-…) ; au retour sur la page, l'aiguille se pose
sur la famille de la dernière fois.
12-12 (demande d'Edouard : « en fin de différents quiz des méditations en lien avec le thème des quiz et les réponses données
[…] il faut que le bilan […] soit très qualitatif ») : les réponses qui ont fait pencher l'aiguille (test.js), « Ce que tes
réponses disent ensemble » (LIENS), « Ton premier pas » (PREMIER) et trois à cinq séances choisies par tes réponses
(REGLES, BASES ; seances_quiz.py), chacune avec sa phrase qui reprend ce que tu as répondu."""
import os, sys, math, re, json, importlib.util
import seances_quiz as sq

JS = ['commun', 'test', 'parcours']


def _charge_types():
    """Contournement (11-12) : « types » est aussi un module de Python, déjà chargé par outils.py (from types import
    SimpleNamespace) : importlib.import_module('types') rend ce module-là, jamais _tools/outils_ui/types.py. On charge
    le fichier sous un autre nom, et outils.ui('types') le rend. test.py est importé avant types (ordre de REG, liste()
    de la page d'ensemble) ; programme.py installe le même contournement. Sans effet si outils.py est corrigé un jour."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'types.py')
    if not os.path.exists(f): return
    for o in list(sys.modules.values()):
        u = getattr(o, 'ui', None)
        if not (callable(u) and getattr(o, 'page_outil', None) and getattr(o, 'REG', None)) or getattr(u, '_types_ok', False): continue

        def ui(cle, _ui=u):
            if cle != 'types': return _ui(cle)
            m = sys.modules.get('outils_ui_types')
            if m is None:
                try:
                    spec = importlib.util.spec_from_file_location('outils_ui_types', f)
                    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
                except Exception as e:
                    print(f'  ! outil types : {e}')
                    return None
                sys.modules['outils_ui_types'] = m
            return m
        ui._types_ok = True
        o.ui = ui


_charge_types()

# Les six familles, dans l'ordre de la boussole (souffle en haut, puis sens des aiguilles d'une montre, 60° chacune)
FAMILLES = ['souffle', 'corps', 'images', 'voyage', 'coeur', 'attention']
COUL = {'souffle': '120,192,232', 'corps': '236,172,118', 'images': '172,152,244', 'voyage': '214,140,222',
        'coeur': '242,140,162', 'attention': '122,208,170'}
# Questions (dans l'ordre) : id et points de chaque réponse par famille. Textes : outil.questions du JSON, même ordre.
# 11-12 : 7 → 14 questions (posture, esprit, ressenti, respiration, emotions, imagination, frein) ; équilibre vérifié
# par travail/test/simu.py (chaque famille gagne 14 à 19 % des tirages au hasard).
QUESTIONS = [
    ('but', [{'souffle': 3, 'corps': 1}, {'corps': 3, 'souffle': 1, 'images': 1}, {'attention': 3, 'souffle': 1},
             {'coeur': 3, 'attention': 1}, {'images': 3, 'voyage': 1}, {'voyage': 3, 'images': 1}]),
    ('niveau', [{'attention': 1, 'souffle': 1}, {'souffle': 1, 'corps': 1}, {'attention': 1, 'coeur': 1}, {'voyage': 1, 'images': 1}]),
    ('temps', [{'souffle': 1}, {'attention': 1, 'coeur': 1}, {'corps': 1, 'images': 1}, {'voyage': 1, 'images': 1}]),
    ('moment', [{'attention': 2, 'souffle': 1}, {'souffle': 2, 'images': 1}, {'coeur': 1, 'corps': 1, 'images': 1}, {'corps': 3},
                {'souffle': 2, 'coeur': 1}]),
    ('posture', [{'attention': 1, 'souffle': 1}, {'attention': 2, 'voyage': 1}, {'corps': 2, 'images': 1, 'voyage': 1},
                 {'attention': 1, 'corps': 1, 'images': 1}, {'souffle': 1, 'coeur': 1}]),
    ('esprit', [{'attention': 2}, {'coeur': 2, 'attention': 1}, {'souffle': 2, 'coeur': 2}, {'images': 2, 'voyage': 2},
                {'voyage': 2, 'attention': 1}]),
    ('ressenti', [{'corps': 3}, {'souffle': 2, 'corps': 1}, {'corps': 2, 'coeur': 1}, {'voyage': 1, 'attention': 1, 'images': 1},
                  {'corps': 2, 'attention': 1}]),
    ('respiration', [{'souffle': 3}, {'attention': 1, 'images': 1}, {'images': 2, 'corps': 1, 'coeur': 1}, {'souffle': 1, 'corps': 1}]),
    ('emotions', [{'voyage': 2, 'attention': 1}, {'souffle': 1, 'coeur': 1}, {'souffle': 2, 'corps': 1, 'coeur': 1}, {'coeur': 3},
                  {'coeur': 2, 'souffle': 1}]),
    ('imagination', [{'images': 3, 'voyage': 1}, {'attention': 1, 'images': 1, 'voyage': 1}, {'corps': 2, 'images': 1},
                     {'images': 1, 'voyage': 1, 'attention': 1}, {'attention': 2, 'corps': 1}]),
    ('aide', [{'images': 2, 'coeur': 1, 'corps': 1}, {'attention': 3}, {'souffle': 3}, {'corps': 3}, {'images': 3, 'voyage': 1}, {'coeur': 3}]),
    ('curiosite', [{'voyage': 3}, {'voyage': 1, 'images': 2}, {'attention': 1, 'coeur': 1, 'corps': 1}]),
    ('frein', [{'souffle': 1, 'attention': 1}, {'attention': 1, 'coeur': 1}, {'corps': 1}, {'souffle': 1, 'images': 1},
               {'voyage': 2, 'images': 1}, {}]),
    ('apres', [{'corps': 3}, {'attention': 3}, {'coeur': 3}, {'souffle': 2, 'corps': 1}, {'images': 3}, {'voyage': 3}]),
]
# 18-12 : une réponse écarte la famille qui la contredit (« suivre mon souffle me met mal à l'aise » ne mène jamais au
# souffle ; « j'imagine peu » jamais au voyage guidé ; « les voyages intérieurs, pas pour l'instant » jamais à l'exploration)
EXCLUS = [('o:respiration=2', 'souffle'), ('o:imagination=4', 'images'), ('o:curiosite=2', 'voyage')]
# Icônes peintes (assets/outils/icones/, présentation commune décrite dans parcours.js) : une par question (q-*, 11-12 soir)
# et, depuis le 12-12 (demande d'Edouard), une par réponse (r-*, choisie pour son sens ; échelles en séries graduées :
# lunes pour la durée et l'intérêt, pousse → arbre pour l'expérience). Table et planches de relecture :
# ~/Documents/outils-meditadream-0812/travail/quiz-icones-reponses/ (table.md).
ICONES = {'but': 'q-porte-ouverte', 'niveau': 'q-meditant', 'temps': 'q-sablier', 'moment': 'q-clochette', 'posture': 'q-coussin-zafu',
          'esprit': 'q-buste-serein', 'ressenti': 'q-etirement', 'respiration': 'q-souffle-profil', 'emotions': 'q-mains-sur-coeur',
          'imagination': 'q-globe-mer-couchant', 'aide': 'q-mains-feuille-envol', 'curiosite': 'q-livre-escalier-nuit',
          'frein': 'q-pousse-sur-rocher', 'apres': 'q-lotus-cristal-lumineux'}
ICONES_OPTIONS = {
    'but': ['r-galets', 'r-lune-sur-nuage', 'r-bougie-etoilee', 'r-lotus-coupe-eau', 'r-montgolfiere-lotus',
            'r-etoile-sur-lotus'],
    'niveau': ['r-pousse-debut', 'r-boule-de-mousse', 'r-pousse-sur-rocher', 'r-arbre'],
    'temps': ['r-lune-2', 'r-lune-3', 'r-lune-5', 'r-lune-7'],
    'moment': ['r-moineau-cerisier', 'r-theiere', 'r-lanterne-papier', 'r-fenetre-pleine-lune', 'r-vague-rocher'],
    'posture': ['r-homme-sur-un-banc', 'r-femme-coussin-bleu', 'r-corps-allonge', 'r-marcheur', 'r-sac-de-voyage'],
    'esprit': ['r-singe-medite', 'r-tourbillon-eau', 'r-carpe-qui-saute', 'r-papillon-lotus', 'r-cygne'],
    'ressenti': ['r-noeud-sans-fin', 'r-libellule', 'r-petite-bougie', 'r-fleur-magnolia', 'r-plume-blanche'],
    'respiration': ['r-mains-sur-coeur', 'r-ruisseau', 'r-faon-lotus', 'r-tortue'],
    'emotions': ['r-medaillon-montagne', 'r-globe-brume', 'r-vague-rocher', 'r-lion-de-pierre', 'r-feuille-goutte'],
    'imagination': ['r-oeil-amulette', 'r-coquillage-nacre', 'r-empreintes-bouddha', 'r-cone-encens',
                    'r-bol-cristal-blanc'],
    'aide': ['r-lanterne-allumee', 'r-enso', 'r-souffle-profil', 'r-main-effleure-lotus', 'r-carte-pleine-lune',
             'r-colombe'],
    'curiosite': ['r-lune-7', 'r-lune-3', 'r-lune-0'],
    'frein': ['r-sablier', 'r-labyrinthe', 'r-chat-endormi', 'r-escalier-lanternes', 'r-libellule', 'r-sandales'],
    'apres': ['r-corps-allonge', 'r-cristal', 'r-coeur-quartz', 'r-souffle-profil', 'r-papillon-lotus', 'r-aurore-boreale'],
}

NIVEAUX = [0, 1, 1, 2]      # 0 = première fois, 1 = quelques fois ou reprise, 2 = habitude
# Séances de fin de quiz (12-12 ; 18-12 : le temps choisi compte, demande du coordinateur ; seances_quiz.py). Réponse →
# séances, de la plus importante à la moins importante ; pour chaque réponse, des séances courtes, moyennes et longues : la page
# prend celles du temps choisi (sq.PLAGES : 5, 10, 20, 30 minutes et plus). « id=clé » : phrase écrite pour cette séance
# (outil.medis) ; « id » seul : la réponse (le début de la phrase « clé ») et ce que fait la séance ; « + » : séance de sommeil.
REGLES = sq.regles([
    ('o:but=1', 'dormir', 'corpsc03=dormir+ 4minut05 corps04 lieux02 appren01 lieux04 corps05 cons02 tradi10 reves02=dormir_voyage+ guides01 visual07'),
    ('o:respiration=2', 'souffle_gene_bol', 'visual04=souffle_gene_bol appren04=souffle_gene_yeux 4minut04 appren06 visual03 appren07 tradi05 '
                                            'miniav01=gene_train guides01=gene_visages visual07 chi04'),
    ('o:emotions=4', 'chagrin_accueil', 'croiss01=chagrin_accueil 4minut08=chagrin_court savoir02 cons06 guides01 guides03 ombre02 buddhi05'),
    ('o:emotions=3', 'severe_paix', 'cons06=severe_paix croiss02=severe_amour ombre04=severe_pardon ombre08 buddhi02 guides03 ombre05 corpsc02'),
    # « jamais médité » : seulement des séances qui apprennent à méditer
    ('o:niveau=0 & o:frein=1', 'premiere_peur', 'appren08=premiere_peur appren02 appren01 appren05 appren06 appren07 learnFirstSilence'),
    ('o:niveau=0 & !o:frein=1', 'premiere', 'appren08=premiere appren02 appren06 appren01 appren05 appren07 appren04 learnFirstSilence'),
    ('o:moment=3 & !o:but=1 & !o:frein=2', 'lit', 'corpsc03=lit+ corps04 lieux02 corps05 tradi10 4minut05 reves02+ visual07 guides01'),
    ('o:esprit=1', 'ressasse_epee', 'buddhi03=ressasse_epee appren05=ressasse_trains 4minut04 tradi02 tradi10 tradi01 appren04 guides05 chi02 consci06 consci03'),
    ('o:esprit=2', 'emballe_objet', '4minut04=emballe_objet corps07=emballe_sens 4minut01 appren04 corps04 guides05 visual03 shaman03 lieux01 consci03'),
    ('o:but=0', 'calmer_refuge', '4minut01=calmer_refuge 4minut05=calmer_corps corps07 corps04 lieux04 corps01 corps05 lieux02 guides05 shaman03 consci03'),
    ('o:but=2', 'concentration', 'tradi02=concentration appren02=concentration_souffle appren04=concentration_yeux visual03 visual04 visual02 4minut03 chi02 corpsc04 visual07'),
    ('o:but=3', 'emotions_accueil', 'croiss01=emotions_accueil appren03=emotions_couches tradi01 cons06 tradi03 savoir02 buddhi02 guides03 ombre02 guides01'),
    ('o:but=4', 'evader_planete', 'miniav02=evader_planete lieux02=evader_pagode 4minut02 lieux04 lieux05 lieux06 lieux03 miniav01 4minut01 visual06 visual05 miniav04 miniav03'),
    ('o:but=5 & o:niveau=3', 'explorer_avance', 'cosmiq01=explorer_avance 3emeoe03 3emeoe02 trance07 astr08 microd01 consci05 consci04 savoir01 reves01 corps03 tradi06'),
    ('o:but=5 & !o:niveau=3', 'explorer_reve', 'consci05=explorer_reve guides04=explorer_guide corps03 consci04 savoir01 tradi06 shaman02 lieux05 consci01 reves01'),
    ('o:frein=1 & !o:niveau=0', 'peur', 'appren08=peur appren02 ombre08 tradi06 ombre01 appren01 4minut03 corps02 croiss02 corpsc02'),
    ('o:emotions=2', 'stress_detente', '4minut05=stress_detente 4minut01=stress_refuge corps04 corps01 lieux04 corps05 lieux02 corps02 guides05 shaman03 chi02 consci03'),
    ('o:ressenti=0', 'nuque_detente', '4minut05=nuque_detente appren01=nuque_balayage corps02 corps04 tradi07 corps05 chi02 chi04'),
    ('o:posture=3', 'marche', 'tradi05=marche~ chi04=marche_danse~ corps03 miniav04 shaman01'),
    ('o:ressenti=1 & !o:posture=3', 'immobile_marche', 'tradi05=immobile_marche~ chi04=immobile_danse~ appren06 corps03=double_marche chi01 miniav04'),
    ('o:ressenti=2 & !o:but=1 & !o:moment=3', 'energie_mains', 'chi01=energie_mains chi02=energie_circulation corps04 4minut10 chi03 chi04'),
    ('o:ressenti=4', 'corps_absent', 'appren01=corps_absent chi01=corps_absent_mains tradi07 4minut05 corps01 tradi01 visual03 chi02 corpsc01 chakra01'),
    ('o:esprit=0', 'saute_souffle', 'appren02=saute_souffle appren05=saute_trains tradi02 4minut03 appren04 visual04 visual02 chi02 corpsc04 visual07 4minut04'),
    ('o:esprit=3', 'images_deja', 'visual02 4minut02 lieux06 consci05 miniav02 savoir01 miniav01 lieux05 visual06 visual05'),
    ('o:esprit=4', 'pose_vite', 'tradi02 learnFirstSilence tradi06 lieux01 consci06 corpsc04 lieux03'),
    ('o:curiosite=0 & o:niveau=3', 'voyages_avance', 'trance07=voyages_avance microd01 astr08 trance02 trance03 3emeoe04 corps03 shaman03 savoir01 shaman02'),
    ('o:curiosite=0 & !o:niveau=3', 'voyages_guide', 'guides04=voyages_guide shaman03=voyages_cercle corps03 lieux05 consci04 savoir01 shaman02 consci01 shaman04 4minut02'),
    ('o:aide=5', 'mots_sourire', 'tradi07=mots_sourire ombre01=mots_quatre cons06 croiss02 guides01 savoir02 guides03'),
    ('o:aide=1', 'silence', 'learnFirstSilence=silence tradi06=silence_question lieux06 lieux03 lieux01 consci06 chi03'),
    ('o:aide=4', 'images_glace', 'lieux06=images_glace visual02=images_papillon 4minut02 4minut01 lieux05 lieux07 miniav01 shaman02 visual05 visual06 miniav04'),
    ('o:aide=3', 'sensations_eau', 'corps05=sensations_eau visual03=sensations_cle 4minut05 appren06 tradi01 chi01 chi02 corps04 corpsc01 chi04'),
    ('o:aide=2 & !o:respiration=2', 'souffle_corps', 'corps01=souffle_corps appren02=souffle_fil tradi03=souffle_tonglen corps04 corps02 chi02'),
    ('o:aide=0', 'voix', 'guides05 lieux02 lieux04 4minut02 4minut01 corps05 miniav01 guides04 shaman02'),
    ('o:frein=4', 'ennui_planete', 'miniav02=ennui_planete visual02=ennui_papillon 4minut02 lieux06 appren06 miniav01 shaman02 visual06 miniav04 miniav03'),
    ('o:frein=3', 'tenir', '4minut10=tenir croiss09 buddhi06 4minut09 croiss07 consci07'),
    ('o:frein=2 & !o:but=1', 'peur_endormir', 'appren04 4minut04 appren06 tradi05 visual03 appren07 chi04 chi03'),
    ('o:frein=0 & o:temps=0,1', 'manque_temps', '4minut05 4minut03 4minut01 tradi02 learnFirstSilence 4minut02'),
    ('o:respiration=0', 'souffle_court', 'corps01=souffle_court 4minut05 corps04 corps02 chi02'),
    ('o:respiration=1', 'souffle_ignore', 'appren02 learnFirstSilence=ignore_air tradi02=ignore_nez corps01 corps02 corps04 chi02'),
    ('o:emotions=1', 'meteo_couches', 'appren03=meteo_couches croiss01=meteo_accueil tradi01 buddhi02 corpsc01'),
    ('o:niveau=2', 'reprise', 'appren02=reprise appren08 tradi02 appren04 appren05 appren07 chi02'),
    ('o:moment=4', 'tension_monte', '4minut04 4minut05 corps07 4minut01 corps01 corps04 corps05 shaman03 guides05'),
    ('o:moment=2', 'fin_journee', 'tradi10 croiss03 guides01 lieux02 4minut03 corps05 lieux07'),
    ('o:moment=0', 'reveil', 'lieux05 corps04 chi01 4minut03 lieux03 chi02 chi04 chi03 consci07'),
    ('o:moment=1', 'pause_jour', 'appren06 appren04 4minut01 4minut05 lieux04 visual03 tradi05'),
    ('o:curiosite=1', 'curieux', 'lieux05 corps03 miniav02 guides04 miniav01 guides05 savoir01 visual06 4minut02'),
    ('o:apres=5', 'lien_guides', 'guides01=lien_guides tradi04 lieux01 shaman02 cons06 guides02 buddhi01'),
    ('o:apres=2', 'coeur_souffle', 'tradi03=coeur_souffle croiss04=coeur_ouvert cons06 4minut03 guides01 savoir02 guides03 croiss03'),
    ('o:apres=1', 'esprit_clair', 'tradi02=esprit_clair appren04 appren02 visual04 appren05 chi02 learnFirstSilence consci06 corpsc04'),
    ('o:apres=3 & !o:respiration=2', 'souffle_ample', 'corps04=souffle_ample corps01 corps02 chi02'),
    ('o:apres=0', 'corps_leger', 'corps05=corps_leger 4minut05 corps04 tradi07 corps03 chi04'),
    ('o:apres=4', 'imagination_reveillee', 'visual02=imagination_reveillee 4minut02 lieux06 lieux05 miniav02 miniav01 consci05 visual06 visual05 miniav04 miniav03'),
    ('o:imagination=1', 'plage_vagues', 'lieux04=plage_vagues visual04=plage_bol corps05'),
    ('o:imagination=0', 'plage_lumiere', 'lieux05=plage_lumiere corps04 corps03 lieux07 lieux06 guides03 visual07'),
    ('o:imagination=2', 'plage_sable', 'visual03=plage_sable chi01 tradi01 tradi05 chi04'),
    ('o:imagination=3', 'plage_sel', 'appren07=plage_sel tradi05=plage_foret lieux04 appren06 miniav04'),
    ('o:posture=4', 'partout_refuge', '4minut01=partout_refuge appren04=partout_yeux 4minut04 4minut03 appren07 visual03'),
    ('o:posture=2', 'allonge', 'appren01 4minut05 corps05 corps04 corps01 consci02 chakra01 visual07'),
    ('o:respiration=3', 'souffle_calme', 'tradi02 learnFirstSilence corps01 lieux01 consci06'),
    ('o:niveau=0', 'court_debut', '4minut01 4minut05 4minut03 cons06'),
    # en réserve : le temps choisi, quand les autres réponses n'ont pas assez de séances de cette durée
    ('o:temps=0', 'court_refuge', '4minut01=court_refuge 4minut02=court_souvenir 4minut05=court_corps 4minut03=court_gratitude'),
    ('o:temps=0 & !o:niveau=0', 'court_suffit', '4minut05 4minut03 4minut02 4minut01 cons06'),
    ('o:temps=1', 'temps_10', 'lieux04 appren04 corps03 appren06 corps04 croiss03'),
    ('o:temps=2', 'temps_20', 'lieux02 corps05 chi01 visual03 guides05'),
    ('o:temps=3', 'temps_30', 'guides01 chi02 miniav01 savoir01 shaman03 savoir02 shaman02 chakra01'),
])
# Les séances de chaque direction de la boussole, courtes et longues : l'une d'elles ouvre la liste, ou la suit
BASES = sq.bases({
    'souffle': ('souffle_1', 'corps01=souffle_1 appren02=souffle_2 corps04=souffle_3 tradi02=souffle_5 learnFirstSilence=souffle_7 tradi03=souffle_6 corps02 chi02'),
    'corps': ('corps_1', 'corps05=corps_1 appren01=corps_2 4minut05 corps04 corps02 tradi07 corps01 chi01 chi02 chi04 chakra01 corpsc01'),
    'images': ('images_1', 'lieux04=images_1 lieux06=images_2 miniav02=images_3 4minut02 4minut01 visual02 lieux05 lieux02 miniav01 lieux07 visual06 visual05 visual07 miniav04 miniav03'),
    'voyage': ('voyage_1', 'consci04=voyage_1 consci05=voyage_2 guides04=voyage_3 tradi06 corps03 lieux05 savoir01 shaman03 shaman02 guides05 consci01 shaman04 shaman01 reves01 guides02'),
    'coeur': ('coeur_1', 'cons06=coeur_1 croiss03=coeur_2 ombre01=coeur_3 4minut03 tradi03 tradi04 croiss04 croiss02 guides01 savoir02 guides03 buddhi02'),
    'attention': ('attention_1', 'tradi02=attention_1 appren05=attention_2 appren04=attention_3 learnFirstSilence tradi01 appren02 appren06 visual03 visual04 appren07 chi02 consci06 corpsc04'),
})
# Une réponse écarte des séances : pas de souffle pour qui le suivre gêne, pas de séance de sommeil pour qui craint de
# s'endormir, pas de voyage intérieur pour qui n'en veut pas, pas de décor à construire pour qui imagine peu. '@lit' : au lit
# pour mieux dormir, seulement les séances calmes (sq.CALMES), et une seule qui réveille, « dans la journée » (marque « ~ »).
EXCLUS_SEANCES = [
    ('o:but=1 & o:moment=3', '@lit'),
    ('o:respiration=2', 'corps01 corps02 corps04 appren02 appren08 ombre01 tradi02 tradi03 learnFirstSilence chi02 consci02'),
    ('o:frein=2 & !o:but=1', 'corpsc03 reves02 consci02'),
    ('o:curiosite=2', 'guides02 guides03 guides04 guides05 savoir01 savoir02 shaman01 shaman02 shaman03 shaman04 consci01 consci03 consci04 '
                      'consci05 consci07 trance02 trance03 trance07 3emeoe02 3emeoe03 3emeoe04 cosmiq01 reves01 microd01 astr08 corps03'),
    ('o:imagination=4', 'visual02 visual05 visual06 visual07 miniav02 miniav03 miniav04 consci05 3emeoe02 3emeoe03 lieux07'),
    ('o:ressenti=1 | o:frein=4', 'chi03 learnFirstSilence'),
    ('o:niveau=3', 'appren08 learnFirstSilence'),   # les « premières » séances, pas pour une habitude
    ('o:moment=0,1 & !o:but=1', 'tradi10 croiss03'),   # le bilan de la journée : pas au réveil ni à la pause de midi
    ('o:moment=3 & !o:posture=3 & !o:ressenti=1', 'tradi05 chi03 chi04 shaman01'),   # au lit : ni debout, ni en marche
]
# « Ce que tes réponses disent ensemble » : deux réponses reliées par phrase (outil.liens_rep), deux phrases au plus
LIENS = [
    ('o:emotions=4 & o:esprit=1', 'chagrin_ressasse'), ('o:esprit=1 & o:emotions=3', 'ressasse_severe'),
    ('o:emotions=3 & o:frein=1', 'severe_peur'), ('o:respiration=2 & o:frein=1', 'gene_peur'),
    ('o:emotions=2 & o:esprit=2', 'stress_emballe'), ('o:ressenti=0 & o:respiration=0', 'nuque_souffle'),
    ('o:esprit=2 & o:respiration=0', 'emballe_souffle'), ('o:emotions=2 & o:moment=4', 'stress_tension'),
    ('o:but=1 & o:esprit=1,2', 'dormir_pensees'), ('o:but=2 & o:emotions=3', 'concentration_severe'),
    ('o:esprit=0 & o:frein=1', 'saute_peur'), ('o:emotions=1 & o:esprit=0', 'meteo_saute'),
    ('o:ressenti=1 & o:frein=4', 'immobile_ennui'), ('o:moment=3 & o:frein=2 & !o:but=1', 'lit_endormir'),
    ('o:ressenti=2 & o:moment=3', 'energie_lit'), ('o:frein=3 & o:temps=2,3', 'tenir_long'),
    ('o:curiosite=0 & o:niveau=0', 'voyages_premiere'), ('o:aide=1 & o:niveau=0', 'silence_premiere'),
    ('o:imagination=1 & o:aide=2 & !o:respiration=2', 'vagues_souffle'), ('o:imagination=0 & o:esprit=3', 'images_reveries'),
    ('o:ressenti=4 & o:aide=3', 'corps_sensations'), ('o:temps=0 & o:moment=1', 'pause_courte'),
]
# « Ton premier pas » : le moment choisi, et la première séance de la liste ({m}) ; pour mieux dormir, le soir au lit avec
# une séance de sommeil, quel que soit le moment choisi
COURTES = 'tension_monte,calmer_refuge,calmer_corps,stress_detente,stress_refuge,emballe_objet,emballe_sens,chagrin_court,court_debut'
PREMIER = [('o:but=1', 'lit', 'dormir,dormir_voyage'), ('o:moment=4', 'tension', COURTES), ('o:moment=3 & o:frein=2', 'lit_assis'),
           ('o:moment=3', 'lit', 'lit'), ('o:moment=0 & !o:niveau=0', 'reveil', 'reveil'), ('o:moment=1 & !o:niveau=0', 'pause', 'pause_jour'),
           ('o:moment=2 & !o:niveau=0', 'soir', 'fin_journee'), ('o:moment=0', 'reveil'), ('o:moment=1', 'pause'), ('o:moment=2', 'soir')]
# Conseils sur mesure : clé du texte (outil.conseils du JSON) → condition data-si (« !o:x=1 » plutôt que « o:x!=1 » : vrai
# aussi quand la question manque, pour « Revoir » un résultat de l'ancienne version à 7 questions). Le bilan en garde trois, dans l'ordre
# URGENTS + DEBUT + PREMIERS[famille] + ORDRE ; sans aucun conseil, le repli de la famille (familles[k].conseil).
CONSEILS = {
    'souffle_gene': 'o:respiration=2',
    'chagrin': 'o:emotions=4',
    'severe': 'o:emotions=3',
    'premiere': 'o:niveau=0 & o:temps=0,1',
    'debut_long': 'o:niveau=0 & o:temps=2,3',
    'reprise': 'o:niveau=2 & o:temps=0,1',
    'reprise_long': 'o:niveau=2 & o:temps=2,3',
    'avance': 'o:niveau=3 & o:curiosite=0',
    'temps_court': 'o:temps=0 | o:frein=0',
    'stress': 'o:emotions=2 & !o:respiration=2 | o:moment=4 & !o:respiration=2',
    'stress_sol': 'o:emotions=2 & o:respiration=2 | o:moment=4 & o:respiration=2',   # sans le souffle, pour qui il gêne
    'souffle_haut': 'o:respiration=0',
    'esprit_saute': 'o:esprit=0 & !o:respiration=2',
    'esprit_saute_sons': 'o:esprit=0 & o:respiration=2',
    'esprit_ressasse': 'o:esprit=1 & !o:respiration=2',
    'esprit_ressasse_sons': 'o:esprit=1 & o:respiration=2',
    'tension': 'o:ressenti=0',
    'bouge': 'o:ressenti=1 & !o:posture=3',
    'energie': 'o:ressenti=2 & !o:frein=2',
    'corps_absent': 'o:ressenti=4',
    'images_peu': 'o:imagination=4',
    'images_sons': 'o:imagination=1',
    'images_vives': 'o:imagination=0',
    'posture_dos': 'o:posture=2 & !o:frein=2',
    'posture_marche': 'o:posture=3',
    'posture_partout': 'o:posture=4 & !o:temps=0 & !o:frein=0',
    'peur': 'o:frein=1',
    'sommeil_ok': 'o:frein=2 & o:but=1',
    'endormir': 'o:frein=2 & !o:but=1',
    'tenir': 'o:frein=3',
    'ennui': 'o:frein=4 & !o:ressenti=1',
    'reveil': 'o:moment=0',
    'lit': 'o:moment=3 & !o:frein=2',
}
URGENTS = ['souffle_gene', 'chagrin', 'severe']
# même conseil, sans le souffle : juste après le premier (une seule des deux conditions est vraie)
SANS_SOUFFLE = {'stress': 'stress_sol', 'esprit_saute': 'esprit_saute_sons', 'esprit_ressasse': 'esprit_ressasse_sons'}
DEBUT = ['premiere', 'debut_long', 'reprise', 'reprise_long']
PREMIERS = {
    'souffle': ['stress', 'souffle_haut', 'temps_court', 'posture_partout', 'esprit_saute', 'reveil'],
    'corps': ['tension', 'sommeil_ok', 'lit', 'endormir', 'corps_absent', 'posture_dos', 'bouge', 'energie'],
    'images': ['images_peu', 'images_vives', 'images_sons', 'posture_dos', 'ennui', 'lit'],
    'voyage': ['avance', 'images_peu', 'images_vives', 'ennui', 'posture_dos'],
    'coeur': ['esprit_ressasse', 'stress', 'peur', 'tenir'],
    'attention': ['esprit_saute', 'esprit_ressasse', 'posture_marche', 'reveil', 'peur', 'temps_court'],
}
ORDRE = ['avance', 'temps_court', 'stress', 'tension', 'esprit_saute', 'esprit_ressasse', 'souffle_haut', 'images_peu', 'corps_absent',
         'sommeil_ok', 'endormir', 'peur', 'tenir', 'energie', 'bouge', 'ennui', 'posture_dos', 'posture_marche', 'posture_partout',
         'images_sons', 'images_vives', 'reveil', 'lit']
# Outils du site : d'abord ceux qu'une réponse appelle (dans cet ordre), puis ceux de la famille ; trois au total.
OUTILS_SI = [
    ('stress', 'o:emotions=2 | o:moment=4'),
    ('sommeil', 'o:but=1 | o:frein=2'),
    ('jacobson', 'o:ressenti=0'),
    ('bodyscan', 'o:ressenti=4 | o:imagination=2'),
    ('respiration', 'o:respiration=0'),
    ('humeur', 'o:emotions=1,4'),
    ('sons', 'o:imagination=1'),
    ('minuteur', 'o:aide=1 | o:niveau=3'),
    ('defi21', 'o:frein=3'),
    ('programme', 'o:niveau=0,2'),
    ('mandala', 'o:imagination=0'),
    ('types', 'o:curiosite=0'),
]
# 12-12 (tour 3) : l'outil de « Essayer maintenant » et le programme (« Ton plan 7 jours ») ne reviennent pas dans cette
# liste ; chaque famille garde trois outils à elle.
OUTILS_F = {'souffle': ['respiration', 'stress', 'humeur'], 'corps': ['jacobson', 'sons', 'sommeil'],
            'images': ['mandala', 'symboles', 'bodyscan'], 'voyage': ['types', 'symboles', 'quizchakras'],
            'coeur': ['sphere', 'types', 'stress', 'symboles'], 'attention': ['chrono', 'respiration', 'defi21', 'types']}
SOUFFLE_O = 'sphere', 'respiration'   # jamais proposés à qui suivre son souffle met mal à l'aise
# « Essayer maintenant » : l'outil du site le plus proche de chaque famille, réglé par l'adresse quand il le permet (sphère
# 4-6, sons de l'aube, minuteur de 5 minutes). Dans l'app, seule une ancre [\w-]{1,40} passe (src/lib/outilsSite.ts) :
# le mélange des sons y est perdu, les sons s'ouvrent quand même.
ESSAI = {'souffle': ('sphere', '#46'), 'corps': ('bodyscan', ''), 'images': ('sons', '#oiseaux=55,riviere=35'),
         'voyage': ('mandala', ''), 'coeur': ('humeur', ''), 'attention': ('minuteur', '#5')}
# « Ton plan 7 jours » : réponses du test → choix du programme (assets/outils/programme.js, adresse #pg-o-m-n-mo-hhmm ;
# « #pg- » plutôt que « #pg= » : l'app ne laisse passer que [\w-]). Temps et expérience : sq.PLAGES et NIVEAUX ci-dessus. Pour mieux
# dormir, le moment est toujours « au coucher » (test.js).
PLAN_O = ['stress', 'sommeil', 'concentration', 'emotions', 'explorer', 'explorer']   # but (« Me calmer vite » : stress)
PLAN_MO = ['matin', 'midi', 'soir', 'coucher', 'midi']                                 # moment (« Dès que la tension monte » : le midi)
PLAN_H = {'matin': '0730', 'midi': '1230', 'soir': '1900', 'coucher': '2230'}         # les heures de programme.py (MOMENTS)
DOSSIER = {'fr': 'outils', 'en': 'tools', 'es': 'herramientas'}
PLAN = {'minuteur': ('minuteur-en-ligne', 'meditation-timer-online', 'temporizador-online'),
        'chrono': ('chronometre-en-ligne', 'online-stopwatch', 'cronometro-online'),
        'sons': ('bruit-blanc-sons-relaxants', 'white-noise-nature-sounds', 'ruido-blanco-sonidos-relajantes'),
        'sphere': ('inspirer-expirer', 'breathing-bubble', 'inhala-exhala'),
        'mandala': ('mandala-anime', 'mandala-meditation', 'mandala-animado'),
        'types': ('quel-type-de-meditation', 'meditation-styles-quiz', 'que-tipo-de-meditacion-me-conviene'),
        'programme': ('programme-de-meditation', 'meditation-program', 'programa-de-meditacion'),
        'quizchakras': ('quiz-chakras', 'chakra-quiz', 'test-chakras'),
        'symboles': ('symboles-spirituels', 'spiritual-symbols', 'simbolos-budistas'),
        'stress': ('test-de-stress', 'stress-level-test', 'test-de-estres'),
        'humeur': ('meteo-des-emotions', 'mood-check-in', 'como-me-siento-hoy'),
        'jacobson': ('relaxation-musculaire-progressive', 'progressive-muscle-relaxation', 'relajacion-muscular-progresiva'),
        'bodyscan': ('body-scan-guide', 'guided-body-scan', 'body-scan-guiado'),
        'sommeil': ('test-sommeil', 'sleep-quiz', 'test-del-sueno'),
        'defi21': ('defi-21-jours', '21-day-challenge', 'reto-21-dias')}

# Images (assets/outils/test/) : cadran de laiton (rendu procédural), icônes peintes de l'app dans les médaillons
IMG = '/assets/outils/test/'
CADRAN = 'boussole-ancienne-laiton'
MEDAILLONS = {'souffle': 'medaillon-plume-galet', 'corps': 'medaillon-chat-coussin', 'images': 'medaillon-portail-etoile',
              'voyage': 'medaillon-fiole-galaxie', 'coeur': 'medaillon-coeur-quartz', 'attention': 'medaillon-lampe-doree'}
LANTERNE = 'lanterne-doree-lune'
RAYON_MD = 102          # centre des médaillons (unités du cadran : 300 de diamètre)
CREUX = 19.4            # rayon du creux d'un médaillon
# étincelles sur l'émail (positions libres, hors médaillons et rose ; relatives au centre)
SCINT = [(98.0, -21.2), (-55.3, -15.6), (-20.9, -67.1), (24.5, 80.9), (55.0, -56.7), (-109.4, 22.2), (-30.4, 92.7),
         (40.7, -93.0), (-65.2, -88.2), (61.5, 92.9), (-53.6, -59.5)]

CSS = """
.te{position:relative}
.te .ot-pc{max-width:none;margin:0}
.te-bo{position:relative;display:flex;flex-direction:column;align-items:center;margin:0 auto}
.te-b{position:relative;width:min(100%,330px);aspect-ratio:1;transition:width .5s ease}
.te-b::before{content:"";position:absolute;inset:-17%;border-radius:50%;pointer-events:none;
 background:radial-gradient(closest-side,rgba(255,206,128,.3),rgba(var(--acc-rgb),.1) 58%,rgba(12,10,26,0));animation:te-halo 8s ease-in-out infinite}
@keyframes te-halo{0%,100%{opacity:.6;transform:scale(.95)}50%{opacity:1;transform:scale(1.04)}}
.te .te-b img.te-cadran{position:absolute;inset:0;display:block;width:100%;height:100%;max-width:none;margin:0;padding:0;border:0;border-radius:50%;
 background:none;filter:drop-shadow(0 22px 26px rgba(0,0,0,.55)) drop-shadow(0 4px 6px rgba(0,0,0,.4))}
.te-md{position:absolute;width:12.94%;aspect-ratio:1;border-radius:50%;transform:translate(-50%,-50%) scale(var(--s,1));
 transition:transform .9s cubic-bezier(.3,1.45,.5,1),opacity .6s}
.te .te-md img{position:relative;z-index:1;display:block;width:100%;height:100%;max-width:none;margin:0;padding:0;border:0;border-radius:0;
 background:none;filter:drop-shadow(0 2px 3px rgba(0,0,0,.55))}
.te-md::before{content:"";position:absolute;inset:-62%;border-radius:50%;opacity:0;transition:opacity .6s;
 background:radial-gradient(closest-side,rgba(var(--c),.62),rgba(var(--c),.18) 55%,rgba(var(--c),0))}
.te-md::after{content:"";position:absolute;inset:-10%;border-radius:50%;transition:box-shadow .6s;
 box-shadow:0 0 0 1.6px rgba(var(--c),0),0 0 12px 1px rgba(var(--c),0)}
.te-md.on::before{opacity:1}
.te-md.on::after{box-shadow:0 0 0 1.6px rgba(var(--c),.95),0 0 14px 2px rgba(var(--c),.6)}
.te[data-etat=res] .te-md{--s:var(--k,1)}
.te[data-etat=res] .te-md:not(.on){opacity:.62}
.te-sv{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none}
.te-ai,.te-ai2{transform-origin:150px 150px}
.te-sc path{fill:#fff7e0;transform-box:fill-box;transform-origin:center;opacity:.2;animation:te-scint 6s ease-in-out infinite}
@keyframes te-scint{0%,100%{opacity:.12;transform:scale(.55)}50%{opacity:.95;transform:scale(1.1)}}
.te-eclat{animation:te-eclat 7s ease-in-out infinite}
@keyframes te-eclat{0%,100%{opacity:.5}50%{opacity:1}}
/* accueil : l'aiguille cherche, chaque médaillon s'allume quand elle passe */
.te[data-etat=intro] .te-ai2{animation:te-cherche 12s linear infinite}
@keyframes te-cherche{to{transform:rotate(360deg)}}
.te[data-etat=intro] .te-md::before{animation:te-phare 12s linear infinite}
.te[data-etat=intro] .te-md:nth-of-type(2)::before{animation-delay:2s}.te[data-etat=intro] .te-md:nth-of-type(3)::before{animation-delay:4s}
.te[data-etat=intro] .te-md:nth-of-type(4)::before{animation-delay:6s}.te[data-etat=intro] .te-md:nth-of-type(5)::before{animation-delay:8s}
.te[data-etat=intro] .te-md:nth-of-type(6)::before{animation-delay:10s}
@keyframes te-phare{0%{opacity:1}14%{opacity:0}92%{opacity:0}100%{opacity:1}}
/* questions : l'aiguille frémit doucement */
.te[data-etat=q] .te-ai2{animation:te-vibre 2.8s ease-in-out infinite}
@keyframes te-vibre{0%,100%{transform:rotate(0)}25%{transform:rotate(2.2deg)}75%{transform:rotate(-2.2deg)}}
.te-md.on::before{animation:te-pouls 2.6s ease-in-out infinite}
@keyframes te-pouls{0%,100%{opacity:.62}50%{opacity:1}}
.te-cap{margin:14px 0 0;text-align:center;min-height:3.2em}
.te[data-etat=res] .te-cap{display:none}
.te-cap-k{display:block;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.te-cap-n{display:block;margin-top:6px;font:600 clamp(22px,2.6vw,27px)/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.te-cap-n::first-letter{text-transform:uppercase}
.te .ot-pc-intro .ot-h{font-size:clamp(28px,3.4vw,40px)}
/* résultat : classement en médaillons et barres lumineuses, à la couleur de chaque famille */
.te .ot-cl{gap:12px}
.te .ot-cl li{grid-template-columns:38px minmax(0,1.15fr) minmax(0,2fr) 46px;gap:12px}
.te .ot-cl li::before{content:"";width:38px;height:38px;border-radius:50%;
 background:var(--ic,none) center/88% no-repeat,radial-gradient(circle at 50% 38%,#2b2654,#100e25 72%);
 box-shadow:0 0 0 1.5px rgba(243,217,164,.75),0 0 0 3px rgba(var(--acc-rgb),.35),0 0 14px rgba(var(--acc-rgb),.35)}
.te .ot-cl span{min-width:0;font:600 17.5px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.te .ot-cl span::first-letter{text-transform:uppercase}
.te .ot-cl i{position:relative;height:12px;overflow:visible;border-radius:99px;background:linear-gradient(180deg,rgba(0,0,0,.4),rgba(255,255,255,.05));
 box-shadow:inset 0 1px 2px rgba(0,0,0,.65),0 0 0 1px rgba(243,217,164,.2)}
.te .ot-cl b{position:relative;min-width:12px;background:linear-gradient(90deg,rgba(var(--acc-rgb),.42),rgb(var(--acc-rgb)) 85%,#fff3d6);
 box-shadow:0 0 12px rgba(var(--acc-rgb),.5)}
.te .ot-cl b::before{content:"";position:absolute;left:5px;right:5px;top:2px;height:3px;border-radius:99px;background:rgba(255,255,255,.38)}
.te .ot-cl b::after{content:"";position:absolute;right:-2px;top:50%;width:10px;height:10px;margin-top:-5px;border-radius:50%;background:#fff8e8;
 box-shadow:0 0 6px 2px rgba(255,240,210,.8),0 0 14px 4px rgba(var(--acc-rgb),.75)}
.te .ot-cl em{color:#f3d9a4;font-weight:600}
""" + ''.join(f".te .ot-cl li[data-te-f={k}]{{--ic:url({IMG}{f}-96.webp)}}\n" for k, f in MEDAILLONS.items()) + """
/* résultat : couleur de la famille */
.te-r .ot-r-h{font-size:clamp(32px,4vw,44px)}
.te-r .ot-r-p{font-size:17px;color:var(--ink)}
.te-r .te-cs{margin-bottom:6px}
.te-pp[hidden]{display:none}
.te-pp .ot-r-t{margin-top:16px}
.te-pp ul{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:8px}
.te-pp li{padding:6px 12px 7px;border-radius:999px;border:1px solid rgba(var(--acc-rgb),.35);background:rgba(var(--acc-rgb),.08);font-size:14px;line-height:1.35}
.te-soir{display:flex;gap:14px;align-items:center;margin:20px 0 4px;padding:14px 18px;border-radius:18px;border:1px solid rgba(var(--acc-rgb),.38);
 background:radial-gradient(120% 140% at 0 0,rgba(255,200,120,.12),rgba(var(--acc-rgb),.05) 45%,rgba(var(--acc-rgb),.02))}
.te .te-soir img{flex:none;width:54px;height:54px;max-width:none;margin:0;padding:0;border:0;border-radius:0;background:none;
 filter:drop-shadow(0 0 10px rgba(255,196,110,.45)) drop-shadow(0 3px 5px rgba(0,0,0,.5))}
.te-soir b{display:block;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:rgb(var(--acc-rgb))}
.te-soir p{margin:6px 0 0;font-size:15.5px;line-height:1.6;color:var(--ink)}
.te-outils{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.te-outils a{display:flex;align-items:center;gap:11px;height:100%;box-sizing:border-box;padding:11px 12px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(var(--o),.32);background:linear-gradient(180deg,rgba(var(--o),.08),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.te-outils a:hover{border-color:rgba(var(--o),.75);background:rgba(var(--o),.12)}
.te-oi{flex:0 0 44px;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;
 border:1px solid rgba(var(--o),.45);background:radial-gradient(circle at 50% 35%,rgba(var(--o),.24),rgba(var(--o),.03) 70%)}
.te-oi img.ot-ic{width:38px;height:38px}
.te-outils b{display:block;font:600 17.5px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.te-outils em{display:block;margin-top:2px;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--muted)}
/* tour 3 : « Tout de suite » (deux cartes) ; au retour, l'aiguille frémit sur la famille de la dernière fois */
.te-suite{grid-template-columns:repeat(2,minmax(0,1fr));margin-bottom:6px}
.te-suite em{font-size:13px}
.te[data-etat=intro][data-te-dernier] .te-ai2{animation:te-vibre 2.8s ease-in-out infinite}
.te[data-etat=intro][data-te-dernier] .te-md::before{animation:none}
.te[data-etat=intro][data-te-dernier] .te-md.on::before{animation:te-pouls 2.6s ease-in-out infinite}
@media(min-width:861px){
 .te{display:grid;grid-template-columns:minmax(270px,330px) minmax(0,1fr);gap:clamp(26px,4vw,48px);align-items:start}
 .te-bo{position:sticky;top:92px;width:100%;padding:8px 0}
 .te[data-etat=intro]{align-items:center}
 .te .ot-pc-intro{text-align:left}
 .te .ot-pc-intro .ot-p{margin-left:0}
 .te .ot-pc-meta{justify-content:flex-start}
 .te .ot-pc fieldset{margin-top:14px}
}
@media(max-width:860px){
 .te-bo{width:min(100%,250px);margin-bottom:8px}
 .te[data-etat=q] .te-bo{width:118px;margin:4px auto 0}
 .te[data-etat=q] .te-cap,.te[data-etat=q] .te-b::before{display:none}
 .te[data-etat=res] .te-bo{width:min(100%,200px);margin-bottom:12px}
 .te-outils{grid-template-columns:1fr}
}
@media(max-width:560px){
 .te .ot-cl li{grid-template-columns:38px minmax(0,1fr) 46px;grid-template-areas:"ic n p" "ic b b";row-gap:7px;column-gap:12px}
 .te .ot-cl li::before{grid-area:ic}.te .ot-cl span{grid-area:n}.te .ot-cl i{grid-area:b}.te .ot-cl em{grid-area:p}
}
@media(prefers-reduced-motion:reduce){
 .te-b::before,.te-sc path,.te-eclat,.te[data-etat] .te-ai2,.te[data-etat] .te-md::before{animation:none}
 .te[data-etat=intro][data-te-dernier] .te-ai2,.te[data-etat=intro][data-te-dernier] .te-md.on::before{animation:none}
 .te-md,.te-b{transition:none}
}
"""


def _pt(a, r, c=150):
    """Point à l'angle a (degrés, 0 = haut, sens des aiguilles d'une montre) et au rayon r."""
    t = math.radians(a)
    return c + r * math.sin(t), c - r * math.cos(t)


def _img(c, base, taille, alt, titre, cls='', sizes=None, charge='lazy', grand=False):
    """Une image de assets/outils/test/ en deux tailles (1x et 2x), décrite dans la langue de la page."""
    t2 = taille * 2
    attrs = f' class="{cls}"' if cls else ''
    prio = ' fetchpriority="high"' if grand else f' loading="{charge}"'
    return (f'<img{attrs} src="{IMG}{base}-{taille}.webp" srcset="{IMG}{base}-{taille}.webp {taille}w, {IMG}{base}-{t2}.webp {t2}w" '
            f'sizes="{sizes or str(taille) + "px"}" width="{taille}" height="{taille}" alt="{c.E(alt)}" title="{c.E(titre)}" '
            f'decoding="async"{prio} data-nosm>')


def _nom(c, k):
    n = c.o['familles'][k]['nom']
    return n[:1].upper() + n[1:]


def boussole(c):
    """Boussole ancienne : cadran de laiton et d'émail (image), six médaillons peints (un par famille), étincelles,
    aiguille de laiton et d'acier bleui tournée par test.js, reflet du verre."""
    o, IMGS = c.o, c.o['images']
    cad = _img(c, CADRAN, 330, IMGS['cadran'][0], IMGS['cadran'][1], cls='te-cadran', sizes='(max-width: 860px) 250px, 330px', grand=True)
    mds = ''
    for i, k in enumerate(FAMILLES):
        x, y = _pt(i * 60, RAYON_MD)
        mds += (f'<span class="te-md" data-te-f="{k}" style="left:{x / 3:.3f}%;top:{y / 3:.3f}%;--c:{COUL[k]}">'
                + _img(c, MEDAILLONS[k], 48, IMGS[k], _nom(c, k), sizes='44px', charge='eager') + '</span>')
    # étincelles à quatre branches (coordonnées absolues : l'animation CSS remplace tout attribut transform)
    sc = ''
    for n, (dx, dy) in enumerate(SCINT):
        x, y, t = 150 + dx, 150 + dy, 2.2 + (n % 3) * 0.6
        sc += (f'<path style="animation-delay:-{n * 1.7 % 6:.1f}s" d="M{x:.1f} {y - t:.2f}L{x + t * .22:.2f} {y - t * .22:.2f}L{x + t:.2f} {y:.1f}'
               f'L{x + t * .22:.2f} {y + t * .22:.2f}L{x:.1f} {y + t:.2f}L{x - t * .22:.2f} {y + t * .22:.2f}L{x - t:.2f} {y:.1f}'
               f'L{x - t * .22:.2f} {y - t * .22:.2f}Z"/>')
    # reflet en croissant du verre, en haut à gauche
    (x1, y1), (x2, y2) = _pt(268, 127), _pt(350, 127)
    # aiguille aimantée : monture d'or, pointe nord en émail rouge, queue sud en acier poli, chapeau d'or et saphir
    defs = ('<linearGradient id="te-g-or" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fbe7b4"/><stop offset=".48" stop-color="#e8bf6d"/>'
            '<stop offset=".52" stop-color="#b8843a"/><stop offset="1" stop-color="#6c4414"/></linearGradient>'
            '<linearGradient id="te-g-rouge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff9d90"/><stop offset=".48" stop-color="#e23a4f"/>'
            '<stop offset=".52" stop-color="#a5132d"/><stop offset="1" stop-color="#5a0617"/></linearGradient>'
            '<linearGradient id="te-g-acier" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f4f7fc"/><stop offset=".48" stop-color="#b9c4da"/>'
            '<stop offset=".52" stop-color="#67738f"/><stop offset="1" stop-color="#242b44"/></linearGradient>'
            '<radialGradient id="te-g-cap" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#fff7de"/><stop offset=".45" stop-color="#e2b664"/>'
            '<stop offset="1" stop-color="#6f4818"/></radialGradient>'
            '<radialGradient id="te-g-saphir" cx="36%" cy="30%" r="80%"><stop offset="0" stop-color="#d7e8ff"/><stop offset=".45" stop-color="#3f74dc"/>'
            '<stop offset="1" stop-color="#0f2766"/></radialGradient>'
            '<radialGradient id="te-g-verre" cx="32%" cy="24%" r="85%"><stop offset="0" stop-color="#fff" stop-opacity=".2"/>'
            '<stop offset=".42" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="te-g-reflet" x1=".1" y1=".1" x2=".75" y2=".8"><stop offset="0" stop-color="#fff" stop-opacity=".55"/>'
            '<stop offset=".6" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="te-g-eclat"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".3" stop-color="#fff" stop-opacity=".4"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            '<filter id="te-f-om" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur in="SourceAlpha" stdDeviation="1.9" result="b"/>'
            '<feOffset in="b" dx="2.6" dy="4" result="o"/><feComponentTransfer in="o" result="s"><feFuncA type="linear" slope=".62"/></feComponentTransfer>'
            '<feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    aiguille = ('<g filter="url(#te-f-om)"><g class="te-ai"><g class="te-ai2">'
                '<path d="M150 66L158.6 150L150 214L141.4 150Z" fill="url(#te-g-or)" stroke="#2b1606" stroke-opacity=".6" stroke-width=".7" stroke-linejoin="round"/>'
                '<path d="M150 75L155.3 147.4H144.7Z" fill="url(#te-g-rouge)"/>'
                '<path d="M144.7 152.6H155.3L150 205Z" fill="url(#te-g-acier)"/>'
                '<path d="M150 78V143" stroke="#fff" stroke-opacity=".5" stroke-width=".5"/>'
                '<path d="M150 157V200" stroke="#fff" stroke-opacity=".45" stroke-width=".45"/>'
                '<circle cx="150" cy="150" r="12" fill="none" stroke="#f3d9a4" stroke-opacity=".95" stroke-width="1.5"/>'
                '<circle cx="150" cy="150" r="7.8" fill="url(#te-g-cap)" stroke="#3a250b" stroke-opacity=".7" stroke-width=".6"/>'
                '<circle cx="150" cy="150" r="3" fill="url(#te-g-saphir)"/><circle cx="149" cy="148.9" r=".9" fill="#fff" fill-opacity=".9"/>'
                '</g></g></g>')
    verre = (f'<circle cx="150" cy="150" r="136" fill="url(#te-g-verre)"/>'
             f'<path d="M{x1:.1f} {y1:.1f}A127 127 0 0 1 {x2:.1f} {y2:.1f}A160 160 0 0 0 {x1:.1f} {y1:.1f}Z" fill="url(#te-g-reflet)"/>'
             '<circle class="te-eclat" cx="96" cy="76" r="8" fill="url(#te-g-eclat)"/>')
    svg = (f'<svg class="te-sv" viewBox="0 0 300 300" focusable="false"><defs>{defs}</defs><g class="te-sc">{sc}</g>{aiguille}{verre}</svg>')
    return f'<div class="te-b">{cad}{mds}{svg}</div>'


def acc(k):
    """Couleur d'un outil (REG de outils.py), or par défaut."""
    for m in list(sys.modules.values()):
        a = getattr(m, 'ACC', None)
        if isinstance(a, dict) and getattr(m, 'page_outil', None) and k in a: return a[k]
    return {'respiration': '125,200,170'}.get(k, '212,175,106')


def lien_outil(c, k):
    if c.chemin(k): return c.chemin(k)
    s = PLAN.get(k)
    return f'/{c.lang}/{DOSSIER[c.lang]}/{s[("fr", "en", "es").index(c.lang)]}.html' if s and c.lang in DOSSIER else None


def non(expr):
    """Contraire d'une condition « a & b | c » (sans parenthèses), réécrit sous la même forme : !(a&b | c) = (!a | !b) & !c.
    « !o:x=1 » plutôt que « o:x!=1 » : vrai aussi quand la question manque (dernier résultat d'une ancienne version)."""
    def inv(a):
        a = a.strip()
        if a.startswith('!'): return a[1:].strip()
        m = re.match(r'^o:([\w-]+)!=(.+)$', a)
        return f'o:{m.group(1)}={m.group(2)}' if m else '!' + a
    groupes = [[inv(a) for a in g.split('&')] for g in expr.split('|')]
    out = [[]]
    for g in groupes:      # produit : un atome inversé de chaque groupe
        out = [x + [a] for x in out for a in g]
    return ' | '.join(' & '.join(x) for x in out)


def lie(c, s):
    """{m:id} → lien vers la séance de l'app (son titre) ; {u:outil} → adresse d'un outil du site."""
    def m(x):
        se = c.seance(x.group(1))
        return f'[{se["titre"]}]({se["h"]})' if se else ''
    s = re.sub(r'\{m:(\w+)\}', m, s)
    return re.sub(r'\{u:(\w+)\}', lambda x: lien_outil(c, x.group(1)) or '/', s)


def conseils_html(c, k):
    """Deux ou trois conseils sur mesure (data-si), du plus important au moins important pour la famille k."""
    T, ordre = c.o['conseils'], []
    for x in URGENTS + DEBUT + PREMIERS[k] + ORDRE:
        for y in (x, SANS_SOUFFLE.get(x)):
            if y in CONSEILS and y not in ordre: ordre.append(y)
    # data-echo : chaque conseil montre en tête la réponse qui l'a appelé (pastille du moteur)
    lis = ''.join(f'<li data-si="{c.E(CONSEILS[x])}" data-echo="2">{c.R(lie(c, T[x]))}</li>' for x in ordre if T.get(x))
    return (f'<p class="ot-r-t">{c.E(c.o["conseils_t"])}</p><ul class="ot-r-l te-cs" data-garde="3">{lis}'
            f'<li data-sinon>{c.R(lie(c, c.o["familles"][k]["conseil"]))}</li></ul>')


def outils_html(c, k):
    """Trois outils du site : ceux que tes réponses appellent, puis ceux de la famille (chacun une seule fois)."""
    def li(t, si=None):
        h = lien_outil(c, t)
        if not h or t not in c.o['outils']: return ''
        nom, ligne = c.o['outils'][t]
        return (f'<li' + (f' data-si="{c.E(si)}"' if si else '') + f'><a href="{h}" style="--o:{acc(t)}"><span class="te-oi">'
                f'{c.icone(t, taille=38, lang=c.lang)}</span><span><b>{c.E(nom)}</b><em>{c.E(ligne)}</em></span></a></li>')
    si = dict(OUTILS_SI)
    out = ''.join(li(t, s) for t, s in OUTILS_SI if t not in (ESSAI[k][0], 'programme'))
    out += ''.join(li(t, ' & '.join(([non(si[t])] if t in si else []) + (['!o:respiration=2'] if t in SOUFFLE_O else [])) or None) for t in OUTILS_F[k])
    return f'<p class="ot-r-t">{c.E(c.o["outils_t"])}</p><ul class="te-outils" data-garde="3">{out}</ul>' if out else ''


def suite_html(c, k):
    """Tour 3 : « Tout de suite » : essayer l'outil du site le plus proche de la famille, ou ouvrir ton plan de 7 jours
    (test.js règle son adresse et sa ligne sur tes réponses)."""
    o, E = c.o, c.E
    t, ancre = ESSAI[k]

    def li(cle, h, b, em, attr):
        return (f'<li><a href="{h}" style="--o:{acc(cle)}" {attr}><span class="te-oi">{c.icone(cle, taille=38, lang=c.lang)}</span>'
                f'<span><b>{E(b)}</b><em>{E(em)}</em></span></a></li>')
    out = ''
    if lien_outil(c, t): out += li(t, lien_outil(c, t) + ancre, o['essai'], o['essais'][k], f'data-te-essai="{t}"')
    if lien_outil(c, 'programme'): out += li('programme', lien_outil(c, 'programme'), o['plan'], o['plan_l0'], 'data-te-plan')
    return f'<p class="ot-r-t">{E(o["suite_t"])}</p><ul class="te-outils te-suite">{out}</ul>' if out else ''


def resultat(c, k):
    o, E = c.o, c.E
    f = o['familles'][k]
    lanterne = _img(c, LANTERNE, 56, o['images']['soir'], o['soir_t'], sizes='54px')

    def sans(x, cle, balise):   # un texte de la famille, ou sa version sans le souffle pour qui le suivre gêne
        t = c.R(x[cle])
        if not x.get(cle + '_sons'): return f'<{balise}>{t}</{balise}>'
        return f'<{balise} data-si="o:respiration=2">{c.R(x[cle + "_sons"])}</{balise}><{balise} data-sinon>{t}</{balise}>'
    # les réponses qui ont fait pencher l'aiguille, dans les mots de la personne (test.js)
    decide = f'<div class="te-pp" data-te-pp hidden><p class="ot-r-t">{E(o["decide_t"])}</p><ul></ul></div>'
    extra = (decide + sq.liens_html(c, LIENS, o['liens_rep_t'], f=lambda t: lie(c, t)) + conseils_html(c, k)
             + sq.bloc_html(c, o['seances_t']) + sq.premier_html(c, PREMIER, o['premier_t']) + suite_html(c, k)
             + f'<p class="ot-r-t">{E(o["cl_t"])}</p><div data-classement></div>'
             f'<div class="te-soir">{lanterne}<div><b>{E(o["soir_t"])}</b>{sans(f, "soir", "p")}</div></div>'
             '<div data-appris hidden></div>' + outils_html(c, k))
    h = c.resultat(f'<em>{E(_nom(c, k))}</em>', f'<span data-te-pq></span> {sans(f, "pq", "span")}', (), (), None, app_texte=o['app'], extra=extra, eyebrow=o['res_k'])
    return f'<div class="te-r" data-te-r="{k}" style="--acc-rgb:{COUL[k]};--accc:rgb({COUL[k]})">{h}</div>'


def widget(c):
    o, E = c.o, c.E
    html = c.parcours(o['intro_t'], o['intro_p'], o['commencer'], {k: resultat(c, k) for k in FAMILLES}, o['meta'])
    bo = (f'<div class="te-bo" aria-hidden="true">{boussole(c)}'
          f'<p class="te-cap"><span class="te-cap-k">{E(o["cap"][0])}</span><b class="te-cap-n">{E(o["cap"][1])}</b></p></div>')
    return f'<div class="te" data-etat="intro">{bo}{html}{sq.liste_html(c, REGLES, BASES)}</div>'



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
    qs = []
    if len(o['questions']) != len(QUESTIONS): print(f'  ! outil test : {len(o["questions"])} questions dans le JSON ({c.lang}), {len(QUESTIONS)} dans test.py')
    for n, (qid, pts) in enumerate(QUESTIONS):
        q = o['questions'][n]
        if len(q['options']) != len(pts):
            print(f'  ! outil test : question {qid} ({c.lang}) : {len(q["options"])} options, {len(pts)} points')
        ops = []
        for j, (t, p) in enumerate(zip(q['options'], pts)):
            x = {'t': t, 'p': p}
            x['ic'] = ICONES_OPTIONS[qid][j]
            ops.append(x)
        x = {'id': qid, 'q': q['q'], 'ic': ICONES[qid], 'options': ops}
        for cle in ('aide', 'savais', 'court'):
            if q.get(cle): x[cle] = q[cle]
        qs.append(x)
    cap = o['cap']
    pg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'outils', f'programme_{c.lang}.json'),
                        encoding='utf-8'))['outil']
    plan = {'o': PLAN_O, 'mo': PLAN_MO, 'h': PLAN_H, 'noms': {x: pg['objectifs'][x]['nom'] for x in sorted(set(PLAN_O))},
            'moments': {x: pg['moments'][x][:1].lower() + pg['moments'][x][1:] for x in PLAN_H}}
    return {'parcours': {'mode': 'profil', 'pourcent': 'accord', 'n_classement': 3, 'questions': qs, 'partage': o['partage'],
                         'icones': descriptions_icones(c, qs),
                         'medis': sq.config(c, REGLES, BASES, niv=('niveau', NIVEAUX), minutes=('temps', sq.PLAGES), exclus=EXCLUS_SEANCES),
                         'exclus': [list(x) for x in EXCLUS],
                         'profils': {k: {'nom': o['familles'][k]['nom']} for k in FAMILLES}},
            'te': {'familles': FAMILLES, 'couleurs': COUL, 'temps': [x[0] for x in sq.PLAGES], 'niveaux': NIVEAUX, 'but': o['but_frag'], 'aide': o['aide_frag'],
                   'temps_f': o['temps_frag'], 'moment_f': o['moment_frag'], 'niveau_f': o['niveau_frag'], 'plan': plan},
            't': {'voir_resultat': o['voir_resultat'], 'revoir': o['revoir'], 'te_pq': o['pq'], 'te_sl': o['seances_l'], 'te_k0': cap[0],
                  'te_n0': cap[1], 'te_k1': cap[2], 'te_n1': cap[3], 'te_kq': cap[4], 'te_kr': cap[5], 'te_kd': o['cap_dernier'],
                  'te_plan_l': o['plan_l'], **libelles_savais(o)}}


def libelles_savais(o):
    """« Le savais-tu ? » et « Ce que tu as appris » : le JSON de l'outil peut remplacer les libellés communs (COMMUN)."""
    return {k: o[k] for k in ('savais_t', 'appris_t', 'appris_p') if o.get(k)}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
