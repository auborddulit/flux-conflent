"""Délibérations de la CC Conflent Canigó : page réduite à la forme relevée le 18/12/2026, textes inventés."""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import lecteurs  # noqa: E402

URL = "https://www.conflentcanigo.fr/institution/d%C3%A9liberations"
F = "https://www.conflentcanigo.fr/_files/ugd/"


def ligne(texte, pdf=None):
    if pdf:
        return (f'<p class="font_7 wixui-rich-text__text"><a class="wixui-rich-text__text" href="{F}{pdf}.pdf">'
                f'<span class="wixui-rich-text__text">{texte}</span></a></p>')
    return f'<p class="font_7 wixui-rich-text__text"><span>{texte}</span></p>'


PAGE = "<html><body><div data-testid='richTextElement'>" + "".join([
    ligne("2026"), ligne("Liste des délibérations examinées par le Conseil"),
    ligne("19.11.2026", "aa_0001"), ligne("24.09.2026"),
    ligne("\u200b"),
    ligne("CONSEIL DU 10 DECEMBRE 2026"),
    ligne("Adoption du PV de la séance précédente"),
    ligne("343-26 Budget inventé de la restauration scolaire", "aa_0343"),
    ligne("375-26 Modification inventée du plan local d’urbanisme valant", "aa_0375"),
    ligne("Schéma de cohérence territoriale", "aa_0375"),
    ligne("CONSEIL DU 19 NOVEMBRE 2026"),
    ligne("3 34-26 Motion inventée", "aa_0334"),
    ligne("326-26 Convention avec le Lycée Charles Renouvier", "aa_0326"),
    ligne("CONSEIL DU 24 SEPTEMBRE 2026"),
    ligne("277-26 Protocole transactionnel entre Madame Alice EXEMPLE et la Communauté de communes", "aa_0277"),
    ligne("276-26 Achat de parcelles – Projet de Paul Exemple", "aa_0276"),
    ligne("CONSEIL DU 1er AOUT 2026"),
    ligne("240-26 Nettoyage de parcelles – Commune inventée (Jean Exemple)", "aa_0240"),
    ligne("241-26 Convention inventée", "aa_0241"),
    ligne("19-23 Servitude inventée CCCC/MR EXEMPLE", "aa_0019"),
    ligne("20-23 Poste inventé pour la médiathèque", "aa_0020"),
]) + "</div></body></html>"


class Deliberations(unittest.TestCase):
    def setUp(self):
        self.e = lecteurs.cc_conflent_canigo_deliberations(PAGE, URL)

    def test_titres(self):
        self.assertEqual([x["titre"] for x in self.e], [
            "Liste des délibérations examinées par le conseil du 19/11/2026",
            "343-26 Budget inventé de la restauration scolaire",
            "375-26 Modification inventée du plan local d’urbanisme valant Schéma de cohérence territoriale",
            "3 34-26 Motion inventée",
            "326-26 Convention avec le Lycée Charles Renouvier",
            "Délibération 277-26",
            "Délibération 276-26",
            "Délibération 240-26",
            "241-26 Convention inventée",
            "Délibération 19-23",
            "20-23 Poste inventé pour la médiathèque",
        ])

    def test_dates_et_liens(self):
        self.assertEqual(self.e[0]["date_evenement"], dt.date(2026, 11, 19))
        self.assertEqual(self.e[1]["date_evenement"], dt.date(2026, 12, 10))
        self.assertEqual(self.e[3]["date_evenement"], dt.date(2026, 11, 19))
        self.assertEqual(self.e[8]["date_evenement"], dt.date(2026, 8, 1))
        self.assertEqual(self.e[1]["lien"], f"{F}aa_0343.pdf")
        self.assertEqual(self.e[1]["pdfs"], [f"{F}aa_0343.pdf"])
        self.assertEqual(self.e[1]["extrait"], "")

    def test_guid(self):
        self.assertEqual(self.e[0]["guid"], "cc-conflent-canigo-liste-deliberations-20261119")
        self.assertEqual(self.e[1]["guid"], "cc-conflent-canigo-deliberation-343-26")
        self.assertEqual(self.e[3]["guid"], "cc-conflent-canigo-deliberation-334-26")

    def test_forme_changee(self):
        with self.assertRaises(ValueError):
            lecteurs.cc_conflent_canigo_deliberations(ligne("343-26 Sans séance", "aa_0343"), URL)
        self.assertEqual(lecteurs.cc_conflent_canigo_deliberations("<p>Rien</p>", URL), [])


if __name__ == "__main__":
    unittest.main()
