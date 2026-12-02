# Glide – Übergabe an eine neue Sitzung

> **Phase III:** [Entwicklungsregister](Glide_Phase3_Register.md) und [Startseiten-Prüfstand](../01_Repository/Glide/docs/07_QA_BERICHT.md#phase-iii-arbeitsüberblick-auf-der-startseite). Für Übergabe und restliche Anforderungen zuerst den Startseitenabschnitt im Register lesen.

Stand 02.12.2026 · Glide 1.2.1 (Branch `feat/glide-p09-product-excellence`, P09-C-Ausgangs-HEAD `51f89a10`, lokaler Umsetzungsschnitt `02003a4e`, Basis `origin/main` `8359e44a`) · Aufgabenformat 27 · lokaler Arbeitsstand Glide-System V1.114 · Glide Bento 0.5.1 · Glide Shell 0.12.1 · Softwarekatalog 2026.11.29 · Entscheidungen D01–D110 · veröffentlichter Prerelease v1.2.1 (30.11.2026)

Unmittelbarer Einstieg für jeden Entwicklungsagenten: aktueller Entwicklungs-, Prüf-, Liefer- und Release-Stand, verbindliche Versionsmatrix, Arbeitsregeln und nächster konkreter Auftrag. Aufgaben und Rest führt der [Entwicklungsplan](Glide_Entwicklungsplan.md), den Meilenstein Release 1.0 der [Meilenstein-Plan](Glide_Meilenstein_v1_Plan.md), Prüfergebnisse der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und Entscheidungen die [Arbeitsrichtung](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md).

Am 29.11.2026 (E06-V) zusammengeführt und gekürzt: veraltete Sitzungs- und Teil-05-Anweisungen entfernt; historische Nachweise bleiben über Git sowie in Entwicklungsplan und QA-Bericht erhalten.

---

## 1. Tatsächlicher Stand

### 1.1 Entwicklungs-, Prüf-, Liefer- und Veröffentlichungsachsen (strikt getrennt)

| Achse | Aktueller Stand (02.12.2026) | Einordnung / Hinweis |
|---|---|---|
| **1. Entwicklungsstand** | Branch `feat/glide-p09-product-excellence`, P09-C-Ausgangs-HEAD `51f89a10`, lokaler P09-C-Commit `02003a4e`, Basis `origin/main` `8359e44a`; Ausgangsstand enthielt sechs lokale P08-Commits und zwei P09-A/B-Commits. | P08- und P09-Commits erhalten; kein Merge, Rebase oder Push. P08 bleibt BLOCKIERT, PDF-Fail-close unverändert. |
| **2. Geprüfter Quellstand (GitHub CI)** | PR-208-Lauf `46824245271`: Grundstufe und Windows-Bootstrap erfolgreich; Vollprüfung Linux/Xvfb/Tk 9.1 beim letzten Abruf noch aktiv. Mac-Paketlauf `46824467225` scheiterte zunächst an `_hmac`; PR #209 (`3027e80e`) korrigierte die CPython-Zuordnung. Auf `main` scheitert der Folgelauf `46826449661` nun an `pypdf`; Prüfmatrix `46826449690` noch aktiv. | Aktueller Mac-Paketfehler: `pypdf`-PYMODULE ohne Herkunftszuordnung, obwohl der pypdf-Lizenzbeleg im Manifest vorliegt. Lokale Zuordnung und Regression ergänzt, Mac-PyInstaller-Wiederholung nicht ausgeführt. Lokale KI-Workspace-Unit-/Integrationstests sind separat im QA-Bericht belegt. |
| **3. Framework-Integrationsstand** | Quellstand: Shell **0.12.1** (`SHELL_COMPAT_SINCE = "0.6.2"`), Bento **0.5.1** (`SHELL_MIN_VERSION = "0.12.0"`), Softwarekatalog `2026.11.29`, 6 `brand_assets/*.{svg,png}` | Der historische E07-Checkpoint `75ec9e4f27811ea0` führt Bento 0.5.0; nicht mit dem aktuellen Quellstand verwechseln. |
| **4. Python-Lieferstand (`07_Python-Versionen`)** | App `1.2.1` · Aufgabenformat **27** · System `V1.103` · Bento `0.5.0` · Shell `0.12.0` | Nur lesend geprüft; älter als der Quellstand. Kein Lieferabgleich außerhalb einer freigegebenen Produktionsrunde. |
| **5. Gebauter Paketstand** | GitHub Actions baut Entwicklungsartefakte für die jeweiligen Quellcommits. | Der Workflow `Glide-Release-Entwurf` ist die anschließende Stufe nach Freigabe und Tag-Push. |
| **6. Letzter GitHub-Prerelease** | `v1.2.1` (30.11.2026) | Per GitHub-Release-API als veröffentlicht und als Prerelease bestätigt. |
| **7. Letzter GitHub-Prerelease mit Paketen** | `v1.2.1` (30.11.2026, Commit `514e67d6`) | Fünf Paket-/Skill-Dateien und fünf SHA-256-Beilagen laut Release-API. |
| **8. Phase-III-Kandidatenziel** | **Glide 1.3.0** als Entwicklungsziel, Versionsbasis 1.2.1. | Versionswechsel, D51-Phasenprüfung und [Freigabe](../01_Repository/Glide/docs/10_VEROEFFENTLICHUNG.md) stehen aus. |

### 1.2 Vollständige Versionsmatrix

| Komponente / Vertrag | Aktueller Wert | Status / Hinweis |
|---|---|---|
| **Glide Application (`VERSION` / `APP_VERSION`)** | `1.2.1` | Produktionswechsel `1.2.0 → 1.2.1` mit `versionswechsel.py` durchgeführt |
| **Glide-Systemregister (`GLIDE_SYSTEM_VERSION`)** | `V1.114` lokal / `V1.112` integriertes main | P08/P09-C-Änderungen lokal; nicht mit `origin/main` oder dem Lieferstand gleichsetzen |
| **Glide Shell Framework (`SHELL_VERSION`)** | `0.12.1` (`SHELL_COMPAT_SINCE = "0.6.2"`) | Inkl. `software_catalog`, `symbols`, `symbol_picker`, `resources`, `background`, `brand_assets/*.{svg,png}` |
| **Glide Bento System (`BENTO_VERSION`)** | `0.5.1` (`SHELL_MIN_VERSION = "0.12.0"`) | Python-3.11-Importfix (`layout.py`, `card.py`) für Glide, STEPS und Chess & Chains (STEPS E07A direkt ab `0.5.1` übernehmen); inkl. `CatalogLogoProvider`, `ProductCard`, `PortfolioView`, 17 Visualisierungsbausteine, 55 Galerie-Kompositionen |
| **Softwarekatalog (`ECOSYSTEM_CATALOG.json`)** | `2026.11.29` (Schema-`VERSION = 1`) | Alle 3 Produkte (Glide, STEPS, Chess & Chains) in fester Reihenfolge, DE/EN-Vollbeschreibungen, 6 Logos |
| **Agent-Skill `glide-to-do`** | `1.5` (`abdeckung.json`: Format 27, 18 Dateien) | Produkt-Skill für Endnutzer/KI-Import |
| **Aufgaben- / Austausch- / Vorlagen- / Einstellungsformat** | `27` / `2` / `2` / `2` | Produktiv im Quellstand |
| **Begleitdateiformate** | `glide-ai-workspace` (`1`, `MAX_VERSIONS = 100`), `glide-data-status` (`1`), `glide-input-drafts` (`1`), `glide-symbol-library` (`1`), `glide-view-positions` (`1`), `glide-software-catalog` (`1`), `session_guard.MARKER_VERSION` (`1`), `backdrop.ENGINE_VERSION` (`1`), `glide.drawing` (`1` / `2`), `glide.animation` (`1`) | Vollständig im Quellstand verifiziert |
| **Entscheidungsregister** | `D01–D110` | In `docs/ARBEITSRICHTUNG.md` |

### 1.3 Fertiggestellte & geprüfte Arbeiten, offene Abnahmen, Fehler & Zurückgestelltes

**Aktualisierung 02.12.2026 – P08:** Lokale `test_ai_workspace.py` (27 Tests), `test_ki_arbeitsablauf.py` (Darwin/Tk 9.0, künstliche Daten), `test_paket_license_contract.py` (13 Tests), `test_paket_macos_licenses.py` (6 Tests), `test_glide_system.py` (14 Tests) und `test_i18n` (24 Tests) bestanden. Der Registerlauf deckte zunächst veraltete aktive Versionszeilen in dieser Übergabe und `01_Repository/Glide/AGENTS.md` auf; beide wurden nachgeführt und der Wiederholungslauf ist grün. Keine Performance-, vollständige PDF-Ressourcen-, PyInstaller-, Screenreader- oder menschliche P08-Abnahme behauptet. P08-QA bleibt offen; P09 wird nur vorbereitet.

**Aktualisierung 02.12.2026 – P09 erster Startseiten-Schnitt:** Die bestehende Startseite verwendet jetzt echte Wissensbestände in der Wissenskarte und klarere primäre Handlungsrollen für Schnellerfassung und Projektübersicht. `test_startseite3332.py`, 64 gezielte Unit-Tests und `test_glide_system.py` mit 14 Tests bestehen. Die automatische Prüfung ersetzt keine Desktop-Sicht-, Tastatur-, Kontrast-, Hell/Dunkel- oder native Plattformabnahme.

**Aktualisierung 02.12.2026 – P09-B Dashboard:** Die Projektübersicht enthält jetzt abgeleitete Projektstatuswerte und eine nächste Aktion aus echten Aufgabenfeldern. Die Startseiten-Projektvorschau zeigt denselben nächsten relevanten Schritt. Unit-, Startseiten- und Ecosystem-Dashboard-Suiten bestehen. P09-C beginnt priorisiert mit Typografie, Abständen, Zustandstexten, Kontrast und Kontextaktionen; appweiter Umbau bleibt danach ausgeschlossen.

**Aktualisierung 02.12.2026 – P09-C Tokenintegration, Commit `02003a4e`:** `ui_design.bento_token_values()` übergibt jetzt auch kompakte Kartenabstände sowie kleine und Untertitel-Schriftrollen an den bestehenden Bento-Hostvertrag. Standardwerte bleiben visuell gleich; Shell-/Bento-API, Datenformat und App-Version bleiben unverändert. Gezielte Design-, Bento-, Startseiten-, Dashboard- und Frameworkprüfungen stehen im QA-Bericht. Keine Glide-Anwendung war in der nativen Desktopinventur geöffnet; daher keine Vorher-/Nachher-Screenshots oder menschliche Sichtabnahme. Nächste P09-C-Arbeit: produktive Zustands-/Action-Konsistenz, Kontrast und Galerieabdeckung; danach P09-D.

- **Aktueller GitHub-Hinweis:** PR #209 ist auf GitHub gemergt; der aktuelle Hauptstand `b4db5349` ist ein Commit vor diesem lokalen Arbeitsbranch. Keine Integration wurde in diesem Worktree vorgenommen. Der fehlgeschlagene macOS-Paketlauf ist kein P08-Unit-Testfehler; Ursache und lokale Gegenprobe stehen im P08-Abschnitt des [Phase-III-Registers](Glide_Phase3_Register.md#paket-08--ai-workspace-kontextintegrität--product-experience-02122026).

- **Abgeschlossen auf `origin/main` (`514e67d6`, 30.11.2026):**
  - `1cfbaf26` + PR #206 (`514e67d6`): `packaging==26.4` in `lizenzen/macos/manifest.json` + Regressionstest, aktive Doku-Korrekturen, Produktionsrunde `1.2.0 → 1.2.1`, `abgleich_07.py` auf `07_Python-Versionen` (`Glide-Aufgaben-und-Listen_v1.2.1.pyw`).
  - Vollständige GitHub-CI-Matrix grün: `Glide-Paket macOS arm64` (`46432879173` auf `1cfbaf26`), `Glide-Prüfung` (`46435329761` auf `514e67d6`, inkl. Linux Tk 9.1, Windows Tk 9.1, Windows PyInstaller), `Glide-Dokumentation` (`46435329591`) und `Push on main` (`46435328622`).
  - Tag `v1.2.1` auf `514e67d6` gepusht; Release-Lauf [`46460481648`](https://github.com/n05a-design/glide-to-do/actions/runs/46460481648) hat Tag-Prüfung sowie macOS-arm64- und Windows-Paket erfolgreich gebaut und die Assets geprüft. Der Inhaber veröffentlichte den Release am 30.11.2026 als unsignierten Prerelease mit fünf Paket-/Skill-Dateien und fünf SHA-256-Beilagen.
  - Finaler E07-Checkpoint `75ec9e4f27811ea0` (`93bd1124`) unter `%USERPROFILE%\dev\e07-final-checkpoint` lokal verifiziert (`Shell 0.12.0 · Bento 0.5.0 · unverändert`) und in PR #203 (`E07A_STEPS_Integration.md`, `E07B_Chess_and_Chains_Integration.md`) verankert.
- **Fertiggestellt & lokal geprüft auf Branch `feat/glide-next-product-development` (Phase III, 30.11.2026):**
  - **WP1 (B02):** Rekursiver `host-api`-Scan in `shell_uebernehmen.py` (`host_vertrag`) sowie atomarer Shell+Bento-Rollback bei Bento-Fehlern (mit und ohne `--sicherung`), dokumentiert in `AKTUALISIERUNG.md`/`UPDATING.md`, geprüft in `test_framework_aktualisierung.py` & `test_shell_uebernahme.py`.
  - **WP2 (A03/K):** Windows-Bauabhängigkeits- und plattformübergreifende Paritätsprüfungen (`build-macos.txt` ↔ `build-windows.txt` ↔ `PIN`) in `test_paket_macos_licenses.py`; `SyntaxWarning` in `test_shell_spellcheck.py` behoben.
  - **WP3 (C03/D03):** `project_dashboard.py` um echte Wissensdokument-Zählung je Projekt (`pages`, `notes`, `drawings`, `galleries`, `knowledge_count`, `knowledge_totals`) und `completion_rate` erweitert (`test_project_dashboard.py` 6/6 OK).
  - **WP4 (C06):** `content_search.py` (`content_excerpt`) um Mehrwort-Fallback bei nicht benachbarten Treffern erweitert (`test_content_search.py` 19/19 OK).
- **Aktueller Dashboard-Nachlauf (01.12.2026):** `test_ecosystem_glide.py` prüft die Kennzahlen der geöffneten Projektübersicht nach Aufgabenänderung, globalem Undo und Redo mit expliziter Aktualisierung. Funktionsdokumentation DE/EN, T379/T380 und Systemregister V1.106 sind abgeglichen; lokale Ergebnisse im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#projektübersicht-dashboard-paket-01-nachlauf-01122026).
- **Aufgaben-/Inline-Erfassung, Paket 02 (01.12.2026):** Die technische Regressionserholung ist abgeschlossen: `test_features330.py`, `test_eingabe3333.py`, Pinnwand-, Inline-, Entwurfs-, Mutations-, Startseiten-, Notiz-, Lokalisierungs- und Systemregistertests sind bestanden. Die Startseitenassertion war nachweislich veraltet; die Eingabeunterbrechung ließ sich nicht reproduzieren. Aufgaben- und Kartenablage bleiben getrennte Transaktionen. Befunde, Matrix und Zeiten siehe [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#aufgaben-und-inline-erfassung-paket-02-technische-abschlussrunde-01122026). Die gemeinsame menschliche Sicht-/Bedienabnahme für Paket 01/02 bleibt offen; Anleitung in der [manuellen Prüfliste](Glide_Manuelle_Pruefung.md#phase-iii--gemeinsame-abnahme-dashboard-pakete-01-und-02). Kein visueller Pass behauptet; `07_Python-Versionen` unverändert; Paket 03 zurückgestellt.
- **Offene Abnahmen & bekannte Grenzen:**
  - Der veröffentlichte Prerelease `v1.2.1` ist unsigniert; Signierung/Notarisierung bleibt gemäß D43 zurückgestellt.
  - Native macOS-Vollprüfung & menschliche Sicht-/Bedienabnahme für `1.2.1` sowie Integration E07A/E07B in den getrennten Repositories (`steps`, `chess-and-chains`).
  - Dashboard-Paket 01: menschliche Sicht-/Bedienabnahme und Lieferabgleich bleiben offen; `07_Python-Versionen` bleibt unverändert.
  - Zurückgestellte Features (Kanban, erweiterte Pinnwand, Mindmap-Editor, PDF-Volltext, Code-Signierung/Notarisierung, Paketmanager-Einreichung nach I3/D43).
- **Sicherungsstand & Ablage:**
  - Isolierter Entwicklungsworktree: `%USERPROFILE%\dev\glide-next` (`feat/glide-next-product-development`). `OneDrive\Github\glide-to-do` (`main` @ `514e67d6`), `%USERPROFILE%\dev\e07-final-checkpoint`, `.claude/worktrees/*` und `.codex/worktrees/*` bleiben unberührt.
  - **Ablage-Schutz:** Unberührt und NICHT in Git: `20_Grafik_Master/09_Inspiration/`, `GLIDE_STEPS_GESAMTAUDIT_V2_2026-11-10/`, `glide_master_audit_bericht.md`, `SQLite-Copyright.md` sowie `2026-11-27-GLIDE_Claude_Master_Prompt_Paket/`.

---

## 2. Zuständige Dokumente und Autoritätsmatrix

In diesem Projekt gilt die Regel **„Ein Thema, ein führendes Dokument“**. Verbindlich ist die vollständige [Pflegematrix](../01_Repository/Glide/docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) sowie die dauerhafte **22-Punkte-Abschlussregel** in [`01_Repository/Glide/AGENTS.md`](../01_Repository/Glide/AGENTS.md#abschluss-eines-entwicklungsauftrags-dauerhafte-22-punkte-regel).

| Dokument | Führende Zuständigkeit |
|---|---|
| [`01_Repository/Glide/AGENTS.md`](../01_Repository/Glide/AGENTS.md) | Verbindliche Arbeitsregeln, Versionierung je Komponente (D104), 10-Punkte-Vorabprüfung, **22-Punkte-Abschlussregel**, Abschlusskriterium |
| [`01_Repository/Glide/docs/ARBEITSRICHTUNG.md`](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md) | Verbindliche Architektur- und Prozessentscheidungen (`D01–D110`) |
| [`00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md`](Glide_Entwicklungsplan.md) | Einziges Planungsdokument (Arbeitsvorrat, Umsetzungsnachweise, E01–E08) |
| [`01_Repository/Glide/src/glide/README.md`](../01_Repository/Glide/src/glide/README.md) | Einziges vollständiges System-, Modul-, Feature-, Test- und Kompatibilitätsregister (`V1.104`) |
| [`01_Repository/Glide/docs/07_QA_BERICHT.md`](../01_Repository/Glide/docs/07_QA_BERICHT.md) | Datierte Prüfergebnisse, GitHub-CI-Status, Plattformnachweise und bekannte Grenzen |
| [`01_Repository/Glide/docs/DOKUMENTENPFLEGE.md`](../01_Repository/Glide/docs/DOKUMENTENPFLEGE.md) | Zentrale Pflegematrix und Konsistenzregeln |
| [`01_Repository/Glide/docs/20_FUNKTIONEN.md`](../01_Repository/Glide/docs/20_FUNKTIONEN.md) & [`user-guide/README.md`](../01_Repository/Glide/docs/user-guide/README.md) | Führende Funktionsreferenz (DE) und kontrollierte englische Übersetzung (EN) |
| [`01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md`](../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) | Appweiter Gestaltungsvertrag und portabler Designvertrag |
| [`01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md`](../01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md) & [`GLIDE_BENTO_SYSTEM_KONZEPT.md`](../01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md) | Führende Handbücher für `glide_shell` (`0.12.0`) und `glide_bento` (`0.5.0`) |
| [`00_Arbeitsvorbereitung/Ecosystem/E07A_STEPS_Integration.md`](Ecosystem/E07A_STEPS_Integration.md) & [`E07B_Chess_and_Chains_Integration.md`](Ecosystem/E07B_Chess_and_Chains_Integration.md) | Vorbereitete Integrationsaufträge für STEPS und Chess & Chains |

---

## 3. Nächste Arbeit und Handlungsanweisungen

### 3.1 Nächster konkreter Arbeitsauftrag

1. **Paket 02 manuell abnehmen.** Im künstlichen Profil die Pinnwand-Erfassung, Tab/Enter/Escape, Fehler-/Entwurfserhalt, DE/EN, Fokus und Wechsel zwischen Arbeitsbereichen prüfen. Paket 01 ebenfalls mit offener manueller Sicht-/Bedienabnahme führen; `07_Python-Versionen` bleibt unverändert.
2. **Danach Paket 03 vorbereiten.** WA-12-Anforderungen zu Tageskapazität, Puffern und Wochenplanung anhand des aktuellen Quellstands und der vorhandenen Planungsschnittstellen abgleichen; vor Implementierung die Abnahmekriterien festhalten.
3. **D51-Phasenabnahme durchführen.** Eingefrorene Vollprüfung und native Plattformmatrix vor einem App-Versions- oder Lieferwechsel durchführen.
4. **E07 fortführen.** PR #203 dokumentiert den gemeinsamen Checkpoint `75ec9e4f27811ea0` für beide Integrationsaufträge. Consumer-Abnahme und etwaige Nachfolger verwenden jeweils einen nachvollziehbaren eigenen Quell- und Prüfstand.

### 3.2 Geltende Git- und Sicherheitsregeln

- **Git-Grenzen:** Kein Push, Merge, Force-Push, Tag, Release oder öffentliche Paketveröffentlichung ohne ausdrückliche Inhaberfreigabe; fremde Worktrees und `main` nicht verändern; keine Änderungen an STEPS oder Chess & Chains innerhalb von Glide-Aufträgen.
- **Daten- und Testregeln:** Nie echte Nutzerdaten; `GLIDE_DATA_DIR` vor jedem Import/Start auf einen kurzen temporären Ordner außerhalb OneDrive setzen; Python immer mit `-B` starten; keine Benutzerpfade oder Geheimnisse einchecken.

---

## 0. Sofortübergabe WA-41 – zuerst lesen

> [!IMPORTANT]
> Diese Überschrift bleibt als bestehendes Linkziel im Gesamtsystem unverändert erhalten. Sie betrifft die historische Fehleruntersuchung zur Systemstabilität (27.10.–05.11.2026); der aktuelle Projektstand und die operativen Prioritäten stehen oben in den Abschnitten [1](#1-tatsächlicher-stand) bis [3](#3-nächste-arbeit-und-handlungsanweisungen).

- **WA-41A / WA-41B:** Sporadische Interpreter-/Prozessfehler auf PC-02 Intel (`0xC0000005`, `0xC0000409`) und ein einmalig abweichender künstlicher Bestand (kein belegter Verlust echter Nutzerdaten). BIOS-/CPU-Einstellungen nicht ändern, keine unnötige Stressserie auf PC-02; geschützte lokale Belege unter `tests/qa-3.48.0/lokale_belege/` Git-ausgeschlossen erhalten.
