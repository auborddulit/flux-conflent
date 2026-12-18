import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import lecteurs  # noqa: E402

URL_MARQUIXANES = "https://marquixanes.fr/comptes-rendus-du-conseil/"
URL_RIA = "https://riasirach.fr/bulletin/"

# Page « Comptes rendus du Conseil » de Marquixanes, réduite à la forme relevée le 18/12/2026 (textes inventés).
MARQUIXANES = r"""<html><body><nav><a href="/agenda/">Agenda</a></nav>
<article id="post-346" class="page"><div class="entry-content">
<h2>2026</h2>
<div class="dflip-books"><a class="_df_thumb" id="df_1593" href="#">Ouvrir le document</a>
<script>var option_df_1593 = {"outline":[],"source":"https:\/\/marquixanes.fr\/wp-content\/uploads\/2026\/02\/cr-17-janvier.pdf"};</script>
</div>
<h2>2025</h2>
<div class="dflip-books"><a class="_df_thumb" id="df_1568" href="#">compte rendu du conseil du 3 juin 2025</a>
<script>var option_df_1568 = {"source":"https:\/\/marquixanes.fr\/wp-content\/uploads\/2025\/07\/PV-n\u00b02-du-3-juin.pdf"};</script>
<a class="_df_thumb" id="df_1545" href="#">CR du 8 avril 2025</a>
<script>var option_df_1545 = {"source":"https:\/\/marquixanes.fr\/wp-content\/uploads\/2025\/05\/cr-8-avril.pdf"};</script>
</div></div></article></body></html>"""

# Page « Bulletin » de Ria-Sirach, réduite à la forme relevée le 18/12/2026 (textes inventés).
RIA = """<html><body><div class="elementor"><p>Bienvenue sur la page des bulletins.</p>
<ul class="elementor-icon-list-items">
<li class="elementor-icon-list-item"><a href="https://riasirach.fr/wp-content/uploads/2026/07/Bulletin-n°35.pdf">
<span class="elementor-icon-list-icon"></span><span class="elementor-icon-list-text">n°35 Juillet 2026</span></a></li>
<li class="elementor-icon-list-item"><a href="https://riasirach.fr/wp-content/uploads/2026/05/Bulletin-n°34.pdf">
<span class="elementor-icon-list-icon"></span><span class="elementor-icon-list-text">n°34 Décembre 2025</span></a></li>
<li class="elementor-icon-list-item"><a href="https://riasirach.fr/contact-et-acces/">
<span class="elementor-icon-list-text">Nous contacter</span></a></li>
</ul></div></body></html>"""


class Marquixanes(unittest.TestCase):
    def test_comptes_rendus(self):
        e = lecteurs.marquixanes_comptes_rendus(MARQUIXANES, URL_MARQUIXANES)
        self.assertEqual([x["titre"] for x in e], [
            "Conseil municipal 2026 · cr 17 janvier",
            "Compte rendu du conseil du 3 juin 2025",
            "CR du 8 avril 2025",
        ])
        self.assertEqual(e[1]["lien"], "https://marquixanes.fr/wp-content/uploads/2025/07/PV-n%C2%B02-du-3-juin.pdf")
        self.assertEqual(e[1]["pdfs"], [e[1]["lien"]])
        self.assertEqual(e[0]["extrait"], "")
        self.assertEqual(len({x["guid"] for x in e}), 3)

    def test_guid_stable(self):
        a = lecteurs.marquixanes_comptes_rendus(MARQUIXANES, URL_MARQUIXANES)
        b = lecteurs.marquixanes_comptes_rendus(MARQUIXANES.replace("CR du 8 avril 2025", "CR du 8 avril"),
                                                URL_MARQUIXANES)
        self.assertEqual([x["guid"] for x in a], [x["guid"] for x in b])

    def test_page_changee(self):
        self.assertEqual(lecteurs.marquixanes_comptes_rendus("<html><body><p>Maintenance</p></body></html>",
                                                             URL_MARQUIXANES), [])


class RiaSirach(unittest.TestCase):
    def test_bulletins(self):
        e = lecteurs.ria_sirach_bulletins(RIA, URL_RIA)
        self.assertEqual([x["titre"] for x in e],
                         ["Bulletin municipal n°35 Juillet 2026", "Bulletin municipal n°34 Décembre 2025"])
        self.assertEqual(e[0]["lien"], "https://riasirach.fr/wp-content/uploads/2026/07/Bulletin-n%C2%B035.pdf")
        self.assertEqual(e[0]["pdfs"], [e[0]["lien"]])

    def test_guid_garde_meme_si_le_pdf_est_redepose(self):
        avant = lecteurs.ria_sirach_bulletins(RIA, URL_RIA)
        apres = lecteurs.ria_sirach_bulletins(RIA.replace("2026/05/Bulletin-n°34", "2027/01/Bulletin-n°34"), URL_RIA)
        self.assertEqual(avant[1]["guid"], apres[1]["guid"])
        self.assertNotEqual(avant[1]["lien"], apres[1]["lien"])

    def test_page_changee(self):
        self.assertEqual(lecteurs.ria_sirach_bulletins("<html><body></body></html>", URL_RIA), [])


if __name__ == "__main__":
    unittest.main()
