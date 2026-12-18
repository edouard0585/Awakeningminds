# -*- coding: utf-8 -*-
"""Défi 14 jours (11-12-2026) : deux semaines pour installer la méditation, de 5 à 12 minutes par jour.
Un bosquet de bambous pousse tout en haut de la page, un peu plus à chaque jour fait (defis_scenes.py) : les jeunes pousses la
première semaine, le grand bosquet la deuxième, et un moine qui médite au jour 14. Bilan de mi-parcours au jour 7, bilan final au
jour 14. La carte de la montée (marcheur, camp de base, sommet) est supprimée (18-12, Edouard : une seule animation par défi).
Même moteur que le défi 7 jours : _tools/outils_ui/defi7.py (rendu, config, CSS) et assets/outils/defi7.js.
Textes : _tools/outils/defi14_<langue>.json. Ce navigateur seulement : mdo_defi14."""
import defi7
import defis_entete as tete
import defis_scenes as scenes

JS = defi7.JS
CFG = {'cle': 'defi14', 'suite': ['defi21', 'defis', 'app'], 'mi': 7, 'images': ['bonsai-en-pot', 'lanterne-de-pierre']}   # images : bilan final, mi-parcours
CSS = defi7.CSS


def widget(c):
    return defi7.rendu(c, CFG)


def entete(c):
    return tete.script(CFG['cle'], 14, {14: scenes.de(14)})


def donnees(c):
    return defi7.config(c, CFG)


def ld(c):
    return defi7.ld_cfg(c, CFG)
