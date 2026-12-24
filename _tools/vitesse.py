"""06-11 — vitesse (Core Web Vitals) : police de secours calée sur Cormorant Garamond pour supprimer le décalage (CLS)
quand la police du site arrive après le premier affichage (mesuré le 06-11 : CLS 0,125 sur les articles, cause = la police).
Mesures faites dans le navigateur (largeur d'une même phrase à 100 px) : Cormorant 500 = 88,4 % de Georgia, Cormorant 600 =
76 % de Georgia Bold, Cormorant italique 500 = 78,5 % de Georgia Italic ; hauteurs de Cormorant : 0,924 au-dessus,
0,287 en dessous (les « override » sont divisés par size-adjust, comme le font fontaine et next/font).
Appelé par seo_medias.py (passe finale de chaque construction). Idempotent (balises <!--vitesse-->).

23-12 (Edouard : « please improve speed load ») — trois choses de plus, pour toutes les pages, toujours sans module à installer :
  polices      les polices viennent du site (assets/polices), plus de Google : deux connexions à d'autres serveurs en moins
               (premier affichage de la racine : 844 → 352 ms en 4G lente). Avant, seules les pages d'outils le faisaient.
  precharge    l'image principale (fetchpriority="high") est annoncée dès l'en-tête : elle part avant la fin de la page.
  densite      sur les écrans très fins, une copie de deux points par pixel suffit (accueil sur iPhone : 1 520 Ko avant).
  suivante     la page suivante est préparée quand on survole ou touche son lien (Chrome, Edge) : son texte seulement (prefetch),
               jamais la page entière (prerender), qui compterait des visites jamais faites."""
import hashlib, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

POLICE = ('<!--vitesse--><style>'
          "@font-face{font-family:'Cormorant Fallback';font-style:normal;font-weight:100 500;src:local('Georgia');"
          'size-adjust:88.4%;ascent-override:104.5%;descent-override:32.5%;line-gap-override:0%}'
          "@font-face{font-family:'Cormorant Fallback';font-style:normal;font-weight:501 900;src:local('Georgia Bold'),local('Georgia-Bold');"
          'size-adjust:76%;ascent-override:121.6%;descent-override:37.8%;line-gap-override:0%}'
          "@font-face{font-family:'Cormorant Fallback';font-style:italic;font-weight:100 900;src:local('Georgia Italic'),local('Georgia-Italic');"
          'size-adjust:78.5%;ascent-override:117.7%;descent-override:36.6%;line-gap-override:0%}'
          '</style><!--/vitesse-->')
BLOC = re.compile(r'<!--vitesse-->.*?<!--/vitesse-->', re.S)


# 24-12 : ni Android ni Linux n'ont Georgia ; le texte y sautait quand Cormorant arrivait (0,153 sur l'article 1004 chez Google PageSpeed).
# Même famille, déclarée avant : une police absente du téléphone est ignorée, celle d'avant la remplace (CSS Fonts 4). Largeurs : Noto Serif
# d'après les tables publiques de capsize (0,481 / 0,512 / 0,469 em), Times mesuré lettre à lettre avec fontTools.
def _calee(style, graisses, noms, k):
    return (f"@font-face{{font-family:'Cormorant Fallback';font-style:{style};font-weight:{graisses};src:{','.join(f'local({chr(39)}{n}{chr(39)})' for n in noms)};"
            f'size-adjust:{k:g}%;ascent-override:{92.4 / k * 100:.1f}%;descent-override:{28.7 / k * 100:.1f}%;line-gap-override:0%}}')


AUTRES = ('<!--secours--><style>'
          + _calee('normal', '100 500', ('Tinos', 'Tinos Regular', 'Liberation Serif', 'Times New Roman'), 98)
          + _calee('normal', '501 900', ('Tinos Bold', 'Liberation Serif Bold', 'Times New Roman Bold'), 91.8)
          + _calee('italic', '100 900', ('Tinos Italic', 'Liberation Serif Italic', 'Times New Roman Italic'), 88)
          + _calee('normal', '100 500', ('Noto Serif', 'Noto Serif Regular', 'NotoSerif', 'NotoSerif-Regular'), 82.3)
          + _calee('normal', '501 900', ('Noto Serif Bold', 'NotoSerif-Bold'), 77.4)
          + _calee('italic', '100 900', ('Noto Serif Italic', 'NotoSerif-Italic'), 76.6)
          + '</style><!--/secours-->')
BLOC_AUTRES = re.compile(r'<!--secours-->.*?<!--/secours-->', re.S)
PILE = re.compile(r"""(['"])Cormorant Garamond\1,(?!\1?Cormorant Fallback)""")

# ── polices du site ──
# 18-12-2026 (Edouard : « Que tous les outils de app soient dispo en offline ») : Cormorant Garamond 4.001, licence OFL jointe. Mêmes
# graisses (500, 600, 500 italique) et mêmes plages de caractères qu'avant : l'aspect ne change pas. Les lettres à signes du sanskrit
# sont à part (-ext), demandées seulement quand la page en contient. Fichiers : voir assets/polices/LISEZ-MOI.txt.
POLICE_LATIN = ('U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,'
                'U+2193,U+2212,U+2215,U+FEFF,U+FFFD')
POLICE_EXT = ('U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,'
              'U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF')
GOOGLE = re.compile(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">.*?fonts\.googleapis\.com/css2[^>]*></noscript>', re.S)
BLOC_P = re.compile(r'<!--polices--><style>.*?</style><!--/polices-->', re.S)


def ver(rel):
    """Empreinte courte d'un fichier : la nouvelle version remplace l'ancienne dans le cache du navigateur."""
    try:
        return hashlib.md5(open(os.path.join(ROOT, rel), 'rb').read()).hexdigest()[:8]
    except OSError:
        return '0'


def faces():
    f = ''
    for nom, style, graisse in (('500', 'normal', 500), ('600', 'normal', 600), ('500i', 'italic', 500)):
        for plage, u in (('-ext', POLICE_EXT), ('', POLICE_LATIN)):
            p = f'assets/polices/cormorant-garamond-{nom}{plage}.woff2'
            f += (f"@font-face{{font-family:'Cormorant Garamond';font-style:{style};font-weight:{graisse};font-display:swap;"
                  f"src:url(/{p}?v={ver(p)}) format('woff2');unicode-range:{u}}}\n")
    return f.strip()


def polices(s):
    """Les polices de Google remplacées par celles du site, écrites à la fin de la page : dans l'en-tête, elles retardaient le premier
    affichage de 0,3 s (4G lente, WebKit) ; en attendant, la police de secours ci-dessus garde les mêmes largeurs."""
    s, n = GOOGLE.subn('', s)
    s, m = BLOC_P.subn('', s)
    i = s.rfind('</body>')
    return s[:i] + '<!--polices--><style>' + faces() + '</style><!--/polices-->' + s[i:] if (n or m) and i > 0 else s


# ── image principale annoncée dans l'en-tête ──
BLOC_I = re.compile(r'<!--precharge-->.*?<!--/precharge-->', re.S)
BALISE = re.compile(r'<img\b[^>]*\bfetchpriority="high"[^>]*>')
att = lambda n, t: (re.search(r'\s' + n + r'="([^"]*)"', t) or [None, ''])[1]


def precharge(s):
    s = BLOC_I.sub('', s)
    if '<link rel="preload" as="image"' in s: return s      # accueils et racine : déjà fait par build_site.py
    for t in BALISE.findall(s):
        src, ss, sz = att('src', t), att('srcset', t), att('sizes', t)
        if not src or src.startswith('data:') or (att('width', t).isdigit() and int(att('width', t)) < 200): continue
        # <picture> : le téléphone a son propre fichier (première <source>), les autres écrans celui de l'image
        p = re.search(r'<picture>(<source\b[^>]*>)(?:<source\b[^>]*>)*' + re.escape(t), s); a, cond = '', ''
        if p:
            large = re.fullmatch(r'\(max-width: (\d+)px\)', att('media', p.group(1))); assert large, 'precharge : <source> sans largeur maximale'
            a = f'<link rel="preload" as="image" type="{att("type", p.group(1))}" href="{att("srcset", p.group(1))}" media="{large.group(0)}" fetchpriority="high">'
            cond = f' media="(min-width: {int(large.group(1)) + 1}px)"'
        lien = ('<!--precharge-->' + a + f'<link rel="preload" as="image" href="{src}"' + (f' imagesrcset="{ss}"' if ss else '') + (f' imagesizes="{sz}"' if ss and sz else '')
                + cond + ' fetchpriority="high"><!--/precharge-->')
        return s.replace('<title>', lien + '<title>', 1)
    return s


# ── écrans très fins (la plupart des téléphones) ──
# Un iPhone a trois points par pixel : il prenait la plus grande copie de chaque image (accueil : 1,5 Mo, 6,7 s en 4G lente), pour une
# finesse que l'œil ne voit plus au-delà de deux points par pixel. « sizes » lui annonce donc 65 % de la place réelle.
FINE = '(min-resolution: 2.5dppx)'
SIZES = re.compile(r'(\s(?:image)?sizes=")([^"]*)(")')


def _coupe(t):
    out, n, b = [], 0, ''
    for c in t:
        if c == ',' and n == 0: out.append(b.strip()); b = ''
        else: b += c; n += (c == '(') - (c == ')')
    return out + [b.strip()]


def _moins(v, k=.65):
    m = re.fullmatch(r'([\d.]+)vw', v)
    return f'{round(float(m.group(1)) * k, 1):g}vw' if m else f'calc({v} * {k:g})'


def _simple(p):
    """24-12 : Safari ne lit ni min() ni clamp() dans « sizes » : il passait à la valeur suivante, donc à la grande copie. Les voici en valeurs simples."""
    m = re.match(r'^(?:\(max-width:\s*(\d+)px\)\s+)?(min|clamp)\(\s*(?:(\d+)px\s*,\s*)?([\d.]+)vw\s*,\s*(\d+)px\s*\)$', p)
    if not m: return [p]
    borne, sorte, bas, vw, haut = m.groups(); t = lambda px: int(int(px) * 100 / float(vw)); assert (sorte == 'clamp') == bool(bas) and not (bas and borne), p
    cond = f'(max-width: {borne}px) ' if borne else ''
    if borne and int(borne) <= t(haut): return [f'{cond}{vw}vw']
    return ([f'(max-width: {t(bas)}px) {bas}px'] if bas else []) + [f'(max-width: {t(haut)}px) {vw}vw', f'{cond}{haut}px']


def _tailles(sz):
    if 'resolution' in sz: return sz
    out = []
    for p in (q for x in _coupe(sz) for q in _simple(x)):
        m = re.match(r'^(\(max-width:\s*\d+px\))\s+(.+)$', p)
        if m and 'vw' in m.group(2): out.append(f'{m.group(1)} and {FINE} {_moins(m.group(2))}')
        elif not m and 'vw' in p and not p.startswith('('): out.append(f'(max-width: 800px) and {FINE} {_moins(p)}')
        elif m and re.fullmatch(r'\d{3}px', m.group(2)) and int(m.group(2)[:3]) >= 120: out.append(f'{m.group(1)} and {FINE} {round(int(m.group(2)[:3]) * .65)}px')   # 24-12 : le logo des accueils
        out.append(p)
    return ', '.join(out)


def densite(s):
    return SIZES.sub(lambda m: m.group(1) + _tailles(m.group(2)) + m.group(3), s)


# ── le premier écran d'abord (24-12, Edouard : « c'est encore trop long ») ──
# Un navigateur télécharge dès l'ouverture les images « paresseuses » situées jusqu'à 2 500 px plus bas : une trentaine sur l'accueil,
# qui partageaient le débit avec la grande photo et les polices. attente.js les retient (une image vide de même taille tient la place)
# jusqu'à ce que la page soit chargée, ou plus tôt si elles arrivent à l'écran ou si l'on fait défiler ; ensuite le navigateur reprend
# la main comme avant. Le HTML garde les vraies adresses : rien ne change pour Google, ni sans JavaScript.
def _js(nom):
    return re.sub(r'\n\s*', '', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), nom), encoding='utf-8').read())


ATTENTE = '<!--attente--><script>' + _js('attente.js') + '</script><!--/attente-->'
BLOC_A = re.compile(r'<!--attente-->.*?<!--/attente-->', re.S)


def attente(s):
    s = BLOC_A.sub('', s)
    if 'loading="lazy"' not in s or 'http-equiv="refresh"' in s or '<title>' not in s: return s
    i = s.find('<!--precharge-->'); i = i if i >= 0 else s.find('<title>')
    return s[:i] + ATTENTE + s[i:]


# ── page suivante ouverte d'avance ──
# Chrome, Edge, Android : la page est préparée en entier quand on survole ou touche son lien, elle s'affiche donc aussitôt (prerender) ;
# les outils, qui notent des choses à l'ouverture, sont seulement téléchargés (prefetch). Safari et Firefox sur ordinateur : suivante.js
# télécharge la page et sa grande photo au survol (pas au doigt : le lien s'ouvre aussitôt, la page serait demandée deux fois). Les visites ne sont comptées qu'à l'affichage (mesure.js, mesure.py).
_OUTILS = ['/*/outils/*', '/*/tools/*', '/*/herramientas/*']
_JAMAIS = ['/app/*', '/app-store/*', '/google-play/*', '/assets/*']
_CHOIX = {'not': {'selector_matches': '[download],[target=_blank],[rel~=nofollow]'}}
SUIVANTE = ('<!--suivante--><script type="speculationrules">' + json.dumps({
    'prerender': [{'where': {'and': [{'href_matches': '/*'}, {'not': {'href_matches': _JAMAIS + _OUTILS}}, _CHOIX]}, 'eagerness': 'moderate'}],
    'prefetch': [{'where': {'and': [{'href_matches': _OUTILS}, _CHOIX]}, 'eagerness': 'moderate'}]}, separators=(',', ':'))
    + '</script><script>' + _js('suivante.js') + '</script><!--/suivante-->')
BLOC_S = re.compile(r'<!--suivante-->.*?<!--/suivante-->', re.S)


def suivante(s):
    s = BLOC_S.sub('', s); i = s.rfind('</body>')
    return s[:i] + SUIVANTE + s[i:] if i > 0 and 'http-equiv="refresh"' not in s else s


def ajoute(s, l=None, r=None):
    s = polices(secours(s))
    if r != 'index.html': s = densite(s)      # la racine montre une seule grande illustration, en plein écran : elle garde sa finesse
    return suivante(attente(precharge(s)))


def secours(s):
    s = BLOC_AUTRES.sub('', BLOC.sub('', s))
    if 'Cormorant Garamond' not in s or '</head>' not in s:
        return s
    s = PILE.sub(lambda m: f"{m.group(1)}Cormorant Garamond{m.group(1)},{m.group(1)}Cormorant Fallback{m.group(1)},", s)
    return s.replace('</head>', AUTRES + POLICE + '</head>', 1)
