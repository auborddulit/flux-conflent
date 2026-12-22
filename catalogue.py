"""Catalogue des flux (demande B de Mairie Poppins, docs/demandes-flux-conflent.md § 7).

Une *source* est ce que l'habitant suit (une mairie, la CC, une alerte) ; elle réunit des flux fabriqués ici
(déclarés dans fabrique.SOURCES) et de vrais flux des sites (FLUX_ORIGINE, que reprend le README).
Le catalogue est publié à chaque fabrication : catalogue.json, à côté des flux.
Chaque vrai flux vivant a une copie réduite (COPIES, demande D, § 9), pour la version web de Mairie Poppins : un
navigateur ne peut pas lire le site d'origine. Elle est donnée à côté de l'adresse d'origine (clé « copie »).
"""
from __future__ import annotations

import json

GENRES = ("alerte", "intercommunalite", "mairie", "territoire")
ALERTES = ("meteo", "crues", "feux")
RUBRIQUES = ("annonces", "agenda", "documents", "alertes")
# état d'un flux d'origine : seul « vivant » entre dans le catalogue
ETATS_ORIGINE = ("vivant", "vide", "fige", "remplace")

# Les sources, dans l'ordre du catalogue. « fabriques » : identifiant d'un flux de fabrique.SOURCES → rubriques
# qu'on peut y trouver. L'« id » ne change jamais : l'appli range les réglages de l'habitant sous cet identifiant.
CATALOGUE = [
    {"id": "cc-conflent-canigo", "nom": "Communauté de communes Conflent Canigó", "nom_court": "CC Conflent Canigó",
     "genre": "intercommunalite", "annuaire": "512d8839-1409-4986-93ea-0235d973b571",
     "site": "https://www.conflentcanigo.fr/", "fabriques": {"cc-conflent-canigo-actes": ["documents"]}},
    {"id": "arboussols", "nom": "Mairie d'Arboussols", "nom_court": "Arboussols", "genre": "mairie", "insee": "66007",
     "annuaire": "816410ce-0434-4fae-91c8-c53f7612b3e3", "site": "https://arboussols.fr/",
     "fabriques": {"arboussols": ["annonces", "documents"]}},
    {"id": "baillestavy", "nom": "Mairie de Baillestavy", "nom_court": "Baillestavy", "genre": "mairie",
     "insee": "66013", "annuaire": "8138de40-3bab-4f61-95f2-c23752178cac", "site": "https://www.baillestavy.fr/",
     "fabriques": {"baillestavy": ["documents"]}},
    {"id": "campome", "nom": "Mairie de Campôme", "nom_court": "Campôme", "genre": "mairie", "insee": "66034",
     "annuaire": "1571f4bd-f814-4f0a-a1b6-1800c4e03f87", "site": "https://campome.com/",
     "fabriques": {"campome-documents": ["documents"]}},
    {"id": "catllar", "nom": "Mairie de Catllar", "nom_court": "Catllar", "genre": "mairie", "insee": "66045",
     "annuaire": "91b461da-3bfb-42f8-aaa2-14284eab40a1", "site": "https://catllar.fr/", "fabriques": {}},
    {"id": "codalet", "nom": "Mairie de Codalet", "nom_court": "Codalet", "genre": "mairie", "insee": "66052",
     "annuaire": "1c176bbe-b36a-4c0a-b017-9b80471441dd", "site": "https://codalet.fr/",
     "fabriques": {"codalet-documents": ["documents"]}},
    {"id": "corneilla-de-conflent", "nom": "Mairie de Corneilla-de-Conflent", "nom_court": "Corneilla-de-Conflent",
     "genre": "mairie", "insee": "66057", "annuaire": "b12f5260-c091-4042-b3b3-7b078d14ddfe",
     "site": "https://corneilladeconflent.fr/",
     "fabriques": {"corneilla-de-conflent": ["annonces"], "corneilla-de-conflent-documents": ["documents"]}},
    {"id": "fillols", "nom": "Mairie de Fillols", "nom_court": "Fillols", "genre": "mairie", "insee": "66078",
     "annuaire": "d39cfe09-fbf4-471d-aab3-a36fd32fa4d7", "site": "https://www.fillols.fr/",
     "fabriques": {"fillols": ["annonces", "agenda"], "fillols-documents": ["documents"]}},
    {"id": "fontpedrouse", "nom": "Mairie de Fontpédrouse", "nom_court": "Fontpédrouse", "genre": "mairie",
     "insee": "66080", "annuaire": "6a7d381c-a1ef-4e6e-b0b0-bb369964adfd", "site": "https://fontpedrouse.com/",
     "fabriques": {}},
    {"id": "fuilla", "nom": "Mairie de Fuilla", "nom_court": "Fuilla", "genre": "mairie", "insee": "66085",
     "annuaire": "dfd8f425-2b22-40f6-b3bd-a966ed907243", "site": "https://www.fuilla.fr/",
     "fabriques": {"fuilla-documents": ["documents"]}},
    {"id": "joch", "nom": "Mairie de Joch", "nom_court": "Joch", "genre": "mairie", "insee": "66089",
     "annuaire": "f9c7f2ef-8b79-4c1e-8e13-fea7ef0f3421", "site": "https://www.joch.fr/",
     "fabriques": {"joch": ["annonces"], "joch-documents": ["documents"]}},
    {"id": "los-masos", "nom": "Mairie de Los Masos", "nom_court": "Los Masos", "genre": "mairie", "insee": "66104",
     "annuaire": "3e1f3702-0bb2-456c-9e60-04ed89a3180b", "site": "https://mairiedelosmasos.fr/", "fabriques": {}},
    {"id": "marquixanes", "nom": "Mairie de Marquixanes", "nom_court": "Marquixanes", "genre": "mairie",
     "insee": "66103", "annuaire": "92d2ff6e-2db2-496f-b19f-c0b1a3aa19fa", "site": "https://marquixanes.fr/",
     "fabriques": {"marquixanes-documents": ["documents"]}},
    {"id": "nohedes", "nom": "Mairie de Nohèdes", "nom_court": "Nohèdes", "genre": "mairie", "insee": "66122",
     "annuaire": "303b7236-3c9d-4947-ab71-b1ba8a4ebc98", "site": "https://www.nohedes.fr/",
     "fabriques": {"nohedes-documents": ["documents"]}},
    {"id": "nyer", "nom": "Mairie de Nyer", "nom_court": "Nyer", "genre": "mairie", "insee": "66123",
     "annuaire": "5b096ff3-4b7a-4f57-abab-8ccf31697b9e", "site": "https://www.mairie-nyer.com/",
     "fabriques": {"nyer": ["annonces", "documents"]}},
    {"id": "oreilla", "nom": "Mairie d'Oreilla", "nom_court": "Oreilla", "genre": "mairie", "insee": "66128",
     "annuaire": "26450432-cc03-45d2-9203-30668da69c70", "site": "https://www.commune-oreilla.fr/",
     "fabriques": {"oreilla-documents": ["documents"]}},
    {"id": "prades", "nom": "Mairie de Prades", "nom_court": "Prades", "genre": "mairie", "insee": "66149",
     "annuaire": "b02a6925-d253-44df-8963-1fc0e22c47cb", "site": "https://www.prades.com/",
     "fabriques": {"prades": ["annonces"]}},
    {"id": "py", "nom": "Mairie de Py", "nom_court": "Py", "genre": "mairie", "insee": "66155",
     "annuaire": "b5f558f0-ad66-4445-a6f2-3a6e29f81eff", "site": "http://mairiedepy.free.fr/",
     "fabriques": {"py-documents": ["documents"]}},
    {"id": "ria-sirach", "nom": "Mairie de Ria-Sirach", "nom_court": "Ria-Sirach", "genre": "mairie",
     "insee": "66161", "annuaire": "4d965aeb-28ea-4378-83ac-f74efe143682", "site": "https://riasirach.fr/",
     "fabriques": {"ria-sirach-documents": ["documents"]}},
    {"id": "vernet-les-bains", "nom": "Mairie de Vernet-les-Bains", "nom_court": "Vernet-les-Bains",
     "genre": "mairie", "insee": "66222", "annuaire": "acec5b70-8c84-4459-b1ba-0d5252bbf08e",
     "site": "https://www.vernet-les-bains.fr/", "fabriques": {}},
    {"id": "villefranche-de-conflent", "nom": "Mairie de Villefranche-de-Conflent",
     "nom_court": "Villefranche-de-Conflent", "genre": "mairie", "insee": "66223",
     "annuaire": "ff385aab-3f2f-42b9-9c52-05269de41c10", "site": "https://villefranchedeconflent.fr/",
     "fabriques": {"villefranche-de-conflent-documents": ["documents"]}},
    {"id": "vinca", "nom": "Mairie de Vinça", "nom_court": "Vinça", "genre": "mairie", "insee": "66230",
     "annuaire": "f78c6097-ceef-4e03-9b50-1ed804081550", "site": "https://mairiedevinca.fr/", "fabriques": {}},
    {"id": "parc-pyrenees-catalanes", "nom": "Parc naturel régional des Pyrénées catalanes", "nom_court": "Parc",
     "genre": "territoire", "site": "https://www.parc-pyrenees-catalanes.fr/",
     "fabriques": {"parc-pyrenees-catalanes-agenda": ["agenda"]}},
    {"id": "tourisme-conflent-canigo", "nom": "Office de tourisme Conflent Canigó", "nom_court": "Tourisme",
     "genre": "territoire", "site": "https://www.tourisme-canigo.com/",
     "fabriques": {"tourisme-conflent-canigo-agenda": ["agenda"]}},
    {"id": "prefecture-66", "nom": "Préfecture des Pyrénées-Orientales", "nom_court": "Préfecture",
     "genre": "territoire", "site": "https://www.pyrenees-orientales.gouv.fr/",
     "fabriques": {"prefecture-66": ["annonces", "documents"]}},
    {"id": "departement-66", "nom": "Département des Pyrénées-Orientales", "nom_court": "Département",
     "genre": "territoire", "site": "https://www.ledepartement66.fr/", "fabriques": {}},
    {"id": "vigilance-66", "nom": "Vigilance météo · Pyrénées-Orientales", "nom_court": "Météo", "genre": "alerte",
     "alerte": "meteo", "fabriques": {"vigilance-66": ["alertes"]}},
    {"id": "crues-tet", "nom": "Crues de la Têt", "nom_court": "Crues", "genre": "alerte", "alerte": "crues",
     "fabriques": {"crues-tet": ["alertes"]}},
    {"id": "feux-66", "nom": "Feux de forêt · Pyrénées-Orientales", "nom_court": "Feux", "genre": "alerte",
     "alerte": "feux", "fabriques": {"feux-66": ["alertes"]}},
]

# Les vrais flux des sites : la table « Flux d'origine » du README les reprend, ligne pour ligne (un essai le
# vérifie). (source du catalogue, nom dans le README, adresse, rubriques, état, remarque du relevé)
FLUX_ORIGINE = [
    ("cc-conflent-canigo", "CC Conflent Canigó", "https://www.conflentcanigo.fr/blog-feed.xml", ["annonces"],
     "vivant", "Actualités, à jour"),
    ("catllar", "Mairie de Catllar", "https://catllar.fr/feed/", ["annonces"], "vivant",
     "Actualités (la dernière en juillet 2026)"),
    ("vinca", "Mairie de Vinça", "https://mairiedevinca.fr/feed/", ["annonces"], "vivant", "Actualités, à jour"),
    ("los-masos", "Mairie de Los Masos", "https://mairiedelosmasos.fr/feed/", ["annonces"], "vivant",
     "Actualités, à jour"),
    ("ria-sirach", "Mairie de Ria-Sirach", "https://riasirach.fr/feed/", ["annonces"], "vivant", "Actualités, rares"),
    ("ria-sirach", "Mairie de Ria-Sirach · agenda", "https://riasirach.fr/events/feed/", ["agenda"], "vivant",
     "Les événements à venir"),
    ("marquixanes", "Mairie de Marquixanes", "https://marquixanes.fr/feed/", ["annonces"], "vide",
     "Vide : le site ne publie pas d'actualités"),
    ("marquixanes", "Mairie de Marquixanes · agenda", "https://marquixanes.fr/evenements/feed/", ["agenda"], "vide",
     "Vide pour l'instant"),
    ("corneilla-de-conflent", "Mairie de Corneilla-de-Conflent", "https://corneilladeconflent.fr/feed/",
     ["annonces"], "vide", "Vide"),
    ("corneilla-de-conflent", "Mairie de Corneilla-de-Conflent · agenda",
     "https://corneilladeconflent.fr/evenements/feed/", ["agenda"], "vide", "Vide"),
    ("joch", "Mairie de Joch", "https://www.joch.fr/feed/", ["annonces"], "remplace",
     "Un article par année, complété au fil de l'année : on ne voit pas les nouvelles (d'où le flux `joch.xml`)"),
    ("codalet", "Mairie de Codalet", "https://codalet.fr/feed", ["annonces"], "fige", "Figé : rien depuis 2024"),
    ("villefranche-de-conflent", "Mairie de Villefranche-de-Conflent", "https://villefranchedeconflent.fr/feed/",
     ["annonces", "agenda"], "vivant", "Actualités et agenda, à jour"),
    ("fontpedrouse", "Mairie de Fontpédrouse", "https://fontpedrouse.com/feed/", ["annonces", "documents"],
     "vivant", "Actualités et comptes rendus du conseil, à jour"),
    ("campome", "Mairie de Campôme", "https://campome.com/index.php/feed/", ["annonces"], "vide", "Vide"),
    ("nohedes", "Mairie de Nohèdes", "https://www.nohedes.fr/actualites/index.rss",
     ["annonces", "agenda"], "vivant",
     "Actualités, à jour (le flux `/index.rss` de l'accueil ne liste que les pages du site)"),
    ("valmanya", "Mairie de Valmanya", "https://valmanya.com/feed/", ["annonces"], "fige",
     "Figé : rien depuis août 2024"),
    ("parc-pyrenees-catalanes", "Parc naturel régional des Pyrénées catalanes",
     "https://www.parc-pyrenees-catalanes.fr/feed/", ["annonces"], "vivant", "Actualités, à jour"),
    ("parc-pyrenees-catalanes", "Parc naturel régional des Pyrénées catalanes · agenda grand public",
     "https://www.parc-pyrenees-catalanes.fr/categorie-agenda/grand-public/feed/", ["agenda"], "remplace",
     "Événements « Grand public », par date de publication (passés compris ; d'où le flux "
     "`parc-pyrenees-catalanes-agenda.xml`)"),
    ("parc-pyrenees-catalanes", "Parc naturel régional des Pyrénées catalanes · agenda biodiversité",
     "https://www.parc-pyrenees-catalanes.fr/categorie-agenda/biodiversite/feed/", ["agenda"], "remplace",
     "Événements « Biodiversité », par date de publication (passés compris ; d'où le flux "
     "`parc-pyrenees-catalanes-agenda.xml`)"),
    ("tourisme-conflent-canigo", "Office de tourisme Conflent Canigó", "https://www.tourisme-canigo.com/feed/",
     ["annonces"], "vide", "Vide (d'où le flux `tourisme-conflent-canigo-agenda.xml`)"),
    ("departement-66", "Département des Pyrénées-Orientales", "https://www.ledepartement66.fr/feed/", ["annonces"],
     "vivant", "Actualités, à jour"),
    ("departement-66", "Département des Pyrénées-Orientales · agenda", "https://www.ledepartement66.fr/agenda/feed/",
     ["agenda"], "vivant", "Agenda, à jour"),
    ("vernet-les-bains", "Vernet-les-Bains · lettre d'information",
     "https://newsletter-vernetlesbains.blogspot.com/feeds/posts/default", ["annonces"], "vivant",
     "Flux Atom de la lettre d'information de la commune (dernière en juin 2026). Le site de la mairie est en "
     "refonte : on attend le nouveau."),
]

# Copie réduite de chaque vrai flux vivant : adresse d'origine → (identifiant de la copie, extrait permis).
# Extrait permis seulement si les mentions légales du site n'interdisent pas la reproduction ; au moindre doute, False.
COPIES = {
    "https://www.conflentcanigo.fr/blog-feed.xml": ("cc-conflent-canigo-copie", False),
    "https://mairiedelosmasos.fr/feed/": ("los-masos-copie", False),
    "https://villefranchedeconflent.fr/feed/": ("villefranche-de-conflent-copie", False),
    "https://fontpedrouse.com/feed/": ("fontpedrouse-copie", False),
    "https://www.ledepartement66.fr/feed/": ("departement-66-copie", False),
    "https://www.ledepartement66.fr/agenda/feed/": ("departement-66-agenda-copie", False),
    "https://catllar.fr/feed/": ("catllar-copie", True),
    "https://mairiedevinca.fr/feed/": ("vinca-copie", True),
    "https://riasirach.fr/feed/": ("ria-sirach-copie", True),
    "https://riasirach.fr/events/feed/": ("ria-sirach-agenda-copie", True),
    "https://www.nohedes.fr/actualites/index.rss": ("nohedes-copie", True),
    "https://www.parc-pyrenees-catalanes.fr/feed/": ("parc-pyrenees-catalanes-copie", True),
    "https://newsletter-vernetlesbains.blogspot.com/feeds/posts/default": ("vernet-les-bains-copie", True),
}


def catalogue(adresse_publique: str) -> dict:
    """Le contenu de catalogue.json : chaque source avec ses flux fabriqués, puis ses vrais flux vivants."""
    sources = []
    for s in CATALOGUE:
        source = {k: v for k, v in s.items() if k != "fabriques"}
        source["flux"] = [{"adresse": f"{adresse_publique}/{ident}.xml", "rubriques": rubriques, "fabrique": True}
                          for ident, rubriques in s["fabriques"].items()]
        source["flux"] += [{"adresse": adresse, "rubriques": rubriques, "fabrique": False,
                            "copie": f"{adresse_publique}/{COPIES[adresse][0]}.xml"}
                           for ident, _, adresse, rubriques, etat, _ in FLUX_ORIGINE
                           if ident == s["id"] and etat == "vivant"]
        sources.append(source)
    return {"version": 1, "sources": sources}


def ecrire(adresse_publique: str) -> str:
    return json.dumps(catalogue(adresse_publique), ensure_ascii=False, indent=1) + "\n"


def rubriques_declarees(ident: str) -> list[str]:
    """Les rubriques annoncées dans le catalogue pour le flux fabriqué (ou la copie) <ident>.xml."""
    for _, _, adresse, rubriques, _, _ in FLUX_ORIGINE:
        if COPIES.get(adresse, ("",))[0] == ident:
            return rubriques
    return next((s["fabriques"][ident] for s in CATALOGUE if ident in s["fabriques"]), [])
