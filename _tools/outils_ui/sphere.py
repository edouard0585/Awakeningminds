# -*- coding: utf-8 -*-
"""Sphère de respiration (08-12-2026) : « inspirer expirer » (fr), « breathing bubble » (en), « inhala exhala » (es).
Une sphère de lumière (canvas 2D : dégradés radiaux, halo, fines particules) grandit à l'inspiration, se tient pendant la
rétention et se vide à l'expiration. Autour, un anneau montre tout le cycle (inspire, rétention, expire, pause) avec un
point qui avance. Rythmes prêts (4-4, 4-6, 5-5, 4-7-8, carré) ou rythme libre ; consignes à voix haute (voix de l'app,
assets/outils/voix/<langue>/), note douce ou silence ; 1, 3, 5, 10 min ou sans fin ; 4 thèmes ; plein écran ; écran allumé.
Complète l'exercice guidé de cohérence cardiaque (/fr/exercice-de-respiration-coherence-cardiaque.html) : ici, une immersion
visuelle libre. Script : assets/outils/sphere.js. Textes : _tools/outils/sphere_<langue>.json (clé « outil »).
Réglages gardés dans ce navigateur (mdo_sphere) ; un lien « #46 » du texte de la page règle le rythme 4-6."""

JS = ['commun', 'sphere']
# rythmes prêts : clé → secondes [inspire, retiens, expire, pause] ; la clé « code » sert aux liens du texte (#46…)
RYTHMES = [('detente', [4, 0, 4, 0]), ('apaisement', [4, 0, 6, 0]), ('equilibre', [5, 0, 5, 0]),
           ('sommeil', [4, 7, 8, 0]), ('carre', [4, 4, 4, 4])]
LIBRE = [4, 2, 6, 0]                                     # rythme libre proposé au départ
BORNES = [(2, 10), (0, 10), (2, 12), (0, 10)]            # secondes permises pour chaque temps du rythme libre
TEMPS = ['inspire', 'retiens', 'expire', 'pause']
DUREES = [1, 3, 5, 10, 0]                                # minutes ; 0 = sans fin
GUIDES = ['voix', 'note', 'aucun']
# thèmes : clair, milieu, profond, halo (r, g, b) — le même dessin, quatre lumières
THEMES = {
    'ocean': [[225, 250, 255], [110, 210, 232], [38, 104, 186], [90, 200, 235]],
    'aurore': [[255, 238, 224], [255, 170, 152], [208, 92, 148], [255, 150, 128]],
    'or': [[255, 247, 226], [243, 217, 164], [184, 147, 79], [232, 192, 112]],
    'nuit': [[232, 228, 255], [152, 138, 255], [68, 50, 160], [128, 108, 255]],
}
DEFAUT = {'rythme': 'apaisement', 'duree': 3, 'guide': 'voix', 'theme': 'ocean'}
# séances de l'app proposées à la fin, selon l'intention du rythme
INTENTION = {'detente': 'calme', 'equilibre': 'calme', 'carre': 'calme', 'libre': 'calme', 'apaisement': 'apaise', 'sommeil': 'sommeil'}
SEANCES = {'calme': ['corps04', 'appren02', '4minut05'], 'apaise': ['corps07', '4minut04', 'corps01'],
           'sommeil': ['corpsc03', 'reves02', 'corps01']}

CSS = """
.sp{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:26px 40px;align-items:center}
.sp-g{display:flex;flex-direction:column;align-items:center;gap:14px;min-width:0}
.sp-scene{position:relative;width:min(100%,410px);aspect-ratio:1;border-radius:50%;touch-action:manipulation}
.sp-cv{position:absolute;inset:0;width:100%;height:100%;display:block}
.sp-centre{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;text-align:center;pointer-events:none;will-change:transform}
.sp-mot{font:600 clamp(30px,3.6vw,40px)/1.05 'Cormorant Garamond',Georgia,serif;color:#fff9ee;text-shadow:0 0 18px rgba(8,8,24,.55),0 1px 2px rgba(8,8,24,.6);max-width:72%;text-wrap:balance}
.sp[data-etat=repos] .sp-mot,.sp[data-etat=fin] .sp-mot{font-size:clamp(23px,2.6vw,28px)}
.sp-mot.sp-l{font-size:clamp(25px,3vw,33px)}
.sp-compte{font:500 clamp(38px,4.4vw,50px)/1 'Cormorant Garamond',Georgia,serif;color:#fff1d6;font-variant-numeric:tabular-nums;text-shadow:0 0 16px rgba(8,8,24,.5);min-height:1em}
.sp-compte:empty{display:none}
.sp-pe{position:absolute;right:2%;bottom:2%;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;cursor:pointer;
 border:1px solid rgba(255,255,255,.22);background:rgba(12,11,26,.55);color:#fff7e8;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);transition:border-color .15s,background .15s}
.sp-pe:hover{border-color:var(--gold);background:rgba(212,175,106,.16)}
.sp-pe svg{width:19px;height:19px}.sp-pe .q{display:none}
.sp.sp-fs .sp-pe .o{display:none}.sp.sp-fs .sp-pe .q{display:block}
.sp-info{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 14px;margin:0;min-height:20px;font:14px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);font-variant-numeric:tabular-nums}
.sp-info b{font-weight:600;color:#fff7e8}
.sp-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.sp-cmd .ot-btn{min-width:178px}
.sp-r{display:grid;gap:18px;min-width:0}
.sp-r fieldset{border:0;margin:0;padding:0;min-width:0}
.sp-r legend{padding:0;margin:0 0 9px}
.sp-r fieldset[disabled]{opacity:.45}
.sp-rythmes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.sp-rythmes input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.sp-rythmes label{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;min-height:58px;padding:7px 4px;text-align:center;cursor:pointer;
 border:1px solid rgba(255,255,255,.16);border-radius:14px;background:rgba(255,255,255,.03);color:var(--muted);font:500 14px/1.15 'Avenir Next','Segoe UI',system-ui,sans-serif;
 transition:border-color .15s,background .15s,color .15s;-webkit-tap-highlight-color:transparent}
.sp-rythmes label small{font-size:12px;letter-spacing:.05em;color:var(--dim);font-variant-numeric:tabular-nums;white-space:nowrap}
.sp-rythmes label:hover{border-color:rgba(var(--acc-rgb),.6);color:var(--ink)}
.sp-rythmes input:checked+label{border-color:rgb(var(--acc-rgb));background:rgba(var(--acc-rgb),.14);color:#fff7e8}
.sp-rythmes input:checked+label small{color:rgb(var(--acc-rgb))}
.sp-rythmes input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
.sp-libre{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0 0}
.sp-pas{display:flex;align-items:center;justify-content:space-between;gap:6px;padding:3px 3px 3px 12px;border:1px solid rgba(255,255,255,.14);border-radius:99px;min-width:0}
.sp-pas span{font:500 13.5px/1.2 'Avenir Next',sans-serif;color:var(--muted);min-width:0}
.sp-pas div{display:flex;align-items:center;flex:none}
.sp-pas button{width:40px;height:40px;border:0;border-radius:50%;background:none;color:var(--ink);font-size:19px;line-height:1;cursor:pointer}
.sp-pas button:hover{background:rgba(var(--acc-rgb),.16);color:#fff7e8}
.sp-pas button[disabled]{opacity:.3;cursor:default;background:none}
.sp-pas output{min-width:34px;text-align:center;font:600 14.5px/1 'Avenir Next',sans-serif;color:#fff7e8;font-variant-numeric:tabular-nums}
.sp-themes label{padding-left:8px}
.sp-pt{width:22px;height:22px;border-radius:50%;flex:none;background:radial-gradient(circle at 38% 34%,rgb(var(--a)),rgb(var(--b)) 52%,rgb(var(--c)));box-shadow:0 0 10px -1px rgb(var(--b))}
.sp-fin{grid-column:2;grid-row:1;text-align:center;padding:4px 0 0;min-width:0;outline:none}
.sp-fin .ot-h{font-size:clamp(27px,3.2vw,34px)}
.sp-stats{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.sp-stats li{font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(var(--acc-rgb),.45);background:rgba(var(--acc-rgb),.09);border-radius:99px;padding:8px 13px;font-variant-numeric:tabular-nums}
.sp-fin .ot-med{grid-template-columns:1fr;text-align:left;margin:0 0 4px}
.sp-fin .ot-r-t{text-align:left}
.sp-fin .ot-r-app{text-align:left}
.sp[data-etat=fin] .sp-r{display:none}
.sp.sp-fs{position:fixed;inset:0;z-index:150;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:max(14px,env(safe-area-inset-top)) 14px max(14px,env(safe-area-inset-bottom));
 background:radial-gradient(70% 60% at 50% 45%,rgba(var(--sp-h),.16),rgba(6,6,16,0) 70%),#07060f;overflow:hidden}
.sp.sp-fs .sp-r,.sp.sp-fs .sp-fin{display:none!important}
.sp.sp-fs .sp-g{gap:12px;width:100%}
.sp.sp-fs .sp-scene{width:min(94vw,calc(100vh - 150px),calc(100dvh - 150px))}
.sp.sp-fs .sp-mot{font-size:clamp(32px,5vw,58px)}
.sp.sp-fs .sp-mot.sp-l{font-size:clamp(28px,4.2vw,48px)}
.sp.sp-fs .sp-compte{font-size:clamp(40px,6vw,70px)}
.sp.sp-fs .sp-pe{position:fixed;top:max(14px,env(safe-area-inset-top));right:14px;bottom:auto}
.sp.sp-fs.sp-calme .sp-cmd,.sp.sp-fs.sp-calme .sp-info,.sp.sp-fs.sp-calme .sp-pe{opacity:0;pointer-events:none}
.sp.sp-fs.sp-calme{cursor:none}
.sp.sp-fs .sp-cmd,.sp.sp-fs .sp-info,.sp.sp-fs .sp-pe{transition:opacity .6s}
html.sp-fs-on{overflow:hidden}
html.sp-fs-on .ot-card.ot-sphere{z-index:150}
.sp:fullscreen{width:100%;height:100%}
@media(max-width:820px){.sp{grid-template-columns:1fr;gap:22px}.sp-scene{width:min(86vw,340px)}.sp-fin{grid-column:1;grid-row:auto}}
@media(max-width:560px){.sp-libre{grid-template-columns:1fr}}
@media(max-width:380px){.sp-rythmes label{font-size:13px}}
@media(prefers-reduced-motion:reduce){.sp-centre{will-change:auto}.sp.sp-fs .sp-cmd,.sp.sp-fs .sp-info,.sp.sp-fs .sp-pe{transition:none}}
"""

PE = ('<svg class="o" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
      '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>'
      '<svg class="q" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
      '<path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/></svg>')


def code(s):
    """« 4-7-8 » : les temps non nuls d'un rythme."""
    return '-'.join(str(x) for x in s if x)


def lu(o, s):
    """« inspire 4 secondes, expire 6 secondes » : le rythme tel qu'un lecteur d'écran le dit."""
    return ', '.join(f'{o["phases"][TEMPS[i]].lower()} {x} {o["secondes"]}' for i, x in enumerate(s) if x)


def widget(c):
    o, E = c.o, c.E
    d0 = DEFAUT
    rythmes = ''.join(
        f'<input type="radio" name="sp-rythme" id="sp-r-{k}" value="{k}"' + (' checked' if k == d0['rythme'] else '')
        + f' aria-label="{E(o["rythmes"][k] + " : " + lu(o, s))}"><label for="sp-r-{k}"><b>{E(o["rythmes"][k])}</b>'
        + f'<small aria-hidden="true">{code(s)}</small></label>' for k, s in RYTHMES)
    rythmes += (f'<input type="radio" name="sp-rythme" id="sp-r-libre" value="libre"><label for="sp-r-libre"><b>{E(o["rythmes"]["libre"])}</b>'
                f'<small aria-hidden="true">{E(o["a_toi"])}</small></label>')
    pas = ''.join(
        f'<div class="sp-pas" data-i="{i}"><span id="sp-pl-{i}">{E(o["phases_libre"][t])}</span><div>'
        f'<button type="button" class="sp-m" aria-label="{E(o["moins"].replace("{t}", o["phases_libre"][t]))}">−</button>'
        f'<output aria-labelledby="sp-pl-{i}" aria-live="polite">{LIBRE[i]} s</output>'
        f'<button type="button" class="sp-p" aria-label="{E(o["plus"].replace("{t}", o["phases_libre"][t]))}">+</button></div></div>'
        for i, t in enumerate(TEMPS))
    radios = lambda nom, vals, sel, txt: ''.join(
        f'<input type="radio" name="sp-{nom}" id="sp-{nom}-{v}" value="{v}"' + (' checked' if v == sel else '')
        + f'><label for="sp-{nom}-{v}">{txt(v)}</label>' for v in vals)
    themes = ''.join(
        f'<input type="radio" name="sp-theme" id="sp-theme-{k}" value="{k}"' + (' checked' if k == d0['theme'] else '')
        + f'><label for="sp-theme-{k}"><i class="sp-pt" aria-hidden="true" style="--a:{",".join(map(str, v[0]))};--b:{",".join(map(str, v[1]))};--c:{",".join(map(str, v[2]))}"></i>'
        + f'{E(o["themes"][k])}</label>' for k, v in THEMES.items())
    meds = ''.join(f'<div class="sp-med" data-i="{k}" hidden><p class="ot-r-t">{E(o["fin_seances"])}</p>{c.seances(ids, o.get("pourquoi_fin", {}))}</div>'
                   for k, ids in SEANCES.items())
    return (
        f'<div class="sp" data-etat="repos" data-theme="{d0["theme"]}">'
        '<div class="sp-g">'
        f'<div class="sp-scene"><canvas class="sp-cv" aria-hidden="true"></canvas>'
        f'<div class="sp-centre" aria-hidden="true"><span class="sp-mot">{E(o["repos"])}</span><span class="sp-compte"></span></div>'
        f'<button type="button" class="sp-pe" aria-pressed="false" aria-label="{E(o["plein"])}" title="{E(o["plein"])}">{PE}</button></div>'
        f'<p class="sp-info" aria-hidden="true"><span class="sp-i1"></span><span class="sp-i2"></span></p>'
        f'<div class="sp-cmd"><button type="button" class="ot-btn sp-go">{E(o["commencer"])}</button>'
        f'<button type="button" class="ot-btn2 sp-stop" hidden>{E(o["arreter"])}</button></div>'
        '<span class="ot-sr sp-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        '<div class="sp-r">'
        f'<fieldset class="sp-f-rythme"><legend class="ot-k">{E(o["rythme"])}</legend><div class="sp-rythmes" role="radiogroup">{rythmes}</div>'
        f'<div class="sp-libre" hidden>{pas}</div></fieldset>'
        f'<fieldset class="sp-f-duree"><legend class="ot-k">{E(o["duree"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('duree', DUREES, d0['duree'], lambda v: E(o['sans_fin']) if v == 0 else f'{v} {E(o["min"])}') + '</div></fieldset>'
        f'<fieldset class="sp-f-guide"><legend class="ot-k">{E(o["guide"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('guide', GUIDES, d0['guide'], lambda v: E(o['guides'][v])) + '</div></fieldset>'
        f'<fieldset class="sp-f-theme"><legend class="ot-k">{E(o["theme"])}</legend><div class="ot-seg sp-themes" role="radiogroup">{themes}</div></fieldset>'
        '</div>'
        f'<div class="sp-fin" tabindex="-1" hidden><p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h sp-fin-t"></p>'
        '<ul class="sp-stats"><li class="sp-s1"></li><li class="sp-s2"></li><li class="sp-s3"></li></ul>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><div class="sp-cmd"><button type="button" class="ot-btn2 sp-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button></div>'
        + meds + c.bloc_app(o['fin_app'], 'fin') + '</div></div>')


def donnees(c):
    o = c.o
    return {'sphere': {'rythmes': {k: s for k, s in RYTHMES}, 'libre': LIBRE, 'bornes': BORNES, 'temps': TEMPS, 'durees': DUREES,
                       'guides': GUIDES, 'themes': THEMES, 'defaut': DEFAUT, 'intention': INTENTION,
                       'codes': {code(s).replace('-', ''): k for k, s in RYTHMES}},
            't': dict({k: o[k] for k in ('repos', 'commencer', 'reprendre', 'pauser', 'en_pause', 'reste', 'ecoule', 'resp1', 'respn',
                                          'fin_t1', 'fin_tn', 'stats_min', 'stats_ici', 'stats_rythme', 'plein', 'quitter', 'secondes',
                                          'dire_debut', 'dire_fin', 'dire_pause')},
                      phases=o['phases'], rythmes=o['rythmes'])}
