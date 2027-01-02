# Änderungsverlauf

## 1.4.6 – 01.01.2027

Noch nicht veröffentlicht, persönliche Abnahme ausstehend. System V1.141.57, Shell 0.27.3, Bento 0.16.2, Skill 1.6, Formate 27/2/2/2. Enthält aus M6 die Prompt-Vorlagen, den Schutz nicht lesbarer Dateien und die Sicherung fremder Änderungen. M6 ist damit nicht abgeschlossen.

- Ändert ein anderes Gerät oder Programm den Bestand, Einstellungen oder Vorlagen, während Glide offen ist, sichert Glide diesen Stand vor dem Speichern und meldet den Ablageort. Gelingt die Sicherung nicht, wird nicht überschrieben (M6.5). Beide Stände werden nicht zusammengeführt.
- Automatische Sicherungen erscheinen erst vollständig im Sicherungsordner. Ein Abbruch oder volles Laufwerk hinterlässt keine halbe Sicherung mehr (M6.8).
- Komponenten-Galerie, Prompt- und Dokumentenbibliothek sowie weitere Dialoge geben ihren Speicher beim Schließen wieder frei (T435).
- Sind Einstellungen, Vorlagen oder der Bestand beim Start kurz gesperrt, wartet Glide bis zu 1,5 Sekunden. Bleibt eine Datei unlesbar, überschreibt diese Sitzung sie nicht. Bisher lud Glide Vorgaben und ersetzte die Datei beim nächsten Speichern (M6.4).
- Beschädigte Einstellungen und Vorlagen sichert Glide zuerst als unveränderte Kopie im Sicherungsordner und meldet das. Ohne Kopie wird nicht überschrieben.
- Die Kopfzeile geht über die ganze Fensterbreite, Seitenleiste und Inhalt beginnen darunter auf einer Linie. Der Schalter für die Seitenleiste steht ganz rechts neben Suche und Aktionen. Die schmale Seitenleiste ist 56 statt 64 Pixel breit. Im Überlaufmenü des Kopfes stehen die Einstellungen nicht mehr, sie öffnen sich über die Fußzeile der Seitenleiste, das Menü und das Tastenkürzel (V1.141.57).
- Die Seitenliste ist kompakter: 28 statt 34 Pixel je Zeile bei normaler Schrift. Zeile und Stern wachsen mit der Schriftgröße mit.
- Die Einstellungen geben ihren Speicher beim Schließen wieder frei. In 1.4.5 blieben nach 120-mal Öffnen und Schließen unter Windows rund 8 MiB belegt.
- Lange Auswahloptionen in den Einstellungen brechen in schmalen Fenstern um. Die Karten behalten beim Kategorienwechsel auch mit Scrollleiste ihre Breite.
- „Als Vorlage speichern“ in der Prompt-Bibliothek sichert die Vorlage auch dann sofort, wenn der Vorlagenbestand gerade bearbeitet wird. Offene Änderungen daran bleiben offen. Beim Wiederherstellen einer vollständigen Sicherung bleiben die Felder der Prompt-Vorlagen erhalten.
- **Technisch:** `ScrollRouter` gibt geschlossene Fenster auch unter Tk 8.6 frei (Shell `0.27.2`, V1.141.55), `SearchField` löst beim Schließen seinen Schreib-Trace (Shell `0.27.3`). Lange Optionsbeschriftungen berücksichtigen die gemessene Außenbreite (Bento `0.16.2`, V1.141.53), die Scrollbar-Spur ist symmetrisch reserviert (Bento `0.16.1`, V1.141.51).
- **Multi-Source-Abgleich Mac (`73abebf5`) & G4-Lifecycle (`V1.141.50`, Shell `0.27.1`, Bento `0.16.0`, QA `1.2.0`):** Übernimmt P1 (tatsächlich gemalte Kartenkonturen `measure_surface` / `assert_surface_matches_widget`, `RoundedContainer`-`w-1-pad`-Angleichung, 18 QA-Fehlerklassen / 21 Exporte), P2 (`SettingsView._trailing_margin`), CC48b (`BentoGridSpec.max_columns`), `app_host.install_close` Aqua-Quit-Cleanup und schließt den produktiven `SettingsDialog`-G4-Trace-Leak (4 fehlende Deregistrierungen in `settings_dialog.py`; 60/60 Zyklen mit `0` gehaltenen Views/Traces). Historische Checkpoints (`93bd1124`, `e9508757`, `05af1e82`, `d5694c40`) bleiben reproduzierbar.
- **D125 Konsolidierter Framework- und Consumer-QA-Stand (`V1.141.49`, Branch `feat/d125-consumer-consolidation`):** Führt D125 (`DESIGN_CONTRACT_VERSION = 2`, 55 Rollen, `row.compact`-Seitenliste `28 px`, statische Konformität `T432`) mit den Consumer-Erweiterungen zusammen: Shell `0.27.0` (`widget_focus_inset`, `right_inset`/`extra_inset` in `margin_scrollbar_geometry` und `ThemedAutoScrollbar.place_in_margin`), Bento `0.15.0` (`SettingsView` G1/G4/G5 inkl. `_RadioFlowFrame` und Trace-Freigabe), gemeinsames portables Prüforakel `scripts/qa/glide_layout_qa.py` (`QA_CONTRACT_VERSION = "1.1.0"`, 16 Fehlerklassen) und revisionsgebundene Abwärtskompatibilität in `framework_checkpoint.py`.
- **D125 Globales dimensionales Designsystem & kompakte Seitenliste (`V1.141.48`, separater Branch `feat/dimensional-design-system`):** `glide_shell.design_contract` auf `DESIGN_CONTRACT_VERSION = 2` (55 semantische Rollen + `row_height()`), Shell `0.26.0`, Bento `0.14.0`; `PAGES_VIEW` nutzt `row.compact` (`28 px` statt `34 px` bei Standardschrift, `-17,6 %`) mit synchronem Stern-Button (`28 × 28 px`) und automatischem Schrift-/DPI-Wachstum ohne Veränderung der übrigen Ansichten. Statische Konformität (`T431`) und 12 Negativregressionen (`T432`) ergänzt.

## 1.4.5 – 27.12.2026

Am 01.01.2027 als unsignierte Vorabversion [v1.4.5](https://github.com/n05a-design/glide-to-do/releases/tag/v1.4.5) veröffentlicht (Commit `a3cb1fee`), persönliche Abnahme ausstehend. Der veröffentlichte Stand enthält M4, M5 und die Designkorrektur (V1.141.47, Shell 0.25.0, Bento 0.13.0, Skill 1.6, Formate 27/2/2/2).

- Einstellungen behalten ihre Kartenbreite beim Kategorienwechsel. Die Scrollleiste nutzt den Rand. Leere Aktions- und Kopfzeilen belegen keine Resthöhe.
- Speichern und Abhaken großer Aufgabenlisten wurden beschleunigt. Die persönliche Mac-Referenzmessung steht aus.

- **Ecosystem-Konvergenz auf Format-2-Checkpoint `93c5cccf56c69cf0`:** PR #322 (`e0ab6d03`, atomarer Rollback in `shell_uebernehmen.py`) und PR #324 (`e69b1eff`, Dokumentations- und Checkpoint-Archivierung, Blob `0a1c71215be248d27024b180f40720ab6165bcbf`) sind in `main` integriert. STEPS (`85263c8d`, PR #346) und Chess & Chains (`5f278e33`, PR #110) nutzen auf `main` exakt denselben Checkpoint.
- **Präzisierung Foundation-Nachweis (`e0ab6d03` ↔ `ebc64887`):** Zwischen Checkpoint-Quelle `e0ab6d03` und `ebc64887` (`1.4.5`) wurden **13 inventarisierte Markdown-Standzeilen** in `glide_shell`/`glide_bento` für `standpruefung.py` fortgeschrieben; **Framework-Laufzeitcode, Ressourcen und Übernahmewerkzeuge (`shell_uebernehmen.py`, `framework_checkpoint.py`) blieben unverändert (0 Byte Diff)**. Eine erneute Consumer-Migration wird durch den App-Versionswechsel auf `1.4.5` nicht ausgelöst.
- **M4-Folgestand (`V1.141.45`, PR #326 `6eea13b3` grün):** Alle 13 Daily-Driver-Workflows (`M4.1–M4.13`, `T424–T428`) lokal über echte Produktpfade inkl. Neustart verifiziert; `project_dashboard.py` normalisiert jetzt Glides Ganzzahl-Wichtigkeit (`0–3`) über `_importance_key()` für Statistik und `next_action`-Priorisierung (`T380`). Jahreswechsel-Regression in `test_hauptansichten143.py` (`28.12.2026–03.01.2027`) behoben; Vollmatrix `52204212165` inkl. Linux, Windows, macOS-Paket, Windows-Paket und Merge-Tor grün.
- **M5 Performance & Stabilität (`V1.141.46`, Windows-qualifiziert):** Speicherweg (`write_json_atomic`, einläufiges `count_today_view`, In-Place-Seitenleistenaktualisierung, `save_comparison.py`) und Rendering (`refresh_template_page`-Layoutwächter, `folder_path_titles`-Memoisierung, `RoundedContainer._draw`-Signatur unter vollem Erhalt der Lifecycle-Verträge) optimiert; gepaarte Windows-Messung bei 5.000 Aufgaben: `save_items` `-25,6 %`, `history_snapshot` `-47,1 %`, `abhaken_item_change` `-26,6 %` (lokal `83,58 ms`), 50-Zyklen-Langzeitprobe ohne Widget-/Timer-Leck (`325` Widgets, `6–7` Timer). Pinnwand-Zeichenlauf mit gemeinsamem Schriftcache (`PinboardView._board_font`, Karten ca. 55 % schneller). Lokale Windows-Vollprüfung bestanden (164 Schritte, 0 Fehler). Verbindliche Mac-Referenzmessung bleibt offen.
- **Offene Host-Nachläufe (technische Integration ≠ abschließende Qualifizierung):** STEPS-`main`-Lauf `52160650516` hat zwei abgebrochene macOS-Jobs (`Curation skill`, `Python wheel artifact`); Chess-&-Chains-`main`-Lauf `52161970697` hat drei abgebrochene macOS-Jobs sowie einen realen Fehler in `test_settings_keeps_action_focus_across_rebuild` unter macOS/Python 3.11 (`target=save_button, language=False`, Koordination mit PR #109).

## 1.4.4 – 27.12.2026

Nicht einzeln veröffentlicht, in der Vorabversion 1.4.5 enthalten. Bündelt M3.4.4 (1.4.3) und M3.4.5 (1.4.4) als geschlossenen Unified-Foundation-Kandidaten (System V1.141.42, Shell 0.24.1, Bento 0.12.0, Formate 27/2/2/2). Persönliche Sichtabnahmen R13–R16 bleiben offen.

- Interne Hilfsfunktionen übernehmen nur die benötigten Werte. Die Lieferprüfung verlangt die Python-Fassung zur aktuellen Version und prüft auf unveränderte Python-Dateien einschließlich Bytecode.
- Bento-Projektion (M3.4.5, System V1.141.42): `ui_design.bento_token_values` liest zuerst `glide_bento.design_projection.contract_values()` ein und wendet Host-Grenzen sowie `layout`-Überschreibungen zuletzt an (kein redundanter Laufzeitschalter; Shell bleibt unabhängig von Bento).

## 1.4.3 – 27.12.2026 (in 1.4.4 gebündelt)

In 1.4.4 gebündelt (M3.4.4). Persönliche Sichtabnahmen R13–R16 bleiben offen.

- Shell 0.24.1 zeigt die fokussierte Zeile der Standardnavigation vollständig. Glide verwendet eine eigene Navigation.
- Notizen, Seiten, Zeichnungen sowie „Listen und Ordner“ haben ein Suchfeld in der Kopfkachel. Es filtert beim Tippen, Enter sucht überall.
- Übersichten zeigen Objektnamen ganz, solange die Zeile Platz bietet. Bisher endeten sie nach 24 Zeichen.
- „Verspätet“ und der Eingang in „Heute“ nennen zuerst die Aufgabe, danach den Ort.
- Kalendertitel und Schaltflächen stehen in einer Karte wie im Wochenrückblick, Tagestexte kleben nicht mehr am Rand.
- Überschriften, Hinweise und Leerzeilen der Ansichten beginnen auf einer Linie.
- Notizbuch: Das Suchfeld bleibt lesbar. Reicht der Platz nicht, zeigt der Zeitraum nur sein Symbol.
- In niedrigen Fenstern bleiben die Aktionen von Kalender, Wochenrückblick, Vorlagen sowie „Listen und Ordner“ erreichbar; weitere stehen unter „Mehr“. „Heute einplanen“ und „Fristen neu setzen“ rücken bei wenig Breite unter den Hinweis (HQA-024).
- Die globale Suche endet am Fensterrand und kürzt lange Pfade vorne statt hinten.

## 1.4.2 – 25.12.2026

Nicht einzeln veröffentlicht, in der Vorabversion 1.4.5 enthalten.

- „Sicherungen vergleichen“ und „Daten und Sicherheit“ bleiben auf kleinen Bildschirmen mit großer Schrift vollständig lesbar (M3.4.2).
- Das Hauptfenster passt auf kleine Bildschirme, etwa bei Full HD mit 150 % Skalierung. Vorher lag die Fußzeile unter der Taskleiste (HQA-024).
- Die Einstellungen öffnen sich nach dem Verschieben des Hauptfensters wieder über ihm; eigene Größe und Lage bleiben erhalten (HQA-023).
- CSV-Import und Belegzeiten kürzen auch bei großer Skalierung keinen Text mehr (M3.4.2).
- Dialoge berücksichtigen am Mac das Dock (HQA-025, nativ noch zu prüfen).
- „Startseite einrichten“: Knopf „Auf Standard setzen“ statt gekürztem Text (HQA-026).
- Punktdetails, Vorlagen, eigene Aufträge, Projektübersicht, Pinnwandauswahl und Benachrichtigungen halten ihre Schaltflächen auch auf kleinen Bildschirmen und bei großer Schrift erreichbar; der Inhalt scrollt und folgt der Tabulatortaste (M3.4.2b).
- Eine auf einem großen Bildschirm gemerkte Fenstergröße passt sich beim Start an einen kleineren an, ebenso der Kompaktmodus (HQA-024).
- Tabellen in Dialogen schneiden bei großer Schrift keine Zeilen mehr ab.
- Jedes Eingabefeld in Dialogen zeigt am Rahmen, dass es den Fokus hat, und markiert Text in der Auswahlfarbe des Designs (M3.4.3).
- Zeichenfarbe und die übrigen Zeichendialoge halten ihre Schaltflächen auf kleinen Bildschirmen sichtbar. Die Zeichenfarbe zeigt wieder das Feld mit der gewählten Farbe, das Pixelsymbol alle Werkzeuge.
- Projektübersicht: Tabelle, Diagramme und Titel bleiben bei großer Schrift lesbar. In den Einstellungen rücken Schaltflächen bei wenig Breite in eine weitere Zeile.
- Ein Fenster in tiefer Lage öffnet auf einem kleineren Bildschirm oberhalb der Taskleiste (HQA-024).
- Punktdetails und Projektübersicht frieren am Mac bei sehr großer Schrift nicht mehr ein. Der Fehler bestand nur im Entwicklungsstand (HQA-027).
- Ein an den Bildschirm angepasstes Hauptfenster ragt auch seitlich nicht hinaus (HQA-024).
- Eine neu gewählte Lage oder Größe der Einstellungen bleibt auch nach einer früheren Wahl erhalten, auch wenn sie kleiner ist als der Platzbedarf des Inhalts (HQA-023).
- Eingabefehler stehen direkt unter dem betroffenen Feld, in den Punktdetails, der Schnellerfassung und allen Dialogen mit Feldprüfung. Meldungen ohne Feldbezug, etwa Speicherfehler, bleiben an ihrer bisherigen Stelle (HQA-028).
- Verhindert eine ungültige Eingabe den Wechsel zu einem anderen Punkt, nennt die Meldung am Feld den Grund und kommt ins Bild (HQA-028).
- Ein mehrzeiliger Punkt ist über alle Zeilen als ausgewählt zu erkennen; ein Klick auf eine Folgezeile wählt den Punkt. Alle Zeilen und die Griffspalte links haben dieselben Farben (HQA-029).
- Der Griffknopf einer ausgewählten Zeile bleibt auch nach dem Speichern der Einstellungen in der Auswahlfarbe (HQA-029).
- Gesperrte Eingabe- und Auswahlfelder bleiben auch bei dunklem macOS und hellem Design lesbar (HQA-030).
- Aus einer geöffneten Zeichnung wechselt ein Klick in der Seitenleiste wieder zu Listen, Galerien und Ordnern (HQA-031).
- Listen und Zeichnungen nutzen nach dem Rückweg aus Startseite, Vorlagen oder Pinnwand wieder die ganze Fläche. Bisher blieb der Platz geschlossener Details rechts leer, nach einer Nebenansicht auch die untere Hälfte (HQA-032).
- Eine Fehlermeldung am Ende einer Maske ist bei jeder Fenster- und Schriftgröße ganz zu sehen, ebenso die mit den Pfeiltasten gewählte Zeile eines langen Auswahlfelds (HQA-028).
- Lange Auswahlfelder wie „Wiederholung“ zeigen den geltenden Eintrag sofort beim Aufklappen (HQA-028).
- Der Grund, warum Glide nicht zum anderen Punkt wechselt, bleibt unter Windows an der Meldung stehen (HQA-028).
- In mehrzeiligen Feldern bleibt markierter Text auch ohne Fokus lesbar (HQA-030).
- Der Wechsel aus einem Glasdesign in ein anderes Design bricht nicht mehr ab. Der Fehler bestand nur im Entwicklungsstand (HQA-033).
- „Weitere Projekte“ nennt Glide 1.4.1 als veröffentlichte Fassung.
- Technisch: Glide Shell 0.24.0 und Glide Bento 0.12.0, Formate 27/2/2/2 unverändert.
- **Ablage und CI (D124):** Alte Marketingbilder (`glide-1.0-*`, früheres `github-social-preview.png`) nach `assets/marketing/Archiv/1.0/`, überholte D62-Logos nach `20_Grafik_Master/01_Logo/Archiv/Logo_D62_2026-11-05/` und zwei historische UX-01-Bilder nach `00_Arbeitsvorbereitung/Archiv_Owner_Referenzmaterial/Nachweise_2026-11-27/` verschoben. `ablagegroesse.py` und `projektseite_aufnahmen.py` erzwingen die Trennung dauerhaft.
- „Neuerungen“ nennt die Änderungen von 1.4.2 auf Deutsch und Englisch.

Technischer Stand: App 1.4.2, Glide-System V1.141.42, Glide Shell 0.24.1, Glide Bento 0.12.0, Formate 27/2/2/2 ohne Änderung gegenüber 1.4.1.

## 1.4.1 – 25.12.2026

Vorabversion, unsigniert. Sie enthält auch die Entwicklungsstände 1.3.0, 1.3.1 und 1.4.0, die nicht veröffentlicht wurden.

- Kopfkachel, Karten, Schaltflächen und Dialoge folgen einem gemeinsamen Gestaltungssystem. Die Kopfkachel bündelt Titel, Ansichten, Suche und Werkzeuge und bleibt in kleinen Fenstern bedienbar.
- Listen und Ordner ohne eigenes Pixelsymbol zeigen in der Seitenleiste und unter „Angeheftet“ ein Standardsymbol ihrer Art.
- Seitenleiste: „Mehr anzeigen“ blendet Labels, Vorlagen und Papierkorb ein; „Einstellungen“ sitzt fest am unteren Rand.
- Aufgabeninspektor: einheitliche Feldmaße, klarere Abschnitte und bei ausreichender Breite zwei Spalten.
- Archivierte Listen und Ordner lassen sich direkt in ihrer Kachel mit „Aus Archiv zurückholen“ wiederherstellen.
- Datei › Neu anlegen › Aus Vorlage öffnet die Vorlagenauswahl direkt aus dem Hauptmenü.
- Formulardialoge behalten ihre Schaltflächen auch bei wenig Platz sichtbar, scrollen den Inhalt und brechen lange Titel um.
- Behoben (macOS): Symbole erscheinen beim ersten Start zuverlässig, und gleichzeitige Aufrufe der Einstellungen öffnen nur einen Dialog.
- Der Agenten-Skill 1.6 ist mit Glide 1.4.1 abgeglichen.
- Die PDF-Bibliothek pypdf 7.4.2 enthält Sicherheitskorrekturen.
- Schnellerfassung und andere Dialoge öffnen mit dem Cursor im ersten Eingabefeld. Vorher ging sofort getippter Text verloren.
- Druck, Kalenderexport, KI-Import, App-Sicherung, „Daten und Sicherheit“ und die Verwaltungsdialoge halten ihre Schaltflächen auch in kleinen Fenstern und bei großer Skalierung erreichbar.
- Dialoge bleiben auf kleinen Bildschirmen vollständig sichtbar, etwa bei Full HD mit 150 oder 200 % Skalierung. Vorher konnten Schaltflächen unter der Taskleiste liegen.
- Sicherungsübersicht: Das Suchfeld ist wieder sichtbar, die Tabellenzeilen sind nicht mehr abgeschnitten.
- Kompaktmodus: Der Knopf „More“ ist in der englischen Oberfläche wieder sichtbar, lange Aufgabentitel enden mit „…“.
- Die Überschrift des Stundenrasters erscheint in der englischen Oberfläche auf Englisch.
- „KI-Skill exportieren“ findet den Skill jetzt auch im fertigen Paket.
- Verkleinerte Fotos erscheinen unter Windows und Linux nicht mehr als grobes Mosaik.
- Die Einträge der Seitenleiste beginnen an derselben Textkante.

Technischer Stand: App 1.4.1, Glide-System V1.141.21, Glide Shell 0.23.2, Glide Bento 0.11.0, Formate 27/2/2/2 ohne Änderung gegenüber 1.2.1.

## HQA-017 Gemeinsame Textkante in der Seitenleiste (24.12.2026)

Startseite, Heute, „Mehr anzeigen“, „Angeheftet“, Seiten, Listen, Notizen, Zeichnungen und Einstellungen beginnen an derselben Textkante. Bisher lagen bis zu 5 px dazwischen. Eingeklappte Ansichten und angeheftete Einträge folgen derselben Kante.

- **D124-Nachlauf:** Die Bildfreigabe bleibt bei einem Versionswechsel erhalten. Aufnahmewerkzeuge prüfen Ziel und Namen vor dem Start. Entwicklungs-PRs prüfen den Merge-Stand mit der Grundstufe.

## Dokumentation: Projektseiten zu 1.4.1 (24.12.2026)

Kein Produktcode, keine Versionsänderung. Projektseiten auf Deutsch und Englisch, Installationsanleitung, Handbucheinstiege und technische README beschreiben Glide 1.4.1, das nächste Release, und verweisen für Pakete und Prüfsummen auf die Release-Seite. Neue Bilder liegen unter `assets/marketing/1.4/`. Kreativkonzept, Motivzuordnung und ein Formular für die Windows-Abnahme sind ergänzt.

## HQA-014 Kopfzeile nach dem Kompaktmodus (24.12.2026)

Beim Wechsel in den Kompaktmodus und zurück bleibt der Kopf mit dem Titel über der Werkzeugzeile der Seite.

## HQA-015 Verkleinerte Fotos ohne Mosaik (24.12.2026)

Unter Windows und Linux lassen verkleinerte Fotos Bildspalten und -zeilen gleichmäßig aus, statt wenige zu wiederholen. macOS lädt Fotos über einen anderen Weg und war nicht betroffen.

## HQA-016 Einstellungen im fertigen Paket (24.12.2026)

Die Pakete für Windows und macOS enthalten jetzt die Texte, den Produktkatalog und die Logos der Glide Shell. Ohne diese Dateien öffneten sich die Einstellungen im fertigen Paket nicht. Die Startprobe der Pakete öffnet nun alle Einstellungskategorien.

## Dokumentation: Marketingstrategie konsolidiert, D123 (23.12.2026)

Kein Produktcode, keine Versionsänderung. `Glide_Marketing_und_Launch.md` ist als führende Marketingstrategie neu gefasst; überholte und unbelegte Aussagen zu Local-First, Ruhe, ADHS, Offline, Speicherbedarf und Alleinstellung sind entfernt. Neu sind die Marketing-Übersicht, der Codex-Master-Prompt und der datierte Recherchebeleg unter `00_Arbeitsvorbereitung/Marketing/` sowie visuelle Referenzen in `Glide_Markt_und_Vorbilder.md` §19. Produktkommunikation, READMEs, Pflegematrix, Grafik-Master und Entwicklungsplan sind abgeglichen.

## Freigabetor: Pflichtcheck nur noch aus dem Pull-Request-Lauf (23.12.2026)

Kein Produktcode, keine Versionsänderung. Push- und Pull-Request-Lauf der „Glide-Prüfung“ meldeten am selben PR-Head beide den Pflichtcheck „Merge-Tor (Vollmatrix)“. Der Push-Lauf baut das macOS-Paket nicht; sein grünes Ergebnis blieb stehen, als der rote PR-Lauf von PR 278 neu gestartet wurde, und der Auto-Merge integrierte sechs Sekunden später, ohne abgeschlossenes macOS-Paket. Den Pflichtnamen meldet jetzt nur der Pull-Request-Lauf; Push- und manuelle Läufe heißen „Vollmatrix-Nachweis (ohne Merge-Freigabe)“. Das Ruleset bleibt unverändert. Regression in `.github/scripts/test_merge_tor.py` (gegen den alten Workflow rot).

## Prüfung: Windows-Installer wird installiert, aktualisiert und deinstalliert (23.12.2026)

Kein Produktcode, keine Versionsänderung. Der Windows-Paketlauf installiert auf dem Runner den veröffentlichten 1.2.1-Installer (feste SHA-256), aktualisiert mit dem neuen Installer, vergleicht die installierten Dateien mit dem Paket, prüft Startmenü, Versionseintrag und Selbsttest der installierten Anwendung und deinstalliert. Künstliche Benutzerdaten müssen dabei bytegleich bleiben.

## Prüfung: SIGTERM-Test der ListApp liefert Diagnose statt stummer Zeitüberschreitung (23.12.2026)

Kein Produktcode, keine Versionsänderung. `test_app_host_sigterm` (ListApp, externes SIGTERM) lief auf der Linux-Vollprüfung zweimal in die 15-Sekunden-Zeitüberschreitung (21.12. und 23.12.2026, jeweils ohne Befund im nächsten Lauf mit demselben Quellstand; lokal unter Aqua 12 von 12 grün), ohne dass die Ursache sichtbar war. Der Test erfasst jetzt bei einem ausbleibenden Ende den Stack aller Threads des hängenden Prozesses (`faulthandler` über SIGUSR1) und meldet jede unerwartete Rückfrage (`ask_yes_no`, `ask_yes_no_cancel`) mit Titel, statt sie als Dialog zu öffnen. Nachweis: Bei simuliertem Ausbleiben des Signals schlägt der Test mit dem Stack im Fehlertext fehl (vorher nur `TimeoutExpired`).

## HQA-013 Beschriftung für weitere Ansichten (23.12.2026)

Der Umschalter heißt „Mehr anzeigen“ beziehungsweise „Weniger anzeigen“.

## HQA-012 Dezenter Umschalter für weitere Ansichten (23.12.2026)

„Mehr Ansichten“ und „Weniger zeigen“ übernehmen Schrift, Pfeilgröße und gedeckte Vordergrundfarbe von „Angeheftet“.

## HQA-011 Fokus nach dem Schließen der Einstellungen (23.12.2026)

Beim Öffnen der Einstellungen per Mausklick kehrt der Fokus nach dem Schließen zum vorherigen Bedienelement zurück. Bei Tastaturbedienung bleibt die sichtbare Fokusrückgabe auf „Einstellungen“ erhalten.

## HQA-010 Hover in der Seitenleiste (23.12.2026)

Die Hover-Fläche von „Einstellungen“ füllt die Navigationszeile und folgt ihrer Breite bei sichtbarer Scrollleiste. Die breite Leiste zeigt einen Tooltip nur bei gekürzter Beschriftung.

## HQA-009 Angeheftet und Klapppfeile (23.12.2026)

„Angeheftet“ ist ruhiger gesetzt und teilt die Symbol- und Textachsen der Systemnavigation. „Mehr Ansichten“ und die übrigen Abschnitte verwenden dieselbe gefüllte Dreiecksform. Unterstützende Symbole übernehmen die Farbe ihrer Beschriftung.

## HQA-008 Einstellungsfuß in der Seitenleiste (23.12.2026)

„Einstellungen“ übernimmt Schrift, Zeilenhöhe sowie Symbol- und Textachsen von „Startseite“ und „Heute“. Der feste Fuß behält die Trennlinie und sitzt mit kleineren Abständen näher am Inhalt.

## HQA-007 Sichtbare und kompakte Seitenleistennavigation (23.12.2026)

„Mehr Ansichten“ mit Klapppfeil blendet Labels, Vorlagen und Papierkorb ein. Die Seitenleiste reserviert genau die sichtbaren Systemzeilen und rückt „Angeheftet“ näher an die Navigation.

## HQA-006 Aus Archiv zurückholen (23.12.2026)

Archivierte Listen und Ordner haben in ihrer Kachel einen eigenen Button „Aus Archiv zurückholen“. Er ist mit Klick, Tab und Enter erreichbar.

## HQA-005 Themenfarbe für die aktive Ansicht (23.12.2026)

Der ausgewählte Umschalter für Liste, Tabelle oder Pinnwand bleibt in der Themenfarbe hinterlegt, auch beim Überfahren mit dem Zeiger.

Die Außenkontur einer gefüllten Schaltfläche übernimmt die Füllfarbe. Bei Tastaturfokus erscheint innen eine kontrastierende Markierung.

## HQA-004 Feldmaße im Aufgabeninspektor (23.12.2026)

„Erledigen“ und die Wichtigkeitsauswahl fluchten. Einzeilige Text- und Minutenfelder verwenden das Standardmaß mit Textinnenrand und Fokusrahmen. Größere Abstände vor Fälligkeit, Bearbeitungstag und Labels gliedern das Formular.

Die Checkliste nutzt das Standard-Eingabefeld. Checkliste und Anhänge stehen bei ausreichender Breite neben Verknüpfungen, Voraussetzungen und Fundorten. Auch die beiden Abschlussaktionen stehen dann nebeneinander.

Beim Scrollen über der Beschreibung übernimmt der Aufgabeninspektor an der Textgrenze. Trackpad-Schritte werden pixelgenau gebündelt. Die Layoutberechnung reagiert auf Größenänderungen.

## HQA-003 Einstellungsaufruf auf macOS (22.12.2026)

Command + Komma und der native Einstellungsbefehl verwenden einen gemeinsamen Leerlaufauftrag. Gleichzeitige Aufrufe öffnen nur einen Dialog.

## HQA-002 Vorlagenauswahl im Dateimenü (22.12.2026)

**Datei → Neu anlegen → Aus Vorlage** öffnet die vorhandene Vorlagenauswahl direkt aus dem Hauptmenü.

## Wartungswerkzeug Bauabhängigkeiten: Endzustand und Schreiben alles-oder-nichts (23.12.2026)

Kein Produktcode, daher keine Versionsänderung von App, System, Shell, Bento und Formaten. `pruefe_bauabhaengigkeiten.py` ermittelte den Exitcode aus den Offline-Befunden vor dem Schreiben: `--artefakte --schreiben` gab nach einer erfolgreichen Synchronisierung trotzdem 1 zurück. Jetzt wird nach dem Schreiben erneut offline geprüft, und der Exitcode beschreibt den Endzustand. Das Manifest wird nicht mehr je Paket geschrieben, sondern einmal und atomar, und nur wenn alle Pakete fehlerfrei geprüft sind (ein Fehler bei einem späteren Paket lässt alles unverändert). `--schreiben` ohne `--artefakte` wird abgelehnt (Exitcode 2). Der Lizenzvergleich prüft die Mengen: eingecheckte Belege müssen unverändert im Wheel liegen, bei einem Versionswechsel ist jede gegenüber der Vorversion neue Lizenzdatei ein Fehler; auch die Hashes der nur unter Windows gepinnten Pakete werden mit PyPI verglichen; Netzwerk-, JSON- und Archivfehler werden als Befund gemeldet. Neu: `--wurzel` und `--spiegel` für Prüfungen ohne Netzwerk. Die im setuptools-Wheel gebündelten Lizenzen vendorierter Drittpakete stehen nicht im Manifest; das ist belegt unkritisch (setuptools ist in `package_spec.py` ausgeschlossen, der Lizenzvertrag lehnt Module ohne belegte Herkunft ab) und wird vom Lauf als bestehender Stand gemeldet. **Nachweise:** `test_pruefe_bauabhaengigkeiten` mit echten Befehlszeilenaufrufen gegen synthetische Bestände (Dependabot-Stand rot, Synchronisierung grün und idempotent, Fehler bei einem späteren Paket ohne Teilaktualisierung, manipulierte Prüfsumme/Lizenz/neue Lizenzdatei, abweichender Windows-Pin); beide Fehlerbilder sind gegen den alten Ablauf rot.

## HQA-001 Showcase-Hinweisdialog (21.12.2026)

System **V1.141.3**, App 1.4.0, Glide Shell 0.22.1, Bento 0.11.0 und Formate 27/2/2/2 unverändert. `restore_app_backup(..., show_success=False)` rief über `ai_restore_from_backup` die Rückmeldung „Aus Sicherung übernehmen“ auf. Im unsichtbaren Fenster der Showcase-Starter blockierte dieser modale Dialog das Einspielen unbemerkt. `ai_restore_from_backup` hat jetzt `show_result` (Vorgabe `True`); die Gesamtwiederherstellung reicht `show_success` durch. Der manuelle Weg „Prompts und Dokumente aus Sicherung“ behält seine Rückmeldung, Lesefehler bleiben sichtbar, Datensperre und Speicherintegrität sind unverändert. **Nachweise:** `test_features316` (kein Dialog bei `show_result=False`, Rückmeldung im manuellen Weg, Lesefehler sichtbar), `pruefe_showcase` (stilles Einspielen des Showcase ohne Dialog; gegen den alten Quelltext rot), offizielle Starter `de` und `en` mit `--nur-wiederherstellen` ohne Blockade (3 s, 25 Listen).

## D116 Standardsymbole je Objektart (20.12.2026)

**Kontrast (Qualifizierung):** In gewählten Zeilen unterschritt `muted` 3:1 (1,0 bis 2,2). Die Seitenleiste zeigt dort das Bild in `selection_text` (Zustandsangabe des Baums), Angeheftet und Schiene folgen dem aktiven Zustand; der Test prüft Ruhe, überfahren und gewählt in allen Designs.

System **V1.141.2**, App 1.4.0, Glide Shell 0.22.1, Bento 0.11.0 und Formate 27/2/2/2 unverändert. Neues Host-Modul `standard_symbols.py` (Tk-frei bis auf `photo`): Jede Liste und jeder Ordner zeigt in der Seitenleiste und im Bereich „Angeheftet“ ein Standardsymbol seiner Art, wenn kein eigenes Pixelsymbol gesetzt ist. Zehn Arten: Aufgabenliste, Notiz, Zeichnung, Seite, Galerie, Ordner, Buch (`folder_kind` library), Notizbuch (journal), gespeicherter Filter und Vorlage. Die Art wird aus `list_kind` und `folder_kind` berechnet und nicht gespeichert: Aufgabenformat 27, das Feld `icon` und alle Sicherungen bleiben unverändert, und Altdaten verhalten sich wie zuvor.

**Vorrang:** Ein eigenes Pixelsymbol hat Vorrang und bleibt unverändert; nach dem Entfernen erscheint wieder das Standardsymbol. Der Eingang behält sein Systemzeichen. Fehlt die Bildvorlage einer Art, erscheint ein einheitliches neutrales Bild statt eines Fehlers.

**Anzeigeorte:** Seitenleiste (Listen und Ordner) und „Angeheftet“ in der Seitenleiste und im schmalen Modus zeigen 12 × 12 Bildpunkte in der Mutterfarbe des Themas, ganzzahlig auf DPI skaliert. Schnellsuche, Startseitenkachel „Angeheftet“ und Bibliotheksübersicht zeigen die Textzeichen derselben Arten; Buch (◫), Notizbuch (▧) und gespeicherter Filter (▽) sind neue Zeichen der Symboltabelle (DejaVu Sans, Textrückfälle „Bu“, „Nb“, „Fi“). Der gespeicherte Filter trug bisher das Labelzeichen ◈; die Rollen Aufgabenstatus, Prioritäten, Labels und Aktionssymbole bleiben getrennt. Seitenkopf und Bibliotheksübersicht (Bild) zeigen weiterhin nur das eigene Symbol.

**Nachweise:** `test_symbol_policy` (zehn Arten mit eigenem Zeichen und Bild, Quellfelder, unveränderte Daten, neutraler Rückfall), `test_sidebar_teil04` (alle Arten in der echten Seitenleiste, Vorrang des eigenen Symbols, Eingang, Entfernen), `symbolpruefung` (Schrift der neuen Zeichen).

## M3.4.1 Formulardialoge: feste Aktionsleiste, Bildlauf, Umbruch (20.12.2026)

System **V1.141.1**, App 1.4.0, Glide Shell 0.22.1, Bento 0.11.0 und Formate 27/2/2/2 unverändert. Neues Host-Modul `form_dialog.py` (Gerüst nach dem Muster der Schnellerfassung: Inhalt im Bildlaufbereich, Aktionsleiste fest am unteren Rand, Bildlaufleiste nur bei Bedarf, Fokusverfolgung, Mausrad nur dort, wo kein innerer Bildlauf zuständig ist). Migriert: `themed_input_dialog`, `themed_choice_dialog`, `themed_due_dialog`, `edit_task_field`, `ask_template_fields`; nach Messung der übrigen sechs Dialoge zusätzlich `show_table_columns_dialog` und `show_exchange_spec_dialog` (bei begrenzter Höhe fehlten alle Aktionen) sowie die Überschrift von `themed_page_details_dialog` (langer Titel dehnte das Fenster auf 1500 px). `show_journal_filter_dialog`, `show_daily_hint_settings` und `SavedFilters.edit_dialog` wurden gemessen und ohne Mangel unverändert belassen. `create_container_dialog` wurde geprüft (eigener Bildlauf, feste Aktionsleiste, kein Mangel gemessen) und bewusst nicht umgebaut.

**Fokusvertrag (Korrektur nach der Windows-Qualifizierung, 20.12.2026):** Die Fokusverfolgung hing von zwei Dingen ab, die nicht Teil des Vertrags sein dürfen: einer festen Verzögerung von 200 ms nach dem Anzeigen und der Zustellung von `FocusIn`. Die Verzögerung verdeckte einen echten Fehler: Tk meldet `FocusIn` auch an die Container des fokussierten Felds, und der Bildlauf folgte dann einem Container (im Fälligkeitsdialog bis zu 19 % Versatz nach oben). Jetzt gilt nur das tatsächlich fokussierte Feld (`focus -lastfor`), die Aktivierung folgt dem angeordneten Bildlaufbereich statt einer Uhr, Tab und Umschalt+Tab (`<<NextWindow>>`, `<<PrevWindow>>`) setzen Fokus und Bildlauf selbst und brauchen weder nativen Fensterfokus noch `FocusIn`, das erste Feld zeigt den Formularkopf mit, und ein vom Schritt verfehlter Rest am Ende wird bis zum Anschlag nachgezogen. Der Test geht jetzt vorwärts und rückwärts durch alle zwölf Felder des Vorlagenformulars bei begrenzter Höhe (statt `focus_force` auf einem Fenster ohne nativen Fokus) und prüft Sichtbarkeit je Schritt. Rot-Grün: auf dem vorherigen Gerüst bleibt der Fokus stehen. **Nachtrag (Windows-Neulauf):** Die Sonderregel „erstes Feld zeigt den Kopf“ setzte den Bildlauf auch dann auf 0, wenn das erste Feld bei hohem Kopf (langer, umbrochener Titel) und niedrigem Fenster dort nicht ganz sichtbar war (Umschalt+Tab endete bei Bildlauf 0,0 bis 0,16 mit unsichtbarem Feld). Jetzt gilt: Passt das erste Feld am Ursprung ins Sichtfeld, bleibt der Kopf sichtbar; sonst hat das fokussierte Feld Vorrang. Der Test trennt Normalfall und begrenzten Fall und prüft zusätzlich einen Kopf, der höher als das Sichtfeld ist.

**Gemessene Mängel vor der Änderung** (Probe `dlg_probe.py`, Bildschirm 1710 × 1112, Höhenbegrenzung auf 36 % simuliert): Bei begrenzter Höhe verloren `themed_due_dialog`, `edit_task_field` (Fälligkeit, Bearbeitungstag) und `ask_template_fields` alle Aktionsschaltflächen (von Tk ausgeblendet, kein Bildlauf). Ein überlanger Titel dehnte `themed_input_dialog`, `themed_choice_dialog`, `themed_due_dialog` und `ask_template_fields` auf 1431 bis 1504 px; der Titel von `ask_template_fields` wurde abgeschnitten.

**Nach der Änderung:** natürliche Größen unverändert (216, 387, 496, 508/537, 227, 347 px Höhe), bei begrenzter Höhe alle Aktionen sichtbar mit Bildlauf, lange Titel brechen bei 460 px um (Breite höchstens 518 px). Rot-Grün: der neue Block in `test_eingabe3333` schlägt auf dem vorherigen `app.pyw` an der Dialogbreite (1504 px) fehl und besteht jetzt (DE/EN, begrenzt/normal, kurzer/langer Titel). Modulbudget WA-50/T322 nachgezogen: 74544 → 74525 Zeilen, ListApp 51967 → 51947, Methoden unverändert.

**Versions- und Dokumentationsintegrität (20.12.2026, Werkzeug und Dokumente, kein Laufzeitcode):** `versionswechsel.py` schrieb bisher jede von der Standprüfung gemeldete Zeile pauschal um und verfälschte so beim Wechsel auf 1.4.0 historische Angaben, zudem ersetzte der Handschnitt V1.141.x ältere Systemnummern. Jetzt gilt: Klasse A (aktuelle Standzeile) wird fortgeschrieben, Klasse B (Beleg mit Marke `<!-- historisch -->`) nie, Klasse C (festgeschriebenes Dokument) nie. Das Werkzeug schreibt nur R1/R2-Befunde um, hält den Teil ab „Inhaltsstand damals“ unverändert und endet mit Fehler, wenn die Standprüfung danach nicht grün ist. Neue Regel R16 der Standprüfung: aktuelle App-Version nicht neben alten System-, Shell- oder Bento-Ständen. über 20 Zeilen aus der Git-Historie wiederhergestellt oder getrennt. Regressionstests in `test_versionspflege` und `test_standpruefung`. Beschreibung in `docs/DOKUMENTENPFLEGE.md`.

## Dependency-Pflege: pypdf 7.4.2 (23.12.2026)

Keine Versionsänderung von App, System, Shell, Bento oder Formaten. **pypdf 7.4.2** (PR 275; Sicherheit: Obergrenze des ASCII85-Filters korrigiert, Schriftabstand mehrzeiliger Formularfelder, Schriftsuche im Layoutmodus): Wheel `50c057d2…` und Quellpaket `f1051628…` selbst von PyPI geladen und mit den Pins beider Plattformen verglichen; Lizenzbeleg (`LICENSE`, SHA-256 `a97ac230…`) in Wheel und Quellpaket byteidentisch zum eingecheckten, Manifest durch `pruefe_bauabhaengigkeiten.py --artefakte --schreiben` auf Version und Quelle 7.4.2 nachgeführt. Textauszug, Mehrseitigkeit, verschlüsselte, beschädigte und abgeschnittene PDF verhalten sich wie unter 7.3.1/7.4.1 (synthetische Dateien, `test_ai_workspace`).

## Dependency-Pflege: pypdf 7.4.1, CodeQL-Action 4.39.7 (21.12.2026)

App, System, Shell, Bento und Formate unverändert (kein Versionsschnitt durch Bauabhängigkeiten). **CodeQL-Action 4.39.7** (PR 272, Commit-Pin `536ab0cf…` bestätigt als Tag v4.39.7): schließt GHSA-r4rr-x8p7-qv2x (Registry-Tokens aus `init` konnten in späteren Schritten, Debug-Artefakten oder dem Actions-Cache sichtbar werden); `codeql.yml` setzt `tools` nicht und behält `contents: read` (Analyse zusätzlich `security-events: write`). **pypdf 7.4.1** (PR 273, Sicherheit: Speicherbegrenzung für den ASCII85-Filter, keine Weiterreichung dekodierter XObject-/XMP-Ströme): Pins und Hashes beider Plattformen gegen die PyPI-Originaldateien geprüft (Wheel `0704ea47…`, Quellpaket `b4bea2fa…`, selbst berechnet), Lizenzbeleg byteidentisch zu 7.3.1 (SHA-256 `a97ac230…` unverändert), Manifest auf Version und Quelle 7.4.1 nachgeführt. pypdf ist nicht nur Bauabhängigkeit: `ai_workspace.extract_pdf_worker` liest damit optional PDF-Text und `package_spec` nimmt es als verstecktes Import in die Pakete auf; Rückfall ohne Modul bleibt `backend_missing`. Gleichheit mit 7.3.1 an synthetischen PDF (Text, verschlüsselt, beschädigt, abgeschnitten) und `test_ai_workspace` belegt. **Neu:** `scripts/pflege/pruefe_bauabhaengigkeiten.py` (prüft Pins, Hashes, Plattformparität, BUILD-Listen, Manifest und Lizenzbelege; `--artefakte` vergleicht mit PyPI, `--schreiben` führt nur Version/Quelle bei byteidentischem Beleg nach); die Paritätsprüfung in `test_paket_macos_licenses` umfasst jetzt pypdf und alle gemeinsam gepinnten Pakete samt Hashes. `dependabot.yml`: pypdf (ausgeliefert) und die Paketierungswerkzeuge (nur Bau) bilden getrennte Gruppen.

## M3.3 D32-Referenzkante an VIS-05 angepasst (19.12.2026)

System **V1.140.14**, Glide Shell 0.22.1, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Befund der nativen Vollprüfung (`test_aufgaben3380`, 1280 × 800, Liste): Unterkante der Bedienfläche 127 px bei Grenze 120 px; auf Main 119 px. Die Differenz ist genau der vom Inhaber entschiedene 8-px-Abstand zwischen Titelgruppe und Werkzeugzeilen der Kopfkachel (VIS-05, `header_layout()["tools_gap"]`); die abgenommene Oberfläche bleibt unverändert. Entscheidung (Inhaberfreigabe vom 19.12.2026, Empfehlung 1): `D32_REFERENCE_EDGE` von 120 auf 128 px. Die Obergrenze von einem Fünftel der Fensterhöhe und die skalierungsabhängige Berechnung bleiben; die Prüfung bleibt scharf (127 ≤ 128, keine Aufweichung durch Streichen der Assertion). Die Messung bei Skalierung 1,3346 liegt damit 1 px unter der Grenze.

## M3.3 Hintergrundtest an VIS-01 angepasst (19.12.2026)

System **V1.140.13**, Glide Shell 0.22.1, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Nur Test, kein Produktcode. Befund der Linux- und Windows-Vollprüfung zu `92b65ce1` (Workflow 50501887650, Jobs 155827889566 und 155827889493): `test_hintergrund330` Zeile 104 (`assert knoepfe and all(...)`). Ursache: Der Test setzte voraus, dass in der Kopfkachel Knöpfe auf der Grundfläche stehen. Auf Main waren das genau die drei Ansichtsumschalter (Hintergrund `#1E1E27` gleich Grundfarbe); VIS-01 hat sie bewusst auf die Kachelfläche (Rolle `card`) gesetzt, damit kein Streifen in Grundfarbe in der Kachel entsteht. Seither steht kein `RoundedButton` mehr auf der Grundfläche, die Liste war leer (Testfehler, kein Produktfehler; Bisektion: `55bd228c` ist der erste betroffene Stand, `45c25d33` und `d6bcebda` ebenso, Main besteht). Der Test prüft jetzt die Absicht: die Umschalter haben die Kachelfarbe und sind keine Verlaufsflächen, und das Verfahren bleibt mit einem Knopf auf der Grundfläche abgedeckt (er erhält seinen Verlaufsausschnitt). Keine Abschwächung: dieselbe Behauptung für Knöpfe auf der Grundfläche, plus die neue Aussage zu den Umschaltern. Die Prüffolge stoppte nach diesem Fehler; 109 nachfolgende Suiten liefen remote nicht und wurden lokal vollständig nachgeholt.

## M3.3 Modulbudget WA-50/T322: Auslagerung ohne Verhaltensänderung (19.12.2026)

System **V1.140.12**, Glide Shell 0.22.1, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Ursache der Grundstufen-Fehlers (`test_modulbudget.ListAppSperrklinke.test_kein_wachstum`: `app_zeilen` 74585 statt 74545, `listapp_zeilen` 52003 statt 51986): Die Schnellerfassung (R02-Bildlauf, Statuszeile), die Lupenzeichnung (VIS-04), die macOS-Symbolwartezeit und die Menüergänzungen der Sicherungsaktionen hatten `app.pyw` um 254 Zeilen wachsen lassen; die gezielten Prüfungen und die Standprüfung messen das Budget nicht. Ausgelagert nach fachlicher Zuständigkeit, ohne Änderung des Verhaltens: die Bildlaufentscheidung `scroll_target` (reine Rasterrechnung, 200000 Zufallsproben identisch zur bisherigen Inline-Logik), `inner_scroll_consumes` (Mausrad-Weitergabe, jetzt auch vom Tageszusammenfassungsdialog genutzt) und `is_modifier_keysym` nach `interaction_policy.py`; `await_bundled_family` nach `font_catalog.py`; `draw_search_icon` zur bestehenden `search_icon_geometry` nach `symbol_policy.py`. Die Kommentare zu Raster und Unterkantenregel zogen mit der Logik um. Budget nachgezogen auf 74544 / 51967 Zeilen (vorher Grenze 74545 / 51986; keine Erhöhung, T322 unverändert). Neue Unit-Tests für alle Hilfsfunktionen; Oberfläche, Backup- und Speicherverträge und Schnellerfassung unverändert.

## M3.3 Inhaberabnahme dokumentiert (19.12.2026)

System **V1.140.11**, Glide Shell 0.22.1, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Nur Dokumentation: persönliche visuelle Inhaberabnahme des Kandidaten `881ef70a` (damals V1.140.9) und ihre Übertragbarkeit auf die Neubasierung (nur Versions-, Test- und Dokumentdateien unterscheiden sich); Entwicklungsplan, Manuelle Prüfung, QA-Bericht, Übergabe, Design-Richtlinien und M3.4-Migrationsplan aktualisiert. Keine Aussage zur Windows-DPI- oder Screenreader-Abnahme.

## M3.3 macOS-Symbolrennen beim Start (19.12.2026)

System **V1.140.10**, Glide Shell 0.22.1, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Eigener Schnitt auf dem lokalen Integrationsstand, nicht veröffentlicht. Befund (Dark-Mode-Aufnahmen mit Kurzbuchstaben „St“, „Be“, „Sl“): `register_private_fonts` meldet die Registrierung des Symbolbegleiters (DejaVu Sans) auf macOS per CoreText mit Prozessumfang; Tk sieht die Familie erst rund 0,1 bis 0,4 s später (gemessen, mehrere Läufe). `resolve_ui_symbols` liest die Familienliste direkt danach und wählte dann für 72 statt 3 Schlüssel die Kurzbuchstaben; unabhängig vom Design, der Sprache und der Schrift, abhängig vom Zeitpunkt. Reproduziert mit einer Sonde (72 Änderungen, `home` = „St“), nach der Korrektur 3 Änderungen in drei Läufen. Zweite Ursache bei nicht vorgegebener Schriftgröße (z. B. „sehr groß“): `available_font_families` hatte die Liste schon vor der Registrierung gelesen und zwischengespeichert (sechs von sechs Läufen mit Kurzbuchstaben). Korrektur: `font_catalog.await_families` wartet nach der Registrierung höchstens 2 s, bis die Familie sichtbar ist (nur macOS), dabei läuft die Ereignisschleife (`root.update`), denn ohne sie kam die Meldung unter Last in 2 s nicht an (gemessen); danach wird der Zwischenspeicher verworfen; Unit-Tests mit künstlicher Uhr, Startprüfung in `test_ui39`.

## M3.3 UX-01/UX-02 Sicherungsaktionen finden und erreichen (19.12.2026)

System **V1.140.9**, Glide Shell **0.22.1**, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Eigener Schnitt C (Funktion) auf `V1.140.5`, lokal, nicht veröffentlicht. UX-01: Die Aktionssuche fand bisher nur die ganze Anfrage als Teilzeichenfolge in Beschriftung, Pfad und Gruppe; die Sicherungsaktionen tragen weder „Backup“ noch Mehrwortbegriffe, daher blieben fast alle Anfragen leer (vorher/nachher als Tabelle im Bericht). Jetzt ergänzt `app_action_entries` je Aktion Schlagwörter aus `actions.keywords.<Aktions-ID>` (DE/EN), und `content_search.action_matches` trifft auch, wenn alle Wörter einer Mehrwortanfrage vorkommen. Kein zweites Aktionsregister, keine automatische Ausführung, Sicherheitsabfragen unverändert. UX-02: Datei › Importieren und Datei › Exportieren führen die Sicherungsaktionen (gleiche Aktions-ID und Rückrufe, Untermenü „Sicherungen“ bleibt; die Suche zeigt jede Aktion einmal). Beschriftungen: „Glide-Aufgabensicherung speichern/laden (.glidebackup)“, „Listen/Ordner aus Glide-Sicherung hinzufügen, ergänzt“, „Vollständige Glide-App-Sicherung speichern/wiederherstellen (.glideapp)“; Fehltext „Vollständiges App-Sicherung speichern“ korrigiert. Tests: `test_content_search` (ActionKeywordTests), `test_ui39` (eindeutige IDs, Menüpfade, Suchanfragen), `test_fenster330`; Sicherungssuiten unverändert grün.

## M3.3 VIS-05-Entscheidung und VIS-06 Über Glide (19.12.2026)

System **V1.140.8**, Glide Shell **0.22.1**, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Eigener Schnitt B (Design) auf `V1.140.4`, lokal, nicht veröffentlicht. VIS-05 (Inhaberentscheidung): Zwischen Titelgruppe und Eingabe-/Werkzeugzeile steht der Steuerabstand (`space.control`, 8 px) statt des Gruppenabstands; `ui_design.header_layout()["tools_gap"]` liefert ihn, die Kopfkachel misst 134 px (vorher 126 vor VIS-05, 138 mit 12 px); das globale `space.group` bleibt 12, VIS-03 (12 px über dem Einstellungsfuß) bleibt unverändert. VIS-06: Einstellungen › Über diese App › Über Glide zeigt die beiden Herzzeilen als eine Zeile mit einem Herz (`about.credit.combined`; DE „♥ Mit Herz programmiert (KI-verstärkt) und gestaltet (ohne KI).“, EN „♥ Coded with heart (AI-assisted) and designed without AI.“), gleiche Schrift und Farbe, kontrollierter Umbruch über das vorhandene `wraplength` der Shell-Marketingkomponente; `product_identity.about_options()` liefert einen String-Eintrag, die neutrale Shell bleibt unberührt. Die vier alten `about.credit.*`-Schlüssel entfallen.

## M3.3 VIS-01 bis VIS-05 Gestaltungsabnahme (19.12.2026)

System **V1.140.7**, Glide Shell **0.22.1**, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Lokaler Korrekturschnitt auf dem R02-Kandidaten, nicht veröffentlicht. VIS-01: Der Ansichtsumschalter der Kopfkachel liegt auf der Rolle `card` statt `bg` (kein grauer Streifen hinter den Knöpfen). VIS-02: `HeaderCard.set_glass()` zeichnet den Glasrand der Inhaltskacheln (außen `glass_shadow`, innen `glass_highlight`); Glide schaltet ihn mit dem Design. VIS-03: `WorkspaceHost(sidebar_end_gap=…)`; Glide übergibt den Gruppenabstand (12) zwischen letzter Navigationsgruppe und Trenner. VIS-04: Die Lupe wird aus `symbol_policy.search_icon_geometry` gezeichnet (Ring mit außen ansetzendem Griff) statt aus einer Systemglyphe. VIS-05: Zwischen Titelgruppe und Werkzeugzeile steht der Steuerabstand (`space.control`, 8); die Kachel wächst nicht über 134 px.

## M3.3 R02-Windows Testablauf der Modifikatorprüfung (19.12.2026)

System **V1.140.6**, Glide Shell 0.22.0, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Nur Test, kein Produktcode. Befund der Windows-Vollprüfung zu `84b091f7` (Job 155798123805): `Fokusereignis verschiebt die Fehleransicht nicht`. Ursache im Testablauf: Das synthetische `Meta_L` wird unter Windows als unidentifizierbares Ereignis (keysym `??`, keysym_num 0, keycode 0) zugestellt und von der Schnellerfassung wie eine Bearbeitungstaste behandelt (Ansicht 352→256). Es lief in derselben Schleife vor der Fokusprüfung, die weiter gegen die vor der Schleife erfasste Ausgangsposition prüfte; die Auswertung der nicht unterstützten Tasten war nur per `continue` übersprungen. Korrektur: Die Regressionsprüfung läuft nur über die unterstützten Modifikatoren; nicht unterstützte Tasten werden getrennt erst nach allen Prüfungen des Fehlerzustands diagnostiziert (ohne Wertung), danach wird der Fehlerzustand neu hergestellt. Vor der Fokusprüfung wird der Fehlerzustand erneut erzeugt (Vorbedingungen: Meldung sichtbar, Fokus im Feld) und erst danach die Ausgangsposition erfasst. Die Diagnosebindungen werden gezielt über ihre eigene Kennung entfernt, statt mit `unbind_all` auch vorhandene globale Bindungen zu löschen; der Test prüft, dass die vorhandene Bindung erhalten bleibt. Keine Änderung der Fokus- und Scrollassertions, keine Änderung der Scrolllogik oder der Modifikatorklassifikation. Rot/Grün: der alte Ablauf mit einer scrollenden nicht unterstützten Taste scheitert mit derselben Meldung, der neue besteht.

## M3.3 R02-Windows Modifikatortasten, Auswertung der Messung (19.12.2026)

System **V1.140.5**, Glide Shell 0.22.0, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Messung der Windows-Vollprüfung zu `84f017ef` (Job 155786786640): `Shift_L` kommt als `Shift_L` (keysym_num 65505, keycode 16) an, `Control_L` als `Control_L` (65507, 17); für ein synthetisches `Alt_L` wird **kein** Ereignis zugestellt; ein synthetisches `Meta_L` kommt als keysym `??` mit keysym_num 0, keycode 0, state 0 und leerem char an, und die Ansicht springt 352→256. Einordnung: Windows kennt keine Meta-Taste und stellt `Alt_L` nicht synthetisch zu; das Meta_L-Ereignis ist nicht als Taste identifizierbar und kein Nachweis für eine reine Modifikatortaste. Die Ursache liegt in einer auf Windows nicht unterstützten synthetischen Tastenfolge im Test, nicht im Bildlauf der Schnellerfassung und nicht in der Namensklassifikation. Die in V1.140.4 versuchsweise eingeführte Klassifikation über den Schlüsselbereich 0xffe1–0xffee ist durch die Messung nicht belegt (keysym_num ist 0) und entfällt wieder (`interaction_policy` und `app.pyw` wie in V1.140.3). Test: nativ gewertet werden je Plattform nur die tatsächlich unterstützten Modifikatoren (Windows: `Shift_L`, `Control_L`; sonst alle vier); jede muss zugestellt werden, unter ihrem Namen ankommen und darf nicht scrollen, sonst schlägt der Test fehl. Nicht unterstützte Tasten werden dokumentiert als „nicht gewertet“ und weiter mit `[Diagnose]` ausgegeben. Der Interaktionsvertrag und die Assertions für zugestellte Tasten sind unverändert.

## M3.3 R02-Windows Modifikatortasten (19.12.2026, diagnostischer Kandidat)

System **V1.140.4**, Glide Shell 0.22.0, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Befund der Windows-Vollprüfung nach `efaee3df` (Lauf 50485000056, Job 155775874705): `Reine Modifikatortaste Meta_L löst keinen Bildlauf aus`; `Shift_L`, `Control_L`, `Alt_L` und die Fokusereignisse bestehen. Die genaue Windows-Ursache ist nicht belegt (Vermutung: ein synthetisches `Meta_L` wird dort nicht oder unter anderem Namen zugestellt). Dieser Schnitt ist ein **diagnostischer Kandidat**: (1) Der Test zeichnet je Modifikatortaste die tatsächlich empfangenen Ereignisse auf (Typ, `keysym`, `keysym_num`, `keycode`, `char`, `state`, Widget, FocusIn/FocusOut, Bildlaufposition und geplante `after`-Rückrufe vorher/nachher) und gibt sie unter Windows als `[Diagnose]` aus. Eine nicht zugestellte Taste zählt nicht als bestandener nativer Nachweis; ein Nachweis verlangt mindestens drei zugestellte Modifikatoren einschließlich `Shift_L`; eine zugestellte, aber nicht als Modifikator erkennbare Taste bleibt ein Fehler. (2) Die Klassifikation liegt als `interaction_policy.is_modifier_key` vor: Name oder X11-Schlüsselbereich `0xffe1–0xffee` (keysymdef.h: Shift, Control, Caps/Shift Lock, Meta, Alt, Super, Hyper); Rücktaste, Entf, Pfeile, Tab, Return und Zeichen bleiben Bearbeitung (Unit-Tests). Interaktionsvertrag unverändert.

## M3.3 R02-Windows-Korrektur (19.12.2026)

System **V1.140.3**, Shell 0.22.0, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Ursache des Windows-Befunds (`test_eingabe3333`, Zeile 408): Die Bildlaufentscheidung der Schnellerfassung war bei nicht passendem Bereich nicht stabil – Oberkanten- und Unterkantenregel setzten die Ansicht abwechselnd um 16 px; jedes Fokusereignis (unter Windows auch `focus_force` auf das fokussierte Feld) löste einen Wechsel aus. Jetzt entscheidet bei nicht passendem Bereich nur die Unterkante. Interaktionsvertrag, Fehlerpriorisierung und Speicherbestätigung unverändert.

## M3.3 R02 Schnellerfassung Interaktion (19.12.2026)

System **V1.140.2**, Shell 0.22.0, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert.
- **R02.1:** Nach einem Validierungsfehler blieb das fokussierte Feld beim Weiterschreiben außerhalb des Sichtfelds (Meldung hatte Vorrang, `end_error_hold` setzte nur das Flag zurück). Jetzt plant jede bearbeitende Taste die zentrale Bildlaufentscheidung; Modifikatortasten, Tab/Umschalt-Tab (normale Fokusnavigation) und Klicks lösen keinen Sprung aus; erneutes Absenden stellt den Vorrang der Meldung wieder her.
- **R02.2:** Die Speicherbestätigung der wiederholten Erfassung lag bei kleinen Fenstern außerhalb des Sichtfelds. Sie steht jetzt im Aktionsbereich (vollständig mit Listenname, sonst kurz „Aufgabe gespeichert“, bei sehr geringer Breite als Zeile über den Schaltflächen); Auswahl aus der gemessenen Breite. Fehler bleiben in der Meldungszeile, nie beide zugleich. Neuer Schlüssel `ui.submit.task_saved_short` (DE/EN). Natürliche Dialoggröße unverändert (876 × 614, große Schrift 956 × 631).
- **Test:** `test_eingabe3333` um Bearbeitung nach Fehler (5 Tasten, Modifikatoren, Klick, Tab/Umschalt-Tab, erneutes Absenden) und Bestätigung (3 Größen, DE/EN, zwei Schriftstufen, hell/dunkel, langer Listenname, Erfolg → Fehler → Erfolg, fehlgeschlagenes Speichern) erweitert; die Fokus-Vorbedingung der Kleinfenster-Prüfung wird wie bei `entry_focus` angefordert.

## M3.3 R01 Schnellerfassung plattformübergreifend (19.12.2026)

System **V1.140.1** (Folgeversion nach D104/D115), Shell 0.22.0, Bento 0.11.0, App 1.3.1 und Formate 27/2/2/2 unverändert. Anlass: Die Windows-Vollprüfung von PR 268 scheiterte in `test_eingabe3333` an „Fehlermeldung ist sichtbar“ (Lauf 50462506412).
- **Ursache (belegt):** In `show_quick_capture` überschrieb `body.bind("<Configure>", resize)` die Bindung `fit_viewport`. Wuchs die Meldungszeile, folgten Inhaltshöhe und Scrollbereich nicht; die Zeile wurde auf 6 px zusammengedrückt (auch auf macOS: Soll 42 px). Zusätzlich lief die Bildlaufentscheidung vor der Anordnung und mit Tk-Rasterrundung (`yscrollincrement=16`).
- **Korrektur:** additive Bindung; eine einzige Bildlaufentscheidung je Ereignisrunde nach der Anordnung; Priorität Fehlermeldung vor Fokusfeld, wenn beides nicht passt; Zielpositionen auf dem Raster. Kein anderer Dialog betroffen.
- **Test:** `test_eingabe3333` prüft jetzt alle drei Aktionen, die Meldungszeile über ihre Stellung (nicht Text/Farbe), Inhaltshöhe/Scrollbereich, Fokus und eine Geometrie-Diagnose im Fehlerfall.

## M3.2/M3.3 Gestaltungsvertrag (D115) und Pilot Schnellerfassung – lokaler Entwicklungskandidat (19.12.2026)

System **V1.140.0**, Glide Shell **0.22.0**, Glide Bento **0.11.0**, App **1.3.1**, Formate **27/2/2/2** unverändert; kein Release, kein Consumer-Pin-Wechsel, keine Versionsanhebung der App. Variante A der Token-Quelle ist Inhaberentscheidung (19.12.2026):
- **Neu `glide_shell/design_contract.py` (Shell-Paket 31):** Tk-freier, neutraler Gestaltungsvertrag mit 26 Rollen (Abstände, Innenränder, Typografie, Komponentenmaße, Symbolgröße, Radien, Rahmen), Skalierungsregeln und begründeter Ausschlussliste. Er importiert nur die Standardbibliothek.
- **Neu `glide_bento/design_projection.py`:** Projektion auf die Bento-Tokennamen. Sie ergibt exakt `DEFAULT_TOKENS`; Bento-Standardwerte und alle Host-Overrides bleiben unverändert.
- **Pilot Schnellerfassung:** `ui_design.quick_capture_layout()` liefert die Rollenwerte; `show_quick_capture` enthält keine Rohzahlen aus `SPACING` mehr. Sichtbare Änderungen: einheitlicher Abstand 6 px für Titel→Feld, Label→Feld und Hinweiszeilen (vorher 4/5/5/6) und gleicher Dialogrand oben und unten (vorher unten 16, jetzt 18). Einzelabstände ändern sich um höchstens 2 px; der Dialog wächst um 11 px, Mindestgröße 620×560 ohne Abschneiden.
- **Tests:** `T409` (`test_design_vertrag_d115.py`, 11 Prüfungen: Tk- und Importfreiheit, Eindeutigkeit, Abwärtskompatibilität zu `ui_design` und `BentoTokens`, Skalierung) und `T412` (`test_pilot_schnellerfassung_d115.py`, 2 Prüfungen: Pilot ohne Rohzahlen, übrige Ansichten unverändert); `test_shell_importregel` kennt das neue Modul. Messwerkzeuge `tests/tools/pilot_geometrie.py` und `pilot_vergleich.py`.
- **Korrektur Kleinfenster (eigener Commit, getrennt vom Token-Piloten):** Die Schnellerfassung lag bei der deklarierten Mindestgröße 500 × 400 (und bei Bildschirmen unter etwa 700 logischen Pixeln Höhe) mit Beschreibungsfeld, Option „Danach eine weitere Aufgabe erfassen“ und Meldungszeile außerhalb des sichtbaren Bereichs. Der Inhalt liegt jetzt in einem Bildlaufbereich; die Aktionsleiste bleibt fest, die Leiste erscheint nur bei Bedarf, Fokus und Meldungen werden ins Sichtfeld gescrollt. Natürliche Größe und Mindestgrößen unverändert, andere Dialoge unverändert.
- **Testkorrektur `test_eingabe3333`:** Fehlerursache belegt (paralleler GUI-Prozess nimmt den nativen Fokus; `event_generate('<KeyRelease>')` erreicht nur das Fokusfenster). Der Test fordert den Fokus begrenzt erneut an und meldet sonst eindeutig; neue Prüfung des Kleinfensters bei 500 × 400. Keine Sleeps, keine Abschwächung.
- **Werkzeug:** `tests/tools/pilot_geometrie.py --zustaende [--skalierung F]` misst Fokusreihenfolge, lange Texte, Fehlerzustand und Größenwechsel.
- **Nicht enthalten:** keine globale Migration (M3.4 gesperrt), keine Änderung an STEPS oder Chess & Chains.

## G6.4 Produktidentität im Einstellungsrahmen – in Main integriert über PR #265 (Merge `b6143008`, 19.12.2026)

System **V1.139.0**, App **1.3.1**, Glide Shell **0.21.2**, Glide Bento **0.10.2** (jeweils `0` Python-Diff) und Formate **27/2/2/2** unverändert; kein Release-Cut, keine Versionsanhebung der App:
- **„Über Glide“ und „Weitere Programme“ sind Kategorien der Einstellungen:** Hilfemenü, Kopflogo und macOS-Menü behalten ihre Wege, öffnen aber die unteren Kategorien „Über diese App“ und „Weitere Projekte“ der `SettingsView` (`ProductAboutView`/`PortfolioView` über `product_pages`). Die beiden Einzeldialoge samt `about_text`, `about_actions` und `about_system_text` entfallen; Fokusrückgabe, Einzelinstanz und Escape gehören dem Einstellungsrahmen. „Neuerungen“ bleibt als Schaltfläche auf der Seite „Über diese App“.
- **Tatsächliche App-Version:** Neues Tk- und netzfreies Modul `product_identity.py` legt `APP_VERSION` als abgeleitete Katalogansicht über den gemeinsamen Katalog; `ECOSYSTEM_CATALOG.json` (Glide 1.2.1 als letzter veröffentlichter Prerelease), STEPS und Chess & Chains bleiben unverändert, es gibt keine zweite Pflegestelle und keine Glide-Sonderlogik im gemeinsamen Katalog.
- **Datenordner:** „Standardordner benutzen“ und „Datenordner öffnen“ stehen als Host-Aktionen neben „Datenordner wechseln“ in „Daten und Speicher“; Bestätigung, Sperre, Migration und Fehlerverträge sind unverändert, es wird nichts automatisch verschoben.
- **Entfernt:** fünf verwaiste Übersetzungsschlüssel (`ui.about_actions.open_folder`, `ui.about_actions.move_working_files`, `menu.help.more_programs_title`, `ui.about_text.version_thank_you_for`, `ui.about_system.text`).
- **Tests:** `T408` (`test_produktidentitaet.py`, 7) neu; `T402` auf 12 Prüfungen erweitert; `T379`, `test_arbeitsmodi` (drei Fälle), `test_logo330`, `test_features325`, `test_uiux_paket`, `test_dialog_theme`, `test_tempo33319` und `test_ui_polish36` an die neue Darstellung angepasst, nichts abgeschwächt, kein neuer Skip.
- **G6.5 (Lizenz und Premium)** ist durch Inhaberentscheidung bewusst zurückgestellt; `glide_shell.licensing`, `glide_bento.license_view`, `LicenseView`, `RejectingVerifier` und ihre Tests bleiben unverändert, es gibt keine Premium-Kategorie.

## G6.2 R10 Plattformübergreifende CI-Korrekturen – in Main integriert über PR #263 (Merge `4e56d56c`, 18.12.2026)

Korrekturabschluss (`codex/glide-14-g62-workspace-integration`, System **V1.138.4**, Glide Shell **0.21.2** [`SHELL_COMPAT_SINCE = "0.6.2"`], App **1.3.1**, Glide Bento **0.10.2** [`0` Python-Diff] und Formate **27/2/2/2** unverändert):
- **R10.1 / R10.2 – Canvas-`<Map>`-Wiederherstellung unter X11/Xvfb (`src/glide/glide_shell/workspaces.py`, Shell 0.21.2):** Tk's `CanvasEventProc` (`tkCanvas.c`) entmappt eingebettete Fenster bei `UnmapNotify`, besitzt im Gegensatz zu `pack`/`grid`/`place` aber keinen `MapNotify`-Handler; beim erneuten Einblenden der Seitenleiste in identischer Breite (`expanded → sidebar=False → expanded` bzw. `compact_window`) blieb `sidebar_nav` unter X11/Xvfb unmapped (`winfo_ismapped() == 0`). `WorkspaceHost` bindet nun `<Map>` auf `sidebar_canvas` (`_restore_nav_map`), konfiguriert `_nav_window` sowie `scrollregion` deterministisch neu und stellt damit die vollständige Sichtbarkeitskette bis zu den Fachwidgets wieder her.
- **R10.4 – Schutz der Seitenleisten-Scrollposition bei Hintergrund-Neuaufbau (`src/glide/app.pyw`):** `ListApp._update_sidebar_list()` sichert vor dem Neuaufbau die Scrollposition (`yview()[0]`) aller Seitenleistenbäume sowie den Sichtbarkeitszustand der zuletzt angezeigten aktiven Zeile (`_revealed_sidebar_row`) und reicht `preserve_offscreen` an `reveal_sidebar_row()` weiter, sodass ein Hintergrund-`reminder_tick()` eine manuell oder per `see()` gescrollte andere Zeile bei unveränderter aktiver Ansicht nicht mehr aus dem Sichtbereich reißt (`test_aufraeumen330.py:197` unter Windows). Zusätzlich begrenzt `sidebar_tree_row_budget()` die verfügbare Höhe auf die sichtbare `sidebar_canvas`-Viewporthöhe.
- **R10.3 / R10.5 – Test-Fokusführung nach Fensterstart und Kompaktmodus-Repositionierung (`tests/integration/test_g62_workspace_integration.py`):** In `test_17` (Variante B, Linux/Xvfb ohne Window Manager) und `test_16` (R08, Windows PR) wird vor synthetischen Tastaturereignissen bzw. der strengen `focus_get()`-Prüfung explizit `focus_force()` gesetzt (da unter Xvfb durch `compact_geometry()` das Verlassen des Mauszeigers ein `LeaveNotify`-Defokussieren auf `PointerRoot` auslöst und unter Win32 ohne `focus_force()` kein OS-Vordergrundfokus garantiert ist). Produktive Fokusrückgabe (`focus_set()`) und Variante B bleiben unverändert.
- **Prüfungen:** `T393` (`test_shell_seitenleiste.py`), `T407` (`test_g62_workspace_integration.py`, `23/23` inkl. neuem `test_19`), `test_aufraeumen330.py`, `test_sidebar_teil04.py`, `test_tempo33319.py`, `test_features330.py`, native Aqua-Vollprüfung und strenge CI-Grundstufe bestanden; erneute Remote-CI-Läufe (Linux x64 / Windows x64) stehen nach neuer Push-Freigabe aus.

## G6.2 R09 Startseitenmenü-Zweier-Tupel-Vertrag – lokaler Entwicklungsschnitt (18.12.2026)

Korrekturabschluss (`codex/glide-14-g62-workspace-integration`, System **V1.138.3**, App **1.3.1**, Glide Shell **0.21.1** [`0` Python-Diff] und Glide Bento **0.10.2** [`0` Python-Diff] unverändert):
- **R09 – Vertragswiederherstellung in `ListApp.home_more_actions()` (`src/glide/app.pyw`):** In `a18e9c23` war der Eintrag `Einstellungen` im Startseiten-„Weitere“-Menü versehentlich von einem Zweier-Tupel auf ein Dreier-Tupel mit `self.accel(",")` erweitert worden (`show_home_more_menu()` entpackt `for beschriftung, befehl in eintraege:` → `ValueError: too many values to unpack (expected 2, got 3)`). Die versehentliche Accelerator-Ergänzung wurde ausschließlich in `home_more_actions()` entfernt; der Zweier-Tupel-Vertrag `(beschriftung, befehl)` gilt wieder für alle Einträge. `menubar_structure()` (einschließlich `self.accel(",")`), globale Kürzel `<Control-comma>`/`<Command-comma>` und macOS `::tk::mac::ShowPreferences` bleiben unverändert erhalten.
- **Prüfungen & Verbraucherabsicherung:** Alle Verbraucher von `home_more_actions()` (`show_home_more_menu()` in `app.pyw` und `test_features325.py`) geprüft; `test_features325.py` sichert den Zweier-Tupel-Vertrag nun explizit ab. `T407` (`test_g62_workspace_integration.py`, `test_18_r09_startseite_weitere_menue_zwei_tupel_und_einstellungen`) öffnet das produktive Startseiten-„Weitere“-Menü in DE und EN über den realen Startseitenknopf, prüft Aufbau und Inhalt aller Einträge, führt „Einstellungen“/„Settings“ aus (`SettingsDialog`), prüft `errs == []` und verifiziert den unveränderten Erhalt von Menüleisten-Accelerator, `Cmd/Strg+,` sowie `::tk::mac::ShowPreferences`. Vollständige native Aqua-Prüfung und strenge CI-Grundstufe erneut bestanden.

## G6.2 Finaler Abschluss (Variante B, D113) – lokaler Entwicklungsschnitt (18.12.2026)

Variante B (`codex/glide-14-g62-workspace-integration`, System **V1.138.2**, App **1.3.1**, Glide Shell **0.21.1** [`0` Python-Diff] und Glide Bento **0.10.2** [`0` Python-Diff] unverändert):
- **Entfernung des redundanten Kopf-Einstellungsknopfs (`ListApp.settings_button`):** Gemäß Inhaberfreigabe für Variante B und D113 entfällt `ListApp.settings_button` inklusive ungenutztem Locale-Schlüssel `ui.create_ui.settings_design_profile_and` (`de.json`/`en.json`); `pack_header_controls()` hält den jeweils äußersten rechten Kopfknopf bündig auf der rechten Flucht, und die D113-Ausnahme ist geschlossen. Der R08-Dreifachumschalter (`sidebar_toggle_button`) bleibt unverändert.
- **Vollständige Einstellungszugänge, Barrierefreiheit & Kürzel:** Einstellungen bleiben erreichbar über die feste D113-Fußzeile (erweitert mit Beschriftung, kompakt als zentriertes Zahnrad mit Hinweis) samt `core_accessibility`-Bindung in `sidebar_host.py` (`_sync_settings_button_accessibility`), das Anwendungsmenü (`Bearbeiten › Einstellungen` / `Edit › Settings`), das macOS-App-Menü (`::tk::mac::ShowPreferences`), das globale Kürzel `Cmd/Strg+,` (`<Command-comma>`/`<Control-comma>` inklusive Tastenkürzeldialog), das Überlaufmenü im Minimal-Header sowie die Aktionsauswahl im Hauptfenster-Kompaktmodus.
- **Prüfungen:** Angepasste Integrationstests (`test_features324`, `test_glide`, `test_logo3370`, `test_rueckmeldung330`) sowie der erweiterte `T407` (`test_17` mit echten Bedienereignissen auf allen Einstellungswegen, Kopfgeometrie, Fokus, A11y, DE/EN, Light/Dark und Neustart-Persistenz) unter nativem Aqua-Tk bestanden.

## G6.2 Abschluss-Nachlauf R08 & Performance – lokaler Entwicklungsschnitt (17.12.2026)

Variante A (`codex/glide-14-g62-workspace-integration`, System **V1.138.1**, Glide Shell **0.21.1** [`SHELL_COMPAT_SINCE = "0.6.2"`], Glide Bento **0.10.2** und App **1.3.1** unverändert):
- **R08 – Produktiver D113-Dreifach-Umschalter:** `ListApp.sidebar_toggle_button` (`src/glide/app.pyw`) ist jetzt direkt an `ListAppWorkspaceController.toggle` / `toggle_tooltip` angebunden (`expanded → compact → hidden → expanded`), bleibt in allen drei Zuständen sichtbar und aktualisiert den dynamischen Tooltip sowie den Barrierefreiheits-Namen je nach nächstem Schritt in DE (`Leiste verschmälern` / `Leiste ausblenden` / `Leiste einblenden`) und EN (`Narrow sidebar` / `Hide sidebar` / `Show sidebar`, neue Keys in `de.json`/`en.json`). Die separate Sichtbarkeitsaktion `ListApp.toggle_sidebar()` (`Ansicht › Seitenleiste`, `sidebar_narrow=True`-Erhalt) und `toggle_sidebar_narrow()` bleiben vollständig erhalten.
- **Performance & Frame-Flattening (`glide_shell/workspaces.py` 0.21.1 & `sidebar_host.py` M163):** `WorkspaceHost` verzichtet bei `show_actionbar=False` und `show_status=False` auf den leeren `rechts`-Zwischencontainer (`_build_right_area()`), und `mount_listapp_workspace_host()` nutzt `host.area` direkt als `_workspace_pane`; `_sync_toggle_button()` cacht den Button-/Tooltip-Zustand bis zum nächsten Zustands- oder Theme-/Sprachwechsel. Damit sinken die 30 Seitenleistenwechsel von `6814,554 ms` (kalt `cc46e010`) auf `5660,266 ms` (`measure_g62_baseline.py` kalt) bzw. `4711,494 ms` Median im 3-Runden-Warmvergleich (`+12,86 %` bzw. `+17,89 ms/Toggle` gegenüber `4174,808 ms` vor Integration).
- **Prüfungen & D113-Kopfprüfung:** `T393`, `T406` und `T407` (`test_16_r08_produktiver_kopfschalter_dreifachzyklus_und_tooltips`) auf realen Klicks und Live-DE/EN-Wechsel erweitert; bestehender Kopf-Einstellungs-/Theme-Umschaltbefund nach D113 explizit im QA-Bericht dokumentiert (ohne unautorisierte Funktionsentfernung).

## G6.2 Produktive `ListApp`-Workspace-Integration – lokaler Entwicklungsschnitt (17.12.2026)

Nach Inhaberbestätigung der macOS-Abnahme (alle 6 Bereiche) und Windows-A10-Abnahme von `main` (`e7705836`) sowie ausdrücklicher Inhaberfreigabe auf Basis von `735bf214` (Variante A, `codex/glide-14-g62-workspace-integration`, System **V1.138**, Glide Shell **0.21.0** und Glide Bento **0.10.2** unverändert, App **1.3.1** und Formate **27/2/2/2** unverändert):
- **Produktiver Host-Adapter (`src/glide/sidebar_host.py`, M163):** Ergänzt um `ListAppWorkspaceController` und `mount_listapp_workspace_host(app, translate=...)` (dynamischer Zugriff auf `app.settings`, zentrale Kopplung aller Bedienwege an `WorkspaceHost`, `SidebarStateBridge` und `set_sidebar_suppressed()`, `_sync_insets` mit `winfo_manager() == "pack"`-Schutz, `ScrollRouter`-Nutzung am Hauptfenster ohne parallele Widget-Bäume).
- **Produktive Einbindung (`src/glide/app.pyw`):** `ListApp.create_ui()` montiert die bestehende erweiterte Navigation (`sidebar_frame`) und kompakte Symbolleiste (`sidebar_rail`) über `mount_listapp_workspace_host`, verankert `header_card`/`header_controls`/`reminder_status`/`main_area` in `workspace_pane` (ohne doppelte `HeaderCard`/`ActionBar`/`StatusBar`), delegiert `_apply_sidebar_visibility()`, `toggle_sidebar()`, `toggle_sidebar_narrow()`, `refresh_sidebar_locale()`, `apply_theme()` sowie `_close_after_confirmation()` und entfernt die früheren doppelten `RoundedContainer`-Hüllen der Seitenleiste (`-42` Nettozeilen).
- **Prüfungen & Manifest:** `test_oberflaeche33321.py` und `test_arbeitsmodi.py` an die gemeinsame `SidebarSurface`-Struktur (`sidebar_rail` im Kompaktzustand; abgerechnete sichtbare `sidebar_scrollbar`-Breite im `860×700`-Showcase) angepasst; `test_g62_workspace_integration.py` (T407) um direkte Prüfungen auf die tatsächlich integrierte `ListApp` (Menü, Dreifach-Umschalter, R01–R07, Speicherfehler-Rollback, `settings`-Neuzuweisung, Sprachwechsel, Kompaktmodus, `SettingsView`-Footer, Neustart und sauberes Beenden) erweitert; `GLIDE_INTEGRATION_MANIFEST.json` setzt `workspace.status = "integrated"`.

## G6.2 Abschluss-Regression R06–R07 – lokaler Entwicklungsschnitt (17.12.2026)

Variante A (`codex/glide-14-g62-workspace-integration`, System V1.137, Glide Shell **0.21.0**):
- **R06:** `WorkspaceHost` erhält das additive API `set_sidebar_suppressed(suppressed)` und integriert die vorübergehende Seitenleistenunterdrückung zentral in `sidebar_applies()`/`_apply_sidebar()`, `_on_resize()`, `set_theme()` und `set_labels()`. `G62WorkspacePrototype` delegiert `set_compact_window()` direkt an `host.set_sidebar_suppressed()` statt nachgelagerte Schutzmethoden zu pflegen; `host.show(...)` im Kompaktmodus belässt die Seitenleiste ausgeblendet und erhält Nutzerpräferenz und Persistenz unverändert.
- **R07:** `ScrollRouter` installiert ein eigenes Pre-Class-Bindtag vor nativen Klassenbindungen (`Text`, `Listbox`, `Treeview`), prüft `yview()` bereits unmittelbar vor der nativen Klassenbindung und reicht erst ein Folgeereignis an der bereits erreichten Grenze an den äußeren Scrollbereich weiter; ein einzelnes Radereignis vor der Grenze bewegt ausschließlich das innere Widget. Saubere Bereinigung in `close()`.
- **Prüfung & Gate:** Neue Rot-/Grün-Gegenproben in `T393` (`test_shell_seitenleiste.py`) und `T407` (`test_g62_workspace_integration.py`). Persönliche M1-Sichtabnahme und Inhaberfreigabe bleiben offen; `src/glide/app.pyw` bleibt unberührt.

## G6.2 Review-Nachlauf R01–R05 – lokaler Entwicklungsschnitt (17.12.2026)

Variante A (`codex/glide-14-g62-workspace-integration`, System V1.136.1, Glide Shell **0.20.1**):
- **R01:** `WorkspaceHost` verfolgt den dargestellten Navigationszustand (`_nav_state`), sodass externe Navigation beim Rückwechsel aus `Workspace(sidebar=False)`, `compact_window` oder Theme-/Sprachwechseln zuverlässig wieder sichtbar wird (`expanded` und `compact`).
- **R02:** `WorkspaceHost.set_sidebar_state()` führt `on_sidebar_state` transaktional vor der Zustandsänderung aus (`False`/Ausnahme belässt Zustand unverändert); `G62WorkspacePrototype` verdrahtet `host.on_sidebar_state` und optionale `bind_shortcuts`, sodass `ShellButton`, `host.toggle_sidebar()`, `proto.toggle()`, `toggle_visibility()`, `toggle_narrow()` und Tastaturkürzel denselben Speichervertrag nutzen.
- **R03:** `ScrollRouter` wertet tatsächliche Widget-`bindtags()` in Tk-Reihenfolge aus (kein Verschlucken an Kindern/Nachfahren ohne geerbtes Eltern-Tag, kein Doppel-Scroll bei expliziten Bindtags mit/ohne `"break"`), schützt vertikales vs. horizontales `<TouchpadScroll>` und reicht an Rändern nativer Widgets korrekt weiter.
- **R04:** `SidebarStateBridge` bewahrt `sidebar_narrow` beim Ausblenden (`settings_for_state("hidden", current_settings=...)`) und trennt die Sichtbarkeitsaktion (`toggle_visibility_target`) sauber vom Dreifach-Umschalter.
- **R05 & M1:** `test_g62_workspace_integration.py` (T407) in `tests/tools/pruefen.py` (`SUITEN`, 136 Suiten) registriert; alle 5 Main-CI-Workflows grün bestätigt (`50009168167`, `50009168200`, `50009168247`, `50009623408`, `50009167003`). Sichtabnahme & Inhaberfreigabe offen; `src/glide/app.pyw` bleibt unberührt.

## G6.2 Workspace- & Seitenleistenintegration – lokaler Entwicklungsschnitt (17.12.2026)

Variante A (D113, `codex/glide-14-g62-workspace-integration`):
- **Glide Shell 0.20.0** (`SHELL_COMPAT_SINCE = "0.6.2"` unverändert): `WorkspaceHost` (`glide_shell/workspaces.py`) erhält rückwärtskompatible optionale Schlüsselwortargumente `navigation_factory=None`, `show_actionbar=True`, `show_status=True` sowie `set_labels()`. Externe Navigationswidgets bleiben über Zustands-, Theme-, Sprach- und Resize-Wechsel erhalten; `ScrollRouter` schützt nicht-toplevel Vorfahren mit eigener Radbindung vor doppeltem Scrollen.
- **Glide Adapter (`sidebar_host.py`, M163):** `SidebarStateBridge` bildet `sidebar_visible`/`sidebar_narrow` verlustfrei mit atomarem Rollback bei Speicherfehler ab (ohne neues persistentes Feld), `GlideNavigationAdapter` hält erweiterte und kompakte Fachinhalte ohne Widget-Zerstörung, `G62WorkspacePrototype` kapselt den D113-Zustandsvertrag.
- **Gating:** Da das M1-Tor (`50009168200`, `50009623408` und Inhaberabnahme) offen ist, bleibt `src/glide/app.pyw` unberührt; die produktive Umschaltung erfolgt erst nach M1-Abschluss.
- **System & Tests:** `GLIDE_SYSTEM_VERSION` `1.136`; neue Tests `T406` (`test_sidebar_host.py`) und `T407` (`test_g62_workspace_integration.py`, 14 Gegenproben unter nativem Aqua-Tk); `Bento 0.10.2`, `App 1.3.1` und Formate `27/2/2/2` unverändert.

## D104 Runtime-Integration (16.12.2026)

Entwicklungsstand: isolierte Aqua-QA-Runtime,
CPython-3.14.11-Quellpin und Runtime-Regressionsschutz.
Regulaerer und gepinnter SIGTERM-Vertrag getrennt.
CI- und Runtime-Tests erweitert; Checkpoint-Protokoll
plattformneutral korrigiert.

Systemregister V1.135. Keine neue Produktfunktion,
kein App-, Shell-, Bento- oder Datenformatwechsel.
Vollqualifizierung und Freigabe offen.
Lokale Dokumentations-, Skill- und Integritätskonsolidierung (ohne Produktcode-, Framework-Byte-, Versions- oder Datenformatänderung): aktive Standzeilen, Manifest-Provenienz (`GLIDE_INTEGRATION_MANIFEST.json`), Werkzeug- und Architekturregister sowie DE/EN-Übersichtsbezüge mit der Codebasis abgeglichen; siehe [QA-Bericht](docs/07_QA_BERICHT.md#lokale-konsolidierungs--und-integritätsprüfung-16122026) und [D104 Runtime-Integration](docs/07_QA_BERICHT.md#d104-runtime-integration-16122026).

## FW09/Ecosystem – lokaler D104-Kandidat (15.12.2026)

D104: Unterzeilentexte der gemeinsamen Kopfkarte verwenden die Kartenfarbe; synthetische Pinnwand-Tastaturereignisse setzen ein aktives Testfenster voraus. Produktivlogik der Pinnwand unverändert. Neue native Gegenproben und offizielle Vollqualifizierung offen.

Bento 0.10.2: Einstellungs-Scrollbereiche bereinigen Tcl-Destroy-Bindungen im eigenen Rückruf statt vor deren Dispatch. Kein API- oder Formatwechsel; Regression T402 erweitert. Die frühere native Rot-/Grün-Gegenprobe steht im [QA-Bericht](docs/07_QA_BERICHT.md).

Glide Shell 0.19.1, Glide Bento 0.10.2 (Mindest-Shell 0.19.1), System V1.134.2, Softwarekatalog 2026.12.15. App 1.3.1 und persistente Formate 27/2/2/2 bleiben unverändert. Statische Aktionsbeschriftungen ohne Auslassungspunkte; funktionale Kürzung und Benutzerdaten bleiben geschützt. Fensterwegtest mit expliziter Menüinventur und direkter Ordneranlage; Bento-Lifecycle-Korrektur lokal gezielt qualifiziert. Neu versionierter Gesamtstand noch nicht vollqualifiziert. Entwicklungsstand, kein freigegebener Pin. Git-Blob-Checkpoint, volle CI, Owner-Freigabe und getrennte Host-Übernahmen bleiben erforderlich.

Stand 04.12.2026: Die Versionen 3.51.0 bis 3.33.18 sind am 14.11.2026 nach der Regel „sieben neueste ausführlich“ auf je eine Tabellenzeile gekürzt; ausführliche Einträge und die Nachträge vom 08./09.11.2026 trägt Git.


## 1.3.1 – Unveröffentlicht (Entwicklungskandidat, 09.12.2026)

- **FW09 Feldnorm (14.12.2026):** gemeinsame Standardfeldhöhe und Textinnenrand, Windows-Menüflächenrolle und reguläre Aktionskartenränder; appweite Restinventur und Sichtabnahme offen.

- **Visueller FW09-Nachtrag (14.12.2026):** Einstellungen als Kartenkomposition mit linksbündiger Suche, unterem Formularabstand und Host-Auswahlfarben. Sichtabnahme und Versionspflege offen.

- **UI-Nachtrag (14.12.2026):** Einstellungssuche auf Karten-Eingabeachse; kompakte Galerie-Kategorieauswahl auf gleicher Höhe wie Suchfeld. Separater lokaler Kandidat, keine Framework-Freigabe.

- **FW01–FW07 (14.12.2026, Shell 0.19.0, Bento 0.10.0, System V1.134):** Gemeinsame Flächengeometrie, kontrastabhängige Fokusrahmen, SidebarSurface, Navigation und Einstellungen. Additive API, keine App- oder Datenformatänderung. Native Galerie unter Windows lokal bestanden; offizieller Checkpoint-Integrationstest bestanden. Plattform-Vollmatrix, reproduzierbarer Commit-Export, Sichtabnahme, Paketnachweis und Freigabe offen. Galerie-Vorführbreite fixiert; Regression für verschachtelte Portfolioansicht und Rückwechsel ergänzt. PR #260: CI 1073 auf `2d922120` scheiterte an WA-50/T322 (31 zusätzliche App-/ListApp-Zeilen, eine zusätzliche Methode über 50 Zeilen). Tk-freie Galeriemetadaten, Auswahloptionen und Stapelreihenfolge aus ListApp nach `component_gallery.py` ausgelagert; Canvas-Vorführbreite und Framework-API unverändert. Lokale Rot-/Grün-Gegenprobe, Galerie-Unit und native Windows-Galerie, Lieferabgleich, Stand- und Systemprüfung bestanden. Vollständige Grundstufe/Vollmatrix des neuen Stands, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe offen. FW09 WA-50-Nachlauf (14.12.2026): Die erste lokale Grundstufe nach der Auslagerung erreichte 1733 Fachlogik-Unit-Tests und scheiterte an zwei veralteten Sollwerttests in `test_shell_konformitaet.Versionen`. Die drei expliziten Paketwerte auf Shell 0.19.0, Bento 0.10.0 und Shell-Mindestversion 0.19.0 nachgezogen; die alten und neuen Assertions lokal als Rot-/Grün-Gegenprobe geprüft. Versionsnummern, Framework-Bytes, WA-50-Grenzen, Nutzerdaten und Produktfunktionen unverändert. Vollständige Grundstufe des neuen Kandidaten, Remote-Vollmatrix, neuer Commit-Checkpoint, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe bleiben getrennte Gates. Nachweis 14.12.2026: Die vollständige lokale CI-Grundstufe unter Windows/Python 3.14.7 bestand mit Exitcode 0 einschließlich Werkzeugtests, Fachlogik mit und ohne Systemzeitzonen, statischer Analysen, Tk-Startprobe und strengem bytegleichem Lieferstand. Die zwei Python-3.11-Importproben waren im separaten Konformitätslauf mangels Interpreter übersprungen; die Remote-Vollmatrix, Referenz-Mac-Vollprüfung, neuer Git-Blob-Checkpoint, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe bleiben offen. Historischer Git-Blob-Checkpoint `b973ec1b3f446fdf0d357443f31b5d0a2714e046e96a3d2281ccad1646bc2255` aus `2d922120` war reproduzierbar, ist aber kein Freigabepin; nach neuem Quellcommit erneut erzeugen.

- **Dependency-Pflege (14.12.2026):** PyInstaller-Hooks 2026.11 und pypdf 7.3.1; Build-Pins und macOS-Lizenzmanifest synchronisiert. Original-Lizenzbelege und Paket-Hashes abgeglichen. App-, Framework- und Datenformatversionen unverändert. PDF-Produktionsfreigabe bleibt blockiert.

- **E07B-Recovery (14.12.2026, Bento 0.9.1, System V1.133.2):** Bento liest native Tk-Abstände für Einstellungsnavigation und Textumbrüche in Pixeln. Das behebt einen Aqua-Rückruffehler im gemeinsamen Einstellungsdialog. Der [QA-Bericht](docs/07_QA_BERICHT.md#e07b-aqua-korrektur) führt den Korrekturkandidaten und seine Freigabeschritte.

- **Oeffentliche Dokumentationspflege (14.12.2026):** DE/EN-Projekt-READMEs, Lieferreferenzen, Probedaten und Benutzerhandbuch konsolidiert. Automatische Pruefung der oeffentlichen Framework-Standzeilen und Lieferreferenzen ergaenzt. Keine Produkt- oder Versionsaenderung.

- **D115 (13.12.2026, System V1.133.1):** Linksbündige UI-Typografie, gemeinsame Textachsen und gleiche Referenzwerte je Abstandsrolle gelten für alle Hosts. Symbol-Audit und M2-Bereitschaft dokumentiert. Die produktive Durchsetzung folgt in M3/04. D116 plant ein Standardsymbol je gewöhnlichem Glide-Objekttyp als eigenen Folgeauftrag.

- **D114/G6.3:** Glide nutzt im regulären Einstellungsdialog gemeinsame Bento-Karten und einen kategorienübergreifenden Entwurf. Suche und Fehlerfokus führen zum zugehörigen Feld. Die Funktionen und Format-2-Einstellungen bleiben im bestehenden Speicherpfad. System V1.133.0, Shell 0.18.0 und Bento 0.9.0.
- **G6.3 CI-Nachlauf (13.12.2026):** T125 bedient die Bereichsschalter und den Speicherknopf im produktiven Einstellungsdialog. Der Test meldet Rückruffehler aus dem modalen Dialog direkt und prüft das Wiedereinblenden ebenfalls über die Oberfläche.
- **macOS-Entwicklungsvorstufe:** Die Dateiliste von `baue_app.py` enthält die fehlenden Einstellungen-, Lizenz- und Sprachdateien aus Shell und Bento. Der Paketierungstest prüft die Liste plattformübergreifend.
- **G6.3 Designautomatik:** Der Dialog behält beim ersten Öffnen das für das aktuelle Design abgeleitete Hell-Dunkel-Paar im Entwurf. Nach Abbruch stellt er beim Wiederöffnen den gespeicherten Zustand wieder her und leitet das Paar bei Bedarf erneut ab.

- **D114/G6.1 und D104 (12.12.2026, System V1.132.0):** Glide klassifiziert seine persönlichen Einstellungen, bereitet die skalare Registrierung vor und prüft Renderer-, Aktions- und Datenkompatibilität (M160/T400). Der Katalog holt die Versionierung der bereits integrierten Erweiterungen seit G3 nach.
- **Speicherfehlermeldung (12.12.2026):** Scheitert eine Änderung mit `rollback_failed=True`, nennt die Meldung nicht mehr pauschal die Datensperre, wenn kein konkretes Speicherergebnis vorliegt. Sie unterscheidet allgemeinen Speicherfehler, unbekannte Ursache, geprüfte Sperre, verlorene Sperre (schreibgeschützt) und Bestandswächter und bestätigt „Der vorherige Datenstand wurde wiederhergestellt“ nur, wenn die Rücknahme tatsächlich gelang (`save_result.failure_message`, `save_result.rollback`; DE/EN). Sperr- und Fail-close-Verhalten unverändert. Keine Versionsänderung.
- **WA-62 Nachtrag (11.12.2026), Lieferparität und Auswahl-Performance:** Gestaute `<<TreeviewSelect>>`-Ereignisse nach Sammelaktionen laufen gebündelt (`task_selection.schedule_sync`, `schedule_row_actions`), die Wartezeit nach 600 markierten Zeilen sank von 9,5 s auf 116 ms; `messung_auswahl.py` hat `--timeout`. `abgleich_07.py` lieferte `glide_shell/licensing.py`, `glide_shell/SETTINGS_TEXTS.json`, `glide_bento/settings_view.py` und `glide_bento/license_view.py` (G1–G3) bisher nicht und prüft ungelistete Laufzeitdateien jetzt. Keine Versionsänderung.
- **WA-62 Mehrfachauswahl, erstes Paket:** Die Auswahlleiste zeigt Anzahl, Einplanen und „Auswahl aufheben“; weitere Aktionen weichen bei schmaler Spalte in den Überlauf „…“. Gemeinsames Einplanen in Liste und Tabelle prüft vor dem Schreiben Liste, Sichtbarkeit und Eignung der Auswahl, schreibt in einer Transaktion mit einem Rückgängig-Schritt und meldet bei Speicherfehler keinen Erfolg. Eingeklappte oder gelöschte Zeilen bleiben bei Auswahl, Bereichsauswahl und Wiederherstellung nach dem Neuzeichnen außen vor (`task_selection.py`, T392).
- **D114 Premium-Grundlage G3 (Shell 0.17.0, Bento 0.8.0, System V1.131.0):** Neues Shell-Modul `licensing` (Offline-Lizenzdokument `glide-license` v1, Stufen, `Entitlements` mit `is_entitled`/`require`, Uhrabweichung, isolierte Entwicklungslizenzen; ohne eigene Kryptografie, Prüfer vom Host) und Bento-Lizenzseite `license_view` ohne Kauf- oder Preisbehauptung; `SettingsView.refresh`. Keine bestehende Funktion gesperrt. Neue Prüfungen T397/T398.
- **D114 Produktidentität in den Einstellungen G2 (Bento 0.7.0, System V1.130.0):** `settings_view.product_pages` liefert „Über diese App“ (ohne doppelte Produktfamilie, optional Open-Source-Komponenten aus Host-Angaben) und „Weitere Projekte“ (alle Katalogprodukte, aktuelle App markiert) für den unteren Einstellungsblock; offline, Links nur nach Klick. `ProductAboutView` erhält `include_family` und `components` (Standard unverändert). „Standard wiederherstellen“ ist bei Kategorien ohne Einstellungen deaktiviert. Neue Prüfung T396.
- **D114 Gemeinsame Einstellungsarchitektur G1 (Shell 0.16.0, Bento 0.6.0, System V1.129.0):** `settings_registry` beschreibt Kategorien (gemeinsames Zielmodell mit zehn Kategorien, DE/EN aus `SETTINGS_TEXTS.json`, unterer Block Lizenz/Über/Weitere Projekte), Karten, Sichtbarkeit, Feature-IDs und Host-Validierung; `SettingsDraft` hält ungespeicherte Änderungen über Kategoriewechsel und speichert nur über den Host; `SettingsNavigation` und lokale Suche. Neue Bento-Oberfläche `settings_view.SettingsView` mit fester Kategorienavigation, Bento-Karten, Suche, Speichern/Verwerfen/Standard und Lizenzhaken ohne Sperre im Normalfall. Galerie `bento.viz.settings-view`, Tests T394/T395. Bestehende Aufrufer unverändert; Glide-App, STEPS und Chess & Chains übernehmen erst über einen neuen Checkpoint.
- **Shell 0.15.1 (System V1.128.1):** `Workspace.sidebar=False` blendet die Shell-Leiste für Arbeitsbereiche mit eigenem Seitenfeld aus (Referenzhost Chess & Chains), ohne die gespeicherte Wahl zu ändern. Umschalter und `set_sidebar_state` sind dort wirkungslos (Umschalter deaktiviert); der Fokus wandert beim Wechsel aus der Leiste.
- **D113 Gemeinsame Seitenleiste (Shell 0.15.0, System V1.128.0):** `WorkspaceHost` führt einen Umschalter Erweitert → Kompakt → Ausgeblendet, der auch bei ausgeblendeter Leiste erreichbar bleibt, mit zustandsabhängigem Hinweis, fester Einstellungs-Fußzeile, scrollbarem Navigationsbereich und responsiver Verschmälerung ohne Speicherung; `migrate_sidebar_state` übernimmt `sidebar_visible`/`sidebar_narrow`. `ScrollRouter` routet Mausrad und Trackpad über das Toplevel-Bindtag. `ShellButton` malt Ecken und Ruhefläche in der Farbe seines tatsächlichen Trägers statt fest in der Kartenfarbe. Glides eigene Oberfläche übernimmt den Vertrag erst in Phase F (T393).

- Die globale Schnellsuche fasst Befehle wieder unter „Aktionen“ bzw. „Actions“ zusammen. Die Suche mit `>` verwendet die Kategorien des Befehlskatalogs (System V1.127.3).

- Unverknüpfte Erwähnungen lassen sich wieder mit ihrem geprüften Ziel verbinden.

- Shell 0.14.3 repariert die Wiederaufnahme des SIGTERM-Handlers nach abgebrochenem Schließen und die Wiederherstellung vorheriger Handler nach erneuter Installation.

- **D110 / #233 Externes `SIGTERM` (Shell 0.14.2, System V1.127.1):** `glide_shell.app_host.install_signal_shutdown` registriert nach dem Aufbau von `tk.Tk()` (macOS Aqua Tk überschreibt vorher gesetzte `SIGTERM`-Handler) einen leichtgewichtigen Signalhandler ohne Tk-Aufrufe (`threading.Event`), übergibt das Beenden geordnet auf den Tk-Hauptthread (`on_close`/`host.shutdown`), stellt bei wiederholtem `SIGTERM` `SIG_DFL` wieder her und lässt `SIGKILL`-Wiederanlaufmarker unangetastet (`T391`).
- **Knowledge Experience (P04/P06, System V1.127):**
  - Verweise auf Kapitel (`glide://list/<id>#<Anker>`) bleiben beim Speichern, im Fundorte-Dialog und beim Remapping erhalten; die Nebenansicht springt direkt zum verknüpften Kapitel.
  - Eingebettete Live-Listen unterstützen `Strg/Cmd+C` auf der ausgewählten Live-Aufgabe und blockieren `Strg/Cmd+X/V/A` sowie `Entf`/`Rücktaste` gegen versteckte Änderungen oder den Hinweis „Zuerst einen Punkt auswählen.“; Bearbeiten-Menü-Aufrufe und `Strg/Cmd+A` im Seiteneditor wirken nur im Editor.
  - Die globale Schnellsuche (`Strg/Cmd+O`, auf Seiten/Notizen auch `Strg/Cmd+F`) durchsucht zusätzlich Kapitelüberschriften mit Anker, Dokumentmetadaten (ohne PDF-I/O) sowie ungespeicherte Textänderungen eines offenen Seiteneditors (ohne den Datenbestand zu verändern).
  - Rück- und Vorwärtsnavigation im Hauptbereich über `Cmd+[`/`Cmd+]` (macOS) bzw. `Strg+Alt+Links`/`Rechts` sowie über das Ansichtsmenü (`Zurück navigieren` / `Vorwärts navigieren`) zwischen Aufgaben, Seiten, Kapiteln und Ordnern.
- System V1.126.1 kalibriert die Linux-Gegenprobe für Hintergrundvorschauen in den kategorisierten Einstellungen.
- Shell 0.14.1 konsolidiert den D110-TaskQueue-Abbau und den gemeinsamen Kontrastvertrag für Kartenaktionen. Bento 0.5.7 und System V1.126.
- Beim Typwechsel zurück zur Aufgabe sind Planung und Wiederholung wieder erreichbar. Tests öffnen Erinnerung, Planung, Wiederholung, Anhänge und Eigenschaften über die sichtbaren Reiter.
- Separater Versionsschnitt auf 1.3.1 mit Python-Lieferabgleich. Aufgabenformat 27 und Checkpoint-Format 2 gelten weiter.
- Einstellungstest prüft alle vier Schriftgrößen nach Neustart und den Umbruch des jeweils sichtbaren Bereichs. Bei ungültiger Wochentagskapazität erhält das betroffene Feld den Fokus.
- Heute und die Sieben-Tage-Vorschau zeigen Aufwand, Kapazität und Fälligkeiten getrennt. Die Woche zeigt Fortschritt geplanter Aufgaben, Überplanung und direkte Planungseinstiege.
- Schnellerfassung zeigt das Kontextziel und die wirksame Fälligkeit. Chips sind per Tastatur entfernbar. Nicht gespeicherte Eingaben bleiben beim Wiederöffnen in derselben Sitzung erhalten.

## 1.3.0 – Unveröffentlicht (Entwicklungskandidat, Stand 08.12.2026)

- **Startseite (Aktive Projekte):** Projektzeilen zeigen zusätzlich das Verhältnis erledigter zu gesamten Aufgaben sowie vorhandene verknüpfte Wissensdokumente (DE/EN, ohne neue Fachlogik in `ListApp`); fehlender Übersetzungsschlüssel `button.open` ergänzt.
- **Prüfablauf (TLS-Fallback-Tests):** `test_pruefablauf.py` nutzt plattformunabhängige `Path`-Vergleiche und einen isolierten `certifi`-Mock für `branch='system_ca'`.
- Windows: Beim Abbruch der Einstellungen werden Fensterrahmen-Retries am registrierenden Hauptfenster entfernt; anschließendes Beenden scheitert nicht mehr an einem bereits gelöschten Tcl-Befehl.

- **Farbige Bento-Kacheln:** Haupt- und Nebenaktionen erhalten kontrastierende Flächen, Hover, Druckzustand und sichtbaren Tastaturfokus. Die Regel ist in der gemeinsamen Shell für Glide, STEPS und Chess & Chains verankert.

- **Schriftgröße (A11):** „Sehr groß“ ergänzt die drei bisherigen Stufen. Kopf, Textfelder und Knöpfe folgen derselben Host-Skalierung wie Shell- und Bento-Texte.
- **Startseite:** „Hier starten“ lässt Titel und Aktionen im selben Textbereich umbrechen. Aktive Projekte zeigen einen Fortschrittsbalken aus erledigten und offenen Aufgaben. Eine Woche ohne Fälligkeiten zeigt den direkten Einstieg in den Kalender.

- **Glide Shell 0.14.0 / D110 (System V1.123.1):** `TaskQueue.close()` meldet, ob alle Worker beendet sind. Neue Jobs und ausstehende Rückrufe werden nach Schließbeginn abgefangen, wartende und nicht zugestellte Jobs als abgebrochen markiert. `timeout` gilt für alle Worker zusammen, `shutdown_event` erlaubt kooperatives Beenden. Bento bleibt auf 0.5.6.
- **Datenintegrität:** Glide gibt geöffnete Sicherungsquellen auch bei Fehlern beim Aufsetzen des Lesestroms frei. KI-Änderungsvorschläge mit ungültiger Fälligkeit oder ungültigem Bearbeitungstag werden für die betroffene Aufgabe abgewiesen.
- **Über Glide und Schriftgrößen:** Der grafische Dialog nennt wieder MPL-2.0. Checkbox, Radio, Listbox und Scale beziehen ihre Schrift vom Glide-Schriftprovider.
- **Globales Abstands- & Bento-System (Bento 0.5.5, V1.121):** `BentoCard` wendet `header_gap` (8 px) genau einmal und reihenfolgeunabhängig an; Startseitenraster nutzt einheitlich 16 px horizontal und 12 px vertikal; redundanter 2-px-Zusatzrand an `main_area` sowie `pad_y=12` der Uhr-Kachel korrigiert.
- **Framework-Rückkopplung:** Shell 0.13.2 passt die HeaderCard an wachsenden und schrumpfenden Slotinhalt an. Bento 0.5.4 hält ersetzte und nachträglich gesetzte Kartenköpfe oberhalb ihres Inhalts.
- **Bento 0.5.3:** Aktionsknöpfe im Kartenkopf übernehmen Farbe und Schrift beim Themenwechsel, auch wenn dieselbe Karte weiterverwendet wird.
- **Heute:** Die Seitenleistenzahl wird ohne Sortierung berechnet. Reihenfolge und Abschnitte der Heute-Ansicht folgen weiterhin D14.
- **Shell 0.13.1:** Der Übernahmescan erkennt gültige Python-Quellen mit BOM oder Kodierungsdeklaration. Fehlende Shell-Namen und Syntaxfehler werden weiterhin gemeldet.
- **Framework-Werkzeug:** Checkpoint-Format 2 sortiert plattformgleich und weist unzulässige Versions- und Reihenfolgekombinationen ab. Historische Format-1-Kennungen bleiben prüfbar. Die CI prüft Shell und Bento mit Python 3.11.

- **Kontextpaket:** Glide prüft ausgewählte Anhänge anhand ihres Inhalts. Bei einer Änderung bleibt ein vorhandenes Zielpaket erhalten.
- **Kontextpaket mit Dateianhang unter Windows:** Der Export wies jede angehängte Datei als „während des Paketexports verändert“ ab, weil Windows für dieselbe Datei über Pfad und geöffnete Datei verschiedene Änderungszeiten (`st_ctime_ns`) meldet. Pfad und Datei werden jetzt über Gerät, Datei-ID, Größe und Änderungszeit verglichen; ausgetauschte oder während des Exports veränderte Dateien werden weiter abgewiesen, ohne ein Teilpaket zu hinterlassen. Keine Format- oder Versionsänderung.
- **Hover in der Seitenleiste nach Neuaufbau (06.12.2026):** Wurde die Seitenleiste neu aufgebaut, etwa nach einem Design- oder Schriftwechsel, blieb der Hover auf der zuletzt überfahrenen Zeile aus, bis die Maus eine andere Zeile erreichte. Der gemerkte Hover-Zustand gilt jetzt nur, solange die Zeile den Hover tatsächlich trägt. Behebt den sporadischen Linux-Befund „Hover fehlt“ in `seitenleistenabstand3504` (main nach #218); Regression im selben Testfall. Keine Format- oder Versionsänderung.
- **D112-Prüfnachlauf und E07-Provenienz 05.12.2026 (nur Dokumentation):** Zustand von PR #215 beim Merge und Endergebnis mit Joblinks; Ursache des Windows-Befunds im Kontextpaket aus der CPython-Quelle belegt (Dateikennung mit `st_ctime_ns`, unter Windows zwischen `os.lstat` und `os.fstat` verschieden; Produktkorrektur offen). Folgeprojektstand `8a63d166…` in E07A/E07B mit Byteprüfung aus Git-Blobs; Pflichtcheck-Vorschlag mit exakten Jobnamen; WA-50-Messung; DPI-Gegenprobe unter Linux. Keine Produkt-, Format- oder Versionsänderung.
- **Integrationsabschluss 05.12.2026 (nur Dokumentation):** Aktive Statusangaben führen 1.3.0 als Entwicklungskandidat auf Main; Übergabe mit Repository-Schutzbefund, Owner-Entscheidungen A–F und Abnahmevorbereitung der Phase III. `test_ki_arbeitsablauf` meldet einen abgefangenen Kontextpaket-Fehler jetzt mit Ursache statt mit fehlender Datei.
- **KI-Darstellungsprüfung, Nachlauf 05.12.2026 (T323/T325, ohne Produktänderung):** Die Ablesung liest bei umgebrochenen Langtexten Kopf- und Folgezeilen, verlangt den vollständigen Text als ganze Wörter und wartet den gesammelten Nachumbruch ab. Eine Gegenprobe ohne Tk erkennt fehlende oder veränderte Folgezeilen. Behebt den zeitabhängigen Windows-Befund „Hinweis für alle“.
- **D112/D32-Stabilisierung:** Glide berechnet die Kopfhöhe aus den gemessenen Titel- und Kennzahlenzeilen. Der überzählige Pixel bei Tk-Skalierungen um 1,387 entfällt. Suchrahmen und angedockte Werkzeuge behalten ihre vollständige Höhe.
- **Zeichnungswerkzeuge bei kleiner Fensterhöhe:** Palette und Status teilen den Bereich rechts neben der senkrechten Werkzeugspalte. So bleibt die Höhe für alle acht Werkzeuge verfügbar.
- **Rückmeldung in den Einstellungen:** Kompakte DE/EN-Auswahltexte bleiben auch in schmalen Dialogen lesbar. Ein Hinweis unter dem Feld erklärt die Modi.
- **Unified Header Card (D112; Glide-System V1.116, Shell 0.13.0):** Kopfidentität und vorhandene Such-/Werkzeugzeile liegen in Glides produktiver Oberfläche auf einer gemeinsamen strukturellen Shell-Kartenfläche. Kopf, Start-, Vorlagen- und Bibliothekskacheln verwenden dieselben globalen Innenabstände (18 × 15 px) genau einmal, auch im Kompaktmodus; Überschrift-Hintergründe folgen in Hell- und Dunkelthema der semantischen Kartenfläche. Optionale Slots bleiben ohne Inhalt raumlos; der Kompaktmodus bleibt einzeilig und erhält keine neue Suche. In der schmalen Heute-Suche bleibt „Suche löschen“ als kompaktes `×` bedienbar, mit vollständigem zugänglichem Namen und Tooltip; der aktive Listen-/Tabellen-/Pinnwandzustand wird nach Seitenwechseln synchronisiert. Angedockte Kopfknöpfe behalten bei schmalen Fenstern ihre vollständige Höhe über Aufgaben- und Werkzeugansichten hinweg. Das Suchfeld auf der Startseite hat dieselbe Höhe und Oberkante wie die Heute-Suche. Shell-Demo/Galerie, Bento-Flächenvertrag, Integrationsmanifest und Regressionstests führen die gemeinsame Formensprache weiter, ohne Shell-Bento-Abhängigkeit. Native visuelle Abnahme, Folgeprojektübernahme und plattformübergreifende Prüfmatrix bleiben offen. Der Kandidat verwendet weiterhin Aufgabenformat 27.
- **PR #212 – CI-Recovery ohne Produkt-/Versionswechsel:** Historische Startseiten-Kachelkennungen bleiben trotz der Owner-Kachel `start` stabil; DE/EN-Lokalisierung ist vollständig; PDF-Worker-Tests decken POSIX und Windows ohne Lockerung des Fail-close-Verhaltens ab; der macOS-Paketvertrag ordnet CPython `_posixshmem` explizit und eng der belegten Python-/PSF-Lizenz zu. Unbekannte native Dateien werden weiter abgewiesen. Integrationstests prüfen aktuelle Owner-UI-Verträge und warten begrenzt auf die Seitenübersicht, ohne die Layoutassertions zu entfernen. P08 bleibt BLOCKIERT.
- **Startseiten-Hero, Inhaberkorrektur 04.12.2026 (D111-Nachtrag):** „Hier starten“ füllt jetzt mit dem bestehenden Themenakzent die vollständige gerundete Bento-Kartenfläche; kein heller Außenrahmen mit inset Banner. `BentoCard.fill_key` gilt für Außenfläche und Innenbereiche samt Themewechsel. Regressionen T343/T199; zusätzliche menschliche macOS-Sichtabnahme bleibt offen. Glide Bento 0.5.2, System V1.115; App 1.2.1, Datenformat und Lieferstand unverändert.
- **Owner-Review Phase III – produktive Startseite und Identität:** Neue Hero-Kachel „Hier starten“ mit Themenakzent, Gismo, Schnellerfassung, erweiterter Eingabe und Tagesplanung; persönliche Startseitenkonfigurationen bleiben maßgeblich. Über-Glide zeigt jetzt Logo, persönliche Entstehungsgeschichte, Herz-Credits, GitHub/Webseite/Instagram und technische Verwaltungsaktionen in einer grafischen Struktur. Menüs, Kategorieneinstellungen und globale Ziellisten wurden in derselben Arbeitsrunde produktiv weitergeführt.
- **Owner-Review Phase III – Startfähigkeit, Navigation und Aufgabeninteraktion:** Der Showcase besitzt einen Finder-tauglichen macOS-`.command`-Starter mit robustem Python-Fund und sauberer Wiederherstellungs-Sitzung; beide Sprachfassungen bleiben mit dauerhaft bearbeitbaren Arbeitsständen getrennt. Das Mehr-Menü priorisiert Einstellungen. Labels, Vorlagen und Papierkorb liegen standardmäßig unter „Mehr anzeigen“ und behalten die aktuelle Ansicht beim Einklappen. Aufgabenzeilen setzen Griff, Checkbox und Nummer in dieser Reihenfolge; Dragging nutzt eine sichtbare Einfügemarke und die bestehenden Undo-/Redo-Wege. P08 und die PDF-Sperre bleiben unverändert.
- **Phase III, P08/Paketierung – CI-Lizenzvertrag:** Die durch den isolierten PDF-Prüfpfad gebündelte CPython-Erweiterung `_multiprocessing` ist ausdrücklich der bestehenden Python-/PSF-Lizenz zugeordnet. Unbekannte native Dateien bleiben weiterhin fail-closed; die PDF-Produktionssperre wird nicht verändert.
- **Phase III, Paket 09-C – Designsystem:** Die produktive Bento-Hostintegration bezieht jetzt auch kompakte Kartenabstände sowie kleine und Untertitel-Schriftrollen aus Glides zentralen Skalen. Die Standardmaße bleiben gleich; eine Regression prüft die tatsächliche Bento-Tokenauflösung. Glide-System V1.114; App 1.2.1, Datenformate, Shell und Bento unverändert.
- **Phase III, Paket 09-B – Dashboard Excellence:** Die Projektübersicht ergänzt abgeleitete Projektstatuswerte und eine konkrete nächste Aktion pro Projekt. Projekte auf der Startseite zeigen den nächsten relevanten Schritt, Statuszeilen und Wissensbestand bleiben aus derselben Projektauswertung aktualisiert. Keine persistierten Zusatzwerte, keine Datenformat- oder Framework-Version geändert.
- **Phase III, Paket 09 – Startseiten-Design Excellence:** Die produktiven Karten „Aktive Projekte“, „Schnellerfassung“ und „Wissensbereiche“ erhalten klarere Informationshierarchie und Hauptaktionen. Projektstatus und Wissensbestände kommen aus den bestehenden kanonischen Projektauswertungen; DE/EN-Texte und die Startseiten-Regressionen sind aktualisiert. App-, Daten-, Shell-, Bento- und Lieferstände bleiben unverändert.
- **Phase III, Paket 08 – KI-Arbeitsbereich (Glide-System V1.113):** Einheitliche flüchtige Projektion für Vorschau, Kopieren, Text-/Markdown-Export und Übergabe; abgewählte Quellen bleiben aus eingefrorenem Kontext ausgeschlossen. Explizite fehlende Dokumentversionen werden nicht ersetzt, doppelte Kontextquellen dedupliziert. Kontextpakete werden begrenzt und blockweise erstellt, mit sicheren Namen, Quelldateiprüfung, Prüfsummen der exportierten Bytes und Erhalt bestehender Ziele bei Fehlern. Vollständiges JSON-Backup und Grenzen heuristischer Sensitivitätserkennung sind im Dialog kenntlich; manuelle Vorschauänderungen aktualisieren Warnung und Umfangskennzahlen unmittelbar. Keine Datenformat-/App-/Shell-/Bento-Änderung; PDF-Produktionsfreigabe bleibt mangels Parser-Ressourcenisolation blockiert.
- **Phase III, P08-Schließung – isolierte PDF-Vorschau:** PDF-Texterschließung läuft über einen Spawn-Worker mit Ausgabe-, Seiten-, Größen-, Speicher-, CPU-, Kommunikations- und Zeitgrenzen sowie erzwungener Prozessbeendigung. Die Dokumentbibliothek wartet nicht-blockierend auf das Ergebnis und meldet Timeout, Backend-, Verschlüsselungs- und Workerfehler getrennt. Native PyInstaller-, Plattform- und GUI-Lebensdauerabnahmen stehen noch aus; PDF-Produktion ist weiterhin nicht als vollständig freigegeben anzusehen.
- **Phase III, P08-Finalisierung – PDF-Fail-close:** Kann die Betriebssystem-Ressourcenbegrenzung nicht aktiviert oder das Windows-Job-Object nicht zugeordnet werden, verweigert der Worker die Extraktion statt unsicher auf eine ungegrenzte Implementierung zurückzufallen. Ein reproduzierbarer macOS-Nativetest erfasst Commit, Paketidentität, Laufzeit und wiederholte Verweigerungen; die native DMG/Windows/Tk-9.1/PyInstaller-Abnahme bleibt offen.
- **Phase III, Paket 07 – Dokumentenbibliothek (Glide-System V1.112):** Verwaltete Dokumentpfade und Journalpfade bleiben innerhalb des Datenordners; Symlinks und Pfadüberschreitungen werden abgewiesen. Export arbeitet blockweise in eine temporäre Datei und ersetzt ein Ziel erst nach Prüfsumme und Nutzerfreigabe atomar. Ältere Dokumentversionen bauen den Suchindex neu auf. pypdf 7.2.0 ist als optionaler lokaler PDF-Textparser freigegeben, auf 64 MB, 500 Seiten und 200.000 Zeichen begrenzt; ohne Parser bleibt Glide vollständig nutzbar.
- **Phase III, Paket 06 – Verbundene Suche (Glide-System V1.111):** Mehrworttreffer werden zusammenhängend oder als getrennte Originalbereiche markiert, zusammenhängende Phrasen behalten Vorrang, die Nebenansicht nutzt dieselbe Unicode-Projektion und die Dokumentbibliothek dieselbe Suche. Keine neue Suchdatenbank, KI-Suche oder Datenformatänderung.
- **Phase III, Paket 05 – Rechtschreibvorbereitung (Glide-System V1.110):** `glide_shell.spellcheck` trennt jetzt Backendfehler, fehlende und nicht unterstützte Sprachen sowie ungültige Prüfranges; der neue Tk-freie Controller verwirft veraltete Prüfungen und verwaltet Aktivierung sowie Dokumentwechsel. M15 bleibt unfreigegeben, daher keine produktive Engine oder Benutzeroption. Paket 06 verbessert Mehrwort-Ausschnitte bei nicht benachbarten Treffern. Shell 0.12.1, App 1.2.1 und Aufgabenformat 27 bleiben unverändert.
- **Phase III, Paket 04 – Editorintegrität (Glide-System V1.109):** Markdown-Blöcke werden am Anfang und Ende einer Seite ohne künstliche Leerzeilen eingefügt. Editorpositionen wählen den tatsächlich enthaltenden Kapitelanker und nicht den letzten Anker davor; bestehende Kapitel-, Format-27-, Zwischenablage-, Befund- und Positionsregressionen bleiben grün. Keine Datenformat-, Shell-, Bento- oder Rechtschreib-Engine-Änderung.
- **Phase III, Paket 03 – Terminpuffer und Wochenbilanz (Glide-System V1.108):** Optionaler Terminpuffer von 0 bis 120 Minuten ergänzt Kalenderintervalle in der Tageskapazität. Überlappende und angrenzende Termine werden gemeinsam vereint, Puffer mehrfacher Überschneidungen werden nicht doppelt gezählt, Ganztag und Tagesgrenzen erhalten keine zusätzliche künstliche Belegung. Entlastung prüft Puffer und Kalenderänderungen frisch, zeigt Serienaufgaben als auswählbaren Ausschluss und behält Fälligkeiten unverändert. Die Wochenübersicht zeigt Netto-Rest und wirksamen Puffer. App 1.2.1, Aufgabenformat 27, Shell 0.12.0 und Bento 0.5.1 bleiben unverändert.
- **CI-Regressionskorrekturen – Gismo auf der Startseite:** `test_features328.py` und `test_oberflaeche33321.py` richten vor den Pflege-/Futterprüfungen jetzt eine persönliche Startseitenauswahl mit sichtbarer Gismo-Kachel ein. Gismo ist nicht Teil der frischen Standardauswahl; die Regressionen prüfen damit den dokumentierten Benutzerauswahlvertrag statt eine Standardkachel vorauszusetzen.
- **Aufgaben-/Inline-Erfassung (Paket 02, Glide-System V1.107):** Pinnwand-„Neue Karte daneben“ verwendet denselben Parser, Feldvalidierung und Ziellistenprüfung wie die übrige Schnellerfassung. Schreibfehler erhalten den Eingabeentwurf; Enter ist gegen Doppelspeicherung geschützt; Tab ergänzt `/`-Befehle; Aufgabe, Karte und automatische Verbindung lassen sich über ihre jeweiligen Undo-/Redo-Wege zurücknehmen. Ein Pinnwand-Schreibfehler nach erfolgreichem Aufgabenspeichern meldet, dass die Aufgabe bereits vorliegt. Keine App- oder Datenformatversion geändert.
- **Glide Bento 0.5.1 (`GLIDE_SYSTEM_VERSION` V1.105, relevant für Glide, STEPS und Chess & Chains):** Python-3.11-Importfehler behoben (`glide_bento/layout.py` importiert `BentoCardSpec`/`BentoTokens` vor `effective_span`; `glide_bento/card.py` nutzt `str | None` statt unimportiertem `Optional[str]` in `BentoCard.set_theme`). Durch AST-Regressionstest in `tests/unit/test_shell_konformitaet.py` abgesichert; `glide_shell` bleibt `0.12.0`.

- Startseite: Heute und aktive Projekte erhalten mehr Platz. Schnellerfassung und Wissensbereiche öffnen vorhandene Produktfunktionen. Die Wochenvorschau führt zum Kalender. Eigene Kartenauswahl und Breiten bleiben erhalten. Alle bisherigen Karten sowie der neue lokale KI-Einstieg bleiben wählbar.
- Gemeinsamer Startseitenvertrag mit Integrationsmanifest, produktiven Layoutprüfungen und künstlichen Referenzkompositionen für alle drei Anwendungen.

- Projektübersicht: Abschlussquote (nicht verfügbar statt 0 %), Wissensdokumente (Seiten, Notizen, Zeichnungen, Galerien), Spalten Quote/Wissen, Klick auf eine Projektzeile öffnet den Projektordner.

## 1.2.1 – 30.11.2026

- macOS-Lizenzbasis (`packaging/paket/lizenzen/macos/manifest.json`) auf `packaging==26.4` (geprüfte PyPI-SHA-256) aktualisiert und durch Regressionstest in `tests/tools/test_paket_macos_licenses.py` gegen `requirements/build-macos.txt` abgesichert (`Glide-Paket macOS arm64` wieder grün).
- Aktive Dokumentations- und Lieferverträge bereinigt: `glide_bento/README*.md` (`SHELL_MIN_VERSION = 0.12.0`), `glide_shell/AKTUALISIERUNG.md` / `UPDATING.md` (`E07`) sowie `07_Python-Versionen/README.md` (Format 27).
- Versionswechsel `1.2.0 → 1.2.1` (`VERSION`, `APP_VERSION`, Fixtures, Showcase und `07_Python-Versionen` abgeglichen) zur Vorbereitung des Releases `v1.2.1`.


## 1.2.0 – 29.11.2026 (Entwicklungs- und Abnahmestand, kein öffentlicher Release)

- Versionswechsel `1.0.3 → 1.2.0` (`VERSION`, `APP_VERSION`, `release_notes.py`, Fixtures, Vorlagenkataloge DE/EN, Showcase und Python-Lieferstand `07_Python-Versionen` abgeglichen; Entwicklungs- und Abnahmestand ohne öffentliche Paketveröffentlichung).
- E06-V (Glide-System V1.103): Finale Versions-, Dokumentations-, Ablage- und Übergabekonsolidierung vor E07. Vollständige Versionsmatrix inkl. Begleitdateiformaten, strikte 8-Achsen-Trennung von Entwicklungs-, Prüf-, Liefer- und Release-Stand (`v1.0.2` mit Paketen vs. `v1.0.3` ohne Pakete, Entwicklungskandidat `1.2.0`), erneuerte `Glide_Uebergabe.md`, abgeglichene GitHub-READMEs, dauerhafte **22-Punkte-Abschlussregel** (in Glide und portabel in `glide_shell`) sowie erweiterte automatisierte Konsistenzprüfungen und Defektgegenproben in `test_glide_system.py`.
- E06-M (Shell 0.12.0, Bento 0.5.0, Softwarekatalog `2026.11.29`, Glide-System V1.102): Gemeinsame Softwareübersicht zeigt jetzt alle drei Ökosystem-Anwendungen (Glide, STEPS, Chess & Chains) einschließlich der aktuell geöffneten Anwendung („Diese Anwendung“ / „This app“), ihren offiziellen Original-Produktlogos (`glide_shell/brand_assets/*.{svg,png}`, ohne externe DTD, mit `BoundedCache` und strenger SVG-/PNG-Prüfung) und vollständigen offiziellen GitHub-Beschreibungen (DE/EN, Stand 29.11.2026) direkt in „Hilfe › Weitere Programme …“, über „Über Glide“ und in der Komponenten-Galerie. `shell_uebernehmen.py`, `framework_checkpoint.py`, `package_sources.py`, `abgleich_07.py` und `baue_app.py` übertragen die Markenressourcen vollständig und stellen bei Rückkehr auf 0.6.2 bytegenau wieder her.
- E06-Abschlusskorrektur (Bento 0.4.1, Glide-System V1.101): `glide_bento/selftest.py` schreibt nicht-darstellbare Zeichen auf engen Zielströmen (z. B. Windows Python 3.14 `-I`/`cp1252`) stromlokal per `backslashreplace` ohne globale `sys.stdout`-Änderung; `test_framework_checkpoint.py` erzwingt explizites `-X utf8` + strikte UTF-8-Dekodierung sowie eine `cp1252`-Gegenprobe, abgesichert durch Unit-Regression in `test_bento_components.py`. `glide_shell` bleibt unverändert 0.11.0.
- E06-Konsolidierung: `.gitattributes` legt `LICENSE`, `VERSION` und `GLIDE_SYSTEM_VERSION` verbindlich auf LF fest (Windows-CI-Manifestparität mit `git-blobs`); vollständige Abgleich- und Dokumentationskonsolidierung für Shell 0.11.0, Bento 0.4.0, Aufgabenformat 27, DE/EN-Funktionsdokumentation, Daten-/Sicherungsverträge, dauerhafte Dokumentations-Konsistenzprüfungen und Glide-System V1.100.

- Schmale Zeilengriffe werden mittig in ihrer tatsächlichen Knopfbreite gezeichnet.
- Framework-Checkpoints für einen festen Commit verwenden die Bytes aus Git und liefern so dieselben Datei-Prüfsummen bei unterschiedlichen Checkout-Zeilenenden. Bei der Rückkehr zu einer Sicherung ohne Bento wird die unveränderte, erstmals installierte Bento-Kopie entfernt.
- Hilfe › Weitere Programme: andere freie Programme des Ökosystems als Produktkarten; keine Netzabfrage, Links erst nach Klick. „Über Glide“ nennt die Technikstände.
- Pixelsymbol › Symbolbibliothek: Symbole aus Zeichnungen und Seiten, Favoriten, Suche und eigener PNG/SVG-Import mit Sicherheitsprüfung; eigene Symbole gehören zur vollständigen Sicherung.
- Ansicht › Projektübersicht: Fortschritt, Status, Wichtigkeit, Aktivität und Fristen aus deinen Aufgaben.
- Komponenten-Galerie mit 78 Einträgen, Suche und Kategorien; der erste Inhalt erscheint schneller.
- Behoben: Vorlagenkatalog trug noch das alte Datenformat; eine Werkzeugleiste konnte nach dem Schließen eines Fensters noch arbeiten.

## Entwicklungskandidat 1.2.0 – Ecosystem E02

- KI-Arbeitsbereich: Die Suche in Prompt- und Dokumentenbibliothek nutzt das neue Shell-Suchfeld mit Platzhalter, Leeren-Knopf und Escape.
- Glide Shell 0.10.0 für Folgeprojekte: Farbrollen mit Theme-Provider, Einstellungsregister, allgemeine Knöpfe, Suchfeld, Tooltip, Werkzeugleiste und Arbeitsbereiche; geordnetes Beenden im App-Host. Kompatibel zu 0.6.2.
- Entwicklung: Aktualisierung einer vorhandenen Framework-Kopie mit Sicherung, Host-Vertrag und Rückkehr; Übernahme aus einem eingefrorenen Checkpoint.

## Entwicklungskandidat 1.1.0 – Ecosystem E01

- KI-Arbeitsbereich: Eine beschädigte oder von einer neueren Fassung stammende Datei wird nicht mehr beiseitegelegt und leer ersetzt, sondern bleibt unverändert; der Bereich öffnet schreibgeschützt mit Hinweis.
- Die Prompt-Bibliothek weist auf verwaiste oder ruhende Prompts sowie fehlende Dokumente und Beziehungen hin.
- Behoben: Die vollständige Wiederherstellung einer App-Sicherung mit KI-Dokumenten brach mit „Anhänge unvollständig“ ab.
- Entwicklung: lokaler Framework-Checkpoint für Glide Shell und Glide Bento mit Snapshot-Kennung und Manifest (`scripts/pflege/framework_checkpoint.py`).

## Entwicklungskandidat 1.1.0 – Master-Serie Teil 06

- Neuer KI-Arbeitsbereich (Datei › KI-Arbeitsbereich): Prompt-Bibliothek, Prompts aus 20 Vorlagen, strukturierter Prompt-Editor mit einfachem und erweitertem Modus, eigenen Feldern und Live-Vorschau. Ein Prompt ist eine Seite – Freitext, Labels, Projekt, Favorit, Archiv und Suche funktionieren wie gewohnt.
- KI-Projektprofile mit versionierten Projektanweisungen, Agentenprofile (ohne Zugangsdaten), Kontextbausteine und Kontextpakete; Kontextbudget mit geschätzten Token und Hinweisen auf möglicherweise sensible Inhalte.
- Versionen von Prompts mit Vergleich und Wiederherstellung; „Als übergeben markieren“ friert die ausgegebene Fassung samt Kontext ein.
- Übergabe ohne Anbieterverbindung: Kopieren, Markdown, Text, JSON oder Kontextpaket (ZIP mit Manifest und Prüfsummen); Anbieter-Website nur auf Klick.
- Ergebnisberichte werden als Daten gespeichert, nie als Anweisung; Folgeaufträge mit Auftragskette.
- Dokumentenbibliothek: verwaltete Dokumente mit Versionen, Duplikaterkennung, Vorschau, lokaler Volltextsuche (ohne PDF), Fundorten und Integritätsprüfung; Teil der vollständigen Sicherung und selektiv wiederherstellbar.
- Glide Shell 0.9.1 (Vertragsregel Griffachse). Systemregister V1.95. Formate unverändert.

## Entwicklungskandidat 1.1.0 – Master-Serie Teil 05B

- Neue Ansicht „Daten und Sicherheit“ (Datei › Sicherung): Speicherstand, Sicherungen und Integrität mit tatsächlichen lokalen Werten; nicht Geprüftes heißt „nicht geprüft“. Integritätsprüfung läuft im Hintergrund, Sicherungen lassen sich prüfen.
- „Bereich leeren …“ im Bereichsmenü legt den Inhalt nach einer geprüften vollständigen Sicherung in den Papierkorb; nur angezeigte Objekte bleiben, ein Rückgängig-Schritt.
- Glide merkt sich die Leseposition je Seite und Liste über Neustarts hinweg, bei Seiten am Kapitel verankert.
- Anzeigeort per Ziehen mit gehaltener Alt-/Wahltaste; ein Hinweis zeigt vorher, ob verschoben oder nur angezeigt wird.
- Griffe in Aufgaben-, Checklisten- und Eingabezeilen stehen bündig auf einer Achse; Checklistenzeilen und Kapitelüberschriften haben eigene Griffmenüs.
- Sicherheit: Eine veraltete Datensperre eines anderen Rechners wird nur nach Rückfrage übernommen. Ein vollständiger Import behält Anhangskennungen. Nach dem Anlegen einer Aufgabe verschwindet der Entwurf sofort von der Platte.

## Entwicklungskandidat 1.1.0 – Master-Serie Teil 05

- **Aufgabenformat 27** (Freigabe D107): Kapitel behalten ihre Kennung über Umbenennen, Verschieben und Neustart. Verweise können auf ein Kapitel zeigen und springen dorthin. Seiten, Notizen und Zeichnungen lassen sich in der Seitenleiste zusätzlich unter einem anderen Ordner anzeigen, ohne ihren Heimatordner oder ihre Art zu ändern. Vor der Umstellung sichert Glide den Bestand bytegenau als `liste_vor_format27_*.json`; Glide-Fassungen mit Format 26 öffnen den umgestellten Bestand nur lesend.
- Agent-Skill 1.5 (Datenformat 27 im Manifest).

- Nicht abgeschickte Eingaben der Inline-Erfassung überstehen Neustart und Absturz. Glide meldet einen wiederhergestellten Entwurf; er wird erst mit Enter zur Aufgabe. Escape verwirft ihn dauerhaft. Entwürfe liegen lokal in `input_drafts.json` neben den Einstellungen, nicht in der Speicherdatei.
- Systemregister V1.93. App-Version 1.0.3, Shell 0.9.0, Bento 0.3.0 sowie Einstellungs-, Austausch- und Vorlagenformat 2/2/2 unverändert.

## Entwicklungskandidat 1.1.0 – Master-Serie Teil 04

- Aufgaben in leeren und gefüllten Listen und Tabellen direkt in der letzten Zeile erfassen. Enter speichert, Escape verwirft den Entwurf. Entwürfe bleiben beim Ansichtswechsel innerhalb der Sitzung erhalten.
- Seitenleistenbereiche haben Kontextmenüs. Bereiche lassen sich ausblenden, umordnen und für die Haupt- oder Nebenansicht konfigurieren. Geeignete Wurzelobjekte lassen sich mit ihrer Hierarchie verschieben. Beim Ziehen zeigt Glide das Ablageziel.
- Aufgabenaktionen am linken Rand, quadratische Plus- und Sternknöpfe sowie eine gemeinsame Ausrichtungsachse der Suchfelder auf Startseite und Heute.
- Shell 0.9.0, Systemregister V1.92. App-Version 1.0.3, Bento 0.3.0 und Formate 26/2/2/2.

## Unveröffentlicht – Master-Serie Teil 03: Kapitel, Blockaktionen, Rechtschreibvertrag, Glide Shell 0.8.0 (27.11.2026, ohne App-Versionswechsel)

- **Kapitel (PAGE-02, F154):** Überschriften 1–3 erscheinen als Kapitel unter der Seite in der Seitenleiste; Klick springt zur Überschrift; Umbenennen, mit Inhalt verschieben, Ebene ändern, Auflösen (Inhalt bleibt), „Neues Kapitel“ – je ein Rückgängig-Schritt. Neues Tk-freies Modul `chapters`. Keine Formatänderung; stabile Kapitelanker sind für den gemeinsamen Formatwechsel in Teil 05 vorgeschlagen.
- **Block duplizieren (PAGE-03)** im Blockmenü, ohne Zwischenablage, mit neuer Identität für Aufgaben.
- **Glide Shell 0.8.0:** `spellcheck` – Rechtschreibvertrag ohne eigene Engine (Wortgrenzen ohne URLs/Code, Vorschläge, Ignorieren, persönliches Wörterbuch) mit Galerie-Eintrag; Engine-Wahl als Entscheidungsvorlage M15.
- **Prüfungen:** T357–T359, Linkrandfälle (EDITOR-01), Strg/Cmd+C/X/V mit Textauswahl (PAGE-04). Befunde zu Skip Ink, Positionsspeicherung und Datenformat in der Analyse §13.40. `arbeitsstand_sichern.py` prüft Speicher und Sicherung vor der Erfolgsmeldung. Glide-System V1.91.

## Unveröffentlicht – Master-Serie Teil 02: Shell-First, Komponenten-Galerie, Glide Shell 0.7.0, Glide Bento 0.3.0 (27.11.2026, ohne App-Versionswechsel)

- **Glide Shell 0.7.0:** neue Bausteine `compat` (Versionsprüfung `require_shell`, `SHELL_COMPAT_SINCE` als Bruchmarke), `conformance` (Architekturprüfung eines Hosts: Schichten, öffentliche Module, Zyklen, Versionen; `python -m glide_shell.conformance`) und `showcase` (Tk-freies Galerie-Register mit Vorführungen der Canvas-Bedienelemente). Bestehende Schnittstellen unverändert.
- **Glide Bento 0.3.0:** `SHELL_MIN_VERSION` 0.7.0 wird beim Import geprüft (`ShellVersionError` statt späterer Folgefehler); `glide_bento.showcase` beschreibt alle Komponenten für die Galerie; Selbsttest prüft die Shell-Kompatibilität.
- **Komponenten-Galerie (F153):** Hilfe › „Komponenten-Galerie …“ zeigt die echten Shell- und Bento-Bausteine mit künstlichen Daten, Version, Zuständen und Einsatzort in Glide; Design- und Breitenwahl ohne Änderung von Einstellungen oder Daten. Neues Tk-freies Modul `component_gallery`; `bento_host_providers` teilt die Bento-Provider zwischen Startseite und Galerie.
- **Folgeprojekte:** `shell_uebernehmen.py --mit-bento` (mit `BENTO_MANIFEST.json` und Kompatibilitätsprüfung), Shell-First-Vertrag im portablen Designvertrag, Migrationsanleitung für bestehende Anwendungen DE/EN mit Startprompt, Startprompt C. Entscheidung D106.
- **Pflege:** `scripts/pflege/arbeitsstand_sichern.py` sichert nicht committete Arbeitsstände mit Manifest und prüft die Wiederherstellung; Lieferlisten (`abgleich_07.py`, `baue_app.py`) um die fünf neuen Module ergänzt. Glide-System V1.90, Tests T353–T356. Datenformate unverändert.

## Unveröffentlicht – Master-Serie Teil 01: Arbeitssteuerung und Versionsmanagement (27.11.2026, ohne App-Versionswechsel)

- Glide-System **V1.89**: Versionsverlauf für die mit PR #200 eingetragenen Module M124/M125 und Tests T350–T352 nachgetragen; neuer Registerabschnitt [Framework-Kompatibilität](src/glide/README.md#framework-kompatibilität-glide-shell-bento) (Glide, Shell 0.6.2, Bento 0.2.0, Folgeprojekte).
- Entscheidungen D104 (Versionierung je Komponente, gemeinsames Git-Tor nach Teil 13) und D105 (Grundsätze der Master-Serie) in der [Arbeitsrichtung](docs/ARBEITSRICHTUNG.md); Regeln und Abschlussprotokoll je Teilauftrag in den [Arbeitsregeln](AGENTS.md#versionierung-je-komponente-d104).
- Versionsinventar, Versionsmatrix und Anforderungs-Abdeckungsmatrix der Serie im [Entwicklungsplan §4.7](../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#47-master-serie-in-13-teilen-ab-27112026); veraltete Standzeilen (V1.87, Bento 0.1.0, Glide 1.0.2) in Einstiegen nachgezogen. Keine Code-, Format- oder Lieferänderung; App bleibt 1.0.3.

## Unveröffentlicht – Editorbefunde 26./27.11.2026 (Quellstand, kein Versionswechsel)

- **Kopieren im Seiteneditor (PAGE-04):** Strg/Cmd+C, +V und +A in Seiten, Notizen und anderen Textfeldern lösen nicht mehr zusätzlich die fensterweiten Listenkürzel aus. Vorher meldete Glide nach dem Kopieren „Zuerst einen Punkt auswählen.“ oder überschrieb die Zwischenablage mit einem markierten Listenpunkt; Einfügen in ein Textfeld konnte zusätzlich Listenpunkte anlegen.
- **Block kopieren und ausschneiden (PAGE-03):** Blockaktionen und Rechtsklick bieten „Block kopieren“ und „Block ausschneiden“ ohne vorherige Markierung. Der Block geht als Markdown in die Zwischenablage; Glide fügt ihn auf jeder Seite mit Blockart und Inlineformat ein, andere Programme erhalten lesbares Markdown. Kopierte Aufgaben werden beim Einfügen neue Aufgaben.
- **Blockart abwählen (PAGE-05):** Die bereits gewählte Blockart in „Umwandeln in“ oder im Blockmenü der Formatleiste erneut wählen macht die Zeile wieder zu Text; die Formatleiste zeigt jetzt ebenfalls den Haken.
- **Schreibhinweis an der Schreibmarke (PAGE-01):** Auf einer leeren Seite steht „Schreiben oder „/“ für Blöcke“ direkt rechts von Griff und Schreibmarke. Unter Tk 9 lag er um den Innenabstand der Lesespalte versetzt.
- **Gelber Hintergrund im Dunkelmodus (UX-01, Inhaberentscheidung 27.11.2026):** „Hintergrund › Gelb“ mischt in dunklen Designs 24 % statt 16 % Gelb in den Grund (Standard-Dunkel `#373112` → `#4A4211`); der Grund wirkt nicht mehr schmutzig-oliv. Andere Farben und der Hellmodus bleiben unverändert, Schriftrollen halten 4,5:1.
- **Anhang umbenennen:** Der Hinweis im Eingabedialog bricht um, statt den Dialog bildschirmbreit zu machen.
- **Kein Hänger beim Ablegen von Dateien:** Eine aus Finder/Explorer gezogene Datei wird erst nach dem Drop verarbeitet. Fragte Glide im Drop selbst nach einem kürzeren Anhangsnamen, blieb unter macOS die Ziehsitzung stehen („Programm reagiert nicht“).
- **Zurück an die letzte Stelle (PAGE-06):** Seiten, Notizen und Listen öffnen nach einem Ansichtswechsel wieder an der zuletzt gesehenen Stelle; Seiten auch mit Schreibmarke. Gemerkt wird objektbezogen (Textstelle bzw. oberste Zeile), nur für die laufende Sitzung; ein Suchtreffer oder ein ausdrücklicher Sprung hat Vorrang.
- **Links automatisch erkennen (EDITOR-01):** In Seiten und Notizen werden http(s)-, www- und E-Mail-Adressen beim Leerzeichen, beim Zeilenumbruch und beim Einfügen zu Links. Satzzeichen am Ende bleiben Text, Code bleibt Code, Rückgängig nimmt den Link zurück. Auf einem Link bietet das Rechtsklickmenü Öffnen, Kopieren, Bearbeiten und Entfernen. Glide öffnet oder ruft dabei nichts von sich aus auf.
- **Erweiterte Eingabe als Symbolknopf (UX-04):** Neben dem „+“ öffnet ✎ dieselbe Eingabemaske wie Umschalt+Enter; bei zu schmaler Eingabezeile weicht der Knopf.
- **Flüssigeres Scrollen in Listen (PERF-01):** Die Aufgabenaktionen am Zeilenende zeichnen sich beim Scrollen nicht mehr bei jedem Radschritt neu. Gemessen (Windows 11, Python 3.15.1, Tk 9.0, Mausrad): Median je Schritt 20,8 → 12,7 ms bei 500 Punkten, 27,4 → 14,9 ms bei 1000 Punkten; Seiten unverändert. Neues Messwerkzeug `scripts/pflege/messung_scrollen.py`.
- **Leerzustände als Aufforderung (UX-05):** Eine leere Liste sagt „Einen neuen Punkt hinzufügen – oben eingeben, Enter legt ihn an.“; ein Klick darauf setzt die Schreibmarke in die Eingabezeile. Leer durch die Suche nennt den Grund, ein Klick setzt die Suche zurück. In den Übersichten Seiten, Notizen und Zeichnungen ist der leere Abschnitt selbst die Aktion („Eine neue Notiz schreiben“ u. a.; Klick, Enter oder Leertaste). Ebenso: Ordner und Bücher (führen in die Eingabezeile), Notizbücher (legen den ersten Eintrag an), Tabellenansicht, Bibliothek („Eine neue Liste anlegen …“), Vorlagen („Vorlagen hinzufügen …“), leere Galerie („Bilder hinzufügen …“) und die Startseitenkacheln Zeichnungen, Galeriebilder, Pinnwand, Pinnwände und Labels. Leere Untermenüs „Labels“ von Seiten, Listen und Ordnern sowie „Bereich anspringen“ der Pinnwand bieten statt eines gesperrten Hinweises „Neues Label anlegen …“ bzw. „Neuen Bereich anlegen …“. Wo ein Bereich keinen eigenen Anlegeweg hat (Nebenansicht, Fälligkeits- und Labelübersicht, Archiv), steht weiter nur der Grund. Kein zusätzlicher Anlegen-Knopf (U20); auf den leeren Pinnwand-Kacheln entfällt dafür der doppelte Knopf „Globale Pinnwand öffnen“. Regeln im neuen Tk-freien Modul `empty_prompts.py`.
- **Werkzeugspalte und Radierer in der Pixel-Werkstatt (PIXEL-03, D102):** Alle acht Werkzeuge stehen als Symbolspalte links neben der Zeichenfläche, das aktive ist hervorgehoben, Kürzel stehen im Tooltip. Die Leiste oben bleibt einzeilig und trägt keine Werkzeugwahl mehr. Neu ist der Radierer (Umschalt+E): Er setzt den durchsichtigen Grund, ist rückgängig machbar und landet nicht unter „Zuletzt“. Kein Formatwechsel; ältere Fassungen öffnen eine mit Radierer gespeicherte Zeichnung mit dem Pinsel.
- **Verknüpfungen im Seitenkopf (UX-03, D103):** „Erwähnt ohne Verweis …“ steht nicht mehr im Seitenfuß. Gibt es Verweise auf die Seite oder Erwähnungen ohne Verweis, zeigt der Seitenkopf „N Verknüpfungen“; ein Klick (oder Enter/Leertaste) klappt darunter die Abschnitte „Verweise hierher“ und „Erwähnt ohne Verweis“ mit „Öffnen“ und „Verknüpfen“ auf. Gezählt wird einmal nach dem Öffnen im Leerlauf (gemessen 21 ms bei 500 Seiten), nicht beim Tippen.
- **Drehen, Spiegeln und Schachbrett in der Pixel-Werkstatt (PIXEL-02):** H spiegelt waagrecht, V senkrecht, T dreht um 90° nach rechts, Umschalt+T nach links – die Auswahl (um ihre Mitte) oder ohne Auswahl die ganze Zeichnung; ein Rückgängig-Schritt. Mehr › „Drehen und spiegeln“ und die Auswahloptionen bieten dieselben Befehle. Mehr › Ansicht › „Durchsicht als Schachbrett“ zeigt den durchsichtigen Grund als Schachbrett (nur Anzeige, standardmäßig aus). Ganzzahliger PNG-Export bestand bereits. Kein Formatwechsel.
- Tests: T350 (`test_befunde_1127.py`), T351 (`test_view_positions.py`), T352 (`test_empty_prompts.py`), `test_page_markdown.py` um Blockausschnitt und Linkerkennung, `test_appearance.py` um die Gelb-Ausnahme erweitert. Datenformat 26 unverändert; `07_Python-Versionen` noch nicht abgeglichen.


## Unveröffentlicht – Entwicklungsstand für Glide 1.1.0 (Branch `feature/glide-1-1-product-experience`, 26.11.2026)

Kein Versionswechsel: `VERSION` bleibt 1.0.3, bis Versionswechsel, eingefrorener Volllauf (D51), Lieferabgleich `07_Python-Versionen` und native Pakete in einer Produktionsrunde folgen. Aufgabenformat 26, Austauschformat 2 und Vorlagenformat 2 unverändert; Glide-System V1.88.

- **Glide Bento Box System 0.2.0:** Bandmodell mit echten Mehrspaltenkarten (`span=2` im Dreispaltenraster, bei zwei Spalten volle Breite, bei einer normal; freie Spalte füllt sich bis zum Gewicht der breiten Karte, ohne Nachbarn wird sie zur vollen Breite). `BentoBand`, `BentoLane`, `effective_span`, `BentoLayoutPlan.placements/lane_width/issues`; die 0.1.0-Felder `header_cards`/`columns` bleiben. Host-Context-Token-Vertrag (Variante C): `BentoTokens.from_host`, `BentoContext.for_host`/`refresh_from_host`, Knopffabrik des Hosts. `BentoGrid` hängt vorhandene Karten beim Reflow nur um und platziert bei unverändertem Plan nicht neu. `BentoEmptyState` mit Zweitaktion und Umbruch an der echten Breite. Selbsttest 16/16.
- **Startseite:** „Zwei Spalten“ je Kachel im Bearbeitungsmodus (Pilot, Einstellung `home_tile_span` = `double`); „Ganze Breite“ bleibt über dem Raster. Glide liefert seine Skalen über `ui_design.bento_token_values`.
- **Leerzustände (WA-52):** Startseite mit ausgeblendeten Kacheln, leere Liste, Heute, Seitenübersicht, Pinnwand und Notizbuch nennen Titel, Zweck und den nächsten Schritt (`empty_states.py`). Eine sichtbare Eingabezeile bleibt der einzige Anlegeweg (U20); kein Erststartassistent (N06).
- **Vorlagenbibliothek (L4):** „Freelance-Kundenprojekt“, „Kreatives Designprojekt“ und „Persönliche Wochenplanung“ auf Deutsch und Englisch im mitgelieferten Katalog, mit Platzhaltern, relativen Terminen und Beziehungen (`scripts/pflege/vorlagen_l4.py`).
- **Verstrichene Fristen (WA-53):** „Verspätet“ zeigt Anzahl und Alter ruhig; „Heute einplanen“ setzt nur den Bearbeitungstag, „Fristen neu setzen …“ ändert Fristen erst nach Rückfrage und lässt Serienaufgaben unverändert; je ein Rückgängig-Schritt (`overdue_review.py`).
- **Release-Workflow:** Nach dem Hochladen prüft der Lauf, dass genau ein Release je Tag existiert, er noch Entwurf ist und jede Datei mit gleicher Größe anhängt (Befund v1.0.3 ohne Dateien).

## 1.0.3 – 24.11.2026

### Entwicklungs- und Release-Kandidat (Glide 1.0.3, Bento 0.1.0, Glide-System V1.87)

- **Glide Bento Box System 0.1.0 (D100, V1.87, 24.11.2026):** Einführung des modularen UI-Kompositionssystems (`glide_bento` 0.1.0, Ebene B) zwischen Fachapplikation (Ebene A) und Framework Shell (Ebene C). Umfasst semantische Gestaltungs-Tokens (`BentoTokens`), Dependency-Injection-Behälter (`BentoContext`), deklarative Spezifikationen (`BentoCardSpec`, `BentoGridSpec`, `BentoLayoutPlan`), deterministischen Tk-freien Layout-Planner (`BentoLayoutPlanner` mit gieriger Spaltenverteilung und Schwellenwerten bei 616 px und 932 px), universelle Bento-Karte (`BentoCard`, `BentoHeader`), Metriken (`BentoMetric`), Aktionen (`BentoActions`), Leerstati (`BentoEmptyState`), Trennlinien (`BentoDivider`) sowie responsives Spaltenraster (`BentoGrid`). Pilot-Migration der Startseite (`render_home`, `home_column_count`) mit dynamischem 1–3-Spaltenumbruch unter voller Wahrung der Render-Retention. Autonomer 13-Punkte-Selbsttest (`glide_bento.selftest`), Demogalerie (`glide_bento.demo`), Testsuite T341–T344 sowie synchronisierte Paketierung für macOS und Windows.
- **Konsolidierung der Post-Release-Produktstrategie:** Bereinigung aller Quellcode-, Modul- und API-Referenzen (u. a. Tilgung fiktiver Module wie `canvas_editor.py`, `pixel_workspace.py` und Korrektur von Testpfaden). Härtung der Dokumentationsintegrität mit verbindlicher Prüfpflicht für KI-Agenten vor Dokumentations- oder Auftragserteilung.
- **Synchronisierte Roadmap & Versionsabstimmung:** Belastbare Ausrichtung des Meilensteinplans: Glide 1.0.3 integriert Bento 0.1.0 und festigt die technische Basis; weitergehende Bento-Erweiterungen (Bento 0.2.0 mit Multi-Span-Grid `span=2`, Token-Reconciliation Variante C) und Produkterfahrungs-Features (WA-52, WA-53) sind für Glide 1.1.0 eingeordnet.
- **Entscheidungsvorlagen M01–M14:** Vollständige thematische Synchronisation aller 14 Vorlagen (u. a. M07 Verschlüsselte Datenhaltung; M01 Systemweite Schnellerfassung mit Absicherung gegen unkoordinierte Dateizugriffe und Fokus auf kontrollierte Importwarteschlangen; M04 Lokaler MCP-Server mit Schutz vor externem Datenabfluss und ohne fiktiven Ausführungscode in D).
- **Bereitstellung von Referenz-Vorlagen:** Dreisprachig/zweisprachig nutzbare Vorlagen (Freelancer-/Kundenprojekt, Kreatives Designprojekt, Persönliche Wochenplanung) im Vorlagenformat 2 als eigenständige Referenzdateien.
- **Release- und Distributionsvorbereitung:** Vorbereitung der technischen Metadaten für Glide 1.0.3 (Installer-Konfiguration, App-Metadaten) bei strikter Erhaltung der historischen v1.0.2-Artefakte, -Prüfsummen und -Manifeste. Keine eigenmächtige Veröffentlichung oder vorzeitige Tag-Erstellung.


## 1.0.2 – 23.11.2026

### Veröffentlichter Prerelease (Tag v1.0.2, 23.11.2026)

Erster veröffentlichter öffentlicher Prerelease auf GitHub (Tag `v1.0.2`, Commit `7dcd8dc04366f88943fa17827882cef4d81421b8`, Release-Workflow #45262980791). Schließt die menschliche Sicht- und Bedienabnahme (Release 1.0, Etappe 2) erfolgreich ab und behebt sämtliche dabei identifizierten Detailbefunde:

- **Dynamische Lokalisierung der Seitenleiste:** `refresh_sidebar_locale()` aktualisiert Seitenleisten-Titel (Seiten/Pages, Listen/Lists, Notizen/Notes, Zeichnungen/Drawings) und Tooltips bei Sprachwechsel in `apply_settings()` sofort ohne Neustart.
- **Adaptiver Titelbild-Zuschnitt:** `make_page_cover(..., adaptive=True)` begrenzt die Bildhöhe auf ein proportionales Verhältnis (Fokus 38 %, maximal 240 px) und verhindert vertikale Bildverzerrungen.
- **Zeichnungen als kompakter Eckstempel:** Pixel-Zeichnungen als Cover sitzen als 56px-Miniatur oben rechts in der Lesespalte und scrollen mit dem Text mit.
- **Fußleisten-Dichte:** `sync_foot_density()` blendet „Erwähnt ohne Verweis …“ bei minimaler Kopfstufe (`minimal`) aus, sodass die Fußzeile bei Mindestbreite (860 px) sauber einzeilig bleibt.
- **Kollisionsfreier Bild- und Tabellenumfluss:** `imgflow:right` und `cornerflow` erzwingen `wrap='word'` im Umflussbereich, sodass Tabellenzeilen und Bilder nicht überlappen.
- **Natürliche Datumswörter:** `parse_due_words` erkennt „today“, „heute“, „tomorrow“, „morgen“, „yesterday“, „gestern“ im Datumsfeld und Kalenderdialog und formatiert sie direkt in das Tagesdatum.
- **Multi-Agent Bootstrap & Transaktionssicherheit (PR #193):** Rollback-Fehlererfassung ohne `except: pass`, Symlink- und Dateitypschutz, inhaltliche Bootstrap-Prüfung (`--pruefen --agenten-bootstrap`), verschachtelte Projektlayouts und relative Links.
- **Regressionstests & Shell-Integritätshärtung (T340):** 20 substanzielle Regressionstests (`test_release_1_0_2_regressions.py`) mit echten Tk-Widget-Integrationsprüfungen (DueField-Lebenszyklus und echte Dateipersistenz, adaptive Canvas-Skalierung mit Hoch-/Querformat, Skalierungsgrenze und Fokuspunkt, vollständiger Ecksymbol-Lifecycle mit DrawingModel und Scrollung, Fußleistendichte, Wortumbruch bei Bild- und Tabellenumfluss, dynamischer Sprachwechsel). Synchronisierte Manifest-Integrität in `shell_uebernehmen.py` und `selftest.py` (Ausschluss maskierter lokaler Änderungen, explizite Fehleranzeige bei fehlendem/ungültigem Manifest), gehärtete zsh-/bash-Kommandos (`shlex.quote`), terminierende PowerShell-Befehle (`Set-Location -LiteralPath ... -ErrorAction Stop;`), bereinigter und deduplizierter Skill-Generatorcode sowie transaktionale Rollback-Sicherheit für den eigenständigen `bootstrap_agenten()`-Aufruf (36 Tests in `test_shell_uebernahme.py`).


## 1.0.1 – 22.11.2026 (Quellstand, nicht separat veröffentlicht)

1.0.0 wurde nie veröffentlicht; 1.0.1 ist der erste zur Veröffentlichung vorgesehene Stand. Er enthält alle Einträge unten seit dem Schnitt 1.0.0, mit Glide-System V1.83, vollständiger Lokalisierung, abgeschlossener Glide Shell 0.5.0 und lokalisierten Neuerungen.

## 1.0.0 – 17.11.2026 (Quellstand, nicht veröffentlicht)

Der Meilenstein-Schnitt D93 ist in `main`; PR #153 wurde am 19.11.2026 auf Merge-Commit `a53e7790` integriert und hebt das Glide-System auf V1.54. Sein finaler PR-Head `db3bc6ca` bestand Grundstufe, CodeQL, Linux-/Windows-Vollprüfung und Windows-Paketbau in Workflow [#44585014542](https://github.com/n05a-design/glide-to-do/actions/runs/44585014542). Auf dem Merge-SHA `a53e7790` bestanden Main-Grundstufe/CodeQL und das macOS-arm64-Paket samt isoliertem Start; die native macOS-Vollsuite wurde übersprungen. Die Linux/Tk-9.1-Vollprüfung läuft noch; ihr Endstatus steht im [QA-Bericht](docs/07_QA_BERICHT.md). Kein Tag und kein GitHub Release sind veröffentlicht; Homebrew-/winget-Einreichung und menschliche Abnahme bleiben offen. Datenformat 26 und Austauschformat 2 unverändert. PR #148 ergänzt die DE/EN-Lokalisierung des Einstellungsdialogs; PR #150 integriert Seiteneditor, Aktionsfeedback, Shell-Modifier, Aufgabeninspektor, Kalenderfelder, Editorstatus und Mehr-Menü sowie den Dialogumbruchfix. Frühere rote Läufe und ihre damaligen Prüfkandidaten bleiben im QA-Bericht historisch dokumentiert und sind nicht der aktuelle Status.

- **Glide Shell 0.6.2 & Multi-Agent Readiness (V1.86, 22.11.2026):** Reproduzierbare Übernahme via Commit-Pin (`--commit`), Lizenznachweis MPL-2.0 im Paket, Integritäts- und Sauberkeitswächter, Symlink-Sperre und atomares Snapshot-Rollback (T331), Selbsttest auf 13/13 Checks mit autonomer Manifestprüfung erweitert (T333, T319), dauerhafter E2E-Referenzhost mit Wächter gegen unzulässige Glide-Kopplung und Consumer-Upgrade-Test (T337), Multi-Host UI-Provider-Isolation in `custom_controls` (T336), agentenübergreifende Einstiege und vollständige Skill-Spiegelung für Antigravity, Codex, Copilot, Claude und Gemini (T338), portabler Gestaltungsvertrag in den Designrichtlinien.
- **Glide Shell 0.6.1 (V1.85, 22.11.2026):** Der Schließweg des App-Hosts stürzt bei einem eingebetteten Fenster unter macOS nicht mehr ab; dazu ein Startprompt für KI-Agenten, die die Shell in neuen Projekten nutzen (`glide_shell/STARTPROMPT_KI.md`).
- **Glide Shell 0.6.0: Befehlsverlauf und App-Host (Konzeptphasen 4 und 5, D99) (V1.84, 22.11.2026):** Rückgängig und Wiederholen laufen über `glide_shell.command_history`, Start, Startprüfungen, Menüleiste, Kürzel und Beenden über `glide_shell.app_host`; Glides `ListApp` ist der Controller darin. Verhalten für Nutzer unverändert. Neu ist eine Anleitung für KI-Agenten, die die Shell in neuen Projekten nutzen (`glide_shell/KI_ANLEITUNG_NEUE_PROJEKTE.md`, englisch `AI_GUIDE_NEW_PROJECTS.md`).
- **Start ohne Importseiteneffekte (WA-49) (V1.83, 22.11.2026):** Der Import von `app.pyw` verändert keine Tk-Menüs mehr und liest den Datenordnerzeiger erst beim Start. Der Direktstart prüft die Python-Version vor den übrigen Modulen (D89).
- **Bearbeitungszeit im Seitenkopf (WA-25) (V1.82, 21.11.2026):** Geöffnete Seiten zeigen den vorhandenen Änderungszeitpunkt relativ im Kopf. Der genaue Zeitstempel ist im Hinweis und über das Seitenmenü erreichbar.
- **Englische Schnellerfassung (N21) (V1.81, 21.11.2026):** Englische Datumswörter, ausgeschriebene Monatsnamen, Fälligkeiten und Wiederholungen werden in Eingabezeile und Schnellerfassung erkannt. Der Parser erhält die ursprünglichen Textstellen für Vorschau und Rücknahme.
- **Showcase „Stadtlicht“, eigene Fotos und vollständige englische Oberfläche (V1.80, 22.11.2026):** Der Showcase ist neu: eine Fotoreise durch Wuppertal, Berlin, München, Wien, Monaco, Bilbao und Seoul mit Reiseplan, Reiseführer mit Stadtseiten und Titelbildern, Reisetagebuch, Galerie, Pixelstempel als Bildfolge und drei Pinnwänden mit Bereichen und beschrifteten Etappen, auf Deutsch und Englisch. Alle Fotos stammen vom Inhaber; Stock- und Fremdbilder sind entfernt. Fehlermeldungen, Startseitenkacheln, Vorlagenfelder (auch `{{Weekday}}`, `{{Week}}`), Wochentags- und Monatsnamen und weitere Restexte erscheinen auf Englisch, wenn Englisch eingestellt ist; nach einem Sprachwechsel baut sich die Startseite neu auf und Glide weist auf den Neustart für feste Leisten hin. „Über Glide“ nennt Marke, Herausgeber und Copyright.
- **Schnellerer Pinnwandaufbau (V1.79, 21.11.2026):** Die Kartenzeichnung liest den Farbmodus direkt aus dem gewählten Design. Die Designbeschreibung lokalisiert nur den angeforderten Eintrag.
- **Zweisprachiger Austausch und englische Vorlagen (V1.78, 21.11.2026):** TXT- und CSV-Exporte schreiben Feldnamen und Spaltenköpfe in der eingestellten Sprache; der Import liest deutsche und englische Exporte. Systemlabels, die KI-Formatbeschreibung, eingebaute Austauschrezepte, die 16 mitgelieferten Vorlagen, Notizbuch- und Seitenvorlagen sowie Standardtitel neuer Listen, Seiten, Zeichnungen und des Eingangs erscheinen auf Englisch, wenn Englisch eingestellt ist. Unveränderte mitgelieferte Vorlagen wechseln beim Sprachwechsel mit, eigene Bearbeitungen bleiben. Ein Fehler, durch den Wiederholungen im deutschen TXT-Export englische Wochentage zeigten, ist behoben. Englische Eingabewörter der Schnellerfassung folgen nach 1.0.0.
- **DE/EN-Volllokalisierung, Paket L8 (Abschluss) (V1.77, 21.11.2026):** Das eingebaute Handbuch, Auswahllisten und Tabellenwerte, Meldungen aus den Fachmodulen, Wiederholungsangaben, Notizbuchdatum, Knopffarben nach Bedeutung und Kurzformen auf Knöpfen folgen der eingestellten Sprache. Damit ist die Oberfläche vollständig DE/EN. Deutsch bleiben bewusst: gespeicherte Standardtitel und Vorlageninhalte, TXT-Export, CSV-Spaltenköpfe, die KI-Formatbeschreibung, die Startprüfung vor dem App-Start und die deutschen Datumswörter der Schnellerfassung.
- **DE/EN-Volllokalisierung, Paket L7 (V1.76, 21.11.2026):** Kalenderexport und -import, App-Sicherung, Änderungsverlauf, Schnell- und Aktionssuche, die gesamte Menüleiste, „Über Glide“, Tastenkürzel und der Vorlageneditor folgen der eingestellten Sprache.
- **DE/EN-Volllokalisierung, Paket L6 (V1.75, 21.11.2026):** Fokus und Zeiterfassung, Verschieben, Listen- und Markdown-Export, CSV-Import, KI-Austausch mit eigenen Aufträgen und Änderungsvorschlägen, Seitenwiederherstellung, Notion-Übernahme, Sicherungsübersicht und -vergleich sowie Drucken und PDF folgen der eingestellten Sprache. Englisch heißt der Bearbeitungstag überall „planned day“.
- **DE/EN-Volllokalisierung, Paket L5 (V1.74, 21.11.2026):** Benachrichtigungen, Statuszeile, Seiten- und Notizübersicht, Notizbuch, Paletten- und Bildfolgendialoge, Heute, Labels, Papierkorb, Ordnerübersicht, Schnellerfassung, Einfügen und die Kontextmenüs von Punkt und Liste folgen der eingestellten Sprache.
- **DE/EN-Volllokalisierung, Paket L4 (V1.73, 21.11.2026):** Kontextmenüs von Listen, Ordnern und Systemansichten, Papierkorb, Anlegen-Dialog, Kopfleiste, Eingabe- und Ansichtshinweise, Schließen-Abfrage, Speicher- und Formatmeldungen sowie Erinnerungen folgen der eingestellten Sprache. Der TXT-Export bleibt deutsch, damit der TXT-Import ihn vollständig zurückliest.
- **DE/EN-Volllokalisierung, Paket L3 (V1.72, 21.11.2026):** Vorlagen, Bibliothek, Labels und Labelmanager, Punktmaske, Seitendetails, Verweise und Fundorte, Kalender mit freien Zeitfenstern, Tabellenspalten und die Bereiche der Seitenleiste folgen der eingestellten Sprache.
- **DE/EN-Volllokalisierung, Paket L2 (V1.71, 21.11.2026):** Tag entlasten, Zeitblöcke, Planungsangaben, Gruppierung, Nebenansicht, Inspektor-Bearbeitung, Notizpräsentation, Seitenleisten-Schnellaktionen, Startseite mit allen Kacheln, Tagesbeginn, Tagesabschluss, Tagesvorschlag und Wochenrückblick folgen der eingestellten Sprache.
- **DE/EN-Volllokalisierung, Paket L1 (V1.70, 21.11.2026):** Pinnwand (Bereiche, Verbindungen, Präsentation, JSON-Canvas-Export), Punktreiter, Seiten- und Blockmenüs, Live-Listen, Galerie, Erwähnungen, Datensperre und Datenordner, Wiederanlauf, Speicherstatus, Tageshinweise, Belegzeiten-Kalender und Mondphasen folgen der eingestellten Sprache. Gespeicherte Datenwerte wie Standardtitel neuer Listen und Rückgängig-Kennungen bleiben unverändert; erstes von acht Paketen.
- **Langtext-Umbruch ohne Endlosschleife (V1.69, 21.11.2026):** Bei geöffnetem Inspektor schaukelten Langtext-Umbruch, Zeilenaktionen und Spaltenbreite der Aufgabenliste auf manchen Bildschirmgrößen ohne Ende (gemessen auf einem Mac mit 1710 × 1112: 209 → 215 → 221 → 225 px im Kreis); die Oberfläche lief dabei dauerhaft unter Last. `ui_design.reflow_repeats` beendet die Schaukel nach einer Runde; nach einer ruhigen Pause bricht jede Breite wieder normal um. Unit-Tests in `test_ui_design.py`; der zuvor lokal hängende Fall `anhangsnamen` ist grün.
- **Shell-Handbuch für KI-Agenten (V1.69, 21.11.2026):** `docs/GLIDE_SHELL_KI_HANDBUCH.md` und der Projekt-Skill `glide-shell` bündeln Bausteine, Host-Verträge, erzwungene Regeln, Tests, Prüfwege, Versionierung, Übernahme und Git-Ablauf der Glide Shell.
- **Shell-Bausteine nach D98 (V1.69, 21.11.2026):** `text_fit` (Text auf Zeichen- oder Pixelbreite kürzen, Zeichen auf gleiche Breite bringen), `action_picker` (durchsuchbare Aktionsauswahl aus einem fertigen Menü) und `runtime_paths` (Daten- und Cacheordner nach Plattformkonvention, Umgebung und Zeiger) sind Teil von `glide_shell` 0.5.0. `ui_design`, `action_menu` und `runtime_config` reichen sie weiter und behalten Grenzen, Texte und Glide-Namen. Der Selbsttest prüft zehn Bereiche. Kein sichtbares Verhalten.
- **Glide Shell für Folgeprojekte (V1.68, D97, 21.11.2026):** `python -m glide_shell.selftest` prüft eine übernommene Shell mit echtem Tk auf dem Zielrechner, auch unter `python -O`. Der Demohost zeigt zusätzlich Fensterlage, Hell/Dunkel nach System und Rückgängig/Wiederholen. Neue Anleitung im Paket auf Deutsch und Englisch, die das Übernahmewerkzeug mitkopiert. `glide_shell` 0.4.0. Kein sichtbares Verhalten der App.
- **Shell-Bausteine nach D96 (V1.67, 21.11.2026):** `window_geometry` (Fenstergeometrie), `system_appearance` (Hell/Dunkel des Systems) und `redo_history` (Wiederholen-Stapel) sind Teil von `glide_shell` 0.3.0; `compact_mode`, `appearance` und `undo_history` reichen dieselben Objekte weiter. Laufzeittexte der Shell für Entwickler sind Englisch. Kein sichtbares Verhalten.
- **Shell-Paket 7: `motion` und Übernahmewerkzeug (V1.66, D95, 21.11.2026):** `motion` ist fünfter Baustein von `glide_shell` (`SHELL_VERSION` 0.2.0), der Demonstrationshost zeigt einen Übergang im eigenen `AfterScope`. `scripts/pflege/shell_uebernehmen.py` übernimmt das Paket mit Manifest in Folgeprojekte und prüft bestehende Kopien; lokale Änderungen bleiben ohne `--ersetzen` geschützt, seit V1.67 auch eigene Dateien, die eine neue Shell-Datei gleichen Namens überschreiben würde. Kein sichtbares Verhalten.
- **DE/EN-Zeichenimport, Symbolvorschau und Farbwahl (V1.65, 21.11.2026):** Symbolvorschau, Import- und Einfügevorschau, Ersetzen durch Import, Import als neue Zeichnung und Farbwahl folgen der aktiven Sprache; die Importzusammenfassung unterscheidet Einzahl und Mehrzahl. Standardtitel neuer Zeichnungen und Fehlertexte der Zeichenmodule bleiben unverändert. Offen im Zeicheneditor: Bildfolgen-Dialog und -Export, Journal-Untermenü, Modulfehlertexte.
- **Shell-Paket `glide_shell` und Demonstrationshost (V1.64, D95, 20.11.2026):** Die vier Shell-Bausteine liegen als Unterpaket `src/glide/glide_shell` mit eigener Paketversion 0.1.0; `python -m glide_shell.demo` startet einen Beispielhost nur aus Shell-Bausteinen. Folgeprojekte übernehmen den Ordner unverändert (Shell-Konzept §7). T330 belegt die Paketgrenze mit kopiertem Paket ohne Glide. Kein sichtbares Verhalten der App geändert.
- **DE/EN-Zeichendialoge (V1.63, 20.11.2026):** Farbe ersetzen, unbenutzte Farben, Zwischenstände, Zeichnung leeren, Referenzbild laden/neu rahmen/entfernen, Rahmen einpassen und Nachzeichnung prüfen folgen der aktiven Sprache, mit Einzahl/Mehrzahl statt „(n)“. Gespeicherte Zwischenstandsnamen und Aktionskennungen bleiben unverändert. Offen: Import-, Bildfolgen-, Symbolvorschau- und Farbwahldialoge sowie zwei „(n)“-Texte in Import und Austausch.
- **Shell-Restkopplung R3/R4 (V1.62, D94, 20.11.2026):** Alle 104 Zeitgeberaufrufe laufen über einen `AfterScope`, alle Dialoge über `modal_session.create_dialog`; direkt erzeugt wird nur noch der Tooltip. Die Sperrklinke steht auf 1 direktem Fenster und 0 Zeitgebern ohne Bereich. Kein sichtbares Verhalten geändert.
- **Shell-Restkopplung R2 (V1.61, D94, 20.11.2026):** 53 Zeitgeber der Wurzel, eigener Widgets und Dialoge laufen über einen `AfterScope` und enden mit ihrem Fenster; 11 bleiben ohne Bereich. `AfterScope` räumt am Widget abgebrochene Kennungen beim Planen auf. Die Sperrklinke zählt `_register_after`, `adopt` und `scope_for` jetzt korrekt als Bereich; die in V1.60 genannte Zahl 98 war zu hoch, richtig waren 64. Kein sichtbares Verhalten geändert.
- **Shell-Restkopplung R1 (V1.60, D94, 20.11.2026):** `modal_session.create_dialog` ist der gemeinsame Erzeugungsweg für Dialogfenster; 29 Dialoge nutzen ihn über die Fassade `ListApp._new_dialog`, direkte `tk.Toplevel` sinken von 46 auf 17. Eine Sperrklinke in `test_shell_importregel.py` verhindert neue direkte Fenster und neue Zeitgeber ohne `AfterScope`; der Modal-Vertrag hat 18 Fälle und zehn Gegenproben. Kein sichtbares Verhalten geändert.
- **Englische Benutzerdokumentation (20.11.2026):** `docs/user-guide/` enthält einen englischen Guide mit zwölf Themenseiten (Getting Started bis Troubleshooting) als kontrollierte Übersetzung von `docs/20_FUNKTIONEN.md`; die deutsche Quelle bleibt maßgeblich. Der Guide benennt den unvollständigen DE/EN-Oberflächenstand offen und führt noch deutsche Menü- und Dialogbeschriftungen kursiv mit englischer Erläuterung. Index, Pflegematrix, README, README.de und SUPPORT verweisen darauf; T299 `test_standpruefung.py` prüft Seitenliste, DE↔EN-Gegenverweise und Abschnittsanker in die deutsche Quelle; Glide-System V1.59 führt die erweiterte T299-Abdeckung. Keine App-, Datenformat-, Wiki- oder Releaseänderung.
- **PR-#156-Reparatur (20.11.2026):** Die gemeinsame `SavedFilters`-Enum-Normalisierung prüft gültige Speicherkennungen statt lokalisierter Anzeigenamen. Die Änderungen wurden in PR #156 am Merge-Commit `4b6bce08` nach `main` übernommen. Auf dem PR-Head bestanden Dokumentation/YAML/Stand, Linux-Grundstufe sowie Analyze Actions/Ruby; die Linux/Tk-9.1-Vollprüfung lief bei letzter Abfrage, mehrere native Accessibility-/UI-Jobs wurden übersprungen. `test_wissen33315.py`, alle 14 Ansichtenfälle einschließlich Persistenz und lokale CI-Grundstufe bestanden. Das ist kein Release oder Lieferwechsel.
- **DE/EN-Zeicheneditor-Status (V1.56-Teilstand, 20.11.2026):** Statuszeile, Werkzeug-/Muster-/Symmetrieangaben und Kernmeldungen für Auswahl, Kopieren, Undo und Redo folgen der aktiven Sprache; stabile Zeichen- und Aktionswerte bleiben unverändert. Dieser Teilstand ist mit der Fortsetzung in PR #157 enthalten. T118 prüft die Oberfläche, T329 die dynamischen Katalogschlüssel. App-Version 1.0.0 und Datenformat 26 unverändert; weitere Dialoge, externe Zeichenaktionen, dynamische Undo-Texte und menschliche Sichtprüfung bleiben offen.
- **DE/EN-Zeicheneditor-Steuerung (PR #157, gemergt 20.11.2026):** Werkzeugwahl, Anzeigeprofile, Referenz-/Vorschauknöpfe, Zoom- und Optionsmenüs sind in beiden Sprachen verfügbar; stabile Werkzeug-, Profil-, Muster- und Auswahlwerte bleiben unverändert. T118 prüft die Oberfläche und `test_i18n.py` die Katalogschlüssel. Animationsleiste, Mehr-Menü-Inhalte, weitere Zeichen-/Exportdialoge und menschliche Sichtprüfung bleiben offen; PR #157 ist als `55ad7e95` in `main`.
- **DE/EN-Zeicheneditor-Animation, Mehr-Menü, Paletten und Export (V1.58, 20.11.2026):** Animationsleiste, Bildauswahl, Abspieldialog, Pipettenhinweis der Kontextleiste, alle Einträge des Zeicheneditor-Mehr-Menüs, das Palettenmenü mit Speichern/Importieren/Exportieren/Löschen sowie Dateidialoge, Status- und Fehlertitel des PNG-, ICO-, SVG- und JSON-Exports folgen der aktiven Sprache. Palettenmeldungen unterscheiden Einzahl und Mehrzahl. Menübefehle, Paletten-IDs, Exportformate und Standard-Dateinamen bleiben unverändert. T118 ergänzt `drawing_more_locale` und `drawing_export_locale`. Offen bleiben das mit Seiten geteilte Journal-Untermenü, Import-, Referenz-, Nachzeichen-, Zwischenstands-, Bildfolgen- und Farbdialoge sowie Fehlertexte aus `glide_drawing`.

PR #154 bündelt Community- und Übergabeunterlagen sowie strukturelle Prüfungen. Die GitHub-Einstiege und Vorlagen werden nach dem Steps-Muster englisch zuerst angeboten; vollständige deutsche Gegenfassungen bleiben verlinkt. PR #154 ist offen und nicht gemergt; Remote-Prüfungen sind dem aktuellen Head zuzuordnen. Diese Änderungen aktivieren weder Wiki, Project, Funding, Tag/Release noch externe Kontofunktionen.

- Öffentliche GitHub-Projektseite: Die deutsche README wurde auf den Einstieg gekürzt; `README.en.md` ergänzt eine vollständige englische Fassung. Der Downloadstatus bleibt ausdrücklich unveröffentlicht.
- **English-first GitHub-Einstieg:** `README.md` ist nun die englische Primärseite, `README.de.md` die deutsche Fassung. Contributing- und Security-Einstiege haben ebenfalls englische Standarddateien und verlinkte deutsche Fassungen; Support, Verhaltensgrundsätze, PR-Vorlage und Issue-Formulare zeigen Englisch zuerst. Die GitHub-About-Beschreibung bleibt derzeit deutsch, weil GitHub die Änderungsanfrage mit HTTP 404 ablehnte.
- **Folgekorrektur Tooltip-Callback (Glide-System V1.54):** Der `<Motion>`-Callback der Tooltip-Bindung akzeptiert auch einen Aufruf ohne Eventobjekt. Die Linux-/Windows-Vollprüfung und der Windows-Paketbau bestanden auf dem finalen PR-#153-Head.
- **Folgekorrektur ButtonFlow (Glide-System V1.53):** Der ButtonFlow-Layoutdurchlauf beendet wiederkehrende, nicht aufeinanderfolgende Breiten mit der engsten beobachteten Breite und misst nach einer tatsächlichen Toplevel-Größenänderung neu. T312 prüft A-B-A-B-Zyklen. Der Fix ist Teil des final geprüften V1.54-Stands.
- **Folgekorrektur Dialogumbruch (Glide-System V1.48):** PR #152s Linux-Vollprüfung auf Head `f34fb73d` scheiterte erneut beim initialen Öffnen des Einstellungsdialogs (`schriftstile`). Der lokale Fix verschiebt die beiden Spaltenumbrüche hinter die anfängliche Fenstergeometrie; gezielter macOS-Test und 23 UI-Layout-Unit-Tests bestehen. Linux-Nachprüfung steht aus; keine App-Versions- oder Datenformatänderung.
- Werkzeugtest T299 prüft die Sprachumschaltung, Kernabschnitte, lokalen Datei-Links und englische Primärsprache der öffentlichen Einstiegspunkte.
- Mehrsprachigkeit (i18n DE/EN, Etappe 2): Zentrales i18n-Subsystem (`src/glide/i18n.py`, `de.json`, `en.json`) mit dynamischer Spracherkennung, Spracheinstellung, lokalisierten Menüs und ausgewählten Seitenleistenbeschriftungen. PR #148 ergänzt in `main` den Einstellungsdialog samt Auswahlwerten, Hilfen, Design-/Hintergrundnamen und Validierungsfehlern; PR #150 integriert weitere DE/EN-Flächen in Seiteneditor, Aktionsfeedback, Modifier-Beschriftungen, Aufgabeninspektor, Kalenderfelder, statische Editorstatusmeldungen und gemeinsames Editor-Mehr-Menü; gespeicherte Werte bleiben unverändert. Die vollständige Lokalisierung bleibt offen: weitere Dialoge, dynamische Undo-Toasts, Status-/Fehlertexte und Validierungsausnahmen sind teilweise deutsch. T329 prüft Katalogparität, Platzhalter, direkte App-Schlüssel und dynamische UI-Schlüssel.
- Installer & Paketierung (Etappe 3):
  - macOS: DMG-/TAR-Bauweg vorbereitet; die lokale Ad-hoc-Signatur ist keine Developer-ID-Signatur oder Notarisierung. Homebrew-Cask (`packaging/homebrew/Casks/glide.rb`) ist eine nicht eingereichte Vorlage.
  - Windows: Inno-Setup-Installer (`packaging/windows/glide_setup.iss`) mit stiller Installation (`/VERYSILENT`), Deinstallationsroutine und winget-Manifesten (`packaging/winget/manifests/s/Shaye/Glide/1.0.0/`) als technische Vorbereitung.
- KI-Agenten-Skill `glide-to-do` (Etappe 1): Exportierbarer und standardisierter KI-Skill für Claude Desktop, Cursor, Gemini CLI und Web-LLMs mit automatischer Prüfsummenvalidierung (`MANIFEST.json`).
- Veröffentlichung & CI/CD (Etappe 4): Automatisierte GitHub Actions Release-Pipeline (`.github/workflows/release.yml`) ist für Tags vorbereitet. Ein öffentliches Release und Release-Artefakte wurden nicht veröffentlicht.
- Qualitätssicherung & Systemregister: 100 Module (M001–M100), 329 Test-/Werkzeugdateien (T001–T329), Glide-System V1.54 auf `main` (PR #153). Der PR-#153-Head bestand die vollständige Linux-/Windows-Matrix und den Windows-Paketbau. Die nachgelagerten Main-/CodeQL-Prüfungen und der macOS-Paketbau auf Merge-SHA `a53e7790` sind davon getrennt und im QA-Bericht mit ihrem Live-Endstatus nachzuführen. Modulbudget WA-50 eingehalten. Main-, Liefer- und Freigabestand sind getrennt zu betrachten.
- **Gemini-Wissensbasis:** 20 thematische Module plus Index, Core Knowledge Pack, Source Manifest, Knowledge Gaps, Import Guide, Changelog und Audit-Summary unter `docs/ai/gemini/`. Englischsprachige, quellengebundene Ableitung des PR-#152-Snapshots `5631333a`; keine neue Produkt- oder Dokumentationsautorität. Zentrale Indexierung, relative Markdown-Links, Standregeln, Datenschutz und lokale CI-Grundstufe sind bestanden; der QA-Bericht dokumentiert die Grenzen einschließlich nicht abrufbarer Fremdpaket-Herkunft.
- **Glide-System V1.49 / T207 Diagnose:** `test_ui39.py` schreibt Fortschritts- und Stackdiagnosen, fängt einen blockierenden modalen Fehlerhinweis im Test ab, behält die Callback-Fehlerassertion und ergänzt einen isolierten `ui39`-Dispatch für Linux/Tk 9.1 und Windows/Tk 9.1. Der lokale macOS-Stack belegt den modalen Wartepfad, aber noch nicht die auslösende Callback-Ausnahme; beide GitHub-Vollprüfungen bleiben rot. Keine App-Version-, Datenformat- oder Paketfreigabeänderung.
- **Glide-System V1.50 / T207-Prüfnachtrag:** Der isolierte `test_ui39.py`-Dispatch besteht auf Linux/Tk 9.1 und Windows/Tk 9.1 bei aktiver Callback-Fehlerassertion. Die historischen Volltest-Timeouts und der lokale macOS-Callback-Auslöser bleiben ungeklärt; der aktuelle Linux-Volljob stoppte vor den Tests bei der Laufzeitinstallation. App-Version 1.0.0, Datenformat 26 und Paketfreigaben unverändert.
- **Glide-System V1.51 / T207-Diagnosekorrektur:** Der Tk-Callback-Collector wird nach der `ListApp`-Initialisierung erneut installiert, damit ein Fehlerhinweis des app-eigenen Handlers den Test nicht modal blockiert; Ausnahmen bleiben mit Traceback erfasst und per Assertion sichtbar. Fünf lokale Läufe bestanden danach auf macOS/Tk 9.0.3. Der vorherige `TypeError` wurde nicht reproduziert; seine Ursache und die remote Prüfung des korrigierten Testcodes bleiben offen. App-Version 1.0.0, Datenformat 26 und Paketfreigaben unverändert.
- **Glide-System V1.52 / Tk-Callback-Robustheit:** `bind_mousewheel` toleriert fehlende Eventobjekte und behandelt den ereignislosen Aufruf als folgenlos; `RoundedButton` toleriert sie bei Fokus-Neuzeichnung. Ein gezielter Tk-Callback wurde ohne Argumente für `<Button-4>`, `<Button-5>` und `<TouchpadScroll>` beobachtet; die Ursache der fehlenden Tcl-Substitution bleibt offen. `test_befunde330.py` prüft die ereignislosen Bindungsaufrufe, sechs lokale `test_ui39.py`-Läufe bestanden auf macOS/Tk 9.0.3, `test_linux_gegenproben.py` 4/4 und die CI-Grundstufe bestand nach Anpassung ihres Scroll-Mutationsankers. App-Version 1.0.0, Datenformat 26 und Paketfreigaben unverändert.


## 3.70.0 – 17.11.2026

Agenten-Skill `glide-to-do` komplettiert (WA-61 Pakete K3, K4, K5) und Meilensteinschnitt Release 1.0 (D93). Datenformat 26 und Austauschformat 2 unverändert.

- Skill-Paket K3 (Erweiterte Austauschfähigkeiten): Automatische Vorsicherung vor Create-Import (`vor_import_*.glidebackup`), Markdown-Seiten und -Notizen (`markdown` -> `rich_note` mit Aufgabenextraktion), Ordnerarten (`library`, `journal`, `standard`), Wiederholungsregeln (`repeat` tolerant EN/DE) und Erinnerungen (`reminder`). Neuer Integrationstest T327 (`test_austausch_k3.py`, 6/6 OK).
- Skill-Paket K4 (Bilder & Anhänge): ZIP-Container-Erkennung (`.glideexchange`, `.zip`) mit Zip-Slip-Schutz (`inspect_exchange_archive`), physischer Import von Anhängen für Ordner/Listen/Aufgaben in `ATTACHMENTS_DIR` mit automatischer Konfliktbereinigung (`store_attachment`), Galerielisten (`list_kind: "gallery"`), Seiten-Cover (`cover`), Markdown-Bildauflösung in Notizen, Paketausgabe (`write_exchange_package`) und atomare Rollback-Bereinigung. Neuer Integrationstest T328 (`test_austausch_k4.py`, 9/9 OK).
- Skill-Paket K5 (Verteilung & Ökosystem): Maschinenlesbares `MANIFEST.json` mit Hashes aller 18 Skill-Dateien, Verteilungsdokumentation `VERTEILUNG.md` für Claude Desktop, Cursor, Gemini CLI und Web-LLMs, Menüaktion Datei › Datenaustausch › KI-Skill exportieren … (`export_agent_skill`), GitHub Actions Release-Workflow packt `glide-to-do-skill-v$VERSION.zip` samt Prüfsummen.
- Meilenstein Release 1.0 (D93): Verbindlicher Meilenstein-Fahrplan `00_Arbeitsvorbereitung/Glide_Meilenstein_v1_Plan.md` und Tracking in GitHub Issue #129 verankert. Etappe 1 abgeschlossen, Vorbereitung für Etappe 2 (Mehrsprachigkeit i18n DE/EN).
- Prüfung & Systemregister: Glide-System auf V1.39 gehoben (328 Test-/Werkzeugdateien), Werkzeugtest T321 (18/18 OK), CI-Grundstufe 19/19 OK, Standprüfung 0 Befunde, 07-Lieferabgleich 0 Abweichungen.


## 3.69.0 – 16.11.2026

Ganzheitliche Dokumentations- und Übergabekonsolidierung, Audit-Bereinigung und Headless-CI-Absicherung. Datenformat 26 unverändert.

- Übergabe & Audit: `00_Arbeitsvorbereitung/Glide_Uebergabe.md` ganzheitlich und kontextbasiert für nachfolgende KI-Agenten ausgebaut (Status V1.36, D86–D90, 4 Shell-Bausteine, Skill WA-61/D92, Dokumentenautorität, priorisierte Handlungsfolge, Schutzregeln).
- Entwicklungsplan: `00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md` auf aktuellen Stand synchronisiert, Arbeitsvorrat bereinigt, Anker korrigiert (§21.107).
- Sicherheitsrichtlinie: `SECURITY.md` und `01_Repository/Glide/SECURITY.md` auf Stand 16.11.2026 synchronisiert.
- CI-Absicherung: `tests/unit/test_desktop_adapter.py` mit Headless-SkipTest-Absicherung für Display-freie Umgebungen ergänzt; Linux-Grundstufe (Tk 8.6) grün.
- Prüfung: Standprüfung 0 Befunde, Testkatalog V1.36 5/5, Unit-Tests 1.230/1.230 grün, Vertragstests 100 % grün, CI-Grundstufe mit 19/19 Schritten bestanden (Exitcode 0).
- Nachtrag 16./17.11.2026 (ohne Versionswechsel, PR #119): `test_desktop_adapter.py` prüft die Zwischenablage über eine Attrappe, weil der Test unter Windows/Tk 9.1 mit `0xC0000005` abstürzte und die echte Zwischenablage überschrieb; `test_ki_ausgabe_darstellung.py` (T325) läuft in der Vollprüfung mit (114 Suiten); Shell-Konzept, Architektur, Prüfliste und Übergabe nachgezogen; `test_desktop_adapter.py` führt die Testkennung T326 statt der schon vergebenen T313 (Glide-System V1.37).


## 3.68.0 – 16.11.2026

Shell-Paket 5: Aktionen, Menüs und Desktop-Adapter (`desktop_adapter.py`, D86, D88). Datenformat 26 unverändert.

- Neues Shell-Modul `desktop_adapter.py` (nur Standardbibliothek und `tkinter`): Lagert anwendungsneutrale Menü-, Tastaturkürzel- und Plattformfunktionen aus `app.pyw` aus (`build_menu_tree`, `DesktopMenuBar`, `launch_path`, `copy_to_clipboard`, `read_from_clipboard`, `format_accelerator`, `format_redo_accelerator`, `primary_modifier`).
- Plattformgerechte Menüleiste: Kapselt Menüaufbau, Windows-Kopfleiste (`custom_menubar`) mit Mnemonics und Popup-Behandlung sowie macOS/Linux-Systemmenübindung (`root.config(menu=menubar)`).
- Einhaltung des Modulbudgets (WA-50): Alle Funktionen bleiben unter 50 Zeilen und Schachtelungstiefe 15.
- Prüfung: Neuer Unit-Test `test_desktop_adapter.py` (T313, 13 Fälle), `test_shell_importregel.py` (T319) um `desktop_adapter` erweitert (7/7 grün). Modalvertrag (17 Fälle), Abbauvertrag (5 Fälle) und Fensterlebensdauer (9 Fälle) grün. Ergebnisse im [QA-Bericht](docs/07_QA_BERICHT.md#prüfstand-3680--shell-paket-5-desktop_adapterpy-16112026).


## 3.67.0 – 16.11.2026

Shell-Paket 4: Erscheinungsbild und Bedienelemente ausgelagert (`custom_controls.py`, D88). Datenformat 26 unverändert.

- Neues Shell-Modul `custom_controls.py` (nur Standardbibliothek und `tkinter`): Lagert die anwendungsneutralen Canvas-Bedienelemente `CanvasLabel`, `GlideCheckbutton`, `GlideRadiobutton`, `GlideListbox`, `GlideScale`, `ThemedAutoScrollbar` sowie die Hilfsfunktionen `rounded_rect_points`, `bind_resize` und `paint_canvas_backdrop` aus `app.pyw` aus (~1.440 Zeilen).
- Saubere Entkopplung: Farb- und Schriftanpassungen an den Hostzustand erfolgen über entkoppelte Callback-Hooks (`set_font_provider`, `set_ink_provider`, `set_backdrop_painter`). `app.pyw` re-exportiert alle Steuerelemente drop-in-kompatibel.
- Einhaltung des Modulbudgets (WA-50): Alle Funktionen bleiben unter 50 Zeilen und Schachtelungstiefe 15.
- Prüfung: Neuer Integrationstest `test_custom_controls.py` (T312, 11 Fälle), `test_shell_importregel.py` (T319) um `custom_controls` erweitert. Alle 7 Shell-Importregeln und der Modalvertrag (17 Fälle) grün. Ergebnisse im [QA-Bericht](docs/07_QA_BERICHT.md#prüfstand-3670--shell-paket-4-custom_controlspy-16112026).

## 3.66.0 – 16.11.2026

Zentrierter Agenten-Skill `glide-to-do`, strenge Datenformatkopplung und Darstellungsprüfung (WA-61, D91/D92). Datenformat 26 unverändert.

- Neuer Agenten-Skill `glide-to-do` unter `skills/glide-to-do/` nach dem Agent-Skills-Standard (`SKILL.md`, Hilfsskript, Referenzen, Beispieldateien, Einrichtungsanleitungen für Claude, OpenAI und Google).
- Strenge Datenformatkopplung: `abdeckung.json` ordnet jedes Feld des Aufgabenformats 26 verbindlich ein. Werkzeugtest T321 `test_agenten_skill.py` gleicht Skill-Regeln, Konstanten und Datenmodell ab; Formatänderungen ohne Skillanpassung werden in der CI abgewiesen.
- Zentrales Prüfwerkzeug T323 `tests/tools/ki_ausgabe.py` und Werkzeugtest T324 `test_ki_ausgabe.py`: prüft KI-Ausgaben in vier Stufen auf Format, Glide-Regeln, Import und Anzeige.
- Vollprüfungs-Integrationssuite T325 `tests/integration/test_ki_ausgabe_darstellung.py`: prüft alle Skill-Beispiele, Formatgrenzen und fehlerhafte Ausgaben mit echter Tk-Oberfläche, Speichern, Prozessneustart und Anzeigeablesung.
- Entwicklungs-Skill `glide-aufbau` (`.claude/skills/glide-aufbau/`) und Referenz `glide-aufbau.md` als strukturierte Einstiegshilfe zum Verständnis von Glides Daten- und Objektmodell.
- Prüfung: Werkzeugtests 21/21, Skilltest 15/15, Ki-Ausgabeprüfung 6/6, Vollprüfungs-Integrationssuite grün. Ergebnisse im [QA-Bericht](docs/07_QA_BERICHT.md).

## 3.65.0 – 16.11.2026

Fokusrückgabe nach modalen Dialogen (D87). Datenformat 26 unverändert.

- Nach dem Schließen eines modalen Dialogs liegt der Tastaturfokus wieder auf dem Feld, das ihn vorher im aufrufenden Fenster hatte – auch bei Unterdialogen über einer Maske. Bisher hing das vom Fenstermanager oder vom einzelnen Aufrufer ab.
- Die Shell (`modal_session.py`) merkt sich den Fokus mit `remember_focus` und gibt ihn mit `return_focus` zurück. Ist das Feld inzwischen verschwunden, erhält das Fenster den Fokus; ein drittes Fenster, das der Dialog geöffnet hat, behält ihn. Aufrufer, die danach selbst einen Fokus setzen, behalten das letzte Wort.
- Prüfung: `test_modalvertrag.py` mit 17 statt 13 Fällen und neun statt sechs Gegenproben. Ergebnisse im [QA-Bericht](docs/07_QA_BERICHT.md#prüfstand-3650--fokusrückgabe-16112026).

## 3.64.0 – 15.11.2026

Shell-Paket 3c: Zeitgeber gehören einem Fenster oder einer Ansicht. Sichtbares Verhalten und Datenformat 26 unverändert.

- Neues Tk-Modul `window_lifetime.py` (nur Standardbibliothek und `tkinter`): Ein Zeitgeberbereich führt die Zeitgeber eines Widgets, bricht sie mit dem Widget ab und nimmt danach keine neuen an. `ListApp.after_scope` und `_register_after` sind Fassaden.
- Sieben Zeitgeber, die bisher an keiner Stelle geführt wurden, gehören jetzt einem Bereich: zuletzt geöffnete Seiten, Abholen und Abgleich des Hintergrundverlaufs, festes Layout, leere Rahmen, Symbole der Systemnavigation und die Dreieckmarker der Bäume.
- Prüfung: `test_fensterlebensdauer.py` (neun Fälle, sechs Gegenproben), `test_shell_importregel.py` mit der zentralen Liste der Shell-Module (D86); der Abbau-Vertragstest prüft zusätzlich das Schließen bei offener Rückfrage. Ergebnisse im [QA-Bericht](docs/07_QA_BERICHT.md#prüfstand-3640--shell-paket-3c-15112026).

## 3.63.2 – 15.11.2026

Zweite Korrekturversion nach dem CI-Volllauf: Befunde, die erst nach der Lieferung von 3.63.1 sichtbar wurden. Datenformat 26 unverändert.

- Kompaktkopf: Suche, Erfassung, Menü und Normalansicht sind alle 28 px hoch wie der „…“-Knopf nach D85. Zuvor stand der Menüknopf mit 28 px zwischen 38 px hohen Nachbarn (`test_arbeitsmodi`, Fall `kompakt`).
- Bereichspfeile der Seitenleiste stehen auch unter Linux auf der Großbuchstabenmitte: Die Ausrichtung des gezeichneten Dreiecks brach ab, wenn die Symbolschrift ▾ nicht enthielt (Linux-CI `test_uiux_paket` b09, 1,17 px).
- Version und aktuelle Fixtures auf 3.63.2 angehoben. Prüfungen und Grenzen im QA-Bericht.

## 3.63.1 – 15.11.2026

Korrekturversion: Der CI-Volllauf 3.63.0 stoppte unter Linux bei `test_features323`; dahinter lagen weitere Befunde. Datenformat 26 unverändert.

- Der Anzeigeknopf der Zeichenleiste zeigt nur den Profilnamen mit Menümarker („Standard ▾“). Mit „Anzeige: …“ (180 px) passten die drei Pflichtknöpfe bei 860 × 700 nicht (`test_mindestgroesse330`). `test_features323` erwartet die Tagespfeile ◂/▸.
- Zeilenaktionen werden beim Scrollen nur umgesetzt statt alle Knöpfe und Bänder zu entfernen und neu zu setzen. Das Scrollen der Liste kostete seit den Zeilenbändern etwa 85 statt 50 ms je Bild (`test_tempo330`, Windows/Tk 9); jetzt wieder ~50 ms, die Tabelle ~18 statt 41 ms. `test_kompression330` und `test_notizbereich330` prüfen Klapppfeil und Spaltentitel gegen die aktuellen Konstanten.
- `test_bedienung33316` erlaubt die von D84 gewollten gemeinsamen Dreieckzeichen ausdrücklich, auch „Verspätet“ = „Nach oben“ (▴). Gleiche Nutzung soll nicht in unterschiedlichen Zeichen auseinanderlaufen (Inhaber 15.11.2026).
- Version und aktuelle Fixtures auf 3.63.1 angehoben. Prüfungen und Grenzen im QA-Bericht.

## 3.63.0 – 15.11.2026

Mit `main` 3.62.0 zusammengeführt: 3.63.0 enthält die Änderungen aus 3.61.0 und 3.62.0. Entscheidungen des Kandidaten heißen D84/D85 (zuvor D81/D82), der Systemkatalog V1.28/V1.29. Veraltete Dokumentstellen zu Blätterzeichen, Zeilenaktionen und Zeicheneditor sind korrigiert; Nachweis im [QA-Bericht](docs/07_QA_BERICHT.md#zusammenführung-3630-mit-main-3620-15112026).

Nachabnahme desselben lokalen Versionskandidaten:
- Bereichsüberschriften und Angeheftet verwenden die Größe der Ordnerdreiecke. Vor-/Zurück-Knöpfe verwenden größere Glyphen aus dem Symbolbegleiter.
- „…“-Knöpfe ohne Outline und mit kompakter Grundhöhe; die Aktionsspalte setzt Zeilenhover und Auswahl nahtlos fort, ohne weißes Knopffeld. Knopfhover übernimmt den Hover für die ganze Zeile.
- Benachrichtigungen: „Alle bis morgen“ verschiebt aktuell offene Aufgaben- und Tageshinweise auf morgen 09:00 Uhr Ortszeit. Bereits geplante Zukunftstermine bleiben erhalten; zukünftig aufgeschobene Tageshinweise werden nicht mehr im offenen Badge gezählt.
- Zeicheneditor: persistierte Anzeigeprofile Standard, Erweitert, Animation und Bilder pixeln. Standard behält Grundwerkzeuge, Erweitert zeigt beide Zusatzleisten, Animation zeigt die Bildfolge, Bilder pixeln die Referenzaktionen. Mehr-Menüs erhalten die ausgeblendeten Funktionen.
- Tabellen: Baumspaltenüberschriften berücksichtigen den Indikatorplatz. Eigene Drag-Handler lassen native Kopf-/Trennlinienklicks wieder passieren; Sortierung wechselt tatsächlich auf-/absteigend.
- Gezielte Bedien-/Geometrie-/Fehlerprüfungen im QA-Nachweis; Systemkatalog V1.29. App- und Datenformatversion bleiben 3.63.0 / 26.

- Kleine, gefüllte Dreiecke (Inhaberwahl B) ersetzen die unterschiedlichen Outline-/Vollmarker. Bereichsüberschriften, Angeheftet und Auswahlfelder teilen die flache Rasterform mit allen ttk-Baumansichten; Größen folgen der Schrift.
- Appweite Dreieckzeichen für Navigation, Sortierung und weitere Beschriftungen auf die kompakte gefüllte Familie vereinheitlicht. Aufklapptext in gespeicherten Seiten bleibt unverändert.
- Version und aktuelle Fixtures auf 3.63.0 angehoben; Datenformat 26 unverändert. Prüfungen und Grenzen im QA-Bericht.

## Prüfwerkzeuge – 14.11.2026 (nach 3.62.0)

- **Abbauvertrag:** `test_abbauvertrag.py` schließt eine vollständige App über den normalen Weg und belegt: Hauptfenster abgebaut, Datensperre frei, kein Zeitgeber und kein später Rückruf danach; dazu drei Gegenproben. Teil von `SUITEN`. Vorstufe zur Fensterlebensdauer in der Shell. [QA-Bericht](docs/07_QA_BERICHT.md#abbau-vertragstest-auf-3620-14112026)
- App 3.62.0 und Datenformat 26 unverändert; Glide-System V1.27.

## 3.62.0 – 14.11.2026

- **Shell-Fundament, erster Baustein (Paket 3a):** Jeder modale Dialog wartet jetzt über das neue Modul `modal_session.py`. Es kennt nur Tk; Theme-Farbe, Bildschirmanteil und Fehlerprotokoll kommen von Glide. `run_modal`, `modal_over`, `ensure_dialog_min_width` und `bring_dialog_to_front` bleiben als Fassaden in `ListApp`, ihre 58 bzw. 6 Aufrufer sind unverändert. Verhalten unverändert.
- **Prüfungen:** `test_modal_session.py` prüft, dass das Modul nur Standardbibliothek und `tkinter` importiert. Die Gegenproben des Modalvertrags verändern jetzt das neue Modul.
- Glide-System V1.26; Datenformat 26 unverändert. Prüfumfang und Grenzen im [QA-Bericht](docs/07_QA_BERICHT.md#prüfstand-3620-14112026).

## Vertriebsentwürfe – 14.11.2026

- **Installation per Terminal (WA-60, Vorschlag):** Vorlagen für `winget install Shaye.Glide` und einen Homebrew-Cask aus den Release-Dateien unter `packaging/winget` und `packaging/homebrew`; nichts eingereicht, Prüfsummen bis zum veröffentlichten Release offen. Startmenüeintrag erst mit dem Inno-Setup-Installer. [Veröffentlichung](docs/10_VEROEFFENTLICHUNG.md#winget-und-homebrew-paketmanager-strategie)
- App 3.62.0 und Datenformat 26 unverändert.

## Prüfwerkzeuge – 14.11.2026

- **Modalvertrag:** `test_modalvertrag.py` hält fest, was `run_modal` und `modal_over` heute garantieren: echter Grab in 13 Fällen, dazu sechs Gegenproben; Teil von `SUITEN`. Vorstufe zum Shell-Paket Fenster/Modal/Abbau. [QA-Bericht](docs/07_QA_BERICHT.md#modal-vertragstest-auf-3610-14112026)
- App 3.61.0 und Datenformat 26 unverändert; Glide-System V1.25.

## 3.61.0 – 14.11.2026

- **Überlastungsgründe sichtbar (D81):** „Tag entlasten“ nennt unter der Vorher/Nachher-Bilanz je überplantem Tag die Gründe; ein entlasteter Tag zeigt die Gründe davor und „nachher nicht mehr überplant“. Die Einzahl lautet jetzt „1 Aufgabe ohne Aufwandsschätzung kann …“. [Handbuch](docs/20_FUNKTIONEN.md#tageskapazität-und-entlastung-seit-3550).
- **Datenordner nicht erreichbar (D82):** Statt still abzubrechen nennt Glide Pfad und Quelle (`datenordner.json` oder `GLIDE_DATA_DIR`) in einem Systemdialog und beendet sich, ohne etwas anzulegen. Ein Zeiger mit Byte-Order-Mark ist wieder gültig. [Datenvertrag](docs/06_DATA_BACKUP_MIGRATION.md#ablage).
- **Suche:** Zerlegt gespeicherte Umlaute und Akzente (NFD, etwa aus macOS-Dateinamen) werden gefunden und an der richtigen Stelle markiert.
- **Neuerungskarte:** Einträge für 3.61.0 und die sichtbaren Änderungen von 3.60.0; der Eintrag zu 3.55.0 verspricht keine Überlastungsgründe mehr.
- **Design Richtlinien:** neu geordnet mit Grundsätzen P1–P6, den sechs verbindlichen Lehren aus der Marktanalyse (D83) und einem Gestaltungsregister aller gestaltungsrelevanten Entscheidungen, Fachentscheidungen und Inhaberzitate.
- **Dokumentation:** Übergabe auf den aktuellen Stand gekürzt, Arbeitsvorrat im Entwicklungsplan, Marktbericht §16 mit den Bewegungen bis 14.11.2026, Prüfplan und Faktenkorrekturen aus der Dokumentationsprüfung; dieses CHANGELOG auf sieben ausführliche Versionen gekürzt.
- Glide-System V1.24; Datenformat 26 unverändert. Prüfumfang und Grenzen im [QA-Bericht](docs/07_QA_BERICHT.md#prüfstand-3610-14112026).

## Dokumentationspflege – 14.11.2026

- **Tagesbilanz:** Das [Handbuch](docs/20_FUNKTIONEN.md#tageskapazität-und-entlastung-seit-3550) beschreibt die tatsächliche Anzeige. Die mit 3.55.0 angekündigten Überlastungsgründe werden berechnet, aber noch nicht angezeigt; der Eintrag zu 3.55.0 bleibt als Verlauf stehen.
- **WA-49:** 3.55.0 brachte den ersten Schnitt, die Tk-freie Pfadauflösung. Erst seit 3.60.0 legt der Import keine Ordner mehr an; Menüaufschub und Zeigerlesen beim Import bleiben offen.
- **Datenordnerzeiger:** Der [Datenvertrag](docs/06_DATA_BACKUP_MIGRATION.md#ablage) nennt das Verhalten bei unerreichbarem Ziel und bei BOM als offenen Befund.
- **Prüfstand 3.55.0:** Nachtrag zu Version, Laufzeit und Quellhash der Messdateien im [QA-Bericht](docs/07_QA_BERICHT.md#prüfstand-3550-11112026).
- **Markt, Plan, Übergabe, Index:** Featurematrix auf 3.60.0 ergänzt und eine verschobene Tabellenzeile repariert. Planeinstieg, Statusverweise, Register WA-12/WA-49 und Risiko R1 auf den Code ausgerichtet. Befunde in der [Analyse §13.36](../../00_Arbeitsvorbereitung/Glide_Analyse.md#1336-gesamtaudit-gegen-code-und-dokumentation-14112026), Rest im [Plan §21.91](../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#2191-dokumentationskorrekturen-aus-dem-gesamtaudit-14112026).
- App 3.60.0, Datenformat 26 und Glide-System V1.23.1 unverändert.

## 3.60.0 – 13.11.2026

- **Marke und Projektseite:** Neues Glide-App-Symbol und zweifarbiges In-App-Logo. Die Fläche folgt der Themenfarbe, der Schatten bleibt eigenständig sichtbar. Der Showcase „Werkhaus West“ liefert einen bearbeitbaren Projektstand und 15 verschiedene Windows-Aufnahmen.
- **Showcase auf Linux:** Dieselben vier Studio-Motive liegen in den Demo-Sicherungen und Vorlagen als PNG vor. Galerie und Seitenbilder laden auch ohne externen JPEG-Decoder.
- **Seitenleiste:** Bei mehreren angehefteten Seiten passt Glide die Baumhöhen nach dem Layout an. Der Bereich „Zeichnungen“ bleibt dadurch auch bei eingeschränkter Fensterhöhe erreichbar.

- **Einstellungen mit „Kreativ“ in kleiner Schrift:** Der Einstellungsdialog öffnet auch mit DM Serif Display und der Schriftgröße „klein“ sofort. Vorher kreisten Umbruch und Spaltenbreite vor dem ersten Anzeigen endlos über drei Werte (gemessen unter macOS mit Tk 9.0.3). Die Tk-freie Regel `ui_design.settled_wrap_width` beendet die Runde bei einer wiederkehrenden Breite; das Ergebnis der übrigen Schriftkombinationen ist unverändert.
- **Fensterlage beim Start:** Die Lageregel der Normalansicht rechnet Tk-frei in `compact_mode.keep_visible`; `ListApp.clamp_geometry` bleibt die Fassade. Verhalten unverändert.
- **Import ohne Ordneranlage (WA-49):** Der Import von `app.pyw` legt auch mit `GLIDE_DATA_DIR` keine Ordner mehr an; das übernimmt der App-Start.
- **Prüfungen:** `test_startwege.py` hält als Teil von `SUITEN` Direktstart, Schnellstart und nachgestellten Paketstarter gegen vier künstliche Ablagen fest. `test_runtime_config.py` hält die drei Auflösungen des Bytecode-Ordners gleich. `test_arbeitsmodi.py` berücksichtigt zwei Eigenschaften von Tk 9.0 unter macOS.
- Glide-System V1.23.1; Datenformat 26 unverändert. Prüfumfang und Grenzen im [QA-Bericht](docs/07_QA_BERICHT.md#technische-vollprüfung-3600-auf-pc02-14112026).

## Dokumentationspflege – 13.11.2026

- Contributing-Einstieg und README-Navigation für Mitarbeit, Roadmap, Funktionen, Architektur, Entwicklungsablauf und Qualität ergänzt.
- Führende Dokumente und Änderungsfolgen in der [Pflegematrix](docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) zusammengeführt; Arbeitsregeln, Einstiege und Fachquellen darauf ausgerichtet.
- Shell-Konzept auf Zielarchitektur konzentriert, doppelte Modulaufzählungen ins bestehende Systemregister zurückgeführt und geplante Schnittstellen von vorhandenen Bausteinen abgegrenzt; Beschreibung von `RedoHistory` und den verbleibenden App-Kopplungen berichtigt.
- Glide-Systemkatalog als Dokumentationskorrektur auf V1.17.3 fortgeschrieben; App 3.55.1 und Datenformat 26 unverändert. Prüfumfang und Grenzen im [Nachweis](https://github.com/n05a-design/glide-to-do/blob/1fbf6a774fc75a7bc910926c76ef362c184d8d50/01_Repository/Glide/tests/qa-3.55.1/dokumentation_2026-11-13/README.md).

## 3.55.1 – 12.11.2026

- **Windows-Paketstart (lokaler Nachlauf, 13.11.2026):** Der Paketstart beschränkt den DLL-Suchpfad auf Anwendung, Paket und Windows-Systemverzeichnis. Die native Startprobe löst Pfadumleitungen vor dem Vergleich auf. Ein regulärer Paketneubau mit diesem Startskript steht aus.

- **Dateinamen unter macOS:** Die Speicherdialoge für JSON Canvas und App-Sicherung schlagen den Namen mit einfacher Dateiendung vor. Bestehende Sicherungen bleiben lesbar.

- **JSON-Canvas-Export:** Die aktive Pinnwand liefert ihre sichtbaren Karten, Positionen und Verbindungen. Der Export schreibt eine nutzbare Datei und zeigt die Formatgrenzen im Verlustbericht. Der Dateidialog und der Schutz der internen Daten sind über den App-Einstieg geprüft.

- **Tag entlasten:** Zielwahl und Rückmeldung stehen im festen Dialogfuß. Glide zeigt die Bilanz automatisch nach der Zielwahl. „Umplanen“ ist erst bei einer wirksamen Auswahl verfügbar. Fälligkeiten und gemeinsames Rückgängig bleiben erhalten.

## 3.55.0 – 11.11.2026

- **Neuerungskarte:** Die Startseite zeigt nach dem Update „Neu in Glide 3.55.0“ mit der Tagesbilanz und dem Fälligkeitserhalt. Nach „Gelesen“ bleibt der Eintrag unter Hilfe › Über Glide › Neuerungen verfügbar.

- **Tagesplanung & Kapazität (WA-12 / D57):** Transparente und handlungsorientierte Kapazitätsübersicht im Tagesentlastungs- und Planungsbereich (`planning.py`, `day_relief.py`, `app.pyw`). Exakte Berechnung von geplantem Aufgabenaufwand, belegter Kalenderzeit und verfügbarer Netto-Kapazität. Ungeschätzte Aufgaben werden transparent gesondert ausgewiesen und niemals heimlich als 0 Minuten gewertet. Konkrete Überlastungsgründe werden benannt. Im Entlastungsdialog wird die Fälligkeit von Aufgaben explizit als erhalten ausgewiesen (`Fälligkeit (bleibt)`), unterstützt von dynamischer Spaltenbreitenanpassung und atomarem Undo.
- **Architekturentkopplung & Initialisierung (WA-49):** Das Tk-freie Modul [`runtime_config.py`](src/glide/runtime_config.py) löst die Anwendungs-, Cache- und Logpfade auf. Die Pfadauflösung legt keine Verzeichnisse an. Windows verwendet für bestehende Daten weiterhin `%APPDATA%/Glide` und für den Cache standardmäßig `%LOCALAPPDATA%/Glide/Cache`.
- **Glide Shell Framework Vorbereitung:** Ausarbeitung des umfassenden Architektur- und Entkopplungskonzepts in [`docs/GLIDE_SHELL_FRAMEWORK_KONZEPT.md`](docs/GLIDE_SHELL_FRAMEWORK_KONZEPT.md) mit klarer Abgrenzung zwischen wiederverwendbarem Desktop-Fundament (Lifecycle, Window-Manager, Appearance, Widgets, Modal-Runner) und Glide-spezifischer Domäne sowie Entkopplung über Ports & Adapters.
- **System- und Testpflege:** Glide-Systemkatalog auf `V1.17` fortgeschrieben (`M095` `runtime_config.py`, `T313` `test_day_capacity.py`, `T314` `test_runtime_config.py`), 95 Quell- und 314 Testdateien, CI-Grundstufe 19/19 grün, Aufgabenformat 26 unverändert beibehalten.

## 3.54.0 – 10.11.2026

- Vollständige Fundortübersicht („Fundorte anzeigen …“, WA-21): listet für jede Aufgabe, Seite, Notiz, Liste und Zeichnung alle Verwendungen im Bestand auf (Heimatcontainer, Objektverweise, Textlinks, Aufgabenzeilen in Seiten/Notizen, Live-Listen, Aufgabenbeziehungen, Pinnwandkarten/-verbindungen und unverknüpfte Titelerwähnungen) samt Zielzustand, Öffnen im Haupt- oder Nebenbereich und direktem Verknüpfen unverknüpfter Erwähnungen.
- Pinnwand-Export als JSON Canvas 1.0 (`.canvas`, WA-07 / FP-07 Stufe 2): exportiert Bereiche als `group`-Knoten, Aufgaben-, Seiten-, Notiz- und Zeichnungskarten als `text`-Knoten mit stabilen Kennungen, Koordinaten, Maßen und Farben sowie Verbindungen als `edges`, begleitet von einem ausdrücklichen Verlustbericht über nicht abbildbare Glide-Metadaten.
- Klassischen Tk-Restbestand vollständig abgelöst (`Sperrklinke = 0`, UI-Feinschliff §21.76): alle 28 `Checkbutton`-, 2 `Radiobutton`-, 4 `Listbox`- und 1 `Scale`-Instanzen durch themengerechte Eigenzeichnungen (`GlideCheckbutton`, `GlideRadiobutton`, `GlideListbox`, `GlideScale`) ersetzt und in `altbestandteile.py` dauerhaft gesperrt.

## 3.53.0 – 10.11.2026

- Schrift- und Symbolprüfungen erweitert: alle vier auswählbaren Schriftfamilien werden mit sämtlichen UI-Symbolen in normalem und fettem Tk-Gewicht auf die tatsächlich verwendete Glyphenfamilie geprüft.
- `symbolpruefung.py` untersucht die vier Schriftstile statt nur der aktuell gewählten Familie; die lokale QA-Zuordnung benennt direkte Tests, indirekte Geometrieprüfungen sowie native und menschliche Abnahmegrenzen.
- Versionswechsel von 3.52.0 auf 3.53.0. Die plattformübergreifende Vollmatrix und menschliche Abnahme sind weiterhin Freigabetore.

## Frühere Versionen (verdichtet)

Vollständig beschrieben sind die sieben neuesten Versionen; ältere stehen verdichtet in der Tabelle darunter. Ihre ausführlichen Einträge, Verträge und Nachweise trägt Git (3.33.13–3.33.16 im Commit `6098877`, ältere im Stand vor dem 03.10.2026). Das aktuelle Verhalten beschreiben die [Funktionen](docs/20_FUNKTIONEN.md).

Datenformate und ihre Felder: [Daten und Migration](docs/06_DATA_BACKUP_MIGRATION.md#formatstufen).

| Version | Datum | Kern |
|---|---|---|
| 3.52.0 | 10.11.2026 | Vier Schriftstile (Rubik, DM Mono, DM Serif Display, Charis SIL), Schriftgewicht unabhängig von der Größe, Kopflogo und Akzente in der Themenfarbe. |
| 3.51.0 | 09.11.2026 | Die vier Plus-Knöpfe in der Seitenleiste erscheinen im Ruhezustand ohne Kontur. |
| 3.50.7 | 08.11.2026 | Produktkommunikation, MPL-2.0 und Validierung |
| 3.50.6 | 07.11.2026 | Menschliche Abnahme am Mac (D66–D71) |
| 3.50.5 | 05.11.2026 | Abnahmekorrekturen und Suchfelder |
| 3.50.4 | 05.11.2026 | Neuer Stand für die fortgesetzte menschliche Abnahme |
| 3.50.3 | 05.11.2026 | Korrekturen aus der menschlichen Abnahme |
| 3.50.2 | 03.11.2026 | Versions- und Ablageabgleich |
| 3.50.1 | 03.11.2026 | Themenflächen und lesbarere Schriftstile |
| 3.50.0 | 02.11.2026 | Erster öffentlicher Stand |
| 3.49.0 | 28.10.2026 | Tagesplanung, Verweise und geschützter Wiederanlauf |
| 3.48.0 | 27.10.2026 | Tagesnavigation, Mehrfachfelder und Verweise |
| 3.47.0 | 27.10.2026 | Mehrfachplanung und Nebenansichtsverlauf |
| 3.46.0 | 27.10.2026 | Tagessteuerung und Nachschlagen |
| 3.45.0 | 25.10.2026 | Sicherungsübersicht, Arbeitsmodi und Speicherstatus |
| 3.44.0 | 22.10.2026 | Wiederholen, eigene Rhythmen, Ansichten, Seitenkarten, Erwähnungen, KI-Aufträge und Markdown-Export |
| 3.43.1 | 16.10.2026 | Kürzel in Listen unter Linux/Tk 9.1 |
| 3.43.0 | 16.10.2026 | UI-/UX-Paket aus Nutzerbeobachtungen |
| 4.0.0 (Vorbereitung, keine Lieferung) | ab 15.10.2026 | Barrierefreiheit: eigene Tk-9.1-Laufzeit mit Patches, Reader- und Zustandsgegenproben; Stand im Entwicklungsplan (Paket 8) |
| 3.42.0 | 13.10.2026 | Eigenständige Entwicklungspakete |
| 3.41.0 | 13.10.2026 | Notion-Import und Seitenwiederherstellung |
| 3.40.0 | 13.10.2026 | Pixelanimation |
| 3.39.1 | 13.10.2026 | Wiederholungen richtig erfassen und austauschen |
| 3.39.0 | 12.10.2026 | Tagesplanung mit belegter Zeit |
| 3.38.0 | 11.10.2026 | Aufgaben unmittelbar bearbeiten |
| 3.37.0 | 10.10.2026 | Logo und Symbole |
| 3.36.0 | 10.10.2026 | Fundament und Tempo |
| 3.35.0 | 09.10.2026 | Pixel und Austausch |
| 3.34.0 | 09.10.2026 | Wissen und Seiten |
| 3.33.21 | 09.10.2026 | Ruhige Oberfläche |
| 3.33.20 | 09.10.2026 | Komfort im Alltag |
| 3.33.19 | 09.10.2026 | Tempo |
| 3.33.18 | 08.10.2026 | Seiten im Alltag (G28/G09/U08): Live-Listen zeigen Originalaufgaben samt Unteraufgaben direkt in Seiten. |
| 3.33.17 | 07.10.2026 | Wissen und Woche: eingebetteter Kalender, Kapazität/Zeitfenster, lokale Objektverweise und Rückverweise; Format 22 |
| 3.33.16 | 07.10.2026 | Bedienkomfort: eine Palette für Inhalte und Aktionen, höchstens vier Kopfknöpfe, einklappbare Hinweise, Bibliothekswege, Bearbeitungstag in der Datumsspalte, eindeutige Symbole (U01/U02/U13/U14/U16/U22/U24) |
| 3.33.15 | 07.10.2026 | Aufgaben im Wissen: echte Aufgaben im Notiztext, Übernahme in Listen mit erhaltenen IDs, „Aus Seiten“ (G29/G31/G32); Format 21 |
| 3.33.14 | 07.10.2026 | Tagesvorschlag „Was passt heute?“, geführter Tagesbeginn, Zeitblöcke per Tastatur, Fokus mit genau einmal gebuchter Zeit (AU01/AU03/H-02/G05) |
| 3.33.13 | 07.10.2026 | Gemeinsames Menü „Einplanen“ und verfügbare Zeit in allen Planungswegen (KO01/AU02, `planning.py`) |
| 3.33.12 | 06.10.2026 | Titel vor Kennzahlen, Herkunft rechts in Heute (U10/U19), erste Gestaltungsskala (OB01); ausführlicher Stand in Git |
| 3.33.11 | 06.10.2026 | Gezielter Speichervergleich (P08b), stabile Aktionskennungen, U03/U07; ausführlicher Stand in Git |
| 3.33.10 | 06.10.2026 | Kennzahlen und Messwerte je Aufbau wiederverwenden (P09b); ausführlicher Stand in Git |
| 3.33.9 | 05.10.2026 | Gemeinsamer Speichervergleich (P08a); ausführlicher Stand in Git |
| – | 05.10.2026 | Windows-Prüfung und Befunde festgehalten, App unverändert; ausführlicher Stand in Git |
| 3.33.8 | 05.10.2026 | Windows-Layout, Prüflaufzeit, Formatsicherung mit Inhaltsvergleich; ausführlicher Stand in Git |
| 3.33.7 | 05.10.2026 | Inhaltssuche in der Palette (G14 erste Stufe); ausführlicher Stand in Git |
| – | 03.10.2026 | Aufräumen der Ablage, App unverändert; ausführlicher Stand in Git |
| 3.33.6 | 02.10.2026 | Heute/Demnächst und Tagesmodi (D14); ursprüngliche Mac-Abnahme im festen Git-Stand |
| 3.33.5 | 02.10.2026 | Eisenhower-Gruppierung mit erhaltener Fälligkeit (D13); ausführlicher Stand in Git |
| 3.33.4 | 02.10.2026 | Wiederholungen in der Schnelleingabe mit erstem Termin und Feldchip; ausführlicher Stand in Git |
| 3.33.3 | 02.10.2026 | Deutsche Schnelleingabe mit Feldchips (G01, D10); ausführlicher Stand in Git |
| 3.33.2 | 02.10.2026 | Startseite Ruhig und beschleunigter Aufbau; ausführlicher Stand in Git |
| 3.33.1 | 01.10.2026 | Vier Seitenleistenbereiche, Fensterbedienung, Logo und Schaltflächen nachgezogen; ausführlicher Stand in Git |
| 3.33.0 | 01.10.2026 | Tk-freies Fundament: gemeinsame Formatsicherung, Bereichsregeln, SVG-Geometrie und Startseitenkacheln |
| 3.32.3 | 01.10.2026 | Bibliothek und Aktionsleiste behalten unveränderte Karten (Refresh bei 1.000 Aufgaben 776 → 5 ms); aktiver Showcase „Parkquartier“; Beschlüsse D09–D17 |
| 3.32.2 | 30.09.2026 | Drag-and-drop in allen Seitenleistenbereichen (D04); Schriftwerte je Tk-Interpreter zwischengespeichert |
| 3.32.1 | 30.09.2026 | Klappzustände von Labelgruppen, Fächern und Bereichen bleiben erhalten; Klapppfeile per Tastatur; D01–D06 übernommen |
| 3.32.0 | 30.09.2026 | ICO-Export, Aseprite-/ASE-Paletten, selbstfüllende Platzhalter, Tagesabschluss; Hänger bei Menübefehlen und Bildseiten behoben; Pflegewerkzeuge |
| 3.31.0 | 30.09.2026 | Rückmeldungen R1–R11: Menüdialoge öffnen wieder, Editor mit Blockaktionen, Farben nach Bedeutung, schnellere Übersicht |
| 3.30.0 | 25.–29.09.2026 | Modernisierung: Pixel-Werkstatt, Startseite zum Anpassen, Pinnwand als Board, Notizbuch, Seiten mit Bildern, Galerien, Tk 9, Ziehen aus Finder/Explorer, Systemmitteilungen, zehn Designs, Logo; **Format 20** |
| 3.29.0 | 24.09.2026 | Zeichnung als eigene Listenart mit Referenzbild; **Format 19** |
| 3.28.0 | 23.09.2026 | Ordnertypen und Tagebuch (später Notizbuch); **Format 18** |
| 3.26.0 | 21.09.2026 | Notizen als Listenart, Begleiter Gismo, Lizenzentwurf; **Format 17** |
| 3.25.0 | 19.09.2026 | „Form follows function“: Übersicht und Hierarchie, Startseite mit Kacheln und gezeichneter Figur |
| 3.24.0 | 19.09.2026 | Kürzere Navigation; Pinnwand mit Mehrfachauswahl und gerichteten Verbindungen |
| 3.23.0 | 18.09.2026 | Zusammenhalt vorhandener Funktionen (46 Punkte) |
| 3.22.0 | 17.09.2026 | Checkliste je Aufgabe; **Format 16** |
| 3.21.0–3.21.4 | 14.09.2026 | Kalenderimport aus ICS, Serienende ohne UTC-Versatz, Beispielbestand testbar, Standprüfung |
| 3.20.0 | 14.09.2026 | Kalenderausgabe als ICS |
| 3.19.0 | 13.09.2026 | Dauerhafter Änderungsverlauf; **Format 15** |
| 3.18.0 | 13.09.2026 | CSV-Import mit Spaltenzuordnung |
| 3.17.0 | 13.09.2026 | Druck- und PDF-Ausgabe |
| 3.16.0 | 13.09.2026 | Vollständiges App-Backup (`.glideapp`) |
| 3.15.0 | 13.09.2026 | Tagesplanung und Tageskapazität |
| 3.14.0 | 13.09.2026 | Bearbeitungstag und geschätzter Aufwand; **Format 14** |
| 3.13.0 | 13.09.2026 | Tabellenansicht |
| 3.12.0 | 13.09.2026 | „Mein Tag“ (seit 3.33.6 „Heute“) |
| 3.11.0 | 13.09.2026 | Schnellerfassung und gespeicherte Filter |
| 3.10.0 | 13.09.2026 | Reiter und Pinnwand |
| 3.9.0 | 12.09.2026 | Einheitliche Oberfläche, Einstellungen, Hell/Dunkel |
| 3.8.0 | 12.09.2026 | Lokale Erinnerungen, Aufmerksamkeit in Taskleiste und Dock; **Format 13** |
| 3.7.0 | 07.–12.09.2026 | Kompakte Kacheln, Anhänge an Listen und Ordnern, dynamische Übersicht; **Format 12** |
| 3.6.0 | 06.09.2026 | Kachelübersicht der Listen, Jahresanzeige |
| 3.5.0 | 05.09.2026 | Wiederkehrende Aufgaben; **Format 11** |
| 3.4.0 | 05.09.2026 | Startseite neu: Uhr, Tagesziel, Schnellzugriffe, Bestand, Listenfarben |
| 3.3.0 | 04.09.2026 | Ansicht „Labels“ |
| 3.2.0 | 04.09.2026 | Keine Übernahme aus Altordnern; zentrale Textzeichen |
| 3.1.0 | 04.09.2026 | Aufräumversion ohne neue Funktion |
| 3.0.0–3.0.2 | 03.09.2026 | Neue Oberfläche (Inhalt nach oben, kein Schwarz im Hellmodus); Gruppen benutzbar, Mehrmonitor-Dialoge |
| 2.12.0 | 03.09.2026 | Ruhigere Eingabemaske |
| 2.11.0 | 03.09.2026 | Papierkorb auch für Punkte, Mehrfachauswahl, Uhrzeit; **Format 10** |
| 2.10.0 | 03.09.2026 | Label-Chips, verlustfreier TXT-Rundlauf |
| 2.9.0 | 03.09.2026 | Verschachtelte Ordner, Long-Task-Details |
| 2.8.0 | 02.09.2026 | Verspätet, Long-Task, Zwischenüberschrift, Anlage-Dialog |
| 2.7.0–2.7.2 | 02.09.2026 | Papierkorb für Listen und Ordner, Labels; **Format 7** |
| 2.6.0 | 01.09.2026 | Gruppen; **Format 6** |
| 2.5.1–2.5.5 | 31.08.–02.09.2026 | Ordneransicht, fester Eingang, Kontextmenü, „In Bearbeitung“, Anhangspfade; **Format 5** |
| 2.5.0, 2.4.1 | vor 31.08.2026 | Zwischenstand und Ausgangsstand |
