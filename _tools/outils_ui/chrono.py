# -*- coding: utf-8 -*-
"""Chronomètre en ligne (11-12-2026) : un chronomètre pour méditer en silence, sans guide, et pour tout le reste.
Grands chiffres (Cormorant), centièmes discrets, anneau qui fait un tour par minute (l'arc se dessine une minute et s'efface
la suivante), tours avec écarts, plein écran (API Fullscreen, ou plein écran de la page sur iPhone), cloche facultative
toutes les N minutes (bol ou gong du dépôt, assets/outils/gongs/, programmée sur l'horloge audio), raccourcis clavier,
écran gardé allumé, temps dans le titre de l'onglet, journal de méditation local (aucun compte, rien n'est envoyé).
À la fin d'une séance : un résumé, des séances guidées et l'encadré de l'app.
Habillage (11-12-2026) : boîtier de laiton poli au bord moleté et cadran bleu nuit soleillé (images peintes
assets/outils/chrono/cadran-laiton-soleille-*.webp), chiffres et graduations dorés, verre bombé, aiguille fine qui suit
la perle, boutons-poussoirs de laiton, icônes du bol et du gong (les mêmes que dans l'app).
Script : assets/outils/chrono.js. Textes : _tools/outils/chrono_<langue>.json (clé « outil »).

12-12-2026 (demande d'Edouard : « réfléchis à comment améliorer », de vraies aides, rien de gadget) :
- fond sonore facultatif sous le silence (pluie, rivière, feu de bois, bols de cristal, nappe 432 Hz : boucles CC0 ou
  d'Edouard, aucun crédit obligatoire), volume réglable, niveaux égalisés comme dans l'outil des sons (NIV) ; il se tait à la
  pause et s'éteint en fondu à la fin ;
- cloche au départ (facultative) : le son choisi marque le début de la séance ;
- écran apaisé en plein écran : pendant la séance, après quelques secondes sans geste, boutons et graduations s'effacent et
  le cadran baisse sa lumière (pratique dans le noir) ; un toucher, la souris ou une touche les ramènent ;
- journal : série de jours d'affilée et total depuis le début ;
- téléphone : le choix de la cloche passe sur deux rangées (3 + 2) sous 420 px, plus aucun libellé serré."""
import math

SEANCES_THEME = ['learningBasics', 'worldMeditations']   # 18-12 : le silence et l’attention (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'chrono']
CLOCHES = [0, 1, 5, 10, 15, 20]    # 20 : 18-12. Une cloche toutes les N minutes (0 : aucune)
SONS = ['bol', 'gong']             # assets/outils/gongs/<nom>.mp3
FONDS = ['aucun', 'pluie', 'riviere', 'feu', 'bols', 'f432']   # assets/outils/sons/<nom>.mp3 (CC0, f432 d'Edouard)
# Niveaux des boucles (dB) : les mêmes que l'outil des sons (sons.py, NIV : -18 LUFS à plein volume, feu -20 LUFS)
NIV = {'pluie': 0.1, 'riviere': -1.0, 'feu': 8.2, 'bols': -0.1, 'f432': 1.0}
VOL = 50                           # volume du fond sonore au départ (0 à 100)
SILENCE = ('plume-sur-galet', {    # image de l'app pour « Silence » (copie de assets/outils/bodyscan/)
    'fr': ('Plume blanche posée sur un galet', 'Silence, sans fond sonore'),
    'en': ('White feather resting on a pebble', 'Silence, no background sound'),
    'es': ('Pluma blanca sobre un guijarro', 'Silencio, sin sonido de fondo')})
SEANCES_COURT = ['learnFirstSilence', 'appren08']   # après une séance de moins de 10 min
SEANCES_LONG = ['appren05', 'tradi02']              # après une séance plus longue
IMG = '/assets/outils/chrono/'
CADRAN = IMG + 'cadran-laiton-soleille-'
ICONES_SON = {                     # (fichier, {langue: (alt, title)}) : images de l'app, 28 px (et 56 px pour les écrans denses)
    'bol': ('bol-chantant-bronze', {
        'fr': ('Bol chantant de bronze ciselé posé sur un coussin rouge, avec son maillet', 'Bol chantant de bronze'),
        'en': ('Engraved bronze singing bowl on a red cushion, with its mallet', 'Bronze singing bowl'),
        'es': ('Cuenco cantor de bronce cincelado sobre un cojín rojo, con su mazo', 'Cuenco cantor de bronce')}),
    'gong': ('gong-sur-portique', {
        'fr': ('Gong de bronze suspendu à un portique de bois sculpté', 'Gong de bronze'),
        'en': ('Bronze gong hanging from a carved wooden stand', 'Bronze gong'),
        'es': ('Gong de bronce colgado de un soporte de madera tallada', 'Gong de bronce')}),
}

# Plein écran : mêmes règles pour :fullscreen, :-webkit-full-screen et le repli .ch-plein (iPhone) ; une liste de
# sélecteurs avec un pseudo-classe inconnu serait ignorée en entier, d'où trois copies.
_PLEIN = """
.ch-g§{width:100%;max-width:none;height:100%;margin:0;border:0;border-radius:0;align-content:center;gap:clamp(16px,3vh,30px);overflow:auto;
 padding:max(24px,env(safe-area-inset-top)) 24px max(24px,env(safe-area-inset-bottom));
 background:radial-gradient(58% 52% at 50% 40%,rgba(200,180,140,.17),rgba(9,8,18,0) 72%),radial-gradient(40% 40% at 12% 8%,rgba(122,96,180,.14),rgba(9,8,18,0) 70%),#0b0a16}
.ch-g§ .ch-cadran{width:min(78vmin,640px);background-image:-webkit-image-set(url(/assets/outils/chrono/cadran-laiton-soleille-760.webp) 1x,url(/assets/outils/chrono/cadran-laiton-soleille-1140.webp) 2x);background-image:image-set(url(/assets/outils/chrono/cadran-laiton-soleille-760.webp) 1x,url(/assets/outils/chrono/cadran-laiton-soleille-1140.webp) 2x)}
.ch-g§ .ch-temps{font-size:clamp(60px,12.5vmin,148px)}
.ch-g§ .ch-cs{font-size:.4em}
.ch-g§ .ch-etat{font-size:clamp(11.5px,1.7vmin,15px)}
.ch-g§ .ch-sous{font-size:clamp(13px,2vmin,17px)}
.ch-g§ .ch-tours{max-height:24vh}
.ch-g§ .ch-pl{top:max(16px,env(safe-area-inset-top));right:16px}
.ch-g§.ch-calme{cursor:none}
.ch-g§.ch-calme .ch-cmd,.ch-g§.ch-calme .ch-pl,.ch-g§.ch-calme .ch-tours,.ch-g§.ch-calme .ch-clav{opacity:0;pointer-events:none}
.ch-g§.ch-calme .ch-cadran{opacity:.34}
.ch-g§.ch-calme .ch-calme-t{opacity:.5}
.ch-g§.ch-eveil .ch-cmd,.ch-g§.ch-eveil .ch-pl{pointer-events:none}
"""
CSS_PLEIN = ''.join(_PLEIN.replace('§', s) for s in (':fullscreen', ':-webkit-full-screen', '.ch-plein'))

CSS = """
.ch{display:grid;grid-template-columns:minmax(0,1.32fr) minmax(0,1fr);grid-template-areas:"g r" "f r";gap:22px 26px;align-items:start}
.ch-g{grid-area:g;position:relative;display:grid;justify-items:center;gap:18px;padding:26px 18px 18px;border-radius:26px;
 border:1px solid rgba(var(--acc-rgb),.3);background:radial-gradient(64% 56% at 50% 36%,rgba(var(--acc-rgb),.14),rgba(255,255,255,0) 72%),linear-gradient(180deg,rgba(255,255,255,.03),rgba(255,255,255,.008))}
.ch-g.ch-plein{position:fixed;inset:0;z-index:2147483000}
.ch-pl{position:absolute;top:12px;right:12px;z-index:2;display:grid;place-items:center;width:44px;height:44px;border-radius:50%;cursor:pointer;
 border:0;color:#EBCB8B;background:radial-gradient(circle at 50% 36%,#2a2946,#11101f 74%);
 box-shadow:0 0 0 1.5px #7d5b25,0 0 0 2.5px #d9b46a,0 0 0 3.5px #5a3c12,inset 0 -3px 6px rgba(0,0,0,.55),0 8px 16px -8px rgba(0,0,0,.8);
 transition:color .15s,box-shadow .15s}
.ch-pl:hover{color:#fff3d2;box-shadow:0 0 0 1.5px #9a7433,0 0 0 2.5px #f3d495,0 0 0 3.5px #6b4b1c,inset 0 -3px 6px rgba(0,0,0,.55),0 0 16px rgba(243,206,140,.35)}
.ch-pl svg{filter:drop-shadow(0 1px 0 rgba(0,0,0,.7))}
.ch-pl svg{width:18px;height:18px}
.ch-pl .so,.ch[data-plein="1"] .ch-pl .en{display:none}.ch[data-plein="1"] .ch-pl .so{display:block}
.ch-cadran{position:relative;width:min(100%,370px);aspect-ratio:1;border-radius:50%;
 background:url(/assets/outils/chrono/cadran-laiton-soleille-380.webp) center/100% 100% no-repeat;
 background-image:-webkit-image-set(url(/assets/outils/chrono/cadran-laiton-soleille-380.webp) 1x,url(/assets/outils/chrono/cadran-laiton-soleille-760.webp) 2x);
 background-image:image-set(url(/assets/outils/chrono/cadran-laiton-soleille-380.webp) 1x,url(/assets/outils/chrono/cadran-laiton-soleille-760.webp) 2x);
 box-shadow:0 28px 60px -22px rgba(0,0,0,.9),0 10px 22px -12px rgba(0,0,0,.7)}
.ch-cadran::after{content:"";position:absolute;inset:7.4%;border-radius:50%;pointer-events:none;
 background:radial-gradient(78% 52% at 31% 9%,rgba(255,255,255,.15),rgba(255,255,255,.035) 56%,rgba(255,255,255,0) 72%),
 radial-gradient(56% 34% at 70% 97%,rgba(170,190,255,.08),rgba(170,190,255,0) 72%);
 box-shadow:inset 0 0 16px 3px rgba(0,0,0,.5),inset 0 1px 1px rgba(255,255,255,.12)}
.ch-scene{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.ch-fond{fill:none;stroke:rgba(9,8,20,.86);stroke-width:4.5}
.ch-voile{fill:url(#ch-voile)}
.ch-gr,.ch-num{filter:drop-shadow(0 .5px .4px rgba(0,0,0,.75))}
.ch-gr line{stroke:rgba(250,236,205,.46);stroke-width:.65;stroke-linecap:round}
.ch-gr line.m{stroke:#EBCB8B;stroke-width:1.5}
.ch-num text{font:600 7.6px 'Cormorant Garamond',Georgia,serif;fill:#E6C483;text-anchor:middle;dominant-baseline:central;letter-spacing:.02em}
.ch-arc{fill:none;stroke:url(#ch-or);stroke-width:4.2;stroke-linecap:round;filter:drop-shadow(0 0 2.5px rgba(255,214,140,.55))}
.ch-aig{fill:url(#ch-aig);stroke:rgba(10,6,2,.5);stroke-width:.28}
.ch-perle .h{fill:url(#ch-lueur)}.ch-perle .c{fill:url(#ch-bille);stroke:rgba(60,38,10,.55);stroke-width:.35}
.ch[data-etat="repos"] .ch-perle{opacity:.5}
.ch[data-etat="cours"] .ch-perle .h{animation:ch-pouls 2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes ch-pouls{0%,100%{transform:scale(.85);opacity:.7}50%{transform:scale(1.25);opacity:1}}
.ch-centre{position:absolute;inset:0;display:grid;place-content:center;justify-items:center;gap:6px;text-align:center;pointer-events:none}
.ch-etat{margin:0;font:600 11.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.24em;text-transform:uppercase;color:rgb(var(--acc-rgb))}
.ch[data-etat="pause"] .ch-etat{color:var(--muted)}
.ch-temps{margin:0;font:600 clamp(52px,7.4vw,78px)/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;white-space:nowrap;
 font-variant-numeric:lining-nums tabular-nums;font-feature-settings:"lnum","tnum";text-shadow:0 0 34px rgba(243,217,164,.18)}
.ch.ch-h .ch-temps{font-size:clamp(42px,5.8vw,62px)}
.ch-cs{margin-left:.04em;font-size:.42em;color:var(--muted)}
.ch-sous{margin:4px 0 0;font:500 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);font-variant-numeric:tabular-nums}
.ch-cmd{display:flex;align-items:flex-start;justify-content:center;gap:clamp(16px,4.6vw,38px)}
.ch-b{display:grid;justify-items:center;gap:6px;min-width:68px;padding:0;border:0;background:none;color:var(--muted);cursor:pointer;
 font:500 13.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;-webkit-tap-highlight-color:transparent}
.ch-bw{display:grid;place-items:center;height:78px}
.ch-bi{display:grid;place-items:center;width:58px;height:58px;border-radius:50%;border:0;color:#EBCB8B;
 background:radial-gradient(circle at 50% 34%,#2c2b4a,#121121 74%);
 box-shadow:0 0 0 2px #7d5b25,0 0 0 3.2px #e2bd74,0 0 0 4.6px #5a3c12,inset 0 2px 3px rgba(255,255,255,.07),inset 0 -4px 8px rgba(0,0,0,.6),0 12px 20px -10px rgba(0,0,0,.85);
 transition:box-shadow .15s,transform .15s}
.ch-bi svg{filter:drop-shadow(0 1px 0 rgba(0,0,0,.65))}
.ch-b:hover .ch-bi{box-shadow:0 0 0 2px #9a7433,0 0 0 3.2px #f6d89c,0 0 0 4.6px #6b4b1c,inset 0 2px 3px rgba(255,255,255,.09),inset 0 -4px 8px rgba(0,0,0,.6),0 0 18px rgba(243,206,140,.3)}
.ch-b:active .ch-bi{transform:scale(.96)}
.ch-b svg{width:22px;height:22px}
.ch-b[disabled]{opacity:.4;cursor:default}.ch-b[disabled] .ch-bi{transform:none;box-shadow:0 0 0 2px #5e4520,0 0 0 3.2px #9c8150,0 0 0 4.6px #3d2a0e,inset 0 -4px 8px rgba(0,0,0,.6)}
@media(max-width:349px){.ch-cmd{gap:8px}.ch-b{min-width:60px;font-size:12.5px}}   /* « Terminer » entier, même avec le texte agrandi */
.ch-go{color:#fff7e8}
.ch-go .ch-bi{width:78px;height:78px;border:0;color:#2a1906;
 background:radial-gradient(circle at 36% 27%,#fff7dc 0,#f5d792 15%,#d6a958 38%,#a6782f 66%,#6e4a16 100%);
 box-shadow:inset 0 2px 2px rgba(255,250,228,.75),inset 0 -7px 12px rgba(70,40,8,.55),0 0 0 2px #5a3c12,0 0 0 3.6px #e2bd74,0 0 0 5px #4a3110,0 18px 36px -14px rgba(212,175,106,.85)}
.ch-go:hover .ch-bi{background:radial-gradient(circle at 36% 27%,#fffbea 0,#f9e0a6 16%,#ddb466 40%,#ad8035 67%,#74501a 100%);
 box-shadow:inset 0 2px 2px rgba(255,250,228,.8),inset 0 -7px 12px rgba(70,40,8,.5),0 0 0 2px #5a3c12,0 0 0 3.6px #f3d495,0 0 0 5px #4a3110,0 0 26px rgba(243,206,140,.45)}
.ch-go svg{width:30px;height:30px;filter:drop-shadow(0 1px 0 rgba(255,244,210,.55))}
.ch-go .pa,.ch[data-etat="cours"] .ch-go .pl{display:none}.ch[data-etat="cours"] .ch-go .pa{display:block}
.ch-gauche .z,.ch[data-etat="pause"] .ch-gauche .t{display:none}.ch[data-etat="pause"] .ch-gauche .z{display:block}
.ch-tours{width:100%;max-width:460px;max-height:252px;overflow:auto;overscroll-behavior:contain;border-top:1px solid rgba(255,255,255,.08)}
.ch-tours table{width:100%;border-collapse:collapse;font:500 14.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;font-variant-numeric:tabular-nums}
.ch-tours th,.ch-tours td{padding:9px 8px;text-align:right;border-bottom:1px solid rgba(255,255,255,.06);white-space:nowrap}
.ch-tours thead th{position:sticky;top:0;background:#14121f;font-size:11px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}
.ch-tours tbody th{text-align:left;font-weight:500;color:var(--muted)}
.ch-tours td{color:#fff7e8}
.ch-tours td+td{color:var(--muted)}
.ch-tours small{display:inline-block;min-width:4.4em;margin-left:8px;font-size:12px;text-align:right}
.ch-tours small.moins{color:#a9dcc6}.ch-tours small.plus{color:#e6b4a2}
.ch-tours em{display:inline-block;margin-right:8px;padding:2px 8px;border-radius:99px;font:600 10.5px/1.5 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.04em;font-style:normal}
.ch-rapide em{color:#cdeedd;background:rgba(120,200,170,.14)}.ch-lent em{color:#f3d2c4;background:rgba(230,150,120,.13)}
.ch-clav{margin:0;font-size:12.5px;color:var(--dim);text-align:center}
.ch-clav kbd{display:inline-block;min-width:20px;margin:0 3px;padding:1px 6px;border-radius:6px;border:1px solid rgba(255,255,255,.2);font:600 11px/1.5 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);text-align:center}
@media(hover:none){.ch-clav{display:none}}
.ch-r{grid-area:r;display:grid;gap:18px}
.ch-bloc{display:grid;gap:15px;padding:18px 18px 16px;border-radius:22px;border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.025)}
.ch-bloc fieldset{min-width:0;margin:0;padding:0;border:0}
.ch-bloc fieldset[disabled]{opacity:.42}
.ch-bloc legend{margin:0 0 9px;padding:0}
.ch-r .ot-seg label{min-height:40px;padding:0 14px;font-size:14px}
.ch-clf .ot-seg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}
@media(min-width:561px) and (max-width:880px),(min-width:1200px){.ch-clf .ot-seg{grid-template-columns:repeat(6,minmax(0,1fr))}}
.ch-clf .ot-seg label{padding:0 4px;white-space:nowrap}
.ch-sonf .ot-seg label{gap:8px;padding-left:7px}
.ch-sonf label img{width:28px;height:28px;margin:0;border:0;border-radius:50%;flex:none;object-fit:cover;filter:drop-shadow(0 1px 2px rgba(0,0,0,.55))}
.ch-r .ot-switch{justify-self:start;margin:-4px 0 -6px;text-align:left}
.ch-r .ot-switch+.ot-switch{margin-top:-10px}
.ch-ambf .ot-seg label{gap:8px;padding-left:7px}
.ch-ambf label img{width:28px;height:28px;margin:0;border:0;border-radius:50%;flex:none;object-fit:cover;filter:drop-shadow(0 1px 2px rgba(0,0,0,.55))}
.ch-vol{display:flex;align-items:center;gap:12px;margin-top:12px;font-size:13.5px;color:var(--muted)}
.ch-vol .ot-range{flex:1;max-width:240px}
.ch-js{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:2px 0 0}.ch-js.un{grid-template-columns:minmax(0,1fr)}
.ch-js p{display:grid;align-content:start;gap:3px;margin:0;padding:11px 13px 10px;border-radius:15px;border:1px solid rgba(212,175,106,.24);
 background:linear-gradient(160deg,rgba(212,175,106,.1),rgba(255,255,255,.01) 70%)}
.ch-js b{font:600 clamp(19px,5.4vw,27px)/1.1 'Cormorant Garamond',Georgia,serif;color:#F3D9A4;font-variant-numeric:lining-nums tabular-nums}
.ch-js span{font-size:12.5px;line-height:1.35;color:var(--muted)}
.ch-calme-t{position:absolute;left:0;right:0;bottom:max(22px,env(safe-area-inset-bottom));margin:0;padding:0 24px;text-align:center;pointer-events:none;
 font:500 13.5px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.02em;color:var(--muted);opacity:0;transition:opacity 1.6s ease}
.ch-g .ch-cmd,.ch-g .ch-pl,.ch-g .ch-tours,.ch-g .ch-clav,.ch-g .ch-cadran{transition:opacity 1.4s ease}
.ch-j .ot-k{margin:0}
.ch-jt{margin:-6px 0 0;font:600 23px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.ch-jb{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px;height:96px;margin:0;padding:0;list-style:none}
.ch-jb li{display:grid;grid-template-rows:minmax(0,1fr) auto;justify-items:center;gap:7px;min-height:0}
.ch-jb .b{align-self:end;width:100%;max-width:24px;height:var(--h);min-height:4px;border-radius:7px 7px 3px 3px;
 background:linear-gradient(180deg,#F3D9A4,rgba(184,147,79,.5));opacity:.82}
.ch-jb li.vide .b{height:4px;background:rgba(255,255,255,.09);opacity:1}
.ch-jb li.auj .b{opacity:1;box-shadow:0 0 16px rgba(243,217,164,.45)}
.ch-jb .l{font:600 11px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.06em;color:var(--dim);text-transform:uppercase}
.ch-jb li.auj .l{color:#F3D9A4}
.ch-jvide{margin:0;font-size:14.5px;color:var(--muted)}
.ch-jl{display:grid;margin:0;padding:0;list-style:none}
.ch-jl li{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;gap:10px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.06);font-size:14px;color:var(--muted)}
.ch-jl li:last-child{border-bottom:0}
.ch-jl b{font-weight:600;color:#fff7e8;font-variant-numeric:tabular-nums}
.ch-jx{display:grid;place-items:center;width:34px;height:34px;border:0;border-radius:50%;background:none;color:var(--dim);cursor:pointer}
.ch-jx:hover{color:#fff7e8;background:rgba(255,255,255,.07)}
.ch-jx svg{width:14px;height:14px}
.ch-ja{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px 14px}
.ch-ja:empty{display:none}
.ch-lien{padding:6px 0;border:0;background:none;font:inherit;font-size:14px;color:var(--gold);cursor:pointer;text-decoration:underline;text-underline-offset:3px;text-decoration-color:rgba(212,175,106,.45)}
.ch-lien:hover{color:#F3D9A4}
.ch-jconf{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;padding:12px 14px;border-radius:14px;border:1px solid rgba(231,150,125,.32);background:rgba(231,130,105,.08)}
.ch-jconf p{flex:1 1 100%;margin:0;font-size:14.5px;color:#fff7e8}
.ch-jconf .ot-btn2{min-height:40px;padding:0 16px;font-size:14px}
.ch-prive{margin:0;font-size:13px;line-height:1.45;color:var(--dim)}
.ch-fin{grid-area:f;display:grid;gap:13px;padding:22px clamp(18px,3vw,26px);border-radius:24px;outline:none;
 border:1px solid rgba(212,175,106,.48);background:linear-gradient(155deg,rgba(212,175,106,.13),rgba(255,255,255,.02) 62%)}
.ch-fin .ot-k{margin:0}
.ch-fin-d{margin:0;font:600 clamp(36px,5vw,48px)/1.05 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.ch-fin-c{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.ch-fin-c li{padding:5px 12px;border-radius:99px;border:1px solid rgba(255,255,255,.15);font-size:13.5px;color:var(--muted)}
.ch-fin-c li.ok{border-color:rgba(150,210,185,.5);color:#cdeedd}
.ch-fin-t{margin:0;font-size:16.5px;color:#fff7e8}
.ch-fin-a{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px}
.ch-fin-a .ot-btn,.ch-fin-a .ot-btn2{min-height:46px}
.ch-fin .ot-r-t{margin:6px 0 0}
@media(max-width:880px){.ch{grid-template-columns:minmax(0,1fr);grid-template-areas:"g" "f" "r"}}
@media(max-width:560px){.ch{gap:16px}.ch-g{padding:20px 10px 14px;border-radius:22px;gap:14px}.ch-cadran{width:min(100%,318px)}
 .ch-temps{font-size:clamp(46px,14vw,58px)}.ch.ch-h .ch-temps{font-size:clamp(36px,11vw,46px)}
 .ch-bi{width:52px;height:52px}.ch-go .ch-bi{width:70px;height:70px}.ch-bw{height:72px}.ch-b{min-width:62px}
 .ch-bloc{padding:16px 14px 14px}.ch-tours th,.ch-tours td{padding:8px 5px}}
@media(prefers-reduced-motion:reduce){.ch[data-etat="cours"] .ch-cs{visibility:hidden}.ch[data-etat="cours"] .ch-perle .h{animation:none}
 .ch-g .ch-cmd,.ch-g .ch-pl,.ch-g .ch-tours,.ch-g .ch-clav,.ch-g .ch-cadran,.ch-calme-t{transition:none}}
""" + CSS_PLEIN

_SVG = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"'
PLAY = '<svg class="pl" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5.2v13.6a1 1 0 0 0 1.5.86l11-6.8a1 1 0 0 0 0-1.72l-11-6.8A1 1 0 0 0 8 5.2z" fill="currentColor"/></svg>'
PAUSE = '<svg class="pa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="6.5" y="5" width="4" height="14" rx="1.3" fill="currentColor"/><rect x="13.5" y="5" width="4" height="14" rx="1.3" fill="currentColor"/></svg>'
I_TOUR = (f'<svg class="t" {_SVG}><path d="M6 21V4" stroke="url(#ch-ic)"/>'
          '<path d="M6 4.6c3.1-1.7 5.9 1.7 9 0 1.2-.66 2.3-.86 3.4-.6v8.4c-1.1-.26-2.2-.06-3.4.6-3.1 1.7-5.9-1.7-9 0" fill="url(#ch-ic)" fill-opacity=".3" stroke="url(#ch-ic)"/></svg>')
I_ZERO = f'<svg class="z" {_SVG}><path d="M4.6 12a7.4 7.4 0 1 0 2.2-5.25" stroke="url(#ch-ic)"/><path d="M4.6 4.4v4.2h4.2" stroke="url(#ch-ic)"/></svg>'
I_STOP = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="6.6" y="6.6" width="10.8" height="10.8" rx="2.4" fill="url(#ch-ic)" '
          'stroke="#3a2608" stroke-width=".6"/><path d="M8.4 9.2c.2-.6.6-.9 1.2-.95h4.2" fill="none" stroke="#fff4d6" stroke-opacity=".6" stroke-width=".9" stroke-linecap="round"/></svg>')
I_PLEIN = f'<svg class="en" {_SVG}><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>'
I_SORT = f'<svg class="so" {_SVG}><path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/></svg>'


def scene():
    """Le cadran : piste, 60 graduations (une sur cinq plus marquée), chiffres des secondes, arc doré (un tour par minute),
    aiguille fine et perle (le groupe .ch-perle tourne avec la minute)."""
    gr = []
    for i in range(60):
        a = math.radians(i * 6)
        r1, r2 = (76.5, 84) if i % 5 == 0 else (80, 84)
        x1, y1 = 100 + r1 * math.sin(a), 100 - r1 * math.cos(a)
        x2, y2 = 100 + r2 * math.sin(a), 100 - r2 * math.cos(a)
        gr.append(f'<line{" class=" + chr(34) + "m" + chr(34) if i % 5 == 0 else ""} x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}"/>')
    num = ''.join(f'<text x="{100 + 68.6 * math.sin(math.radians(i * 30)):.2f}" y="{100 - 68.6 * math.cos(math.radians(i * 30)):.2f}">{i * 5 or 60}</text>'
                  for i in range(12))
    return ('<svg class="ch-scene" viewBox="0 0 200 200" aria-hidden="true" focusable="false"><defs>'
            '<linearGradient id="ch-or" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0C8"/>'
            '<stop offset=".5" stop-color="#EBC983"/><stop offset="1" stop-color="#A97E3A"/></linearGradient>'
            '<linearGradient id="ch-ic" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF1CC"/>'
            '<stop offset=".55" stop-color="#E6C27C"/><stop offset="1" stop-color="#B08441"/></linearGradient>'
            '<linearGradient id="ch-aig" gradientUnits="userSpaceOnUse" x1="100" y1="58" x2="100" y2="8">'
            '<stop offset="0" stop-color="#C99A4F" stop-opacity="0"/><stop offset=".3" stop-color="#D9AE62" stop-opacity=".75"/>'
            '<stop offset=".55" stop-color="#F0D191"/><stop offset="1" stop-color="#FFF8E6"/></linearGradient>'
            '<radialGradient id="ch-lueur"><stop offset="0" stop-color="#FFE7B0" stop-opacity=".55"/><stop offset="1" stop-color="#FFE7B0" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="ch-bille" cx=".36" cy=".32" r=".75"><stop offset="0" stop-color="#FFFDF4"/><stop offset=".45" stop-color="#F6DFA8"/>'
            '<stop offset="1" stop-color="#B58A44"/></radialGradient>'
            '<radialGradient id="ch-voile" cx=".5" cy=".42" r=".55"><stop offset="0" stop-color="#F3D9A4" stop-opacity=".09"/>'
            '<stop offset="1" stop-color="#F3D9A4" stop-opacity="0"/></radialGradient></defs>'
            '<circle class="ch-voile" cx="100" cy="100" r="74"/><circle class="ch-fond" cx="100" cy="100" r="91"/>'
            f'<g class="ch-gr">{"".join(gr)}</g><g class="ch-num">{num}</g>'
            '<circle class="ch-arc" cx="100" cy="100" r="91" pathLength="1000" transform="rotate(-90 100 100)" stroke-dasharray="0 1000"/>'
            '<g class="ch-perle"><path class="ch-aig" d="M100 8.6 100.9 47.5Q100 52 99.1 47.5Z"/>'
            '<path class="ch-aig" d="M100 39.6 101.7 43.6 100 47.6 98.3 43.6Z"/>'
            '<circle class="h" cx="100" cy="9" r="6.4"/><circle class="c" cx="100" cy="9" r="3"/></g></svg>')


def _img(c, nom, t, alt, titre):
    E = c.E; b = IMG + nom
    return (f'<img src="{b}-{t}.webp" srcset="{b}-{t}.webp 1x, {b}-{2 * t}.webp 2x" width="{t}" height="{t}" alt="{E(alt)}" '
            f'title="{E(titre)}" loading="lazy" decoding="async" data-nosm>')


def widget(c):
    o, E = c.o, c.E
    lg = c.lang if c.lang in ('fr', 'en', 'es') else 'en'
    seg = lambda nom, vals, noms, cls='': ''.join(
        f'<input type="radio" name="{nom}" id="{nom}-{v}" value="{v}"><label for="{nom}-{v}">{E(noms[str(v)])}</label>' for v in vals)
    cmd = (f'<div class="ch-cmd">'
           f'<button type="button" class="ch-b ch-gauche" disabled><span class="ch-bw"><span class="ch-bi">{I_TOUR}{I_ZERO}</span></span>'
           f'<span class="ch-bl">{E(o["tour"])}</span></button>'
           f'<button type="button" class="ch-b ch-go"><span class="ch-bw"><span class="ch-bi">{PLAY}{PAUSE}</span></span>'
           f'<span class="ch-bl">{E(o["demarrer"])}</span></button>'
           f'<button type="button" class="ch-b ch-stop" disabled><span class="ch-bw"><span class="ch-bi">{I_STOP}</span></span>'
           f'<span class="ch-bl">{E(o["terminer"])}</span></button></div>')
    tours = (f'<div class="ch-tours" hidden><table><caption class="ot-sr">{E(o["tours_t"])}</caption><thead><tr>'
             f'<th scope="col">{E(o["col_tour"])}</th><th scope="col">{E(o["col_temps"])}</th><th scope="col">{E(o["col_total"])}</th>'
             f'</tr></thead><tbody></tbody></table></div>')
    clav = (f'<p class="ch-clav" aria-hidden="true"><kbd>{E(o["k_espace"])}</kbd>{E(o["k_play"])} · <kbd>L</kbd>{E(o["k_tour"])} · '
            f'<kbd>R</kbd>{E(o["k_zero"])} · <kbd>F</kbd>{E(o["k_plein"])}</p>')
    g = (f'<div class="ch-g"><button type="button" class="ch-pl" aria-label="{E(o["plein"])}" title="{E(o["plein"])}">{I_PLEIN}{I_SORT}</button>'
         f'<div class="ch-cadran">{scene()}<div class="ch-centre"><p class="ch-etat">{E(o["etat_pret"])}</p>'
         f'<p class="ch-temps" role="timer"><span class="ch-hms">00:00</span><span class="ch-cs">{E(o["sep"])}00</span></p>'
         f'<p class="ch-sous" hidden></p></div></div>{cmd}{tours}{clav}'
         f'<p class="ch-calme-t" aria-hidden="true">{E(o["calme_t"])}</p></div>')
    fin = (f'<div class="ch-fin" hidden tabindex="-1"><p class="ot-k">{E(o["fin_k"])}</p><p class="ch-fin-d"></p>'
           f'<ul class="ch-fin-c"></ul><p class="ch-fin-t">{E(o["fin_t"])}</p>'
           f'<div class="ch-fin-a"><button type="button" class="ot-btn ch-nouv">{E(o["nouvelle"])}</button>'
           f'<button type="button" class="ot-btn2 ch-noter1" hidden>{E(o["fin_noter"])}</button>'
           f'<button type="button" class="ot-btn2 ch-part">{E(o["partager"])}</button>'
           f'<button type="button" class="ch-lien ch-fermer">{E(o["fermer"])}</button></div>'
           f'<p class="ot-r-t">{E(o["fin_seances"])}</p>'
           f'<div data-pour="court">{c.seances(SEANCES_COURT, o.get("fin_pq"))}</div>'
           f'<div data-pour="long" hidden>{c.seances(SEANCES_LONG, o.get("fin_pq"))}</div>'
           f'{c.bloc_app(o["fin_app"], "fin")}</div>')
    croix = f'<svg {_SVG}><path d="M6.5 6.5l11 11M17.5 6.5l-11 11"/></svg>'
    r = (f'<div class="ch-r"><div class="ch-bloc">'
         f'<fieldset class="ch-clf"><legend class="ot-k">{E(o["cloche"])}</legend><div class="ot-seg" role="radiogroup">'
         f'{seg("ch-cl", CLOCHES, o["cloches"])}</div></fieldset>'
         f'<fieldset class="ch-sonf"><legend class="ot-k">{E(o["son"])}</legend><div class="ot-seg" role="radiogroup">'
         + ''.join(f'<input type="radio" name="ch-son" id="ch-son-{v}" value="{v}"><label for="ch-son-{v}">'
                   f'{_img(c, ICONES_SON[v][0], 28, *ICONES_SON[v][1][lg])}{E(o["sons"][v])}</label>' for v in SONS)
         + '</div></fieldset>'
         f'<button type="button" class="ot-switch ch-dep" role="switch" aria-checked="false"><i aria-hidden="true"></i>{E(o["depart"])}</button>'
         f'<button type="button" class="ot-switch ch-noter" role="switch" aria-checked="true"><i aria-hidden="true"></i>{E(o["noter"])}</button></div>'
         f'<div class="ch-bloc ch-ambf"><fieldset><legend class="ot-k">{E(o["fond"])}</legend><div class="ot-seg" role="radiogroup">'
         + ''.join(f'<input type="radio" name="ch-amb" id="ch-amb-{k}" value="{k}"' + (' checked' if k == 'aucun' else '') + f'><label for="ch-amb-{k}">'
                   + (_img(c, SILENCE[0], 28, *SILENCE[1][lg]) if k == 'aucun' else c.icone_son(k, o['fonds'][k], 28))
                   + f'{E(o["fonds"][k])}</label>' for k in FONDS)
         + f'</div><label class="ch-vol" hidden><span>{E(o["volume"])}</span><input class="ot-range ch-volr" type="range" min="0" max="100" '
         f'value="{VOL}" style="--v:{VOL}%"></label></fieldset></div>'
         f'<div class="ch-bloc ch-j"><p class="ot-k">{E(o["j_t"])}</p><p class="ch-jt"></p>'
         f'<ol class="ch-jb" aria-label="{E(o["j_semaine"])}"></ol><div class="ch-js" hidden><p class="ch-js-s"><b></b><span></span></p>'
         f'<p class="ch-js-t"><b></b><span></span></p></div><p class="ch-jvide">{E(o["j_vide"])}</p><ul class="ch-jl" data-x="{E(croix)}"></ul>'
         f'<div class="ch-ja"><button type="button" class="ch-lien ch-jtout" hidden></button>'
         f'<button type="button" class="ch-lien ch-jeff" hidden>{E(o["j_effacer"])}</button></div>'
         f'<div class="ch-jconf" hidden><p></p><button type="button" class="ot-btn2 ch-joui">{E(o["j_oui"])}</button>'
         f'<button type="button" class="ch-lien ch-jnon">{E(o["j_non"])}</button></div>'
         f'<p class="ch-prive">{E(o["prive"])}</p></div></div>')
    return f'<div class="ch" data-etat="repos" data-plein="0">{g}{fin}{r}<p class="ot-sr ch-dire" aria-live="polite"></p></div>'


def donnees(c):
    o = c.o
    return {'chrono': {'cloches': CLOCHES, 'sons': SONS, 'fonds': FONDS, 'niv': NIV, 'vol': VOL},
            't': {k: o[k] for k in ('sep', 'etat_pret', 'etat_cours', 'etat_pause', 'demarrer', 'pauser', 'reprendre', 'tour', 'zero',
                                    'zero_a', 'tour_n', 'rapide', 'lent', 'plein', 'quitter_plein', 'd_s', 'd_m', 'd_m0', 'd_h',
                                    'j_total', 'j_total1', 'j_rien7', 'j_jour', 'j_tout', 'j_moins', 'j_suppr', 'j_confirme', 'j_efface',
                                    'fin_k', 'fin_note', 'fin_court', 'fin_pas', 'fin_tours', 'fin_tours1', 'fin_semaine', 'partage_t',
                                    'dire_debut', 'dire_pause', 'dire_tour', 'dire_zero', 'calme_t', 'calme_s',
                                    'j_serie', 'j_serie1', 'j_tot', 'j_tot1')}}


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o['aria'], 'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Web',
             'inLanguage': c.lang, 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
