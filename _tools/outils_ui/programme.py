# -*- coding: utf-8 -*-
"""Programme de méditation sur 7 jours (11-12-2026). Cinq choix (intention, temps par jour, expérience, moment et heure,
jour de départ) donnent un plan jour par jour. Chaque jour : une séance de l'app ouverte dès le départ (jamais deux fois la
même, de plus en plus longue jusqu'au temps choisi ; jour 1 d'apprentissage pour qui débute), une mini-pratique avec un
outil du site, et « fait », qui remplit une lune : la semaine va du premier croissant à la pleine lune. Le plan se refait à
l'identique depuis son adresse (#pg=…), se partage, et s'ajoute à l'agenda (fichier .ics construit dans le navigateur :
sept rendez-vous, un rappel doux à l'heure choisie). Choix des séances et dessin : assets/outils/programme.js. Textes :
_tools/outils/programme_<langue>.json (clé « outil »). Rien n'est envoyé ailleurs : le plan et les jours cochés restent
dans le navigateur (MDO.garde)."""
import importlib.util, math, os, sys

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
        'humeur': ('meteo-des-emotions', 'mood-check-in', 'como-me-siento-hoy'),
        'jacobson': ('relaxation-musculaire-progressive', 'progressive-muscle-relaxation', 'relajacion-muscular-progresiva'),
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
/* formulaire : cinq étapes numérotées */
.pg-form{counter-reset:pgf}
.pg-f{border:0;margin:26px 0 0;padding:0;min-width:0}
.pg-f legend{display:flex;align-items:center;gap:10px;padding:0;margin:0 0 12px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;
 letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.pg-f legend::before{counter-increment:pgf;content:counter(pgf);display:inline-grid;place-items:center;width:24px;height:24px;flex:none;border-radius:50%;
 background:radial-gradient(circle at 36% 30%,#fff3d0,#e2bd78 48%,#9a6c30 100%);box-shadow:0 0 0 1px rgba(255,232,190,.35),0 2px 6px rgba(0,0,0,.55),0 0 12px -3px rgba(243,210,140,.7);
 font:700 12px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:0;color:#2a1c0c}
.pg-ch{display:grid;gap:10px}
.pg-ch-obj{grid-template-columns:repeat(auto-fill,minmax(176px,1fr))}
.pg-ch-3{grid-template-columns:repeat(3,minmax(0,1fr))}
.pg-ch-mom{grid-template-columns:repeat(4,minmax(0,1fr))}
.pg-c{position:relative;display:flex;align-items:center;gap:12px;min-height:56px;padding:10px 14px;box-sizing:border-box;border:1px solid rgba(255,255,255,.14);
 border-radius:16px;background:rgba(255,255,255,.03);color:var(--ink);font-size:15px;line-height:1.3;cursor:pointer;hyphens:none;
 transition:border-color .15s,background .15s,box-shadow .2s;-webkit-tap-highlight-color:transparent}
.pg-c:hover{border-color:rgba(212,175,106,.5)}
.pg-c input,.pg-seg input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.pg-c-i{flex:none;display:grid;place-items:center;width:36px;height:36px;border-radius:50%;
 background:radial-gradient(circle at 50% 42%,rgba(255,232,185,.18),rgba(var(--acc-rgb),.1) 55%,rgba(10,20,24,.35) 74%);box-shadow:0 0 0 1px rgba(var(--acc-rgb),.22);
 transition:box-shadow .3s,background .3s}
.pg-c-i img{width:36px;height:36px;object-fit:contain;filter:drop-shadow(0 2px 4px rgba(0,0,0,.55));transition:transform .3s}
.pg-c:hover .pg-c-i img,.pg-c.on .pg-c-i img{transform:scale(1.1)}
.pg-c.on{border-color:rgba(212,175,106,.85);background:linear-gradient(135deg,rgba(212,175,106,.15),rgba(var(--acc-rgb),.07));
 box-shadow:0 0 0 1px rgba(212,175,106,.3) inset,0 12px 28px -18px rgba(212,175,106,.9)}
.pg-c.on .pg-c-i{background:radial-gradient(circle at 50% 45%,rgba(255,226,170,.42),rgba(212,175,106,.18) 58%,rgba(10,20,24,.2) 74%);
 box-shadow:0 0 0 1px rgba(226,194,133,.85),0 0 16px -2px rgba(255,210,140,.75)}
.pg-c:has(input:focus-visible),.pg-seg label:has(input:focus-visible){outline:2px solid var(--gold);outline-offset:2px}
.pg-seg{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;padding:4px;border-radius:99px;border:1px solid rgba(255,255,255,.14);background:rgba(0,0,0,.2)}
.pg-seg-2{grid-template-columns:repeat(2,minmax(0,1fr));max-width:380px}
.pg-seg label{position:relative;display:grid;place-items:center;min-height:44px;border-radius:99px;cursor:pointer;color:var(--ink);
 font:500 14.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:background .2s,color .2s,box-shadow .2s;-webkit-tap-highlight-color:transparent}
.pg-seg label span{white-space:nowrap}
.pg-seg b{font:600 20px/1 'Cormorant Garamond',Georgia,serif}
.pg-seg label.on{background:linear-gradient(135deg,#E2C285,#b8934f);color:#161122;box-shadow:0 8px 20px -10px rgba(212,175,106,.95)}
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
.pg-app{margin:26px 0 0}
.pg-app .ot-k{margin-bottom:0;text-align:center}
.pg-pop{animation:pg-pop .6s ease-out}
@keyframes pg-pop{40%{transform:scale(1.22)}}
@media (max-width:620px){
 .pg-ch-obj{grid-template-columns:repeat(2,minmax(0,1fr))}
 .pg-ch-3{grid-template-columns:minmax(0,1fr)}
 .pg-ch-mom{grid-template-columns:repeat(2,minmax(0,1fr))}
 .pg-c{gap:10px;padding:10px 11px;font-size:14.5px}
 .pg-c-i,.pg-c-i img{width:32px;height:32px}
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
@media (prefers-reduced-motion:reduce){.pg *{animation:none!important;transition:none!important}}
"""


def _css_phares():
    """Les sept lunes de l'accueil s'allument tour à tour, restent un moment pleines de lumière, puis s'éteignent ensemble."""
    out = ''
    for i in range(7):
        a = 6 + i * 9
        out += (f'@keyframes pg-p{i}{{0%,{a}%{{opacity:.3}}{a + 5}%,80%{{opacity:1}}90%,100%{{opacity:.3}}}}'
                f'.pg-ciel .pg-m{i + 1} .pg-l1{{animation:pg-p{i} 11s ease-in-out infinite}}\n')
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


def widget(c):
    o, E = c.o, c.E
    L = c.lang
    obj = ''.join(f'<label class="pg-c"><input type="radio" name="pg-o-{L}" value="{k}"><span class="pg-c-i">{_ic(c, k, o["objectifs"][k]["nom"])}</span>'
                  f'<span class="pg-c-t">{E(o["objectifs"][k]["nom"])}</span></label>' for k in OBJECTIFS)
    mins = ''.join(f'<label{" class=on" if m == 10 else ""}><input type="radio" name="pg-m-{L}" value="{m}"{" checked" if m == 10 else ""}>'
                   f'<span><b>{m}</b> {E(o["min"])}</span></label>' for m in MINUTES)
    nivs = ''.join(f'<label class="pg-c{" on" if n == 0 else ""}"><input type="radio" name="pg-n-{L}" value="{n}"{" checked" if n == 0 else ""}>'
                   f'<span class="pg-c-t">{E(t)}</span></label>' for n, t in enumerate(o['niveaux']))
    moms = ''.join(f'<label class="pg-c{" on" if k == "soir" else ""}"><input type="radio" name="pg-mo-{L}" value="{k}"{" checked" if k == "soir" else ""}>'
                   f'<span class="pg-c-i">{_ic(c, k, o["moments"][k])}</span><span class="pg-c-t">{E(o["moments"][k])}</span></label>' for k in MOMENTS)
    debs = ''.join(f'<label{" class=on" if n == 0 else ""}><input type="radio" name="pg-d-{L}" value="{n}"{" checked" if n == 0 else ""}>'
                   f'<span>{E(t)}</span></label>' for n, t in enumerate(o['debuts']))
    form = (f'<form class="pg-form" data-pg-form novalidate>'
            f'<div class="pg-intro">{ciel()}<p class="ot-k">{E(o["intro_k"])}</p><h3 class="pg-h">{E(o["intro_t"])}</h3>'
            f'<p class="pg-p">{E(o["intro_p"])}</p><p class="pg-dern" data-pg-dern hidden></p></div>'
            f'<fieldset class="pg-f" data-pg-obj><legend>{E(o["f_obj"])}</legend><div class="pg-ch pg-ch-obj">{obj}</div></fieldset>'
            f'<fieldset class="pg-f"><legend>{E(o["f_min"])}</legend><div class="pg-seg">{mins}</div></fieldset>'
            f'<fieldset class="pg-f"><legend>{E(o["f_niv"])}</legend><div class="pg-ch pg-ch-3">{nivs}</div></fieldset>'
            f'<fieldset class="pg-f"><legend>{E(o["f_mom"])}</legend><div class="pg-ch pg-ch-mom">{moms}</div>'
            f'<p class="pg-heure"><label for="pg-h-{L}">{E(o["f_heure"])}</label><input type="time" id="pg-h-{L}" value="19:00" step="300" required></p></fieldset>'
            f'<fieldset class="pg-f"><legend>{E(o["f_debut"])}</legend><div class="pg-seg pg-seg-2">{debs}</div></fieldset>'
            f'<div class="pg-go"><button type="submit" class="ot-btn"><span aria-hidden="true">✦</span>{E(o["creer"])}</button>'
            f'<p class="pg-msg" data-pg-msg role="alert" hidden>{E(o["choisis"])}</p></div></form>')
    lns = ''.join(f'<span class="pg-ln">{lune(f)}<i>{n + 1}</i></span>' for n, f in enumerate(PHASES))
    cal = peint(c, 'cloche-de-rappel', 24, 48, 24, 24, o['ics'])
    par = peint(c, 'theiere-de-partage', 24, 48, 24, 24, o['partager'])
    plan = (f'<div class="pg-plan" data-pg-plan tabindex="-1" hidden>'
            f'<div class="pg-tete"><p class="ot-k">{E(o["plan_k"])}</p><h3 class="pg-titre" data-pg-titre></h3><p class="pg-sous" data-pg-sous></p>'
            f'<div class="pg-lunes" data-pg-lunes>{lns}</div><p class="pg-prog" data-pg-prog aria-live="polite"></p></div>'
            f'<ol class="pg-jours" data-pg-jours></ol>'
            f'<div class="pg-fini" data-pg-fini hidden>{lune(1.0)}<b>{E(o["fini_t"])}</b><p>{E(o["fini_p"])} '
            f'<a href="{E(lien(c, "defis") or "")}">{E(o["fini_a"])}</a></p></div>'
            f'<div class="pg-actions"><button type="button" class="ot-btn" data-pg-ics>{cal}{E(o["ics"])}</button>'
            f'<button type="button" class="ot-btn2" data-pg-partage>{par}{E(o["partager"])}</button>'
            f'<button type="button" class="ot-btn2" data-pg-modifier>{E(o["modifier"])}</button></div>'
            f'<p class="pg-note">{E(o["ics_note"])}</p>'
            f'<div class="pg-app"><p class="ot-k">{E(o["app_t"])}</p>{c.bloc_app(o["app"], "plan")}</div></div>')
    tpl = '<template data-pg-t><ul>' + ''.join(li_seance(c, m) for m in ids()) + '</ul></template>'
    return f'<div class="pg" aria-label="{E(o["aria"])}">{form}{plan}{tpl}</div>'


def donnees(c):
    o = c.o
    ks = sorted(set(ARC) | {k for v in OVR.values() for k in v.values()})
    return {'pg': {'objectifs': OBJECTIFS, 'pools': POOLS, 'secours': SECOURS, 'debut': DEBUT, 'arc': ARC,
                   'ovr': {k: {str(d): v for d, v in x.items()} for k, x in OVR.items()}, 'minutes': MINUTES, 'heures': MOMENTS,
                   'noms': {k: o['objectifs'][k]['nom'] for k in OBJECTIFS}, 'moments': o['moments'], 'etapes': o['etapes'],
                   'micro': {k: {'t': o['micro'][k], 'h': lien(c, k)} for k in ks}},
            't': {'pg_plan_t': o['plan_t'], 'pg_plan_s': o['plan_s'], 'pg_jour': o['jour'], 'pg_auj': o['auj'], 'pg_fait': o['fait'],
                  'pg_fait_ok': o['fait_ok'], 'pg_prog0': o['prog0'], 'pg_prog1': o['prog1'], 'pg_progN': o['progN'],
                  'pg_micro_k': o['micro_k'], 'pg_plus': o['plus'], 'pg_plus_nuit': o['plus_nuit'], 'pg_ics_fichier': o['ics_fichier'],
                  'pg_ics_titre': o['ics_titre'], 'pg_ics_micro': o['ics_micro'], 'pg_ics_plan': o['ics_plan'], 'pg_partage': o['partage'],
                  'pg_dern': o['dern'], 'pg_reprendre': o['reprendre']}}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
