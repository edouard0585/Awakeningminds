#!/usr/bin/env python3
"""Balise Google Analytics 4 (G-CFLRM9XKV2) avec consentement, injectée dans toutes les pages HTML du site.
Idempotent : le bloc entre <!--mesure:debut--> et <!--mesure:fin--> est remplacé à chaque passage.
Appelé après chaque générateur (build_site.py, publications du blog dans les actions GitHub).
Usage : python3 _tools/mesure.py            (toutes les pages)
        python3 _tools/mesure.py --verifier (liste les pages sans balise, code de sortie 1 s'il en manque)"""
import hashlib, os, re, sys
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GA = 'G-CFLRM9XKV2'
# 14-11 (demande d'Edouard : « Cloudflare Web Analytics et Microsoft Clarity ») : jeton du site dans Cloudflare Web Analytics
# (sans cookie, chargé pour tous les visiteurs) et projet Microsoft Clarity (chargé seulement après « Accepter »).
CF_TOKEN = '06a7178e079143f4ae03c9187a022455'
CLARITY = 'zdq328fktp'
JS = os.path.join(RACINE, 'assets', 'mesure.js')
BLOC = re.compile(r'\n?<!--mesure:debut-->.*?<!--mesure:fin-->', re.S)
POLITIQUE = {'fr': '/fr/privacy.html#site-web', 'en': '/en/privacy.html#website', 'es': '/es/privacy.html#sitio-web'}

def type_page(rel):
    p = rel.replace(os.sep, '/')
    if p in ('index.html', '404.html'): return 'accueil_langues' if p == 'index.html' else 'erreur_404'
    if p.split('/')[0] in ('app', 'app-store', 'google-play'): return 'telechargement'
    if '/blog/' in p: return 'blog_index' if p.endswith('/blog/index.html') else ('blog_theme' if '/theme' in p or '/themes/' in p else 'blog_article')
    if '/formation-meditation/' in p: return 'formation'
    if '/meditations/' in p or '/meditaciones/' in p: return 'categorie_meditation'
    if re.search(r'(entreprise|empresas|teams)\.html$', p): return 'entreprise'
    # 25-12 (« MeditaDream Rapport Global ») : outils, séances et objectifs comptés à part (avant : 'page')
    if re.match(r'^(fr/outils|en/tools|es/herramientas)/', p): return 'outils_index' if p.endswith('/index.html') else 'outil'
    if re.match(r'^(fr/seances|en/sessions|es/sesiones)/', p): return 'seance'
    if re.match(r'^(fr/objectifs|en/goals|es/objetivos)/', p): return 'objectif'
    if '/mondes/' in p or '/worlds/' in p or '/mundos/' in p: return 'monde'
    if re.search(r'(privacy|terms|support|legal|health)\.html$', p): return 'legal'
    if re.match(r'^(fr|en|es)/index\.html$', p): return 'accueil'
    return 'page'

def bloc(rel, html):
    m = re.search(r'<html[^>]*\blang="([a-z]{2})', html)
    lang = m.group(1) if m else 'en'
    v = hashlib.md5(open(JS, 'rb').read()).hexdigest()[:8]
    extra = (' data-cf="%s"' % CF_TOKEN if CF_TOKEN else '') + (' data-clarity="%s"' % CLARITY if CLARITY else '')
    return ('\n<!--mesure:debut--><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}'
            "gtag('consent','default',{analytics_storage:'denied',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',wait_for_update:500});"
            "try{var k=['consent_mesure_v2','consent_mesure_v1'];for(var i=0;i<2;i++){var c=JSON.parse(localStorage.getItem(k[i]));if(c){if(c.v==='oui'&&Date.now()-c.t<395*864e5)gtag('consent','update',{analytics_storage:'granted'});break}}}catch(e){}"
            "gtag('js',new Date());gtag('config','%s',{content_language:'%s',page_type:'%s',content_group:'%s'})</script>"
            # 06-11 (vitesse, INP) : gtag.js chargé 1,5 s après l'événement « load » au lieu de pendant l'affichage (il bloquait le fil
            # principal jusqu'à 460 ms sur mobile) ; les appels faits avant sont gardés dans dataLayer et envoyés à son arrivée
            '<script>(function(){var f=function(){var s=document.createElement("script");s.async=true;'
            's.src="https://www.googletagmanager.com/gtag/js?id=%s";document.head.appendChild(s)};'
            'var g=function(){if(document.readyState==="complete")setTimeout(f,1500);else addEventListener("load",function(){setTimeout(f,1500)})};'
            # 24-12 : une page ouverte d'avance (prerender, vitesse.py) n'est comptée qu'une fois vraiment affichée
            'if(document.prerendering)document.addEventListener("prerenderingchange",g,{once:true});else g()})()</script>'
            '<script src="/assets/mesure.js?v=%s" defer data-politique="%s" data-ga="%s" data-type="%s"%s data-fond="#14142a" data-texte="#F5E6C8" data-accent="#D4AF6A" data-accent-texte="#0A0A14"></script>'
            '<!--mesure:fin-->') % (GA, lang, type_page(rel), type_page(rel), GA, v, POLITIQUE.get(lang, POLITIQUE['en']), GA, type_page(rel), extra)

def pages():
    for d, sous, fich in os.walk(RACINE):
        sous[:] = [s for s in sous if not s.startswith(('.', '_')) and s != 'node_modules']
        for f in fich:
            if f.endswith('.html'): yield os.path.relpath(os.path.join(d, f), RACINE)

def main(verif=None):
    if verif is None: verif = '--verifier' in sys.argv
    manque, modifiees = [], 0
    for rel in pages():
        chemin = os.path.join(RACINE, rel)
        html = open(chemin, encoding='utf-8').read()
        if 'http-equiv="refresh"' in html and '<!--mesure:debut-->' not in html: continue  # pages de redirection : rien à mesurer
        if '</head>' not in html: continue
        if verif:
            if '<!--mesure:debut-->' not in html: manque.append(rel)
            continue
        neuf = BLOC.sub('', html).replace('</head>', bloc(rel, html) + '</head>', 1)
        if neuf != html:
            open(chemin, 'w', encoding='utf-8').write(neuf); modifiees += 1
    if verif:
        print('\n'.join(manque) or 'toutes les pages ont la balise'); sys.exit(1 if manque else 0)
    print('mesure : %d page(s) mises à jour' % modifiees)

if __name__ == '__main__':
    main()
