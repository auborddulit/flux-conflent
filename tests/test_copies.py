import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import fabrique  # noqa: E402
import lecteurs  # noqa: E402
import tableau  # noqa: E402

MAINTENANT = dt.datetime(2026, 12, 22, 12, 0, tzinfo=dt.timezone.utc)
EV, DC = "{http://purl.org/rss/1.0/modules/event/}", "{http://purl.org/dc/elements/1.1/}"
MEDIA = "{http://search.yahoo.com/mrss/}"

# Flux réduits à la forme relevée le 22/12/2026 (textes inventés)
WORDPRESS = """<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"
 xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/">
<channel><title>Village</title><link>https://exemple.invalid</link>
<item><title>Fête de l&#8217;été</title><link>https://exemple.invalid/fete/?utm_source=rss</link>
<dc:creator><![CDATA[Camille Inventée]]></dc:creator><pubDate>Mon, 21 Dec 2026 10:39:23 +0000</pubDate>
<category><![CDATA[Non classé]]></category><category><![CDATA[fête]]></category>
<guid isPermaLink="false">https://exemple.invalid/?p=1</guid>
<description><![CDATA[<p>Rendez-vous sur la place [&#8230;]</p>
<p>L’article <a href="https://exemple.invalid/fete/">Fête de l&rsquo;été</a> est apparu en premier sur <a href="https://exemple.invalid">Village</a>.</p>]]></description>
<content:encoded><![CDATA[<p>Rendez-vous sur la place, TEXTE ENTIER.</p><img src="https://exemple.invalid/photo.jpg">
<a href="/uploads/programme.pdf">Programme</a>]]></content:encoded></item>
<item><title></title><link>https://exemple.invalid/2/</link><pubDate>Tue, 10 Mar 2026 09:44:46 +0000</pubDate>
<category><![CDATA[Non classé]]></category><guid isPermaLink="false">https://exemple.invalid/?p=2</guid>
<description><![CDATA[<p>Travaux de la fibre &#8211; &#8211; &#8211; &#8211; Circulation coupée mardi.</p>
<p>The post <a href="https://exemple.invalid/2/"></a> first appeared on <a href="https://exemple.invalid">Village</a>.</p>]]></description></item>
<item><title>16 janvier – L’auteur</title><link>https://exemple.invalid/3/</link><pubDate>Mon, 09 Mar 2026 09:44:46 +0000</pubDate>
<guid isPermaLink="false">https://exemple.invalid/?p=3</guid>
<description><![CDATA[<p>16 janvier - L'auteur</p>]]></description></item>
</channel></rss>"""

WIX = """<?xml version="1.0" encoding="UTF-8"?><rss xmlns:dc="http://purl.org/dc/elements/1.1/" version="2.0"><channel>
<title><![CDATA[Blog]]></title><item><title><![CDATA[ /   ’   - ]]></title><description><![CDATA[La cour va être rénovée.]]></description>
<link>https://exemple.invalid/single-post/_____</link><guid isPermaLink="false">69d8bffc</guid>
<pubDate>Fri, 10 Apr 2026 22:50:53 GMT</pubDate><enclosure url="https://exemple.invalid/file.png" length="0" type="image/png"/>
<dc:creator>Camille Inventée</dc:creator></item></channel></rss>"""

BLOGGER = """<?xml version='1.0' encoding='UTF-8'?><feed xmlns='http://www.w3.org/2005/Atom'><id>tag:exemple,1999:blog-1</id>
<link rel='alternate' type='text/html' href='https://exemple.invalid/'/>
<author><name>Camille Inventée</name><email>noreply@exemple.invalid</email></author>
<entry><id>tag:exemple,1999:blog-1.post-8</id><published>2026-06-30T07:27:42.050-07:00</published>
<updated>2026-07-02T07:27:42.051-07:00</updated><title type='text'>Lettre de juin</title>
<content type='html'>&lt;h3&gt;&lt;!--[if gte mso 9]&gt;&lt;xml&gt;Normal 0&lt;/xml&gt;&lt;![endif]--&gt;Retour sur le conseil&lt;/h3&gt;&lt;p&gt;%s&lt;/p&gt;&lt;p&gt;FIN DU TEXTE&lt;/p&gt;</content>
<link rel='replies' type='application/atom+xml' href='https://exemple.invalid/commentaires'/>
<link rel='alternate' type='text/html' href='https://exemple.invalid/2026/06/lettre.html' title='Lettre de juin'/>
<author><name>Camille Inventée</name></author></entry></feed>""" % ("mot " * 100)

MEABILIS = """<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:mb="http://www.meabilis.fr/ns/1.0"><channel>
<item><title>Les 40 ans</title><description><![CDATA[<p>Deux jours de fête.</p>]]></description>
<guid isPermaLink="true">https://exemple.invalid/40-ans.html</guid><link>https://exemple.invalid/40-ans.html</link>
<pubDate>Wed, 18 Nov 2026 09:48:09 +0100</pubDate>
<mb:eventDateRange><mb:from>%s</mb:from><mb:to>%s</mb:to></mb:eventDateRange>
<mb:specifyHours>%s</mb:specifyHours><mb:location>Nohedes</mb:location></item></channel></rss>"""


def copie(identifiant):
    return next(s for s in fabrique.COPIES if s["id"] == identifiant)


def publier(identifiant, texte, precedent=None):
    """Fabrique la copie à partir d'un flux d'origine donné (texte, ou erreur à lever)."""
    def lire(url, entetes=None):
        if url.startswith(fabrique.ADRESSE_PUBLIQUE):
            if precedent is None:
                raise urllib.error.URLError("absent")
            return precedent
        if isinstance(texte, Exception):
            raise texte
        return texte

    with mock.patch.object(fabrique, "lire", lire), mock.patch.object(fabrique, "autorise", lambda url: True), \
            contextlib.redirect_stdout(io.StringIO()):
        return fabrique.fabriquer(copie(identifiant), MAINTENANT)


def items(texte):
    return list(ET.fromstring(texte).iter("item"))


def categories(item):
    return [(c.get("domain"), c.text) for c in item.findall("category")]


class Copies(unittest.TestCase):
    """Copies réduites des vrais flux (demande D de Mairie Poppins, § 9.6)."""

    def test_wordpress(self):
        texte, problemes, pages = publier("catllar-copie", WORDPRESS)
        self.assertEqual((problemes, pages[0]["etat"]), ([], "ok"))
        fete = items(texte)[0]
        self.assertEqual(fete.findtext("title"), "Fête de l’été")
        self.assertEqual(fete.findtext("link"), "https://exemple.invalid/fete/?utm_source=rss")
        self.assertEqual(fete.findtext("guid"), "https://exemple.invalid/?p=1")
        self.assertEqual(fete.findtext("pubDate"), "Mon, 21 Dec 2026 10:39:23 +0000")
        self.assertEqual(fete.findtext("description"), "Rendez-vous sur la place…")
        self.assertEqual(categories(fete), [(None, "Non classé"), (None, "fête"), ("rubrique", "annonces"),
                                            ("commune", "66045")])
        self.assertEqual([m.attrib for m in fete.iter(f"{MEDIA}content")], [
            {"url": "https://catllar.fr/uploads/programme.pdf", "type": "application/pdf", "medium": "document"}])

    def test_pubdate_d_origine_meme_si_deja_publiee(self):
        ancien = publier("catllar-copie", WORDPRESS)[0].replace("Mon, 21 Dec 2026 10:39:23 +0000",
                                                                "Tue, 01 Dec 2026 08:00:00 +0000")
        texte = publier("catllar-copie", WORDPRESS, ancien)[0]
        self.assertEqual(items(texte)[0].findtext("pubDate"), "Mon, 21 Dec 2026 10:39:23 +0000")

    def test_atom_de_blogger(self):
        lettre, = items(publier("vernet-les-bains-copie", BLOGGER)[0])
        self.assertEqual(lettre.findtext("title"), "Lettre de juin")
        self.assertEqual(lettre.findtext("link"), "https://exemple.invalid/2026/06/lettre.html")
        self.assertEqual(lettre.findtext("guid"), "tag:exemple,1999:blog-1.post-8")
        self.assertEqual(lettre.findtext("pubDate"), "Tue, 30 Jun 2026 07:27:42 -0700")  # « published », pas « updated »
        self.assertEqual(categories(lettre), [("rubrique", "annonces"), ("commune", "66222")])  # pas de balise vide
        extrait = lettre.findtext("description")
        self.assertTrue(extrait.startswith("Retour sur le conseil mot mot"), extrait)
        self.assertLessEqual(len(extrait), lecteurs.LONGUEUR_EXTRAIT + 1)

    def test_sans_extrait(self):
        for ident in (s["id"] for s in fabrique.COPIES if s["sans_extrait"]):
            for flux in (WORDPRESS, WIX, BLOGGER):
                texte = publier(ident, flux)[0]
                for item in items(texte):
                    self.assertIsNone(item.find("description"), ident)
                for reste in ("Rendez-vous", "Travaux", "rénovée", "Retour"):  # ni dans un titre de remplacement
                    self.assertNotIn(reste, texte)

    def test_ni_texte_entier_ni_image_ni_auteur(self):
        for flux in (WORDPRESS, WIX, BLOGGER):
            for s in fabrique.COPIES:
                texte = publier(s["id"], flux)[0]
                for interdit in ("encoded", "creator", "author", "enclosure", "<img", ".jpg", ".png", "Camille",
                                 "noreply", "TEXTE ENTIER", "FIN DU TEXTE", "apparu", "appeared", "Normal 0"):
                    self.assertNotIn(interdit, texte, s["id"])

    def test_entree_retiree(self):
        ancien = publier("catllar-copie", WORDPRESS)[0]
        self.assertIn("?p=2", ancien)
        debut, fin = WORDPRESS.index("<item><title></title>"), WORDPRESS.index("<item><title>16 janvier")
        texte = publier("catllar-copie", WORDPRESS[:debut] + WORDPRESS[fin:], ancien)[0]
        self.assertNotIn("?p=2", texte)
        self.assertIn("?p=1", texte)

    def test_sans_titre(self):
        """Choix de la personne le 22/12/2026 : le début du texte ; la date quand le texte ne peut pas être repris."""
        travaux = items(publier("catllar-copie", WORDPRESS)[0])[1]
        self.assertEqual(travaux.findtext("title"), "Travaux de la fibre")
        self.assertEqual(travaux.findtext("description"), "Travaux de la fibre – Circulation coupée mardi.")
        cc, = items(publier("cc-conflent-canigo-copie", WIX)[0])
        self.assertEqual(cc.findtext("title"), "Publication du 11/04/2026")  # 22 h 50 GMT : le lendemain ici

    def test_extrait_qui_repete_le_titre(self):
        self.assertIsNone(items(publier("vinca-copie", WORDPRESS)[0])[2].find("description"))

    def test_evenement_de_nohedes(self):
        """Dates données à part par le site : dans l'agenda (choix de la personne le 22/12/2026)."""
        for de, a, heures, debut, fin, tete in [
            ("2026-12-04 18:30:00", "2026-12-05 22:00:00", 1, "2026-12-04T18:30:00+01:00", "2026-12-05",
             "Du 04/12/2026 au 05/12/2026. "),
            ("2026-07-04 10:00:00", "2026-07-04 17:00:00", 1, "2026-07-04T10:00:00+02:00", "2026-07-04T17:00:00+02:00",
             "Le 04/07/2026. "),
            ("2026-12-04 00:00:00", "2026-12-04 23:59:00", 0, "2026-12-04", None, "Le 04/12/2026. "),
        ]:
            with self.subTest(de):
                texte, _, pages = publier("nohedes-copie", MEABILIS % (de, a, heures))
                item, = items(texte)
                self.assertEqual(categories(item), [("rubrique", "agenda"), ("commune", "66122")])
                self.assertEqual((item.findtext(f"{EV}startdate"), item.findtext(f"{EV}enddate")), (debut, fin))
                self.assertEqual(item.findtext(f"{EV}location"), "Nohèdes")
                self.assertEqual(item.findtext("description"), tete + "Deux jours de fête.")
                # le tableau de bord sait afficher un événement qui a une heure
                etat = tableau.etat_suivant({}, pages, MAINTENANT)
                self.assertIn(de[8:10] + "/" + de[5:7], tableau.page_detail(etat["pages"][0], MAINTENANT))

    def test_nohedes_sans_date_sure(self):
        for de, a in (("", ""), ("2026-12-04 18:30:00", ""), ("2026-12-05 10:00:00", "2026-12-04 10:00:00")):
            item, = items(publier("nohedes-copie", MEABILIS % (de, a, 1))[0])
            self.assertEqual(categories(item)[0], ("rubrique", "annonces"))
            self.assertIsNone(item.find(f"{EV}startdate"))

    def test_agenda_sans_date_d_evenement(self):
        """La date de publication n'est jamais prise pour celle de l'événement."""
        for ident in ("departement-66-agenda-copie", "ria-sirach-agenda-copie"):
            item = items(publier(ident, WORDPRESS)[0])[0]
            self.assertIn(("rubrique", "agenda"), categories(item))
            self.assertIsNone(item.find(f"{EV}startdate"))

    def test_rangement(self):
        def e(titre, *cats):
            return {"titre": titre, "categories": list(cats), "date_evenement": None}
        table = [
            ("fontpedrouse-copie", e("Compte rendu du Conseil Municipal séance du 31 janvier 2026", "CM 2026"), ("documents", "conseil")),
            ("fontpedrouse-copie", e("Séance de mars", "CM 2026"), ("documents", "conseil")),
            ("fontpedrouse-copie", e("Arrêté permanent n°13/2025", "Arrêtés PERMANENTS"), ("documents", "arretes")),
            ("fontpedrouse-copie", e("L'épicerie", "Commerce"), ("annonces", None)),
            ("villefranche-de-conflent-copie", e("Loto des géants", "Non classé"), ("annonces", None)),
            ("villefranche-de-conflent-copie", e("Loto des géants", "Non classé", "Évènements"), ("agenda", None)),
            ("vinca-copie", e("Relevé des délibérations", "Actualités", "Évènements"), ("annonces", None)),
            ("ria-sirach-agenda-copie", e("Conseil municipal du 3 mars"), ("agenda", "conseil")),
        ]
        for ident, entree, attendu in table:
            with self.subTest(entree["titre"], ident=ident):
                self.assertEqual(fabrique.ranger(copie(ident), entree), attendu)

    def test_date_d_un_compte_rendu(self):
        flux = WORDPRESS.replace("Fête de l&#8217;été", "Compte rendu du Conseil Municipal séance du 31 janvier 2026")
        self.assertEqual(items(publier("fontpedrouse-copie", flux)[0])[0].findtext(f"{DC}date"), "2026-01-31")

    def test_flux_vide_pas_une_panne(self):
        vide = '<?xml version="1.0"?><rss version="2.0"><channel><title>Agenda</title></channel></rss>'
        texte, problemes, pages = publier("ria-sirach-agenda-copie", vide)
        self.assertEqual((problemes, pages[0]["etat"], items(texte)), ([], "rien", []))

    def test_panne_garde_la_copie_precedente(self):
        ancien = publier("catllar-copie", WORDPRESS)[0]
        for panne, etat in ((urllib.error.URLError("délai dépassé"), "injoignable"), ("<html><p>Oups</p></html>", "vide"),
                            (WORDPRESS[:900], "vide"), ("", "vide")):
            with self.subTest(str(panne)[:20]):
                texte, problemes, pages = publier("catllar-copie", panne, ancien)
                self.assertEqual((texte, len(problemes), pages[0]["etat"]), (ancien, 1, etat))

    def test_lien_inutilisable(self):
        for lien in ("javascript:alert(1)", ""):
            texte = publier("catllar-copie", WORDPRESS.replace("https://exemple.invalid/3/", lien))[0]
            self.assertEqual(len(items(texte)), 2)

    def test_fabrication_entiere(self):
        """main écrit les 13 copies, le catalogue qui les annonce, et les met à part dans la page des flux."""
        with tempfile.TemporaryDirectory() as dossier, mock.patch.object(fabrique, "SOURCES", []), \
                mock.patch.object(fabrique, "autorise", lambda url: True), \
                mock.patch.object(fabrique, "lire", side_effect=lambda url, entetes=None: WORDPRESS), \
                mock.patch.object(sys, "argv", ["fabrique.py", "--sortie", dossier]), \
                mock.patch.dict(os.environ, {"GITHUB_OUTPUT": ""}), \
                contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
            fabrique.main()
            ecrites = {p.name for p in Path(dossier).glob("*-copie.xml")}
            self.assertEqual(len(ecrites), 13)
            annoncees = {f["copie"].rsplit("/", 1)[1] for s in json.loads((Path(dossier) / "catalogue.json").read_text("utf-8"))["sources"]
                         for f in s["flux"] if "copie" in f}
            self.assertEqual(annoncees, ecrites)
            apres = (Path(dossier) / "index.html").read_text("utf-8").split("<h2>Copies de vrais flux</h2>")[1]
            self.assertIn('href="catllar-copie.xml"', apres)


if __name__ == "__main__":
    unittest.main()
