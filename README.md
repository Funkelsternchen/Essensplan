# Essensplan – Einkaufslisten für Bring!

Statische Seiten für GitHub Pages: https://funkelsternchen.github.io/Essensplan/

Jede Liste und jedes Rezept ist als schema.org/Recipe ausgezeichnet und hat den
Bring!-Import-Button (Bring! Web-to-App-Integration). Auf dem Handy die Seite öffnen,
„In Bring! übernehmen“ tippen, fertig.

## Neue Woche

1. Pro Liste eine Datei `daten/listen/<JAHR>-KW<NN>/<fuer>-<markt>.json` anlegen:
   ```json
   {"titel": "Wir – Lidl", "fuer": "Wir", "markt": "Lidl",
    "zeitraum": "28.12.–3.1.", "zutaten": ["500 g Hackfleisch gemischt", "1 Netz Zwiebeln"]}
   ```
   Zutaten im Format „Menge Einheit Artikel“. Nur echte Angebotspreise in Klammern dahinter,
   z. B. „600 g Hähnchenbrustfilet (Angebot 4,99 €)“. Bring! zeigt sie dann unter dem Artikel an.
2. `python3 tools/build.py` ausführen (erzeugt `listen/…` und `index.html`).
3. Committen und auf `main` pushen.

## Rezept aus der Rezept-Datenbank

```
python3 tools/rezept_import.py pfad/zur/rezept_datenbank.md "Rezeptname"
python3 tools/build.py
```

Übernommen werden nur Titel, Portionen und Zutaten. Bring! rechnet die Mengen
auf die gewünschte Portionenzahl um.
