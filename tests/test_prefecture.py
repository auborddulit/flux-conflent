"""Préfecture des Pyrénées-Orientales : pages réduites à la forme relevée le 18/12/2026, textes inventés."""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lecteurs  # noqa: E402

BASE = "https://www.pyrenees-orientales.gouv.fr"

COMMUNIQUES = """<html><body><nav><a class="fr-nav__link" href="/Actualites/Communique-de-presse">Communiqué de presse</a></nav>
<div id="main"><div class="fr-col-12"><div class="fr-card fr-card--horizontal"><div class="fr-card__body"><div class="fr-card__content">
<h2 class="fr-card__title"><a class="fr-card__link" href="/Actualites/Communique-de-presse/Annee-2026/Decembre-2026/Mesures-de-securite">
Mesures de sécurité pour une journée</a></h2><div class="fr-card__end"><p class="fr-card__detail">Publié le 17/12/2026</p></div>
</div></div><div class="fr-card__header"><p class="fr-logo">Préfet</p></div></div></div>
<div class="fr-col-12"><div class="fr-card"><h2 class="fr-card__title"><a class="fr-card__link"
href="/Actualites/Communique-de-presse/Annee-2026/Decembre-2026/Ceintures-de-protection">Ceintures de protection</a></h2></div></div>
<div class="fr-card"><a class="fr-card__link" href="/Actions-de-l-Etat/Autre">Autre rubrique</a></div></div></body></html>"""

SECHERESSE = """<html><body><div id="main"><h1>Point sur la situation et sur les restrictions d'usages de l'eau</h1>
<div class="fr-grid-row"><div class="fr-tag"><span class="fr-displayed-lg">Mis à jour le</span><span>07/12/2026</span></div></div>
<p>Un texte qu'on ne reprend pas.</p></div></body></html>"""

RECUEILS = """<html><body><div id="main"><h2>Année 2026</h2><div>
<a class="fr-link fr-link--download" href="/contenu/telechargement/51625/390173/file/Recueil du 18 décembre 2026.pdf">
Télécharger Recueil du 18 décembre 2026 <span class="fr-link__detail">PDF - 14,72 Mb - 18/12/2026</span></a>
<a class="fr-link fr-link--download" href="/contenu/telechargement/49743/378115/file/Recueil_06_07_2026.pdf">
Télécharger Recueil_06_07_2026 <span class="fr-link__detail">PDF - 14,94 Mb - 06/07/2026</span></a>
<a class="fr-link fr-link--download" href="/contenu/telechargement/1/2/file/Plan.odt">Télécharger Plan</a>
</div></div></body></html>"""


class Adresses(unittest.TestCase):
    def test_mois(self):
        hiver = dt.datetime(2027, 1, 3, 12, tzinfo=dt.timezone.utc)
        self.assertEqual(lecteurs.adresse_communiques(0)(hiver),
                         f"{BASE}/Actualites/Communique-de-presse/Annee-2027/Janvier-2027")
        self.assertEqual(lecteurs.adresse_communiques(-1)(hiver),
                         f"{BASE}/Actualites/Communique-de-presse/Annee-2026/Decembre-2026")
        aout = dt.datetime(2026, 8, 20, tzinfo=dt.timezone.utc)
        self.assertTrue(lecteurs.adresse_communiques(0)(aout).endswith("/Annee-2026/Aout-2026"))
        self.assertTrue(lecteurs.adresse_recueils(hiver).endswith("/Le-recueil-des-actes-administratifs/Annee-2027"))
        self.assertTrue(lecteurs.debut_d_annee(hiver))
        self.assertFalse(lecteurs.debut_d_annee(aout))


class Lecteurs(unittest.TestCase):
    def test_communiques(self):
        e = lecteurs.prefecture_communiques(COMMUNIQUES, f"{BASE}/Actualites/Communique-de-presse/Annee-2026/Decembre-2026")
        self.assertEqual([x["titre"] for x in e], ["Mesures de sécurité pour une journée", "Ceintures de protection"])
        self.assertEqual(e[0]["guid"], "prefecture-66-communique-mesures-de-securite")
        self.assertEqual(e[0]["extrait"], "Communiqué de presse de la préfecture des Pyrénées-Orientales, publié le 17/12/2026.")
        self.assertEqual(e[1]["extrait"], "Communiqué de presse de la préfecture des Pyrénées-Orientales.")

    def test_secheresse(self):
        e = lecteurs.prefecture_secheresse(SECHERESSE, f"{BASE}/secheresse")
        self.assertEqual(e[0]["titre"], "Sécheresse : point sur la situation et les restrictions d'eau, mis à jour le 07/12/2026")
        self.assertEqual(e[0]["guid"], "prefecture-66-secheresse-20261207")
        self.assertEqual(lecteurs.prefecture_secheresse("<html><body><h1>Autre</h1></body></html>", BASE), [])

    def test_recueils(self):
        e = lecteurs.prefecture_recueils(RECUEILS, f"{BASE}/Publications/Le-recueil-des-actes-administratifs/Annee-2026")
        self.assertEqual([x["titre"] for x in e], ["Actes administratifs · Recueil du 18 décembre 2026",
                                                   "Actes administratifs · Recueil 06 07 2026"])
        self.assertEqual(e[0]["guid"], "prefecture-66-recueil-51625")
        self.assertEqual(e[0]["lien"], f"{BASE}/contenu/telechargement/51625/390173/file/Recueil%20du%2018%20d%C3%A9cembre%202026.pdf")
        self.assertEqual(e[0]["extrait"], "Recueil des actes administratifs de la préfecture des Pyrénées-Orientales, "
                                          "publié le 18/12/2026 (14,72 Mb).")

    def test_recueils_les_plus_recents(self):
        liens = "".join(
            f'<a class="fr-link--download" href="/contenu/telechargement/{n}/1/file/R{n}.pdf">Recueil {n}'
            f'<span class="fr-link__detail">PDF - 1 Mb - {n % 28 + 1:02d}/{n % 12 + 1:02d}/2026</span></a>'
            for n in range(30))
        e = lecteurs.prefecture_recueils(f"<html><body>{liens}</body></html>", BASE)
        self.assertEqual(len(e), lecteurs.RECUEILS_GARDES)
        self.assertEqual(e[0]["titre"], "Actes administratifs · Recueil 23")  # 24/12/2026, le plus récent
        dates = [x["extrait"].split("publié le ")[1][:10] for x in e]
        cles = [d[6:] + d[3:5] + d[:2] for d in dates]
        self.assertEqual(cles, sorted(cles, reverse=True))


if __name__ == "__main__":
    unittest.main()
