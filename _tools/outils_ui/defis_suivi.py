# -*- coding: utf-8 -*-
"""Suivi commun des défis (18-12-2026), pour les quatre pages : 7, 14, 21 et 30 jours (defis.py, defi21.py), 7 et 14 jours
(defi7.py, defi14.py). Ce n'est pas un outil : seulement les blocs, les textes et le style qu'elles partagent.
- méditations faites pendant le défi (l'app les donne) : liste du jour et résumé repliable ;
- jour coché tout seul après une méditation, avec une petite mention ;
- « Tes défis passés », repliable : dates, jours faits, méditations, notes, et la plante du défi au
  jour atteint (lotus, bambou, arbre ou jardin : defis_scenes.py) ;
- note du jour : 2 000 signes, le champ grandit avec le texte.
Tout bloc vide reste caché. Script : assets/outils/defis/suivi.js (MDO_DEFIS), avant celui du défi."""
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
        'hist_t': 'Tes méditations du défi',
        'med_1': '1 méditation guidée', 'med_n': '{n} méditations guidées', 'plus_1': 'et 1 autre', 'plus_n': 'et {n} autres',
        'passes_t': 'Tes défis passés',
        'faits': '{f} jours faits sur {n}', 'min': '{m} min par jour', 'jour_k': 'Jour {n}',
        'meds': 'Tes méditations', 'notes': 'Tes notes',
        'r_fini': 'Tous les jours faits', 'r_termine': 'Défi terminé',
        'r_recommence': 'Recommencé avant la fin', 'r_change': 'Arrêté avant la fin',
        'effacer': 'Effacer ce défi', 'effacer_ok': 'Oui, l’effacer',
        'remplace': 'Oui, remplacer mon défi en cours', 'revoir': 'Revoir mon dernier défi',
        'choisis': 'Choisis ta méditation', 'ou': 'Ou l’une de celles-ci', 'seule': 'Quand tu la termines, ce jour se coche tout seul.',
        'ec': 'Écoutée le {d}', 'ec_auj': 'Écoutée aujourd’hui', 'long': 'Si tu as plus de temps',
    },
    'en': {
        'auto': 'Ticked off for you after your meditation.',
        'coche_1': 'Day {n} ticked off: your meditation counts.', 'coche_n': '{n} days ticked off thanks to your meditations.',
        'jour_1': 'Meditation done', 'jour_n': 'Meditations done',
        'hist_t': 'Your meditations in this challenge',
        'med_1': '1 guided meditation', 'med_n': '{n} guided meditations', 'plus_1': 'and 1 more', 'plus_n': 'and {n} more',
        'passes_t': 'Your past challenges',
        'faits': '{f} of {n} days done', 'min': '{m} min a day', 'jour_k': 'Day {n}',
        'meds': 'Your meditations', 'notes': 'Your notes',
        'r_fini': 'Every day done', 'r_termine': 'Challenge finished',
        'r_recommence': 'Restarted before the end', 'r_change': 'Stopped before the end',
        'effacer': 'Delete this challenge', 'effacer_ok': 'Yes, delete it',
        'remplace': 'Yes, replace my current challenge', 'revoir': 'Back to my last challenge',
        'choisis': 'Choose your meditation', 'ou': 'Or one of these', 'seule': 'When you finish, this day is ticked off for you.',
        'ec': 'Listened on {d}', 'ec_auj': 'Listened today', 'long': 'If you have more time',
    },
    'es': {
        'auto': 'Se marcó solo tras tu meditación.',
        'coche_1': 'Día {n} marcado: tu meditación cuenta.', 'coche_n': '{n} días marcados gracias a tus meditaciones.',
        'jour_1': 'Meditación hecha', 'jour_n': 'Meditaciones hechas',
        'hist_t': 'Tus meditaciones del reto',
        'med_1': '1 meditación guiada', 'med_n': '{n} meditaciones guiadas', 'plus_1': 'y 1 más', 'plus_n': 'y {n} más',
        'passes_t': 'Tus retos anteriores',
        'faits': '{f} de {n} días hechos', 'min': '{m} min al día', 'jour_k': 'Día {n}',
        'meds': 'Tus meditaciones', 'notes': 'Tus notas',
        'r_fini': 'Todos los días hechos', 'r_termine': 'Reto terminado',
        'r_recommence': 'Reiniciado antes del final', 'r_change': 'Dejado antes del final',
        'effacer': 'Borrar este reto', 'effacer_ok': 'Sí, borrarlo',
        'remplace': 'Sí, cambiar mi reto en curso', 'revoir': 'Volver a mi último reto',
        'choisis': 'Elige tu meditación', 'ou': 'O una de estas', 'seule': 'Al terminarla, este día se marca solo.',
        'ec': 'Escuchada el {d}', 'ec_auj': 'Escuchada hoy', 'long': 'Si tienes más tiempo',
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
    """Toutes les méditations du défi en cours."""
    return _replie(c, 'sv-hist', 'hist_t', '<ul class="sv-l"></ul>')


def passes(c):
    """« Tes défis passés » : les quatre défis ensemble, avec ou sans défi en cours."""
    return _replie(c, 'sv-passes', 'passes_t', '<div class="sv-pl"></div>')


def config(c):
    """(réglages MDO.D.defisPasses, libellés MDO.t) : noms des défis et des thèmes, repris des textes des quatre pages, et les
    vignettes de chaque plante."""
    def o(k):
        with open(os.path.join(TXT, f'{k}_{c.lang}.json'), encoding='utf-8') as f: return json.load(f).get('outil', {})
    d30 = o('defis')
    noms = {'defis': d30['titre_defi'], 'defi21': o('defi21')['titre_defi'], 'defi7': o('defi7')['aria'], 'defi14': o('defi14')['aria']}
    D = c.ty({'noms': noms, 'themes': {k: x['nom'] for k, x in d30['banque']['themes'].items()}})
    D['vignettes'] = defis_scenes.vignettes()
    return D, {'sv_' + k: c.ty(v) for k, v in TEXTES.get(c.lang, TEXTES['en']).items()}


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
.sv-hist>.sv-l{padding:4px 18px 18px}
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
