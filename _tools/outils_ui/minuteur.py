# -*- coding: utf-8 -*-
"""Minuteur en ligne avec gong (08-12-2026) : durée au choix (5 à 60 min, ou à la minute près), gong de fin et de début
(gong, gong grave ou bol chantant de l'app), rappel toutes les 5 ou 10 min, fond sonore de l'app (boucles de
assets/outils/sons/), 10 s pour s'installer. Réglages gardés dans le navigateur ; #10 dans l'adresse règle 10 minutes.
Script : assets/outils/minuteur.js. Textes : _tools/outils/minuteur_<langue>.json (clé « outil »)."""
import math

JS = ['commun', 'minuteur']
DUREES = [5, 10, 15, 20, 30, 45, 60]
DEFAUT = 10
GONGS = ['gong', 'bol', 'gong-grave']
RAPPELS = [0, 5, 10]
FONDS = ['aucun', 'pluie', 'ocean', 'foret', 'feu', 'bols']

CSS = """
.mi{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:30px 40px;align-items:center}
.mi-g{display:flex;flex-direction:column;align-items:center;gap:18px;min-width:0}
.mi-scene{position:relative;width:min(100%,330px);aspect-ratio:1}
.mi-scene svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.mi-fond{fill:none;stroke:rgba(255,255,255,.08);stroke-width:7}
.mi-arc{fill:none;stroke:url(#mi-grad);stroke-width:7;stroke-linecap:round;transform:rotate(-90deg);transform-origin:100px 100px;
 filter:drop-shadow(0 0 6px rgba(243,217,164,.55));transition:stroke-dashoffset .25s linear}
.mi-tk{stroke:rgba(255,255,255,.22);stroke-width:1;stroke-linecap:round}.mi-tk.m{stroke:rgba(243,217,164,.55);stroke-width:1.6}
.mi-halo{position:absolute;inset:16%;border-radius:50%;background:radial-gradient(circle at 50% 40%,rgba(243,217,164,.20),rgba(212,175,106,.06) 55%,rgba(10,10,20,0) 72%);transition:transform 1.2s ease,opacity 1.2s}
.mi[data-etat=cours] .mi-halo{animation:mi-respire 8s ease-in-out infinite}
@keyframes mi-respire{0%,100%{transform:scale(.92);opacity:.75}50%{transform:scale(1.05);opacity:1}}
.mi-centre{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:6px}
.mi-temps{font:500 clamp(54px,9vw,76px)/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:tabular-nums;letter-spacing:.01em}
.mi-etat{font:600 12px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:var(--gold);min-height:15px}
.mi-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.mi-cmd .ot-btn{min-width:170px}
.mi-r{display:grid;gap:18px;min-width:0}
.mi-r fieldset{border:0;margin:0;padding:0;min-width:0}
.mi-r legend{padding:0;margin:0 0 9px}
.mi-r fieldset[disabled]{opacity:.45}
.mi-libre{display:inline-flex;align-items:center;gap:4px;margin-left:2px;border:1px solid rgba(255,255,255,.16);border-radius:99px;padding:2px}
.mi-libre button{width:38px;height:38px;border:0;border-radius:50%;background:none;color:var(--ink);font-size:20px;line-height:1;cursor:pointer}
.mi-libre button:hover{background:rgba(212,175,106,.14);color:#fff7e8}
.mi-libre output{min-width:64px;text-align:center;font:600 14.5px/1 'Avenir Next',sans-serif;color:#fff7e8;font-variant-numeric:tabular-nums}
.mi-gong label::before{content:"";width:0;height:0;border-left:7px solid currentColor;border-top:4.5px solid transparent;border-bottom:4.5px solid transparent;opacity:.7}
.mi-fonds label{padding-left:6px}
.mi-fonds label img{width:30px;height:30px;margin:0;border:0;border-radius:50%;object-fit:cover}
.mi-fonds label .no{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;border:1px dashed rgba(255,255,255,.3);font-size:13px}
.mi-vol{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:13.5px;color:var(--muted)}
.mi-vol .ot-range{flex:1;max-width:220px}
.mi-opts{display:flex;flex-wrap:wrap;gap:4px 16px}
.mi-fin{grid-column:1/-1;text-align:center;padding:8px 0 0}
.mi-fin .ot-h{font-size:clamp(28px,3.4vw,36px)}
.mi-stats{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.mi-stats li{font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(212,175,106,.42);background:rgba(212,175,106,.08);border-radius:99px;padding:8px 13px;font-variant-numeric:tabular-nums}
.mi-fin .ot-r-app{max-width:640px;margin:16px auto 0;text-align:left}
.mi[data-etat=fin] .mi-r,.mi[data-etat=fin] .mi-g{display:none}
@media(max-width:820px){.mi{grid-template-columns:1fr;gap:24px}.mi-scene{width:min(78vw,300px)}}
@media(prefers-reduced-motion:reduce){.mi[data-etat=cours] .mi-halo{animation:none}.mi-arc{transition:none}}
"""


def graduations():
    out = []
    for i in range(60):
        a = i * 6 * math.pi / 180
        m = i % 5 == 0
        r1, r2 = (78, 84) if m else (80, 83)
        out.append(f'<line class="mi-tk{" m" if m else ""}" x1="{100 + r1 * math.sin(a):.2f}" y1="{100 - r1 * math.cos(a):.2f}" '
                   f'x2="{100 + r2 * math.sin(a):.2f}" y2="{100 - r2 * math.cos(a):.2f}"/>')
    return ''.join(out)


def widget(c):
    o, E = c.o, c.E
    radios = lambda nom, vals, lab, sel, txt: ''.join(
        f'<input type="radio" name="mi-{nom}" id="mi-{nom}-{v}" value="{v}"' + (' checked' if v == sel else '')
        + f'><label for="mi-{nom}-{v}">{txt(v)}</label>' for v in vals)
    fonds = ''.join(
        f'<input type="radio" name="mi-fond" id="mi-fond-{k}" value="{k}"' + (' checked' if k == 'aucun' else '') + f'><label for="mi-fond-{k}">'
        + ('<span class="no" aria-hidden="true">✕</span>' if k == 'aucun' else c.icone_son(k, o['fonds'][k], 30))
        + f'{E(o["fonds"][k])}</label>' for k in FONDS)
    return (
        f'<div class="mi" data-etat="repos">'
        f'<div class="mi-g"><div class="mi-scene"><span class="mi-halo"></span>'
        '<svg viewBox="0 0 200 200" aria-hidden="true" focusable="false"><defs><linearGradient id="mi-grad" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#F3D9A4"/><stop offset="1" stop-color="#b8934f"/></linearGradient></defs>'
        f'<g>{graduations()}</g><circle class="mi-fond" cx="100" cy="100" r="91"/>'
        '<circle class="mi-arc" cx="100" cy="100" r="91" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="0"/></svg>'
        f'<div class="mi-centre"><span class="mi-temps" aria-hidden="true">{DEFAUT}:00</span><span class="mi-etat">{E(o["pret"])}</span></div></div>'
        f'<div class="mi-cmd"><button type="button" class="ot-btn mi-go">{E(o["demarrer"])}</button>'
        f'<button type="button" class="ot-btn2 mi-stop" hidden>{E(o["arreter"])}</button></div>'
        '<span class="ot-sr mi-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        f'<div class="mi-r">'
        f'<fieldset class="mi-f-duree"><legend class="ot-k">{E(o["duree"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('duree', DUREES, o['duree'], DEFAUT, lambda v: f'{v} {E(o["min"])}')
        + f'<span class="mi-libre"><button type="button" class="mi-moins" aria-label="{E(o["moins"])}">−</button>'
        f'<output class="mi-val" aria-live="polite">{DEFAUT} {E(o["min"])}</output>'
        f'<button type="button" class="mi-plus" aria-label="{E(o["plus"])}">+</button></span></div></fieldset>'
        f'<fieldset class="mi-f-gong"><legend class="ot-k">{E(o["gong"])}</legend><div class="ot-seg mi-gong">'
        + radios('gong', GONGS, o['gong'], GONGS[0], lambda v: E(o['gongs'][v])) + '</div></fieldset>'
        f'<fieldset class="mi-f-rappel"><legend class="ot-k">{E(o["rappel"])}</legend><div class="ot-seg">'
        + radios('rappel', RAPPELS, o['rappel'], 0, lambda v: E(o['rappels'][str(v)])) + '</div></fieldset>'
        f'<fieldset class="mi-f-fond"><legend class="ot-k">{E(o["fond"])}</legend><div class="ot-seg mi-fonds">{fonds}</div>'
        f'<label class="mi-vol" hidden><span>{E(o["volume"])}</span><input class="ot-range mi-volr" type="range" min="0" max="100" value="55" style="--v:55%"></label></fieldset>'
        f'<div class="mi-opts"><button type="button" class="ot-switch mi-debut" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["gong_debut"])}</button>'
        f'<button type="button" class="ot-switch mi-prep" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["preparation"])}</button></div>'
        '</div>'
        f'<div class="mi-fin" tabindex="-1" hidden><p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h">{E(o["fin_t"])}</p>'
        '<ul class="mi-stats"><li class="mi-s1"></li><li class="mi-s2"></li></ul>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><div class="mi-cmd"><button type="button" class="ot-btn2 mi-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button></div>'
        + c.bloc_app(o['fin_app'], 'fin') + '</div></div>')


def donnees(c):
    o = c.o
    return {'minuteur': {'durees': DUREES, 'defaut': DEFAUT, 'gongs': GONGS, 'fonds': FONDS[1:], 'prep': 10},
            't': {k: o[k] for k in ('pret', 'prepare', 'medite', 'pause', 'demarrer', 'reprendre', 'pauser', 'min', 'fin_t',
                                    'stats_seances', 'stats_minutes', 'dire_debut', 'dire_fin', 'dire_pause')}}
