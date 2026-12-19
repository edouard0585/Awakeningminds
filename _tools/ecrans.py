# -*- coding: utf-8 -*-
"""19-12 (Edouard : « Rajoute tous les screenshot des nouveaux outils et dashboard, dragon, ... de l'application sur le site pour que
tout soit bien présenté ! », puis « met uniquement ce qui sont utile et arrange toi pour que cela ne soit pas coupe en plein milieu
d'un design/image car cela doit etre joli ») — les écrans de l'application, une seule source pour tout le site.

Six familles de QUATRE écrans entiers, les mêmes sur l'accueil et sur la page « L'application en images ». Les autres pages n'en
montrent qu'un (deux au plus). Les images et leurs textes viennent de assets/shots/manifest.json (fait par scripts/site/faire_ecrans.py,
hors du dépôt) : {langue: [{id, th, bt, f, titre, cap, alt, w, h}]}. « th » = famille (« - » : hors galerie), « bt » = écran de la
prochaine mise à jour. {meds}, {cats} et {worlds} deviennent les chiffres du catalogue.

  accueil(lang)          la section « en images » de l'accueil : familles en pastilles, quatre téléphones à la fois
  galerie(lang, th)      les quatre écrans d'une famille (page « L'application en images », page des outils)
  menu(lang)             les pastilles qui mènent aux familles de cette page
  bloc(lang, ids)        un écran à droite du texte, ou deux sous le texte (pages des thèmes, des guides et des outils)

LE JOUR DE LA SORTIE de la version qui contient les outils et les défis : SORTIE = True, puis reconstruire le site. La mention
« Prochaine mise à jour » et les phrases marquées [[avant]] disparaissent partout. Stdlib seule (actions GitHub)."""
import html, json, os, re

T = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(T)
SORTIE = False

THEMES = ('essentiel', 'outils', 'defis', 'dragon', 'meditations', 'journaux')
# famille : (icône, description en fr, en, es)
ICONE = {
    'essentiel': ('q-boussole', dict(fr='Boussole dorée avec une fleur de lotus', en='Golden compass with a lotus flower', es='Brújula dorada con una flor de loto')),
    'outils': ('q-bol-chantant', dict(fr='Bol chantant tibétain sur son coussin', en='Tibetan singing bowl on its cushion', es='Cuenco tibetano sobre su cojín')),
    'defis': ('q-pousse-sur-rocher', dict(fr='Jeune pousse qui sort d’un rocher', en='Young sprout growing out of a rock', es='Brote joven que sale de una roca')),
    'dragon': ('q-jeune-dragon', dict(fr='Jeune dragon vert assis', en='Young green dragon sitting', es='Dragón joven verde sentado')),
    'meditations': ('q-meditant', dict(fr='Homme assis en méditation', en='Man sitting in meditation', es='Hombre sentado en meditación')),
    'journaux': ('q-livre-et-plume', dict(fr='Carnet ouvert et sa plume', en='Open notebook with a quill', es='Cuaderno abierto con su pluma')),
}
MOTS = {
    'fr': dict(bientot='Prochaine mise à jour', familles='Familles d’écrans', tout='Visiter toute l’application en images',
               th=dict(essentiel='L’essentiel', outils='Outils', defis='Défis', dragon='Dragon', meditations='Méditations', journaux='Journaux')),
    'en': dict(bientot='Coming in the next update', familles='Screen families', tout='Take the full tour in screenshots',
               th=dict(essentiel='Essentials', outils='Tools', defis='Challenges', dragon='Dragon', meditations='Meditations', journaux='Journals')),
    'es': dict(bientot='Próxima actualización', familles='Grupos de pantallas', tout='Ver toda la app en imágenes',
               th=dict(essentiel='Lo esencial', outils='Herramientas', defis='Retos', dragon='Dragón', meditations='Meditaciones', journaux='Diarios')),
}
# Écran des pages d'outils (bloc « Dans l'app »). Les outils qui n'existent que sur le site montrent ce qui leur ressemble dans l'app.
OUTILS = {
    'respiration': ['respiration'], 'sphere': ['respiration'], 'minuteur': ['minuteur'], 'chrono': ['minuteur'], 'sons': ['sons'],
    'calcsommeil': ['coucher'], 'sommeil': ['testsommeil'], 'bodyscan': ['bodyscan'], 'jacobson': ['relaxation'], 'humeur': ['meteo'],
    'stress': ['stress'], 'mandala': ['mandala'], 'defi7': ['defi7'], 'defi14': ['defi14'], 'defi21': ['defi21'], 'defis': ['defi30'],
    'test': ['oracle'], 'types': ['bibliotheque'], 'programme': ['progression'], 'quizchakras': ['troisiemeoeil'], 'symboles': ['mandala'],
}
# Écran des pages guides (piliers.py, bloc « app »)
PILIERS = {'mondes': ['mondes'], 'astral': ['astral'], 'chakras': ['troisiemeoeil'], 'qigong': ['qigong'], 'reve': ['revelucide'],
           'transe': ['transe'], 'visualisation': ['visualisation'], 'emotions': ['meteo']}

E = lambda s: html.escape(str(s), quote=True)
_C = {}


def _manifeste():
    if 'man' not in _C:
        try: _C['man'] = json.load(open(os.path.join(ROOT, 'assets', 'shots', 'manifest.json'), encoding='utf-8'))
        except Exception: _C['man'] = {}
    return _C['man']


def _nombres():
    if 'nb' not in _C:
        import app_pages
        cat, _ = app_pages.load()
        c = cat['categories']
        _C['nb'] = {'meds': sum(len(x['meds']) for x in c.values()), 'cats': len(c), 'worlds': len(cat['worlds'])}
    return _C['nb']


def tous(lang):
    """Les écrans d'une langue, chiffres du catalogue posés, dans l'ordre du manifeste."""
    k = 'tous-' + lang
    if k not in _C:
        n = _nombres(); out = []
        for x in _manifeste().get(lang, []):
            if 'id' not in x: continue
            y = dict(x)
            for c in ('titre', 'cap', 'alt'):
                for m, v in n.items(): y[c] = y[c].replace('{' + m + '}', str(v))
            out.append(y)
        _C[k] = out
    return _C[k]


def un(lang, i):
    return next((x for x in tous(lang) if x['id'] == i), None)


def famille(lang, th):
    return [x for x in tous(lang) if x['th'] == th]


def texte(o):
    """Phrases d'avant la sortie ([[avant]] en tête) : montrées sans leur marque, retirées une fois SORTIE = True."""
    if isinstance(o, str): return o.replace('[[avant]]', '').strip()
    if isinstance(o, (list, tuple)):
        garde = [x for x in o if not (SORTIE and ((isinstance(x, str) and x.startswith('[[avant]]'))
                                                  or (isinstance(x, (list, tuple)) and x and isinstance(x[0], str) and x[0].startswith('[[avant]]'))))]
        return [texte(x) for x in garde]
    if isinstance(o, dict): return {k: texte(v) for k, v in o.items()}
    return o


def figure(x, lang, base='/', cls='ec-f', tailles='(max-width:600px) 44vw, 250px', cache=False):
    petit, grand = f'{base}assets/o/shots/{x["f"]}', f'{base}assets/shots/{x["f"]}'
    bt = f'<em class="ec-bt">{E(MOTS[lang]["bientot"])}</em>' if x['bt'] and not SORTIE else ''
    return (f'<figure class="{cls}" data-th="{x["th"]}"{" hidden" if cache else ""}><button type="button" class="ec-t" data-g="{grand}" aria-haspopup="dialog">'
            f'<img src="{petit}" srcset="{petit} 460w, {grand} 640w" sizes="{tailles}" alt="{E(x["alt"])}" title="{E(x["titre"])}" width="460" height="1000" loading="lazy" decoding="async">'
            f'</button><figcaption><b>{E(x["titre"])}</b><span>{E(x["cap"])}</span>{bt}</figcaption></figure>')


def _pastille(lang, th, base):
    f, alt = ICONE[th]; nom = E(MOTS[lang]["th"][th])
    return (f'<img src="{base}assets/outils/icones/{f}.webp" alt="{E(alt[lang])}" title="{nom}" width="34" height="34" loading="lazy" decoding="async" aria-hidden="true" data-nosm>'
            f'{nom}')


def menu(lang, base='/'):
    return (f'<nav class="ec-ch" aria-label="{E(MOTS[lang]["familles"])}">' + ''.join(f'<a href="#{th}">{_pastille(lang, th, base)}</a>' for th in THEMES)
            + '</nav>')


def galerie(lang, th, base='/'):
    return '<div class="ec-g">' + ''.join(figure(x, lang, base) for x in famille(lang, th)) + '</div>'


def adresse(lang):
    """Adresse de la page « L'application en images », ou None."""
    try: return f'/{lang}/{json.load(open(os.path.join(T, f"themes_{lang}.json"), encoding="utf-8"))["ecrans"]["slug"]}.html'
    except Exception: return None


def accueil(lang, base='../'):
    """(pastilles, figures, lien) de l'accueil : la première famille est montrée, les pastilles amènent les autres (ecrans.js)."""
    m = MOTS[lang]
    ch = (f'<div class="ec-ch" role="group" aria-label="{E(m["familles"])}">' + ''.join(
        f'<button type="button" data-th="{th}" aria-pressed="{"true" if i == 0 else "false"}"{" class=on" if i == 0 else ""}>{_pastille(lang, th, base)}</button>'
        for i, th in enumerate(THEMES)) + '</div>')
    figs = ''.join(figure(x, lang, base, cache=i > 0) for i, th in enumerate(THEMES) for x in famille(lang, th))
    return ch, figs, _lien(lang, 'ec-plus')


def _lien(lang, cls, ancre=''):
    a = adresse(lang)
    return f'<p class="{cls}"><a href="{a}{ancre}">{E(MOTS[lang]["tout"])} →</a></p>' if a else ''


def bloc(lang, ids, base='/'):
    """Un écran : à droite du texte. Deux : sous le texte, puis le lien vers la page « L'application en images »."""
    xs = [x for x in (un(lang, i) for i in (ids or [])) if x]
    if not xs: return ''
    if len(xs) == 1: return figure(xs[0], lang, base, cls='ec-f ec-1', tailles='210px')
    return ('<div class="ec-g ec-2">' + ''.join(figure(x, lang, base, tailles='(max-width:600px) 44vw, 220px') for x in xs) + '</div>'
            + _lien(lang, 'ec-plus', '#' + xs[0]['th'] if xs[0]['th'] in THEMES else ''))


def captures_ld(lang, ids=('accueil', 'bibliotheque', 'oracle', 'mondes', 'dragon', 'journaux')):
    """Noms de fichiers des captures citées dans les données structurées de l'application (jamais un écran à venir)."""
    xs = [un(lang, i) for i in ids]
    return [x['f'] for x in xs if x and (SORTIE or not x['bt'])]


def version():
    import hashlib
    try: return hashlib.sha1(open(os.path.join(ROOT, 'assets', 'ecrans', 'ecrans.js'), 'rb').read()).hexdigest()[:8]
    except Exception: return '1'


def script(base='/'):
    return f'<script src="{base}assets/ecrans/ecrans.js?v={version()}" defer></script>'


def complete(h, base='/'):
    """Pose la CSS et le script sur une page qui montre des écrans (rien sur les autres)."""
    if 'class="ec-' not in h or 'assets/ecrans/ecrans.js' in h: return h
    return h.replace('</style>', CSS + '</style>', 1).replace('</body>', script(base) + '</body>', 1)


CSS = """
.ec-f{margin:0;min-width:0}.ec-t{display:block;width:100%;box-sizing:border-box;margin:0;padding:2.9%;border-radius:14.6%/6.8%;border:1px solid rgba(212,175,106,.38);background:linear-gradient(160deg,#2c2843,#0e0c1c 62%);box-shadow:0 18px 44px rgba(0,0,0,.45),inset 0 0 0 1px rgba(255,255,255,.04);cursor:zoom-in;appearance:none;-webkit-appearance:none}
.ec-t:hover{border-color:rgba(212,175,106,.85)}.ec-t:focus-visible{outline:2px solid var(--gold,#d4af6a);outline-offset:3px}
.ec-f .ec-t img{width:100%;height:auto;aspect-ratio:460/1000;display:block;margin:0;border:0;border-radius:12.4%/5.7%;background:#0e0c1c;box-shadow:none;max-width:none}
.ec-f figcaption{margin:13px 0 0;padding:0 4px;line-height:1.45;text-align:left}.ec-f figcaption b{display:block;color:#fff7e8;font-size:16px;font-weight:600;line-height:1.3}
.ec-f figcaption span{display:block;font-size:14px;color:var(--muted,#b9b1c9);margin-top:4px}
.ec-bt{display:inline-block;font-style:normal;font-size:12px;line-height:1.3;color:var(--gold,#d4af6a);border:1px solid rgba(212,175,106,.42);border-radius:99px;padding:3px 10px;margin-top:8px}
.ec-ch{display:flex;gap:10px;overflow-x:auto;padding:4px 2px 12px;margin:18px 0 0;scrollbar-width:none;-webkit-overflow-scrolling:touch}.ec-ch::-webkit-scrollbar{display:none}
.ec-ch a,.ec-ch button{flex:0 0 auto;display:inline-flex;align-items:center;gap:9px;min-height:46px;padding:4px 17px 4px 7px;border-radius:99px;border:1px solid rgba(212,175,106,.3);background:rgba(255,255,255,.03);color:#efe6d6;font:inherit;font-size:15px;line-height:1.2;white-space:nowrap;text-decoration:none;cursor:pointer}
.ec-ch a:hover,.ec-ch button:hover{border-color:rgba(212,175,106,.75)}.ec-ch .on{background:rgba(212,175,106,.17);border-color:var(--gold,#d4af6a);color:#fff7e8}
.ec-ch img{width:34px;height:34px;margin:0;border:0;border-radius:0;box-shadow:none;background:none;object-fit:contain}
.ap-theme .ec-ch{gap:7px}.ap-theme .ec-ch a{padding-right:13px}
@media(max-width:900px){.ec-ch,.ap-theme .ec-ch{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;overflow:visible;padding:4px 0 8px}.ec-ch a,.ec-ch button,.ap-theme .ec-ch a{flex-direction:column;justify-content:center;gap:5px;padding:10px 4px 9px;border-radius:18px;font-size:13.5px;text-align:center}.ec-ch img{width:38px;height:38px}}
@media(max-width:600px){.ec-ch,.ap-theme .ec-ch{grid-template-columns:repeat(3,minmax(0,1fr))}}
.ec-plus{margin:22px 0 0;text-align:center}.ec-plus a{display:inline-block;padding:11px 24px;border-radius:99px;border:1px solid rgba(212,175,106,.55);color:var(--gold,#d4af6a);text-decoration:none}.ec-plus a:hover{background:var(--gold,#d4af6a);color:#0A0A14}
.ap-theme h2[id]{scroll-margin-top:84px}
.ec-g{display:grid;grid-template-columns:repeat(4,minmax(0,250px));justify-content:space-between;gap:30px 24px;margin:24px 0 8px;clear:both}.ec-g .ec-f[hidden]{display:none}
.ap-theme .ec-g,.ot-corps .ec-g{width:min(1072px,calc(100vw - 48px));margin:24px 0 36px 50%;transform:translateX(-50%)}
.ec-g.ec-2,.ap-theme .ec-g.ec-2{grid-template-columns:repeat(2,minmax(0,220px));justify-content:center;gap:30px 34px;width:auto;margin:20px 0 10px;transform:none}
@media(max-width:820px){.ec-g{grid-template-columns:repeat(2,minmax(0,250px));justify-content:center}}
@media(max-width:600px){.ec-g,.ec-g.ec-2,.ap-theme .ec-g.ec-2{grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 14px}.ap-theme .ec-g,.ot-corps .ec-g{width:100%;margin-left:0;transform:none}.ec-g figcaption b{font-size:15px}.ec-g figcaption span{font-size:13.5px}}
.ec-1{float:right;width:min(38%,210px);margin:6px 0 18px 26px}@media(max-width:640px){.ec-1{float:none;width:min(64%,210px);margin:14px auto 20px}}
.ec-d{border:0;padding:0;margin:0;background:transparent;color:#fff7e8;width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none;overflow:hidden}.ec-d::backdrop{background:rgba(7,5,16,.93)}
.ec-d[open]{display:flex;align-items:center;justify-content:center;gap:22px}.ec-d figure{margin:0;display:flex;flex-direction:column;align-items:center;max-width:calc(100vw - 32px)}
.ec-d figure img{height:min(80vh,920px);width:auto;max-width:100%;object-fit:contain;border-radius:26px;border:1px solid rgba(212,175,106,.4);background:#0e0c1c}
.ec-d figcaption{margin-top:12px;max-width:420px;text-align:center;line-height:1.4}.ec-d figcaption b{display:block;font-size:18px}.ec-d figcaption span{display:block;font-size:14.5px;color:#cfc7dd}.ec-d .ec-bt{font-size:12.5px}.ec-d .ec-bt[hidden]{display:none}
.ec-d button{flex:0 0 auto;width:48px;height:48px;border-radius:50%;border:1px solid rgba(212,175,106,.6);background:rgba(10,10,20,.86);color:#d4af6a;font-size:26px;line-height:1;cursor:pointer}.ec-d button:hover{background:#d4af6a;color:#0A0A14}
.ec-d .ec-x{position:absolute;top:14px;right:14px}@media(max-width:700px){.ec-d .ec-p,.ec-d .ec-n{position:absolute;bottom:18px}.ec-d .ec-p{left:18px}.ec-d .ec-n{right:18px}.ec-d figure img{height:min(72vh,820px)}.ec-d figcaption{padding:0 54px;min-height:62px}}
"""
