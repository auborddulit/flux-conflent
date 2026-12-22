"""Lecteurs de pages : chacun transforme le HTML d'une page en une liste d'entrées.

Une entrée est un dict : guid, titre, lien, extrait (ou ""), date_evenement (ou None),
pdfs (liste d'adresses), categorie.
"""
from __future__ import annotations

import csv
import datetime as dt
import email.utils
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from urllib.parse import quote, unquote, urljoin, urlsplit, urlunsplit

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


# ------------------------------------------------- Pages de PDF (plusieurs communes)
TITRES_RUBRIQUE = ("h1", "h2", "h3", "h4")
# Titres de document qui ne disent pas de quoi il s'agit : on y ajoute la rubrique (« Séance du … »).
TITRE_VAGUE = re.compile(r"(liste des? d[ée]lib[ée]rations?|ordre du jour|ouvrir le (document|book))", re.I)


def _rubrique(noeud, titres=TITRES_RUBRIQUE) -> str:
    """Le titre (h1 à h4) qui précède un lien dans la page : « Procès Verbaux 2026 », « 2025 »…"""
    titre = noeud.find_previous(list(titres))
    return propre(titre.get_text(" ")) if titre else ""


def dflip_documents(prefixe: str, categorie: str, titres=TITRES_RUBRIQUE):
    """Pages WordPress avec l'extension dFlip (Marquixanes, Corneilla-de-Conflent) : pour chaque document un
    lien a._df_thumb#df_<n>, suivi d'un <script> qui contient l'adresse du PDF (« https:\\/\\/…pdf »).
    Sans titre, le lien dit « Ouvrir le document » : on prend alors la rubrique et le nom du fichier.
    Un titre vague (« LISTE DES DELIBERATIONS ») reçoit la rubrique : « Liste des délibérations · Séance du … ».
    `titres` : les balises des rubriques (Corneilla range ses séances sous des h5)."""

    def lire(html: str, url: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        entrees, vus = [], set()
        for a in soup.select("a._df_thumb[id^=df_]"):
            script = a.find_next("script")
            m = re.search(r'"((?:https?:)?\\?/\\?/[^"]+?\.pdf)"', script.string or "") if script else None
            if not m:
                continue
            try:
                source = json.loads(f'"{m[1]}"')
            except json.JSONDecodeError:
                continue
            lien = adresse(url, source)
            if lien in vus:
                continue
            vus.add(lien)
            titre = propre(a.get_text(" "))
            if not titre or re.fullmatch(r"ouvrir le (document|book)", titre, re.I):
                rubrique = _rubrique(a, titres)
                nom = re.sub(r"[-_]+", " ", source.rsplit("/", 1)[-1][:-4])
                titre = f"Conseil municipal{' ' + rubrique if rubrique else ''} · {nom}"
            elif TITRE_VAGUE.fullmatch(titre):
                rubrique = _rubrique(a, titres)
                titre = titre.capitalize().replace("deliberation", "délibération") + (f" · {rubrique}" if rubrique else "")
            entrees.append({
                "guid": f"{prefixe}-document-{empreinte(lien)}",
                "titre": titre[:1].upper() + titre[1:],
                "lien": lien,
                "extrait": "",
                "date_evenement": None,
                "pdfs": [lien],
                "categorie": categorie,
            })
        return entrees

    return lire


LIEN_VAGUE = re.compile(r"(t[ée]l[ée]charger|lien|voir|ouvrir)?", re.I)


def _texte_de_ligne(a) -> str:
    """Le texte de l'élément de liste qui contient le lien, sans les « Télécharger » (Villefranche)."""
    ligne = a.find_parent("li")
    if ligne is None:
        return ""
    return propre(re.sub(r"\bt[ée]l[ée]charger\b", " ", ligne.get_text(" "), flags=re.I))


def liste_pdf(prefixe: str, categorie: str, zone: str = "main", titre=None, exclure=None):
    """Page qui liste des liens vers des PDF (Fuilla, Joch, Codalet, Villefranche) : un PDF = une entrée. Le
    titre est le texte du lien (ou, s'il ne dit rien, comme « Télécharger », celui de la ligne de liste qui le
    contient), ou `titre(texte, rubrique, nom_du_fichier)` ; un lien sans titre est laissé de côté, comme celui
    dont le titre ou le nom de fichier répond à l'expression `exclure` (des documents qui nomment des habitants)."""

    def lire(html: str, url: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        cadre = soup.select_one(zone)
        if cadre is None:
            return []
        entrees, vus = [], set()
        for a in cadre.find_all("a", href=True):
            if not a["href"].lower().split("?")[0].endswith(".pdf"):
                continue
            lien = adresse(url, a["href"])
            if lien in vus:
                continue
            vus.add(lien)
            texte = propre(a.get_text(" "))
            if LIEN_VAGUE.fullmatch(texte):
                texte = _texte_de_ligne(a)
            fichier = re.sub(r"\.pdf$", "", unquote(urlsplit(lien).path.rsplit("/", 1)[-1]), flags=re.I)
            if re.match(r"(/|https?:)", texte) or texte.lower().split("?")[0].endswith(".pdf"):
                texte = re.sub(r"[-_]+", " ", fichier).strip()  # le lien affiche son adresse (Nohèdes)
            nom = titre(texte, _rubrique(a), fichier) if titre else texte
            if not nom or (exclure and (re.search(exclure, nom, re.I) or re.search(exclure, fichier, re.I))):
                continue
            entrees.append({
                "guid": f"{prefixe}-document-{empreinte(lien)}",
                "titre": nom[:1].upper() + nom[1:],
                "lien": lien,
                "extrait": "",
                "date_evenement": None,
                "pdfs": [lien],
                "categorie": categorie,
            })
        return entrees

    return lire


# ---------------------------------------------------------------- Nyer
def nyer_liste(prefixe: str, categorie: str):
    """Pages « Actualités » et « Procès verbaux » de mairie-nyer.com (site Leguide66) : des <li class="item">
    avec <titre>, <texte>, <url> et <date>. Les mentions légales interdisent de reproduire les textes : la
    source est sans extrait, on ne garde que le titre et le lien."""

    def lire(html: str, url: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        entrees, vus = [], set()
        for item in soup.select("li.item"):
            titre, cible = item.find("titre"), item.find("url")
            if titre is None or cible is None or not propre(titre.get_text(" ")):
                continue
            chemin = propre(cible.get_text())
            lien = adresse(url, chemin)
            if lien in vus:
                continue
            vus.add(lien)
            limace = re.sub(r"/index\.html$", "", chemin).rstrip("/").rsplit("/", 1)[-1]
            entrees.append({
                "guid": f"nyer-{prefixe}-{limace or empreinte(lien)}",
                "titre": propre(titre.get_text(" ")),
                "lien": lien,
                "extrait": "",
                "date_evenement": None,
                "pdfs": [],
                "categorie": categorie,
            })
        return entrees

    return lire


# ------------------------------------------------------- Arboussols (Neopse)
def _neopse_numero(lien: str) -> str:
    """Le numéro de la fiche dans l'adresse : /fr/nw/2437996/2838916/la-cabana-del-troc → 2838916."""
    m = re.search(r"/(\d+)(?:/[^/]*)?$", urlsplit(lien).path)
    return m[1] if m else empreinte(lien)


def _entree_simple(guid: str, titre: str, lien: str, categorie: str, pdfs=()) -> dict:
    return {"guid": guid, "titre": titre, "lien": lien, "extrait": "", "date_evenement": None,
            "pdfs": list(pdfs), "categorie": categorie}


def neopse_actualites(prefixe: str):
    """Page « Actualités » d'un site Neopse (Réseau des communes) : des div.card avec un h2.card-title."""

    def lire(html: str, url: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        entrees, vus = [], set()
        for carte in soup.select("div.card"):
            titre = carte.select_one(".card-title")
            a = titre.find_parent("a", href=True) if titre else None
            if a is None or not propre(titre.get_text(" ")):
                continue
            lien = adresse(url, a["href"])
            if lien not in vus:
                vus.add(lien)
                entrees.append(_entree_simple(f"{prefixe}-actu-{_neopse_numero(lien)}", propre(titre.get_text(" ")),
                                              lien, "Actualités"))
        return entrees

    return lire


def neopse_comptes_rendus(prefixe: str):
    """Page « Comptes rendus » d'un site Neopse : un tableau, une ligne tr.eLink par document (date, lien, nom)."""

    def lire(html: str, url: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        entrees, vus = [], set()
        for ligne in soup.select("tr.eLink"):
            a = ligne.find("a", href=True)
            titre = propre(a.get_text(" ")) if a else ""
            if not titre:
                continue
            lien = adresse(url, a["href"])
            if lien not in vus:
                vus.add(lien)
                entrees.append(_entree_simple(f"{prefixe}-compte-rendu-{_neopse_numero(lien)}", titre, lien,
                                              "Comptes rendus"))
        return entrees

    return lire


def neopse_publications(prefixe: str, categorie: str):
    """Page de publications d'un site Neopse (« La gazette ») : un bloc div.col-sm-8 par numéro, avec un h3
    (le titre), un p (la date) et les fichiers à télécharger (api.neopse.com/…/files/download/<n>)."""

    def lire(html: str, url: str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        entrees, vus = [], set()
        for bloc in soup.select("div.col-sm-8"):
            fichiers = [adresse(url, a["href"]) for a in bloc.find_all("a", href=True) if "/files/download/" in a["href"]]
            titre = bloc.find(["h2", "h3", "h4"])
            if not fichiers or titre is None or not propre(titre.get_text(" ")):
                continue
            date = titre.find_next_sibling("p")
            nom = propre(titre.get_text(" "))
            if date is not None and not date.get("class") and propre(date.get_text(" ")):
                nom += f" · {propre(date.get_text(' '))}"
            if fichiers[0] not in vus:
                vus.add(fichiers[0])
                entrees.append(_entree_simple(f"{prefixe}-publication-{_neopse_numero(fichiers[0])}", nom,
                                              fichiers[0], categorie, fichiers))
        return entrees

    return lire


# ---------------------------------------------------------------- Baillestavy
def garder_historique(nombre: int):
    """Assembleur pour une page qui ne montre que sa dernière publication (Baillestavy) : les entrées lues,
    puis celles du flux publié la fois d'avant qui n'y sont plus, jusqu'à `nombre`."""

    def assembler(lectures: list[list[dict]], anciennes: list[dict], maintenant: dt.datetime) -> list[dict]:
        lues = [e for lecture in lectures for e in lecture]
        vus = {e["guid"] for e in lues}
        return (lues + [e for e in anciennes if e["guid"] not in vus])[:nombre]

    return assembler


def baillestavy_proces_verbal(html: str, url: str) -> list[dict]:
    """Page « Compte rendu du Conseil Municipal » (même fabricant que Fillols) : elle montre le dernier
    procès-verbal en entier, titré « Procès verbal du conseil municipal du … ». Une entrée par procès-verbal."""
    zone = contenu_fillols(html)
    if zone is None:
        return []
    for fort in zone.find_all(["strong", "b", "u"]):
        titre = propre(fort.get_text(" "))
        if re.match(r"proc[eè]s[\s-]*verbal", titre, re.I):
            break
    else:
        return []
    texte = propre(zone.get_text(" "))
    suite = texte.split(titre, 1)[-1]
    phrase = re.split(r"(?<=[.])\s", suite.strip(), maxsplit=1)[0]
    return [{
        "guid": f"baillestavy-proces-verbal-{empreinte(titre.lower())}",
        "titre": titre[:1].upper() + titre[1:],
        "lien": url,
        "extrait": extrait(phrase),
        "date_evenement": None,
        "pdfs": pdfs_de(zone, url),
        "categorie": "Procès-verbaux",
    }]


# ---------------------------------------------------------------- Py
def py_document(texte: str, rubrique: str, fichier: str) -> str:
    """Dossiers de mairiedepy.free.fr : « 2026-01-22 crCM.pdf » → « Compte rendu du conseil municipal du
    22/01/2026 », « 2026-12-17 convocCM.pdf » → « Convocation au conseil municipal du 17/12/2026 »."""
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})\s*(cr|convoc)", fichier, re.I)
    if not m:
        return texte
    quoi = "Compte rendu du" if m[4].lower() == "cr" else "Convocation au"
    return f"{quoi} conseil municipal du {m[3]}/{m[2]}/{m[1]}"


# ---------------------------------------------------------------- Nohèdes
# Arrêtés d'urbanisme (déclarations préalables, « dp… ») : leur titre donne le nom du demandeur.
NOHEDES_URBANISME = r"(^|[\s_-])dp([\s_-]|\d)|non[\s_-]+opposition|d[ée]claration[\s_-]+pr[ée]alable"


# ---------------------------------------------------------------- Oreilla
def oreilla_document(texte: str, rubrique: str, fichier: str) -> str:
    """Le bouton d'une convocation dit seulement « Conseil Municipal 20 mars 2026 »."""
    if "convoc" in fichier.lower() and not texte.lower().startswith("convocation"):
        return f"Convocation · {texte}"
    return texte


# -------------------------------------------------------------- Marquixanes
marquixanes_comptes_rendus = dflip_documents("marquixanes", "Comptes rendus du conseil")


# ---------------------------------------------------------------- Fuilla
def fuilla_bulletin(texte: str, rubrique: str, fichier: str) -> str:
    """« n°66 Cliquez ici » → « Fuilla infos n°66 »."""
    texte = re.sub(r"\s*clique[zr][\s-]*ici\s*$", "", texte, flags=re.I).strip()
    if not texte:
        return ""
    return texte if texte.lower().startswith("fuilla") else f"Fuilla infos {texte}"


def fuilla_proces_verbal(texte: str, rubrique: str, fichier: str) -> str:
    """« 3 novembre » sous « Procès Verbaux 2026 » → « Procès-verbal du conseil municipal du 3 novembre 2026 »."""
    if not texte:
        return ""
    annee = re.search(r"\b(20\d\d)\b", rubrique)
    if annee and annee[1] not in texte:
        texte = f"{texte} {annee[1]}"
    return f"Procès-verbal du conseil municipal du {texte}"


# ------------------------------------------------------------------- Joch
def joch_deliberation(texte: str, rubrique: str, fichier: str) -> str:
    """« 10 mars 2026 (compte rendu) » → « Conseil municipal du 10 mars 2026 (compte rendu) »."""
    return f"Conseil municipal du {re.sub(r'[(] ', '(', texte)}" if texte else ""


def joch_actus(html: str, url: str) -> list[dict]:
    """Page « Actus » : les articles de l'année (« 2026 », « 2025 »…) sont des billets que la mairie complète au fil
    des mois, une partie (titre <h2> ou <h3>) par nouvelle. Le vrai flux du site n'annonce que le billet de
    l'année : ici, une entrée par partie, avec le premier paragraphe et ses PDF. Les plus récentes d'abord."""
    soup = BeautifulSoup(html, "html.parser")
    entrees, vus = [], set()
    for article in soup.select("article.blog-entry"):
        resume = article.select_one(".blog-entry-summary")
        titre_billet = article.select_one(".entry-title a[href]")
        if resume is None:
            continue
        lien = adresse(url, titre_billet["href"]) if titre_billet else url
        for titre in resume.find_all(["h2", "h3"]):
            nom = propre(titre.get_text(" ")).rstrip(".")
            if not nom:
                continue
            textes, pdfs = [], []
            for frere in titre.find_next_siblings():
                if frere.name in ("h2", "h3"):
                    break
                if frere.name == "p" and not textes:
                    textes.append(frere.get_text(" "))
                for a in ([frere] if frere.name == "a" else frere.find_all("a", href=True)):
                    if a.get("href", "").lower().split("?")[0].endswith(".pdf"):
                        pdf = adresse(url, a["href"])
                        if pdf not in pdfs:
                            pdfs.append(pdf)
            texte = extrait(" ".join(textes))
            guid = f"joch-actu-{empreinte(nom, texte[:60] or (pdfs[0] if pdfs else ''))}"
            if guid in vus:
                continue
            vus.add(guid)
            entrees.append({"guid": guid, "titre": nom[:1].upper() + nom[1:], "lien": lien, "extrait": texte,
                            "date_evenement": None, "pdfs": pdfs, "categorie": "Actualités"})
            if len(entrees) >= HISTORIQUE_ACTUS:
                return entrees
    return entrees


HISTORIQUE_ACTUS = 40


# ------------------------------------------------------- Corneilla-de-Conflent
def corneilla_a_la_une(html: str, url: str) -> list[dict]:
    """Accueil, bloc « A la une » (extension The Events Calendar, catégorie « actualité ») : un article.act-post
    par actualité, titre dans h2.entry-title. Titre et lien seulement : la reproduction est soumise à autorisation."""
    soup = BeautifulSoup(html, "html.parser")
    entrees, vus = [], set()
    for article in soup.select("article.act-post"):
        a = article.select_one(".entry-title a[href]")
        if a is None:
            continue
        lien = adresse(url, a["href"])
        nom = propre(a.get_text(" "))
        if not nom or lien in vus:
            continue
        vus.add(lien)
        cle = lien.rstrip("/").rsplit("/", 1)[-1]
        entrees.append({"guid": f"corneilla-une-{cle}", "titre": nom, "lien": lien, "extrait": "",
                        "date_evenement": None, "pdfs": [], "categorie": "A la une"})
    return entrees


# ----------------------------------------------------------------- Codalet
def codalet_bulletin(texte: str, rubrique: str, fichier: str) -> str:
    """« Codalet-Infos-N°62 » → « Codalet Infos N°62 » (seuls les PDF « Codalet Infos » de l'accueil)."""
    fichier = unquote(fichier)
    if not re.match(r"codalet[-_ ]infos", fichier, flags=re.I):
        return ""
    return re.sub(r"[-_]+", " ", fichier).strip()


# --------------------------------------------------------------- Ria-Sirach
def ria_sirach_bulletins(html: str, url: str) -> list[dict]:
    """Page « Bulletin » (WordPress, Elementor) : une liste de liens vers les PDF, « n°35 Juillet 2026 ».
    Le guid vient du numéro et de la date, pas de l'adresse : le site a déjà déposé de nouveau d'anciens
    bulletins (le n° 31 de juillet 2024 est rangé dans 2026/07)."""
    soup = BeautifulSoup(html, "html.parser")
    entrees, vus = [], set()
    for a in soup.select("li.elementor-icon-list-item a[href]"):
        if not a["href"].lower().split("?")[0].endswith(".pdf"):
            continue
        nom = propre(a.get_text(" "))
        if not nom or nom in vus:
            continue
        vus.add(nom)
        lien = adresse(url, a["href"])
        entrees.append({
            "guid": f"ria-sirach-bulletin-{empreinte(nom.lower().replace(' ', ''))}",
            "titre": f"Bulletin municipal {nom}",
            "lien": lien,
            "extrait": "",
            "date_evenement": None,
            "pdfs": [lien],
            "categorie": "Bulletin municipal",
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


# ------------------------------------------------------------ Crues (Vigicrues)
# Flux RSS officiel de Vigicrues limité à un tronçon (https://www.vigicrues.gouv.fr/categorie/4) : un item
# « <tronçon> : <couleur> », dont la description donne « (<code>) » et le territoire.
COULEURS_CRUES = ("vert", "jaune", "orange", "rouge")
HISTORIQUE_CRUES = 10


def vigicrues_troncon(code: str):
    """Rend une seule « lecture » : la couleur du tronçon et l'heure de la mise à jour.
    ValueError si le tronçon n'est plus dans le flux ou si sa couleur est inconnue."""

    def lire(texte: str, url: str) -> list[dict]:
        try:
            racine = ET.fromstring(texte.strip().encode())
        except ET.ParseError as err:
            raise ValueError("ce n'est pas du RSS") from err
        for item in racine.iter("item"):
            description = item.findtext("description") or ""
            if f"({code})" not in description:
                continue
            nom, _, couleur = (item.findtext("title") or "").rpartition(" : ")
            couleur = couleur.strip().lower()
            if not nom or couleur not in COULEURS_CRUES:
                raise ValueError(f"couleur inconnue ({item.findtext('title')!r})")
            try:
                quand = email.utils.parsedate_to_datetime(item.findtext("pubDate") or "").astimezone(PARIS)
            except (TypeError, ValueError) as err:
                raise ValueError("date de mise à jour illisible") from err
            territoire = re.search(r"territoire de vigilance crues\s*:\s*([^<\n]+)", description)
            lien = (item.findtext("link") or "https://www.vigicrues.gouv.fr/").strip()
            return [{
                "guid": f"vigicrues-{code}",
                "titre": f"{propre(nom)} : {couleur}",
                "lien": lien.replace("http://", "https://", 1),
                "extrait": "", "date_evenement": None, "pdfs": [], "categorie": "Vigilance crues",
                "troncon": propre(nom), "code": code, "couleur": couleur, "mise_a_jour": quand,
                "territoire": propre(territoire[1]) if territoire else "",
            }]
        raise ValueError(f"le tronçon {code} n'est plus dans le flux")

    return lire


def _metres(mm: float) -> str:
    return f"{mm / 1000:.2f}".replace(".", ",") + " m"


def hubeau_hauteur(station: str, nom: str):
    """API Hub'Eau Hydrométrie, observations temps réel (hauteurs en millimètres) : la dernière mesure.
    ValueError si la station ne donne aucune mesure."""

    def lire(texte: str, url: str) -> list[dict]:
        try:
            mesures = json.loads(texte)["data"]
            if not mesures:
                raise ValueError(f"la station {station} ne donne aucune mesure")
            m = max(mesures, key=lambda x: x["date_obs"])
            quand = dt.datetime.fromisoformat(m["date_obs"].replace("Z", "+00:00")).astimezone(PARIS)
            mm = float(m["resultat_obs"])
        except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as err:
            raise ValueError(f"forme inattendue ({err!r})") from err
        return [{
            "guid": f"hubeau-{station}",
            "titre": f"{_metres(mm)} le {quand:%d/%m} à {_heure(quand)}",
            "lien": f"https://www.vigicrues.gouv.fr/station/{station}",
            "extrait": "", "date_evenement": None, "pdfs": [], "categorie": "Hauteur d'eau",
            "station": nom, "hauteur_mm": mm, "quand": quand,
        }]

    return lire


def crues(prefixe: str, riviere: str):
    """Assemble le flux des crues : une entrée à chaque changement de couleur du tronçon (le retour au vert
    compris), avec la dernière hauteur d'eau. Tant que la couleur ne change pas, la dernière entrée garde
    son guid (pas de nouvelle annonce) et seule la hauteur se met à jour. Rien tant que tout est vert
    depuis le début. On garde les HISTORIQUE_CRUES dernières entrées."""

    def assembler(lectures: list[list[dict]], anciennes: list[dict], maintenant: dt.datetime) -> list[dict]:
        etat, mesure = lectures[0][0], lectures[1][0]
        couleur = etat["couleur"]
        derniere = anciennes[0] if anciennes else None
        couleur_avant = derniere["guid"].split("-")[-2] if derniere else None
        if derniere is None and couleur == "vert":
            return []
        morceaux = [
            f"Vigilance crues {couleur} sur le tronçon {etat['troncon']}"
            + (f" ({etat['territoire']})." if etat["territoire"] else "."),
            f"Hauteur de {riviere} à {mesure['station']} : {mesure['titre']}.",
            f"Sources : © Vigicrues, mise à jour du {etat['mise_a_jour']:%d/%m/%Y} à {_heure(etat['mise_a_jour'])} ;"
            " Hub'Eau pour la hauteur.",
        ]
        if couleur == couleur_avant:
            guid, titre = derniere["guid"], derniere["titre"]
            suite = anciennes[1:]
        else:
            guid = f"{prefixe}-{couleur}-{etat['mise_a_jour']:%Y%m%d%H%M}"
            titre = (f"Crues de {riviere} : retour au vert" if couleur == "vert"
                     else f"Crues de {riviere} : vigilance {couleur}")
            suite = anciennes
        nouvelle = {"guid": guid, "titre": titre, "lien": etat["lien"], "extrait": " ".join(morceaux),
                    "date_evenement": None, "pdfs": [], "categorie": "Vigilance crues"}
        return ([nouvelle] + suite)[:HISTORIQUE_CRUES]

    return assembler


# ------------------------------------------------------- Feux de forêt (saison d'été)
# Météo des forêts (Météo-France, API DonneesPubliquesMeteoForets) : niveau de danger de feux du département
# pour demain (J1) et après-demain (J2), de juin à septembre. Hors saison, l'API répond 404 ou un CSV vide.
NIVEAUX_DANGER = {1: "faible", 2: "modéré", 3: "élevé", 4: "très élevé"}
COULEURS_DANGER = {1: "vert", 2: "jaune", 3: "orange", 4: "rouge"}
# Carte d'accès aux massifs forestiers des préfectures (risque-prevention-incendie.fr) : un fichier JSON par
# jour, publié entre 17 h et 18 h pour le lendemain, de mi-juin à mi-septembre. Niveaux d'un massif :
# 0 rien, 1 jaune (modéré), 2 orange (élevé), 3 rouge (exceptionnel).
MASSIFS = "https://www.risque-prevention-incendie.fr"
NIVEAUX_MASSIF = {0: "aucun niveau", 1: "jaune, prudence", 2: "orange, véhicules interdits sur les pistes",
                  3: "rouge, accès interdit"}
TITRES_MASSIF = {2: "véhicules interdits sur les pistes", 3: "accès interdit"}
REGLES_MASSIF = {  # d'après la page de la préfecture « Réglementation applicable relative à la circulation
    # dans les massifs et l'utilisation de certains matériels à risques »
    2: "Risque élevé : véhicules à moteur interdits sur les pistes non revêtues du massif (sauf propriétaires "
       "et ayants droit) ; matériels pouvant faire des étincelles de 6 h à 13 h seulement.",
    3: "Risque exceptionnel : pistes et sentiers du massif interdits à tous, à pied, à cheval, à vélo ou en "
       "véhicule (sauf résidents) ; matériels pouvant faire des étincelles interdits.",
}
LIEN_METEO_FORETS = "https://meteofrance.com/meteo-des-forets"
HISTORIQUE_FEUX = 20


def _relatif(jour: dt.date, aujourd_hui: dt.date) -> str:
    """« demain (samedi 18 juillet) », ou « le samedi 18 juillet » plus loin."""
    mot = {0: "aujourd'hui", 1: "demain", 2: "après-demain"}.get((jour - aujourd_hui).days)
    return f"{mot} ({_jour(jour)})" if mot else f"le {_jour(jour)}"


def meteo_forets(departement: str):
    """CSV de l'accès sélectif (`reference_time;dep_code;niveau_j1;niveau_j2;dep_nom`) : deux lectures,
    demain et après-demain. Liste vide si le CSV n'a que son en-tête (hors saison) ; ValueError s'il n'a plus
    la forme attendue."""

    def lire(texte: str, url: str) -> list[dict]:
        lignes = [l for l in texte.lstrip("\ufeff").splitlines() if l.strip()]
        if not lignes or "niveau" not in lignes[0].lower():
            raise ValueError("ce n'est pas le CSV de Météo des forêts")
        rangs = list(csv.DictReader(lignes, delimiter=";"))
        if not rangs:
            return []
        try:
            rang = next(r for r in rangs if r["dep_code"].strip().lstrip("0") == departement.lstrip("0"))
            reference = _instant(rang["reference_time"].strip())
            niveaux = [int(rang["niveau_j1"]), int(rang["niveau_j2"])]
        except StopIteration as err:
            raise ValueError(f"le département {departement} n'est pas dans le CSV") from err
        except (KeyError, TypeError, AttributeError, ValueError) as err:
            raise ValueError(f"forme inattendue ({err!r})") from err
        if any(n not in NIVEAUX_DANGER for n in niveaux):
            raise ValueError(f"niveau inconnu ({niveaux})")
        resume = f"Danger {NIVEAUX_DANGER[niveaux[0]]} demain, {NIVEAUX_DANGER[niveaux[1]]} après-demain"
        return [{"guid": f"meteo-forets-{departement}-J{i + 1}", "titre": resume, "lien": LIEN_METEO_FORETS,
                 "extrait": "", "date_evenement": None, "pdfs": [], "categorie": "Feux de forêt",
                 "serie": "danger", "jour": reference.date() + dt.timedelta(days=i + 1), "niveau": n,
                 "reference": reference}
                for i, n in enumerate(niveaux)]

    return lire


def adresse_massifs(departement: str, decalage: int):
    """L'adresse du fichier du jour (decalage 0) ou du lendemain (1), d'après l'heure de Paris."""

    def adresse(maintenant: dt.datetime) -> str:
        jour = maintenant.astimezone(PARIS).date() + dt.timedelta(days=decalage)
        return f"{MASSIFS}/static/{departement}/import_data/{jour:%Y%m%d}.json"

    return adresse


def hors_saison_massifs(maintenant: dt.datetime) -> bool:
    """La carte paraît de mi-juin à mi-septembre ; en dehors, l'absence du fichier n'est pas une panne."""
    jour = maintenant.astimezone(PARIS).date()
    return not dt.date(jour.year, 6, 15) <= jour <= dt.date(jour.year, 9, 15)


def massif(code: str, nom: str, decalage: int):
    """Le niveau d'un massif dans le fichier du jour (`{"massifs": {"663": [niveau, procédure]}}`) ;
    en 2025 les massifs étaient numérotés 1 à 9 (« 3 » pour 663)."""

    def lire(texte: str, url: str) -> list[dict]:
        date = re.search(r"/(\d{8})\.json", url)
        try:
            massifs = json.loads(texte)["massifs"]
            valeur = massifs.get(code, massifs.get(code[-1]))
            if valeur is None:
                raise ValueError(f"le massif {code} ({nom}) n'est pas dans le fichier")
            niveau = int(valeur[0])
            jour = dt.datetime.strptime(date[1], "%Y%m%d").date()
        except (KeyError, TypeError, IndexError, AttributeError, json.JSONDecodeError) as err:
            raise ValueError(f"forme inattendue ({err!r})") from err
        if niveau not in NIVEAUX_MASSIF:
            raise ValueError(f"niveau inconnu ({niveau})")
        quand = "aujourd'hui" if decalage == 0 else "demain"
        return [{"guid": f"massif-{code}-{jour:%Y%m%d}", "titre": f"{nom} {quand} : {NIVEAUX_MASSIF[niveau]}",
                 "lien": f"{MASSIFS}/pyrenees-orientales", "extrait": "", "date_evenement": None, "pdfs": [],
                 "categorie": "Feux de forêt", "serie": "massif", "jour": jour, "niveau": niveau}]

    return lire


def _periode(debut: dt.date, fin: dt.date) -> str:
    return f"le {debut:%d/%m/%Y}" if debut == fin else f"du {debut:%d/%m/%Y} au {fin:%d/%m/%Y}"


def _lire_periode(extrait: str) -> tuple[dt.date, dt.date] | None:
    """Relit dans l'extrait d'une entrée déjà publiée la période qu'elle annonce (« le … » ou « du … au … »)."""
    m = re.search(r"\b(?:du (\d\d/\d\d/\d{4}) au|le) (\d\d/\d\d/\d{4})", extrait)
    if not m:
        return None
    lire = lambda t: dt.datetime.strptime(t, "%d/%m/%Y").date()  # noqa: E731
    return lire(m[1] or m[2]), lire(m[2])


def feux(prefixe: str, departement: str, nom_massif: str):
    """Assemble le flux des feux : une entrée quand le niveau change, pour le danger de feux (à partir de
    « modéré ») et pour le massif (orange et rouge). Tant que le niveau reste le même les jours suivants,
    l'entrée garde son guid (pas de nouvelle annonce) et seule sa période s'allonge. Les lectures sont
    celles des pages, dans l'ordre : Météo des forêts, massif aujourd'hui, massif demain (vides hors saison)."""

    seuils = {"danger": 2, "massif": 2}

    def titre(serie: str, niveau: int, jour: dt.date, aujourd_hui: dt.date) -> str:
        if serie == "danger":
            return f"Danger de feux : {NIVEAUX_DANGER[niveau]} {_relatif(jour, aujourd_hui)}"
        return f"Massif du {nom_massif} : {TITRES_MASSIF[niveau]} {_relatif(jour, aujourd_hui)}"

    def extrait(suite: dict) -> str:
        periode = _periode(suite["debut"], suite["fin"])
        if suite["serie"] == "danger":
            ref = suite["reference"]
            texte = (f"{departement} : danger de feux de forêt {NIVEAUX_DANGER[suite['niveau']]} "
                     f"({COULEURS_DANGER[suite['niveau']]}), prévu {periode}.")
            if ref:
                texte += f" Source : Météo-France, Météo des forêts du {ref:%d/%m/%Y} à {_heure(ref)}."
            elif suite["entree"]:  # entrée déjà publiée, raccourcie : on garde sa source
                source = re.search(r" Source : .*$", suite["entree"]["extrait"])
                texte += source[0] if source else ""
            return texte
        return (f"Massif du {nom_massif}, prévu {periode}. {REGLES_MASSIF[suite['niveau']]} "
                "Seule la zone forestière est concernée. "
                f"Source : préfecture des {departement}, carte d'accès aux massifs forestiers.")

    def assembler(lectures: list[list[dict]], anciennes: list[dict], maintenant: dt.datetime) -> list[dict]:
        aujourd_hui = maintenant.astimezone(PARIS).date()
        suites = []  # une suite = des jours consécutifs au même niveau = une entrée
        for a in anciennes:
            m = re.fullmatch(rf"{re.escape(prefixe)}-(danger|massif)-(\d)-(\d{{8}})", a["guid"])
            periode = _lire_periode(a["extrait"])
            if m and periode:
                suites.append({"serie": m[1], "niveau": int(m[2]), "debut": periode[0], "fin": periode[1],
                               "reference": None, "entree": a, "change": False})
        for serie in seuils:
            jours = sorted((l["jour"], l["niveau"], l.get("reference")) for lecture in lectures for l in lecture
                           if l["serie"] == serie)
            for jour, niveau, reference in jours:
                courante = next((s for s in suites if s["serie"] == serie), None)  # la plus récente
                if courante and courante["fin"] >= jour and (niveau != courante["niveau"] or niveau < seuils[serie]):
                    courante["fin"] = jour - dt.timedelta(days=1)  # la prévision a changé à partir de ce jour
                    courante["change"] = True
                    if courante["fin"] < courante["debut"]:  # annoncée puis levée avant de commencer
                        suites.remove(courante)
                    courante = None
                if niveau < seuils[serie]:
                    continue
                if (courante and courante["niveau"] == niveau
                        and courante["debut"] <= jour <= courante["fin"] + dt.timedelta(days=1)):
                    if jour > courante["fin"]:
                        courante["fin"], courante["change"] = jour, True
                    courante["reference"] = reference or courante["reference"]
                    continue
                suites.insert(0, {"serie": serie, "niveau": niveau, "debut": jour, "fin": jour,
                                  "reference": reference, "entree": None, "change": True,
                                  "titre": titre(serie, niveau, jour, aujourd_hui)})
        entrees = []
        for s in suites:
            ancienne = s["entree"]
            entrees.append({
                "guid": ancienne["guid"] if ancienne else f"{prefixe}-{s['serie']}-{s['niveau']}-{s['debut']:%Y%m%d}",
                "titre": ancienne["titre"] if ancienne else s["titre"],
                "lien": LIEN_METEO_FORETS if s["serie"] == "danger" else f"{MASSIFS}/pyrenees-orientales",
                "extrait": extrait(s) if s["change"] or not ancienne else ancienne["extrait"],
                "date_evenement": None, "pdfs": [], "categorie": "Feux de forêt",
            })
        return entrees[:HISTORIQUE_FEUX]

    return assembler


# ------------------------------------------------- Préfecture des Pyrénées-Orientales
# Site sous Licence Ouverte Etalab 2.0 (mentions légales) : chaque extrait cite la préfecture et la date.
PREFECTURE_66 = "https://www.pyrenees-orientales.gouv.fr"
MOIS_ADRESSE = ["Janvier", "Fevrier", "Mars", "Avril", "Mai", "Juin", "Juillet", "Aout", "Septembre", "Octobre",
                "Novembre", "Decembre"]
DATE_FR = re.compile(r"(\d{2})/(\d{2})/(\d{4})")


def adresse_communiques(decalage: int):
    """Les communiqués sont rangés par mois : …/Annee-2026/Decembre-2026. decalage 0 = ce mois-ci, -1 = le
    mois d'avant (heure de Paris)."""

    def adresse(maintenant: dt.datetime) -> str:
        jour = maintenant.astimezone(PARIS).date()
        mois = jour.year * 12 + jour.month - 1 + decalage
        annee, numero = divmod(mois, 12)
        return (f"{PREFECTURE_66}/Actualites/Communique-de-presse/Annee-{annee}/"
                f"{MOIS_ADRESSE[numero]}-{annee}")

    return adresse


def adresse_recueils(maintenant: dt.datetime) -> str:
    return f"{PREFECTURE_66}/Publications/Le-recueil-des-actes-administratifs/Annee-{maintenant.astimezone(PARIS).year}"


def debut_d_annee(maintenant: dt.datetime) -> bool:
    """En janvier, la page de l'année peut ne pas exister encore : son absence n'est pas une panne."""
    return maintenant.astimezone(PARIS).month == 1


def prefecture_communiques(html: str, url: str) -> list[dict]:
    """Page d'un mois de communiqués : des cartes (div.fr-card) avec un lien a.fr-card__link et
    « Publié le jj/mm/aaaa »."""
    soup = BeautifulSoup(html, "html.parser")
    entrees, vus = [], set()
    for carte in soup.select("div.fr-card"):
        a = carte.select_one("a.fr-card__link[href*='/Communique-de-presse/']")
        if a is None or not propre(a.get_text(" ")):
            continue
        lien = adresse(url, a["href"])
        if lien in vus:
            continue
        vus.add(lien)
        detail = carte.select_one(".fr-card__detail")
        m = DATE_FR.search(detail.get_text(" ") if detail else "")
        date = f"{m[1]}/{m[2]}/{m[3]}" if m else ""
        entrees.append({
            "guid": f"prefecture-66-communique-{lien.rstrip('/').rsplit('/', 1)[-1].lower()}",
            "titre": propre(a.get_text(" ")),
            "lien": lien,
            "extrait": "Communiqué de presse de la préfecture des Pyrénées-Orientales"
                       + (f", publié le {date}." if date else "."),
            "date_evenement": None,
            "pdfs": [],
            "categorie": "Communiqués de presse",
        })
    return entrees


def prefecture_secheresse(html: str, url: str) -> list[dict]:
    """Page « Point sur la situation et sur les restrictions d'usages de l'eau » : une entrée par mise à jour
    (étiquette « Mis à jour le jj/mm/aaaa »)."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.select(".fr-tag"):
        texte = propre(tag.get_text(" "))
        m = DATE_FR.search(texte)
        if m and "mis à jour" in texte.lower():
            break
    else:
        return []
    date = f"{m[1]}/{m[2]}/{m[3]}"
    return [{
        "guid": f"prefecture-66-secheresse-{m[3]}{m[2]}{m[1]}",
        "titre": f"Sécheresse : point sur la situation et les restrictions d'eau, mis à jour le {date}",
        "lien": url,
        "extrait": f"La préfecture des Pyrénées-Orientales a mis à jour le {date} son point sur la sécheresse "
                   "et les restrictions d'usages de l'eau dans le département.",
        "date_evenement": None,
        "pdfs": [],
        "categorie": "Sécheresse",
    }]


RECUEILS_GARDES = 20


def prefecture_recueils(html: str, url: str) -> list[dict]:
    """Page d'une année du recueil des actes administratifs : des liens a.fr-link--download
    « Télécharger Recueil du 18 décembre 2026 », suivis de « PDF - 14,72 Mb - 18/12/2026 ».
    La page range les recueils par mois, sans ordre d'ensemble (plus de 300 en décembre) : on garde
    les RECUEILS_GARDES plus récents, d'après leur date de dépôt."""
    soup = BeautifulSoup(html, "html.parser")
    entrees, vus, depots = [], set(), {}
    for a in soup.select("a.fr-link--download[href]"):
        if "/telechargement/" not in a["href"] or not a["href"].lower().endswith(".pdf"):
            continue
        lien = adresse(url, a["href"])
        if lien in vus:
            continue
        vus.add(lien)
        detail = a.select_one(".fr-link__detail")
        poids = propre(detail.get_text(" ")) if detail else ""
        if detail:
            detail.extract()
        nom = re.sub(r"^t[ée]l[ée]charger\s*", "", propre(a.get_text(" ")), flags=re.I)
        nom = re.sub(r"[_]+", " ", nom).strip()
        if not nom:
            continue
        numero = re.search(r"/telechargement/(\d+)/", a["href"])
        m = DATE_FR.search(poids)
        depots[lien] = (m[3] + m[2] + m[1]) if m else ""
        entrees.append({
            "guid": f"prefecture-66-recueil-{numero[1] if numero else empreinte(lien)}",
            "titre": f"Actes administratifs · {nom}",
            "lien": lien,
            "extrait": "Recueil des actes administratifs de la préfecture des Pyrénées-Orientales"
                       + (f", publié le {m[1]}/{m[2]}/{m[3]}" if m else "")
                       + (f" ({poids.split(' - ')[1]})." if poids.count(" - ") >= 2 else "."),
            "date_evenement": None,
            "pdfs": [lien],
            "categorie": "Recueil des actes administratifs",
        })
    entrees.sort(key=lambda e: depots[e["lien"]], reverse=True)
    return entrees[:RECUEILS_GARDES]



# ------------------------------------------------- étape 5 : Parc naturel régional et office de tourisme
PERIODE_PNR = re.compile(r"(\d{2})/(\d{2})/(\d{4})")


def pnr_agenda(html: str, url: str) -> list[dict]:
    """Page « Agenda » du Parc naturel régional des Pyrénées catalanes (WordPress, thème PNRsPress) : des blocs
    div.type-event#post-<n>, titre h2.entry-title, période « Du 15/12/2026 au 15/01/2027 » dans .entry-meta,
    thèmes dans span.category, court texte dans .entry-content. Sans formulaire de recherche par date, la page a
    changé de forme ; avec lui et sans événement, il n'y a simplement rien à l'agenda."""
    soup = BeautifulSoup(html, "html.parser")
    if soup.select_one(".sf-field-post-meta-event_date") is None and not soup.select("div.type-event"):
        raise ValueError("ni formulaire de dates, ni événement")
    entrees = []
    for bloc in soup.select("div.type-event[id^=post-]"):
        a = bloc.select_one(".entry-title a[href]")
        if a is None:
            continue
        titre = propre(a.get_text(" "))
        meta = bloc.select_one(".entry-meta time")
        periode = propre(meta.get_text(" ")) if meta else ""
        themes = [propre(t.get_text(" ")) for t in bloc.select(".entry-meta .category a")]
        texte = bloc.select_one(".entry-content")
        court = extrait(texte.get_text(" ")) if texte else ""
        try:
            jours = [dt.date(int(a_), int(m_), int(j_)) for j_, m_, a_ in PERIODE_PNR.findall(periode)]
        except ValueError:
            jours = []
        debut = jours[0] if jours else None
        fin = jours[1] if len(jours) > 1 and jours[1] != jours[0] else None
        entrees.append({
            "guid": f"parc-pyrenees-catalanes-agenda-{bloc['id'][5:]}",
            "titre": titre,
            "lien": adresse(url, a["href"]),
            # la fabrique écrit « Le … » ou « Du … au … » en tête ; une période illisible reste dans l'extrait
            "extrait": court if debut else " ".join(m for m in (periode + "." if periode else "", court) if m),
            "date_evenement": debut,
            "date_fin": fin,
            "pdfs": pdfs_de(bloc, url),
            "categorie": "Agenda" + (f" · {', '.join(themes)}" if themes else ""),
        })
    return entrees


TOURISME_CANIGO = "https://www.tourisme-canigo.com/esprit-festif/tout-lagenda/"


def adresse_agenda_canigo(page: int) -> str:
    return TOURISME_CANIGO if page == 1 else f"{TOURISME_CANIGO}page/{page}/"


def tourisme_canigo_agenda(html: str, url: str) -> list[dict]:
    """« Tout l'agenda » de l'office de tourisme Conflent Canigó : un bloc par jour (time.day-date), puis des
    cartes a.card-agenda avec le titre (span.title-card), la commune (span.location) et le jour
    (time.dtstart). Un événement de plusieurs jours revient chaque jour : on le garde à son premier jour
    affiché. Le carrousel « en ce moment », au-dessus de la liste, n'est pas lu. Titre, commune, date et lien
    seulement (reproduction interdite sans autorisation)."""
    soup = BeautifulSoup(html, "html.parser")
    listes = [d for d in soup.find_all("div", class_="listing") if "--agenda" in d.get("class", [])]
    if not listes:
        raise ValueError("pas de liste d'agenda")
    entrees, vus = [], set()
    for carte in listes[0].select("a.card-agenda[href]"):
        lien = adresse(url, carte["href"])
        code = re.search(r"-(fma[a-z0-9]+)/?$", urlsplit(lien).path, re.I)
        guid = f"tourisme-conflent-canigo-{code[1].lower() if code else empreinte(lien)}"
        if guid in vus:
            continue
        vus.add(guid)
        titre = carte.select_one(".title-card")
        if titre is None:
            continue
        lieu = carte.select_one(".location")
        jour = carte.select_one("time.dtstart[datetime]")
        try:
            date = dt.date.fromisoformat(jour["datetime"][:10]) if jour else None
        except ValueError:
            date = None
        lieu = propre(lieu.get_text(" ")) if lieu else ""
        entrees.append({
            "guid": guid,
            "titre": propre(titre.get_text(" ")) + (f" · {lieu}" if lieu else ""),
            "lieu": lieu,
            "lien": lien,
            "extrait": "",
            "date_evenement": date,
            "pdfs": [],
            "categorie": "Agenda",
        })
    return entrees


# ------------------------------------------------- étape 6 : délibérations de la CC Conflent Canigó
MOIS_SANS_ACCENT = {m.translate(str.maketrans("éû", "eu")): n for n, m in enumerate(MOIS, 1)}
SEANCE_CC = re.compile(r"^CONSEIL\s+(?:COMMUNAUTAIRE\s+)?DU\s+(\d{1,2})(?:er)?\s+([A-Za-zÀ-ÿ]+)\s+(\d{4})", re.I)
LISTE_CC = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4})$")
NUMERO_CC = re.compile(r"^(\d[\d ]*?)\s*-\s*(\d{2})\b")
# Un titre qui nomme une personne (« entre Madame … », « Projet de Prénom Nom », « (Prénom Nom) ») n'est pas repris.
PERSONNE_NOMMEE = re.compile(
    r"(?<![\w.])(?i:madame|monsieur|mme|mlle|mr|m\.)\s+[A-ZÀ-Ý]"
    r"|\b(?i:projet\s+de)\s+[A-ZÀ-Ý][a-zà-ÿ]+\s+[A-ZÀ-Ý]"
    r"|\(\s*[A-ZÀ-Ý][a-zà-ÿ]+\s+[A-ZÀ-Ý][A-Za-zà-ÿ-]+\s*\)")


def _date_seance(texte: str) -> dt.date | None:
    m = SEANCE_CC.match(texte)
    if not m:
        return None
    mois = MOIS_SANS_ACCENT.get(m[2].lower().translate(str.maketrans("éèêûô", "eeeuo")))
    try:
        return dt.date(int(m[3]), mois, int(m[1])) if mois else None
    except ValueError:
        return None


def cc_conflent_canigo_deliberations(html: str, url: str) -> list[dict]:
    """Page « Délibérations » de conflentcanigo.fr (Wix) : des paragraphes p, « CONSEIL DU 10 DECEMBRE 2026 », puis
    une ligne par délibération, « 343-26 Décision modificative… », liée à son PDF (/_files/ugd/….pdf) quand elle
    est publiée. En haut, « Liste des délibérations examinées par le Conseil » : des dates « 19.11.2026 » liées
    à un PDF. Titre = objet de la délibération, lien = PDF, date = séance."""
    soup = BeautifulSoup(html, "html.parser")
    entrees, par_lien = [], {}
    seance, seances_vues = None, 0
    for p in soup.find_all("p"):
        texte = propre(p.get_text(" ")).replace("\u200b", "").strip()
        if not texte:
            continue
        date = _date_seance(texte)
        if date:
            seance, seances_vues = date, seances_vues + 1
            continue
        liens = [adresse(url, a["href"]) for a in p.find_all("a", href=True)
                 if a["href"].lower().split("?")[0].endswith(".pdf")]
        if not liens:
            continue
        lien = liens[0]
        if lien in par_lien:  # un titre coupé sur deux paragraphes, liés au même PDF
            e = par_lien[lien]
            if texte not in e["titre"]:
                e["titre"] = f"{e['titre']} {texte}"
            continue
        liste = LISTE_CC.match(texte)
        if liste:
            jour = dt.date(int(liste[3]), int(liste[2]), int(liste[1]))
            e = {"guid": f"cc-conflent-canigo-liste-deliberations-{jour:%Y%m%d}",
                 "titre": f"Liste des délibérations examinées par le conseil du {jour:%d/%m/%Y}",
                 "date_evenement": jour}
        else:
            numero = NUMERO_CC.match(texte)
            code = f"{numero[1].replace(' ', '')}-{numero[2]}" if numero else ""
            e = {"guid": f"cc-conflent-canigo-deliberation-{code or empreinte(lien)}",
                 "titre": texte, "date_evenement": seance}
            if PERSONNE_NOMMEE.search(texte):
                e["titre"] = f"Délibération {code}" if code else "Délibération du conseil communautaire"
        e.update({"lien": lien, "extrait": "", "pdfs": [lien], "categorie": "Délibérations du conseil communautaire"})
        par_lien[lien] = e
        entrees.append(e)
    if entrees and not seances_vues:
        raise ValueError("aucun titre « CONSEIL DU … » : la page a changé de forme")
    return entrees


# ------------------------------------------- copies réduites des vrais flux
ATOM = "{http://www.w3.org/2005/Atom}"
CONTENU_RSS = "{http://purl.org/rss/1.0/modules/content/}encoded"
MEABILIS = "{http://www.meabilis.fr/ns/1.0}"  # le logiciel du site de Nohèdes
# WordPress termine ses extraits par « L'article … est apparu en premier sur … » (parfois resté en anglais)
SIGNATURE = r"(?:est apparu en premier sur|appeared first on|first appeared on)\b"
DEBUT_SIGNATURE = r"(?:L[’']article|The post)\b"
SIGNATURE_WORDPRESS = re.compile(rf"{DEBUT_SIGNATURE}(?:(?!{DEBUT_SIGNATURE}).)*?{SIGNATURE}.*$", re.S)
TIRETS = r"\s*[–—-](?:\s+[–—-])+\s*"  # « Travaux – – – – Dans le cadre… » : un trait tracé avec des tirets


def _texte_seul(html: str) -> str:
    """Le texte d'un morceau de HTML, sans balises ni caractères invisibles."""
    if "<" in html or "&" in html:
        html = BeautifulSoup(html, "html.parser").get_text(" ")
    return propre(re.sub("[\ufeff\u200b\u2060]", "", html))


def _texte_du_flux(html: str) -> str:
    """Le texte d'une description, sans les phrases que le logiciel du site ajoute à la fin."""
    soup = BeautifulSoup(html, "html.parser")
    for ajout in soup.select(".read-more, .more-link, style, script"):
        ajout.decompose()
    for p in soup.find_all("p"):
        if re.match(rf"\s*{DEBUT_SIGNATURE}.*{SIGNATURE}", p.get_text(" "), re.S):
            p.decompose()
    texte = SIGNATURE_WORDPRESS.sub("", _texte_seul(str(soup)))
    return re.sub(r"\s*\[(?:…|\.\.\.)\]\s*$", "…", texte).strip()


def lettres(texte: str) -> str:
    """Les lettres et les chiffres seulement : « 16 janvier – L’auteur » et « 16 janvier - L'auteur » sont pareils."""
    return re.sub(r"[\W_]+", "", texte).lower()


def _date_du_flux(texte: str) -> dt.datetime | None:
    """« Mon, 21 Dec 2026 11:00:40 GMT » (RSS) ou « 2026-06-30T07:27:42-07:00 » (Atom) ; None si c'est illisible."""
    for lire in (email.utils.parsedate_to_datetime, dt.datetime.fromisoformat):
        try:
            quand = lire(texte.strip())
        except ValueError:
            continue
        return quand if quand.tzinfo else quand.replace(tzinfo=dt.timezone.utc)
    return None


def _evenement_meabilis(noeud) -> dict:
    """Le flux de Nohèdes donne à part les jours, les heures et le lieu d'un événement (<mb:eventDateRange>)."""
    try:
        debut, fin = (dt.datetime.fromisoformat((noeud.findtext(f"{MEABILIS}eventDateRange/{MEABILIS}{b}") or "").strip())
                      .replace(tzinfo=ZoneInfo("Europe/Paris")) for b in ("from", "to"))
    except ValueError:  # pas d'événement, ou des dates incomplètes : on ne devine pas
        return {}
    if fin < debut:
        return {}
    heures = (noeud.findtext(f"{MEABILIS}specifyHours") or "").strip() == "1"
    evenement = {"date_evenement": debut if heures else debut.date()}
    if fin.date() != debut.date():
        evenement["date_fin"] = fin.date()  # plusieurs jours : des jours seuls à la fin
    elif heures and fin != debut:
        evenement["date_fin"] = fin
    lieu = _texte_seul(noeud.findtext(f"{MEABILIS}location") or "")
    return {**evenement, "lieu": lieu} if lieu else evenement


def flux_d_origine(extrait_permis: bool):
    """Un vrai flux RSS ou Atom, réduit : titre, lien, guid, date et catégories d'origine, adresses des PDF, et un
    court extrait si le site le permet. Ni texte entier, ni image, ni auteur."""

    def lire(texte: str, url: str) -> list[dict]:
        try:
            racine = ET.fromstring(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", texte).lstrip("\ufeff \r\n\t"))
        except ET.ParseError as err:
            raise ValueError(f"ce n'est pas un flux lisible : {err}") from None
        atom = racine.tag == f"{ATOM}feed"
        if not atom and (racine.tag != "rss" or racine.find("channel") is None):
            raise ValueError(f"ni RSS ni Atom : <{racine.tag}>")
        entrees = []
        for noeud in racine.findall(f"{ATOM}entry" if atom else "channel/item"):
            if atom:
                balises = {n: noeud.findtext(ATOM + n) or "" for n in ("id", "title", "published", "updated", "summary", "content")}
                guid, date = balises["id"], balises["published"] or balises["updated"]
                resume, contenu = balises["summary"], balises["content"]
                liens = [(li.get("rel") or "alternate", li.get("href") or "", li.get("type") or "")
                         for li in noeud.findall(f"{ATOM}link")]
                lien = next((href for rel, href, _ in liens if rel == "alternate"), "")
                joints = [(href, genre) for rel, href, genre in liens if rel == "enclosure"]
                cats = [c.get("term") or "" for c in noeud.findall(f"{ATOM}category")]
                titre = balises["title"]
            else:
                guid, date = noeud.findtext("guid") or "", noeud.findtext("pubDate") or ""
                resume, contenu = noeud.findtext("description") or "", noeud.findtext(CONTENU_RSS) or ""
                lien, titre = noeud.findtext("link") or "", noeud.findtext("title") or ""
                joints = [(j.get("url") or "", j.get("type") or "") for j in noeud.findall("enclosure")]
                cats = [c.text or "" for c in noeud.findall("category")]
            lien = urljoin(url, lien.strip()) if lien.strip() else ""
            if not lien.startswith(("https://", "http://")):
                continue  # rien à ouvrir : une entrée renvoie toujours à la page d'origine
            quand = _date_du_flux(date)
            titre, corps = _texte_seul(titre), _texte_du_flux(resume) or _texte_du_flux(contenu)
            if not lettres(titre):  # publiée sans titre (vide, ou « / ’ - »)
                titre = extrait(re.split(TIRETS, corps)[0], 80) if extrait_permis else ""
                if not titre:
                    titre = (f"Publication du {quand.astimezone(ZoneInfo('Europe/Paris')):%d/%m/%Y}" if quand
                             else "Publication sans titre")
            court = extrait(re.sub(TIRETS, " – ", corps).lstrip(" –—-"))  # laissé de côté s'il répète le titre (Vinça)
            pdfs = [adresse(url, a) for a, genre in joints
                    if genre == "application/pdf" or a.lower().split("?")[0].endswith(".pdf")]
            pdfs += pdfs_de(BeautifulSoup(resume + contenu, "html.parser"), url)
            cats = list(dict.fromkeys(filter(None, map(_texte_seul, cats))))
            entrees.append({
                "guid": guid.strip() or lien,
                "titre": titre,
                "lien": lien,
                "extrait": court if extrait_permis and lettres(court) != lettres(titre) else "",
                "date_evenement": None,
                "pdfs": [p for p in dict.fromkeys(pdfs) if p.startswith(("https://", "http://"))],
                "categorie": cats[0] if cats else "",
                "categories": cats,
                "parution": (email.utils.format_datetime(quand) if atom else date.strip()) if quand else None,
                **_evenement_meabilis(noeud),
            })
        return entrees

    return lire
