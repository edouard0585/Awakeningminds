# -*- coding: utf-8 -*-
"""19-12 — liens « Sur le même sujet » en bas de chaque page du site (thèmes, séances, mondes, outils, objectifs, villes), avec les mots que les gens
cherchent vraiment, et questions ajoutées aux pages où la recherche qui les amène n'était écrite nulle part.

_tools/liens_sujet.json = {langue: {adresse: [[page visée, texte du lien], …]}} ; _tools/faq_mots.json = {langue: {adresse: [[question, réponse], …]}}.
Les choix viennent de ~/Documents/seo-meditadream-1912/liens/calcul_liens.py (sujets et textes écrits à la main, langue par langue) et faq_mots.py.
Les articles du blog n'ont rien ici : leur ligne de liens vient de suite.py et leur texte ne change jamais.

retirer() passe AVANT les liens automatiques, main() APRÈS : les deux ne se gênent pas. Idempotent.
main() note aussi la date du dernier changement de ces liens (_tools/liens_sujet_dates.json) et la reporte dans sitemap-blog.xml.
"""
import datetime, hashlib, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://meditadream.com'
E = lambda s: (s or '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
T = {'fr': ('Sur le même sujet', 'Questions fréquentes'), 'en': ('On the same topic', 'Frequently asked questions'), 'es': ('Sobre el mismo tema', 'Preguntas frecuentes')}
STYLE = ('<style id="ls-css">nav.rel-l.ls{clear:both;max-width:860px;margin:34px auto 30px;padding:0 2px}nav.rel-l.ls b{font-family:inherit;letter-spacing:0}'
         'html body nav.rel-l.ls a{display:inline-block;padding:9px 15px;border:1px solid rgba(212,175,106,.3);border-radius:999px;background:none;color:#f3e6c4;'
         'font-size:15px;line-height:1.3;font-weight:400;text-decoration:none;transition:border-color .25s}html body nav.rel-l.ls a:hover{border-color:rgba(212,175,106,.75)}'
         '@media(max-width:720px){nav.rel-l.ls{margin:24px auto 22px;gap:8px}}</style>')
NAV = re.compile(r'<nav class="rel-l ls".*?</nav>', re.S)
CSS = re.compile(r'<style id="ls-css">.*?</style>', re.S)
QA = re.compile(r'<!--fm-->.*?<!--/fm-->', re.S)
SEC = re.compile(r'<!--fs-->.*?<!--/fs-->', re.S)
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
sans = lambda s: re.sub(r'[\s\u00a0\u202f]+', '', s or '').replace('’', "'").lower()


def _lire(nom):
    try: return json.load(open(os.path.join(ROOT, '_tools', nom), encoding='utf-8'))
    except Exception: return {}


def _fichier(url):
    return os.path.join(ROOT, url.lstrip('/') + ('index.html' if url.endswith('/') else ''))


def _pages():
    L, F, P = _lire('liens_sujet.json'), _lire('faq_mots.json'), _lire('liens_sujet_plus.json')   # 20-12 : « plus » = liens écrits à la main vers les pages peu reliées
    for lang, R in _lire('liens_renfort.json').items():   # 20-12 (soir) : pages que Google a cessé de montrer, ou tout près de la première page
        for url, x in R.items():
            vus = {u for u, _ in P.setdefault(lang, {}).get(url, [])}
            P[lang][url] = P[lang].get(url, []) + [y for y in x if y[0] not in vus]
    for lang in ('fr', 'en', 'es'):
        for url in sorted(set(L.get(lang, {})) | set(F.get(lang, {})) | set(P.get(lang, {}))):
            f = _fichier(url)
            if not os.path.exists(f): continue
            liens = L.get(lang, {}).get(url, []); vus = {x[0] for x in liens}
            yield lang, url, f, liens + [x for x in P.get(lang, {}).get(url, []) if x[0] not in vus], F.get(lang, {}).get(url, [])


def _faq_ld(s, ajout, retrait=()):
    """ajoute (ou retire) des questions dans les données structurées FAQPage de la page ; rend (texte, trouvé)."""
    for m in LD.finditer(s):
        if 'FAQPage' not in m.group(2): continue
        j = json.loads(m.group(2)); noeuds = j.get('@graph', [j])
        q = next((x for x in noeuds if x.get('@type') == 'FAQPage'), None)
        if q is None: continue
        liste = q.get('mainEntity') or []
        vus = {sans(x) for x in retrait} | {sans(a) for a, _ in ajout}
        neuf = [x for x in liste if sans(x.get('name')) not in vus]
        neuf += [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in ajout]
        if neuf == liste: return s, True
        q['mainEntity'] = neuf
        return s[:m.start(2)] + json.dumps(j, ensure_ascii=False).replace('</', '<\\/') + s[m.end(2):], True
    return s, False


def retirer():
    for lang, url, f, liens, faq in _pages():
        s = t = open(f, encoding='utf-8').read()
        if 'rel-l ls' not in s and '<!--f' not in s: continue
        t = SEC.sub('', CSS.sub('', NAV.sub('', t)))
        if QA.search(t): t = _faq_ld(QA.sub('', t), [], [q for q, _ in faq])[0]
        if t != s: open(f, 'w', encoding='utf-8').write(t)


def _fin(s, motif):
    """position juste après la section commencée par ce motif (sections non imbriquées sur ces pages), ou -1."""
    i = s.find(motif)
    if i < 0: return -1
    i = s.rfind('<section', 0, i + 9)
    return s.find('</section>', i) + len('</section>')


def _place(s):
    """après la dernière des trois sections de bas de page (questions, articles du thème), sinon avant le partage ou la fin de page."""
    k = max(_fin(s, '<section class="afaq'), _fin(s, '<section class="ap-blog'), _fin(s, 'class="pl-blog'))
    if k > 0: return k
    for x in ('<!--pt--><aside class="pt"', '<aside class="pt"', '</article>', '</main>'):
        k = s.rfind(x)
        if k > 0: return k
    return -1


def main(bb=None):
    retirer()
    D, jour = _lire('liens_sujet_dates.json'), datetime.date.today().isoformat()
    np = nl = nq = 0
    for lang, url, f, liens, faq in _pages():
        s = t = open(f, encoding='utf-8').read()
        if faq:
            h = '<!--fm-->' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(r)}</p></details>' for q, r in faq) + '<!--/fm-->'
            k = _fin(t, '<section class="afaq')
            if k > 0:
                k -= len('</section>'); t = t[:k] + h + t[k:]
                t, ok = _faq_ld(t, faq); assert ok, 'FAQPage absente : ' + url
            else:
                ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for q, r in faq]}
                k = _place(t)
                t = (t[:k] + f'<!--fs--><section class="afaq"><h2>{E(T[lang][1])}</h2>{h.replace("<!--fm-->", "").replace("<!--/fm-->", "")}</section>'
                     f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script><!--/fs-->' + t[k:])
            nq += len(faq)
        bons = [(u, a) for u, a in liens if u != url and os.path.exists(_fichier(u))]
        if bons:
            k = _place(t)
            if k > 0:
                # la section de questions créée ci-dessus se termine par son commentaire : la ligne vient après
                m = re.match(r'(?:<script type="application/ld\+json">.*?</script>)?<!--/fs-->', t[k:], re.S)
                if m: k += m.end()
                t = (t[:k] + STYLE + f'<nav class="rel-l ls" aria-label="{E(T[lang][0])}"><b>{E(T[lang][0])}</b>'
                     + ''.join(f'<a href="{u}">{E(a)}</a>' for u, a in bons) + '</nav>' + t[k:])
                np += 1; nl += len(bons)
        if t != s: open(f, 'w', encoding='utf-8').write(t)
        h = hashlib.md5(json.dumps([bons, faq], ensure_ascii=False).encode()).hexdigest()[:10]
        if D.get(url, [''])[0] != h: D[url] = [h, jour]
    json.dump(D, open(os.path.join(ROOT, '_tools', 'liens_sujet_dates.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
    sm = os.path.join(ROOT, 'sitemap-blog.xml'); x = y = open(sm, encoding='utf-8').read()
    y = re.sub(r'<loc>' + re.escape(BASE) + r'([^<]+)</loc><lastmod>([^<]+)</lastmod>',
               lambda m: f'<loc>{BASE}{m.group(1)}</loc><lastmod>{max(m.group(2), D.get(m.group(1), ["", ""])[1])}</lastmod>', x)
    if y != x: open(sm, 'w', encoding='utf-8').write(y)
    print(f'✓ liens du même sujet : {np} pages du site, {nl} liens · {nq} questions ajoutées')


if __name__ == '__main__':
    main()
