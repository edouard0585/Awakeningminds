# -*- coding: utf-8 -*-
"""« Pour t'endormir » (18-12-2026, Edouard : « rajouter d'autres possibilités de méditation car tu en as mis que 3 […] met des
mondes car les visualisations sont bien pour s'endormir ») : bloc commun aux deux outils du sommeil (calcsommeil et sommeil).
Ce n'est pas un outil (absent de REG). Chaque outil l'affiche après sa carte, DANS sa section, la seule visible dans l'app :
apres(c) dans le module de l'outil (page_outil l'appelle). Textes : outil.dormir du JSON de l'outil, propres à chaque page :
  t, p           titre et phrase du bloc                    seances_t, mondes_t, mondes_p    titres des deux groupes
  sr             « sans réveil à la fin »                   plus ({n}), moins                le bouton de la liste
  prec, suiv     flèches de la rangée des mondes            seances, mondes                  {identifiant: pourquoi ce soir}
SEANCES et MONDES donnent l'ordre, le même dans les trois langues. Séance ou monde inconnu, ou sans phrase : la construction s'arrête.
Séances : vraiment faites pour dormir ou pour le soir (textes de l'app lus un par un). SANS_REVEIL : la voix s'arrête sans « ouvre
les yeux », dans les trois langues. Mondes : les huit plus doux ; écartés : l'aube et l'éveil (monastère), la course (loups),
l'exploration (ruines, grotte), l'énergie (cœur de la Terre, arbre), le froid (sanctuaire gelé), les questions (miroirs, bibliothèque).
assets/outils/pour-dormir.js : cinq séances visibles, le reste sur demande ; une séance déjà proposée par le bilan du test n'est
pas répétée ; dans l'app, les séances ouvertes d'abord, et les mondes seulement si l'app sait les ouvrir (__mdApp.mondes).
Adresse d'un monde : /fr/mondes/<page>.html#<identifiant> ; l'app ouvre le monde, le site sa page. Sans JavaScript, tout est visible."""
SANS_REVEIL = frozenset('corpsc03 reves02 reves01 lieux02 lieux04 lieux06 lieux07 ombre01'.split())
VIGNETTES = {'galaxy': 'train-galaxie', 'desertOasis': 'oasis-desert-nuit', 'zenGarden': 'jardin-zen', 'atlantis': 'atlantide-sous-marine',
             'mushroomForest': 'foret-des-reves', 'skyIsland': 'ile-flottante', 'cosmicTemple': 'temple-cosmique', 'antiqueTemple': 'temple-ancien'}
DOSSIER = '/assets/outils/pour-dormir/'
# Le calculateur : s'endormir, maintenant que l'heure est choisie. Le test : une phrase par sorte de soir. Les cinq premières sont visibles.
SEANCES = {'calcsommeil': 'corpsc03 reves02 appren01 lieux07 cons02 lieux02 tradi10 corps05 guides05 lieux04 visual07 corps01 reves01 visual04'.split(),
           'sommeil': ('appren05 reves02 ombre10 corpsc03 ombre01 corps04 lieux06 consci03 croiss03 appren01 lieux04 guides05 lieux02 cons02 '
                       'corps05 lieux07 visual04 reves01').split()}
MONDES = {'calcsommeil': 'galaxy zenGarden desertOasis atlantis mushroomForest skyIsland cosmicTemple antiqueTemple'.split(),
          'sommeil': 'zenGarden atlantis mushroomForest desertOasis galaxy skyIsland cosmicTemple antiqueTemple'.split()}
# « Tes séances sur ce thème » (bloc_seances, dans l'app) : la catégorie du sommeil et les séances de la liste
THEME = {k: ['calm'] + v for k, v in SEANCES.items()}
# Objet peint du bloc (assets/outils/icones, 144 px) et sa description
IMAGES = {'calcsommeil': ('q-lanterne-allumee', {'fr': 'Lanterne de métal allumée', 'en': 'Lit metal lantern', 'es': 'Farol de metal encendido'}),
          'sommeil': ('q-chat-endormi', {'fr': 'Chat endormi sur un coussin rouge', 'en': 'Cat asleep on a red cushion', 'es': 'Gato dormido sobre un cojín rojo'})}

CSS = """
/* 18-12 : « Pour t'endormir » (pour_dormir.py), après la carte des deux outils du sommeil */
.pd{scroll-margin-top:80px;margin:26px 0 0;padding:clamp(22px,3vw,34px) clamp(16px,3vw,34px) clamp(20px,2.6vw,30px);border-radius:30px;border:1px solid rgba(var(--acc-rgb),.3);
 color:var(--ink);font:15px/1.5 'Avenir Next','Segoe UI',system-ui,sans-serif;text-align:left;
 background:radial-gradient(1.2px 1.2px at 12% 9%,rgba(255,255,255,.6),transparent 60%),radial-gradient(1px 1px at 47% 5%,rgba(255,255,255,.45),transparent 60%),
 radial-gradient(1.3px 1.3px at 78% 12%,rgba(243,217,164,.6),transparent 60%),radial-gradient(1px 1px at 93% 30%,rgba(255,255,255,.4),transparent 60%),
 radial-gradient(70% 46% at 88% 0%,rgba(122,110,235,.24),rgba(10,10,24,0) 72%),linear-gradient(180deg,#13132e,#0a0a18)}
.pd [hidden]{display:none!important}
.pd .pd-tete{display:flex;align-items:center;gap:clamp(12px,2vw,20px);margin:0 0 20px}
.pd .pd-tete img{flex:none;width:72px;height:72px;margin:0;border:0;border-radius:0;background:none;object-fit:contain;filter:drop-shadow(0 4px 10px rgba(0,0,0,.5))}
.pd h2.pd-t{margin:0;padding:0;border:0;font:600 clamp(24px,3vw,32px)/1.14 'Cormorant Garamond',Georgia,serif;color:#fff7e8;text-wrap:balance}
.pd p.pd-p{margin:7px 0 0;max-width:80ch;font-size:15px;line-height:1.55;color:var(--muted);text-wrap:pretty}
.pd h3.pd-h{margin:0;padding:0;border:0;font:600 11.5px/1.4 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.pd .pd-l{grid-template-columns:repeat(auto-fill,minmax(min(100%,290px),1fr));margin:12px 0 0}
.pd .pd-l li,.pd .pd-m li{margin:0;padding:0;min-width:0}.pd li::before{display:none}
.pd .pd-sr{display:inline-flex;align-items:center;gap:5px;max-width:100%;margin-left:9px;font-style:normal;white-space:normal;color:#c9c4ff}
.pd .pd-sr::before{content:"";width:9px;height:9px;border-radius:50%;box-shadow:inset -3px -1px 0 0 #c9c4ff}
.js .pd-l:not(.tout)>li:nth-child(n+6):not(.pd-lp){display:none}
.pd-lp{display:flex}html:not(.js) .pd-lp{display:none}
.pd .pd-lp button{appearance:none;flex:1;min-height:64px;padding:10px 16px;border:1px dashed rgba(212,175,106,.5);border-radius:16px;background:rgba(212,175,106,.045);
 color:#f3e3bd;font:600 15px/1.3 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer;transition:border-color .15s,background .15s;-webkit-tap-highlight-color:transparent}
.pd .pd-lp button::after{content:"";display:inline-block;width:7px;height:7px;margin:0 0 3px 11px;border:solid currentColor;border-width:0 2px 2px 0;transform:rotate(45deg)}
.pd .tout .pd-lp button::after{margin-bottom:-2px;transform:rotate(-135deg)}
.pd .pd-lp button:hover{border-color:var(--gold);background:rgba(212,175,106,.1)}
.pd button:focus-visible,.pd a:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.pd .tout .pd-lp{grid-column:1/-1}.pd .tout .pd-lp button{min-height:48px}
.pd .pd-g{margin:28px 0 0;padding:24px 0 0;border-top:1px solid rgba(255,255,255,.09)}
.pd .pd-ht{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:36px}
.pd .pd-fl{display:none;gap:8px}
@media(hover:hover) and (pointer:fine){.js .pd .pd-fl{display:flex}}
.pd .pd-fl button{appearance:none;display:grid;place-items:center;width:36px;height:36px;padding:0;border:1px solid rgba(212,175,106,.5);border-radius:50%;background:none;color:#f3e3bd;cursor:pointer;transition:opacity .2s,border-color .15s}
.pd .pd-fl button::before{content:"";width:8px;height:8px;border:solid currentColor;border-width:0 2px 2px 0;transform:translateX(-1.5px) rotate(-45deg)}
.pd .pd-fl button[data-d="-1"]::before{transform:translateX(1.5px) rotate(135deg)}
.pd .pd-fl button:hover{border-color:var(--gold)}.pd .pd-fl button[disabled]{opacity:.3;cursor:default}
.pd .pd-m{display:grid;grid-auto-flow:column;grid-auto-columns:clamp(148px,43vw,184px);gap:14px;list-style:none;margin:16px calc(-1*clamp(16px,3vw,34px)) 0;padding:2px clamp(16px,3vw,34px) 8px;
 overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x proximity;scroll-padding:0 clamp(16px,3vw,34px);scrollbar-width:none;-webkit-overflow-scrolling:touch}
.pd .pd-m::-webkit-scrollbar{display:none}
.pd .pd-m li{scroll-snap-align:start}
.pd .pd-m a{display:block;border-radius:18px;text-decoration:none;color:inherit}
.pd .pd-m img{display:block;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;margin:0;box-sizing:border-box;border:1px solid rgba(243,217,164,.28);border-radius:18px;box-shadow:0 18px 34px -20px #000;transition:border-color .2s,filter .2s}
.pd .pd-m a:hover img{border-color:rgba(243,217,164,.75);filter:brightness(1.08)}
.pd .pd-m b{display:block;margin:11px 2px 0;font:600 18.5px/1.18 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.pd .pd-m em{display:block;margin:3px 2px 0;font:normal 12.5px/1.35 'Avenir Next',sans-serif;color:var(--accc);font-variant-numeric:tabular-nums}
.pd .pd-m a>span{display:block;margin:4px 2px 0;font-size:13.5px;line-height:1.45;color:var(--muted)}
/* pendant les questions du test, le bloc attend : il revient avec le bilan */
.ot-card:has(.ot-pc-q:not([hidden]))~.pd{display:none}
@media(prefers-reduced-motion:reduce){.pd *{transition:none!important}}
"""


def _monde(c, k):
    w, p = c.cat['worlds'].get(k), c.P[c.lang].get('worlds', {}).get(k)
    if not w or not p: raise ValueError(f'{c.cle} ({c.lang}) : monde {k} absent du catalogue')
    cle = f'assets/worlds/{k}.jpg'; m = (c.ap.MEDIAS.get(cle) or {}).get(c.lang) or {}
    if not m.get('alt'): raise ValueError(f'{c.cle} ({c.lang}) : monde {k} sans texte alternatif')
    return {'id': k, 'titre': w['name'][c.lang], 'min': w['minutes'][c.lang], 'h': c.ap.u(c.lang, 'world', p['slug']) + '#' + k, 'alt': m['alt'], 'title': m.get('title') or w['name'][c.lang]}


def _listes(c):
    o = c.o['dormir']; A, B = SEANCES[c.cle], MONDES[c.cle]
    if sorted(A) != sorted(o['seances']) or sorted(B) != sorted(o['mondes']): raise ValueError(f'{c.cle} ({c.lang}) : outil.dormir, séances ou mondes différents de la liste')
    S = [(c.seance(k), o['seances'][k]) for k in A]
    if not all(x and q for x, q in S): raise ValueError(f'{c.cle} ({c.lang}) : outil.dormir, séance absente du catalogue ou sans phrase')
    return S, [(_monde(c, k), o['mondes'][k]) for k in B]


def html(c, fin=''):
    """Le bloc entier. fin : HTML posé en bas (l'encadré de l'app, caché dans l'app)."""
    E, o = c.E, c.o['dormir']; S, M = _listes(c); mn = E(c.cm['min'])
    li = ''.join(f'<li data-id="{E(x["id"])}"><a href="{x["h"]}">{x["icone"] or "<span></span>"}<span><b>{E(x["titre"])}</b><em>{x["min"]} {mn}'
                 + (f'<i class="pd-sr">{E(o["sr"])}</i>' if x['id'] in SANS_REVEIL else '') + f'</em><span>{E(q)}</span></span></a></li>' for x, q in S)
    mo = ''.join(f'<li data-monde="{E(x["id"])}"><a href="{x["h"]}"><img src="{DOSSIER}{VIGNETTES[x["id"]]}-368.webp" width="184" height="230" alt="{E(x["alt"])}" title="{E(x["title"])}" loading="lazy" decoding="async">'
                 f'<b>{E(x["titre"])}</b><em>{x["min"]} {mn}</em><span>{E(q)}</span></a></li>' for x, q in M)
    im, alt = IMAGES[c.cle]
    return (f'<div class="pd" id="pour-dormir"><div class="pd-tete"><img src="/assets/outils/icones/{im}.webp" width="72" height="72" alt="{E(alt[c.lang])}" title="{E(alt[c.lang])}" loading="lazy" decoding="async">'
            f'<div><h2 class="pd-t">{E(o["t"])}</h2><p class="pd-p">{E(o["p"])}</p></div></div>'
            f'<h3 class="pd-h">{E(o["seances_t"])}</h3><ul class="ot-med pd-l" data-plus="{E(o["plus"])}" data-moins="{E(o["moins"])}">{li}'
            f'<li class="pd-lp"><button type="button" aria-expanded="false">{E(o["plus"].replace("{n}", str(len(S) - 5)))}</button></li></ul>'
            f'<div class="pd-g"><div class="pd-ht"><h3 class="pd-h">{E(o["mondes_t"])}</h3><span class="pd-fl"><button type="button" data-d="-1" aria-label="{E(o["prec"])}" disabled></button>'
            f'<button type="button" data-d="1" aria-label="{E(o["suiv"])}"></button></span></div><p class="pd-p">{E(o["mondes_p"])}</p><ul class="pd-m">{mo}</ul></div>{fin}</div>')


def ld(c, base='https://meditadream.com'):
    """Données structurées : la liste visible du bloc (séances puis mondes)."""
    S, M = _listes(c); xs = [x for x, _ in S + M]
    return {'@type': 'ItemList', 'name': c.o['dormir']['t'], 'numberOfItems': len(xs),
            'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': x['titre'], 'url': base + x['h']} for i, x in enumerate(xs)]}
