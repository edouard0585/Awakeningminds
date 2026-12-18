# -*- coding: utf-8 -*-
"""La plante qui grandit avec le défi (18-12-2026, demande d'Edouard : « en gros, en haut, une animation montrant l'évolution »).
Ce n'est pas un outil : seulement le bloc, les textes et le style que les pages partagent (defis.py, defi21.py, defi7.py et
defi14.py). Une plante par durée : elle pousse vraiment, d'un jour fait à l'autre, dans un décor à l'encre et à l'aquarelle.
Les deux versions précédentes sont refusées (images en relief ; croquis qui se remplit) : leurs fichiers restent sur le site, sans lien.
- Le lotus, pour un défi de 7 jours : un étang vu en coupe, de la graine dans la vase à la grande fleur ouverte.
- Le bambou, pour un défi de 14 jours : une pousse sous la terre devient un bosquet.
- L'arbre, pour un défi de 21 jours : une graine dans la terre devient un arbre majestueux.
- Le jardin, pour un défi de 30 jours : chaque jour, une chose de plus pousse, fleurit ou arrive.
  Les défis de 7 et 14 jours ont leur propre page (defi7.py, defi14.py) ; le défi sur mesure montre la même plante.
- L'annonce, au moment de composer : une phrase dit ce qui va grandir, avec trois petites images. Sous le choix de la durée, ou
  au-dessus du bouton de départ quand la durée est imposée (défis 7, 14 et 21 jours).
Scripts : assets/outils/defis/vivant.js (MDO_VIVANT : les quatre plantes, en WebGL 2, et leur lecteur ; ne se modifie pas à la
main), puis defis/scenes.js (MDO_SCENES), tous deux avant defis.js et defi7.js.
Images, dans DOSSIER (adresses entières dans la page : le paquet hors ligne de l'app les trouve là) :
- decor-<plante>.webp (1080 × 1350), complet dès le premier jour ; moine.webp, quelqu'un qui médite, pour la fin (bambou, arbre, jardin) ;
- annonce-<plante>.webp : trois jours de la plante (« trois ») côte à côte, 240 × 300 chacun, pour l'annonce et les trois étapes ;
- vignettes-<plante>.webp : une image de 240 × 300 par jour, six par rangée, pour « Tes défis passés » ;
- jours-<plante>.webp : la même planche en 480 × 600, pour un appareil sans WebGL 2, qui est seul à la demander. L'app ne l'embarque
  pas : son adresse n'est écrite nulle part en entier (scenes.js la tire de celle du décor).
Une image qui change : nouveau nom de dossier. Les anciennes restent chez les personnes qui les ont déjà vues.
Textes : _tools/outils/defis_scenes.json. Une phrase par jour, sous l'image : elle nomme ce qui vient d'apparaître et remplace le
texte alternatif. Elle ne dit que ce que l'image montre. Dessin changé : relire sa phrase dans les trois langues."""
import json
import os

DOSSIER = '/assets/outils/defis/vivant/'
# n : jours de la plante ; jours : durées de défi qui la montrent ; trois : début, milieu et fin, sur l'image de l'annonce. Les clés
# finissent par « -vivant » : « arbre » et « jardin » sont les dossiers des premiers dessins, que _tools/paquet_outils.py refuse.
SCENES = {'lotus-vivant': {'plante': 'lotus', 'n': 7, 'jours': [7], 'trois': [2, 5, 7]},
          'bambou-vivant': {'plante': 'bambou', 'n': 14, 'jours': [14], 'trois': [2, 7, 14], 'moine': True},
          'arbre-vivant': {'plante': 'arbre', 'n': 21, 'jours': [21], 'trois': [3, 9, 21], 'moine': True},
          'jardin-vivant': {'plante': 'jardin', 'n': 30, 'jours': [30], 'trois': [6, 18, 30], 'moine': True}}
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'outils', 'defis_scenes.json'), encoding='utf-8') as _f:
    TEXTES = json.load(_f)


def _t(c): return TEXTES.get(c.lang, TEXTES['en'])


def image(k, quoi):
    """Adresse entière d'une image de la scène k ; quoi : decor, annonce ou vignettes."""
    return f'{DOSSIER}{quoi}-{SCENES[k]["plante"]}.webp'


def bloc(c):
    """La scène, tout en haut du défi en cours. Cachée tant que le script n'a pas de plante pour cette durée."""
    return ('<figure class="df-scene" hidden><div class="df-sc-cadre" aria-hidden="true"></div>'
            '<figcaption><p class="df-sc-n"></p><p class="df-sc-p"></p>'
            '<button type="button" class="ot-btn2 df-sc-rv" hidden></button></figcaption></figure>'
            '<script>window.mdScene&&mdScene()</script>')   # défi en cours : son décor part tout de suite (defis_entete.py)


def de(n):
    """Nom de la scène d'un défi de n jours, ou ''."""
    return next((k for k, s in SCENES.items() if n in s['jours']), '')


def annonce(c, durees, n):
    """L'annonce, au moment de composer : une phrase par scène que la page propose ; n : la durée déjà choisie à l'arrivée.
    Les trois cadres reçoivent leurs images du script, une fois la durée choisie. Pour un lecteur d'écran, la phrase suffit."""
    t = _t(c); on = lambda x: ' on' if x else ''
    coupe = lambda p: '</span> <span>'.join(c.E(x) for x in p.replace(', ', ',|').split('|'))   # à la ligne après la virgule
    b = ''.join(f'<div class="df-an-b{on(k == de(n))}" data-sc="{k}"><div class="df-an-i" aria-hidden="true"><i></i><i></i><i></i></div>'
                f'<p class="df-an-p" id="{_id(k)}"><span>{coupe(c.ty(t[SCENES[k]["plante"]]["annonce"]))}</span></p></div>' for k in dict.fromkeys(map(de, durees)) if k)
    return f'<div class="df-an{on(de(n))}"><div class="df-an-c">{b}</div></div>' if b else ''


def _id(k): return f'df-an-j{SCENES[k]["jours"][0]}'   # la durée, pas le nom de la scène : paquet_outils.py cherche « df-an-<scène> »


def decrit(n):
    """Attribut d'un choix de durée : sa phrase, pour les lecteurs d'écran."""
    return f' aria-describedby="{_id(de(n))}"' if de(n) else ''


def config(c, durees):
    """Réglages MDO.D.defisScenes : seulement les scènes des durées de défi que la page propose."""
    D = {}
    for k, s in SCENES.items():
        t = _t(c)[s['plante']]
        assert len(t['p']) == s['n'] + 1 and len(t['age']) == 3, (c.lang, k)
        if set(s['jours']) & set(durees):
            D[k] = {'n': s['n'], 'jours': s['jours'], 'plante': s['plante'], 'decor': image(k, 'decor'), 'annonce': image(k, 'annonce'), 'vignettes': image(k, 'vignettes')}
            if s.get('moine'): D[k]['moine'] = DOSSIER + 'moine.webp'
            D[k].update(c.ty({x: t[x] for x in ('age', 'revoir', 'voir', 'p')}))
    return D


def vignettes():
    """{durée: [jours de la plante, adresse de ses vignettes]}, pour « Tes défis passés » (defis_suivi.py) : toutes les durées."""
    return {str(j): [s['n'], image(k, 'vignettes')] for k, s in SCENES.items() for j in s['jours']}


CSS = """
/* 18-12 : la plante qui grandit avec le défi (lotus, bambou, arbre, jardin), une feuille de papier posée sur la page de nuit.
   data-scene : sur la racine de l'outil (.df ou .dj). Tant que le décor n'est pas là, on voit le papier */
.df-scene{margin:0 auto 24px;max-width:560px;scroll-margin-top:74px}
.df-sc-cadre,.df-an-i i,.df-ci{background:#FBFAF6;box-shadow:0 0 0 1px rgba(243,217,164,.6),0 18px 30px -20px rgba(0,0,0,.9)}
.df-sc-cadre{position:relative;overflow:hidden;aspect-ratio:4/5;border-radius:20px;isolation:isolate;box-shadow:0 0 0 1px rgba(243,217,164,.6),0 28px 56px -30px rgba(0,0,0,.95)}
.df-sc-cadre img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.df-scene figcaption{margin:14px 0 0;text-align:center}
.df-sc-n{margin:0;min-height:1.2em;text-wrap:balance;font:600 25px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums}
.df-sc-p{display:flex;align-items:flex-start;justify-content:center;margin:5px auto 0;max-width:34ch;min-height:2.9em;font-size:15.5px;line-height:1.45;color:var(--muted);text-wrap:balance}
.df-sc-n,.df-sc-p{transition:opacity .35s}
.df-sc-change .df-sc-n,.df-sc-change .df-sc-p{opacity:0}
.df-sc-rv{margin:8px 0 0}
@media(max-width:599px){.df-scene{margin:-10px -10px 22px;max-width:none;scroll-margin-top:68px}}   /* presque d'un bord à l'autre de la carte */
/* sur ordinateur : à gauche, la scène reste à l'écran (image et phrase entières) pendant qu'on lit le jour à droite. Safari la
   retient au bloc parent, pas à sa case : .df-haut s'arrête donc avec la carte du jour */
@media(min-width:861px){
 .defi-la .ot-card [data-scene]{max-width:1000px}
 [data-scene] .df-haut{display:grid;grid-template-columns:min(44%,clamp(340px,calc((100vh - 200px)*.8),460px)) minmax(0,1fr);grid-template-rows:auto auto auto 1fr;column-gap:36px}
 [data-scene] .df-haut>*{grid-column:2;min-width:0}
 [data-scene] .df-haut>.df-scene{grid-column:1;grid-row:1/span 4;position:sticky;top:84px;align-self:start;width:100%;margin:0}
 .df-seul .df-haut>.df-scene{top:20px}}
.df-seul .df-scene{scroll-margin-top:10px}
.df-haut{scroll-margin-top:84px}.df-seul .df-haut{scroll-margin-top:20px}
/* l'annonce, au moment de composer : trois petites images de la scène et une phrase ; se replie en douceur pour une durée sans scène */
.df-an{display:grid;grid-template-rows:0fr}
.df-an.on{grid-template-rows:1fr}
.df-an-c{display:grid;min-width:0;min-height:0;overflow:hidden}
.df-an-b{grid-area:1/1;display:flex;flex-direction:column;align-items:center;gap:12px;min-width:0;padding:20px 6px 8px;text-align:center;opacity:0;visibility:hidden}
.df-an-b.on{opacity:1;visibility:visible}
.df-an.vif{transition:grid-template-rows .45s ease}
.df-an.vif .df-an-b{transition:opacity .16s,visibility 0s .16s}
.df-an.vif .df-an-b.on{transition:opacity .32s .1s,visibility 0s}
.df-an-i{position:relative;display:flex;align-items:flex-end;justify-content:center;gap:14px;flex:none}
.df-an-i::before{content:"";position:absolute;left:24px;right:30px;bottom:34px;height:1px;background:linear-gradient(90deg,rgba(243,217,164,.25),rgba(243,217,164,.9))}
.df-an-i i{position:relative;display:block;overflow:hidden;width:58px;aspect-ratio:4/5;border-radius:10px}
.df-an-i i:nth-child(2){width:68px}
.df-an-i i:nth-child(3){width:80px}
.df-an-i img,.df-ci img{position:absolute;top:0;left:0;width:300%;height:100%;max-width:none;opacity:0;transition:opacity .4s}   /* trois jours côte à côte : scenes.js glisse l'image sur le bon */
.df-an-i img.vu,.df-ci img.vu{opacity:1}
.df-an-b.on .df-an-i i{animation:df-an .55s cubic-bezier(.2,.8,.2,1) both}
.df-an-b.on .df-an-i i:nth-child(2){animation-delay:.12s}.df-an-b.on .df-an-i i:nth-child(3){animation-delay:.24s}
@keyframes df-an{from{opacity:0;transform:translateY(10px) scale(.86)}to{opacity:1;transform:none}}
.df-an-p{margin:0;font:600 20px/1.3 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-an-p span{display:block;text-wrap:balance}
@media(min-width:701px){.df-an-b{flex-direction:row;justify-content:center;gap:28px;padding-top:24px;text-align:left}.df-an-p{font-size:23px}}
/* jour coché loin de la scène (téléphone) : la scène grandit dans un petit cadre en bas de l'écran, et on peut aller la voir */
.df-sc-mini{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom,0px));z-index:190;display:grid;grid-template-columns:84px minmax(0,1fr);align-items:center;gap:14px;box-sizing:border-box;width:min(420px,calc(100vw - 24px));
 margin:0;padding:10px 16px 10px 10px;border:1px solid rgba(243,217,164,.6);border-radius:22px;background:#1c1932;color:#fff7e8;text-align:left;cursor:pointer;
 box-shadow:0 18px 50px -14px rgba(0,0,0,.9);opacity:0;transform:translate(-50%,24px);transition:opacity .35s,transform .45s cubic-bezier(.2,.8,.2,1);-webkit-tap-highlight-color:transparent}
.df-sc-mini.on{opacity:1;transform:translate(-50%,0)}
.df-sc-mini:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-sc-mini .df-sc-cadre{width:84px;border-radius:12px;box-shadow:0 0 0 1px rgba(243,217,164,.45)}
.df-sc-mini b{display:block;font:600 20px/1.2 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums}
.df-sc-mini small{display:block;margin:3px 0 0;font:400 14px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgba(245,230,200,.78)}
.df-sc-mini u{display:inline-block;margin:6px 0 0;font:600 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#F3D9A4;text-underline-offset:3px}
.df-fixe .df-sc-n,.df-fixe .df-sc-p,.df-fixe .df-an,.df-fixe .df-an-b,.df-fixe .df-an-i img,.df-fixe .df-ci img,.dj-fixe .df-sc-n,.dj-fixe .df-sc-p,.dj-fixe .df-an,.dj-fixe .df-an-b,.dj-fixe .df-an-i img{transition:none!important}
.df-fixe .df-an-i i,.dj-fixe .df-an-i i{animation:none!important}
.df-mini-la .ot-bulle{bottom:calc(158px + env(safe-area-inset-bottom,0px))}   /* un message passe au-dessus du petit cadre, jamais dessus */
@media(prefers-reduced-motion:reduce){.df-sc-mini,.ot-card .df-an,.ot-card .df-an-b,.ot-card .df-an-i img,.ot-card .df-ci img{transition:none!important}.ot-card .df-an-i i{animation:none!important}}
"""
