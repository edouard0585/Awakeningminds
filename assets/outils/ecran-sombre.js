/* MeditaDream · écran sombre (12-12-2026), commun aux outils à séance : minuteur intégré des défis 7 et 14 jours,
   « Inspirer, expirer », exercice de respiration guidé. Même comportement que l'écran sombre du body scan
   (assets/outils/bodyscan/sombre.js, laissé tel quel) :
   - une case à cocher ou un interrupteur (role=switch), éteint par défaut, mémorisé dans ce navigateur (mdo_<cle>) ;
   - pendant la séance, après <delai> s sans geste, un voile noir couvre la page en 2,5 s ; la séance continue ;
   - un toucher, un clic, la molette ou une touche retire le voile, et ce premier geste ne fait rien d'autre (le voile le
     garde 600 ms, la touche n'atteint pas la page) ; pause et arrêt le retirent aussitôt, la fin en 3 s ;
   - une phrase discrète dit comment revenir, puis s'efface (textes sombre_t / sombre_s de la page s'ils existent).
   Rien n'est envoyé. Le style est posé ici une seule fois (<style id="md-voile-css">). Sans commun.js (window.MDO), la
   mémoire passe directement par localStorage (même clé mdo_<cle>) et la phrase vient des textes ci-dessous. En plein
   écran, le voile se pose dans l'élément affiché en plein écran (sinon il resterait invisible derrière).
   Emploi : var S = MDO_SOMBRE({ cle: 'dj_sombre', bouton: el, actif: function () { return …; }, delai: 8 });
            S.maj() à chaque changement (départ, pause, reprise, arrêt) ; S.fin() quand la séance se termine.
   12-12 : o.quand(couvert), facultatif, est appelé quand le voile se pose (true) et quand il se lève (false). */
(function () {
  'use strict';
  var TX = {
    fr: ['La séance continue.\nTouche l’écran pour le rallumer.', 'La séance continue.\nClique ou appuie sur une touche pour revenir.'],
    en: ['The session goes on.\nTap the screen to light it up again.', 'The session goes on.\nClick or press a key to come back.'],
    es: ['La sesión sigue.\nToca la pantalla para volver a encenderla.', 'La sesión sigue.\nHaz clic o pulsa una tecla para volver.']
  };
  var CSS = '.md-voile{position:fixed;inset:0;z-index:2147482000;display:flex;align-items:flex-end;justify-content:center;padding:0 24px 18vh;'
    + 'background:#000;opacity:0;pointer-events:none;touch-action:none;transition:opacity .45s ease}'
    + '.md-voile.on{opacity:1;pointer-events:auto;transition:opacity 2.5s ease}.md-voile.part{pointer-events:auto}'
    + '.md-voile p{max-width:30em;margin:0;text-align:center;white-space:pre-line;font-size:15px;line-height:1.6;color:rgba(243,217,164,.5);transition:opacity 2.5s ease}'
    + '.md-voile.vu p{opacity:0}';
  var RIEN = { maj: function () {}, fin: function () {}, couvert: function () { return false; }, on: function () { return false; } };

  window.MDO_SOMBRE = function (o) {
    var M = window.MDO || null, b = o && o.bouton;
    if (!b) return RIEN;
    var lang = ((M && M.lang) || document.documentElement.lang || 'fr').slice(0, 2), tx = TX[lang] || TX.en;
    var lit = function () { if (M) return M.lit(o.cle, false) === true; try { return JSON.parse(localStorage.getItem('mdo_' + o.cle)) === true; } catch (e) { return false; } };
    var garde = function (x) { if (M) { M.garde(o.cle, x); return; } try { localStorage.setItem('mdo_' + o.cle, JSON.stringify(x)); } catch (e) {} };
    var tactile = window.matchMedia && matchMedia('(hover: none)').matches;
    var coche = b.type === 'checkbox', on = lit(), delai = (o.delai || 8) * 1000;
    var T = 0, P = 0, H = 0, v = null;
    function texte() {
      var k = tactile ? 'sombre_t' : 'sombre_s', s = M ? M.t(k) : k;
      return s && s !== k ? s.replace(/([.!?]) /, '$1\n') : tx[tactile ? 0 : 1];
    }
    function actif() { try { return !!o.actif(); } catch (e) { return false; } }
    function couvert() { return !!v && v.classList.contains('on'); }
    // 19-12 : la page dit qu'elle est noire (classe md-noir) : l'app éteint alors aussi son titre et sa barre du haut
    function noir(x) { document.documentElement.classList.toggle('md-noir', x); }
    function voile() {
      if (v) return v;
      if (!document.getElementById('md-voile-css')) {
        var st = document.createElement('style'); st.id = 'md-voile-css'; st.textContent = CSS; document.head.appendChild(st);
      }
      v = document.createElement('div'); v.className = 'md-voile'; v.setAttribute('aria-hidden', 'true');
      var p = document.createElement('p'); p.textContent = texte(); v.appendChild(p);
      v.addEventListener('pointerdown', function (e) { e.preventDefault(); reveil(); });
      v.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation(); });
      v.addEventListener('wheel', function (e) { e.preventDefault(); reveil(); }, { passive: false });
      return v;
    }
    function couvre() {
      if (!on || !actif()) return;
      voile(); v.style.transitionDuration = ''; v.classList.remove('vu', 'part');
      var hote = document.fullscreenElement || document.webkitFullscreenElement || document.body;
      if (v.parentNode !== hote) hote.appendChild(v);
      void v.offsetWidth;   // la transition part de l'état visible
      v.classList.add('on'); noir(true);
      if (o.quand) try { o.quand(true); } catch (e) {}
      clearTimeout(H); H = setTimeout(function () { if (couvert()) v.classList.add('vu'); }, 7000);
    }
    function retire(lent) {
      clearTimeout(T); clearTimeout(H);
      if (!v) return;
      v.style.transitionDuration = lent ? '3s' : '';
      v.classList.remove('on'); noir(false);
      if (o.quand) try { o.quand(false); } catch (e) {}
    }
    function arme() { clearTimeout(T); if (on && actif()) T = setTimeout(couvre, delai); }
    function reveil() {
      if (!couvert()) { arme(); return; }
      retire(false);
      v.classList.add('part');
      clearTimeout(P); P = setTimeout(function () { if (v) v.classList.remove('part'); }, 600);
      arme();
    }
    window.addEventListener('keydown', function (e) {
      if (!couvert()) { if (on && actif()) arme(); return; }
      e.preventDefault(); e.stopPropagation(); reveil();
    }, true);
    ['pointerdown', 'wheel', 'scroll', 'touchstart'].forEach(function (n) {
      window.addEventListener(n, function () { if (!couvert() && on && actif()) arme(); }, { passive: true, capture: true });
    });
    function montre() { if (coche) b.checked = on; else b.setAttribute('aria-checked', on ? 'true' : 'false'); }
    b.addEventListener(coche ? 'change' : 'click', function () {
      on = coche ? b.checked : !on; garde(on); montre();
      if (on) arme(); else retire(false);
    });
    montre();
    return {
      maj: function () { if (actif()) arme(); else retire(false); },
      fin: function () { retire(true); },
      couvert: couvert,
      on: function () { return on; }
    };
  };
})();
