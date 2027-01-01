#!/usr/bin/env python3
"""Balise Google Analytics 4 (G-CFLRM9XKV2) avec consentement, injectée dans toutes les pages HTML du site.
Idempotent : le bloc entre <!--mesure:debut--> et <!--mesure:fin--> est remplacé à chaque passage.
Appelé après chaque générateur (build_site.py, publications du blog dans les actions GitHub).
Usage : python3 _tools/mesure.py            (toutes les pages)
        python3 _tools/mesure.py --verifier (liste les pages sans balise, code de sortie 1 s'il en manque)"""
import hashlib, html as H, os, re, sys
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

# 01-01-2027 (Edouard : tableau de bord Google Analytics complet) — chaque page porte un nom commun aux trois langues (celui de la
# page française) et une thématique : « La Forêt des Rêves » en fr, en et es compte comme un seul contenu dans les classements.
TECHNIQUES = {'exercice-de-respiration-coherence-cardiaque': 'Respiration', 'meditation-chakras': 'Chakras', 'qi-gong': 'Qi gong', 'reve-lucide': 'Rêve lucide',
    'transe-chamanique': 'Transe chamanique', 'visualisation': 'Visualisation', 'voyage-astral': 'Voyage astral', 'gestion-des-emotions': 'Gestion des émotions'}
FONCTIONS = {'application-meditation-en-images': 'Captures de l’application', 'creer-sa-meditation-guidee': 'Créer sa méditation', 'dragon-compagnon-meditation': 'Dragon compagnon',
    'guides-spirituels': 'Guides spirituels', 'journal-de-gratitude': 'Journal de gratitude', 'journal-de-reves-et-journaux': 'Les cinq journaux', 'oracle-meditation': 'Oracle',
    'sons-pour-dormir': 'Musique et sons pour dormir', 'video-application-meditation': 'Vidéo de l’application', 'alternative-gratuite-petit-bambou-calm-headspace': 'Alternative gratuite'}
SOMMEIL, ENERGIE, EMOTIONS, TRANSE, LIEUX, SAGESSES, ASTRAL, BASES, RESPIRER, SONS_T, MONDES_T, CHAMANE = ('Sommeil et rêves', 'Chakras et énergie', 'Émotions et vie intérieure', 'Transe et états de conscience',
    'Lieux sacrés et pèlerinages', 'Sagesses et guides spirituels', 'Voyage astral', 'Apprendre à méditer', 'Respiration et détente', 'Sons et musique', 'Mondes immersifs', 'Chamanisme')
THEMES = {   # page française (sans dossier ni .html) → thématique ; les articles du blog prennent celle de leur catégorie
    'exercice-de-respiration-coherence-cardiaque': RESPIRER, 'meditation-chakras': ENERGIE, 'qi-gong': ENERGIE, 'reve-lucide': SOMMEIL, 'transe-chamanique': CHAMANE, 'visualisation': MONDES_T,
    'voyage-astral': ASTRAL, 'gestion-des-emotions': EMOTIONS, 'journal-de-gratitude': EMOTIONS, 'journal-de-reves-et-journaux': SOMMEIL, 'sons-pour-dormir': SONS_T, 'guides-spirituels': SAGESSES,
    'exercices-de-decorporation': ASTRAL, 'meditation-amour-de-soi-gratitude': EMOTIONS, 'meditation-annales-akashiques': SAGESSES, 'meditation-bouddhiste-guidee': SAGESSES, 'meditation-chamanique-guidee': CHAMANE,
    'meditation-courte-4-minutes': BASES, 'meditation-dragon': MONDES_T, 'meditation-guidee-debutant': BASES, 'meditation-guidee-pour-dormir': SOMMEIL, 'meditation-guides-spirituels': SAGESSES,
    'meditation-lieux-sacres': LIEUX, 'meditation-non-duelle-guidee': TRANSE, 'meditation-qi-gong-guidee': ENERGIE, 'meditation-reve-eveille-transe': TRANSE, 'meditation-travail-ombre': EMOTIONS,
    'meditation-troisieme-oeil': ENERGIE, 'meditation-voyage-astral-guidee': ASTRAL, 'meditation-voyage-imaginaire': MONDES_T, 'meditations-du-monde': LIEUX, 'techniques-de-transe-guidee': TRANSE, 'visualisation-guidee': MONDES_T,
    'arbre-de-la-bodhi-meditation-guidee': SAGESSES, 'bodhisattva-guanyin-onze-visages': SAGESSES, 'bouddha-maitreya-meditation-guidee': SAGESSES, 'tara-bouddha-huit-dangers': SAGESSES, 'comment-calmer-sa-colere': EMOTIONS,
    'comment-se-calmer-rapidement': EMOTIONS, 'expansion-de-conscience-corps-de-lumiere': ENERGIE, 'la-peur-de-l-echec-meditation': EMOTIONS, 'manger-en-pleine-conscience': BASES,
    'meditation-ange-gardien-guide-de-lumiere': SAGESSES, 'meditation-auto-compassion': EMOTIONS, 'meditation-de-gratitude-guidee': EMOTIONS, 'meditation-pour-se-rendormir': SOMMEIL, 'meditation-sommeil-profond': SOMMEIL,
    'meditation-vie-anterieure': ASTRAL, 'peur-du-jugement': EMOTIONS, 'peur-du-noir-meditation-guidee': EMOTIONS, 'posture-de-l-arbre-qi-gong': ENERGIE, 'relaxation-5-minutes': RESPIRER,
    'respiration-en-pleine-conscience': RESPIRER, 'respiration-pour-dormir': SOMMEIL,
    'apaiser-anxiete': EMOTIONS, 'apprendre-a-mediter': BASES, 'bouddhisme-et-qi-gong': SAGESSES, 'concentration-et-creativite': BASES, 'confiance-en-soi': EMOTIONS, 'detente-du-corps': RESPIRER,
    'deuil-pardon-lacher-prise': EMOTIONS, 'developpement-spirituel': SAGESSES, 'gerer-ses-emotions': EMOTIONS, 'mieux-dormir': SOMMEIL, 'reduire-le-stress': EMOTIONS, 'reves-lucides': SOMMEIL,
    'transe-chamanisme-voyage-astral': TRANSE, 'voyage-interieur-mondes-immersifs': MONDES_T,
    'minuteur-en-ligne': BASES, 'chronometre-en-ligne': BASES, 'programme-de-meditation': BASES, 'quel-type-de-meditation': BASES, 'test-meditation': BASES, 'defi-7-jours': BASES, 'defi-14-jours': BASES,
    'defi-21-jours': BASES, 'defi-30-jours': BASES, 'mandala-anime': SAGESSES, 'symboles-spirituels': SAGESSES, 'bruit-blanc-sons-relaxants': SONS_T, 'inspirer-expirer': RESPIRER, 'body-scan-guide': RESPIRER,
    'relaxation-musculaire-progressive': RESPIRER, 'quiz-chakras': ENERGIE, 'meteo-des-emotions': EMOTIONS, 'test-de-stress': EMOTIONS, 'test-sommeil': SOMMEIL, 'calculateur-de-sommeil': SOMMEIL}
_pages, _hubs = {}, None

def themes_blog():   # adresse de la page de catégorie du blog → nom français de la catégorie
    global _hubs
    if _hubs is None:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import blog_hubs as B
        _hubs = {'/%s/blog/%s.html' % (l, x['slug']): B.CATS['fr'][k][0] for l in B.HUBS for k, x in B.HUBS[l].items()}
    return _hubs

def texte(x): return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()

def nom_page(html):   # dernier élément du fil d'Ariane, sinon le titre de la page
    m = re.search(r'class="crumbs"[^>]*>([\s\S]*?)</nav>', html)
    c = [x for x in (texte(x) for x in re.split(r'›|</a>', m.group(1))) if x] if m else []
    h1 = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', html)
    return c[-1] if c else texte(h1.group(1)) if h1 else ''

def theme_categorie(p, html):   # séance sans thématique écrite : celle de sa catégorie (lien du fil d'Ariane)
    m = re.search(r'class="crumbs"[^>]*>([\s\S]*?)</nav>', html)
    for u in reversed(re.findall(r'href="([^"#?]+\.html)"', m.group(1)) if m else []):
        f = os.path.normpath(os.path.join(RACINE, u.replace('https://meditadream.com/', '').lstrip('/') if u.startswith(('/', 'http')) else os.path.join(os.path.dirname(p), u)))
        if not os.path.exists(f): continue
        x = re.search(r'<link[^>]*hreflang="fr"[^>]*>', open(f, encoding='utf-8').read()); y = re.search(r'/([\w-]+)\.html"', x.group(0)) if x else None
        if y and y.group(1) in THEMES: return THEMES[y.group(1)]
    return ''

def fiche(rel, html):
    """(type de page, thématique, nom commun aux trois langues, outil) d'une page."""
    p, ty = rel.replace(os.sep, '/'), type_page(rel)
    cle = re.search(r'id="ot-donnees"[^>]*>\s*\{[^{}]{0,200}?"cle":\s*"(\w+)"', html)
    if ty in ('blog_article', 'blog_theme', 'blog_index'):
        t = themes_blog()
        if '/' + p in t: return 'blog_theme', t['/' + p], 'Blog : ' + t['/' + p], ''
        m = re.search(r'class="crumbs"[^>]*>([\s\S]*?)</nav>', html)
        for u in re.findall(r'href="([^"]+)"', m.group(1)) if m else []:
            u = '/%s/blog/%s' % (p.split('/')[0], u.split('#')[0].split('/')[-1])
            if u in t: sujet = t[u]; break
        else: sujet = ''
        h1 = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', html)
        return ty, sujet, 'Le blog' if ty == 'blog_index' else texte(h1.group(1)) if h1 else '', ''
    fr = re.search(r'<link[^>]*hreflang="fr"[^>]*>', html); u = re.search(r'href="https://meditadream\.com/([^"#?]*)"', fr.group(0)) if fr else None
    jum = (u.group(1) if u else p); jum = jum + 'index.html' if jum == '' or jum.endswith('/') else jum
    slug = os.path.basename(jum)[:-5]
    if jum not in _pages:
        f = os.path.join(RACINE, jum); _pages[jum] = nom_page(open(f, encoding='utf-8').read()) if os.path.exists(f) and jum != p else nom_page(html)
    nom = _pages[jum]
    if slug == 'exercice-de-respiration-coherence-cardiaque': return 'outil', THEMES[slug], 'Respiration guidée', 'respiration'
    if slug in TECHNIQUES and ty == 'page': ty, nom = 'technique', TECHNIQUES[slug]
    elif slug in FONCTIONS and ty == 'page': ty, nom = 'fonctionnalite', FONCTIONS[slug]
    sujet = THEMES.get(slug, '') if slug != 'index' else ''
    if ty == 'seance' and not sujet: sujet = theme_categorie(p, html)
    if ty == 'monde': sujet = MONDES_T
    elif ty == 'formation': nom = 'Formation : ' + nom
    elif ty in ('fonctionnalite',) and not sujet: sujet = 'L’application'
    return ty, sujet, nom, cle.group(1) if cle and ty == 'outil' else ''

def bloc(rel, html):
    m = re.search(r'<html[^>]*\blang="([a-z]{2})', html)
    lang = m.group(1) if m else 'en'
    v = hashlib.md5(open(JS, 'rb').read()).hexdigest()[:8]
    ty, sujet, nom, outil = fiche(rel, html)
    att = lambda k, v: ' data-%s="%s"' % (k, H.escape(v[:100], quote=True)) if v else ''
    extra = att('sujet', sujet) + att('contenu', nom) + att('outil', outil) + (' data-cf="%s"' % CF_TOKEN if CF_TOKEN else '') + (' data-clarity="%s"' % CLARITY if CLARITY else '')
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
            '<!--mesure:fin-->') % (GA, lang, ty, ty, GA, v, POLITIQUE.get(lang, POLITIQUE['en']), GA, ty, extra)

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
