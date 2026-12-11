# GLIDE – Teil 06/13: Prompt-Management, KI-Projektkontexte, Dokumente und Anhänge

**Vorgänger:** Teil 05: Datenintegrität, Wiederherstellung und gemeinsame Migrationsgrundlage

**Nachfolger:** Teil 07: Bento-System, Startseite, Heute und Projekt-Dashboard. Der Nutzer übergibt ihn separat; jetzt nicht ausführen.

## Verbindliche Serienregeln (gelten in jedem Teil)
- Repository: https://github.com/n05a-design/glide-to-do. Arbeite am tatsächlich aktuellen, vom Nutzer vorgesehenen **bestehenden lokalen Entwicklungsbranch**. Der historische Claude-Branch ist ein Prüfbezug, nicht blind der aktuelle Stand. Vor Beginn `git status`, Branch, HEAD und vorhandene fremde Änderungen prüfen; falls auf main oder unklare Arbeitsbasis, nicht dort schreiben, Konflikt melden. Keine fremden Worktrees verändern.
- **Dies ist nur ein Teil-Prompt einer zusammenhängenden Serie.** Der Nutzer übergibt die Teile einzeln. Bearbeite ausschließlich diesen Teil und zwingend notwendige, begrenzte Abhängigkeiten; nicht ungefragt den nächsten Teil vorziehen. Der nächste Teil kommt nach Abschluss/Übergabe durch den Nutzer. Keine Wiederholung bereits verifiziert erledigter Arbeit.
- **Bis zum Abschluss aller Teile einschließlich finaler Prüfung: keinen neuen Branch, keinen PR, keinen Push, keinen Merge, keinen Tag, keinen Release.** Lokale Änderungen sicher auf dem bestehenden Arbeitsstand erhalten. Lokale Checkpoint-Commits auf diesem bestehenden Branch nur wenn vom Nutzer/Arbeitsvertrag erlaubt und ohne fremde Änderungen; sonst Arbeitsbaum und geänderte Dateien dokumentieren. Kein Reset, Clean, Stash, Force-Push, automatischer Rebase oder irreversible Git-Aktion. Teil 13 enthält das einzige abschließende Branch-/PR-Tor. Keine Zwischenlieferung als Veröffentlichung ausgeben.
- Lies die maßgeblichen aktuellen Repository-Anweisungen und kanonischen Plan/Entscheidungen; verwende vorhandene IDs, APIs, Komponenten und Tests. Gleiche die Anforderungsmatrix und den Serienstatus aus Teil 01 ab. Bei Abweichung von diesem Auftrag: Quelle, Wirkung und Lösung dokumentieren. Keine Nutzerentscheidung erfinden; sichere unabhängige Aufgaben weiterbearbeiten, wenn Freigabe für Format, Abhängigkeit oder grundlegenden Architekturwechsel fehlt.
- Shell First, D100-Schichten, Glide als tatsächliches Showcase, Local First, Datenkontrolle, Undo/Redo, bestehende Funktionen und stabile Identitäten bewahren. Allgemeine Bausteine zentral, Fachlogik Tk-frei soweit sinnvoll. Keine Fremd-UI, keine unnötigen Abhängigkeiten, kein zweites Datenmodell, keine unbemerkte Übertragung. Tk-Thread/Lebenszyklus/Fokus/Skalierung berücksichtigen.
- Implementierung statt bloßer Roadmap, außer der Punkt verlangt eine Recherche/Machbarkeitsentscheidung. Jede freigegebene UI-Funktion in echter App erreichbar und funktional; gemeinsame Komponenten mit Showcase- und Host-Nachweis. Dokumentiere nicht verfügbare Teile präzise statt sie grün zu deklarieren. D51: gezielte Tests im Paket, gemeinsame volle Prüfung im letzten Teil. Tests nur mit isolierten künstlichen Daten, keine echten Nutzerdaten. DE/EN, Windows/macOS/Linux, Light/Dark, Accessibility/Tastatur, DPI und Mindestfenster berücksichtigen; nicht ausgeführte Plattformtests ehrlich ausweisen.
- Behalte einen kanonischen Serienstatus und Traceability je ID. Dokumentiere Nutzerentscheidungen an führenden Stellen (keine parallelen Regelwerke); historische Nachweise nicht umdeuten. Bei Teilabschluss: Ausgangs-/Endstand, Änderungen, tatsächliche UI-Einstiege, Nachweise/Tests, nicht ausgeführte Prüfungen, Blockaden, Freigaben, nächste Abhängigkeiten, lokaler Git-Status. Sage ausdrücklich, ob dieser Teil vollständig, teilweise oder blockiert ist. Warte auf den nächsten vom Nutzer gesendeten Prompt; keine Hintergrundarbeit oder automatische Fortsetzung.

---

## Ziel
PROMPT-01–05 dürfen nicht bei einem Konzept bleiben. Implementiere eine lokal nutzbare Prompt-Bibliothek und den KI-Arbeitsbereich auf Basis vorhandener Seiten-/Notiz-/Vorlagen-/Austauschmechanismen. Entwickle das Anhangssystem gemeinsam mit der Dokumentenbibliothek. Format- und Datenschutzgrenzen aus Teil 05 einhalten.

## Prompt als Inhalt
- Inhaltskategorie „Aufforderung / Prompt“: Mischung aus Seite, Notiz, strukturiertem Formular und wiederverwendbarem Auftrag, in Seiten und Notizen auffindbar, **eine** stabile Identität und Datenquelle. Kein Kopieren bei Mehrfachdarstellung. Projektbezug, Suche, Filter, Kategorien, Tags, Favoriten, Status, Priorität, Duplizieren, Archivieren, Versionshistorie, Undo/Redo und Backup/Restore. Mit Aufgaben und Seiten/Notizen verknüpfen.
- Einfacher Freitextmodus und erweiterter Formularmodus, optionale/einklappbare Feldgruppen, eigene Felder, Vorlagen, Bausteine, Variablen/Platzhalter und Vorschau des zusammengesetzten Prompts. Leere optionale Felder aus Export auslassen; kein Pflichtformular für einfache Prompts.
- Feldkatalog (bestehende Metadaten wiederverwenden, Redundanz vermeiden):
  - Allgemeines: Titel, Kurzbeschreibung, Kategorie, Tags, Projekt, Status, Priorität, Ziel-KI, Erstell-/Änderungsdatum, Version.
  - Aufgabenbeschreibung: Rolle, Ziel, Ausgangslage, Hintergrund, Problem, gewünschtes Ergebnis, Zielgruppe, relevanter Kontext.
  - Technik: Repository, Projektstruktur, Branch/Commit, Dateien/Module, Technologien, Abhängigkeiten, Schnittstellen, Dokumente, Architekturentscheidungen.
  - Anforderungen: funktional/nichtfunktional, Qualität, Design, Performance, Sicherheit, Datenschutz, Kompatibilität, Barrierefreiheit.
  - Umfang/Grenzen: Aufgaben, Nicht-Ziele, erlaubte/verbotene Änderungen, Vorgaben, Risiken, offene Entscheidungen, Abbruchbedingungen, Freigaben.
  - Vorgehen: Phasen, Schritte, Methoden, Recherche, Quellen, Prüfanforderungen, Priorisierung.
  - Ergebnis: Ausgabeformat, Dateien, Doku, Tests, Abnahmekriterien, Definition of Done, Abschlussbericht, Übergabe, offene Punkte.
  - Extras: Anhänge/Screenshots, Referenzbilder, Dokumente, Links, Beispiele, Anmerkungen.
- Prompt-Vorlagen: allgemeiner Auftrag, Softwareentwicklung, Debugging, Code Review, Architekturaudit, Refactoring, UI/UX, Designbrief, Recherche, Analyse, QA, Audit, Doku, Projektplanung, Übergabe, Release, Sicherheit, autonomer Master-Auftrag. Bearbeiten, duplizieren, eigene speichern; mit Teil 10 abgleichen.

## KI-Projektkontexte
- Projektprofile, Agentenprofile (Claude, ChatGPT/Codex, Gemini/Antigravity, GitHub Copilot, weitere/lokale Modelle), projektspezifische Regeln, Architektur-/Designentscheidungen, Repository/Branch/Commit und Dokumentverweise, wiederverwendbare Qualitätsbausteine, aufgabenbezogene Kontextpakete, Übergaben, zugeordnete Berichte, offene Aufgaben/Prüfstatus, Ergebnisversionen. Kontextpaket-Vorschau, nachvollziehbare Auswahl und Zusammenstellung, keine unbelegte Tokenzahl oder veralteter Repository-Stand.
- Auftragsstatus (vorbereitet, bearbeitet, zur Prüfung, freigegeben etc.), optionale Exporthistorie und Ergebnisdokumentation; keine automatische Agenten-Ausführung ohne offizielle Schnittstelle und explizite Freigabe. Größere Automatisierungs-/MCP-Funktionen aus der späteren Roadmap nicht stillschweigend hinzufügen.

## Export und Übergabe
- Klartext, Markdown, Zwischenablage, strukturierter JSON-Export prüfen, kompakt/vollständig, portables ZIP mit ausgewählten Anhängen samt Manifest; exportierte Struktur und Format dokumentieren. Anbieter-Webseite öffnen; Übergabe von Prompt/Anhang nur soweit offiziell unterstützt und bewusst ausgelöst. Sonst manueller Transfer, klare Anleitung, keine vorgetäuschte automatische Ausführung. Keine API-Schlüssel im Code/Export, keine versteckte Übertragung; Nutzer kontrolliert Dateien/Vertrauliches vor Export.
- Prüfe bestehendes `.glideexchange`/Agent-Skill/`exchange_patch.py`, sichere selektive Übernahme vorhandener KI-Ergebnisse (WA-56, falls passend) statt neues Austauschformat ohne Notwendigkeit. Anhänge inklusive Bilder/Dateien, Vorschau, Größenlimit, Fehler bei fehlenden Dateien, Datei- und ZIP-Sicherheit, portable Referenzen.

## Dokumenten- und Anhangsmanagement
- Zentrale lokale Bibliothek für Bilder, Screenshots, PDFs, Markdown und andere unterstützte Dateien. Metadaten, Dateityp/Größe/Änderungszeit, Projektzuordnung, Verwendungsorte in Seiten/Notizen/Aufgaben/Prompts, Vorschauen, lokale Volltextindexierung unterstützter Formate, Suche, Versionen, Duplikaterkennung (kein automatisches Löschen), Papierkorb und Wiederherstellung, Integritätsprüfung, vollständiger Export.
- Verweise auf verwaltete Objekte bevorzugen, vorhandene Anhänge nicht ungefragt verschieben/löschen. Lebensdauer geteilter Anhänge, fehlende/verschobene Dateien, atomare Speicherung, Backup und Migration nach Teil 05. Dateiverweise gegenüber verwalteten Kopien bewusst unterscheiden. OCR/komplexe Konvertierung als optionale technische Entscheidung, keine neue schwere Abhängigkeit ohne Freigabe.

## Abnahme
Echte End-to-End-Nutzung: Prompt anlegen, aus Seiten/Notizen öffnen (gleiche ID), Felder und Vorlage ändern, Projektkontext zusammenstellen, Screenshot anhängen, Vorschau, Markdown und vollständiges ZIP exportieren, neu starten, sichern/wiederherstellen; Exportinhalte/Referenzen vergleichen. Dokumentbibliothek mit Suche/Vorschau/Verwendungsorten testen. Keine stillen Netzaufrufe. Wenn eine Datenformatfreigabe fehlt, sichere unabhängige Teile umsetzen, Rest exakt als blockiert kennzeichnen.

## Übergabe
Aktualisiere den kanonischen Serienstatus mit den konkreten Belegen. Melde verbleibende Blockaden und den lokalen Git-Stand. Erstelle jetzt keinen neuen Branch, keinen Push und keinen PR. Beende diesen Teil und warte auf den nächsten Prompt des Nutzers.
