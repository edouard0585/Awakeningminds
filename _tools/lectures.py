# -*- coding: utf-8 -*-
"""07-12 — maillage des pages hors blog : articles du blog choisis À LA MAIN pour le sujet de chaque page.

_tools/lectures.json = {langue: {adresse de la page: [adresses d'articles, du plus lié au moins lié]}}. Les listes peuvent
citer des articles programmés : un article n'apparaît que si sa page existe (il arrive tout seul le jour de sa parution,
chaque publication reconstruisant le site). Jamais un article déjà relié ailleurs dans la page.

- La page a déjà un bloc d'articles (« ap-blog » des catégories et objectifs, « pl-blog » des piliers) : les articles
  choisis passent en tête de ce bloc.
- Sinon (mondes, séances, outils…) : nouveau bloc « Articles du blog sur ce thème » juste avant la FAQ.
Idempotent : les cartes ajoutées portent data-lect et le bloc ajouté id="lectures" ; tout est refait à chaque construction.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_NEUF = 6      # cartes dans un bloc créé
MAX_TOTAL = 12    # cartes dans un bloc existant, après ajout
E = lambda s: (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
T = {'fr': ('Articles du blog sur ce thème', 'Lire l’article', 'Publié le'),
     'en': ('From the blog on this topic', 'Read the article', 'Published'),
     'es': ('Artículos del blog sobre este tema', 'Leer el artículo', 'Publicado el')}
SEC = re.compile(r'<section class="ap-blog" id="lectures">.*?</section>', re.S)
LI = re.compile(r'<li data-lect>.*?</li>', re.S)


def _fichier(url):
    return os.path.join(ROOT, url.lstrip('/') + ('index.html' if url.endswith('/') else ''))


def fiches(bb, lang):
    """{adresse d'article publié: dict(title, desc, img, alt, date)} pour la langue."""
    import blog_fr
    out = {}
    for a in bb.load():
        if not a.get('published'): continue
        img = bb.vignette(a['image'], lang) if a.get('image') is not None and a['image'] in bb.SCHEMA_FILES else None
        alt = bb.HERO_ALTS.get((a.get('image'), lang), a['title'][lang]) if img else ''
        out[f'/{lang}/blog/{a["slug"][lang]}.html'] = dict(title=a['title'][lang], desc=a['desc'][lang], img=img, alt=alt, date=a['published'])
    for a0 in blog_fr.load():
        if not a0.get('published') or (lang != 'fr' and not a0.get(lang)): continue
        a = blog_fr.V(a0, lang); ph = a.get('photo') or a0.get('photo') or {}
        out[f'/{lang}/blog/{a["slug"]}.html'] = dict(title=a.get('seo_title') or a['title'], desc=a['desc'], img=ph.get('vig') or ph.get('src_s') or ph.get('src'),
                                                     alt=ph.get('alt', ''), date=a.get('published') or a0['published'])
    return out


def carte(bb, lang, url, x, pl=False):
    """carte du style du bloc : « ap-blog » (catégories, objectifs, bloc créé) ou « pl-posts » (piliers)."""
    import app_pages
    t, lire, pub = T[lang]
    src = f'/assets/blog/{x["img"]}' if x['img'] else ''
    ti = f' title="{E(x["title"][:70])}"' if pl else ''
    img = (f'<img src="{src}" alt="{E(x["alt"] or x["title"])}"{ti} loading="lazy" decoding="async"{app_pages.dims(src)}>' if src
           else f'<span class="{"noimg" if pl else "ni"}">✦</span>')
    date = bb.fmt_date(x['date'], lang) if x.get('date') else ''
    tx = ' class="tx"' if pl else ''
    return (f'<li data-lect><a href="{url}">{img}<span{tx}><em>{E(pub)} {E(date)}</em><b>{E(x["title"])}</b>'
            f'<span>{E(x["desc"])}</span><i>{E(lire)} →</i></span></a></li>')


def traiter(bb, lang, page_url, choix, F):
    ch = _fichier(page_url)
    if not os.path.exists(ch): return 0
    s0 = open(ch, encoding='utf-8').read()
    s = LI.sub('', SEC.sub('', s0)).replace('<ul class="pl-posts"></ul>', '')
    i = s.find('<main'); j = s.find('</main>', i)
    if i < 0 or j < 0: i, j = 0, len(s)
    deja = {h.split('#')[0] for h in re.findall(r'href="([^"]+)"', s[i:j])}
    arts = [a for a in choix if a in F and a not in deja and os.path.exists(_fichier(a))]
    bloc = re.search(r'<section[^>]*class="(ap-blog|pl-blog)"[^>]*>', s[i:j])
    if bloc:
        pl = bloc.group(1) == 'pl-blog'
        d0 = i + bloc.end(); fin = s.find('</section>', d0)
        m = re.compile(r'<ul class="pl-posts">' if pl else r'<ul[^>]*>').search(s, d0, fin)
        seg = s[d0:fin]; ks = seg.find('<ul class="pl-soon"')
        n_exist = seg[:ks if ks >= 0 else len(seg)].count('<li')   # cartes d'articles publiés déjà dans le bloc
        arts = arts[:max(0, MAX_TOTAL - n_exist)]
        cartes = ''.join(carte(bb, lang, a, F[a], pl) for a in arts)
        if m:
            s = s[:m.end()] + cartes + s[m.end():]
        elif cartes:   # pilier sans article publié de son motif : liste créée avant « À paraître »
            k = s.find('<h3', d0, fin); k = fin if k < 0 else k
            s = s[:k] + f'<ul class="pl-posts">{cartes}</ul>' + s[k:]
    elif arts:
        arts = arts[:MAX_NEUF]
        h = (f'<section class="ap-blog" id="lectures"><h2>{E(T[lang][0])}</h2><ul>'
             + ''.join(carte(bb, lang, a, F[a]) for a in arts) + '</ul></section>')
        k = s.find('<section class="afaq">', i, j)
        if k < 0:
            k = s.rfind('</article>', i, j)
        if k < 0: k = j
        s = s[:k] + h + s[k:]
    if s != s0:
        open(ch, 'w', encoding='utf-8').write(s)
    return len(arts)


def main(bb):
    try:
        D = json.load(open(os.path.join(ROOT, '_tools', 'lectures.json'), encoding='utf-8'))
    except Exception:
        return
    tot, pages = 0, 0
    for lang, d in D.items():
        F = fiches(bb, lang)
        for page_url, choix in d.items():
            n = traiter(bb, lang, page_url, choix, F)
            tot += n; pages += 1 if n else 0
    print(f'✓ articles du blog choisis pour les pages hors blog : {tot} cartes sur {pages} pages')
