# -*- coding: utf-8 -*-
"""Bruit blanc et sons relaxants (08-12-2026) : un mélangeur d'ambiances. 16 sons en tuiles : les 13 boucles du dépôt
(assets/outils/sons/<nom>.mp3, icônes assets/outils/icones/<nom>.webp) et trois bruits fabriqués en direct dans le
navigateur (blanc, rose, brun : aucun fichier, icônes SVG ci-dessous). Un toucher allume ou éteint un son, un curseur règle
son volume ; volume général, minuterie d'arrêt (15 à 90 min, fondu de 30 s), mélanges prêts, mélange partageable par
l'adresse (#pluie=60,feu=40), dernier mélange gardé dans le navigateur.
Script : assets/outils/sons.js. Textes : _tools/outils/sons_<langue>.json (clé « outil »).

Niveaux : chaque boucle est ramenée à -18 LUFS à plein volume (NIV, en dB, mesuré le 08-12 avec ffmpeg ebur128 sur les
fichiers du dépôt ; le feu, fait de crépitements, à -20 LUFS : ses crêtes saturent alors sur 0,016 % des échantillons
seulement, à fond). Les bruits sont calibrés dans le script (même cible ; le blanc, plus dur à l'oreille, à -20 LUFS) :
~/Documents/outils-meditadream-0812/travail/sons/calibrer_bruits.py.

Crédits : les boucles « océan » et « forêt » sont sous licence CC BY 4.0 (titre, auteur, source et licence obligatoires) ;
les autres sont CC0, « f432 » et « f528 » sont d'Edouard. La liste (avec ses liens) est posée dans la section « credits » de
l'article : le texte riche des sections n'accepte que des liens internes, d'où le champ « _avant » (HTML tel quel, placé
par section_outil() juste après le titre), rempli ici avant que la page ne dessine ses sections."""
import math
import random

JS = ['commun', 'sons']
BRUITS = ['blanc', 'rose', 'brun']
NATURE = ['pluie', 'ocean', 'riviere', 'foret', 'oiseaux', 'nuit', 'feu']
VIBRATIONS = ['bols', 'carillons', 'monocorde', 'aum', 'f432', 'f528']
BOUCLES = NATURE + VIBRATIONS
GROUPES = [('bruits', BRUITS), ('nature', NATURE), ('vibrations', VIBRATIONS)]
# Correction de niveau de chaque boucle (dB) : -18 LUFS à plein volume (feu : -20 LUFS)
NIV = {'pluie': 0.1, 'ocean': 2.5, 'riviere': -1.0, 'foret': 3.3, 'oiseaux': -2.6, 'nuit': 4.7, 'feu': 8.2,
       'bols': -0.1, 'carillons': -3.0, 'monocorde': -0.2, 'aum': 0.6, 'f432': 1.0, 'f528': 1.0}
# Échelle des bruits fabriqués (sortie brute du générateur → -20 / -18 / -18 LUFS)
ECHELLE = {'blanc': 0.085, 'rose': 0.0527, 'brun': 1.86}
DEFAUT = 60          # volume d'un son allumé pour la première fois (0 à 100)
MAITRE = 80          # volume général de départ
MINUTERIES = [0, 15, 30, 60, 90]
# Mélanges prêts (noms dans chaque langue : clé « melanges » des textes)
MELANGES = [
    ('pluie-foret', {'pluie': 60, 'foret': 45}),
    ('feu-etoiles', {'feu': 70, 'nuit': 35}),
    ('concentration', {'brun': 60}),
    ('grand-large', {'ocean': 65, 'rose': 15}),
    ('aube', {'oiseaux': 55, 'riviere': 35}),
    ('nuit-ete', {'nuit': 55, 'riviere': 25}),
    ('temple', {'bols': 45, 'aum': 30, 'pluie': 20}),
    ('cocon', {'rose': 45, 'pluie': 35}),
]
# Sources des boucles : (titre, auteur, numéro Freesound, licence) ; None = création d'Edouard pour MeditaDream
CREDITS = {
    'ocean': ('oceanwavescrushing', 'Luftrum', 'Luftrum/sounds/48412', 'by'),
    'foret': ('Park Forest Loonse en Drunense Duinen Netherlands', 'klankbeeld', 'klankbeeld/sounds/810428', 'by'),
    'pluie': ('Rain Sound and Rainforest', 'INNORECORDS', 'INNORECORDS/sounds/457447', '0'),
    'riviere': ('stream2.wav', 'gluckose', 'gluckose/sounds/333987', '0'),
    'oiseaux': ('5AM Forest Dawn Chorus.wav', 'sertuser', 'sertuser/sounds/661914', '0'),
    'nuit': ('nightingale and frog', 'bruno.auzet', 'bruno.auzet/sounds/852683', '0'),
    'feu': ('fire_crackling.wav', 'ceich93', 'ceich93/sounds/263864', '0'),
    'bols': ('Serene Crystal Singing Bowls', 'RedwoodRunner', 'redwoodrunner/sounds/460416', '0'),
    'carillons': ('AMBIENT Relaxing space chimes', 'DJScreechingPossum', 'DJScreechingPossum/sounds/695879', '0'),
    'monocorde': ('Monochord 136,10Hz', 'xavip2p', 'xavip2p/sounds/416767', '0'),
    'aum': ('AUM_02_528Hz.mp3', 'Lamat', 'Lamat/sounds/145785', '0'),
}
CC_BY = {'fr': 'https://creativecommons.org/licenses/by/4.0/deed.fr', 'en': 'https://creativecommons.org/licenses/by/4.0/',
         'es': 'https://creativecommons.org/licenses/by/4.0/deed.es'}
CC_0 = {'fr': 'https://creativecommons.org/publicdomain/zero/1.0/deed.fr', 'en': 'https://creativecommons.org/publicdomain/zero/1.0/',
        'es': 'https://creativecommons.org/publicdomain/zero/1.0/deed.es'}
SEANCES_FIN = ['visual04', 'tradi05', 'corpsc03']

CSS = """
.so{display:grid;gap:22px}
.so-console{display:grid;grid-template-columns:auto minmax(0,1fr) minmax(0,250px);align-items:center;gap:14px 22px;padding:16px 20px;border-radius:24px;
 border:1px solid rgba(var(--acc-rgb),.34);background:linear-gradient(120deg,rgba(var(--acc-rgb),.11),rgba(255,255,255,.015) 62%)}
.so-play{position:relative;display:grid;place-items:center;width:70px;height:70px;border:0;border-radius:50%;cursor:pointer;color:#161122;
 background:linear-gradient(135deg,#F3D9A4,#b8934f);box-shadow:0 14px 34px -14px rgba(212,175,106,.85);transition:filter .15s,transform .15s}
.so-play:hover{filter:brightness(1.07)}.so-play:active{transform:scale(.97)}
.so-play svg{width:28px;height:28px}
.so-play .pa,.so[data-joue="1"] .so-play .pl{display:none}.so[data-joue="1"] .so-play .pa{display:block}
.so-play[disabled]{opacity:.4;cursor:default;box-shadow:none}
.so[data-attend="1"] .so-play::after{content:"";position:absolute;inset:-7px;border-radius:50%;border:2px solid rgba(243,217,164,.65);animation:so-appel 2.4s ease-out infinite}
@keyframes so-appel{0%{transform:scale(.9);opacity:.9}100%{transform:scale(1.28);opacity:0}}
.so-etat{min-width:0}
.so-etat .ot-k{margin:0 0 4px}
.so-st{margin:0;font:600 clamp(20px,2.3vw,24px)/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.so-min{display:inline-flex;align-items:center;gap:7px;margin:6px 0 0;font:500 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgb(var(--acc-rgb));font-variant-numeric:tabular-nums}
.so-min::before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor;box-shadow:0 0 10px currentColor}
.so-maitre{display:grid;gap:2px;font-size:13.5px;color:var(--muted)}
.so-reg{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:14px 24px}
.so-reg fieldset{border:0;margin:0;padding:0;min-width:0}
.so-reg legend{padding:0;margin:0 0 9px}
.so-act{display:flex;flex-wrap:wrap;gap:8px}
.so-act .ot-btn2{min-height:44px;padding:0 17px;font-size:14.5px}
.so-act .ot-btn2[disabled]{opacity:.4;cursor:default;border-color:rgba(255,255,255,.2);color:var(--muted)!important;background:none}
.so-act svg{width:17px;height:17px}
.so-fin{padding:20px clamp(16px,3vw,28px) 22px;border-radius:24px;border:1px solid rgba(212,175,106,.42);background:radial-gradient(90% 120% at 50% 0%,rgba(212,175,106,.13),rgba(255,255,255,.015) 70%);outline:none;text-align:center}
.so-fin .ot-h{font-size:clamp(26px,3.2vw,34px)}
.so-fin .ot-p{max-width:52ch;margin-left:auto;margin-right:auto}
.so-fin-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:0 0 6px}
.so-fin .ot-r-t,.so-fin .ot-med,.so-fin .ot-r-app{text-align:left}
.so-fin .ot-r-app{max-width:680px;margin:16px auto 0}
.so-bloc>.ot-k{display:flex;align-items:center;gap:10px}
.so-bloc>.ot-k::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,rgba(212,175,106,.35),rgba(212,175,106,0))}
.so-mel ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.so-m{display:flex;align-items:center;gap:12px;width:100%;height:100%;min-height:60px;box-sizing:border-box;padding:9px 12px;border-radius:18px;cursor:pointer;text-align:left;
 border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03);color:var(--ink);font:500 14px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:border-color .15s,background .15s}
.so-m:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.06)}
.so-m[aria-pressed=true]{border-color:var(--gold);background:rgba(212,175,106,.13);color:#fff7e8}
.so-mi{display:flex;flex:none;padding-left:8px}
.so-mi img,.so-mi svg{display:block;width:32px;height:32px;margin:0 0 0 -8px;border:0;border-radius:50%;background:#211f3a;box-shadow:0 0 0 2px #17162d}
.so-tu{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(126px,1fr));gap:10px}
.so-t{position:relative;display:flex;flex-direction:column;align-items:stretch;gap:2px;padding:10px 10px 4px;border-radius:22px;
 border:1px solid rgba(255,255,255,.1);background:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.012));transition:border-color .25s,background .25s,box-shadow .25s}
.so-t.on{border-color:rgba(var(--acc-rgb),.62);background:radial-gradient(120% 85% at 50% 0%,rgba(var(--acc-rgb),.17),rgba(255,255,255,.02) 72%);
 box-shadow:0 0 0 1px rgba(var(--acc-rgb),.12),0 16px 36px -22px rgba(var(--acc-rgb),.9)}
.so-b{display:flex;flex-direction:column;align-items:center;gap:8px;width:100%;padding:6px 2px 4px;border:0;border-radius:16px;background:none;cursor:pointer;
 color:var(--muted);font:500 14px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;text-align:center}
.so-b:hover{color:#fff7e8}
.so-t.on .so-b{color:#fff7e8}
.so-ic{position:relative;display:grid;place-items:center;width:66px;height:66px}
.so-ic img,.so-ic svg{position:relative;z-index:1;display:block;width:58px;height:58px;margin:0;border:0;filter:saturate(.7) brightness(.82);transition:filter .3s,transform .3s}
.so-t.on .so-ic img,.so-t.on .so-ic svg{filter:none}
.so-ic::before,.so-ic::after{content:"";position:absolute;inset:3px;border-radius:50%;border:1.5px solid rgba(var(--acc-rgb),.7);opacity:0;pointer-events:none}
.so-ic i{position:absolute;inset:-6px;border-radius:50%;opacity:0;background:radial-gradient(circle,rgba(var(--acc-rgb),.38),rgba(var(--acc-rgb),0) 68%);transition:opacity .4s}
.so-t.on .so-ic i{opacity:calc(.25 + var(--niv,.5) * .75);animation:so-souffle var(--d,6s) ease-in-out infinite}
.so-t.on .so-ic::before,.so-t.on .so-ic::after{animation:so-onde var(--d,6s) cubic-bezier(.2,.6,.35,1) infinite}
.so-t.on .so-ic::after{animation-delay:calc(var(--d,6s) / -2)}
.so-t.on .so-ic img,.so-t.on .so-ic svg{animation:so-pouls var(--d,6s) ease-in-out infinite}
@keyframes so-onde{0%{transform:scale(.82);opacity:calc(.2 + var(--niv,.5) * .7)}100%{transform:scale(calc(1.08 + var(--niv,.5) * .5));opacity:0}}
@keyframes so-souffle{0%,100%{transform:scale(.86)}50%{transform:scale(calc(1 + var(--niv,.5) * .18))}}
@keyframes so-pouls{0%,100%{transform:scale(1)}50%{transform:scale(calc(1 + var(--niv,.5) * .045))}}
.so-t.charge .so-ic::before{opacity:1;border-color:rgba(243,217,164,.18);border-top-color:#F3D9A4;animation:so-tourne .9s linear infinite}
@keyframes so-tourne{to{transform:rotate(360deg)}}
.so-n{display:block;min-height:2.5em;display:flex;align-items:center;justify-content:center}
.so-v.ot-range{height:36px;opacity:.38;transition:opacity .2s}
.so-t.on .so-v.ot-range,.so-v.ot-range:focus-visible,.so-t:hover .so-v.ot-range{opacity:1}
.so-defs{position:absolute;width:0;height:0;overflow:hidden}
.so-pied{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px 18px;margin:0;font-size:13px;line-height:1.5;color:var(--dim)}
.so-pied a{color:var(--gold)}
.so-clav kbd{display:inline-block;min-width:1.6em;padding:1px 6px;border:1px solid rgba(255,255,255,.22);border-bottom-width:2px;border-radius:6px;font:600 11.5px/1.5 'Avenir Next',sans-serif;color:var(--ink);text-align:center}
@media(hover:none){.so-clav{display:none}}
.pl-art .so-cred{list-style:none;padding:0;margin:14px 0;display:grid;gap:8px}
.pl-art .so-cred li{margin:0;padding:10px 14px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.02);font-size:15px;line-height:1.55}
.pl-art .so-cred li::before{display:none}
.pl-art .so-cred b{color:#fff7e8;font-weight:600}
.pl-art .so-cred a{color:var(--gold)}
@media(max-width:900px){.so-mel ul{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:820px){.so-console{grid-template-columns:auto minmax(0,1fr)}.so-maitre{grid-column:1/-1}}
@media(max-width:560px){.so{gap:18px}.so-console{padding:14px 14px 10px;gap:10px 14px}.so-play{width:62px;height:62px}
 .so-tu{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.so-m{min-height:56px;padding:8px 10px;gap:9px;font-size:13.5px}
 .so-mi img,.so-mi svg{width:28px;height:28px}.so-reg{gap:12px}.so-reg fieldset{width:100%}
 .so-reg .ot-seg{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px}
 .so-reg .ot-seg label{min-height:40px;padding:0 3px;font-size:13px;white-space:nowrap}
 .so-act{width:100%;display:grid;grid-template-columns:1fr 1fr}.so-act .ot-btn2{justify-content:center;padding:0 10px}}
@media(prefers-reduced-motion:reduce){.so-t.on .so-ic::before,.so-t.on .so-ic::after,.so-t.on .so-ic i,.so-t.on .so-ic img,.so-t.on .so-ic svg,
 .so[data-attend="1"] .so-play::after{animation:none}.so-t.on .so-ic::before{opacity:calc(.15 + var(--niv,.5) * .5);transform:scale(1.12)}}
"""

PLAY = '<svg class="pl" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5.2v13.6a1 1 0 0 0 1.5.86l11-6.8a1 1 0 0 0 0-1.72l-11-6.8A1 1 0 0 0 8 5.2z" fill="currentColor"/></svg>'
PAUSE = '<svg class="pa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="6.5" y="5" width="4" height="14" rx="1.3" fill="currentColor"/><rect x="13.5" y="5" width="4" height="14" rx="1.3" fill="currentColor"/></svg>'
I_PART = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4.1M8.2 13.2l7.6 4.1"/></svg>'
I_RAZ = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'


# ───────── icônes des trois bruits (dessinées pour le site, assorties aux icônes des boucles : un objet rond, ombré) ─────────
def _statique(y, amp, n, graine):
    r = random.Random(graine)
    return 'M' + ' L'.join(f'{9 + 46 * i / n:.1f} {y + r.uniform(-amp, amp):.2f}' for i in range(n + 1))


def _onde(y, amp, periodes, phase=0.0, harm=0.0):
    pts = []
    for i in range(93):
        x = 9 + 46 * i / 92
        t = (x - 9) / 46 * periodes * 2 * math.pi + phase
        pts.append(f'{x:.1f} {y + amp * math.sin(t) + harm * math.sin(3.1 * t + 1):.2f}')
    return 'M' + ' L'.join(pts)


ORBES = {   # couleurs (centre, milieu, bord), couleur et épaisseur des ondes, tracés
    'blanc': ('#ffffff', '#ece8f2', '#8f88a8', '#a88447', 1.05, [_statique(y, 3.3, 30, 11 + k) for k, y in enumerate((20.5, 29.5, 38.5))]),
    'rose': ('#fff0f3', '#f2b3c3', '#9c4f69', '#fff6e8', 1.3, [_onde(y, 2.6, 2.6, k * 1.1, .9) for k, y in enumerate((21, 30, 39))]),
    'brun': ('#f6cf96', '#b97a3f', '#4f2b14', '#ffe6bd', 1.6, [_onde(y, 4.2, 1.15, k * 2.0) for k, y in enumerate((24, 36))]),
}


def defs_svg():
    """Sprite caché : dégradés et symboles des trois bruits (réutilisés par les tuiles et les mélanges prêts)."""
    defs, syms = [], []
    for nom, (c1, c2, c3, trait, ep, chemins) in ORBES.items():
        defs.append(f'<radialGradient id="so-gr-{nom}" cx="36%" cy="28%" r="80%"><stop offset="0" stop-color="{c1}"/>'
                    f'<stop offset=".55" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/></radialGradient>'
                    f'<clipPath id="so-cl-{nom}"><circle cx="32" cy="30" r="21.4"/></clipPath>')
        syms.append(f'<symbol id="so-i-{nom}" viewBox="0 0 64 64"><ellipse cx="32" cy="57" rx="15" ry="3.2" fill="#000" opacity=".32"/>'
                    f'<circle cx="32" cy="30" r="22" fill="url(#so-gr-{nom})"/>'
                    f'<g clip-path="url(#so-cl-{nom})" fill="none" stroke="{trait}" stroke-width="{ep}" stroke-linecap="round" stroke-linejoin="round" opacity=".8">'
                    + ''.join(f'<path d="{d}"/>' for d in chemins) + '</g>'
                    f'<circle cx="32" cy="30" r="22" fill="none" stroke="#D4AF6A" stroke-width="1.3" opacity=".9"/>'
                    f'<ellipse cx="24.5" cy="19.5" rx="7.5" ry="4" fill="#fff" opacity=".42" transform="rotate(-32 24.5 19.5)"/></symbol>')
    return (f'<svg class="so-defs" aria-hidden="true" focusable="false"><defs>{"".join(defs)}</defs>{"".join(syms)}</svg>')


def image(cle, taille=58, c=None):
    if cle in BRUITS:
        return f'<svg viewBox="0 0 64 64" width="{taille}" height="{taille}" aria-hidden="true" focusable="false"><use href="#so-i-{cle}"/></svg>'
    return c.icone_son(cle, c.o['noms'][cle], taille)


def credits_html(c):
    """Liste des crédits (liens externes) pour la section « credits » de l'article."""
    o, E, L = c.o, c.E, c.lang
    lien = lambda h, t: f'<a href="{h}" rel="nofollow noopener" target="_blank">{E(t)}</a>'
    noms = o['noms']
    dp = '\u00a0:' if L == 'fr' else ':'   # deux-points (insécable en français : ce texte ne passe pas par typo)
    lis = []
    for k in ('ocean', 'foret'):
        t, a, fs, _ = CREDITS[k]
        lis.append(f'<li><b>{E(noms[k])}</b>{dp} ')
        lis[-1] += (f'{E(o["cred_ti"].format(t=t))} {E(o["cred_par"])} {E(a)}, {lien("https://freesound.org/people/" + fs + "/", "Freesound")}, '
                    f'{lien(CC_BY[L], o["cred_by"])}. {E(o["cred_modif"])}</li>')
    zero = []
    for k in ('pluie', 'riviere', 'oiseaux', 'nuit', 'feu', 'bols', 'carillons', 'monocorde', 'aum'):
        t, a, fs, _ = CREDITS[k]
        zero.append(f'{E(noms[k])} ({lien("https://freesound.org/people/" + fs + "/", a)})')
    lis.append(f'<li><b>{E(o["cred_cc0_t"])}</b>{dp} {", ".join(zero)}. {lien(CC_0[L], o["cred_cc0"])}.</li>')
    lis.append(f'<li><b>{E(o["cred_ed_t"])}</b>{dp} {E(o["cred_ed"])}</li>')
    lis.append(f'<li><b>{E(o["cred_br_t"])}</b>{dp} {E(o["cred_br"])}</li>')
    return f'<p>{E(o["cred_p"])}</p><ul class="so-cred">{"".join(lis)}</ul>'


def widget(c):
    o, E = c.o, c.E
    noms = o['noms']
    # crédits dans l'article (voir l'en-tête du module)
    for x in c.d.get('sections', []):
        if x.get('id') == 'credits':
            x['_avant'] = credits_html(c)
    duree = lambda i: f'{5.2 + (i * 0.77) % 2.6:.2f}s'   # chaque tuile respire à son rythme
    tuiles, i = '', 0
    for g, ids in GROUPES:
        lis = ''
        for k in ids:
            lis += (f'<li class="so-t" data-s="{k}" style="--d:{duree(i)}"><button type="button" class="so-b" aria-pressed="false">'
                    f'<span class="so-ic"><i></i>{image(k, 58, c)}</span><span class="so-n">{E(noms[k])}</span></button>'
                    f'<input class="ot-range so-v" type="range" min="0" max="100" step="1" value="{DEFAUT}" style="--v:{DEFAUT}%" '
                    f'aria-label="{E(o["vol_de"].format(s=noms[k]))}"></li>')
            i += 1
        tuiles += f'<div class="so-bloc so-g"><p class="ot-k">{E(o["groupes"][g])}</p><ul class="so-tu">{lis}</ul></div>'
    mel = ''.join(
        f'<li><button type="button" class="so-m" data-m="{k}" aria-pressed="false"><span class="so-mi">'
        + ''.join(image(s, 32, c) for s in mx) + f'</span><span>{E(o["melanges"][k])}</span></button></li>' for k, mx in MELANGES)
    minut = ''.join(
        f'<input type="radio" name="so-min" id="so-min-{v}" value="{v}"' + (' checked' if v == 0 else '')
        + f'><label for="so-min-{v}">{E(o["minuteries"][str(v)])}</label>' for v in MINUTERIES)
    return (
        f'<div class="so" data-joue="0" data-attend="0">{defs_svg()}'
        f'<div class="so-console"><button type="button" class="so-play" aria-label="{E(o["ecouter"])}" disabled>{PLAY}{PAUSE}</button>'
        f'<div class="so-etat"><p class="ot-k">{E(o["console_k"])}</p><p class="so-st">{E(o["st_vide"])}</p><p class="so-min" hidden></p></div>'
        f'<label class="so-maitre"><span>{E(o["maitre"])}</span><input class="ot-range so-mv" type="range" min="0" max="100" step="1" value="{MAITRE}" style="--v:{MAITRE}%"></label></div>'
        f'<div class="so-reg"><fieldset><legend class="ot-k">{E(o["minuterie"])}</legend><div class="ot-seg" role="radiogroup">{minut}</div></fieldset>'
        f'<div class="so-act"><button type="button" class="ot-btn2 so-part" disabled>{I_PART}{E(o["partager"])}</button>'
        f'<button type="button" class="ot-btn2 so-raz" disabled>{I_RAZ}{E(o["raz"])}</button></div></div>'
        f'<div class="so-fin" tabindex="-1" hidden><p class="ot-k so-fin-k"></p><p class="ot-h so-fin-t"></p><p class="ot-p so-fin-p"></p>'
        f'<div class="so-fin-cmd"><button type="button" class="ot-btn so-relance">{E(o["relancer"])}</button>'
        f'<button type="button" class="ot-btn2 so-fermer">{E(o["fermer"])}</button></div>'
        f'<p class="ot-r-t">{E(o["fin_seances"])}</p>{c.seances(SEANCES_FIN, o.get("fin_pq"))}'
        + c.bloc_app(o['fin_app'], 'fin') + '</div>'
        f'<div class="so-bloc so-mel"><p class="ot-k">{E(o["melanges_t"])}</p><ul>{mel}</ul></div>'
        f'{tuiles}'
        f'<p class="so-pied"><span class="so-clav"><kbd>{E(o["k_espace"])}</kbd> {E(o["k_play"])}</span>'
        f'<span>{E(o["prive"])} <a href="#credits">{E(o["credits_l"])}</a></span></p>'
        '<span class="ot-sr so-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>')


def donnees(c):
    o = c.o
    return {'sons': {'bruits': BRUITS, 'boucles': BOUCLES, 'niv': NIV, 'echelle': ECHELLE, 'defaut': DEFAUT, 'maitre': MAITRE,
                     'melanges': dict(MELANGES)},
            't': dict({k: o[k] for k in ('ecouter', 'pauser', 'st_vide', 'st_pret', 'st_pret1', 'st_joue', 'st_joue1', 'st_pause',
                                         'st_partage', 'arret_dans', 'fondu', 'allume', 'eteint', 'erreur', 'partage_t', 'fin_k',
                                         'fin_t', 'pause_k', 'pause_t', 'ecoute_de', 'dire_melange', 'duree_m', 'duree_h', 'duree_hm')},
                      noms=o['noms'], melanges=o['melanges'])}


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o['aria'], 'applicationCategory': 'MultimediaApplication', 'operatingSystem': 'Web',
             'inLanguage': c.lang, 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
