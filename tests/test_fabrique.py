import datetime as dt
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
