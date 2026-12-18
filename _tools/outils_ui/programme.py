# -*- coding: utf-8 -*-
"""Programme de méditation sur 7 jours (11-12-2026). Cinq choix (intention, temps par jour, expérience, moment et heure,
jour de départ) donnent un plan jour par jour. Chaque jour : une séance de l'app ouverte dès le départ (jamais deux fois la
même, de plus en plus longue jusqu'au temps choisi ; jour 1 d'apprentissage pour qui débute), une mini-pratique avec un
outil du site, et « fait », qui remplit une lune : la semaine va du premier croissant à la pleine lune. Le plan se refait à
l'identique depuis son adresse (#pg=…), se partage, et s'ajoute à l'agenda (fichier .ics construit dans le navigateur :
sept rendez-vous, un rappel doux à l'heure choisie). Choix des séances et dessin : assets/outils/programme.js. Textes :
_tools/outils/programme_<langue>.json (clé « outil »). Rien n'est envoyé ailleurs : le plan et les jours cochés restent
dans le navigateur (MDO.garde).

11-12 (soir, « au minimum 10 questions […] que la personne trouve les questions utiles ») : douze questions au lieu de cinq,
posées une par une (icône peinte, barre de progression, retour, choix en un geste). Les sept nouvelles (QUESTIONS : ce qui
rend la pratique difficile, lieu, posture, voix ou silence, sons, sommeil, ce que la personne veut ressentir au jour 7)
changent le plan : séances préférées ou écartées (BONUS, MALUS), séance du jour 7 (FIN_IDS), mini-pratiques, suite de la
séance, un « conseil du jour » par réponse et de courtes lignes « pourquoi ce plan ». L'adresse d'un plan garde ses cinq
premiers champs et reçoit sept chiffres de plus (calme-10-0-soir-1900-2013120) : un plan d'avant se relit et se redessine
à l'identique. Icônes : assets/outils/icones/q-*.webp (travail/humeur/icones/faire_icones.py).

Tour 3 (12-12) : « Et après le jour 7 ? » sous les sept jours : une deuxième semaine (le même but, un temps de plus, ou des
séances un peu plus avancées au temps le plus long) et le défi de 21 jours du thème voisin (DEFI_TH, defi_min : #calme-21-10).
« Continuer sur un autre appareil » : un lien qui emporte le plan, sa date de départ et les jours faits
(#pg-<plan>-r<aaaammjj>f<sept 0 ou 1>), partagé par le téléphone ou copié sur ordinateur, sans mesure d'audience."""
import importlib.util, math, os, sys

SEANCES_THEME = ['learningBasics', 'fourMin', 'calm', 'emotionalGrowth']   # 18-12 : débuter et garder l’habitude (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'programme', 'defis/lumieres']   # 11-12 (soir) : lumières partagées avec les défis (braises, lanternes)


def _charge_types():
    """Contournement (11-12) : « types » est aussi un module de Python, déjà chargé par outils.py ; outils.ui('types') rendrait
    ce module-là, jamais _tools/outils_ui/types.py. Même code que test.py (qui l'installe d'habitude le premier) : sans effet
    s'il est déjà installé, ou si outils.py est corrigé un jour."""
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

OBJECTIFS = ['calme', 'stress', 'sommeil', 'concentration', 'emotions', 'energie', 'explorer']
# Séances de chaque intention, de la plus douce à la plus profonde : toutes ouvertes dès le départ dans l'app (points de
# déblocage à 0 au 11-12). programme.js en garde sept, une par jour, selon le temps, l'expérience et le moment.
POOLS = {
    'calme': ['learnFirstSilence', 'appren08', '4minut01', 'tradi08', 'tradi02', 'tradi05', 'appren02', 'appren04', 'corps04',
              'lieux02', 'lieux04', 'visual04', 'buddhi03', 'guides05', 'cosmiq01'],
    'stress': ['4minut05', '4minut01', '4minut06', 'corps07', 'tradi02', 'tradi05', 'appren02', 'corps01', 'corps04', 'lieux04',
               'corps02', 'corps05', 'visual04', 'lieux02', 'chi01', 'buddhi03', 'chi02'],
    'sommeil': ['4minut05', '4minut01', '4minut03', 'learnFirstSilence', 'tradi08', 'corps07', 'corps01', 'croiss03', 'corps04',
                'lieux04', 'corps05', 'corps02', 'corpsc03', 'visual04', 'lieux02', 'miniav01', 'guides01'],
    'concentration': ['appren08', 'tradi02', 'learnFirstSilence', '4minut10', 'croiss08', 'tradi04', 'appren02', 'appren04',
                      'appren06', 'visual04', 'visual03', 'visual02', 'buddhi03', 'buddhi04', 'chi01'],
    'emotions': ['4minut06', '4minut03', '4minut09', 'cons06', 'tradi03', 'tradi04', 'croiss09', 'ombre09', 'ombre08', 'croiss06',
                 'croiss03', 'corps02', 'ombre01', 'buddhi07', 'guides01'],
    'energie': ['4minut10', '4minut09', '4minut01', 'croiss09', 'tradi05', '4minut03', 'corps04', 'corps01', 'lieux04', 'lieux05',
                'visual03', 'miniav02', 'cons02', 'chi01', 'guides05', 'chi02'],
    'explorer': ['tradi05', '4minut01', 'learnFirstSilence', 'tradi08', 'tradi04', 'lieux04', 'lieux05', 'lieux06', 'lieux02', 'visual02', 'miniav02',
                 'consci04', 'consci05', 'guides04', 'miniav01', 'shaman03', 'savoir01', 'shaman02', 'trance07', 'microd01',
                 '3emeoe02', 'cosmiq01'],
}
# Séances courtes de secours (ouvertes elles aussi), si une intention manque de séances pour un petit temps
SECOURS = ['learnFirstSilence', 'appren08', '4minut01', '4minut05', '4minut03', '4minut10', 'tradi02', 'tradi03', 'tradi04',
           'tradi05', 'tradi08', 'cons06', 'croiss09']
DEBUT = ['learnFirstSilence', 'appren08', 'appren02']   # jour 1 de qui débute : une séance d'apprentissage
NUIT = {'corpsc03'}   # jamais le matin ni le midi
EVEIL = {'chi01', 'chi02', '4minut10', '4minut09', 'cons02', 'lieux05', 'miniav02'}   # plutôt pas au coucher
NIV = {'beginner': 0, 'intermediate': 1, 'advanced': 2}
MINUTES = [5, 10, 15, 20, 30]
MOMENTS = {'matin': '07:30', 'midi': '12:30', 'soir': '19:00', 'coucher': '22:30'}
# Mini-pratique de chaque jour avec un outil du site, et les échanges propres à certaines intentions (jour compté de 0)
ARC = ['sphere', 'humeur', 'bodyscan', 'sons', 'mandala', 'minuteur', 'defis']
OVR = {'stress': {1: 'stress', 3: 'jacobson'}, 'sommeil': {1: 'calcsommeil', 4: 'jacobson'}, 'concentration': {3: 'chrono'},
       'explorer': {4: 'types', 5: 'quizchakras'}}
# 11-12 (soir) : les sept nouvelles questions. (clé du formulaire, icône de la question (q-*), [(valeur, icône de la réponse)]).
# L'ordre des valeurs est celui des chiffres de l'adresse : ne pas le changer.
# 12-12 (demande d'Edouard : une petite icône à côté de chaque réponse, en lien avec elle) : une icône r-* par réponse
# (assets/outils/icones/, présentation commune de parcours.js), échelles comprises, avec les séries du site : lunes (durée,
# sommeil : plus pleine = plus), pousse → arbre (expérience). « ql » prend une autre icône de question (la personne face à
# la montagne) : le pavillon montre maintenant la réponse « À la maison ». Table et planches :
# ~/Documents/outils-meditadream-0812/travail/quiz-icones-reponses/.
QUESTIONS = [
    ('qf', 'pousse-sur-rocher', [('temps', 'r-sablier'), ('pensees', 'r-tourbillon-eau'), ('oubli', 'r-cloche-bronze'),
                                 ('endors', 'r-chat-endormi'), ('agite', 'r-libellule'), ('rien', 'r-galets')]),
    ('ql', 'face-a-la-montagne', [('maison', 'r-pavillon'), ('travail', 'r-livre-et-plume'), ('dehors', 'r-arbre'),
                                  ('partout', 'r-chemin-de-pierre')]),
    ('qp', 'meditant', [('assise', 'r-coussin-zafu'), ('dos', 'r-corps-allonge'), ('marche', 'r-marcheur'), ('nesais', 'r-boussole')]),
    ('qv', 'conque', [('guidee', 'r-lanterne-allumee'), ('mixte', 'r-yin-yang'), ('silence', 'r-enso')]),
    ('qs', 'carillon', [('nature', 'r-cascade'), ('bols', 'r-bol-chantant'), ('frequences', 'r-diapason'),
                        ('sans', 'r-plume-blanche')]),
    ('qd', 'lune-sur-nuage', [('bien', 'r-lune-7'), ('moyen', 'r-lune-4'), ('mal', 'r-lune-1')]),
    ('qe', 'lotus-dore', [('calme', 'r-jardin-zen'), ('clarte', 'r-cristal'), ('energie', 'r-soleil-dore'), ('douceur', 'r-coeur-quartz'),
                          ('fierte', 'r-etoile-cristal')]),
]
ECHELLES = {'qv', 'qd'}   # une seule colonne, dans l'ordre de l'échelle
# Icônes des réponses des écrans « minutes » (MINUTES), « niveau » (o['niveaux']) et « début » (o['debuts']), dans leur ordre
ICONES_M = ['r-lune-2', 'r-lune-3', 'r-lune-4', 'r-lune-5', 'r-lune-7']
ICONES_N = ['r-pousse-debut', 'r-boule-de-mousse', 'r-arbre']
ICONES_D = ['r-sandales', 'r-marque-page']
Q_ICONE = {'o': 'etoile-sur-lotus', 'm': 'sablier', 'n': 'escalier-lanternes', 'mo': 'clochette', 'd': 'porte-ouverte'}
ORDRE = ['o', 'm', 'n', 'qf', 'mo', 'ql', 'qp', 'qv', 'qs', 'qd', 'qe', 'd']   # ordre des douze écrans
# Séances préférées (toutes déjà dans POOLS ou SECOURS, donc ouvertes) ou écartées selon les réponses ; séance du jour 7
BONUS = {'qf': {'pensees': ['appren02', 'appren08', 'tradi02', '4minut01', 'corps01'], 'endors': ['appren04', 'tradi05', '4minut10'],
                'agite': ['tradi05', 'corps01', 'chi01']},
         'ql': {'travail': ['appren04', '4minut05', 'tradi02'], 'dehors': ['tradi05', 'appren04']},
         'qp': {'dos': ['corps01', 'corps02', 'corps05', 'corps04'], 'marche': ['tradi05', 'appren04']},
         'qv': {'silence': ['learnFirstSilence', 'tradi08']},
         'qd': {'mal': ['corpsc03', 'corps05', '4minut05']}}
MALUS = {'endors': ['corpsc03', 'corps05', 'corps02'], 'dehors': ['corpsc03']}
FIN_IDS = {'calme': ['4minut01', 'corps04', 'lieux02'], 'clarte': ['tradi02', 'buddhi03', 'appren02'], 'energie': ['4minut10', 'chi01', 'lieux05'],
           'douceur': ['cons06', 'tradi03', 'croiss03'], 'fierte': ['croiss09', '4minut03', 'croiss08']}
ICONES = '/assets/outils/icones/q-'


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
    return (f'<img class="pg-ri" src="{R_ICONES}{nom}.webp" srcset="{R_ICONES}{nom}.webp 2x, {R_ICONES}{nom}-3x.webp 3x" '
            f'width="{px}" height="{px}" alt="{d}" title="{d}" aria-hidden="true" loading="lazy" decoding="async" data-nosm>')
PHASES = [0.14, 0.28, 0.42, 0.56, 0.7, 0.85, 1.0]   # lune éclairée chaque jour, du croissant à la pleine lune
DOSSIER = {'fr': 'outils', 'en': 'tools', 'es': 'herramientas'}
PLAN = {'minuteur': ('minuteur-en-ligne', 'meditation-timer-online', 'temporizador-online'),
        'chrono': ('chronometre-en-ligne', 'online-stopwatch', 'cronometro-online'),
        'sons': ('bruit-blanc-sons-relaxants', 'white-noise-nature-sounds', 'ruido-blanco-sonidos-relajantes'),
        'sphere': ('inspirer-expirer', 'breathing-bubble', 'inhala-exhala'),
        'mandala': ('mandala-anime', 'mandala-meditation', 'mandala-animado'),
        'types': ('quel-type-de-meditation', 'meditation-styles-quiz', 'que-tipo-de-meditacion-me-conviene'),
        'quizchakras': ('quiz-chakras', 'chakra-quiz', 'test-chakras'),
        'stress': ('test-de-stress', 'stress-level-test', 'test-de-estres'),
        'calcsommeil': ('calculateur-de-sommeil', 'sleep-calculator', 'calculadora-de-sueno'),
        'defis': ('defi-30-jours', '30-day-challenge', 'reto-30-dias'),
        'defi21': ('defi-21-jours', '21-day-challenge', 'reto-21-dias'),
        'humeur': ('meteo-des-emotions', 'mood-check-in', 'como-me-siento-hoy'),
        'jacobson': ('relaxation-musculaire-progressive', 'progressive-muscle-relaxation', 'relajacion-muscular-progresiva'),
        'respiration': None,
        'bodyscan': ('body-scan-guide', 'guided-body-scan', 'body-scan-guiado')}

# 11-12 (soir) : dessins peints dans le style de l'app (Edouard : « refais vraiment tous les dessins […] avec du bien plus joli,
# coloré, réaliste ») : intentions et moments en images de l'app, lunes peintes (phases tirées de la pleine lune de l'app),
# lanterne qui s'allume sur « fait », étoile de cristal, clochette et théière des boutons. assets/outils/programme/, 1x et 2x.
IMG = '/assets/outils/programme/'
PEINT = {'calme': 'bol-de-lotus', 'stress': 'galets-empiles', 'sommeil': 'lune-sur-nuage', 'concentration': 'cristal-de-roche',
         'emotions': 'coeur-de-quartz-rose', 'energie': 'phenix-dore', 'explorer': 'porte-des-etoiles',
         'matin': 'moineau-sur-cerisier', 'midi': 'soleil-dore', 'soir': 'lanterne-de-papier', 'coucher': 'fenetre-sur-la-lune'}
ALT = {
    'bol-de-lotus': ('Bol de céramique où flotte un lotus rose', 'Ceramic bowl with a floating pink lotus', 'Cuenco de cerámica con un loto rosa flotando'),
    'galets-empiles': ('Galets empilés entre des feuilles vertes', 'Stacked pebbles among green leaves', 'Guijarros apilados entre hojas verdes'),
    'lune-sur-nuage': ('Croissant de lune doré posé sur un nuage', 'Golden crescent moon resting on a cloud', 'Luna creciente dorada sobre una nube'),
    'cristal-de-roche': ('Cristal de roche limpide posé dans la mousse', 'Clear rock crystal resting in moss', 'Cristal de roca transparente sobre el musgo'),
    'coeur-de-quartz-rose': ('Cœur de quartz rose sur un lotus doré', 'Rose quartz heart on a golden lotus', 'Corazón de cuarzo rosa sobre un loto dorado'),
    'phenix-dore': ('Phénix doré aux ailes déployées', 'Golden phoenix with spread wings', 'Fénix dorado con las alas abiertas'),
    'porte-des-etoiles': ('Porte de pierre ouverte sur un ciel étoilé', 'Stone archway opening onto a starry sky', 'Arco de piedra abierto a un cielo estrellado'),
    'moineau-sur-cerisier': ('Moineau posé sur une branche de cerisier en fleurs', 'Sparrow perched on a blossoming cherry branch', 'Gorrión posado en una rama de cerezo en flor'),
    'soleil-dore': ('Soleil doré rayonnant', 'Radiant golden sun', 'Sol dorado radiante'),
    'lanterne-de-papier': ('Lanterne de papier peinte de fleurs de prunier', 'Paper lantern painted with plum blossoms', 'Farol de papel pintado con flores de ciruelo'),
    'fenetre-sur-la-lune': ('Fenêtre ronde ouverte sur la lune et un lac', 'Round window opening onto the moon and a lake', 'Ventana redonda abierta a la luna y un lago'),
    'cloche-de-rappel': ('Clochette de bronze à manche de bois', 'Bronze hand bell with a wooden handle', 'Campanilla de bronce con mango de madera'),
    'theiere-de-partage': ('Théière turquoise et sa tasse de thé', 'Turquoise teapot with a cup of tea', 'Tetera turquesa con su taza de té'),
}


def peint(c, nom, t1, t2, w, h, titre, cls=''):
    """<img> d'un dessin peint (1x, 2x), décoratif : alt et titre dans la langue de la page, aria-hidden (le texte voisin dit tout)."""
    alt = ALT[nom][('fr', 'en', 'es').index(c.lang)] if c.lang in ('fr', 'en', 'es') else ALT[nom][1]
    b = IMG + nom
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{b}-{t1}.webp" srcset="{b}-{t1}.webp 1x, {b}-{t2}.webp 2x" '
            f'width="{w}" height="{h}" alt="{c.E(alt)}" title="{c.E(titre)}" loading="lazy" decoding="async" data-nosm aria-hidden="true">')



CSS = """
.pg{position:relative}
.ot-card .pg [hidden]{display:none!important}
.pg svg{overflow:visible}
/* accueil : sept lunes en arc, du croissant à la pleine lune, qui s'allument tour à tour */
.pg-intro{text-align:center;max-width:620px;margin:0 auto}
.pg-ciel{position:relative;width:min(360px,94%);margin:-4px auto 6px}
.pg-ciel::before{content:"";position:absolute;inset:4% 2% -10%;z-index:-1;border-radius:50%;
 background:radial-gradient(46% 50% at 50% 70%,rgba(243,220,166,.16),rgba(var(--acc-rgb),.1) 45%,rgba(var(--acc-rgb),0) 72%);filter:blur(6px)}
.pg-ciel svg{display:block;width:100%;height:auto}
.pg-arc{fill:none;stroke:rgba(212,175,106,.32);stroke-width:1;stroke-dasharray:1.5 6;stroke-linecap:round}
.pg-st{fill:#fff7e8;opacity:.35;animation:pg-sc 5s ease-in-out infinite}
.pg-st2{opacity:.55;animation:pg-sc 6.5s ease-in-out infinite}.pg-st2+.pg-st2{animation-delay:-2.4s}
.pg-st:nth-child(2n){animation-delay:-2.2s}.pg-st:nth-child(3n){animation-delay:-3.6s}
@keyframes pg-sc{50%{opacity:.9}}
.pg{--pg-lot0:url(/assets/outils/programme/lanterne-eteinte-48.webp);--pg-lot1:url(/assets/outils/programme/lanterne-allumee-48.webp);--pg-et:url(/assets/outils/programme/etoile-de-cristal-32.webp);
 --pg-lotus:url(/assets/outils/programme/lotus-dore-112.webp)}
@supports (background-image:image-set(url(a.webp) 1x)){.pg{
 --pg-lot0:image-set(url(/assets/outils/programme/lanterne-eteinte-24.webp) 1x,url(/assets/outils/programme/lanterne-eteinte-48.webp) 2x);
 --pg-lot1:image-set(url(/assets/outils/programme/lanterne-allumee-24.webp) 1x,url(/assets/outils/programme/lanterne-allumee-48.webp) 2x);
 --pg-et:image-set(url(/assets/outils/programme/etoile-de-cristal-16.webp) 1x,url(/assets/outils/programme/etoile-de-cristal-32.webp) 2x);
 --pg-lotus:image-set(url(/assets/outils/programme/lotus-dore-56.webp) 1x,url(/assets/outils/programme/lotus-dore-112.webp) 2x)}}
.pg-lr{fill:none;stroke:rgba(212,175,106,.3);stroke-width:.7}
.pg-l1{opacity:.34;transition:opacity .9s,filter .9s}
.pg-ciel .pg-l1{opacity:.3}
.pg-ciel .pg-m7 .pg-l1{filter:drop-shadow(0 0 7px rgba(243,220,166,.85))}
.pg-h{margin:2px 0 8px;font:600 clamp(26px,3.2vw,34px)/1.12 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.pg-p{margin:0 auto;max-width:520px;color:var(--ink);font-size:16px;line-height:1.5}
.pg-dern{margin:14px 0 0;font-size:14.5px;color:var(--muted)}
/* formulaire : douze questions, une par écran (11-12 au soir) */
.pg-nav{display:flex;align-items:center;gap:12px;margin:14px 0 0;min-height:42px}
.pg-ret{flex:none;width:42px;height:42px;border:1px solid var(--line);border-radius:50%;background:none;color:var(--ink);cursor:pointer;font-size:18px;line-height:1}
.pg-ret:hover{border-color:var(--gold);color:var(--gold)}
.pg-ret:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.ot-card .pg .pg-ret[hidden]{display:inline-block!important;visibility:hidden}
.pg-pas{display:flex;gap:3px;list-style:none;margin:0;padding:0;flex:1;min-width:0}
.pg-pas li{flex:1;height:4px;border-radius:99px;background:rgba(255,255,255,.12);transition:background .3s}
.pg-pas li.on{background:linear-gradient(90deg,#b8934f,#F3D9A4)}
.pg-n{flex:none;font-size:13.5px;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.pg-f{border:0;margin:6px auto 0;padding:0;min-width:0;max-width:720px;animation:pg-entre .4s ease both}
@keyframes pg-entre{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.pg-f legend{display:block;width:100%;padding:0;margin:0 0 6px;text-align:center;outline:none;
 font:600 clamp(25px,3.1vw,32px)/1.14 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.pg-qi{display:flex;align-items:center;justify-content:center;width:108px;height:108px;margin:0 auto 2px;border-radius:50%;
 background:radial-gradient(circle,rgba(226,194,133,.18),rgba(226,194,133,0) 70%)}
.pg-qi img{display:block;width:72px;height:72px;max-width:none;filter:drop-shadow(0 4px 6px rgba(0,0,0,.45))}
.pg-aide{margin:0 auto 18px;max-width:50ch;text-align:center;font-size:15px;line-height:1.5;color:var(--muted)}
.pg-ch-2{grid-template-columns:repeat(2,minmax(0,1fr))}
.pg-ch-1{grid-template-columns:minmax(0,1fr);max-width:460px;margin:0 auto}
.pg-c-t small{display:block;margin-top:2px;font-size:13px;line-height:1.35;color:var(--muted)}
.pg-seg{max-width:520px;margin:0 auto}
.pg-heure{justify-content:center}
/* le plan : pourquoi ce plan, conseil du jour */
.pg-pq{list-style:none;margin:18px auto 0;padding:12px 16px;max-width:600px;text-align:left;border-radius:16px;border:1px solid rgba(226,194,133,.28);background:rgba(226,194,133,.05)}
.pg-pq-k{margin:0 0 6px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.pg-pq li{position:relative;margin:5px 0 0;padding-left:20px;font-size:14.5px;line-height:1.5;color:var(--ink)}
.pg-pq li:not(.pg-pq-k)::before{content:"";position:absolute;left:0;top:4px;width:13px;height:13px;background:var(--pg-et) center/contain no-repeat}
.pg-pq li.pg-pq-k{padding-left:0}
.pg-tip{margin:10px 0 0;font-size:14.5px;line-height:1.5;color:var(--ink)}
.pg-tip b{margin-right:8px;font:600 10.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:rgb(var(--acc-rgb))}
.pg-ch{display:grid;gap:10px}
.pg-ch-obj{grid-template-columns:repeat(auto-fill,minmax(176px,1fr))}
.pg-ch-3{grid-template-columns:repeat(3,minmax(0,1fr))}
.pg-ch-mom{grid-template-columns:repeat(4,minmax(0,1fr))}
.pg-c{position:relative;display:flex;align-items:center;gap:12px;min-height:56px;padding:10px 14px;box-sizing:border-box;border:1px solid rgba(255,255,255,.14);
 border-radius:16px;background:rgba(255,255,255,.03);color:var(--ink);font-size:15px;line-height:1.3;cursor:pointer;hyphens:none;
 transition:border-color .15s,background .15s,box-shadow .2s;-webkit-tap-highlight-color:transparent}
.pg-c:hover{border-color:rgba(212,175,106,.5)}
.pg-c input,.pg-seg input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.pg-c-i{flex:none;display:grid;place-items:center;width:40px;height:40px;border-radius:50%;
 background:radial-gradient(circle at 50% 42%,rgba(255,232,185,.18),rgba(var(--acc-rgb),.1) 55%,rgba(10,20,24,.35) 74%);box-shadow:0 0 0 1px rgba(var(--acc-rgb),.22);
 transition:box-shadow .3s,background .3s}
.pg-c-i img{width:40px;height:40px;object-fit:contain;filter:drop-shadow(0 2px 4px rgba(0,0,0,.55));transition:transform .3s}
.pg-c:hover .pg-c-i img,.pg-c.on .pg-c-i img{transform:scale(1.1)}
.pg-c-i img.pg-ri{width:36px;height:36px}
.pg-c.on{border-color:rgba(212,175,106,.85);background:linear-gradient(135deg,rgba(212,175,106,.15),rgba(var(--acc-rgb),.07));
 box-shadow:0 0 0 1px rgba(212,175,106,.3) inset,0 12px 28px -18px rgba(212,175,106,.9)}
.pg-c.on .pg-c-i{background:radial-gradient(circle at 50% 45%,rgba(255,226,170,.42),rgba(212,175,106,.18) 58%,rgba(10,20,24,.2) 74%);
 box-shadow:0 0 0 1px rgba(226,194,133,.85),0 0 16px -2px rgba(255,210,140,.75)}
.pg-c:has(input:focus-visible),.pg-seg label:has(input:focus-visible){outline:2px solid var(--gold);outline-offset:2px}
.pg-seg{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;padding:4px;border-radius:99px;border:1px solid rgba(255,255,255,.14);background:rgba(0,0,0,.2)}
.pg-seg.pg-seg-2{grid-template-columns:repeat(2,minmax(0,1fr));max-width:380px}
.pg-seg label{position:relative;display:grid;place-items:center;min-height:44px;border-radius:99px;cursor:pointer;color:var(--ink);
 font:500 14.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:background .2s,color .2s,box-shadow .2s;-webkit-tap-highlight-color:transparent}
.pg-seg label span{white-space:nowrap}
.pg-seg b{font:600 20px/1 'Cormorant Garamond',Georgia,serif}
.pg-seg label.on{background:linear-gradient(135deg,#E2C285,#b8934f);color:#161122;box-shadow:0 8px 20px -10px rgba(212,175,106,.95)}
/* 12-12 : une icône à gauche de chaque réponse (lunes des minutes, début) ; sur téléphone, la lune passe au-dessus des minutes */
.pg-seg.pg-ic label{grid-auto-flow:column;gap:8px;min-height:50px;padding:0 6px}
.pg-seg .pg-ri{display:block;width:36px;height:36px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.5))}
.pg-seg label.on .pg-ri{filter:drop-shadow(0 1px 2px rgba(22,17,34,.55))}
.pg-heure{display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:12px 0 0;color:var(--muted);font-size:14.5px}
.pg-heure label{display:inline-flex;align-items:center;min-height:40px}
.pg-heure input{min-height:44px;padding:0 14px;box-sizing:border-box;border-radius:12px;border:1px solid rgba(212,175,106,.5);background:rgba(0,0,0,.25);
 color:#fff7e8;font:600 17px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color-scheme:dark}
.pg-heure input:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.pg-go{margin:30px 0 0;text-align:center}
.pg-msg{margin:12px 0 0;color:#f4c3a8;font-size:14.5px}
/* le plan */
.pg-tete{text-align:center;max-width:660px;margin:0 auto}
.pg-titre{margin:0 0 8px;font:600 clamp(27px,3.4vw,36px)/1.1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.pg-sous{margin:0;color:var(--muted);font-size:15px}
.pg-lunes{display:flex;justify-content:center;gap:clamp(6px,1.8vw,16px);margin:22px 0 10px}
.pg-ln{display:grid;justify-items:center;gap:7px;font:600 11.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted)}
.pg-ln .pg-lune{width:clamp(30px,6vw,42px);height:auto}
.pg-ln .pg-l1,.pg-j .pg-l1{filter:saturate(.4) brightness(.8) drop-shadow(0 0 0 rgba(243,220,166,0))}
.pg-lune.on .pg-l1{opacity:1;filter:saturate(1) brightness(1) drop-shadow(0 0 4px rgba(243,220,166,.8))}
.pg-ln.auj i{color:#fff7e8}.pg-ln.auj .pg-lr{stroke:#fff7e8;stroke-width:1.1}
.pg-lune.pg-eclat{animation:pg-eclat 1.6s ease-out}
@keyframes pg-eclat{0%{filter:none;transform:scale(1)}30%{filter:drop-shadow(0 0 12px rgba(255,236,190,.95));transform:scale(1.12)}100%{filter:none;transform:scale(1)}}
.pg-ln i{font-style:normal}
.pg-prog{margin:4px 0 0;font-size:15px;color:var(--ink)}
.pg-jours{list-style:none;margin:28px 0 0;padding:0;display:grid;gap:12px}
.pg-j{display:grid;grid-template-columns:52px minmax(0,1fr);gap:14px}
.pg-j-n{position:relative;display:grid;justify-items:center;align-content:start;padding-top:12px}
.pg-j-n::after{content:"";position:absolute;top:58px;bottom:-24px;left:50%;width:3px;margin-left:-1px;
 background:radial-gradient(circle,rgba(226,194,133,.6) 0 1px,rgba(226,194,133,0) 1.6px) 0 0/3px 8px repeat-y;-webkit-mask:linear-gradient(#000,rgba(0,0,0,.15));mask:linear-gradient(#000,rgba(0,0,0,.15))}
.pg-j:last-child .pg-j-n::after{display:none}
.pg-j-n .pg-lune{width:38px;height:auto}
.pg-j-c{min-width:0;border:1px solid rgba(255,255,255,.1);border-radius:22px;padding:14px 16px 16px;background:rgba(255,255,255,.025);transition:border-color .3s,background .3s,box-shadow .3s}
.pg-j.auj .pg-j-c{border-color:rgba(212,175,106,.6);box-shadow:0 16px 36px -24px rgba(212,175,106,.85)}
.pg-j.fait .pg-j-c{border-color:rgba(var(--acc-rgb),.5);background:linear-gradient(135deg,rgba(var(--acc-rgb),.08),rgba(255,255,255,.02))}
.pg-j-tete{display:flex;align-items:center;justify-content:space-between;gap:8px 12px;flex-wrap:wrap}
.pg-j-d{margin:0;display:flex;align-items:baseline;gap:6px 10px;flex-wrap:wrap}
.pg-j-d b{font:600 23px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.pg-j-d span{font-size:13.5px;color:var(--muted)}
.pg-auj{align-self:center;padding:5px 9px;border-radius:99px;background:linear-gradient(135deg,#E2C285,#b8934f);color:#161122;
 font:600 10.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;font-style:normal;letter-spacing:.14em;text-transform:uppercase}
.pg-j-e{margin:8px 0 10px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:rgb(var(--acc-rgb))}
.pg-med{grid-template-columns:minmax(0,1fr)}
.pg-med a>span:first-child:empty{width:50px;height:50px;border-radius:14px;border:1px solid rgba(243,217,164,.3);
 background:var(--pg-lotus) center/76% no-repeat,radial-gradient(circle at 50% 40%,rgba(255,220,160,.3),rgba(var(--acc-rgb),.08) 72%)}
.pg-fait{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px;border-radius:99px;border:1px solid rgba(var(--acc-rgb),.6);
 background:rgba(var(--acc-rgb),.05);color:var(--ink);font:500 14.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer;
 transition:background .25s,color .25s,border-color .25s,transform .15s;-webkit-tap-highlight-color:transparent}
.pg-fait svg{display:none}
.pg-fait::before{content:"";flex:none;width:12px;height:24px;background:var(--pg-lot0) center/contain no-repeat;transition:filter .5s}
.pg-fait[aria-pressed=true]::before{background-image:var(--pg-lot1);filter:drop-shadow(0 0 5px rgba(255,236,190,.95))}
.pg-fait:hover{border-color:rgb(var(--acc-rgb))}
.pg-fait:active{transform:scale(.97)}
.pg-fait[aria-pressed=true]{background:rgb(var(--acc-rgb));border-color:transparent;color:#0f1a17}
.pg-fait:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.pg-plus{margin:10px 0 0;font-size:14px;color:var(--muted)}
.pg-plus::before{content:"+";margin-right:6px;color:var(--gold);font-weight:700}
.pg-micro{display:flex;flex-wrap:wrap;align-items:center;gap:0 10px;margin:12px 0 0;padding-top:8px;border-top:1px dashed rgba(255,255,255,.12);font-size:14.5px}
.pg-micro-k{display:inline-flex;align-items:center;gap:6px;font:600 10.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.pg-micro-k svg{display:none}
.pg-micro-k::before{content:"";flex:none;width:15px;height:15px;background:var(--pg-et) center/contain no-repeat;filter:drop-shadow(0 0 3px rgba(190,220,255,.7))}
.pg-micro a{display:inline-flex;align-items:center;min-height:40px;color:var(--ink);text-decoration:underline;text-decoration-color:rgba(212,175,106,.5);text-underline-offset:3px}
.pg-micro a:hover{color:#fff7e8;text-decoration-color:var(--gold)}
.pg-fini{margin:22px 0 0;padding:20px 18px;border-radius:22px;text-align:center;border:1px solid rgba(212,175,106,.55);
 background:radial-gradient(60% 90% at 50% 0%,rgba(243,220,166,.18),rgba(243,220,166,0) 70%),rgba(212,175,106,.05)}
.pg-fini{position:relative}
.pg-fini .pg-lune{width:68px;height:auto;margin:0 auto 8px;display:block;animation:pg-lueur 6s ease-in-out infinite}
.pg-fini .pg-l1{opacity:1;filter:drop-shadow(0 0 10px rgba(243,220,166,.9))}
.pg-fini .pg-lr{stroke:rgba(243,220,166,.35)}
@keyframes pg-lueur{0%,100%{filter:drop-shadow(0 0 6px rgba(243,220,166,.35))}50%{filter:drop-shadow(0 0 18px rgba(243,220,166,.7))}}
.pg-fete .pg-lune{animation:pg-eclat 2.2s ease-out,pg-lueur 6s ease-in-out 2.2s infinite}
.pg-fini b{display:block;font:600 26px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.pg-fini p{margin:6px 0 0}
.pg-actions{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:26px 0 0}
.pg-actions img{width:24px;height:24px;object-fit:contain;filter:drop-shadow(0 1px 2px rgba(0,0,0,.45))}
.pg-go .ot-btn>span{display:inline-block;width:18px;height:18px;font-size:0;background:var(--pg-et) center/contain no-repeat;
 filter:drop-shadow(0 0 3px rgba(255,255,255,.8))}
.pg-note{margin:10px 0 0;text-align:center;font-size:13.5px;color:var(--muted)}
/* tour 3 (12-12) : « Et après le jour 7 ? » et « Continuer sur un autre appareil » */
.pg-apres{margin:22px 0 0}
.pg-apres>.ot-k{margin:0 0 10px;text-align:center}
.pg-apres-l{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.pg-apres-l li[hidden]{display:none}
.pg-apres-l a{display:flex;align-items:center;gap:12px;height:100%;box-sizing:border-box;padding:11px 14px 11px 11px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(212,175,106,.32);background:linear-gradient(180deg,rgba(212,175,106,.07),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.pg-apres-l a:hover{border-color:rgba(212,175,106,.75);background:rgba(212,175,106,.11)}
.pg-ai{flex:0 0 46px;display:flex;align-items:center;justify-content:center;width:46px;height:46px;border-radius:50%;
 border:1px solid rgba(212,175,106,.42);background:radial-gradient(circle at 50% 35%,rgba(243,220,166,.2),rgba(243,220,166,.02) 70%)}
.pg-ai .pg-lune{width:34px;height:auto}
.pg-ai img.ot-ic{width:38px;height:38px}
.pg-apres-l b{display:block;font:600 18px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.pg-apres-l em{display:block;margin-top:3px;font:normal 13px/1.4 'Avenir Next',sans-serif;color:var(--muted)}
.pg-apres-l a>span:last-child{flex:1;min-width:0}
.pg-ail{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:0 8px;margin:6px 0 0;text-align:center;font-size:13px;color:var(--dim,var(--muted))}
.pg-ail-b{display:inline-flex;align-items:center;gap:7px;min-height:40px;padding:0 4px;border:0;background:none;color:var(--gold);
 font:600 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.pg-ail-b svg{flex:none;width:17px;height:17px}
.pg-ail-b:focus-visible{outline:2px solid var(--gold);outline-offset:2px;border-radius:6px}
@media (max-width:560px){.pg-apres-l{grid-template-columns:1fr}}
.pg-app{margin:26px 0 0}
.pg-app .ot-k{margin-bottom:0;text-align:center}
.pg-pop{animation:pg-pop .6s ease-out}
@keyframes pg-pop{40%{transform:scale(1.22)}}
@media (max-width:620px){
 .pg-ch-obj{grid-template-columns:repeat(2,minmax(0,1fr))}
 .pg-ch-3{grid-template-columns:minmax(0,1fr)}
 .pg-ch-mom{grid-template-columns:repeat(2,minmax(0,1fr))}
 .pg-c{gap:10px;padding:10px 11px;font-size:14.5px}
 .pg-c-i,.pg-c-i img{width:36px;height:36px}
 .pg-c-i img.pg-ri{width:32px;height:32px}
 .pg-seg .pg-ri{width:32px;height:32px}
 .pg-seg.pg-ic:not(.pg-seg-2){border-radius:30px}
 .pg-seg.pg-ic:not(.pg-seg-2) label{grid-auto-flow:row;gap:3px;min-height:66px;padding:6px 0;border-radius:24px}
 .pg-ch-2{grid-template-columns:minmax(0,1fr)}
 .pg-nav{margin-top:8px}
 .pg-seg label{font-size:13px}
 .pg-seg b{font-size:18px}
 .pg-go .ot-btn{width:100%}
 .pg-j{grid-template-columns:34px minmax(0,1fr);gap:10px}
 .pg-j-n{padding-top:14px}
 .pg-j-n::after{top:50px}
 .pg-j-n .pg-lune{width:30px}
 .pg-j-c{padding:12px 12px 14px;border-radius:18px}
 .pg-actions .ot-btn,.pg-actions .ot-btn2{width:100%}
}
@media (max-width:480px){.pg-qi{width:90px;height:90px}.pg-qi img{width:60px;height:60px}}
/* 12-12 : intentions en tuiles (icône au-dessus) sur les petits téléphones : « Concentrarme » tient entier dans sa carte */
@media (max-width:400px){.pg-ch-obj .pg-c{flex-direction:column;gap:6px;padding:12px 8px 11px;text-align:center}}
/* 12-12 : moments du jour et jour de début, texte toujours dans sa carte (« Al acostarme », « Aujourd’hui ») :
   deux colonnes jusqu'à 720 px, tuiles et pastilles resserrées sur les tout petits écrans */
@media (max-width:720px){.pg-ch-mom{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:360px){.pg-ch-mom .pg-c{flex-direction:column;gap:6px;padding:12px 8px 11px;text-align:center}
 .pg-seg.pg-seg-2.pg-ic label{gap:5px;padding:0 3px}}
@media(max-width:349px){.pg-med b{font-size:16px}.pg-med a{grid-template-columns:40px minmax(0,1fr);gap:8px}.pg-med img{width:40px;height:40px}}   /* 19-12 : titres longs (« Contemplative Prayer… ») */
@media (prefers-reduced-motion:reduce){.pg *{animation:none!important;transition:none!important}}
"""


def _css_phares():
    """Les sept lunes de l'accueil s'allument tour à tour, restent un moment pleines de lumière, puis s'éteignent ensemble.
    Cycle de 7 s (11 s avant le 11-12 : Edouard voulait « un peu plus rapidement mais pas trop »)."""
    out = ''
    for i in range(7):
        a = 6 + i * 9
        out += (f'@keyframes pg-p{i}{{0%,{a}%{{opacity:.3}}{a + 5}%,80%{{opacity:1}}90%,100%{{opacity:.3}}}}'
                f'.pg-ciel .pg-m{i + 1} .pg-l1{{animation:pg-p{i} 7s ease-in-out infinite}}\n')
    return out


CSS += _css_phares()


def _phase(f):
    return min(range(len(PHASES)), key=lambda i: abs(PHASES[i] - f)) + 1


def _img_lune(f, x, y, d):
    """Lune peinte (image de l'app) : face sombre à la lumière cendrée, puis la partie éclairée du jour (calque .pg-l1)."""
    return (f'<image class="pg-l0" href="{IMG}lune-sombre-112.webp" x="{x:g}" y="{y:g}" width="{d:g}" height="{d:g}"/>'
            f'<g class="pg-l1"><image href="{IMG}lune-phase-{_phase(f)}-112.webp" x="{x:g}" y="{y:g}" width="{d:g}" height="{d:g}"/></g>')


def lune(f, cls=''):
    return (f'<svg class="pg-lune{cls}" viewBox="0 0 24 24" aria-hidden="true"><circle class="pg-lr" cx="12" cy="12" r="11.4"/>'
            f'{_img_lune(f, 1.1, 1.1, 21.8)}</svg>')


def ciel():
    """Accueil : les sept lunes de la semaine sur un arc, sous quelques étoiles."""
    W, H, r = 340, 118, 15
    pts = [(28 + i * (W - 56) / 6, 84 - math.sin(math.pi * i / 6) * 40) for i in range(7)]
    arc = 'M' + ' '.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    st = ''.join(f'<circle class="pg-st" cx="{x}" cy="{y}" r="{rr}"/>' for x, y, rr in
                 [(64, 22, 1.1), (122, 8, .8), (214, 12, 1), (280, 26, .9), (318, 58, .7), (20, 52, .8), (170, 104, .7), (246, 98, .9)])
    ms = ''.join(f'<g class="pg-m pg-m{i + 1}">{_img_lune(PHASES[i], round(x - r * 1.04, 1), round(y - r * 1.04, 1), round(r * 2.08, 1))}</g>'
                 for i, (x, y) in enumerate(pts))
    et = ''.join(f'<image class="pg-st2" href="{IMG}etoile-de-cristal-32.webp" x="{x}" y="{y}" width="{d}" height="{d}"/>'
                 for x, y, d in [(118, 3, 9), (276, 20, 8), (14, 46, 7)])
    return (f'<div class="pg-ciel" aria-hidden="true"><svg viewBox="0 0 {W} {H}"><g>{st}{et}</g>'
            f'<path class="pg-arc" d="{arc}"/><g>{ms}</g></svg></div>')


def niveau(c, mid):
    for x in c.cat['categories'].values():
        for m in x['meds']:
            if m['id'] == mid: return NIV.get(m.get('level'), 1)
    return 1


def lien(c, k):
    if c.chemin(k): return c.chemin(k)
    s = PLAN.get(k)
    if k == 'respiration':
        return {'fr': '/fr/exercice-de-respiration-coherence-cardiaque.html', 'en': '/en/guided-breathing-exercises.html',
                'es': '/es/ejercicios-de-respiracion-guiados.html'}.get(c.lang)
    return f'/{c.lang}/{DOSSIER[c.lang]}/{s[("fr", "en", "es").index(c.lang)]}.html' if s and c.lang in DOSSIER else None


def ids():
    vus, out = set(), []
    for k in OBJECTIFS:
        for m in POOLS[k]:
            if m not in vus: vus.add(m); out.append(m)
    for m in SECOURS + DEBUT:
        if m not in vus: vus.add(m); out.append(m)
    return out


def li_seance(c, mid):
    """Une séance au format de c.seances, avec durée, niveau et moment conseillé pour le choix de programme.js."""
    x = c.seance(mid)
    if not x: return ''
    E = c.E
    d = c.ty(x['desc']) if x.get('desc') else ''
    g = ('n' if mid in NUIT else '') + ('e' if mid in EVEIL else '')
    return (f'<li data-id="{E(mid)}" data-min="{x["min"]}" data-niv="{niveau(c, mid)}" data-g="{g}"><a href="{x["h"]}">'
            f'{x["icone"] or "<span></span>"}<span><b>{E(x["titre"])}</b><em>{x["min"]} {E(c.cm["min"])} · {E(x["niveau"])} · {E(x["cat"])}</em>'
            + (f'<span>{E(d)}</span>' if d else '') + '</span></a></li>')


def _ic(c, k, titre):
    return peint(c, PEINT[k], 32, 64, 36, 36, titre)


# tour 3 (12-12) : « Et après le jour 7 ? » : le thème du défi voisin de chaque intention, et ses minutes (defi_min)
DEFI_TH = {'calme': 'calme', 'stress': 'calme', 'sommeil': 'sommeil', 'concentration': 'concentration', 'emotions': 'gratitude',
           'energie': 'energie', 'explorer': 'confiance'}


def defi_min(c):
    """Minutes du défi voisin, par intention : celles du programme, ou les plus longues que ce thème propose en dessous (18-12)."""
    import defis
    T = defis.minutes_theme(c)
    return {o: {str(m): max(x for x in T[th] if x <= m) for m in MINUTES} for o, th in DEFI_TH.items()}


LIEN_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true" focusable="false"><rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10.5 18.5h3"/>'
            '<path d="M2.5 9.5l2 2-2 2M21.5 9.5l-2 2 2 2"/></svg>')


def widget(c):
    o, E = c.o, c.E
    L = c.lang
    obj = ''.join(f'<label class="pg-c"><input type="radio" name="pg-o-{L}" value="{k}"><span class="pg-c-i">{_ic(c, k, o["objectifs"][k]["nom"])}</span>'
                  f'<span class="pg-c-t">{E(o["objectifs"][k]["nom"])}</span></label>' for k in OBJECTIFS)
    mins = ''.join(f'<label{" class=on" if m == 10 else ""}><input type="radio" name="pg-m-{L}" value="{m}"{" checked" if m == 10 else ""}>'
                   f'{r_img(c, ICONES_M[j], 36)}<span><b>{m}</b> {E(o["min"])}</span></label>' for j, m in enumerate(MINUTES))
    nivs = ''.join(f'<label class="pg-c{" on" if n == 0 else ""}"><input type="radio" name="pg-n-{L}" value="{n}"{" checked" if n == 0 else ""}>'
                   f'<span class="pg-c-i">{r_img(c, ICONES_N[n], 36)}</span><span class="pg-c-t">{E(t)}</span></label>'
                   for n, t in enumerate(o['niveaux']))
    moms = ''.join(f'<label class="pg-c{" on" if k == "soir" else ""}"><input type="radio" name="pg-mo-{L}" value="{k}"{" checked" if k == "soir" else ""}>'
                   f'<span class="pg-c-i">{_ic(c, k, o["moments"][k])}</span><span class="pg-c-t">{E(o["moments"][k])}</span></label>' for k in MOMENTS)
    debs = ''.join(f'<label{" class=on" if n == 0 else ""}><input type="radio" name="pg-d-{L}" value="{n}"{" checked" if n == 0 else ""}>'
                   f'{r_img(c, ICONES_D[n], 36)}<span>{E(t)}</span></label>' for n, t in enumerate(o['debuts']))
    def ecran(cle, corps, aide=None):
        """Un écran du formulaire : icône de la question sur son halo, titre, ligne d'aide (ce que la réponse change), choix."""
        q = o['q'][cle]
        ico = Q_ICONE.get(cle) or next(x[1] for x in QUESTIONS if x[0] == cle)
        return (f'<fieldset class="pg-f" data-pg-q="{cle}"{" data-pg-obj" if cle == "o" else ""} hidden>'
                f'<legend tabindex="-1"><span class="pg-qi">{q_img(c, ico, 72)}</span>'
                f'{E(q["q"])}</legend><p class="pg-aide">{E(q["aide"])}</p>{corps}</fieldset>')

    def choix(cle, opts):
        """Options d'une nouvelle question : cartes avec l'icône peinte de chaque réponse (une colonne pour une échelle)."""
        q = o['q'][cle]
        out = ''
        for n, (val, ico) in enumerate(opts):
            t = q['o'][val]
            t = t if isinstance(t, list) else [t]
            im = f'<span class="pg-c-i">{r_img(c, ico, 36)}</span>'
            out += (f'<label class="pg-c"><input type="radio" name="pg-{cle}-{L}" value="{n}">{im}<span class="pg-c-t">{E(t[0])}'
                    + (f'<small>{E(t[1])}</small>' if len(t) > 1 and t[1] else '') + '</span></label>')
        return f'<div class="pg-ch {"pg-ch-1" if cle in ECHELLES else "pg-ch-2"}">{out}</div>'

    corps = {
        'o': f'<div class="pg-ch pg-ch-obj">{obj}</div>',
        'm': f'<div class="pg-seg pg-ic">{mins}</div>',
        'n': f'<div class="pg-ch pg-ch-1">{nivs}</div>',
        'mo': (f'<div class="pg-ch pg-ch-mom">{moms}</div><p class="pg-heure"><label for="pg-h-{L}">{E(o["f_heure"])}</label>'
               f'<input type="time" id="pg-h-{L}" value="19:00" step="300" required></p>'),
        'd': f'<div class="pg-seg pg-seg-2 pg-ic">{debs}</div>',
    }
    for cle, _, opts in QUESTIONS: corps[cle] = choix(cle, opts)
    nq = len(ORDRE)
    form = (f'<form class="pg-form" data-pg-form novalidate>'
            f'<div class="pg-intro" data-pg-intro>{ciel()}<p class="ot-k">{E(o["intro_k"])}</p><h3 class="pg-h">{E(o["intro_t"])}</h3>'
            f'<p class="pg-p">{E(o["intro_p"])}</p><p class="pg-dern" data-pg-dern hidden></p></div>'
            f'<div class="pg-nav"><button type="button" class="pg-ret" data-pg-ret aria-label="{E(o["retour"])}" hidden>←</button>'
            f'<ol class="pg-pas" aria-hidden="true">{"<li></li>" * nq}</ol><span class="pg-n" data-pg-n aria-live="polite"></span></div>'
            + ''.join(ecran(k, corps[k]) for k in ORDRE) +
            f'<div class="pg-go"><button type="button" class="ot-btn" data-pg-suiv>{E(o["continuer"])}</button>'
            f'<button type="submit" class="ot-btn" data-pg-creer hidden><span aria-hidden="true">✦</span>{E(o["creer"])}</button>'
            f'<p class="pg-msg" data-pg-msg role="alert" hidden>{E(o["choisis"])}</p></div></form>')
    lns = ''.join(f'<span class="pg-ln">{lune(f)}<i>{n + 1}</i></span>' for n, f in enumerate(PHASES))
    cal = peint(c, 'cloche-de-rappel', 24, 48, 24, 24, o['ics'])
    par = peint(c, 'theiere-de-partage', 24, 48, 24, 24, o['partager'])
    plan = (f'<div class="pg-plan" data-pg-plan tabindex="-1" hidden>'
            f'<div class="pg-tete"><p class="ot-k">{E(o["plan_k"])}</p><h3 class="pg-titre" data-pg-titre></h3><p class="pg-sous" data-pg-sous></p><ul class="pg-pq" data-pg-pq hidden></ul>'
            f'<div class="pg-lunes" data-pg-lunes>{lns}</div><p class="pg-prog" data-pg-prog aria-live="polite"></p></div>'
            f'<ol class="pg-jours" data-pg-jours></ol>'
            f'<div class="pg-fini" data-pg-fini hidden>{lune(1.0)}<b>{E(o["fini_t"])}</b><p>{E(o["fini_p"])} '
            f'<a href="{E(lien(c, "defis") or "")}">{E(o["fini_a"])}</a></p></div>'
            f'<section class="pg-apres" data-pg-apres aria-labelledby="pg-apres-t"><p class="ot-k" id="pg-apres-t">{E(o["apres_t"])}</p>'
            f'<ul class="pg-apres-l"><li data-pg-suite><a href="#"><span class="pg-ai">{lune(0.42)}</span><span><b>{E(o["suite_t"])}</b><em></em></span></a></li>'
            f'<li data-pg-defi><a href="{E(lien(c, "defi21") or "")}"><span class="pg-ai">{c.icone("defi21", "", 38, c.lang)}</span><span><b></b><em></em></span></a></li>'
            f'</ul></section>'
            f'<div class="pg-actions"><button type="button" class="ot-btn" data-pg-ics>{cal}{E(o["ics"])}</button>'
            f'<button type="button" class="ot-btn2" data-pg-partage>{par}{E(o["partager"])}</button>'
            f'<button type="button" class="ot-btn2" data-pg-modifier>{E(o["modifier"])}</button></div>'
            f'<p class="pg-note">{E(o["ics_note"])}</p>'
            f'<p class="pg-ail"><button type="button" class="pg-ail-b" data-pg-ailleurs>{LIEN_SVG}{E(o["ail_b"])}</button><span>{E(o["ail_p"])}</span></p>'
            f'<div class="pg-app"><p class="ot-k">{E(o["app_t"])}</p>{c.bloc_app(o["app"], "plan")}</div></div>')
    tpl = '<template data-pg-t><ul>' + ''.join(li_seance(c, m) for m in ids()) + '</ul></template>'
    return f'<div class="pg" aria-label="{E(o["aria"])}">{form}{plan}{tpl}</div>'


def donnees(c):
    o = c.o
    ks = sorted(set(ARC) | {k for v in OVR.values() for k in v.values()} | {'respiration', 'chrono', 'jacobson', 'calcsommeil'})
    return {'pg': {'objectifs': OBJECTIFS, 'pools': POOLS, 'secours': SECOURS, 'debut': DEBUT, 'arc': ARC,
                   'ovr': {k: {str(d): v for d, v in x.items()} for k, x in OVR.items()}, 'minutes': MINUTES, 'heures': MOMENTS,
                   'noms': {k: o['objectifs'][k]['nom'] for k in OBJECTIFS}, 'moments': o['moments'], 'etapes': o['etapes'],
                   'micro': {k: {'t': o['micro'][k], 'h': lien(c, k)} for k in ks},
                   'ordre': ORDRE, 'q': {k: [v for v, _ in opts] for k, _, opts in QUESTIONS},
                   'bonus': BONUS, 'malus': MALUS, 'fin': FIN_IDS,
                   'tips': o['tips'], 'pq': o['pq'], 'micro_sons': o['micro_sons'], 'plus_sons': o['plus_sons'],
                   # tour 3 : « Et après le jour 7 ? »
                   'defi_th': DEFI_TH, 'defi_min': defi_min(c), 'defi_noms': o['defi_th']},
            't': {'pg_plan_t': o['plan_t'], 'pg_plan_s': o['plan_s'], 'pg_jour': o['jour'], 'pg_auj': o['auj'], 'pg_fait': o['fait'],
                  'pg_fait_ok': o['fait_ok'], 'pg_prog0': o['prog0'], 'pg_prog1': o['prog1'], 'pg_progN': o['progN'],
                  'pg_micro_k': o['micro_k'], 'pg_plus': o['plus'], 'pg_plus_nuit': o['plus_nuit'], 'pg_ics_fichier': o['ics_fichier'],
                  'pg_ics_titre': o['ics_titre'], 'pg_ics_micro': o['ics_micro'], 'pg_ics_plan': o['ics_plan'], 'pg_partage': o['partage'],
                  'pg_dern': o['dern'], 'pg_reprendre': o['reprendre'], 'pg_etape': o['etape'], 'pg_tip_k': o['tip_k'], 'pg_pq_k': o['pq_k'], 'pg_ics_tip': o['ics_tip'],
                  **{'pg_' + k: o[k] for k in ('suite_p', 'suite_pn', 'defi_t', 'defi_p', 'ail_texte', 'ail_ok', 'repris')}}}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
