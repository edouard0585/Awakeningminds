#!/usr/bin/env python3
"""18-12-2026 — Les outils du site meditadream.com, hors ligne dans l'app (Edouard : « Que tous les outils de app soient dispo en
offline »). Ce script lit les pages construites du site, telles qu'elles sont publiées, et n'écrit jamais dans leurs pages.

  python3 paquet_outils.py app  <dépôt du site> <dossier de l'app> [--refaire]
      fabrique le paquet embarqué : assets/outils/{pages,images,sons}.zip et src/data/outilsPaquet.json.
      images.zip et sons.zip ne changent plus ensuite : une image nouvelle ou changée va dans pages.zip (les téléphones ne
      retéléchargent que ce petit fichier). --refaire : tout refondre, quand pages.zip a trop grossi (le script le dit).
  python3 paquet_outils.py site <dépôt du site> [--verifier]
      met à jour le petit dossier assets/outils-app/ du site (version.json, fr.json, en.json, es.json, p/…) : l'app le compare
      au sien et ne prend que ce qui a changé. À lancer APRÈS la construction du site, AVANT l'envoi. Mêmes pages, mêmes
      octets : rien n'est touché si rien n'a changé. --verifier : n'écrit rien, rend 1 si le dossier est en retard.
  python3 paquet_outils.py dessins <dépôt du site>
      donne l'empreinte des anciens dessins des défis (une image par étape), à recopier dans DESSINS (plus bas) si Edouard en accepte un.
      Les autres ne vont jamais dans l'app : ses pages montrent alors la barre de progression, comme un défi sans dessin.
  python3 paquet_outils.py poids <dépôt du site> <outilsPaquet.json d'un aperçu>
      dit, par langue, ce que prendra un téléphone qui a cet aperçu. Rend 1 au-delà de 8 Mo : il ne prendrait alors que les pages,
      sans les dessins.

Les plantes vivantes des défis (18-12, acceptées par Edouard : « mets les défis sur le site et dans mon aperçu ») ne passent pas par DESSINS :
vivant.js, et leurs images de assets/outils/defis/vivant/ (décor, annonce, vignettes, moine) entrent avec les pages qui les citent. Les
grandes planches de secours jours-*.webp ne sont citées par aucune page (scenes.js en déduit l'adresse) : elles restent en ligne, et sans
réseau une page qui ne peut pas animer la plante montre la vignette du jour.

24-12 (Edouard : « for jenna (and also other voices if necessary), don't forget to also do all the other vocal elements for the tools ») :
dans l'app, les outils parlent avec la voix que la personne a choisie. Les consignes de souffle des autres voix (voix/<langue>/<voix>/)
entrent dans le paquet ; pour le body scan et la relaxation, les temps de chaque voix (voix-<langue>-<voix>.json) entrent dans la page de
l'app (window.MDO_GUIDES, lu par guide-audio.js), et les adresses de leurs sons dans « y ». Les pages du site, elles, ne changent pas.

Un fichier introuvable, une page sans outil ou une forme inconnue arrêtent tout (code 2), et rien n'est écrit : l'app garde ce
qu'elle a.
Python 3.9 ou plus, sans rien installer.

Ce que devient une page (la « recette ») : le même HTML, réduit à l'outil. Sont retirés l'en-tête, le menu, les textes autour, le
pied de page, la mesure d'audience et les polices de Google ; c'est ce que l'app cachait déjà (outilsSiteModeApp.ts, isole()).
Les styles et les scripts sont partagés entre les pages. Les images gardent une seule taille, la plus grande. Marques :
⟦=clé⟧ un texte du paquet (style, script), ⟦/assets/…⟧ une image, ⟦veille⟧ l'endroit où l'app se met à l'écoute."""
import base64, hashlib, io, json, os, re, struct, sys, zipfile, zlib
from html.parser import HTMLParser

FORMAT = 1
LANGUES = ('fr', 'en', 'es')
# Les 15 outils de l'app, dans les trois langues : la même table que CHEMINS de src/lib/outilsSite.ts (le mode « app » le vérifie).
# 18-12 (Edouard : « les seuls questionnaires qu'il doit rester » : sommeil, humeur) : les quiz et le programme restent sur le site.
# 25-12 (Edouard : « il y avait un exercice de respiration avec possibilité de choisir combien de secondes […] remets-le ») : « sphere » revient.
CHEMINS = {
    'calcsommeil': ('fr/outils/calculateur-de-sommeil.html', 'en/tools/sleep-calculator.html', 'es/herramientas/calculadora-de-sueno.html'),
    'sommeil': ('fr/outils/test-sommeil.html', 'en/tools/sleep-quiz.html', 'es/herramientas/test-del-sueno.html'),
    'mandala': ('fr/outils/mandala-anime.html', 'en/tools/mandala-meditation.html', 'es/herramientas/mandala-animado.html'),
    'respiration': ('fr/exercice-de-respiration-coherence-cardiaque.html', 'en/guided-breathing-exercises.html', 'es/ejercicios-de-respiracion-guiados.html'),
    'sphere': ('fr/outils/inspirer-expirer.html', 'en/tools/breathing-bubble.html', 'es/herramientas/inhala-exhala.html'),
    'defi7': ('fr/outils/defi-7-jours.html', 'en/tools/7-day-challenge.html', 'es/herramientas/reto-7-dias.html'),
    'defi14': ('fr/outils/defi-14-jours.html', 'en/tools/14-day-challenge.html', 'es/herramientas/reto-14-dias.html'),
    'defi21': ('fr/outils/defi-21-jours.html', 'en/tools/21-day-challenge.html', 'es/herramientas/reto-21-dias.html'),
    'defis': ('fr/outils/defi-30-jours.html', 'en/tools/30-day-challenge.html', 'es/herramientas/reto-30-dias.html'),
    'bodyscan': ('fr/outils/body-scan-guide.html', 'en/tools/guided-body-scan.html', 'es/herramientas/body-scan-guiado.html'),
    'chrono': ('fr/outils/chronometre-en-ligne.html', 'en/tools/online-stopwatch.html', 'es/herramientas/cronometro-online.html'),
    'humeur': ('fr/outils/meteo-des-emotions.html', 'en/tools/mood-check-in.html', 'es/herramientas/como-me-siento-hoy.html'),
    'jacobson': ('fr/outils/relaxation-musculaire-progressive.html', 'en/tools/progressive-muscle-relaxation.html', 'es/herramientas/relajacion-muscular-progresiva.html'),
    'minuteur': ('fr/outils/minuteur-en-ligne.html', 'en/tools/meditation-timer-online.html', 'es/herramientas/temporizador-online.html'),
    'sons': ('fr/outils/bruit-blanc-sons-relaxants.html', 'en/tools/white-noise-nature-sounds.html', 'es/herramientas/ruido-blanco-sonidos-relajantes.html'),
}
# une image par étape, trois tailles sur le site : la scène (en hauteur), la vignette, la carte (en largeur). L'app garde la scène.
# Le plus petit dessin en hauteur d'au moins cette largeur : le cadre fait 335 points, soit 1 005 pixels sur un iPhone à trois pixels
# par point ; en 720, le trait d'encre devient flou. Les quatre défis pèsent alors plus de 8 Mo : ils entrent avec un aperçu, et le
# rafraîchissement ne porte ensuite que les changements.
LARGEUR_SCENE = 1080
PLAFOND = 8_000_000   # celui de src/lib/outilsRafraichir.ts
SCENE = re.compile(r'^(/assets/outils/defis/([a-z0-9-]+)/etape-\d\d)-(\d+(?:x\d+)?)\.webp$')
# 18-12 : Edouard voit les dessins des défis avant qu'ils n'entrent dans l'app, et refuse les premiers (arbre et jardin en 3D).
# {scène: empreinte des dessins acceptés}. Une scène absente d'ici, ou dont une image a changé, est retirée des pages de l'app, dans le
# paquet comme dans le rafraîchissement silencieux. Après son oui : « paquet_outils.py dessins », puis par exemple {'lotus': '0123…'}.
DESSINS = {}
# Les petites icônes d'étape (graine, pousse, jeune arbre ; arbre en fleurs) sont du même ancien dessin : {nom: empreinte refusée}. Tant que
# le site garde ces images-là, l'app montre le numéro de l'étape ; les nouvelles, sous n'importe quel nom, passeront d'elles-mêmes.
ICONES_REFUSEES = {'graine-doree': '22e9305ea2bc63c9', 'jeune-pousse': '9281a6433c1dc0a9', 'jeune-arbre': 'd8859c4a1c8600e9', 'arbre-en-fleurs': 'ad5c1f5f14b3e012'}
IMAGE = re.compile(r'\.(webp|png|jpe?g|gif|svg|avif)$')
SON = re.compile(r'\.(mp3|m4a|ogg|wav)$')
# une voix guidée (body scan, relaxation) : trop lourde pour le paquet, l'app la garde à part (src/lib/outilsVoix.ts)
VOIX = re.compile(r'"src": ?"(https://audio\.meditadream\.com/am-social/[^"]+\.mp3)", ?"duree": ?([0-9.]+)')
# une adresse du site, entière ou relative à la page (« ../../assets/… ») ; « ?v=… » laissé de côté
ADRESSE = re.compile(r'(?:https://meditadream\.com|(?:\.\.)(?:/\.\.)*)?(/assets/[A-Za-z0-9_./-]+\.[a-z0-9]{2,5})(?:\?[A-Za-z0-9=&._-]*)?')
VOIDES = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


# les deux icônes de la marque que les scripts donnent à l'écran verrouillé (commun.js, guide-audio.js)
ICONE_VERROU = re.compile(r"\{ src: '/assets/brand/icon-192\.png'[^}]*\}, \{ src: '/assets/brand/icon-512\.png'[^}]*\}")


class Arret(Exception):
    pass


def md5(b):
    return hashlib.md5(b).hexdigest()


# ───────────── la page, en éléments ─────────────
class Arbre(HTMLParser):
    """Les éléments de la page et leurs positions dans le texte."""

    def __init__(self, texte):
        super().__init__(convert_charrefs=False)
        self.s = texte
        self.lignes = [0]
        for m in re.finditer('\n', texte):
            self.lignes.append(m.end())
        self.tous, self.pile = [], []
        self.feed(texte)
        self.close()
        for e in self.pile:   # jamais refermés : jusqu'au bout
            e['b1'] = e['fin'] = len(texte)

    def ici(self):
        l, c = self.getpos()
        return self.lignes[l - 1] + c

    def ouvre(self, tag, attrs, seul):
        a = self.ici()
        b = a + len(self.get_starttag_text())
        e = {'tag': tag, 'attrs': dict(attrs), 'a': a, 'a1': b, 'b1': b, 'fin': b, 'parent': self.pile[-1] if self.pile else None, 'enfants': []}
        if e['parent']:
            e['parent']['enfants'].append(e)
        self.tous.append(e)
        if not seul and tag not in VOIDES:
            self.pile.append(e)

    def handle_starttag(self, tag, attrs):
        self.ouvre(tag, attrs, False)

    def handle_startendtag(self, tag, attrs):
        self.ouvre(tag, attrs, True)

    def handle_endtag(self, tag):
        if not any(e['tag'] == tag for e in self.pile):
            return
        a = self.ici()
        b = self.s.index('>', a) + 1
        while True:
            e = self.pile.pop()
            e['b1'] = a
            e['fin'] = b if e['tag'] == tag else a
            if e['tag'] == tag:
                return


def classes(e):
    return (e['attrs'].get('class') or '').split()


def utile(e):
    """Dans ce qui est retiré, gardé quand même : modèles, données et scripts que l'outil peut lire."""
    if e['tag'] == 'script':
        # ecrans.js : les captures de l'app, montrées sur le site seulement
        return e['attrs'].get('type') != 'application/ld+json' and '/ecrans/ecrans.js' not in (e['attrs'].get('src') or '')
    return e['tag'] in ('template', 'style')


def tete_sans_blancs(h):
    """20-12 : dans l'en-tête, les blancs entre deux balises ne comptent pas. La construction complète et le robot du blog n'y rangent
    pas la mesure au même endroit : le blanc déplacé donnait un autre nom au même contenu, donc un téléchargement pour rien."""
    fin = h.find('</head>')
    if fin < 0:
        return h
    bouts = re.split(r'(<(?:script|style|title)\b[\s\S]*?</(?:script|style|title)>)', h[:fin])
    return ''.join(b if i % 2 else re.sub(r'\s*(<[^>]+>)\s*', r'\1', b).strip() for i, b in enumerate(bouts)) + h[fin:]


def coupe(s, trous):
    """Le texte sans les passages [a, b, remplacement]."""
    out, i = [], 0
    for a, b, r in sorted(trous):
        if a < i:
            raise Arret('coupes qui se chevauchent')
        out += [s[i:a], r]
        i = b
    return ''.join(out + [s[i:]])


def reduit(h, nom):
    """La page réduite à l'outil : (html, scripts à la fin dans l'ordre)."""
    h = re.sub(r'<!--mesure:debut-->[\s\S]*?<!--mesure:fin-->', '', h)
    h = h.replace('/assets/brand/favicon-rond-48.webp', '/assets/brand/favicon-rond-48.png')   # 24-12 : l'app a déjà le png, elle n'a rien à retélécharger
    h = re.sub(r'\s*<a class="av-l"[\s\S]*?</a>', '', h)   # 25-12 : l’avertissement santé reste sous l’outil, sans le lien vers le site
    h = re.sub(r'<!--(suivante|precharge|attente|secours)-->[\s\S]*?<!--/\1-->', '', h)   # 23-12 : page suivante préparée, image annoncée : pour le site seulement
    A = Arbre(h)
    outil = next((e for e in A.tous if e['tag'] == 'section' and (e['attrs'].get('id') == 'outil' or {'ot-stage', 'resp'} & set(classes(e)))), None)
    if not outil:
        raise Arret(f'{nom} : outil introuvable')
    chemin, e = [], outil
    while e:
        chemin.append(e)
        e = e['parent']
    if [x['tag'] for x in chemin[-2:]] != ['body', 'html']:
        raise Arret(f'{nom} : page sans <body> autour de l’outil')
    trous = []

    def sauve(e):   # ce qu'il faut garder d'un élément retiré
        out = []
        for x in e['enfants']:
            out.append(h[x['a']:x['fin']] if utile(x) else sauve(x))
        return ''.join(out)

    tete = next(x for x in chemin[-1]['enfants'] if x['tag'] == 'head')
    for x in tete['enfants']:
        garde = x['tag'] in ('style', 'title', 'template') or (x['tag'] == 'script' and utile(x)) \
            or (x['tag'] == 'meta' and ('charset' in x['attrs'] or x['attrs'].get('name') == 'viewport')) \
            or (x['tag'] == 'link' and x['attrs'].get('rel') == 'canonical')
        if not garde:
            trous.append((x['a'], x['fin'], ''))
    for p in chemin[1:-1]:
        for x in p['enfants']:
            if x in chemin:
                continue
            if x['tag'] in ('link', 'meta', 'noscript'):
                trous.append((x['a'], x['fin'], ''))
            elif not utile(x):
                trous.append((x['a'], x['fin'], sauve(x)))
            elif x['tag'] == 'script' and not utile(x):
                trous.append((x['a'], x['fin'], ''))
    for x in tete['enfants'] + [x for p in chemin[1:-1] for x in p['enfants'] if x not in chemin]:
        if x['tag'] == 'script' and not utile(x) and (x['a'], x['fin'], '') not in trous:
            trous.append((x['a'], x['fin'], ''))
    h = coupe(h, trous)
    h = re.sub(r'<!--(?!\[if)[\s\S]*?-->', '', h)

    # les scripts « defer » partent à la fin, dans l'ordre ; les autres restent à leur place
    fin = []

    def script(m):
        src = re.search(r'\bsrc="([^"]+)"', m.group(1))
        if not src:
            return m.group(0)
        a = re.match(r'^(?:https://meditadream\.com)?(/assets/[^?"]+\.js)(?:\?.*)?$', src.group(1))
        if not a:
            raise Arret(f'{nom} : script inconnu {src.group(1)[:80]}')
        if a.group(1) == '/assets/mesure.js':
            return ''
        if re.search(r'\basync\b|type="module"', m.group(1)):
            raise Arret(f'{nom} : script « async » ou « module » ({a.group(1)}), ordre inconnu')
        if re.search(r'\bdefer\b', m.group(1)):
            fin.append(a.group(1))
            return ''
        return f'<script>⟦={a.group(1)}⟧</script>'
    h = re.sub(r'<script\b([^>]*)>([\s\S]*?)</script>', script, h)
    h = tete_sans_blancs(h)
    if re.search(r'googletagmanager|clarity\.ms|fonts\.g(oogleapis|static)\.com', h):
        raise Arret(f'{nom} : il reste une adresse de mesure ou de police externe')
    return h, fin


# ───────────── le paquet ─────────────
class Paquet:
    def __init__(self, depot):
        self.depot = depot
        self.textes = {}     # clé → octets (recettes, styles, scripts)
        self.pages = {}      # fr/respiration → {'r': clé de la recette, 'i': adresses des images à donner avec la page}
        self.fichiers = {}   # adresse gardée → md5
        self.alias = {}      # autre taille → adresse gardée
        self.google = set()
        self.dehors = set()
        self.voix = {}
        self.autres = {}     # fr/bodyscan → {voix : [[adresse, secondes], …]} : les autres voix de l'app (24-12)
        self._groupes = {}
        self._portraits = {}
        self.scenes = self.dessins()   # toutes celles du site
        self.refusees = sorted(n for n, x in self.scenes.items() if DESSINS.get(n) != x[0])
        self.icones = [n for n, e in ICONES_REFUSEES.items() if self.existe(f'/assets/outils/defis/{n}-112.webp')
                       and md5(self.octets(f'/assets/outils/defis/{n}-112.webp'))[:16] == e]

    def chemin(self, adresse):
        return os.path.join(self.depot, adresse.lstrip('/'))

    def existe(self, adresse):
        return os.path.isfile(self.chemin(adresse))

    def octets(self, adresse):
        with open(self.chemin(adresse), 'rb') as f:
            return f.read()

    # une seule taille par image : nom.webp, nom-48.webp, nom-96.webp, nom-3x.webp → la plus large
    def groupe(self, adresse):
        m = SCENE.match(adresse)
        if m:
            return self.portrait(m.group(1)) if self.existe(adresse) else None
        base = re.sub(r'-(\d{2,4}|[23]x)(\.[a-z0-9]+)$', r'\2', adresse)
        if base in self._groupes:
            return self._groupes[base] if adresse in self._membres[base] else (adresse if self.existe(adresse) else None)
        if not hasattr(self, '_membres'):
            self._membres = {}
        racine, ext = os.path.splitext(base)
        dossier = self.chemin(os.path.dirname(base))
        r = re.compile('^' + re.escape(os.path.basename(racine)) + r'(-(\d{2,4}|[23]x))?' + re.escape(ext) + '$')
        noms = sorted(n for n in (os.listdir(dossier) if os.path.isdir(dossier) else []) if r.match(n))
        membres = [os.path.dirname(base) + '/' + n for n in noms]
        tailles = {}
        for x in membres:
            d = dimensions(self.octets(x))
            if d:
                tailles[x] = d
        # même image : mêmes proportions (à 4 % près) ; sinon chacune reste elle-même
        garde = None
        if tailles:
            grande = max(tailles, key=lambda x: (tailles[x][0], x))
            p = tailles[grande][0] / tailles[grande][1]
            membres = [x for x in tailles if abs(tailles[x][0] / tailles[x][1] - p) <= 0.04 * p]
            garde = grande
        self._groupes[base] = garde
        self._membres[base] = set(membres)
        return garde if adresse in self._membres[base] else (adresse if self.existe(adresse) else None)

    def portrait(self, etape):
        """L'image en hauteur d'une étape de défi que l'app garde, quel que soit le nom de sa taille."""
        if etape not in self._portraits:
            dossier, debut = etape.rsplit('/', 1)
            hautes = []
            for n in sorted(os.listdir(self.chemin(dossier))):
                d = n.startswith(debut + '-') and SCENE.match(f'{dossier}/{n}') and dimensions(self.octets(f'{dossier}/{n}'))
                if d and d[1] > d[0]:
                    hautes.append((d, f'{dossier}/{n}'))
            larges = [x for x in hautes if x[0][0] >= LARGEUR_SCENE]
            self._portraits[etape] = min(larges)[1] if larges else max(hautes)[1] if hautes else None
        return self._portraits[etape]

    def dessins(self):
        """Les dessins des défis qui sont sur le site : {scène: (empreinte, images gardées pour l'app, octets)}."""
        base, scenes = '/assets/outils/defis', {}
        d = self.chemin(base)
        for s in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if not os.path.isdir(os.path.join(d, s)):
                continue
            etapes = sorted({m.group(1) for m in (SCENE.match(f'{base}/{s}/{n}') for n in os.listdir(os.path.join(d, s))) if m})
            gardees = [a for a in map(self.portrait, etapes) if a]
            if gardees:
                corps = '\n'.join(a.rsplit('/', 1)[1] + ' ' + md5(self.octets(a)) for a in gardees)
                scenes[s] = (md5(corps.encode())[:16], gardees, sum(os.path.getsize(self.chemin(a)) for a in gardees))
        return scenes

    def sans_icones(self, h, nom):
        """Retire d'une page de défi les trois anciennes icônes d'étape."""
        for rang, n in enumerate(ICONES_REFUSEES, 1):
            if n not in self.icones or f'/defis/{n}-' not in h:
                continue
            img = r'<img [^>]*/assets/outils/defis/' + n + r'-\d+\.webp[^>]*>'
            h = re.sub(r'<template data-p="\d">' + img + '</template>', '', h)
            h = re.sub(r'<span class="df-ci">' + img + '</span>', f'<span class="df-ci" style="font:600 32px/1 \'Cormorant Garamond\',Georgia,serif;background-color:#15132b">{rang}</span>', h)
            if f'/defis/{n}-' in h:
                raise Arret(f'{nom} : l’ancienne icône « {n} » reste dans la page, forme inconnue')
        return h

    def sans_refusees(self, h, nom):
        """Retire d'une page les scènes pas encore acceptées : le réglage des scènes, l'image posée à l'arrivée, l'annonce au moment de
        composer. Le script des scènes reste : sans réglage, il ne fait rien, comme pour un défi sans dessin."""
        if not self.refusees or not re.search(r'"defisScenes"|mdScene|data-sc="', h):
            return h
        h, n = re.subn(r'(\bS=)(\{[^{}]*\})(,a=/\^#)',
                       lambda m: m.group(1) + json.dumps({k: v for k, v in json.loads(m.group(2)).items() if v not in self.refusees}, separators=(',', ':')) + m.group(3), h)
        if n != h.count('mdScene=function'):
            raise Arret(f'{nom} : image du défi posée à l’arrivée, forme inconnue')
        for m in reversed(list(re.finditer(r'"defisScenes": ?', h))):
            o, fin = json.JSONDecoder().raw_decode(h, m.end())
            h = h[:m.end()] + json.dumps({k: v for k, v in o.items() if k not in self.refusees}, ensure_ascii=False) + h[fin:]
        for s in self.refusees:
            h = re.sub(r'<div class="df-an-b(?: on)?" data-sc="' + s + r'"><div class="df-an-i"[^>]*>(?:<i></i>)*</div><p [^>]*>(?:(?!</p>)[\s\S])*</p></div>', '', h)
            h = h.replace(f' aria-describedby="df-an-{s}"', '')
            if re.search(r'data-sc="' + s + r'"|"' + s + r'": ?\{"n"|df-an-' + s + r'\b|/defis/' + s + '/', h):
                raise Arret(f'{nom} : le dessin « {s} » n’est pas accepté et reste dans la page, forme inconnue')
        return re.sub(r'<div class="df-an(?: on)?"><div class="df-an-c"></div></div>', '', h)

    def image(self, adresse, ou):
        """Inscrit une image (ou une police) et rend l'adresse gardée."""
        garde = self.groupe(adresse) if IMAGE.search(adresse) else (adresse if self.existe(adresse) else None)
        if not garde:
            raise Arret(f'{ou} : fichier absent du site, {adresse}')
        if garde not in self.fichiers:
            self.fichiers[garde] = md5(self.octets(garde))
        if adresse != garde:
            self.alias[adresse] = garde
        return garde

    def texte(self, cle, contenu):
        b = contenu.encode('utf-8')
        if self.textes.setdefault(cle, b) != b:
            raise Arret(f'deux textes différents sous la clé {cle}')
        return cle

    def css(self, texte, ou, images):
        def url(m):
            g = self.image(m.group(2), ou)
            images.add(g)
            return f'url({m.group(1)}⟦{g}⟧{m.group(1)})'
        return re.sub(r'url\((["\']?)(?:https://meditadream\.com|(?:\.\.)(?:/\.\.)*)?(/assets/[^"\')?]+)(?:\?[^"\')]*)?\1\)', url, texte)

    def page(self, cle, langue, fichier):
        nom = f'{langue}/{cle}'
        with open(os.path.join(self.depot, fichier), encoding='utf-8') as f:
            h = f.read()
        if '⟦' in h or '⟧' in h:
            raise Arret(f'{nom} : la page contient déjà une marque ⟦')
        if 'fonts.googleapis.com' in h:
            self.google.add(nom)
        h, scripts = reduit(h, nom)
        h = self.sans_icones(self.sans_refusees(h, nom), nom)
        images, libres = set(), set()

        # styles partagés
        def style(m):
            c = self.css(m.group(2), nom, images)
            return f'<style{m.group(1)}>{c if len(c) < 1500 else "⟦=" + self.texte("s:" + md5(c.encode())[:12], c) + "⟧"}</style>'
        morceaux = re.split(r'(<script\b[^>]*>[\s\S]*?</script>|<style\b[^>]*>[\s\S]*?</style>)', h)
        for i, x in enumerate(morceaux):
            if x.startswith('<style'):
                morceaux[i] = re.sub(r'^<style([^>]*)>([\s\S]*)</style>$', style, x)
            elif x.startswith('<script'):
                libres |= set(ADRESSE.findall(x))
            else:
                morceaux[i] = re.sub(r'<[a-zA-Z][^<>]*>', lambda m: self.balise(m.group(0), nom, images, libres), x)
        h = ''.join(morceaux)
        for s in scripts:
            js = self.octets(s).decode('utf-8')
            if '⟦' in js:
                raise Arret(f'{s} : contient une marque ⟦')
            js = re.sub(r'</(script)', r'<\\/\1', js, flags=re.I).replace('<!--', '<\\!--')
            if s == '/assets/outils/defis.js' and self.icones:   # carte à partager : sans son icône, le nom de l'étape se centre sur sa rangée
                js = js.replace('ry + (deco ? 8 : 28)', 'ry + (deco || !pi ? 8 : 28)')
            if s in ('/assets/outils/commun.js', '/assets/outils/guide-audio.js'):
                # 19-12 (essai iPhone) : l'image de l'écran verrouillé restait vide sans réseau ; dans l'app, elle est dans le script
                js, n = ICONE_VERROU.subn(lambda m: "{ src: 'data:image/jpeg;base64," + self.icone_verrou() + "', sizes: '256x256', type: 'image/jpeg' }", js)
                if n != 1:
                    raise Arret(f"{s} : l'image de l'écran verrouillé a changé de forme ({n})")
            self.texte(s, js)
            libres |= set(ADRESSE.findall(re.sub(r'/\*[\s\S]*?\*/|(?m:^\s*//.*$)', '', js)))
        guides = self.guides(cle, langue)
        bas = '⟦veille⟧' + (f'<script>window.MDO_GUIDES={guides}</script>' if guides else '') + ''.join(f'<script>⟦={s}⟧</script>' for s in scripts)
        if h.count('</body>') != 1:
            raise Arret(f'{nom} : </body> introuvable')
        page = h                                               # sans les autres voix : « x » ne cite que celle du site
        h = h.replace('</body>', bas + '</body>')
        h = re.sub(r'^\s*<!doctype html>', '', h, flags=re.I)
        self.texte(nom, h)
        self.pages[nom] = {'i': sorted(images), 's': scripts}
        v = {a: round(float(d)) for a, d in VOIX.findall(page)}
        manque = set(re.findall(r'https://audio\.meditadream\.com/am-social/[^"\'\s<>]+\.mp3', page)) - set(v)
        if manque:
            raise Arret(f'{nom} : voix sans durée ({sorted(manque)[0]})')
        if v:   # la plus courte d'abord
            self.voix[nom] = sorted(([a, d] for a, d in v.items()), key=lambda x: (x[1], x[0]))
        self.libres(h, libres, scripts, nom)

    def guides(self, cle, langue):
        """Les séances guidées de cet outil dites par les autres voix de l'app (24-12) : le texte de window.MDO_GUIDES, ou rien. Autant de phrases que
        dans la page, durée par durée, sinon tout s'arrête : une phrase s'afficherait pendant une autre."""
        d = self.chemin(f'/assets/outils/{cle}')
        cartes = {(x[len(f'carte-{langue}'):-5].strip('-') or '0'): x for x in (os.listdir(d) if os.path.isdir(d) else []) if re.fullmatch(rf'carte-{langue}(-\d+)?\.json', x)}
        g = {}
        for n in sorted(os.listdir(d)) if cartes else []:
            m = re.fullmatch(rf'voix-{langue}-([a-z]+)\.json', n)
            if not m:
                continue
            with open(os.path.join(d, n), encoding='utf-8') as f:
                S = json.load(f)
            for k, x in cartes.items():
                with open(os.path.join(d, x), encoding='utf-8') as f:
                    if k not in S or len(S[k]['t']) != 2 * len(json.load(f)['carte']):
                        raise Arret(f"{n} : pas les mêmes phrases que {x} ; à refaire (consignes-outils/guides/pour-site.py)")
            if set(S) != set(cartes):
                raise Arret(f'{n} : une durée que la page n’a pas ({sorted(set(S) - set(cartes))[0]})')
            g[m.group(1)] = S
        if not g:
            return ''
        self.autres[f'{langue}/{cle}'] = {v: sorted(([x['src'], round(float(x['duree']))] for x in S.values()), key=lambda x: (x[1], x[0])) for v, S in g.items()}
        return json.dumps(g, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

    def balise(self, t, nom, images, libres):
        """Les adresses d'une balise, marquées ; une seule taille par image ; les sons attendent l'app (data-md-src)."""
        tag = re.match(r'<([a-zA-Z]+)', t).group(1).lower()
        if tag in ('audio', 'video', 'source', 'track'):
            return re.sub(r'\ssrc="', ' data-md-src="', t)
        if tag == 'link' and re.search(r'\srel="(?:preload|prefetch|preconnect|dns-prefetch)"', t):
            # un préchargement irait sur le réseau : l'app donne l'image avec la page
            images.update(self.image(x, nom) for x in ADRESSE.findall(t) if IMAGE.search(x))
            return ''
        if tag == 'img':
            c = [m.group(1) for m in (ADRESSE.match(x.strip()) for a in re.findall(r'\ssrcset="([^"]*)"', t) for x in a.split(',')) if m]
            s = re.search(r'\ssrc="([^"]*)"', t)
            a = ADRESSE.match(s.group(1)) if s else None
            if a:
                g = self.image(a.group(1), nom)
                for x in c:
                    if self.image(x, nom) != g:
                        raise Arret(f'{nom} : {x} et {g} ne sont pas la même image')
                images.add(g)
                t = re.sub(r'\s(srcset|sizes)="[^"]*"', '', t)
                t = re.sub(r'(\ssrc=")[^"]*"', lambda m: f'{m.group(1)}⟦{g}⟧"', t)
            elif c:
                raise Arret(f'{nom} : image sans src ({t[:120]})')
            elif s and re.match(r'https?:', s.group(1)):   # logos des magasins : cachés dans l'app, jamais demandés
                self.dehors.add(re.match(r'https?://([^/]+)', s.group(1)).group(1))
                return re.sub(r'\s(src|srcset)="[^"]*"', '', t)
            elif s and s.group(1) and not s.group(1).startswith('data:'):
                raise Arret(f'{nom} : adresse d’image inconnue ({s.group(1)[:120]})')

        def attribut(m):
            n, v = m.group(1), m.group(2)
            if n == 'style':
                return f' style="{self.css(v, nom, images)}"'
            a = ADRESSE.fullmatch(v)
            if not a:
                return m.group(0)
            if tag == 'image' and n in ('href', 'xlink:href') or n == 'poster':
                g = self.image(a.group(1), nom)
                images.add(g)
                return f' {n}="⟦{g}⟧"'
            if n.startswith('data-'):
                libres.add(a.group(1))
            return m.group(0)
        return re.sub(r'\s([a-zA-Z:_-]+)="([^"]*)"', attribut, t)

    def libres(self, h, adresses, scripts, nom):
        """Les images et les sons que les scripts demandent eux-mêmes : écrits en entier, en partie, ou par leur nom."""
        for a in adresses:
            if IMAGE.search(a) and not a.startswith('/assets/brand/'):
                self.image(a, nom)
            elif SON.search(a):
                self.son(a, nom)
        tout = ''.join(re.findall(r'<script\b[^>]*>([\s\S]*?)</script>', h)) + ''.join(self.textes[s].decode() for s in scripts)
        tout = re.sub(r'/\*[\s\S]*?\*/|(?m:^\s*//.*$)', '', tout)
        # « /assets/outils/symboles/lotus-rose-en-fleur » : le nom sans la taille ; « /assets/outils/calcsommeil/ » : un dossier
        dossiers = set()
        for a in set(re.findall(r'["\'](/assets/[A-Za-z0-9_./-]+)["\']', tout)):
            if re.search(r'\.[a-z0-9]{2,5}$', a):
                continue
            if a.endswith('/'):
                dossiers.add(a)
            elif self.existe(a + '.webp'):
                self.image(a + '.webp', nom)
        # un nom court rangé dans un des dossiers cités (icônes des questions : « q-lune-et-etoiles »)
        noms = set(re.findall(r'["\']([a-z0-9][a-z0-9-]{2,60}(?:\.webp)?)["\']', tout))
        for d in dossiers:
            for n in noms:
                a = d + (n if n.endswith('.webp') else n + '.webp')
                if self.existe(a):
                    self.image(a, nom)
        for d in dossiers - {'/assets/outils/', '/assets/outils/icones/', '/assets/outils/voix/'}:
            for n in sorted(os.listdir(self.chemin(d))) if os.path.isdir(self.chemin(d)) else []:
                if n.endswith('.webp') and not (d == '/assets/outils/defis/' and re.sub(r'-\d+\.webp$', '', n) in self.icones):
                    self.image(d + n, nom)

    def son(self, adresse, ou):
        if not self.existe(adresse):
            raise Arret(f'{ou} : son absent du site, {adresse}')
        self.fichiers.setdefault(adresse, md5(self.octets(adresse)))

    def icone_verrou(self):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outils', 'icone-ecran-verrouille.jpg'), 'rb') as f:
            return base64.b64encode(f.read()).decode()

    def communs(self):
        """Les sons, gongs et voix du souffle sont demandés par leur nom : les dossiers entiers. Les scènes des défis : chaque étape."""
        autres = [f'voix/{l}/{v}' for l in LANGUES for v in sorted(os.listdir(self.chemin(f'/assets/outils/voix/{l}'))) if os.path.isdir(self.chemin(f'/assets/outils/voix/{l}/{v}'))]
        for d in ['sons', 'gongs'] + ['voix/' + l for l in LANGUES] + autres:   # 24-12 : les autres voix de l'app, un dossier chacune
            p = self.chemin('/assets/outils/' + d)
            if not os.path.isdir(p):
                raise Arret(f'dossier absent : /assets/outils/{d}')
            for n in sorted(os.listdir(p)):
                if SON.search(n):
                    self.son(f'/assets/outils/{d}/{n}', d)
        for s in self.scenes:
            if s not in self.refusees:
                for n in sorted(os.listdir(self.chemin('/assets/outils/defis/' + s))):
                    a = f'/assets/outils/defis/{s}/{n}'
                    t = SCENE.match(a) and dimensions(self.octets(a))
                    if t and t[1] > t[0]:
                        self.image(a, f'défis, {s}')

    def lire(self):
        for cle, trois in CHEMINS.items():
            for l, f in zip(LANGUES, trois):
                self.page(cle, l, f)
        self.communs()
        reste = sorted(a for a in self.fichiers if SCENE.match(a) and SCENE.match(a).group(2) in self.refusees)
        if reste:
            raise Arret('dessin de défi pas accepté dans le paquet : ' + reste[0])
        return self


def dimensions(b):
    """Largeur et hauteur d'une image WebP, PNG ou JPEG ; None sinon."""
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
        if b[12:16] == b'VP8X':
            return 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')
        if b[12:16] == b'VP8 ':
            l, h = struct.unpack('<HH', b[26:30])
            return l & 0x3fff, h & 0x3fff
        if b[12:16] == b'VP8L':
            v = int.from_bytes(b[21:25], 'little')
            return (v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    if b[:2] == b'\xff\xd8':
        i = 2
        while i + 9 < len(b) and b[i] == 0xff:
            if b[i + 1] in (0xc0, 0xc1, 0xc2):
                h, l = struct.unpack('>HH', b[i + 5:i + 9])
                return l, h
            i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    return None


# ───────────── l'empreinte de chaque chose, la même pour l'app et pour le site ─────────────
def contenu(P):
    """clé → (md5, octets) : recettes, styles, scripts, images, sons."""
    c = {k: (md5(b), len(b)) for k, b in P.textes.items()}
    for a, h in P.fichiers.items():
        c[a] = (h, os.path.getsize(P.chemin(a)))
    return c


def version(c, pages, alias):
    return md5(json.dumps([FORMAT, sorted((k, v[0]) for k, v in c.items()), pages, sorted(alias.items())], sort_keys=True).encode())[:16]


def styles(P, nom):
    return sorted(set(re.findall(r'⟦=(s:[0-9a-f]+)⟧', P.textes[nom].decode())))


def ecris(chemin, octets):
    """Écrit seulement si le contenu change ; vrai si le fichier a changé."""
    if os.path.isfile(chemin):
        with open(chemin, 'rb') as f:
            if f.read() == octets:
                return False
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin + '.part', 'wb') as f:
        f.write(octets)
    os.replace(chemin + '.part', chemin)
    return True


def ko(n):
    return f'{n / 1024:,.0f} Ko'.replace(',', ' ')


# ───────────── mode « app » : trois fichiers zip et un index ─────────────
def zippe(entrees):
    """Un vrai zip, toujours le même pour les mêmes entrées : [(nom, octets, compressé ?)] → (octets, {nom: (début, longueur)})."""
    f = io.BytesIO()
    with zipfile.ZipFile(f, 'w') as z:
        for nom, b, comp in entrees:
            i = zipfile.ZipInfo(nom, (1980, 1, 1, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED if comp else zipfile.ZIP_STORED
            i.create_system = 3
            i.external_attr = 0o644 << 16
            z.writestr(i, b, compresslevel=9 if comp else None)
        infos = z.infolist()
    o = f.getvalue()
    places = {}
    for i in infos:
        n, x = struct.unpack('<HH', o[i.header_offset + 26:i.header_offset + 30])
        places[i.filename] = (i.header_offset + 30 + n + x, i.compress_size)
    return o, places


def mode_app(depot, app, refaire):
    with open(os.path.join(app, 'src/lib/outilsSite.ts'), encoding='utf-8') as f:
        ts = f.read()
    bloc = ts[ts.index('const CHEMINS = {'):ts.index('} as const satisfies Record<string, readonly [string, string, string]>')]
    dans_app = {m.group(1): tuple(f'{l}/{x}.html' for l, x in zip(LANGUES, re.findall(r"'([^']+)'", m.group(2))))
                for m in re.finditer(r'^  (\w+): \[([^\]]+)\],', bloc, flags=re.M)}
    if dans_app != CHEMINS:
        raise Arret('la table CHEMINS de l’app et celle de ce script diffèrent : ' + ', '.join(sorted(set(dans_app.items()) ^ set(CHEMINS.items()))[:1][0] if set(dans_app.items()) ^ set(CHEMINS.items()) else ['ordre']))
    P = Paquet(depot).lire()
    C = contenu(P)
    dossier = os.path.join(app, 'assets/outils')
    f_index = os.path.join(app, 'src/data/outilsPaquet.json')
    noms = ['pages', 'images', 'sons']
    avant = None
    if os.path.isfile(f_index) and not refaire:
        with open(f_index, encoding='utf-8') as f:
            avant = json.load(f)
        if any(not os.path.isfile(os.path.join(dossier, n + '.zip')) for n in noms):
            avant = None

    textes = {k: v for k, v in P.textes.items()}
    usage = {}
    for n, d in P.pages.items():
        for a in d['i']:
            usage.setdefault(a, set()).add(n.split('/')[1])
    places, fixes = {}, {}
    if avant:   # ce qui n'a pas changé reste où il est, dans images.zip et sons.zip
        for a in P.fichiers:
            e = avant['t'].get(a)
            if e and e[0] in (1, 2) and e[4] == C[a][0]:
                fixes[a] = e
    reste = [a for a in P.fichiers if a not in fixes]
    # les images d'un même outil se suivent : l'app les lit d'un seul coup
    ordre = sorted(reste, key=lambda a: (SON.search(a) is not None, not usage.get(a), sorted(usage.get(a, ())), a))
    lots = {0: [], 1: [], 2: []}
    for k in sorted(textes, key=lambda k: (not re.match(r'^(fr|en|es)/', k), k)):
        ext = 'pages/' + k + '.html' if re.match(r'^(fr|en|es)/', k) else 'styles/' + k[2:] + '.css' if k.startswith('s:') else k.lstrip('/')
        lots[0].append((ext, textes[k], True, k))
    for a in ordre:
        lots[0 if avant else (2 if SON.search(a) else 1)].append((a.lstrip('/'), P.octets(a), False, a))
    ecrits = []
    poids = {}
    for i in ((0,) if avant else (0, 1, 2)):
        o, ou = zippe([(n, b, c) for n, b, c, _ in lots[i]])
        for n, b, c, k in lots[i]:
            d, l = ou[n]
            places[k] = [i, d, l, len(b) if c else 0, C[k][0]]
        if ecris(os.path.join(dossier, noms[i] + '.zip'), o):
            ecrits.append(noms[i] + '.zip')
    places.update(fixes)
    adresses = sorted(set(a for d in P.pages.values() for a in d['i']))
    rang = {a: i for i, a in enumerate(adresses)}
    pages = {n: {'i': [rang[a] for a in d['i']], 't': d['s'] + styles(P, n)} for n, d in sorted(P.pages.items())}
    # « s » : la version de chaque langue telle que le site la publierait (mode « site ») ; la même là-bas, rien à télécharger
    index = {'f': FORMAT, 'v': version(C, [pages, P.voix, P.autres], P.alias), 's': {l: x['v'] for l, x in index_site(P, C)[0].items()},
             't': {k: places[k] for k in sorted(places)}, 'a': dict(sorted(P.alias.items())), 'i': adresses, 'p': pages, 'x': P.voix, 'y': P.autres}
    if ecris(f_index, (json.dumps(index, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')):
        ecrits.append('outilsPaquet.json')
    for n in noms:
        poids[n] = os.path.getsize(os.path.join(dossier, n + '.zip'))
    utiles = sum(e[2] for e in places.values())
    print(f"{len(P.pages)} pages, {sum(1 for a in P.fichiers if IMAGE.search(a))} images, {sum(1 for a in P.fichiers if SON.search(a))} sons, version {index['v']}")
    print(' · '.join(f'{n}.zip {ko(p)}' for n, p in poids.items()) + f' = {sum(poids.values()) / 1048576:.1f} Mo')
    print('Écrit : ' + (', '.join(ecrits) if ecrits else 'rien, tout est à jour'))
    mort = sum(poids.values()) - utiles
    deplace = sum(e[2] for a, e in places.items() if e[0] == 0 and a in P.fichiers)
    if deplace + mort > 3 * 1048576:
        print(f'À savoir : {ko(deplace)} d’images et de sons dans pages.zip et {ko(mort)} inutiles ; « --refaire » les range (les téléphones reprennent tout une fois).')
    if sum(poids.values()) > 30 * 1048576:
        print('ATTENTION : plus de 30 Mo.')
    prudence(P)


def prudence(P):
    if P.refusees:
        print('Dessins de défi laissés de côté, pas encore acceptés : ' + ', '.join(P.refusees))
    if P.google:
        print(f'ATTENTION : {len(P.google)} pages prennent encore leurs polices chez Google ; hors ligne, la police du téléphone les remplace.')


# ───────────── mode « site » : le petit dossier de rafraîchissement ─────────────
def index_site(P, C):
    """Les trois index du site ({langue: index}) et les textes à publier à part ({nom du fichier: octets})."""
    index, textes = {}, {}
    for l in LANGUES:
        pages = {n.split('/')[1]: d for n, d in P.pages.items() if n.startswith(l + '/')}
        cles = set()
        for c, d in pages.items():
            cles |= {f'{l}/{c}'} | set(d['s']) | set(styles(P, f'{l}/{c}')) | set(d['i'])
        # demandés en route par les scripts : images des outils, scènes, sons, voix de la langue
        cles |= {a for a in P.fichiers if not re.match(r'^/assets/outils/voix/(?!' + l + '/)', a)}
        t = {}
        for k in sorted(cles):
            h, n = C[k]
            brut = k in P.textes and not (k.startswith('/') and P.octets(k) == P.textes[k])
            if brut:
                textes[f'p/{h[:16]}.txt'] = P.textes[k]
            t[k] = [h, n, 1] if brut else [h, n]
        adresses = sorted(set(a for d in pages.values() for a in d['i']))
        rang = {a: i for i, a in enumerate(adresses)}
        pg = {c: {'i': [rang[a] for a in d['i']], 't': d['s'] + styles(P, f'{l}/{c}')} for c, d in sorted(pages.items())}
        alias = {a: g for a, g in sorted(P.alias.items()) if g in t}
        voix = {c: P.voix[f'{l}/{c}'] for c in sorted(pages) if f'{l}/{c}' in P.voix}
        autres = {c: P.autres[f'{l}/{c}'] for c in sorted(pages) if f'{l}/{c}' in P.autres}
        v = version({k: (x[0], x[1]) for k, x in t.items()}, [pg, voix, autres], alias)
        index[l] = {'f': FORMAT, 'v': v, 't': t, 'a': alias, 'i': adresses, 'p': pg, 'x': voix, 'y': autres}
    return index, textes


def mode_site(depot, verifier):
    P = Paquet(depot).lire()
    base = os.path.join(depot, 'assets/outils-app')
    index, voulu = index_site(P, contenu(P))
    versions = {l: x['v'] for l, x in index.items()}
    for l, x in index.items():
        voulu[f'{l}.json'] = (json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n').encode('utf-8')
    voulu['version.json'] = (json.dumps({'f': FORMAT, **versions}, separators=(',', ':')) + '\n').encode('utf-8')
    present = {os.path.relpath(os.path.join(r, f), base) for r, _, fs in os.walk(base) for f in fs}
    en_trop = sorted(x for x in present - set(voulu) if re.match(r'^p/[0-9a-f]{16}\.txt$', x))
    change = []
    for n, b in voulu.items():
        f = os.path.join(base, n)
        if not os.path.isfile(f) or open(f, 'rb').read() != b:
            change.append(n)
    if verifier:
        print('Dossier de rafraîchissement : ' + (f'{len(change)} fichiers à mettre à jour, {len(en_trop)} en trop' if change or en_trop else 'à jour'))
        return 1 if change or en_trop else 0
    # version.json en dernier : un téléphone qui lit pendant l'envoi ne voit jamais une version sans ses fichiers
    for n in sorted(change, key=lambda n: (n == 'version.json', not n.startswith('p/'), n)):
        ecris(os.path.join(base, n), voulu[n])
    for n in en_trop:
        os.remove(os.path.join(base, n))
    print(f"Dossier de rafraîchissement : {len(voulu)} fichiers, {ko(sum(map(len, voulu.values())))} ; " + (f'{len(change)} mis à jour, {len(en_trop)} retirés' if change or en_trop else 'rien à changer'))
    print('Versions : ' + ', '.join(f'{l} {v}' for l, v in versions.items()))
    prudence(P)
    return 0


def mode_poids(depot, paquet):
    P, trop = Paquet(depot).lire(), False
    with open(paquet, encoding='utf-8') as f:
        la = {k: x[4] for k, x in json.load(f)['t'].items()}
    for l, x in index_site(P, contenu(P))[0].items():
        m = {v[0]: (v[1], bool(SCENE.match(k))) for k, v in x['t'].items() if la.get(k) != v[0]}
        n = sum(o for o, _ in m.values())
        trop = trop or n > PLAFOND
        print(f'{l} : {len(m)} fichiers à prendre, {n / 1e6:.2f} Mo, dont {sum(o for o, d in m.values() if d) / 1e6:.2f} Mo de dessins'
              + (' · TROP : au-delà de 8 Mo, le téléphone laisse les dessins de côté' if n > PLAFOND else ''))
    prudence(P)
    return 1 if trop else 0


def main(a):
    if len(a) >= 3 and a[0] == 'app':
        mode_app(a[1], a[2], '--refaire' in a[3:])
        return 0
    if len(a) >= 2 and a[0] == 'site':
        return mode_site(a[1], '--verifier' in a[2:])
    if len(a) == 3 and a[0] == 'poids':
        return mode_poids(a[1], a[2])
    if len(a) == 2 and a[0] == 'dessins':
        for s, (e, l, o) in Paquet(a[1]).scenes.items():
            print(f"{s} : '{e}', {len(l)} images, {ko(o)}, " + ('accepté' if DESSINS.get(s) == e else 'pas dans l’app'))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv[1:]))
    except Arret as e:
        print(f'ARRÊT, rien n’est écrit : {e}')
        sys.exit(2)
