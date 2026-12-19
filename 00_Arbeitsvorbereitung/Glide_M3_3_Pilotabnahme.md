# Glide M3.3 – Abnahmeumgebung Pilot Schnellerfassung (macOS und Windows)

Stand: 19.12.2026 · Glide 1.3.1, System V1.140.0 · Zweck: kompakte, wiederholbare Abnahme der Schnellerfassung durch den Inhaber. **Es wurden nur die Zeilen als „gemessen“ eingetragen, die auf dem verfügbaren Mac tatsächlich gelaufen sind. Alles andere ist offen** und darf erst nach einem echten Lauf auf der jeweiligen Plattform abgehakt werden.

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

## Entscheidung des Inhabers

Abnahme Pilot: ☐ ja ☐ ja mit Auflagen ☐ nein · Datum, Plattform, Notizen: ________________

Ohne diese Abnahme bleibt M3.4 (Ausrollen auf weitere Ansichten) gesperrt.
