# flux-conflent

Des flux RSS **non officiels** pour les sites de communes du Conflent qui n'en proposent pas. Ils servent d'abord à [Mairie Poppins](https://github.com/auborddulit/mairie-poppins), mais n'importe quel lecteur de flux peut les suivre.

*Ce que le site dit, le flux le répète.*

> **Non officiel.** Ces flux ne sont liés à aucune mairie. Ils reprennent les titres de pages publiques et renvoient toujours à la page d'origine, qui fait foi.

## Les flux

| Flux | Adresse | Contenu |
|---|---|---|
| Mairie de Fillols | `https://auborddulit.github.io/flux-conflent/fillols.xml` | Calendrier et actualité de fillols.fr : titre, date, court extrait, lien, PDF joints |
| Mairie de Fillols · documents | `https://auborddulit.github.io/flux-conflent/fillols-documents.xml` | Les PDF publiés : comptes rendus du conseil, documents officiels et arrêtés, La Fulla |
| Mairie de Prades | `https://auborddulit.github.io/flux-conflent/prades.xml` | Les titres de la rubrique « L'info » de prades.com, **sans extrait** (le site réserve la reproduction) |
| Mairie de Marquixanes · comptes rendus | `https://auborddulit.github.io/flux-conflent/marquixanes-documents.xml` | Les comptes rendus du conseil municipal en PDF (titre et lien vers le PDF) |
| Mairie de Ria-Sirach · bulletins | `https://auborddulit.github.io/flux-conflent/ria-sirach-documents.xml` | Les bulletins municipaux en PDF (« Bulletin municipal n°35 Juillet 2026 ») |
| Mairie de Fuilla · documents | `https://auborddulit.github.io/flux-conflent/fuilla-documents.xml` | Les PDF publiés : délibérations, procès-verbaux du conseil, arrêtés, bulletin « Fuilla infos » |
| Mairie de Corneilla-de-Conflent | `https://auborddulit.github.io/flux-conflent/corneilla-de-conflent.xml` | Le bloc « À la une » de l'accueil, **sans extrait** (le site soumet la reproduction à autorisation) |
| Mairie de Corneilla-de-Conflent · documents | `https://auborddulit.github.io/flux-conflent/corneilla-de-conflent-documents.xml` | Les PDF publiés : délibérations, procès-verbaux, arrêtés, décisions du maire |
| Mairie de Joch | `https://auborddulit.github.io/flux-conflent/joch.xml` | Les actualités : une entrée par nouvelle de la page « Actus » (le vrai flux du site n'a qu'un article par an) |
| Mairie de Joch · délibérations | `https://auborddulit.github.io/flux-conflent/joch-documents.xml` | Les délibérations du conseil municipal en PDF |
| Mairie de Codalet · bulletin | `https://auborddulit.github.io/flux-conflent/codalet-documents.xml` | Le bulletin « Codalet Infos » en PDF, repris de l'accueil |
| Mairie de Villefranche-de-Conflent · documents | `https://auborddulit.github.io/flux-conflent/villefranche-de-conflent-documents.xml` | Les PDF publiés : procès-verbaux, délibérations, arrêtés, ordres du jour du conseil municipal |
| Mairie de Nyer | `https://auborddulit.github.io/flux-conflent/nyer.xml` | Les actualités et les procès-verbaux du conseil, **sans extrait** (le site interdit la reproduction de ses textes) |
| Mairie d'Arboussols | `https://auborddulit.github.io/flux-conflent/arboussols.xml` | Les actualités, les comptes rendus (délibérations, arrêtés, procès-verbaux) et la gazette, **sans extrait** |
| Mairie de Campôme · documents | `https://auborddulit.github.io/flux-conflent/campome-documents.xml` | Les PDF publiés : délibérations du conseil municipal, arrêtés, gazette |
| Mairie de Baillestavy | `https://auborddulit.github.io/flux-conflent/baillestavy.xml` | Les procès-verbaux du conseil municipal, à mesure qu'ils paraissent (le site ne montre que le dernier ; le flux garde les 20 derniers) |
| Mairie de Py · conseil municipal | `https://auborddulit.github.io/flux-conflent/py-documents.xml` | Les comptes rendus et les convocations du conseil municipal en PDF |
| Mairie de Nohèdes · documents | `https://auborddulit.github.io/flux-conflent/nohedes-documents.xml` | Les PDF publiés : arrêtés, affichage, délibérations |
| Mairie d'Oreilla · documents | `https://auborddulit.github.io/flux-conflent/oreilla-documents.xml` | Les PDF publiés : bulletins municipaux, convocations et procès-verbaux du conseil |
| CC Conflent Canigó · délibérations | `https://auborddulit.github.io/flux-conflent/cc-conflent-canigo-actes.xml` | Les délibérations du conseil communautaire publiées en PDF sur conflentcanigo.fr : objet, date de la séance et lien vers le PDF, sans extrait. Un objet qui nomme une personne est remplacé par « Délibération 277-26 ». |
| Parc naturel régional des Pyrénées catalanes · agenda | `https://auborddulit.github.io/flux-conflent/parc-pyrenees-catalanes-agenda.xml` | Les événements à venir de la page « Agenda » du Parc : titre, dates, court extrait, lien. **Vide quand l'agenda n'annonce rien.** |
| Office de tourisme Conflent Canigó · agenda | `https://auborddulit.github.io/flux-conflent/tourisme-conflent-canigo-agenda.xml` | Les événements des prochains jours (4 premières pages de « Tout l'agenda ») : titre, commune, date et lien, sans extrait. Un événement de plusieurs jours n'apparaît qu'une fois, à son prochain jour. |
| Préfecture des Pyrénées-Orientales | `https://auborddulit.github.io/flux-conflent/prefecture-66.xml` | Les communiqués de presse (tout le département), chaque mise à jour du point sécheresse et restrictions d'eau, et les recueils des actes administratifs en PDF. Les 80 dernières entrées. |
| Vigilance météo · Pyrénées-Orientales | `https://auborddulit.github.io/flux-conflent/vigilance-66.xml` | La vigilance Météo-France du département, aujourd'hui et demain : une entrée par phénomène et par couleur, à partir du jaune (« Vigilance orange vent · vendredi 18 décembre »). **Vide quand tout est vert.** |
| Crues de la Têt | `https://auborddulit.github.io/flux-conflent/crues-tet.xml` | Une entrée à chaque changement de couleur de la vigilance crues du tronçon « Têt » (« Crues de la Têt : vigilance jaune », puis « retour au vert »), avec la dernière hauteur d'eau à Marquixanes, juste en aval de Prades. Les 10 derniers changements. **Vide tant que la Têt est restée au vert.** |
| Feux de forêt · Pyrénées-Orientales | `https://auborddulit.github.io/flux-conflent/feux-66.xml` | En saison (juin à septembre) : le danger de feux du département pour demain et après-demain, à partir de « modéré » (« Danger de feux : très élevé demain (samedi 18 juillet) »), et les interdictions d'accès au massif du Conflent, orange et rouge (« Massif du Conflent : accès interdit demain »). Une entrée quand le niveau change ; tant qu'il reste le même, l'entrée s'allonge. **Vide hors saison et quand le danger est faible.** |

## Flux d'origine

Ces sites ont déjà un vrai flux RSS : c'est lui qu'il faut suivre dans un lecteur RSS. La fabrique n'en publie qu'une copie réduite, pour la version web de Mairie Poppins (voir « Copies pour la version web »).

| Site | Flux | Remarque (relevé du 18/12/2026) |
|---|---|---|
| CC Conflent Canigó | `https://www.conflentcanigo.fr/blog-feed.xml` | Actualités, à jour |
| Mairie de Catllar | `https://catllar.fr/feed/` | Actualités (la dernière en juillet 2026) |
| Mairie de Vinça | `https://mairiedevinca.fr/feed/` | Actualités, à jour |
| Mairie de Los Masos | `https://mairiedelosmasos.fr/feed/` | Actualités, à jour |
| Mairie de Ria-Sirach | `https://riasirach.fr/feed/` | Actualités, rares |
| Mairie de Ria-Sirach · agenda | `https://riasirach.fr/events/feed/` | Les événements à venir |
| Mairie de Marquixanes | `https://marquixanes.fr/feed/` | Vide : le site ne publie pas d'actualités |
| Mairie de Marquixanes · agenda | `https://marquixanes.fr/evenements/feed/` | Vide pour l'instant |
| Mairie de Corneilla-de-Conflent | `https://corneilladeconflent.fr/feed/` | Vide |
| Mairie de Corneilla-de-Conflent · agenda | `https://corneilladeconflent.fr/evenements/feed/` | Vide |
| Mairie de Joch | `https://www.joch.fr/feed/` | Un article par année, complété au fil de l'année : on ne voit pas les nouvelles (d'où le flux `joch.xml`) |
| Mairie de Codalet | `https://codalet.fr/feed` | Figé : rien depuis 2024 |
| Mairie de Villefranche-de-Conflent | `https://villefranchedeconflent.fr/feed/` | Actualités et agenda, à jour |
| Mairie de Fontpédrouse | `https://fontpedrouse.com/feed/` | Actualités et comptes rendus du conseil, à jour |
| Mairie de Campôme | `https://campome.com/index.php/feed/` | Vide |
| Mairie de Nohèdes | `https://www.nohedes.fr/actualites/index.rss` | Actualités, à jour (le flux `/index.rss` de l'accueil ne liste que les pages du site) |
| Mairie de Valmanya | `https://valmanya.com/feed/` | Figé : rien depuis août 2024 |
| Parc naturel régional des Pyrénées catalanes | `https://www.parc-pyrenees-catalanes.fr/feed/` | Actualités, à jour |
| Parc naturel régional des Pyrénées catalanes · agenda grand public | `https://www.parc-pyrenees-catalanes.fr/categorie-agenda/grand-public/feed/` | Événements « Grand public », par date de publication (passés compris ; d'où le flux `parc-pyrenees-catalanes-agenda.xml`) |
| Parc naturel régional des Pyrénées catalanes · agenda biodiversité | `https://www.parc-pyrenees-catalanes.fr/categorie-agenda/biodiversite/feed/` | Événements « Biodiversité », par date de publication (passés compris ; d'où le flux `parc-pyrenees-catalanes-agenda.xml`) |
| Office de tourisme Conflent Canigó | `https://www.tourisme-canigo.com/feed/` | Vide (d'où le flux `tourisme-conflent-canigo-agenda.xml`) |
| Département des Pyrénées-Orientales | `https://www.ledepartement66.fr/feed/` | Actualités, à jour |
| Département des Pyrénées-Orientales · agenda | `https://www.ledepartement66.fr/agenda/feed/` | Agenda, à jour |
| Vernet-les-Bains · lettre d'information | `https://newsletter-vernetlesbains.blogspot.com/feeds/posts/default` | Flux Atom de la lettre d'information de la commune (dernière en juin 2026). Le site de la mairie est en refonte : on attend le nouveau. |

## Copies pour la version web

La version web de Mairie Poppins s'ouvre dans un navigateur, et un navigateur bloque souvent la lecture d'un autre site. La fabrique publie donc, à côté de ses flux, une **copie réduite** de chaque vrai flux encore vivant : titre, lien, identifiant, date et catégories d'origine, adresses des PDF, et un court extrait seulement quand les mentions légales du site n'interdisent pas la reproduction. Jamais le texte entier, les images ni le nom de l'auteur. Une entrée retirée par le site disparaît aussi de la copie. **Dans un lecteur RSS, suivre le vrai flux, pas la copie.**

| Site | Copie | Extrait |
|---|---|---|
| CC Conflent Canigó | `https://auborddulit.github.io/flux-conflent/cc-conflent-canigo-copie.xml` | non |
| Mairie de Catllar | `https://auborddulit.github.io/flux-conflent/catllar-copie.xml` | oui |
| Mairie de Vinça | `https://auborddulit.github.io/flux-conflent/vinca-copie.xml` | oui |
| Mairie de Los Masos | `https://auborddulit.github.io/flux-conflent/los-masos-copie.xml` | non |
| Mairie de Ria-Sirach | `https://auborddulit.github.io/flux-conflent/ria-sirach-copie.xml` | oui |
| Mairie de Ria-Sirach · agenda | `https://auborddulit.github.io/flux-conflent/ria-sirach-agenda-copie.xml` | oui |
| Mairie de Villefranche-de-Conflent | `https://auborddulit.github.io/flux-conflent/villefranche-de-conflent-copie.xml` | non |
| Mairie de Fontpédrouse | `https://auborddulit.github.io/flux-conflent/fontpedrouse-copie.xml` | non |
| Mairie de Nohèdes | `https://auborddulit.github.io/flux-conflent/nohedes-copie.xml` | oui |
| Parc naturel régional des Pyrénées catalanes | `https://auborddulit.github.io/flux-conflent/parc-pyrenees-catalanes-copie.xml` | oui |
| Département des Pyrénées-Orientales | `https://auborddulit.github.io/flux-conflent/departement-66-copie.xml` | non |
| Département des Pyrénées-Orientales · agenda | `https://auborddulit.github.io/flux-conflent/departement-66-agenda-copie.xml` | non |
| Vernet-les-Bains · lettre d'information | `https://auborddulit.github.io/flux-conflent/vernet-les-bains-copie.xml` | oui |

Une entrée que le site publie sans titre prend le début de son texte ou, sans extrait permis, « Publication du 10/04/2026 ». Un extrait qui ne fait que répéter le titre n'est pas repris.

## Comment ça marche

- 4 fois par jour, GitHub Actions lit les pages (`fabrique.py`, `lecteurs.py`), en respectant le `robots.txt` de chaque site et avec un `User-Agent` qui dit qui lit.
- Chaque entrée garde la date à laquelle la fabrique l'a vue pour la première fois (une copie garde la date donnée par le vrai flux).
- Un flux ne contient **que le titre, la date, un court extrait et le lien**, plus l'adresse des PDF joints. Il ne republie ni le texte entier, ni les images, ni les PDF.
- Une page qui répond mais n'a rien à dire (tout est vert, hors saison) est « Rien à signaler » au tableau de bord : ce n'est pas une panne.
- Si une page ne donne plus rien (le site a changé, la clé a expiré…), le flux précédent reste en ligne, le ticket « Flux en panne » s'ouvre tout seul et le [tableau de bord](https://auborddulit.github.io/flux-conflent/tableau.html) le montre. Le ticket se ferme quand tout repart.

### Ce que dit chaque entrée, en plus du titre

Des balises facultatives, avec des mots fixes, pour que l'appli Mairie Poppins n'ait pas à deviner. Un lecteur RSS qui ne les connaît pas les ignore.

| Balise | Valeurs | Quand |
|---|---|---|
| `<category>` (sans `domain`) | la catégorie du site (« Procès-verbaux », « Agenda »…) | en premier ; dans une copie, toutes les catégories d'origine (parfois aucune) |
| `<category domain="rubrique">` | `annonces`, `agenda`, `documents` ou `alertes` | toujours |
| `<category domain="type">` | `conseil`, `deliberations`, `arretes`, `bulletins` ou `autres` | pour les documents, et pour une séance du conseil dans l'agenda |
| `<category domain="commune">` | le code INSEE de la commune (5 chiffres) | pour un flux de commune ; pour l'office de tourisme, quand le lieu est une commune des Pyrénées-Orientales (liste officielle de l'INSEE, `communes-66.csv`) |
| `<ev:startdate>`, `<ev:enddate>`, `<ev:location>` | `AAAA-MM-JJ` ; le lieu | pour l'agenda, quand la page les donne (module « événement » du RSS) |
| `<dc:date>` | `AAAA-MM-JJ` ou `AAAA-MM` | pour un document, la date de la séance ou de l'acte quand on la connaît (Dublin Core) |

La `pubDate` reste la date où la fabrique a vu l'entrée la première fois ; dans une copie, c'est celle du vrai flux. Une copie ne se range que dans les rubriques que le catalogue annonce pour son flux. Une catégorie que la fabrique ne connaît pas est signalée dans le journal de la fabrication (« catégorie inconnue »).

### Le catalogue des flux

`https://auborddulit.github.io/flux-conflent/catalogue.json` liste, à chaque fabrication, ce qu'un habitant peut suivre : une **source** par mairie, plus la CC, le Parc, l'office de tourisme, la préfecture, le Département et les trois alertes. Chaque source réunit ses flux fabriqués ici et ses vrais flux (table « Flux d'origine », dont les flux vides, figés ou remplacés par un flux d'ici sont écartés), avec les rubriques qu'on y trouve ; un vrai flux a aussi l'adresse de sa copie réduite (`copie`). Pour une mairie : son code INSEE et l'identifiant de sa fiche dans l'[annuaire du service public](https://lannuaire.service-public.fr/). Le contenu vient de `catalogue.py` ; l'identifiant d'une source ne change jamais.

## Sources et licences

- **Vigilance météo** : données de Météo-France (API « Bulletin Vigilance », [Licence Ouverte 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2017/04/ETALAB-Licence-Ouverte-v2.0.pdf)). Chaque entrée cite Météo-France et l'heure du bulletin, et renvoie à [vigilance.meteofrance.fr](https://vigilance.meteofrance.fr/fr/pyrenees-orientales). La clé de l'API est rangée dans les secrets du dépôt (`METEO_FRANCE_CLE`) et n'apparaît nulle part ailleurs. Elle se renouvelle sur [portail-api.meteofrance.fr](https://portail-api.meteofrance.fr/web/fr/) (Mes API → Générer Token).
- **Crues de la Têt** : la couleur vient du [flux RSS officiel de Vigicrues](https://www.vigicrues.gouv.fr/categorie/4) pour le tronçon « Têt » (code MO12), la hauteur d'eau de l'[API Hub'Eau Hydrométrie](https://hubeau.eaufrance.fr/page/api-hydrometrie), station « La Têt à Marquixanes » (Y044401001). Les deux sont sous Licence Ouverte : chaque entrée cite « © Vigicrues » et l'heure de mise à jour. Le flux officiel de Vigicrues garde le même identifiant quand la couleur change : c'est pour ça que la fabrique en tire un flux où chaque changement est une nouvelle entrée.
- **Feux de forêt** : le danger de feux vient de l'API « Météo des forêts » de Météo-France ([Licence Ouverte 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2017/04/ETALAB-Licence-Ouverte-v2.0.pdf), même clé que la vigilance, à condition d'être abonné aux deux API) et renvoie à [meteofrance.com/meteo-des-forets](https://meteofrance.com/meteo-des-forets). L'accès aux massifs vient de la [carte des préfectures](https://www.risque-prevention-incendie.fr/pyrenees-orientales), à laquelle renvoie la page « Circulation dans les massifs » de la [préfecture des Pyrénées-Orientales](https://www.pyrenees-orientales.gouv.fr/Actions-de-l-Etat/Agriculture-foret-et-developpement-rural/Foret/Prevention-des-forets-contre-les-incendies/2.Circulation-dans-les-massifs-et-l-utilisation-de-certains-materiels-a-risques) (contenus sous licence Etalab 2.0) ; chaque entrée en reprend la règle en une phrase et cite la préfecture.
- **Préfecture des Pyrénées-Orientales** : contenus de [pyrenees-orientales.gouv.fr](https://www.pyrenees-orientales.gouv.fr/) sous [Licence Ouverte Etalab 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2017/04/ETALAB-Licence-Ouverte-v2.0.pdf) (mentions légales du site) ; chaque entrée cite la préfecture et la date de publication. Le site n'a pas de flux RSS public.
- **Parc naturel régional des Pyrénées catalanes** : ses mentions légales permettent la réutilisation des contenus, sans les déformer et en citant la source ; le flux cite parc-pyrenees-catalanes.fr.
- **Office de tourisme Conflent Canigó** : reproduction interdite sans autorisation écrite, liens permis : titre, commune, date et lien seulement.
- **CC Conflent Canigó** : reproduction interdite sans autorisation écrite (mentions légales de conflentcanigo.fr) : objet, date et lien vers le PDF seulement, pris sur conflentcanigo.fr et jamais sur un site qui les recopie.
- **Codes des communes** : `communes-66.csv` vient du code officiel géographique de l'INSEE (fichier de data.gouv.fr, année 2024 ; Licence Ouverte).
- **Routes départementales** : non suivies. L'état des routes est sur inforoute66.fr, dont les mentions légales interdisent toute reproduction (« notamment par téléchargement ») et tout lien sans autorisation écrite. Le flux `/tag/routes/feed/` du Département ne parle que de grands travaux (rien depuis octobre 2025).

## Ajouter un site

1. Lancer **Actions → Relevé des pages → Run workflow** avec l'adresse des pages : le journal montre leur structure.
2. Écrire un lecteur dans `lecteurs.py` et ses essais dans `tests/`.
3. Ajouter la source dans `SOURCES` (`fabrique.py`), après avoir relu les mentions légales du site.
4. La ranger dans le catalogue (`catalogue.py`) : dans la source de sa commune, avec ses rubriques. Un vrai flux trouvé sur le site va dans `FLUX_ORIGINE` (et, s'il est vivant, dans `COPIES`, avec ou sans extrait d'après les mentions légales), et sa ligne dans la table « Flux d'origine » ci-dessus (un essai vérifie que les deux sont pareils).

Essais en local : `pip install -r requirements.txt && python -m unittest discover -s tests -v`.

## Vie privée

La fabrique ne collecte rien. GitHub, qui publie les flux, voit l'adresse IP de qui les lit, comme n'importe quel site.

## Licence

Code : [AGPL-3.0-or-later](LICENSE). Les textes repris restent ceux des communes.

---

## English

Unofficial RSS feeds for Conflent (France) town hall websites that have none: titles, dates, short excerpts and links only, rebuilt 4 times a day by GitHub Actions and published on GitHub Pages. License: AGPL-3.0-or-later.
