# -*- coding: utf-8 -*-
"""Défi 30 jours (11-12-2026) : la personne choisit un thème (calme, sommeil, gratitude, concentration, confiance, énergie) et un
temps par jour (de 3 à 30 min). 18-12 au soir (Edouard) : plus de choix de durée, 7, 14 et 21 jours ont leur propre page. Elle reçoit un défi complet : une carte par jour (banque de
mini-défis écrite dans chaque langue, progression douce en trois étapes), une séance de l'app certains jours, un outil du site
d'autres jours. Grille à cocher et série en cours (flamme) dans ce navigateur, carte à partager (image dessinée dans le
navigateur), rappels d'agenda (.ics fabriqué dans le navigateur, un rappel par jour), bloc « continuer dans l'app » : badges
du Passeport Zen (série de 3, 7 et 30 jours, src/lib/passport.ts) et dragon compagnon (paliers de la page dragon du site :
éclosion à 10 min, jeune dragon à 60, explorateur à 300). Même choix = même défi (tirage à graine).
11-12 (après-midi) : couche d'apprentissage. Chaque carte dit « pourquoi ça marche » (un fait vrai) et « ce que tu entraînes »
(une compétence en 2 à 4 mots) ; note du jour facultative (2 000 signes, ce navigateur) ; bilans aux jours 7, 14, 21 et au
dernier jour (compétences, notes, question pour la suite) ; bilan final (chemin parcouru, comment continuer) ; carte de
réussite. Le même dessin sert au défi 21 jours (_tools/outils_ui/defi21.py) : rendu(c, o, cfg) et config(c, o, cfg).
Script : assets/outils/defis.js. Textes et banque : _tools/outils/defis_<langue>.json (clé « outil »).

12-12-2026 : jour de grâce (une fois par semaine, un oubli ne casse pas la série ; une ligne discrète le dit sous la
progression) ; défi suivant à la fin selon la durée faite (7 → 14, 14 → 21, 21 → 30 même thème, 30 → un autre thème) ;
carte « Défi 21 jours réussi » quand tous les jours sont faits ; liens d'outils déjà réglés (minuteur,
respiration, sons). Code : assets/outils/defis.js (chaine, grace, reglage, suiteChoix).

18-12-2026 : suivi commun aux quatre pages (_tools/outils_ui/defis_suivi.py, assets/outils/defis/suivi.js) : dans l'app,
une méditation terminée coche son jour et rejoint l'historique du défi ; « Reprendre mon défi » tout en haut du composeur,
« Tes défis passés » en bas (mdo_defis_archive) ; note de 2 000 signes. Chaque jour propose 2 ou 3 méditations du thème et du
temps choisis (CHOIX, FENETRES), avec 20 et 30 min par jour quand le thème a assez de séances longues ; dans l'app, les
séances ouvertes passent d'abord et une séance déjà écoutée le dit.

18-12-2026 (soir) : la plante qui pousse un peu plus à chaque jour fait (_tools/outils_ui/defis_scenes.py,
assets/outils/defis/vivant.js et scenes.js), tout en haut, avant le départ comme pendant le défi : un jardin en 30 jours, un arbre
majestueux en 21. Aussi sur la carte et dans les défis passés. Chaque jour porte le nom de ce qui pousse (MDO_SCENES.etape), puis
le geste à faire ; les trois étapes du défi portent aussi le nom de la plante (« etapes »). Dès qu'un défi est en cours, l'en-tête
de la page se replie (defis_entete.py). N'importe quelle méditation peut servir de séance du jour (defis_suivi.choisir)."""
import json

import defis_entete as tete
import defis_scenes as scenes
import defis_suivi as suivi

JS = ['commun', 'defis/suivi', 'defis/vivant', 'defis/scenes', 'defis', 'defis/lumieres']   # vivant : les plantes ; lumières : braises, lanternes célestes
N = 30   # 18-12 au soir (Edouard) : 30 jours seulement ; 7, 14 et 21 jours ont leur propre page
ANCIENNES = [7, 14, 21]   # un défi de cette durée commencé ici avant le 18-12 continue, avec sa plante
MINUTES = [3, 5, 10, 15, 20, 30]   # 18-12 : 20 et 30 min, selon le thème (minutes_theme)
THEMES = ['calme', 'sommeil', 'gratitude', 'concentration', 'confiance', 'energie']

# Outils du site proposés certains jours, par thème (clés du plan) ; séances de l'app par thème (id du catalogue)
OUTILS_THEME = {
    'calme': ['respiration', 'bodyscan', 'jacobson', 'sons'],
    'sommeil': ['sons', 'bodyscan', 'jacobson', 'respiration'],
    'gratitude': ['minuteur', 'humeur', 'respiration'],
    'concentration': ['minuteur', 'bodyscan', 'respiration'],
    'confiance': ['humeur', 'bodyscan', 'minuteur', 'respiration'],
    'energie': ['bodyscan', 'respiration', 'minuteur', 'humeur'],
}
SEANCES = {
    'calme': ['4minut05', '4minut04', '4minut01', 'tradi02', 'tradi07', 'corps07', 'cons06', 'corps01', 'lieux02', 'corps05'],
    'sommeil': ['4minut05', '4minut01', 'tradi07', 'corps07', 'corps04', 'corps01', 'corps05', 'corpsc03'],
    'gratitude': ['4minut03', '4minut02', 'tradi04', 'tradi03', 'cons06', 'croiss03', 'croiss04'],
    'concentration': ['4minut04', 'tradi02', 'tradi06', 'tradi01', 'appren04', 'appren02', 'appren03', 'appren05'],
    'confiance': ['4minut07', '4minut09', '4minut10', 'croiss09', 'croiss08', 'croiss06', 'croiss02', 'croiss07'],
    'energie': ['4minut10', '4minut01', 'tradi05', 'tradi07', 'corps04', 'chi01', 'chi03', 'corpsc01'],
}
# 18-12 (demande d'Edouard) : chaque jour propose 2 ou 3 méditations du thème et du temps choisis. Bassins pris dans tout le
# catalogue, du plus court au plus long ; la page les range par durée (FENETRES). Les séances des jours « app » des défis de 3 à
# 15 minutes restent celles de SEANCES : un défi déjà commencé garde ses cartes.
CHOIX = {
    'calme': '4minut05 4minut04 4minut01 4minut06 learnFirstSilence tradi02 corps07 tradi07 cons06 corps01 corps04 appren02 lieux04 corps05 '
             'corps02 lieux02 lieux03 appren05 ombre01 visual04 appren01 cons02 chi01 buddhi03 guides05 consci06 corps06 chi03 guides03 chi04 '
             'visual07 chakra01 chakra02',
    'sommeil': '4minut05 4minut03 4minut01 4minut02 learnFirstSilence corps07 tradi07 tradi10 corps01 corps04 ombre10 appren02 corps05 corps02 '
               'lieux02 corpsc03 visual04 appren01 cons02 guides05 corps06 reves01 consci02 consci03 guides03 reves02 visual07',
    'gratitude': '4minut03 4minut02 tradi04 tradi03 tradi07 cons06 croiss06 appren06 croiss03 croiss04 croiss02 ombre01 appren07 buddhi02 '
                 'guides01 miniav01',
    'concentration': '4minut10 4minut04 learnFirstSilence tradi02 tradi06 appren08 tradi01 appren04 appren02 appren06 appren03 appren05 visual04 '
                     'visual03 miniav02 visual02 appren07 chi01 buddhi03 consci05 chi02 consci06 corpsc04 corpsc02 visual07 visual06 visual05',
    'confiance': '4minut09 4minut10 4minut07 4minut11 croiss09 croiss08 ombre09 ombre08 croiss06 lieux04 croiss02 ombre03 trance07 croiss07 '
                 'ombre04 ombre06 buddhi04 buddhi07 consci07 miniav01 chi03 buddhi08 guides03 guides02 shaman04',
    'energie': '4minut10 4minut02 4minut01 tradi05 tradi07 appren04 corps04 corps01 lieux05 corps05 lieux03 lieux07 miniav02 appren07 chi01 '
               'chi02 consci07 chi03 chi04 corpsc02 corpsc01 chakra02',
}
CHOIX = {k: v.split() for k, v in CHOIX.items()}
FENETRES = {3: (3, 4), 5: (3, 7), 10: (7, 13), 15: (12, 18), 20: (16, 24), 30: (24, 34)}   # minutes choisies → durées qui vont avec
DOUX = {20: 15, 30: 20}   # première étape d'un défi long : un palier plus doux (BAS dans defis.js)
PLAN = {
    'sons': {'fr': '/fr/outils/bruit-blanc-sons-relaxants.html', 'en': '/en/tools/white-noise-nature-sounds.html', 'es': '/es/herramientas/ruido-blanco-sonidos-relajantes.html'},
    'bodyscan': {'fr': '/fr/outils/body-scan-guide.html', 'en': '/en/tools/guided-body-scan.html', 'es': '/es/herramientas/body-scan-guiado.html'},
    'jacobson': {'fr': '/fr/outils/relaxation-musculaire-progressive.html', 'en': '/en/tools/progressive-muscle-relaxation.html', 'es': '/es/herramientas/relajacion-muscular-progresiva.html'},
    'minuteur': {'fr': '/fr/outils/minuteur-en-ligne.html', 'en': '/en/tools/meditation-timer-online.html', 'es': '/es/herramientas/temporizador-online.html'},
    'humeur': {'fr': '/fr/outils/meteo-des-emotions.html', 'en': '/en/tools/mood-check-in.html', 'es': '/es/herramientas/como-me-siento-hoy.html'},
}
# Dragon compagnon : paliers tels que la page dragon du site les donne (minutes de méditation dans l'app)
STADES = [('egg', 0, 150), ('hatchling', 10, 200), ('young', 60, 200), ('explorer', 300, 200)]

# 11-12 (soir) : tous les dessins de l'outil refaits dans le style peint de l'app (Edouard : « refais vraiment tous les dessins
# […] avec du bien plus joli, coloré, réaliste »). Images de l'app reprises et recadrées (thèmes, lampe, lanterne, carnet,
# feuille de bodhi, flamme sur lotus, étoile de cristal) ou peintes pour l'outil (tuiles de lanterne en papier des cases).
# Fichiers : assets/outils/defis/<nom>-<taille>.webp (1x et 2x).
# Décor : texte alternatif et titre pour l'audit des images, aria-hidden (le texte voisin dit déjà tout), hors sitemap (data-nosm).
IMG = '/assets/outils/defis/'
THEME_IMG = {'calme': 'bol-de-lotus', 'sommeil': 'lune-sur-nuage', 'gratitude': 'coeur-de-quartz-rose',
             'concentration': 'cristal-de-roche', 'confiance': 'lion-gardien', 'energie': 'soleil-dore'}
ALT = {
    'bol-de-lotus': ('Bol de céramique où flotte un lotus rose', 'Ceramic bowl with a floating pink lotus', 'Cuenco de cerámica con un loto rosa flotando'),
    'lune-sur-nuage': ('Croissant de lune doré posé sur un nuage', 'Golden crescent moon resting on a cloud', 'Luna creciente dorada sobre una nube'),
    'coeur-de-quartz-rose': ('Cœur de quartz rose sur un lotus doré', 'Rose quartz heart on a golden lotus', 'Corazón de cuarzo rosa sobre un loto dorado'),
    'cristal-de-roche': ('Cristal de roche limpide posé dans la mousse', 'Clear rock crystal resting in moss', 'Cristal de roca transparente sobre el musgo'),
    'lion-gardien': ('Lion gardien sculpté dans la pierre', 'Guardian lion carved in stone', 'León guardián tallado en piedra'),
    'soleil-dore': ('Soleil doré rayonnant', 'Radiant golden sun', 'Sol dorado radiante'),
    'flamme-sur-lotus': ('Flamme vive sur un lotus doré', 'Bright flame on a golden lotus', 'Llama viva sobre un loto dorado'),
    'flamme-vive': ('Lueur dansante de la flamme', 'Dancing glow of the flame', 'Brillo danzante de la llama'),
    'lampe-a-huile': ('Lampe à huile dorée allumée', 'Lit golden oil lamp', 'Lámpara de aceite dorada encendida'),
    'lanterne-allumee': ('Lanterne de métal allumée', 'Lit metal lantern', 'Farol de metal encendido'),
    'lanterne-eteinte': ('Lanterne de métal éteinte', 'Unlit metal lantern', 'Farol de metal apagado'),
    'carnet-de-cuir': ('Carnet relié de cuir', 'Leather-bound notebook', 'Cuaderno encuadernado en cuero'),
    'feuille-de-bodhi': ('Feuille de bodhi dorée', 'Golden bodhi leaf', 'Hoja de bodhi dorada'),
}
DESSIN = {   # titres des dessins qui n'ont pas déjà un libellé dans les textes de l'outil
    'fr': {'serie': 'Ta série en cours', 'jour_ok': 'Jour fait', 'jour_non': 'Jour pas encore fait'},
    'en': {'serie': 'Your current streak', 'jour_ok': 'Day done', 'jour_non': 'Day not done yet'},
    'es': {'serie': 'Tu racha actual', 'jour_ok': 'Día hecho', 'jour_non': 'Día aún sin hacer'},
}


def peint(c, nom, t1, t2, w, h, titre, cls='', carte=None):
    """<img> d'un dessin peint (t1 en 1x, t2 en 2x), décoratif : alt et titre dans la langue de la page, aria-hidden.
    carte = taille de l'image que la carte à partager (canvas) dessine (data-c)."""
    b = IMG + nom
    alt = ALT[nom][('fr', 'en', 'es').index(c.lang)] if c.lang in ('fr', 'en', 'es') else ALT[nom][1]
    ss = f' srcset="{b}-{t1}.webp 1x, {b}-{t2}.webp 2x"' if t2 and t2 != t1 else ''
    dc = f' data-c="{b}-{carte}.webp"' if carte else ''
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{b}-{t1}.webp"{ss} width="{w}" height="{h}" alt="{c.E(alt)}" '
            f'title="{c.E(titre)}" loading="lazy" decoding="async" data-nosm aria-hidden="true"{dc}>')


def flamme(c):
    """Série en cours : flamme peinte sur son lotus (image de l'app) ; un second calque de la flamme danse doucement."""
    t = DESSIN.get(c.lang, DESSIN['en'])['serie']
    return ('<span class="df-fl" aria-hidden="true"><i class="df-fl-h"></i>'
            + peint(c, 'flamme-sur-lotus', 48, 96, 44, 56, t, 'df-fl-b') + peint(c, 'flamme-vive', 48, 96, 44, 56, t, 'df-fl-v') + '</span>')

CSS = """
.df{position:relative;max-width:900px;margin:0 auto;isolation:isolate;--df-app:#F3D9A4;--df-out:rgb(var(--acc-rgb));--df-hab:#9ad7b4}
.df-aura{position:absolute;left:0;right:0;top:-30px;height:420px;z-index:-1;pointer-events:none;
 background:radial-gradient(56% 60% at 50% 0%,rgba(var(--acc-rgb),.16),rgba(var(--acc-rgb),0) 72%)}
.df [hidden]{display:none!important}
.df fieldset{border:0;margin:22px 0 0;padding:0;min-width:0}
.df-v{animation:df-entre .45s ease both}
@keyframes df-entre{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
.df input[type=radio]{position:absolute;opacity:0;width:1px;height:1px;margin:0;pointer-events:none}
.df input:focus-visible+label{outline:2px solid #F3D9A4;outline-offset:2px}
/* composition */
.df-compo{text-align:center}
.df-compo .ot-h{margin:6px 0 6px}
.df-aide{margin:0 auto;max-width:54ch;font-size:15px;line-height:1.5;color:var(--dim)}
.df-f{margin:22px 0 0}
.df-f legend{width:100%;margin:0 0 12px;text-align:center}
.df-themes label:hover,.df-mins label:hover{border-color:rgba(var(--acc-rgb),.6);transform:translateY(-2px)}
.df-themes input:checked+label{border-color:var(--accc);background:radial-gradient(120% 95% at 50% 0%,rgba(var(--acc-rgb),.28),rgba(var(--acc-rgb),.06) 70%);box-shadow:0 0 34px -12px rgba(var(--acc-rgb),.8)}
.df-themes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;max-width:820px;margin:0 auto}
.df-themes label{display:grid;grid-template-columns:44px minmax(0,1fr);gap:12px;align-items:center;height:100%;box-sizing:border-box;min-height:72px;padding:12px 14px;text-align:left;border-radius:18px;cursor:pointer;
 border:1px solid rgba(255,255,255,.13);background:rgba(255,255,255,.03);transition:border-color .2s,background .2s,transform .2s,box-shadow .2s;-webkit-tap-highlight-color:transparent}
.df-ico{display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;border:1px solid rgba(243,217,164,.32);
 background:radial-gradient(circle at 50% 42%,rgba(255,226,170,.26),rgba(var(--acc-rgb),.1) 52%,rgba(16,14,32,.6) 74%);box-shadow:inset 0 1px 0 rgba(255,240,210,.12);transition:box-shadow .3s}
.df-ico img{width:42px;height:42px;object-fit:contain;filter:drop-shadow(0 3px 5px rgba(0,0,0,.5));transition:transform .3s}
.df-themes input:checked+label .df-ico{box-shadow:0 0 0 1px rgba(243,217,164,.75),0 0 22px -3px rgba(255,206,130,.8)}
.df-themes input:checked+label .df-ico img,.df-themes label:hover .df-ico img{transform:scale(1.08)}
.df-themes b{display:block;font:600 19px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-themes small{display:block;margin-top:2px;font-size:13px;line-height:1.35;color:var(--muted)}
.df-mins{display:flex;flex-wrap:wrap;justify-content:center;gap:10px}
.df-mins label{display:inline-flex;align-items:baseline;justify-content:center;gap:4px;min-width:84px;min-height:48px;padding:10px 18px;box-sizing:border-box;border-radius:99px;cursor:pointer;
 border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.03);color:var(--ink);transition:border-color .15s,background .15s,transform .2s;-webkit-tap-highlight-color:transparent}
.df-mins b{font:600 24px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-mins span{font-size:13px;color:var(--muted)}
.df-mins input:checked+label{border-color:var(--accc);background:rgba(var(--acc-rgb),.2)}
.df-go{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px 18px;margin:26px 0 0}
.df-date{display:inline-flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px 10px;font-size:14.5px;color:var(--muted)}
.df-date input,.df-heure{min-height:44px;padding:0 12px;border-radius:12px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.05);color:var(--ink);font:500 15px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color-scheme:dark}
.df-date input:focus-visible,.df-heure:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-go .ot-btn{min-width:210px}
.df-reprendre{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;width:100%;max-width:560px;min-height:64px;box-sizing:border-box;margin:0 auto 26px;padding:12px 18px;border:1px solid rgba(243,217,164,.5);border-radius:18px;background:radial-gradient(90% 130% at 50% 0%,rgba(243,217,164,.17),rgba(243,217,164,.04) 75%);color:var(--gold);cursor:pointer;transition:border-color .2s}
.df-reprendre:hover{border-color:#F3D9A4}
.df-reprendre b{font:600 16px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif}
.df-reprendre small{font-size:13.5px;line-height:1.4;color:var(--muted)}
/* le défi */
.df-tete{display:grid;grid-template-columns:84px minmax(0,1fr) auto;gap:6px 20px;align-items:center}
.df-medaille{position:relative;display:flex;align-items:center;justify-content:center;width:84px;height:84px;border-radius:50%;color:#fff2dc;
 background:radial-gradient(circle at 50% 36%,rgba(255,224,168,.34),rgba(var(--acc-rgb),.16) 46%,rgba(16,14,34,.94) 76%);
 box-shadow:0 0 0 1px rgba(243,217,164,.6),0 0 0 4px rgba(243,217,164,.07),0 12px 30px -10px rgba(0,0,0,.75),0 0 44px -8px rgba(var(--acc-rgb),.8)}
.df-medaille::before{content:"";position:absolute;inset:-16px;z-index:-1;border-radius:50%;pointer-events:none;
 background:radial-gradient(circle,rgba(255,206,130,.42),rgba(255,206,130,0) 64%);opacity:calc(.2 + var(--df-f,0) * .8);transition:opacity 1.2s}
.df-medaille::after{content:"";position:absolute;inset:-7px;border-radius:50%;border:1px dashed rgba(243,217,164,.38)}
.df-medaille>img{width:78%;height:78%;object-fit:contain;filter:drop-shadow(0 5px 8px rgba(0,0,0,.55))}
.df-gagne .df-medaille::before{opacity:1;animation:df-aura 5s ease-in-out infinite}
@keyframes df-aura{0%,100%{transform:scale(1);opacity:.85}50%{transform:scale(1.12);opacity:1}}
.df-tete .ot-k{margin:0 0 4px}
.df-tete .ot-r-h{margin:0 0 4px}
.df-titre span{display:block}.df-titre i{display:none}   /* « Défi 30 jours », puis le thème dessous */
.df-sous{margin:0;font-size:15px;color:var(--muted)}
.df-serie{display:flex;flex-direction:column;align-items:center;min-width:86px;text-align:center}
.df-fl{position:relative;display:block;width:44px;height:56px}
.df-fl img{position:absolute;left:0;top:0;width:44px;height:56px}
.df-fl-b{filter:drop-shadow(0 4px 8px rgba(0,0,0,.45));transition:filter 1s}
.df-fl-v{mix-blend-mode:screen;transform-origin:50% 66%;opacity:.55;animation:df-vive 3.1s ease-in-out infinite;transition:opacity 1s}
.df-fl-h{position:absolute;left:50%;top:40%;width:70px;height:70px;margin:-35px 0 0 -35px;border-radius:50%;pointer-events:none;
 background:radial-gradient(circle,rgba(255,176,90,.42),rgba(255,140,60,0) 64%);animation:df-halo 3.7s ease-in-out infinite;transition:opacity 1s}
@keyframes df-vive{0%,100%{transform:scale(1,1) skewX(0);opacity:.45}24%{transform:scale(.97,1.06) skewX(-2deg);opacity:.72}52%{transform:scale(1.03,.96) skewX(1.6deg);opacity:.5}78%{transform:scale(.99,1.03) skewX(-1deg);opacity:.66}}
@keyframes df-halo{0%,100%{opacity:.7;transform:scale(1)}50%{opacity:1;transform:scale(1.1)}}
.df-serie.zero .df-fl-b{filter:grayscale(.9) brightness(.55)}
.df-serie.zero .df-fl-v,.df-serie.zero .df-fl-h{opacity:0;animation:none}
.df-serie b{font:600 30px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;margin-top:2px}
.df-serie span{font-size:12px;line-height:1.3;color:var(--muted);max-width:11ch}
.df-pop{animation:df-pop .6s ease}
@keyframes df-pop{0%{transform:scale(1)}40%{transform:scale(1.18)}100%{transform:scale(1)}}
.df-grace{margin:10px 0 0;white-space:pre-line;text-align:center;font-size:13.5px;line-height:1.45;color:rgba(243,217,164,.82)}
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
.df-et{display:flex;align-items:center;justify-content:center;gap:8px;margin:14px 0 0;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#F3D9A4}
.df-no{display:flex;align-items:center;justify-content:center;flex:none;box-sizing:border-box;width:25px;height:25px;padding:0 0 1px;border:1px solid rgba(243,217,164,.7);border-radius:50%;
 font:600 17px/1 'Cormorant Garamond',Georgia,serif;letter-spacing:0;font-variant-numeric:lining-nums;color:#fff7e8}
.df-jt{margin:8px 0 0;text-align:center;font:600 clamp(27px,3vw,33px)/1.12 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}   /* l'étape : ce qui pousse ce jour-là */
.df-jp{margin:6px auto 10px;max-width:34ch;text-align:center;font:600 17px/1.35 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#F3D9A4;text-wrap:balance}   /* le geste du jour */
.df-jc{margin:0 auto;max-width:56ch;text-align:center;font-size:17px;line-height:1.6;color:var(--ink)}
.df-jx{margin:16px auto 0;max-width:560px}
.df-med{max-width:560px;margin:18px auto 0}
.df-med .ot-med{grid-template-columns:1fr}
.df-mt{margin:0 0 10px;text-align:center;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--gold)}
.df-med .ot-med+.df-mt{margin-top:16px}
.df-ma{margin:10px 0 0;text-align:center;font-size:13.5px;line-height:1.45;color:var(--muted);text-wrap:balance}
.df-jx .df-lien{display:flex;justify-content:center}
/* pourquoi ça marche, ce que tu entraînes */
.df-ap{display:grid;gap:12px;max-width:560px;margin:18px auto 0}
.df-pq{position:relative;margin:0;padding:14px 16px 15px 50px;border-radius:16px;text-align:left;border:1px solid rgba(243,217,164,.2);background:linear-gradient(180deg,rgba(243,217,164,.08),rgba(243,217,164,.02))}
.df-pq>img{position:absolute;left:11px;top:10px;width:30px;height:30px;box-sizing:content-box;max-width:none;padding:14px;margin:-14px;background:none;border:0;border-radius:0;filter:drop-shadow(0 0 8px rgba(255,196,110,.45))}
.df-pq b{display:block;margin:0 0 3px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#F3D9A4}
.df-pqt{margin:0;font-size:15.5px;line-height:1.55;color:var(--ink)}
.df-aq{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 10px;margin:0;font-size:13.5px;color:var(--muted)}
.df-aq b{display:inline-flex;align-items:center;gap:8px;padding:7px 14px;border-radius:99px;border:1px solid rgba(var(--acc-rgb),.55);background:rgba(var(--acc-rgb),.15);color:#fff7e8;font-size:14.5px;font-weight:600}
.df-aq b::before{content:"";flex:none;width:8px;height:8px;border-radius:50%;background:radial-gradient(circle at 35% 32%,#fff8e6,rgb(var(--acc-rgb)) 55%,rgba(var(--acc-rgb),.6));box-shadow:0 0 10px rgb(var(--acc-rgb))}
.df-fin{display:flex;flex-direction:column;align-items:center;gap:8px;margin:18px 0 0}
.df-fait{min-width:220px}
.df-fait[aria-pressed=true]{background:linear-gradient(180deg,#fff3d6,#F3D9A4);color:#1d1a33}
.df-fin small{font-size:13px;color:var(--dim)}
/* note du jour */
.df-note{max-width:560px;margin:18px auto 0;text-align:left}
.df-nl{display:block;margin:0 0 6px;font-size:14.5px;font-weight:600;color:var(--ink)}
.df-nl span{font-weight:400;color:var(--dim)}
.df-nt{display:block;width:100%;box-sizing:border-box;min-height:66px;margin:0;padding:11px 14px;border-radius:14px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.04);
 color:var(--ink);font:400 16px/1.45 'Avenir Next','Segoe UI',system-ui,sans-serif;resize:none}
.df-nt::placeholder{color:var(--dim);opacity:1}
.df-nt:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-nm{display:flex;justify-content:space-between;gap:10px;min-height:18px;margin:6px 2px 0;font-size:12.5px;color:var(--dim);font-variant-numeric:tabular-nums}
.df-ns{color:var(--gold)}
.df-na{margin:2px 2px 0;font-size:12.5px;line-height:1.45;color:var(--dim)}
/* pastilles de compétences */
.df-chips{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:0;padding:0}
.df-chips li{padding:6px 12px;border-radius:99px;font-size:13.5px;line-height:1.3;border:1px solid rgba(var(--acc-rgb),.5);color:#fff7e8;
 background:linear-gradient(180deg,rgba(255,232,190,.14),rgba(var(--acc-rgb),.12));box-shadow:inset 0 1px 0 rgba(255,240,210,.12)}
.df-nw{white-space:nowrap}
.df-chips li.off{border-style:dashed;border-color:rgba(255,255,255,.2);background:none;color:var(--dim)}
.df-acq{margin:22px 0 0;padding:16px 18px;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.025)}
.df-acq .ot-k{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:4px 12px;margin:0 0 10px}
.df-acqn{font:600 13px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.02em;text-transform:none;color:var(--muted)}
.df-acq0{margin:0;font-size:14.5px;line-height:1.5;color:var(--muted)}
/* bilans */
.df-bilan{max-width:620px;margin:22px auto 0;padding:20px 20px 22px;border-radius:22px;text-align:left;border:1px solid rgba(243,217,164,.45);
 background:radial-gradient(120% 80% at 50% 0%,rgba(243,217,164,.12),rgba(255,255,255,.02) 70%);box-shadow:0 20px 50px -30px rgba(243,217,164,.5)}
.df-bilan.futur{padding:14px 18px;border-style:dashed;border-color:rgba(243,217,164,.3);background:none;box-shadow:none}
.df-blk{margin:0;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#F3D9A4}
.df-blh{margin:6px 0 14px;font:600 26px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-blh:focus{outline:none}
.df-blf{margin:12px 0 0;font-size:14px;color:var(--muted)}
.df-blm{margin:10px 0 0;font-size:15px;line-height:1.45;color:var(--ink)}
.df-stats+.df-blm{margin-top:14px;text-align:center}
.df-blt{margin:18px 0 8px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--gold)}
.df-bln ul{display:grid;gap:8px;list-style:none;margin:0;padding:0}
.df-bln li{font-size:15px;line-height:1.5;color:var(--ink)}
.df-bln li b{margin-right:6px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
.df-bl0{margin:0;font-size:14.5px;line-height:1.5;color:var(--muted)}
.df-blq{margin:18px 0 0;padding:14px 16px;border-radius:14px;background:rgba(var(--acc-rgb),.1);border-left:3px solid rgb(var(--acc-rgb))}
.df-blq .df-blt{margin:0 0 4px}
.df-blq p+p{margin:0;font:italic 500 21px/1.35 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;list-style:none;margin:0;padding:0;text-align:center}
.df-stats li{margin:0;padding:10px 6px 12px;border-radius:14px;border:1px solid rgba(243,217,164,.16);
 background:radial-gradient(90% 70% at 50% 0%,rgba(255,214,150,.12),rgba(255,255,255,.02) 70%)}
.df-stats img{display:block;width:auto;height:34px;margin:0 auto 6px;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
.df-stats li:first-child img{filter:drop-shadow(0 0 8px rgba(255,180,90,.55))}
.df-bll{display:flex;flex-wrap:wrap;align-items:flex-end;gap:8px 16px;margin:16px 0 0}
.df-bll .df-blf{margin:0 0 4px}
.df-blr{display:flex;gap:9px;padding:7px 6px 0;background:linear-gradient(90deg,rgba(243,217,164,0),rgba(243,217,164,.55) 12%,rgba(243,217,164,.55) 88%,rgba(243,217,164,0)) 0 2px/100% 1px no-repeat}
.df-blr img{display:block;width:auto;height:34px;transform-origin:50% 0;animation:df-balance 5s ease-in-out infinite}
.df-blr img:nth-child(2n){animation-delay:-1.6s}.df-blr img:nth-child(3n){animation-delay:-3.1s}
.df-blr .on{filter:drop-shadow(0 0 7px rgba(255,180,90,.7))}
.df-blr .off{opacity:.8}
@keyframes df-balance{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}
.df-stats b{display:block;font:600 30px/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums}
.df-stats span{display:block;margin-top:4px;font-size:12.5px;line-height:1.3;color:var(--muted)}
.df-blg{margin:0 0 12px}
.df-blg>p{display:flex;align-items:center;gap:8px;margin:0 0 8px;font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.df-blv{margin:18px 0 0;font-size:15.5px;line-height:1.6;color:var(--ink)}
.df-suite{display:grid;gap:8px;list-style:none;margin:0;padding:0}
.df-suite a{display:grid;grid-template-columns:40px minmax(0,1fr);gap:12px;align-items:center;min-height:44px;padding:12px 14px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(255,255,255,.12);background:rgba(255,255,255,.03);transition:border-color .2s,background .2s}
.df-suite a:hover{border-color:rgba(var(--acc-rgb),.6);background:rgba(var(--acc-rgb),.08)}
.df-suite a:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.df-suite .df-sic{justify-self:center;width:40px;height:40px;object-fit:contain;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
.df-suite b{display:block;font:600 19px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-suite small{display:block;margin-top:2px;font-size:13.5px;line-height:1.4;color:var(--muted)}
.df-bla{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:20px 0 0}
/* grille */
.df-gh{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:6px 14px;margin:26px 0 10px}
.df-gh .ot-k{margin:0}
.df-leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;color:var(--dim)}
.df-leg i{display:inline-block;width:9px;height:9px;margin-right:6px;border-radius:50%;vertical-align:0;--p:var(--df-app);
 background:radial-gradient(circle at 34% 30%,#fffaf0,var(--p) 52%,rgba(0,0,0,.35) 100%);box-shadow:0 0 7px var(--p)}
.df-leg .o{--p:var(--df-out)}.df-leg .h{--p:var(--df-hab)}
.df-leg .b{width:14px;height:14px;margin-right:4px;vertical-align:-2px;border-radius:0;box-shadow:none;background:var(--df-etoile) center/contain no-repeat;filter:drop-shadow(0 0 3px rgba(190,220,255,.7))}
.df-grille{--c:7;--cm:7;display:grid;grid-template-columns:repeat(var(--c),minmax(0,1fr));gap:8px;list-style:none;margin:0 auto;padding:0;max-width:calc(var(--c) * 60px + (var(--c) - 1) * 8px)}
.df-grille .df-wk{grid-column:1/-1;display:flex;align-items:center;gap:8px;margin:12px 0 0;font-size:13px;color:var(--muted)}
.df-grille .df-wk:first-child{margin-top:0}
.df-wk b{font:600 11.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.df-wk i{margin-left:auto;font-style:normal;font-size:12.5px;color:var(--dim);font-variant-numeric:tabular-nums}
.df-wk.plein b,.df-wk.plein i{color:#fff7e8}
@media (max-width:560px){.df-grille{grid-template-columns:repeat(var(--cm),minmax(0,1fr));gap:4px;max-width:none;margin:0 -8px}
 .df-chips{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}
 .df-chips li{display:flex;align-items:center;justify-content:center;text-align:center;border-radius:12px;margin:0;padding:6px 8px;font-size:13px}
 .df-tete{grid-template-columns:56px minmax(0,1fr) auto;grid-template-areas:"med k serie" "med titre serie" "sous sous sous";gap:2px 12px}
 .df-tt{display:contents}.df-medaille{grid-area:med}.df-tete .df-k{grid-area:k;margin:0}.df .df-titre{grid-area:titre;margin:0}
 .df .df-sous{grid-area:sous;margin-top:10px;padding-top:10px;border-top:1px solid var(--line)}.df-serie{grid-area:serie}
 .df .df-medaille{width:56px;height:56px}.df-medaille::after{inset:-5px}
 .df-fl,.df-fl img{width:36px;height:46px}.df-fl-h{width:56px;height:56px;margin:-28px 0 0 -28px}
 .df-grille button{font-size:17px;border-radius:11px}.df-grille .k-a::before,.df-grille .k-o::before,.df-grille .k-h::before{top:4px;width:5px;height:5px;margin-left:-2.5px}
 .df-bs{right:2px;top:2px;width:11px;height:11px}.df-grille .ok::after{right:4px;bottom:5px;width:6px;height:3px}
 .df .df-titre{font-size:24px;line-height:1.15}
 .df-sous{font-size:13.5px;line-height:1.45}
 .df .df-serie{min-width:52px}.df-serie b{font-size:26px}
 .df-jk i{display:block;margin-top:4px;text-transform:none;letter-spacing:.02em;font-size:13px}.df-jk i::before{content:none}
 .df-stats{grid-template-columns:repeat(2,minmax(0,1fr))}
 .df-bilan{padding:16px 14px 18px}.df-blh{font-size:23px}}
/* 18-12 (nuit) : « Concentration » passait sous la série quand le texte est agrandi */
@media(max-width:419px){.df .df-titre{font-size:20px}.df-stats b{font-size:26px}.df-stats li{padding:10px 3px 12px}.df-stats span{font-size:12px;letter-spacing:-.01em}}
/* le plus petit écran : les chiffres du bilan en lignes, les compétences à leur largeur ; en deux colonnes, « Compétences » et « automatique » sortaient de leur case */
@media(max-width:349px){.df-bilan{padding:16px 10px 18px}.df-stats{grid-template-columns:minmax(0,1fr);gap:6px}.df-stats li{display:flex;align-items:center;gap:8px;padding:8px 10px;text-align:left}
 .df-stats img{width:26px;height:26px;object-fit:contain;margin:0;flex:none}.df-stats b{flex:none;font-size:22px}.df-stats span{margin:0;min-width:0}.df-chips{display:flex;flex-wrap:wrap}}
/* petit téléphone : la série passe sous le titre, sur sa ligne ; à côté, les deux se touchaient avec un texte agrandi */
@media(min-width:380px) and (max-width:419px){.df .df-sl{max-width:8ch}}   /* 19-12 : le nom du thème ne touche plus la série, texte agrandi */
@media(max-width:379px){.df-tete{grid-template-columns:56px minmax(0,1fr);grid-template-areas:"med k" "med titre" "med serie" "sous sous"}
 .df .df-serie{flex-direction:row;justify-content:flex-start;gap:7px;min-width:0;margin-top:2px;text-align:left}.df-serie b{margin:0;font-size:22px}.df-serie span{max-width:none;font-size:13px}
 .df-fl,.df-fl img{width:22px;height:28px}.df-fl-h{width:34px;height:34px;margin:-17px 0 0 -17px}}
.df{--df-case0:url(/assets/outils/defis/lanterne-papier-eteinte-128.webp);--df-case1:url(/assets/outils/defis/lanterne-papier-allumee-128.webp);
 --df-etoile:url(/assets/outils/defis/etoile-de-cristal-32.webp)}
@supports (background-image:image-set(url(a.webp) 1x)){.df{
 --df-case0:image-set(url(/assets/outils/defis/lanterne-papier-eteinte-64.webp) 1x,url(/assets/outils/defis/lanterne-papier-eteinte-128.webp) 2x);
 --df-case1:image-set(url(/assets/outils/defis/lanterne-papier-allumee-64.webp) 1x,url(/assets/outils/defis/lanterne-papier-allumee-128.webp) 2x);
 --df-etoile:image-set(url(/assets/outils/defis/etoile-de-cristal-16.webp) 1x,url(/assets/outils/defis/etoile-de-cristal-32.webp) 2x)}}
.df-grille button{position:relative;display:flex;align-items:center;justify-content:center;width:100%;aspect-ratio:1;min-height:44px;padding:0;border-radius:14px;cursor:pointer;
 border:0;background:#1c1a31 var(--df-case0) center/cover no-repeat;color:#e6dac2;font:600 19px/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums;
 box-shadow:0 5px 12px -7px rgba(0,0,0,.8);transition:transform .25s,box-shadow .4s,filter .25s}
.df-grille button:hover{filter:brightness(1.14)}
.df-cl,.df-cg{position:absolute;pointer-events:none;border-radius:inherit}
.df-cl{inset:0;background:var(--df-case1) center/cover no-repeat;opacity:0;transition:opacity .7s}
.df-cg{inset:-30%;border-radius:50%;background:radial-gradient(circle,rgba(255,214,140,.75),rgba(255,170,80,.25) 40%,rgba(255,150,60,0) 68%);opacity:0}
.df-cn{position:relative;z-index:1;text-shadow:0 1px 2px rgba(0,0,0,.6)}
.df-grille .passe{color:#b9ad98}.df-grille .passe .df-cn{opacity:.75}
.df-grille .futur{filter:saturate(.85)}
.df-grille .auj{color:#fff7e8}
.df-grille .auj::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;box-shadow:inset 0 0 0 2px #F3D9A4,0 0 18px -2px rgba(243,217,164,.75);animation:df-veille 2.8s ease-in-out infinite}
@keyframes df-veille{0%,100%{opacity:.6}50%{opacity:1}}
.df-grille .ok{color:#4a2810;box-shadow:0 0 18px -5px rgba(255,186,100,.8),0 5px 12px -7px rgba(0,0,0,.8)}
.df-grille .ok .df-cn{text-shadow:0 0 6px rgba(255,248,225,.9)}
.df-grille .ok .df-cl{opacity:1;animation:df-flamme 5.5s ease-in-out infinite}
.df-grille li:nth-child(3n) .ok .df-cl{animation-delay:-1.8s}.df-grille li:nth-child(4n+1) .ok .df-cl{animation-delay:-3.4s}.df-grille li:nth-child(5n+2) .ok .df-cl{animation-duration:6.4s}
@keyframes df-flamme{0%,100%{opacity:1}45%{opacity:.88}60%{opacity:.97}}
.df-grille .ok::after{content:"";position:absolute;right:6px;bottom:7px;width:8px;height:4px;border:solid #6a3a14;border-width:0 0 2px 2px;transform:rotate(-45deg);opacity:.7}
.df-grille .sel{transform:translateY(-3px);box-shadow:0 9px 18px -8px rgba(0,0,0,.8),0 0 0 2px rgba(243,217,164,.6)}
.df-grille .ok.sel{box-shadow:0 0 22px -4px rgba(255,186,100,.9),0 9px 18px -8px rgba(0,0,0,.8),0 0 0 2px rgba(255,236,196,.8)}
.df-grille .k-a::before,.df-grille .k-o::before,.df-grille .k-h::before{content:"";position:absolute;z-index:1;left:50%;top:6px;width:6px;height:6px;margin-left:-3px;border-radius:50%;--p:var(--df-app);
 background:radial-gradient(circle at 34% 30%,#fffaf0,var(--p) 55%,rgba(0,0,0,.3));box-shadow:0 0 5px var(--p)}
.df-grille .k-o::before{--p:var(--df-out)}.df-grille .k-h::before{--p:var(--df-hab)}
.df-grille .ok.k-a::before,.df-grille .ok.k-o::before,.df-grille .ok.k-h::before{box-shadow:0 0 0 1px rgba(90,50,20,.35)}
.df-bs{position:absolute;z-index:1;right:3px;top:3px;width:14px;height:14px;background:var(--df-etoile) center/contain no-repeat;filter:drop-shadow(0 0 3px rgba(190,220,255,.8))}
.df-allume .df-cl{animation:df-allume 1.3s ease-out both}
.df-allume .df-cg{animation:df-eclat 1.5s ease-out both}
.df-eteint .df-cl{animation:df-eteint .8s ease-in both}
@keyframes df-allume{0%{opacity:0}35%{opacity:.75}55%{opacity:.6}100%{opacity:1}}
@keyframes df-eclat{0%{opacity:0;transform:scale(.5)}30%{opacity:.95}100%{opacity:0;transform:scale(1.25)}}
@keyframes df-eteint{from{opacity:1}to{opacity:0}}
.df-act{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:24px 0 0}
.df-bloc{margin:22px 0 0;padding:18px 20px;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.025)}
.df-bloc .ot-k{margin:0 0 6px}
.df-bloc p{margin:0;font-size:15px;line-height:1.55;color:var(--muted)}
.df-rl{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin:14px 0 0}
.df-rl label{display:inline-flex;align-items:center;gap:10px;font-size:14.5px;color:var(--muted)}
.df-stades{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;list-style:none;margin:16px 0 6px;padding:0;position:relative}
.df-stades::before{content:"";position:absolute;left:12%;right:12%;top:39px;height:3px;z-index:0;
 background:radial-gradient(circle,rgba(243,217,164,.75) 0 1.2px,rgba(243,217,164,0) 1.8px) 0 0/9px 3px repeat-x;filter:drop-shadow(0 0 3px rgba(243,217,164,.5))}
.df-stades li{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center;opacity:.42;filter:grayscale(.85);transition:opacity .5s,filter .5s}
.df-stades li.ok{opacity:1;filter:none}
.df-stades img{width:80px;height:80px;object-fit:contain;border-radius:50%;background:radial-gradient(circle at 50% 40%,rgba(255,220,160,.2),rgba(var(--acc-rgb),.12) 46%,rgba(16,14,34,.95) 74%);
 box-shadow:0 0 0 1px rgba(243,217,164,.25),0 0 0 4px rgba(243,217,164,.05)}
.df-stades li.ok img{box-shadow:0 0 0 1px rgba(243,217,164,.7),0 0 0 4px rgba(243,217,164,.08),0 0 28px -6px rgba(255,206,130,.8)}
.df-stades b{font:600 16px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-stades span{font-size:12px;color:var(--dim);font-variant-numeric:tabular-nums}
.df-badges{margin:10px 0 0!important}
.df .ot-r-app{margin-top:16px}
.df-fini{margin:16px 0 0;padding:14px 16px;border-radius:16px;text-align:center;border:1px solid rgba(243,217,164,.55);color:#fff7e8;font-size:15.5px;
 background:radial-gradient(70% 120% at 50% 0%,rgba(255,214,150,.2),rgba(243,217,164,.05) 70%);box-shadow:0 14px 40px -24px rgba(255,200,120,.8)}
/* le chemin des trois étapes (21 et 30 jours), sous le bouton de départ */
.df-chemin{display:grid;gap:14px;max-width:460px;margin:0 auto;padding:0;list-style:none}
.df-chemin li{display:grid;grid-template-columns:40px minmax(0,1fr);gap:14px;align-items:center;text-align:left}
.df-ci{display:flex;align-items:center;justify-content:center;box-sizing:border-box;width:40px;height:40px;padding:0 0 1px;border:1px solid rgba(243,217,164,.7);border-radius:50%;font:600 23px/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums;color:#fff7e8}
.df-chemin b{display:block;font:600 19px/1.25 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.df-chemin small{display:block;margin:2px 0 0;font-size:14px;line-height:1.45;color:var(--muted)}
.df-voie{margin:30px 0 0!important;text-align:center}
.df-voie .ot-k{margin:0 0 14px}
@media(min-width:861px){.df-compo .df-themes{grid-template-columns:repeat(2,minmax(0,1fr))}}   /* à côté de la scène, la colonne est étroite */
.df-bas{margin-top:26px}
@media(max-width:700px){
 .df-themes{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
 .df-themes label{grid-template-columns:1fr;justify-items:center;text-align:center;gap:6px;padding:12px 4px}
 .df-themes small{display:none}
 .df-mins{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
 .df-mins label{min-width:0;padding:10px 6px}
 .df-tete{grid-template-columns:66px minmax(0,1fr) auto;gap:4px 12px}
 .df-medaille{width:66px;height:66px}
 .df-serie{min-width:58px}
 .df-jour{padding:16px 14px 18px}
 .df-jc{font-size:16px}
 .df-stades{grid-template-columns:repeat(4,minmax(min-content,1fr));gap:8px 5px}
 .df-stades img{width:100%;max-width:62px;height:auto;aspect-ratio:1}
 .df-stades::before{top:28px}
 .df-stades b{font-size:14.5px}
 .df-go .ot-btn{width:100%}
}
@media(max-width:349px){.df-themes b{font-size:15px}.df-themes label{padding:10px 3px}}   /* « Concentration » entier, même avec le texte agrandi */
.df-themes.df-une{grid-template-columns:1fr}   /* 25-12 : grand texte sur petit écran, un thème par rangée (defis.js, tient) */
.df-themes.df-une label{grid-template-columns:44px minmax(0,1fr);justify-items:start;text-align:left;gap:12px;min-height:0;padding:9px 14px}
@media(prefers-reduced-motion:reduce){.df-v,.df-pop{animation:none}.df label:hover{transform:none}}
.df-fixe .df-v,.df-fixe .df-pop,.df-fixe .df-fl-v,.df-fixe .df-fl-h,.df-fixe .df-cl,.df-fixe .df-cg,.df-fixe .df-blr img,
.df-fixe .auj::after,.df-fixe .df-medaille::before{animation:none!important}
.df-fixe .df-cl{transition:none}
""" + suivi.CSS + scenes.CSS + tete.CSS


def duree(x):
    """Minutes d'une séance (c.seance)."""
    try: return int(str(x['min']).split()[0])
    except ValueError: return 10


def liste(c, ids):
    """[{id, min}] des séances qui ont une page dans la langue."""
    return [{'id': m, 'min': duree(x)} for m, x in ((m, c.seance(m)) for m in ids) if x]


def minutes_theme(c):
    """Temps par jour offerts pour chaque thème : 20 et 30 min seulement s'il a assez de séances de cette longueur (4), et de
    la longueur plus douce des premiers jours (3)."""
    out = {}
    for th in THEMES:
        S = liste(c, CHOIX[th])
        n = lambda m: sum(FENETRES[m][0] <= s['min'] <= FENETRES[m][1] for s in S)
        out[th] = [m for m in MINUTES if m not in DOUX or (n(m) >= 4 and n(DOUX[m]) >= 3)]
    return out


def outils(c):
    out = {}
    for k in ('respiration', 'jacobson', 'sons', 'bodyscan', 'minuteur', 'humeur'):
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

# Libellés envoyés au script (MDO.t) : ceux qui manquent dans les textes sont simplement ignorés
LIBELLES = ('titre_defi', 'reprendre', 'sous', 'jour_x', 'jour_k', 'k_pratique', 'k_outil', 'k_app', 'k_habitude', 'app_t', 'app_c',
            'c_fait', 'c_defait', 'avenir', 'serie_0', 'serie_1', 'serie_n', 'etat_ok', 'etat_auj', 'etat_passe', 'etat_futur',
            'cell', 'cell_bilan', 'partage_txt', 'partage_fin', 'carte_k', 'carte_k_ok', 'carte_serie', 'carte_record', 'carte_faits', 'carte_nom',
            'carte_m', 'carte_acq', 'carte_plus', 'ics_nom', 'ics_titre', 'ics_ok', 'changer', 'changer_ok', 'recommencer', 'recommencer_ok', 'fini', 'dragon_p',
            'dire_cree', 'dire_fait', 'dire_bilan', 'dire_final', 'ouvrir_outil', 'min_jour', 'commence', 'termine',
            'etape_k', 'semaine', 'pq_t', 'note_ok', 'note_jour', 'acq_1', 'acq_n', 'bilan_k', 'bilan_h', 'bilan_jours',
            'bilan_notes', 'bilan_sans_note', 'bilan_q', 'bilan_futur', 'bilan_rattraper', 'final_k', 'final_h', 'final_futur',
            'final_faits', 'final_record', 'final_notes', 'final_note_1', 'final_acq', 'final_acq_1', 'final_toutes', 'final_notes_t', 'final_honnete',
            'suite_t', 'carte_ok', 'ics_pq', 'grace_ok', 'carte_k_reussi')


def suite(c, o, cles):
    """« Et maintenant ? » du bilan final : autres outils (défi, programme) puis l'app ; [{t, d, h, ico, app}]."""
    out = []
    for k in cles:
        if k in ('defis30', 'nouveau'):   # 12-12 : même page, réglée par le script (#thème-30-minutes)
            if o.get(f'suite_{k}_t'):
                out.append({'t': o[f'suite_{k}_t'], 'd': o[f'suite_{k}_d'], 'h': c.chemin(c.cle) or '#', 'ico': c.icone(c.cle, 'df-sic', 40, c.lang), 'k': k})
            continue
        if k == 'app':
            ico = (f'<img class="df-sic" src="{IMG}dragon-hatchling.webp" width="40" height="40" alt="{c.E(ALT_DRAGON[c.lang]["hatchling"])}" '
                   f'title="{c.E(o["suite_app_t"])}" loading="lazy" decoding="async" data-nosm>')
            out.append({'t': o['suite_app_t'], 'd': o['suite_app_d'], 'h': '/app/', 'ico': ico, 'app': f'{c.cle}-final', 'k': k})
            continue
        h = c.chemin(k)
        if h and o.get(f'suite_{k}_t'): out.append({'t': o[f'suite_{k}_t'], 'd': o[f'suite_{k}_d'], 'h': h, 'ico': c.icone(k, 'df-sic', 40, c.lang), 'k': k})
    return out


CFG = {'n': N, 'cle': 'defis', 'anciennes': ANCIENNES, 'suite': ['defi14', 'defi21', 'defis30', 'nouveau', 'app']}


def rendu(c, o, cfg):
    """L'outil complet : la scène (defis_scenes) tout en haut, puis composer, ou le défi en cours (carte du jour, bilans, grille,
    compétences, historique, rappels, dragon). o = libellés et banque (déjà typographiés) ; cfg = {n : la durée, cle, fixe : 21 ou
    rien, anciennes, semaines, modele, suite}."""
    E = c.E
    fixe, n = cfg.get('fixe'), cfg['n']
    chemin = (f'<div class="df-voie"><p class="ot-k">{E(o["chemin_t"])}</p><ol class="df-chemin">' + ''.join(
        f'<li><span class="df-ci" aria-hidden="true">{i + 1}</span><span><b>{E(o["etapes"][i])}</b><small>{E(t)}</small></span></li>'
        for i, t in enumerate(o['chemin'][:3])) + '</ol></div>')
    themes = ''.join(
        f'<input type="radio" name="df-th" id="df-t-{k}" value="{k}"{" checked" if k == "calme" else ""}><label for="df-t-{k}">'
        f'<i class="df-ico">{peint(c, THEME_IMG[k], 48, 96, 42, 42, o["banque"]["themes"][k]["nom"])}</i><span><b>{E(o["banque"]["themes"][k]["nom"])}</b><small>{E(o["banque"]["themes"][k]["aide"])}</small></span></label>'
        for k in THEMES)
    mins = ''.join(
        f'<input type="radio" name="df-m" id="df-m{m}" value="{m}"{" checked" if m == 5 else ""}><label for="df-m{m}"><b>{m}</b><span>{E(o["min"])}</span></label>'
        for m in MINUTES)
    ids = []
    for k in THEMES:
        for m in SEANCES[k] + CHOIX[k]:
            if m not in ids and c.seance(m): ids.append(m)
    seances = ''.join(f'<template data-s="{m}">{c.seances([m])}</template>' for m in ids)
    stades = ''.join(
        f'<li data-min="{mn}"><img src="/assets/outils/defis/dragon-{k}.webp" alt="{E(ALT_DRAGON[c.lang][k])}" title="{E(o["stades"][k])}" width="{w}" height="200" loading="lazy" decoding="async">'
        f'<b>{E(o["stades"][k])}</b><span>{mn} {E(o["min"])}</span></li>' for k, mn, w in STADES)
    leg = f'<span><i class="a"></i>{E(o["leg_app"])}</span><span><i class="o"></i>{E(o["leg_outil"])}</span>'
    if fixe and o.get('leg_habitude'): leg += f'<span><i class="h"></i>{E(o["leg_habitude"])}</span>'
    leg += f'<span><i class="b"></i>{E(o["leg_bilan"])}</span>'
    suite_h = ''.join(
        f'<li data-k="{E(s["k"])}"><a href="{E(s["h"])}"' + (f' data-ot-app="{E(s["app"])}"' if s.get('app') else '') + f'>{s["ico"]}<span><b>{E(s["t"])}</b>'
        f'<small>{E(s["d"])}</small></span></a></li>' for s in suite(c, o, cfg.get('suite', [])))
    pause = suivi.pauser(c, 'df-pauser', theme=True)   # 24-12 : à la place de « Changer de thème », qui reste pour un défi terminé
    dz = DESSIN.get(c.lang, DESSIN['en'])
    modeles = (seances + ''.join(f'<template data-i="{k}">{peint(c, THEME_IMG[k], 96, 128, 64, 64, o["banque"]["themes"][k]["nom"], "df-mi", carte=128)}</template>' for k in THEMES)
               + f'<template data-g="on">{peint(c, "lanterne-allumee", 40, 80, 17, 34, dz["jour_ok"], "on")}</template>'
               + f'<template data-g="off">{peint(c, "lanterne-eteinte", 40, 80, 17, 34, dz["jour_non"], "off")}</template>'
               + f'<template data-g="faits">{peint(c, "lanterne-allumee", 40, 80, 17, 34, o["final_faits"])}</template>'
               + f'<template data-g="record">{peint(c, "flamme-sur-lotus", 48, 96, 27, 34, o["final_record"], carte=96)}</template>'
               + f'<template data-g="notes">{peint(c, "carnet-de-cuir", 32, 64, 34, 34, o["final_notes"])}</template>'
               + f'<template data-g="acq">{peint(c, "feuille-de-bodhi", 32, 64, 34, 34, o["final_acq"])}</template>'
               + f'<template class="df-suite-tpl"><ul class="df-suite">{suite_h}</ul></template>')
    return (
        f'<div class="df" data-v="compo"{" data-mode=" + chr(34) + str(fixe) + chr(34) if fixe else ""}><div class="df-aura" aria-hidden="true"></div>'
        # la scène, puis à côté (dessous sur téléphone) : 1. composer son défi
        f'<div class="df-haut">{scenes.bloc(c, n)}<div class="df-cote">'
        f'<form class="df-compo df-v" novalidate><button type="button" class="df-reprendre" hidden></button>{suivi.pauses(c, True)}<p class="ot-h">{E(o["titre_compo"])}</p><p class="df-aide">{E(o["aide_compo"])}</p>'
        f'<fieldset class="df-f"><legend class="ot-k">{E(o["q_theme"])}</legend><div class="df-themes">{themes}</div></fieldset>'
        f'<fieldset class="df-f"><legend class="ot-k">{E(o["q_min"])}</legend><div class="df-mins">{mins}</div></fieldset>'
        f'{suivi.attendra(c)}<div class="df-go"><label class="df-date"><span>{E(o["debut_l"])}</span><input type="date" class="df-debut" required></label>'
        f'<button type="submit" class="ot-btn df-creer">{E(o["creer"])}</button></div>{chemin}</form>'
        # 2. le défi en cours : le jour, à côté de la scène
        f'<section class="df-defi" hidden aria-label="{E(o["defi_aria"])}">'
        f'<div class="df-tete"><div class="df-medaille" aria-hidden="true"></div><div class="df-tt"><p class="ot-k df-k"></p><h2 class="ot-r-h df-titre"></h2><p class="df-sous"></p></div>'
        f'<div class="df-serie zero">{flamme(c)}<b class="df-sn">0</b><span class="df-sl"></span></div></div>'
        '<p class="df-grace" hidden></p>'
        f'<article class="df-jour"><div class="df-jh"><button type="button" class="df-nav df-prec" aria-label="{E(o["prec"])}">‹</button>'
        f'<p class="df-jk"></p><button type="button" class="df-nav df-suiv" aria-label="{E(o["suiv"])}">›</button></div>'
        '<p class="df-et"></p><h3 class="df-jt"></h3><p class="df-jp"></p><p class="df-jc"></p><div class="df-jx"></div><div class="df-med" hidden></div>'
        f'<div class="df-ap"><div class="df-pq">{peint(c, "lampe-a-huile", 28, 56, 30, 30, o["pq_t"])}<b>{E(o["pq_t"])}</b><p class="df-pqt"></p></div>'
        f'<p class="df-aq"><span>{E(o["aq_t"])}</span><b class="df-aqt"></b></p></div>'
        f'<div class="df-fin"><button type="button" class="ot-btn df-fait" aria-pressed="false">{E(o["c_fait"])}</button>{suivi.auto(c)}<small class="df-fs"></small></div>{suivi.jour(c)}'
        f'<div class="df-note"><label class="df-nl" for="df-nt">{E(o["note_l"])} <span>({E(o["note_f"])})</span></label>'
        f'<textarea id="df-nt" class="df-nt" rows="2" maxlength="{suivi.NOTE}" placeholder="{E(o["note_ph"])}" aria-describedby="df-na"></textarea>'
        '<p class="df-nm"><span class="df-ns" role="status"></span><span class="df-nn" aria-hidden="true"></span></p>'
        f'<p class="df-na" id="df-na">{E(o["note_aide"])}</p></div>'
        '<section class="df-bilan" aria-labelledby="df-blh" hidden></section>'
        '<p class="df-fini" hidden></p></article></section></div></div>'
        # la suite du défi, sur toute la largeur
        f'<div class="df-defi df-bas" hidden>'
        f'<div class="df-gh"><p class="ot-k">{E(o["grille_t"])}</p><span class="df-leg">{leg}</span></div><ol class="df-grille"></ol>'
        f'<div class="df-acq"><p class="ot-k"><span>{E(o["acq_t"])}</span><span class="df-acqn"></span></p><ul class="df-chips df-acql"></ul>'
        f'<p class="df-acq0">{E(o["acq_0"])}</p></div>{suivi.histoire(c)}'
        f'<div class="df-act"><button type="button" class="ot-btn2 df-partage">{E(o["partager"])}</button>'
        f'<button type="button" class="ot-btn2 df-carte">{E(o["carte_b"])}</button>'
        f'<button type="button" class="ot-btn2 df-refaire">{E(o["recommencer"])}</button>'
        f'{pause[0]}<button type="button" class="ot-btn2 df-changer" hidden>{E(o["changer"])}</button></div>{pause[1]}{suivi.pauses(c)}'
        f'<div class="df-bloc df-rappel"><p class="ot-k">{E(o["rappel_t"])}</p><p>{E(o["rappel_aide"])}</p>'
        f'<div class="df-rl"><label>{E(o["heure_l"])} <input type="time" class="df-heure" value="08:00"></label>'
        f'<button type="button" class="ot-btn df-ics">{E(o["ics_b"])}</button></div></div>'
        f'<div class="df-bloc df-dragon"><p class="ot-k">{E(o["dragon_t"])}</p><p class="df-dp"></p><ol class="df-stades">{stades}</ol>'
        f'<p class="df-badges">{E(o["badges_p"])}</p>' + c.bloc_app(o['app_fin'], 'resultat') + '</div></div>' + suivi.passes(c) + suivi.choisir(c) +
        '<span class="ot-sr df-dire" role="status" aria-live="polite"></span>'
        f'<div hidden>{modeles}</div></div>')


def config(c, o, cfg):
    """Réglages et banque envoyés au script (MDO.D.defis) et libellés (MDO.t)."""
    fixe = cfg.get('fixe') or 0
    passes, sv = suivi.config(c)
    return {
        'defisPasses': passes, 'defisScenes': scenes.config(c, [cfg['n']] + cfg.get('anciennes', [])), 'defisMeds': suivi.catalogue(c),
        'defis': {'n': cfg['n'], 'anciennes': cfg.get('anciennes', []), 'minutes': MINUTES, 'themes': THEMES, 'outilsTheme': OUTILS_THEME, 'seances': {k: liste(c, SEANCES[k]) for k in THEMES},
                  'choix': {k: liste(c, CHOIX[k]) for k in THEMES}, 'fenetres': FENETRES, 'minutesTheme': minutes_theme(c),
                  'outils': outils(c), 'stades': [[k, mn] for k, mn, _ in STADES], 'banque': o['banque'],
                  'cle': cfg['cle'], 'nFixe': fixe, 'semaines': bool(cfg.get('semaines')),
                  'modele': cfg.get('modele'), 'habitudes': o.get('habitudes') if fixe else None,
                  'etapes': o['etapes'], 'questions': o['questions']},
        't': dict({k: o[k] for k in LIBELLES if k in o}, **sv, **scenes.mots(c)),
    }


def widget(c):
    return rendu(c, c.o, CFG)


def entete(c):
    return tete.script(CFG['cle'], 0, {n: scenes.de(n) for n in [N] + ANCIENNES})


def donnees(c):
    return config(c, c.o, CFG)


def ld(c):
    o = c.o
    return [{'@type': 'WebApplication', 'name': o.get('aria') or c.d.get('h1'), 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Web', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}}]
