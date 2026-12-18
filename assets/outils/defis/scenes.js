/* MeditaDream · la scène qui grandit avec le défi (18-12-2026) : l'arbre du défi de 21 jours, de la graine à l'arbre en fleurs, et
   le jardin du défi de 30 jours, de la terre nue au jardin en fleurs. Les défis de 7 et 14 jours n'en ont pas.
   Dépend de commun.js (window.MDO) et de defis/suivi.js (window.MDO_DEFIS). Se charge AVANT defis.js, pour recevoir son premier
   « df:maj ». Textes et style : _tools/outils_ui/defis_scenes.py. Aucune donnée lue ni gardée.
   Réglages : MDO.D.defisScenes = {arbre: {n: 21, jours: [21], trois: [0, 11, 21], age: ['…', '… 1 jour', '… {n} jours'],
   p: [une phrase par étape], revoir, voir : libellés}, jardin: {…}} ; seulement les scènes des durées que la page propose.
   Images : /assets/outils/defis/<scène>/etape-XX-720.webp. Une seule est chargée (à l'arrivée sur la page, le petit script de
   defis_entete.py l'a déjà posée, avant ce script), puis la suivante d'avance ; toutes les autres
   n'arrivent qu'avec le bouton du dernier jour. etape-XX-1080.webp, en largeur, n'arrive qu'avec la carte à télécharger.

   Dans la page (.df-scene) :
   - un jour fait de plus → l'image fond vers l'étape suivante en 2 s, quand la scène est à l'écran ; un jour décoché → retour ;
   - scène hors de l'écran (bouton « C'est fait » plus bas, sur téléphone) → elle pousse dans un petit cadre en bas de l'écran, et
     la grande image attend qu'on la regarde ;
   - la phrase sous l'image dit toujours l'étape montrée ; elle remplace le texte alternatif ;
   - moins d'animations demandé → l'image change d'un coup.
   Au moment de composer (.df-an) : une phrase annonce la scène de la durée choisie, avec trois petites images (début, milieu,
   fin : « trois »). Elles n'arrivent qu'une fois cette durée choisie. Une durée sans scène replie l'annonce en douceur.
   Événements lus sur .df : « df:maj » {faits, jours, jour, id} et « df:choix » {jours}. Envoyé : « df:pousse » {hote, fini}
   (lumières, defis/lumieres.js).

   Pour un autre script ou un essai (MDO_SCENES ; MDO_ARBRE et MDO_JARDIN : la même chose pour une seule scène) :
   MDO_SCENES.pour(jours)                        nom de la scène d'un défi de cette durée, ou ''
   MDO_SCENES.etape(nom, faits, jours)           étape atteinte (0 : avant le premier jour fait)
   MDO_SCENES.adresse(nom, etape, taille)        adresse de l'image : 720 (la scène), 160 (défis passés, annonce), 1080 (en largeur, la carte)
   MDO_SCENES.phrase(faits, jours)               la phrase de l'étape, ou ''
   MDO_SCENES.dessine(boite, nom, etape, {ms, fin})   montre une étape dans un élément (position relative), en fondu de ms
   MDO_SCENES.carte(nom, etape, largeur, hauteur, fin)   fin(canvas ou null) : l'étape en largeur, haut et bas fondus
   MDO_ARBRE.etapes = 21, MDO_JARDIN.etapes = 30, .dessine(boite, etape, options), .carte(etape, largeur, hauteur, fin) */
(function () {
  'use strict';
  var M = window.MDO, S = window.MDO_DEFIS; if (!M || !S || window.MDO_SCENES) return;
  var D = (M.D || {}).defisScenes || {}, DOSSIER = '/assets/outils/defis/';
  var POUSSE = 2000, MINI = 7000;   // fondu d'un jour de plus ; petit cadre (ms)
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function calme() { return !!(M.reduit || (mq && mq.matches)); }
  function borne(x, a, b) { return Math.max(a, Math.min(b, x)); }

  // ───────────── les étapes ─────────────
  function pour(jours) { for (var k in D) if (D[k].jours.indexOf(jours) >= 0) return k; return ''; }
  function etape(nom, faits, jours) { return Math.round(borne(faits, 0, jours) / jours * D[nom].n); }
  function adresse(nom, k, taille) { return DOSSIER + nom + '/etape-' + (k < 10 ? '0' : '') + k + '-' + (taille || 720) + '.webp'; }
  function age(nom, faits) { return D[nom].age[Math.min(2, faits)].replace('{n}', faits); }
  function vite(nom) { return Math.min(270, Math.round(6900 / D[nom].n)); }   // un jour du film (ms) : le film dure moins de 10 s
  function phrase(faits, jours) { var k = pour(jours); return k ? D[k].p[etape(k, faits, jours)] : ''; }

  // ───────────── une image, puis une autre ─────────────
  function image(src, fin) {   // fin(image prête à peindre, ou null)
    var im = new Image(), vu = false;
    function go(x) { if (!vu) { vu = true; fin(x); } }
    im.alt = ''; im.decoding = 'async';
    im.onerror = function () { go(null); };
    im.onload = function () { if (im.decode) im.decode().then(function () { go(im); }, function () { go(im); }); else go(im); };
    im.src = src;
  }
  function dessine(boite, nom, k, o) {   // la nouvelle étape fond sur l'ancienne, qui part ensuite
    o = o || {};
    var tour = boite.dfTour = (boite.dfTour || 0) + 1;
    image(adresse(nom, k), function (im) {
      if (boite.dfTour !== tour) return;   // une autre étape a été demandée entre-temps
      if (o.debut) o.debut(!!im);
      if (!im) return;
      var vieux = Array.prototype.slice.call(boite.querySelectorAll('img'));
      boite.appendChild(im);
      function net() { vieux.forEach(function (v) { if (v.parentNode) v.parentNode.removeChild(v); }); if (o.fin) o.fin(); }
      if (!o.ms || calme()) { net(); return; }
      im.style.opacity = '0'; void im.offsetWidth;
      im.style.transition = 'opacity ' + o.ms + 'ms ease-in-out'; im.style.opacity = '1';
      setTimeout(net, o.ms + 40);
    });
  }

  // ───────────── la carte à télécharger ─────────────
  function carte(nom, k, w, h, fin) {   // image large de l'étape ; le haut et le bas se fondent dans la nuit de la carte
    image(adresse(nom, k, 1080), function (im) {
      var cv = document.createElement('canvas'), x = cv.getContext('2d'); if (!im || !x) { fin(null); return; }
      cv.width = w; cv.height = h;
      var z = Math.max(w / im.naturalWidth, h / im.naturalHeight), iw = im.naturalWidth * z, ih = im.naturalHeight * z, g = x.createLinearGradient(0, 0, 0, h);
      x.drawImage(im, (w - iw) / 2, (h - ih) / 2, iw, ih);
      [[0, 0], [0.04, 0.1], [0.09, 0.5], [0.14, 0.9], [0.18, 1], [0.84, 1], [0.88, 0.9], [0.93, 0.5], [0.97, 0.1], [1, 0]].forEach(function (p) { g.addColorStop(p[0], 'rgba(0,0,0,' + p[1] + ')'); });
      x.globalCompositeOperation = 'destination-in'; x.fillStyle = g; x.fillRect(0, 0, w, h);
      fin(cv);
    });
  }
  S.decor = function (o, rendre) {
    var k = pour(o.jours); if (!k) { rendre(null); return; }
    carte(k, etape(k, o.faits, o.jours), o.largeur, o.hauteur, rendre);
  };

  window.MDO_SCENES = { pour: pour, etape: etape, adresse: adresse, phrase: phrase, dessine: dessine, carte: carte };
  Object.keys(D).forEach(function (n) {
    window['MDO_' + n.toUpperCase()] = { etapes: D[n].n, dessine: function (b, k, o) { dessine(b, n, k, o); }, carte: function (k, w, h, f) { carte(n, k, w, h, f); } };
  });

  // ───────────── l'annonce, au moment de composer ─────────────
  var root = document.querySelector('.df[data-v]'), an = root && root.querySelector('.df-an');
  function trois(b, k) {   // une seule fois : les images de cette scène, dans leurs cadres
    if (b.dfVu) return; b.dfVu = true;
    Array.prototype.forEach.call(b.querySelectorAll('.df-an-i i'), function (f, i) {
      var im = new Image(160, 200); im.alt = ''; im.decoding = 'async'; im.loading = 'lazy';
      im.onload = function () { im.className = 'vu'; };
      f.appendChild(im); im.src = adresse(k, D[k].trois[i], 160);
    });
  }
  if (an) root.addEventListener('df:choix', function (ev) {
    var k = pour((ev.detail || {}).jours);
    Array.prototype.forEach.call(an.querySelectorAll('.df-an-b'), function (b) {
      var oui = b.getAttribute('data-sc') === k; b.classList.toggle('on', oui); if (oui) trois(b, k);
    });
    an.classList.toggle('on', !!k);
    setTimeout(function () { an.classList.add('vif'); }, 60);   // à l'arrivée, rien ne glisse
  });

  // ───────────── dans la page du défi ─────────────
  var fig = root && root.querySelector('.df-scene'); if (!fig) return;
  var cadre = fig.querySelector('.df-sc-cadre'), tn = fig.querySelector('.df-sc-n'), tp = fig.querySelector('.df-sc-p'), rv = fig.querySelector('.df-sc-rv');
  var nom = '', id = null, d = null, ici = -1, joue = 0, film = 0, suivante = null, petit = null, petitT = 0;
  // nom : la scène montrée ; d : dernier « df:maj » ; ici : l'étape à l'écran ; joue : numéro du film en cours (0 : aucun) ;
  // suivante : l'image du prochain jour, gardée d'avance

  function ecris(faits) { tn.textContent = age(nom, faits); tp.textContent = D[nom].p[etape(nom, faits, d.jours)]; }
  function dis(faits, doux) {   // la phrase change avec l'image
    if (!doux || calme()) { ecris(faits); return; }
    fig.classList.add('df-sc-change');
    setTimeout(function () { ecris(faits); fig.classList.remove('df-sc-change'); }, 360);
  }
  function davance() {   // seulement l'étape suivante, et pas si la personne économise ses données
    var k = ici + 1, c = navigator.connection;
    if (k > D[nom].n || (c && c.saveData)) return;
    suivante = new Image(); suivante.src = adresse(nom, k);
  }
  function visible() {
    if (document.visibilityState === 'hidden') return false;
    var r = cadre.getBoundingClientRect(), h = window.innerHeight || 800;
    return r.height > 0 && Math.min(r.bottom, h) - Math.max(r.top, 0) > r.height * 0.45;
  }
  function montre(k, ms) {
    var de = ici, f = d.faits, n = nom; ici = k; range();
    dessine(cadre, nom, k, {
      ms: ms,
      debut: function (ok) {
        if (n !== nom) return;
        dis(f, de >= 0 && ms);
        if (ok && k > de && de >= 0 && !calme()) root.dispatchEvent(new CustomEvent('df:pousse', { detail: { hote: cadre, fini: f >= d.jours } }));
        setTimeout(function () { if (n === nom && k === ici) davance(); }, (ms || 0) + 300);
      }
    });
  }
  function suis() {   // amène la scène à l'étape du défi, quand on la regarde
    if (!nom || joue || !d) return;
    var k = etape(nom, d.faits, d.jours);
    if (k === ici) { range(); ecris(d.faits); return; }
    if (k < ici || calme() || visible()) { montre(k, visible() ? POUSSE : 0); return; }
    if (document.visibilityState !== 'hidden') cadrePetit(k);
  }

  // petit cadre en bas de l'écran : la même pousse, là où se trouve la personne
  function range() {
    clearTimeout(petitT); if (!petit) return;
    var p = petit; petit = null; p.classList.remove('on'); setTimeout(function () { if (p.parentNode) p.parentNode.removeChild(p); }, 450);
  }
  function cadrePetit(k) {
    if (petit && petit.dfK === k) return;
    range();
    var p = document.createElement('button'), n = nom, f = d.faits; petit = p; p.dfK = k;
    p.type = 'button'; p.className = 'df-sc-mini';
    p.innerHTML = '<span class="df-sc-cadre"></span><span><b></b><small></small><u></u></span>';
    p.querySelector('b').textContent = age(n, f); p.querySelector('small').textContent = D[n].p[k]; p.querySelector('u').textContent = D[n].voir;
    p.addEventListener('click', function () { range(); fig.scrollIntoView({ behavior: calme() ? 'auto' : 'smooth', block: 'start' }); });
    document.body.appendChild(p);
    var b = p.querySelector('.df-sc-cadre');
    dessine(b, n, Math.max(0, ici), { fin: function () {
      if (petit !== p) return;
      void p.offsetWidth; p.classList.add('on');
      setTimeout(function () { if (petit === p) dessine(b, n, k, { ms: POUSSE }); }, 500);
      petitT = setTimeout(range, MINI);
    } });
  }

  // le film du dernier jour : de la première image à celle d'aujourd'hui, en quelques secondes
  function rejoue() {
    if (joue || !nom) return;
    var fin = etape(nom, d.faits, d.jours), n = nom, j = d.jours, reste = fin + 1, parti = false, moi = joue = ++film;
    rv.disabled = true; rv.textContent = M.t('sc_charge');
    M.mesure('revoir', { jours: j });
    function arrete() { rv.disabled = false; if (nom) rv.textContent = D[nom].revoir; if (joue === moi) joue = 0; }
    function go() { if (parti) return; parti = true; tp.textContent = '\u00a0'; pas(0); }
    function pas(k) {
      if (joue !== moi) { arrete(); return; }   // la personne a changé de défi pendant le film
      tn.textContent = k ? M.t('sv_jour_k', { n: Math.round(k / D[n].n * j) }) : age(n, 0);
      dessine(cadre, n, k, { ms: k === fin ? 1300 : k ? vite(n) : 400, debut: function () {
        if (k < fin) setTimeout(function () { pas(k + 1); }, calme() ? 420 : k ? vite(n) : 900);
        else setTimeout(function () { var bon = joue === moi; arrete(); if (bon) { ici = fin; dis(d.faits, true); suis(); } }, calme() ? 0 : 1300);
      } });
    }
    for (var i = 0; i <= fin; i++) image(adresse(n, i), function () { if (--reste === 0) go(); });
    setTimeout(go, 12000);   // réseau lent : on part avec ce qui est arrivé
  }
  rv.addEventListener('click', rejoue);

  function seul() {   // dans l'app, pas de menu du site : la scène peut monter plus haut
    var m = document.querySelector('body>header'); root.classList.toggle('df-seul', !(m && m.getClientRects().length));
  }
  window.addEventListener('load', seul);

  root.addEventListener('df:maj', function (ev) {
    var x = ev.detail || {}, neuf = x.id !== id, k = pour(x.jours);
    d = x; id = x.id; seul();
    if (k !== nom) { nom = k; neuf = true; }
    if (nom) root.setAttribute('data-scene', nom); else root.removeAttribute('data-scene');
    fig.hidden = !nom; if (!nom) { range(); return; }
    if (!rv.disabled) rv.textContent = D[nom].revoir;
    rv.hidden = !((x.faits >= x.jours || x.jour >= x.jours) && etape(nom, x.faits, x.jours) > 1);
    if (neuf) { joue = 0; ici = -1; ecris(x.faits); montre(etape(nom, x.faits, x.jours), 0); return; }   // un défi s'ouvre : sa scène telle quelle
    suis();
  });
  if (window.IntersectionObserver) new IntersectionObserver(function () { suis(); }, { threshold: [0, 0.5] }).observe(cadre);
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'visible') setTimeout(suis, 400); });
})();
