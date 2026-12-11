/* MeditaDream · outils en ligne : moteur des questionnaires (08-12-2026, revu le 09-12). Aucune dépendance (sauf commun.js).
   Une page outil qui contient <div class="ot-pc" data-pc="CLE"> et une configuration dans MDO.D.parcours :
     mode        "profil" (on additionne des points par profil, le plus haut gagne),
                 "score" (on additionne des valeurs, un palier selon le total),
                 "quiz" (bonnes réponses comptées, explication après chaque réponse)
     questions   [{id, q, aide?, multi?, min?, max?, options: [{t, p: {profil: points}} | {t, v: valeur} | {t, ok: true}], expl?}]
                 multi : plusieurs réponses ; min et max (facultatifs) bornent le nombre de réponses
     tirage      {n, graine: "semaine"} : n questions tirées de la banque, les mêmes pour tous pendant une semaine
                 (sans graine « semaine » : un nouveau tirage à chaque début)
     profils     {cle: {nom}}            (mode profil : noms pour le classement)
     pourcent    mode profil : "part" (défaut, la part de chaque profil dans le total des points) ou "accord" (les points du
                 profil sur les points qu'il pouvait obtenir ; le gagnant et le classement suivent alors ce pourcentage)
     paliers     [{max, cle, nom?}]      (modes score et quiz : le premier palier dont max ≥ total)
     partage     "texte du partage, avec {resultat} {score} {max}"
     n_classement  nombre de profils montrés dans le classement (3 par défaut ; un profil à 0 n'y figure pas)
   Les résultats sont déjà écrits dans la page : <template data-r="cle">…</template> (séances de l'app, liens, conseils).
   Dans un résultat : {score} {max} {resultat} sont remplacés ; <div data-classement></div> reçoit les barres du classement
   (mode profil), <ol data-recap></ol> le corrigé (mode quiz).
   Libellés facultatifs de la page (clé « t » de donnees(c)) : « voir_resultat » (bouton de la dernière question),
   « valider » (quiz au clavier : on choisit avec les flèches, puis on valide), « revoir » (bouton qui remontre le dernier
   résultat, à côté du rappel « Ton dernier résultat » de l'écran d'accueil).
   Un outil peut changer le calcul ou le rendu : window.MDO_PC = {questions(cfg), resultat(reponses, cfg, Q),
   apres(el, r, reponses, Q), etape(i, reponses, Q)} — etape : appelée à chaque question affichée (i = son rang), pour un
   décor qui suit le parcours. Le moteur démarre au DOMContentLoaded : l'ordre des scripts de la page est indifférent.
   Mesure : MDO.mesure('debut'), MDO.mesure('fin', {resultat}), MDO.mesure('revoir', {resultat}).
   09-12 (agent questionnaires-profils) : au clavier, les flèches choisissent sans avancer (Entrée ou « Suivant » avance) ;
   « Suivant » visible sur une question déjà répondue ; une question de quiz déjà corrigée reste verrouillée ; maximum juste en
   mode score avec plusieurs réponses ; texte de partage sans entités HTML ; la question revient sous l'en-tête du site sur
   téléphone ; transitions douces (sauf « réduire les animations ») ; « % » collé en anglais ; dernier résultat revu d'un clic. */
(function () {
  'use strict';
  var parti = false;
  function init() {
    if (parti) return; parti = true;
    var M = window.MDO; if (!M) return;
    var root = document.querySelector('[data-pc]'); if (!root) return;
    var cfg = M.D.parcours || {}; var H = window.MDO_PC || {}; var T = M.D.t || {};
    var LANG = (document.documentElement.getAttribute('lang') || '').slice(0, 2);
    var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
    var $ = function (s) { return root.querySelector(s); };
    var chaque = function (xs, f) { Array.prototype.forEach.call(xs, f); };
    var ecrans = { intro: $('[data-ecran=intro]'), q: $('[data-ecran=q]'), res: $('[data-ecran=res]') };
    var el = {
      n: $('.ot-pc-n b'), tot: $('.ot-pc-n i'), barre: $('.ot-pc-barre i'), quest: $('.ot-pc-quest'), aide: $('.ot-pc-aide'),
      opts: $('.ot-pc-opts'), expl: $('.ot-pc-expl'), suite: $('[data-suite]'), ret: $('[data-ret]'), champ: $('.ot-pc-q fieldset')
    };
    if (!ecrans.q || !ecrans.res || !el.opts || !el.suite) return;
    var reduit = !!M.reduit, pourcent = M.lang === 'en' ? '%' : ' %';
    var crochet = function (nom, args) {
      if (!H[nom]) return undefined;
      try { return H[nom].apply(H, args); } catch (e) { if (window.console) console.error('MDO_PC.' + nom, e); return undefined; }
    };

    function semaine() {   // numéro de semaine ISO : même tirage pour tout le monde du lundi au dimanche
      var d = new Date(), j = (d.getDay() + 6) % 7; d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - j + 3);
      var a = new Date(d.getFullYear(), 0, 4);
      return d.getFullYear() * 100 + 1 + Math.round(((d - a) / 864e5 - 3 + (a.getDay() + 6) % 7) / 7);
    }
    var BANQUE = (H.questions && crochet('questions', [cfg])) || cfg.questions || [];
    var hebdo = !!(cfg.tirage && cfg.tirage.graine === 'semaine');
    function tirer() {
      if (cfg.tirage && cfg.tirage.n && BANQUE.length > cfg.tirage.n) return M.melange(BANQUE, hebdo ? semaine() : Date.now()).slice(0, cfg.tirage.n);
      return BANQUE.slice();
    }
    var ident = function (q) { return q.id != null ? 'i:' + q.id : 'q:' + q.q; };
    var Q = tirer();
    var i = 0, rep = [], valides = {}, verrou = false, clavier = false, attente = 0;

    // ───── affichage ─────
    function montre(nom) { for (var k in ecrans) if (ecrans[k]) ecrans[k].hidden = k !== nom; }
    function anime(x) {
      if (reduit || !x || !x.animate) return;
      try { x.animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: 'cubic-bezier(.2,.7,.3,1)' }); } catch (e) {}
    }
    function marge() {   // hauteur de l'en-tête collant du site
      var h = document.querySelector('header'), p = h && window.getComputedStyle(h).position;
      return (p === 'sticky' || p === 'fixed' ? h.getBoundingClientRect().height : 0) + 14;
    }
    function vers(x, loin) {   // remet le haut de x sous l'en-tête s'il est sorti de l'écran (ou, si « loin », trop bas)
      if (!x) return;
      var m = marge(), haut = x.getBoundingClientRect().top;
      if (haut < m || (loin && haut > window.innerHeight * 0.6)) {
        var y = Math.max(0, (window.pageYOffset || document.documentElement.scrollTop) + haut - m);
        try { window.scrollTo({ top: y, behavior: reduit ? 'auto' : 'smooth' }); } catch (e) { window.scrollTo(0, y); }
      }
    }
    function focusQ() { try { el.quest.focus({ preventScroll: true }); } catch (e) {} }
    function minimum(q) { return Math.max(1, +q.min || 1); }
    function libelle() {
      var q = Q[i];
      if (cfg.mode === 'quiz' && !q.multi && !verrou) return T.valider || M.t('suivant');
      return i === Q.length - 1 && T.voir_resultat ? T.voir_resultat : M.t('suivant');
    }
    function bornes() {   // choix multiple plafonné : les autres cases se grisent quand le maximum est atteint
      var q = Q[i]; if (!q.multi || !q.max) return;
      var plein = (rep[i] || []).length >= q.max;
      chaque(el.opts.querySelectorAll('input'), function (x) {
        var off = plein && !x.checked; x.disabled = off;
        if (x.nextElementSibling) x.nextElementSibling.style.opacity = off ? '.45' : '';
      });
    }
    function etatSuite() {   // « Suivant » : choix multiple, question déjà répondue, ou choix fait au clavier
      var q = Q[i], n = (rep[i] || []).length;
      if (q.multi) { el.suite.hidden = false; el.suite.disabled = n < minimum(q); bornes(); }
      else if (cfg.mode === 'quiz') { el.suite.hidden = !verrou && !(clavier && n); el.suite.disabled = !n; }
      else { el.suite.hidden = !n; el.suite.disabled = !n; }
      el.suite.textContent = libelle();
    }
    function question() {
      clearTimeout(attente); verrou = false; clavier = false;
      var q = Q[i]; if (!q) return;
      var multi = !!q.multi, nom = 'pc-' + i, deja = rep[i] || [];
      el.n.textContent = i + 1; if (el.tot) el.tot.textContent = Q.length;
      el.barre.style.width = (i / Q.length * 100) + '%';
      el.quest.textContent = q.q;
      if (el.aide) { el.aide.textContent = q.aide || ''; el.aide.hidden = !q.aide; }
      if (el.ret) el.ret.hidden = i === 0;
      el.expl.hidden = true; el.expl.innerHTML = '';
      el.opts.innerHTML = q.options.map(function (o, j) {
        var id = nom + '-' + j, coche = deja.indexOf(j) >= 0 ? ' checked' : '';
        return '<input type="' + (multi ? 'checkbox' : 'radio') + '" name="' + nom + '" id="' + id + '" value="' + j + '"' + coche + '>'
          + '<label for="' + id + '"><span class="ot-pc-c" aria-hidden="true"></span><span>' + E(o.t) + '</span></label>';
      }).join('');
      el.opts.className = 'ot-pc-opts' + (q.options.length > 4 && !q.options.some(function (o) { return String(o.t).length > 34; }) ? ' deux' : '');
      if (cfg.mode === 'quiz' && !multi && deja.length && valides[i]) corrige(deja[0], true);   // déjà corrigée : elle reste verrouillée
      else etatSuite();
      montre('q');
      anime(el.champ);
      crochet('etape', [i, rep, Q]);
    }
    function corrige(j, revue) {   // quiz : bonne réponse en vert, la tienne en rouge si elle diffère, explication
      var q = Q[i]; verrou = true; valides[i] = true;
      var bon = -1; q.options.forEach(function (o, k) { if (o.ok) bon = k; });
      var labels = el.opts.querySelectorAll('label');
      chaque(el.opts.querySelectorAll('input'), function (x) { x.disabled = true; });
      if (labels[bon]) labels[bon].classList.add('bon');
      if (j !== bon && labels[j]) labels[j].classList.add('faux');
      el.expl.innerHTML = '<b>' + E(j === bon ? M.t('bravo') : M.t('presque')) + '</b> ' + E(q.expl || '');
      el.expl.hidden = false;
      el.suite.hidden = false; el.suite.disabled = false; el.suite.textContent = libelle();
      if (!revue) { try { el.suite.focus({ preventScroll: true }); } catch (e) {} }
    }
    function choisis(j) {
      var q = Q[i];
      if (q.multi) {
        rep[i] = Array.prototype.map.call(el.opts.querySelectorAll('input:checked'), function (c) { return +c.value; });
        etatSuite(); return;
      }
      if (cfg.mode === 'quiz') {
        if (verrou) return;
        rep[i] = [j];
        if (clavier) etatSuite(); else corrige(j);
        return;
      }
      rep[i] = [j];
      if (clavier) { etatSuite(); return; }   // au clavier : on choisit, puis Entrée ou « Suivant »
      clearTimeout(attente); attente = setTimeout(suivante, reduit ? 60 : 280);
    }
    function suivante() {
      clearTimeout(attente);
      var q = Q[i], n = (rep[i] || []).length;
      if (ecrans.q.hidden) return;   // résultat déjà affiché : un minuteur ou un clic en retard n'y touche plus
      if (!q || !n || (q.multi && n < minimum(q))) return;   // jamais sans réponse
      if (cfg.mode === 'quiz' && !q.multi && !verrou) { corrige(rep[i][0]); return; }
      if (i < Q.length - 1) { i++; question(); focusQ(); vers(ecrans.q); }
      else fin();
    }

    // ───── calcul ─────
    function calcule(R, QQ) {
      if (H.resultat) { var x = crochet('resultat', [R, cfg, QQ]); if (x) return x; }
      var r = { score: 0, max: 0, classement: [] };
      var somme = function (vs) { return vs.reduce(function (s, v) { return s + v; }, 0); };
      if (cfg.mode === 'profil') {
        var prof = cfg.profils || {}, ordre = Object.keys(prof), pts = {}, poss = {};
        ordre.forEach(function (k) { pts[k] = 0; poss[k] = 0; });
        QQ.forEach(function (q, n) {
          (R[n] || []).forEach(function (j) { var p = (q.options[j] || {}).p || {}; for (var k in p) pts[k] = (pts[k] || 0) + (+p[k] || 0); });
          var par = {};
          q.options.forEach(function (o) { var p = o.p || {}; for (var k in p) if (+p[k] > 0) (par[k] = par[k] || []).push(+p[k]); });
          for (var k in par) {
            var vs = par[k].sort(function (a, b) { return b - a; });
            poss[k] = (poss[k] || 0) + (q.multi ? somme(q.max ? vs.slice(0, q.max) : vs) : vs[0]);
          }
        });
        var ks = Object.keys(pts); ks.forEach(function (k) { if (ordre.indexOf(k) < 0) ordre.push(k); });
        var accord = cfg.pourcent === 'accord';
        var total = ks.reduce(function (s, k) { return s + Math.max(0, pts[k]); }, 0) || 1;
        var part = function (k) { return accord ? (poss[k] ? Math.max(0, pts[k]) / poss[k] : 0) : Math.max(0, pts[k]) / total; };
        ks.sort(function (a, b) { return (accord ? part(b) - part(a) : 0) || pts[b] - pts[a] || ordre.indexOf(a) - ordre.indexOf(b); });
        r.cle = ks[0]; r.points = pts;
        r.classement = ks.slice(0, cfg.n_classement || 3).map(function (k) {
          return { cle: k, nom: (prof[k] || {}).nom || k, pc: Math.min(100, Math.round(part(k) * 100)) };
        }).filter(function (c, n) { return n === 0 || c.pc > 0; });
        r.resultat = (prof[r.cle] || {}).nom || r.cle;
        r.score = Math.max(0, pts[r.cle] || 0); r.max = accord ? (poss[r.cle] || 0) : total;
        return r;
      }
      QQ.forEach(function (q, n) {
        var js = R[n] || [];
        if (cfg.mode === 'quiz') { r.max++; if (q.options[js[0]] && q.options[js[0]].ok) r.score++; return; }
        var vs = q.options.map(function (o) { return +o.v || 0; });
        if (q.multi) {
          var pos = vs.filter(function (v) { return v > 0; }).sort(function (a, b) { return b - a; });
          r.max += somme(q.max ? pos.slice(0, q.max) : pos);
        } else r.max += vs.length ? Math.max.apply(null, vs) : 0;
        js.forEach(function (j) { r.score += +(q.options[j] || {}).v || 0; });
      });
      var pal = (cfg.paliers || []).filter(function (p) { return r.score <= p.max; })[0] || (cfg.paliers || [])[(cfg.paliers || []).length - 1] || {};
      r.cle = pal.cle; r.resultat = pal.nom || (r.score + '/' + r.max);
      return r;
    }
    function remplace(s, r, html) {
      var v = function (x) { return x == null ? '' : String(x); };
      return String(s || '').split('{score}').join(v(r.score)).split('{max}').join(v(r.max)).split('{resultat}').join(html ? E(v(r.resultat)) : v(r.resultat));
    }

    // ───── résultat ─────
    function afficher(r, R, QQ) {
      clearTimeout(attente);
      el.barre.style.width = '100%';
      var tpl = null;
      chaque(root.querySelectorAll('template[data-r]'), function (t) { if (!tpl && t.getAttribute('data-r') === String(r.cle)) tpl = t; });
      tpl = tpl || root.querySelector('template[data-r]');
      var html = r.html || (tpl ? remplace(tpl.innerHTML, r, true) : '');
      ecrans.res.innerHTML = html + '<div class="ot-pc-fin"><button type="button" class="ot-btn2" data-refaire>' + E(M.t('refaire')) + '</button>'
        + (cfg.partage ? '<button type="button" class="ot-btn2" data-pc-partage>' + E(M.t('partager')) + '</button>' : '') + '</div>';
      var cl = ecrans.res.querySelector('[data-classement]');
      if (cl && r.classement && r.classement.length) {
        cl.innerHTML = '<ol class="ot-cl">' + r.classement.map(function (c) {
          return '<li><span>' + E(c.nom) + '</span><i><b style="width:' + (reduit ? c.pc : 0) + '%" data-v="' + c.pc + '"></b></i><em>' + c.pc + pourcent + '</em></li>';
        }).join('') + '</ol>';
        if (!reduit) requestAnimationFrame(function () { requestAnimationFrame(function () {
          chaque(cl.querySelectorAll('b[data-v]'), function (b, n) {
            b.style.transition = 'width 1.1s cubic-bezier(.2,.7,.3,1) ' + (0.2 + n * 0.14) + 's';
            b.style.width = b.getAttribute('data-v') + '%';
          });
        }); });
      }
      var rc = ecrans.res.querySelector('[data-recap]');
      if (rc && cfg.mode === 'quiz') {
        rc.innerHTML = QQ.map(function (q, n) {
          var bon = q.options.filter(function (o) { return o.ok; })[0] || {}, j = (R[n] || [])[0], ok = q.options[j] && q.options[j].ok;
          return '<li class="' + (ok ? 'bon' : 'faux') + '"><b>' + E(q.q) + '</b><span>' + E(bon.t || '') + '</span></li>';
        }).join('');
      }
      crochet('apres', [ecrans.res, r, R, QQ]);
      montre('res');
      anime(ecrans.res);
      try { ecrans.res.focus({ preventScroll: true }); } catch (e) {}
      vers(root, true);
      var pb = ecrans.res.querySelector('[data-pc-partage]');
      if (pb) pb.addEventListener('click', function () { M.partage({ texte: remplace(cfg.partage, r, false), titre: document.title }); });
      var rf = ecrans.res.querySelector('[data-refaire]');
      if (rf) rf.addEventListener('click', function () { Q = tirer(); rep = []; valides = {}; i = 0; question(); focusQ(); vers(ecrans.q, true); });
    }
    function fin() {
      var r = calcule(rep, Q);
      afficher(r, rep, Q);
      M.garde(cleDernier, { cle: r.cle, resultat: r.resultat, score: r.score, max: r.max, t: Date.now(), rep: rep.slice(0, Q.length), ids: Q.map(ident), lang: LANG });
      M.mesure('fin', { resultat: String(r.cle || '') });
    }

    // ───── gestes ─────
    el.opts.addEventListener('change', function (e) { if (e.target && e.target.name) choisis(+e.target.value); });
    el.opts.addEventListener('keydown', function (e) {
      clavier = true;   // flèches, espace : on choisit sans avancer
      if (e.key === 'Enter' && e.target && e.target.tagName === 'INPUT') { e.preventDefault(); if (!el.suite.hidden && !el.suite.disabled) suivante(); }
    });
    var pointeur = function () { clavier = false; };
    el.opts.addEventListener('pointerdown', pointeur);
    el.opts.addEventListener('mousedown', pointeur);
    el.opts.addEventListener('touchstart', pointeur, { passive: true });
    el.opts.addEventListener('click', function (e) {   // un clic sur la réponse déjà cochée avance aussi
      var lab = e.target.closest && e.target.closest('label');
      if (!lab || !Q[i] || Q[i].multi || cfg.mode === 'quiz') return;
      var inp = document.getElementById(lab.getAttribute('for'));
      if (inp && inp.checked && rep[i] && rep[i][0] === +inp.value) { e.preventDefault(); clavier = false; clearTimeout(attente); attente = setTimeout(suivante, 60); }
    });
    el.suite.addEventListener('click', function () { if (!el.suite.disabled) suivante(); });
    if (el.ret) el.ret.addEventListener('click', function () { if (i > 0) { i--; question(); focusQ(); vers(ecrans.q); } });
    var go = root.querySelector('[data-go]');
    if (go) go.addEventListener('click', function () { M.mesure('debut'); Q = tirer(); i = 0; rep = []; valides = {}; question(); focusQ(); vers(ecrans.q); });

    // dernier résultat gardé dans ce navigateur : rappel sur l'écran d'accueil, et « revoir » si la page le propose
    var cleDernier = (M.D.cle || 'pc') + '_dernier';
    var dernier = M.lit(cleDernier, null), rap = root.querySelector('[data-dernier]');
    function questionsDe(d) {   // les questions du dernier passage, retrouvées dans la banque (sinon null)
      if (!d || !d.ids || !d.rep || !d.ids.length) return null;
      var par = {}; BANQUE.forEach(function (q) { par[ident(q)] = q; });
      var QQ = d.ids.map(function (k) { return par[k]; });
      var ok = QQ.every(function (q, n) {
        var js = d.rep[n] || [];
        return q && js.length && js.every(function (j) { return j >= 0 && j < q.options.length; });
      });
      return ok ? QQ : null;
    }
    // le nom du dernier résultat dans la langue de la page : il a pu être obtenu sur la page d'une autre langue
    // (même clé de stockage pour fr, en et es) ; recalculé depuis les réponses, sinon le nom du profil, sinon rien
    function nomDernier(d) {
      var QQ = questionsDe(d);
      if (QQ) { try { var rr = calcule(d.rep, QQ); if (rr && rr.resultat) return rr.resultat; } catch (e) { /* ancien format */ } }
      var pf = (cfg.profils || {})[d.cle];
      if (pf && pf.nom) return pf.nom;
      return !d.lang || d.lang === LANG ? d.resultat : '';
    }
    var nomD = dernier && dernier.resultat ? nomDernier(dernier) : '';
    if (dernier && rap && nomD) {
      rap.textContent = M.t('dernier', { r: nomD });
      var QR = T.revoir ? questionsDe(dernier) : null;
      if (QR) {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'ot-pc-revoir'; b.textContent = T.revoir;
        b.style.cssText = 'margin:0 0 0 6px;padding:8px 6px;min-height:40px;border:0;background:none;color:var(--gold);font:inherit;font-weight:600;text-decoration:underline;text-underline-offset:3px;cursor:pointer';
        rap.appendChild(b);
        b.addEventListener('click', function () {
          Q = QR; rep = dernier.rep.slice(); valides = {}; rep.forEach(function (x, n) { valides[n] = true; }); i = Q.length - 1;
          var r = calcule(rep, Q);
          afficher(r, rep, Q);
          M.mesure('revoir', { resultat: String(r.cle || '') });
        });
      }
      rap.hidden = false;
    }
    root.classList.add('pret');
  }
  if (document.readyState === 'complete') init();
  else { document.addEventListener('DOMContentLoaded', init); window.addEventListener('load', init); }
})();
