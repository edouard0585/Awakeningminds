# -*- coding: utf-8 -*-
"""Météo des émotions (08-12-2026) : la personne choisit son temps intérieur (8 ciels dessinés en SVG, animés tout doucement),
précise l'émotion (30 mots, ceux du ciel choisi d'abord), règle l'intensité (le ciel réagit au curseur) et dit ce dont elle a
besoin. Elle reçoit un petit programme en 3 temps : maintenant (1 minute de souffle ici, ou un outil du site), aujourd'hui
(un geste simple : les conseils de l'Oracle de l'app), ce soir (trois séances de l'app, comme les trois cartes de l'Oracle).
Historique de la semaine dans ce navigateur (bande de petites météos), partage pudique (le ciel seul, jamais l'émotion).

Repris de l'app (~/MindExplorerOffline, sans la modifier) : familles de l'Oracle et leurs séances (src/lib/oracleFamilles.ts),
leurs messages (réécrits sans accord de genre quand il le fallait), conseils du jour par thème (src/data/oracleConseilsTextes.ts,
THEMES et FAMILLE_THEME). Séances : seulement des id du catalogue (~/Documents/outils-meditadream-0812/catalogue.txt).
Script : assets/outils/humeur.js. Textes : _tools/outils/humeur_<langue>.json (clé « outil »).

11-12 (« refais vraiment tous les dessins… bien plus joli, coloré, réaliste ») : les 8 ciels sont repeints (nuages peints en
demi-sphères éclairées, arc-en-ciel, voiles de brume, éclair, pluie en traînées de lumière, soleil doré et lune d'argent de l'app,
feuilles de l'app dans le vent, halo coloré propre à chaque ciel), icônes des besoins et du programme reprises de l'app.
Images : assets/outils/humeur/ (fabrication : ~/Documents/outils-meditadream-0812/travail/visuels/humeur/fabriquer_ciels.py).
assets/outils/humeur/ciel-vivant.js met les ciels en pause hors de l'écran ou quand l'onglet est caché.

11-12 (soir, « mettre plus de questions pour le mood check […] que la personne trouve les questions utiles ») : onze questions au
lieu de quatre. Après le ciel, le mot et sa force viennent QUESTIONS (corps, origine, énergie, nuit, entourage, temps, ce qui
aide), puis le besoin. Chaque réponse change le bilan (humeur.js, resultat) : geste du corps et outil de « maintenant », conseil
et second outil d'« aujourd'hui », séances et outil du soir ; deux phrases « pourquoi ce programme » reprennent les réponses.
Icônes peintes de l'app : assets/outils/icones/q-*.webp (144 px ; travail/humeur/icones/faire_icones.py). Les météos notées
avant ce jour (sans ces réponses) se relisent comme avant."""

SEANCES_THEME = ['emotionalGrowth', 'shadow', 'fourMin', 'corps07']   # 18-12 : les émotions (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'rappel', 'humeur', 'humeur/ciel-vivant']   # rappel : tour 3 (12-12), le rappel du soir

CIELS = ['soleil', 'eclaircies', 'arcenciel', 'nuages', 'brouillard', 'pluie', 'orage', 'vent']

# Mots proposés d'abord pour chaque ciel (les autres restent à un clic, « Voir d'autres mots »)
SUGG = {
    'soleil': ['joie', 'enthousiasme', 'fierte', 'gratitude', 'tendresse', 'serenite'],
    'eclaircies': ['soulagement', 'espoir', 'serenite', 'curiosite', 'gratitude', 'nostalgie'],
    'arcenciel': ['emerveillement', 'gratitude', 'soulagement', 'joie', 'tendresse', 'espoir'],
    'nuages': ['fatigue', 'ennui', 'nostalgie', 'deception', 'doute', 'decouragement', 'vide'],
    'brouillard': ['confusion', 'doute', 'vide', 'fatigue', 'inquietude', 'solitude'],
    'pluie': ['tristesse', 'chagrin', 'deception', 'solitude', 'culpabilite', 'decouragement'],
    'orage': ['colere', 'frustration', 'stress', 'tropplein', 'angoisse', 'peur'],
    'vent': ['agitation', 'inquietude', 'stress', 'tropplein', 'frustration', 'enthousiasme'],
}

# 30 émotions : (thème du conseil du jour, lourde, positive, outil « me calmer », séances de l'app, la plus juste d'abord).
# Séances : familles de l'Oracle de l'app (stress, tristesse, colère, peur, joie, gratitude…), limitées au catalogue.
EMOS = {
    'joie': ('joie', 0, 1, None, ['croiss03', '4minut03', '4minut02', 'guides01', 'lieux07']),
    'serenite': ('calme', 0, 1, None, ['4minut05', 'lieux02', 'corps05', 'guides05', 'corps01']),
    'gratitude': ('gratitude', 0, 1, None, ['croiss03', '4minut03', 'tradi04', 'guides01', 'cons06']),
    'enthousiasme': ('joie', 0, 1, None, ['chi04', 'chi03', 'croiss03', 'croiss07']),
    'fierte': ('estime', 0, 1, None, ['croiss09', 'croiss03', '4minut03', 'croiss07']),
    'tendresse': ('relations', 0, 1, None, ['croiss04', 'cons06', 'croiss02', 'tradi03']),
    'soulagement': ('calme', 0, 1, None, ['4minut05', 'corps05', 'lieux02', 'croiss03']),
    'espoir': ('motivation', 0, 1, None, ['croiss07', 'consci07', '4minut10', 'guides02']),
    'curiosite': ('nature', 0, 1, None, ['appren07', 'miniav02', 'visual02', 'tradi05']),
    'emerveillement': ('nature', 0, 1, None, ['lieux07', 'lieux04', 'tradi05', 'lieux06']),
    'fatigue': ('fatigue', 0, 0, None, ['4minut05', 'corps04', 'chi01', 'corpsc01', '4minut10']),
    'ennui': ('motivation', 0, 0, None, ['4minut10', 'appren07', 'miniav02', 'chi04']),
    'nostalgie': ('tristesse', 0, 0, None, ['4minut02', 'miniav01', 'consci04', 'croiss01']),
    'doute': ('estime', 0, 0, None, ['croiss08', 'croiss09', '4minut07', 'consci07']),
    'confusion': ('pensees', 0, 0, None, ['appren03', 'appren05', 'buddhi03', 'croiss08']),
    'vide': ('tristesse', 1, 0, None, ['4minut01', 'croiss01', 'croiss02', 'consci06']),
    'decouragement': ('motivation', 1, 0, None, ['4minut10', '4minut09', 'croiss07', 'croiss09']),
    'tristesse': ('tristesse', 1, 0, None, ['croiss01', '4minut08', 'croiss02', '4minut02', 'cons06']),
    'chagrin': ('blessures', 1, 0, None, ['croiss01', '4minut08', 'croiss05', 'ombre01']),
    'deception': ('tristesse', 0, 0, None, ['4minut08', 'croiss01', 'croiss05']),
    'solitude': ('solitude', 1, 0, None, ['croiss04', 'cons06', 'croiss02', 'ombre07']),
    'culpabilite': ('culpabilite', 1, 0, None, ['ombre04', 'ombre01', 'croiss05', 'tradi10']),
    'inquietude': ('peur', 0, 0, 'respiration', ['4minut04', '4minut01', 'ombre03', 'croiss08']),
    'stress': ('stress', 0, 0, 'respiration', ['4minut04', '4minut05', 'corps01', '4minut01', 'guides05']),
    'tropplein': ('stress', 1, 0, 'respiration', ['4minut04', '4minut01', 'corps01', '4minut05']),
    'angoisse': ('peur', 1, 0, 'respiration', ['corps07', '4minut04', '4minut01', 'corps01']),
    'peur': ('peur', 1, 0, 'respiration', ['ombre03', '4minut01', 'buddhi08', 'shaman03']),
    'colere': ('colere', 0, 0, 'jacobson', ['4minut06', 'croiss05', 'ombre01', 'buddhi02']),
    'frustration': ('colere', 0, 0, 'jacobson', ['4minut06', '4minut04', 'tradi07', 'chi03']),
    'agitation': ('pensees', 0, 0, 'respiration', ['4minut04', 'appren05', 'chi03', 'buddhi03']),
}

# Icône de chaque mot (12-12), dans l'ordre d'EMOS
ICONES_EMOS = {'joie': 'r-soleil-dore', 'serenite': 'r-cygne', 'gratitude': 'r-mains-jointes',
               'enthousiasme': 'r-carpe-qui-saute', 'fierte': 'r-paon', 'tendresse': 'r-lapin-pleine-lune',
               'soulagement': 'r-mains-feuille-envol', 'espoir': 'r-pousse-sur-rocher', 'curiosite': 'r-cle-lotus',
               'emerveillement': 'r-aurore-boreale', 'fatigue': 'r-chat-endormi', 'ennui': 'r-sablier',
               'nostalgie': 'r-boite-a-musique', 'doute': 'r-globe-brume', 'confusion': 'r-labyrinthe',
               'vide': 'r-bol-cristal-blanc', 'decouragement': 'r-posture-enfant', 'tristesse': 'r-feuille-goutte',
               'chagrin': 'r-feuilles-ginkgo', 'deception': 'r-porte-rouge-fermee', 'solitude': 'r-grue-seule',
               'culpabilite': 'r-escargot', 'inquietude': 'r-tourbillon-eau', 'stress': 'r-vague-rocher',
               'tropplein': 'r-cascade', 'angoisse': 'r-noeud-sans-fin', 'peur': 'r-faon-lotus', 'colere': 'r-braises',
               'frustration': 'r-lion-de-pierre', 'agitation': 'r-libellule'}

# Besoins : outil du site pour « maintenant », rythme de la minute de souffle (inspire, expire en s), séances de l'app
BESOINS = {
    'calmer': ('respiration', [4, 6], ['4minut04', '4minut05', 'corps01', 'corps07', '4minut06', 'lieux02']),
    'comprendre': ('bodyscan', [5, 5], ['croiss01', 'appren03', 'appren05', 'ombre06', 'buddhi03', 'tradi01']),
    'reconforter': ('sons', [4, 6], ['croiss02', 'guides03', 'tradi07', 'ombre05', 'corps05', 'cons06']),
    'energie': ('sphere', [3, 3], ['chi01', 'corpsc01', '4minut10', 'chi04', 'chi03', '4minut01']),
    'savourer': ('minuteur', [5, 5], ['croiss03', '4minut03', '4minut02', 'guides01', 'lieux07', 'tradi04']),
}

# 11-12 (soir) : les sept questions ajoutées, dans l'ordre du parcours.
# (étape, clé du stockage, icône de la question (q-*), [(valeur, icône de la réponse)]). 12-12 (demande d'Edouard : une petite
# icône à côté de chaque réponse, en lien avec elle) : chaque réponse a son icône r-* (assets/outils/icones/, présentation
# commune de parcours.js), les échelles comprises, avec les séries du site : petite bougie → flamme (énergie), lunes (nuit,
# temps : plus pleine = plus). Table et planches : ~/Documents/outils-meditadream-0812/travail/quiz-icones-reponses/.
QUESTIONS = [
    ('corps', 'co', 'mains-lumiere', [('tete', 'r-buste-serein'), ('gorge', 'r-souffle-profil'), ('poitrine', 'r-mains-sur-coeur'),
                                      ('ventre', 'r-main-sur-ventre'), ('epaules', 'r-etirement'), ('partout', 'r-corps-allonge')]),
    ('decl', 'de', 'vague-rocher', [('travail', 'r-livre-et-plume'), ('relation', 'r-anneaux-lies'), ('corps', 'r-personne-debout'),
                                    ('nouvelle', 'r-parchemin'), ('pensees', 'r-tourbillon-eau'), ('flou', 'r-labyrinthe')]),
    ('energie', 'en', 'feu-de-pierre', [('plat', 'r-petite-bougie'), ('basse', 'r-lampe-a-beurre'), ('bonne', 'r-bougie-dans-un-verre'),
                                        ('vive', 'r-flamme-sur-lotus')]),
    ('nuit', 'nu', 'masque-de-nuit', [('bonne', 'r-lune-7'), ('correcte', 'r-lune-5'), ('courte', 'r-lune-2'), ('agitee', 'r-hibou')]),
    ('autour', 'au', 'carpes-koi', [('personne', 'r-face-a-la-montagne'), ('proches', 'r-grues-en-coeur'), ('monde', 'r-village-montagne'),
                                    ('dehors', 'r-chemin-de-pierre')]),
    ('temps', 'tp', 'sablier', [('1', 'r-lune-1'), ('5', 'r-lune-2'), ('15', 'r-lune-4')]),
    ('aide', 'ai', 'coffre-tresors', [('respirer', 'r-souffle-profil'), ('bouger', 'r-marcheur'), ('son', 'r-bol-chantant'),
                                      ('ecrire', 'r-plume-encrier'), ('parler', 'r-colombe'), ('silence', 'r-coussin-zafu')]),
]
ECHELLES = {'energie', 'nuit', 'temps'}   # une seule colonne, dans l'ordre de l'échelle
ETAPES = ['ciel', 'emo', 'force'] + [q[0] for q in QUESTIONS] + ['besoin', 'res']
Q_BESOIN = 'boussole'   # icône de la dernière question
# Ce que les réponses changent (une seule source pour les trois langues ; les textes sont dans outil.*)
AIDE_OUTIL = {'respirer': 'respiration', 'bouger': 'jacobson', 'son': 'sons', 'silence': 'minuteur'}   # outil de « maintenant »
DECL_OUTIL = {'travail': 'stress', 'relation': 'respiration', 'corps': 'bodyscan', 'nouvelle': 'minuteur', 'pensees': 'mandala',
              'flou': 'bodyscan'}                                                                    # second outil, « aujourd'hui »
NUIT_OUTIL = {'courte': 'calcsommeil', 'agitee': 'sommeil'}                                          # outil du soir
NUIT_IDS = {'courte': ['corpsc03', 'corps05'], 'agitee': ['corps05', 'corpsc03']}                    # première séance du soir
ENERGIE_IDS = {'plat': ['corps04', '4minut05'], 'basse': ['corps04', '4minut05'], 'vive': ['corps01', '4minut04']}
CORPS_IDS = {'tete': ['appren05', 'tradi02'], 'gorge': ['tradi07', 'corps02'], 'poitrine': ['croiss04', 'corps01'],
             'ventre': ['corps01', 'corps07'], 'epaules': ['corps05', '4minut05'], 'partout': ['appren01', 'corps01']}
ICONES = '/assets/outils/icones/q-'

import os

def _alts():
    """Descriptions des icônes peintes des questions (alt et title, par langue) : icones_questions.json, à côté de ce module."""
    import json as _j
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icones_questions.json'), encoding='utf-8') as f:
        return _j.load(f)


ICONES_ALT = _alts()


def q_img(c, nom, px, paresseux=True):
    """Balise d'une icône peinte : description de l'objet en alt et en title, dans la langue de la page."""
    d = c.E(ICONES_ALT[nom][c.lang])
    return (f'<img src="{ICONES}{nom}.webp" width="{px}" height="{px}" alt="{d}" title="{d}"'
            + (' loading="lazy"' if paresseux else '') + ' decoding="async" data-nosm>')

R_ICONES = '/assets/outils/icones/'


def r_img(c, nom, px):
    """Icône d'une réponse (r-*, présentation commune de parcours.js) : 72 px en 1x et 2x, 96 px en 3x ; description de
    l'objet peint (outil.icones du JSON de la langue) en alt et en title ; aria-hidden : la réponse garde son texte pour nom."""
    d = (c.o.get('icones') or {}).get(nom)
    if not d: raise ValueError(f'icône sans description ({c.lang}) : {nom}')
    d = c.E(d)
    return (f'<img src="{R_ICONES}{nom}.webp" srcset="{R_ICONES}{nom}.webp 2x, {R_ICONES}{nom}-3x.webp 3x" width="{px}" height="{px}" '
            f'alt="{d}" title="{d}" aria-hidden="true" loading="lazy" decoding="async" data-nosm>')

# Adresses des autres outils (plan.json, clé « url ») : servent tant que l'outil n'est pas encore construit
PLAN = {
    'sphere': {'fr': '/fr/outils/inspirer-expirer.html', 'en': '/en/tools/breathing-bubble.html', 'es': '/es/herramientas/inhala-exhala.html'},
    'sons': {'fr': '/fr/outils/bruit-blanc-sons-relaxants.html', 'en': '/en/tools/white-noise-nature-sounds.html', 'es': '/es/herramientas/ruido-blanco-sonidos-relajantes.html'},
    'bodyscan': {'fr': '/fr/outils/body-scan-guide.html', 'en': '/en/tools/guided-body-scan.html', 'es': '/es/herramientas/body-scan-guiado.html'},
    'jacobson': {'fr': '/fr/outils/relaxation-musculaire-progressive.html', 'en': '/en/tools/progressive-muscle-relaxation.html', 'es': '/es/herramientas/relajacion-muscular-progresiva.html'},
    'minuteur': {'fr': '/fr/outils/minuteur-en-ligne.html', 'en': '/en/tools/meditation-timer-online.html', 'es': '/es/herramientas/temporizador-online.html'},
}
SUFFIXE = {'minuteur': '#3'}
# Teinte de chaque ciel (la même que dans humeur.js) : halo des cartes et du widget
TEINTE = {'soleil': '243,200,110', 'eclaircies': '240,186,120', 'arcenciel': '206,164,240', 'nuages': '168,180,204',
          'brouillard': '190,186,214', 'pluie': '118,160,226', 'orage': '152,118,226', 'vent': '130,204,190'}   # le minuteur lit « #3 » : 3 minutes

CSS = """
.hu{position:relative;max-width:900px;margin:0 auto}
.hu-defs{position:absolute;width:0;height:0;overflow:hidden}
.hu-top{display:flex;align-items:center;gap:12px;margin:0 0 6px;min-height:42px}
.hu-ret{flex:none;width:42px;height:42px;border:1px solid var(--line);border-radius:50%;background:none;color:var(--ink);cursor:pointer;font-size:18px;line-height:1}
.hu-ret:hover{border-color:var(--gold);color:var(--gold)}
.hu-ret[hidden]{display:inline-flex!important;visibility:hidden}
.hu-pas{display:flex;gap:4px;list-style:none;margin:0;padding:0;flex:1;min-width:0}
.hu-pas li{flex:1;height:4px;border-radius:99px;background:rgba(255,255,255,.12);transition:background .3s}
.hu-pas li.on{background:linear-gradient(90deg,#b8934f,#F3D9A4)}
.hu-n{flex:none;font-size:13.5px;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.hu-e{outline:none;animation:hu-entre .45s ease both}
@keyframes hu-entre{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.hu-q{text-align:center;margin:10px 0 0}
.hu-q .ot-h{margin:0 0 6px}
.hu-aide{margin:0 auto;max-width:52ch;font-size:15px;line-height:1.5;color:var(--dim);text-align:center}
.hu fieldset{border:0;margin:0;padding:0;min-width:0}
.hu legend{padding:0;width:100%}
/* ciels */
.hu-ciels{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:20px 0 0}
.hu-ciels input,.hu-mots input,.hu-besoins input,.hu-choix input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.hu-ciels label{display:flex;flex-direction:column;align-items:center;gap:2px;height:100%;box-sizing:border-box;padding:10px 8px 14px;border:1px solid rgba(255,255,255,.12);border-radius:22px;
 cursor:pointer;background:rgba(255,255,255,.025);text-align:center;transition:border-color .2s,background .2s,transform .2s;-webkit-tap-highlight-color:transparent}
.hu-ciels label:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.06);transform:translateY(-2px)}
.hu-ciels .hu-ciel{width:100%;max-width:132px}
.hu-ciels b{font:600 20px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-ciels small{font-size:13px;line-height:1.35;color:var(--muted)}
.hu-ciels b,.hu-ciels small{display:block}
.hu-ciels label span{display:block;margin-top:4px}
.hu-ciels input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.13);box-shadow:0 0 32px -12px rgba(var(--acc-rgb),.8)}
.hu input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
.hu-ciel{display:block;width:100%;height:auto;aspect-ratio:4/3;overflow:visible}
/* mots */
.hu-tete{display:flex;align-items:center;justify-content:center;gap:10px;margin:4px 0 0}
.hu-tete .hu-ciel{width:64px}
.hu-tete span{font:600 12px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.hu-mots{display:flex;flex-wrap:wrap;justify-content:center;gap:9px;margin:18px auto 0;max-width:660px}
.hu-mots label{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 18px;border:1px solid rgba(255,255,255,.16);border-radius:99px;cursor:pointer;
 background:rgba(255,255,255,.03);color:var(--ink);font:500 16px/1.1 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:border-color .15s,background .15s,color .15s;-webkit-tap-highlight-color:transparent}
.hu-mots label:hover{border-color:rgba(var(--acc-rgb),.6);color:#fff7e8}
.hu-mots .s+label{min-height:50px;padding:0 20px;font-size:17px;border-color:rgba(var(--acc-rgb),.45);background:rgba(var(--acc-rgb),.07)}
.hu-mots label>img{flex:none;display:block;width:32px;height:32px;max-width:none;margin:-4px 8px -4px -8px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.45))}
.hu-mots input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.2);color:#fff7e8}
.hu-autres{display:block;margin:16px auto 0;min-height:44px;padding:0 18px;border:0;border-radius:99px;background:none;color:var(--gold);font:600 14.5px/1 'Avenir Next',sans-serif;cursor:pointer;text-decoration:underline;text-underline-offset:4px}
.hu-mots2{margin-top:10px;padding-top:14px;border-top:1px dashed rgba(255,255,255,.12)}
.hu-mots2 label{min-height:44px;font-size:15px}
/* intensité */
.hu-scene{position:relative;width:min(100%,300px);margin:8px auto 0;isolation:isolate}
.hu-scene::before{content:"";position:absolute;inset:4% 10%;z-index:-1;border-radius:50%;background:radial-gradient(circle,rgba(var(--acc-rgb),.18),rgba(10,10,20,0) 70%)}
.hu-force{max-width:440px;margin:10px auto 0;text-align:center}
.hu-force output{display:block;margin:0 0 6px;font:600 26px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:tabular-nums}
.hu-bornes{display:flex;justify-content:space-between;font-size:13px;color:var(--dim);margin-top:2px}
.hu-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:20px 0 0}
.hu-cmd .ot-btn{min-width:190px}
/* besoins */
.hu-besoins{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:20px auto 0;max-width:820px}
.hu-besoins label{display:grid;grid-template-columns:44px minmax(0,1fr);gap:12px;align-items:center;height:100%;box-sizing:border-box;min-height:72px;padding:12px 14px;
 border:1px solid rgba(255,255,255,.14);border-radius:18px;cursor:pointer;background:rgba(255,255,255,.03);transition:border-color .15s,background .15s;-webkit-tap-highlight-color:transparent}
.hu-besoins label:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.06)}
.hu-besoins input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.15)}
.hu-besoins i{display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;
 background:radial-gradient(circle at 50% 55%,rgba(var(--acc-rgb),.26),rgba(var(--acc-rgb),0) 70%)}
.hu-besoins i img{display:block;width:48px;height:48px;max-width:none;margin:-2px;filter:drop-shadow(0 3px 4px rgba(0,0,0,.5));transition:transform .3s}
.hu-besoins label:hover i img,.hu-besoins input:checked+label i img{transform:scale(1.08)}
.hu-besoins b{display:block;font:600 19px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-besoins small{display:block;margin-top:2px;font-size:13.5px;line-height:1.35;color:var(--muted)}
/* 11-12 (soir) : icône de la question sur un halo doré, options en cartes (icône peinte à gauche quand ce sont des catégories) */
.hu-qi{display:flex;align-items:center;justify-content:center;width:108px;height:108px;margin:0 auto 2px;border-radius:50%;
 background:radial-gradient(circle,rgba(226,194,133,.18),rgba(226,194,133,0) 70%)}
.hu-qi img{display:block;width:72px;height:72px;max-width:none;filter:drop-shadow(0 4px 6px rgba(0,0,0,.45))}
.hu-choix{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:18px auto 0;max-width:700px}
.hu-choix label{display:grid;grid-template-columns:36px minmax(0,1fr);gap:12px;align-items:center;height:100%;box-sizing:border-box;min-height:64px;padding:10px 14px;
 border:1px solid rgba(255,255,255,.14);border-radius:18px;cursor:pointer;background:rgba(255,255,255,.03);transition:border-color .15s,background .15s;-webkit-tap-highlight-color:transparent}
.hu-choix label:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.06)}
.hu-choix input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.15)}
.hu-choix label>img{display:block;width:36px;height:36px;max-width:none;filter:drop-shadow(0 3px 5px rgba(0,0,0,.45));transition:transform .3s}
.hu-choix label:hover>img,.hu-choix input:checked+label>img{transform:scale(1.08)}
.hu-choix b{display:block;font:600 19px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-choix small{display:block;margin-top:2px;font-size:13.5px;line-height:1.35;color:var(--muted)}
.hu-ech{grid-template-columns:minmax(0,1fr);max-width:440px}
.hu-ech label{min-height:58px;padding:9px 18px}
.hu-pq{margin:0 0 14px;padding:12px 16px;border-radius:16px;border:1px solid rgba(226,194,133,.28);background:rgba(226,194,133,.05);font-size:15px;line-height:1.6;color:var(--ink)}
.hu-pq b{display:block;margin:0 0 3px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.hu-pt2{display:block;margin:2px 0 4px;font:600 18px/1.25 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-prog p.hu-pp-o{padding-left:12px;border-left:2px solid rgba(226,194,133,.35)}
/* résultat */
.hu-r{max-width:780px;margin:0 auto}
.hu-r-tete{display:grid;grid-template-columns:minmax(0,220px) minmax(0,1fr);gap:8px 26px;align-items:center}
.hu-r-tete .hu-scene{width:100%;margin:0}
.hu-r-tete .ot-r-h{margin:0 0 6px}
.hu-r-f{margin:0;font-size:15px;color:var(--muted)}
.hu-oracle{margin:22px 0 0;padding:16px 20px;border-left:2px solid var(--gold);border-radius:0 18px 18px 0;background:linear-gradient(90deg,rgba(212,175,106,.1),rgba(212,175,106,.02))}
.hu-oracle p{margin:0 0 6px;font:italic 500 clamp(20px,2.4vw,23px)/1.4 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-oracle cite{font:normal 13px/1.3 'Avenir Next',sans-serif;color:var(--dim)}
.hu-doux{margin:14px 0 0;padding:13px 16px;border-radius:16px;border:1px solid rgba(160,190,255,.38);background:rgba(160,190,255,.08);font-size:15px;line-height:1.55;color:var(--ink)}
.hu-prog{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:12px}
.hu-prog>li{position:relative;padding:16px 18px 16px 64px;border-radius:20px;border:1px solid var(--line);background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.012))}
.hu-num{position:absolute;left:16px;top:16px;display:flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;border:1px solid rgba(var(--acc-rgb),.6);
 color:var(--accc);font:600 19px/1 'Cormorant Garamond',Georgia,serif;transition:background .3s,color .3s}
.hu-prog>li.fait .hu-num{background:var(--accc);color:#17162d}
.hu-pk{margin:0;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.hu-pk span{letter-spacing:.04em;text-transform:none;font-weight:500;color:var(--dim)}
.hu-pt{display:block;margin:5px 0 6px;font:600 21px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-prog p.hu-pp{margin:0 0 12px;font-size:15.5px;line-height:1.6;color:var(--muted)}
.hu-pb{display:flex;flex-wrap:wrap;gap:8px}
.hu-prog .ot-med{grid-template-columns:1fr;margin-top:4px}
.hu-souffle{display:grid;grid-template-columns:120px minmax(0,1fr);gap:14px;align-items:center;margin:0 0 12px;padding:10px 12px;border-radius:16px;background:rgba(255,255,255,.03);border:1px solid var(--line)}
.hu-souffle .hu-scene{width:120px;margin:0}
.hu-souffle .hu-ciel{transform:scale(var(--s,.86));transition:transform 4s ease-in-out}
.hu-sp{margin:0;font:600 28px/1.1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;min-height:31px}
.hu-sa{margin:4px 0 8px;font-size:14px;line-height:1.45;color:var(--muted)}
.hu-souffle .ot-barre{max-width:220px}
.hu-sem{margin:22px 0 0;padding:14px 16px 12px;border-radius:18px;border:1px solid var(--line);background:rgba(255,255,255,.02)}
.hu-sem-h{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 12px}
.hu-sem-h .ot-k{margin:0}
.hu-sem-h span{font-size:13.5px;color:var(--muted)}
.hu-sem ol{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;list-style:none;margin:12px 0 0;padding:0}
.hu-sem li{display:flex;flex-direction:column;align-items:center;gap:5px;min-width:0}
.hu-sem li span{font:600 12px/1 'Avenir Next',sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.hu-sem li.auj span{color:var(--gold)}
.hu-sem li .hu-ciel{width:100%;max-width:50px}
.hu-sem li i{display:flex;align-items:center;justify-content:center;width:100%;max-width:50px;aspect-ratio:4/3}
.hu-sem li i::after{content:"";width:12px;height:12px;border-radius:50%;background:radial-gradient(circle,rgba(226,222,255,.5) 0 1.2px,rgba(200,196,255,.16) 2.4px,rgba(200,196,255,0) 6px)}
.hu-sem li.auj{border-radius:12px;background:rgba(var(--acc-rgb),.08);box-shadow:inset 0 0 0 1px rgba(var(--acc-rgb),.35);padding:6px 0 4px}
.hu-sem p{margin:10px 0 0;font-size:13px;line-height:1.45;color:var(--dim)}
.hu-sem p button{border:0;background:none;padding:0 0 0 4px;min-height:32px;color:var(--gold);font:inherit;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
/* tour 3 (12-12) : « Me le rappeler chaque soir », sous la semaine du bilan */
.hu-rap-z{margin:12px 0 0;padding:12px 0 0;border-top:1px solid var(--line)}
.hu-rap{display:inline-flex;align-items:center;gap:8px;max-width:100%;padding:8px 16px;border-radius:23px;line-height:1.25;text-align:center;text-wrap:balance}
.hu-rap svg{flex:none;width:18px;height:18px}
.hu-sem p.hu-rap-p{margin:8px 0 0;font-size:13.5px;color:var(--ink)}
.hu-sem p.hu-rap-p:empty{display:none}
.hu-deja{margin:12px auto 0;max-width:56ch;text-align:center;font-size:14px;color:var(--dim)}
.hu-act{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:22px 0 0}
.hu .ot-r-app{margin-top:24px}
/* atmosphère : le halo du widget prend la couleur du ciel choisi */
.hu{isolation:isolate}
.hu-aura{position:absolute;left:0;right:0;top:-24px;height:460px;z-index:-1;pointer-events:none;opacity:0;transition:opacity 1.2s;
 background:radial-gradient(58% 62% at 50% 0%,rgba(var(--hu-rgb,240,170,70),.22),rgba(var(--hu-rgb,240,170,70),0) 72%)}
.hu[style*="--hu-rgb"] .hu-aura{opacity:1}
.hu-teinte .hu-aura{animation:hu-aube 1.4s ease both}
@keyframes hu-aube{from{opacity:0}to{opacity:1}}
.hu-ciels label{background:radial-gradient(120% 95% at 50% 0%,rgba(var(--t,240,170,70),.11),rgba(255,255,255,.02) 62%)}
.hu-ciels label:hover{background:radial-gradient(120% 95% at 50% 0%,rgba(var(--t,240,170,70),.2),rgba(255,255,255,.03) 66%);border-color:rgba(var(--t,240,170,70),.6)}
.hu-ciels input:checked+label{background:radial-gradient(120% 95% at 50% 0%,rgba(var(--t,240,170,70),.3),rgba(var(--t,240,170,70),.06) 70%);border-color:rgb(var(--t,240,170,70));box-shadow:0 0 34px -10px rgba(var(--t,240,170,70),.75)}
.hu-cmd1 .ot-btn{min-width:170px}
.hu-mots2{flex-basis:100%;display:flex;flex-wrap:wrap;justify-content:center;gap:9px}
.hu-mots2[hidden]{display:none}
.hu-deja button,.hu-sem p button{border:0;background:none;padding:0 0 0 4px;min-height:40px;color:var(--gold);font:inherit;font-weight:600;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.hu-deja button:focus-visible,.hu-sem p button:focus-visible,.hu-autres:focus-visible,.hu-ret:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px;border-radius:6px}
.hu-prog-t{margin:30px 0 10px}
.hu-num svg{display:none}
.hu-num{background:radial-gradient(circle at 50% 38%,rgba(255,244,220,.16),rgba(18,16,40,.7) 72%);box-shadow:inset 0 1px 0 rgba(255,255,255,.12)}
.hu-num::after{content:"";position:absolute;inset:2px;border-radius:50%;background:center/contain no-repeat;filter:drop-shadow(0 2px 2px rgba(0,0,0,.5))}
.hu-p1 .hu-num::after{background-image:url(/assets/outils/humeur/plume-souffle-pierre-68.webp)}
.hu-prog>li:nth-child(2) .hu-num::after{inset:1px;background-image:url(/assets/outils/humeur/soleil-dore-rayons-150.webp)}
.hu-p3 .hu-num::after{inset:4px;background-image:url(/assets/outils/humeur/lune-argent-ciselee-96.webp)}
.hu-prog>li:nth-child(2) .hu-num{color:#F3D9A4;border-color:rgba(243,217,164,.6)}
.hu-prog>li:nth-child(3){background:linear-gradient(180deg,rgba(124,112,230,.11),rgba(255,255,255,.012))}
.hu-prog>li:nth-child(3) .hu-num{color:#cfc8ff;border-color:rgba(176,166,255,.55)}
.hu-prog>li.fait .hu-num{background:radial-gradient(circle at 50% 40%,rgba(255,240,200,.5),rgba(var(--acc-rgb),.35) 75%);border-color:#F3D9A4;
 box-shadow:0 0 0 2px rgba(243,217,164,.35),0 0 18px rgba(243,217,164,.55)}
.hu-souffle .hu-pb{margin-top:12px}
.hu-sp{transition:opacity .3s}
.hu-r-tete .hu-scene{filter:drop-shadow(0 10px 28px rgba(var(--hu-rgb,240,170,70),.28))}
/* ciels : formes et mouvements (transform et opacité seulement, très lents) */
.hu-ciel .k{transform-box:fill-box;transform-origin:center}
.hu-ray{animation:hu-tour 70s linear infinite}
.hu-arci{animation:hu-irise 7s ease-in-out infinite}
.hu-flash{animation:hu-flash 7s ease-in-out infinite}
.hu-ride{animation:hu-ride 2.6s ease-out infinite}
.hu-pause .hu-ciel,.hu-pause .hu-ciel *{animation-play-state:paused!important}
.hu-halo{animation:hu-pouls 7s ease-in-out infinite}
.hu-der{animation:hu-derive 9s ease-in-out infinite alternate}
.hu-der2{animation:hu-derive 12s ease-in-out infinite alternate-reverse}
.hu-goutte{animation:hu-tombe 1.5s linear infinite}
.hu-ecl{animation:hu-lueur 6s ease-in-out infinite}
.hu-bande{animation:hu-glisse 10s ease-in-out infinite alternate}
.hu-bande:nth-child(2n){animation-duration:13s;animation-direction:alternate-reverse}
.hu-vent{stroke-dasharray:62 26;animation:hu-souffle 3.6s linear infinite}
.hu-feuille{animation:hu-vole 7s ease-in-out infinite}
.hu-eto{animation:hu-scint 3.4s ease-in-out infinite}
.hu-arc path{animation:hu-irise 6s ease-in-out infinite}
.hu-arc path:nth-child(2){animation-delay:.6s}.hu-arc path:nth-child(3){animation-delay:1.2s}.hu-arc path:nth-child(4){animation-delay:1.8s}.hu-arc path:nth-child(5){animation-delay:2.4s}
@keyframes hu-tour{to{transform:rotate(360deg)}}
@keyframes hu-pouls{0%,100%{transform:scale(.9);opacity:.75}50%{transform:scale(1.06);opacity:1}}
@keyframes hu-derive{from{transform:translateX(-4px)}to{transform:translateX(5px)}}
@keyframes hu-tombe{0%{transform:translateY(-6px);opacity:0}20%{opacity:1}80%{opacity:.9}100%{transform:translateY(20px);opacity:0}}
@keyframes hu-lueur{0%,100%{opacity:.5}45%,55%{opacity:1}}
@keyframes hu-glisse{from{transform:translateX(-7px)}to{transform:translateX(7px)}}
@keyframes hu-souffle{to{stroke-dashoffset:-88}}
@keyframes hu-vole{0%{transform:translate(-10px,4px) rotate(0)}50%{transform:translate(10px,-6px) rotate(40deg)}100%{transform:translate(-10px,4px) rotate(0)}}
@keyframes hu-scint{0%,100%{opacity:.25;transform:scale(.7)}50%{opacity:1;transform:scale(1.1)}}
@keyframes hu-irise{0%,100%{opacity:.78}50%{opacity:1}}
@keyframes hu-flash{0%,38%,62%,100%{opacity:.18}44%{opacity:.95}47%{opacity:.4}50%{opacity:1}56%{opacity:.3}}
@keyframes hu-ride{0%{transform:scale(.3);opacity:0}15%{opacity:.85}100%{transform:scale(1.6);opacity:0}}
.hu-ciel .n2,.hu-ciel .n3,.hu-ciel .n4,.hu-ciel .n5{transition:opacity .6s}
.hu-n1 .n2,.hu-n1 .n3,.hu-n1 .n4,.hu-n1 .n5,.hu-n2 .n3,.hu-n2 .n4,.hu-n2 .n5,.hu-n3 .n4,.hu-n3 .n5,.hu-n4 .n5{opacity:0}
/* 25-12 (Edouard : « que l'image évolue en fonction de la note d'intensité : plus intense, plus bel arc-en-ciel ») : le curseur donne
   --hi, de 0 (1 sur 10) à 1 (10 sur 10), et chaque cran change le ciel. Sans curseur (choix du ciel), --hi vaut .5 : le dessin d'avant.
   hu-io : opacité --ha + --hb × --hi ; hu-is : taille --hc + --hd × --hi autour de --hg ; hu-ix : décalage (--hx, --hy) à 10 sur 10. */
.hu-ciel{--hi:.5}
.hu-io{opacity:clamp(0,calc(var(--ha) + var(--hb) * var(--hi)),1);transition:opacity .6s}
.hu-is{transform:scale(calc(var(--hc) + var(--hd) * var(--hi)));transform-box:fill-box;transform-origin:var(--hg,50% 50%);transition:transform .6s}
.hu-ix{transform:translate(calc(var(--hx,0) * (var(--hi) - .5) * 2px),calc(var(--hy,0) * (var(--hi) - .5) * 2px));transition:transform .6s}
.hu-iw{stroke-width:calc(1.6px + var(--hi) * 1.8px);transition:stroke-width .6s}
.hu-ray2{animation:hu-tour 150s linear infinite reverse}
@media(prefers-reduced-motion:reduce){.hu-io,.hu-is,.hu-ix,.hu-iw{transition:none}}
.hu-fixe *{animation:none!important}
@media(max-width:700px){
 .hu-ciels{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:16px}
 .hu-ciels label{padding:6px 8px 12px;border-radius:18px}
 .hu-ciels .hu-ciel{max-width:92px}
 .hu-ciels label span{margin-top:0}
 .hu-ciels b{font-size:19px}
 .hu-ciels small{font-size:12.5px}
 .hu-r-tete{grid-template-columns:110px minmax(0,1fr);gap:4px 14px}
 .hu-prog>li{padding:14px}
 .hu-num{left:14px;top:12px;width:34px;height:34px}
 .hu-pk{display:flex;flex-wrap:wrap;align-items:center;gap:0 6px;min-height:34px;padding-left:46px;margin-bottom:4px}
 .hu-souffle{grid-template-columns:78px minmax(0,1fr);gap:12px;padding:10px}
 .hu-souffle .hu-scene{width:78px}
 .hu-r-tete .ot-k{font-size:10.5px;letter-spacing:.12em}
 .hu-mots label{padding:0 15px;font-size:15.5px}
 .hu-mots .s+label{padding:0 17px;font-size:16.5px}
}
@media(max-width:700px){.hu-choix{grid-template-columns:minmax(0,1fr);gap:8px;margin-top:14px}.hu-choix label{min-height:58px;padding:8px 12px;border-radius:16px}
 .hu-choix b{font-size:18px}.hu-choix small{font-size:13px}.hu-pas{gap:3px}}
@media(max-width:480px){.hu-qi{width:90px;height:90px}.hu-qi img{width:60px;height:60px}}
@media(max-width:479.98px){.hu-choix label{grid-template-columns:32px minmax(0,1fr);gap:10px}.hu-choix label>img{width:32px;height:32px}}
@media(max-width:380px){.hu-ciels b{font-size:18px}.hu-ciels .hu-ciel{max-width:84px}}
@media(max-width:419px){.hu-r-tete{grid-template-columns:minmax(0,1fr);text-align:center}.hu-r-tete .hu-scene{max-width:150px;margin:0 auto}}   /* 19-12 : le nom de l'émotion, entier (« émerveillement ») */
@media(max-width:359.98px){.hu-sem{padding:14px 10px 12px}.hu-sem ol{gap:2px}.hu-sem li span{font-size:11px;letter-spacing:0}}   /* 320 px : les sept jours ne se touchent plus */
@media(prefers-reduced-motion:reduce){.hu-e{animation:none}.hu-ciel *{animation:none!important}.hu-souffle .hu-ciel{transition:none}.hu-ciels label:hover{transform:none}}
"""

# ───────────────────────── dessins ─────────────────────────
# Les 8 ciels (viewBox 160 × 120) : peintures de assets/outils/humeur/ posées dans un halo coloré propre à chaque ciel.
# Les éléments n2…n5 n'apparaissent qu'à partir de ce niveau d'intensité ; les classes hu-* les font vivre très lentement.
IMG = '/assets/outils/humeur/'
PATCH = {   # halo de chaque ciel : (couleur du cœur, opacité), (couleur du milieu, opacité)
    'soleil': (('255,224,150', .55), ('248,176,110', .24)), 'eclaircies': (('170,205,255', .42), ('240,196,140', .18)),
    'arcenciel': (('206,184,255', .4), ('150,200,255', .16)), 'nuages': (('182,186,218', .36), ('130,136,180', .14)),
    'brouillard': (('210,208,236', .36), ('160,158,200', .12)), 'pluie': (('124,154,224', .44), ('80,100,170', .16)),
    'orage': (('136,100,216', .52), ('80,60,150', .2)), 'vent': (('130,212,200', .38), ('100,170,190', .14)),
}


def _rgba(c, a):
    return f'stop-color="rgb({c})" stop-opacity="{a}"'


DEFS = ('<svg class="hu-defs" aria-hidden="true" focusable="false"><defs>'
        '<radialGradient id="hu-ghalo"><stop offset="0" stop-color="#FFE7B0" stop-opacity=".7"/><stop offset=".55" stop-color="#F3C98A" stop-opacity=".16"/><stop offset="1" stop-color="#F3D9A4" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hu-glune" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#E9E6FF" stop-opacity=".6"/><stop offset="1" stop-color="#E9E6FF" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hu-getoile" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#FFF1CF"/><stop offset="1" stop-color="#E7B660"/></radialGradient>'
        '<radialGradient id="hu-gring"><stop offset=".78" stop-color="#F3D9A4" stop-opacity="0"/><stop offset=".9" stop-color="#FFE6B0" stop-opacity=".42"/><stop offset="1" stop-color="#F3D9A4" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hu-gscint"><stop offset="0" stop-color="#FFF6DC" stop-opacity=".75"/><stop offset="1" stop-color="#FFF6DC" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hu-gorage"><stop offset="0" stop-color="#EDE2FF" stop-opacity=".62"/><stop offset=".5" stop-color="#9C80F0" stop-opacity=".22"/><stop offset="1" stop-color="#9C80F0" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="hu-ggoutte" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C8E1FF" stop-opacity="0"/><stop offset="1" stop-color="#EAF4FF" stop-opacity=".95"/></linearGradient>'
        '<linearGradient id="hu-gvent" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#EAF6FF" stop-opacity="0"/><stop offset=".35" stop-color="#EAF6FF" stop-opacity=".7"/>'
        '<stop offset=".78" stop-color="#EAF6FF" stop-opacity=".4"/><stop offset="1" stop-color="#EAF6FF" stop-opacity="0"/></linearGradient>'
        '<filter id="hu-flou" x="-30%" y="-10%" width="160%" height="120%"><feGaussianBlur stdDeviation="2.2"/></filter>'
        '<linearGradient id="hu-grai" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFEBC0" stop-opacity=".5"/><stop offset="1" stop-color="#FFEBC0" stop-opacity="0"/></linearGradient>'
        # 25-12 : ce qui n'apparaît qu'avec l'intensité (rayons du soleil, lumière et second arc de l'arc-en-ciel, ciel qui s'assombrit)
        '<radialGradient id="hu-grayon" gradientUnits="userSpaceOnUse" cx="80" cy="58" r="66"><stop offset="0" stop-color="#FFF1C9" stop-opacity=".62"/>'
        '<stop offset=".45" stop-color="#FFD98E" stop-opacity=".3"/><stop offset="1" stop-color="#F6C67E" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hu-garc-lum"><stop offset="0" stop-color="#FFE7BE" stop-opacity=".4"/><stop offset=".55" stop-color="#F7D6F2" stop-opacity=".14"/>'
        '<stop offset="1" stop-color="#F7D6F2" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hu-ggris"><stop offset="0" stop-color="#2E3150" stop-opacity=".6"/><stop offset="1" stop-color="#2E3150" stop-opacity="0"/></radialGradient>'
        '<filter id="hu-flou-arc" x="-20%" y="-25%" width="140%" height="150%"><feGaussianBlur stdDeviation="3.6"/></filter>'
        '<filter id="hu-flou-doux" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur stdDeviation="1.1"/></filter>'
        '<linearGradient id="hu-gm-arc2h" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000"/><stop offset=".15" stop-color="#fff"/>'
        '<stop offset=".85" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
        '<linearGradient id="hu-gm-arc2v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
        '<mask id="hu-m-arc2" maskUnits="userSpaceOnUse" x="0" y="0" width="160" height="120"><rect width="160" height="120" fill="url(#hu-gm-arc2h)"/>'
        '<rect width="160" height="6" fill="url(#hu-gm-arc2v)"/></mask>'
        + ''.join(f'<radialGradient id="hu-p-{k}"><stop offset="0" {_rgba(*a)}/><stop offset=".5" {_rgba(*b)}/><stop offset="1" {_rgba(b[0], 0)}/></radialGradient>'
                  for k, (a, b) in PATCH.items())
        + '</defs></svg>')


def img(nom, x, y, w, h, extra=''):
    return f'<image href="{IMG}{nom}.webp" x="{x}" y="{y}" width="{w}" height="{h}"{extra}/>'


def niv(contenu, cls):
    """Niveau d'intensité (n2…n5) sur une enveloppe à part : les animations d'opacité ne le contredisent jamais."""
    return f'<g class="{cls}">{contenu}</g>' if cls else contenu


def bouge(contenu, anim, cls='', delai=None):
    """Enveloppe animée (l'animation remplace la transformation : la position reste sur l'image)."""
    st = f' style="animation-delay:{delai}s"' if delai is not None else ''
    return niv(f'<g class="k {anim}"{st}>{contenu}</g>', cls)


# 25-12 : enveloppes qui suivent le curseur d'intensité (--hi, de 0 à 1, posé par le script sur le dessin ; .5 sans curseur).
# Toutes valent le dessin d'avant à --hi = .5 : le choix du ciel ne change pas.
def monte(contenu, a, b):
    """Opacité a + b × --hi, bornée entre 0 et 1."""
    return f'<g class="hu-io" style="--ha:{a};--hb:{b}">{contenu}</g>'


def grandit(contenu, c, d, origine=''):
    """Taille c + d × --hi ; origine : le point qui ne bouge pas (« 50% 100% » : le bas, au milieu)."""
    og = f';--hg:{origine}' if origine else ''
    return f'<g class="hu-is" style="--hc:{c};--hd:{d}{og}">{contenu}</g>'


def glisse(contenu, x=0, y=0):
    """Décalage (x, y) à 10 sur 10, l'inverse à 1 sur 10, rien au milieu."""
    return f'<g class="hu-ix" style="--hx:{x};--hy:{y}">{contenu}</g>'


def rayons():
    """Soleil : douze rayons de lumière, longs et courts en alternance, qui tournent très lentement (visibles avec l'intensité)."""
    import math
    out = ''
    for k in range(12):
        t, r, e = math.radians(k * 30 + 15), (66 if k % 2 == 0 else 50), math.radians(3.4)
        p = [(80 + r * math.cos(t + s * e), 58 + r * math.sin(t + s * e)) for s in (-1, 1)]
        out += f'<path d="M80 58L{p[0][0]:.1f} {p[0][1]:.1f}L{p[1][0]:.1f} {p[1][1]:.1f}Z"/>'
    return f'<g class="k hu-ray2" fill="url(#hu-grayon)">{out}</g>'


def second_arc():
    """Arc-en-ciel : le second arc, plus grand et plus pâle, couleurs inversées (rouge dedans), fondu sur les bords."""
    couleurs = ('#FF9A8A', '#FFC07A', '#FFE58F', '#A9E7A6', '#93C8FF', '#C7A9FF')
    arcs = ''.join(f'<path d="M{80 - r:.1f} 89A{r:.1f} {r:.1f} 0 0 1 {80 + r:.1f} 89" stroke="{c}"/>'
                   for r, c in zip((85, 87, 89, 91, 93, 95), couleurs))
    return f'<g mask="url(#hu-m-arc2)"><g filter="url(#hu-flou-doux)" fill="none" stroke-width="2.2" opacity=".62">{arcs}</g></g>'


def halo(cle):
    return f'<ellipse cx="80" cy="60" rx="84" ry="64" fill="url(#hu-p-{cle})"/>'


def etoile(x, y, s, cls='', delai=0):
    d = (f'M{x} {y - s}Q{x} {y} {x + s} {y}Q{x} {y} {x} {y + s}Q{x} {y} {x - s} {y}Q{x} {y} {x} {y - s}Z')
    return niv(f'<g class="k hu-eto" style="animation-delay:{delai}s"><circle cx="{x}" cy="{y}" r="{s * 1.7:.1f}" fill="url(#hu-gscint)"/>'
               f'<path d="{d}" fill="url(#hu-getoile)"/></g>', cls)


def gouttes(points, w=1.6):
    """Pluie : (x, y, niveau, délai) → une traînée de lumière qui tombe, visible à partir de ce niveau d'intensité."""
    out = ''
    for n in range(1, 6):
        g = ''.join(f'<path class="k hu-goutte" d="M{x} {y}l-1.5 8.5" stroke="url(#hu-ggoutte)" stroke-width="{w}" stroke-linecap="round" '
                    f'style="animation-delay:{d}s"/>' for x, y, nn, d in points if nn == n)
        if g: out += niv(g, f'n{n}' if n > 1 else '')
    return out


def ronds(points):
    """Ronds dans l'eau, en bas du ciel de pluie."""
    return ''.join(niv(f'<ellipse class="k hu-ride" cx="{x}" cy="{y}" rx="6" ry="1.5" fill="none" stroke="#D6E8FF" stroke-opacity=".7" stroke-width=".7" '
                       f'style="animation-delay:{d}s"/>', f'n{n}') for x, y, n, d in points)


def soleil(cx, cy, taille, halo_r):
    return (f'<circle class="k hu-halo" cx="{cx}" cy="{cy}" r="{halo_r}" fill="url(#hu-ghalo)"/>'
            + bouge(img('soleil-dore-rayons-150', cx - taille / 2, cy - taille / 2, taille, taille), 'hu-ray'))


def dessin(cle):
    """Le dessin d'un ciel (viewBox 160 × 120). Les éléments n2…n5 n'apparaissent qu'à partir de ce niveau d'intensité ; depuis le
    25-12, chaque cran du curseur change aussi le ciel lui-même (monte, grandit, glisse : voir plus haut), le dessin d'avant au milieu."""
    h = monte(halo(cle), .45, 1.1)
    if cle == 'soleil':   # le soleil grandit et rayonne
        return (h + monte(rayons(), -1.3, 2.3) + grandit(soleil(80, 58, 70, 56), .8, .4)
                + etoile(46, 92, 2.6, 'n2', 1.1) + etoile(30, 30, 4.5, 'n3', .4) + etoile(132, 88, 4, 'n4', 1.6) + etoile(126, 26, 3.2, 'n5', 2.4)
                + niv('<circle class="k hu-halo" cx="80" cy="58" r="60" fill="url(#hu-gring)"/>', 'n5'))
    if cle == 'eclaircies':   # le soleil grandit, le nuage s'écarte, la lumière descend
        return (h + grandit(soleil(62, 44, 52, 42), .8, .4)
                + '<g class="n2" filter="url(#hu-flou)">' + monte('<path d="M56 56L20 120H38Z" fill="url(#hu-grai)"/><path d="M66 60L56 120H70Z" fill="url(#hu-grai)" opacity=".75"/>', -.2, 2.2) + '</g>'
                + glisse(bouge(img('nuage-cumulus-dore', 48, 38, 110, 66), 'hu-der'), 8)
                + glisse(bouge(img('nuage-lavande-leger', -4, 70, 66, 36), 'hu-der2', 'n4'), -5)
                + etoile(118, 22, 3.6, 'n3', .8))
    if cle == 'arcenciel':   # pâle et petit à 1, puis plus grand, plus vif, une lumière dedans, un second arc, les nuages qui s'écartent
        arc = img('arc-en-ciel-peint', 6, 16, 148, 78)
        return (h + monte('<ellipse cx="80" cy="82" rx="54" ry="40" fill="url(#hu-garc-lum)"/>', -1.1, 2.0)
                + monte(second_arc(), -1.4, 2.4)
                + grandit(monte(f'<g filter="url(#hu-flou-arc)">{arc}</g>', -1.0, 1.9) + monte(bouge(arc, 'hu-arci'), .3, 1.4) + monte(arc, -1.0, 1.9),
                          .95, .1, '50% 100%')
                + glisse(bouge(img('nuage-cumulus-dore', -10, 66, 78, 47), 'hu-der'), -7)
                + glisse(bouge(img('nuage-cumulus-dore', 92, 66, 78, 47, ' transform="matrix(-1 0 0 1 262 0)"'), 'hu-der2'), 7)
                + etoile(30, 34, 4.2, '', .2) + etoile(132, 30, 3.6, 'n3', 1.3) + etoile(80, 12, 3.2, 'n4', 2.2) + etoile(16, 58, 3, 'n5', 2.8)
                + etoile(54, 30, 2.4, 'n4', .9) + etoile(108, 33, 2.2, 'n5', 1.8))
    if cle == 'nuages':   # les nuages grossissent et le ciel s'assombrit
        return (h + monte('<ellipse cx="80" cy="46" rx="80" ry="44" fill="url(#hu-ggris)"/>', -1.2, 2.0)
                + bouge(img('nuage-gris-pluie', -8, 4, 68, 34), 'hu-der2', 'n4')
                + grandit(bouge(img('nuage-gris-pluie', 42, 8, 116, 58), 'hu-der2'), .86, .28)
                + grandit(bouge(img('nuage-lavande-leger', 2, 38, 124, 68), 'hu-der'), .9, .2)
                + bouge(img('nuage-lavande-leger', 92, 62, 66, 36, ' transform="matrix(-1 0 0 1 250 0)"'), 'hu-der', 'n3'))
    if cle == 'brouillard':   # la brume s'épaissit, la lune s'efface
        bandes = ''.join(bouge(img('voile-de-brume', x, y - w / 12, w, w / 6, f' opacity="{o}"'), 'hu-bande', n)
                         for x, y, w, o, n in ((14, 50, 124, .8, ''), (30, 64, 128, .7, ''), (4, 78, 120, .75, ''), (40, 92, 116, .6, 'n2'),
                                               (20, 36, 96, .5, 'n3'), (8, 104, 138, .5, 'n4'), (66, 30, 92, .6, 'n5')))
        return (h + monte('<circle cx="110" cy="36" r="30" fill="url(#hu-glune)"/>' + img('lune-argent-ciselee-96', 94, 20, 32, 32, ' opacity=".9"'), 1.6, -1.2)
                + monte(bandes, .5, 1.0))
    if cle == 'pluie':   # le nuage s'alourdit, la pluie se densifie
        pts = [(52, 70, 1, 0), (74, 74, 1, .7), (96, 70, 1, .35), (118, 74, 1, 1.05),
               (63, 86, 2, .5), (107, 88, 2, 1.2), (40, 82, 2, .9),
               (85, 90, 3, .2), (128, 86, 3, .8), (58, 96, 3, 1.3),
               (46, 70, 4, .15), (90, 76, 4, .95), (124, 98, 4, .45),
               (70, 100, 5, 1.1), (100, 98, 5, .3), (36, 94, 5, .65)]
        return (h + monte('<ellipse cx="80" cy="40" rx="80" ry="40" fill="url(#hu-ggris)"/>', -1.2, 2.0)
                + monte(gouttes(pts), .55, .9) + ronds([(56, 113, 3, .2), (98, 115, 4, 1.1), (126, 112, 5, 1.8)])
                + bouge(img('nuage-gris-pluie', 78, 22, 80, 40), 'hu-der2', 'n4')
                + grandit(bouge(img('nuage-gris-pluie', 6, 6, 136, 68), 'hu-der'), .88, .24, '50% 0%'))
    if cle == 'orage':   # l'éclair et sa lueur grandissent, un troisième éclair à 9-10
        pts = [(46, 78, 2, .3), (120, 80, 2, .9), (60, 94, 3, .6), (110, 96, 3, 1.2), (36, 92, 4, 0), (130, 94, 4, .45), (52, 104, 5, .8), (122, 106, 5, 1.4)]
        return (h + grandit('<circle class="k hu-flash" cx="84" cy="72" r="46" fill="url(#hu-gorage)"/>', .7, .6)
                + gouttes(pts, 1.4)
                + grandit(bouge(img('eclair-lumineux', 67, 44, 34, 62), 'hu-flash'), .8, .4, '50% 0%')
                + bouge(img('eclair-lumineux', 110, 54, 20, 36, ' transform="matrix(-1 0 0 1 240 0)"'), 'hu-flash', 'n4', 2.2)
                + bouge(img('eclair-lumineux', 34, 58, 18, 32), 'hu-flash', 'n5', 3.6)
                + bouge(img('nuage-orage-violet', 84, 22, 72, 38), 'hu-der2', 'n3')
                + grandit(bouge(img('nuage-orage-violet', 6, 2, 148, 78), 'hu-der'), .92, .16, '50% 0%'))
    if cle == 'vent':   # le souffle s'épaissit, le nuage file, une feuille de plus à 9-10
        traits = [('M14 46H94c13 0 17-17 4-19c-8-1-11 7-6 10', '', 0), ('M28 66H118c13 0 16 15 4 17c-8 1-11-6-6-9', '', .9),
                  ('M18 86H86c10 0 13-11 3-13', 'n2', 1.7), ('M56 28H124c9 0 11-10 3-11', 'n3', .5), ('M8 104H70c9 0 11 9 3 11', 'n4', 1.2)]
        t = ''.join(f'<path class="k hu-vent{" " + n if n else ""}" d="{d}" style="animation-delay:-{dl}s"/>' for d, n, dl in traits)
        feuilles = (f'<g transform="translate(122 38)">{bouge(img("feuille-verte-vent-48", -11, -11, 22, 22), "hu-feuille")}</g>'
                    f'<g transform="translate(36 96)" class="n3">{bouge(img("feuille-doree-vent-48", -10, -10, 20, 20), "hu-feuille", "", -3)}</g>'
                    f'<g transform="translate(86 16)" class="n4">{bouge(img("feuille-verte-vent-48", -8, -8, 16, 16), "hu-feuille", "", -5)}</g>'
                    f'<g transform="translate(66 58)" class="n5">{bouge(img("feuille-doree-vent-48", -8, -8, 16, 16), "hu-feuille", "", -1.5)}</g>')
        return (h + glisse(bouge(img('nuage-lavande-leger', 30, 26, 104, 46, ' preserveAspectRatio="none" opacity=".85"'), 'hu-bande'), 8)
                + monte(f'<g class="hu-iw" fill="none" stroke="url(#hu-gvent)" stroke-width="2.5" stroke-linecap="round">{t}</g>', .45, 1.1) + feuilles)
    return ''


def ciel(cle, cls=''):
    return (f'<svg class="hu-ciel hu-c-{cle}{" " + cls if cls else ""}" viewBox="0 0 160 120" aria-hidden="true" focusable="false">'
            f'{dessin(cle)}</svg>')


# Besoins : icônes peintes de l'app (assets/outils/humeur/*-44.webp et -88.webp)
BESOIN_IMG = {'calmer': 'jardin-zen-sable-ratisse', 'comprendre': 'lanterne-bronze-allumee', 'reconforter': 'coeur-quartz-rose-lotus',
              'energie': 'flamme-sur-lotus-dore', 'savourer': 'coupe-doree-fruits'}
BESOIN_ALT = {
    'fr': {'calmer': 'Jardin zen au sable ratissé, avec un bonsaï et une pierre, pour te calmer',
           'comprendre': 'Lanterne de bronze allumée qui éclaire la nuit, pour voir plus clair en toi',
           'reconforter': 'Cœur de quartz rose posé sur un lotus doré, pour un peu de douceur',
           'energie': 'Flamme vive posée sur un lotus doré, pour retrouver de l’énergie',
           'savourer': 'Coupe dorée pleine de fruits et d’une fleur, pour savourer ce qui va bien'},
    'en': {'calmer': 'Zen garden with raked sand, a bonsai and a stone, to calm down',
           'comprendre': 'Lit bronze lantern glowing in the night, to see more clearly inside',
           'reconforter': 'Rose quartz heart resting on a golden lotus, for a little gentleness',
           'energie': 'Bright flame on a golden lotus, to find your energy again',
           'savourer': 'Golden bowl full of fruit and a flower, to savor the good part'},
    'es': {'calmer': 'Jardín zen de arena rastrillada con un bonsái y una piedra, para calmarte',
           'comprendre': 'Farol de bronce encendido que ilumina la noche, para ver más claro por dentro',
           'reconforter': 'Corazón de cuarzo rosa sobre un loto dorado, para un poco de ternura',
           'energie': 'Llama viva sobre un loto dorado, para recuperar energía',
           'savourer': 'Copa dorada llena de frutas y una flor, para saborear lo bueno'},
}


def icone(k, c):
    b = IMG + BESOIN_IMG[k]
    return (f'<img src="{b}-44.webp" srcset="{b}-44.webp 44w, {b}-88.webp 88w" sizes="48px" width="48" height="48" '
            f'alt="{c.E(BESOIN_ALT[c.lang][k])}" title="{c.E(c.o["besoins"][k][0])}" loading="lazy" decoding="async" data-nosm>')


def outils(c):
    """Adresse de chaque outil cité dans « maintenant » (adresse construite, sinon celle du plan)."""
    out = {}
    for k in ('respiration', 'jacobson', 'sphere', 'bodyscan', 'sons', 'minuteur', 'mandala', 'stress', 'sommeil', 'calcsommeil', 'programme', 'defi7'):
        h = c.chemin(k) or PLAN.get(k, {}).get(c.lang)
        if h: out[k] = h + SUFFIXE.get(k, '#outil')
    return out


def toutes_seances():
    vus = []
    for v in EMOS.values():
        for m in v[4]:
            if m not in vus: vus.append(m)
    for v in BESOINS.values():
        for m in v[2]:
            if m not in vus: vus.append(m)
    for t in (NUIT_IDS, ENERGIE_IDS, CORPS_IDS):
        for v in t.values():
            for m in v:
                if m not in vus: vus.append(m)
    return vus


def q_icone(c, nom):
    """Icône d'une question : 72 px (60 px sous 480 px), sur son halo doré."""
    return f'<span class="hu-qi">{q_img(c, nom, 72)}</span>'


def etape(c, cle, ico, opts, vers):
    """Une question à choix : cartes en un geste, icône peinte à gauche de chaque réponse (une colonne pour une échelle)."""
    E, q = c.E, c.o['qs'][cle]
    items = ''
    for v, i in opts:
        t = q['o'][v]
        t = t if isinstance(t, list) else [t]
        im = r_img(c, i, 36)
        items += (f'<input type="radio" name="hu-{cle}" id="hu-{cle}-{v}" value="{v}"><label for="hu-{cle}-{v}">{im}'
                  f'<span><b>{E(t[0])}</b>' + (f'<small>{E(t[1])}</small>' if len(t) > 1 and t[1] else '') + '</span></label>')
    return (f'<fieldset class="hu-e" data-e="{cle}" tabindex="-1" hidden><legend class="hu-q">{q_icone(c, ico)}<span class="ot-h">{E(q["q"])}</span></legend>'
            f'<p class="hu-aide">{E(q["aide"])}</p><div class="hu-choix{" hu-ech" if cle in ECHELLES else ""}">{items}</div>'
            f'<div class="hu-cmd"><button type="button" class="ot-btn hu-suite" data-vers="{vers}" disabled>{E(c.o["continuer"])}</button></div></fieldset>')


def widget(c):
    o, E = c.o, c.E
    ciels = ''.join(
        f'<input type="radio" name="hu-ciel" id="hu-c-{k}" value="{k}"><label for="hu-c-{k}" style="--t:{TEINTE[k]}">{ciel(k, "hu-n3")}'
        f'<span><b>{E(o["ciels"][k][0])}</b><small>{E(o["ciels"][k][1])}</small></span></label>' for k in CIELS)
    mots = ''.join(f'<input type="radio" name="hu-emo" id="hu-m-{k}" value="{k}"><label for="hu-m-{k}">{r_img(c, ICONES_EMOS[k], 32)}{E(o["emos"][k])}</label>' for k in EMOS)
    besoins = ''.join(
        f'<input type="radio" name="hu-besoin" id="hu-b-{k}" value="{k}"><label for="hu-b-{k}"><i aria-hidden="true">{icone(k, c)}</i>'
        f'<span><b>{E(o["besoins"][k][0])}</b><small>{E(o["besoins"][k][1])}</small></span></label>' for k in BESOINS)
    seances = ''.join(f'<template data-s="{m}">{c.seances([m])}</template>' for m in toutes_seances() if c.seance(m))
    dessins = ''.join(f'<template data-c="{k}">{ciel(k)}</template>' for k in CIELS)
    nq = len(ETAPES) - 1
    questions = ''.join(etape(c, q[0], q[2], q[3], ETAPES[ETAPES.index(q[0]) + 1]) for q in QUESTIONS)
    return (
        DEFS + '<div class="hu" data-e="ciel"><div class="hu-aura" aria-hidden="true"></div>'
        f'<div class="hu-top"><button type="button" class="hu-ret" aria-label="{E(o["retour"])}" hidden>←</button>'
        '<ol class="hu-pas" aria-hidden="true"><li class="on"></li>' + '<li></li>' * (nq - 1) + '</ol>'
        f'<span class="hu-n" aria-live="polite">{E(o["etape"].replace("{n}", "1").replace("{t}", str(nq)))}</span></div>'
        # 1. le ciel
        f'<fieldset class="hu-e" data-e="ciel" tabindex="-1"><legend class="hu-q"><span class="ot-h">{E(o["q_ciel"])}</span></legend>'
        f'<p class="hu-aide">{E(o["q_ciel_aide"])}</p><div class="hu-ciels">{ciels}</div>'
        f'<div class="hu-cmd hu-cmd1"><button type="button" class="ot-btn hu-suite" data-vers="emo" disabled>{E(o["continuer"])}</button></div>'
        '<p class="hu-deja" hidden></p><div class="hu-sem hu-sem0" hidden></div></fieldset>'
        # 2. le mot
        f'<fieldset class="hu-e" data-e="emo" tabindex="-1" hidden><legend class="hu-q"><span class="hu-tete"></span>'
        f'<span class="ot-h">{E(o["q_mot"])}</span></legend><p class="hu-aide">{E(o["q_mot_aide"])}</p>'
        f'<div class="hu-mots">{mots}</div><button type="button" class="hu-autres" aria-expanded="false">{E(o["autres_mots"])}</button>'
        f'<div class="hu-cmd"><button type="button" class="ot-btn hu-suite" data-vers="force" disabled>{E(o["continuer"])}</button></div></fieldset>'
        # 3. l'intensité
        f'<div class="hu-e" data-e="force" tabindex="-1" hidden><p class="hu-q"><span class="ot-h" id="hu-qf">{E(o["q_force"])}</span></p>'
        f'<p class="hu-aide">{E(o["q_force_aide"])}</p><div class="hu-scene hu-scene-f"></div>'
        f'<div class="hu-force"><output class="hu-fv" for="hu-fr" aria-live="polite"></output>'
        f'<input class="ot-range" id="hu-fr" type="range" min="1" max="10" step="1" value="5" style="--v:44.4%" aria-labelledby="hu-qf">'
        f'<div class="hu-bornes" aria-hidden="true"><span>{E(o["force_min"])}</span><span>{E(o["force_max"])}</span></div></div>'
        f'<div class="hu-cmd"><button type="button" class="ot-btn hu-suite" data-vers="{ETAPES[3]}">{E(o["continuer"])}</button></div></div>'
        + questions +
        # 4. le besoin
        f'<fieldset class="hu-e" data-e="besoin" tabindex="-1" hidden><legend class="hu-q">{q_icone(c, Q_BESOIN)}<span class="ot-h">{E(o["q_besoin"])}</span></legend>'
        f'<p class="hu-aide">{E(o["q_besoin_aide"])}</p><div class="hu-besoins">{besoins}</div>'
        f'<div class="hu-cmd"><button type="button" class="ot-btn hu-suite" data-vers="res" disabled>{E(o["voir"])}</button></div></fieldset>'
        # 5. le programme (rempli par le script ; bloc de l'app écrit ici)
        f'<section class="hu-e hu-res" data-e="res" tabindex="-1" hidden aria-label="{E(o["res_aria"])}"><div class="hu-r"><div class="hu-r-in"></div>'
        f'<div class="hu-act"><button type="button" class="ot-btn2 hu-partage">{E(o["partager"])}</button>'
        f'<button type="button" class="ot-btn2 hu-refaire">{E(o["refaire"])}</button></div>'
        + c.bloc_app(o['app_fin'], 'resultat') + '</div></section>'
        '<span class="ot-sr hu-dire" role="status" aria-live="polite"></span>'
        f'<div hidden>{dessins}{seances}</div></div>')


def donnees(c):
    o = c.o
    return {
        'humeur': {
            'ciels': CIELS, 'sugg': SUGG,
            'emos': {k: {'th': v[0], 'l': v[1], 'p': v[2], 'cal': v[3], 'ids': [m for m in v[4] if c.seance(m)]} for k, v in EMOS.items()},
            'besoins': {k: {'o': v[0], 'r': v[1], 'ids': [m for m in v[2] if c.seance(m)]} for k, v in BESOINS.items()},
            'outils': outils(c),
            'etapes': ETAPES, 'cles': {q[0]: q[1] for q in QUESTIONS},
            'aide_o': AIDE_OUTIL, 'decl_o': DECL_OUTIL, 'nuit_o': NUIT_OUTIL,
            'nuit_ids': NUIT_IDS, 'energie_ids': ENERGIE_IDS, 'corps_ids': CORPS_IDS,
            'mins': {m: c.seance(m)['min'] for m in toutes_seances() if c.seance(m)},
            'txt': {k: o[k] for k in ('ciels', 'emos', 'besoins', 'forces', 'messages', 'conseils', 'maintenant', 'souffle_aide',
                                      'gestes', 'autour_g', 'decl_g', 'aide_g', 'pq', 'temps_d', 'soir_nuit', 'outil2')},
        },
        't': {k: o[k] for k in ('etape', 'force_v', 'res_k', 'res_force', 'oracle_cite', 'lourd', 'lourd2', 'prog_t', 'p_now', 'p_now_d', 'p_day',
                                'p_day_d', 'p_eve', 'p_eve_d', 'p_eve_t', 'p_eve_p', 'souffle_b', 'souffle_stop', 'inspire', 'expire',
                                'souffle_fin', 'souffle_encore', 'semaine_t', 'semaine_0', 'semaine_1', 'semaine_n', 'semaine_aide', 'effacer', 'effacer_ok', 'efface', 'jour_ciel', 'revoir',
                                'deja', 'partage', 'autres_mots', 'moins_mots', 'q_mot_aide', 'dire_res', 'ouvrir', 'vide_j', 'pq_t', 'now_1', 'now_15',
                                'rap_b', 'rap_titre', 'rap_desc', 'rap_fichier', 'rap_ok')},
    }


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o.get('aria') or c.d.get('h1'), 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Web', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}}]
