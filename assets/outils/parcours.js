/* MeditaDream · outils en ligne : moteur des questionnaires (08-12-2026, revu le 09-12 et le 11-12). Aucune dépendance (sauf commun.js).
   Une page outil qui contient <div class="ot-pc" data-pc="CLE"> et une configuration dans MDO.D.parcours :
     mode        "profil" (on additionne des points par profil, le plus haut gagne),
                 "score" (on additionne des valeurs, un palier selon le total),
                 "quiz" (bonnes réponses comptées, explication après chaque réponse)
     questions   [{id, q, aide?, multi?, min?, max?, axe?, options: [{t, p: {profil: points}} | {t, v: valeur} | {t, ok: true}, tags?], expl?, savais?, court?}]
                 multi : plusieurs réponses ; min et max (facultatifs) bornent le nombre de réponses
                 axe : l'axe de la question (modes score et quiz) → sous-score r.axes[axe] = {score, max, pc}
                 tags : étiquettes d'une option (["ecrans", "soir"]), pour les conditions « tag:… » du bilan sur mesure
                 savais : un fait court (texte riche **gras**) montré après la réponse, dans une carte « Le savais-tu ? »
                 court : titre court de la notion dans « Ce que tu as appris » (facultatif)
     tirage      {n, graine: "semaine"} : n questions tirées de la banque, les mêmes pour tous pendant une semaine
                 (sans graine « semaine » : un nouveau tirage à chaque début)
     profils     {cle: {nom}}            (mode profil : noms pour le classement)
     pourcent    mode profil : "part" (défaut, la part de chaque profil dans le total des points) ou "accord" (les points du
                 profil sur les points qu'il pouvait obtenir ; le gagnant et le classement suivent alors ce pourcentage)
     paliers     [{max, cle, nom?}]      (modes score et quiz : le premier palier dont max ≥ total)
     partage     "texte du partage, avec {resultat} {score} {max}"
     n_classement  nombre de profils montrés dans le classement (3 par défaut ; un profil à 0 n'y figure pas)
     axes        {cle: {nom}}            (noms et ordre des sous-scores ; une question sans « axe » ne compte dans aucun)
   Les résultats sont déjà écrits dans la page : <template data-r="cle">…</template> (séances de l'app, liens, conseils).
   Dans un résultat : {score} {max} {resultat} sont remplacés ; <div data-classement></div> reçoit les barres du classement
   (mode profil), <div data-axes hidden></div> celles des sous-scores (même dessin ; data-axes="tri" : du plus haut au plus
   bas), <ol data-recap></ol> le corrigé (mode quiz), <div data-appris hidden></div> « Ce que tu as appris ».
   Bilan sur mesure (11-12) : tout élément d'un résultat qui porte data-si="condition" n'y reste que si la condition est vraie
   (réponses choisies, étiquettes, points d'une question, sous-scores, part d'un profil : voir atome()) ; un élément
   data-sinon ne reste que si aucun de ses voisins data-si n'est resté ; data-garde="N" sur une liste ne garde que ses N
   premiers enfants (écrire les conseils du plus important au moins important) ; un bloc data-si-bloc disparaît quand il
   ne contient plus aucun élément data-si ou data-sinon. En mode profil, r.pc donne la part de chaque profil et r.ordre le
   classement complet.
   18-12 : data-garde-une à côté de data-garde : deux éléments gardés ne s'appuient jamais sur la même question (« Ce que tes
   réponses disent ensemble » : deux phrases, quatre réponses différentes). <template data-bloc="X"> : un bloc écrit une seule
   fois dans la page, recopié dans tout résultat qui contient un élément data-bloc-ici="X" (conseils, liens, outils communs).
   Libellés facultatifs de la page (clé « t » de donnees(c)) : « voir_resultat » (bouton de la dernière question),
   « valider » (quiz au clavier : on choisit avec les flèches, puis on valide), « revoir » (bouton qui remontre le dernier
   résultat, à côté du rappel « Ton dernier résultat » de l'écran d'accueil), « savais_t », « appris_t », « appris_p »
   (libellés communs, qu'une page peut remplacer), « appris_plus » / « appris_moins » (bouton qui déplie une longue liste),
   « ta_rep » / « bonne_rep » (corrigé du quiz : « Ta réponse : {r} », « Bonne réponse : {r} »).
   Un outil peut changer le calcul ou le rendu : window.MDO_PC = {questions(cfg), resultat(reponses, cfg, Q),
   apres(el, r, reponses, Q, info), etape(i, reponses, Q)} — etape : appelée à chaque question affichée (i = son rang), pour un
   décor qui suit le parcours ; info.revoir vaut true quand apres() remontre le dernier résultat. Le moteur démarre au
   DOMContentLoaded : l'ordre des scripts de la page est indifférent.
   Mesure : MDO.mesure('debut'), MDO.mesure('fin', {resultat}), MDO.mesure('revoir', {resultat}).
   09-12 (agent questionnaires-profils) : au clavier, les flèches choisissent sans avancer (Entrée ou « Suivant » avance) ;
   « Suivant » visible sur une question déjà répondue ; une question de quiz déjà corrigée reste verrouillée ; maximum juste en
   mode score avec plusieurs réponses ; texte de partage sans entités HTML ; la question revient sous l'en-tête du site sur
   téléphone ; transitions douces (sauf « réduire les animations ») ; « % » collé en anglais ; dernier résultat revu d'un clic.
   11-12 (apprendre en répondant) : une question avec « savais » ouvre, après la réponse, une carte « Le savais-tu ? » sous les
   choix, et le parcours attend « Suivant » (plus d'avance automatique sur cette question ; réponses multiples : la carte vient
   après la validation). En quiz, la même carte porte le verdict, l'explication « expl » et le « savais ». Au résultat, la
   section « Ce que tu as appris » reprend les notions vues (dans [data-appris], sinon juste avant Recommencer / Partager) ;
   en quiz, le corrigé complet en tient lieu (ta réponse, la bonne, l'explication, le savais-tu). Une liste longue se replie.
   Bonne et mauvaise réponse enfin lisibles (la mauvaise restait aux couleurs du choix) avec ✓ et ✕. Les styles du moteur
   sont posés une fois dans la page par ce script (aucun fichier de plus).
   11-12 soir (icônes peintes, réponses qui parlent dans le bilan) :
   « ic » sur une question ou une option : une icône peinte, nom de fichier sans extension dans /assets/outils/icones/
   (q-<nom-parlant>.webp, 144 × 144, WebP qualité 80) ou chemin complet. PRÉSENTATION COMMUNE à tous les questionnaires du
   site (et aux outils qui l'imitent sans ce moteur) :
     icône de question : 72 px (60 px sous 480 px de large), centrée au-dessus du titre, sur un halo doré doux
       (radial-gradient de rgba(226,194,133,.18) vers transparent), sans bordure, dans un bloc aria-hidden,
       width/height posés, loading="lazy" sauf la première ; l'icône de la question suivante est chargée d'avance ;
     icône d'option (12-12, demande d'Edouard : une petite icône à côté de CHAQUE réponse, en lien avec elle) : 36 px
       (32 px sur téléphone), à gauche du texte, juste après la pastille de choix, aria-hidden ; fichier r-<nom>.webp
       72 × 72 et r-<nom>-3x.webp 96 × 96 (srcset 2x et 3x, posé ici pour tout nom r-*), un seul fichier par tableau
       quelle que soit la réponse qui l'emploie ;
     une échelle prend une série graduée, la même sur tout le site : galets empilés r-galets-1…4 (fréquence : jamais →
       très souvent), lunes r-lune-0…7 (quantité, durée, rang : nouvelle lune → pleine lune), pousse → arbre
       (expérience), petite bougie → grande flamme (énergie) ;
     dans une question, jamais deux fois la même icône ni l'icône de la question ; jamais une icône qui souffle la réponse
       d'un quiz (si le sens d'une réponse ne peut pas être montré, toute la question prend une famille neutre).
   « qc » sur une question : son libellé court, repris dans les pastilles de réponse du bilan (sinon « Ta réponse »).
   data-echo="N" dans un résultat : pose en tête de l'élément (ou dans son [data-echo-ici]) les réponses qui l'ont décidé,
   N au plus (2 par défaut). Sur un élément data-si : les réponses de sa propre condition ; sur un autre élément : celles
   de ses descendants data-si restés. Pastille = icône de l'option, sinon de la question + « qc » ou « Ta réponse » + la
   réponse entre guillemets. Seuls comptent les atomes qui nomment une réponse (tag:, o:, v:, rang: sur l'id d'une
   question), jamais « !… » ni « o:ID!= ». Corrigé du quiz : l'icône de chaque question, à droite.
   « icones » dans la configuration : { ic: description } dans la langue de la page (courte description de l'objet
   peint, outil.icones du JSON). Règle des images du site : chaque icône dessinée ici porte cette description en alt et
   en title ; aria-hidden la garde hors de la lecture vocale (elle double le titre ou la réponse).
   12-12 et 18-12 (méditations de fin de quiz, demande d'Edouard ; _tools/outils_ui/seances_quiz.py) :
   un résultat qui contient <div data-medis> (titre, <p data-medis-p>, <ul>) reçoit trois à cinq séances de l'app, prises dans
   <template data-medis-l> (chaque séance une fois dans la page : data-id, data-min, data-niv 0/1/2, data-o0 = ouverte dès
   le premier jour). « medis » dans la configuration :
     r  [[condition, clé, suite], …] : ce que dit une réponse, puis ses séances dans l'ordre écrit. La suite :
        « corps01=clé corps04 corpsc03=dormir+ chi04~ » ; « =clé » : cette phrase écrite, sinon la phrase composée « @clé » ;
        « + » : séance de sommeil ; « ~ » : séance qui réveille, gardée pour la journée. Forme longue admise :
        [[condition, [[id, clé, si?, 1 ou 2?], …]], …] (« si » : condition propre à une séance)
     b  {résultat: [clé, suite]} : les séances du style ou du profil nommé par le titre du bilan
     t  {clé: phrase « pourquoi »} ; a, s, j : phrase composée = la réponse (a[clé]) + j + ce que fait la séance (s[id])
     x  [[condition, « id id … », 1?], …] : une réponse écarte des séances ; 1 : au lit pour dormir, seules restent possibles les « ~ »
     min {q, v, p} : la question du temps, les minutes visées et [au moins, au plus] pour chaque option
     niv {q, v} : réponse → 0 première fois, 1, 2 pratique installée ; sans question, dans l'app, 5 séances terminées → 1, 20 → 2
     vise {résultat: minutes}, mix [[au moins, au plus], …] : quiz sans question de temps (une séance au moins dans chaque plage)
     h  {plus, moins, plus2, moins2, debut, jour, ferme} : la mention ajoutée à la phrase ; n 5, plancher 3, court 7
     nomme 1 : la séance du titre porte toujours sa phrase des bases (« Ton symbole est le lotus : … ») ; celle qui répond aussi à
       une réponse de la personne passe devant, puis l'ordre écrit
   Choix (medisChoix), dans cet ordre :
     1. une séance et une raison (le début de la phrase, jusqu'aux deux-points) ne servent qu'une fois par liste ;
     2. le style du titre se voit tout de suite : une de ses séances ouvre la liste, ou la suit quand une autre doit passer
        devant (une première fois commence court, même sans question de temps ; une séance de sommeil plus longue) ; aucune de
        cette durée : la plus proche ;
     3. le temps choisi : trois séances au moins, dont la première ; hors de ce temps, la phrase le dit ;
     4. ensuite les réponses, les plus fortes d'abord ; jamais de séance avancée sans pratique installée ;
     5. au lit pour dormir : rien qui réveille, sauf une séance au plus, en dernier, et sa phrase dit « dans la journée ».
   Dans l'app (pont v2, appels prudents) : MDO.seanceOuverte → les séances ouvertes d'abord, une séance fermée seulement s'il le
   faut, et sa phrase dit qu'elle s'ouvrira ; MDO.seancesApp → une séance déjà écoutée passe après les autres et porte « Déjà
   écoutée le 3 décembre » (aujourd'hui, hier) ; MDO.surSeancesApp → à chaque « mdo-seances », le choix, l'ordre et ces mentions
   sont refaits (Android : les séances arrivent parfois après le chargement). Hors de l'app, tout marche sans ces informations.
   <a data-medis-lien> dans un résultat : lien et titre de la première séance proposée (le premier pas du bilan) ;
   data-medis-cles="clé,clé" : la première proposée pour l'une de ces raisons ; sans séance, son bloc [data-medis-un] disparaît.
   « {r:ID} » dans une phrase (t) et <span data-rep="ID"> : la réponse donnée, dans les mots de la personne.
   Atome « cle:X » (toutes les conditions) : le résultat affiché est X.
   « exclus » dans la configuration (mode profil) : [[condition, profil], …], une réponse écarte un profil qui la contredit. */
(function () {
  'use strict';
  var parti = false;
  // libellés propres au moteur, absents des libellés communs (une page peut les remplacer dans sa clé « t »)
  var LIB = {
    fr: { appris_plus: 'Voir les {n} notions', appris_moins: 'Réduire la liste', eco: 'Ta réponse',
          vu: 'Déjà écoutée le {d}', vu_auj: 'Déjà écoutée aujourd’hui', vu_hier: 'Déjà écoutée hier',
          mois: ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'] },
    en: { appris_plus: 'See all {n} ideas', appris_moins: 'Show fewer', eco: 'Your answer',
          vu: 'You listened on {d}', vu_auj: 'You listened today', vu_hier: 'You listened yesterday',
          mois: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'] },
    es: { appris_plus: 'Ver las {n} ideas', appris_moins: 'Ver menos', eco: 'Tu respuesta',
          vu: 'Ya la escuchaste el {d}', vu_auj: 'Ya la escuchaste hoy', vu_hier: 'Ya la escuchaste ayer',
          mois: ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'] }
  };
  var CSS = [
    /* bonne et mauvaise réponse : plus fortes que l'état « coché » */
    '.ot-pc .ot-pc-opts input+label.bon,.ot-pc .ot-pc-opts input:checked+label.bon{border-color:#7fd1a6;background:rgba(127,209,166,.15)}',
    '.ot-pc .ot-pc-opts input+label.faux,.ot-pc .ot-pc-opts input:checked+label.faux{border-color:#e48a8a;background:rgba(228,138,138,.13)}',
    '.ot-pc .ot-pc-opts input+label.bon .ot-pc-c,.ot-pc .ot-pc-opts input:checked+label.bon .ot-pc-c{border-color:#7fd1a6;background:rgba(127,209,166,.22);box-shadow:none}',
    '.ot-pc .ot-pc-opts input+label.faux .ot-pc-c,.ot-pc .ot-pc-opts input:checked+label.faux .ot-pc-c{border-color:#e48a8a;background:rgba(228,138,138,.2);box-shadow:none}',
    '.ot-pc .ot-pc-opts label.bon .ot-pc-c::after,.ot-pc .ot-pc-opts label.faux .ot-pc-c::after{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font:700 12px/1 system-ui,sans-serif}',
    '.ot-pc .ot-pc-opts label.bon .ot-pc-c::after{content:"\\2713";color:#bff0d4}',
    '.ot-pc .ot-pc-opts label.faux .ot-pc-c::after{content:"\\2715";color:#ffd0d0}',
    /* carte « Le savais-tu ? » (et verdict du quiz) */
    '.ot-pc .ot-pc-sv{position:relative;margin:16px 0 0;padding:16px 18px;border-radius:18px;border:1px solid rgba(212,175,106,.4);',
    ' background:radial-gradient(130% 150% at 0% 0%,rgba(212,175,106,.14),rgba(212,175,106,.035) 55%,rgba(255,255,255,.015));',
    ' box-shadow:0 20px 44px -30px rgba(0,0,0,.95);font-size:15.5px;line-height:1.6;color:var(--ink);overflow-wrap:anywhere}',
    '.ot-pc .ot-pc-sv[hidden]{display:none}',
    '.ot-pc .ot-pc-sv p{margin:0}',
    '.ot-pc-sv-v{display:flex;align-items:center;gap:10px;margin:0 0 7px!important;font:600 15.5px/1.35 "Avenir Next","Segoe UI",system-ui,sans-serif;color:#fff7e8}',
    '.ot-pc-sv-v i{flex:none;display:flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;font:700 13px/1 system-ui,sans-serif}',
    '.ot-pc-sv-v.ok i{background:rgba(127,209,166,.2);color:#bff0d4;box-shadow:0 0 0 1px rgba(127,209,166,.55)}',
    '.ot-pc-sv-v.ko i{background:rgba(228,138,138,.18);color:#ffd0d0;box-shadow:0 0 0 1px rgba(228,138,138,.55)}',
    '.ot-pc-sv-x{color:var(--muted)}',
    '.ot-pc-sv strong{color:#fff7e8;font-weight:600}',
    '.ot-pc-sv-f{margin:12px 0 0;padding:12px 0 0;border-top:1px solid rgba(212,175,106,.24)}',
    '.ot-pc-sv-f:first-child{margin:0;padding:0;border:0}',
    '.ot-pc-sv-k{display:flex;align-items:center;gap:8px;margin:0 0 5px!important;font:600 11.5px/1.3 "Avenir Next","Segoe UI",system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}',
    '.ot-pc-sv-k svg{flex:none;width:15px;height:15px;filter:drop-shadow(0 0 5px rgba(243,217,164,.7))}',
    '.ot-pc-sv-t{color:var(--ink)}',
    /* « Ce que tu as appris » */
    '.ot-pc-ap{margin:26px 0 4px;padding:20px 20px 18px;border-radius:22px;border:1px solid rgba(212,175,106,.3);',
    ' background:radial-gradient(120% 90% at 0% 0%,rgba(212,175,106,.1),rgba(212,175,106,.02) 60%,rgba(255,255,255,.01))}',
    '.ot-pc-ap>.ot-r-t{display:flex;align-items:center;gap:9px;margin:0 0 6px}',
    '.ot-pc-ap>.ot-r-t svg{width:16px;height:16px;flex:none}',
    '.ot-pc-ap-p{margin:0 0 14px;font-size:14.5px;line-height:1.55;color:var(--muted)}',
    '.ot-pc-ap-l{list-style:none;margin:0;padding:0;display:grid;gap:10px;counter-reset:ap}',
    '.ot-pc-ap-l li{counter-increment:ap;position:relative;margin:0;padding:12px 14px 12px 50px;border-radius:16px;border:1px solid rgba(255,255,255,.08);',
    ' background:rgba(10,10,20,.32);font-size:15px;line-height:1.58;color:var(--ink);overflow-wrap:anywhere}',
    '.ot-pc-ap-l li::before{content:counter(ap);position:absolute;left:13px;top:12px;width:25px;height:25px;border-radius:50%;display:flex;align-items:center;justify-content:center;',
    ' font:600 12.5px/1 "Avenir Next","Segoe UI",system-ui,sans-serif;color:#1a1830;background:linear-gradient(180deg,#F3D9A4,#D4AF6A);box-shadow:0 0 12px -2px rgba(243,217,164,.55)}',
    '.ot-pc-ap-l li[hidden]{display:none}',
    '.ot-pc-ap-l b{display:block;margin:0 0 2px;font-weight:600;color:#fff7e8}',
    '.ot-pc-ap-l strong{color:#fff7e8;font-weight:600}',
    '.ot-pc-ap-l li:focus{outline:none}.ot-pc-ap-l li:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}',
    '@media(min-width:720px){.ot-pc-ap-l{grid-template-columns:repeat(2,minmax(0,1fr))}}',
    /* corrigé du quiz (mode quiz) */
    '.ot-pc .ot-recap li{overflow-wrap:anywhere}',
    '.ot-pc .ot-recap li[hidden]{display:none}',
    '.ot-pc .ot-recap li:focus{outline:none}.ot-pc .ot-recap li:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}',
    '.ot-pc .ot-recap .ot-pc-rc-m{margin-top:3px;color:#ffc9c9}',
    '.ot-pc .ot-recap .ot-pc-rc-b{margin-top:3px;color:#bff0d4}',
    '.ot-pc .ot-recap .ot-pc-rc-x{margin-top:7px;font-size:14.5px;line-height:1.58;color:var(--muted)}',
    '.ot-pc .ot-recap .ot-pc-rc-f{margin-top:9px;padding:9px 12px 10px;border-radius:12px;border:1px solid rgba(212,175,106,.26);background:rgba(212,175,106,.07);font-size:14.5px;line-height:1.58;color:var(--ink)}',
    '.ot-pc .ot-recap .ot-pc-rc-f i{display:block;margin:0 0 3px;font:600 10.5px/1.3 "Avenir Next","Segoe UI",system-ui,sans-serif;font-style:normal;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}',
    '.ot-pc .ot-recap strong{color:#fff7e8;font-weight:600}',
    /* bouton qui déplie une longue liste */
    '.ot-pc-plus{display:inline-flex;align-items:center;gap:10px;min-height:44px;margin:12px 0 0;padding:10px 18px;border-radius:99px;border:1px solid rgba(212,175,106,.55);',
    ' background:rgba(212,175,106,.05);color:var(--gold);font:600 14.5px/1.2 "Avenir Next","Segoe UI",system-ui,sans-serif;cursor:pointer;-webkit-tap-highlight-color:transparent}',
    '@media(hover:hover) and (pointer:fine){.ot-pc-plus:hover{background:rgba(212,175,106,.12)}}',
    '.ot-pc-plus:focus-visible{outline:2px solid #F3D9A4;outline-offset:2px}',
    '.ot-pc-plus::after{content:"";width:7px;height:7px;border:solid currentColor;border-width:0 2px 2px 0;transform:translateY(-2px) rotate(45deg);transition:transform .2s}',
    '.ot-pc-plus[aria-expanded=true]::after{transform:translateY(2px) rotate(-135deg)}',
    '@media(prefers-reduced-motion:reduce){.ot-pc-plus::after{transition:none}}',
    /* icône peinte de la question : centrée au-dessus du titre, sur un halo doré doux */
    '.ot-pc-ic{position:relative;display:flex;justify-content:center;margin:18px 0 -4px;pointer-events:none}',
    '.ot-pc-ic[hidden]{display:none}',
    '.ot-pc-ic::before{content:"";position:absolute;left:50%;top:50%;width:128px;height:128px;margin:-64px 0 0 -64px;border-radius:50%;',
    ' background:radial-gradient(circle closest-side,rgba(226,194,133,.18),rgba(226,194,133,0))}',
    '.ot-pc-ic img{position:relative;display:block;width:72px;height:72px;margin:0;border:0;object-fit:contain;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))}',
    '@media(max-width:479.98px){.ot-pc-ic{margin-top:14px}.ot-pc-ic::before{width:108px;height:108px;margin:-54px 0 0 -54px}.ot-pc-ic img{width:60px;height:60px}}',
    /* icône d'option : après la pastille de choix, à gauche du texte */
    '.ot-pc-opts .ot-pc-oi{flex:none;display:block;width:36px;height:36px;margin:-4px 0;border:0;object-fit:contain;filter:drop-shadow(0 3px 5px rgba(0,0,0,.45))}',
    '.ot-pc-opts.ic label{gap:12px}',
    '@media(max-width:479.98px){.ot-pc-opts .ot-pc-oi{width:32px;height:32px}.ot-pc-opts.ic label{gap:10px}}',
    /* pastilles de réponse dans le bilan (data-echo) */
    '.ot-pc-ecos{display:flex;flex-wrap:wrap;gap:6px 8px;margin:0 0 9px;padding:0;text-indent:0}',
    '.ot-pc-eco{display:inline-flex;align-items:center;gap:8px;max-width:100%;min-height:34px;box-sizing:border-box;padding:3px 14px 3px 4px;border-radius:20px;',
    ' border:1px solid rgba(212,175,106,.34);background:rgba(212,175,106,.075);font:500 13.5px/1.35 "Avenir Next","Segoe UI",system-ui,sans-serif;color:var(--ink);overflow-wrap:anywhere}',
    '.ot-pc-eco.sans{padding-left:14px}',
    '.ot-pc-eco img{flex:none;display:block;width:28px;height:28px;margin:0;border:0;object-fit:contain}',
    '.ot-pc-eco i{font-style:normal;font-weight:600;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);margin:0 7px 0 0}',
    /* corrigé du quiz : l'icône de la question, à droite */
    '.ot-pc .ot-recap li.ic{padding-right:60px;min-height:58px;box-sizing:border-box}',
    '.ot-pc .ot-recap .ot-pc-rc-i{position:absolute;right:11px;top:9px;width:38px;height:38px;margin:0;border:0;object-fit:contain}',
    /* méditations de fin de quiz (data-medis) : la phrase qui reprend tes réponses, « Déjà écoutée » dans l'app */
    '.ot-pc-md[hidden],.ot-pc-md-p[hidden],.ot-pc-pas[hidden]{display:none}',
    '.ot-pc-pas{margin:18px 0 8px;padding:13px 16px 14px;border-radius:16px;border:1px solid rgba(var(--acc-rgb),.38);background:rgba(var(--acc-rgb),.08)}',
    '.ot-pc-pas .ot-r-t{margin:0 0 5px}',
    '.ot-pc-pas p:not(.ot-r-t){margin:0;font-size:16.5px;line-height:1.55}',
    '.ot-pc-pas a{color:var(--accc);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:1px}',
    '.ot-pc-md-p{margin:-3px 0 12px;font-size:14.5px;line-height:1.5;color:var(--muted)}',
    '.ot-pc-md .ot-med a{align-items:start}',
    '.ot-pc-md .ot-med .ot-pc-pq{margin-top:5px;font-size:14px;line-height:1.5;color:var(--ink)}',
    '.ot-pc-md .ot-med .ot-pc-pq:empty{display:none}',
    '.ot-pc-md .ot-med .ot-pc-vu{display:flex;align-items:center;gap:7px;margin-top:7px;font:600 12px/1.3 "Avenir Next","Segoe UI",system-ui,sans-serif;letter-spacing:.02em;color:var(--gold)}',
    '.ot-pc-md .ot-med .ot-pc-vu[hidden]{display:none}',
    '.ot-pc-md .ot-med .ot-pc-vu::before{content:"\\2713";flex:none;display:flex;align-items:center;justify-content:center;width:17px;height:17px;border-radius:50%;',
    ' font:700 10px/1 system-ui,sans-serif;color:#1a1830;background:linear-gradient(180deg,#F3D9A4,#D4AF6A)}'
  ].join('\n');
  function styles() {
    if (document.getElementById('ot-pc-css')) return;
    var s = document.createElement('style'); s.id = 'ot-pc-css'; s.textContent = CSS;
    var h = document.head || document.documentElement, x = h.querySelector('style,link[rel="stylesheet"]');
    h.insertBefore(s, x || null);   // en tête : les styles du site et de l'outil peuvent les ajuster
  }
  var ETOILE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 1.8l2.1 7.1 7.1 2.1-7.1 2.1L12 20.2l-2.1-7.1L2.8 11l7.1-2.1z"/></svg>';

  function init() {
    if (parti) return; parti = true;
    var M = window.MDO; if (!M) return;
    var root = document.querySelector('[data-pc]'); if (!root) return;
    var cfg = M.D.parcours || {}; var H = window.MDO_PC || {}; var T = M.D.t || {};
    var LANG = (document.documentElement.getAttribute('lang') || '').slice(0, 2);
    var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
    var riche = function (s) { return E(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>'); };   // texte court : **gras** seulement
    var $ = function (s) { return root.querySelector(s); };
    var chaque = function (xs, f) { Array.prototype.forEach.call(xs, f); };
    var ecrans = { intro: $('[data-ecran=intro]'), q: $('[data-ecran=q]'), res: $('[data-ecran=res]') };
    var el = {
      n: $('.ot-pc-n b'), tot: $('.ot-pc-n i'), barre: $('.ot-pc-barre i'), quest: $('.ot-pc-quest'), aide: $('.ot-pc-aide'),
      opts: $('.ot-pc-opts'), expl: $('.ot-pc-expl'), suite: $('[data-suite]'), ret: $('[data-ret]'), champ: $('.ot-pc-q fieldset')
    };
    if (!ecrans.q || !ecrans.res || !el.opts || !el.suite || !el.expl) return;
    styles();
    el.expl.setAttribute('aria-live', 'polite'); el.expl.setAttribute('aria-atomic', 'true');
    var reduit = !!M.reduit, pourcent = M.lang === 'en' ? '%' : ' %', uid = 0;
    var LB = LIB[LANG] || LIB[M.lang] || LIB.fr;
    var lib = function (k, v) {   // libellé de la page, sinon celui du moteur
      var s = T[k] != null ? String(T[k]) : String(LB[k] || '');
      if (v) for (var x in v) if (Object.prototype.hasOwnProperty.call(v, x)) s = s.split('{' + x + '}').join(v[x]);
      return s;
    };
    var crochet = function (nom, args) {
      if (!H[nom]) return undefined;
      try { return H[nom].apply(H, args); } catch (e) { if (window.console) console.error('MDO_PC.' + nom, e); return undefined; }
    };
    // icônes peintes (« ic ») : nom court → /assets/outils/icones/<nom>.webp ; un chemin complet reste tel quel
    var src = function (s) { s = String(s || ''); return !s ? '' : s.indexOf('/') >= 0 ? s : '/assets/outils/icones/' + s + (/\.[a-z0-9]+$/i.test(s) ? '' : '.webp'); };
    // icônes de réponse r-* : le fichier de 72 px sert en 1x et 2x, celui de 96 px (-3x) en 3x (32 px × 3 sur téléphone)
    var jeu = function (s) { s = String(s || ''); return /^r-[a-z0-9-]+$/.test(s) ? src(s) + ' 2x, ' + src(s + '-3x') + ' 3x' : ''; };
    var srcset = function (s) { var j = jeu(s); return j ? ' srcset="' + E(j) + '"' : ''; };
    var guillemets = function (s) { return LANG === 'en' ? '“' + s + '”' : LANG === 'es' ? '«' + s + '»' : '« ' + s + ' »'; };
    // description de l'objet peint (cfg.icones, dans la langue de la page) : en alt et en title, règle des images du site
    var DSC = cfg.icones || {};
    var decrit = function (s) { var d = E(DSC[s] || ''); return ' alt="' + d + '"' + (d ? ' title="' + d + '"' : ''); };
    var icq = document.createElement('div');   // l'icône de la question, au-dessus du titre
    icq.className = 'ot-pc-ic'; icq.setAttribute('aria-hidden', 'true'); icq.hidden = true;
    if (el.champ && el.champ.parentNode) el.champ.parentNode.insertBefore(icq, el.champ);
    function precharge(q) {   // les icônes d'une question à venir, chargées d'avance (le changement de question reste net)
      if (!q) return;
      [q.ic].concat((q.options || []).map(function (o) { return o && o.ic; })).forEach(function (s) {
        if (!s) return;
        var im = new Image(); im.decoding = 'async'; if (jeu(s)) im.srcset = jeu(s); im.src = src(s);
      });
    }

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
    var i = 0, rep = [], valides = {}, vus = {}, verrou = false, clavier = false, attente = 0;

    // ───── affichage ─────
    function montre(nom) { for (var k in ecrans) if (ecrans[k]) ecrans[k].hidden = k !== nom; }
    function anime(x, duree, delai) {
      if (reduit || !x || !x.animate) return;
      try { x.animate([{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'none' }], { duration: duree || 320, delay: delai || 0, easing: 'cubic-bezier(.2,.7,.3,1)', fill: 'backwards' }); } catch (e) {}
    }
    function marge() {   // hauteur de l'en-tête collant du site
      var h = document.querySelector('header'), p = h && window.getComputedStyle(h).position;
      return (p === 'sticky' || p === 'fixed' ? h.getBoundingClientRect().height : 0) + 14;
    }
    function defile(y) { try { window.scrollTo({ top: Math.max(0, y), behavior: reduit ? 'auto' : 'smooth' }); } catch (e) { window.scrollTo(0, Math.max(0, y)); } }
    function vers(x, loin) {   // remet le haut de x sous l'en-tête s'il est sorti de l'écran (ou, si « loin », trop bas)
      if (!x) return;
      var m = marge(), haut = x.getBoundingClientRect().top;
      if (haut < m || (loin && haut > window.innerHeight * 0.6)) defile((window.pageYOffset || document.documentElement.scrollTop) + haut - m);
    }
    function devoile() {   // téléphone : la carte et « Suivant » entrent dans l'écran, sans pousser la carte sous l'en-tête
      if (ecrans.q.hidden || el.expl.hidden) return;
      var bas = (el.suite.hidden ? el.expl : el.suite).getBoundingClientRect().bottom, H2 = window.innerHeight || document.documentElement.clientHeight;
      if (bas <= H2 - 12) return;
      var d = Math.min(bas - H2 + 20, el.expl.getBoundingClientRect().top - marge());
      if (d > 4) defile((window.pageYOffset || document.documentElement.scrollTop) + d);
    }
    function focusQ() { try { el.quest.focus({ preventScroll: true }); } catch (e) {} }
    function minimum(q) { return Math.max(1, +q.min || 1); }
    function aCarte(q) { return cfg.mode !== 'quiz' && !!(q && q.savais); }   // hors quiz : la carte « Le savais-tu ? » (en quiz : corrige())
    function libelle() {
      var q = Q[i];
      if (cfg.mode === 'quiz' && !q.multi && !verrou) return T.valider || M.t('suivant');
      if (q.multi && aCarte(q) && !vus[i]) return T.valider || M.t('suivant');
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
    // la carte d'apprentissage, sous les choix : verdict et explication (quiz), puis « Le savais-tu ? »
    function carte(q, verdict, doux) {   // verdict : null hors quiz, sinon true (bonne réponse) ou false
      var h = '';
      if (verdict != null) {
        h += '<p class="ot-pc-sv-v ' + (verdict ? 'ok' : 'ko') + '"><i aria-hidden="true">' + (verdict ? '✓' : '✕') + '</i><b>'
          + E(verdict ? M.t('bravo') : M.t('presque')) + '</b></p>' + (q.expl ? '<p class="ot-pc-sv-x">' + riche(q.expl) + '</p>' : '');
      }
      if (q.savais) h += '<div class="ot-pc-sv-f"><p class="ot-pc-sv-k">' + ETOILE + '<span>' + E(M.t('savais_t')) + '</span></p><p class="ot-pc-sv-t">' + riche(q.savais) + '</p></div>';
      el.expl.className = 'ot-pc-expl ot-pc-sv';
      el.expl.hidden = !h;
      el.expl.innerHTML = h;   // après l'avoir montrée : le lecteur d'écran l'annonce
      if (!h || !doux) return;
      if (!reduit && el.expl.animate) {
        try {
          el.expl.animate([{ opacity: 0, transform: 'translateY(8px) scale(.985)' }, { opacity: 1, transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.2,.7,.3,1)' });
          var et = el.expl.querySelector('.ot-pc-sv-k svg');
          if (et) et.animate([{ opacity: 0, transform: 'scale(.3) rotate(-40deg)' }, { opacity: 1, transform: 'scale(1.3) rotate(10deg)', offset: 0.6 }, { opacity: 1, transform: 'none' }], { duration: 760, delay: 120, easing: 'ease-out', fill: 'backwards' });
        } catch (e) {}
      }
      setTimeout(devoile, 40);   // (pas de requestAnimationFrame : il ne tourne pas dans un onglet en arrière-plan)
    }
    function question() {
      clearTimeout(attente); verrou = false; clavier = false;
      var q = Q[i]; if (!q) return;
      var multi = !!q.multi, nom = 'pc-' + i, deja = rep[i] || [];
      el.n.textContent = i + 1; if (el.tot) el.tot.textContent = Q.length;
      el.barre.style.width = (i / Q.length * 100) + '%';
      el.quest.textContent = q.q;
      if (q.ic) {
        icq.innerHTML = '<img src="' + E(src(q.ic)) + '"' + decrit(q.ic) + ' width="72" height="72" decoding="async"' + (i ? ' loading="lazy"' : '') + '>';
        icq.hidden = false;
        if (!reduit && icq.firstChild.animate) {
          try { icq.firstChild.animate([{ opacity: 0, transform: 'scale(.84)' }, { opacity: 1, transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.2,.7,.3,1)' }); } catch (e) {}
        }
      } else { icq.innerHTML = ''; icq.hidden = true; }
      precharge(Q[i + 1]);
      if (el.aide) { el.aide.textContent = q.aide || ''; el.aide.hidden = !q.aide; }
      if (el.ret) el.ret.hidden = i === 0;
      el.expl.hidden = true; el.expl.innerHTML = '';
      var avecIc = q.options.some(function (o) { return o.ic; });
      el.opts.innerHTML = q.options.map(function (o, j) {
        var id = nom + '-' + j, coche = deja.indexOf(j) >= 0 ? ' checked' : '';
        return '<input type="' + (multi ? 'checkbox' : 'radio') + '" name="' + nom + '" id="' + id + '" value="' + j + '"' + coche + '>'
          + '<label for="' + id + '"><span class="ot-pc-c" aria-hidden="true"></span>'
          + (o.ic ? '<img class="ot-pc-oi" src="' + E(src(o.ic)) + '"' + srcset(o.ic) + decrit(o.ic) + ' aria-hidden="true" width="36" height="36" decoding="async">' : '')
          + '<span>' + E(o.t) + '</span></label>';
      }).join('');
      // deux colonnes quand les réponses sont courtes (un peu plus courtes quand elles portent une icône)
      el.opts.className = 'ot-pc-opts' + (avecIc ? ' ic' : '') + (q.options.length > 4 && !q.options.some(function (o) { return String(o.t).length > (avecIc ? 30 : 34); }) ? ' deux' : '');
      if (cfg.mode === 'quiz' && !multi && deja.length && valides[i]) corrige(deja[0], true);   // déjà corrigée : elle reste verrouillée
      else {
        if (aCarte(q) && vus[i] && deja.length) carte(q, null, false);   // carte déjà lue : elle revient telle quelle
        etatSuite();
      }
      montre('q');
      anime(el.champ);
      crochet('etape', [i, rep, Q]);
    }
    function corrige(j, revue) {   // quiz : bonne réponse en vert, la tienne en rouge si elle diffère, puis la carte
      var q = Q[i]; verrou = true; valides[i] = true;
      var bon = -1; q.options.forEach(function (o, k) { if (o.ok) bon = k; });
      var labels = el.opts.querySelectorAll('label');
      chaque(el.opts.querySelectorAll('input'), function (x) { x.disabled = true; });
      if (labels[bon]) labels[bon].classList.add('bon');
      if (j !== bon && labels[j]) labels[j].classList.add('faux');
      el.suite.hidden = false; el.suite.disabled = false; el.suite.textContent = libelle();
      carte(q, j === bon, !revue);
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
      if (aCarte(q)) {   // la carte s'ouvre, et le parcours attend « Suivant » (au clavier : Entrée)
        clearTimeout(attente);
        etatSuite();
        if (!vus[i]) { vus[i] = true; carte(q, null, true); }
        return;
      }
      if (clavier) { etatSuite(); return; }   // au clavier : on choisit, puis Entrée ou « Suivant »
      clearTimeout(attente); attente = setTimeout(suivante, reduit ? 60 : 280);
    }
    function suivante() {
      clearTimeout(attente);
      var q = Q[i], n = (rep[i] || []).length;
      if (ecrans.q.hidden) return;   // résultat déjà affiché : un minuteur ou un clic en retard n'y touche plus
      if (!q || !n || (q.multi && n < minimum(q))) return;   // jamais sans réponse
      if (cfg.mode === 'quiz' && !q.multi && !verrou) { corrige(rep[i][0]); return; }
      if (aCarte(q) && !vus[i]) { vus[i] = true; etatSuite(); carte(q, null, true); return; }   // réponses multiples : la carte après la validation
      if (i < Q.length - 1) { i++; question(); focusQ(); vers(ecrans.q); }
      else fin();
    }

    // ───── calcul ─────
    var somme = function (vs) { return vs.reduce(function (s, v) { return s + v; }, 0); };
    function calcule(R, QQ) {   // le résultat (calcul du moteur ou du crochet), puis les sous-scores par axe s'il y en a
      var r = calcule0(R, QQ);
      if (r && !r.axes) { var ax = axesDe(R, QQ); if (ax) r.axes = ax; }
      return r;
    }
    function maxQ(q) {   // meilleur total possible d'une question (modes score et quiz)
      if (cfg.mode === 'quiz') return 1;
      var vs = q.options.map(function (o) { return +o.v || 0; });
      if (q.multi) { var pos = vs.filter(function (v) { return v > 0; }).sort(function (a, b) { return b - a; }); return somme(q.max ? pos.slice(0, q.max) : pos); }
      return vs.length ? Math.max.apply(null, vs) : 0;
    }
    function valeurQ(q, js) {   // points d'une réponse (mode quiz : 1 si elle est juste)
      if (cfg.mode === 'quiz') return q.options[(js || [])[0]] && q.options[js[0]].ok ? 1 : 0;
      return somme((js || []).map(function (j) { return +(q.options[j] || {}).v || 0; }));
    }
    function axesDe(R, QQ) {   // sous-scores : chaque question « axe » ajoute ses points à son axe → {cle: {score, max, pc}}
      if (cfg.mode === 'profil') return null;   // en mode profil, les profils sont déjà les axes (r.pc)
      var A = cfg.axes || {}, ordre = Object.keys(A), x = {}, out = null;
      QQ.forEach(function (q, n) {
        if (!q || !q.axe) return;
        var k = String(q.axe);
        if (!x[k]) { x[k] = { score: 0, max: 0 }; if (ordre.indexOf(k) < 0) ordre.push(k); }
        x[k].score += valeurQ(q, R[n]); x[k].max += maxQ(q);
      });
      ordre.forEach(function (k) {
        if (!x[k]) return;
        x[k].pc = x[k].max > 0 ? Math.min(100, Math.round(Math.max(0, x[k].score) / x[k].max * 100)) : 0;
        (out = out || {})[k] = x[k];
      });
      return out;
    }
    function calcule0(R, QQ) {
      if (H.resultat) { var x = crochet('resultat', [R, cfg, QQ]); if (x) return x; }
      var r = { score: 0, max: 0, classement: [] };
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
        if (cfg.exclus) {   // 18-12 : une réponse écarte un profil qui la contredit ([[condition, profil], …]) : il passe à la fin
          var hors = cfg.exclus.filter(function (x) { return vrai(x[0], r, R, QQ); }).map(function (x) { return x[1]; });
          var reste = ks.filter(function (k) { return hors.indexOf(k) < 0; });
          if (reste.length) ks = reste.concat(ks.filter(function (k) { return hors.indexOf(k) >= 0; }));
        }
        r.cle = ks[0]; r.points = pts; r.ordre = ks.slice(); r.pc = {};
        ks.forEach(function (k) { r.pc[k] = Math.min(100, Math.round(part(k) * 100)); });
        r.classement = ks.slice(0, cfg.n_classement || 3).map(function (k) {
          return { cle: k, nom: (prof[k] || {}).nom || k, pc: Math.min(100, Math.round(part(k) * 100)) };
        }).filter(function (c, n) { return n === 0 || c.pc > 0; });
        r.resultat = (prof[r.cle] || {}).nom || r.cle;
        r.score = Math.max(0, pts[r.cle] || 0); r.max = accord ? (poss[r.cle] || 0) : total;
        return r;
      }
      QQ.forEach(function (q, n) { r.max += maxQ(q); r.score += valeurQ(q, R[n]); });
      var pal = (cfg.paliers || []).filter(function (p) { return r.score <= p.max; })[0] || (cfg.paliers || [])[(cfg.paliers || []).length - 1] || {};
      r.cle = pal.cle; r.resultat = pal.nom || (r.score + '/' + r.max);
      return r;
    }
    function remplace(s, r, html) {
      var v = function (x) { return x == null ? '' : String(x); };
      return String(s || '').split('{score}').join(v(r.score)).split('{max}').join(v(r.max)).split('{resultat}').join(html ? E(v(r.resultat)) : v(r.resultat));
    }

    // ───── bilan sur mesure : un contenu du résultat ne reste que si sa condition data-si est vraie ─────
    // « a & b » : les deux ; « a | b » : l'un ou l'autre (le & lie plus fort) ; « !a » : le contraire. Atomes :
    //   tag:X            une réponse choisie porte l'étiquette X (option {t, tags: ['X']})
    //   o:ID=2 / o:ID=0,3 / o:ID!=1   réponse(s) choisie(s) à la question ID (rang de l'option dans la configuration, à partir de 0)
    //   v:ID>=2          points de la réponse à la question ID (somme des « v » ; mode quiz : 1 si juste)
    //   axe:X>=60        sous-score de l'axe X, en % (questions « axe »)
    //   p:X>=40          part du profil X, en % comme dans le classement (mode profil)
    //   rang:X<=2        place du profil X dans le classement complet (1 = le profil du résultat)
    //   score>=12 / pc>=50   total, ou total en % du maximum
    // Opérateurs : >= <= > < = !=. Une condition illisible vaut « faux » (avertissement dans la console).
    function pcDe(r, k) {
      if (r.pc && r.pc[k] != null) return +r.pc[k];
      if (r.points && r.max) return Math.round(Math.max(0, +r.points[k] || 0) / r.max * 100);
      var c = (r.classement || []).filter(function (x) { return x.cle === k; })[0];
      return c ? +c.pc : 0;
    }
    function rangDe(r, k) {
      var o = r.ordre || (r.points ? Object.keys(r.points).sort(function (a, b) { return (+r.points[b] || 0) - (+r.points[a] || 0); }) : (r.classement || []).map(function (x) { return x.cle; }));
      var n = o.indexOf(k);
      return n < 0 ? 99 : n + 1;
    }
    function compare(x, op, y) {
      return op === '>=' ? x >= y : op === '<=' ? x <= y : op === '>' ? x > y : op === '<' ? x < y : op === '!=' ? x !== y : x === y;
    }
    var MOTIF = /^([a-z]+)(?::([^\s<>=!]+))?\s*(>=|<=|!=|=|>|<)?\s*([^\s<>=!]*)$/i;
    function indexQ(id, QQ) { for (var n = 0; n < QQ.length; n++) if (QQ[n] && String(QQ[n].id) === id) return n; return -1; }
    function atome(a, r, R, QQ) {
      if (!a) return true;
      if (a.charAt(0) === '!') return !atome(a.slice(1).trim(), r, R, QQ);
      var m = MOTIF.exec(a);
      if (!m) { if (window.console) console.warn('MDO parcours : condition illisible « ' + a + ' »'); return false; }
      var t = m[1].toLowerCase(), k = m[2] || '', op = m[3] || '', val = m[4], nb = +val;
      var cherche = function (id) { return indexQ(id, QQ); };
      if (t === 'tag') {
        return QQ.some(function (q, n) { return (R[n] || []).some(function (j) { var o = q.options[j]; return !!(o && o.tags && o.tags.indexOf(k) >= 0); }); });
      }
      if (t === 'o') {
        var n = cherche(k); if (n < 0 || !op) return false;
        var js = R[n] || [], vs = val.split(',').map(Number), un = js.some(function (j) { return vs.indexOf(j) >= 0; });
        return op === '!=' ? !un : un;
      }
      if (t === 'cle' && k) return String(r.cle) === k;   // 12-12 : le résultat affiché
      if (!op || val === '' || isNaN(nb)) { if (window.console) console.warn('MDO parcours : condition illisible « ' + a + ' »'); return false; }
      if (t === 'v') { var i2 = cherche(k); return i2 >= 0 && compare(valeurQ(QQ[i2], R[i2]), op, nb); }
      if (t === 'axe') return !!(r.axes && r.axes[k]) && compare(r.axes[k].pc, op, nb);
      if (t === 'p') return compare(pcDe(r, k), op, nb);
      if (t === 'rang') return compare(rangDe(r, k), op, nb);
      if (t === 'score') return compare(+r.score || 0, op, nb);
      if (t === 'pc') return compare(r.max ? Math.round((+r.score || 0) / r.max * 100) : 0, op, nb);
      if (window.console) console.warn('MDO parcours : condition inconnue « ' + a + ' »');
      return false;
    }
    function vrai(expr, r, R, QQ) {
      return String(expr).split('|').some(function (g) { return g.split('&').every(function (a) { return atome(a.trim(), r, R, QQ); }); });
    }
    function communs(res) {   // data-bloc-ici="X" : le contenu de <template data-bloc="X">, écrit une seule fois dans la page
      chaque(res.querySelectorAll('[data-bloc-ici]'), function (x) {
        var s = 'template[data-bloc="' + x.getAttribute('data-bloc-ici') + '"]', t = root.querySelector(s) || document.querySelector(s);
        if (t && t.content) x.parentNode.replaceChild(t.content.cloneNode(true), x); else x.parentNode.removeChild(x);
      });
    }
    function surMesure(res, r, R, QQ) {   // data-si, data-sinon, data-garde, data-si-bloc (voir l'en-tête)
      var si = Array.prototype.slice.call(res.querySelectorAll('[data-si]'));
      if (!si.length && !res.querySelector('[data-garde],[data-sinon]')) return;
      si.forEach(function (x) { x._pcOk = vrai(x.getAttribute('data-si'), r, R, QQ); });
      chaque(res.querySelectorAll('[data-sinon]'), function (x) {   // repli : seulement si aucun voisin data-si n'est resté
        var un = false;
        chaque(x.parentNode.children, function (y) { if (y !== x && y._pcOk) un = true; });
        if (un) x.parentNode.removeChild(x);
      });
      si.forEach(function (x) { if (!x._pcOk && x.parentNode) x.parentNode.removeChild(x); });
      chaque(res.querySelectorAll('[data-garde]'), function (x) {   // les N premiers enfants seulement (l'ordre d'écriture = la priorité)
        var n = Math.max(0, +x.getAttribute('data-garde') || 0), k = 0, une = x.hasAttribute('data-garde-une'), pris = {};
        Array.prototype.slice.call(x.children).forEach(function (y) {
          var qs = une && k < n && y.hasAttribute('data-si') ? traces(y.getAttribute('data-si'), r, R, QQ) : [];   // les questions sur lesquelles il s'appuie
          if (k >= n || qs.some(function (t) { return pris[t[0]]; })) { x.removeChild(y); return; }
          k++; qs.forEach(function (t) { pris[t[0]] = 1; });
        });
      });
      chaque(res.querySelectorAll('[data-si-bloc]'), function (x) { if (x.parentNode && !x.querySelector('[data-si],[data-sinon]')) x.parentNode.removeChild(x); });
      chaque(res.querySelectorAll('[data-echo]'), function (x) { echo(x, r, R, QQ); });
    }
    // ───── les réponses qui ont décidé d'un contenu du bilan (data-echo) ─────
    function traces(expr, r, R, QQ) {   // [[question, option], …] du premier groupe « | » qui est vrai
      var gs = String(expr).split('|');
      for (var g = 0; g < gs.length; g++) {
        var as = gs[g].split('&').map(function (a) { return a.trim(); });
        if (!as.every(function (a) { return atome(a, r, R, QQ); })) continue;
        var out = [];
        as.forEach(function (a) {
          if (!a || a.charAt(0) === '!') return;   // une réponse absente ne se montre pas
          var m = MOTIF.exec(a); if (!m) return;
          var t = m[1].toLowerCase(), k = m[2] || '', op = m[3] || '';
          if (t === 'tag') {
            QQ.forEach(function (q, n) { (R[n] || []).forEach(function (j) { var o = q.options[j]; if (o && o.tags && o.tags.indexOf(k) >= 0) out.push([n, j]); }); });
            return;
          }
          if (t !== 'o' && t !== 'v' && t !== 'rang') return;
          // rang:X ne nomme une réponse que si X est une question, et pas aussi un axe ou un profil (même nom possible)
          if (t === 'rang' && ((cfg.axes && cfg.axes[k]) || (cfg.profils && cfg.profils[k]))) return;
          var n = indexQ(k, QQ); if (n < 0 || (t === 'o' && op === '!=')) return;
          var vs = t === 'o' ? String(m[4]).split(',').map(Number) : null;
          (R[n] || []).forEach(function (j) { if (!vs || vs.indexOf(j) >= 0) out.push([n, j]); });
        });
        return out;
      }
      return [];
    }
    function pastille(q, j) {   // icône (de l'option, sinon de la question) + libellé court + la réponse entre guillemets
      var o = (q && q.options[j]) || {}, ic = o.ic || q.ic;
      return '<span class="ot-pc-eco' + (ic ? '' : ' sans') + '">'
        + (ic ? '<img src="' + E(src(ic)) + '"' + srcset(ic) + decrit(ic) + ' aria-hidden="true" width="28" height="28" loading="lazy" decoding="async">' : '')
        + '<span><i>' + E(q.qc || lib('eco')) + '</i><wbr>' + E(guillemets(o.t || '')) + '</span></span>';   // <wbr> : sans lui, « Tu respuesta«Ningún » ne se coupe qu'entre « Tu » et « respuesta »
    }
    function echo(x, r, R, QQ) {
      var n = Math.max(1, parseInt(x.getAttribute('data-echo'), 10) || 2), vu = {}, pr = [];
      var ys = x.hasAttribute('data-si') ? [x] : Array.prototype.slice.call(x.querySelectorAll('[data-si]'));
      ys.forEach(function (y) {
        traces(y.getAttribute('data-si'), r, R, QQ).forEach(function (t) {
          var k = t[0] + ':' + t[1];
          if (!vu[k] && QQ[t[0]]) { vu[k] = 1; pr.push(t); }
        });
      });
      if (!pr.length) return;
      var h = '<span class="ot-pc-ecos">' + pr.slice(0, n).map(function (t) { return pastille(QQ[t[0]], t[1]); }).join('') + '</span>';
      (x.querySelector('[data-echo-ici]') || x).insertAdjacentHTML('afterbegin', h);
    }
    function barres(cl, lignes) {   // barres du classement et des axes (même dessin), qui se remplissent une à une
      cl.innerHTML = '<ol class="ot-cl">' + lignes.map(function (c) {
        return '<li' + (c.axe ? ' data-axe="' + E(c.axe) + '"' : '') + '><span>' + E(c.nom) + '</span><i><b style="width:' + (reduit ? c.pc : 0) + '%" data-v="' + c.pc + '"></b></i><em>' + c.pc + pourcent + '</em></li>';
      }).join('') + '</ol>';
      if (reduit) return;
      setTimeout(function () {   // (minuterie : requestAnimationFrame ne tourne pas dans un onglet en arrière-plan)
        chaque(cl.querySelectorAll('b[data-v]'), function (b, n) {
          void b.offsetWidth;
          b.style.transition = 'width 1.1s cubic-bezier(.2,.7,.3,1) ' + (0.2 + n * 0.14) + 's';
          b.style.width = b.getAttribute('data-v') + '%';
        });
      }, 40);
    }

    // ───── méditations de fin de quiz (12-12, voir l'en-tête) ─────
    var MD = cfg.medis || null, mdL = null, mdEtat = null;
    var fnApp = function (nom) { return typeof M[nom] === 'function' ? M[nom] : null; };   // pont v2 : appels prudents
    function jourDe(x) {   // 'AAAA-MM-JJ' à l'heure du téléphone ('' si illisible)
      var f = fnApp('jourLocal');
      if (f) { try { var s = f.call(M, x); if (s || x != null) return s || ''; } catch (e) {} }
      if (typeof x === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(x)) return x;
      var d = x == null ? new Date() : new Date(x);
      if (isNaN(d.getTime())) return '';
      var m = d.getMonth() + 1, j = d.getDate();
      return d.getFullYear() + '-' + (m < 10 ? '0' : '') + m + '-' + (j < 10 ? '0' : '') + j;
    }
    function dateVu(j) {   // « Déjà écoutée le 3 décembre » (aujourd'hui, hier ; l'année si ce n'est pas celle-ci)
      var a = j.split('-'), y = +a[0], m = +a[1], d = +a[2], auj = new Date(), hier = new Date();
      hier.setDate(hier.getDate() - 1);
      if (j === jourDe(auj)) return lib('vu_auj');
      if (j === jourDe(hier)) return lib('vu_hier');
      var mo = (LB.mois || LIB.fr.mois)[m - 1] || '', an = y !== auj.getFullYear(), s;
      if (LANG === 'en') s = mo + ' ' + d + (an ? ', ' + y : '');
      else if (LANG === 'es') s = d + ' de ' + mo + (an ? ' de ' + y : '');
      else s = (d === 1 ? '1er' : d) + ' ' + mo + (an ? ' ' + y : '');
      return lib('vu', { d: s });
    }
    function historique() {   // séances terminées dans l'app : dernière écoute de chaque séance, nombre de séances
      var f = fnApp('seancesApp'), s = [], vu = {}, n = 0;
      try { s = (f && f.call(M)) || []; } catch (e) { s = []; }
      for (var k = 0; k < s.length; k++) {
        var x = s[k]; if (!x || x.id == null) continue;
        n++;   // une séance inconnue du catalogue compte comme pratique, elle ne s'affiche jamais
        var j = x.d ? jourDe(x.d) : '';
        if (j && (!vu[x.id] || j > vu[x.id])) vu[x.id] = j;
      }
      return { vu: vu, n: n };
    }
    function ouverte(id) {   // true, false, ou null quand l'app ne le dit pas (site, app sans pont v2)
      var f = fnApp('seanceOuverte'), v = null;
      try { v = f ? f.call(M, id) : null; } catch (e) { v = null; }
      return v === true || v === false ? v : null;
    }
    function reponseQ(x, R, QQ) {   // valeur d'une réponse selon une table {q: id, v: [valeur de chaque option]}
      if (!x || !x.q || !x.v) return null;
      var n = indexQ(String(x.q), QQ), js = n >= 0 ? R[n] : null;
      if (!js || !js.length || x.v[js[0]] == null) return null;
      return +x.v[js[0]];
    }
    function reponseT(id, R, QQ) {   // la réponse choisie, dans les mots de la personne (« très souvent »), sans majuscule
      var n = indexQ(String(id), QQ), o = n >= 0 ? (QQ[n].options || [])[(R[n] || [])[0]] : null, t = String((o && o.t) || '');
      return t.charAt(0).toLowerCase() + t.slice(1);
    }
    function cite(h, R, QQ) {   // « {r:pensees} » dans une phrase : la réponse donnée à cette question
      return h.replace(/\{r:([\w-]+)\}/g, function (_, id) { return E(reponseT(id, R, QQ)); });
    }
    function seancesL() {   // les séances écrites une fois dans la page : {id: <li>}
      if (mdL) return mdL;
      var t = root.querySelector('template[data-medis-l]') || document.querySelector('template[data-medis-l]');
      mdL = {};
      if (t && t.content) chaque(t.content.querySelectorAll('li[data-id]'), function (li) { mdL[li.getAttribute('data-id')] = li; });
      return mdL;
    }
    function phraseMd(x) {   // phrase d'une séance : écrite en entier (t), ou « @clé » = la réponse de la personne (a) + ce que fait la séance (s)
      var k = String(x[1] || '');
      if (k.charAt(0) !== '@') return (MD.t || {})[k] || '';
      var a = (MD.a || {})[k.slice(1)], f = (MD.s || {})[x[0]];
      return a && f ? a + (MD.j || ': ') + f + '.' : '';
    }
    function raisonMd(x) {   // ce qui amène la séance : le début de sa phrase, jusqu'aux deux-points (la réponse ou le résultat)
      var p = phraseMd(x), n = p.search(/\s*:\s/);
      return (n > 0 ? p.slice(0, n) : p).toLowerCase();
    }
    function suiteMd(cle, xs) {   // « corps01=clé corps04 corpsc03=dormir+ chi04~ » → [[id, clé, si, 1 sommeil ou 2 dans la journée]] ; sans « = » : « @cle »
      if (typeof xs !== 'string') return xs || [];
      return xs.split(' ').map(function (t) {
        var m = /^([\w-]+)(?:=([\w-]+))?([+~]?)$/.exec(t) || ['', t];
        return [m[1], m[2] || '@' + cle, '', m[3] === '+' ? 1 : m[3] === '~' ? 2 : 0];
      });
    }
    function baseMd(cle) { var b = (MD.b || {})[cle] || []; return typeof b[1] === 'string' ? suiteMd(b[0], b[1]) : b; }
    function medisChoix(r, R, QQ) {
      var L = seancesL(), Hs = historique(), N = Math.max(1, +MD.n || 5), MIN = Math.min(N, Math.max(1, +MD.plancher || 3));
      var exp = reponseQ(MD.niv, R, QQ);
      if (exp == null) exp = Hs.n >= 20 ? 2 : Hs.n >= 5 ? 1 : -1;   // sans question : la pratique vue dans l'app, sinon inconnue
      var vise = reponseQ(MD.min, R, QQ) || (MD.vise || {})[r.cle] || 0;   // minutes visées : ta réponse, sinon celles du résultat
      var iT = MD.min && MD.min.p ? indexQ(String(MD.min.q), QQ) : -1, jT = iT >= 0 && R[iT] && R[iT].length ? R[iT][0] : -1;
      var pl = jT >= 0 ? MD.min.p[jT] || null : null;   // le temps choisi : [minutes au moins, minutes au plus]
      var court = pl && !pl[0] ? pl[1] : MD.court || 7;   // « courte » : le temps le plus court, sinon 7 minutes
      var non = {}, lit = {}, tous = [], g = 0, deb = null, TH = {};
      (MD.x || []).forEach(function (x) {   // une réponse écarte des séances ; 1 en troisième : au lit pour dormir, sauf « dans la journée »
        if (vrai(x[0], r, R, QQ)) (typeof x[1] === 'string' ? x[1].split(' ') : x[1]).forEach(function (id) { (x[2] ? lit : non)[id] = 1; });
      });
      function ecart(x) { return pl ? Math.max(0, pl[0] - x.min, x.min - pl[1]) : 0; }
      function cout(x) {   // plus petit = proposé d'abord
        var c = (x.base ? 1.2 : Math.min(x.g, 6) * 0.25 + Math.max(0, x.g - 6) * 0.04) + x.k * 0.4;   // les réponses les plus fortes d'abord, puis l'ordre écrit pour chacune
        if (pl) { if (!x.dans && !x.dort) c += 2 + Math.min(1.5, ecart(x) / Math.max(5, vise)); }
        else if (vise > 0 && !x.dort) { var d = x.min - vise; c += d > 0 ? Math.min(2.4, d / vise) : Math.min(0.8, -d / vise * 0.5); }
        if (exp === 0 && x.niv === 1) c += 0.35;
        if (x.ouv === false) c += 8;                 // fermée dans l'app : seulement s'il le faut
        else if (x.ouv === null && !x.o0) c += 0.3;  // sur le site : celles qu'on écoute dès le premier jour passent devant
        if (x.vu) c += 1.6;                          // déjà écoutée : après celles qui ne l'ont pas encore été
        return c;
      }
      function regle(xs, rg, base) {
        var ys = [];
        xs.forEach(function (x, n) {
          var id = String(x[0]), li = L[id], jour = x[3] === 2 && lit[id]; if (!li || non[id] || (lit[id] && !jour) || !phraseMd(x)) return;
          var niv = +li.getAttribute('data-niv') || 0, min = M.minutesDe(id, +li.getAttribute('data-min') || 0);
          if ((niv > 1 && exp !== 2) || (x[2] && !vrai(x[2], r, R, QQ))) return;   // jamais de séance avancée pour qui débute
          ys.push({ id: id, t: String(x[1]), g: rg, n: n, base: base, dort: x[3] === 1, jour: !!jour, min: min, niv: niv, ouv: ouverte(id), o0: li.hasAttribute('data-o0'),
                    vu: Hs.vu[id] || '', ra: raisonMd(x), dans: !pl || (min >= pl[0] && min <= pl[1]) });
        });
        // pour une même réponse : les séances ouvertes, puis celles du temps choisi (une séance de sommeil plus longue garde sa place), puis l'ordre écrit
        var rg2 = function (x) { return (x.dans ? 0 : 1) + (x.dort && x.min >= pl[0] ? 0 : 1); };
        ys.sort(function (a, b) { return (a.ouv === false) - (b.ouv === false) || (pl ? rg2(a) - rg2(b) : 0) || a.n - b.n; });
        ys.forEach(function (x, k) {
          x.k = k; x.c = cout(x); tous.push(x);
          if (exp || x.niv || x.dort || x.jour || x.ouv === false || x.min > court) return;   // la première séance d'une première fois : courte, dans l'ordre écrit
          x.c0 = (base ? 99 : rg * 0.25) + x.n * 1.5 + (x.vu ? 1.6 : 0); if (!deb || x.c0 < deb.c0) deb = x;
        });
      }
      (MD.r || []).forEach(function (x) {
        if (x && x[1] && vrai(x[0], r, R, QQ)) regle(typeof x[1] === 'string' ? suiteMd(x[1], x[2]) : x[1], g++, false);
      });
      var bs = baseMd(r.cle); bs.forEach(function (x) { TH[x[0]] = 1; }); regle(bs, 'b', true);
      tous.sort(function (a, b) { return a.c - b.c || (a.id < b.id ? -1 : 1); });
      var out = [], tete = pl || exp === 0 ? deb : null, style = null;
      function libre(x, sauf) {   // une séance et une raison ne servent qu'une fois par liste : la suivante s'appuie sur une autre réponse, ou sur le résultat
        return !out.some(function (y) { return y !== sauf && (y === x || y.id === x.id || y.ra === x.ra || y.g === x.g); });
      }
      function compte(f) { return out.filter(f).length; }
      function dans(x) { return x.dans; }
      function bonne(x) { return x.ouv !== false && !x.jour; }
      function chacune(f, fermees) { tous.forEach(function (x) { if (out.length < N && !x.jour && (fermees || x.ouv !== false) && libre(x) && f(x)) out.push(x); }); }
      function nomme(x) {   // « nomme » : une phrase des bases, de préférence pour une séance que tes réponses appellent aussi
        return (x.base ? 0 : 99) + x.k + (x.vu ? 3 : 0) - (x.base && tous.some(function (y) { return !y.base && y.id === x.id; }) ? 2.5 : 0);
      }
      // le style du titre se voit tout de suite : une de ses séances ouvre la liste, ou la suit quand une autre doit passer devant
      var st = tous.filter(function (x) { return TH[x.id] && bonne(x); }).sort(function (a, b) { return ecart(a) - ecart(b) || (MD.nomme ? nomme(a) - nomme(b) : 0) || a.c - b.c; });
      if (pl) {   // le temps choisi : trois séances au moins, dont la première (une première fois commence court, une séance de sommeil plus longue peut passer devant)
        var un = tous.filter(function (x) { return bonne(x) && (x.dans || (x.dort && x.min > pl[1])); })[0] || null;
        tete = tete || (un && un.dort ? un : st[0] && st[0].dans ? st[0] : un);
      } else tete = tete || st[0] || null;
      if (tete) out.push(tete);
      var la = tete && TH[tete.id] && (tete.dans || !st.some(dans)) && (!MD.nomme || tete.base);   // la première est déjà dans le style, et dans le temps choisi
      if (!la) { style = st.filter(function (x) { return libre(x) && (x.dans || !st.some(dans)); })[0] || null; if (style) out.push(style); }
      if (pl) {
        var manque = function (x) { return x.dans && compte(dans) < MIN; };
        chacune(manque);
        tous.forEach(function (x) {   // sa raison est prise : la séance qui la tient en prend une autre, si elle en a une
          if (!bonne(x) || !manque(x) || out.some(function (y) { return y.id === x.id; })) return;
          var y = out.filter(function (z) { return z.ra === x.ra || z.g === x.g; }); if (y.length !== 1) return;
          var autre = tous.filter(function (z) { return z.id === y[0].id && z.ra !== x.ra && z.g !== x.g && !z.jour && libre(z, y[0]); })[0]; if (!autre) return;
          if (y[0] === tete) tete = autre;
          if (y[0] === style) style = autre;
          out[out.indexOf(y[0])] = autre; out.push(x);
        });
        chacune(manque, true);   // dans l'app, trop peu de séances ouvertes de cette durée : une séance à ouvrir bientôt, et sa phrase le dit
      }
      var jr = tous.filter(function (x) { return x.jour && x.dans && x.ouv !== false && libre(x); })[0] || null;   // au lit pour dormir : une seule séance qui réveille, si une réponse l'appelle, en dernier
      if (jr && out.length < N) N--; else jr = null;
      chacune(function (x) {   // une seule séance au-delà du double du temps visé, tant que d'autres conviennent
        function longue(y) { return !pl && vise > 0 && y.min > 2 * vise && !y.dort; }
        return !longue(x) || !out.some(longue);
      });
      chacune(function () { return true; });
      chacune(function () { return out.length < MIN; }, true);   // pas assez : les séances fermées aussi
      tous.forEach(function (x) { if (out.length < MIN && !x.jour && !out.some(function (y) { return y.id === x.id; })) out.push(x); });
      // quiz sans question de temps : une séance au moins dans chaque plage (« mix » : une courte, une longue), à la place de la moins utile
      (pl ? [] : MD.mix || []).forEach(function (b) {
        function plage(p) { return function (x) { return x.min >= p[0] && x.min <= p[1]; }; }
        if (out.some(plage(b))) return;
        var v = null, m = null;
        tous.filter(plage(b)).forEach(function (x) {
          if (m || !bonne(x)) return;
          v = out.filter(function (y) { return y !== tete && y !== style && libre(x, y) && !MD.mix.some(function (p) { return p !== b && plage(p)(y) && compte(plage(p)) < 2; }); })
            .sort(function (p, q) { return q.c - p.c; })[0];
          if (v) m = x;
        });
        if (m) out[out.indexOf(v)] = m;
      });
      if (jr && libre(jr)) out.push(jr);
      function rang(x) { return x === tete ? 0 : x === style ? 1 : x.jour ? 4 : x.ouv === false ? 3 : 2; }
      out.sort(function (a, b) { return rang(a) - rang(b) || a.c - b.c; });
      var dits = {};
      out.forEach(function (x) {   // hors du temps choisi : la phrase le dit (pour dormir, elle dit déjà qu'on peut s'endormir avant la fin)
        x.h = x.jour ? 'jour' : x.ouv === false && x.dans ? 'ferme' : !pl ? (vise > 0 && x.min > 2.5 * vise && !x.dort ? 'plus' : '') : x.dans ? '' : x === tete && exp === 0 ? (/^@?court_debut/.test(x.t) ? '' : 'debut') : x.min < pl[0] ? 'moins' : x.dort ? '' : 'plus';
        if (x.h) { dits[x.h] = (dits[x.h] || 0) + 1; if (dits[x.h] > 1 && (MD.h || {})[x.h + '2']) x.h += '2'; }   // deux fois dans la liste : dit autrement
      });
      return out;
    }
    function medisRendu(box, choix) {
      var ul = box.querySelector('ul'), L = seancesL(); if (!ul) return;
      var actif = document.activeElement, garde = actif && ul.contains(actif) && actif.closest ? actif.closest('li[data-id]') : null;
      var idf = garde ? garde.getAttribute('data-id') : '';
      ul.innerHTML = '';
      choix.forEach(function (x) {
        var li = L[x.id].cloneNode(true), pq = li.querySelector('[data-medis-pq]'), vu = li.querySelector('[data-medis-vu]');
        if (pq) pq.innerHTML = cite(riche(phraseMd([x.id, x.t])), mdEtat.R, mdEtat.QQ) + (x.h && MD.h && MD.h[x.h] ? ' ' + E(MD.h[x.h]) : '');
        if (vu) { vu.textContent = x.vu ? dateVu(x.vu) : ''; vu.hidden = !x.vu; }
        ul.appendChild(li);
      });
      box.hidden = !choix.length;
      chaque(ecrans.res.querySelectorAll('[data-medis-lien]'), function (a) {   // le premier pas du bilan : la première séance, ou celle d'une des phrases data-medis-cles
        var cl = String(a.getAttribute('data-medis-cles') || '').split(',');
        var xs = choix.filter(function (y) { return cl.indexOf(y.t.replace('@', '')) >= 0; }), x = xs.filter(function (y) { return !y.h; })[0] || xs[0] || choix[0];
        var p = x ? L[x.id].querySelector('a[href]') : null, t = p && p.querySelector('b');
        var un = a.closest ? a.closest('[data-medis-un]') : null;
        if (un) un.hidden = !t;
        if (!t) return;
        a.setAttribute('href', p.getAttribute('href'));
        a.textContent = t.textContent;
      });
      if (idf) { var a = ul.querySelector('li[data-id="' + idf + '"] a'); if (a) { try { a.focus({ preventScroll: true }); } catch (e) {} } }
    }
    function medis(res, r, R, QQ) {
      var box = res.querySelector('[data-medis]');
      if (!box) return;
      if (!MD) { box.hidden = true; return; }
      mdEtat = { box: box, r: r, R: R, QQ: QQ };
      medisRendu(box, medisChoix(r, R, QQ));
    }
    if (MD && fnApp('surSeancesApp')) {   // l'app renvoie séances et ouvertes : le choix, l'ordre et « Déjà écoutée » suivent
      try {
        M.surSeancesApp(function () {
          var e = mdEtat;
          if (!e || !e.box || !e.box.isConnected || ecrans.res.hidden) return;
          medisRendu(e.box, medisChoix(e.r, e.R, e.QQ));
        });
      } catch (e) {}
    }

    // ───── ce que tu as appris ─────
    function notions(QQ) {   // les notions vues pendant le parcours, dans l'ordre des questions
      var out = [];
      QQ.forEach(function (q) {
        var x = cfg.mode === 'quiz' ? (q.expl || '') : '', s = q.savais || '';
        if (x || s) out.push({ t: q.court || '', x: x, s: s });
      });
      return out;
    }
    function apprisHtml(N) {
      var id = 'ot-pc-ap-' + (++uid);
      return '<section class="ot-pc-ap" aria-labelledby="' + id + '"><p class="ot-r-t" id="' + id + '">' + ETOILE + '<span>' + E(M.t('appris_t')) + '</span></p>'
        + (T.appris_p ? '<p class="ot-pc-ap-p">' + E(M.t('appris_p')) + '</p>' : '')
        + '<ol class="ot-pc-ap-l">' + N.map(function (x) {
          return '<li>' + (x.t ? '<b>' + E(x.t) + '</b>' : '') + (x.x ? riche(x.x) + (x.s ? ' ' : '') : '') + (x.s ? riche(x.s) : '') + '</li>';
        }).join('') + '</ol></section>';
    }
    function recapHtml(R, QQ) {   // quiz : le corrigé complet, qui tient lieu de « Ce que tu as appris »
      return QQ.map(function (q, n) {
        var bon = q.options.filter(function (o) { return o.ok; })[0] || {}, mien = q.options[(R[n] || [])[0]] || {}, ok = !!mien.ok;
        return '<li class="' + (ok ? 'bon' : 'faux') + (q.ic ? ' ic' : '') + '" data-n="' + n + '">'
          + (q.ic ? '<img class="ot-pc-rc-i" src="' + E(src(q.ic)) + '"' + decrit(q.ic) + ' aria-hidden="true" width="38" height="38" loading="lazy" decoding="async">' : '')
          + '<b>' + E(q.q) + '</b>'
          + (ok || !mien.t ? '' : '<span class="ot-pc-rc-m">' + E(T.ta_rep ? M.t('ta_rep', { r: mien.t }) : mien.t) + '</span>')
          + '<span class="ot-pc-rc-b">' + E(T.bonne_rep ? M.t('bonne_rep', { r: bon.t || '' }) : (bon.t || '')) + '</span>'
          + (q.expl ? '<span class="ot-pc-rc-x">' + riche(q.expl) + '</span>' : '')
          + (q.savais ? '<span class="ot-pc-rc-f"><i>' + E(M.t('savais_t')) + '</i>' + riche(q.savais) + '</span>' : '') + '</li>';
      }).join('');
    }
    function replie(liste, garde) {   // une longue liste montre ses premiers éléments ; un bouton déplie le reste
      var lis = liste.children, n = lis.length;
      if (n <= garde + 1) return;
      if (!liste.id) liste.id = 'ot-pc-l-' + (++uid);
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'ot-pc-plus'; b.setAttribute('aria-controls', liste.id);
      function pose(ouvert) {
        for (var k = garde; k < n; k++) lis[k].hidden = !ouvert;
        b.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
        b.textContent = ouvert ? lib('appris_moins') : lib('appris_plus', { n: n });
      }
      pose(false);
      liste.parentNode.insertBefore(b, liste.nextSibling);
      b.addEventListener('click', function () {
        var ouvert = b.getAttribute('aria-expanded') !== 'true';
        pose(ouvert);
        if (ouvert) {
          for (var k = garde; k < n; k++) anime(lis[k], 360, (k - garde) * 45);
          lis[garde].setAttribute('tabindex', '-1');
          try { lis[garde].focus({ preventScroll: true }); } catch (e) {}
        } else vers(b, true);
      });
    }

    // ───── résultat ─────
    function afficher(r, R, QQ, revoir) {
      clearTimeout(attente);
      el.barre.style.width = '100%';
      var tpl = null;
      chaque(root.querySelectorAll('template[data-r]'), function (t) { if (!tpl && t.getAttribute('data-r') === String(r.cle)) tpl = t; });
      tpl = tpl || root.querySelector('template[data-r]');
      var html = r.html || (tpl ? remplace(tpl.innerHTML, r, true) : '');
      ecrans.res.innerHTML = html + '<div class="ot-pc-fin"><button type="button" class="ot-btn2" data-refaire>' + E(M.t('refaire')) + '</button>'
        + (cfg.partage ? '<button type="button" class="ot-btn2" data-pc-partage>' + E(M.t('partager')) + '</button>' : '') + '</div>';
      communs(ecrans.res);
      surMesure(ecrans.res, r, R, QQ);
      chaque(ecrans.res.querySelectorAll('[data-rep]'), function (x) { x.textContent = reponseT(x.getAttribute('data-rep'), R, QQ); });
      medis(ecrans.res, r, R, QQ);
      var cl = ecrans.res.querySelector('[data-classement]');
      if (cl && r.classement && r.classement.length) barres(cl, r.classement);
      var ax = ecrans.res.querySelector('[data-axes]');
      if (ax && r.axes) {   // sous-scores par axe : dans l'ordre de cfg.axes, ou du plus haut au plus bas avec data-axes="tri"
        var A = cfg.axes || {}, ks = Object.keys(r.axes);
        if (ax.getAttribute('data-axes') === 'tri') ks.sort(function (a, b) { return r.axes[b].pc - r.axes[a].pc; });
        barres(ax, ks.map(function (k) { return { axe: k, nom: (A[k] || {}).nom || k, pc: r.axes[k].pc }; }));
        ax.hidden = false;
      }
      var rc = cfg.mode === 'quiz' ? ecrans.res.querySelector('[data-recap]') : null;
      if (rc) rc.innerHTML = recapHtml(R, QQ);
      var N = notions(QQ);
      if (N.length && !rc) {
        var ap = ecrans.res.querySelector('[data-appris]'), fin = ecrans.res.querySelector('.ot-pc-fin');
        if (ap) { ap.innerHTML = apprisHtml(N); ap.hidden = false; }
        else if (fin) fin.insertAdjacentHTML('beforebegin', apprisHtml(N));
      }
      crochet('apres', [ecrans.res, r, R, QQ, { revoir: !!revoir }]);
      if (rc) replie(rc, 3);
      var al = ecrans.res.querySelector('.ot-pc-ap-l'); if (al) replie(al, 4);
      montre('res');
      anime(ecrans.res);
      try { ecrans.res.focus({ preventScroll: true }); } catch (e) {}
      vers(root, true);
      var pb = ecrans.res.querySelector('[data-pc-partage]');
      if (pb) pb.addEventListener('click', function () { M.partage({ texte: remplace(cfg.partage, r, false), titre: document.title }); });
      var rf = ecrans.res.querySelector('[data-refaire]');
      if (rf) rf.addEventListener('click', function () { Q = tirer(); rep = []; valides = {}; vus = {}; i = 0; question(); focusQ(); vers(ecrans.q, true); });
    }
    function fin() {
      var r = calcule(rep, Q);
      afficher(r, rep, Q, false);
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
    el.opts.addEventListener('click', function (e) {   // un clic sur la réponse déjà cochée avance aussi (jamais quand une carte est à lire)
      var lab = e.target.closest && e.target.closest('label');
      if (!lab || !Q[i] || Q[i].multi || cfg.mode === 'quiz' || aCarte(Q[i])) return;
      var inp = document.getElementById(lab.getAttribute('for'));
      if (inp && inp.checked && rep[i] && rep[i][0] === +inp.value) { e.preventDefault(); clavier = false; clearTimeout(attente); attente = setTimeout(suivante, 60); }
    });
    el.suite.addEventListener('click', function () { if (!el.suite.disabled) suivante(); });
    if (el.ret) el.ret.addEventListener('click', function () { if (i > 0) { i--; question(); focusQ(); vers(ecrans.q); } });
    var go = root.querySelector('[data-go]');
    if (go) go.addEventListener('click', function () { M.mesure('debut'); Q = tirer(); i = 0; rep = []; valides = {}; vus = {}; question(); focusQ(); vers(ecrans.q); });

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
          Q = QR; rep = dernier.rep.slice(); valides = {}; vus = {}; rep.forEach(function (x, n) { valides[n] = true; vus[n] = true; }); i = Q.length - 1;
          var r = calcule(rep, Q);
          afficher(r, rep, Q, true);
          M.mesure('revoir', { resultat: String(r.cle || '') });
        });
      }
      rap.hidden = false;
    }
    setTimeout(function () { precharge(Q[0]); }, 1200);   // la première question s'ouvre avec son icône
    root.classList.add('pret');
  }
  if (document.readyState === 'complete') init();
  else { document.addEventListener('DOMContentLoaded', init); window.addEventListener('load', init); }
})();
