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

## Comment ça marche

- 4 fois par jour, GitHub Actions lit les pages (`fabrique.py`, `lecteurs.py`), en respectant le `robots.txt` de chaque site et avec un `User-Agent` qui dit qui lit.
- Chaque entrée garde la date à laquelle la fabrique l'a vue pour la première fois.
- Un flux ne contient **que le titre, la date, un court extrait et le lien**, plus l'adresse des PDF joints. Il ne republie ni le texte entier, ni les images, ni les PDF.
- Si une page ne donne plus rien (le site a changé), le flux précédent reste en ligne et la fabrication échoue : GitHub prévient par e-mail.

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
