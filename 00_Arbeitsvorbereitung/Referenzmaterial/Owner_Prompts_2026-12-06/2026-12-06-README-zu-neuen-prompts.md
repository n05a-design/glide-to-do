# Glide – Phase III: Agentenaufträge

**Entscheidungsstand:** 06.12.2026 · **Ziel:** Glide 1.3.0

Dieses Paket enthält die sechs Entwicklungsaufträge A–F und den gemeinsamen Entwicklungs- und Integrationsvertrag aus der Owner-Freigabe vom 06.12.2026. Alle Dateien sind UTF-8-Markdown.

## Verwendung

Jedem Agenten den gemeinsamen Vertrag `00_Gemeinsamer_Entwicklungsvertrag.md` und den jeweils zugewiesenen Auftrag übergeben. Die Agentenzuordnung kann bei einem Nutzungslimit gewechselt werden; die Zuständigkeit für den Auftrag bleibt unverändert. Die Dateien in der zentralen OneDrive-Projektablage sichern.

| Auftrag | Agent | Datei |
|---|---|---|
| A – Integration und OneDrive | GitHub Copilot lokal | [A_Integration_OneDrive_Copilot.md](A_Integration_OneDrive_Copilot.md) |
| B – CI Engineering | Claude Code | [B_CI_Engineering_Claude.md](B_CI_Engineering_Claude.md) |
| C – Framework Engineering | Claude Code | [C_Framework_Checkpoint_Claude.md](C_Framework_Checkpoint_Claude.md) |
| D – Product Integrity | Codex | [D_Product_Integrity_Codex.md](D_Product_Integrity_Codex.md) |
| E – Design System | GitHub Copilot lokal | [E_Design_DPI_About_Copilot.md](E_Design_DPI_About_Copilot.md) |
| F – Architecture Engineering | Codex | [F_Architecture_WA39_WA50_Codex.md](F_Architecture_WA39_WA50_Codex.md) |
| Gemeinsamer Vertrag | Alle Agenten | [00_Gemeinsamer_Entwicklungsvertrag.md](00_Gemeinsamer_Entwicklungsvertrag.md) |

## Verbindliche Owner-Entscheidungen

1. Merge-Tor: freigegeben.
2. CI-Parallelisierung unabhängiger Plattformjobs: freigegeben.
3. Checkpoint-Format 2 mit Altkennungs-Verifikation.
4. D32: Option A – skalierungsabhängig.
5. About-Dialog: MPL-2.0 im Produkt wiederherstellen.
6. Produktionsrunde: freigegeben.
7. Architekturentwicklung: freigegeben.

## Integrationsreihenfolge

A beginnt mit der OneDrive- und Patch-Inventur, dem aktuellen GitHub-Abgleich sowie der Konsolidierung von PR #217 und #218. B und C können nach Abstimmung mit A parallel beginnen. D bereitet die Produktfehlerkorrekturen vor. E bearbeitet DPI und About; F bereitet die Architektur-Patches vor. Produktive Auslagerungen in F erfolgen erst nach den jeweils relevanten Korrekturen aus D. E und F koordinieren Eingriffe in die Oberfläche. Vor einem neuen Ecosystem-Checkpoint muss der konsolidierte Stand einschließlich Shell/Bento vollständig geprüft sein.

| Bereich | Federführung | Abstimmung |
|---|---|---|
| GitHub-Workflows | B | A, C |
| framework_checkpoint.py | C | B |
| shell_uebernehmen.py | C | A |
| ai_workspace.py, Backup und Persistenz | D | F |
| Shell-Geometrieverträge | E | C |
| Bento-Komponenten | D/E | C |
| home_info_tiles.py | F | E |
| app.pyw | Je Integrationsschnitt | A koordiniert |
| Systemregister, Versionen, führende Dokumente | A | Alle |
| Python-Lieferabgleich | A | D, E, F |

## Grenzen

Die Aufträge genehmigen keine ungeprüften Merges oder Releases. Die konkrete administrative Ruleset-Aktivierung benötigt eine gesonderte Freigabe. Die interne Parallelisierung zeitkritischer Vollprüfungssuiten, neue visuelle Accessibility-Varianten, der endgültige Ecosystem-Checkpoint und die produktive Übernahme in STEPS und Chess & Chains sind noch nicht freigegeben. P08 bleibt blockiert, PDF-Fail-close unverändert, M15 deaktiviert.

## Stand und redaktioneller Hinweis

Die GitHub-Referenzen entsprechen dem zuletzt in der Unterhaltung geprüften Stand. Vor Arbeitsbeginn ist ein erneuter Abgleich erforderlich. In Auftrag C wird der belegte Kurzcommit `699ca518` verwendet; die vollständige SHA muss aus dem vorhandenen Bundle verifiziert werden. Gegenüber den vorherigen Aufträgen wurden keine zusätzlichen Owner-Freigaben erteilt.
