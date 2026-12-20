# -*- coding: utf-8 -*-
"""20-12 — pages de renvoi aux anciennes adresses d'articles (redirections.json).

Des publications programmées à l'avance (Facebook, octobre) citent des articles à l'adresse qu'ils portaient avant le changement du 28-11 :
sans page de renvoi, le lecteur tombait sur « page introuvable ». À chaque construction, chaque ancienne adresse renvoie :
  · vers l'article, dès qu'il est en ligne ;
  · sinon vers « repli », une page du site sur le même sujet (le renvoi change tout seul le jour de la parution).
Même modèle que les autres pages-relais du site (objectifs.renvoi) : rafraîchissement immédiat + canonique vers la page visée, hors des
plans du site. Appelé par blog_build.build(). Une ancienne adresse n'est jamais citée dans le site lui-même.
    python3 _tools/redirections.py --liste"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://meditadream.com'
LANGS = ('fr', 'en', 'es')


def fichier(url):
    return ROOT + url + ('index.html' if url.endswith('/') else '')


def cibles():
    """[(langue, ancienne adresse, page visée aujourd'hui, article paru ?)]"""
    J = lambda f: json.load(open(f'{ROOT}/{f}', encoding='utf-8'))
    R = J('_tools/redirections.json'); serie = {a['num']: a for a in J('_queue/articles_fr.json')}; lundi = {a['id']: a for a in J('_queue/articles.json')}
    out = []
    for L in LANGS:
        for ancien, x in R.get(L, {}).items():
            if 'nouveau' in x: slug = x['nouveau']
            elif 'lundi' in x: slug = lundi[x['lundi']]['slug'][L]
            else: a = serie[x['num']]; slug = (a if L == 'fr' else a.get(L) or {}).get('slug')
            url = f'/{L}/blog/{slug}.html'
            paru = bool(slug) and slug != ancien and os.path.exists(fichier(url))
            out.append((L, f'/{L}/blog/{ancien}.html', url if paru else x['repli'], paru))
    return out


def page(L, vers):
    s = open(fichier(vers), encoding='utf-8').read()
    g = lambda rx: (re.search(rx, s, re.S) or [None, ''])[1]
    titre = g(r'<title>(.*?)</title>') or 'MeditaDream'; E = lambda t: html.escape(html.unescape(t), quote=True)
    og = ''.join(f'<meta property="og:{k}" content="{E(v)}">' for k, v in (('title', titre), ('description', g(r'<meta name="description" content="([^"]*)"')), ('image', g(r'<meta property="og:image" content="([^"]+)"')), ('url', BASE + vers)) if v)
    return (f'<!doctype html><html lang="{L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(titre)}</title>'
            f'<link rel="canonical" href="{BASE}{vers}">{og}<meta http-equiv="refresh" content="0; url={vers}"></head>'
            f'<body><p><a href="{vers}">{E(titre)}</a></p></body></html>')


def main():
    n = p = 0
    for L, ancien, vers, paru in cibles():
        if not os.path.exists(fichier(vers)): print(f'⚠ renvoi sans page visée : {ancien} → {vers}'); continue
        h = page(L, vers); f = fichier(ancien)
        if not os.path.exists(f) or open(f, encoding='utf-8').read() != h: open(f, 'w', encoding='utf-8').write(h)
        n += 1; p += paru
    print(f'✓ anciennes adresses d’articles : {n} pages de renvoi ({p} vers l’article paru, {n - p} vers une page du même sujet)')


if __name__ == '__main__':
    if '--liste' in sys.argv: [print('✓' if x[3] else '·', x[1], '→', x[2]) for x in cibles()]
    else: main()
