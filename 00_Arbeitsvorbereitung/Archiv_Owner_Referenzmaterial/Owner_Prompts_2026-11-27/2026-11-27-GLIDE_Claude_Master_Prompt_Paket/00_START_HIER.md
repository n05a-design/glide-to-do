# GLIDE – Claude Master-Prompt-Paket

**Ein konsolidierter Auftrag in 13 Teil-Prompts.** Kein Ergänzungsstapel: Die drei bisherigen Master-Aufträge wurden nach Zuständigkeiten zusammengeführt. Alle Teilprompts enthalten Serienregeln, Vorgänger/Nachfolger, spezifische Abnahmekriterien und Übergabe. Die acht verfügbaren Screenshots sind unverändert enthalten.

## So verwendest du das Paket
1. ZIP lokal entpacken. `ABDECKUNGSMATRIX.md` und den Ordner `Referenzen` Claude als Kontext bereitstellen (außerhalb des öffentlichen Repositories, keine fremden Assets committen).
2. `Prompts/01_...md` vollständig an Claude senden. Danach jeweils nur den nächsten Teil in Nummernreihenfolge, vorzugsweise im selben lokalen Arbeitskontext. Die Serie ist aufeinander abgestimmt; bei neuer Sitzung kanonische Übergabe/Serienstatus mitgeben.
3. Claude bearbeitet jeden Teil operativ, dokumentiert Prüfungen, Blocker und lokale Änderungen und wartet anschließend auf deinen nächsten Prompt. Er soll nicht nach jedem Teil einen neuen Branch, Push oder PR erstellen. Bei kritischen Blockern oder fehlender notwendiger Freigabe gezielt entscheiden; nicht erledigte Teile später nacharbeiten. Die Dateien bleiben einheitlich, die Statusführung erfolgt im vorhandenen Glide-Entwicklungsplan.
4. Erst Teil 13 prüft den gesamten Stand und erlaubt nach bestandenem Tor **einen neuen Branch mit einem einzigen gemeinsamen Pull Request**. Keine automatische Zusammenführung oder Veröffentlichung. Wenn noch nicht freigegebene Pflichtarbeiten oder Prüfungen offen sind, kein PR ohne deine ausdrücklich dokumentierte Restumfangsfreigabe.

## Reihenfolge
- **01 – Bestandsaufnahme, Lieferstand und verbindliche Arbeitssteuerung** — [Prompt öffnen](Prompts/01_Bestandsaufnahme_und_Arbeitssteuerung.md)
- **02 – Shell-First-Architektur, Designvertrag und Glide-Showcase** — [Prompt öffnen](Prompts/02_Shell_First_und_Designsystem.md)
- **03 – Editor, Seiten, Kapitel, Notizen und Textfunktionen** — [Prompt öffnen](Prompts/03_Editor_Seiten_Notizen.md)
- **04 – Direkte Inline-Erfassung, Seitenleiste, Aktionsgriffe und UI-Präzision** — [Prompt öffnen](Prompts/04_Inline_Navigation_und_UI_Praezision.md)
- **05 – Datenintegrität, Wiederherstellung und gemeinsame Migrationsgrundlage** — [Prompt öffnen](Prompts/05_Datensicherheit_und_Wiederherstellung.md)
- **06 – Prompt-Management, KI-Projektkontexte, Dokumente und Anhänge** — [Prompt öffnen](Prompts/06_Prompts_KI_Kontext_und_Dokumente.md)
- **07 – Bento-System, Startseite, Heute und Projekt-Dashboard** — [Prompt öffnen](Prompts/07_Bento_Startseite_Heute_Projekte.md)
- **08 – Pinnwand, Kanban, Mindmaps und visuelle Arbeitsbereiche** — [Prompt öffnen](Prompts/08_Pinnwand_Kanban_Mindmaps.md)
- **09 – Softwarekatalog, Symbolbibliothek und Pixel-Werkstatt** — [Prompt öffnen](Prompts/09_Softwarekatalog_Symbole_Pixel.md)
- **10 – Vorlagenbibliothek, Klassifikation und wiederverwendbare Arbeitsumgebungen** — [Prompt öffnen](Prompts/10_Vorlagenbibliothek.md)
- **11 – Rendering, Scrollen, progressive Bilddarstellung und Caching** — [Prompt öffnen](Prompts/11_Performance_Rendering_und_Caching.md)
- **12 – Signierung, Distribution, Marketing- und Lieferbereitschaft** — [Prompt öffnen](Prompts/12_Release_und_Distribution.md)
- **13 – Gesamtintegration, unabhängige Abnahme und einmaliges Branch-/PR-Tor** — [Prompt öffnen](Prompts/13_Gesamtabnahme_und_einziger_PR.md)

## Abgrenzung und redaktionelle Entscheidungen
- Umfang: die drei in diesem Gespräch erstellten Master-Aufträge und die sie präzisierenden Nutzeranforderungen. Die frühere langfristige Roadmap (z. B. vollständige Automatisierungsengine, Web-Clipper, Cloud-Sync, globale semantische Suche) ist keine zusätzliche pauschale Implementierungsfreigabe; soweit konkrete Punkte später in Master-Aufträgen aufgenommen wurden, sind sie enthalten.
- Reihenfolge und Gruppierung sind redaktionelle Vorschläge. Datenformat-/Abhängigkeits-/Produktfreigaben bleiben beim Nutzer. Vorschlagszahlen (z. B. 60 Bento-Varianten, 26 px, Vorlagenumfang) sind keine Ersatzkriterien für echte Nutzbarkeit. „Seitenansicht“ wird im Navigationsauftrag eindeutig gegen Haupt-/Nebenansicht abgegrenzt; keine zweite schreibende Ansicht ohne Freigabe.
- Der frühere Audit-Commit ist nur eine historische Referenz. Dieses Paket wurde aus den Gesprächsinhalten erstellt; kein neuer Repository-Audit und keine Tests an Glide durchgeführt. Die früheren Auftragsberichte müssen am tatsächlichen HEAD neu geprüft werden.
- Die Serie enthält keine endgültige Freigabe für eine Migration auf Format 27, kostenpflichtige Dienste oder Veröffentlichung. Die Git-Regel wurde bewusst so gefasst, dass der einzige neue Branch/PR erst nach dem finalen Gate entsteht; bestehende lokale Arbeit wird nicht gelöscht oder automatisch umgeschrieben.
