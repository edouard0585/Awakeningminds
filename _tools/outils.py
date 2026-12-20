#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Outils en ligne du site, par langue (27-11-2026) : des pages où l'on PRATIQUE tout de suite, dans le navigateur.

  « respiration » : neuf respirations (cohérence cardiaque, 4-7-8, carrée et six autres depuis le 18-12), guidées par une femme dessinée qui respire au rythme de l'exercice
      /fr/exercice-de-respiration-coherence-cardiaque.html   /en/guided-breathing-exercises.html   /es/ejercicios-de-respiracion-guiados.html

Textes : _tools/outils_<langue>.json, une clé par outil :
  slug, seo (balise title), desc, h1, fil (fil d'Ariane), lead (la phrase sous le H1), image_alt (image de partage),
  mots (mot principal, second et autres mots visés, avec leurs volumes : pour mémoire, rien n'en est affiché),
  outil (libellés du guide : techniques, temps, boutons, message de fin, texte sans JavaScript, ordre des techniques),
  sections [{id, h2, rythme, p, ol, ul, p2, essayer, essayer_t, monde, monde_cap}], seances_t, faq [[question, réponse]].
Écrits pour chaque langue, jamais traduits : chaque langue vise ses propres recherches. Liens [texte](/adresse) permis
dans p, ol, ul, p2. Jetons {meds} {cats} {worlds} remplis depuis le catalogue. Un texte {"si": "gong", "t": "…"} décrit
une fonction de l'app : il se cache en ajoutant "fonctions": ["gong"] à _tools/a_venir.json.
Rythmes et durées : TECHNIQUES ci-dessous, seule source (affichés dans la page ET envoyés au script).
Script : assets/outils/respiration.js, dessin animé par assets/outils/respiration/femme.js (aucune dépendance, aucun fichier audio). Style : CSS ci-dessous, mis dans
l'en-tête de la page (aucune requête de plus, aucun décalage à l'affichage).
12-12 (tour 2) : avant lui, les scripts communs (COMMUN_JS) ; sous le son, l'ambiance et « Yeux fermés » ; à la fin, les
jours d'affilée et « Trois rappels par jour », matin, midi et soir (RAPPELS).
Même enveloppe que les pages thématiques : app_pages.page(), fil d'Ariane, encadré « cta », FAQ, données structurées
(WebPage + Thing décrit + BreadcrumbList + FAQPage, et la liste des séances de l'app citées ; pas de HowTo).

Appelé par app_pages.build() :  written += outils.build(sys.modules[__name__], bb, P)
→ [(chemin, {langue: chemin})], pour le plan du site. Pour relier l'outil depuis une autre page : outils.chemin(langue).
Stdlib uniquement.
"""
import hashlib, html, json, os, re

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, '_tools')
OUTILS = ('respiration',)
SCRIPT = 'assets/outils/respiration.js'
# 11-12 : la femme qui respire (dessin d'Edouard) remplace le cercle. Module d'animation commun avec « inspirer expirer »,
# image de la femme (680 px : 340 px à l'écran en Retina), atlas du ruban de souffle (ruban + carte de son trajet) et
# géométrie des calques dans le dessin d'origine (1191 × 1320 ; écrite par travail/femmes/exporte.py).
FEMME_JS = 'assets/outils/respiration/femme.js'
VOIX_JS = 'assets/outils/respiration/voix.js'     # 11-12 : consignes dites par la voix de l'app (module commun avec « inspirer expirer »)
SONS = ('voix', 'note', 'aucun')                  # choix du son du guide, la voix par défaut (demande d'Edouard du 11-12)
# 12-12 (tour 2) : réglages en plus sous le son. Ambiance sous la voix : trois boucles CC0 de « Inspirer, expirer »
# (_tools/outils_ui/sphere.py), jamais Océan ni Forêt (CC BY), « aucune » par défaut. Pas les bols : un son tenu et
# accordé brouillerait la note de chaque temps (et le choix tient sur une ligne à 360 px dans les trois langues). Trois rappels par jour dans l'agenda
# (minutes depuis minuit : 8 h, 12 h, 19 h), sans rien promettre. Scripts communs chargés avant respiration.js : commun.js
# (dans l'app MeditaDream, le texte dit « dans l'app »), ecran-sombre.js (« Yeux fermés »), rappel.js (fichier d'agenda).
AMBIANCES = ('aucune', 'pluie', 'riviere', 'feu')
NIV_AMB = {'pluie': 0.1, 'riviere': -1.0, 'feu': 8.2}   # correction de niveau (dB), celle de sons.py (NIV)
GAIN_AMB = 0.22                                                       # sous la voix, comme dans « Inspirer, expirer »
RAPPELS = (480, 720, 1140)
COMMUN_JS = ('assets/outils/commun.js', 'assets/outils/ecran-sombre.js', 'assets/outils/rappel.js')
ICONE_AMB = ('<svg class="resp-son-i" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 8.5c1.5-1.6 3-1.6 4.5 0s3 1.6 4.5 0'
             ' 3-1.6 4.5 0 3 1.6 4.5 0M3 13c1.5-1.6 3-1.6 4.5 0s3 1.6 4.5 0 3-1.6 4.5 0 3 1.6 4.5 0M3 17.5c1.5-1.6 3-1.6 4.5 0s3 1.6 4.5 0'
             ' 3-1.6 4.5 0 3 1.6 4.5 0" fill="none"/></svg>')
CLOCHE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="resp-cloche-or" cx="34%" cy="30%" r="78%">'
          '<stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#e3b96a"/><stop offset="1" stop-color="#7d551c"/></radialGradient></defs>'
          '<circle cx="12" cy="2.9" r="1.2" fill="#e3b96a"/><path d="M12 3.6c-3.3 0-5.6 2.5-5.6 5.9v3.4c0 1.2-.5 2.3-1.4 3.1l-.6.5'
          'c-.4.4-.1 1.1.4 1.1h14.4c.5 0 .8-.7.4-1.1l-.6-.5c-.9-.8-1.4-1.9-1.4-3.1V9.5c0-3.4-2.3-5.9-5.6-5.9z" fill="url(#resp-cloche-or)"/>'
          '<path d="M9.5 18.5a2.5 2.5 0 0 0 5 0z" fill="#a7783a"/>'
          '<ellipse cx="9.5" cy="8.6" rx="1.3" ry="2.7" fill="#fff" opacity=".38" transform="rotate(18 9.5 8.6)"/></svg>')
FEMME_IMG = ('assets/outils/respiration/femme-qui-respire-680.webp', 680, 754)
FEMME_ATLAS = 'assets/outils/respiration/souffle.webp'
FEMME_GEO = {"img": [1191, 1320], "atlas": [656, 161], "ruban": {"b": [763, 163, 1089, 324], "a": [0, 0, 326, 161], "s": [330, 0, 326, 161]}}

# Les respirations : temps d'un cycle (nom du temps, secondes) et durées au choix (« min » = minutes, « cycles » = nombre
# de cycles ; « defaut » = rang du choix présélectionné). Une durée en minutes est arrondie au cycle entier supérieur :
# l'exercice ne s'arrête jamais au milieu d'une respiration (carrée : 2 min → 8 cycles = 2 min 08).
# 18-12 (Edouard : « vérifier que tous les exercices de respiration sont bien présents », « rajouter 10, 15 et 20 minutes ») :
# six respirations s'ajoutent aux trois d'origine, et toutes se règlent jusqu'à 20 minutes. Clés facultatives :
#   cotes     narine de chaque temps (g, d) : respiration alternée. Dit par la voix, écrit et montré par un petit nez ;
#   niveaux   air dans les poumons à la fin de chaque temps (soupir : la première inspiration ne les remplit pas) ;
#   ventre    le dessin respire par le ventre, les épaules ne montent presque plus ;
#   facteurs  facteurs de vitesse propres à la technique (2-1-4-1 : ses temps sont si courts qu'il faut les doubler) ;
#   puis      après « apres » cycles, une durée en minutes continue sur un autre rythme. 4-7-8 : 8 cycles, la limite que
#             donne son auteur, puis un souffle simple sans rétention jusqu'à 10, 15 ou 20 minutes.
MINUTES = [('min', 3), ('min', 5), ('min', 10), ('min', 15), ('min', 20)]
TECHNIQUES = {
    'coherence': {'phases': [('inspire', 5), ('expire', 5)], 'choix': MINUTES, 'defaut': 1},
    '478': {'phases': [('inspire', 4), ('retiens', 7), ('expire', 8)], 'defaut': 0,
            'choix': [('cycles', 4), ('cycles', 8), ('min', 10), ('min', 15), ('min', 20)],
            'puis': {'apres': 8, 'phases': [('inspire', 4), ('expire', 6)]}},
    'carree': {'phases': [('inspire', 4), ('retiens', 4), ('expire', 4), ('pause', 4)], 'defaut': 1,
               'choix': [('min', 2), ('min', 5), ('min', 10), ('min', 15), ('min', 20)]},
    'abdominale': {'phases': [('inspire', 4), ('expire', 6)], 'choix': MINUTES, 'defaut': 1, 'ventre': 1},
    'soupir': {'phases': [('inspire', 3), ('encore', 2), ('expire', 6)], 'niveaux': [0.72, 1, 0], 'defaut': 1,
               'choix': [('min', 1), ('min', 5), ('min', 10), ('min', 15), ('min', 20)]},
    'alternee': {'phases': [('inspire', 4), ('expire', 6), ('inspire', 4), ('expire', 6)], 'cotes': ['g', 'd', 'd', 'g'], 'choix': MINUTES, 'defaut': 1},
    'triangle': {'phases': [('inspire', 4), ('retiens', 4), ('expire', 4)], 'choix': MINUTES, 'defaut': 1},
    '2141': {'phases': [('inspire', 2), ('retiens', 1), ('expire', 4), ('pause', 1)], 'choix': MINUTES, 'defaut': 1,
             'facteurs': {'tres_lent': 2.0, 'lent': 1.5}},
    'abeille': {'phases': [('inspire', 4), ('expire', 8)], 'choix': MINUTES, 'defaut': 1},
}
# 12-12 (Edouard : « Pour exercice respiration que cela ne soit pas trop rapide !! ») : trois vitesses, du plus lent au
# rythme classique de chaque technique. Chaque temps est multiplié par le facteur puis arrondi à la demi-seconde.
# « lent » par défaut : cohérence cardiaque 6 s / 6 s, 4-7-8 en 5 / 8,5 / 9,5 s, carrée en 5 s ; plus aucune inspiration
# sous 5 s. Le choix est gardé dans le navigateur (mdo_resp_vitesse) et peut changer pendant l'exercice.
# Les mêmes vitesses règlent « inspirer expirer » (_tools/outils_ui/sphere.py).
VITESSES = (('tres_lent', 1.4), ('lent', 1.2), ('classique', 1.0))
VITESSE = 'lent'
ICONE_VITESSE = ('<svg class="resp-son-i" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
                 '<path d="M4.2 16.6a7.8 7.8 0 0 1 15.6 0" fill="none"/><path d="M12 16.6 8.6 12.1" fill="none"/>'
                 '<circle cx="12" cy="16.6" r="1.5" stroke="none"/></svg>')
# 18-12 : respiration alternée, un petit nez vu comme dans un miroir (la narine gauche est à gauche). Un doigt ferme une
# narine, le souffle bleu passe par l'autre : il monte quand on inspire, il descend quand on expire (respiration.js écrit
# data-cote et data-sens, la CSS fait le reste). Caché pour les autres respirations.
NEZ = ('<svg class="resp-nez" viewBox="0 0 96 96" data-cote="g" data-sens="in" focusable="false">'
       '<defs><linearGradient id="rn-h" gradientUnits="userSpaceOnUse" x1="0" y1="3" x2="0" y2="38"><stop offset="0" stop-color="#F3D9A4" stop-opacity="0"/>'
       '<stop offset="1" stop-color="#F3D9A4"/></linearGradient>'
       '<linearGradient id="rn-pa" gradientUnits="userSpaceOnUse" x1="1" y1="80" x2="13" y2="62"><stop offset="0" stop-color="#dfae86" stop-opacity="0"/><stop offset="1" stop-color="#dfae86"/></linearGradient>'
       '<linearGradient id="rn-pb" gradientUnits="userSpaceOnUse" x1="95" y1="80" x2="83" y2="62"><stop offset="0" stop-color="#dfae86" stop-opacity="0"/><stop offset="1" stop-color="#dfae86"/></linearGradient>'
       '</defs><path class="rn-t" stroke="url(#rn-h)" d="M37 6C37 25 33 37 25 47C17 57 19 68 30 69C35 69.5 38 66 42 66.5C46 71 50 71 54 66.5C58 66 61 69.5 66 69C77 68 79 57 71 47C63 37 59 25 59 6"/>'
       '<g class="rn-g"><ellipse cx="33.5" cy="61" rx="5.6" ry="3.5" transform="rotate(-18 33.5 61)"/><path class="rn-s" d="M33.5 66C33.5 76 26 80 24 92"/></g>'
       '<g class="rn-d"><ellipse cx="62.5" cy="61" rx="5.6" ry="3.5" transform="rotate(18 62.5 61)"/><path class="rn-s" d="M62.5 66C62.5 76 70 80 72 92"/></g>'
       '<path class="rn-p rn-pg" fill="url(#rn-pa)" stroke="url(#rn-pa)" d="M2 74C-2 64 4 55 12 52L23 48C29 46 33 51 31 56C30 59 28 60 25 61L16 65C13 72 10 78 6 82"/>'
       '<path class="rn-p rn-pd" fill="url(#rn-pb)" stroke="url(#rn-pb)" d="M94 74C98 64 92 55 84 52L73 48C67 46 63 51 65 56C66 59 68 60 71 61L80 65C83 72 86 78 90 82"/></svg>')
# Dans la page : image de partage (la femme qui respire, 1200 × 630, sans texte ; à défaut un monde de l'app), image d'un
# monde de l'app dans la section sur l'app (clé « monde » de la section : pas de capture d'écran, leurs chiffres vieillissent),
# séances de l'app autour du souffle, catégories et objectifs liés en bas de page.
PARTAGE = 'assets/outils/respiration-femme.jpg'       # texte alternatif : clé « image_alt » de outils_<langue>.json
IMAGE = 'assets/worlds/antiqueTemple.jpg'             # secours si l'image de partage n'existe pas
SEANCES = ['appren02', 'corps01', 'corps04']
CATEGORIES = ['calm', 'fourMin', 'learningBasics']
OBJECTIFS = ['02', '03', '01']          # réduire le stress, apaiser l'anxiété, mieux dormir
THEMES = ['minuteur', 'sons']           # pages thématiques liées, quand elles existent dans la langue
PILIERS = ['emotions', 'qigong']
# Fonctions de l'app pas encore sorties dans les deux magasins : un texte marqué "si": "<nom>" est caché tant que le nom
# figure dans la liste « fonctions » de _tools/a_venir.json (même principe que ses catégories et ses méditations).
# « gong » = le gong alterné du Minuteur (app/timer.tsx du 22-11 : version 2.0.1 de l'app).

CSS = """
main.wrap:has(.ol-page){padding-top:24px}
.ol-page h1{margin-bottom:10px}
.ol-page .lead{font-size:17px;line-height:1.55;margin-bottom:16px}
.resp{position:relative;margin:0 0 34px;padding:14px;border:1px solid rgba(212,175,106,.4);border-radius:22px;scroll-margin-top:74px;
 background:radial-gradient(120% 70% at 50% 0%,rgba(122,96,180,.2),rgba(10,10,20,0) 72%),linear-gradient(180deg,#15142a,#0e0d1b);
 font-family:'Avenir Next','Segoe UI',system-ui,sans-serif;font-size:15px;line-height:1.4;color:var(--ink)}
.resp [hidden]{display:none!important}
.resp-sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap;border:0}
.resp input[type=radio]{position:absolute;width:1px;height:1px;margin:0;opacity:0;pointer-events:none}
.resp label,.resp button{-webkit-tap-highlight-color:transparent;cursor:pointer}
.resp{touch-action:manipulation}
.resp button{font-family:inherit}
.resp input:focus-visible+label,.resp button:focus-visible,.resp a:focus-visible,.resp-fin:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.resp-tech{display:grid;grid-template-columns:repeat(3,minmax(min-content,1fr));gap:8px}
.resp-tech.deux{grid-template-columns:repeat(2,minmax(0,1fr))}   /* texte très agrandi (respiration.js) */
.resp-tech.deux label:last-child{grid-column:1/-1}
.resp-tech label{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:56px;padding:7px 4px;text-align:center;
 border:1px solid rgba(255,255,255,.16);border-radius:14px;background:rgba(255,255,255,.03);color:var(--muted);font-size:14px;line-height:1.2}
.resp-tech label b{font-weight:500}
.resp-tech label small{font-size:12px;letter-spacing:.06em;color:var(--dim);font-variant-numeric:tabular-nums;white-space:nowrap}
.resp input:checked+label{border-color:var(--gold);background:rgba(212,175,106,.14);color:#fff7e8}
.resp input:checked+label small{color:var(--gold)}
.resp-geste{display:flex;align-items:center;justify-content:center;min-height:42px;margin:12px 4px 0;font-size:14px;line-height:1.45;text-align:center;text-wrap:balance;color:var(--ink)}
.resp-duree{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 5px;margin:12px -10px 0}   /* une rangée ; deux si le texte est très agrandi */
.resp-duree label{display:inline-flex;flex:1 1 auto;align-items:center;justify-content:center;min-width:min-content;max-width:min(92px,calc((100% - 40px)/5));box-sizing:border-box;min-height:44px;padding:0 3px;white-space:nowrap;
 border:1px solid rgba(255,255,255,.16);border-radius:99px;color:var(--muted);font-size:14.5px;font-variant-numeric:tabular-nums}
.resp-rythme{display:flex;flex-wrap:wrap;justify-content:center;gap:2px 16px;margin:12px 0 0;font-size:13.5px;line-height:1.5;color:var(--muted)}
.resp-rythme span{white-space:nowrap}
.resp-scene{position:relative;width:100%;max-width:min(320px,max(210px,42vh));margin:0 auto 12px}
.resp-fig{position:relative;aspect-ratio:1231/1348}
.resp-lueur{position:absolute;left:4%;right:4%;top:1%;aspect-ratio:1;border-radius:50%;opacity:.3;pointer-events:none;
 background:radial-gradient(circle,rgba(243,217,164,.36),rgba(212,175,106,.16) 42%,rgba(122,96,180,.1) 60%,rgba(122,96,180,0) 71%)}
.resp-femme{position:absolute;left:1.625%;top:2.077%;width:96.75%;max-width:none;height:auto;display:block;margin:0;border:0;border-radius:0;background:none;box-shadow:none;-webkit-user-select:none;user-select:none;pointer-events:none}
.resp-cv{position:absolute;top:0;left:0;width:100%;height:100%;display:block;opacity:0;pointer-events:none}
.resp-gl .resp-cv{opacity:1}
.resp-gl .resp-femme{visibility:hidden}
.resp-centre{position:relative;display:flex;align-items:baseline;justify-content:center;gap:12px;min-height:50px;margin-top:-9%;padding:0 6px;text-align:center;
 text-shadow:0 0 14px #0e0d1b,0 0 6px #0e0d1b,0 1px 2px rgba(8,8,24,.8)}
.resp-mot{font-family:'Cormorant Garamond',Georgia,serif;font-size:30px;font-weight:600;line-height:1.08;color:#fff7e8}
.resp-compte{min-width:.6em;font-size:44px;font-weight:500;line-height:1.05;color:#F3D9A4;font-variant-numeric:tabular-nums}
.resp-compte:empty{display:none}
.resp[data-etat=repos] .resp-mot{font-size:24px;text-wrap:balance}
.resp[data-etat=fin] .resp-mot{font-size:34px;color:var(--gold)}
.resp-nom{margin-top:3px;font-size:12px;font-weight:600;line-height:1.35;letter-spacing:.13em;text-transform:uppercase;text-align:center;text-wrap:balance;color:var(--gold)}
.resp[data-etat=fin] .resp-nom{display:none}
.resp-l{margin:22px 0 10px;font-size:12px;font-weight:600;line-height:1.35;letter-spacing:.13em;text-transform:uppercase;text-align:center;text-wrap:balance;color:var(--gold)}
.resp-sous{display:none;min-height:21px;margin-top:2px;font-size:15px;line-height:1.4;text-align:center;color:var(--muted)}
.resp[data-sous] .resp-sous{display:block}
.resp-nez{display:none;position:absolute;left:-2%;top:0;width:24%;height:auto;overflow:visible;fill:none;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
.resp[data-nez] .resp-nez{display:block}
.rn-t{stroke-width:2.4;fill:rgba(243,217,164,.05)}
.rn-g ellipse,.rn-d ellipse{fill:rgba(243,217,164,.16);stroke:#F3D9A4;stroke-width:1.8;transition:fill .5s}
.rn-s{stroke:#a9d3f0;stroke-width:3;stroke-dasharray:7 7;opacity:0;transition:opacity .5s}
.rn-p{stroke-width:1.8;opacity:0;transition:opacity .6s,transform .6s}
.rn-pg{transform:translate(-9px,5px)}
.rn-pd{transform:translate(9px,5px)}
.resp-nez[data-cote=g] .rn-pd,.resp-nez[data-cote=d] .rn-pg{opacity:1;transform:none}
.resp-nez[data-cote=g] .rn-g ellipse,.resp-nez[data-cote=d] .rn-d ellipse{fill:rgba(169,211,240,.75)}
.resp-nez[data-cote=g] .rn-g .rn-s,.resp-nez[data-cote=d] .rn-d .rn-s{opacity:1}
.resp[data-etat=cours] .rn-s{animation:rn-in 1.1s linear infinite}
.resp[data-etat=cours] .resp-nez[data-sens=out] .rn-s{animation-name:rn-out}
.resp[data-etat=fin] .resp-nez{visibility:hidden}
@keyframes rn-in{to{stroke-dashoffset:14}}
@keyframes rn-out{to{stroke-dashoffset:-14}}
.resp-phase{display:none;height:8px;max-width:300px;margin:0 auto 12px;overflow:hidden;border-radius:99px;background:rgba(255,255,255,.12)}
.resp-phase i{display:block;width:0;height:100%;border-radius:99px;background:var(--gold)}
.resp-etat{display:flex;justify-content:space-between;gap:10px;max-width:320px;margin:0 auto 8px;font-size:14px;color:var(--muted);font-variant-numeric:tabular-nums}
.resp-etat b{font-weight:600;color:#fff7e8}
.resp-total{height:4px;max-width:320px;margin:0 auto;overflow:hidden;border-radius:99px;background:rgba(255,255,255,.12)}
.resp-total i{display:block;width:0;height:100%;background:linear-gradient(90deg,#b8934f,#F3D9A4)}
.resp-cmd{display:flex;justify-content:center;gap:10px;max-width:340px;margin:14px auto 0}
.resp-go{flex:1 1 0;min-width:0;min-height:50px;padding:0 12px;border:0;border-radius:99px;background:linear-gradient(135deg,#E2C285,#b8934f);color:#161122;
 font-size:16.5px;font-weight:600;box-shadow:0 10px 28px -10px rgba(212,175,106,.7)}
.resp-re{flex:1 1 0;min-width:0;min-height:50px;padding:0 12px;border:1px solid rgba(212,175,106,.6);border-radius:99px;background:transparent;color:var(--ink);font-size:15px}
@media(max-width:349px){.resp-cmd{gap:8px}.resp-go,.resp-re{flex:1 1 auto;padding:0 8px}}
.resp-son{display:flex;align-items:center;gap:8px;max-width:340px;margin:12px auto 0}
.resp-son-i{flex:none;width:22px;height:22px;fill:currentColor;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;color:var(--dim)}
.resp-sons{display:flex;flex-wrap:wrap;flex:1 1 auto;min-width:0;gap:2px;padding:3px;border:1px solid rgba(255,255,255,.16);border-radius:99px}
.resp-sons label{display:flex;flex:1 1 auto;align-items:center;justify-content:center;min-height:38px;padding:0 8px;border:1px solid transparent;border-radius:99px;
 color:var(--muted);font-size:14px;line-height:1.15;text-align:center;white-space:nowrap}
.resp-vit{display:flex;align-items:center;gap:8px;max-width:340px;margin:12px auto 0}
.resp-fin{max-width:440px;margin:0 auto;padding:6px 10px 12px;border-radius:16px;text-align:center}
.resp-fin strong{display:block;font-family:'Cormorant Garamond',Georgia,serif;font-size:27px;font-weight:600;line-height:1.15;color:#fff7e8}
.resp-fin>span{display:block;margin:8px 0 16px;font-size:15px;line-height:1.55;color:var(--muted);text-wrap:balance}
.resp-app{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:50px;padding:0 24px;border-radius:99px;text-decoration:none;
 background:linear-gradient(135deg,#E2C285,#b8934f);color:#161122;font-size:15.5px;font-weight:600}
.resp[data-etat=fin] .resp-b{display:none}
.resp-sansjs{display:none;padding:6px 4px;font-size:15px;line-height:1.6;color:var(--muted)}
.resp-sansjs div+div{margin-top:8px}
.resp-sansjs b{display:block;font-weight:600;color:#fff7e8}
html:not(.js) .resp-ui{display:none}
html:not(.js) .resp-sansjs{display:block}
.ol-nb{white-space:nowrap}
.ol-rythme{display:flex;flex-wrap:wrap;gap:8px;margin:2px 0 16px}
.ol-rythme span{display:inline-flex;align-items:baseline;gap:6px;padding:5px 13px;border:1px solid rgba(212,175,106,.4);border-radius:99px;white-space:nowrap;
 font-family:'Avenir Next','Segoe UI',system-ui,sans-serif;font-size:14px;color:var(--muted)}
.ol-rythme b{font-weight:600;color:var(--gold);font-variant-numeric:tabular-nums}
.ol-essayer{display:inline-block;margin:4px 0 6px;padding:11px 20px;border:1px solid rgba(212,175,106,.6);border-radius:99px;
 text-decoration:none;font-family:'Avenir Next','Segoe UI',system-ui,sans-serif;font-size:14.5px;font-weight:600;line-height:1.5;color:var(--gold)}
.ol-essayer:hover{background:rgba(212,175,106,.12)}
@media(max-width:389px){.resp-duree label{font-size:13.5px}}
@media(max-width:349px){.resp{padding:12px 10px}.resp-duree{gap:4px}.resp-duree label{font-size:12.5px;padding:0 2px}.resp-tech{gap:4px}.resp-tech label{font-size:12px;padding:7px 0}.resp-tech label small{letter-spacing:0}.resp-geste{font-size:13.5px;min-height:59px}.resp-son-i{display:none}.resp-sons label{padding:0 5px}}
@media(min-width:641px){.ol-page .ap-shot{width:min(32%,190px)}}
@media(min-width:760px){
 .ol-page .lead{font-size:18.5px}
 .resp{padding:26px 28px}
 .resp-ui{display:grid;grid-template-columns:340px minmax(0,1fr);column-gap:34px;align-items:center;
  grid-template-areas:"scene a" "scene b" "scene fin" "scene cmd" "scene son"}
 .resp-a{grid-area:a;align-self:end}
 .resp-l{margin-top:0;text-align:left}
 .resp-b{grid-area:b;margin-top:22px}
 .resp-fin{grid-area:fin;margin:16px 0 0 -10px;text-align:left}
 .resp-cmd{grid-area:cmd;justify-content:flex-start;max-width:none;margin:18px 0 0}
 .resp-son{grid-area:son;width:100%;max-width:360px;margin:16px 0 0}
 .resp-vit{max-width:360px;margin:12px 0 0}
 .resp-scene{grid-area:scene;max-width:340px;margin:0}
 .resp-go{flex:0 1 176px;min-width:120px;padding:0 20px}
 .resp-re{flex:0 1 auto;padding:0 22px}
 .resp-duree{justify-content:flex-start;margin:12px 0 0}
 .resp-geste{justify-content:flex-start;margin:12px 0 0;text-align:left;text-wrap:pretty}
 .resp-rythme{justify-content:flex-start}
 .resp-phase,.resp-etat,.resp-total{max-width:none}
}
@media(prefers-reduced-motion:reduce){
 .resp[data-etat=cours] .rn-s{animation:none}
 .rn-p{transition:none}
 .resp-cv{display:none}
 .resp-gl .resp-femme{visibility:visible}
 .resp-phase{display:block}
 .resp[data-etat=repos] .resp-phase,.resp[data-etat=fin] .resp-phase{visibility:hidden}
}
/* 12-12 (tour 2) : ambiance, yeux fermés, jours d'affilée, trois rappels par jour */
.resp-plus{max-width:340px;margin:0 auto}
.resp-amb{display:flex;align-items:center;gap:8px;margin:12px 0 0}
.resp-amb .resp-sons label{padding:0 6px}
.resp-yx{display:flex;align-items:flex-start;gap:11px;margin:14px 0 0;padding:0 4px;text-wrap:balance;font-size:13.5px;line-height:1.45;color:var(--muted)}
.resp-yx input{flex:none;width:20px;height:20px;margin:1px 0 0;accent-color:#D4AF6A;cursor:pointer}
.resp-yx b{display:block;font-size:14.5px;font-weight:500;color:var(--ink)}
.resp-suite{display:flex;align-items:center;gap:8px;width:fit-content;margin:-4px auto 16px;padding:6px 14px 6px 8px;border:1px solid rgba(212,175,106,.45);
 border-radius:99px;background:linear-gradient(180deg,rgba(212,175,106,.14),rgba(212,175,106,.05));font-size:13.5px;font-weight:500;line-height:1;color:var(--ink);
 font-variant-numeric:tabular-nums}
.resp-suite::before{content:"";flex:none;width:20px;height:20px;background:url(/assets/outils/defis/flamme-sur-lotus-48.webp) center/contain no-repeat;
 filter:drop-shadow(0 1px 2px rgba(0,0,0,.55))}
.resp-rap{display:flex;align-items:center;justify-content:center;gap:8px;width:fit-content;max-width:100%;min-height:46px;margin:12px auto 0;padding:0 20px;
 border:1px solid rgba(212,175,106,.6);border-radius:99px;background:transparent;color:var(--ink);font-size:15px;line-height:1.2}
.resp-rap:hover{border-color:var(--gold);color:var(--gold)}
.resp-rap svg{flex:none;width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.resp-rap-p{max-width:32em;margin:10px auto 0;font-size:13.5px;line-height:1.5;color:var(--dim);text-wrap:balance}
.resp-rap-p:empty{display:none}
.resp-app{text-wrap:balance}
@media(max-width:349px){.resp-amb .resp-son-i{display:none}.resp-amb .resp-sons label{padding:0 2px;font-size:13px}}
@media(min-width:760px){
 .resp-ui{grid-template-areas:"scene a" "scene b" "scene fin" "scene cmd" "scene son" "scene plus"}
 .resp-plus{grid-area:plus;width:100%;max-width:360px;margin:0}
 .resp-suite,.resp-rap,.resp-rap-p{margin-left:0}
}
"""

_C = {}


def charge(lang):
    """Textes des outils d'une langue ({} sans fichier)."""
    f = os.path.join(T, f'outils_{lang}.json')
    if not os.path.exists(f): return {}
    m = os.path.getmtime(f)
    if _C.get(lang, (None,))[0] != m:
        _C[lang] = (m, json.load(open(f, encoding='utf-8')))
    return _C[lang][1]


def chemin(lang, cle='respiration'):
    """Adresse publique de l'outil dans cette langue (None s'il n'existe pas). 08-12 : cle=None → page d'ensemble des
    outils (/fr/outils/) ; les nouveaux outils vivent sous /<langue>/<dossier>/ ; l'exercice de respiration garde son adresse."""
    if cle is None:
        return f'/{lang}/{DIR[lang]}/' if textes_hub(lang) else None
    if cle in OUTILS:
        d = charge(lang).get(cle)
        return f'/{lang}/{d["slug"]}.html' if d else None
    d = textes(cle, lang)
    return f'/{lang}/{DIR[lang]}/{d["slug"]}.html' if d else None


def a_venir():
    """Fonctions de l'app pas encore sorties (liste « fonctions » de _tools/a_venir.json ; vide si absente)."""
    try:
        return set(json.load(open(os.path.join(T, 'a_venir.json'), encoding='utf-8')).get('fonctions', []))
    except Exception:
        return set()


def typo(ap, lang, o):
    """Typographie des textes affichés : en français, espaces insécables avant « : ; ! ? » et dans les guillemets (comme les
    pages piliers) ; partout, un nombre reste sur la même ligne que le mot qui le suit (« 5 s », « 4 cycles », « 100 % »)."""
    if isinstance(o, list): return [typo(ap, lang, x) for x in o]
    if isinstance(o, dict): return {k: typo(ap, lang, v) for k, v in o.items()}
    if not isinstance(o, str): return o
    liens = []   # les adresses des liens [texte](/adresse) ne sont jamais touchées
    o = re.sub(r'\]\((/[^)\s]+)\)', lambda m: liens.append(m.group(1)) or f']({len(liens) - 1}\x00)', o)
    if lang == 'fr': o = ap.piliers.typo(o)
    o = re.sub(r'(?<!-)(\d) (?=[\w%])', '\\1\u00a0', o)
    return re.sub(r'\]\((\d+)\x00\)', lambda m: f']({liens[int(m.group(1))]})', o)


def insecable(h):
    """« 4-7-8 » ne se coupe jamais en fin de ligne : chaque suite chiffre-tiret-chiffre du texte est tenue sur une ligne
    (les balises, leurs attributs et le contenu des scripts ne sont pas touchés)."""
    out = []
    for bloc in re.split(r'(<script\b.*?</script>)', h, flags=re.S):
        if bloc.startswith('<script'):
            out.append(bloc); continue
        out.append(''.join(x if x.startswith('<') else re.sub(r'\d(?:-\d)+', lambda m: f'<span class="ol-nb">{m.group(0)}</span>', x)
                           for x in re.split(r'(<[^>]+>)', bloc)))
    return ''.join(out)


def jetons(o, d):
    """{meds}, {cats}, {worlds} remplis depuis le catalogue (les textes restent justes quand l'app grandit)."""
    if isinstance(o, list): return [jetons(x, d) for x in o]
    if isinstance(o, dict): return {k: jetons(v, d) for k, v in o.items()}
    if isinstance(o, str):
        for k, v in d.items(): o = o.replace('{' + k + '}', str(v))
    return o


def sans_liens(ap, txt):
    """Texte nu (sans [liens](…) ni **gras**), pour les données structurées."""
    return ap.piliers.plain(txt)


def temps_vitesse(s, v, tech=None):
    """Secondes d'un temps à la vitesse v, arrondies à la demi-seconde (0 reste 0)."""
    f = TECHNIQUES.get(tech, {}).get('facteurs', {}).get(v, dict(VITESSES)[v])
    return int(s * f * 2 + 0.5) / 2


def phases_vitesse(tech, v, partie=None):
    """[(nom, secondes)] : les temps d'une technique à la vitesse v (« partie » : d'autres temps que les siens, clé « puis »)."""
    return [(n, temps_vitesse(s, v, tech)) for n, s in partie or TECHNIQUES[tech]['phases']]


def nombre(o, x):
    """« 8,5 » : des secondes écrites dans la langue de la page (5.0 → « 5 »)."""
    return f'{x:g}'.replace('.', o.get('decimale', ','))


def cycles(tech, genre, n, v='classique'):
    """Nombre de cycles d'un choix de durée à la vitesse v (minutes arrondies au cycle entier supérieur)."""
    c = sum(s for _, s in phases_vitesse(tech, v)); puis = TECHNIQUES[tech].get('puis')
    if genre == 'cycles': return n
    return puis['apres'] if puis else int(-(-n * 60 // c))


def cycles_puis(tech, n, v):
    """Après les premiers cycles (clé « puis ») : combien de cycles du second rythme pour atteindre n minutes (18-12)."""
    q = TECHNIQUES[tech]['puis']
    reste = n * 60 - q['apres'] * sum(s for _, s in phases_vitesse(tech, v))
    return max(1, int(-(-reste // sum(s for _, s in phases_vitesse(tech, v, q['phases'])))))


def temps_dits(o, tech):
    """[(« Inspire à gauche », secondes)] : chaque temps en mots, avec sa narine (respiration alternée)."""
    t = TECHNIQUES[tech]; cotes = t.get('cotes') or [''] * len(t['phases'])
    return [(o['phases'][n] + (' ' + o['cotes'][c] if c else ''), s) for (n, s), c in zip(t['phases'], cotes)]


def horloge(s):
    return f'{s // 60}:{s % 60:02d}'


def rythme(o, tech, sep=' · '):
    """« Inspire 5 s · Expire 5 s » : le rythme d'une technique, en mots (chaque temps reste sur une ligne)."""
    return sep.join(f'{nom}\u00a0{s}\u00a0s' for nom, s in temps_dits(o, tech))


def lu(o, tech):
    """« inspire 5 secondes, expire 5 secondes » : le rythme tel qu'un lecteur d'écran le dit (nom des onglets)."""
    return ', '.join(f'{nom.lower()} {s} {o["secondes"]}' for nom, s in temps_dits(o, tech))


def ordre(o):
    """Ordre des techniques dans la langue (clé « ordre » ; la première est présélectionnée)."""
    return [k for k in o.get('ordre', []) if k in TECHNIQUES and k in o['techniques']] or [k for k in TECHNIQUES if k in o['techniques']]


def donnees(o):
    """Réglages envoyés au script : techniques (temps, durées), ordre, libellés."""
    tech = {}
    for k in ordre(o):
        t = TECHNIQUES[k]
        tech[k] = {'nom': o['techniques'][k], 'phases': [[n, s] for n, s in t['phases']], 'defaut': t['defaut'],
                   'v': {v: [s for _, s in phases_vitesse(k, v)] for v, _ in VITESSES},      # 12-12 : les temps à chaque vitesse
                   'choix': [{'t': o[g].replace('{n}', str(n)), 'c': cycles(k, g, n, VITESSE), 'cv': {v: cycles(k, g, n, v) for v, _ in VITESSES},
                              'min': n if g == 'min' else 0}      # une durée en minutes garde son temps restant quand la vitesse change
                             for g, n in t['choix']],
                   'geste': o['gestes'][k]}                       # 18-12 : ce qu'il faut faire, en une ou deux phrases
        for x in ('cotes', 'niveaux', 'ventre'):                  # 18-12 : narine, air dans les poumons, dessin qui respire par le ventre
            if x in t: tech[k][x] = t[x]
        if k in o.get('sous', {}): tech[k]['sous'] = o['sous'][k]  # 18-12 : la petite ligne sous le mot, temps par temps
        if 'puis' in t:                                           # 18-12 : 4-7-8 de 10 à 20 minutes, la suite sans rétention
            q = t['puis']['phases']
            tech[k]['puis'] = {'phases': [[n, s] for n, s in q], 'v': {v: [s for _, s in phases_vitesse(k, v, q)] for v, _ in VITESSES}, 'geste': o['gestes'][k + '+']}
            for (g, n), c in zip(t['choix'], tech[k]['choix']):
                if g == 'min': c['p'] = {v: cycles_puis(k, n, v) for v, _ in VITESSES}
    libelles = {k: o[k] for k in ('phases', 'pret', 'demarrer', 'pause', 'reprendre', 'en_pause', 'cycle', 'dire_pause', 'dire_fin',
                                  'cotes', 'suite', 'rappel_ok', 'rappel_titre', 'rappel_desc', 'rappel_fichier')}   # 12-12 : les cinq derniers ; 18-12 : « cotes »
    return {'ordre': ordre(o), 'techniques': tech, 't': libelles, 'vitesses': [v for v, _ in VITESSES], 'vitesse': VITESSE,
            'decimale': o.get('decimale', ','),
            'ambiances': {k: [f'/assets/outils/sons/{k}.mp3', round(GAIN_AMB * 10 ** (NIV_AMB[k] / 20), 3)] for k in AMBIANCES[1:]},   # 12-12
            'rappels': list(RAPPELS),
            'femme': {'atlas': f'/{FEMME_ATLAS}?v={version(FEMME_ATLAS)}', 'geo': FEMME_GEO}}


def version(rel=None):
    """Empreinte du script : l'adresse change quand il change (le cache des navigateurs ne garde jamais l'ancien)."""
    try:
        return hashlib.md5(open(os.path.join(ROOT, rel or SCRIPT), 'rb').read()).hexdigest()[:8]
    except OSError:
        return '0'


def outil_html(o, bas=''):
    """Le guide de respiration, déjà dessiné dans son état de départ (première technique, durée par défaut) : rien ne bouge
    quand le script arrive. Ordre du balisage = ordre sur téléphone : la femme qui respire tout en haut, pour les neuf respirations
    (18-12, Edouard), message de fin, temps restant, boutons, puis les choix (techniques, durées, vitesse), le son et l'ambiance ;
    sur grand écran la grille CSS met la femme à gauche.
    Sans JavaScript : un texte qui donne les rythmes. Ni <p> ni <li> ici : les liens internes automatiques
    (liens_auto.py) ne passent pas dans l'outil."""
    D = donnees(o); k0 = D['ordre'][0]; t0 = D['techniques'][k0]
    c0 = t0['choix'][t0['defaut']]
    total = c0['c'] * sum(s for _, s in phases_vitesse(k0, VITESSE))
    onglets = ''.join(
        f'<input type="radio" name="resp-tech" id="resp-t-{k}" value="{k}"' + (' checked' if k == k0 else '')
        + f' aria-label="{E(D["techniques"][k]["nom"] + ", " + lu(o, k))}"><label for="resp-t-{k}"><b>{E(o["courts"][k])}</b>'
        + ('' if o['courts'][k][:1].isdigit() else f'<small aria-hidden="true">{" · ".join(str(s) for _, s in D["techniques"][k]["phases"])}</small>')
        + '</label>' for k in D['ordre'])
    durees = ''.join(
        f'<input type="radio" name="resp-duree" id="resp-d-{i}" value="{i}"' + (' checked' if i == t0['defaut'] else '')
        + f'><label for="resp-d-{i}">{E(c["t"])}</label>' for i, c in enumerate(t0['choix']))
    sansjs = (f'<div class="resp-sansjs"><div>{E(o["sansjs"])}</div>'
              + ''.join(f'<div><b>{E(D["techniques"][k]["nom"])}</b> {E(rythme(o, k))}</div>' for k in D['ordre']) + '</div>')
    return (
        f'<section class="resp" id="outil" aria-label="{E(o["aria"])}" data-etat="repos"><div class="resp-ui">'
        '<div class="resp-scene" aria-hidden="true"><div class="resp-fig"><span class="resp-lueur"></span>'
        f'<img class="resp-femme" src="/{FEMME_IMG[0]}?v={version(FEMME_IMG[0])}" width="{FEMME_IMG[1]}" height="{FEMME_IMG[2]}" alt="{E(o["femme_alt"])}" decoding="async" fetchpriority="high">'
        f'<canvas class="resp-cv"></canvas>{NEZ}</div>'
        f'<div class="resp-centre"><span class="resp-mot">{E(o["pret"])}</span><span class="resp-compte"></span></div><div class="resp-nom">{E(t0["nom"])}</div><div class="resp-sous"></div></div>'
        f'<div class="resp-fin" tabindex="-1" hidden><strong>{E(o["fin_t"])}</strong><span>{E(o["fin_p"])}</span>'
        '<div class="resp-suite" hidden></div>'   # 12-12 : « 3 jours d'affilée », dès 2 jours
        f'<a class="resp-app" href="/app/" title="{E(o["fin_b"])}"><span aria-hidden="true">✦</span>{E(o["fin_b"])}</a>'   # 29-11 : lien lisible même quand le bloc de fin est masqué
        f'<button type="button" class="resp-rap">{CLOCHE}{E(o["rappel"])}</button><div class="resp-rap-p" aria-live="polite"></div></div>'   # 12-12
        '<div class="resp-b"><div class="resp-phase" aria-hidden="true"><i></i></div>'
        f'<div class="resp-etat"><span>{E(o["restant"])} <b class="resp-restant">{horloge(int(-(-total // 1)))}</b></span>'
        f'<span class="resp-cycle">{E(o["cycle"].replace("{i}", "1").replace("{n}", str(c0["c"])))}</span></div>'
        '<div class="resp-total" aria-hidden="true"><i></i></div></div>'
        f'<div class="resp-cmd"><button type="button" class="resp-go">{E(o["demarrer"])}</button>'
        f'<button type="button" class="resp-re" hidden>{E(o["recommencer"])}</button></div>'
        f'<div class="resp-a"><div class="resp-l" aria-hidden="true">{E(o["technique"])}</div><div class="resp-tech" role="radiogroup" aria-label="{E(o["technique"])}">{onglets}</div>'
        f'<div class="resp-geste">{E(t0["geste"])}</div>'          # 18-12 : ce qu'il faut faire, pour la respiration choisie
        f'<div class="resp-duree" role="radiogroup" aria-label="{E(o["duree"])}">{durees}</div>'
        f'<div class="resp-vit" role="radiogroup" aria-label="{E(o["vitesse"])}">{ICONE_VITESSE}<span class="resp-sons">'
        + ''.join(f'<input type="radio" name="resp-vit" id="resp-v-{v}" value="{v}"' + (' checked' if v == VITESSE else '')
                  + f'><label for="resp-v-{v}">{E(o["vitesses"][v])}</label>' for v, _ in VITESSES)
        + '</span></div>'
        '<div class="resp-rythme">' + ''.join(f'<span>{E(o["phases"][n])}\u00a0{nombre(o, s)}\u00a0s</span>' for n, s in phases_vitesse(k0, VITESSE)) + '</div></div>'
        f'<div class="resp-son" role="radiogroup" aria-label="{E(o["son"])}">'
        '<svg class="resp-son-i" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 9.5h3.2L12 5.6v12.8l-4.8-3.9H4z"/>'
        '<path d="M15.6 9.2a4 4 0 0 1 0 5.6M18.3 6.6a7.6 7.6 0 0 1 0 10.8" fill="none"/></svg><span class="resp-sons">'
        + ''.join(f'<input type="radio" name="resp-son" id="resp-s-{k}" value="{k}"' + (' checked' if k == SONS[0] else '')
                  + f'><label for="resp-s-{k}">{E(o["sons"][k])}</label>' for k in SONS)
        + '</span></div>'
        # 12-12 (tour 2) : l'ambiance (« aucune » par défaut) et « Yeux fermés » (éteint par défaut, ecran-sombre.js)
        f'<div class="resp-plus"><div class="resp-amb" role="radiogroup" aria-label="{E(o["ambiance"])}">{ICONE_AMB}<span class="resp-sons">'
        + ''.join(f'<input type="radio" name="resp-amb" id="resp-a-{k}" value="{k}"' + (' checked' if k == AMBIANCES[0] else '')
                  + f'><label for="resp-a-{k}">{E(o["ambiances"][k])}</label>' for k in AMBIANCES)
        + f'</span></div><label class="resp-yx"><input type="checkbox" class="resp-yeux"><span><b>{E(o["yeux"])}</b> {E(o["yeux_l"])}</span></label></div>'
        '<span class="resp-sr resp-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        + bas + sansjs                                        # bas : méditations du thème et séances faites, dans l'app (18-12)
        + '<script type="application/json" id="resp-donnees">' + json.dumps(D, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
        + f'<link rel="preload" as="image" href="/{FEMME_ATLAS}?v={version(FEMME_ATLAS)}">'
        + ''.join(f'<script src="/{s}?v={version(s)}" defer></script>' for s in COMMUN_JS)   # 12-12 : avant respiration.js
        + f'<script src="/{FEMME_JS}?v={version(FEMME_JS)}" defer></script>'
        + f'<script src="/{VOIX_JS}?v={version(VOIX_JS)}" defer></script>'
        + f'<script src="/{SCRIPT}?v={version()}" defer onerror="document.documentElement.classList.remove(\'js\')"></script></section>')


def section_html(ap, lang, x, o, cache, cat, P):
    """Une section de texte : intertitre (avec ancre), rythme de la technique en pastilles, image d'un monde de l'app (nom,
    image et lien tirés du catalogue), paragraphes (liens [texte](/adresse) permis), étapes numérotées, liste, bouton
    « Lancer » qui règle l'outil sur la technique."""
    vu = lambda y: not (isinstance(y, dict) and y.get('si') in cache)
    tx = lambda y: y['t'] if isinstance(y, dict) else y
    R = ap.piliers.rich
    h = f'<h2 id="{E(x["id"])}">{E(x["h2"])}</h2>'
    if x.get('rythme') in TECHNIQUES:
        h += '<div class="ol-rythme">' + ''.join(f'<span>{E(n)} <b>{s}\u00a0s</b></span>' for n, s in temps_dits(o, x['rythme'])) + '</div>'
    wid = x.get('monde')
    if wid in cat['worlds'] and wid in P[lang]['worlds']:
        avant, _, apres = x.get('monde_cap', '{monde}').partition('{monde}')
        lien = f'<a href="{ap.u(lang, "world", P[lang]["worlds"][wid]["slug"])}">{E(cat["worlds"][wid]["name"][lang])}</a>'
        h += ('<figure class="ap-shot">' + ap.img_tag(f'assets/worlds/{wid}.jpg', lang, 480, ap.img_world(wid), 1, ' loading="lazy" decoding="async"')
              + f'<figcaption>{E(avant)}{lien}{E(apres)}</figcaption></figure>')
    h += ''.join(f'<p>{R(tx(q))}</p>' for q in x.get('p', []) if vu(q))
    if x.get('ol'): h += '<ol class="ap-etapes">' + ''.join(f'<li>{R(tx(b))}</li>' for b in x['ol'] if vu(b)) + '</ol>'
    if x.get('ul'): h += '<ul>' + ''.join(f'<li>{R(tx(b))}</li>' for b in x['ul'] if vu(b)) + '</ul>'
    h += ''.join(f'<p>{R(tx(q))}</p>' for q in x.get('p2', []) if vu(q))
    if x.get('essayer') in TECHNIQUES and x['essayer'] in o['techniques']:
        h += f'<a class="ol-essayer" href="#outil" data-resp="{x["essayer"]}"><span aria-hidden="true">↑ </span>{E(x["essayer_t"])}</a>'
    return h + '<div class="ap-clear"></div>'


def seances_html(ap, lang, cat, P, titre):
    """Séances de l'app autour du souffle : titre, durée, niveau, catégorie (lien vers la séance sur sa page), description —
    tout vient du catalogue de l'app. (html, [titres]) ; ('', []) si aucune n'est visible."""
    t = ap.L[lang]; p = P[lang]
    ms = [(cid, m) for mid in SEANCES for cid, c in cat['categories'].items() for m in c['meds']
          if m['id'] == mid and m['title'].get(lang) and cid in p['categories']]
    if not ms: return '', []
    li = ''.join(
        f'<li><h3>{E(m["title"][lang])}</h3><div class="d">{ap.dmin(m, lang)} {E(t["min"])} · {E(t["level"].get(m["level"], m["level"]))} · '
        f'<a href="{ap.u(lang, "med", p["categories"][cid]["slug"])}#{E(m["id"])}">{E(cat["categories"][cid]["name"][lang])}</a></div>'
        f'<p>{E(m["desc"][lang])}</p></li>' for cid, m in ms)
    return f'<h2 id="seances">{E(titre)}</h2><ol class="ap-list">{li}</ol>', [m['title'][lang] for _, m in ms]


LIENS_MIN = 8   # 11-12 : en dessous, la construction le signale (la liste du bas de page doit rester fournie)


def liens_html(ap, lang, cat, P, cle, texte=''):
    """Bas de page : catégories de séances, objectifs, pages thématiques et guides liés, autres outils.
    11-12 : texte = HTML du texte de la page ; une page déjà liée dans le texte (les 3 outils cités dans les paragraphes de
    la respiration, par exemple) n'est pas répétée dans la liste."""
    li = _liens_li(ap, lang, cat, P, cle)
    deja = {h.split('#')[0] for h in re.findall(r'href="([^"]+)"', texte or '')}
    items = re.findall(r'<li>.*?</li>', li, re.S)
    gardes = [x for x in items if re.search(r'href="([^"#]*)', x).group(1) not in deja]
    if len(gardes) < LIENS_MIN:
        print(f'  ! outil {cle} ({lang}) : {len(gardes)} liens dans la liste du bas de page (moins de {LIENS_MIN})')
    li = ''.join(gardes)
    return f'<h2>{E(ap.XL[lang]["themes"])}</h2><ul class="ap-links">{li}</ul>' if li else ''


def _liens_li(ap, lang, cat, P, cle):
    """Les <li> de la liste du bas de page, avant le retrait des pages déjà liées dans le texte."""
    import objectifs
    p = P[lang]; li = ''
    for c in CATEGORIES:
        if c in cat['categories'] and c in p['categories']:
            li += f'<li><a href="{ap.u(lang, "med", p["categories"][c]["slug"])}">{E(ap.ancre(p["categories"][c], cat["categories"][c]["name"][lang]))}</a></li>'
    OB = objectifs.textes(lang) or {}
    for n in OBJECTIFS:
        ob = (OB.get('objectifs') or {}).get(n)
        if ob: li += f'<li><a href="{objectifs.chemin(lang, n, OB)}">{E(objectifs.ty(lang, ob["titre_court"]))}</a></li>'
    TH = ap.charge('themes', lang) or {}
    li += ''.join(f'<li><a href="/{lang}/{TH[k]["slug"]}.html">{E(TH[k]["h1"])}</a></li>' for k in THEMES if k in TH)
    li += ap.piliers.links_li(ap, lang, PILIERS)
    li += ''.join(f'<li><a href="{h}">{E(nom)}</a></li>' for k, nom, h in [(x['cle'], x['nom'], x['h']) for x in liste(lang)] if k != cle)
    return li


def respiration(ap, bb, lang, cat, P, alts):
    """La page « exercice de respiration » d'une langue (HTML complet)."""
    brut = charge(lang)['respiration']
    path = alts[lang]; url = bb.BASE + path
    cats = cat['categories']
    nombres = dict(meds=sum(len(c['meds']) for c in cats.values()), cats=len(cats), worlds=len(cat['worlds']))
    brut = jetons(brut, nombres)
    d = typo(ap, lang, {k: v for k, v in brut.items() if k not in ('slug', 'seo', 'desc', 'mots', 'image_alt')})   # textes affichés
    o = d['outil']
    cache = a_venir()
    # image de partage (non affichée : l'outil occupe le haut de la page) : la femme qui respire, sinon un monde de l'app
    # dans sa copie nommée dans la langue
    if os.path.exists(os.path.join(ROOT, PARTAGE)) and brut.get('image_alt'):
        src, alt_img = '/' + PARTAGE, brut['image_alt']
    else:
        p_img, alt_img, _ = ap.media(IMAGE, lang, 960)
        src = p_img or ap.img_world(IMAGE.split('/')[-1][:-4])
    import ecrans   # 19-12 : l'outil dans l'app, à la fin de la dernière partie
    secs = ''.join(section_html(ap, lang, x, o, cache, cat, P) for x in d['sections']) + ecrans.bloc(lang, ecrans.OUTILS['respiration'])
    seances, titres = seances_html(ap, lang, cat, P, d['seances_t'])
    b = d['bloc']; bas = contexte(ap, bb, lang, 'respiration', cat, P, d).bloc_seances(CATEGORIES, b['seances'], b['pourquoi'])   # 18-12
    bas = bas.replace('"../../assets/', '"/assets/')   # 18-12 : cette page est un dossier plus haut que les outils
    hub = chemin(lang, None)   # 11-12 : la page entre dans la section « Outils » (fil d'Ariane + autres outils en bas)
    bc = [(ap.L[lang]['home'], f'/{lang}/')] + ([(COMMUN[lang]['outils'], hub)] if hub else []) + [(brut['fil'], None)]
    faq = [tuple(q) for q in d.get('faq', [])]
    body = (ap.crumbs(lang, bc) + insecable(
            f'<article class="ap-theme ol-page"><h1>{E(d["h1"])}</h1><p class="lead">{E(d["lead"])}</p>'
            '<script>document.documentElement.className+=" js"</script>'
            + outil_html(o, bas) + secs + seances + ap.cta(lang) + ap.faq_html(lang, faq) + liens_html(ap, lang, cat, P, 'respiration', secs) + '</article>')
            + grille_autres(lang, 'respiration'))
    faq_ld = [tuple(q) for q in brut.get('faq', [])]
    graph = [
        # 29-11 (audit I-01) : plus de WebApplication (élément « application » que Google veut noté) : la page décrit l'exercice
        {'@type': 'WebPage', 'name': brut['h1'], 'description': brut['desc'], 'url': url, 'inLanguage': lang, 'primaryImageOfPage': bb.BASE + src,
         'isPartOf': {'@type': 'WebSite', 'name': 'MeditaDream', 'url': bb.BASE + '/'}, 'isAccessibleForFree': True,
         'about': {'@type': 'Thing', 'name': brut['outil']['nom'], 'description': '; '.join(brut['outil']['techniques'][k] for k in ordre(brut['outil']))},
         'publisher': {'@type': 'Organization', 'name': 'MeditaDream', 'url': bb.BASE + '/'}},
        ap.bc_ld(bb, bc)]
    if titres:
        graph.append({'@type': 'ItemList', 'name': brut['seances_t'], 'numberOfItems': len(titres),
                      'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n} for i, n in enumerate(titres)]})
    if faq_ld:
        graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': sans_liens(ap, r)}}
                                                         for q, r in faq_ld]})
    ld = ap.ld_tag({'@context': 'https://schema.org', '@graph': graph})
    page = polices(ap.page(bb, lang, brut['seo'], brut['desc'], path, alts, src, ld, body, alt_img or brut['h1']))
    return page.replace('</style>', survol(CSS + SEA_CSS + DESSIN_CSS + GRILLE_CSS()) + '</style>', 1)


def grille_autres(lang, cle):
    """11-12 : « Autres outils gratuits » (même grille que les pages des nouveaux outils), '' sans outils dans la langue."""
    L = [x for x in liste(lang) if x['cle'] != cle]
    if not L: return ''
    c = COMMUN[lang]
    li = ''.join(f'<li><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}"><span class="ot-gi">{icone(x["cle"], taille=46, lang=lang)}</span><span><b>{E(x["nom"])}</b>'
                 f'<span>{E(x["carte"])}</span><em>{E(c["ouvrir"])} →</em></span></a></li>' for x in L)
    return f'<nav class="ot-autres" data-otx aria-label="{E(c["autres"])}"><h2>{E(c["autres"])}</h2><ul class="ot-grid">{li}</ul></nav>'


def survol(css):
    """19-12 (essai complet) : sur un téléphone, l'endroit touché garde l'effet de survol. Dans les outils à questions, la réponse placée
    sous le dernier toucher paraissait déjà choisie. Ces effets ne valent donc plus que pour une vraie souris ; les règles restent à leur place."""
    def morceaux(sel):   # les sélecteurs d'une liste, sans couper dans « :not(a, b) »
        xs, p, d = [], 0, 0
        for i, ch in enumerate(sel):
            if ch == '(': p += 1
            elif ch == ')': p -= 1
            elif ch == ',' and not p: xs.append(sel[d:i]); d = i + 1
        return xs + [sel[d:]]

    def regle(m):
        avant = re.match(r'(?:\s|/\*[\s\S]*?\*/)*', m.group(1)).group(0)   # les commentaires d'avant la règle
        xs = morceaux(m.group(1)[len(avant):])
        a, b = [x for x in xs if ':hover' not in x], [x for x in xs if ':hover' in x]
        return avant + (f'{",".join(a)}{{{m.group(2)}}}' if a else '') + f'@media(hover:hover) and (pointer:fine){{{",".join(b)}{{{m.group(2)}}}}}'
    return re.sub(r'((?:/\*[\s\S]*?\*/|[^{}/])*:hover(?:/\*[\s\S]*?\*/|[^{}/])*)\{([^{}]*)\}', regle, css)


def GRILLE_CSS():
    """Les règles de la grille des outils, tirées de OT_CSS (une seule source)."""
    i = OT_CSS.index('/* autres outils (bas de page)')
    return OT_CSS[i:]


# ═════════════════════════════════════ 08-12-2026 : la section « Outils » ═════════════════════════════════════
# Demande d'Edouard (document « Outils site web ») : une section d'outils gratuits, bien en vue dans le menu et sur le
# site, chacun relié à l'application, avec un mot principal et un second par page (_tools/mots_pages.json, aucun doublon :
# lots fr/en/es-30-outils de ~/Documents/seo-meditadream-1127/pages/lots), un maillage vers de nombreuses pages et un
# petit panneau des outils sur de nombreuses pages.
#   page d'ensemble  /fr/outils/  /en/tools/  /es/herramientas/          textes : _tools/outils/hub_<langue>.json
#   un outil         /fr/outils/<slug>.html …                             textes : _tools/outils/<clé>_<langue>.json
#   rendu d'un outil _tools/outils_ui/<clé>.py (JS, CSS, widget(c), donnees(c)) ; script assets/outils/<clé>.js
#   commun           assets/outils/commun.js (window.MDO), assets/outils/parcours.js (questionnaires)
#   sons             assets/outils/{gongs,sons,voix/<langue>}/*.mp3 (même origine : Web Audio) ; longues narrations sur R2
# L'exercice de respiration (27-11) garde son adresse, son titre et son H1 : il entre dans la section par le menu,
# la page d'ensemble et les panneaux.
import importlib, sys
from types import SimpleNamespace

LANGS = ['fr', 'en', 'es']
DIR = {'fr': 'outils', 'en': 'tools', 'es': 'herramientas'}
DEPTH = 2
TXT = os.path.join(T, 'outils')
UI = os.path.join(T, 'outils_ui')
AUDIO = 'https://audio.meditadream.com/am-social/outils-site/v1'   # narrations longues (body scan, Jacobson)

# Ordre d'affichage (page d'ensemble, menu, panneaux) : (clé, groupe, couleur d'accent, photo de _queue/photos.json)
REG = [
    ('test', 'connaitre', '245,190,90', 'p12'),
    ('minuteur', 'mediter', '212,175,106', 'p36'),
    ('respiration', 'respirer', '125,200,170', None),
    ('sons', 'mediter', '110,200,230', 'p32'),
    ('calcsommeil', 'dormir', '142,167,255', 'p34'),
    ('sphere', 'respirer', '120,190,220', 'p43'),
    ('bodyscan', 'respirer', '160,140,255', 'p38'),
    ('jacobson', 'respirer', '230,170,120', 'p40'),
    ('stress', 'connaitre', '125,200,170', 'p26'),
    ('sommeil', 'dormir', '130,150,240', 'p41'),
    ('humeur', 'connaitre', '240,170,70', 'p24'),
    ('types', 'connaitre', '240,140,150', 'p23'),
    ('quizchakras', 'connaitre', '166,107,224', 'p46'),
    ('symboles', 'connaitre', '212,175,106', 'p11'),
    ('programme', 'pratiquer', '120,220,190', 'p25'),
    # 11-12 : les défis rangés par nombre de jours (7, 14, 21, 30), partout où plusieurs apparaissent (demande d'Edouard)
    ('defi7', 'pratiquer', '130,190,245', 'p29'),
    ('defi14', 'pratiquer', '140,200,150', 'p44'),
    ('defi21', 'pratiquer', '250,190,100', 'p18'),
    ('defis', 'pratiquer', '230,120,80', 'p09'),
    ('mandala', 'mediter', '200,150,255', 'p49'),
    ('chrono', 'mediter', '200,180,140', 'p05'),
]
ACC = {k: a for k, _, a, _ in REG}
GROUPE = {k: g for k, g, _, _ in REG}
PHOTO = {k: ph for k, _, _, ph in REG}
GROUPES = ['mediter', 'respirer', 'dormir', 'connaitre', 'pratiquer']
VEDETTES = ['test', 'minuteur', 'respiration', 'sons', 'calcsommeil', 'quizchakras']   # panneau par défaut
# Panneau d'une page : outils choisis d'après le sujet de la page (premier motif trouvé dans l'adresse ou le titre)
SUJETS = [
    (r'sommeil|dormir|endorm|insomn|sleep|bedtime|insomnia|sue[nñ]o|dormir|noche|nuit|night|nidra|nsdr|reve|dream|lucid', ['calcsommeil', 'sommeil', 'sons', 'bodyscan', 'jacobson', 'sphere']),
    (r'stress|anxi|angoiss|ansiedad|estr[eé]s|calm|panic|panique', ['stress', 'respiration', 'sphere', 'jacobson', 'humeur', 'sons']),
    (r'chakra|kundalini|aura|energ', ['quizchakras', 'symboles', 'mandala', 'types', 'test', 'programme']),
    (r'[eé]motion|emoci|humeur|mood|ombre|shadow|sombra|deuil|grief|duelo|col[eè]re|anger|ira', ['humeur', 'stress', 'symboles', 'respiration', 'types', 'programme']),
    (r'respir|breath|souffle|coh[eé]rence|coherent|pranayama', ['respiration', 'sphere', 'jacobson', 'minuteur', 'stress', 'sons']),
    (r'corps|body|cuerpo|scan|relax|d[eé]tente|yoga|qi-?gong|tension', ['bodyscan', 'jacobson', 'respiration', 'sons', 'sphere', 'minuteur']),
    (r'symbol|s[ií]mbol|arbre-de-vie|tree-of-life|mandala|tarot|oracle|bouddh|buddh|budis', ['symboles', 'mandala', 'quizchakras', 'types', 'test', 'humeur']),
    (r'd[eé]fi|challenge|reto|30-|21-|habit|habitude|h[aá]bito|quotidien|daily|diaria|routine|rutina|matin|morning|ma[nñ]ana', ['defi7', 'defi14', 'defi21', 'defis', 'programme', 'minuteur']),
    (r'd[eé]but|beginner|principiante|commencer|start|empezar|apprendre|learn|aprender|technique|t[eé]cnica|types?-|tipos', ['test', 'types', 'programme', 'minuteur', 'respiration', 'sons']),
    (r'astral|transe|trance|chaman|shaman|visuali|monde|world|mundo|lieux|sacred|sagrad', ['mandala', 'sons', 'symboles', 'types', 'test', 'minuteur']),
    (r'minuteur|timer|temporiz|silence|silenc|vipassana|zen|zaz', ['minuteur', 'chrono', 'sons', 'programme', 'defis', 'test']),
]

# Icônes au trait (viewBox 0 0 32 32, couleur du texte) : une par outil, dessinées pour le site
ICONES = {
    'test': '<circle cx="16" cy="16" r="12"/><path d="M20.6 11.4l-2.9 6.3-6.3 2.9 2.9-6.3z"/><circle cx="16" cy="16" r="1.1" fill="currentColor" stroke="none"/>',
    'minuteur': '<path d="M5.5 15.5h21c0 5.8-4.7 9.8-10.5 9.8S5.5 21.3 5.5 15.5z"/><path d="M11.5 27h9"/><path d="M12 11.2c-1-1.2-1-2.4 0-3.6s1-2.4 0-3.6M16 11.2c-1-1.2-1-2.4 0-3.6s1-2.4 0-3.6M20 11.2c-1-1.2-1-2.4 0-3.6s1-2.4 0-3.6"/>',
    'respiration': '<path d="M4 11.5h13a3.5 3.5 0 1 0-3.4-4.3"/><path d="M4 16.5h19.5a3.5 3.5 0 1 1-3.4 4.3"/><path d="M4 21.5h9"/>',
    'sons': '<path d="M4 16h1.5M8.5 12v8M12.5 7.5v17M16.5 11v10M20.5 8.5v15M24.5 12.5v7M27.5 16H28"/>',
    'calcsommeil': '<path d="M15.5 4.5a8.5 8.5 0 1 0 9.3 11.4 7 7 0 0 1-9.3-11.4z"/><path d="M3 26.5c2.2-2.8 4.4-2.8 6.6 0s4.4 2.8 6.6 0 4.4-2.8 6.6 0 4.2 2.8 6.2 0"/>',
    'sphere': '<circle cx="16" cy="16" r="4.2"/><circle cx="16" cy="16" r="8.4" opacity=".7"/><circle cx="16" cy="16" r="12.6" opacity=".4"/>',
    'bodyscan': '<circle cx="16" cy="6.5" r="2.7"/><path d="M16 9.6v8.6M10.2 12.8l5.8 1.9 5.8-1.9M12.6 27l3.4-8.8 3.4 8.8"/><path d="M4.5 19h23" stroke-dasharray="1.2 2.6"/>',
    'jacobson': '<path d="M11 18.5V9.2a1.5 1.5 0 0 1 3 0v6M14 15V7a1.5 1.5 0 0 1 3 0v8M17 15V8.2a1.5 1.5 0 0 1 3 0V16M20 16v-4.6a1.5 1.5 0 0 1 3 0v7.4c0 4.6-3.1 8.2-7.6 8.2-3 0-5.1-1.4-6.7-3.9l-3-4.6a1.6 1.6 0 0 1 2.6-1.9l2.7 2.9"/>',
    'stress': '<path d="M5 22.5a11 11 0 1 1 22 0"/><path d="M16 22.5l5.2-7"/><circle cx="16" cy="22.5" r="1.5"/><path d="M8.6 13.8l1.3 1.1M16 9.7v1.7M23.4 13.8l-1.3 1.1"/>',
    'sommeil': '<path d="M4 24.5V9M4 19.5h24v5M28 19.5v-3.2a4 4 0 0 0-4-4H14.5v7.2"/><circle cx="9.3" cy="15.2" r="2.4"/><path d="M20 4.5h4l-4 4h4"/>',
    'humeur': '<circle cx="11.5" cy="11" r="3.8"/><path d="M11.5 3.8v1.4M5.4 6l1 1M3.5 11.2h1.4M17.6 6l-1 1"/><path d="M10.5 25.5h12.6a4.3 4.3 0 0 0 .6-8.6 5.8 5.8 0 0 0-11.2 1.4 3.6 3.6 0 0 0-2 7.2z"/>',
    'types': '<circle cx="16" cy="7.3" r="2.6"/><path d="M16 10.8v6.2M9.4 15.2l6.6 1.8 6.6-1.8M6 24.2c3-1.9 6.5-2.7 10-2.7s7 .8 10 2.7M10.6 21.6l5.4-4.6 5.4 4.6"/>',
    'quizchakras': '<ellipse cx="16" cy="16" rx="9.5" ry="13" opacity=".45"/><circle cx="16" cy="5.6" r="1.4"/><circle cx="16" cy="9.1" r="1.4"/><circle cx="16" cy="12.6" r="1.4"/><circle cx="16" cy="16.1" r="1.4"/><circle cx="16" cy="19.6" r="1.4"/><circle cx="16" cy="23.1" r="1.4"/><circle cx="16" cy="26.6" r="1.4"/>',
    'symboles': '<circle cx="16" cy="16" r="10.5"/><circle cx="16" cy="16" r="2.6"/><path d="M16 5.5v7.9M16 18.6v7.9M5.5 16h7.9M18.6 16h7.9M8.6 8.6l5.6 5.6M17.8 17.8l5.6 5.6M23.4 8.6l-5.6 5.6M14.2 17.8l-5.6 5.6"/>',
    'programme': '<rect x="5" y="7" width="22" height="20" rx="3"/><path d="M5 12.5h22M11 4.5v5M21 4.5v5M11.8 19.6l3 3 5.6-6.1"/>',
    'defi7': '<path d="M16 6.500c2.800 3.100 3.900 6.400 3.900 9.400s-1.500 5.500-3.900 7.500c-2.400-2-3.900-4.500-3.900-7.500s1.100-6.300 3.900-9.400z"/><path d="M12.300 12.700c-2.200-1.300-4.300-1.700-6.300-1.600.2 6 3.600 10.700 10 12.300 6.400-1.600 9.800-6.300 10-12.300-2-.1-4.100.3-6.300 1.600"/><path d="M6.500 17c-1.400.1-2.500.4-3.600 1 2.200 4 6.700 5.900 13.100 5.600 6.400.3 10.900-1.600 13.100-5.600-1.100-.6-2.200-.9-3.600-1"/>',
    'defi14': '<path d="M11 28.500v-25M14.500 28.500v-25M11 10.500h3.500M11 18.500h3.500M20.500 28.500V9.500M23.500 28.500V9.500M20.500 15.500h3M20.500 22.500h3"/><path d="M14.500 10.500c2.200-3 4.900-4.200 8.300-4-1.400 3.100-4.300 4.500-8.300 4zM11 18.500c-2.100-2.600-4.300-3.600-7.300-3.500 1.200 2.800 3.800 4 7.300 3.500z"/>',
    'defis': '<path d="M16 28V15.500"/><path d="M10.500 6c2 0 3.600.9 5.500 3.200C17.900 6.900 19.500 6 21.500 6v4.600a5.500 5.500 0 0 1-11 0z"/><path d="M16 25c-4.200 0-6.800-2.200-7-6.200 4.200 0 6.800 2.200 7 6.200zM16 25c4.200 0 6.800-2.200 7-6.200-4.200 0-6.800 2.200-7 6.200z"/>',
    'defi21': '<path d="M16 27.5V14"/><path d="M16 18.5c-4.6 0-7.5-2.9-7.5-7.5 4.6 0 7.5 2.9 7.5 7.5zM16 14c0-4.1 2.6-6.7 6.7-6.7 0 4.1-2.6 6.7-6.7 6.7z"/><path d="M9 27.5h14"/>',
    'mandala': '<circle cx="16" cy="16" r="2.4"/><path d="M16 4c2.4 2.9 2.4 6.3 0 9.2-2.4-2.9-2.4-6.3 0-9.2zM16 28c-2.4-2.9-2.4-6.3 0-9.2 2.4 2.9 2.4 6.3 0 9.2zM4 16c2.9-2.4 6.3-2.4 9.2 0-2.9 2.4-6.3 2.4-9.2 0zM28 16c-2.9 2.4-6.3 2.4-9.2 0 2.9-2.4 6.3-2.4 9.2 0z"/><path d="M7.5 7.5c3.7.3 6 2.6 6.3 6.3-3.7-.3-6-2.6-6.3-6.3zM24.5 24.5c-3.7-.3-6-2.6-6.3-6.3 3.7.3 6 2.6 6.3 6.3zM24.5 7.5c-.3 3.7-2.6 6-6.3 6.3.3-3.7 2.6-6 6.3-6.3zM7.5 24.5c.3-3.7 2.6-6 6.3-6.3-.3 3.7-2.6 6-6.3 6.3z" opacity=".6"/>',
    'chrono': '<circle cx="16" cy="18" r="10"/><path d="M16 18v-5.4M13 3.5h6M16 3.5V8M24.2 9.6l1.9-1.9"/>',
    'hub': '<path d="M16 3.5l2.7 9.8 9.8 2.7-9.8 2.7-2.7 9.8-2.7-9.8L3.5 16l9.8-2.7z"/>',
}


# 11-12 : icônes illustrées de l'application (Edouard : « fais des icônes un peu plus sympa ressemblant à celles de
# l'application ! au besoin reprend les mêmes »). Fichier assets/outils/icones/outil-<nom>.webp (160 px) et -96 (96 px),
# texte alternatif par langue (ce que montre l'image), titre = nom de l'outil. Hors sitemap des images (data-nosm) : décor.
ICONES_APP = {
    'test': ('boussole-doree', {'fr': 'Boussole dorée ancienne', 'en': 'Antique golden compass', 'es': 'Brújula dorada antigua'}),
    'minuteur': ('cloche-bronze-flute', {'fr': 'Cloche de bronze et flûte de bambou', 'en': 'Bronze bell and bamboo flute', 'es': 'Campana de bronce y flauta de bambú'}),
    'respiration': ('souffle-expire', {'fr': 'Homme qui expire lentement, les yeux fermés', 'en': 'Man breathing out slowly with eyes closed', 'es': 'Hombre que exhala despacio con los ojos cerrados'}),
    'sons': ('bol-chantant-coussin', {'fr': 'Bol chantant tibétain sur un coussin rouge', 'en': 'Tibetan singing bowl on a red cushion', 'es': 'Cuenco tibetano sobre un cojín rojo'}),
    'calcsommeil': ('lune-sur-nuage', {'fr': 'Croissant de lune posé sur un nuage', 'en': 'Crescent moon resting on a cloud', 'es': 'Luna creciente sobre una nube'}),
    'sphere': ('femme-bulle-rose', {'fr': 'Jeune femme qui souffle une bulle de chewing-gum rose', 'en': 'Young woman blowing a pink bubblegum bubble', 'es': 'Joven que sopla una pompa de chicle rosa'}),   # 11-12 : la sphère de cristal laisse la place à la femme à la bulle
    'bodyscan': ('corps-allonge-tapis', {'fr': 'Personne allongée sur un tapis de détente', 'en': 'Person lying on a relaxation mat', 'es': 'Persona tumbada sobre una esterilla'}),
    'jacobson': ('etirement-en-tailleur', {'fr': 'Femme qui s’étire, assise en tailleur', 'en': 'Woman stretching while sitting cross-legged', 'es': 'Mujer que se estira sentada con las piernas cruzadas'}),
    'stress': ('galets-empiles', {'fr': 'Galets empilés et feuilles vertes', 'en': 'Stacked zen stones and green leaves', 'es': 'Piedras zen apiladas y hojas verdes'}),
    'sommeil': ('masque-de-nuit-lune', {'fr': 'Masque de nuit brodé d’une lune', 'en': 'Sleep mask embroidered with a moon', 'es': 'Antifaz para dormir bordado con una luna'}),
    'humeur': ('soleil-dore', {'fr': 'Soleil doré rayonnant', 'en': 'Radiant golden sun', 'es': 'Sol dorado radiante'}),
    'types': ('meditant-en-tailleur', {'fr': 'Homme qui médite en tailleur', 'en': 'Man meditating cross-legged', 'es': 'Hombre que medita con las piernas cruzadas'}),
    'quizchakras': ('lotus-dore', {'fr': 'Lotus doré épanoui', 'en': 'Golden lotus in full bloom', 'es': 'Loto dorado en flor'}),
    'symboles': ('noeud-sans-fin', {'fr': 'Nœud sans fin doré', 'en': 'Golden endless knot', 'es': 'Nudo infinito dorado'}),
    'programme': ('escalier-lanternes', {'fr': 'Escalier fleuri bordé de lanternes', 'en': 'Flowered stairway lined with lanterns', 'es': 'Escalera florida con faroles'}),
    'defi7': ('lotus-rose', {'fr': 'Lotus rose ouvert sur ses feuilles', 'en': 'Pink lotus open on its leaves', 'es': 'Loto rosa abierto sobre sus hojas'}),   # 18-12 : l'icône de chaque défi est sa plante
    'defi14': ('bosquet-fontaine-bambou', {'fr': 'Bosquet de bambous et sa fontaine', 'en': 'Bamboo grove with its little fountain', 'es': 'Bosquecillo de bambú con su fuente'}),   # 19-12 : Edouard n'aimait pas les icônes 14 et 21 jours
    'defis': ('jardin-pont-rouge', {'fr': 'Jardin japonais avec un pont rouge', 'en': 'Japanese garden with a red bridge', 'es': 'Jardín japonés con un puente rojo'}),
    'defi21': ('bouddha-sous-arbre', {'fr': 'Bouddha doré sous l’arbre de la Bodhi, entouré de lanternes', 'en': 'Golden Buddha under the Bodhi tree, with lanterns', 'es': 'Buda dorado bajo el árbol Bodhi, con farolillos'}),   # 20-12 : Edouard n'aimait pas l'arbre sur son île
    'mandala': ('mandala-colore', {'fr': 'Mandala coloré aux motifs tibétains', 'en': 'Colorful Tibetan-style mandala', 'es': 'Mandala colorido de estilo tibetano'}),
    'chrono': ('sablier-bois-laiton', {'fr': 'Sablier en bois et laiton', 'en': 'Wood and brass hourglass', 'es': 'Reloj de arena de madera y latón'}),
    'hub': ('coffre-aux-tresors', {'fr': 'Coffre aux trésors ouvert', 'en': 'Open treasure chest', 'es': 'Cofre del tesoro abierto'}),
}


def icone(cle, cls='', taille=None, lang=None):
    """Icône d'un outil. Avec la langue : illustration de l'application (<img> décrite, chargée à l'affichage) ;
    sans langue (anciens appels) : icône au trait (svg décoratif)."""
    if lang in ('fr', 'en', 'es'):
        f, alts = ICONES_APP.get(cle) or ICONES_APP['hub']
        t = taille or 48
        ti = (nom(cle, lang)[0] if cle in ICONES_APP and cle != 'hub' else '') or COMMUN[lang].get('outils_t') or alts[lang]
        b = '/assets/outils/icones/outil-' + f
        return (f'<img class="ot-ic{(" " + cls) if cls else ""}" src="{b}.webp" srcset="{b}-96.webp 96w, {b}.webp 160w" sizes="{t}px" '
                f'width="{t}" height="{t}" alt="{E(alts[lang])}" title="{E(ti)}" loading="lazy" decoding="async" data-nosm>')
    t = f' width="{taille}" height="{taille}"' if taille else ''
    return (f'<svg class="{cls}" viewBox="0 0 32 32"{t} fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONES.get(cle, ICONES["hub"])}</svg>')


_T2 = {}


def textes(cle, lang):
    """Textes d'un nouvel outil dans une langue (None sans fichier)."""
    f = os.path.join(TXT, f'{cle}_{lang}.json')
    if not os.path.exists(f): return None
    m = os.path.getmtime(f)
    if _T2.get(f, (None,))[0] != m:
        try:
            _T2[f] = (m, json.load(open(f, encoding='utf-8')))
        except Exception as e:   # un fichier de textes cassé ne bloque jamais la construction du site
            print(f'  ! outil {cle} ({lang}) : textes illisibles ({e})')
            return None
    return _T2[f][1]


def textes_hub(lang):
    return textes('hub', lang)


def nom(cle, lang):
    """(nom court, une ligne de description) d'un outil, pour le menu, la page d'ensemble et les panneaux."""
    d = charge(lang).get(cle) if cle in OUTILS else textes(cle, lang)
    if not d: return None, None
    return d.get('court') or d.get('fil'), d.get('carte') or d.get('lead')


def liste(lang):
    """Outils publiés dans la langue, dans l'ordre d'affichage : [{cle, nom, carte, h, groupe, acc}]."""
    out = []
    for k, g, a, _ in REG:
        h = chemin(lang, k)
        n, c = nom(k, lang)
        if h and n and (k in OUTILS or ui(k)):
            out.append({'cle': k, 'nom': n, 'carte': c, 'h': h, 'groupe': g, 'acc': a})
    return out


def ui(cle):
    """Module de rendu d'un outil (_tools/outils_ui/<clé>.py), ou None."""
    f = os.path.join(UI, f'{cle}.py')
    if not os.path.exists(f): return None
    if UI not in sys.path: sys.path.insert(0, UI)
    try:
        m = sys.modules.get(cle)
        if m is not None and os.path.dirname(os.path.abspath(getattr(m, '__file__', None) or '')) != UI:
            # 11-12 : nom déjà pris par un module de Python (« types ») → fichier chargé sous le nom outils_ui_<clé>
            nom = 'outils_ui_' + cle
            if nom not in sys.modules:
                import importlib.util as iu   # « import importlib.util » rendrait importlib local à toute la fonction
                spec = iu.spec_from_file_location(nom, f)
                m = iu.module_from_spec(spec); sys.modules[nom] = m
                try: spec.loader.exec_module(m)
                except Exception: sys.modules.pop(nom, None); raise
            return sys.modules[nom]
        return importlib.import_module(cle)
    except Exception as e:
        print(f'  ! outil {cle} : {e}')
        return None


def fichier(p):
    """Le fichier du site derrière une adresse interne (None s'il n'existe pas)."""
    q = p.split('#')[0]
    f = os.path.join(ROOT, q.lstrip('/') + ('index.html' if q.endswith('/') else ''))
    return f if os.path.exists(f) else None


def titre_page(p):
    """H1 d'une page du site (pour l'ancre d'un lien « pour aller plus loin »)."""
    f = fichier(p)
    if not f: return None
    m = re.search(r'<h1[^>]*>(.*?)</h1>', open(f, encoding='utf-8').read(), re.S)
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else None


# Libellés communs (scripts et blocs partagés)
COMMUN = {
    'fr': {'copie': 'Lien copié', 'bravo': 'Bonne réponse.', 'presque': 'Pas tout à fait.', 'refaire': 'Recommencer', 'partager': 'Partager',
           'dernier': 'Ton dernier résultat : {r}', 'suivant': 'Suivant', 'retour': 'Question précédente', 'question': 'Question',
           'sur': 'sur', 'resultat': 'Ton résultat', 'dans_app': 'Dans l’application MeditaDream', 'app_b': 'Continuer dans l’app gratuite',
           'sansjs': 'Cet outil a besoin de JavaScript pour fonctionner.', 'eye': 'Outil gratuit · sans inscription',
           'app_t': 'Va plus loin avec l’app MeditaDream', 'outils': 'Outils', 'outils_t': 'Outils gratuits',
           'tous': 'Tous les outils', 'autres': 'Autres outils gratuits', 'plus_loin': 'Pour aller plus loin', 'seances_app': 'Les séances de l’app',
           'sommaire': 'Sommaire', 'ouvrir': 'Ouvrir', 'p_t': 'Pratique tout de suite, sans rien installer', 'faq': 'Questions fréquentes',
           'min': 'min', 'type_a': 'Article', 'type_g': 'Guide', 'type_o': 'Objectif', 'type_p': 'Page', 'type_m': 'Méditations', 'type_s': 'Séance',
           'dans_app_b': 'Télécharger l’app',
           'savais_t': 'Le savais-tu ?', 'appris_t': 'Ce que tu as appris', 'appris_p': 'Les notions découvertes au fil des questions.',
           'partager_t': 'Partager', 'partager_sur': 'Partager sur {r}', 'copier_lien': 'Copier le lien', 'par_mail': 'Envoyer par e-mail'},
    'en': {'copie': 'Link copied', 'bravo': 'Correct.', 'presque': 'Not quite.', 'refaire': 'Start again', 'partager': 'Share',
           'dernier': 'Your last result: {r}', 'suivant': 'Next', 'retour': 'Previous question', 'question': 'Question',
           'sur': 'of', 'resultat': 'Your result', 'dans_app': 'In the MeditaDream app', 'app_b': 'Continue in the free app',
           'sansjs': 'This tool needs JavaScript to work.', 'eye': 'Free tool · no sign-up',
           'app_t': 'Go further with the MeditaDream app', 'outils': 'Tools', 'outils_t': 'Free tools',
           'tous': 'All tools', 'autres': 'More free tools', 'plus_loin': 'Keep exploring', 'seances_app': 'Sessions in the app',
           'sommaire': 'Contents', 'ouvrir': 'Open', 'p_t': 'Practice right now, nothing to install', 'faq': 'FAQ',
           'min': 'min', 'type_a': 'Article', 'type_g': 'Guide', 'type_o': 'Goal', 'type_p': 'Page', 'type_m': 'Meditations', 'type_s': 'Session',
           'dans_app_b': 'Get the app',
           'savais_t': 'Did you know?', 'appris_t': 'What you learned', 'appris_p': 'The ideas you discovered along the way.',
           'partager_t': 'Share', 'partager_sur': 'Share on {r}', 'copier_lien': 'Copy link', 'par_mail': 'Send by email'},
    'es': {'copie': 'Enlace copiado', 'bravo': 'Correcto.', 'presque': 'No exactamente.', 'refaire': 'Empezar de nuevo', 'partager': 'Compartir',
           'dernier': 'Tu último resultado: {r}', 'suivant': 'Siguiente', 'retour': 'Pregunta anterior', 'question': 'Pregunta',
           'sur': 'de', 'resultat': 'Tu resultado', 'dans_app': 'En la app MeditaDream', 'app_b': 'Seguir en la app gratuita',
           'sansjs': 'Esta herramienta necesita JavaScript para funcionar.', 'eye': 'Herramienta gratuita · sin registro',
           'app_t': 'Ve más lejos con la app MeditaDream', 'outils': 'Herramientas', 'outils_t': 'Herramientas gratis',
           'tous': 'Todas las herramientas', 'autres': 'Más herramientas gratis', 'plus_loin': 'Para ir más lejos', 'seances_app': 'Las sesiones de la app',
           'sommaire': 'Índice', 'ouvrir': 'Abrir', 'p_t': 'Practica ahora mismo, sin instalar nada', 'faq': 'Preguntas frecuentes',
           'min': 'min', 'type_a': 'Artículo', 'type_g': 'Guía', 'type_o': 'Objetivo', 'type_p': 'Página', 'type_m': 'Meditaciones', 'type_s': 'Sesión',
           'dans_app_b': 'Descargar la app',
           'savais_t': '¿Lo sabías?', 'appris_t': 'Lo que aprendiste', 'appris_p': 'Las ideas que descubriste en cada pregunta.',
           'partager_t': 'Compartir', 'partager_sur': 'Compartir en {r}', 'copier_lien': 'Copiar el enlace', 'par_mail': 'Enviar por correo'},
}


def ver(rel):
    """Empreinte d'un fichier du site (?v=… : le cache des navigateurs ne garde jamais l'ancienne version)."""
    try:
        return hashlib.md5(open(os.path.join(ROOT, rel), 'rb').read()).hexdigest()[:8]
    except OSError:
        return '0'


# ───────────────────────────── polices ─────────────────────────────
# 18-12-2026 (Edouard : « Que tous les outils de app soient dispo en offline ») : les pages d'outils prennent leur police sur le
# site (assets/polices, Cormorant Garamond 4.001, licence OFL jointe), plus chez Google. Mêmes graisses (500, 600, 500 italique) et
# mêmes plages de caractères qu'avant : l'aspect ne change pas. Les lettres à signes du sanskrit sont à part (-ext), demandées
# seulement quand la page en contient. Fichiers faits par le script noté dans assets/polices/LISEZ-MOI.txt.
POLICE_LATIN = ('U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,'
                'U+2193,U+2212,U+2215,U+FEFF,U+FFFD')
POLICE_EXT = ('U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,'
              'U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF')
GOOGLE = re.compile(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">.*?fonts\.googleapis\.com/css2[^>]*></noscript>', re.S)


def polices(h):
    """La page sans les polices de Google : celles du site, écrites à la fin de la page. Le texte s'affiche donc aussi vite qu'avant, avec
    la police de secours de vitesse.py (mêmes largeurs). Dans l'en-tête, elles retardaient le premier affichage de 0,3 s (4G lente, WebKit)."""
    faces = ''
    for nom, style, graisse in (('500', 'normal', 500), ('600', 'normal', 600), ('500i', 'italic', 500)):
        for plage, u in (('-ext', POLICE_EXT), ('', POLICE_LATIN)):
            f = f'assets/polices/cormorant-garamond-{nom}{plage}.woff2'
            faces += (f"@font-face{{font-family:'Cormorant Garamond';font-style:{style};font-weight:{graisse};font-display:swap;"
                      f"src:url(/{f}?v={ver(f)}) format('woff2');unicode-range:{u}}}\n")
    h, n = GOOGLE.subn('', h, count=1)
    assert n == 1 and 'fonts.g' not in h, 'polices : liens de Google introuvables'
    assert h.count('</body>') == 1, 'polices : fin de page introuvable'
    return h.replace('</body>', '<style>' + faces.strip() + '</style></body>', 1)


# ───────────────────────────── styles ─────────────────────────────
OT_CSS = """
.ot{--accc:rgb(var(--acc-rgb))}
.ot .crumbs{max-width:1100px;margin:0 auto 4px;padding:0 20px;flex-wrap:wrap}
.ot-hero{position:relative;max-width:920px;margin:0 auto;padding:12px 20px 28px;text-align:center;isolation:isolate}
.ot-hero::before{content:"";position:absolute;inset:-100px -30vw -20px;z-index:-1;pointer-events:none;
 background:radial-gradient(38% 62% at 50% 34%,rgba(var(--acc-rgb),.20),rgba(10,10,20,0) 70%),radial-gradient(30% 50% at 12% 6%,rgba(122,96,180,.16),rgba(10,10,20,0) 70%)}
.ot-hic{display:inline-flex;align-items:center;justify-content:center;width:66px;height:66px;border-radius:50%;margin:0 0 14px;color:var(--accc);
 border:1px solid rgba(var(--acc-rgb),.5);background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.24),rgba(var(--acc-rgb),.04) 70%);box-shadow:0 0 44px -6px rgba(var(--acc-rgb),.6)}
.ot-hic svg{width:34px;height:34px}
.ot-hero .ot-hic{width:100px;height:100px}.ot-hic img.ot-ic{width:88px;height:88px}
img.ot-ic{display:block;flex:none;max-width:none;margin:0!important;padding:0;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
.ot-hero .pl-eye{justify-content:center;margin-bottom:12px}
.ot-hero h1{font-size:clamp(33px,4.9vw,56px);line-height:1.06;letter-spacing:-.01em;margin:0 auto 6px;padding-bottom:8px;max-width:20ch;text-wrap:balance;
 background:linear-gradient(180deg,#fff9ec 35%,#E9CF98);-webkit-background-clip:text;background-clip:text;color:transparent}
.ot-hero .pl-lead{margin:0 auto;max-width:62ch;text-wrap:pretty}
.ot-stage{position:relative;max-width:1100px;margin:0 auto;padding:0 20px;scroll-margin-top:80px}
.ot-card{position:relative;isolation:isolate;border-radius:30px;border:1px solid rgba(212,175,106,.42);padding:clamp(18px,3.4vw,36px);
 color:var(--ink);font:15px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;
 background:radial-gradient(85% 55% at 50% -8%,rgba(var(--acc-rgb),.22),rgba(10,10,20,0) 72%),radial-gradient(55% 45% at 100% 100%,rgba(122,96,180,.16),rgba(10,10,20,0) 70%),linear-gradient(180deg,#17162d,#0d0c1a);
 box-shadow:0 50px 110px -60px rgba(0,0,0,.95),0 0 90px -46px rgba(var(--acc-rgb),.65)}
.ot-card::before{content:"";position:absolute;inset:0;border-radius:inherit;z-index:-1;pointer-events:none;opacity:.7;
 background-image:radial-gradient(1.2px 1.2px at 8% 14%,rgba(255,255,255,.55),transparent 60%),radial-gradient(1px 1px at 22% 78%,rgba(255,255,255,.4),transparent 60%),
 radial-gradient(1.3px 1.3px at 64% 9%,rgba(243,217,164,.6),transparent 60%),radial-gradient(1px 1px at 86% 36%,rgba(255,255,255,.45),transparent 60%),
 radial-gradient(1.2px 1.2px at 93% 82%,rgba(255,255,255,.4),transparent 60%),radial-gradient(1px 1px at 41% 92%,rgba(243,217,164,.45),transparent 60%),
 radial-gradient(1px 1px at 33% 30%,rgba(255,255,255,.3),transparent 60%),radial-gradient(1px 1px at 72% 64%,rgba(255,255,255,.28),transparent 60%)}
.ot-card [hidden]{display:none!important}
.ot-card button{font-family:inherit;-webkit-tap-highlight-color:transparent}
.ot-card{touch-action:manipulation}
.ot-card a{color:var(--gold)}
.ot-sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap;border:0}
.ot-k{font:600 11.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin:0 0 10px}
.ot-h{font:600 clamp(23px,2.8vw,30px)/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;margin:0 0 10px;text-wrap:balance}
.ot-p{font-size:15.5px;line-height:1.6;color:var(--muted);margin:0 0 14px}
.ot-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:50px;padding:7px 26px;border:0;border-radius:99px;cursor:pointer;
 background:linear-gradient(135deg,#E2C285,#b8934f);color:#161122!important;font:600 16px/1.15 'Avenir Next','Segoe UI',system-ui,sans-serif;text-decoration:none;
 box-shadow:0 12px 30px -12px rgba(212,175,106,.75);transition:filter .15s,transform .15s}
.ot-btn:hover{filter:brightness(1.07)}.ot-btn:active{transform:translateY(1px)}
.ot-btn[disabled]{opacity:.45;cursor:default;box-shadow:none;filter:none}
.ot-btn2{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:6px 20px;border:1px solid rgba(212,175,106,.55);border-radius:99px;
 background:transparent;color:var(--ink)!important;font:500 15px/1.15 'Avenir Next','Segoe UI',system-ui,sans-serif;text-decoration:none;cursor:pointer;transition:border-color .15s,color .15s,background .15s}
.ot-btn2:hover{border-color:var(--gold);color:var(--gold)!important;background:rgba(212,175,106,.06)}
.ot-btn:focus-visible,.ot-btn2:focus-visible,.ot-card button:focus-visible,.ot-card a:focus-visible{outline:2px solid #F3D9A4;outline-offset:3px}
.ot-seg{display:flex;flex-wrap:wrap;gap:8px}
.ot-seg input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.ot-seg label{display:inline-flex;align-items:center;justify-content:center;gap:7px;min-height:42px;padding:0 15px;border:1px solid rgba(255,255,255,.16);border-radius:99px;cursor:pointer;
 background:rgba(255,255,255,.03);color:var(--muted);font:500 14.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;white-space:nowrap;font-variant-numeric:tabular-nums;
 transition:border-color .15s,background .15s,color .15s;-webkit-tap-highlight-color:transparent}
.ot-seg label:hover{border-color:rgba(212,175,106,.5);color:var(--ink)}
.ot-seg input:checked+label{border-color:var(--gold);background:rgba(212,175,106,.15);color:#fff7e8}
.ot-seg input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
.ot-switch{display:inline-flex;align-items:center;gap:10px;min-height:44px;padding:0 4px;border:0;background:none;color:var(--muted);font-size:14.5px;cursor:pointer}
.ot-switch i{position:relative;flex:none;width:42px;height:24px;border:1px solid rgba(255,255,255,.4);border-radius:99px;background:rgba(255,255,255,.1);transition:background .15s}
.ot-switch i::after{content:"";position:absolute;top:3px;left:3px;width:16px;height:16px;border-radius:50%;background:#F5E6C8;transition:transform .15s}
.ot-switch[aria-checked=true]{color:#fff7e8}.ot-switch[aria-checked=true] i{border-color:#D4AF6A;background:#b8934f}.ot-switch[aria-checked=true] i::after{transform:translateX(18px)}
.ot-range{-webkit-appearance:none;appearance:none;width:100%;height:30px;margin:0;background:transparent;cursor:pointer;--v:50%}
.ot-range:focus{outline:none}.ot-range:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px;border-radius:8px}
.ot-range::-webkit-slider-runnable-track{height:4px;border-radius:99px;background:linear-gradient(90deg,#D4AF6A var(--v),rgba(255,255,255,.16) var(--v))}
.ot-range::-webkit-slider-thumb{-webkit-appearance:none;width:22px;height:22px;margin-top:-9px;border-radius:50%;background:#F5E6C8;border:2px solid #b8934f;box-shadow:0 2px 10px rgba(0,0,0,.5)}
.ot-range::-moz-range-track{height:4px;border-radius:99px;background:rgba(255,255,255,.16)}
.ot-range::-moz-range-progress{height:4px;border-radius:99px;background:#D4AF6A}
.ot-range::-moz-range-thumb{width:18px;height:18px;border-radius:50%;background:#F5E6C8;border:2px solid #b8934f}
.ot-barre{height:4px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden}
.ot-barre i{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#b8934f,#F3D9A4);transition:width .35s ease}
.ot-nojs{display:none;font-size:15px;line-height:1.6;color:var(--muted)}
html:not(.js) .ot-nojs{display:block}html:not(.js) .ot-ui{display:none}
.ot-bulle{position:fixed;left:50%;bottom:22px;z-index:200;transform:translate(-50%,16px);opacity:0;pointer-events:none;box-sizing:border-box;width:max-content;max-width:90vw;
 padding:12px 18px;border-radius:14px;border:1px solid rgba(212,175,106,.5);background:#1d1b33;color:#fff7e8;font:500 14.5px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;
 box-shadow:0 20px 40px -18px #000;transition:opacity .25s,transform .25s}
.ot-bulle.on{opacity:1;transform:translate(-50%,0)}
/* résultat d'un outil */
.ot-r{max-width:760px;margin:0 auto;text-align:left}
.ot-r-h{font:600 clamp(27px,3.4vw,36px)/1.1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;margin:0 0 12px;text-wrap:balance}
.ot-r-h em{font-style:normal;background:linear-gradient(180deg,#fff9ec 30%,rgb(var(--acc-rgb)));-webkit-background-clip:text;background-clip:text;color:transparent}
.ot-r-p{font-size:16.5px;line-height:1.65;color:var(--muted);margin:0 0 16px}
.ot-r-p b,.ot-r-p strong{color:#fff7e8;font-weight:600}
.ot-r-l{list-style:none;padding:0;margin:0 0 18px;display:grid;gap:8px}
.ot-r-l li{position:relative;padding:0 0 0 26px;font-size:15.5px;line-height:1.55;color:var(--ink)}
.ot-r-l li::before{content:"✦";position:absolute;left:2px;top:1px;font-size:12px;color:var(--accc)}
.ot-r-t{font:600 11.5px/1.25 'Avenir Next',sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin:22px 0 10px}
.ot-r-app{display:flex;flex-wrap:wrap;align-items:center;gap:12px 18px;margin:22px 0 0;padding:16px 18px;border-radius:18px;border:1px solid rgba(212,175,106,.35);background:rgba(212,175,106,.06)}
.ot-r-app p{flex:1 1 240px;margin:0;font-size:15px;line-height:1.55;color:var(--ink)}
.ot-r-app .badges{margin:0!important;justify-content:flex-start!important}
/* séances de l'app */
.ot-med{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px}
.ot-med a{display:grid;grid-template-columns:50px minmax(0,1fr);gap:12px;align-items:center;height:100%;box-sizing:border-box;padding:10px 12px;border-radius:16px;
 border:1px solid var(--line);background:rgba(255,255,255,.025);text-decoration:none;color:var(--ink);transition:border-color .15s,background .15s}
.ot-med a:hover{border-color:rgba(var(--acc-rgb),.65);background:rgba(var(--acc-rgb),.06)}
.ot-med img{width:50px;height:50px;margin:0;border:0;border-radius:12px;background:radial-gradient(circle,rgba(var(--acc-rgb),.2),rgba(0,0,0,0) 70%)}
.ot-med b{display:block;font:600 18.5px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.ot-med em{display:block;margin-top:3px;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--accc);font-variant-numeric:tabular-nums}
.ot-med span span{display:block;margin-top:3px;font-size:13.5px;line-height:1.45;color:var(--muted)}
/* questionnaires */
.ot-pc{max-width:740px;margin:0 auto}
.ot-pc-intro{text-align:center;padding:6px 0 4px}
.ot-pc-intro .ot-p{max-width:54ch;margin:0 auto 20px}
.ot-pc-meta{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 18px;padding:0;list-style:none}
.ot-pc-meta li{font:500 12.5px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(var(--acc-rgb),.42);background:rgba(var(--acc-rgb),.08);border-radius:99px;padding:8px 13px}
.ot-pc-dernier{margin:14px 0 0;font-size:14px;color:var(--dim)}
.ot-pc-top{display:flex;align-items:center;gap:12px;margin:0 0 12px;font-size:14px;color:var(--muted);font-variant-numeric:tabular-nums}
.ot-pc-top .ot-barre{flex:1}
.ot-pc-ret{flex:none;width:40px;height:40px;border:1px solid var(--line);border-radius:50%;background:none;color:var(--ink);cursor:pointer;font-size:17px;line-height:1}
.ot-pc-ret:hover{border-color:var(--gold);color:var(--gold)}
.ot-pc-n{flex:none}.ot-pc-n b{color:#fff7e8;font-weight:600}
.ot-pc fieldset{border:0;margin:20px 0 0;padding:0;min-width:0}
.ot-pc-quest{display:block;float:none;width:100%;padding:0;margin:0 0 6px;font:600 clamp(23px,2.9vw,30px)/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance;outline:none}
.ot-pc-aide{font-size:14.5px;line-height:1.5;color:var(--dim);margin:0}
.ot-pc-opts{display:grid;gap:10px;margin:18px 0 0}
.ot-pc-opts.deux{grid-template-columns:repeat(2,minmax(0,1fr))}
.ot-pc-opts input{position:absolute;opacity:0;width:1px;height:1px;margin:0}
.ot-pc-opts label{display:flex;align-items:center;gap:14px;min-height:56px;padding:12px 16px;border:1px solid rgba(255,255,255,.14);border-radius:16px;cursor:pointer;
 background:rgba(255,255,255,.03);color:var(--ink);font-size:16px;line-height:1.35;transition:border-color .15s,background .15s;-webkit-tap-highlight-color:transparent}
.ot-pc-opts label:hover{border-color:rgba(var(--acc-rgb),.7);background:rgba(var(--acc-rgb),.07)}
.ot-pc-c{position:relative;flex:0 0 22px;width:22px;height:22px;box-sizing:border-box;border-radius:50%;border:1.5px solid rgba(255,255,255,.38);transition:background .15s,border-color .15s}
.ot-pc-opts input[type=checkbox]+label .ot-pc-c{border-radius:7px}
.ot-pc-opts input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.15)}
.ot-pc-opts input:checked+label .ot-pc-c{border-color:var(--accc);background:var(--accc);box-shadow:inset 0 0 0 4px #17162d}
.ot-pc-opts input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
.ot-pc-opts input:disabled+label{cursor:default}
.ot-pc-opts label.bon{border-color:#7fd1a6;background:rgba(127,209,166,.15)}
.ot-pc-opts label.faux{border-color:#e48a8a;background:rgba(228,138,138,.12)}
.ot-pc-expl{margin:14px 0 0;padding:14px 16px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.04);font-size:15px;line-height:1.6;color:var(--muted)}
.ot-pc-expl b{color:#fff7e8}
.ot-pc [data-suite]{margin:18px 0 0}
.ot-pc-res{outline:none}
.ot-pc-fin{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:24px 0 0}
.ot-cl{list-style:none;padding:0;margin:6px 0 18px;display:grid;gap:10px}
.ot-cl li{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,2fr) 48px;align-items:center;gap:12px;font-size:14.5px;color:var(--ink)}
.ot-cl i{height:8px;border-radius:99px;background:rgba(255,255,255,.1);overflow:hidden}
.ot-cl b{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,rgba(var(--acc-rgb),.55),var(--accc))}
.ot-cl em{font-style:normal;text-align:right;color:var(--muted);font-variant-numeric:tabular-nums}
.ot-recap{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:8px;counter-reset:rc}
.ot-recap li{counter-increment:rc;position:relative;padding:10px 14px 10px 44px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.02);font-size:14.5px;line-height:1.45}
.ot-recap li::before{content:counter(rc);position:absolute;left:12px;top:10px;width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:600 12px/1 'Avenir Next',sans-serif;background:rgba(127,209,166,.2);color:#bff0d4}
.ot-recap li.faux::before{background:rgba(228,138,138,.2);color:#ffd0d0}
.ot-recap b{display:block;font-weight:500;color:var(--ink)}.ot-recap span{display:block;color:var(--muted)}
@media(max-width:560px){.ot-pc-opts.deux{grid-template-columns:1fr}.ot-cl li{grid-template-columns:minmax(0,1fr) 70px 42px}}
/* bandeau de l'app sous l'outil */
.ot-app{max-width:1100px;margin:18px auto 0;padding:0 20px}
.ot-app>div{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:16px 20px;align-items:center;padding:16px 20px;border-radius:22px;border:1px solid var(--line);
 background:linear-gradient(90deg,rgba(212,175,106,.09),rgba(255,255,255,.015) 70%)}
.ot-app img.ot-app-i{display:block;width:58px;height:58px;margin:0;border-radius:15px;box-shadow:0 10px 26px -12px rgba(0,0,0,.85)}
.ot-app b{display:block;font:600 21px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.ot-app span{display:block;margin-top:3px;font:14.5px/1.5 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted)}
.ot-app .badges{margin:0!important;justify-content:flex-end!important}
@media(max-width:820px){.ot-app>div{grid-template-columns:auto minmax(0,1fr)}.ot-app .badges{grid-column:1/-1;justify-content:flex-start!important}}
/* bandeau fin de l'app sous le titre (11-12) */
.ot-bd{box-sizing:border-box;max-width:900px;margin:-8px auto 26px;padding:0 20px}
.ot-bd>div{display:flex;align-items:center;gap:14px;padding:9px 12px 9px 10px;border-radius:16px;border:1px solid rgba(212,175,106,.3);
 background:linear-gradient(90deg,rgba(212,175,106,.13),rgba(212,175,106,.04) 62%,rgba(255,255,255,.015))}
.ot-bd img.ot-bd-i{display:block;flex:none;width:40px;height:40px;margin:0!important;border:0!important;border-radius:10px!important;box-shadow:0 6px 16px -8px rgba(0,0,0,.85)}
.ot-bd p{flex:1 1 auto;min-width:0;margin:0!important;font:14.5px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);text-align:left;text-wrap:pretty}
.ot-bd p b{color:#fff2d6;font-weight:600}
.ot-bd .badges{flex:none;margin:0!important;gap:8px!important;justify-content:flex-end!important}
@media(max-width:720px){.ot-bd>div{flex-wrap:wrap;justify-content:center;gap:10px 12px}.ot-bd p{flex-basis:calc(100% - 56px)}.ot-bd .badges{width:100%;justify-content:center!important}}
/* corps de page */
.ot .pl-body{margin-top:44px}
.ot-fig{margin:6px 0 22px}
.ot-fig img{display:block;width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;border-radius:22px;border:1px solid rgba(212,175,106,.3);margin:0;box-shadow:0 30px 70px -40px rgba(0,0,0,.9)}
.ot-fig figcaption{font:13.5px/1.5 'Avenir Next',sans-serif;color:var(--dim);margin-top:8px;text-align:center}
.pl-art .ot-go{display:inline-flex;align-items:center;gap:8px;margin:6px 0 10px;padding:11px 20px;border:1px solid rgba(212,175,106,.6);border-radius:99px;
 text-decoration:none;font:600 14.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--gold)}
.pl-art .ot-go:hover{background:rgba(212,175,106,.12)}
.ot-lies{list-style:none;padding:0;margin:14px 0 8px;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
.ot-lies a{display:flex;flex-direction:column;gap:6px;height:100%;box-sizing:border-box;padding:14px 16px;border-radius:16px;border:1px solid var(--line);background:rgba(255,255,255,.02);text-decoration:none}
.ot-lies a:hover{border-color:rgba(212,175,106,.6)}
.ot-lies em{font:600 11px/1 'Avenir Next',sans-serif;letter-spacing:.14em;text-transform:uppercase;font-style:normal;color:var(--accc)}
.ot-lies b{font:600 19px/1.25 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.pl-art .ot-lies a{color:inherit}
/* autres outils (bas de page) et page d'ensemble */
.ot-autres{max-width:1180px;margin:46px auto 0;padding:0 20px}
.ot-autres>h2{font-size:clamp(26px,3.2vw,34px);color:#fff7e8;font-weight:500;margin:10px 0 6px;text-align:center}
.ot-autres>p{text-align:center;margin:0 0 20px;font:15px/1.5 'Avenir Next',sans-serif;color:var(--muted)}
.ot-grid{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.ot-grid a{position:relative;display:grid;grid-template-columns:48px minmax(0,1fr);gap:14px;align-items:start;height:100%;box-sizing:border-box;padding:16px;border-radius:20px;
 border:1px solid rgba(var(--acc-rgb),.3);background:linear-gradient(180deg,rgba(var(--acc-rgb),.08),rgba(255,255,255,.01));text-decoration:none;color:var(--ink);transition:border-color .2s,box-shadow .2s,transform .2s}
.ot-grid a:hover{border-color:rgba(var(--acc-rgb),.75);box-shadow:0 18px 40px -26px rgba(var(--acc-rgb),.85);transform:translateY(-2px)}
.ot-gi{display:flex;align-items:center;justify-content:center;width:48px;height:48px;border-radius:50%;color:rgb(var(--acc-rgb));border:1px solid rgba(var(--acc-rgb),.45);background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.22),rgba(var(--acc-rgb),.03) 70%)}
.ot-gi svg{width:26px;height:26px}
.ot-grid .ot-gi{width:54px;height:54px;flex:none}.ot-gi img.ot-ic{width:46px;height:46px}
img.ot-ic{display:block;flex:none;max-width:none;margin:0!important;padding:0;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
.ot-grid b,.ot-grid h3{display:block;margin:2px 0 5px;font:600 21px/1.18 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.ot-grid span{display:block;font:14px/1.5 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted)}
.ot-grid em{display:inline-block;margin-top:8px;font:600 12.5px/1 'Avenir Next',sans-serif;font-style:normal;color:rgb(var(--acc-rgb))}
.ot-grid a[aria-current]{border-style:dashed;opacity:.6}
@media(max-width:560px){.ot-grid{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.ot-grid a{transition:none}.ot-grid a:hover{transform:none}.ot-barre i{transition:none}}
"""

HUB_CSS = """
.oth .pl-hero{grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr)}
.oth .pl-hero h1{font-size:clamp(36px,5.2vw,60px)}
.ot-orb{position:relative;justify-self:center;width:min(100%,420px);aspect-ratio:1;margin:0}
.ot-orb::before{content:"";position:absolute;inset:18%;border-radius:50%;background:radial-gradient(circle at 50% 42%,rgba(243,217,164,.34),rgba(212,175,106,.10) 52%,rgba(122,96,180,.14) 70%,rgba(10,10,20,0) 72%);
 box-shadow:0 0 90px -10px rgba(212,175,106,.45);animation:ot-souffle 10s ease-in-out infinite}
.ot-orb::after{content:"";position:absolute;inset:6%;border-radius:50%;border:1px dashed rgba(212,175,106,.28)}
.ot-orb ol{list-style:none;margin:0;padding:0;position:absolute;inset:0;animation:ot-tour 120s linear infinite}
.ot-orb li{position:absolute;left:50%;top:50%;width:52px;height:52px;margin:-26px;transform:rotate(var(--a)) translate(min(43vw,182px)) rotate(calc(-1 * var(--a)))}
.ot-orb li.in{transform:rotate(var(--a)) translate(min(26vw,108px)) rotate(calc(-1 * var(--a)))}
.ot-orb a{display:flex;align-items:center;justify-content:center;width:52px;height:52px;border-radius:50%;color:rgb(var(--acc-rgb));text-decoration:none;
 border:1px solid rgba(var(--acc-rgb),.55);background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.28),#0f0e1c 72%);box-shadow:0 0 24px -6px rgba(var(--acc-rgb),.7);
 animation:ot-tour 120s linear infinite reverse;transition:transform .2s}
.ot-orb a:hover,.ot-orb a:focus-visible{transform:scale(1.14)}
.ot-orb svg{width:26px;height:26px}
.ot-orb a img.ot-ic{width:48px;height:48px}
.ot-orb .c{position:absolute;inset:38%;display:flex;align-items:center;justify-content:center;border-radius:50%;color:#F3D9A4}
.ot-orb .c svg{width:46%;height:46%}
.ot-orb .c img.ot-ic{width:74%;height:74%}
img.ot-ic{display:block;flex:none;max-width:none;margin:0!important;padding:0;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
@keyframes ot-tour{to{transform:rotate(360deg)}}
@keyframes ot-souffle{0%,100%{transform:scale(.9);opacity:.85}50%{transform:scale(1.06);opacity:1}}
@media(prefers-reduced-motion:reduce){.ot-orb ol,.ot-orb a,.ot-orb::before{animation:none}}
@media(max-width:860px){.oth .pl-hero{grid-template-columns:1fr}.ot-orb{width:min(88%,340px)}}
.ot-grp{max-width:1180px;margin:0 auto;padding:0 20px}
.ot-grp+.ot-grp{margin-top:38px}
.ot-grp>h2{display:flex;align-items:center;gap:12px;font-size:clamp(27px,3.4vw,36px);color:#fff7e8;font-weight:500;margin:0 0 6px}
.ot-grp>h2::before{content:"✦";font-size:14px;color:var(--gold)}
.ot-grp>p{margin:0 0 18px;max-width:70ch;font:16px/1.6 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted)}
.oth .pl-body{margin-top:56px}
"""

# Panneau « Outils gratuits » des autres pages du site (blog, catégories, guides, objectifs, accueils)
PANNEAU_CSS = """
.otp{margin:34px 0 26px;padding:20px 20px 18px;border-radius:22px;border:1px solid rgba(212,175,106,.38);
 background:radial-gradient(90% 120% at 0% 0%,rgba(212,175,106,.12),rgba(255,255,255,.015) 60%),#0f0e1c;font-family:'Avenir Next','Segoe UI',system-ui,sans-serif;clear:both}
.otp-h{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:6px 16px;margin:0 0 14px}
.otp-e{margin:0;font:600 11.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif!important;letter-spacing:.16em;text-transform:uppercase;color:var(--gold,#D4AF6A)!important}
.otp-t{flex:1 1 100%;order:2;margin:2px 0 0!important;font:600 22px/1.2 'Cormorant Garamond',Georgia,serif!important;color:#fff7e8!important}
.otp-all{order:1;font:600 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--gold,#D4AF6A)!important;text-decoration:none!important;white-space:nowrap}
.otp-all:hover{text-decoration:underline!important}
.otp ul{list-style:none!important;padding:0!important;margin:0!important;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.otp li{margin:0!important;padding:0!important}
.otp li::before,.otp li::marker{display:none;content:none}
.otp li a{display:flex;align-items:center;gap:11px;height:100%;box-sizing:border-box;padding:10px 12px;border-radius:14px;border:1px solid rgba(255,255,255,.1);
 background:rgba(255,255,255,.025);text-decoration:none!important;color:var(--ink,#ECE6DA)!important;transition:border-color .15s,background .15s}
.otp li a:hover{border-color:rgba(var(--acc-rgb),.7);background:rgba(var(--acc-rgb),.08)}
.otp-i{flex:0 0 38px;display:flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:50%;color:rgb(var(--acc-rgb));
 border:1px solid rgba(var(--acc-rgb),.45);background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.24),rgba(var(--acc-rgb),.03) 70%)}
.otp-i svg{width:21px;height:21px}
.otp .otp-i{flex:0 0 44px;width:44px;height:44px}.otp-i img.ot-ic{width:38px;height:38px}
img.ot-ic{display:block;flex:none;max-width:none;margin:0!important;padding:0;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
.otp li b{display:block;font:600 17px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.otp li em{display:block;margin-top:2px;font:normal 12.5px/1.35 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted,#B8B1C9)}
@media(max-width:760px){.otp ul{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:420px){.otp{padding:16px 14px}.otp ul{grid-template-columns:1fr}.otp li em{display:none}}
"""

# Entrée « Outils » du menu principal de l'ordinateur (menu à part, doré) ; menu du téléphone : piliers.MENU_MOBILE_CSS (11-12)
MENU_CSS = """
details.mnu.mnu-ot>summary{color:#F3D9A4}
.mnu-ot summary .mnu-n{font:600 10px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.04em;color:#161122;background:linear-gradient(135deg,#E2C285,#b8934f);border-radius:99px;padding:3px 6px 2px;margin-left:2px}
.mnu .mnu-ots{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px 22px}
.mnu .mnu-ots>div>b{display:block;font:600 11px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin:4px 0 6px 10px}
.mnu .mnu-p .mnu-ots ul{display:block}
.mnu .mnu-p .mnu-ots a{gap:10px}
.mnu .mnu-p a .mnu-oi{flex:0 0 26px;display:flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;color:rgb(var(--acc-rgb));border:1px solid rgba(var(--acc-rgb),.45);background:rgba(var(--acc-rgb),.1)}
.mnu .mnu-p a .mnu-oi svg{width:15px;height:15px}
.mnu .mnu-p a .mnu-oi{flex:0 0 32px;width:32px;height:32px}.mnu .mnu-p a .mnu-oi img.ot-ic{width:28px;height:28px}
img.ot-ic{display:block;flex:none;max-width:none;margin:0!important;padding:0;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
"""
MOTS_OUTIL = {'fr': ('outil', 'outils'), 'en': ('tool', 'tools'), 'es': ('herramienta', 'herramientas')}


def menu_outils(lang, current=None):
    """(menu « Outils » pour ordinateur, section « Outils gratuits » du menu du téléphone) ; ('', '') sans outils dans la langue.
    11-12 : sur téléphone, les 19 outils sont repliés par groupes (un accordéon par groupe, icônes des premiers outils en
    aperçu) ; le groupe de la page ouverte est déplié (piliers.menu_mobile, styles piliers.MENU_MOBILE_CSS)."""
    L = liste(lang); hub = chemin(lang, None)
    if not L or not hub: return '', ''
    c = COMMUN[lang]; H = textes_hub(lang) or {}
    gn = H.get('groupes', {})
    cols = ''
    for g in GROUPES:
        xs = [x for x in L if x['groupe'] == g]
        if not xs: continue
        cols += (f'<div><b>{E((gn.get(g) or {}).get("court") or g)}</b><ul>' + ''.join(
            f'<li><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}"' + (' aria-current="page"' if current == x['h'] else '')
            + f'><span class="mnu-oi">{icone(x["cle"], taille=28, lang=lang)}</span>{E(x["nom"])}</a></li>' for x in xs) + '</ul></div>')
    tous = f'<p class="mnu-all"><a href="{hub}">{E(c["tous"])} ({len(L)}) →</a></p>'
    det = (f'<details class="mnu mnu-ot"><summary' + (' class="on"' if current and current.startswith(hub) else '')
           + f'>{E(c["outils"])}</summary><div class="mnu-p"><div class="mnu-in"><b class="mnu-t">{E(c["outils_t"])}</b>'
           + f'<div class="mnu-ots">{cols}</div>{tous}</div></div></details>')
    import piliers
    mots = MOTS_OUTIL[lang]
    grp = ''
    for g in GROUPES:
        xs = [x for x in L if x['groupe'] == g]
        if not xs: continue
        grp += piliers.accordeon(
            (gn.get(g) or {}).get('court') or g,
            ''.join(f'<i style="--acc-rgb:{x["acc"]}">{icone(x["cle"], taille=26, lang=lang)}</i>' for x in xs[:3]),
            '<ul>' + ''.join(f'<li><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}"' + (' aria-current="page"' if current == x['h'] else '')
                             + f'><span class="mm-ic">{icone(x["cle"], taille=34, lang=lang)}</span><span>{E(x["nom"])}</span></a></li>'
                             for x in xs) + '</ul>',
            any(current == x['h'] for x in xs), f'{len(xs)} {mots[len(xs) > 1]}')
    sec = (f'<p class="mm-h">{E(c["outils_t"])}</p><div class="mm-c">{grp}<p class="mm-all"><a href="{hub}"'
           + (' aria-current="page"' if current in (hub, hub + 'index.html') else '')
           + f'>{E(c["tous"])} ({len(L)})<span aria-hidden="true">→</span></a></p></div>')
    return det, sec


def choix(lang, sujet='', sauf=None, n=6):
    """Outils du panneau d'une page : d'après son sujet (adresse, titre), sinon les vedettes."""
    dispo = {x['cle']: x for x in liste(lang)}
    s = sujet.lower()
    for rx, ks in SUJETS:
        if re.search(rx, s):
            pris = [k for k in ks if k in dispo and k != sauf]
            break
    else:
        pris = []
    for k in VEDETTES + [x for x in dispo]:
        if len(pris) >= n: break
        if k in dispo and k != sauf and k not in pris: pris.append(k)
    return [dispo[k] for k in pris[:n]]


def panneau(lang, sujet='', sauf=None, n=6):
    """Petit panneau « Outils gratuits » à poser sur une page du site ('' sans outils dans la langue)."""
    xs = choix(lang, sujet, sauf, n); hub = chemin(lang, None)
    if not xs or not hub: return ''
    c = COMMUN[lang]; tot = len(liste(lang))
    return (f'<aside class="otp" data-otx aria-label="{E(c["outils_t"])}"><div class="otp-h"><p class="otp-e">✦ {E(c["outils_t"])}</p>'
            f'<a class="otp-all" href="{hub}">{E(c["tous"])} ({tot}) →</a><p class="otp-t">{E(c["p_t"])}</p></div><ul>'
            + ''.join(f'<li><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}"><span class="otp-i">{icone(x["cle"], taille=38, lang=lang)}</span>'
                      f'<span><b>{E(x["nom"])}</b><em>{E(court(x["carte"]))}</em></span></a></li>' for x in xs)
            + '</ul></aside>')


# Vitrine des accueils (/fr/, /en/, /es/ : scripts/site/build_site.py) : 6 grandes tuiles, les autres outils en pastilles, l'app
VITRINE_CSS = """
#outils{position:relative}
#outils::before{content:"";position:absolute;inset:-40px 0 auto;height:420px;pointer-events:none;
 background:radial-gradient(60% 70% at 18% 30%,rgba(212,175,106,.10),transparent 70%),radial-gradient(50% 60% at 85% 20%,rgba(122,96,180,.12),transparent 70%)}
#outils .wrap{position:relative}
.otv-top{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:10px 28px;margin-bottom:26px}
.otv-top .sec-head{margin-bottom:0}
.otv-all{display:inline-flex;align-items:center;gap:8px;padding:11px 18px;border-radius:999px;border:1px solid rgba(212,175,106,.55);color:var(--gold2);text-decoration:none;font-weight:600;font-size:15px;white-space:nowrap;transition:background .2s,color .2s}
.otv-all:hover{background:var(--gold);color:#0A0A14}
.otv-v{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.otv-v a{position:relative;display:grid;grid-template-columns:64px minmax(0,1fr);grid-template-rows:auto 1fr auto;column-gap:16px;height:100%;box-sizing:border-box;padding:20px 20px 18px;border-radius:22px;
 border:1px solid var(--line);background:radial-gradient(120% 90% at 0% 0%,rgba(var(--acc-rgb),.16),rgba(var(--acc-rgb),0) 62%),var(--bg2);text-decoration:none;color:var(--ink);overflow:hidden;transition:transform .25s,border-color .25s,box-shadow .25s}
.otv-v a:hover,.otv-v a:focus-visible{transform:translateY(-4px);border-color:rgba(var(--acc-rgb),.65);box-shadow:0 18px 40px -18px rgba(var(--acc-rgb),.55)}
.otv-i{grid-row:1/4;align-self:start;display:flex;align-items:center;justify-content:center;width:64px;height:64px;border-radius:50%;color:rgb(var(--acc-rgb));
 border:1px solid rgba(var(--acc-rgb),.5);background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.3),rgba(var(--acc-rgb),.04) 70%);box-shadow:0 0 30px -8px rgba(var(--acc-rgb),.75)}
.otv-i svg{width:32px;height:32px}
.otv-i img.ot-ic{width:60px;height:60px}
img.ot-ic{display:block;flex:none;max-width:none;margin:0!important;padding:0;border:0!important;border-radius:0!important;background:none!important;box-shadow:none!important;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
.otv-v a:hover .otv-i{box-shadow:0 0 38px -4px rgba(var(--acc-rgb),.9)}
.otv-v b{font-family:"Cormorant Garamond",Georgia,serif;font-size:24px;font-weight:600;line-height:1.1;color:#fff7e8}
.otv-v em{font-style:normal;font-size:14.5px;line-height:1.45;color:var(--muted);margin-top:6px}
.otv-v .otv-go{margin-top:12px;font-size:13px;font-weight:600;letter-spacing:.04em;color:rgb(var(--acc-rgb))}
.otv-et{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:22px 0 0}
.otv-et>span{font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);margin-right:6px}
.otv-et a{display:inline-flex;align-items:center;gap:8px;padding:6px 13px 6px 7px;border-radius:999px;border:1px solid var(--line);background:rgba(255,255,255,.03);color:var(--ink);text-decoration:none;font-size:14.5px;transition:border-color .2s,background .2s}
.otv-et a:hover{border-color:rgba(var(--acc-rgb),.7);background:rgba(var(--acc-rgb),.1)}
.otv-et a i{display:flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;color:rgb(var(--acc-rgb));border:1px solid rgba(var(--acc-rgb),.45);background:rgba(var(--acc-rgb),.1)}
.otv-et a i svg{width:15px;height:15px}
.otv-et a i{width:32px;height:32px}.otv-et a i img.ot-ic{width:28px;height:28px}
.otv-app{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px 22px;margin-top:26px;padding:18px 22px;border-radius:20px;
 border:1px solid rgba(212,175,106,.32);background:linear-gradient(135deg,rgba(212,175,106,.12),rgba(255,255,255,.02))}
.otv-app p{margin:0;color:var(--ink);font-size:16px;max-width:62ch}
.otv-app .cta{padding:12px 22px}
@media(max-width:900px){.otv-v{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:560px){.otv-v{grid-template-columns:1fr}.otv-v a{grid-template-columns:52px minmax(0,1fr);padding:16px}.otv-i{width:52px;height:52px}.otv-i svg{width:26px;height:26px}.otv-i img.ot-ic{width:48px;height:48px}.otv-v b{font-size:22px}
 .otv-all{width:100%;justify-content:center}.otv-app .cta{width:100%;justify-content:center}}
@media(prefers-reduced-motion:reduce){.otv-v a,.otv-v a:hover{transition:none;transform:none}}
"""


def vitrine(lang):
    """08-12 : section « Outils gratuits » des pages d'accueil ('' sans outils dans la langue). Textes : clé « accueil » de hub_<langue>.json."""
    L = liste(lang); hub = chemin(lang, None); H = textes_hub(lang) or {}
    a = H.get('accueil')
    if not L or not hub or not a: return ''
    c = COMMUN[lang]; n = str(len(L))
    v = [x for k in VEDETTES for x in L if x['cle'] == k][:6]
    autres = [x for x in L if x not in v]
    tuiles = ''.join(f'<li><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}"><span class="otv-i">{icone(x["cle"], taille=60, lang=lang)}</span><b>{E(x["nom"])}</b>'
                     f'<em>{E(x["carte"])}</em><span class="otv-go">{E(a.get("ouvrir") or c["ouvrir"])} →</span></a></li>' for x in v)
    pastilles = ('<p class="otv-et"><span>' + E(a['et']) + '</span>' + ''.join(
        f'<a href="{x["h"]}" style="--acc-rgb:{x["acc"]}"><i>{icone(x["cle"], taille=28, lang=lang)}</i>{E(x["nom"])}</a>' for x in autres) + '</p>') if autres else ''
    return (f'<section id="outils"><div class="wrap"><div class="otv-top"><div class="sec-head"><div class="kicker">✦ {E(c["outils_t"])}</div>'
            f'<h2>{E(a["h2"])}</h2><p>{E(a["p"].replace("{outils}", n))}</p></div>'
            f'<a class="otv-all" href="{hub}">{E(a["tous"].replace("{outils}", n))} →</a></div>'
            f'<ul class="otv-v">{tuiles}</ul>{pastilles}'
            f'<div class="otv-app"><p>{E(a["app"])}</p><a class="cta" href="/app/" data-ot-app="accueil">✦ {E(c["dans_app_b"])}</a></div></div></section>')


EXCLUES = re.compile(r'/(partenaires|partners|colaboradores|legal|mentions|confidentialite|privacy|privacidad|terms|cgu|conditions|terminos|aviso)', re.I)


def injecte(path, h):
    """08-12 : pose le panneau « Outils gratuits » sur une page du site écrite par app_pages._write (catégories, mondes,
    thèmes, piliers, objectifs, séances…), juste avant le bandeau final de l'app, sinon en bas du contenu. Jamais sur les
    pages des outils, les pages légales, ni deux fois."""
    m = re.match(r'/(fr|en|es)/', path or '')
    if not m or 'class="otp"' in h or EXCLUES.search(path): return h
    lang = m.group(1)
    if f'/{lang}/{DIR[lang]}/' in path or any(path == chemin(lang, k) for k in OUTILS): return h
    if '</main>' not in h: return h
    t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    sujet = ' '.join([path, html.unescape(re.sub(r'<[^>]+>', ' ', t.group(1))) if t else ''])
    p = panneau(lang, sujet)
    if not p: return h
    fin = h.rfind('</main>')
    i = h.rfind('<div class="cta">', 0, fin)
    j = i if i >= 0 else fin
    return h[:j] + p + h[j:]


def court(txt, n=58):
    """Une ligne de description, coupée au dernier mot entier (jamais de mot coupé ni de « … »)."""
    if not txt or len(txt) <= n: return txt or ''
    t = txt[:n]
    t = t[:t.rfind(' ')] if ' ' in t else t
    return t.rstrip(' ,;:·—-')


# ───────────────────────────── bas de l'outil dans l'app : méditations du thème et séances déjà faites (18-12) ─────────────────────────────
SEA = {
    'fr': {'m': 'Méditations sur ce thème', 'h': 'Tes séances sur ce thème', 'min': 'min', 'fois': '{n} fois', 'auj': 'Aujourd’hui', 'hier': 'Hier', 're': 'Réécouter « {t} »'},
    'en': {'m': 'Meditations on this theme', 'h': 'Your sessions on this theme', 'min': 'min', 'fois': '{n} times', 'auj': 'Today', 'hier': 'Yesterday', 're': 'Listen again to “{t}”'},
    'es': {'m': 'Meditaciones sobre este tema', 'h': 'Tus sesiones sobre este tema', 'min': 'min', 'fois': '{n} veces', 'auj': 'Hoy', 'hier': 'Ayer', 're': 'Volver a escuchar «{t}»'},
}
DESSIN_CSS = """
/* 18-12 (soir) : une séance que l'app seule connaît (commun.js, dessinApp) : médaillon « lecture », ou l'image d'une séance du dragon */
.ot-med a>span:first-child:empty,.ot-sea a>span:first-child:empty{width:50px;height:50px;border-radius:50%;box-sizing:border-box;border:1.5px solid rgba(243,217,164,.5);background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M9 6.8v10.4l8.6-5.2z' fill='%23F3D9A4'/%3E%3C/svg%3E") center/26px no-repeat,radial-gradient(circle at 50% 35%,rgba(243,217,164,.26),rgba(243,217,164,.05))}
.ot-med a>span.ot-dr:first-child:empty,.ot-sea a>span.ot-dr:first-child:empty{border:0;border-radius:10px;background:none 0 0/400% 300% no-repeat}
"""
SEA_CSS = """
/* 18-12 : bas de l'outil, dans l'app (C.bloc_seances). Rien n'y est « positionné » : le plein écran des outils passe toujours devant */
.ot-sea{margin:26px 0 6px;text-align:left;font:15px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--ink)}
.resp .ot-sea{margin-top:20px;padding-top:18px;border-top:1px solid rgba(255,255,255,.1)}
.ot-sea[hidden],.ot-sea [hidden]{display:none!important}
.ot-sea-m+.ot-sea-h{margin-top:26px}
.ot-sea-t{margin:0 0 12px!important;font:600 23px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.ot-sea ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,270px),1fr));gap:10px}
.ot-sea li{margin:0;padding:0;min-width:0}
.ot-sea li::before{display:none}
.ot-sea a{display:grid;grid-template-columns:50px minmax(0,1fr);gap:12px;align-items:center;height:100%;box-sizing:border-box;padding:10px 12px;border-radius:16px;
 border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03);text-decoration:none;color:inherit}
.ot-sea a:active{background:rgba(212,175,106,.1)}
.ot-sea a:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.ot-sea img{display:block;width:50px;height:50px;margin:0;border:0;border-radius:12px;background:radial-gradient(circle,rgba(var(--acc-rgb,212,175,106),.2),rgba(0,0,0,0) 70%)}
.ot-sea b{display:block;font:600 18.5px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.ot-sea em{display:block;margin-top:3px;font:normal 12.5px/1.35 'Avenir Next',system-ui,sans-serif;color:#E9CF98;font-variant-numeric:tabular-nums}
.ot-sea span span{display:block;margin-top:3px;font-size:13.5px;line-height:1.45;color:var(--muted)}
.ot-sea-h a{grid-template-columns:minmax(0,1fr) 38px}
.ot-sea-h a>i{display:grid;place-items:center;width:36px;height:36px;border:1px solid rgba(212,175,106,.55);border-radius:50%}
.ot-sea-h a>i::after{content:"";margin-left:3px;border:solid transparent;border-width:6.5px 0 6.5px 11px;border-left-color:#F3D9A4}
"""


# ───────────────────────────── contexte d'un outil ─────────────────────────────
def contexte(ap, bb, lang, cle, cat, P, d):
    """Tout ce qu'un module _tools/outils_ui/<clé>.py peut utiliser pour dessiner son outil."""
    import objectifs, magasins
    ty = lambda x: typo(ap, lang, x)
    meds = {m['id']: (cid, m) for cid, c in cat['categories'].items() for m in c['meds']}
    tl = ap.L[lang]; cm = COMMUN[lang]

    def seance(mid):
        if mid not in meds: return None
        cid, m = meds[mid]
        if cid not in P[lang].get('categories', {}) or not m['title'].get(lang): return None
        return {'id': mid, 'titre': m['title'][lang], 'desc': (m.get('desc') or {}).get(lang, ''), 'min': ap.dmin(m, lang),
                'niveau': tl['level'].get(m['level'], m['level']), 'cat': cat['categories'][cid]['name'][lang], 'cid': cid,
                'h': ap.u(lang, 'med', P[lang]['categories'][cid]['slug']) + '#' + mid,
                'icone': objectifs.icone_med(ap, lang, mid, m['title'][lang])}

    def seances(mids, pourquoi=None, n=None):
        xs = [x for x in (seance(m) for m in mids) if x][:n]
        if not xs: return ''
        return '<ul class="ot-med">' + ''.join(
            f'<li><a href="{x["h"]}">{x["icone"] or "<span></span>"}<span><b>{E(x["titre"])}</b><em>{x["min"]} {E(cm["min"])} · {E(x["niveau"])} · {E(x["cat"])}</em>'
            + (f'<span>{E(ty((pourquoi or {}).get(x["id"], "")))}</span>' if (pourquoi or {}).get(x['id']) else '')
            + '</span></a></li>' for x in xs) + '</ul>'

    def bloc_seances(theme, mids, pourquoi=None, site=False, histo=False):
        """18-12 : bas de l'outil, dans l'app : « Méditations sur ce thème » (3 à 5, chacune avec sa phrase de lien), puis « Tes
        séances sur ce thème » (les dernières terminées : date, titre, minutes, lien pour réécouter ; caché s'il n'y en a pas).
        theme : catégories du catalogue (_tools/app_catalog.json) ; un identifiant de méditation est accepté aussi. mids : les
        méditations proposées, dans l'ordre (l'app met d'abord celles qui sont ouvertes, puis celles qui ne sont pas faites).
        commun.js le dessine (blocs), et le redessine à chaque « mdo-seances ». Il doit être DANS la section de l'outil, la seule
        visible dans l'app ; un <template> de résultat convient aussi : il se dessine quand la page l'ajoute. Sur le site il reste
        caché (l'article montre déjà ces méditations), sauf site=True. histo=True, sans mids : « Tes séances » seulement (outils
        du sommeil : pour_dormir.py montre déjà les méditations)."""
        xs = [x for x in (seance(m) for m in mids) if x]
        if not xs and not histo: return ''
        pc = P[lang].get('categories', {}); s = SEA[lang]
        liens = {k: ap.u(lang, 'med', pc[k]['slug']) for k in theme if k in cat['categories'] and k in pc}
        liens.update({x['id']: x['h'] for x in [y for y in (seance(k) for k in theme if k in meds) if y] + xs})
        js = lambda v: E(json.dumps(v, ensure_ascii=False, separators=(',', ':')))
        li = ''.join(f'<li data-id="{E(x["id"])}"><a href="{x["h"]}">{x["icone"] or "<i></i>"}<span><b>{E(x["titre"])}</b><em>{x["min"]} {E(cm["min"])} · {E(x["niveau"])}</em>'
                     + (f'<span>{E(ty(pourquoi[x["id"]]))}</span>' if (pourquoi or {}).get(x['id']) else '') + '</span></a></li>' for x in xs)
        titre = lambda t: f'<p class="ot-sea-t" role="heading" aria-level="2">{E(ty(t))}</p>'
        return (f'<div class="ot-sea"{" data-site" if site else ""} data-liens="{js(liens)}" data-t="{js({k: ty(v) for k, v in s.items() if k not in ("m", "h")})}" hidden>'
                f'<template><div class="ot-sea-m">{titre(s["m"])}<ul>{li}</ul></div><div class="ot-sea-h" hidden>{titre(s["h"])}<ul></ul></div></template></div>')

    def app(texte=None, ou='outil'):
        return f'<a class="ot-btn" href="/app/" data-ot-app="{E(cle)}-{E(ou)}"><span aria-hidden="true">✦</span>{E(texte or cm["app_b"])}</a>'

    def badges(h=40, ou='outil'):
        return magasins.rangee(lang, h, '0', f'outil-{cle}-{ou}')

    def bloc_app(texte, ou='resultat'):
        """Encadré « continuer dans l'app » d'un résultat : une phrase et les badges des magasins."""
        return f'<div class="ot-r-app"><p>{E(ty(texte))}</p>{badges(40, ou)}</div>'

    def resultat(titre, texte='', points=(), mids=(), pourquoi=None, app_texte=None, extra='', eyebrow=None, seances_t=None):
        h = f'<div class="ot-r"><p class="ot-k">{E(eyebrow or cm["resultat"])}</p><p class="ot-r-h">{titre}</p>'
        if texte: h += f'<p class="ot-r-p">{texte}</p>'
        h += extra
        if points: h += '<ul class="ot-r-l">' + ''.join(f'<li>{p}</li>' for p in points) + '</ul>'
        sm = seances(mids, pourquoi) if mids else ''
        if sm: h += f'<p class="ot-r-t">{E(seances_t or cm["seances_app"])}</p>{sm}'
        if app_texte: h += bloc_app(app_texte)
        return h + '</div>'

    def parcours(titre, texte, bouton, resultats, meta=()):
        """Questionnaire complet (écran d'accueil, questions, résultats déjà écrits) pour assets/outils/parcours.js."""
        return (f'<div class="ot-pc" data-pc="{E(cle)}"><div class="ot-pc-intro" data-ecran="intro">'
                + (('<ul class="ot-pc-meta">' + ''.join(f'<li>{E(m)}</li>' for m in meta) + '</ul>') if meta else '')
                + f'<p class="ot-h">{E(titre)}</p><p class="ot-p">{E(texte)}</p>'
                f'<button type="button" class="ot-btn" data-go>{E(bouton)}</button><p class="ot-pc-dernier" data-dernier hidden></p></div>'
                f'<div class="ot-pc-q" data-ecran="q" hidden><div class="ot-pc-top"><button type="button" class="ot-pc-ret" data-ret aria-label="{E(cm["retour"])}">←</button>'
                f'<div class="ot-barre ot-pc-barre"><i></i></div><span class="ot-pc-n">{E(cm["question"])} <b>1</b> {E(cm["sur"])} <i>…</i></span></div>'
                f'<fieldset><legend class="ot-pc-quest" tabindex="-1"></legend><p class="ot-pc-aide" hidden></p><div class="ot-pc-opts"></div></fieldset>'
                f'<div class="ot-pc-expl" role="status" hidden></div><button type="button" class="ot-btn" data-suite hidden>{E(cm["suivant"])}</button></div>'
                f'<div class="ot-pc-res" data-ecran="res" tabindex="-1" hidden></div>'
                + ''.join(f'<template data-r="{E(k)}">{v}</template>' for k, v in resultats.items()) + '</div>')

    nombres = dict(meds=sum(len(c['meds']) for c in cat['categories'].values()), cats=len(cat['categories']), worlds=len(cat['worlds']))
    return SimpleNamespace(
        lang=lang, cle=cle, ap=ap, bb=bb, cat=cat, P=P, E=E, R=ap.piliers.rich, ty=ty, d=d, o=d.get('outil', {}), cm=cm,
        chemin=lambda k=None: chemin(lang, k), seance=seance, seances=seances, bloc_seances=bloc_seances, app=app, badges=badges, bloc_app=bloc_app,
        resultat=resultat, parcours=parcours, n=nombres, audio=AUDIO, base='/assets/outils/', icone=icone,
        icone_son=lambda k, nom, taille: icone_son(lang, k, nom, taille),
        sons=json.load(open(os.path.join(T, 'sons_app.json'), encoding='utf-8')))



# 11-12 : pictogrammes des sons d'ambiance (minuteur, sons, body scan, Jacobson, mandala) : nom de fichier, texte
# alternatif et titre descriptifs dans la langue de la page (audit des images : ni alt vide ni nom d'un seul mot).
FICHIER_SON = {'pluie': 'son-pluie', 'ocean': 'son-ocean', 'riviere': 'son-riviere', 'foret': 'son-foret',
               'oiseaux': 'son-oiseaux', 'nuit': 'son-rossignol-nuit', 'feu': 'son-feu-de-bois', 'bols': 'son-bols-de-cristal',
               'carillons': 'son-carillons', 'monocorde': 'son-monocorde', 'aum': 'son-aum',
               'f432': 'son-nappe-432-hz', 'f528': 'son-nappe-528-hz'}
ALT_SON = {'fr': 'Pictogramme du son « {n} »', 'en': '{n} sound icon', 'es': 'Pictograma del sonido «{n}»'}


def icone_son(lang, cle, nom, taille):
    return (f'<img src="/assets/outils/icones/{FICHIER_SON.get(cle, cle)}.webp" alt="{E(ALT_SON[lang].format(n=nom))}" '
            f'title="{E(nom)}" width="{taille}" height="{taille}" loading="lazy" decoding="async">')


# ───────────────────────────── pages ─────────────────────────────
def photo(ap, lang, ph, sujet):
    """(balise <img>, chemin, alt) d'une photo de _queue/photos.json, alt = sujet + description (comme les objectifs)."""
    Q = {x['id']: x for x in json.load(open(os.path.join(ROOT, '_queue', 'photos.json'), encoding='utf-8'))}
    x = Q[ph]
    src, s440 = '/assets/blog/' + x['src'], '/assets/blog/' + x['src_s']
    alt = x.get(f'alt_{lang}') or x['alt_fr']
    if sujet: alt = f"{sujet}{' : ' if lang == 'fr' else ': '}{alt[0].lower()}{alt[1:]}"
    titre = alt if len(alt) <= 70 else (sujet if sujet and len(sujet) <= 70 else alt)   # 11-12 : texte toujours entier (seo_medias raccourcit proprement le reste)
    tag = (f'<img src="{ap.rel(src, DEPTH)}" srcset="{ap.rel(s440, DEPTH)} 440w, {ap.rel(src, DEPTH)} 760w" sizes="(max-width: 760px) 92vw, 720px" '
           f'alt="{E(alt)}" title="{E(titre)}"{ap.dims(src)} loading="lazy" decoding="async">')
    return tag, src, alt


def enveloppe(ap, bb, lang, title, desc, me, alts, src, ld, body, img_alt, css):
    import piliers
    langs = [x for x in LANGS if x in alts]
    h = bb.head(lang, title, desc, lambda x: alts[x], me, src, ld, img_alt=img_alt, og_type='website', langs=langs if langs != LANGS else None)
    h = h.replace('</style>', ap.CSS + piliers.CSS + survol(OT_CSS + DESSIN_CSS + (SEA_CSS if 'class="ot-sea"' in body else '') + css) + '</style>', 1)
    h += ap.header(lang, me, lambda x: alts.get(x, f'/{x}/'))
    foot = bb.footer_html(lang).replace('href="../"', f'href="/{lang}/"').replace('href="./"', f'href="/{lang}/blog/"')
    return polices(h + '<main class="plm">' + body + '</main>' + foot + '</body></html>')


def type_lien(lang, p):
    c = COMMUN[lang]
    if '/blog/' in p: return c['type_a']
    if f'/{lang}/{DIR[lang]}/' in p: return c['outils']
    if any(f'/{lang}/{x}/' in p for x in ('objectifs', 'goals', 'objetivos')): return c['type_o']
    if any(f'/{lang}/{x}/' in p for x in ('meditations', 'meditaciones')): return c['type_m']
    if any(f'/{lang}/{x}/' in p for x in ('seances', 'sessions', 'sesiones')): return c['type_s']
    return c['type_g']


def lies_html(ap, lang, items, cle):
    """« Pour aller plus loin » : pages du site liées à l'outil (adresse seule → titre de la page ; [texte, adresse])."""
    out = []
    for it in items or []:
        t, p = (it if isinstance(it, (list, tuple)) else (None, it))
        if not fichier(p):
            print(f'  ! outil {cle} ({lang}) : lien absent du site {p}')
            continue
        t = t or titre_page(p)
        if t: out.append(f'<li><a href="{p}"><em>{E(type_lien(lang, p))}</em><b>{E(typo(ap, lang, t))}</b></a></li>')
    return f'<ul class="ot-lies">{"".join(out)}</ul>' if out else ''


def section_outil(ap, lang, x, c):
    """Une section de texte d'une page outil (format des pages piliers) : h2, définition, paragraphes, listes, étapes,
    cartes, tableau, bouton vers l'outil, séances de l'app, figure."""
    R = ap.piliers.rich; ty = lambda y: typo(ap, lang, y)
    h = f'<section id="{E(x["id"])}"><h2>{E(x["h2"])}</h2>'
    if x.get('def'): h = f'<section id="{E(x["id"])}" class="pl-def"><h2>{E(x["h2"])}</h2><p>{R(x["def"])}</p>'
    h += x.get('_avant', '')
    h += ''.join(f'<p>{R(q)}</p>' for q in x.get('p', []))
    if x.get('steps'):
        h += '<ol class="pl-steps">' + ''.join(f'<li><b>{E(a)}</b><p>{R(b)}</p></li>' for a, b in x['steps']) + '</ol>'
    if x.get('ol'): h += '<ol class="ap-etapes">' + ''.join(f'<li>{R(b)}</li>' for b in x['ol']) + '</ol>'
    if x.get('ul'): h += '<ul>' + ''.join(f'<li>{R(b)}</li>' for b in x['ul']) + '</ul>'
    if x.get('cards'): h += '<ul class="pl-cards">' + ''.join(f'<li><b>{E(a)}</b><p>{R(b)}</p></li>' for a, b in x['cards']) + '</ul>'
    if x.get('table'):
        tb = x['table']
        h += ('<div class="pl-table"><table><thead><tr>' + ''.join(f'<th scope="col">{E(k)}</th>' for k in tb['head']) + '</tr></thead><tbody>'
              + ''.join('<tr>' + ''.join(f'<th scope="row">{R(k)}</th>' if i == 0 else f'<td>{R(k)}</td>' for i, k in enumerate(r)) + '</tr>' for r in tb['rows'])
              + '</tbody></table></div>')
    h += ''.join(f'<p>{R(q)}</p>' for q in x.get('p2', []))
    h += x.get('_ecrans', '')   # 19-12 : écrans de l'app
    if x.get('seances'): h += c.seances(x['seances'], x.get('pourquoi'))
    if x.get('essayer'):
        h += f'<a class="ot-go" href="#outil"{(" data-ot=" + chr(34) + E(x.get("essayer_v", "")) + chr(34)) if x.get("essayer_v") else ""}><span aria-hidden="true">↑</span>{E(x["essayer"])}</a>'
    return h + '</section>'


def page_outil(ap, bb, lang, cle, cat, P, alts):
    """La page d'un outil (HTML complet)."""
    import piliers
    brut = textes(cle, lang); U = ui(cle)
    c = COMMUN[lang]
    nombres = dict(meds=sum(len(x['meds']) for x in cat['categories'].values()), cats=len(cat['categories']), worlds=len(cat['worlds']))
    brut = jetons(brut, nombres)
    d = typo(ap, lang, {k: v for k, v in brut.items() if k not in ('slug', 'seo', 'desc', 'mots', 'image_alt', 'liens')})
    me = alts[lang]; url = bb.BASE + me; hub = chemin(lang, None)
    C = contexte(ap, bb, lang, cle, cat, P, d)
    widget = U.widget(C)
    D = {'cle': cle, 'lang': lang, 't': dict(c, **(d.get('outil', {}).get('t') or {}))}
    plus = dict(U.donnees(C)) if hasattr(U, 'donnees') else {}
    D['t'].update(plus.pop('t', {}) or {})
    D.update(plus)
    js = ''.join(f'<script src="/assets/outils/{n}.js?v={ver(f"assets/outils/{n}.js")}" defer></script>' for n in getattr(U, 'JS', ['commun', cle]))
    # photo (dans l'article et image de partage)
    ph = PHOTO.get(cle)
    tag, src, img_alt = photo(ap, lang, ph, brut.get('image_sujet') or brut.get('court')) if ph else ('', '/assets/brand/og-image.jpg', brut['h1'])
    # sections, sommaire
    secs = d.get('sections', [])
    for i, x in enumerate(secs):
        if tag and i == 1: x['_avant'] = f'<figure class="ot-fig">{tag}<figcaption>{E(d.get("legende") or "")}</figcaption></figure>' if d.get('legende') else f'<figure class="ot-fig">{tag}</figure>'
    import ecrans   # 19-12 : l'outil tel qu'il est dans l'app, dans la partie « Dans l'app »
    vues = ecrans.bloc(lang, ecrans.OUTILS.get(cle))
    if not (d.get('app') or {}).get('seances'):
        for x in secs:
            if x['id'] == 'app': x['_ecrans'] = vues
    corps = ''.join(section_outil(ap, lang, x, C) for x in secs)
    toc = [(x['id'], x.get('toc') or x['h2']) for x in secs]
    apb = d.get('app') or {}
    if apb.get('seances'):
        corps += (f'<section id="app"><h2>{E(apb.get("h2") or c["seances_app"])}</h2>' + ''.join(f'<p>{ap.piliers.rich(q)}</p>' for q in apb.get('p', []))
                  + vues + C.seances(apb['seances'], apb.get('pourquoi')) + '</section>')
        toc.append(('app', apb.get('toc') or apb.get('h2') or c['seances_app']))
    lies = lies_html(ap, lang, brut.get('liens'), cle)
    if lies:
        corps += f'<section id="plus-loin"><h2>{E(d.get("plus_loin_t") or c["plus_loin"])}</h2>{lies}</section>'
        toc.append(('plus-loin', d.get('plus_loin_t') or c['plus_loin']))
    faq = [tuple(q) for q in d.get('faq', [])]
    if faq:
        corps += ap.faq_html(lang, faq).replace('<section class="afaq">', '<section class="afaq" id="faq">')
        toc.append(('faq', c['faq']))
    autres = ''.join(f'<li><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}"><span class="ot-gi">{icone(x["cle"], taille=46, lang=lang)}</span><span><b>{E(x["nom"])}</b>'
                     f'<span>{E(x["carte"])}</span><em>{E(c["ouvrir"])} →</em></span></a></li>' for x in liste(lang) if x['cle'] != cle)
    bc = [(ap.L[lang]['home'], f'/{lang}/'), (c['outils'], hub), (brut.get('fil') or brut['court'], None)]
    app_t = apb.get('t') or c['app_t']; app_p = apb.get('bandeau') or ''
    body = (f'<div class="pl ot" style="--acc-rgb:{ACC[cle]}">' + (U.entete(C) if hasattr(U, 'entete') else '') + ap.crumbs(lang, bc)   # entete : les défis (defis_entete.py)
            + f'<div class="ot-hero"><span class="ot-hic">{icone(cle, taille=88, lang=lang)}</span><p class="pl-eye"><span aria-hidden="true">✦</span>{E(d.get("eye") or c["eye"])}</p>'
            f'<h1>{E(d["h1"])}</h1><p class="pl-lead">{ap.piliers.rich(d["lead"])}</p></div>' + bandeau_app(lang, cle)
            + f'<section class="ot-stage" id="outil" aria-label="{E(d.get("outil", {}).get("aria") or brut["court"])}"><script>document.documentElement.className+=" js"</script>'
            f'<div class="ot-card ot-{cle}"><div class="ot-ui">{widget}</div><p class="ot-nojs">{E(c["sansjs"])}</p></div>'
            + (U.apres(C) if hasattr(U, 'apres') else '')   # 18-12 : sous la carte, dans la section (outils du sommeil)
            + (C.bloc_seances(U.SEANCES_THEME, apb.get('seances') or [], apb.get('pourquoi'), histo=hasattr(U, 'apres')) if getattr(U, 'SEANCES_THEME', None) else '')   # 18-12
            + '<script type="application/json" id="ot-donnees">' + json.dumps(D, ensure_ascii=False).replace('<', '\\u003c') + '</script>' + js + '</section>'
            + f'<aside class="ot-app" aria-label="MeditaDream"><div><img class="ot-app-i" src="/assets/brand/icone-app-meditadream.png" alt="MeditaDream" title="MeditaDream" width="58" height="58" loading="lazy" decoding="async">'
            f'<div><b>{E(typo(ap, lang, app_t))}</b><span>{E(typo(ap, lang, app_p))}</span></div>{magasins_badges(lang, cle)}</div></aside><!--pt-ici-->'
            + f'<div class="pl-body"><nav class="pl-toc" aria-label="{E(c["sommaire"])}"><b>{E(c["sommaire"])}</b><ol>'
            + ''.join(f'<li><a href="#{E(i)}">{E(n)}</a></li>' for i, n in toc) + f'</ol></nav><article class="pl-art">{corps}{ap.cta(lang)}</article></div>'
            + f'<nav class="ot-autres" data-otx aria-label="{E(c["autres"])}"><h2>{E(c["autres"])}</h2><ul class="ot-grid">{autres}</ul></nav></div>' + piliers.TOC_JS)
    graph = [{'@type': 'WebPage', '@id': url + '#page', 'name': brut['h1'], 'headline': brut['h1'], 'description': brut['desc'], 'url': url, 'inLanguage': lang,
              'isAccessibleForFree': True, 'isPartOf': {'@type': 'WebSite', 'name': 'MeditaDream', 'url': bb.BASE + '/'},
              'primaryImageOfPage': {'@type': 'ImageObject', 'url': bb.BASE + src, 'caption': img_alt},
              'about': {'@type': 'Thing', 'name': brut.get('mots', {}).get('principal', {}).get('mot') if isinstance(brut.get('mots', {}).get('principal'), dict) else brut['court']},
              'publisher': {'@type': 'Organization', 'name': 'MeditaDream', 'url': bb.BASE + '/'}},
             ap.bc_ld(bb, bc)]
    st = [x for x in secs if x.get('steps') and x.get('howto')]
    if st:
        x = st[0]
        graph.append({'@type': 'HowTo', 'name': brut_section(brut, x['id']).get('h2', x['h2']), 'step': [
            {'@type': 'HowToStep', 'position': i + 1, 'name': a, 'text': ap.piliers.plain(b)} for i, (a, b) in enumerate(brut_section(brut, x['id'])['steps'])]})
    if apb.get('seances'):
        xs = [C.seance(m) for m in apb['seances']]; xs = [x for x in xs if x]
        if xs: graph.append({'@type': 'ItemList', 'name': brut.get('app', {}).get('h2') or c['seances_app'], 'numberOfItems': len(xs), 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': x['titre'], 'url': bb.BASE + x['h']} for i, x in enumerate(xs)]})
    if brut.get('faq'):
        graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': ap.piliers.plain(r)}}
                                                         for q, r in brut['faq']]})
    if hasattr(U, 'ld'): graph += U.ld(C)
    ld = ap.ld_tag({'@context': 'https://schema.org', '@graph': graph})
    return enveloppe(ap, bb, lang, brut['seo'], brut['desc'], me, alts, src, ld, body, brut.get('image_alt') or img_alt, getattr(U, 'CSS', ''))


def brut_section(brut, sid):
    return next((x for x in brut.get('sections', []) if x.get('id') == sid), {})


def magasins_badges(lang, cle):
    import magasins
    return magasins.rangee(lang, 40, '0', f'outil-{cle}')


# Bandeau fin sous le titre de chaque outil (demande d'Edouard du 11-12-2026) : badges officiels qui mènent droit au magasin ;
# sur téléphone, seul le badge du bon magasin reste (le script juste après le bandeau retire l'autre).
BANDEAU_APP = {
    'fr': ('L’app MeditaDream', 'Pour <b>plus d’outils, des sons d’ambiance et <span data-chiffre-libre>160 méditations guidées</span></b>, télécharge l’app gratuite MeditaDream.'),
    'en': ('The MeditaDream app', 'For <b>more tools, ambient sounds and <span data-chiffre-libre>160 guided meditations</span></b>, get the free MeditaDream app.'),
    'es': ('La app MeditaDream', 'Para <b>más herramientas, sonidos de ambiente y <span data-chiffre-libre>160 meditaciones guiadas</span></b>, descarga la app gratuita MeditaDream.'),
}
BANDEAU_JS = (r'''<script>(function(){var s=document.currentScript,b=s&&s.previousElementSibling,u=navigator.userAgent||'','''
              r'''k=/iPhone|iPad|iPod/.test(u)||(/Macintosh/.test(u)&&navigator.maxTouchPoints>1)?'play.google':(/Android/.test(u)?'apps.apple':'');'''
              r'''if(!b||!k)return;var a=b.querySelectorAll('a[href*="'+k+'"]');for(var i=0;i<a.length;i++)a[i].parentNode.removeChild(a[i])})()</script>''')


def bandeau_app(lang, cle):
    import magasins
    aria, texte = BANDEAU_APP[lang]
    return (f'<aside class="ot-bd" aria-label="{E(aria)}"><div><img class="ot-bd-i" src="/assets/brand/icone-app-meditadream.png" alt="MeditaDream" '
            f'title="MeditaDream" width="40" height="40" loading="lazy" decoding="async"><p>{texte}</p>'
            f'{magasins.rangee(lang, 40, "0", f"bandeau-{cle}")}</div></aside>{BANDEAU_JS}')


def page_hub(ap, bb, lang, cat, P):
    """Page d'ensemble des outils d'une langue."""
    import piliers
    brut = textes_hub(lang)
    nombres = dict(meds=sum(len(x['meds']) for x in cat['categories'].values()), cats=len(cat['categories']), worlds=len(cat['worlds']))
    L = liste(lang); nb = len(L)
    brut = jetons(brut, dict(nombres, outils=nb))
    d = typo(ap, lang, {k: v for k, v in brut.items() if k not in ('seo', 'desc', 'mots')})
    c = COMMUN[lang]; me = chemin(lang, None); url = bb.BASE + me
    alts = {x: chemin(x, None) for x in LANGS if chemin(x, None)}
    tag, src, img_alt = photo(ap, lang, 'p30', d.get('image_sujet'))
    # orbite d'icônes (héros)
    ext = [x for x in L][:12]; inn = [x for x in L][12:]
    orb = ''.join(f'<li style="--a:{round(360 * i / max(1, len(ext)) - 90)}deg"><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}" title="{E(x["nom"])}" aria-label="{E(x["nom"])}">{icone(x["cle"], taille=48, lang=lang)}</a></li>'
                  for i, x in enumerate(ext))
    orb += ''.join(f'<li class="in" style="--a:{round(360 * i / max(1, len(inn)) - 60)}deg"><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}" title="{E(x["nom"])}" aria-label="{E(x["nom"])}">{icone(x["cle"], taille=48, lang=lang)}</a></li>'
                   for i, x in enumerate(inn))
    grp = ''
    for g in GROUPES:
        xs = [x for x in L if x['groupe'] == g]
        if not xs: continue
        G = d.get('groupes', {}).get(g, {})
        grp += (f'<section class="ot-grp" id="{E(G.get("id") or g)}"><h2>{E(G.get("h2") or g)}</h2>' + (f'<p>{ap.piliers.rich(G["p"])}</p>' if G.get('p') else '')
                + '<ul class="ot-grid">' + ''.join(
                    f'<li><a href="{x["h"]}" style="--acc-rgb:{x["acc"]}"><span class="ot-gi">{icone(x["cle"], taille=46, lang=lang)}</span><span><h3>{E(x["nom"])}</h3>'
                    f'<span>{E(x["carte"])}</span><em>{E(c["ouvrir"])} →</em></span></a></li>' for x in xs) + '</ul></section>')
    secs = d.get('sections', [])
    import ecrans   # 19-12 : les outils tels qu'ils sont dans l'app
    if secs: secs[-1]['_ecrans'] = ecrans.galerie(lang, 'outils')
    C = SimpleNamespace(seances=lambda *a, **k: '')
    corps = ''.join(section_outil(ap, lang, x, C) for x in secs)
    toc = [(x['id'], x.get('toc') or x['h2']) for x in secs]
    faq = [tuple(q) for q in d.get('faq', [])]
    if faq:
        corps += ap.faq_html(lang, faq).replace('<section class="afaq">', '<section class="afaq" id="faq">')
        toc.append(('faq', c['faq']))
    bc = [(ap.L[lang]['home'], f'/{lang}/'), (c['outils'], None)]
    facts = ''.join(f'<li>{E(x)}</li>' for x in d.get('faits', []))
    body = (f'<div class="pl ot oth" style="--acc-rgb:212,175,106">' + ap.crumbs(lang, bc)
            + f'<div class="pl-hero"><div class="pl-ht"><p class="pl-eye"><span aria-hidden="true">✦</span>{E(d["eye"])}</p><h1>{E(d["h1"])}</h1>'
            f'<p class="pl-lead">{ap.piliers.rich(d["lead"])}</p><ul class="pl-facts">{facts}</ul>'
            f'<p class="pl-cta"><a class="b1" href="#{E(d.get("ancre") or "outils")}">{E(d["cta1"])} ↓</a><a class="b2" href="/app/" data-ot-app="hub">✦ {E(d["cta2"])}</a></p></div>'
            f'<div class="ot-orb" aria-label="{E(c["outils_t"])}"><span class="c">{icone("hub", taille=120, lang=lang)}</span><ol>{orb}</ol></div></div>'
            f'<div id="{E(d.get("ancre") or "outils")}">{grp}</div>'
            + f'<aside class="ot-app" aria-label="MeditaDream"><div><img class="ot-app-i" src="/assets/brand/icone-app-meditadream.png" alt="MeditaDream" title="MeditaDream" width="58" height="58" loading="lazy" decoding="async">'
            f'<div><b>{E(d["app"]["t"])}</b><span>{E(d["app"]["p"])}</span></div>{magasins_badges(lang, "hub")}</div></aside>'
            + f'<div class="pl-body"><nav class="pl-toc" aria-label="{E(c["sommaire"])}"><b>{E(c["sommaire"])}</b><ol>'
            + ''.join(f'<li><a href="#{E(i)}">{E(n)}</a></li>' for i, n in toc)
            + f'</ol></nav><article class="pl-art"><figure class="ot-fig">{tag}</figure>{corps}{ap.cta(lang)}</article></div></div>' + piliers.TOC_JS)
    graph = [{'@type': 'CollectionPage', '@id': url + '#page', 'name': brut['h1'], 'description': brut['desc'], 'url': url, 'inLanguage': lang,
              'isAccessibleForFree': True, 'isPartOf': {'@type': 'WebSite', 'name': 'MeditaDream', 'url': bb.BASE + '/'},
              'primaryImageOfPage': {'@type': 'ImageObject', 'url': bb.BASE + src, 'caption': img_alt},
              'mainEntity': {'@type': 'ItemList', 'numberOfItems': nb, 'itemListElement': [
                  {'@type': 'ListItem', 'position': i + 1, 'name': x['nom'], 'url': bb.BASE + x['h']} for i, x in enumerate(L)]}},
             ap.bc_ld(bb, bc)]
    if brut.get('faq'):
        graph.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': ap.piliers.plain(r)}}
                                                         for q, r in brut['faq']]})
    ld = ap.ld_tag({'@context': 'https://schema.org', '@graph': graph})
    return enveloppe(ap, bb, lang, brut['seo'], brut['desc'], me, alts, src, ld, body, img_alt, HUB_CSS)


RENDU = {'respiration': respiration}
SEULS = set()   # construction partielle (scripts de vérification) : seulement ces outils ; vide = tous


def build(ap, bb, P):
    """Écrit les pages des outils dans chaque langue ; renvoie [(chemin, {langue: chemin})] pour le plan du site."""
    written = []
    cat = ap.load()[0]
    for cle in OUTILS:   # exercice de respiration (27-11)
        alts = {l: chemin(l, cle) for l in P if chemin(l, cle)}
        for lang in alts:
            ap._write(alts[lang], RENDU[cle](ap, bb, lang, cat, P, alts))
            written.append((alts[lang], alts))
    for lang in LANGS:   # 08-12 : page d'ensemble et nouveaux outils
        if lang not in P or not textes_hub(lang): continue
        os.makedirs(f'{ROOT}/{lang}/{DIR[lang]}', exist_ok=True)
        hub = chemin(lang, None)
        ap._write(hub + 'index.html', page_hub(ap, bb, lang, cat, P))
        written.append((hub, {x: chemin(x, None) for x in LANGS if chemin(x, None)}))
        for k, *_ in REG:
            if k in OUTILS or not textes(k, lang) or not ui(k): continue
            if SEULS and k not in SEULS: continue
            alts = {x: chemin(x, k) for x in LANGS if textes(k, x) and chemin(x, k)}
            try:
                h = page_outil(ap, bb, lang, k, cat, P, alts)
            except Exception:   # un outil en erreur est signalé et sauté, les autres pages se construisent
                import traceback
                print(f'  ! outil {k} ({lang}) : page non construite\n' + traceback.format_exc())
                continue
            ap._write(alts[lang], h)
            written.append((alts[lang], alts))
    return written
