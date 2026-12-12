# GLIDE – PHASE III
## A – Integration Management & Persistent Project Integrity

**Repository:** https://github.com/n05a-design/glide-to-do
**Ziel:** Glide 1.3.0
**Owner-Freigaben:** 06.12.2026
**Rolle:** Zentraler Integrationsverantwortlicher

### 1. Auftrag

Koordiniere die Zusammenführung aller bereits erarbeiteten Claude- und Codex-Ergebnisse. Du bist verantwortlich für den konsistenten Gesamtstand, die zentrale Projektablage und die Abstimmung zwischen den Entwicklungsagenten.

### 2. OneDrive vollständig konsolidieren

Ermittle die tatsächlich verwendete zentrale OneDrive-Projektablage.

Bekannter Pfad:

`~/Library/CloudStorage/OneDrive-Persönlich/Github/glide-to-do/`

Sichere alle dauerhaft relevanten Ergebnisse aus Cloud-Sitzungen, lokalen Worktrees und Agenten-Arbeitsverzeichnissen:

- Berichte und Rohmessungen.
- Git-Bundles und Patches.
- Lokale und unveröffentlichte Commits.
- Screenshots und QA-Nachweise.
- Entwicklungsaufträge und Owner-Entscheidungen.
- Architektur- und Framework-Prototypen.

Erstelle ein vollständiges Integrationsregister mit Basiscommit, Zielcommit, Ablagepfad, Prüfergebnis, Abhängigkeiten und Integrationsstatus.

Prüfe übernommene Dateien mittels SHA-256.

Nicht erreichbare Cloud-Dateien als konkreten Fehlbestand dokumentieren. Keine erfolgreiche Sicherung behaupten, wenn die Dateien fehlen.

### 3. Aktuellen GitHub-Abgleich durchführen

Letzter bekannter Stand:

- Main: `2d848ba9`, plattformübergreifend grün.
- PR #216: gemergt.
- PR #217: offen, veraltete Basis und Konflikte.
- PR #218: offen, Head `2595d736`, Linux und Grundstufe grün, Windows zuletzt laufend.

Ermittle den tatsächlichen aktuellen Stand.

### 4. PR #218 abschließen

Übernimm den bereits erteilten Review-Nachlauf:

- Inhaltsbasierte AST-Cache-Invalidierung oder nachweislich unveränderlicher Prüfquellstand.
- Timeout für Bereitschaftssignale.
- Garantierte Kindprozessbereinigung.
- Unabhängigkeit der Testsuiten.
- Vergleichbare Laufzeitmessungen.
- Aussagekräftige Negativ-Gegenproben.

Die Optimierung bleibt auf die Testinfrastruktur beschränkt.

### 5. PR #217 konsolidieren

Übernimm die noch fehlenden Verbesserungen von T323/T325 auf Grundlage des aktuellen Main:

- Erkennung eines nicht abgeschlossenen Layoutumbruchs.
- Prüfung zulässiger Langtextkürzungen.
- Negativ-Gegenproben.

Der bisherige Test auf vollständige Gleichheit von lstat/fstat einschließlich ctime wird nicht übernommen.

Erhalte den bereits integrierten SHA-256-Sicherheitsvertrag aus #216.

Doppelte Diagnosen und Dokumentationsänderungen vermeiden.

Bereite nach erfolgreicher Übernahme die Schließung des überholten PRs vor.

### 6. Vorhandene Dokumentationspakete integrieren

Prüfe insbesondere:

- `a7c75e5` – QA-Nachtrag.
- `4fcc1dc` – DE/EN-Handbuch.
- `29d91030` – K1-Versionsbereinigung.
- `0430b55b` – P1/P2-Konsolidierung.
- `3d80123` – Testcode-Bereinigung.

Bereits integrierte Inhalte nicht duplizieren.

Ältere Dokumentationsstände nicht über neuere Produktentscheidungen kopieren.

### 7. Owner-Entscheidungen dauerhaft verankern

Dokumentiere die Freigaben:

1. Merge-Tor.
2. CI-Parallelisierung.
3. Checkpoint-Format 2 mit Altkennungs-Verifikation.
4. D32 Option A.
5. Wiederherstellung der MPL-2.0-Angabe.
6. Produktionsrunde.
7. WA-39-/WA-50-Architekturentwicklung.

Verwende die vorhandene Entscheidungsnummerierung. Keine eigenständige Vergabe kollidierender D-Nummern.

Aktualisiere die führende Übergabe, das Phase-III-Register, den Entwicklungsplan und die Dokumentenpflegematrix.

### 8. Koordination der Agenten

Führe eine Dateizuständigkeitsmatrix für die Aufträge B–F.

Kein paralleler Eingriff in dieselben Dateien ohne ausdrückliche Abstimmung.

Insbesondere Systemregister, CHANGELOG, Lieferabgleich und Versionsanhebungen zentral koordinieren.

### 9. Abschluss

Liefere:

- Aktuellen GitHub-Stand.
- Integrationsregister.
- OneDrive-Nachweisregister.
- Fehlende Cloud-Artefakte.
- PR- und Konfliktstatus.
- Konsolidierte Versionsmatrix.
- Verbindliche nächste Integrationsreihenfolge.
- 22-Punkte-Abschlussprüfung.

Reguläre Pushes und Draft-PRs für freigegebene Entwicklungsaufträge vorbereiten beziehungsweise innerhalb bestehender Push-Freigaben durchführen.

Kein eigenständiger Merge, Force-Push, Tag oder Release.

Beginne unmittelbar mit der Sicherung der vorhandenen Arbeitsergebnisse und dem GitHub-Abgleich.
