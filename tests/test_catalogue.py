import json
import os
import re
import sys
import unittest
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import catalogue  # noqa: E402
import fabrique  # noqa: E402

PUBLIQUE = "https://exemple.invalid/flux"
RACINE = os.path.join(os.path.dirname(__file__), "..")


def site(adresse: str) -> str:
    return urllib.parse.urlsplit(adresse).netloc.removeprefix("www.")


class Catalogue(unittest.TestCase):
    """Demande B de Mairie Poppins (docs/demandes-flux-conflent.md § 7.4)."""

    def setUp(self):
        self.cat = json.loads(catalogue.ecrire(PUBLIQUE))
        self.sources = self.cat["sources"]
        self.flux = [f for s in self.sources for f in s["flux"]]

    def test_json_version_1(self):
        self.assertEqual(self.cat["version"], 1)
        self.assertEqual(set(self.cat), {"version", "sources"})

    def test_identifiants(self):
        ids = [s["id"] for s in self.sources]
        self.assertEqual(len(ids), len(set(ids)))
        for i in ids:
            self.assertRegex(i, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        for connu in ("fillols", "catllar", "cc-conflent-canigo", "crues-tet", "feux-66", "vigilance-66"):
            self.assertIn(connu, ids)

    def test_flux_fabriques_et_sources(self):
        fabriques = {f["adresse"] for f in self.flux if f["fabrique"]}
        declares = {f"{PUBLIQUE}/{s['id']}.xml" for s in fabrique.SOURCES}
        self.assertEqual(fabriques, declares)  # chaque flux fabriqué une fois, aucun inventé
        for f in self.flux:
            self.assertEqual(f["fabrique"], f["adresse"].startswith(PUBLIQUE + "/"), f["adresse"])

    def test_insee(self):
        noms = {code: nom for nom, code in fabrique.COMMUNES.items()}
        for s in self.sources:
            with self.subTest(s["id"]):
                if s["genre"] == "mairie":
                    self.assertRegex(s["insee"], r"^66\d{3}$")
                    self.assertEqual(noms[s["insee"]], s["nom_court"])  # le code est bien celui de cette commune
                else:
                    self.assertNotIn("insee", s)
        par_flux = {s["id"]: s.get("insee") for s in fabrique.SOURCES}
        for s in catalogue.CATALOGUE:  # même code que celui écrit dans les entrées (demande A)
            for ident in s["fabriques"]:
                self.assertEqual(par_flux[ident], s.get("insee"), ident)

    def test_valeurs_permises(self):
        cles = {"id", "nom", "nom_court", "genre", "alerte", "insee", "annuaire", "site", "flux"}
        for s in self.sources:
            with self.subTest(s["id"]):
                self.assertLessEqual(set(s), cles)
                self.assertTrue(s["nom"] and s["nom_court"])
                self.assertIn(s["genre"], catalogue.GENRES)
                self.assertEqual("alerte" in s, s["genre"] == "alerte")
                if "alerte" in s:
                    self.assertIn(s["alerte"], catalogue.ALERTES)
                if "annuaire" in s:
                    self.assertRegex(s["annuaire"], r"^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$")
                for f in s["flux"]:
                    self.assertEqual(set(f), {"adresse", "rubriques", "fabrique"} | (set() if f["fabrique"] else {"copie"}))
                    self.assertTrue(f["rubriques"])
                    self.assertLessEqual(set(f["rubriques"]), set(catalogue.RUBRIQUES))

    def test_au_moins_un_flux_sans_double(self):
        for s in self.sources:
            self.assertTrue(s["flux"], s["id"])
        adresses = [f["adresse"] for f in self.flux]
        self.assertEqual(len(adresses), len(set(adresses)))

    def test_ni_vide_ni_fige(self):
        retires = {adresse for _, _, adresse, _, etat, _ in catalogue.FLUX_ORIGINE if etat != "vivant"}
        self.assertTrue(retires)
        self.assertFalse(retires & {f["adresse"] for f in self.flux})
        self.assertNotIn("valmanya", [s["id"] for s in self.sources])  # son seul flux est figé
        ids = {s["id"] for s in catalogue.CATALOGUE}
        for ident, _, adresse, rubriques, etat, _ in catalogue.FLUX_ORIGINE:
            with self.subTest(adresse):
                self.assertIn(etat, catalogue.ETATS_ORIGINE)
                self.assertLessEqual(set(rubriques), set(catalogue.RUBRIQUES))
                if etat == "vivant":
                    self.assertIn(ident, ids)

    def test_fillols_et_ses_deux_flux(self):
        fillols = next(s for s in self.sources if s["id"] == "fillols")
        self.assertEqual(fillols["insee"], "66078")
        self.assertEqual(fillols["flux"], [
            {"adresse": f"{PUBLIQUE}/fillols.xml", "rubriques": ["annonces", "agenda"], "fabrique": True},
            {"adresse": f"{PUBLIQUE}/fillols-documents.xml", "rubriques": ["documents"], "fabrique": True}])
        ria = next(s for s in self.sources if s["id"] == "ria-sirach")
        self.assertEqual([f["adresse"] for f in ria["flux"]], [
            f"{PUBLIQUE}/ria-sirach-documents.xml", "https://riasirach.fr/feed/", "https://riasirach.fr/events/feed/"])

    def test_copies_des_vrais_flux(self):
        """Demande D (§ 9.6) : chaque vrai flux vivant a sa copie, jamais listée comme un flux à part."""
        vivants = [adresse for _, _, adresse, _, etat, _ in catalogue.FLUX_ORIGINE if etat == "vivant"]
        self.assertEqual(sorted(vivants), sorted(catalogue.COPIES))
        copies = {f["adresse"]: f["copie"] for f in self.flux if not f["fabrique"]}
        self.assertEqual(sorted(copies), sorted(vivants))
        self.assertEqual(copies["https://catllar.fr/feed/"], f"{PUBLIQUE}/catllar-copie.xml")
        self.assertEqual(sorted(copies.values()), sorted(f"{PUBLIQUE}/{s['id']}.xml" for s in fabrique.COPIES))
        self.assertFalse(set(copies.values()) & {f["adresse"] for f in self.flux})
        self.assertEqual(len(set(copies.values())), len(vivants))
        self.assertFalse({s["id"] for s in fabrique.COPIES} & {s["id"] for s in fabrique.SOURCES})

    def test_copies_sans_extrait(self):
        """Les sites qui interdisent la reproduction : titre, date et lien seulement."""
        interdits = {"cc-conflent-canigo-copie", "los-masos-copie", "villefranche-de-conflent-copie",
                     "fontpedrouse-copie", "departement-66-copie", "departement-66-agenda-copie"}
        self.assertEqual({s["id"] for s in fabrique.COPIES if s["sans_extrait"]}, interdits)

    def test_site_de_la_source(self):
        """Le site annoncé est celui que lisent ses flux (fabriqués ou d'origine)."""
        pages = {s["id"]: s["pages"] for s in fabrique.SOURCES}
        for s in catalogue.CATALOGUE:
            if s["genre"] == "alerte":
                continue
            with self.subTest(s["id"]):
                lus = {site(p[1]) for ident in s["fabriques"] for p in pages[ident] if isinstance(p[1], str)}
                lus |= {site(a) for i, _, a, _, e, _ in catalogue.FLUX_ORIGINE if i == s["id"] and e == "vivant"}
                if s["id"] != "vernet-les-bains":  # son site est en refonte ; seule sa lettre a un flux
                    self.assertIn(site(s["site"]), lus)

    def test_readme_reprend_les_flux_d_origine(self):
        with open(os.path.join(RACINE, "README.md"), encoding="utf-8") as f:
            texte = f.read()
        partie = texte.split("## Flux d'origine", 1)[1].split("\n## ", 1)[0]
        lignes = [ligne for ligne in partie.splitlines() if re.match(r"\| .* \| `", ligne)]
        self.assertEqual(lignes, [f"| {nom} | `{adresse}` | {remarque} |"
                                  for _, nom, adresse, _, _, remarque in catalogue.FLUX_ORIGINE])

    def test_rubriques_hors_catalogue(self):
        texte = ('<category domain="rubrique">annonces</category><category domain="rubrique">agenda</category>'
                 '<category domain="rubrique">documents</category>')
        self.assertEqual(fabrique.rubriques_hors_catalogue("fillols", texte), {"documents"})
        self.assertEqual(fabrique.rubriques_hors_catalogue("fillols-documents", texte), {"annonces", "agenda"})


class Communes(unittest.TestCase):
    def test_fichier_des_communes(self):
        self.assertEqual(len(fabrique.COMMUNES), 226)
        self.assertEqual(len(set(fabrique.COMMUNES.values())), 226)
        for code in fabrique.COMMUNES.values():
            self.assertRegex(code, r"^66\d{3}$")

    def test_lieux_de_l_office_de_tourisme(self):
        for lieu, attendu in [("VINCA", ("Vinça", "66230")), ("EUS", ("Eus", "66074")),
                              ("VERNET-LES-BAINS", ("Vernet-les-Bains", "66222")),
                              ("LOS MASOS", ("Los Masos", "66104")),
                              ("ST-MICHEL-DE-LLOTES", ("Saint-Michel-de-Llotes", "66185")),
                              ("Molitg les Bains", ("Molitg-les-Bains", "66109")),
                              ("Prades centre", None), ("Stade de Prades", None)]:
            with self.subTest(lieu):
                self.assertEqual(fabrique.commune_du_lieu(lieu), attendu)


if __name__ == "__main__":
    unittest.main()
