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


# Pages de Fuilla (Squarespace), réduites à la forme relevée le 18/12/2026 (textes inventés).
FUILLA_PV = """<html><body><header><a href="/s/menu.pdf">Menu</a></header><main id="page">
<h3>Acte mis en ligne dans la semaine suivant la séance</h3>
<h4>Procès Verbaux 2026</h4><ul><li><p><a href="/s/PV-03112026.pdf">3 novembre</a></p></li>
<li><p><a href="/s/PV-29092026.pdf">29 septembre</a></p></li></ul>
<h4>Procès Verbaux 2025</h4><ul><li><p><a href="/s/PV-15122025.pdf">15 décembre 2025</a></p></li></ul>
</main><footer><a href="/mentions-legales">Mentions Légales</a></footer></body></html>"""
FUILLA_INFOS = """<html><body><main id="page"><h2>"Fuilla infos", le bulletin municipal !</h2>
<a class="sqs-block-button-element" href="/s/BULLETIN-FUILLA_JUILLET_2026.pdf">Fuilla infos n°68 juillet 2026</a>
<a href="/s/Info-Fuilla-N66.pdf">n°66 Cliquez ici</a>
<a href="/s/Info-Fuilla-N65.pdf">n°65 Cliquez-ici</a>
<a href="https://app.example.org/autre">Une autre application</a></main></body></html>"""

# Page « Actus » de Joch (WordPress, OceanWP), réduite à la forme relevée le 18/12/2026 (textes inventés).
JOCH_ACTUS = """<html><body><main id="main">
<article class="blog-entry post"><div class="blog-entry-content">
<header class="blog-entry-header"><h2 class="blog-entry-title entry-title"><a href="https://www.joch.fr/2026-2/">2026</a></h2></header>
<div class="blog-entry-summary">
<h3>CONCERT DE NOËL À LA SALLE DES FÊTES.</h3><p>Samedi soir, une chorale a chanté.</p><p>Merci à tous.</p>
<figure><img src="x.jpg"></figure>
<h3>CALENDRIER DES COLLECTES 2027.</h3><p>Voici le calendrier des collectes.</p>
<div class="wp-block-file"><a href="https://www.joch.fr/wp-content/uploads/2026/12/DOC141226.pdf">DOC141226</a>
<a class="wp-block-file__button" href="https://www.joch.fr/wp-content/uploads/2026/12/DOC141226.pdf">Télécharger</a></div>
<h2>Conseil municipal</h2><p>Le conseil se réunira le 15 décembre.</p>
<h3>Conseil municipal</h3><p>Le conseil se réunira le 10 novembre.</p>
</div></div></article>
<article class="blog-entry post"><div class="blog-entry-content">
<header class="blog-entry-header"><h2 class="blog-entry-title entry-title"><a href="https://www.joch.fr/2025/">2025</a></h2></header>
<div class="blog-entry-summary"><h3>Bonne année</h3><p>Meilleurs vœux.</p></div></div></article>
</main></body></html>"""

JOCH_DELIBERATIONS = """<html><body><nav><a href="/x.pdf">x</a></nav><article class="single-page-article"><div class="entry">
<p>Vous pouvez télécharger les délibérations.</p><h3>Année 2026</h3><ul>
<li><a href="https://www.joch.fr/wp-content/uploads/2026/02/CR-17-FEVRIER-2026.pdf">17 février 2026</a></li>
<li><a href="https://www.joch.fr/wp-content/uploads/2026/03/SUITE.pdf">10 mars 2026 ( suite)</a></li>
</ul></div></article></body></html>"""

# Accueil de Corneilla-de-Conflent, bloc « A la une », réduit à la forme relevée le 18/12/2026 (textes inventés).
CORNEILLA = """<html><body><div class="owl-carousel">
<article id="event_article_813" class="act-post"><div class="row"><div class="col-md-4">
<a href="https://corneilladeconflent.fr/evenement/le-tri-des-emballages/"><img src="a.gif"></a></div>
<div class="col-md-8"><h2 class="entry-title title1"><a href="https://corneilladeconflent.fr/evenement/le-tri-des-emballages/">Le tri des emballages</a></h2>
<h4 class="entry-title title2"><a href="https://corneilladeconflent.fr/evenement/le-tri-des-emballages/">Le tri des emballages</a></h4>
<p class="ecs-excerpt">Un texte qu'on ne reprend pas.</p></div></div></article>
<article id="event_article_815" class="act-post"><h2 class="entry-title"><a href="https://corneilladeconflent.fr/evenement/marche-de-noel/">Marché de Noël</a></h2></article>
</div></body></html>"""

CODALET = """<html><body><aside><p>Codalet Infos :</p></aside><aside><p>
<a href="https://codalet.fr/wp-content/uploads/2026/01/Codalet-Infos-N%C2%B062.pdf">https://codalet.fr/wp-content/uploads/2026/01/Codalet-Infos-N%C2%B062.pdf</a></p></aside>
<aside><figure><a href="https://codalet.fr/wp-content/uploads/2026/01/Codalet-Infos-N%C2%B062.pdf"><img src="c.jpg"></a></figure></aside>
<a href="https://codalet.fr/wp-content/uploads/2023/05/ARRETE.MAIRE_.EAU_.pdf">ARRETE</a></body></html>"""


class Fuilla(unittest.TestCase):
    def test_proces_verbaux_avec_l_annee(self):
        lire = lecteurs.liste_pdf("fuilla", "Procès-verbaux", titre=lecteurs.fuilla_proces_verbal)
        e = lire(FUILLA_PV, "https://www.fuilla.fr/proces-verbaux")
        self.assertEqual([x["titre"] for x in e], [
            "Procès-verbal du conseil municipal du 3 novembre 2026",
            "Procès-verbal du conseil municipal du 29 septembre 2026",
            "Procès-verbal du conseil municipal du 15 décembre 2025",
        ])
        self.assertEqual(e[0]["lien"], "https://www.fuilla.fr/s/PV-03112026.pdf")

    def test_bulletin(self):
        lire = lecteurs.liste_pdf("fuilla", "Fuilla infos", titre=lecteurs.fuilla_bulletin)
        e = lire(FUILLA_INFOS, "https://www.fuilla.fr/fuilla-infos")
        self.assertEqual([x["titre"] for x in e],
                         ["Fuilla infos n°68 juillet 2026", "Fuilla infos n°66", "Fuilla infos n°65"])

    def test_page_changee(self):
        lire = lecteurs.liste_pdf("fuilla", "Délibérations")
        self.assertEqual(lire("<html><body><p>Maintenance</p></body></html>", "https://www.fuilla.fr/deliberations"), [])


class Joch(unittest.TestCase):
    def test_une_entree_par_nouvelle(self):
        e = lecteurs.joch_actus(JOCH_ACTUS, "https://www.joch.fr/elementor-2765/")
        self.assertEqual([x["titre"] for x in e], ["CONCERT DE NOËL À LA SALLE DES FÊTES", "CALENDRIER DES COLLECTES 2027",
                                                   "Conseil municipal", "Conseil municipal", "Bonne année"])
        self.assertEqual(e[0]["extrait"], "Samedi soir, une chorale a chanté.")
        self.assertEqual(e[0]["lien"], "https://www.joch.fr/2026-2/")
        self.assertEqual(e[1]["pdfs"], ["https://www.joch.fr/wp-content/uploads/2026/12/DOC141226.pdf"])
        self.assertEqual(e[4]["lien"], "https://www.joch.fr/2025/")
        self.assertEqual(len({x["guid"] for x in e}), 5)  # deux « Conseil municipal » différents

    def test_guid_stable(self):
        a = lecteurs.joch_actus(JOCH_ACTUS, "https://www.joch.fr/elementor-2765/")
        plus = JOCH_ACTUS.replace('<div class="blog-entry-summary">\n<h3>CONCERT',
                                  '<div class="blog-entry-summary">\n<h3>Nouveau.</h3><p>Une nouvelle.</p>\n<h3>CONCERT')
        b = lecteurs.joch_actus(plus, "https://www.joch.fr/elementor-2765/")
        self.assertEqual(b[0]["titre"], "Nouveau")
        self.assertEqual([x["guid"] for x in a], [x["guid"] for x in b[1:]])

    def test_deliberations(self):
        lire = lecteurs.liste_pdf("joch", "Délibérations", zone="article", titre=lecteurs.joch_deliberation)
        e = lire(JOCH_DELIBERATIONS, "https://www.joch.fr/bulletins-municipaux/")
        self.assertEqual([x["titre"] for x in e],
                         ["Conseil municipal du 17 février 2026", "Conseil municipal du 10 mars 2026 (suite)"])


class Corneilla(unittest.TestCase):
    def test_a_la_une(self):
        e = lecteurs.corneilla_a_la_une(CORNEILLA, "https://corneilladeconflent.fr/")
        self.assertEqual([x["titre"] for x in e], ["Le tri des emballages", "Marché de Noël"])
        self.assertEqual(e[0]["guid"], "corneilla-une-le-tri-des-emballages")
        self.assertEqual(e[0]["extrait"], "")

    def test_documents_dflip(self):
        lire = lecteurs.dflip_documents("corneilla", "Délibérations")
        page = MARQUIXANES.replace("CR du 8 avril 2025", "DE_055_2026 Suppression de postes")
        e = lire(page, "https://corneilladeconflent.fr/deliberation/")
        self.assertEqual(e[2]["titre"], "DE_055_2026 Suppression de postes")
        self.assertTrue(e[2]["guid"].startswith("corneilla-document-"))
        self.assertEqual(e[2]["categorie"], "Délibérations")


CORNEILLA_SEANCES = """<html><body><div class="et_pb_accordion">
<div class="et_pb_toggle"><h5 class="et_pb_toggle_title">Séance du 15 décembre 2026</h5><div class="et_pb_toggle_content">
<p><a class="_df_thumb" id="df_1" href="#">DE_055_2026 Suppression de postes</a></p>
<script>var option_df_1 = {"source":"https:\\/\\/corneilladeconflent.fr\\/wp-content\\/uploads\\/2026\\/12\\/DE_055_2026.pdf"};</script>
<p><a class="_df_thumb" id="df_2" href="#">LISTE DES DELIBERATIONS</a></p>
<script>var option_df_2 = {"source":"https:\\/\\/corneilladeconflent.fr\\/wp-content\\/uploads\\/2026\\/12\\/liste-15.12.26.pdf"};</script>
<p><a class="_df_thumb" id="df_3" href="#">Ouvrir le Book</a></p>
<script>var option_df_3 = {"source":"https:\\/\\/corneilladeconflent.fr\\/wp-content\\/uploads\\/2026\\/12\\/PV_15_12_2026.pdf"};</script>
</div></div></div></body></html>"""


class CorneillaSeances(unittest.TestCase):
    def test_titres_vagues_avec_la_seance(self):
        lire = lecteurs.dflip_documents("corneilla", "Délibérations", ("h1", "h2", "h3", "h4", "h5"))
        e = lire(CORNEILLA_SEANCES, "https://corneilladeconflent.fr/deliberation/")
        self.assertEqual([x["titre"] for x in e], [
            "DE_055_2026 Suppression de postes",
            "Liste des délibérations · Séance du 15 décembre 2026",
            "Conseil municipal Séance du 15 décembre 2026 · PV 15 12 2026",
        ])


class Codalet(unittest.TestCase):
    def test_bulletin_seulement(self):
        lire = lecteurs.liste_pdf("codalet", "Codalet Infos", zone="body", titre=lecteurs.codalet_bulletin)
        e = lire(CODALET, "https://codalet.fr/")
        self.assertEqual([x["titre"] for x in e], ["Codalet Infos N°62"])


# Villefranche-de-Conflent (WordPress Astra), réduite à la forme relevée le 18/12/2026 (textes inventés).
VILLEFRANCHE = """<html><body><main id="main"><article><div class="entry-content clear"><ul>
<li><span>Liste Délibération de la séance du 27 Novembre 2026
<a href="https://villefranchedeconflent.fr/wp-content/uploads/2026/12/liste-27-11-2026.pdf"><span>Télécharger</span></a></span></li>
<li><span>DE_091_2026 Création d’un poste</span><span><span>
<a href="https://villefranchedeconflent.fr/wp-content/uploads/2026/11/DE_091_2026.pdf">Télécharger</a></span></span></li>
<li>PV Séance du jeudi 19 Novembre 2026 <span><a href="/wp-content/uploads/2026/11/PV-19-11-2026.pdf">
<img src="pdf.png"></a></span></li>
</ul></div></article></main>
<footer><a href="https://villefranchedeconflent.fr/wp-content/uploads/2019/12/charte.pdf">Charte</a></footer></body></html>"""

# Nyer (site Leguide66), réduite à la forme relevée le 18/12/2026 (textes inventés).
NYER = """<html><body><ul class="liste"><li class="item"><img><titre>Des encombrants ?</titre>
<texte><div>Un texte qu'on ne reprend pas.</div></texte><url>actualites/actualites/des-encombrants/index.html</url>
<date>Lundi 16 Novembre 2026</date><a href="actualites/actualites/des-encombrants/index.html">lien</a></li>
<li class="item"><img><titre>Procès-verbal du 28 mars 2026</titre><texte>Désignation des délégués...</texte>
<url>nos-publications/proces-verbaux/proces-verbal--du-28-mars-2026/index.html</url><date>Samedi 28 Mars 2026</date></li>
<li class="item"><titre></titre><url>vide/index.html</url></li></ul></body></html>"""


class Villefranche(unittest.TestCase):
    def test_titre_de_la_ligne(self):
        lire = lecteurs.liste_pdf("villefranche", "Délibérations", zone="div.entry-content")
        e = lire(VILLEFRANCHE, "https://villefranchedeconflent.fr/mairie-et-ville/deliberations/")
        self.assertEqual([x["titre"] for x in e], [
            "Liste Délibération de la séance du 27 Novembre 2026",
            "DE_091_2026 Création d’un poste",
            "PV Séance du jeudi 19 Novembre 2026",
        ])
        self.assertEqual(e[2]["lien"], "https://villefranchedeconflent.fr/wp-content/uploads/2026/11/PV-19-11-2026.pdf")


class Nyer(unittest.TestCase):
    def test_titres_et_liens(self):
        e = lecteurs.nyer_liste("actu", "Actualités")(NYER, "https://www.mairie-nyer.com/actualites.html")
        self.assertEqual([x["titre"] for x in e], ["Des encombrants ?", "Procès-verbal du 28 mars 2026"])
        self.assertEqual(e[0]["lien"], "https://www.mairie-nyer.com/actualites/actualites/des-encombrants/index.html")
        self.assertEqual(e[0]["guid"], "nyer-actu-des-encombrants")
        self.assertEqual(e[0]["extrait"], "")


# Arboussols (site Neopse), réduit à la forme relevée le 18/12/2026 (textes inventés).
ARBOUSSOLS_ACTUS = """<html><body><div class="main-content"><div class="card card-list">
<div class="card-button"><a class="card-button" href="/fr/nw/2437996/2838916/la-cabane"></a></div>
<div class="card-body"><div class="col-lg"><a href="/fr/nw/2437996/2838916/la-cabane"><h2 class="card-title h5">La cabane</h2></a>
<a href="/fr/nw/2437996/2838916/la-cabane"><p class="card-text">Un texte qu'on ne reprend pas</p></a></div></div></div>
<div class="card card-list"><div class="card-body"><a href="/fr/nw/2437996/2839033/plantations"><h2 class="card-title">Plantations</h2></a></div></div>
</div></body></html>"""
ARBOUSSOLS_CR = """<html><body><table class="table"><thead><tr><th>Date</th><th>Nom</th></tr></thead><tbody>
<tr class="eLink"><td>26/03/2026</td><td><a href="/fr/rp/2438425/851983/compte-rendu-du-20-mars-2026-4">
<p class="text-decoration mb-0">Compte-rendu du Conseil municipal du 20 mars 2026</p></a></td></tr>
<tr class="eLink"><td>22/12/2025</td><td><a href="/fr/rp/2438425/829701/compte-rendu-du-18-decembre-2025">
<p>Compte-rendu du Conseil municipal du 18 décembre 2025</p></a></td></tr></tbody></table></body></html>"""
ARBOUSSOLS_GAZETTE = """<html><body><div class="dynamicContent"><div class="row"><div class="col-sm-4"><img src="a.jpg"></div>
<div class="col-sm-8"><h3>La Gazette n°1</h3><p>Juillet 2026</p><div class="info-background"><div class="text_bloc">
<p class="title">À lire</p><div class="listAtt"><p class="mb-0">
<a class="text-decoration" href="https://api.neopse.com/rest/site/files/download/2296311">gazette.pdf (PDF - 565.1 Ko)</a>
</p></div></div></div></div></div>
<div class="row"><div class="col-sm-8"><h3>Sans fichier</h3><p>Mai 2020</p></div></div></div></body></html>"""

# Baillestavy (même fabricant que Fillols), réduit à la forme relevée le 18/12/2026 (textes inventés).
BAILLESTAVY = """<html><body><div id="divContent" class="column"><h1>Compte rendu du Conseil Municipal</h1>
<p class="intro"><div><br><strong><u>Procès verbal du conseil municipal du 09 décembre 2026</u></strong><br>
Le mercredi 09 décembre 2026 à 18 heures 30, le conseil s'est réuni à la mairie. Secrétaire : une personne.<br>
<strong>Ordre du jour</strong></div></p></div><div id="divFoto"></div></body></html>"""


class Arboussols(unittest.TestCase):
    def test_actualites(self):
        e = lecteurs.neopse_actualites("arboussols")(ARBOUSSOLS_ACTUS, "https://arboussols.fr/fr/nw/2437996/actualites-1580")
        self.assertEqual([x["titre"] for x in e], ["La cabane", "Plantations"])
        self.assertEqual(e[0]["guid"], "arboussols-actu-2838916")
        self.assertEqual(e[0]["lien"], "https://arboussols.fr/fr/nw/2437996/2838916/la-cabane")
        self.assertEqual(e[0]["extrait"], "")

    def test_comptes_rendus(self):
        e = lecteurs.neopse_comptes_rendus("arboussols")(ARBOUSSOLS_CR, "https://arboussols.fr/fr/rp/2438425/comptes-rendus-184")
        self.assertEqual([x["titre"] for x in e], ["Compte-rendu du Conseil municipal du 20 mars 2026",
                                                   "Compte-rendu du Conseil municipal du 18 décembre 2025"])
        self.assertEqual(e[0]["guid"], "arboussols-compte-rendu-851983")

    def test_gazette(self):
        e = lecteurs.neopse_publications("arboussols", "La gazette")(ARBOUSSOLS_GAZETTE, "https://arboussols.fr/fr/rb/2003588/la-gazette-5")
        self.assertEqual([x["titre"] for x in e], ["La Gazette n°1 · Juillet 2026"])
        self.assertEqual(e[0]["lien"], "https://api.neopse.com/rest/site/files/download/2296311")
        self.assertEqual(e[0]["guid"], "arboussols-publication-2296311")


class Baillestavy(unittest.TestCase):
    URL = "https://www.baillestavy.fr/comptes-rendus-du-conseil-municipal/la-mairie/compte-rendu-du-conseil-municipal/fr"

    def test_dernier_proces_verbal(self):
        e = lecteurs.baillestavy_proces_verbal(BAILLESTAVY, self.URL)
        self.assertEqual(len(e), 1)
        self.assertEqual(e[0]["titre"], "Procès verbal du conseil municipal du 09 décembre 2026")
        self.assertEqual(e[0]["extrait"], "Le mercredi 09 décembre 2026 à 18 heures 30, le conseil s'est réuni à la mairie.")
        self.assertEqual(e[0]["lien"], self.URL)

    def test_page_changee(self):
        self.assertEqual(lecteurs.baillestavy_proces_verbal("<html><body><p>Rien</p></body></html>", self.URL), [])

    def test_historique(self):
        nouveau = lecteurs.baillestavy_proces_verbal(BAILLESTAVY, self.URL)
        ancien = dict(nouveau[0], guid="baillestavy-proces-verbal-ancien", titre="Procès verbal du 1er octobre 2026")
        garder = lecteurs.garder_historique(20)
        self.assertEqual([x["titre"] for x in garder([nouveau], [ancien], None)],
                         ["Procès verbal du conseil municipal du 09 décembre 2026", "Procès verbal du 1er octobre 2026"])
        self.assertEqual(len(garder([nouveau], nouveau, None)), 1)  # même procès-verbal : pas de doublon


# Py (dossier listé par le serveur), Nohèdes et Oreilla : pages réduites à la forme relevée le 18/12/2026.
PY = """<html><body><h1>Index of /COMPTE_PDF</h1><pre><a href="/">Parent Directory</a>
<a href="2025-11-24%20crCM.pdf">2025-11-24 crCM.pdf</a> 2026-02-09 14:22 181K
<a href="2026-12-17%20convocCM.pdf">2026-12-17 convocCM.pdf</a> 2026-12-10 10:00 90K
<a href="autre%20document.pdf">autre document.pdf</a></pre></body></html>"""
NOHEDES = """<html><body><div class="mod-text"><p><a href="/mbFiles/documents/arretes/arrete-circulation-14102026.pdf">
Arrêté temporaire de circulation</a></p><p>7)Soutien du projet</p>
<a class="mbDlFile" href="/mbFiles/documents/deliberations/soutien-du-projet.pdf">/mbFiles/documents/deliberations/soutien-du-projet.pdf?toReplace</a>
</div></body></html>"""
OREILLA = """<html><body><div id="m2424" class="module text"><p class="bodytext"><span>BULLETINS MUNICIPAUX</span></p></div>
<a id="m4142" class="module button" href="/uploads/ZL49VlG9/Bulletinmunicipaln1.pdf"><span class="buttonLabel">Bulletin municipal n°1</span></a>
<a id="m3608" class="module button"><span class="buttonLabel">Bulletin municipal n°4</span></a>
<a id="m1720" class="module button" href="/uploads/6yoyZeqA/Convocation.pdf"><span class="buttonLabel">Conseil Municipal 20 mars 2026</span></a>
<a id="m2257" class="module button" href="/uploads/6yoyZeqA/Convocation.pdf"><span class="buttonLabel">Compte-rendu 20 mars 2026</span></a>
<a id="m3363" class="module button" href="/uploads/vWJPS2cc/PV20260527.pdf"><span class="buttonLabel">Compte-rendu conseil Municipal 27 mai 2026</span></a>
</body></html>"""


class PyNohedesOreilla(unittest.TestCase):
    def test_py(self):
        lire = lecteurs.liste_pdf("py", "Comptes rendus", zone="body", titre=lecteurs.py_document)
        e = lire(PY, "http://mairiedepy.free.fr/COMPTE_PDF/")
        self.assertEqual([x["titre"] for x in e], ["Compte rendu du conseil municipal du 24/11/2025",
                                                   "Convocation au conseil municipal du 17/12/2026",
                                                   "Autre document"])
        self.assertEqual(e[0]["lien"], "http://mairiedepy.free.fr/COMPTE_PDF/2025-11-24%20crCM.pdf")

    def test_nohedes_lien_qui_affiche_son_adresse(self):
        e = lecteurs.liste_pdf("nohedes", "Délibérations", zone="body")(NOHEDES, "http://www.nohedes.fr/actes-reglementaires/deliberations.html")
        self.assertEqual([x["titre"] for x in e], ["Arrêté temporaire de circulation", "Soutien du projet"])
        self.assertEqual(e[1]["lien"], "http://www.nohedes.fr/mbFiles/documents/deliberations/soutien-du-projet.pdf")

    def test_nohedes_sans_les_declarations_prealables(self):
        page = """<html><body><a href="/a/arrete-dp06612223g0006-dupont.pdf">Arrete dp06612223g0006 dupont</a>
<a href="/a/arrete-dp24g0001-durand.pdf">Non opposition à une déclaration préalable</a>
<a href="/a/dp-facades-martin.pdf">/a/dp-facades-martin.pdf</a>
<a href="/a/arrete-restriction-eau.pdf">Arrêté restriction eau</a></body></html>"""
        lire = lecteurs.liste_pdf("nohedes", "Arrêtés", zone="body", exclure=lecteurs.NOHEDES_URBANISME)
        self.assertEqual([x["titre"] for x in lire(page, "http://www.nohedes.fr/x.html")], ["Arrêté restriction eau"])

    def test_oreilla(self):
        lire = lecteurs.liste_pdf("oreilla", "Documents", zone="body", titre=lecteurs.oreilla_document)
        e = lire(OREILLA, "https://www.commune-oreilla.fr/infos-municipale")
        self.assertEqual([x["titre"] for x in e], ["Bulletin municipal n°1", "Convocation · Conseil Municipal 20 mars 2026",
                                                   "Compte-rendu conseil Municipal 27 mai 2026"])


if __name__ == "__main__":
    unittest.main()
