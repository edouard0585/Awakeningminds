/* Symboles spirituels (09-12-2026, revu le 11-12) — MeditaDream.
   Douze questions (moteur parcours.js, mode « profil ») → ton symbole parmi 12, peint comme dans l'app.
   - MDO_PC.resultat : somme des points ; à égalité, l'image choisie (question « image »), puis la forme, puis le besoin
     (le moteur départagerait par l'ordre de la liste, toujours au profit du lotus).
   - MDO_PC.etape : les options « couleur » montrent une perle de leur couleur (« image » et « forme » : leur symbole peint
     vient du champ « ic » des options, posé par le moteur depuis le 11-12 au soir ; ce script ne le pose qu'à défaut) ;
     derrière les questions, en filigrane, le symbole qui se dessine avec tes réponses.
   - MDO_PC.apres : ton symbole apparaît (anneau d'or tracé, reflet de lumière, halo qui tourne), Recommencer / Partager
     remontent sous les séances proposées (18-12), deux symboles proches (et une phrase quand le deuxième est tout près du premier).
   - Accueil : la ronde des 12 symboles ; au centre, chacun apparaît à son tour (seulement quand on le voit).
   - Bibliothèque de l'article : chaque image s'éclaire quand elle arrive à l'écran.
   - Tour 3 (12-12) : « Symbole du jour » sous « Commencer » : un symbole par jour (date du téléphone, les 12 reviennent
     tous les 12 jours, jamais le même deux jours de suite), son intention ; « Lire son sens » ouvre son sens et, sur le
     site seulement, le lien vers sa fiche (dans l'app, la bibliothèque de l'article n'est pas montrée).
   « Réduire les animations » : tout reste immobile et visible. Données : MDO.D.symboles {ordre, titres, images, alts,
   proche, seuil, perles, trads, sens, intentions}. */
(function () {
  'use strict';
  var M = window.MDO; if (!M) return;
  var D = M.D.symboles || {}, ORDRE = D.ordre || [], TIT = D.titres || {}, IMG = D.images || {}, ALT = D.alts || {};
  var PROCHE = D.proche || {}, SEUIL = +D.seuil || 0.9, PERLES = D.perles || [];
  var reduit = !!M.reduit || !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var IO = 'IntersectionObserver' in window;
  var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var chaque = function (xs, f) { Array.prototype.forEach.call(xs, f); };

  // ───── images peintes : <nom>.webp (220 px) et <nom>-96.webp ─────
  function src(k, petit) { return IMG[k] ? IMG[k] + (petit ? '-96' : '') + '.webp' : ''; }
  function jeu(k) { return IMG[k] + '-96.webp 96w, ' + IMG[k] + '.webp 220w'; }
  function pose(img, k) {   // change le symbole d'une image (taille d'affichage « sizes » inchangée)
    if (!IMG[k]) return;
    img.srcset = jeu(k); img.src = src(k);
    img.alt = ALT[k] || ''; if (img.getAttribute('title') !== null) img.title = TIT[k] || '';
    img.setAttribute('data-sy', k);
  }
  function relance(el, cls) {   // rejoue une animation CSS
    el.classList.remove(cls); void el.getBoundingClientRect(); el.classList.add(cls);
  }
  function eclat(span, img) {   // reflet de lumière qui traverse le symbole (masque = l'image elle-même)
    if (reduit || !span || !img) return;
    span.style.setProperty('--m', 'url("' + String(img.currentSrc || img.src).replace(/"/g, '%22') + '")');
    relance(span, 'go');
  }

  // ───── calcul : points des réponses ; à égalité, l'image, puis la forme, puis le besoin ─────
  var RANG = { image: 3, forme: 2, besoin: 1 };
  function calcul(R, QQ) {
    var pts = {}, pref = {}, total = 0;
    ORDRE.forEach(function (k) { pts[k] = 0; pref[k] = 0; });
    QQ.forEach(function (q, n) {
      var o = q && q.options[(R[n] || [])[0]]; if (!o) return;
      var p = o.p || {}, haut = null;
      for (var k in p) {
        var v = +p[k] || 0;
        pts[k] = (pts[k] || 0) + v; total += Math.max(0, v);
        if (haut === null || v > +p[haut]) haut = k;
      }
      if (RANG[q.id] && haut) pref[haut] = Math.max(pref[haut] || 0, RANG[q.id]);
    });
    if (!total) return null;
    var ks = Object.keys(pts).sort(function (a, b) { return pts[b] - pts[a] || (pref[b] || 0) - (pref[a] || 0) || ORDRE.indexOf(a) - ORDRE.indexOf(b); });
    return { cle: ks[0], ks: ks, pts: pts, total: total };
  }

  // ───── options illustrées : symbole peint (image, forme) ou perle de couleur (couleur) ─────
  function principal(o) { var p = (o && o.p) || {}, h = null; for (var k in p) if (h === null || +p[k] > +p[h]) h = k; return h; }
  function fonce(hex) {   // teinte de l'ombre de la perle
    var n = parseInt(String(hex).slice(1), 16); if (isNaN(n)) return '#000';
    var f = function (x) { return ('0' + Math.round(x * 0.45).toString(16)).slice(-2); };
    return '#' + f((n >> 16) & 255) + f((n >> 8) & 255) + f(n & 255);
  }
  function icones(q) {
    if (!q || (q.id !== 'image' && q.id !== 'forme' && q.id !== 'couleur')) return;
    var opts = document.querySelector('.sy .ot-pc-opts'); if (!opts) return;
    chaque(opts.querySelectorAll('label'), function (lab, j) {
      var o = q.options[j], h = '';
      if (lab.querySelector('.sy-oi') || (o && o.ic)) return;   // « ic » : le moteur pose déjà l'image (présentation commune)
      if (q.id === 'couleur') {
        var c = PERLES[j];
        if (c === 'encre') h = '<i class="sy-perle encre"></i>';
        else if (c) h = '<i class="sy-perle" style="--c:' + E(c) + ';--d:' + E(fonce(c)) + '"></i>';
      } else {
        var k = principal(o);
        if (k && IMG[k]) h = '<img src="' + E(src(k, true)) + '" width="40" height="40" alt="' + E(ALT[k] || '') + '" title="' + E(ALT[k] || '') + '" decoding="async">';
      }
      if (!h) return;
      var s = document.createElement('span'); s.className = 'sy-oi'; s.setAttribute('aria-hidden', 'true'); s.innerHTML = h;
      var rond = lab.querySelector('.ot-pc-c');
      lab.insertBefore(s, rond ? rond.nextSibling : lab.firstChild);
    });
  }

  // ───── en filigrane derrière les questions : le symbole qui prend forme ─────
  var fili = null, filiCle = null, filiT = 0;
  function filigrane(i, R, QQ) {
    if (!fili) {
      var ecran = document.querySelector('.sy [data-ecran=q]'); if (!ecran) return;
      fili = document.createElement('img');
      fili.className = 'sy-fili vide'; fili.alt = ''; fili.title = ''; fili.width = 220; fili.height = 220;   // alt et title : pose()
      fili.setAttribute('aria-hidden', 'true'); fili.setAttribute('decoding', 'async'); fili.setAttribute('sizes', '230px');
      ecran.insertBefore(fili, ecran.firstChild);
    }
    var x = i > 0 ? calcul(R.slice(0, i), QQ.slice(0, i)) : null;
    clearTimeout(filiT);
    if (!x) { fili.classList.add('vide'); filiCle = null; return; }
    if (x.cle === filiCle) { fili.classList.remove('vide'); return; }
    var cle = x.cle, deja = !!filiCle; filiCle = cle;
    if (reduit || !deja) { pose(fili, cle); fili.classList.remove('vide'); return; }
    fili.classList.add('vide');   // l'ancien s'efface, le nouveau apparaît
    filiT = setTimeout(function () { if (filiCle === cle) { pose(fili, cle); fili.classList.remove('vide'); } }, 420);
  }

  window.MDO_PC = {
    resultat: function (R, cfg, QQ) {
      var x = calcul(R, QQ); if (!x) return null;
      var prof = cfg.profils || {}, nom = function (k) { return (prof[k] || {}).nom || k; };
      return {
        cle: x.cle, resultat: nom(x.cle), score: x.pts[x.cle], max: x.total, points: x.pts, ordre: x.ks,   // ordre : classement complet (conditions « rang: »)
        classement: x.ks.slice(0, 3).filter(function (k, n) { return n === 0 || x.pts[k] > 0; })
          .map(function (k) { return { cle: k, nom: nom(k), pc: Math.round(x.pts[k] / x.total * 100) }; })
      };
    },
    etape: function (i, R, QQ) { icones(QQ[i]); filigrane(i, R, QQ); },
    apres: function (el, r) {
      var fiche = el.querySelector('.sy-r'); if (!fiche) return;
      var fin = el.querySelector('.ot-pc-fin'), dl = fiche.querySelector('[data-medis]') || fiche.querySelector('.sy-fiche');
      if (fin && dl) dl.parentNode.insertBefore(fin, dl.nextSibling);   // Recommencer / Partager : juste après les séances proposées
      // proches : les 2ᵉ et 3ᵉ du classement ; une phrase quand le 2ᵉ a au moins « seuil » des points du 1er
      var pr = fiche.querySelector('[data-proches]'), ul = pr && pr.querySelector('ul');
      var autres = (r.classement || []).slice(1), pts = r.points || {}, k2 = (r.ordre || [])[1];
      if (ul && autres.length) {
        ul.innerHTML = autres.map(function (c) {
          return '<li><a href="#sy-' + E(c.cle) + '"><img src="' + E(src(c.cle, true)) + '" width="36" height="36" alt="' + E(ALT[c.cle] || '')
            + '" title="' + E(ALT[c.cle] || '') + '" aria-hidden="true" decoding="async">'
            + '<span>' + E(TIT[c.cle] || c.nom) + '</span></a></li>';
        }).join('');
        if (k2 && PROCHE[k2] && pts[r.cle] > 0 && pts[k2] >= SEUIL * pts[r.cle]) {
          var p = document.createElement('p'); p.className = 'ot-r-p sy-proche-p'; p.textContent = PROCHE[k2];
          ul.parentNode.insertBefore(p, ul);
        }
        pr.hidden = false;
      }
      if (fili) { clearTimeout(filiT); fili.classList.add('vide'); filiCle = null; }
      // ton symbole apparaît : l'image se pose, l'anneau d'or se trace, un reflet la traverse, puis elle flotte
      var boite = fiche.querySelector('.sy-r-img'), img = boite && boite.querySelector('img.sy-grand');
      if (!img || reduit) return;
      var an = boite.querySelector('.sy-anneau'), pos = boite.querySelector('.sy-pose');
      relance(img, 'entre');
      if (an) relance(an, 'trace');
      if (pos) {
        pos.classList.add('vit');
        var ec = document.createElement('span'); ec.className = 'sy-eclat'; ec.setAttribute('aria-hidden', 'true'); pos.appendChild(ec);
        setTimeout(function () { eclat(ec, img); }, 650);
      }
    }
  };

  // ───── accueil : la ronde des 12 ; au centre, chacun apparaît à son tour ─────
  function accueil() {
    var scene = document.querySelector('.sy-scene'), coeur = scene && scene.querySelector('.sy-coeur');
    var a = coeur && coeur.querySelector('img');
    if (!a || reduit || !ORDRE.length) return;
    var b = a.cloneNode(false);
    b.removeAttribute('fetchpriority'); b.classList.add('cache'); b.setAttribute('loading', 'lazy');
    coeur.insertBefore(b, a.nextSibling);
    var anneau = coeur.querySelector('.sy-anneau'), ec = coeur.querySelector('.sy-eclat');
    var lis = scene.querySelectorAll('.sy-ronde li'), vis = a, cache = b, n = 0, vu = !IO, tourne = false, minuterie = 0;
    var allume = function (k) { chaque(lis, function (li, j) { li.classList.toggle('on', j === k); }); };
    var actif = function () { return vu && !document.hidden && !!scene.offsetParent; };
    function suivant() {
      var m = (n + 1) % ORDRE.length, cle = ORDRE[m], fait = false;
      var pre = new Image(); pre.sizes = a.getAttribute('sizes') || '170px'; pre.srcset = jeu(cle); pre.src = src(cle);
      var go = function () {
        if (fait) return; fait = true;
        if (!actif()) { tourne = false; return; }
        n = m; allume(n);
        pose(cache, cle); cache.classList.remove('cache'); vis.classList.add('cache');
        var t = vis; vis = cache; cache = t;
        if (anneau) relance(anneau, 'trace');
        setTimeout(function () { eclat(ec, vis); }, 500);
        cycle(5600);
      };
      if (pre.decode) pre.decode().then(go, go); else { pre.onload = go; pre.onerror = go; }
      setTimeout(go, 4000);   // réseau lent : on n'attend pas plus
    }
    function cycle(attente) {
      clearTimeout(minuterie);
      minuterie = setTimeout(function () { if (!actif()) { tourne = false; return; } suivant(); }, attente);
    }
    function relancer() { if (!tourne && actif()) { tourne = true; cycle(3200); } }
    allume(0);
    if (IO) new IntersectionObserver(function (es) { vu = es[0].isIntersecting; relancer(); }, { threshold: 0.35 }).observe(scene);
    document.addEventListener('visibilitychange', relancer);
    relancer();
  }

  // ───── bibliothèque : chaque image s'éclaire quand elle arrive à l'écran ─────
  function bibliotheque() {
    var vs = document.querySelectorAll('.sy-bib .sy-vign');
    if (!vs.length || reduit || !IO) return;
    var obs = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        obs.unobserve(e.target);
        e.target.classList.remove('attend'); e.target.classList.add('vu');
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.3 });
    chaque(vs, function (v) {
      var b = v.getBoundingClientRect();
      if (b.top < window.innerHeight && b.bottom > 0) return;   // déjà à l'écran : elle reste telle quelle
      v.classList.add('attend'); obs.observe(v);
    });
  }

  // ───── tour 3 : « Symbole du jour » ─────
  function jour() {
    var intro = document.querySelector('.sy [data-ecran="intro"]'), SENS = D.sens || {}, INT = D.intentions || {}, TR = D.trads || {};
    if (!intro || !ORDRE.length || intro.querySelector('.sy-jour')) return;
    var d = new Date(), n = Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5);
    var k = ORDRE[((n * 7) % ORDRE.length + ORDRE.length) % ORDRE.length];   // 7 et 12 sans diviseur commun : les 12 tour à tour
    if (!IMG[k] || !TIT[k]) return;
    var q = M.lang === 'fr' ? ['«\u00a0', '\u00a0»'] : M.lang === 'es' ? ['«', '»'] : ['“', '”'];
    var a = document.createElement('aside');
    a.className = 'sy-jour'; a.setAttribute('aria-labelledby', 'sy-jour-k');
    a.innerHTML = '<span class="sy-jour-i"><img src="' + E(src(k, true)) + '" width="58" height="58" alt="' + E(ALT[k] || '') + '" loading="lazy" decoding="async"></span>'
      + '<div class="sy-jour-x"><p class="sy-jour-k" id="sy-jour-k">' + E(M.t('jour_t')) + '</p>'
      + '<p class="sy-jour-n">' + E(TIT[k]) + (TR[k] ? '<span class="sy-jour-t">' + E(TR[k]) + '</span>' : '') + '</p>'
      + (INT[k] ? '<p class="sy-jour-in">' + q[0] + INT[k] + q[1] + '</p>' : '')
      + (SENS[k] ? '<button type="button" class="sy-jour-b" aria-expanded="false" aria-controls="sy-jour-s">' + E(M.t('jour_b')) + '</button>'
        + '<div class="sy-jour-s" id="sy-jour-s" hidden><p>' + SENS[k] + '</p>'
        + (document.getElementById('sy-' + k) ? '<a href="#sy-' + E(k) + '">' + E(M.t('jour_bib')) + ' →</a>' : '') + '</div>' : '')
      + '</div>';
    intro.appendChild(a);
    var b = a.querySelector('.sy-jour-b'), s = a.querySelector('.sy-jour-s'), l = s && s.querySelector('a');
    if (b && s) b.addEventListener('click', function () {
      var ouvre = s.hidden;
      s.hidden = !ouvre; b.setAttribute('aria-expanded', ouvre ? 'true' : 'false');
      b.textContent = M.t(ouvre ? 'jour_moins' : 'jour_b');
      if (l) l.hidden = !!M.app;   // dans l'app, la bibliothèque de l'article n'est pas montrée
    });
  }

  function init() { accueil(); bibliotheque(); jour(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
