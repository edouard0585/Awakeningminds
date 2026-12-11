# -*- coding: utf-8 -*-
"""Quel type de méditation te correspond ? (11-12-2026) : onze situations concrètes, une carte du ciel à huit branches (une par
style) dont la constellation se dessine à chaque réponse. Résultat : ton style (portrait, traditions avec des faits sûrs, à quoi
il sert, comment commencer), le classement des trois premiers, des séances de l'app ouvertes dès le départ, deux pages du site,
les magasins et le partage. Moteur : assets/outils/parcours.js (mode « profil », pourcent « accord ») ; constellation :
assets/outils/types.js (window.MDO_PC). Textes : _tools/outils/types_<langue>.json (clé « outil »).
ATTENTION : « types » est aussi un module de Python ; outils.ui() ne trouve ce fichier que grâce au contournement installé
par test.py et programme.py (_charge_types)."""
import math, random, sys

JS = ['commun', 'types', 'parcours']
# Les huit styles, dans l'ordre de la carte (pleine conscience en haut, puis sens des aiguilles d'une montre, 45° chacun)
STYLES = ['attention', 'zen', 'mantra', 'coeur', 'visualisation', 'voyage', 'corps', 'souffle']
COUL = {'attention': '122,208,170', 'zen': '196,206,236', 'mantra': '240,190,100', 'coeur': '242,140,162',
        'visualisation': '172,152,244', 'voyage': '214,140,222', 'corps': '236,160,110', 'souffle': '120,192,232'}
# Questions (dans l'ordre) : id et points de chaque réponse par style. Textes : outil.questions du JSON, même ordre.
QUESTIONS = [
    ('dimanche', [{'attention': 2, 'corps': 1}, {'zen': 3}, {'mantra': 3}, {'coeur': 3}, {'visualisation': 2, 'voyage': 1}, {'corps': 3}]),
    ('avant', [{'souffle': 3}, {'attention': 3}, {'mantra': 3}, {'visualisation': 3}, {'corps': 3}, {'coeur': 3}]),
    ('lieu', [{'zen': 3}, {'corps': 2, 'attention': 1}, {'mantra': 2, 'voyage': 1}, {'visualisation': 2, 'souffle': 1}, {'voyage': 3},
              {'attention': 2, 'souffle': 1}]),
    ('voix', [{'visualisation': 2, 'voyage': 1, 'coeur': 1}, {'attention': 2, 'souffle': 1}, {'zen': 3}, {'mantra': 3}, {'corps': 3}]),
    ('yeux', [{'souffle': 3}, {'corps': 2, 'attention': 1}, {'visualisation': 3}, {'mantra': 1, 'attention': 2}, {'attention': 1, 'zen': 2},
              {'zen': 1, 'voyage': 2}]),
    ('emotion', [{'attention': 2, 'zen': 1}, {'souffle': 3}, {'coeur': 3}, {'corps': 3}, {'visualisation': 2, 'voyage': 1}, {'voyage': 2, 'coeur': 1}]),
    ('developper', [{'attention': 3}, {'zen': 3}, {'coeur': 3}, {'visualisation': 3}, {'corps': 2, 'souffle': 1}, {'mantra': 2, 'souffle': 1}]),
    ('figure', [{'zen': 3}, {'corps': 3}, {'voyage': 3}, {'souffle': 3}, {'coeur': 3}, {'mantra': 3}]),
    ('repetition', [{'mantra': 3}, {'souffle': 2, 'corps': 1}, {'visualisation': 2}, {'zen': 2}, {'attention': 2}]),
    ('explorer', [{'voyage': 3}, {'visualisation': 2, 'voyage': 1}, {'corps': 2, 'attention': 1}, {'zen': 2, 'attention': 1}]),
    ('rythme', [{'souffle': 2, 'attention': 1}, {'zen': 2, 'voyage': 1}, {'corps': 3}, {'coeur': 2, 'mantra': 1}, {'visualisation': 2, 'voyage': 1},
                {'mantra': 3}]),
]
# Séances de l'app de chaque style (toutes ouvertes dès le départ) ; leur « pourquoi » est dans le JSON (outil.pourquoi)
SEANCES = {'attention': ['appren02', 'tradi02', 'appren06', 'appren04'], 'zen': ['learnFirstSilence', 'lieux02', 'buddhi03', 'tradi04'],
           'mantra': ['ombre01', 'tradi08', 'visual04'], 'coeur': ['cons06', 'tradi03', 'croiss03', 'croiss06'],
           'visualisation': ['visual03', 'visual02', 'lieux04', 'miniav02'], 'voyage': ['consci05', 'shaman03', 'guides04', 'microd01'],
           'corps': ['chi01', 'chi02', 'corps05', '4minut05'], 'souffle': ['corps01', 'corps04', 'corps02', '4minut01']}
ICONES = {
    'attention': '<path d="M2.4 12s3.6-6.2 9.6-6.2 9.6 6.2 9.6 6.2-3.6 6.2-9.6 6.2S2.4 12 2.4 12z"/><circle cx="12" cy="12" r="2.7"/>',
    'zen': '<path d="M12 20.5a8.5 8.5 0 1 1 7.6-12.3"/><path d="M3.8 20.5h16.4"/>',
    'mantra': '<path d="M5 9.6v4.8M8.5 7v10M12 4.5v15M15.5 7v10M19 9.6v4.8"/>',
    'coeur': '<path d="M12 19.6s-7.2-4.4-7.2-9.6A3.9 3.9 0 0 1 12 7.9a3.9 3.9 0 0 1 7.2 2.1c0 5.2-7.2 9.6-7.2 9.6z"/>',
    'visualisation': '<path d="M2.8 18.6l5.6-7.2 4 4.6 2.6-3 6.2 5.6z"/><circle cx="16.8" cy="6.6" r="2.3"/>',
    'voyage': '<path d="M15.4 4.2a7.8 7.8 0 1 0 4.3 13.9 6.3 6.3 0 0 1-4.3-13.9z"/><path d="M6.2 3.6v3.6M4.4 5.4H8"/>',
    'corps': '<circle cx="12" cy="5.2" r="2.3"/><path d="M12 8.6v5.2M6.2 11.8l5.8 2 5.8-2M4.6 19.2c2.3-1.5 4.8-2.2 7.4-2.2s5.1.7 7.4 2.2M8.6 17.4l3.4-3.6 3.4 3.6"/>',
    'souffle': '<path d="M3 8.6h10.2a2.7 2.7 0 1 0-2.7-2.7M3 12.4h15.2a2.7 2.7 0 1 1-2.7 2.7M3 16.2h7"/>',
}
# Forme de la constellation sur l'accueil (avant la première réponse)
REPOS = [.78, .5, .7, .46, .86, .56, .72, .5]
C0, R0, R1 = 160, 26, 118   # centre, rayon d'une valeur nulle, rayon d'une valeur pleine
DOSSIER = {'fr': 'outils', 'en': 'tools', 'es': 'herramientas'}
PLAN = {'minuteur': ('minuteur-en-ligne', 'meditation-timer-online', 'temporizador-online'),
        'sons': ('bruit-blanc-sons-relaxants', 'white-noise-nature-sounds', 'ruido-blanco-sonidos-relajantes'),
        'symboles': ('symboles-spirituels', 'spiritual-symbols', 'simbolos-budistas'),
        'test': ('test-meditation', 'meditation-quiz', 'test-de-meditacion'),
        'programme': ('programme-de-meditation', 'meditation-program', 'programa-de-meditacion'),
        'mandala': ('mandala-anime', 'mandala-meditation', 'mandala-animado'),
        'bodyscan': ('body-scan-guide', 'guided-body-scan', 'body-scan-guiado'),
        'sphere': ('inspirer-expirer', 'breathing-bubble', 'inhala-exhala')}

CSS = """
.ty{position:relative}
.ty .ot-pc{max-width:none;margin:0}
.ty-ciel{position:relative;display:flex;flex-direction:column;align-items:center;margin:0 auto}
.ty-halo{position:absolute;left:50%;top:0;width:min(100%,320px);aspect-ratio:1;transform:translateX(-50%);border-radius:50%;pointer-events:none;
 background:radial-gradient(closest-side,rgba(var(--w,var(--acc-rgb)),.24),rgba(var(--w,var(--acc-rgb)),.05) 62%,rgba(10,10,20,0));
 transition:background .8s;animation:ty-halo 9s ease-in-out infinite}
@keyframes ty-halo{0%,100%{opacity:.6;transform:translateX(-50%) scale(.95)}50%{opacity:1;transform:translateX(-50%) scale(1.05)}}
.ty-c{position:relative;display:block;width:min(100%,320px);height:auto;overflow:visible;filter:drop-shadow(0 22px 34px rgba(0,0,0,.5))}
.ty-fond{stroke:rgba(243,217,164,.2);stroke-width:1}
.ty-oc{fill:none;stroke:rgba(255,255,255,.08);stroke-width:1}.ty-oc.b{stroke:rgba(243,217,164,.4);stroke-width:1.2}
.ty-ax{stroke:rgba(255,255,255,.08);stroke-width:1;stroke-dasharray:2 4}
.ty-et{fill:#fff;transform-origin:160px 160px;animation:ty-tourne 300s linear infinite}
@keyframes ty-tourne{to{transform:rotate(360deg)}}
.ty-forme{transform-origin:160px 160px}
.ty-poly{fill:rgba(var(--w,240,140,150),.2);stroke:#F3D9A4;stroke-width:1.4;stroke-linejoin:round;transition:fill .8s;
 filter:drop-shadow(0 0 10px rgba(var(--w,240,140,150),.55))}
.ty-pt{fill:#fff7e8;filter:drop-shadow(0 0 4px rgba(243,217,164,.95));transition:r .5s}
.ty-pt.on{r:5.5}
.ty-md{transform-box:fill-box;transform-origin:center;transition:opacity .6s,transform .9s cubic-bezier(.3,1.45,.5,1)}
.ty-mh{opacity:0;transition:opacity .6s}
.ty-mc{fill:rgba(var(--c),.1);stroke:rgba(var(--c),.55);stroke-width:1.1;transition:fill .5s,stroke .5s}
.ty-mi{fill:none;stroke:rgb(var(--c));stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;opacity:.85}
.ty-md.on .ty-mh{opacity:1;animation:ty-pouls 2.6s ease-in-out infinite}
.ty-md.on .ty-mc{fill:rgba(var(--c),.3);stroke:rgb(var(--c))}
@keyframes ty-pouls{0%,100%{opacity:.65}50%{opacity:1}}
.ty[data-etat=res] .ty-md:not(.on){opacity:.5}
.ty[data-etat=res] .ty-md.on{transform:scale(1.18)}
.ty[data-etat=intro] .ty-forme{animation:ty-respire 9s ease-in-out infinite}
@keyframes ty-respire{0%,100%{transform:rotate(-7deg) scale(.93)}50%{transform:rotate(7deg) scale(1.04)}}
.ty[data-etat=intro] .ty-mh{animation:ty-phare 16s linear infinite}
.ty[data-etat=intro] .ty-md:nth-of-type(2) .ty-mh{animation-delay:2s}.ty[data-etat=intro] .ty-md:nth-of-type(3) .ty-mh{animation-delay:4s}
.ty[data-etat=intro] .ty-md:nth-of-type(4) .ty-mh{animation-delay:6s}.ty[data-etat=intro] .ty-md:nth-of-type(5) .ty-mh{animation-delay:8s}
.ty[data-etat=intro] .ty-md:nth-of-type(6) .ty-mh{animation-delay:10s}.ty[data-etat=intro] .ty-md:nth-of-type(7) .ty-mh{animation-delay:12s}
.ty[data-etat=intro] .ty-md:nth-of-type(8) .ty-mh{animation-delay:14s}
@keyframes ty-phare{0%{opacity:1}12%{opacity:0}94%{opacity:0}100%{opacity:1}}
.ty-cap{margin:12px 0 0;text-align:center;min-height:3.2em}
.ty-cap-k{display:block;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.ty-cap-n{display:block;margin-top:6px;font:600 clamp(22px,2.6vw,27px)/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.ty-cap-n::first-letter{text-transform:uppercase}
.ty[data-etat=res] .ty-cap{display:none}
.ty .ot-pc-intro .ot-h{font-size:clamp(28px,3.4vw,40px)}
.ty .ot-cl span::first-letter{text-transform:uppercase}
.ty .ot-cl b{background:linear-gradient(90deg,rgba(var(--acc-rgb),.5),rgb(var(--acc-rgb)))}
.ty-r .ot-r-h{font-size:clamp(31px,3.9vw,43px)}
.ty-r .ot-r-p{font-size:17px;color:var(--ink)}
.ty-trio{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:18px 0 6px}
.ty-trio section:first-child{grid-column:1/-1}
.ty-trio section{padding:15px 16px;border-radius:18px;border:1px solid rgba(var(--acc-rgb),.3);
 background:linear-gradient(180deg,rgba(var(--acc-rgb),.09),rgba(255,255,255,.01))}
.ty-trio h3{margin:0 0 10px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:rgb(var(--acc-rgb))}
.ty-trio ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
.ty-trio li,.ty-trio p{position:relative;margin:0;font-size:14.5px;line-height:1.55;color:var(--ink)}
.ty-trio li{padding-left:16px}
.ty-trio li::before{content:"";position:absolute;left:2px;top:.62em;width:5px;height:5px;border-radius:50%;background:rgb(var(--acc-rgb));box-shadow:0 0 6px rgb(var(--acc-rgb))}
.ty-liens{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.ty-liens a{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:52px;box-sizing:border-box;height:100%;padding:12px 16px;border-radius:16px;
 text-decoration:none;border:1px solid rgba(var(--acc-rgb),.3);background:rgba(255,255,255,.02);font:600 17px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;
 transition:border-color .15s,background .15s}
.ty-liens a:hover{border-color:rgba(var(--acc-rgb),.75);background:rgba(var(--acc-rgb),.08)}
.ty-liens a span{flex:none;color:rgb(var(--acc-rgb));font-family:'Avenir Next',sans-serif}
@media(min-width:861px){
 .ty{display:grid;grid-template-columns:minmax(270px,340px) minmax(0,1fr);gap:clamp(26px,4vw,48px);align-items:start}
 .ty-ciel{position:sticky;top:92px;width:100%;padding:4px 0}
 .ty[data-etat=intro]{align-items:center}
 .ty .ot-pc-intro{text-align:left}
 .ty .ot-pc-intro .ot-p{margin-left:0}
 .ty .ot-pc-meta{justify-content:flex-start}
 .ty .ot-pc fieldset{margin-top:14px}
}
@media(max-width:860px){
 .ty-ciel{width:min(100%,260px);margin-bottom:6px}
 .ty[data-etat=q] .ty-ciel{width:124px;margin:2px auto 0}
 .ty[data-etat=q] .ty-cap,.ty[data-etat=q] .ty-halo{display:none}
 .ty[data-etat=res] .ty-ciel{width:min(100%,210px);margin-bottom:12px}
 .ty-trio{grid-template-columns:1fr}
}
@media(max-width:560px){.ty-liens{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.ty-halo,.ty-et,.ty[data-etat] .ty-forme,.ty[data-etat] .ty-mh{animation:none}.ty-md,.ty-poly{transition:none}}
"""


def _pt(a, r, c=C0):
    t = math.radians(a)
    return c + r * math.sin(t), c - r * math.cos(t)


def octo(r):
    return ' '.join('%.1f,%.1f' % _pt(i * 45, r) for i in range(8))


def carte_svg():
    """Carte du ciel : cercles et axes, huit médaillons, constellation (polygone et étoiles) déplacée par types.js."""
    g = random.Random(23)
    et = ''
    for _ in range(40):
        x, y = _pt(g.uniform(0, 360), g.uniform(14, 128))
        et += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{g.uniform(.45, 1.15):.2f}" opacity="{g.uniform(.2, .65):.2f}"/>'
    oc = ''.join(f'<polygon class="ty-oc{" b" if r == R1 else ""}" points="{octo(r)}"/>' for r in (R0 + (R1 - R0) * k / 4 for k in (1, 2, 3, 4)))
    ax = ''.join('<line class="ty-ax" x1="160" y1="160" x2="%.1f" y2="%.1f"/>' % _pt(i * 45, R1) for i in range(8))
    md = ''
    for i, k in enumerate(STYLES):
        x, y = _pt(i * 45, 141)
        md += (f'<g class="ty-md" data-ty-s="{k}" style="--c:{COUL[k]}"><circle class="ty-mh" cx="{x:.1f}" cy="{y:.1f}" r="25" fill="url(#ty-g-{k})"/>'
               f'<circle class="ty-mc" cx="{x:.1f}" cy="{y:.1f}" r="15"/>'
               f'<g class="ty-mi" transform="translate({x - 8.4:.1f} {y - 8.4:.1f}) scale(.7)">{ICONES[k]}</g></g>')
    pts = [_pt(i * 45, R0 + (R1 - R0) * v) for i, v in enumerate(REPOS)]
    poly = ' '.join('%.1f,%.1f' % p for p in pts)
    dots = ''.join(f'<circle class="ty-pt" data-ty-p="{i}" cx="{x:.1f}" cy="{y:.1f}" r="3.2"/>' for i, (x, y) in enumerate(pts))
    defs = ('<radialGradient id="ty-g-fond" cx="50%" cy="42%" r="60%"><stop offset="0" stop-color="#2c2450"/><stop offset=".62" stop-color="#16132c"/>'
            '<stop offset="1" stop-color="#0b0a19"/></radialGradient>'
            + ''.join(f'<radialGradient id="ty-g-{k}"><stop offset="0" stop-color="rgb({COUL[k]})" stop-opacity=".55"/>'
                      f'<stop offset="1" stop-color="rgb({COUL[k]})" stop-opacity="0"/></radialGradient>' for k in STYLES))
    return (f'<svg class="ty-c" viewBox="0 0 320 320" focusable="false"><defs>{defs}</defs>'
            f'<circle class="ty-fond" cx="160" cy="160" r="128" fill="url(#ty-g-fond)"/><g class="ty-et">{et}</g>{oc}{ax}'
            f'<g class="ty-forme"><polygon class="ty-poly" points="{poly}"/>{dots}</g><g>{md}</g></svg>')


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


def resultat(c, k):
    o, E, R = c.o, c.E, c.R
    s = o['styles'][k]
    trio = (f'<div class="ty-trio"><section><h3>{E(o["trad_t"])}</h3><ul>' + ''.join(f'<li>{R(x)}</li>' for x in s['traditions']) + '</ul></section>'
            f'<section><h3>{E(o["sert_t"])}</h3><ul>' + ''.join(f'<li>{R(x)}</li>' for x in s['sert']) + '</ul></section>'
            f'<section><h3>{E(o["debut_t"])}</h3><p>{R(s["debut"])}</p></section></div>')
    ls = ''.join(f'<li><a href="{lien(c, h)}">{E(t)}<span aria-hidden="true">→</span></a></li>' for t, h in s['liens'] if lien(c, h))
    extra = (f'<p class="ot-r-t">{E(o["cl_t"])}</p><div data-classement></div>{trio}'
             + (f'<p class="ot-r-t">{E(o["seances_t"])}</p>' + c.seances(SEANCES[k], o['pourquoi']) if SEANCES[k] else '')
             + (f'<p class="ot-r-t">{E(o["liens_t"])}</p><ul class="ty-liens">{ls}</ul>' if ls else ''))
    h = c.resultat(f'<em>{E(s["titre"])}</em>', R(s['portrait']), (), (), None, app_texte=o['app'], extra=extra, eyebrow=o['res_k'])
    return f'<div class="ty-r" data-ty-r="{k}" style="--acc-rgb:{COUL[k]};--accc:rgb({COUL[k]})">{h}</div>'


def widget(c):
    o, E = c.o, c.E
    html = c.parcours(o['intro_t'], o['intro_p'], o['commencer'], {k: resultat(c, k) for k in STYLES}, o['meta'])
    ciel = (f'<div class="ty-ciel" aria-hidden="true"><div class="ty-halo"></div>{carte_svg()}'
            f'<p class="ty-cap"><span class="ty-cap-k">{E(o["cap"][0])}</span><b class="ty-cap-n">{E(o["cap"][1])}</b></p></div>')
    return f'<div class="ty" data-etat="intro">{ciel}{html}</div>'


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
                         'profils': {k: {'nom': o['styles'][k]['nom']} for k in STYLES}},
            'ty': {'styles': STYLES, 'couleurs': COUL, 'repos': REPOS, 'geo': [C0, R0, R1]},
            't': {'voir_resultat': o['voir_resultat'], 'revoir': o['revoir'], 'ty_k1': cap[2], 'ty_n1': cap[3], 'ty_kq': cap[4]}}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
