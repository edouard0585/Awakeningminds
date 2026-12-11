/* MeditaDream · partage d'une page ou d'un résultat (11-12-2026). Aucun traceur, aucun cookie : de simples liens vers les
   pages de partage des réseaux, ouverts seulement quand le visiteur clique.
   - Rangée « Partager » (posée par _tools/partage.py) : copie du lien, partage du téléphone quand il existe.
   - window.MDPartage.ouvre({titre, texte, url}) : feuille de partage (réseaux, e-mail, copie) pour les résultats des outils.
   - Mesure : événement « share » seulement si le visiteur a accepté la mesure d'audience (gtag n'existe qu'après « Accepter »). */
(function () {
  'use strict';
  var lang = (document.documentElement.getAttribute('lang') || 'fr').slice(0, 2);
  var L = {
    fr: { titre: 'Partager', sur: 'Partager sur ', mail: 'Envoyer par e-mail', copie: 'Copier le lien', ok: 'Lien copié', natif: 'Plus d’options', fermer: 'Fermer' },
    en: { titre: 'Share', sur: 'Share on ', mail: 'Send by email', copie: 'Copy link', ok: 'Link copied', natif: 'More options', fermer: 'Close' },
    es: { titre: 'Compartir', sur: 'Compartir en ', mail: 'Enviar por correo', copie: 'Copiar el enlace', ok: 'Enlace copiado', natif: 'Más opciones', fermer: 'Cerrar' }
  }[lang] || null;
  if (!L) return;
  var tactile = !!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches);

  function mesure(methode, quoi) {
    try { if (window.gtag) window.gtag('event', 'share', { method: methode, content_type: quoi || 'page', item_id: location.pathname }); } catch (e) {}
  }
  var okEl = null, okT = null;
  function ok(txt) {
    if (!okEl) { okEl = document.createElement('div'); okEl.className = 'pt-ok'; okEl.setAttribute('role', 'status'); okEl.setAttribute('aria-live', 'polite'); document.body.appendChild(okEl); }
    okEl.textContent = txt; okEl.classList.add('on');
    clearTimeout(okT); okT = setTimeout(function () { okEl.classList.remove('on'); }, 2400);
  }
  function copie(txt) {
    function secours() {
      var ta = document.createElement('textarea');
      ta.value = txt; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;top:-1000px;left:0;opacity:0';
      document.body.appendChild(ta); ta.select();
      var r = false; try { r = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta); return r;
    }
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(txt).then(function () { return true; }, function () { return secours(); });
    return Promise.resolve(secours());
  }
  function natif(o) {
    if (!navigator.share) return Promise.reject();
    return navigator.share({ title: o.titre || document.title, text: o.texte || '', url: o.url });
  }

  // ───────── rangée « Partager » des pages ─────────
  if (navigator.share) {
    var nl = document.querySelectorAll('[data-pt-natif-li]');
    for (var i = 0; i < nl.length; i++) nl[i].hidden = false;
  }
  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var lien = t.closest('[data-pt]');
    if (lien) { mesure(lien.getAttribute('data-pt'), lien.getAttribute('data-pt-quoi')); return; }
    var bloc = t.closest('.pt,.pt-fb');
    if (!bloc) return;
    var url = bloc.getAttribute('data-pt-url') || (location.origin + location.pathname);
    var txt = bloc.getAttribute('data-pt-texte') || '';
    if (t.closest('[data-pt-copie]')) {
      e.preventDefault();
      copie((txt ? txt + '\n' : '') + url).then(function (r) { ok(r ? (bloc.getAttribute('data-pt-ok') || L.ok) : url); });
      mesure('copie', bloc.getAttribute('data-pt-quoi'));
    } else if (t.closest('[data-pt-natif]')) {
      e.preventDefault();
      natif({ titre: bloc.getAttribute('data-pt-titre') || document.title, texte: txt, url: url }).catch(function () {});
      mesure('natif', bloc.getAttribute('data-pt-quoi'));
    }
  });

  // ───────── feuille de partage (résultats des outils) ─────────
  var RES = [
    ['facebook', 'Facebook', function (u) { return 'https://www.facebook.com/sharer/sharer.php?u=' + u; }],
    ['x', 'X', function (u, t) { return 'https://twitter.com/intent/tweet?text=' + t + '&url=' + u; }],
    ['linkedin', 'LinkedIn', function (u) { return 'https://www.linkedin.com/sharing/share-offsite/?url=' + u; }],
    ['whatsapp', 'WhatsApp', function (u, t) { return 'https://wa.me/?text=' + t + '%20' + u; }],
    ['telegram', 'Telegram', function (u, t) { return 'https://t.me/share/url?url=' + u + '&text=' + t; }]
  ];
  function svgDe(k) {
    var a = document.querySelector('.pt .pt-' + k + ' svg');
    return a ? a.outerHTML : '';
  }
  var feuille = null, retour = null;
  function ferme() {
    if (!feuille) return;
    feuille.hidden = true; document.removeEventListener('keydown', clavier);
    if (retour && retour.focus) { try { retour.focus(); } catch (e) {} }
  }
  function clavier(e) {
    if (e.key === 'Escape') { e.preventDefault(); ferme(); return; }
    if (e.key === 'Tab' && feuille) {
      var f = feuille.querySelectorAll('a,button'); if (!f.length) return;
      var p = f[0], d = f[f.length - 1];
      if (e.shiftKey && document.activeElement === p) { e.preventDefault(); d.focus(); }
      else if (!e.shiftKey && document.activeElement === d) { e.preventDefault(); p.focus(); }
    }
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ouvre(o) {
    o = o || {};
    var url = o.url || (location.origin + location.pathname);
    var texte = o.texte || o.titre || document.title;
    var u = encodeURIComponent(url), t = encodeURIComponent(texte);
    var lis = '';
    for (var i = 0; i < RES.length; i++) {
      var r = RES[i];
      lis += '<li><a class="pt-' + r[0] + '" href="' + esc(r[2](u, t)) + '" target="_blank" rel="noopener nofollow" data-pt="' + r[0] + '" data-pt-quoi="resultat" title="' +
        esc(L.sur + r[1]) + '" aria-label="' + esc(L.sur + r[1]) + '">' + svgDe(r[0]) + '</a></li>';
    }
    lis += '<li><a class="pt-mail" href="' + esc('mailto:?subject=' + encodeURIComponent(o.titre || document.title) + '&body=' + t + '%0A%0A' + u) + '" data-pt="email" data-pt-quoi="resultat" title="' +
      esc(L.mail) + '" aria-label="' + esc(L.mail) + '">' + svgDe('mail') + '</a></li>';
    lis += '<li><button type="button" class="pt-copie" data-pt-copie title="' + esc(L.copie) + '" aria-label="' + esc(L.copie) + '">' + svgDe('copie') + '</button></li>';
    if (navigator.share) lis += '<li><button type="button" class="pt-natif" data-pt-natif title="' + esc(L.natif) + '" aria-label="' + esc(L.natif) + '">' + svgDe('natif') + '</button></li>';
    if (!feuille) {
      feuille = document.createElement('div'); feuille.className = 'pt-f'; feuille.hidden = true;
      feuille.addEventListener('click', function (e) { if (e.target === feuille || (e.target.closest && e.target.closest('.pt-x0'))) ferme(); });
      document.body.appendChild(feuille);
    }
    feuille.innerHTML = '<div class="pt-fb" role="dialog" aria-modal="true" aria-labelledby="pt-fh" data-pt-quoi="resultat" data-pt-url="' + esc(url) +
      '" data-pt-titre="' + esc(o.titre || document.title) + '" data-pt-texte="' + esc(o.texte || '') + '" data-pt-ok="' + esc(L.ok) + '">' +
      '<button type="button" class="pt-x0" aria-label="' + esc(L.fermer) + '" title="' + esc(L.fermer) + '">×</button>' +
      '<h2 id="pt-fh">' + esc(L.titre) + '</h2>' + (o.texte ? '<p>' + esc(o.texte) + '</p>' : '') + '<ul class="pt-l">' + lis + '</ul></div>';
    retour = document.activeElement;
    feuille.hidden = false; document.addEventListener('keydown', clavier);
    var premier = feuille.querySelector('.pt-l a,.pt-l button'); if (premier) premier.focus();
  }
  // Sur téléphone, le partage du système (toutes les applications installées) ; ailleurs, la feuille de partage.
  function partage(o) {
    o = o || {};
    o.url = o.url || (location.origin + location.pathname);
    if (navigator.share && tactile) return natif(o).catch(function () {});
    ouvre(o); return Promise.resolve();
  }
  window.MDPartage = { ouvre: ouvre, partage: partage, copie: copie };
})();
