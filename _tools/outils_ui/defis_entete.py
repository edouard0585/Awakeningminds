# -*- coding: utf-8 -*-
"""L'en-tête se replie quand un défi est en cours (18-12-2026), pour les quatre pages : defis.py, defi21.py, defi7.py et
defi14.py. Ce n'est pas un outil. Demande d'Edouard : l'image qui évolue « en gros, en haut ».
- La scène est en haut de l'outil dans tous les cas (defis_scenes.bloc). Avant le départ, l'en-tête garde son titre et son texte,
  en plus serré : la plante reste dans le premier écran.
- Un défi s'affiche (classe « defi-la » sur <html>) : fil d'Ariane et titre en petit. Le texte d'introduction passe en tête de
  l'article, sous la carte. Le bandeau de l'app aussi est sous la carte : c'est celui qui y est déjà (« Continue ton défi dans
  l'app »), celui du haut ne fait pas doublon.
- Sans saut : le petit script de la page (script) lit le défi gardé AVANT que l'en-tête se dessine. Un défi d'une autre durée que
  celle de la page (défi sur mesure commencé avant le 18-12) : son décor remplace celui de la page (window.mdScene, appelé par
  defis_scenes.bloc) ; la plante et les textes arrivent avec le moteur du défi.
- Ensuite, le moteur dit quand un défi s'ouvre ou se quitte : MDO_DEFIS.entete(oui) (defis/suivi.js), appelé par vue() dans
  defis.js et defi7.js. La carte reste à sa place sous le doigt.
Dans l'app, l'outil est seul à l'écran : l'en-tête et l'article y sont cachés, le repli ne s'y voit pas."""
import json

import defis_scenes

# K : clé du défi, N : durée imposée ou 0, S : scène de chaque durée, I : décor de chaque scène (adresse entière). x : défi gardé,
# n : ses jours, f : jours faits, a : ancre. S={…},a=/^# : forme lue par _tools/paquet_outils.py, à garder telle quelle.
# r, 24-12 : une ancre #reprendre-<id> ramène un défi en pause (mdo_pause_<id>), c'est lui qui va s'afficher.
# Une ancre #thème-jours-minutes d'un autre défi, ou d'un défi terminé, ouvre le composeur (parLien dans defis.js) : pas de repli.
JS = """(function(w,d){var h=d.documentElement,K=%s,N=%d,S=%s,a=/^#([a-z]+-\\d+-\\d+)$/.exec(location.hash),x,n,f,p,r=/^#reprendre-([\\w-]+)$/.exec(location.hash);
function L(k){try{return JSON.parse(localStorage.getItem('mdo_'+k))}catch(e){}}
w.mdEntete=function(o){var t=d.querySelector('.pl-lead'),b=d.querySelector(o?'.pl-art':'.ot-hero'),c=h.classList.contains('defi-la')!==o;
h.classList.toggle('defi-la',o);if(t&&b&&t.parentNode!==b)b.insertBefore(t,o?b.firstChild:null);return c};
x=r&&(L('pause_'+r[1])||{}).etat||L(K);
if(!x||!/^\\d{4}-\\d\\d-\\d\\d$/.test(x.debut))return;
n=N||+x.n;f=(x.faits||[]).length;p=x.debut.split('-');
if(a&&(a[1]!==[x.th,n,x.m].join('-')||f>=n||new Date>=new Date(p[0],p[1]-1,+p[2]+n)))return;
w.mdEntete(true);
w.mdScene=function(){var g=d.querySelector('.df-scene'),i=g.querySelector('.df-sc-cadre img'),I=%s;
if(S[n]&&+g.getAttribute('data-n')!==n){i.alt=i.title='';i.src=I[S[n]]}}
})(window,document)"""


def script(cle, n, scenes):
    """Le petit script, tout en haut du contenu. cle : defis, defi21, defi7 ou defi14 ; n : durée imposée, ou 0 ;
    scenes : {durée: nom de la scène}."""
    court = lambda x: json.dumps(x, separators=(',', ':'))
    return '<script>' + JS % (json.dumps(cle), n, court(scenes), court({k: defis_scenes.image(k, 'decor') for k in scenes.values()})) + '</script>'


CSS = """
.ot-hero h1{padding-bottom:8px;margin-bottom:6px}   /* la lettre dorée n'est plus coupée en bas (y, j, p) */
/* 18-12 : un défi en cours → l'en-tête se replie, la scène arrive tout en haut (defis_entete.py) */
.defi-la main.plm{padding-top:8px}
.defi-la .ot .crumbs{margin-bottom:0;font-size:12px}
.defi-la .ot .crumbs a{padding:3px 0}
.defi-la .ot-hero{display:flex;align-items:center;gap:12px;box-sizing:border-box;max-width:1100px;padding:4px 20px 14px;text-align:left}
.defi-la .ot-hero .ot-hic{flex:none;width:44px;height:44px;margin:0}
.defi-la .ot-hero .ot-hic img.ot-ic{width:38px;height:38px}
.defi-la .ot-hero h1{margin:0 0 -4px;padding-bottom:4px;max-width:none;font-size:clamp(19px,2.2vw,26px);line-height:1.15}
.defi-la .ot-hero .pl-eye,.defi-la .ot-hero .pl-lead,.defi-la .ot-bd{display:none}
.defi-la .pl-art>.pl-lead{max-width:none;margin:0 0 22px}
/* avant le départ : un en-tête plus serré, la plante est dans le premier écran */
html:not(.defi-la) .ot-hero{padding-bottom:16px}
@media(max-width:700px){html:not(.defi-la) .ot-hero .ot-hic{width:54px;height:54px}html:not(.defi-la) .ot-hero .ot-hic img.ot-ic{width:48px;height:48px}
 html:not(.defi-la) .ot-hero .pl-lead{font-size:15.5px;line-height:1.5}}
/* en attendant le moteur du défi : jamais le composeur ni le programme, et la place des textes est gardée */
.defi-la [data-v=compo] .df-compo,.defi-la [data-v=intro] .dj-depart{display:none}
.defi-la [data-v=compo] .df-sc-h,.defi-la [data-v=intro] .df-sc-h,.defi-la [data-v=compo] .df-scene figcaption,.defi-la [data-v=intro] .df-scene figcaption,
.defi-la [data-v=compo] .df-haut>*:not(.df-scene),.defi-la [data-v=intro] .df-haut>*:not(.df-scene){visibility:hidden}
.defi-la [data-v=compo] .df-haut,.defi-la [data-v=intro] .df-haut{min-height:1500px}
"""
