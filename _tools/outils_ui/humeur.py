# -*- coding: utf-8 -*-
"""Météo des émotions (08-12-2026) : la personne choisit son temps intérieur (8 ciels dessinés en SVG, animés tout doucement),
précise l'émotion (30 mots, ceux du ciel choisi d'abord), règle l'intensité (le ciel réagit au curseur) et dit ce dont elle a
besoin. Elle reçoit un petit programme en 3 temps : maintenant (1 minute de souffle ici, ou un outil du site), aujourd'hui
(un geste simple : les conseils de l'Oracle de l'app), ce soir (trois séances de l'app, comme les trois cartes de l'Oracle).
Historique de la semaine dans ce navigateur (bande de petites météos), partage pudique (le ciel seul, jamais l'émotion).

Repris de l'app (~/MindExplorerOffline, sans la modifier) : familles de l'Oracle et leurs séances (src/lib/oracleFamilles.ts),
leurs messages (réécrits sans accord de genre quand il le fallait), conseils du jour par thème (src/data/oracleConseilsTextes.ts,
THEMES et FAMILLE_THEME). Séances : seulement des id du catalogue (~/Documents/outils-meditadream-0812/catalogue.txt).
Script : assets/outils/humeur.js. Textes : _tools/outils/humeur_<langue>.json (clé « outil »)."""

JS = ['commun', 'humeur']

CIELS = ['soleil', 'eclaircies', 'arcenciel', 'nuages', 'brouillard', 'pluie', 'orage', 'vent']

# Mots proposés d'abord pour chaque ciel (les autres restent à un clic, « Voir d'autres mots »)
SUGG = {
    'soleil': ['joie', 'enthousiasme', 'fierte', 'gratitude', 'tendresse', 'serenite'],
    'eclaircies': ['soulagement', 'espoir', 'serenite', 'curiosite', 'gratitude', 'nostalgie'],
    'arcenciel': ['emerveillement', 'gratitude', 'soulagement', 'joie', 'tendresse', 'espoir'],
    'nuages': ['fatigue', 'ennui', 'nostalgie', 'deception', 'doute', 'decouragement', 'vide'],
    'brouillard': ['confusion', 'doute', 'vide', 'fatigue', 'inquietude', 'solitude'],
    'pluie': ['tristesse', 'chagrin', 'deception', 'solitude', 'culpabilite', 'decouragement'],
    'orage': ['colere', 'frustration', 'stress', 'tropplein', 'angoisse', 'peur'],
    'vent': ['agitation', 'inquietude', 'stress', 'tropplein', 'frustration', 'enthousiasme'],
}

# 30 émotions : (thème du conseil du jour, lourde, positive, outil « me calmer », séances de l'app, la plus juste d'abord).
# Séances : familles de l'Oracle de l'app (stress, tristesse, colère, peur, joie, gratitude…), limitées au catalogue.
EMOS = {
    'joie': ('joie', 0, 1, None, ['croiss03', '4minut03', '4minut02', 'guides01', 'lieux07']),
    'serenite': ('calme', 0, 1, None, ['4minut05', 'lieux02', 'corps05', 'guides05', 'corps01']),
    'gratitude': ('gratitude', 0, 1, None, ['croiss03', '4minut03', 'tradi04', 'guides01', 'cons06']),
    'enthousiasme': ('joie', 0, 1, None, ['chi04', 'chi03', 'croiss03', 'croiss07']),
    'fierte': ('estime', 0, 1, None, ['croiss09', 'croiss03', '4minut03', 'croiss07']),
    'tendresse': ('relations', 0, 1, None, ['croiss04', 'cons06', 'croiss02', 'tradi03']),
    'soulagement': ('calme', 0, 1, None, ['4minut05', 'corps05', 'lieux02', 'croiss03']),
    'espoir': ('motivation', 0, 1, None, ['croiss07', 'consci07', '4minut10', 'guides02']),
    'curiosite': ('nature', 0, 1, None, ['appren07', 'miniav02', 'visual02', 'tradi05']),
    'emerveillement': ('nature', 0, 1, None, ['lieux07', 'lieux04', 'tradi05', 'lieux06']),
    'fatigue': ('fatigue', 0, 0, None, ['4minut05', 'corps04', 'chi01', 'corpsc01', '4minut10']),
    'ennui': ('motivation', 0, 0, None, ['4minut10', 'appren07', 'miniav02', 'chi04']),
    'nostalgie': ('tristesse', 0, 0, None, ['4minut02', 'miniav01', 'consci04', 'croiss01']),
    'doute': ('estime', 0, 0, None, ['croiss08', 'croiss09', '4minut07', 'consci07']),
    'confusion': ('pensees', 0, 0, None, ['appren03', 'appren05', 'buddhi03', 'croiss08']),
    'vide': ('tristesse', 1, 0, None, ['4minut01', 'croiss01', 'croiss02', 'consci06']),
    'decouragement': ('motivation', 1, 0, None, ['4minut10', '4minut09', 'croiss07', 'croiss09']),
    'tristesse': ('tristesse', 1, 0, None, ['croiss01', '4minut08', 'croiss02', '4minut02', 'cons06']),
    'chagrin': ('blessures', 1, 0, None, ['croiss01', '4minut08', 'croiss05', 'ombre01']),
    'deception': ('tristesse', 0, 0, None, ['4minut08', 'croiss01', 'croiss05']),
    'solitude': ('solitude', 1, 0, None, ['croiss04', 'cons06', 'croiss02', 'ombre07']),
    'culpabilite': ('culpabilite', 1, 0, None, ['ombre04', 'ombre01', 'croiss05', 'tradi10']),
    'inquietude': ('peur', 0, 0, 'respiration', ['4minut04', '4minut01', 'ombre03', 'croiss08']),
    'stress': ('stress', 0, 0, 'respiration', ['4minut04', '4minut05', 'corps01', '4minut01', 'guides05']),
    'tropplein': ('stress', 1, 0, 'respiration', ['4minut04', '4minut01', 'corps01', '4minut05']),
    'angoisse': ('peur', 1, 0, 'respiration', ['corps07', '4minut04', '4minut01', 'corps01']),
    'peur': ('peur', 1, 0, 'respiration', ['ombre03', '4minut01', 'buddhi08', 'shaman03']),
    'colere': ('colere', 0, 0, 'jacobson', ['4minut06', 'croiss05', 'ombre01', 'buddhi02']),
    'frustration': ('colere', 0, 0, 'jacobson', ['4minut06', '4minut04', 'tradi07', 'chi03']),
    'agitation': ('pensees', 0, 0, 'respiration', ['4minut04', 'appren05', 'chi03', 'buddhi03']),
}

# Besoins : outil du site pour « maintenant », rythme de la minute de souffle (inspire, expire en s), séances de l'app
BESOINS = {
    'calmer': ('respiration', [4, 6], ['4minut04', '4minut05', 'corps01', 'corps07', '4minut06', 'lieux02']),
    'comprendre': ('bodyscan', [5, 5], ['croiss01', 'appren03', 'appren05', 'ombre06', 'buddhi03', 'tradi01']),
    'reconforter': ('sons', [4, 6], ['croiss02', 'guides03', 'tradi07', 'ombre05', 'corps05', 'cons06']),
    'energie': ('sphere', [3, 3], ['chi01', 'corpsc01', '4minut10', 'chi04', 'chi03', '4minut01']),
    'savourer': ('minuteur', [5, 5], ['croiss03', '4minut03', '4minut02', 'guides01', 'lieux07', 'tradi04']),
}

# Adresses des autres outils (plan.json, clé « url ») : servent tant que l'outil n'est pas encore construit
PLAN = {
    'sphere': {'fr': '/fr/outils/inspirer-expirer.html', 'en': '/en/tools/breathing-bubble.html', 'es': '/es/herramientas/inhala-exhala.html'},
    'sons': {'fr': '/fr/outils/bruit-blanc-sons-relaxants.html', 'en': '/en/tools/white-noise-nature-sounds.html', 'es': '/es/herramientas/ruido-blanco-sonidos-relajantes.html'},
    'bodyscan': {'fr': '/fr/outils/body-scan-guide.html', 'en': '/en/tools/guided-body-scan.html', 'es': '/es/herramientas/body-scan-guiado.html'},
    'jacobson': {'fr': '/fr/outils/relaxation-musculaire-progressive.html', 'en': '/en/tools/progressive-muscle-relaxation.html', 'es': '/es/herramientas/relajacion-muscular-progresiva.html'},
    'minuteur': {'fr': '/fr/outils/minuteur-en-ligne.html', 'en': '/en/tools/meditation-timer-online.html', 'es': '/es/herramientas/temporizador-online.html'},
}
SUFFIXE = {'minuteur': '#3'}
# Teinte de chaque ciel (la même que dans humeur.js) : halo des cartes et du widget
TEINTE = {'soleil': '243,200,110', 'eclaircies': '240,186,120', 'arcenciel': '206,164,240', 'nuages': '168,180,204',
          'brouillard': '190,186,214', 'pluie': '118,160,226', 'orage': '152,118,226', 'vent': '130,204,190'}   # le minuteur lit « #3 » : 3 minutes

CSS = """
.hu{position:relative;max-width:900px;margin:0 auto}
.hu-defs{position:absolute;width:0;height:0;overflow:hidden}
.hu-top{display:flex;align-items:center;gap:12px;margin:0 0 6px;min-height:42px}
.hu-ret{flex:none;width:42px;height:42px;border:1px solid var(--line);border-radius:50%;background:none;color:var(--ink);cursor:pointer;font-size:18px;line-height:1}
.hu-ret:hover{border-color:var(--gold);color:var(--gold)}
.hu-ret[hidden]{display:inline-flex!important;visibility:hidden}
.hu-pas{display:flex;gap:6px;list-style:none;margin:0;padding:0;flex:1;min-width:0}
.hu-pas li{flex:1;height:4px;border-radius:99px;background:rgba(255,255,255,.12);transition:background .3s}
.hu-pas li.on{background:linear-gradient(90deg,#b8934f,#F3D9A4)}
.hu-n{flex:none;font-size:13.5px;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.hu-e{outline:none;animation:hu-entre .45s ease both}
@keyframes hu-entre{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.hu-q{text-align:center;margin:10px 0 0}
.hu-q .ot-h{margin:0 0 6px}
.hu-aide{margin:0 auto;max-width:52ch;font-size:15px;line-height:1.5;color:var(--dim);text-align:center}
.hu fieldset{border:0;margin:0;padding:0;min-width:0}
.hu legend{padding:0;width:100%}
/* ciels */
.hu-ciels{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:20px 0 0}
.hu-ciels input,.hu-mots input,.hu-besoins input{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.hu-ciels label{display:flex;flex-direction:column;align-items:center;gap:2px;height:100%;box-sizing:border-box;padding:10px 8px 14px;border:1px solid rgba(255,255,255,.12);border-radius:22px;
 cursor:pointer;background:rgba(255,255,255,.025);text-align:center;transition:border-color .2s,background .2s,transform .2s;-webkit-tap-highlight-color:transparent}
.hu-ciels label:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.06);transform:translateY(-2px)}
.hu-ciels .hu-ciel{width:100%;max-width:132px}
.hu-ciels b{font:600 20px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-ciels small{font-size:13px;line-height:1.35;color:var(--muted)}
.hu-ciels b,.hu-ciels small{display:block}
.hu-ciels label span{display:block;margin-top:4px}
.hu-ciels input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.13);box-shadow:0 0 32px -12px rgba(var(--acc-rgb),.8)}
.hu input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
.hu-ciel{display:block;width:100%;height:auto;aspect-ratio:4/3;overflow:visible}
/* mots */
.hu-tete{display:flex;align-items:center;justify-content:center;gap:10px;margin:4px 0 0}
.hu-tete .hu-ciel{width:64px}
.hu-tete span{font:600 12px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.hu-mots{display:flex;flex-wrap:wrap;justify-content:center;gap:9px;margin:18px auto 0;max-width:660px}
.hu-mots label{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:0 18px;border:1px solid rgba(255,255,255,.16);border-radius:99px;cursor:pointer;
 background:rgba(255,255,255,.03);color:var(--ink);font:500 16px/1.1 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:border-color .15s,background .15s,color .15s;-webkit-tap-highlight-color:transparent}
.hu-mots label:hover{border-color:rgba(var(--acc-rgb),.6);color:#fff7e8}
.hu-mots .s+label{min-height:50px;padding:0 20px;font-size:17px;border-color:rgba(var(--acc-rgb),.45);background:rgba(var(--acc-rgb),.07)}
.hu-mots input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.2);color:#fff7e8}
.hu-autres{display:block;margin:16px auto 0;min-height:44px;padding:0 18px;border:0;border-radius:99px;background:none;color:var(--gold);font:600 14.5px/1 'Avenir Next',sans-serif;cursor:pointer;text-decoration:underline;text-underline-offset:4px}
.hu-mots2{margin-top:10px;padding-top:14px;border-top:1px dashed rgba(255,255,255,.12)}
.hu-mots2 label{min-height:42px;font-size:15px}
/* intensité */
.hu-scene{position:relative;width:min(100%,300px);margin:8px auto 0;isolation:isolate}
.hu-scene::before{content:"";position:absolute;inset:4% 10%;z-index:-1;border-radius:50%;background:radial-gradient(circle,rgba(var(--acc-rgb),.18),rgba(10,10,20,0) 70%)}
.hu-force{max-width:440px;margin:10px auto 0;text-align:center}
.hu-force output{display:block;margin:0 0 6px;font:600 26px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:tabular-nums}
.hu-bornes{display:flex;justify-content:space-between;font-size:13px;color:var(--dim);margin-top:2px}
.hu-cmd{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:20px 0 0}
.hu-cmd .ot-btn{min-width:190px}
/* besoins */
.hu-besoins{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:20px auto 0;max-width:820px}
.hu-besoins label{display:grid;grid-template-columns:44px minmax(0,1fr);gap:12px;align-items:center;height:100%;box-sizing:border-box;min-height:72px;padding:12px 14px;
 border:1px solid rgba(255,255,255,.14);border-radius:18px;cursor:pointer;background:rgba(255,255,255,.03);transition:border-color .15s,background .15s;-webkit-tap-highlight-color:transparent}
.hu-besoins label:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.06)}
.hu-besoins input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.15)}
.hu-besoins i{display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;color:var(--accc);border:1px solid rgba(var(--acc-rgb),.45);
 background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.22),rgba(var(--acc-rgb),.03) 70%)}
.hu-besoins i svg{width:22px;height:22px}
.hu-besoins b{display:block;font:600 19px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-besoins small{display:block;margin-top:2px;font-size:13.5px;line-height:1.35;color:var(--muted)}
/* résultat */
.hu-r{max-width:780px;margin:0 auto}
.hu-r-tete{display:grid;grid-template-columns:minmax(0,220px) minmax(0,1fr);gap:8px 26px;align-items:center}
.hu-r-tete .hu-scene{width:100%;margin:0}
.hu-r-tete .ot-r-h{margin:0 0 6px}
.hu-r-f{margin:0;font-size:15px;color:var(--muted)}
.hu-oracle{margin:22px 0 0;padding:16px 20px;border-left:2px solid var(--gold);border-radius:0 18px 18px 0;background:linear-gradient(90deg,rgba(212,175,106,.1),rgba(212,175,106,.02))}
.hu-oracle p{margin:0 0 6px;font:italic 500 clamp(20px,2.4vw,23px)/1.4 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-oracle cite{font:normal 13px/1.3 'Avenir Next',sans-serif;color:var(--dim)}
.hu-doux{margin:14px 0 0;padding:13px 16px;border-radius:16px;border:1px solid rgba(160,190,255,.38);background:rgba(160,190,255,.08);font-size:15px;line-height:1.55;color:var(--ink)}
.hu-prog{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:12px}
.hu-prog>li{position:relative;padding:16px 18px 16px 64px;border-radius:20px;border:1px solid var(--line);background:linear-gradient(180deg,rgba(255,255,255,.04),rgba(255,255,255,.012))}
.hu-num{position:absolute;left:16px;top:16px;display:flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:50%;border:1px solid rgba(var(--acc-rgb),.6);
 color:var(--accc);font:600 19px/1 'Cormorant Garamond',Georgia,serif;transition:background .3s,color .3s}
.hu-prog>li.fait .hu-num{background:var(--accc);color:#17162d}
.hu-pk{margin:0;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.hu-pk span{letter-spacing:.04em;text-transform:none;font-weight:500;color:var(--dim)}
.hu-pt{display:block;margin:5px 0 6px;font:600 21px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.hu-prog p.hu-pp{margin:0 0 12px;font-size:15.5px;line-height:1.6;color:var(--muted)}
.hu-pb{display:flex;flex-wrap:wrap;gap:8px}
.hu-prog .ot-med{grid-template-columns:1fr;margin-top:4px}
.hu-souffle{display:grid;grid-template-columns:120px minmax(0,1fr);gap:14px;align-items:center;margin:0 0 12px;padding:10px 12px;border-radius:16px;background:rgba(255,255,255,.03);border:1px solid var(--line)}
.hu-souffle .hu-scene{width:120px;margin:0}
.hu-souffle .hu-ciel{transform:scale(var(--s,.86));transition:transform 4s ease-in-out}
.hu-sp{margin:0;font:600 28px/1.1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;min-height:31px}
.hu-sa{margin:4px 0 8px;font-size:14px;line-height:1.45;color:var(--muted)}
.hu-souffle .ot-barre{max-width:220px}
.hu-sem{margin:22px 0 0;padding:14px 16px 12px;border-radius:18px;border:1px solid var(--line);background:rgba(255,255,255,.02)}
.hu-sem-h{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 12px}
.hu-sem-h .ot-k{margin:0}
.hu-sem-h span{font-size:13.5px;color:var(--muted)}
.hu-sem ol{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;list-style:none;margin:12px 0 0;padding:0}
.hu-sem li{display:flex;flex-direction:column;align-items:center;gap:5px;min-width:0}
.hu-sem li span{font:600 12px/1 'Avenir Next',sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
.hu-sem li.auj span{color:var(--gold)}
.hu-sem li .hu-ciel{width:100%;max-width:50px}
.hu-sem li i{display:flex;align-items:center;justify-content:center;width:100%;max-width:50px;aspect-ratio:4/3}
.hu-sem li i::after{content:"";width:7px;height:7px;border-radius:50%;background:rgba(255,255,255,.14)}
.hu-sem li.auj{border-radius:12px;background:rgba(var(--acc-rgb),.08);box-shadow:inset 0 0 0 1px rgba(var(--acc-rgb),.35);padding:6px 0 4px}
.hu-sem p{margin:10px 0 0;font-size:13px;line-height:1.45;color:var(--dim)}
.hu-sem p button{border:0;background:none;padding:0 0 0 4px;min-height:32px;color:var(--gold);font:inherit;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.hu-deja{margin:12px auto 0;max-width:56ch;text-align:center;font-size:14px;color:var(--dim)}
.hu-act{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:22px 0 0}
.hu .ot-r-app{margin-top:24px}
/* atmosphère : le halo du widget prend la couleur du ciel choisi */
.hu{isolation:isolate}
.hu-aura{position:absolute;left:0;right:0;top:-24px;height:460px;z-index:-1;pointer-events:none;opacity:0;transition:opacity 1.2s;
 background:radial-gradient(58% 62% at 50% 0%,rgba(var(--hu-rgb,240,170,70),.22),rgba(var(--hu-rgb,240,170,70),0) 72%)}
.hu[style*="--hu-rgb"] .hu-aura{opacity:1}
.hu-teinte .hu-aura{animation:hu-aube 1.4s ease both}
@keyframes hu-aube{from{opacity:0}to{opacity:1}}
.hu-ciels label{background:radial-gradient(120% 95% at 50% 0%,rgba(var(--t,240,170,70),.11),rgba(255,255,255,.02) 62%)}
.hu-ciels label:hover{background:radial-gradient(120% 95% at 50% 0%,rgba(var(--t,240,170,70),.2),rgba(255,255,255,.03) 66%);border-color:rgba(var(--t,240,170,70),.6)}
.hu-ciels input:checked+label{background:radial-gradient(120% 95% at 50% 0%,rgba(var(--t,240,170,70),.3),rgba(var(--t,240,170,70),.06) 70%);border-color:rgb(var(--t,240,170,70));box-shadow:0 0 34px -10px rgba(var(--t,240,170,70),.75)}
.hu-cmd1 .ot-btn{min-width:170px}
.hu-mots2{flex-basis:100%;display:flex;flex-wrap:wrap;justify-content:center;gap:9px}
.hu-mots2[hidden]{display:none}
.hu-deja button,.hu-sem p button{border:0;background:none;padding:0 0 0 4px;min-height:40px;color:var(--gold);font:inherit;font-weight:600;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.hu-deja button:focus-visible,.hu-sem p button:focus-visible,.hu-autres:focus-visible,.hu-ret:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px;border-radius:6px}
.hu-prog-t{margin:30px 0 10px}
.hu-num svg{width:18px;height:18px}
.hu-prog>li:nth-child(2) .hu-num{color:#F3D9A4;border-color:rgba(243,217,164,.6)}
.hu-prog>li:nth-child(3){background:linear-gradient(180deg,rgba(124,112,230,.11),rgba(255,255,255,.012))}
.hu-prog>li:nth-child(3) .hu-num{color:#cfc8ff;border-color:rgba(176,166,255,.55)}
.hu-prog>li.fait .hu-num{background:var(--accc);border-color:var(--accc);color:#17162d}
.hu-souffle .hu-pb{margin-top:12px}
.hu-sp{transition:opacity .3s}
.hu-r-tete .hu-scene{filter:drop-shadow(0 10px 28px rgba(var(--hu-rgb,240,170,70),.28))}
/* ciels : formes et mouvements (transform et opacité seulement, très lents) */
.hu-ciel .k{transform-box:fill-box;transform-origin:center}
.hu-ray{animation:hu-tour 60s linear infinite}
.hu-halo{animation:hu-pouls 7s ease-in-out infinite}
.hu-der{animation:hu-derive 9s ease-in-out infinite alternate}
.hu-der2{animation:hu-derive 12s ease-in-out infinite alternate-reverse}
.hu-goutte{animation:hu-tombe 1.5s linear infinite}
.hu-ecl{animation:hu-lueur 6s ease-in-out infinite}
.hu-bande{animation:hu-glisse 10s ease-in-out infinite alternate}
.hu-bande:nth-child(2n){animation-duration:13s;animation-direction:alternate-reverse}
.hu-vent{stroke-dasharray:62 26;animation:hu-souffle 3.6s linear infinite}
.hu-feuille{animation:hu-vole 7s ease-in-out infinite}
.hu-eto{animation:hu-scint 3.4s ease-in-out infinite}
.hu-arc path{animation:hu-irise 6s ease-in-out infinite}
.hu-arc path:nth-child(2){animation-delay:.6s}.hu-arc path:nth-child(3){animation-delay:1.2s}.hu-arc path:nth-child(4){animation-delay:1.8s}.hu-arc path:nth-child(5){animation-delay:2.4s}
@keyframes hu-tour{to{transform:rotate(360deg)}}
@keyframes hu-pouls{0%,100%{transform:scale(.9);opacity:.75}50%{transform:scale(1.06);opacity:1}}
@keyframes hu-derive{from{transform:translateX(-4px)}to{transform:translateX(5px)}}
@keyframes hu-tombe{0%{transform:translateY(-6px);opacity:0}20%{opacity:1}80%{opacity:.9}100%{transform:translateY(20px);opacity:0}}
@keyframes hu-lueur{0%,100%{opacity:.5}45%,55%{opacity:1}}
@keyframes hu-glisse{from{transform:translateX(-7px)}to{transform:translateX(7px)}}
@keyframes hu-souffle{to{stroke-dashoffset:-88}}
@keyframes hu-vole{0%{transform:translate(-10px,4px) rotate(0)}50%{transform:translate(10px,-6px) rotate(40deg)}100%{transform:translate(-10px,4px) rotate(0)}}
@keyframes hu-scint{0%,100%{opacity:.25;transform:scale(.7)}50%{opacity:1;transform:scale(1.1)}}
@keyframes hu-irise{0%,100%{opacity:.78}50%{opacity:1}}
.hu-ciel .n2,.hu-ciel .n3,.hu-ciel .n4,.hu-ciel .n5{transition:opacity .6s}
.hu-n1 .n2,.hu-n1 .n3,.hu-n1 .n4,.hu-n1 .n5,.hu-n2 .n3,.hu-n2 .n4,.hu-n2 .n5,.hu-n3 .n4,.hu-n3 .n5,.hu-n4 .n5{opacity:0}
.hu-fixe *{animation:none!important}
@media(max-width:700px){
 .hu-ciels{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:16px}
 .hu-ciels label{padding:6px 8px 12px;border-radius:18px}
 .hu-ciels .hu-ciel{max-width:92px}
 .hu-ciels label span{margin-top:0}
 .hu-ciels b{font-size:19px}
 .hu-ciels small{font-size:12.5px}
 .hu-r-tete{grid-template-columns:110px minmax(0,1fr);gap:4px 14px}
 .hu-prog>li{padding:14px}
 .hu-num{left:14px;top:12px;width:34px;height:34px}
 .hu-pk{display:flex;flex-wrap:wrap;align-items:center;gap:0 6px;min-height:34px;padding-left:46px;margin-bottom:4px}
 .hu-souffle{grid-template-columns:78px minmax(0,1fr);gap:12px;padding:10px}
 .hu-souffle .hu-scene{width:78px}
 .hu-r-tete .ot-k{font-size:10.5px;letter-spacing:.12em}
 .hu-mots label{padding:0 15px;font-size:15.5px}
 .hu-mots .s+label{padding:0 17px;font-size:16.5px}
}
@media(max-width:380px){.hu-ciels b{font-size:18px}.hu-ciels .hu-ciel{max-width:84px}}
@media(prefers-reduced-motion:reduce){.hu-e{animation:none}.hu-ciel *{animation:none!important}.hu-souffle .hu-ciel{transition:none}.hu-ciels label:hover{transform:none}}
"""

# ───────────────────────── dessins ─────────────────────────
DEFS = ('<svg class="hu-defs" aria-hidden="true" focusable="false"><defs>'
        '<radialGradient id="hu-gsol" cx=".45" cy=".4" r=".65"><stop offset="0" stop-color="#FFF6DC"/><stop offset=".5" stop-color="#F3D9A4"/><stop offset="1" stop-color="#CFA35A"/></radialGradient>'
        '<radialGradient id="hu-ghalo"><stop offset="0" stop-color="#F3D9A4" stop-opacity=".55"/><stop offset=".6" stop-color="#F3D9A4" stop-opacity=".12"/><stop offset="1" stop-color="#F3D9A4" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="hu-glune" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#F3D9A4" stop-opacity=".55"/><stop offset="1" stop-color="#F3D9A4" stop-opacity="0"/></radialGradient>'
        '</defs></svg>')

FORME = ('<circle cx="18" cy="24" r="12"/><circle cx="35" cy="15" r="15.5"/><circle cx="53" cy="22.5" r="11.5"/>'
         '<rect x="8" y="21" width="56" height="16" rx="8"/>')


def nuage(x, y, s, fond, ombre, anim='hu-der', cls=''):
    """Un nuage (cercles + rectangle arrondi, boîte 8..64 × 0..37) : ombre décalée dessous, puis la forme."""
    o = f'<g fill="{ombre}" transform="translate(0 3.2)">{FORME}</g>' if ombre else ''
    return (f'<g transform="translate({x} {y}) scale({s})"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>'
            f'<g class="k {anim}">{o}<g fill="{fond}">{FORME}</g></g></g>')


def rayons(cx, cy, r1, r2, n=12, w=3):
    import math
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        out.append(f'<path d="M{cx + r1 * math.cos(a):.1f} {cy + r1 * math.sin(a):.1f}L{cx + r2 * math.cos(a):.1f} {cy + r2 * math.sin(a):.1f}"/>')
    return f'<g class="k hu-ray" stroke="#F3D9A4" stroke-width="{w}" stroke-linecap="round">{"".join(out)}</g>'


def soleil(cx, cy, r, halo):
    return (f'<circle class="k hu-halo" cx="{cx}" cy="{cy}" r="{halo}" fill="url(#hu-ghalo)"/>'
            + rayons(cx, cy, r + 7, r + 15, 12, 3)
            + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#hu-gsol)"/>'
            + f'<circle cx="{cx - r * .32:.1f}" cy="{cy - r * .34:.1f}" r="{r * .28:.1f}" fill="#fff" opacity=".35"/>')


def etoile(x, y, s, cls='', delai=0):
    d = f'M{x} {y - s}L{x + s * .28:.2f} {y - s * .28:.2f}L{x + s} {y}L{x + s * .28:.2f} {y + s * .28:.2f}L{x} {y + s}L{x - s * .28:.2f} {y + s * .28:.2f}L{x - s} {y}L{x - s * .28:.2f} {y - s * .28:.2f}Z'
    return f'<path class="k hu-eto {cls}" d="{d}" fill="#FFF3D6" style="animation-delay:{delai}s"/>'


def gouttes(points, couleur='#9CC8F2', w=2.6):
    """Gouttes de pluie : (x, y, niveau, délai) → la goutte n'apparaît qu'à partir de ce niveau d'intensité."""
    return ''.join(f'<path class="k hu-goutte{" n" + str(n) if n > 1 else ""}" d="M{x} {y}l-1.6 7" stroke="{couleur}" stroke-width="{w}" '
                   f'stroke-linecap="round" style="animation-delay:{d}s"/>' for x, y, n, d in points)


def dessin(cle):
    """Le dessin d'un ciel (viewBox 160 × 120). Les éléments n2…n5 n'apparaissent qu'à partir de ce niveau d'intensité."""
    if cle == 'soleil':
        return (soleil(80, 60, 25, 52)
                + etoile(30, 30, 4.5, 'n3', .4) + etoile(132, 88, 4, 'n4', 1.6) + etoile(126, 26, 3.2, 'n5', 2.4)
                + f'<circle class="n5" cx="80" cy="60" r="56" fill="none" stroke="#F3D9A4" stroke-opacity=".25" stroke-width="1.2"/>')
    if cle == 'eclaircies':
        return (soleil(62, 46, 19, 40)
                + nuage(58, 52, 1.32, '#EEEAFB', '#B9B3DA')
                + nuage(4, 70, .7, '#DCD7F0', None, 'hu-der2', 'n4')
                + etoile(118, 24, 3.6, 'n3', .8))
    if cle == 'arcenciel':
        arcs = ''.join(f'<path d="M{80 - r} 98A{r} {r} 0 0 1 {80 + r} 98" stroke="{c}"/>'
                       for r, c in ((54, '#F2A7B5'), (47, '#F3D9A4'), (40, '#A8E0C2'), (33, '#9CC8F2'), (26, '#C3A9F2')))
        return (f'<g class="hu-arc" fill="none" stroke-width="6" stroke-linecap="round">{arcs}</g>'
                + nuage(4, 76, .78, '#F1EEFC', '#C9C3E6') + nuage(104, 76, .78, '#F1EEFC', '#C9C3E6', 'hu-der2')
                + etoile(30, 34, 4.2, '', .2) + etoile(132, 30, 3.6, 'n3', 1.3) + etoile(80, 22, 3.2, 'n4', 2.2) + etoile(16, 58, 3, 'n5', 2.8))
    if cle == 'nuages':
        return (nuage(52, 18, 1.2, '#A29DC6', '#837EA9', 'hu-der2')
                + nuage(10, 44, 1.45, '#DCD7F0', '#A9A3CC')
                + nuage(92, 62, .85, '#C4BFE0', None, 'hu-der', 'n3')
                + nuage(0, 12, .8, '#8E89B4', None, 'hu-der2', 'n4'))
    if cle == 'brouillard':
        bandes = ''.join(f'<path class="k hu-bande{" " + n if n else ""}" d="M{a} {y}H{b}" opacity="{o}"/>'
                         for a, b, y, o, n in ((26, 124, 50, .6, ''), (42, 142, 64, .5, ''), (16, 112, 78, .55, ''), (52, 138, 92, .45, 'n2'),
                                               (30, 98, 36, .4, 'n3'), (20, 130, 104, .35, 'n4')))
        return (f'<circle cx="108" cy="38" r="30" fill="url(#hu-glune)"/><circle cx="108" cy="38" r="15" fill="#F3D9A4" opacity=".35"/>'
                f'<g stroke="#D6D2EC" stroke-width="7.5" stroke-linecap="round" fill="none">{bandes}</g>')
    if cle == 'pluie':
        pts = [(52, 70, 1, 0), (74, 74, 1, .7), (96, 70, 1, .35), (118, 74, 1, 1.05),
               (63, 86, 2, .5), (107, 88, 2, 1.2), (40, 82, 2, .9),
               (85, 90, 3, .2), (128, 86, 3, .8), (58, 96, 3, 1.3),
               (46, 70, 4, .15), (90, 76, 4, .95), (124, 98, 4, .45),
               (70, 100, 5, 1.1), (100, 98, 5, .3), (36, 94, 5, .65)]
        return (gouttes(pts)
                + nuage(18, 14, 1.62, '#B7B2D6', '#8C87B3')
                + nuage(70, 30, .9, '#8C87B3', None, 'hu-der2', 'n4'))
    if cle == 'orage':
        pts = [(46, 78, 2, .3), (120, 80, 2, .9), (60, 94, 3, .6), (110, 96, 3, 1.2), (36, 92, 4, 0), (130, 94, 4, .45), (52, 104, 5, .8), (122, 106, 5, 1.4)]
        return (gouttes(pts, '#8FB4E0', 2.4)
                + '<path class="k hu-ecl" d="M84 52L70 80H82L74 106L100 72H87L96 52Z" fill="#F3D9A4"/>'
                + '<path class="k hu-ecl n4" d="M118 58L111 72H117L113 84L126 67H120L124 58Z" fill="#F3D9A4" style="animation-delay:2.2s"/>'
                + nuage(16, 10, 1.65, '#6F6A96', '#4E4A73')
                + nuage(84, 26, .8, '#5B5682', None, 'hu-der2', 'n3'))
    if cle == 'vent':
        traits = [('M14 46H94c13 0 17-17 4-19c-8-1-11 7-6 10', '', 0), ('M28 66H118c13 0 16 15 4 17c-8 1-11-6-6-9', '', .9),
                  ('M18 86H86c10 0 13-11 3-13', 'n2', 1.7), ('M56 28H124c9 0 11-10 3-11', 'n3', .5), ('M8 104H70c9 0 11 9 3 11', 'n4', 1.2)]
        t = ''.join(f'<path class="k hu-vent{" " + n if n else ""}" d="{d}" style="animation-delay:-{dl}s"/>' for d, n, dl in traits)
        feuilles = ('<g transform="translate(120 40)"><path class="k hu-feuille" d="M0 0c5-6 13-6 17 0c-4 6-12 6-17 0z" fill="#A8E0C2"/></g>'
                    '<g transform="translate(36 98)" class="n3"><path class="k hu-feuille" d="M0 0c4-5 10-5 13 0c-3 5-9 5-13 0z" fill="#F3D9A4" style="animation-delay:-3s"/></g>')
        return f'<g fill="none" stroke="#CFE3F5" stroke-width="3.2" stroke-linecap="round">{t}</g>{feuilles}'
    return ''


def ciel(cle, cls=''):
    return (f'<svg class="hu-ciel hu-c-{cle}{" " + cls if cls else ""}" viewBox="0 0 160 120" aria-hidden="true" focusable="false">'
            f'{dessin(cle)}</svg>')


ICONES = {
    'calmer': '<path d="M3 9.5c3-3 6-3 9 0s6 3 9 0M3 15.5c3-3 6-3 9 0s6 3 9 0"/>',
    'comprendre': '<circle cx="10.5" cy="10.5" r="6.2"/><path d="M15.2 15.2l5.3 5.3"/>',
    'reconforter': '<path d="M12 20.2s-7.6-4.6-7.6-10.4A4.2 4.2 0 0 1 12 7.2a4.2 4.2 0 0 1 7.6 2.6c0 5.8-7.6 10.4-7.6 10.4z"/>',
    'energie': '<path d="M13.2 2.8L5.4 13.4h5.9l-1.1 7.8 7.9-10.7h-6z"/>',
    'savourer': '<path d="M12 3.2l1.9 5.4 5.6 1.5-5.6 1.6L12 17.2l-1.9-5.5-5.6-1.6 5.6-1.5z"/><path d="M18.5 16.5l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7z"/>',
}


def icone(k):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" '
            f'aria-hidden="true" focusable="false">{ICONES[k]}</svg>')


def outils(c):
    """Adresse de chaque outil cité dans « maintenant » (adresse construite, sinon celle du plan)."""
    out = {}
    for k in ('respiration', 'jacobson', 'sphere', 'bodyscan', 'sons', 'minuteur'):
        h = c.chemin(k) or PLAN.get(k, {}).get(c.lang)
        if h: out[k] = h + SUFFIXE.get(k, '#outil')
    return out


def toutes_seances():
    vus = []
    for v in EMOS.values():
        for m in v[4]:
            if m not in vus: vus.append(m)
    for v in BESOINS.values():
        for m in v[2]:
            if m not in vus: vus.append(m)
    return vus


def widget(c):
    o, E = c.o, c.E
    ciels = ''.join(
        f'<input type="radio" name="hu-ciel" id="hu-c-{k}" value="{k}"><label for="hu-c-{k}" style="--t:{TEINTE[k]}">{ciel(k, "hu-n3")}'
        f'<span><b>{E(o["ciels"][k][0])}</b><small>{E(o["ciels"][k][1])}</small></span></label>' for k in CIELS)
    mots = ''.join(f'<input type="radio" name="hu-emo" id="hu-m-{k}" value="{k}"><label for="hu-m-{k}">{E(o["emos"][k])}</label>' for k in EMOS)
    besoins = ''.join(
        f'<input type="radio" name="hu-besoin" id="hu-b-{k}" value="{k}"><label for="hu-b-{k}"><i>{icone(k)}</i>'
        f'<span><b>{E(o["besoins"][k][0])}</b><small>{E(o["besoins"][k][1])}</small></span></label>' for k in BESOINS)
    seances = ''.join(f'<template data-s="{m}">{c.seances([m])}</template>' for m in toutes_seances() if c.seance(m))
    dessins = ''.join(f'<template data-c="{k}">{ciel(k)}</template>' for k in CIELS)
    return (
        DEFS + '<div class="hu" data-e="ciel"><div class="hu-aura" aria-hidden="true"></div>'
        f'<div class="hu-top"><button type="button" class="hu-ret" aria-label="{E(o["retour"])}" hidden>←</button>'
        '<ol class="hu-pas" aria-hidden="true"><li class="on"></li><li></li><li></li><li></li></ol>'
        f'<span class="hu-n" aria-live="polite">{E(o["etape"].replace("{n}", "1").replace("{t}", "4"))}</span></div>'
        # 1. le ciel
        f'<fieldset class="hu-e" data-e="ciel" tabindex="-1"><legend class="hu-q"><span class="ot-h">{E(o["q_ciel"])}</span></legend>'
        f'<p class="hu-aide">{E(o["q_ciel_aide"])}</p><div class="hu-ciels">{ciels}</div>'
        f'<div class="hu-cmd hu-cmd1"><button type="button" class="ot-btn hu-suite" data-vers="emo" disabled>{E(o["continuer"])}</button></div>'
        '<p class="hu-deja" hidden></p><div class="hu-sem hu-sem0" hidden></div></fieldset>'
        # 2. le mot
        f'<fieldset class="hu-e" data-e="emo" tabindex="-1" hidden><legend class="hu-q"><span class="hu-tete"></span>'
        f'<span class="ot-h">{E(o["q_mot"])}</span></legend><p class="hu-aide">{E(o["q_mot_aide"])}</p>'
        f'<div class="hu-mots">{mots}</div><button type="button" class="hu-autres" aria-expanded="false">{E(o["autres_mots"])}</button>'
        f'<div class="hu-cmd"><button type="button" class="ot-btn hu-suite" data-vers="force" disabled>{E(o["continuer"])}</button></div></fieldset>'
        # 3. l'intensité
        f'<div class="hu-e" data-e="force" tabindex="-1" hidden><p class="hu-q"><span class="ot-h" id="hu-qf">{E(o["q_force"])}</span></p>'
        f'<p class="hu-aide">{E(o["q_force_aide"])}</p><div class="hu-scene hu-scene-f"></div>'
        f'<div class="hu-force"><output class="hu-fv" for="hu-fr" aria-live="polite"></output>'
        f'<input class="ot-range" id="hu-fr" type="range" min="1" max="10" step="1" value="5" style="--v:44.4%" aria-labelledby="hu-qf">'
        f'<div class="hu-bornes" aria-hidden="true"><span>{E(o["force_min"])}</span><span>{E(o["force_max"])}</span></div></div>'
        f'<div class="hu-cmd"><button type="button" class="ot-btn hu-suite" data-vers="besoin">{E(o["continuer"])}</button></div></div>'
        # 4. le besoin
        f'<fieldset class="hu-e" data-e="besoin" tabindex="-1" hidden><legend class="hu-q"><span class="ot-h">{E(o["q_besoin"])}</span></legend>'
        f'<p class="hu-aide">{E(o["q_besoin_aide"])}</p><div class="hu-besoins">{besoins}</div>'
        f'<div class="hu-cmd"><button type="button" class="ot-btn hu-suite" data-vers="res" disabled>{E(o["voir"])}</button></div></fieldset>'
        # 5. le programme (rempli par le script ; bloc de l'app écrit ici)
        f'<section class="hu-e hu-res" data-e="res" tabindex="-1" hidden aria-label="{E(o["res_aria"])}"><div class="hu-r"><div class="hu-r-in"></div>'
        f'<div class="hu-act"><button type="button" class="ot-btn2 hu-partage">{E(o["partager"])}</button>'
        f'<button type="button" class="ot-btn2 hu-refaire">{E(o["refaire"])}</button></div>'
        + c.bloc_app(o['app_fin'], 'resultat') + '</div></section>'
        '<span class="ot-sr hu-dire" role="status" aria-live="polite"></span>'
        f'<div hidden>{dessins}{seances}</div></div>')


def donnees(c):
    o = c.o
    return {
        'humeur': {
            'ciels': CIELS, 'sugg': SUGG,
            'emos': {k: {'th': v[0], 'l': v[1], 'p': v[2], 'cal': v[3], 'ids': [m for m in v[4] if c.seance(m)]} for k, v in EMOS.items()},
            'besoins': {k: {'o': v[0], 'r': v[1], 'ids': [m for m in v[2] if c.seance(m)]} for k, v in BESOINS.items()},
            'outils': outils(c),
            'txt': {k: o[k] for k in ('ciels', 'emos', 'besoins', 'forces', 'messages', 'conseils', 'maintenant', 'souffle_aide')},
        },
        't': {k: o[k] for k in ('etape', 'force_v', 'res_k', 'res_force', 'oracle_cite', 'lourd', 'lourd2', 'prog_t', 'p_now', 'p_now_d', 'p_day',
                                'p_day_d', 'p_eve', 'p_eve_d', 'p_eve_t', 'p_eve_p', 'souffle_b', 'souffle_stop', 'inspire', 'expire',
                                'souffle_fin', 'souffle_encore', 'semaine_t', 'semaine_0', 'semaine_1', 'semaine_n', 'semaine_aide', 'effacer', 'effacer_ok', 'efface', 'jour_ciel', 'revoir',
                                'deja', 'partage', 'autres_mots', 'moins_mots', 'q_mot_aide', 'dire_res', 'ouvrir', 'vide_j')},
    }


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o.get('aria') or c.d.get('h1'), 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Web', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}}]
