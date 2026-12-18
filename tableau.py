"""Tableau de bord : etat.json, tableau.html et une page par page lue (tableau/<id>.html)."""
from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")
CRENEAUX_UTC = [(6, 47), (10, 47), (16, 47), (19, 47)]  # les mêmes que dans fabrique.yml
DEPOT = "https://github.com/auborddulit/flux-conflent"
HISTORIQUE = 8
NOUVEAUTES = 5
ETATS = {"ok": "OK", "rien": "Rien à signaler", "vide": "Vide", "injoignable": "Injoignable",
         "interdit": "Interdit", "cle": "Clé"}
SANS_PANNE = ("ok", "rien")  # « rien » : la page a répondu, et n'a rien à dire (tout est vert, hors saison…)
EXPLICATIONS = {
    "rien": "rien à signaler pour l'instant",
    "vide": "aucune entrée · le site a changé ?",
    "injoignable": "le site ne répond pas",
    "interdit": "refusée par le robots.txt du site",
    "cle": "clé absente, refusée ou expirée",
}


# -------------------------------------------------------------------- état
def etat_precedent(base: str, lire) -> dict:
    try:
        return json.loads(lire(f"{base}/etat.json"))
    except Exception:  # absent la première fois, ou illisible : on repart de zéro
        return {}


def etat_suivant(precedent: dict, pages: list[dict], maintenant: dt.datetime) -> dict:
    anciennes = {p["id"]: p for p in precedent.get("pages", [])}
    nouvelles = []
    for p in pages:
        ancienne = anciennes.get(p["id"], {})
        if p["etat"] in SANS_PANNE:
            entrees = sorted(p["entrees"], key=lambda e: e["vue"], reverse=True)
            lue = maintenant.isoformat()
        else:  # on garde ce qu'on savait, pour le détail
            entrees, lue = ancienne.get("entrees", []), ancienne.get("lue")
        nouvelles.append({
            "id": p["id"], "nom": p["nom"], "url": p["url"], "flux": p["flux"], "etat": p["etat"],
            "lue": lue, "n": len(entrees) if p["etat"] in SANS_PANNE else 0,
            "resume": p.get("resume") if p["etat"] in SANS_PANNE else ancienne.get("resume"),
            "derniere_nouveaute": max((e["vue"] for e in entrees), default=None),
            "entrees": entrees,
        })
    fabrications = precedent.get("fabrications", []) + [
        {"quand": maintenant.isoformat(), "ok": all(p["etat"] in SANS_PANNE for p in pages)}]
    nouveautes = sorted(
        ({"titre": e["titre"], "lien": e["lien"], "source": p["nom"], "vue": e["vue"]}
         for p in nouvelles for e in p["entrees"]),
        key=lambda e: e["vue"], reverse=True)[:NOUVEAUTES]
    return {"mis_a_jour": maintenant.isoformat(), "fabrications": fabrications[-HISTORIQUE:],
            "pages": nouvelles, "nouveautes": nouveautes}


# ------------------------------------------------------------------ textes
def heure(iso: str) -> str:
    return dt.datetime.fromisoformat(iso).astimezone(PARIS).strftime("%H:%M")


def il_y_a(iso: str | None, maintenant: dt.datetime) -> str:
    if not iso:
        return "jamais"
    jours = (maintenant.astimezone(PARIS).date() - dt.datetime.fromisoformat(iso).astimezone(PARIS).date()).days
    if jours <= 0:
        return "aujourd'hui"
    if jours == 1:
        return "hier"
    if jours < 14:
        return f"il y a {jours}\u00a0j"
    if jours < 60:
        return f"il y a {jours // 7}\u00a0sem."
    return f"il y a {jours // 30}\u00a0mois"


def quand(iso: str, maintenant: dt.datetime) -> str:
    jour = il_y_a(iso, maintenant)
    if jour == "aujourd'hui":
        return f"aujourd'hui à {heure(iso)}"
    if jour == "hier":
        return f"hier à {heure(iso)}"
    return dt.datetime.fromisoformat(iso).astimezone(PARIS).strftime("le %d/%m à %H:%M")


def prochaine(maintenant: dt.datetime) -> dt.datetime:
    jour = maintenant.astimezone(dt.timezone.utc).date()
    for decalage in (0, 1):
        for h, m in CRENEAUX_UTC:
            moment = dt.datetime.combine(jour + dt.timedelta(days=decalage), dt.time(h, m), dt.timezone.utc)
            if moment > maintenant + dt.timedelta(minutes=5):
                return moment
    return maintenant


# -------------------------------------------------------------------- HTML
STYLE = """
:root{--fond:#fff;--carte:#F3F3F3;--texte:#14181A;--second:#566064;--ligne:#DFE3E1;--accent:#6750A4;
--doux:#EEE8F8;--sur-doux:#4F378B;--erreur:#B3261E;color-scheme:light dark}
@media (prefers-color-scheme:dark){:root{--fond:#000;--carte:#161616;--texte:#ECEFEE;--second:#A3ADB0;
--ligne:#2A3134;--accent:#D0BCFF;--doux:#2A2240;--sur-doux:#E1D4FF;--erreur:#F2B8B5}}
*{box-sizing:border-box}body{margin:0 auto;max-width:34rem;padding:1rem;background:var(--fond);color:var(--texte);
font:16px/1.4 system-ui,sans-serif}a{color:var(--accent)}
.marque{font-size:1.6rem;margin:.5rem 0 0}.marque span{color:var(--second);font-weight:300}
.marque b{color:var(--accent)}.sous{color:var(--second);font-size:.85rem;margin:0 0 1rem}
.bilan{background:var(--doux);color:var(--sur-doux);border-radius:16px;padding:1rem;display:flex;gap:.75rem}
.bilan p{margin:0;font-size:.85rem}.bilan strong{font-size:1.05rem;display:block;font-weight:500}
h2{font-size:.85rem;color:var(--second);font-weight:500;margin:1.4rem .6rem .5rem}
.carte{background:var(--carte);border-radius:16px;padding:0 1rem;list-style:none;margin:0}
.carte li{border-top:1px solid var(--ligne);padding:.7rem 0}.carte li:first-child{border-top:0}
.carte .ligne{display:flex;gap:.75rem;align-items:center;color:inherit;text-decoration:none;min-height:48px}
.info{color:var(--second);font-size:.82rem}.panne,.panne .info{color:var(--erreur)}
.fin{margin-left:auto;font-size:.82rem;color:var(--second)}.panne .fin{color:var(--erreur)}
.histo{display:flex;justify-content:space-between;padding:.8rem 1rem;text-align:center;font-size:.7rem;color:var(--second)}
.histo b{display:block;color:var(--texte);font-weight:500}.histo .panne{color:var(--erreur)}
.actions a{display:flex;gap:.75rem;align-items:center;font-weight:500;text-decoration:none;min-height:48px}
.note{text-align:center;color:var(--second);font-size:.8rem}
svg{flex:none;width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.date{color:var(--second);font-size:.82rem;font-weight:500;min-width:3rem;display:inline-block}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.retour{display:flex;gap:.75rem;align-items:center;font-size:1.3rem;font-weight:500;color:inherit;text-decoration:none;margin:.5rem 0 1rem}
"""
ICONES = {
    "ok": '<circle cx="12" cy="12" r="8.5"/><path d="M8 12.3l2.7 2.7L16.2 9.5"/>',
    "panne": '<path d="M12 4l9 16H3z"/><path d="M12 10v4.5M12 17.3v.2"/>',
    "chevron": '<path d="M9 6l6 6-6 6"/>',
    "relancer": '<path d="M19 12a7 7 0 1 1-2.1-5"/><path d="M17.5 3.5v4h-4"/>',
    "loupe": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    "livre": '<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11"/>',
    "retour": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
}


def icone(nom: str) -> str:
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONES[nom]}</svg>'


def e(texte) -> str:
    return html.escape(str(texte))


def gabarit(titre: str, corps: str) -> str:
    return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{e(titre)}</title>'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><style>{STYLE}</style></head>'
            f'<body>{corps}</body></html>\n')


def page_principale(etat: dict, maintenant: dt.datetime) -> str:
    pannes = [p for p in etat["pages"] if p["etat"] not in SANS_PANNE]
    prochain = heure(prochaine(maintenant).isoformat())
    if pannes:
        titre = f"{len(pannes)} page{'s' if len(pannes) > 1 else ''} à regarder"
        detail = "Le flux précédent reste en ligne pour : " + ", ".join(e(p["nom"]) for p in pannes) + "."
    else:
        titre, detail = "Tout va bien", "Toutes les pages ont répondu."
    corps = [
        '<p class="marque"><span>flux-</span><b>conflent</b></p><p class="sous">Tableau de bord · non officiel</p>',
        f'<div class="bilan" role="status">{icone("panne" if pannes else "ok")}<div><strong>{titre}</strong>'
        f'<p>Fabriqué {quand(etat["mis_a_jour"], maintenant)} · prochain vers {prochain}</p><p>{detail}</p></div></div>',
        '<h2>Dernières nouveautés</h2><ul class="carte">',
    ]
    for n in etat["nouveautes"]:
        corps.append(f'<li><a href="{e(n["lien"])}">{e(n["titre"])}</a>'
                     f'<div class="info">{e(n["source"])} · {il_y_a(n["vue"], maintenant)}</div></li>')
    corps.append('</ul><h2>Pages lues</h2><ul class="carte">')
    for p in etat["pages"]:
        ok = p["etat"] in SANS_PANNE
        if p["etat"] == "rien" and not p["n"]:
            info = e(p["resume"]) if p.get("resume") else EXPLICATIONS["rien"]
        elif not ok:
            info = EXPLICATIONS[p["etat"]]
        elif p.get("resume") and not p["n"]:  # une lecture (couleur, hauteur…) plutôt que des entrées
            info = e(p["resume"])
        else:
            info = (f'{p["n"]} entrée{"s" if p["n"] > 1 else ""} · nouveauté {il_y_a(p["derniere_nouveaute"], maintenant)}'
                    + (f' · {e(p["resume"])}' if p.get("resume") else ""))
        corps.append(f'<li class="{"" if ok else "panne"}"><a class="ligne" href="tableau/{e(p["id"])}.html">'
                     f'{icone("ok" if ok else "panne")}<div>{e(p["nom"])}<div class="info">{info}</div></div>'
                     f'<span class="fin">{ETATS[p["etat"]]}</span>{icone("chevron")}</a></li>')
    n = len(etat["fabrications"])
    titre_histo = "La dernière fabrication" if n == 1 else f"Les {n} dernières fabrications"
    corps.append(f'</ul><h2>{titre_histo}</h2><div class="carte histo">')
    for f in etat["fabrications"]:
        moment = dt.datetime.fromisoformat(f["quand"]).astimezone(PARIS)
        corps.append(f'<div class="{"" if f["ok"] else "panne"}">{icone("ok" if f["ok"] else "panne")}<span class="sr">{"" if f["ok"] else "en panne "}</span>'
                     f'{moment:%d/%m}<b>{moment:%H:%M}</b></div>')
    corps.append(
        '</div><h2>Actions</h2><ul class="carte actions">'
        f'<li><a href="{DEPOT}/actions/workflows/fabrique.yml">{icone("relancer")}Relancer la fabrication</a></li>'
        f'<li><a href="{DEPOT}/actions/workflows/releve.yml">{icone("loupe")}Relever une page</a></li>'
        f'<li><a href="{DEPOT}#ajouter-un-site">{icone("livre")}Ajouter un site : mode d\'emploi</a></li></ul>'
        '<p class="note">Les boutons ouvrent GitHub, où tu es connecté.</p>'
        '<p class="note"><a href="index.html">Les flux</a></p>')
    return gabarit("flux-conflent · tableau de bord", "".join(corps))


def page_detail(p: dict, maintenant: dt.datetime) -> str:
    ok = p["etat"] in SANS_PANNE
    etat = f'{ETATS[p["etat"]]} · {p["n"]} entrée{"s" if p["n"] > 1 else ""}' if ok else \
        f'{ETATS[p["etat"]]} · {EXPLICATIONS[p["etat"]]}'
    lue = f'Lue {quand(p["lue"], maintenant)}' if p.get("lue") else "Jamais lue avec succès"
    if p.get("resume"):
        lue += f' · {e(p["resume"])}'
    corps = [
        f'<a class="retour" href="../tableau.html">{icone("retour")}{e(p["nom"])}</a>',
        f'<ul class="carte"><li class="{"" if ok else "panne"}"><div class="ligne">{icone("ok" if ok else "panne")}'
        f'<div><strong>{etat}</strong><div class="info">{lue}</div></div></div></li>',
        f'<li>Flux : <a href="{e(p["flux"])}">{e(p["flux"])}</a></li>',
        f'<li>Page d\'origine : <a href="{e(p["url"])}">{e(p["url"])}</a></li></ul>',
        '<h2>Entrées lues</h2><ul class="carte">' if p["entrees"] else '',
    ]
    for x in p["entrees"]:
        date = dt.date.fromisoformat(x["date_evenement"]).strftime("%d/%m") if x["date_evenement"] else ""
        corps.append(f'<li><span class="date">{date}</span> <a href="{e(x["lien"])}">{e(x["titre"])}</a>'
                     f'<div class="info">vue {il_y_a(x["vue"], maintenant)}</div></li>')
    if p["entrees"]:
        corps.append("</ul>")
    if not ok and p["entrees"]:
        corps.append('<p class="note">Ce sont les entrées de la dernière lecture réussie.</p>')
    return gabarit(f"{p['nom']} · flux-conflent", "".join(corps))


def ecrire(sortie: Path, etat: dict, maintenant: dt.datetime) -> None:
    (sortie / "etat.json").write_text(json.dumps(etat, ensure_ascii=False, indent=1), encoding="utf-8")
    (sortie / "tableau.html").write_text(page_principale(etat, maintenant), encoding="utf-8")
    (sortie / "tableau").mkdir(exist_ok=True)
    for p in etat["pages"]:
        (sortie / "tableau" / f"{p['id']}.html").write_text(page_detail(p, maintenant), encoding="utf-8")
