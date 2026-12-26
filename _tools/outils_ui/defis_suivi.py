# -*- coding: utf-8 -*-
"""Suivi commun des défis (18-12-2026), pour les quatre pages : 30 et 21 jours (defis.py, defi21.py), 7 et 14 jours (defi7.py,
defi14.py). Ce n'est pas un outil : seulement les blocs, les textes et le style qu'elles partagent.
- méditations faites pendant le défi (l'app les donne, quelles qu'elles soient) : liste du jour ;
- « L'historique de ton défi », toujours là : chaque jour, son étape, sa date, fait ou non, ses méditations et sa note ;
- jour coché tout seul après une méditation, avec une petite mention ;
- « Choisir une autre méditation » : tout le catalogue, par catégorie, durée ou titre (catalogue) ; dans l'app, les séances
  encore verrouillées n'y sont pas ;
- « Tes défis passés », toujours là : dates, jours faits, méditations, notes, la plante au jour atteint (defis_scenes.py), et
  « Refaire ce défi » ;
- note du jour : 2 000 signes, le champ grandit avec le texte ;
- « Mettre en pause » (24-12, demande d'Edouard) : le défi attend avec son jour et ses notes, un autre commence à côté, puis on
  revient au premier. « Tes défis en pause » (pauses) est en haut du départ et sous les boutons du défi en cours (pauser).
Script : assets/outils/defis/suivi.js (MDO_DEFIS), avant celui du défi."""
import json
import os

import defis_scenes

TXT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'outils')
NOTE = 2000   # signes d'une note (même valeur dans suivi.js)

# Textes écrits dans chaque langue ; envoyés au script avec le préfixe « sv_ »
TEXTES = {
    'fr': {
        'auto': 'Coché tout seul après ta méditation.',
        'coche_1': 'Jour {n} coché : ta méditation compte.', 'coche_n': '{n} jours cochés grâce à tes méditations.',
        'jour_1': 'Méditation faite', 'jour_n': 'Méditations faites',
        'hist_t': 'L’historique de ton défi',
        'med_1': '1 méditation guidée', 'med_n': '{n} méditations guidées', 'plus_1': 'et 1 autre', 'plus_n': 'et {n} autres',
        'passes_t': 'Tes défis passés',
        'faits': 'Jours faits : {f} sur {n}', 'min': '{m} min par jour', 'jour_k': 'Jour {n}',
        'meds': 'Tes méditations', 'notes': 'Tes notes',
        'r_fini': 'Tous les jours faits', 'r_termine': 'Défi terminé',
        'r_recommence': 'Recommencé avant la fin', 'r_change': 'Arrêté avant la fin',
        'sans': 'Méditation de l’app', 'h_fait': 'Fait', 'h_pas': 'Pas encore fait', 'h_auj': 'Aujourd’hui',
        'passes_0': 'Un défi terminé, arrêté ou recommencé arrive ici, avec ses jours, ses méditations et tes notes.',
        'refaire': 'Refaire ce défi', 'autre': 'Choisir une autre méditation', 'autre_t': 'Choisis ta méditation du jour',
        'autre_p': 'Celle que tu veux : elle compte pour ton défi dès que tu la termines.', 'autre_ps': 'Celle que tu veux : écoute-la dans l’app, puis coche ta journée ici.', 'cherche': 'Chercher un titre',
        'cats': 'Toutes les catégories', 'durees': ['Toutes les durées', '5 min ou moins', 'De 6 à 10 min', 'De 11 à 15 min', 'Plus de 15 min'],
        'aucune': 'Aucune méditation trouvée. Essaie une autre durée ou un autre mot.', 'choisie': 'Ta méditation choisie', 'retirer': 'Retirer ce choix', 'fermer': 'Fermer',
        'effacer': 'Effacer ce défi', 'effacer_ok': 'Oui, l’effacer',
        'remplace': 'Oui, remplacer mon défi en cours', 'revoir': 'Revoir mon dernier défi',
        'choisis': 'Choisis ta méditation', 'ou': 'Ou l’une de celles-ci', 'seule': 'Quand tu la termines, ce jour se coche tout seul.',
        'ec': 'Écoutée le {d}', 'ec_auj': 'Écoutée aujourd’hui', 'long': 'Si tu as plus de temps',
        'pause_b': 'Mettre en pause', 'pause_p': 'Ton jour et tes notes t’attendent. Tu peux commencer un autre défi, puis revenir à celui-ci.',
        'pause_pt': 'Envie d’un autre thème ou d’un autre défi ? Celui-ci t’attend, avec ton jour et tes notes.',
        'pauses_1': 'Ton défi en pause', 'pauses_n': 'Tes défis en pause', 'p_jour': 'Jour {j} sur {n}',
        'p_auj': 'En pause depuis aujourd’hui', 'p_depuis': 'En pause depuis le {d}', 'p_prevu': 'Prévu le {d}',
        'p_reprendre': 'Reprendre ce défi', 'p_echange': 'Ton défi en cours passera en pause à son tour.',
        'p_arreter': 'Arrêter ce défi', 'p_arreter_ok': 'Oui, l’arrêter', 'p_autre': 'Ou un défi d’une autre durée', 'p_jours': '{n} jours',
        'h_pause_1': '1 jour de pause', 'h_pause_n': '{n} jours de pause', 'p_ok': 'En pause. Il t’attend ici.',
        'p_repris': 'C’est reparti !', 'p_repris_e': 'C’est reparti. Ton autre défi est en pause.', 'p_rappels': 'C’est reparti. Pense à remettre tes rappels.',
        'p_echec': 'Impossible ici : ce navigateur ne garde rien en mémoire.', 'p_compo': 'Ton défi en cours passera en pause. Tu pourras y revenir quand tu veux.',
    },
    'en': {
        'auto': 'Checked off for you after your meditation.',
        'coche_1': 'Day {n} checked off: your meditation counts.', 'coche_n': '{n} days checked off thanks to your meditations.',
        'jour_1': 'Meditation done', 'jour_n': 'Meditations done',
        'hist_t': 'Your challenge history',
        'med_1': '1 guided meditation', 'med_n': '{n} guided meditations', 'plus_1': 'and 1 more', 'plus_n': 'and {n} more',
        'passes_t': 'Your past challenges',
        'faits': '{f} of {n} days done', 'min': '{m} min a day', 'jour_k': 'Day {n}',
        'meds': 'Your meditations', 'notes': 'Your notes',
        'r_fini': 'Every day done', 'r_termine': 'Challenge finished',
        'r_recommence': 'Restarted before the end', 'r_change': 'Stopped before the end',
        'sans': 'App meditation', 'h_fait': 'Done', 'h_pas': 'Not done yet', 'h_auj': 'Today',
        'passes_0': 'When you finish, stop or restart a challenge, you’ll find it here with its days, meditations and your notes.',
        'refaire': 'Do this challenge again', 'autre': 'Choose another meditation', 'autre_t': 'Choose today’s meditation',
        'autre_p': 'Pick any one you like: it counts for your challenge as soon as you finish it.', 'autre_ps': 'Pick any one you like: listen to it in the app, then check off your day here.', 'cherche': 'Search a title',
        'cats': 'All categories', 'durees': ['Any length', '5 min or less', '6 to 10 min', '11 to 15 min', 'Over 15 min'],
        'aucune': 'No meditation found. Try another length or another word.', 'choisie': 'Your chosen meditation', 'retirer': 'Remove this choice', 'fermer': 'Close',
        'effacer': 'Delete this challenge', 'effacer_ok': 'Yes, delete it',
        'remplace': 'Yes, replace my current challenge', 'revoir': 'Back to my last challenge',
        'choisis': 'Choose your meditation', 'ou': 'Or one of these', 'seule': 'When you finish, this day is checked off for you.',
        'ec': 'Listened on {d}', 'ec_auj': 'Listened today', 'long': 'If you have more time',
        'pause_b': 'Pause this challenge', 'pause_p': 'Your day and your notes will be waiting. Start another challenge if you like, then come back to this one.',
        'pause_pt': 'Fancy another theme or another challenge? This one will wait for you, with your day and your notes.',
        'pauses_1': 'Your paused challenge', 'pauses_n': 'Your paused challenges', 'p_jour': 'Day {j} of {n}',
        'p_auj': 'Paused today', 'p_depuis': 'Paused since {d}', 'p_prevu': 'Starts on {d}',
        'p_reprendre': 'Resume this challenge', 'p_echange': 'Your current challenge will be paused in turn.',
        'p_arreter': 'Stop this challenge', 'p_arreter_ok': 'Yes, stop it', 'p_autre': 'Or a challenge of another length', 'p_jours': '{n} days',
        'h_pause_1': '1 day on pause', 'h_pause_n': '{n} days on pause', 'p_ok': 'Paused. It’s waiting for you here.',
        'p_repris': 'Off you go again!', 'p_repris_e': 'Off you go again. Your other challenge is paused.', 'p_rappels': 'Off you go again. Remember to set your reminders back.',
        'p_echec': 'Not possible here: this browser doesn’t store anything.', 'p_compo': 'Your current challenge will be paused. Come back to it whenever you like.',
    },
    'es': {
        'auto': 'Se marcó solo tras tu meditación.',
        'coche_1': 'Día {n} marcado: tu meditación cuenta.', 'coche_n': '{n} días marcados gracias a tus meditaciones.',
        'jour_1': 'Meditación hecha', 'jour_n': 'Meditaciones hechas',
        'hist_t': 'El historial de tu reto',
        'med_1': '1 meditación guiada', 'med_n': '{n} meditaciones guiadas', 'plus_1': 'y 1 más', 'plus_n': 'y {n} más',
        'passes_t': 'Tus retos anteriores',
        'faits': '{f} de {n} días hechos', 'min': '{m} min al día', 'jour_k': 'Día {n}',
        'meds': 'Tus meditaciones', 'notes': 'Tus notas',
        'r_fini': 'Todos los días hechos', 'r_termine': 'Reto terminado',
        'r_recommence': 'Reiniciado antes del final', 'r_change': 'Dejado antes del final',
        'sans': 'Meditación de la app', 'h_fait': 'Hecho', 'h_pas': 'Aún sin hacer', 'h_auj': 'Hoy',
        'passes_0': 'Cuando terminas, dejas o reinicias un reto, lo encuentras aquí con sus días, sus meditaciones y tus notas.',
        'refaire': 'Repetir este reto', 'autre': 'Elegir otra meditación', 'autre_t': 'Elige tu meditación del día',
        'autre_p': 'La que quieras: cuenta para tu reto en cuanto la terminas.', 'autre_ps': 'La que quieras: escúchala en la app y luego marca tu día aquí.', 'cherche': 'Buscar un título',
        'cats': 'Todas las categorías', 'durees': ['Cualquier duración', '5 min o menos', 'De 6 a 10 min', 'De 11 a 15 min', 'Más de 15 min'],
        'aucune': 'No se encontró ninguna meditación. Prueba otra duración u otra palabra.', 'choisie': 'Tu meditación elegida', 'retirer': 'Quitar esta elección', 'fermer': 'Cerrar',
        'effacer': 'Borrar este reto', 'effacer_ok': 'Sí, borrarlo',
        'remplace': 'Sí, cambiar mi reto en curso', 'revoir': 'Volver a mi último reto',
        'choisis': 'Elige tu meditación', 'ou': 'O una de estas', 'seule': 'Al terminarla, este día se marca solo.',
        'ec': 'Escuchada el {d}', 'ec_auj': 'Escuchada hoy', 'long': 'Si tienes más tiempo',
        'pause_b': 'Poner en pausa', 'pause_p': 'Tu día y tus notas te esperan. Puedes empezar otro reto y volver luego a este.',
        'pause_pt': '¿Te apetece otro tema u otro reto? Este te espera, con tu día y tus notas.',
        'pauses_1': 'Tu reto en pausa', 'pauses_n': 'Tus retos en pausa', 'p_jour': 'Día {j} de {n}',
        'p_auj': 'En pausa desde hoy', 'p_depuis': 'En pausa desde el {d}', 'p_prevu': 'Empieza el {d}',
        'p_reprendre': 'Retomar este reto', 'p_echange': 'Tu reto en curso quedará en pausa.',
        'p_arreter': 'Dejar este reto', 'p_arreter_ok': 'Sí, dejarlo', 'p_autre': 'O un reto de otra duración', 'p_jours': '{n} días',
        'h_pause_1': '1 día en pausa', 'h_pause_n': '{n} días en pausa', 'p_ok': 'En pausa. Te espera aquí.',
        'p_repris': '¡Seguimos!', 'p_repris_e': '¡Seguimos! Tu otro reto está en pausa.', 'p_rappels': '¡Seguimos! Recuerda volver a poner tus recordatorios.',
        'p_echec': 'Aquí no es posible: este navegador no guarda nada.', 'p_compo': 'Tu reto en curso quedará en pausa. Podrás volver a él cuando quieras.',
    },
}


def texte(c, k):
    """Un texte commun, dans la langue de la page."""
    return c.ty(TEXTES.get(c.lang, TEXTES['en'])[k])


def _replie(c, cls, titre, dedans):
    return f'<details class="sv {cls}" hidden><summary><span>{c.E(texte(c, titre))}</span><em></em></summary>{dedans}</details>'


def auto(c):
    """Petite mention sous le bouton « C'est fait »."""
    return f'<small class="sv-auto" hidden>{c.E(texte(c, "auto"))}</small>'


def jour(c):
    """Méditations faites le jour affiché."""
    return '<div class="sv-jour" hidden></div>'


def histoire(c):
    """L'historique du défi en cours, jour par jour."""
    return _replie(c, 'sv-hist', 'hist_t', '<ul class="sv-l"></ul>')


def passes(c):
    """« Tes défis passés » : les quatre défis ensemble, avec ou sans défi en cours."""
    return _replie(c, 'sv-passes', 'passes_t', f'<p class="sv-p0">{c.E(texte(c, "passes_0"))}</p><div class="sv-pl"></div>').replace(' hidden>', '>', 1)


def pauses(c, autres=False):
    """« Tes défis en pause », rempli par suivi.js ; caché tant qu'il n'y en a pas. autres : avec les défis des autres durées (au départ)."""
    return f'<div class="sv-pauses"{" data-autres" if autres else ""} hidden></div>'


def pauser(c, cls, theme=False):
    """(bouton « Mettre en pause », sa phrase) : rien n'est perdu, un seul toucher suffit. theme : la page a des thèmes."""
    return (f'<button type="button" class="ot-btn2 {cls}">{c.E(texte(c, "pause_b"))}</button>',
            f'<p class="sv-pa">{c.E(texte(c, "pause_pt" if theme else "pause_p"))}</p>')


def attendra(c):
    """Au-dessus du bouton du composeur, quand un défi est en cours : il passera en pause."""
    return f'<p class="sv-pe" hidden>{c.E(texte(c, "p_compo"))}</p>'


def choisir(c):
    """Le panneau « une autre méditation » : une fenêtre (<dialog>) remplie par suivi.js à la première ouverture."""
    return f'<dialog class="sv-choix" aria-label="{c.E(texte(c, "autre_t"))}"></dialog>'


def catalogue(c):
    """MDO.D.defisMeds : tout le catalogue de l'app qui a une page dans la langue, par catégorie : [{c, n : nom, h : page,
    l : [[id, titre, minutes], …]}], de la plus courte à la plus longue."""
    with open(os.path.join(os.path.dirname(TXT), 'app_catalog.json'), encoding='utf-8') as f: cat = json.load(f)['categories']
    out = []
    for cid, x in cat.items():
        l = [s for s in (c.seance(m['id']) for m in x['meds']) if s]
        if not l: continue
        mn = lambda s: int(''.join(ch for ch in str(s['min']).split()[0] if ch.isdigit()) or 10)
        out.append({'c': cid, 'n': l[0]['cat'], 'h': l[0]['h'].split('#')[0], 'l': sorted(([s['id'], s['titre'], mn(s)] for s in l), key=lambda m: m[2])})
    return out


def config(c):
    """(réglages MDO.D.defisPasses, libellés MDO.t) : noms des défis et des thèmes, repris des textes des quatre pages, et les
    vignettes de chaque plante."""
    def o(k):
        with open(os.path.join(TXT, f'{k}_{c.lang}.json'), encoding='utf-8') as f: return json.load(f).get('outil', {})
    d30 = o('defis')
    noms = {'defis': d30['titre_defi'], 'defi21': o('defi21')['titre_defi'], 'defi7': o('defi7')['aria'], 'defi14': o('defi14')['aria']}
    D = c.ty({'noms': noms, 'themes': {k: x['nom'] for k, x in d30['banque']['themes'].items()}})
    D['vignettes'] = defis_scenes.vignettes()
    D['pages'] = {n: c.chemin(k) for n, k in (('7', 'defi7'), ('14', 'defi14'), ('21', 'defi21'), ('30', 'defis')) if c.chemin(k)}   # « Refaire ce défi »
    return D, {'sv_' + k: c.ty('|'.join(v) if isinstance(v, list) else v) for k, v in TEXTES.get(c.lang, TEXTES['en']).items()}


CSS = """
/* suivi des défis (18-12) : méditations faites, jour coché seul, défis passés */
.sv-auto{display:block;font-size:13px;line-height:1.4;color:var(--gold)}
.sv-jour{max-width:560px;box-sizing:border-box;margin:18px auto 0;padding:14px 16px;border-radius:16px;border:1px solid rgba(243,217,164,.26);background:rgba(243,217,164,.05);text-align:left}
.sv-t{margin:0 0 8px;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--gold)}
.ot-med span .sv-ec{color:var(--gold)}
.sv-nc{font-style:normal;white-space:nowrap}
.sv-l,.sv-n{display:grid;gap:10px;list-style:none;margin:0;padding:0;text-align:left}
.sv-l b{display:block;font:600 18.5px/1.25 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sv-l span{display:block;margin-top:2px;font-size:13.5px;line-height:1.4;color:var(--muted);font-variant-numeric:tabular-nums}
.sv-n b{display:block;margin:0 0 2px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
.sv-n span,.sv-nt{display:block;white-space:pre-line;overflow-wrap:break-word;font-size:15px;line-height:1.55;color:var(--ink)}
.sv p{padding:0}
.sv{margin:18px 0 0;padding:0;border-radius:20px;border:1px solid var(--line);background:rgba(255,255,255,.025);text-align:left}
.sv summary{display:flex;align-items:center;gap:8px 12px;min-height:54px;box-sizing:border-box;padding:12px 18px;cursor:pointer;list-style:none;-webkit-tap-highlight-color:transparent}
.sv summary::-webkit-details-marker{display:none}
.sv summary::after{content:"";flex:none;width:8px;height:8px;margin:-4px 4px 0 2px;border:solid var(--gold);border-width:0 1.8px 1.8px 0;transform:rotate(45deg);transition:transform .2s}
.sv[open]>summary::after,.sv-p[open]>summary::after{margin-top:4px;transform:rotate(-135deg)}
.sv summary:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px;border-radius:18px}
.sv summary>span{flex:1 1 auto;min-width:0}
.sv>summary>span{font:600 11.5px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
.sv summary em{flex:none;font:normal 14px/1.35 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--muted);font-variant-numeric:tabular-nums}
.sv-hist>.sv-l{gap:14px;padding:4px 18px 20px}
.sv-hist li{position:relative;padding:0 0 0 30px}
.sv-hist li::before{content:"";position:absolute;left:0;top:3px;width:17px;height:17px;box-sizing:border-box;border-radius:50%;border:1.5px solid rgba(255,255,255,.3)}
.sv-hist li.ok::before{border-color:transparent;background:radial-gradient(circle at 50% 35%,#ffe0a3,#e6a95a)}
.sv-hist li.auj:not(.ok)::before{border-color:#F3D9A4}
.sv-hist li .sv-nt{margin-top:4px;font-size:14.5px;color:var(--ink)}
.sv-hist li .sv-hm{color:var(--ink)}
.sv-hist li .sv-nb{display:inline;white-space:nowrap}
.sv p.sv-p0{margin:0;padding:0 18px 18px;font-size:14.5px;line-height:1.5;color:var(--muted)}
.sv-hist li.sv-hp{padding:2px 0 2px 30px}
.sv-hist li.sv-hp::before{top:50%;left:8px;width:1px;height:26px;margin-top:-13px;border:0;border-radius:0;background:repeating-linear-gradient(180deg,rgba(243,217,164,.7) 0 3px,transparent 3px 7px)}
.sv-hist li.sv-hp span{margin:0;font-style:italic}
/* défis en pause (24-12) */
.sv-pa{max-width:460px;margin:12px auto 0;padding:0;text-align:center;font-size:14.5px;line-height:1.5;color:var(--muted);text-wrap:pretty}
.sv-pe{max-width:460px;margin:18px auto 0;padding:0;text-align:center;font-size:14.5px;line-height:1.5;color:var(--gold);text-wrap:pretty}
.sv-pauses{max-width:560px;box-sizing:border-box;margin:0 auto 28px;padding:16px;border-radius:20px;border:1px solid rgba(243,217,164,.38);background:rgba(243,217,164,.06);text-align:left}
.df-bas .sv-pauses,.dj-fin2 .sv-pauses{margin:24px auto 0}
.sv-ql{display:grid;gap:18px;list-style:none;margin:0;padding:0}
.sv-q{margin:0;padding:0}
.sv-q+.sv-q{padding-top:18px;border-top:1px solid rgba(255,255,255,.1)}
.sv-qh{display:flex;align-items:center;gap:14px}
.sv-qh .sv-pi{margin:0}
.sv-qh>span:last-child{flex:1;min-width:0}
.sv-qh b{display:block;font:600 21px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sv-qh small{display:block;margin-top:3px;font-size:14px;line-height:1.35;color:var(--muted)}
.sv-pauses .sv-qr{display:flex;align-items:center;justify-content:center;width:100%;box-sizing:border-box;margin:14px 0 0;text-align:center;text-decoration:none}
.sv-pauses .sv-qe{margin:8px 0 0;padding:0;text-align:center;font-size:13.5px;line-height:1.4;color:var(--muted)}
.sv-qx{display:block;min-height:44px;margin:4px auto -8px;padding:0 10px;border:0;background:none;color:var(--muted);font-size:14px;text-decoration:underline;text-underline-offset:4px;cursor:pointer}
.sv-pauses .sv-qa{margin:18px 0 8px;padding:14px 0 0;border-top:1px solid rgba(255,255,255,.1);font-size:14.5px;line-height:1.4;color:var(--ink);text-align:center}
.sv-pauses .sv-qn{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0;padding:0}
.sv-qn a{display:flex;align-items:center;min-height:44px;box-sizing:border-box;padding:0 18px;border-radius:99px;border:1px solid rgba(243,217,164,.4);color:#F3D9A4;font:600 14.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;text-decoration:none;white-space:nowrap}
.sv-qn a:hover{border-color:#F3D9A4;background:rgba(243,217,164,.08)}
.sv-qr:focus-visible,.sv-qx:focus-visible,.sv-qn a:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.sv-re{display:flex;width:max-content;max-width:100%;margin:16px 0 0}
/* une autre méditation : bouton, choix du jour, fenêtre */
.sv-autre{display:flex;margin:14px auto 0}
.sv-lien{display:block;min-height:40px;margin:2px auto 0;padding:0 8px;border:0;background:none;color:var(--muted);font-size:13.5px;text-decoration:underline;text-underline-offset:4px;cursor:pointer}
.sv-choix{box-sizing:border-box;width:min(560px,calc(100vw - 20px));max-width:none;height:min(720px,calc(100dvh - 40px - env(safe-area-inset-top,0px) - env(safe-area-inset-bottom,0px)));max-height:none;margin:auto;padding:0;border:1px solid rgba(243,217,164,.45);border-radius:24px;background:#17142b;color:#fff7e8;overflow:hidden}
.sv-choix[open]{display:flex;flex-direction:column}
.sv-choix::backdrop{background:rgba(6,5,16,.72)}
.sv-ct{flex:none;padding:18px 18px 13px;border-bottom:1px solid rgba(255,255,255,.1)}
.sv-ct h2{margin:0 52px 0 0;padding:0;font:600 26px/1.15 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-align:left}
.sv-cx{position:absolute;right:10px;top:10px;width:44px;height:44px;border:0;border-radius:50%;background:rgba(255,255,255,.08);color:#fff7e8;font-size:22px;line-height:1;cursor:pointer}
.sv-cf{display:grid;gap:8px;margin:0 6px}
@media(min-width:520px){.sv-cf{grid-template-columns:1fr 1fr}.sv-cf input{grid-column:1/-1}}
.sv-cf input,.sv-cf select{box-sizing:border-box;width:100%;min-width:0;min-height:46px;margin:0;padding:0 12px;border-radius:12px;border:1px solid rgba(255,255,255,.24);background:#221e3c;color:#fff7e8;font:500 16px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;color-scheme:dark}
.sv-cl{flex:1;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:6px 12px 18px}
.sv-cl h3{margin:16px 6px 8px;padding:0;font:600 11.5px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:#F3D9A4;text-align:left}
.sv-cl button{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;align-items:center;width:100%;min-height:50px;margin:0 0 6px;padding:8px 14px;box-sizing:border-box;border-radius:14px;border:1px solid rgba(255,255,255,.11);background:rgba(255,255,255,.035);color:#fff7e8;text-align:left;font:600 18.5px/1.22 'Cormorant Garamond',Georgia,serif;cursor:pointer}
.sv-cl button em{font:500 13.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;font-style:normal;color:rgba(245,230,200,.78);white-space:nowrap;font-variant-numeric:tabular-nums}
.sv-cl button.oui{border-color:#F3D9A4;background:rgba(243,217,164,.14)}
.sv-cl button:focus-visible,.sv-cx:focus-visible,.sv-cf :focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.sv-cl p{margin:24px 10px;text-align:center;font-size:15px;line-height:1.5;color:rgba(245,230,200,.8)}
.sv-cl .sv-cp{margin:8px 6px 12px;padding:0;text-align:left;font-size:14.5px;line-height:1.45}
.sv-pl{display:grid;gap:10px;padding:0 12px 12px}
.sv-p{margin:0;padding:0;border-radius:16px;border:1px solid rgba(255,255,255,.1);background:rgba(10,9,22,.35)}
.sv-p summary{padding:12px 14px}
.sv-p summary b{display:block;font:600 20px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.sv-p summary small{display:block;margin-top:3px;font-size:13.5px;line-height:1.35;color:var(--muted)}
.sv-p summary em{font-weight:600;color:var(--gold)}
.sv-pi{position:relative;display:block;overflow:hidden;flex:none;width:52px;height:65px;margin:-2px 2px -2px -4px;border-radius:12px;background:#FBFAF6;box-shadow:0 0 0 1px rgba(243,217,164,.4)}
.sv-pi img{position:absolute;max-width:none}   /* la planche des vignettes, glissée sur le bon jour (suivi.js) */
.sv-pd{padding:0 14px 14px}
.sv-pd .sv-t{margin:18px 0 8px}
.sv-pr,.sv-tot{margin:0 0 10px;font-size:14.5px;line-height:1.45;color:var(--ink)}
.sv-pts{display:flex;flex-wrap:wrap;gap:6px;margin:0}
.sv-pts i{display:flex;align-items:center;justify-content:center;width:28px;height:28px;box-sizing:border-box;border-radius:50%;border:1px solid rgba(255,255,255,.2);font:normal 12.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;color:var(--dim);font-variant-numeric:tabular-nums}
.sv-pts i.ok{border-color:transparent;background:radial-gradient(circle at 50% 35%,#ffe0a3,#e6a95a);color:#3a2410;font-weight:600}
.sv-x{display:block;min-height:44px;margin:12px 0 -6px;padding:0;border:0;background:none;color:var(--muted);font-size:14px;text-decoration:underline;text-underline-offset:4px;cursor:pointer}
@media(max-width:560px){.sv>summary{flex-wrap:wrap;position:relative;padding-right:40px}.sv>summary::after{position:absolute;right:18px;top:50%;margin-top:-7px}.sv[open]>summary::after{margin-top:-1px}
 .sv-hist>summary>span{flex-basis:100%}
 .sv-pts{display:grid;grid-template-columns:repeat(7,28px);gap:5px}}
@media(prefers-reduced-motion:reduce){.sv summary::after{transition:none}}
"""
