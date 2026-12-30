# E07-A – STEPS: Shared Framework Integration (Arbeitsauftrag)

Stand 25.12.2026 · Ziel-Checkpoint **`c4f322ae26da1d21`** aus Glide 1.4.1 (`effa859a`) · Shell 0.23.2 / Bento 0.11.0 · Glide-System V1.141.21 · **Etappe A am 25.12.2026 übernommen ([steps #338](https://github.com/n05a-design/steps/pull/338), Main `2affc41d`), native Abnahme und Etappe B offen**

Eigenständig ausführbarer Auftrag für den Entwicklungsagenten von [STEPS](https://github.com/n05a-design/steps). Etappe A hat der Inhaber am 25.12.2026 freigegeben; sie ist ausgeführt. Etappe B beginnt erst mit einem eigenen Inhaberauftrag, bis dahin gilt der Pin `c4f322ae`. Die Abschnitte 2 bis 7 beschreiben Ausgangsstand und Ausführung von Etappe A, die Abnahme in Abschnitt 8 ist offen.

## 1. Ziel und Grenzen

**Etappe A** hebt STEPS von Shell 0.17.0 und Bento 0.8.0 auf den Stand aus Glide 1.4.1. Sie ist seit dem 25.12.2026 ausgeführt. **Etappe B** übernimmt später die Komponenten, die sich in M3.4.3 bis M3.4.5 stabilisieren (Abschnitt 9).

Keyboard, Tonleitern, Akkorde, Progressionen, Harmonik, MIDI-Export, Wissensbibliothek und Lernbereiche bleiben in STEPS. Die musikalische Fachlogik wird nicht zur Angleichung an Glide verändert. Speicherformat, `settings.json`, Altimport, Korpora und Exportverträge bleiben unverändert.

## 2. Ausgangsstand

| Punkt | Stand (gelesen 25.12.2026, vor Beginn neu prüfen) |
|---|---|
| Main | `c545416175f9aef53799aeb06d466528d68c87a7`, Version 0.10.0-dev, Python ab 3.11 |
| Eingebundener Pin | `240d2b605216bc2def0dbe99bda8c7cc10f07cea28ac9f41aaddfb1a8726f3b9` aus Glide `3c43321bc1ffcee34e7ace57e9b0b2d587eb9f01`, Shell 0.17.0, Bento 0.8.0, System V1.131.0 |
| Ablage der Pakete | `glide_shell/` und `glide_bento/` in der Repository-Wurzel |

Ist Main weitergelaufen, zuerst den Unterschied lesen und die betroffenen Zeilen dieses Auftrags neu prüfen. Fremde lokale Änderungen, Stashes und Worktrees sichern und nicht anfassen.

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

**Schnittstellen gegenüber dem Pin in STEPS.** Keine öffentliche Schnittstelle ist entfernt oder in der Signatur geändert. Neu sind das Modul `design_contract` sowie `HeaderCard.set_glass`, `SidebarSurface.set_radius/.set_surface`, `padded_entry`, `single_line_height`, `card_surface_geometry`, `update_card_surface`, `update_glass_edges`, `SettingsDraft.accept_saved/.raw`, `window_geometry.place_over` und `WorkspaceHost.set_labels/.set_sidebar_radius/.set_sidebar_suppressed` samt `navigation_factory`, `show_actionbar` und `show_status`. Der Vergleich des Werkzeugs erfasst nur Namen und Signaturen der Shell, keine Verhaltensänderung und kein Bento. Verhalten belegen deshalb die Tests in Abschnitt 7.

## 4. Etappe A: Ausführung

Auf einem eigenen Produktbranch in STEPS arbeiten. `<ck>`, `<stage>` und `<sicherung>` liegen außerhalb des Repositorys in kurzen lokalen Pfaden. `<glide>` ist der Glide-Klon.

1. **Ausgang belegen.** `python -B scripts/check_glide_integration.py` und die vollständige Suite auf der unveränderten Basis ausführen und das Ergebnis festhalten.
2. **Übernahme über einen Zwischenordner.** Direkt auf die Repository-Wurzel angewendet bricht `shell_uebernehmen.py` mit Exitcode 2 ab: Der Host-Scan liest auch `research/STEPS_Bibliothek/`, und die dortige Datei `Ordnerliste.py` enthält kein Python. Die Datei nicht verändern. Stattdessen nur die Programmquellen prüfen lassen:

   ```sh
   mkdir <stage> && cp -a app src design glide_shell glide_bento <stage>/
   python3 -B <ck>/tools/shell_uebernehmen.py --mit-bento --sicherung <sicherung> <stage>
   python3 -B <ck>/tools/shell_uebernehmen.py --pruefen --mit-bento <stage>
   cp -a <stage>/glide_shell <stage>/glide_bento .
   ```

   Entfernt der neue Stand keine Datei, genügt das Kopieren. `diff -r` zwischen `<stage>` und Repository muss danach für beide Pakete leer sein.
3. **Pins und Tests nachführen.** Das Checkpoint-Manifest kopieren und den [Referenzpatch](Referenz/E07A_STEPS_Pins_und_Tests.patch) anwenden. Er passt auf Main `c5454161`; bei neuerem Main die Stellen aus der Tabelle unten von Hand nachziehen.

   ```sh
   cp <ck>/CHECKPOINT.json manifests/glide/CHECKPOINT.json
   git apply <glide>/00_Arbeitsvorbereitung/Ecosystem/Referenz/E07A_STEPS_Pins_und_Tests.patch
   python -B scripts/check_glide_integration.py      # erwartet: PASS
   ```
4. **Dokumente nachführen** (Tabelle unten). Datierte Berichte unter `docs/audit/`, `docs/audits/` und `docs/handover/` bleiben unverändert.
5. **Host-Anpassungen** aus Abschnitt 5 mit Kennzeichen „in A“ umsetzen.
6. **Prüfen und abnehmen** nach Abschnitt 7, Pull Request im Projekt nach dessen Regeln.

| Datei | Änderung |
|---|---|
| `manifests/glide/CHECKPOINT.json` | Manifest des Checkpoints |
| `GLIDE_INTEGRATION_MANIFEST.json` | Kennung, Quellcommit, Versionen, Katalog, Prüfsummen der übernommenen Manifeste |
| `scripts/check_glide_integration.py` | `SNAPSHOT` |
| `tests/test_glide_shell_integration.py` | Commit, Versionen, 49 auf 50 Shell-Dateien |
| `tests/test_package_artifacts.py` | Versionen im Wheel-Test, 49 auf 50 Dateien |
| `tests/test_settings_framework_defects.py` | Der Merker für den behobenen Mausraddefekt entfällt zugunsten der echten Prüfung. Der Kopf wird als gestapelter Aufbau geprüft (480 px und 860 px, DE/EN, nichts abgeschnitten) |
| `README.md`, `README.de.md`, `CHANGELOG.md` | Versionen und Übernahmeeintrag |
| `docs/governance/glide/INVENTORY.json`, `UPSTREAM_REQUESTS.md`, `VALIDATION.md` | Pin, Status der Anforderungen (Abschnitt 6), neuer Prüfnachweis |
| `docs/roadmap/ROADMAP_AND_RESOURCE_PLAN.md` | aktueller Framework-Stand |
| `docs/design/GLIDE_DESIGN_CONTRACT.md`, beide `glide-shell`-Skills | nur, soweit sie einen aktuellen Stand behaupten |

`docs/governance/glide/upstream/` ist eine eigene Achse mit eigenem Pin. Sie wird nur in einem eigenen Schritt fortgeschrieben, nicht nebenbei.

## 5. Bereiche: direkt kompatibel oder anzupassen

„In A“ heißt: Teil der ersten Etappe. „Keine“ heißt: In der Vorabprobe lief der Bereich mit unverändertem Hostcode.

| Bereich | Einstieg in STEPS | Anpassung | Zu prüfen |
|---|---|---|---|
| AppHost | `app/main.py`, `create_desktop_host` | keine | Start, Schließen, SIGTERM, `add_shutdown` des WorkspaceHost |
| WorkspaceHost | `app/ui/main_window.py` | keine. `_SettingsUnlistedRegistry` bleibt, weil die Shell kein `listed=False` kennt | Navigation, Kompaktleiste, Fußzeile, Fokus nach Rückkehr, eigene Klaviaturleiste |
| SettingsView | `app/ui/settings_panel.py` | keine. `labeled_choice` bleibt für Auswahlfelder mit mehr als vier Optionen | Vorschau, Übernehmen, Verwerfen, `confirm_leave`, Suche, Themewechsel |
| SettingsRegistry | `app/settings.py`, `build_registry` | keine | Schlüssel, Standardwerte, Altimport, atomares Speichern |
| Startseite, Bento-Karten und Raster | `app/ui/ecosystem.py`, `StartPage` | keine | schmale und breite Fenster, Kennzahlen, Leerzustand |
| Scrollen | `BentoViewport` in `app/ui/ecosystem.py` | keine Pflicht. Die Eigenlösung läuft neben dem gemeinsamen Weg. Ablösung durch `ScrollRouter` ist Etappe B | Mausrad, Trackpad, verschachtelte Flächen, zweites Fenster |
| Produktinformation | Produktseiten in `app/ui/ecosystem.py` | keine | Kriterien in Abschnitt 8 |
| Komponentengalerie | Dialog 900×690 und Dialog 575×460 in `app/ui/ecosystem.py` | **in A:** Größe über `apply_window_geometry` begrenzen und mit `window_geometry.place_over` über das Hauptfenster setzen | 1280×720 mit Taskleiste, 125 % und 150 % |
| Symbole | `action_picker`, eigene Musiksymbole | keine. `symbols` und `symbol_picker` nur bei tatsächlichem Bedarf einführen | Musiksymbole unverändert |
| ThemeProvider | `app/ui/theme.py` | keine | Hell, Dunkel, Akzent `#209F95`, Schriftgrößen, Kontrast |
| Fokus und Dialoge | `app/ui/dialog_support.py`, `ModalDialog` | keine Pflicht. Der Dialog setzt den Anfangsfokus selbst, HQA-018 betrifft ihn nicht. Umstellung auf `wait_modal` ist Etappe B | Anfangsfokus, Tab, Escape, Fokusrückgabe |
| Fensterverwaltung | `apply_window_geometry`, `SCREEN_RESERVE` | keine Pflicht. Setzt Größe, nicht Position | zweiter Monitor, kleine Bildschirme |
| Hostspezifische Einstellungen | Akzent, Hintergrund, Ecken, Schrift, Animation, Hinweise, Sprache; intern Fenster- und Seitenleistenwerte | keine | Wirkung vor und nach Neustart |
| Musikfunktionen | `src/`, Harmonik, MIDI, Wissensbasis | **verboten zur bloßen Angleichung** | vollständige Suite, Ergebnisse identisch |
| Leistung | siehe Abschnitt 7 | beobachten | Messung vor und nach der Übernahme auf dem Zielgerät |
| Datenspeicherung | `settings.json`, Altimport `preferences.json` | keine | Dateien vor und nach dem Lauf vergleichen |
| Paketierung | `pyproject.toml`, native Entwicklungsbauten | keine im Wheel. `package-data` deckt `*.json`, `*.md`, `LICENSE` und `brand_assets/` | Katalog, Logos und Lizenz im fertigen Windows-, macOS- und Linux-Paket |

**Sichtbare Änderungen, die gewollt sind:** linksbündige Navigation, abgerundete Seitenleistenfläche mit Trennlinie über der Fußzeile, Kopf, Kategorien und Aktionen der Einstellungen als Bento-Karten, nach innen gesetzter Fokusrahmen. Der Einstellungsinhalt wird dadurch niedriger. Mit eingeblendeter Klaviaturleiste bleiben bei 1100×760 rund 260 px Scrollhöhe. Der Inhalt bleibt vollständig erreichbar. Ob das reicht oder STEPS die Klaviaturleiste in den Einstellungen ausblendet, entscheidet der Inhaber in der Sichtabnahme.

## 6. Eigene Übergangslösungen

| Lösung in STEPS | Stand am neuen Checkpoint | Handlung |
|---|---|---|
| Merker für `bind_all` beim Mausrad (Anforderung A) | im Framework behoben | Merker entfernen, Anforderung schließen |
| Schmaler Einstellungskopf (Anforderung B) | im Framework behoben, Suche steht unter dem Titel | Anforderung schließen |
| `LicenseView` mit fester Umbruchbreite 520 (Anforderung E) | offen | behalten, an Glide gemeldet |
| `labeled_choice` für mehr als vier Optionen | offen | behalten |
| `_SettingsUnlistedRegistry` | offen | behalten |

Fehlt eine allgemeine Funktion, wird sie nicht im Host nachgebaut, sondern gemeldet: anforderndes Projekt, Anwendungsfall, Checkpoint, genutzte Komponenten, fehlende Funktion, Datenvertrag, Interaktion, Wiederverwendbarkeit, Plattformen, Designanforderungen, Abnahmekriterien und Risiken ([Entwicklungsplan §4.8.2](../Glide_Entwicklungsplan.md#482-governance-und-rückmeldevertrag)).

## 7. Prüfung

**Vorabprobe vom 25.12.2026** (Linux, Tk 8.6, Xvfb, künstliche Daten, Wegwerfkopie):

- Die vollständige Suite umfasst 1.341 Tests. Auf der alten Basis scheiterten neun an der flachen Historie des Prüfklons. Dieselben neun scheiterten auf dem neuen Stand. Ein vollständiger Klon ist deshalb Voraussetzung für die Abnahme.
- Neu rot waren nur Prüfungen, die alte Versionen, Dateizahlen oder die beiden behobenen Defekte festschrieben. Mit dem Referenzpatch sind sie grün. Ein Produktfehler wurde nicht gefunden.
- Diese Anleitung wurde danach auf einem frischen Klon von der Checkpoint-Erzeugung bis zum bestandenen Integrationsprüfer ausgeführt.

| Vorgang (Median, Linux/Xvfb) | Basis | Neuer Stand |
|---|---|---|
| Start | 208 bis 222 ms | 232 bis 246 ms |
| Einstellungen öffnen | 35 bis 37 ms | 69 bis 77 ms |
| Kategorie wechseln | 37 bis 42 ms | 47 bis 53 ms |
| Zurück zur Startseite | 22 bis 25 ms | 52 bis 57 ms |

Der Zuwachs ist relativ deutlich, die Bedienung bleibt unter 100 ms. Auf Windows und macOS neu messen. Glide-Zahlen sind kein Ersatz.

**Pflicht in der Host-Umsetzung:** Integrationsprüfer, vollständige Suite aus vollständigem Klon, Selbsttests der übernommenen Kopie (Shell 16/16, Bento 16/16), `python -m glide_shell.conformance`, Linkprüfung, CI samt Paket- und Plattformjobs, native Bedienung unter Windows und macOS. `unittest discover -t .` funktioniert in STEPS nicht, weil `tests` kein importierbares Paket ist; Testmodule beim Namen nennen oder den CI-Aufruf verwenden.

## 8. Abnahme

Nicht bestanden ist die Abnahme, solange ein Punkt fehlt oder nur simuliert ist.

- Prüfungen aus Abschnitt 7 grün, Fachregressionen unverändert, Nutzerdaten und Formate unverändert.
- Native Sicht- und Bedienabnahme unter Windows (100, 125, 150 und 200 %) und macOS: Hell und Dunkel, DE und EN, schmal und breit, Tastatur, Mausrad, Trackpad, Escape, erneutes Öffnen. Screenreader getrennt ausweisen.
- Native Pakete enthalten Katalog, Logos und Lizenz.
- Rückweg einmal ausgeführt (siehe unten).
- Die 22-Punkte-Abschlussregel aus `glide_shell/KI_ANLEITUNG_NEUE_PROJEKTE.md` ist im Projekt verankert.

**Gemeinsame Softwareübersicht:**

- **Gemeinsamen Softwarekatalog produktiv übernehmen:** `software_catalog.load_ecosystem()` und `glide_bento.marketing.PortfolioView` ohne eigene parallele Marketing- oder Katalogkopie einbinden.
- **Alle drei Projekte anzeigen:** **Glide**, **STEPS** und **Chess & Chains** erscheinen gemeinsam in fester Reihenfolge (`include_current=True`).
- **Alle drei Original-Produktlogos anzeigen:** Die freigegebenen Markenressourcen aus `glide_shell/brand_assets/` werden über `CatalogLogoProvider` (mit `BoundedCache` und strenger SVG-/PNG-Prüfung) unverzerrt und in ihren Originalfarben dargestellt – keine Buchstabenkacheln als reguläre Darstellung.
- **Alle drei offiziellen GitHub-Beschreibungen vollständig anzeigen:** Vollständige Beschreibungen direkt in den Karten (nicht nur im Tooltip oder extern), getrennt von Kurzbeschreibung und Funktionsliste.
- **Eigene Anwendung korrekt kennzeichnen:** `current_id="steps"` markiert ausschließlich die STEPS-Karte als **„Diese Anwendung“** (DE) bzw. **„This app“** (EN) im eigenen STEPS-Host-Akzent; Markenfarben anderer Produkte verändern das STEPS-Theme nicht.
- **DE/EN konsistent unterstützen:** Produktbeschreibungen, Status-, Lizenz- und Link-Beschriftungen in Deutsch und Englisch umschaltbar.
- **Offline-Fähigkeit und Datenschutz bewahren:** Keine Netzabfragen, keine Telemetrie, kein automatisches Öffnen von Links (nur per explizitem Klick über den Host-Öffner).
- **Gemeinsame Ressourcen verwenden:** Ausschließlich die über den Checkpoint mitgelieferten Katalog- und Logo-Dateien nutzen; keine getrennten lokalen Marketing-Kopien oder doppelten Logos pflegen.
- **Produktive Sicht- und Bediennachweise erstellen:** Aufnahmen in Hell/Dunkel, DE/EN, schmaler und breiter Fenstergröße sowie Nachweis für Fokus, Schließen (Escape), Wiederöffnen und Link-Klick-Callback.

**Rückweg.** `<sicherung>` ist der Ordner `framework-<Zeitstempel>`, den das Werkzeug ausgibt.

```sh
python3 -B <ck>/tools/shell_uebernehmen.py --mit-bento --zurueck <sicherung> <stage>
```

Danach beide Pakete aus `<stage>` zurückkopieren, dabei die neuen Dateien `glide_shell/design_contract.py` und `glide_bento/design_projection.py` entfernen, und die übrigen Dateien mit Git zurücknehmen. Einfacher ist der Revert des Pull Requests. In der Vorabprobe waren beide Pakete nach dem Rückweg bytegleich zur Basis. Einstellungen und Nutzerdaten sind nicht betroffen, weil sich kein Format ändert.

**Rückmeldung an Glide:** Commit und Pull Request in STEPS, übernommene Kennung, Prüfergebnisse je Plattform, Messwerte, offene Abnahmen und neue Framework-Anforderungen für die [G6-Matrix](../Glide_G6_Integrationsmatrix_und_Plan.md#12-restmatrix-g66).

## 9. Etappe B: spätere gemeinsame Komponenten

**Host-Branch `4a9d6c03`** Fokus nach dem Neuaufbau der Einstellungen unter Windows geprüft. 15 Workspace-Tests. Der neuere ButtonRow hielt alle Aktionen in DE und EN bei 480 → 960 → 480 px sichtbar. Auf dem Pin bleibt Befund F offen. Details in [G6.6](../Glide_G6_Integrationsmatrix_und_Plan.md). Keine Integration oder Pin-Freigabe.

**Vorbereitung nach Glide #319 (26.12.2026)** Etappe A und der Pin `c4f322ae` bleiben bestehen. Die Shell-Standardnavigation enthält ab 0.24.1 eine Fokuskorrektur. Für STEPS nach M3.4.5 aus einem ausdrücklich freigegebenen Format-2-Checkpoint übernehmen. Vor dem Pin-Wechsel Kompatibilität, Host-Konformität, lokalen Rückweg mit Hashvergleich, Paketstart, Tastaturdock, Einstellungen bei 480 px in DE und EN sowie Fokus nach Größenänderung prüfen. Native und persönliche Nachweise je Plattform getrennt führen. Gemeinsame Formulare bleiben eine Bedarfsentscheidung.

**Etappe-B-Abgleich auf den finalen Foundation-Checkpoint `93c5cccf` (27.12.2026, [steps #346](https://github.com/n05a-design/steps/pull/346)):**
- **Quelle:** Finaler Format-2-Checkpoint `93c5cccf56c69cf0a5bd62692c0d57c1dd23e16766f86de4f9da68c1bfa50503` aus konsolidiertem Glide `main` `e0ab6d03654093aa9934b214d33f8500b9125f95` (Tree `66f13005`, PR #322 R1/R2/R3 atomarer Rollback; Vollmatrix `52124558942` und `main`-Lauf `52135508073` grün), Shell `0.24.1`, Bento `0.12.0`, Glide-System `V1.141.43`, Glide `1.4.4`.
- **Komponentenvergleich gegen STEPS `main` (`0438b8ad`, nach PR #342 & PR #345 R5/R6, Zwischen-Pin `9ee8482e`):** **0** geänderte Python-Laufzeitdateien, **0** geänderte Marken-/Ressourcendateien; geändert sind ausschließlich **13** Framework-`.md`-Standzeilen, **2** Paketmanifeste (`glide_shell/SHELL_MANIFEST.json`, `glide_bento/BENTO_MANIFEST.json`), die im Checkpoint gebündelten Werkzeuge (`shell_uebernehmen.py` mit PR #322) sowie `manifests/glide/CHECKPOINT.json`, `GLIDE_INTEGRATION_MANIFEST.json`, `scripts/check_glide_integration.py` und `tests/test_glide_shell_integration.py`.
- **Erhalt & Qualifizierung:** OWNER-02 / ADR-006, OA-0043 Feature-Freeze, permanentes `KeyboardDock`, `_SettingsUnlistedRegistry`, `labeled_choice`, Musik-/MIDI-/JSON-Invarianz und die `35/35`-Auditmatrix aus PR #345 bleiben unberührt. Lokal grün: `scripts/check_glide_integration.py`, `glide_shell.selftest` (16/16), `glide_bento.selftest` (16/16), 104 zielgerichtete Suiten sowie bytegleiche `--zurueck`-Rückkehr nach `9ee8482e` (73/73).
- **Trennung Checkpoint ↔ App `1.4.5`:** Die anschließende D104-App-Runde `1.4.5` ändert keine Framework- oder Werkzeugbytes; `93c5cccf56c69cf0` bleibt ohne erneute Consumer-Migration verbindlich.
- **Status:** PR #346 ist in STEPS `main` (`85263c8d008da82fa59e82d0aa713433bd644a67`) integriert; Checkpoint-Blob `0a1c71215be248d27024b180f40720ab6165bcbf` stimmt auf `main` mit Glide (`e69b1eff`) und Chess & Chains (`5f278e33`) überein. Technische Integration damit abgeschlossen; der post-merge `main`-Lauf `52160650516` meldet zwei abgebrochene macOS-Jobs (`Curation skill`, `Python wheel artifact`) zur gezielten Nachqualifizierung durch den STEPS-Agenten.

Kein offenes Glide-Paket ist Voraussetzung für Etappe A. Erst in Etappe B folgen, jeweils aus einem neuen Checkpoint und mit eigenem Auftrag:

| Thema | Auslöser |
|---|---|
| Gemeinsame Formularbausteine | Nur bei belegtem gemeinsamen Bedarf, abgeschlossener Qualifizierung und eigener Freigabe |
| Nutzbare Bildschirmfläche ohne Taskleiste in der Shell | Umsetzung der gemeldeten Anforderung; danach Galerie und Dialoge umstellen |
| `ScrollRouter` statt `BentoViewport`-Eigenlösung, `wait_modal` statt eigenem `grab_set` | nach Etappe A, nur mit messbarem Nutzen und eigener Regression |
| `listed=False`, Auswahlfelder ab fünf Optionen, flexible Lizenzansicht | nach Umsetzung im Framework die Übergangslösungen aus Abschnitt 6 entfernen |

Auflage aus HQA-027: Ein `BentoGrid` braucht eine vorgegebene Breite, etwa durch ein Canvas-Fenster mit fester Breite; ein Fenster, das seine Breite aus dem Raster bezieht, kann unter macOS endlos umschalten. Bildlaufleisten dürfen beim Ein- und Ausblenden keine Inhaltsbreite ändern. Die vorhandenen Raster des Hosts sind nach Codedurchsicht vom 25.12.2026 nicht betroffen, ein Lauf am Mac dazu steht aus.

## 10a. Anschlussauftrag Globaler Außenfluchten- und Viewport-Vertrag (30.12.2026, Shell 0.25.0 / Bento 0.13.0)

Nach Qualifizierung und Freigabe des neuen Checkpoints (`Shell 0.25.0`, `Bento 0.13.0`, Glide-System `V1.141.47`) in STEPS gezielt umsetzen (ohne automatische Pin-Änderung vorab):
1. Framework-Übernahme per `shell_uebernehmen.py --mit-bento` aus dem freigegebenen Checkpoint.
2. `app/ui/ecosystem.py::BentoViewport`: separat rechts gepackte `ThemedAutoScrollbar` (`scrollbar.pack(side=tk.RIGHT)`) und horizontalen Breitenabzug durch `highlightthickness=2` durch `ThemedAutoScrollbar.place_in_margin(...)` und `highlightthickness=0` ersetzen (Fokusindikator ohne Außenflucht-Versatz erhalten).
3. Zentrale `SettingsView`- und `BentoGrid._header_frame`-Korrekturen ohne doppelte hostseitige Randkompensation übernehmen.
4. Sichtbare Kartenaußenkanten (`0` logische Einheiten Sollversatz gegen `HeaderCard`), Navigationszustände und Negativregressionen in den STEPS-Prüfungen verankern.

## 10b. Übertragbarkeit des dimensionalen Designsystems (D125, Shell 0.27.0 / Bento 0.15.0)

- **Zentrale Rollen (`design_contract` v2 / `design_projection`):** Abstände (`space.*`, `inset.*`), Typografie (`type.*`), Zeilenhöhen (`row.compact`..`row.expanded`, berechnet über `design_contract.row_height()`), Bedienhöhen (`control.*`, `chrome.*`), Breiten (`width.*`) und Breakpoints (`breakpoint.*`).
- **Produktentscheidungen in STEPS:** Fachspezifische Domänenansichten (z. B. Sequenzer/KeyboardDock/Notenraster) bleiben fachlich eigenständig (`EXCLUDED`); allgemeine Listen-, Navigations-, Dialog- und Einstellungsflächen nutzen die zentralen Rollen ohne parallele lokale Pixelkonstanten.
- **Pflichtprüfungen & Pin-Schutz:** Bei späterer Übernahme aus einem neu qualifizierten Checkpoint bleiben der produktive Pin (`93c5cccf56c69cf0`) bis zur ausdrücklichen Freigabe unverändert; neue Komponenten weisen Konformität über `design_contract.validate()`, `glide_shell.conformance` und gerenderte Geometrieprüfungen nach.

## 10. Herkunft früherer Fassungen

Dieser Abschnitt ist reine Geschichte. Der vollständige frühere Wortlaut steht im [Stand v1.4.1](https://github.com/n05a-design/glide-to-do/blob/effa859ac649b7bea8a0a08b3ab7e3ef8f4ba643/00_Arbeitsvorbereitung/Ecosystem/E07A_STEPS_Integration.md).

- **E07, freigegeben 30.11.2026.** Kopfzeile damals: Stand 30.11.2026 (E07 freigegeben) · Glide 1.2.1 (Entwicklungs- und Abnahmestand) · Aufgabenformat 27 · Finaler Checkpoint **`75ec9e4f27811ea0`** aus `93bd1124a8d5e275edbe3d09365154b9ce327049`, Shell 0.12.0, Bento 0.5.0.
- **Provenienzabgleich 05.12.2026.** Tatsächlich übernommen wurde `8a63d166a5f9ce85b0a3394bc3e3d6f26955fbfc8926abd47070bb8849c86895` aus `e950875776234c7409f163f8f2fc3cb3c16b4d8c` (Bento 0.5.1). Beleg: [QA-Nachlauf](../../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-prüfnachlauf-und-e07-provenienz-05122026).
- **M2, freigegeben 13.12.2026.** Pin `d10a92005e2e2c50c76d5cadb2049a1c9973d601b14d2b36a80fc12e75ccc6ae` aus `448515ff31ece5361c863aa0130e9a8097bdf7b1`. STEPS führt am gelesenen Main weiter den älteren Pin `240d2b60…` aus Abschnitt 2 und übernahm den M2-Pin nicht.
