# -*- coding: utf-8 -*-
"""Test de stress (08-12-2026) : dix questions sur les deux dernières semaines (jamais → très souvent), score de 0 à 30,
quatre paliers nommés avec douceur, jauge animée, trois conseils, outils du site et séances de l'app. NON MÉDICAL : questions
écrites pour le site (aucune échelle clinique reprise), rien n'est envoyé, seul le dernier résultat reste dans le navigateur.
Moteur : assets/outils/parcours.js (mode « score », bouton « revoir ») ; jauge, rappel du résultat précédent : assets/outils/stress.js (MDO_PC).
Textes : _tools/outils/stress_<langue>.json (clé « outil »)."""
import math, re

JS = ['commun', 'stress', 'parcours']
# Questions dans l'ordre du test ; « pause » (un moment pour soi) se compte à l'envers : « jamais » = 3 points
QUESTIONS = ['corps', 'pensees', 'charge', 'sommeil', 'irritabilite', 'pause', 'energie', 'attention', 'detente', 'temps']
INVERSES = {'pause'}
# Paliers : (score minimal, maximal, clé) ; chaque palier occupe un quart de la jauge
PALIERS = [(0, 7, 'calme'), (8, 14, 'tension'), (15, 22, 'charge'), (23, 30, 'forte')]
ZONES = {'calme': '125,200,170', 'tension': '226,194,133', 'charge': '236,156,104', 'forte': '226,122,138'}
# Séances de l'app conseillées à chaque palier (catalogue ~/Documents/outils-meditadream-0812/catalogue.txt)
SEANCES = {'calme': ['4minut03', 'appren02', 'tradi07', 'lieux02'], 'tension': ['4minut05', 'corps01', '4minut01', 'appren05'],
           'charge': ['4minut04', 'corps05', 'croiss01', 'appren01'], 'forte': ['4minut04', 'corps07', 'cons06', '4minut01']}
# Outils du site proposés dans le résultat (adresse du plan tant que la page n'est pas construite) et leur couleur
OUTILS = ['respiration', 'sphere', 'jacobson']
PLAN = {'sphere': {'fr': '/fr/outils/inspirer-expirer.html', 'en': '/en/tools/breathing-bubble.html', 'es': '/es/herramientas/inhala-exhala.html'},
        'jacobson': {'fr': '/fr/outils/relaxation-musculaire-progressive.html', 'en': '/en/tools/progressive-muscle-relaxation.html',
                     'es': '/es/herramientas/relajacion-muscular-progresiva.html'}}
ACC = {'respiration': '125,200,170', 'sphere': '120,190,220', 'jacobson': '230,170,120'}

CSS = """
.st{position:relative}
.st .ot-pc-intro{padding-top:0}
.st-deco{position:relative;width:min(100%,260px);margin:0 auto 10px}
.st-deco::before{content:"";position:absolute;left:18%;right:18%;top:30%;bottom:-6%;border-radius:50%;pointer-events:none;
 background:radial-gradient(closest-side,rgba(var(--acc-rgb),.22),rgba(10,10,20,0));animation:st-halo 8s ease-in-out infinite}
@keyframes st-halo{0%,100%{opacity:.55;transform:scale(.94)}50%{opacity:1;transform:scale(1.05)}}
.st-g{display:block;width:100%;height:auto;overflow:visible}
.st-pis{fill:none;stroke:rgba(255,255,255,.07);stroke-width:14}
.st-z{fill:none;stroke:rgb(var(--z));stroke-width:14;opacity:.26}
.st-tk{stroke:rgba(255,255,255,.2);stroke-width:1;stroke-linecap:round}.st-tk.m{stroke:rgba(243,217,164,.5);stroke-width:1.5}
.st-prog{fill:none;stroke:url(#st-grad);stroke-width:14;stroke-dasharray:1000;stroke-dashoffset:1000;
 filter:drop-shadow(0 0 7px rgba(243,217,164,.45));transition:stroke-dashoffset 1.8s cubic-bezier(.22,.9,.24,1)}
.st-pt{transform-origin:120px 122px;transform:rotate(-90deg);transition:transform 1.8s cubic-bezier(.22,.9,.24,1)}
.st-pt circle{fill:#fff7e8;filter:drop-shadow(0 0 7px rgba(243,217,164,.95))}
.st-deco .st-z{opacity:.42}
.st-deco .st-pt{animation:st-balance 9s ease-in-out infinite}
@keyframes st-balance{0%,100%{transform:rotate(-62deg)}50%{transform:rotate(6deg)}}
/* questions : quatre tuiles de fréquence, des points disent « combien » */
.st .ot-pc-opts{grid-template-columns:repeat(4,minmax(0,1fr))}
.st .ot-pc-opts label{flex-direction:column;justify-content:center;gap:11px;min-height:112px;padding:14px 8px;text-align:center;font-size:15.5px}
.st .ot-pc-opts label::after{content:"";flex:none;width:40px;height:8px;
 background:radial-gradient(circle,var(--s1,rgba(255,255,255,.2)) 2.6px,transparent 3.2px) 0 50%/8px 8px no-repeat,
 radial-gradient(circle,var(--s2,rgba(255,255,255,.2)) 2.6px,transparent 3.2px) 50% 50%/8px 8px no-repeat,
 radial-gradient(circle,var(--s3,rgba(255,255,255,.2)) 2.6px,transparent 3.2px) 100% 50%/8px 8px no-repeat}
.st .ot-pc-opts label:nth-of-type(2){--s1:var(--accc)}
.st .ot-pc-opts label:nth-of-type(3){--s1:var(--accc);--s2:var(--accc)}
.st .ot-pc-opts label:nth-of-type(4){--s1:var(--accc);--s2:var(--accc);--s3:var(--accc)}
.st .ot-pc-aide{font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
/* résultat */
.st-jauge{position:relative;width:min(100%,330px);margin:4px auto 0}
.st-val{position:absolute;left:0;right:0;bottom:2%;margin:0;text-align:center;line-height:1}
.st-val b{display:block;font:500 clamp(46px,11vw,62px)/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums proportional-nums}
.st-val span{display:block;margin-top:4px;font:600 11.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}
.st-leg{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 8px;list-style:none;padding:0;margin:16px 0 20px}
.st-leg li{display:inline-flex;align-items:center;gap:7px;padding:7px 12px;border-radius:99px;border:1px solid rgba(255,255,255,.1);
 font:500 13px/1.1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim)}
.st-leg li::before{content:"";width:9px;height:9px;border-radius:50%;background:rgb(var(--z));opacity:.5}
.st-leg li.on{border-color:rgba(var(--z),.75);background:rgba(var(--z),.12);color:#fff7e8}
.st-leg li.on::before{opacity:1;box-shadow:0 0 10px rgb(var(--z))}
.st-r .ot-r-h em{background-image:linear-gradient(180deg,#fff9ec 30%,rgb(var(--z)))}
.st-avant{margin:-6px 0 18px;text-align:center;font-size:14px;line-height:1.5;color:var(--dim)}
.st-note{display:flex;gap:12px;align-items:flex-start;margin:4px 0 20px;padding:13px 16px;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.35);
 background:rgba(var(--acc-rgb),.07);font-size:14.5px;line-height:1.55;color:var(--ink)}
.st-note svg{flex:none;width:20px;height:20px;margin-top:1px;color:var(--accc)}
.st-outils{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.st-outils a{display:flex;align-items:center;gap:11px;height:100%;box-sizing:border-box;padding:11px 12px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(var(--acc-rgb),.32);background:linear-gradient(180deg,rgba(var(--acc-rgb),.08),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.st-outils a:hover{border-color:rgba(var(--acc-rgb),.75);background:rgba(var(--acc-rgb),.12)}
.st-oi{flex:0 0 40px;display:flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;color:rgb(var(--acc-rgb));
 border:1px solid rgba(var(--acc-rgb),.45);background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.24),rgba(var(--acc-rgb),.03) 70%)}
.st-oi svg{width:22px;height:22px}
.st-outils b{display:block;font:600 17.5px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.st-outils em{display:block;margin-top:2px;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--muted)}
@media(max-width:760px){.st-outils{grid-template-columns:1fr}}
@media(max-width:560px){.st .ot-pc-opts{grid-template-columns:repeat(2,minmax(0,1fr))}.st .ot-pc-opts label{min-height:96px}}
@media(prefers-reduced-motion:reduce){.st-deco::before,.st-deco .st-pt{animation:none}.st-prog,.st-pt{transition:none}}
"""


def _pt(f, r=96, cx=120, cy=122):
    """Point de l'arc pour une fraction f (0 = gauche, 1 = droite, en passant par le haut)."""
    a = math.pi * (1 - f)
    return cx + r * math.cos(a), cy - r * math.sin(a)


def _arc(f0, f1, r=96):
    (x0, y0), (x1, y1) = _pt(f0, r), _pt(f1, r)
    return f'M{x0:.2f} {y0:.2f}A{r} {r} 0 0 1 {x1:.2f} {y1:.2f}'


def jauge_svg(deco=False):
    """Jauge en demi-cercle : piste, quatre zones, graduations, arc de progression, point lumineux (tourné par stress.js)."""
    g = 0.007
    zones = ''.join(f'<path class="st-z" style="--z:{ZONES[k]}" d="{_arc(i / 4 + g, (i + 1) / 4 - g)}"/>' for i, (_, _, k) in enumerate(PALIERS))
    tk = ''
    for i in range(41):
        f = i / 40; m = i % 10 == 0
        (x0, y0), (x1, y1) = _pt(f, 108), _pt(f, 113 if m else 111)
        tk += f'<line class="st-tk{" m" if m else ""}" x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}"/>'
    prog = '' if deco else (
        '<defs><linearGradient id="st-grad" x1="24" y1="0" x2="216" y2="0" gradientUnits="userSpaceOnUse">'
        + ''.join(f'<stop offset="{o}" stop-color="rgb({ZONES[k]})"/>' for o, k in ((0, 'calme'), (.38, 'tension'), (.66, 'charge'), (1, 'forte')))
        + f'</linearGradient></defs><path class="st-prog" pathLength="1000" d="{_arc(0, 1)}"/>')
    return (f'<svg class="st-g" viewBox="0 0 240 132" aria-hidden="true" focusable="false"><path class="st-pis" d="{_arc(0, 1)}"/>{zones}<g>{tk}</g>{prog}'
            '<g class="st-pt"><circle cx="120" cy="26" r="7.5"/></g></svg>')


def titre_html(c, t):
    """Titre d'un palier : **mot** → <em>mot</em> (dégradé de la couleur de l'outil)."""
    return re.sub(r'\*\*(.+?)\*\*', r'<em>\1</em>', c.E(t))


def note_html(c):
    return ('<p class="st-note"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true" focusable="false">'
            '<circle cx="12" cy="12" r="9.5"/><path d="M12 10.8v6M12 7.4v.2"/></svg><span>' + c.E(c.o['note']) + '</span></p>')


def outils_html(c):
    o = c.o; out = ''
    for k in OUTILS:
        h = c.chemin(k) or PLAN.get(k, {}).get(c.lang)
        if not h: continue
        nom, ligne = o['outils'][k]
        out += (f'<li><a href="{h}" style="--acc-rgb:{ACC[k]}"><span class="st-oi">{c.icone(k)}</span>'
                f'<span><b>{c.E(nom)}</b><em>{c.E(ligne)}</em></span></a></li>')
    return f'<p class="ot-r-t">{c.E(o["outils_t"])}</p><ul class="st-outils">{out}</ul>' if out else ''


def resultat(c, k):
    o, E = c.o, c.E
    P = o['paliers'][k]
    leg = ''.join(f'<li style="--z:{ZONES[z]}"' + (' class="on" aria-current="true"' if z == k else '') + f'>{E(o["zones"][z])}</li>'
                  for _, _, z in PALIERS)
    dp = ' : ' if c.lang == 'fr' else ': '
    jauge = (f'<div class="st-jauge" role="img" aria-label="{E(c.cm["resultat"])}{dp}{{score}} {E(c.cm["sur"])} {{max}}, {E(P["nom"])}">'
             f'{jauge_svg()}<p class="st-val" aria-hidden="true"><b class="st-n">{{score}}</b><span>{E(c.cm["sur"])} {{max}}</span></p></div>'
             f'<ol class="st-leg" aria-hidden="true">{leg}</ol><p class="st-avant" hidden></p>')
    extra = (jauge + f'<p class="ot-r-p">{c.R(P["texte"])}</p>'
             f'<p class="ot-r-t">{E(o["conseils_t"])}</p><ul class="ot-r-l">' + ''.join(f'<li>{c.R(x)}</li>' for x in P['conseils']) + '</ul>'
             + note_html(c) + outils_html(c))
    return (f'<div class="st-r" style="--z:{ZONES[k]}">'
            + c.resultat(titre_html(c, P['titre']), '', (), SEANCES[k], o.get('pourquoi'), app_texte=o['app'], extra=extra, seances_t=o['seances_t'])
            + '</div>')


def widget(c):
    o = c.o
    html = c.parcours(o['intro_t'], o['intro_p'], o['commencer'], {k: resultat(c, k) for _, _, k in PALIERS}, o['meta'])
    deco = f'<div class="st-deco" aria-hidden="true">{jauge_svg(deco=True)}</div>'
    return '<div class="st">' + html.replace('data-ecran="intro">', 'data-ecran="intro">' + deco, 1) + '</div>'


def donnees(c):
    o = c.o
    ops = o['options']
    qs = [{'id': q, 'q': o['questions'][q], 'aide': o['aide'],
           'options': [{'t': t, 'v': (3 - i) if q in INVERSES else i} for i, t in enumerate(ops)]} for q in QUESTIONS]
    return {'parcours': {'mode': 'score', 'questions': qs, 'partage': o['partage'],
                         'paliers': [{'max': hi, 'cle': k, 'nom': o['paliers'][k]['nom']} for _, hi, k in PALIERS]},
            'stress': {'zones': [[lo, hi] for lo, hi, _ in PALIERS]},
            't': {k: o[k] for k in ('avant', 'auj', 'hier', 'jours', 'baisse', 'hausse', 'egal', 'pt', 'pts', 'voir_resultat', 'revoir')}}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
