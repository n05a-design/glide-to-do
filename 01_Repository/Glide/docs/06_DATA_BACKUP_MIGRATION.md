# Daten, Backups und Migration – Glide

**Pflegebezug:** Änderungen an Daten, Austausch und Pfaden betreffen auch Funktionen, Systembestand, Sicherheit, Rundlauftests und Lieferung. Die [Pflegematrix](DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) führt diese Beziehungen; bei Start-/Pfadentkopplung gilt zusätzlich die Abgrenzung im [Shell-Konzept](GLIDE_SHELL_FRAMEWORK_KONZEPT.md).

**Aufgabentitel seit 3.50.5, Nachtrag 06.11.:** Neuanlage und tatsächliches Umbenennen begrenzen auf 40; automatische Übernahmen und explizite neue Duplikate sichern den Originaltitel in Beschreibung/Notiz. Vorlagenquellen und Bestandstitel bei Laden, Metadatenänderung, Sicherungswiederherstellung und Export erhalten. Lange Vorlagen-/Galerienotizen beim Normalisieren nicht abschneiden, damit Originale erhalten bleiben. Die historische vorgesicherte Container-Titelkürzung bleibt gesondert. Datenformat bleibt 26.

Stand 01.01.2027 · Glide 1.4.6 (Entwicklungsstand; veröffentlicht ist die Vorabversion 1.4.5) · Aufgabenformat 27 · Inhaltsstand damals (16.12.2026): Glide 1.3.1, Glide-System V1.135

**Historischer Formatwechsel 3.44.0 (22.10.2026):** Aufgabenformat 26 (FP-02), FP-01 und WA-27–WA-30 sowie die obersten Einstellungsnamespaces von FP-03/FP-04 wurden als Python-Fassung geliefert. [Datierter Schutznachweis](https://github.com/n05a-design/glide-to-do/blob/2b1ee0fedc32acb3ae1feff26d8848c26a457be6/01_Repository/Glide/tests/qa-3.43.1/schutzrunde_2026-10-18/README.md). Damals konnten Pakete 3.42.0 Format 26 nur lesend öffnen. **Der erste öffentliche Stand 3.50.0 verwendet weiterhin Aufgabenformat 26. Tatsächliche Paketlieferungen und Prüfungen stehen im QA-Bericht.** Aktuelle native/Menschenabnahmen und FP-01-Prüfadapterbefund getrennt im [QA-Bericht](07_QA_BERICHT.md).

Verbindlicher Datenvertrag. Am 03.10.2026 um das Austauschformat (bisher Vertrag 52) ergänzt und um die Verweise auf gelöschte Einzelverträge bereinigt; die Vorfassungen trägt Git. Formate 4–27 und Legacy 2 bleiben lesbar.

## Ablage

| Datei | Inhalt | Transport |
|---|---|---|
| `liste_speicher.json` | Ordner, Listen, Aufgaben, Labels, Wiederholungen, Erinnerungen, Papierkorb, Änderungsverlauf | Aufgabenbackup |
| `settings.json` | Design, Profil, Anzeige, Startseite, Pinnwände (`pinboards`), Bereichszuordnung, Historien | App-Backup oder Datenordnerkopie |
| `vorlagen.json` | System- und eigene Vorlagen | `.glidetemplates`, App-Backup |
| `attachments/` | lokale Kopien der Anhänge | referenzierte Anhänge im Backup |
| `backups/` | automatische Sicherungen und Vorsicherungen | Datenordnerkopie |
| `window.conf`, `glide.lock`, `datenordner.json` | Fenster, Belegung, gerätebezogener Ablagezeiger | nicht übertragen |

- Der Datenordner liegt außerhalb des Programms. Die [Pfadauflösung](../src/glide/runtime_config.py) verwendet zuerst einen expliziten Pfad, dann `GLIDE_DATA_DIR`, danach einen gültigen Pfad aus `datenordner.json` im Plattformstandard. Ohne diese Vorgaben gilt der Plattformstandard. Lässt sich der Datenordner nicht anlegen, etwa weil das Laufwerk hinter dem Zeiger nicht eingebunden ist, nennt Glide seit 3.61.0 (D82) vor dem App-Fenster Pfad und Quelle (`datenordner.json` oder `GLIDE_DATA_DIR`) in einem Systemdialog und beendet sich mit Exitcode 1. Es legt dabei nichts an und schaltet nicht auf den Standardordner um; nach dem Einbinden startet Glide normal. Ein Zeiger mit UTF-8-Byte-Order-Mark ist gültig (`utf-8-sig`). 3.55.0 bis 3.60.0 brachen in diesem Fall ohne Meldung ab und lasen einen Zeiger mit BOM nicht. Ein Wechsel kopiert in ein leeres Ziel oder öffnet einen vorhandenen Bestand. Die Quelle bleibt bestehen.

| Plattform | Standard für Nutzerdaten | Standard für Cache laut `runtime_config` |
| --- | --- | --- |
| Windows | `%APPDATA%/Glide` | `%LOCALAPPDATA%/Glide/Cache` |
| macOS | `~/Library/Application Support/Glide` | `~/Library/Caches/Glide` |
| Linux | `$XDG_DATA_HOME/Glide`, sonst `~/.local/share/Glide` | `$XDG_CACHE_HOME/glide`, sonst `~/.cache/glide` |

`resolve_paths` akzeptiert `GLIDE_CACHE_DIR` als Überschreibung für den Cachepfad im zurückgegebenen Pfadobjekt. Der Cache ist kein Bestandteil der Nutzerdatensicherung.
- `glide.lock` verhindert gleichzeitiges Schreiben zweier Instanzen; erkannte Fremdbelegung verhindert Speichern – der Aufgabendatei ebenso wie von Einstellungen, Fenstergröße und Vorlagen. Eine beschädigte oder unlesbare Sperre öffnet schreibgeschützt; die Warnung beim Start bietet an, sie bewusst zu übernehmen. Eine verschwundene Sperre legt Glide beim nächsten Schreiben neu an (Schutzrunde WA-30). Die Sperre ersetzt keinen Synchronisationsdienst. Die lokale OS-Sperre auf `glide.lock.acquire` schützt auch die Übernahme verwaister Sperren; sie ist kein verteilter Konsens zwischen Rechnern.
- Gespeichert wird sofort und atomar (Temporärdatei, `replace_with_retry`; unter Windows bis 1,5 s Warten bei Dateisperren). Liegengebliebene `.glide-json-*.tmp`, älter als zehn Minuten, räumt der Start auf.

<a id="größenbudget-und-speicherstatus-lokaler-kandidat"></a>

## Größenbudget und Speicherstatus (seit 3.45.0 geliefert)

WA-40/WA-47: am 25.10.2026 als Quellkandidat umgesetzt, im späteren 3.45.0-Paketabschluss enthalten; native/Menschenabnahme bleibt offen. Das gemeinsame JSON-Budget beträgt **32 MiB** wie die bestehende Grenze für `data.json` in vollständigen Sicherungen. Aufgaben, Einstellungen, Vorlagen, ihre Import-/Startleser und die Formatvorsicherung prüfen die Dateigröße vor dem JSON-Parse. Der begrenzte Leseweg prüft zusätzlich die tatsächlich gelesenen Bytes; Wachstum nach der ersten Dateiprüfung wird abgefangen. UTF-8 und vorhandene BOM werden gelesen; der Schreiber zählt UTF-8 einschließlich der Windows-Zeilenenden. Alte Dateibytes, atomarer Austausch, Formatsicherungen und deren Cache bleiben erhalten.

Eine Überschreitung der Hauptdatei führt zu einem leeren, ausdrücklich schreibgeschützten Start mit Speicherhinweis; die Originaldatei wird weder als beschädigt umkopiert noch überschrieben. Bei zu großen Einstellungen oder Vorlagen verwendet die Oberfläche ihre Vorgaben, schützt aber die betroffene Datei bis zum Neustart gegen Schreiben. Auch eine nach dem Laden gewachsene Zieldatei wird vom atomaren Schreiber geschützt. Eine zu große neue Kodierung ersetzt keine bestehende Datei. Ein Retry hebt weder Größen- noch Sperrschranken auf.

Der Speicherstatus hält Aufgaben-, Einstellungs-, Vorlagen- und Sicherungsfehler getrennt im Arbeitsspeicher; Erfolg löscht nur den passenden Fehler. Fehlgeschlagene stille Speicherungen werden protokolliert und mit einem nicht modalen Hinweis zugänglich. Die Reserveanzeige verwendet die Summe der drei gespeicherten JSON-Dateien als Frühwarnung ab 80 % des Budgets. Die tatsächlichen Sicherungsbytes bleiben beim Export maßgeblich; Anhänge haben weiterhin ihre eigenen Archivgrenzen. Ein Import ohne erfolgreiche Vorab-Sicherung ändert den Bestand nicht. Keine neue Formatnummer, Einstellung oder Laufzeitabhängigkeit. [Verhalten](20_FUNKTIONEN.md#speicherstatus-und-sicherungsreserve-wa-40wa-47-seit-3450-geliefert), [Prüfgrenzen und Belege](https://github.com/n05a-design/glide-to-do/blob/1ba516a8acfb6ef73b807131f8365bfae8f64816/01_Repository/Glide/tests/qa-3.44.0/speicherstatus_2026-10-25/README.md).

## Abgesicherter Wiederanlauf nach Absturz (lokaler Kandidat 3.49.0)

**Status 28.10.2026:** Als eines der drei nächsten Pakete beauftragt und im Quellkandidaten 3.49.0 umgesetzt; gezielte Prüfungen und Grenzen im [Nachweis](https://github.com/n05a-design/glide-to-do/blob/f1a5b5b6e0f97f2b5eab1ac552999c33c6416e69/01_Repository/Glide/tests/qa-3.49.0/robustheit_2026-10-28/README.md). Umfang, Reihenfolge und Abnahme allein in [Plan §21.27](../../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#2127-vorbeugung-absturzdiagnose-und-abgesicherter-wiederanlauf). Bestehende atomare Speicherung, Sperrbesitz, Sicherungsrotation, Formatsicherungen und Fehlerstatus bleiben die Grundlage. Atomarer Dateiaustausch schützt vor unvollständigem Schreiben, beweist aber nicht die inhaltliche Richtigkeit bereits im Arbeitsspeicher veränderter Daten. Eine Prüfregel kann nur die von ihr beschriebenen Unstimmigkeiten erkennen.

Für den implementierten Wiederanlauf gelten folgende Schutzgrenzen:

- **Ungewöhnliches Ende erkennen:** Ein lokaler prozess-/gerätebezogener Start-/Abschlussnachweis unterscheidet einen regulären Abschluss von einem ungeklärten Ende. Er bleibt außerhalb synchronisierter Aufgabendaten und wird mit der vorhandenen Sperre abgeglichen. Stromausfall, erzwungenes Beenden und eine lebende zweite Instanz sind keine bewiesene Dateibeschädigung. Kein neues Aufgabenformat allein für diesen lokalen Nachweis.
- **Vorhandenen Bestand lesend prüfen:** Nach erkanntem ungeklärtem Ende vor der Freigabe von Schreibaktionen Lesbarkeit, Format und gezielte Konsistenzregeln prüfen. Neuere Formate bleiben geschützt; normale Startmigrationen und ihre Vorsicherungen erhalten ihren bisherigen Vertrag. Bei Unstimmigkeiten keine automatische Leerspeicherung, Normalisierung oder Überschreibung. Zunächst geschützter Zustand mit verständlichem Grund.
- **Original vor Reparatur erhalten:** Vor ausdrücklich gewählter Reparatur oder Wiederherstellung die vorhandenen Dateibytes separat sichern. Scheitert diese Sicherung, keine Reparatur beginnen. Automatische Wiederherstellung des neuesten Backups ist nicht vorgesehen: Kandidat lesend prüfen und vorhandenen Vergleich-/Vorschauweg verwenden; vorhandene Importe bleiben ohne erfolgreiche Vorab-Sicherung mutationsfrei.
- **Rückweg tatsächlich prüfen:** Wiederherstellung in einen getrennten künstlichen Bestand, einschließlich IDs, Format, Aufgaben-/Serien-/Verweisfeldern und Anhängen. Neue und beschädigte Sicherungen, fehlende Anhänge und abgebrochene Wiederherstellungen prüfen. Eine Sicherung auf demselben Datenträger ersetzt keine zusätzliche unabhängige Kopie.
- **Normale Bedienung erhalten:** Umfangreiche Prüfungen an Wiederanlauf-, Import- und Wiederherstellungsgrenzen durchführen. Keine vollständige zusätzliche Bestandsanalyse bei jedem Tastendruck; betroffene normale Speicherwege mit unveränderten Verträgen und gemessenen Kosten prüfen. Kernregeln nach D17 Tk-frei, Bedienung und Mutationen über vorhandene App-Einstiege.

Ein harter Interpreterabbruch darf keine aufwendige Rettung aus dem möglicherweise inkonsistenten Prozess auslösen. Lokale Diagnosebelege dienen der Ursachenklärung; eine spätere Prüfung im frischen Prozess schützt den Wiederanlauf. Die historischen AMD-Läufe bleiben Belege ihrer damaligen 3.48.0-Quelle; die neue Funktion besitzt einen eigenen gezielten Nachweis. [Ausgeführte Ergebnisse](07_QA_BERICHT.md), [technische Einordnung](../../../00_Arbeitsvorbereitung/Glide_Analyse.md#1318-vorbeugung-und-wiederanlauf-nach-wa-41).

**Lokale Sitzungsdateien:** `session_guard.py` legt technische Marker pro Geräte-/Datenpfadkennung außerhalb synchronisierter Aufgabendaten ab (Windows `%LOCALAPPDATA%/Glide/sessions`, macOS `~/Library/Application Support/Glide/sessions`, Linux `$XDG_STATE_HOME/glide/sessions`). Mit `GLIDE_DATA_DIR` liegen sie ausschließlich darunter in `.glide-session`. Ein sauberer Abschluss erfordert geladene und gespeicherte Daten; lebende/fremde Besitzer werden nie übernommen. Originalvorsicherungen liegen bei den Daten unter `backups/wiederanlauf`, eine fehlende Originaldatei wird ausdrücklich als Abwesenheit protokolliert. Eine reguläre Sicherung ersetzt keine unabhängige Datenträgerkopie.

**Begrenzte Diagnose:** Windows `%LOCALAPPDATA%/Glide/Diagnostics`, macOS `~/Library/Logs/Glide`, Linux `$XDG_STATE_HOME/glide/diagnostics`; mit `GLIDE_DATA_DIR` ausschließlich darunter in `diagnostics`. Feste Metadatenfelder, höchstens acht abgeschlossene Belege mit jeweils 32 KiB; laufende Sitzungen sind von der Rotation ausgenommen. Keine Aufgabeninhalte, Zugangsdaten oder automatische Übertragung. Fehlende Rechte werden als Diagnoseproblem sichtbar; keine Rettung im fehlerhaften Prozess. Native Dumps bleiben eigenständige lokale Belege.

## Format 27 (D107, seit Teil 05 / Entwicklungskandidat 1.1.0)

Aufgabenformat 27 ergänzt stabile Kapitelanker (`anchor:<hex>` in `rich_note`), Kapitelverweise (`glide://list/<id>#<Anker>`) über `chapters.py`/`object_references.py` sowie den getrennten Navigationsort `nav_parent_id` an Listen über `sidebar_policy.py` (Rückfall auf den Heimatordner bei fehlendem oder verwaistem Ziel). Vor dem ersten Überschreiben einer älteren Speicherdatei legt Glide die unrotierte Vorsicherung `liste_vor_format27_*.json` an; ältere Fassungen bis Format 26 öffnen Format 27 schreibgeschützt. Der Referenzbestand liegt in `tests/fixtures/current_v27/reference_v27.json` (Rundlauf-, Migrations- und Altleserproben in `T364`/`T365`/`T368`/`T371`/`T372`). Die Begleitdateien (`ai_workspace.json`, `symbol_library.json`, `input_drafts.json`, `view_positions.json`, `data_status.json`) nutzen ihre eigenen Format-1-Verträge über `local_json_store.py` (siehe [Dateninventar](#dateninventar-und-sicherungsumfang-teil-05b-28112026)).

## Format 26 (FP-02, seit 3.44.0)

Das FP-02-Paket führt Format 26 ein; geliefert mit 3.44.0. Neue Rhythmusformen speichern `repeat = {"art": "serie", "rrule": "…", "start": "JJJJ-MM-TT", "ende": null}`. Erlaubt sind Wochen mit mehreren Tagen, Monats-/Jahresintervalle (1–365), monatliche Position 1–5 oder letzte, letzter Monatstag und letzter Werktag (Mo–Fr, ohne Feiertage). Die sechs bisherigen Arten und ihre Felder bleiben ohne aktivierte Zusätze unverändert.

Alle Arten können optional `bezug: "erledigt"`, `pausiert: true` und `rest: 1..10000` tragen. Fehlende Werte bedeuten Fälligkeitsbezug, laufende Serie und unbegrenzte Anzahl. `rest` zählt das aktuelle Vorkommen mit. Eine Erledigung oder ein übersprungener Termin verbraucht ein Vorkommen; bei verpassten Terminen wird jedes übersprungene Vorkommen gezählt. Beim letzten Erledigen bleibt die Aufgabe abgeschlossen und verliert wie beim bisherigen Serienende ihre Regel. Pausierte Regeln erzeugen weder beim Erledigen noch beim Überspringen einen Folgetermin; die aktuelle Aufgabe und ihre Erinnerung bleiben erhalten. Beim Wiederaufnehmen wird kein Abschluss nachgebucht.

Bei Erledigungsbezug wird ab dem tatsächlichen Erledigungstag neu gerechnet und der Anker entsprechend fortgeschrieben; Überspringen bleibt im Terminraster. Neue Intervallserien lassen fehlende Datumstage aus; die alten Monats-/Jahresarten behalten ihre Klemmregel. Die Vorschau ist begrenzt und rein lesend. Bei Erledigungsbezug nennt sie ausdrücklich ihre Annahme: heute erledigt, danach pünktliche Erledigung.

Vor dem ersten Überschreiben einer älteren Datei entsteht die bytegleiche unrotierte `liste_vor_format26_*.json`. Ein Kopierfehler verhindert das Schreiben. Neue Rhythmusformen und Steuerfelder werden unter älteren Formatnummern sowie in unversionierten Altlisten abgewiesen. Der unveränderte frühere Leser 3.43.1 (Speicherstufe 25, jetzt im 07-Archiv) zeigt für den neuen Bestand seinen bestehenden leeren Schreibschutzmodus und speichert nichts. Format 26 wurde vor dem Phasenabschluss vervollständigt und erst mit 3.44.0 ausgeliefert. Beispiel-, Rundgang- und Showcase-Fixtures wurden beim Versionswechsel wie üblich neu erzeugt und tragen Format 26; die versionierten Altfixtures `current_v<N>` bleiben unverändert. `current_v26/reference_v26.json` enthält Rhythmus und Steuerfelder.

TXT beschreibt und liest Rhythmus, Bezug, Pause und Restanzahl. ICS übernimmt statische Reihen einschließlich Intervall, Monatsposition und wirksamer Anzahl bzw. Enddatum. COUNT und UNTIL werden niemals gemeinsam ausgegeben; bei zwei Grenzen wird die tatsächlich mögliche Anzahl berechnet. Die Folge wird beim Import erhalten, einschließlich echter RFC-Monats-/Schalttagreihen, die die alte Fassung noch abweisen musste. Pausierte, vom Erledigungstag abhängige oder nicht zu DTSTART passende Regeln werden nicht als statische Kalenderserie angenähert: Beschreibung und sichtbarer Hinweis benennen die Grenze. CSV bleibt hinsichtlich vollständiger Serien begrenzt. Die vollständige Glide-Sicherung enthält sämtliche Felder und bleibt der verlustfreie Rückweg. Einstellungen 2, Vorlagen 2 und Austauschformat 2 bleiben unverändert. [Prüfnachweis](https://github.com/n05a-design/glide-to-do/blob/2b1ee0fedc32acb3ae1feff26d8848c26a457be6/01_Repository/Glide/tests/qa-3.43.1/wiederholungsregeln_2026-10-21/README.md).

## Format 25

Seit 3.41.0 tragen aus Notion übernommene Seiten `notion_source` (Version 1): `key` (`notion:` mit 32 Hexzeichen aus dem Dateinamen oder `path:` mit SHA-256 des Archivpfads), `target_id` (die Glide-Seite), `source_hash` (Inhalt der Quelle), `local_hash` (übernommener Glide-Stand) und `source_path` (relativer Archivpfad ohne `..`, Laufwerk oder Steuerzeichen). Ordner für Unterseiten tragen `notion_source_key`. Jede Quelle gehört zu genau einer lebenden Seite; Kopien und Duplikate erhalten keine Zuordnung, Papierkorb und Wiederherstellung behalten sie. Unbekannte oder widersprüchliche Zuordnungen werden abgewiesen.

Vor dem ersten Format-25-Schreiben wird die alte Datei unverändert nach `liste_vor_format25_*.json` kopiert; ein Kopierfehler verhindert das Schreiben. Die unveränderte 3.40.0 (Format 24) öffnet Format 25 schreibgeschützt. Ein Bestand mit Format 24 darf keine Zuordnungsfelder tragen. Der Referenzbestand `tests/fixtures/current_v25/reference_v25.json` enthält eine zugeordnete Seite und einen Ordner. Seitenwiederherstellung und Notion-Import legen vor der Übernahme eine vollständige Sicherung `vor_seitenrestore_*.glidebackup` bzw. eine Vorsicherung an. Migrations-, Altleser- und Schreibproben in `test_import3410.py`.

## Format 24

Seit 3.40.0 tragen Zeichnungsseiten `animation` im Dokumentformat `glide.animation` Version 1: quadratische Fläche 16/32/64/128, gemeinsame `duration_ms` und 1–120 Bilder (`frames`) mit eindeutiger stabiler `id`, `drawing` und optionaler eigener `duration_ms`. Dauern sind ganze 20–60.000 ms; alle Bilder haben dieselbe Fläche. Das vorhandene Feld `drawing` enthält das erste Bild als statische Vorschau; ein Widerspruch oder eine beschädigte Folge wird abgewiesen und nie durch eine leere Zeichnung ersetzt.

Alte Zeichnungen werden verlustfrei zu einem Bild. Kopie, Papierkorb, Rückgängig/Wiederholen, Verlauf, Sicherungen, Vorlagen und normalisierte Bestände erhalten die vollständige Folge; Bildcache und Startseite erkennen auch Änderungen an späteren Bildern und Dauern. Der Zeichenverlauf bleibt je Bild getrennt, ein Struktur-Rückgängig holt die ganze Folge zurück. Zwischenstandsanhänge enthalten eine vollständige `glide.animation`; bisherige `glide.drawing`-Anhänge bleiben lesbar. Austausch-Erstellen 2 bewahrt Bildfolgen, Erstellen 1 bleibt lesbar; Änderungsvorschläge bleiben Version 2.

Vor dem ersten Format-24-Schreiben wird die alte Datei unverändert nach `liste_vor_format24_*.json` kopiert. Ein Kopierfehler verhindert das Schreiben; der ursprüngliche Bestand bleibt bytegleich. Die unveränderte 3.39.1 (Format 23) öffnet Format 24 schreibgeschützt. Der Referenzbestand `tests/fixtures/current_v24/reference_v24.json` enthält eine Bildfolge mit drei Bildern, gemeinsamer und eigener Dauer; historische Referenzen und alte Releaseplanungen behalten ihre Formatnummer. Einstellungen 2 und Vorlagenhülle 2 bleiben, enthaltene neue Aufgabenbackups tragen Format 24. Migrations-, Altleser- und Dateischreibproben in `test_animation3400.py`.

## Format 23

Seit 3.33.18 tragen Seiten optional `live_lists` (höchstens 20 eindeutige `glide://list/<id>`-Ziele) und `cover`. Die Live-Liste ist eine abgeleitete Ansicht der Originalaufgaben samt Unteraufgaben; sie erzeugt keine Kopien und kann nicht rekursiv andere Live-Listen erweitern. Fehlende und gelöschte Ziele behalten ihre Kennung. Archivierte Quelllisten, auch unter archivierten Ordnern, bleiben sichtbar und werden nicht verändert.

Ein Titelbild ist `{"kind":"image","attachment":"<id>"}` für einen lokalen Anhang derselben Seite oder `{"kind":"drawing","document":<glide.drawing>}` für eine unabhängige Pixelzeichnung. Keine externen Bild-URLs. Ungültige Werte werden abgewiesen; ein fehlender Bildanhang zeigt einen Platzhalter. Die Anhangskennung folgt beim Import genau einmal ihrer neuen Kennung, Live-Listen folgen der gemeinsamen Containerzuordnung. Papierkorb, Wiederherstellung, Kopie, Sicherung und Undo erhalten beide Felder; der Vergleich für Verlauf/Aktivität berücksichtigt Änderungen.

Vor dem ersten Schreiben von Format 23 wird die alte Datei bytegenau nach `liste_vor_format23_*.json` kopiert. Ein Kopierfehler verhindert das Überschreiben. Die unveränderte 3.33.17 (Format 22) erkennt den neuen Bestand und öffnet schreibgeschützt; Start- und Speicherprobe prüfen dieselben Dateibytes. Referenz-Fixture: `tests/fixtures/current_v23/reference_v23.json`. Einstellungen 2 und Vorlagenformat 2 bleiben erhalten; enthaltene Vorlagen-Backups tragen Format 23.

## Format 22

Seit 3.33.17 erweitert Format 22 den Bestand um typisierte lokale Beziehungen. Listen und Aufgaben tragen optional `references`, höchstens 200 eindeutige lokale URLs `glide://list/<id>` oder `glide://item/<id>`. Kennungen sind URL-kodiert; die Namensräume bleiben getrennt. Notiz-/Seitentext verwendet dieselben Ziele in den vorhandenen `rich_note.links` und aktiven Linkspannen. Ungültige Typen, URLs oder Mengen werden beim Laden/Import abgewiesen; fehlende Ziele bleiben als gültige Kennungen erhalten. Rückverweise sind eine abgeleitete Sicht.

Vor dem ersten Schreiben entsteht eine bytegenaue `liste_vor_format22_*.json`-Kopie. Kopierfehler verhindert das Überschreiben. Die unveränderte Vorversion 3.33.16 (Format 21) erkennt Format 22 und öffnet schreibgeschützt; eine tatsächliche Start-/Speicherprobe prüft unveränderte Dateibytes. Die Wochenplanung verwendet vorhandene Felder `planned_date`, `planned_time` und `estimated_minutes`; Einstellungen, Vorlagen und Austausch bleiben unverändert. Referenz: `tests/fixtures/current_v22/reference_v22.json`.

Additiver Import und Vorlagenkopie remappen enthaltene Listen- und Aufgabenkennungen getrennt, auch in Textlinks; externe Ziele bleiben unverändert. Listen-/Aufgabenkopien und Papierkorbwiederherstellung erhalten die Beziehungen, Undo/Redo kann die Objekte ersetzen; der Graph wird dann neu berechnet. Markdown importiert/exportiert interne Links mit denselben URLs.

## Format 21

Seit 3.33.15 schützt Format 21 Aufgaben im Notiztext und Textverweise. `item:<id>` bindet eine Heimatzeile; `taskref:<id>` verweist auf eine Aufgabe mit derselben Kennung an einem anderen Heimatort. Die Heimat bleibt ausschließlich in `lists[].items`/`children`. Beim Übernehmen in eine Aufgabenliste wechseln die zugehörigen Heimatmarken zu Textverweisen. Mehrere Verweiszeilen kopieren keine Aufgabe. Papierkorb- und fehlende Ziele behalten ihre Kennung; Laden erzeugt keinen Ersatzpunkt. Nur das Rückgängigmachen einer tatsächlich entfernten Heimatzeile stellt deren Aufgabe wieder her.

Der bestehende Startmigrationsweg schreibt den Bestand erst nach erfolgreicher bytegenauer `liste_vor_format21_*.json`-Sicherung. Scheitert die Kopie, bleibt die alte Datei unverändert. 3.33.14 erkennt den neueren Bestand und sperrt Schreiben. Referenz-Fixture: `tests/fixtures/current_v21/reference_v21.json`. Einstellungen bleiben Format 2; gespeicherte Filter ergänzen additiv `source` (`all`/`pages`). Allgemeine Dokumentverweise G08/G30 verwenden seit 3.33.17 die eigene Formatstufe 22.

## Format 20

Aufgabenformat **20** (seit 3.30.0) bündelt alle bestandsändernden Pakete des Modernisierungskatalogs (E-02).

**Punkte:** `links` (bis 50 Kennungen); `blocked_by` (bis 50, kreisfrei, Kreise löst das Laden auf); `planned_time` (`HH:MM`, nur mit Bearbeitungstag); `time_spent_minutes` (0–1.000.000); `done_at` (beim Abhaken gesetzt, beim Wiederöffnen geleert). Dazu aus früheren Stufen: `due`, `due_time`, `planned_date`, `estimated_minutes` (1–60.000), `importance`, `labels`, `color`, `kind` (`task`, `long`, `group`, `heading`), `checklist` (`{id, text, done}`), `repeat`, `reminder`, `attachments`, `children`.

**Listen und Ordner:** `icon` (Zeichendokument 16 × 16), `archived`, `archived_at`, `recurring_checklist` (nur Aufgabenlisten).

| Feld | Werte |
|---|---|
| `list_kind` | `tasks`, `note`, `drawing`, `page`, `gallery` |
| `folder_kind` | `standard` (Ordner), `library` (Buch), `journal` (Notizbuch); Unbekanntes wird `standard` |
| `rich_note` | `text`, `spans` (`tag`, `start`, `end` als Python-Zeichenpositionen), `links`; Seiten zusätzlich `images` (`{"img:<kennung>": {attachment, mode, width}}`, `mode` `left`/`right`/`center`, Breite 24–4.000 px) und Aufgabenmarken `item:<id>`. Höchstens 1.000.000 Zeichen und 10.000 Bereiche |
| `journal` | `favorite`, `mood` (feste Auswahl), `location`, `moment_date` (ISO), `prompt` |
| `drawing` | Zellmodell `glide.drawing`, Kodierung `hex8-row-v1`, höchstens 256 Farben; Flächen mit 16/32/64 Zellen tragen `format_version` 2, 128 Zellen Version 1 |
| `drawing_reference` | `null` oder Verweis auf einen PNG-Anhang derselben Liste mit Rahmenwerten |

**Regel seit 29.09.2026:** Jede weitere Listen- oder Ordnerart hebt die Formatnummer. Nur so erkennt eine ältere Fassung den Bestand als neuer und öffnet ihn schreibgeschützt, statt ihn zu überschreiben. Format 21 ist seit 3.33.15 für Aufgaben-Textverweise angehoben; spätere inkompatible Inhalte benötigen erneut eine Formatstufe.

Referenz-Fixture: `tests/fixtures/current_v20/reference_v20.json`.

## Formatstufen

| Format | Seit | Ergänzt | Ältere Fassungen |
|---|---|---|---|
| 2 (Legacy), 4–9 | 2.x–2.10 | Grundbestand; 5 Aufgabenfarbe, 6 `kind` (`task`, `group`), 7 `labels` und `trash` | – |
| 10 | 2.11.0 | `due_time`, Papierkorbart `item` | ältere verwerfen Papierkorbeinträge, daher neue Nummer |
| 11 | 3.5.0 | Wiederholungen | – |
| 12 | 3.7.0 | Anhänge an Listen und Ordnern | – |
| 13 | 3.8.0 | Erinnerungen mit Zustellbeleg und Aufschub | – |
| 14 | 3.14.0 | `planned_date`, `estimated_minutes` | ≤ 3.13 können es nicht lesen |
| 15 | 3.19.0 | `history` (Änderungsverlauf, höchstens 15 Einträge und 15 Tage) | ≤ 3.18 |
| 16 | 3.22.0 | `checklist` | ≤ 3.21 |
| 17 | 3.26.0 | `list_kind` (`tasks`, `note`), `rich_note` | ≤ 3.25 |
| 18 | 3.28.0 | `folder_kind`, `journal` | ≤ 3.27 |
| 19 | 3.29.0 | `list_kind` `drawing`, `drawing`, `drawing_reference` | ≤ 3.28 |
| 20 | 3.30.0 | Beziehungen, Zeit, Pixelsymbole, Archiv, Seiten, Galerien, kleine Zeichnungen | ≤ 3.29 und Zwischenstände von 3.30 vor dem 27.09.2026 |
| 21 | 3.33.15 | Aufgaben im Notiztext, stabile Textverweise `taskref:<id>` und Heimatwechsel | 3.33.14 und ältere Format-20-Leser öffnen schreibgeschützt |
| 22 | 3.33.17 | Typisierte lokale Listen-/Aufgabenbeziehungen und Textlinks, abgeleitete Rückverweise | 3.33.16 und ältere Format-21-Leser öffnen schreibgeschützt |
| 23 | 3.33.18 | Live-Listen und Titelbilder in Seiten | 3.33.17 und ältere Format-22-Leser öffnen schreibgeschützt |
| 24 | 3.40.0 | Vollständige Pixelbildfolgen mit Bildkennungen und Dauern | 3.39.1 und ältere Format-23-Leser öffnen schreibgeschützt |
| 25 | 3.41.0 | Notion-Quellenzuordnungen an Seiten und Ordnern | 3.40.0 und ältere Format-24-Leser öffnen schreibgeschützt |

**Glide 3.29 und älter nach der Umstellung nicht mehr starten.** Sie halten einen Format-20-Bestand für beschädigt, beginnen leer und überschreiben ihn bei der ersten Eingabe (nachgewiesen am 25.09.2026 mit einer Kopie eines echten Bestands). Alte Fassungen nur mit getrennter Ablage (`GLIDE_DATA_DIR`) starten.

## Migration und Startprüfung

- **Aufgabentitel seit 3.50.5:** Bestehende lange Titel beim Laden, Wiederherstellen, Metadatenändern und Exportieren erhalten. Nur Neuanlage oder tatsächliches Umbenennen begrenzen auf 40; automatische Übernahmen und neue Duplikate sichern den vollständigen Originaltitel in Beschreibung/Notiz. Neue Vorlagenaufgaben werden vor ihrer Erzeugung begrenzt, die Vorlagenquelle bleibt unverändert. Die historische Container-Titelkürzung unten ist ein eigener, vorgesicherter Pfad. Keine Änderung an Format 26.
- **Windows-Dateistand:** Gleich große Überschreibungen können dieselben Dateizeiten behalten. Der Formatcache berücksichtigt daher den vollständigen SHA-256-Inhalt; ein geänderter Formatwert wird auch ohne Metadatenänderung neu gelesen. Unveränderter Inhalt braucht keinen erneuten JSON-Parse.
- **Älteres Format:** wird beim Start umgestellt (`migrate_on_start`), vorher bytegenau und unrotiert gesichert als `backups/liste_vor_format<N>_<Zeitstempel>.json` (`schema_backups.py`). Scheitert die Sicherung, bleibt die Originaldatei unverändert und es wird nicht gespeichert; der nächste Versuch sichert erneut.
- **Neueres Format oder unbekannte Listenart** (`NewerDataError`): öffnet schreibgeschützt mit leerem Bestand und Grund; nichts wird gespeichert.
- **Unlesbare Datei:** erst Kopie `backups/liste_unlesbar_<Zeitstempel>.json`, dann darf ein leerer Bestand sie ersetzen; gelingt die Kopie nicht, bleibt die Sitzung schreibgeschützt.
- **Fremde Änderung bei offener App (M6.5):** Weicht der Inhalt von Bestand, Einstellungen oder Vorlagen vom zuletzt gelesenen oder geschriebenen Stand ab, entsteht vor dem Speichern eine bytegleiche Kopie im Sicherungsordner, ersatzweise neben der Datei. Ohne Kopie wird nicht überschrieben. Verglichen wird der Inhalt (SHA-256), nicht der Zeitstempel. Ein fremder Stand über 32 MiB wird nicht eingelesen; das Speichern bricht mit Größenmeldung ab. Keine Zusammenführung.
- **`data_format_written`** merkt das zuletzt geschriebene Format; ist die Datei älter, warnt Glide (eine ältere Version hat gespeichert oder eine ältere Datei wurde hineinkopiert).
- **Titelkürzung:** Container-Titel über 40 Zeichen werden beim Laden gekürzt; vorher `backups/liste_vor_titelkuerzung_<Zeitstempel>.json`. Scheitert die Sicherung, bleiben die Titel.
- Ein beschädigtes Einzelfeld (Checkliste, Verlauf, Ordnerart) fällt auf seinen leeren Wert zurück, statt die Datei unlesbar zu machen.

## Automatische Sicherungen

- `backups/liste_backup_*.json` entsteht nur bei geändertem Inhalt (SHA-256 gegen die neueste Sicherung), geprüft im Fünf-Minuten-Takt und bei jedem Speichern nach mindestens zwei Minuten.
- Aufbewahrung: die zehn neuesten immer, weitere jünger als 30 Minuten, höchstens 40; zusätzlich je Kalendertag der letzte Stand für 14 Tage (`BACKUP_DAILY_DAYS`, zählt nicht gegen die 40).
- Jede Kopie entsteht unter einem Zwischennamen und erscheint erst vollständig (M6.8). Liegen gebliebene `.glide-json-*.tmp` räumt der nächste Start in Daten- und Sicherungsordner auf.
- Nie rotiert: `liste_vor_format*`, `liste_unlesbar_*`, `*_fremdaenderung_*` (M6.5: fremder Stand, der bei offenem Glide eintraf), `liste_vor_titelkuerzung_*`, `vor_import_*.glidebackup`, `vor_vorschlag_*.glidebackup` (3.35.0), `settings_vor_restore_*.json`, `vorlagen_vor_restore_*.json`.

## Backups und Transportwege

- **`.glidebackup`** ist ein ZIP aus `data.json` und den referenzierten Anhängen. Archivpfade, Größen, Symlinks, doppelte Namen und Kompressionsverhältnisse werden geprüft. Portable Backups werden ab Format 4 gelesen.
- **Größengrenzen:** `data.json` höchstens 32 MiB (`MAX_BACKUP_DATA_BYTES`) beim Schreiben und Lesen. Anhänge höchstens 512 MiB je Datei, insgesamt höchstens 2 GiB pro Backup, höchstens 4.096 Archiveinträge. Für Aufgaben, Einstellungen und Vorlagen gilt das oben beschriebene [JSON-Budget mit Speicherstatus und Frühwarnung](#größenbudget-und-speicherstatus-seit-3450-geliefert). Archiv- und JSON-Grenzen werden getrennt geprüft.
- **Komplettbackup laden** ersetzt erst nach Validierung und Sicherung (`vor_import_*.glidebackup`). **Teilbackup / Listen und Ordner hinzufügen** importiert additiv mit neuen Kennungen, vollständige Zweige einschließlich leerer Unterordner; Verweise (`links`, `blocked_by`, `references`, interne Textlinks, `item:<id>`, Bildanhänge, Zeichnungsreferenzen) ziehen nach.
- **App-Backup** = Komplettbackup plus Abschnitt `app_backup` (`format_version`, `settings` ohne Tageshistorien, `templates`, `activity`); für ältere Fassungen bleibt es ein gültiges Aufgabenbackup. Wiederherstellen mit Inhaltsvorschau und wählbaren Bereichen. Pinnwände reisen mit und werden beim Import neu zugeordnet.
- **`.glidepage`:** Teilbackup nur mit Seiten und Büchern (`"content": "pages"`); eine Datei mit Listen weist der Seitenimport ab.
- **Vorlagenkatalog** `.glidetemplates` (Vorlagenformat 2) mit portablen Anhängen.
- Benannte Zwischenstände einer Zeichnung sind Anhänge (MIME `application/vnd.glide.drawing-snapshot+json`, höchstens 10).
- **Ausgaben** (Druck-HTML, ICS, CSV, Markdown, JSON Canvas `.canvas`) schreiben atomar an ein gewähltes Ziel; Nutzdatendateien sind als Ziel ausgeschlossen. Sie erzeugen keinen Verlaufseintrag.
- **Importe** (CSV, ICS, Markdown, Austausch) lesen nur die gewählte Datei, erzeugen Punkte über `new_item` und sind ein Rückgängig-Schritt einschließlich neuer Labels; bestehende Punkte werden nie überschrieben. Einzige Ausnahme ist der geprüfte Änderungsvorschlag (Stufe 2 des Austauschformats).
- **Sicherungen vergleichen** (3.35.0, F-03): Datei › Sicherung › „Sicherungen vergleichen …“ liest zwei Stände – den aktuellen Bestand, eine automatische Sicherung oder eine gewählte `.glidebackup`/`.json` – mit den Grenzen des Imports und zeigt Listen und Aufgaben neu, entfernt, verschoben und geändert mit Feldern (`backup_diff.py`, Tk-frei). Nur lesend: keine Datei wird geschrieben, nichts wiederhergestellt. Eigene ICS-UIDs werden erkannt, damit der Rundlauf keine Kopien anlegt.

## Einstellungen

**WA-09 im lokalen 3.49.0-Fortsetzungsstand:** Unbekannte additive Schlüssel gültiger gespeicherter Filter, Reiter, Pinnwände, Karten (einschließlich `show`), Kanten und Bereiche bleiben beim Lesen/Schreiben als tiefe Kopien erhalten. Bekannte Felder werden weiterhin normalisiert; ungültige Pflichtkennungen, Duplikate und Überschreitungen bestehender Grenzen werden bereinigt. `_view`/`_layout` bleiben nur Transportfelder. Bearbeiten bekannter Filterwerte erhält unbekannte Zusatzfelder desselben Filters. Karten mit fremdem `kind` oder fremdem Kennungsnamensraum außer `page:` bleiben mit ihren vorhandenen Kanten innerhalb des Kartenlimits erhalten und werden ohne aufgelöstes Objekt nicht gerendert. Entfernte bekannte Aufgaben/Seiten werden weiter bereinigt. Unbekannte Pinnwand-Kontextarten und ungültige bekannte Werte sind davon nicht erfasst; semantisch inkompatible Erweiterungen brauchen weiterhin ein Format-Tor/eigenen geschützten Namespace. Bereits ausgelieferte Leser werden hierdurch nicht nachträglich repariert. Aufgabenformat 26/Einstellungen 2 bleiben. [Gezielte Rundläufe und offene Liefergrenze](https://github.com/n05a-design/glide-to-do/blob/f1a5b5b6e0f97f2b5eab1ac552999c33c6416e69/01_Repository/Glide/tests/qa-3.49.0/abschlussreste_2026-10-29/README.md).

**FP-03 Stufe 1 (3.44.0):** `saved_view_conditions_v1` enthält Definitionen je Filter-ID auf oberster Einstellungsebene. `saved_filters` behielt bei Einführung ausschließlich seine bisherigen Felder (WA-09 erhält im lokalen Fortsetzungsstand zusätzlich unverstandene Unterfelder); `_view` ist nur der vorübergehende Dialog-/API-Transport und wird nicht dort gespeichert. Lesen und App-Sichern erhalten unbekannte Bedingungen bestehender Filter; die neue Auswertung behandelt sie sichtbar als ungültig. Verwaiste Definitionen gelöschter Filter werden entfernt. Die vollständige App-Sicherung führt den Schlüssel mit; ohne zugehörigen Aufgabenteil wird er wie `saved_filters` verworfen. Alte Fassungen erhalten den obersten Schlüssel, wenden aber nur ihre alten Bedingungen an und können deshalb mehr Treffer zeigen. FP-03 selbst änderte die Formate nicht; der nachfolgende FP-02-Schnitt verwendet inzwischen Aufgabenformat 26 und unverändert Einstellungen 2.

**FP-03 Stufe 2 (3.44.0):** `saved_view_layouts_v1` speichert je Filter-ID `display` (`list`, `table`, `columns`), `group`, `sort`, `direction`, geordnete `columns`, `widths` (60–1.200 px), `collapsed`, `hide_empty` und `only_open`. `_layout` ist nur Dialog-/API-Transport und wird vor dem Schreiben aus `saved_filters` entfernt. Unbekannte oder ungültige Darstellung bleibt unverändert erhalten, liefert eine sichtbare Meldung und eine lesbare Liste als Rückweg; der Dialog verlangt die Bestätigung zum Ersetzen. Verwaiste Definitionen werden zusammen mit dem Filter gelöscht. App-Sicherungen erhalten den Schlüssel, ohne zugehörigen Aufgabenteil wird er wie `saved_filters` verworfen. Die ausgelieferte ältere 3.43.1 erhält ihn auf oberster Ebene, verwendet aber ihre alte Listenansicht. Aufgabenformat 26 und Einstellungen 2 bleiben; keine Aufgabe und keine ID werden durch eine Darstellung kopiert.

**FP-04 (3.44.0):** `page_pinboards_v1` ist ein eigener oberster Schlüssel für Seiten-/Notizkarten (`page:<ID>`), ihre Positionen, Reihenfolge und berührten Kanten je Pinnwand sowie einen Grundzustand, falls die ältere Fassung die leere Pinnwand entfernt. Im Arbeitsspeicher verwendet Glide weiterhin die gemeinsame Pinnwand. Beim Schreiben trennt `pinboard_pages.persist` die neuen Karten von den bestehenden Aufgaben-/Zeichnungskarten in `pinboards`; beim Lesen führt `restore` sie vor der bekannten Normalisierung zusammen. Dabei gibt es keine zusätzliche Obergrenze für die Zahl der Pinnwand-Kontexte; die bestehenden Grenzen je Pinnwand bleiben erhalten. Der Persistenzrundlauf ist mit 1.001 Kontexten geprüft. Eine ausgelieferte 3.43.1 kann dadurch den unverstandenen obersten Schlüssel unverändert zurückschreiben. Das ist der Altleserschutz für FP-04; die allgemeinere Toleranz unbekannter Unterfelder aus WA-09 ist damit nicht pauschal umgesetzt. FP-04 selbst änderte die Formate nicht; inzwischen gilt durch FP-02 Aufgabenformat 26 bei unverändert Einstellungen 2. App-Sicherungen führen denselben Schlüssel; ohne zugehörigen Aufgabenteil wird er wie die bisherigen aufgabenbezogenen Ansichten verworfen. Objekt-Undo hält den Seitenkartenanteil mit fest, damit Archivieren/Löschen rücknehmbar bleibt.

**FP-07 Stufe 1 (3.44.0):** Die lesbare Gesamtausgabe schreibt ausschließlich in einen neuen externen Zielordner. `INVENTAR.json` (eigene Kennung `Glide-Markdown-Inventar`, Version 1) enthält die übergebenen Listen, Ordner, Labels, Papierkorb und Pinnwände samt Feldwerten, die Objekt-/Anhangszuordnung, Zählung und jeden festgestellten Erhalt-/Darstellungshinweis. `MANIFEST.json` hasht alle anderen ausgegebenen Dateien. Fehlende oder unsichere Anhänge verhindern nicht die lesbare Ausgabe, werden aber ausdrücklich je Objekt/Anhang gemeldet. Ein E/A-Fehler oder Abbruch verwirft den eigenen Zwischenordner. Markdown ist kein Sicherungsformat; ausführbare Serien-/Erinnerungs-/Animations-/Layoutsemantik wird nicht als wiederimportierbar zugesichert.

**FP-07 Stufe 2 / WA-07 (3.54.0, D78):** Der Pinnwand-Export als JSON Canvas 1.0 (`.canvas`, `pinboard_pages.export_json_canvas`) schreibt die geöffnete Pinnwand (`global`, `list:<id>` oder `folder:<id>`) atomar an ein gewähltes Dateiziel außerhalb des Datenordners. Bereiche werden als `group`-Knoten, sichtbare Aufgaben-, Seiten-, Notiz- und Zeichnungskarten als `text`-Knoten (mit Markdown-Inhalt, Status, Frist/Tag, Checkliste, Labels, Anhangszahl und lokalem `glide://`-Verweis) und Verbindungen als `edges` ausgegeben. `CanvasExportReport` meldet ausgeblendete Karten/Kanten sowie nicht im offenen JSON-Canvas-1.0-Standard darstellbare Eigenschaften (interaktive Checklisten, lokale Dateianhänge, gestrichelte Linien). JSON Canvas ist ein offenes Ausgabeformat ( z. B. für Obsidian Canvas), kein Glide-Sicherungsformat; Aufgabenformat 26 und Einstellungen 2 bleiben unverändert.

Einstellungsformat **2**; alle neuen Schlüssel sind additiv und werden beim Laden normalisiert, fehlende Werte ergeben das frühere Verhalten. Persönliche Einstellungen sind nicht Teil eines Aufgabenbackups.

**Fokus seit 3.33.14:** `time_tracking` erhält additiv `focus`, `elapsed_seconds` und `goal_seconds`; `started_at = null` bedeutet Pause. `time_booking` enthält die Aufgabenkennung und erfasste Minuten vor/nach einer vorbereiteten Buchung. Ablauf und Fehlerwiederholung stehen in [Architektur](02_ARCHITECTURE.md#2-nutzdaten-und-speicherweg). Aufgabenformat 20 und Einstellungsformat 2 bleiben erhalten. Die alte Normalisierung in 3.33.13 entfernt die Fokuszusatzfelder und verwirft pausierte Timer; solche Fassungen dürfen einen laufenden oder noch ungeklärten Fokusbestand daher nur in getrennter Testablage öffnen. Vor einem Versionsrückwechsel Fokus in 3.33.14 vollständig buchen und beenden; offene Buchungsnachweise zuerst klären.

| Bereich | Schlüssel (Auswahl) |
|---|---|
| Erscheinung | `design` (aus `theme`, `color_mode`, `glass_mode` abgeleitet und als Spiegelwerte zurückgeschrieben; Unbekanntes → `glass_dark`), `design_auto` (Designpaar `light`/`dark` für „Automatisch hell/dunkel“, 3.33.21; Unlesbares → aus), `backdrops` je Design, `animations_enabled` |
| Navigation | `sidebar_visible`, `sidebar_narrow` (schmale Seitenleiste, 3.33.21), `sidebar_sections_closed`, `label_sections_closed`, `sidebar_locations` (gerätespezifische Bereichszuordnung), `startup_view`, `startup_list_id` |
| Ansichten | `list_detail_mode`, `table_columns`, `table_column_widths`, `saved_filters`, `daily_capacity_minutes` (0–1.440, 0 = kein Vergleich), `today_routines` (≤ 20 Listenkennungen) und `routine_done_days` (Kennung → ISO-Tag) für Routinen in „Heute“ (3.33.20), `recent_labels`/`recent_move_targets` (je ≤ 5, 3.33.20) |
| Startseite | `home_tile_order`, `home_tiles_hidden` (seit B04 steht die neue Kachel `gallery` in einer gespeicherten eigenen Auswahl einmalig ausgeblendet; Marke `home_tiles_gallery` wie `home_tiles_330`), `home_tile_span`, `home_columns`, `home_density`, `home_calendar_mode`, `home_filter_tiles`, Gismo-Pflegewerte `mascot_care`. Seit B03 (15.10.2026) entfernt das Normalisieren `mascot_name` und `mascot_playful`; ältere Fassungen lesen dann ihre Vorgaben (Gismo, Spielereien an) |
| Pinnwände | `pinboards` je Pinnwand: Karten mit Positionen und Größe, Anordnung, Spaltenboard, Bereiche (≤ 50), Verbindungen (≤ `MAX_CONNECTIONS` = 200, mit Art, Beschriftung, Strichart, Farbe), Hintergrund, Vorschau, Auto-Anheften. Verweise auf entfernte Karten fallen beim Normalisieren weg; ältere Fassungen lesen die Pinnwand als freie Fläche |
| Sonstiges | `system_notifications` (Vorgabe aus), `data_format_written`, `today_plan_migrated`, `release_notes_seen` (zuletzt gelesene Karte „Neu in …“, 3.33.20; Unlesbares entfällt), `show_hints` (ergänzende Bedienhinweise, seit B06; Vorgabe aus; ersetzt `view_hints` je Ansicht, das beim Laden übernommen und entfernt wird – ältere Fassungen zeigen dann eingeklappte Hinweise) |

### Tagesplanung seit 3.39.0

Aufgabenformat 23 und Einstellungsformat 2 bleiben unverändert. `daily_hints` speichert aktiviert/Zeiten/Wochentage; `daily_hint_state` die normalisierten Zustellbelege, Aufschub in UTC und übersprungene Termine. Der vollständige nächste Zustellzustand wird vor der Anzeige atomar gespeichert. Fehler lässt den letzten Dateistand erhalten und erlaubt Wiederholung, Neustarts stellen nicht doppelt zu. Die echte 3.38-Normalisierung und deren atomarer Settings-Schreiber bewahren diese additiven Schlüssel einschließlich unbekannter Zusatzfelder; der Rundlauf wird gesondert geprüft.

`busy_calendar` speichert ausschließlich die ausdrücklich gewählte lokale Quelldatei, Importzeitzone und deren SHA-256-/Größen-/Ladebelege. Keine Termine im Aufgabenbestand, keine Änderung der ICS-Datei. Kalenderlesen geschieht außerhalb des UI-Threads; bis zum passenden Ergebnis bleibt die Belegung unbekannt. Unlesbare Konfiguration wird sichtbar beibehalten und nur ausdrücklich ersetzt/entfernt. Aufgabenbackups enthalten wie bisher keine persönlichen Einstellungen und somit keine Kalenderquelle oder Tageshinweise.

Die Belegdatei ist UTF-8, regulär und höchstens 12 MiB groß: 5.000 VEVENT, 128 VTIMEZONE, 200.000 Zeilen, 65.536 Byte je entfalteter Eigenschaft und 32 Verschachtelungsstufen. Ein Auswertungsfenster umfasst höchstens 370 Tage; pro Serie gelten endliche Schritt-/Vorkommensgrenzen. Überschreitungen brechen sichtbar ab und ergeben keine Teilbilanz. Die gebündelten IANA-2026e-/CLDR-48.2-Daten liegen samt Quellenhashes und Original-Lizenzbelegen unter `resources/timezones`; keine systemweite Änderung und keine zusätzliche Laufzeitabhängigkeit.

Entlasten schreibt über `item_change`: Zieltag oder Vorrat, Planungsuhrzeit nach dem Umplanungsvertrag, Fälligkeit bleibt erhalten. Vor Übernahme werden Aufgaben-/Kapazitäts-/Belegfingerprints erneut verglichen; veraltete Vorschau oder unbekannte Kalenderbelegung verhindert das Schreiben. Ein Undo umfasst die ganze Auswahl, Schreibfehler rollt alles zurück.

## Austauschformat (`.glideexchange`)

Transportformat für fremde Systeme und KI, **kein Speicherformat**. Zwei getrennte Zahlen: `DATA_SCHEMA_VERSION` (wie Glide speichert, 26) und `EXCHANGE_FORMAT_VERSION` (worauf sich ein fremdes System verlassen kann, 2; Erstellen 1 bleibt lesbar). Leitsatz: Die Quelle beschreibt, was entstehen soll; Glide entscheidet, wie es intern gespeichert wird.

```json
{
  "format": "glide.exchange",
  "format_version": 2,
  "mode": "create",
  "generator": { "type": "ai" },
  "created_for": { "application": "Glide", "application_version": "…", "data_schema": 20 },
  "capabilities": { "…": "was die erzeugende Fassung kann" },
  "labels":  [ { "key": "label-1", "name": "Release", "color": "accent" } ],
  "folders": [ { "key": "folder-1", "title": "Projekt", "parent": "folder-0" } ],
  "lists":   [ { "key": "list-1", "title": "Titel", "folder": "folder-1",
                 "description": "Wozu diese Liste da ist.", "items": [ … ] } ]
}
```

Ein Punkt: `type` (`task` ausführbare Handlung, `long` textorientierter Arbeitsgegenstand, `group` Behälter ohne Termin, `heading` reine Gliederung), `title`, `description`, `importance`, `due`/`due_time` (bis wann fertig), `planned_date` (wann daran arbeiten), `estimated_minutes`, `labels` (Schlüssel), `done`, `checklist` (Schritte ohne eigene Termine), `children` (eigenständig erledigbare Unterpunkte).

- **Keine internen Kennungen:** Die Datei arbeitet mit frei wählbaren Schlüsseln; echte IDs vergibt Glide beim Import. Eine exportierte Datei enthält keine Aufgaben- oder Listenkennungen; Bildkennungen innerhalb einer Bildfolge dienen nur deren Reihenfolge und Zeitachse.
- **Capabilities** nennen je Fähigkeit eine Stufe (0 = unbekannt). Seit 3.40.0 steht `animations` auf 1, `max_animation_frames` auf 120 und `animation_duration_ms` nennt 20–60.000 ms; Zeichnungslisten tragen ihre vollständige Folge. Anhänge, Wiederholungen und Erinnerungen stehen bewusst auf 0; `patch_mode` steht seit 3.35.0 auf 1 (Änderungsvorschläge, unten). Grenzen: `max_items` 5.000, `max_checklist_entries` 50, `max_depth` 12, 12 MB je Datei.
- **Import:** JSON, Formatname, Version und Modus prüfen → Felder, Werte, Verweise prüfen → Vorschau → Bestätigung → ein Rückgängig-Schritt. Unbekannte Felder nennt die Vorschau, der Fokus liegt dann auf „Abbrechen“. Der Import legt ausschließlich Neues an; scheitert das Speichern, gehen Listen, Ordner, Labels und Rückgängig-Stapel exakt zurück.
- **Markdown-Gliederung** als zweite, schwächere Ebene: `# Liste`, `## Abschnitt`, `- Aufgabe`, eingerückte Unterpunkte, `- [ ]` als Checklistenschritt, freier Text als Beschreibung. Ohne Schlüssel und Labels, daher nicht für den Rückweg.
- **Bedienung:** Datei › „Für KI bereitstellen …“ (Export), „KI-Ergebnis importieren …“ (`.glideexchange`, `.json`, `.md`), „Austauschformat anzeigen …“ (Anweisung für eine KI, aus den tatsächlichen Konstanten erzeugt).
- **Rundlauf erhält** Ordner, Listen mit Beschreibung, alle vier Punktarten, Unterpunkte bis Ebene 12, Beschreibungen, Labels, Fälligkeit mit Uhrzeit, Bearbeitungstag, Aufwand, Wichtigkeit, Erledigt und Checklisten; **nicht** Anhänge, Wiederholungen, Erinnerungen, Farben je Punkt, Verlauf, Papierkorb, Pinnwandpositionen.

### Stufe 2: Kontextpaket und Änderungsvorschlag (seit 3.35.0, G24)

Vorhandenes ändern, ohne interne Kennungen preiszugeben und ohne still zu überschreiben (Entscheidung Q3: Dokumente statt Schnittstelle). Version 1 bleibt unverändert lesbar; Änderungsvorschläge tragen `format_version` 2.

**Kontextpaket** (`.glidecontext`, „Für KI bereitstellen …“ mit Zweck „Vorhandene Aufgaben überarbeiten lassen“; Umfang aktuelle Liste, Ordner, alles oder die ausgewählten Punkte):

```json
{
  "format": "glide.context", "format_version": 2, "created_at": "…", "application_version": "3.35.0",
  "instructions": "Antworte mit … mode \"patch\" …",
  "fields": ["title", "description", "importance", "due", "due_time", "planned_date", "estimated_minutes", "done", "labels"],
  "lists": [ { "ref": "r-…", "kind": "list", "title": "…", "description": "…" } ],
  "items": [ { "ref": "r-…", "kind": "item", "list": "r-…", "parent": "r-…" | null,
               "base": "…", "fields": { "title": "…", "importance": 2, "due": "JJJJ-MM-TT" | null, "labels": ["Name"], … } } ]
}
```

- `ref` ist `r-` plus die ersten 16 Hexzeichen von SHA-256 über `glide-ref\0<Kennung>`: stabil, aber ohne Rückschluss auf die Kennung. Glide findet die Aufgabe über denselben Verweis wieder.
- `base` ist die Prüfsumme (SHA-256, 16 Zeichen) des kanonischen JSON der neun Austauschfelder – der Ausgangsstand.
- Nur Aufgaben und Langtexte (planbare Punkte); Labels erscheinen mit Namen.

**FP-06-Aufträge (3.44.0):** Das Format bleibt unverändert. Ein gewählter Patch-Auftrag ergänzt ausschließlich den vorhandenen Text `instructions`; `items`, `ref`, `base` und Ausgangsfelder bleiben erhalten. Ein Create-Auftrag nutzt das bereits erlaubte Wurzelfeld `notes` für Anweisung und Antwortschema; neue Aufgaben werden ausschließlich über `mode: "create"` importiert. Ohne Auftragswahl kommt kein Feld hinzu. Die je Auftrag genannten erlaubten Felder sind Anweisungen, keine zusätzliche Import-Zulassung: Die bestehende Prüfung der neun Felder bleibt maßgeblich.

Eigene Aufträge liegen additiv im Einstellungsschlüssel `exchange_recipes` (Einstellungen 2): Liste bis 50 Datensätze mit `id`, `title` (gespeicherte Altwerte bis 80 Zeichen, bei Neuanlage und tatsächlichem Umbenennen höchstens 40), `mode` (`create`/`patch`), `instruction` (1–12.000 Zeichen) und `fields` (Teilmenge der neun Austauschfelder). Kennungen und Titel innerhalb eigener Vorlagen sind eindeutig; mitgelieferte Kennungen bleiben geschützt. Die Ressource `resources/exchange_recipes.json` trägt ihren eigenen `format_version: 1`. Eigene Vorlagen sind im Einstellungsteil der vollständigen `.glideapp`-Sicherung enthalten und werden auch ohne Aufgabenteil wiederhergestellt; sie enthalten keine Aufgabenverweise. FP-06 selbst änderte die Formate nicht; inzwischen gilt durch FP-02 Aufgabenformat 26, Austauschformat 2 und Vorlagenhülle 2 bleiben erhalten.

**Änderungsvorschlag** (Antwort, `.glideexchange` oder `.json`):

```json
{ "format": "glide.exchange", "format_version": 2, "mode": "patch",
  "changes": [ { "ref": "r-…", "base": "…", "set": { "due": "2026-10-20", "importance": 3 } } ] }
```

- **Prüfung** (`exchange_patch.py`, Tk-frei): Rahmen, höchstens 5.000 Änderungen, je Feld Typ und Grenzen (Titel 1–500 Zeichen, Beschreibung bis 20.000, Wichtigkeit 0–3, Datum `JJJJ-MM-TT` oder `null`, Uhrzeit `HH:MM` oder `null`, Aufwand 1–10.080 Minuten oder `null`, Erledigt `true`/`false`, Labels als Namen). Je Änderung ein Zustand: anwendbar, ohne Änderung, **Konflikt** (Prüfsumme passt nicht mehr – die Aufgabe wurde seit dem Paket geändert), nicht gefunden (gelöscht, archiviert oder nie im Paket), ungültig (Feld unbekannt, Wert falsch, dieselbe Aufgabe doppelt, Erledigt an einer Wiederholung).
- **Vorschau:** jede Änderung Feld für Feld (alt → neu) mit Zustand; übernommen wird nur Anwendbares. Konflikte werden nie überschrieben.
- **Übernahme:** erst eine Vorsicherung `backups/vor_vorschlag_<Zeitstempel>.glidebackup` (wie `vor_import_*`, nie rotiert), dann alle Änderungen als ein Rückgängig-Schritt über `item_change`. Unbekannte Labelnamen entstehen neu; ohne Fälligkeit bzw. Bearbeitungstag entfällt die zugehörige Uhrzeit. Kennungen, Anhänge, Wiederholungen und Erinnerungen bleiben unberührt.

**Einplanen 3.33.13 (KO01/AU02):** kein Formatwechsel und kein neues Feld. Die gemeinsame Aktion schreibt ausschließlich `planned_date`; „Ohne Tag“ erhält `planned_time`. Fälligkeit/Uhrzeit, Aufwand, Wiederholung, Anhänge und Kennungen bleiben erhalten. Mehrere Quelllisten werden über `item_change` atomar im bisherigen Speicherweg geschrieben, ein Undo nimmt die gesamte Auswahl zurück. Die Kapazitätsvorschau verändert keine Daten. Feldverträge und Bedienung stehen in [Funktionen](20_FUNKTIONEN.md).

### Ausbaurahmen für Agenten-Skills (Entwurf, nicht aktiviert)

Entwurf vom 16.11.2026, verbindlicher Rahmen für den geplanten Agenten-Skill `glide-to-do` (WA-61) und jeden weiteren fremden Erzeuger. Es ist keine Funktion aktiviert und kein Feld hinzugekommen; Umfang, Pakete und Inhaberwahl stehen im [Plan §21.102](../../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#21102-glide-agenten-skill-glide-to-do-recherche-und-pflegeeinbindung-16112026), Abdeckung und Befunde in der [Analyse §13.39](../../../00_Arbeitsvorbereitung/Glide_Analyse.md#1339-glide-agenten-skill-abdeckung-befunde-und-aufwand-16112026).

- **Nur Importdokumente.** Ein Skill erzeugt `.glideexchange`, Markdown-Seiten oder Antworten auf ein Kontextpaket. Er schreibt nie in den Datenordner und erzeugt weder `liste_speicher.json` noch `.glidebackup` oder `.glideapp`; diese tragen interne Kennungen und folgen der Formatstufe.
- **Additiv ausbauen.** Neue Möglichkeiten erhalten in Austauschformat 2 eine eigene Fähigkeitsstufe in `exchange_capabilities`. Die Formatversion steigt nur, wenn sich die Bedeutung vorhandener Felder oder Modi ändert. Ältere Fassungen nennen neue Felder in der Vorschau als unbekannt.
- **Ein Feld, ein vollständiger Schnitt.** Prüfung, Übernahme, Ausgabe, Fähigkeitsstufe, KI-Anleitung (`exchange_prompt_text`) und Rundlauftest entstehen zusammen. Was die Prüfung annimmt, wird übernommen oder ausdrücklich gemeldet, nie still verworfen; die Fähigkeiten nennen alles, was der Import kann.
- **Formatierung als Markdown, nicht als Zeichenpositionen.** Für Seiten- und Notiztext ist Markdown nach `page_markdown.py` der Weg für fremde Erzeuger; `rich_note.spans` bleibt Glides eigene Darstellung.
- **Dateien nur im geprüften Container.** Bilder und Anhänge kommen erst mit einem Austauschcontainer, der die Pfad-, Größen- und Eintragsprüfungen der Sicherungs-ZIPs übernimmt. Keine externen Pfade, URLs zum Nachladen, Kontodaten oder Gerätezeiger in portablen Dateien.
- **Glide bleibt die Quelle.** Feldlisten, Grenzen und Beispiele des Skills werden aus dem Austauschvertrag erzeugt und gegen ihn geprüft, sobald dieser Tk-frei vorliegt; bis dahin gilt die Pflegezeile in der [Pflegematrix](DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge).


## Hintergrundfarbe und Blockreihenfolge in 3.50.0

`background_color` ist ein optionaler Einstellungsschlüssel (Einstellungen 2). Zulässig sind `default`, `surface`, `accent`, `clear`, `due_action`, `export`, `flag`, `delete`, `import`, `muted`; fehlende oder ungültige Werte werden `default`. `surface` bedeutet die tatsächliche Design-Kartenfarbe ohne Materialschatten. Die gespeicherten `backdrops` bleiben erhalten; eine neue Verlaufswahl setzt die Hintergrundfarbe auf `default`. App-Backup und Einstellungsnormalisierung führen den Schlüssel mit. Keine Änderung an Aufgabenformat 26.

Das Ziehen eines Seitenblocks ordnet den bestehenden Text mit seinen Formatbereichen neu. Zeichenversätze, Bild-/Linkmetadaten und stabile Aufgaben-IDs werden neu zugeordnet, nicht neu erzeugt. Es entstehen keine zusätzlichen gespeicherten Blockobjekte. Tabellen, Codebereiche und Elternblöcke mit ihren eingerückten Kindzeilen werden zusammen verschoben. Undo verwendet den vorhandenen Dokumentverlauf.

## Dateninventar und Sicherungsumfang (Teil 05B, 28.11.2026)

Verbindliches Inventar aller persistenten Daten (DS-01). Kein zweites Register: Felder und Formatstufen stehen oben, Module im [Systemregister](../src/glide/README.md). „Gesichert“ meint die vollständige App-Sicherung (`.glideapp`, Datei › Sicherung › „Vollständiges App-Sicherung speichern …“); die automatischen Sicherungen `backups/liste_backup_*.json` und die Formatsicherungen `liste_vor_format<N>_*.json` enthalten nur die Hauptdatei ohne Anhänge und sind **kein** Nachweis einer vollständigen Arbeitsbereichssicherung.

| Datenart | Ort · Format | Modul | Identität · Verweise | Schreibweg | Gesichert / wiederhergestellt | Prüfungen · Restrisiko |
|---|---|---|---|---|---|---|
| Aufgaben, Listen, Ordner, Seiten, Notizen, Zeichnungen (mit Bildfolge), Pinnwände (Listenarten), Labels, Termine, Fristen, Wiederholungen, Abhängigkeiten (`blocked_by`), Verknüpfungen (`links`, `references`), Zeiterfassung, Archiv, Papierkorb, Änderungsverlauf | `liste_speicher.json`, Aufgabenformat 27 | `app.pyw` (Speicherweg `persistence`, `save_result`), `object_references`, `chapters`, `sidebar_policy` | 32-hex-IDs je Liste, Ordner, Punkt; Verweise `glide://list|item/<id>` | atomar (`write_json_atomic`), Datensperre, Sitzungsnachweis, Bestandswächter | ja / ja, Kennungen identisch (T368) | T364, T365, T368, T372 |
| Kapitelanker, Kapitelverweise | Bereiche `anchor:<hex>` in `rich_note`, Verweis `glide://list/<id>#<Anker>` | `chapters`, `object_references` | Anker je Dokument eindeutig, beim Kopieren neu | mit der Seite | ja / ja (T368) | Markdown-Export verliert Anker (verlustbehaftet) |
| Navigationsort | `nav_parent_id` an Listen | `sidebar_policy` | Ordner-ID; verwaist → Heimat | mit der Liste | ja / ja (T368) | Austauschformat überträgt ihn nicht (intern) |
| Favoriten (Notizbuch) | `journal.favorite` an Notizen | `app.pyw` | – | mit der Liste | ja / ja | – |
| Anhänge, Seitenbilder, Titelbilder, Zeichnungs-PNG | `attachments/<id>_<name>`, Verweise im Datensatz (`storage`, `id`) | `app.pyw`, `attachment_paths`, `attachment_integrity` | Anhangs-ID; mehrere Datensätze dürfen eine Datei teilen | Kopie beim Hinzufügen | ja, Bytes und seit 05B Kennungen identisch bei vollständigem Import in freie Ziele (T368) | Integritätsprüfung (T366, T370); keine externen Dateiverknüpfungen im Datenformat |
| Pixel-Symbole (an Objekten) | `icon` an Listen und Ordnern (16×16-Pixeldokument) | `app.pyw` | – | mit dem Objekt (unabhängig von der Bibliothek) | ja / ja | – |
| Symbolbibliothek (E03) | `symbol_library.json` (`glide-symbol-library` 1) | `symbol_library`, `local_json_store` | 32-hex-Symbol-ID, `icon_key` (SHA-256), `source_sha256` | atomar (`quarantine=False`, Datensperre, Schreibschutz bei defekt/neuer) | ja (`app_backup.symbol_library`) / ja (T379) | PNG-/SVG-Rohdateien werden nicht gespeichert; höchstens 2.000 Symbole, 24 zuletzt verwendete |
| KI-Arbeitsbereich & Dokumentenbibliothek (Teil 06/07) | `ai_workspace.json` (`glide-ai-workspace` 1), Journal `ai_workspace.journal.json`, Dokumentversionen `attachments/<Versions-ID>_<Name>` | `ai_workspace`, `local_json_store` | Seiten-ID (Prompt), Ordner-ID (Projekt), 32-hex-IDs (Agent, Paket, Bericht, Dokument) | atomare Einzeldateien + Journal + Wiederanlauf (keine gemeinsame Transaktion; `quarantine=False`, Grenze 64 MB) | ja (`app_backup.ai_workspace` + alle Dokumentversionen) / ja (vollständig T368, selektiv T374) | `.part`-Reste beim Neustart entfernt; verwaiste Dateien gemeldet, nie automatisch gelöscht |
| Vorlagen | `vorlagen.json`, Vorlagenformat 2 | `app.pyw` | Vorlagen-ID | atomar | ja (App-Sicherung) / ja (T368) | – |
| Einstellungen, Seitenleistenbereiche (`sidebar_locations` u. a.), Pinnwandanordnung | `settings.json`, Einstellungsformat 2 | `app.pyw`, `settings_compat`, `pinboard_pages` | – | atomar | ja (App-Sicherung) / ja (T368) | – |
| Eingabeentwürfe | `input_drafts.json` (`glide-input-drafts` 1) | `input_drafts`, `local_json_store` | (Speicherdatei, Listen-ID) | 800 ms gebündelt; nach Anlegen sofort | nein (lokal, abgeleitet/flüchtig) | T362, T363; Verlustfenster ≤ 800 ms Tippen vor einem Absturz |
| Lesepositionen | `view_positions.json` (`glide-view-positions` 1) | `view_positions`, `local_json_store` | Objekt-ID, Kapitelanker | nach Ansichtswechsel gebündelt (1,5 s), beim Beenden | nein (abgeleiteter Komfortzustand) | T366, T370 |
| Prüfergebnisse | `data_status.json` (`glide-data-status` 1) | `data_safety` | je Speicherdatei | atomar | nein (abgeleiteter Diagnosestand) | T366 |
| Datensperre, Sitzungsnachweis | `glide.lock`, `glide.lock.acquire`, `.glide-session` | `data_lock`, `session_guard` | Token, PID, Rechner | exklusiv (Hardlink/`O_EXCL` + OS-Lock) | nein (Laufzeitschutz) | T363, T367 |
| Fensterlage | `window.conf` | `app.pyw` | – | atomar | nein (gerätebezogen) | – |
| Sicherungen | `backups/` (automatisch, Formatsicherung, `vor_bereich_leeren_*.glideapp`), Exporte an frei gewählten Orten | `backup_catalog`, `schema_backups`, `app.pyw` | Dateiname mit Zeitstempel | atomar | – | Aufbewahrung siehe „Automatische Sicherungen“; Übersicht in der Sicherungszentrale (`show_backup_catalog`) |
| Temporäres, Caches | `.glide-json-*.tmp`, `.glide-import-*`, Bild-/Vorschaucache & Symbol-Render-Cache im Speicher | `app.pyw`, `image_preview`, `glide_shell.resources` | – | – | nein, bewusst (Caches/Temp) | Zwischendateien älter als 10 min werden beim Start entfernt |

**Abgrenzung der Datenklassen:**
- **Primäre Nutzerdaten (in vollständiger `.glideapp`-App-Sicherung enthalten):** `liste_speicher.json` (Format 27), `settings.json` (Format 2), `vorlagen.json` (Format 2), `attachments/` (Anhänge, Bilder, Zeichnungs-PNGs, KI-Dokumentversionen), `ai_workspace.json` (`app_backup.ai_workspace`) und `symbol_library.json` (`app_backup.symbol_library`).
- **Lokale Komfort-/Diagnose-/Laufzeitdateien (bewusst nicht Teil der portablen App-Sicherung):** `input_drafts.json`, `view_positions.json`, `data_status.json`, `window.conf`, `glide.lock`, `.glide-session`, `ai_workspace.journal.json`.
- **Caches & temporäre Dateien:** Bild-/Vorschau- und Symbol-Caches im Hauptspeicher (begrenzt via `BoundedCache` / `PreviewCache`), `.tmp`/`.part`-Dateien.
- **Externe Referenzen:** Portable Dateien (`liste_speicher.json`, `.glideapp`, `.glideexchange`, `.glidecontext`) tragen keine externen Dateisystempfade als Anhänge; lokale Projektpfade in KI-Projektprofilen bleiben privat und werden nie exportiert.

**Bereich leeren & Sicherungszentrale (Teil 05B):**
- **Bereich leeren** verschiebt alle passenden Einträge eines Seitenleistenbereichs kontrolliert in den Papierkorb (Abbruch mit Warnung, wenn die Papierkorbgrenze nicht ausreicht). Vor der Mutation wird automatisch eine geprüfte Vollsicherung `backups/vor_bereich_leeren_<bereich>_<Zeitstempel>.glideapp` angelegt und gegen den Bestand verifiziert; scheitert die Sicherung, bleibt der Bestand unverändert (T369).
- **Sicherungszentrale (`show_backup_catalog`, erreichbar über Datensicherheit / Speicherstatus › „Sicherungen …“):** Listet automatische Sicherungen, Formatsicherungen und Aktionssicherungen mit Typ, Größe und Zeitstempel, erlaubt gezielte Prüfung, Wiederherstellung und Datenintegritätskontrolle (`data_safety.py`, `attachment_integrity.py`).

## Symbolbibliothek (`symbol_library.json`, Ecosystem E03, 28.11.2026)

- **Format:** `glide-symbol-library`, Version `1`, Datei `symbol_library.json` im Datenordner (Modul `symbol_library.py`, `local_json_store` mit `quarantine=False`). Eine unlesbare oder von einer neueren Fassung stammende Datei bleibt unverändert auf Platte; die Bibliothek öffnet schreibgeschützt mit Hinweis.
- **Grenzen & Inhalt:** Höchstens `2.000` Symbole (`MAX_SYMBOLS`), Bezeichnung/Kategorie höchstens `60` Zeichen (`MAX_LABEL`), höchstens `24` zuletzt verwendete Einträge (`recent`), Favoritenliste (`favorites`), inhaltsbasierte Duplikaterkennung über `icon_key` (SHA-256 über Pixelzeilen + Palette).
- **PNG-/SVG-Import & Sicherheit:** Vor jedem Import prüfen `glide_shell.symbols.inspect_svg` und `inspect_png` Größe, Struktur und Sicherheitsgrenzen (8 dokumentierte SVG-Angriffsmuster wie `<script>`, Event-Handler, `javascript:`-URIs, externe Referenzen und XML-Entities werden abgewiesen; T378/T379). Die Original-PNG-/SVG-Dateien werden **nicht** in `attachments/` gespeichert; gespeichert werden ausschließlich das erzeugte 16×16-Pixeldokument, `source_kind`, `source_sha256` und Erstellungszeit.
- **Entkopplung & Sicherung:** Beim Zuweisen wird das Pixeldokument in das `icon`-Feld der Liste/des Ordners kopiert. Das Entfernen aus der Bibliothek verändert deshalb keine Seite oder Liste. Die vollständige `.glideapp`-Sicherung nimmt `symbol_library` mit und stellt sie bei vollständigem Import wieder her (T379).

**Selektive Wiederherstellung (DS-06):** vorhanden für Listen und Ordner („Listen/Ordner hinzufügen …“, additiv, neue Kennungen, keine Überschreibung), einzelne Seiten („Einzelne Seite wiederherstellen …“), Papierkorbeinträge und Bereiche der App-Sicherung (Aufgaben, Einstellungen, Vorlagen, Aktivität einzeln wählbar). **Grenze:** Einzelne Aufgaben, Notizen, Zeichnungen oder Anhänge lassen sich nicht einzeln aus einer Sicherung zurückholen, sondern nur über ihre Liste oder den Papierkorb; Glide bietet dafür keinen Menüeintrag an.

**Portabilität der Format-27-Eigenschaften:** Vollständige Sicherung und vollständiger Import erhalten Anker, Kapitelverweise, Navigationsorte und Anhangskennungen (T368). Teilimport („hinzufügen“) vergibt neue Kennungen; Kapitelverweise innerhalb kopierter Seiten folgen, Navigationsorte auf nicht mitkopierte Ordner fallen auf die Heimat zurück. Austauschformat 2 überträgt keine Anker, Kapitelverweise und Navigationsorte (bewusst eingeschränkt, kein verlustfreier Gesamtexport). Markdown-, CSV-, JSON-Canvas- und Seitenexporte sind verlustbehaftet.

## Datenvertrag für Teil 06 (Dokumente, Prompts, KI-Kontexte)

Verbindlich vor jeder neuen Objektart: (1) stabile 32-hex-Kennung, nie aus Titel oder Position abgeleitet; (2) Verweise über `glide://<art>/<id>` mit optionaler Sprungmarke, Auflösung mit sichtbarem Rückfall; (3) Dateien nur als verwaltete Kopie unter `attachments/` mit Anhangs-ID, Originalname, Größe und künftig SHA-256 – keine externen Pfade in portablen Daten; eine externe Verknüpfung darf nie als gesicherter Anhang gelten; (4) gemeinsame Nutzung einer Datei durch mehrere Objekte ist erlaubt, Löschen eines Verweises entfernt nie die Datei (`attachment_integrity` meldet Dateien ohne Verweis, löscht nichts); (5) Versionen eines Dokuments sind eigene Datensätze mit Eltern-ID, nicht Überschreibungen; (6) jede persistente Vertragsänderung erhöht das Aufgabenformat mit Formatsicherung, Migration, Referenzdatei `current_v<N>`, Rundlauf- und Altfassungsprobe (Muster T365, T368, T371) und braucht eine Inhaberfreigabe – D107 gilt nur für Format 27; (7) keine Netzwerkübertragung ohne ausdrückliche, sichtbare Nutzeraktion; Prompt- und Kontextdaten werden nie automatisch an externe Dienste übergeben; (8) Ansichtszustände (Positionen, Layouts, Dashboards, Kanban-Spalten) gehören in eigene Begleitdateien oder Einstellungen, nicht in Fachobjekte, sofern sie nicht selbst Inhalt sind.

## KI-Arbeitsbereich (Teil 06, fortgeschrieben 02.12.2026)

**Paket 07 – Dokumentdateien:** Verwaltete Dateien bleiben unter `attachments/`; Pfadpfade und Journalangaben werden gegen Überschreitung, absolute Fremdpfade und Symlinks geprüft. Exportkopien sind blockweise und atomar. pypdf (urspr. 7.2.0; aktueller Build-Pin 7.3.1) ist ein optionaler Textadapter für PDF-Textschichten; PDF-Dateien werden nicht verändert, verschlüsselte oder bildbasierte PDFs erhalten keinen Texttreffer. OCR/M06 bleibt offen.

**Formatentscheidung:** kein Wechsel des Aufgabenformats. Ein Prompt ist eine gewöhnliche Seite (`list_kind` `page`): Titel, Freitext, Labels, Ordner als Projekt, Favorit (`page_favorites`), Archiv, Verweise, Kapitel und Suche kommen aus Format 27. Was Format 27 nicht kennt, steht in der Begleitdatei `ai_workspace.json` (Format `glide-ai-workspace` 1, Modul `ai_workspace`, atomar über `local_json_store`), geschrieben nur mit Datensperre und nie im Schreibschutz. Ältere Glide-Fassungen ignorieren die Datei und den Sicherungsabschnitt; sie sehen Prompts als normale Seiten.

| Objekt | Identität | Inhalt | Verweise |
|---|---|---|---|
| Prompt | Seiten-ID | Modus, Feldgruppen (11 feste Gruppen), eigene Felder, Gruppenreihenfolge, ausgeblendete Gruppen, Status, Agent, Vorlage, Kontextauswahl, Platzhalterwerte, Versionen, Beziehungen | Seite; Kontext `instruction`, `pack`, `block`, `doc`, `ref` (`glide://…`) |
| Prompt-Version | laufende Nummer je Prompt | gerenderter Markdown-Text, Freitext, Felder, eingefrorene Kontexttexte, Notiz, Status | keine Dateikopien; Dokumente über Versions-ID |
| KI-Projektprofil | Ordner-ID | Projektfelder (lokaler Pfad privat, nie exportiert), Projektanweisungen mit Fassungshistorie | – |
| Agentenprofil | 32-hex | Name, Anbieter, Modell, Regeln, Link – **kein** Feld für Schlüssel oder Zugangsdaten | – |
| Kontextbaustein, -paket | 32-hex | Text oder Verweis; Paket mit Quellenliste und Revisionszähler | Bausteine, Dokumente, Seiten, Anweisungen |
| Bericht | 32-hex | Text als Daten (`untrusted`), Herkunft | Prompt; wird nie als Anweisung ausgewertet |
| Dokument | 32-hex | Titel, Beschreibung, Projekt, Kategorie, Labels, Archiv, Versionen | Version → verwaltete Datei `attachments/<Versions-ID>_<Name>` mit SHA-256, Größe, Originalname |

**Mehrdateivorgänge:** Dokumentimport schreibt (1) einen Vorgang ins Journal `ai_workspace.journal.json`, (2) die Datei als `.part` mit fsync und Prüfsummenkontrolle, (3) benennt atomar um, (4) speichert den Datensatz, (5) schließt den Vorgang. Das ist **keine** gemeinsame atomare Transaktion. Fehlerfenster: zwischen (3) und (4) bleibt eine fertige Datei ohne Datensatz. Der Wiederanlauf beim nächsten Laden entfernt `.part`-Reste und meldet solche Dateien, löscht sie aber nie (T373, T374). Seite und Prompt-Datensatz liegen in zwei Dateien: Ein Datensatz ohne Seite wird ignoriert, eine Seite ohne Datensatz ist ein gewöhnlicher Prompt im Entwurf.

**Sicherung und Wiederherstellung:** Die vollständige App-Sicherung enthält `app_backup.ai_workspace` und alle Dokumentversionen als Archivmitglieder; fehlt eine Datei, wird die Sicherung nicht erstellt. Vollständige Wiederherstellung ersetzt den Arbeitsbereich und legt die Dateien unter freiem Namen ab. Selektiv („Prompts und Dokumente aus Sicherung …“): Dokumente mit Kennung, vorhandene als Kopie mit neuer Kennung; Prompt-Daten nur für vorhandene Seiten, vorhandene Versionen werden nicht überschrieben.

**Portabilität:** Austauschformat 2 und Agent-Skill unverändert; Prompts reisen dort nur als Seiten ohne strukturierte Felder. Kontextpakete (`glide-context-package` 1): `PROMPT.md`, `prompt.json`, ausgewählte Dateien, `manifest.json` mit Größe und SHA-256 je Datei und `not_included` für abgewählte Quellen. Nicht durchsuchbar ohne neue Abhängigkeit: PDF und gescannte Dokumente (Entscheidung offen). DOCX wird ohne DTD gelesen (Entity-Angriffe ausgeschlossen).

**Datenschutz:** Keine Netzwerkzugriffe; „Anbieter öffnen“ öffnet nur auf Klick eine Website. Kopieren betrifft nur die lokale Zwischenablage. Hinweise auf möglicherweise sensible Inhalte (Schlüsselmuster, Zuweisungen von Passwörtern, private Schlüssel, Benutzerpfade, E-Mail-Adressen) sind keine vollständige Erkennung.

**Paket 08 – Export- und Kontextintegrität:** Im Exportdialog verwenden Vorschau, Kopieren, Markdown-/Text-Export und die Übergabemarkierung dieselbe flüchtige Projektion derselben beim Öffnen eingefrorenen Auswahl. Abgewählte Quellen gelangen nicht in den gerenderten Prompt oder den eingefrorenen Übergabekontext; fehlende Quellen werden angezeigt und im Paketmanifest als nicht enthalten dokumentiert. Eine dynamische Dokumentreferenz darf die aktuelle Fassung auflösen; eine explizite `doc_id@version_id` muss exakt vorhanden sein und fällt nie still auf die neueste Fassung zurück. Mehrfachreferenzen derselben Quelle werden einmal gerendert.

Manuelle Änderungen an der Vorschau sind Teil des ausgehenden Inhalts. Sensitivitätshinweise und Umfangskennzahlen werden anhand dieses tatsächlich angezeigten Textes aktualisiert; die heuristische Prüfung bleibt unvollständig.

Das Kontextpaket bleibt `glide-context-package` 1. Die vollständige `prompt.json` ist ein bewusst umfassender Sicherungsexport und kann ausgeblendete Promptfelder enthalten; dies wird im Dialog kenntlich gemacht. `PROMPT.md` enthält den ausgewählten ausgehenden Text. Originaldateien werden nicht als vollständig auf Geheimnisse geprüft dargestellt. Der Paketbau begrenzt auf 100 ZIP-Einträge einschließlich Manifest, 128 MiB je Datei und 512 MiB Gesamtinhalt, prüft relative POSIX-/Windows-Namen und reservierte Namen, verhindert Mehrdeutigkeiten ohne Beachtung der Groß-/Kleinschreibung, kopiert in Blöcken und prüft Signatur und SHA-256 der tatsächlich geschriebenen Bytes. Erst nach erfolgreicher ZIP-Prüfung wird das temporäre Archiv an die Zielstelle verschoben; bei Fehlern bleibt ein vorhandenes Ziel unverändert. Dies ist keine gemeinsame Transaktion mit dem Arbeitsbereich.

**PDF-Freigabe:** pypdf bleibt optionale lokale Textextraktion ohne Ausführung eingebetteter Inhalte, Netzwerkzugriff, OCR oder automatische Anhangsöffnung. Dateigröße, Seitenzahl und ausgegebene Zeichen sind begrenzt; diese Grenzen isolieren jedoch nicht Laufzeit oder Speicherverbrauch *während* `page.extract_text()`. Ohne plattformübergreifend nachgewiesene Prozess-/Ressourcenisolation bleibt die PDF-Produktionsfreigabe blockiert. Native Windows-/macOS- und PyInstaller-Paketierung ist damit ebenfalls nicht als abgenommen belegt.

## Vorbereitung künftiger Aufgabenformatstufen (Format 28+)

Auftrag 02.11.2026 (fortgeschrieben 29.11.2026 nach Aktivierung von Format 27 in Teil 05 / D107): Format 27 ist im aktuellen Entwicklungsstand aktiv (Kapitelanker, Kapitelverweise, `nav_parent_id`; Migration und Vorsicherung `liste_vor_format27_*.json` durch T365/T371/T372 belegt). Die folgenden Grundsätze gelten als verbindlicher Entwurfsrahmen für eine mögliche **künftige Formatstufe 28** (noch nicht aktiviert) – keine Behauptung bereits vorhandener Felder.

| Bereich | Vor einer Aktivierung festzulegen |
|---|---|
| Dokumente und Blöcke | Stabile IDs und Typkennung je tatsächlich eingeführtem Block, Reihenfolge unabhängig vom Titel, eindeutige Elternbezüge und klare Inline-/Blockformatgrenzen. Bestehende Aufgabenreferenzen bleiben dieselben Originalaufgaben; keine Kopien durch Verschieben oder Export |
| Herkunft und Austausch | Quellsystem, stabile Quell-ID, Import-/Vergleichszeitpunkt und lokale Änderung getrennt; keine Kontokennungen, geheimen Tokens oder absoluten Benutzerpfade in portablen Daten. Bereits vorhandenes `notion_source` weiterverwenden statt duplizieren |
| Zeit und Planung | Fälligkeit, Bearbeitungstag, Aufwand, gebuchte Zeit und Erinnerungszustellung getrennt. Lokales Datum, Zeitpunkt und Zeitzone ausdrücklich unterscheiden; UTC-Offset allein ersetzt keine IANA-Zone |
| Anhänge | Stabile Anhangs-ID, relativer geprüfter Speichername, Originalname, Medientyp, Länge und SHA-256; niemals einen externen Dateipfad als portable Referenz schreiben. Metadaten sind keine Malwarefreigabe |
| Wiederherstellung und Änderungen | Erstellungs-/Änderungszeit, Papierkorborsprung, Archivzustand, Quellbezüge und Wiederholungs-/Animationsmetadaten erhalten. Vollständiger Rundlauf einschließlich versteckter/archivierter/gelöschter Inhalte |
| Erweiterungen | Eindeutige Namensräume und Versions-/Fähigkeitsangaben. Unbekannte schreibrelevante Felder kontrolliert ablehnen bzw. nur lesend öffnen; weder still verwerfen noch unvalidiert ausführen |
| Persönlich und gerätebezogen | Portable inhaltliche Einstellungen von Fensterlage, lokalen Sperr-/Diagnosedaten, Gerätezeiger und Caches trennen; keine automatische Cloud-/Kontofunktion einführen |

Aktivierung erst zusammen mit konkretem implementiertem Feature, normalisiertem Schema, begrenztem Lesen/Schreiben, Originalvorsicherung und Migration. Pflichtproben: fehlende/zusätzliche Felder, ungültige Typen und IDs, zyklische/verwaiste Bezüge, Unicode, Grenzen, Import/Export, alte Leser, Undo/Redo und Schreiben nach Neustart. Neue Daten erfordern tatsächliche Speicher-/Backup-/Austauschunterstützung; eine bloße Versionszahl genügt nicht.
