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

## Le plan (une demande de fusion par étape ; attendre la fusion avant la suivante)

1. Vigilance Météo-France des Pyrénées-Orientales → `vigilance-66.xml`. **Fait** (demande n° 4).
1 bis. Feux de forêt → `feux-66.xml` : Météo des forêts (danger de feux du département, demain et après-demain,
   à partir de « modéré ») et accès au massif du Conflent (orange et rouge). La personne a écarté les pages de la
   préfecture (circulation dans les massifs, emploi du feu) le 18/12/2026. État « rien à signaler » hors saison.
2. Crues de la Têt → `crues-tet.xml` : vigilance Vigicrues du tronçon et hauteur Hub'Eau. **Fait** (demande n° 5).
3. Les autres communes de la CC Conflent Canigó qui ont un site : d'abord chercher un vrai flux RSS
   (WordPress `/feed/`, Wix `/blog-feed.xml`, Jimdo…) ; s'il existe, ne rien fabriquer et le noter dans le
   README (partie « Flux d'origine ») ; sinon le fabriquer en respectant ses mentions légales. Les plus
   peuplées d'abord, cinq sites par demande de fusion : Vinça, Vernet-les-Bains, Ria-Sirach, Los Masos,
   Marquixanes, Corneilla-de-Conflent, Fuilla (injoignable le 18/12), Joch, Olette, Codalet,
   Molitg-les-Bains, Villefranche-de-Conflent, Estoher, Nyer, Casteil, Arboussols, Escaro, Fontpédrouse,
   Campôme, Baillestavy, Py, Nohèdes, Tarerach, Valmanya, Oreilla (adresses dans la demande de la personne
   du 18/12/2026). Déjà faits : Fillols, Prades. Déjà en RSS : CC Conflent Canigó, Catllar.
   **Premier lot (demande n° 7)** : Vinça, Los Masos, Ria-Sirach (actualités et agenda) et Marquixanes ont un vrai
   flux (README, « Flux d'origine ») ; fabriqués en plus, à la demande de la personne : comptes rendus de
   Marquixanes et bulletins de Ria-Sirach. Vernet-les-Bains : site en refonte, **à reprendre** quand le nouveau
   site sera sur https://www.vernet-les-bains.fr/ (on n'a noté que le flux de sa lettre d'information). 
   **Deuxième lot (demande n° 8)** : fabriqués : PDF de Fuilla, « À la une » (sans extrait) et PDF de
   Corneilla-de-Conflent, actualités et délibérations de Joch, bulletin de Codalet. Olette (https://olette-evol.fr/)
   répondait 503 à chaque essai le 18/12/2026 : **à reprendre**. 
   **Troisième lot (demande n° 10)** : Villefranche-de-Conflent a un vrai flux (README) ; fabriqués : ses PDF (sans
   les décisions du maire, dont les titres citent des locataires) et les actualités et procès-verbaux de Nyer (sans
   extrait). **Molitg-les-Bains : pas ajouté** (ses mentions légales interdisent même de mettre un lien vers le
   site sans autorisation ; choix de la personne le 18/12/2026). Estoher : « site en construction » ; Casteil
   (casteil.fr) : délai dépassé à chaque essai ; Olette : toujours 503. **Les trois sont à reprendre.** 
   **Quatrième lot (demande n° 11)** : Fontpédrouse a un vrai flux (README) ; fabriqués : actualités, comptes
   rendus et gazette d'Arboussols (sans extrait), PDF de Campôme, procès-verbaux de Baillestavy. **Escaro : pas
   ajouté** (mentions légales : tout usage autre que personnel, « notamment par extraction », est interdit ; choix
   de la personne le 18/12/2026). 
   **Cinquième lot (demande n° 12)** : Nohèdes et Valmanya (figé) ont un vrai flux (README) ; fabriqués : PDF de Py
   (comptes rendus et convocations), de Nohèdes et d'Oreilla. **Tarerach** : www.tarerach.fr affiche le site d'un
   club de football breton (domaine repris), rien à lire. **Étape 3 terminée**, sauf à reprendre : Estoher (site en
   construction), Casteil (délai dépassé), Olette (503), Vernet-les-Bains (nouveau site).
4. Préfecture des Pyrénées-Orientales et sous-préfecture de Prades (pyrenees-orientales.gouv.fr) : flux
   officiel d'abord ; ne garder que le Conflent ou tout le département (sécheresse, risques, routes, feux).
   **Fait (demande n° 13)** : `prefecture-66.xml` = tous les communiqués de presse, le point sécheresse et les
   recueils des actes administratifs (choix de la personne le 18/12/2026). La sous-préfecture de Prades n'a pas
   d'actualités (page d'adresse et d'horaires seulement).
5. Parc naturel régional des Pyrénées catalanes, office de tourisme (agenda), Département (routes
   départementales du Conflent) : flux officiel d'abord, sinon flux fabriqué.
   **Fait (demande n° 15)** : Parc et Département ont de vrais flux (README) ; fabriqués : l'agenda complet du
   Parc et l'agenda de l'office de tourisme (sans extrait). **Routes départementales : pas ajoutées** (inforoute66.fr
   interdit toute reproduction et tout lien sans autorisation écrite ; choix de la personne le 18/12/2026).
6. Délibérations de la CC Conflent Canigó → `cc-conflent-canigo-actes.xml` : les PDF (identifiants du type
   `066-200049211-AAAAMMJJ-…-DE`) publiés sur https://www.conflentcanigo.fr/ seulement, **jamais un site tiers
   qui les recopie**. Trouver la page (relevé), relire les mentions légales, puis un flux des PDF comme
   `fillols-documents.xml` (titre = objet de la délibération, lien = PDF).
   **Fait (demande n° 16)** : page « Délibérations » lue, `sans_extrait` (reproduction interdite sans autorisation).

Demandes de l'appli (`auborddulit/mairie-poppins`, `docs/demandes-flux-conflent.md`) :
- **Demande A** (demande n° 17) : rubrique, type, commune et dates écrits dans chaque entrée (voir « Rangement »).
- **Demande B** (demande n° 19) : catalogue `catalogue.json` des flux (`catalogue.py`), validé par la personne le
  18/12/2026, avec les codes de toutes les communes du département pour l'agenda de l'office de tourisme.
- **Demande C** (l'heure et le lieu des événements, § 8) : **pas encore faite** (au 22/12/2026).
- **Demande D** (demande n° 22, § 9) : copie réduite des 13 vrais flux vivants (`<nom>-copie.xml`), pour la version web, faite le
  22/12/2026 avant la C (elles sont indépendantes). Voir « Copies des vrais flux ».

## Voir une page

La session Claude ne peut pas joindre les sites des communes. Pour voir une page : lancer « Relevé des
pages » (`releve.yml`, `workflow_dispatch`, entrée `pages` = adresses séparées par des espaces) par l'API
REST (`gh api`, pas GraphQL), puis lire le journal avec
`gh api repos/auborddulit/flux-conflent/actions/jobs/<id>/logs`.

## Comment le code est rangé

- `fabrique.py` : `SOURCES` (une source = un flux `<id>.xml`, avec une ou plusieurs pages), lecture réseau,
  écriture du RSS, sortie `echec`/`pannes` pour le ticket.
  - Une page a 90 secondes au plus pour arriver en entier (`DUREE_MAX`), sinon elle est `injoignable` : le
    18/12/2026, la fabrication a dépassé sa limite de 10 minutes. Le journal s'écrit ligne par ligne : la dernière page affichée est celle d'avant la page lente.
  - Un site injoignable (délai dépassé, réseau) n'est plus rappelé pendant la même fabrication (`_injoignables`) :
    sinon chacune de ses pages attend 30 à 60 secondes (Villefranche, 5 pages : 5 minutes le 18/12/2026). Le site
    des flux publiés (github.io) n'est pas concerné, ni un serveur qui ferme la connexion sans répondre
    (public-api.meteofrance.fr le fait pour `robots.txt`, alors que ses API se lisent).
  - Une page : `(nom, adresse, lecteur)` ou `(nom, adresse, lecteur, réglages)`. L'adresse peut être une
    fonction `(maintenant) -> adresse` (un fichier par jour). Réglages : `cle` (nom de la variable
    d'environnement qui contient une clé, envoyée dans l'en-tête `apikey` **à cette page seulement**), `accepte`
    (en-tête `Accept`), `absent_normal` (une erreur 404 veut dire « rien à signaler » ; `True` ou une fonction
    `(maintenant) -> bool`, par exemple « hors saison »).
  - Options d'une source : `sans_extrait` (pas de description), `vide_normal` (aucune entrée n'est pas une
    panne : la page est « rien à signaler »), `assembler` (fonction `(lectures, anciennes, maintenant) -> entrées` : les lecteurs rendent alors des
    *lectures* — une couleur, une hauteur — et l'assembleur en fait les entrées du flux, en s'appuyant sur
    les entrées du flux publié la fois d'avant, pour garder un historique).
  - Une page d'une source avec `assembler` a un `resume` (le titre de sa lecture) que le tableau de bord
    affiche à la place du nombre d'entrées.
  - États d'une page : `ok`, `rien` (la page a répondu et n'a rien à dire ; pas une panne, voir
    `tableau.SANS_PANNE`), `vide` (aucune entrée, ou forme inattendue : le lecteur lève `ValueError`),
    `injoignable`, `interdit` (robots.txt), `cle` (clé absente, ou refusée : erreur 401/403).
- Rangement (`fabrique.py`, `ranger`, appelée par `ecrire_flux`) : chaque entrée reçoit, après son `<category>` sans
  `domain` (toujours le premier : `precedent` relit celui-là), `<category domain="rubrique">` (annonces, agenda,
  documents, alertes), `domain="type"` (conseil, deliberations, arretes, bulletins, autres ; documents et séance du
  conseil dans l'agenda) et `domain="commune"` (code INSEE : clé `insee` de la source, ou `COMMUNES` d'après le
  `lieu` de l'office de tourisme). La table `RANGEMENT` ramène la catégorie du site à ces mots ; une catégorie
  inconnue fait un avertissement dans le journal et se range d'après le titre (`type_du_titre`). Agenda :
  `ev:startdate`/`ev:enddate`/`ev:location` (clés `date_evenement`, `date_fin`, `lieu`). Documents : `dc:date`
  (clé `date_document`, sinon `date_evenement`, sinon `date_du_titre`). Pas de balise vide ; `pubDate` inchangée.
  `precedent` relit aussi ces balises (clés `debut`, `date_fin`, `lieu`, `date_document`) pour les assembleurs.
- Catalogue (`catalogue.py`, écrit par `main` dans `catalogue.json`) : `CATALOGUE` = une source par mairie (avec
  `insee`, `annuaire`, `site`), la CC, les sources `territoire` et les alertes ; `fabriques` = flux de `SOURCES` → rubriques
  annoncées (un flux qui écrit une autre rubrique fait un avertissement « absente du catalogue »). `FLUX_ORIGINE` = les
  vrais flux, avec leur état (`vivant`, `vide`, `fige`, `remplace` : seul `vivant` entre au catalogue) ; la table
  « Flux d'origine » du README doit être la même, ligne pour ligne (essai). **Un `id` de source ne change jamais.**
  Tout nouveau flux de `SOURCES` doit être rangé dans une source du catalogue (sinon un essai échoue).
- Copies (`COPIES` dans `catalogue.py` : adresse du vrai flux → identifiant, extrait permis ; `fabrique.COPIES` en fait
  des sources comme les autres, avec `rubriques`) : lues par `lecteurs.flux_d_origine(extrait_permis)`. Tout flux
  `vivant` de `FLUX_ORIGINE` doit y être (essai), et sa clé `copie` dans le catalogue n'est jamais une `adresse` (l'appli
  Android lirait tout en double). Clés d'entrée propres aux copies : `parution` (`pubDate` d'origine) et `categories`
  (toutes). `ranger_copie` ne range que dans les `rubriques` de la source ; dans le doute, la première.
- `communes-66.csv` : les 226 communes des Pyrénées-Orientales (`insee;nom`, nom officiel avec son article :
  « Los Masos », « Le Boulou »), lu dans `COMMUNES`. « ST » ou « STE » au début d'un lieu vaut « Saint(e) ».
- `lecteurs.py` : un lecteur par forme de page, qui rend une liste d'entrées (dict : guid, titre, lien,
  extrait, date_evenement, pdfs, categorie ; facultatives : date_fin, lieu, date_document). Le guid doit rester stable d'une lecture à l'autre : c'est lui
  qui garde la date de première parution.
- `tableau.py` : `etat.json`, `tableau.html` et une page de détail par page lue.
- `outils/ticket.py` : ouvre, met à jour ou ferme le ticket « Flux en panne » (label `panne`).
- `outils/releve.py` : affiche la structure d'une page dans le journal (liens entiers, flux annoncés dans l'en-tête,
  adresses appelées par les scripts, fichier texte ou JSON tel quel ; une page en erreur n'arrête pas le relevé).
  Pour essayer une version de la branche : lancer `releve.yml` avec `ref` = la branche.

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

### Crues de la Têt (`crues-tet.xml`)

- **Le code K224082001 du cahier des charges de Mairie Poppins est faux** : c'est « L'Allier à Prades –
  Pont amont Seuges » (Prades, Haute-Loire). Il n'y a aucune station sur la Têt dans la commune de Prades
  (66149). Stations de la Têt en service autour : Serdinya [Joncet] Y042401001 (amont), Ria-Sirach
  Y043642201 (aucune mesure), **Marquixanes Y044401001** (juste en aval de Prades, choisie le 18/12/2026),
  Rodès [Barrage de Vinça] Y046401001 (niveau de la retenue, pas de la rivière).
- Hub'Eau Hydrométrie v2, sans compte ni clé, Licence Ouverte (citer l'auteur) :
  `https://hubeau.eaufrance.fr/api/v2/hydrometrie/observations_tr?code_entite=<station>&grandeur_hydro=H&size=1&sort=desc`.
  Hauteurs en **millimètres**, dates en UTC, mises à jour toutes les 5 minutes, un mois d'historique.
  Référentiel : `/api/v2/hydrometrie/referentiel/stations?code_departement=66`.
- Vigicrues : tronçon « Têt », code **MO12**, territoire Méditerranée Ouest (n° 21). Flux RSS officiel
  limité au tronçon : `https://www.vigicrues.gouv.fr/territoire/rss?CdEntVigiCru=MO12` (un item
  « Têt : <couleur> », description avec « (MO12) » et le territoire, pubDate = mise à jour). Son guid ne change
  pas avec la couleur : c'est pour ça que la fabrique en fait un flux. Autre source officielle (plus lourde,
  1 Mo) : `https://www.vigicrues.gouv.fr/services/InfoVigiCru.geojson` (champ `NivInfViCr`, 1 vert à 4 rouge).
  Bulletins à 10 h et 16 h, plus souvent en crue. Pas de robots.txt. Contenus sous licence Etalab 2.0 :
  citer « © VIGICRUES » et la date de mise à jour. Page de station : `https://www.vigicrues.gouv.fr/station/<code>`.
- Le guid d'une entrée (`crues-tet-<couleur>-<AAAAMMJJhhmm de la mise à jour>`) ne change pas tant que la
  couleur reste la même. Limite : si le flux publié est illisible au moment d'une fabrication, l'historique
  repart de zéro (et une vigilance en cours redeviendrait une nouvelle entrée).
- La session Claude joint aussi hubeau.eaufrance.fr, www.vigicrues.gouv.fr et auborddulit.github.io
  (réglage réseau « flux-conflent ») : on peut y vérifier les vraies données et les flux publiés.

### Feux de forêt (`feux-66.xml`)

- **Météo des forêts** : API « DonneesPubliquesMeteoForets » v1 de Météo-France, Licence Ouverte 2.0 (même
  texte que la vigilance). Fichier lu : `https://public-api.meteofrance.fr/public/DPMeteoForets/v1/carte/departement/encours?format=csv&echeance=J1J2&id-departement=66`.
  CSV `reference_time;dep_code;niveau_j1;niveau_j2;dep_nom` ; niveaux 1 faible, 2 modéré, 3 élevé, 4 très élevé.
  J1 = le lendemain de `reference_time` (heure de Paris). Mis à jour vers 17 h, de juin à septembre ; hors saison :
  404, ou un CSV qui n'a que son en-tête. Quota : 50 requêtes par minute. Page publique :
  https://meteofrance.com/meteo-des-forets.
- **La clé de la vigilance ne suffit pas** : un token ne vaut que pour les API auxquelles on était abonné au
  moment de le générer (FAQ du portail). Il faut s'abonner à « Météo des forêts », puis générer une nouvelle
  clé (elle vaut pour les deux API) et remplacer le secret `METEO_FRANCE_CLE`.
- Vérifié le 18/12/2026 avec la nouvelle clé (une seule, pour les deux API) : la vigilance se lit toujours, et
  Météo des forêts répond 404 hors saison même pour l'accès sélectif (la documentation annonçait un CSV vide) :
  la page est « rien à signaler ».
- **Accès aux massifs** : la préfecture des Pyrénées-Orientales (page « 2. Circulation dans les massifs… », mise à
  jour le 24/06/2025) renvoie à la carte des préfectures du pourtour méditerranéen, faite avec Météo-France et
  Valabre : https://www.risque-prevention-incendie.fr/pyrenees-orientales. Pas de `robots.txt`, pas de page de
  mentions légales sur ce site (relevé du 18/12/2026) ; le site de la préfecture est sous licence Etalab 2.0.
- La carte lit un fichier par jour : `https://www.risque-prevention-incendie.fr/static/66/import_data/AAAAMMJJ.json`
  (`{"massifs": {"663": [niveau, procédure], …}, "zm": {…}}`), publié entre 17 h et 18 h pour le lendemain, de
  mi-juin à mi-septembre ; sinon 404. Massifs : 661 Capcir, 662 Cerdagne, **663 Conflent**, 664 Fenouillèdes,
  665 Aspres, 666 Vallespir, 667 Roussillon, 668 Albères, 669 Corbières (en 2025 : numérotés 1 à 9). Niveaux :
  0 rien, 1 jaune (modéré, prudence), 2 orange (élevé : véhicules à moteur interdits sur les pistes non revêtues,
  matériels à étincelles de 6 h à 13 h), 3 rouge (exceptionnel : pistes et sentiers interdits à tous). Le jaune
  ne fait pas d'entrée (choix de la personne). Il existe aussi un PDF du jour : `/static/66/import_data/AAAAMMJJ.pdf`.
- Le fichier du jour absent en saison (15/06–15/09) est une panne ; celui de demain absent ne l'est jamais
  (il paraît à 17 h–18 h).
- Une entrée = des jours consécutifs au même niveau. Son guid (`feux-66-<danger|massif>-<niveau>-<AAAAMMJJ du
  premier jour>`) ne change pas ; sa période (« prévu le … » ou « du … au … ») est relue dans l'extrait du flux
  publié pour l'allonger ou la raccourcir. Une annonce levée avant son premier jour disparaît du flux. Même
  limite que les crues si le flux publié est illisible.
- Préfecture, pour plus tard (étape 4) : arrêté sur l'emploi du feu (page « 3. L'emploi du feu », mise à jour le
  24/11/2025) et plan départemental de protection des forêts contre les incendies (page « 1. Le risque feu de
  forêt », PDF publiés le 13/11/2026). Pas de flux RSS trouvé sur le site de la préfecture.

### Sites des communes (étape 3)

- Pour trouver un vrai flux : relever la page d'accueil ; le relevé montre les `<link alternate>` de l'en-tête.
  WordPress : `/feed/` ; agenda « The Events Calendar » : `/evenements/feed/` ; « Modern Events Calendar » :
  `/events/feed/`. Vérifier que le flux a des entrées récentes (un flux vide ou figé ne suffit pas toujours).
- Vinça (mairiedevinca.fr), Los Masos (mairiedelosmasos.fr), Ria-Sirach (riasirach.fr), Marquixanes
  (marquixanes.fr) : WordPress, `robots.txt` sans interdiction.
- Marquixanes : mentions légales vides (page sans texte). Comptes rendus sur `/comptes-rendus-du-conseil/`,
  extension dFlip : le PDF est dans le `<script>` qui suit chaque `a._df_thumb` ; certains n'ont pas de titre
  (« Ouvrir le document »), on prend alors le nom du fichier. Bulletins dans « Le kiosque » de l'accueil (non lus).
- Ria-Sirach : parfois injoignable depuis GitHub (« Network is unreachable », 18/12/2026) puis de nouveau joignable
  à la fabrication suivante : le ticket « Flux en panne » s'ouvre et se referme seul.
- Ria-Sirach : pas de mentions légales (le lien du pied de page mène à une page 404 d'un autre site). Bulletins
  sur `/bulletin/` (Elementor, `li.elementor-icon-list-item a`), deux par an ; le guid vient du numéro, car le site
  redépose d'anciens bulletins sous une nouvelle adresse.
- Vernet-les-Bains : https://www.vernet-les-bains.fr/ annonce un site « en cours de refonte » et renvoie au site
  Jimdo https://mairie-vernet-les-bains.jimdofree.com/ (l'adresse `.jimdo.com` du cahier des charges ne répond
  plus). Le Jimdo a des pages « Arrêtés et décisions », « Délibérations du C. M. », « Conseil Municipal & CR »
  (PDF dans `/app/download/`, permis par son `robots.txt`, `Crawl-Delay: 5`) et une page « Panneau Pocket »
  (**ne jamais la lire**). Mentions légales Jimdo (`/about/`) : seulement l'adresse de la mairie.
- Lecteurs communs : `dflip_documents(prefixe, categorie)` (PDF de l'extension dFlip, Marquixanes et Corneilla) et
  `liste_pdf(prefixe, categorie, zone, titre)` (tous les liens `.pdf` d'une zone de la page ; `titre(texte,
  rubrique, fichier)` refait le titre, `rubrique` = le titre h1–h4 qui précède). Le guid vient de l'adresse du PDF.
- Corneilla-de-Conflent (WordPress Divi, dFlip, The Events Calendar) : `/feed/` et `/evenements/feed/` vides.
  Mentions légales : « reproduction soumise à autorisation préalable de la mairie », mais les informations
  publiques sont réutilisables en citant la source et la date → « À la une » `sans_extrait`. PDF sur
  `/deliberation/`, `/proces-verbal/`, `/arretes/`, `/decisions-du-maire/`. « À la une » : `article.act-post`.
- Fuilla (Squarespace, contenu dans `<main id="page">`) : `robots.txt` qui bloque les robots d'IA par leur nom,
  pas flux-conflent ; pas de blog (`?format=rss` → 400) ; mentions légales « Tous droits réservés » → titres et
  liens des PDF seulement. Pages `/deliberations`, `/proces-verbaux` (« 3 novembre » sous « Procès Verbaux
  2026 » : on ajoute l'année), `/arretes`, `/fuilla-infos`. Lien « Panneau Pocket » sur le site : **ne jamais le lire**.
- Joch (WordPress OceanWP) : `/feed/` n'a qu'un article par année, complété au fil de l'année ; la page « Actus »
  (`/elementor-2765/`) les montre en entier : une entrée par titre h2/h3 de chaque article. Délibérations sur
  `/bulletins-municipaux/` (titre « Délibérations », rubriques « Année 2026 »). Pas de mentions légales (404).
- Codalet (WordPress) : `/feed` figé depuis 2024, `/events/feed/` en erreur 500, pas de mentions légales ; le
  bulletin « Codalet-Infos-N°62.pdf » est lié dans la colonne de l'accueil.
- Molitg-les-Bains (molitg.com, WordPress) : mentions légales « Tous droits réservés », toute représentation
  interdite sans autorisation et **aucun lien vers le site sans autorisation expresse** → ne pas l'ajouter. Son
  `/feed/` est figé depuis mai 2025.
- Villefranche-de-Conflent (WordPress Astra) : `/feed/` actif ; mentions légales : reproduction interdite sans
  autorisation écrite → titres et liens des PDF seulement. Pages `/mairie-et-ville/vie-municipale/proces-verbaux/`,
  `/mairie-et-ville/deliberations/`, `…/arretes/`, `…/ordre-du-jour/` (zone `div.entry-content`) : le lien dit
  « Télécharger », le titre est le texte de la ligne `<li>` (`liste_pdf` le prend quand le lien ne dit rien).
  `…/decisions/` laissé de côté (noms de locataires).
- Nyer (mairie-nyer.com, site Leguide66) : `robots.txt` interdit `/blog/` et `/wp-content/` à tous ; mentions
  légales : reproduction des textes interdite → `sans_extrait`. `actualites.html` et
  `vie-municipale-proces-verbaux.html` : des `li.item` avec des balises `<titre>`, `<texte>`, `<url>`, `<date>`.
- Arboussols et Escaro : sites Neopse (« Réseau des communes »). Adresses du type `/fr/nw/<rubrique>/<fiche>/…`
  (actualités, div.card), `/fr/rp/…` (comptes rendus : tableau `tr.eLink`), `/fr/rb/…` (pages, ex. la gazette :
  blocs `div.col-sm-8` avec h3, date et fichiers `https://api.neopse.com/rest/site/files/download/<n>`). L'agenda
  se charge par script (vide au relevé). Arboussols a un lien « panneaupocket » dans son menu : **ne jamais le
  lire**. Mentions légales d'Arboussols : œuvres protégées, sans interdiction de réutilisation → `sans_extrait`.
  Escaro : `robots.txt` qui ne vise que des robots nommés, mais mentions légales qui interdisent l'extraction.
- Fontpédrouse (WordPress.com) : `/feed/` à jour (comptes rendus en articles) ; reproduction interdite sans
  autorisation.
- Campôme (WordPress) : `/index.php/feed/` vide ; reproduction interdite sans autorisation → titres et liens des
  PDF. La page `/index.php/bulletins-municipaux/` contient en fait les arrêtés ; les gazettes sont sur
  `/index.php/gazettes/` (la dernière est d'abord sur l'accueil). Pas de `robots.txt` (404).
- Baillestavy (même fabricant que Fillols : contenu dans `#divContent`) : `robots.txt` interdit `/userdata/` (les
  fichiers ; on n'y lit rien) ; pas de mentions légales. Actualités et calendrier vides ; la page du conseil
  montre seulement le dernier procès-verbal en entier → assembleur `garder_historique(20)`. Bulletin arrêté en 2019.
- Py (mairiedepy.free.fr, vieux site sans mentions légales ni `robots.txt`) : comptes rendus et convocations dans
  des dossiers listés par le serveur (`/COMPTE_PDF/`, `/COMPTE_CONVOC/`, fichiers « AAAA-MM-JJ crCM.pdf » et
  « … convocCM.pdf ») ; lettres d'information (`/COMPTE_LETTRE/`) arrêtées en 2019 ; un lien « PanneauPocket » :
  **ne jamais le lire**.
- Nohèdes (CMS Meabilis) : vrai flux d'actualités `/actualites/index.rss` (celui de l'accueil, `/index.rss`, ne
  liste que des pages) ; mentions légales vides ; `robots.txt` vide. Certains liens de PDF affichent leur propre
  adresse : `liste_pdf` prend alors le nom du fichier. Les arrêtés d'urbanisme (« dp… », « non opposition ») donnent
  le nom du demandeur : retirés à la demande de la personne (`exclure=NOHEDES_URBANISME`). Même règle à suivre
  ailleurs : pas de titres qui nomment des habitants (locataires, demandeurs).
- Valmanya (WordPress.com) : `/feed/` figé depuis 2024, comptes rendus « à venir » (sur
  ambitious-valmanya9.wordpress.com) ; reproduction interdite sans autorisation. Un article parle de PanneauPocket :
  ne pas suivre ses liens.
- Oreilla (site Orange « visibilité ») : tous droits réservés ; PDF sur `/infos-municipale` (boutons
  `a.module.button`, certains sans adresse) ; une convocation est titrée par la date du conseil.

### Préfecture des Pyrénées-Orientales (`prefecture-66.xml`)

- Site pyrenees-orientales.gouv.fr (eZ Publish, système de design de l'État) : pas de `robots.txt` (404), pas de flux
  annoncé ; `/rss/feed/…` répond 401 (pas public). Mentions légales : Licence Ouverte Etalab 2.0 (sauf logos,
  contenus de tiers, données personnelles) ; liens libres.
- Communiqués rangés par mois : `/Actualites/Communique-de-presse/Annee-2026/Decembre-2026` (mois sans accent :
  Fevrier, Aout, Decembre). Cartes `div.fr-card`, lien `a.fr-card__link`, « Publié le jj/mm/aaaa », pas de résumé.
  On lit le mois en cours (absent = rien) et le mois d'avant ; l'assembleur `garder_historique(80)` garde le reste.
- Sécheresse : page « Point sur la situation et sur les restrictions d'usages de l'eau », étiquette `.fr-tag`
  « Mis à jour le jj/mm/aaaa » ; une entrée par mise à jour. Ses ~200 PDF ne sont pas repris.
- Recueil des actes administratifs : `/Publications/Le-recueil-des-actes-administratifs/Annee-AAAA`, liens
  `a.fr-link--download` vers `/contenu/telechargement/<n>/<n>/file/….pdf` (« PDF - 14,72 Mb - 18/12/2026 »). La page
  range plus de 300 recueils par mois, sans ordre d'ensemble : on garde les 20 plus récents d'après cette date. En
  janvier, la page de l'année absente n'est pas une panne.
- La page de la sous-préfecture de Prades (`/Services-de-l-Etat/Prefecture-et-sous-prefectures/Sous-prefecture-de-Prades`)
  ne donne que l'adresse et les horaires.

### Parc, office de tourisme et Département (étape 5)

- Parc naturel régional des Pyrénées catalanes (parc-pyrenees-catalanes.fr, WordPress multisite, thème PNRsPress) :
  `robots.txt` sans interdiction ; mentions légales : réutilisation permise sans déformer, en citant la source. `/feed/`
  à jour (actualités). L'agenda (`/decouvrir/pratique/agenda`) ne montre que les événements à venir (`div.type-event`,
  période « Du jj/mm/aaaa au jj/mm/aaaa ») ; `/agenda/feed/` → 404, mais les thèmes ont un flux
  (`/categorie-agenda/<thème>/feed/`, passés compris).
- Office de tourisme Conflent Canigó : tourisme-canigou.com renvoie vers **tourisme-canigo.com** (WordPress ; `robots.txt`
  n'interdit que `/wp/wp-admin/`). Mentions légales : reproduction interdite sans autorisation écrite, liens permis
  → `sans_extrait`. `/feed/` vide. « Tout l'agenda » : `/esprit-festif/tout-lagenda/` puis `page/<n>/`, un bloc par jour
  (deux jours environ par page), cartes `a.card-agenda` (`.title-card`, `.location`, `time.dtstart`) ; le guid vient
  du code `fmalar066…` de la fiche (base régionale du tourisme). Un carrousel « en cours » au-dessus n'est pas lu.
  Une entrée vue sur plusieurs pages garde sa première forme (`fabriquer` garde la première).
- Département (ledepartement66.fr, WordPress) : `robots.txt` sans interdiction ; vrais flux `/feed/` et `/agenda/feed/`.
  Mentions légales : reproduction interdite sans accord écrit. Routes : le dossier « Circuler sur les routes
  départementales » renvoie à **inforoute66.fr** (carte Inforoute/Logipro, données chargées par script) : mentions
  légales qui interdisent toute reproduction « notamment par téléchargement » et tout lien sans autorisation écrite
  → pas lu. `/tag/routes/feed/` : grands travaux seulement.

### Catalogue (demande B)

- Codes des communes : code officiel géographique 2024 sur static.data.gouv.fr (jeu « Code Officiel Géographique 2024 »
  de Marc Le Bihan, colonnes `codeCommune`, `nomCommune`, `typeNomEtCharniere` pour l'article, `codeEPCI` :
  200049211 = CC Conflent-Canigó, 45 communes). insee.fr n'est pas joignable depuis la session. **Eus = 66074.**
- Annuaire du service public : `https://api-lannuaire.service-public.fr/api/explore/v2.1/catalog/datasets/api-lannuaire-administration/records?where=code_insee_commune%3D%22<code>%22&select=id,nom`
  se lit avec le relevé ; la fiche « Mairie - <commune> » donne l'`annuaire` (Vernet-les-Bains : `acec5b70-…`).
- Relevé du 18/12/2026 : lettre de Vernet (dernière en juin 2026), Catllar (juillet 2026), blog de la CC et Ria-Sirach
  (octobre 2026) vivent. Le `/feed/` de Joch et les flux par thème de l'agenda du Parc sont « remplacés » par nos flux.

### Délibérations de la CC Conflent Canigó (`cc-conflent-canigo-actes.xml`)

- conflentcanigo.fr (Wix) : `robots.txt` qui permet tout (sauf `?lightbox=`) ; mentions légales : reproduction interdite
  sans autorisation écrite → `sans_extrait`. Son vrai flux `/blog-feed.xml` ne donne que les actualités.
- **Les adresses avec accents doivent être encodées** (`/institution/d%C3%A9liberations`) : sinon `urllib` échoue
  (UnicodeEncodeError), dans la fabrique comme dans le relevé.
- Page « Délibérations » : des paragraphes `p` ; « CONSEIL DU 10 DECEMBRE 2026 » (sans accent), puis une ligne par
  délibération « 343-26 Objet », liée au PDF (`/_files/ugd/<hash>.pdf`) quand il est publié (les lignes sans lien
  sont des points à l'ordre du jour, pas encore publiés). Un objet peut être coupé sur deux paragraphes liés au même
  PDF. En haut : « Liste des délibérations examinées par le Conseil », des dates « 19.11.2026 » liées à un PDF. Les
  identifiants `066-200049211-…-DE` ne sont que dans les PDF. Guid = numéro (« 3 34-26 » → `334-26`).
- Vie privée : un objet qui nomme une personne (« Madame … », « MR … », « Projet de Prénom Nom », « (Prénom Nom) ») devient
  « Délibération 277-26 » (le PDF reste lié). Un élu nommé dans sa fonction (« 2eme VP Prénom NOM ») reste : choix
  de la personne le 18/12/2026.
- Autres pages, non lues : arrêtés (`/copie-de-arr%C3%AAt%C3%A9s`, des noms de personnes dans les titres),
  délibérations de l'EPIC tourisme (`/copie-de-d%C3%A9lib%C3%A9rations-2024`, site Jimdo intégré), ordres du jour
  (`/ordre-du-jour`), procès-verbaux (`/conseils`).

### Copies des vrais flux (demande D, relevé du 22/12/2026)

- Les `robots.txt` des 11 sites permettent la lecture des 13 flux (Nohèdes : vide ; blogspot de Vernet : 404).
- Entrées sans titre (Catllar, Parc ; à la CC, un titre « / ’ - » dont les lettres ont disparu) : le début du texte ; sans
  extrait permis, « Publication du jj/mm/aaaa » (choix de la personne le 22/12/2026).
- Nohèdes (Meabilis) donne à part `<mb:eventDateRange>` (`from`, `to`, heure d'ici), `<mb:specifyHours>` et `<mb:location>` :
  l'entrée va dans l'agenda, avec ses dates (choix de la personne le 22/12/2026) ; sans ces dates, c'est une annonce.
  D'où `["annonces", "agenda"]` pour son vrai flux dans le catalogue. Sur plusieurs jours, `ev:enddate` est un jour seul.
- Agendas du Département et de Ria-Sirach : pas de date d'événement écrite. Le flux du Département ne la donne pas. Celui
  de Ria-Sirach (Modern Events Calendar, espace de noms `mec:`) était vide : **à relever quand il aura un événement**.
- Los Masos (flux sans extrait) : ses résumés peuvent nommer des habitants. Raison de plus pour ne jamais y ajouter
  l'extrait.
- Vinça : le résumé ne fait que répéter le titre (l'info est dans une affiche) : pas d'extrait dans ce cas.
- Lettre de Vernet (Blogger) : plus de 300 000 caractères, code caché de Word compris ; le relevé la coupe, pas la fabrique.
