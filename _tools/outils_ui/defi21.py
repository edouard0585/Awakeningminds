# -*- coding: utf-8 -*-
"""Défi 21 jours (11-12-2026) : trois semaines pour lancer une habitude, en trois étapes.
Même moteur que le défi 30 jours (assets/outils/defis.js, dessin de _tools/outils_ui/defis.py), réglé pour 21 jours :
ordre des cartes fixé (MODELE : 10 gestes du thème, 3 séances de l'app, 2 outils du site, 4 cartes d'habitude), grille en
trois semaines, arbre qui grandit à chaque jour fait, tout en haut, jusqu'à devenir majestueux (defis_scenes.py) ; les trois
semaines portent son nom (la jeune pousse, les branches, l'arbre majestueux) ; bilans des jours 7, 14 et 21, note du jour, carte de réussite. Chaque carte dit pourquoi le geste marche et ce qu'il entraîne.
Banque des gestes et libellés communs : _tools/outils/defis_<langue>.json ; textes propres : defi21_<langue>.json
(ils remplacent les libellés du même nom). Ce navigateur seulement : mdo_defi21 (séparé du défi 30 jours)."""
import json
import os

import defis
import defis_entete as tete
import defis_scenes as scenes

JS = defis.JS
TXT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'outils')
# Ordre des 21 jours : semaine 1 (3 gestes), semaine 2 (4 gestes), semaine 3 (3 gestes) ; h0 à h3 = cartes d'habitude
MODELE = ['intro', 't', 'app', 't', 'outil', 't', 'h0',
          't', 'app', 't', 't', 'outil', 't', 'h1',
          'h2', 't', 'app', 't', 'h3', 't', 'fin']
CFG = {'n': 21, 'cle': 'defi21', 'fixe': 21, 'semaines': True, 'modele': MODELE, 'suite': ['defis', 'app']}

CSS = defis.CSS + """
.df[data-mode="21"]{--df-out:#8ec9ea}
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


def entete(c):
    return tete.script(CFG['cle'], 21, {21: scenes.de(21)})


def donnees(c):
    return defis.config(c, textes(c), CFG)


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o.get('aria') or c.d.get('h1'), 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Web', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}}]
