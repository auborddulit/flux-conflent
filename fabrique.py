#!/usr/bin/env python3
"""Fabrique de flux : lit les pages publiques des sites sans RSS et écrit un flux RSS par source.

    python fabrique.py --sortie public

Variables d'environnement :
  ADRESSE_PUBLIQUE  adresse où les flux sont publiés (pour garder la date de première
                    parution de chaque entrée), par défaut https://auborddulit.github.io/flux-conflent
  GITHUB_OUTPUT     fourni par GitHub Actions : reçoit « echec=1 » si une page n'a rien donné
  METEO_FRANCE_CLE  clé des API Vigilance et Météo des forêts de Météo-France (secret GitHub, jamais affichée)
"""
from __future__ import annotations

import argparse
import datetime as dt
import email.utils
import html
import http.client
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import urllib.robotparser
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

import catalogue
import lecteurs
import tableau

VERSION = "0.1"
UA = f"flux-conflent/{VERSION} (+https://github.com/auborddulit/flux-conflent)"
ADRESSE_PUBLIQUE = os.environ.get("ADRESSE_PUBLIQUE", "https://auborddulit.github.io/flux-conflent").rstrip("/")
MEDIA = "http://search.yahoo.com/mrss/"
ATOM = "http://www.w3.org/2005/Atom"
EV = "http://purl.org/rss/1.0/modules/event/"  # module « événement » du RSS (mod_event)
DC = "http://purl.org/dc/elements/1.1/"  # Dublin Core
ET.register_namespace("media", MEDIA)
ET.register_namespace("atom", ATOM)
ET.register_namespace("ev", EV)
ET.register_namespace("dc", DC)

TITRES_CORNEILLA = ("h1", "h2", "h3", "h4", "h5")  # ses séances sont sous des h5

SOURCES = [
    {
        "id": "fillols",
        "insee": "66078",
        "nom": "Mairie de Fillols",
        "site": "https://www.fillols.fr/",
        "description": "Calendrier et actualités de fillols.fr (non officiel).",
        "pages": [
            ("Fillols · calendrier", "https://www.fillols.fr/calendrier/le-village/fr", lecteurs.fillols_calendrier),
            ("Fillols · actualité", "https://www.fillols.fr/actualites/accueil/fr", lecteurs.fillols_actualite),
        ],
    },
    {
        "id": "fillols-documents",
        "insee": "66078",
        "nom": "Mairie de Fillols · documents",
        "site": "https://www.fillols.fr/",
        "description": "PDF publiés sur fillols.fr : comptes rendus, arrêtés, La Fulla (non officiel).",
        "pages": [
            ("Fillols · comptes rendus", "https://www.fillols.fr/comptes-rendus-du-conseil-municipal/la-mairie/fr",
             lecteurs.fillols_documents("Comptes rendus du conseil municipal")),
            ("Fillols · documents officiels", "https://www.fillols.fr/documents-officiels-arretes-municipaux/la-mairie/fr",
             lecteurs.fillols_documents("Documents officiels et arrêtés")),
            ("Fillols · La Fulla", "https://www.fillols.fr/la-fulla/la-mairie/fr", lecteurs.fillols_documents("La Fulla")),
        ],
    },
    {
        "id": "prades",
        "insee": "66149",
        "nom": "Mairie de Prades",
        "site": "https://www.prades.com/",
        "description": "Titres des articles « L'info » de prades.com, sans extrait (non officiel).",
        "sans_extrait": True,
        "pages": [("Prades · L'info", "https://www.prades.com/", lecteurs.prades_info)],
    },
    {
        "id": "marquixanes-documents",
        "insee": "66103",
        "nom": "Mairie de Marquixanes · comptes rendus",
        "site": "https://marquixanes.fr/",
        "description": "Comptes rendus du conseil municipal publiés en PDF sur marquixanes.fr (non officiel).",
        "pages": [("Marquixanes · comptes rendus du conseil", "https://marquixanes.fr/comptes-rendus-du-conseil/",
                   lecteurs.marquixanes_comptes_rendus)],
    },
    {
        "id": "ria-sirach-documents",
        "insee": "66161",
        "nom": "Mairie de Ria-Sirach · bulletins",
        "site": "https://riasirach.fr/",
        "description": "Bulletins municipaux publiés en PDF sur riasirach.fr (non officiel).",
        "pages": [("Ria-Sirach · bulletins municipaux", "https://riasirach.fr/bulletin/", lecteurs.ria_sirach_bulletins)],
    },
    {
        "id": "fuilla-documents",
        "insee": "66085",
        "nom": "Mairie de Fuilla · documents",
        "site": "https://www.fuilla.fr/",
        "description": "PDF publiés sur fuilla.fr : délibérations, procès-verbaux, arrêtés, bulletin « Fuilla infos » "
                       "(non officiel).",
        "pages": [
            ("Fuilla · délibérations", "https://www.fuilla.fr/deliberations", lecteurs.liste_pdf("fuilla", "Délibérations")),
            ("Fuilla · procès-verbaux", "https://www.fuilla.fr/proces-verbaux",
             lecteurs.liste_pdf("fuilla", "Procès-verbaux", titre=lecteurs.fuilla_proces_verbal)),
            ("Fuilla · arrêtés", "https://www.fuilla.fr/arretes", lecteurs.liste_pdf("fuilla", "Arrêtés")),
            ("Fuilla · bulletin", "https://www.fuilla.fr/fuilla-infos",
             lecteurs.liste_pdf("fuilla", "Fuilla infos", titre=lecteurs.fuilla_bulletin)),
        ],
    },
    {
        "id": "corneilla-de-conflent",
        "insee": "66057",
        "nom": "Mairie de Corneilla-de-Conflent",
        "site": "https://corneilladeconflent.fr/",
        "description": "Titres des actualités « A la une » de corneilladeconflent.fr, sans extrait (non officiel).",
        "sans_extrait": True,  # la reproduction des textes est soumise à autorisation de la mairie
        "pages": [("Corneilla-de-Conflent · à la une", "https://corneilladeconflent.fr/", lecteurs.corneilla_a_la_une)],
    },
    {
        "id": "corneilla-de-conflent-documents",
        "insee": "66057",
        "nom": "Mairie de Corneilla-de-Conflent · documents",
        "site": "https://corneilladeconflent.fr/",
        "description": "PDF publiés sur corneilladeconflent.fr : délibérations, procès-verbaux, arrêtés, "
                       "décisions du maire (non officiel).",
        "pages": [
            ("Corneilla-de-Conflent · délibérations", "https://corneilladeconflent.fr/deliberation/",
             lecteurs.dflip_documents("corneilla", "Délibérations", TITRES_CORNEILLA)),
            ("Corneilla-de-Conflent · procès-verbaux", "https://corneilladeconflent.fr/proces-verbal/",
             lecteurs.dflip_documents("corneilla", "Procès-verbaux", TITRES_CORNEILLA)),
            ("Corneilla-de-Conflent · arrêtés", "https://corneilladeconflent.fr/arretes/", lecteurs.dflip_documents("corneilla", "Arrêtés", TITRES_CORNEILLA)),
            ("Corneilla-de-Conflent · décisions du maire", "https://corneilladeconflent.fr/decisions-du-maire/",
             lecteurs.dflip_documents("corneilla", "Décisions du maire", TITRES_CORNEILLA)),
        ],
    },
    {
        "id": "joch",
        "insee": "66089",
        "nom": "Mairie de Joch",
        "site": "https://www.joch.fr/",
        "description": "Les nouvelles de la page « Actus » de joch.fr, une entrée par nouvelle (non officiel).",
        "pages": [("Joch · actus", "https://www.joch.fr/elementor-2765/", lecteurs.joch_actus)],
    },
    {
        "id": "joch-documents",
        "insee": "66089",
        "nom": "Mairie de Joch · délibérations",
        "site": "https://www.joch.fr/",
        "description": "Délibérations et comptes rendus du conseil municipal publiés en PDF sur joch.fr (non officiel).",
        "pages": [("Joch · délibérations", "https://www.joch.fr/bulletins-municipaux/",
                   lecteurs.liste_pdf("joch", "Délibérations", zone="article", titre=lecteurs.joch_deliberation))],
    },
    {
        "id": "codalet-documents",
        "insee": "66052",
        "nom": "Mairie de Codalet · bulletin",
        "site": "https://codalet.fr/",
        "description": "Le bulletin « Codalet Infos » en PDF, tel qu'il paraît sur l'accueil de codalet.fr (non officiel).",
        "pages": [("Codalet · Codalet Infos", "https://codalet.fr/",
                   lecteurs.liste_pdf("codalet", "Codalet Infos", zone="body", titre=lecteurs.codalet_bulletin))],
    },
    {
        "id": "villefranche-de-conflent-documents",
        "insee": "66223",
        "nom": "Mairie de Villefranche-de-Conflent · documents",
        "site": "https://villefranchedeconflent.fr/",
        "description": "Les PDF publiés par villefranchedeconflent.fr : procès-verbaux, délibérations, arrêtés et "
                       "ordres du jour du conseil municipal (non officiel).",
        "pages": [
            ("Villefranche · procès-verbaux", "https://villefranchedeconflent.fr/mairie-et-ville/vie-municipale/proces-verbaux/",
             lecteurs.liste_pdf("villefranche", "Procès-verbaux", zone="div.entry-content")),
            ("Villefranche · délibérations", "https://villefranchedeconflent.fr/mairie-et-ville/deliberations/",
             lecteurs.liste_pdf("villefranche", "Délibérations", zone="div.entry-content")),
            ("Villefranche · arrêtés", "https://villefranchedeconflent.fr/mairie-et-ville/vie-municipale/arretes/",
             lecteurs.liste_pdf("villefranche", "Arrêtés", zone="div.entry-content")),
            ("Villefranche · ordres du jour", "https://villefranchedeconflent.fr/mairie-et-ville/vie-municipale/ordre-du-jour/",
             lecteurs.liste_pdf("villefranche", "Ordres du jour", zone="div.entry-content")),
        ],
    },
    {
        "id": "nyer",
        "insee": "66123",
        "nom": "Mairie de Nyer",
        "site": "https://www.mairie-nyer.com/",
        "description": "Les actualités et les procès-verbaux du conseil municipal de mairie-nyer.com : titre et lien "
                       "seulement, le site interdit la reproduction de ses textes (non officiel).",
        "sans_extrait": True,
        "pages": [
            ("Nyer · actualités", "https://www.mairie-nyer.com/actualites.html", lecteurs.nyer_liste("actu", "Actualités")),
            ("Nyer · procès-verbaux", "https://www.mairie-nyer.com/vie-municipale-proces-verbaux.html",
             lecteurs.nyer_liste("pv", "Procès-verbaux")),
        ],
    },
    {
        "id": "arboussols",
        "insee": "66007",
        "nom": "Mairie d'Arboussols",
        "site": "https://arboussols.fr/fr/",
        "description": "Les actualités, les comptes rendus (délibérations, arrêtés, procès-verbaux) et la gazette "
                       "d'arboussols.fr : titre et lien seulement (non officiel).",
        "sans_extrait": True,
        "pages": [
            ("Arboussols · actualités", "https://arboussols.fr/fr/nw/2437996/actualites-1580", lecteurs.neopse_actualites("arboussols")),
            ("Arboussols · comptes rendus", "https://arboussols.fr/fr/rp/2438425/comptes-rendus-184",
             lecteurs.neopse_comptes_rendus("arboussols")),
            ("Arboussols · la gazette", "https://arboussols.fr/fr/rb/2003588/la-gazette-5",
             lecteurs.neopse_publications("arboussols", "La gazette")),
        ],
    },
    {
        "id": "campome-documents",
        "insee": "66034",
        "nom": "Mairie de Campôme · documents",
        "site": "https://campome.com/",
        "description": "Les PDF publiés par campome.com : délibérations du conseil municipal, arrêtés, gazette "
                       "(non officiel).",
        "pages": [
            ("Campôme · conseils municipaux", "https://campome.com/index.php/comptes-rendus-de-conseils-municipaux/",
             lecteurs.liste_pdf("campome", "Conseils municipaux", zone="div.entry-content")),
            ("Campôme · arrêtés", "https://campome.com/index.php/bulletins-municipaux/",
             lecteurs.liste_pdf("campome", "Arrêtés", zone="div.entry-content")),
            ("Campôme · gazettes", "https://campome.com/index.php/gazettes/", lecteurs.liste_pdf("campome", "Gazette", zone="div.entry-content")),
            ("Campôme · accueil", "https://campome.com/", lecteurs.liste_pdf("campome", "Gazette", zone="div.entry-content")),
        ],
    },
    {
        "id": "baillestavy",
        "insee": "66013",
        "nom": "Mairie de Baillestavy",
        "site": "https://www.baillestavy.fr/",
        "description": "Les procès-verbaux du conseil municipal de baillestavy.fr, à mesure qu'ils paraissent (non officiel).",
        "assembler": lecteurs.garder_historique(20),  # la page ne montre que le dernier procès-verbal
        "pages": [
            ("Baillestavy · conseil municipal",
             "https://www.baillestavy.fr/comptes-rendus-du-conseil-municipal/la-mairie/compte-rendu-du-conseil-municipal/fr",
             lecteurs.baillestavy_proces_verbal),
        ],
    },
    {
        "id": "py-documents",
        "insee": "66155",
        "nom": "Mairie de Py · conseil municipal",
        "site": "http://mairiedepy.free.fr/",
        "description": "Les comptes rendus et les convocations du conseil municipal publiés en PDF sur "
                       "mairiedepy.free.fr (non officiel).",
        "pages": [
            ("Py · comptes rendus", "http://mairiedepy.free.fr/COMPTE_PDF/",
             lecteurs.liste_pdf("py", "Comptes rendus", zone="body", titre=lecteurs.py_document)),
            ("Py · convocations", "http://mairiedepy.free.fr/COMPTE_CONVOC/",
             lecteurs.liste_pdf("py", "Convocations", zone="body", titre=lecteurs.py_document)),
        ],
    },
    {
        "id": "nohedes-documents",
        "insee": "66122",
        "nom": "Mairie de Nohèdes · documents",
        "site": "https://www.nohedes.fr/",
        "description": "Les PDF publiés par nohedes.fr : arrêtés, affichage, délibérations (non officiel).",
        "pages": [
            ("Nohèdes · arrêtés", "http://www.nohedes.fr/actes-reglementaires/arretes.html", lecteurs.liste_pdf("nohedes", "Arrêtés", zone="body", exclure=lecteurs.NOHEDES_URBANISME)),
            ("Nohèdes · affichage", "http://www.nohedes.fr/actes-reglementaires/affichage.html", lecteurs.liste_pdf("nohedes", "Affichage", zone="body", exclure=lecteurs.NOHEDES_URBANISME)),
            ("Nohèdes · délibérations", "http://www.nohedes.fr/actes-reglementaires/deliberations.html",
             lecteurs.liste_pdf("nohedes", "Délibérations", zone="body", exclure=lecteurs.NOHEDES_URBANISME)),
        ],
    },
    {
        "id": "oreilla-documents",
        "insee": "66128",
        "nom": "Mairie d'Oreilla · documents",
        "site": "https://www.commune-oreilla.fr/",
        "description": "Les PDF publiés par commune-oreilla.fr : bulletins municipaux, convocations et "
                       "procès-verbaux du conseil (non officiel).",
        "pages": [
            ("Oreilla · infos municipales", "https://www.commune-oreilla.fr/infos-municipale",
             lecteurs.liste_pdf("oreilla", "Documents", zone="body", titre=lecteurs.oreilla_document)),
        ],
    },
    {
        "id": "cc-conflent-canigo-actes",
        "nom": "CC Conflent Canigó · délibérations",
        "site": "https://www.conflentcanigo.fr/",
        "description": "Délibérations du conseil communautaire publiées en PDF sur conflentcanigo.fr : objet, date "
                       "de la séance et lien vers le PDF, sans extrait (non officiel).",
        "sans_extrait": True,
        "pages": [("CC Conflent Canigó · délibérations",
                   "https://www.conflentcanigo.fr/institution/d%C3%A9liberations",
                   lecteurs.cc_conflent_canigo_deliberations)],
    },
    {
        "id": "parc-pyrenees-catalanes-agenda",
        "nom": "Parc naturel régional des Pyrénées catalanes · agenda",
        "site": "https://www.parc-pyrenees-catalanes.fr/",
        "description": "Agenda du Parc naturel régional des Pyrénées catalanes : titre, dates, court extrait et lien "
                       "(non officiel ; source : parc-pyrenees-catalanes.fr).",
        "vide_normal": True,  # un agenda sans événement à venir ; la forme de la page est vérifiée par le lecteur
        "pages": [("Parc des Pyrénées catalanes · agenda",
                   "https://www.parc-pyrenees-catalanes.fr/decouvrir/pratique/agenda", lecteurs.pnr_agenda)],
    },
    {
        "id": "tourisme-conflent-canigo-agenda",
        "nom": "Office de tourisme Conflent Canigó · agenda",
        "site": "https://www.tourisme-canigo.com/",
        "description": "Agenda de l'office de tourisme Conflent Canigó : titre, commune, date et lien, sans extrait "
                       "(non officiel).",
        "sans_extrait": True,
        "vide_normal": True,
        "pages": [(f"Office de tourisme · agenda, page {n}", lecteurs.adresse_agenda_canigo(n),
                   lecteurs.tourisme_canigo_agenda, {"absent_normal": n > 1}) for n in range(1, 5)],
    },
    {
        "id": "prefecture-66",
        "nom": "Préfecture des Pyrénées-Orientales",
        "site": "https://www.pyrenees-orientales.gouv.fr/",
        "description": "Les communiqués de presse, les mises à jour du point sécheresse et les recueils des actes "
                       "administratifs de la préfecture des Pyrénées-Orientales (non officiel). Source : préfecture "
                       "des Pyrénées-Orientales, Licence Ouverte Etalab 2.0.",
        # Les communiqués du mois d'avant et les anciens points sécheresse quittent les pages lues : on les garde.
        "assembler": lecteurs.garder_historique(80),
        "pages": [
            ("Préfecture · communiqués du mois", lecteurs.adresse_communiques(0), lecteurs.prefecture_communiques,
             {"absent_normal": True}),
            ("Préfecture · communiqués du mois d'avant", lecteurs.adresse_communiques(-1),
             lecteurs.prefecture_communiques),
            ("Préfecture · sécheresse",
             f"{lecteurs.PREFECTURE_66}/Actions-de-l-Etat/Environnement-eau-risques-naturels-et-technologiques/"
             "Eau-et-Peche/Reglementation-de-l-Eau/Secheresse/Point-sur-la-situation-et-sur-les-restrictions-d-usages-de-l-eau",
             lecteurs.prefecture_secheresse),
            ("Préfecture · recueil des actes administratifs", lecteurs.adresse_recueils, lecteurs.prefecture_recueils,
             {"absent_normal": lecteurs.debut_d_annee}),
        ],
    },
    {
        "id": "vigilance-66",
        "nom": "Vigilance météo · Pyrénées-Orientales",
        "site": "https://vigilance.meteofrance.fr/fr/pyrenees-orientales",
        "description": "Vigilance Météo-France des Pyrénées-Orientales, aujourd'hui et demain, à partir du jaune "
                       "(non officiel). Source : Météo-France, Licence Ouverte 2.0.",
        "vide_normal": True,  # tout est vert : aucune entrée, ce n'est pas une panne
        "pages": [("Vigilance · Pyrénées-Orientales",
                   "https://public-api.meteofrance.fr/public/DPVigilance/v1/cartevigilance/encours",
                   lecteurs.vigilance("66", "Pyrénées-Orientales",
                                      "https://vigilance.meteofrance.fr/fr/pyrenees-orientales"),
                   {"cle": "METEO_FRANCE_CLE", "accepte": "application/json"})],  # envoyée dans l'en-tête « apikey », jamais affichée
    },
    {
        "id": "crues-tet",
        "nom": "Crues de la Têt",
        "site": "https://www.vigicrues.gouv.fr/territoire/21",
        "description": "Vigilance crues du tronçon « Têt » et hauteur de la Têt à Marquixanes, juste en aval de Prades "
                       "(non officiel). Sources : © Vigicrues, Hub'Eau, Licence Ouverte.",
        "vide_normal": True,  # vert depuis le début : aucune entrée, ce n'est pas une panne
        "assembler": lecteurs.crues("crues-tet", "la Têt"),
        "pages": [
            ("Vigicrues · tronçon Têt", "https://www.vigicrues.gouv.fr/territoire/rss?CdEntVigiCru=MO12",
             lecteurs.vigicrues_troncon("MO12")),
            ("Hub'Eau · la Têt à Marquixanes",
             "https://hubeau.eaufrance.fr/api/v2/hydrometrie/observations_tr?code_entite=Y044401001"
             "&grandeur_hydro=H&size=1&sort=desc&fields=code_station,date_obs,resultat_obs",
             lecteurs.hubeau_hauteur("Y044401001", "Marquixanes")),
        ],
    },
    {
        "id": "feux-66",
        "nom": "Feux de forêt · Pyrénées-Orientales",
        "site": "https://www.risque-prevention-incendie.fr/pyrenees-orientales",
        "description": "Danger de feux de forêt dans les Pyrénées-Orientales (Météo des forêts, à partir de « modéré ») "
                       "et accès au massif du Conflent (interdictions orange et rouge), en saison (non officiel). "
                       "Sources : Météo-France, préfecture des Pyrénées-Orientales, Licence Ouverte.",
        "vide_normal": True,  # hors saison ou danger faible : rien à dire, ce n'est pas une panne
        "assembler": lecteurs.feux("feux-66", "Pyrénées-Orientales", "Conflent"),
        "pages": [
            ("Météo des forêts · Pyrénées-Orientales",
             "https://public-api.meteofrance.fr/public/DPMeteoForets/v1/carte/departement/encours"
             "?format=csv&echeance=J1J2&id-departement=66",
             lecteurs.meteo_forets("66"),
             {"cle": "METEO_FRANCE_CLE", "absent_normal": True}),  # 404 hors saison
            ("Accès aux massifs · Conflent aujourd'hui", lecteurs.adresse_massifs("66", 0),
             lecteurs.massif("663", "Conflent", 0),
             {"absent_normal": lecteurs.hors_saison_massifs}),  # 404 hors saison ; en saison, c'est une panne
            ("Accès aux massifs · Conflent demain", lecteurs.adresse_massifs("66", 1),
             lecteurs.massif("663", "Conflent", 1),
             {"absent_normal": True}),  # la carte de demain ne paraît qu'entre 17 h et 18 h
        ],
    },
]


def _copie(ident_source: str, nom: str, adresse: str, rubriques: list[str]) -> dict:
    """La source qui recopie, en réduit, un vrai flux (demande D de Mairie Poppins, § 9)."""
    ident, extrait_permis = catalogue.COPIES[adresse]
    mairie = next(s for s in catalogue.CATALOGUE if s["id"] == ident_source)
    contenu = "titre, date, court extrait et lien" if extrait_permis else "titre, date et lien, sans extrait"
    return {
        "id": ident,
        **({"insee": mairie["insee"]} if "insee" in mairie else {}),
        "nom": f"{nom} · copie",
        "site": mairie["site"],
        "description": f"Copie réduite de {adresse} pour la version web de Mairie Poppins : {contenu} (non officiel). "
                       "Dans un lecteur RSS, suivre plutôt le vrai flux.",
        "rubriques": rubriques,  # l'entrée se range dans celles que le catalogue annonce pour le vrai flux
        "sans_extrait": not extrait_permis,
        "vide_normal": True,  # le flux répond, mais n'annonce rien ; sa forme est vérifiée par le lecteur
        "pages": [(f"{nom} · copie", adresse, lecteurs.flux_d_origine(extrait_permis))],
    }


COPIES = [_copie(ident, nom, adresse, rubriques)
          for ident, nom, adresse, rubriques, etat, _ in catalogue.FLUX_ORIGINE if etat == "vivant"]


# ------------------------------------------------------------------ réseau
DUREE_MAX = 90  # secondes pour lire une page en entier : un site qui répond au compte-gouttes ne bloque pas tout


_injoignables: dict[str, str] = {}  # site → erreur : on ne le rappelle plus pendant cette fabrication


def lire(url: str, entetes: dict[str, str] | None = None) -> str:
    site = urlsplit(url).netloc
    if site in _injoignables:
        raise urllib.error.URLError(f"site déjà injoignable dans cette fabrication : {_injoignables[site]}")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fr", **(entetes or {})})
    fin = time.monotonic() + DUREE_MAX
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            morceaux = []
            while morceau := r.read1(65536):  # rend ce qui est arrivé, sans attendre 64 Ko
                morceaux.append(morceau)
                if time.monotonic() > fin:
                    raise TimeoutError(f"lecture plus longue que {DUREE_MAX} secondes")
            brut = b"".join(morceaux)
            jeu = r.headers.get_content_charset() or "utf-8"
    except urllib.error.HTTPError:
        raise  # le site a répondu (404, 500…) : il reste joignable
    except (urllib.error.URLError, TimeoutError, OSError) as err:
        cause = getattr(err, "reason", err)
        # Seulement un site qui ne répond pas du tout (délai, réseau, nom inconnu) : un serveur qui ferme la
        # connexion a répondu (Météo-France le fait pour son robots.txt). Les flux publiés restent relus un par un.
        if not isinstance(cause, http.client.HTTPException) and site != urlsplit(ADRESSE_PUBLIQUE).netloc:
            _injoignables[site] = str(cause)
        raise
    try:
        return brut.decode("utf-8")
    except UnicodeDecodeError:
        return brut.decode("cp1252" if jeu.lower() in ("iso-8859-1", "latin-1") else jeu, errors="replace")


_robots: dict[str, urllib.robotparser.RobotFileParser | None] = {}


def autorise(url: str) -> bool:
    """Respecte le robots.txt du site (un fichier absent ou illisible n'interdit rien)."""
    p = urlsplit(url)
    racine = f"{p.scheme}://{p.netloc}"
    if racine not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            texte = lire(racine + "/robots.txt")
            rp.parse(texte.splitlines() if "<html" not in texte.lower() else [])
            _robots[racine] = rp
        except (urllib.error.URLError, TimeoutError, OSError):
            _robots[racine] = None
    rp = _robots[racine]
    return rp is None or rp.can_fetch(UA, url)


def precedent(source_id: str) -> tuple[str | None, dict[str, str], list[dict]]:
    """Le flux publié la dernière fois : son texte, la date de parution de chaque entrée,
    et ses entrées dans l'ordre du flux (pour les sources qui gardent un historique)."""
    try:
        texte = lire(f"{ADRESSE_PUBLIQUE}/{source_id}.xml")
        racine = ET.fromstring(texte)
    except (urllib.error.URLError, TimeoutError, OSError, ET.ParseError):
        return None, {}, []
    dates, anciennes = {}, []
    for item in racine.iter("item"):
        g, d = item.findtext("guid"), item.findtext("pubDate")
        if g and d:
            dates[g] = d
        if g:
            anciennes.append({
                "guid": g, "titre": item.findtext("title") or "", "lien": item.findtext("link") or "",
                "extrait": item.findtext("description") or "", "date_evenement": None,
                "pdfs": [m.get("url") for m in item.iter(f"{{{MEDIA}}}content") if m.get("url")],
                "categorie": next((c.text or "" for c in item.findall("category") if c.get("domain") is None), ""),
            })
            ancienne = anciennes[-1]
            for cle, balise in (("debut", f"{{{EV}}}startdate"), ("date_fin", f"{{{EV}}}enddate"),
                                ("lieu", f"{{{EV}}}location"), ("date_document", f"{{{DC}}}date")):
                if item.findtext(balise):
                    ancienne[cle] = item.findtext(balise)
    return texte, dates, anciennes


# ------------------------------------------------------------- rangement
# Mots fixes que lit l'appli Mairie Poppins (demande A de mairie-poppins, docs/demandes-flux-conflent.md).
# les 226 communes des Pyrénées-Orientales (code officiel géographique de l'INSEE) : nom → code INSEE
COMMUNES = {nom: code for code, nom in (ligne.split(";") for ligne in
            (Path(__file__).parent / "communes-66.csv").read_text(encoding="utf-8").splitlines()[1:])}


def simple(texte: str) -> str:
    """Minuscules, sans accents, apostrophes droites, tirets et espaces simplifiés."""
    texte = unicodedata.normalize("NFKD", texte.replace("’", "'"))
    texte = "".join(c for c in texte if not unicodedata.combining(c)).lower()
    return " ".join(texte.split())


COMMUNES_SIMPLES = {simple(nom).replace("-", " "): (nom, code) for nom, code in COMMUNES.items()}

# catégorie écrite par le lecteur (passée par simple()) → (rubrique, type) ; type « titre » : d'après le titre
RANGEMENT = {
    "actualites": ("annonces", None), "l'info": ("annonces", None), "a la une": ("annonces", None),
    "communiques de presse": ("annonces", None), "secheresse": ("annonces", None),
    "comptes rendus": ("documents", "conseil"), "comptes rendus du conseil": ("documents", "conseil"),
    "comptes rendus du conseil municipal": ("documents", "conseil"), "conseils municipaux": ("documents", "conseil"),
    "proces-verbaux": ("documents", "conseil"), "convocations": ("documents", "conseil"),
    "ordres du jour": ("documents", "conseil"),
    "deliberations": ("documents", "deliberations"),
    "deliberations du conseil communautaire": ("documents", "deliberations"),
    "arretes": ("documents", "arretes"), "decisions du maire": ("documents", "arretes"),
    "documents officiels et arretes": ("documents", "arretes"),
    "recueil des actes administratifs": ("documents", "arretes"),
    "la fulla": ("documents", "bulletins"), "la gazette": ("documents", "bulletins"),
    "gazette": ("documents", "bulletins"), "codalet infos": ("documents", "bulletins"),
    "fuilla infos": ("documents", "bulletins"), "bulletin municipal": ("documents", "bulletins"),
    "affichage": ("documents", "titre"), "documents": ("documents", "titre"),
    "vigilance meteo": ("alertes", None), "vigilance crues": ("alertes", None),
    "hauteur d'eau": ("alertes", None), "feux de foret": ("alertes", None),
}
TYPES_DU_TITRE = [  # dans cet ordre : « Délibération du conseil municipal » est une délibération
    (re.compile(r"deliberation"), "deliberations"),
    (re.compile(r"arrete|decision"), "arretes"),
    (re.compile(r"conseil municipal|comptes? rendus?|proces[\s-]*verba|convocation|ordres? du jour"), "conseil"),
    (re.compile(r"bulletin|gazette|journal"), "bulletins"),
]
_inconnues: set[tuple[str, str]] = set()  # (source, catégorie) déjà signalées dans le journal


def type_du_titre(titre: str) -> str | None:
    t = simple(titre)
    return next((nom for motif, nom in TYPES_DU_TITRE if motif.search(t)), None)


def ranger(source: dict, e: dict) -> tuple[str, str | None]:
    """(rubrique, type) d'une entrée, d'après sa catégorie (et son titre quand la catégorie ne suffit pas)."""
    if source.get("rubriques"):
        return ranger_copie(source["rubriques"], e)
    cat, titre = simple(e.get("categorie") or ""), e.get("titre") or ""
    if cat.startswith("agenda"):
        return "agenda", None
    if cat == "calendrier":
        return "agenda", ("conseil" if simple(titre).startswith("conseil municipal") else None)
    if cat in RANGEMENT:
        rubrique, sorte = RANGEMENT[cat]
        return rubrique, ((type_du_titre(titre) or "autres") if sorte == "titre" else sorte)
    if (source["id"], cat) not in _inconnues:  # à ajouter à RANGEMENT
        _inconnues.add((source["id"], cat))
        print(f"::warning::{source['nom']} — catégorie inconnue « {e.get('categorie')} » : rangée d'après le titre")
    if source["id"].endswith(("-documents", "-actes")):
        return "documents", type_du_titre(titre) or "autres"
    return "annonces", None


MOTS_AGENDA = re.compile(r"\b(calendriers?|agendas?|evenements?|sorties|manifestations?)\b")  # les mêmes que l'appli


def ranger_copie(rubriques: list[str], e: dict) -> tuple[str, str | None]:
    """(rubrique, type) d'une entrée recopiée : chaque site a ses propres catégories (« Non classé », « CM 2026 »),
    on ne la range donc que dans les rubriques annoncées pour son flux ; dans le doute, la première."""
    titre, cats = e.get("titre") or "", [simple(c) for c in e.get("categories") or []]
    rubrique = rubriques[0]
    if "agenda" in rubriques and (e["date_evenement"] or any(MOTS_AGENDA.search(c) for c in cats)):
        rubrique = "agenda"
    elif "documents" in rubriques:
        sorte = (type_du_titre(titre) or next(filter(None, map(type_du_titre, cats)), None)
                 or ("conseil" if any(re.match(r"cm \d{4}$", c) for c in cats) else None))
        if sorte:
            return "documents", sorte
    if rubrique == "agenda" and simple(titre).startswith("conseil municipal"):
        return "agenda", "conseil"
    return rubrique, None


def commune_du_lieu(lieu: str) -> tuple[str, str] | None:
    """(nom, code INSEE) quand le lieu est exactement une commune de COMMUNES (« ST » vaut « Saint »)."""
    lieu = re.sub(r"^(st|ste)\b\.?", lambda m: {"st": "saint", "ste": "sainte"}[m[1]], simple(lieu).replace("-", " "))
    return COMMUNES_SIMPLES.get(" ".join(lieu.split()))


MOIS_SIMPLES = ["janvier", "fevrier", "mars", "avril", "mai", "juin", "juillet", "aout", "septembre", "octobre",
                "novembre", "decembre"]
_MOIS = "|".join(MOIS_SIMPLES)
DATES_DU_TITRE = [
    (re.compile(r"(?<!\d)(\d{1,2})[/.](\d{1,2})[/.](\d{4})(?!\d)"), "jma"),
    (re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)"), "amj"),
    (re.compile(rf"(?<!\d)(\d{{1,2}})(?:er)?\s+({_MOIS})\s+(\d{{4}})(?!\d)"), "jMa"),
    (re.compile(rf"\b({_MOIS})\s+(\d{{4}})(?!\d)"), "Ma"),
]


def date_du_titre(titre: str) -> str | None:
    """« … du 03/06/2021 » → 2021-06-03 ; « 17 décembre 2026 » → 2026-12-17 ; « juin 2025 » → 2025-06."""
    t = simple(titre)
    for motif, forme in DATES_DU_TITRE:
        m = motif.search(t)
        if not m:
            continue
        try:
            if forme == "jma":
                return dt.date(int(m[3]), int(m[2]), int(m[1])).isoformat()
            if forme == "amj":
                return dt.date(int(m[1]), int(m[2]), int(m[3])).isoformat()
            if forme == "jMa":
                return dt.date(int(m[3]), MOIS_SIMPLES.index(m[2]) + 1, int(m[1])).isoformat()
            return f"{int(m[2]):04d}-{MOIS_SIMPLES.index(m[1]) + 1:02d}"
        except ValueError:
            continue
    return None


def _iso(valeur) -> str | None:
    return valeur.isoformat() if hasattr(valeur, "isoformat") else (valeur or None)


# -------------------------------------------------------------------- flux
def ecrire_flux(source: dict, entrees: list[dict], dates: dict[str, str], maintenant: dt.datetime) -> str:
    rss = ET.Element("rss", {"version": "2.0"})
    canal = ET.SubElement(rss, "channel")
    ET.SubElement(canal, "title").text = source["nom"]
    ET.SubElement(canal, "link").text = source["site"]
    ET.SubElement(canal, "description").text = source["description"]
    ET.SubElement(canal, "language").text = "fr"
    ET.SubElement(canal, "generator").text = UA
    ET.SubElement(canal, f"{{{ATOM}}}link", {"href": f"{ADRESSE_PUBLIQUE}/{source['id']}.xml",
                                            "rel": "self", "type": "application/rss+xml"})
    ET.SubElement(canal, "lastBuildDate").text = email.utils.format_datetime(maintenant)
    for e in entrees:
        item = ET.SubElement(canal, "item")
        ET.SubElement(item, "title").text = e["titre"]
        ET.SubElement(item, "link").text = e["lien"]
        ET.SubElement(item, "guid", {"isPermaLink": "false"}).text = e["guid"]
        # « parution » : la date que donne le vrai flux (copies) ; sinon, celle où la fabrique a vu l'entrée
        ET.SubElement(item, "pubDate").text = (e.get("parution") or dates.get(e["guid"])
                                               or email.utils.format_datetime(maintenant))
        for categorie in e.get("categories", [e["categorie"]]):  # toujours en premier, sans domain
            ET.SubElement(item, "category").text = categorie
        rubrique, sorte = ranger(source, e)
        ET.SubElement(item, "category", {"domain": "rubrique"}).text = rubrique
        if sorte:
            ET.SubElement(item, "category", {"domain": "type"}).text = sorte
        lieu = e.get("lieu")
        commune = commune_du_lieu(lieu) if lieu else None
        insee = source.get("insee") or (commune[1] if commune else None)
        if insee:
            ET.SubElement(item, "category", {"domain": "commune"}).text = insee
        texte = "" if source.get("sans_extrait") else e["extrait"]
        debut, fin = e["date_evenement"], e.get("date_fin")
        if debut:
            quand = (f"Du {debut:%d/%m/%Y} au {fin:%d/%m/%Y}" if hasattr(fin, "strftime") and f"{fin:%Y-%m-%d}" != f"{debut:%Y-%m-%d}"
                     else f"Le {debut:%d/%m/%Y}")
            texte = f"{quand}. {texte}".strip()
        if texte:
            ET.SubElement(item, "description").text = texte
        if rubrique == "agenda":
            debut_iso = _iso(debut) or e.get("debut")  # « debut » : relu dans le flux publié
            fin_iso = _iso(fin)
            if debut_iso:
                ET.SubElement(item, f"{{{EV}}}startdate").text = debut_iso
            if fin_iso and fin_iso != debut_iso:
                ET.SubElement(item, f"{{{EV}}}enddate").text = fin_iso
            if lieu:
                ET.SubElement(item, f"{{{EV}}}location").text = commune[0] if commune else lieu
        elif rubrique == "documents":
            quand_doc = e.get("date_document") or _iso(debut) or date_du_titre(e["titre"])
            if quand_doc:
                ET.SubElement(item, f"{{{DC}}}date").text = quand_doc
        for pdf in e["pdfs"]:
            ET.SubElement(item, f"{{{MEDIA}}}content", {"url": pdf, "type": "application/pdf", "medium": "document"})
    ET.indent(rss)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(rss, encoding="unicode") + "\n"


def fabriquer(source: dict, maintenant: dt.datetime) -> tuple[str | None, list[str], list[dict]]:
    """Renvoie le texte du flux (ou None), les problèmes rencontrés et l'état de chaque page."""
    ancien, dates, anciennes = precedent(source["id"])
    entrees, problemes, pages, lectures = [], [], [], []

    def pour_le_tableau(e: dict) -> dict:
        vue = e.get("parution") or dates.get(e["guid"])
        return {"titre": e["titre"], "lien": e["lien"],
                "date_evenement": f"{e['date_evenement']:%Y-%m-%d}" if e["date_evenement"] else None,
                "vue": (email.utils.parsedate_to_datetime(vue) if vue else maintenant).isoformat()}

    for numero, (nom, url, lecteur, *reglages) in enumerate(source["pages"]):
        options = reglages[0] if reglages else {}
        if callable(url):  # adresse qui dépend du jour (un fichier par jour)
            url = url(maintenant)
        page = {"id": f"{source['id']}-{numero + 1}", "nom": nom, "url": url,
                "flux": f"{ADRESSE_PUBLIQUE}/{source['id']}.xml", "etat": "ok", "entrees": []}
        pages.append(page)
        if not autorise(url):
            page["etat"] = "interdit"
            problemes.append(f"{url} : interdit par le robots.txt du site")
            continue
        entetes = {}
        if options.get("cle"):  # la clé n'est envoyée qu'à la page qui la demande
            cle = os.environ.get(options["cle"], "").strip()
            if not cle:
                page["etat"] = "cle"
                problemes.append(f"{url} : la clé {options['cle']} manque dans les secrets GitHub")
                continue
            entetes = {"apikey": cle}
        if options.get("accepte"):
            entetes["Accept"] = options["accepte"]
        absent_normal = options.get("absent_normal", False)
        if callable(absent_normal):
            absent_normal = absent_normal(maintenant)
        try:
            trouvees = lecteur(lire(url, entetes), url)
        except urllib.error.HTTPError as err:  # le message ne contient jamais la clé
            if err.code == 404 and absent_normal:  # hors saison, ou pas encore paru
                page["etat"], page["resume"] = "rien", "pas de fichier en ce moment (hors saison, ou pas encore paru)"
                print(f"  {url} : rien à signaler, {page['resume']}")
                lectures.append([])
                continue
            if options.get("cle") and err.code in (401, 403):
                page["etat"] = "cle"
                problemes.append(f"{url} : clé refusée ou expirée (erreur {err.code})")
            else:
                page["etat"] = "injoignable"
                problemes.append(f"{url} : page injoignable (erreur {err.code})")
            continue
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            page["etat"] = "injoignable"
            problemes.append(f"{url} : page injoignable ({err})")
            continue
        except ValueError as err:
            page["etat"] = "vide"
            problemes.append(f"{url} : la page n'a plus la forme attendue ({err})")
            continue
        if not trouvees:
            if source.get("vide_normal"):
                page["etat"] = "rien"
            else:
                page["etat"] = "vide"
                problemes.append(f"{url} : la page ne donne plus aucune entrée (le site a peut-être changé)")
        print(f"  {url} : {len(trouvees)} entrée(s)")
        for e in trouvees:
            quand = f"{e['date_evenement']:%d/%m/%Y} " if e["date_evenement"] else ""
            print(f"    - {quand}{e['titre']}" + (f" · {len(e['pdfs'])} PDF" if e["pdfs"] and e["lien"] not in e["pdfs"] else ""))
        lectures.append(trouvees)
        if source.get("assembler"):  # ce sont des lectures (couleur, hauteur…), pas encore des entrées
            page["resume"] = trouvees[0]["titre"] if trouvees else ""
        else:
            page["entrees"] = [pour_le_tableau(e) for e in trouvees]
            entrees.extend(trouvees)
    if problemes:
        return ancien, problemes, pages
    if source.get("assembler"):
        entrees = source["assembler"](lectures, anciennes, maintenant)
        pages[0]["entrees"] = [pour_le_tableau(e) for e in entrees]
        print(f"  → {len(entrees)} entrée(s) dans le flux")
        for e in entrees:
            print(f"    - {e['titre']}" + (" (nouvelle)" if e["guid"] not in dates else ""))
    uniques: dict[str, dict] = {}
    for e in entrees:  # une entrée vue sur plusieurs pages garde sa première forme (son premier jour d'agenda)
        uniques.setdefault(e["guid"], e)
    return ecrire_flux(source, list(uniques.values()), dates, maintenant), [], pages


def page_index(sources: list[dict], copies: list[dict]) -> str:
    lignes, lignes_copies = ("\n".join(
        f'<li><a href="{s["id"]}.xml">{html.escape(s["nom"])}</a> — {html.escape(s["description"])}</li>'
        for s in liste) for liste in (sources, copies))
    return f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>flux-conflent</title>
<meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="font-family:sans-serif;max-width:40em;margin:2em auto;padding:0 1em">
<h1>flux-conflent</h1>
<p>Flux RSS <strong>non officiels</strong> fabriqués à partir des pages publiques de sites de communes du Conflent
qui n'en proposent pas. Chaque entrée renvoie à la page d'origine, qui fait foi.</p>
<ul>
{lignes}
</ul>
<h2>Copies de vrais flux</h2>
<p>Ces sites ont leur propre flux RSS : c'est lui qu'il faut suivre dans un lecteur. La fabrique n'en publie une copie
réduite que pour la version web de Mairie Poppins, car un navigateur ne peut pas lire ces sites directement.</p>
<ul>
{lignes_copies}
</ul>
<p><a href="tableau.html">Tableau de bord</a> · <a href="catalogue.json">Catalogue des flux</a> · <a href="https://github.com/auborddulit/flux-conflent">Code source</a></p>
</body></html>
"""


def rubriques_hors_catalogue(ident: str, texte: str) -> set[str]:
    """Les rubriques écrites dans le flux que le catalogue n'annonce pas pour lui."""
    return set(re.findall(r'<category domain="rubrique">(\w+)</category>', texte)) - set(
        catalogue.rubriques_declarees(ident))


def main() -> int:
    sys.stdout.reconfigure(line_buffering=True)  # le journal montre chaque page dès qu'elle est lue
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", default="public")
    args = ap.parse_args()
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    maintenant = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    echec, toutes_pages, en_panne = False, [], []
    for source in SOURCES + COPIES:
        print(f"{source['nom']} :")
        texte, problemes, pages = fabriquer(source, maintenant)
        toutes_pages.extend(pages)
        for p in problemes:
            print(f"::error::{source['nom']} — {p}")
            echec = True
        if texte:
            (sortie / f"{source['id']}.xml").write_text(texte, encoding="utf-8")
            print(f"  → {source['id']}.xml" + (" (flux précédent gardé)" if problemes else ""))
            for rubrique in sorted(rubriques_hors_catalogue(source["id"], texte)):  # à ajouter dans catalogue.py
                print(f"::warning::{source['nom']} — rubrique « {rubrique} » absente du catalogue")
    (sortie / "catalogue.json").write_text(catalogue.ecrire(ADRESSE_PUBLIQUE), encoding="utf-8")
    en_panne = [p for p in toutes_pages if p["etat"] not in tableau.SANS_PANNE]
    (sortie / "index.html").write_text(page_index(SOURCES, COPIES), encoding="utf-8")
    etat = tableau.etat_suivant(tableau.etat_precedent(ADRESSE_PUBLIQUE, lire), toutes_pages, maintenant)
    tableau.ecrire(sortie, etat, maintenant)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"echec={1 if echec else 0}\n")
            f.write("pannes=" + " ; ".join(f"{p['nom']} ({tableau.ETATS[p['etat']].lower()})" for p in en_panne) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
