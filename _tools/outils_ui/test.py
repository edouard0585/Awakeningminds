# -*- coding: utf-8 -*-
"""Test méditation (« Quelle méditation choisir ? », 11-12-2026) : sept questions courtes et une boussole dont l'aiguille
s'oriente à chaque réponse vers six familles de séances, tirées du catalogue de l'app. Résultat : la famille qui te
ressemble et le classement des trois premières, pourquoi en deux phrases, cinq séances de l'app choisies selon ton temps
et ton expérience (comme le premier lancement de l'app : séances ouvertes dès le départ, pas de séance avancée pour qui
débute), un conseil pour ce soir, trois outils du site, les magasins et le partage.
Moteur : assets/outils/parcours.js (mode « profil », pourcent « accord ») ; boussole, première phrase du pourquoi et choix
des séances : assets/outils/test.js (window.MDO_PC). Textes : _tools/outils/test_<langue>.json (clé « outil »).
Ce module installe aussi le contournement du nom « types » (voir _charge_types)."""
import os, sys, math, random, importlib.util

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
QUESTIONS = [
    ('but', [{'souffle': 3, 'corps': 1}, {'corps': 3, 'souffle': 1, 'images': 1}, {'attention': 3, 'souffle': 1},
             {'coeur': 3, 'attention': 1}, {'images': 3, 'voyage': 1}, {'voyage': 3, 'images': 1}]),
    ('temps', [{'souffle': 1}, {'attention': 1, 'coeur': 1}, {'corps': 1, 'images': 1}, {'voyage': 1, 'images': 1}]),
    ('niveau', [{'attention': 1, 'souffle': 1}, {'souffle': 1, 'corps': 1}, {'attention': 1, 'coeur': 1}, {'voyage': 1, 'images': 1}]),
    ('aide', [{'images': 2, 'coeur': 1, 'corps': 1}, {'attention': 3}, {'souffle': 3}, {'corps': 3}, {'images': 3, 'voyage': 1}, {'coeur': 3}]),
    ('moment', [{'attention': 2, 'souffle': 1}, {'souffle': 2, 'images': 1}, {'coeur': 1, 'corps': 1, 'images': 1}, {'corps': 3},
                {'souffle': 2, 'coeur': 1}]),
    ('apres', [{'corps': 3}, {'attention': 3}, {'coeur': 3}, {'souffle': 2, 'corps': 1}, {'images': 3}, {'voyage': 3}]),
    ('curiosite', [{'voyage': 3}, {'voyage': 1, 'images': 2}, {'attention': 1, 'coeur': 1, 'corps': 1}]),
]
TEMPS = [5, 10, 20, 30]     # minutes visées selon la réponse à « temps »
NIVEAUX = [0, 1, 1, 2]      # 0 = première fois, 1 = quelques fois ou reprise, 2 = habitude
NIV = {'beginner': 0, 'intermediate': 1, 'advanced': 2}
# Séances candidates de chaque famille (toutes ouvertes dès le départ dans l'app) ; test.js en garde cinq selon le temps et
# l'expérience, dans l'ordre de préférence en cas d'égalité.
SEANCES = {
    'souffle': ['4minut01', 'appren02', 'corps07', '4minut05', 'corps01', 'corps04', 'learnFirstSilence', 'corps05'],
    'corps': ['4minut05', 'corps07', 'corps05', 'corpsc03', 'corps02', 'appren06', 'cons02', 'chi01', 'chi02'],
    'images': ['4minut01', 'tradi05', 'lieux04', 'lieux05', 'lieux02', 'visual04', 'visual02', 'miniav02', 'miniav01'],
    'voyage': ['4minut01', 'guides04', 'consci05', 'consci04', 'trance07', 'shaman03', 'microd01', 'trance06', 'savoir01'],
    'coeur': ['4minut03', 'cons06', 'tradi03', 'croiss09', 'croiss06', 'croiss03', 'ombre01', 'buddhi07', 'guides01'],
    'attention': ['learnFirstSilence', 'appren08', 'tradi02', 'appren04', 'appren02', 'appren06', 'buddhi03'],
}
# Outils du site proposés avec chaque famille (adresse du plan tant que la page n'est pas construite)
OUTILS_F = {'souffle': ['respiration', 'sphere', 'stress'], 'corps': ['bodyscan', 'jacobson', 'sons'],
            'images': ['mandala', 'sons', 'symboles'], 'voyage': ['types', 'symboles', 'quizchakras'],
            'coeur': ['humeur', 'sphere', 'types'], 'attention': ['minuteur', 'programme', 'chrono']}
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
        'bodyscan': ('body-scan-guide', 'guided-body-scan', 'body-scan-guiado')}
# Icônes des familles (trait, carré de 24)
ICONES = {
    'souffle': '<path d="M3 8.6h10.2a2.7 2.7 0 1 0-2.7-2.7M3 12.4h15.2a2.7 2.7 0 1 1-2.7 2.7M3 16.2h7"/>',
    'corps': '<circle cx="12" cy="5.2" r="2.3"/><path d="M12 8.6v5.2M6.2 11.8l5.8 2 5.8-2M4.6 19.2c2.3-1.5 4.8-2.2 7.4-2.2s5.1.7 7.4 2.2M8.6 17.4l3.4-3.6 3.4 3.6"/>',
    'images': '<path d="M2.8 18.6l5.6-7.2 4 4.6 2.6-3 6.2 5.6z"/><circle cx="16.8" cy="6.6" r="2.3"/>',
    'voyage': '<path d="M15.4 4.2a7.8 7.8 0 1 0 4.3 13.9 6.3 6.3 0 0 1-4.3-13.9z"/><path d="M6.2 3.6v3.6M4.4 5.4H8"/>',
    'coeur': '<path d="M12 19.6s-7.2-4.4-7.2-9.6A3.9 3.9 0 0 1 12 7.9a3.9 3.9 0 0 1 7.2 2.1c0 5.2-7.2 9.6-7.2 9.6z"/>',
    'attention': '<path d="M2.4 12s3.6-6.2 9.6-6.2 9.6 6.2 9.6 6.2-3.6 6.2-9.6 6.2S2.4 12 2.4 12z"/><circle cx="12" cy="12" r="2.7"/>',
}
LUNE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" '
        'aria-hidden="true" focusable="false"><path d="M19.6 14.6A8.2 8.2 0 0 1 9.4 4.4a8.2 8.2 0 1 0 10.2 10.2z"/><path d="M16.4 3.4v2.8M15 4.8h2.8"/></svg>')

CSS = """
.te{position:relative}
.te .ot-pc{max-width:none;margin:0}
.te-bo{position:relative;display:flex;flex-direction:column;align-items:center;margin:0 auto}
.te-halo{position:absolute;left:50%;top:0;width:min(100%,300px);aspect-ratio:1;transform:translateX(-50%);border-radius:50%;pointer-events:none;
 background:radial-gradient(closest-side,rgba(var(--acc-rgb),.26),rgba(var(--acc-rgb),.06) 62%,rgba(10,10,20,0));animation:te-halo 8s ease-in-out infinite}
@keyframes te-halo{0%,100%{opacity:.6;transform:translateX(-50%) scale(.94)}50%{opacity:1;transform:translateX(-50%) scale(1.05)}}
.te-b{position:relative;display:block;width:min(100%,300px);height:auto;overflow:visible;filter:drop-shadow(0 22px 34px rgba(0,0,0,.5));transition:width .5s ease}
.te-disque{stroke:rgba(243,217,164,.2);stroke-width:1}
.te-r1{fill:none;stroke:rgba(243,217,164,.46);stroke-width:1.3}
.te-r2{fill:none;stroke:rgba(255,255,255,.08);stroke-width:1}
.te-r3{fill:none;stroke:rgba(243,217,164,.24);stroke-width:1;stroke-dasharray:1.4 5.2}
.te-tk{stroke:rgba(255,255,255,.2);stroke-width:1;stroke-linecap:round}.te-tk.m{stroke:rgba(243,217,164,.75);stroke-width:1.7}
.te-ciel{fill:#fff;transform-origin:150px 150px;animation:te-tourne 260s linear infinite}
@keyframes te-tourne{to{transform:rotate(360deg)}}
.te-rose{fill:url(#te-g-rose);stroke:rgba(243,217,164,.4);stroke-width:.8;stroke-linejoin:round}
.te-md{transform-box:fill-box;transform-origin:center;transition:transform .9s cubic-bezier(.3,1.45,.5,1),opacity .6s}
.te-mh{opacity:0;transition:opacity .6s}
.te-mc{fill:rgba(var(--c),.1);stroke:rgba(var(--c),.55);stroke-width:1.2;transition:fill .5s,stroke .5s}
.te-mi{fill:none;stroke:rgb(var(--c));stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;opacity:.82;transition:opacity .5s}
.te-md.on .te-mh{opacity:1}
.te-md.on .te-mc{fill:rgba(var(--c),.28);stroke:rgb(var(--c))}
.te-md.on .te-mi{opacity:1}
.te[data-etat=res] .te-md{transform:scale(var(--k,1))}
.te[data-etat=res] .te-md:not(.on){opacity:.55}
.te-ai{transform-origin:150px 150px;transition:transform 1.6s cubic-bezier(.34,1.5,.5,1)}
.te-ai2{transform-origin:150px 150px;filter:drop-shadow(0 0 7px rgba(243,217,164,.5))}
.te-n1{fill:#fff4dc}.te-n2{fill:#cf9f50}.te-s1{fill:rgba(255,255,255,.32)}.te-s2{fill:rgba(255,255,255,.13)}
.te-cp{fill:url(#te-g-cap);stroke:rgba(0,0,0,.35);stroke-width:1}.te-cp2{fill:#15132a}
/* accueil : l'aiguille cherche, chaque médaillon s'allume quand elle passe */
.te[data-etat=intro] .te-ai2{animation:te-cherche 12s linear infinite}
@keyframes te-cherche{to{transform:rotate(360deg)}}
.te[data-etat=intro] .te-mh{animation:te-phare 12s linear infinite}
.te[data-etat=intro] .te-md:nth-of-type(2) .te-mh{animation-delay:2s}.te[data-etat=intro] .te-md:nth-of-type(3) .te-mh{animation-delay:4s}
.te[data-etat=intro] .te-md:nth-of-type(4) .te-mh{animation-delay:6s}.te[data-etat=intro] .te-md:nth-of-type(5) .te-mh{animation-delay:8s}
.te[data-etat=intro] .te-md:nth-of-type(6) .te-mh{animation-delay:10s}
@keyframes te-phare{0%{opacity:1}14%{opacity:0}92%{opacity:0}100%{opacity:1}}
/* questions : l'aiguille frémit doucement */
.te[data-etat=q] .te-ai2{animation:te-vibre 2.8s ease-in-out infinite}
@keyframes te-vibre{0%,100%{transform:rotate(0)}25%{transform:rotate(2.4deg)}75%{transform:rotate(-2.4deg)}}
.te-md.on .te-mh{animation:te-pouls 2.6s ease-in-out infinite}
@keyframes te-pouls{0%,100%{opacity:.65}50%{opacity:1}}
.te-cap{margin:12px 0 0;text-align:center;min-height:3.2em}
.te[data-etat=res] .te-cap{display:none}
.te-cap-k{display:block;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.te-cap-n{display:block;margin-top:6px;font:600 clamp(22px,2.6vw,27px)/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.te-cap-n::first-letter{text-transform:uppercase}
.te .ot-pc-intro .ot-h{font-size:clamp(28px,3.4vw,40px)}
.te .ot-cl span::first-letter{text-transform:uppercase}
.te .ot-cl b{background:linear-gradient(90deg,rgba(var(--acc-rgb),.5),rgb(var(--acc-rgb)))}
/* résultat : couleur de la famille */
.te-r .ot-r-h{font-size:clamp(32px,4vw,44px)}
.te-r .ot-r-p{font-size:17px;color:var(--ink)}
.te-med li[hidden]{display:none}
.te-soir{display:flex;gap:14px;align-items:flex-start;margin:20px 0 4px;padding:16px 18px;border-radius:18px;border:1px solid rgba(var(--acc-rgb),.38);
 background:radial-gradient(120% 140% at 0 0,rgba(var(--acc-rgb),.14),rgba(var(--acc-rgb),.03) 60%)}
.te-soir svg{flex:none;width:26px;height:26px;margin-top:2px;color:rgb(var(--acc-rgb))}
.te-soir b{display:block;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:rgb(var(--acc-rgb))}
.te-soir p{margin:6px 0 0;font-size:15.5px;line-height:1.6;color:var(--ink)}
.te-outils{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.te-outils a{display:flex;align-items:center;gap:11px;height:100%;box-sizing:border-box;padding:11px 12px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(var(--o),.32);background:linear-gradient(180deg,rgba(var(--o),.08),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.te-outils a:hover{border-color:rgba(var(--o),.75);background:rgba(var(--o),.12)}
.te-oi{flex:0 0 40px;display:flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;color:rgb(var(--o));
 border:1px solid rgba(var(--o),.45);background:radial-gradient(circle at 50% 35%,rgba(var(--o),.24),rgba(var(--o),.03) 70%)}
.te-oi svg{width:22px;height:22px}
.te-outils b{display:block;font:600 17.5px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.te-outils em{display:block;margin-top:2px;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--muted)}
@media(min-width:861px){
 .te{display:grid;grid-template-columns:minmax(260px,330px) minmax(0,1fr);gap:clamp(26px,4vw,48px);align-items:start}
 .te-bo{position:sticky;top:92px;width:100%;padding:4px 0}
 .te[data-etat=intro]{align-items:center}
 .te .ot-pc-intro{text-align:left}
 .te .ot-pc-intro .ot-p{margin-left:0}
 .te .ot-pc-meta{justify-content:flex-start}
 .te .ot-pc fieldset{margin-top:14px}
}
@media(max-width:860px){
 .te-bo{width:min(100%,250px);margin-bottom:6px}
 .te[data-etat=q] .te-bo{width:118px;margin:2px auto 0}
 .te[data-etat=q] .te-cap,.te[data-etat=q] .te-halo{display:none}
 .te[data-etat=res] .te-bo{width:min(100%,200px);margin-bottom:12px}
 .te-outils{grid-template-columns:1fr}
}
@media(prefers-reduced-motion:reduce){
 .te-halo,.te-ciel,.te[data-etat] .te-ai2,.te[data-etat] .te-mh{animation:none}
 .te-ai,.te-md,.te-b{transition:none}
}
"""


def _pt(a, r, c=150):
    """Point à l'angle a (degrés, 0 = haut, sens des aiguilles d'une montre) et au rayon r."""
    t = math.radians(a)
    return c + r * math.sin(t), c - r * math.cos(t)


def boussole_svg():
    """Cadran étoilé, graduations, rose à douze branches, six médaillons (un par famille), aiguille dorée tournée par test.js."""
    tk = ''
    for i in range(72):
        m = i % 6 == 0
        (x0, y0), (x1, y1) = _pt(i * 5, 127 if m else 131.5), _pt(i * 5, 137)
        tk += f'<line class="te-tk{" m" if m else ""}" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>'
    rose = ' '.join('%.1f,%.1f' % _pt(k * 15, 84 if k % 4 == 0 else 50 if k % 4 == 2 else 13) for k in range(24))
    g = random.Random(12)
    ciel = ''
    for _ in range(38):
        x, y = _pt(g.uniform(0, 360), g.uniform(18, 121))
        ciel += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{g.uniform(.45, 1.2):.2f}" opacity="{g.uniform(.2, .7):.2f}"/>'
    defs = ('<radialGradient id="te-g-fond" cx="50%" cy="42%" r="60%"><stop offset="0" stop-color="#2a2550"/><stop offset=".62" stop-color="#15132c"/>'
            '<stop offset="1" stop-color="#0b0a19"/></radialGradient>'
            '<linearGradient id="te-g-rose" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3D9A4" stop-opacity=".3"/>'
            '<stop offset="1" stop-color="#F3D9A4" stop-opacity=".04"/></linearGradient>'
            '<radialGradient id="te-g-cap" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#fff3d6"/><stop offset=".55" stop-color="#d9ad62"/>'
            '<stop offset="1" stop-color="#8d6a2e"/></radialGradient>'
            + ''.join(f'<radialGradient id="te-g-{k}"><stop offset="0" stop-color="rgb({COUL[k]})" stop-opacity=".55"/>'
                      f'<stop offset="1" stop-color="rgb({COUL[k]})" stop-opacity="0"/></radialGradient>' for k in FAMILLES))
    mds = ''
    for i, k in enumerate(FAMILLES):
        x, y = _pt(i * 60, 104)
        mds += (f'<g class="te-md" data-te-f="{k}" style="--c:{COUL[k]}"><circle class="te-mh" cx="{x:.1f}" cy="{y:.1f}" r="31" fill="url(#te-g-{k})"/>'
                f'<circle class="te-mc" cx="{x:.1f}" cy="{y:.1f}" r="19"/>'
                f'<g class="te-mi" transform="translate({x - 10.8:.1f} {y - 10.8:.1f}) scale(.9)">{ICONES[k]}</g></g>')
    aiguille = ('<g class="te-ai"><g class="te-ai2"><polygon class="te-n1" points="150,68 150,150 140.5,150"/>'
                '<polygon class="te-n2" points="150,68 159.5,150 150,150"/><polygon class="te-s1" points="150,212 150,150 140.5,150"/>'
                '<polygon class="te-s2" points="150,212 159.5,150 150,150"/><circle class="te-cp" cx="150" cy="150" r="10.5"/>'
                '<circle class="te-cp2" cx="150" cy="150" r="3.4"/></g></g>')
    return (f'<svg class="te-b" viewBox="0 0 300 300" focusable="false"><defs>{defs}</defs>'
            '<circle class="te-disque" cx="150" cy="150" r="146" fill="url(#te-g-fond)"/><circle class="te-r1" cx="150" cy="150" r="141"/>'
            f'<g class="te-ciel">{ciel}</g><g>{tk}</g><circle class="te-r2" cx="150" cy="150" r="122"/>'
            f'<circle class="te-r3" cx="150" cy="150" r="64"/><polygon class="te-rose" points="{rose}"/><g>{mds}</g>{aiguille}</svg>')


def niveau(c, mid):
    for x in c.cat['categories'].values():
        for m in x['meds']:
            if m['id'] == mid: return NIV.get(m.get('level'), 1)
    return 1


def seances_html(c, mids, n=5):
    """Séances candidates d'une famille (format de c.seances), avec durée et niveau pour le choix de test.js ; les cinq
    premières sont visibles sans JavaScript."""
    E, out, vus = c.E, '', 0
    for mid in mids:
        x = c.seance(mid)
        if not x: continue
        d = c.ty(x['desc']) if x.get('desc') else ''
        out += (f'<li data-min="{x["min"]}" data-niv="{niveau(c, mid)}"' + (' hidden' if vus >= n else '') + f'><a href="{x["h"]}">'
                f'{x["icone"] or "<span></span>"}<span><b>{E(x["titre"])}</b><em>{x["min"]} {E(c.cm["min"])} · {E(x["niveau"])} · {E(x["cat"])}</em>'
                + (f'<span>{E(d)}</span>' if d else '') + '</span></a></li>')
        vus += 1
    return f'<ul class="ot-med te-med" data-te-seances>{out}</ul>'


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


def outils_html(c, ks):
    out = ''
    for k in ks:
        h = lien_outil(c, k)
        if not h or k not in c.o['outils']: continue
        nom, ligne = c.o['outils'][k]
        out += (f'<li><a href="{h}" style="--o:{acc(k)}"><span class="te-oi">{c.icone(k)}</span>'
                f'<span><b>{c.E(nom)}</b><em>{c.E(ligne)}</em></span></a></li>')
    return f'<p class="ot-r-t">{c.E(c.o["outils_t"])}</p><ul class="te-outils">{out}</ul>' if out else ''


def resultat(c, k):
    o, E = c.o, c.E
    f = o['familles'][k]
    nom = f['nom'][:1].upper() + f['nom'][1:]
    extra = (f'<p class="ot-r-t">{E(o["cl_t"])}</p><div data-classement></div>'
             f'<p class="ot-r-t">{E(o["seances_t"])}</p>{seances_html(c, SEANCES[k])}'
             f'<div class="te-soir">{LUNE}<div><b>{E(o["soir_t"])}</b><p>{c.R(f["soir"])}</p></div></div>' + outils_html(c, OUTILS_F[k]))
    h = c.resultat(f'<em>{E(nom)}</em>', f'<span data-te-pq></span> {c.R(f["pq"])}', (), (), None, app_texte=o['app'], extra=extra, eyebrow=o['res_k'])
    return f'<div class="te-r" data-te-r="{k}" style="--acc-rgb:{COUL[k]};--accc:rgb({COUL[k]})">{h}</div>'


def widget(c):
    o, E = c.o, c.E
    html = c.parcours(o['intro_t'], o['intro_p'], o['commencer'], {k: resultat(c, k) for k in FAMILLES}, o['meta'])
    bo = (f'<div class="te-bo" aria-hidden="true"><div class="te-halo"></div>{boussole_svg()}'
          f'<p class="te-cap"><span class="te-cap-k">{E(o["cap"][0])}</span><b class="te-cap-n">{E(o["cap"][1])}</b></p></div>')
    return f'<div class="te" data-etat="intro">{bo}{html}</div>'


def donnees(c):
    o = c.o
    qs = []
    for n, (qid, pts) in enumerate(QUESTIONS):
        q = o['questions'][n]
        x = {'id': qid, 'q': q['q'], 'options': [{'t': t, 'p': p} for t, p in zip(q['options'], pts)]}
        if q.get('aide'): x['aide'] = q['aide']
        qs.append(x)
    cap = o['cap']
    return {'parcours': {'mode': 'profil', 'pourcent': 'accord', 'n_classement': 3, 'questions': qs, 'partage': o['partage'],
                         'profils': {k: {'nom': o['familles'][k]['nom']} for k in FAMILLES}},
            'te': {'familles': FAMILLES, 'couleurs': COUL, 'temps': TEMPS, 'niveaux': NIVEAUX, 'but': o['but_frag'], 'aide': o['aide_frag']},
            't': {'voir_resultat': o['voir_resultat'], 'revoir': o['revoir'], 'te_pq': o['pq'], 'te_k0': cap[0], 'te_n0': cap[1],
                  'te_k1': cap[2], 'te_n1': cap[3], 'te_kq': cap[4], 'te_kr': cap[5]}}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
