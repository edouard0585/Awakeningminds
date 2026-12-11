# -*- coding: utf-8 -*-
"""Relaxation musculaire progressive (méthode Jacobson), 11-12-2026 : le début de la séance « Astral · La Corde » de l'app
(cons03, 4 à 5 min selon la langue), lue par le lecteur guidé commun (bodyscan.py + guide-audio.js).
Pour chaque zone : la voix fait contracter légèrement, tenir, puis relâcher. La zone se serre et rougeoie pendant la
contraction (jauge de tension qui monte jusqu'à la bande « légère », secondes comptées), puis s'adoucit et s'élargit au
relâchement ; les zones déjà relâchées gardent une lueur chaude.
Scripts : assets/outils/guide-audio.js (commun) puis assets/outils/jacobson.js (phases, jauge, secondes).
Narration (CDN) : <AUDIO>/<langue>/jacobson.mp3 ; découpage copié dans assets/outils/jacobson/carte-<langue>.json
(chaque ligne : début, fin, texte, groupe, phase). Textes : _tools/outils/jacobson_<langue>.json (clé « outil »)."""
import bodyscan as ga

JS = ['commun', 'guide-audio', 'jacobson']
CHAP = ['installation', 'souffle', 'pieds', 'jambes', 'ventre', 'mains', 'bras', 'machoire', 'front', 'bilan']
GROUPES = {'corps': ga.TOUT, 'souffle': ['poitrine', 'ventre'], 'pieds': ['piedG', 'piedD'], 'jambes': ['jambeG', 'jambeD'],
           'ventre': ['ventre', 'bassin'], 'mains': ['mainG', 'mainD'], 'bras': ['brasG', 'brasD', 'epaules'], 'machoire': ['visage'],
           'front': ['front'], 'visage': ['front', 'yeux', 'visage']}
CLIC = {'piedG': 'pieds', 'piedD': 'pieds', 'jambeG': 'jambes', 'jambeD': 'jambes', 'ventre': 'ventre', 'bassin': 'ventre', 'mainG': 'mains',
        'mainD': 'mains', 'brasG': 'bras', 'brasD': 'bras', 'epaules': 'bras', 'visage': 'machoire', 'gorge': 'machoire', 'front': 'front',
        'crane': 'front', 'yeux': 'front', 'poitrine': 'souffle'}


def cle_chap(x):
    g, p = x[3], x[4]
    return p if p in ('installation', 'souffle', 'bilan') else g


def chapitres(C):
    out, vu = [], set()
    for x in C['carte']:
        k = cle_chap(x)
        if k not in vu:
            vu.add(k); out.append([0 if not out else round(max(0, x[0] - 0.3), 2), k])
    return out


def contractions(C):
    """Pour chaque groupe : [fin de la consigne « contracte », début de « relâche »] (les secondes de la contraction)."""
    out, L = {}, C['carte']
    for i, x in enumerate(L):
        if x[4] == 'tension':
            r = next((y for y in L[i + 1:] if y[3] == x[3] and y[4] == 'relache'), None)
            if r: out[x[3]] = [x[1], r[0], x[0]]
    return out


JC_DEFS = ('<radialGradient id="jc-feu"><stop offset="0" stop-color="#FFE0C2" stop-opacity=".95"/><stop offset=".4" stop-color="#FF8A5C" stop-opacity=".62"/>'
           '<stop offset="1" stop-color="#E0523A" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="jc-doux"><stop offset="0" stop-color="#FFF3E2" stop-opacity=".9"/><stop offset=".5" stop-color="#F6C39A" stop-opacity=".42"/>'
           '<stop offset="1" stop-color="#E6AA78" stop-opacity="0"/></radialGradient>')


def colonne(o, E):
    return (f'<div class="jc-ph" aria-hidden="true"><p class="jc-mot">{E(o["phases"]["repos"])}</p>'
            f'<div class="jc-jauge"><div class="jc-tube"><i></i></div><span class="jc-leg"><span>{E(o["legere"])}</span></span></div>'
            f'<p class="jc-lab">{E(o["jauge"])}</p><p class="jc-sec"></p></div>')


CSS = ga.GA_CSS + """
.ga-jacobson .ga-scene{gap:18px}
.ga-jacobson .ga-zt.vu{fill:#F6C39A;fill-opacity:.075}
.ga-jacobson .ga-zt.on{fill:#F3D9A4;fill-opacity:.15}
.ga-jacobson .ga-g.on{transform:scale(1)}
.ga-jacobson[data-ph=tension] .ga-zt.on,.ga-jacobson[data-ph=maintien] .ga-zt.on{fill:#FF8A5C;fill-opacity:.3}
.ga-jacobson[data-ph=tension] .ga-g.on,.ga-jacobson[data-ph=maintien] .ga-g.on{fill:url(#jc-feu);transform:scale(.72)}
.ga-jacobson[data-ph=maintien] .ga-g.on{animation:jc-serre 1.3s ease-in-out infinite}
.ga-jacobson[data-ph=relache] .ga-zt.on{fill:#F6C39A;fill-opacity:.2}
.ga-jacobson[data-ph=relache] .ga-g.on{fill:url(#jc-doux);transform:scale(1.32);transition:opacity 1.1s ease,transform 2.6s cubic-bezier(.2,.8,.25,1)}
.ga-jacobson[data-ph=ressens] .ga-g.on{fill:url(#jc-doux);transform:scale(1.12)}
.ga-jacobson[data-ph=ressens] .ga-zt.on{fill:#F6C39A;fill-opacity:.14}
.ga-jacobson[data-ph=souffle] .ga-g.on{animation:jc-souffle 7s ease-in-out infinite}
.ga-jacobson[data-ph=bilan] .ga-zt{fill:#F6C39A;fill-opacity:.07}
.ga-jacobson.ga-tout .ga-zt{fill:#F6C39A}
.ga-jacobson[data-ph=bilan] .ga-zt.on{fill-opacity:.17}
.ga-jacobson[data-ph=bilan] .ga-g.on{fill:url(#jc-doux)}
.ga-jacobson[data-etat=pause] .ga-g.on{animation-play-state:paused}
@keyframes jc-serre{50%{transform:scale(.64)}}
@keyframes jc-souffle{0%,100%{transform:scale(.86)}45%{transform:scale(1.14)}}
.jc-ph{flex:none;display:flex;flex-direction:column;align-items:center;gap:10px;width:104px;text-align:center}
.jc-mot{display:flex;align-items:flex-end;justify-content:center;min-height:2.5em;margin:0;font:600 21px/1.12 'Cormorant Garamond',Georgia,serif;color:#fff7e8;
 text-wrap:balance;transition:color .6s}
.jc-mot.neuf{animation:ga-in .7s ease both}
.jc-jauge{position:relative;width:22px;height:clamp(150px,30vh,210px)}
.jc-tube{position:absolute;inset:0;border-radius:99px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.04);overflow:hidden}
.jc-tube i{position:absolute;inset:0;border-radius:inherit;transform-origin:50% 100%;transform:scaleY(0);
 background:linear-gradient(0deg,#E0523A,#FF8A5C 55%,#FFC9A0);transition:transform 1.6s cubic-bezier(.3,.7,.3,1),background .8s}
.jc-leg{position:absolute;left:-7px;width:36px;bottom:45%;height:0;border-top:1px dashed rgba(255,247,232,.62)}
.jc-leg span{position:absolute;left:calc(100% + 5px);top:-.64em;font:italic 500 14.5px/1.2 'Cormorant Garamond',Georgia,serif;color:var(--muted);white-space:nowrap}
.jc-lab{margin:0;font:600 10.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--dim)}
.jc-sec{min-height:1.2em;margin:0;font:600 26px/1 'Cormorant Garamond',Georgia,serif;color:#FFB48A;font-variant-numeric:tabular-nums;transition:opacity .5s}
.ga-jacobson[data-ph=tension] .jc-tube i,.ga-jacobson[data-ph=maintien] .jc-tube i{transform:scaleY(.45)}
.ga-jacobson[data-ph=relache] .jc-tube i{transform:scaleY(0);transition-duration:2.5s;background:linear-gradient(0deg,#E6AA78,#F6C39A)}
.ga-jacobson[data-ph=tension] .jc-mot,.ga-jacobson[data-ph=maintien] .jc-mot{color:#FFB48A}
.ga-jacobson[data-ph=relache] .jc-mot,.ga-jacobson[data-ph=ressens] .jc-mot{color:#F6D2AE}
@media(max-width:420px){.jc-ph{width:84px;gap:8px}.jc-mot{font-size:18.5px}.ga-jacobson .ga-scene{gap:10px}.jc-jauge{width:18px}.jc-leg span{font-size:13.5px}}
@media(prefers-reduced-motion:reduce){.ga-jacobson .ga-g.on{animation:none!important}.jc-tube i{transition:none!important}.jc-mot.neuf{animation:none!important}}
"""
# la bande « légère » : un repère en pointillés à 45 % (la contraction reste douce, jamais à fond)


def widget(c):
    C = ga.carte('jacobson', c.lang)
    return ga.lecteur(c, 'jacobson', chapitres(C), C['duree'], scene_plus=colonne(c.o, c.E), defs=JC_DEFS)


def donnees(c):
    C = ga.carte('jacobson', c.lang)
    chap = chapitres(C)
    debut = {k: t for t, k in chap}
    cible = {z: debut[k] for z, k in CLIC.items() if k in debut}
    D = ga.donnees_lecteur(c, 'jacobson', C, chap, GROUPES, cible, plus_t=('sec',))
    D['jc'] = {'phases': c.o['phases'], 'tenues': contractions(C)}
    return D


def ld(c):
    return ga.audio_ld(c, 'jacobson', ga.carte('jacobson', c.lang)['duree'])
