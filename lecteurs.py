"""Lecteurs de pages : chacun transforme le HTML d'une page en une liste d'entrées.

Une entrée est un dict : guid, titre, lien, extrait (ou ""), date_evenement (ou None),
pdfs (liste d'adresses), categorie.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
from urllib.parse import quote, urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup, NavigableString

LONGUEUR_EXTRAIT = 200
DATE_RE = re.compile(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*(.*?)\s*(?:\.{3}|…)?\s*$", re.S)


def propre(texte: str) -> str:
    """Espaces normalisés et mots mal décodés réparés (« Ã© » → « é »)."""
    if re.search("[ÃÂ][\x80-\xbf\u0152-\u2122]", texte):
        try:
            texte = texte.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            texte = re.sub("Ã\xa0", "à", texte)
    return " ".join(texte.replace("\xa0", " ").split())


def extrait(texte: str, longueur: int = LONGUEUR_EXTRAIT) -> str:
    texte = propre(texte)
    if len(texte) <= longueur:
        return texte
    coupe = texte[:longueur].rsplit(" ", 1)[0]
    return coupe.rstrip(" ,;:.") + "…"


def adresse(base: str, href: str) -> str:
    """Adresse absolue, avec les espaces et accents encodés."""
    parties = urlsplit(urljoin(base, href.strip()))
    chemin = quote(parties.path, safe="/%()_-.~")
    return urlunsplit((parties.scheme, parties.netloc, chemin, parties.query, ""))


def pdfs_de(noeud, base: str) -> list[str]:
    vus: list[str] = []
    for a in noeud.find_all("a", href=True):
        if a["href"].lower().split("?")[0].endswith(".pdf"):
            url = adresse(base, a["href"])
            if url not in vus:
                vus.append(url)
    return vus


def empreinte(*morceaux: str) -> str:
    return hashlib.sha1("|".join(morceaux).encode()).hexdigest()[:12]


def contenu_fillols(html: str):
    soup = BeautifulSoup(html, "html.parser")
    return soup.select_one("#divContent .content") or soup.select_one("#divContent")


# ------------------------------------------------------------------ Fillols
def fillols_calendrier(html: str, url: str) -> list[dict]:
    """Calendrier : « jj/mm/aaaa Titre ... », puis un bloc div#item<nom>.showitem."""
    zone = contenu_fillols(html)
    if zone is None:
        return []
    entrees = []
    for bloc in zone.select("div.showitem[id^=item]"):
        nom = bloc["id"][4:]
        titre, date = "", None
        for frere in bloc.previous_siblings:
            if isinstance(frere, NavigableString):
                m = DATE_RE.match(str(frere))
                if m:
                    try:
                        date = dt.date(int(m[3]), int(m[2]), int(m[1]))
                    except ValueError:
                        date = None
                    titre = propre(m[4])
                    break
        if not titre:
            continue
        entrees.append({
            "guid": f"fillols-calendrier-{nom}",
            "titre": titre,
            "lien": adresse(url, f"/{nom}/calendrier/fr"),
            "extrait": extrait(bloc.get_text(" ")),
            "date_evenement": date,
            "pdfs": pdfs_de(bloc, url),
            "categorie": "Calendrier",
        })
    return entrees


def fillols_actualite(html: str, url: str) -> list[dict]:
    """Page « Actualités » : une seule actualité à la fois, sans date."""
    zone = contenu_fillols(html)
    if zone is None:
        return []
    fort = zone.find("strong")
    titre = propre(fort.get_text(" ")) if fort else ""
    texte = propre(zone.get_text(" "))
    texte = re.sub(r"^actualités\s*", "", texte, flags=re.I)
    if not titre:
        titre = extrait(texte, 80)
    if titre and texte.startswith(titre):
        texte = texte[len(titre):]
    if not titre:
        return []
    return [{
        "guid": f"fillols-actualite-{empreinte(titre)}",
        "titre": titre,
        "lien": url,
        "extrait": extrait(texte),
        "date_evenement": None,
        "pdfs": pdfs_de(zone, url),
        "categorie": "Actualités",
    }]


def fillols_documents(categorie: str):
    """Pages de documents : un PDF = une entrée, avec le nom du fichier pour titre."""

    def lire(html: str, url: str) -> list[dict]:
        zone = contenu_fillols(html)
        if zone is None:
            return []
        entrees, vus = [], set()
        for a in zone.find_all("a", href=True):
            if not a["href"].lower().endswith(".pdf"):
                continue
            lien = adresse(url, a["href"])
            if lien in vus:
                continue
            vus.add(lien)
            nom = propre(a.get_text(" ")) or a["href"].rsplit("/", 1)[-1]
            nom = re.sub(r"\s*\(\d+\)\s*$", "", re.sub(r"\.pdf$", "", nom, flags=re.I))
            entrees.append({
                "guid": f"fillols-document-{empreinte(lien)}",
                "titre": nom[:1].upper() + nom[1:],
                "lien": lien,
                "extrait": "",
                "date_evenement": None,
                "pdfs": [lien],
                "categorie": categorie,
            })
        return entrees

    return lire


# ------------------------------------------------------------------- Prades
def prades_info(html: str, url: str) -> list[dict]:
    """Menu « L'info » : la liste des derniers articles, numérotés (articles-6/6-NNNN-…)."""
    soup = BeautifulSoup(html, "html.parser")
    entrees, vus = [], set()
    for a in soup.find_all("a", href=True):
        m = re.search(r"articles-6/6-(\d+)-", a["href"])
        titre = propre(a.get_text(" "))
        if not m or not titre or titre.lower() in ("l'info", "voir plus") or m[1] in vus:
            continue
        vus.add(m[1])
        entrees.append({
            "guid": f"prades-{m[1]}",
            "titre": titre,
            "lien": adresse(url, a["href"]),
            "extrait": "",
            "date_evenement": None,
            "pdfs": [],
            "categorie": "L'info",
        })
    return entrees
