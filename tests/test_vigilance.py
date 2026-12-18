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

LIEN = "https://vigilance.meteofrance.fr/fr/pyrenees-orientales"
URL = "https://public-api.meteofrance.fr/public/DPVigilance/v1/cartevigilance/encours"
lire_66 = lecteurs.vigilance("66", "Pyrénées-Orientales", LIEN)


def domaine(id_, phenomenes):
    return {"domain_id": id_, "max_color_id": max([c for _, c, _ in phenomenes], default=1),
            "phenomenon_items": [{"phenomenon_id": p, "phenomenon_max_color_id": c,
                                  "timelaps_items": [{"begin_time": a, "end_time": b, "color_id": k} for a, b, k in t]}
                                 for p, c, t in phenomenes]}


def carte(j66, j1_66, autres=None):
    """Fichier « carte » réduit, à la forme du descriptif technique Météo-France (valeurs inventées)."""
    autres = autres or []
    return json.dumps({"product": {
        "warning_type": "vigilance", "type_cdp": "cdp_carte_externe", "update_time": "2026-12-18T15:00:00Z",
        "domain_id": "FRA", "global_max_color_id": 3,
        "periods": [
            {"echeance": "J", "begin_validity_time": "2026-12-17T23:00:00Z", "end_validity_time": "2026-12-18T23:00:00Z",
             "timelaps": {"domain_ids": autres + [domaine("66", j66)]}},
            {"echeance": "J1", "begin_validity_time": "2026-12-18T23:00:00Z", "end_validity_time": "2026-12-19T23:00:00Z",
             "timelaps": {"domain_ids": autres + [domaine("66", j1_66)]}},
        ]}, "meta": {"generation_timestamp": "2026-12-18T15:00:00Z"}})


VERT = [("1", 1, [("2026-12-17T23:00:00Z", "2026-12-18T23:00:00Z", 1)])]
# Aujourd'hui : vent jaune de 6 h à 14 h puis orange jusqu'à minuit ; demain : vent jaune toute la journée,
# orages jaunes de 15 h à 21 h 30.
J = [("1", 3, [("2026-12-17T23:00:00Z", "2026-12-18T05:00:00Z", 1),
               ("2026-12-18T05:00:00Z", "2026-12-18T13:00:00Z", 2),
               ("2026-12-18T13:00:00Z", "2026-12-18T23:00:00Z", 3)]),
     ("2", 1, [("2026-12-17T23:00:00Z", "2026-12-18T23:00:00Z", 1)])]
J1 = [("1", 2, [("2026-12-18T23:00:00Z", "2026-12-19T23:00:00Z", 2)]),
      ("3", 2, [("2026-12-18T23:00:00Z", "2026-12-19T14:00:00Z", 1),
                ("2026-12-19T14:00:00Z", "2026-12-19T20:30:00Z", 2),
                ("2026-12-19T20:30:00Z", "2026-12-19T23:00:00Z", 1)])]


class Lecteur(unittest.TestCase):
    def test_une_entree_par_jour_phenomene_et_couleur(self):
        e = lire_66(carte(J, J1, autres=[domaine("11", [("1", 4, [])])]), URL)
        self.assertEqual([x["titre"] for x in e], [
            "Vigilance orange vent · vendredi 18 décembre",
            "Vigilance jaune vent · samedi 19 décembre",
            "Vigilance jaune orages · samedi 19 décembre",
        ])
        self.assertEqual(e[0]["guid"], "vigilance-66-2026-12-18-1-orange")
        self.assertEqual(e[0]["date_evenement"], dt.date(2026, 12, 18))
        self.assertEqual(e[0]["lien"], LIEN)
        self.assertEqual(e[0]["extrait"], "Pyrénées-Orientales. Jaune de 6 h à 14 h, orange de 14 h à minuit. "
                                          "Source : Météo-France, bulletin du 18/12/2026 à 16 h.")
        self.assertIn("Jaune toute la journée.", e[1]["extrait"])
        self.assertIn("Jaune de 15 h à 21 h 30.", e[2]["extrait"])

    def test_meme_vigilance_meme_guid_le_lendemain(self):
        # La vigilance « demain » d'hier devient « aujourd'hui » : même guid, donc pas de nouvelle entrée.
        hier = lire_66(carte(VERT, J1), URL)
        self.assertIn("vigilance-66-2026-12-19-1-jaune", [x["guid"] for x in hier])

    def test_tout_vert_aucune_entree(self):
        self.assertEqual(lire_66(carte(VERT, VERT), URL), [])

    def test_forme_inattendue(self):
        for texte in ("<html>maintenance</html>", json.dumps({"product": {}}),
                      json.dumps({"product": {"update_time": "2026-12-18T15:00:00Z", "periods": []}}),
                      carte(J, J1).replace('"66"', '"67"')):
            with self.assertRaises(ValueError):
                lire_66(texte, URL)


class Fabrique(unittest.TestCase):
    def setUp(self):
        self.source = next(s for s in fabrique.SOURCES if s["id"] == "vigilance-66")
        self.maintenant = dt.datetime(2026, 12, 18, 16, 47, tzinfo=dt.timezone.utc)
        self.patches = [mock.patch.object(fabrique, "autorise", return_value=True),
                        mock.patch.object(fabrique, "precedent", return_value=(None, {}, []))]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def test_cle_envoyee_mais_jamais_publiee(self):
        recu = {}

        def lire(url, entetes=None):
            recu.update(entetes or {})
            return carte(J, J1)

        with mock.patch.dict(os.environ, {"METEO_FRANCE_CLE": "CLE-SECRETE-123"}), \
                mock.patch.object(fabrique, "lire", side_effect=lire):
            texte, problemes, pages = fabrique.fabriquer(self.source, self.maintenant)
        self.assertEqual(recu["apikey"], "CLE-SECRETE-123")
        self.assertEqual(problemes, [])
        self.assertNotIn("CLE-SECRETE", texte)
        self.assertIn("Vigilance orange vent", texte)

    def test_tout_vert_ce_n_est_pas_une_panne(self):
        with mock.patch.dict(os.environ, {"METEO_FRANCE_CLE": "x"}), \
                mock.patch.object(fabrique, "lire", return_value=carte(VERT, VERT)):
            texte, problemes, pages = fabrique.fabriquer(self.source, self.maintenant)
        self.assertEqual(problemes, [])
        self.assertEqual(pages[0]["etat"], "rien")
        self.assertNotIn("<item>", texte)

    def test_cle_absente(self):
        with mock.patch.dict(os.environ, {"METEO_FRANCE_CLE": ""}), mock.patch.object(fabrique, "lire") as lire:
            texte, problemes, pages = fabrique.fabriquer(self.source, self.maintenant)
        lire.assert_not_called()
        self.assertEqual(pages[0]["etat"], "cle")
        self.assertIn("manque dans les secrets", problemes[0])

    def test_cle_refusee(self):
        erreur = urllib.error.HTTPError(URL, 401, "Unauthorized", {}, None)
        with mock.patch.dict(os.environ, {"METEO_FRANCE_CLE": "CLE-SECRETE-123"}), \
                mock.patch.object(fabrique, "lire", side_effect=erreur):
            texte, problemes, pages = fabrique.fabriquer(self.source, self.maintenant)
        self.assertEqual(pages[0]["etat"], "cle")
        self.assertIn("refusée ou expirée", problemes[0])
        self.assertNotIn("CLE-SECRETE", problemes[0])

    def test_forme_changee_est_une_panne(self):
        with mock.patch.dict(os.environ, {"METEO_FRANCE_CLE": "x"}), \
                mock.patch.object(fabrique, "lire", return_value="{}"):
            texte, problemes, pages = fabrique.fabriquer(self.source, self.maintenant)
        self.assertEqual(pages[0]["etat"], "vide")
        self.assertIn("forme attendue", problemes[0])


if __name__ == "__main__":
    unittest.main()
