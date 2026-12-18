# flux-conflent : consignes pour Claude

Fabrique de flux RSS **non officiels** pour les sites publics du Conflent qui n'en proposent pas.
GitHub Actions lit les pages 4 fois par jour et publie les flux et un tableau de bord sur GitHub Pages
(https://auborddulit.github.io/flux-conflent/). L'appli Mairie Poppins (dépôt `auborddulit/mairie-poppins`,
`docs/cahier-des-charges.md` § 2 et § 2 bis) ne lit que ces flux et de vrais flux RSS.

## Avec qui je travaille

- Une personne qui n'est pas développeuse et qui travaille depuis le navigateur.
- Français simple, sans jargon ; un terme technique indispensable s'explique en une phrase.
- Pour un choix : questions à choix cliquables, ma recommandation en premier, marquée « (recommandé) ».
- Un petit pas à la fois ; à la fin de chaque étape, un résumé de 3 lignes au plus, puis la suite proposée.
- Si quelque chose échoue : le dire franchement, proposer une solution, ne rien tenter avant son accord.
- Ne jamais lui demander de lancer une commande. Si une action de sa part est indispensable (secret GitHub,
  compte), donner les étapes une par une, avec le nom exact des boutons.

## Règles

- Chaque entrée : titre, date de première parution, court extrait, lien vers la page d'origine, adresses des
  PDF joints. Jamais le texte entier, les images ni les PDF eux-mêmes.
- AVANT d'ajouter un site : relire ses mentions légales et son `robots.txt`.
  - Reproduction réservée (comme prades.com) : titre, date et lien seulement (option `sans_extrait`).
  - Robots interdits ou toute réutilisation interdite : ne pas l'ajouter, le noter et le dire.
- Un `User-Agent` « flux-conflent », pas plus de 4 lectures par jour et par page, `robots.txt` respecté.
- Une page qui ne donne plus rien : le flux précédent reste en ligne, le ticket « Flux en panne » s'ouvre
  (`outils/ticket.py`), le tableau de bord le montre. Chaque nouvelle page apparaît dans le tableau de bord
  (c'est automatique pour toute page déclarée dans `SOURCES`).
- **PanneauPocket : ne jamais le lire, sous aucune forme** (ses mentions légales l'interdisent sans accord écrit).
- Actions GitHub désignées par leur empreinte (SHA) ; aucune valeur `${{ … }}` dans un `run:` (passer par
  `env:`) ; aucun secret dans le dépôt (il est public). Vérifier les workflows avec actionlint.
- Les essais utilisent des pages réduites à la forme relevée, avec des textes inventés.
- Une branche et une demande de fusion par étape, en français : quoi, pourquoi, ce qui a été vérifié, ce qui
  ne l'a pas été. Commits en français, à l'impératif. Surveiller la fabrication jusqu'au vert. Mettre à jour
  le README (tableau des flux) dans la même demande de fusion. Compléter ce fichier avec ce que j'apprends.
- À la fin de chaque étape, donner en une ligne les nouvelles adresses de flux (pour la conversation qui code
  Mairie Poppins).

## Voir une page

La session Claude ne peut pas joindre les sites des communes. Pour voir une page : lancer « Relevé des
pages » (`releve.yml`, `workflow_dispatch`, entrée `pages` = adresses séparées par des espaces) par l'API
REST (`gh api`, pas GraphQL), puis lire le journal avec
`gh api repos/auborddulit/flux-conflent/actions/jobs/<id>/logs`.

## Comment le code est rangé

- `fabrique.py` : `SOURCES` (une source = un flux `<id>.xml`, avec une ou plusieurs pages), lecture réseau,
  écriture du RSS, sortie `echec`/`pannes` pour le ticket.
  - Options d'une source : `sans_extrait` (pas de description), `vide_normal` (aucune entrée n'est pas une
    panne), `cle` (nom de la variable d'environnement qui contient une clé, envoyée dans l'en-tête `apikey`).
  - États d'une page : `ok`, `vide` (aucune entrée, ou forme inattendue : le lecteur lève `ValueError`),
    `injoignable`, `interdit` (robots.txt), `cle` (clé absente, ou refusée : erreur 401/403).
- `lecteurs.py` : un lecteur par forme de page, qui rend une liste d'entrées (dict : guid, titre, lien,
  extrait, date_evenement, pdfs, categorie). Le guid doit rester stable d'une lecture à l'autre : c'est lui
  qui garde la date de première parution.
- `tableau.py` : `etat.json`, `tableau.html` et une page de détail par page lue.
- `outils/ticket.py` : ouvre, met à jour ou ferme le ticket « Flux en panne » (label `panne`).
- `outils/releve.py` : affiche la structure d'une page dans le journal.

## Ce que j'ai appris

### Vigilance Météo-France (`vigilance-66.xml`)

- API « DonneesPubliquesVigilance » v1, gratuite, sur le portail https://portail-api.meteofrance.fr/web/fr/.
  Données sous Licence Ouverte 2.0, plus la licence de l'API : citer Météo-France, indiquer la date de mise
  à jour, ne rien altérer ni dénaturer, ne jamais divulguer la clé.
- Fichier lu : `https://public-api.meteofrance.fr/public/DPVigilance/v1/cartevigilance/encours` (JSON
  « carte »), une fois par fabrication. Quota : 60 requêtes par minute.
- Clé : type « API Key », envoyée dans l'en-tête `apikey`, valable au plus 3 ans (94 672 800 secondes),
  rangée dans le secret GitHub `METEO_FRANCE_CLE`. Quand elle expire, la page passe à l'état `cle` et le
  ticket s'ouvre. Renouvellement : icône de profil en haut à droite → « Mes API » → « Générer Token ».
- Forme du fichier (descriptif technique Météo-France du 11/09/2023) : `product.update_time`,
  `product.periods[]` (`echeance` J ou J1, `begin_validity_time`, `end_validity_time`,
  `timelaps.domain_ids[]`). Un domaine : `domain_id` (« 66 » ; « 6610 » = littoral, laissé de côté),
  `phenomenon_items[]` (`phenomenon_id`, `phenomenon_max_color_id`, `timelaps_items[]` avec `begin_time`,
  `end_time`, `color_id`). Couleurs : 1 vert, 2 jaune, 3 orange, 4 rouge. Phénomènes : 1 vent,
  2 pluie-inondation, 3 orages, 4 crues (sans horaires), 5 neige-verglas, 6 canicule, 7 grand froid,
  8 avalanches, 9 vagues-submersion. Heures en UTC.
- Diffusion au moins à 6 h et 16 h (heure de Paris), plus souvent si besoin ; avant 6 h, pas de « demain ».
  Canicule et grand froid n'apparaissent qu'en saison.
- Vérifié avec la vraie clé le 18/12/2026 : le fichier se lit, et le département 66 figure dans la carte
  même quand tout y est vert (0 entrée, pas de panne). Dans le journal, la clé s'affiche `***`.
- Le guid (`vigilance-66-<date>-<phénomène>-<couleur>`) contient la vraie date, pas « J » ou « J1 » : la
  vigilance « demain » d'hier reste la même entrée quand elle devient « aujourd'hui ».
- La session Claude lit la documentation sur portail-api.meteofrance.fr, donneespubliques.meteofrance.fr,
  vigilance.meteofrance.fr et www.data.gouv.fr (réglage réseau « flux-conflent »), mais pas
  public-api.meteofrance.fr : les vraies données ne se voient que dans le journal de la fabrique.
