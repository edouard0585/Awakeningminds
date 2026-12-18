# -*- coding: utf-8 -*-
"""Défi 7 jours (11-12-2026) : une semaine pour découvrir la méditation, de 3 à 7 minutes par jour.
Sept jours, sept portes (souffle, corps, sons, gratitude, pensées, calme, silence) : chaque jour fait colore une bande d'un
arc-en-ciel dessiné à l'encre et aux crayons de couleur (papier ancien + calque des couleurs multiplié par la page).
Ce module porte aussi le moteur commun au défi 14 jours (_tools/outils_ui/defi14.py, carte de la montée) :
rendu(c, cfg), config(c, cfg), CSS. Script commun : assets/outils/defi7.js (racine .dj[data-dj]).
Chaque jour : une pratique courte (durée, trois étapes, pourquoi ça marche), un minuteur intégré (bol tibétain au début et à
la fin, jour coché à la fin), un outil du site ou un article, une séance de l'app (id du catalogue), une note de 2 000 signes.
Jours à venir lisibles mais pas cochables. Bilans : fin du défi (et mi-parcours pour 14 jours). Rappels d'agenda (.ics),
partage, carte image (canvas), « recommencer » en deux touchers. Ce navigateur seulement : mdo_<clé> (aucun compte).
Textes : _tools/outils/<clé>_<langue>.json (clé « outil », dont « jours » : un objet par jour, même ordre que PROG).
Images : assets/outils/defi7/ (arc, papier des cartes), assets/outils/defi7/icones/ (icônes d'Edouard, communes aux deux
défis), assets/outils/defi14/ (carte). Racine de l'outil : id stable « <clé>-outil » (vue web de l'app).

12-12-2026 : jour de grâce (une fois par semaine, un oubli ne casse pas la série ; une ligne discrète le dit sous la
progression) ; « Écran sombre pendant le minuteur » sous le bol (éteinte par défaut, mémorisée : assets/outils/
ecran-sombre.js) ; liens « pour t'aider » vers l'outil déjà réglé (REGLAGE).

18-12-2026 : suivi commun aux quatre pages (_tools/outils_ui/defis_suivi.py, assets/outils/defis/suivi.js) : dans l'app,
une méditation terminée coche son jour et rejoint l'historique du défi ; « Tes défis passés » en bas (mdo_defis_archive).
Dès qu'un défi est en cours, l'en-tête de la page se replie (defis_entete.py).

18-12-2026 (soir) : la plante qui pousse (defis_scenes.py, assets/outils/defis/vivant.js et scenes.js), en grand, en haut d'un défi
en cours : un lotus en 7 jours, un bosquet de bambous en 14 jours. L'arc-en-ciel et la carte de la montée passent alors sous le
jour ; à l'accueil, ils restent en haut et une phrase avec trois petites images annonce la scène, près du bouton de départ."""
import json

import defis_entete as tete
import defis_scenes as scenes
import defis_suivi as suivi

JS = ['commun', 'ecran-sombre', 'defis/suivi', 'defis/vivant', 'defis/scenes', 'defi7']   # defis/vivant : les plantes
IMG = '/assets/outils/defi7/'
ICO = '/assets/outils/defi7/icones/'
LANGS = ('fr', 'en', 'es')

# Icônes d'Edouard (texte alternatif : ce que montre l'image, dans chaque langue)
ICONES = {
    'meditante-coussin': ('Femme qui médite en tailleur sur un coussin', 'Woman meditating cross-legged on a cushion', 'Mujer que medita con las piernas cruzadas sobre un cojín'),
    'main-sur-la-terre': ('Main posée sur la terre moussue', 'Hand resting on mossy ground', 'Mano apoyada sobre la tierra con musgo'),
    'cymbales-tingsha': ('Cymbales tibétaines tingsha reliées par un cordon', 'Tibetan tingsha cymbals joined by a cord', 'Címbalos tibetanos tingsha unidos por un cordón'),
    'coupe-de-fruits': ('Coupe dorée remplie de fruits et d’une fleur', 'Golden bowl filled with fruit and a flower', 'Copa dorada llena de fruta y una flor'),
    'colombe-en-vol': ('Colombe blanche en vol, un rameau dans le bec', 'White dove in flight carrying a twig', 'Paloma blanca en vuelo con una ramita en el pico'),
    'cascade-moussue': ('Petite cascade entre des rochers moussus', 'Small waterfall between mossy rocks', 'Pequeña cascada entre rocas con musgo'),
    'bonsai-en-pot': ('Bonsaï dans un pot de céramique', 'Bonsai tree in a ceramic pot', 'Bonsái en una maceta de cerámica'),
    'porte-ouverte': ('Porte rouge ouverte sur un jardin', 'Red gate opening onto a garden', 'Puerta roja abierta a un jardín'),
    'sandales-de-bois': ('Paire de sandales de bois', 'Pair of wooden sandals', 'Par de sandalias de madera'),
    'carillon-bambou': ('Carillon à vent en bambou', 'Bamboo wind chime', 'Carillón de viento de bambú'),
    'escalier-de-pierre': ('Escalier de pierre bordé de lanternes', 'Stone stairway lined with lanterns', 'Escalera de piedra con faroles'),
    'ruisseau-fougeres': ('Ruisseau qui coule entre les fougères', 'Stream flowing between ferns', 'Arroyo que corre entre helechos'),
    'lanterne-de-pierre': ('Lanterne de pierre allumée dans la mousse', 'Lit stone lantern in the moss', 'Farol de piedra encendido entre el musgo'),
    'grues-en-coeur': ('Deux grues blanches qui forment un cœur', 'Two white cranes forming a heart', 'Dos grullas blancas que forman un corazón'),
    'marcheur-pieds-nus': ('Homme qui marche pieds nus sur un chemin', 'Man walking barefoot along a path', 'Hombre que camina descalzo por un sendero'),
    'monastere-falaise': ('Monastère blanc perché sur une falaise', 'White monastery perched on a cliff', 'Monasterio blanco en lo alto de un acantilado'),
    'medaille-montagne': ('Médaille d’argent gravée d’une montagne', 'Silver medal engraved with a mountain', 'Medalla de plata grabada con una montaña'),
    'drapeaux-de-priere': ('Drapeaux de prière colorés sur un sentier', 'Colorful prayer flags over a path', 'Banderas de oración de colores sobre un sendero'),
    'montgolfiere-lotus': ('Montgolfière en forme de lotus', 'Lotus-shaped hot air balloon', 'Globo aerostático con forma de loto'),
}
# Articles et pages du site proposés certains jours (adresse dans chaque langue)
PAGES = {
    'gratitude': {'fr': '/fr/journal-de-gratitude.html', 'en': '/en/gratitude-journal.html', 'es': '/es/diario-de-gratitud.html'},
    'metta': {'fr': '/fr/blog/meditation-bienveillance-metta.html', 'en': '/en/blog/loving-kindness-meditation.html', 'es': '/es/blog/meditacion-metta-bondad-amorosa.html'},
    'pensees': {'fr': '/fr/blog/gerer-ses-pensees-meditation.html', 'en': '/en/blog/how-to-deal-with-thoughts-in-meditation.html', 'es': '/es/blog/gestionar-los-pensamientos-al-meditar.html'},
    'quotidien': {'fr': '/fr/blog/meditation-au-quotidien.html', 'en': '/en/blog/daily-meditation-habit.html', 'es': '/es/blog/meditacion-en-el-dia-a-dia.html'},
    'marche': {'fr': '/fr/blog/meditation-en-marchant.html', 'en': '/en/blog/walking-meditation.html', 'es': '/es/blog/meditacion-caminando.html'},
}
# Le programme : minutes, icône, outil du site (clé) ou page (PAGES), séance de l'app (id du catalogue) ; « long » (18-12) : une
# séance plus longue du même thème, les jours où la séance est courte (« Si tu as plus de temps ») ; « ouvert » (18-12) : la séance
# du même thème, ouverte à tous, que l'app montre tant que celle du jour attend des points (elle revient dès qu'elle s'ouvre).
# Les durées montent doucement ; les textes de chaque jour sont dans « outil.jours » des fichiers de langue.
PROG = {
    'defi7': [
        {'min': 3, 'ico': 'meditante-coussin', 'outil': 'sphere', 'seance': 'appren08', 'long': 'appren02'},
        {'min': 4, 'ico': 'main-sur-la-terre', 'outil': 'bodyscan', 'seance': '4minut05', 'long': 'appren01'},
        {'min': 5, 'ico': 'cymbales-tingsha', 'outil': 'sons', 'seance': 'appren07', 'ouvert': 'visual04'},
        {'min': 5, 'ico': 'coupe-de-fruits', 'page': 'gratitude', 'seance': '4minut03', 'long': 'croiss03'},
        {'min': 6, 'ico': 'colombe-en-vol', 'outil': 'minuteur', 'seance': 'appren05', 'ouvert': 'tradi02'},
        {'min': 6, 'ico': 'cascade-moussue', 'outil': 'respiration', 'seance': '4minut01', 'long': 'corps05'},
        {'min': 7, 'ico': 'bonsai-en-pot', 'outil': 'minuteur', 'seance': 'learnFirstSilence', 'long': 'appren04'},
    ],
    'defi14': [
        {'min': 5, 'ico': 'sandales-de-bois', 'outil': 'minuteur', 'seance': 'appren08', 'long': 'appren03'},
        {'min': 5, 'ico': 'meditante-coussin', 'outil': 'sphere', 'seance': 'tradi02', 'long': 'corps04'},
        {'min': 6, 'ico': 'main-sur-la-terre', 'outil': 'bodyscan', 'seance': 'corps01'},
        {'min': 6, 'ico': 'carillon-bambou', 'outil': 'sons', 'seance': 'tradi01', 'long': 'visual04', 'ouvert': 'visual04'},
        {'min': 7, 'ico': 'escalier-de-pierre', 'outil': 'minuteur', 'seance': 'appren02'},
        {'min': 7, 'ico': 'ruisseau-fougeres', 'outil': 'respiration', 'seance': '4minut01', 'long': 'corps05'},
        {'min': 8, 'ico': 'lanterne-de-pierre', 'outil': 'test', 'seance': 'learnFirstSilence', 'long': 'lieux02'},
        {'min': 8, 'ico': 'cascade-moussue', 'outil': 'humeur', 'seance': 'croiss01', 'ouvert': 'tradi03'},
        {'min': 9, 'ico': 'grues-en-coeur', 'page': 'metta', 'seance': 'cons06', 'long': 'croiss04'},
        {'min': 10, 'ico': 'marcheur-pieds-nus', 'page': 'marche', 'seance': 'tradi05', 'long': 'chi04'},
        {'min': 10, 'ico': 'colombe-en-vol', 'page': 'pensees', 'seance': 'appren05', 'ouvert': 'buddhi03'},
        {'min': 10, 'ico': 'coupe-de-fruits', 'page': 'quotidien', 'seance': 'appren06'},
        {'min': 12, 'ico': 'bonsai-en-pot', 'outil': 'minuteur', 'seance': 'appren04'},
        {'min': 12, 'ico': 'monastere-falaise', 'seance': 'lieux03', 'ouvert': 'lieux04'},
    ],
}
# Arc-en-ciel (défi 7 jours) : couleur de chaque bande (jour 1 = bande extérieure) et couleur du texte posé dessus
COULEURS = ['#de3e34', '#f28428', '#f6c434', '#60ac48', '#348ed6', '#4650b2', '#9252be']
TEXTE_SUR = ['#fff8ec', '#2a1d10', '#2a1d10', '#14240e', '#fff8ec', '#fff8ec', '#fff8ec']
ARC = {'w': 1200, 'h': 780, 'cx': 600, 'cy': 560, 'r0': 500, 'bande': 45}
# Carte de la montée (défi 14 jours) : étapes en pixels de l'image 1000 × 1250 (travail/defis-7-14/images/carte-geo.json)
CARTE = {'w': 1000, 'h': 1250, 'arrets': [[356, 1080], [420, 1062], [520, 1030], [446, 984], [372, 940], [470, 902], [586, 868],
                                           [500, 800], [408, 742], [500, 684], [420, 622], [505, 556], [446, 488], [518, 414]],
         'sommet': [536, 300], 'arrivee': [552, 364], 'camp': [668, 846], 'drapeaux': [612, 262]}


def _i(lang):
    return LANGS.index(lang) if lang in LANGS else 1


def icone(c, nom, taille, cls='', titre=None, deco=True):
    """Icône d'Edouard (80 px en 1x, 160 px en 2x), texte alternatif dans la langue de la page."""
    alt = ICONES[nom][_i(c.lang)]
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{ICO}{nom}-80.webp" srcset="{ICO}{nom}-80.webp 1x, {ICO}{nom}-160.webp 2x" '
            f'width="{taille}" height="{taille}" alt="{c.E(alt)}" title="{c.E(titre or alt)}" loading="lazy" decoding="async" data-nosm'
            + (' aria-hidden="true"' if deco else '') + '>')


def nom_outil(c, k):
    """Nom court d'un outil du site (menu), sinon None."""
    try:
        import outils
        return outils.nom(k, c.lang)[0]
    except Exception:
        return None


# 12-12 : adresses qui règlent l'outil du jour (le temps du jour pour le minuteur ; 5-5 comme le disent les jours du souffle ;
# la pluie, un son CC0, pour « Pluie, forêt ou bruit blanc en fond »)
REGLAGE = {'minuteur': lambda p: f"#{p['min']}", 'sphere': lambda p: '#55', 'respiration': lambda p: '#coherence',
           'sons': lambda p: '#pluie=60'}


def jours(c, cle):
    """Programme complet : structure (PROG) + textes de la langue ; liens vérifiés (outil publié, séance du catalogue)."""
    o = c.o; T = o.get('jours') or []
    out = []
    for i, p in enumerate(PROG[cle]):
        t = T[i] if i < len(T) else {}
        x = dict(p, j=i + 1, t=t.get('t', ''), c=t.get('c', ''), f=t.get('f', []), pq=t.get('pq', ''), lien_t=t.get('lien_t', ''), court=t.get('court', ''))
        x['h'] = c.chemin(p['outil']) if p.get('outil') else PAGES.get(p.get('page'), {}).get(c.lang)
        if x['h'] and p.get('outil') in REGLAGE: x['h'] += REGLAGE[p['outil']](p)   # 12-12 : l'outil déjà réglé pour ce jour
        x['s'] = c.seance(p['seance']) if p.get('seance') else None
        out.append(x)
    return out


def lien_html(c, x):
    """Lien « pour t'aider » d'un jour : outil du site (icône de l'outil) ou article / page (livre au trait)."""
    o = c.o; E = c.E
    if not x['h']: return ''
    if x.get('outil'):
        ico = c.icone(x['outil'], 'dj-lic', 46, c.lang)
        k = o['aide_outil']; nm = nom_outil(c, x['outil']) or x['lien_t']
    else:
        ico = ('<svg class="dj-lic dj-livre" viewBox="0 0 32 32" width="46" height="46" fill="none" stroke="currentColor" stroke-width="1.5" '
               'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M16 9.5c-2.6-2-6.3-2.6-10.5-2.1v15.8c4.2-.5 7.9.1 10.5 2.1 2.6-2 6.3-2.6 10.5-2.1V7.4c-4.2-.5-7.9.1-10.5 2.1z"/>'
               '<path d="M16 9.5v15.8M9 12.2c1.6-.1 3.1.2 4.4.8M9 15.8c1.6-.1 3.1.2 4.4.8M18.6 13c1.3-.6 2.8-.9 4.4-.8M18.6 16.6c1.3-.6 2.8-.9 4.4-.8"/></svg>')
        k = o['aide_page']; nm = x['lien_t']
    sous = x['lien_t'] if x.get('outil') and x['lien_t'] and x['lien_t'] != nm else ''
    return (f'<a class="dj-lien" href="{E(x["h"])}" data-dj-lien="{"outil" if x.get("outil") else "page"}">{ico}<span><em>{E(k)}</em><b>{E(nm)}</b>'
            + (f'<small>{E(sous)}</small>' if sous else '') + '</span></a>')


def rendu(c, cfg):
    """L'outil complet. cfg = {cle, mode ('arc' ou 'carte'), suite: [clés], mi: jour du bilan de mi-parcours ou 0}."""
    E = c.E; o = c.o; cle = cfg['cle']; mode = cfg['mode']
    J = jours(c, cle); n = len(J)
    sem = o.get('semaines') or []
    # 1. l'illustration (image fixe + calques que le script anime)
    if mode == 'arc':
        fig = (f'<img class="dj-img" src="{IMG}arc-papier-640.webp" srcset="{IMG}arc-papier-640.webp 640w, {IMG}arc-papier-1200.webp 1200w" '
               f'sizes="(max-width: 560px) 100vw, 860px" width="1200" height="780" alt="{E(o["img_alt"])}" title="{E(o["img_titre"])}" decoding="async">'
               '<canvas class="dj-cv" aria-hidden="true"></canvas>'
               f'<svg class="dj-sv" viewBox="0 0 {ARC["w"]} {ARC["h"]}" aria-hidden="true" focusable="false"></svg>')
    else:
        fig = (f'<img class="dj-img" src="/assets/outils/defi14/carte-chemin-monastere-600.webp" srcset="/assets/outils/defi14/carte-chemin-monastere-600.webp 600w, /assets/outils/defi14/carte-chemin-monastere-900.webp 900w" '
               f'sizes="(max-width: 560px) 100vw, 460px" width="900" height="1125" alt="{E(o["img_alt"])}" title="{E(o["img_titre"])}" decoding="async">'
               f'<svg class="dj-sv" viewBox="0 0 {CARTE["w"]} {CARTE["h"]}" aria-hidden="true" focusable="false"></svg>')
    fig = f'<figure class="dj-fig"><div class="dj-feuille">{fig}</div><figcaption class="dj-leg">{E(o["img_leg"])}</figcaption></figure>'
    # 2. le programme (accueil) : un jour par ligne, regroupés par semaine pour 14 jours
    def ligne(x):
        st = f' style="--c:{COULEURS[x["j"] - 1]}"' if mode == 'arc' else ''
        return (f'<li{st}><span class="dj-pi">{icone(c, x["ico"], 40)}</span><span><small>{E(o["jour_n"].replace("{j}", str(x["j"])))}</small>'
                f'<b>{E(x["t"])}</b></span><em>{x["min"]} {E(c.cm["min"])}</em></li>')
    if sem and n == 14:
        plan = ''.join(f'<div class="dj-psem"><p class="ot-k">{E(sem[k]["t"])}</p><p class="dj-psd">{E(sem[k]["d"])}</p><ol class="dj-plan">'
                       + ''.join(ligne(x) for x in J[k * 7:(k + 1) * 7]) + '</ol></div>' for k in range(2))
    else:
        plan = f'<ol class="dj-plan">{"".join(ligne(x) for x in J)}</ol>'
    depart = (f'<div class="dj-depart"><p class="ot-k dj-pt">{E(o["prog_t"])}</p>{plan}{scenes.annonce(c, [n], n)}'
              f'<form class="dj-go" novalidate><label class="dj-date"><span>{E(o["debut_l"])}</span><input type="date" class="dj-debut" required></label>'
              f'<button type="submit" class="ot-btn dj-creer"{scenes.decrit(n)}>{E(o["creer"])}</button></form></div>')
    # 3. le défi en cours : bandeau des jours (boutons), cartes des jours, actions communes
    def bouton(x):
        st = f' style="--c:{COULEURS[x["j"] - 1]};--t:{TEXTE_SUR[x["j"] - 1]}"' if mode == 'arc' else ''
        return f'<li><button type="button" data-j="{x["j"]}"{st}><span class="dj-bn">{x["j"]}</span><small>{x["min"]} {E(c.cm["min"])}</small></button></li>'
    if sem and n == 14:
        bande = ''.join(f'<div class="dj-sem"><p><b>{E(sem[k]["t"])}</b><span class="dj-semn" data-s="{k}"></span></p><ol class="dj-ol">'
                        + ''.join(bouton(x) for x in J[k * 7:(k + 1) * 7]) + '</ol></div>' for k in range(2))
    else:
        bande = f'<ol class="dj-ol">{"".join(bouton(x) for x in J)}</ol>'
    bande = f'<nav class="dj-jours" aria-label="{E(o["bande_t"])}"><p class="ot-k">{E(o["bande_t"])}</p>{bande}</nav>'
    cartes = ''
    for x in J:
        st = f' style="--c:{COULEURS[x["j"] - 1]}"' if mode == 'arc' else ''
        s = c.seances([x['s']['id']]) if x['s'] else ''
        lien = lien_html(c, x)   # « Pour t'aider » seulement quand le jour a un outil ou une page
        ouv = c.seances([x['ouvert']]) if s and x.get('ouvert') else ''   # modèle posé par defi7.js, dans l'app seulement
        if ouv: s += f'<template class="dj-ouv" data-s="{x["seance"]}" data-p="{x["ouvert"]}">{ouv}</template>'
        aide = (f'<p class="ot-k">{E(o["aide_t"])}</p>{lien}' if lien else '') + (f'<p class="dj-appk">{E(o["aide_app"])}</p>{s}' if s else '')
        lg = c.seances([x['long']]) if x.get('long') else ''
        if lg: aide += f'<div class="dj-long" data-s="{x["long"]}"><p class="dj-appk">{E(suivi.texte(c, "long"))}</p>{lg}</div>'
        semk = (f'<p class="dj-jsem">{E(sem[(x["j"] - 1) // 7]["t"])}</p>' if sem and n == 14 else '')
        cartes += (f'<article class="dj-jour" data-j="{x["j"]}" aria-labelledby="{cle}-t{x["j"]}"{st} hidden><div class="dj-fe">{semk}'
                   f'<div class="dj-jh"><span class="dj-ji">{icone(c, x["ico"], 58)}</span><div><p class="dj-jk">'
                   f'{E(o["jour_k"].replace("{j}", str(x["j"])).replace("{n}", str(n)).replace("{m}", str(x["min"])))}<span class="dj-jd"></span></p>'
                   f'<h3 class="dj-jt" id="{cle}-t{x["j"]}">{E(x["t"])}</h3></div></div>'
                   f'<p class="dj-jc">{E(x["c"])}</p><p class="dj-ett">{E(o["etapes_t"])}</p><ol class="dj-et">{"".join(f"<li>{E(f)}</li>" for f in x["f"])}</ol>'
                   f'<div class="dj-pq"><b>{E(o["pq_t"])}</b><p>{E(x["pq"])}</p></div></div>'
                   + (f'<div class="dj-aide">{aide}</div>' if aide else '') + '</article>')
    agir = (f'<div class="dj-agir"><div class="dj-min"><button type="button" class="dj-btn dj-lance"></button>'
            f'<div class="dj-chrono" hidden><svg class="dj-anneau" viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52"/><circle class="dj-av" cx="60" cy="60" r="52"/></svg>'
            f'<span class="dj-temps" aria-hidden="true">0:00</span><span class="dj-cb"><button type="button" class="dj-btn2 dj-pause">{E(o["pause"])}</button>'
            f'<button type="button" class="dj-btn2 dj-stop">{E(o["arreter"])}</button></span></div>'
            f'<label class="dj-son"><input type="checkbox" class="dj-sonc" checked> <span>{E(o["son_l"])}</span></label>'
            + (f'<label class="dj-son dj-noir"><input type="checkbox" class="dj-noirc"> <span>{E(o["sombre"])}</span></label>' if o.get('sombre') else '')
            + '</div>'
            f'<div class="dj-fin"><button type="button" class="dj-fait" aria-pressed="false">{E(o["c_fait"])}</button>{suivi.auto(c)}<small class="dj-fs"></small></div></div>')
    note = (f'<div class="dj-note"><label class="dj-nl" for="{cle}-nt">{E(o["note_l"])} <span>({E(o["note_f"])})</span></label>'
            f'<textarea id="{cle}-nt" class="dj-nt" rows="2" maxlength="{suivi.NOTE}" placeholder="{E(o["note_ph"])}" aria-describedby="{cle}-na"></textarea>'
            f'<p class="dj-nm"><span class="dj-ns" role="status"></span><span class="dj-nn" aria-hidden="true"></span></p>'
            f'<p class="dj-na" id="{cle}-na">{E(o["note_aide"])}</p></div>')
    # suite (bilan final) : les autres défis (ordre des jours), le programme, l'app
    suite = ''
    for k in cfg.get('suite', []):
        if k == 'app':
            suite += (f'<li><a href="/app/" data-ot-app="{E(cle)}-final"><img class="dj-sic" src="/assets/brand/icone-app-meditadream.png" width="40" height="40" '
                      f'alt="MeditaDream" title="MeditaDream" loading="lazy" decoding="async" data-nosm><span><b>{E(o["suite_app_t"])}</b><small>{E(o["suite_app_d"])}</small></span></a></li>')
            continue
        h = c.chemin(k)
        if h and o.get(f'suite_{k}_t'):
            suite += (f'<li><a href="{E(h)}">{c.icone(k, "dj-sic", 40, c.lang)}<span><b>{E(o[f"suite_{k}_t"])}</b>'
                      f'<small>{E(o[f"suite_{k}_d"])}</small></span></a></li>')
    modeles = (f'<template class="dj-suite-tpl"><ul class="dj-suite">{suite}</ul></template>'
               + ''.join(f'<template data-i="{k}">{icone(c, k, 96)}</template>' for k in cfg.get('images', [])))
    defi = (f'<div class="dj-encours" hidden>{bande}<div class="dj-cartes">{cartes}</div>{agir}{suivi.jour(c)}{note}'
            f'<section class="dj-bilan" hidden tabindex="-1"></section>{suivi.histoire(c)}</div>')
    tete = (f'<div class="dj-tete"><div class="dj-tt"><p class="ot-k dj-k">{E(o["intro_k"])}</p><h2 class="dj-titre">{E(o["intro_h"])}</h2>'
            f'<p class="dj-sous">{E(o["intro_p"])}</p></div><p class="dj-serie" hidden><b class="dj-sn">0</b><span class="dj-sl"></span></p></div>'
            f'<div class="dj-prog" hidden><div class="ot-barre" aria-hidden="true"><i></i></div><span class="dj-pc"></span></div>'
            '<p class="dj-grace" hidden></p>')
    act = (f'<div class="dj-fin2" hidden><div class="dj-act"><button type="button" class="ot-btn2 dj-partage">{E(o["partager"])}</button>'
           f'<button type="button" class="ot-btn2 dj-carteb">{E(o["carte_b"])}</button>'
           f'<button type="button" class="ot-btn2 dj-changer">{E(o["changer"])}</button></div>'
           f'<div class="dj-bloc"><p class="ot-k">{E(o["rappel_t"])}</p><p>{E(o["rappel_aide"])}</p>'
           f'<div class="dj-rl"><label>{E(o["heure_l"])} <input type="time" class="dj-heure" value="08:00"></label>'
           f'<button type="button" class="ot-btn dj-ics">{E(o["ics_b"])}</button></div></div>'
           + f'<div class="dj-bloc dj-appb">{c.bloc_app(o["app_fin"], "resultat")}</div></div>')
    # .df-haut : la scène et le jour côte à côte sur ordinateur (defis_scenes.CSS)
    return (f'<div class="dj dj-{mode}" id="{E(cle)}-outil" data-dj="{E(cle)}" data-v="intro"><div class="df-haut">{scenes.bloc(c)}{tete}'
            f'<div class="dj-cols">{fig}<div class="dj-main">{depart}{defi}</div></div></div>{act}{suivi.passes(c)}'
            f'<span class="ot-sr dj-dire" role="status" aria-live="polite"></span><div hidden>{modeles}</div></div>')


def config(c, cfg):
    """Réglages envoyés au script (MDO.D.dj) et libellés (MDO.t)."""
    o = c.o; J = jours(c, cfg['cle'])
    D = {'cle': cfg['cle'], 'mode': cfg['mode'], 'n': len(J), 'mi': cfg.get('mi') or 0,
         'jours': [{'j': x['j'], 'min': x['min'], 't': x['t'], 'c': x['c'], 'f': x['f'], 'court': x.get('court') or x['t'],
                    'h': x['h'] or '', 'ico': x['ico']} for x in J],
         'img': {'ico': ICO, 'papier': IMG + 'papier-carte.webp'}}
    if cfg['mode'] == 'arc':
        D['arc'] = dict(ARC, couleurs=COULEURS, texte=TEXTE_SUR,
                        img=[IMG + 'arc-couleurs-640.webp', IMG + 'arc-couleurs-1200.webp'], papier=[IMG + 'arc-papier-640.webp', IMG + 'arc-papier-1200.webp'])
    else:
        D['carte'] = dict(CARTE, img=['/assets/outils/defi14/carte-chemin-monastere-600.webp', '/assets/outils/defi14/carte-chemin-monastere-900.webp'])
    # libellés pour le script (MDO.t) : tous les textes courts de l'outil, sauf le programme (déjà dans « jours »)
    t = {k: v for k, v in o.items() if k not in ('jours', 'semaines', 't') and isinstance(v, (str, list))}
    passes, sv = suivi.config(c)
    return {'dj': D, 'defisPasses': passes, 'defisScenes': scenes.config(c, [len(J)]), 't': dict(t, **sv)}


CFG = {'cle': 'defi7', 'mode': 'arc', 'suite': ['defi14', 'defi21', 'app'], 'mi': 0, 'images': ['porte-ouverte']}

CSS = """
.ot-card.ot-defi7,.ot-card.ot-defi14{--dj-encre:#2e2318;--dj-encre2:#6b5340;--dj-rouge:#a3301c}
.dj{position:relative;max-width:980px;margin:0 auto}
.dj [hidden]{display:none!important}
.dj-v{animation:dj-entre .45s ease both}
@keyframes dj-entre{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
/* en-tête */
.dj-tete{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:12px 20px}
.dj-tt{flex:1 1 300px;min-width:0}
.dj-k{margin:0 0 6px}
.dj-titre{margin:0;font:600 clamp(27px,3.3vw,36px)/1.1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.dj-sous{margin:8px 0 0;max-width:60ch;font-size:15.5px;line-height:1.55;color:var(--muted)}
.dj[data-v=intro] .dj-tete{justify-content:center;text-align:center}
.dj[data-v=intro] .dj-sous{margin-left:auto;margin-right:auto}
.dj-serie{display:flex;align-items:center;gap:10px;margin:0;padding:8px 16px 8px 10px;border-radius:99px;border:1px solid rgba(243,217,164,.38);
 background:radial-gradient(90% 120% at 20% 50%,rgba(255,206,130,.16),rgba(255,255,255,.02) 70%);color:var(--muted);font-size:13.5px;line-height:1.25}
.dj-serie b{display:flex;align-items:center;justify-content:center;width:38px;height:38px;border-radius:50%;font:600 23px/1 'Cormorant Garamond',Georgia,serif;color:#2a1d10;
 background:radial-gradient(circle at 38% 34%,#fff3d0,#f1c979 58%,#c48d3a);box-shadow:0 0 18px -2px rgba(255,196,110,.65)}
.dj-serie.zero b{color:var(--muted);background:rgba(255,255,255,.06);box-shadow:none}
.dj-prog{display:flex;align-items:center;gap:14px;margin:16px 0 0}
.dj-grace{margin:8px 0 0;white-space:pre-line;font-size:13.5px;line-height:1.45;color:rgba(243,217,164,.82)}
.dj-noir{margin-top:-6px}
.dj-prog .ot-barre{flex:1;height:6px}
.dj-prog span{flex:none;font-size:13.5px;color:var(--muted);font-variant-numeric:tabular-nums}
/* illustration */
.dj-cols{margin:18px 0 0}
.dj-fig{margin:0}
.dj-feuille{position:relative;isolation:isolate;margin:0 auto}
.dj-feuille::before{content:"";position:absolute;left:3%;right:3%;top:6%;bottom:1%;z-index:-1;border-radius:10px;box-shadow:0 26px 46px -14px rgba(0,0,0,.9)}
.dj-arc .dj-feuille{max-width:860px}
.dj-carte .dj-feuille{max-width:480px}
.dj-img{display:block;width:100%;height:auto;margin:0!important;border:0!important;border-radius:0!important}
.dj-cv,.dj-sv{position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none}
.dj-cv{mix-blend-mode:multiply}
.dj-sv{overflow:visible}
.dj-leg{margin:10px auto 0;max-width:56ch;text-align:center;font-size:13.5px;line-height:1.45;color:var(--dim)}
.dj-complet .dj-feuille{animation:dj-respire 6s ease-in-out infinite}
@keyframes dj-respire{0%,100%{transform:scale(1)}50%{transform:scale(1.012)}}
/* calques de l'illustration (SVG) */
.dj-sv .auj-b{fill:none;stroke-linecap:round;stroke-dasharray:2 16;animation:dj-guette 2.6s ease-in-out infinite}
@keyframes dj-guette{0%,100%{opacity:.35}50%{opacity:1}}
.dj-sv .chemin{fill:none;stroke:#7a5a3a;stroke-width:5;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:2 13;opacity:.75}
.dj-sv .marche{fill:none;stroke:var(--dj-rouge);stroke-width:7;stroke-linecap:round;stroke-linejoin:round}
.dj-sv .arret{fill:#f5ead2;stroke:#3d2c1d;stroke-width:4}
.dj-sv .arret.ok{fill:var(--dj-rouge);stroke:#4a1a0e}
.dj-sv .arret.auj{fill:#fff4d8;stroke:var(--dj-rouge);stroke-width:5}
.dj-sv .halo{fill:none;stroke:var(--dj-rouge);stroke-width:4;opacity:0;transform-box:fill-box;transform-origin:center;animation:dj-halo 2.4s ease-out infinite}
@keyframes dj-halo{0%{opacity:.8;transform:scale(.7)}100%{opacity:0;transform:scale(1.9)}}
.dj-sv .coche{fill:none;stroke:#fff6e6;stroke-width:4.5;stroke-linecap:round;stroke-linejoin:round}
.dj-sv .num{font:700 22px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;fill:#3d2c1d;text-anchor:middle;dominant-baseline:central}
.dj-sv .lueur{fill:url(#dj-lueur);opacity:0;transition:opacity 1.4s}
.dj-sv .lueur.on{opacity:1}
.dj-sv .drap{opacity:0;transition:opacity 1.6s}
.dj-sv .drap.on{opacity:1}
.dj-sv .pas{transition:transform .9s cubic-bezier(.4,.1,.3,1)}
/* programme (accueil) */
.dj-depart{margin:22px 0 0}
.dj-pt{margin:0 0 10px;text-align:center}
.dj-psem{margin:0 0 16px}
.dj-psem .ot-k{margin:0 0 2px}
.dj-psd{margin:0 0 10px;font-size:14px;line-height:1.45;color:var(--muted)}
.dj-plan{display:grid;gap:8px;list-style:none;margin:0;padding:0}
.dj-plan li{position:relative;display:grid;grid-template-columns:44px minmax(0,1fr) auto;gap:12px;align-items:center;min-height:56px;padding:7px 14px 7px 8px;box-sizing:border-box;
 border-radius:16px;border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.03)}
.dj-arc .dj-plan li{border-left:4px solid var(--c);padding-left:6px}
.dj-pi{display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;background:radial-gradient(circle,rgba(255,236,200,.22),rgba(255,236,200,0) 70%)}
.dj-pi img{width:40px;height:40px;object-fit:contain;filter:drop-shadow(0 3px 5px rgba(0,0,0,.5))}
.dj-plan small{display:block;font:600 10.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--gold)}
.dj-plan b{display:block;margin-top:2px;font:600 18.5px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.dj-plan em{font-style:normal;font-size:13.5px;color:var(--muted);white-space:nowrap;font-variant-numeric:tabular-nums}
.dj-go{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px 18px;margin:20px 0 0}
.dj-date{display:inline-flex;align-items:center;gap:10px;font-size:14.5px;color:var(--muted)}
.dj-date input,.dj-heure{min-height:46px;padding:0 12px;border-radius:12px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.05);color:var(--ink);
 font:500 15px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color-scheme:dark}
.dj-date input:focus-visible,.dj-heure:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.dj-creer{min-width:240px}
/* bandeau des jours */
.dj-jours{margin:0}
.dj-jours>.ot-k{margin:0 0 10px}
.dj-sem{margin:0 0 12px}
.dj-sem p{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin:0 0 7px}
.dj-sem p b{font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.dj-semn{font-size:12.5px;color:var(--dim);font-variant-numeric:tabular-nums}
.dj-ol{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;list-style:none;margin:0;padding:0}
.dj-ol button{--c:#d9b46a;--t:#2a1d10;position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;width:100%;min-height:56px;padding:4px 0;box-sizing:border-box;
 border-radius:14px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.035);color:#efe3cb;cursor:pointer;
 transition:transform .2s,border-color .25s,background-color .35s,box-shadow .3s,color .3s}
.dj-ol button::before{content:"";position:absolute;left:50%;top:7px;width:16px;height:3px;margin-left:-8px;border-radius:2px;background:var(--c);opacity:.9}
.dj-carte .dj-ol button::before{display:none}
.dj-bn{font:600 22px/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums}
.dj-ol small{font:500 10.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim);white-space:nowrap}
.dj-ol button:hover{border-color:rgba(243,217,164,.55)}
.dj-ol .futur{opacity:.5}
.dj-ol .ok{border-color:transparent;color:var(--t);background:var(--c) url(/assets/outils/defi7/papier-carte.webp) center/cover;background-blend-mode:multiply;box-shadow:0 6px 16px -8px rgba(0,0,0,.8)}
.dj-ol .ok::before{background:currentColor;opacity:.55}
.dj-ol .ok small{color:inherit;opacity:.8}
.dj-carte .dj-ol .ok{--t:#fff6e6;background-color:var(--dj-rouge)}
.dj-ol .ok::after{content:"";position:absolute;right:6px;bottom:7px;width:8px;height:4px;border:solid currentColor;border-width:0 0 2px 2px;transform:rotate(-45deg);opacity:.85}
.dj-ol .auj{border-color:rgba(243,217,164,.75)}
.dj-ol .auj:not(.ok){box-shadow:0 0 0 1px rgba(243,217,164,.5),0 0 18px -4px rgba(243,217,164,.7);animation:dj-veille 2.8s ease-in-out infinite}
@keyframes dj-veille{0%,100%{box-shadow:0 0 0 1px rgba(243,217,164,.35),0 0 10px -4px rgba(243,217,164,.5)}50%{box-shadow:0 0 0 1px rgba(243,217,164,.85),0 0 22px -4px rgba(243,217,164,.9)}}
.dj-ol .sel{transform:translateY(-3px);outline:2px solid #F3D9A4;outline-offset:2px}
.dj-ol button:focus-visible{outline:2px solid #fff3d6;outline-offset:3px}
.dj-pop{animation:dj-pop .6s ease}
@keyframes dj-pop{0%{transform:scale(1)}40%{transform:scale(1.14)}100%{transform:scale(1)}}
/* carte du jour : une feuille de papier */
.dj-cartes{margin:16px 0 0}
.dj-fe{position:relative;padding:26px 22px 22px;border-radius:6px;color:var(--dj-encre);
 background:#f2e5c9 url(/assets/outils/defi7/papier-carte.webp) center/cover;box-shadow:inset 0 0 0 1px rgba(120,86,48,.25),0 24px 46px -26px rgba(0,0,0,.95)}
.dj-fe::before{content:"";position:absolute;left:18px;right:18px;top:11px;height:7px;border-radius:4px;opacity:.9;
 background:repeating-linear-gradient(103deg,var(--c,#a3301c) 0 3px,transparent 3px 5px)}
.dj-carte .dj-fe::before{--c:var(--dj-rouge);opacity:.55}
.dj-jsem{margin:0 0 8px;font:600 11px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#8a6a46}
.dj-jh{display:grid;grid-template-columns:66px minmax(0,1fr);gap:14px;align-items:center}
.dj-ji{display:flex;align-items:center;justify-content:center;width:66px;height:66px;border-radius:50%;box-sizing:border-box;border:1.5px solid rgba(46,35,24,.6);
 background:radial-gradient(circle at 50% 45%,rgba(255,255,255,.7),rgba(255,255,255,.1) 72%)}
.dj-ji img{width:58px;height:58px;object-fit:contain;filter:drop-shadow(0 3px 4px rgba(60,40,20,.35))}
.dj-jk{margin:0;font:600 11.5px/1.35 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:#7d5c38}
.dj-jd{display:block;margin-top:2px;letter-spacing:.02em;text-transform:none;font-weight:500;font-size:13px;color:#7a6550}
.dj-jt{margin:4px 0 0;font:600 clamp(26px,3vw,31px)/1.1 'Cormorant Garamond',Georgia,serif;color:#24190f;text-wrap:balance}
.dj-jc{margin:16px 0 0;font-size:17px;line-height:1.6;color:#33261a}
.dj-ett{margin:16px 0 8px;font:600 11px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.15em;text-transform:uppercase;color:#7d5c38}
.dj-et{display:grid;gap:10px;margin:0;padding:0;list-style:none;counter-reset:dj}
.dj-et li{position:relative;min-height:30px;padding:3px 0 0 42px;font-size:16.5px;line-height:1.5;color:#2c2015}
.dj-et li::before{counter-increment:dj;content:counter(dj);position:absolute;left:0;top:0;display:flex;align-items:center;justify-content:center;width:30px;height:30px;box-sizing:border-box;
 border-radius:50%;border:1.5px solid rgba(46,35,24,.7);font:600 17px/1 'Cormorant Garamond',Georgia,serif;color:#24190f;background:rgba(255,255,255,.5)}
.dj-pq{margin:18px 0 0;padding:12px 14px 13px;border-radius:0 12px 12px 0;border-left:3px solid var(--c,#a3301c);background:rgba(255,252,244,.55)}
.dj-carte .dj-pq{border-left-color:var(--dj-rouge)}
.dj-pq b{display:block;margin:0 0 4px;font:600 11px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#7d5c38}
.dj-pq p{margin:0;font-size:15.5px;line-height:1.55;color:#33261a}
/* minuteur et « c'est fait » (posés dans la feuille du jour choisi) */
.dj-agir{display:grid;justify-items:center;gap:14px;margin:18px 0 0;padding:16px 0 2px;border-top:1px dashed rgba(46,35,24,.35);text-align:center}
.dj-min{display:grid;justify-items:center;gap:8px;width:100%}
.dj-btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:52px;padding:0 26px;border:0;border-radius:99px;cursor:pointer;
 background:#2e2318;color:#fbf2df;font:600 16px/1.1 'Avenir Next','Segoe UI',system-ui,sans-serif;box-shadow:0 10px 22px -12px rgba(46,35,24,.9);transition:transform .15s,background .2s}
.dj-btn:hover{background:#45341f}.dj-btn:active{transform:translateY(1px)}
.dj-btn[disabled]{opacity:.4;cursor:default;box-shadow:none}
.dj-btn svg{width:18px;height:18px;flex:none}
@media(max-width:400px){.dj-btn{padding:0 18px;gap:8px;font-size:15.5px}}
.dj-btn2{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:96px;padding:0 16px;border-radius:99px;border:1.5px solid rgba(46,35,24,.65);
 background:rgba(255,255,255,.35);color:#24190f;font:600 14.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer}
.dj-btn2:hover{background:rgba(255,255,255,.6)}
.dj-agir button:focus-visible{outline:2px solid #2e2318;outline-offset:3px}
.dj-chrono{display:grid;grid-template-columns:auto;justify-items:center;gap:10px}
.dj-anneau{grid-area:1/1;width:150px;height:150px;transform:rotate(-90deg)}
.dj-anneau circle{fill:none;stroke:rgba(46,35,24,.16);stroke-width:5}
.dj-anneau .dj-av{stroke:var(--c,#a3301c);stroke-width:6;stroke-linecap:round;stroke-dasharray:326.7;stroke-dashoffset:326.7;transition:stroke-dashoffset .5s linear}
.dj-carte .dj-anneau .dj-av{stroke:var(--dj-rouge)}
.dj-temps{grid-area:1/1;align-self:center;font:600 46px/1 'Cormorant Garamond',Georgia,serif;color:#24190f;font-variant-numeric:tabular-nums lining-nums}
.dj-cb{display:flex;gap:10px}
.dj-son{display:inline-flex;align-items:center;gap:10px;min-height:44px;font-size:14px;color:#5e4936;cursor:pointer}
.dj-son input{flex:none;width:20px;height:20px;margin:0;accent-color:#2e2318}
.dj-son span{text-align:left}   /* sur deux lignes, le texte reste à côté de sa case */
.dj-fin{display:grid;justify-items:center;gap:6px}
.dj-fait{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:52px;min-width:230px;padding:0 24px;border-radius:99px;border:2px solid #2e2318;
 background:rgba(255,255,255,.3);color:#24190f;font:600 16px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer;transition:background .25s,color .25s}
.dj-fait::before{content:"";width:16px;height:16px;border-radius:50%;border:2px solid currentColor;box-sizing:border-box}
.dj-fait[aria-pressed=true]{background:#2e2318;color:#fbf2df}
.dj-fait[aria-pressed=true]::before{width:13px;height:7px;border-radius:0;border-width:0 0 2.5px 2.5px;transform:translateY(-2px) rotate(-45deg)}
.dj-fait[disabled]{opacity:.45;cursor:default}
.dj-fs{font-size:13.5px;line-height:1.4;color:#6d5842}
/* liens du jour (sur la nuit) */
.dj-aide{display:grid;gap:10px;margin:16px 0 0}
.dj-aide>.ot-k{margin:0}
.dj-lien{display:grid;grid-template-columns:50px minmax(0,1fr);gap:12px;align-items:center;min-height:44px;padding:10px 14px 10px 10px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(255,255,255,.13);background:rgba(255,255,255,.03);transition:border-color .2s,background .2s}
.dj-lien:hover{border-color:rgba(var(--acc-rgb),.65);background:rgba(var(--acc-rgb),.07)}
.dj-lien .dj-lic{justify-self:center;width:46px;height:46px}
.dj-livre{color:var(--gold)}
.dj-lien em{display:block;font:600 10.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;font-style:normal;letter-spacing:.13em;text-transform:uppercase;color:var(--accc)}
.dj-lien b{display:block;margin-top:2px;font:600 18.5px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.dj-lien small{display:block;margin-top:2px;font-size:13.5px;line-height:1.4;color:var(--muted)}
.dj-appk{margin:4px 0 0;font:600 11.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.dj-aide .ot-med{grid-template-columns:1fr}
.dj-long{display:grid;gap:10px}
/* note du jour */
.dj-note{margin:18px 0 0}
.dj-nl{display:block;margin:0 0 6px;font-size:14.5px;font-weight:600;color:var(--ink)}
.dj-nl span{font-weight:400;color:var(--dim)}
.dj-nt{display:block;width:100%;box-sizing:border-box;min-height:66px;margin:0;padding:11px 14px;border-radius:14px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.04);
 color:var(--ink);font:400 16px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;resize:none}
.dj-nt::placeholder{color:var(--dim);opacity:1}
.dj-nt:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.dj-nm{display:flex;justify-content:space-between;gap:10px;min-height:18px;margin:6px 2px 0;font-size:12.5px;color:var(--dim);font-variant-numeric:tabular-nums}
.dj-ns{color:var(--gold)}
.dj-na{margin:2px 2px 0;font-size:12.5px;line-height:1.45;color:var(--dim)}
/* bilans */
.dj-bilan{margin:20px 0 0;padding:20px 20px 22px;border-radius:22px;border:1px solid rgba(243,217,164,.45);
 background:radial-gradient(120% 80% at 50% 0%,rgba(243,217,164,.13),rgba(255,255,255,.02) 70%);box-shadow:0 20px 50px -30px rgba(243,217,164,.5)}
.dj-bilan:focus{outline:none}
.dj-bilan.futur{padding:14px 18px;border-style:dashed;border-color:rgba(243,217,164,.3);background:none;box-shadow:none}
.dj-blk{margin:0;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#F3D9A4}
.dj-blh{display:flex;align-items:center;gap:14px;margin:8px 0 12px;font:600 27px/1.12 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.dj-blh img{flex:none;width:64px;height:64px;object-fit:contain;filter:drop-shadow(0 4px 8px rgba(0,0,0,.6))}
.dj-blp{margin:0;font-size:15.5px;line-height:1.6;color:var(--ink)}
.dj-blf{margin:0;font-size:14.5px;line-height:1.5;color:var(--muted)}
.dj-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;list-style:none;margin:16px 0 0;padding:0;text-align:center}
.dj-stats li{padding:12px 6px;border-radius:14px;border:1px solid rgba(243,217,164,.18);background:radial-gradient(90% 70% at 50% 0%,rgba(255,214,150,.12),rgba(255,255,255,.02) 70%)}
.dj-stats b{display:block;font:600 32px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums}
.dj-stats span{display:block;margin-top:5px;font-size:12.5px;line-height:1.3;color:var(--muted)}
.dj-blm{margin:14px 0 0;text-align:center;font-size:15px;line-height:1.45;color:var(--ink)}
.dj-fin .sv-auto{color:#8a4a1c}
.dj .sv-jour{max-width:none}
.dj-blt{margin:18px 0 8px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--gold)}
.dj-bln{display:grid;gap:8px;list-style:none;margin:0;padding:0}
.dj-bln li{font-size:15px;line-height:1.5;color:var(--ink)}
.dj-bln li b{margin-right:6px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
.dj-blq{margin:16px 0 0;padding:14px 16px;border-radius:14px;background:rgba(var(--acc-rgb),.1);border-left:3px solid rgb(var(--acc-rgb))}
.dj-blq p{margin:0;font:italic 500 20px/1.35 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.dj-portes{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;margin:0;padding:0;border:0}
.dj-portes legend{padding:0;margin:0 0 8px;font-size:15px;line-height:1.5;color:var(--ink)}
.dj-portes input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.dj-portes label{display:flex;align-items:center;gap:10px;min-height:48px;padding:8px 12px;box-sizing:border-box;border-radius:14px;cursor:pointer;
 border:1px solid rgba(255,255,255,.15);background:rgba(255,255,255,.03);font-size:14.5px;line-height:1.3;color:var(--ink);transition:border-color .2s,background .2s}
.dj-portes label i{flex:none;width:14px;height:14px;border-radius:50%;background:var(--c);box-shadow:0 0 0 2px rgba(255,255,255,.12)}
.dj-portes input:checked+label{border-color:#F3D9A4;background:rgba(243,217,164,.14);color:#fff7e8}
.dj-portes input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
.dj-pok{margin:12px 0 0;font-size:15px;line-height:1.55;color:#fff7e8}
.dj-pok a{font-weight:600}
.dj-suite{display:grid;gap:8px;list-style:none;margin:0;padding:0}
.dj-suite a{display:grid;grid-template-columns:44px minmax(0,1fr);gap:12px;align-items:center;min-height:48px;padding:11px 14px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03);transition:border-color .2s,background .2s}
.dj-suite a:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.08)}
.dj-suite .dj-sic{justify-self:center;width:40px;height:40px;object-fit:contain;border-radius:10px}
.dj-suite b{display:block;font:600 19px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.dj-suite small{display:block;margin-top:2px;font-size:13.5px;line-height:1.4;color:var(--muted)}
/* actions, rappels, app */
.dj-act{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:26px 0 0}
.dj-bloc{margin:18px 0 0;padding:18px 20px;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.025)}
.dj-bloc .ot-k{margin:0 0 6px}
.dj-bloc>p{margin:0;font-size:15px;line-height:1.55;color:var(--muted)}
.dj-rl{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin:14px 0 0}
.dj-rl label{display:inline-flex;align-items:center;gap:10px;font-size:14.5px;color:var(--muted)}
.dj-appb{padding:0;border:0;background:none}
.dj-appb .ot-r-app{margin:0}
/* ordinateur : la carte de la montée à gauche, le jour à droite */
@media(min-width:880px){
 .dj-carte .dj-cols{display:grid;grid-template-columns:minmax(0,440px) minmax(0,1fr);gap:34px;align-items:start}
 .dj-carte .dj-fig{position:sticky;top:84px}
 .dj-carte[data-v=intro] .dj-depart{margin-top:0}
 .dj-arc .dj-main{max-width:760px;margin:0 auto}
}
/* téléphone : l'illustration et le bandeau des jours prennent toute la largeur de la carte */
@media(max-width:529px){
 .dj-cols,.dj-jours{margin-left:-18px;margin-right:-18px}
 .dj-jours>.ot-k,.dj-sem p{padding:0 18px}
 .dj-ol{gap:3px;padding:0 1px}
 .dj-ol button{min-height:54px;border-radius:12px}
 .dj-ol small{font-size:10px}
 .dj-main{padding:0 18px}
 .dj-encours .dj-jours{margin-left:-18px;margin-right:-18px}
 .dj-fe{padding:24px 16px 18px;margin:0 -6px}
 .dj-jh{grid-template-columns:58px minmax(0,1fr);gap:12px}
 .dj-ji{width:58px;height:58px}.dj-ji img{width:50px;height:50px}
 .dj-jc{font-size:16.5px}
 .dj-et li{font-size:16px}
 .dj-plan li{padding-right:10px}
 .dj-plan b{font-size:17.5px}
 .dj-creer{width:100%}
 .dj-stats b{font-size:28px}
 .dj-bilan{padding:16px 14px 18px}
 .dj-blh{font-size:24px}.dj-blh img{width:52px;height:52px}
 .dj-portes{grid-template-columns:repeat(2,minmax(0,1fr))}
 .dj-serie{padding:6px 12px 6px 8px}
}
/* défi en cours : la scène en haut (à gauche sur ordinateur), puis le jour ; l'arc-en-ciel ou la carte de la montée passe dessous */
[data-scene] .dj-cols{display:flex;flex-direction:column}
[data-scene] .dj-fig{order:2;margin-top:30px}
@media(min-width:861px){[data-scene] .dj-cols{margin-top:20px}[data-scene] .dj-main{width:100%}}
@media(min-width:880px){.dj-carte[data-scene] .dj-cols{display:flex;gap:0}.dj-carte[data-scene] .dj-fig{position:static}
 .dj-carte .df-an-b{flex-direction:column;gap:14px;text-align:center}}   /* à côté de la carte de la montée, la colonne est étroite : la phrase va sous les trois images */
@media(prefers-reduced-motion:reduce){.dj-v,.dj-pop,.dj-complet .dj-feuille,.dj-ol .auj:not(.ok),.dj-sv .auj-b,.dj-sv .halo{animation:none!important}}
.dj-fixe .dj-v,.dj-fixe .dj-pop,.dj-fixe.dj-complet .dj-feuille,.dj-fixe .dj-ol .auj:not(.ok),.dj-fixe .dj-sv .auj-b,.dj-fixe .dj-sv .halo{animation:none!important}
.dj-fixe .dj-sv .pas,.dj-fixe .dj-ol button{transition:none}
""" + suivi.CSS + scenes.CSS + tete.CSS


def ld_cfg(c, cfg):
    o = c.o
    J = jours(c, cfg['cle'])
    sep = '\u00a0: ' if c.lang == 'fr' else ': '
    return [{'@type': 'WebApplication', 'name': o.get('aria') or c.d.get('h1'), 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Web', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}},
            {'@type': 'ItemList', 'name': o.get('prog_t'), 'numberOfItems': len(J),
             'itemListElement': [{'@type': 'ListItem', 'position': x['j'], 'name': o['jour_n'].replace('{j}', str(x['j'])) + sep + x['t']} for x in J]}]


def widget(c):
    return rendu(c, CFG)


def entete(c):
    return tete.script(CFG['cle'], 7, {7: scenes.de(7)})


def donnees(c):
    return config(c, CFG)


def ld(c):
    return ld_cfg(c, CFG)
