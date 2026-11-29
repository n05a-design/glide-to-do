# Glide – Übergabe an eine neue Sitzung

Stand 29.11.2026 · Glide 1.2.0 (Entwicklungs- und Abnahmestand · kein öffentlicher Release) · Aufgabenformat 27 · Glide-System V1.103 · Glide Bento 0.5.0 · Glide Shell 0.12.0 (kompatibel seit 0.6.2) · Softwarekatalog 2026.11.29 · Entscheidungen D01–D110 · Veröffentlichter Prerelease v1.0.2 (mit Paketen, 23.11.2026) / v1.0.3 (ohne Pakete, 25.11.2026) · Branch `feat/glide-e06-final-1.2.0` (PR #201 historisch gemergt `c2ffc358`)

Unmittelbarer Einstieg für jeden Entwicklungsagenten: aktueller Entwicklungs-, Prüf-, Liefer- und Release-Stand, verbindliche Versionsmatrix, Arbeitsregeln und nächster konkreter Auftrag. Aufgaben und Rest führt der [Entwicklungsplan](Glide_Entwicklungsplan.md), den Meilenstein Release 1.0 der [Meilenstein-Plan](Glide_Meilenstein_v1_Plan.md), Prüfergebnisse der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und Entscheidungen die [Arbeitsrichtung](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md).

Am 29.11.2026 (E06-V) zusammengeführt und gekürzt: veraltete Sitzungs- und Teil-05-Anweisungen entfernt; historische Nachweise bleiben über Git sowie in Entwicklungsplan und QA-Bericht erhalten.

---

## 1. Tatsächlicher Stand

### 1.1 Entwicklungs-, Prüf-, Liefer- und Veröffentlichungsachsen (strikt getrennt)

| Achse | Aktueller Stand (29.11.2026) | Einordnung / Hinweis |
|---|---|---|
| **1. Entwicklungsstand** | Branch `feat/glide-e06-final-1.2.0` (Basis `origin/main` `c2ffc358`, neuer Entwurfs-PR; PR #201 ist historisch nach `main` gemergt und geschlossen) | Enthält E06-M, E06-V sowie den vollständigen Versionswechsel **1.0.3 → 1.2.0** als Entwicklungs- und Abnahmestand (kein öffentlicher Release). |
| **2. Geprüfter Quellstand (GitHub CI)** | Früherer Commit `11188a482886d777cf70ce597a79d6ebb854cb53` (grün); neuer `1.2.0`-Stand wird auf dem neuen Entwurfs-PR geprüft | `11188a48` war 100 % grün in GitHub CI (`46295820476` / `46295815151`). Die grüne CI von `11188a48` gilt **nicht** automatisch für den neuen `1.2.0`-Stand. |
| **3. Framework-Integrationsstand** | Shell **0.12.0** (`SHELL_COMPAT_SINCE = "0.6.2"`), Bento **0.5.0** (`SHELL_MIN_VERSION = "0.12.0"`), Softwarekatalog `2026.11.29`, 6 `brand_assets/*.{svg,png}` | Einheitlich im Quellstand und für den finalen E07-Checkpoint vorbereitet. |
| **4. Python-Lieferstand (`07_Python-Versionen`)** | App `1.2.0` · Aufgabenformat **27** · System `V1.103` · Bento `0.5.0` · Shell `0.12.0` | Mit `abgleich_07.py` bytegleich (SHA-256) auf den `1.2.0`-Quellstand abgeglichen; Vorgänger `v1.0.3` ins Archiv verschoben (Backup der vorherigen 1.0.3-Auslieferung separat gesichert). |
| **5. Gebauter Paketstand** | Windows x64 PyInstaller wird im GitHub-CI-Lauf des neuen Entwurfs-PR geprüft; keine öffentlichen `1.2.0`-Pakete veröffentlicht | Öffentliche Download-Pakete für `1.2.0` existieren nicht. |
| **6. Letzter GitHub-Prerelease** | `v1.0.3` (25.11.2026) | Ohne angehängte Downloaddateien. |
| **7. Letzter GitHub-Prerelease mit Paketen** | `v1.0.2` (23.11.2026, Commit `7dcd8dc0`) | 5 geprüfte Hauptartefakte + SHA-256-Prüfsummen (Windows Setup/ZIP, macOS DMG/TAR.GZ, Agent-Skill ZIP). |
| **8. Geplanter nächster Release** | **Glide 1.2.0** (aktueller Entwicklungs- und Abnahmestand; öffentliche Freigabe erst nach gesonderter Inhaberentscheidung) | Numerisches SemVer (`1.2.0-dev` ist ausgeschlossen). |

### 1.2 Vollständige Versionsmatrix

| Komponente / Vertrag | Aktueller Wert | Status / Hinweis |
|---|---|---|
| **Glide Application (`VERSION` / `APP_VERSION`)** | `1.2.0` (Entwicklungs- und Abnahmestand) | Produktionswechsel `1.0.3 → 1.2.0` mit `versionswechsel.py` durchgeführt; kein öffentlicher Release |
| **Glide-Systemregister (`GLIDE_SYSTEM_VERSION`)** | `V1.103` | Konsolidierter Registerstand (E06-M + E06-V) |
| **Glide Shell Framework (`SHELL_VERSION`)** | `0.12.0` (`SHELL_COMPAT_SINCE = "0.6.2"`) | Inkl. `software_catalog`, `symbols`, `symbol_picker`, `resources`, `background`, `brand_assets/*.{svg,png}` |
| **Glide Bento System (`BENTO_VERSION`)** | `0.5.0` (`SHELL_MIN_VERSION = "0.12.0"`) | Inkl. `CatalogLogoProvider`, `ProductCard`, `PortfolioView`, 17 Visualisierungsbausteine, 55 Galerie-Kompositionen |
| **Softwarekatalog (`ECOSYSTEM_CATALOG.json`)** | `2026.11.29` (Schema-`VERSION = 1`) | Alle 3 Produkte (Glide, STEPS, Chess & Chains) in fester Reihenfolge, DE/EN-Vollbeschreibungen, 6 Logos |
| **Agent-Skill `glide-to-do`** | `1.5` (`abdeckung.json`: Format 27, 18 Dateien) | Produkt-Skill für Endnutzer/KI-Import |
| **Aufgaben- / Austausch- / Vorlagen- / Einstellungsformat** | `27` / `2` / `2` / `2` | Produktiv im Quellstand |
| **Begleitdateiformate** | `glide-ai-workspace` (`1`, `MAX_VERSIONS = 100`), `glide-data-status` (`1`), `glide-input-drafts` (`1`), `glide-symbol-library` (`1`), `glide-view-positions` (`1`), `glide-software-catalog` (`1`), `session_guard.MARKER_VERSION` (`1`), `backdrop.ENGINE_VERSION` (`1`), `glide.drawing` (`1` / `2`), `glide.animation` (`1`) | Vollständig im Quellstand verifiziert |
| **Entscheidungsregister** | `D01–D110` | In `docs/ARBEITSRICHTUNG.md` |

### 1.3 Fertiggestellte & geprüfte Arbeiten, offene Abnahmen, Fehler & Zurückgestelltes

- **Fertiggestellt & lokal geprüft (E06-M & E06-V, 29.11.2026):**
  - E06-Abschlusskorrektur (`11188a48`): Windows Python 3.14 `-I`/`cp1252`-Fix in `glide_bento/selftest.py`, GitHub CI vollständig grün.
  - E06-M: Alle 3 Original-SVGs (`Logo_Glide-03.svg`, `Logo_Steps-03.svg`, `Logo_Chess-&-Chains-03.svg`) per SHA-256 verifiziert und als `glide_shell/brand_assets/*.{svg,png}` eingebunden; `CatalogLogoProvider` (`BoundedCache`, DPI-Skalierung, PNG-Fallback, strenge SVG-/PNG-Prüfung), `ProductCard` (80-px-Logo, Vollbeschreibung DE/EN vom 29.11.2026, eigene Zeile für „Diese Anwendung“/„This app“), `PortfolioView` (`include_current=True`), produktiv in Glide („Hilfe › Weitere Programme …“, „Über Glide“, Komponenten-Galerie); 9 Sichtnachweise visuell geprüft.
  - E06-V: Versionsmatrix & 8-Achsen-Trennung konsolidiert, GitHub-READMEs (`README.md`/`README.de.md`) abgeglichen, Übergabe erneuert, dauerhafte **22-Punkte-Abschlussregel** in `AGENTS.md`, `CLAUDE.md`, `01_Repository/Glide/AGENTS.md`, `DOKUMENTENPFLEGE.md` und portabel in `glide_shell` verankert, Konsistenzprüfungen & Defektgegenproben in `test_glide_system.py` erweitert.
- **Offene Abnahmen:**
  - Push von E06-M + E06-V auf `claude/glide-sync-master-auftrag-ef27c1` (PR #201) nach Inhaberfreigabe; anschließende grüne GitHub-CI-Matrix (Linux/Windows Tk 9.1, PyInstaller) auf dem finalen Commit.
  - Erstellung des **finalen `git-blobs`-Checkpoints** aus dem grün geprüften Commit und Eintrag der finalen Checkpoint-ID in `E07A_STEPS_Integration.md` und `E07B_Chess_and_Chains_Integration.md`.
  - Inhaberentscheidung zur Produktionsrunde **`1.0.3 -> 1.2.0`** (`versionswechsel.py`, `abgleich_07.py`, Paketbau).
  - Menschliche Sicht- und Bedienabnahme (u. a. native Plattformen, Barrierefreiheit/Screenreader nach Bedarf).
- **Bekannte Grenzen / zurückgestellte Anforderungen:**
  - `07_Python-Versionen` steht noch auf `1.0.3` / Format 26 / `V1.87` / Shell `0.6.2` / Bento `0.1.0` bis zur Produktionsrunde.
  - Historische Vorgängerbefunde aus Teil 03/04 (`test_mindestgroesse330`, `test_kompression330`, `test_aufgaben3380`, Vertragskonflikt `test_mutationsreste` – Status siehe `07_QA_BERICHT.md`) sowie zurückgestellte Features (Kanban, erweiterte Pinnwand, Mindmap-Editor, PDF-Volltext, Signierung/Notarisierung, Paketmanager-Einreichung nach I3/D43).
- **Aktueller Checkpoint-Stand:**
  - Historische Nachweise: `a75783840fa855fe` (aus `a5662506`), `4e8758439cf3ffe7` (vor E06-Commit), `11188a482886d777cf70ce597a79d6ebb854cb53` (grün auf GitHub für E06-Stand `Shell 0.11.0 / Bento 0.4.1`).
  - Finaler E07-Checkpoint: wird nach Push-Freigabe und grüner GitHub-CI aus dem finalen E06-M/E06-V-Commit über `scripts/pflege/framework_checkpoint.py` erzeugt (`source_byte_contract: git-blobs`, `source_has_local_changes: false`).
- **Sicherungsstand & Ablage:**
  - Sauberer dedizierter Arbeitsbaum `%USERPROFILE%\dev\glide-e06m`; `main` (`6c3a64eb`), `.claude/worktrees/*` und Codex-Worktrees bleiben unberührt.
  - **Ablage-Schutz:** Unberührt und NICHT in Git: `20_Grafik_Master/09_Inspiration/`, `GLIDE_STEPS_GESAMTAUDIT_V2_2026-11-10/`, `glide_master_audit_bericht.md` und `SQLite-Copyright.md`.

---

## 2. Zuständige Dokumente und Autoritätsmatrix

In diesem Projekt gilt die Regel **„Ein Thema, ein führendes Dokument“**. Verbindlich ist die vollständige [Pflegematrix](../01_Repository/Glide/docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) sowie die dauerhafte **22-Punkte-Abschlussregel** in [`01_Repository/Glide/AGENTS.md`](../01_Repository/Glide/AGENTS.md#abschluss-eines-entwicklungsauftrags-dauerhafte-22-punkte-regel).

| Dokument | Führende Zuständigkeit |
|---|---|
| [`01_Repository/Glide/AGENTS.md`](../01_Repository/Glide/AGENTS.md) | Verbindliche Arbeitsregeln, Versionierung je Komponente (D104), 10-Punkte-Vorabprüfung, **22-Punkte-Abschlussregel**, Abschlusskriterium |
| [`01_Repository/Glide/docs/ARBEITSRICHTUNG.md`](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md) | Verbindliche Architektur- und Prozessentscheidungen (`D01–D110`) |
| [`00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md`](Glide_Entwicklungsplan.md) | Einziges Planungsdokument (Arbeitsvorrat, Umsetzungsnachweise, E01–E08) |
| [`01_Repository/Glide/src/glide/README.md`](../01_Repository/Glide/src/glide/README.md) | Einziges vollständiges System-, Modul-, Feature-, Test- und Kompatibilitätsregister (`V1.103`) |
| [`01_Repository/Glide/docs/07_QA_BERICHT.md`](../01_Repository/Glide/docs/07_QA_BERICHT.md) | Datierte Prüfergebnisse, GitHub-CI-Status, Plattformnachweise und bekannte Grenzen |
| [`01_Repository/Glide/docs/DOKUMENTENPFLEGE.md`](../01_Repository/Glide/docs/DOKUMENTENPFLEGE.md) | Zentrale Pflegematrix und Konsistenzregeln |
| [`01_Repository/Glide/docs/20_FUNKTIONEN.md`](../01_Repository/Glide/docs/20_FUNKTIONEN.md) & [`user-guide/README.md`](../01_Repository/Glide/docs/user-guide/README.md) | Führende Funktionsreferenz (DE) und kontrollierte englische Übersetzung (EN) |
| [`01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md`](../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) | Appweiter Gestaltungsvertrag und portabler Designvertrag |
| [`01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md`](../01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md) & [`GLIDE_BENTO_SYSTEM_KONZEPT.md`](../01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md) | Führende Handbücher für `glide_shell` (`0.12.0`) und `glide_bento` (`0.5.0`) |
| [`00_Arbeitsvorbereitung/Ecosystem/E07A_STEPS_Integration.md`](Ecosystem/E07A_STEPS_Integration.md) & [`E07B_Chess_and_Chains_Integration.md`](Ecosystem/E07B_Chess_and_Chains_Integration.md) | Vorbereitete Integrationsaufträge für STEPS und Chess & Chains |

---

## 3. Nächste Arbeit und Handlungsanweisungen

### 3.1 Nächster konkreter Arbeitsauftrag

1. **Inhaberfreigabe einholen & Push auf PR #201:** Nach ausdrücklicher Inhaberfreigabe die lokalen Commits (E06-M + E06-V) auf `claude/glide-sync-master-auftrag-ef27c1` pushen (PR #201 bleibt Entwurf).
2. **GitHub-CI-Matrix abnehmen:** Alle Pflichtprüfungen auf dem gepushten finalen Commit abwarten (Dokumentation, CodeQL, Linux-Grundstufe, PowerShell-Bootstrap, Linux Tk 9.1 Vollprüfung, Windows Tk 9.1 Vollprüfung, Windows PyInstaller).
3. **Finalen E07-Checkpoint erzeugen & E07 freigeben:** Mit `scripts/pflege/framework_checkpoint.py` aus dem grün geprüften Commit den gemeinsamen `git-blobs`-Checkpoint erzeugen, die Kennung in `E07A_STEPS_Integration.md` und `E07B_Chess_and_Chains_Integration.md` eintragen und die Integration in STEPS und Chess & Chains starten.
4. **Produktionsrunde `1.0.3 -> 1.2.0` (nach gesonderter Inhaberfreigabe):** `versionswechsel.py 1.2.0 <DATUM> --ohne-ablagekuerzung`, `release_notes.py`, Fixtures, `abgleich_07.py` auf `07_Python-Versionen`, Paketbau und menschliche Abnahme.

### 3.2 Geltende Git- und Sicherheitsregeln

- **Git-Grenzen:** Kein Push, Merge, Force-Push, Tag, Release oder öffentliche Paketveröffentlichung ohne ausdrückliche Inhaberfreigabe; PR #201 bleibt Entwurf; fremde Worktrees und `main` nicht verändern; keine Änderungen an STEPS oder Chess & Chains innerhalb von Glide-Aufträgen.
- **Daten- und Testregeln:** Nie echte Nutzerdaten; `GLIDE_DATA_DIR` vor jedem Import/Start auf einen kurzen temporären Ordner außerhalb OneDrive setzen; Python immer mit `-B` starten; keine Benutzerpfade oder Geheimnisse einchecken.

---

## 0. Sofortübergabe WA-41 – zuerst lesen

> [!IMPORTANT]
> Diese Überschrift bleibt als bestehendes Linkziel im Gesamtsystem unverändert erhalten. Sie betrifft die historische Fehleruntersuchung zur Systemstabilität (27.10.–05.11.2026); der aktuelle Projektstand und die operativen Prioritäten stehen oben in den Abschnitten [1](#1-tatsächlicher-stand) bis [3](#3-nächste-arbeit-und-handlungsanweisungen).

- **WA-41A / WA-41B:** Sporadische Interpreter-/Prozessfehler auf PC-02 Intel (`0xC0000005`, `0xC0000409`) und ein einmalig abweichender künstlicher Bestand (kein belegter Verlust echter Nutzerdaten). BIOS-/CPU-Einstellungen nicht ändern, keine unnötige Stressserie auf PC-02; geschützte lokale Belege unter `tests/qa-3.48.0/lokale_belege/` Git-ausgeschlossen erhalten.
