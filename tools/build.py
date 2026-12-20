#!/usr/bin/env python3
"""Baut aus daten/ die statischen Seiten für GitHub Pages.

  daten/listen/<woche>/<name>.json  ->  listen/<woche>/<name>.html
  daten/rezepte/<name>.json         ->  rezepte/<name>.html
  dazu index.html mit Links auf alles.

Jede Seite ist als schema.org/Recipe (JSON-LD) ausgezeichnet und hat den
Bring!-Import-Button. Aufruf aus dem Repo-Wurzelverzeichnis:  python3 tools/build.py
"""
import html
import json
import pathlib
import urllib.parse

BASE_URL = "https://funkelsternchen.github.io/Essensplan/"
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATEN = ROOT / "daten"

CSS = """:root{color-scheme:light dark;--a:#0b5d63}
*{box-sizing:border-box}body{margin:0;font:17px/1.5 system-ui,sans-serif;background:Canvas;color:CanvasText}
header{background:var(--a);color:#fff;padding:24px 16px}header h1{margin:0 auto;max-width:640px;font-size:28px;line-height:1.15}
header p{margin:6px auto 0;max-width:640px;opacity:.85}
main{max-width:640px;margin:0 auto;padding:16px}ul{list-style:none;padding:0;margin:0 0 24px}
li{border-bottom:1px solid #8884;padding:10px 0}label{display:flex;gap:12px;align-items:center}
input{width:22px;height:22px;accent-color:var(--a)}a{color:inherit}
.bring{margin:8px 0 24px;min-height:48px}.fallback{display:inline-block;padding:12px 18px;border-radius:8px;background:#4faba2;color:#fff;text-decoration:none}
h2{font-size:20px;margin:28px 0 8px}.karte a{display:block;padding:12px 0;border-bottom:1px solid #8884;text-decoration:none}
small{opacity:.7}"""


def esc(s):
    return html.escape(str(s), quote=True)


def bring_block(url, base, req):
    deeplink = ("https://api.getbring.com/rest/bringrecipes/deeplink?"
                + urllib.parse.urlencode({"url": url, "source": "web",
                                          "baseQuantity": base, "requestedQuantity": req}))
    return f"""<div class="bring">
<div data-bring-import="{esc(url)}" data-bring-language="de" data-bring-theme="light"
     data-bring-base-quantity="{base}" data-bring-requested-quantity="{req}" style="display:none">
  <a href="https://www.getbring.com">Bring! Einkaufsliste App f&uuml;r iPhone und Android</a>
</div>
<noscript><a class="fallback" href="{esc(deeplink)}">In Bring! übernehmen</a></noscript>
</div>
<p><small>Kein Button zu sehen? <a href="{esc(deeplink)}">Direkt in Bring! übernehmen</a></small></p>"""


def seite(rel, titel, untertitel, zutaten, portionen, zurueck="../../index.html"):
    url = BASE_URL + rel
    bild = BASE_URL + "assets/liste.png"
    items = "\n".join(
        f'<li><label><input type="checkbox"> {esc(z)}</label></li>' for z in zutaten)
    ld = {
        "@context": "https://schema.org",
        "@type": "Recipe",
        "name": titel,
        "description": untertitel,
        "image": [bild],
        "author": {"@type": "Person", "name": "Essensplan"},
        "recipeYield": str(portionen),
        "recipeIngredient": list(zutaten),
        "recipeInstructions": [{"@type": "HowToStep", "text": "Zutaten einkaufen und nach Rezept zubereiten."}],
    }
    ld_json = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(titel)}</title>
<meta name="description" content="{esc(untertitel)}">
<meta property="og:image" content="{esc(bild)}">
<script type="application/ld+json">{ld_json}</script>
<style>{CSS}</style>
<script async src="https://platform.getbring.com/widgets/import.js"></script>
</head><body>
<header><h1>{esc(titel)}</h1><p>{esc(untertitel)}</p></header>
<main>
{bring_block(url, portionen, portionen)}
<ul>
{items}
</ul>
<p><a href="{zurueck}">← Alle Listen</a></p>
</main>
</body></html>
"""


def main():
    eintraege = {"listen": {}, "rezepte": []}

    for f in sorted((DATEN / "listen").glob("*/*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        woche = f.parent.name
        rel = f"listen/{woche}/{f.stem}.html"
        unter = " · ".join(x for x in [d.get("markt"), d.get("zeitraum")] if x)
        out = ROOT / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        # Einkaufslisten: Menge 1 = keine Umrechnung in Bring!
        out.write_text(seite(rel, "Einkauf " + d["titel"], unter, d["zutaten"], 1), encoding="utf-8")
        eintraege["listen"].setdefault(woche, []).append((d["titel"], rel))

    for f in sorted((DATEN / "rezepte").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        rel = f"rezepte/{f.stem}.html"
        out = ROOT / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        p = int(d.get("portionen") or 4)
        out.write_text(seite(rel, d["titel"], f"Zutaten für {p} Portionen", d["zutaten"], p,
                             zurueck="../index.html"), encoding="utf-8")
        eintraege["rezepte"].append((d["titel"], rel))

    teile = []
    for woche in sorted(eintraege["listen"], reverse=True):
        links = "".join(f'<a href="{rel}">{esc(t)}</a>' for t, rel in eintraege["listen"][woche])
        teile.append(f'<h2>{esc(woche.replace("-", " "))}</h2><div class="karte">{links}</div>')
    if eintraege["rezepte"]:
        links = "".join(f'<a href="{rel}">{esc(t)}</a>' for t, rel in sorted(eintraege["rezepte"]))
        teile.append(f'<h2>Rezepte</h2><div class="karte">{links}</div>')
    (ROOT / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Einkaufslisten</title><style>{CSS}</style></head><body>
<header><h1>Einkaufslisten für Bring!</h1><p>Liste öffnen, dann „In Bring! übernehmen“ tippen.</p></header>
<main>{''.join(teile)}</main></body></html>
""", encoding="utf-8")
    print("fertig:", sum(len(v) for v in eintraege["listen"].values()), "Listen,",
          len(eintraege["rezepte"]), "Rezepte")


if __name__ == "__main__":
    main()
