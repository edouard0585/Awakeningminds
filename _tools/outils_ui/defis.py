# -*- coding: utf-8 -*-
"""Défi 7, 14 ou 30 jours (11-12-2026) : la personne choisit une durée, un thème (calme, sommeil, gratitude, concentration,
confiance, énergie) et un temps par jour (3, 5, 10 ou 15 min). Elle reçoit un défi complet : une carte par jour (banque de
mini-défis écrite dans chaque langue, progression douce en trois phases), une séance de l'app certains jours, un outil du site
d'autres jours. Grille à cocher et série en cours (flamme) dans ce navigateur, carte à partager (image dessinée dans le
navigateur), rappels d'agenda (.ics fabriqué dans le navigateur, un rappel par jour), bloc « continuer dans l'app » : badges
du Passeport Zen (série de 3, 7 et 30 jours, src/lib/passport.ts) et dragon compagnon (paliers de la page dragon du site :
éclosion à 10 min, jeune dragon à 60, explorateur à 300). Même choix = même défi (tirage à graine).
Script : assets/outils/defis.js. Textes et banque : _tools/outils/defis_<langue>.json (clé « outil »)."""
import json

JS = ['commun', 'defis']
DUREES = [7, 14, 30]
MINUTES = [3, 5, 10, 15]
THEMES = ['calme', 'sommeil', 'gratitude', 'concentration', 'confiance', 'energie']

# Outils du site proposés certains jours, par thème (clés du plan) ; séances de l'app par thème (id du catalogue)
OUTILS_THEME = {
    'calme': ['respiration', 'sphere', 'jacobson', 'sons'],
    'sommeil': ['sons', 'bodyscan', 'jacobson', 'respiration'],
    'gratitude': ['minuteur', 'humeur', 'sphere'],
    'concentration': ['minuteur', 'sphere', 'respiration'],
    'confiance': ['humeur', 'sphere', 'minuteur', 'respiration'],
    'energie': ['sphere', 'respiration', 'minuteur', 'humeur'],
}
SEANCES = {
    'calme': ['4minut05', '4minut04', '4minut01', 'tradi02', 'tradi07', 'corps07', 'cons06', 'corps01', 'lieux02', 'corps05'],
    'sommeil': ['4minut05', '4minut01', 'tradi07', 'corps07', 'corps04', 'corps01', 'corps05', 'corpsc03'],
    'gratitude': ['4minut03', '4minut02', 'tradi04', 'tradi03', 'cons06', 'croiss03', 'croiss04'],
    'concentration': ['4minut04', 'tradi02', 'tradi06', 'tradi01', 'appren04', 'appren02', 'appren03', 'appren05'],
    'confiance': ['4minut07', '4minut09', '4minut10', 'croiss09', 'croiss08', 'croiss06', 'croiss02', 'croiss07'],
    'energie': ['4minut10', '4minut01', 'tradi05', 'tradi07', 'corps04', 'chi01', 'chi03', 'corpsc01'],
}
PLAN = {
    'sphere': {'fr': '/fr/outils/inspirer-expirer.html', 'en': '/en/tools/breathing-bubble.html', 'es': '/es/herramientas/inhala-exhala.html'},
    'sons': {'fr': '/fr/outils/bruit-blanc-sons-relaxants.html', 'en': '/en/tools/white-noise-nature-sounds.html', 'es': '/es/herramientas/ruido-blanco-sonidos-relajantes.html'},
    'bodyscan': {'fr': '/fr/outils/body-scan-guide.html', 'en': '/en/tools/guided-body-scan.html', 'es': '/es/herramientas/body-scan-guiado.html'},
    'jacobson': {'fr': '/fr/outils/relaxation-musculaire-progressive.html', 'en': '/en/tools/progressive-muscle-relaxation.html', 'es': '/es/herramientas/relajacion-muscular-progresiva.html'},
    'minuteur': {'fr': '/fr/outils/minuteur-en-ligne.html', 'en': '/en/tools/meditation-timer-online.html', 'es': '/es/herramientas/temporizador-online.html'},
    'humeur': {'fr': '/fr/outils/meteo-des-emotions.html', 'en': '/en/tools/mood-check-in.html', 'es': '/es/herramientas/como-me-siento-hoy.html'},
}
# Dragon compagnon : paliers tels que la page dragon du site les donne (minutes de méditation dans l'app)
STADES = [('egg', 0, 150), ('hatchling', 10, 200), ('young', 60, 200), ('explorer', 300, 200)]

ICONES = {
    'calme': '<path d="M3 9.5c3-3 6-3 9 0s6 3 9 0M3 15.5c3-3 6-3 9 0s6 3 9 0"/>',
    'sommeil': '<path d="M18.6 14.8A7.6 7.6 0 0 1 9.2 5.4a7.6 7.6 0 1 0 9.4 9.4z"/><path d="M17.2 3.6l.6 1.6 1.6.6-1.6.6-.6 1.6-.6-1.6-1.6-.6 1.6-.6z"/>',
    'gratitude': '<path d="M12 20.2s-7.6-4.6-7.6-10.4A4.2 4.2 0 0 1 12 7.2a4.2 4.2 0 0 1 7.6 2.6c0 5.8-7.6 10.4-7.6 10.4z"/>',
    'concentration': '<circle cx="12" cy="12" r="8.4"/><circle cx="12" cy="12" r="4.6"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/>',
    'confiance': '<path d="M2.8 19.5l6.4-10 3.8 5.6 2.6-3.6 5.6 8z"/><path d="M9.2 9.5V3.8l4.2 1.6-4.2 1.6"/>',
    'energie': '<path d="M13.2 2.8L5.4 13.4h5.9l-1.1 7.8 7.9-10.7h-6z"/>',
}
FLAMME = ('<svg class="df-flamme" viewBox="0 0 32 40" aria-hidden="true" focusable="false"><defs><linearGradient id="df-gf" x1="0" y1="1" x2="0" y2="0">'
          '<stop offset="0" stop-color="#E26A3A"/><stop offset=".55" stop-color="#F2A65A"/><stop offset="1" stop-color="#FCE3A8"/></linearGradient></defs>'
          '<path class="df-f1" fill="url(#df-gf)" d="M16 2c1 7 10 11 10 22a10 10 0 0 1-20 0c0-5 3-8 5-10 0 4 2 6 4 6 3 0 4-3 3-7-1-4-3-6-2-11z"/>'
          '<path class="df-f2" fill="#FFF1D0" d="M16 21c1 2.4 4.4 3.6 4.4 7.6a4.4 4.4 0 0 1-8.8 0c0-2 1-3.4 2.2-4.4 0 1.2.8 2.2 1.8 2.2s1.6-1.8.4-5.4z"/></svg>')

CSS = """
.df{position:relative;max-width:900px;margin:0 auto;isolation:isolate}
.df-aura{position:absolute;left:0;right:0;top:-30px;height:420px;z-index:-1;pointer-events:none;
 background:radial-gradient(56% 60% at 50% 0%,rgba(var(--acc-rgb),.16),rgba(var(--acc-rgb),0) 72%)}
.df [hidden]{display:none!important}
.df fieldset{border:0;margin:0;padding:0;min-width:0}
.df-v{animation:df-entre .45s ease both}
@keyframes df-entre{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.df input[type=radio]{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.df input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
/* composition */
.df-compo{text-align:center}
.df-compo .ot-h{margin:6px 0 6px}
.df-aide{margin:0 auto;max-width:54ch;font-size:15px;line-height:1.5;color:var(--dim)}
.df-f{margin:24px 0 0}
.df-f legend{width:100%;margin:0 0 12px;text-align:center}
.df-durees{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;max-width:620px;margin:0 auto}
.df-durees label{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:112px;padding:12px 8px;border-radius:22px;cursor:pointer;
 border:1px solid rgba(255,255,255,.13);background:radial-gradient(120% 90% at 50% 0%,rgba(var(--acc-rgb),.08),rgba(255,255,255,.02) 62%);transition:border-color .2s,background .2s,transform .2s,box-shadow .2s;-webkit-tap-highlight-color:transparent}
.df-durees b{font:600 50px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums}
.df-durees span{font:600 12px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.df-durees small{font-size:13px;color:var(--muted)}
.df-durees label:hover,.df-themes label:hover,.df-mins label:hover{border-color:rgba(var(--acc-rgb),.6);transform:translateY(-2px)}
.df-durees input:checked+label,.df-themes input:checked+label{border-color:var(--accc);background:radial-gradient(120% 95% at 50% 0%,rgba(var(--acc-rgb),.28),rgba(var(--acc-rgb),.06) 70%);box-shadow:0 0 34px -12px rgba(var(--acc-rgb),.8)}
.df-themes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;max-width:820px;margin:0 auto}
.df-themes label{display:grid;grid-template-columns:44px minmax(0,1fr);gap:12px;align-items:center;height:100%;box-sizing:border-box;min-height:72px;padding:12px 14px;text-align:left;border-radius:18px;cursor:pointer;
 border:1px solid rgba(255,255,255,.13);background:rgba(255,255,255,.03);transition:border-color .2s,background .2s,transform .2s,box-shadow .2s;-webkit-tap-highlight-color:transparent}
.df-ico{display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;color:var(--accc);border:1px solid rgba(var(--acc-rgb),.45);
 background:radial-gradient(circle at 50% 35%,rgba(var(--acc-rgb),.24),rgba(var(--acc-rgb),.03) 70%)}
.df-ico svg{width:22px;height:22px}
.df-themes b{display:block;font:600 19px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-themes small{display:block;margin-top:2px;font-size:13px;line-height:1.35;color:var(--muted)}
.df-mins{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.df-mins label{display:inline-flex;align-items:baseline;justify-content:center;gap:4px;min-width:84px;min-height:48px;padding:10px 18px;box-sizing:border-box;border-radius:99px;cursor:pointer;
 border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.03);color:var(--ink);transition:border-color .15s,background .15s,transform .2s;-webkit-tap-highlight-color:transparent}
.df-mins b{font:600 24px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-mins span{font-size:13px;color:var(--muted)}
.df-mins input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.2)}
.df-go{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px 18px;margin:26px 0 0}
.df-date{display:inline-flex;align-items:center;gap:10px;font-size:14.5px;color:var(--muted)}
.df-date input,.df-heure{min-height:44px;padding:0 12px;border-radius:12px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.05);color:var(--ink);font:500 15px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color-scheme:dark}
.df-date input:focus-visible,.df-heure:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-go .ot-btn{min-width:210px}
.df-reprendre{display:block;margin:14px auto 0;min-height:44px;border:0;background:none;color:var(--gold);font:600 14.5px/1 'Avenir Next',sans-serif;text-decoration:underline;text-underline-offset:4px;cursor:pointer}
/* le défi */
.df-tete{display:grid;grid-template-columns:84px minmax(0,1fr) auto;gap:6px 20px;align-items:center}
.df-medaille{position:relative;display:flex;align-items:center;justify-content:center;width:84px;height:84px;border-radius:50%;color:#fff2dc;
 background:radial-gradient(circle at 50% 30%,rgba(var(--acc-rgb),.55),rgba(var(--acc-rgb),.08) 72%);box-shadow:0 0 0 1px rgba(var(--acc-rgb),.55),0 0 40px -6px rgba(var(--acc-rgb),.7)}
.df-medaille::after{content:"";position:absolute;inset:-7px;border-radius:50%;border:1px dashed rgba(243,217,164,.35)}
.df-medaille svg{width:38px;height:38px}
.df-tete .ot-k{margin:0 0 4px}
.df-tete .ot-r-h{margin:0 0 4px}
.df-sous{margin:0;font-size:15px;color:var(--muted)}
.df-serie{display:flex;flex-direction:column;align-items:center;min-width:86px;text-align:center}
.df-flamme{width:34px;height:42px;overflow:visible;filter:drop-shadow(0 4px 14px rgba(242,140,70,.55))}
.df-f1,.df-f2{transform-box:fill-box;transform-origin:50% 100%}
.df-f1{animation:df-flamme 3.2s ease-in-out infinite}
.df-f2{animation:df-flamme 2.6s ease-in-out infinite reverse;opacity:.9}
@keyframes df-flamme{0%,100%{transform:scale(1,1) skewX(0)}35%{transform:scale(.97,1.05) skewX(-2deg)}70%{transform:scale(1.02,.97) skewX(2deg)}}
.df-serie.zero .df-flamme{filter:grayscale(1);opacity:.35}
.df-serie.zero .df-f1,.df-serie.zero .df-f2{animation:none}
.df-serie b{font:600 30px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;margin-top:2px}
.df-serie span{font-size:12px;line-height:1.3;color:var(--muted);max-width:11ch}
.df-pop{animation:df-pop .6s ease}
@keyframes df-pop{0%{transform:scale(1)}40%{transform:scale(1.18)}100%{transform:scale(1)}}
.df-prog{display:flex;align-items:center;gap:14px;margin:18px 0 0}
.df-prog .ot-barre{flex:1}
.df-prog span{flex:none;font-size:13.5px;color:var(--muted);font-variant-numeric:tabular-nums}
.df-jour{position:relative;margin:20px 0 0;padding:20px 22px 22px;border-radius:24px;border:1px solid rgba(var(--acc-rgb),.35);
 background:linear-gradient(180deg,rgba(var(--acc-rgb),.1),rgba(255,255,255,.015) 60%);box-shadow:0 18px 50px -30px rgba(var(--acc-rgb),.7);transition:border-color .3s,box-shadow .3s}
.df-jour.fait{border-color:rgba(243,217,164,.7);box-shadow:0 18px 60px -26px rgba(243,217,164,.6)}
.df-jh{display:flex;align-items:center;gap:10px}
.df-nav{flex:none;width:42px;height:42px;border-radius:50%;border:1px solid var(--line);background:none;color:var(--ink);font-size:20px;line-height:1;cursor:pointer}
.df-nav:hover:not([disabled]){border-color:var(--gold);color:var(--gold)}
.df-nav[disabled]{opacity:.3;cursor:default}
.df-nav:focus-visible,.df-reprendre:focus-visible,.df-grille button:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-jk{flex:1;margin:0;text-align:center;font:600 12px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.15em;text-transform:uppercase;color:var(--gold)}
.df-jk i{font-style:normal;color:var(--dim);letter-spacing:.06em}
.df-jk i::before{content:"· "}
.df-jt{margin:14px 0 8px;text-align:center;font:600 clamp(25px,3vw,31px)/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.df-jc{margin:0 auto;max-width:56ch;text-align:center;font-size:17px;line-height:1.6;color:var(--ink)}
.df-jx{margin:16px auto 0;max-width:560px}
.df-jx .ot-med{grid-template-columns:1fr}
.df-jx .df-lien{display:flex;justify-content:center}
.df-fin{display:flex;flex-direction:column;align-items:center;gap:8px;margin:18px 0 0}
.df-fait{min-width:220px}
.df-fait[aria-pressed=true]{background:linear-gradient(180deg,#fff3d6,#F3D9A4);color:#1d1a33}
.df-fin small{font-size:13px;color:var(--dim)}
.df-gh{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:6px 14px;margin:26px 0 10px}
.df-gh .ot-k{margin:0}
.df-leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;color:var(--dim)}
.df-leg i{display:inline-block;width:8px;height:8px;margin-right:5px;border-radius:50%;vertical-align:1px}
.df-leg .a{background:#F3D9A4}.df-leg .o{background:rgb(var(--acc-rgb))}
.df-grille{--c:7;--cm:7;display:grid;grid-template-columns:repeat(var(--c),minmax(0,1fr));gap:8px;list-style:none;margin:0 auto;padding:0;max-width:calc(var(--c) * 60px + (var(--c) - 1) * 8px)}
@media (max-width:560px){.df-grille{grid-template-columns:repeat(var(--cm),minmax(0,1fr));gap:6px;max-width:none}
 .df-tete{grid-template-columns:50px minmax(0,1fr) auto;grid-template-areas:"med k serie" "med titre serie" "sous sous sous";gap:2px 12px}
 .df-tt{display:contents}.df-medaille{grid-area:med}.df-tete .df-k{grid-area:k;margin:0}.df .df-titre{grid-area:titre;margin:0}
 .df .df-sous{grid-area:sous;margin-top:10px;padding-top:10px;border-top:1px solid var(--line)}.df-serie{grid-area:serie}
 .df .df-medaille{width:50px;height:50px}.df-medaille::after{inset:-5px}.df .df-medaille svg{width:24px;height:24px}
 .df .df-titre{font-size:24px;line-height:1.15}
 .df-sous{font-size:13.5px;line-height:1.45}
 .df .df-serie{min-width:52px}.df-serie b{font-size:26px}
 .df-jk i{display:block;margin-top:4px;text-transform:none;letter-spacing:.02em;font-size:13px}.df-jk i::before{content:none}}
.df-grille button{position:relative;display:flex;align-items:center;justify-content:center;width:100%;aspect-ratio:1;min-height:44px;padding:0;border-radius:14px;cursor:pointer;
 border:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.025);color:var(--dim);font:600 18px/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums;transition:background .25s,border-color .25s,transform .2s,color .25s}
.df-grille button:hover{border-color:rgba(var(--acc-rgb),.6);color:#fff7e8}
.df-grille .passe{color:var(--muted);border-style:dashed;border-color:rgba(255,255,255,.2)}
.df-grille .auj{color:#fff7e8;border:2px solid #F3D9A4;box-shadow:0 0 18px -4px rgba(243,217,164,.6)}
.df-grille .ok{color:#1d1a33;border-color:transparent;background:linear-gradient(160deg,#fff1d0,rgb(var(--acc-rgb)))}
.df-grille .ok::after{content:"";position:absolute;right:5px;bottom:5px;width:9px;height:5px;border:solid #1d1a33;border-width:0 0 2px 2px;transform:rotate(-45deg)}
.df-grille .sel{transform:translateY(-3px);box-shadow:0 6px 16px -6px rgba(0,0,0,.6),0 0 0 2px rgba(243,217,164,.45)}
.df-grille .k-a::before,.df-grille .k-o::before{content:"";position:absolute;left:50%;top:5px;width:5px;height:5px;margin-left:-2.5px;border-radius:50%}
.df-grille .k-a::before{background:#F3D9A4}.df-grille .k-o::before{background:rgb(var(--acc-rgb))}
.df-grille .ok.k-a::before,.df-grille .ok.k-o::before{background:#1d1a33;opacity:.5}
.df-act{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:24px 0 0}
.df-bloc{margin:22px 0 0;padding:18px 20px;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.025)}
.df-bloc .ot-k{margin:0 0 6px}
.df-bloc p{margin:0;font-size:15px;line-height:1.55;color:var(--muted)}
.df-rl{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin:14px 0 0}
.df-rl label{display:inline-flex;align-items:center;gap:10px;font-size:14.5px;color:var(--muted)}
.df-stades{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;list-style:none;margin:16px 0 6px;padding:0;position:relative}
.df-stades::before{content:"";position:absolute;left:12%;right:12%;top:40px;height:1px;background:linear-gradient(90deg,rgba(243,217,164,.5),rgba(var(--acc-rgb),.5));z-index:0}
.df-stades li{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center;opacity:.42;filter:grayscale(.85);transition:opacity .5s,filter .5s}
.df-stades li.ok{opacity:1;filter:none}
.df-stades img{width:80px;height:80px;object-fit:contain;border-radius:50%;background:radial-gradient(circle,rgba(var(--acc-rgb),.22),rgba(20,18,40,.9) 70%);box-shadow:0 0 0 1px rgba(255,255,255,.1)}
.df-stades li.ok img{box-shadow:0 0 0 1px rgba(243,217,164,.6),0 0 26px -6px rgba(243,217,164,.7)}
.df-stades b{font:600 16px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-stades span{font-size:12px;color:var(--dim);font-variant-numeric:tabular-nums}
.df-badges{margin:10px 0 0!important}
.df .ot-r-app{margin-top:16px}
.df-fini{margin:16px 0 0;padding:14px 16px;border-radius:16px;text-align:center;border:1px solid rgba(243,217,164,.45);background:rgba(243,217,164,.08);color:#fff7e8;font-size:15.5px}
@media(max-width:700px){
 .df-durees{gap:8px}
 .df-durees label{min-height:96px;border-radius:18px}
 .df-durees b{font-size:42px}
 .df-themes{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
 .df-themes label{grid-template-columns:1fr;justify-items:center;text-align:center;gap:6px;padding:12px 8px}
 .df-themes small{display:none}
 .df-mins label{min-width:0;flex:1 1 0;padding:10px 6px}
 .df-tete{grid-template-columns:62px minmax(0,1fr) auto;gap:4px 12px}
 .df-medaille{width:62px;height:62px}
 .df-medaille svg{width:28px;height:28px}
 .df-serie{min-width:58px}
 .df-jour{padding:16px 14px 18px}
 .df-jc{font-size:16px}
 .df-stades img{width:62px;height:62px}
 .df-stades::before{top:31px}
 .df-stades b{font-size:14.5px}
 .df-go .ot-btn{width:100%}
}
@media(prefers-reduced-motion:reduce){.df-v,.df-pop{animation:none}.df-f1,.df-f2{animation:none}.df label:hover{transform:none}}
.df-fixe .df-f1,.df-fixe .df-f2,.df-fixe .df-v,.df-fixe .df-pop{animation:none}
"""


def icone(k, cls=''):
    return (f'<svg{" class=" + chr(34) + cls + chr(34) if cls else ""} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONES[k]}</svg>')


def outils(c):
    out = {}
    for k in ('respiration', 'sphere', 'jacobson', 'sons', 'bodyscan', 'minuteur', 'humeur'):
        h = c.chemin(k) or PLAN.get(k, {}).get(c.lang)
        if h: out[k] = h
    return out


# 11-12 : texte alternatif des quatre stades du dragon (audit des images : plus d'« Illustration : … » générique)
ALT_DRAGON = {
    'fr': {'egg': 'Œuf du dragon de MeditaDream', 'hatchling': 'Bébé dragon de MeditaDream',
           'young': 'Jeune dragon de MeditaDream', 'explorer': 'Dragon explorateur de MeditaDream'},
    'en': {'egg': 'MeditaDream dragon egg', 'hatchling': 'MeditaDream baby dragon, just hatched',
           'young': 'Young MeditaDream dragon', 'explorer': 'MeditaDream explorer dragon'},
    'es': {'egg': 'Huevo del dragón de MeditaDream', 'hatchling': 'Dragón bebé de MeditaDream',
           'young': 'Dragón joven de MeditaDream', 'explorer': 'Dragón explorador de MeditaDream'}}


def widget(c):
    o, E = c.o, c.E
    durees = ''.join(
        f'<input type="radio" name="df-n" id="df-n{n}" value="{n}"{" checked" if n == 30 else ""}><label for="df-n{n}">'
        f'<b>{n}</b><span>{E(o["jours"])}</span><small>{E(o["durees"][str(n)])}</small></label>' for n in DUREES)
    themes = ''.join(
        f'<input type="radio" name="df-th" id="df-t-{k}" value="{k}"{" checked" if k == "calme" else ""}><label for="df-t-{k}">'
        f'<i class="df-ico">{icone(k)}</i><span><b>{E(o["banque"]["themes"][k]["nom"])}</b><small>{E(o["banque"]["themes"][k]["aide"])}</small></span></label>'
        for k in THEMES)
    mins = ''.join(
        f'<input type="radio" name="df-m" id="df-m{m}" value="{m}"{" checked" if m == 5 else ""}><label for="df-m{m}"><b>{m}</b><span>{E(o["min"])}</span></label>'
        for m in MINUTES)
    ids = []
    for k in THEMES:
        for m in SEANCES[k]:
            if m not in ids and c.seance(m): ids.append(m)
    seances = ''.join(f'<template data-s="{m}">{c.seances([m])}</template>' for m in ids)
    stades = ''.join(
        f'<li data-min="{mn}"><img src="/assets/outils/defis/dragon-{k}.webp" alt="{E(ALT_DRAGON[c.lang][k])}" title="{E(o["stades"][k])}" width="{w}" height="200" loading="lazy" decoding="async">'
        f'<b>{E(o["stades"][k])}</b><span>{mn} {E(o["min"])}</span></li>' for k, mn, w in STADES)
    return (
        '<div class="df" data-v="compo"><div class="df-aura" aria-hidden="true"></div>'
        # 1. composer son défi
        f'<form class="df-compo df-v" novalidate><p class="ot-h">{E(o["titre_compo"])}</p><p class="df-aide">{E(o["aide_compo"])}</p>'
        f'<fieldset class="df-f"><legend class="ot-k">{E(o["q_duree"])}</legend><div class="df-durees">{durees}</div></fieldset>'
        f'<fieldset class="df-f"><legend class="ot-k">{E(o["q_theme"])}</legend><div class="df-themes">{themes}</div></fieldset>'
        f'<fieldset class="df-f"><legend class="ot-k">{E(o["q_min"])}</legend><div class="df-mins">{mins}</div></fieldset>'
        f'<div class="df-go"><label class="df-date"><span>{E(o["debut_l"])}</span><input type="date" class="df-debut" required></label>'
        f'<button type="submit" class="ot-btn df-creer">{E(o["creer"])}</button></div>'
        f'<button type="button" class="df-reprendre" hidden>{E(o["reprendre"])}</button></form>'
        # 2. le défi en cours
        f'<section class="df-defi" hidden aria-label="{E(o["defi_aria"])}">'
        f'<div class="df-tete"><div class="df-medaille"></div><div class="df-tt"><p class="ot-k df-k"></p><h2 class="ot-r-h df-titre"></h2><p class="df-sous"></p></div>'
        f'<div class="df-serie zero">{FLAMME}<b class="df-sn">0</b><span class="df-sl"></span></div></div>'
        '<div class="df-prog"><div class="ot-barre" aria-hidden="true"><i></i></div><span class="df-pc"></span></div>'
        f'<article class="df-jour"><div class="df-jh"><button type="button" class="df-nav df-prec" aria-label="{E(o["prec"])}">‹</button>'
        f'<p class="df-jk"></p><button type="button" class="df-nav df-suiv" aria-label="{E(o["suiv"])}">›</button></div>'
        '<h3 class="df-jt"></h3><p class="df-jc"></p><div class="df-jx"></div>'
        f'<div class="df-fin"><button type="button" class="ot-btn df-fait" aria-pressed="false">{E(o["c_fait"])}</button><small class="df-fs"></small></div>'
        '<p class="df-fini" hidden></p></article>'
        f'<div class="df-gh"><p class="ot-k">{E(o["grille_t"])}</p><span class="df-leg"><span><i class="a"></i>{E(o["leg_app"])}</span>'
        f'<span><i class="o"></i>{E(o["leg_outil"])}</span></span></div><ol class="df-grille"></ol>'
        f'<div class="df-act"><button type="button" class="ot-btn2 df-partage">{E(o["partager"])}</button>'
        f'<button type="button" class="ot-btn2 df-carte">{E(o["carte_b"])}</button>'
        f'<button type="button" class="ot-btn2 df-changer">{E(o["changer"])}</button></div>'
        f'<div class="df-bloc df-rappel"><p class="ot-k">{E(o["rappel_t"])}</p><p>{E(o["rappel_aide"])}</p>'
        f'<div class="df-rl"><label>{E(o["heure_l"])} <input type="time" class="df-heure" value="08:00"></label>'
        f'<button type="button" class="ot-btn df-ics">{E(o["ics_b"])}</button></div></div>'
        f'<div class="df-bloc df-dragon"><p class="ot-k">{E(o["dragon_t"])}</p><p class="df-dp"></p><ol class="df-stades">{stades}</ol>'
        f'<p class="df-badges">{E(o["badges_p"])}</p>' + c.bloc_app(o['app_fin'], 'resultat') + '</div></section>'
        '<span class="ot-sr df-dire" role="status" aria-live="polite"></span>'
        f'<div hidden>{seances}{"".join(f"<template data-i={chr(34)}{k}{chr(34)}>{icone(k)}</template>" for k in THEMES)}</div></div>')


def donnees(c):
    o = c.o
    S = {}
    for k in THEMES:
        S[k] = []
        for m in SEANCES[k]:
            x = c.seance(m)
            if x:
                try: mn = int(str(x['min']).split()[0])
                except ValueError: mn = 10
                S[k].append({'id': m, 'min': mn})
    return {
        'defis': {'durees': DUREES, 'minutes': MINUTES, 'themes': THEMES, 'outilsTheme': OUTILS_THEME, 'seances': S,
                  'outils': outils(c), 'stades': [[k, mn] for k, mn, _ in STADES], 'banque': o['banque']},
        't': {k: o[k] for k in ('titre_defi', 'sous', 'jour_x', 'jour_k', 'k_pratique', 'k_outil', 'k_app', 'app_t', 'app_c',
                                'c_fait', 'c_defait', 'avenir', 'pc', 'serie_0', 'serie_1', 'serie_n', 'etat_ok', 'etat_auj',
                                'etat_passe', 'etat_futur', 'cell', 'partage_txt', 'carte_k', 'carte_serie', 'carte_faits', 'carte_nom',
                                'ics_nom', 'ics_titre', 'ics_ok', 'changer', 'changer_ok', 'fini', 'dragon_p', 'dire_cree', 'dire_fait',
                                'ouvrir_outil', 'min_jour', 'commence', 'termine', 'carte_m')},
    }


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o.get('aria') or c.d.get('h1'), 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Web', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}}]
