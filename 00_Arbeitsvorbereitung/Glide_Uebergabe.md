# Glide – Übergabe an eine neue Sitzung

Stand 29.11.2026 · Glide 1.0.3 (Entwicklungskandidat 1.2.0) · Aufgabenformat 27 · Glide-System V1.102 · Glide Bento 0.5.0 · Glide Shell 0.12.0 (kompatibel seit 0.6.2) · Softwarekatalog 2026.11.29 · Entscheidungen D01–D110 · Veröffentlichter Prerelease v1.0.2 auf GitHub (23.11.2026) · E06-M Marketing-/Logo-Vervollständigung vor E07-Freigabe (PR #201)

Einstieg für die nächste Sitzung: tatsächlichen Entwicklungsstand, Dokumentenautorität, nächste Arbeit und Arbeitsregeln. Aufgaben und Rest führt der [Entwicklungsplan](Glide_Entwicklungsplan.md), den Soll-Umfang Release 1.0 der [Meilenstein-Plan](Glide_Meilenstein_v1_Plan.md) und das öffentliche Tracking [Issue #129](https://github.com/n05a-design/glide-to-do/issues/129); Prüfergebnisse stehen im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md), Entscheidungen in der [Arbeitsrichtung](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md).

**Master-Serie in 13 Teilen (ab 27.11.2026):** PR #199 und PR #200 sind in `main` (`e8eee591`). Der Inhaber hat für den Zwischenstand der Teile 01–04 am 27.11.2026 eine gesonderte GitHub-Übergabe als Entwurfs-PR beauftragt. Die gemeinsame Abnahme und das abschließende Git-Tor liegen weiterhin in Teil 13 (D104). Grundsätze D105, Versionsregeln in den [Arbeitsregeln](../01_Repository/Glide/AGENTS.md#versionierung-je-komponente-d104), Versionsinventar, Versionsmatrix und Anforderungsmatrix im [Entwicklungsplan §4.7](Glide_Entwicklungsplan.md#47-master-serie-in-13-teilen-ab-27112026). Teile 01–03 sind abgeschlossen (Teil 02: Shell-First, Galerie; Teil 03: Kapitel in der Seitenleiste, Block duplizieren, Rechtschreibvertrag in Shell 0.8.0, Restarbeiten PAGE-02b/EDITOR-02 offen; [§4.7.5](Glide_Entwicklungsplan.md#475-teil-03-editor-kapitel-und-textfunktionen-27112026)); Teil 04 ist mit den unten dokumentierten Restarbeiten bearbeitet. Nächster Schritt ist Teil 05. Arbeitsstand vor und nach jedem Teil mit `scripts/pflege/arbeitsstand_sichern.py` außerhalb OneDrive sichern.

**E06-M – Gemeinsames Marketing, offizielle Produktlogos & Softwarekatalog (29.11.2026, V1.102, Shell 0.12.0, Bento 0.5.0).** Auf Basis der auf GitHub vollständig grünen E06-Korrektur (`11188a48`, PR-Lauf `46295820476` inkl. Linux/Windows Tk 9.1 und PyInstaller-Paketbau) wurden alle drei Original-Produktlogos (`Logo_Glide-03.svg`, `Logo_Steps-03.svg`, `Logo_Chess-&-Chains-03.svg`, SHA-256 verifiziert) als sichere Markenressourcen (`glide_shell/brand_assets/*.{svg,png}`, ohne externe DTD, mit 256-px-PNG-Fallback) integriert und in `shell_uebernehmen.py`, `framework_checkpoint.py`, `package_sources.py`, `abgleich_07.py`, `baue_app.py` und `.gitattributes` verankert. `ECOSYSTEM_CATALOG.json` (`2026.11.29`) führt Glide, STEPS und Chess & Chains in fester Reihenfolge mit den vollständigen offiziellen GitHub-Beschreibungen (abgerufen 29.11.2026, EN + DE) und getrennter Kurzbeschreibung. `glide_bento/marketing.py` (`CatalogLogoProvider` mit `BoundedCache`, `ProductCard` mit 80-px-Logo, Vollbeschreibung und „Diese Anwendung“/„This app“-Badge im Host-Akzent, `PortfolioView` mit Standard `include_current=True`) ist produktiv in Glide („Hilfe › Weitere Programme …“, „Über Glide“, Komponenten-Galerie) eingebunden; T375, T376, T377 (3 Host-Identitäten), T378 (inkl. Defektgegenproben), T379 und 9 Sichtnachweise belegt. E07A/E07B um verbindliche Marketing-Abnahmekriterien erweitert; Commit lokal vorbereitet, Push wartet auf ausdrückliche Inhaberfreigabe.

**E06-Abschlusskorrektur & E07-Freigabe (29.11.2026, V1.101, Bento 0.4.1).** Windows-Python-3.14-Kodierungsfehler (`UnicodeEncodeError` in `glide_bento/selftest.py` unter `-I`/`cp1252`, aufgedeckt in GitHub-Lauf `46280234368` auf `f5713b88` bei Schritt 140) behoben: `BentoSelftestRunner._emit` schützt nicht-darstellbare Zeichen stromlokal per `backslashreplace` ohne globale `sys.stdout`-Mutation; `test_framework_checkpoint.py` nutzt explizites `-X utf8` + striktes `encoding="utf-8"` sowie eine zusätzliche `cp1252`-Gegenprobe, ergänzt durch Unit-Regression und Gegenprobe in `test_bento_components.py`. Nach D104 auf **Glide Bento 0.4.1** und **Glide-System V1.101** angehoben; `glide_shell` bleibt unverändert auf **0.11.0** (`SHELL_COMPAT_SINCE = "0.6.2"`, `SHELL_MIN_VERSION = "0.11.0"`). Nach vollständig grüner GitHub-Matrix (inkl. Windows-Tk-9.1-Vollprüfung und PyInstaller-Paketbau) entstehen der finale `git-blobs`-Checkpoint und die finalisierten Integrationsaufträge E07A/E07B.

**E06-Konsolidierung & Freigabevorbereitung (28./29.11.2026, V1.100).** Windows-CI-Befund auf `22be4548` (`LICENSE: veraltet` unter `core.autocrlf=true`) durch `.gitattributes` (`LICENSE`, `VERSION`, `GLIDE_SYSTEM_VERSION` → `text eol=lf`) behoben. Alle aktiven Einstiegs-, Architektur-, Daten-/Sicherheits-, Shell-0.11.0- (29 Module), Bento-0.4.0- (15 Module, 17 Visualisierungsbausteine, 55 Kompositionen) und DE/EN-Funktionsdokumentationen sowie dauerhafte Konsistenzprüfungen (`test_glide_system.py`) konsolidiert; alle 27 Gemini-Dateien als historischer Stand (19.–22.11.2026) markiert ([QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#e06-abschlussprüfung-und-freigabestand-28112026)). Beide Commits gehen auf Entwurfs-PR #201 (`claude/glide-sync-master-auftrag-ef27c1`); nach grüner GitHub-Matrix folgen finaler `git-blobs`-Checkpoint und Finalisierung von E07A/E07B.

**Fortsetzung E06 (28.11.2026).** Entwurfs-PR #201 steht auf `a5662506`. Checkpoint `a75783840fa855fe` aus diesem Commit erstellt und geprüft, Ablage `%USERPROFILE%\gq\codex-e06-35beedab\checkpoint`. Beide E07-Aufträge führen die neue Kennung. Ihre Übergabe wartet auf Freigabe. Der lokale QA-Nachlauf und die GitHub-Befunde stehen im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#qa-nachlauf-zu-a5662506-28112026).

**Ecosystem E03–E06 vor dem Commit (28.11.2026, V1.98, Shell 0.11.0, Bento 0.4.0, D110).** Softwarekatalog und Weitere Programme, Symbolbibliothek mit PNG/SVG-Import, Bento-Visualisierungen (17 Bausteine, 55 Kompositionen), Projektübersicht aus echten Daten, begrenzte Caches und Hintergrundaufträge, Galerie mit 78 Einträgen. CI-Befunde A/B behoben, Folgeprüfungen nachgeholt (drei vorbestehende Darstellungsfehler und ein Vertragskonflikt offen). Basis der Folgeprojekte korrigiert auf `7dcd8dc0`. Gemeinsamer Checkpoint `4e8758439cf3ffe7` (vor dem Commit) unter `%USERPROFILE%\gq\e06\checkpoint`; E07-A/B vorbereitet ([Entwicklungsplan §4.8.9–§4.8.10](Glide_Entwicklungsplan.md#4810-e03e05--umsetzung-anforderungsmatrix-und-messungen-28112026)). Kein Commit, kein Push.

**Ecosystem E02 (28.11.2026, V1.97, Shell 0.10.0, Bento 0.3.0).** Framework-Härtung: Farbrollen mit Theme-Provider, Einstellungsregister, allgemeine Bedienelemente und Arbeitsbereiche in der Shell, geordnetes Beenden, Konformitätsregel `host-api`, kontrollierte Aktualisierung mit Sicherung und Rückkehr, Übernahme aus dem Checkpoint; kompatibel seit 0.6.2. Checkpoint für E03: `35018623631ab6ad` unter `%USERPROFILE%\gq\e02\checkpoint` ([Entwicklungsplan §4.8.8](Glide_Entwicklungsplan.md#488-e02--framework-härtung-28112026)). Dabei entdeckt und lokal behoben: Der gepushte E01-Commit `f8b89359` ist in der GitHub-CI rot (Datenschutzprüfung, `test_release36`). Kein Commit, kein Push; nächster Schritt nach Freigabe: Commit E02, dann E03.

**Ecosystem E01 (28.11.2026, V1.96, Shell 0.9.1, Bento 0.3.0).** Konsolidierung: Begleitdateivertrag des KI-Arbeitsbereichs gehärtet (unlesbar/neuer → unverändert, schreibgeschützt), Vollwiederherstellung mit KI-Dokumenten repariert und bewiesen (T368), lokaler Framework-Checkpoint mit Snapshot-Kennung (T375), Roadmap E01–E08, Governance, Kompatibilitätsmatrix und vorbereitete Integrationsaufträge für STEPS und Chess & Chains ([Entwicklungsplan §4.8](Glide_Entwicklungsplan.md#48-glide-ecosystem-e01e08-ab-28112026), D109). Offen und Inhaberentscheidung: Git-Vorlage §4.8.7, App-Version (Empfehlung 1.2.0). Kein Commit, kein Push; PR #201 unverändert. Nächster Schritt: E02.

**Teil 06 (28.11.2026, V1.95, Shell 0.9.1).** KI-Arbeitsbereich mit Prompt-Management, Projekt- und Agentenprofilen, Kontextpaketen, Übergabe ohne Anbieterverbindung und Dokumentenbibliothek, ohne Formatwechsel ([Entwicklungsplan §4.7.9](Glide_Entwicklungsplan.md#479-teil-06-ki-arbeitsbereich-prompts-kontexte-dokumente-28112026)). Offene Entscheidungen: PDF-Parser, späteres Format 28, App-Version.

**Teil 05B (28.11.2026, V1.94).** Datensicherheit abgeschlossen bis auf native Plattformen, Lieferung und menschliche Abnahme; Übersicht und Nachweise im [Entwicklungsplan §4.7.8](Glide_Entwicklungsplan.md#478-teil-05b-abschluss-datensicherheit-28112026), Datenvertrag für Teil 06 im [Datenvertrag](../01_Repository/Glide/docs/06_DATA_BACKUP_MIGRATION.md#datenvertrag-für-teil-06-dokumente-prompts-ki-kontexte). Kein Commit, kein Push; PR #201 unverändert.

**Teil 05 (27.11.2026, V1.93, Aufgabenformat 27, Skill 1.5).** Arbeitskopie ist dieser Worktree auf `claude/glide-sync-master-auftrag-ef27c1` (Basis `dfcbae7f`). Dauerhafte Eingabeentwürfe umgesetzt und mit echtem Prozessabbruch geprüft. Format 27 (D107) mit stabilen Kapitelankern, Kapitelverweisen und Navigationsort umgesetzt und mit Migration, Rückweg und Neuerformat-Schutz geprüft. Vertrag und offene Punkte im [Entwicklungsplan für Teil 05](Glide_Entwicklungsplan.md#477-teil-05-datensicherheit-wiederherstellung-und-migration-27112026). Offen sind DS-03 bis DS-06, DS-08 bis DS-10, die Leseposition über Neustarts, das Leeren ganzer Bereiche, die Sechs-Punkte-Griffe und die Sicherheitsübersicht.

**Teil 04 (27.11.2026, Glide 1.0.3, V1.92).** Echte Inline-Erfassung, neue Seitenleistenmenüs und gemeinsame Sucheingabe-Geometrie liegen im Arbeitsbranch. Entwicklungsstand, Versionsmatrix und Migrationsgrenzen im [Entwicklungsplan für Teil 04](Glide_Entwicklungsplan.md#476-teil-04-inline-eingabe-und-seitenleiste-27112026), Prüfbelege im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#master-serie-teil-04-inline-erfassung-und-seitenleiste-27112026). Bei Teil 05 zuerst Wiederherstellung und Migrationsvertrag für stabile Anker, Positionen, Entwürfe und Navigationsorte bearbeiten. Die Sammelaktion zum Leeren wartet auf den dort beschriebenen Wiederherstellungsnachweis.

**Entwicklungsstand nach Glide 1.0.3 (Ziel 1.1.0, 26.11.2026, damals Branch `feature/glide-1-1-product-experience`, seit PR #199 in `main`):** Bento 0.2.0 (Bandmodell mit `span=2`, Host-Token-Vertrag Variante C, Retention), Leerzustände WA-52 (ohne Showcase-Erkundung), drei Referenzvorlagen L4 DE/EN, ruhiger Umgang mit verstrichenen Fristen WA-53, Gegenprüfung im Release-Workflow; Glide-System V1.88, `VERSION` unverändert 1.0.3 (kein Versionswechsel, keine Lieferung). Arbeitsprotokoll, offene Inhaberentscheidungen und Phase F: [Entwicklungsplan, Umsetzungsstand nach 1.0.3](Glide_Entwicklungsplan.md#46-umsetzungsstand-glide-110-arbeitsprotokoll-26112026); Prüfstand: [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#entwicklungsstand-nach-glide-103-ziel-110-26112026); Befund v1.0.3 ohne Dateien und Freigabeprozedur: [Veröffentlichung](../01_Repository/Glide/docs/10_VEROEFFENTLICHUNG.md#befund-v103-ohne-downloaddateien-26112026). Für Agenten: zuerst diesen Umsetzungsstand im Entwicklungsplan lesen; Prüfkopien außerhalb OneDrive (Werkzeugtests mit Dateikopien scheitern sonst an Dateiattributen).

**Aktueller Stand (24.11.2026):**
1. **Veröffentlichter Release:** Der erste öffentliche Prerelease **Glide 1.0.2** (Tag `v1.0.2`, Release-ID `265691060`, Commit `7dcd8dc04366f88943fa17827882cef4d81421b8`) ist auf GitHub mit 5 verifizierten Hauptartefakten (`Glide-1.0.2-macos-arm64.dmg`, `Glide-1.0.2-macos-arm64.tar.gz`, `Glide-1.0.2-windows-x64-setup.exe`, `Glide-1.0.2-windows-x64.zip`, `glide-to-do-skill-v1.0.2.zip`) und deterministischen SHA-256-Prüfsummen publiziert.
2. **Integrierter Entwicklungsstand (main, Glide 1.0.3, V1.87):** PR #196 hat das **Glide Bento Box System 0.1.0** (Ebene B, D100) integriert: Saubere Dreischichtenarchitektur (Ebene A: Glide-Anwendung -> Ebene B: Bento-Komposition `glide_bento` -> Ebene C: Framework Shell `glide_shell`). Die Startseite von Glide (`render_home`, `home_column_count`) nutzt BentoLayoutPlanner und BentoCard unter Wahrung von Format 26, Nutzereinstellungen, Render-Retention und Kachelauswahl.
3. **Ganzheitliche Post-Release-Produktstrategie (PR #198):** Vollständige Korrektur und Konsolidierung für Glide 1.0.3 über alle 9 Arbeitspakete (A–I): Bereinigung aller README-/Download-Inkonsistenzen, 14 führende Post-Release-Themenfelder in `docs/DOKUMENTENPFLEGE.md`, 10-Punkte-Checkliste in `AGENTS.md`, 28-Feature-Matrix & 18 R-Schema-Spezifikationen (inkl. L1–L5) im Entwicklungsplan, 14 vollständige Entscheidungsvorlagen (M01–M14 inkl. 5 Varianten für MCP M04) in `docs/decisions/POST_RELEASE_ENTSCHEIDUNGSVORLAGEN.md`, 15 Bento-Komponenten & Multi-Span-Reflow-Engine in `docs/GLIDE_BENTO_SYSTEM_KONZEPT.md`, führende Marketing-, Storyboard- & Community-Strategie in `00_Arbeitsvorbereitung/Glide_Marketing_und_Launch.md` sowie Paketmanager- & Kompatibilitätsmatrix in `docs/10_VEROEFFENTLICHUNG.md`.
4. **Qualitätssicherung:** 19/19 CI-Grundstufenschritte, alle 41 Startseiten-Unit-Tests, 20 T340-Regressionstests, `test_startseite3332.py`, die neuen Bento-Suiten T341–T344, der autonome 13/13 Selbsttest sowie `standpruefung.py` (154/154 Dokumente fehlerfrei) sind grün.

---

### Glide Bento Box System 0.1.0 (D100, Ebene B, Glide 1.0.2, 24.11.2026)

- **Schichtenarchitektur & Unabhängigkeit (D100):** Einführung von `glide_bento` als wiederverwendbare Ebene B zwischen Glide-Anwendung (Ebene A) und Framework Shell (Ebene C). `glide_bento` importiert keine Module aus Ebene A (erzwungen durch T341).
- **Komponentenbibliothek:** Universelle abgerundete Karten (`BentoCard`, `BentoHeader`), adaptive Inhaltsbausteine (`BentoMetric`, `BentoActions`, `BentoEmptyState`, `BentoDivider`). Volle Unterstützung für Tastaturfokus, Barrierefreiheit, Tooltips und Glass-Backdrop-Effekte.
- **Deterministischer Layout-Planner:** `BentoLayoutPlanner` berechnet mathematisch exakt und Tk-frei Spaltenzahlen, Schwellenwerte (616 / 932 px) und Greedy-Gewichtsverteilungen.
- **Responsives Raster:** `BentoGrid` führt adaptive Spaltenanordnungen mit automatischer Entprellung und Reflow-Planung durch.
- **Pilot-Integration Startseite:** `render_home` und `home_column_count` in `app.pyw` nutzen BentoLayoutPlanner und BentoCard via stabiler Render-Retention-Fabrik `make_bento_card`. Alle bestehenden Kacheln und Optionen bleiben erhalten.
- **Autonomie & Portabilität:** Eigenständiger 13/13 Selbsttest (`python3 -B -m glide_bento.selftest`) und interaktive Demogalerie (`python3 -B -m glide_bento.demo`). Erfolgreich in isolierter Umgebung ohne Glide-Checkout verifiziert.
- **Testabdeckung:** T341 (Modul- und Importisolierung, 4 Tests), T342 (Layout-Planner & Schwellen, 8 Tests), T343 (Komponenten & Interaktion unter Tk, 7 Tests), T344 (BentoGrid-Geometrie & Überlappungsfreiheit, 2 Tests).
- **Dokumentation & Skills:** `GLIDE_BENTO_SYSTEM_KONZEPT.md`, `BENTO_DESIGN_CONTRACT.md`, `README.de.md`, `README.md`, Systemregister V1.87 (M112–M121), und Agent-Skill `glide-bento` unter `.agents/skills/` und `.claude/skills/`.

> [!IMPORTANT]
> **Release 1.0 (D93) – Soll-Ist**
> - **Etappe 1: Skill komplettieren (K4 & K5):** ✅ abgeschlossen (PR #130, PR #133, V1.39, T328)
> - **Etappe 2: Mehrsprachigkeit (i18n DE/EN):** ✅ abgeschlossen: gesamte Oberfläche, Handbuch, Austauschformat und KI-Ausgabe (V1.70–V1.79, T335), englische Schnellerfassung (V1.81)
> - **Glide Shell:** ✅ abgeschlossen: `glide_shell` 0.6.2 mit Demonstrationshost, Referenzhost (T337), Selbsttest, Anleitung, KI-Handbuch und Bausteinen D94–D98 (V1.64–V1.69), WA-49 (V1.83) sowie Befehlsverlauf und App-Host als Konzeptphasen 4 und 5 (V1.84, D99)
> - **Etappe 3: Paketierung & Installer:** ✅ technisch fertig; macOS-Paket und DMG lokal gebaut und geprüft, Windows-Installer in der CI. Homebrew-/winget-Vorlagen nicht eingereicht.
> - **Etappe 4: Release & Veröffentlichung:** ✅ Erster öffentlicher Prerelease v1.0.2 veröffentlicht (23.11.2026, Tag `v1.0.2`); Homebrew/winget-Vorlagen mit verifizierten Prüfsummen vorbereitet; Einreichung bleibt nach Tor I3 (D43) dem Inhaber vorbehalten.
>
> **Erste Handgriffe einer neuen Sitzung:** aktuellen `main` holen, offene PRs und ihre CI prüfen, dann [Entwicklungsplan §3](Glide_Entwicklungsplan.md) und [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) lesen. Keine Releases, Tags, Force-Pushes oder Einreichungen ohne ausdrückliche Freigabe.

---


### Menschliche Sicht- und Bedienabnahme Release 1.0 (Etappe 2) & Layout-Verfeinerung (23.11.2026)

- **Menschliche Abnahme durchgeführt:** Alle 5 Prüfschritte aus `00_Arbeitsvorbereitung/Glide_Manuelle_Pruefung.md` wurden durch den Inhaber auf dem Kandidatenstand durchlaufen und positiv abgenommen.
- **Dynamischer Sprachwechsel (Schritt 1):** `refresh_sidebar_locale()` aktualisiert Seitenleisten-Titel (Seiten/Pages, Listen/Lists, Notizen/Notes, Zeichnungen/Drawings) und Tooltips bei Sprachwechsel in `apply_settings()` sofort ohne Neustart.
- **Adaptiver Zuschnitt von Titelbildern (Schritt 2):** `make_page_cover(..., adaptive=True)` mit `COVER_RATIO = 0.34`, `COVER_MAX_HEIGHT = 240`, `COVER_FOCUS = 0.38`, `COVER_MAX_UPSCALE = 1.5` verhindert vertikale Verzerrung und zentriert das Bild optimal.
- **Zeichnungen als kompakter Eckstempel (Schritt 2):** Pixel-Zeichnungen als Cover sitzen als 56px-Miniatur (`CORNER_COVER_SIZE = 56`) oben rechts in der Lesespalte und scrollen mit dem Text (`show_corner_cover`, `layout_corner_cover`, `place_corner_cover`).
- **Fußleisten-Dichte (Schritt 2):** `sync_foot_density()` blendet „Erwähnt ohne Verweis …“ bei minimaler Kopfstufe (`minimal`) aus, so dass die Fußzeile einzeilig bleibt.
- **Kollisionsfreier Bild- und Tabellenumfluss (Schritt 2):** `imgflow:right` und `cornerflow` erzwingen `wrap='word'` im Umflussbereich, so dass Tabellen und Bildflächen niemals überlappen. Stadtseiten mit Tabellen (Wuppertal, Berlin) nutzen im Showcase linksbündige Bilder (`mode='left'`), und alle 3 Modi (`left`, `center`, `right`) sind im Showcase vertreten.
- **Tastatur & Editor (Schritte 3 & 4):** Vom Inhaber vollständig positiv abgenommen („Passt komplett“, „Funktioniert perfekt!“).
- **Natürliche Datumswörter (Schritt 5):** `parse_due_words` erkennt „today“, „heute“, „tomorrow“, „morgen“, „yesterday“, „gestern“ im Datumsfeld und Kalenderdialog.
- **Geprüfter Stand:** `pruefe_showcase.py` (DE und EN), `ci_grundstufe.py` (19/19 Schritte), `standpruefung.py` (148 Dokumente) und `test_release_1_0_2_regressions.py` (T340, 20/20 Tests mit realistischer UI-Integration für Titelbild, Umfluss, Ecksymbol, Sprachwechsel, Fälligkeit und Persistenz) vollständig grün; `07_Python-Versionen` bytegleich abgeglichen.


### Multi-Agent Readiness & Verified Reuse (V1.86, Shell 0.6.2, 23.11.2026)

- **Agentenübergreifender Einstieg (T338):** Schlanker `AGENTS.md` in der Repository-Wurzel, `glide-shell`-Skill unter `.agents/skills/` gespiegelt zu `.claude/skills/`, `.github/copilot-instructions.md` und `.gemini/settings.json` ergänzt. Trennung von Produkt-Skill `glide-to-do` und Shell-Entwicklungsskill strikt gewahrt.
- **Reproduzierbare & transaktionssichere Übernahme (T331, 36 Tests):** `shell_uebernehmen.py` mit vollständiger Erfassung von Rollback-Fehlern ohne `pass`, atomarer `BootstrapTransaction` (auch für eigenständigen `bootstrap_agenten()`-Aufruf), synchronisierter Manifest-Integrität zu `selftest.py` (Ausschluss maskierter lokaler Änderungen, expliziter Fehlerausweis bei fehlendem/ungültigem Manifest), sicheren zsh-/bash-Kommandos (`shlex.quote`) und terminierenden PowerShell-Befehlen (`Set-Location -LiteralPath ... -ErrorAction Stop;`), Bereinigung doppelter Skill-Generatorblöcke, Symlink- und Dateitypschutz (`is_symlink()` vor `exists()`, Abweisung externer Ziele vor Mutation), Schutz vor unvollständigen Snapshots, RFC-3986-URL-Quoting für Pfade mit Leerzeichen/Klammern (`%20`, `%28`, `%29`) sowie 10 Fehlerszenarien in der Regressionsprüfung nachgewiesen.
- **Verschachtelte Layouts, Bootstrap-Inhaltsprüfung & Status:** Ermittlung der Projektwurzel anhand von Markern oder Python-Layouts sowie Vorgabe per `--projekt-root`. `--pruefen --agenten-bootstrap` mit Statusdifferenzierung (`korrekt verwaltet`, `gültig angepasst`, `veraltet`, `beschädigt`, `nicht vorhanden`, `nicht überprüfbar`). Dynamische relative POSIX-Links in `AGENTS.md` und Skills für beliebige Ordnertiefen.
- **Selbsttest & Spoofing-Schutz (T333, 13/13):** Autonome Validierung über `SHELL_MANIFEST.json` ohne Glide-Checkout, inklusive Pfad- und Symlinksicherheit sowie gehärteter Quellbaum-Erkennung.
- **Multi-Host UI-Provider-Isolation & B15-GUI-Abnahme (T336, 15 Tests):** Hierarchischer Fallback (`widget` → `toplevel` → global) für Schriften, Verläufe und Glyphenmetrik mit 4-Argument-Signatur. Echte Tk-Integrationsprüfung (860x700 und 1280x800) für ButtonFlow, B15-Klemmung, Tastaturnavigation und Modalfokus.
- **Substanzielle Designvertrag-Konsistenzprüfung (T339, 9 Tests):** Inhaltliche Verifikation von P1–P6, B15, B11, B01/B16, B03, B10/B12/B14, WCAG AA Kontrast (4.5:1 Text, 3:1 UI), Fokus/Tastatur, 13 Shell-Schnittstellen und Markengrenzen inklusive 6 Negativgegenproben.
- **End-to-End-Referenzhost & Consumer-Projekte (T337, 5 Tests):** Testprojekt A (vollständig isolierter AppHost mit Dialogen und Timern), Testprojekt B (historischer Upgrade 0.5.0 Commit `3c91e0c8` auf 0.6.2 unter Erhalt aller Host-Dateien und Konfigurationen) und Testprojekt C (Diagnose beschädigter Installationen und `python -O` Selbsttest).
- **Prüfergebnis:** CI-Grundstufe (19/19) und alle Shell-Suiten (109 Tests) lokal bestanden. PR #195 führt die CI-Matrix auf GitHub.

## 0. Sofortübergabe WA-41 – zuerst lesen

> [!IMPORTANT]
> Diese Überschrift bleibt als bestehendes Linkziel im Gesamtsystem unverändert erhalten. Sie betrifft die historische Fehleruntersuchung zur Systemstabilität; aktuelle operative Entwicklungsprioritäten stehen in [Abschnitt 3](#3-nächste-arbeit-und-handlungsanweisungen).

- **WA-41A:** Sporadische Interpreter-/Prozessfehler auf PC-02 Intel, unter anderem `0xC0000005`, `0xC0000409`, „Executing a cache“. WHEA-/Systembefunde sind eine Hardware-Spur, kein abschließend bewiesener CPU-Defekt.
- **WA-41B:** Einmalig abweichender gespeicherter/geladener künstlicher Bestand; konkrete betroffene Felder und Ursache ungeklärt, kein belegter Verlust echter Nutzerdaten. Beide Spuren getrennt erhalten.
- **AMD-Gegenlauf:** Zehn isolierte AMD-Prozesse waren grün; vollständige Suiten erzeugten UUIDs/Zeitstempel selbst. Kein byteidentischer Intel-Replay und kein Ursachenbeweis. Siehe [AMD-Nachweis](https://github.com/n05a-design/glide-to-do/blob/40c20fd62db6ec31b4e3668dfc9e7f1550f67974/01_Repository/Glide/tests/qa-3.48.0/amd_vergleich_2026-10-27/README.md) und [Gerätevergleich](https://github.com/n05a-design/glide-to-do/blob/f1a5b5b6e0f97f2b5eab1ac552999c33c6416e69/01_Repository/Glide/tests/qa-3.49.0/geraetevergleich_2026-10-29/README.md).
- **Stabilitäts-Vorgabe:** BIOS-/CPU-Einstellungen nicht ändern, keine unnötige neue Stressserie am instabilen PC-02. Keine spekulativen Mengenschranken, kein Chunking oder willkürliches `gc.collect()` als angeblicher Fix. Historischen Referenzstand und Originalkriterien bewahren.
- **Dokumentierte Referenzen:** [Ursachenanalyse](https://github.com/n05a-design/glide-to-do/blob/40c20fd62db6ec31b4e3668dfc9e7f1550f67974/01_Repository/Glide/tests/qa-3.48.0/wa41_2026-10-27/README.md), [Python-Vergleich](https://github.com/n05a-design/glide-to-do/blob/40c20fd62db6ec31b4e3668dfc9e7f1550f67974/01_Repository/Glide/tests/qa-3.48.0/python315_vergleich_2026-10-27/README.md), [WHEA-/Lastbefunde und Dumpinventar](https://github.com/n05a-design/glide-to-do/blob/594f4c85eb60370a44282b06fcb8017df8181d70/01_Repository/Glide/tests/qa-3.50.5/abnahme_2026-11-05/aufbewahrung.json), [470-Dateien-Referenz](https://github.com/n05a-design/glide-to-do/blob/594f4c85eb60370a44282b06fcb8017df8181d70/01_Repository/Glide/tests/qa-3.50.5/abnahme_2026-11-05/aufbewahrung.json). Spätere Schutzfunktionen und Lieferungen schließen diese Ursachenfragen nicht.
- **Geschützte lokale Bestände:** `01_Repository/Glide/tests/qa-3.48.0/lokale_belege/eingang/initial.json` und `lokale_belege/minidumps/`; [Sicherungsmanifest](https://github.com/n05a-design/glide-to-do/blob/594f4c85eb60370a44282b06fcb8017df8181d70/01_Repository/Glide/tests/qa-3.50.5/abnahme_2026-11-05/aufbewahrung.json). Anfangsbestand 28.548.872 Bytes, SHA-256 `a3b8c0cac4c72e1820e71730ad78e312f2a30338678fbcfe2a2b6d91dae081f4`. Acht bekannte Minidumps sind keine FullMemory-Aufnahmen. Ein früher genannter externer Exportordner wurde nicht lokal bestätigt; keine Originale löschen.
- **Ablagegrenze:** Dumps, Rohlogs und lokale Eingänge bleiben Git-ausgeschlossen und sind bei Rechnerwechsel ausdrücklich geschützt zu übertragen. Temporärpfade und Runtimeorte aus alten Berichten vor Wiederverwendung prüfen; Version, `sys.executable`, Tk und Binärhashes erfassen. Der Standardbefehl `python` ist kein Laufzeitnachweis.

---

## 1. Tatsächlicher Stand

| Achse | Stand |
|---|---|
| **Version & Schemata** | **Glide 1.0.3** (Quellstand mit Funktionen für Kandidat 1.1.0) · Aufgabenformat **26** · Einstellungen **2** · Vorlagen **2** · Glide-System **V1.90** (Register und Zählungen in [Glide-System](../01_Repository/Glide/src/glide/README.md)) |
| **Bento Box System `glide_bento`** | **0.3.0** im Quellstand (Teil 02: Shell-Mindestversion 0.7.0, Galerie-Einträge; seit PR #199 Bandmodell, Host-Token-Vertrag C, Retention); geliefert ist 0.1.0 (D100, V1.87). UI-Kompositionsschicht (Ebene B) mit Tokens, Context, Specs, deterministischem LayoutPlanner (1–3 Spalten, Schwellen 616 / 932 px), BentoCard, BentoGrid, Komponenten (Metric, Actions, EmptyState, Divider), Startseiten-Pilot (`render_home`), Selbsttest (13/13), Demo und Suiten T341–T344. |
| **Meilenstein Release 1.0** | Feature Freeze (D93). Skill, Lokalisierung, Shell, Paketbau und menschliche Sicht- und Bedienabnahme (23.11.2026) sind vollständig abgeschlossen; offen sind nur Veröffentlichung und Paketmanager-Einreichung nach Inhaberfreigabe. |
| **Agenten-Skill `glide-to-do` (1.0.0)** | **WA-61 (K1, K2, K3, K4, K5 vollständig):** Zentrierte Skill-Implementierung unter `01_Repository/Glide/skills/glide-to-do/`. Formatkopplung an Format 26 über `abdeckung.json`.<br/>- **K1:** Grundskill auf Austauschformat 2.<br/>- **K2:** Labels an Ordnern und Listen, Labelfarbe, KI-Prompt-Schärfung.<br/>- **K3 (E-K5 Option A):** Automatische dateibasierte Vorsicherung vor Import (`vor_import_*.glidebackup`), Markdown-Listen (`markdown` -> `rich_note` mit Checkbox-Aufgabenextraktion), Ordnerarten (`library`, `journal`, `standard`), Wiederholungsregeln (`repeat` tolerant EN/DE mit `kind`-Rundlauf), Erinnerungen (`reminder` relativ/fest).<br/>- **K4 (Bilder/Anhänge):** ZIP-Container (`.glideexchange`/`.zip`) mit Zip-Slip-Schutz (`inspect_exchange_archive`), physischer Import von Anhängen (`ATTACHMENTS_DIR`) mit Prüfsummen- und Namenskonfliktbereinigung (`store_attachment`), Galerie-Listen (`list_kind: "gallery"`), Seiten-Cover (`cover`), Markdown-Bildauflösung in Notizen, Paketausgabe (`write_exchange_package`), atomares Rollback bei Importfehlern.<br/>- **K5 (Verteilung):** `MANIFEST.json` mit Hashes aller 18 Skill-Dateien, `VERTEILUNG.md` für Claude Desktop, Cursor, Gemini CLI, ChatGPT/Web-LLMs, App-Menüfunktion `export_agent_skill`, Release-Workflow (`glide-to-do-skill-v$VERSION.zip`). T327 (`test_austausch_k3.py`, 6/6 OK), T328 (`test_austausch_k4.py`, 9/9 OK), T321 (18/18 OK). |
| **Shell-Paket `glide_shell`** | Abgeschlossen: Unterpaket `src/glide/glide_shell` mit `SHELL_VERSION` 0.6.2, Demonstrationshost, Referenzhost (T337), Selbsttest (13/13), Anleitung DE/EN und [KI-Handbuch](../01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md); Übernahme in Folgeprojekte mit `scripts/pflege/shell_uebernehmen.py`. Weitere Shell-Arbeit nur aus konkretem Bedarf. |
| **Prüfstand** | Führend ist der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) mit dem lokalen macOS-Volllauf, Paket und DMG der Release-Runde 1.0.2. |
| **Lieferstand** | `07_Python-Versionen` wird in der Produktionsrunde 1.0.2 mit `abgleich_07.py` und SHA-256 auf den Quellstand gebracht. |
| **Ablage-Schutz** | Unberührt und NICHT in Git: `20_Grafik_Master/09_Inspiration/`, `GLIDE_STEPS_GESAMTAUDIT_V2_2026-11-10/`, `glide_master_audit_bericht.md` und `SQLite-Copyright.md`. Diese Pfade dürfen unter keinen Umständen gestaget oder committet werden. |


---

## 2. Zuständige Dokumente und Autoritätsmatrix

In diesem Projekt gilt die Regel **„Ein Thema, ein führendes Dokument“**. Kein Dokument dupliziert die Autorität eines anderen.

```mermaid
flowchart TD
    AR["ARBEITSRICHTUNG.md<br/>(Verbindliche Entscheidungen D01–D99)"] --> EP["Glide_Entwicklungsplan.md<br/>(Gesamter Arbeitsvorrat & Historie)"]
    MPLAN["Glide_Meilenstein_v1_Plan.md<br/>(Verbindlicher Schnittpunkt Release 1.0)"] --> EP
    ISSUE["GitHub Issue #129<br/>(Meilenstein-Tracking v1.0.0)"] --> MPLAN
    PC["01_PRODUCT_CONSTRAINTS.md<br/>(Unverrückbare Produktgrenzen)"] --> EP
    EP --> PROD["01_Repository/Glide/src/glide<br/>(Quellcode & Implementierung)"]
    DR["DESIGN_RICHTLINIEN.md<br/>(Gestaltungsregister, Farben, Schriften)"] --> PROD
    SK["GLIDE_SHELL_FRAMEWORK_KONZEPT.md<br/>(Shell-Grenzen und Entkopplungsziel)"] --> PROD
    PROD --> QA["07_QA_BERICHT.md<br/>(Prüfergebnisse, CI-Status, Plattformbelege)"]
    PROD --> MAN["Glide_Manuelle_Pruefung.md<br/>(Menschliche Abnahmeliste für Inhaber)"]
    DP["DOKUMENTENPFLEGE.md<br/>(Konsistenzmatrix bei Versionswechsel)"] --> PROD
    UEB["Glide_Uebergabe.md<br/>(Einstieg & Handover für KI-Agenten)"] --> MPLAN
```

| Dokument | Führende Zuständigkeit |
|---|---|
| [`00_Arbeitsvorbereitung/Glide_Meilenstein_v1_Plan.md`](Glide_Meilenstein_v1_Plan.md) | **Verbindlicher Meilenstein- und Fahrplan Version 1.0 (D93):** Definiert den exakten Scope Freeze, die vier Etappen bis zum öffentlichen Release sowie Paketmanager-Ziele (Homebrew, winget). |
| [GitHub Issue #129](https://github.com/n05a-design/glide-to-do/issues/129) | **Öffentliches Meilenstein-Tracking:** Führt den aktuellen Fortschritt der fünf Meilenstein-Kernelemente. |
| [`00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md`](Glide_Entwicklungsplan.md) | **Einziges Planungsdokument:** Führt den gesamten Arbeitsvorrat ([§Aktueller Arbeitsvorrat](Glide_Entwicklungsplan.md#aktueller-arbeitsvorrat)), historische Sprints und chronologische Umsetzungsberichte ([§21.98](Glide_Entwicklungsplan.md#2198-richtungsentscheidungen-zur-shell-trennung-d86d90-15112026)–[§21.110](Glide_Entwicklungsplan.md#21110-agenten-skill-pakete-k4--k5-bilderanhänge-im-austausch--verteilung-17112026)). Es entsteht kein zweiter Backlog! |
| [`01_Repository/Glide/docs/ARBEITSRICHTUNG.md`](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md) | **Verbindliche Architektur- und Prozessentscheidungen:** Register D01 bis D93 (D93: Release 1.0 Meilensteinschnitt). |
| [`01_Repository/Glide/docs/01_PRODUCT_CONSTRAINTS.md`](../01_Repository/Glide/docs/01_PRODUCT_CONSTRAINTS.md) | **Produktgrenzen:** Was Glide bewusst ist und was es strikt ausschließt (kein Cloud-Sync, keine Telemetrie, keine Online-Konten, Offline-First). |
| [`01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md`](../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) | **Gestaltungsregister & UI-Verträge:** Typografie (Rubik, DM Mono, DM Serif Display, Charis SIL), Farben, Abstände, Randmaße und verbindliche D83-Regeln. |
| [`01_Repository/Glide/docs/07_QA_BERICHT.md`](../01_Repository/Glide/docs/07_QA_BERICHT.md) | **Prüf- und Lieferstände:** Führt die tatsächlichen Testergebnisse, CI-Status, Plattformnachweise und Grenzwerte geordnet nach Version und Commit. |
| [`00_Arbeitsvorbereitung/Glide_Manuelle_Pruefung.md`](Glide_Manuelle_Pruefung.md) | **Menschliche Abnahmeliste:** Fälle, die ausschließlich vom Inhaber interaktiv am Mac geprüft werden können (DPI, Sicht, Bedienung). |
| [`01_Repository/Glide/docs/DOKUMENTENPFLEGE.md`](../01_Repository/Glide/docs/DOKUMENTENPFLEGE.md) | **Pflegematrix:** Regelt, welche Dateien bei Versionswechsel, Merges oder neuen Modulen zwingend synchron nachgezogen werden müssen. |
| [`01_Repository/Glide/docs/GLIDE_SHELL_FRAMEWORK_KONZEPT.md`](../01_Repository/Glide/docs/GLIDE_SHELL_FRAMEWORK_KONZEPT.md) | **Shell-Grenzen und Entkopplungsziel** (abgeschlossen nach D99; Bausteine und Grenzen von `glide_shell` und Demonstrationshost). |
| [`01_Repository/Glide/AGENTS.md`](../01_Repository/Glide/AGENTS.md) | **Agenten-Regeln:** Repository-spezifische Richtlinien für autonome Agenten. |

---

## 3. Nächste Arbeit und Handlungsanweisungen

Der Einstellungsdialog samt stabiler Rückspeicherung (§21.121) ist in PR #148 gemergt; Seiteneditor, Aktionsfeedback, Tastenkürzel-Modifier, Aufgabeninspektor, Kalenderfelder, Editorstatus und Mehr-Menü (§§21.122–21.124) sind mit PR #150 in `main`. PR #154 (Governance/English-first) und PR #156 (Ansichtenreparatur) sind ebenfalls gemergt. Die lokale Fortsetzung (§§21.144–21.145) lokalisiert Statusmeldungen, Werkzeugwahl, Anzeigeprofile, Referenz-/Vorschauknöpfe, Zoom und Kontextmenüs des Zeicheneditors. Animationsleiste, Mehr-Menü-Inhalte, weitere Dialoge sowie Zeichen-/Exportmeldungen bleiben offen. Die menschliche DE/EN-Sicht-/Bedienabnahme ist in der [manuellen Prüfliste](Glide_Manuelle_Pruefung.md#offene-sicht-und-bedienabnahme-deen-release-10-etappe-2) ausdrücklich offen. Wiki-Inhalte/Synchronisation sind nach I11 B nicht ausgewählt; E-P1–E-P5 sowie sonstige Funktionsvorschläge werden dadurch nicht ausgewählt. Release-, Konto- und Produktentscheidungen bleiben beim Inhaber.

**Nächster technischer Schnitt:** (1) Ergebnis des macOS-Workflows auf `17c06424` auswerten und rote Schritte beheben. (2) Stapel #161 → #164 nach Freigabe mergen. (3) Nächster Etappe-2-Schnitt im Zeicheneditor: Import- und Einfügevorschau, Bildfolgen-Dialog und -Export, Symbolvorschau, Farbwahl; danach Journal-Untermenü, `RoundedButton.action_text` und dynamische Undo-Texte appweit (Plan §21.151 D). Eine lokale Mac-Vollprüfung braucht einen ungestörten Rechner oder `--vordergrund`; lokal ist der Paketbau blockiert, weil der Quellenabruf für die Lizenzbasis nur im Hosted-CI erlaubt ist (QA-Bericht). Keine Tags/Release, Signierung/Notarisierung, Homebrew-/winget-Einreichung oder externe Kontoaktionen ohne Freigabe.

Der verbindliche Soll-Umfang steht im [Meilenstein-Plan Release 1.0](Glide_Meilenstein_v1_Plan.md); der aktuelle Masterprompt-Rest und die README-Nachpflege stehen im Entwicklungsplan [§21.118](Glide_Entwicklungsplan.md#21118-masterprompt-github-internationalisierung-und-verbleibender-soll-ist-umfang-18112026), [§21.119](Glide_Entwicklungsplan.md#21119-github-projektseite-deen-und-windows-prüftakt-18112026) und den i18n-Nachweisen [§21.122](Glide_Entwicklungsplan.md#21122-deen-lokalisierung-des-seiteneditors-aktionsfeedbacks-und-shell-modifier-19112026)–[§21.123](Glide_Entwicklungsplan.md#21123-deen-lokalisierung-des-aufgabeninspektors-und-seiner-kalenderfelder-19112026). Die nachfolgende technische Beschreibung ist Zielumfang, keine Behauptung, dass alle Punkte bereits umgesetzt oder veröffentlicht sind.

```mermaid
flowchart TD
    subgraph MEILENSTEIN ["Meilenstein Version 1.0 (v1.0.0)"]
        E1["Etappe 1: Skill komplettieren (K4 & K5)<br/><b>✅ ERLEDIGT (PR #130, V1.39)</b>"]
        E2["Etappe 2: Mehrsprachigkeit i18n DE/EN<br/><b>✅ ERLEDIGT</b>"]
        E3["Etappe 3: Paketbau, Installer & Paketmanager<br/><b>◐ VORBEREITET, NICHT EINGEREICHT</b>"]
        E4["Etappe 4: Release Cut v1.0.0 & Veröffentlichung<br/><b>◐ QUELLCUT GEMERGT, RELEASE OFFEN</b>"]
        E1 --> E2 --> E3 --> E4
    end

    subgraph POST ["Post-1.0 Arbeiten (Version 1.1+)"]
        P3["CalDAV & zusätzliche Sprachen"]
    end

    E4 -.->|Nach Release 1.0| POST
```

---

### Status der Etappen bis Release 1.0

- **Etappe 1 (Skill K4 & K5):** Vollständige Dateianhang-Unterstützung im ZIP-Container, Bildauflösung, Export-Aktion, Manifest-Hashprüfung.
- **Etappe 2 (Mehrsprachigkeit i18n DE/EN) – erledigt:** Gesamte Oberfläche, Handbuch, Austauschformat, Startseite, Vorlagen, Showcase und Schnellerfassung sind zweisprachig.
- **Etappe 3 (Paketbau & Installer) – technische Vorbereitung erledigt:** Bauwege, Windows-Installer und Homebrew-/winget-Manifeste sind vorbereitet; externe Einreichung und Installationsprüfung fehlen.
- **Etappe 4 (Release Cut v1.0.0) – teilweise:** Quellstand 1.0.0 und Pflichtchecks von PR #138 sind in `main`; Tag, GitHub-Release, menschliche Abnahme sowie öffentliche Paketmanager-Einreichung fehlen.

---

### Lokalisierung (Etappe 2) – umgesetzt

#### Motivation & Ziel
Für die vorgesehene Verteilung über Homebrew und winget verlangt der Meilenstein vollständige Zweisprachigkeit (**Englisch und Deutsch**). Die Spracheinstellung existiert, aber der Integrationsstand deckt die Oberfläche nicht vollständig ab. Die folgenden Bereiche beschreiben den Soll-Umfang; die noch fehlende Arbeit ist im Entwicklungsplan nachgeführt.

#### Architektur & Moduldesign M100 (`src/glide/i18n.py`)
1. **Modulstatus:** Neues Modul M100 im [Glide-System](../01_Repository/Glide/src/glide/README.md), abgelegt unter `01_Repository/Glide/src/glide/i18n.py`.
2. **Technologische Randbedingungen:**
   - **Ausschließlich Python-Standardbibliothek** (`json`, `locale`, `os`, `pathlib`, `typing`). Keine externen Abhängigkeiten!
   - **Modulbudget (WA-50 / T322):** Jede Funktion/Methode höchstens 50 Zeilen Code, maximale Verschachtelungstiefe <= 15.
   - **Thread-sicher:** Sichere globale Zustandsspeicherung der aktiven Sprache.
3. **Katalogstruktur:**
   - JSON-basierte Übersetzungskataloge unter `01_Repository/Glide/src/glide/resources/locales/`:
     - `de.json` (deutsche Begriffe, Referenz- und Standardsprache)
     - `en.json` (englische Übersetzungen)
   - Flache oder hierarchische Punktschreibweise: `t("menu.file", "Datei")`, `t("sidebar.tasks", "Aufgaben")`, `t("dialog.settings.title", "Einstellungen")`.
4. **Kernfunktionen der Schnittstelle:**
   - `t(key: str, default: str | None = None, **kwargs) -> str`: Liefert die Übersetzung für `key`. Fehlt die Übersetzung, wird `default` zurückgegeben (oder der Schlüssel selbst, falls `default is None`). Platzhalter via Python-Formatierung (`t("status.saved_items", count=5)` -> `"5 Elemente gespeichert"`).
   - `set_locale(locale_code: str) -> None`: Setzt die aktive Sprache (`"de"`, `"en"` oder `"system"`).
   - `get_locale() -> str`: Liefert das aktuelle Sprachkürzel (`"de"` oder `"en"`).
   - `detect_system_locale() -> str`: Erkennt die Sprache des Betriebssystems über `locale.getlocale()` bzw. `locale.getdefaultlocale()`. Beginnt der Code mit `"de"`, wird `"de"` gewählt, sonst standardmäßig `"en"`.
5. **Persistenz in Einstellungen:**
   - `settings.json`: Neues Feld `"language": "system"` (Standard: `"system"`, Alternativen: `"de"`, `"en"`).
   - `settings_dialog.py`: Neues Dropdown-Feld *Sprache / Language* mit den Optionen:
     - `System (Automatisch)` / `System (Auto)`
     - `Deutsch`
     - `English`
   - Hinweis bei Sprachwechsel: Dynamische UI-Aktualisierung oder sauberer Hinweis „Sprachänderung wird nach Neustart vollständig wirksam“.
6. **Zu lokalisierende Oberflächenbereiche:**
   - **Menüleiste (`desktop_adapter.py`):** Menütitel (*Datei/File, Bearbeiten/Edit, Ansicht/View, Datenaustausch/Exchange, Hilfe/Help*), alle Menüeinträge und Tastenkürzeltexte.
   - **Seitenleiste:** Systemordner (*Eingang/Inbox, Heute/Today, Erledigt/Completed, Papierkorb/Trash*), Navigationsbereiche (*Aufgaben/Tasks, Listen/Lists, Ordner/Folders, Pinnwand/Pinboard, Zeichnen/Drawing, Notizen/Notes*).
   - **Dialoge:** Einstellungen, Suchdialog, Entlastungsbilanz, Tagesschau, Datenaustausch (Import/Export), Bestätigungsdialoge (*Löschen, Abbrechen, Speichern*).
   - **Status- & Feedbackmeldungen:** Speicherhinweise, Undo-Toasts, Fehleranzeigen.
7. **Qualitätssicherung & Tests:**
   - Neuer Test **T329** `tests/unit/test_i18n.py`:
     - Prüft Schlüsselparität: Jeder Schlüssel in `de.json` muss auch in `en.json` existieren (keine Lücken).
     - Platzhalterkonsistenz: Platzhalter (`{count}`, `{name}`) müssen in beiden Sprachen übereinstimmen.
     - Fallback-Verhalten: Unbekannte Schlüssel geben `default` oder `key` zurück (nie Abbruch).
     - Umschaltung und Locale-Erkennung isoliert getestet.
   - Systemregister: **V1.47 auf `main`** (M100, T329, 329 Test-/Werkzeugdateien); der nachgelagerte Undo-/Redo-Testfix `0a61a08f` ist noch nicht in `main`. Differenz und Prüfstatus in Plan §21.127 und QA-Bericht dokumentiert.

---

### Schritt 2: Etappe 3 – Paketbau, Installer & Paketmanager-Vorbereitung [TECHNISCH VORBEREITET; NICHT VERÖFFENTLICHT]

#### 1. macOS (Homebrew Cask)
- **Paket:** `.dmg` und `.tar.gz` werden über `.github/workflows/macos-paket.yml` gebaut (arm64 Apple Silicon).
- **Homebrew Cask:** `packaging/homebrew/Casks/glide.rb` im Repository `n05a-design/homebrew-glide`:
  ```ruby
  cask "glide" do
    version "1.0.2"
    sha256 "1aeb2247b60384dca14b19fd93147a5d5819b4bc4134948adea33ff88e43b7cc"
    url "https://github.com/n05a-design/glide-to-do/releases/download/v#{version}/Glide-#{version}-macos-arm64.dmg"
    name "Glide"
    desc "Local-first task, project and visual organization tool"
    homepage "https://github.com/n05a-design/glide-to-do"
    app "Glide.app"
    zap trash: "~/Library/Application Support/Glide"
  end
  ```

#### 2. Windows (Inno Setup & winget)
- **Installer-Skript:** `packaging/windows/glide_setup.iss` für Inno Setup:
  - Unprivilegierte Installation nach `%LOCALAPPDATA%\Programs\Glide` (`PrivilegesRequired=lowest`).
  - Startmenü-Verknüpfung mit sauber gesetzter `AppUserModelID: Shaye.Glide`.
  - Saubere Deinstallation ohne Rückstände.
- **CI-Integration:** In `.github/workflows/windows-paket.yml` Inno Setup (`iscc`) ausführen und `Glide-<version>-windows-x64-setup.exe` erzeugen.
- **winget Manifeste:** `packaging/winget/manifests/s/Shaye/Glide/1.0.2/` für `winget install Shaye.Glide` (InstallerSha256: `567e9549b1adf396d262d07d7475e7c47ef9fc561c38e4990d0ab5a31c3fee6e`).

---

### Schritt 3: Etappe 4 – Release Cut, GitHub-Release & Veröffentlichung [VERÖFFENTLICHTER PRERELEASE V1.0.2]

1. **Veröffentlichter Prerelease:** Tag `v1.0.2` wurde am 23.11.2026 auf GitHub veröffentlicht (Release-ID `265691060`, Commit `7dcd8dc04366f88943fa17827882cef4d81421b8`).
2. **Verifizierte Release-Artefakte mit SHA-256:**
   - `Glide-1.0.2-macos-arm64.dmg`: `1aeb2247b60384dca14b19fd93147a5d5819b4bc4134948adea33ff88e43b7cc`
   - `Glide-1.0.2-macos-arm64.tar.gz`: `6240b163480507bfcf0b7ec2adb2c7fde4c5bab52026f9738c257fe53f518b71`
   - `Glide-1.0.2-windows-x64-setup.exe`: `567e9549b1adf396d262d07d7475e7c47ef9fc561c38e4990d0ab5a31c3fee6e`
   - `Glide-1.0.2-windows-x64.zip`: `e82b045ffdbd8caf1c00ff861195be580ed9b987841866424e0c5bbf74ba4799`
   - `glide-to-do-skill-v1.0.2.zip`: `c1b35c21084c3848c7aae401f93720bcd6330728a74c7ea2caa51d80bc9c9ae6`
3. **Paketmanager-Kataloge:** Manifeste für Homebrew Cask und winget 1.0.2 sind vorbereitet; externe Einreichung bleibt nach I3 / D43 dem Inhaber vorbehalten.

#### Nachprüfung des 906-Zeilen-Masterprompts (19.11.2026)

PR #144 hat drei eng begrenzte Dokumentationspakete umgesetzt. Der gesamte Masterprompt ist nicht vollständig umgesetzt. Verbleibender Soll-Ist-Umfang:

**Nachpflege 19.11.2026:** PR #146 hat die gekürzte deutsche Startseite und die vollständige englische `README.en.md` gemergt; PR #147 hat T299 zur README-Regressionsprüfung gemergt; PR #148 hat die DE/EN-Lokalisierung des Einstellungsdialogs gemergt. Die lokalen i18n-Kandidaten §§21.122–§21.124 erweitern Seiteneditor, Aktionsfeedback, Shell-Modifier, Aufgabeninspektor, Kalenderfelder und Editorstatus; sie sind lokal geprüft, aber nicht Teil von `main`. Wiki-Quellen, weitere App-/Shell-i18n und Governance-Automatisierung bleiben offen. Siehe Plan §§21.119–21.124 und den aktuellen [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md).

- Die öffentliche README-Navigation ist mit PR #146 zweisprachig; öffentliche Wiki-Quellen fehlen (nicht ausgewählt, I11 B).
- Weitere Issue-Formulare, Projektansichten, Discussion-Richtlinien und belastbare Governance-Automatisierung fehlen.
- ~~Die App ist nur teilweise zweisprachig~~ – mit V1.70–V1.81 erledigt.
- ~~Die Shell besitzt kein Host-/Locale-Übersetzungskonzept~~ – die Shell übernimmt Texte vom Host (Shell-Anleitung, D96–D98).
- Funding ist nicht eingerichtet. Keine externe Sponsoring- oder Zahlungsfreigabe ist erfolgt.
- Tag, GitHub-Release, externe Homebrew-/winget-Einreichung und saubere öffentliche Installationsprüfungen fehlen.
- Menschliche Sicht-/Bedien- und Accessibility-Abnahmen bleiben offen.

Die vollständige Matrix und die Priorisierung stehen in Entwicklungsplan §21.118 und QA-Bericht „Masterprompt-Nachprüfung und verbleibender Umfang“. Diese Punkte sind nicht durch den grünen CI-Lauf oder PR #144 als erledigt anzusehen.

---

### Schritt 4: Post-1.0 Arbeiten (Zurückgestellt bis Version 1.1+)

Folgende Themen sind bewusst bis nach Release 1.0 zurückgestellt, um den Fokus nicht zu verlieren:
1. **Zusätzliche Sprachen:** Französisch, Spanisch, etc.
2. **CalDAV & Cloud-Optionen:** Kalender-Synchronisation.

---

## 4. Verbindliche Arbeitsregeln und Schutzplanken für KI-Agenten

Jeder KI-Agent, der an diesem Projekt arbeitet, hat folgende verbindliche Regeln ausnahmslos zu befolgen:

### 4.1 Sprache & Kommunikation
- **Ausschließlich Deutsch:** Alle Ausgaben, Dokumentationstexte, Git-Commit-Nachrichten, PR-Titel und PR-Beschreibungen werden in deutscher Sprache verfasst.

### 4.2 Git- und Zweig-Workflow
- **Niemals Direkt-Push auf `main`:** `main` ist geschützt. Alle Änderungen entstehen auf Topic-Branches nach dem Muster `claude/<thema>` (z. B. `claude/i18n-mehrsprachigkeit-wa61`).
- **Pull Requests:** Für jeden Schnitt wird ein Pull Request auf GitHub eröffnet. Der Merge nach `main` erfolgt per Squash-Merge erst nach erfolgreicher CI-Prüfung.
- **Atomare, saubere Schnitte:** Jeder Schnitt hat eine klare Aufgabe, eigene Tests, aktualisierte Dokumente und einen sauberen Versionswechsel.

### 4.3 Strenger Schutz untrackter und lokaler Dateien (Safeguard)
- Folgende Ordner und Dateien existieren im Arbeitsverzeichnis, sind lokal geschützt und dürfen **NIEMALS** gestaget, committet oder verändert werden:
  - `20_Grafik_Master/09_Inspiration/`
  - `GLIDE_STEPS_GESAMTAUDIT_V2_2026-11-10/`
  - `glide_master_audit_bericht.md`
  - `01_Repository/Glide/packaging/paket/lizenzen/macos/SQLite-Copyright.md`
- Vor jedem `git add` ist der Status mit `git status` zu prüfen. Niemals blind `git add .` oder `git add -A` ausführen!

### 4.4 Shell-Architekturregeln (D86 / T319)
- Shell-Module (`modal_session.py`, `window_lifetime.py`, `custom_controls.py`, `desktop_adapter.py`) dürfen **ausschließlich die Python-Standardbibliothek und `tkinter` importieren**.
- Sie dürfen **keine** Glide-Fachmodule (`glide.*`, `app.pyw`, `runtime_config`, `brand`, etc.) importieren.
- **Verbotene Bezeichner:** Keine Variablen/Funktionen, die mit `("glide_", "APP_", "ERROR_LOG", "THEMES", "theme")` beginnen.

### 4.5 Modulbudget (WA-50 / T322)
- Für neue und modularisierte Dateien gilt:
  - Jede Funktion / Methode: **höchstens 50 Zeilen Code**.
  - Maximale Verschachtelungstiefe: **höchstens 15**.
  - 0 Tk-Imports in reiner Fachlogik.
- Wird automatisch über `test_modulbudget.py` (T322) und `analyse_statisch.py` geprüft.

### 4.6 Mac-Vertragsprüfpflicht (D90)
- Vor dem Eröffnen eines Pull Requests lokal auf dem Referenz-Mac (macOS arm64) mindestens folgende Tests ausführen (mit isoliertem Temp-Ordner):
  ```bash
  python3 -B 01_Repository/Glide/tests/tools/test_glide_system.py
  python3 -B 01_Repository/Glide/tests/tools/test_agenten_skill.py
  python3 -B 01_Repository/Glide/tests/tools/test_ki_ausgabe.py
  python3 -B 01_Repository/Glide/tests/integration/test_austausch_k4.py
  python3 -B 01_Repository/Glide/tests/integration/test_austausch_k3.py
  python3 -B 01_Repository/Glide/tests/tools/standpruefung.py
  python3 -B 01_Repository/Glide/scripts/pflege/abgleich_07.py
  ```

### 4.7 Test-Isolierung und Datenschutz
- **Datenisolierung:** Automatisierte und manuelle Tests dürfen niemals den echten Nutzer-Datenordner berühren. Vor jedem Start oder Import ist die Umgebungsvariable `GLIDE_DATA_DIR` auf ein temporäres Verzeichnis (z. B. über `tempfile.mkdtemp()`) zu setzen, **bevor** irgendein Modul importiert wird!
- **Datenschutz:** Keine versionierten Dateien dürfen echte Benutzernamen oder benutzerspezifische Pfade (`/Users/<Name>/`, `C:\Users\<Name>`, `/home/<Name>/`) enthalten. Nur erlaubte Platzhalter verwenden.

### 4.8 Versions- und Dokumentenpflege
- Bei jedem Versionswechsel müssen folgende Werkzeuge aus `01_Repository/Glide` ausgeführt werden:
  1. `python3 scripts/pflege/versionswechsel.py <neue_version> <datum>`
  2. `python3 scripts/pflege/abgleich_07.py` (synchronisiert `07_Python-Versionen` bytegleich mit `src/glide`).
  3. `CHANGELOG.md` mit neuem Versionsabschnitt und Datum ergänzen.
  4. `01_Repository/Glide/src/glide/README.md` (Systembestand Mxxx/Txxx) aktualisieren.
  5. `standpruefung.py` und `ci_grundstufe.py` zur Validierung durchlaufen lassen.
