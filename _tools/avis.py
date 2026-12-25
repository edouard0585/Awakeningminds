"""25-12-2026 — Avertissements de santé, sur toutes les pages du site (demande d'Edouard : « il faut que tu me protèges légalement
en mettant […] que cela ne remplace pas avis médical […] fais cela pour tous les outils » et « fais-le dans toutes les langues »).
Appelé par seo_medias.py (passe finale de build_site.py et de blog_build.build(), donc aussi à chaque article publié chaque jour) :
1. pied de page de chaque page : une phrase, et le lien vers « Avertissement santé » (celui des mentions légales y est déjà) ;
2. outils, tests et défis : un encadré juste sous l'outil, avec la précaution propre à cet outil. Il est DANS la section de l'outil :
   paquet_outils.py l'emporte donc aussi dans l'app (sans le lien, voir reduit()) ;
3. articles, séances, méditations, mondes, objectifs, formations et guides : un encadré à la fin, avant le partage, avec la
   précaution propre au sujet (souffle, sommeil, transe et voyage astral, mouvement, sons).
Le texte complet est dans health.html (rédigée à la main, comme privacy.html, terms.html et legal.html).
Règles : « tu », jamais de promesse de soin, jamais de numéro d'urgence (il change selon le pays)."""
import html
import re

BLOC = re.compile(r'<!--avis-->.*?<!--/avis-->', re.S)
EXCLUS = ('index.html', '404.html', 'support.html', 'privacy.html', 'terms.html', 'health.html', 'legal.html')
DOSSIERS_EXCLUS = ('app/', 'app-store/', 'google-play/', '_queue/', '_tools/')

LIEN = {'fr': 'Avertissement santé', 'en': 'Health notice', 'es': 'Aviso de salud'}
PIED = {
    'fr': 'MeditaDream a pour but la détente et le bien-être. Rien sur ce site ne remplace l’avis d’un médecin.',
    'en': 'MeditaDream is made for relaxation and well-being. Nothing on this site replaces advice from a doctor.',
    'es': 'MeditaDream está pensada para la relajación y el bienestar. Nada en este sitio sustituye la opinión de un médico.',
}
EQUIPE = {
    'fr': 'Nos séances et nos ateliers ont pour but la détente et le bien-être au travail. Ils ne remplacent pas un avis médical, un traitement ou la médecine du travail. Chacun participe librement et peut arrêter à tout moment.',
    'en': 'Our sessions and workshops are for relaxation and well-being at work. They do not replace medical advice, a treatment or occupational health services. Everyone takes part freely and can stop at any time.',
    'es': 'Nuestras sesiones y talleres buscan la relajación y el bienestar en el trabajo. No sustituyen un consejo médico, un tratamiento ni la medicina del trabajo. Cada persona participa libremente y puede parar cuando quiera.',
}
EQUIPES = re.compile(r'^(?:fr/formation-meditation/|fr/meditation-en-entreprise|en/meditation-app-for-teams|es/app-de-meditacion-para-empresas)')
TITRE = {'fr': 'Détente et bien-être, sans but médical', 'en': 'Relaxation and well-being, with no medical purpose', 'es': 'Relajación y bienestar, sin fines médicos'}
EN_SAVOIR = {'fr': 'Lire l’avertissement santé', 'en': 'Read the health notice', 'es': 'Leer el aviso de salud'}
OUTIL = {
    'fr': 'Cet outil a pour seul but la détente et le bien-être. Il ne remplace pas un avis médical, un diagnostic ou un traitement.',
    'en': 'This tool is only for relaxation and well-being. It does not replace medical advice, a diagnosis or a treatment.',
    'es': 'Esta herramienta solo busca la relajación y el bienestar. No sustituye un consejo médico, un diagnóstico ni un tratamiento.',
}
PAGE = {
    'fr': 'Cette page informe et invite à la détente. Elle ne remplace pas un avis médical, un diagnostic ou un traitement. N’arrête jamais un traitement sans l’accord de ton médecin, et parle à un professionnel de santé si tu te sens mal.',
    'en': 'This page informs you and invites you to relax. It does not replace medical advice, a diagnosis or a treatment. Never stop a treatment without your doctor’s agreement, and talk to a health professional if you feel unwell.',
    'es': 'Esta página informa e invita a relajarse. No sustituye un consejo médico, un diagnóstico ni un tratamiento. No dejes nunca un tratamiento sin el acuerdo de tu médico, y habla con un profesional de la salud si te sientes mal.',
}
PRECAUTION = {
    'souffle': {
        'fr': 'Respire sans forcer et arrête si la tête te tourne. Demande d’abord à ton médecin si tu es enceinte, ou si tu as un problème de cœur, de tension ou de souffle.',
        'en': 'Breathe without forcing and stop if you feel dizzy. Ask your doctor first if you are pregnant, or if you have a heart, blood pressure or breathing condition.',
        'es': 'Respira sin forzar y para si te mareas. Pregunta antes a tu médico si estás embarazada, o si tienes un problema de corazón, de tensión o de respiración.'},
    'images': {
        'fr': 'Des formes bougent à l’écran. Évite cet outil si tu as une épilepsie, et arrête si les images te donnent mal à la tête.',
        'en': 'Shapes move on the screen. Avoid this tool if you have epilepsy, and stop if the images give you a headache.',
        'es': 'Hay formas que se mueven en la pantalla. Evita esta herramienta si tienes epilepsia, y para si las imágenes te dan dolor de cabeza.'},
    'sommeil': {
        'fr': 'Les résultats sont de simples repères. Si tu dors mal depuis plusieurs semaines, ou si tu t’endors dans la journée, parles-en à un médecin.',
        'en': 'The results are only a guide. If you have been sleeping badly for several weeks, or if you fall asleep during the day, talk to a doctor.',
        'es': 'Los resultados son solo una referencia. Si duermes mal desde hace varias semanas, o si te duermes durante el día, habla con un médico.'},
    'nuit': {
        'fr': 'Si tu dors mal depuis plusieurs semaines, ou si tu t’endors dans la journée, parles-en à un médecin.',
        'en': 'If you have been sleeping badly for several weeks, or if you fall asleep during the day, talk to a doctor.',
        'es': 'Si duermes mal desde hace varias semanas, o si te duermes durante el día, habla con un médico.'},
    'humeur': {
        'fr': 'Le résultat est un repère, jamais une mesure de ta santé. Si une émotion lourde ou une grande fatigue dure, parles-en à un professionnel de santé.',
        'en': 'The result is a guide, never a measure of your health. If a heavy emotion or deep tiredness lasts, talk to a health professional.',
        'es': 'El resultado es una referencia, nunca una medida de tu salud. Si una emoción pesada o un gran cansancio dura, habla con un profesional de la salud.'},
    'muscles': {
        'fr': 'Contracte sans forcer, et jamais une zone blessée, opérée ou douloureuse. Arrête en cas de douleur.',
        'en': 'Tense gently, and never an injured, operated or painful area. Stop if it hurts.',
        'es': 'Contrae sin forzar, y nunca una zona lesionada, operada o dolorida. Para si te duele.'},
    'corps': {
        'fr': 'Si porter ton attention sur ton corps te met mal à l’aise, ouvre les yeux et arrête. Une douleur qui dure mérite l’avis d’un médecin.',
        'en': 'If paying attention to your body makes you uneasy, open your eyes and stop. Pain that lasts deserves a doctor’s opinion.',
        'es': 'Si llevar la atención a tu cuerpo te incomoda, abre los ojos y para. Un dolor que dura merece la opinión de un médico.'},
    'sons': {
        'fr': 'Garde un volume doux, surtout au casque ou pour la nuit, et n’écoute jamais en conduisant. Ces sons accompagnent ta détente, ils ne soignent pas.',
        'en': 'Keep the volume low, especially with headphones or at night, and never listen while driving. These sounds go with your relaxation, they do not treat anything.',
        'es': 'Mantén un volumen suave, sobre todo con auriculares o por la noche, y no escuches nunca al conducir. Estos sonidos acompañan tu relajación, no curan.'},
    'lieu': {
        'fr': 'Ferme les yeux seulement dans un endroit sûr, jamais en conduisant.',
        'en': 'Close your eyes only in a safe place, never while driving.',
        'es': 'Cierra los ojos solo en un lugar seguro, nunca al conducir.'},
    'ecoute': {
        'fr': 'N’écoute jamais une séance en conduisant, ni dans un moment qui demande ton attention.',
        'en': 'Never listen to a session while driving, or at a time that needs your attention.',
        'es': 'No escuches nunca una sesión al conducir, ni en un momento que exija tu atención.'},
    'defi': {
        'fr': 'Avance à ton rythme et arrête si tu te sens mal. Si tu traverses une période difficile, parles-en d’abord à un professionnel de santé.',
        'en': 'Go at your own pace and stop if you feel unwell. If you are going through a hard time, talk to a health professional first.',
        'es': 'Avanza a tu ritmo y para si te sientes mal. Si atraviesas un momento difícil, habla antes con un profesional de la salud.'},
    'chakras': {
        'fr': 'Les chakras viennent d’une tradition spirituelle. Ce quiz est un jeu de découverte, pas un examen du corps.',
        'en': 'Chakras come from a spiritual tradition. This quiz is a playful discovery, not an examination of your body.',
        'es': 'Los chakras vienen de una tradición espiritual. Este test es un juego para descubrir, no un examen del cuerpo.'},
    'symboles': {
        'fr': 'Les symboles viennent de traditions et de croyances. Leur sens change selon les lieux et les époques.',
        'en': 'Symbols come from traditions and beliefs. Their meaning changes with places and times.',
        'es': 'Los símbolos vienen de tradiciones y creencias. Su sentido cambia según los lugares y las épocas.'},
    'choix': {
        'fr': 'Le résultat aide à choisir une séance. Il ne dit rien de ta santé.',
        'en': 'The result helps you choose a session. It says nothing about your health.',
        'es': 'El resultado ayuda a elegir una sesión. No dice nada de tu salud.'},
    'transe': {
        'fr': 'Ces pratiques peuvent remuer des émotions fortes. Ne les fais pas si tu as une épilepsie, une psychose ou un trouble dissociatif, sauf accord de ton médecin.',
        'en': 'These practices can stir strong emotions. Don’t do them if you have epilepsy, psychosis or a dissociative disorder, unless your doctor agrees.',
        'es': 'Estas prácticas pueden remover emociones fuertes. No las hagas si tienes epilepsia, psicosis o un trastorno disociativo, salvo acuerdo de tu médico.'},
    'mouvement': {
        'fr': 'Bouge sans forcer et arrête en cas de douleur. Demande d’abord à ton médecin si tu es enceinte, ou après une blessure ou une opération.',
        'en': 'Move without forcing and stop if it hurts. Ask your doctor first if you are pregnant, or after an injury or an operation.',
        'es': 'Muévete sin forzar y para si te duele. Pregunta antes a tu médico si estás embarazada, o después de una lesión o una operación.'},
    'repas': {
        'fr': 'Respecte tes allergies et ton régime. Si ton rapport à la nourriture te fait souffrir, parles-en à un médecin.',
        'en': 'Respect your allergies and your diet. If your relationship with food makes you suffer, talk to a doctor.',
        'es': 'Respeta tus alergias y tu dieta. Si tu relación con la comida te hace sufrir, habla con un médico.'},
    'esprit': {
        'fr': 'Si l’angoisse, la tristesse ou le stress dure, ou t’empêche de vivre comme d’habitude, parles-en à un médecin ou à un psychologue.',
        'en': 'If anxiety, sadness or stress lasts, or keeps you from living as usual, talk to a doctor or a psychologist.',
        'es': 'Si la ansiedad, la tristeza o el estrés dura, o te impide vivir como siempre, habla con un médico o un psicólogo.'},
    'oracle': {
        'fr': 'L’Oracle propose des séances à partir de tes mots. Il ne prédit rien et ne donne aucun conseil médical.',
        'en': 'The Oracle suggests sessions from your words. It predicts nothing and gives no medical advice.',
        'es': 'El Oráculo propone sesiones a partir de tus palabras. No predice nada y no da ningún consejo médico.'},
    'croyances': {
        'fr': 'Les traditions et les croyances citées ici ne sont pas des faits prouvés par la science. Chacun reste libre d’y croire.',
        'en': 'The traditions and beliefs mentioned here are not facts proven by science. Everyone is free to believe in them or not.',
        'es': 'Las tradiciones y creencias citadas aquí no son hechos probados por la ciencia. Cada persona es libre de creer en ellas.'},
}
# chaque outil du site, par son adresse dans les trois langues → sa précaution
OUTILS = {
    'souffle': ('exercice-de-respiration-coherence-cardiaque', 'guided-breathing-exercises', 'ejercicios-de-respiracion-guiados', 'inspirer-expirer', 'breathing-bubble', 'inhala-exhala'),
    'images': ('mandala-anime', 'mandala-meditation', 'mandala-animado'),
    'sommeil': ('calculateur-de-sommeil', 'sleep-calculator', 'calculadora-de-sueno', 'test-sommeil', 'sleep-quiz', 'test-del-sueno'),
    'humeur': ('test-de-stress', 'stress-level-test', 'test-de-estres', 'meteo-des-emotions', 'mood-check-in', 'como-me-siento-hoy'),
    'muscles': ('relaxation-musculaire-progressive', 'progressive-muscle-relaxation', 'relajacion-muscular-progresiva'),
    'corps': ('body-scan-guide', 'guided-body-scan', 'body-scan-guiado'),
    'sons': ('bruit-blanc-sons-relaxants', 'white-noise-nature-sounds', 'ruido-blanco-sonidos-relajantes'),
    'lieu': ('minuteur-en-ligne', 'meditation-timer-online', 'temporizador-online', 'chronometre-en-ligne', 'online-stopwatch', 'cronometro-online'),
    'defi': ('defi-7-jours', 'defi-14-jours', 'defi-21-jours', 'defi-30-jours', '7-day-challenge', '14-day-challenge', '21-day-challenge', '30-day-challenge',
             'reto-7-dias', 'reto-14-dias', 'reto-21-dias', 'reto-30-dias', 'programme-de-meditation', 'meditation-program', 'programa-de-meditacion'),
    'chakras': ('quiz-chakras', 'chakra-quiz', 'test-chakras'),
    'symboles': ('symboles-spirituels', 'spiritual-symbols', 'simbolos-budistas'),
    'choix': ('test-meditation', 'meditation-quiz', 'test-de-meditacion', 'quel-type-de-meditation', 'meditation-styles-quiz', 'que-tipo-de-meditacion-me-conviene'),
}
CLE = {nom: cle for cle, noms in OUTILS.items() for nom in noms}
# le sujet d'une page, lu dans son adresse : la première ligne qui convient gagne
SUJETS = [
    ('transe', r'astral|transe|trance|chaman|shaman|chamani|vies?-anterieure|vidas?-pasada|past-li(?:fe|ves)|regresi|regression|hypnos|hipnos|reve-lucide|reves-lucides|lucid|sueno-lucido|suenos-lucidos|ombre|shadow|sombra|troisieme-oeil|third-eye|tercer-ojo|akash|sortie-de-corps|decorporation|out-of-body|fuera-del-cuerpo|animal-de-pouvoir|power-animal|animal-de-poder|corde-rouleau|rope-technique|desdoblamiento|expansion-de-conscience'),
    ('repas', r'manger|eating|comer-'),
    ('oracle', r'oracle|oraculo'),
    ('souffle', r'respir|souffle|breath|pranayama|coheren|expirer|exhala'),
    ('mouvement', r'qi-?gong|march|walking|caminando|posture|postura|yoga(?!-nidra)|danse|dance|danza|etirement|stretch|estiramiento|standing-tree|microcosmic'),
    ('corps', r'body-scan|scan-corporel|escaneo-corporal|detente-du-corps|body-relaxation|relajacion-del-cuerpo'),
    ('sons', r'sons?-pour|sounds?|sonidos?|bols?-tibetain|singing-bowl|cuencos?|frequen|frecuen|bruit|noise|ruido|gong'),
    ('nuit', r'dormir|sommeil|sleep|dream(?!-app)|dreams|sueno|insomni|endorm|s-endormir|nocturne|bedtime|waking-up|despert|dormid|(?:de|et)-reves|yoga-nidra|siesta|sieste|hipnagog'),
    ('esprit', r'anxiet|ansiedad|stress|estres|deuil|grief|duelo|emotion|emocion|peur|fear|miedo|colere|(?<![a-z])anger|nervios|rumin|solitude|soledad|abandon|pleurer|crying|llorar|manque|missing|echar-de-menos|confiance|confianza|confidence|autoconfianza|calmer|calm-anxiety|calm-down|calmar|happiness|bonheur|feliz|forgiveness|perdon|compassion|autocompasion|compasion|quererse|self-love|amor-propio|amour-de-soi'),
    ('croyances', r'chakra|tarot|guides?-spirituel|spirit-guides?\b|guia-espiritual|guias-espirituales|lune|moon|luna|karma|energ|aura|ange-gardien|guardian-angel|ho-oponopono|bodhisattva|buda|buddha|bouddha|tara|arbre-de-la-bodhi|bodhi-tree|non-dual|non-duel|spiritual|spirituel|espiritual'),
]
# les pages qui présentent des séances, sans sujet plus précis : jamais en conduisant
MONDES = ('mondes/', 'worlds/', 'mundos/')
SEANCES = ('meditations/', 'meditaciones/', 'seances/', 'sessions/', 'sesiones/', 'mondes/', 'worlds/', 'mundos/')
SUJETS = [(cle, re.compile(motif)) for cle, motif in SUJETS]

STYLE = ('margin:22px auto 0;max-width:760px;padding:13px 17px;border-radius:14px;border:1px solid rgba(212,175,106,.3);background:rgba(212,175,106,.06);'
         "font:14px/1.55 'Avenir Next','Segoe UI',system-ui,-apple-system,sans-serif;text-align:left;color:inherit;box-sizing:border-box")


def lien(l):
    return f'/{l}/health.html'


def encadre(l, phrases, dans_outil=False):
    e = html.escape
    corps = ' '.join(e(p, quote=False) for p in phrases if p)
    marge = STYLE if not dans_outil else STYLE.replace('margin:22px auto 0', 'margin:18px auto 0')
    return (f'<!--avis--><aside class="av" role="note" style="{marge}"><b style="display:block;margin:0 0 3px;font-weight:600;color:#D4AF6A">{e(TITRE[l], quote=False)}</b>'
            f'{corps} <a class="av-l" href="{lien(l)}" style="color:#D4AF6A;text-decoration:underline;text-underline-offset:2px;white-space:nowrap">{e(EN_SAVOIR[l], quote=False)}</a></aside><!--/avis-->')


def pied(l):
    e = html.escape
    return (f'<!--avis--><div class="av-pied" style="max-width:680px;margin:0 auto 12px;padding:0 20px;text-align:center;font-size:13px;line-height:1.5;color:inherit">'
            f'{e(PIED[l], quote=False)} <a href="{lien(l)}" style="color:inherit;text-decoration:underline;text-underline-offset:2px;display:inline-block;padding:4px 2px">{e(LIEN[l], quote=False)}</a></div><!--/avis-->')


def ligne(l):
    """En haut d'un article : une seule ligne discrète, avant la lecture ; l'encadré complet attend la fin du texte."""
    e = html.escape
    return (f'<!--avis--><p class="av-court" style="margin:0 auto 14px;max-width:680px;padding:0 20px;text-align:center;font:13.5px/1.5 \'Avenir Next\',\'Segoe UI\',system-ui,-apple-system,sans-serif;color:inherit">'
            f'{e(TITRE[l], quote=False)} · <a href="{lien(l)}" style="color:#D4AF6A;text-decoration:underline;text-underline-offset:2px;display:inline-block;padding:4px 2px">{e(EN_SAVOIR[l], quote=False)}</a></p><!--/avis-->')


def nom(r):
    return r.rsplit('/', 1)[-1].replace('.html', '')


def sujet(r):
    n = nom(r) if nom(r) != 'index' else r.rsplit('/', 2)[-2] if r.count('/') >= 2 else ''
    if r.split('/', 1)[-1].startswith(MONDES): return 'ecoute'
    return next((cle for cle, motif in SUJETS if motif.search(n)), 'ecoute' if r.split('/', 1)[-1].startswith(SEANCES) else None)


def fin_de_section(s, i):
    """La fin de la <section> ouverte en i (sections imbriquées comprises) ; -1 si elle ne se ferme pas."""
    n = 0
    for m in re.finditer(r'<(/?)section\b', s[i:]):
        n += -1 if m.group(1) else 1
        if n == 0:
            return i + m.start()
    return -1


def ajoute(s, l, r):
    """Pose (ou repose) les avertissements. Idempotent (balises <!--avis-->)."""
    s = BLOC.sub('', s)
    if r.startswith(DOSSIERS_EXCLUS) or '/' not in r or l not in PIED:
        return s
    n, legale = nom(r), r.rsplit('/', 1)[-1] in EXCLUS[2:]
    if n in CLE:                                   # 2. un outil : dans sa section, juste sous lui
        m = re.search(r'<section\b[^>]*\bid="outil"[^>]*>', s)
        f = fin_de_section(s, m.start()) if m else -1
        if f < 0:
            raise ValueError(f'{r} : la section de l’outil est introuvable, l’avertissement santé ne peut pas être posé')
        s = s[:f] + encadre(l, (OUTIL[l], PRECAUTION[CLE[n]][l]), True) + s[f:]
    elif not legale and r != f'{l}/index.html':     # 3. une page de contenu : à la fin, avant le partage ou le pied de page
        cle = sujet(r)
        i = s.rfind('<!--pt-->')
        if i < 0: i = s.rfind('<footer')
        c = s.find('<div class="body"', i) if '<article class="post"' in s else -1
        if c > 0:                                    # un article : le partage est en haut → une ligne ici, l'encadré après le texte
            fins = [x for x in (s.find(b, c) for b in ('<section class="ap-ext"', '<aside class="otp"', '<section class="rel"', '</article>')) if x > 0]
            if not fins:
                raise ValueError(f'{r} : la fin de l’article est introuvable, l’avertissement santé ne peut pas être posé')
            i = min(fins)
        if i >= 0:
            s = s[:i] + '<!--avis--><div style="padding:0 20px">' + encadre(l, (EQUIPE[l],) if EQUIPES.search(r) else (PAGE[l], PRECAUTION[cle][l] if cle else '')).replace('<!--avis-->', '').replace('<!--/avis-->', '') + '</div><!--/avis-->' + s[i:]
        if c > 0:
            k = s.rfind('<!--pt-->', 0, c)
            k = k if k >= 0 else c
            s = s[:k] + ligne(l) + s[k:]
    i = s.rfind('<footer')                          # 1. toutes les pages
    if i >= 0:
        j = s.find('<!--/mag-->', i)
        j = j + len('<!--/mag-->') if j >= 0 else s.index('>', i) + 1
        s = s[:j] + pied(l) + s[j:]
    return s
