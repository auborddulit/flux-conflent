"""Agendas du Parc naturel régional des Pyrénées catalanes et de l'office de tourisme Conflent Canigó : pages
réduites à la forme relevée le 18/12/2026, textes inventés."""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import fabrique  # noqa: E402
import lecteurs  # noqa: E402

PNR = "https://www.parc-pyrenees-catalanes.fr/decouvrir/pratique/agenda"
PNR_PAGE = """<html><body><form><ul><li class="sf-field-post-meta-event_date"></li></ul></form>
<div id="post-101" class="blogpost-entry row post-101 event type-event status-publish">
 <div class="img-col"><a href="https://www.parc-pyrenees-catalanes.fr/agenda/balade-des-etoiles"><img src="x.jpg"></a></div>
 <div class="content-col"><h2 class="entry-title"><a href="https://www.parc-pyrenees-catalanes.fr/agenda/balade-des-etoiles">Balade des étoiles</a></h2>
 <div class="entry-meta"><time class="updated" datetime="2026-12-15T15:00:17+01:00">Du 15/12/2026 au 15/01/2027</time>
 <span class="category"> - <a href="/categorie-agenda/biodiversite">Biodiversité</a> - <a href="/categorie-agenda/grand-public">Grand Public</a></span></div>
 <div class="entry-content"><p>Une sortie inventée pour l'essai, au clair de lune.</p></div></div></div>
<div id="post-102" class="post-102 event type-event">
 <h2 class="entry-title"><a href="/agenda/atelier-pain">Atelier pain</a></h2>
 <div class="entry-meta"><time class="updated">Le 20/12/2026</time></div>
 <div class="entry-content"><p>Un atelier inventé.</p></div></div>
<aside id="post-9" class="post-news"><h5 class="entry-title"><a href="/actu">Une actualité</a></h5></aside>
</body></html>"""

CANIGO = lecteurs.TOURISME_CANIGO


def carte(slug, titre, lieu, jour, classe="date-unique", balise="dtstart"):
    return f"""<a class="card card-sit card-agenda" href="https://www.tourisme-canigo.com/agenda/{slug}/">
<div class="card__caption"><div class="date-event"><div class="{classe}"><time class="date-js {balise}" datetime="{jour}">
<span class="day">{jour[-2:]}</span></time></div></div><span class="title-card h5">{titre}</span>
<div class="card__meta-bottom"><span class="location">{lieu}</span></div></div></a>"""


CANIGO_PAGE = f"""<html><body>
<div class="splide"><li class="splide__slide">{carte("expo-du-moment-fmalar066v52aaaa", "EXPO DU MOMENT", "PRADES",
                                                     "2026-12-30", "en-cours", "dtend")}</li></div>
<div class="listing --agenda"><div class="wrapper js-listing-card-container">
<div class="container-day-date"><time class="day-date h4">vendredi 18 décembre</time>
{carte("expo-du-moment-fmalar066v52aaaa", "EXPO DU MOMENT", "PRADES", "2026-12-18")}
{carte("concert-invente-fmalar066v52bbbb", "CONCERT INVENTÉ", "VINCA", "2026-12-18")}</div>
<div class="container-day-date"><time class="day-date h4">samedi 19 décembre</time>
{carte("expo-du-moment-fmalar066v52aaaa", "EXPO DU MOMENT", "PRADES", "2026-12-19")}
{carte("marche-invente-fmalar066v52cccc", "MARCHÉ INVENTÉ", "LOS MASOS", "2026-12-19")}</div>
</div></div></body></html>"""


class Parc(unittest.TestCase):
    def test_agenda(self):
        e = lecteurs.pnr_agenda(PNR_PAGE, PNR)
        self.assertEqual([x["titre"] for x in e], ["Balade des étoiles", "Atelier pain"])
        self.assertEqual(e[0]["guid"], "parc-pyrenees-catalanes-agenda-101")
        self.assertEqual(e[0]["extrait"], "Une sortie inventée pour l'essai, au clair de lune.")
        self.assertEqual(e[0]["date_evenement"], dt.date(2026, 12, 15))
        self.assertEqual(e[0]["date_fin"], dt.date(2027, 1, 15))
        self.assertEqual(e[0]["categorie"], "Agenda · Biodiversité, Grand Public")
        self.assertEqual(e[1]["lien"], "https://www.parc-pyrenees-catalanes.fr/agenda/atelier-pain")
        self.assertEqual(e[1]["date_evenement"], dt.date(2026, 12, 20))
        self.assertEqual(e[1]["extrait"], "Un atelier inventé.")
        self.assertIsNone(e[1]["date_fin"])

    def test_agenda_vide_ou_change(self):
        self.assertEqual(lecteurs.pnr_agenda('<li class="sf-field-post-meta-event_date"></li>', PNR), [])
        with self.assertRaises(ValueError):
            lecteurs.pnr_agenda("<html><body><p>Autre chose</p></body></html>", PNR)


class OfficeDeTourisme(unittest.TestCase):
    def test_adresses(self):
        self.assertEqual(lecteurs.adresse_agenda_canigo(1), "https://www.tourisme-canigo.com/esprit-festif/tout-lagenda/")
        self.assertEqual(lecteurs.adresse_agenda_canigo(3),
                         "https://www.tourisme-canigo.com/esprit-festif/tout-lagenda/page/3/")

    def test_agenda(self):
        e = lecteurs.tourisme_canigo_agenda(CANIGO_PAGE, CANIGO)
        self.assertEqual([x["titre"] for x in e], ["EXPO DU MOMENT · PRADES", "CONCERT INVENTÉ · VINCA",
                                                   "MARCHÉ INVENTÉ · LOS MASOS"])
        self.assertEqual(e[0]["guid"], "tourisme-conflent-canigo-fmalar066v52aaaa")
        self.assertEqual(e[0]["date_evenement"], dt.date(2026, 12, 18))  # son premier jour dans la liste
        self.assertEqual(e[2]["lien"], "https://www.tourisme-canigo.com/agenda/marche-invente-fmalar066v52cccc/")
        self.assertEqual(e[1]["extrait"], "")
        self.assertEqual(e[1]["lieu"], "VINCA")

    def test_forme_changee(self):
        with self.assertRaises(ValueError):
            lecteurs.tourisme_canigo_agenda("<html><body><p>Autre chose</p></body></html>", CANIGO)
        self.assertEqual(lecteurs.tourisme_canigo_agenda('<div class="listing --agenda"></div>', CANIGO), [])

    def test_source(self):
        source = next(s for s in fabrique.SOURCES if s["id"] == "tourisme-conflent-canigo-agenda")
        self.assertTrue(source["sans_extrait"])
        self.assertEqual(len(source["pages"]), 4)
        self.assertFalse(source["pages"][0][3]["absent_normal"])
        self.assertTrue(source["pages"][3][3]["absent_normal"])

    def test_premier_jour_garde_entre_pages(self):
        jour_un = {"guid": "g", "titre": "A", "lien": "l", "extrait": "", "pdfs": [], "categorie": "Agenda",
                   "date_evenement": dt.date(2026, 12, 18)}
        jour_deux = dict(jour_un, date_evenement=dt.date(2026, 12, 21))
        source = {"id": "essai", "nom": "Essai", "site": "s", "description": "d", "sans_extrait": True,
                  "pages": [("p1", "https://exemple.invalid/1", lambda h, u: [jour_un]),
                            ("p2", "https://exemple.invalid/2", lambda h, u: [jour_deux])]}
        anciens = fabrique.lire, fabrique.autorise, fabrique.precedent
        fabrique.lire = lambda url, entetes=None: ""
        fabrique.autorise = lambda url: True
        fabrique.precedent = lambda i: (None, {}, [])
        try:
            texte, problemes, _ = fabrique.fabriquer(source, dt.datetime(2026, 12, 18, tzinfo=dt.timezone.utc))
        finally:
            fabrique.lire, fabrique.autorise, fabrique.precedent = anciens
        self.assertEqual(problemes, [])
        self.assertIn("Le 18/12/2026.", texte)
        self.assertNotIn("21/12/2026", texte)


if __name__ == "__main__":
    unittest.main()
