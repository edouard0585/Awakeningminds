# -*- coding: utf-8 -*-
"""Bruit blanc et sons relaxants (08-12-2026) : un mélangeur d'ambiances. 16 sons en tuiles : les 13 boucles du dépôt
(assets/outils/sons/<nom>.mp3, icônes assets/outils/icones/<nom>.webp) et trois bruits fabriqués en direct dans le
navigateur (blanc, rose, brun : aucun fichier). Un toucher allume ou éteint un son, un curseur règle
son volume ; volume général, minuterie d'arrêt (10 à 90 min, fondu de 30 s), mélanges prêts, mélange partageable par
l'adresse (#pluie=60,feu=40), dernier mélange gardé dans le navigateur.
Script : assets/outils/sons.js. Textes : _tools/outils/sons_<langue>.json (clé « outil »).

11-12 (« plus réalistes, jolis, artistiques ») : icônes des trois bruits peintes à partir de la boule de cristal de l'app
(assets/outils/sons/boule-*-bruit-*-{64,128}.webp : neige, brume rose, volutes d'ambre ; fabrication :
~/Documents/outils-meditadream-0812/travail/visuels/sons/fabriquer_bruits.py), bouton de lecture en gong doré, icônes des
boutons en relief. Animations : assets/outils/sons/animation-sons.js (tuile qui joue : pluie, vagues, feuillage, braises… ;
visualiseur qui suit le vrai son ; en pause hors de l'écran ou onglet caché ; rien si « animations réduites »).

Niveaux : chaque boucle est ramenée à -18 LUFS à plein volume (NIV, en dB, mesuré le 08-12 avec ffmpeg ebur128 sur les
fichiers du dépôt ; le feu, fait de crépitements, à -20 LUFS : ses crêtes saturent alors sur 0,016 % des échantillons
seulement, à fond). Les bruits sont calibrés dans le script (même cible ; le blanc, plus dur à l'oreille, à -20 LUFS) :
~/Documents/outils-meditadream-0812/travail/sons/calibrer_bruits.py.

Crédits : les boucles « océan » et « forêt » sont sous licence CC BY 4.0 (titre, auteur, source et licence obligatoires) ;
les autres sont CC0, « f432 » et « f528 » sont d'Edouard. La liste (avec ses liens) est posée dans la section « credits » de
l'article : le texte riche des sections n'accepte que des liens internes, d'où le champ « _avant » (HTML tel quel, placé
par section_outil() juste après le titre), rempli ici avant que la page ne dessine ses sections.

12-12-2026 : « Écran de nuit » (écran noir qui garde le téléphone éveillé pour que le son et la minuterie continuent,
plein écran quand le navigateur le permet ; un toucher fait revenir l'état, le volume, la pause et la sortie, puis tout
s'éteint de nouveau). « Tes ambiances » : jusqu'à 30 mélanges (24-12 ; 6 avant) gardés dans le navigateur (mdo_sons_favoris), en tête des
ambiances toutes prêtes. Sur petit écran (420 px et moins), les icônes des cartes d'ambiance passent au-dessus du nom."""
SEANCES_THEME = ['calm', 'sacred', 'tradi05', 'visual04']   # 18-12 : les sons de la nature et le sommeil (catégories de l'app, pour « Tes séances sur ce thème »)
JS = ['commun', 'sons', 'sons/animation-sons']
BRUITS = ['blanc', 'rose', 'brun']
NATURE = ['pluie', 'ocean', 'riviere', 'foret', 'oiseaux', 'nuit', 'feu']
VIBRATIONS = ['bols', 'carillons', 'monocorde', 'aum', 'f432', 'f528']
BOUCLES = NATURE + VIBRATIONS
GROUPES = [('bruits', BRUITS), ('nature', NATURE), ('vibrations', VIBRATIONS)]
# Correction de niveau de chaque boucle (dB) : -18 LUFS à plein volume (feu : -20 LUFS)
NIV = {'pluie': 0.1, 'ocean': 2.5, 'riviere': -1.0, 'foret': 3.3, 'oiseaux': -2.6, 'nuit': 4.7, 'feu': 8.2,
       'bols': -0.1, 'carillons': -3.0, 'monocorde': -0.2, 'aum': 0.6, 'f432': 1.0, 'f528': 1.0}
# Échelle des bruits fabriqués (sortie brute du générateur → -20 / -18 / -18 LUFS)
ECHELLE = {'blanc': 0.085, 'rose': 0.0527, 'brun': 1.86}
DEFAUT = 60          # volume d'un son allumé pour la première fois (0 à 100)
MAITRE = 80          # volume général de départ
MINUTERIES = [0, 10, 15, 20, 30, 60, 90]   # 20 : 12-12, 10 : 18-12 (Edouard : « 10, 15 et 20 minutes »)
# Mélanges prêts (noms dans chaque langue : clé « melanges » des textes)
MELANGES = [
    ('pluie-foret', {'pluie': 60, 'foret': 45}),
    ('feu-etoiles', {'feu': 70, 'nuit': 35}),
    ('concentration', {'brun': 60}),
    ('grand-large', {'ocean': 65, 'rose': 15}),
    ('aube', {'oiseaux': 55, 'riviere': 35}),
    ('nuit-ete', {'nuit': 55, 'riviere': 25}),
    ('temple', {'bols': 45, 'aum': 30, 'pluie': 20}),
    ('cocon', {'rose': 45, 'pluie': 35}),
]
# Sources des boucles : (titre, auteur, numéro Freesound, licence) ; None = création d'Edouard pour MeditaDream
CREDITS = {
    'ocean': ('oceanwavescrushing', 'Luftrum', 'Luftrum/sounds/48412', 'by'),
    'foret': ('Park Forest Loonse en Drunense Duinen Netherlands', 'klankbeeld', 'klankbeeld/sounds/810428', 'by'),
    'pluie': ('Rain Sound and Rainforest', 'INNORECORDS', 'INNORECORDS/sounds/457447', '0'),
    'riviere': ('stream2.wav', 'gluckose', 'gluckose/sounds/333987', '0'),
    'oiseaux': ('5AM Forest Dawn Chorus.wav', 'sertuser', 'sertuser/sounds/661914', '0'),
    'nuit': ('nightingale and frog', 'bruno.auzet', 'bruno.auzet/sounds/852683', '0'),
    'feu': ('fire_crackling.wav', 'ceich93', 'ceich93/sounds/263864', '0'),
    'bols': ('Serene Crystal Singing Bowls', 'RedwoodRunner', 'redwoodrunner/sounds/460416', '0'),
    'carillons': ('AMBIENT Relaxing space chimes', 'DJScreechingPossum', 'DJScreechingPossum/sounds/695879', '0'),
    'monocorde': ('Monochord 136,10Hz', 'xavip2p', 'xavip2p/sounds/416767', '0'),
    'aum': ('AUM_02_528Hz.mp3', 'Lamat', 'Lamat/sounds/145785', '0'),
}
CC_BY = {'fr': 'https://creativecommons.org/licenses/by/4.0/deed.fr', 'en': 'https://creativecommons.org/licenses/by/4.0/',
         'es': 'https://creativecommons.org/licenses/by/4.0/deed.es'}
CC_0 = {'fr': 'https://creativecommons.org/publicdomain/zero/1.0/deed.fr', 'en': 'https://creativecommons.org/publicdomain/zero/1.0/',
        'es': 'https://creativecommons.org/publicdomain/zero/1.0/deed.es'}
SEANCES_FIN = ['visual04', 'tradi05', 'corpsc03']

CSS = """
.so{display:grid;gap:22px}
.so-console{position:relative;isolation:isolate;display:grid;grid-template-columns:auto minmax(0,1fr) minmax(0,250px);align-items:center;gap:14px 22px;padding:16px 20px;border-radius:24px;
 border:1px solid rgba(var(--acc-rgb),.34);background:radial-gradient(120% 140% at 0% 50%,rgba(243,217,164,.08),rgba(243,217,164,0) 45%),linear-gradient(120deg,rgba(var(--acc-rgb),.11),rgba(255,255,255,.015) 62%)}
.so-console>:not(.so-vis){position:relative;z-index:1}
.so-vis{position:absolute;inset:0;z-index:0;width:100%;height:100%;border-radius:inherit;pointer-events:none;opacity:0;transition:opacity 1.4s ease}
.so[data-joue="1"] .so-vis{opacity:1}
.so-play{position:relative;display:grid;place-items:center;width:70px;height:70px;border:0;border-radius:50%;cursor:pointer;color:#33230f;
 background:radial-gradient(circle closest-side,rgba(255,246,222,.5) 0 22%,rgba(255,246,222,0) 30%),
  radial-gradient(circle closest-side,rgba(0,0,0,0) 0 33%,rgba(112,76,28,.34) 34.5%,rgba(0,0,0,0) 37% 56%,rgba(112,76,28,.28) 57.5%,rgba(0,0,0,0) 60% 78%,rgba(112,76,28,.24) 79.5%,rgba(0,0,0,0) 82%),
  radial-gradient(circle at 33% 27%,rgba(255,251,236,.92),rgba(255,251,236,0) 44%),
  conic-gradient(from 200deg,#f7e3b0,#c3954d,#f3d9a4,#a2733a,#edcb88,#b88b45,#f7e3b0);
 box-shadow:inset 0 2px 2px rgba(255,250,232,.8),inset 0 -6px 10px rgba(84,56,18,.55),0 0 0 3px #1a1830,0 0 0 4.5px rgba(212,175,106,.55),0 16px 34px -14px rgba(212,175,106,.9);
 transition:filter .15s,transform .15s,box-shadow .6s}
.so-play:hover{filter:brightness(1.07)}.so-play:active{transform:scale(.97)}
.so-play svg{width:28px;height:28px;filter:drop-shadow(0 1px 0 rgba(255,246,220,.6))}
.so[data-joue="1"] .so-play{box-shadow:inset 0 2px 2px rgba(255,250,232,.8),inset 0 -6px 10px rgba(84,56,18,.55),0 0 0 3px #1a1830,0 0 0 4.5px rgba(243,217,164,.75),0 0 30px -2px rgba(243,217,164,.5)}
.so-play .pa,.so[data-joue="1"] .so-play .pl{display:none}.so[data-joue="1"] .so-play .pa{display:block}
.so-play[disabled]{opacity:.4;cursor:default;box-shadow:none}
.so[data-attend="1"] .so-play::after{content:"";position:absolute;inset:-7px;border-radius:50%;border:2px solid rgba(243,217,164,.65);animation:so-appel 2.4s ease-out infinite}
@keyframes so-appel{0%{transform:scale(.9);opacity:.9}100%{transform:scale(1.28);opacity:0}}
.so-etat{min-width:0}
.so-etat .ot-k{margin:0 0 4px}
.so-st{margin:0;font:600 clamp(20px,2.3vw,24px)/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance;text-shadow:0 1px 14px rgba(13,12,26,.85)}
.so-min{display:inline-flex;align-items:center;gap:7px;margin:6px 0 0;font:500 13.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;color:rgb(var(--acc-rgb));font-variant-numeric:tabular-nums}
.so-min::before{content:"";width:8px;height:8px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff,rgb(var(--acc-rgb)) 55%,rgba(var(--acc-rgb),.4));box-shadow:0 0 10px currentColor}
.so-maitre{display:grid;gap:2px;font-size:13.5px;color:var(--muted)}
.so-reg{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:14px 24px}
.so-reg fieldset{border:0;margin:0;padding:0;min-width:0}
.so-reg legend{padding:0;margin:0 0 9px}
@media(max-width:779px){.so-reg .ot-seg{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;max-width:520px}.so-reg .ot-seg label{padding:0 3px;white-space:nowrap}.so-reg .ot-seg label:first-of-type{grid-column:span 2}}
.so-act{display:flex;flex-wrap:wrap;gap:8px}
.so-act .ot-btn2{min-height:44px;padding:0 17px;font-size:14.5px}
.so-act .ot-btn2[disabled]{opacity:.4;cursor:default;border-color:rgba(255,255,255,.2);color:var(--muted)!important;background:none}
.so-act svg{flex:none;width:20px;height:20px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.45))}
.so-act .ot-btn2[disabled] svg{filter:grayscale(.7)}
.so-fin{padding:20px clamp(16px,3vw,28px) 22px;border-radius:24px;border:1px solid rgba(212,175,106,.42);background:radial-gradient(90% 120% at 50% 0%,rgba(212,175,106,.13),rgba(255,255,255,.015) 70%);outline:none;text-align:center}
.so-fin .ot-h{font-size:clamp(26px,3.2vw,34px)}
.so-fin .ot-p{max-width:52ch;margin-left:auto;margin-right:auto}
.so-fin-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:0 0 6px}
.so-fin .ot-r-t,.so-fin .ot-med,.so-fin .ot-r-app{text-align:left}
.so-fin .ot-r-app{max-width:680px;margin:16px auto 0}
.so-bloc>.ot-k{display:flex;align-items:center;gap:10px}
.so-bloc>.ot-k::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,rgba(212,175,106,.35),rgba(212,175,106,0))}
.so-mel ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.so-m{display:flex;align-items:center;gap:12px;width:100%;height:100%;min-height:60px;box-sizing:border-box;padding:9px 12px;border-radius:18px;cursor:pointer;text-align:left;
 border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03);color:var(--ink);font:500 14px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:border-color .15s,background .15s}
.so-m:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.06)}
.so-m[aria-pressed=true]{border-color:var(--gold);background:rgba(212,175,106,.13);color:#fff7e8}
.so-mi{display:flex;flex:none;padding-left:8px}
.so-mi img{display:block;width:32px;height:32px;margin:0 0 0 -8px;border:0;border-radius:50%;background:radial-gradient(circle at 50% 40%,#2c2950,#1b1934);box-shadow:0 0 0 2px #17162d}
.so-tu{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(126px,1fr));gap:10px}
.so-t{position:relative;display:flex;flex-direction:column;align-items:stretch;gap:2px;padding:10px 10px 4px;border-radius:22px;
 border:1px solid rgba(255,255,255,.1);background:linear-gradient(180deg,rgba(255,255,255,.045),rgba(255,255,255,.012));transition:border-color .25s,background .25s,box-shadow .25s}
.so-t.on{border-color:rgba(var(--acc-rgb),.62);background:radial-gradient(120% 85% at 50% 0%,rgba(var(--g,var(--acc-rgb)),.16),rgba(255,255,255,.02) 72%);
 box-shadow:0 0 0 1px rgba(var(--acc-rgb),.12),0 16px 36px -22px rgba(var(--g,var(--acc-rgb)),.9)}
.so-b{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;gap:8px;width:100%;padding:6px 2px 4px;border:0;border-radius:16px;background:none;cursor:pointer;
 color:var(--muted);font:500 14px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;text-align:center}
.so-b:hover{color:#fff7e8}
.so-t.on .so-b{color:#fff7e8}
.so-cv{position:absolute;left:0;top:0;z-index:0;width:100%;height:104px;pointer-events:none;border-radius:22px 22px 0 0;
 -webkit-mask-image:radial-gradient(ellipse 64% 60% at 50% 46%,#000 50%,transparent 100%);mask-image:radial-gradient(ellipse 64% 60% at 50% 46%,#000 50%,transparent 100%)}
.so-ic{position:relative;display:grid;place-items:center;width:66px;height:66px}
.so-ic img{position:relative;z-index:1;display:block;width:58px;height:58px;margin:0;border:0;filter:saturate(.72) brightness(.84) drop-shadow(0 4px 5px rgba(0,0,0,.42));transition:filter .4s}
.so-t:hover .so-ic img{filter:saturate(.9) brightness(.95) drop-shadow(0 4px 5px rgba(0,0,0,.42))}
.so-t.on .so-ic img{filter:drop-shadow(0 5px 8px rgba(0,0,0,.5)) drop-shadow(0 0 9px rgba(var(--g,var(--acc-rgb)),.4))}
.so-ic i{position:absolute;inset:-12px;border-radius:50%;opacity:0;pointer-events:none;background:radial-gradient(circle,rgba(var(--g,var(--acc-rgb)),.42),rgba(var(--g,var(--acc-rgb)),0) 66%);transition:opacity .6s}
.so-t.on .so-ic i{opacity:calc(.28 + var(--niv,.5) * .6)}
.so[data-joue="1"] .so-t.on .so-ic i{animation:so-souffle var(--d,6s) ease-in-out infinite}
.so[data-joue="1"] .so-t.on .so-ic img{animation:so-flotte var(--d,6s) ease-in-out infinite}
.so[data-joue="1"] .so-t.on[data-s=carillons] .so-ic img,.so[data-joue="1"] .so-t.on[data-s=f432] .so-ic img{transform-origin:50% 4%;animation-name:so-balance}
.so[data-joue="1"] .so-t.on[data-s=pluie] .so-ic img,.so[data-joue="1"] .so-t.on[data-s=foret] .so-ic img{transform-origin:50% 92%;animation-name:so-feuille}
.so[data-joue="1"] .so-t.on[data-s=ocean] .so-ic img,.so[data-joue="1"] .so-t.on[data-s=riviere] .so-ic img{animation-name:so-houle}
@keyframes so-souffle{0%,100%{transform:scale(.9)}50%{transform:scale(calc(1 + var(--niv,.5) * .14))}}
@keyframes so-flotte{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}
@keyframes so-balance{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}
@keyframes so-feuille{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2deg) translateY(-1px)}}
@keyframes so-houle{0%,100%{transform:translateY(0) rotate(-1.4deg)}50%{transform:translateY(-2.5px) rotate(1.4deg)}}
.so-t.charge .so-ic::before{content:"";position:absolute;inset:3px;z-index:2;border-radius:50%;border:1.5px solid rgba(243,217,164,.18);border-top-color:#F3D9A4;animation:so-tourne .9s linear infinite}
@keyframes so-tourne{to{transform:rotate(360deg)}}
.so-pause *,.so-pause *::before,.so-pause *::after{animation-play-state:paused!important}
.so-n{display:block;min-height:2.5em;display:flex;align-items:center;justify-content:center}
.so-v.ot-range{position:relative;z-index:1;height:36px;opacity:.38;transition:opacity .2s}
.so-t.on .so-v.ot-range,.so-v.ot-range:focus-visible,.so-t:hover .so-v.ot-range{opacity:1}
.so-pied{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px 18px;margin:0;font-size:13px;line-height:1.5;color:var(--dim)}
.so-pied a{color:var(--gold)}
.so-clav kbd{display:inline-block;min-width:1.6em;padding:1px 6px;border:1px solid rgba(255,255,255,.22);border-bottom-width:2px;border-radius:6px;font:600 11.5px/1.5 'Avenir Next',sans-serif;color:var(--ink);text-align:center}
@media(hover:none){.so-clav{display:none}}
.pl-art .so-cred{list-style:none;padding:0;margin:14px 0;display:grid;gap:8px}
.pl-art .so-cred li{margin:0;padding:10px 14px;border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.02);font-size:15px;line-height:1.55}
.pl-art .so-cred li::before{display:none}
.pl-art .so-cred b{color:#fff7e8;font-weight:600}
.pl-art .so-cred a{color:var(--gold)}
@media(max-width:900px){.so-mel ul{display:flex;flex-wrap:wrap}.so-mel li{flex:1 1 calc(50% - 5px)}}
@media(max-width:349px){.so-t{padding:10px 4px 4px}}
@media(max-width:820px){.so-console{grid-template-columns:auto minmax(0,1fr)}.so-maitre{grid-column:1/-1}}
@media(max-width:560px){.so{gap:18px}.so-console{padding:14px 14px 10px;gap:10px 14px}.so-play{width:62px;height:62px}
 .so-tu{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.so-m{min-height:56px;padding:8px 10px;gap:9px;font-size:13.5px}
 .so-mi img{width:28px;height:28px}.so-reg{gap:12px}.so-reg fieldset{width:100%}
 .so-reg .ot-seg label{min-height:40px;font-size:13px}
 .so-act{width:100%;display:grid;grid-template-columns:1fr 1fr}.so-act .ot-btn2{justify-content:center;padding:0 10px}}
/* 12-12 : tes ambiances (mélanges gardés), écran de nuit */
.so-mes li{position:relative}
.so-mes .so-m{padding-right:40px}
.so-x{position:absolute;top:50%;right:5px;transform:translateY(-50%);display:grid;place-items:center;width:32px;height:32px;padding:0;border:0;border-radius:50%;background:none;color:var(--dim);font:400 21px/1 system-ui,sans-serif;cursor:pointer}
.so-x:hover,.so-x:focus-visible{color:#fff7e8;background:rgba(255,255,255,.08)}
.so-nuit{position:fixed;inset:0;z-index:2147483000;display:grid;place-items:center;padding:24px;background:#000;color:rgba(243,217,164,.9);cursor:none;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent;font-family:'Avenir Next','Segoe UI',system-ui,sans-serif}
.so-nuit[hidden]{display:none}
.so-nuit:focus{outline:none}
.so-nuit.vu{cursor:auto}
.so-nuit-c{display:grid;justify-items:center;gap:20px;width:min(340px,100%);opacity:0;pointer-events:none;transition:opacity 1.4s}
.so-nuit.vu .so-nuit-c{opacity:.6;pointer-events:auto;transition-duration:.35s}
.so-nuit.eveil .so-nuit-c{pointer-events:none}
.so-nuit-st{margin:0;font-size:16px;line-height:1.45;text-align:center;font-variant-numeric:tabular-nums}
.so-nuit-v{display:grid;gap:4px;width:100%;font-size:13.5px}
.so-nuit-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.so-nuit .ot-btn2{min-height:46px;padding:0 20px;color:rgba(243,217,164,.95);border-color:rgba(212,175,106,.45);background:none;font-size:15px}
.so-nuit-t{position:absolute;left:16px;right:16px;bottom:max(24px,env(safe-area-inset-bottom));margin:0;text-align:center;font-size:13.5px;line-height:1.4;color:rgba(243,217,164,.42);opacity:0;transition:opacity 1.4s}
.so-nuit.aide .so-nuit-t{opacity:1}
.so-nuit.vu .so-nuit-t{opacity:0;transition-duration:.35s}
html.so-nuit-ouvert,html.so-nuit-ouvert body{overflow:hidden}
@media(max-width:420px){.so-m{flex-direction:column;align-items:flex-start;justify-content:center;gap:6px;padding:9px 11px}.so-mes .so-m{padding-right:11px}.so-x{top:4px;right:4px;transform:none}.so-act .ot-btn2{font-size:13.5px;padding:0 8px;gap:6px}.so-act svg{width:18px;height:18px}}
@media(prefers-reduced-motion:reduce){.so-nuit-c,.so-nuit-t{transition:none}}
@media(prefers-reduced-motion:reduce){.so .so-ic i,.so .so-ic img,.so[data-attend="1"] .so-play::after{animation:none!important}.so-vis,.so-cv{display:none}}
"""

# Gong doré : le triangle et les deux barres sont gravés en bronze sombre, avec un liseré de lumière dessous
PLAY = ('<svg class="pl" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5.2v13.6a1 1 0 0 0 1.5.86l11-6.8a1 1 0 0 0 0-1.72l-11-6.8A1 1 0 0 0 8 5.2z" '
        'fill="#33230f"/><path d="M9.2 6.9l9.3 5.1" stroke="rgba(255,236,190,.35)" stroke-width=".8" stroke-linecap="round"/></svg>')
PAUSE = ('<svg class="pa" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="6.5" y="5" width="4" height="14" rx="1.3" fill="#33230f"/>'
         '<rect x="13.5" y="5" width="4" height="14" rx="1.3" fill="#33230f"/></svg>')
# Partager : trois perles d'or reliées par un fil doré ; Tout éteindre : une bougie qu'on vient de souffler (filet de fumée)
I_PART = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="so-perle" cx="34%" cy="30%" r="72%">'
          '<stop offset="0" stop-color="#fffaf0"/><stop offset=".38" stop-color="#f1d08f"/><stop offset=".8" stop-color="#a87a35"/><stop offset="1" stop-color="#6e4c1c"/></radialGradient>'
          '<linearGradient id="so-fil" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6e2b0"/><stop offset="1" stop-color="#b8934f"/></linearGradient></defs>'
          '<path d="M8.3 10.8l7.4-4M8.3 13.2l7.4 4" fill="none" stroke="url(#so-fil)" stroke-width="1.6" stroke-linecap="round"/>'
          '<circle cx="18" cy="5.6" r="3.1" fill="url(#so-perle)"/><circle cx="6" cy="12" r="3.3" fill="url(#so-perle)"/><circle cx="18" cy="18.4" r="3.1" fill="url(#so-perle)"/></svg>')
I_RAZ = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><linearGradient id="so-cire" x1="0" y1="0" x2="1" y2="0">'
         '<stop offset="0" stop-color="#b9a585"/><stop offset=".42" stop-color="#fff5de"/><stop offset="1" stop-color="#a8916c"/></linearGradient>'
         '<linearGradient id="so-bronze" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7a5622"/><stop offset=".5" stop-color="#f3d9a4"/><stop offset="1" stop-color="#6e4c1c"/></linearGradient></defs>'
         '<path d="M12.1 8.3c-1.7-1.5 1.5-2.5.1-4.3c-.6-.8-.3-1.6.4-2" fill="none" stroke="rgba(226,222,240,.8)" stroke-width="1.1" stroke-linecap="round"/>'
         '<path d="M12 8.4v1.8" stroke="#3a2a1a" stroke-width="1.1" stroke-linecap="round"/>'
         '<rect x="9" y="10" width="6" height="8.6" rx="1.3" fill="url(#so-cire)"/><ellipse cx="12" cy="10.2" rx="3" ry=".95" fill="#fffbf2"/>'
         '<path d="M6.4 18.9h11.2l-1.4 2.4H7.8z" fill="url(#so-bronze)"/><ellipse cx="12" cy="18.9" rx="5.6" ry="1.15" fill="#f3d9a4"/></svg>')

# Écran de nuit : un croissant de lune doré et une étoile ; Garder : un signet doré gravé d'une étoile
I_NUIT = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="so-lune" cx="34%" cy="30%" r="78%">'
          '<stop offset="0" stop-color="#fffaf0"/><stop offset=".42" stop-color="#f1d08f"/><stop offset="1" stop-color="#8a6428"/></radialGradient>'
          '<mask id="so-croiss"><rect width="24" height="24" fill="#fff"/><circle cx="15.8" cy="8.2" r="6.9" fill="#000"/></mask></defs>'
          '<circle cx="10.6" cy="13.1" r="8.2" fill="url(#so-lune)" mask="url(#so-croiss)"/>'
          '<path d="M18.9 2.6l.6 1.4 1.4.6-1.4.6-.6 1.4-.6-1.4-1.4-.6 1.4-.6z" fill="#f6e2b0"/></svg>')
I_GARDE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><linearGradient id="so-ruban" x1="0" y1="0" x2="1" y2="0">'
           '<stop offset="0" stop-color="#a87a35"/><stop offset=".5" stop-color="#f6e2b0"/><stop offset="1" stop-color="#8a6428"/></linearGradient></defs>'
           '<path d="M7 3h10a1 1 0 0 1 1 1v16.8l-6-4.2-6 4.2V4a1 1 0 0 1 1-1z" fill="url(#so-ruban)"/>'
           '<path d="M12 6.6l1 2 2.2.3-1.6 1.5.4 2.2-2-1.05-2 1.05.4-2.2-1.6-1.5 2.2-.3z" fill="#6e4c1c"/></svg>')

# ───────── icônes des trois bruits : boule de cristal de l'app, repeinte (voir l'en-tête) ─────────
BRUIT_IMG = {'blanc': 'boule-neige-bruit-blanc', 'rose': 'boule-brume-bruit-rose', 'brun': 'boule-ambre-bruit-brun'}
BRUIT_ALT = {
    'fr': {'blanc': 'Boule de cristal pleine de neige qui scintille, pour le bruit blanc',
           'rose': 'Boule de cristal emplie d’une brume rose, pour le bruit rose',
           'brun': 'Boule de cristal aux volutes d’ambre chaud, pour le bruit brun'},
    'en': {'blanc': 'Crystal ball full of glittering snow, for white noise',
           'rose': 'Crystal ball filled with a soft pink mist, for pink noise',
           'brun': 'Crystal ball swirling with warm amber smoke, for brown noise'},
    'es': {'blanc': 'Bola de cristal llena de nieve brillante, para el ruido blanco',
           'rose': 'Bola de cristal con una bruma rosa, para el ruido rosa',
           'brun': 'Bola de cristal con volutas de ámbar cálido, para el ruido marrón'},
}
# Lueur de chaque tuile quand elle joue (r, g, b)
LUEUR = {'blanc': '225,232,250', 'rose': '255,170,200', 'brun': '232,160,92', 'pluie': '150,200,255', 'ocean': '110,200,230',
         'riviere': '130,215,235', 'foret': '150,215,140', 'oiseaux': '255,215,150', 'nuit': '205,232,150', 'feu': '255,150,70',
         'bols': '255,190,212', 'carillons': '255,215,140', 'monocorde': '243,217,164', 'aum': '255,190,110',
         'f432': '140,230,210', 'f528': '255,210,120'}


def image(cle, taille=58, c=None):
    if cle in BRUITS:
        b = '/assets/outils/sons/' + BRUIT_IMG[cle]
        return (f'<img src="{b}-64.webp" srcset="{b}-64.webp 64w, {b}-128.webp 128w" sizes="{taille}px" width="{taille}" height="{taille}" '
                f'alt="{c.E(BRUIT_ALT[c.lang][cle])}" title="{c.E(c.o["noms"][cle])}" loading="lazy" decoding="async" data-nosm>')
    return c.icone_son(cle, c.o['noms'][cle], taille)


def credits_html(c):
    """Liste des crédits (liens externes) pour la section « credits » de l'article."""
    o, E, L = c.o, c.E, c.lang
    lien = lambda h, t: f'<a href="{h}" rel="nofollow noopener" target="_blank">{E(t)}</a>'
    noms = o['noms']
    dp = '\u00a0:' if L == 'fr' else ':'   # deux-points (insécable en français : ce texte ne passe pas par typo)
    lis = []
    for k in ('ocean', 'foret'):
        t, a, fs, _ = CREDITS[k]
        lis.append(f'<li><b>{E(noms[k])}</b>{dp} ')
        lis[-1] += (f'{E(o["cred_ti"].format(t=t))} {E(o["cred_par"])} {E(a)}, {lien("https://freesound.org/people/" + fs + "/", "Freesound")}, '
                    f'{lien(CC_BY[L], o["cred_by"])}. {E(o["cred_modif"])}</li>')
    zero = []
    for k in ('pluie', 'riviere', 'oiseaux', 'nuit', 'feu', 'bols', 'carillons', 'monocorde', 'aum'):
        t, a, fs, _ = CREDITS[k]
        zero.append(f'{E(noms[k])} ({lien("https://freesound.org/people/" + fs + "/", a)})')
    lis.append(f'<li><b>{E(o["cred_cc0_t"])}</b>{dp} {", ".join(zero)}, {lien(CC_0[L], o["cred_cc0"])}.</li>')   # 12-12 : « …, licence CC0 1.0. » (et non « . licence »)
    lis.append(f'<li><b>{E(o["cred_ed_t"])}</b>{dp} {E(o["cred_ed"])}</li>')
    lis.append(f'<li><b>{E(o["cred_br_t"])}</b>{dp} {E(o["cred_br"])}</li>')
    return f'<p>{E(o["cred_p"])}</p><ul class="so-cred">{"".join(lis)}</ul>'


def widget(c):
    o, E = c.o, c.E
    noms = o['noms']
    # crédits dans l'article (voir l'en-tête du module)
    for x in c.d.get('sections', []):
        if x.get('id') == 'credits':
            x['_avant'] = credits_html(c)
    duree = lambda i: f'{5.2 + (i * 0.77) % 2.6:.2f}s'   # chaque tuile respire à son rythme
    tuiles, i = '', 0
    for g, ids in GROUPES:
        lis = ''
        for k in ids:
            lis += (f'<li class="so-t" data-s="{k}" style="--d:{duree(i)};--g:{LUEUR[k]}"><button type="button" class="so-b" aria-pressed="false">'
                    f'<span class="so-ic"><i></i>{image(k, 58, c)}</span><span class="so-n">{E(noms[k])}</span></button>'
                    f'<input class="ot-range so-v" type="range" min="0" max="100" step="1" value="{DEFAUT}" style="--v:{DEFAUT}%" '
                    f'aria-label="{E(o["vol_de"].format(s=noms[k]))}"></li>')
            i += 1
        tuiles += f'<div class="so-bloc so-g"><p class="ot-k">{E(o["groupes"][g])}</p><ul class="so-tu">{lis}</ul></div>'
    mel = ''.join(
        f'<li><button type="button" class="so-m" data-m="{k}" aria-pressed="false"><span class="so-mi">'
        + ''.join(image(s, 32, c) for s in mx) + f'</span><span>{E(o["melanges"][k])}</span></button></li>' for k, mx in MELANGES)
    minut = ''.join(
        f'<input type="radio" name="so-min" id="so-min-{v}" value="{v}"' + (' checked' if v == 0 else '')
        + f'><label for="so-min-{v}">{E(o["minuteries"][str(v)])}</label>' for v in MINUTERIES)
    return (
        f'<div class="so" data-joue="0" data-attend="0">'
        f'<div class="so-console"><button type="button" class="so-play" aria-label="{E(o["ecouter"])}" disabled>{PLAY}{PAUSE}</button>'
        f'<div class="so-etat"><p class="ot-k">{E(o["console_k"])}</p><p class="so-st">{E(o["st_vide"])}</p><p class="so-min" hidden></p></div>'
        f'<label class="so-maitre"><span>{E(o["maitre"])}</span><input class="ot-range so-mv" type="range" min="0" max="100" step="1" value="{MAITRE}" style="--v:{MAITRE}%"></label></div>'
        f'<div class="so-reg"><fieldset><legend class="ot-k">{E(o["minuterie"])}</legend><div class="ot-seg" role="radiogroup">{minut}</div></fieldset>'
        f'<div class="so-act"><button type="button" class="ot-btn2 so-nuitb" disabled>{I_NUIT}{E(o["nuit"])}</button>'
        f'<button type="button" class="ot-btn2 so-gard" aria-label="{E(o["garder_a"])}" title="{E(o["garder_a"])}" disabled>{I_GARDE}{E(o["garder"])}</button>'
        f'<button type="button" class="ot-btn2 so-part" disabled>{I_PART}{E(o["partager"])}</button>'
        f'<button type="button" class="ot-btn2 so-raz" disabled>{I_RAZ}{E(o["raz"])}</button></div></div>'
        f'<div class="so-fin" tabindex="-1" hidden><p class="ot-k so-fin-k"></p><p class="ot-h so-fin-t"></p><p class="ot-p so-fin-p"></p>'
        f'<div class="so-fin-cmd"><button type="button" class="ot-btn so-relance">{E(o["relancer"])}</button>'
        f'<button type="button" class="ot-btn2 so-fermer">{E(o["fermer"])}</button></div>'
        f'<p class="ot-r-t">{E(o["fin_seances"])}</p>{c.seances(SEANCES_FIN, o.get("fin_pq"))}'
        + c.bloc_app(o['fin_app'], 'fin') + '</div>'
        f'<div class="so-bloc so-mel so-mes" hidden><p class="ot-k">{E(o["mes_t"])}</p><ul></ul></div>'
        f'<div class="so-bloc so-mel"><p class="ot-k">{E(o["melanges_t"])}</p><ul>{mel}</ul></div>'
        f'{tuiles}'
        f'<p class="so-pied"><span class="so-clav"><kbd>{E(o["k_espace"])}</kbd> {E(o["k_play"])}</span>'
        f'<span>{E(o["prive"])} <a href="#credits">{E(o["credits_l"])}</a></span></p>'
        f'<div class="so-nuit" role="dialog" aria-modal="true" aria-label="{E(o["nuit"])}" tabindex="-1" hidden><div class="so-nuit-c">'
        f'<p class="so-nuit-st" aria-live="polite"></p><label class="so-nuit-v"><span>{E(o["maitre"])}</span>'
        f'<input class="ot-range so-nuit-r" type="range" min="0" max="100" step="1" value="{MAITRE}" style="--v:{MAITRE}%"></label>'
        f'<div class="so-nuit-cmd"><button type="button" class="ot-btn2 so-nuit-p">{E(o["pauser"])}</button>'
        f'<button type="button" class="ot-btn2 so-nuit-x">{E(o["nuit_x"])}</button></div></div>'
        f'<p class="so-nuit-t">{E(o["nuit_t"])}</p></div>'
        '<span class="ot-sr so-dire" role="status" aria-live="polite" aria-atomic="true"></span></div>')


def donnees(c):
    o = c.o
    return {'sons': {'bruits': BRUITS, 'boucles': BOUCLES, 'niv': NIV, 'echelle': ECHELLE, 'defaut': DEFAUT, 'maitre': MAITRE,
                     'melanges': dict(MELANGES)},
            't': dict({k: o[k] for k in ('ecouter', 'pauser', 'st_vide', 'st_pret', 'st_pret1', 'st_joue', 'st_joue1', 'st_pause',
                                         'st_partage', 'arret_dans', 'fondu', 'allume', 'eteint', 'erreur', 'partage_t', 'fin_k',
                                         'fin_t', 'pause_k', 'pause_t', 'ecoute_de', 'dire_melange', 'duree_m', 'duree_h', 'duree_hm',
                                         'nuit_s', 'garde_ok', 'retirer', 'retire_ok', 'nom2', 'nom3', 'nom4')},
                      noms=o['noms'], melanges=o['melanges'])}


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o['aria'], 'applicationCategory': 'MultimediaApplication', 'operatingSystem': 'Web',
             'inLanguage': c.lang, 'isAccessibleForFree': True, 'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
