# -*- coding: utf-8 -*-
"""Calculateur de sommeil (11-12-2026) : deux onglets, « je veux me lever à » (heures de coucher) et « je me couche à »
(heures de réveil). 6, 5 ou 4 cycles d'environ 90 minutes, plus le temps pour s'endormir (5, 15 ou 30 min, 15 par défaut).
Sélecteur d'heure (24 h en fr et es, 12 h AM/PM en en : clavier, flèches maintenues, glisser vers le haut ou le bas),
plage conseillée selon l'âge (14-17 ans 8-10 h, adulte 7-9 h, 65 ans et + 7-8 h), frise de la nuit dessinée par
assets/outils/calcsommeil.js (ciel de nuit jusqu'à l'aube, cycles, lune, soleil). Aucune donnée envoyée : seuls les
réglages restent dans le navigateur (mdo_calcsommeil_regl). Liens de la page : a[data-ot="lever-0700"], "coucher-2300",
"coucher-maintenant" règlent l'outil. Textes : _tools/outils/calcsommeil_<langue>.json (clé « outil »).

11-12 (« refais vraiment tous les dessins… bien plus joli, coloré, réaliste ») : la frise est peinte par
assets/outils/calcsommeil/ciel-nocturne.js (ciel de la nuit à l'aube, voie lactée peinte, étoiles qui scintillent, étoile
filante, montagnes au loin, lune et soleil peints de l'app, vague des cycles lumineuse parcourue d'une lueur, cycles sur des
perles) ; sélecteur en verre de nuit étoilé, flèches dorées, montre à gousset, perles des cycles sur les cartes, chat de la
sieste et sablier de l'app (assets/outils/calcsommeil/, fabrication :
~/Documents/outils-meditadream-0812/travail/visuels/calcsommeil/fabriquer_images.py).

12-12-2026 : « Me le rappeler chaque soir » fabrique dans le navigateur un fichier d'agenda (.ics, rien n'est envoyé) :
un rappel quotidien 15 minutes avant l'heure de coucher choisie, avec le résumé de la nuit. « 6 cycles » reste sur une ligne."""

import pour_dormir as pd

SEANCES_THEME = pd.THEME['calcsommeil']   # 18-12 : le sommeil et la détente du soir (pour « Tes séances sur ce thème »)
JS = ['commun', 'calcsommeil', 'calcsommeil/ciel-nocturne', 'pour-dormir']
CYCLE = 90                     # minutes, durée moyenne d'un cycle
CYCLES = (6, 5, 4)
LATENCES = (5, 15, 30)         # temps pour s'endormir proposés (minutes)
AGES = {'ado': (480, 600), 'adulte': (420, 540), 'senior': (420, 480)}   # plage conseillée (minutes de sommeil)
LEVER = 7 * 60                 # réglage de départ : lever à 7 h 00
MINUTEUR = {'fr': '/fr/outils/minuteur-en-ligne.html', 'en': '/en/tools/meditation-timer-online.html', 'es': '/es/herramientas/temporizador-online.html'}

CSS = """
.cs{position:relative}
.cs-tabs{display:grid;grid-template-columns:1fr 1fr;gap:4px;max-width:540px;margin:0 auto 20px;padding:4px;border-radius:99px;
 border:1px solid rgba(255,255,255,.12);background:rgba(8,10,30,.55)}
.cs-tab{appearance:none;border:0;border-radius:99px;min-height:46px;padding:10px 14px;background:none;color:var(--muted);cursor:pointer;
 font:600 14.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:background .25s,color .25s,box-shadow .25s}
.cs-tab:hover{color:#fff7e8}
.cs-tab::before{content:"";display:inline-block;width:22px;height:22px;margin:-4px 8px -4px 0;vertical-align:middle;background:center/contain no-repeat;
 filter:drop-shadow(0 1px 2px rgba(4,5,20,.6));opacity:.7;transition:opacity .25s,transform .25s}
#cs-t-lever::before{background-image:url(/assets/outils/calcsommeil/soleil-levant-dore-80.webp)}
#cs-t-coucher::before{width:25px;height:25px;background-image:url(/assets/outils/calcsommeil/lune-croissant-nuage-80.webp)}
.cs-tab[aria-selected=true]::before{opacity:1;transform:scale(1.1)}
@media(max-width:520px){.cs-tab::before{display:none}}
.cs-tab[aria-selected=true]{color:#fff7e8;background:linear-gradient(180deg,rgba(var(--acc-rgb),.6),rgba(var(--acc-rgb),.3));
 box-shadow:0 6px 22px rgba(var(--acc-rgb),.25),inset 0 1px 0 rgba(255,255,255,.2)}
.cs-tab:focus-visible,.cs-v:focus-visible,.cs-seg button:focus-visible,.cs-c:focus-visible,.cs-now:focus-visible,.cs-ap button:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.cs-q{margin:0 0 12px;text-align:center;font:600 clamp(22px,3vw,27px)/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.cs-picker{display:flex;align-items:center;justify-content:center;gap:8px}
.cs-col{display:flex;flex-direction:column;align-items:center;gap:2px}
.cs-defs{position:absolute;width:0;height:0;overflow:hidden}
.cs-fl{appearance:none;display:flex;align-items:center;justify-content:center;width:72px;height:38px;border:0;border-radius:14px;background:none;
 color:rgb(var(--acc-rgb));cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent;transition:background .15s,color .15s,filter .15s}
.cs-fl:hover{background:radial-gradient(60% 80% at 50% 50%,rgba(243,217,164,.16),rgba(243,217,164,0));filter:brightness(1.15)}
.cs-fl:active{background:radial-gradient(60% 80% at 50% 50%,rgba(243,217,164,.26),rgba(243,217,164,0))}
.cs-fl svg{width:26px;height:26px;filter:drop-shadow(0 2px 2px rgba(4,5,20,.6)) drop-shadow(0 0 6px rgba(243,217,164,.25))}
.cs-v{min-width:1.45em;padding:8px 12px 10px;border-radius:22px;text-align:center;cursor:ns-resize;user-select:none;-webkit-user-select:none;touch-action:none;
 font:500 clamp(60px,11vw,82px)/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums tabular-nums;color:#fff7e8;
 border:1px solid rgba(243,217,164,.3);text-shadow:0 0 18px rgba(243,217,164,.4),0 2px 3px rgba(4,5,20,.6);
 background:radial-gradient(1.3px 1.3px at 16% 20%,rgba(255,255,255,.85),rgba(255,255,255,0) 100%),radial-gradient(1px 1px at 80% 26%,rgba(255,255,255,.7),rgba(255,255,255,0) 100%),
  radial-gradient(1px 1px at 68% 82%,rgba(255,236,200,.7),rgba(255,255,255,0) 100%),radial-gradient(1.2px 1.2px at 26% 74%,rgba(205,212,255,.8),rgba(255,255,255,0) 100%),
  radial-gradient(1px 1px at 46% 12%,rgba(255,255,255,.55),rgba(255,255,255,0) 100%),
  radial-gradient(120% 80% at 50% 0%,rgba(122,110,235,.38),rgba(20,20,60,0) 62%),radial-gradient(90% 60% at 50% 115%,rgba(243,217,164,.24),rgba(20,20,60,0) 70%),
  linear-gradient(180deg,#1d1c4f,#0b0d2c);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.14),inset 0 -12px 22px rgba(4,5,20,.45),0 12px 30px rgba(4,5,20,.5),0 0 30px -8px rgba(140,128,255,.45)}
.cs-v.bouge{border-color:rgba(243,217,164,.8);box-shadow:inset 0 1px 0 rgba(255,255,255,.14),inset 0 -12px 22px rgba(4,5,20,.45),0 12px 30px rgba(4,5,20,.5),0 0 34px -4px rgba(243,217,164,.45)}
.cs-sep{margin:0 2px;font:500 clamp(34px,6vw,46px)/1 'Cormorant Garamond',Georgia,serif;color:var(--gold)}
.cs-ap{display:flex;flex-direction:column;gap:6px;margin-left:8px}
.cs-ap button{appearance:none;min-width:54px;min-height:40px;padding:6px 10px;border-radius:12px;border:1px solid rgba(255,255,255,.14);background:rgba(8,10,30,.45);
 color:var(--muted);font:600 14px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.06em;cursor:pointer}
.cs-ap button[aria-checked=true]{color:#fff7e8;border-color:rgba(var(--acc-rgb),.8);background:rgba(var(--acc-rgb),.3)}
.cs-now{display:flex;align-items:center;gap:7px;margin:12px auto 0;padding:8px 16px;min-height:40px;border-radius:99px;border:1px solid rgba(245,230,189,.32);
 background:rgba(245,230,189,.06);color:#f5e6bd;font:600 13.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer}
.cs-now:hover{background:rgba(245,230,189,.12)}
.cs-now svg{width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.cs-regl{display:flex;flex-wrap:wrap;justify-content:center;gap:14px 26px;margin:20px 0 4px}
.cs-g{display:flex;flex-direction:column;align-items:center;gap:8px}
.cs-g>span{font:600 11px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.cs-seg{display:inline-flex;flex-wrap:wrap;justify-content:center;max-width:100%;padding:3px;border-radius:23px;border:1px solid rgba(255,255,255,.12);background:rgba(8,10,30,.45)}
.cs-seg button{appearance:none;min-height:38px;padding:7px 13px;border:0;border-radius:99px;background:none;color:var(--muted);cursor:pointer;
 font:500 13.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;white-space:nowrap;transition:background .2s,color .2s}
.cs-seg button[aria-checked=true]{color:#fff7e8;background:rgba(var(--acc-rgb),.32)}
.cs-res{margin:24px 0 0}
.cs-res-t{margin:0 0 12px;text-align:center;font:600 11.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.cs-cartes{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.cs-c{--etoiles:radial-gradient(1px 1px at 12% 18%,rgba(255,255,255,.6),rgba(255,255,255,0) 100%),radial-gradient(1px 1px at 88% 24%,rgba(255,255,255,.45),rgba(255,255,255,0) 100%),
  radial-gradient(1.2px 1.2px at 74% 86%,rgba(214,220,255,.5),rgba(255,255,255,0) 100%),radial-gradient(1px 1px at 22% 80%,rgba(255,236,200,.4),rgba(255,255,255,0) 100%);
 appearance:none;display:flex;flex-direction:column;align-items:center;gap:7px;width:100%;height:100%;box-sizing:border-box;padding:16px 10px 15px;
 border-radius:20px;border:1px solid rgba(255,255,255,.12);color:var(--ink);
 background:var(--etoiles),radial-gradient(110% 80% at 50% 0%,rgba(118,112,230,.17),rgba(255,255,255,0) 66%),linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,.01));
 font:inherit;text-align:center;cursor:pointer;transition:border-color .2s,background .2s,box-shadow .2s}
.cs-c:hover{border-color:rgba(var(--acc-rgb),.6)}
.cs-c[aria-pressed=true]{border-color:rgba(243,217,164,.75);
 background:var(--etoiles),radial-gradient(120% 90% at 50% 0%,rgba(243,217,164,.26),rgba(243,217,164,.03) 72%),linear-gradient(180deg,rgba(var(--acc-rgb),.2),rgba(var(--acc-rgb),.05));
 box-shadow:0 12px 34px -6px rgba(243,217,164,.22),inset 0 1px 0 rgba(255,246,220,.18)}
.cs-c[data-n="4"]{--n:4}.cs-c[data-n="5"]{--n:5}.cs-c[data-n="6"]{--n:6}
.cs-cy{display:inline-flex;align-items:center;gap:8px;font:600 11px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}
.cs-cy::before{content:"";flex:none;width:calc(var(--n,5) * 9px);height:9px;filter:drop-shadow(0 0 3px rgba(170,180,255,.55));
 background:radial-gradient(circle at 42% 38%,#fff 0 .9px,#e4e2ff 1.6px,rgba(170,176,255,.75) 2.6px,rgba(150,160,255,0) 4.2px) 0 50%/9px 9px repeat-x}
.cs-c[aria-pressed=true] .cs-cy::before{filter:drop-shadow(0 0 4px rgba(243,217,164,.75));
 background-image:radial-gradient(circle at 42% 38%,#fff 0 .9px,#fff1cc 1.6px,rgba(232,196,128,.85) 2.6px,rgba(243,217,164,0) 4.2px)}
.cs-h{font:500 clamp(31px,4.4vw,40px)/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums;color:#fff7e8;white-space:nowrap}
.cs-d{font-size:13.5px;line-height:1.3;color:var(--muted)}
.cs-b{display:inline-flex;align-items:center;gap:5px;padding:5px 10px;white-space:nowrap;border-radius:99px;font:600 11.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;
 color:var(--dim);border:1px solid rgba(255,255,255,.12)}
.cs-b.ok{color:#f5e6bd;border-color:rgba(245,230,189,.4);background:rgba(245,230,189,.08)}
.cs-b.ok::before{content:"";width:7px;height:7px;border-radius:50%;background:radial-gradient(circle at 38% 35%,#fff,#f5e6bd 45%,#c9a15a);box-shadow:0 0 8px rgba(245,230,189,.9)}
.cs-plage{margin:12px 0 0;text-align:center;font-size:14px;line-height:1.5;color:var(--dim)}
.cs-cy{white-space:nowrap}
.cs-rap{display:grid;justify-items:center;gap:8px;margin:14px 0 0}
.cs-rapb{gap:8px;min-height:44px;padding:0 18px;font-size:14px}
.cs-rapb svg{flex:none;width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.cs-rap-p{margin:0;max-width:34em;text-align:center;font-size:13.5px;line-height:1.5;color:var(--dim)}
.cs-rap-p:empty{display:none}
.cs-nuit{position:relative;margin:18px 0 0;border-radius:22px;overflow:hidden;border:1px solid rgba(var(--acc-rgb),.25);background:#0b0e2a;min-height:150px;
 box-shadow:0 18px 40px -20px rgba(4,5,20,.9),inset 0 0 0 1px rgba(255,255,255,.03)}
.cs-nuit svg{position:relative;display:block;width:100%;height:auto}
.cs-peint{position:absolute;left:0;top:0;width:100%;height:100%;display:block}
.cs-peinte rect[fill="url(#cs-ciel)"],.cs-peinte rect[fill="url(#cs-voile)"]{fill:transparent}
.cs-peinte .cs-et,.cs-peinte circle[fill="url(#cs-halo)"],.cs-peinte circle[fill="#ffd7a1"],.cs-peinte circle[cy="28"],.cs-peinte path[fill="#f5e6bd"]{display:none}
.cs-peinte rect[fill="#070920"]{fill:#05061a;fill-opacity:.42}
.cs-peinte line[stroke-dasharray="2 4"]{stroke:rgba(205,210,255,.13)}
.cs-peinte .cs-tl{paint-order:stroke;stroke:rgba(6,7,26,.55);stroke-width:2.6px;stroke-linejoin:round}
.cs-peinte .cs-tl.cs-num{fill:#211c4c;stroke:none;font-size:10.5px;font-weight:700}
.cs-pouls{pointer-events:none}
.cs-et{fill:#f6ecd2;animation:cs-scint 5s ease-in-out infinite}
@keyframes cs-scint{0%,100%{opacity:.25}50%{opacity:.95}}
.cs-tl{font:600 11px 'Avenir Next','Segoe UI',system-ui,sans-serif;fill:rgba(236,232,255,.62);letter-spacing:.04em}
.cs-tl.fort{fill:#fff7e8;font-size:12px}
.cs-tl.or{fill:#f5e6bd}
.cs-vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap}
.cs-note{display:flex;gap:12px;align-items:flex-start;margin:16px 0 0;padding:13px 16px;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.3);
 background:rgba(var(--acc-rgb),.06);font-size:14.5px;line-height:1.55;color:var(--ink)}
.cs-note img{flex:none;display:block;width:28px;height:28px;margin:-3px 0 0 -4px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.45))}
.cs-sieste{display:flex;gap:14px;align-items:center;margin:14px 0 0;padding:14px 16px;border-radius:18px;border:1px solid rgba(245,230,189,.22);
 background:linear-gradient(100deg,rgba(245,230,189,.08),rgba(245,230,189,.01))}
.cs-sieste .cs-si{flex:0 0 44px;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;
 background:radial-gradient(circle at 50% 55%,rgba(245,230,189,.26),rgba(245,230,189,0) 70%)}
.cs-sieste .cs-si img{display:block;width:50px;height:50px;max-width:none;margin:-3px;filter:drop-shadow(0 3px 4px rgba(0,0,0,.5))}
.cs-sieste b{display:block;font:600 18px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.cs-sieste p{margin:2px 0 0;font-size:14px;line-height:1.5;color:var(--muted)}
.cs-sieste a{flex:none;margin-left:auto;padding:9px 14px;border-radius:99px;border:1px solid rgba(245,230,189,.45);color:#f5e6bd;text-decoration:none;
 font:600 13px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;white-space:nowrap}
.cs-sieste a:hover{background:rgba(245,230,189,.1)}
@media(max-width:560px){
 .cs-cartes{grid-template-columns:minmax(0,1fr);gap:8px}
 .cs-c{display:grid;grid-template-columns:auto 1fr auto;grid-template-areas:"h h b" "cy d d";align-items:center;gap:7px 10px;padding:13px 16px 14px;text-align:left}
 .cs-h{grid-area:h;font-size:33px}.cs-cy{grid-area:cy}.cs-d{grid-area:d}.cs-b{grid-area:b;justify-self:end;white-space:normal;text-align:center;line-height:1.15}
 .cs-fl{width:60px}
 .cs-sieste{flex-wrap:wrap}.cs-sieste a{flex:0 1 auto;margin-left:58px;white-space:normal;text-align:center}}
/* AM et PM sous l'heure : à côté, ils sortaient de la carte avec un texte agrandi */
@media(max-width:430px){.cs-picker{flex-wrap:wrap}.cs-ap{flex:1 0 100%;flex-direction:row;justify-content:center;margin:10px 0 0}}
/* texte agrandi sur un petit téléphone : l'heure et sa pastille, puis les cycles, puis la durée, chacun sur sa ligne */
@media(max-width:359px){.cs-v{font-size:54px}.cs-seg button{padding:7px 10px}.cs-c{grid-template-columns:auto minmax(0,1fr);grid-template-areas:"h b" "cy cy" "d d"}.cs-sieste a{margin-left:0}}
@media(prefers-reduced-motion:reduce){.cs-et{animation:none;opacity:.7}.cs-tab,.cs-c,.cs-seg button,.cs-fl{transition:none}}
""" + pd.CSS

# Dégradés partagés (flèches dorées, montre à gousset) : un seul <svg> caché en tête du widget
DEFS = ('<svg class="cs-defs" aria-hidden="true" focusable="false"><defs>'
        '<linearGradient id="cs-gor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3d2"/><stop offset=".55" stop-color="#e9c47c"/>'
        '<stop offset="1" stop-color="#a7783a"/></linearGradient>'
        '<radialGradient id="cs-boitier" cx="34%" cy="30%" r="78%"><stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#e3b96a"/>'
        '<stop offset="1" stop-color="#7d551c"/></radialGradient>'
        '<radialGradient id="cs-cadran" cx="40%" cy="34%" r="72%"><stop offset="0" stop-color="#fffdf7"/><stop offset="1" stop-color="#e6d8b8"/></radialGradient>'
        '</defs></svg>')
# Flèches du sélecteur : chevrons pleins en or, arrondis
FLECHE_H = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.3 15.1L12 7.4l7.7 7.7a1.35 1.35 0 0 1-1.9 1.9L12 11.2l-5.8 5.8a1.35 1.35 0 0 1-1.9-1.9z" '
            'fill="url(#cs-gor)"/><path d="M6.4 14.3L12 8.7" stroke="rgba(255,250,235,.7)" stroke-width=".7" stroke-linecap="round"/></svg>')
FLECHE_B = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4.3 8.9L12 16.6l7.7-7.7a1.35 1.35 0 0 0-1.9-1.9L12 12.8 6.2 7a1.35 1.35 0 0 0-1.9 1.9z" '
            'fill="url(#cs-gor)"/><path d="M6.4 9.7L12 15.3" stroke="rgba(255,250,235,.55)" stroke-width=".7" stroke-linecap="round"/></svg>')
# « Maintenant » : une montre à gousset dorée (anneau, couronne, cadran crème, aiguilles)
HORLOGE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="3.3" r="1.8" fill="none" stroke="url(#cs-boitier)" stroke-width="1.3"/>'
           '<rect x="10.8" y="4.5" width="2.4" height="2.3" rx=".6" fill="#c8994c"/><circle cx="12" cy="14" r="8.7" fill="url(#cs-boitier)"/>'
           '<circle cx="12" cy="14" r="6.8" fill="url(#cs-cadran)"/><circle cx="12" cy="14" r="6.8" fill="none" stroke="rgba(125,85,28,.45)" stroke-width=".5"/>'
           '<path d="M12 8.5v.9M12 18.6v.9M6.5 14h.9M16.6 14h.9" stroke="#9c7a45" stroke-width=".8" stroke-linecap="round"/>'
           '<path d="M12 14V9.9M12 14l2.9 1.7" stroke="#2d2216" stroke-width="1.15" stroke-linecap="round"/><circle cx="12" cy="14" r=".9" fill="#2d2216"/>'
           '<ellipse cx="9.6" cy="10.6" rx="2.2" ry="1.1" fill="#fff" opacity=".45" transform="rotate(-32 9.6 10.6)"/></svg>')

# « Me le rappeler chaque soir » : une clochette dorée (corps en or, battant, reflet)
CLOCHE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="2.9" r="1.2" fill="#e3b96a"/>'
          '<path d="M12 3.6c-3.3 0-5.6 2.5-5.6 5.9v3.4c0 1.2-.5 2.3-1.4 3.1l-.6.5c-.4.4-.1 1.1.4 1.1h14.4c.5 0 .8-.7.4-1.1l-.6-.5'
          'c-.9-.8-1.4-1.9-1.4-3.1V9.5c0-3.4-2.3-5.9-5.6-5.9z" fill="url(#cs-boitier)"/>'
          '<path d="M9.5 18.5a2.5 2.5 0 0 0 5 0z" fill="#a7783a"/>'
          '<ellipse cx="9.5" cy="8.6" rx="1.3" ry="2.7" fill="#fff" opacity=".38" transform="rotate(18 9.5 8.6)"/></svg>')

# Images de l'app (assets/outils/calcsommeil/, fabriquer_images.py) : chat de la sieste, sablier de la note
IMG_ALT = {
    'chat': {'fr': 'Chat endormi en boule sur un coussin rouge brodé, pour la sieste',
             'en': 'Cat curled up asleep on an embroidered red cushion, for a nap',
             'es': 'Gato dormido hecho un ovillo sobre un cojín rojo bordado, para la siesta'},
    'sablier': {'fr': 'Sablier de bois et de laiton au sable doré, pour la durée d’un cycle',
                'en': 'Wood and brass hourglass with golden sand, for the length of a cycle',
                'es': 'Reloj de arena de madera y latón con arena dorada, para la duración de un ciclo'},
}
IMG_TITRE = {
    'chat': {'fr': 'Une sieste de 20 minutes', 'en': 'A 20-minute nap', 'es': 'Una siesta de 20 minutos'},
    'sablier': {'fr': 'Durée d’un cycle de sommeil', 'en': 'Length of a sleep cycle', 'es': 'Duración de un ciclo de sueño'},
}


def image(c, cle, fichier, t1, t2, affiche):
    b = '/assets/outils/calcsommeil/' + fichier
    return (f'<img src="{b}-{t1}.webp" srcset="{b}-{t1}.webp {t1}w, {b}-{t2}.webp {t2}w" sizes="{affiche}px" width="{affiche}" height="{affiche}" '
            f'alt="{c.E(IMG_ALT[cle][c.lang])}" title="{c.E(IMG_TITRE[cle][c.lang])}" loading="lazy" decoding="async" data-nosm>')


def heure(t, lang, o):
    """Une heure (minutes depuis minuit) écrite comme sur la page : « 22 h 45 » (fr), « 22:45 » (es), « 10:45 PM » (en)."""
    t %= 1440; h, m = divmod(t, 60)
    if lang == 'en':
        return f'{(h % 12) or 12}:{m:02d} {"AM" if h < 12 else "PM"}'
    if lang == 'fr':
        return f'{h} h {m:02d}'
    return f'{h}:{m:02d}'


def duree(mn, o):
    h, m = divmod(mn, 60)
    return (o['d_hm'] if m else o['d_h']).replace('{h}', str(h)).replace('{m}', f'{m:02d}')


def cartes(c):
    """Les trois cartes du réglage de départ (lever à 7 h, adulte, 15 min) : la page a du contenu même avant le script."""
    o, E = c.o, c.E
    lo, hi = AGES['adulte']
    out = ''
    for n in sorted(CYCLES, reverse=True):
        d = n * CYCLE
        t = LEVER - d - 15
        ok = lo <= d <= hi
        b = o['badges']['plage'] if ok else (o['badges']['courte'] if d < lo else o['badges']['longue'])
        out += (f'<li><button type="button" class="cs-c" data-n="{n}" aria-pressed="{"true" if n == 5 else "false"}">'
                f'<span class="cs-cy">{E(o["cycles"].replace("{n}", str(n)))}</span><b class="cs-h">{E(heure(t, c.lang, o))}</b>'
                f'<span class="cs-d">{E(o["sommeil"].replace("{d}", duree(d, o)))}</span>'
                f'<span class="cs-b{" ok" if ok else ""}">{E(b)}</span></button></li>')
    return out


def widget(c):
    o, E = c.o, c.E
    en = c.lang == 'en'
    h0, m0 = divmod(LEVER, 60)
    hv = (h0 % 12) or 12 if en else h0
    col = lambda k, v, mn, mx, lab, plus, moins: (
        f'<div class="cs-col"><button type="button" class="cs-fl" data-pas="{k}+" tabindex="-1" aria-label="{E(plus)}">{FLECHE_H}</button>'
        f'<div class="cs-v" data-v="{k}" role="spinbutton" tabindex="0" aria-label="{E(lab)}" aria-valuemin="{mn}" aria-valuemax="{mx}" aria-valuenow="{v}">'
        f'{v:02d}</div><button type="button" class="cs-fl" data-pas="{k}-" tabindex="-1" aria-label="{E(moins)}">{FLECHE_B}</button></div>')
    picker = (col('h', hv, 1 if en else 0, 12 if en else 23, o['heures'], o['plus_h'], o['moins_h'])
              + f'<span class="cs-sep" aria-hidden="true">{"h" if c.lang == "fr" else ":"}</span>'
              + col('m', m0, 0, 55, o['minutes'], o['plus_m'], o['moins_m']))
    if en:
        picker += (f'<div class="cs-ap" role="radiogroup" aria-label="{E(o["ampm"])}">'
                   '<button type="button" role="radio" data-ap="am" aria-checked="true">AM</button>'
                   '<button type="button" role="radio" data-ap="pm" aria-checked="false">PM</button></div>')
    seg = lambda cle, items, cur: (f'<div class="cs-seg" role="radiogroup" aria-label="{E(o[cle + "_t"])}">'
                                   + ''.join(f'<button type="button" role="radio" data-{cle}="{k}" aria-checked="{"true" if k == cur else "false"}">{E(t)}</button>'
                                             for k, t in items) + '</div>')
    regl = (f'<div class="cs-regl"><div class="cs-g"><span aria-hidden="true">{E(o["age_t"])}</span>{seg("age", [(k, o["ages"][k]) for k in AGES], "adulte")}</div>'
            f'<div class="cs-g"><span aria-hidden="true">{E(o["lat_t"])}</span>{seg("lat", [(str(n), o["lat"].replace("{n}", str(n))) for n in LATENCES], "15")}</div></div>')
    tabs = (f'<div class="cs-tabs" role="tablist" aria-label="{E(o["aria"])}">'
            f'<button type="button" class="cs-tab" role="tab" id="cs-t-lever" data-mode="lever" aria-selected="true" aria-controls="cs-p">{E(o["onglets"][0])}</button>'
            f'<button type="button" class="cs-tab" role="tab" id="cs-t-coucher" data-mode="coucher" aria-selected="false" aria-controls="cs-p" tabindex="-1">{E(o["onglets"][1])}</button></div>')
    sieste = (f'<div class="cs-sieste"><span class="cs-si">{image(c, "chat", "chat-sieste-coussin", 44, 88, 50)}</span><div><b>{E(o["sieste_t"])}</b><p>{E(o["sieste_p"])}</p></div>'
              f'<a href="{c.chemin("minuteur") or MINUTEUR[c.lang]}#25">{E(o["sieste_b"])}</a></div>')
    return (f'<div class="cs" data-cs>{DEFS}{tabs}<div class="cs-p" id="cs-p" role="tabpanel" aria-labelledby="cs-t-lever">'
            f'<p class="cs-q" data-q>{E(o["q_lever"])}</p><div class="cs-picker" role="group" aria-label="{E(o["q_lever"])}">{picker}</div>'
            f'<button type="button" class="cs-now" data-now hidden>{HORLOGE}{E(o["maintenant"])}</button>{regl}'
            f'<div class="cs-res"><p class="cs-res-t" data-res-t>{E(o["res_lever"])}</p><ol class="cs-cartes">{cartes(c)}</ol>'
            f'<p class="cs-plage" data-plage>{E(o["plages"]["adulte"])}</p>'
            f'<div class="cs-rap"><button type="button" class="ot-btn2 cs-rapb">{CLOCHE}{E(o["rappel"])}</button>'
            '<p class="cs-rap-p" aria-live="polite"></p></div></div>'
            f'<div class="cs-nuit" data-nuit></div><p class="cs-vh" data-resume aria-live="polite"></p>'
            f'<p class="cs-note">{image(c, "sablier", "sablier-cycles-sommeil", 28, 56, 28)}<span>{E(o["note"])}</span></p>{sieste}</div></div>')


def apres(c):
    """18-12 : sous la carte, dans la section de l'outil : les méditations pour s'endormir et les mondes (pour_dormir.py)."""
    return pd.html(c, c.bloc_app(c.o['app_b'], 'outil'))


def donnees(c):
    o = c.o
    k = ('q_lever', 'q_coucher', 'res_lever', 'res_coucher', 'cycles', 'sommeil', 'd_h', 'd_hm', 'badges', 'plages', 'resume_lever', 'resume_coucher',
         'tl_coucher', 'tl_reveil', 'tl_endormir', 'nuit_aria', 'heures', 'minutes', 'rappel_ok', 'rappel_titre', 'rappel_fichier')
    return {'calcsommeil': {'cycle': CYCLE, 'cycles': list(CYCLES), 'ages': {a: list(v) for a, v in AGES.items()}, 'lever': LEVER,
                            'h12': c.lang == 'en', 'lang': c.lang, 'textes': {x: o[x] for x in k}}}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Any', 'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}, pd.ld(c)]
