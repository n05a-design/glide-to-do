# Probedaten

Stand 24.12.2026 · Glide 1.4.1 · Aufgabenformat der App 27 · Vorlagen 2

Der [Showcase „Stadtlicht“](Showcase/README.md) ist eine Fotoreise durch sieben Städte: 24 bearbeitbare Dokumente mit Reiseplan, Reiseführer, Reisetagebuch, Galerie mit 14 eigenen Fotos des Inhabers, drei Pinnwänden mit Bereichen und beschrifteten Verbindungen, Vorlagen und JSON-Canvas-Export. Die [englische Fassung „City Light“](Showcase/en/README.md) liegt in `Showcase/en`. Die Starter halten den Bestand im eigenen Arbeitsordner `Arbeitsstand-Stadtlicht` bzw. `Workspace-City-Light`.

## Weitere Probebestände (Quelle im Repository)

| Bestand | Ort | Erzeuger |
|---|---|---|
| Rundgang (je eine Liste, Notiz, Seite mit Bildern, Zeichnung) | `01_Repository/Glide/tests/fixtures/beispiele/glide_rundgang.glidebackup` | `tests/tools/rundgang.py` |
| Funktionsvorschau (künstliche Arbeitslisten, alle Punktarten) | `…/beispiele/glide_beispieldaten.glidebackup` | `tests/tools/beispieldaten.py` |
| Releaseplanung der aktuellen Quellversion | `…/beispiele/glide_releaseplanung_1.3.1.glidebackup` | `tests/tools/releasedaten.py` |
| Praxisvorlagen | `01_Repository/Glide/src/glide/resources/templates/glide_vorlagen.glidetemplates` | `tests/tools/vorlagendaten.py` |

Über **Datei → Listen/Ordner hinzufügen …** ergänzen sie einen Bestand; Vorlagen über den Vorlagendialog. Anleitung: [Vorlagen in der Praxis](../01_Repository/Glide/docs/27_VORLAGEN_PRAXISANLEITUNG.md). Die bis 02.10.2026 hier liegenden Nutzerkopien von 3.30.0 und das Archiv älterer Fassungen sind gelöscht; Vorfassungen trägt Git.

## Umgang mit echten Daten

Alle Dateien sind künstlich und enthalten keine echten Personen-, Kunden- oder Objektdaten. Backups behalten beim Import ihre konkreten Termine; ein am Erzeugungstag fälliger Punkt ist später überfällig. Zum Ausprobieren eine getrennte Ablage (`GLIDE_DATA_DIR`) oder den Starter verwenden: Das Wiederherstellen eines App-Backups **ersetzt** den vorhandenen Bestand.
