import contextlib
import datetime as dt
import io
import os
import sys
import unittest
import urllib.error
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import fabrique  # noqa: E402
import lecteurs  # noqa: E402

# Pages réduites, à la forme relevée le 18/12/2026 (textes inventés)
CALENDRIER = """<html><body><div id="divContent"><div class="break lft breed content">
<h1>Calendrier<h1><h2><h2><h3>
26/12/2026 Loto de l'association ...<a href="javascript: showItem('loto')">en savoir plus</a><br>
<div id="itemloto" class="showitem">Grand loto à la salle des fêtes, à 15 heures.<br>
<img src="/userdata/affiche loto.jpg"></div>
15/12/2026 Conseil municipal 15 décembre 2026 ...<a href="javascript: showItem('conseil-decembre')">en savoir plus</a><br>
<div id="itemconseil-decembre" class="showitem">Ordre du jour<br>1. budget<br>
<a href="/userdata/files/ordre du jour.pdf">ordre du jour.pdf</a></div>
</h3></h2></h2></h1></h1></div></div></body></html>"""

ACTUALITE = """<html><body><div id="divContent"><div class="content"><h1>actualités<h1><h2>
<strong>Coupure d'eau</strong> La distribution sera interrompue mardi de 9 h à 12 h pour des travaux.
</h2></h1></h1></div></div></body></html>"""

DOCUMENTS = """<html><body><div id="divContent"><div class="content"><h1>Comptes rendus</h1>
<img class="imgpdf" src="/images/website/pdf.gif"><a href="/userdata/files/pv conseil du 09 juin 2026 (1).pdf">pv conseil du 09 juin 2026 (1).pdf</a>
<a href="/userdata/files/pv conseil du 09 juin 2026 (1).pdf">même fichier</a>
<a href="https://exemple.fr/page">un lien</a></div></div></body></html>"""

PRADES = """<html><body><nav><a href="articles-6/6-1828-noel/">L'info</a><ul class="dropdown-menu">
<li><a href="articles-6/6-1828-noel/">Programme des animations de Noël</a></li>
<li><a href="articles-6/6-1826-conseil/">Séance du Conseil Municipal du 7 décembre</a></li></ul></nav>
<a href="https://www.prades.com/articles-6/6-1828-noel/"><span>Programme des animations [...]</span></a>
<a href="articles-1/42-60-marches/">Marchés</a></body></html>"""


class Lecteurs(unittest.TestCase):
    def test_calendrier(self):
        e = lecteurs.fillols_calendrier(CALENDRIER, "https://www.fillols.fr/calendrier/le-village/fr")
        self.assertEqual([x["titre"] for x in e], ["Loto de l'association", "Conseil municipal 15 décembre 2026"])
        self.assertEqual(e[0]["date_evenement"], dt.date(2026, 12, 26))
        self.assertEqual(e[0]["lien"], "https://www.fillols.fr/loto/calendrier/fr")
        self.assertEqual(e[0]["guid"], "fillols-calendrier-loto")
        self.assertEqual(e[1]["pdfs"], ["https://www.fillols.fr/userdata/files/ordre%20du%20jour.pdf"])

    def test_actualite(self):
        e = lecteurs.fillols_actualite(ACTUALITE, "https://www.fillols.fr/actualites/accueil/fr")
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["titre"], "Coupure d'eau")
        self.assertTrue(e[0]["extrait"].startswith("La distribution sera interrompue"))

    def test_documents(self):
        e = lecteurs.fillols_documents("Comptes rendus")(DOCUMENTS, "https://www.fillols.fr/x/la-mairie/fr")
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["titre"], "Pv conseil du 09 juin 2026")
        self.assertEqual(e[0]["lien"], "https://www.fillols.fr/userdata/files/pv%20conseil%20du%2009%20juin%202026%20(1).pdf")

    def test_prades(self):
        e = lecteurs.prades_info(PRADES, "https://www.prades.com/")
        self.assertEqual([(x["guid"], x["titre"]) for x in e], [
            ("prades-1828", "Programme des animations de Noël"),
            ("prades-1826", "Séance du Conseil Municipal du 7 décembre"),
        ])

    def test_extrait_coupe(self):
        x = lecteurs.extrait("mot " * 100)
        self.assertLessEqual(len(x), lecteurs.LONGUEUR_EXTRAIT + 1)
        self.assertTrue(x.endswith("…"))

    def test_mojibake(self):
        self.assertEqual(lecteurs.propre("Ã\u00a0 la une"), "à la une")


class Flux(unittest.TestCase):
    def test_flux_garde_les_dates_et_respecte_sans_extrait(self):
        maintenant = dt.datetime(2026, 12, 18, 12, 0, tzinfo=dt.timezone.utc)
        e = lecteurs.prades_info(PRADES, "https://www.prades.com/")
        e[0]["extrait"] = "ne doit pas paraître"
        source = next(s for s in fabrique.SOURCES if s["id"] == "prades")
        texte = fabrique.ecrire_flux(source, e, {"prades-1826": "Mon, 07 Dec 2026 10:00:00 +0000"}, maintenant)
        racine = ET.fromstring(texte.split("\n", 1)[1])
        items = racine.findall("./channel/item")
        self.assertEqual(len(items), 2)
        self.assertIsNone(items[0].find("description"))
        self.assertEqual(items[1].findtext("pubDate"), "Mon, 07 Dec 2026 10:00:00 +0000")

    def test_flux_pdf_et_date(self):
        maintenant = dt.datetime(2026, 12, 18, 12, 0, tzinfo=dt.timezone.utc)
        e = lecteurs.fillols_calendrier(CALENDRIER, "https://www.fillols.fr/calendrier/le-village/fr")
        source = fabrique.SOURCES[0]
        texte = fabrique.ecrire_flux(source, e, {}, maintenant)
        self.assertIn('type="application/pdf"', texte)
        self.assertIn("<description>Le 26/12/2026. Grand loto", texte)


def source(identifiant):
    return next(s for s in fabrique.SOURCES if s["id"] == identifiant)


def item_de(texte, guid=None):
    racine = ET.fromstring(texte)
    for item in racine.iter("item"):
        if guid is None or item.findtext("guid") == guid:
            return item
    raise AssertionError(f"pas d'entrée {guid}")


def categories(item):
    return [(c.get("domain"), c.text) for c in item.findall("category")]


def entree(titre, categorie, **autres):
    e = {"guid": "essai-1", "titre": titre, "lien": "https://exemple.invalid/1", "extrait": "",
         "date_evenement": None, "pdfs": [], "categorie": categorie}
    e.update(autres)
    return e


MAINTENANT = dt.datetime(2026, 12, 18, 12, 0, tzinfo=dt.timezone.utc)
EV, DC = "{http://purl.org/rss/1.0/modules/event/}", "{http://purl.org/dc/elements/1.1/}"


class Rangement(unittest.TestCase):
    """Rubrique, type, commune et dates écrits dans chaque entrée (demande A de Mairie Poppins)."""

    def setUp(self):
        # les avertissements « catégorie inconnue » des essais ne doivent pas s'afficher dans la fabrication
        self.journal = io.StringIO()
        sortie = contextlib.redirect_stdout(self.journal)
        sortie.__enter__()
        self.addCleanup(sortie.__exit__, None, None, None)
        fabrique._inconnues.clear()

    def test_categories_dans_l_ordre(self):
        e = lecteurs.fillols_calendrier(CALENDRIER, "https://www.fillols.fr/calendrier/le-village/fr")
        item = item_de(fabrique.ecrire_flux(source("fillols"), e, {}, MAINTENANT), "fillols-calendrier-loto")
        self.assertEqual(categories(item), [(None, "Calendrier"), ("rubrique", "agenda"), ("commune", "66078")])

    def test_seance_du_conseil_dans_l_agenda(self):
        e = lecteurs.fillols_calendrier(CALENDRIER, "https://www.fillols.fr/calendrier/le-village/fr")
        conseil = next(x for x in e if x["titre"].startswith("Conseil municipal"))
        self.assertEqual(fabrique.ranger(source("fillols"), conseil), ("agenda", "conseil"))
        item = item_de(fabrique.ecrire_flux(source("fillols"), e, {}, MAINTENANT), conseil["guid"])
        self.assertIn(("type", "conseil"), categories(item))
        self.assertEqual(item.findtext(f"{EV}startdate"), "2026-12-15")

    def test_table_des_mots(self):
        table = [
            ("Calendrier", "Loto", "agenda", None), ("Actualités", "x", "annonces", None),
            ("L'info", "x", "annonces", None), ("A la une", "x", "annonces", None),
            ("Agenda", "x", "agenda", None), ("Agenda · Biodiversité", "x", "agenda", None),
            ("Comptes rendus", "x", "documents", "conseil"), ("Comptes rendus du conseil", "x", "documents", "conseil"),
            ("Comptes rendus du conseil municipal", "x", "documents", "conseil"),
            ("Conseils municipaux", "x", "documents", "conseil"), ("Procès-verbaux", "x", "documents", "conseil"),
            ("Convocations", "x", "documents", "conseil"), ("Ordres du jour", "x", "documents", "conseil"),
            ("Délibérations", "x", "documents", "deliberations"),
            ("Délibérations du conseil communautaire", "x", "documents", "deliberations"),
            ("Arrêtés", "x", "documents", "arretes"), ("Décisions du maire", "x", "documents", "arretes"),
            ("Documents officiels et arrêtés", "x", "documents", "arretes"),
            ("Recueil des actes administratifs", "x", "documents", "arretes"),
            ("La Fulla", "x", "documents", "bulletins"), ("La gazette", "x", "documents", "bulletins"),
            ("Gazette", "x", "documents", "bulletins"), ("Codalet Infos", "x", "documents", "bulletins"),
            ("Fuilla infos", "x", "documents", "bulletins"), ("Bulletin municipal", "x", "documents", "bulletins"),
            ("Affichage", "Arrêté de voirie", "documents", "arretes"), ("Affichage", "Avis", "documents", "autres"),
            ("Documents", "Bulletin municipal n° 3", "documents", "bulletins"),
            ("Documents", "Plan", "documents", "autres"),
            ("Communiqués de presse", "x", "annonces", None), ("Sécheresse", "x", "annonces", None),
            ("Vigilance météo", "x", "alertes", None), ("Vigilance crues", "x", "alertes", None),
            ("Hauteur d'eau", "x", "alertes", None), ("Feux de forêt", "x", "alertes", None),
        ]
        for categorie, titre, rubrique, sorte in table:
            with self.subTest(categorie=categorie, titre=titre):
                self.assertEqual(fabrique.ranger(source("oreilla-documents"), entree(titre, categorie)),
                                 (rubrique, sorte))

    def test_categorie_inconnue(self):
        documents, annonces = source("py-documents"), source("fillols")
        self.assertEqual(fabrique.ranger(documents, entree("Compte rendu du 2 mars", "Divers")), ("documents", "conseil"))
        self.assertEqual(fabrique.ranger(documents, entree("Plan du village", "Divers")), ("documents", "autres"))
        self.assertEqual(fabrique.ranger(annonces, entree("Plan du village", "Divers")), ("annonces", None))
        self.assertEqual(self.journal.getvalue().count("catégorie inconnue « Divers »"), 2)  # une fois par source

    def test_pas_de_commune(self):
        for identifiant in ("cc-conflent-canigo-actes", "parc-pyrenees-catalanes-agenda", "prefecture-66",
                            "vigilance-66", "crues-tet", "feux-66"):
            with self.subTest(identifiant):
                self.assertNotIn("insee", source(identifiant))
                item = item_de(fabrique.ecrire_flux(source(identifiant), [entree("Titre", "Divers")], {}, MAINTENANT))
                self.assertNotIn("commune", [d for d, _ in categories(item)])

    def test_codes_insee(self):
        for s in fabrique.SOURCES:
            if "insee" in s:
                self.assertIn(s["insee"], fabrique.COMMUNES.values(), s["id"])
        self.assertEqual(fabrique.COMMUNES["Prades"], source("prades")["insee"])

    def test_office_de_tourisme(self):
        tourisme = source("tourisme-conflent-canigo-agenda")
        e = [entree("CONCERT · PRADES", "Agenda", guid="t-1", lieu="PRADES", date_evenement=dt.date(2026, 12, 20)),
             entree("VISITE · ABBAYE", "Agenda", guid="t-2", lieu="ABBAYE SAINT-MARTIN", date_evenement=dt.date(2026, 12, 21)),
             entree("FÊTE · VILLEFRANCHE-DE-CONFLENT", "Agenda", guid="t-3", lieu="VILLEFRANCHE-DE-CONFLENT")]
        texte = fabrique.ecrire_flux(tourisme, e, {}, MAINTENANT)
        prades, abbaye, villefranche = (item_de(texte, g) for g in ("t-1", "t-2", "t-3"))
        self.assertIn(("commune", "66149"), categories(prades))
        self.assertEqual(prades.findtext(f"{EV}location"), "Prades")
        self.assertEqual(prades.findtext(f"{EV}startdate"), "2026-12-20")
        self.assertEqual(prades.findtext("title"), "CONCERT · PRADES")
        self.assertEqual(prades.findtext("description"), "Le 20/12/2026.")
        self.assertNotIn("commune", [d for d, _ in categories(abbaye)])  # pas une commune : lieu seulement
        self.assertEqual(abbaye.findtext(f"{EV}location"), "ABBAYE SAINT-MARTIN")
        self.assertIn(("commune", "66223"), categories(villefranche))
        self.assertIsNone(villefranche.find(f"{EV}startdate"))  # pas de date : pas de balise

    def test_evenement_de_plusieurs_jours(self):
        page = ('<li class="sf-field-post-meta-event_date"></li><div id="post-7" class="type-event">'
                '<h2 class="entry-title"><a href="/agenda/balade">Balade</a></h2><div class="entry-meta">'
                '<time>Du 15/12/2026 au 15/01/2027</time></div><div class="entry-content"><p>Texte inventé.</p></div></div>')
        e = lecteurs.pnr_agenda(page, "https://www.parc-pyrenees-catalanes.fr/decouvrir/pratique/agenda")
        item = item_de(fabrique.ecrire_flux(source("parc-pyrenees-catalanes-agenda"), e, {}, MAINTENANT))
        self.assertEqual(item.findtext(f"{EV}startdate"), "2026-12-15")
        self.assertEqual(item.findtext(f"{EV}enddate"), "2027-01-15")
        self.assertTrue(item.findtext("description").startswith("Du 15/12/2026 au 15/01/2027. "))

    def test_date_d_un_document(self):
        py = source("py-documents")
        dates = {"essai-a": "Thu, 03 Jun 2021 10:00:00 +0200", "essai-b": "Mon, 30 Jun 2025 10:00:00 +0200",
                 "essai-c": "Tue, 01 Dec 2026 10:00:00 +0100"}
        e = [entree("Compte rendu du conseil municipal du 03/06/2021", "Comptes rendus", guid="essai-a"),
             entree("Bulletin juin 2025", "Documents", guid="essai-b"),
             entree("Plan du village", "Documents", guid="essai-c")]
        texte = fabrique.ecrire_flux(py, e, dates, MAINTENANT)
        a, b, c = (item_de(texte, g) for g in ("essai-a", "essai-b", "essai-c"))
        self.assertEqual(a.findtext(f"{DC}date"), "2021-06-03")
        self.assertEqual(b.findtext(f"{DC}date"), "2025-06")
        self.assertIsNone(c.find(f"{DC}date"))
        for item, g in ((a, "essai-a"), (b, "essai-b"), (c, "essai-c")):
            self.assertEqual(item.findtext("pubDate"), dates[g])
        self.assertEqual(categories(a), [(None, "Comptes rendus"), ("rubrique", "documents"), ("type", "conseil"),
                                         ("commune", "66155")])

    def test_relecture(self):
        parc = source("parc-pyrenees-catalanes-agenda")
        e = [entree("Balade", "Agenda · Grand Public", guid="p-1", date_evenement=dt.date(2026, 12, 15),
                    date_fin=dt.date(2027, 1, 15))]
        texte = fabrique.ecrire_flux(parc, e, {"p-1": "Tue, 15 Dec 2026 15:00:00 +0100"}, MAINTENANT)
        ancien = fabrique.lire
        fabrique.lire = lambda url, entetes=None: texte
        try:
            _, dates, anciennes = fabrique.precedent("parc-pyrenees-catalanes-agenda")
        finally:
            fabrique.lire = ancien
        self.assertEqual(dates, {"p-1": "Tue, 15 Dec 2026 15:00:00 +0100"})
        self.assertEqual(anciennes[0]["categorie"], "Agenda · Grand Public")
        self.assertEqual((anciennes[0]["debut"], anciennes[0]["date_fin"]), ("2026-12-15", "2027-01-15"))
        # réécrite telle quelle (comme le fait un assembleur), elle garde ses balises et sa description
        item = item_de(fabrique.ecrire_flux(parc, anciennes, dates, MAINTENANT))
        self.assertEqual(item.findtext(f"{EV}startdate"), "2026-12-15")
        self.assertEqual(item.findtext(f"{EV}enddate"), "2027-01-15")
        self.assertEqual(item.findtext("description"), "Du 15/12/2026 au 15/01/2027.")
        self.assertEqual(item.findtext("pubDate"), "Tue, 15 Dec 2026 15:00:00 +0100")

    def test_espaces_de_noms(self):
        e = [entree("Fête", "Agenda", guid="n-1", date_evenement=dt.date(2026, 12, 20), lieu="PRADES"),
             entree("Compte rendu du 03/06/2021", "Comptes rendus", guid="n-2")]
        texte = fabrique.ecrire_flux(source("py-documents"), e, {}, MAINTENANT)
        balise_rss = texte.split("<rss", 1)[1].split(">", 1)[0]
        self.assertIn('xmlns:ev="http://purl.org/rss/1.0/modules/event/"', balise_rss)
        self.assertIn('xmlns:dc="http://purl.org/dc/elements/1.1/"', balise_rss)
        self.assertNotIn("ns0", texte)
        self.assertNotIn("ns1", texte)
        ET.fromstring(texte)
        for item in ET.fromstring(texte).iter("item"):  # pas de balise vide
            for balise in item:
                if not balise.tag.endswith("}content"):
                    self.assertTrue((balise.text or "").strip(), balise.tag)


class Lecture(unittest.TestCase):
    """Un site qui répond au compte-gouttes ne doit pas bloquer la fabrique (serveur local d'essai)."""

    def serveur(self, pause):
        import http.server
        import threading
        import time

        class Goutte(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                for _ in range(5):
                    self.wfile.write(b"<p>x</p>")
                    self.wfile.flush()
                    time.sleep(pause)

            def log_message(self, *args):
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Goutte)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        return f"http://127.0.0.1:{srv.server_port}/"

    def test_page_lente_arretee(self):
        self.addCleanup(fabrique._injoignables.clear)
        url = self.serveur(0.3)
        ancien, fabrique.DUREE_MAX = fabrique.DUREE_MAX, 0.5
        try:
            with self.assertRaises(TimeoutError):
                fabrique.lire(url)
        finally:
            fabrique.DUREE_MAX = ancien

    def test_site_injoignable_pas_rappele(self):
        fabrique._injoignables.clear()
        self.addCleanup(fabrique._injoignables.clear)
        url = self.serveur(0.3)
        ancien, fabrique.DUREE_MAX = fabrique.DUREE_MAX, 0.5
        try:
            with self.assertRaises(TimeoutError):
                fabrique.lire(url)
        finally:
            fabrique.DUREE_MAX = ancien
        with self.assertRaisesRegex(urllib.error.URLError, "déjà injoignable"):
            fabrique.lire(url + "autre-page")

    def test_connexion_fermee_pas_retenue(self):
        import http.server
        import threading

        class Ferme(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.close_connection = True  # ferme sans rien répondre, comme Météo-France pour robots.txt

            def log_message(self, *args):
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Ferme)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        self.addCleanup(fabrique._injoignables.clear)
        with self.assertRaises(OSError):
            fabrique.lire(f"http://127.0.0.1:{srv.server_port}/robots.txt")
        self.assertEqual(fabrique._injoignables, {})

    def test_page_normale(self):
        url = self.serveur(0)
        self.assertEqual(fabrique.lire(url), "<p>x</p>" * 5)


if __name__ == "__main__":
    unittest.main()
