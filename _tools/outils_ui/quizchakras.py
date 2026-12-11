# -*- coding: utf-8 -*-
"""Quiz chakras de la semaine (09-12-2026) : 10 questions tirées chaque lundi dans une banque de 48 (moteur parcours.js,
mode « quiz »), les mêmes pour tout le monde du lundi au dimanche, une explication après chaque réponse, puis le score
animé, un rang (de la graine de lotus au lotus aux mille pétales, dessiné au trait), le corrigé et des séances de l'app.
Script : assets/outils/quizchakras.js. Textes : _tools/outils/quizchakras_<langue>.json (clé « outil », questions par identifiant).

Tirage : une question par famille (10 familles), à tour de rôle d'une semaine à l'autre (semaine 0 = lundi 7 décembre 2026).
L'ordre des questions dans chaque famille a été cherché pour qu'aucune explication ne donne la réponse d'une autre question
de la même semaine (travail/quizchakras/rangs.py). Si le script ne trouve pas la banque, le moteur tire 10 questions lui-même."""
import math
import random

JS = ['commun', 'quizchakras', 'parcours']
EPOQUE = [2026, 12, 7]
FAMILLES = ['nom', 'sens', 'lieu', 'ordre', 'couleur', 'element', 'mantra', 'symbole', 'histoire', 'notion']
# (identifiant, famille, chakra : 0 racine … 6 couronne, None si la question porte sur tous) — dans l'ordre de rotation
BANQUE = [
    ('n2', 'nom', 3), ('n1', 'nom', 0), ('n4', 'nom', 5), ('n3', 'nom', 4), ('n5', 'nom', 1),
    ('s4', 'sens', 0), ('s3', 'sens', 3), ('s5', 'sens', None), ('s1', 'sens', 6), ('s2', 'sens', 2),
    ('l1', 'lieu', 2), ('l4', 'lieu', 6), ('l5', 'lieu', 0), ('l3', 'lieu', 1), ('l2', 'lieu', 5),
    ('o1', 'ordre', 3), ('o2', 'ordre', None), ('o3', 'ordre', 4), ('o4', 'ordre', 1),
    ('c4', 'couleur', 0), ('c1', 'couleur', 1), ('c5', 'couleur', 2), ('c3', 'couleur', 5), ('c2', 'couleur', 3),
    ('e2', 'element', 1), ('e1', 'element', 0), ('e5', 'element', 4), ('e3', 'element', 2), ('e4', 'element', 3),
    ('m5', 'mantra', 5), ('m3', 'mantra', 2), ('m2', 'mantra', 3), ('m1', 'mantra', 0), ('m4', 'mantra', 4),
    ('y3', 'symbole', 2), ('y2', 'symbole', 5), ('y5', 'symbole', 1), ('y1', 'symbole', 3), ('y4', 'symbole', 0),
    ('h1', 'histoire', None), ('h5', 'histoire', None), ('h4', 'histoire', None), ('h2', 'histoire', None), ('h3', 'histoire', None),
    ('k1', 'notion', None), ('k2', 'notion', None), ('k3', 'notion', None), ('k4', 'notion', None),
]
# couleurs des chakras de la page pilier, de la racine à la couronne
COULEURS = ['#E0524F', '#F08A3C', '#F2C94C', '#5DBB7A', '#4FA3E0', '#5B5FD6', '#A66BE0']
RANGS = [('r1', 3), ('r2', 6), ('r3', 8), ('r4', 10)]
SEANCES = ['chakra01', 'chakra02', 'cons02', 'corpsc01', '3emeoe04']


# ───────────────────────────── dessins ─────────────────────────────
def n(x):
    s = f'{x:.1f}'
    if s.endswith('.0'): s = s[:-2]
    return '0' if s == '-0' else s


def pt(p):
    return f'{n(p[0])} {n(p[1])}'


def polaire(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def cercle(cx, cy, r, depart=-90):
    x0, y0 = polaire(cx, cy, r, depart)
    x1, y1 = polaire(cx, cy, r, depart + 180)
    return f'M{n(x0)} {n(y0)}A{n(r)} {n(r)} 0 1 1 {n(x1)} {n(y1)}A{n(r)} {n(r)} 0 1 1 {n(x0)} {n(y0)}'


def lisse(pts, ferme=False):
    """Courbe douce passant par tous les points (Catmull-Rom → Bézier)."""
    P = list(pts) + ([pts[0], pts[1]] if ferme else [])
    d = f'M{pt(P[0])}'
    for i in range(len(P) - 1 - (1 if ferme else 0)):
        p0 = P[i - 1] if i > 0 else (P[-3] if ferme else P[i])
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f'C{pt(c1)} {pt(c2)} {pt(p2)}'
    return d + ('Z' if ferme else '')


def petales(nb, r0, r1, larg, decal, cx=50, cy=50):
    out = []
    for k in range(nb):
        a = decal + 360 * k / nb
        p0, p1 = polaire(cx, cy, r0, a), polaire(cx, cy, r1, a)
        m = (r0 + r1) / 2
        c1, c2 = polaire(cx, cy, m, a - larg), polaire(cx, cy, m, a + larg)
        out.append(f'M{pt(p0)}Q{pt(c1)} {pt(p1)}Q{pt(c2)} {pt(p0)}')
    return out


def eau():
    return ['M24 84C38 88.5 62 88.5 76 84', 'M34 92C44 94.5 56 94.5 66 92']


def lotus_rang(cle):
    """Le lotus de chaque rang, au trait (carré 0..100) : graine, bouton, fleur, mille pétales. [(d, facteur d'épaisseur)]"""
    if cle == 'r1':
        return [('M41 73A9 6.5 0 1 1 59 73A9 6.5 0 1 1 41 73', 1), ('M50 66.5C48 58 52.5 51 50.5 42', 1),
                ('M50.6 46C47 40 41 37.5 35 39C39 44.5 45 46.5 50.6 46', .8), ('M50.6 46C54 39 60 35.5 66 36.5C62.5 42.5 56.5 45.5 50.6 46', .8),
                ('M24 84C38 88.5 62 88.5 76 84', .7), ('M34 92C44 94.5 56 94.5 66 92', .5), ('P50 31', 1.5)]
    if cle == 'r2':
        return [('M50 84C49 74 51 66 50 55', 1), ('M50 18C61 30 63 44 50 55C37 44 39 30 50 18Z', 1),
                ('M50 55C40 54 32.5 47 32 37C40 40 46.5 46 50 55', .8), ('M50 55C60 54 67.5 47 68 37C60 40 53.5 46 50 55', .8),
                ('M50 24C55 33 55.5 43 50 51', .5), ('M24 84C38 88.5 62 88.5 76 84', .7), ('M34 92C44 94.5 56 94.5 66 92', .5)]
    if cle == 'r3':
        return [('M50 69C39 57 38 35 50 17C62 35 61 57 50 69Z', 1), ('M49 68C36 65 27.5 51 28.5 31.5C38 37 46 48 49 68', 1),
                ('M51 68C64 65 72.5 51 71.5 31.5C62 37 54 48 51 68', 1), ('M48 69C33 70 19 62 12 47C25 46 39 54 48 69', 1),
                ('M52 69C67 70 81 62 88 47C75 46 61 54 52 69', 1), ('M27 75C40 80.5 60 80.5 73 75', 1), ('M21 85C35 81 65 81 79 85', .7),
                ('M33 91C43 88.5 57 88.5 67 91', .5)]
    t = [(cercle(50, 50, 6), 1)] + [(d, .75) for d in petales(12, 7, 22, 15, -90)]
    t += [(cercle(50, 50, 23.5), .6)] + [(d, .55) for d in petales(24, 24, 37, 6.5, -90 + 7.5)]
    t += [('P' + pt(polaire(50, 50, 41.5, -90 + 15 * k)), .9) for k in range(24)] + [('P50 50', 1.4)]
    return t


def svg_traits(traits):
    out = []
    for d, f in traits:
        if d.startswith('P'):   # un point de lumière
            x, y = (float(v) for v in d[1:].split())
            r = 1.1 * f
            out.append(f'<path d="M{n(x - r)} {n(y)}A{n(r)} {n(r)} 0 1 0 {n(x + r)} {n(y)}A{n(r)} {n(r)} 0 1 0 {n(x - r)} {n(y)}Z" fill="currentColor" stroke="none"/>')
        elif f == 1:
            out.append(f'<path d="{d}"/>')
        else:
            out.append(f'<path d="{d}" style="stroke-width:calc(var(--syw,2px) * {f})"/>')
    return ''.join(out)


def miroir(pts, axe=100):
    return [(2 * axe - x, y) for x, y in pts]


def silhouette(alt):
    """Silhouette assise en méditation (de face) et ses sept chakras qui s'allument de la racine à la couronne."""
    droite = [(106, 55), (108, 63), (121, 68), (136, 73), (145, 85), (148, 104), (151, 124), (157, 140), (166, 151), (176, 158),
              (186, 167), (188, 178), (180, 188), (163, 193), (138, 195), (116, 195)]
    corps = lisse(droite + [(100, 194.5)] + list(reversed(miroir(droite))), ferme=True)
    bras = lisse([(131, 92), (132, 112), (136, 130), (143, 144), (152, 154)])
    jambes = ['M36 174C64 192 98 191 124 184', 'M164 174C136 192 102 191 76 184']
    ys = [166, 139, 113, 88, 62, 37, 15]   # racine → couronne
    grad = ''.join(f'<stop offset="{n(100 * k / 6)}%" stop-color="{c}"/>' for k, c in enumerate(COULEURS))
    pts = ''.join(f'<g class="qc-pt" style="--i:{k}"><circle cx="100" cy="{y}" r="11" fill="url(#qc-h{k})"/>'
                  f'<circle cx="100" cy="{y}" r="3.6" fill="{c}"/><circle cx="100" cy="{y}" r="1.3" fill="#fff8ec"/></g>'
                  for k, (y, c) in enumerate(zip(ys, COULEURS)))
    halos = ''.join(f'<radialGradient id="qc-h{k}"><stop offset="0" stop-color="{c}" stop-opacity=".75"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                    for k, c in enumerate(COULEURS))
    return (f'<svg class="qc-sil" viewBox="0 0 200 210" role="img" aria-label="{alt}"><defs>'
            f'<radialGradient id="qc-aura"><stop offset="0" stop-color="#A66BE0" stop-opacity=".30"/><stop offset=".55" stop-color="#5B5FD6" stop-opacity=".10"/>'
            f'<stop offset="1" stop-color="#5B5FD6" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="qc-tete"><stop offset="0" stop-color="#F3D9A4" stop-opacity=".32"/><stop offset="1" stop-color="#F3D9A4" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="qc-corps" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E2C285" stop-opacity=".13"/>'
            f'<stop offset="1" stop-color="#E2C285" stop-opacity=".03"/></linearGradient>'
            f'<linearGradient id="qc-sush" x1="0" y1="1" x2="0" y2="0">{grad}</linearGradient>{halos}</defs>'
            f'<circle class="qc-aura" cx="100" cy="104" r="100" fill="url(#qc-aura)"/><circle cx="100" cy="37" r="30" fill="url(#qc-tete)"/>'
            f'<g fill="url(#qc-corps)" stroke="#E2C285" stroke-opacity=".72" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{corps}"/><circle cx="100" cy="38" r="15"/></g>'
            f'<g fill="none" stroke="#E2C285" stroke-opacity=".5" stroke-width="1.1" stroke-linecap="round">'
            f'<path d="{bras}"/><path d="{lisse(miroir([(131, 92), (132, 112), (136, 130), (143, 144), (152, 154)]))}"/>'
            + ''.join(f'<path d="{d}"/>' for d in jambes)
            + '</g>'
            f'<g fill="none" stroke="#E2C285" stroke-opacity=".7" stroke-width="1.1"><circle cx="164" cy="156" r="4.2"/><circle cx="36" cy="156" r="4.2"/></g>'
            f'<line x1="100" y1="166" x2="100" y2="15" stroke="url(#qc-sush)" stroke-width="1.6" stroke-opacity=".55"/>'
            f'<line class="qc-fil" x1="100" y1="166" x2="100" y2="15" stroke="#fff8ec" stroke-width="2" stroke-linecap="round" stroke-opacity=".8"/>'
            f'{pts}</svg>')


# ───────────────────────────── l'outil ─────────────────────────────
CSS = """
.qc-art{margin:-4px auto 8px;max-width:300px}
.qc-sem{display:flex;flex-direction:column;align-items:center;gap:4px;margin:0 0 2px;font:600 12px/1.3 'Avenir Next',sans-serif;letter-spacing:.15em;text-transform:uppercase;color:var(--gold)}
.qc-sem span{font-weight:500;letter-spacing:.06em;text-transform:none;font-size:13.5px;color:var(--muted)}
.qc-sil{display:block;width:min(100%,240px);height:auto;margin:0 auto;overflow:visible}
.qc-aura{transform-box:fill-box;transform-origin:center;animation:qc-souffle 9s ease-in-out infinite}
.qc-pt{transform-box:fill-box;transform-origin:center;animation:qc-pouls 7s ease-in-out infinite;animation-delay:calc(var(--i) * .6s)}
.qc-fil{stroke-dasharray:16 320;animation:qc-monte 7s linear infinite}
@keyframes qc-souffle{0%,100%{transform:scale(.92);opacity:.85}50%{transform:scale(1.04);opacity:1}}
@keyframes qc-pouls{0%,100%{opacity:.6;transform:scale(.88)}10%{opacity:1;transform:scale(1.28)}26%{opacity:.85;transform:scale(1)}}
@keyframes qc-monte{from{stroke-dashoffset:-150}to{stroke-dashoffset:170}}
.qc .ot-pc-intro .ot-h{font-size:clamp(27px,3.6vw,38px)}
.qc-r{max-width:820px}
.qc-tete{display:grid;grid-template-columns:minmax(0,230px) minmax(0,1fr);gap:12px 34px;align-items:center}
.qc-med{position:relative;aspect-ratio:1}
.qc-med::before{content:"";position:absolute;inset:12%;border-radius:50%;background:radial-gradient(circle,rgba(243,217,164,.2),rgba(166,107,224,.07) 60%,rgba(10,10,20,0) 72%)}
.qc-anneau{position:absolute;inset:0;width:100%;height:100%;transform:rotate(-90deg)}
.qc-anneau circle{fill:none;stroke-width:4.5}
.qc-anneau .fond{stroke:rgba(255,255,255,.08)}
.qc-anneau .plein{stroke:url(#qc-arc);stroke-linecap:round;stroke-dasharray:100 100;transition:stroke-dashoffset 1.7s cubic-bezier(.2,.7,.3,1) .15s;filter:drop-shadow(0 0 4px rgba(243,217,164,.35))}
.qc-lotus{position:absolute;inset:19%;width:62%;height:62%;color:#E2C285;--syw:1.7px;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;stroke-width:var(--syw);filter:drop-shadow(0 0 6px rgba(243,217,164,.5))}
.qc-nb{margin:0 0 6px;font:600 clamp(56px,7.4vw,78px)/.95 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums tabular-nums;background:linear-gradient(180deg,#fff9ec 30%,#E2C285);-webkit-background-clip:text;background-clip:text;color:transparent}
.qc-nb small{font-size:.42em;margin-left:4px;color:transparent}
.qc-r .ot-r-h{margin-bottom:10px}
.qc-lundi{margin:0;font-size:14.5px;line-height:1.5;color:var(--muted)}
.qc-lundi::before{content:"✦";color:var(--gold);margin-right:8px}
.qc-r .ot-pc-fin{justify-content:flex-start;margin:22px 0 4px}
.qc-recap li{border-left:3px solid var(--qc,var(--line))}
.qc-recap .qc-ta{color:#ffc9c9}
.qc-recap .qc-ok{color:#bff0d4}
.qc-recap .qc-ex{margin-top:6px;font-size:14px;line-height:1.55;color:var(--muted)}
@media(max-width:700px){.qc-tete{grid-template-columns:1fr;justify-items:center;text-align:center}.qc-med{width:min(64vw,230px)}
 .qc-r .ot-pc-fin{justify-content:center}}
@media(prefers-reduced-motion:reduce){.qc-aura,.qc-pt,.qc-fil{animation:none}.qc-fil{display:none}.qc-anneau .plein{transition:none}}
"""


def resultat(c, cle):
    o, E = c.o, c.E
    x = o['rangs'][cle]
    arc = ''.join(f'<stop offset="{n(100 * k / 6)}%" stop-color="{col}"/>' for k, col in enumerate(COULEURS))
    return (f'<div class="ot-r qc-r" data-rang="{cle}"><div class="qc-tete"><div class="qc-med" aria-hidden="true">'
            f'<svg class="qc-anneau" viewBox="0 0 120 120"><defs><linearGradient id="qc-arc" x1="0" y1="0" x2="1" y2="0">{arc}</linearGradient></defs>'
            f'<circle class="fond" cx="60" cy="60" r="54"/><circle class="plein" cx="60" cy="60" r="54" pathLength="100" style="stroke-dashoffset:100"/></svg>'
            f'<svg class="qc-lotus" viewBox="0 0 100 100" data-qc-lotus>{svg_traits(lotus_rang(cle))}</svg></div>'
            f'<div><p class="ot-k" data-qc-sem>{E(o["eyebrow"])}</p>'
            f'<p class="qc-nb" aria-hidden="true"><b data-qc-nb>{{score}}</b><small>/{{max}}</small></p><p class="ot-sr">{E(o["score_sr"])}</p>'
            f'<p class="ot-r-h"><em>{E(x["nom"])}</em></p><p class="ot-r-p">{c.R(x["texte"])}</p><p class="qc-lundi" data-qc-lundi>{E(o["lundi_court"])}</p></div></div>'
            f'<p class="ot-r-t">{E(o["corrige_t"])}</p><ol class="ot-recap qc-recap" data-recap></ol>'
            f'<p class="ot-r-t">{E(o["seances_t"])}</p>{c.seances(SEANCES, o.get("pourquoi"))}{c.bloc_app(o["app"])}</div>')


def widget(c):
    o = c.o
    art = f'<div class="qc-art"><p class="qc-sem" data-qc-semaine hidden></p>{silhouette(c.E(o["sil_alt"]))}</div>'
    pc = c.parcours(o['intro_t'], o['intro_p'], o['go'], {k: resultat(c, k) for k, _ in RANGS}, o.get('meta', ()))
    marque = 'data-ecran="intro">'
    pc = pc.replace(marque, marque + art, 1) if marque in pc else art + pc
    return f'<div class="qc">{pc}</div>'


def questions(c):
    """Les 48 questions, réponses mélangées une fois pour toutes (le script les remélange chaque semaine)."""
    out = []
    for qid, fam, ch in BANQUE:
        x = c.o['questions'][qid]
        opts = [{'t': x['ok'], 'ok': True}] + [{'t': f} for f in x['faux']]
        random.Random('qc-' + qid).shuffle(opts)
        out.append({'id': qid, 'slot': fam, 'ch': ch, 'q': x['q'], 'options': opts, 'expl': x['expl']})
    return out


def donnees(c):
    o = c.o
    return {'parcours': {'mode': 'quiz', 'questions': questions(c), 'tirage': {'n': 10, 'graine': 'semaine'},
                         'paliers': [{'max': m, 'cle': k, 'nom': o['rangs'][k]['nom']} for k, m in RANGS], 'partage': o['partage']},
            'quizchakras': {'familles': FAMILLES, 'epoque': EPOQUE, 'couleurs': COULEURS},
            't': {k: o[k] for k in ('valider', 'voir_resultat', 'revoir', 'semaine', 'lundi', 'ta_rep', 'bonne_rep', 'resultat_court') if k in o}}


def ld(c):
    """schema.org Quiz : les 48 questions de la banque et leurs réponses."""
    o = c.o
    return [{'@type': 'Quiz', 'name': c.d['h1'], 'inLanguage': c.lang, 'educationalLevel': o.get('niveau', ''),
             'about': {'@type': 'Thing', 'name': 'Chakra'}, 'numberOfQuestions': len(BANQUE),
             'hasPart': [{'@type': 'Question', 'eduQuestionType': 'Multiple choice', 'text': o['questions'][i]['q'],
                          'acceptedAnswer': {'@type': 'Answer', 'text': o['questions'][i]['ok']},
                          'suggestedAnswer': [{'@type': 'Answer', 'text': f} for f in o['questions'][i]['faux']]} for i, _, _ in BANQUE]}]
