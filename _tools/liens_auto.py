# -*- coding: utf-8 -*-
"""07-11 — liens internes automatiques sur tout le site (carte des mots-clés de meditadream.com) : articles du blog,
pages de catégories, mondes, guides, pages de fonctionnalités et pages objectifs (pas l'accueil, ni les listes du blog).

Chaque page du site a un mot-clé principal (_tools/liens_cles.json, exporté par la carte des mots-clés). Quand un
article publié contient, dans un paragraphe ou une liste, le mot principal d'une AUTRE page déjà en ligne, ce mot
devient un lien vers elle. Au plus 3 liens par article (5 à partir de 1 200 mots ; 07-12 : pour un article du blog, 12 liens internes en tout dans le texte), un seul par page visée, jamais dans un titre, une légende,
la FAQ, l'encadré « À pratiquer » ou un lien existant, jamais vers l'article lui-même. 11-12 : jamais dans un paragraphe (ou
un élément de liste) qui a déjà 2 liens internes (PAR_MAX, règle d'Edouard), liens écrits à la main compris.

Les pages pas encore en ligne (articles programmés, catégorie cachée par a_venir.json) n'ont pas de fichier : elles
ne reçoivent aucun lien. Dès leur publication, la construction suivante (action GitHub comprise) les relie toute seule.
Idempotent : les liens ajoutés portent la classe « lien-cle » et sont refaits à chaque construction.
"""
import json, os, re, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX = 3          # page courte
MAX_LONG = 5     # 02-12 : page d'au moins 1 200 mots (les liens restent espacés, un seul par page visée)
TOTAL_BLOG = 12  # 07-12 : article du blog — liens internes du texte, liens choisis à la main compris (~10 posés dans les sources)
ACC = {'a': 'aàâäáã', 'e': 'eéèêë', 'i': 'iîïí', 'o': 'oôöóõ', 'u': 'uùûüú', 'c': 'cç', 'n': 'nñ', 'y': 'yÿ'}
VIDES = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr', 'col', 'area', 'base', 'embed', 'track'}
INTERDITS = {'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'figcaption', 'summary', 'button', 'script', 'style', 'details',
             'nav', 'header', 'footer', 'label', 'code', 'pre'}
TAG = re.compile(r'(<[^>]+>)')
AUTO = re.compile(r'<a href="[^"]*" class="lien-cle">(.*?)</a>', re.S)


def _sans_accents(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def motif(mot):
    """expression qui retrouve le mot dans un texte : accents, majuscules et pluriel simple ignorés."""
    mots = [w for w in re.split(r"[\s'’\-]+", _sans_accents(mot.lower())) if w]
    if not mots: return None
    parts = [''.join(f'[{ACC[c]}{ACC[c].upper()}]' if c in ACC else re.escape(c) for c in w) + r'(?:s|x|es)?' for w in mots]
    return re.compile(r'(?<![\w])' + r"[\s'’\-]+".join(parts) + r'(?![\w])', re.I)


PLI = {ord(v): k for k, vs in ACC.items() for v in vs}


def _plie(s):
    """texte en minuscules, accents de la table ACC retirés : sert au tri rapide de lier()."""
    return s.lower().translate(PLI)


def _cle(mot):
    """18-12 : les mots de l'expression, pliés comme le texte. S'il en manque un dans la page, l'expression n'y est pas non plus :
    lier() ne la cherche alors même pas (même résultat, la construction prend quelques secondes au lieu de plusieurs minutes)."""
    return sorted({_plie(w) for w in re.split(r"[\s'’\-]+", _sans_accents(mot.lower())) if w}, key=len, reverse=True)


def _fichier(url):
    p = url.split('#')[0]
    return os.path.join(ROOT, p.lstrip('/') + ('index.html' if p.endswith('/') else ''))


def cibles(lang):
    """[(expression, adresse)] des pages EN LIGNE, du mot le plus long au plus court (2 mots au moins)."""
    try:
        d = json.load(open(os.path.join(ROOT, '_tools', 'liens_cles.json'), encoding='utf-8')).get(lang, [])
    except Exception:
        return []
    try:   # 19-12 : mots de la 2e page de Google (11 à 20) et mots partagés par plusieurs pages : une seule page par mot, et ce fichier passe devant
        p = json.load(open(os.path.join(ROOT, '_tools', 'liens_cles_portee.json'), encoding='utf-8')).get(lang, [])
        deja = {m.lower() for m, _ in p}
        d = p + [x for x in d if x[0].lower() not in deja]
    except Exception:
        deja = set()
    try:   # 09-12 : mots des outils gratuits (fichier à part : la carte des mots-clés réécrit liens_cles.json sans les connaître)
        pris = {m.lower() for m, _ in d}
        d = d + [x for x in json.load(open(os.path.join(ROOT, '_tools', 'liens_cles_outils.json'), encoding='utf-8')).get(lang, [])
                 if x[0].lower() not in pris]
    except Exception:
        pass
    out = []
    for mot, url in d:
        if len(mot.split()) < 2 or not os.path.exists(_fichier(url)): continue
        rx = motif(mot)
        if rx: out.append((len(mot), rx, url, _cle(mot), mot.lower() in deja))
    return [(rx, url, cle, devant) for _, rx, url, cle, devant in sorted(out, key=lambda x: -x[0])]


def _deja(url, hrefs):
    bout = url.split('#')[0].rstrip('/').split('/')[-1]
    return any(bout and bout in h for h in hrefs)


EXCLUS = ('ap-prat', 'afaq', 'crumbs', 'ap-list', 'ob-med', 'ob-feat', 'ap-ob', 'ap-links', 'ap-blog', 'pl-blog', 'pl-app',
          'ob-tl', 'ob-road', 'objs', 'mnu', 'mdb', 'ap-shot', 'ob-hub', 'ob-others', 'ap-sons', 'cta',
          'data-sans-liens',   # 23-12 : article invité avec « invite.sans_liens » : seulement les liens de son autrice
          'data-otx')   # 08-12 : panneaux « Outils gratuits » (_tools/outils.py), hors texte de l'article
PANNEAUX = re.compile(r'<(aside|nav)\b[^>]*\bdata-otx\b[^>]*>.*?</\1>', re.S)


def _internes(parts):
    """liens internes déjà dans le texte (paragraphes et listes hors encadrés), vers une autre page du site."""
    pile, n = [], 0
    for p in parts:
        if not p.startswith('<'): continue
        m = re.match(r'<\s*(/)?\s*([a-zA-Z0-9]+)([^>]*)>', p)
        if not m: continue
        tag = m.group(2).lower()
        if tag in VIDES or p.endswith('/>'): continue
        if m.group(1):
            while pile and pile.pop()[0] != tag: pass
            continue
        if tag == 'a':
            tags = {t for t, _ in pile}
            h = re.search(r'href="([^"]+)"', m.group(3))
            if (h and tags & {'p', 'li'} and not any(x in a for _, a in pile for x in EXCLUS)
                    and re.match(r'/(fr|en|es)/', h.group(1)) and not h.group(1).endswith('#extrait')):
                n += 1
        pile.append((tag, m.group(3)))
    return n


PAR_MAX = 2   # 11-12 : règle d'Edouard, 2 liens internes au plus par paragraphe (liens écrits à la main compris)


def _lien_interne(href, url_page):
    """vrai pour un lien vers une autre page du site : adresse /…, relative ou https://meditadream.com/… ; pas une ancre de la
    page elle-même (#…, ou /…/page.html#extrait sur cette page), ni un lien externe, mailto: ou tel:."""
    h = (href or '').strip()
    if not h or h.startswith(('#', 'mailto:', 'tel:', 'javascript:', '//')): return False
    if re.match(r'https?://', h):
        if not re.match(r'https?://(?:www\.)?meditadream\.com(?:/|$)', h): return False
        h = re.sub(r'^https?://(?:www\.)?meditadream\.com', '', h) or '/'
    return h.split('#')[0] != url_page


def _paragraphes(parts, url_page):
    """11-12 : pour chaque morceau de texte, le paragraphe qui le contient (indice de la balise <p> ou <li> ouvrante la plus
    proche, None hors paragraphe) et le nombre de liens internes déjà présents dans chaque paragraphe."""
    pile, par, nb = [], {}, {}
    for k, p in enumerate(parts):
        if p.startswith('<'):
            m = re.match(r'<\s*(/)?\s*([a-zA-Z0-9]+)([^>]*)>', p)
            if not m: continue
            tag = m.group(2).lower()
            if tag in VIDES or p.endswith('/>'): continue
            if m.group(1):
                while pile and pile.pop()[0] != tag: pass
                continue
            if tag == 'a':
                h = re.search(r'href="([^"]*)"', m.group(3))
                q = next((kk for t, kk in reversed(pile) if t in ('p', 'li')), None)
                if q is not None and h and _lien_interne(h.group(1), url_page): nb[q] = nb.get(q, 0) + 1
            pile.append((tag, k))
        else:
            par[k] = next((kk for t, kk in reversed(pile) if t in ('p', 'li')), None)
    return par, nb


def lier(page, lang, url_page, cib):
    """ajoute au plus MAX liens dans le corps de la page (de la balise <article> à la FAQ) ; 11-12 : jamais dans un paragraphe
    (ou un élément de liste) qui a déjà PAR_MAX liens internes, liens ajoutés ici compris."""
    m0 = re.search(r'<article[\s>]', page)
    if not m0: return page, 0
    i = m0.start()
    j = page.find('<section class="afaq">', i)
    j = page.find('</article>', i) if j < 0 else j
    corps = AUTO.sub(r'\1', page[i:j])
    hrefs = [h for h in re.findall(r'href="([^"]+)"', PANNEAUX.sub('', corps)) if not h.endswith('#extrait')]   # 08-12 : un outil du panneau peut aussi être lié dans le texte   # 29-11 : le renvoi d'un extrait (« texte de l'extrait : … ») n'empêche pas le lien du mot-clé
    parts = TAG.split(corps)
    par, nb = _paragraphes(parts, url_page)
    maxi = MAX_LONG if len(re.sub(r'<[^>]+>', ' ', corps).split()) >= 1200 else MAX
    if '/blog/' in url_page:   # 07-12 : jamais plus de TOTAL_BLOG liens internes dans le texte d'un article
        maxi = min(maxi, max(0, TOTAL_BLOG - _internes(parts)))
    textes = '\n'.join(p for p in parts if p and not p.startswith('<'))
    plie = _plie(textes)
    cib = [(rx, url, devant) for rx, url, cle, devant in cib if all(w in plie for w in cle) and rx.search(textes)]   # 18-12 : seulement les mots présents quelque part dans la page (même résultat, plus vite)
    n, faits = 0, set()
    for premiers in (True, False):   # 19-12 : d'abord les mots proches de la première page (liens_cles_portee.json), puis tous les autres
        lot = [(rx, url) for rx, url, devant in cib if devant or not premiers]
        if not lot or n >= maxi: continue
        if not premiers:   # les liens du premier passage sont dans le texte : on redécoupe
            parts = TAG.split(''.join(parts)); par, nb = _paragraphes(parts, url_page)
        pile = []
        for k, p in enumerate(parts):
            if p.startswith('<'):
                m = re.match(r'<\s*(/)?\s*([a-zA-Z0-9]+)([^>]*)>', p)
                if not m: continue
                tag = m.group(2).lower()
                if tag in VIDES or p.endswith('/>'): continue
                if m.group(1):
                    while pile and pile.pop()[0] != tag: pass
                else:
                    pile.append((tag, m.group(3)))
                continue
            if n >= maxi: break
            if not p.strip(): continue
            tags = {t for t, _ in pile}
            if not tags & {'p', 'li'} or tags & INTERDITS: continue
            if any(x in a for _, a in pile for x in EXCLUS): continue
            q = par.get(k)
            if q is not None and nb.get(q, 0) >= PAR_MAX: continue   # 11-12 : paragraphe déjà à 2 liens internes
            for rx, url in lot:
                if url == url_page or url in faits or _deja(url, hrefs): continue
                m = rx.search(p)
                if m:
                    parts[k] = p[:m.start()] + f'<a href="{url}" class="lien-cle">' + p[m.start():m.end()] + '</a>' + p[m.end():]
                    faits.add(url); n += 1
                    if q is not None: nb[q] = nb.get(q, 0) + 1
                    break
    return page[:i] + ''.join(parts) + page[j:], n


def main():
    total, pages = 0, 0
    try:   # 18-12 : liens refusés à la relecture (l'expression a un autre sens dans cette page) : {page: [pages visées]}
        refus = json.load(open(os.path.join(ROOT, '_tools', 'liens_cles_refus.json'), encoding='utf-8'))
    except Exception:
        refus = {}
    for lang in ('fr', 'en', 'es'):
        cib = cibles(lang)
        if not cib: continue
        for dp, dn, fn in os.walk(os.path.join(ROOT, lang)):
            rel = os.path.relpath(dp, ROOT).replace(os.sep, '/')
            if '/formation-' in rel + '/': continue
            for f in sorted(fn):
                if not f.endswith('.html') or f == 'index.html': continue
                ch = os.path.join(dp, f)
                s = open(ch, encoding='utf-8').read()
                if 'http-equiv="refresh"' in s[:4000] or not re.search(r'<article[\s>]', s): continue
                non = refus.get(f'/{rel}/{f}')
                neuf, n = lier(s, lang, f'/{rel}/{f}', [x for x in cib if x[1].split('#')[0] not in non] if non else cib)
                if neuf != s:
                    open(ch, 'w', encoding='utf-8').write(neuf)
                total += n; pages += 1 if n else 0
    print(f'✓ liens internes automatiques (mots-clés) : {total} sur {pages} pages')


if __name__ == '__main__':
    main()
