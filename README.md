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
| Vigilance météo · Pyrénées-Orientales | `https://auborddulit.github.io/flux-conflent/vigilance-66.xml` | La vigilance Météo-France du département, aujourd'hui et demain : une entrée par phénomène et par couleur, à partir du jaune (« Vigilance orange vent · vendredi 18 décembre »). **Vide quand tout est vert.** |
| Crues de la Têt | `https://auborddulit.github.io/flux-conflent/crues-tet.xml` | Une entrée à chaque changement de couleur de la vigilance crues du tronçon « Têt » (« Crues de la Têt : vigilance jaune », puis « retour au vert »), avec la dernière hauteur d'eau à Marquixanes, juste en aval de Prades. Les 10 derniers changements. **Vide tant que la Têt est restée au vert.** |

## Comment ça marche

- 4 fois par jour, GitHub Actions lit les pages (`fabrique.py`, `lecteurs.py`), en respectant le `robots.txt` de chaque site et avec un `User-Agent` qui dit qui lit.
- Chaque entrée garde la date à laquelle la fabrique l'a vue pour la première fois.
- Un flux ne contient **que le titre, la date, un court extrait et le lien**, plus l'adresse des PDF joints. Il ne republie ni le texte entier, ni les images, ni les PDF.
- Si une page ne donne plus rien (le site a changé, la clé a expiré…), le flux précédent reste en ligne, le ticket « Flux en panne » s'ouvre tout seul et le [tableau de bord](https://auborddulit.github.io/flux-conflent/tableau.html) le montre. Le ticket se ferme quand tout repart.

## Sources et licences

- **Vigilance météo** : données de Météo-France (API « Bulletin Vigilance », [Licence Ouverte 2.0](https://www.etalab.gouv.fr/wp-content/uploads/2017/04/ETALAB-Licence-Ouverte-v2.0.pdf)). Chaque entrée cite Météo-France et l'heure du bulletin, et renvoie à [vigilance.meteofrance.fr](https://vigilance.meteofrance.fr/fr/pyrenees-orientales). La clé de l'API est rangée dans les secrets du dépôt (`METEO_FRANCE_CLE`) et n'apparaît nulle part ailleurs. Elle se renouvelle sur [portail-api.meteofrance.fr](https://portail-api.meteofrance.fr/web/fr/) (Mes API → Générer Token).
- **Crues de la Têt** : la couleur vient du [flux RSS officiel de Vigicrues](https://www.vigicrues.gouv.fr/categorie/4) pour le tronçon « Têt » (code MO12), la hauteur d'eau de l'[API Hub'Eau Hydrométrie](https://hubeau.eaufrance.fr/page/api-hydrometrie), station « La Têt à Marquixanes » (Y044401001). Les deux sont sous Licence Ouverte : chaque entrée cite « © Vigicrues » et l'heure de mise à jour. Le flux officiel de Vigicrues garde le même identifiant quand la couleur change : c'est pour ça que la fabrique en tire un flux où chaque changement est une nouvelle entrée.

## Ajouter un site

1. Lancer **Actions → Relevé des pages → Run workflow** avec l'adresse des pages : le journal montre leur structure.
2. Écrire un lecteur dans `lecteurs.py` et ses essais dans `tests/`.
3. Ajouter la source dans `SOURCES` (`fabrique.py`), après avoir relu les mentions légales du site.

Essais en local : `pip install -r requirements.txt && python -m unittest discover -s tests -v`.

## Vie privée

La fabrique ne collecte rien. GitHub, qui publie les flux, voit l'adresse IP de qui les lit, comme n'importe quel site.

## Licence

Code : [AGPL-3.0-or-later](LICENSE). Les textes repris restent ceux des communes.

---

## English

Unofficial RSS feeds for Conflent (France) town hall websites that have none: titles, dates, short excerpts and links only, rebuilt 4 times a day by GitHub Actions and published on GitHub Pages. License: AGPL-3.0-or-later.
