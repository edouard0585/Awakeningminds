# -*- coding: utf-8 -*-
"""La scène qui grandit avec le défi (18-12-2026, demande d'Edouard). Ce n'est pas un outil : seulement le bloc, les textes et le
style que les pages partagent (defis.py, defi21.py).
- L'arbre, pour un défi de 21 jours (page du défi 21 jours, et défi sur mesure de 21 jours) : une graine sous la terre, puis une
  étape par jour fait, jusqu'à l'arbre en fleurs. C'est le même arbre du début à la fin.
- Le jardin, pour un défi de 30 jours : une île de terre nue au-dessus des nuages, puis une nouveauté par jour fait, jusqu'au
  jardin tout en fleurs. Ce qui est arrivé un jour reste et grandit.
  Les défis de 7 et 14 jours n'ont pas de scène : ils gardent leur médaille.
- L'annonce, au moment de composer : une phrase dit ce qui va grandir, avec trois petites images de la scène (début, milieu et
  fin). Sous le choix de la durée, ou au-dessus du bouton de départ quand la durée est imposée (défi 21 jours). Elle se replie
  pour 7 et 14 jours.
Script : assets/outils/defis/scenes.js (MDO_SCENES), chargé avant defis.js.
Images : assets/outils/defis/<scène>/etape-XX-720.webp (la scène, 90 Ko au plus, une à la fois et la suivante d'avance),
etape-XX-160.webp (« Tes défis passés » et l'annonce) et etape-XX-1080.webp (la même étape en largeur, pour la carte à télécharger).
Peintes par travail/arbre-jardin-1212/scripts (arbre : etapes.py et large.py ; jardin : jardin.py et large_jardin.py).
Une phrase par étape, sous l'image : elle nomme ce qui vient d'apparaître et remplace le texte alternatif. Elle ne dit que ce
que l'image montre. Image changée : relire sa phrase dans les trois langues."""

# n : étapes après la première image ; jours : durées de défi qui montrent la scène ; trois : début, milieu et fin, pour l'annonce
SCENES = {'arbre': {'n': 21, 'jours': [21], 'trois': [0, 11, 21]}, 'jardin': {'n': 30, 'jours': [30], 'trois': [0, 15, 30]}}

TEXTES = {
    'fr': {
        'charge': 'Un instant',
        'arbre': {
            'annonce': 'Un arbre va grandir avec toi, de la graine aux fleurs.',
            'revoir': 'Revoir toute la pousse', 'voir': 'Voir ton arbre',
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
        'jardin': {
            'annonce': 'Un jardin va fleurir avec toi, au-dessus des nuages.',
            'revoir': 'Revoir ton jardin grandir', 'voir': 'Voir ton jardin',
            'age': ['Ton jardin t’attend', 'Ton jardin a 1 jour', 'Ton jardin a {n} jours'],
            'p': [
                'La terre est ratissée et attend tes graines.',
                'Tu as semé des graines dorées dans les sillons.',
                'Tu as arrosé la terre et les premières pousses sortent.',
                'Les pousses remplissent tous les sillons.',
                'Une herbe tendre recouvre la terre.',
                'Un chemin de pierres traverse l’herbe.',
                'Les premières marguerites se sont ouvertes.',
                'L’eau est arrivée et l’étang s’est rempli.',
                'Des boutons d’or brillent autour de l’étang.',
                'Des bambous poussent derrière le rocher.',
                'Une lanterne de pierre veille au bord de l’eau.',
                'La lavande a fleuri des deux côtés du jardin.',
                'Des feuilles de nénuphar flottent autour de trois boutons roses.',
                'Des papillons de toutes les couleurs sont arrivés.',
                'Un jeune cerisier a pris racine.',
                'Un petit pont rouge enjambe l’eau.',
                'Les azalées se sont couvertes de fleurs roses.',
                'Trois lotus se sont ouverts sur l’étang.',
                'Une carpe koï orange bondit hors de l’eau.',
                'Des iris violets bordent l’étang.',
                'L’étang déborde en cascade au-dessus des nuages.',
                'Un érable rouge a poussé près des bambous.',
                'Une grue blanche s’est posée près du pont.',
                'Des hortensias bleus et mauves ont fleuri.',
                'Des lampions s’allument entre les arbres.',
                'Le cerisier est en fleurs.',
                'Une arche de glycine s’ouvre sur le chemin.',
                'Un pavillon t’attend au fond du jardin.',
                'Trois grues passent dans le ciel.',
                'Le soir tombe et des lanternes montent vers le ciel.',
                'Ton jardin est tout en fleurs dans la lumière dorée.',
            ]},
    },
    'en': {
        'charge': 'One moment',
        'arbre': {
            'annonce': 'A tree will grow with you, from seed to blossom.',
            'revoir': 'Watch it grow again', 'voir': 'See your tree',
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
        'jardin': {
            'annonce': 'A garden will bloom with you, high above the clouds.',
            'revoir': 'Watch it grow again', 'voir': 'See your garden',
            'age': ['Your garden is waiting', 'Your garden is 1 day old', 'Your garden is {n} days old'],
            'p': [
                'The earth is raked and waiting for your seeds.',
                'You have sown golden seeds along the furrows.',
                'You have watered the earth and the first shoots are coming up.',
                'The shoots fill every furrow.',
                'Soft grass now covers the earth.',
                'A stone path winds through the grass.',
                'The first daisies have opened.',
                'The pond has filled with water.',
                'Buttercups shine around the pond.',
                'Bamboo is growing behind the rock.',
                'A stone lantern keeps watch by the water.',
                'Lavender has bloomed on both sides of the garden.',
                'Lily pads float around three pink buds.',
                'Pink, blue and golden butterflies have arrived.',
                'A young cherry tree has taken root.',
                'A little red bridge crosses the water.',
                'The azaleas are covered in pink flowers.',
                'Three lotus flowers have opened on the pond.',
                'An orange koi leaps out of the water.',
                'Purple irises line the pond.',
                'The pond spills over in a waterfall above the clouds.',
                'A red maple has grown beside the bamboo.',
                'A white crane has landed by the bridge.',
                'Blue and mauve hydrangeas have bloomed.',
                'Paper lanterns light up between the trees.',
                'The cherry tree is in bloom.',
                'A wisteria arch now frames the path.',
                'A pavilion is waiting for you at the back of the garden.',
                'Three cranes fly across the sky.',
                'Evening falls and lanterns rise into the sky.',
                'Your garden is in full bloom in the golden light.',
            ]},
    },
    'es': {
        'charge': 'Un momento',
        'arbre': {
            'annonce': 'Un árbol crecerá contigo, de la semilla a la flor.',
            'revoir': 'Ver de nuevo cómo creció', 'voir': 'Ver tu árbol',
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
        'jardin': {
            'annonce': 'Un jardín florecerá contigo, por encima de las nubes.',
            'revoir': 'Ver de nuevo cómo creció', 'voir': 'Ver tu jardín',
            'age': ['Tu jardín te espera', 'Tu jardín tiene 1 día', 'Tu jardín tiene {n} días'],
            'p': [
                'La tierra está rastrillada y espera tus semillas.',
                'Has sembrado semillas doradas en los surcos.',
                'Has regado la tierra y salen los primeros brotes.',
                'Los brotes llenan todos los surcos.',
                'Una hierba tierna cubre la tierra.',
                'Un camino de piedras cruza la hierba.',
                'Se han abierto las primeras margaritas.',
                'Ha llegado el agua y el estanque está lleno.',
                'Los botones de oro brillan alrededor del estanque.',
                'Crecen bambúes detrás de la roca.',
                'Un farol de piedra vela junto al agua.',
                'La lavanda ha florecido a ambos lados del jardín.',
                'Las hojas de nenúfar flotan alrededor de tres capullos rosas.',
                'Han llegado mariposas de todos los colores.',
                'Un cerezo joven ha echado raíces.',
                'Un puentecito rojo cruza el agua.',
                'Las azaleas se han cubierto de flores rosas.',
                'Tres flores de loto se han abierto en el estanque.',
                'Una carpa koi naranja salta fuera del agua.',
                'Unos lirios violetas bordean el estanque.',
                'El estanque cae en cascada sobre las nubes.',
                'Un arce rojo ha crecido junto a los bambúes.',
                'Una grulla blanca se ha posado junto al puente.',
                'Han florecido hortensias azules y malvas.',
                'Se encienden farolillos entre los árboles.',
                'El cerezo está en flor.',
                'Un arco de glicinas se abre sobre el camino.',
                'Un pabellón te espera al fondo del jardín.',
                'Tres grullas cruzan el cielo.',
                'Cae la tarde y suben farolillos al cielo.',
                'Tu jardín está en plena flor bajo la luz dorada.',
            ]},
    },
}


def _t(c): return TEXTES.get(c.lang, TEXTES['en'])


def bloc(c):
    """La scène, tout en haut du défi en cours. Cachée tant que le script n'a pas de scène pour cette durée."""
    return ('<figure class="df-scene" hidden><div class="df-sc-cadre" aria-hidden="true"></div>'
            '<figcaption><p class="df-sc-n"></p><p class="df-sc-p"></p>'
            '<button type="button" class="ot-btn2 df-sc-rv" hidden></button></figcaption></figure>'
            '<script>window.mdScene&&mdScene()</script>')   # défi en cours : son image part tout de suite (defis_entete.py)


def de(n):
    """Nom de la scène d'un défi de n jours, ou ''."""
    return next((k for k, s in SCENES.items() if n in s['jours']), '')


def annonce(c, durees, n):
    """L'annonce, au moment de composer : une phrase par scène que la page propose ; n : la durée déjà choisie à l'arrivée.
    Les trois cadres reçoivent leurs images du script, une fois la durée choisie. Pour un lecteur d'écran, la phrase suffit."""
    t = _t(c); on = lambda x: ' on' if x else ''
    coupe = lambda p: '</span> <span>'.join(c.E(x) for x in p.replace(', ', ',|').split('|'))   # à la ligne après la virgule
    b = ''.join(f'<div class="df-an-b{on(k == de(n))}" data-sc="{k}"><div class="df-an-i" aria-hidden="true"><i></i><i></i><i></i></div>'
                f'<p class="df-an-p" id="df-an-{k}"><span>{coupe(c.ty(t[k]["annonce"]))}</span></p></div>' for k in dict.fromkeys(map(de, durees)) if k)
    return f'<div class="df-an{on(de(n))}"><div class="df-an-c">{b}</div></div>' if b else ''


def decrit(n):
    """Attribut d'un choix de durée : sa phrase, pour les lecteurs d'écran."""
    return f' aria-describedby="df-an-{de(n)}"' if de(n) else ''


def config(c, durees):
    """(réglages MDO.D.defisScenes, libellés MDO.t) : seulement les scènes des durées de défi que la page propose."""
    t = _t(c); D = {}
    for k, s in SCENES.items():
        assert len(t[k]['p']) == s['n'] + 1 and len(t[k]['age']) == 3, (c.lang, k)
        if set(s['jours']) & set(durees): D[k] = dict(s, **c.ty({x: v for x, v in t[k].items() if x != 'annonce'}))   # l'annonce est dans la page
    return D, {'sc_charge': c.ty(t['charge'])}


CSS = """
/* 18-12 : la scène qui grandit avec le défi (arbre, jardin) */
.df-scene{margin:0 auto 24px;max-width:560px;scroll-margin-top:74px}
.df-sc-cadre{position:relative;overflow:hidden;aspect-ratio:4/5;border-radius:24px;isolation:isolate;
 background:linear-gradient(180deg,#5f8bd8,#b4b3de 42%,#f1d6bd 60%,#9cbf55 74%,#86a83c);
 box-shadow:0 0 0 1px rgba(243,217,164,.5),0 26px 60px -32px rgba(0,0,0,.95),0 0 64px -22px rgba(255,206,130,.6)}
.df[data-scene=jardin] .df-sc-cadre{background:linear-gradient(180deg,#7ea3e2,#c3bbe6 20%,#f5dde4 33%,#ebe2f0 58%,#c3cdef)}
.df-sc-cadre img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.df-scene figcaption{margin:14px 0 0;text-align:center}
.df-sc-n{margin:0;min-height:1.2em;text-wrap:balance;font:600 25px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums}
.df-sc-p{display:flex;align-items:flex-start;justify-content:center;margin:5px auto 0;max-width:34ch;min-height:2.9em;font-size:15.5px;line-height:1.45;color:var(--muted);text-wrap:balance}
.df-sc-n,.df-sc-p{transition:opacity .35s}
.df-sc-change .df-sc-n,.df-sc-change .df-sc-p{opacity:0}
.df-sc-rv{margin:8px 0 0}
.df-sc-rv[disabled]{opacity:.6;cursor:default}
@media(max-width:599px){.df-scene{margin:-10px -10px 22px;max-width:none;scroll-margin-top:68px}.df-sc-cadre{border-radius:22px}}   /* presque d'un bord à l'autre de la carte */
/* sur ordinateur : à gauche, la scène reste à l'écran (image et phrase entières) pendant qu'on lit le jour à droite. Safari la
   retient au bloc parent, pas à sa case : .df-haut s'arrête donc avec la carte du jour */
@media(min-width:861px){
 .defi-la .df[data-scene]{max-width:1000px}
 .df[data-scene] .df-haut{display:grid;grid-template-columns:min(44%,clamp(340px,calc((100vh - 200px)*.8),460px)) minmax(0,1fr);grid-template-rows:auto auto auto 1fr;column-gap:36px}
 .df[data-scene] .df-haut>*{grid-column:2;min-width:0}
 .df[data-scene] .df-haut>.df-scene{grid-column:1;grid-row:1/span 4;position:sticky;top:84px;align-self:start;width:100%;margin:0}
 .df.df-seul .df-haut>.df-scene{top:20px}}
.df.df-seul .df-scene{scroll-margin-top:10px}
/* l'annonce, au moment de composer : trois petites images de la scène et une phrase ; se replie en douceur pour 7 et 14 jours */
.df-an{display:grid;grid-template-rows:0fr}
.df-an.on{grid-template-rows:1fr}
.df-an-c{display:grid;min-width:0;min-height:0;overflow:hidden}
.df-an-b{grid-area:1/1;display:flex;flex-direction:column;align-items:center;gap:12px;min-width:0;padding:20px 6px 8px;opacity:0;visibility:hidden}
.df-an-b.on{opacity:1;visibility:visible}
.df-an.vif{transition:grid-template-rows .45s ease}
.df-an.vif .df-an-b{transition:opacity .16s,visibility 0s .16s}
.df-an.vif .df-an-b.on{transition:opacity .32s .1s,visibility 0s}
.df-an-i{position:relative;display:flex;align-items:flex-end;justify-content:center;gap:14px;flex:none}
.df-an-i::before{content:"";position:absolute;left:24px;right:30px;bottom:34px;height:1px;background:linear-gradient(90deg,rgba(243,217,164,.25),rgba(243,217,164,.9))}
.df-an-i i{position:relative;display:block;overflow:hidden;width:58px;aspect-ratio:4/5;border-radius:14px;background:linear-gradient(180deg,#8fb0e6,#f1d6bd 60%,#8fae4a);box-shadow:0 0 0 1px rgba(243,217,164,.55),0 14px 24px -14px rgba(0,0,0,.9)}
.df-an-i i:nth-child(2){width:68px}
.df-an-i i:nth-child(3){width:80px;box-shadow:0 0 0 1px rgba(243,217,164,.8),0 14px 24px -14px rgba(0,0,0,.9),0 0 30px -6px rgba(255,206,130,.7)}
.df-an-i img{display:block;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .4s}
.df-an-i img.vu{opacity:1}
.df-an-b.on .df-an-i i{animation:df-an .55s cubic-bezier(.2,.8,.2,1) both}
.df-an-b.on .df-an-i i:nth-child(2){animation-delay:.12s}.df-an-b.on .df-an-i i:nth-child(3){animation-delay:.24s}
@keyframes df-an{from{opacity:0;transform:translateY(10px) scale(.86)}to{opacity:1;transform:none}}
.df-an-p{margin:0;font:600 20px/1.3 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-an-p span{display:block}
@media(min-width:701px){.df-an-b{flex-direction:row;justify-content:center;gap:28px;padding-top:24px;text-align:left}.df-an-p{font-size:23px}}
/* jour coché loin de la scène (téléphone) : la scène pousse dans un petit cadre en bas de l'écran, et on peut aller le voir */
.df-sc-mini{position:fixed;left:50%;bottom:calc(14px + env(safe-area-inset-bottom,0px));z-index:190;display:grid;grid-template-columns:84px minmax(0,1fr);align-items:center;gap:14px;box-sizing:border-box;width:min(420px,calc(100vw - 24px));
 margin:0;padding:10px 16px 10px 10px;border:1px solid rgba(243,217,164,.6);border-radius:22px;background:#1c1932;color:#fff7e8;text-align:left;cursor:pointer;
 box-shadow:0 18px 50px -14px rgba(0,0,0,.9),0 0 40px -14px rgba(255,206,130,.6);opacity:0;transform:translate(-50%,24px);transition:opacity .35s,transform .45s cubic-bezier(.2,.8,.2,1);-webkit-tap-highlight-color:transparent}
.df-sc-mini.on{opacity:1;transform:translate(-50%,0)}
.df-sc-mini:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-sc-mini .df-sc-cadre{width:84px;border-radius:14px;box-shadow:0 0 0 1px rgba(243,217,164,.45)}
.df-sc-mini b{display:block;font:600 20px/1.2 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums}
.df-sc-mini small{display:block;margin:3px 0 0;font:400 14px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgba(245,230,200,.78)}
.df-sc-mini u{display:inline-block;margin:6px 0 0;font:600 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#F3D9A4;text-underline-offset:3px}
.df-fixe .df-sc-n,.df-fixe .df-sc-p,.df-fixe .df-an,.df-fixe .df-an-b,.df-fixe .df-an-i img{transition:none!important}
.df-fixe .df-an-i i{animation:none!important}
@media(prefers-reduced-motion:reduce){.df-sc-mini,.df .df-an,.df .df-an-b,.df .df-an-i img{transition:none!important}.df .df-an-i i{animation:none!important}}
"""
