"""02-12 — tableaux lisibles sur téléphone : sous 600 px, chaque ligne devient un petit bloc (le premier champ en titre, puis
« colonne : valeur »), au lieu d'une dernière colonne coupée (11 articles) ou d'un défilement de côté.
Chaque cellule reçoit data-l = le nom de sa colonne (repris de la ligne d'en-tête) ; la classe « tm » active la mise en page
(MOBILE_CSS de blog_build.py). Les tableaux sans ligne d'en-tête ou à cellules fusionnées ne changent pas.
Appelé par seo_medias.py (passe finale de chaque construction). Idempotent."""
import html, re

TABLE = re.compile(r'<table\b([^>]*)>(.*?)</table>', re.S)
LIGNE = re.compile(r'(<tr\b[^>]*>)(.*?)(</tr>)', re.S)
CELL = re.compile(r'<(td|th)\b([^>]*)>(.*?)</\1>', re.S)


def _texte(x):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()


def _table(m):
    attrs, corps = m.group(1), m.group(2)
    if 'colspan' in corps or 'rowspan' in corps: return m.group(0)
    lignes = LIGNE.findall(corps)
    if len(lignes) < 2: return m.group(0)
    tete = CELL.findall(lignes[0][1])
    if not tete or any(c[0] != 'th' for c in tete): return m.group(0)
    noms = [_texte(c[2]) for c in tete]
    if len(noms) < 2: return m.group(0)
    k = [-1]

    def ligne(r):
        k[0] += 1
        if k[0] == 0: return r.group(0)
        n = [-1]

        def cell(c):
            n[0] += 1
            a = re.sub(r'\sdata-l="[^"]*"', '', c.group(2))
            nom = noms[n[0]] if n[0] < len(noms) else ''
            lab = f' data-l="{html.escape(nom, quote=True)}"' if nom and n[0] > 0 else ''
            return f'<{c.group(1)}{a}{lab}>{c.group(3)}</{c.group(1)}>'
        return r.group(1) + CELL.sub(cell, r.group(2)) + r.group(3)
    neuf = LIGNE.sub(ligne, corps)
    a = re.search(r'class="([^"]*)"', attrs)
    if a: attrs = attrs if 'tm' in a.group(1).split() else attrs.replace(a.group(0), f'class="{a.group(1)} tm"')
    else: attrs += ' class="tm"'
    return f'<table{attrs}>{neuf}</table>'


def ajoute(s, l=None, r=None):
    return TABLE.sub(_table, s) if '<table' in s else s
