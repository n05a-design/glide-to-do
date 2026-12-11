# GLIDE – Teil 10/13: Vorlagenbibliothek, Klassifikation und wiederverwendbare Arbeitsumgebungen

**Vorgänger:** Teil 09: Softwarekatalog, Symbolbibliothek und Pixel-Werkstatt

**Nachfolger:** Teil 11: Rendering, Scrollen, progressive Bilddarstellung und Caching. Der Nutzer übergibt ihn separat; jetzt nicht ausführen.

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
TEMPLATE-01–06: eine echte Bibliothek für Arbeitsmethoden und konkrete Probleme, nicht eine unstrukturierte Liste leerer Container. Ziel: Wenn der Nutzer vor einem Event, Prozess, einer Änderung, einem Projekt, einer Entwicklung oder einem Plan steht, findet er eine passende, tatsächlich anwendbare Ausgangsstruktur. Nutze bestehende Vorlagenformate, Generatoren und Kataloge; keine unautorisierte Formatmigration.

## Metadaten und Oberfläche
- Inhaltstypen: Ordner, Liste, Seite, Notiz, Projekt, Prompt, Pinnwand, Kanban, Mindmap, Dashboard, kombinierte Arbeitsumgebung, soweit real unterstützt. Themenkategorien und Tags (z. B. Projekt-Planung, Design, Branding, Marketing, Engineering) sowie Arbeitsphase (Idee, Vorbereitung, Analyse, Planung, Konzeption, Umsetzung, Prüfung, Freigabe, Veröffentlichung, Nachbereitung, Wartung). Metadaten: ID, Name, Kurz-/Langbeschreibung, Ziel, Anwendungsfälle, Haupt-/Nebenkategorien, Tags, Sprache, Version, Herkunft, Vorschau, Bestandteile, Fähigkeiten, Komplexität, Anpassbarkeit. Klassifikationstags von tatsächlich zu erzeugenden Nutzerdaten-Labels trennen; keine ungewollte Label-Flut.
- Vorlagenansicht mit Bento: Gruppierung nach Thema, Typ, Anwendungsfall, Phase; Mehrfachfilter/Suche/Sortierung, Favoriten, zuletzt verwendet, eigene/mitgelieferte/importierte Vorlagen, verwandte Vorlagen, Vorschau und sichtbare Tags/Labels. Kategorien-/Vorlagenkarten, unterschiedliche Größen, responsive Layouts; beschreiben, welches konkrete Problem gelöst wird. Eigene Vorlagen bearbeiten, duplizieren, kategorisieren, importieren/exportieren, Versionen, Vorschau, optionale Bestandteile, Variablen/Platzhalter. Bestehende Inhalte oder ganze Projekte als Vorlage speichern; Anwendung auf bestehende Projekte ohne stilles Überschreiben.

## Verbindlicher Abdeckungskatalog (Anwendungsfälle, keine künstliche Stückzahl)
Prüfe für jede Zeile tatsächliche Abdeckung und Qualität, fasse fachlich gleichartige Fälle zusammen, begründe Lücken. Die frühere langfristige Mengenschätzung war kein Nutzer-Mindestwert; Qualitätsmaßstab ist tatsächliche Nutzbarkeit. Entwickle individuell sinnvolle Vorlagen statt Kopien mit anderem Titel.

| Kategorie | Anwendungsfälle |
|---|---|
| Projektmanagement | Projektstart/-brief/-planung/-phasen, Roadmap, Meilensteine, Statusbericht, Risiko-/Entscheidungsregister, Stakeholder, Projektabschluss, Lessons Learned, Übergabe, Änderungsmanagement |
| Software/Engineering | Softwareprojekt, Feature, Fehlerbehebung, Architektur, ADR, technisches Konzept, Datenmodell, API, Refactoring, Review, Testplanung, Regression, QA, Release, Sicherheit, technische Schulden, Ursachenanalyse, technische Doku, Übergabe, Repository-Audit |
| KI-Arbeit | allgemeiner und Master-Auftrag, Projektkontext, Analyse, Recherche, Implementierung, Audit, Debugging, Design, Prüfung, Übergabe, Ergebnisvergleich, Agentenauswertung, Prompt-Optimierung, Prompt-Bibliothek |
| Design/UX | Designbrief, UI/UX-Projekt, Designsystem, Komponentenbibliothek, Design-Audit, UX-Research, Interview, Persona, Journey, Wireframe, Prototyp, Usability, Accessibility, Freigabe, Handoff, Referenzen |
| Branding | Strategie, Identität, Positionierung, Werte, Naming, Logo, Corporate Design, Guidelines, Rebranding, Marken-/Wettbewerbsanalyse, visuelle Identität, Tonalität |
| Marketing | Strategie, Kampagne, Launch, Content, Redaktion, Social Media, Website-Launch, SEO, Newsletter, Zielgruppe, Wettbewerb, Audit, Produktvideo, Pressemitteilung, Community, Auswertung |
| Webdesign/Dienstleistung | Website, Relaunch, Landingpage, Shop, Kundenbriefing, Anforderungen, Sitemap, Content-Inventur, Hosting-/Domain-Umzug, Abnahme, Wartung, Übergabe, Angebot |
| Produktentwicklung | Idee, Vision, PRD, MVP, Priorisierung, Roadmap, Feedback, Validierung, Prototyp, Beta, Veröffentlichung, Verbesserung, Konkurrenzvergleich |
| Events | Veranstaltung, Konferenz, Workshop, Seminar, Teamveranstaltung, Geburtstag, Hochzeit, Ausstellung, Konzert, Produktpräsentation, Messe, Budget, Ablauf, Gäste, Nachbereitung |
| Geschäft/Selbstständigkeit | Gründung, Geschäftsplanung, Kundenprojekt, On-/Offboarding, Angebot, Auftragsabwicklung, Prozessdoku, SOP, Geschäftsjahr, Quartal, Entwicklung, Organisationsänderung, Lieferantenvergleich |
| Persönliche Organisation | Tag/Woche/Monat/Jahr, Ziele, Routinen, Gewohnheiten, persönliche Projekte, Umzug, Haushalt, Anschaffung, Optionenvergleich, Jahresrückblick, Entscheidung |
| Wissen/Recherche | Themen-/Literaturrecherche, Quellen, Wissensbibliothek, Dokumentensammlung, Fachstruktur, Meeting-/Interviewnotizen, Ideen, Fragen, Lernnotizen, Wissensübergabe, Entscheidungsgrundlage |
| Lernen | Lern-/Kursplan, Prüfung, Selbststudium, Fortschritt, Sprachen, Musiktheorie, Instrument, Programmieren, Kompetenzen, Lernprojekt, Studium |
| Kreativ | Briefing, Moodboard, Foto, Video, Dreh, Storyboard, Schnitt, Musik, Komposition, Illustration, Pixel-Art, Ausstellung, Portfolio |
| Reise/Freizeit | Reiseplanung/-route, Städtereise, Packliste, Budget, Unterkunft, Fotoreise, Roadtrip, Urlaub, Sehenswürdigkeiten, Journal, Nachbereitung |
| Finanzen | Monatsbudget, Ausgaben, Sparziel, Anschaffungen, Investitionsplanung, Wohnungskaufplanung, Renovierungs-/Projektbudget, Kosten, Abos, Jahresplanung |
| Prozesse/Veränderungen | Analyse, Optimierung, Doku, Änderungsplanung, Organisation, Systemumstellung, Daten-/Softwaremigration, Tool-Einführung, Qualität, Ursachen, Entscheidung, Maßnahmen |
| Immobilien/Wohnen | Wohnungssuche, Vergleich, Besichtigung, Kauf, Renovierung, Raumplanung, Einrichtung, Handwerker, Inventar, Übergabe |

## Inhaltliche Qualität und Integration
- Je nach Fall: Ziel, Phasen, Aufgaben, Checklisten, Meilensteine, Leitfragen, Felder, Entscheidungen, Qualitätskriterien, Risiken, Doku, verknüpfte Seiten/Notizen/Prompts, Pinnwand/Kanban/Mindmap/Dashboard. Eine Software-Feature-Vorlage z. B. erzeugt Projektordner, Anforderungs-/Implementierungs-/QA-Listen, Entscheidungsseite, Entwicklungs- und Prüf-Prompt, Abnahmecheckliste, Kanban, Dashboard, Übergabe — nur wenn Bestandteile wirklich unterstützt werden. Nutze Teil 06–08. Nicht verfügbare Bestandteile offen markieren, keine Fake-Integration.
- Mitgelieferte und eigene Vorlagen sauber getrennt; Generatoren deterministisch, keine überschriebenen Nutzerfassungen bei Update. DE/EN vollständig, konsistente Terminologie, eigene/lizenzierte Inhalte, keine echten Personendaten. Vorlagen wiederholt anwenden, stabile neue Identitäten, gültige interne Referenzen, keine unbeabsichtigte Änderung vorhandener Daten. Export/Import, Undo, Persistenz und Restore.

## Abnahme
Abdeckungsmatrix: Vorlagen-ID, Kategorie, konkretes Problem, Typen, Tags, unterstützte Funktionen, DE/EN, Vorschau, Anwendung, Persistenz, Export. Echte UI-Suche/Filter/Gruppierung, sichtbare Tags, Anwendung komplexer und einfacher Vorlagen auf leeren und bestehenden Datenbestand, wiederholte Anwendung und Rücknahme, Neustart, Export/Import. Jede nicht abgedeckte Fallgruppe begründen und in kanonischer Planung belassen; keine Quantität statt Qualität.

## Übergabe
Aktualisiere den kanonischen Serienstatus mit den konkreten Belegen. Melde verbleibende Blockaden und den lokalen Git-Stand. Erstelle jetzt keinen neuen Branch, keinen Push und keinen PR. Beende diesen Teil und warte auf den nächsten Prompt des Nutzers.
