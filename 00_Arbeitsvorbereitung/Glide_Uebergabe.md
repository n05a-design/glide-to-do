# Glide – Übergabe an eine neue Sitzung

## Aktueller Stand: Glide 1.4.2 (25.12.2026)

Stand 26.12.2026 · Glide 1.4.2 · Glide-System V1.141.40 · Glide Shell 0.24.1 · Glide Bento 0.12.0 · Formate 27/2/2/2

- **Quelle:** Glide 1.4.1 ist seit dem 25.12.2026 als unsignierte Vorabversion [v1.4.1](https://github.com/n05a-design/glide-to-do/releases/tag/v1.4.1) veröffentlicht. Der Tag und der Ausgangspunkt von `entwicklung` zeigen auf `effa859a` (Tree `599f3022`). 1.4.0 erschien nicht einzeln, einen Tag `v1.4.0` gibt es nicht. Veröffentlicht: Glide Shell 0.23.2, Glide Bento 0.11.0. Folgestand: Glide Shell 0.24.1, Glide Bento 0.12.0. Formate 27/2/2/2. Prüfungen und Grenzen führt das [Freigaberegister](Glide_1_4_Release_Readiness.md).
- **Entwicklungsstand 1.4.2:** M3.4.2b und M3.4.3 sind umgesetzt, M3.4.4 ist für 1.4.3 in Main umgesetzt, persönlich noch nicht geprüft. Die jüngste Korrektur betrifft die Standardnavigation in Shell 0.24.1 (System V1.141.39, Bento 0.12.0). HQA-023 ist unter Windows und macOS bestätigt behoben. Der zweite Windows-Lauf auf `8bd9a640` bestätigte HQA-024 und zwei Dialoge und fand Restbefunde in Zeichenfarbe, Pixelsymbol, Projektübersicht und Datensicherheit; sie sind behoben und auf Windows und Mac nachgeprüft. Seit V1.141.27 führt der Quellstand die App-Version 1.4.2, `07_Python-Versionen` enthält dieselben Quellen. V1.141.28 setzt vier Befunde der persönlichen Mac-Abnahme um: Fehlermeldung am Feld, Auswahl mehrzeiliger Punkte, gesperrte Felder, Wechsel aus einer Zeichnung ([HQA-028 bis HQA-031](Glide_HQA_Verbesserungsregister.md#hqa-028--fehlermeldung-nicht-am-feld)). V1.141.29 schließt die Restbefunde des Mac-Gegentests: volle Listenfläche nach dem Rückweg ([HQA-032](Glide_HQA_Verbesserungsregister.md#hqa-032--liste-nutzt-nach-dem-rückweg-nur-einen-teil-der-fläche)), gesperrte Auswahlfelder, Schriftfarbe mehrzeiliger Punkte, die Meldung am Ende einer Maske und unter Windows der Grund beim blockierten Wechsel; am Mac nachgeprüft. V1.141.30 behebt den dadurch entstandenen Abbruch beim Designwechsel ([HQA-033](Glide_HQA_Verbesserungsregister.md#hqa-033--designwechsel-bricht-im-glasdesign-ab)) und färbt die Griffspalte mehrzeiliger Punkte. V1.141.31 zeigt in langen Auswahlfeldern den geltenden Eintrag sofort beim Aufklappen (Windows-Gegentest). V1.141.32 hält den Griffknopf der ausgewählten Zeile auch nach dem Speichern der Einstellungen in der Auswahlfarbe. 1.4.2 ist nicht veröffentlicht; die persönliche Restabnahme steht in der [Prüfliste](Glide_Manuelle_Pruefung.md#persönliche-restabnahme-142).
- **Dokumentationsabgleich:** Auf #313 folgt die Korrektur der Shell-Standardnavigation (0.24.1). Die unabhängige Vorbereitung für M3.4.5 führt System V1.141.40 und den Agenten-Skill `glide-to-do` 1.6.
- **Abgeschlossen:** Persönliche Restabnahme von 1.4.2 am Mac auf `bb57b79e` (Inhaber, 26.12.2026; vergleichbarer Main-Dateistand vor #313). Persönliche macOS-Abnahmerunde HQA-013, lokale Grundstufe und nativer macOS-Volllauf des Kandidaten `893d7036`. Die Plattform- und Paketnachweise stehen im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#lokale-freigabeprüfung-für-glide-140-23122026).
- **Getrennte Arbeitsstände** Die Sichtprüfung bleibt auf den Paketen von #319 (V1.141.39). V1.141.40 (`e870a2a9`) enthält die interne Bereinigung, den verschärften Liefervergleich (T371), die Korrektur des Erinnerungstests in `test_mindestgroesse330.py` sowie die manuelle `nachtest=hauptansichten143`-Option in `macos-paket.yml`. Die strenge lokale Grundstufe (`ci_grundstufe.py --lieferstand-streng`), die Bento-Projektions-Tokenprobe (0 Abweichungen über alle 33 typisierten Felder), die Vollprüfungen auf Glide `main` ([52022826595](https://github.com/n05a-design/glide-to-do/actions/runs/52022826595)) und `entwicklung` ([52025140550](https://github.com/n05a-design/glide-to-do/actions/runs/52025140550)), die Grundstufe des Dokumentationsnachlaufs ([52028552676](https://github.com/n05a-design/glide-to-do/actions/runs/52028552676)) sowie der gezielte native Mac-Nachtest [52026990551](https://github.com/n05a-design/glide-to-do/actions/runs/52026990551) (`T393`, `T420` 26/26, `test_mindestgroesse330.py` 75/68 + Mac-Paket) sind grün. PR #320 wurde auf `main` (`5ff854e6`) gemergt; STEPS PR #339 (`46379777`, Mac-Paketlauf [52024460826](https://github.com/n05a-design/steps/actions/runs/52024460826) grün) und Chess & Chains PR #107 (`3198af7d`, Lauf [52023598046](https://github.com/n05a-design/chess-and-chains/actions/runs/52023598046) 33/33 grün) sind jeweils in `main` integriert. Keine Freigabe zur Projektion oder zum Pin-Wechsel. Nach 1.4.4 folgt das Integrationsziel 1.4.5.
- **Offen:** Windows-Sicht-/DPI-Abnahme, Screenreader, Folgepakete der Designmigration und die Übernahme der Frameworks in Folgeprodukte. Status und Restpunkte stehen im [Entwicklungsplan](Glide_Entwicklungsplan.md#hqa--lokale-produktabnahme-140).
- **Integration (26.12.2026)** PR #313 und #319 sind gemergt. Main `00980f87`, Entwicklungsstand `8d72ce6b` und Test-Merge `699bfa94` haben Tree `3ffa2d6f`. Die geprüften Pakete aus [Lauf 51980997670](https://github.com/n05a-design/glide-to-do/actions/runs/51980997670) enthalten bereits die Hauptansichten für 1.4.3. Main bestätigte die Gleichheit im Folgelauf 52002385651. Native Gegenproben und persönliche Prüfung getrennt im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und in der [Prüfliste](Glide_Manuelle_Pruefung.md) führen. Keine Versions- oder Veröffentlichungsfreigabe daraus ableiten.
- **Ungeklärte lokale Stände:** Zwei Codex-Arbeitskopien aus der Zeit vor 1.4 enthalten nicht committete Änderungen an gemeinsamen Dateien: `glide-131-qualification` (Basis `e6516f9d`, acht Dateien, darunter `app.pyw` und `task_selection.py`) und `glide-visual-geometry` (Basis `6b886eb1`, 13 Dateien, darunter `app.pyw`, `controls.py`, `modal_session.py` und `window_geometry.py`). Beide Ausgangsstände sind in `entwicklung` enthalten. Der gesicherte Indexeintrag für `task_selection.py` (Blob `35d13102`) ist bereits in `82ddc163` enthalten. Die übrigen Arbeitsdateien sind nur auf dem Mac zugänglich. Vor jedem Abgleich vollständigen lokalen Bestand samt unversionierten Dateien sichern. Keine unkontrollierte Übernahme.
- **OneDrive-Arbeitskopie:** Am 26.12.2026 zunächst 35, später 73 und vor dem CI-Nachtrag 77 Commits hinter `8d72ce6b`. Lokal auf `5de0f0c8` geprüft. Alle 2.059 Dateien stimmen nach Normalisierung der Zeilenenden überein. `git fsck` meldet sechs leere lose Objekte, zwei Packs haben keinen Index. Die Server-Synchronisierung ist offen. Vor weiteren Arbeiten `origin/entwicklung` neu abfragen, aktive Worktrees und PRs prüfen und einen getrennten lokalen Arbeitsstand verwenden. Projektmaterial, Lesefassung, Windows-Abnahme und lokale Nachweise schützen.

## Marketing und Launch (24.12.2026)

Führend ist die [Marketingstrategie](Glide_Marketing_und_Launch.md) nach D123, Einstieg über die [Marketing-Übersicht](Marketing/README.md). Der [Codex-Master-Prompt](Marketing/Glide_Marketing_Master-Prompt.md) ist um die Bildpriorität des Inhabers ergänzt: H-B dunkel zuerst. Hero-Piloten und Produktserie sind produziert. Die Projektseiten in beiden Sprachen, die Installationsanleitung und die GitHub-Bilder sind seit PR #289 in `main` und beschreiben die veröffentlichte Vorabversion 1.4.1. Den Stand der übrigen Marketingarbeit führt die [Marketing-Übersicht](Marketing/README.md). Entscheidungen D01–D124 (D124: strikte Versionstrennung und Archivierung von Marketing- und Grafik-Assets, durch CI erzwungen); D117–D122 sind nur Schnittbezeichnungen im Systemregister. Keine App-Änderung, keine Veröffentlichung.

## Historischer Ausgangsstand Glide 1.4.0 vom 20.12.2026

- **Main:** `5fcdf129662565456712dff9ac352691109858cc`, Tree `086c60b24d464c4cff5d777510f40e6250327034` (Merge von PR #269, Tree identisch mit dem geprüften Kopf `6a34c633`).
- **Versionen:** App 1.4.0 (unveröffentlichter Entwicklungskandidat), System V1.141.0, Shell 0.22.1, Bento 0.11.0, Formate 27/2/2/2. Der lokale Folgeschnitt M3.4.1 führt V1.141.1 und ist nicht gepusht.
- **Abgeschlossen:** M0 bis M3.3 einschließlich G6.1 bis G6.4, D112 bis D115, VIS-01 bis VIS-05, Schnellerfassung als Referenzdialog (Inhaberabnahme 19.12.2026), Format-2-Checkpoint `3508f1c50dd6014b` für Main.
- **Offen:** M3.4.1 bis M3.4.5 (M3.4.1 lokal umgesetzt, nicht integriert), D116/SYM-01 (nur Planung, Typmatrix im Audit), G6.6 (Abschluss je Host), M4 bis M7.
- **Freigaben:** M2-Pin `d10a9200…` freigegeben; kein neuer Consumer-Pin. G6.5 zurückgestellt. Kein Release, kein Tag.
- **Native Prüfgrenzen:** Linux und Windows Vollprüfung, Windows-Paket, macOS-Paket und CodeQL auf Main grün. Native macOS-Vollprüfung grün (Tree-gleich). Persönliche Abnahme macOS/Windows, Windows-DPI und Screenreader stehen aus und werden nicht simuliert.
- **Veröffentlichungsstatus:** nicht veröffentlicht, keine automatische Veröffentlichung.
- **Maßgeblicher Bericht:** [Glide_1_4_Vollstaendigkeitsaudit.md](Glide_1_4_Vollstaendigkeitsaudit.md).

## Nachtrag 19.12.2026: M3.1–M3.3 auf Entwurfs-PR #268, Schnellerfassung R01/R02

System V1.140.14, Glide Shell 0.22.1, Glide Bento 0.11.0, App 1.3.1, Formate 27/2/2/2. Variante A (Gestaltungsvertrag in der Shell, Bento projiziert) ist Inhaberentscheidung. Der Stand liegt auf dem Branch `claude/glide-m3-design-system-pilot` und im **Entwurfs**-PR #268 (nicht gemergt; Main ist `4f7a3793ecc6e7ed28afca1f15f6b9abd3dbe50b`, PR #265–#267 sind integriert, die CodeQL-Umstellung ist durch PR #267 erledigt). Enthalten: Designinventar ([Glide_M3_1_Designinventar.md](Glide_M3_1_Designinventar.md)), Vertragsentwurf ([Glide_M3_2_Gestaltungsvertrag.md](Glide_M3_2_Gestaltungsvertrag.md)), `design_contract`, `design_projection`, Pilot Schnellerfassung, Pilotmesswerkzeuge. R01 (`880512bb`, Windows-Befund: überschriebene Configure-Bindung, System V1.140.1) und R02 (Tastaturbearbeitung nach Fehlern, Speicherbestätigung im Aktionsbereich, System V1.141.1) betreffen nur `show_quick_capture`. M3.4 und Consumer-Pin bleiben gesperrt; die persönliche Abnahme steht aus.

### Inhaberabnahme M3.3 (19.12.2026)

Persönliche Inhaberabnahme am 19.12.2026 (macOS, visuell): Der lokale Integrationskandidat `881ef70a` (damals System V1.140.9, Shell 0.22.1, Bento 0.11.0, App 1.3.1, Formate 27/2/2/2) wurde ohne weitere Beanstandung abgenommen und zur technischen Integration freigegeben; sie umfasst VIS-01 bis VIS-06, UX-01 bis UX-03, den 8-px-Abstand der Kopfkachel, den 12-px-Abstand über dem Einstellungsfuß, die Auffindbarkeit der Sicherungsaktionen, die zusammengeführte Herzzeile und die macOS-Symbolkorrektur. Übertragbarkeit: Die Neubasierung auf den gepushten Windows-Teststand `5d978254` (Versionsfolge V1.140.6 bis V1.140.10, dann V1.141.1 für diese Dokumentation) ändert gegenüber `881ef70a` ausschließlich Versionsdatei, Testdatei `test_eingabe3333.py` und Dokumente (geprüft mit `git diff --name-only`, kein Produktcode, keine Ressource); die visuelle Freigabe bleibt damit übertragbar. Nicht abgedeckt und weiter offen: persönliche Windows-DPI-Abnahme (A10), Screenreader-Abnahme, Windows-Vollprüfung, native macOS-Qualifizierung des zusammengeführten Trees, Paketierungen, CodeQL, Merge-Gate; die heutige Freigabe ersetzt keine davon.

## Nachtrag 19.12.2026: G6.4 in Main integriert

Main ist `b61430086146c5c7f5c9655a0232bdf3adaf01be` (PR #265, Merge-Commit; Tree `f1499e747b338266e216d4d7685753d327086bd6` identisch mit dem geprüften Kopf `ef52ef16`). Neuer Framework-Checkpoint-Kandidat `bc03bb04b217b6d8…` (nicht als Consumer-Pin freigegeben). G6.4 enthält: „Über diese App“ und „Weitere Projekte“ sind Kategorien der Einstellungen, die laufende App zeigt ihre tatsächliche Version über `product_identity.py`, die Datenordner-Aktionen stehen in „Daten und Speicher“. System V1.139.0; App, Shell, Bento und Formate unverändert. G6.5 ist durch Inhaberentscheidung zurückgestellt. Die CodeQL-Umstellung (vorbereitet im QA-Bericht), Consumer-Pins sowie persönliche macOS-/Windows-/DPI-/Screenreader-Abnahmen sind **nicht** freigegeben bzw. offen. Nächster Auftrag: M3 ([Vorlage im Entwicklungsplan](Glide_Entwicklungsplan.md#m3-entscheidungsvorlage-gemeinsame-gestaltungsverträge-nach-d115-stand-main-b6143008-19122026)). Die folgende Beschreibung des Standes bleibt für Main gültig, soweit sie nicht G6.4 betrifft.

## Aktueller Stand: G6.2 in Main integriert (18.12.2026)

- **Repository und Quelle:** `https://github.com/n05a-design/glide-to-do`, Branch `main`, Commit `4e56d56c181c13b6c02a207716d047c1eaf28db2` (Merge von PR #263 am 18.12.2026, 17:17 MEZ), Git-Tree `ee9f1303dcc24d84addc65bfefd85d2f006b9ea6` (identisch mit dem R10-Entwicklungscommit `6d7c3a122173270c45ea545819d01521ea71da44`). Neuere belegte Repository-Stände haben Vorrang.
- **Versionen (Main):** App 1.3.1, System V1.139.0 (M3-Branch: V1.141.1), Shell 0.21.2 (M3-Branch: Glide Shell 0.22.1, Kompatibilitätsbasis 0.6.2), Bento 0.10.2 (M3-Branch: Glide Bento 0.11.0, Mindest-Shell 0.19.1), Formate 27/2/2/2.
- **Runtime (macOS arm64):** CPython 3.14.11 mit Tcl/Tk 9.1.0 Aqua aus dem verifizierten D104-Runtime-Bau, als QA-Venv im lokalen Prüfordner; kein Neubau nötig. Windows hat eine eigene native Runtime; macOS-Runtime-Dateien nie als Windows-Runtime verwenden.
- **Checkpoints:** neuer, aus Main erzeugter Format-2-Checkpoint `5010aa7083109b5912220cb3ff6f95a08cc4258b642cf52f594379d9ff4c619a` (technisch qualifiziert, **nicht** als Consumer-Pin freigegeben). Historisch: R10-Checkpoint `52b27d1448d08181ce67747b075c17c44081e60db39e4124aa894c5c405c71bc` (gebunden an `6d7c3a12`, nicht umdeklarieren); der freigegebene M2-Pin `d10a92005e2e2c50…` bleibt unverändert.
- **Bestandene Prüfungen:** Remote auf Main: Dokumentation, Vollmatrix (Linux 159/0/1, Windows 159/0/1), Windows-Paketbau, Merge-Tor, macOS-Paketbau mit isoliertem Start. Native macOS-Vollprüfung auf dem identischen R10-Baum (158 ausgeführt, 0 Fehler, Aqua 3.14.11/Tk 9.1.0). Auf Main wurde sie wegen Tree-Gleichheit nicht wiederholt. Details im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md).
- **Offen:** persönliche Sicht- und Bedienabnahme des integrierten Main (macOS und Windows, Windows-DPI 100/125/150/200 %), Screenreader-Abnahme (CI-Jobs im Main-Lauf übersprungen), Inhaberfrage I12 zu CodeQL ist erledigt (PR #267: erweiterter Workflow, Standardeinrichtung `not-configured`).
- **Verbindliche Entscheidungen:** D104, D109, D112–D116. D113: Seitenleiste mit Erweitert/Kompakt/Ausgeblendet über einen zyklischen Kopfschalter, **kein** Einstellungsknopf in der Kopfzeile (Einstellungen über Fußzeile, kompaktes Zahnrad, Anwendungsmenü, `Cmd/Strg+,`, natives macOS-Menü, Überlaufmenü, Kompaktmodus). Kein zweiter Einstellungsdialog.
- **Aktuelle Aufgabe:** Remote-Qualifizierung und persönliche Abnahme des Entwurfs-PR #268 (M3.3), danach gesonderte Freigabe von M3.4. Restmatrix G6.6 ([Matrix §12](Glide_G6_Integrationsmatrix_und_Plan.md#12-restmatrix-g66)). G6.5 ist zurückgestellt.
- **Bekannte Risiken:** Glide-Katalogversion 1.2.1 gegen App 1.3.1 (G6.4, Doppelpflege); fehlende native Windows- und Screenreader-Abnahme.
- **Zusammenarbeit:** GitHub Main führt. Windows und macOS haben getrennte Arbeitskopien und Runtimes. OneDrive ist nur Sicherung und Übergabe, keine aktive Git-Arbeitskopie. Kein Push, PR, Merge, Tag, Release, Consumer-Pin-Wechsel oder Löschen ohne ausdrückliche Inhaberfreigabe.

### Vorheriger Zwischenstand (Variante B + R09 + R10, Stand vor dem Merge von PR #263)

## G6.2 Workspace- und Seitenleistenintegration – Variante B + R09 + R10 (18.12.2026)

Branch `codex/glide-14-g62-workspace-integration`, Ausgangsbasis Main `e7705836da4f6c498dc06f62cb2abb14f4f15f75` (Tree `338b12c8f09b9bfb5dffb3fe68cd0fb7e7354380`, PR #262 gemergt), PR #263 (inzwischen gemergt), R10-Ausgangsstand `5d131b5108bd59b3d8a3b2be77b492c7851845a4` (Tree `a74cc6ee7de1411017837890837450d03217f335`).
Korrekturabschluss der plattformübergreifenden Remote-CI-Befunde R10.1–R10.5 auf dem Variante-B-Stand:
- **Glide Shell 0.21.2 & Glide Bento 0.10.2 (`0` Python-Diff in Bento):** `WorkspaceHost` (`glide_shell/workspaces.py`, rückwärtskompatibel ab `0.6.2`) bindet nun `<Map>` auf `sidebar_canvas` (`_restore_nav_map`), da Tk's `CanvasEventProc` (`tkCanvas.c`) eingebettete Fenster bei `UnmapNotify` unmapped, jedoch keinen `MapNotify`-Handler besitzt. Ohne `<Map>`-Nachführung blieb `sidebar_nav` unter X11/Xvfb nach Aus- und Wiedereinblenden bei gleicher Breite unmapped (R10.1 `test_03b_r01:205`, R10.2 `test_03c_r06:298`).
- **Glide Adapter (`src/glide/sidebar_host.py`, M163) & produktive Integration (`src/glide/app.pyw`):**
  - **R10.4 (`test_aufraeumen330.py:197` auf Windows Push `154965810053`):** `ListApp._update_sidebar_list()` sichert vor dem Neuaufbau die Scrollposition (`yview()[0]`) der Seitenleistenbäume und den Sichtbarkeitszustand der zuletzt angezeigten Zeile (`_revealed_sidebar_row`) und reicht `preserve_offscreen` an `reveal_sidebar_row()` weiter, sodass ein zwischenzeitlicher Hintergrund-`reminder_tick()` (1000 ms nach Start) eine per `see()` angesteuerte andere Zeile nicht zurück in den Hintergrund scrollt; `sidebar_tree_row_budget()` begrenzt auf die sichtbare `sidebar_canvas`-Viewporthöhe.
  - Variante B (Entfernung von `ListApp.settings_button`, geschlossene D113-Ausnahme, R08-Dreifachumschalter, alle verbleibenden Einstellungszugänge, R09-Zweier-Tupel-Vertrag in `home_more_actions()`) bleibt vollständig erhalten.
- **Test-Fokussteuerung (R10.3 Linux `test_17:1469`, R10.5 Windows PR `test_16:1112`):** `test_16` setzt nach dem Start und `test_17` nach Kompaktmodus-Repositionierung (gegen Xvfb-`LeaveNotify`-Rückfall auf `PointerRoot` ohne Window Manager) explizit `focus_force()`, ohne produktives `focus_set()` oder Assertions abzuschwächen. Neuer Test `test_19_r10_sidebar_map_fokus_und_scrollvertrag` in `T407` (`23/23`) sowie neuer Shell-Test in `T393` (`test_shell_seitenleiste.py`).
- **Qualifizierung & Grenzen:** Lokale Aqua-9.1.0-/CPython-3.14.11-Vollprüfung (`pruefen.py --zugang-nativ --modus voll --vordergrund --timeout 900`: `158/158` OK, `0` Fehler, WA-42 `GlidePruefung/lauf-p5j0vdvc`, `T407` `23/23` in `19,022 s`, `app_sha256 = d2a744108aa80f9a8e56efdc04b0f0c455408b95e0ed72a72c90c4143c3b3aaa`; vorheriger Erstlauf `lauf-k7s3b7wp` extern durch macOS-Sperrzustand bei `test_bereiche3331.py:122` abgebrochen) und strenge CI-Grundstufe (`ci_grundstufe.py --lieferstand-streng`: `19/19` OK, WA-42 `GlidePruefung/lauf-n9xu02j9`) dokumentiert im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md); erneute Remote-CI-Qualifizierung auf Linux x64 (Xvfb) und Windows x64 steht bis zur ausdrücklichen Push-Freigabe aus.

System V1.138.4, Glide 1.3.1, Glide Shell 0.21.2, Glide Bento 0.10.2 (Mindest-Shell 0.19.1), Formate 27/2/2/2 unverändert.
Nächste Schritte (erledigt, historisch; aktuell siehe oben):
1. Nach ausdrücklicher Inhaberfreigabe Push des R10-Korrekturcommits auf `codex/glide-14-g62-workspace-integration` (PR #263 bleibt bis dahin offen; kein Merge vor grüner Remote-Vollmatrix) und Verifizierung der Linux-x64-/Windows-x64-/macOS-CI-Matrix.
2. Erneute persönliche Sichtabnahme des finalen G6.2-Kandidaten; danach G6.4 Produktidentität & G6.5 Lizenzdarstellung gemäß Entwicklungsplan (ohne eigenmächtige Änderung von App-Version oder Consumer-Pins).

Führende Nachweise: [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und [G6-Matrix](Glide_G6_Integrationsmatrix_und_Plan.md#g62-seitenleisten--und-workspace-integration-d113).

### Vorheriger Zwischenstand (Variante A, 17.12.2026)

## Aktueller D104-Integrationsstand (16.12.2026, historisch auf `main` integriert)

Branch `codex/d104-runtime-31411-integration`,
Commit `74e5bad16023462d87bf039781932b0890265ca3` (Tree `a2140123913dd558ed44c381c3b3ad86be4b687b`), Basis `main` `d34e193b`.
Native CPython-3.14.11-Qualifizierung, Signalregression, Runtime-Vertragstests,
Register-/Lieferabgleich, CI-Grundstufe und native Checkpoint-Nachprüfung bestanden.

System V1.135, Glide 1.3.1, Glide Shell 0.19.1,
Glide Bento 0.10.2. Formate 27/2/2/2 unverändert.
Commitgebundener lokaler Entwicklungscheckpoint `fca4b1ef8272e4600a3313c2050a4c318d7e9181c963d8464e291ed6b5c0d2b6` (nicht freigegebener Consumer-Pin) sowie lokale und OneDrive-Sicherung (`D104-Integration-74e5bad16023462d87bf039781932b0890265ca3`, lokal SHA-256 9/9 verifiziert, Cloud-Synchronisation technisch unbestätigt) liegen vor; lokale Dokumentations-, Skill- und Integritätskonsolidierung abgeschlossen.

Nächste Schritte:
1. Prüfung und Commit dieses lokalen Konsolidierungsstands auf `codex/d104-runtime-31411-integration`.
2. Vollständige native macOS-3.14.11-/Aqua-Qualifizierung und (nach Push-Freigabe) Remote-CI-Vollmatrix.
3. Sichtabnahme und Inhaberfreigabe vor jeder Consumer-Übernahme (STEPS / Chess & Chains).
4. Separater Paketierungs- und Lizenzauftrag für den offiziellen macOS-CI-Installer (CPython `3.14.5` → `3.14.11`).

Führende Nachweise und Grenzen:
[QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#lokale-konsolidierungs--und-integritätsprüfung-16122026) und [D104 Runtime-Integration](../01_Repository/Glide/docs/07_QA_BERICHT.md#d104-runtime-integration-16122026).
Weitere Reihenfolge: Entwicklungsplan M1–M7.
Ältere Einträge dokumentieren historische Zwischenstände.

## FW09/Ecosystem – lokaler D104-Kandidat (15.12.2026)

D104: Unterzeilentexte der gemeinsamen Kopfkarte verwenden die Kartenfarbe; synthetische Pinnwand-Tastaturereignisse setzen ein aktives Testfenster voraus. Produktivlogik der Pinnwand unverändert. Neue native Gegenproben und offizielle Vollqualifizierung offen.

Nächster Schritt: Lieferabgleich und Vollqualifizierung des neuen Kandidaten, danach gemeinsames Git-Tor und erst nach Freigabe Consumer-Übernahme. Die Rot-/Grün-Nachweise und offenen Gates stehen im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md).

Glide Shell 0.19.1, Glide Bento 0.10.2 (Mindest-Shell 0.19.1), System V1.134.2, Softwarekatalog 2026.12.15. App 1.3.1 und persistente Formate 27/2/2/2 bleiben unverändert. Statische Aktionsbeschriftungen ohne Auslassungspunkte; funktionale Kürzung und Benutzerdaten bleiben geschützt. Fensterwegtest mit expliziter Menüinventur und direkter Ordneranlage; Bento-Lifecycle-Korrektur lokal gezielt qualifiziert. Neu versionierter Gesamtstand noch nicht vollqualifiziert. Entwicklungsstand, kein freigegebener Pin. Git-Blob-Checkpoint, volle CI, Owner-Freigabe und getrennte Host-Übernahmen bleiben erforderlich. <!-- historisch -->

D104 CI-Nachlauf (15.12.2026), PR #261: Grundstufe auf `556e7e2b` ([Push-Lauf 49529134743](https://github.com/n05a-design/glide-to-do/actions/runs/49529134743)) scheiterte in T352 an der alten Satzzeichenregel. Dialog-Aktionskennungen bleiben unverändert und werden unabhängig geprüft; letzter statischer Galerie-Leertext DE/EN und Lieferkopie angepasst. Lokale Rot-Gegenprobe reproduziert, gezielte Grünprüfung 15/15. Framework-Paketbytes, Schnittstellen, Produkt- und Formatversionen unverändert; Korrektur im noch ungeprüften D104-Entwicklungsschnitt. Erneute GitHub-Vollmatrix, neuer commitgebundener Checkpoint und Inhaberfreigabe offen.

D104 CI-Nachlauf (15.12.2026), PR #261: Vollprüfung auf `5318c4df` ([Lauf 49530390926](https://github.com/n05a-design/glide-to-do/actions/runs/49530390926)) scheiterte auf Linux und Windows in T163 bei `Umbenennen not in folder_menu_labels`. Bereits vor D104 waren Inline-Umbenennen und der gemeinsame Bearbeiten-Dialog getrennte Wege; die frühere Negativprüfung auf „Umbenennen …“ durfte durch die Textbereinigung nicht zur Negativprüfung auf den existierenden Inline-Befehl werden. Der neue Test prüft Anzahl, Aktivierbarkeit und Dispatch für Ordner und Listen getrennt vom Bearbeiten-Dialog. Bestehende native Inline-Editor- und Dialogprüfungen bleiben erhalten. Nur Test und Dokumentation geändert; keine neue lokale native Prüfung, erneute GitHub-Vollmatrix, Checkpoint und Freigabe offen.

## FW09 – Feld- und Flächennorm, erster gemeinsamer Schnitt (14.12.2026)

Owner-Nachtrag: Standard-Einzeilenfelder verwenden eine gemeinsame Mindesthöhe 42 px (mit Schriftwachstum), 12 px Textinnenrand und Host-Feldkontur/Fokus. Kompakte Galerie (34 px) und bestehende Hauptwerkzeuge (38 px) bleiben gesonderte Dichtestufen. Formular-Entries/Spinboxes und reguläre Glide-Auswahlfelder nutzen den gemeinsamen Höhenvertrag; Suchfeld in Settings und Host-Editoren erhalten eine gepolsterte Rahmenfläche. Windows-Menüleiste nutzt die Kartenfarbe ihrer Kopfzeile statt der Fensterfarbe. Feste Settings-Aktionskarte nutzt den regulären Karteninnenrand; Scrollbereiche bleiben bei passendem Inhalt am Ursprung und scrollen nur bei echtem Überlauf. Bisherige Karten- und Galerieprüfungen bleiben wirksam. Statische appweite Aufrufstelleninventur liegt im lokalen Nachweis UI_CONTROL_INVENTORY.json/.csv. Nicht migrierte Sonder-/Altaufrufe und native Mehrzeilenfelder sind keine freigegebene Vollabnahme. Gezielte Regression, danach Sichtprüfung, Restmigration, D104-Versionspflege und Vollmatrix; keine Freigabe/Verbraucherpinnung.

## Visueller FW09-Nachtrag – Einstellungen (14.12.2026)

Owner-Sichtprüfung: Galerie-Filterhöhe und Zentrierung abgenommen; Einstellungen mit linker Suchbeschriftung, Kopf-/Kategorie-/Suchergebnis-/Aktionskarten, mehr Luft am Formularende und Host-Farbrollen nachgearbeitet. Kartenabstandstokens bleiben unverändert; die letzte Formularzeile erhält den vorhandenen kompakten Abstand. Auswahl nutzt die Host-Rollen selection/selection_text, Eingabefokus und Feldkontur nutzen Host-Rollen mit neutralem Fallback. Native Dialog-Chrome, Seitenleisten- und Host-Seitenvertrag bleiben erhalten. Die neue Geometrie, Theme-/Sprachwechsel, Einstellungs-Host und unveränderte Galerie wurden lokal geprüft; erneute Sichtabnahme, D104-Versionspflege, Vollmatrix, neuer Checkpoint und Übernahme bleiben offen.

## UI-Nachtrag – Suchachse und Galerie-Filterhöhe (14.12.2026)

Separater lokaler Kandidat auf `44888ef0b7a874e362b4c39d5bb05298f0bfbd4a`. Die Einstellungssuche folgt der linken Eingabeachse der ersten Bento-Karte über Navigationsbreite, Inhaltsabstand und Karteninnenabstand. Die kompakte Kategorieauswahl der Galerie verwendet dieselbe Schriftgröße wie das Suchfeld und teilt dessen Zeilenhöhe. Reguläre Auswahllisten bleiben unverändert. Rot-/Grün-Geometrieproben, Einstellungen, native Galerie, Lieferabgleich, Systemregister und WA-50 lokal bestanden. Der bisherige publizierte Commit und Checkpoint bleiben erhalten. Neue Framework-Bytes: Versionsentscheidung, erneuter Commit-Export, CI und Sichtabnahme vor Übernahme. Keine Änderung am App-/Datenformat, keine Freigabe und kein Consumer-Pin-Wechsel.

## FW09 – lokal qualifizierter Quellkandidat (14.12.2026)

FW09: 83 echte Komponenten; Vorschau 360/640/960/360 px mit Raster 1/2/3/1 und Portfolio 1/2/2/1, stabile Layoutlaeufe nach Rueckwechsel; Hell/Dunkel, Suche, Kategorie, Eingaben und Datenintegritaet bestanden. Fix: verbindliche Canvas-Vorführbreite bei dynamischer Höhe; keine Änderung an der allgemeinen BentoGrid-/PortfolioView-API. Lieferabgleich 168 Code-Dateien/169 Ressourcen; Standprüfung 167 Dokumente; Galerie-Unit 5/5, Bento 22/22, Produktseiten 6/6, Systemregister 15/15. Checkpoint-Integrationstest 8bc20683c4d6b40a (73 Dateien), kein freigegebener Commit-Pin. Native Galerie unter Windows lokal bestanden; offizieller Checkpoint-Integrationstest bestanden. Plattform-Vollmatrix, reproduzierbarer Commit-Export, Sichtabnahme, Paketnachweis und Freigabe offen.

Historischer Auftrag: Quellcommit und erster Git-Blob-Export erfolgt; Vollmatrix rot. PR #260: CI 1073 auf `2d922120` scheiterte an WA-50/T322 (31 zusätzliche App-/ListApp-Zeilen, eine zusätzliche Methode über 50 Zeilen). Tk-freie Galeriemetadaten, Auswahloptionen und Stapelreihenfolge aus ListApp nach `component_gallery.py` ausgelagert; Canvas-Vorführbreite und Framework-API unverändert. Lokale Rot-/Grün-Gegenprobe, Galerie-Unit und native Windows-Galerie, Lieferabgleich, Stand- und Systemprüfung bestanden. Vollständige Grundstufe/Vollmatrix des neuen Stands, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe offen. Historischer Git-Blob-Checkpoint `b973ec1b3f446fdf0d357443f31b5d0a2714e046e96a3d2281ccad1646bc2255` aus `2d922120` war reproduzierbar, ist aber kein Freigabepin; nach neuem Quellcommit erneut erzeugen. FW09 WA-50-Nachlauf (14.12.2026): Die erste lokale Grundstufe nach der Auslagerung erreichte 1733 Fachlogik-Unit-Tests und scheiterte an zwei veralteten Sollwerttests in `test_shell_konformitaet.Versionen`. Die drei expliziten Paketwerte auf Shell 0.19.0, Bento 0.10.0 und Shell-Mindestversion 0.19.0 nachgezogen; die alten und neuen Assertions lokal als Rot-/Grün-Gegenprobe geprüft. Versionsnummern, Framework-Bytes, WA-50-Grenzen, Nutzerdaten und Produktfunktionen unverändert. Vollständige Grundstufe des neuen Kandidaten, Remote-Vollmatrix, neuer Commit-Checkpoint, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe bleiben getrennte Gates. Nachweis 14.12.2026: Die vollständige lokale CI-Grundstufe unter Windows/Python 3.14.7 bestand mit Exitcode 0 einschließlich Werkzeugtests, Fachlogik mit und ohne Systemzeitzonen, statischer Analysen, Tk-Startprobe und strengem bytegleichem Lieferstand. Die zwei Python-3.11-Importproben waren im separaten Konformitätslauf mangels Interpreter übersprungen; die Remote-Vollmatrix, Referenz-Mac-Vollprüfung, neuer Git-Blob-Checkpoint, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe bleiben offen. Nächster Auftrag: Korrekturcommit sichern und nach Freigabe auf PR #260 pushen; Remote-Vollmatrix und neuen Checkpoint prüfen. App 1.3.1, Shell 0.19.0, Bento 0.10.0, System V1.134. Keine Consumer-Pin-Änderung, kein Merge/Release. OneDrive-Cloud-Nachweis offen.

## FW01–FW07 – übertragbarer Quellcode-Kandidat (14.12.2026)

Branch `feature/fw01-fw07-unified-surfaces` enthält die tatsächlichen Shell-/Bento-Änderungen, Galerieintegration, Designverträge und den ergänzten API-Test. Recovery-Commit `f9b766aa2e4418f294458b5c9ba74645bc3cbb82` bleibt als unabhängige Sicherung bestehen. Kein freigegebener Framework-Pin.

Lokaler Nachweis: FW01–FW06-Komponentenprüfungen erfolgreich, acht Upstream-Suiten bestanden, API-Vertrag 13/13, Galerie-Unit 5/5. Native Galerie offen (`narrow=1, wide=1`); Vergleichsdiagnose Original/Kandidat jeweils Prozesscode `3489660927` ohne verwertbare Geometriemessung. Ursache noch nicht geklärt. Historische Referenz `7dcd8dc04366f88943fa17827882cef4d81421b8` wird für die offizielle Checkpoint-Prüfung benötigt.

D104: Entwicklungskandidat Shell 0.19.1, Bento 0.10.2, System V1.134.2; Bento benötigt Shell 0.19.1. Noch kein qualifizierter oder freigegebener Pin; vollständige Versions-/Register-/Manifestpflege, reproduzierbarer offizieller Checkpoint, native Vollmatrix/CI, Sichtabnahme und Freigabe offen. Kein Merge oder Release vor Abschluss dieser Gates. Kein neuer STEPS-/Chess-Pin, keine OneDrive-Cloud-Verifizierung.

Historischer Auftrag FW07: Galeriefehler reproduzieren und korrigieren; durch FW09 lokal erfüllt. Weitere Konsolidierung und Freigaben siehe aktuellen Abschnitt. KI-unterstützte Umsetzung, menschliche Freigaben bleiben erforderlich.

Stand 18.12.2026 · Glide 1.3.1 · Glide-System V1.139.0 · Glide Shell 0.21.2 · Glide Bento 0.10.2 · Entscheidungen D01–D116 · Formate 27/2/2/2 <!-- historisch -->

Am 13.12.2026 auf den aktuellen Einstieg gekürzt. Die vollständigen Vorfassungen bleiben unter den historischen Nachweisen verlinkt.

## 1. Tatsächlicher Stand

- **Historischer G6.3-Merge:** [PR #250](https://github.com/n05a-design/glide-to-do/pull/250) ist auf `a5f6a769da63e1af63e2c3eeead26c17c7588897` integriert. System V1.133.0. [Vollmatrix](https://github.com/n05a-design/glide-to-do/actions/runs/49083337583), [macOS-Paket](https://github.com/n05a-design/glide-to-do/actions/runs/49083337581), [Dokumentation](https://github.com/n05a-design/glide-to-do/actions/runs/49083337651) und [CodeQL](https://github.com/n05a-design/glide-to-do/actions/runs/49083337053) bestanden.
- **Dokumentationsstand:** [PR #251](https://github.com/n05a-design/glide-to-do/pull/251) enthält D115, D116, M2-Readiness und das Symbol-/Layoutaudit. Integriert auf qualifiziertem Main `6b886eb15390fe680c515bb17378e2c2f7cda0dd`. Die [Main-Vollmatrix](https://github.com/n05a-design/glide-to-do/actions/runs/49113222956) ist grün. Der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#m2-readiness-und-d115-13122026) führt die Befunde und Prüfgrenzen. Der letzte veröffentlichte Prerelease ist [v1.2.1](https://github.com/n05a-design/glide-to-do/releases/tag/v1.2.1).
- **Qualifizierter Quellstand und freigegebener M2-Pin:** PR #252 auf `448515ff31ece5361c863aa0130e9a8097bdf7b1`.
  Der [Format-2-Checkpoint](../01_Repository/Glide/docs/07_QA_BERICHT.md#m2-checkpoint-nach-auftrag-02) `d10a92005e2e2c50…` ist technisch qualifiziert.
  Der Inhaber hat den Pin am 13.12.2026 freigegeben. Der Dokumentationsschnitt läuft über [PR #253](https://github.com/n05a-design/glide-to-do/pull/253). E07A und E07B brauchen eigene Host-Freigaben.
  Native Bedienabnahme, [Windows A10](Glide_Manuelle_Pruefung.md#a10--windows-paket-131-auf-monitoren-mit-verschiedener-skalierung), persönliche Abnahme und unabhängiger Cloud-Abruf stehen separat aus.


- **Buildpflege (14.12.2026):** Dependabot #256 auf isoliertem
  Reparaturbranch korrigiert. Originalpakete und Lizenzhashes
  verifiziert, lokale Regression bestanden. Native CI und
  Integration ausstehend. [QA-Nachweis](../01_Repository/Glide/docs/07_QA_BERICHT.md#dependabot-buildpflege-14122026).
  Keine Aenderung der Framework-Checkpoint-Freigaben.

## 2. Zuständige Dokumente und Autoritätsmatrix

| Bedarf | Einstieg |
|---|---|
| Arbeitsregeln und Projektgrenzen | [AGENTS.md](../AGENTS.md) |
| Aufgaben, Prioritäten und Versionen | [Entwicklungsplan](Glide_Entwicklungsplan.md) |
| Architektur und aktuelle Module | [Architektur](../01_Repository/Glide/docs/02_ARCHITECTURE.md) und [Glide-System](../01_Repository/Glide/src/glide/README.md) |
| Entscheidungen und Gestaltung | [Arbeitsrichtung](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md) und [Designrichtlinien](../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) |
| Qualitätsnachweise und manuelle Abnahme | [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und [Prüfliste](Glide_Manuelle_Pruefung.md) |
| Dokumentationspflege | [Pflegematrix](../01_Repository/Glide/docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) |
| Historische lokale Arbeit und Wiederherstellung | [Branch-Konsolidierung](Glide_Branch_Konsolidierung.md), [Owner-Originale](Archiv_Owner_Referenzmaterial/README.md) und OneDrive-Archiv mit `WIEDERHERSTELLUNG.md` |

**Oeffentliche Dokumentationspflege (14.12.2026):**
Projekt-READMEs und Lieferreferenzen auf den kanonischen
Quellstand synchronisiert. Die automatische Versionspruefung
kontrolliert nun auch die oeffentlichen Standzeilen.
Die visuelle Modernisierung des GitHub-Auftritts bleibt
ein separater Folgeauftrag.

## 3. Nächste Arbeit und Handlungsanweisungen

Historisch: Die E07B-Aqua-Korrektur wurde über PR #254 bereits auf `main` integriert; maßgeblich ist inzwischen der aktuelle D104-Kandidat (Shell 0.19.1, Bento 0.10.2, System V1.135). Der bisherige M2-Pin (`d10a92005e2e2c50…`) bleibt bis zur neuen Vollqualifizierung und Inhaberfreigabe des D104-Checkpoints `fca4b1ef8272e460` unverändert.

Der [Entwicklungsplan](Glide_Entwicklungsplan.md#unified-foundation--daily-driver) führt die Reihenfolge. Die [G6-Matrix](Glide_G6_Integrationsmatrix_und_Plan.md#7-implementierungsplan-g61-bis-g66) führt den Restumfang. Der Dokumentationsrest aus `b733f501` ist in diesem Schnitt selektiv auf die qualifizierte Main-Basis übertragen. Der nächste M2-Pin braucht eine separate Freigabe. [D115](../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md#d115--typografie-textachsen-und-semantische-abstände) führt den Vertrag. D116 bleibt ein [separater Folgeauftrag](Glide_Entwicklungsplan.md#sym-01--standardsymbole-nach-d116). Die M3-Messvorbereitung aus Auftrag 04 liegt im OneDrive-Archiv unter `m3-vorbereitung-2026-12-13`. Die produktive Umsetzung folgt nach M2-Gate und den jeweiligen Freigaben. P08 bleibt blockiert, PDF-Fail-close aktiv und M15 deaktiviert.

## Historische Arbeits- und Prüfnachweise

Die [jüngere ungekürzte Übergabe](https://github.com/n05a-design/glide-to-do/blob/7032e159895afd6126e38c7abde39f0085ae0208/00_Arbeitsvorbereitung/Glide_Uebergabe.md) enthält die Sitzungs- und Prüfgeschichte einschließlich #234, #236 und des D115/D116-Nachlaufs. Die [frühere Git-Fassung](https://github.com/n05a-design/glide-to-do/blob/181a3df891dc60f09a48497b8480a56610a05777/00_Arbeitsvorbereitung/Glide_Uebergabe.md) bewahrt die ursprünglichen Belege und Entscheidungen, darunter [D32](https://github.com/n05a-design/glide-to-do/blob/181a3df891dc60f09a48497b8480a56610a05777/00_Arbeitsvorbereitung/Glide_Uebergabe.md#owner-entscheidung-d32-bei-hoher-tk-skalierung), [Merge-Tor](https://github.com/n05a-design/glide-to-do/blob/181a3df891dc60f09a48497b8480a56610a05777/00_Arbeitsvorbereitung/Glide_Uebergabe.md#repository-schutz-und-merge-tor-befund-05122026) und [WA-41](https://github.com/n05a-design/glide-to-do/blob/181a3df891dc60f09a48497b8480a56610a05777/00_Arbeitsvorbereitung/Glide_Uebergabe.md#0-sofortübergabe-wa-41--zuerst-lesen). Der [lokale Ablageabgleich](Glide_Branch_Konsolidierung.md#lokaler-ablageabgleich-13122026) führt die Herkunft und den Bestandsschutz.
