# -*- coding: utf-8 -*-
"""Défi 21 jours (11-12-2026) : trois semaines pour lancer une habitude, en trois étapes (découvrir, approfondir, ancrer).
Même moteur que le défi 30 jours (assets/outils/defis.js, dessin de _tools/outils_ui/defis.py), réglé pour 21 jours :
ordre des cartes fixé (MODELE : 10 gestes du thème, 3 séances de l'app, 2 outils du site, 4 cartes d'habitude), grille en
trois semaines, médaille qui pousse (graine, pousse, jeune arbre, arbre en fleurs), bilans des jours 7, 14 et 21, note du
jour, carte de réussite. Chaque carte dit pourquoi le geste marche et ce qu'il entraîne.
Banque des gestes et libellés communs : _tools/outils/defis_<langue>.json ; textes propres : defi21_<langue>.json
(ils remplacent les libellés du même nom). Ce navigateur seulement : mdo_defi21 (séparé du défi 30 jours)."""
import json
import os

import defis

JS = ['commun', 'defis', 'defis/lumieres']
TXT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'outils')
# Ordre des 21 jours : semaine 1 (3 gestes), semaine 2 (4 gestes), semaine 3 (3 gestes) ; h0 à h3 = cartes d'habitude
MODELE = ['intro', 't', 'app', 't', 'outil', 't', 'h0',
          't', 'app', 't', 't', 'outil', 't', 'h1',
          'h2', 't', 'app', 't', 'h3', 't', 'fin']
CFG = {'durees': [21], 'defaut': 21, 'cle': 'defi21', 'fixe': 21, 'semaines': True, 'plante': True, 'modele': MODELE,
       'suite': ['defis', 'programme', 'app']}

CSS = defis.CSS + """
.df[data-mode="21"]{--df-out:#8ec9ea}
.df-f>.ot-k{margin:0 0 16px}
.df-chemin{position:relative;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;max-width:780px;margin:0 auto;padding:0;list-style:none}
.df-chemin::before{content:"";position:absolute;left:17%;right:17%;top:34px;height:1px;background:linear-gradient(90deg,rgba(243,217,164,.2),rgba(var(--acc-rgb),.75),rgba(243,217,164,.2))}
.df-chemin li{position:relative;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center}
.df-ci{display:flex;align-items:center;justify-content:center;flex:none;width:68px;height:68px;border-radius:50%;color:#fff2dc;
 background:radial-gradient(circle at 50% 38%,rgba(255,226,170,.3),rgba(var(--acc-rgb),.14) 48%,rgba(16,14,34,.95) 74%);
 box-shadow:0 0 0 1px rgba(243,217,164,.6),0 0 0 4px rgba(243,217,164,.06),0 0 30px -8px rgba(var(--acc-rgb),.8)}
.df-ci img{width:62px;height:62px;object-fit:contain;filter:drop-shadow(0 4px 6px rgba(0,0,0,.5))}
.df-chemin b{display:block;font:600 12px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.df-chemin small{display:block;margin:4px auto 0;max-width:27ch;font-size:14px;line-height:1.45;color:var(--muted)}
@media(max-width:560px){
 .df-chemin{grid-template-columns:1fr;gap:14px;max-width:440px}
 .df-chemin::before{left:34px;right:auto;top:34px;bottom:34px;width:1px;height:auto;background:linear-gradient(180deg,rgba(var(--acc-rgb),.75),rgba(243,217,164,.2))}
 .df-chemin li{display:grid;grid-template-columns:68px minmax(0,1fr);align-items:center;gap:14px;text-align:left}
 .df-chemin small{margin:4px 0 0;max-width:none}}
@media(prefers-reduced-motion:reduce){.df-pla,.df-pla img{animation:none!important}}
"""


def _jetons(o, n):
    """{meds}, {cats}, {worlds} comme le fait la construction pour les textes de la page."""
    if isinstance(o, list): return [_jetons(x, n) for x in o]
    if isinstance(o, dict): return {k: _jetons(v, n) for k, v in o.items()}
    if isinstance(o, str):
        for k, v in n.items(): o = o.replace('{' + k + '}', str(v))
    return o


def textes(c):
    """Libellés et banque du défi 30 jours (même typographie), puis les textes propres au défi 21 jours."""
    with open(os.path.join(TXT, f'defis_{c.lang}.json'), encoding='utf-8') as f:
        base = json.load(f).get('outil', {})
    o = c.ty(_jetons(base, c.n))
    o.update(c.o)
    return o


def widget(c):
    return defis.rendu(c, textes(c), CFG)


def donnees(c):
    return defis.config(c, textes(c), CFG)


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o.get('aria') or c.d.get('h1'), 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Web', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}}]
