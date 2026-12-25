#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Générateur du blog MeditaDream — autonome (stdlib uniquement).

Lit `_queue/articles.json` + `_queue/sections/{lang}/*.html` et produit :
  {fr,en,es}/blog/<slug>.html   (articles publiés uniquement)
  {fr,en,es}/blog/index.html
  sitemap-blog.xml
Relancé à chaque publication : tout est régénéré, rien ne dérive.
"""
import json, os, re, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog_fr
import blog_hubs
import app_pages
from datetime import date, datetime, timedelta, timezone
import email.utils

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://meditadream.com'
LANGS = ['fr', 'en', 'es']
E = html.escape
# Réglages partagés avec le générateur de l'accueil (nombre de méditations, magasins).
try:
    SITE_CFG = json.load(open(os.path.join(ROOT, '_tools', 'site.json'), encoding='utf-8'))
except Exception:
    SITE_CFG = {'total': 149, 'stores_live': False, 'app_store_id': '6808918209'}
TOTAL = SITE_CFG.get('total', 149)
HEAD_ICONES = ('<link rel="icon" href="/assets/brand/favicon-rond-48.png" type="image/png" sizes="48x48">'
               '<link rel="icon" href="/assets/brand/favicon-rond-96.png" type="image/png" sizes="96x96">'
               '<link rel="icon" href="/assets/brand/icon-192.png" type="image/png" sizes="192x192">'
               '<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">'
               '<link rel="apple-touch-icon" href="/apple-touch-icon.png">'
               '<link rel="manifest" href="/site.webmanifest">')
BANNIERE = (f'<meta name="apple-itunes-app" content="app-id={SITE_CFG["app_store_id"]}">'
            if SITE_CFG.get('stores_live') else '')
OG_LOCALE = {'fr': 'fr_FR', 'en': 'en_US', 'es': 'es_ES'}


def webp_size(path):
    """Largeur et hauteur d'un WebP lues dans son en-tête (stdlib seulement, pour GitHub Actions)."""
    try:
        b = open(path, 'rb').read(30)
        if b[:4] != b'RIFF' or b[8:12] != b'WEBP': return img_size(path)
        c = b[12:16]
        if c == b'VP8X': return 1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little')
        if c == b'VP8L':
            v = int.from_bytes(b[21:25], 'little'); return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
        if c == b'VP8 ': return int.from_bytes(b[26:28], 'little') & 0x3FFF, int.from_bytes(b[28:30], 'little') & 0x3FFF
    except Exception: pass
    return img_size(path)


def img_size(path):
    """Largeur et hauteur d'un PNG ou d'un JPEG lues dans l'en-tête (stdlib seulement)."""
    try:
        with open(path, 'rb') as f:
            b = f.read(26)
            if b[:8] == b'\x89PNG\r\n\x1a\n': return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')
            if b[:2] != b'\xff\xd8': return None
            f.seek(2)
            while True:
                m = f.read(4)
                if len(m) < 4 or m[0] != 0xFF: return None
                n = int.from_bytes(m[2:4], 'big')
                if m[1] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    d = f.read(5); return int.from_bytes(d[3:5], 'big'), int.from_bytes(d[1:3], 'big')
                f.seek(n - 2, 1)
    except Exception: pass
    return None


# Texte alternatif de l'image de partage par défaut (assets/brand/og-image.jpg), propre à chaque langue
OG_IMAGE_ALT = {
    'fr': "Temple en bois dans un jardin de méditation, avec Ganesh, un tigre et des lotus : MeditaDream, l'application de méditation guidée gratuite",
    'en': "Wooden temple in a meditation garden with Ganesha, a tiger and lotus flowers: MeditaDream, the free guided meditation app",
    'es': "Templo de madera en un jardín de meditación, con Ganesha, un tigre y lotos: MeditaDream, la app de meditación guiada gratis",
}

T = {
 'fr': dict(blog='Le blog', back='← MeditaDream', idx_title="Apprendre à méditer seul : le blog",
   idx_seo="Apprendre à méditer seul : blog de méditation · MeditaDream",
   idx_desc="Le blog de méditation de MeditaDream : des guides gratuits et des schémas pour apprendre à méditer seul. Posture, respiration, pensées, techniques, pas à pas.",
   read='min de lecture', published_on='Publié le', soon="De nouveaux articles arrivent chaque semaine. Apprendre à méditer, c’est gratuit : chaque guide de méditation reste en accès libre. Envie d’un [plan de méditation](/fr/outils/programme-de-meditation.html) pour ta première semaine ? Le programme gratuit te propose une séance guidée par jour. Pour tenir dans la durée, puise dans les [idées de défis](/fr/outils/defi-30-jours.html) : un petit pas par jour, à ton rythme.",   # 11-12 (maillage) : [ancre](/adresse) rendu par piliers.rich
   cta_t="Envie de pratiquer plutôt que de lire ?",
   cta_p="Tout ce que décrit cet article se pratique dans MeditaDream, application de méditation gratuite : {meds} méditations guidées et {worlds} mondes immersifs en français, sans abonnement, sans publicité, sans compte, et hors ligne une fois les séances téléchargées.",
   cta_b="Découvrir l'application gratuite", other="À lire ensuite"),
 'en': dict(blog='The blog', back='← MeditaDream', idx_title="Learn how to meditate: the MeditaDream meditation blog",
   idx_seo="Meditation Blog: How to Meditate, Free Guides · MeditaDream",
   idx_desc="A free meditation blog for beginners: learn how to meditate with step-by-step guides, meditation tips, mindfulness and articles with diagrams.",
   read='min read', published_on='Published', soon="More articles are coming — one every week. Want to start practicing now? A [free meditation program](/en/tools/meditation-program.html) matches each guided session to your intention and your time. To make it stick, an online [habit tracker](/en/tools/21-day-challenge.html) walks you through three weeks, one small step at a time.",
   cta_t="Rather practice than read?",
   cta_p="Everything in this article can be practiced in MeditaDream, a free meditation app: {meds} guided meditations and {worlds} immersive worlds, with no subscription, no ads, no account, and offline once downloaded.",
   cta_b="Discover the free app", other="Read next"),
 'es': dict(blog='El blog', back='← MeditaDream', idx_title="Blog de meditación: cómo aprender a meditar a tu ritmo",
   idx_seo="Blog de meditación: cómo meditar, guías gratis · MeditaDream",
   idx_desc="Blog de meditación y mindfulness de MeditaDream: cómo meditar y aprender meditación desde cero, con guías de meditación gratis sobre postura y respiración.",
   read='min de lectura', published_on='Publicado el', soon="Cada semana llegan nuevos artículos sobre meditación. Si quieres [meditar todos los días](/es/herramientas/programa-de-meditacion.html), el programa web pone un recordatorio diario en tu calendario. Y para no perder el hilo, el reto web te sirve de [seguimiento de hábitos](/es/herramientas/reto-21-dias.html), con un balance cada semana.",
   cta_t="¿Prefieres practicar antes que leer?",
   cta_p="Todo lo que describe este artículo se practica en MeditaDream, una app de meditación gratis: {meds} meditaciones guiadas y {worlds} mundos inmersivos en español, sin suscripción, sin anuncios, sin cuenta y sin conexión una vez descargadas.",
   cta_b="Descubre la app gratis", other="Sigue leyendo"),
}
WORLDS = SITE_CFG.get('worlds', 17)
MEDS = SITE_CFG.get('meds', TOTAL - WORLDS)   # comme dans l'app : « 129 méditations guidées et 17 mondes »
for _l in T: T[_l]['cta_p'] = T[_l]['cta_p'].replace('{total}', str(TOTAL)).replace('{meds}', str(MEDS)).replace('{worlds}', str(WORLDS))
SITE_KW = {
 'fr': "méditation gratuite, application méditation gratuite, méditation guidée, méditation sans abonnement, méditation hors ligne, méditation pour dormir, respiration guidée, méditation débutant, pleine conscience, relaxation profonde",
 'en': "free meditation app, guided meditation, meditation app no subscription, offline meditation app, meditation without ads, guided sleep meditation, breathing exercises, meditation for beginners, mindfulness, deep relaxation",
 'es': "meditación guiada gratis, app de meditación gratis, meditación sin suscripción, meditación sin conexión, meditación sin anuncios, meditación para dormir, respiración guiada, meditación para principiantes, atención plena, relajación profunda",
}
SECTION_LABEL = {'fr': 'Apprendre à méditer', 'en': 'Learning to meditate', 'es': 'Aprender a meditar'}
FAQ_LABEL = {'fr': 'Questions fréquentes', 'en': 'Frequently asked questions', 'es': 'Preguntas frecuentes'}
TAKE_LABEL = {'fr': 'À retenir', 'en': 'Key takeaways', 'es': 'Para recordar'}
TOC_LABEL = {'fr': 'Dans cet article', 'en': 'In this article', 'es': 'En este artículo'}
# Maillage interne thématique : liens contextuels entre articles (ancres = titres).
RELATED = {
 'intro': ['posture', 'respiration', 'programme'], 'posture': ['respiration', 'scan', 'intro'],
 'respiration': ['dormir', 'posture', 'pensees'], 'pensees': ['pleineconscience', 'respiration', 'techniques'],
 'programme': ['intro', 'cinqminutes', 'quotidien'], 'techniques': ['scan', 'marche', 'bienveillance'],
 'quotidien': ['cinqminutes', 'programme', 'dormir'], 'science': ['techniques', 'respiration', 'histoire'],
 'histoire': ['science', 'emc', 'symboles'], 'emc': ['histoire', 'astral', 'chakras'],
 'chakras': ['emc', 'techniques', 'symboles'], 'reve': ['dormir', 'emc', 'symboles'],
 'ombre': ['pensees', 'techniques', 'symboles'], 'symboles': ['ombre', 'reve', 'histoire'],
 'astral': ['emc', 'reve', 'chakras'], 'interactives': ['intro', 'quotidien', 'techniques'],
 'dormir': ['scan', 'respiration', 'reve'], 'cinqminutes': ['matin', 'quotidien', 'respiration'],
 'scan': ['dormir', 'techniques', 'posture'], 'matin': ['cinqminutes', 'quotidien', 'respiration'],
 'pleineconscience': ['pensees', 'intro', 'quotidien'],
 'marche': ['techniques', 'scan', 'cinqminutes'],
 'bienveillance': ['techniques', 'ombre', 'pleineconscience'],
 # 27-11 : nouveaux articles (voyage astral, rêve lucide, guides spirituels)
 'astral-signes': ['astral', 'astral-dangers', 'emc'], 'astral-dangers': ['astral', 'astral-signes', 'emc'],
 'lucide-risques': ['reve', 'dormir', 'emc'], 'guide-trouver': ['guide-signes', 'symboles', 'emc'],
 'guide-signes': ['guide-trouver', 'symboles', 'ombre'],
}
MONTHS = {
 'fr': ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'],
 'es': ['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'],
 'en': ['January','February','March','April','May','June','July','August','September','October','November','December'],
}

def fmt_date(iso, lang):
    y, m, d = (int(x) for x in iso.split('-'))
    if lang == 'en':
        return f'{MONTHS["en"][m-1]} {d}, {y}'
    return f'{d} de {MONTHS["es"][m-1]} de {y}' if lang == 'es' else f'{"1er" if d == 1 else d} {MONTHS["fr"][m-1]} {y}'   # 28-11 : « 1er février »

CSS = """
:root{--bg:#0A0A14;--ink:#F5E6C8;--muted:rgba(245,230,200,.72);--dim:rgba(245,230,200,.58);--gold:#D4AF6A;--line:rgba(255,255,255,.09);--surface:#151525;--radius:16px}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--ink);font-family:'Cormorant Garamond',Georgia,serif;line-height:1.7;font-size:19px;overflow-x:hidden}
.sans,p,li,td,figcaption,.badge,.meta,.card p,.card li{font-family:'Avenir Next','Segoe UI',system-ui,sans-serif}
.wrap{max-width:780px;margin:0 auto;padding:0 20px}
header{position:sticky;top:0;background:rgba(10,10,20,.92);backdrop-filter:blur(12px);border-bottom:1px solid var(--line);z-index:10}
header .wrap{display:flex;align-items:center;gap:14px;height:60px}
header a{color:var(--ink);text-decoration:none;font-size:17px}
header .b{color:var(--gold)}
header .lg{margin-left:auto;display:flex;gap:8px}
header .lg a{font-size:13px;border:1px solid var(--line);border-radius:99px;padding:4px 10px;color:var(--muted)}
header .lg a.on{color:var(--gold);border-color:var(--gold)}
main{padding:40px 0 20px}
.crumbs{font-family:'Avenir Next',sans-serif;font-size:13px;color:var(--dim);display:flex;gap:8px;margin-bottom:14px}
.crumbs a{color:var(--dim);text-decoration:none}
.crumbs a:hover{color:var(--gold)}
h1{font-size:clamp(32px,5vw,46px);line-height:1.12;font-weight:500;color:#fff7e8;margin-bottom:14px}
.meta{color:var(--dim);font-size:14px;margin-bottom:30px}
.lead{font-size:20px;color:var(--muted);margin-bottom:26px}
article h2{font-size:29px;color:var(--gold);font-weight:500;margin:38px 0 14px;line-height:1.2}
article h3{font-size:23px;color:var(--gold);font-weight:500;margin:6px 0 10px}
article h4{font-size:16.5px;color:var(--ink);margin:16px 0 6px;font-family:'Avenir Next',sans-serif;font-weight:600}
article p{color:var(--muted);margin:0 0 12px;font-size:16.5px}
article ul,article ol{padding-left:22px;color:var(--muted);margin:8px 0 14px;font-size:16.5px}
article li{margin:6px 0}
article b,article strong{color:var(--ink)}
article a{color:var(--gold)}
article img{max-width:100%;height:auto;border-radius:14px;border:1px solid var(--line);background:#0e0c1c;margin:10px 0}
.section-head{border-bottom:2px solid rgba(212,175,106,.35);padding-bottom:10px;margin:34px 0 20px;display:flex;align-items:baseline;gap:12px}
.section-head .num{font-size:14px;color:var(--gold);border:1.5px solid var(--gold);border-radius:50%;min-width:32px;height:32px;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0}
.section-head h2{margin:0}
.section-head .sub{font-size:14px;color:var(--muted);font-family:'Avenir Next',sans-serif}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:22px;margin-bottom:18px}
.grid2,.grid3{display:grid;grid-template-columns:1fr;gap:16px}
@media(min-width:640px){.grid2{grid-template-columns:1fr 1fr}.grid3{grid-template-columns:repeat(3,1fr)}}
.badges{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 14px}
.badge{font-size:11px;font-weight:600;letter-spacing:.05em;padding:3px 10px;border-radius:20px}
.b-deb{background:rgba(157,196,140,.18);color:#a8d69a}.b-int{background:rgba(212,175,106,.15);color:var(--gold)}
.b-adv{background:rgba(192,122,107,.18);color:#e6a397}.b-time{background:rgba(157,138,201,.18);color:#c8b8e6}
.b-cat{background:rgba(255,255,255,.08);color:var(--muted)}
ol.steps{list-style:none;counter-reset:step;padding-left:0}
ol.steps li{counter-increment:step;position:relative;padding:0 0 14px 44px;border-left:2px solid rgba(212,175,106,.35);margin-left:16px}
ol.steps li:last-child{border-left-color:transparent}
ol.steps li::before{content:counter(step);position:absolute;left:-17px;top:-2px;width:32px;height:32px;border-radius:50%;background:var(--bg);border:1.5px solid var(--gold);color:var(--gold);display:flex;align-items:center;justify-content:center;font-size:14px;font-family:Georgia,serif}
.warn,.tip,.quote,.science{border-radius:14px;padding:14px 18px;margin:14px 0;font-size:15.5px;font-family:'Avenir Next',sans-serif;color:var(--muted)}
.warn{background:rgba(192,122,107,.12);border:1px solid rgba(192,122,107,.35)}
.tip{background:rgba(157,196,140,.10);border:1px solid rgba(157,196,140,.3)}
.quote{background:rgba(157,138,201,.10);border:1px solid rgba(157,138,201,.3);font-style:italic}
.science{background:rgba(255,255,255,.04);border:1px solid var(--line)}
.warn b,.tip b{display:block;margin-bottom:4px;color:var(--ink)}
details{border:1px solid var(--line);border-radius:12px;background:rgba(255,255,255,.02);margin:0 0 10px;padding:2px 16px}
summary{cursor:pointer;color:var(--ink);padding:11px 0;font-family:'Avenir Next',sans-serif;font-size:15.5px}
details p{padding-bottom:12px}
.pill-list{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}
.pill-list li{border:1px solid var(--line);border-radius:99px;padding:5px 13px;font-size:13.5px;color:var(--muted)}
.media-slot{display:none}
.themes{margin:34px 0 10px}.themes h2{font-size:22px;color:var(--gold);margin:0 0 12px;font-weight:500}
.themes .pill-list a{color:var(--muted);text-decoration:none}.themes .pill-list li:hover{border-color:var(--gold)}
.themes .pill-list a[aria-current]{color:var(--gold)}
.topnav{margin:0 0 26px}.topnav .pill-list li{font-size:13px}.topnav a{color:var(--muted);text-decoration:none}
a.cat{text-decoration:none}a.cat:hover{border-color:var(--gold)}
.intro{color:var(--muted);font-size:16.5px;margin:0 0 22px;font-family:'Avenir Next','Segoe UI',system-ui,sans-serif}
article figure{margin:16px 0 20px}
article figure.hero{margin:4px 0 26px}
article figcaption{font-size:13.5px;color:var(--dim);margin-top:8px;line-height:1.5;font-family:'Avenir Next',sans-serif}
.toc{border:1px solid var(--line);border-radius:14px;background:rgba(255,255,255,.02);padding:16px 20px;margin:0 0 26px;font-family:'Avenir Next',sans-serif}
.toc b{display:block;color:var(--gold);font-size:13px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:8px}
.toc ul{list-style:none;padding:0;margin:0;columns:2;column-gap:26px}
.toc li{margin:4px 0;break-inside:avoid}
.toc a{color:var(--muted);text-decoration:none;font-size:14px}
.toc a:hover{color:var(--gold)}
@media(max-width:600px){.toc ul{columns:1}}
article :target{scroll-margin-top:80px}
.take{border:1px solid rgba(212,175,106,.35);border-radius:14px;background:rgba(212,175,106,.06);padding:18px 22px;margin:30px 0}
.take b{display:block;color:var(--gold);font-size:13px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:8px;font-family:'Avenir Next',sans-serif}
.take ul{margin:0;padding-left:20px;color:var(--muted);font-size:15.5px}
.take li{margin:5px 0}
.afaq{margin:34px 0 0}
.cta{background:linear-gradient(135deg,#1c1830,#241d3f);border:1px solid rgba(212,175,106,.35);border-radius:var(--radius);padding:26px;margin:44px 0 20px;text-align:center}
.cta h2{margin:0 0 8px;font-size:26px;color:#fff7e8}
.cta p{color:var(--muted);font-size:15.5px;max-width:560px;margin:0 auto 16px}
.cta a{display:inline-block;background:linear-gradient(135deg,#D4AF6A,#b8934f);color:#161122;text-decoration:none;font-weight:600;font-family:'Avenir Next',sans-serif;font-size:15px;padding:12px 26px;border-radius:99px}
.alist{list-style:none;padding:0}
.alist li{margin:0 0 16px}
.alist a{display:flex;gap:18px;align-items:flex-start;border:1px solid var(--line);border-radius:var(--radius);padding:18px 20px;text-decoration:none;background:rgba(255,255,255,.02)}
.alist .th{flex:0 0 88px;width:88px;height:88px;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#0e0c1c;display:flex;align-items:center;justify-content:center}
.alist .th img{width:100%;height:100%;object-fit:cover;object-position:top}
.alist .th.n{color:var(--gold);font-family:'Cormorant Garamond',Georgia,serif;font-size:26px;border-color:rgba(212,175,106,.35)}
.alist .tw{flex:1;min-width:0}
@media(max-width:480px){.alist .th{flex-basis:64px;width:64px;height:64px}}
.alist a:hover{border-color:rgba(212,175,106,.45)}
.alist h2,.alist h3{font-size:24px;color:#fff7e8;margin:0 0 6px;font-weight:500}
.alist p{color:var(--muted);font-size:15px;margin:0 0 6px}
.alist .d{color:var(--dim);font-size:13px;font-family:'Avenir Next',sans-serif}
.bcat{margin:38px 0 8px;scroll-margin-top:90px}.bcat>h2{font-size:30px;color:var(--gold);font-weight:500;margin:0 0 4px}
.bcat-i{color:var(--muted);margin:0 0 16px;font-size:16px}.bcat-l{margin:0 0 6px}.bcat-l a{color:var(--gold);text-decoration:none}
.themes .nb{opacity:.6;font-size:.85em}
.hub-plus{margin:38px 0 8px}.hub-plus h2{font-size:28px;color:var(--gold);font-weight:500;margin:0 0 12px;line-height:1.2}
.hub-plus p,.hub-plus li{color:var(--muted);font-size:16.5px;margin:0 0 12px}.hub-plus ul{padding-left:22px;margin:6px 0 14px}.hub-plus a{color:var(--gold)}
footer{border-top:1px solid var(--line);margin-top:40px}
footer .wrap{padding:22px 20px;color:var(--dim);font-size:14px;font-family:'Avenir Next',sans-serif;display:flex;gap:10px;flex-wrap:wrap}
footer a{color:var(--muted)}
"""

CSS += app_pages.EXT_CSS.replace('.ap-ext', 'article.post .ap-ext')
CSS += app_pages.piliers.MENU_CSS   # 24-10 : menu « Guides » (pages piliers), partagé par le blog et les pages de l’application

# 02-12 — passe mobile (mesurée à 375 px) : le titre était collé à l'en-tête (.wrap écrasait la marge de main), l'introduction
# (20 px, interligne 1,7) remplissait tout le premier écran, zones tactiles de 26 à 30 px. Posée en dernier, donc prioritaire.
MOBILE_CSS = """
main.wrap{padding-top:28px}
.crumbs{flex-wrap:wrap;align-items:center;gap:4px 8px;line-height:1.5}
@media(max-width:600px){
 main.wrap{padding-top:20px}
 .lead{font-size:17.5px;line-height:1.55;margin-bottom:20px}
 h1{font-size:30px}
 .ap-hero{grid-template-columns:76px minmax(0,1fr)!important;gap:14px;align-items:start!important;margin:4px 0 14px}
 .ap-hero img{width:76px!important;height:76px!important;border-radius:18px}
 .ap-hero h1{font-size:27px;margin-bottom:10px}
 .ap-meta{margin:0;gap:6px}.ap-meta span{font-size:13px}
 header .lg a{display:inline-flex;align-items:center;justify-content:center;min-width:38px;min-height:38px;padding:0 8px}
 header .b{display:inline-flex;align-items:center;min-height:44px}
 details.mnu>summary{min-height:44px;display:inline-flex;align-items:center}
 .crumbs a{padding:6px 0}
 .toc a,.pl-toc a{display:block;padding:6px 0;font-size:15.5px}
 .pl-toc a{padding:9px 13px}
 .pill-list a{display:inline-block;padding:4px 0}
 .badge{font-size:12px}
 /* 02-12 : 11 articles avaient un tableau plus large que le téléphone ; chaque ligne devient un bloc (_tools/tableaux.py) */
 article table.tm{display:block;width:100%;min-width:0!important;max-width:100%;font-size:15px;border:0}
 article table.tm tbody,article table.tm thead{display:block}
 article table.tm tr{display:block;padding:12px 0;border-bottom:1px solid var(--line);background:none!important}
 article table.tm tr:first-child{display:none}
 article table.tm thead+tbody tr:first-child{display:block}
 article table.tm td,article table.tm th{display:block;width:auto!important;border:0;padding:3px 12px;background:none;text-align:left;overflow-wrap:break-word}
 article table.tm tr>:first-child{color:#fff7e8;font-weight:600;font-size:16px;padding-bottom:4px}
 article table.tm [data-l]::before{content:attr(data-l) " : ";color:var(--gold);font-weight:600;font-size:13.5px}
 .ap-ext audio{min-height:48px}
 .ap-ext .go{display:inline-flex;align-items:center;min-height:44px}
 footer .wrap{font-size:15px;gap:4px 16px}footer .wrap>a{padding:9px 0}
}
"""

# Mise en page éditoriale des articles (classe .post sur <article>) et de l'index (.bidx).
# Portée limitée à ces classes : les pages de l'application et des formations ne changent pas.
POST_CSS = """
@media(max-width:600px){header a{font-size:15px;white-space:nowrap}header .wrap{gap:10px}header .lg{gap:5px}header .lg a{padding:3px 8px}}
.progress{position:fixed;top:0;left:0;right:0;height:3px;z-index:20;pointer-events:none}
.progress span{display:block;height:100%;width:0;background:linear-gradient(90deg,#b8934f,#F3D9A4);box-shadow:0 0 12px rgba(212,175,106,.6)}
main.post-main{padding-top:28px;position:relative}
main.post-main::before{content:"";position:absolute;inset:0 0 auto 0;height:520px;z-index:-1;pointer-events:none;
 background:radial-gradient(60% 70% at 50% 0%,rgba(122,96,180,.20),rgba(10,10,20,0) 70%),radial-gradient(40% 50% at 85% 10%,rgba(212,175,106,.10),rgba(10,10,20,0) 70%)}
article.post{max-width:740px;margin:0 auto}
article.post .post-head{text-align:center;margin:6px auto 26px;max-width:700px}
article.post .crumbs{justify-content:center;flex-wrap:wrap}
article.post .cat{margin:4px 0 16px}
article.post h1{font-size:clamp(34px,5.6vw,52px);line-height:1.08;letter-spacing:-.005em;margin:0 0 16px;
 background:linear-gradient(180deg,#fff9ec 30%,#E9CF98);-webkit-background-clip:text;background-clip:text;color:transparent}
article.post .meta{display:flex;justify-content:center;flex-wrap:wrap;gap:6px 16px;font-size:13.5px;letter-spacing:.02em;margin:0}
article.post .meta span{display:inline-flex;align-items:center;gap:6px}
article.post .meta span+span::before{content:"✦";color:var(--gold);font-size:10px;margin-right:10px}
article.post .hero-photo,article.post figure.hero{margin:0 -40px 30px;position:relative}
article.post .hero-photo img,article.post figure.hero img{width:100%;border-radius:22px;border:1px solid rgba(212,175,106,.22);
 box-shadow:0 30px 80px -30px rgba(0,0,0,.8),0 0 0 6px rgba(255,255,255,.015);margin:0}
article.post .lead{font-family:'Cormorant Garamond',Georgia,serif;font-size:clamp(21px,2.6vw,25px);line-height:1.5;font-style:italic;
 color:#f1e3c4;text-align:center;max-width:640px;margin:0 auto 30px;padding:0 0 26px;position:relative}
article.post .lead::after{content:"";position:absolute;left:50%;bottom:0;width:64px;height:1px;transform:translateX(-50%);
 background:linear-gradient(90deg,transparent,var(--gold),transparent)}
article.post .intro{font-size:17.5px;line-height:1.8;color:rgba(245,230,200,.86)}
article.post p,article.post ul,article.post ol{font-size:17.5px;line-height:1.82;color:rgba(245,230,200,.86)}
article.post p{margin:0 0 16px}
article.post li{margin:8px 0}
article.post b,article.post strong{color:#fff4dc;font-weight:600}
article.post a{color:#E9CF98;text-decoration:underline;text-decoration-color:rgba(212,175,106,.45);text-underline-offset:3px}
article.post a:hover{text-decoration-color:var(--gold)}
article.post .crumbs a,article.post a.cat,article.post .toc a,.rel-grid a,article.post .cta a{text-decoration:none}
article.post>ul:not(.alist),article.post .body ul{list-style:none;padding-left:4px}
article.post .body ul,article.post .body ol,article.post p.key{display:flow-root}
article.post .body ul>li{position:relative;padding-left:26px}
article.post .body ul>li::before{content:"";position:absolute;left:4px;top:.72em;width:8px;height:8px;border-radius:50%;
 background:radial-gradient(circle,#F3D9A4,#b8934f);box-shadow:0 0 8px rgba(212,175,106,.55)}
article.post .body ol{padding-left:26px}
article.post .body ol>li::marker{color:var(--gold);font-weight:600}
article.post .body>p:first-of-type::first-letter,article.post .body>h2.sec:first-child+p::first-letter{
 font-family:'Cormorant Garamond',Georgia,serif;float:left;font-size:4.1em;line-height:.82;margin:.08em .1em 0 0;color:var(--gold)}
article.post h2.sec{display:block;text-align:left;border:0;padding:0;margin:64px 0 22px;font-size:clamp(27px,3.6vw,34px);line-height:1.18;color:#fff3da}
article.post h2.sec::before{content:"";display:block;height:1px;margin:0 0 40px;
 background:linear-gradient(90deg,transparent,rgba(212,175,106,.45) 20%,rgba(212,175,106,.45) 80%,transparent)}
article.post .body>h2.sec:first-child{margin-top:20px}
article.post .body>h2.sec:first-child::before{display:none}
article.post h2.sec .num{display:flex;width:auto;height:auto;min-width:0;border:0;border-radius:0;transform:none;margin:0 0 10px;
 font-family:'Avenir Next','Segoe UI',sans-serif;font-size:12px;font-weight:600;letter-spacing:.22em;text-transform:uppercase;color:var(--gold);align-items:center;gap:10px}
article.post h2.sec .num::before{content:attr(data-l)}
article.post h2.sec .num::after{content:"";width:34px;height:1px;background:var(--gold);opacity:.6}
article.post h3{font-size:24px;color:#F0D9A6;margin:30px 0 10px}
article.post p.key{position:relative;font-family:'Cormorant Garamond',Georgia,serif;font-size:clamp(21px,2.5vw,24px);line-height:1.45;color:#fff1d6;
 background:linear-gradient(135deg,rgba(212,175,106,.13),rgba(122,96,180,.10));border:1px solid rgba(212,175,106,.28);border-left:0;
 border-radius:18px;padding:26px 28px 24px 64px;margin:30px 0}
article.post p.key::before{content:"“";position:absolute;left:20px;top:8px;font-size:62px;line-height:1;color:var(--gold);font-family:Georgia,serif;opacity:.85}
article.post p.key strong,article.post p.key b{color:#fff7e4}
article.post figure{margin:34px 0}
article.post figure img{display:block;margin:0 auto}
article.post figure.schema,article.post figure.illus{background:linear-gradient(180deg,rgba(255,255,255,.035),rgba(255,255,255,.01));
 border:1px solid rgba(212,175,106,.2);border-radius:22px;padding:14px}
article.post figure.schema img{border-radius:14px;border:0;width:100%}
article.post figure.illus{max-width:460px;margin-left:auto;margin-right:auto}
article.post figure.illus img{border:0;border-radius:14px}
article.post figcaption{text-align:center;font-size:13.5px;color:var(--dim);margin-top:10px;font-style:italic}
article.post figure.ph{width:43%;margin:6px 0 18px;shape-outside:inset(0 round 20px)}
article.post figure.ph.r{float:right;margin-left:30px;margin-right:-34px}
article.post figure.ph.l{float:left;margin-right:30px;margin-left:-34px}
article.post figure.ph img{width:100%;border-radius:20px;border:1px solid rgba(212,175,106,.25);margin:0;
 box-shadow:0 24px 50px -24px rgba(0,0,0,.9)}
article.post figure.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:38px -34px;clear:both}
article.post figure.pair img{width:100%;border-radius:20px;border:1px solid rgba(212,175,106,.25);margin:0;box-shadow:0 24px 50px -24px rgba(0,0,0,.9)}
article.post figure.pair img:nth-child(2){transform:translateY(28px)}
article.post figure.pair{margin-bottom:62px}
article.post h2.sec,article.post .section-head,article.post .tbl,article.post figure.schema,article.post .afaq,article.post .cta,article.post .sources{clear:both}
@media(max-width:720px){
 article.post .hero-photo,article.post figure.hero{margin:0 -20px 26px}
 article.post .hero-photo img,article.post figure.hero img{border-radius:0;border-left:0;border-right:0}
 article.post figure.ph,article.post figure.ph.r,article.post figure.ph.l{float:none;width:78%;margin:26px auto}
 article.post figure.pair{margin:30px 0 50px;gap:10px}
 article.post p.key{padding:22px 20px 20px 52px}
 article.post p.key::before{left:14px;font-size:52px}
}
article.post .toc{background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.015));border:1px solid rgba(212,175,106,.22);border-radius:20px;padding:22px 26px;margin:0 0 34px}
article.post .toc ul{columns:1;counter-reset:toc}
article.post .toc li{counter-increment:toc;display:flex;gap:12px;align-items:baseline;margin:2px 0;padding:7px 0;border-bottom:1px dashed rgba(255,255,255,.07)}
article.post .toc li:last-child{border-bottom:0}
article.post .toc li::before{content:counter(toc,decimal-leading-zero);font-size:12px;color:var(--gold);font-weight:600;letter-spacing:.06em;min-width:22px}
article.post .toc a{font-size:15px;color:rgba(245,230,200,.82);text-decoration:none}
article.post .toc a:hover{color:#F3D9A4}
article.post .tbl{border-radius:16px;border-color:rgba(212,175,106,.22);margin:26px 0}
article.post table{font-size:15px}
article.post tr:nth-child(even) td{background:rgba(255,255,255,.025)}
article.post td{color:rgba(245,230,200,.84);padding:11px 14px}
article.post th{padding:12px 14px;letter-spacing:.02em}
article.post .card{background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.015));border-color:rgba(212,175,106,.16);border-radius:20px;padding:26px}
article.post .section-head{border-bottom:0;margin:60px 0 22px;flex-direction:column;align-items:flex-start;gap:8px}
article.post .section-head::before{content:"";display:block;width:100%;height:1px;margin-bottom:30px;
 background:linear-gradient(90deg,transparent,rgba(212,175,106,.45) 20%,rgba(212,175,106,.45) 80%,transparent)}
article.post .section-head h2{font-size:clamp(27px,3.6vw,34px);color:#fff3da}
article.post .take{border-radius:20px;padding:24px 28px;background:linear-gradient(135deg,rgba(212,175,106,.12),rgba(122,96,180,.08))}
article.post .afaq{margin-top:56px}
article.post .afaq>h2{font-size:30px;color:#fff3da;text-align:center;margin-bottom:20px}
article.post details{border:1px solid rgba(212,175,106,.18);border-radius:16px;padding:0 20px;margin:0 0 12px;background:rgba(255,255,255,.025);transition:background .2s}
article.post details[open]{background:rgba(212,175,106,.06)}
article.post summary{list-style:none;display:flex;justify-content:space-between;gap:16px;align-items:center;padding:16px 0;font-size:16px;color:#fff1d6}
article.post summary::-webkit-details-marker{display:none}
article.post summary::after{content:"+";color:var(--gold);font-size:22px;line-height:1;transition:transform .2s}
article.post details[open] summary::after{transform:rotate(45deg)}
article.post details p{font-size:16px;padding-bottom:16px;margin:0}
article.post .sources{background:transparent;border-color:rgba(255,255,255,.08);margin-top:36px}
article.post .sources li{font-size:13.5px}
article.post .cta{position:relative;overflow:hidden;border-radius:24px;padding:40px 30px;margin:60px 0 30px;
 background:radial-gradient(80% 120% at 50% 0%,rgba(212,175,106,.20),rgba(0,0,0,0) 60%),linear-gradient(135deg,#1b1631,#261d44);
 box-shadow:0 30px 80px -40px rgba(122,96,180,.7)}
article.post .cta::before{content:"✦";display:block;color:var(--gold);font-size:22px;margin-bottom:10px}
article.post .cta h2{font-size:clamp(26px,3.4vw,32px)}
article.post .cta p{font-size:16px;color:rgba(245,230,200,.8)}
article.post .cta a{text-decoration:none;box-shadow:0 10px 30px -8px rgba(212,175,106,.6);transition:transform .2s}
article.post .cta a:hover{transform:translateY(-2px)}
.rel{margin:50px 0 10px}
.rel>h2{font-size:28px;color:#fff3da;text-align:center;margin:0 0 22px;font-weight:500}
.rel-grid{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.rel-grid a{display:flex;flex-direction:column;height:100%;text-decoration:none;border:1px solid rgba(212,175,106,.18);border-radius:18px;overflow:hidden;
 background:rgba(255,255,255,.025);transition:transform .25s,border-color .25s}
.rel-grid a:hover{transform:translateY(-4px);border-color:rgba(212,175,106,.5)}
.rel-grid picture{display:contents}
.rel-grid img{width:100%;aspect-ratio:16/10;object-fit:cover;display:block;border:0;border-radius:0;margin:0}
.rel-grid .n{aspect-ratio:16/10;display:flex;align-items:center;justify-content:center;font-size:40px;color:var(--gold);background:linear-gradient(135deg,#1b1631,#261d44)}
.rel-grid h3{font-size:19px!important;line-height:1.25;color:#fff3da!important;margin:14px 16px 16px!important;font-weight:500}
@media(max-width:720px){.rel-grid{grid-template-columns:1fr}.rel-grid a{flex-direction:row}.rel-grid img,.rel-grid .n{width:120px;aspect-ratio:1;flex:0 0 120px}.rel-grid h3{font-size:17px!important;margin:12px 14px!important}}
.rel .rel-grid li{margin:0}
article.post .rel a{text-decoration:none}
.rel-l{display:flex;flex-wrap:wrap;justify-content:center;gap:9px;margin:24px 0 0;font-family:"Avenir Next","Segoe UI",system-ui,sans-serif}
.rel-l b{flex:0 0 100%;text-align:center;font-weight:500;font-size:15px;color:#cfc3a4;margin:0 0 3px}
article.post .rel-l a{padding:8px 15px;border:1px solid rgba(212,175,106,.3);border-radius:999px;color:#f3e6c4;font-size:15px;line-height:1.3;transition:border-color .25s}
article.post .rel-l a:hover{border-color:rgba(212,175,106,.75)}
@media(max-width:720px){.rel{margin-top:38px}.rel>h2{font-size:25px;margin-bottom:16px}.rel-grid{gap:11px}.rel-grid a{align-items:center}.rel-grid img,.rel-grid .n{width:96px;flex-basis:96px}.rel-l{margin-top:20px;gap:8px}}
.bidx .alist{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.bidx .alist li{margin:0}
.bidx .alist a{flex-direction:column;gap:0;padding:0;overflow:hidden;height:100%;border-radius:20px;border-color:rgba(212,175,106,.16);transition:transform .25s,border-color .25s}
.bidx .alist a:hover{transform:translateY(-4px)}
.bidx .alist .th{width:100%;height:auto;flex:none;aspect-ratio:16/10;border:0;border-radius:0}
.bidx .alist .th img{object-position:center}
.bidx .alist .tw{padding:16px 20px 20px}
.bidx .alist h2{font-size:23px;line-height:1.2}
.bidx .alist li:first-child{grid-column:1/-1}
.bidx .alist li:first-child .th{aspect-ratio:21/9}
.bidx .alist li:first-child h2{font-size:30px}
@media(max-width:640px){.bidx .alist{grid-template-columns:1fr}.bidx .alist li:first-child .th{aspect-ratio:16/10}}
/* 06-11 : encadré « À pratiquer dans l'application » en haut des articles + puces des catégories en fin d'article */
article.post .ap-prat{display:flex;flex-wrap:wrap;align-items:center;gap:14px 18px;margin:26px 0 30px;padding:14px 16px;border:1px solid rgba(212,175,106,.38);border-radius:18px;background:linear-gradient(135deg,rgba(212,175,106,.08),rgba(255,255,255,.015))}
article.post .ap-prat a{text-decoration:none}
article.post .ap-prat-c{display:flex;align-items:center;gap:14px;flex:1 1 300px;min-width:0;color:inherit}
article.post .ap-prat-c img{width:76px;height:76px;border-radius:14px;object-fit:cover;flex:none;margin:0}
article.post .ap-prat-c>span{display:flex;flex-direction:column;gap:3px;min-width:0}
article.post .ap-prat em{font-style:normal;font-family:'Avenir Next',sans-serif;font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:var(--gold)}
article.post .ap-prat b{font-family:'Cormorant Garamond',Georgia,serif;font-size:22px;line-height:1.2;color:#fff7e8;font-weight:600}
article.post .ap-prat-c span span{font-size:14px;color:var(--muted)}
article.post .ap-prat i{font-style:normal;font-size:13.5px;color:var(--gold)}
article.post .ap-prat-c:hover b{color:var(--gold)}
article.post .ap-prat-dl{flex:none;display:inline-block;background:linear-gradient(135deg,#D4AF6A,#b8934f);color:#161122;font-weight:600;font-family:'Avenir Next',sans-serif;font-size:14.5px;padding:11px 20px;border-radius:99px;box-shadow:0 8px 24px -10px rgba(212,175,106,.7)}
@media(max-width:560px){article.post .ap-prat-dl{width:100%;text-align:center}}
article.post .ap-prat-p{flex:1 1 100%;display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin:0;padding:12px 2px 2px;border-top:1px dashed rgba(212,175,106,.32);color:inherit}
article.post .ap-prat-p b{font-size:19px}
article.post .ap-prat-p::after{content:"→";color:var(--gold);font-size:15px}
article.post .ap-prat-p:hover b{color:var(--gold)}
article.post .ap-links{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:8px 0 22px}
article.post .ap-links a{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:6px 14px;font-family:'Avenir Next',sans-serif;font-size:13.5px;color:var(--muted);text-decoration:none}
article.post .ap-links a:hover{border-color:var(--gold);color:var(--gold)}
"""
PROGRESS_JS = ('<div class="progress" aria-hidden="true"><span></span></div><script>(function(){var b=document.querySelector(".progress span");'
               'function u(){var d=document.documentElement,h=d.scrollHeight-d.clientHeight;b.style.width=(h>0?Math.min(100,d.scrollTop/h*100):0)+"%"}'
               'addEventListener("scroll",u,{passive:true});u()})();</script>')
SEC_LABEL = {'fr': 'Partie', 'en': 'Part', 'es': 'Parte'}

def load():
    arts = json.load(open(f'{ROOT}/_queue/articles.json', encoding='utf-8'))
    return arts

def section_html(lang, sid):
    return open(f'{ROOT}/_queue/sections/{lang}/{sid}.html', encoding='utf-8').read()

SCHEMA_PREFIX = re.compile(r'^(Schéma|Diagram|Esquema|Sch&#x27;ema)\s*[—-]\s*', re.I)

def _slugify(txt):
    import unicodedata
    t = unicodedata.normalize('NFKD', re.sub('<[^>]+>', '', txt)).encode('ascii', 'ignore').decode()
    t = re.sub(r'[^a-zA-Z0-9]+', '-', t).strip('-').lower()
    return t[:60] or 'section'

def enrich_body(body, lang):
    """Corps prêt pour le web : chaque schéma devient une figure légendée,
    chaque h3 reçoit une ancre, et un sommaire s'ajoute si l'article est long."""
    def fig(m):
        tag, alt = m.group(0), m.group(1)
        cap = SCHEMA_PREFIX.sub('', alt)
        return f'<figure>{tag}<figcaption>{cap}</figcaption></figure>'
    body = re.sub(r'<img [^>]*alt="([^"]+)"[^>]*/?>(?!\s*<figcaption)', fig, body)
    heads, seen = [], set()
    def anchor(m):
        txt = m.group(1)
        base = _slugify(txt); hid = base; k = 2
        while hid in seen: hid = f'{base}-{k}'; k += 1
        seen.add(hid)
        heads.append((hid, re.sub('<[^>]+>', '', txt)))
        return f'<h3 id="{hid}">{txt}</h3>'
    body = re.sub(r'<h3>(.*?)</h3>', anchor, body)
    # Hiérarchie des titres sans saut (h2 → h4 devient h2 → h3) : lecteurs d'écran et moteurs.
    niveau = [1]
    def suite(m):
        n = int(m.group(1)); n = min(n, niveau[0] + 1); niveau[0] = n
        return f'<h{n}{m.group(2)}>{m.group(3)}</h{n}>'
    body = re.sub(r'<h([2-6])([^>]*)>(.*?)</h\1>', suite, body, flags=re.S)
    toc = ''
    if len(heads) >= 4:
        items = ''.join(f'<li><a href="#{h}">{E(t)}</a></li>' for h, t in heads)
        toc = f'<nav class="toc"><b>{E(TOC_LABEL[lang])}</b><ul>{items}</ul></nav>'
    return toc, body

def words(txt):
    return len(re.sub('<[^>]+>', ' ', txt).split())

def x_default(langs):
    """29-11 (audit final M-04) : la version par défaut d'un groupe de langues — l'anglais s'il existe, sinon le français
    (comme l'accueil) ; None pour une page française ou espagnole seule."""
    langs = list(langs or LANGS)
    if 'en' in langs: return 'en'
    if 'fr' in langs and len(langs) >= 2: return 'fr'
    return None


# 29-11 (audit final I-02, M-07, M-23) : image de partage 1200 × 630 en JPEG pour chaque image principale du site, faite à partir de
# l'image elle-même (fond = la même image floutée, sans texte ajouté) par ~/Documents/seo-meditadream-1127/audit-final-2811/correction/
# outils/partage.py ; table _tools/partage.json {chemin de l'image : chemin de l'image de partage}. Une image sans version de partage
# (nouvelle image publiée par un robot) garde l'ancienne balise : rien ne casse.
try:
    PARTAGE = json.load(open(os.path.join(ROOT, '_tools', 'partage.json'), encoding='utf-8'))
except Exception:
    PARTAGE = {}


def partage(image):
    """chemin de l'image de partage 1200 × 630 d'une image du site, ou None."""
    sp = PARTAGE.get(image)
    return sp if sp and os.path.exists(ROOT + sp) else None


# 29-11 (audit final M-08, M-13, M-17) : dates de parution avec l'heure de Paris et son fuseau. Articles du lundi : le robot publie
# à 7 h UTC ; série française : l'heure prévue (publish_at, heure de Paris). Heure d'été du dernier dimanche de mars au dernier
# dimanche d'octobre (1 h UTC), sans tzdata (GitHub Actions).
def _dernier_dimanche(y, m):
    d = datetime(y, m + 1, 1, tzinfo=timezone.utc) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() + 1) % 7)


def decalage_paris(u):
    """décalage de Paris (heures) à l'instant UTC u."""
    debut = _dernier_dimanche(u.year, 3).replace(hour=1); fin = _dernier_dimanche(u.year, 10).replace(hour=1)
    return 2 if debut <= u < fin else 1


def instant_paris(jour, heure=None):
    """datetime avec fuseau de Paris : jour 'AAAA-MM-JJ' ; heure 'HH:MM' de Paris, ou None pour 7 h UTC (robot du lundi)."""
    y, m, d = (int(x) for x in jour[:10].split('-'))
    if heure:
        hh, mm = (int(x) for x in heure.split(':')[:2])
        u = datetime(y, m, d, hh, mm, tzinfo=timezone.utc) - timedelta(hours=1)   # approximation suffisante pour choisir le fuseau
        dec = decalage_paris(u)
        return datetime(y, m, d, hh, mm, tzinfo=timezone(timedelta(hours=dec)))
    u = datetime(y, m, d, 7, 0, tzinfo=timezone.utc)
    return u.astimezone(timezone(timedelta(hours=decalage_paris(u))))


def iso_paris(jour, heure=None):
    return instant_paris(jour, heure).isoformat()


def head(lang, title, desc, path_of, canonical, image, extra_ld='', kw='', img_alt='', og_type='article', langs=None, img_wh=None,
         pub=None, mod=None):
    """path_of(x) → chemin de la version dans la langue x (pour hreflang). pub / mod : dates ISO de parution et de mise à jour
    (article:published_time / article:modified_time des articles). kw n'est plus écrit (29-11, audit M-16 : balise meta keywords
    ignorée par Google ; le champ reste dans les données structurées)."""
    alts = ''.join(f'<link rel="alternate" hreflang="{x}" href="{BASE}{path_of(x)}">' for x in (langs or LANGS))
    xd = x_default(langs)
    if xd:  # 29-11 (M-04) : sans version anglaise, la version française sert de x-default
        alts += f'<link rel="alternate" hreflang="x-default" href="{BASE}{path_of(xd)}">'
    kw_tag = ''
    if image == '/assets/brand/og-image.jpg' and (not img_alt or img_alt == 'MeditaDream'): img_alt = OG_IMAGE_ALT[lang]
    sp = partage(image)
    if sp: image, img_wh = sp, (1200, 630)
    if img_wh is None and image.startswith('/assets/'):
        img_wh = webp_size(ROOT + image)
    if og_type == 'article' and pub:
        kw_tag += f'<meta property="article:published_time" content="{pub}">' + (f'<meta property="article:modified_time" content="{mod}">' if mod else '')
    mime = {'webp': 'image/webp', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png'}.get(image.rsplit('.', 1)[-1].lower())
    img_dim = ((f'<meta property="og:image:width" content="{img_wh[0]}"><meta property="og:image:height" content="{img_wh[1]}">' if img_wh else '')
               + (f'<meta property="og:image:type" content="{mime}">' if mime else ''))
    alt_tag = (f'<meta property="og:image:alt" content="{E(img_alt)}">'
               f'<meta name="twitter:image:alt" content="{E(img_alt)}">') if img_alt else ''
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{BASE}{canonical}">{alts}
<meta name="robots" content="index,follow,max-image-preview:large"><meta name="theme-color" content="#0A0A14">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="MeditaDream">{kw_tag}
<meta property="og:url" content="{BASE}{canonical}"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{BASE}{image}">{img_dim}{alt_tag}
<meta property="og:locale" content="{OG_LOCALE[lang]}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{BASE}{image}">
{extra_ld}
{HEAD_ICONES}{BANNIERE}
<link rel="alternate" type="application/rss+xml" title="MeditaDream" href="{BASE}/{lang}/blog/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&display=swap" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&display=swap"></noscript>
<style>{CSS}{POST_CSS}{MOBILE_CSS}</style></head><body>"""

def header_html(lang, blog_path_of):
    t = T[lang]
    lg = ''.join(f'<a href="{blog_path_of(x)}" class="{"on" if x == lang else ""}">{x.upper()}</a>' for x in LANGS)
    mnu = app_pages.piliers.menu_html(lang, extra=[(t['blog'], f'/{lang}/blog/')],   # 24-10 : les 9 pages piliers dans le menu principal
                                      langs=[(x, blog_path_of(x)) for x in LANGS])   # 11-12 : langues reprises dans le menu du téléphone
    return f'<header><div class="wrap"><a href="../" class="b">{E(t["back"])}</a><a href="./" class="hx">{E(t["blog"])}</a>{mnu}<div class="lg">{lg}</div></div></header>' + app_pages.piliers.MENU_JS

APROPOS_T = {'fr': 'À propos', 'en': 'About', 'es': 'Quiénes somos'}

def apropos_path(lang):
    """27-11 : adresse de la page « À propos » de la langue (clé apropos de _tools/themes_<langue>.json), ou None."""
    try:
        d = json.load(open(f'{ROOT}/_tools/themes_{lang}.json', encoding='utf-8'))
        return f'/{lang}/{d["apropos"]["slug"]}.html' if 'apropos' in d else None
    except Exception:
        return None

MENTIONS_T = {'fr': 'Mentions légales', 'en': 'Legal notice', 'es': 'Aviso legal'}   # 25-12 : pages /<langue>/legal.html, obligatoires (éditeur : ECSP Socially Performing)
def footer_html(lang):
    import partenaires
    villes = '<a href="/fr/formation-meditation/">Formations par ville</a>' if lang == 'fr' else ''
    ap = apropos_path(lang)
    apropos = f'<a href="{ap}">{E(APROPOS_T.get(lang, "About"))}</a>' if ap else ''
    try:   # 28-11 : outil en ligne (exercice de respiration guidé) ; 08-12 : la page d'ensemble des outils gratuits
        import outils
        hub = outils.chemin(lang, None)
        if hub:
            outil = f'<a href="{hub}">{E(outils.COMMUN[lang]["outils_t"])}</a>'
        else:
            ou = json.load(open(f'{ROOT}/_tools/outils_{lang}.json', encoding='utf-8'))['respiration']
            outil = f'<a href="/{lang}/{ou["slug"]}.html">{E(ou["fil"])}</a>'
    except Exception:
        outil = ''
    return f'<footer><div class="wrap"><span>MeditaDream</span><a href="../">meditadream.com/{lang}</a><a href="./">{E(T[lang]["blog"])}</a>{villes}{outil}{apropos}{partenaires.lien_pied(lang)}<a href="/{lang}/legal.html">{MENTIONS_T[lang]}</a></div></footer>'   # 19-12 : lien discret vers les partenaires (20-12 : dans les trois langues)

# 27-11 : article du lundi → séance dont l'extrait s'écoute dans l'article
EXTRAIT_ARTICLE = {'intro': 'appren08', 'scan': 'appren01', 'dormir': 'corpsc03', 'cinqminutes': '4minut01', 'chakras': 'chakra01',
                   'reve': 'reves01', 'astral': 'microd01', 'emc': 'trance01', 'ombre': 'ombre01',
                   # 02-12 : les autres articles du lundi
                   'posture': 'appren08', 'respiration': 'appren02', 'pensees': 'appren02', 'pleineconscience': 'appren08', 'matin': 'appren02',
                   'programme': 'appren08', 'techniques': 'tradi01', 'bienveillance': 'cons06', 'quotidien': '4minut01',
                   'guide-trouver': 'guides01', 'guide-signes': 'guides01', 'astral-signes': 'microd01', 'astral-dangers': 'microd01', 'lucide-risques': 'reves01',
                   'science': 'appren02', 'histoire': 'buddhi01', 'symboles': 'lieux01'}

EXTRAIT_HAUT = {'intro', 'scan', 'dormir', 'cinqminutes', 'chakras', 'reve', 'astral', 'emc', 'ombre'}   # extrait en haut de l'article


def registre_vous(lang, texte):
    """29-11 (audit M-12) : vrai si un texte français vouvoie plus qu'il ne tutoie (les encadrés de l'app suivent alors le « vous »)."""
    if lang != 'fr': return False
    t = re.sub(r'<[^>]+>', ' ', texte)
    vous = len(re.findall(r'\b(?:vous|votre|vos)\b', t, re.I))
    tu = len(re.findall(r'\b(?:tu|ton|ta|tes|toi)\b|\bt’|\bt\'', t, re.I))
    return vous > tu


def render_article(a, lang, arts):
    t = T[lang]
    body = ''.join(section_html(lang, sid) for sid in a['sections'])
    mins = max(2, round(words(body) / 200))
    img = f'/assets/blog/{_img_slug(a, lang)}' if a.get('image') is not None else '/assets/brand/og-image.jpg'
    vous = registre_vous(lang, body)
    pub = iso_paris(a['published'])   # 29-11 (M-08) : heure de parution du robot (7 h UTC) avec le fuseau de Paris
    jm = max(a.get('modified') or a['published'], a['published'])
    mod = pub if jm == a['published'] else iso_paris(jm)
    imgs = [BASE + (partage(img) or img)]   # 29-11 (M-07) : l'image de partage 1200 × 630 (Google veut au moins 1200 px de large)
    # 27-11 : extrait à écouter de la séance du sujet (articles du lundi qui parlent d'une pratique précise) ; 29-11 (M-06) : décrit
    # aussi en données structurées (AudioObject), comme sur les autres pages à extrait
    ext_html, ext_ld = '', None
    try:
        xid = EXTRAIT_ARTICLE.get(a['id'])
        if xid: ext_html, ext_ld = app_pages.extrait_audio(sys.modules[__name__], lang, xid, vous=vous, ici=f'/{lang}/blog/{a["slug"][lang]}.html')
    except Exception:
        ext_html, ext_ld = '', None
    ld = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'Article', 'headline': a['title'][lang], 'description': a['desc'][lang],
             'image': imgs[0], 'datePublished': pub, 'dateModified': mod, 'inLanguage': lang,   # 28-11 : jamais avant la parution
             'keywords': a.get('kw', {}).get(lang, ''), 'articleSection': SECTION_LABEL[lang],
             'mainEntityOfPage': f'{BASE}/{lang}/blog/{a["slug"][lang]}.html',
             'author': {'@type': 'Organization', 'name': 'MeditaDream', 'url': BASE + (apropos_path(lang) or '/')},   # 27-11 : l'auteur renvoie à la page « À propos »
             'publisher': {'@type': 'Organization', 'name': 'MeditaDream',
                           'logo': {'@type': 'ImageObject', 'url': f'{BASE}/assets/brand/logo.png'}}},
            {'@type': 'WebSite', 'name': 'MeditaDream', 'url': BASE + '/', 'inLanguage': lang},
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'MeditaDream', 'item': f'{BASE}/{lang}/'},
                {'@type': 'ListItem', 'position': 2, 'name': T[lang]['blog'], 'item': f'{BASE}/{lang}/blog/'},
                {'@type': 'ListItem', 'position': 3, 'name': a['title'][lang]}]},
        ] + ([{'@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q,
                 'acceptedAnswer': {'@type': 'Answer', 'text': r}}
                for q, r in a['faq'][lang]]}] if (a.get('faq') or {}).get(lang) else [])   # 28-11 : une FAQ peut n'exister que dans une langue
          + ([ext_ld] if ext_ld else []),
    }
    ld_tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
    path_of = lambda x: f'/{x}/blog/{a["slug"][x]}.html'
    art_kw = ', '.join(x for x in (a.get('kw', {}).get(lang, ''), SITE_KW[lang].split(', ', 1)[0]) if x)
    img_alt = HERO_ALTS.get((a.get('image'), lang), a['title'][lang]) if a.get('image') is not None else a['title'][lang]
    # 20-11 (audit SEOptimer « Augmenter la longueur de la balise Title ») : « seo_title » facultatif, par langue, pour la
    # balise <title> seule ; le H1 et le reste gardent « title »
    h = head(lang, (a.get('seo_title') or {}).get(lang) or a['title'][lang], a['desc'][lang], path_of, path_of(lang), img, ld_tag, kw=art_kw, img_alt=img_alt,
             pub=pub, mod=mod)
    h += header_html(lang, lambda x: f'../../{x}/blog/{a["slug"][x]}.html')
    g = blog_hubs.SERIES_GROUP.get(a['id'], 'bases'); hl = blog_hubs.group_link(lang, g, HUB_ACT)
    h += PROGRESS_JS
    h += (f'<main class="wrap post-main"><article class="post"><div class="post-head"><nav class="crumbs"><a href="../">MeditaDream</a>'
          f'<span>›</span><a href="./">{E(T[lang]["blog"])}</a>'
          + (f'<span>›</span><a href="{hl}">{E(blog_hubs.HUBS[lang][g]["h1"])}</a>' if hl else '')
          + f'</nav><h1>{E(a["title"][lang])}</h1>')
    h += (f'<div class="meta"><span>{E(t["published_on"])} {E(fmt_date(a["published"], lang))}</span>'
          f'<span>{mins} {E(t["read"])}</span></div></div>')
    h += f'<p class="lead">{E(a["desc"][lang])}</p>'
    if a.get('intro'):
        h += f'<p class="intro">{E(a["intro"][lang])}</p>'
    if a.get('hero') is not None:
        sl = SCHEMA_FILES[a['hero']][lang]
        alt = HERO_ALTS.get((a['hero'], lang), a['title'][lang])
        cap = SCHEMA_PREFIX.sub('', alt)
        dim = webp_size(f'{ROOT}/assets/blog/{sl}-{lang}.webp')
        wh = f'width="{dim[0]}" height="{dim[1]}"' if dim else 'width="960"'
        h += (f'<figure class="hero"><img src="../../assets/blog/{sl}-{lang}.webp" alt="{E(alt)}" '
              f'{wh} fetchpriority="high" decoding="async"><figcaption>{E(cap)}</figcaption></figure>')
    toc, body = enrich_body(body, lang)
    figs = blog_fr.photo_figs(a.get('photos'), lang, a['title'][lang])
    if figs:
        # photos d'ambiance : une paire au milieu de l'article, entre deux blocs
        cuts = [m.start() for m in re.finditer(r'\n\s*<div class="(?:card|section-head)"', body)]
        pos = cuts[max(2, round(len(cuts) * 0.55))] if len(cuts) >= 4 else (cuts[-1] if cuts else len(body))
        cls = 'pair' if len(figs) > 1 else 'ph r'
        body = body[:pos] + f'<figure class="{cls}">{"".join(figs[:2])}</figure>' + body[pos:]
    # 06-11 : en haut de l'article, la catégorie de séances du sujet (lien visible) et le bouton de téléchargement
    try:
        h += app_pages.practice_card(lang, a['slug']['fr'], g)
    except Exception:
        pass
    ext_haut = a['id'] in EXTRAIT_HAUT   # 02-12 : ailleurs, l'extrait vient après le texte
    if ext_haut: h += ext_html
    h += toc + f'<div class="body">{body}</div>'
    if (a.get('takeaways') or {}).get(lang):   # 28-11 : par langue (ne casse plus les autres langues)
        pts = ''.join(f'<li>{E(x)}</li>' for x in a['takeaways'][lang])
        h += f'<aside class="take"><b>{E(TAKE_LABEL[lang])}</b><ul>{pts}</ul></aside>'
    try:   # 08-12 : panneau « Outils gratuits » (outils choisis d'après le sujet de l'article, _tools/outils.py)
        import outils
        h += outils.panneau(lang, ' '.join([a['slug'][lang], a['title'][lang], (a.get('kw') or {}).get(lang, '')]))
    except Exception:
        pass
    if not ext_haut: h += ext_html
    if (a.get('faq') or {}).get(lang):
        qa = ''.join(f'<details><summary>{E(q)}</summary><p>{E(r)}</p></details>' for q, r in a['faq'][lang])
        h += f'<section class="afaq"><h2>{E((a.get("faq_titre") or {}).get(lang) or FAQ_LABEL[lang])}</h2>{qa}</section>'   # 20-12 : faq_titre = intertitre propre à l'article (mot principal)
    # 15-10 : chaque article renvoie vers les catégories de séances de son thème (maillage blog → pages de l'app)
    try:
        h += app_pages.practice_links(lang, blog_hubs.SERIES_GROUP.get(a['id'], 'bases'))
    except Exception:
        pass
    h += f'<div class="cta"><h2>{E(t["cta_t"])}</h2><p>{E(t["cta_p"])}</p><a href="/app/">✦ {E(t["cta_b"])}</a></div>'
    by_id = {o['id']: o for o in arts}
    others = [by_id[r] for r in RELATED.get(a['id'], []) if by_id.get(r, {}).get('published')]
    if not others:
        others = [o for o in arts if o.get('published') and o['id'] != a['id']][-3:]
    if others:
        h += f'<section class="rel"><h2>{E(t["other"])}</h2><ul class="rel-grid">'
        for o in others:
            th = (avec_carree(f'<img src="../../assets/blog/{_img_slug(o, lang)}" alt="" loading="lazy" width="640" height="400">', vignette(o['image'], lang), 720)
                  if o.get('image') is not None else '<span class="n">✦</span>')
            h += f'<li><a href="{o["slug"][lang]}.html">{th}<h3>{E(o["title"][lang])}</h3></a></li>'
        h += '</ul></section>'
    h += '</article></main>' + footer_html(lang) + '</body></html>'
    return h

def _img_slug(a, lang):
    # le nom du fichier image du schéma d'ouverture, dans la langue de la page
    from_slug = SCHEMA_FILES[a['image']][lang]
    return f'{from_slug}-{lang}.webp'

DERNIERS = {'fr': 'Derniers articles pour apprendre à méditer seul', 'en': 'Latest on the meditation blog', 'es': 'Últimos artículos'}

# 11-12 : page d'accueil du blog (grille de 4 aperçus par ligne + colonne des catégories)
BX_N = 24   # aperçus visibles d'emblée (6 rangées) ; « Voir plus » en montre 24 de plus
BX_T = {
    'fr': {'eye': 'Le blog MeditaDream', 'tous': 'Tous', 'tous_t': 'Blog de méditation : tous les articles', 'ordre': 'Du plus récent au plus ancien',
           'plus': 'Voir plus d’articles', 'cats': 'Les catégories', 'autres': 'Voir les {n} autres', 'autre1': 'Voir l’autre article'},
    'en': {'eye': 'The MeditaDream blog', 'tous': 'All', 'tous_t': 'Meditation blog: all articles', 'ordre': 'Newest first',
           'plus': 'Show more articles', 'cats': 'Categories', 'autres': 'See {n} more', 'autre1': 'See one more'},
    'es': {'eye': 'El blog de MeditaDream', 'tous': 'Todos', 'tous_t': 'Blog de meditación: todos los artículos', 'ordre': 'Del más reciente al más antiguo',
           'plus': 'Ver más artículos', 'cats': 'Las categorías', 'autres': 'Ver {n} más', 'autre1': 'Ver el otro artículo'},
}
BX_K = {'bases': '212,175,106', 'sommeil': '142,167,255', 'energie': '178,128,236', 'psy': '240,146,160', 'transe': '200,150,255',
        'vie': '125,200,170', 'lieux': '232,176,120', 'chamanisme': '230,128,90', 'astral': '110,200,230'}
BX_CSS = """
header .wrap,footer .wrap{max-width:1500px}
.bx{display:block}
.bx-w{max-width:1500px;margin:0 auto;padding:34px 24px 8px}
.bx-hd{max-width:860px;margin:0 0 24px}
.bx-eye{margin:0 0 12px;font:600 12px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:var(--gold)}
.bx-hd h1{font-size:clamp(38px,5vw,60px);line-height:1.04;margin:0 0 14px;color:#fff7e8;font-weight:500;text-wrap:balance}
.bx-hd .lead{margin:0;font-size:18.5px;line-height:1.55;color:var(--muted);max-width:68ch}
.bx-f{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 34px;padding:0 0 24px;border-bottom:1px solid var(--line)}
.bx-f a{display:inline-flex;align-items:center;gap:8px;padding:8px 15px;border-radius:99px;border:1px solid var(--line);background:rgba(255,255,255,.025);
 color:var(--muted);text-decoration:none;font:500 14px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:border-color .2s,color .2s,background .2s}
.bx-f a::before{content:"";flex:none;width:7px;height:7px;border-radius:50%;background:rgb(var(--k,212,175,106));box-shadow:0 0 8px rgba(var(--k,212,175,106),.7)}
.bx-f a:first-child::before{display:none}
.bx-f a span{font-size:12px;color:var(--dim);font-variant-numeric:tabular-nums}
.bx-f a:hover{border-color:rgba(var(--k,212,175,106),.6);color:#fff7e8}
.bx-f a[aria-current]{background:linear-gradient(135deg,#E2C285,#c49a55);border-color:transparent;color:#161122}
.bx-f a[aria-current] span{color:rgba(22,17,34,.72)}
.bx-f a[aria-current]::before{background:#161122;box-shadow:none}
.bx-g{display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:44px;align-items:start}
.bx-m{min-width:0}
.bx-mh{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 16px;margin:0 0 20px}
.bx-mh h2{margin:0;font-size:32px;line-height:1.1;color:#fff7e8;font-weight:500}
.bx-o{margin:0;font:13px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim);letter-spacing:.04em}
.bx-th{margin-left:auto;font:600 14px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--gold);text-decoration:none}
.bx-th:hover{text-decoration:underline}
.bx-cards{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:26px 18px}
.bx-cards li{margin:0;min-width:0}
.bx-cards li[hidden]{display:none}
.bx-cards a{display:flex;flex-direction:column;height:100%;box-sizing:border-box;text-decoration:none;color:inherit;border-radius:18px;overflow:hidden;
 border:1px solid rgba(255,255,255,.08);background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.012));transition:transform .25s,border-color .25s,box-shadow .25s}
.bx-cards a:hover,.bx-cards a:focus-visible{transform:translateY(-4px);border-color:rgba(var(--k),.6);box-shadow:0 20px 44px -24px rgba(var(--k),.75)}
.bx-im{position:relative;display:block;flex:none;aspect-ratio:16/10;overflow:hidden;background:radial-gradient(120% 120% at 20% 10%,rgba(var(--k),.38),#120f22 72%)}
.bx-im picture{display:contents}
.bx-im img{width:100%;height:100%;object-fit:cover;display:block;margin:0;border:0;border-radius:0;transition:transform .6s}
.bx-cards a:hover .bx-im img{transform:scale(1.05)}
.bx-im::after{content:"";position:absolute;inset:auto 0 0;height:50%;background:linear-gradient(0deg,rgba(10,10,20,.5),rgba(10,10,20,0));pointer-events:none}
.bx-tx em{position:relative;z-index:1;align-self:flex-start;margin:-26px 0 0 -6px;max-width:calc(100% + 12px);box-sizing:border-box;display:inline-flex;align-items:center;gap:6px;padding:5px 10px 4px;border-radius:99px;
 background:#12101f;border:1px solid rgba(var(--k),.5);
 font:600 10.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#fff7e8;font-style:normal}
.bx-tx em::before{content:"";flex:none;width:6px;height:6px;border-radius:50%;background:rgb(var(--k))}
.bx-ph{display:flex;align-items:center;justify-content:center;width:100%;height:100%;font:34px/1 'Cormorant Garamond',Georgia,serif;color:rgb(var(--k,212,175,106))}
.bx-tx{display:flex;flex-direction:column;gap:8px;padding:14px 16px 18px}
.bx-tx time{font:600 11.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:rgba(var(--k),.95)}
.bx-tx h3{margin:0;font:500 21px/1.18 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:pretty}
.bx-tx p{display:none}
.bx-more-w{margin:30px 0 0;text-align:center}
.bx-more{font:600 15px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#161122;background:linear-gradient(135deg,#E2C285,#c49a55);border:0;border-radius:99px;
 padding:14px 26px;cursor:pointer;box-shadow:0 12px 30px -14px rgba(212,175,106,.8);transition:transform .2s}
.bx-more:hover{transform:translateY(-2px)}
.bx-more-w[hidden]{display:none}
.bx-soon{margin:26px 0 0;color:var(--dim);font-size:15px;text-align:center}
.bx-soon a{color:#E9CF98;text-decoration:underline;text-decoration-color:rgba(212,175,106,.45);text-underline-offset:3px}.bx-soon a:hover{text-decoration-color:var(--gold)}
.bx-s{display:flex;flex-direction:column;gap:14px;min-width:0}
.bx-s>h2{margin:0 0 4px;font-size:26px;line-height:1.1;color:#fff7e8;font-weight:500}
.bx-sc{scroll-margin-top:90px;padding:14px 12px 12px;border-radius:18px;border:1px solid rgba(255,255,255,.08);
 background:radial-gradient(120% 70% at 0% 0%,rgba(var(--k),.12),rgba(var(--k),0) 60%),rgba(255,255,255,.02)}
.bx-sc h3{display:flex;align-items:center;gap:9px;margin:0 4px 8px;font:600 12px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.12em;text-transform:uppercase}
.bx-sc h3::before{content:"";flex:none;width:8px;height:8px;border-radius:50%;background:rgb(var(--k));box-shadow:0 0 10px rgba(var(--k),.85)}
.bx-sc h3 a{color:#fff7e8;text-decoration:none}
.bx-sc h3 a:hover{color:rgb(var(--k))}
.bx-sc h3 span{margin-left:auto;font-weight:500;letter-spacing:0;color:var(--dim);font-variant-numeric:tabular-nums}
.bx-sc ul{list-style:none;margin:0;padding:0;display:grid;gap:2px}
.bx-sc li{margin:0}
.bx-sc li a{display:flex;gap:11px;align-items:center;padding:6px;border-radius:12px;text-decoration:none;transition:background .2s}
.bx-sc li a:hover{background:rgba(var(--k),.1)}
.bx-sc li img,.bx-sc li .bx-ph{flex:0 0 54px;width:54px;height:54px;border-radius:11px;object-fit:cover;margin:0;border:1px solid rgba(255,255,255,.08)}
.bx-sc li .bx-ph{font-size:20px;background:rgba(var(--k),.12)}
.bx-sc li span{min-width:0}
.bx-sc li b{display:block;font:600 16px/1.18 'Cormorant Garamond',Georgia,serif;color:#f6ead2}
.bx-sc li time{display:block;margin-top:3px;font:11.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim)}
.bx-all{display:inline-block;margin:8px 6px 0;font:600 13px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgb(var(--k));text-decoration:none}
.bx-all:hover{text-decoration:underline}
.bx .otp{margin-top:40px}
@media(max-width:1320px){.bx-cards{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:1080px){.bx-g{grid-template-columns:1fr;gap:48px}.bx-s{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}.bx-s>h2{grid-column:1/-1}}
@media(max-width:760px){.bx-cards{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 14px}.bx-tx h3{font-size:19px}.bx-w{padding-top:24px}}
@media(max-width:520px){.bx-w{padding:20px 16px 6px}.bx-f{flex-wrap:nowrap;overflow-x:auto;margin:0 -16px 26px;padding:0 16px 18px;scrollbar-width:none}.bx-f::-webkit-scrollbar{display:none}
 .bx-f a{flex:none}.bx-cards{grid-template-columns:1fr;gap:12px}.bx-cards a{flex-direction:row;align-items:stretch;border-radius:16px}
 .bx-im{flex:0 0 116px;width:116px;aspect-ratio:auto;min-height:104px}.bx-tx em{display:none}.bx-tx{padding:12px 14px;gap:6px;justify-content:center}.bx-tx h3{font-size:18.5px}
 .bx-mh h2{font-size:27px}.bx-s{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){.bx-cards a,.bx-im img,.bx-more{transition:none}.bx-cards a:hover{transform:none}.bx-cards a:hover .bx-im img{transform:none}}
"""
BX_JS = r"""(function(){var m=document.querySelector('.bx');if(!m)return;
var C=[].slice.call(m.querySelectorAll('.bx-cards li')),N=%d,vu=N,f='',plus=m.querySelector('.bx-more'),pw=plus&&plus.parentNode,
t=m.querySelector('#bx-t'),t0=t.textContent,th=m.querySelector('.bx-th'),P=[].slice.call(m.querySelectorAll('.bx-f a'));
function voir(){var n=0;C.forEach(function(li){var ok=!f||li.getAttribute('data-c')===f;if(ok)n++;li.hidden=!ok||(!f&&n>vu);});if(pw)pw.hidden=!!f||vu>=C.length;}
function filtre(g,maj){f=g||'';var p=null;P.forEach(function(a){if((a.getAttribute('data-f')||'')===f){a.setAttribute('aria-current','true');p=a;}else a.removeAttribute('aria-current');});
t.textContent=f&&p?p.getAttribute('data-n'):t0;var hh=f&&p&&p.getAttribute('data-h');
if(hh){th.href=hh;th.textContent=th.getAttribute('data-tt').replace('{n}',p.getAttribute('data-n'))+' →';th.hidden=false;}else th.hidden=true;
voir();if(maj){try{history.replaceState(null,'',f?'#cat-'+f:location.pathname);}catch(e){}}}
function haut(){var r=m.querySelector('.bx-m').getBoundingClientRect();if(r.top<0||r.top>innerHeight*.6)scrollTo({top:scrollY+r.top-90,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});}
m.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-f]');if(!a)return;
if(a.closest('.bx-s')&&a.getAttribute('data-h'))return;e.preventDefault();filtre(a.getAttribute('data-f'),true);haut();});
if(plus)plus.addEventListener('click',function(){vu+=N;voir();});
var h=(location.hash||'').match(/^#cat-([a-z]+)$/);
if(h&&P.some(function(a){return a.getAttribute('data-f')===h[1];})){filtre(h[1],false);addEventListener('load',function(){setTimeout(haut,30);});}
})();""" % BX_N


def render_index(lang, arts):
    t = T[lang]
    pub = [a for a in arts if a.get('published')]
    path_of = lambda x: f'/{x}/blog/'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Blog', 'name': t['idx_title'], 'description': t['idx_desc'], 'url': f'{BASE}/{lang}/blog/',
         'inLanguage': lang, 'publisher': {'@type': 'Organization', 'name': 'MeditaDream', 'url': BASE + '/'},
         'blogPost': [{'@type': 'BlogPosting', 'headline': a['title'][lang], 'url': f'{BASE}/{lang}/blog/{a["slug"][lang]}.html',
                       'datePublished': iso_paris(a['published']), 'description': a['desc'][lang]} for a in reversed(pub)]},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'MeditaDream', 'item': f'{BASE}/{lang}/'},
            {'@type': 'ListItem', 'position': 2, 'name': t['blog']}]}]}
    ld_tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
    h = head(lang, t['idx_seo'], t['idx_desc'], path_of, path_of(lang), '/assets/brand/og-image.jpg',
             ld_tag, kw=SITE_KW[lang], img_alt='MeditaDream', og_type='website')
    h += header_html(lang, lambda x: f'../../{x}/blog/')
    # 11-12 (Edouard : « 4 articles par ligne en aperçu, classés par date, et à côté une colonne à droite avec les catégories,
    # 4 aperçus en tout petit et voir les autres ») : grille de tous les articles du plus récent au plus ancien, filtres par
    # catégorie, colonne des catégories. Les ancres #cat-<groupe> d'avant restent valables (bloc de la colonne + filtre).
    fr_items = blog_fr.index_items(blog_fr.load(), lang) if lang in ('fr', 'en', 'es') else []
    entries = [('a', a['published'], '', a, blog_hubs.SERIES_GROUP.get(a['id'], 'bases')) for a in pub] + \
              [('f', x['published'], x['order'], x, x.get('group') or 'bases') for x in fr_items]
    entries.sort(key=lambda e: (e[1], e[2]), reverse=True)
    par_cat = {}
    for e in entries: par_cat.setdefault(e[4] if e[4] in blog_hubs.ORDER else 'bases', []).append(e)
    cats = [g for g in blog_hubs.ORDER if par_cat.get(g)]
    CT, CTT = blog_hubs.CATS[lang], blog_hubs.CATS_T[lang]
    B = BX_T[lang]

    def infos(kind, a):
        """(adresse, titre, description, image ou None, texte alternatif, date)"""
        if kind == 'f':
            return f'{a["slug"]}.html', a['title'], a['desc'], a.get('thumb'), a.get('alt', ''), a['published']
        img = alt = None
        if a.get('image') is not None:
            alt = SCHEMA_PREFIX.sub('', HERO_ALTS.get((a['image'], lang), a['title'][lang]))
            img = vignette(a['image'], lang)
        return f'{a["slug"][lang]}.html', a['title'][lang], a['desc'][lang], img, alt or '', a['published']

    def carte(kind, a, g, k):
        u, ti, de, img, alt, d = infos(kind, a)
        p = petite_ou_rien(img)
        ss = f' srcset="../../assets/blog/{p} 320w, ../../assets/blog/{img} 640w" sizes="(max-width:520px) 105px, (max-width:760px) 46vw, 360px"' if p else ''
        im = (avec_carree(f'<img src="../../assets/blog/{img}"{ss} alt="{E(alt)}" loading="{"eager" if k < 4 else "lazy"}" decoding="async" width="640" height="400">', img, 520)
              if img else f'<span class="bx-ph" aria-hidden="true">✦</span>')
        return (f'<li data-c="{g}"' + (' hidden' if k >= BX_N else '') + f' style="--k:{BX_K.get(g, BX_K["bases"])}"><a href="{u}">'
                f'<span class="bx-im">{im}</span><span class="bx-tx"><em>{E(CT[g][0])}</em><time datetime="{d}">{E(fmt_date(d, lang))}</time>'
                f'<h3>{E(ti)}</h3><p>{E(de)}</p></span></a></li>')

    def mini(kind, a):
        u, ti, de, img, alt, d = infos(kind, a)
        img = carree(img) or petite_ou_rien(img) or img
        im = f'<img src="../../assets/blog/{img}" alt="" loading="lazy" decoding="async" width="64" height="64">' if img else '<span class="bx-ph">✦</span>'
        return f'<li><a href="{u}">{im}<span><b>{E(ti)}</b><time datetime="{d}">{E(fmt_date(d, lang))}</time></span></a></li>'

    theme = {g: blog_hubs.group_link(lang, g, HUB_ACT) for g in cats}
    h += (f'<main class="bx"><style>{BX_CSS}</style><div class="bx-w"><div class="bx-hd"><p class="bx-eye">✦ {E(B["eye"])}</p>'
          f'<h1>{E(t["idx_title"])}</h1><p class="lead">{E(t["idx_desc"])}</p></div>'
          f'<nav class="bx-f" aria-label="{E(CTT[0])}"><a href="#tous" data-f="" aria-current="true">{E(B["tous"])} <span>{len(entries)}</span></a>'
          + ''.join(f'<a href="#cat-{g}" data-f="{g}" data-h="{theme[g] or ""}" data-n="{E(CT[g][0])}" style="--k:{BX_K.get(g, BX_K["bases"])}">'
                    f'{E(CT[g][0])} <span>{len(par_cat[g])}</span></a>' for g in cats)
          + '</nav><div class="bx-g"><section class="bx-m" aria-labelledby="bx-t">'
          f'<div class="bx-mh"><h2 id="bx-t">{E(B["tous_t"])}</h2><p class="bx-o">{E(B["ordre"])}</p><a class="bx-th" hidden data-tt="{E(CTT[1])}"></a></div>'
          '<ol class="bx-cards">' + ''.join(carte(kind, a, g, k) for k, (kind, _, _, a, g) in enumerate(entries)) + '</ol>'
          + (f'<p class="bx-more-w"><button type="button" class="bx-more">{E(B["plus"])}</button></p>'
             f'<noscript><style>.bx-cards li[hidden]{{display:block}}.bx-more-w{{display:none}}</style></noscript>' if len(entries) > BX_N else ''))
    try:   # 08-12 : panneau « Outils gratuits » (outils vedettes)
        import outils
        h += outils.panneau(lang, '')
    except Exception:
        pass
    # 11-12 (maillage) : la phrase sous la grille accepte [ancre](/adresse) et **gras** (piliers.rich échappe le reste du texte)
    h += f'<p class="bx-soon">{app_pages.piliers.rich(t["soon"])}</p></section><aside class="bx-s" aria-labelledby="bx-c"><h2 id="bx-c">{E(B["cats"])}</h2>'
    for g in cats:
        L = par_cat[g]; lien = theme[g] or f'#cat-{g}'
        h += (f'<section class="bx-sc" id="cat-{g}" style="--k:{BX_K.get(g, BX_K["bases"])}"><h3><a href="{lien}" data-f="{g}" data-h="{theme[g] or ""}">'
              f'{E(CT[g][0])}</a><span>{len(L)}</span></h3><ul>' + ''.join(mini(kind, a) for kind, _, _, a, _ in L[:4]) + '</ul>'
              + (f'<a class="bx-all" href="{lien}" data-f="{g}" data-h="{theme[g] or ""}">{E(B["autres"].format(n=len(L) - 4) if len(L) > 5 else B["autre1"])} →</a>' if len(L) > 4
                 else (f'<a class="bx-all" href="{lien}">{E(CTT[1].format(n=CT[g][0]))} →</a>' if theme[g] else ''))
              + '</section>')
    h += f'</aside></div></div><script>{BX_JS}</script></main>'
    h += footer_html(lang) + '</body></html>'
    return h

def render_sitemap(arts):
    urls = []
    def block(path_of):
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{BASE}{path_of(x)}"/>' for x in LANGS)
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{path_of("en")}"/>'
        return alts
    fr_seuls = blog_fr.load()
    dern = max([a['published'] for a in arts if a.get('published')] + [a['published'] for a in fr_seuls if a.get('published')], default=None)
    lm = f'<lastmod>{dern}</lastmod>' if dern else ''
    for x in LANGS:
        urls.append(f'<url><loc>{BASE}/{x}/blog/</loc>{lm}{block(lambda y: f"/{y}/blog/")}</url>')
    for a in arts:
        if not a.get('published'):
            continue
        pa = lambda y, a=a: f'/{y}/blog/{a["slug"][y]}.html'
        for x in LANGS:
            urls.append(f'<url><loc>{BASE}{pa(x)}</loc><lastmod>{max(a.get("modified") or a["published"], a["published"])}</lastmod>{block(pa)}</url>')  # 23-10 : date de mise à jour (28-11 : jamais avant la parution)
    urls += blog_fr.sitemap_urls(sys.modules[__name__], fr_seuls)
    urls += blog_hubs.sitemap_urls(sys.modules[__name__], HUB_ACT)
    urls += app_pages.sitemap_urls(sys.modules[__name__], APP_WRITTEN)
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + ''.join(urls) + '</urlset>')

APP_WRITTEN = []  # pages de l'application écrites (chemin, versions par langue)
HUB_ACT = {}  # thèmes ayant une page, par langue (rempli par build)
SCHEMA_FILES = {}  # rempli au chargement depuis assets/blog (slug sans -lang)
def _load_schema_files():
    import collections
    files = os.listdir(f'{ROOT}/assets/blog')
    # reconstruit {n: {lang: slug}} n'est pas nécessaire : articles.json référence
    # l'index du schéma ; la table est fournie ici, figée à la génération.
    return json.load(open(f'{ROOT}/_queue/schema_files.json', encoding='utf-8'))

def vignette(n, lang):
    """02-12 : le schéma en 640 px pour les cartes (960 px et jusqu'à 128 ko étaient chargés), sinon le fichier d'origine."""
    b = f'{SCHEMA_FILES[n][lang]}-{lang}'
    return b + ('-640.webp' if os.path.exists(f'{ROOT}/assets/blog/{b}-640.webp') else '.webp')


def petite(img):
    """23-12 (vitesse) : nom de la copie de 320 px d'une vignette de 640 : les cartes du téléphone (118 px) et les listes « par thème » (54 px)
    chargeaient 35 à 72 Ko par image, 560 Ko par page."""
    return re.sub(r'(?:-640|-vig|-vineta)?\.webp$', '-320.webp', img)


def petite_ou_rien(img):
    return petite(img) if img and os.path.exists(f'{ROOT}/assets/blog/{petite(img)}') else None


def carree(img):
    """24-12 : petite image carrée (264 px, 14 Ko) là où la carte est carrée : téléphone, listes « par thème », pages de thème. Le personnage
    est entier et aucun mot du titre n'est coupé. Faite sur le Mac (atelier du blog, outils/faire_carres.py) ; sans elle, la vignette d'avant."""
    m = re.sub(r'(?:-640|-vig|-vineta)?\.webp$', '-mini.webp', img) if img else ''
    return m if m and os.path.exists(f'{ROOT}/assets/blog/{m}') else None


def avec_carree(balise, img, px):
    """La balise <img>, avec l'image carrée quand l'écran fait au plus px de large."""
    m = carree(img)
    return f'<picture><source media="(max-width: {px}px)" type="image/webp" srcset="../../assets/blog/{m}" width="264" height="264">{balise}</picture>' if m else balise


def petites_a_faire():
    """[(vignette, petite copie)] de tous les articles, publiés ou en attente : build_site.py les fabrique sur le Mac (le robot ne sait pas)."""
    global SCHEMA_FILES
    if not SCHEMA_FILES: SCHEMA_FILES = {int(k): v for k, v in _load_schema_files().items()}   # rempli par main() d'habitude
    v = [vignette(n, l) for n in SCHEMA_FILES for l in LANGS]
    f = os.path.join(ROOT, '_queue', 'articles_fr.json')
    if os.path.exists(f):
        a = json.load(open(f, encoding='utf-8'))
        # 24-12 : les photos anglaises et espagnoles sont dans leur propre version ; elles avaient été oubliées le 23-12.
        v += [q.get('vig') or q['src_s'] for x in (a if isinstance(a, list) else a['articles']) for q in (x.get('photo'), *((x.get(l) or {}).get('photo') for l in ('en', 'es'))) if q]
    return sorted({(x, petite(x)) for x in v if x and x.endswith('.webp') and os.path.exists(f'{ROOT}/assets/blog/{x}') and not carree(x)})   # 24-12 : l'image carrée la remplace


HERO_ALTS = {}
def _scan_hero_alts():
    """Alt réel de chaque schéma, relevé dans la langue de la page."""
    inv = {v[lang]: (n, lang) for n, v in SCHEMA_FILES.items() for lang in LANGS}
    for lang in LANGS:
        d = f'{ROOT}/_queue/sections/{lang}'
        for fn in sorted(os.listdir(d)):   # 28-11 : ordre fixe (l'ordre du disque différait entre le Mac et les robots GitHub : les textes des schémas changeaient d'une construction à l'autre)
            for m in re.finditer(r'src="\.\./\.\./assets/blog/([^"]+)-(?:fr|en|es)\.webp"[^>]*alt="([^"]+)"',
                                 open(f'{d}/{fn}', encoding='utf-8').read()):
                key = inv.get(m.group(1))
                if key and key not in HERO_ALTS:
                    HERO_ALTS[key] = html.unescape(m.group(2))   # 29-11 (audit I-08) : texte brut ; il était codé deux fois (« &amp;#x27; »)

def render_feed(lang, arts):
    t = T[lang]
    pub = [a for a in arts if a.get('published')]
    items = ''
    entries = [(a['published'], '', a['slug'][lang], a['title'][lang], a['desc'][lang]) for a in pub]
    if lang in ('fr', 'en', 'es'):
        entries += [(x['published'], x['order'], x['slug'], x['title'], x['desc']) for x in blog_fr.index_items(blog_fr.load(), lang)]
    entries.sort()
    # 29-11 (audit M-13) : dates au format RFC 822 exigé par RSS 2.0, avec l'heure de parution (heure de Paris)
    rfc = lambda d, o: email.utils.format_datetime(instant_paris(d, o[11:16] if o and o[:10] == d and len(o) >= 16 else None))
    for d, o, slug, title, desc in reversed(entries):
        link = f'{BASE}/{lang}/blog/{slug}.html'
        items += (f'<item><title>{E(title)}</title><link>{link}</link>'
                  f'<guid isPermaLink="true">{link}</guid>'
                  f'<pubDate>{rfc(d, o)}</pubDate>'
                  f'<description>{E(desc)}</description></item>')
    dernier = f'<lastBuildDate>{rfc(entries[-1][0], entries[-1][1])}</lastBuildDate>' if entries else ''
    return ('<?xml version="1.0" encoding="UTF-8"?>'
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
            f'<title>{E(t["idx_seo"])}</title><link>{BASE}/{lang}/blog/</link>'
            f'<description>{E(t["idx_desc"])}</description><language>{lang}</language>{dernier}'
            f'<atom:link href="{BASE}/{lang}/blog/feed.xml" rel="self" type="application/rss+xml"/>'
            + items + '</channel></rss>')

def liens_morts():
    """27-11 — les textes peuvent citer des articles programmés (ex. un article du lundi qui renvoie à un article de la série française
    qui sort plus tard). Tant que la page visée n'existe pas, le lien est retiré et son texte gardé ; chaque publication reconstruit
    le blog, donc le lien revient de lui-même le jour où la page est en ligne. Liens internes absolus seulement (/fr/…, /en/…, /es/…)."""
    n = 0
    rx = re.compile(r'<a\b[^>]*\bhref="(/(?:fr|en|es)/[^"#?]*)(?:[#?][^"]*)?"[^>]*>(.*?)</a>', re.S)
    for lang in LANGS:
        for dp, dn, fn in os.walk(f'{ROOT}/{lang}'):
            for f in fn:
                if not f.endswith('.html'): continue
                p = os.path.join(dp, f); s = open(p, encoding='utf-8').read()
                def rempl(m):
                    cible = ROOT + m.group(1) + ('index.html' if m.group(1).endswith('/') else '')
                    return m.group(0) if os.path.exists(cible) else m.group(2)
                s2 = rx.sub(rempl, s)
                if s2 != s:
                    n += len(rx.findall(s)) - len(rx.findall(s2)); open(p, 'w', encoding='utf-8').write(s2)
    if n: print(f'✓ liens vers des pages pas encore en ligne retirés (texte gardé) : {n}')


def build():
    global SCHEMA_FILES
    SCHEMA_FILES = {int(k): v for k, v in _load_schema_files().items()}
    _scan_hero_alts()
    arts = load()
    global HUB_ACT
    HUB_ACT = blog_hubs.active(sys.modules[__name__])
    for lang in LANGS:
        os.makedirs(f'{ROOT}/{lang}/blog', exist_ok=True)
        open(f'{ROOT}/{lang}/blog/index.html', 'w', encoding='utf-8').write(render_index(lang, arts))
        open(f'{ROOT}/{lang}/blog/feed.xml', 'w', encoding='utf-8').write(render_feed(lang, arts))
        for a in arts:
            if a.get('published'):
                open(f'{ROOT}/{lang}/blog/{a["slug"][lang]}.html', 'w', encoding='utf-8').write(render_article(a, lang, arts))
    fr_seuls = blog_fr.build(sys.modules[__name__])
    blog_hubs.build(sys.modules[__name__])
    global APP_WRITTEN
    APP_WRITTEN = app_pages.build(sys.modules[__name__])
    print(f'✓ pages de l’application (catégories, mondes, équipes) : {len(APP_WRITTEN)}')
    open(f'{ROOT}/sitemap-blog.xml', 'w', encoding='utf-8').write(render_sitemap(arts))
    print('✓ pages thématiques : ' + ', '.join(f'{l} {len(v)}' for l, v in HUB_ACT.items()))
    print(f'✓ articles en français seul : {len(blog_fr.published(fr_seuls))} publié(s), {len(fr_seuls) - len(blog_fr.published(fr_seuls))} programmé(s)')
    pub = sum(1 for a in arts if a.get('published'))
    print(f'✓ blog reconstruit : {pub} article(s) publié(s) × 3 langues + index + sitemap-blog.xml')
    liens_morts()   # 27-11 : un lien vers un article pas encore paru devient du texte simple
    import suite; suite.main(sys.modules[__name__])   # 19-12 : « À lire ensuite » du même sujet, et liens vers les pages du site
    import lectures; lectures.main(sys.modules[__name__])  # 07-12 : articles du blog choisis pour le sujet de chaque page hors blog
    import liens_sujet; liens_sujet.retirer()
    import liens_auto; liens_auto.main()  # 07-11 : liens internes automatiques vers les pages en ligne (mots-clés de la carte)
    liens_sujet.main()   # 19-12 : ligne « Sur le même sujet » et questions ajoutées sur les pages du site
    import seo_medias; seo_medias.main()  # texte alternatif + titre de chaque image, sitemaps images et vidéos
    import mots_medias; mots_medias.main()  # 28-11 : mot principal de la page dans ses médias (image principale, partage, audio, sitemap images)
    import typo_fr; typo_fr.main()  # 29-11 (audit final) : apostrophe typographique ’ dans tout le texte lu des pages françaises
    import llms_plus; llms_plus.main(sys.modules[__name__])   # 20-12 : outils, articles, villes et page entreprises dans llms.txt
    import redirections; redirections.main()  # 20-12 : renvoi des anciennes adresses d'articles (publications programmées avant le changement du 28-11)
    import mesure; mesure.main(False)  # balise Google Analytics + consentement sur toutes les pages

if __name__ == '__main__':
    build()
