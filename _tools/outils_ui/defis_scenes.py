# -*- coding: utf-8 -*-
"""La scène qui grandit avec le défi (18-12-2026, demande d'Edouard). Ce n'est pas un outil : seulement le bloc, les textes et le
style que les pages partagent (defis.py, defi21.py).
- L'arbre, pour un défi de 21 jours (page du défi 21 jours, et défi sur mesure de 21 jours) : une graine sous la terre, puis une
  étape par jour fait, jusqu'à l'arbre en fleurs. C'est le même arbre du début à la fin.
Script : assets/outils/defis/scenes.js (MDO_SCENES), chargé avant defis.js.
Images : assets/outils/defis/<scène>/etape-XX-720.webp (la scène, 90 Ko au plus, une à la fois et la suivante d'avance),
etape-XX-160.webp (« Tes défis passés ») et etape-XX-1080.webp (la même étape en largeur, pour la carte à télécharger).
Peintes par travail/arbre-jardin-1212/scripts (étapes : etapes.py ; en largeur : large.py).
Une phrase par étape, sous l'image : elle nomme ce qui vient d'apparaître et remplace le texte alternatif. Elle ne dit que ce
que l'image montre. Image changée : relire sa phrase dans les trois langues."""

SCENES = {'arbre': {'n': 21, 'jours': [21]}}   # n : étapes après la première image ; jours : durées de défi qui montrent la scène

TEXTES = {
    'fr': {
        'revoir': 'Revoir toute la pousse', 'charge': 'Un instant', 'voir': 'Voir ton arbre',
        'arbre': {
            'age': ['Ta graine t’attend', 'Ton arbre a 1 jour', 'Ton arbre a {n} jours'],
            'p': [
                'Une graine dorée dort sous la terre.',
                'La graine s’est ouverte et une petite pousse sort de terre.',
                'La tige s’est redressée et ses deux premières feuilles s’ouvrent.',
                'Un bourgeon pointe entre les deux feuilles.',
                'Deux nouvelles feuilles se tendent vers la lumière.',
                'Une grande feuille s’étale de chaque côté.',
                'Une coccinelle s’est posée sur une feuille.',
                'Les deux premiers rameaux poussent, à gauche et à droite.',
                'La tige est devenue un petit tronc, avec sa première branche.',
                'Une deuxième branche s’étire vers la droite.',
                'Les grandes branches s’ouvrent comme une main.',
                'Un papillon doré vient lui rendre visite.',
                'Le feuillage s’épaissit au bout des branches.',
                'Une mésange s’est posée sur la branche de gauche.',
                'Une pierre plate t’attend au pied de l’arbre.',
                'Un papillon bleu passe devant le lac.',
                'Une deuxième mésange a rejoint la première.',
                'Les premiers boutons roses se montrent entre les feuilles.',
                'Les premières fleurs se sont ouvertes.',
                'L’arbre devient rose et d’autres papillons arrivent.',
                'Presque toutes ses fleurs sont ouvertes.',
                'Ton arbre est tout en fleurs et ses pétales volent dans la lumière dorée.',
            ]},
    },
    'en': {
        'revoir': 'Watch it grow again', 'charge': 'One moment', 'voir': 'See your tree',
        'arbre': {
            'age': ['Your seed is waiting', 'Your tree is 1 day old', 'Your tree is {n} days old'],
            'p': [
                'A golden seed is asleep under the earth.',
                'The seed has opened and a small shoot is coming up.',
                'The stem stands straight and its first two leaves unfold.',
                'A tiny bud appears between the two leaves.',
                'Two new leaves reach for the light.',
                'A large leaf spreads out on each side.',
                'A ladybug has landed on a leaf.',
                'The first two twigs are growing, left and right.',
                'The stem is now a small trunk with its first branch.',
                'A second branch stretches out to the right.',
                'The main branches open like a hand.',
                'A golden butterfly comes to visit.',
                'The leaves grow thicker at the tips of the branches.',
                'A little blue and yellow bird has landed on the left branch.',
                'A flat stone is waiting for you at the foot of the tree.',
                'A blue butterfly flies past the lake.',
                'A second bird has come to join the first.',
                'The first pink buds show between the leaves.',
                'The first flowers have opened.',
                'The tree is turning pink and more butterflies arrive.',
                'Almost all its flowers are open.',
                'Your tree is in full bloom and its petals drift in the golden light.',
            ]},
    },
    'es': {
        'revoir': 'Ver de nuevo cómo creció', 'charge': 'Un momento', 'voir': 'Ver tu árbol',
        'arbre': {
            'age': ['Tu semilla te espera', 'Tu árbol tiene 1 día', 'Tu árbol tiene {n} días'],
            'p': [
                'Una semilla dorada duerme bajo la tierra.',
                'La semilla se ha abierto y un pequeño brote sale de la tierra.',
                'El tallo se ha enderezado y se abren sus dos primeras hojas.',
                'Una yema asoma entre las dos hojas.',
                'Dos hojas nuevas se estiran hacia la luz.',
                'Una hoja grande se abre a cada lado.',
                'Una mariquita se ha posado en una hoja.',
                'Crecen las dos primeras ramitas, a la izquierda y a la derecha.',
                'El tallo ya es un pequeño tronco con su primera rama.',
                'Una segunda rama se estira hacia la derecha.',
                'Las ramas grandes se abren como una mano.',
                'Una mariposa dorada viene de visita.',
                'Las hojas se multiplican en la punta de las ramas.',
                'Un pajarito azul y amarillo se ha posado en la rama izquierda.',
                'Una piedra plana te espera al pie del árbol.',
                'Una mariposa azul pasa volando ante el lago.',
                'Un segundo pajarito ha venido a hacerle compañía.',
                'Los primeros capullos rosas asoman entre las hojas.',
                'Se han abierto las primeras flores.',
                'El árbol se vuelve rosa y llegan más mariposas.',
                'Casi todas sus flores están abiertas.',
                'Tu árbol está en plena flor y sus pétalos vuelan en la luz dorada.',
            ]},
    },
}


def _t(c): return TEXTES.get(c.lang, TEXTES['en'])


def bloc(c):
    """La scène, tout en haut du défi en cours. Cachée tant que le script n'a pas de scène pour cette durée."""
    return ('<figure class="df-scene" hidden><div class="df-sc-cadre" aria-hidden="true"></div>'
            '<figcaption><p class="df-sc-n"></p><p class="df-sc-p"></p>'
            f'<button type="button" class="ot-btn2 df-sc-rv" hidden>{c.E(c.ty(_t(c)["revoir"]))}</button></figcaption></figure>')


def config(c):
    """(réglages MDO.D.defisScenes, libellés MDO.t)."""
    t = _t(c); D = {}
    for k, s in SCENES.items():
        assert len(t[k]['p']) == s['n'] + 1 and len(t[k]['age']) == 3, (c.lang, k)
        D[k] = dict(s, **c.ty(t[k]))
    return D, {'sc_' + k: c.ty(t[k]) for k in ('revoir', 'charge', 'voir')}


CSS = """
/* 18-12 : la scène qui grandit avec le défi (arbre) */
.df-scene{margin:0 auto 24px;max-width:440px;scroll-margin-top:74px}
.df-sc-cadre{position:relative;overflow:hidden;aspect-ratio:4/5;border-radius:24px;isolation:isolate;
 background:linear-gradient(180deg,#5f8bd8,#b4b3de 42%,#f1d6bd 60%,#9cbf55 74%,#86a83c);
 box-shadow:0 0 0 1px rgba(243,217,164,.5),0 26px 60px -32px rgba(0,0,0,.95),0 0 64px -22px rgba(255,206,130,.6)}
.df-sc-cadre img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.df-scene figcaption{margin:14px 0 0;text-align:center}
.df-sc-n{margin:0;text-wrap:balance;font:600 25px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums}
.df-sc-p{display:flex;align-items:flex-start;justify-content:center;margin:5px auto 0;max-width:34ch;min-height:2.9em;font-size:15.5px;line-height:1.45;color:var(--muted);text-wrap:balance}
.df-sc-n,.df-sc-p{transition:opacity .35s}
.df-sc-change .df-sc-n,.df-sc-change .df-sc-p{opacity:0}
.df-sc-rv{margin:8px 0 0}
.df-sc-rv[disabled]{opacity:.6;cursor:default}
@media(min-width:861px){
 .df[data-scene]{max-width:1000px}
 .df[data-scene] .df-defi:not([hidden]){display:grid;grid-template-columns:400px minmax(0,1fr);grid-template-rows:auto auto auto 1fr;column-gap:36px}
 .df[data-scene] .df-defi>*{grid-column:1/-1;min-width:0}
 .df[data-scene] .df-defi>.df-scene{grid-column:1;grid-row:1/span 4;position:sticky;top:84px;align-self:start;width:100%;margin:0}
 .df[data-scene] .df-defi>.df-tete,.df[data-scene] .df-defi>.df-prog,.df[data-scene] .df-defi>.df-grace,.df[data-scene] .df-defi>.df-jour{grid-column:2}}
/* jour coché loin de la scène (téléphone) : l'arbre pousse dans un petit cadre en bas de l'écran, et on peut aller le voir */
.df-sc-mini{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom,0px));z-index:190;display:grid;grid-template-columns:84px minmax(0,1fr);align-items:center;gap:14px;box-sizing:border-box;width:min(420px,calc(100vw - 24px));
 margin:0;padding:10px 16px 10px 10px;border:1px solid rgba(243,217,164,.6);border-radius:22px;background:#1c1932;color:#fff7e8;text-align:left;cursor:pointer;
 box-shadow:0 18px 50px -14px rgba(0,0,0,.9),0 0 40px -14px rgba(255,206,130,.6);opacity:0;transform:translate(-50%,24px);transition:opacity .35s,transform .45s cubic-bezier(.2,.8,.2,1);-webkit-tap-highlight-color:transparent}
.df-sc-mini.on{opacity:1;transform:translate(-50%,0)}
.df-sc-mini:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-sc-mini .df-sc-cadre{width:84px;border-radius:14px;box-shadow:0 0 0 1px rgba(243,217,164,.45)}
.df-sc-mini b{display:block;font:600 20px/1.2 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums}
.df-sc-mini small{display:block;margin:3px 0 0;font:400 14px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgba(245,230,200,.78)}
.df-sc-mini u{display:inline-block;margin:6px 0 0;font:600 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#F3D9A4;text-underline-offset:3px}
.df-fixe .df-sc-n,.df-fixe .df-sc-p{transition:none}
@media(prefers-reduced-motion:reduce){.df-sc-mini{transition:none}}
"""
