#!/usr/bin/env python3
"""Relevé : télécharge les pages des sources et affiche leur structure
(balises, classes, textes courts, liens) dans le journal, pour régler la lecture.
Une page en erreur est signalée et le relevé passe à la suivante."""
import re
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser

UA = "flux-conflent/0.1 (+https://github.com/auborddulit/flux-conflent)"
PAGES = sys.argv[1:]
SKIP = {"script", "style", "noscript", "svg"}
VOID = {"br", "img", "hr", "meta", "link", "input", "source"}


class Plan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pile, self.skip, self.lignes = [], 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and a.get("src"):
            self.lignes.append("  " * len(self.pile) + f"<script src={a['src'][:300]}>")
        if tag in SKIP:
            self.skip += 1
            return
        if self.skip:
            return
        if tag == "link" and a.get("rel") == "alternate":
            # Annonce d'un flux RSS ou Atom dans l'en-tête de la page
            self.lignes.append(f"<link alternate type={a.get('type')} href={a.get('href')}>")
            return
        if "head" in self.pile and tag != "title":
            return
        classe = ("." + a["class"].replace(" ", ".")) if a.get("class") else ""
        ident = ("#" + a["id"]) if a.get("id") else ""
        extra = ""
        if tag == "a" and a.get("href"):
            extra = " href=" + a["href"][:300]
        if tag == "img" and a.get("src"):
            extra = " src=" + a["src"][:300]
        if tag in ("time",) and a.get("datetime"):
            extra = " datetime=" + a["datetime"]
        self.lignes.append("  " * len(self.pile) + f"<{tag}{ident}{classe}{extra}>")
        if tag not in VOID:
            self.pile.append(tag)

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip or tag in VOID:
            return
        while self.pile:
            if self.pile.pop() == tag:
                break

    def handle_data(self, data):
        if self.skip:
            # Dans un script : seulement les adresses qu'il appelle
            for adresse in re.findall(r"[\"'`]([^\"'`\s<>]{0,150}/[^\"'`\s<>]{1,150})[\"'`]", data):
                self.lignes.append("  " * len(self.pile) + "[adresse dans un script] " + adresse)
            return
        t = " ".join(data.split())
        if t:
            self.lignes.append("  " * len(self.pile) + "« " + t[:400] + " »")


def relever(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fr"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            genre = r.headers.get("Content-Type") or ""
            print("Statut", r.status, "·", genre)
            html = r.read().decode(r.headers.get_content_charset() or "utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        print("Erreur", e.code, e.reason)
        return
    except (urllib.error.URLError, OSError) as e:
        print("Injoignable :", e)
        return
    if "html" not in genre:
        # Fichier texte, XML ou JSON : affiché tel quel
        print(html[:300000])
        return
    p = Plan()
    p.feed(html)
    print("\n".join(p.lignes[:3000]))


for url in PAGES:
    print(f"::group::{url}")
    relever(url)
    print("::endgroup::")
