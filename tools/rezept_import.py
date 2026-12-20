#!/usr/bin/env python3
"""Holt ein Rezept aus der Rezept-Datenbank (Markdown) und legt es als
daten/rezepte/<name>.json ab. Übernommen werden nur Titel, Portionen und
Zutaten (keine Zubereitung), weil Bring! nur die Zutaten braucht.

  python3 tools/rezept_import.py <pfad/zur/rezept_datenbank.md> "Rezeptname" [...]
  python3 tools/build.py
"""
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent


def slug(s):
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:80]


def rezepte(md):
    for block in re.split(r"^## ", md, flags=re.M)[1:]:
        titel, _, rest = block.partition("\n")
        m = re.search(r"\*\*Portionen:\*\*\s*(\d+)", rest)
        zut = re.search(r"^### Zutaten\s*$(.*?)(?=^### |\Z)", rest, flags=re.M | re.S)
        zutaten = []
        if zut:
            for line in zut.group(1).splitlines():
                line = line.strip()
                if line.startswith("* ") and not line.startswith("* **"):
                    zutaten.append(line[2:].strip())
        yield titel.strip(), int(m.group(1)) if m else 4, zutaten


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    md = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    alle = list(rezepte(md))
    for name in sys.argv[2:]:
        treffer = [r for r in alle if r[0].lower() == name.lower()] or \
                  [r for r in alle if name.lower() in r[0].lower()]
        if len(treffer) != 1:
            print(f"'{name}': {len(treffer)} Treffer", [t[0] for t in treffer][:10])
            continue
        titel, portionen, zutaten = treffer[0]
        out = ROOT / "daten" / "rezepte" / f"{slug(titel)}.json"
        out.write_text(json.dumps({"titel": titel, "portionen": portionen, "zutaten": zutaten},
                                  ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("gespeichert:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
