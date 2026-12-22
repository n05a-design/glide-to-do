# Glide 1.4.0 – HQA-Verbesserungsregister

## HQA-001 – Showcase-Hinweisdialog

**P1 · Start und Wiederherstellung · integriert mit PR #274 auf Main `adc7b316`.** Ein untergeordneter Erfolgshinweis blockierte den stillen Erstimport. Behebung und technischer Rot-Grün-Nachweis stehen im [CHANGELOG](../01_Repository/Glide/CHANGELOG.md#hqa-001-showcase-hinweisdialog-21122026). Beim persönlichen deutschen Showcase-Erststart auf `adc7b316` erschien kein zusätzlicher Dialog.

## HQA-002 – Vorlagenauswahl im Dateimenü

**P2 · Vorlagen und Hauptmenü · Korrekturcommit `304c5847` auf `codex/glide-hqa-002-vorlagenmenue`.**

- **Ist und Reproduktion.** In Glide 1.4.0 auf Main `adc7b316` unter macOS **Datei → Neu anlegen** öffnen. „Aus Vorlage“ fehlt. Der Einstieg in der Bibliothek funktioniert einschließlich Formular, gefüllter Vorschau und Abbruch.
- **Soll und Auswirkung.** **Datei → Neu anlegen → Aus Vorlage** öffnet dieselbe Vorlagenauswahl wie die Bibliothek. Der Einstieg soll beim Anlegen eines neuen Objekts direkt auffindbar sein.
- **Ursache und Korrektur.** Der gemeinsame Menübaum führte `ListApp.choose_creation_template` in diesem Untermenü nicht auf. Der neue Eintrag bindet denselben Rückruf und dieselbe DE/EN-Beschriftung. Der Aktionskatalog ordnet den Eintrag unter „Neu anlegen“ ein. Die Python-Lieferfassung übernimmt beide Quelländerungen bytegleich.
- **Rot–Grün.** Eine fensterlose Probe ruft den produktiven Menübaum auf. Auf der Basis fehlt der Eintrag. Auf dem Korrekturschnitt sind der Menüpfad und die Einmaligkeit in DE/EN sowie der vorhandene Rückruf, der Abbruch ohne Neuanlage und die Zuordnung im Aktionskatalog geprüft. `test_bedienung33316.py` sichert zusätzlich die Kennung, Beschriftung und den Pfad im Tk-Aktionsmenü ab.
- **Qualifizierung.** Fachtests für Aktionsmenü und Suche (38), Systemregister (15), WA-50/T322 (10), Shell-Konformität, Dokumentationsprüfung und strenge Lieferparität sind lokal bestanden. Native Menüprobe auf dem Entwicklungsbranch, vollständige lokale Grundstufe und Remote-Qualifizierung stehen aus.

## HQA-003 – Einstellungsdialog blockiert die Bedienung

**P1 · Einstellungen und modale Fenster · in persönlicher macOS-Abnahme am 22.12.2026 beobachtet.** Glide 1.4.0, System V1.141.3, Main `adc7b316`, CPython 3.14.11 und Tk 9.1 Aqua, deutscher Stadtlicht-Showcase.

- **Ist und beobachteter Ablauf.** Nach vorherigen Einstellungen- und Seitenleistenproben öffnete ⌘ + Komma aus „Phasen und Meilensteine“ das Fenster „Einstellungen“ auf „Allgemein“. Der Dialog nahm laut Inhaber keine Eingaben an und ließ sich nicht schließen. Auch nach App-Wechsel mit ⌘ + Tab reagierte „Abbrechen“ nicht. Der Befund wurde in derselben laufenden Sitzung beobachtet. Eine Wiederholung aus einem frischen Start ist offen.
- **Soll und Auswirkung.** Die Einstellungen nehmen Maus- und Tastatureingaben an. Bei leerer Suche schließen Esc, „Abbrechen“ und das Fensterkreuz den Dialog. Danach ist die vorherige Ansicht wieder bedienbar und erhält den Fokus zurück. Im beobachteten Zustand konnte die Abnahme erst nach einem Neustart weitergehen.
- **Technische Eingrenzung.** Die lokale Prozessprobe zeigte die Tcl/Tk-Ereignisschleife mit Timerereignissen. Die Ursache ist offen. Zu prüfen sind `settings_dialog.open_settings_dialog`, das Wiederöffnen einer Dialoginstanz und Fokus/Eingabebindung in `glide_shell.modal_session`. Die Prozessprobe und das Bildschirmfoto bleiben lokal.
- **Wiederanlauf.** Vor dem Beenden wurden 48 Dateien des synthetischen Showcase-Bestands kopiert und anhand von SHA-256 verifiziert. Der alte Prozess endete nach SIGTERM mit Status 139. Der offizielle DE-Starter öffnete denselben Arbeitsordner erneut. Die Aufgabendatei war bytegleich zur Sicherung und der neue Prozess hielt die Datensperre. Der Status 139 wird bei der Reproduktion getrennt vom ursprünglichen Dialogproblem geprüft.
- **Korrektur, Rot–Grün und Commit.** Offen. Zuerst ⌘ + Komma und den Seitenleisten-Einstieg nach einem frischen Start und nach regulärem Schließen vergleichen. Danach den bestätigten Pfad für Eingabe, Abbruch, Schließen und Fokusrückgabe gezielt absichern.
