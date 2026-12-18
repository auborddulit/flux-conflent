import datetime as dt
import json
import os
import sys
import unittest
import urllib.error
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import fabrique  # noqa: E402
import lecteurs  # noqa: E402

# Un vendredi d'été, à 18 h 47 à Paris : la carte de demain vient de paraître.
MAINTENANT = dt.datetime(2026, 7, 17, 16, 47, tzinfo=dt.timezone.utc)
URL_FORETS = "https://public-api.meteofrance.fr/public/DPMeteoForets/v1/carte/departement/encours"
SOURCE = next(s for s in fabrique.SOURCES if s["id"] == "feux-66")
assembler = SOURCE["assembler"]
lire_forets = lecteurs.meteo_forets("66")


def csv_forets(j1, j2, quand="2026-07-17T15:02:00Z", departement="66"):
    """CSV de Météo des forêts réduit à la forme de la documentation officielle (valeurs inventées)."""
    return ("reference_time;dep_code;niveau_j1;niveau_j2;dep_nom\r\n"
            f"{quand};{departement};{j1};{j2};Pyrénées-Orientales\r\n")


def json_massifs(conflent, cles_2025=False):
    """Fichier du jour de la carte d'accès aux massifs, réduit à la forme relevée le 18/12/2026 (valeurs inventées)."""
    massifs = {(str(i) if cles_2025 else f"66{i}"): [1, 0] for i in range(1, 10)}
    massifs["3" if cles_2025 else "663"] = [conflent, 0]
    return json.dumps({"massifs": massifs, "zm": {f"66{i}": 1 for i in range(1, 10)}})


def url_massif(jour):
    return f"https://www.risque-prevention-incendie.fr/static/66/import_data/{jour:%Y%m%d}.json"


def massif(niveau, jour, decalage):
    return lecteurs.massif("663", "Conflent", decalage)(json_massifs(niveau), url_massif(jour))


def lectures(j1=1, j2=1, aujourd_hui=1, demain=1, quand="2026-07-17T15:02:00Z"):
    ref = dt.datetime.fromisoformat(quand.replace("Z", "+00:00"))
    jour = ref.astimezone(lecteurs.PARIS).date()
    return [lire_forets(csv_forets(j1, j2, quand), URL_FORETS),
            massif(aujourd_hui, jour, 0), massif(demain, jour + dt.timedelta(days=1), 1)]


def publie(entrees):
    """Ce que precedent() relit dans le flux publié."""
    return [{**e, "date_evenement": None} for e in entrees]


class Lecteurs(unittest.TestCase):
    def test_meteo_forets(self):
        j1, j2 = lire_forets(csv_forets(3, 4), URL_FORETS)
        self.assertEqual((j1["jour"], j1["niveau"]), (dt.date(2026, 7, 18), 3))
        self.assertEqual((j2["jour"], j2["niveau"]), (dt.date(2026, 7, 19), 4))
        self.assertEqual(j1["titre"], "Danger élevé demain, très élevé après-demain")

    def test_meteo_forets_hors_saison(self):
        self.assertEqual(lire_forets("reference_time;dep_code;niveau_j1;niveau_j2;dep_nom\n", URL_FORETS), [])

    def test_meteo_forets_forme_inattendue(self):
        for texte in ("<html>maintenance</html>", csv_forets(5, 1), csv_forets(2, 2, departement="11"),
                      csv_forets(2, 2, quand="hier")):
            with self.assertRaises(ValueError):
                lire_forets(texte, URL_FORETS)

    def test_massif(self):
        jour = dt.date(2026, 7, 18)
        e = lecteurs.massif("663", "Conflent", 1)(json_massifs(3), url_massif(jour))[0]
        self.assertEqual((e["jour"], e["niveau"]), (jour, 3))
        self.assertEqual(e["titre"], "Conflent demain : rouge, accès interdit")
        # En 2025, les massifs étaient numérotés de 1 à 9
        e = lecteurs.massif("663", "Conflent", 0)(json_massifs(2, cles_2025=True), url_massif(jour))[0]
        self.assertEqual(e["niveau"], 2)

    def test_massif_forme_inattendue(self):
        lire = lecteurs.massif("663", "Conflent", 0)
        for texte in ("<html></html>", json.dumps({"zm": {}}), json.dumps({"massifs": {"661": [1, 0]}}),
                      json_massifs(7)):
            with self.assertRaises(ValueError):
                lire(texte, url_massif(dt.date(2026, 7, 17)))

    def test_adresse_du_jour_a_l_heure_de_paris(self):
        tard = dt.datetime(2026, 7, 17, 22, 30, tzinfo=dt.timezone.utc)  # 0 h 30 à Paris, le 18
        self.assertTrue(lecteurs.adresse_massifs("66", 0)(tard).endswith("/66/import_data/20260718.json"))
        self.assertTrue(lecteurs.adresse_massifs("66", 1)(tard).endswith("/66/import_data/20260719.json"))

    def test_saison_des_massifs(self):
        self.assertFalse(lecteurs.hors_saison_massifs(MAINTENANT))
        self.assertTrue(lecteurs.hors_saison_massifs(dt.datetime(2026, 12, 18, 10, tzinfo=dt.timezone.utc)))


class Assembler(unittest.TestCase):
    def test_rien_quand_le_danger_est_faible(self):
        self.assertEqual(assembler(lectures(j1=1, j2=1, aujourd_hui=1, demain=1), [], MAINTENANT), [])
        self.assertEqual(assembler([[], [], []], [], MAINTENANT), [])  # hors saison

    def test_une_entree_pour_plusieurs_jours_au_meme_niveau(self):
        [e] = assembler(lectures(j1=3, j2=3), [], MAINTENANT)
        self.assertEqual(e["guid"], "feux-66-danger-3-20260718")
        self.assertEqual(e["titre"], "Danger de feux : élevé demain (samedi 18 juillet)")
        self.assertIn("danger de feux de forêt élevé (orange), prévu du 18/07/2026 au 19/07/2026", e["extrait"])
        self.assertIn("Source : Météo-France, Météo des forêts du 17/07/2026 à 17 h 02", e["extrait"])

    def test_le_lendemain_la_meme_entree_s_allonge(self):
        hier = publie(assembler(lectures(j1=3, j2=3), [], MAINTENANT))
        demain = MAINTENANT + dt.timedelta(days=1)
        [e] = assembler(lectures(j1=3, j2=3, quand="2026-07-18T15:00:00Z"), hier, demain)
        self.assertEqual(e["guid"], hier[0]["guid"])
        self.assertEqual(e["titre"], hier[0]["titre"])
        self.assertIn("du 18/07/2026 au 20/07/2026", e["extrait"])

    def test_nouvelle_entree_quand_le_niveau_change(self):
        hier = publie(assembler(lectures(j1=3, j2=3), [], MAINTENANT))
        demain = MAINTENANT + dt.timedelta(days=1)
        nouvelle, ancienne = assembler(lectures(j1=3, j2=4, quand="2026-07-18T15:00:00Z"), hier, demain)
        self.assertEqual(nouvelle["titre"], "Danger de feux : très élevé après-demain (lundi 20 juillet)")
        self.assertEqual(ancienne["guid"], hier[0]["guid"])
        self.assertIn("du 18/07/2026 au 19/07/2026", ancienne["extrait"])

    def test_apres_une_pause_c_est_une_nouvelle_entree(self):
        hier = publie(assembler(lectures(j1=3, j2=3), [], MAINTENANT))
        plus_tard = MAINTENANT + dt.timedelta(days=3)
        [nouvelle, ancienne] = assembler(lectures(j1=3, j2=1, quand="2026-07-20T15:00:00Z"), hier, plus_tard)
        self.assertEqual(nouvelle["guid"], "feux-66-danger-3-20260721")
        self.assertEqual(ancienne["guid"], "feux-66-danger-3-20260718")

    def test_prevision_revue_a_la_baisse(self):
        hier = publie(assembler(lectures(j1=3, j2=3), [], MAINTENANT))
        demain = MAINTENANT + dt.timedelta(days=1)
        [e] = assembler(lectures(j1=1, j2=1, quand="2026-07-18T15:00:00Z"), hier, demain)
        self.assertIn("prévu le 18/07/2026.", e["extrait"])
        self.assertIn("Source : Météo-France, Météo des forêts du 17/07/2026", e["extrait"])

    def test_prevision_levee_avant_de_commencer(self):
        hier = publie(assembler(lectures(j1=1, j2=3), [], MAINTENANT))
        self.assertEqual(len(hier), 1)
        demain = MAINTENANT + dt.timedelta(days=1)
        self.assertEqual(assembler(lectures(j1=1, j2=1, quand="2026-07-18T15:00:00Z"), hier, demain), [])

    def test_massif_orange_puis_rouge(self):
        orange, rouge = sorted(assembler(lectures(aujourd_hui=2, demain=3), [], MAINTENANT),
                               key=lambda e: e["guid"])
        self.assertEqual(rouge["titre"], "Massif du Conflent : accès interdit demain (samedi 18 juillet)")
        self.assertEqual(orange["titre"],
                         "Massif du Conflent : véhicules interdits sur les pistes aujourd'hui (vendredi 17 juillet)")
        self.assertIn("pistes et sentiers du massif interdits à tous", rouge["extrait"])
        self.assertIn("Source : préfecture des Pyrénées-Orientales", rouge["extrait"])
        self.assertTrue(rouge["lien"].startswith("https://www.risque-prevention-incendie.fr/"))

    def test_massif_jaune_ne_donne_rien(self):
        self.assertEqual(assembler(lectures(aujourd_hui=1, demain=1), [], MAINTENANT), [])


class Fabrique(unittest.TestCase):
    def setUp(self):
        self.precedent = mock.patch.object(fabrique, "precedent", return_value=(None, {}, []))
        self.robots = mock.patch.object(fabrique, "autorise", return_value=True)
        self.precedent.start()
        self.robots.start()

    def tearDown(self):
        self.precedent.stop()
        self.robots.stop()

    def fabriquer(self, lire, maintenant=MAINTENANT):
        with mock.patch.dict(os.environ, {"METEO_FRANCE_CLE": "CLE-SECRETE-123"}), \
                mock.patch.object(fabrique, "lire", side_effect=lire):
            return fabrique.fabriquer(SOURCE, maintenant)

    def test_cle_envoyee_seulement_a_meteo_france(self):
        recu = {}

        def lire(url, entetes=None):
            recu[url] = entetes or {}
            return csv_forets(3, 3) if "meteofrance" in url else json_massifs(3)

        texte, problemes, pages = self.fabriquer(lire)
        self.assertEqual(problemes, [])
        for url, entetes in recu.items():
            self.assertEqual("apikey" in entetes, "public-api.meteofrance.fr" in url, url)
        self.assertNotIn("CLE-SECRETE", texte)
        self.assertIn("Massif du Conflent : accès interdit aujourd'hui", texte)
        self.assertIn("Danger de feux : élevé demain", texte)
        self.assertTrue(pages[1]["url"].endswith("/20260717.json"))
        self.assertTrue(pages[2]["url"].endswith("/20260718.json"))

    def test_hors_saison_rien_a_signaler(self):
        hiver = dt.datetime(2026, 12, 18, 15, 47, tzinfo=dt.timezone.utc)

        def lire(url, entetes=None):
            raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

        texte, problemes, pages = self.fabriquer(lire, hiver)
        self.assertEqual(problemes, [])
        self.assertEqual([p["etat"] for p in pages], ["rien", "rien", "rien"])
        self.assertNotIn("<item>", texte)

    def test_carte_du_jour_absente_en_saison_est_une_panne(self):
        def lire(url, entetes=None):
            if url.endswith("20260717.json"):
                raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)
            return csv_forets(1, 1) if "meteofrance" in url else json_massifs(1)

        texte, problemes, pages = self.fabriquer(lire)
        self.assertEqual(pages[1]["etat"], "injoignable")
        self.assertEqual(len(problemes), 1)

    def test_aller_retour_par_le_flux_publie(self):
        def lire(url, entetes=None):
            return csv_forets(3, 3) if "meteofrance" in url else json_massifs(1)

        texte, _, _ = self.fabriquer(lire)
        self.precedent.stop()
        with mock.patch.object(fabrique, "lire", return_value=texte):
            _, dates, anciennes = fabrique.precedent("feux-66")
        self.precedent.start()
        demain = MAINTENANT + dt.timedelta(days=1)
        [e] = assembler(lectures(j1=3, j2=3, quand="2026-07-18T15:00:00Z"), anciennes, demain)
        self.assertEqual(e["guid"], "feux-66-danger-3-20260718")
        self.assertIn("du 18/07/2026 au 20/07/2026", e["extrait"])


if __name__ == "__main__":
    unittest.main()
