# -*- coding: utf-8 -*-
"""Mandala animé (11-12-2026) : « mandala animé » (fr), « mandala meditation » (en), « mandala animado » (es).
Un mandala génératif (canvas 2D) : symétrie de 6 à 16 branches, pétales, rosace, étoile ou dentelle, couleurs en dégradé.
Quatre couronnes dessinées une seule fois par graine tournent chacune à leur vitesse et respirent doucement.
Modes : méditatif (très lent), transe (spirale et anneaux qui s'éloignent lentement, jamais de clignotement rapide),
dessin (kaléidoscope : chaque trait se répète en symétrie, effacer, annuler). « Nouveau mandala » tire une graine
(lien partageable #m=<graine>.<palette>) ; l'image PNG (2048 px) n'est créée que sur demande. Minuterie 3, 5 ou 10 min
avec bols, monocorde ou aum en boucle (MDO.boucle) ; plein écran ; mouvement réduit : image fixe.
Script : assets/outils/mandala.js. Textes : _tools/outils/mandala_<langue>.json (clé « outil »)."""

JS = ['commun', 'mandala']
MODES = ['meditatif', 'transe', 'dessin']
# palettes : profond, foncé, milieu, clair, éclat (r, g, b)
PALETTES = {
    'or': [[40, 24, 10], [150, 102, 44], [212, 175, 106], [243, 217, 164], [255, 248, 228]],
    'aurore': [[56, 18, 48], [200, 82, 140], [246, 136, 142], [255, 196, 166], [255, 243, 232]],
    'ocean': [[8, 28, 58], [28, 98, 162], [72, 172, 212], [156, 226, 236], [236, 252, 255]],
    'amethyste': [[30, 16, 60], [98, 60, 172], [156, 122, 232], [208, 184, 255], [247, 240, 255]],
}
DUREES = [3, 5, 10]
SONS = ['aucun', 'bols', 'monocorde', 'aum']
SYMS = [6, 8, 12, 16]
TRAITS = ['fin', 'moyen', 'large']
EPAISSEURS = {'fin': 1.7, 'moyen': 3.4, 'large': 7}     # px pour un mandala de 800 px
GRAINE = 2141714191                                    # « zf4d8v » : le lotus d’or montré à la première visite
DEFAUT = {'mode': 'meditatif', 'pal': 'or', 'duree': 5, 'son': 'bols', 'sym': 8, 'trait': 'moyen'}
# séances de l'app proposées à la fin, selon le mode
SEANCES = {'meditatif': ['3emeoe05', 'appren04', 'tradi02'], 'transe': ['consci03', '3emeoe05', 'corpsc04'],
           'dessin': ['3emeoe05', 'corpsc04', 'appren04']}

CSS = """
.md{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:26px 40px;align-items:center;--md-h:212,175,106}
.md-g{display:flex;flex-direction:column;align-items:center;gap:14px;min-width:0}
.md-scene{position:relative;width:min(100%,480px);aspect-ratio:1;touch-action:manipulation}
.md-scene::before{content:"";position:absolute;inset:3%;border-radius:50%;box-shadow:0 0 70px 6px rgba(var(--md-h),.13),inset 0 0 0 1px rgba(var(--md-h),.1);pointer-events:none}
.md-cv{position:absolute;inset:0;width:100%;height:100%;display:block;border-radius:50%}
.md[data-mode=dessin] .md-scene{touch-action:none}
.md[data-mode=dessin] .md-cv{cursor:crosshair}
.md-aide{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:58%;margin:0;text-align:center;pointer-events:none;
 font:500 15px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgba(255,247,232,.78);text-shadow:0 1px 10px rgba(8,8,24,.9)}
.md-pe{position:absolute;right:2%;bottom:2%;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;cursor:pointer;
 border:1px solid rgba(255,255,255,.22);background:rgba(12,11,26,.55);color:#fff7e8;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);transition:border-color .15s,background .15s}
.md-pe:hover{border-color:var(--gold);background:rgba(212,175,106,.16)}
.md-pe svg{width:19px;height:19px}.md-pe .q{display:none}
.md.md-fs .md-pe .o{display:none}.md.md-fs .md-pe .q{display:block}
.md-info{margin:0;min-height:21px;text-align:center;font:14px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);font-variant-numeric:tabular-nums;text-wrap:balance}
.md-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.md-cmd .ot-btn{min-width:178px}
.md-act{display:flex;flex-wrap:wrap;justify-content:center;gap:8px}
.md-mini{display:inline-flex;align-items:center;gap:7px;min-height:40px;padding:0 14px;border:1px solid rgba(255,255,255,.16);border-radius:99px;background:rgba(255,255,255,.03);
 color:var(--ink);font:500 13.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer;transition:border-color .15s,background .15s,color .15s;-webkit-tap-highlight-color:transparent}
.md-mini:hover{border-color:rgba(212,175,106,.55);background:rgba(212,175,106,.08);color:#fff7e8}
.md-mini:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.md-mini[disabled]{opacity:.38;cursor:default;border-color:rgba(255,255,255,.12);background:none;color:var(--muted)}
.md-mini svg{width:16px;height:16px;flex:none}
.md[data-mode=dessin] .md-c,.md:not([data-mode=dessin]) .md-d{display:none!important}
.md-r{display:grid;gap:18px;min-width:0}
.md-r fieldset{border:0;margin:0;padding:0;min-width:0}
.md-r legend{padding:0;margin:0 0 9px}
.md-modes label svg{width:17px;height:17px;flex:none;opacity:.85}
.md-prudence{margin:9px 0 0;font-size:13px;line-height:1.45;color:var(--dim)}
.md-pals label{padding-left:8px}
.md-pt{width:22px;height:22px;border-radius:50%;flex:none;background:conic-gradient(from 20deg,rgb(var(--a)),rgb(var(--b)),rgb(var(--c)),rgb(var(--b)),rgb(var(--a)));
 -webkit-mask:radial-gradient(circle,transparent 3px,#000 3.5px);mask:radial-gradient(circle,transparent 3px,#000 3.5px);box-shadow:0 0 10px -1px rgb(var(--b))}
.md-dessin{display:grid;gap:18px}
.md-tr{display:inline-block;width:var(--s);height:var(--s);border-radius:50%;background:#F3D9A4;box-shadow:0 0 6px rgba(243,217,164,.7)}
.md-sons label{padding-left:6px}
.md-sons label img{width:30px;height:30px;margin:0;border:0;border-radius:50%;object-fit:cover}
.md-sons label .no{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;border:1px dashed rgba(255,255,255,.3);font-size:13px}
.md-vol{display:flex;align-items:center;gap:12px;margin-top:10px;font-size:13.5px;color:var(--muted)}
.md-vol .ot-range{flex:1;max-width:220px}
.md-vol[hidden]{display:none}
.md-fin{grid-column:2;grid-row:1;text-align:center;padding:4px 0 0;min-width:0;outline:none}
.md-fin .ot-h{font-size:clamp(27px,3.2vw,34px)}
.md-stats{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.md-stats li{font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(var(--md-h),.45);background:rgba(var(--md-h),.09);border-radius:99px;padding:8px 13px;font-variant-numeric:tabular-nums}
.md-fin .ot-med{grid-template-columns:1fr;text-align:left;margin:0 0 4px}
.md-fin .ot-r-t,.md-fin .ot-r-app{text-align:left}
.md[data-etat=fin] .md-r{display:none}
.md.md-fs{position:fixed;inset:0;z-index:150;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:max(14px,env(safe-area-inset-top)) 14px max(14px,env(safe-area-inset-bottom));
 background:radial-gradient(70% 60% at 50% 45%,rgba(var(--md-h),.12),rgba(6,6,16,0) 70%),#07060f;overflow:hidden}
.md.md-fs .md-r,.md.md-fs .md-fin{display:none!important}
.md.md-fs .md-g{gap:12px;width:100%}
.md.md-fs .md-scene{width:min(96vw,calc(100vh - 176px),calc(100dvh - 176px))}
.md.md-fs .md-pe{position:fixed;top:max(14px,env(safe-area-inset-top));right:14px;bottom:auto}
.md.md-fs.md-calme .md-cmd,.md.md-fs.md-calme .md-act,.md.md-fs.md-calme .md-info,.md.md-fs.md-calme .md-pe{opacity:0;pointer-events:none}
.md.md-fs.md-calme{cursor:none}
.md.md-fs .md-cmd,.md.md-fs .md-act,.md.md-fs .md-info,.md.md-fs .md-pe{transition:opacity .6s}
html.md-fs-on{overflow:hidden}
html.md-fs-on .ot-card.ot-mandala{z-index:150}
.md:fullscreen{width:100%;height:100%}
@media(max-width:820px){.md{grid-template-columns:1fr;gap:22px}.md-scene{width:min(92vw,430px)}.md-fin{grid-column:1;grid-row:auto}}
@media(max-width:380px){.md-mini{padding:0 12px;font-size:13px}}
@media(prefers-reduced-motion:reduce){.md.md-fs .md-cmd,.md.md-fs .md-act,.md.md-fs .md-info,.md.md-fs .md-pe{transition:none}}
"""

def _svg(d, cls=''):
    return (f'<svg{" class=" + chr(34) + cls + chr(34) if cls else ""} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{d}</svg>')


PE = _svg('<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>', 'o') + _svg('<path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/>', 'q')
ICONES = {
    'meditatif': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.2"/>',
    'transe': '<path d="M12 12a1.5 1.5 0 0 1 3 0a3 3 0 0 1-6 0a4.5 4.5 0 0 1 9 0a6 6 0 0 1-12 0a7.5 7.5 0 0 1 15 0"/>',
    'dessin': '<path d="M4 20l4.2-1L19 8.2 15.8 5 5 15.8 4 20z"/><path d="M13.6 7.2l3.2 3.2"/>',
    'nouveau': '<path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M20 4v5h-5"/>',
    'enr': '<path d="M12 4v11"/><path d="M7 10l5 5 5-5"/><path d="M5 20h14"/>',
    'part': '<circle cx="6" cy="12" r="2.3"/><circle cx="18" cy="6" r="2.3"/><circle cx="18" cy="18" r="2.3"/><path d="M8.1 11l7.8-3.9M8.1 13l7.8 3.9"/>',
    'annuler': '<path d="M9 6L4 11l5 5"/><path d="M4 11h10a5 5 0 0 1 0 10h-3"/>',
    'effacer': '<path d="M5 7h14"/><path d="M9.5 7V5h5v2"/><path d="M7 7l1 13h8l1-13"/>',
}


def widget(c):
    o, E = c.o, c.E
    d0 = DEFAUT
    radios = lambda nom, vals, sel, txt, extra=lambda v: '': ''.join(
        f'<input type="radio" name="md-{nom}" id="md-{nom}-{v}" value="{v}"' + (' checked' if v == sel else '') + extra(v)
        + f'><label for="md-{nom}-{v}">{txt(v)}</label>' for v in vals)
    modes = radios('mode', MODES, d0['mode'], lambda v: _svg(ICONES[v]) + E(o['modes'][v]))
    pals = radios('pal', list(PALETTES), d0['pal'], lambda v: (
        f'<i class="md-pt" aria-hidden="true" style="--a:{",".join(map(str, PALETTES[v][4]))};--b:{",".join(map(str, PALETTES[v][2]))};'
        f'--c:{",".join(map(str, PALETTES[v][1]))}"></i>' + E(o['palettes'][v])))
    syms = radios('sym', SYMS, d0['sym'], lambda v: str(v), lambda v: f' aria-label="{E(o["branches"].replace("{n}", str(v)))}"')
    traits = radios('trait', TRAITS, d0['trait'], lambda v: f'<i class="md-tr" aria-hidden="true" style="--s:{ {"fin": 4, "moyen": 7, "large": 11}[v] }px"></i>' + E(o['traits'][v]))
    durees = radios('duree', DUREES, d0['duree'], lambda v: f'{v} {E(o["min"])}')
    sons = radios('son', SONS, d0['son'], lambda v: (
        '<span class="no" aria-hidden="true">✕</span>' if v == 'aucun'
        else c.icone_son(v, o['sons'][v], 30)) + E(o['sons'][v]))
    mini = lambda cls, ic, txt, extra='': f'<button type="button" class="md-mini {cls}"{extra}>{_svg(ICONES[ic])}{E(txt)}</button>'
    meds = ''.join(f'<div class="md-med" data-i="{k}" hidden><p class="ot-r-t">{E(o["fin_seances"])}</p>{c.seances(ids, o.get("pourquoi_fin", {}))}</div>'
                   for k, ids in SEANCES.items())
    return (
        f'<div class="md" data-etat="repos" data-mode="{d0["mode"]}">'
        '<div class="md-g">'
        f'<div class="md-scene"><canvas class="md-cv" role="img" aria-label="{E(o["aria"])}"></canvas>'
        f'<p class="md-aide" hidden>{E(o["aide_dessin"])}</p>'
        f'<button type="button" class="md-pe" aria-pressed="false" aria-label="{E(o["plein"])}" title="{E(o["plein"])}">{PE}</button></div>'
        '<p class="md-info"><span class="md-i1"></span></p>'
        f'<div class="md-cmd"><button type="button" class="ot-btn md-go">{E(o["commencer"])}</button>'
        f'<button type="button" class="ot-btn2 md-stop" hidden>{E(o["arreter"])}</button></div>'
        '<div class="md-act">'
        + mini('md-nouveau md-c', 'nouveau', o['nouveau'])
        + mini('md-annuler md-d', 'annuler', o['annuler'], ' disabled')
        + mini('md-effacer md-d', 'effacer', o['effacer'], ' disabled')
        + mini('md-enr', 'enr', o['enregistrer'])
        + mini('md-part md-c', 'part', o['partager_m']) +
        '</div>'
        '<span class="ot-sr md-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        '<div class="md-r">'
        f'<fieldset><legend class="ot-k">{E(o["mode"])}</legend><div class="ot-seg md-modes" role="radiogroup">{modes}</div>'
        f'<p class="md-prudence">{E(o["prudence"])}</p></fieldset>'
        f'<fieldset><legend class="ot-k">{E(o["palette"])}</legend><div class="ot-seg md-pals" role="radiogroup">{pals}</div></fieldset>'
        '<div class="md-dessin md-d">'
        f'<fieldset><legend class="ot-k">{E(o["symetrie"])}</legend><div class="ot-seg" role="radiogroup">{syms}</div></fieldset>'
        f'<fieldset><legend class="ot-k">{E(o["trait"])}</legend><div class="ot-seg" role="radiogroup">{traits}</div>'
        f'<div class="ot-seg" style="margin-top:8px"><input type="checkbox" id="md-miroir" checked><label for="md-miroir">{E(o["miroir"])}</label></div></fieldset>'
        '</div>'
        f'<fieldset><legend class="ot-k">{E(o["duree"])}</legend><div class="ot-seg" role="radiogroup">{durees}</div></fieldset>'
        f'<fieldset><legend class="ot-k">{E(o["son"])}</legend><div class="ot-seg md-sons" role="radiogroup">{sons}</div>'
        f'<label class="md-vol"><span>{E(o["volume"])}</span><input type="range" class="ot-range" min="0" max="100" value="70"></label></fieldset>'
        '</div>'
        f'<div class="md-fin" tabindex="-1" hidden><p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h md-fin-t"></p>'
        '<ul class="md-stats"><li class="md-s1"></li><li class="md-s2"></li><li class="md-s3"></li></ul>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><div class="md-cmd"><button type="button" class="ot-btn2 md-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button></div>'
        + meds + c.bloc_app(o['fin_app'], 'fin') + '</div></div>')


def donnees(c):
    o = c.o
    return {'mandala': {'modes': MODES, 'palettes': PALETTES, 'durees': DUREES, 'sons': SONS, 'syms': SYMS, 'traits': TRAITS,
                        'epaisseurs': EPAISSEURS, 'graine': GRAINE, 'defaut': DEFAUT},
            't': dict({k: o[k] for k in ('commencer', 'reprendre', 'pauser', 'en_pause', 'reste', 'plein', 'quitter', 'fin_tn',
                                          'stats_min', 'stats_mode', 'stats_ici', 'image_ok', 'efface_ok', 'rien', 'aria_m', 'aria_d',
                                          'partage_m', 'dire_debut', 'dire_fin', 'dire_pause')},
                      modes=o['modes'], palettes=o['palettes'], consignes=o['consignes'])}
