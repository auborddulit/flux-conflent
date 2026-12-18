import datetime as dt
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import fabrique  # noqa: E402
import lecteurs  # noqa: E402

URL_RSS = "https://www.vigicrues.gouv.fr/territoire/rss?CdEntVigiCru=MO12"
URL_HUBEAU = "https://hubeau.eaufrance.fr/api/v2/hydrometrie/observations_tr?code_entite=Y044401001"
MAINTENANT = dt.datetime(2026, 12, 18, 15, 47, tzinfo=dt.timezone.utc)


def rss(couleur, quand="Fri, 18 Dec 2026 10:02:00 +0100", code="MO12"):
    """Flux RSS Vigicrues d'un tronçon, réduit à la forme relevée le 18/12/2026 (valeurs inventées)."""
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>Vigicrues : Tronçon(s) de cours d'eau en vigilance crues</title><link>http://www.vigicrues.gouv.fr/</link>
<item><title>Têt : {couleur}</title>
<link>http://www.vigicrues.gouv.fr/bulletin-local.php?CdEntVigiCru=21</link>
<description>Actualisation de la page du territoire le vendredi 18 décembre 2026 à 10h02 HL
&lt;p&gt;Nom du tronçon : &lt;b&gt;Têt&lt;/b&gt; ({code})
&lt;br /&gt;Couleur de vigilance crues du tronçon : &lt;b&gt;{couleur}&lt;/b&gt;
&lt;br/&gt;Nom du territoire de vigilance crues : Méditerranée Ouest&lt;/p&gt;</description>
<pubDate>{quand}</pubDate><guid>http://www.vigicrues.gouv.fr/bulletin-local.php?CdEntVigiCru=21</guid>
</item></channel></rss>"""


def hubeau(mm=1234.0, quand="2026-12-18T14:05:00Z"):
    """Réponse Hub'Eau observations_tr réduite à la forme relevée le 18/12/2026 (valeurs inventées)."""
    return json.dumps({"count": 4435, "first": URL_HUBEAU, "next": None, "data": [
        {"code_station": "Y044401001", "date_obs": quand, "resultat_obs": mm}]})


lire_troncon = lecteurs.vigicrues_troncon("MO12")
lire_hauteur = lecteurs.hubeau_hauteur("Y044401001", "Marquixanes")
assembler = lecteurs.crues("crues-tet", "la Têt")


def lectures(couleur, quand="Fri, 18 Dec 2026 10:02:00 +0100", mm=1234.0):
    return [lire_troncon(rss(couleur, quand), URL_RSS), lire_hauteur(hubeau(mm), URL_HUBEAU)]


class Lecteurs(unittest.TestCase):
    def test_troncon(self):
        e = lire_troncon(rss("jaune"), URL_RSS)[0]
        self.assertEqual((e["troncon"], e["couleur"], e["territoire"]), ("Têt", "jaune", "Méditerranée Ouest"))
        self.assertEqual(e["lien"], "https://www.vigicrues.gouv.fr/bulletin-local.php?CdEntVigiCru=21")
        self.assertEqual(e["mise_a_jour"].strftime("%d/%m %H:%M"), "18/12 10:02")

    def test_hauteur_en_metres(self):
        e = lire_hauteur(hubeau(377.0), URL_HUBEAU)[0]
        self.assertEqual(e["titre"], "0,38 m le 18/12 à 15 h 05")

    def test_formes_inattendues(self):
        for texte in ("<html>maintenance</html>", rss("violet"), rss("jaune", code="MO13"), rss("jaune", quand="?")):
            with self.assertRaises(ValueError):
                lire_troncon(texte, URL_RSS)
        for texte in ("<html></html>", json.dumps({"data": []}), json.dumps({"data": [{"date_obs": "x"}]})):
            with self.assertRaises(ValueError):
                lire_hauteur(texte, URL_HUBEAU)


class Assemblage(unittest.TestCase):
    def test_vert_depuis_le_debut_rien(self):
        self.assertEqual(assembler(lectures("vert"), [], MAINTENANT), [])

    def test_passage_au_jaune_puis_retour_au_vert(self):
        jaune = assembler(lectures("jaune"), [], MAINTENANT)
        self.assertEqual(len(jaune), 1)
        self.assertEqual(jaune[0]["titre"], "Crues de la Têt : vigilance jaune")
        self.assertEqual(jaune[0]["guid"], "crues-tet-jaune-202612181002")
        self.assertEqual(jaune[0]["extrait"],
                         "Vigilance crues jaune sur le tronçon Têt (Méditerranée Ouest). "
                         "Hauteur de la Têt à Marquixanes : 1,23 m le 18/12 à 15 h 05. "
                         "Sources : © Vigicrues, mise à jour du 18/12/2026 à 10 h 02 ; Hub'Eau pour la hauteur.")
        # Toujours jaune au bulletin de 16 h : même entrée (pas de nouvelle annonce), hauteur à jour.
        encore = assembler(lectures("jaune", "Fri, 18 Dec 2026 16:00:00 +0100", mm=1500.0), jaune, MAINTENANT)
        self.assertEqual([x["guid"] for x in encore], ["crues-tet-jaune-202612181002"])
        self.assertIn("1,50 m", encore[0]["extrait"])
        # Orange : nouvelle entrée, la jaune reste dessous.
        orange = assembler(lectures("orange", "Sat, 19 Dec 2026 06:00:00 +0100"), encore, MAINTENANT)
        self.assertEqual([x["titre"] for x in orange],
                         ["Crues de la Têt : vigilance orange", "Crues de la Têt : vigilance jaune"])
        vert = assembler(lectures("vert", "Sun, 20 Dec 2026 10:00:00 +0100"), orange, MAINTENANT)
        self.assertEqual(vert[0]["titre"], "Crues de la Têt : retour au vert")
        self.assertEqual(len(assembler(lectures("vert", "Mon, 21 Dec 2026 10:00:00 +0100"), vert, MAINTENANT)), 3)

    def test_historique_limite(self):
        entrees = []
        for i, couleur in enumerate(["jaune", "vert"] * 8):
            entrees = assembler(lectures(couleur, f"Fri, {i + 1:02d} Jan 2027 10:00:00 +0100"), entrees, MAINTENANT)
        self.assertEqual(len(entrees), lecteurs.HISTORIQUE_CRUES)


class Fabrique(unittest.TestCase):
    def fabriquer(self, couleur, ancien_flux=None):
        source = next(s for s in fabrique.SOURCES if s["id"] == "crues-tet")
        reponses = {URL_RSS: rss(couleur)}

        def lire(url, entetes=None):
            if url.endswith("crues-tet.xml"):
                if ancien_flux is None:
                    raise OSError("pas encore publié")
                return ancien_flux
            return reponses[URL_RSS] if "vigicrues" in url else hubeau()

        with mock.patch.object(fabrique, "autorise", return_value=True), \
                mock.patch.object(fabrique, "lire", side_effect=lire):
            return fabrique.fabriquer(source, MAINTENANT)

    def test_garde_l_historique_et_la_date_de_parution(self):
        texte, problemes, pages = self.fabriquer("jaune")
        self.assertEqual(problemes, [])
        self.assertEqual([p["resume"] for p in pages], ["Têt : jaune", "1,23 m le 18/12 à 15 h 05"])
        self.assertEqual(len(pages[0]["entrees"]), 1)
        # Fabrication suivante, couleur inchangée : même entrée, même date de parution.
        plus_tard = MAINTENANT + dt.timedelta(hours=6)
        with mock.patch.object(fabrique, "precedent", return_value=fabrique_precedent(texte)):
            source = next(s for s in fabrique.SOURCES if s["id"] == "crues-tet")
            with mock.patch.object(fabrique, "autorise", return_value=True), \
                    mock.patch.object(fabrique, "lire", side_effect=lambda u, h=None: rss("jaune") if "vigicrues" in u else hubeau()):
                texte2, _, _ = fabrique.fabriquer(source, plus_tard)
        self.assertEqual(texte2.count("<item>"), 1)
        self.assertIn("<pubDate>Fri, 18 Dec 2026 15:47:00 +0000</pubDate>", texte2)

    def test_tout_vert_n_est_pas_une_panne(self):
        texte, problemes, pages = self.fabriquer("vert")
        self.assertEqual(problemes, [])
        self.assertEqual([p["etat"] for p in pages], ["ok", "ok"])
        self.assertNotIn("<item>", texte)


def fabrique_precedent(texte):
    """Ce que precedent() rendrait si le flux `texte` était déjà publié."""
    with mock.patch.object(fabrique, "lire", return_value=texte):
        return fabrique.precedent("crues-tet")


if __name__ == "__main__":
    unittest.main()
