# -*- coding: utf-8 -*-
"""La plante qui grandit avec le défi (18-12-2026, demande d'Edouard : « en gros, en haut, une animation montrant l'évolution »).
Ce n'est pas un outil : seulement le bloc, les textes et le style que les pages partagent (defis.py, defi21.py, defi7.py et
defi14.py). Une plante par durée, et UN SEUL dessin par page : elle pousse vraiment, d'un jour fait à l'autre, dans un décor à
l'encre et à l'aquarelle. L'arc-en-ciel du défi 7 jours et la carte de la montée du défi 14 jours sont supprimés (18-12 au soir).
- Le lotus, pour un défi de 7 jours : un étang vu en coupe, de la graine dans la vase à la grande fleur ouverte.
- Le bambou, pour un défi de 14 jours : une pousse sous la terre devient un bosquet.
- L'arbre, pour un défi de 21 jours : une graine dans la terre devient un arbre majestueux.
- Le jardin, pour un défi de 30 jours : chaque jour, une chose de plus pousse, fleurit ou arrive.
La scène est tout en haut de l'outil, au même endroit avant le départ et pendant le défi (colonne de gauche sur ordinateur) :
- avant le départ : le film du défi, du jour 0 au dernier jour, en boucle ; « Jour 5 sur 7 » et une barre d'un trait par jour ;
- pendant le défi : la plante du jour, « 5 jours faits sur 7 », le nom de l'étape et sa phrase.
Scripts : assets/outils/defis/vivant.js (MDO_VIVANT : les quatre plantes, en WebGL 2, et leur lecteur ; ne se modifie pas à la
main), puis defis/scenes.js (MDO_SCENES), tous deux avant defis.js et defi7.js.
Images, dans DOSSIER (adresses entières dans la page : le paquet hors ligne de l'app les trouve là) :
- decor-<plante>.webp (1080 × 1350), complet dès le premier jour ; le méditant des derniers jours est dans vivant.js, pour qu'il puisse respirer ;
- vignettes-<plante>.webp : une image de 240 × 300 par jour, six par rangée, pour le programme et « Tes défis passés » ;
- jours-<plante>.webp : la même planche en 480 × 600, pour un appareil sans WebGL 2, qui est seul à la demander. L'app ne l'embarque
  pas : son adresse n'est écrite nulle part en entier (scenes.js la tire de celle du décor).
Une image qui change : nouveau nom de dossier. Les anciennes restent chez les personnes qui les ont déjà vues.
Textes : _tools/outils/defis_scenes.json, par langue et par plante. Pour chaque jour (0 : avant le premier) : « e », le nom de
l'étape, et « p », sa phrase. Le même nom sert partout : sous l'image, dans le programme, la carte du jour, les rappels,
l'historique et les défis passés. Dessin changé : relire son nom et sa phrase dans les trois langues."""
import json
import os

DOSSIER = '/assets/outils/defis/vivant/'
# n : jours de la plante ; jours : durées de défi qui la montrent. Les clés finissent par « -vivant » : « arbre » et « jardin » sont
# les dossiers des premiers dessins, que _tools/paquet_outils.py refuse.
SCENES = {'lotus-vivant': {'plante': 'lotus', 'n': 7, 'jours': [7]},
          'bambou-vivant': {'plante': 'bambou', 'n': 14, 'jours': [14]},
          'arbre-vivant': {'plante': 'arbre', 'n': 21, 'jours': [21]},
          'jardin-vivant': {'plante': 'jardin', 'n': 30, 'jours': [30]}}
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'outils', 'defis_scenes.json'), encoding='utf-8') as _f:
    TEXTES = json.load(_f)


def _t(c): return TEXTES.get(c.lang, TEXTES['en'])


def image(k, quoi):
    """Adresse entière d'une image de la scène k ; quoi : decor ou vignettes."""
    return f'{DOSSIER}{quoi}-{SCENES[k]["plante"]}.webp'


def de(n):
    """Nom de la scène d'un défi de n jours, ou ''."""
    return next((k for k, s in SCENES.items() if n in s['jours']), '')


def textes(c, n):
    """Textes de la plante d'un défi de n jours (typographie de la langue) : annonce, alt, e, p…"""
    return c.ty(_t(c)[SCENES[de(n)]['plante']])


def mots(c):
    """Libellés du compteur, pour MDO.t : sc_jour, sc_faits_0, sc_faits_1, sc_faits_n, sc_bientot."""
    return {'sc_' + k: v for k, v in c.ty(_t(c)['mots']).items()}


def bloc(c, n):
    """La scène d'un défi de n jours, tout en haut de l'outil, avant le départ comme pendant le défi. Sans script : le décor du
    premier jour et sa phrase. data-n : la durée propre à la page (l'ancien défi sur mesure peut en montrer une autre)."""
    E = c.E; t = textes(c, n); m = mots(c)
    return (f'<figure class="df-scene df-sc-film" data-n="{n}"><div class="df-sc-h"><p class="df-sc-k">{E(m["sc_jour"].replace("{k}", "0").replace("{n}", str(n)))}</p>'
            f'<div class="df-sc-tr" aria-hidden="true">{"<i></i>" * n}</div></div>'
            f'<div class="df-sc-cadre"><img src="{image(de(n), "decor")}" width="1080" height="1350" alt="{E(t["alt"])}" title="{E(t["alt"])}" decoding="async" fetchpriority="high" data-nosm></div>'
            f'<figcaption><p class="df-sc-n">{E(t["annonce"])}</p><p class="df-sc-p"></p>'
            f'<button type="button" class="ot-btn2 df-sc-rv" hidden>{E(t["revoir"])}</button></figcaption></figure>'
            '<script>window.mdScene&&mdScene()</script>')   # défi en cours d'une autre durée : son décor part tout de suite (defis_entete.py)


# description des petites images (audit des images : chaque jour dit ce qu'il montre)
VIGNETTE = {'fr': ('{p} au jour {j} du défi de {n} jours : {e}', {'lotus': 'Le lotus', 'bambou': 'Le bambou', 'arbre': 'L’arbre', 'jardin': 'Le jardin'}),
            'en': ('{p} on day {j} of the {n}-day challenge: {e}', {'lotus': 'The lotus', 'bambou': 'The bamboo', 'arbre': 'The tree', 'jardin': 'The garden'}),
            'es': ('{p} en el día {j} del reto de {n} días: {e}', {'lotus': 'El loto', 'bambou': 'El bambú', 'arbre': 'El árbol', 'jardin': 'El jardín'})}


def vignette(c, n, j):
    """La plante au jour j d'un défi de n jours, en petit (planche des vignettes : six par rangée). L'image est d'abord vue de près (--z),
    sur le pied de la plante, puis recule jour après jour : une graine ou une pousse se voit aussi dans un si petit cadre."""
    r = -(-(SCENES[de(n)]['n'] + 1) // 6); z = round(1 + 0.9 * (1 - j / n), 2)
    g, noms = VIGNETTE[c.lang]; pl = SCENES[de(n)]['plante']; e = textes(c, n)['e'][j]
    alt = c.E(c.ty(g).format(p=noms[pl], j=j, n=n, e=e[0].lower() + e[1:]))
    return (f'<i class="df-vg" style="--x:{j % 6};--y:{j // 6};--r:{r};--z:{z}" aria-hidden="true"><img src="{image(de(n), "vignettes")}" width="1440" height="{300 * r}" '
            f'alt="{alt}" title="{alt}" loading="lazy" decoding="async" data-nosm></i>')


def config(c, durees):
    """Réglages MDO.D.defisScenes : seulement les scènes des durées de défi que la page peut montrer."""
    D = {}
    for k, s in SCENES.items():
        t = _t(c)[s['plante']]
        assert len(t['p']) == len(t['e']) == s['n'] + 1, (c.lang, k)
        if set(s['jours']) & set(durees):
            D[k] = {'n': s['n'], 'jours': s['jours'], 'plante': s['plante'], 'decor': image(k, 'decor'), 'vignettes': image(k, 'vignettes')}
            D[k].update(c.ty({x: t[x] for x in ('annonce', 'alt', 'revoir', 'voir', 'e', 'p')}))
    return D


def vignettes():
    """{durée: [jours de la plante, adresse de ses vignettes]}, pour « Tes défis passés » (defis_suivi.py) : toutes les durées."""
    return {str(j): [s['n'], image(k, 'vignettes')] for k, s in SCENES.items() for j in s['jours']}


CSS = """
/* 18-12 : la plante qui grandit avec le défi (lotus, bambou, arbre, jardin), une feuille de papier posée sur la page de nuit, tout en
   haut de l'outil (.df ou .dj), avant le départ comme pendant le défi. Tant que le décor n'est pas là, on voit le papier */
.df-scene{margin:0 auto 24px;max-width:560px;scroll-margin-top:74px}
.df-sc-h{margin:0 0 12px;text-align:center}
.df-sc-k{margin:0 0 9px;font:600 14px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:#F3D9A4;font-variant-numeric:tabular-nums}
.df-sc-film .df-sc-k{margin-bottom:8px;font:600 32px/1.1 'Cormorant Garamond',Georgia,serif;letter-spacing:0;text-transform:none;color:#fff7e8;font-variant-numeric:lining-nums tabular-nums}
.df-sc-tr{display:flex;gap:4px}
.df-sc-tr i{flex:1;height:7px;border-radius:4px;background:rgba(255,255,255,.16);transition:background-color .3s,box-shadow .3s}
.df-sc-tr i.on{background:#F0CB85;box-shadow:0 0 9px -1px rgba(255,206,130,.85)}
.df-sc-tr.dru{gap:2px}
.df-sc-cadre,.df-vg{background:#FBFAF6;box-shadow:0 0 0 1px rgba(243,217,164,.6),0 18px 30px -20px rgba(0,0,0,.9)}
.df-sc-cadre{position:relative;overflow:hidden;aspect-ratio:4/5;border-radius:20px;isolation:isolate;box-shadow:0 0 0 1px rgba(243,217,164,.6),0 28px 56px -30px rgba(0,0,0,.95)}
.df-sc-cadre img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;margin:0!important;border:0!important;border-radius:0!important}
.df-scene figcaption{margin:14px 0 0;text-align:center}
.df-sc-n{margin:0;min-height:1.2em;text-wrap:balance;font:600 27px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums}
.df-sc-film .df-sc-n{margin:0 auto;max-width:24ch;font-size:23px;line-height:1.28}
.df-sc-p{display:flex;align-items:flex-start;justify-content:center;margin:5px auto 0;max-width:34ch;min-height:2.9em;font-size:15.5px;line-height:1.45;color:var(--muted);text-wrap:balance}
.df-sc-film .df-sc-p{display:none}
.df-sc-n,.df-sc-p{transition:opacity .35s}
.df-sc-change .df-sc-n,.df-sc-change .df-sc-p{opacity:0}
.df-sc-rv{margin:8px 0 0}
@media(max-width:599px){.df-scene{margin:-10px -10px 22px;max-width:none;scroll-margin-top:68px}}   /* presque d'un bord à l'autre de la carte */
/* sur ordinateur : à gauche, la scène reste à l'écran (compteur, image et phrase entiers) pendant qu'on lit à droite. Safari la
   retient au bloc parent, pas à sa case : .df-haut s'arrête donc avec la carte du jour */
@media(min-width:861px){
 .ot-card .df,.ot-card .dj{max-width:1000px}
 .df-haut{display:grid;grid-template-columns:min(44%,clamp(320px,calc((100vh - 270px)*.8),460px)) minmax(0,1fr);column-gap:36px}
 .df-haut>.df-cote{min-width:0}
 .df-haut>.df-scene{position:sticky;top:84px;align-self:start;width:100%;margin:0}
 .df-seul .df-haut>.df-scene{top:20px}}
.df-seul .df-scene{scroll-margin-top:10px}
.df-haut{scroll-margin-top:84px}.df-seul .df-haut{scroll-margin-top:20px}
/* la plante d'un jour, en petit : programme, historique */
.df-vg{position:relative;display:block;flex:none;overflow:hidden;width:52px;aspect-ratio:4/5;border-radius:9px;box-shadow:0 0 0 1px rgba(243,217,164,.5)}
.df-vg img{position:absolute;left:calc(var(--x)*-100%);top:calc(var(--y)*-100%);width:600%;height:calc(var(--r)*100%);max-width:none;margin:0!important;border:0!important;border-radius:0!important;
 transform:scale(var(--z));transform-origin:calc((var(--x) + .5)/6*100%) calc((var(--y) + .84)/var(--r)*100%)}
/* jour coché loin de la scène (téléphone) : la scène grandit dans un petit cadre en bas de l'écran, et on peut aller la voir */
.df-sc-mini{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom,0px));z-index:190;display:grid;grid-template-columns:84px minmax(0,1fr);align-items:center;gap:14px;box-sizing:border-box;width:min(420px,calc(100vw - 24px));
 margin:0;padding:10px 16px 10px 10px;border:1px solid rgba(243,217,164,.6);border-radius:22px;background:#1c1932;color:#fff7e8;text-align:left;cursor:pointer;
 box-shadow:0 18px 50px -14px rgba(0,0,0,.9);opacity:0;transform:translate(-50%,24px);transition:opacity .35s,transform .45s cubic-bezier(.2,.8,.2,1);-webkit-tap-highlight-color:transparent}
.df-sc-mini.on{opacity:1;transform:translate(-50%,0)}
.df-sc-mini:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-sc-mini .df-sc-cadre{width:84px;border-radius:12px;box-shadow:0 0 0 1px rgba(243,217,164,.45)}
.df-sc-mini em{display:block;margin:0 0 3px;font:600 12px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;font-style:normal;letter-spacing:.08em;text-transform:uppercase;color:#F3D9A4}
.df-sc-mini b{display:block;font:600 20px/1.2 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums}
.df-sc-mini small{display:block;margin:3px 0 0;font:400 14px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgba(245,230,200,.78)}
.df-sc-mini u{display:inline-block;margin:6px 0 0;font:600 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#F3D9A4;text-underline-offset:3px}
.df-fixe .df-sc-n,.df-fixe .df-sc-p,.df-fixe .df-sc-tr i,.dj-fixe .df-sc-n,.dj-fixe .df-sc-p,.dj-fixe .df-sc-tr i{transition:none!important}
.df-mini-la .ot-bulle{bottom:calc(158px + env(safe-area-inset-bottom,0px))}   /* un message passe au-dessus du petit cadre, jamais dessus */
@media(prefers-reduced-motion:reduce){.df-sc-mini,.df-sc-tr i{transition:none!important}}
"""
