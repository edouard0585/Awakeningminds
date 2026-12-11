# -*- coding: utf-8 -*-
"""Calculateur de sommeil (11-12-2026) : deux onglets, « je veux me lever à » (heures de coucher) et « je me couche à »
(heures de réveil). 6, 5 ou 4 cycles d'environ 90 minutes, plus le temps pour s'endormir (5, 15 ou 30 min, 15 par défaut).
Sélecteur d'heure (24 h en fr et es, 12 h AM/PM en en : clavier, flèches maintenues, glisser vers le haut ou le bas),
plage conseillée selon l'âge (14-17 ans 8-10 h, adulte 7-9 h, 65 ans et + 7-8 h), frise de la nuit dessinée par
assets/outils/calcsommeil.js (ciel de nuit jusqu'à l'aube, cycles, lune, soleil). Aucune donnée envoyée : seuls les
réglages restent dans le navigateur (mdo_calcsommeil_regl). Liens de la page : a[data-ot="lever-0700"], "coucher-2300",
"coucher-maintenant" règlent l'outil. Textes : _tools/outils/calcsommeil_<langue>.json (clé « outil »)."""

JS = ['commun', 'calcsommeil']
CYCLE = 90                     # minutes, durée moyenne d'un cycle
CYCLES = (6, 5, 4)
LATENCES = (5, 15, 30)         # temps pour s'endormir proposés (minutes)
AGES = {'ado': (480, 600), 'adulte': (420, 540), 'senior': (420, 480)}   # plage conseillée (minutes de sommeil)
LEVER = 7 * 60                 # réglage de départ : lever à 7 h 00
# Séances de l'app pour s'endormir (dans l'outil) ; celles du soir sont dans la section « app » de la page
SEANCES = ['corpsc03', 'reves02', 'appren01']
MINUTEUR = {'fr': '/fr/outils/minuteur-en-ligne.html', 'en': '/en/tools/meditation-timer-online.html', 'es': '/es/herramientas/temporizador-online.html'}

CSS = """
.cs{position:relative}
.cs-tabs{display:grid;grid-template-columns:1fr 1fr;gap:4px;max-width:540px;margin:0 auto 20px;padding:4px;border-radius:99px;
 border:1px solid rgba(255,255,255,.12);background:rgba(8,10,30,.55)}
.cs-tab{appearance:none;border:0;border-radius:99px;min-height:46px;padding:10px 14px;background:none;color:var(--muted);cursor:pointer;
 font:600 14.5px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;transition:background .25s,color .25s,box-shadow .25s}
.cs-tab:hover{color:#fff7e8}
.cs-tab[aria-selected=true]{color:#fff7e8;background:linear-gradient(180deg,rgba(var(--acc-rgb),.6),rgba(var(--acc-rgb),.3));
 box-shadow:0 6px 22px rgba(var(--acc-rgb),.25),inset 0 1px 0 rgba(255,255,255,.2)}
.cs-tab:focus-visible,.cs-v:focus-visible,.cs-seg button:focus-visible,.cs-c:focus-visible,.cs-now:focus-visible,.cs-ap button:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}
.cs-q{margin:0 0 12px;text-align:center;font:600 clamp(22px,3vw,27px)/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.cs-picker{display:flex;align-items:center;justify-content:center;gap:8px}
.cs-col{display:flex;flex-direction:column;align-items:center;gap:2px}
.cs-fl{appearance:none;display:flex;align-items:center;justify-content:center;width:72px;height:38px;border:0;border-radius:14px;background:none;
 color:rgb(var(--acc-rgb));cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent;transition:background .15s,color .15s}
.cs-fl:hover{background:rgba(var(--acc-rgb),.12);color:#fff7e8}
.cs-fl:active{background:rgba(var(--acc-rgb),.22)}
.cs-fl svg{width:24px;height:24px}
.cs-v{min-width:1.45em;padding:8px 12px 10px;border-radius:22px;text-align:center;cursor:ns-resize;user-select:none;-webkit-user-select:none;touch-action:none;
 font:500 clamp(60px,11vw,82px)/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums tabular-nums;color:#fff7e8;
 border:1px solid rgba(var(--acc-rgb),.28);background:radial-gradient(circle at 50% 28%,rgba(var(--acc-rgb),.2),rgba(10,12,34,.75) 72%);
 box-shadow:inset 0 1px 0 rgba(255,255,255,.08),0 10px 30px rgba(4,5,20,.45)}
.cs-v.bouge{border-color:rgba(var(--acc-rgb),.75)}
.cs-sep{margin:0 2px;font:500 clamp(34px,6vw,46px)/1 'Cormorant Garamond',Georgia,serif;color:var(--gold)}
.cs-ap{display:flex;flex-direction:column;gap:6px;margin-left:8px}
.cs-ap button{appearance:none;min-width:54px;min-height:40px;padding:6px 10px;border-radius:12px;border:1px solid rgba(255,255,255,.14);background:rgba(8,10,30,.45);
 color:var(--muted);font:600 14px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.06em;cursor:pointer}
.cs-ap button[aria-checked=true]{color:#fff7e8;border-color:rgba(var(--acc-rgb),.8);background:rgba(var(--acc-rgb),.3)}
.cs-now{display:flex;align-items:center;gap:7px;margin:12px auto 0;padding:8px 16px;min-height:40px;border-radius:99px;border:1px solid rgba(245,230,189,.32);
 background:rgba(245,230,189,.06);color:#f5e6bd;font:600 13.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;cursor:pointer}
.cs-now:hover{background:rgba(245,230,189,.12)}
.cs-now svg{width:16px;height:16px}
.cs-regl{display:flex;flex-wrap:wrap;justify-content:center;gap:14px 26px;margin:20px 0 4px}
.cs-g{display:flex;flex-direction:column;align-items:center;gap:8px}
.cs-g>span{font:600 11px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.cs-seg{display:inline-flex;padding:3px;border-radius:99px;border:1px solid rgba(255,255,255,.12);background:rgba(8,10,30,.45)}
.cs-seg button{appearance:none;min-height:38px;padding:7px 13px;border:0;border-radius:99px;background:none;color:var(--muted);cursor:pointer;
 font:500 13.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;white-space:nowrap;transition:background .2s,color .2s}
.cs-seg button[aria-checked=true]{color:#fff7e8;background:rgba(var(--acc-rgb),.32)}
.cs-res{margin:24px 0 0}
.cs-res-t{margin:0 0 12px;text-align:center;font:600 11.5px/1.25 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.cs-cartes{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.cs-c{appearance:none;display:flex;flex-direction:column;align-items:center;gap:7px;width:100%;height:100%;box-sizing:border-box;padding:16px 10px 15px;
 border-radius:20px;border:1px solid rgba(255,255,255,.12);background:linear-gradient(180deg,rgba(255,255,255,.05),rgba(255,255,255,.01));color:var(--ink);
 font:inherit;text-align:center;cursor:pointer;transition:border-color .2s,background .2s,box-shadow .2s}
.cs-c:hover{border-color:rgba(var(--acc-rgb),.6)}
.cs-c[aria-pressed=true]{border-color:var(--accc);background:linear-gradient(180deg,rgba(var(--acc-rgb),.24),rgba(var(--acc-rgb),.06));box-shadow:0 10px 32px rgba(var(--acc-rgb),.2)}
.cs-cy{font:600 11px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--dim)}
.cs-h{font:500 clamp(31px,4.4vw,40px)/1 'Cormorant Garamond',Georgia,serif;font-variant-numeric:lining-nums;color:#fff7e8;white-space:nowrap}
.cs-d{font-size:13.5px;line-height:1.3;color:var(--muted)}
.cs-b{display:inline-flex;align-items:center;gap:5px;padding:5px 10px;white-space:nowrap;border-radius:99px;font:600 11.5px/1 'Avenir Next','Segoe UI',system-ui,sans-serif;
 color:var(--dim);border:1px solid rgba(255,255,255,.12)}
.cs-b.ok{color:#f5e6bd;border-color:rgba(245,230,189,.4);background:rgba(245,230,189,.08)}
.cs-b.ok::before{content:"";width:6px;height:6px;border-radius:50%;background:#f5e6bd;box-shadow:0 0 8px rgba(245,230,189,.9)}
.cs-plage{margin:12px 0 0;text-align:center;font-size:14px;line-height:1.5;color:var(--dim)}
.cs-nuit{position:relative;margin:18px 0 0;border-radius:22px;overflow:hidden;border:1px solid rgba(var(--acc-rgb),.25);background:#0b0e2a;min-height:150px}
.cs-nuit svg{display:block;width:100%;height:auto}
.cs-et{fill:#f6ecd2;animation:cs-scint 5s ease-in-out infinite}
@keyframes cs-scint{0%,100%{opacity:.25}50%{opacity:.95}}
.cs-tl{font:600 11px 'Avenir Next','Segoe UI',system-ui,sans-serif;fill:rgba(236,232,255,.62);letter-spacing:.04em}
.cs-tl.fort{fill:#fff7e8;font-size:12px}
.cs-tl.or{fill:#f5e6bd}
.cs-vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap}
.cs-note{display:flex;gap:12px;align-items:flex-start;margin:16px 0 0;padding:13px 16px;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.3);
 background:rgba(var(--acc-rgb),.06);font-size:14.5px;line-height:1.55;color:var(--ink)}
.cs-note svg{flex:none;width:20px;height:20px;margin-top:1px;color:var(--accc)}
.cs-sieste{display:flex;gap:14px;align-items:center;margin:14px 0 0;padding:14px 16px;border-radius:18px;border:1px solid rgba(245,230,189,.22);
 background:linear-gradient(100deg,rgba(245,230,189,.08),rgba(245,230,189,.01))}
.cs-sieste .cs-si{flex:0 0 44px;display:flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;color:#f5e6bd;
 border:1px solid rgba(245,230,189,.4);background:radial-gradient(circle at 50% 35%,rgba(245,230,189,.22),rgba(245,230,189,.02) 70%)}
.cs-sieste .cs-si svg{width:24px;height:24px}
.cs-sieste b{display:block;font:600 18px/1.2 'Cormorant Garamond',Georgia,serif;color:#fff7e8}
.cs-sieste p{margin:2px 0 0;font-size:14px;line-height:1.5;color:var(--muted)}
.cs-sieste a{flex:none;margin-left:auto;padding:9px 14px;border-radius:99px;border:1px solid rgba(245,230,189,.45);color:#f5e6bd;text-decoration:none;
 font:600 13px/1.2 'Avenir Next','Segoe UI',system-ui,sans-serif;white-space:nowrap}
.cs-sieste a:hover{background:rgba(245,230,189,.1)}
.cs-soir{margin:22px 0 0}
@media(max-width:560px){
 .cs-cartes{grid-template-columns:1fr;gap:8px}
 .cs-c{display:grid;grid-template-columns:auto 1fr auto;grid-template-areas:"h h b" "cy d d";align-items:center;gap:7px 10px;padding:13px 16px 14px;text-align:left}
 .cs-h{grid-area:h;font-size:33px}.cs-cy{grid-area:cy}.cs-d{grid-area:d}.cs-b{grid-area:b;justify-self:end}
 .cs-fl{width:60px}
 .cs-sieste{flex-wrap:wrap}.cs-sieste a{margin-left:58px}}
@media(prefers-reduced-motion:reduce){.cs-et{animation:none;opacity:.7}.cs-tab,.cs-c,.cs-seg button{transition:none}}
"""

FLECHE_H = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 14.5l6-6 6 6"/></svg>'
FLECHE_B = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 9.5l6 6 6-6"/></svg>'
HORLOGE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 1.8"/></svg>'
SIESTE = ('<svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
          '<circle cx="13" cy="18" r="8"/><path d="M13 13.5V18l2.8 1.7"/><path d="M20.5 5h4.5l-4.5 5h4.5"/></svg>')
INFO = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true" focusable="false">'
        '<circle cx="12" cy="12" r="9.5"/><path d="M12 10.8v6M12 7.4v.2"/></svg>')


def heure(t, lang, o):
    """Une heure (minutes depuis minuit) écrite comme sur la page : « 22 h 45 » (fr), « 22:45 » (es), « 10:45 PM » (en)."""
    t %= 1440; h, m = divmod(t, 60)
    if lang == 'en':
        return f'{(h % 12) or 12}:{m:02d} {"AM" if h < 12 else "PM"}'
    if lang == 'fr':
        return f'{h} h {m:02d}'
    return f'{h}:{m:02d}'


def duree(mn, o):
    h, m = divmod(mn, 60)
    return (o['d_hm'] if m else o['d_h']).replace('{h}', str(h)).replace('{m}', f'{m:02d}')


def cartes(c):
    """Les trois cartes du réglage de départ (lever à 7 h, adulte, 15 min) : la page a du contenu même avant le script."""
    o, E = c.o, c.E
    lo, hi = AGES['adulte']
    out = ''
    for n in sorted(CYCLES, reverse=True):
        d = n * CYCLE
        t = LEVER - d - 15
        ok = lo <= d <= hi
        b = o['badges']['plage'] if ok else (o['badges']['courte'] if d < lo else o['badges']['longue'])
        out += (f'<li><button type="button" class="cs-c" data-n="{n}" aria-pressed="{"true" if n == 5 else "false"}">'
                f'<span class="cs-cy">{E(o["cycles"].replace("{n}", str(n)))}</span><b class="cs-h">{E(heure(t, c.lang, o))}</b>'
                f'<span class="cs-d">{E(o["sommeil"].replace("{d}", duree(d, o)))}</span>'
                f'<span class="cs-b{" ok" if ok else ""}">{E(b)}</span></button></li>')
    return out


def widget(c):
    o, E = c.o, c.E
    en = c.lang == 'en'
    h0, m0 = divmod(LEVER, 60)
    hv = (h0 % 12) or 12 if en else h0
    col = lambda k, v, mn, mx, lab, plus, moins: (
        f'<div class="cs-col"><button type="button" class="cs-fl" data-pas="{k}+" tabindex="-1" aria-label="{E(plus)}">{FLECHE_H}</button>'
        f'<div class="cs-v" data-v="{k}" role="spinbutton" tabindex="0" aria-label="{E(lab)}" aria-valuemin="{mn}" aria-valuemax="{mx}" aria-valuenow="{v}">'
        f'{v:02d}</div><button type="button" class="cs-fl" data-pas="{k}-" tabindex="-1" aria-label="{E(moins)}">{FLECHE_B}</button></div>')
    picker = (col('h', hv, 1 if en else 0, 12 if en else 23, o['heures'], o['plus_h'], o['moins_h'])
              + f'<span class="cs-sep" aria-hidden="true">{"h" if c.lang == "fr" else ":"}</span>'
              + col('m', m0, 0, 55, o['minutes'], o['plus_m'], o['moins_m']))
    if en:
        picker += (f'<div class="cs-ap" role="radiogroup" aria-label="{E(o["ampm"])}">'
                   '<button type="button" role="radio" data-ap="am" aria-checked="true">AM</button>'
                   '<button type="button" role="radio" data-ap="pm" aria-checked="false">PM</button></div>')
    seg = lambda cle, items, cur: (f'<div class="cs-seg" role="radiogroup" aria-label="{E(o[cle + "_t"])}">'
                                   + ''.join(f'<button type="button" role="radio" data-{cle}="{k}" aria-checked="{"true" if k == cur else "false"}">{E(t)}</button>'
                                             for k, t in items) + '</div>')
    regl = (f'<div class="cs-regl"><div class="cs-g"><span aria-hidden="true">{E(o["age_t"])}</span>{seg("age", [(k, o["ages"][k]) for k in AGES], "adulte")}</div>'
            f'<div class="cs-g"><span aria-hidden="true">{E(o["lat_t"])}</span>{seg("lat", [(str(n), o["lat"].replace("{n}", str(n))) for n in LATENCES], "15")}</div></div>')
    tabs = (f'<div class="cs-tabs" role="tablist" aria-label="{E(o["aria"])}">'
            f'<button type="button" class="cs-tab" role="tab" id="cs-t-lever" data-mode="lever" aria-selected="true" aria-controls="cs-p">{E(o["onglets"][0])}</button>'
            f'<button type="button" class="cs-tab" role="tab" id="cs-t-coucher" data-mode="coucher" aria-selected="false" aria-controls="cs-p" tabindex="-1">{E(o["onglets"][1])}</button></div>')
    soir = (f'<div class="cs-soir"><p class="ot-r-t">{E(o["soir_t"])}</p>' + c.seances(SEANCES, o.get('pourquoi'))
            + c.bloc_app(o['app_b'], 'outil') + '</div>')
    sieste = (f'<div class="cs-sieste"><span class="cs-si">{SIESTE}</span><div><b>{E(o["sieste_t"])}</b><p>{E(o["sieste_p"])}</p></div>'
              f'<a href="{c.chemin("minuteur") or MINUTEUR[c.lang]}#25">{E(o["sieste_b"])}</a></div>')
    return (f'<div class="cs" data-cs>{tabs}<div class="cs-p" id="cs-p" role="tabpanel" aria-labelledby="cs-t-lever">'
            f'<p class="cs-q" data-q>{E(o["q_lever"])}</p><div class="cs-picker" role="group" aria-label="{E(o["q_lever"])}">{picker}</div>'
            f'<button type="button" class="cs-now" data-now hidden>{HORLOGE}{E(o["maintenant"])}</button>{regl}'
            f'<div class="cs-res"><p class="cs-res-t" data-res-t>{E(o["res_lever"])}</p><ol class="cs-cartes">{cartes(c)}</ol>'
            f'<p class="cs-plage" data-plage>{E(o["plages"]["adulte"])}</p></div>'
            f'<div class="cs-nuit" data-nuit></div><p class="cs-vh" data-resume aria-live="polite"></p>'
            f'<p class="cs-note">{INFO}<span>{E(o["note"])}</span></p>{sieste}</div>{soir}</div>')


def donnees(c):
    o = c.o
    k = ('q_lever', 'q_coucher', 'res_lever', 'res_coucher', 'cycles', 'sommeil', 'd_h', 'd_hm', 'badges', 'plages', 'resume_lever', 'resume_coucher',
         'tl_coucher', 'tl_reveil', 'tl_endormir', 'nuit_aria', 'heures', 'minutes')
    return {'calcsommeil': {'cycle': CYCLE, 'cycles': list(CYCLES), 'ages': {a: list(v) for a, v in AGES.items()}, 'lever': LEVER,
                            'h12': c.lang == 'en', 'lang': c.lang, 'textes': {x: o[x] for x in k}}}


def ld(c):
    d = c.d
    return [{'@type': 'WebApplication', 'name': d['h1'], 'applicationCategory': 'LifestyleApplication',
             'operatingSystem': 'Any', 'browserRequirements': 'JavaScript', 'inLanguage': c.lang, 'isAccessibleForFree': True,
             'offers': {'@type': 'Offer', 'price': 0, 'priceCurrency': 'EUR'}}]
