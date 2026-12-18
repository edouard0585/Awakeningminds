# -*- coding: utf-8 -*-
"""Méditations de fin de quiz (12-12-2026, demande d'Edouard : « que en fin de différents quiz des méditations en lien avec
le thème des quiz et les réponses données soient proposées »). Module commun aux six quiz (test, types, stress, sommeil,
symboles, quizchakras) ; ce n'est pas un outil (absent de REG), outils.ui() ne le charge jamais seul.

Chaque quiz déclare, une seule fois pour les trois langues :
  REGLES = [(condition, [(id, clé), ...]), ...]   de la plus importante à la moins importante. La condition a la syntaxe
           des data-si du moteur (o:, v:, tag:, axe:, p:, rang:, score, pc, et « cle:X » = le résultat est X). Chaque séance
           porte la clé de SA phrase « pourquoi » dans outil.medis du JSON : une phrase qui reprend la réponse donnée.
  BASES  = {clé de résultat: [(id, clé), ...]}   séances du thème quand les règles en donnent moins de trois.
  Une séance peut porter sa propre condition en troisième : (id, clé, '!o:respiration=2'), et 1 en quatrième pour une séance
  de sommeil (on s'endort avec elle : elle peut passer devant, quel que soit le temps choisi) : (id, clé, '', 1).
  18-12 : écriture courte, regles([(condition, 'clé', 'corps01=souffle_court corps04 chi02 corpsc03=dormir+'), ...]) : après « = »,
  la phrase écrite pour cette séance ; sans « = », une phrase composée : la réponse de la personne (le début de la phrase
  « clé », avant les deux-points) et ce que fait la séance (seances_quiz_textes.FAIT) ; « + » à la fin = séance de sommeil.
  Le temps choisi compte : config(..., minutes=(question, PLAGES)), PLAGES = [(5, 0, 7), (10, 5, 14), (20, 14, 24), (30, 22, 999)]
  (minutes visées, au moins, au plus) : trois séances au moins dans ce temps, dont la première ; hors de ce temps, la phrase le dit.
assets/outils/parcours.js choisit trois à cinq séances (règles vraies d'abord, temps et expérience de la personne, jamais
de séance avancée pour qui débute ; dans l'app : séances ouvertes d'abord, celles pas encore écoutées avant les autres,
« Déjà écoutée le 3 décembre »). Les séances sont écrites une fois dans la page (<template data-medis-l>), chacune avec sa
durée, son niveau, sa catégorie et son lien vers sa fiche (/fr/meditations/<slug>.html#<id> : l'app ouvre la fiche).
Une phrase ou une séance qui manque arrête la construction (ValueError) : rien ne part à moitié écrit.
Dans une phrase, « {r:pensees} » devient la réponse donnée à la question « pensees » (« Tes pensées ont {r:pensees} tourné en
boucle » → « ont très souvent tourné… ») : remplacé par parcours.js au moment du résultat.

Le bilan qui va avec (mêmes données, même syntaxe) :
  LIENS   = [(condition, clé), ...]   « Ce que tes réponses disent ensemble » : des phrases qui relient deux réponses
            (outil.liens_rep du JSON), les plus importantes d'abord, deux affichées au plus. Sans croisement vrai, rien.
  PREMIER = [(condition, clé), ...]   « Ton premier pas » : une phrase concrète (outil.premiers_pas) selon le moment ou la
            réponse la plus parlante, avec {m}, remplacé dans la page par le lien de la première séance proposée ; avec un
            troisième élément, (condition, clé, 'dormir,lit'), par la première séance proposée pour l'une de ces raisons."""

import re
from seances_quiz_textes import FAIT, HORS

NIV = {'beginner': 0, 'intermediate': 1, 'advanced': 2}
# Séances ouvertes dès le premier jour dans l'app (src/lib/unlockPolicy.ts : la moitié la plus simple de chaque catégorie,
# rangée par niveau puis durée française figée, src/data/dureesPaliers.json ; relevé du 12-12-2026). Sur le site, ces
# séances passent un peu devant : une personne qui installe l'app peut les écouter tout de suite. Dans l'app, la vraie liste
# (__mdApp.ouvertes, pont v2) remplace ce relevé.
OUVERTES_DEPART = frozenset('''
3emeoe02 3emeoe03 3emeoe04 4minut01 4minut03 4minut05 4minut06 4minut09 4minut10 appren02 appren04 appren06 appren08
astr04 astr05 astr06 astr07 astr08 buddhi03 buddhi04 buddhi06 buddhi07 chi01 chi02 cons02 cons06 consci04 consci05 corps01
corps02 corps03 corps04 corps05 corps07 corpsc03 cosmiq01 croiss03 croiss06 croiss08 croiss09 guides01 guides04 guides05
learnFirstSilence lieux02 lieux04 lieux05 lieux06 microd01 microd03 microd04 miniav01 miniav02 ombre01 ombre07 ombre08
ombre09 ombre10 savoir01 savoir02 shaman02 shaman03 tradi02 tradi03 tradi04 tradi05 tradi08 trance04 trance05 trance06
trance07 visual02 visual03 visual04'''.split())


def _niveau(c, mid):
    for x in c.cat['categories'].values():
        for m in x['meds']:
            if m['id'] == mid: return NIV.get(m.get('level'), 1)
    return 1


# Temps choisi → minutes visées, au moins, au plus (règle du 18-12) : « 5 minutes », « 10 minutes », « 20 minutes », « 30 minutes ou plus »
PLAGES = [(5, 0, 7), (10, 5, 14), (20, 14, 24), (30, 22, 999)]


# Au lit pour mieux dormir : seulement ces séances, calmes et sans bouger (ni debout, ni en marche, ni de celles qui réveillent l'esprit).
CALMES = frozenset('''
4minut01 4minut02 4minut03 4minut05 4minut08 appren01 appren02 appren05 appren08 chakra01 chakra02 chi02 cons02 cons06 consci03 consci06
corps01 corps02 corps04 corps05 corpsc03 croiss03 croiss04 guides01 guides03 guides05 learnFirstSilence lieux01 lieux02 lieux03 lieux04
lieux06 lieux07 miniav01 ombre01 reves02 shaman03 tradi07 tradi10 visual04 visual06 visual07'''.split())


def suite(cle, xs):
    """'corps01=souffle_court corps04 corpsc03=dormir+ chi04~' → [(id, clé, si, marque)] ; sans « = », clé « @cle » (phrase composée) ;
    « + » : séance de sommeil ; « ~ » : au lit pour dormir, elle reste possible, une seule, en dernier, « dans la journée »."""
    out = []
    for t in xs.split():
        m, t = {'+': 1, '~': 2}.get(t[-1], 0), t.rstrip('+~')
        mid, _, k = t.partition('=')
        out.append((mid, k or '@' + cle) + (('', m) if m else ()))
    return out


def regles(liste):
    """[(condition, clé, 'séances…') ou (condition, [(id, clé, …)])] → [(condition, [(id, clé, …)], écriture courte)]."""
    return [(x[0], suite(x[1], x[2]), (x[1], ' '.join(x[2].split()))) if len(x) == 3 else (x[0], list(x[1]), None) for x in liste]


def bases(table):
    """{résultat: (clé, 'séances…')} → {résultat: [(id, clé, …)]}. Toutes ces séances sont dans le style du titre : l'une d'elles ouvre
    la liste, ou la suit. Aucune séance de secours ici."""
    return Bases({k: suite(*x) if isinstance(x, tuple) else list(x) for k, x in table.items()}, {k: (x[0], ' '.join(x[1].split())) for k, x in table.items() if isinstance(x, tuple)})


class Bases(dict):
    """Les séances de chaque résultat, avec leur écriture courte pour la page."""
    def __init__(self, table, courtes=None):
        super().__init__(table); self.courtes = courtes or {}


def ids(regles, bases):
    """Toutes les séances citées, dans l'ordre de première apparition (règles puis bases)."""
    out = []
    for x in [x for rg in regles for x in rg[1]] + [x for xs in bases.values() for x in xs]:
        if x[0] not in out: out.append(x[0])
    return out


def liste_html(c, regles, bases):
    """<template data-medis-l> : chaque séance une fois, au dessin des séances du cadre (.ot-med), avec durée (data-min),
    niveau (data-niv : 0 débutant, 1 intermédiaire, 2 avancé) et data-o0 si elle est ouverte dès le premier jour.
    La phrase « pourquoi » (data-medis-pq) et « Déjà écoutée » (data-medis-vu) sont remplies par parcours.js."""
    E, out = c.E, ''
    for mid in ids(regles, bases):
        x = c.seance(mid)
        if not x: raise ValueError(f'{c.cle} : séance {mid} absente du catalogue en {c.lang}')
        out += (f'<li data-id="{E(mid)}" data-min="{x["min"]}" data-niv="{_niveau(c, mid)}"' + (' data-o0' if mid in OUVERTES_DEPART else '')
                + f'><a href="{x["h"]}">{x["icone"] or "<span></span>"}<span><b>{E(x["titre"])}</b>'
                f'<em>{x["min"]} {E(c.cm["min"])} · {E(x["niveau"])} · {E(x["cat"])}</em>'
                '<span class="ot-pc-pq" data-medis-pq></span><span class="ot-pc-vu" data-medis-vu hidden></span></span></a></li>')
    return f'<template data-medis-l>{out}</template>'


def bloc_html(c, titre, texte=''):
    """Le repère d'un modèle de résultat : titre doré, une ligne facultative (data-medis-p : un module peut la réécrire),
    la liste remplie par parcours.js."""
    E = c.E
    return (f'<div class="ot-pc-md" data-medis><p class="ot-r-t">{E(titre)}</p>'
            + (f'<p class="ot-pc-md-p" data-medis-p>{E(texte)}</p>' if texte else '<p class="ot-pc-md-p" data-medis-p hidden></p>')
            + '<ul class="ot-med"></ul></div>')


def reponse(T, cle):
    """La réponse de la personne : le début de la phrase « clé », avant les deux-points (toute la phrase sans deux-points)."""
    return re.split(r'\s*:\s', T.get(cle) or '', maxsplit=1)[0]


def config(c, regles, bases, niv=None, minutes=None, cle_textes='medis', vise=None, exclus=None, mix=None, nomme=False):
    """cfg.medis pour donnees(c)['parcours'] : règles, bases, phrases de la langue de la page ; niv = (id de question,
    [expérience de chaque option]) ; minutes = (id de question, PLAGES) ; exclus = [(condition, 'id id …')], une réponse écarte
    des séances ; sans question de temps : vise = {résultat: minutes visées} et mix = [(minutes au moins, au plus), …], une
    séance au moins dans chaque plage ; nomme : la séance du titre garde sa phrase des bases (« Ton symbole est le lotus : … »). Vérifie que chaque séance existe dans la langue et que chaque clé a sa phrase."""
    T = c.o.get(cle_textes) or {}
    tous = [x for rg in regles for x in rg[1]] + [x for xs in bases.values() for x in xs]
    cles, comp = {x[1] for x in tous if x[1][:1] != '@'}, {x[1][1:] for x in tous if x[1][:1] == '@'}
    manque = sorted(k for k in cles if not T.get(k)) + sorted('@' + k for k in comp if not reponse(T, k))
    manque += sorted({x[0] for x in tous if x[1][:1] == '@' and x[0] not in FAIT[c.lang]})
    if manque: raise ValueError(f'{c.cle} ({c.lang}) : phrase « pourquoi » absente de outil.{cle_textes} : {", ".join(manque)}')
    for mid in ids(regles, bases):
        if not c.seance(mid): raise ValueError(f'{c.cle} : séance {mid} absente du catalogue en {c.lang}')
    court = lambda x: list(x[:2]) if not any(x[2:]) else list(x)   # sans condition ni sommeil : deux éléments
    cb = getattr(bases, 'courtes', {})
    cfg = {'r': [[rg[0], *rg[2]] if len(rg) > 2 and rg[2] else [rg[0], [court(x) for x in rg[1]]] for rg in regles],   # écriture courte : lue par parcours.js
           'b': {r: list(cb[r]) if r in cb else [court(x) for x in xs] for r, xs in bases.items()},
           't': {k: T[k] for k in sorted(cles)}}
    if comp:
        cfg['a'] = {k: reponse(T, k) for k in sorted(comp)}
        cfg['s'] = {m: c.ty(FAIT[c.lang][m]) for m in sorted({x[0] for x in tous if x[1][:1] == '@'})}
        cfg['j'] = '\u00a0: ' if c.lang == 'fr' else ': '
    if niv: cfg['niv'] = {'q': niv[0], 'v': list(niv[1])}
    if minutes:
        cfg['min'] = {'q': minutes[0], 'v': [x[0] for x in minutes[1]], 'p': [list(x[1:]) or None for x in minutes[1]]}   # (0,) : cette réponse ne dit rien du temps
        cfg['h'] = {k: c.ty(x) for k, x in HORS[c.lang].items()}
    if exclus:   # '@lit' : au lit pour mieux dormir, tout ce qui n'est pas calme
        agite = ' '.join(m for m in ids(regles, bases) if m not in CALMES)
        cfg['x'] = [[si, agite, 1] if x == '@lit' else [si, ' '.join(x.split())] for si, x in exclus]
    if vise or any(len(x) > 3 and x[3] == 2 for x in tous): cfg.setdefault('h', {k: c.ty(x) for k, x in HORS[c.lang].items()})
    if vise: cfg['vise'] = dict(vise)   # quiz sans question de temps : minutes visées selon le résultat
    if mix: cfg['mix'] = [list(x) for x in mix]
    if nomme: cfg['nomme'] = 1
    return cfg


def _phrases(c, liste, cle_textes):
    T = c.o.get(cle_textes) or {}
    manque = sorted(x[1] for x in liste if not T.get(x[1]))
    if manque: raise ValueError(f'{c.cle} ({c.lang}) : phrase absente de outil.{cle_textes} : {", ".join(manque)}')
    return T


def _rep(h):
    return re.sub(r'\{r:([\w-]+)\}', r'<span data-rep="\1"></span>', h)


def liens_html(c, liens, titre, n=2, cle_textes='liens_rep', f=None, une=False):
    """« Ce que tes réponses disent ensemble » : n croisements au plus, dans l'ordre de LIENS ; le bloc disparaît sans
    croisement vrai (data-si-bloc du moteur). Les réponses en cause sont dans la phrase : pas de pastille en plus.
    f(texte) : remplacements propres à l'outil ({m:id}, {u:outil}) avant la mise en forme. une : deux phrases ne s'appuient
    jamais sur la même question (data-garde-une)."""
    if not liens: return ''
    T = _phrases(c, liens, cle_textes)
    lis = ''.join(f'<li data-si="{c.E(si)}">{_rep(c.R(f(T[k]) if f else T[k]))}</li>' for si, k in liens)
    h = f'<p class="ot-r-t">{c.E(titre)}</p>' if titre else ''   # sans titre : posé dans une carte du quiz qui en a déjà un
    return f'<div class="ot-pc-lr" data-si-bloc>{h}<ul class="ot-r-l" data-garde="{n}"{" data-garde-une" if une else ""}>{lis}</ul></div>'


def bloc_commun(nom, html):
    """Un bloc commun à tous les résultats, écrit une seule fois dans la page ; dans un résultat : <div data-bloc-ici="nom"></div>."""
    return f'<template data-bloc="{nom}">{html}</template>' if html else ''


def premier_html(c, premiers, titre, cle_textes='premiers_pas', f=None):
    """« Ton premier pas » : la première phrase vraie de PREMIERS ; {m} devient le lien vers la première séance
    proposée (parcours.js, data-medis-lien), remis à jour avec les séances de l'app."""
    if not premiers: return ''
    T = _phrases(c, premiers, cle_textes)
    lis = ''
    for si, k, *cles in premiers:
        a = '<a data-medis-lien' + (f' data-medis-cles="{c.E(cles[0])}"' if cles else '') + '></a>'
        lis += f'<p data-si="{c.E(si)}">' + c.R(f(T[k]) if f else T[k]).replace('{m}', a) + '</p>'
    return (f'<div class="ot-pc-pas" data-medis-un data-si-bloc><p class="ot-r-t">{c.E(titre)}</p>'
            f'<div data-garde="1">{lis}</div></div>')
