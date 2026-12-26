# Glide M3.3 – Abnahmeumgebung Pilot Schnellerfassung (macOS und Windows)

Stand: 26.12.2026 · Glide 1.4.2, System V1.141.37 · Zweck: kompakte, wiederholbare Abnahme der Schnellerfassung durch den Inhaber. **Es wurden nur die Zeilen als „gemessen“ eingetragen, die auf dem verfügbaren Mac tatsächlich gelaufen sind. Alles andere ist offen** und darf erst nach einem echten Lauf auf der jeweiligen Plattform abgehakt werden.

## Vorbereitung (beide Plattformen)

1. Aktuellen Entwicklungsstand der Quelle bereitstellen (lokaler Schnitt, nicht veröffentlicht).
2. Isolierte, synthetische Ablage verwenden: `GLIDE_DATA_DIR=<leerer Ordner>`; keine Echtdaten.
3. Messungen und Aufnahmen erzeugen (Python 3.14 mit Tk 9.1):

```bash
python3 tests/tools/pilot_geometrie.py --out <ordner>/geometrie --bild
python3 tests/tools/pilot_geometrie.py --out <ordner>/zustaende --bild --zustaende
python3 tests/tools/pilot_geometrie.py --out <ordner>/skala15 --bild --zustaende --skalierung 1.5
python3 tests/tools/pilot_geometrie.py --out <ordner>/skala20 --bild --zustaende --skalierung 2.0
```

`--bild` nutzt `screencapture` und funktioniert nur unter macOS; unter Windows entstehen die JSON-Messungen, die Bilder nimmt der Prüfer manuell auf (Schnellerfassung per Tastenkürzel öffnen).

## Prüfmatrix

| Prüfpunkt | macOS (Mac des Entwicklers) | macOS (Sichtabnahme Inhaber) | Windows (Sichtabnahme / Lauf) |
|---|---|---|---|
| Normale Skalierung, DE hell | gemessen (Geometrie + Aufnahme) | offen | offen |
| DE/EN, hell/dunkel (sechs Bedingungen) | gemessen | offen | offen |
| Schriftstufe mittel/groß | gemessen | offen | offen |
| Echte Anzeigeskalierung 150 % / 200 % | nicht verfügbar (Retina feste Punktskalierung); nur **simuliert** über `tk scaling` ×1,5/×2,0: gemessen | — | **offen** (Windows-Einstellung Anzeige → Skalierung, danach Messlauf wiederholen) |
| Kleinfenster 500 × 400 mit Bildlauf | gemessen | offen | offen |
| Dynamische Größenänderung (verkleinern/vergrößern) | gemessen | offen | offen |
| Tastatur: Tab/Umschalt+Tab, Return, Strg/Cmd+Return, Esc | Fokusreihenfolge gemessen, Tasten im Test geprüft | offen | offen |
| Fokusindikator sichtbar auf jedem Feld | Aufnahme vorhanden, nicht durch Inhaber bestätigt | offen | offen |
| Fehler- und Bestätigungsmeldung sichtbar | gemessen (Fehler), Bestätigung im Test geprüft | offen | offen |
| Screenreader (VoiceOver / NVDA) | nicht geprüft | offen | offen |

## Abruf und Start der Prüfstände (Entwicklungsbranch, nicht veröffentlicht)

Branch `claude/glide-m3-design-system-pilot` im Repository `n05a-design/glide-to-do` (Draft-PR, **nicht zum Merge freigegeben**). Immer ein **leeres, eigenes Datenverzeichnis** verwenden; keine Echtdaten.

**macOS (Bash/Zsh):**

```bash
git fetch origin claude/glide-m3-design-system-pilot
git switch --detach origin/claude/glide-m3-design-system-pilot
GLIDE_DATA_DIR="$(mktemp -d)" python3 01_Repository/Glide/src/glide/app.pyw
```

**Windows (PowerShell, Python 3.14 mit Tk 9.1):**

```powershell
git fetch origin claude/glide-m3-design-system-pilot
git switch --detach origin/claude/glide-m3-design-system-pilot
$env:GLIDE_DATA_DIR = Join-Path $env:TEMP "glide-abnahme-daten"
New-Item -ItemType Directory -Force $env:GLIDE_DATA_DIR | Out-Null
python 01_Repository\Glide\src\glide\app.pyw
```

Schnellerfassung öffnen (Kopfzeilen-Schaltfläche oder Tastenkürzel laut Handbuch). Für die Vergleichsansicht „vorher“ denselben Ablauf mit `git switch --detach origin/main` wiederholen (Main enthält den Pilot nicht). Messung unter Windows: `python 01_Repository\Glide\tests\tools\pilot_geometrie.py --out <Ordner> --zustaende` (JSON; Bilder manuell).

## Persönliche Abnahme – Punkte (Inhaber)

Je Punkt „vorher/nachher“ (Main gegen Entwicklungsbranch), Deutsch und Englisch, hell und dunkel:

1. Schnellerfassung öffnen und schließen; Titel, Liste, Fälligkeit, Beschreibung; Textachsen links bündig.
2. Formularabstände und Typografie (Titel, Beschriftungen, Hinweise): ruhiger und gleichmäßig? (Sichtfrage, nicht aus Zahlen abzuleiten)
3. Tastatur: Tab/Umschalt+Tab durch alle Felder; Return erfasst; Strg/Cmd+Return; Esc bricht ab; Fokusrahmen auf jedem Feld erkennbar.
4. Fenster auf **500 × 400** verkleinern: Bildlauf erscheint, Aktionsleiste bleibt fest sichtbar, Option „Danach eine weitere Aufgabe erfassen“ und Meldungszeile erreichbar; wieder vergrößern → Bildlaufleiste verschwindet.
5. Fehlerzustand (ungültiges Datum) und Bestätigung (Aufgabe gespeichert bei „Danach …“): Meldung sichtbar, Felder bleiben erhalten.
6. Wiederholte Erfassung mit gesetzter Option: mehrere Aufgaben nacheinander, Fokus kehrt ins Titelfeld zurück.

**Nur Windows, mit echter Anzeigeskalierung** (Einstellungen → System → Anzeige → Skalierung, jeweils neu starten und Punkt 1, 3, 4 wiederholen): **100 %, 125 %, 150 %, 200 %**; Wechsel zwischen Monitoren mit unterschiedlicher Skalierung, soweit vorhanden; Fensterposition/-größe nach Neustart; Windows-Fokusverhalten (Dialog erhält Fokus, Rückkehr zum Hauptfenster). Die auf dem Mac **simulierte** Schriftskalierung (`--skalierung`) ist **keine** Windows-DPI-Prüfung und wird nicht als solche ausgewiesen.

## Entscheidung des Inhabers

Abnahme Pilot: ☐ ja ☐ ja mit Auflagen ☐ nein · Datum, Plattform, Notizen: ________________

Ohne diese Abnahme bleibt M3.4 (Ausrollen auf weitere Ansichten) gesperrt.
