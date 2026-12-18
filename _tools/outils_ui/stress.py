# -*- coding: utf-8 -*-
"""Test de stress (08-12-2026, doublé le 11-12) : vingt questions sur les deux dernières semaines (jamais → très souvent),
score de 0 à 60, quatre paliers nommés avec douceur, et cinq zones (corps, pensées, émotions, repos, rythme) qui disent où
le stress pèse le plus. Bilan sur mesure : portrait de la zone dominante, trois conseils tirés des réponses, un premier
pas, outils et séances de cette zone. NON MÉDICAL : questions écrites pour le site (aucune échelle clinique reprise), rien
n'est envoyé, seul le dernier résultat reste dans le navigateur.
Moteur : assets/outils/parcours.js (mode « score », sous-scores par axe, data-si, bouton « revoir »). Calcul du palier
(ramené à 60 points, un ancien passage à 10 questions reste juste), rang des zones, jauge, décor des questions et rappel
du résultat précédent : assets/outils/stress.js (MDO_PC). Les blocs communs aux quatre paliers (portrait, conseils, premier
pas, outils, séances des zones) sont écrits une fois dans <template data-st-commun> ; stress.js les recopie dans chaque
modèle de résultat au chargement. Images peintes (style de l'app) : assets/outils/stress/.
Textes : _tools/outils/stress_<langue>.json (clé « outil »).
12-12 (tour 3) : juste après le bilan, « Une minute pour souffler » (4-6, sans son, lancée par un bouton) et le défi 7 jours
calme déjà réglé ; parmi les boutons de fin, « Refaire dans deux semaines » (un rendez-vous daté, rappel.js), qui ramène à
la comparaison avec ce résultat."""
import math, re
import seances_quiz as sq

JS = ['commun', 'rappel', 'stress', 'parcours']   # 12-12 (tour 3) : rappel.js pour « Refaire dans deux semaines »
# Zones (axes) et leurs questions, de la plus parlante à la moins parlante : cet ordre classe les conseils
AXES = {
    'corps': ['souffle', 'coeur', 'corps', 'detente'],
    'pensees': ['pensees', 'inquietude', 'liste', 'attention'],
    'emotions': ['irritabilite', 'alerte', 'larmes', 'soutien'],
    'repos': ['sommeil', 'reveils', 'recup', 'soirees'],
    'rythme': ['charge', 'temps', 'pause', 'energie'],
}
ORDRE_AXES = ['corps', 'pensees', 'emotions', 'repos', 'rythme']   # départage deux zones à égalité
AXE_DE = {q: a for a, qs in AXES.items() for q in qs}
# Questions dans l'ordre du test (une zone après l'autre) ; « pause » et « soutien » (ce qui aide) se comptent à
# l'envers : « jamais » = 3 points. Une question dont les options changent prend un nouvel id.
QUESTIONS = ['corps', 'pensees', 'charge', 'sommeil', 'irritabilite', 'souffle', 'inquietude', 'pause', 'reveils', 'alerte',
             'coeur', 'attention', 'energie', 'recup', 'larmes', 'detente', 'liste', 'temps', 'soirees', 'soutien']
INVERSES = {'pause', 'soutien'}
# Icônes peintes (11-12 soir, assets/outils/icones/, présentation commune décrite dans parcours.js) : une par question,
# au-dessus du titre (elles remplacent l'icône de zone qui précédait le libellé de la zone) ; aucune ne reprend une icône
# de zone du bilan. Libellés courts (outil.qc du JSON) : repris dans les pastilles de réponse des conseils.
ICONES = {'corps': 'q-main-sur-ventre', 'pensees': 'q-labyrinthe', 'charge': 'q-coffre-parchemins', 'sommeil': 'q-masque-de-nuit',
          'irritabilite': 'q-braises', 'souffle': 'q-souffle-profil', 'inquietude': 'q-vague-rocher', 'pause': 'q-theiere',
          'reveils': 'q-hibou', 'alerte': 'q-gong', 'coeur': 'q-tambour-taiko', 'attention': 'q-libellule', 'energie': 'q-escargot',
          'recup': 'q-chat-endormi', 'larmes': 'q-feuille-goutte', 'detente': 'q-corps-allonge', 'liste': 'q-livre-et-plume',
          'temps': 'q-sablier', 'soirees': 'q-lanterne-allumee', 'soutien': 'q-grues-en-coeur'}
MAXI = 3 * len(QUESTIONS)
assert sorted(QUESTIONS) == sorted(AXE_DE) and len(set(QUESTIONS)) == len(QUESTIONS)
# Paliers : (score minimal, maximal, clé) sur 60 ; chaque palier occupe un quart de la jauge
PALIERS = [(0, 14, 'calme'), (15, 29, 'tension'), (30, 44, 'charge'), (45, 60, 'forte')]
ZONES = {'calme': '125,200,170', 'tension': '226,194,133', 'charge': '236,156,104', 'forte': '226,122,138'}
SEUIL = 40   # une zone « ressort » à 40 % de ses points (5 sur 12) : portrait, premier pas, outils et séances à son nom
COULEUR_AXE = {'corps': '125,200,170', 'pensees': '150,165,235', 'emotions': '236,150,172', 'repos': '226,194,133', 'rythme': '110,200,230'}
# Séances de fin de test (18-12, seances_quiz.py) : à chaque signe ses séances, courtes et longues, avec la phrase qui reprend
# ta réponse (outil.medis : « Tes pensées ont {r:pensees} tourné en boucle : … »). D'abord les signes de ta zone la plus
# chargée, puis ceux que tu as notés « très souvent », « souvent », « parfois ». La première, ou la deuxième, va avec ton
# palier (BASES) ; pour les signes de la nuit, seulement des séances calmes (sq.CALMES).
SIGNES = {
    'souffle': ('souffle_corps', 'corps01=souffle_corps corps04=souffle_lumiere appren02 corps02 chi02'),
    'coeur': ('coeur_sens', 'corps07=coeur_sens 4minut04=coeur_objet 4minut01 lieux04 corps04 shaman03'),
    'corps': ('corps_zones', '4minut05=corps_zones appren01=corps_regions tradi07 corps02 corps05 chi02 chi04'),
    'detente': ('detente_cascade', 'corps05=detente_cascade lieux02=detente_pagode 4minut05 lieux04 guides05 chi01 corps04'),
    'pensees': ('pensees_trains', 'appren05=pensees_trains buddhi03=pensees_epee 4minut04 tradi02 tradi01 chi02 consci03 consci06'),
    'inquietude': ('pire_objet', '4minut04=pire_objet ombre03=pire_sentinelle shaman03 buddhi04 appren03 tradi01'),
    'liste': ('liste_point', 'appren02=liste_point 4minut10 croiss08 consci06=liste_vide tradi02'),
    'attention': ('attention_point', 'tradi02=attention_point appren02=attention_souffle visual03 visual04 4minut03 chi02 corpsc04'),
    'irritabilite': ('agace_dispute', '4minut06=agace_dispute croiss01=agace_accueil 4minut05 buddhi02 corps05 cons06'),
    'alerte': ('sursaut_refuge', '4minut01=sursaut_refuge appren07=sursaut_sens shaman03 lieux04 guides03'),
    'larmes': ('larmes_accueil', 'croiss01=larmes_accueil cons06=larmes_paix guides03 savoir02 tradi03 ombre02'),
    'sommeil': ('soucis_sommeil', 'corpsc03=soucis_sommeil+ tradi10=soucis_bilan corps04 cons02 lieux02 guides01'),
    'reveils': ('reveils_voix', 'reves02=reveils_voix+ lieux04 corps05 corps04'),
    'recup': ('recup_lumiere', 'corps04=recup_lumiere consci02=recup_repos lieux05 chi01 chi02'),
    'soirees': ('soir_bilan', 'tradi10=soir_bilan lieux07=soir_aurores croiss03 lieux02 guides01'),
    'charge': ('charge_vite', '4minut04=charge_vite learnFirstSilence=charge_silence croiss08 4minut10 lieux04 guides05'),
    'temps': ('temps_bouchee', 'tradi05=temps_marche appren06=temps_bouchee lieux03 chi04 4minut01'),
    'energie': ('energie_mains', 'chi01=energie_mains 4minut10=energie_elan chi02 corps04'),
}
# Ce qui aide, quand ça manque : la phrase change avec la réponse (jamais, parfois)
AIDES = {
    'soutien': {3: ('confier_jamais', 'cons06=confier_jamais guides01=confier_guides tradi04 savoir02'),
                2: ('confier_peu', 'cons06=confier_peu guides01=confier_guides tradi04 savoir02')},
    'pause': {3: ('pause_jamais', '4minut01=pause_jamais lieux02 4minut03 corps05 guides05'),
              2: ('pause_rare', '4minut01=pause_rare lieux02 4minut03 corps05 guides05')},
}
NUIT = {'sommeil', 'reveils', 'soirees'}
assert all(x[0] in sq.CALMES for q in NUIT for x in sq.suite(*SIGNES[q]))
_TOUS = [(a, q) for a in ORDRE_AXES for q in AXES[a] if q in SIGNES]
_AIDES = [(q, v, x) for q, t in AIDES.items() for v, x in t.items()]
REGLES = sq.regles([(f'rang:{a}=1 & v:{q}>=2', *SIGNES[q]) for a, q in _TOUS] + [(f'rang:{AXE_DE[q]}=1 & v:{q}={v}', *x) for q, v, x in _AIDES]
                   + [(f'v:{q}>=3', *SIGNES[q]) for _, q in _TOUS] + [(f'v:{q}={v}', *x) for q, v, x in _AIDES]
                   + [(f'v:{q}=2', *SIGNES[q]) for _, q in _TOUS]
                   + [('cle:calme & v:pause<=1', 'appui_pause', 'lieux02=appui_pause 4minut03 lieux01 guides05'),
                      ('cle:calme & v:soutien<=1', 'appui_lien', 'guides01=appui_lien tradi04 cons06 croiss03')]
                   + [(f'v:{q}=1', *SIGNES[q]) for _, q in _TOUS])
# Les séances de chaque palier, courtes et longues : l'une d'elles ouvre la liste, ou la suit
BASES = sq.bases({
    'calme': ('calme_1', '4minut03=calme_1 tradi07=calme_2 appren02=calme_3 croiss03 lieux02 lieux04 tradi04 guides01 appren07 lieux01 visual02 miniav01'),
    'tension': ('tension_1', '4minut01=tension_1 4minut05=tension_2 corps01=tension_3 corps04 lieux04 corps05 lieux02 appren02 guides05 chi02'),
    'charge': ('charge_1', 'cons06=charge_1 corps05=charge_2 4minut01=charge_3 4minut05 corps04 lieux04 tradi07 lieux02 guides05 shaman03'),
    'forte': ('forte_1', 'cons06=forte_1 4minut01=forte_2 corps05=forte_3 4minut05 lieux04 corps04 ombre01 shaman03 guides03'),
})
# Une période très chargée n'est pas le moment de descendre vers ses peurs ; les larmes non plus n'ont pas besoin d'un décor à traverser
EXCLUS_SEANCES = [('cle:forte', 'ombre03 buddhi04 ombre02 savoir02')]
VISE = {'calme': 15, 'tension': 10, 'charge': 7, 'forte': 5}   # minutes visées : plus la période pèse, plus les séances sont courtes
MIX = [(0, 7), (18, 999)]   # dans chaque liste, une séance courte et une longue au moins (la longue dit « pour un jour où tu as plus de temps »)
# Les deux zones les plus chargées se répondent (outil.duos, clés dans l'ordre d'ORDRE_AXES)
DUOS = [(a, b) for i, a in enumerate(ORDRE_AXES) for b in ORDRE_AXES[i + 1:]]
# « Ce que tes réponses disent ensemble » : deux réponses reliées par une phrase (outil.liens_rep), deux au plus
LIENS = [
    ('v:larmes>=2 & v:soutien>=2', 'larmes_soutien'), ('v:pensees>=2 & v:sommeil>=2', 'pensees_sommeil'),
    ('v:charge>=2 & v:pause>=2', 'charge_pause'), ('v:inquietude>=2 & v:coeur>=2', 'pire_coeur'),
    ('v:irritabilite>=2 & v:recup>=2', 'agace_recup'), ('v:corps>=2 & v:souffle>=2', 'corps_souffle'),
    ('v:liste>=2 & v:attention>=2', 'liste_attention'), ('v:soirees>=2 & v:sommeil>=2', 'soir_sommeil'),
    ('v:alerte>=2 & v:detente>=2', 'sursaut_detente'), ('v:temps>=2 & v:energie>=2', 'temps_energie'),
    ('v:reveils>=2 & v:pensees>=2', 'reveils_pensees'), ('v:charge>=2 & v:irritabilite>=2', 'charge_agace'),
    ('v:attention>=2 & v:recup>=2', 'attention_recup'), ('v:larmes>=2 & v:soutien<=1', 'larmes_appui'),
    ('v:corps>=2 & v:pensees<=1', 'corps_tete'),
    ('v:pensees>=2 & v:corps<=1', 'tete_corps'), ('cle:calme & v:pause<=1', 'calme_pause'), ('cle:calme & v:soutien<=1 & v:pause>=2', 'calme_lien'),
]
# Outils du site : trois par zone dominante, sinon les trois de toujours
OUTILS_AXE = {'corps': ['sphere', 'jacobson', 'bodyscan'], 'pensees': ['mandala', 'minuteur', 'respiration'],
              'emotions': ['humeur', 'sphere', 'sons'], 'repos': ['sommeil', 'calcsommeil', 'sons'],
              'rythme': ['minuteur', 'respiration', 'sons']}
OUTILS = ['respiration', 'sphere', 'jacobson']
PLAN = {'sphere': {'fr': '/fr/outils/inspirer-expirer.html', 'en': '/en/tools/breathing-bubble.html', 'es': '/es/herramientas/inhala-exhala.html'},
        'jacobson': {'fr': '/fr/outils/relaxation-musculaire-progressive.html', 'en': '/en/tools/progressive-muscle-relaxation.html',
                     'es': '/es/herramientas/relajacion-muscular-progresiva.html'}}
ACC = {'respiration': '125,200,170', 'sphere': '120,190,220', 'jacobson': '230,170,120', 'bodyscan': '160,140,255',
       'mandala': '200,150,255', 'minuteur': '212,175,106', 'humeur': '240,170,70', 'sons': '110,200,230',
       'sommeil': '130,150,240', 'calcsommeil': '142,167,255'}

# Images peintes (icônes de l'app, jauge et galets peints pour l'outil) : fichier → (tailles en px, texte alternatif par langue)
B = '/assets/outils/stress/'
IMG = {
    'galets': ('galets-empiles-feuilles-vertes', (110, 220), {
        'fr': 'Galets empilés entre des feuilles vertes', 'en': 'Stacked pebbles among green leaves', 'es': 'Piedras apiladas entre hojas verdes'}),
    'corps': ('axe-corps-mains-sur-le-coeur', (64, 128), {
        'fr': 'Personne aux yeux fermés, les mains sur le cœur', 'en': 'Person with eyes closed and hands on the heart',
        'es': 'Persona con los ojos cerrados y las manos sobre el corazón'}),
    'pensees': ('axe-pensees-spirale-de-pierre', (64, 128), {
        'fr': 'Spirale gravée dans une pierre couverte de mousse', 'en': 'Spiral carved into a stone with moss',
        'es': 'Espiral tallada en una piedra con musgo'}),
    'emotions': ('axe-emotions-coeur-de-quartz-rose', (64, 128), {
        'fr': 'Cœur de quartz rose posé sur un lotus doré', 'en': 'Rose quartz heart on a golden lotus',
        'es': 'Corazón de cuarzo rosa sobre un loto dorado'}),
    'repos': ('axe-repos-lanterne-de-lune', (64, 128), {
        'fr': 'Lanterne dorée où brille un croissant de lune', 'en': 'Golden lantern with a glowing crescent moon',
        'es': 'Farol dorado con una luna creciente encendida'}),
    'rythme': ('axe-rythme-tourbillon-d-eau', (64, 128), {
        'fr': 'Tourbillon d’eau bleue et d’écume', 'en': 'Swirl of blue water and foam', 'es': 'Remolino de agua azul y espuma'}),
    'pas': ('premier-pas-mains-et-feuille', (62, 124), {
        'fr': 'Mains ouvertes qui laissent s’envoler une feuille', 'en': 'Open hands letting a leaf fly away',
        'es': 'Manos abiertas que dejan volar una hoja'}),
    'note': ('note-bougie-etoilee', (40, 80), {
        'fr': 'Bougie bleu nuit et étoilée sur un socle doré', 'en': 'Starry midnight blue candle on a golden stand',
        'es': 'Vela azul noche con estrellas sobre una base dorada'}),
    'jauge': ('jauge-arc-emaux-quatre-zones', (330, 660), {
        'fr': 'Jauge en arc aux quatre émaux, du vert du calme au rose de la forte charge',
        'en': 'Arc gauge in four enamels, from the green of calm to the rose of a heavy load',
        'es': 'Indicador en arco de cuatro esmaltes, del verde de la calma al rosa de la carga'}),
}
TITRE_JAUGE = {'fr': 'Échelle de stress en quatre paliers', 'en': 'Stress scale in four levels', 'es': 'Escala de estrés en cuatro niveles'}
# Couronne de l'accueil : angle de chaque zone autour des galets (0° = droite, -90° = haut) ; boîte, centre, rayon, icônes
# et galets en px (à peine plus haute que l'ancienne jauge d'accueil : 264 x 164 au lieu de 260 x 143)
DECO = {'l': 264, 'h': 164, 'cx': 132, 'cy': 112, 'r': 90, 'ic': 44, 'g': 110, 'gy': 50}
ORBITE = [('corps', -166), ('pensees', -128), ('emotions', -90), ('repos', -52), ('rythme', -14)]


def _set(f, n):
    """Image en 1x / 2x pour CSS : url() de repli puis image-set (préfixé pour les anciens Safari)."""
    a, b = f'{B}{f}-{n[0]}.webp', f'{B}{f}.webp'
    return (f'background-image:url({a});background-image:-webkit-image-set(url({a}) 1x,url({b}) 2x);'
            f'background-image:image-set(url({a}) 1x,url({b}) 2x)')


def _css():
    ax = ''.join(f'.st .ot-cl li[data-axe={a}]::before{{{_set(IMG[a][0], IMG[a][1])}}}\n'
                 f'.st .ot-cl li[data-axe={a}]{{--ax:{COULEUR_AXE[a]}}}\n' for a in ORDRE_AXES)
    sp = 'galets-frequence-quatre-piles'
    d = DECO
    deco = (f".st-deco{{position:relative;width:min({d['l']}px,100%);height:{d['h']}px;margin:0 auto 10px}}\n"
            f".st-halo{{top:{d['cy']}px;width:{2 * d['r'] + 36}px;height:{2 * d['r'] + 36}px;margin:-{d['r'] + 18}px 0 0 -{d['r'] + 18}px}}\n"
            f".st-orb::before{{left:calc(50% - {d['r']}px);top:{d['cy'] - d['r']}px;width:{2 * d['r']}px;height:{2 * d['r']}px}}\n"
            f".st-orb li,.st-orb img{{width:{d['ic']}px;height:{d['ic']}px}}\n"
            f".st-deco-g{{top:{d['gy']}px;width:{d['g']}px;height:{d['g']}px;margin-left:-{d['g'] // 2}px}}\n")
    return _CSS.replace('/*DECO*/', deco).replace('/*AXES*/', ax).replace('/*PILES*/', _set(sp, (256, 512))).replace('/*JAUGE*/', _set(IMG['jauge'][0], IMG['jauge'][1])) \
              .replace('/*FEUILLE*/', _set('puce-feuille-verte', (20, 40)))


_CSS = """
.st{position:relative}
.st .ot-pc-intro{padding-top:0}
/* accueil : les galets de l'outil, et les cinq zones du test peintes en couronne */
.st-halo{position:absolute;left:50%;border-radius:50%;pointer-events:none;
 background:radial-gradient(closest-side,rgba(243,217,164,.3),rgba(125,200,170,.12) 52%,rgba(10,10,20,0));animation:st-halo 8s ease-in-out infinite}
@keyframes st-halo{0%,100%{opacity:.6;transform:scale(.92)}50%{opacity:1;transform:scale(1.06)}}
.st-orb{list-style:none;margin:0;padding:0;position:absolute;inset:0}
.st-orb::before{content:"";position:absolute;box-sizing:border-box;border-radius:50%;
 border:1px dashed rgba(243,217,164,.3);-webkit-mask:linear-gradient(#000 38%,transparent 60%);mask:linear-gradient(#000 38%,transparent 60%)}
.st-orb li{position:absolute;margin:0;padding:0}
.st-orb img{display:block;filter:drop-shadow(0 4px 7px rgba(0,0,0,.55)) drop-shadow(0 0 9px rgba(243,217,164,.2));
 animation:st-flotte 7s ease-in-out infinite;animation-delay:calc(var(--i) * -1.4s)}
@keyframes st-flotte{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
.st-deco-g{position:absolute;left:50%;filter:drop-shadow(0 10px 14px rgba(0,0,0,.6))}
/*DECO*//* questions : l'icône peinte de la zone, puis quatre tuiles où la pile de galets monte avec la fréquence */
.st .ot-pc-aide:not([hidden]){display:flex}
.st .ot-pc-aide{align-items:center;gap:10px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.st .ot-pc-q.st-zone .ot-pc-aide{animation:st-zone .5s ease-out}
@keyframes st-zone{0%{opacity:0;transform:translateY(4px)}100%{opacity:1;transform:none}}
.st .ot-pc-opts{grid-template-columns:repeat(4,minmax(0,1fr))}
.st .ot-pc-opts label{flex-direction:column;justify-content:flex-end;gap:9px;min-height:128px;padding:12px 8px 14px;text-align:center;font-size:15.5px}
.st .ot-pc-opts .ot-pc-c{display:none}
.st .ot-pc-opts label::after{content:"";order:-1;flex:none;width:64px;height:62px;background:0 100%/256px 62px no-repeat;/*PILES*/;
 filter:saturate(.55) brightness(.8);transition:filter .2s,transform .25s}
.st .ot-pc-opts label:nth-of-type(2)::after{background-position:-64px 100%}
.st .ot-pc-opts label:nth-of-type(3)::after{background-position:-128px 100%}
.st .ot-pc-opts label:nth-of-type(4)::after{background-position:-192px 100%}
.st .ot-pc-opts label:hover::after{filter:saturate(.85) brightness(.95);transform:translateY(-2px)}
.st .ot-pc-opts input:checked+label::after{filter:drop-shadow(0 0 9px rgba(243,217,164,.5));animation:st-pose .55s cubic-bezier(.3,1.5,.5,1)}
@keyframes st-pose{0%{transform:translateY(-9px) scale(.95)}100%{transform:none}}
/*AXES*/
/* résultat : jauge peinte (émaux et or), perle qui roule jusqu'au score */
.st-jauge{position:relative;width:min(100%,330px);margin:4px auto 0}
.st-g{position:relative}
.st-g img{display:block;width:100%;height:auto;filter:saturate(.3) brightness(.48)}
.st-g-vif{--f:0;position:absolute;inset:0;background:0 0/100% 100% no-repeat;/*JAUGE*/;
 -webkit-mask:conic-gradient(from -90deg at 50% 92.42%,#000 max(0deg,calc(var(--f) * 180deg - 1.5deg)),transparent calc(var(--f) * 180deg));
 mask:conic-gradient(from -90deg at 50% 92.42%,#000 max(0deg,calc(var(--f) * 180deg - 1.5deg)),transparent calc(var(--f) * 180deg));
 filter:drop-shadow(0 0 7px rgba(243,217,164,.4));transition:--f 1.8s cubic-bezier(.22,.9,.24,1)}
@property --f{syntax:'<number>';inherits:true;initial-value:0}
.st-pt{position:absolute;left:10%;top:19.7%;width:80%;aspect-ratio:1;transform:rotate(-90deg);transition:transform 1.8s cubic-bezier(.22,.9,.24,1);pointer-events:none}
.st-pt i{position:absolute;left:50%;top:0;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;
 background:radial-gradient(circle at 34% 30%,#fffdf6 0 9%,#fbeac4 22%,#e9c47c 47%,#b58439 73%,#6c481b 100%);
 box-shadow:0 0 0 1px rgba(255,240,205,.35),0 0 14px 4px rgba(243,217,164,.5),0 3px 6px rgba(0,0,0,.55)}
.st-val{position:absolute;left:0;right:0;bottom:2%;margin:0;text-align:center;line-height:1}
.st-val b{display:block;font:500 clamp(46px,11vw,62px)/1 'Cormorant Garamond',Georgia,serif;color:#fff7e8;font-variant-numeric:lining-nums proportional-nums;
 text-shadow:0 2px 14px rgba(0,0,0,.6)}
.st-val span{display:block;margin-top:4px;font:600 11.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}
.st-leg{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 8px;list-style:none;padding:0;margin:16px 0 20px}
.st-leg li{display:inline-flex;align-items:center;gap:8px;padding:7px 12px;border-radius:99px;border:1px solid rgba(255,255,255,.1);
 font:500 13px/1.1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim)}
.st-leg li::before{content:"";width:12px;height:12px;border-radius:50%;opacity:.5;box-shadow:0 1px 2px rgba(0,0,0,.6);
 background:radial-gradient(circle at 34% 30%,rgba(255,255,255,.95) 0 11%,rgba(255,255,255,0) 34%),radial-gradient(circle at 50% 58%,rgb(var(--z)) 0 50%,rgba(var(--z),.6) 76%,#1b1830 100%)}
.st-leg li.on{border-color:rgba(var(--z),.75);background:rgba(var(--z),.12);color:#fff7e8}
.st-leg li.on::before{opacity:1;box-shadow:0 0 10px rgb(var(--z)),0 1px 2px rgba(0,0,0,.6)}
.st-r .ot-r-h em{background-image:linear-gradient(180deg,#fff9ec 30%,rgb(var(--z)))}
.st-avant{margin:-6px 0 18px;text-align:center;font-size:14px;line-height:1.5;color:var(--dim)}
/* où ton stress pèse le plus : icône peinte de la zone, puis cinq tubes de verre */
.st-por>p{display:flex;gap:14px;align-items:center}
.st-por img{flex:none;width:64px;height:64px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.55)) drop-shadow(0 0 16px rgba(243,217,164,.18))}
.st-duo{margin:-4px 0 16px;font-size:15.5px;line-height:1.6;color:var(--ink)}
.st-appui{display:flex;gap:10px;align-items:flex-start;margin:-4px 0 16px;font-size:14.5px;line-height:1.55;color:var(--muted)}
.st-appui::before{content:"";flex:none;width:20px;height:20px;margin-top:1px;background:center/contain no-repeat;/*FEUILLE*/}
.st .ot-cl{gap:12px;margin:4px 0 22px}
.st .ot-cl li{grid-template-columns:34px minmax(0,1.05fr) minmax(0,2fr) 46px;gap:10px}
.st .ot-cl li::before{content:"";width:34px;height:34px;background:center/contain no-repeat;filter:drop-shadow(0 3px 5px rgba(0,0,0,.5))}
.st .ot-cl i{height:12px;background:linear-gradient(180deg,rgba(0,0,0,.45),rgba(255,255,255,.05));box-shadow:inset 0 1px 3px rgba(0,0,0,.7),0 0 0 1px rgba(255,255,255,.08)}
.st .ot-cl b{background:linear-gradient(180deg,rgba(255,255,255,.6),rgba(255,255,255,0) 55%),linear-gradient(90deg,rgba(var(--ax,125,200,170),.5),rgb(var(--ax,125,200,170)));
 box-shadow:0 0 12px rgba(var(--ax,125,200,170),.55)}
/* conseils (feuilles peintes), premier pas, note */
.st .st-cs li::before{content:"";left:0;top:3px;width:18px;height:18px;background:center/contain no-repeat;/*FEUILLE*/}
.st .st-cs+.st-cs{margin-top:-10px}
.st-pas{display:flex;gap:14px;align-items:center;margin:4px 0 20px;padding:14px 16px;border-radius:18px;border:1px solid rgba(243,217,164,.34);
 background:radial-gradient(120% 140% at 0% 0%,rgba(243,217,164,.12),rgba(243,217,164,.02) 60%)}
.st-pas img{flex:none;width:62px;height:62px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.5))}
.st-pas .ot-r-t{margin:0 0 5px}
.st-pas p:not(.ot-r-t){margin:0;font-size:15.5px;line-height:1.55;color:var(--ink)}
.st-pas p.st-pas-m:not(.ot-r-t){margin:6px 0 0}.st-pas-m a{color:var(--gold);font-weight:600;text-underline-offset:3px}
.st-note{display:flex;gap:12px;align-items:flex-start;margin:4px 0 20px;padding:13px 16px;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.35);
 background:rgba(var(--acc-rgb),.07);font-size:14.5px;line-height:1.55;color:var(--ink)}
.st-note img{flex:none;width:40px;height:40px;margin:-3px 0 0;filter:drop-shadow(0 3px 6px rgba(0,0,0,.5))}
.st-note p{margin:0}.st-note p+p{margin-top:6px}
.st-outils{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.st-outils a{display:flex;align-items:center;gap:11px;height:100%;box-sizing:border-box;padding:11px 12px;border-radius:16px;text-decoration:none;
 border:1px solid rgba(var(--acc-rgb),.32);background:linear-gradient(180deg,rgba(var(--acc-rgb),.08),rgba(255,255,255,.01));transition:border-color .15s,background .15s}
.st-outils a:hover{border-color:rgba(var(--acc-rgb),.75);background:rgba(var(--acc-rgb),.12)}
.st-oi{flex:0 0 48px;display:flex;align-items:center;justify-content:center;width:48px;height:48px;border-radius:50%;
 background:radial-gradient(circle at 50% 40%,rgba(var(--acc-rgb),.26),rgba(var(--acc-rgb),0) 70%)}
.st-oi img.ot-ic{width:44px;height:44px;filter:drop-shadow(0 3px 5px rgba(0,0,0,.45))}
.st-outils b{display:block;font:600 17.5px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.st-outils em{display:block;margin-top:2px;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--muted)}
@media(max-width:760px){.st-outils{grid-template-columns:1fr}}
/* tour 3 : une minute pour souffler, juste après le bilan (le halo suit le souffle) ; le défi 7 jours calme ; le rappel */
.st-sf{display:grid;grid-template-columns:112px minmax(0,1fr);gap:6px 16px;align-items:center;margin:2px 0 20px;padding:14px 16px;border-radius:18px;
 border:1px solid rgba(var(--z),.4);background:radial-gradient(120% 140% at 0 0,rgba(var(--z),.13),rgba(var(--z),.02) 60%)}
.st-sf-v{position:relative;width:112px;height:112px;display:flex;align-items:center;justify-content:center}
.st-sf-h{position:absolute;inset:4px;border-radius:50%;pointer-events:none;
 background:radial-gradient(closest-side,rgba(var(--z),.55),rgba(var(--z),.16) 62%,rgba(var(--z),0));transform:scale(var(--s,.84));transition:transform 1.2s ease-in-out}
.st .st-sf-v img{position:relative;width:84px;height:84px;filter:drop-shadow(0 6px 10px rgba(0,0,0,.55))}
.st-sf .ot-r-t{margin:0 0 4px}
.st-sf-p{margin:0;font-size:15px;line-height:1.55;color:var(--ink)}
.st-sf-ph{margin:10px 0 7px;min-height:1.25em;font:600 15px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;color:#fff7e8;font-variant-numeric:tabular-nums}
.st-sf .ot-barre{max-width:260px;margin:0 0 12px}
.st-sf-defi{grid-column:1/-1;display:flex;align-items:center;gap:10px;margin-top:6px;padding-top:12px;border-top:1px solid rgba(255,255,255,.08);
 font-size:14px;line-height:1.45;color:var(--gold);text-decoration:none}
.st .st-sf-defi img.ot-ic{flex:none;width:30px;height:30px}
.st-sf-defi:hover span{text-decoration:underline;text-underline-offset:3px}
.st-rap svg{flex:none;width:19px;height:19px;filter:drop-shadow(0 1px 1.5px rgba(0,0,0,.5))}
.st-rap-p{max-width:32em;margin:10px auto 0;text-align:center;font-size:13.5px;line-height:1.5;color:var(--dim)}
.st-rap-p:empty{display:none}
@media(max-width:560px){.st-sf{grid-template-columns:84px minmax(0,1fr);gap:6px 12px;padding:12px 13px}.st-sf-v{width:84px;height:84px}
 .st .st-sf-v img{width:64px;height:64px}}
@media(max-width:560px){.st .ot-pc-opts{grid-template-columns:repeat(2,minmax(0,1fr))}.st .ot-pc-opts label{min-height:116px}
 .st .ot-cl li{grid-template-columns:30px minmax(0,1fr) 64px 42px;gap:8px}.st .ot-cl li::before{width:30px;height:30px}
 .st-por img{width:54px;height:54px}.st-pas img{width:52px;height:52px}}
@media(prefers-reduced-motion:reduce){.st-halo,.st-orb img{animation:none}.st-g-vif,.st-pt,.st-sf-h{transition:none}
 .st .ot-pc-opts label::after{transition:none}.st .ot-pc-opts input:checked+label::after,.st .ot-pc-q.st-zone .ot-pc-aide{animation:none}}
"""


CSS = _css()


def img(c, k, taille, cls='', loading='lazy', titre=None):
    """Image peinte décrite : srcset 1x / 2x, dimensions, texte alternatif et titre dans la langue de la page, hors sitemap."""
    f, (n1, n2), alts = IMG[k]
    t = titre or alts[c.lang]
    cl = f' class="{cls}"' if cls else ''
    return (f'<img{cl} src="{B}{f}-{n1}.webp" srcset="{B}{f}-{n1}.webp {n1}w, {B}{f}.webp {n2}w" '
            f'sizes="{taille}px" width="{taille}" height="{taille if k != "jauge" else round(taille * 363 / 660)}" alt="{c.E(alts[c.lang])}" '
            f'title="{c.E(t)}" loading="{loading}" decoding="async" data-nosm>')


def titre_html(c, t):
    """Titre d'un palier : **mot** → <em>mot</em> (dégradé de la couleur du palier)."""
    return re.sub(r'\*\*(.+?)\*\*', r'<em>\1</em>', c.E(t))


def si(c, cond):
    return f' data-si="{c.E(cond)}"'


# ───────────────────────────── blocs communs aux quatre paliers ─────────────────────────────
def portrait_html(c):
    o, ax = c.o, c.o['axes']
    p = ''.join(f'<p class="ot-r-p"{si(c, f"rang:{a}=1 & axe:{a}>={SEUIL}")}>{img(c, a, 64, titre=ax[a])}<span>{c.R(o["portraits"][a])}</span></p>'
                for a in ORDRE_AXES)
    # aucune zone ne ressort : score du palier calme (en %, juste aussi pour un ancien passage sur 30) → stress léger ;
    # sinon stress diffus, réparti sans pic
    leger = f'pc<={round(PALIERS[0][1] / MAXI * 100)} & ' + ' & '.join(f'axe:{a}<{SEUIL}' for a in ORDRE_AXES)
    p += f'<p class="ot-r-p"{si(c, leger)}>{img(c, "galets", 64)}<span>{c.R(o["portraits"]["leger"])}</span></p>'
    p += f'<p class="ot-r-p" data-sinon>{img(c, "galets", 64)}<span>{c.R(o["portraits"]["diffus"])}</span></p>'
    D = o['duos']   # 18-12 : la deuxième zone, quand elle ressort aussi, et ce que les deux se font
    duo = '<p class="st-duo" data-si-bloc>' + ''.join(f'<span{si(c, f"rang:{a}<=2 & rang:{b}<=2 & axe:{a}>={SEUIL} & axe:{b}>={SEUIL}")}>{c.R(D[a + "_" + b])}</span>'
                                                 for a, b in DUOS) + '</p>'
    A = o['appuis']
    appui = (f'<p class="st-appui" data-si-bloc><span{si(c, "v:pause<=1 & v:soutien<=1")}>{c.R(A["deux"])}</span>'
             f'<span{si(c, "v:pause<=1 & !v:soutien<=1")}>{c.R(A["pause"])}</span>'
             f'<span{si(c, "v:soutien<=1 & !v:pause<=1")}>{c.R(A["soutien"])}</span></p>')
    return (f'<div data-st="portrait"><p class="ot-r-t">{c.E(o["axes_t"])}</p><div class="st-por">{p}</div>{duo}{appui}'
            '<div data-axes="tri" hidden></div></div>')


def conseils_lis(c, rang):
    """Conseils d'une zone (rang 1 : la zone dominante ; rang 2 : la suivante) : d'abord les signes notés « très souvent »,
    puis « souvent », dans l'ordre d'AXES, enfin le conseil général de la zone quand elle ressort."""
    o, out = c.o, ''
    for a in ORDRE_AXES:
        for n in (3, 2):
            for q in AXES[a]:
                out += f'<li{si(c, f"rang:{a}={rang} & v:{q}" + (">=3" if n == 3 else "=2"))} data-echo="1">{c.R(o["conseils_q"][q])}</li>'
        out += f'<li{si(c, f"rang:{a}={rang} & axe:{a}>={SEUIL}")}>{c.R(o["conseils_axe"][a])}</li>'
    return out


def premier_html(c):
    o = c.o
    ps = ''.join(f'<p{si(c, f"rang:{a}=1 & axe:{a}>={SEUIL}")}>{c.R(o["premier"][a])}</p>' for a in ORDRE_AXES)
    ps += f'<p data-sinon>{c.R(o["premier"]["diffus"])}</p>'
    ps = f'<div>{ps}</div><p class="st-pas-m" data-medis-un>' + c.R(o['premier_m']).replace('{m}', '<a data-medis-lien></a>') + '</p>'   # puis la première séance proposée
    return f'<div data-st="premier"><div class="st-pas">{img(c, "pas", 62, titre=o["premier_t"])}<div><p class="ot-r-t">{c.E(o["premier_t"])}</p>{ps}</div></div></div>'


def outil_li(c, k, cond=None):
    h = c.chemin(k) or PLAN.get(k, {}).get(c.lang)
    if not h or k not in c.o['outils']: return ''
    nom, ligne = c.o['outils'][k]
    return (f'<li{si(c, cond) if cond else ""}><a href="{h}" style="--acc-rgb:{ACC[k]}"><span class="st-oi">{c.icone(k, taille=44, lang=c.lang)}</span>'
            f'<span><b>{c.E(nom)}</b><em>{c.E(ligne)}</em></span></a></li>')


def outils_html(c):
    lis = ''.join(outil_li(c, k, f'rang:{a}=1 & axe:{a}>={SEUIL}') for a in ORDRE_AXES for k in OUTILS_AXE[a])
    lis += ''.join(outil_li(c, k) for k in OUTILS)
    return f'<div data-st="outils"><p class="ot-r-t">{c.E(c.o["outils_t"])}</p><ul class="st-outils" data-garde="3">{lis}</ul></div>'



# 12-12 (tour 3) : petite cloche dorée des boutons de rappel (la même que la sphère et le minuteur)
CLOCHE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><defs><radialGradient id="st-cloche-or" cx="34%" cy="30%" r="78%">'
          '<stop offset="0" stop-color="#fff6d8"/><stop offset=".45" stop-color="#e3b96a"/><stop offset="1" stop-color="#7d551c"/></radialGradient></defs>'
          '<circle cx="12" cy="2.9" r="1.2" fill="#e3b96a"/><path d="M12 3.6c-3.3 0-5.6 2.5-5.6 5.9v3.4c0 1.2-.5 2.3-1.4 3.1l-.6.5'
          'c-.4.4-.1 1.1.4 1.1h14.4c.5 0 .8-.7.4-1.1l-.6-.5c-.9-.8-1.4-1.9-1.4-3.1V9.5c0-3.4-2.3-5.9-5.6-5.9z" fill="url(#st-cloche-or)"/>'
          '<path d="M9.5 18.5a2.5 2.5 0 0 0 5 0z" fill="#a7783a"/>'
          '<ellipse cx="9.5" cy="8.6" rx="1.3" ry="2.7" fill="#fff" opacity=".38" transform="rotate(18 9.5 8.6)"/></svg>')


def souffle_html(c):
    """Tour 3 : une minute pour souffler, juste après le bilan (4-6, sans son, lancée par le bouton ; stress.js), puis le
    défi 7 jours calme déjà réglé (page des défis, #calme-7-5 : thème, durée, minutes)."""
    o, E = c.o, c.E
    d = c.chemin('defis')
    defi = (f'<a class="st-sf-defi" href="{d}#calme-7-5">{c.icone("defis", taille=30, lang=c.lang)}<span>{E(o["defi_l"])}</span></a>'
            if d else '')
    return (f'<div data-st="souffle"><div class="st-sf"><div class="st-sf-v" aria-hidden="true"><span class="st-sf-h"></span>{img(c, "galets", 84)}</div>'
            f'<div><p class="ot-r-t">{E(o["souffle_t"])}</p><p class="st-sf-p">{E(o["souffle_p"])}</p>'
            '<p class="st-sf-ph" aria-live="polite">1:00</p><div class="ot-barre" aria-hidden="true"><i></i></div>'
            f'<button type="button" class="ot-btn2 st-sf-go" aria-pressed="false">{E(o["souffle_b"])}</button></div>{defi}</div></div>')


def commun_html(c):
    """Blocs identiques pour les quatre paliers, écrits une fois : stress.js les recopie dans chaque modèle (data-st)."""
    return ('<template data-st-commun>' + souffle_html(c) + portrait_html(c)
            + f'<ul data-st="conseils-a">{conseils_lis(c, 1)}</ul><ul data-st="conseils-b">{conseils_lis(c, 2)}</ul>'
            + f'<div data-st="liens">{sq.liens_html(c, LIENS, c.o["liens_rep_t"])}</div>' + premier_html(c) + outils_html(c) + '</template>')


# ───────────────────────────── modèle de résultat d'un palier ─────────────────────────────
def note_html(c, k):
    o = c.o
    return (f'<div class="st-note">{img(c, "note", 40, titre=o["note_t"])}<div><p>{c.E(o["note_forte"] if k == "forte" else o["note"])}</p>'
            f'<p{si(c, "v:coeur>=2")}>{c.E(o["note_coeur"])}</p></div></div>')


def resultat(c, k):
    o, E = c.o, c.E
    P = o['paliers'][k]
    leg = ''.join(f'<li style="--z:{ZONES[z]}"' + (' class="on" aria-current="true"' if z == k else '') + f'>{E(o["zones"][z])}</li>'
                  for _, _, z in PALIERS)
    dp = ' : ' if c.lang == 'fr' else ': '
    jauge = (f'<div class="st-jauge" role="img" aria-label="{E(c.cm["resultat"])}{dp}{{score}} {E(c.cm["sur"])} {{max}}, {E(P["nom"])}">'
             f'<div class="st-g">{img(c, "jauge", 330, titre=TITRE_JAUGE[c.lang])}<span class="st-g-vif" aria-hidden="true"></span>'
             f'<span class="st-pt" aria-hidden="true"><i></i></span></div>'
             f'<p class="st-val" aria-hidden="true"><b class="st-n">{{score}}</b><span>{E(c.cm["sur"])} {{max}}</span></p></div>'
             f'<ol class="st-leg" aria-hidden="true">{leg}</ol><p class="st-avant" hidden></p>')
    cs = P['conseils']   # conseils du palier : toujours vrais (score>=0), après les conseils ciblés que stress.js place devant
    # (data-garde garde les premiers). Un repli data-sinon disparaîtrait dès qu'un seul conseil ciblé reste : deux conseils en tout.
    extra = (jauge + f'<p class="ot-r-p">{c.R(P["texte"])}</p><div data-st="souffle"></div><div data-st="portrait"></div><div data-st="liens"></div>'
             f'<p class="ot-r-t">{E(o["conseils_t"])}</p>'
             f'<ul class="ot-r-l st-cs" data-st="conseils-a" data-garde="2"><li data-si="score>=0">{c.R(cs[0])}</li><li data-si="score>=0">{c.R(cs[1])}</li></ul>'
             f'<ul class="ot-r-l st-cs" data-st="conseils-b" data-garde="1"><li data-si="score>=0">{c.R(cs[2])}</li></ul>'
             + sq.bloc_html(c, o['seances_t']) + '<div data-st="premier"></div>' + note_html(c, k)
             + '<div data-appris hidden></div><div data-st="outils"></div>')
    return f'<div class="st-r" style="--z:{ZONES[k]}">' + c.resultat(titre_html(c, P['titre']), '', (), (), None, app_texte=o['app'], extra=extra) + '</div>'


def deco_html(c):
    D, ax = DECO, c.o['axes']
    pos = lambda d: ((D['cx'] + D['r'] * math.cos(math.radians(d)) - D['ic'] / 2) / D['l'] * 100, D['cy'] + D['r'] * math.sin(math.radians(d)) - D['ic'] / 2)
    orb = ''.join(f'<li style="--i:{i};left:{pos(d)[0]:.1f}%;top:{pos(d)[1]:.0f}px">{img(c, a, D["ic"], loading="eager", titre=ax[a])}</li>'
                  for i, (a, d) in enumerate(ORBITE))
    return (f'<div class="st-deco" aria-hidden="true"><span class="st-halo"></span><ul class="st-orb">{orb}</ul>'
            f'{img(c, "galets", D["g"], cls="st-deco-g", loading="eager", titre=c.d.get("court") or c.o["aria"])}</div>')


def widget(c):
    o = c.o
    html = c.parcours(o['intro_t'], o['intro_p'], o['commencer'], {k: resultat(c, k) for _, _, k in PALIERS}, o['meta'])
    html = html.replace('data-ecran="intro">', 'data-ecran="intro">' + deco_html(c), 1)
    # tour 3 : « Refaire dans deux semaines », que stress.js ajoute aux boutons de fin du résultat (un rendez-vous daté)
    rap = (f'<template data-st-rap><button type="button" class="ot-btn2 st-rap">{CLOCHE}{c.E(o["rap_b"])}</button>'
           '<p class="st-rap-p" aria-live="polite"></p></template>')
    return '<div class="st">' + html + commun_html(c) + sq.liste_html(c, REGLES, BASES) + rap + '</div>'



def descriptions_icones(c, qs, extra=None):
    """alt et title des icônes peintes de la page (parcours.js les lit dans « icones ») : outil.icones du JSON de la
    langue, une courte description de l'objet peint. Une icône sans description arrête la construction."""
    D = c.o.get('icones') or {}
    noms = sorted({q['ic'] for q in qs if q.get('ic')} | {o['ic'] for q in qs for o in q['options'] if o.get('ic')})
    out = {**(extra or {})}
    for n in noms:
        if n in out: continue
        if not D.get(n): raise ValueError(f'icône sans description ({c.lang}) : {n}')
        out[n] = D[n]
    return out


def donnees(c):
    o = c.o
    ops, sv, ct, ax = o['options'], o.get('savais') or {}, o.get('courts') or {}, o['axes']
    qs = [{'id': q, 'q': o['questions'][q], 'ic': ICONES[q], **({'qc': o['qc'][q]} if (o.get('qc') or {}).get(q) else {}),
           'aide': f'{ax[AXE_DE[q]]} · {o["aide"]}', 'axe': AXE_DE[q],
           **({'court': ct[q]} if ct.get(q) else {}), **({'savais': sv[q]} if sv.get(q) else {}),
           'options': [{'t': t, 'v': (3 - i) if q in INVERSES else i} for i, t in enumerate(ops)]} for q in QUESTIONS]
    return {'parcours': {'mode': 'score', 'questions': qs, 'partage': o['partage'], 'axes': {a: {'nom': ax[a]} for a in ORDRE_AXES},
                         'icones': descriptions_icones(c, qs), 'medis': sq.config(c, REGLES, BASES, vise=VISE, mix=MIX, exclus=EXCLUS_SEANCES),
                         'paliers': [{'max': hi, 'cle': k, 'nom': o['paliers'][k]['nom']} for _, hi, k in PALIERS]},
            'stress': {'zones': [[lo, hi] for lo, hi, _ in PALIERS], 'max': MAXI},
            't': {**{k: o[k] for k in ('avant', 'auj', 'hier', 'jours', 'baisse', 'hausse', 'egal', 'pt', 'pts', 'voir_resultat', 'revoir',
                                       'souffle_b', 'souffle_stop', 'inspire', 'expire', 'souffle_fin', 'souffle_encore',
                                       'rap_titre', 'rap_desc', 'rap_fichier', 'rap_ok')},
                  **libelles_savais(o)}}


def libelles_savais(o):
    """« Le savais-tu ? » et « Ce que tu as appris » : le JSON de l'outil peut remplacer les libellés communs (COMMUN)."""
    return {k: o[k] for k in ('savais_t', 'appris_t', 'appris_p') if o.get(k)}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Any',
             'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
