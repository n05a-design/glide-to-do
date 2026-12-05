# Glide – Übergabe an eine neue Sitzung

> **Phase III:** [Entwicklungsregister](Glide_Phase3_Register.md) und [Startseiten-Prüfstand](../01_Repository/Glide/docs/07_QA_BERICHT.md#phase-iii-arbeitsüberblick-auf-der-startseite). Für Übergabe und restliche Anforderungen zuerst den Startseitenabschnitt im Register lesen.

Stand 05.12.2026 · Glide 1.3.0 (Entwicklungskandidat auf Main; letzter veröffentlichter Prerelease v1.2.1) · Aufgabenformat 27 · Glide-System V1.116 · Glide Bento 0.5.2 · Glide Shell 0.13.0 · Softwarekatalog 2026.11.29 · Entscheidungen D01–D112

Unmittelbarer Einstieg für jeden Entwicklungsagenten: aktueller Entwicklungs-, Prüf-, Liefer- und Release-Stand, verbindliche Versionsmatrix, Arbeitsregeln und nächster konkreter Auftrag. Aufgaben und Rest führt der [Entwicklungsplan](Glide_Entwicklungsplan.md), den Meilenstein Release 1.0 der [Meilenstein-Plan](Glide_Meilenstein_v1_Plan.md), Prüfergebnisse der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und Entscheidungen die [Arbeitsrichtung](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md).

Am 29.11.2026 (E06-V) zusammengeführt und gekürzt: veraltete Sitzungs- und Teil-05-Anweisungen entfernt; historische Nachweise bleiben über Git sowie in Entwicklungsplan und QA-Bericht erhalten.

---

## 1. Tatsächlicher Stand

**Aktueller Integrationscheckpoint (05.12.2026, Nachlauf):** PR #214 ist gemergt; Main steht auf `b310520a9be5c6bd8a77f6af72e4678eeb317488`. Linux-Vollprüfung, Grundstufe, Bootstrap, macOS-Paket, Dokumentation und CodeQL sind auf Main grün. Die Windows-Vollprüfung scheiterte zeitabhängig in T325 an der KI-Anzeigeablesung (Prüfwerkzeug, kein Produktfehler). PR #215 (nur Prüfwerkzeug) wurde um 09:32 UTC gemergt, während Windows noch lief; Main steht jetzt auf `287a3a14`. Windows bestätigte T325 grün und scheiterte danach neu in `test_ki_arbeitsablauf` (Kontextpaket nicht geschrieben, Ursache in Klärung). Details im [QA-Nachlauf](../01_Repository/Glide/docs/07_QA_BERICHT.md#stand-nach-dem-merge-von-pr-215-und-neuer-windows-befund). Der Folgestand auf `claude/glide-ki-pruefung-nachlauf-*` schließt zwei Lücken der Ablesung und liefert die Windows-Diagnose. Merge erst, wenn am finalen PR-Head Windows-Vollprüfung und Windows-Paket tatsächlich grün sind.

**Vorheriger Integrationscheckpoint:** PR #212 und #213 sind gemergt. Main stand auf `114d99aae81c9109be76178b417f682d187cdc3b`. Der Korrekturbranch `fix/glide-d112-cross-platform-stability` (PR #214) entfernte den redundanten Höhenpixel im Glide-Host. Rot-/Grün-Messung, Plattformmatrix und Merge-Schutzbefunde stehen im [D112-QA-Nachtrag](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-plattformübergreifende-stabilisierung-05122026). Private Belege mit SHA-256 liegen in der OneDrive-Projektablage unter `01_Repository/Glide/tests/qa-1.3.0/d112-2026-12-05/screenshots-und-rohprotokolle/`. Für den nächsten technischen Stand den finalen Korrektur-PR-Head gegen die vollständige Matrix prüfen.

**Priorisierte Inhaberkorrektur 03.12.2026:** Die Startkachel „Hier starten“ färbt nun mit `ui_accent` die vollständige gerundete Bento-Außenfläche samt Innenbereich; der zuvor sichtbare Aufbau mit heller Außenkarte und inset violettem Banner ist beseitigt. `BentoCard.fill_key` steuert Außenfläche und eigene Innenbereiche; die aktive Startseite wird bei Themewechsel neu aufgebaut, damit auch host-eigene Innenwidgets dieselbe aktuelle Akzentfarbe tragen. `python3 -B -m unittest 01_Repository/Glide/tests/unit/test_bento_components.py` — PASSED (10 Tests); Syntaxprüfung und `git diff --check` — PASSED. Der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#vor-merge-status-pr-212-und-hero-flaeche-04122026) dokumentiert den später bestandenen T199-Lauf mit Themewechsel.

### Owner-Entscheidung: D32 bei hoher Tk-Skalierung

Offen seit 05.12.2026. Bei Tk-Skalierung 1,501 (macOS-Probe, mittlere Schrift, 1280 × 800) liegt die Bedienflächenunterkante bei 122 px statt höchstens 120 px. Sie setzt sich aus 25 px Außen- und Kartenrand, 40 px gerasterter Titelzeile, 17 px Kennzahlen und 40 px Werkzeugslot zusammen. Der behobene 121-px-Befund bei 1,387 ist davon getrennt und bleibt bei 120 px. Innerhalb der geltenden Verträge ist keine Korrektur möglich. Glide bleibt bis zur Entscheidung unverändert.

| Option | Inhalt | Folge |
|---|---|---|
| **A (Empfehlung)** | D32 behält 120 px bis zur CI-Referenzskalierung 1,3873; darüber wächst die zulässige Pixelkante proportional zur Skalierung (bei 1,501 rund 129 px). | Typografie, Werkzeug- und Suchhöhe bleiben. Die Prüfung in `test_aufgaben3380.py` rechnet die Grenze aus der gemessenen Skalierung. D32 wird ergänzt. |
| B | D32 bleibt absolut 120 px; ab Skalierung 1,45 verringert Glide nur den äußeren Fensterrand von 9 auf 7 px. | D32 bleibt wörtlich. Der Außenrand wird skalierungsabhängig; die Kopfkarte rückt näher an die Fensterkante. Eine Design-Richtlinienänderung ist nötig. |
| C | D32 bleibt absolut; der Befund wird als bekannte DPI-Grenze dokumentiert und in der menschlichen Abnahme beurteilt. | Keine Code- oder Vertragsänderung. Ein nativer Lauf mit hoher DPI bliebe rot, falls er die Flächenprüfung ausführt. |

Native Linux- und Windows-DPI-Läufe über 1,45 gibt es bisher nicht. Die CI-Läufe nutzen Skalierung 1,3873.

**Umsetzungsvorbereitung Option A (nicht beschlossen, eigener Auftrag nach Owner-Freigabe):**

- **Referenz:** Skalierung `s_ref = 1,3873`, gemessen in der Linux- und Windows-CI mit eigener Tk 9.1 bei 1280 × 800 und mittlerer Schrift. macOS liegt mit Standardskalierung um 1,335 darunter und behält 120 px.
- **Formel und Rundung:** `Grenze(s) = max(120, floor(120 × s / s_ref))` in Tk-Pixeln. Abrunden hält die Grenze streng. Werte: 1,335 → 120; 1,3873 → 120; 1,501 → 129; 1,667 → 144; 2,0 → 172.
- **Bezugsgröße:** Fensterhöhe 800 Tk-Pixel wie bisher. Unter Windows und Linux sind Tk-Pixel physische Pixel, `tk scaling` folgt den DPI. Unter macOS sind es Punkte, Retina verdoppelt ohne Änderung der Skalierung. Vergleichbar ist deshalb die Kante geteilt durch `s / s_ref`, nicht die rohe Pixelzahl.
- **Windows-Einordnung:** Windows 100 % entspricht etwa `tk scaling` 1,333, 125 % etwa 1,667 und 150 % etwa 2,0. Die absolute 120-px-Regel würde schon bei 125 % jede Kopfzeile mit lesbarer Schrift ausschließen. Sie gilt deshalb faktisch nur für die Referenz.
- **Schrift und Zugänglichkeit:** Gilt für mittlere Schrift. Große Schrift behält die D32-Regel „Erreichbarkeit und Lesbarkeit“ ohne Prozentgrenze (bei 1,3873 schon 122 px). Keine Verkleinerung von Titelschrift, 38-px-Suchrahmen, 40-px-Werkzeugslot oder Zielgrößen.
- **Mindestfenster und Arbeitsfläche:** 860 × 700 bleibt ohne Prozentgrenze. Zusätzlich wird der tatsächliche Inhaltsbeginn je Skalierung berichtet (Messung bei 1,3868, mittlere Schrift: Liste 212 px, Heute 161 px), damit wachsende Kanten sichtbar bleiben.
- **Technik:** ein Tk-freier Helfer in `glide_design` (zum Beispiel `d32_bedienkante_grenze(skala)`) mit Unit-Test für die obigen Werte. `test_aufgaben3380.py`, Fall `flaeche`, nutzt ihn mit der gemessenen Skalierung und gibt Skalierung, Grenze und Kante aus. Das DPI-Probenskript wird ein Pflegewerkzeug.
- **Native Gegenproben:** Windows 125 % und 150 %, Linux mit Xft.dpi 120 und 144, macOS Standard und Retina. Jede Probe weist Plattform, Tk-Version, Skalierung, Schrift, Fenstermaß und Quellhash aus.
- **Nachführung:** D32 in der Arbeitsrichtung, Glide-Systemregister, Design-Richtlinien und Shell-Designvertrag (Kopfbudget), Bento-Designvertrag und Komponenten-Galerie nur bei geänderter Kopfgeometrie, Skill `design-richtlinien`, QA-Testplan, Geometrie- und DPI-Prüfungen, Übernahmeverträge für STEPS und Chess & Chains.

### 1.1 Entwicklungs-, Prüf-, Liefer- und Veröffentlichungsachsen (strikt getrennt)

| Achse | Aktueller Stand (04.12.2026) | Einordnung / Hinweis |
|---|---|---|
| **1. Entwicklungsstand** | Main `114d99aa` nach PR #213. Der separate Korrekturbranch basiert darauf. | Korrektur und Main-Prüfstände getrennt verfolgen. |
| **2. Geprüfter Quellstand (GitHub CI)** | Läufe zu Main und dem Korrekturstand im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-plattformübergreifende-stabilisierung-05122026). | Die vollständige Matrix auf dem finalen Head ist das technische Tor. |
| **3. Framework-Integrationsstand** | Quellstand: Shell **0.13.0** (`SHELL_COMPAT_SINCE = "0.6.2"`), Bento **0.5.2** (`SHELL_MIN_VERSION = "0.12.0"`), Softwarekatalog `2026.11.29`, 6 `brand_assets/*.{svg,png}` | D112-Checkpoint `b7e9025efd705f08` (69 Dateien), nach den Vertragsnachträgen zu globalen Innenabständen und Überschriftflächen erzeugt und verifiziert; nicht aus einem Commit gepinnt oder für Übernahmen freigegeben. Historischer E07-Checkpoint `75ec9e4f27811ea0` bleibt unverändert. |
| **4. Python-Lieferstand (`07_Python-Versionen`)** | Kandidat 1.3.0 · Format 27 · System V1.116 · Bento 0.5.2 · Shell 0.13.0. | Python-Abgleich auf dem Korrekturstand mit 158 Code-Dateien und 169 Ressourcen. |
| **5. Gebauter Paketstand** | GitHub Actions baut Entwicklungsartefakte für die jeweiligen Quellcommits. | Der Workflow `Glide-Release-Entwurf` ist die anschließende Stufe nach Freigabe und Tag-Push. |
| **6. Letzter GitHub-Prerelease** | `v1.2.1` (30.11.2026) | Per GitHub-Release-API als veröffentlicht und als Prerelease bestätigt. |
| **7. Letzter GitHub-Prerelease mit Paketen** | `v1.2.1` (30.11.2026, Commit `514e67d6`) | Fünf Paket-/Skill-Dateien und fünf SHA-256-Beilagen laut Release-API. |
| **8. Phase-III-Kandidat** | **Glide 1.3.0** nach lokalem Versionswechsel von 1.2.1. | D51-Phasenprüfung und [Freigabe](../01_Repository/Glide/docs/10_VEROEFFENTLICHUNG.md) stehen aus. |

### 1.2 Vollständige Versionsmatrix

| Komponente / Vertrag | Aktueller Wert | Status / Hinweis |
|---|---|---|
| **Glide Application (`VERSION` / `APP_VERSION`)** | `1.3.0` | Lokaler Entwicklungskandidat; letzter veröffentlichter Prerelease `v1.2.1` |
| **Glide-Systemregister (`GLIDE_SYSTEM_VERSION`)** | `V1.116` auf Main und im Korrekturbranch | Der Host nutzt die bestehenden D112-Komponenten. |
| **Glide Shell Framework (`SHELL_VERSION`)** | `0.13.0` (`SHELL_COMPAT_SINCE = "0.6.2"`) | Zusätzlich `controls.HeaderCard`; neue externe Übernahme erfolgt erst aus geprüftem Framework-Checkpoint |
| **Glide Bento System (`BENTO_VERSION`)** | `0.5.2` (`SHELL_MIN_VERSION = "0.12.0"`) | `BentoCard.fill_key` färbt Außenfläche und Innenbereiche synchron; Python-3.11-Importfix bleibt enthalten. Lieferkopie und E07-Checkpoint unverändert; inkl. Katalog/Visualisierungen. |
| **Softwarekatalog (`ECOSYSTEM_CATALOG.json`)** | `2026.11.29` (Schema-`VERSION = 1`) | Alle 3 Produkte (Glide, STEPS, Chess & Chains) in fester Reihenfolge, DE/EN-Vollbeschreibungen, 6 Logos |
| **Agent-Skill `glide-to-do`** | `1.5` (`abdeckung.json`: Format 27, 18 Dateien) | Produkt-Skill für Endnutzer/KI-Import |
| **Aufgaben- / Austausch- / Vorlagen- / Einstellungsformat** | `27` / `2` / `2` / `2` | Produktiv im Quellstand |
| **Begleitdateiformate** | `glide-ai-workspace` (`1`, `MAX_VERSIONS = 100`), `glide-data-status` (`1`), `glide-input-drafts` (`1`), `glide-symbol-library` (`1`), `glide-view-positions` (`1`), `glide-software-catalog` (`1`), `session_guard.MARKER_VERSION` (`1`), `backdrop.ENGINE_VERSION` (`1`), `glide.drawing` (`1` / `2`), `glide.animation` (`1`) | Vollständig im Quellstand verifiziert |
| **Entscheidungsregister** | `D01–D112` | In `docs/ARBEITSRICHTUNG.md` |

### 1.3 Fertiggestellte & geprüfte Arbeiten, offene Abnahmen, Fehler & Zurückgestelltes

**Aktualisierung 02.12.2026 – P08:** Lokale Workspace-, Workflow-, Lizenz-, Systemregister- und Lokalisierungstests bestanden. Die neue Paketierungsgegenprobe nach `bc3df903` besteht ebenfalls (Lizenzvertrag 13/13, macOS-Lizenzmanifest 6/6). Das ist keine native PDF-Ressourcen-, Prozesslebensdauer- oder menschliche P08-Abnahme. P08-QA und PDF-Produktionssperre bleiben bestehen; P09 wurde unabhängig fortgesetzt.

**Aktualisierung 02.12.2026 – P09 erster Startseiten-Schnitt:** Die bestehende Startseite verwendet jetzt echte Wissensbestände in der Wissenskarte und klarere primäre Handlungsrollen für Schnellerfassung und Projektübersicht. `test_startseite3332.py`, 64 gezielte Unit-Tests und `test_glide_system.py` mit 14 Tests bestehen. Die automatische Prüfung ersetzt keine Desktop-Sicht-, Tastatur-, Kontrast-, Hell/Dunkel- oder native Plattformabnahme.

**Aktualisierung 02.12.2026 – P09-B Dashboard:** Die Projektübersicht enthält abgeleitete Projektstatuswerte und eine nächste Aktion aus kanonischen Aufgabenfeldern; die Startseiten-Projektvorschau zeigt denselben nächsten relevanten Schritt. Die gezielten Unit-, Startseiten- und Ecosystem-Dashboard-Suiten bestehen. Die native Sicht-/Bedienabnahme bleibt offen.

**Aktualisierung 02.12.2026 – P09-C Tokenintegration, Commit `02003a4e`:** `ui_design.bento_token_values()` übergibt kompakte Kartenabstände sowie kleine und Untertitel-Schriftrollen an den bestehenden Bento-Hostvertrag. Standardwerte, Shell-/Bento-API, Datenformat und App-Version bleiben unverändert. Die gezielten Design-, Bento-, Startseiten-, Dashboard- und Frameworkprüfungen stehen im QA-Bericht. Keine Glide-Anwendung war für native Sichtprüfung verfügbar; es gibt keine Vorher-/Nachher-Screenshots oder menschliche Abnahme. P09-C ist deshalb teilweise abgeschlossen; P09-D ist nicht beauftragt.

**Aktualisierung 03.12.2026 – Startseiten-Hero nach Inhaberkorrektur:** `BentoCard.fill_key` färbt jetzt den gesamten gerundeten Kartenkörper statt nur innerer Widgets; Header/Body/Footer und Themewechsel folgen derselben Rolle. „Hier starten“ verwendet `ui_accent` bis zur Außenkante. Die T343-Unit- und T199-Startseitenregressionen bestanden. Bento 0.5.2/System V1.115, keine App-, Format- oder Lieferänderung. Native Hell/Dunkel-/Geometrie-/Fokus-Sichtprüfung bleibt offen.

**Aktualisierung 04.12.2026 – D112 Unified Header Card:** Die bereits vorhandene Kopfidentität sowie bereits vorhandene Suche/Werkzeuge liegen in Glides gemeinsamer Shell-Fläche `glide_shell.controls.HeaderCard`. Shell 0.13.0, Systemregister V1.116; Bento 0.5.2, lokaler App-Kandidat 1.3.0, Format 27 und Lieferstand sind getrennte Stände. Ungenutzte Zeilen bleiben abwesend; der Kompaktmodus bleibt einzeilig. Kopfkarte und Inhaltskacheln verwenden dieselben globalen Innenabstände (18 × 15 px); Überschrift- und Werkzeugflächen folgen der Kartenrolle in Light/Dark. Der portable Shell-/Bento-Vertrag, der Demohost, die Galerie und das bestehende Integrationsmanifest sind aktualisiert. Framework-Checkpoint `b7e9025efd705f08` (69 Dateien) enthält die Vertragsnachträge und ist verifiziert, stammt aber aus nicht committeten lokalen Änderungen und ist nicht für externe Übernahme freigegeben. Gezielte Tests und deren Grenzen stehen im [D112-QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#unified-header-card-d112); native Vorher-/Nachherbilder, menschliche Sicht-/Bedienabnahme, vollständige Responsive-/DPI-/Plattformmatrix und Folgeprojektübernahmen bleiben offen. Keine vollständige Abnahme behaupten.

- **03./04.12.2026 – PR #212 CI-Recovery:** D111-Testverträge, DE/EN-Lokalisierung, plattformabhängige PDF-Worker-Modelltests und die engen CPython-Lizenzzuordnungen für `_posixshmem` und `mmap` sind umgesetzt. Vier CI-Fix-Commits sowie Hero-/Integrationskorrekturen liegen gepusht auf `e884f021`; diese Arbeitsrunde aktualisiert Dokumentation und Testverträge. `test_notizbereich330.py` bestand nach Anpassung an Symbolrückfälle; `test_startseite3332.py` nach robuster Akzentgegenprobe; macOS/Tk-9.0 `test_mindestgroesse330.py` ebenfalls. Linux/Tk-9.1-Überstand, vollständige lokale Prüffolge und neue GitHub-Matrix sind offen. Keine Produktversion, Sicherheitsgrenze oder PDF-Freigabe geändert. Status und genaue Ursachen stehen im [QA-Nachtrag](../01_Repository/Glide/docs/07_QA_BERICHT.md#statusfortschreibung-pr-212-und-hero-flaeche-04122026).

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
| [`01_Repository/Glide/docs/ARBEITSRICHTUNG.md`](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md) | Verbindliche Architektur- und Prozessentscheidungen (`D01–D112`) |
| [`00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md`](Glide_Entwicklungsplan.md) | Einziges Planungsdokument (Arbeitsvorrat, Umsetzungsnachweise, E01–E08) |
| [`01_Repository/Glide/src/glide/README.md`](../01_Repository/Glide/src/glide/README.md) | Einziges vollständiges System-, Modul-, Feature-, Test- und Kompatibilitätsregister (Quellstand `V1.116`) |
| [`01_Repository/Glide/docs/07_QA_BERICHT.md`](../01_Repository/Glide/docs/07_QA_BERICHT.md) | Datierte Prüfergebnisse, GitHub-CI-Status, Plattformnachweise und bekannte Grenzen |
| [`01_Repository/Glide/docs/DOKUMENTENPFLEGE.md`](../01_Repository/Glide/docs/DOKUMENTENPFLEGE.md) | Zentrale Pflegematrix und Konsistenzregeln |
| [`01_Repository/Glide/docs/20_FUNKTIONEN.md`](../01_Repository/Glide/docs/20_FUNKTIONEN.md) & [`user-guide/README.md`](../01_Repository/Glide/docs/user-guide/README.md) | Führende Funktionsreferenz (DE) und kontrollierte englische Übersetzung (EN) |
| [`01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md`](../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) | Appweiter Gestaltungsvertrag und portabler Designvertrag |
| [`01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md`](../01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md) & [`GLIDE_BENTO_SYSTEM_KONZEPT.md`](../01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md) | Führende Handbücher für `glide_shell` (`0.13.0`) und `glide_bento` (`0.5.2`) |
| [`00_Arbeitsvorbereitung/Ecosystem/E07A_STEPS_Integration.md`](Ecosystem/E07A_STEPS_Integration.md) & [`E07B_Chess_and_Chains_Integration.md`](Ecosystem/E07B_Chess_and_Chains_Integration.md) | Vorbereitete Integrationsaufträge für STEPS und Chess & Chains |

---

## 3. Nächste Arbeit und Handlungsanweisungen

### 3.1 Nächster konkreter Arbeitsauftrag

1. **D112 technisch abschließen:** Grundstufe, Linux-/Windows-Vollprüfung, native Paketläufe, Dokumentation, CodeQL und Bootstrap auf dem finalen Korrektur-PR-Head auswerten. Status zu Main getrennt führen.
2. **Dokumentation und Abschlussprüfung:** QA-Bericht, Phase-III-Register, Entwicklungsplan, Übergabe, Changelog und Paketierungs-README mit tatsächlichen Ergebnissen, Exitcodes und 22-Punkte-Prüfung synchronisieren.
3. **Paketgrenzen prüfen:** P08 bleibt BLOCKIERT. PDF-Fail-close und Produktionssperre bleiben wirksam. M15 bleibt deaktiviert. Nach der technischen Stabilisierung die [D111-/D112-Produktabnahme](Glide_Manuelle_Pruefung.md) durchführen.
4. **E07 unverändert lassen:** Checkpoint `75ec9e4f27811ea0` bleibt erhalten; STEPS und Chess & Chains werden nicht bearbeitet.

### 3.2 Owner-Entscheidungsvorlage (keine Entscheidung hiermit getroffen)

| Thema / Kennung | Ausgangslage, Frage und Optionen | Empfehlung / Risiko | Erforderlicher Nachweis |
|---|---|---|---|
| Aktive Ansichtsfarbe – D68 | Aktive Ansichtsumschalter bleiben gemäß U15 neutral; soll das so bleiben oder künftig die Themenfarbe erhalten? | Bis zur Wahl neutral belassen; Themenfarbe könnte Zustandsrollen mit Hinzufügen verwechseln. | Owner-Auswahl plus Hell-/Dunkel- und Nicht-Farb-Signalvergleich. |
| Startseite / Dashboard – D12, D50, D51 | Produktive P09-A/B-Komposition ist automatisiert geprüft; native visuelle Abnahme offen. Bestehende individuelle Kacheln/Größen erhalten oder neue Komposition separat beauftragen. | Keine Layoutoptionen ergänzen, bevor die aktuelle Komposition geprüft ist; Risiko: zusätzliche Dichte/Inkonsistenz. | Menschliche Screenshots/Bedienprotokoll mit synthetischen Daten, Größen, Theme und Sprache. |
| Shell / Bento – D95, D96, D100, D105, D106 | Ebenengrenzen und Shell-First-Vertrag sind entschieden. S12/Screenreader-Abnahme ist gemäß D96/D58 nicht freigegeben; P09-C änderte keine Framework-API. | Grenzen beibehalten; keine produktspezifische Logik in Shell/Bento verlagern. | Separater, begründeter Vorschlag nur bei konkretem generischen Bedarf; Kompatibilitäts- und Consumer-Nachweis. |
| Native Produkt- und Tastaturabnahme – I6, D42 | Automatisierte PR-Prüfungen ersetzen Windows-/macOS-Sicht-, Fokus- und Bedienabnahme nicht. Optionen: Abnahme jetzt durchführen oder offen belassen. | Offen kennzeichnen, bis echte Plattformprüfung erfolgt; Risiko einer falschen Freigabe vermeiden. | Prüfliste mit Plattform, Quellhash, Python/Tk, Geometrie, Theme/Sprache und Beobachtungen. |
| Screenreader – D58, D96 | Screenreader-Gesamtabnahme bleibt bis zu konkretem Bedarf zurückgestellt; native CI-Aufträge „NVDA“/„Orca“ waren in der Vollmatrix übersprungen. | D58-Status nicht stillschweigend ändern; Owner kann den Bedarf neu priorisieren. | Explizite Owner-Auswahl und getrennte NVDA/Orca-Nachweise. |
| PDF / P08 – D43, I3 | Fail-close-Verhalten bleibt zwingend; macOS-Quellprobe verweigert ohne Ressourcenlimit. Optionen für Produktion bestehen erst nach vollständigen Ressourcen-, Worker-, Paket- und Plattformnachweisen. | Produktionssperre beibehalten; keine einzelne grüne CI-Prüfung als Produktionsfreigabe werten. | Native Windows/macOS/PyInstaller-Speicher-, Zeit-, Abbruch-, Handle- und Prozesslebensdauernachweise sowie Owner-Abnahme. |
| Python-Lieferabgleich – D104 | Kandidat und Python-Spiegel per SHA-256 abgeglichen. | Native Pakete dem jeweiligen Commit zuordnen. | Lieferabgleich und Paketnachweise im QA-Bericht. |
| CodeQL – I12 / WA-43 | GitHub erzeugte für PR #211 einen dynamischen Default-Setup-Lauf (Python, Actions, Ruby); der eigene `.github/workflows/codeql.yml` ist `disabled_manually`. Die Repository-Einstellungen waren per API nicht lesbar; die `.pyw`-Abdeckung ist offen. | Keine Einstellung ändern; nicht beide Systeme ungeprüft aktivieren. | Owner-Auswahl zwischen Default Setup und späterem eigenem `.pyw`-Spiegelworkflow, plus nachgewiesene Analyseabdeckung der Hauptdatei. |
| P09-D – D51 / E-P1–E-P5 | Vorschlagsliste im Register ist kein Auftrag. Optionen: hier pausieren oder nach Owner-Entscheidung einen abgegrenzten P09-D-Schnitt starten. | Für diesen Checkpoint pausieren; kein Folgepaket autorisiert. | Neue explizite Scope-/Abnahmeanweisung, bevor Implementierung startet. |
| Glide 1.3.0 – D51, D104 | 1.3.0 ist Entwicklungsziel, nicht freigegebene Version. Optionen: nach Abschluss der ausgewählten Phase zur Produktionsrunde oder Ziel neu bewerten. | Keine vorzeitige Versionierung. | Gewählter Umfang, eingefrorene Vollprüfung, dokumentierte Abnahme, Versions- und Lieferfreigabe. |

### 3.2 Geltende Git- und Sicherheitsregeln

- **Git-Grenzen:** Kein Push, Merge, Force-Push, Tag, Release oder öffentliche Paketveröffentlichung ohne ausdrückliche Inhaberfreigabe; fremde Worktrees und `main` nicht verändern; keine Änderungen an STEPS oder Chess & Chains innerhalb von Glide-Aufträgen.
- **Daten- und Testregeln:** Nie echte Nutzerdaten; `GLIDE_DATA_DIR` vor jedem Import/Start auf einen kurzen temporären Ordner außerhalb OneDrive setzen; Python immer mit `-B` starten; keine Benutzerpfade oder Geheimnisse einchecken.

---

## 0. Sofortübergabe WA-41 – zuerst lesen

> [!IMPORTANT]
> Diese Überschrift bleibt als bestehendes Linkziel im Gesamtsystem unverändert erhalten. Sie betrifft die historische Fehleruntersuchung zur Systemstabilität (27.10.–05.11.2026); der aktuelle Projektstand und die operativen Prioritäten stehen oben in den Abschnitten [1](#1-tatsächlicher-stand) bis [3](#3-nächste-arbeit-und-handlungsanweisungen).

- **WA-41A / WA-41B:** Sporadische Interpreter-/Prozessfehler auf PC-02 Intel (`0xC0000005`, `0xC0000409`) und ein einmalig abweichender künstlicher Bestand (kein belegter Verlust echter Nutzerdaten). BIOS-/CPU-Einstellungen nicht ändern, keine unnötige Stressserie auf PC-02; geschützte lokale Belege unter `tests/qa-3.48.0/lokale_belege/` Git-ausgeschlossen erhalten.
