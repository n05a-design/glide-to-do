# Glide – Übergabe an eine neue Sitzung

> **Phase III:** [Entwicklungsregister](Glide_Phase3_Register.md) und [Startseiten-Prüfstand](../01_Repository/Glide/docs/07_QA_BERICHT.md#phase-iii-arbeitsüberblick-auf-der-startseite). Für Übergabe und restliche Anforderungen zuerst den Startseitenabschnitt im Register lesen.

Stand 07.12.2026 · Glide 1.3.0 (Entwicklungskandidat in diesem Arbeitsstand; letzter veröffentlichter Prerelease v1.2.1) · Aufgabenformat 27 · Glide-System V1.123.1 · Glide Bento 0.5.6 · Glide Shell 0.14.0 · Softwarekatalog 2026.12.07 · Entscheidungen D01–D112

Unmittelbarer Einstieg für jeden Entwicklungsagenten: aktueller Entwicklungs-, Prüf-, Liefer- und Release-Stand, verbindliche Versionsmatrix, Arbeitsregeln und nächster konkreter Auftrag. Aufgaben und Rest führt der [Entwicklungsplan](Glide_Entwicklungsplan.md), den Meilenstein Release 1.0 der [Meilenstein-Plan](Glide_Meilenstein_v1_Plan.md), Prüfergebnisse der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und Entscheidungen die [Arbeitsrichtung](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md).

Am 29.11.2026 (E06-V) zusammengeführt und gekürzt: veraltete Sitzungs- und Teil-05-Anweisungen entfernt; historische Nachweise bleiben über Git sowie in Entwicklungsplan und QA-Bericht erhalten.

---

## 1. Tatsächlicher Stand

**D110 – TaskQueue-Shutdown (08.12.2026):** Der eigenständige D110-Prüfbranch basiert auf Main `bd67a96d`. Der [QA-Nachweis](../01_Repository/Glide/docs/07_QA_BERICHT.md#d110-taskqueue-shutdown) führt Rot-/Grün-Reproduktion, Versions- und Liefergrenzen. Der Inhaber hat den Merge nach grünem Pflichtcheck freigegeben. D110 führt Shell 0.14.0 und V1.123.1. M2 übernimmt D110 später über Main und kann Shell 0.14.1 zuordnen. Den Checkpoint aus dem integrierten Commit erzeugen und prüfen. Chess & Chains übernimmt erst diesen freigegebenen Checkpoint und führt die Produktprobe mit drei Tk-Lebenszyklen aus.

**Aktueller Integrationscheckpoint (05.12.2026, Nachlauf zu PR #215):** PR #215 wurde am 05.12.2026 um 09:32:15 UTC (10:32:15 MEZ) als Main `287a3a14afa7597015346e918cfd1b59cb761f92` gemergt, während die Windows-Vollprüfung am Head `585801f3` noch lief. Sie endete um 10:06:59 UTC rot; das Windows-Paket wurde übersprungen. Beide Merge-Voraussetzungen dieser Übergabe waren damit nicht erfüllt. T323/T325 bestehen unter Windows. Erster Fehler ist jetzt `test_ki_arbeitsablauf` (Kontextpaket): ein Produktfehler seit `cdb0154`, weil die Dateikennung `st_ctime_ns` enthält und `os.lstat`/`os.fstat` sie unter Windows verschieden liefern. Auf Main sind Grundstufe, Bootstrap, Linux-Vollprüfung, Dokumentation und CodeQL grün; die Windows-Vollprüfung auf Main lief beim Abruf. Joblinks, Ursache, Gegenprobe und Korrekturvorschlag stehen im [QA-Nachlauf](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-prüfnachlauf-und-e07-provenienz-05122026).

**P08-Nachlauf zum Kontextpaket:** [PR #216](https://github.com/n05a-design/glide-to-do/pull/216) bindet gewählte Anhänge per SHA-256 an die tatsächlich exportierten Bytes. Der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) führt Gegenproben und die noch ausstehende native Abnahme.

**Windows-Kontextpaket-Fix (05.12.2026, lokal, nicht gepusht):** Der Inhaber hat die Ursache nativ unter Windows mit CPython 3.14.7 bestätigt: `st_ctime_ns` aus `os.lstat` und `os.fstat` weicht ab, Gerät, Datei-ID, Größe und mtime stimmen. Die freigegebene Produktionsrunde vergleicht Pfad und Handle nur noch über plattformgleiche Felder; ctime bleibt im Vergleich innerhalb derselben Quelle. Commit `f148e5b` auf Branch `claude/project-thread-bfumpv` (Basis #216-Head `1870ec5b` + Doku-Nachlauf `5221e97`). Linux-Rot/Grün mit Windows-Nachbildung, Abweisung von Austausch und Änderung, CI-Grundstufe und `abgleich_07.py` sind grün. Offen sind native Windows-Vollprüfung und Windows-Paket am finalen PR-Head sowie das Endergebnis der Windows-Vollprüfung auf Main `287a3a14`. Belege und Hinweis zu #217 in der [Produktkorrektur](../01_Repository/Glide/docs/07_QA_BERICHT.md#windows-kontextpaket-produktkorrektur-05122026).

**Vorheriger Integrationscheckpoint (PR #214):** PR #214 wurde gemergt; Main stand auf `b310520a9be5c6bd8a77f6af72e4678eeb317488`. Linux-Vollprüfung, Grundstufe, Bootstrap, macOS-Paket, Dokumentation und CodeQL sind auf Main grün. Die Windows-Vollprüfung scheiterte zeitabhängig in T325 an der KI-Anzeigeablesung (Prüfwerkzeug, kein Produktfehler). PR #215 auf `fix/glide-phase3-windows-rendering` korrigierte nur das Prüfwerkzeug; Ursache und Gegenproben stehen im [QA-Nachlauf](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-nachlauf-windows-ki-darstellung-und-dpi-grenze-05122026).

**Davor (PR #212/#213):** PR #212 und #213 sind gemergt. Main stand auf `114d99aae81c9109be76178b417f682d187cdc3b`. Der Korrekturbranch `fix/glide-d112-cross-platform-stability` (PR #214) entfernte den redundanten Höhenpixel im Glide-Host. Rot-/Grün-Messung, Plattformmatrix und Merge-Schutzbefunde stehen im [D112-QA-Nachtrag](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-plattformübergreifende-stabilisierung-05122026). Private Belege mit SHA-256 liegen in der OneDrive-Projektablage unter `01_Repository/Glide/tests/qa-1.3.0/d112-2026-12-05/screenshots-und-rohprotokolle/`. Für den nächsten technischen Stand den finalen Korrektur-PR-Head gegen die vollständige Matrix prüfen.

**Priorisierte Inhaberkorrektur 03.12.2026:** Die Startkachel „Hier starten“ färbt nun mit `ui_accent` die vollständige gerundete Bento-Außenfläche samt Innenbereich; der zuvor sichtbare Aufbau mit heller Außenkarte und inset violettem Banner ist beseitigt. `BentoCard.fill_key` steuert Außenfläche und eigene Innenbereiche; die aktive Startseite wird bei Themewechsel neu aufgebaut, damit auch host-eigene Innenwidgets dieselbe aktuelle Akzentfarbe tragen. `python3 -B -m unittest 01_Repository/Glide/tests/unit/test_bento_components.py` — PASSED (10 Tests); Syntaxprüfung und `git diff --check` — PASSED. Der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#vor-merge-status-pr-212-und-hero-flaeche-04122026) dokumentiert den später bestandenen T199-Lauf mit Themewechsel.

### Owner-Entscheidung: D32 bei hoher Tk-Skalierung

Offen seit 05.12.2026. Bei Tk-Skalierung 1,501 (macOS-Probe, mittlere Schrift, 1280 × 800) liegt die Bedienflächenunterkante bei 122 px statt höchstens 120 px. Sie setzt sich aus 25 px Außen- und Kartenrand, 40 px gerasterter Titelzeile, 17 px Kennzahlen und 40 px Werkzeugslot zusammen. Der behobene 121-px-Befund bei 1,387 ist davon getrennt und bleibt bei 120 px. Innerhalb der geltenden Verträge ist keine Korrektur möglich. Glide bleibt bis zur Entscheidung unverändert.

| Option | Inhalt | Folge |
|---|---|---|
| **A (Empfehlung)** | D32 behält 120 px bis zur CI-Referenzskalierung 1,3873; darüber wächst die zulässige Pixelkante proportional zur Skalierung (bei 1,501 rund 129 px). | Typografie, Werkzeug- und Suchhöhe bleiben. Die Prüfung in `test_aufgaben3380.py` rechnet die Grenze aus der gemessenen Skalierung. D32 wird ergänzt. |
| B | D32 bleibt absolut 120 px; ab Skalierung 1,45 verringert Glide nur den äußeren Fensterrand von 9 auf 7 px. | D32 bleibt wörtlich. Der Außenrand wird skalierungsabhängig; die Kopfkarte rückt näher an die Fensterkante. Eine Design-Richtlinienänderung ist nötig. |
| C | D32 bleibt absolut; der Befund wird als bekannte DPI-Grenze dokumentiert und in der menschlichen Abnahme beurteilt. | Keine Code- oder Vertragsänderung. Ein nativer Lauf mit hoher DPI bliebe rot, falls er die Flächenprüfung ausführt. |

Linux/Tk 8.6 unter Xvfb bestätigt den Befund am 05.12.2026: 1,3333 → 119 px, 1,388 → 120 px, 1,4985 → 122 px (Liste, mittlere Schrift, 1280 × 800); Messung und Grenzen im [QA-Nachlauf](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-prüfnachlauf-und-e07-provenienz-05122026). Native Windows-Läufe über 1,45 fehlen weiter; GitHub-Runner nutzen 96 dpi (1,3333), die CI-Linux-Läufe 1,3873. Für Windows sind 100/125/150 % Betriebssystemskalierung (Tk 1,333/1,667/2,0) vorbereitet. Flächenwirkung bei 1,4985 und 800 px Fensterhöhe: A erlaubt bis 129 px (16,1 %), die Inhaltsfläche bleibt 678 px; B hält 120 px (15,0 %) und gewinnt 2 px Inhalt, rückt die Kopfkarte aber auf 7 px an die Fensterkante; C belässt 122 px (15,25 %) mit rotem High-DPI-Lauf. Bei 1,667 und 2,0 wächst unter B die Kante voraussichtlich weiter, weil nur der Außenrand nachgibt; das ist noch nicht gemessen.

### Repository-Schutz und Merge-Tor (Befund 05.12.2026)

Per GitHub-API am 05.12.2026 gelesen, nichts geändert: `main` hat keine klassische Branch-Schutzregel (`branches/main/protection` → 404). Aktiv ist nur das Ruleset `basic` (alle Branches, `enforcement: active`) mit der einzigen Regel Copilot-Code-Review; Drafts und Pushes werden nicht automatisch geprüft, Bypass-Akteure sind keine eingetragen. Es gibt keine verpflichtenden Statuschecks und keine Pflicht-Review. Auto-Merge, Merge-Commit, Squash und Rebase sind erlaubt. Folge: #212 wurde mit roter Matrix gemergt, #214 mit roter Windows-Vollprüfung.

Drei Eigenheiten der Workflows verhindern, dass die bestehenden Jobs einzeln als Pflichtchecks taugen:

1. Ein übersprungener Job zählt bei GitHub als bestandener Pflichtcheck. `Eigenständiges Paket (Windows x64)` wird bei roter Windows-Vollprüfung übersprungen und wäre damit „grün“.
2. `Glide-Paket macOS arm64` hat keinen `pull_request`-Auslöser, sondern läuft für PRs nur per `workflow_dispatch`. Als Pflichtcheck bliebe er ohne manuellen Start dauerhaft ausstehend.
3. Pfadfilter gelten nur für `push`: `Glide-Dokumentation` filtert Pushes auf `main`, `Glide-Paket macOS arm64` Pushes auf Quell- und Paketpfade. Für `pull_request` haben `Glide-Prüfung` und `Glide-Dokumentation` keinen Pfadfilter; jeder PR, auch ein reiner Doku-PR, erzeugt deren Checks. Ein späterer Doku-Schnellweg darf deshalb nicht über `paths` gebaut werden (Korrektur 05.12.2026; exakte Checknamen im [QA-Nachlauf](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-prüfnachlauf-und-e07-provenienz-05122026)).

**Empfehlung (Owner-Entscheidung B):** ein zusätzlicher Sammeljob `Merge-Tor` in `python-app.yml` mit `needs:` auf Grundstufe, Bootstrap, Linux- und Windows-Vollprüfung und Windows-Paket, `if: always()`, der nur bei `success` aller Abhängigkeiten grün wird (`skipped`, `failure`, `cancelled` → rot). Der macOS-Paketlauf bekommt einen `pull_request`-Auslöser oder wird über `workflow_call` in denselben Lauf gezogen und ebenfalls Abhängigkeit des Tors. Danach im bestehenden Ruleset `basic` (Ziel nur `main`) ergänzen: „Require a pull request before merging“, „Require status checks to pass“ mit `Merge-Tor` und `CodeQL`, „Block force pushes“, „Restrict deletions“. Keine Bypass-Akteure, damit die Regel auch für den Inhaber gilt; Auto-Merge darf bleiben, weil er dann auf das Tor wartet. Die Workflowänderung ist ein eigener kleiner PR nach Freigabe; die Ruleset-Einstellung nimmt der Inhaber selbst vor.

### 1.1 Entwicklungs-, Prüf-, Liefer- und Veröffentlichungsachsen (strikt getrennt)

| Achse | Aktueller Stand (05.12.2026) | Einordnung / Hinweis |
|---|---|---|
| **1. Entwicklungsstand** | Main `287a3a14` nach PR [#215](https://github.com/n05a-design/glide-to-do/pull/215) (PR #211–#215 gemergt; #215 änderte nur Prüfwerkzeug und Doku). Windows-Vollprüfung weiterhin rot, jetzt in `test_ki_arbeitsablauf` (Kontextpaket), siehe [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#integrationsabschluss-pr-215-05122026). | Korrektur und Main-Prüfstände getrennt verfolgen. Main hat keine verpflichtenden Statuschecks (siehe [Repository-Schutz](#repository-schutz-und-merge-tor-befund-05122026)). |
| **2. Geprüfter Quellstand (GitHub CI)** | Läufe zu Main und dem Korrekturstand im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-plattformübergreifende-stabilisierung-05122026). | Die vollständige Matrix auf dem finalen Head ist das technische Tor. |
| **3. Framework-Integrationsstand** | Quellstand: Shell **0.13.2** (`SHELL_COMPAT_SINCE = "0.6.2"`), Bento **0.5.5** (`SHELL_MIN_VERSION = "0.12.0"`), Softwarekatalog `2026.12.07`, 6 `brand_assets/*.{svg,png}` | D112-Checkpoint `b7e9025efd705f08` (69 Dateien), nach den Vertragsnachträgen zu globalen Innenabständen und Überschriftflächen erzeugt und verifiziert; nicht aus einem Commit gepinnt oder für Übernahmen freigegeben. Historischer E07-Checkpoint `75ec9e4f27811ea0` bleibt unverändert. Die Folgeprojekte nutzen tatsächlich `8a63d166…` aus `e9508757` (Shell 0.12.0, Bento 0.5.1); Bytes am 05.12.2026 aus Git-Blobs bestätigt ([QA-Nachlauf](../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-prüfnachlauf-und-e07-provenienz-05122026)). |
| **4. Python-Lieferstand (`07_Python-Versionen`)** | Kandidat 1.3.0 · Format 27 · System V1.122 · Bento 0.5.6 · Shell 0.13.3. | Python-Abgleich auf dem Korrekturstand mit 158 Code-Dateien und 169 Ressourcen. |
| **5. Gebauter Paketstand** | GitHub Actions baut Entwicklungsartefakte für die jeweiligen Quellcommits. | Der Workflow `Glide-Release-Entwurf` ist die anschließende Stufe nach Freigabe und Tag-Push. |
| **6. Letzter GitHub-Prerelease** | `v1.2.1` (30.11.2026) | Per GitHub-Release-API als veröffentlicht und als Prerelease bestätigt. |
| **7. Letzter GitHub-Prerelease mit Paketen** | `v1.2.1` (30.11.2026, Commit `514e67d6`) | Fünf Paket-/Skill-Dateien und fünf SHA-256-Beilagen laut Release-API. |
| **8. Phase-III-Kandidat** | **Glide 1.3.0** nach Versionswechsel von 1.2.1, auf Main integriert. | D51-Phasenprüfung und [Freigabe](../01_Repository/Glide/docs/10_VEROEFFENTLICHUNG.md) stehen aus. |

### 1.2 Vollständige Versionsmatrix

| Komponente / Vertrag | Aktueller Wert | Status / Hinweis |
|---|---|---|
| **Glide Application (`VERSION` / `APP_VERSION`)** | `1.3.0` | Entwicklungskandidat auf Main, nicht veröffentlicht; letzter veröffentlichter Prerelease `v1.2.1` |
| **Glide-Systemregister (`GLIDE_SYSTEM_VERSION`)** | `V1.116` auf Main und im Korrekturbranch | Der Host nutzt die bestehenden D112-Komponenten. |
| **Glide Shell Framework (`SHELL_VERSION`)** | `0.13.2` (`SHELL_COMPAT_SINCE = "0.6.2"`) | Zusätzlich `controls.HeaderCard`; neue externe Übernahme erfolgt erst aus geprüftem Framework-Checkpoint |
| **Glide Bento System (`BENTO_VERSION`)** | `0.5.6` (`SHELL_MIN_VERSION = "0.12.0"`) | `ProductAboutView` (Hero, Geschwisterprodukte ohne Doppelung, Technik-Tabelle, dynamischer Themewechsel), CSS-SVG-PNG-Fallback in `CatalogLogoProvider`; `BentoCard.fill_key` färbt Außenfläche und Innenbereiche synchron; Python-3.11-Importfix bleibt enthalten. |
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

1. **Windows-Vollprüfung grün machen:** PR #215 ist gemergt; T323/T325 besteht unter Windows. Offen ist `test_ki_arbeitsablauf` (Kontextpaket unter Windows nicht geschrieben). Erst die vom Test jetzt gemeldete Ursache lesen, dann gezielt korrigieren (bei `src/glide` als Produktionsrunde), anschließend Windows-Paket und Matrix auf Main prüfen.
2. **Dokumentation und Abschlussprüfung:** QA-Bericht, Phase-III-Register, Entwicklungsplan, Übergabe, Changelog und Paketierungs-README mit tatsächlichen Ergebnissen, Exitcodes und 22-Punkte-Prüfung synchronisieren.
3. **Paketgrenzen prüfen:** P08 bleibt BLOCKIERT. PDF-Fail-close und Produktionssperre bleiben wirksam. M15 bleibt deaktiviert. Nach der technischen Stabilisierung die [D111-/D112-Produktabnahme](Glide_Manuelle_Pruefung.md) durchführen.
4. **E07 unverändert lassen:** Checkpoint `75ec9e4f27811ea0` bleibt als historischer Ausgangspunkt erhalten. Dokumentierter Folgeprojektstand ist `8a63d166…` aus `e9508757` ([E07A](Ecosystem/E07A_STEPS_Integration.md#3-verbindlicher-framework-checkpoint-e06-final--e07), [E07B](Ecosystem/E07B_Chess_and_Chains_Integration.md#3-verbindlicher-framework-checkpoint-e06-final--e07)); eine Freigabe als neuer kanonischer Checkpoint braucht eine Inhaberentscheidung. STEPS und Chess & Chains werden nicht bearbeitet.
5. **Vorbereitete Nachläufe ohne Auftrag:** Framework-Checkpoint mit D112, Python-3.11-Importprobe, Skill-Fassung und DE/EN-Handbuch stehen als Vorlage im [Phase-III-Register](Glide_Phase3_Register.md#d112-nachlauf-vorbereitete-folgeaufträge-05122026).

### 3.2 Owner-Entscheidungsvorlage (keine Entscheidung hiermit getroffen)

#### Konsolidierte Entscheidungen A–F (Stand 05.12.2026, keine davon getroffen)

| | Frage | Optionen | Empfehlung und Begründung | Was danach passiert |
|---|---|---|---|---|
| **A** | D32 bei hoher DPI-Skalierung (1,501 → 122 px statt 120 px) | A: Grenze skaliert oberhalb 1,3873 proportional · B: absolut 120 px, Außenrand ab 1,45 von 9 auf 7 px · C: als bekannte Grenze dokumentieren | **A.** Typografie und Bedienhöhen bleiben; die Prüfung rechnet die Grenze aus der gemessenen Skalierung. B ändert die Design-Richtlinien, C lässt künftige High-DPI-Läufe rot. Details [oben](#owner-entscheidung-d32-bei-hoher-tk-skalierung). | D32-Nachtrag, Anpassung `test_aufgaben3380.py`, nativer High-DPI-Lauf |
| **B** | Verpflichtende Statuschecks und Merge-Schutz für `main` | 1: Sammeljob `Merge-Tor` + Ruleset mit Pflichtcheck · 2: Einzeljobs als Pflichtchecks · 3: unverändert, manuelle Disziplin | **1.** Option 2 lässt übersprungene Jobs als grün durch und blockiert PRs bei pfadgefilterten oder manuell gestarteten Läufen. Option 3 hat dreimal versagt (#212, #214, #215 bei laufender Windows-Prüfung). Befund und Konfiguration [oben](#repository-schutz-und-merge-tor-befund-05122026). | Kleiner Workflow-PR, danach Ruleset-Änderung durch den Inhaber |
| **C** | CodeQL: Default Setup oder eigener Workflow | 1: Default Setup behalten · 2: eigener Workflow mit `.pyw`-Abdeckung (`.github/workflows/codeql.yml`, derzeit `disabled_manually`) | **Zuerst Abdeckung belegen, dann entscheiden.** Default Setup ist laut API `configured` (actions, python, ruby; Suite `default`, seit 14.11.2026) und auf allen PRs grün. Offen ist, ob die Hauptdatei `src/glide/app.pyw` analysiert wird; nur dann bleibt 1 ausreichend. Nie beide gleichzeitig aktiv. | Abdeckungsnachweis aus der Analyse; bei fehlender `.pyw`-Abdeckung Option 2 |
| **D** | Menschliche Freigabe von D111 und D112 | Freigeben · mit Befunden freigeben (Nachlaufliste) · zurückweisen | **Erst nach grüner Matrix am finalen PR-#215-Head** und interaktiver Abnahme nach [Prüfliste](Glide_Manuelle_Pruefung.md#interaktive-nachabnahme-phase-iii-05122026). Automatisierte Geometrie ersetzt keine Sichtprüfung. | Abnahmeprotokoll mit Quellhash, Plattform, DPI, Theme, Sprache |
| **E** | Neuer Framework-Checkpoint zur Übernahme in STEPS und Chess & Chains | Checkpoint `b7e9025efd705f08` freigeben · neuen Checkpoint aus dem Main-Commit nach #215 erzeugen und freigeben · Übernahme zurückstellen | **Neuen Checkpoint aus einem Commit erzeugen.** `b7e9025efd705f08` stammt aus nicht committeten Änderungen auf `e884f021` und ist nicht reproduzierbar gepinnt. Freigabe erst nach D (D112 ist Teil des Vertrags). | `framework_checkpoint.py` auf dem Main-Commit, Prüfung, Manifest-Eintrag; Übernahme je Folgeprojekt als eigener Auftrag |
| **F** | Weitere Produktentwicklung: echte Einstellungskategorien, erweiterte Eingabe, Startseiten-Excellence | Pausieren bis D · einen Schnitt freigeben · alle drei bündeln (D51) | **Pausieren bis D, dann ein Schnitt.** Reihenfolge: Einstellungskategorien (Struktur besteht bereits als Seitennavigation), dann erweiterte Eingabe, dann Startseite. Bündeln aller drei vergrößert den gemeinsamen Volllauf und das Risiko. | Scope- und Abnahmeanweisung je Schnitt; Volllauf nach D51 |

Die folgende Tabelle führt die übrigen, länger laufenden Entscheidungen.

| Thema / Kennung | Ausgangslage, Frage und Optionen | Empfehlung / Risiko | Erforderlicher Nachweis |
|---|---|---|---|
| Aktive Ansichtsfarbe – D68 | Aktive Ansichtsumschalter bleiben gemäß U15 neutral; soll das so bleiben oder künftig die Themenfarbe erhalten? | Bis zur Wahl neutral belassen; Themenfarbe könnte Zustandsrollen mit Hinzufügen verwechseln. | Owner-Auswahl plus Hell-/Dunkel- und Nicht-Farb-Signalvergleich. |
| Startseite / Dashboard – D12, D50, D51 | Produktive P09-A/B-Komposition ist automatisiert geprüft; native visuelle Abnahme offen. Bestehende individuelle Kacheln/Größen erhalten oder neue Komposition separat beauftragen. | Keine Layoutoptionen ergänzen, bevor die aktuelle Komposition geprüft ist; Risiko: zusätzliche Dichte/Inkonsistenz. | Menschliche Screenshots/Bedienprotokoll mit synthetischen Daten, Größen, Theme und Sprache. |
| Shell / Bento – D95, D96, D100, D105, D106 | Ebenengrenzen und Shell-First-Vertrag sind entschieden. S12/Screenreader-Abnahme ist gemäß D96/D58 nicht freigegeben; P09-C änderte keine Framework-API. | Grenzen beibehalten; keine produktspezifische Logik in Shell/Bento verlagern. | Separater, begründeter Vorschlag nur bei konkretem generischen Bedarf; Kompatibilitäts- und Consumer-Nachweis. |
| Native Produkt- und Tastaturabnahme – I6, D42 | Automatisierte PR-Prüfungen ersetzen Windows-/macOS-Sicht-, Fokus- und Bedienabnahme nicht. Optionen: Abnahme jetzt durchführen oder offen belassen. | Offen kennzeichnen, bis echte Plattformprüfung erfolgt; Risiko einer falschen Freigabe vermeiden. | Prüfliste mit Plattform, Quellhash, Python/Tk, Geometrie, Theme/Sprache und Beobachtungen. |
| Screenreader – D58, D96 | Screenreader-Gesamtabnahme bleibt bis zu konkretem Bedarf zurückgestellt; native CI-Aufträge „NVDA“/„Orca“ waren in der Vollmatrix übersprungen. | D58-Status nicht stillschweigend ändern; Owner kann den Bedarf neu priorisieren. | Explizite Owner-Auswahl und getrennte NVDA/Orca-Nachweise. |
| PDF / P08 – D43, I3 | Fail-close-Verhalten bleibt zwingend; macOS-Quellprobe verweigert ohne Ressourcenlimit. Optionen für Produktion bestehen erst nach vollständigen Ressourcen-, Worker-, Paket- und Plattformnachweisen. | Produktionssperre beibehalten; keine einzelne grüne CI-Prüfung als Produktionsfreigabe werten. | Native Windows/macOS/PyInstaller-Speicher-, Zeit-, Abbruch-, Handle- und Prozesslebensdauernachweise sowie Owner-Abnahme. |
| Python-Lieferabgleich – D104 | Kandidat und Python-Spiegel per SHA-256 abgeglichen. | Native Pakete dem jeweiligen Commit zuordnen. | Lieferabgleich und Paketnachweise im QA-Bericht. |
| CodeQL – I12 / WA-43 | Siehe Entscheidung C oben. Default Setup ist per API seit 05.12.2026 lesbar: `configured`, actions/python/ruby, Suite `default`; der eigene `.github/workflows/codeql.yml` ist `disabled_manually`. Die `.pyw`-Abdeckung ist offen. | Keine Einstellung ändern; nicht beide Systeme ungeprüft aktivieren. | Owner-Auswahl zwischen Default Setup und späterem eigenem `.pyw`-Spiegelworkflow, plus nachgewiesene Analyseabdeckung der Hauptdatei. |
| P09-D – D51 / E-P1–E-P5 | Vorschlagsliste im Register ist kein Auftrag. Optionen: hier pausieren oder nach Owner-Entscheidung einen abgegrenzten P09-D-Schnitt starten. | Für diesen Checkpoint pausieren; kein Folgepaket autorisiert. | Neue explizite Scope-/Abnahmeanweisung, bevor Implementierung startet. |
| Glide 1.3.0 – D51, D104 | 1.3.0 ist Entwicklungsziel, nicht freigegebene Version. Optionen: nach Abschluss der ausgewählten Phase zur Produktionsrunde oder Ziel neu bewerten. | Keine vorzeitige Versionierung. | Gewählter Umfang, eingefrorene Vollprüfung, dokumentierte Abnahme, Versions- und Lieferfreigabe. |

### 3.3 Geltende Git- und Sicherheitsregeln

- **Git-Grenzen:** Kein Push, Merge, Force-Push, Tag, Release oder öffentliche Paketveröffentlichung ohne ausdrückliche Inhaberfreigabe; fremde Worktrees und `main` nicht verändern; keine Änderungen an STEPS oder Chess & Chains innerhalb von Glide-Aufträgen.
- **Daten- und Testregeln:** Nie echte Nutzerdaten; `GLIDE_DATA_DIR` vor jedem Import/Start auf einen kurzen temporären Ordner außerhalb OneDrive setzen; Python immer mit `-B` starten; keine Benutzerpfade oder Geheimnisse einchecken.

---

## 0. Sofortübergabe WA-41 – zuerst lesen

> [!IMPORTANT]
> Diese Überschrift bleibt als bestehendes Linkziel im Gesamtsystem unverändert erhalten. Sie betrifft die historische Fehleruntersuchung zur Systemstabilität (27.10.–05.11.2026); der aktuelle Projektstand und die operativen Prioritäten stehen oben in den Abschnitten [1](#1-tatsächlicher-stand) bis [3](#3-nächste-arbeit-und-handlungsanweisungen).

- **WA-41A / WA-41B:** Sporadische Interpreter-/Prozessfehler auf PC-02 Intel (`0xC0000005`, `0xC0000409`) und ein einmalig abweichender künstlicher Bestand (kein belegter Verlust echter Nutzerdaten). BIOS-/CPU-Einstellungen nicht ändern, keine unnötige Stressserie auf PC-02; geschützte lokale Belege unter `tests/qa-3.48.0/lokale_belege/` Git-ausgeschlossen erhalten.
