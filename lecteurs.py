"""Lecteurs de pages : chacun transforme le HTML d'une page en une liste d'entrées.

Une entrée est un dict : guid, titre, lien, extrait (ou ""), date_evenement (ou None),
pdfs (liste d'adresses), categorie.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from urllib.parse import quote, urljoin, urlsplit, urlunsplit

from zoneinfo import ZoneInfo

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


# ------------------------------------------------------- Vigilance Météo-France
# Fichier « carte » de l'API DonneesPubliquesVigilance (descriptif technique Météo-France,
# version du 11/09/2023) : product.periods[] (J et J1), chacune avec timelaps.domain_ids[]
# (un domaine par département), phenomenon_items[] et timelaps_items[] (plages de couleur).
PARIS = ZoneInfo("Europe/Paris")
PHENOMENES = {"1": "vent", "2": "pluie-inondation", "3": "orages", "4": "crues", "5": "neige-verglas",
              "6": "canicule", "7": "grand froid", "8": "avalanches", "9": "vagues-submersion"}
COULEURS = {2: "jaune", 3: "orange", 4: "rouge"}  # 1 = vert : pas d'entrée
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
        "octobre", "novembre", "décembre"]


def _instant(texte: str) -> dt.datetime:
    return dt.datetime.fromisoformat(texte.replace("Z", "+00:00")).astimezone(PARIS)


def _jour(d: dt.date) -> str:
    return f"{JOURS[d.weekday()]} {'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]}"


def _heure(t: dt.datetime) -> str:
    if (t.hour, t.minute) == (0, 0):
        return "minuit"
    return f"{t.hour} h" + (f" {t.minute:02d}" if t.minute else "")


def _plages(items: list, debut: dt.datetime, fin: dt.datetime) -> str:
    """« Jaune de 6 h à 14 h, orange de 14 h à minuit » (seulement les plages au-dessus du vert)."""
    morceaux = []
    for it in items:
        couleur = COULEURS.get(int(it["color_id"]))
        if not couleur:
            continue
        a, b = _instant(it["begin_time"]), _instant(it["end_time"])
        quand = "toute la journée" if a <= debut and b >= fin else f"de {_heure(a)} à {_heure(b)}"
        morceaux.append(f"{couleur} {quand}")
    texte = ", ".join(morceaux)
    return texte[:1].upper() + texte[1:]


def vigilance(departement: str, nom: str, lien: str):
    """Une entrée par jour, phénomène et couleur, à partir du jaune. Liste vide quand tout est vert ;
    ValueError si le fichier n'a plus la forme attendue (c'est alors une panne)."""

    def lire(texte: str, url: str) -> list[dict]:
        try:
            produit = json.loads(texte)["product"]
            mise_a_jour = _instant(produit["update_time"])
            periodes = produit["periods"]
            if not periodes:
                raise ValueError("aucune période")
            entrees, vu = [], False
            for periode in periodes:
                debut, fin = _instant(periode["begin_validity_time"]), _instant(periode["end_validity_time"])
                jour = debut.date()
                for domaine in periode["timelaps"]["domain_ids"]:
                    if str(domaine["domain_id"]) != departement:
                        continue
                    vu = True
                    for ph in domaine.get("phenomenon_items") or []:
                        couleur = COULEURS.get(int(ph["phenomenon_max_color_id"]))
                        phenomene = PHENOMENES.get(str(ph["phenomenon_id"]))
                        if not couleur or not phenomene:
                            continue
                        plages = _plages(ph.get("timelaps_items") or [], debut, fin)
                        morceaux = [f"{nom}.", f"{plages}." if plages else "",
                                    f"Source : Météo-France, bulletin du {mise_a_jour:%d/%m/%Y} à {_heure(mise_a_jour)}."]
                        entrees.append({
                            "guid": f"vigilance-{departement}-{jour.isoformat()}-{ph['phenomenon_id']}-{couleur}",
                            "titre": f"Vigilance {couleur} {phenomene} · {_jour(jour)}",
                            "lien": lien,
                            "extrait": " ".join(m for m in morceaux if m),
                            "date_evenement": jour,
                            "pdfs": [],
                            "categorie": "Vigilance météo",
                        })
        except (KeyError, TypeError, AttributeError) as err:
            raise ValueError(f"forme inattendue ({err!r})") from err
        except json.JSONDecodeError as err:
            raise ValueError("ce n'est pas du JSON") from err
        if not vu:
            raise ValueError(f"le département {departement} n'apparaît pas dans la carte")
        return entrees

    return lire
