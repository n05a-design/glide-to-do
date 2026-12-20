# Pflegewerkzeuge

Stand 20.12.2026 · Glide 1.4.0 · Aufgabenformat 27

**Versionspflege 3.49.0:** `versionswechsel.py --ohne-ablagekuerzung` erhält ältere lokale Nachweise bei einem Versionswechsel; der Schalter ersetzt die gesonderte Ablageprüfung nicht. In dieser Featurephase bleiben alte WA-41-Referenzen und tatsächliche Lieferungen erhalten. Allgemeine eingefrorene Voll-/Lastläufe starten über `python -B tests/tools/gesichert_pruefen.py --art voll` bzw. `--art speicherlast`, siehe [Werkzeuge](../../tests/tools/README.md).

Werkzeuge für jede Arbeitsrunde und für Messungen. Sie legen keine
Archivkopien an: Vorfassungen von Fixtures, Showcase, Vorlagen und Dokumenten
trägt Git. Ausnahme auf Benutzerauftrag 05.11.2026: bisherige Logos unter `20_Grafik_Master/01_Logo/Archiv`. Reguläres Versionsarchiv ist `07_Python-Versionen/Archiv` mit den
Hauptdateien der sieben neuesten Versionen; Nachweise unter `tests/qa-*` und
Releaseplanungen gelten ebenfalls für sieben Versionen, Fensterbilder für drei
(Entscheidung des Inhabers vom 03.10.2026). Die CI-Grundstufe prüft das
([`ablagegroesse.py`](../../tests/tools/ablagegroesse.py)).

| Werkzeug | Wozu | Aufruf |
|---|---|---|
| [versionswechsel.py](versionswechsel.py) | Hebt die Version: `VERSION`, `APP_VERSION`, Versionsprüfungen der Tests, Beispieldaten, Rundgang, Showcase, Vorlagenkatalog, neue Releaseplanung und die Standangaben aller fortgeschriebenen Dokumente; ohne Archivkopien; kürzt zum Schluss die Ablage | `python3 scripts/pflege/versionswechsel.py 3.33.0 01.10.2026` |
| [showcase_abgleich.py](showcase_abgleich.py) | Prüft den aktiven Showcase über tatsächlichen Import/Neustart und kopiert Basis, Vorlagen, Anleitung und Starter nach `05_Probelisten_Testdaten/Showcase`; ohne Archivkopien, SHA-256, kein Eingriff in den bearbeiteten Arbeitsstand. `--vordergrund` erlaubt auf dem Mac echten Fensterfokus für die Tastaturprüfung | `python3 -B scripts/pflege/showcase_abgleich.py` |
| [logo_abgleich.py](logo_abgleich.py) | Verteilt die aktuellen Logo-SVGs bytegleich und erneuert PNGs, ICO, Paketsymbole und Favicons; `--pruefen` meldet Abweichungen ohne Änderungen | `python3 -B scripts/pflege/logo_abgleich.py` |
| [vorlagen_englisch.py](vorlagen_englisch.py) | Erzeugt den englischen Vorlagenkatalog `glide_vorlagen.en.glidetemplates` aus dem deutschen (D93): übersetzt nur sichtbare Texte über `vorlagen_en.json` und feste Satzbausteine, Kennungen, Farben, Termine und Speicherpfade bleiben gleich. `--pruefen` meldet einen veralteten Katalog oder einen fehlenden Satz; `test_i18n.py` prüft dasselbe | `python3 -B scripts/pflege/vorlagen_englisch.py` |
| [vorlagen_l4.py](vorlagen_l4.py) | Pflegt die drei zweisprachigen L4-Referenzvorlagen (`Format 26`-Bestände in Vorlagenformat 2) im deutschen Vorlagenkatalog und schreibt `vorlagen_en.json` nach; `--pruefen` gleicht nur ab | `python3 -B scripts/pflege/vorlagen_l4.py [--pruefen]` |
| [framework_checkpoint.py](framework_checkpoint.py) | Erzeugt und prüft unveränderliche `CHECKPOINT.json`-Snapshots (Format 2) von `glide_shell` + `glide_bento` inklusive Schnittstellenvergleich und SHA-256-Manifest (`--commit` für Git-Blob-Bytes) | `python3 -B scripts/pflege/framework_checkpoint.py [--commit <Rev>] <Zielordner>` bzw. `--pruefen <Zielordner>` |
| [shell_uebernehmen.py](shell_uebernehmen.py) | Übernimmt das Paket `glide_shell` in ein Folgeprojekt (D95): kopiert `glide_shell/*.py`, Anleitungen (`*.md`) und MPL-2.0-Lizenz mit `SHELL_MANIFEST.json` (Paketversion, Systemversion, Quell-Commit, SHA-256); reproduzierbar via `--commit <Rev>`, Schutz vor unsauberer Quelle (Exit 3, `--unsauber-erlauben`); `--pruefen` meldet Status und zusätzliche Module, Überschreiben via `--ersetzen`; Ziele im Quellbaum abgelehnt; seit Shell 0.7.0 übernimmt `--mit-bento` zusätzlich `glide_bento` mit `BENTO_MANIFEST.json` und legt es nur bei passender `SHELL_MIN_VERSION` an | `python3 -B scripts/pflege/shell_uebernehmen.py [--commit <Rev>] <Quellordner>` |
| [arbeitsstand_sichern.py](arbeitsstand_sichern.py) | Sichert einen nicht committeten Arbeitsstand vollständig: `git diff --binary` (Änderungen, Löschungen, Umbenennungen, Binärdateien), Kopie neuer nicht ignorierter Dateien, `MANIFEST.json` mit Ausgangscommit, Branch und SHA-256; verweigert mögliche Geheimnisse; prüft vorab den freien Speicher (Reserve `--reserve-mb`, Standard 1024, Exitcode 4), schreibt in einen Zwischenordner und meldet Erfolg erst nach dem Abgleich mit dem Manifest; `pruefen` vergleicht die Sicherung, `wiederherstellen` klont in einen leeren Ordner und prüft jede Datei. Ziel außerhalb OneDrive und außerhalb der Arbeitskopie | `python3 -B scripts/pflege/arbeitsstand_sichern.py sichern %USERPROFILE%\gq\sich --name <Kennung>` |
| [abgleich_07.py](abgleich_07.py) | Spielt den Stand aus `src/glide` nach `07_Python-Versionen` und prüft SHA-256 | `python3 -B scripts/pflege/abgleich_07.py` |
| [ablage_kuerzen.py](ablage_kuerzen.py) | Entfernt Archive, Nachweise und Releaseplanungen außerhalb der sieben neuesten Versionen und Fensterbilder außerhalb der drei neuesten (`git rm`); läuft am Ende von `versionswechsel.py` | `python3 -B scripts/pflege/ablage_kuerzen.py`; `--anzeigen` listet nur |
| [messung_ansichtswechsel.py](messung_ansichtswechsel.py) | Misst jeden Ansichtswechsel (Median in ms) und zeigt die teuersten Funktionen (cProfile) | siehe Kopf der Datei |
| [messung_performance.py](messung_performance.py) | Unprofilierter Vorher-/Nachher-Vergleich mit festen Aufgaben-, Notiz- und Bildseiteninhalten; erste/warme Wechsel, Median/p95 und Rohwerte | `python3 -B scripts/pflege/messung_performance.py --items 1000 --json <Ausgabe>`; `--app` für gesicherten Vergleichsstand |
| [analyse_codebasis.py](analyse_codebasis.py) | Größte Klassen und Funktionen, wiederholte Texte, identische Funktionen, häufige Aufrufe | `python3 scripts/pflege/analyse_codebasis.py` |
| [pfade_bereinigen.py](pfade_bereinigen.py) | Ersetzt Benutzerpfade (`/Users/<Name>/` → `~/`, `C:\Users\<Name>` → `%USERPROFILE%`) in Textdateien vor dem Upload ins öffentliche Repository; bytegenau, JSON bleibt gültig; `--pruefen` meldet nur | `python3 -B scripts/pflege/pfade_bereinigen.py tests/qa-<Version>/<Lauf>` |
| [messung_startseite.py](messung_startseite.py) | Startseitenwechsel, Signaturtreffer, erzwungener Renderabgleich und Widgetzahl. `--kacheln standard` verwendet den Standard des jeweiligen Quellstands. `--sichtnachweise` erfasst DE/EN, hell/dunkel, drei Breiten, große Schrift, Standard-, Leer- und Eigenprofil samt Geometrie in einer lokalen Prüfablage. | `python3 -B scripts/pflege/messung_startseite.py --kacheln standard --json <Datei> --sichtnachweise <Ordner>` |
| [messung_fundament3360.py](messung_fundament3360.py) | P03/E01: tatsächlichen Startseiten-Builder erzwingen, erste/warme Werte und Median/p95 getrennt; Einstellungen einschließlich echtem Modalaufbau, ohne Benutzerwartezeit/Schließen. `--lebensdauer` beobachtet zusätzlich fünf Serien je 20 UI-Abgleiche und Dialogöffnungen (Widgets, Tcl-Rückrufe, Python-Speicher, offene Timer); bewusst ohne wachsenden Undo-Verlauf | `python3 -B scripts/pflege/messung_fundament3360.py --app src/glide/app.pyw --json <Datei> --rounds 8`; Vergleichsstände seriell mit demselben Werkzeug, Ausgabe außerhalb von OneDrive |
| [messung_suche.py](messung_suche.py) | Unprofilierte Messung der Suche (P07): Eingabe in der eingebetteten Palette bis zur gezeichneten Trefferliste, 10.000 Punkte und 200 Seiten, Median/p95 je Begriff | `python3 -B scripts/pflege/messung_suche.py --json <Datei>`; `--app` für Vergleichsstand |
| [messung_speicherweg.py](messung_speicherweg.py) | Unprofilierter Vergleich des Speicherwegs bei wachsendem Bestand (P08, T2): erstes Speichern, Undo-Schnappschuss, `save_items`, Verlaufsvergleich, JSON, Abhaken über `item_change`; Aufwärmlauf, Median/p95, Rohwerte; `--profil` für cProfile; `--ohne-verlauf` und Speicherentwicklung über 50 Abhak-Vorgänge (P01r) | `python3 -B scripts/pflege/messung_speicherweg.py --items 10000 --json <Ausgabe>`; `--app` für gesicherten Vergleichsstand |
| [zaehlung_aktualisierungen.py](zaehlung_aktualisierungen.py) | P06r: zählt je Aktion (Anlegen, Abhaken, Wichtigkeit, Einplanen, Löschen, Rückgängig, Umbenennen, Archivieren, Kopieren, Ordner, Papierkorb) Aufrufe von `save_items`/`save_settings`, tatsächlich geschriebene Daten-, Einstellungs- und Sperrdateien sowie Neuaufbauten von Seitenleiste und Inhalt; belegt Doppelarbeit, keine Zeitanteile | `python3 -B scripts/pflege/zaehlung_aktualisierungen.py --json <Ausgabe>`; `--code` für gesicherten Vergleichsstand |
| [messung_bildseite.py](messung_bildseite.py) | P04: Seite mit Bildern; Tippen fern von Bildern, Tippen im Umfluss und Scrollen – Layoutläufe, Umflussberechnungen, tatsächliche Bildzeichnungen, Median/p95/Rohwerte von `layout_images` | `python3 -B scripts/pflege/messung_bildseite.py --bilder 30 --runden 21 --json <Ausgabe>`; `--code` für gesicherten Vergleichsstand |
| [messung_scrollen.py](messung_scrollen.py) | PERF-01 (27.11.2026): Scrollkosten in Seite und Liste mit echten Mausradereignissen bei 10/100/500/1000 Blöcken bzw. Punkten; Dauer je Schritt (Median/p95/Maximum nach Aufwärmlauf), `yscrollcommand`-Rückrufe und ihre Zeit. Kein Trackpad, kein macOS | `python3 -B scripts/pflege/messung_scrollen.py --json <Datei>`; `--code` für Vergleichsstand |
| [pruefaufrufe_probe.py](pruefaufrufe_probe.py) | Wiederverwendbare P09b-Messprobe aus Git 7f30baf: erster/warmer Ansichtswechsel, Median/p95/Rohwerte; separater Profilaufruf erklärt Wiederholungen. `_glide_laden.py` isoliert den Datenordner und lädt mit `--code` einen Vergleichsstand. `einmal` ist nur eine historische Prozessprobe | `python3 -B scripts/pflege/pruefaufrufe_probe.py --punkte 10000 --runden 9 --json <Ausgabe>` |
| [messung_speichervergleich.py](messung_speichervergleich.py) | P08a: abwechselnde Vergleichsserien gegen einen unveränderten Git-Stand mit 100/1.000/10.000 Aufgaben, flach und verschachtelt; ohne Tk-Fenster/I/O, Median/p95/Rohwerte und identische Verlaufssnapshots | `python3 -B scripts/pflege/messung_speichervergleich.py --baseline-ref <Git-SHA> --json <Ausgabe>` |
| [messung_auswahl.py](messung_auswahl.py) | WA-62: misst Mehrfachauswahl und gemeinsame Einplanung in Liste und Tabelle (synthetischer Bestand, Warmlauf verworfen, Median/p95, `--timeout` mit `faulthandler`) | `python3 -B scripts/pflege/messung_auswahl.py --json <Datei> [--items 5000] [--timeout 900]` |
| [messung_ecosystem.py](messung_ecosystem.py) | E03–E05: reproduzierbare Leistungs-Baseline für Kalt-/Warmstart, Ansichtswechsel, Theme-/Größenwechsel, Komponenten-Galerie, Bento-Raster (60 Karten) und Speicher | `python3 -B scripts/pflege/messung_ecosystem.py --json <Datei> [--items 1000] [--runden 5] [--kalt 3]` |

**Reihenfolge einer Produktionsrunde** (Dokumentations-/Werkzeugnachlauf nach [Arbeitsrichtung](../../docs/ARBEITSRICHTUNG.md)):

1. Baseline mit passender bestehender Prüfung; der Ausgangsstand liegt in Git.
2. Umsetzen und Einzelsuiten ausführen.
3. `versionswechsel.py`, danach von Hand die CHANGELOG-Überschrift, den
   Abschnitt in [Funktionen](../../docs/20_FUNKTIONEN.md) und den Lieferabsatz
   in `07_Python-Versionen/README.md` (Hauptdatei, Inhalt, Nachweis; neue Module
   in der Modulliste). `abgleich_07.py` bricht mit Exitcode 1 ab, solange die
   README die neue Hauptdatei nicht nennt.
4. Vollprüfung: `python3 -B tests/tools/pruefen.py --modus voll --protokoll
   tests/qa-<Version>/<Name> --timeout 900` (unter macOS im Hintergrund).
5. `abgleich_07.py` und `showcase_abgleich.py`; eigenständige Pakete nativ
   nach [Paketierung](../../packaging/README.md) bauen und prüfen.
   `packaging/macos/baue_app.py` erzeugt nur eine Vorstufe mit externem
   Python: ausschließlich ein eigenes Ziel wie `build/macos-vorstufe`
   verwenden, niemals damit das eigenständige `build/macos/Glide.app` ersetzen.
6. QA-Bericht, Index, Entwicklungsplan und Übergabe nachführen.

Erst nach Schritt 5 trägt die Glide-Fassung des Inhabers den Stand.

Erreichen synthetische Tastaturereignisse auf dem Mac im Hintergrund ihr Ziel nicht, den vollständigen Prüflauf mit `--vordergrund` wiederholen und anschließend auch `showcase_abgleich.py --vordergrund` verwenden. Der rote Hintergrundlauf bleibt als Beleg erhalten; Kriterien und Anwendung bleiben unverändert. Die Modi nie gleichzeitig ausführen.

`versionswechsel.py` pflegt Standzeilen und Fixtures, keine semantischen Aufgabenstatus. Titel, erste Prüfaufrufe, beantwortete Entscheidungen und nächste Schritte zusätzlich abgleichen. Für Werkzeugnachläufe `python3 -B tests/tools/test_standpruefung.py`, Syntax/Version/Stand/Index/Links und unveränderte App-/Paket-Hashes prüfen; den früheren Volllauf nicht überschreiben.

Messmodus der Pflichtsuite `tests/integration/test_library_performance3323.py --app <Quelle> --items 1000 --rounds 8 --measure <JSON>`: erneute Bibliotheksaktualisierungen innerhalb derselben Ansicht und neue Karten-/Aktionscontainer; Aufwärmdurchlauf und Rohwerte im JSON. Dateischreiben und Ansichtswechsel sind andere Messgrößen.

Für P08b misst `messung_speicherweg.py --lokale-punktmutation` den deklarierten lokalen `item_change`-Weg. Bei einer älteren App ohne dieses Argument verwendet die Probe den bisherigen Vollvergleich und kennzeichnet den tatsächlich gewählten Weg im JSON. `save_items` bleibt in dieser Probe als vollständiger Vergleich gemessen. Der Bestand verteilt 1.000/10.000 Aufgaben auf Listen mit je 200 Aufgaben; er ist nicht mit einer einzelnen Liste dieser Größe gleichzusetzen. Varianten seriell und in umgekehrter Reihenfolge messen, erste Speicherung und warme Werte getrennt auswerten.


Bauabhängigkeiten ab Glide 3.50.0: `SSL_CERT_FILE=/Pfad/zum/Systemzertifikat python3 -B scripts/pflege/bauhashes.py` erneuert die Original-SHA-256 aus den versionsgenauen PyPI-Metadaten, ohne Versions-Pins zu ändern. Anschließend Lizenzbelege, Paketbau und isolierten Start für die gewählten Versionen prüfen. `--require-hashes` bleibt in beiden Bauanforderungsdateien aktiv.
