# GLIDE – PHASE III
## C – Framework Checkpoint Format 2 & Ecosystem Compatibility

**Repository:** https://github.com/n05a-design/glide-to-do
**Owner-Freigabe:** Format 2 mit Altkennungs-Verifikation
**Rolle:** Framework- und Provenienz-Verantwortlicher

### 1. Bestehenden Prototyp übernehmen

Verbindliche Grundlage:

Commit `699ca518` (vollständige SHA anhand des vorhandenen Bundles verifizieren).

Ablage:

`checkpoint-werkzeug-2026-12-05`

Die alternative kanonische Windows-Sortierung aus der Codebasis-Recherche wird nicht übernommen.

### 2. Checkpoint-Format 2 produktionsreif machen

Neue Checkpoints verwenden:

- `version: 2`
- `manifest_order: posix-path-codepoint`
- Relative POSIX-Pfade.
- Plattformunabhängige Zeichenkettensortierung.
- Deterministische Snapshot-Kennungen.
- Unveränderte fachliche Integritätsprüfung.

Historische Version-1-Checkpoints müssen weiterhin anhand ihrer ursprünglichen Manifestreihenfolge verifizierbar bleiben.

Historische Kennungen:

- E07: `75ec9e4f27811ea0…`
- Folgeprojekte: `8a63d166a5f9ce85…`

Neue Vergleichskennungen:

- `93bd1124` → `6832d61d…`
- `e9508757` → `66dd7152…`

Keine historischen Manifestdateien oder Checkpoints nachträglich verändern.

### 3. Integritätsprüfung härten

Ergänze Negativtests für:

- Unbekannte Formatversionen.
- Fehlendes manifest_order in Format 2.
- Unzulässige Version-/Reihenfolgekombinationen.
- Manipulierte Reihenfolgen.
- Fehlende und zusätzliche Dateien.
- Inhaltsänderungen.
- Mehrdeutige Pfade.
- Unicode und Groß-/Kleinschreibung.

Unbekannte oder nicht unterstützte Formate müssen zuverlässig abgewiesen werden.

### 4. Python-3.11-Kompatibilität

Übernimm die vorbereitete Importprobe für Shell und Bento.

Die verpflichtende Kompatibilitätsprüfung muss mit einem echten Python-3.11-Interpreter erfolgen.

Python 3.12 oder 3.13 genügt nicht als Ersatznachweis.

Erhalte:

- Importprobe sämtlicher Framework-Module.
- Historische Rot-Gegenprobe auf `93bd1124`.
- Fehler bei fehlendem Pflichtinterpreter.
- Saubere Trennung von Importierbarkeit und nativer Tk-Laufzeit.

Stimme die Workflow-Integration mit Auftrag B ab.

### 5. Framework-Provenienz korrigieren

Dokumentiere eindeutig:

- Historischer E07-Checkpoint.
- Tatsächlich von STEPS und Chess & Chains adoptierter Checkpoint `8a63d166…`.
- Quellcommit `e9508757`.
- Historische Shell-, Bento- und Systemversionen.

Keine nachträgliche Umdeutung von E07.

### 6. Upstream-Blocker beseitigen

Korrigiere den Glide-internen relativen QA-Link in `BENTO_DESIGN_CONTRACT.md`, der die Linkprüfung der Folgeprojekte fehlschlagen lässt.

Prüfe alle vergleichbaren Framework-Verweise.

Bereite eine sichere Korrektur des Hostscans von shell_uebernehmen.py vor:

- UTF-8-BOM korrekt verarbeiten.
- Kontrollierte Scan-Grenzen.
- Archiv- und Nichtproduktdateien nachvollziehbar behandeln.
- Keine pauschale Umgehung durch --ersetzen.

Erweitere die Schnittstellenprüfung in einem eigenen Schnitt um Bento und dokumentierbare Verhaltensänderungen.

### 7. Neuer Framework-Checkpoint

Noch keinen endgültigen Ecosystem-Checkpoint erzeugen, solange die freigegebenen Produkt-, DPI- und Bento-Korrekturen nicht integriert und vollständig geprüft sind.

Der spätere Checkpoint muss aus einem unveränderlichen Commit mit dokumentiertem Prüfstand entstehen.

Die Übernahme in STEPS und Chess & Chains wird separat beauftragt.

### 8. Abschluss

Liefere:

- Implementierten Format-2-Vertrag.
- Native Windows-, macOS- und Linux-Nachweise, soweit verfügbar.
- Verifizierte historische Kennungen.
- Python-3.11-Prüfbericht.
- Aktualisierte Framework-Dokumentation.
- Consumer-Kompatibilitätsmatrix.
- OneDrive-Patches und Nachweise.
- 22-Punkte-Abschlussprüfung.

Keine eigenständige Änderung der Folgeprojekte oder Veröffentlichung eines neuen Checkpoints.
