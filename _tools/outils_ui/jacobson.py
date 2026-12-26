# -*- coding: utf-8 -*-
"""Relaxation musculaire progressive (méthode Jacobson), 11-12-2026 : le début de la séance « Astral · La Corde » de l'app
(cons03, 4 à 5 min selon la langue), lue par le lecteur guidé commun (bodyscan.py + guide-audio.js).
Pour chaque zone : la voix fait contracter légèrement, tenir, puis relâcher. La zone se serre et rougeoie pendant la
contraction (jauge de tension qui monte jusqu'à la bande « légère », secondes comptées), puis s'adoucit et s'élargit au
relâchement ; les zones déjà relâchées gardent une lueur chaude.
Scripts : assets/outils/guide-audio.js (commun) puis assets/outils/jacobson.js (phases, jauge, secondes).
Narration (CDN) : <AUDIO>/<langue>/jacobson.mp3 ; découpage copié dans assets/outils/jacobson/carte-<langue>.json
(chaque ligne : début, fin, texte, groupe, phase). Textes : _tools/outils/jacobson_<langue>.json (clé « outil »).

11-12-2026 (« bien plus joli, coloré, réaliste ») : même corps peint que le body scan ; pendant la contraction la zone
rougeoie comme une braise et des anneaux se resserrent sur elle ; au relâchement, des ondes dorées s'élargissent ; la jauge
est un thermomètre de verre (bulbe, reflet, ménisque lumineux) ; chapitres illustrés par les images de l'app
(assets/outils/jacobson/<nom>-30|60.webp).

11-12-2026 au soir (« un corps plus grand ») : mise en page commune de bodyscan.py ; la colonne du corps inclut la jauge
(--scw), la jauge grandit avec le corps (34 % de --h) ; sur téléphone la hauteur du corps est aussi bornée par la largeur pour
que corps et jauge tiennent côte à côte jusqu'à 320 px ; jusqu'à 600 px de large, même règle que bodyscan.py
(bouton de lancement, jauge, sous-titre et boutons de lecture à l'écran ; --hx sans le nom de zone). Barres de Safari
déployées : boutons collés au bas de l'écran comme dans bodyscan.py ; la jauge est à côté du corps, hors de la rangée collante.

12-12-2026 : « Me le rappeler chaque jour » en fin de séance vient du lecteur commun (bodyscan.py, assets/outils/rappel.js).
« Écran sombre pendant la séance » aussi (assets/outils/bodyscan/sombre.js, lecteur commun)."""
import bodyscan as ga

SEANCES_THEME = ['calm', 'qigong', 'appren01', '4minut05', 'cons03']   # 18-12 : la détente du corps (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'rappel', 'guide-audio', 'jacobson', 'bodyscan/veille', 'bodyscan/sombre']
# les étapes de la séance, illustrées par les images de l'app (textes alternatifs : ga.ALTS)
IMAGES = {'installation': 'meditant-assis', 'souffle': 'souffle-expire', 'pieds': 'empreintes-de-pas', 'jambes': 'homme-qui-marche',
          'ventre': 'main-sur-le-ventre', 'mains': 'mains-au-repos', 'bras': 'etirement-du-cote', 'machoire': 'visage-serein',
          'front': 'front-pose-au-sol', 'bilan': 'meditant-aureole'}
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


JC_DEFS = ('<radialGradient id="jc-feu"><stop offset="0" stop-color="#FFF0D8" stop-opacity=".98"/><stop offset=".24" stop-color="#FFB27E" stop-opacity=".8"/>'
           '<stop offset=".55" stop-color="#F0603E" stop-opacity=".42"/><stop offset="1" stop-color="#B8304A" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="jc-doux"><stop offset="0" stop-color="#FFF8EA" stop-opacity=".92"/><stop offset=".4" stop-color="#FFE0A8" stop-opacity=".5"/>'
           '<stop offset=".75" stop-color="#F2B98C" stop-opacity=".16"/><stop offset="1" stop-color="#C9A0FF" stop-opacity="0"/></radialGradient>'
           '<radialGradient id="jc-braise" r=".62"><stop offset="0" stop-color="#FFB27E" stop-opacity=".62"/><stop offset=".55" stop-color="#E8603F" stop-opacity=".36"/>'
           '<stop offset="1" stop-color="#9E2E3A" stop-opacity=".2"/></radialGradient>')


def lueur(k, cx, cy, rx, ry):
    """Lueur d'une zone : un cœur (braise ou or selon la phase) et deux anneaux (qui se resserrent ou s'élargissent)."""
    e = f'cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"'
    return f'<g class="ga-g" data-g="{k}"><ellipse class="jc-c" {e}/><ellipse class="jc-o" {e}/><ellipse class="jc-o jc-o2" {e}/></g>'


def colonne(o, E):
    return (f'<div class="jc-ph" aria-hidden="true"><p class="jc-mot">{E(o["phases"]["repos"])}</p>'
            f'<div class="jc-jauge"><div class="jc-tube"><i></i></div><b class="jc-niv"></b><span class="jc-leg"><span>{E(o["legere"])}</span></span></div>'
            f'<p class="jc-lab">{E(o["jauge"])}</p><p class="jc-sec"></p></div>')


# 26-12 (téléphone Android simulé, vieux moteur WebView 124) : « Contracte, puis relâche » était peint une deuxième fois, 194 points plus bas.
# Le texte dans son propre calque (will-change) suffit ; téléphones seulement, rien ne bouge.
CSS = ga.GA_CSS + """
.ga-jacobson{--scw:calc(var(--sw) + 132px)}
.ga-jacobson .ga-scene{gap:18px}
.ga-jacobson .ga-zt.on{fill:#FFE2AE;fill-opacity:.15}
.ga-jacobson .ga-g.on{transform:scale(1)}
.jc-o{fill:none;stroke:#FFE7BC;stroke-width:1.3;vector-effect:non-scaling-stroke;opacity:0;transform-box:fill-box;transform-origin:center}
.ga-jacobson[data-ph=tension] .ga-zt.on,.ga-jacobson[data-ph=maintien] .ga-zt.on{fill:url(#jc-braise);fill-opacity:.9}
.ga-jacobson[data-ph=tension] .ga-g.on,.ga-jacobson[data-ph=maintien] .ga-g.on{fill:url(#jc-feu);transform:scale(.72)}
.ga-jacobson[data-ph=tension] .ga-g.on .jc-o,.ga-jacobson[data-ph=maintien] .ga-g.on .jc-o{stroke:#FFB08A;animation:jc-resserre 1.7s ease-in infinite}
.ga-jacobson .ga-g.on .jc-o2{animation-delay:-.85s}
.ga-jacobson[data-ph=maintien] .ga-g.on{animation:jc-serre 1.3s ease-in-out infinite}
.ga-jacobson[data-ph=relache] .ga-zt.on{fill:#FFE2AE;fill-opacity:.2}
.ga-jacobson[data-ph=relache] .ga-g.on{fill:url(#jc-doux);transform:scale(1.32);transition:opacity 1.1s ease,transform 2.6s cubic-bezier(.2,.8,.25,1)}
.ga-jacobson[data-ph=relache] .ga-g.on .jc-o{stroke:#FFE7BC;animation:jc-onde 3.4s cubic-bezier(.2,.6,.3,1) infinite}
.ga-jacobson[data-ph=relache] .ga-g.on .jc-o2{animation-delay:-1.7s}
.ga-jacobson[data-ph=ressens] .ga-g.on{fill:url(#jc-doux);transform:scale(1.12)}
.ga-jacobson[data-ph=ressens] .ga-zt.on{fill:#FFE2AE;fill-opacity:.14}
.ga-jacobson[data-ph=souffle] .ga-g.on{animation:jc-souffle 7s ease-in-out infinite}
.ga-jacobson[data-ph=bilan] .ga-zt{fill:#FFE2AE;fill-opacity:.07}
.ga-jacobson.ga-tout .ga-zt{fill:#FFE2AE}
.ga-jacobson[data-ph=bilan] .ga-zt.on{fill-opacity:.17}
.ga-jacobson[data-ph=bilan] .ga-g.on{fill:url(#jc-doux)}
.ga-jacobson[data-etat=pause] .ga-g.on,.ga-jacobson[data-etat=pause] .jc-o{animation-play-state:paused}
@keyframes jc-serre{50%{transform:scale(.64)}}
@keyframes jc-souffle{0%,100%{transform:scale(.86)}45%{transform:scale(1.14)}}
@keyframes jc-resserre{0%{transform:scale(1.6);opacity:0}40%{opacity:.8}100%{transform:scale(.55);opacity:0}}
@keyframes jc-onde{0%{transform:scale(.6);opacity:.9}100%{transform:scale(1.75);opacity:0}}
.jc-ph{flex:none;display:flex;flex-direction:column;align-items:center;gap:10px;width:104px;text-align:center}
.jc-mot{display:flex;align-items:flex-end;justify-content:center;min-height:2.5em;margin:0;font:600 21px/1.12 'Cormorant Garamond',Georgia,serif;color:#fff7e8;
 text-wrap:balance;transition:color .6s}
.jc-mot.neuf{animation:ga-in .7s ease both}
@media(hover:none){.jc-mot{will-change:transform}}
.jc-jauge{position:relative;width:22px;height:calc(var(--h) * .34);margin-bottom:14px}
.jc-jauge::before{content:"";position:absolute;left:50%;bottom:-14px;width:30px;height:30px;margin-left:-15px;border-radius:50%;z-index:2;
 background:radial-gradient(circle at 36% 30%,#FFF0E0 0,#FFAA80 24%,#D9503A 60%,#7E2219 100%);
 box-shadow:inset 0 -3px 6px rgba(60,10,5,.55),inset 0 0 0 1px rgba(255,230,200,.35),0 0 14px -3px rgba(255,138,92,.5);transition:box-shadow 1.2s}
.ga-jacobson[data-ph=tension] .jc-jauge::before,.ga-jacobson[data-ph=maintien] .jc-jauge::before{
 box-shadow:inset 0 -3px 6px rgba(60,10,5,.5),inset 0 0 0 1px rgba(255,230,200,.4),0 0 26px 2px rgba(255,138,92,.75)}
.jc-tube{position:absolute;inset:0;z-index:1;border-radius:99px;border:1px solid rgba(255,236,206,.3);overflow:hidden;
 background:linear-gradient(90deg,rgba(255,255,255,.12),rgba(255,255,255,.025) 38%,rgba(255,255,255,.05) 70%,rgba(255,255,255,.16));
 box-shadow:inset 0 0 8px rgba(0,0,0,.55),0 0 16px -8px rgba(255,190,150,.45)}
.jc-tube::after{content:"";position:absolute;left:24%;top:8px;bottom:8px;width:3px;border-radius:3px;z-index:2;
 background:linear-gradient(180deg,rgba(255,255,255,.6),rgba(255,255,255,.06) 70%,rgba(255,255,255,.22))}
.jc-tube i{position:absolute;inset:0;border-radius:inherit;transform-origin:50% 100%;transform:scaleY(0);
 background:linear-gradient(0deg,#A83226,#E0523A 30%,#FF8A5C 72%,#FFC9A0);transition:transform 1.6s cubic-bezier(.3,.7,.3,1),background .8s}
.jc-niv{position:absolute;left:-5px;right:-5px;bottom:0;height:10px;margin-bottom:-5px;z-index:3;border-radius:50%;pointer-events:none;opacity:0;
 background:radial-gradient(closest-side,rgba(255,246,232,.95),rgba(255,170,120,.55) 55%,rgba(255,170,120,0));transition:bottom 1.6s cubic-bezier(.3,.7,.3,1),opacity .8s}
.jc-leg{position:absolute;z-index:4;left:-7px;width:36px;bottom:45%;height:0;border-top:1px solid rgba(255,236,196,.8)}
.jc-leg::after{content:"";position:absolute;right:-4px;top:-4.5px;width:7px;height:7px;transform:rotate(45deg);background:linear-gradient(135deg,#FFF3D2,#C99A52);
 box-shadow:0 0 6px rgba(243,217,164,.6)}
.jc-leg span{position:absolute;left:calc(100% + 13px);top:-.64em;font:italic 500 14.5px/1.2 'Cormorant Garamond',Georgia,serif;color:var(--muted);white-space:nowrap}
.jc-lab{margin:0;font:600 10.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--dim)}
.jc-sec{min-height:1.2em;margin:0;font:600 26px/1 'Cormorant Garamond',Georgia,serif;color:#FFB48A;font-variant-numeric:tabular-nums;transition:opacity .5s;
 text-shadow:0 0 14px rgba(255,138,92,.45)}
.ga-jacobson[data-ph=tension] .jc-tube i,.ga-jacobson[data-ph=maintien] .jc-tube i{transform:scaleY(.45)}
.ga-jacobson[data-ph=tension] .jc-niv,.ga-jacobson[data-ph=maintien] .jc-niv{bottom:45%;opacity:1}
.ga-jacobson[data-ph=relache] .jc-tube i{transform:scaleY(0);transition-duration:2.5s;background:linear-gradient(0deg,#E6AA78,#F6C39A)}
.ga-jacobson[data-ph=relache] .jc-niv{transition-duration:2.5s,1.4s}
.ga-jacobson[data-ph=tension] .jc-mot,.ga-jacobson[data-ph=maintien] .jc-mot{color:#FFB48A}
.ga-jacobson[data-ph=relache] .jc-mot,.ga-jacobson[data-ph=ressens] .jc-mot{color:#F6D2AE}
@media(max-width:820px){.ga-jacobson{--h:min(clamp(460px,100vh - 215px,600px),(100vw - 172px) * 3.05)}}
@supports(height:1svh){@media(max-width:820px){.ga-jacobson{--h:min(clamp(460px,100svh - 215px,600px),(100vw - 172px) * 3.05)}}}
@media(max-width:600px){.ga-jacobson{--hx:359px;--h:min(clamp(380px,100vh - var(--hx),560px),(100vw - 172px) * 3.05)}}
@media(max-width:420px){.ga-jacobson{--hx:347px}}
@supports(height:1svh){@media(max-width:600px){.ga-jacobson{--h:min(clamp(380px,100svh - var(--hx),560px),(100vw - 172px) * 3.05)}}}
@media(max-width:420px){.jc-ph{width:84px;gap:8px}.jc-mot{font-size:18.5px}.ga-jacobson .ga-scene{gap:10px}.jc-jauge{width:18px}.jc-jauge::before{width:26px;height:26px;margin-left:-13px;bottom:-12px}
 .jc-leg span{left:calc(100% + 11px);font-size:13.5px}}
@media(prefers-reduced-motion:reduce){.ga-jacobson .ga-g.on,.jc-o{animation:none!important}.jc-tube i,.jc-niv{transition:none!important}.jc-mot.neuf{animation:none!important}}
"""
# la bande « légère » : un repère doré à 45 % (la contraction reste douce, jamais à fond)


def widget(c):
    C = ga.carte('jacobson', c.lang)
    return ga.lecteur(c, 'jacobson', chapitres(C), C['duree'], scene_plus=colonne(c.o, c.E), defs=JC_DEFS, images=IMAGES, lueur=lueur)


def donnees(c):
    C = ga.carte('jacobson', c.lang)
    chap = chapitres(C)
    debut = {k: t for t, k in chap}
    cible = {z: debut[k] for z, k in CLIC.items() if k in debut}
    vs = []                                                # 18-12 : 15 et 20 min, deux ou trois tours par zone (leurs étapes sont dans la carte)
    for m, V in ga.versions('jacobson', c.lang):
        dv = {k: t for t, k in V['chap']}
        vs.append((m, V, V['chap'], {z: dv[k] for z, k in CLIC.items() if k in dv}))
    D = ga.donnees_lecteur(c, 'jacobson', C, chap, GROUPES, cible, plus_t=('sec',), vs=vs)
    D['jc'] = {'phases': c.o['phases'], 'tenues': contractions(C)}
    return D


def ld(c):
    return ga.audio_ld(c, 'jacobson', ga.carte('jacobson', c.lang)['duree'])
