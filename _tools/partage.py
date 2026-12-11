"""Partage d'une page sur les réseaux sociaux (11-12-2026, demande d'Edouard : « mettre la possibilité à l'utilisateur de
partager les outils, articles de blogs, pages, ... sur ses réseaux sociaux !! »).
Appelé par seo_medias.py (passe finale) sur chaque page indexable : une rangée de boutons (Facebook, X, LinkedIn, WhatsApp,
Pinterest, Telegram, e-mail, copie du lien, partage du téléphone). De simples liens vers les pages de partage des réseaux :
aucun script tiers, aucun cookie, rien n'est envoyé tant que le visiteur ne clique pas. Script : /assets/partage.js (copie,
partage natif, feuille de partage des résultats des outils). Emplacement : repère <!--pt-ici--> posé par la page (outils),
sinon fin du texte d'un article, sinon fin de <main>, sinon avant le pied de page.
Pictogrammes des marques : Simple Icons (CC0)."""
import html, re
from urllib.parse import quote

import reseaux

BLOC = re.compile(r'<!--pt-->.*?<!--/pt-->', re.S)
CSS_RE = re.compile(r'<style id="pt-css">.*?</style>', re.S)
JS_RE = re.compile(r'<script src="/assets/partage\.js[^"]*" defer></script>')
ICI = '<!--pt-ici-->'
VERSION = '1112'

T = {
    'fr': {'page': 'Partager cette page', 'article': 'Partager cet article', 'outil': 'Partager cet outil', 'aria': 'Partager',
           'sur': 'Partager sur {r}', 'mail': 'Envoyer par e-mail', 'copie': 'Copier le lien', 'ok': 'Lien copié',
           'natif': 'Plus d’options de partage',
           'inv': {'page': 'Fais-la découvrir à tes proches.', 'article': 'Fais-le découvrir à tes proches.', 'outil': 'Fais-le découvrir à tes proches.'}},
    'en': {'page': 'Share this page', 'article': 'Share this article', 'outil': 'Share this tool', 'aria': 'Share',
           'sur': 'Share on {r}', 'mail': 'Send by email', 'copie': 'Copy link', 'ok': 'Link copied',
           'natif': 'More sharing options',
           'inv': {'page': 'Pass it on to someone who needs it.', 'article': 'Pass it on to someone who needs it.', 'outil': 'Pass it on to someone who needs it.'}},
    'es': {'page': 'Compartir esta página', 'article': 'Compartir este artículo', 'outil': 'Compartir esta herramienta', 'aria': 'Compartir',
           'sur': 'Compartir en {r}', 'mail': 'Enviar por correo', 'copie': 'Copiar el enlace', 'ok': 'Enlace copiado',
           'natif': 'Más opciones para compartir',
           'inv': {'page': 'Compártela con quien la necesite.', 'article': 'Compártelo con quien lo necesite.', 'outil': 'Compártela con quien la necesite.'}},
}

ICONE = dict(reseaux.ICONE)
ICONE['x'] = 'M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z'
ICONE['whatsapp'] = ('M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075'
                     '-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298'
                     '.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074'
                     '-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227'
                     ' 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87'
                     ' 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03'
                     ' 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157'
                     ' 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821'
                     ' 11.821 0 00-3.48-8.413Z')
ICONE['telegram'] = ('M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023'
                     '.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46'
                     '-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174'
                     '-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789'
                     '.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z')
TRAIT = {   # pictogrammes au trait (viewBox 24)
    'mail': '<rect x="3" y="5.5" width="18" height="13" rx="2.2"/><path d="M3.8 7l8.2 6.2L20.2 7"/>',
    'lien': '<path d="M10.2 13.8a4.2 4.2 0 0 0 6 0l3.1-3.1a4.2 4.2 0 0 0-6-6l-1.2 1.2"/><path d="M13.8 10.2a4.2 4.2 0 0 0-6 0l-3.1 3.1a4.2 4.2 0 0 0 6 6l1.2-1.2"/>',
    'natif': '<circle cx="17.5" cy="5.5" r="2.6"/><circle cx="6.5" cy="12" r="2.6"/><circle cx="17.5" cy="18.5" r="2.6"/><path d="M8.8 10.7l6.4-3.9M8.8 13.3l6.4 3.9"/>',
}
RESEAUX = [   # (clé, nom affiché, adresse de partage ; {u} adresse, {t} titre, {i} image)
    ('facebook', 'Facebook', 'https://www.facebook.com/sharer/sharer.php?u={u}'),
    ('x', 'X', 'https://twitter.com/intent/tweet?text={t}&url={u}'),
    ('linkedin', 'LinkedIn', 'https://www.linkedin.com/sharing/share-offsite/?url={u}'),
    ('whatsapp', 'WhatsApp', 'https://wa.me/?text={t}%20{u}'),
    ('pinterest', 'Pinterest', 'https://pinterest.com/pin/create/button/?url={u}&media={i}&description={t}'),
    ('telegram', 'Telegram', 'https://t.me/share/url?url={u}&text={t}'),
]

CSS = ('<style id="pt-css">'
       '.pt{box-sizing:border-box;max-width:860px;margin:34px auto;padding:0 20px}'
       '.pt-in{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px 22px;padding:18px 22px;border-radius:20px;'
       'border:1px solid rgba(212,175,106,.3);background:linear-gradient(135deg,rgba(212,175,106,.10),rgba(255,255,255,.02))}'
       '.pt .pt-t{margin:0!important;display:flex;flex-direction:column;gap:3px;min-width:0}'
       '.pt-t b{font:600 21px/1.15 "Cormorant Garamond",Georgia,serif;color:#fff7e8}'
       '.pt-t span{font:14px/1.4 "Avenir Next","Segoe UI",system-ui,sans-serif;color:var(--muted,#B8B1C9)}'
       '.pt .pt-l,.pt-fb .pt-l{display:flex;flex-wrap:wrap;gap:9px;margin:0!important;padding:0!important;list-style:none}'
       '.pt .pt-l li,.pt-fb .pt-l li{margin:0!important;padding:0!important;line-height:0;list-style:none}.pt-l li::before,.pt-l li::marker{content:none;display:none}'
       '.pt-l a,.pt-l button{display:inline-flex;align-items:center;justify-content:center;width:42px;height:42px;box-sizing:border-box;margin:0;padding:0;border-radius:50%;'
       'border:1px solid rgba(212,175,106,.38);background:rgba(255,255,255,.04);color:var(--ink,#ECE6DA)!important;cursor:pointer;text-decoration:none!important;'
       'transition:background .15s,border-color .15s,color .15s,transform .15s;font:inherit}'
       '.pt-l svg{width:19px;height:19px;display:block}'
       '.pt-l a:hover,.pt-l a:focus-visible,.pt-l button:hover,.pt-l button:focus-visible{transform:translateY(-2px);color:#fff!important;border-color:var(--pt-c,#D4AF6A);background:var(--pt-c,#D4AF6A)}'
       '.pt-l button:hover,.pt-l button:focus-visible,.pt-l .pt-mail:hover,.pt-l .pt-mail:focus-visible{color:#141020!important}'
       '.pt-l .pt-facebook{--pt-c:#1877F2}.pt-l .pt-x{--pt-c:#000}.pt-l .pt-linkedin{--pt-c:#0A66C2}.pt-l .pt-whatsapp{--pt-c:#25D366}'
       '.pt-l .pt-pinterest{--pt-c:#E60023}.pt-l .pt-telegram{--pt-c:#26A5E4}'
       '.pt-l .pt-x:hover,.pt-l .pt-x:focus-visible{border-color:#e7e9ea}'
       '.pt-ok{position:fixed;left:50%;bottom:22px;z-index:120;transform:translate(-50%,20px);opacity:0;pointer-events:none;padding:11px 18px;border-radius:999px;'
       'background:#1d1830;border:1px solid rgba(212,175,106,.5);color:#fff7e8;font:600 14px/1.2 "Avenir Next","Segoe UI",system-ui,sans-serif;transition:opacity .2s,transform .2s}'
       '.pt-ok.on{opacity:1;transform:translate(-50%,0)}'
       '.pt-f{position:fixed;inset:0;z-index:130;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(6,5,14,.72);backdrop-filter:blur(4px)}'
       '.pt-f[hidden]{display:none}'
       '.pt-fb{position:relative;width:min(100%,460px);box-sizing:border-box;padding:24px 22px 20px;border-radius:22px;border:1px solid rgba(212,175,106,.4);'
       'background:linear-gradient(160deg,#1f1a33,#120f20);box-shadow:0 30px 80px -20px rgba(0,0,0,.9);color:var(--ink,#ECE6DA)}'
       '.pt-fb h2{margin:0 40px 6px 0;font:600 25px/1.15 "Cormorant Garamond",Georgia,serif;color:#fff7e8}'
       '.pt-fb p{margin:0 0 16px;font:14.5px/1.5 "Avenir Next","Segoe UI",system-ui,sans-serif;color:var(--muted,#B8B1C9)}'
       '.pt-fb .pt-l{gap:10px}.pt-fb .pt-x0{position:absolute;top:14px;right:14px;width:36px;height:36px;border-radius:50%;border:1px solid rgba(255,255,255,.18);'
       'background:none;color:#fff7e8;font:22px/1 system-ui,sans-serif;cursor:pointer}'
       '@media(max-width:600px){.pt-in{padding:16px}.pt-l{gap:8px}.pt-l a,.pt-l button{width:40px;height:40px}'
       '.pt-f{align-items:flex-end;padding:0}.pt-fb{width:100%;border-radius:22px 22px 0 0;padding-bottom:calc(20px + env(safe-area-inset-bottom,0px))}}'
       '@media(prefers-reduced-motion:reduce){.pt-l a,.pt-l button,.pt-ok{transition:none}}'
       '@media print{.pt{display:none}}'
       '</style>')


def _meta(s, k):
    m = re.search(r'<meta (?:property|name)="' + re.escape(k) + r'" content="([^"]*)"', s)
    return html.unescape(m.group(1)) if m else ''


def _canon(s):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    return m.group(1) if m else ''


def _svg(k):
    if k in TRAIT:
        return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" '
                f'aria-hidden="true" focusable="false">{TRAIT[k]}</svg>')
    return f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="{ICONE[k]}"/></svg>'


def genre(r):
    """'outil', 'article' ou 'page' selon l'adresse du fichier."""
    r = r.replace('\\', '/')
    if re.match(r'(fr/outils|en/tools|es/herramientas)/[^/]+\.html$', r) and not r.endswith('index.html'): return 'outil'
    if re.match(r'(fr|en|es)/blog/[^/]+\.html$', r) and not r.endswith('index.html'): return 'article'
    return 'page'


def bloc(l, url, titre, image, g):
    t = T[l]
    E = lambda x: html.escape(x, quote=True)
    u, ti, im = quote(url, safe=''), quote(titre, safe=''), quote(image, safe='')
    lis = ''
    for k, n, modele in RESEAUX:
        if k == 'pinterest' and not image: continue
        h = modele.format(u=u, t=ti, i=im)
        lab = t['sur'].format(r=n)
        lis += (f'<li><a class="pt-{k}" href="{E(h)}" target="_blank" rel="noopener nofollow" data-pt="{k}" title="{E(lab)}" '
                f'aria-label="{E(lab)}">{_svg(k)}</a></li>')
    mail = 'mailto:?subject=' + ti + '&body=' + ti + '%0A%0A' + u
    lis += (f'<li><a class="pt-mail" href="{E(mail)}" data-pt="email" title="{E(t["mail"])}" aria-label="{E(t["mail"])}">{_svg("mail")}</a></li>'
            f'<li><button type="button" class="pt-copie" data-pt-copie title="{E(t["copie"])}" aria-label="{E(t["copie"])}">{_svg("lien")}</button></li>'
            f'<li hidden data-pt-natif-li><button type="button" class="pt-natif" data-pt-natif title="{E(t["natif"])}" aria-label="{E(t["natif"])}">{_svg("natif")}</button></li>')
    invite = t['inv'][g]
    return (f'<!--pt--><aside class="pt" aria-label="{E(t["aria"])}" data-pt-url="{E(url)}" data-pt-titre="{E(titre)}" data-pt-ok="{E(t["ok"])}">'
            f'<div class="pt-in"><p class="pt-t"><b>{E(t[g])}</b><span>{E(invite)}</span></p><ul class="pt-l">{lis}</ul></div></aside><!--/pt-->')


def _place(s, g):
    """Indice où poser la rangée."""
    i = s.find(ICI)
    if i >= 0: return i
    if g == 'article':
        a = s.find('<article class="post"')
        if a >= 0:
            fin = s.find('</article>', a)
            cands = [s.find(x, a) for x in ('<aside class="ap-prat"', '<section class="ap-ext"', '<aside class="otp"', '<section class="afaq"', '<section class="rel"')]
            cands = [c for c in cands if 0 <= c < (fin if fin >= 0 else len(s))]
            if cands: return min(cands)
    i = s.rfind('</main>')
    if i >= 0: return i
    i = s.rfind('<footer')
    return i


def ajoute(s, l, r, indexable=True):
    """Pose (ou repose) la rangée de partage, son style et son script ; l'enlève des pages non indexables."""
    s = BLOC.sub('', s); s = CSS_RE.sub('', s); s = JS_RE.sub('', s)
    if not indexable or l not in T or r.replace('\\', '/') == 'index.html': return s
    url = _canon(s)
    if not url: return s
    titre = _meta(s, 'og:title') or (re.search(r'<title>(.*?)</title>', s, re.S) or [None, ''])[1]
    titre = html.unescape(re.sub(r'\s+', ' ', titre)).strip()
    image = _meta(s, 'og:image')
    i = _place(s, genre(r))
    if i < 0 or '</head>' not in s or '</body>' not in s: return s
    s = s[:i] + bloc(l, url, titre, image, genre(r)) + s[i:]
    s = s.replace('</head>', CSS + '</head>', 1)
    j = s.rfind('</body>')
    return s[:j] + f'<script src="/assets/partage.js?v={VERSION}" defer></script>' + s[j:]
