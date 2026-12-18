#!/usr/bin/env python3
"""Ouvre un ticket « Flux en panne » quand une page ne donne plus rien, et le ferme quand tout repart.

Variables : GITHUB_TOKEN, GITHUB_REPOSITORY, ECHEC (« 1 » ou « 0 »), PANNES (liste lisible).
"""
import json
import os
import sys
import urllib.error
import urllib.request

LABEL = "panne"
TITRE = "Flux en panne"
TABLEAU = "https://auborddulit.github.io/flux-conflent/tableau.html"


def gh(methode, chemin, corps=None):
    req = urllib.request.Request(
        "https://api.github.com" + chemin, method=methode,
        data=json.dumps(corps).encode() if corps is not None else None,
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                 "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
        return json.loads(data) if data else None


def main() -> int:
    depot = os.environ["GITHUB_REPOSITORY"]
    echec = os.environ.get("ECHEC") == "1"
    pannes = os.environ.get("PANNES", "").strip()
    ouverts = gh("GET", f"/repos/{depot}/issues?labels={LABEL}&state=open&per_page=10")
    if echec:
        message = (f"Ces pages n'ont rien donné à la dernière fabrication : **{pannes}**.\n\n"
                   f"Leur flux précédent reste en ligne. Le site a peut-être changé de forme : "
                   f"voir le [tableau de bord]({TABLEAU}), puis « Relevé des pages » dans Actions.\n\n"
                   f"Ce ticket se fermera seul quand tout repartira.")
        if not ouverts:
            try:
                gh("POST", f"/repos/{depot}/labels", {"name": LABEL, "color": "b3261e",
                                                     "description": "Une page ne donne plus rien"})
            except urllib.error.HTTPError as err:
                if err.code != 422:  # 422 : le label existe déjà
                    raise
            gh("POST", f"/repos/{depot}/issues", {"title": TITRE, "body": message, "labels": [LABEL]})
            print("Ticket ouvert.")
        elif pannes not in (ouverts[0].get("body") or ""):
            gh("PATCH", f"/repos/{depot}/issues/{ouverts[0]['number']}", {"body": message})
            gh("POST", f"/repos/{depot}/issues/{ouverts[0]['number']}/comments",
               {"body": f"La liste a changé : **{pannes}**."})
            print("Ticket mis à jour.")
        else:
            print("Ticket déjà ouvert, rien de nouveau.")
    else:
        for t in ouverts:
            gh("POST", f"/repos/{depot}/issues/{t['number']}/comments",
               {"body": "Toutes les pages donnent de nouveau des entrées. Je ferme ce ticket."})
            gh("PATCH", f"/repos/{depot}/issues/{t['number']}", {"state": "closed", "state_reason": "completed"})
            print(f"Ticket n° {t['number']} fermé.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
