import datetime as dt
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import tableau  # noqa: E402

MAINTENANT = dt.datetime(2026, 12, 18, 10, 47, tzinfo=dt.timezone.utc)


def page(id_, etat="ok", entrees=None):
    return {"id": id_, "nom": f"Page {id_}", "url": "https://exemple.fr/", "flux": "https://f/x.xml",
            "etat": etat, "entrees": entrees or []}


def entree(titre, vue):
    return {"titre": titre, "lien": "https://exemple.fr/a", "date_evenement": "2026-12-26", "vue": vue}


class Etat(unittest.TestCase):
    def test_panne_garde_les_anciennes_entrees(self):
        avant = tableau.etat_suivant({}, [page("a", entrees=[entree("Loto", "2026-12-15T10:00:00+00:00")])],
                                     MAINTENANT - dt.timedelta(hours=6))
        apres = tableau.etat_suivant(avant, [page("a", "vide")], MAINTENANT)
        p = apres["pages"][0]
        self.assertEqual(p["etat"], "vide")
        self.assertEqual(p["n"], 0)
        self.assertEqual([e["titre"] for e in p["entrees"]], ["Loto"])
        self.assertEqual([f["ok"] for f in apres["fabrications"]], [True, False])

    def test_historique_et_nouveautes_limites(self):
        etat = {}
        for i in range(12):
            etat = tableau.etat_suivant(etat, [page("a", entrees=[
                entree(f"E{j}", f"2026-12-{10 + j:02d}T08:00:00+00:00") for j in range(7)])], MAINTENANT)
        self.assertEqual(len(etat["fabrications"]), tableau.HISTORIQUE)
        self.assertEqual([n["titre"] for n in etat["nouveautes"]], ["E6", "E5", "E4", "E3", "E2"])


class Textes(unittest.TestCase):
    def test_il_y_a(self):
        self.assertEqual(tableau.il_y_a("2026-12-18T07:00:00+00:00", MAINTENANT), "aujourd'hui")
        self.assertEqual(tableau.il_y_a("2026-12-17T07:00:00+00:00", MAINTENANT), "hier")
        self.assertEqual(tableau.il_y_a("2026-12-15T07:00:00+00:00", MAINTENANT), "il y a 3\u00a0j")
        self.assertEqual(tableau.il_y_a(None, MAINTENANT), "jamais")

    def test_prochaine(self):
        self.assertEqual(tableau.prochaine(MAINTENANT), dt.datetime(2026, 12, 18, 16, 47, tzinfo=dt.timezone.utc))
        soir = dt.datetime(2026, 12, 18, 20, 0, tzinfo=dt.timezone.utc)
        self.assertEqual(tableau.prochaine(soir), dt.datetime(2026, 12, 19, 6, 47, tzinfo=dt.timezone.utc))

    def test_pages_ecrites(self):
        etat = tableau.etat_suivant({}, [page("a", entrees=[entree("Loto <b>", "2026-12-18T08:00:00+00:00")]),
                                         page("b", "injoignable")], MAINTENANT)
        with tempfile.TemporaryDirectory() as d:
            tableau.ecrire(Path(d), etat, MAINTENANT)
            principal = (Path(d) / "tableau.html").read_text()
            self.assertIn("1 page à regarder", principal)
            self.assertIn("Loto &lt;b&gt;", principal)
            self.assertIn("le site ne répond pas", principal)
            self.assertIn("La dernière fabrication", principal)
            self.assertTrue((Path(d) / "tableau" / "a.html").exists())
            self.assertTrue((Path(d) / "etat.json").exists())

    def test_lecture_affichee_a_la_place_des_entrees(self):
        p = page("crues-tet-2")
        p["resume"] = "0,38 m le 18/12 à 15 h 15"
        etat = tableau.etat_suivant({}, [p], MAINTENANT)
        self.assertIn("0,38 m le 18/12 à 15 h 15", tableau.page_principale(etat, MAINTENANT))
        en_panne = tableau.etat_suivant(etat, [page("crues-tet-2", "injoignable")], MAINTENANT)
        self.assertEqual(en_panne["pages"][0]["resume"], "0,38 m le 18/12 à 15 h 15")

    def test_rien_a_signaler_n_est_pas_une_panne(self):
        etat = tableau.etat_suivant({}, [page("vigilance-66-1", "rien"), page("fillols-1")], MAINTENANT)
        self.assertTrue(etat["fabrications"][-1]["ok"])
        html = tableau.page_principale(etat, MAINTENANT)
        self.assertIn("Tout va bien", html)
        self.assertIn("Rien à signaler", html)
        self.assertIn("rien à signaler pour l'instant", html)
        self.assertIn("Rien à signaler", tableau.page_detail(etat["pages"][0], MAINTENANT))


if __name__ == "__main__":
    unittest.main()
