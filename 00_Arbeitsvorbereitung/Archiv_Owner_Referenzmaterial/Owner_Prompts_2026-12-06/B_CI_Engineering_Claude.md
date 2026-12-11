# GLIDE – PHASE III
## B – CI Engineering, Merge Gate & Test Acceleration

**Repository:** https://github.com/n05a-design/glide-to-do
**Owner-Freigabe:** Erteilt am 06.12.2026
**Rolle:** CI- und Workflow-Verantwortlicher

### 1. Verbindlicher Auftrag

Das Merge-Tor und die Parallelisierung der unabhängigen Linux- und Windows-Prüfjobs sind freigegeben.

Entwickle die vorhandenen Prototypen weiter. Keine erneute Implementierung bereits vorhandener Lösungen.

### 2. Merge-Tor integrieren

Grundlage:

- Commit `b3343967`.
- Bericht und Bundle unter `merge-tor-2026-12-05`.

Übernimm den Sammeljob „Merge-Tor (Vollmatrix)“.

Anforderungen:

- Ausführung mit `always()`.
- Vollständige Erfassung sämtlicher Pflichtjobs.
- Fehler, Abbruch, fehlende Ergebnisse und unerwartete Skips führen zu einem roten Tor.
- Skips ausschließlich bei ausdrücklich dokumentierten zulässigen Bedingungen.
- Keine stillschweigende Akzeptanz unbekannter Jobzustände.

Integriere den nativen macOS-Paketbau über `workflow_call` in die vorgesehene Prüfmatrix.

Linux, Windows und macOS müssen denselben Integrationsstand prüfen.

Erhalte die regulären Push-, PR-, manuellen und Release-Workflow-Verträge.

Verhindere die unbeabsichtigte Ausführung optionaler Kompaktfokus- oder UI-Nachtests bei wiederverwendbaren Workflows.

### 3. Merge-Tor validieren

Führe die vorbereiteten Prüfungen P1–P4 aus:

- Regulärer Doku-PR.
- Absichtlich fehlschlagender Pflichtjob.
- Unerwartet übersprungener Pflichtjob.
- Abgebrochener Pflichtjob.

Ergänze Gegenproben für fehlende needs und nicht erfasste Pflichtjobs.

Verwende isolierte Prüfbranches. Mutationen dürfen niemals nach Main gelangen.

actionlint, Workflowtests und bestehende Mutationsgegenproben müssen weiterhin grün sein.

### 4. GitHub-Ruleset vorbereiten

Das zuletzt eingesehene Ruleset `basic` enthält keine verpflichtenden CI-Statuschecks.

Bereite nach erfolgreicher Torvalidierung folgende Pflichtchecks vor:

- Merge-Tor (Vollmatrix).
- Dokumentation, YAML und Stand.
- Verlässlicher CodeQL-Abschlusscheck.

Prüfe den tatsächlich verwendeten CodeQL-Modus und stabile Check-Namen.

Neutral, skipped, cancelled und pending dürfen nicht als bestandene Pflichtprüfung interpretiert werden, soweit sie nicht ausdrücklich Bestandteil eines zulässigen Vertrags sind.

Berücksichtige aktuelle Main-Basis, Reviews und Bypass-Berechtigungen.

Die konkrete Ruleset-Aktivierung mit dem Integrationsverantwortlichen abstimmen. Vor Änderung der administrativen Repository-Sicherheitseinstellungen eine gesonderte Freigabe des konkreten Regelwerks einholen.

### 5. CI-Parallelisierung umsetzen

Die Owner-Freigabe gilt für unabhängige Plattformjobs.

Linux- und Windows-Vollprüfung sollen nach erfolgreicher Grundstufe gleichzeitig auf getrennten Runnern starten können.

Passe den Workflow-Graph entsprechend an.

Erhalte:

- Abhängigkeiten der Windows-Paketierung.
- Pflichtjob-Erfassung.
- Reproduzierbarkeit.
- Abbruchverhalten.
- Ergebniszuordnung zum exakten Commit.

Ausgangsmessung:

- Linux: ungefähr 33 Minuten.
- Windows: ungefähr 76 Minuten.
- Bisher seriell: rund 109 Minuten.
- Potenzielle parallele Wandzeit: rund 76 Minuten.

Miss den tatsächlichen Gewinn auf GitHub.

Dokumentiere auch zusätzliche Runner-Minuten bei fehlgeschlagenen PRs.

### 6. Checked-Hash-Bytecode-Cache

Verwende den vorbereiteten Patch 0001 aus der Codebasis-Optimierung.

Geprüfter Ansatz:

- Vorberechneter Checked-Hash-Bytecode.
- Cache außerhalb des Repositories.
- Isolierter Cache pro Prüflauf.
- Änderungsnachweis auch bei gleicher Größe und mtime.

Gemeldet:

- test_mutationsreste: 129 → 61 Sekunden.
- Laden von app.pyw: 1,3 → 0,05 Sekunden.

Prüfe eine kontrollierte Erweiterung auf:

- pruefen.py
- ci_grundstufe.py
- pruefablauf.py
- linux_gegenproben.py

Die bestehende Prüfung auf unzulässige Bytecode-Dateien im Projekt bleibt wirksam.

Kein Cache darf die Aussagekraft von Rot-/Grün-Gegenproben beeinträchtigen.

### 7. Weitere Testoptimierungen

Stimme PR #218 mit Auftrag A ab.

Bereite Unit-Sharding mit vollständiger Zusammenführung der Testergebnisse vor.

Jeder Test muss exakt einmal pro vorgesehener Laufvariante ausgeführt werden.

Interne Parallelisierung zeitkritischer GUI- und Leistungssuiten bleibt außerhalb der aktuellen Freigabe.

Der Druck-Tempoquotient 1,10 und alle bisherigen Grenzwerte bleiben unverändert.

### 8. Integration

Arbeite in getrennten Integrationsschnitten:

B1 – Merge-Tor.
B2 – Plattformparallelisierung.
B3 – Checked-Hash-Cache.
B4 – weitere abgesicherte Unit-Testoptimierungen.

Keine produktiven Änderungen an src/glide.

### 9. Abschluss

Liefere:

- Workflow-Diffs.
- Vollständige Negativ-Gegenproben.
- GitHub-Prüfergebnisse.
- Gemessene Wandzeit und Runner-Minuten.
- Vergleich der Testanzahl und Prüfabdeckung.
- Konkrete Ruleset-Konfiguration.
- Aktualisierte QA- und Agentenverträge.
- OneDrive-Nachweise.
- 22-Punkte-Abschlussprüfung.

Keine eigenständigen Merges oder Releases.
