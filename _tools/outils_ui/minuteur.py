# -*- coding: utf-8 -*-
"""Minuteur en ligne avec gong (08-12-2026) : durée au choix (5 à 60 min, ou à la minute près), gong de fin et de début
(gong, gong grave ou bol chantant de l'app), rappel toutes les 5 ou 10 min, fond sonore de l'app (boucles de
assets/outils/sons/), 10 s pour s'installer. Réglages gardés dans le navigateur ; #10 dans l'adresse règle 10 minutes.
Script : assets/outils/minuteur.js. Textes : _tools/outils/minuteur_<langue>.json (clé « outil »).

11-12 (Edouard : « des animations et petites icônes bien plus réalistes, jolies, artistiques ») :
- le cadran est un gong de bronze patiné (image rendue une fois : bord noirci martelé, gorge où court l'arc doré, biseau
  d'or poli, face tournée et martelée, couronne de pétales gravés), assets/outils/minuteur/cadran-gong-bronze-{340,680}.webp ;
  douze clous dorés marquent les heures, une perle de lumière suit le bout de l'arc ;
- quand un gong ou un bol sonne (début, rappels, fin, essai d'un son), des ondes dorées partent du centre et le gong
  frémit, à l'instant exact du son : assets/outils/minuteur/ondes-du-gong.js (lit les sons joués par MDO, ne change rien
  au minuteur) ; à la fin, les ondes entourent le gong de l'écran de fin ;
- les choix du gong et le « Silence » du fond sonore ont les images de l'app (gong sur portique p04-04, bol chantant p04-01,
  gros plan assombri du gong p04-04 pour le gong grave, plume sur un galet p06-21), en webp 1x et 2x.
Rien ne bouge en mouvement réduit ; tout s'arrête quand l'onglet est caché ou le cadran hors de l'écran."""
import math

JS = ['commun', 'minuteur', 'minuteur/ondes-du-gong']
DUREES = [5, 10, 15, 20, 30, 45, 60]
DEFAUT = 10
GONGS = ['gong', 'bol', 'gong-grave']
RAPPELS = [0, 5, 10]
FONDS = ['aucun', 'pluie', 'ocean', 'foret', 'feu', 'bols']

IMG = '/assets/outils/minuteur/'
# Images de l'app (fichier, {langue: (texte alternatif, titre)}) : chaque langue écrite pour elle-même
ICONES_GONG = {
    'gong': ('gong-sur-portique', {
        'fr': ('Gong de bronze suspendu à un portique de bois sculpté', 'Gong de bronze'),
        'en': ('Bronze gong hanging from a carved wooden stand', 'Bronze gong'),
        'es': ('Gong de bronce colgado de un soporte de madera tallada', 'Gong de bronce')}),
    'bol': ('bol-chantant-bronze', {
        'fr': ('Bol chantant en bronze ciselé, posé sur un coussin rouge avec son maillet', 'Bol chantant tibétain'),
        'en': ('Engraved bronze singing bowl on a red cushion with its mallet', 'Tibetan singing bowl'),
        'es': ('Cuenco tibetano de bronce cincelado sobre un cojín rojo, con su mazo', 'Cuenco tibetano de bronce')}),
    'gong-grave': ('gong-grave-bronze-sombre', {
        'fr': ('Grand gong de bronze sombre suspendu à un cordon rouge', 'Gong grave en bronze sombre'),
        'en': ('Large dark bronze gong hanging from a red cord', 'Deep gong in dark bronze'),
        'es': ('Gran gong de bronce oscuro colgado de un cordón rojo', 'Gong grave de bronce oscuro')}),
}
SILENCE = ('plume-sur-galet', {
    'fr': ('Plume blanche posée sur un galet moussu', 'Silence, sans fond sonore'),
    'en': ('White feather resting on a mossy pebble', 'Silence, no background sound'),
    'es': ('Pluma blanca sobre un guijarro con musgo', 'Silencio, sin sonido de fondo')})
FIN_GONG = {
    'fr': ('Gong de bronze sur son portique de bois, avec son maillet', 'Le gong de la fin de séance'),
    'en': ('Bronze gong on its wooden stand, with its mallet', 'The closing gong'),
    'es': ('Gong de bronce en su soporte de madera, con su mazo', 'El gong del final de la sesión')}

_FOND = "url(/assets/outils/minuteur/cadran-gong-bronze-680.webp)"
_SET = ("image-set(url(/assets/outils/minuteur/cadran-gong-bronze-340.webp) 1x,"
        "url(/assets/outils/minuteur/cadran-gong-bronze-680.webp) 2x)")

CSS = """
.mi{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:30px 40px;align-items:center}
.mi-g{display:flex;flex-direction:column;align-items:center;gap:18px;min-width:0}
.mi-scene{position:relative;width:min(100%,330px);aspect-ratio:1;isolation:isolate}
.mi-scene svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.mi-disque{position:absolute;inset:0;border-radius:50%;background:#2a1c0e §FOND§ center/100% 100% no-repeat;
 background-image:-webkit-§SET§;background-image:§SET§;
 box-shadow:0 30px 46px -22px rgba(0,0,0,.95),0 10px 22px -8px rgba(0,0,0,.6),0 0 70px -14px rgba(226,186,118,.34)}
.mi-disque::after{content:"";position:absolute;inset:16.5%;border-radius:50%;pointer-events:none;
 background:radial-gradient(circle at 50% 50%,rgba(10,6,3,.46),rgba(10,6,3,.22) 46%,rgba(10,6,3,0) 70%)}
.mi-fond{fill:none;stroke:rgba(9,5,2,.62);stroke-width:6.4}
.mi-arc{fill:none;stroke:url(#mi-grad);stroke-width:5.4;stroke-linecap:round;transform:rotate(-90deg);transform-origin:100px 100px;
 filter:drop-shadow(0 0 5px rgba(255,214,140,.55));transition:stroke-dashoffset .25s linear}
.mi-arc2{fill:none;stroke:rgba(255,248,226,.62);stroke-width:.9;stroke-linecap:round;transform:rotate(-90deg);transform-origin:100px 100px;
 transition:stroke-dashoffset .25s linear}
.mi-clous .o{fill:rgba(12,7,2,.55)}.mi-clous .c{fill:url(#mi-clou)}
.mi-perle .h{fill:url(#mi-lueur)}.mi-perle .c{fill:#FFF6DC}
.mi[data-etat=repos] .mi-perle{opacity:.7}
.mi[data-etat=cours] .mi-perle .h{animation:mi-pouls 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes mi-pouls{0%,100%{transform:scale(.8);opacity:.75}50%{transform:scale(1.22);opacity:1}}
.mi-halo{position:absolute;inset:17%;border-radius:50%;pointer-events:none;transition:transform 1.2s ease,opacity 1.2s;
 background:radial-gradient(circle at 50% 42%,rgba(255,216,150,.20),rgba(226,186,118,.07) 55%,rgba(10,10,20,0) 72%)}
.mi[data-etat=cours] .mi-halo{animation:mi-respire 8s ease-in-out infinite}
@keyframes mi-respire{0%,100%{transform:scale(.92);opacity:.75}50%{transform:scale(1.05);opacity:1}}
.mi-ondes{position:absolute;inset:0;border-radius:50%;pointer-events:none;z-index:2}
.mi-ondes i{position:absolute;inset:0;border-radius:50%;opacity:0;transform:scale(.08);will-change:transform,opacity;
 background:radial-gradient(closest-side,rgba(255,222,160,0) 74%,rgba(20,10,0,.16) 84%,rgba(255,222,160,.18) 89%,rgba(255,236,196,.85) 95.5%,rgba(255,222,160,0) 100%);
 box-shadow:0 0 22px 2px rgba(243,206,140,.28);animation:mi-onde var(--d,5s) cubic-bezier(.14,.62,.3,1) var(--r,0s) forwards}
@keyframes mi-onde{0%{opacity:0;transform:scale(.08)}6%{opacity:var(--o,.8)}55%{opacity:calc(var(--o,.8)*.42)}100%{opacity:0;transform:scale(var(--s,1.2))}}
.mi-ondes b{position:absolute;inset:8%;border-radius:50%;opacity:0;will-change:transform,opacity;
 background:radial-gradient(circle,rgba(255,226,168,.34),rgba(255,214,140,.12) 46%,rgba(255,214,140,0) 68%);animation:mi-eclat 3s ease-out forwards}
@keyframes mi-eclat{0%{opacity:0;transform:scale(.7)}12%{opacity:1}100%{opacity:0;transform:scale(1.08)}}
.mi-scene.mi-vibre{animation:mi-vibre 1.5s ease-out}.mi-scene.mi-vibre2{animation:mi-vibre 2.1s ease-out}
@keyframes mi-vibre{0%{transform:scale(1)}7%{transform:scale(1.007)}15%{transform:scale(.996)}24%{transform:scale(1.004)}
 34%{transform:scale(.998)}46%{transform:scale(1.002)}62%{transform:scale(.9995)}100%{transform:scale(1)}}
.mi.mi-hors .mi-halo,.mi.mi-hors .mi-perle .h,.mi.mi-hors .mi-scene .mi-ondes *{animation-play-state:paused}
.mi-centre{position:absolute;inset:0;z-index:3;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:6px}
.mi-temps{font:500 clamp(54px,9vw,76px)/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:tabular-nums;letter-spacing:.01em;
 text-shadow:0 2px 2px rgba(12,6,0,.7),0 0 26px rgba(255,214,140,.28)}
.mi-etat{font:600 12px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#F3D9A4;min-height:15px;
 text-shadow:0 1px 2px rgba(12,6,0,.85)}
.mi-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.mi-cmd .ot-btn{min-width:170px}
.mi-r{display:grid;gap:18px;min-width:0}
.mi-r fieldset{border:0;margin:0;padding:0;min-width:0}
.mi-r legend{padding:0;margin:0 0 9px}
.mi-r fieldset[disabled]{opacity:.45}
.mi-libre{display:inline-flex;align-items:center;gap:4px;margin-left:2px;border:1px solid rgba(255,255,255,.16);border-radius:99px;padding:2px}
.mi-libre button{width:38px;height:38px;border:0;border-radius:50%;color:#F3D9A4;font-size:20px;line-height:1;cursor:pointer;
 background:radial-gradient(circle at 40% 30%,rgba(255,236,196,.16),rgba(212,175,106,.05) 58%,rgba(0,0,0,.14));
 box-shadow:inset 0 0 0 1px rgba(212,175,106,.34),inset 0 1px 1px rgba(255,240,206,.18),inset 0 -2px 3px rgba(0,0,0,.35)}
.mi-libre button:hover{color:#fff7e8;background:radial-gradient(circle at 40% 30%,rgba(255,236,196,.28),rgba(212,175,106,.14) 58%,rgba(0,0,0,.1))}
.mi-libre output{min-width:64px;text-align:center;font:600 14.5px/1 'Avenir Next',sans-serif;color:#fff7e8;font-variant-numeric:tabular-nums}
.mi-gong label,.mi-fonds label{padding-left:6px}
.mi-gong label img,.mi-fonds label img{width:30px;height:30px;margin:0;border:0;flex:none}
.mi-gong label img,.mi-fonds label img.mi-ic{object-fit:contain;filter:drop-shadow(0 2px 3px rgba(0,0,0,.6))}
.mi-fonds label img:not(.mi-ic){border-radius:50%;object-fit:cover}
.mi-gong input:checked+label img,.mi-fonds input:checked+label img.mi-ic{filter:drop-shadow(0 2px 3px rgba(0,0,0,.6)) drop-shadow(0 0 6px rgba(243,217,164,.45))}
.mi-vol{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:13.5px;color:var(--muted)}
.mi-vol .ot-range{flex:1;max-width:220px}
.mi-opts{display:flex;flex-wrap:wrap;gap:4px 16px}
.mi-fin{grid-column:1/-1;text-align:center;padding:8px 0 0}
.mi-fin-gong{position:relative;display:block;width:64px;height:64px;margin:0 auto 12px}
.mi-fin-gong img{position:relative;z-index:1;display:block;width:64px;height:64px;margin:0;border:0;filter:drop-shadow(0 4px 8px rgba(0,0,0,.6))}
.mi-fin-gong .mi-ondes{inset:-20%;z-index:0}
.mi-fin .ot-h{font-size:clamp(28px,3.4vw,36px)}
.mi-stats{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.mi-stats li{font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(212,175,106,.42);background:rgba(212,175,106,.08);border-radius:99px;padding:8px 13px;font-variant-numeric:tabular-nums}
.mi-fin .ot-r-app{max-width:640px;margin:16px auto 0;text-align:left}
.mi[data-etat=fin] .mi-r,.mi[data-etat=fin] .mi-g{display:none}
@media(max-width:820px){.mi{grid-template-columns:1fr;gap:24px}.mi-scene{width:min(78vw,300px)}}
@media(prefers-reduced-motion:reduce){.mi[data-etat=cours] .mi-halo,.mi[data-etat=cours] .mi-perle .h{animation:none}.mi-arc,.mi-arc2{transition:none}
 .mi-ondes{display:none}.mi-scene.mi-vibre,.mi-scene.mi-vibre2{animation:none}}
""".replace('§FOND§', _FOND).replace('§SET§', _SET)


def clous():
    """Douze clous dorés aux heures (dans les creux de la couronne de pétales gravés du cadran), avec leur ombre."""
    out = []
    for i in range(12):
        a = math.radians(i * 30)
        x, y = 100 + 79.6 * math.sin(a), 100 - 79.6 * math.cos(a)
        r = 2.25 if i == 0 else 1.85
        out.append(f'<circle class="o" cx="{x + .45:.2f}" cy="{y + .7:.2f}" r="{r + .35:.2f}"/><circle class="c" cx="{x:.2f}" cy="{y:.2f}" r="{r}"/>')
    return ''.join(out)


def _img(c, nom, t, alt, titre, cls=''):
    E = c.E; b = IMG + nom
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{b}-{t}.webp" srcset="{b}-{t}.webp 1x, {b}-{2 * t}.webp 2x" '
            f'width="{t}" height="{t}" alt="{E(alt)}" title="{E(titre)}" loading="lazy" decoding="async" data-nosm>')


def widget(c):
    o, E, lg = c.o, c.E, c.lang
    radios = lambda nom, vals, lab, sel, txt: ''.join(
        f'<input type="radio" name="mi-{nom}" id="mi-{nom}-{v}" value="{v}"' + (' checked' if v == sel else '')
        + f'><label for="mi-{nom}-{v}">{txt(v)}</label>' for v in vals)
    gong = lambda v: _img(c, ICONES_GONG[v][0], 30, *ICONES_GONG[v][1][lg]) + E(o['gongs'][v])
    fonds = ''.join(
        f'<input type="radio" name="mi-fond" id="mi-fond-{k}" value="{k}"' + (' checked' if k == 'aucun' else '') + f'><label for="mi-fond-{k}">'
        + (_img(c, SILENCE[0], 30, *SILENCE[1][lg], cls='mi-ic') if k == 'aucun' else c.icone_son(k, o['fonds'][k], 30))
        + f'{E(o["fonds"][k])}</label>' for k in FONDS)
    return (
        f'<div class="mi" data-etat="repos">'
        f'<div class="mi-g"><div class="mi-scene"><span class="mi-disque" aria-hidden="true"></span><span class="mi-halo"></span>'
        '<svg viewBox="0 0 200 200" aria-hidden="true" focusable="false"><defs>'
        '<linearGradient id="mi-grad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0C8"/><stop offset=".42" stop-color="#EBC983"/>'
        '<stop offset="1" stop-color="#A97E3A"/></linearGradient>'
        '<radialGradient id="mi-clou" cx=".36" cy=".3" r=".78"><stop offset="0" stop-color="#FFF7DE"/><stop offset=".32" stop-color="#EBC882"/>'
        '<stop offset=".78" stop-color="#8E6528"/><stop offset="1" stop-color="#4A3112"/></radialGradient>'
        '<radialGradient id="mi-lueur"><stop offset="0" stop-color="#FFE9B8" stop-opacity=".95"/><stop offset=".35" stop-color="#F5D08E" stop-opacity=".45"/>'
        '<stop offset="1" stop-color="#F5D08E" stop-opacity="0"/></radialGradient></defs>'
        f'<circle class="mi-fond" cx="100" cy="100" r="91"/><g class="mi-clous">{clous()}</g>'
        '<circle class="mi-arc" cx="100" cy="100" r="91" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="0"/>'
        '<circle class="mi-arc2" cx="100" cy="100" r="92.1" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="0"/>'
        '<g class="mi-perle"><circle class="h" cx="100" cy="9" r="8.5"/><circle class="c" cx="100" cy="9" r="2.3"/></g></svg>'
        '<span class="mi-ondes" aria-hidden="true"></span>'
        f'<div class="mi-centre"><span class="mi-temps" aria-hidden="true">{DEFAUT}:00</span><span class="mi-etat">{E(o["pret"])}</span></div></div>'
        f'<div class="mi-cmd"><button type="button" class="ot-btn mi-go">{E(o["demarrer"])}</button>'
        f'<button type="button" class="ot-btn2 mi-stop" hidden>{E(o["arreter"])}</button></div>'
        '<span class="ot-sr mi-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        f'<div class="mi-r">'
        f'<fieldset class="mi-f-duree"><legend class="ot-k">{E(o["duree"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('duree', DUREES, o['duree'], DEFAUT, lambda v: f'{v} {E(o["min"])}')
        + f'<span class="mi-libre"><button type="button" class="mi-moins" aria-label="{E(o["moins"])}">−</button>'
        f'<output class="mi-val" aria-live="polite">{DEFAUT} {E(o["min"])}</output>'
        f'<button type="button" class="mi-plus" aria-label="{E(o["plus"])}">+</button></span></div></fieldset>'
        f'<fieldset class="mi-f-gong"><legend class="ot-k">{E(o["gong"])}</legend><div class="ot-seg mi-gong">'
        + radios('gong', GONGS, o['gong'], GONGS[0], gong) + '</div></fieldset>'
        f'<fieldset class="mi-f-rappel"><legend class="ot-k">{E(o["rappel"])}</legend><div class="ot-seg">'
        + radios('rappel', RAPPELS, o['rappel'], 0, lambda v: E(o['rappels'][str(v)])) + '</div></fieldset>'
        f'<fieldset class="mi-f-fond"><legend class="ot-k">{E(o["fond"])}</legend><div class="ot-seg mi-fonds">{fonds}</div>'
        f'<label class="mi-vol" hidden><span>{E(o["volume"])}</span><input class="ot-range mi-volr" type="range" min="0" max="100" value="55" style="--v:55%"></label></fieldset>'
        f'<div class="mi-opts"><button type="button" class="ot-switch mi-debut" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["gong_debut"])}</button>'
        f'<button type="button" class="ot-switch mi-prep" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["preparation"])}</button></div>'
        '</div>'
        f'<div class="mi-fin" tabindex="-1" hidden><span class="mi-fin-gong" aria-hidden="true">{_img(c, "gong-sur-portique", 64, *FIN_GONG[lg])}'
        '<span class="mi-ondes"></span></span>'
        f'<p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h">{E(o["fin_t"])}</p>'
        '<ul class="mi-stats"><li class="mi-s1"></li><li class="mi-s2"></li></ul>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><div class="mi-cmd"><button type="button" class="ot-btn2 mi-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button></div>'
        + c.bloc_app(o['fin_app'], 'fin') + '</div></div>')


def donnees(c):
    o = c.o
    return {'minuteur': {'durees': DUREES, 'defaut': DEFAUT, 'gongs': GONGS, 'fonds': FONDS[1:], 'prep': 10},
            't': {k: o[k] for k in ('pret', 'prepare', 'medite', 'pause', 'demarrer', 'reprendre', 'pauser', 'min', 'fin_t',
                                    'stats_seances', 'stats_minutes', 'dire_debut', 'dire_fin', 'dire_pause')}}
