# -*- coding: utf-8 -*-
"""Symboles spirituels (09-12-2026, revu le 11-12) : 12 questions sur ce que tu vis et ce qui t'attire (moteur parcours.js,
mode « profil »), puis TON symbole parmi 12, peint comme dans l'app, avec son sens, son origine, pourquoi il te ressemble
(choisi sur tes réponses), des conseils pour méditer avec lui selon ta pratique et ce qui te disperse, un premier pas pour
ce soir, des séances de l'app et des outils du site. La page porte aussi une « bibliothèque des symboles » dans l'article.
Script : assets/outils/symboles.js. Textes : _tools/outils/symboles_<langue>.json (clé « outil »).

Images (11-12) : assets/outils/symboles/<nom>.webp (220 px) et <nom>-96.webp. Six icônes peintes de l'app (lotus, roue,
nœud, mandala, arbre, lune) et six rendus faits dans le même style (ensō sur papier, unalome, om, fleur de vie, hamsa,
triskèle) : scripts dans ~/Documents/outils-meditadream-0812/travail/quiz-symboles/rendu/ (exporte.py les recrée).

Tour 3 (12-12) : « Symbole du jour », une petite carte sous « Commencer » : le symbole change chaque jour (date du
téléphone), avec son intention ; « Lire son sens » ouvre son sens et, sur le site, le lien vers sa fiche de la
bibliothèque (symboles.js ; données : MDO.D.symboles.trads, sens, intentions)."""

import seances_quiz as sq

# ───────────────────────────── l'outil ─────────────────────────────
JS = ['commun', 'symboles', 'parcours']
ORDRE = ['lotus', 'roue', 'noeud', 'enso', 'unalome', 'om', 'mandala', 'arbre', 'fleur', 'hamsa', 'lune', 'triskele']
BASE = '/assets/outils/symboles/'
IMAGES = {   # nom de fichier (sans « .webp ») : <nom>.webp en 220 px, <nom>-96.webp en 96 px
    'lotus': 'lotus-rose-en-fleur', 'roue': 'roue-du-dharma-bronze', 'noeud': 'noeud-sans-fin-dore',
    'enso': 'enso-encre-sur-papier', 'unalome': 'unalome-dore-sur-email', 'om': 'om-dore-sur-email-rouge',
    'mandala': 'mandala-tibetain-colore', 'arbre': 'arbre-de-vie-bodhi', 'fleur': 'fleur-de-vie-nacre-turquoise',
    'hamsa': 'hamsa-doree-oeil-turquoise', 'lune': 'croissant-de-lune-argent', 'triskele': 'triskele-grave-dans-la-pierre',
}
# ───── séances de l'app (12-12 et 18-12 ; format : seances_quiz.py) ─────
# Les séances de chaque symbole : l'une d'elles ouvre la liste (ou la suit, pour qui débute). Une courte pour qui manque de temps.
BASES = {
    'lotus': ('lotus', 'lieux02=s_lotus_pagode buddhi07=s_lotus_jardin tradi03=s_lotus_tonglen'),
    'roue': ('roue', 'lieux01=s_roue_bodhi croiss08=s_roue_choix buddhi06=s_roue_voeux buddhi01=s_roue_sudhana'),
    'noeud': ('noeud', 'guides01=s_noeud_merci cons06=s_noeud_paix tradi04=s_noeud_naikan'),
    'enso': ('enso', 'tradi06=s_enso_zen learnFirstSilence=s_enso_silence corpsc02=s_enso_creer'),
    'unalome': ('unalome', 'appren05=s_unalome_trains consci03=s_unalome_spirale tradi01=s_unalome_vipassana miniav01=s_unalome_souvenirs'),
    'om': ('om', 'visual04=s_om_bol cons02=s_om_phrase tradi02=s_om_point'),
    'mandala': ('mandala', 'corpsc04=s_mandala_point tradi02=s_mandala_centre chakra02=s_mandala_chakras'),
    'arbre': ('arbre', 'lieux01=s_arbre_bodhi chi03=s_arbre_debout tradi05=s_arbre_marche 4minut04=s_arbre_sol'),
    'fleur': ('fleur', 'corpsc04=s_fleur_formes lieux06=s_fleur_glace tradi07=s_fleur_sourire'),
    'hamsa': ('hamsa', 'shaman03=s_hamsa_cercle 4minut01=s_hamsa_refuge guides03=s_hamsa_guide'),
    'lune': ('lune', 'lieux07=s_lune_aurores corpsc03=s_lune_sommeil+ tradi10=s_lune_journee visual06=s_lune_etoiles'),
    'triskele': ('triskele', 'lieux05=s_triskele_aube lieux04=s_triskele_falaise consci03=s_triskele_spirale tradi05=s_triskele_marche 4minut10=s_triskele_geste'),
}
# Ce que dit chaque réponse, de la plus parlante à la moins parlante (outil.medis)
REGLES = [
    ('o:besoin=0', 'calme', 'visual04 learnFirstSilence lieux06 tradi02 consci06'),
    ('o:besoin=1', 'elan', 'corps04 4minut10 croiss09 chi04'),
    ('o:besoin=2', 'abri', 'shaman03 4minut01 guides03'),
    ('o:besoin=3', 'clarte', 'croiss08 savoir01 guides02'),
    ('o:besoin=4', 'lien', 'cons06 guides01 croiss04 tradi04'),
    ('o:besoin=5', 'racines', '4minut04 chi03 corps01'),
    ('o:besoin=6 & !o:moment=2', 'renouveau', 'corps05 croiss02 4minut02'),
    ('o:besoin=6 & o:moment=2', 'renouveau_encore', 'corps05 croiss02 4minut02'),   # l'épreuve dure encore : pas « tu sors d'une période difficile »
    ('o:besoin=7', 'repos', 'corpsc03+ 4minut05 corps05 reves02+'),
    ('o:lieu=0', 'lac_pagode', 'lieux02=lac_pagode'), ('o:lieu=1', 'millenaire', 'lieux01=bodhi chi03 tradi05'), ('o:lieu=2', 'falaise_ecosse', 'lieux04=falaise_ecosse'),
    ('o:lieu=3', 'tibet_point', 'tradi02=tibet_point tradi03=tibet_don'), ('o:lieu=4', 'zen', 'tradi06=zen'), ('o:lieu=5', 'aurores_cristaux', 'lieux07=aurores_cristaux'),
    ('o:lieu=7', 'temple_aube', 'lieux03=temple_aube guides05=temple_marches'),
    ('o:pratique=5', 'debut', 'learnFirstSilence appren08 appren02 4minut01'),
    ('o:obstacle=0', 'pensees', 'appren05=trains appren08 buddhi03 consci06'),
    ('o:obstacle=1', 'emotions', 'croiss01 tradi01 ombre01 appren03'),
    ('o:obstacle=2', 'corps', 'tradi05=marche_corps 4minut05 chi01 chi04 corps03'),
    ('o:obstacle=3', 'sommeil', 'appren04 tradi02=redresse chi03 tradi05 visual03'),
    ('o:obstacle=4', 'vite_corps', '4minut05=vite_corps 4minut03=vite_merci 4minut01=vite_refuge'),
    ('o:moment=0', 'commencement', 'croiss07 croiss09 lieux05 buddhi07'),
    ('o:moment=1', 'fin', 'miniav01 tradi03 ombre01 savoir02'),
    ('o:moment=2', 'epreuve', 'ombre01 4minut02 croiss02 tradi03 buddhi08'),
    ('o:moment=3', 'choix', 'croiss08 guides02 buddhi06'),
    ('o:moment=4', 'paisible', 'croiss03 4minut03 guides01'),
    ('o:moment=5', 'changement', 'guides04=nom_objet tradi01 consci07 buddhi07'),
    ('o:phrase=0', 'ph_abri', '4minut01 guides03 shaman03'),
    ('o:phrase=1', 'ph_passe', 'lieux04=vagues tradi01 croiss01'),
    ('o:phrase=2', 'ph_pas', 'consci03=marches 4minut10 tradi05 chi04'),
    ('o:phrase=3', 'ph_relie', 'croiss04 cons06 tradi04 guides01'),
    ('o:phrase=4', 'ph_fleurir', 'croiss05 tradi03 ombre04'),
    ('o:phrase=5', 'ph_centre', 'chi02 appren08 tradi02 chakra02'),
    ('o:phrase=6', 'ph_detours', 'consci04 miniav01 tradi01 buddhi01'),
    ('o:phrase=7', 'ph_parfait', 'corpsc02 ombre04 learnFirstSilence buddhi06'),
    ('o:quete=0', 'bouclier', 'shaman03 4minut01 buddhi08'),
    ('o:quete=1', 'boussole', 'savoir01 croiss08 guides02'),
    ('o:quete=2', 'ancre', 'tradi02 4minut04 chi03'),
    ('o:quete=3', 'etincelle', 'corps04 croiss09=etincelle_faits 4minut10'),
    ('o:quete=4', 'porte', 'miniav02=porte_planete lieux05=porte_aube croiss07'),
    ('o:quete=5', 'miroir', 'consci04 tradi01 tradi04 ombre06'),
    ('o:quete=6', 'fil', 'guides01 cons06 tradi04'),
    ('o:quete=7', 'harmonie', 'tradi07 croiss04 chakra02'),
    ('o:apaise=0', 'geste', 'visual03 appren06 chi01'),
    ('o:apaise=1', 'foret', 'tradi05'),
    ('o:apaise=2', 'nuit', 'lieux07 visual06'),
    ('o:apaise=3', 'proches', 'guides01 4minut02 cons06'),
    ('o:apaise=4', 'beaute', 'visual02 lieux02'),
    ('o:apaise=5', 'creer', 'corpsc02 visual05'),
    ('o:apaise=6', 'lire', 'buddhi06 consci01 buddhi01'),
    ('o:apaise=7', 'eau', 'corps05 lieux04 guides05 lieux02'),
    ('o:pratique=0', 'image', 'appren04 corpsc04 visual07'),
    ('o:pratique=1', 'souffle', 'corps01 appren02 chi02'),
    ('o:pratique=2', 'son', 'visual04 cons02 tradi08'),
    ('o:pratique=3', 'bouger', 'tradi05 chi04 chi01'),
    ('o:pratique=4', 'dessin', 'tradi04=feuille corpsc02'),
    ('o:element=0', 'terre', 'chi03 4minut04'),
    ('o:element=1', 'eau_e', 'corps05 lieux04 guides05'),
    ('o:element=2', 'feu', 'shaman02 corps04'),
    ('o:element=3', 'air', 'corps01 appren02'),
    ('o:element=4', 'ciel', 'visual06 lieux07 miniav02'),
]
# Le sommeil te gagne : rien qui endort, sauf si tu demandes justement du repos. Un corps qui s'agite : pas de longue immobilité.
# Le temps te manque : pas de séance pour s'endormir, longue par nature.
EXCLUS_SEANCES = [('o:obstacle=4', 'corpsc03 reves02'), ('o:obstacle=3 & !o:besoin=7', 'corpsc03 reves02 consci03 guides05 visual06'), ('o:obstacle=2', 'chakra02 visual06 guides02 consci01 buddhi01')]
VISE = {k: 15 for k in ORDRE}                        # sans question de temps : une quinzaine de minutes
MIX = [(0, 7), (18, 999)]                            # et toujours une séance courte et une longue
DEBUT = ('pratique', [1, 1, 1, 1, 1, 0])             # « je débute » : séances courtes et simples d'abord, jamais d'avancée
PRESSE = ('obstacle', [(0,), (0,), (0,), (0,), (5, 0, 7)])   # « le manque de temps » : trois séances au moins de sept minutes au plus

# « Ce que tes réponses disent ensemble » (outil.liens_rep) : deux réponses reliées, deux phrases au plus, jamais la même question
LIENS = [
    ('o:moment=3 & o:besoin=3', 'choix_clarte'), ('o:moment=3 & o:phrase=7', 'choix_parfait'), ('o:moment=3 & o:phrase=2', 'choix_pas'),
    ('o:moment=3 & o:quete=1', 'choix_boussole'),
    ('o:moment=2 & o:besoin=7', 'epreuve_repos'), ('o:moment=2 & o:besoin=2 | o:moment=2 & o:phrase=0', 'epreuve_abri'),
    ('o:moment=2 & o:phrase=4', 'epreuve_fleurir'), ('o:moment=2 & o:besoin=4 | o:moment=2 & o:quete=6 | o:moment=2 & o:apaise=3', 'epreuve_aide'),
    ('o:moment=2 & o:phrase=2 | o:moment=2 & o:besoin=1', 'epreuve_pas'), ('o:moment=2 & o:besoin=6', 'epreuve_neuf'),
    ('o:moment=1 & o:besoin=4 | o:moment=1 & o:apaise=3', 'fin_lien'), ('o:moment=1 & o:phrase=1', 'fin_revient'),
    ('o:moment=1 & o:besoin=6 | o:moment=1 & o:quete=4', 'fin_neuf'), ('o:moment=1 & o:obstacle=1', 'fin_emotions'),
    ('o:moment=0 & o:besoin=1 | o:moment=0 & o:quete=3', 'debut_elan'), ('o:moment=0 & o:phrase=7', 'debut_parfait'),
    ('o:moment=0 & o:besoin=3 | o:moment=0 & o:quete=1', 'debut_direction'), ('o:moment=0 & o:besoin=5 | o:moment=0 & o:quete=2', 'debut_appui'),
    ('o:moment=5 & o:besoin=5 | o:moment=5 & o:quete=2', 'change_appui'), ('o:moment=5 & o:phrase=6', 'change_detours'),
    ('o:moment=5 & o:quete=5 | o:moment=5 & o:besoin=3', 'change_comprendre'), ('o:moment=5 & o:besoin=7', 'change_repos'),
    ('o:moment=5 & o:phrase=5', 'change_centre'),
    ('o:moment=4 & o:besoin=0', 'paix_silence'), ('o:moment=4 & o:besoin=4 | o:moment=4 & o:quete=6 | o:moment=4 & o:phrase=3', 'paix_partage'),
    ('o:moment=4 & o:besoin=1 | o:moment=4 & o:quete=3,4', 'paix_envie'), ('o:moment=4 & o:quete=7 | o:moment=4 & o:phrase=5', 'paix_garder'),
    ('o:moment=3 & o:obstacle=0', 'choix_pensees'),
    # le même besoin, dit deux fois
    ('o:besoin=2 & o:quete=0 | o:besoin=2 & o:phrase=0 | o:quete=0 & o:phrase=0', 'deux_abris'), ('o:besoin=5 & o:quete=2', 'racines_ancre'),
    ('o:besoin=3 & o:quete=1', 'clarte_boussole'), ('o:besoin=1 & o:quete=3', 'elan_etincelle'), ('o:besoin=6 & o:quete=4', 'neuf_porte'),
    ('o:besoin=4 & o:quete=6 | o:besoin=4 & o:phrase=3 | o:quete=6 & o:phrase=3 | o:besoin=4 & o:apaise=3 | o:quete=6 & o:apaise=3 | o:phrase=3 & o:apaise=3', 'les_autres'),
    # ce dont tu as besoin, avec ce qui te disperse
    ('o:besoin=0 & o:obstacle=0', 'silence_pensees'), ('o:besoin=0 & o:obstacle=1', 'silence_emotions'), ('o:besoin=0 & o:obstacle=2', 'silence_corps'),
    ('o:besoin=0 & o:obstacle=3', 'silence_sommeil'), ('o:besoin=0 & o:obstacle=4', 'silence_temps'),
    ('o:besoin=1 & o:obstacle=0', 'elan_pensees'), ('o:besoin=1 & o:obstacle=2', 'elan_corps'), ('o:besoin=1 & o:obstacle=3', 'elan_sommeil'),
    ('o:besoin=1 & o:obstacle=4', 'elan_temps'),
    ('o:besoin=2 & o:obstacle=0', 'abri_pensees'), ('o:besoin=2 & o:obstacle=1', 'abri_emotions'), ('o:besoin=2 & o:obstacle=4', 'abri_temps'),
    ('o:besoin=3 & o:obstacle=0', 'clarte_pensees'), ('o:besoin=3 & o:obstacle=1', 'clarte_emotions'), ('o:besoin=3 & o:obstacle=4', 'clarte_temps'),
    ('o:besoin=4 & o:obstacle=0', 'lien_pensees'), ('o:besoin=4 & o:obstacle=1', 'lien_emotions'), ('o:besoin=4 & o:obstacle=4', 'lien_temps'),
    ('o:besoin=5 & o:obstacle=0', 'racines_pensees'), ('o:besoin=5 & o:obstacle=1', 'racines_emotions'), ('o:besoin=5 & o:obstacle=2', 'racines_corps'),
    ('o:besoin=5 & o:obstacle=4', 'racines_temps'),
    ('o:besoin=6 & o:obstacle=0 & !o:moment=2', 'neuf_pensees'), ('o:besoin=6 & o:obstacle=1 & !o:moment=2', 'neuf_emotions'),
    ('o:besoin=6 & o:obstacle=2 & !o:moment=2', 'neuf_corps'),
    ('o:besoin=6 & o:obstacle=4 & !o:moment=2', 'neuf_temps'),
    ('o:besoin=7 & o:obstacle=0', 'repos_pensees'), ('o:besoin=7 & o:obstacle=1', 'repos_emotions'), ('o:besoin=7 & o:obstacle=2', 'repos_corps'),
    ('o:besoin=7 & o:obstacle=3', 'repos_sommeil'), ('o:besoin=7 & o:obstacle=4', 'repos_temps'),
    # qui débute
    ('o:pratique=5 & o:obstacle=0', 'debut_pensees'), ('o:pratique=5 & o:obstacle=1', 'debut_emotions'), ('o:pratique=5 & o:obstacle=2', 'debut_corps'),
    ('o:pratique=5 & o:obstacle=3', 'debut_sommeil'), ('o:pratique=5 & o:obstacle=4', 'debut_temps'),
    # ce qui revient d'une réponse à l'autre
    ('o:apaise=7 & o:element=1 | o:apaise=7 & o:lieu=0,2 | o:element=1 & o:lieu=0,2', 'eau_revient'),
    ('o:apaise=1 & o:lieu=1 | o:apaise=1 & o:image=1 | o:lieu=1 & o:image=1', 'arbres_reviennent'),
    ('o:apaise=2 & o:lieu=5 | o:apaise=2 & o:element=4 | o:lieu=5 & o:element=4 | o:apaise=2 & o:image=2', 'ciel_revient'),
    ('o:apaise=5 & o:pratique=4', 'carnet'), ('o:apaise=4 & o:pratique=0', 'beau_regard'), ('o:apaise=0 & o:lieu=4', 'geste_zen'),
    ('o:lieu=3,7 & o:pratique=2', 'cloche'), ('o:apaise=1 & o:pratique=3', 'sentier'), ('o:apaise=2 & o:obstacle=3', 'nuit_sommeil'),
    ('o:apaise=0 & o:obstacle=4', 'geste_temps'), ('o:apaise=3 & o:obstacle=4', 'proches_temps'), ('o:apaise=6 & o:obstacle=0', 'trois_lignes'),
    ('o:apaise=7 & o:obstacle=1', 'eau_emotions'),
    ('o:pratique=0 & o:obstacle=4', 'image_temps'), ('o:pratique=1 & o:obstacle=4', 'souffle_temps'), ('o:pratique=2 & o:obstacle=4', 'son_temps'),
    ('o:pratique=3 & o:obstacle=4', 'bouge_temps'), ('o:pratique=4 & o:obstacle=4', 'dessin_temps'),
]
REGLES, BASES = sq.regles(REGLES), sq.bases(BASES)
# Questions (textes : outil.questions[i], dans le même ordre) : points donnés à chaque symbole par chaque réponse.
# Équilibre (simule.py, 200 000 parcours tirés au hasard) : chaque symbole sort de 7,6 % à 9,2 % des fois.
QUESTIONS = [
    ('besoin', [{'om': 3, 'enso': 1}, {'triskele': 3, 'roue': 1}, {'hamsa': 3, 'mandala': 1}, {'unalome': 3, 'om': 1},
                {'noeud': 3, 'fleur': 1}, {'arbre': 3, 'mandala': 1}, {'lotus': 3, 'triskele': 1}, {'lune': 3, 'enso': 1}]),
    ('moment', [{'triskele': 1.5, 'unalome': 0.5}, {'lune': 1.5, 'enso': 1}, {'lotus': 2, 'hamsa': 1}, {'roue': 2, 'unalome': 1},
                {'mandala': 2, 'fleur': 1}, {'unalome': 2.5}]),
    ('quete', [{'hamsa': 2.5}, {'roue': 2, 'unalome': 1}, {'arbre': 2, 'mandala': 0.5}, {'triskele': 2},
               {'lune': 1.5, 'lotus': 1}, {'enso': 1.5, 'mandala': 1.5}, {'noeud': 2.5, 'fleur': 0.5}, {'fleur': 3, 'om': 0.5}]),
    ('apaise', [{'enso': 3, 'om': 1}, {'arbre': 3, 'triskele': 1}, {'lune': 3, 'om': 1}, {'noeud': 3, 'hamsa': 1},
                {'fleur': 3, 'mandala': 1}, {'mandala': 3, 'roue': 1}, {'roue': 3, 'unalome': 1}, {'lotus': 3, 'enso': 1}]),
    ('lieu', [{'lotus': 2.5}, {'arbre': 2.5}, {'triskele': 2.5}, {'noeud': 2, 'mandala': 1}, {'enso': 2.5},
              {'lune': 2, 'fleur': 1}, {'hamsa': 2.5}, {'om': 2.5, 'unalome': 0.5, 'roue': 0.5}]),
    ('image', [{'lotus': 3.2}, {'arbre': 3.2}, {'lune': 3.2}, {'hamsa': 3.2}, {'triskele': 3.2}, {'enso': 3.2}]),
    ('forme', [{'roue': 3.2}, {'noeud': 3.2}, {'unalome': 3.2}, {'mandala': 3.2}, {'fleur': 3.2}, {'om': 3.2}]),
    ('couleur', [{'roue': 2.5, 'om': 1}, {'lotus': 1.5, 'fleur': 1.5}, {'lune': 2, 'om': 1}, {'arbre': 2, 'triskele': 1},
                 {'noeud': 2, 'triskele': 1}, {'hamsa': 2.5, 'fleur': 1}, {'mandala': 2, 'unalome': 1}, {'enso': 2, 'unalome': 1}]),
    ('element', [{'arbre': 1.5, 'hamsa': 1.5, 'mandala': 1}, {'lotus': 1.5, 'lune': 1.5}, {'triskele': 2.5, 'roue': 1, 'unalome': 1},
                 {'fleur': 2.5, 'noeud': 1, 'enso': 1}, {'om': 2, 'unalome': 1.5, 'mandala': 1}]),
    ('pratique', [{'mandala': 1, 'fleur': 1.5}, {'enso': 1, 'lune': 0.5}, {'om': 2.5}, {'triskele': 1, 'arbre': 1},
                  {'enso': 0.5, 'fleur': 0.5, 'unalome': 0.5}, {'noeud': 0.5, 'roue': 0.5}]),
    ('obstacle', [{'mandala': 1.5, 'om': 0.5}, {'lotus': 0.5, 'hamsa': 0.5}, {'arbre': 1, 'triskele': 0.5}, {'roue': 1, 'unalome': 0.5},
                  {'enso': 0.5, 'noeud': 0.5}]),
    ('phrase', [{'hamsa': 2.5}, {'lune': 1.5, 'triskele': 0.5}, {'roue': 2.5, 'unalome': 0.5}, {'noeud': 2.5, 'fleur': 1},
                {'lotus': 2}, {'om': 1.5, 'mandala': 1.5}, {'unalome': 2.5}, {'enso': 2}]),
]
# Icônes peintes (assets/outils/icones/, présentation commune décrite dans parcours.js) : une par question (q-*, 11-12
# soir) et, depuis le 12-12 (demande d'Edouard), une par réponse (r-*, choisie pour son sens) ; « image » et « forme »
# montrent le symbole peint lui-même (son image en 96 px), « couleur » sa perle. Aucune ne reprend l'image d'un des
# douze symboles (ni un sosie : lotus, roue, nœud, ensō, arbre, lune…) ailleurs que dans ces deux questions.
# Table et planches : ~/Documents/outils-meditadream-0812/travail/quiz-icones-reponses/.
ICONES = {'besoin': 'q-mains-jointes', 'moment': 'q-chemin-de-pierre', 'quete': 'q-cle-lotus', 'apaise': 'q-cygne',
          'lieu': 'q-pont-lanternes', 'image': 'q-trois-cartes', 'forme': 'q-pinceau-encre', 'couleur': 'q-cristal',
          'element': 'q-yin-yang', 'pratique': 'q-meditant', 'obstacle': 'q-libellule', 'phrase': 'q-colombe'}
ICONES_OPTIONS = {
    'besoin': ['r-galets', 'r-carpe-qui-saute', 'r-parasol', 'r-lanterne-allumee', 'r-grues-en-coeur',
               'r-main-touche-la-terre', 'r-pousse-sur-rocher', 'r-mains-feuille-envol'],
    'moment': ['r-porte-ouverte', 'r-globe-mer-couchant', 'r-escalier-lanternes', 'r-trois-cartes', 'r-cerf',
               'r-papillon-lotus'],
    'quete': ['r-lion-gardien-blanc', 'r-boussole', 'r-medaillon-montagne', 'r-phenix-dore', 'r-porte-de-lune',
              'r-miroir-orne', 'r-deux-meditants', 'r-yin-yang'],
    'apaise': ['r-fouet-matcha', 'r-marcheur', 'r-fenetre-pleine-lune', 'r-grues-en-coeur', 'r-fleur-magnolia',
               'r-pinceau-repose', 'r-livre-turquoise', 'r-cascade'],
    'lieu': ['r-pavillon-lotus', 'r-arbre-de-conscience', 'r-vague-rocher', 'r-monastere-himalaya', 'r-jardin-zen',
             'r-aurore-boreale', 'r-oasis-desert', 'r-pagode-doree'],
    'element': ['r-mousse-pousse', 'r-cascade', 'r-feu-de-pierre', 'r-plume-blanche', 'r-planete-anneaux'],
    'pratique': ['r-carte-pleine-lune', 'r-souffle-profil', 'r-conque', 'r-marcheur', 'r-plume-encrier', 'r-pousse-debut'],
    'obstacle': ['r-tourbillon-eau', 'r-coeur-quartz', 'r-etirement', 'r-chat-endormi', 'r-sablier'],
    'phrase': ['r-parasol', 'r-vague-rocher', 'r-empreintes-bouddha', 'r-mala-brun', 'r-pousse-sur-rocher', 'r-galets',
               'r-labyrinthe', 'r-bol-a-matcha'],
}
# Conseil « façon de méditer » déjà donné par le conseil du symbole (rang d'option de « pratique ») : on ne le répète pas.
DOUBLONS = {'triskele': 3, 'enso': 4, 'om': 2, 'mandala': 0, 'fleur': 0, 'roue': 1}
PROCHE = 0.9   # « tout près de toi » : le 2ᵉ du classement a au moins 90 % des points du 1er (3 bilans sur 10) (phrase outil.symboles[k].proche)
# Couleurs des perles de la question « couleur », dans l'ordre de ses options (or, rose, bleu nuit, vert, rouge, turquoise,
# violet, noir et blanc de l'encre) : dessinées en CSS par symboles.js
PERLES = ['#d9a93c', '#ec8fb0', '#22336f', '#3f9a57', '#c0262f', '#1fb0ad', '#8452bd', 'encre']

# « Pourquoi ce symbole ? » : (groupe, clé du texte dans outil.symboles[k].pq, condition) — groupe 0 : ce que tu vis et
# cherches ; groupe 1 : ce qui t'attire. Une phrase au plus par groupe (la première vraie : ordre = importance). Une seule
# question par condition (« o:ID=a,b », ou des « | ») : le repli se déduit en niant chaque atome.
POURQUOI = {
    'lotus': [(0, 'renouveau', 'o:besoin=6|o:moment=2'), (0, 'fleurir', 'o:phrase=4'), (0, 'porte', 'o:quete=4'),
              (1, 'image', 'o:image=0'), (1, 'eau', 'o:apaise=7'), (1, 'lac', 'o:lieu=0')],
    'roue': [(0, 'pas', 'o:phrase=2'), (0, 'boussole', 'o:quete=1'), (0, 'choix', 'o:moment=3'),
             (1, 'forme', 'o:forme=0'), (1, 'lire', 'o:apaise=6'), (1, 'or', 'o:couleur=0')],
    'noeud': [(0, 'lien', 'o:besoin=4'), (0, 'fil', 'o:quete=6'), (0, 'relie', 'o:phrase=3'),
              (1, 'forme', 'o:forme=1'), (1, 'proches', 'o:apaise=3'), (1, 'himalaya', 'o:lieu=3')],
    'enso': [(0, 'imparfait', 'o:phrase=7'), (0, 'miroir', 'o:quete=5'), (0, 'calme', 'o:besoin=0,7'),
             (1, 'image', 'o:image=5'), (1, 'geste', 'o:apaise=0'), (1, 'jardin', 'o:lieu=4')],
    'unalome': [(0, 'clarte', 'o:besoin=3'), (0, 'changement', 'o:moment=5'), (0, 'detours', 'o:phrase=6'),
                (1, 'forme', 'o:forme=2'), (1, 'ciel', 'o:element=4'), (1, 'encre', 'o:couleur=7')],
    'om': [(0, 'calme', 'o:besoin=0'), (0, 'centre', 'o:phrase=5'),
           (1, 'forme', 'o:forme=5'), (1, 'son', 'o:pratique=2'), (1, 'temple', 'o:lieu=7')],
    'mandala': [(0, 'paisible', 'o:moment=4'), (0, 'centre', 'o:phrase=5'), (0, 'pensees', 'o:obstacle=0'),
                (1, 'forme', 'o:forme=3'), (1, 'creer', 'o:apaise=5'), (1, 'himalaya', 'o:lieu=3')],
    'arbre': [(0, 'racines', 'o:besoin=5'), (0, 'ancre', 'o:quete=2'), (0, 'corps', 'o:obstacle=2'),
              (1, 'image', 'o:image=1'), (1, 'foret', 'o:apaise=1'), (1, 'lieu', 'o:lieu=1')],
    'fleur': [(0, 'harmonie', 'o:quete=7'), (0, 'relie', 'o:phrase=3'), (0, 'paisible', 'o:moment=4'),
              (1, 'forme', 'o:forme=4'), (1, 'beaute', 'o:apaise=4'), (1, 'air', 'o:element=3')],
    'hamsa': [(0, 'abri', 'o:besoin=2'), (0, 'bouclier', 'o:quete=0'), (0, 'phrase', 'o:phrase=0'),
              (1, 'image', 'o:image=3'), (1, 'turquoise', 'o:couleur=5'), (1, 'oasis', 'o:lieu=6')],
    'lune': [(0, 'repos', 'o:besoin=7'), (0, 'fin', 'o:moment=1'), (0, 'cycles', 'o:phrase=1'),
             (1, 'image', 'o:image=2'), (1, 'nuit', 'o:apaise=2'), (1, 'aurores', 'o:lieu=5')],
    'triskele': [(0, 'elan', 'o:besoin=1'), (0, 'etincelle', 'o:quete=3'), (0, 'commencement', 'o:moment=0'),
                 (1, 'image', 'o:image=4'), (1, 'falaise', 'o:lieu=2'), (1, 'feu', 'o:element=2')],
}
# Outils du site proposés au résultat (2 au plus, dans cet ordre) : selon la façon de méditer, puis ce qui disperse.
# Le dernier, sans condition, complète quand une seule autre ligne reste. Textes : outil.outils[k] = [nom, ligne].
OUTILS = [('mandala', 'o:pratique=0'), ('respiration', 'o:pratique=1|o:obstacle=0'), ('sons', 'o:pratique=2'),
          ('minuteur', 'o:pratique=3|o:obstacle=4'), ('programme', 'o:pratique=5'), ('humeur', 'o:obstacle=1|o:pratique=4'),
          ('bodyscan', 'o:obstacle=2'), ('calcsommeil', 'o:obstacle=3'), ('sphere', '')]
BIB = 'bibliotheque'   # id de la section d'article qui reçoit la bibliothèque des 12 symboles (jamais la 2e section : photo)

CSS = """
.sy-scene{position:relative;width:min(100%,330px);aspect-ratio:1;margin:0 auto 10px}
.sy-scene::before{content:"";position:absolute;inset:9%;border-radius:50%;border:1px dashed rgba(212,175,106,.26)}
.sy-halo{position:absolute;inset:18%;border-radius:50%;background:radial-gradient(circle at 50% 45%,rgba(243,217,164,.30),rgba(212,175,106,.08) 55%,rgba(10,10,20,0) 72%);animation:sy-souffle 9s ease-in-out infinite}
.sy-ronde{list-style:none;margin:0;padding:0;position:absolute;inset:0;animation:sy-tour 150s linear infinite}
.sy-ronde li{position:absolute;left:50%;top:50%;width:13.5%;aspect-ratio:1;margin:-6.75%;transform:rotate(var(--a)) translateY(-306%) rotate(calc(-1 * var(--a)))}
.sy-ronde li>span{display:block;width:100%;height:100%;animation:sy-tour 150s linear infinite reverse}
.sy-ronde img{display:block;width:100%;height:100%;object-fit:contain;opacity:.72;filter:drop-shadow(0 2px 3px rgba(0,0,0,.45));transition:opacity .8s,filter .8s,transform .8s}
.sy-ronde li.on img{opacity:1;transform:scale(1.18);filter:drop-shadow(0 0 7px rgba(243,217,164,.85))}
.sy-coeur{position:absolute;inset:23%}
.sy-coeur img,.sy-r-img img.sy-grand{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 6px 14px rgba(0,0,0,.45));transition:opacity .9s ease,transform 1.2s cubic-bezier(.2,.7,.3,1),filter 1.2s ease}
.sy-coeur img.cache{opacity:0;transform:scale(.92);filter:blur(3px) drop-shadow(0 6px 14px rgba(0,0,0,.45))}
.sy-anneau{position:absolute;inset:-7%;width:114%;height:114%;fill:none;stroke:#E8C98A;stroke-width:.7;stroke-linecap:round;opacity:.55;filter:drop-shadow(0 0 2px rgba(243,217,164,.9));transform:rotate(-90deg)}
.sy-anneau circle{stroke-dasharray:100 100}
.sy-anneau.trace circle{animation:sy-trace 1.6s cubic-bezier(.45,.05,.3,1) both}
.sy-eclat{position:absolute;inset:0;pointer-events:none;-webkit-mask:var(--m) center/contain no-repeat;mask:var(--m) center/contain no-repeat;background:linear-gradient(105deg,rgba(255,244,214,0) 38%,rgba(255,244,214,.8) 50%,rgba(255,244,214,0) 62%) 160% 0/260% 100% no-repeat;mix-blend-mode:screen;opacity:0}
.sy-eclat{display:none}
.sy-eclat.go{display:block;animation:sy-eclat 1.5s ease-out .35s both}
.sy-r-img .sy-anneau{inset:0;width:100%;height:100%;opacity:.6}
@keyframes sy-tour{to{transform:rotate(360deg)}}
@keyframes sy-souffle{0%,100%{transform:scale(.9);opacity:.8}50%{transform:scale(1.06);opacity:1}}
@keyframes sy-trace{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
@keyframes sy-eclat{0%{opacity:1;background-position:160% 0}100%{opacity:1;background-position:-70% 0}}
@keyframes sy-flotte{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}
@keyframes sy-entre{from{opacity:0;transform:scale(.86);filter:blur(4px) drop-shadow(0 6px 14px rgba(0,0,0,.45))}to{opacity:1;transform:none}}
.sy .ot-pc-intro .ot-h{font-size:clamp(27px,3.6vw,38px)}
.sy .ot-pc-q{position:relative;isolation:isolate}
.sy-fili{position:absolute;z-index:-1;right:-8px;top:34px;width:min(42%,230px);aspect-ratio:1;object-fit:contain;opacity:.16;pointer-events:none;filter:saturate(.8);transition:opacity .7s}
.sy-fili.vide{opacity:0}
.sy .ot-pc-opts label .sy-oi{flex:0 0 36px;width:36px;height:36px;margin:-4px -2px;display:flex;align-items:center;justify-content:center}
.sy-oi img{width:36px;height:36px;object-fit:contain;filter:drop-shadow(0 2px 3px rgba(0,0,0,.4))}
@media(max-width:479.98px){.sy .ot-pc-opts label .sy-oi{flex-basis:32px;width:32px;height:32px}.sy-oi img{width:32px;height:32px}}
.sy-perle{display:block;width:24px;height:24px;border-radius:50%;background:radial-gradient(circle at 34% 30%,rgba(255,255,255,.9) 0 7%,rgba(255,255,255,.25) 18%,rgba(255,255,255,0) 40%),radial-gradient(circle at 50% 55%,var(--c) 42%,var(--d) 100%);box-shadow:0 2px 5px rgba(0,0,0,.45),inset 0 -2px 4px rgba(0,0,0,.35)}
.sy-perle.encre{background:radial-gradient(circle at 34% 30%,rgba(255,255,255,.9) 0 7%,rgba(255,255,255,0) 30%),linear-gradient(135deg,#f3ede2 0 47%,#121214 53%)}
.sy-r{max-width:820px}
.sy-r-tete{display:grid;grid-template-columns:minmax(0,240px) minmax(0,1fr);gap:10px 30px;align-items:center}
.sy-r-img{position:relative;aspect-ratio:1}
.sy-r-img::before{content:"";position:absolute;inset:2%;border-radius:50%;background:radial-gradient(circle,rgba(243,217,164,.28),rgba(212,175,106,.07) 55%,rgba(10,10,20,0) 72%)}
.sy-r-img::after{content:"";position:absolute;inset:6%;border-radius:50%;border:1px solid rgba(212,175,106,.16)}
.sy-rayons{position:absolute;inset:-4%;border-radius:50%;background:repeating-conic-gradient(from 0deg,rgba(243,217,164,.10) 0 4deg,rgba(243,217,164,0) 4deg 15deg);-webkit-mask:radial-gradient(circle,#000 30%,transparent 70%);mask:radial-gradient(circle,#000 30%,transparent 70%);animation:sy-tour 90s linear infinite}
.sy-r-img .sy-pose{position:absolute;inset:9%}
.sy-r-img .sy-pose.vit{animation:sy-flotte 7s ease-in-out 2.2s infinite}
.sy-r-img img.sy-grand.entre{animation:sy-entre 1.3s cubic-bezier(.2,.7,.3,1) both}
.sy-r .ot-r-h{font-size:clamp(34px,4.4vw,48px)}
.sy-trad{font:600 12px/1.3 'Avenir Next',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--dim);margin:-4px 0 12px}
.sy-pq{margin-top:10px}
.sy-pq b{color:var(--gold);font-weight:600}
.sy-fiche{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:22px 0 0}
.sy-fiche>div{padding:16px 18px;border-radius:18px;border:1px solid var(--line);background:rgba(255,255,255,.025)}
.sy-fiche dt{font:600 11.5px/1.25 'Avenir Next',sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin:0 0 8px}
.sy-fiche dd{margin:0;font-size:15.5px;line-height:1.6;color:var(--ink)}
.sy-fiche .sy-int{border-color:rgba(212,175,106,.5);background:radial-gradient(120% 120% at 0% 0%,rgba(212,175,106,.14),rgba(212,175,106,.03) 70%)}
.sy-fiche .sy-int dd{font:500 clamp(20px,2.3vw,23px)/1.35 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sy-fiche .sy-int dd.sy-soir{margin-top:12px;padding-top:11px;border-top:1px solid rgba(212,175,106,.28);font:normal 15px/1.55 'Avenir Next',sans-serif;color:var(--ink)}
.sy-soir b{display:block;font:600 11.5px/1.25 'Avenir Next',sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin:0 0 5px}
.sy-fiche .sy-cs{grid-column:1/-1}
.sy-fiche .sy-cs .ot-r-l{margin:0}
.sy-r .ot-pc-fin{justify-content:flex-start;margin:18px 0 0}
.sy-proche-p{margin:0 0 10px}
.sy-pr{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px;padding:0;list-style:none}
.sy-pr a{display:inline-flex;align-items:center;gap:10px;min-height:44px;padding:4px 16px 4px 6px;border-radius:99px;border:1px solid var(--line);color:var(--ink)!important;text-decoration:none;font-size:14.5px}
.sy-pr a:hover{border-color:var(--gold)}
.sy-pr img{width:36px;height:36px;object-fit:contain;flex:0 0 36px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.4))}
.sy-pr em{font-style:normal;color:var(--dim);font-size:13px}
.sy-outils span{display:flex;flex-direction:column;line-height:1.25}
.sy-outils b{font-weight:600}
.pl-art .sy-bib{list-style:none;padding:0;margin:20px 0 26px;display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:12px}
.pl-art .sy-bib li{position:relative;margin:0;padding:18px 18px 16px;border-radius:20px;border:1px solid var(--line);background:radial-gradient(90% 70% at 50% 0%,rgba(212,175,106,.09),rgba(255,255,255,.015) 70%);scroll-margin-top:90px}
.pl-art .sy-bib li:target{border-color:var(--gold);box-shadow:0 0 0 1px rgba(212,175,106,.4)}
.pl-art .sy-bib .sy-vign{position:relative;display:block;width:92px;height:92px;margin:0 0 10px}
.pl-art .sy-bib .sy-vign::before{content:"";position:absolute;inset:-6%;border-radius:50%;background:radial-gradient(circle,rgba(243,217,164,.22),rgba(10,10,20,0) 68%)}
.pl-art .sy-bib img{position:relative;display:block;width:92px;height:92px;max-width:none;margin:0;border:0;border-radius:0;background:none;object-fit:contain;filter:drop-shadow(0 4px 8px rgba(0,0,0,.45))}
.pl-art .sy-bib .sy-vign.attend img{opacity:0;transform:scale(.86)}
.pl-art .sy-bib .sy-vign.vu img{animation:sy-entre 1.1s cubic-bezier(.2,.7,.3,1) both}
.pl-art .sy-bib h3{font:600 23px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;margin:0 0 4px}
.pl-art .sy-bib .sy-trad{margin:0 0 10px}
.pl-art .sy-bib p{font-size:15px;line-height:1.6;margin:0 0 8px}
.pl-art .sy-bib p b{color:var(--ink);font-weight:600}
/* tour 3 (12-12) : « Symbole du jour » sous « Commencer » */
.sy-jour{display:flex;align-items:flex-start;gap:14px;max-width:470px;margin:20px auto 0;padding:13px 16px 12px 13px;box-sizing:border-box;text-align:left;
 border-radius:18px;border:1px solid rgba(212,175,106,.3);background:radial-gradient(120% 90% at 0% 0%,rgba(243,217,164,.09),rgba(255,255,255,.015) 65%)}
.sy-jour-i{flex:none;position:relative;width:58px;height:58px}
.sy-jour-i::before{content:"";position:absolute;inset:-10%;border-radius:50%;background:radial-gradient(circle,rgba(243,217,164,.26),rgba(10,10,20,0) 68%)}
.sy-jour-i img{position:relative;display:block;width:58px;height:58px;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.45))}
.sy-jour-x{flex:1;min-width:0}
.sy-jour-k{margin:0;font:600 10.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold,#D4AF6A)}
.sy-jour-n{margin:3px 0 0;font:600 20px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sy-jour-t{display:block;margin:2px 0 0;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--muted)}
.sy-jour-in{margin:8px 0 0;font:italic 500 16.5px/1.4 'Cormorant Garamond',Georgia,serif;color:var(--ink)}
.sy-jour-b{margin:9px 0 0;padding:4px 0;border:0;background:none;color:var(--gold,#D4AF6A);font:600 13px/1.3 'Avenir Next',sans-serif;cursor:pointer;
 display:inline-flex;align-items:center;gap:6px}
.sy-jour-b::after{content:"";width:6px;height:6px;border-right:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:translateY(-2px) rotate(45deg);transition:transform .2s}
.sy-jour-b[aria-expanded=true]::after{transform:translateY(1px) rotate(-135deg)}
.sy-jour-b:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px;border-radius:4px}
.sy-jour-s p{margin:6px 0 0;font-size:14.5px;line-height:1.55;color:var(--ink)}
.sy-jour-s a{display:inline-block;margin-top:6px;font-size:13.5px;color:var(--gold,#D4AF6A)}
@media(max-width:420px){.sy-jour{gap:11px;padding:12px 13px 11px 11px}.sy-jour-i,.sy-jour-i img{width:48px;height:48px}.sy-jour-n{font-size:19px}}
@media(prefers-reduced-motion:reduce){.sy-jour-b::after{transition:none}}
@media(max-width:700px){.sy-r-tete{grid-template-columns:1fr;justify-items:center;text-align:center}.sy-r-img{width:min(64vw,230px)}
 .sy-fiche{grid-template-columns:1fr}.sy-r .ot-pc-fin{justify-content:center}.sy-fili{right:50%;transform:translateX(50%);top:70px;width:74%;opacity:.1}
}
@media(max-width:420px){.sy-scene{width:min(100%,300px)}}
@media(prefers-reduced-motion:reduce){.sy-halo,.sy-ronde,.sy-ronde li>span,.sy-rayons,.sy-r-img .sy-pose.vit{animation:none}.sy-fili,.sy-coeur img{transition:none}
 .sy-anneau.trace circle,.sy-eclat.go,.sy-r-img img.sy-grand.entre,.pl-art .sy-bib .sy-vign.vu img{animation:none}}
@media print{.sy-scene,.sy-fili{display:none}.pl-art .sy-bib .sy-vign img{opacity:1!important;transform:none!important}}
"""


def image(c, cle, cls, taille, sizes, nosm=True, prio=False):
    """Image peinte d'un symbole, décrite dans la langue de la page (texte alternatif et titre)."""
    x = c.o['symboles'][cle]; b = BASE + IMAGES[cle]
    charge = ' fetchpriority="high"' if prio else ' loading="lazy"'
    return (f'<img class="{cls}" src="{b}.webp" srcset="{b}-96.webp 96w, {b}.webp 220w" sizes="{sizes}" width="{taille}" '
            f'height="{taille}" alt="{c.E(x["alt"])}" title="{c.E(x["titre"])}"{charge} decoding="async"'
            f'{" data-nosm" if nosm else ""} data-sy="{cle}">')


def repli(conds):
    """Condition vraie quand aucune des conditions n'est vraie (chacune n'a que des atomes reliés par « | »)."""
    return ' & '.join('!' + a.strip() for si in conds for a in si.split('|'))


def pourquoi_html(c, k):
    o, E = c.o, c.E
    T = o['symboles'][k].get('pq', {})
    lignes = [(g, cle, si) for g, cle, si in POURQUOI[k] if T.get(cle)]
    grp = ''.join('<span data-garde="1">' + ''.join(f'<span data-si="{E(si)}">{c.R(T[cle])} </span>' for g, cle, si in lignes if g == n)
                  + '</span>' for n in (0, 1))
    rp = repli([si for _, _, si in lignes])
    return (f'<p class="ot-r-p sy-pq" data-echo="2"><b>{E(o["pq_t"])}</b><span data-echo-ici></span> {grp}'
            + (f'<span data-si="{E(rp)}">{c.R(o["pq_repli"])}</span>' if rp else '') + '</p>')


def conseils_communs(c):
    """Les conseils selon la façon de méditer, puis ce qui disperse : les mêmes pour les douze symboles, écrits une seule fois."""
    o, hors = c.o, {}
    for k, j in DOUBLONS.items(): hors.setdefault(j, []).append(f' & !cle:{k}')
    return (''.join(f'<li data-si="o:pratique={j}{"".join(hors.get(j, []))}" data-echo="1">{c.R(t)}</li>'.replace(' & ', ' &amp; ') for j, t in enumerate(o['conseils_pratique']))
            + ''.join(f'<li data-si="o:obstacle={j}" data-echo="1">{c.R(t)}</li>' for j, t in enumerate(o['conseils_obstacle'])))


def conseils_html(c, k):
    return f'<ul class="ot-r-l" data-garde="3"><li>{c.R(c.o["symboles"][k]["conseil"])}</li><li data-bloc-ici="conseils"></li></ul>'


def outils_html(c):
    o, E = c.o, c.E
    out = ''
    for k, si in OUTILS:
        h = c.chemin(k)
        if not h or k not in o.get('outils', {}): continue
        nom, ligne = o['outils'][k]
        attr = f' data-si="{E(si)}"' if si else ''
        out += (f'<li{attr}><a href="{h}">{c.icone(k, taille=36, lang=c.lang)}'
                f'<span><b>{E(nom)}</b><em>{E(ligne)}</em></span></a></li>')
    return f'<p class="ot-r-t">{E(o["outils_t"])}</p><ul class="sy-pr sy-outils" data-garde="2">{out}</ul>' if out else ''


def resultat(c, cle):
    o, E = c.o, c.E
    x = o['symboles'][cle]
    return (f'<div class="ot-r sy-r" data-sy="{cle}"><div class="sy-r-tete"><div class="sy-r-img"><span class="sy-rayons" aria-hidden="true"></span>'
            f'<svg class="sy-anneau" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><circle cx="50" cy="50" r="49" pathLength="100"/></svg>'
            f'<span class="sy-pose">{image(c, cle, "sy-grand", 220, "(max-width: 700px) 64vw, 240px")}</span></div>'
            f'<div><p class="ot-k">{E(o["eyebrow"])}</p><p class="ot-r-h"><em>{E(x["titre"])}</em></p><p class="sy-trad">{E(x["trad"])}</p>'
            f'<p class="ot-r-p">{c.R(x["sens"])}</p>{pourquoi_html(c, cle)}</div></div><div data-bloc-ici="liens"></div>'
            f'<dl class="sy-fiche"><div><dt>{E(o["origine_t"])}</dt><dd>{c.R(x["origine"])}</dd></div>'
            f'<div class="sy-int"><dt>{E(o["intention_t"])}</dt><dd>{E(x["intention"])}</dd>'
            f'<dd class="sy-soir"><b>{E(o["soir_t"])}</b>{c.R(x["soir"])}<span data-medis-un> {c.R(o["soir_m"]).replace("{m}", "<a data-medis-lien></a>")}</span></dd></div>'
            f'<div class="sy-cs"><dt>{E(o["conseils_t"])}</dt><dd>{conseils_html(c, cle)}</dd></div></dl>'
            + sq.bloc_html(c, o['seances_t'], o['seances_p'])
            + f'<div class="sy-proches" data-proches hidden><p class="ot-r-t">{E(o["proches_t"])}</p><ul class="sy-pr"></ul></div><div data-appris hidden></div>'
            f'<div data-bloc-ici="outils"></div>{c.bloc_app(o["app"])}</div>')


def bibliotheque(c):
    o, E = c.o, c.E
    cartes = ''.join(
        f'<li id="sy-{k}"><span class="sy-vign">{image(c, k, "sy-bi", 96, "92px", nosm=False)}</span><h3>{E(o["symboles"][k]["titre"])}</h3>'
        f'<p class="sy-trad">{E(o["symboles"][k]["trad"])}</p><p>{c.R(o["symboles"][k]["sens"])}</p>'
        f'<p><b>{E(o["origine_t"])}{" :" if c.lang == "fr" else ":"}</b> {c.R(o["symboles"][k]["origine"])}</p></li>'
        for k in ORDRE)
    return f'<ul class="sy-bib">{cartes}</ul>'


def widget(c):
    o, E = c.o, c.E
    # la bibliothèque des 12 symboles se pose dans la section d'article « bibliotheque » (avant ses paragraphes « p »)
    for i, x in enumerate(c.d.get('sections', [])):
        if x.get('id') == BIB and i != 1:
            x['_avant'] = (f'<p>{c.R(x["bib_intro"])}</p>' if x.get('bib_intro') else '') + bibliotheque(c)
    ronde = ''.join(f'<li style="--a:{round(360 * i / 12)}deg"><span>{image(c, k, "sy-ri", 96, "48px")}</span></li>' for i, k in enumerate(ORDRE))
    scene = (f'<div class="sy-scene" aria-hidden="true"><span class="sy-halo"></span><ol class="sy-ronde">{ronde}</ol>'
             f'<div class="sy-coeur"><svg class="sy-anneau" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><circle cx="50" cy="50" r="47" pathLength="100"/></svg>'
             f'{image(c, "lotus", "sy-ci", 220, "170px", prio=True)}<span class="sy-eclat"></span></div></div>')
    pc = c.parcours(o['intro_t'], o['intro_p'], o['go'], {k: resultat(c, k) for k in ORDRE}, o.get('meta', ()))
    marque = 'data-ecran="intro">'
    pc = pc.replace(marque, marque + scene, 1) if marque in pc else scene + pc
    # écrits une seule fois dans la page, recopiés dans le résultat par parcours.js : les liens, les conseils, les outils et les séances
    communs = (sq.bloc_commun('liens', sq.liens_html(c, LIENS, o['liens_rep_t'], une=True)) + sq.bloc_commun('conseils', conseils_communs(c))
               + sq.bloc_commun('outils', outils_html(c)) + sq.liste_html(c, REGLES, BASES))
    return f'<div class="sy">{pc}{communs}</div>'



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
    for (qid, pts), x in zip(QUESTIONS, o['questions']):
        ops = [{'t': t, 'p': p} for t, p in zip(x['o'], pts)]
        for j, op in enumerate(ops):
            if qid in ICONES_OPTIONS: op['ic'] = ICONES_OPTIONS[qid][j]
            elif qid in ('image', 'forme'): op['ic'] = BASE + IMAGES[max(op['p'], key=op['p'].get)] + '-96.webp'
        qs.append({'id': qid, 'q': x['q'], 'ic': ICONES[qid], **({'aide': x['aide']} if x.get('aide') else {}), **({'savais': x['savais']} if x.get('savais') else {}),
                   **({'court': x['court']} if x.get('court') else {}), 'options': ops})
    S = o['symboles']
    # images des douze symboles (réponses « image » et « forme ») : leur description de la bibliothèque
    sy = {BASE + IMAGES[k] + '-96.webp': S[k]['alt'] for k in ORDRE}
    return {'parcours': {'mode': 'profil', 'questions': qs, 'profils': {k: {'nom': S[k]['nom']} for k in ORDRE},
                         'icones': descriptions_icones(c, qs, sy),
                         'partage': o['partage'], 'n_classement': 3,
                         'medis': sq.config(c, REGLES, BASES, niv=DEBUT, minutes=PRESSE, vise=VISE, mix=MIX, exclus=EXCLUS_SEANCES, nomme=True)},
            'symboles': {'ordre': ORDRE, 'titres': {k: S[k]['titre'] for k in ORDRE}, 'images': {k: BASE + IMAGES[k] for k in ORDRE}, 'alts': {k: S[k]['alt'] for k in ORDRE},
                         'proche': {k: S[k]['proche'] for k in ORDRE if S[k].get('proche')}, 'seuil': PROCHE, 'perles': PERLES,
                         # tour 3 : « Symbole du jour » (HTML déjà échappé, typographie de la langue)
                         'trads': {k: S[k]['trad'] for k in ORDRE}, 'sens': {k: c.R(S[k]['sens']) for k in ORDRE},
                         'intentions': {k: c.E(S[k]['intention']) for k in ORDRE}},
            't': {**{k: o[k] for k in ('voir_resultat', 'revoir', 'jour_t', 'jour_b', 'jour_moins', 'jour_bib') if k in o}, **libelles_savais(o)}}


def libelles_savais(o):
    """« Le savais-tu ? » et « Ce que tu as appris » : le JSON de l'outil peut remplacer les libellés communs (COMMUN)."""
    return {k: o[k] for k in ('savais_t', 'appris_t', 'appris_p') if o.get(k)}
