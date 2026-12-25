# -*- coding: utf-8 -*-
"""Sphère de respiration (08-12-2026) : « inspirer expirer » (fr), « breathing bubble » (en), « inhala exhala » (es).
Une sphère de lumière (canvas 2D : dégradés radiaux, halo, fines particules) grandit à l'inspiration, se tient pendant la
rétention et se vide à l'expiration. Autour, un anneau montre tout le cycle (inspire, rétention, expire, pause) avec un
point qui avance. Rythmes prêts (4-4, 4-6, 5-5, 4-7-8, carré) ou rythme libre ; consignes à voix haute (voix de l'app,
assets/outils/voix/<langue>/), note douce ou silence ; 1, 3, 5, 10 min ou sans fin ; 4 thèmes ; plein écran ; écran allumé.
Complète l'exercice guidé de cohérence cardiaque (/fr/exercice-de-respiration-coherence-cardiaque.html) : ici, une immersion
visuelle libre. Script : assets/outils/sphere/bulle-de-verre.js (avant le 11-12 : assets/outils/sphere.js). Textes : _tools/outils/sphere_<langue>.json (clé « outil »).
Réglages gardés dans ce navigateur (mdo_sphere) ; un lien « #46 » du texte de la page règle le rythme 4-6.

11-12-2026 (« plus réaliste, joli, artistique ») : la sphère devient une bulle de verre (assets/outils/sphere/bulle-de-verre.js,
qui remplace assets/outils/sphere.js : même comportement, seul le dessin change) ; les rythmes et le guide sonore ont les
petites illustrations de l'app (assets/outils/sphere/<nom>-<taille>.webp, 1x et 2x, reprises de ~/MindExplorerOffline/assets/
icones) ; les pastilles de couleur sont des billes de verre ; le bouton plein écran a des coins dorés.

11-12-2026 au soir (demande d'Edouard) : la bulle de verre laisse la place à la jeune femme qu'il a dessinée, une bulle de
chewing-gum aux lèvres. La bulle gonfle quand on expire et dégonfle quand on inspire, sans jamais quitter les lèvres ; la
poitrine et les épaules suivent le souffle. À la fin de la séance la bulle lui éclate dans la figure : un « pop » (morceaux,
petits traits), puis de la gomme rose collée sur le nez, les joues et le menton, et elle sourit sur l'écran de fin.
Script : assets/outils/sphere.js (même moteur de rythme, de sons et de réglages qu'avant) + assets/outils/respiration/femme.js
(animation WebGL du dessin, commune avec l'exercice de respiration). Images : assets/outils/sphere/femme-bulle-de-chewing-gum-
{680,880}.webp (la femme sans sa bulle, visage reconstruit) et bulle-et-gomme.webp (atlas : bulle, gomme, sourire).

11-12-2026, 23 h (demande d'Edouard : « la femme animée est légèrement trop grande, fais-la légèrement plus petite mais
augmente un peu la taille de la bulle de chewing-gum ») : la fenêtre du dessin montrée dans la toile (VUE, passée à
femme.js) est 1/0,91 fois plus grande, autour d'un point de sa poitrine : la femme paraît 9 % plus petite et son visage
descend un peu vers le centre de l'anneau. La bulle grossit jusqu'à 1,25 fois sa taille dessinée (avant : 1), soit
+14 % à l'écran à son plus gros ; à son plus petit elle garde sa taille d'avant. Elle reste aux lèvres et ne touche
jamais l'anneau, même quand elle enfle avant d'éclater. Les consignes passent par assets/outils/respiration/voix.js,
commun avec l'exercice de respiration : chaque mot part pile au début de sa phase et s'arrête avant la suivante.

12-12-2026 (Edouard : « Pour exercice respiration que cela ne soit pas trop rapide !! ») : réglage de vitesse sous les
rythmes, les mêmes trois crans que l'exercice guidé (Très lent ×1,4, Lent ×1,2, Classique ×1 ; chaque temps arrondi à la
demi-seconde). « Lent » par défaut : plus aucune inspiration sous 5 s (Apaisement 5-7, Équilibre 6-6, Sommeil 5-8,5-9,5).
Le rythme libre garde ses secondes (le réglage est caché). 25-12 : quatre cases (inspire, apnée poumons pleins, expire, apnée
poumons vides), la durée d'un cycle et les respirations par minute dessous ; dans l'app (« Respire à ton rythme »), ces cases sont
en haut et montrent aussi les secondes d'un rythme prêt : un appui sur + ou − en fait un rythme libre. La vitesse peut changer pendant la séance : la bulle, l'anneau,
la voix et la fin suivent aussitôt. La pause poumons vides s'écrit comme elle se dit : « Maintiens » (Hold, Mantén).

12-12-2026, tour 2 : « Yeux fermés » (case éteinte par défaut, mémorisée : mdo_sphere_yeux) : pendant la séance, l'écran
passe au noir après 4 s sans geste (assets/outils/ecran-sombre.js) et une note douce marque chaque temps du souffle, même
en silence, plus bas sous la voix. « Ambiance » sous la voix : boucles CC0 du site seulement (AMBIANCES : pluie, rivière,
feu ; jamais Océan ni Forêt, sous CC BY), au niveau de la page des sons (NIV) mais plus bas ; aucune par défaut.
Fin de séance : pastille « jours d'affilée » et bouton « Me le rappeler chaque jour » (assets/outils/sphere/suite.js,
assets/outils/rappel.js : fichier d'agenda fait dans le navigateur, rien n'est envoyé)."""

SEANCES_THEME = ['calm', 'fourMin', 'learningBasics']   # 18-12 : le souffle et le calme (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'respiration/femme', 'respiration/voix', 'ecran-sombre', 'rappel', 'sphere', 'sphere/suite']   # 11-12 au soir : la femme à la bulle de chewing-gum (avant : 'sphere/bulle-de-verre') ; 23 h : consignes par voix.js
FEMME = ('femme-bulle-de-chewing-gum', [(680, 754), (880, 975)])   # image de la femme, deux tailles (téléphone, Retina)
ATLAS = 'bulle-et-gomme.webp'                            # bulle, gomme éclatée et sourire, dans une seule image
GEO = {"img": [1191, 1320], "atlas": [526, 230], "bulle": {"b": [693, 170, 880, 365], "a": [3, 3, 187, 195]}, "gomme": {"b": [590, 168, 790, 392], "a": [193, 3, 200, 224]}, "sourire": {"b": [653, 221, 780, 298], "a": [396, 3, 127, 77]}}   # boîtes des calques dans le dessin d'origine (1191 × 1320) et dans l'atlas ; écrit par travail/femmes/exporte.py
# fenêtre du dessin montrée dans la toile (pixels du dessin d'origine) : celle de femme.js, agrandie de 1/ECHELLE autour
# de ANCRE (fractions de la fenêtre : un point de la poitrine). Même rapport largeur/hauteur : la scène garde son format.
VUE0, ECHELLE, ANCRE = [-20, -28, 1231, 1348], 0.91, (0.5, 0.77)
VUE = [round(VUE0[0] + ANCRE[0] * VUE0[2] * (1 - 1 / ECHELLE), 2), round(VUE0[1] + ANCRE[1] * VUE0[3] * (1 - 1 / ECHELLE), 2),
       round(VUE0[2] / ECHELLE, 2), round(VUE0[3] / ECHELLE, 2)]
FEMME_PLACE = (-VUE[0] / VUE[2] * 100, -VUE[1] / VUE[3] * 100, GEO['img'][0] / VUE[2] * 100)   # image fixe : gauche, haut, largeur (%)
# rythmes prêts : clé → secondes [inspire, retiens, expire, pause] ; la clé « code » sert aux liens du texte (#46…)
RYTHMES = [('detente', [4, 0, 4, 0]), ('apaisement', [4, 0, 6, 0]), ('equilibre', [5, 0, 5, 0]),
           ('sommeil', [4, 7, 8, 0]), ('carre', [4, 4, 4, 4])]
# 25-12 (Edouard : « choisir combien de secondes entre chaque inspiration/expiration », « intégrer une phase d'apnée ») : le rythme
# libre part sans apnée ; l'apnée poumons pleins et l'apnée poumons vides se règlent chacune de 0 (« sans ») à 15 s
LIBRE = [5, 0, 7, 0]                                     # rythme libre proposé au départ
# 12-12 : vitesses des rythmes prêts (pas du rythme libre), les mêmes que l'exercice guidé (_tools/outils.py, VITESSES)
VITESSES = (('tres_lent', 1.4), ('lent', 1.2), ('classique', 1.0))
BORNES = [(2, 12), (0, 15), (2, 16), (0, 15)]            # secondes permises pour chaque temps du rythme libre
TEMPS = ['inspire', 'retiens', 'expire', 'pause']
DUREES = [1, 3, 5, 10, 15, 20, 0]                        # minutes ; 0 = sans fin ; 15 et 20 : 12-12 (Edouard)
GUIDES = ['voix', 'note', 'aucun']
# 12-12 : ambiance sous la voix, boucles CC0 de la page des sons (assets/outils/sons/<nom>.mp3) ; jamais Océan ni Forêt (CC BY)
AMBIANCES = ['aucune', 'pluie', 'riviere', 'feu']   # 12-12, tour 3 : plus les bols, un son tenu et accordé brouillait la note de chaque temps
NIV_AMB = {'pluie': 0.1, 'riviere': -1.0, 'feu': 8.2}   # correction de niveau (dB), celle de sons.py (NIV)
GAIN_AMB = 0.22                                                       # sous la voix : bien plus bas que la page des sons
# thèmes : clair, milieu, profond, halo, éclat (r, g, b) — le même dessin, quatre lumières ; l'éclat (lumière chaude des
# reflets, de la comète et de quelques poussières) relie chaque thème à l'or du site
THEMES = {
    'ocean': [[225, 250, 255], [110, 210, 232], [38, 104, 186], [90, 200, 235], [255, 236, 196]],
    'aurore': [[255, 238, 224], [255, 170, 152], [208, 92, 148], [255, 150, 128], [255, 222, 168]],
    'or': [[255, 247, 226], [243, 217, 164], [184, 147, 79], [232, 192, 112], [255, 240, 205]],
    'nuit': [[232, 228, 255], [152, 138, 255], [68, 50, 160], [128, 108, 255], [246, 224, 176]],
}
DEFAUT = {'rythme': 'apaisement', 'duree': 3, 'guide': 'voix', 'theme': 'ocean', 'vitesse': 'lent', 'ambiance': 'aucune'}
# petites illustrations de l'app : clé du rythme ou du guide → (fichier, taille 1x, texte alternatif par langue)
ICONES = {
    'detente': ('galets-empiles', 30, {'fr': 'Galets empilés entre des feuilles', 'en': 'Pebbles stacked among green leaves',
                                       'es': 'Guijarros apilados entre hojas verdes'}),
    'apaisement': ('nenuphar-blanc', 30, {'fr': 'Nénuphar blanc ouvert sur sa feuille', 'en': 'White water lily open on its pad',
                                          'es': 'Nenúfar blanco abierto sobre su hoja'}),
    'equilibre': ('yin-yang', 30, {'fr': 'Yin et yang peints à l’encre', 'en': 'Yin and yang painted in ink', 'es': 'Yin y yang pintados con tinta'}),
    'sommeil': ('croissant-de-lune', 30, {'fr': 'Croissant de lune en argent ciselé', 'en': 'Carved silver crescent moon',
                                          'es': 'Luna creciente de plata cincelada'}),
    'carre': ('coffret-en-bois', 30, {'fr': 'Coffret carré en bois sculpté', 'en': 'Carved square wooden box', 'es': 'Cofre cuadrado de madera tallada'}),
    'libre': ('colombe-blanche', 30, {'fr': 'Colombe blanche qui prend son envol', 'en': 'White dove taking flight', 'es': 'Paloma blanca alzando el vuelo'}),
    'voix': ('souffle-expire', 26, {'fr': 'Homme qui expire lentement, les yeux fermés', 'en': 'Man breathing out slowly with eyes closed',
                                    'es': 'Hombre que exhala despacio con los ojos cerrados'}),
    'note': ('bol-chantant', 26, {'fr': 'Bol chantant en laiton sur son coussin', 'en': 'Brass singing bowl on its cushion',
                                  'es': 'Cuenco tibetano de latón sobre su cojín'}),
    'aucun': ('plume-sur-galet', 26, {'fr': 'Plume blanche posée sur un galet', 'en': 'White feather resting on a pebble',
                                      'es': 'Pluma blanca sobre un guijarro'}),
}
# séances de l'app proposées à la fin, selon l'intention du rythme
INTENTION = {'detente': 'calme', 'equilibre': 'calme', 'carre': 'calme', 'libre': 'calme', 'apaisement': 'apaise', 'sommeil': 'sommeil'}
SEANCES = {'calme': ['corps04', 'appren02', '4minut05'], 'apaise': ['corps07', '4minut04', 'corps01'],
           'sommeil': ['corpsc03', 'reves02', 'corps01']}

CSS = """
.sp{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:26px 40px;align-items:center}
.sp-g{display:flex;flex-direction:column;align-items:center;gap:14px;min-width:0}
.sp-scene{position:relative;width:min(100%,410px);aspect-ratio:1231/1348;touch-action:manipulation}
.sp-cv,.sp-gl{position:absolute;inset:0;width:100%;height:100%;display:block;pointer-events:none}
.sp-gl{opacity:0}.sp-ok .sp-gl{opacity:1}
.sp-femme{position:absolute;@FEMME_PLACE@;max-width:none;height:auto;display:block;margin:0;border:0;border-radius:0;background:none;box-shadow:none;pointer-events:none;-webkit-user-select:none;user-select:none}
.sp-ok .sp-femme{visibility:hidden}
.sp-centre{position:absolute;left:0;right:0;bottom:-3%;display:flex;align-items:baseline;justify-content:center;gap:12px;min-height:54px;text-align:center;pointer-events:none}
.sp-mot{font:600 clamp(30px,3.6vw,40px)/1.05 'Cormorant Garamond',Georgia,serif;color:#fff9ee;text-shadow:0 0 16px #0b0a18,0 0 7px #0b0a18,0 1px 2px rgba(8,8,24,.8);text-wrap:balance}
.sp[data-etat=repos] .sp-mot,.sp[data-etat=fin] .sp-mot{font-size:clamp(23px,2.6vw,28px)}
.sp-mot.sp-l{font-size:clamp(25px,3vw,33px)}
.sp-compte{font:500 clamp(38px,4.4vw,50px)/1 'Cormorant Garamond',Georgia,serif;color:#fff1d6;font-variant-numeric:tabular-nums;text-shadow:0 0 16px #0b0a18,0 0 7px #0b0a18;min-width:.6em}
.sp-compte:empty{display:none}
.sp-pe{position:absolute;right:0;top:0;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;cursor:pointer;
 border:1px solid rgba(226,194,133,.42);color:#fff7e8;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);transition:border-color .2s,box-shadow .2s;
 background:radial-gradient(circle at 50% 22%,rgba(255,236,190,.16),rgba(255,236,190,0) 58%),radial-gradient(circle,rgba(24,21,44,.82),rgba(10,9,22,.86) 74%);
 box-shadow:inset 0 1px 0 rgba(255,240,210,.18),inset 0 -2px 6px rgba(0,0,0,.45),0 6px 16px -8px rgba(0,0,0,.85)}
.sp-pe:hover{border-color:var(--gold);box-shadow:inset 0 1px 0 rgba(255,240,210,.22),inset 0 -2px 6px rgba(0,0,0,.45),0 0 18px -4px rgba(226,194,133,.6)}
.sp-pe svg{width:22px;height:22px;filter:drop-shadow(0 1px 1px rgba(0,0,0,.6))}.sp-pe .q{display:none}
.sp.sp-fs .sp-pe .o{display:none}.sp.sp-fs .sp-pe .q{display:block}
.sp-info{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 14px;margin:0;min-height:20px;font:14px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);font-variant-numeric:tabular-nums}
.sp-info b{font-weight:600;color:#fff7e8}
.sp-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.sp-cmd .ot-btn{min-width:178px}
.sp-r{display:grid;gap:18px;min-width:0}
.sp-r fieldset{border:0;margin:0;padding:0;min-width:0}
.sp-r legend{padding:0;margin:0 0 9px}
.sp-r fieldset[disabled]{opacity:.45}
.sp-rythmes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.sp-rythmes input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.sp-rythmes label{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:58px;padding:8px 4px 7px;text-align:center;cursor:pointer;
 border:1px solid rgba(255,255,255,.16);border-radius:14px;background:rgba(255,255,255,.03);color:var(--muted);font:500 14px/1.15 'Avenir Next','Segoe UI',system-ui,sans-serif;
 transition:border-color .15s,background .15s,color .15s;-webkit-tap-highlight-color:transparent}
.sp-rythmes label small{font-size:12px;letter-spacing:.05em;color:var(--dim);font-variant-numeric:tabular-nums;white-space:nowrap}
.sp-rythmes label:hover{border-color:rgba(var(--acc-rgb),.6);color:var(--ink)}
.sp-rythmes input:checked+label{border-color:rgb(var(--acc-rgb));background:rgba(var(--acc-rgb),.14);color:#fff7e8}
.sp-rythmes input:checked+label small{color:rgb(var(--acc-rgb))}
.sp-rythmes input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
.sp-ic{display:block;flex:none;width:30px;height:30px;margin:0 0 2px;filter:drop-shadow(0 3px 4px rgba(0,0,0,.6));transition:transform .35s cubic-bezier(.3,.7,.3,1),filter .35s}
.sp-rythmes label:hover .sp-ic,.sp-rythmes input:checked+label .sp-ic{transform:translateY(-1px) scale(1.07);filter:drop-shadow(0 3px 4px rgba(0,0,0,.6)) drop-shadow(0 0 7px rgba(var(--acc-rgb),.45))}
.sp-f-guide .ot-seg label{padding-left:7px}
.sp-f-duree .ot-seg{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px}
.sp-f-duree .ot-seg label{padding:0 2px;white-space:nowrap}
@media(max-width:560px),(min-width:821px) and (max-width:1040px){.sp-f-duree .ot-seg{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.sp-f-duree .ot-seg label:last-child{grid-column:span 2}}
.sp-f-guide .sp-ic{width:26px;height:26px;margin:0}
.sp-f-guide input:checked+label .sp-ic{filter:drop-shadow(0 3px 4px rgba(0,0,0,.6)) drop-shadow(0 0 6px rgba(243,217,164,.5))}
.sp-yx{display:flex;align-items:flex-start;gap:11px;text-wrap:balance;cursor:pointer;font:14px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);-webkit-tap-highlight-color:transparent}
.sp-yx input{flex:none;width:20px;height:20px;margin:1px 0 0;accent-color:rgb(var(--acc-rgb));cursor:pointer}
.sp-yx:hover{color:var(--ink)}
.sp-libre{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:10px 0 0}
.sp-v-detail{margin:9px 0 0;font:13.5px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);font-variant-numeric:tabular-nums}
.sp-pas{display:flex;flex-direction:column;align-items:center;justify-content:space-between;gap:9px;padding:11px 7px 9px;border:1px solid rgba(255,255,255,.14);border-radius:16px;background:rgba(255,255,255,.03);min-width:0;text-align:center;transition:border-color .2s,background .2s}
.sp-pas.on{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.1)}
.sp-pas span{display:grid;gap:3px;min-width:0;font:600 14.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--ink)}
.sp-pas small{font-size:13px;font-weight:500;line-height:1.25;color:var(--muted)}
.sp-pas div{display:flex;align-items:center;justify-content:center;gap:4px;width:100%}
.sp-pas button{position:relative;flex:none;width:42px;height:42px;padding:0;border:1px solid rgba(226,194,133,.3);border-radius:50%;color:#F3D9A4;font-size:19px;line-height:1;cursor:pointer;
 background:radial-gradient(circle at 50% 18%,rgba(255,236,190,.14),rgba(255,236,190,0) 58%),radial-gradient(circle,rgba(30,26,56,.85),rgba(12,11,26,.9) 76%);
 box-shadow:inset 0 1px 0 rgba(255,240,210,.14),inset 0 -2px 5px rgba(0,0,0,.4);text-shadow:0 0 8px rgba(243,217,164,.45);transition:border-color .2s,box-shadow .2s}
.sp-pas button:hover{border-color:var(--gold);color:#fff7e8;box-shadow:inset 0 1px 0 rgba(255,240,210,.18),inset 0 -2px 5px rgba(0,0,0,.4),0 0 14px -4px rgba(226,194,133,.55)}
.sp-pas button[disabled]{opacity:.3;cursor:default;box-shadow:none}
.sp-pas button::after{content:"";position:absolute;inset:-7px -5px}
.sp-pas output{flex:none;min-width:48px;text-align:center;font:600 16px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#fff7e8;font-variant-numeric:tabular-nums;white-space:nowrap}
.sp-pas.sans output{font-weight:500;color:var(--muted)}
.sp-app .sp-libre{margin-top:0}.sp-app .sp-rythmes{margin-top:14px}
.sp-serre .sp-pas div{display:grid;grid-template-columns:auto auto;gap:10px 18px}
.sp-serre .sp-pas output{grid-column:1/-1;grid-row:1}
.sp-deux .sp-rythmes{grid-template-columns:repeat(2,minmax(0,1fr))}
.sp-trois .sp-f-duree .ot-seg{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.sp-trois .sp-f-duree .ot-seg label:last-child{grid-column:1/-1}
.sp-themes label{padding-left:8px}
.sp-pt{position:relative;width:24px;height:24px;border-radius:50%;flex:none;
 background:radial-gradient(circle at 33% 27%,rgba(255,255,255,.95) 0,rgba(255,255,255,.55) 9%,rgba(255,255,255,0) 21%),
 radial-gradient(70% 42% at 62% 88%,rgba(var(--a),.95),rgba(var(--a),0) 70%),
 radial-gradient(circle at 42% 38%,rgb(var(--b)),rgb(var(--c)) 62%,rgb(var(--c)) 78%,rgba(var(--b),.95) 100%);
 box-shadow:inset 0 0 0 1px rgba(255,255,255,.22),inset 0 -3px 5px rgba(0,0,0,.28),0 0 12px -2px rgb(var(--b)),0 3px 5px -1px rgba(0,0,0,.6)}
.sp-pt::after{content:"";position:absolute;left:24%;right:24%;bottom:-5px;height:4px;border-radius:50%;background:rgba(var(--b),.45);filter:blur(2px)}
.sp-themes input:checked+label .sp-pt{box-shadow:inset 0 0 0 1px rgba(255,255,255,.3),inset 0 -3px 5px rgba(0,0,0,.25),0 0 16px 0 rgb(var(--b)),0 3px 5px -1px rgba(0,0,0,.6)}
.sp-fin{grid-column:2;grid-row:1;text-align:center;padding:4px 0 0;min-width:0;outline:none}
.sp-fin .ot-h{font-size:clamp(27px,3.2vw,34px)}
.sp-stats{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.sp-stats li{display:inline-flex;align-items:center;gap:8px;font:500 13px/1 'Avenir Next',sans-serif;color:var(--ink);border:1px solid rgba(var(--acc-rgb),.45);
 background:linear-gradient(180deg,rgba(var(--acc-rgb),.14),rgba(var(--acc-rgb),.05));border-radius:99px;padding:6px 14px 6px 8px;font-variant-numeric:tabular-nums;
 box-shadow:0 0 18px -10px rgba(var(--acc-rgb),.7)}
.sp-stats li::before{content:"";flex:none;width:20px;height:20px;background-position:center;background-size:contain;background-repeat:no-repeat;filter:drop-shadow(0 1px 2px rgba(0,0,0,.55))}
.sp-s1::before{background-image:url(/assets/outils/sphere/sablier-laiton-36.webp)}
.sp-s2::before{background-image:url(/assets/outils/sphere/feuille-au-vent-36.webp)}
.sp-s3::before{background-image:url(/assets/outils/sphere/lotus-dore-36.webp)}
.sp-s4::before{background-image:url(/assets/outils/defis/flamme-sur-lotus-48.webp)}
.sp-stats li[hidden]{display:none}
.sp-rap svg{flex:none;width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.sp-rap-p{max-width:32em;margin:10px auto 0;font-size:13.5px;line-height:1.5;color:var(--dim)}
.sp-rap-p:empty{display:none}
.sp-fin .ot-med{grid-template-columns:1fr;text-align:left;margin:0 0 4px}
.sp-fin .ot-r-t{text-align:left}
.sp-fin .ot-r-app{text-align:left}
.sp.sp-finie .sp-r,.sp.sp-finie .sp-info,.sp.sp-finie .sp-g .sp-cmd{display:none}
.sp[data-etat=fin]:not(.sp-finie) .sp-g .sp-cmd{min-height:52px}
.sp.sp-fs{position:fixed;inset:0;z-index:150;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:max(14px,env(safe-area-inset-top)) 14px max(14px,env(safe-area-inset-bottom));
 background:radial-gradient(70% 60% at 50% 45%,rgba(var(--sp-h),.16),rgba(6,6,16,0) 70%),#07060f;overflow:hidden}
.sp.sp-fs .sp-r,.sp.sp-fs .sp-fin{display:none!important}
.sp.sp-fs .sp-g{gap:12px;width:100%}
.sp.sp-fs .sp-scene{width:min(94vw,calc((100vh - 170px)*.913),calc((100dvh - 170px)*.913))}
.sp.sp-fs .sp-mot{font-size:clamp(32px,5vw,58px)}
.sp.sp-fs .sp-mot.sp-l{font-size:clamp(28px,4.2vw,48px)}
.sp.sp-fs .sp-compte{font-size:clamp(40px,6vw,70px)}
.sp.sp-fs .sp-pe{position:fixed;top:max(14px,env(safe-area-inset-top));right:14px;bottom:auto}
.sp.sp-fs.sp-calme .sp-cmd,.sp.sp-fs.sp-calme .sp-info,.sp.sp-fs.sp-calme .sp-pe{opacity:0;pointer-events:none}
.sp.sp-fs.sp-calme{cursor:none}
.sp.sp-fs .sp-cmd,.sp.sp-fs .sp-info,.sp.sp-fs .sp-pe{transition:opacity .6s}
html.sp-fs-on{overflow:hidden}
html.sp-fs-on .ot-card.ot-sphere{z-index:150}
.sp:fullscreen{width:100%;height:100%}
@media(max-width:820px){.sp{grid-template-columns:1fr;gap:22px}.sp-scene{width:min(86vw,340px)}.sp-fin{grid-column:1;grid-row:auto}}
@media(max-width:380px){.sp-rythmes label{font-size:13px}.sp-pas{padding-left:4px;padding-right:4px}.sp-pas div{gap:2px}.sp-pas button{width:38px;height:38px}.sp-pas output{min-width:44px}}
@media(prefers-reduced-motion:reduce){.sp.sp-fs .sp-cmd,.sp.sp-fs .sp-info,.sp.sp-fs .sp-pe{transition:none}}
"""
CSS = CSS.replace('@FEMME_PLACE@', 'left:%.3f%%;top:%.3f%%;width:%.3f%%' % FEMME_PLACE)   # la même fenêtre que la toile WebGL

# 12-12 : petite cloche dorée du bouton « Me le rappeler chaque jour » (la même que le minuteur)
CLOCHE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="sp-cloche-or" cx="34%" cy="30%" r="78%">'
          '<stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#e3b96a"/><stop offset="1" stop-color="#7d551c"/></radialGradient></defs>'
          '<circle cx="12" cy="2.9" r="1.2" fill="#e3b96a"/><path d="M12 3.6c-3.3 0-5.6 2.5-5.6 5.9v3.4c0 1.2-.5 2.3-1.4 3.1l-.6.5'
          'c-.4.4-.1 1.1.4 1.1h14.4c.5 0 .8-.7.4-1.1l-.6-.5c-.9-.8-1.4-1.9-1.4-3.1V9.5c0-3.4-2.3-5.9-5.6-5.9z" fill="url(#sp-cloche-or)"/>'
          '<path d="M9.5 18.5a2.5 2.5 0 0 0 5 0z" fill="#a7783a"/>'
          '<ellipse cx="9.5" cy="8.6" rx="1.3" ry="2.7" fill="#fff" opacity=".38" transform="rotate(18 9.5 8.6)"/></svg>')


def _coins(cls, d):
    """Coins dorés du bouton plein écran : métal (dégradé), arête claire, ombre portée par le CSS."""
    g = f'sp-pe-{cls}'
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs>'
            f'<linearGradient id="{g}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF4D6"/><stop offset=".45" stop-color="#E9CB8E"/>'
            f'<stop offset="1" stop-color="#A87F3F"/></linearGradient></defs>'
            f'<path d="{d}" fill="none" stroke="#5a3f16" stroke-opacity=".55" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="url(#{g})" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width=".7" stroke-linecap="round" stroke-linejoin="round" transform="translate(-.35 -.35)"/>'
            '</svg>')


PE = _coins('o', 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5') + _coins('q', 'M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5')


def img(c, k, titre):
    """Petite illustration de l'app (décor de l'option : cachée aux lecteurs d'écran, hors plan des images)."""
    f, t, alts = ICONES[k]
    b = f'/assets/outils/sphere/{f}'
    return (f'<img class="sp-ic" src="{b}-{t}.webp" srcset="{b}-{2 * t}.webp 2x" width="{t}" height="{t}" alt="{c.E(alts[c.lang])}" '
            f'title="{c.E(titre)}" loading="lazy" decoding="async" aria-hidden="true" data-nosm>')


def femme(c):
    """La femme dessinée par Edouard (sans sa bulle : le script la pose et l'anime). Image fixe tant que le script n'a pas
    pris le relais ; il reprend exactement le fichier choisi par le navigateur (aucun second téléchargement)."""
    nom, tailles = FEMME
    b = f'/assets/outils/sphere/{nom}'
    v = lambda w: ver_(c, f'{nom}-{w}.webp')
    return (f'<img class="sp-femme" src="{b}-{tailles[0][0]}.webp{v(tailles[0][0])}" srcset="' + ', '.join(f'{b}-{w}.webp{v(w)} {w}w' for w, _ in tailles)
            + f'" sizes="(max-width:820px) min({86 * FEMME_PLACE[2] / 100:.0f}vw,{340 * FEMME_PLACE[2] / 100:.0f}px), {410 * FEMME_PLACE[2] / 100:.0f}px" width="{tailles[0][0]}" height="{tailles[0][1]}" alt="{c.E(c.o["femme_alt"])}" decoding="async" fetchpriority="high">'
            + f'<link rel="preload" as="image" href="/assets/outils/sphere/{ATLAS}{ver_(c, ATLAS)}">')


def ver_(c, f):
    """« ?v=empreinte » d'un fichier de assets/outils/sphere/ (le cache ne garde jamais une ancienne image)."""
    import hashlib, os
    try:
        racine = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return '?v=' + hashlib.md5(open(os.path.join(racine, 'assets', 'outils', 'sphere', f), 'rb').read()).hexdigest()[:8]
    except OSError:
        return ''


def code(s):
    """« 4-7-8 » : les temps non nuls d'un rythme."""
    return '-'.join(str(x) for x in s if x)


def temps_vitesse(s, v):
    """Secondes d'un temps à la vitesse v, arrondies à la demi-seconde (0 reste 0) : comme l'exercice guidé."""
    return int(s * dict(VITESSES)[v] * 2 + 0.5) / 2


def nb(x, lang):
    """« 8,5 » : des secondes écrites dans la langue (5.0 → « 5 »)."""
    return f'{x:g}'.replace('.', '.' if lang == 'en' else ',')


def detail(o, s, v, lang):
    """« Inspire 5 s · Expire 7 s » : les temps d'un rythme prêt à la vitesse v (le script le réécrit à chaque choix)."""
    return ' · '.join(o['phases'][TEMPS[i]] + '\u00a0' + nb(temps_vitesse(x, v), lang) + '\u00a0s' for i, x in enumerate(s) if x)


def lu(o, s):
    """« inspire 4 secondes, expire 6 secondes » : le rythme tel qu'un lecteur d'écran le dit."""
    return ', '.join(f'{o["phases"][TEMPS[i]].lower()} {x} {o["secondes"]}' for i, x in enumerate(s) if x)


def widget(c):
    o, E = c.o, c.E
    d0 = DEFAUT
    rythmes = ''.join(
        f'<input type="radio" name="sp-rythme" id="sp-r-{k}" value="{k}"' + (' checked' if k == d0['rythme'] else '')
        + f' aria-label="{E(o["rythmes"][k] + (" : " if c.lang == "fr" else ": ") + lu(o, s))}"><label for="sp-r-{k}">{img(c, k, o["rythmes"][k])}<b>{E(o["rythmes"][k])}</b>'
        + f'<small aria-hidden="true">{code(s)}</small></label>' for k, s in RYTHMES)
    rythmes += (f'<input type="radio" name="sp-rythme" id="sp-r-libre" value="libre"><label for="sp-r-libre">{img(c, "libre", o["rythmes"]["libre"])}<b>{E(o["rythmes"]["libre"])}</b>'
                f'<small aria-hidden="true">{E(o["a_toi"])}</small></label>')
    # 25-12 : un temps = son nom, sa précision (« par le nez », « poumons pleins »), puis − secondes + ; une apnée à 0 s'écrit « sans »
    temps = lambda t: o['phases_libre'][t][0] if t in ('inspire', 'expire') else ', '.join(o['phases_libre'][t])
    pas = ''.join(
        f'<div class="sp-pas{"" if LIBRE[i] else " sans"}" data-i="{i}" data-n="{E(temps(t))}"><span id="sp-pl-{i}">{E(o["phases_libre"][t][0])}<small>{E(o["phases_libre"][t][1])}</small></span><div>'
        f'<button type="button" class="sp-m" aria-label="{E(o["moins"].replace("{t}", temps(t)))}">−</button>'
        f'<output aria-labelledby="sp-pl-{i}" aria-live="off">{f"{LIBRE[i]}{chr(160)}s" if LIBRE[i] else E(o["sans"])}</output>'
        f'<button type="button" class="sp-p" aria-label="{E(o["plus"].replace("{t}", temps(t)))}">+</button></div></div>'
        for i, t in enumerate(TEMPS))
    radios = lambda nom, vals, sel, txt: ''.join(
        f'<input type="radio" name="sp-{nom}" id="sp-{nom}-{v}" value="{v}"' + (' checked' if v == sel else '')
        + f'><label for="sp-{nom}-{v}">{txt(v)}</label>' for v in vals)
    themes = ''.join(
        f'<input type="radio" name="sp-theme" id="sp-theme-{k}" value="{k}"' + (' checked' if k == d0['theme'] else '')
        + f'><label for="sp-theme-{k}"><i class="sp-pt" aria-hidden="true" style="--a:{",".join(map(str, v[0]))};--b:{",".join(map(str, v[1]))};--c:{",".join(map(str, v[2]))}"></i>'
        + f'{E(o["themes"][k])}</label>' for k, v in THEMES.items())
    meds = ''.join(f'<div class="sp-med" data-i="{k}" hidden><p class="ot-r-t">{E(o["fin_seances"])}</p>{c.seances(ids, o.get("pourquoi_fin", {}))}</div>'
                   for k, ids in SEANCES.items())
    return (
        f'<div class="sp" data-etat="repos" data-theme="{d0["theme"]}">'
        '<div class="sp-g">'
        f'<div class="sp-scene"><canvas class="sp-cv" aria-hidden="true"></canvas>{femme(c)}<canvas class="sp-gl" aria-hidden="true"></canvas>'
        f'<div class="sp-centre" aria-hidden="true"><span class="sp-mot">{E(o["repos"])}</span><span class="sp-compte"></span></div>'
        f'<button type="button" class="sp-pe" aria-pressed="false" aria-label="{E(o["plein"])}" title="{E(o["plein"])}">{PE}</button></div>'
        f'<p class="sp-info" aria-hidden="true"><span class="sp-i1"></span><span class="sp-i2"></span></p>'
        f'<div class="sp-cmd"><button type="button" class="ot-btn sp-go">{E(o["commencer"])}</button>'
        f'<button type="button" class="ot-btn2 sp-stop" hidden>{E(o["arreter"])}</button></div>'
        '<span class="ot-sr sp-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>'
        '<div class="sp-r">'
        f'<fieldset class="sp-f-rythme"><legend class="ot-k">{E(o["rythme"])}</legend><div class="sp-rythmes" role="radiogroup">{rythmes}</div>'
        f'<div class="sp-libre" hidden>{pas}</div><p class="sp-v-detail sp-cycle" hidden></p><p class="sp-v-detail sp-apnee" hidden>{E(o["apnee"])}</p></fieldset>'
        f'<fieldset class="sp-f-vitesse"><legend class="ot-k">{E(o["vitesse"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('vitesse', [v for v, _ in VITESSES], d0['vitesse'], lambda v: E(o['vitesses'][v])) + '</div>'
        f'<p class="sp-v-detail">{E(detail(o, dict(RYTHMES)[d0["rythme"]], d0["vitesse"], c.lang))}</p></fieldset>'
        f'<fieldset class="sp-f-duree"><legend class="ot-k">{E(o["duree"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('duree', DUREES, d0['duree'], lambda v: E(o['sans_fin']) if v == 0 else f'{v} {E(o["min"])}') + '</div></fieldset>'
        f'<fieldset class="sp-f-guide"><legend class="ot-k">{E(o["guide"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('guide', GUIDES, d0['guide'], lambda v: img(c, v, o['guides'][v]) + E(o['guides'][v])) + '</div></fieldset>'
        f'<fieldset class="sp-f-yeux"><legend class="ot-k">{E(o["yeux"])}</legend>'
        f'<label class="sp-yx"><input type="checkbox" class="sp-yeux"><span>{E(o["yeux_l"])}</span></label></fieldset>'
        f'<fieldset class="sp-f-ambiance"><legend class="ot-k">{E(o["ambiance"])}</legend><div class="ot-seg" role="radiogroup">'
        + radios('ambiance', AMBIANCES, d0['ambiance'], lambda v: E(o['ambiances'][v])) + '</div></fieldset>'
        f'<fieldset class="sp-f-theme"><legend class="ot-k">{E(o["theme"])}</legend><div class="ot-seg sp-themes" role="radiogroup">{themes}</div></fieldset>'
        '</div>'
        f'<div class="sp-fin" tabindex="-1" hidden><p class="ot-k">{E(o["fin_k"])}</p><p class="ot-h sp-fin-t"></p>'
        '<ul class="sp-stats"><li class="sp-s1"></li><li class="sp-s2"></li><li class="sp-s3"></li><li class="sp-s4" hidden></li></ul>'
        f'<p class="ot-p">{E(o["fin_p"])}</p><div class="sp-cmd"><button type="button" class="ot-btn2 sp-encore">{E(o["encore"])}</button>'
        f'<button type="button" class="ot-btn2" data-ot-partage data-texte="{E(o["partage"])}">{E(c.cm["partager"])}</button>'
        f'<button type="button" class="ot-btn2 sp-rap">{CLOCHE}{E(o["rappel"])}</button></div>'
        '<p class="sp-rap-p" aria-live="polite"></p>'
        + meds + c.bloc_app(o['fin_app'], 'fin') + '</div></div>')


def donnees(c):
    o = c.o
    return {'sphere': {'rythmes': {k: s for k, s in RYTHMES}, 'libre': LIBRE, 'bornes': BORNES, 'temps': TEMPS, 'durees': DUREES,
                       'guides': GUIDES, 'themes': THEMES, 'defaut': DEFAUT, 'intention': INTENTION,
                       'ambiances': {k: [f'/assets/outils/sons/{k}.mp3', round(GAIN_AMB * 10 ** (NIV_AMB[k] / 20), 3)] for k in AMBIANCES[1:]},
                       'femme': {'atlas': f'/assets/outils/sphere/{ATLAS}{ver_(c, ATLAS)}', 'geo': GEO, 'vue': VUE},
                       'codes': {code(s).replace('-', ''): k for k, s in RYTHMES},
                       'vitesses': {'ordre': [v for v, _ in VITESSES],
                                    'rythmes': {v: {k: [temps_vitesse(x, v) for x in s] for k, s in RYTHMES} for v, _ in VITESSES}},
                       'decimale': '.' if c.lang == 'en' else ','},
            't': dict({k: o[k] for k in ('repos', 'commencer', 'reprendre', 'pauser', 'en_pause', 'reste', 'ecoule', 'resp1', 'respn',
                                          'fin_t1', 'fin_tn', 'stats_min', 'stats_ici', 'stats_rythme', 'plein', 'quitter', 'secondes',
                                          'dire_debut', 'dire_fin', 'dire_pause', 'pop', 'stats_suite', 'rappel_titre',
                                          'rappel_desc', 'rappel_fichier', 'rappel_ok', 'sans', 'cycle1', 'cyclen')},
                      phases=o['phases'], rythmes=o['rythmes'])}
