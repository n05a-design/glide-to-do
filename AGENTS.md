# Glide – Einstieg für KI-Agenten (Repository-Wurzel)

Produktarbeit auf dem festgelegten Framework-Stand fortsetzen. Für die Entwicklung gelten [Q1–Q5](01_Repository/Glide/docs/05_QA_TESTPLAN.md#produktentwicklung-und-prüfstufen) nach Risiko. Vollprüfungen bündeln, Pflichtgates erhalten.

**Aktiver Meilenstein.** [Unified Foundation & Daily Driver](00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#unified-foundation--daily-driver) führt die verbindliche Reihenfolge und den nächsten Arbeitsschritt.

Stand 01.01.2027 · Glide 1.4.6 (Entwicklungsstand; veröffentlicht ist die Vorabversion 1.4.5) · Aufgabenformat 27 · Glide-System V1.141.57 · Glide Bento 0.16.2 · Glide Shell 0.27.3

Dünner, agentenneutraler Adapter für Antigravity, Codex, GitHub Copilot, Gemini und andere Werkzeuge, die `AGENTS.md` in der Repository-Wurzel lesen. Er enthält **keine eigenen Regeln**; verbindlich sind die verlinkten Quellen. Claude Code liest zusätzlich [`CLAUDE.md`](CLAUDE.md).

## Verbindliche Quellen (gezielt lesen, nicht das ganze Repository)

1. [`01_Repository/Glide/AGENTS.md`](01_Repository/Glide/AGENTS.md) – Arbeitsregeln, Produktgrenzen, Abschlusskriterium.
2. [`00_Arbeitsvorbereitung/Glide_Uebergabe.md`](00_Arbeitsvorbereitung/Glide_Uebergabe.md) – aktueller Stand; Entscheidungen D01–D125 in [`docs/ARBEITSRICHTUNG.md`](01_Repository/Glide/docs/ARBEITSRICHTUNG.md).
3. [`docs/DOKUMENTENPFLEGE.md`](01_Repository/Glide/docs/DOKUMENTENPFLEGE.md) – führende Quelle je Thema; zusammenführen statt parallel pflegen.
4. **Gestaltung:** [`docs/DESIGN_RICHTLINIEN.md`](01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) ist für jede neue oder angefasste Oberfläche verbindlich.

## Aufgabe → Einstieg

| Aufgabe | Einstieg |
|---|---|
| Arbeit **an** der Glide Shell (`src/glide/glide_shell`, `shell_uebernehmen.py`, T319/T330–T339/T353/T375–T376) | Skill `glide-shell` (`.agents/skills/` bzw. `.claude/skills/`) → [`GLIDE_SHELL_KI_HANDBUCH.md`](01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md) |
| Produktive Startseite in Glide oder Folgeprojekten | [Gemeinsamer Startseitenvertrag](01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md#verbindlicher-startseitenvertrag) und [Integrationsmanifest](01_Repository/Glide/GLIDE_INTEGRATION_MANIFEST.json) |
| Arbeit am **Glide Bento Box System** (`src/glide/glide_bento`, T341–T344/T378–T380) | Skill `glide-bento` (`.agents/skills/` bzw. `.claude/skills/`) → [`GLIDE_BENTO_SYSTEM_KONZEPT.md`](01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md) |
| Shell & Bento in einem **anderen** Projekt nutzen (z. B. STEPS, Chess & Chains) | [`KI_ANLEITUNG_NEUE_PROJEKTE.md`](01_Repository/Glide/src/glide/glide_shell/KI_ANLEITUNG_NEUE_PROJEKTE.md), [`AKTUALISIERUNG.md`](01_Repository/Glide/src/glide/glide_shell/AKTUALISIERUNG.md), Startprompt [`STARTPROMPT_KI.md`](01_Repository/Glide/src/glide/glide_shell/STARTPROMPT_KI.md) |
| Ergebnisse als Glide-Importdatei erzeugen | Produkt-Skill [`01_Repository/Glide/skills/glide-to-do`](01_Repository/Glide/skills/glide-to-do/SKILL.md) – **nicht** für Shell-Entwicklung |
| Gestaltung & Designvertrag | Skill `design-richtlinien` (`.agents/skills/` bzw. `.claude/skills/`) → [`docs/DESIGN_RICHTLINIEN.md`](01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) |
| Daten- und Objektmodell | `.agents/skills/glide-aufbau/SKILL.md` bzw. `.claude/skills/glide-aufbau/SKILL.md` |

## Harte Grenzen

- Die Shell bleibt frei von Glide-Fachlogik (D86, D94–D99; erzwungen durch T319). Kopierte Shell-Dateien in Folgeprojekten nie von Hand ändern.
- Nie echte Nutzerdaten: `GLIDE_DATA_DIR` vor dem Import auf einen temporären Ordner setzen, Werkzeuge mit `python3 -B`, Prüfpfade kurz und außerhalb OneDrive.
- Kein Force-Push, Merge, Tag oder Release ohne ausdrückliche Freigabe; fremde Worktrees nicht verändern.
- Übergabe am Ende einer Sitzung in die bestehende Übergabestruktur (Übergabe, Entwicklungsplan, QA-Bericht), keine parallelen Statusdateien.
- **Dauerhafte 22-Punkte-Abschlussregel (inkl. Cross-Agent Development Synchronisation):** Eine Änderung gilt erst als vollständig, wenn alle tatsächlich betroffenen Aspekte nach [`01_Repository/Glide/AGENTS.md`](01_Repository/Glide/AGENTS.md#abschluss-eines-entwicklungsauftrags-dauerhafte-22-punkte-regel) konsistent gepflegt wurden (Anforderungen, Implementierung, Architektur, Designsystem, Tests, Regressionen, Datenintegrität, Versionierung, Systemregister, Dokumentation, Benutzerhandbücher DE/EN, Agent-/Entwickler-Skills, Manifeste, Ressourcen, Projektablage, Entwicklungsplanung, Entscheidungsregister, CHANGELOG, Qualitätssicherung, Übergabedokumentation, Sicherung in OneDrive und regulärer Push auf den gemeinsamen Entwicklungsbranch auf GitHub, Git-/Lieferstatus); nicht anwendbare Punkte sind mit Begründung zu kennzeichnen.

## Gebündelte Integration

Zusammengehörige freigegebene Branches auf aktueller Main-Basis in einem Kandidaten bündeln. Gemeinsamen Merge-Tree nach Q1–Q5 risikogerecht prüfen. Nachweise nur bei identischen relevanten Eingaben und zulässiger Wiederverwendung übernehmen. Pflichtgates und direkte Main-Prüfungen erhalten. Einzelmerges für dringende unabhängige Fixes, getrennte Releases, Sicherheits- oder Datenintegritätsrisiken, fachlich notwendige Trennung oder verbindliche Repository-Vorgaben.

[SHAYE Build & Release Standard V1](SHAYE_BUILD_STANDARD.md) gilt für Paketbau, eigenständige Paketprüfung und Übergabe.
