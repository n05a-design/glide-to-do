# Glide 1.4.2 – HQA-Verbesserungsregister

Stand 26.12.2026 · Glide 1.4.2 · Glide-System V1.141.40

**Nachprüfung am 26.12.2026.** Auf Main `00980f87` sind die Korrekturen aus #319 integriert. T420 bestand auf Linux und Windows jeweils 26 Fälle. Für HQA-024 bleibt R16 bei echter Windows-Skalierung offen. Die Statuszeile im Pixelsymbol bleibt ein dokumentierter Lesbarkeitsbefund. Wechselnde Umbrüche beim Zeichnen würden die nutzbare Höhe der Zeichenfläche verändern. Eine spätere vollständige Anzeige bei Bedarf muss ohne Rasterverschiebung funktionieren. Die [persönliche Prüfliste](Glide_Manuelle_Pruefung.md) führt die Inhaberbestätigungen.

**Integrationsstand am 23.12.2026.** HQA-001 bis HQA-013 einschließlich der persönlichen macOS-Abnahme liegen in Main `22a38de1`. Die Einträge unten bewahren den Stand zum Zeitpunkt der jeweiligen Korrektur. Technische Nachweise siehe [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#lokale-freigabeprüfung-für-glide-140-23122026).

## HQA-001 – Showcase-Hinweisdialog

**P1 · Start und Wiederherstellung · integriert mit PR #274 auf Main `adc7b316`.** Ein untergeordneter Erfolgshinweis blockierte den stillen Erstimport. Behebung und technischer Rot-Grün-Nachweis stehen im [CHANGELOG](../01_Repository/Glide/CHANGELOG.md#hqa-001-showcase-hinweisdialog-21122026). Beim persönlichen deutschen Showcase-Erststart auf `adc7b316` erschien kein zusätzlicher Dialog.

## HQA-002 – Vorlagenauswahl im Dateimenü

**P2 · Vorlagen und Hauptmenü · Korrekturcommit `304c5847` auf `codex/glide-hqa-002-vorlagenmenue`.**

- **Ist und Reproduktion.** In Glide 1.4.0 auf Main `adc7b316` unter macOS **Datei → Neu anlegen** öffnen. „Aus Vorlage“ fehlt. Der Einstieg in der Bibliothek funktioniert einschließlich Formular, gefüllter Vorschau und Abbruch.
- **Soll und Auswirkung.** **Datei → Neu anlegen → Aus Vorlage** öffnet dieselbe Vorlagenauswahl wie die Bibliothek. Der Einstieg soll beim Anlegen eines neuen Objekts direkt auffindbar sein.
- **Ursache und Korrektur.** Der gemeinsame Menübaum führte `ListApp.choose_creation_template` in diesem Untermenü nicht auf. Der neue Eintrag bindet denselben Rückruf und dieselbe DE/EN-Beschriftung. Der Aktionskatalog ordnet den Eintrag unter „Neu anlegen“ ein. Die Python-Lieferfassung übernimmt beide Quelländerungen bytegleich.
- **Rot–Grün.** Eine fensterlose Probe ruft den produktiven Menübaum auf. Auf der Basis fehlt der Eintrag. Auf dem Korrekturschnitt sind der Menüpfad und die Einmaligkeit in DE/EN sowie der vorhandene Rückruf, der Abbruch ohne Neuanlage und die Zuordnung im Aktionskatalog geprüft. `test_bedienung33316.py` sichert zusätzlich die Kennung, Beschriftung und den Pfad im Tk-Aktionsmenü ab.
- **Qualifizierung.** Fachtests für Aktionsmenü und Suche (38), Systemregister (15), WA-50/T322 (10), Shell-Konformität, Dokumentationsprüfung und strenge Lieferparität sind lokal bestanden. Persönliche macOS-Menüprobe am 22.12.2026 auf dem kombinierten Korrekturstand `7a48df88` bestanden. „Datei → Neu anlegen → Aus Vorlage“ öffnete die Auswahl, der Testkunde erschien in der Vorschau und Esc brach ohne Neuanlage ab. Vollständige lokale Grundstufe und Remote-Qualifizierung stehen aus.

## HQA-003 – Einstellungsdialog blockiert die Bedienung

**P1 · Einstellungen und modale Fenster · in persönlicher macOS-Abnahme am 22.12.2026 beobachtet.** Glide 1.4.0, System V1.141.3, Main `adc7b316`, CPython 3.14.11 und Tk 9.1 Aqua, deutscher Stadtlicht-Showcase.

- **Ist und beobachteter Ablauf.** Nach vorherigen Einstellungen- und Seitenleistenproben öffnete ⌘ + Komma aus „Phasen und Meilensteine“ das Fenster „Einstellungen“ auf „Allgemein“. Der Dialog nahm laut Inhaber keine Eingaben an und ließ sich nicht schließen. Auch nach App-Wechsel mit ⌘ + Tab reagierte „Abbrechen“ nicht. Gezielte Gegenprobe nach dem Neustart: Heute und Eingang waren per Maus erreichbar. Öffnen und Bedienen der Einstellungen über die Seitenleiste funktionierte. Nach Öffnen mit ⌘ + Komma wirkte der Dialog doppelt ausgelöst. Beim erneuten Öffnen und Schließen wurde die Blockade erneut beobachtet. Weitere Gegenprobe auf `adc7b316`: Nach dem ersten Klick auf „Abbrechen“ erschien die Einstellungsansicht ohne neuen Tastendruck erneut. Dieses Fenster ließ sich abbrechen. Beim nächsten ⌘ + Komma blieb „Abbrechen“ dunkel hinterlegt und reagierte nicht. Die vier lokalen Aufnahmen zeigen außerdem ein zunächst leeres Einstellungsfenster.
- **Soll und Auswirkung.** Die Einstellungen nehmen Maus- und Tastatureingaben an. Bei leerer Suche schließen Esc, „Abbrechen“ und das Fensterkreuz den Dialog. Danach ist die vorherige Ansicht wieder bedienbar und erhält den Fokus zurück. Im beobachteten Zustand konnte die Abnahme erst nach einem Neustart weitergehen.
- **Technische Eingrenzung.** Die lokale Prozessprobe zeigte die Tcl/Tk-Ereignisschleife mit Timerereignissen. Der Aqua-Quellstand belegt ein natives Komma-Key-Equivalent, das `::tk::mac::ShowPreferences` aufruft. Glide hatte gleichzeitig einen direkten Tk-Rückruf für `<Command-comma>`. Wie beide Auslöser bei einem physischen Tastendruck zusammenspielen, ist noch nativ zu bestätigen. Die Prozessprobe und das Bildschirmfoto bleiben lokal.
- **Wiederanlauf.** Vor dem Beenden wurden 48 Dateien des synthetischen Showcase-Bestands kopiert und anhand von SHA-256 verifiziert. Der alte Prozess endete nach SIGTERM mit Status 139. Der offizielle DE-Starter öffnete denselben Arbeitsordner erneut. Die Aufgabendatei war bytegleich zur Sicherung und der neue Prozess hielt die Datensperre. Der Status 139 wird bei der Reproduktion getrennt vom ursprünglichen Dialogproblem geprüft.
- **Korrektur und Commit.** `5e4b2484` auf `codex/glide-hqa-003-einstellungsdialog`. Beide Pfade nutzen denselben Leerlaufauftrag. Ein weiterer Aufruf während der Planung oder der offenen modalen Sitzung löst keinen zusätzlichen Öffnungsvorgang aus. Der Mausklick über die Seitenleiste und der Strg-Komma-Pfad behalten ihren bisherigen Einstieg.
- **Rot–Grün und Qualifizierung.** Die fensterlose Regression in `test_settings_host.py` scheitert vor der Korrektur an der direkten Ausführung. Danach bestätigt sie einen einzigen Leerlaufauftrag, die Sperre gegen einen verschachtelten Aufruf und die erneute Öffnung nach Abschluss. Der erweiterte Tk-Integrationstest übt beide Einstiegspunkte im selben Zyklus aus. Der automatisierte Tk-Integrationstest, die vollständige lokale Grundstufe und die Remote-Qualifizierung stehen aus.
- **Persönliche macOS-Gegenprobe bestanden.** Inhaberprüfung am 22.12.2026 auf `7a48df88` mit System V1.141.5 und dem getrennten deutschen Stadtlicht-Showcase. Drei Umläufe aus „Reiseführer · Überblick“: ⌘ + Komma öffnete jeweils genau einen Einstellungsdialog, die Suche nahm Eingaben an und „Abbrechen“ gab die Bedienung an den Reiseführer zurück. Esc funktionierte ebenfalls.

## HQA-004 – Feldmaße und Gliederung im Aufgabeninspektor

**P2 · Aufgabenbearbeitung · lokal korrigiert auf `codex/glide-hqa-004-aufgabeninspektor`.**

- **Ist und Reproduktion.** In der schmalen macOS-Ansicht „Briefing und Anforderungen“ den Inspektor für „Ansprechpartner und Entscheidungswege …“ öffnen. „Erledigen“ ist sichtbar niedriger als die Wichtigkeitsauswahl. „Aufwand in Minuten“ und „Erfasste Zeit in Minuten“ stehen in flachen Eingabefeldern mit engem Textinnenrand. Die Rückmeldung vom 23.12.2026 nennt außerdem die schwer erkennbare Gliederung.
- **Ursache und Korrektur.** Der Inspektor mischte ungepolsterte Tk-Entries, einen 32-px-Aktionsknopf und die Standard-Auswahlfelder. „Erledigen“ und Wichtigkeit teilen jetzt die schriftabhängige Standardhöhe. Einzeilige Titel-, Minuten- und Wiederholungsfelder verwenden den vorhandenen Feldrahmen mit mindestens 42 px Höhe und 12 px Textinnenrand. Zusätzlicher Abstand trennt Fälligkeit, Bearbeitungstag und Labels von den jeweils vorigen Feldern. Der Titel bleibt hervorgehoben, der Restzähler steht darunter.
- **Qualifizierung.** 113 fensterlose Tests für Planung, Aufgabenbearbeitung, Barrierefreiheitsbindungen, Modulbudget und Systemregister bestanden. Syntax, Dokumentationslinks, Shell-Konformität, App-Import und bytegleiche Python-Lieferfassung geprüft. Die ergänzte Tk-Geometrieprobe im bestehenden Inspektortest prüft Höhe und Flucht bei 860 × 700. Die nachfolgenden Absätze dokumentieren die native Gegenprobe und die persönliche Sichtprüfung.
- **Nachschärfung nach Sichtprobe (23.12.2026).** Das Checklistenfeld übernimmt die Standardhöhe und den Textinnenrand. Checkliste und Anhänge bilden die linke Spalte. Verknüpfungen, Voraussetzungen und Fundorte stehen rechts. Die Abschlussaktionen fluchten in einer eigenen Zeile. Unter 432 px verfügbarer Inhaltsbreite wechseln beide Bereiche in eine Spalte.
- **Native Gegenprobe.** Der erweiterte Tk-Inspektortest unter Aqua 9.1 bestand alle 25 Prüfschritte, einschließlich 860 × 700 mit zwei gleich breiten Spalten und 360 px Seiteninspektor mit einer Spalte. Speichern, Rückgängig, Verwerfen, Checklistenaktionen nach einem Schreibfehler und Wiederöffnung blieben funktionsfähig. Die korrigierte Vorschau läuft mit einer eigenen Kopie des Stadtlicht-Bestands.
- **Bildlauf-Nachschärfung (23.12.2026).** Ein Mausradschritt über der kurzen Beschreibung bewegte den Inspektor auf `8c10b96f` nicht. Ein mehrzeiliges Feld behält seinen eigenen Bildlauf, solange es sich in Bewegungsrichtung weiterbewegen kann. Danach scrollt der Inspektor. Er bündelt die äußeren Schritte pixelgenau und aktualisiert seine Geometrie bei Größenänderungen.
- **Rot–Grün unter Aqua 9.1.** Die native Inspektorprobe blieb zuvor beim Mausradschritt über der kurzen Beschreibung stehen. Mit der Korrektur bewegt ein Mausradschritt die äußere Ansicht um 24 px, drei kleine Trackpad-Ereignisse zusätzlich um 15 px. Eine lange Beschreibung scrollt zunächst intern. Von ihrer Unterkante aus erreicht dieselbe Geste das Formularende. Alle 26 Inspektor-Prüfschritte, die ergänzende Vorlagen-/Startseitenregression und die strenge Python-Lieferparität sind grün.
- **Persönliche macOS-Abnahme (23.12.2026).** Der Inhaber bestätigte auf `07a29f1d` beide Spalten im schmalen Fenster und den durchgängigen Trackpad-Bildlauf bis zum Formularende.

## HQA-005 – Themenfarbe für die aktive Ansicht

**P2 · Ansichtsumschalter · lokal korrigiert auf `codex/glide-hqa-005-ansichtsfarbe`.**

- **Befund und Entscheidung (23.12.2026).** Die Auswahl von Liste, Tabelle und Pinnwand wechselte zwischen neutralem Grau und grauem Hover. Der Inhaber möchte für die ausgewählte Darstellung dieselbe Themenfarbe wie in der Seitenleiste.
- **Korrektur.** Der vorhandene Ansichtsumschalter verwendet für genau die aktive Darstellung die Rollen `selection` und `selection_text`. Die Füllung bleibt beim Überfahren sichtbar und wird bei Themenwechsel neu gesetzt. Die neutralen Zustände der übrigen Werkzeuge bleiben im bestehenden U15-Vertrag.
- **Native Rot–Grün-Prüfung.** Die Erweiterung von `test_oberflaeche33321.py` scheitert auf `c0c308bd` an der grauen Listenwahl. Unter Aqua 9.1 prüft sie auf dem korrigierten Stand alle Designs beim Öffnen, den Wechsel Liste/Tabelle/Pinnwand, die tatsächlich gezeichnete Füllung beim Überfahren und den Symbolkontrast.
- **Außenkontur (Inhaberregel, 23.12.2026).** Bei gefüllten Feldern und Schaltflächen entspricht jede gezeichnete Außenkontur der aktuellen Füllfarbe. Der gemeinsame Glide-Schaltflächenrenderer setzt die Farbe für Auswahl und Hover; der Tastaturfokus erscheint innen mit Kontrast. Der erweiterte Aqua-Test liest die gezeichnete Kontur für Liste, Tabelle und Pinnwand bei Hover und Fokus aus. Er scheitert vor der Korrektur an der andersfarbigen Kontur und besteht danach einschließlich des inneren Fokuskontrasts.
- **Persönliche macOS-Abnahme (23.12.2026).** Der Inhaber bestätigte die korrigierte Kontur auf `a64c8b8b`.

## HQA-006 – Direktes Zurückholen aus dem Archiv

**P2 · Listen und Ordner · lokal korrigiert auf `codex/glide-hqa-006-archivaktion`.**

- **Befund (23.12.2026).** Im Archiv öffnete der Linksklick auf „Archivprobe“ die Liste. Der Rechtsklick öffnete beim Inhaber kein Menü. Der Inhaber verlangt eine direkte Schaltfläche auf der Kachel.
- **Korrektur.** Im Archiv gibt es pro Listen- oder Ordnerkachel „Aus Archiv zurückholen“. Die Aktion nutzt denselben Rückholweg wie das Kontextmenü. Die normale Kachelfläche öffnet weiterhin die Liste oder den Ordner. Der Button erhält beim Tastaturfokus eine sichtbare Markierung und wird bei Bedarf in den sichtbaren Bereich gescrollt.
- **Native Rot–Grün-Prüfung.** Der erweiterte Bibliothekstest meldete auf `27b20bce` die fehlende Schaltfläche. Auf dem korrigierten Stand bestanden unter macOS das Zurückholen einer gefüllten Liste per Klick und eines Ordners per Tastatur, die Fensterbreite 860, der Erhalt von Zuordnung und Aufgaben sowie die einmalige Aktualisierung der Ansicht. Systemregister, Modulbudget, Syntax, Dokumentation und Python-Lieferparität bestanden. Die korrigierte Vorschau zeigt „Archivprobe“ in einer separaten Kopie. Die persönliche Klickprobe steht aus.
- **Persönliche macOS-Abnahme und Nachprüfung (23.12.2026).** Der Inhaber bestätigte das Zurückholen mit dem neuen Button. Der vermisste Text „Test“ lag als Inline-Entwurf in der vorigen Prüfkopie. Beim Anlegen der Archivvorschau fehlte die Übernahme der Entwurfsdatei. Der Originaltext wurde in einer isolierten Fortsetzung über Glides Inline-Erfassung gespeichert. Archivieren und Zurückholen per Kachelbutton erhielten dieselbe Aufgabenkennung, genau einen Eintrag und den ursprünglichen Ordner. Der zwischenzeitliche Fehlerdialog stammte von einer zu strengen Dateivergleichsprüfung im lokalen Prüfskript. Die erneute Probe prüfte den gespeicherten Zustand und den sichtbaren Eintrag.
- **Persönliche Wiederholungsprobe mit Inhalt (23.12.2026).** Der Inhaber archivierte „Archivprobe“ mit „Test“ erneut und holte sie zurück. Der gespeicherte Stand bestätigt eine aktive Liste im ursprünglichen Ordner mit genau einer Aufgabe und derselben Aufgabenkennung.

## HQA-007 – Seitenleistenabstände und weitere Ansichten

**P2 · Seitenleiste · lokal korrigiert auf `codex/glide-hqa-007-seitenleiste`.**

- **Befund (23.12.2026).** Die Zeile zum Ein- und Ausklappen von Labels, Vorlagen und Papierkorb erschien leer. Zwischen Systemnavigation, „Angeheftet“ und den Inhaltsbereichen blieb auffällig viel Platz.
- **Korrektur.** Der Umschalter trägt „Mehr Ansichten“ beziehungsweise „Weniger zeigen“ in der sichtbaren Titelspalte und nutzt die bestehenden Klapppfeile. Die Navigation reserviert genau die sichtbaren Zeilen. Einklappen funktioniert auch bei einer geöffneten sekundären Ansicht. „Angeheftet“ verwendet dieselbe Überschriftenschrift wie die übrigen Gruppen und steht 6 px unter dem vorigen Block. Vor Seiten bleiben 12 px, zwischen den weiteren Inhaltsbereichen 8 px.
- **Native Rot–Grün-Prüfung.** Auf der Basis blieb die Titelspalte leer. Der erweiterte UI-Test bestand unter macOS für sichtbare Titel und Klappmarker, passende Zeilenzahl und Einklappen bei geöffneter Vorlagenansicht. Die übrigen UI-Regressionen einschließlich 860/1280 px und Hell/Dunkel liefen mit.

## HQA-008 – Einstellungsfuß in der Seitenleiste

**P2 · Seitenleiste · lokal korrigiert auf `codex/glide-hqa-008-einstellungsfuss`.**

- **Befund (23.12.2026).** „Einstellungen“ wirkte durch kleinere Schrift, ein kleines Zahnrad, eigene Einrückung und größere Fußabstände vom übrigen Seitenleisteninhalt abgesetzt.
- **Korrektur.** Der Fuß übernimmt die Schrift und Zeilenhöhe sowie die Symbol- und Textachsen der Systemnavigation. Die Trennlinie bleibt sichtbar. Der Abstand ober- und unterhalb der Schaltfläche beträgt je 4 px. Die schmale Leiste zeigt das mittige Zahnrad mit Tooltip.
- **Native Prüfung.** Die separate Aqua-Prüfung bestand bei 860 und 1280 px Fensterbreite, normaler und großer Schrift, Hell/Dunkel, Deutsch/Englisch sowie für Klick, Enter, Leertaste, Fokus und alle drei Zustände der Seitenleiste. Die T407-Einzelprobe 17 endete auf der Basis und auf dem Kandidaten vor den Assertions während der Tk-Ereignisverarbeitung. Der separate Prüflauf nutzte den produktiven App-Einstieg. Persönliche Sichtabnahme und Windows-Prüfung stehen aus.

## HQA-009 – Angeheftet und Klapppfeile

**P2 · Seitenleiste · lokal korrigiert auf `codex/glide-hqa-009-seitenleistenpfeile`.**

- **Befund (23.12.2026).** „Angeheftet“ war optisch zu dominant. Der Klapppfeil hatte eine andere Farbe als seine Beschriftung. „Mehr Ansichten“ verwendete ein Schriftzeichen mit abweichender Form.
- **Korrektur.** Überschrift und Einträge von „Angeheftet“ fluchten mit der Symbol- und Textspalte der Systemnavigation. Die Überschrift verwendet die Schrift normaler Seitenleistenzeilen und dieselbe gedeckte Farbe für Pfeil und Text. „Mehr Ansichten“ verwendet das gleiche gefüllte Dreieck wie die übrigen Bereiche.
- **Native Prüfung.** Unter macOS bestanden die Klappmechanismen per Maus und Tastatur sowie die Prüfung der Systemnavigation bei 860 und 1280 px in Hell/Dunkel. Dreiecksrichtung und gemeinsame Vordergrundfarbe sind im Ruhe- und Auswahlzustand geprüft. Die 860-px-Vorschau enthält den bisherigen Prüfbestand. Persönliche Sichtabnahme und plattformübergreifende Prüfung stehen aus.

## HQA-010 – Hover in der Seitenleiste

**P2 · Seitenleiste · lokal korrigiert auf `codex/glide-hqa-010-seitenleisten-hover`.**

- **Befund (23.12.2026).** Beim Überfahren ragte „Einstellungen“ durch eine gerundete Fläche mit eigenen Innenrändern und einen doppelten Tooltip aus dem Zeilenraster heraus. Ober- und unterhalb der Fläche blieben unterschiedliche sichtbare Abstände.
- **Korrektur.** Der Hover-Hintergrund füllt die Einstellungszeile bis zu den Kanten der Systemnavigation. Die breite Leiste berücksichtigt den Platzbedarf der Scrollleiste und verteilt den vertikalen Freiraum um die Zeile unter Berücksichtigung des Karteninnenrands. Der Tooltip erscheint bei gekürzter Beschriftung sowie in der schmalen Leiste.
- **Native Prüfung.** Unter macOS bestanden Kantenabgleich mit und ohne Scrollleiste, Hover und Rückkehr zur Ruhefarbe in Hell/Dunkel, Tooltip in breiter und schmaler Leiste, Tastaturfokus, Enter und der Wechsel der Leistenmodi. Die Prüfkopie verwendet eine getrennte Kopie der bisherigen Prüfdaten.

## HQA-011 – Fokus nach dem Schließen der Einstellungen

**P2 · Seitenleiste · lokal korrigiert auf `codex/glide-hqa-011-einstellungsfokus`.**

- **Befund (23.12.2026).** Nach dem Schließen des per Maus geöffneten Dialogs wurde der Fokusrahmen um „Einstellungen“ sichtbar. Der Mausklick hatte vor dem Öffnen das Rücksprungziel für den Fokus gewechselt.
- **Korrektur.** Der Einstellungszugang in beiden Leistenbreiten erhält den bisherigen Fokus bei Mausbedienung. Nach Aktivierung per Tastatur kehrt der Fokus mit sichtbarer Markierung zur Einstellungszeile zurück.
- **Native Rot–Grün-Prüfung.** Der erweiterte Einstellungstest reproduzierte nach Mausklick und Schließen über die Fensteraktion den falschen Fokus in der breiten und schmalen Leiste auf HQA-010. Auf HQA-011 bestanden beide Fälle mit Rückkehr zum vorherigen Element und ohne Fokusrahmen auf der Einstellungszeile. Öffnen per Enter und sichtbare Fokusrückgabe zur Einstellungszeile bestanden ebenfalls.

## HQA-012 – Dezenter Umschalter für weitere Ansichten

**P2 · Seitenleiste · lokal korrigiert auf `codex/glide-hqa-012-dezente-ansichten`.**

- **Befund (23.12.2026).** „Mehr Ansichten“ und „Weniger zeigen“ hatten dieselbe auffällige Schrift wie die primären Systemansichten.
- **Korrektur.** Beide Zustände verwenden wie „Angeheftet“ die Schrift normaler Seitenleistenzeilen und dieselbe gedeckte Farbe für Text und Klappdreieck.
- **Native Prüfung.** Der macOS-Oberflächentest prüfte beide Zustände, Typografie, Pfeilrichtung, Vordergrund sowie die Auswahlfarbe und das Umschalten. Die übrigen Prüfungen der Oberfläche bei 860 und 1280 px in Hell/Dunkel liefen mit.

- **Beschriftung (HQA-013, 23.12.2026).** Der Inhaber präzisierte den Wortlaut zu „Mehr anzeigen“ und „Weniger anzeigen“. Beide Beschriftungen sind im macOS-Oberflächentest geprüft.
- **Persönliche macOS-Abnahme (23.12.2026).** Der Inhaber bestätigte die Seitenleiste auf der Prüfkopie HQA-013.

**Listenübergreifendes Verschieben und Rückgängig (23.12.2026).** Der Inhaber bestätigte auf HQA-013, dass „Test“ in „Briefing und Anforderungen“ genau einmal angezeigt wurde und nach ⌘Z genau einmal in „Archivprobe“ zurückkehrte. Der gespeicherte Bestand nach ⌘Z enthält „Test“ einmal in „Archivprobe“ und keinen Eintrag dieses Namens in „Briefing und Anforderungen“.

**Wiederholen nach listenübergreifendem Verschieben (23.12.2026).** Der Inhaber bestätigte auf HQA-013, dass ⌘⇧Z „Test“ erneut genau einmal nach „Briefing und Anforderungen“ verschob und ⌘Z den Punkt wieder nach „Archivprobe“ zurückbrachte. Der gespeicherte Bestand nach dem zweiten ⌘Z enthält „Test“ einmal am ursprünglichen Ort.

**Labelzuweisung und Übersicht (23.12.2026).** Der Inhaber bestätigte auf HQA-013, dass „Test“ in der Übersicht „Labels“ genau einmal in „Freigabe“ erscheint. Der gespeicherte Bestand enthält „Test“ genau einmal in „Archivprobe“ mit der zugehörigen Labelkennung.

**Quellnavigation aus der Labelübersicht (23.12.2026).** Der Inhaber bestätigte auf HQA-013, dass „Test“ aus „Labels → Freigabe“ per Doppelklick und Enter die Quellliste „Archivprobe“ öffnet und dort sichtbar markiert wird.

**Labelwechsel per Ziehen (23.12.2026).** Der Inhaber bestätigte auf HQA-013, dass „Test“ in der Labelübersicht beim Ziehen von „Freigabe“ nach „Warten“ genau einmal in der Zielgruppe erscheint. ⌘Z stellt „Freigabe“ wieder her. Die Aufgabe bleibt in „Archivprobe“.

**Abschluss der persönlichen macOS-Abnahmerunde (23.12.2026).** Der Inhaber bestätigte auf HQA-013, dass „Als erledigt markieren“ aus der Labelübersicht direkt in „Archivprobe“ wirkte. ⌘Z stellte den offenen Zustand mit „Freigabe“ wieder her. Der gespeicherte Endstand enthält „Test“ einmal in „Archivprobe“, offen und mit „Freigabe“. Damit ist diese persönliche Runde abgeschlossen. Die vollständige Veröffentlichungsvorbereitung bleibt eine eigene Prüfung.

## HQA-014 – Kopfzeile nach dem Kompaktmodus

**P2 · Kopfkachel und Kompaktmodus · Korrektur auf `claude/project-thread-6d66ka`.**

- **Befund (24.12.2026, Windows-Prüfung auf Main `85958e28`).** Kompaktmodus auf einer Seite ein- und ausschalten: Die Werkzeugzeile „Liste, Nummeriert, Aufgabe …“ steht danach über dem Titelbereich. Gegenüber 1.2.1 neu.
- **Ursache.** `enter_compact_mode` und `leave_compact_mode` packten ihren Kopf hinter die noch gepackte Werkzeugzeile der `HeaderCard`. Damit stand auch der Kompaktkopf unter der Werkzeugzeile, solange diese sichtbar war.
- **Korrektur.** `compact_mode.pack_above` packt beide Köpfe immer vor die Werkzeugzeile.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** Der erweiterte Pflichtfall `kompakt` in `test_arbeitsmodi.py` scheitert vor der Korrektur am Kompaktkopf unter der Werkzeugzeile und besteht danach zwei vollständige Wechsel. Unter Windows (100 % Skalierung) und macOS 27.3.1 aus dem Quellstand gegengeprüft.

## HQA-015 – Verkleinerte Fotos als Mosaik

**P2 · Bildvorschau · Korrektur auf `claude/project-thread-6d66ka`.**

- **Befund (24.12.2026, Windows-Prüfung auf Main `85958e28`).** Verkleinerte Fotos erscheinen unter Windows als grobes Mosaik. Der Code war schon in 1.0.3 und 1.2.1 enthalten. Linux nutzt denselben Weg, macOS lädt über `nsimage`.
- **Ursache.** `copy -zoom p -subsample q` in einem Aufruf lässt zuerst Bildpunkte aus und wiederholt die übrigen. Bei 512 auf 470 px blieben 43 verschiedene Spalten.
- **Korrektur.** `image_preview.scaled_copy` vergrößert je Achse zuerst und lässt danach aus. Große Bilder laufen streifenweise mit begrenztem Zwischenbild. Eine Glättung findet weiterhin nicht statt.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_bilder330.py` prüft Zielgröße und Wiederholungen von Spalten und Zeilen bei drei Breiten sowie den Streifenweg. Mit dem alten Einzelaufruf scheitert die Prüfung. 1600 × 1200 auf 1000 px dauerte im Prüfcontainer rund 0,1 s. Unter Windows aus dem Quellstand gegengeprüft (100 % Skalierung).

## HQA-016 – Einstellungen im fertigen Paket nicht erreichbar

**P1, release-blockierend · Paketbau Windows und macOS · Korrektur auf `claude/project-thread-6d66ka`.**

- **Befund (24.12.2026).** Im Windows-Paket von Main `85958e28` und im lokal gebauten macOS-Paket von `9870384c` öffnen sich die Einstellungen nicht. Aus dem Quellstand gestartet tritt der Fehler nicht auf. 1.2.1 ist nicht betroffen.
- **Ursache.** `package_sources.py` legt die Laufzeitdateien von `glide_shell` in den Bauordner, `package_spec.py` übergab PyInstaller aber nur `resources`, `licenses` und `glide-input.json`. Im Paket fehlten `SETTINGS_TEXTS.json`, `ECOSYSTEM_CATALOG.json` und die sechs Logos unter `brand_assets`. Die Startprobe verglich nur Dateien unter `resources` und öffnete die Einstellungen nicht.
- **Korrektur.** `package_spec.package_data` übernimmt alle Laufzeitdateien der App-Pakete aus dem Bauordner. Neue Dateien, die `package_sources.included` zulässt, kommen damit von selbst ins Paket.
- **Startprobe.** Sie vergleicht jetzt alle mitgelieferten Dateien außer Python-Quellen und `vendor` mit ihrer Prüfsumme, prüft Katalog und Logos und baut jede Einstellungskategorie auf, auch „Über diese App“ und „Weitere Projekte“. Sie läuft unter Windows und macOS vor jeder Paketfreigabe.
- **Rot–Grün.** Mit PyInstaller 6.22.3 unter Linux gebaute Prüfpakete: Ohne die Korrektur scheitert die Einstellungsprobe, mit ihr läuft sie durch. Linux ist keine Lieferplattform; maßgeblich sind die Paketjobs der CI.

## HQA-017 – Textkante der Seitenleiste

**P3 · Seitenleiste · Korrektur in Main, enthalten in 1.4.1 (System V1.141.21).**

- **Befund (24.12.2026, Windows-Aufnahme des Inhabers).** Der linke Abstand der Einträge auf oberster Ebene ist uneinheitlich. Textbeginn in der Aufnahme: „Angeheftet“ und „Einstellungen“ 48 px, Systemzeilen 49 px, Bereichsüberschriften 53 px.
- **Ursache.** Vier Bauarten setzten den Abstand hinter der Symbolspalte je für sich: ttk-Zelle 4 px, Bereichsüberschrift 5 px, „Angeheftet“ 0 px, Einstellungsfuß 3 px. Bei Labels kommen Rahmen und Innenabstand hinzu, unter Windows 3 px und unter X11 2 px. Der bisherige Test verglich die Außenkante des Überschriften-Labels und ließ den Versatz durch.
- **Korrektur.** `sidebar_host.SYSTEM_TEXT_INSET` führt die Textkante. `label_text_gap` rechnet den eigenen Rand des Labels heraus. „Ansichten“ im eingeklappten Zustand nutzt dieselben Achsen.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_sidebar_teil04.py` prüft Text- und Symbolachse in Deutsch und Englisch, allen Schriftgrößen, Hell und Dunkel sowie auf- und zugeklappt. Vor der Korrektur scheitert die Prüfung. Sichtprüfung unter Windows und macOS steht aus.

## HQA-018 – Anfangsfokus modaler Dialoge

**P2 · Schnellerfassung und alle Dialoge über `run_modal` · Korrektur für 1.4.1.**

- **Befund (24.12.2026).** Die Schnellerfassung öffnet ohne Cursor im Titelfeld, sofort getippter Text geht verloren.
- **Ursache.** `modal_session.bring_to_front` rief `focus_force` auf dem Fenster auf, nachdem der Dialog sein Feld fokussiert hatte.
- **Korrektur.** Der Fokus geht auf das gemerkte Feld. Ist es noch nicht angezeigt, folgen kurze Wiederholungen; beim Schließen entfällt der ausstehende Versuch.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_korrekturen141.py` und `test_modalvertrag.py` mit vier neuen Gegenproben. Unter macOS im Vordergrund grün, unter Windows offen.
- **Nachkorrektur.** Die Windows-Vollprüfung auf `4bae1919` zeigte, dass der verzögerte Anfangsfokus einem inzwischen geöffneten dritten Fenster den Fokus nahm. Dieses Fenster behält ihn jetzt, auch wenn es noch nicht angezeigt ist (Fälle `fokus_drittes_sofort` und `fokus_drittes_ausstehend`).

## HQA-019 – Kompaktmodus und Stundenraster

**P3 · Kompaktmodus und Tagesplan · Korrektur für 1.4.1.**

- **Befund (24.12.2026).** In der englischen Oberfläche fehlt der Knopf „More“, lange Aufgabentitel sind ohne „…“ abgeschnitten, die Überschrift des Stundenrasters bleibt deutsch.
- **Korrektur.** Der Knopf behält seinen Platz, `view_metrics.fit_tree_titles` kürzt nach Spaltenbreite, `planning.grid_heading` folgt der Sprache.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_korrekturen141.py`. Unter macOS und Windows offen.

## HQA-020 – KI-Skill im fertigen Paket

**P2 · Paketbau Windows und macOS · Korrektur für 1.4.1.**

- **Befund (24.12.2026).** „KI-Skill exportieren“ scheitert im Paket, weil der Ordner `skills/glide-to-do` fehlt.
- **Korrektur.** Der Paketbau nimmt den Skill auf, die Suche findet ihn im Paket.
- **Nachweis.** Unit-Tests grün. Maßgeblich sind die Paketjobs der CI und die Startprobe auf beiden Plattformen.

## HQA-021 – Dialoge auf kleinen Bildschirmen

**P2 · alle Dialoge · Korrektur für 1.4.1.**

- **Befund (24.12.2026, Windows, simulierter Bildschirm).** Bei 1280 × 720 (Full HD bei 150 %) ragen 24 von 26 Dialogen unter die Taskleiste, bei 960 × 540 (200 %) 25 von 26. Betroffen sind die Schaltflächen am unteren Rand.
- **Ursache.** Dialoge standen über dem Hauptfenster und durften so weit reichen wie dieses. Das Hauptfenster startet mit 1280 × 860 und ist mindestens 700 px hoch, auf diesen Bildschirmen also immer höher als die nutzbare Fläche. Taskleiste, Titelleiste und seitlicher Fensterrahmen zählten nicht mit, feste Mindestgrößen bis 660 px passten nicht. Der Fall tritt im normalen Betrieb ein.
- **Korrektur.** `form_dialog.place` setzt Größe und Lage aller Dialoge auf der nutzbaren Fläche des Bildschirms, auf dem das Hauptfenster steht; Windows nennt sie ohne Taskleiste. Zu große Mindestgrößen werden verkleinert. Speicherstatus, Sicherungsübersicht und Komponenten-Galerie stehen jetzt ebenfalls über dem Hauptfenster. Sicherungsübersicht und Verlauf behalten auch in der Mindestgröße ihre Liste.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_dialoge_m342.py` prüft zusätzlich die Lage auf 1280 × 720 und 960 × 540: vorher 41 Überstände, nachher keiner. Dazu Unit-Tests für `window_geometry.place_over`.
- **Offen.** Gegentest unter Windows und macOS, Ansicht mit echter Skalierung und zweitem Bildschirm. Die Mindestgröße des Hauptfensters (860 × 700) führt HQA-024.

## HQA-022 – Suchfeld der Sicherungsübersicht

**P2 · Sicherungsübersicht · Korrektur für 1.4.1.**

- **Befund (24.12.2026, Sichtprüfung unter Windows).** Vom Suchfeld ist nur ein Strich zu sehen, die Tabelle schneidet Zeilen ab.
- **Ursache.** Der innere Feldrahmen aus `_make_field` war nie angeordnet. Der Tabelle fehlte der Stil `Dialog.Treeview`, unter Windows galten deshalb 17 px Zeilenhöhe.
- **Korrektur.** Feldrahmen angeordnet, Tabelle nutzt den Dialogstil. Alle übrigen Aufrufe von `_make_field` und alle Tabellen in Dialogen sind im Code geprüft und nicht betroffen.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `dialog_messung.py` meldet jetzt nicht angeordnete Eingabefelder und Tabellen ohne Stil; `test_dialoge_m342.py` ist auf dem vorherigen Stand rot. Gegentest unter Windows und macOS offen.

## HQA-023 – Einstellungen öffnen an der alten Stelle

**P3 · Einstellungen · nach 1.4.1 · behoben in System V1.141.22, nativ bestätigt; Rest vom Mac in V1.141.25 behoben, Gegentest dazu offen.**

- **Befund (24.12.2026, Sichtprüfung unter Windows).** Wird das Hauptfenster verschoben, erscheinen die Einstellungen beim zweiten Öffnen an der vorherigen Stelle.
- **Ursache.** `open_settings_dialog` verwendet den vorhandenen Dialog wieder und zentriert ihn nur beim ersten Öffnen. Auch eine auf einem kleinen Bildschirm verkleinerte Mindestgröße blieb bestehen.
- **Korrektur.** `form_dialog.place_again` stellt den Dialog bei jedem Öffnen wie beim ersten Mal über das Hauptfenster. Eine selbst gewählte Größe bleibt. Eine selbst gewählte Lage bleibt ebenfalls, solange das Hauptfenster an seinem Platz ist; danach wandert sie mit und bleibt auf dessen Bildschirm. Ein minimiertes Hauptfenster wird vor dem Öffnen angezeigt.
- **Geltungsbereich.** Nur die Einstellungen verwenden ihr Fenster wieder. Alle anderen Dialoge entstehen neu und sind nicht betroffen, ihre Platzierung ist unverändert. Einordnung D (Glide-Host). Als gemeinsamer Baustein käme die Regel erst infrage, wenn ein zweites Programm sein Fenster wiederverwendet.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** Fünf neue Fälle in `test_settings_glide.py`; auf dem Stand von 1.4.1 scheitern Lage, mitgeführte Wahl und minimiertes Hauptfenster.
- **Nativer Gegentest (25.12.2026, Commit `a087d798`).** Windows mit zwei Monitoren und macOS: behoben. Der Mac zeigte einen Rest: Schob der Bildschirmrand einen selbst verschobenen Dialog zurück, merkte er sich diese Lage und stand danach bis 134 px zu hoch. Seit V1.141.23 bleibt die eigentliche Wahl gemerkt; ein eigener Fall in `test_settings_glide.py` ist ohne die Korrektur rot.
- **Zweiter Mac-Lauf (25.12.2026, Commit `8bd9a640`).** Die Lage kommt nach dem Bildschirmrand wieder. Rest: Eine danach neu gewählte Lage oder Größe ging verloren, weil die gemerkte frühere Wahl stehen blieb, auch ohne Bildschirmrand. Seit V1.141.25 ersetzt die neue Wahl sie; zwei weitere Fälle in `test_settings_glide.py` sind ohne die Korrektur rot.
- **Kleiner gewählte Größe (System V1.141.26).** Die Linux-Vollprüfung mit Tk 9.1 (Lauf 51808695245) war in drei Fällen von `test_settings_glide.py` rot. Ursache im Produkt: `form_dialog.place` hob eine selbst gewählte Größe auf den Platzbedarf des Inhalts an, sobald das Hauptfenster verschoben war (500 auf 510 px). Die gewählte Größe gilt jetzt, begrenzt nur durch Mindestgröße und Bildschirm. Der dritte Fall verglich die Mindestbreite vor der ersten Anzeige mit der danach; er misst sie jetzt beide Male nach einer Anzeige. Mit großer Schrift unter Tk 8.6 nachgestellt: alle drei Fälle vorher rot, jetzt grün; ein neuer Fall ist ohne die Korrektur rot. Nachweis unter Tk 9.1 folgt mit der nächsten Vollprüfung.

## HQA-024 – Hauptfenster auf kleinen Bildschirmen

**P2 · Hauptfenster · neues Fenster in System V1.141.22, gemerkte Größe und Kompaktmodus in V1.141.23 behoben und unter Windows bestätigt; tiefe Fensterlage in V1.141.24 und seitlicher Überstand in V1.141.25 behoben, nativer Gegentest dazu offen.**

- **Befund (24.12.2026, bei HQA-021 notiert).** Bei Full HD und 150 % sieht Glide unter Windows 1280 × 720. Mit Taskleiste, Titel und Menü bleiben rund 620 px Höhe, vorgeschrieben waren 700. Die Fußzeile lag unter der Taskleiste und das Fenster ließ sich nicht verkleinern. Der erste Start öffnete zudem mit 860 px Höhe.
- **Messung (25.12.2026, Linux/Tk 8.6, künstliche Daten).** 15 Ansichten bei 14 Größen von 640 bis 1280 px Breite und 460 bis 700 px Höhe, in mittlerer und großer Schrift, mit breiter, schmaler und ausgeblendeter Seitenleiste und offenem Inspektor.

| Bestandteil | Bedienbar bis | Was darunter geschieht |
|---|---|---|
| Kopfkachel, Suchzeile, Ansichtsumschalter | 640 px Breite | nicht gemessen |
| Auswahlaktionen in „Verspätet“ bei schmaler Seitenleiste | 740 px Breite | „Heute einplanen“ ist bei 700 px um 2 px zu schmal |
| Liste, Tabelle, Heute, Pinnwand, Zeichnung, Papierkorb, Startseite | 460 px Höhe | nicht gemessen; die Liste zeigt dort noch 5 Zeilen, die Seitenleiste 4 |
| Vorlagen sowie Listen und Ordner | 580 px Höhe | die untere der beiden Aktionsreihen ragt über den Rand |
| Inspektor neben Liste und Tabelle | 460 px Höhe | scrollt |

- **Entscheidung.** Keine pauschale Absenkung. 860 × 700 gilt überall, wo es auf den Bildschirm passt. Sonst begrenzt die nutzbare Fläche die Mindestgröße, höchstens bis 740 × 460. `main_window.py` setzt sie beim Start, nach dem Verlassen des Kompaktmodus und nach dem Verschieben auf einen anderen Bildschirm. Der erste Start passt sich ebenfalls an.
- **Windows-Gegentest (25.12.2026, Commit `a087d798`).** Ein neues Fenster passt. Eine gemerkte Größe von 1280 × 860 ragte auf 1280 × 720 um 270 px und auf 960 × 540 um 450 px unter die Taskleiste, der Kompaktmodus auf 960 × 540 um 100 px.
- **Korrektur (V1.141.23).** `main_window.fitted` begrenzt eine gemerkte Größe auf den Bildschirm, auf dem sie liegt. Eine Lage, deren Größe passt, bleibt unverändert, ebenso ein über zwei Bildschirme gezogenes Fenster. Der Kompaktmodus gibt auf kleinen Bildschirmen bis 460 px Höhe nach.
- **Zweiter Windows-Gegentest (25.12.2026, Commit `8bd9a640`, simulierte Bildschirme).** Gemerkte Größe, Kompaktmodus und Rückkehr auf den großen Bildschirm behoben. Rest: Ein Fenster mit passender Größe in tiefer Lage (1000 × 621 bei y = 400) ragte auf 1280 × 720 um 381 px unter die Taskleiste.
- **Korrektur (V1.141.24).** Ragt ein passendes Fenster unten hinaus, rückt es nach oben. Jede andere Lage bleibt.
- **Rest für M3.4.4.** Die zwei Aktionsreihen der Übersichten bei weniger als 580 px Höhe (Full HD mit 200 %) und die Breite der Auswahlaktionen.
- **Rest umgesetzt (V1.141.33).** Ursache der verschwundenen Fußaktionen: Der Inhalt war vor der Aktionsleiste angeordnet und nahm ihr bei wenig Höhe den Platz, bei 860 × 460 ganz. Die Leiste wird jetzt vor dem Inhalt angeordnet, bei niedrigem Fenster stehen die hinteren Aktionen unter „Mehr“, die bestätigende bleibt sichtbar. „Heute einplanen“ und „Fristen neu setzen“ rücken bei wenig Breite unter den Hinweis. `test_hauptansichten143.py` (T420), Linux/Tk 8.6. Windows und Mac offen.
- **Rot–Grün.** `test_hauptfenster142.py` (T418) mit vier Fällen für V1.141.22 und drei für V1.141.23 und einem für V1.141.24, ohne die jeweilige Korrektur rot; dazu Unit-Tests in `test_compact_mode.py`.
- **Einordnung.** D (Glide-Host): Die Grenzen beschreiben Glides Ansichten.
- **Zweiter Mac-Lauf (25.12.2026, Commit `8bd9a640`).** Höhe ohne Befund. Ein bildschirmbreites Fenster behielt auf 1280 × 720 seine Lage bei x = 100 und ragte 100 px nach rechts hinaus. Seit V1.141.25 rückt ein ohnehin angepasstes Fenster auch waagerecht auf den Bildschirm; eine selbst gewählte Lage, die sonst passt, bleibt. Eigener Fall in `test_hauptfenster142.py`.
- **Dritter Mac-Lauf (25.12.2026, Commit `da2f7a05`).** 1000 × 700 bei 500, 400 steht auf 1280 × 800 vollständig auf dem Bildschirm. Rest: Eine Lage links außerhalb (x = −300) blieb. Sie rückt jetzt ebenso herein, außer dort steht ein weiterer Bildschirm; am Mac mit `4771ef5b` bestätigt.
- **Grenze.** Seitlich rückt nur ein Fenster nach, das auch in der Höhe angepasst wird. Passt es in der Höhe, gilt die Lage als eigene Wahl und ein sichtbarer Streifen genügt. Am Mac kennt Glide beim Wiederherstellen nur den Hauptbildschirm; ein echter zweiter Bildschirm links ist im Sichttermin zu prüfen.

## HQA-025 – Dialoge und das Dock am Mac

**P3 · alle Dialoge unter macOS · umgesetzt in System V1.141.22, mit eingeblendetem Dock nicht nativ geprüft.**

- **Befund (24.12.2026, aus dem Code abgeleitet).** Tk nennt unter macOS nur die Bildschirmgröße. Ein Dock am unteren Rand konnte einen tief liegenden Dialog teilweise verdecken.
- **Korrektur.** `form_dialog.usable_area` liest die sichtbare Fläche aus der größten Fenstergröße, die Tk Aqua ohne eigene Vorgabe meldet. Bei mehreren Bildschirmen oder unplausiblen Werten gilt die bisherige Rechnung. Grundlage ist der Quelltext von Tk 9.0.4.
- **Nachweis.** Unit-Tests in `test_dialog_messung.py`. Messung am Mac (25.12.2026, Tk 9.1.0, macOS 27.3.1): Tk meldet 1710 × 1042; das ist die vom System genannte sichtbare Fläche abzüglich 32 px Titelleiste. Das Dock war dort automatisch ausgeblendet und belegte keinen Platz. Ein fest eingeblendetes Dock ist noch nicht gemessen.

## HQA-026 – Gekürzter Knopf „Standard wiederherstellen“

**P3 · Startseite einrichten · behoben in System V1.141.22.**

- **Befund (24.12.2026).** Der Knopf zeigt „Standard wiederherste…“, der volle Text steht nur im Hinweis.
- **Korrektur.** Kurzform „Auf Standard setzen“ im Wörterbuch der Knopftexte, wie für andere Beschriftungen über 24 Zeichen (D61, D63).

## M3.4.2 – Verwaltungs-, Austausch- und Informationsdialoge

- **Messung (24.12.2026, Linux/Tk 8.6, künstliche Daten).** 26 Dialoge bei 100, 150 und 200 %. Vor der Änderung bei 100 % Befunde in 12 Dialogen, bei 150 % 14 Befunde.
- **Korrektur.** Aktionsleisten sind vor dem Inhalt verankert; Druck, Kalenderexport, KI-Import, App-Sicherung sowie „Daten und Sicherheit“ scrollen ihren Inhalt. Listen behalten eine Mindesthöhe. Funktion und Reihenfolge der Bedienelemente sind unverändert.
- **Nachmessung (25.12.2026, Stand 1.4.1, Linux/Tk 8.6).** 26 Dialoge bei 100, 125, 150 und 200 %, DE und EN, mittlere und sehr große Schrift, 1280 × 800 mit Taskleiste, 1280 × 720 und 960 × 540. Die Überdeckung durch die Taskleiste tritt seit HQA-021 nicht mehr auf. Bestätigt ist der Optionstext im CSV-Import (12 px bei 200 %). Neu: seine Kopfzeile (bis 26 px bei 150 %, EN) und die Zeitzonenangabe der Belegzeiten (21 px bei 200 %, EN).
- **Korrektur (System V1.141.22).** Die drei Texte brechen um beziehungsweise bestimmen die Mindestbreite mit. `test_dialoge_m342.py` meldet jetzt auch gekürzten Text und misst zusätzlich 150 % EN und 200 % DE; auf dem Stand von 1.4.1 ist er rot. Einordnung D.
- **Windows-Messung (25.12.2026, Stand 1.4.1, simulierte Bildschirme).** Die Taskleiste verdeckt keinen der 26 Dialoge. Neu auf 960 × 540 mit großer Schrift: In „Sicherungen vergleichen“ blieb vom Ergebnisfeld nichts übrig, in „Daten und Sicherheit“ war die Einleitung bis 53 px gekürzt. Unter Linux reproduziert (26 px Resthöhe; Einleitung 61 px, Kennzahl 12 px).
- **Korrektur (System V1.141.22).** „Sicherungen vergleichen“ nutzt das Gerüst aus `form_dialog.build`: Der Inhalt scrollt, das Ergebnisfeld behält sechs Zeilen, die Aktionen bleiben stehen. In „Daten und Sicherheit“ folgt die Einleitung der Breite, und die drei Karten stehen untereinander, sobald eine Kennzahl nicht mehr in ihre Spalte passt (`columns_that_fit`). In natürlicher Größe bleiben beide unverändert. `dialog_messung.py` meldet jetzt Felder unter zwei Zeilen; `test_dialoge_m342.py` misst zusätzlich 960 × 540 mit sehr großer Schrift und ist auf dem Stand von 1.4.1 rot. Einordnung D.
- **Mac-Messung (25.12.2026, Stand 1.4.1, macOS 27.3.1, Tk 9.1.0).** Alle Bedienelemente erreichbar, Bildlauf und viermaliges Öffnen fehlerfrei. Bestätigt sind der CSV-Import bei sehr großer Schrift und HQA-023. Neu: Ein Titel mit 247 Zeichen dehnte Auswahl- und Hinweisdialog auf 1504 px. Beide brechen den Titel jetzt um (Einordnung D); die Messung führt sie mit langem Titel als eigene Fälle. Skalierung ist auf dem Mac nicht simulierbar, dort zählt `--schrift sehr_gross`.
- **Nativer Gegentest (25.12.2026, Commit `a087d798`).** Lange Titel, Sicherungsvergleich und Datensicherheit sind auf beiden Systemen in Ordnung. Übrig: Tabellenzeilen mit 38 px bei 45 px hoher Schrift (200 %), 2 px Umbruch in „Handbuch“ und „Daten und Sicherheit“, unter Windows auf 960 × 540 mit sehr großer Schrift eine 28 px hohe Tabelle in „Benachrichtigungen“ und 40 px in „Punkte wählen“, am Mac das Ende der Option „An die geöffnete Liste anhängen“ im CSV-Import.
- **Korrektur (System V1.141.23).** Die Zeilenhöhe der Dialogtabellen folgt der Schrift. Der Umbruch lässt 8 px Rand statt 4, weil eine Beschriftung unter Windows 6 px für Rahmen und Innenabstand braucht. Beide Listendialoge nutzen `form_dialog.build`. Die Option bricht um; `dialog_messung.py` misst jetzt auch gezeichnete Kontrollkästchen, die Tk nur als Zeichenfläche kennt. Einordnung D.
- **Zweiter Windows-Lauf (25.12.2026, Commit `8bd9a640`, simulierte Bildschirme).** „Benachrichtigungen“ und „Punkte wählen“ behoben. `test_dialoge_m342.py`: 8 von 14 Messläufen grün. Übrig: In „Zeichenfarbe“ auf 960 × 540 waren „Abbrechen“ und „Übernehmen“ auf 18 px gestaucht, bei sehr großer Schrift fehlten sie. Im Pixelsymbol fehlten Kreis und Auswahl. In der Projekttabelle und in „Daten und Sicherheit“ fehlten Beschriftungen 2 px. Nur bei simulierten 200 %: Titel des Langtexts 10 px, Tabelle der Filterverwaltung 30 px hoch.
- **Korrektur (System V1.141.24).** Alle sechs Zeichendialoge nutzen `form_dialog.build`: Der Inhalt scrollt, die Aktionen bleiben stehen. Reicht die Höhe nicht, stehen die Werkzeuge des Pixeleditors in zwei Spalten. Die Bento-Tabelle verteilt ihre Breite selbst. Umbruch und Mindesthöhe der übrigen Stellen sind angepasst. In „Zeichenfarbe“ lag außerdem das Farbfeld der aktuellen Farbe unsichtbar unter seiner Zeile; es ist wieder zu sehen. `dialog_messung.py` meldet jetzt gestauchte Schaltflächen, die Ausnahme für das Auswahl-Werkzeug entfällt.
- **Dritter Lauf auf beiden Systemen (25.12.2026).** Windows (`4d463157`, zwei echte Monitore bei 100 %, kleine Bildschirme und Skalierung simuliert): `test_dialoge_m342.py` 14 von 14 Messläufen. Mac (`da2f7a05`): alle 12 Messläufe, dazu alle Dialoge und Masken bei großer und sehr großer Schrift in beiden Sprachen. „Alle Aktionen vollständig sichtbar“ ist damit auf beiden Systemen maschinell belegt, unter Windows mit simulierter Skalierung.
- **Öffnungshöhe (System V1.141.26).** Die Windows-Vollprüfung meldete „Tag entlasten“ mit 707 statt höchstens 700 px. `open_height` zählt jetzt Aktionsleiste und Ränder mit.
- **Bewusst offen.** Im Pixelsymbol endet die Statuszeile am Rand (Windows: 43 px bei mittlerer, 245 px bei sehr großer Schrift). Ein Umbruch änderte beim Zeichnen ständig die Höhe der Fläche.
- **Offen.** Echte Skalierung über 100 %, sichtbarer Fokus und persönliche Abnahme auf beiden Systemen.

## HQA-027 – Einfrieren am Mac beim Öffnen einer Maske

**P1 · Formulardialoge · nur im Entwicklungsstand (`8bd9a640`, `4d463157`) · behoben in System V1.141.25, am Mac bestätigt.**

- **Befund (25.12.2026, macOS 27.3.1, Tk 9.1.0).** Bei Schriftgröße „Sehr groß“ friert Glide beim Öffnen eines Langtext-Punkts ein. Die Projektübersicht hängt bei simulierten 175 und 200 %. Die veröffentlichte Fassung 1.4.1 und `a087d798` öffnen die Punktmaske normal.
- **Ursache.** Zwei Rückkopplungen in `form_dialog.build`. Beim Ein- und Ausblenden der Bildlaufleiste war der Inhalt kurz 10 px breiter oder schmaler, der Text brach anders um und die neue Höhe schaltete die Leiste wieder um. In der Projektübersicht bestimmte vor dem Anzeigen die Spaltenzahl die Breite und die Breite die Spaltenzahl. Unter Linux treten dieselben Breiten auf (502, 512 und 522 px sowie 756, 1544 und 2316 px), die Folge endet dort aber.
- **Korrektur.** Die Bildlaufleiste liegt über dem rechten Rand und ändert keine Breite. Formbare Inhalte erhalten ihre Öffnungsbreite beim Aufbau. Aussehen und Dialoggrößen sind unverändert. Einordnung D.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** Zwei Fälle in `test_hauptfenster142.py` prüfen die Breiten und sind ohne die Korrektur rot.
- **Nativer Gegentest (25.12.2026, Commit `da2f7a05`, macOS).** Beide Hänger sind weg. Langtext-Punkt bei „Sehr groß“ auf echtem Bildschirm: zwei Läufe, 992 × 966, ruhig bis 560 × 440. Projektübersicht bei simulierten 100, 125, 150, 175, 200 und 250 %: 900 × 978 bei 175 und 200 %, ruhig bis 820 × 620.

## HQA-028 – Fehlermeldung nicht am Feld

**P2 · Inspektor, Schnellerfassung und Dialoge · beobachtet in der persönlichen macOS-Abnahme von 1.4.2 (`6c1e16a5`) · behoben in System V1.141.28, erneute persönliche Abnahme offen.**

- **Befund (25.12.2026).** Der Inhaber bestätigte im Inspektor eine ungültige Fälligkeit und fragte: „Warum ist die Fehlermeldung ganz da unten? Kann die nicht bei dem Feld selbst erscheinen?“ Beim Auswählen eines anderen Punkts blieb rechts zudem der alte stehen, ohne dass der Grund im Bild war.
- **Ursache.** Jede Maske hatte eine eigene Meldungszeile am Ende oder in der Aktionsleiste. Nur der Fokus zeigte das Feld.
- **Korrektur.** `FieldErrors` in `form_dialog.py` zeigt den Fehler direkt unter dem Feld, setzt den Fokus und bringt Feld und Meldung zusammen ins Bild. Umgestellt sind Inspektor, Schnellerfassung, Punktmaske, Texteingaben, Label, Anhangsname, Fälligkeit, Planung, Erinnerung, Liste und Ordner, Seitendetails, Notizbuchfilter, gespeicherte Filter und Sammeländerung. Scheitert der Wechsel zu einem anderen Punkt an einer ungültigen Eingabe, ergänzt die Meldung: „Erst korrigieren oder verwerfen, dann wechselt Glide zum anderen Punkt.“
- **Bewusst unverändert.** Meldungen ohne Feldbezug (Schreibschutz, Speicherfehler, Ablage von Anhängen), die laufende Bilanz in „Tag entlasten“ und das Umbenennen direkt in der Liste. Einordnung D.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_feldfehler.py` prüft jede Maske bei 1280 × 720 und 960 × 540, dort mit größter Schrift auf Deutsch und Englisch: Meldung unter dem Feld, Fokus, Sichtbarkeit, keine doppelte Meldung, ruhende Anordnung.
- **Nachtrag V1.141.29 (macOS-Gegentest auf `1a3cf309`).** „Anhang umbenennen“ bei 960 × 540 und größter Schrift: Die Meldung endete 3 px (Deutsch) und 6 px (Englisch) unter dem Rand. Tk rundet jede Bildlaufposition auf 16 px; am Ende des Inhalts rundete es je nach Höhe um bis zu 7 px nach oben. `scroll_target` rundet das Ende jetzt selbst auf. Betroffen war jeder Dialog mit Bildlauf. `test_feldfehler.py` und `test_interaction_policy.py` prüfen 32 Inhaltshöhen, vorher rot. Dieselbe Rundung schnitt in langen Auswahlfeldern die mit den Pfeiltasten gewählte Zeile um bis zu 14 px ab; auch sie nutzt jetzt `scroll_target`.
- **Nachtrag V1.141.29 (Windows-Gegentest auf `1a3cf309`).** Beim blockierten Wechsel zu einem anderen Punkt fehlte unter Windows der Grund. Das Feld verlor den Fokus dort erst nach der Meldung, und die Prüfung beim Verlassen ersetzte den Text durch den Fehler allein. `FieldErrors` hält Fehler und Grund getrennt; dieselbe Meldung ohne Grund ersetzt sie nicht mehr. `test_feldfehler.py` stellt die Reihenfolge nach, vorher rot.
- **Nachtrag V1.141.31 (Windows-Gegentest auf `407a69f6`).** In Auswahlfeldern mit mehr als sieben Einträgen lag der geltende Eintrag beim Aufklappen oft über dem sichtbaren Bereich, etwa „keine Wiederholung“ bei −59 bis −22 px. Glide rollte zu ihm, bevor die Fläche ihre Höhe hatte. Den Fehler gab es schon vorher (−29 bis 8 px), die Rundung aus V1.141.29 vergrößerte ihn. Der Bildlauf folgt jetzt nach dem Anzeigen. `test_feldfehler.py` klappt ein Feld mit jedem der 23 Werte auf, vorher rot mit demselben Messwert.

## HQA-029 – Mehrzeiliger Punkt nur teilweise ausgewählt

**P3 · Aufgabenliste · beobachtet in der persönlichen macOS-Abnahme von 1.4.2 (`6c1e16a5`), unverändert seit 1.4.1 · behoben in System V1.141.28, erneute persönliche Abnahme offen.**

- **Befund (25.12.2026).** „Langtext ist nur mit der zweiten Zeile, farblich hinterlegt.“ Beim Überfahren färbt Glide alle Zeilen, beim Auswählen nur die angeklickte.
- **Ursache.** Jede Textzeile ist eine eigene Tabellenzeile. Ein Klick auf eine Folgezeile wählte diese statt des Punkts; Aktionen auf die Auswahl fanden dann keinen Punkt.
- **Korrektur.** Ein Klick auf eine Folgezeile wählt den Punkt. `task_selection.mark_lines` färbt die übrigen Zeilen in der Auswahlfarbe. Folgezeilen tragen keine Checkbox und haken nicht ab. Einordnung D.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** Fall „Auswahl“ in `test_feldfehler.py`, auf 1.4.2 vor der Korrektur rot; `test_task_selection.py` prüft die Färbung ohne Tk.
- **Nachtrag V1.141.29 (macOS-Gegentest auf `1a3cf309`).** Alle Zeilen waren eingefärbt, die erste behielt im hellen Design aber ihre dunkle Schrift (Kontrast 3,2 statt 4,9). Bei Tk gewinnt der zuerst angelegte Farbtag, die Auswahlfarbe stand zuletzt. Sie steht jetzt vor allen Textfarben. Unter Windows überdeckte aus demselben Grund die Hoverfarbe die weiteren Zeilen, solange die Maus auf dem Punkt stand. `test_feldfehler.py` liest die gezeichnete Farbe vom Bildschirm, vorher rot.
- **Nachtrag V1.141.30 (macOS-Gegentest auf `407a69f6`).** Schrift und Flächen aller Zeilen sind am Mac bestätigt. Die schmale Griffspalte links blieb neben den Folgezeilen weiß, weil ihr Farbband nur so hoch wie die erste Zeile war. Es reicht jetzt über alle sichtbaren Zeilen (`task_selection.lines_height`). `test_feldfehler.py` misst die Höhe, vorher rot.
- **Nachtrag V1.141.32 (Windows-Gegentest auf `bb57b79e`).** Nach dem Speichern mindestens einer geänderten Einstellung stand der Griffknopf weiß in der ausgewählten Zeile, auch schon in 1.4.1. Glide verglich mit einer gemerkten Farbe, die das Neusetzen des Designs am Knopf bereits überschrieben hatte. Verglichen wird jetzt die tatsächliche Farbe des Knopfs. `test_feldfehler.py` prüft den Ablauf, vorher rot. Unter Windows auf `6d42d3b9` über den echten Einstellungsdialog bestätigt, Gegenprobe auf `e3d3ed02` rot.

## HQA-030 – Schwarze Felder im schreibgeschützten Bestand

**P3 · Inspektor · beobachtet am Mac bei dunklem macOS und hellem Glide-Design, unverändert seit 1.4.1 · behoben in System V1.141.28, nativ noch zu prüfen.**

- **Befund (25.12.2026).** Öffnet Glide einen Bestand nur lesend, haben die Eingabefelder rechts einen schwarzen Grund und sind kaum lesbar.
- **Ursache.** Gesperrte Eingabefelder hatten keine eigene Farbe und übernahmen die des Betriebssystems.
- **Korrektur.** `form_dialog.selection_colors` gibt gesperrten Eingabefeldern den Grund des normalen Zustands und gedämpften Text aus dem Design. Einordnung D.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** Fall „Schreibschutz“ in `test_feldfehler.py` in beiden Designs; vorher galt der Grund der Plattform.
- **Nachtrag V1.141.29 (macOS-Gegentest auf `1a3cf309`).** Die Eingabefelder sind bestätigt, gesperrte Auswahlfelder wirkten leer: weiße Schrift auf weißem Grund. Auswahlfelder sind Beschriftungen und hatten keine eigene Farbe für den gesperrten Zustand; dasselbe galt für die Labelauswahl. `selection_colors` gibt jetzt allen Beschriftungen die gedämpfte Schriftfarbe des Designs. Der Fall „Schreibschutz“ prüft beides, vorher rot. Der neue Fall „Plattformfarben“ setzt für alles, was Glide der Plattform überlässt, eine Signalfarbe und sucht sie in allen Feldern: Er fand die Auswahl in mehrzeiligen Feldern ohne Fokus und den Rahmen des Minutenfelds der Benachrichtigung. Beide folgen jetzt dem Design. Menüs zeichnet die Plattform selbst.

## HQA-031 – Aus einer Zeichnung nicht zur Liste

**P2 · Seitenleiste · beobachtet in der persönlichen macOS-Abnahme von 1.4.2 (`6c1e16a5`), auch in 1.4.1 · behoben in System V1.141.28, erneute persönliche Abnahme offen.**

- **Befund (25.12.2026).** Ist eine Zeichnung geöffnet, bewirkt ein Klick auf eine Liste in der Seitenleiste nichts. Beide Zeilen bleiben markiert. Daten gehen nicht verloren.
- **Ursache.** Der Bereich „Listen“ nahm die Markierung in „Seiten“ und „Notizen“ zurück, nicht in „Zeichnungen“. Für Glide galt weiter die Zeichnung. Betroffen waren auch Galerien und Ordner sowie der Rückweg.
- **Korrektur.** Alle Bereiche nutzen `sidebar_host.release_other_sections`; markiert ist immer nur einer. Einordnung D.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_sidebar_teil04.py` klickt jedes Paar aus elf Zielen in fünf Bereichen in beide Richtungen; vorher sieben von 110 Wechseln rot.

## HQA-032 – Liste nutzt nach dem Rückweg nur einen Teil der Fläche

**P2 · Hauptfenster · beobachtet in der persönlichen macOS-Abnahme von 1.4.2 (`1a3cf309`), auch in 1.4.1 · behoben in System V1.141.29, erneute persönliche Abnahme offen.**

- **Befund (25.12.2026).** „Ich weiß nicht was gerade innerhalb der Listen los ist, aber irgendwie wird gerade nur 60% der Breite genutzt.“ Betroffen sind alle Listenarten, auch Zeichnungen, bis zum Neustart.
- **Ursache.** Inspektor und Nebenansicht halten rechts neben dem Inhalt Platz frei. Wechselte man mit offenen Details zur Startseite, in eine Übersicht oder zur Pinnwand, merkte sich Glide die Liste samt diesem Platz und stellte sie so wieder her: 366 px blieben leer, beim nächsten Mal 732 px. Der Windows-Gegentest maß bei 1920 px Fensterbreite 1558, 1192 und 826 px. Beim Rückweg mit offener Nebenansicht kehrte zusätzlich die Startseite unter der Liste zurück und nahm ihr die halbe Höhe.
- **Korrektur.** Glide gibt den Platz vor jedem Merken und vor jedem Zurückholen frei. Einordnung D.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_sidebar_teil04.py` geht mit Details, mitlaufenden Details und Nebenansicht zu sieben Zielen und zurück, im schmalen Fenster zu drei; vorher rot.
- **Gegentest.** macOS auf `407a69f6`: 52 zufällige Runden bei 900 bis 1536 px Fensterbreite ohne Befund; dasselbe Skript findet im alten Stand elf Fehler in 15 Runden. Windows auf `407a69f6`: 540 Rückwege in vier Fenstergrößen, Breite unverändert, Höhe nur bei 900 × 800 einmalig um 6 px anders und ohne Wachstum.

## HQA-033 – Designwechsel bricht im Glasdesign ab

**P1 · Design · gefunden von `test_startseite3332.py`, nur im Entwicklungsstand V1.141.29 · behoben in System V1.141.30.**

- **Befund (26.12.2026).** Der Wechsel von einem Glasdesign zu einem anderen Design konnte mit einem Fehler abbrechen; das Fenster blieb halb umgefärbt.
- **Ursache.** Der Verlaufshintergrund liegt in kleinen Bildstücken. Brauchte ein Rahmen weniger Stücke als zuvor, blieben die übrigen ausgeblendet als Reserve, ihr Bild war aber schon freigegeben. Tk lehnt an einem solchen Element jede Änderung ab. Seit V1.141.29 setzt `selection_colors` beim Designwechsel eine Farbe an allen Beschriftungen und traf darauf.
- **Korrektur.** Überzählige Bildstücke werden entfernt statt ausgeblendet. Zusätzlich bricht ein einzelnes Element ohne gültiges Bild den Wechsel nicht mehr ab. Einordnung D.
- **Rot–Grün (Linux/Tk 8.6, künstliche Daten).** `test_startseite3332.py` prüft vor jedem Designwechsel, dass kein Element auf ein freigegebenes Bild verweist; vorher rot.
