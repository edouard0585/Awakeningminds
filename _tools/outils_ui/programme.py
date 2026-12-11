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

JS = ['commun', 'programme']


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

ICONES = {
    'calme': '<path d="M6.2 12.2a5.8 5.8 0 0 1 11.6 0"/><path d="M3 15.6c1.6-1.3 3.1-1.3 4.6 0s3.1 1.3 4.6 0 3.1-1.3 4.6 0 2.7 1.1 3.8.4"/><path d="M5 19.2c1.4-.9 2.7-.9 4 0s2.7.9 4 0 2.7-.9 4 0"/>',
    'stress': '<path d="M3 8.6h10.2a2.7 2.7 0 1 0-2.7-2.7M3 12.4h15.2a2.7 2.7 0 1 1-2.7 2.7M3 16.2h7"/>',
    'sommeil': '<path d="M19.6 14.8A8.2 8.2 0 0 1 9.2 4.4a8.2 8.2 0 1 0 10.4 10.4z"/><path d="M16.8 3.6v3M15.3 5.1h3"/>',
    'concentration': '<circle cx="12" cy="12" r="8.2"/><circle cx="12" cy="12" r="4.4"/><circle cx="12" cy="12" r=".9"/>',
    'emotions': '<path d="M12 19.6s-7.2-4.4-7.2-9.8A4 4 0 0 1 12 7.6a4 4 0 0 1 7.2 2.2c0 5.4-7.2 9.8-7.2 9.8z"/>',
    'energie': '<circle cx="12" cy="12" r="3.8"/><path d="M12 3v2.3M12 18.7V21M3 12h2.3M18.7 12H21M5.6 5.6l1.6 1.6M16.8 16.8l1.6 1.6M5.6 18.4l1.6-1.6M16.8 7.2l1.6-1.6"/>',
    'explorer': '<path d="M12 3.4l1.9 6.7 6.7 1.9-6.7 1.9-1.9 6.7-1.9-6.7L3.4 12l6.7-1.9z"/>',
    'matin': '<path d="M3.5 17.5h17M7.4 17.5a4.6 4.6 0 0 1 9.2 0M12 7.2v2.4M5.9 10.3l1.6 1.6M18.1 10.3l-1.6 1.6"/>',
    'midi': '<circle cx="12" cy="12" r="3.8"/><path d="M12 3v2.3M12 18.7V21M3 12h2.3M18.7 12H21M5.6 5.6l1.6 1.6M16.8 16.8l1.6 1.6M5.6 18.4l1.6-1.6M16.8 7.2l1.6-1.6"/>',
    'soir': '<path d="M3.5 14.6h17M7 14.6a5 5 0 0 1 10 0M6 18.4h12M12 5.4v2.2"/>',
    'coucher': '<path d="M19.6 14.8A8.2 8.2 0 0 1 9.2 4.4a8.2 8.2 0 1 0 10.4 10.4z"/>',
}
COCHE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.6l4.4 4.4L19 7.4"/></svg>'
ETINCELLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.2 7.3 7.3 2.2-7.3 2.2-2.2 7.3-2.2-7.3L2.5 12l7.3-2.2z"/></svg>'

CSS = """
.pg{position:relative}
.ot-card .pg [hidden]{display:none!important}
.pg svg{overflow:visible}
/* accueil : sept lunes en arc, du croissant à la pleine lune, qui s'allument tour à tour */
.pg-intro{text-align:center;max-width:620px;margin:0 auto}
.pg-ciel{position:relative;width:min(360px,94%);margin:-4px auto 6px}
.pg-ciel::before{content:"";position:absolute;inset:14% 6% -6%;z-index:-1;border-radius:50%;
 background:radial-gradient(50% 55% at 50% 62%,rgba(var(--acc-rgb),.2),rgba(var(--acc-rgb),0) 72%);filter:blur(6px)}
.pg-ciel svg{display:block;width:100%;height:auto}
.pg-arc{fill:none;stroke:rgba(212,175,106,.32);stroke-width:1;stroke-dasharray:1.5 6;stroke-linecap:round}
.pg-st{fill:#fff7e8;opacity:.35;animation:pg-sc 5s ease-in-out infinite}
.pg-st:nth-child(2n){animation-delay:-2.2s}.pg-st:nth-child(3n){animation-delay:-3.6s}
@keyframes pg-sc{50%{opacity:.9}}
.pg-l0{fill:#16132a;stroke:rgba(212,175,106,.5);stroke-width:1}
.pg-l1{fill:rgba(243,220,166,.4);transition:fill .5s,filter .5s}
.pg-ciel .pg-l1{fill:#f3dca6;opacity:.3}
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
 border:1px solid rgba(212,175,106,.55);background:rgba(212,175,106,.1);font:600 12px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:0;color:#fff7e8}
.pg-ch{display:grid;gap:10px}
.pg-ch-obj{grid-template-columns:repeat(auto-fill,minmax(176px,1fr))}
.pg-ch-3{grid-template-columns:repeat(3,minmax(0,1fr))}
.pg-ch-mom{grid-template-columns:repeat(4,minmax(0,1fr))}
.pg-c{position:relative;display:flex;align-items:center;gap:12px;min-height:56px;padding:10px 14px;box-sizing:border-box;border:1px solid rgba(255,255,255,.14);
 border-radius:16px;background:rgba(255,255,255,.03);color:var(--ink);font-size:15px;line-height:1.3;cursor:pointer;hyphens:none;
 transition:border-color .15s,background .15s,box-shadow .2s;-webkit-tap-highlight-color:transparent}
.pg-c:hover{border-color:rgba(212,175,106,.5)}
.pg-c input,.pg-seg input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.pg-c-i{flex:none;display:grid;place-items:center;width:34px;height:34px;border-radius:50%;background:rgba(var(--acc-rgb),.12);color:rgb(var(--acc-rgb));
 transition:background .2s,color .2s}
.pg-c-i svg,.pg-fait svg{width:19px;height:19px;fill:none;stroke:currentColor;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.pg-c.on{border-color:rgba(212,175,106,.85);background:linear-gradient(135deg,rgba(212,175,106,.15),rgba(var(--acc-rgb),.07));
 box-shadow:0 0 0 1px rgba(212,175,106,.3) inset,0 12px 28px -18px rgba(212,175,106,.9)}
.pg-c.on .pg-c-i{background:linear-gradient(135deg,#E2C285,#b8934f);color:#161122}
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
.pg-lune.on .pg-l1{fill:#f3dca6;filter:drop-shadow(0 0 6px rgba(243,220,166,.8))}
.pg-ln.auj i{color:#fff7e8}.pg-ln.auj .pg-l0{stroke:#fff7e8;stroke-width:1.6}
.pg-ln i{font-style:normal}
.pg-prog{margin:4px 0 0;font-size:15px;color:var(--ink)}
.pg-jours{list-style:none;margin:28px 0 0;padding:0;display:grid;gap:12px}
.pg-j{display:grid;grid-template-columns:52px minmax(0,1fr);gap:14px}
.pg-j-n{position:relative;display:grid;justify-items:center;align-content:start;padding-top:12px}
.pg-j-n::after{content:"";position:absolute;top:58px;bottom:-24px;left:50%;width:1px;background:linear-gradient(rgba(212,175,106,.45),rgba(212,175,106,.06))}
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
.pg-med a>span:first-child:empty{width:50px;height:50px;border-radius:14px;border:1px solid rgba(var(--acc-rgb),.3);
 background:radial-gradient(circle at 50% 38%,rgba(var(--acc-rgb),.38),rgba(var(--acc-rgb),.05) 72%)}
.pg-fait{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 16px;border-radius:99px;border:1px solid rgba(var(--acc-rgb),.6);
 background:rgba(var(--acc-rgb),.05);color:var(--ink);font:500 14.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer;
 transition:background .25s,color .25s,border-color .25s,transform .15s;-webkit-tap-highlight-color:transparent}
.pg-fait svg{width:16px;height:16px;stroke-width:2.4;opacity:.4}
.pg-fait:hover{border-color:rgb(var(--acc-rgb))}
.pg-fait:active{transform:scale(.97)}
.pg-fait[aria-pressed=true]{background:rgb(var(--acc-rgb));border-color:transparent;color:#0f1a17}
.pg-fait[aria-pressed=true] svg{opacity:1}
.pg-fait:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.pg-plus{margin:10px 0 0;font-size:14px;color:var(--muted)}
.pg-plus::before{content:"+";margin-right:6px;color:var(--gold);font-weight:700}
.pg-micro{display:flex;flex-wrap:wrap;align-items:center;gap:0 10px;margin:12px 0 0;padding-top:8px;border-top:1px dashed rgba(255,255,255,.12);font-size:14.5px}
.pg-micro-k{display:inline-flex;align-items:center;gap:6px;font:600 10.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.pg-micro-k svg{width:12px;height:12px;fill:currentColor}
.pg-micro a{display:inline-flex;align-items:center;min-height:40px;color:var(--ink);text-decoration:underline;text-decoration-color:rgba(212,175,106,.5);text-underline-offset:3px}
.pg-micro a:hover{color:#fff7e8;text-decoration-color:var(--gold)}
.pg-fini{margin:22px 0 0;padding:20px 18px;border-radius:22px;text-align:center;border:1px solid rgba(212,175,106,.55);
 background:radial-gradient(60% 90% at 50% 0%,rgba(243,220,166,.18),rgba(243,220,166,0) 70%),rgba(212,175,106,.05)}
.pg-fini .pg-lune{width:54px;height:auto;margin:0 auto 6px;display:block}
.pg-fini .pg-l1{fill:#f3dca6;filter:drop-shadow(0 0 10px rgba(243,220,166,.9))}
.pg-fini b{display:block;font:600 26px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.pg-fini p{margin:6px 0 0}
.pg-actions{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:26px 0 0}
.pg-actions svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}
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
 .pg-c-i{width:30px;height:30px}
 .pg-c-i svg{width:17px;height:17px}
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


def _lit(f, cx, cy, r):
    """Partie éclairée d'une lune croissante (côté droit) à la fraction f, en chemin SVG."""
    if f >= .999: return f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}"/>'
    rx = abs(1 - 2 * f) * r
    s = 0 if f < .5 else 1
    return f'<path d="M{cx:g} {cy - r:g}A{r:g} {r:g} 0 0 1 {cx:g} {cy + r:g}A{rx:.2f} {r:g} 0 0 {s} {cx:g} {cy - r:g}z"/>'


def lune(f, cls=''):
    return (f'<svg class="pg-lune{cls}" viewBox="0 0 24 24" aria-hidden="true"><circle class="pg-l0" cx="12" cy="12" r="10.5"/>'
            f'<g class="pg-l1">{_lit(f, 12, 12, 10.5)}</g></svg>')


def ciel():
    """Accueil : les sept lunes de la semaine sur un arc, sous quelques étoiles."""
    W, H, r = 340, 118, 15
    pts = [(28 + i * (W - 56) / 6, 84 - math.sin(math.pi * i / 6) * 40) for i in range(7)]
    arc = 'M' + ' '.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    st = ''.join(f'<circle class="pg-st" cx="{x}" cy="{y}" r="{rr}"/>' for x, y, rr in
                 [(64, 22, 1.1), (122, 8, .8), (214, 12, 1), (280, 26, .9), (318, 58, .7), (20, 52, .8), (170, 104, .7), (246, 98, .9)])
    ms = ''.join(f'<g class="pg-m pg-m{i + 1}"><circle class="pg-l0" cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>'
                 f'<g class="pg-l1">{_lit(PHASES[i], round(x, 1), round(y, 1), r)}</g></g>' for i, (x, y) in enumerate(pts))
    return (f'<div class="pg-ciel" aria-hidden="true"><svg viewBox="0 0 {W} {H}"><g>{st}</g>'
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


def _ic(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONES[k]}</svg>'


def widget(c):
    o, E = c.o, c.E
    L = c.lang
    obj = ''.join(f'<label class="pg-c"><input type="radio" name="pg-o-{L}" value="{k}"><span class="pg-c-i">{_ic(k)}</span>'
                  f'<span class="pg-c-t">{E(o["objectifs"][k]["nom"])}</span></label>' for k in OBJECTIFS)
    mins = ''.join(f'<label{" class=on" if m == 10 else ""}><input type="radio" name="pg-m-{L}" value="{m}"{" checked" if m == 10 else ""}>'
                   f'<span><b>{m}</b> {E(o["min"])}</span></label>' for m in MINUTES)
    nivs = ''.join(f'<label class="pg-c{" on" if n == 0 else ""}"><input type="radio" name="pg-n-{L}" value="{n}"{" checked" if n == 0 else ""}>'
                   f'<span class="pg-c-t">{E(t)}</span></label>' for n, t in enumerate(o['niveaux']))
    moms = ''.join(f'<label class="pg-c{" on" if k == "soir" else ""}"><input type="radio" name="pg-mo-{L}" value="{k}"{" checked" if k == "soir" else ""}>'
                   f'<span class="pg-c-i">{_ic(k)}</span><span class="pg-c-t">{E(o["moments"][k])}</span></label>' for k in MOMENTS)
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
    cal = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4M12 13v4.6M9.7 15.3h4.6"/></svg>'
    par = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3.8M7.6 8.2L12 3.8l4.4 4.4M5 12.5v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>'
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
