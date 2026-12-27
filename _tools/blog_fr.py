#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Articles du blog écrits en français seulement (file `_queue/articles_fr.json`).

Chaque entrée : num, slug, title (h1), seo_title, desc, kw, group, publish_at (heure de Paris),
published (date ou null), photo, schemas [{src, alt}], insert {src, alt} | null, faq, sources.
Le corps est dans `_queue/sections/fr-blog/<num>.html` (titres h2.sec numérotés).
Pages produites : fr/blog/<slug>.html — pas de version anglaise ni espagnole, donc hreflang fr seul.
Appelé par blog_build.build() ; stdlib uniquement (GitHub Actions).
"""
import json, os, re, html
from datetime import datetime, timedelta, timezone

E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = f'{ROOT}/_queue/articles_fr.json'

GROUP_LABEL_EN = {
    'bases': 'Meditation practice', 'energie': 'Energy and chakras', 'transe': 'Trance and consciousness',
    'psy': 'Emotions and inner life', 'sommeil': 'Sleep and dreams', 'lieux': 'Places, myths and wisdom',
    'chamanisme': 'Shamanism', 'vie': 'Meditation in daily life', 'astral': 'Astral travel and signs',
}
GROUP_LABEL_ES = {
    'bases': 'Práctica de la meditación', 'energie': 'Energía y chakras', 'transe': 'Trance y conciencia',
    'psy': 'Emociones y vida interior', 'sommeil': 'Sueño y sueños', 'lieux': 'Lugares, mitos y sabiduría',
    'chamanisme': 'Chamanismo', 'vie': 'Meditación en el día a día', 'astral': 'Viaje astral y señales',
}
SEC = {'fr': 'Partie', 'en': 'Part', 'es': 'Parte'}
LBL = {'fr': dict(toc='Dans cet article', src='Sources'), 'en': dict(toc='In this article', src='Sources'),
       'es': dict(toc='En este artículo', src='Fuentes')}
GROUP_LABEL = {
    'bases': 'Pratique de la méditation', 'energie': 'Énergie et chakras', 'transe': 'Transe et conscience',
    'psy': 'Émotions et vie intérieure', 'sommeil': 'Sommeil et rêves', 'lieux': 'Lieux, mythes et sagesse',
    'chamanisme': 'Chamanisme', 'vie': 'Méditation au quotidien', 'astral': 'Voyage astral et signes',
}

CSS_FR = """
article.invite .inv-mast{margin:16px auto 20px;max-width:420px}
article.invite .inv-kicker{display:block;font-family:'Avenir Next','Segoe UI',sans-serif;font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--gold);margin-bottom:12px}
article.invite .inv-kicker::before,article.invite .inv-kicker::after{content:'';display:inline-block;width:30px;height:1px;background:rgba(212,175,106,.6);vertical-align:middle;margin:0 12px}
article.invite .inv-logo{display:block;background:#fff;border-radius:22px;padding:14px 22px;box-shadow:0 0 0 1px rgba(212,175,106,.55),0 0 0 6px rgba(212,175,106,.08),0 22px 54px -24px rgba(212,175,106,.55)}
article.invite .inv-logo img{display:block;width:100%;height:auto;margin:0;border:0;border-radius:0}
article.invite h1{text-wrap:balance}
article.invite .inv-banner{margin:6px 0 26px;border-radius:20px;overflow:hidden;box-shadow:0 0 0 1px rgba(212,175,106,.3),0 26px 60px -30px rgba(0,0,0,.9)}
article.invite .inv-banner img{display:block;width:100%;height:auto;aspect-ratio:1600/596;margin:0;border:0;border-radius:0}
article.invite p.lead{font-family:'Cormorant Garamond','Cormorant Fallback',Georgia,serif;font-style:italic;font-size:24px;line-height:1.4;text-align:center;color:var(--ink);max-width:640px;margin:0 auto 28px}
article.invite .body>p:first-child::first-letter{float:left;font-family:'Cormorant Garamond','Cormorant Fallback',Georgia,serif;font-size:66px;line-height:.86;padding:6px 10px 0 0;color:var(--gold)}
article.post .body ol.inv-frise{list-style:none;margin:16px 0 22px;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
article.post .body ol.inv-frise li{list-style:none;border:1px solid rgba(212,175,106,.35);border-radius:16px;padding:14px 18px;background:linear-gradient(135deg,rgba(212,175,106,.10),rgba(212,175,106,.02));margin:0}
article .inv-frise time{display:block;font-family:'Cormorant Garamond','Cormorant Fallback',Georgia,serif;font-size:24px;color:var(--gold);margin-bottom:2px}
article .inv-frise span{font-family:'Avenir Next','Segoe UI',sans-serif;font-size:14px;color:var(--muted)}
article .inv-citation{margin:30px 0 8px;padding:22px 26px 22px 70px;position:relative;border:1px solid rgba(212,175,106,.32);border-radius:18px;background:linear-gradient(135deg,rgba(212,175,106,.13),rgba(212,175,106,.02))}
article .inv-citation::before{content:'“';position:absolute;left:20px;top:4px;font-family:'Cormorant Garamond',Georgia,serif;font-size:78px;line-height:1;color:var(--gold)}
article .inv-citation p{margin:0;font-family:'Cormorant Garamond','Cormorant Fallback',Georgia,serif;font-style:italic;font-size:24px;line-height:1.4;color:#fff7e8}
article.post .body ul.inv-dims{list-style:none;display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 20px;padding:0}
article.post .body ul.inv-dims li::before{content:none;display:none}
article.post .body ul.inv-dims li{list-style:none;line-height:1.4;margin:0;font-family:'Avenir Next','Segoe UI',sans-serif;font-size:13.5px;color:var(--ink);border:1px solid rgba(212,175,106,.45);border-radius:99px;padding:6px 14px;background:rgba(212,175,106,.07)}
article .inv-fin{margin:28px 0 0;padding:20px 24px;text-align:center;border-top:1px solid rgba(212,175,106,.3);border-bottom:1px solid rgba(212,175,106,.3);font-family:'Cormorant Garamond','Cormorant Fallback',Georgia,serif;font-size:22px;line-height:1.45;color:var(--ink)}
article .inv-fin b{display:block;color:var(--gold);font-weight:500;font-size:25px;line-height:1.3;margin-bottom:6px}
.inv-auteur{display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:6px 16px;align-items:center;margin:30px 0 12px;padding:18px 22px;border:1px solid rgba(212,175,106,.4);border-radius:20px;background:rgba(255,255,255,.03)}
.inv-av{width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#fff;color:#111;font-family:'Avenir Next','Segoe UI',sans-serif;font-weight:700;font-size:17px;letter-spacing:.04em;box-shadow:0 0 0 3px rgba(212,175,106,.5)}
.inv-auteur b{display:block;font-family:'Cormorant Garamond','Cormorant Fallback',Georgia,serif;font-size:22px;font-weight:500;color:#fff7e8}
.inv-auteur div span{font-family:'Avenir Next','Segoe UI',sans-serif;font-size:13.5px;color:var(--muted)}
.inv-auteur .inv-btn{font-family:'Avenir Next','Segoe UI',sans-serif;font-size:14px;font-weight:600;color:#1a1408;background:linear-gradient(135deg,#e9cf95,#d4af6a);border-radius:99px;padding:10px 18px;text-decoration:none;white-space:nowrap}
.inv-auteur .inv-btn:hover{filter:brightness(1.08)}
.inv-auteur small{grid-column:2/-1;font-family:'Avenir Next','Segoe UI',sans-serif;font-size:12.5px;color:var(--dim)}
@media(max-width:600px){article.post .body ol.inv-frise{grid-template-columns:1fr}article .inv-citation{padding-left:56px}article .inv-citation p{font-size:21px}
.inv-auteur{grid-template-columns:auto minmax(0,1fr)}.inv-auteur .inv-btn{grid-column:1/-1;text-align:center}.inv-auteur small{grid-column:1/-1;text-align:center}}
article .hero-photo{margin:4px 0 24px}
article .hero-photo img{width:100%;aspect-ratio:1376/768;object-fit:cover;margin:0;border-radius:18px}
article h2.sec{display:flex;align-items:baseline;gap:12px;border-bottom:1px solid rgba(212,175,106,.28);padding-bottom:10px;margin:42px 0 16px}
article h2.sec .num{font-family:'Avenir Next','Segoe UI',sans-serif;font-size:14px;color:var(--gold);border:1.5px solid var(--gold);border-radius:50%;min-width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;transform:translateY(-3px)}
article h3{font-size:21px;margin:22px 0 8px}
article p.key{color:var(--ink);background:linear-gradient(90deg,rgba(212,175,106,.10),rgba(212,175,106,0));border-left:3px solid var(--gold);border-radius:0 12px 12px 0;padding:10px 16px;margin:16px 0}
article figure.schema img{background:#fff;border-color:rgba(212,175,106,.3)}
article figure.illus{max-width:440px;margin:26px auto}
article figure.illus img{width:100%}
article figure.illus figcaption,article figure.schema figcaption{text-align:center}
article figure.video video{width:100%;border-radius:14px;border:1px solid var(--line);background:#000;display:block}
article figure.photo img{width:100%}
article .tbl{overflow-x:auto;margin:14px 0 20px;border:1px solid var(--line);border-radius:14px}
article table{border-collapse:collapse;width:100%;font-family:'Avenir Next','Segoe UI',sans-serif;font-size:14.5px}
article th{background:rgba(212,175,106,.12);color:var(--gold);text-align:left;padding:10px 12px;font-weight:600}
article td{color:var(--muted);padding:9px 12px;border-top:1px solid var(--line);vertical-align:top}
.sources{margin:30px 0 0;padding:16px 20px;border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.02)}
.sources b{display:block;color:var(--gold);font-size:13px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:8px;font-family:'Avenir Next',sans-serif}
.sources ul{margin:0;padding-left:18px}
.sources li{font-size:13.5px;color:var(--dim);margin:5px 0;line-height:1.55}
.cat{display:inline-block;font-family:'Avenir Next',sans-serif;font-size:11.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--gold);border:1px solid rgba(212,175,106,.4);border-radius:99px;padding:3px 11px;margin-bottom:12px}
"""

# 07-12 : article invité sans logo, avec signature sous le titre, photo en tête (entière, avec son crédit) ou photo de profil dans la
# carte de l'auteur. Ces règles ne sont écrites que dans les pages de ces articles : aucune autre page du blog ne change.
CSS_INV = """
article.invite .inv-mast.seul{margin-bottom:10px}
article.invite .inv-mast.seul .inv-kicker{margin-bottom:0}
article.invite .inv-par{font-family:'Cormorant Garamond','Cormorant Fallback',Georgia,serif;font-style:italic;font-size:20px;line-height:1.4;color:var(--muted);margin:-4px 0 14px}
article.invite .hero-photo img{aspect-ratio:auto;height:auto}
.inv-av.ph{overflow:hidden;background:#0e0c1c;width:64px;height:64px}
.inv-av.ph img{display:block;width:100%;height:100%;object-fit:cover;margin:0;border:0;border-radius:50%}
.inv-auteur.sans-btn{grid-template-columns:auto minmax(0,1fr)}
"""


# 18-12 : série quotidienne (210 articles d'Edouard, num 2001 à 2210) : citations mises en forme, seulement dans les pages qui en ont.
CSS_CIT = """
article .body blockquote{margin:22px 0;padding:14px 20px 14px 22px;border-left:3px solid var(--gold);border-radius:0 14px 14px 0;background:linear-gradient(90deg,rgba(212,175,106,.10),rgba(212,175,106,0))}
article .body blockquote p{margin:0 0 8px;color:var(--ink);font-style:italic}
article .body blockquote p:last-child{margin-bottom:0}
"""


def paris_now():
    """Heure de Paris, sans tzdata : UTC+2 du dernier dimanche de mars au dernier dimanche d'octobre (1 h UTC)."""
    u = datetime.now(timezone.utc)
    def last_sunday(y, m):
        d = datetime(y, m + 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
        return d - timedelta(days=(d.weekday() + 1) % 7)
    start = last_sunday(u.year, 3).replace(hour=1); end = last_sunday(u.year, 10).replace(hour=1)
    return (u + timedelta(hours=2 if start <= u < end else 1)).replace(tzinfo=None)


def load():
    if not os.path.exists(QUEUE): return []
    return json.load(open(QUEUE, encoding='utf-8'))


def a_langue(a, lang):
    """18-12 : l'article existe dans cette langue. « sans_fr » = version française en attente de sa photo (règle d'Edouard : seulement les
    versions qui ont leur photo, langue par langue) ; les champs français restent dans l'entrée, aucune page française n'est écrite."""
    return not a.get('sans_fr') if lang == 'fr' else bool(a.get(lang))


def langues(a):
    return [x for x in ('fr', 'en', 'es') if a_langue(a, x)]


def published(arts, lang='fr'):
    return [a for a in arts if a.get('published') and a_langue(a, lang)]


def V(a, lang):
    """Champs de l'article dans la langue demandée (la version anglaise vit dans a['en'])."""
    if lang == 'fr': return a
    v = dict(a[lang]); v['num'] = a['num']; v['group'] = a['group']; v['published'] = a['published']
    v.setdefault('photo', a['photo']); v.setdefault('insert', None); v.setdefault('photos', a.get('photos'))
    return v


def body_html(a, lang='fr'):
    return open(f'{ROOT}/_queue/sections/{lang}-blog/{a["num"]}.html', encoding='utf-8').read()


def _fig(m, cls, lazy=True):
    dim = m.get('w') and f' width="{m["w"]}" height="{m["h"]}"' or ''
    lz = ' loading="lazy"' if lazy else ''
    return (f'<figure class="{cls}"><img src="../../assets/blog/{m["src"]}" alt="{E(m["alt"])}"{dim}'
            f'{lz} decoding="async">'
            + (f'<figcaption>{E(m["cap"])}</figcaption>' if m.get('cap') else '') + '</figure>')


PHOTOS = None
def photos_lib():
    """Photos d'ambiance sans texte (assets/blog/photos), communes à toutes les langues."""
    global PHOTOS
    if PHOTOS is None:
        p = f'{ROOT}/_queue/photos.json'
        PHOTOS = {x['id']: x for x in json.load(open(p, encoding='utf-8'))} if os.path.exists(p) else {}
    return PHOTOS


PHOTO_ALT = {'fr': 'Illustration méditative en papier découpé', 'en': 'Meditative paper-cut illustration',
             'es': 'Ilustración meditativa de papel recortado'}


def photo_figs(ids, lang, title, depth='../../'):
    lib = photos_lib(); out = []
    for i in ids or []:
        m = lib.get(i)
        if not m: continue
        out.append(f'<img src="{depth}assets/blog/{m["src"]}" srcset="{depth}assets/blog/{m["src_s"]} 440w, {depth}assets/blog/{m["src"]} 760w" '
                   f'sizes="(max-width:720px) 78vw, 340px" alt="{E(m.get(f"alt_{lang}") or PHOTO_ALT[lang])}" width="{m["w"]}" height="{m["h"]}" loading="lazy" decoding="async">')
    return out


def place_media(body, a, lang='fr'):
    """Répartit schémas, illustration et photos d'ambiance dans le texte.
    Schémas et illustration : fin des sections à ~30 %, ~55 %, ~80 %. Photos (1 ou 2) : en début de
    section, flottantes, alternées droite/gauche, dans des sections sans autre image.
    Si l'article a été mis en page dans l'éditeur de l'espace privé (media_inline), le corps contient
    déjà ses images à leur place : on n'ajoute que les photos d'ambiance absentes."""
    parts = re.split(r'(?=<h2 class="sec")', body)
    head, secs = parts[0], parts[1:]
    n = len(secs)
    used = set()
    if not a.get('media_inline') and n:
        slots = []
        sch = a.get('schemas') or []
        if sch: slots.append(('schema', sch[0]))
        if a.get('insert'): slots.append(('illus', a['insert']))
        for m in sch[1:]: slots.append(('schema', m))
        fr = {1: [0.5], 2: [0.34, 0.75], 3: [0.3, 0.55, 0.8], 4: [0.25, 0.45, 0.65, 0.85]}.get(len(slots), [(i + 1) / (len(slots) + 1) for i in range(len(slots))])
        for (cls, m), f in zip(slots, fr):
            k = min(n - 1, max(0, round(n * f) - 1))
            while k in used and k < n - 1: k += 1
            used.add(k)
            secs[k] = secs[k] + _fig(m, cls)
    figs = [] if 'assets/blog/photos/' in body else photo_figs(a.get('photos'), lang, a['title'])
    if figs and n >= 2:
        targets = [1, max(2, round(n * 0.7) - 1)] if len(figs) > 1 else [1 if 1 not in used else min(n - 1, 2)]
        for j, (fig, k) in enumerate(zip(figs, targets)):
            k = min(n - 1, k)
            while k in used and k < n - 1: k += 1
            used.add(k)
            secs[k] = re.sub(r'(</h2>)', r'\1' + f'<figure class="ph {"r" if j % 2 == 0 else "l"}">{fig}</figure>', secs[k], count=1)
    elif figs:
        head += f'<figure class="ph r">{figs[0]}</figure>'
    return head + ''.join(secs)


def toc_and_ids(body, lang='fr'):
    heads = []
    def anchor(m):
        n, txt = m.group(1), m.group(2)
        hid = f's{n}'
        heads.append((hid, re.sub('<[^>]+>', '', txt)))
        return f'<h2 class="sec" id="{hid}" data-n="{n}"><span class="num" data-l="{SEC[lang]} {int(n):02d}"></span>{txt}</h2>'
    body = re.sub(r'<h2 class="sec" data-n="(\d+)"><span class="num">\d+</span>(.*?)</h2>', anchor, body)
    toc = ''
    if len(heads) >= 3:
        items = ''.join(f'<li><a href="#{h}">{t}</a></li>' for h, t in heads)
        toc = f'<nav class="toc"><b>{LBL[lang]["toc"]}</b><ul>{items}</ul></nav>'
    return toc, body


def related(a, arts, lang='fr'):
    pub = [o for o in published(arts, lang) if o['num'] != a['num']]
    same = [o for o in pub if o['group'] == a['group']]
    same.sort(key=lambda o: abs(o['num'] - a['num']))
    out = same[:3]
    if len(out) < 3:
        rest = [o for o in reversed(pub) if o not in out]
        out += rest[:3 - len(out)]
    return [V(o, lang) for o in out]


CREDIT = {'creditText': 'MeditaDream', 'copyrightNotice': '© MeditaDream'}


def ld_images(a, lang, BASE):
    """Images de l'article pour les données structurées : principale, schémas, photos (ImageObject)."""
    out = []
    def io(m, alt=None, cap=None):
        d = {'@type': 'ImageObject', 'url': f'{BASE}/assets/blog/{m["src"]}', 'contentUrl': f'{BASE}/assets/blog/{m["src"]}',
             'description': alt or m.get('alt', ''), 'inLanguage': lang}
        if m.get('w'): d.update(width=m['w'], height=m['h'])
        if cap or m.get('cap'): d['caption'] = cap or m['cap']
        if m.get('credit'):   # 07-12 : photo d'une banque d'images ou d'un invité : son propre crédit, jamais « © MeditaDream »
            d.update(creditText=m['credit'], creator={'@type': m.get('createur_type') or 'Organization', 'name': m.get('createur') or m['credit']})
            if m.get('licence'): d['license'] = m['licence']
        else:
            d.update(CREDIT, creator={'@type': 'Organization', 'name': 'MeditaDream', 'url': BASE + '/'})
        return d
    out.append(io(a['photo']))
    out += [io(m) for m in a.get('schemas') or []]
    if a.get('insert'): out.append(io(a['insert']))
    lib = photos_lib()
    out += [io(lib[i], lib[i].get(f'alt_{lang}')) for i in a.get('photos') or [] if i in lib]
    return out


def _moyenne(p):
    """02-12 : largeur intermédiaire (860 px) de la photo principale, pour les téléphones, quand le fichier existe."""
    m = re.sub(r'\.webp$', '-860.webp', p['src'])
    return f'../../assets/blog/{m} 860w, ' if m != p['src'] and os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'blog', m)) else ''


# 02-12 : séance dont l'extrait s'écoute dans l'article (numéro de la série → séances, la première qui a un extrait dans la langue) ;
# à défaut, celle du thème. Le bloc se place à la fin du texte, avant les questions.
EXTRAIT_NUM = {67: ['consci02', 'corpsc03'], 32: ['chakra01'], 71: ['ombre08'], 63: ['trance01'], 98: ['lieux01'], 62: ['shaman01'], 131: ['appren02'],
               8: ['appren02'], 81: ['corpsc03'], 33: ['croiss04', 'cons06'], 75: ['croiss01'], 64: ['consci02'], 100: ['croiss03'],
               69: ['shaman01'], 132: ['cons06'], 9: ['appren02'], 34: ['3emeoe01'], 38: ['chi01'], 7: ['4minut01'], 82: ['reves01'],
               151: ['ombre01'], 79: ['ombre08'], 141: ['astr01'], 142: ['reves01'], 140: ['microd01'], 83: ['reves01'], 66: ['savoir01'],
               36: ['chakra01'], 35: ['chi01'], 39: ['chakra01'], 40: ['chi03', 'chi01'], 13: ['4minut04', '4minut01'], 65: ['trance04', 'trance01'],
               19: ['croiss03'], 133: ['ombre08'], 3: ['4minut01'], 37: ['chi01'], 91: ['lieux01'], 92: ['lieux01'], 93: ['lieux01'], 99: ['croiss01'],
               102: ['trance06', 'trance01'], 136: ['4minut01'], 137: ['4minut04', '4minut01'], 80: ['appren02'], 6: ['appren08']}
EXTRAIT_GROUPE = {'bases': ['appren02'], 'sommeil': ['corpsc03'], 'energie': ['chakra01'], 'psy': ['ombre08'], 'transe': ['trance01'],
                  'vie': ['4minut01'], 'lieux': ['lieux01'], 'chamanisme': ['shaman01'], 'astral': ['microd01']}


def extrait(bb, a0, lang, url, body):
    """(html, AudioObject) de l'extrait à écouter de l'article ; rien pour les articles invités."""
    if a0.get('invite'): return '', None
    try:
        import app_pages as ap
        mid = ap.extrait_de(lang, EXTRAIT_NUM.get(a0['num']) or EXTRAIT_GROUPE.get(a0.get('group'), []))
        if not mid: return '', None
        return ap.extrait_audio(bb, lang, mid, vous=bb.registre_vous(lang, body), ici=url)
    except Exception:
        return '', None


def css_article(num):
    """19-12 : habillage propre à un article (_tools/articles_css/<num>.css), ajouté à la fin de la feuille de style de ses pages."""
    f = f'{ROOT}/_tools/articles_css/{num}.css'
    return open(f, encoding='utf-8').read() if os.path.exists(f) else ''


def js_article(num):
    """24-12 : petit script propre à un article (_tools/articles_css/<num>.js), dans l'en-tête, avant le corps de la page.
    1004 : les 21 petits dessins du bas attendent la grande photo (ils se partageaient le débit : elle arrivait une seconde plus tard)."""
    f = f'{ROOT}/_tools/articles_css/{num}.js'
    return '<script>' + open(f, encoding='utf-8').read().strip() + '</script>' if os.path.exists(f) else ''


def render_article(bb, a0, arts, lang='fr'):
    """bb = module blog_build (head, footer, CSS, T…). a0 = entrée de la file ; lang = 'fr' ou 'en'."""
    a = V(a0, lang); t = bb.T[lang]; BASE = bb.BASE
    langs = langues(a0)
    paths = {x: f'/{x}/blog/{(a0 if x == "fr" else a0[x])["slug"]}.html' for x in langs}
    url = paths[lang]
    GL = {'fr': GROUP_LABEL, 'en': GROUP_LABEL_EN, 'es': GROUP_LABEL_ES}[lang]
    body = place_media(body_html(a0, lang), a, lang)
    toc, body = toc_and_ids(body, lang)
    mins = max(3, round(bb.words(body) / 220))
    img = f'/assets/blog/{a["photo"]["src"]}'
    ext_html, ext_ld = extrait(bb, a0, lang, url, body)
    # 29-11 (audit M-08) : parution avec l'heure prévue (heure de Paris) et le fuseau ; mise à jour à la même heure
    heure = (a0.get('publish_at') or '')[11:16] or None
    pub = bb.iso_paris(a['published'], heure)
    jm = max(a.get('modified') or a['published'], a['published'])
    mod = pub if jm == a['published'] else bb.iso_paris(jm, heure)
    # 29-11 (audit M-07) : l'image de l'article = sa version de partage 1200 × 630 ; les autres images (photo, schémas) restent
    # décrites, à part, dans le graphe (Google les veut d'au moins 1200 px de large dans « image »)
    autres = ld_images(a, lang, BASE)
    sp = bb.partage(img)
    image = ([dict(autres[0], url=BASE + sp, contentUrl=BASE + sp, width=1200, height=630)] if sp else autres)
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'BlogPosting', 'headline': a['title'] if len(a['title']) <= 110 else a['seo_title'], 'description': a['desc'], 'image': image,   # 29-11 (M-01) : titre entier (le H1 ; au-delà de 110 signes, le titre de la page), jamais coupé
         'datePublished': pub, 'dateModified': mod, 'inLanguage': lang,   # 28-11 : jamais avant la parution (articles retouchés avant de paraître)
         'keywords': a.get('kw', ''), 'articleSection': GL.get(a['group'], 'Meditation'),
         'mainEntityOfPage': BASE + url, 'wordCount': bb.words(body),
         'author': ({'@type': a0['invite'].get('type') or 'Person', 'name': a0['invite']['auteur'], 'url': a0['invite']['site']} if a0.get('invite')
                    else {'@type': 'Organization', 'name': 'MeditaDream', 'url': BASE + (bb.apropos_path(lang) or '/')}),   # 27-11 : vers « À propos »
         'publisher': {'@type': 'Organization', 'name': 'MeditaDream',
                       'logo': {'@type': 'ImageObject', 'url': f'{BASE}/assets/brand/logo.png'}}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'MeditaDream', 'item': f'{BASE}/{lang}/'},
            {'@type': 'ListItem', 'position': 2, 'name': t['blog'], 'item': f'{BASE}/{lang}/blog/'},
            {'@type': 'ListItem', 'position': 3, 'name': a['seo_title']}]},
    ] + ([{'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for q, r in a['faq']]}]
         if a.get('faq') else []) + ([ext_ld] if ext_ld else []) + (autres if sp else [])}
    ld_tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
    h = bb.head(lang, a['seo_title'], a['desc'], lambda x: paths[x], url, img, ld_tag,
                kw=a.get('kw', ''), img_alt=a['photo']['alt'], langs=langs, img_wh=(a['photo'].get('w'), a['photo'].get('h')) if a['photo'].get('w') else None,
                pub=pub, mod=mod)
    inv = a0.get('invite')   # 24-11 : article invité (logo de l'invité en tête, bannière éventuelle sous le titre, carte de l'auteur)
    ui = inv['ui'][lang] if inv else {}
    # 07-12 : un invité sans logo (invite.logo absent) garde la mention seule ; signature sous le titre (ui.par) ; sa photo en tête de
    # l'article avec son crédit (invite.photo_en_tete, photo.legende) ; photo de profil dans la carte de l'auteur (invite.profil)
    inv2 = bool(inv and (not inv.get('logo') or inv.get('photo_en_tete') or inv.get('profil') or ui.get('par')))
    h = h.replace('</style>', CSS_FR + (CSS_INV if inv2 else '') + (CSS_CIT if '<blockquote' in body else '') + css_article(a0['num']) + '</style>' + js_article(a0['num']), 1)
    h += bb.header_html(lang, lambda x: f'../..{paths[x]}' if x in paths else f'../../{x}/blog/')
    import blog_hubs as hubs
    hl = hubs.group_link(lang, a['group'], getattr(bb, 'HUB_ACT', {}))
    h += bb.PROGRESS_JS
    sans_app = bool(inv and inv.get('sans_app'))   # 25-11 : article invité sans bandeau ni bouton de téléchargement de l'app
    h += (f'<main class="wrap post-main"><article class="post{" invite" if inv else ""}"{" data-sans-app" if sans_app else ""}{" data-sans-liens" if inv and inv.get("sans_liens") else ""}><div class="post-head"><nav class="crumbs"><a href="../">MeditaDream</a>'
          f'<span>›</span><a href="./">{E(t["blog"])}</a>'
          + (f'<span>›</span><a href="{hl}">{E(hubs.HUBS[lang][a["group"]]["h1"])}</a>' if hl else '')
          + '</nav>'
          + (f'<div class="inv-mast"><span class="inv-kicker">{E(ui["kicker"])}</span><span class="inv-logo"><img src="../../assets/blog/{inv["logo"]["src"]}" '
             f'srcset="../../assets/blog/{inv["logo"]["src_s"]} 480w, ../../assets/blog/{inv["logo"]["src"]} 900w" sizes="(max-width:600px) 76vw, 400px" '
             f'alt="{E(ui["logo_alt"])}" width="{inv["logo"]["w"]}" height="{inv["logo"]["h"]}" fetchpriority="high" decoding="async"></span></div>' if inv and inv.get('logo')
             else f'<div class="inv-mast seul"><span class="inv-kicker">{E(ui["kicker"])}</span></div>' if inv else '')
          + (f'<a class="cat" href="{hl}">' if hl else '<span class="cat">') + E(GL.get(a["group"], "Meditation"))
          + ('</a>' if hl else '</span>') + f'<h1>{E(a["title"])}</h1>'
          + (f'<p class="inv-sous">{E(ui["sous"])}</p>' if ui.get('sous') else '')   # 27-12 : sous-titre de l'auteur invité (facultatif)
          + (f'<p class="inv-par">{E(ui["par"])}</p>' if ui.get('par') else ''))
    h += (f'<div class="meta"><span>{E(t["published_on"])} {E(bb.fmt_date(a["published"], lang))}</span>'
          f'<span>{mins} {E(t["read"])}</span></div></div>')
    p = a['photo']
    ban = (inv.get('banniere') or {}).get(lang) if inv else None
    if ban:
        h += (f'<figure class="inv-banner"><img src="../../assets/blog/{ban["src"]}" srcset="../../assets/blog/{ban["src_s"]} 800w, ../../assets/blog/{ban["src"]} 1600w" '
              f'sizes="(max-width:800px) 100vw, 780px" alt="{E(p["alt"])}" width="{ban["w"]}" height="{ban["h"]}" decoding="async"></figure>')
    if not inv or (inv.get('photo_en_tete') and not ban):
        h += (f'<figure class="hero-photo"><img src="../../assets/blog/{p["src"]}" '
              f'srcset="../../assets/blog/{p["src_s"]} 640w, {_moyenne(p)}../../assets/blog/{p["src"]} {p["w"]}w" sizes="(max-width:800px) 100vw, 780px" '
              f'alt="{E(p["alt"])}" width="{p["w"]}" height="{p["h"]}" fetchpriority="high" decoding="async"'
              + (f' title="{E(a["seo_title"])}"' if inv else '') + '>'   # article invité : sans encadré « À pratiquer », la passe des médias prendrait le titre du sommaire
              + (f'<figcaption>{E(p["legende"])}</figcaption>' if p.get('legende') else '') + '</figure>')
    h += f'<p class="lead">{E(a.get("lead") or a["desc"])}</p>'
    # 06-11 : en haut de l'article, la catégorie de séances du sujet (lien visible) et le bouton de téléchargement
    try:
        import app_pages as _ap0
        if not sans_app: h += _ap0.practice_card(lang, a0['slug'], a0.get('group'), a0.get('cat'))
    except Exception:
        pass
    h += toc + f'<div class="body">{body}</div>' + ext_html
    if not inv and not sans_app:
        try:   # 08-12 : panneau « Outils gratuits » (outils choisis d'après le sujet de l'article, _tools/outils.py)
            import outils
            h += outils.panneau(lang, ' '.join(x for x in (a.get('slug', ''), a.get('title', ''), a.get('kw', ''), a0.get('group', '')) if isinstance(x, str)))
        except Exception:
            pass
    if a.get('faq'):
        qa = ''.join(f'<details><summary>{E(q)}</summary><p>{E(r)}</p></details>' for q, r in a['faq'])
        h += f'<section class="afaq"><h2>{E(a.get("faq_titre") or bb.FAQ_LABEL[lang])}</h2>{qa}</section>'   # 20-12 : faq_titre = intertitre propre à l'article (mot principal)
    if inv:
        pr = inv.get('profil')
        av = (f'<span class="inv-av ph"><img src="../../assets/blog/{pr["src"]}" alt="{E(ui.get("profil_alt") or "")}" width="{pr["w"]}" height="{pr["h"]}" '
              f'loading="lazy" decoding="async"></span>' if pr else f'<span class="inv-av" aria-hidden="true">{E(inv["initiales"])}</span>')
        h += (f'<aside class="inv-auteur{"" if ui.get("btn") else " sans-btn"}">{av}<div><b>{E(ui.get("auteur") or inv["auteur"])}</b>'
              f'<span>{E(ui["role"])}</span></div>'
              + (f'<a class="inv-btn" href="{inv["site"]}" target="_blank" rel="noopener">{E(ui["btn"])} →</a>' if ui.get('btn') else '')
              + (f'<small>{E(ui["note"])}</small>' if ui.get('note') else '') + '</aside>')
    if a.get('sources'):
        h += f'<aside class="sources"><b>{LBL[lang]["src"]}</b><ul>' + ''.join(f'<li>{s}</li>' for s in a['sources']) + '</ul></aside>'
    # 15-10 : renvoi vers les catégories de séances du thème de l'article (maillage blog → pages de l'app)
    try:
        import app_pages as _ap
        # 23-10 : le champ s'appelle « group » (« groupe » n'existait pas : tous les articles renvoyaient vers les bases)
        g = a0.get('groupe') or a0.get('group') or 'bases'
        if not sans_app: h += _ap.practice_links(lang, 'bases' if g == 'vie' else g)
    except Exception:
        pass
    fin_inv = ((ui.get('cta_p') or '') if inv else '').replace('{meds}', str(bb.MEDS)).replace('{worlds}', str(bb.WORLDS))   # 27-12 : phrase finale propre à un article invité (facultatif)
    h += f'<div class="cta"><h2>{E(t["cta_t"])}</h2><p>{E(fin_inv or t["cta_p"])}</p><a href="/app/">✦ {E(t["cta_b"])}</a></div>'   # 25-11 : gardé aussi pour un article invité (Edouard : « laisse le bouton et la bannière en bas de page »)
    rel = related(a0, arts, lang)
    if rel:
        h += f'<section class="rel"><h2>{E(t["other"])}</h2><ul class="rel-grid">'
        for o in rel:
            v = o['photo'].get('vig') or o['photo']['src_s']
            im = bb.avec_carree(f'<img src="../../assets/blog/{v}" alt="" loading="lazy" width="640" height="400">', v, 720)   # 24-12 : carré du téléphone
            h += (f'<li><a href="{o["slug"]}.html">{im}'
                  f'<h3>{E(o["seo_title"])}</h3></a></li>')
        h += '</ul></section>'
    h += '</article></main>' + bb.footer_html(lang) + '</body></html>'
    return h


def index_items(arts, lang='fr'):
    """Entrées pour l'index et le flux de la langue : (date, ordre, dict)."""
    out = []
    for a0 in published(arts, lang):
        a = V(a0, lang)
        out.append({'published': a['published'], 'order': a0.get('publish_at', ''), 'slug': a['slug'],
                    'title': a['seo_title'], 'desc': a['desc'], 'thumb': a['photo'].get('vig') or a['photo']['src_s'],
                    'alt': a['photo']['alt'], 'group': a0.get('group') or 'bases'})
    return out


def sitemap_urls(bb, arts):
    urls = []
    for a in arts:
        if not a.get('published'): continue
        locs = {x: f'{bb.BASE}/{x}/blog/{(a if x == "fr" else a[x])["slug"]}.html' for x in langues(a)}
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{u}"/>' for x, u in locs.items())
        xd = bb.x_default(list(locs))   # 29-11 (M-04) : sans version anglaise, la française
        if xd: alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{locs[xd]}"/>'
        for lang, u in locs.items():
            v = V(a, lang)
            imgs = [v['photo']['src']] + [x['src'] for x in v.get('schemas') or []] + [photos_lib()[i]['src'] for i in v.get('photos') or [] if i in photos_lib()]
            im = ''.join(f'<image:image><image:loc>{bb.BASE}/assets/blog/{x}</image:loc></image:image>' for x in imgs if not x.startswith('http'))
            urls.append(f'<url><loc>{u}</loc><lastmod>{max(a.get("modified") or a["published"], a["published"])}</lastmod>{alts}{im}</url>')
    return urls


def build(bb):
    arts = load()
    # feuille de style du blog, lue par l'éditeur visuel de l'espace privé (aperçu identique au site)
    open(f'{ROOT}/_tools/blog_preview.css', 'w', encoding='utf-8').write(bb.CSS + bb.POST_CSS + CSS_FR)
    for a in arts:
        if not a.get('published'): continue
        for x in langues(a):
            open(f'{ROOT}/{x}/blog/{(a if x == "fr" else a[x])["slug"]}.html', 'w', encoding='utf-8').write(render_article(bb, a, arts, x))
    return arts
