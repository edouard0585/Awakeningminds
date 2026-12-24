# -*- coding: utf-8 -*-
"""19-12 — « À lire ensuite » en bas de chaque article du blog : trois articles DU MÊME SUJET et une ligne de quatre liens vers les pages
du site qui vont avec (séances, guides, outils). Avant : trois cartes choisies d'après le numéro de l'article, souvent sans rapport.

_tools/suite.json = {langue: {adresse de l'article: {"a": [articles, du plus proche au plus lointain], "l": [[page, texte du lien], …]}}}.
Il couvre aussi les articles programmés : une carte ou un lien n'apparaît que si sa page existe (chaque publication reconstruit le site).
Les choix viennent de ~/Documents/seo-meditadream-1912/liens/suite_calcul.py (sujets et textes de liens écrits à la main, langue par langue).
Un article absent du fichier garde le bloc de blog_build.py / blog_fr.py. Idempotent : le bloc est refait à chaque construction.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda s: (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
T = {'fr': ('À lire ensuite', 'Sur le même sujet'), 'en': ('Read next', 'On the same topic'), 'es': ('Para seguir leyendo', 'Sobre el mismo tema')}
REL = re.compile(r'<section class="rel">.*?</section>', re.S)
CARTES, LIENS = 3, 4


def _fichier(url):
    return os.path.join(ROOT, url.lstrip('/') + ('index.html' if url.endswith('/') else ''))


def bloc(lang, x, F, titre, bb):
    cartes = [a for a in x.get('a', []) if a in F and os.path.exists(_fichier(a))][:CARTES]
    if not cartes: return ''
    h = f'<section class="rel"><h2>{E(titre)}</h2><ul class="rel-grid">'
    for a in cartes:
        f = F[a]
        img = (bb.avec_carree(f'<img src="../../assets/blog/{f["img"]}" alt="" loading="lazy" width="640" height="400">', f['img'], 720) if f.get('img') else '<span class="n">✦</span>')
        h += f'<li><a href="{a.split("/")[-1]}">{img}<h3>{E(f["title"])}</h3></a></li>'
    h += '</ul>'
    liens = [(u, t) for u, t in x.get('l', []) if u not in cartes and os.path.exists(_fichier(u))][:LIENS]
    if liens:
        h += f'<nav class="rel-l" aria-label="{E(T[lang][1])}"><b>{E(T[lang][1])}</b>' + ''.join(f'<a href="{u}">{E(t)}</a>' for u, t in liens) + '</nav>'
    return h + '</section>'


def main(bb):
    try:
        D = json.load(open(os.path.join(ROOT, '_tools', 'suite.json'), encoding='utf-8'))
    except Exception:
        return
    import lectures
    n = c = l = 0
    for lang, d in D.items():
        F = lectures.fiches(bb, lang)
        for url, x in d.items():
            ch = _fichier(url)
            if url not in F or not os.path.exists(ch): continue
            s = open(ch, encoding='utf-8').read()
            m = REL.search(s)
            titre = re.search(r'<h2>(.*?)</h2>', m.group(0)).group(1) if m else E(T[lang][0])
            h = bloc(lang, x, F, titre.replace('&amp;', '&'), bb)
            if not h: continue
            if m: t = s[:m.start()] + h + s[m.end():]
            else:
                k = s.rfind('</article></main>')
                if k < 0: continue
                t = s[:k] + h + s[k:]
            n += 1; c += h.count('<li>'); l += h.count('<a href="/')
            if t != s: open(ch, 'w', encoding='utf-8').write(t)
    print(f'✓ suite de lecture des articles : {n} articles, {c} cartes du même sujet, {l} liens vers les pages du site')
