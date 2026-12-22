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
