/* MeditaDream · rappel dans l'agenda (12-12-2026). Fabrique ici, dans le navigateur, un fichier .ics : rien n'est envoyé.
   MDO_RAPPEL.heure(min)   texte de l'heure dans la langue de la page (fr 22 h 10 et 8 h, en 10:10 PM, es 22:10)
   MDO_RAPPEL.ics(o)       o = { min (minutes depuis minuit ; 12-12 : ou une liste, un événement par heure), duree (min),
                           titre, texte, fichier, url (facultative, sinon l'adresse de la page) } : un rappel chaque jour à
                           cette heure locale (heure « flottante », sans fuseau), alerte à l'heure dite, premier rappel
                           aujourd'hui si l'heure n'est pas passée, sinon demain ; puis le fichier est proposé au visiteur.
   Format RFC 5545 : lignes de 75 octets au plus, fins de ligne CRLF, virgules et points-virgules échappés. */
(function () {
  'use strict';
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var lang = (document.documentElement.lang || 'fr').slice(0, 2);
  function heure(v) {
    v = ((Math.round(v) % 1440) + 1440) % 1440;
    var h = Math.floor(v / 60), m = v % 60;
    if (lang === 'en') return ((h % 12) || 12) + ':' + pad(m) + ' ' + (h < 12 ? 'AM' : 'PM');
    return lang === 'fr' ? h + '\u00a0h' + (m ? '\u00a0' + pad(m) : '') : h + ':' + pad(m);   // 12-12 : « 8 h », insécable
  }
  function texte(s) { return String(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n'); }
  function plie(l) {
    var out = '', n = 0, enc = window.TextEncoder ? new TextEncoder() : null;
    Array.from(l).forEach(function (ch) {
      var b = enc ? enc.encode(ch).length : (ch.charCodeAt(0) < 128 ? 1 : 3);
      if (n + b > 74) { out += '\r\n '; n = 1; }
      out += ch; n += b;
    });
    return out;
  }
  function ics(o) {
    var d = new Date(), c = null;
    var f8 = function (x) { return x.getFullYear() + pad(x.getMonth() + 1) + pad(x.getDate()) + 'T' + pad(x.getHours()) + pad(x.getMinutes()) + '00'; };
    var z = d.toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
    var url = o.url || location.origin + location.pathname, id = Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
    var L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//MeditaDream//Outils//' + lang.toUpperCase(), 'CALSCALE:GREGORIAN'];
    [].concat(o.min).forEach(function (x, i) {   // 12-12 : une heure, ou une liste d'heures (un événement chacune)
      var v = ((Math.round(x) % 1440) + 1440) % 1440;
      var e = new Date(d.getFullYear(), d.getMonth(), d.getDate(), Math.floor(v / 60), v % 60, 0);
      if (e <= d) e.setDate(e.getDate() + 1);
      if (!c || e < c) c = e;
      L.push('BEGIN:VEVENT', 'UID:' + id + (i ? '-' + i : '') + '@meditadream.com', 'DTSTAMP:' + z,
        'DTSTART:' + f8(e), 'DURATION:PT' + Math.max(5, Math.round(o.duree || 15)) + 'M', 'RRULE:FREQ=DAILY', 'SUMMARY:' + texte(o.titre),
        'DESCRIPTION:' + texte((o.texte ? o.texte + '\n' : '') + url), 'URL:' + url, 'TRANSP:TRANSPARENT',
        'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + texte(o.titre), 'TRIGGER:PT0M', 'END:VALARM', 'END:VEVENT');
    });
    L.push('END:VCALENDAR');
    var u = URL.createObjectURL(new Blob([L.map(plie).join('\r\n') + '\r\n'], { type: 'text/calendar;charset=utf-8' }));
    var a = document.createElement('a'); a.href = u; a.download = (o.fichier || 'rappel') + '.ics'; a.hidden = true;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(u); }, 15000);
    return c;
  }
  window.MDO_RAPPEL = { heure: heure, ics: ics };
})();
