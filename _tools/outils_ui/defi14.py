# -*- coding: utf-8 -*-
"""Défi 14 jours (11-12-2026) : deux semaines pour installer la méditation, de 5 à 12 minutes par jour.
Semaine 1 (les fondations) dans la prairie, du lac au camp de base ; semaine 2 (l'ascension) en lacets jusqu'au monastère.
Chaque jour fait avance le marcheur d'une étape sur la carte de la montée (encre et crayons de couleur sur papier ancien,
assets/outils/defi14/carte-*.webp ; chemin, étapes et marcheur dessinés par la page en SVG). Bilan de mi-parcours au
camp de base (jour 7), bilan final au sommet (jour 14). Pendant le défi, un bosquet de bambous pousse en haut de la page,
un peu plus à chaque jour fait (defis_scenes.py) ; la carte de la montée est dessous.
Même moteur que le défi 7 jours : _tools/outils_ui/defi7.py (rendu, config, CSS) et assets/outils/defi7.js.
Textes : _tools/outils/defi14_<langue>.json. Ce navigateur seulement : mdo_defi14."""
import defi7
import defis_entete as tete
import defis_scenes as scenes

JS = defi7.JS
CFG = {'cle': 'defi14', 'mode': 'carte', 'suite': ['defi21', 'defis', 'app'], 'mi': 7,
       'images': ['lanterne-de-pierre', 'medaille-montagne', 'marcheur-pieds-nus', 'drapeaux-de-priere']}
CSS = defi7.CSS


def widget(c):
    return defi7.rendu(c, CFG)


def entete(c):
    return tete.script(CFG['cle'], 14, {14: scenes.de(14)})


def donnees(c):
    return defi7.config(c, CFG)


def ld(c):
    return defi7.ld_cfg(c, CFG)
