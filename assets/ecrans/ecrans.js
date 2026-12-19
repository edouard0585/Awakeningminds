/* Écrans de l'application : familles de l'accueil et agrandissement. Sans ce fichier, la première famille reste visible. */
(function () {
  var mots = { fr: ['Fermer', 'Écran précédent', 'Écran suivant'], en: ['Close', 'Previous screen', 'Next screen'], es: ['Cerrar', 'Pantalla anterior', 'Pantalla siguiente'] };
  var M = mots[(document.documentElement.lang || 'fr').slice(0, 2)] || mots.fr;

  // Accueil : une famille à la fois (quatre écrans).
  var liste = document.getElementById('shots-list'), ch = document.querySelector('#shots .ec-ch');
  if (liste && ch) {
    var figs = [].slice.call(liste.querySelectorAll('.ec-f')), bts = [].slice.call(ch.querySelectorAll('button'));
    var choisir = function (th) {
      figs.forEach(function (f) { f.hidden = f.getAttribute('data-th') !== th; });
      bts.forEach(function (b) { var oui = b.getAttribute('data-th') === th; b.classList.toggle('on', oui); b.setAttribute('aria-pressed', oui ? 'true' : 'false'); });
    };
    ch.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      choisir(b.getAttribute('data-th'));
    });
  }

  // Toucher un écran l'ouvre en grand ; flèches, glisser du doigt et touche Échap.
  var d, img, titre, cap, note, suite = [], ou = 0, depart = null;
  function montrer(i) {
    if (!suite.length) return;
    ou = (i + suite.length) % suite.length;
    var b = suite[ou], p = b.querySelector('img'), f = b.parentNode.querySelector('figcaption');
    img.src = b.getAttribute('data-g'); img.alt = p.alt;
    titre.textContent = p.title; cap.textContent = f && f.querySelector('span') ? f.querySelector('span').textContent : '';
    var n = f && f.querySelector('.ec-bt'); note.textContent = n ? n.textContent : ''; note.hidden = !n;
  }
  function bouton(cls, signe, nom, agit) {
    var b = document.createElement('button'); b.type = 'button'; b.className = cls; b.textContent = signe; b.setAttribute('aria-label', nom);
    b.addEventListener('click', agit); return b;
  }
  function construire() {
    d = document.createElement('dialog'); d.className = 'ec-d';
    var f = document.createElement('figure'), c = document.createElement('figcaption');
    img = document.createElement('img'); img.width = 640; img.height = 1391; titre = document.createElement('b'); cap = document.createElement('span'); note = document.createElement('em'); note.className = 'ec-bt';
    c.appendChild(titre); c.appendChild(cap); c.appendChild(note); f.appendChild(img); f.appendChild(c);
    d.appendChild(bouton('ec-p', '‹', M[1], function () { montrer(ou - 1); })); d.appendChild(f);
    d.appendChild(bouton('ec-n', '›', M[2], function () { montrer(ou + 1); })); d.appendChild(bouton('ec-x', '×', M[0], function () { d.close(); }));
    d.addEventListener('click', function (e) { if (e.target === d || e.target === f) d.close(); });
    d.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') montrer(ou - 1); if (e.key === 'ArrowRight') montrer(ou + 1); });
    d.addEventListener('touchstart', function (e) { depart = e.touches.length === 1 ? e.touches[0].clientX : null; }, { passive: true });
    d.addEventListener('touchend', function (e) { if (depart === null) return; var x = e.changedTouches[0].clientX - depart; depart = null; if (Math.abs(x) > 50) montrer(ou + (x < 0 ? 1 : -1)); }, { passive: true });
    d.addEventListener('close', function () { document.documentElement.style.overflow = ''; if (suite[ou] && suite[ou].offsetParent) suite[ou].focus({ preventScroll: false }); });
    document.body.appendChild(d);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.ec-t'); if (!b) return;
    if (!window.HTMLDialogElement) { window.open(b.getAttribute('data-g')); return; }
    if (!d) construire();
    var boite = b.closest('.ec-g') || b.parentNode.parentNode;
    suite = [].slice.call(boite.querySelectorAll('.ec-t')).filter(function (x) { return x.offsetParent; });
    if (!suite.length) suite = [b];
    montrer(suite.indexOf(b)); document.documentElement.style.overflow = 'hidden'; d.showModal();
  });
})();
