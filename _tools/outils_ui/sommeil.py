# -*- coding: utf-8 -*-
"""Test sommeil (11-12-2026) : dix questions sur les habitudes autour de la nuit (horaires, écrans, caféine, rituel, chambre…),
chaque réponse vaut de 0 à 3 points, quatre profils nommés avec douceur. Le résultat dessine une « carte du sommeil » : une lune
par habitude (nouvelle lune → pleine lune), trois points forts et trois pistes, puis des outils du site et des séances de l'app.
NON MÉDICAL : questions écrites pour le site (aucune échelle clinique reprise), rien n'est envoyé, seul le dernier résultat
reste dans le navigateur. Moteur : assets/outils/parcours.js (mode « score ») ; carte, forts et pistes, icône de chaque
question : assets/outils/sommeil.js (MDO_PC). Textes : _tools/outils/sommeil_<langue>.json (clé « outil »)."""
import re

JS = ['commun', 'sommeil', 'parcours']
# Habitudes dans l'ordre du quiz ; dans chaque question, les quatre réponses vont de la plus favorable (3) à la moins (0)
QUESTIONS = ['horaires', 'duree', 'ecrans', 'cafeine', 'rituel', 'chambre', 'pensees', 'siestes', 'lumiere', 'mouvement']
# Profils : (score maximal, clé)
PALIERS = [(11, 'chouchouter'), (19, 'consolider'), (25, 'bonnes'), (30, 'belles')]
# Séances de l'app conseillées à chaque profil (catalogue ~/Documents/outils-meditadream-0812/catalogue.txt)
SEANCES = {'chouchouter': ['corpsc03', 'appren01', 'corps05', '4minut05'], 'consolider': ['reves02', 'corps01', 'tradi10', 'corpsc03'],
           'bonnes': ['reves02', 'visual07', 'tradi10', 'corpsc03'], 'belles': ['visual04', 'visual07', 'reves02', 'tradi10']}
# Outils du site proposés dans le résultat (adresse du plan tant que la page n'est pas construite) et leur couleur
OUTILS = ['bodyscan', 'sons', 'calcsommeil']
PLAN = {'bodyscan': {'fr': '/fr/outils/body-scan-guide.html', 'en': '/en/tools/guided-body-scan.html', 'es': '/es/herramientas/body-scan-guiado.html'},
        'sons': {'fr': '/fr/outils/bruit-blanc-sons-relaxants.html', 'en': '/en/tools/white-noise-nature-sounds.html',
                 'es': '/es/herramientas/ruido-blanco-sonidos-relajantes.html'},
        'calcsommeil': {'fr': '/fr/outils/calculateur-de-sommeil.html', 'en': '/en/tools/sleep-calculator.html',
                        'es': '/es/herramientas/calculadora-de-sueno.html'}}
ACC = {'bodyscan': '160,140,255', 'sons': '110,200,230', 'calcsommeil': '142,167,255'}
# Phase de lune de chaque valeur (part éclairée)
PHASES = [0, .3, .7, 1]
# Icône au trait de chaque habitude (viewBox 32)
ICO = {
    'horaires': '<circle cx="16" cy="16" r="11"/><path d="M16 9.5V16l4.2 2.6"/>',
    'duree': '<path d="M9 4.5h14M9 27.5h14M10.5 4.5c0 6.2 5.5 7.4 5.5 11.5s-5.5 5.3-5.5 11.5M21.5 4.5c0 6.2-5.5 7.4-5.5 11.5s5.5 5.3 5.5 11.5"/><path d="M13.2 24.5h5.6"/>',
    'ecrans': '<rect x="10" y="4" width="12" height="24" rx="2.6"/><path d="M14.5 24.4h3"/><path d="M22.5 9.5l4.5-3M22.5 13.5h5"/>',
    'cafeine': '<path d="M6 13h16v6a6 6 0 0 1-6 6h-4a6 6 0 0 1-6-6z"/><path d="M22 15h1.6a3 3 0 0 1 0 6H22"/><path d="M11 4.5c-1.1 1.4 1.1 2.6 0 4.2M16 4.5c-1.1 1.4 1.1 2.6 0 4.2"/><path d="M5 28h18"/>',
    'rituel': '<path d="M12.5 14h7v13h-7z"/><path d="M16 14v-2.2"/><path d="M16 4.5c2.3 2.5 2.3 4.7 0 6.1-2.3-1.4-2.3-3.6 0-6.1z"/><path d="M8.5 27.5h15"/>',
    'chambre': '<path d="M4 25V10M4 20h24v5M28 20v-3.2a4 4 0 0 0-4-4H14.5V20"/><circle cx="9.3" cy="15.6" r="2.4"/><path d="M21 4.8a3.6 3.6 0 1 0 4.4 4.6 3 3 0 0 1-4.4-4.6z"/>',
    'pensees': '<path d="M10 21.5a5 5 0 0 1-.7-9.9 7 7 0 0 1 13.4-.8 5.4 5.4 0 0 1 .3 10.7z"/><circle cx="11.5" cy="25.6" r="1.3"/><circle cx="8" cy="28.4" r=".9"/>',
    'siestes': '<path d="M7 10h6.5L7 18h6.5M16.5 15.5h4.6l-4.6 5.5h4.6M22.5 6h3.8l-3.8 4.4h3.8"/>',
    'lumiere': '<path d="M4 22.5h24M9.2 22.5a6.8 6.8 0 0 1 13.6 0"/><path d="M16 9v3M8.4 12.4l2 2M23.6 12.4l-2 2M5.4 17.8h2.2M24.4 17.8h2.2"/><path d="M9 27h14"/>',
    'mouvement': '<circle cx="18" cy="5.8" r="2.4"/><path d="M17 10.2l-3.2 7 4.2 3.4 1.6 7.4M13.8 17.2l-3.6 10.3M16.6 11.6l4.4 3.6 3.6-.9M16.2 11.4l-4.7 2.3-1.6 3.8"/>',
}

CSS = """
.sm{position:relative}
.sm .ot-pc-intro{padding-top:0}
/* accueil : un cycle de lune sur un arc, des étoiles qui scintillent */
.sm-deco{position:relative;width:min(100%,360px);margin:0 auto 6px}
.sm-deco svg{display:block;width:100%;height:auto;overflow:visible}
.sm-ld{fill:rgba(16,18,44,.92);stroke:rgba(214,222,255,.28);stroke-width:1}
.sm-ll{fill:#f5e6bd}
.sm-deco .sm-pl .sm-ll,.sm-lu .v3 .sm-ll{filter:drop-shadow(0 0 6px rgba(255,236,190,.75))}
.sm-et{fill:#f3e9cf;animation:sm-scint 4.8s ease-in-out infinite;animation-delay:var(--d,0s)}
@keyframes sm-scint{0%,100%{opacity:.15}50%{opacity:.9}}
.sm-deco .sm-lune{animation:sm-flotte 7s ease-in-out infinite;animation-delay:var(--d,0s)}
@keyframes sm-flotte{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
/* questions : l'habitude du moment, dans un disque de nuit */
.sm-qd{display:flex;align-items:center;gap:12px;margin:2px 0 12px}
.sm-qdisc{position:relative;flex:none;width:50px;height:50px;border-radius:50%;color:#f5e6bd;
 background:radial-gradient(circle at 50% 32%,rgba(var(--acc-rgb),.32),rgba(20,22,52,.95) 72%);border:1px solid rgba(var(--acc-rgb),.45);
 box-shadow:0 0 22px rgba(var(--acc-rgb),.22)}
.sm-qi{position:absolute;left:13px;top:13px;width:24px;height:24px;opacity:0;transform:scale(.8);transition:opacity .45s ease,transform .45s ease}
.sm-qi.on{opacity:1;transform:none}
.sm-ql{font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
@media(min-width:620px){.sm .ot-pc-opts{grid-template-columns:repeat(2,minmax(0,1fr))}.sm .ot-pc-opts label{min-height:64px}}
/* résultat : la carte du sommeil */
.sm-carte{position:relative;margin:6px 0 20px;padding:18px 16px 16px;border-radius:22px;border:1px solid rgba(var(--acc-rgb),.28);overflow:hidden;
 background:radial-gradient(120% 70% at 50% 0%,rgba(var(--acc-rgb),.2),rgba(var(--acc-rgb),0) 60%),
 radial-gradient(circle at 2.6% 18%,rgba(255,244,214,.5) 0 1px,transparent 1.6px),radial-gradient(circle at 97.4% 34%,rgba(255,244,214,.45) 0 1px,transparent 1.6px),
 radial-gradient(circle at 2.6% 63%,rgba(255,244,214,.35) 0 1px,transparent 1.6px),radial-gradient(circle at 97.4% 80%,rgba(255,244,214,.3) 0 1px,transparent 1.6px),
 linear-gradient(180deg,#141838,#0d1029)}
.sm-carte .ot-r-t{margin:0 0 14px;text-align:center}
.sm-lunes{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:16px 8px}
.sm-lunes li{display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;opacity:0;transform:translateY(6px);
 animation:sm-apparait .6s ease forwards;animation-delay:calc(var(--i,0) * 70ms + .15s)}
@keyframes sm-apparait{to{opacity:1;transform:none}}
.sm-lu{display:block;flex:none}
.sm-lu svg{display:block;width:100%;height:100%;overflow:visible}
.sm-lunes .sm-lu{width:46px;height:46px}
.sm-c{font:500 12.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--ink)}
.sm-vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap}
.sm-leg{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 14px;list-style:none;padding:14px 0 0;margin:16px 0 0;border-top:1px solid rgba(255,255,255,.08)}
.sm-leg li{display:inline-flex;align-items:center;gap:7px;font:500 12.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim)}
.sm-leg .sm-lu{width:16px;height:16px}
.sm-sc{display:flex;justify-content:center;margin:0 0 14px}
.sm-sc span{display:inline-flex;align-items:baseline;gap:7px;padding:7px 16px;border-radius:99px;border:1px solid rgba(245,230,189,.24);
 background:rgba(245,230,189,.05);font:600 11.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
.sm-sc b{font:500 25px/1 'Cormorant Garamond',Georgia,serif;letter-spacing:0;color:#fff7e8;font-variant-numeric:lining-nums}
.sm-avant{margin:0 0 16px;text-align:center;font-size:14px;line-height:1.5;color:var(--dim)}
.sm-fp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:0 0 18px}
.sm-bloc{padding:4px 16px 14px;border-radius:18px;border:1px solid rgba(255,255,255,.09);background:rgba(255,255,255,.025)}
.sm-bloc.sm-f{border-color:rgba(245,230,189,.22);background:linear-gradient(180deg,rgba(245,230,189,.06),rgba(245,230,189,0))}
.sm-bloc.sm-p{border-color:rgba(var(--acc-rgb),.3);background:linear-gradient(180deg,rgba(var(--acc-rgb),.09),rgba(var(--acc-rgb),0))}
.sm-bloc .ot-r-t{margin:14px 0 10px}
.sm-bloc ul{list-style:none;padding:0;margin:0;display:grid;gap:12px}
.sm-bloc li{display:flex;gap:11px;align-items:flex-start;font-size:15px;line-height:1.5;color:var(--muted)}
.sm-bloc li .sm-lu{width:22px;height:22px;margin-top:1px}
.sm-bloc li b{display:block;color:#fff7e8;font-weight:600}
.sm-bloc .sm-vide{font-size:14.5px;line-height:1.5;color:var(--dim)}
.sm-note{display:flex;gap:12px;align-items:flex-start;margin:4px 0 20px;padding:13px 16px;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.35);
 background:rgba(var(--acc-rgb),.07);font-size:14.5px;line-height:1.55;color:var(--ink)}
.sm-note svg{flex:none;width:20px;height:20px;margin-top:1px;color:var(--accc)}
.sm-outils{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.sm-outils a{display:flex;align-items:center;gap:11px;height:100%;box-sizing:border-box;padding:11px 12px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(var(--acc-rgb),.32);background:linear-gradient(180deg,rgba(var(--acc-rgb),.08),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.sm-outils a:hover{border-color:rgba(var(--acc-rgb),.75);background:rgba(var(--acc-rgb),.12)}
.sm-oi{flex:0 0 40px;display:flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;color:rgb(var(--acc-rgb));
 border:1px solid rgba(var(--acc-rgb),.45);background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.24),rgba(var(--acc-rgb),.03) 70%)}
.sm-oi svg{width:22px;height:22px}
.sm-outils b{display:block;font:600 17.5px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sm-outils em{display:block;margin-top:2px;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--muted)}
@media(max-width:760px){.sm-outils,.sm-fp{grid-template-columns:1fr}}
@media(max-width:560px){
 .sm-lunes{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 10px}
 .sm-lunes li{flex-direction:row;text-align:left;gap:10px}
 .sm-lunes .sm-lu{width:34px;height:34px}}
@media(prefers-reduced-motion:reduce){.sm-et,.sm-deco .sm-lune{animation:none}.sm-et{opacity:.6}
 .sm-lunes li{animation:none;opacity:1;transform:none}.sm-qi{transition:none}}
"""


def lune(k, cx, cy, r, gauche=False):
    """Une lune : disque de nuit, part éclairée k (0 nouvelle lune → 1 pleine lune), croissante éclairée à droite."""
    f = lambda x: f'{x:.2f}'.rstrip('0').rstrip('.')
    out = f'<circle class="sm-ld" cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}"/>'
    if k >= .999:
        return out + f'<circle class="sm-ll" cx="{f(cx)}" cy="{f(cy)}" r="{f(r - .6)}"/>'
    if k <= .001:
        return out
    r2 = r - .6
    rx = abs(1 - 2 * k) * r2
    d = (f'M{f(cx)} {f(cy - r2)}A{f(r2)} {f(r2)} 0 0 1 {f(cx)} {f(cy + r2)}'
         f'A{f(rx)} {f(r2)} 0 0 {0 if k < .5 else 1} {f(cx)} {f(cy - r2)}Z')
    tr = f' transform="matrix(-1 0 0 1 {f(2 * cx)} 0)"' if gauche else ''
    return out + f'<path class="sm-ll" d="{d}"{tr}/>'


def lune_svg(v):
    """Lune seule (carte, légende, forts et pistes) pour une valeur de 0 à 3."""
    return (f'<svg viewBox="0 0 40 40" class="v{v}" aria-hidden="true" focusable="false">{lune(PHASES[v], 20, 20, 17)}</svg>')


def deco_svg():
    """Accueil : sept phases de lune sur un arc (croissante → pleine → décroissante) et quelques étoiles."""
    ks = [(.18, False), (.5, False), (.8, False), (1, False), (.8, True), (.5, True), (.18, True)]
    out = ''
    for i, (k, g) in enumerate(ks):
        x = 32 + i * 42.7
        y = 30 + 26 * ((i - 3) / 3) ** 2
        r = 17 if i == 3 else 12.5
        cls = 'sm-lune sm-pl' if i == 3 else 'sm-lune'
        out += f'<g class="{cls}" style="--d:{-i * .9:.1f}s">{lune(k, x, y, r, g)}</g>'
    et = [(14, 12, 1.1), (70, 8, .9), (118, 70, 1), (160, 6, 1.2), (205, 70, .9), (252, 9, 1), (306, 13, 1.1), (290, 74, .8), (40, 76, .8), (182, 86, .7)]
    st = ''.join(f'<circle class="sm-et" cx="{x}" cy="{y}" r="{r}" style="--d:{-i * .7:.1f}s"/>' for i, (x, y, r) in enumerate(et))
    return f'<svg viewBox="0 0 320 96" aria-hidden="true" focusable="false">{st}{out}</svg>'


def note_html(c):
    return ('<p class="sm-note"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true" focusable="false">'
            '<circle cx="12" cy="12" r="9.5"/><path d="M12 10.8v6M12 7.4v.2"/></svg><span>' + c.E(c.o['note']) + '</span></p>')


def outils_html(c):
    o = c.o; out = ''
    for k in OUTILS:
        h = c.chemin(k) or PLAN.get(k, {}).get(c.lang)
        if not h: continue
        nom, ligne = o['outils'][k]
        out += (f'<li><a href="{h}" style="--acc-rgb:{ACC[k]}"><span class="sm-oi">{c.icone(k)}</span>'
                f'<span><b>{c.E(nom)}</b><em>{c.E(ligne)}</em></span></a></li>')
    return f'<p class="ot-r-t">{c.E(o["outils_t"])}</p><ul class="sm-outils">{out}</ul>' if out else ''


def titre_html(c, t):
    return re.sub(r'\*\*(.+?)\*\*', r'<em>\1</em>', c.E(t))


def resultat(c, k):
    o, E = c.o, c.E
    P = o['profils'][k]
    leg = ''.join(f'<li><span class="sm-lu">{lune_svg(v)}</span>{E(o["etats"][v])}</li>' for v in (3, 2, 1, 0))
    carte = (f'<div class="sm-carte"><p class="ot-r-t">{E(o["carte_t"])}</p><ol class="sm-lunes" data-carte></ol>'
             f'<ul class="sm-leg" aria-hidden="true">{leg}</ul></div>')
    sc = f'<p class="sm-sc"><span><b>{{score}}</b> {E(c.cm["sur"])} {{max}}</span></p><p class="sm-avant" hidden></p>'
    fp = (f'<div class="sm-fp"><div class="sm-bloc sm-f"><p class="ot-r-t">{E(o["forts_t"])}</p><ul data-forts></ul></div>'
          f'<div class="sm-bloc sm-p"><p class="ot-r-t">{E(o["pistes_t"])}</p><ul data-pistes></ul></div></div>')
    extra = f'<p class="ot-r-p">{c.R(P["texte"])}</p>' + carte + sc + fp + note_html(c) + outils_html(c)
    return c.resultat(titre_html(c, P['titre']), '', (), SEANCES[k], o.get('pourquoi'), app_texte=o['app'], extra=extra, seances_t=o['seances_t'])


def widget(c):
    o = c.o
    html = c.parcours(o['intro_t'], o['intro_p'], o['commencer'], {k: resultat(c, k) for _, k in PALIERS}, o['meta'])
    deco = f'<div class="sm-deco" aria-hidden="true">{deco_svg()}</div>'
    ico = ''.join(f'<svg class="sm-qi" data-h="{k}" viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
                  f'stroke-linejoin="round" aria-hidden="true" focusable="false">{ICO[k]}</svg>' for k in QUESTIONS)
    qd = f'<div class="sm-qd" aria-hidden="true"><span class="sm-qdisc">{ico}</span><span class="sm-ql"></span></div>'
    html = html.replace('data-ecran="intro">', 'data-ecran="intro">' + deco, 1).replace('<fieldset>', qd + '<fieldset>', 1)
    return '<div class="sm">' + html + '</div>'


def donnees(c):
    o = c.o
    H = o['habitudes']
    qs = [{'id': q, 'q': H[q]['q'], 'options': [{'t': t, 'v': 3 - i} for i, t in enumerate(H[q]['options'])]} for q in QUESTIONS]
    return {'parcours': {'mode': 'score', 'questions': qs, 'partage': o['partage'],
                         'paliers': [{'max': hi, 'cle': k, 'nom': o['profils'][k]['nom']} for hi, k in PALIERS]},
            'sommeil': {'habitudes': {q: {k: H[q][k] for k in ('court', 'fort', 'piste')} for q in QUESTIONS},
                        'lunes': [lune_svg(v) for v in range(4)], 'etats': o['etats'], 'vide_forts': o['vide_forts'], 'vide_pistes': o['vide_pistes'],
                        'dp': ' : ' if c.lang == 'fr' else ': '},
            't': {k: o[k] for k in ('avant', 'auj', 'hier', 'jours', 'baisse', 'hausse', 'egal', 'pt', 'pts', 'voir_resultat', 'revoir')}}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
