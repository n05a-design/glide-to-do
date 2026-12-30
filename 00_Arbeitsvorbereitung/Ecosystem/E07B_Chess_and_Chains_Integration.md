# E07-B – Chess & Chains: Shared Framework Integration (Arbeitsauftrag)

Stand 25.12.2026 · Ziel-Checkpoint **`c4f322ae26da1d21`** aus Glide 1.4.1 (`effa859a`) · Shell 0.23.2 / Bento 0.11.0 · Glide-System V1.141.21 · **Etappe A am 25.12.2026 übernommen ([chess-and-chains #106](https://github.com/n05a-design/chess-and-chains/pull/106), Main `c550a864`), native Abnahme und Etappe B offen**

Eigenständig ausführbarer Auftrag für den Entwicklungsagenten von [Chess & Chains](https://github.com/n05a-design/chess-and-chains). Etappe A hat der Inhaber am 25.12.2026 freigegeben; sie ist ausgeführt. Etappe B beginnt erst mit einem eigenen Inhaberauftrag, bis dahin gilt der Pin `c4f322ae`. Die Abschnitte 2 bis 7 beschreiben Ausgangsstand und Ausführung von Etappe A, die Abnahme in Abschnitt 8 ist offen.

## 1. Ziel und Grenzen

**Etappe A** hebt Chess & Chains von Shell 0.18.0 und Bento 0.9.1 auf den Stand aus Glide 1.4.1. Sie ist seit dem 25.12.2026 ausgeführt und als erste der beiden Übernahmen empfohlen, weil das Übernahmewerkzeug hier ohne Umweg läuft. **Etappe B** übernimmt später die Komponenten, die sich in M3.4.3 bis M3.4.5 stabilisieren (Abschnitt 9).

Schachregeln, Engine-Anbindung, Spielstände, Puzzle-Daten, Studien, Analyse und Fachinteraktionen bleiben erhalten. Glides Aufgaben-, Listen- und Projektfunktionen werden nicht übernommen. Speicherformate bleiben unverändert.

## 2. Ausgangsstand

| Punkt | Stand (gelesen 25.12.2026, vor Beginn neu prüfen) |
|---|---|
| Main | `f2148acd5dfcad4365274fcbfba95548b5820988`, Python ab 3.11 |
| Eingebundener Pin | `6fbd4ecdba38d26541b34b4172958b9a340b264e8fa86e86828b46ad73f2a28d` aus Glide `49f05a1a04bdf74aa5949dd62de8e73613409fe2`, Shell 0.18.0, Bento 0.9.1, System V1.133.2 |
| Ablage der Pakete | `src/glide_shell/` und `src/glide_bento/` |
| Geltende Architekturentscheidungen | ADR-002 (Shell-Nutzung), ADR-006 (Verteilung), ADR-008 (Übersichten), ADR-009 (Git und OneDrive), ADR-010 (Navigation) |

Die Angabe `240d2b60…` in der früheren Fassung dieses Auftrags ist überholt (Abschnitt 10). Ist Main weitergelaufen, zuerst den Unterschied lesen und die betroffenen Zeilen dieses Auftrags neu prüfen. Fremde lokale Änderungen, Stashes und Worktrees sichern und nicht anfassen.

## 3. Verbindlicher Framework-Checkpoint

| Merkmal | Wert |
|---|---|
| Kennung | `c4f322ae26da1d21b410c47d52525995ed097c2180b85c2d8c5e2cf5adadb4dd` |
| Quelle | Glide `effa859ac649b7bea8a0a08b3ab7e3ef8f4ba643` (Tag `v1.4.1`), Tree `599f30220d8b6d3e62cf3459fa854e7fe6a16a6d` |
| Vertrag | Format 2, `git-blobs`, `posix-path-codepoint`, 75 Dateien, keine lokalen Abweichungen |
| Fassungen | Shell 0.23.2 (kompatibel seit 0.6.2), Bento 0.11.0 (verlangt Shell ab 0.19.1), Glide-System V1.141.21, Katalog `2026.12.15`, Glide 1.4.1 |
| Quellmanifeste (SHA-256) | Shell `de692299f3eabb796fab94541a77d9d079f2e559402a2f61f889277c925f9e7f`, Bento `55f86ae499053ee2d830d7fcc5647a8720ef1496ad978b82f6e1d71e2ea6a3f7` |
| Dateiliste mit Prüfsummen | [Manifest](../Checkpoints/Glide_Framework_Checkpoint_1.4.1_release_effa859a.json), SHA-256 `735245e38991ca4c1d072eec16165d9ca2d88663c82ff5e6dfdd88cf11f511e3` |
| Lizenz und Anleitungen | MPL-2.0 (`LICENSE` je Paket), README, Aktualisierung, Neuprojekt- und Migrationsanleitung DE/EN, Startprompt für KI-Agenten |
| Status | Kandidat für die erste Ökosystem-Synchronisierung. Kein Abschluss der Unified Foundation und noch kein freigegebener Consumer-Pin |

Der Nachweis zu Reproduzierbarkeit, Wiederherstellung und Vorabproben steht in der [G6-Matrix](../Glide_G6_Integrationsmatrix_und_Plan.md#121-checkpoint-c4f322ae). Den Ordner erzeugt jeder Glide-Klon mit vollständiger Historie bytegleich neu. Die Kopie des Manifests gehört dazu, weil `created` sonst abweicht und der Host die Prüfsumme der Manifestdatei führt:

```sh
# im Glide-Repository, <ck> ist ein neuer Ordner außerhalb jedes Repositorys
python3 -B 01_Repository/Glide/scripts/pflege/framework_checkpoint.py <ck> --commit effa859ac649b7bea8a0a08b3ab7e3ef8f4ba643 --basis 7dcd8dc0
cp 00_Arbeitsvorbereitung/Checkpoints/Glide_Framework_Checkpoint_1.4.1_release_effa859a.json <ck>/CHECKPOINT.json
python3 -B <ck>/tools/framework_checkpoint.py --pruefen <ck>      # erwartet: „unverändert“
```

Nie aus einem Glide-Arbeitsbaum übernehmen. Die Framework-Kopien im Host bleiben unverändert.

**Schnittstellen gegenüber dem Pin in Chess & Chains.** Keine öffentliche Schnittstelle ist entfernt oder in der Signatur geändert. Neu sind das Modul `design_contract` sowie `HeaderCard.set_glass`, `SidebarSurface.set_radius/.set_surface`, `padded_entry`, `single_line_height`, `card_surface_geometry`, `update_card_surface`, `update_glass_edges`, `window_geometry.place_over` und `WorkspaceHost.set_labels/.set_sidebar_radius/.set_sidebar_suppressed` samt `navigation_factory`, `show_actionbar` und `show_status`. Der Vergleich des Werkzeugs erfasst nur Namen und Signaturen der Shell, keine Verhaltensänderung und kein Bento. Verhalten belegen deshalb die Tests in Abschnitt 7.

## 4. Etappe A: Ausführung

Auf einem eigenen Produktbranch in Chess & Chains arbeiten. `<ck>` und `<sicherung>` liegen außerhalb des Repositorys in kurzen lokalen Pfaden. `<glide>` ist der Glide-Klon.

1. **Ausgang belegen.** `python -B scripts/verify_glide_integration.py` und das vollständige Checks-Gate auf der unveränderten Basis ausführen und das Ergebnis festhalten.
2. **Vorprüfung und Übernahme:**

   ```sh
   python3 -B <ck>/tools/shell_uebernehmen.py --pruefen --mit-bento src
   python3 -B <ck>/tools/shell_uebernehmen.py --mit-bento --sicherung <sicherung> src
   python3 -B <ck>/tools/shell_uebernehmen.py --pruefen --mit-bento src
   ```
3. **Pins und Tests nachführen.** Das Checkpoint-Manifest kopieren und den [Referenzpatch](Referenz/E07B_Chess_Pins_und_Tests.patch) anwenden. Er passt auf Main `f2148acd`; bei neuerem Main die Stellen aus der Tabelle unten von Hand nachziehen.

   ```sh
   cp <ck>/CHECKPOINT.json integrations/glide_shell/CHECKPOINT.json
   git apply <glide>/00_Arbeitsvorbereitung/Ecosystem/Referenz/E07B_Chess_Pins_und_Tests.patch
   python -B scripts/verify_glide_integration.py      # erwartet: „E07-B conform“
   ```
4. **Dokumente nachführen** (Tabelle unten). Datierte Berichte unter `docs/reports/` bleiben unverändert.
5. **Host-Anpassungen** aus Abschnitt 5 mit Kennzeichen „in A“ umsetzen.
6. **Prüfen und abnehmen** nach Abschnitt 7, Pull Request im Projekt nach dessen Regeln.

| Datei | Änderung |
|---|---|
| `integrations/glide_shell/CHECKPOINT.json` | Manifest des Checkpoints |
| `GLIDE_INTEGRATION_MANIFEST.json` | Kennung, Quellcommit, Versionen, Katalog, Quelllinks, Prüfsummen, Prüflauf `51710428660` (Glide-Prüfung auf `effa859a`, erfolgreich) |
| `scripts/verify_glide_integration.py` | Kennung, Quellcommit, Versionen, Prüflauf |
| `tests/test_glide_shell_integration.py` | Version, 49 auf 50 Shell-Dateien |
| `tests/test_settings_window.py` | Zwei Scrolltests brauchen Inhalt, der wirklich überläuft. Die Zusicherungen bleiben unverändert |
| `README.md`, `README.de.md`, `CHANGELOG.md`, `AGENTS.md`, `GLIDE_DEVELOPMENT_CONTRACT.md` | Versionen und Übernahmeeintrag |
| `docs/design/GLIDE_DESIGN_CONTRACT.md`, `docs/handover/AGENT_HANDOVER.md`, `docs/roadmap/WORK_PACKAGES.md` | aktueller Framework-Stand |
| Skills `chess-quality`, `chess-ui-engineering`, `glide-shell` | Versionen, jeweils in `.agents/skills/` und `.claude/skills/` |
| `docs/architecture/GLIDE_ADOPTION_MATRIX.md` | Übernahmestand je Komponente |
| `tests/test_navigation_architecture.py` | Versionsangabe im Beschreibungstext |

## 5. Bereiche: direkt kompatibel oder anzupassen

„In A“ heißt: Teil der ersten Etappe. „Keine“ heißt: In der Vorabprobe lief der Bereich mit unverändertem Hostcode. Pfade ohne Angabe liegen unter `src/chess_and_chains/`.

| Bereich | Einstieg | Anpassung | Zu prüfen |
|---|---|---|---|
| SettingsWindow | `ui/settings_window.py` | keine im Ablauf. Der Zugriff von `_retheme` auf interne Teile der `SettingsView` (`_f`, `_c`, `_title`, `_update_status`, `_category_ids`) funktioniert weiter, ist aber kein öffentlicher Vertrag | Vorschau ohne Speichern, Übernehmen, Verwerfen, Escape, erneutes Öffnen, Themewechsel bei offenem Fenster |
| Einstellungen | `storage/settings.py` | keine | Schlüssel, Standardwerte, Sprachmarke, Datei vor und nach dem Lauf |
| WorkspaceHost | `ui/app.py` | keine. Das Brett besitzt sein Seitenpanel weiter selbst (`OWN_SIDE_PANEL_WORKSPACES`, ADR-010) | getrennter Zustand der Navigation, Kompaktleiste, Rückkehr zum Brett |
| AppHost | `ui/app.py` | keine | Start, Schließen, laufende Engine beim Beenden |
| Produktidentität und Katalog | `ui/glide_views.py` | keine | Kriterien in Abschnitt 8 |
| Schachbrett und Interaktion | `ui/board.py`, `ui/pieces.py` | **verboten zur bloßen Angleichung** | Ziehen, Klicken, Tastatur, Drehen, Animation, legale Züge |
| Studio und Studien | `ui/studio_views.py`, `ui/study_dialog.py` | keine | stabile Identität der offenen Studie nach Einstellungen und Themewechsel (PQ04.5) |
| Puzzlebereich | `puzzles/`, Ansichten in `ui/app.py` | keine | stabile Identität des offenen Puzzles, Fortschritt |
| Komponentengalerie | Dialog 900×650 in `ui/glide_views.py` | **in A:** Größe begrenzen und mit `window_geometry.place_over` setzen | 1280×720 mit Taskleiste, 125 % und 150 % |
| Fensterplatzierung | `ui/dialogs.py`, `place_dialog` | **in A:** Titelleiste und Taskleiste berücksichtigen. Das Einstellungsfenster (980×680) reicht nach Codelage bei 1280×720 unter die Taskleiste. Das ist hergeleitet, nicht gemessen | kleine Bildschirme, zweiter Monitor, Mindestgröße 560×460 |
| Figuren- und Symbolauswahl | `ui/position_editor.py`, `ui/pieces.py` | keine | `SymbolPicker` mit allen zwölf Figuren, Lizenzangaben |
| Hintergrundaufgaben | `background.TaskQueue` in App, Analyse, Ressourcen, Coach und Studien | keine | Abbruch, Ergebnis nach Schließen eines Fensters, Beenden mit laufender Engine |
| Ressourcencache | `BoundedCache` in `ui/pieces.py` | keine | Obergrenzen, Figurenwechsel, Speicher nach vielen Größenänderungen |
| Fokus | `wait_modal` und `bring_to_front` in Studien, Startseite, Produktseiten, Positionseditor und Partiensuche | keine. Diese Dialoge erhalten die Korrektur HQA-018 mit der Shell | Anfangsfokus, Tab, Escape, Fokusrückgabe. Replay, Textbrett und Darstellungsdialog nutzen eigenes `grab_set` und getrennt prüfen |
| Scrollen | `ui/scroll_routing.py` | keine. Genau ein `ScrollRouter` je Fenster (ADR-010) | verschachtelte Flächen, Mausrad, Trackpad |
| Paketierung | `pyproject.toml`, `native-builds.yml` | keine im Paketinhalt erkennbar | Katalog, Logos und Lizenz im fertigen nativen Paket |

**Bestehende ADRs.** Etappe A ändert keine. ADR-010 verlangt die Übernahme ausschließlich über einen Checkpoint und verbietet Änderungen an den Framework-Kopien. Beides hält dieser Auftrag ein. Nur Versionsangaben werden als datierter Nachtrag ergänzt.

**Sichtbare Änderungen, die gewollt sind:** linksbündige Navigation, abgerundete Seitenleistenfläche mit Trennlinie über der Fußzeile, Kopf, Kategorien und Aktionen der Einstellungen als Bento-Karten, nach innen gesetzter Fokusrahmen. Bei 980×680 scrollt eine Einstellungskategorie, die vorher ganz sichtbar war. Der Inhalt bleibt vollständig erreichbar.

## 6. Eigene Übergangslösungen

| Lösung in Chess & Chains | Stand am neuen Checkpoint | Handlung |
|---|---|---|
| `GlideDropdown` für Auswahlfelder mit mehr als drei Optionen | Das eingebaute Feld zeigt ab fünf Optionen weiter Rohkennungen | behalten, an Glide gemeldet |
| `place_dialog` | Die Shell hat `place_over`, aber noch keine nutzbare Bildschirmfläche ohne Taskleiste | in A korrigieren, in B durch die Shell-Lösung ersetzen |
| `_retheme` mit internen Zugriffen | kein öffentlicher Ersatz für alle Teile | behalten, bei jeder Übernahme prüfen |

Fehlt eine allgemeine Funktion, wird sie nicht im Host nachgebaut, sondern gemeldet: anforderndes Projekt, Anwendungsfall, Checkpoint, genutzte Komponenten, fehlende Funktion, Datenvertrag, Interaktion, Wiederverwendbarkeit, Plattformen, Designanforderungen, Abnahmekriterien und Risiken ([Entwicklungsplan §4.8.2](../Glide_Entwicklungsplan.md#482-governance-und-rückmeldevertrag)).

## 7. Prüfung

**Vorabprobe vom 25.12.2026** (Linux, Tk 8.6, Xvfb, künstliche Daten, Wegwerfkopie):

- Die Suite ohne Oberfläche lief auf altem und neuem Stand vollständig grün.
- Von 365 Oberflächentests waren auf der alten Basis alle grün, auf dem neuen Stand 362. Ein Test schrieb die alte Dateizahl fest. Zwei Scrolltests setzten Überlauf voraus, den der neue Aufbau an dieser Stelle nicht mehr hat. Mit dem Referenzpatch sind `test_settings_window` (48) und `test_glide_shell_integration` (36) vollständig grün. Ein Produktfehler wurde nicht gefunden.
- 113 Hostmodule sind konform. Link-, Richtlinien- und Starterprüfung sind vor und nach der Übernahme grün. `verify_integration_gate.py` braucht einen vorbereiteten Datenordner und ist nicht belegt.
- Diese Anleitung wurde danach auf einem frischen Klon von der Checkpoint-Erzeugung bis zum bestandenen Integrationsprüfer ausgeführt.

| Vorgang (Median, Linux/Xvfb) | Basis | Neuer Stand |
|---|---|---|
| Start | 628 bis 646 ms | 737 bis 742 ms |
| Einstellungen öffnen | 51 bis 60 ms | 74 bis 75 ms |
| Kategorie wechseln | 27 ms | 35 bis 37 ms |
| Einstellungen schließen | 17 bis 19 ms | 21 bis 24 ms |
| Brett öffnen | 93 bis 95 ms | 101 bis 103 ms |
| Startseite öffnen | 112 bis 118 ms | 125 bis 128 ms |

Der Start wird rund 100 ms langsamer, einzelne Bedienwege bleiben unter 130 ms. Auf Windows und macOS neu messen. Glide-Zahlen sind kein Ersatz.

**Pflicht in der Host-Umsetzung:** Integrationsprüfer, vollständiges Checks-Gate einschließlich `gui-native`, Selbsttests der übernommenen Kopie (Shell 16/16, Bento 16/16), `verify_integration_gate.py` mit vorbereitetem Datenordner, native Bauten, native Bedienung unter Windows und macOS.

## 8. Abnahme

Nicht bestanden ist die Abnahme, solange ein Punkt fehlt oder nur simuliert ist.

- Prüfungen aus Abschnitt 7 grün, Fachregressionen unverändert, Partien, Studien, Puzzle-Fortschritt und Formate unverändert.
- Native Sicht- und Bedienabnahme unter Windows (100, 125, 150 und 200 %) und macOS: Hell und Dunkel, DE und EN, schmal und breit, Tastatur, Mausrad, Trackpad, Escape, erneutes Öffnen. Screenreader getrennt ausweisen.
- Offene Studie und offenes Puzzle bleiben nach Einstellungen, Themewechsel und Sprachwechsel dieselben (PQ04.5).
- Native Pakete enthalten Katalog, Logos und Lizenz.
- Rückweg einmal ausgeführt (siehe unten).
- Die 22-Punkte-Abschlussregel aus `glide_shell/KI_ANLEITUNG_NEUE_PROJEKTE.md` ist im Projekt verankert.

**Gemeinsame Softwareübersicht:**

- **Gemeinsamen Softwarekatalog produktiv übernehmen:** `software_catalog.load_ecosystem()` und `glide_bento.marketing.PortfolioView` ohne eigene parallele Marketing- oder Katalogkopie einbinden.
- **Alle drei Projekte anzeigen:** **Glide**, **STEPS** und **Chess & Chains** erscheinen gemeinsam in fester Reihenfolge (`include_current=True`).
- **Alle drei Original-Produktlogos anzeigen:** Die freigegebenen Markenressourcen aus `glide_shell/brand_assets/` werden über `CatalogLogoProvider` (mit `BoundedCache` und strenger SVG-/PNG-Prüfung) unverzerrt und in ihren Originalfarben dargestellt – keine Buchstabenkacheln als reguläre Darstellung.
- **Alle drei offiziellen GitHub-Beschreibungen vollständig anzeigen:** Vollständige Beschreibungen direkt in den Karten (nicht nur im Tooltip oder extern), getrennt von Kurzbeschreibung und Funktionsliste.
- **Eigene Anwendung korrekt kennzeichnen:** `current_id="chess-and-chains"` markiert ausschließlich die Chess-&-Chains-Karte als **„Diese Anwendung“** (DE) bzw. **„This app“** (EN) im eigenen Host-Akzent; Markenfarben anderer Produkte verändern das Chess-&-Chains-Theme nicht.
- **DE/EN konsistent unterstützen:** Produktbeschreibungen, Status-, Lizenz- und Link-Beschriftungen in Deutsch und Englisch umschaltbar.
- **Offline-Fähigkeit und Datenschutz bewahren:** Keine Netzabfragen, keine Telemetrie, kein automatisches Öffnen von Links (nur per explizitem Klick über den Host-Öffner).
- **Gemeinsame Ressourcen verwenden:** Ausschließlich die über den Checkpoint mitgelieferten Katalog- und Logo-Dateien nutzen; keine getrennten lokalen Marketing-Kopien oder doppelten Logos pflegen.
- **Produktive Sicht- und Bediennachweise erstellen:** Aufnahmen in Hell/Dunkel, DE/EN, schmaler und breiter Fenstergröße sowie Nachweis für Fokus, Schließen (Escape), Wiederöffnen und Link-Klick-Callback.

**Rückweg.** `<sicherung>` ist der Ordner `framework-<Zeitstempel>`, den das Werkzeug ausgibt.

```sh
python3 -B <ck>/tools/shell_uebernehmen.py --mit-bento --zurueck <sicherung> src
```

Die übrigen Dateien mit Git zurücknehmen oder den Pull Request revertieren. In der Vorabprobe waren beide Pakete nach dem Rückweg bytegleich zur Basis. Einstellungen und Nutzerdaten sind nicht betroffen, weil sich kein Format ändert.

**Rückmeldung an Glide:** Commit und Pull Request in Chess & Chains, übernommene Kennung, Prüfergebnisse je Plattform, Messwerte, offene Abnahmen und neue Framework-Anforderungen für die [G6-Matrix](../Glide_G6_Integrationsmatrix_und_Plan.md#12-restmatrix-g66).

## 9. Etappe B: spätere gemeinsame Komponenten

**Host-Branch `1aa9d6bc`** Fokus nach dem Neuaufbau der Einstellungen unter Windows geprüft. Sechs Tests auf dem Pin. Mit neueren Bibliotheken vier Fokus- und Größenfälle bestanden. Die Breitenbegrenzung des Hosts bleibt erhalten. Details in [G6.6](../Glide_G6_Integrationsmatrix_und_Plan.md). Keine Integration oder Pin-Freigabe.

**Vorbereitung nach Glide #319 (26.12.2026)** Etappe A und der Pin `c4f322ae` bleiben bestehen. Die Shell-Standardnavigation enthält ab 0.24.1 eine Fokuskorrektur. Für Chess & Chains nach M3.4.5 aus einem ausdrücklich freigegebenen Format-2-Checkpoint übernehmen. Vor dem Pin-Wechsel Kompatibilität, Host-Konformität, lokalen Rückweg mit Hashvergleich, Paketstart, Brettfokus nach Größenänderung, Replay, Dialogposition und Einstellungen bei knapper Breite prüfen. Native und persönliche Nachweise je Plattform getrennt führen. Gemeinsame Formulare bleiben eine Bedarfsentscheidung.

**Etappe-B-Übernahme des finalen Foundation-Checkpoints `93c5cccf` (27.12.2026, [chess-and-chains #110](https://github.com/n05a-design/chess-and-chains/pull/110)):**
- **Quelle:** Finaler Format-2-Checkpoint `93c5cccf56c69cf0a5bd62692c0d57c1dd23e16766f86de4f9da68c1bfa50503` aus konsolidiertem Glide `main` `e0ab6d03654093aa9934b214d33f8500b9125f95` (Tree `66f13005`, PR #322 R1/R2/R3 atomarer Rollback; Vollmatrix `52124558942` und `main`-Lauf `52135508073` grün), Shell `0.24.1`, Bento `0.12.0`, Glide-System `V1.141.43`, Glide `1.4.4`.
- **Umsetzung & Qualifizierung:** Auf Basis von `main` `8b4a0a12` (nach PR #108 V0.5.0) über `CHECKPOINT_MODUS` in `feat/e07b-etappe-b-foundation` (`200c0512`) übernommen; keine Änderungen an Spiel-, Speicher-, Engine-, Puzzle- oder Brettlogik. Lokal grün: `scripts/verify_glide_integration.py` (113 Hostmodule), `glide_shell.selftest` (16/16), `glide_bento.selftest` (16/16), 165 UI-/Integrations- und 122 Kern-/Speicher-/Pakettests sowie bytegleiche `--zurueck`-Rückkehr nach `c4f322ae` (73/73).
- **Koordination mit PR #109 (`fix/packaging-runtime-license-discovery`):** 0 Dateiüberschneidungen (`packaging/*`, `scripts/probe_native_shutdown.py`, `tests/test_native_packaging.py`, Doku bleiben ausschließlich in PR #109 beim Chess-&-Chains-Agenten).
- **Trennung Checkpoint ↔ App `1.4.5`:** Die anschließende D104-App-Runde `1.4.5` ändert keine Framework- oder Werkzeugbytes; `93c5cccf56c69cf0` bleibt ohne erneute Consumer-Migration verbindlich.
- **Status:** PR #110 ist in Chess & Chains `main` (`5f278e3347c19762e2104ab14ef925613998da41`) integriert (`Checks gate` und 33+ PR-Checks in `52136877582` grün); Checkpoint-Blob `0a1c71215be248d27024b180f40720ab6165bcbf` stimmt auf `main` mit Glide (`e69b1eff`) und STEPS (`85263c8d`) überein. Technische Integration damit abgeschlossen; der post-merge `main`-Lauf `52161970697` zeigt drei abgebrochene macOS-Jobs sowie einen realen Fehler in `test_settings_keeps_action_focus_across_rebuild` (macOS/py3.11, `target=save_button, language=False`) zur Koordination mit PR #109 und dem Chess-&-Chains-Agenten.

Kein offenes Glide-Paket ist Voraussetzung für Etappe A. Erst in Etappe B folgen, jeweils aus einem neuen Checkpoint und mit eigenem Auftrag:

| Thema | Auslöser |
|---|---|
| Gemeinsame Formularbausteine | Nur bei belegtem gemeinsamen Bedarf, abgeschlossener Qualifizierung und eigener Freigabe |
| Nutzbare Bildschirmfläche ohne Taskleiste in der Shell | Umsetzung der gemeldeten Anforderung; danach `place_dialog` ablösen |
| `wait_modal` für Replay, Textbrett und Darstellungsdialog | nach Etappe A, nur mit eigener Fokusregression |
| Auswahlfelder ab fünf Optionen, flexible Lizenzansicht | nach Umsetzung im Framework die eigene Lösung aus Abschnitt 6 entfernen |

Auflage aus HQA-027: Ein `BentoGrid` braucht eine vorgegebene Breite, etwa durch ein Canvas-Fenster mit fester Breite; ein Fenster, das seine Breite aus dem Raster bezieht, kann unter macOS endlos umschalten. Bildlaufleisten dürfen beim Ein- und Ausblenden keine Inhaltsbreite ändern. Die vorhandenen Raster des Hosts sind nach Codedurchsicht vom 25.12.2026 nicht betroffen, ein Lauf am Mac dazu steht aus.

## 10a. Anschlussauftrag Globaler Außenfluchten- und Viewport-Vertrag (30.12.2026, Shell 0.25.0 / Bento 0.13.0)

Nach Qualifizierung und Freigabe des neuen Checkpoints (`Shell 0.25.0`, `Bento 0.13.0`, Glide-System `V1.141.47`) in Chess & Chains gezielt umsetzen (ohne automatische Pin-Änderung vorab):
1. Framework-Übernahme per `shell_uebernehmen.py --mit-bento` aus dem freigegebenen Checkpoint.
2. In `src/chess_and_chains/ui/glide_views.py::ScrollPane` den hostseitigen schmalen Workaround (`width=BentoTokens().gap_compact` / `8 px` und manuelles `scrollbar.place(...)`) durch `ThemedAutoScrollbar.place_in_margin(WORKSPACE_MARGIN)` ersetzen, sodass die volle Klick-/Ziehbreite wiederhergestellt ist und nach Übernahme von `SettingsView` und `BentoGrid._header_frame` keine doppelte hostseitige Randkompensation entsteht.
3. `tests/test_spacing_design_compliance.py` grün halten und um die `SettingsView`-Außenflucht sowie negative Regressionen ergänzen.

## 10b. Übertragbarkeit des dimensionalen Designsystems (D125, Shell 0.26.0 / Bento 0.14.0)

- **Zentrale Rollen (`design_contract` v2 / `design_projection`):** Abstände, Typografie, Zeilen-/Bedienhöhen (`row_height()`), Breiten und Breakpoints werden zentral aus Shell/Bento bezogen.
- **Produktentscheidungen in Chess & Chains:** Schachbrett-, Zuglisten- und Analyse-Domänengeometrie bleibt fachlich eigenständig (`EXCLUDED`); allgemeine Dialoge, Einstellungen und Startseitenkarten nutzen die zentralen Rollen und bewahren bestehende `93c5cccf`-Pins bis zur gesonderten Freigabe.
- **Pflichtprüfungen:** Neue/geänderte UI-Komponenten weisen Konformität über `design_contract.validate()`, `glide_shell.conformance` und gerenderte Geometrieprüfungen nach.

## 10. Herkunft früherer Fassungen

Dieser Abschnitt ist reine Geschichte. Der vollständige frühere Wortlaut steht im [Stand v1.4.1](https://github.com/n05a-design/glide-to-do/blob/effa859ac649b7bea8a0a08b3ab7e3ef8f4ba643/00_Arbeitsvorbereitung/Ecosystem/E07B_Chess_and_Chains_Integration.md).

- **E07, freigegeben 30.11.2026.** Kopfzeile damals: Stand 30.11.2026 (E07 freigegeben) · Glide 1.2.1 (Entwicklungs- und Abnahmestand) · Aufgabenformat 27 · Finaler Checkpoint **`75ec9e4f27811ea0`** aus `93bd1124a8d5e275edbe3d09365154b9ce327049`, Shell 0.12.0, Bento 0.5.0.
- **Provenienzabgleich 05.12.2026.** Tatsächlich übernommen wurde `8a63d166a5f9ce85b0a3394bc3e3d6f26955fbfc8926abd47070bb8849c86895` aus `e950875776234c7409f163f8f2fc3cb3c16b4d8c` (Bento 0.5.1). Beleg: [QA-Nachlauf](../../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-prüfnachlauf-und-e07-provenienz-05122026).
- **M2, freigegeben 13.12.2026.** Pin `d10a92005e2e2c50c76d5cadb2049a1c9973d601b14d2b36a80fc12e75ccc6ae` aus `448515ff31ece5361c863aa0130e9a8097bdf7b1`. Chess & Chains ersetzte damit am 13.12.2026 den Pin `240d2b60…` ([Bericht](https://github.com/n05a-design/chess-and-chains/blob/f2148acd5dfcad4365274fcbfba95548b5820988/docs/reports/2026-12-13_E07B-glide-m2-integration.md)) und übernahm am 14.12.2026 den heutigen Pin `6fbd4ecd…`.
