# Arbeitsregeln für Claude Code – Glide

Produktarbeit auf dem festgelegten Framework-Stand fortsetzen. Für die Entwicklung gelten [Q1–Q5](01_Repository/Glide/docs/05_QA_TESTPLAN.md#produktentwicklung-und-prüfstufen) nach Risiko. Vollprüfungen bündeln, Pflichtgates erhalten.

**Aktiver Meilenstein.** [Unified Foundation & Daily Driver](00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#unified-foundation--daily-driver) führt die verbindliche Reihenfolge und den nächsten Arbeitsschritt.

Stand 01.01.2027 · Glide 1.4.6 (Entwicklungsstand; veröffentlicht ist die Vorabversion 1.4.5) · Aufgabenformat 27 · Glide-System V1.141.57 · Glide Bento 0.16.2 · Glide Shell 0.27.3

Aktueller Quell-, Prüf- und Lieferstand: [Übergabe](00_Arbeitsvorbereitung/Glide_Uebergabe.md) und [QA-Bericht](01_Repository/Glide/docs/07_QA_BERICHT.md). Aufgabenstatus und konkrete Gitautorisierung stehen im [Entwicklungsplan](00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md) sowie im [Meilenstein-Plan v1.0](00_Arbeitsvorbereitung/Glide_Meilenstein_v1_Plan.md).

Sprache: Deutsch für interne Antworten und autoritative Projektdokumente. Öffentliche README-, Wiki-, Community-, Issue-, Release- und Benutzertexte benötigen kontrollierte englische und deutsche Fassungen, ohne dass interne Fachautorität dupliziert wird. Diese Datei verweist nur auf die verbindlichen Projektregeln und ergänzt, was für Claude-Code-Sitzungen im Repository gilt. Regeln nicht hier doppeln, sondern an der Quelle pflegen.

## Struktur

- Repository-Wurzel = Projektordner:
  - `00_Arbeitsvorbereitung` – Übergabe, Entwicklungsplan, Markt und Vorbilder, manuelle Prüfliste
  - `01_Repository/Glide` – Quellbaum: `src/glide/app.pyw`, Tests, Dokumentation, Pflegewerkzeuge
  - `07_Python-Versionen` – startbarer separater Lieferstand; aktueller Quell-/Lieferabgleich im [QA-Bericht](01_Repository/Glide/docs/07_QA_BERICHT.md)
  - `05_Probelisten_Testdaten` (Showcase), `20_Grafik_Master` (Grafikquellen)
- Querverweise setzen genau diese Struktur voraus.

## Lesereihenfolge

1. [01_Repository/Glide/AGENTS.md](01_Repository/Glide/AGENTS.md) – verbindliche Arbeitsregeln und Abschlusskriterium
2. [Übergabe](00_Arbeitsvorbereitung/Glide_Uebergabe.md) und [Arbeitsrichtung](01_Repository/Glide/docs/ARBEITSRICHTUNG.md) – Stand, Entscheidungen D01–D125 (D49 als Auslegung mit Korrekturvorbehalt), beauftragte Arbeit, Abnahme
3. [Entwicklungsplan](00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md) – Aufgaben mit Status, Stufen, Ziele; Verhalten der Funktionen in [Funktionen](01_Repository/Glide/docs/20_FUNKTIONEN.md)
4. [Pflegematrix und Dokumentenpflege](01_Repository/Glide/docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) vor jeder Änderung: führende Quelle und betroffene Folgeaspekte abgleichen; zusammenführen statt parallel pflegen
5. Erst dann die betroffene Codestelle **und ihre Aufrufer** (Funktionsnamen suchen, nicht Zeilennummern)

## Ergänzungen für diese Umgebung

- **Auftrag & Abschlussregel:** Den beauftragten Schnitt vollständig umsetzen; offene Produktauswahl nicht selbst entscheiden. D01–D125 und Produktgrenzen erhalten, D49 mit Korrekturvorbehalt. Verbindlich gilt die **dauerhafte 22-Punkte-Abschlussregel** in [`01_Repository/Glide/AGENTS.md`](01_Repository/Glide/AGENTS.md#abschluss-eines-entwicklungsauftrags-dauerhafte-22-punkte-regel) (nicht anwendbare Punkte mit Begründung kennzeichnen). Aktuelle Umsetzung/Prüfung/Lieferung und konkrete Gitautorisierung ausschließlich aus Übergabe, Arbeitsrichtung und Entwicklungsplan lesen. Historische Belege behalten ihre Stände. Appweiter Gestaltungsvertrag sind die [Design Richtlinien](01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md); neue/angefasste Fachlogik bleibt Tk-frei mit Unit-Tests (D17).
- **Daten:** Nie echte Nutzerdaten; `GLIDE_DATA_DIR` vor dem Import auf einen temporären Ordner setzen. Werkzeuge mit `python3 -B` starten.
- **Pfadlängen und OneDrive (29.10.2026):** Der Projektordner liegt in OneDrive. OneDrive synchronisiert keine Pfade über 400 Zeichen einschließlich seines Cloudpräfixes; auf PC-01 scheiterte bereits ein lokaler Pfad von 402 Zeichen. Windows-Werkzeuge ohne Langpfadunterstützung brechen ab 260 Zeichen ab, Glide-Exportziele ab 130 (`markdown_tree`). Prüfkopien, Prüfdaten und Temp nur in kurzen lokalen Ordnern außerhalb OneDrive anlegen (Ablage höchstens so lang wie `%USERPROFILE%\gq\a1029-092252`). Nach `13_TK-Test-Umgebung` nur flache Belege übernehmen (Berichte, Logs, Manifeste, `quellstand.json`), nie `projekt/`, `.git`, `daten/` oder `temp/`; Muster ist `13_TK-Test-Umgebung/belege_ablegen.py`. Vor jedem Kopieren in OneDrive die längste Zielpfadlänge prüfen. Fehlt eine Datei auf einem anderen Gerät, zuerst einen Synchronisationsfehler ausschließen, bevor eine Fehlstelle befundet wird.
- **Skills:** Projekt-Skills liegen unter `.claude/skills/<Name>/SKILL.md` und werden in jeder Claude-Code-Sitzung erkannt, auch in der Cloud, aber nur bei passender Aufgabe geladen; lose `.md`-Dateien oder `skills-main/` im Projektordner erkennt Claude nicht. Fremdskills mit ihrer Lizenz ablegen und nicht um Glide-Regeln ergänzen; die bleiben in den verbindlichen Quellen. Aktiver Gestaltungsskill ist `design-richtlinien` (B20, 15.10.2026): ein Einstieg, der auf [Design Richtlinien](01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) verweist. Entwicklungs-Skill zum Verständnis von Daten- und Objektmodell ist `glide-aufbau` (`.claude/skills/glide-aufbau/`); für Arbeit an der Glide Shell `glide-shell` (`.claude/skills/glide-shell/`), Einstieg in das [Shell-Handbuch](01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md); allgemeine Design- und UI-Fragen beantwortet zuerst der [Shell-First-Vertrag](01_Repository/Glide/src/glide/glide_shell/DESIGN_RICHTLINIEN.md#5-shell-first-vertrag-d105-d106) (D106); für das Bento Box System `glide-bento` (`.claude/skills/glide-bento/`), Einstieg in das [Bento-Konzept](01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md). Wer die Shell in einem **neuen Projekt** nutzt: [Startprompt](01_Repository/Glide/src/glide/glide_shell/STARTPROMPT_KI.md) und [Anleitung für KI-Agenten](01_Repository/Glide/src/glide/glide_shell/KI_ANLEITUNG_NEUE_PROJEKTE.md) im Paket `glide_shell`; eine **bestehende Anwendung** überführt die [Migrationsanleitung](01_Repository/Glide/src/glide/glide_shell/KI_MIGRATION_BESTEHENDE_ANWENDUNG.md). Der frühere Fremdskill (MIT, `emilkowalski/skills`; Fassung des Inhabers ohne „Initial Response“) liegt unverändert mit Lizenz unter `referenzen/`; er ist für das Web geschrieben: Grundsätze übernehmen, CSS-/JS-Beispiele nicht auf Tk übertragen. Der Produkt-Skill `glide-to-do` (D91/D92) ist kein Entwicklungs-Skill: Er liegt unter `01_Repository/Glide/skills/glide-to-do/`, wird an Nutzer verteilt und geht bei jeder Änderung am Datenformat mit (strikte Kopplung via `abdeckung.json`).
- **Linux-Container:**
  - Möglich sind die CI-Grundstufe (`python3 -B tests/tools/ci_grundstufe.py --protokoll <Ordner>` in `01_Repository/Glide`; braucht ein Python mit tkinter) mit Stand-, Link- und Ablageprüfung, Startprobe unter Xvfb (Tk 8.6) und `scripts/pflege/messung_speicherweg.py`.
  - Nicht möglich sind macOS/Tk-9-Abnahme, Bundlebau und physische Bedienung. Ergebnisse als „Linux/Tk 8.6, künstliche Daten“ kennzeichnen.
- **Lieferstand:** `07_Python-Versionen` und `src/glide` nur im Rahmen einer Produktionsrunde ändern (Versionswechsel, `abgleich_07.py`, SHA-256).
- **Git-Regeln der Ablage:**
  - `vendor/**` und `resources/fonts/**` werden unverändert gespeichert (`-text`).
  - tkdnd-`.so` sind ausdrücklich erlaubt.
  - Das Repository ist öffentlich: `*.log` bleibt ausgeschlossen (Rohprotokolle lokal), `*.glidebackup` bis auf Fixtures. Keine Benutzerpfade in versionierten Dateien – vor Uploads `scripts/pflege/pfade_bereinigen.py`; die CI prüft das.
  - Keine Archivkopien von Fixtures oder Showcase, keine Fensterbilder (`fenster/`) neuer Vollprüfungen; Archive und Nachweise nur der sieben neuesten Versionen, Fensterbilder nur der drei neuesten (`scripts/pflege/ablage_kuerzen.py`). Vorfassungen trägt Git. Die CI prüft das (Schritt „Ablagegröße“).
  - Was `.gitignore` abfängt und wo sie nicht schützt (bereits versionierte Dateien, `git add -f`, Web-Upload), steht in ihrem Kopf.

Aktiver Projektpfad `Github/glide-to-do`.

Größere Feature-Pakete sind seit 07.10.2026 beauftragt; Umfang und Folgepakete im [Entwicklungsplan §4.4](00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#44-größere-umsetzungspakete-auftrag-07102026). D51 bündelt mehrere Pakete je Phase: ein gemeinsamer eingefrorener Volllauf am Phasenende, gezielte Teilprüfungen bleiben Pflicht. E-P1–E-P5 sind noch offene Auswahlvorlagen.

[SHAYE Build & Release Standard V1](SHAYE_BUILD_STANDARD.md) gilt für Paketbau, eigenständige Paketprüfung und Übergabe.
