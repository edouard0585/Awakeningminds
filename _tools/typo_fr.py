# -*- coding: utf-8 -*-
"""29-11 (audit final du 28-11) — apostrophe typographique ’ dans tout le texte LU des pages françaises.

Le site écrit l'apostrophe ’ en français ; des textes venus d'ailleurs (fiches de l'app, textes des extraits, anciens articles du
lundi, textes alternatifs partagés) gardaient l'apostrophe droite '. Cette passe, la dernière de la construction (blog_build.build),
la remplace entre deux lettres, et seulement là où un lecteur la voit ou l'entend :
  · le texte entre les balises (sauf <script>, <style>, <code>, <pre>) ;
  · les attributs alt, title, aria-label, placeholder ;
  · le contenu des balises <meta> description, og:title, og:description, og:image:alt, twitter:* ;
  · dans les données structurées (JSON-LD), les valeurs des champs de texte (name, description, headline, text, caption,
    transcript, keywords…), jamais une adresse ni un identifiant.
Jamais de code, d'adresse, de nom de fichier ni d'attribut technique. Idempotente.
27-12 — et les espaces insécables du français, dans le texte entre les balises (jamais dans <title>) : devant : ; ? ! » et après «,
comme les guides le font déjà (piliers.py). Sur un téléphone, une ligne ne commence plus par un signe tout seul. Stdlib seule (actions GitHub).
    python3 _tools/typo_fr.py            → corrige les pages de fr/
    typo_fr.corrige_html(texte)          → même règle pour un fragment HTML (sources des articles)
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_L = 'A-Za-zÀ-ÖØ-öø-ÿŒœ'
APOS = re.compile(rf"(?<=[{_L}])(?:'|&#x27;|&#39;|&apos;)(?=[{_L}])")
APOS_JSON = re.compile(rf"(?<=[{_L}])'(?=[{_L}])")
ATTRS = ('alt', 'title', 'aria-label', 'placeholder')
META = ('description', 'og:title', 'og:description', 'og:image:alt', 'twitter:title', 'twitter:description', 'twitter:image:alt')
CHAMPS_LD = ('name', 'description', 'headline', 'alternativeHeadline', 'text', 'caption', 'transcript', 'keywords', 'abstract',
             'articleSection')
TAG = re.compile(r'(<!--.*?-->|<[^>]+>)', re.S)
LD_CHAMP = re.compile(r'("(?:' + '|'.join(CHAMPS_LD) + r')"\s*:\s*")((?:[^"\\]|\\.)*)(")')


def _texte(s):
    return APOS.sub('’', s)


INSEC = ((re.compile(r'(?<!\s) (?=[:»])'), '\u00a0'), (re.compile(r'(?<!\s) (?=[;!?])'), '\u202f'), (re.compile(r'« (?!\s)'), '«\u00a0'))


def _espaces(s):
    for motif, par in INSEC: s = motif.sub(par, s)
    return s


def _balise(t):
    """attributs lus d'une balise ouvrante ; le reste (href, src, class, data-*, JavaScript) ne bouge pas."""
    if t.startswith('<!') or t.startswith('</'): return t
    m = re.match(r'<\s*([a-zA-Z0-9]+)', t)
    if not m: return t
    nom = m.group(1).lower()
    def attr(a, t):
        return re.sub(r'(\s' + re.escape(a) + r'=")([^"]*)(")', lambda x: x.group(1) + _texte(x.group(2)) + x.group(3), t)
    for a in ATTRS: t = attr(a, t)
    if nom == 'meta':
        cle = re.search(r'\s(?:name|property)="([^"]+)"', t)
        if cle and cle.group(1) in META: t = attr('content', t)
    return t


def _ld(js):
    return LD_CHAMP.sub(lambda m: m.group(1) + APOS_JSON.sub('’', m.group(2)) + m.group(3), js)


BLOC = re.compile(r'(<(script|style|textarea|pre|code)\b[^>]*>)(.*?)(</\2\s*>)', re.S | re.I)


APOS_BALISE = re.compile(rf"(?<=[{_L}])(?:'|&#x27;|&#39;|&apos;)(?=</?(?:a|b|i|u|em|strong|span|abbr|cite|q|mark)\b[^>]*>[{_L}])")


def _hors_blocs(s):
    s = APOS_BALISE.sub('’', s)   # « l'<b>amygdale</b> » : l'apostrophe touche une balise de mise en forme
    parts = TAG.split(s)
    for k, p in enumerate(parts):
        if not p: continue
        if p.startswith('<'): parts[k] = _balise(p)
        elif k and parts[k - 1].lower().startswith('<title'): parts[k] = _texte(p)
        else: parts[k] = _espaces(_texte(p))
    return ''.join(parts)


def corrige_html(h):
    """le contenu des <script>, <style>, <pre>, <code>, <textarea> est découpé d'abord (un « < » dans du JavaScript ne trompe pas
    le découpage) ; seul le JSON-LD y est relu, champ de texte par champ de texte."""
    out, i = [], 0
    for m in BLOC.finditer(h):
        out.append(_hors_blocs(h[i:m.start()]))
        ouv, contenu = m.group(1), m.group(3)
        if m.group(2).lower() == 'script' and 'application/ld+json' in ouv: contenu = _ld(contenu)
        out.append(_balise(ouv) + contenu + m.group(4))   # attributs lus de la balise ouvrante (placeholder d'un <textarea>…)
        i = m.end()
    out.append(_hors_blocs(h[i:]))
    return ''.join(out)


def main():
    n_pages = 0
    for dp, dn, fn in os.walk(os.path.join(ROOT, 'fr')):
        for f in fn:
            if not f.endswith('.html'): continue
            ch = os.path.join(dp, f)
            s = open(ch, encoding='utf-8').read()
            s2 = corrige_html(s)
            if s2 != s:
                open(ch, 'w', encoding='utf-8').write(s2)
                n_pages += 1
    print(f'✓ apostrophes et espaces insécables (pages françaises) : {n_pages} page(s) retouchée(s)')


if __name__ == '__main__':
    main()
