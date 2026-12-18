#!/usr/bin/env python3
"""Relevé : télécharge les pages des sources et affiche leur structure
(balises, classes, textes courts, liens) dans le journal, pour régler la lecture."""
import sys
import urllib.request
from html.parser import HTMLParser

UA = "flux-conflent/0.1 (+https://github.com/auborddulit/flux-conflent)"
PAGES = sys.argv[1:]
SKIP = {"script", "style", "noscript", "svg", "head"}
VOID = {"br", "img", "hr", "meta", "link", "input", "source"}


class Plan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pile, self.skip, self.lignes = [], 0, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP:
            self.skip += 1
            return
        if self.skip:
            return
        classe = ("." + a["class"].replace(" ", ".")) if a.get("class") else ""
        ident = ("#" + a["id"]) if a.get("id") else ""
        extra = ""
        if tag == "a" and a.get("href"):
            extra = " href=" + a["href"][:120]
        if tag == "img" and a.get("src"):
            extra = " src=" + a["src"][:120]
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
            return
        t = " ".join(data.split())
        if t:
            self.lignes.append("  " * len(self.pile) + "« " + t[:140] + " »")


for url in PAGES:
    print(f"::group::{url}")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "fr"})
    with urllib.request.urlopen(req, timeout=60) as r:
        print("Statut", r.status, "·", r.headers.get("Content-Type"))
        html = r.read().decode(r.headers.get_content_charset() or "utf-8", errors="replace")
    p = Plan()
    p.feed(html)
    print("\n".join(p.lignes[:1500]))
    print("::endgroup::")
