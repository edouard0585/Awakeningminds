# -*- coding: utf-8 -*-
"""20-12 — complète llms.txt (le résumé du site lu par les assistants) avec les pages que build_site.py ne connaît pas : outils gratuits, articles du blog
rangés par catégorie, villes, page pour les entreprises. Relu à chaque construction du blog : un article y entre le jour de sa parution.
Titre = H1 de la page, texte = méta description. Pages laissées de côté exprès : mentions légales, aide, partenaires.
Idempotent : les parties ajoutées sont retirées puis réécrites. Appelé par blog_build.build()."""
import html, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://meditadream.com'
TITRES = {'en': ('## English', '### Free online tools', '### Blog articles', None, '### Guides, tools and app features'),
          'fr': ('## Français', '### Outils gratuits en ligne', '### Articles du blog', '### Formations à la méditation, ville par ville', '### Guides, outils et fonctions de l’app'),
          'es': ('## Español', '### Herramientas gratis en línea', '### Artículos del blog', None, '### Guías, herramientas y funciones de la app')}
DOSSIER = {'en': 'tools', 'fr': 'outils', 'es': 'herramientas'}
EQUIPES = {'en': '/en/meditation-app-for-teams.html', 'fr': '/fr/meditation-en-entreprise.html', 'es': '/es/app-de-meditacion-para-empresas.html'}


def _t(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def ligne(url):
    """« - [H1](adresse): description », ou None si la page n'existe pas, renvoie ailleurs ou ne doit pas être lue par les moteurs."""
    f = ROOT + url + ('index.html' if url.endswith('/') else '')
    if not os.path.exists(f): return None
    s = open(f, encoding='utf-8').read()
    if 'http-equiv="refresh"' in s[:6000] or re.search(r'<meta name="robots" content="[^"]*noindex', s[:6000]): return None
    h = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S); d = re.search(r'<meta name="description" content="([^"]*)"', s)
    if not h: return None
    h1 = re.sub(r'\s+([,.;:!?])', lambda m: m.group(1) if m.group(1) in ',.' else ' ' + m.group(1), _t(h.group(1))) if url.startswith('/fr/') else re.sub(r'\s+([,.;:!?])', r'\1', _t(h.group(1)))
    return f'- [{h1}]({BASE}{url})' + (f': {_t(d.group(1))}' if d and d.group(1) else '')


def _dossier(d):
    p = f'{ROOT}{d}'
    if not os.path.isdir(p): return []
    return [l for l in (ligne(d + ('' if f == 'index.html' else f)) for f in sorted(os.listdir(p), key=lambda f: (f != 'index.html', f)) if f.endswith('.html')) if l]


def main(bb):
    import blog_hubs
    p = f'{ROOT}/llms.txt'
    if not os.path.exists(p): return
    s = open(p, encoding='utf-8').read(); n = 0
    for L, (langue, outils, blog, villes, guides) in TITRES.items():
        i = s.find(f'\n{langue}\n')
        if i < 0: continue
        j = s.find('\n## ', i + 5); j = len(s) if j < 0 else j
        bloc = s[i:j]
        for t in (outils, blog, villes):   # retirer ce qu'une construction précédente avait ajouté
            if t: bloc = re.sub(r'\n' + re.escape(t) + r'\n.*?(?=\n###? |\Z)', '', bloc, flags=re.S)
        bloc = re.sub(r'\n- \[[^\n]*\]\(' + re.escape(BASE + EQUIPES[L]) + r'\)[^\n]*', '', bloc)
        e = ligne(EQUIPES[L]); fin = f'\n- [Blog]({BASE}/{L}/blog/)'
        if e and fin in bloc: bloc = bloc.replace(fin, '\n' + e + fin); n += 1
        plus = ['', outils, ''] + _dossier(f'/{L}/{DOSSIER[L]}/')
        if villes: plus += ['', villes, ''] + _dossier('/fr/formation-meditation/')
        plus += ['', blog, '']
        by = blog_hubs.items(bb, L); vus = set()
        for g in bb.HUB_ACT[L]:
            h = ligne(blog_hubs.hub_path(L, g))
            if h: plus.append(h)
            for a in by[g]:
                u = f'/{L}/blog/{a[2]["slug"]}.html'
                if u in vus: continue
                vus.add(u); l = ligne(u)
                if l: plus.append('  ' + l)
        for g in blog_hubs.ORDER:   # catégories trop petites pour avoir leur page
            for a in by[g]:
                u = f'/{L}/blog/{a[2]["slug"]}.html'
                if u not in vus:
                    vus.add(u); l = ligne(u)
                    if l: plus.append(l)
        n += sum(1 for x in plus if x.lstrip().startswith('- '))
        bloc = bloc.rstrip('\n') + '\n' + '\n'.join(plus) + '\n'
        s = s[:i] + bloc + s[j:]
    s = re.sub(r'\n{3,}', '\n\n', s)
    if s != open(p, encoding='utf-8').read(): open(p, 'w', encoding='utf-8').write(s)
    print(f'✓ llms.txt : {n} pages ajoutées (outils, articles, villes, entreprises)')
