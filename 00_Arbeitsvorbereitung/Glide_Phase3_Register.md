# Glide – Phase-III-Entwicklungsregister (persistent)

Stand 05.12.2026 · Glide 1.3.0 auf Main `114d99aa` · PR #212 und #213 gemergt · D112-Korrektur im separaten Branch · Format 27 · Shell 0.13.0 · Bento 0.5.2 · Systemregister V1.116.

**Integrationsgrenzen:** P08 bleibt BLOCKIERT, PDF-Produktionssperre und Fail-close bleiben wirksam. M15 bleibt deaktiviert. P09-A/B sind implementiert und P09-C ist teilweise umgesetzt. Die menschliche P09-Abnahme und die Freigabe weiterer Arbeiten bleiben offen.

**Fortsetzung:** Zuerst D112 am finalen Korrektur-PR-Head prüfen, anschließend die [menschliche Produktabnahme](Glide_Manuelle_Pruefung.md) durchführen. Die [Übergabe](Glide_Uebergabe.md) führt Quellstand und OneDrive-Nachweise.

## PR #212 – CI Recovery & Integration Hardening (historischer Arbeitsstand vor Merge)

**Git-Abgleich zum damaligen Stand:** PR #212 war offen und Draft; sein zuletzt verifizierter Head war `e884f0216daa9db04e5517561cf245a8d7ee9e9d`, `main` `99489541009d41b33297a6728d86526d9ca99e3a`. Er wurde anschließend am 04.12.2026 gemergt; die aktuellen CI-Ergebnisse und der Folgearbeitsstand stehen in der [Übergabe](Glide_Uebergabe.md) und im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md).

**Korrekturkomplexe:**
1. D111: Kachel `start` bleibt in der sichtbaren Standardreihenfolge, historische Kachelkennungen behalten ihre Reihenfolge; historische Tests verwenden explizite Kennungen statt eines veränderlichen Slices.
2. DE/EN-Lokalisierung: fehlende direkte Startseiten-, Seitenleisten-, Einstellungs-, About- und erweiterte Eingabeschlüssel ergänzt, Platzhalter-/Fallback-Verträge bleiben streng.
3. PDF-Worker-Modelltests: POSIX-`resource` nicht mehr ungeprüft auf Windows importieren; erfolgreiche Windows-Job-Zuordnung für reine Timeout-/Kommunikationsmodelle simulieren, negative Limit-/Fail-close-Tests erhalten.
4. macOS-Paketvertrag: CPython `_posixshmem.cpython-314-darwin.so` und danach im nativen Lauf entdecktes `mmap.cpython-314-darwin.so` mit belegter Python-/PSF-Lizenz der bestehenden Allowlist zugeordnet; Windows `_multiprocessing` war bereits explizit lizenziert. Unbekannte Binärdateien werden weiter abgewiesen.

**Statusfortschreibung 04.12.2026:** Die direkte Inhaberklarstellung zum Hero verlangt, dass der Akzent die gerundete Außenfläche vollständig füllt; der Screenshot-Ausgang mit hellem Außenrahmen und inset Banner ist nicht zulässig. T343 und T199 bestehen lokal unter macOS arm64/CPython 3.14.5/Tk 9.0 mit synthetischen Testdaten. Auf `e884f021` scheiterte die Dokumentationsprüfung und Linux-Grundstufe am veralteten `CLAUDE.md`-Versionskopf; lokal ist dieser berichtigt. Linux/Tk 9.1 scheiterte in `test_mindestgroesse330.py` an einem seitlichen Canvas-Überstand der Startseite bei 860 × 700; Windows/Tk 9.1 scheiterte in `test_startseite3332.py:418`, weil die feste Akzentprobe in diesem Lauf keine abweichende Farbe ergab. Der separate macOS-Paketlauf fand zusätzlich `mmap.cpython-314-darwin.so`; die explizite PSF-Zuordnung und Regression sind lokal ergänzt. Lokal bestehen inzwischen `test_notizbereich330.py` (Symbol-Fallbacks werden über die wirksame Symboltabelle geprüft), `test_startseite3332.py` (gültige alternative Akzentfarbe), `test_mindestgroesse330.py` auf macOS/Tk 9.0 (75 Ansichten, 62 Dialogaufrufe), T343/T199 sowie System-, Stand- und Lizenzvertragsprüfungen. Diese Plattformergebnisse ersetzen nicht den fehlgeschlagenen Linux/Tk-9.1-Nachweis. Die aktuelle Arbeitskopie liegt in OneDrive; die Änderungen sind noch nicht committet/gepusht. Vollständige Links, Exitcodes und offene Folgeprüfungen: [QA-Nachtrag](../01_Repository/Glide/docs/07_QA_BERICHT.md#statusfortschreibung-pr-212-und-hero-flaeche-04122026).

**Lokale Regression:** Frühere Voll-Schnellläufe stoppten bei `test_notizbereich330.py`; Befund war kein fehlender Favoritenknopf, sondern ein plattformabhängiger Fallback aus `symbol_policy` (`F-`/`F+`) statt der fest erwarteten Unicode-Sterne. Der Test prüft nun die wirksame Symboltabelle und besteht. Der aktuelle `test_startseite3332.py` besteht mit einer tatsächlich wechselnden Akzentfarbe; `test_mindestgroesse330.py` besteht auf macOS/Tk 9.0 mit 75 Ansichten und 62 Dialogaufrufen. Ein frischer vollständiger Schnell-/Grundstufenlauf nach Dokumentationsabschluss steht aus. Der auf `e884f021` fehlgeschlagene Linux/Tk-9.1-Nachweis für seitlichen Canvas-Überstand bleibt plattformspezifisch offen. Ergebnisse und Exitcodes: [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#statusfortschreibung-pr-212-und-hero-flaeche-04122026).

**Unverändert in diesem historischen CI-Abschnitt:** Keine neue Produktentscheidung oder Laufzeitabhängigkeit; zu diesem Zeitpunkt blieben App-, Datenformat- und Lieferstand unverändert. Die nötige Bento-Korrektur hob Bento auf 0.5.2 und das Systemregister auf V1.115. Die nachfolgende Produktionsrunde setzt App 1.3.0 als lokalen Kandidaten; Aufgabenformat 27 und die PDF-Sperre bleiben unverändert. P08, M15, E07 `75ec9e4f27811ea0`, STEPS und Chess & Chains bleiben unberührt.

## Owner-Review 03.12.2026 – laufender Umsetzungsstand

**UMGESETZT**
- Showcase: DE/EN `.command`-Starter für macOS, Unicode-/Leerzeichenpfade, Python-Auswahl, verständliche Fehlermeldung und saubere Sitzungsfreigabe des Wiederherstellungsprozesses.
- Showcase: beide Wiederherstellungswege und die gleiche Sicherungsgrundlage bleiben erhalten; erster/startender Arbeitsbestand wird nicht überschrieben.
- Aufgabenzeilen: Griff vor dem Erledigungszustand, Checkbox vor der Nummer, Nummerierung nachgeordnet; Griffzone begrenzt Dragging; sichtbarer Einfügehinweis an der Zielzeile.
- Mehr-Menü: „Einstellungen …“ steht vor den übrigen Aktionen mit visueller Trennung.
- Seitenleiste: persistenter Mehr-/Weniger-Zustand für Labels, Vorlagen und Papierkorb; aktive sekundäre Ansicht öffnet die Gruppe weiterhin verständlich.
- Navigation/Aufgaben: Mehr-Symbolschaltfläche nutzt denselben gerahmten Symbolknopfvertrag; erweiterte Eingabe sperrt Vorlagen und Papierkorb als reguläre Zielbereiche.
- Einstellungen: Kategorienavigation springt zu festen relativen Positionen in einem gemeinsamen Scrollbereich. Die bestehenden Optionen sowie Speichern und Abbrechen sind verfügbar. Eigenständig gerenderte Kategorieseiten bleiben offen.
- Startseite: produktive Hero-Kachel „Hier starten“ mit Themenakzent bis zur gerundeten Bento-Außenkante (keine helle Außenkarte/kein inset Banner), Gismo, Schnellerfassung, erweiterter Eingabe und Tagesplanung; bestehende Kachelpersonalisierung bleibt erhalten. T343 prüft Flächen und Themewechsel, T199 prüft die produktive Startseite.
- Über-Dialog: grafische Produktidentität mit lokalem Logo, persönlicher Entstehungsgeschichte, Code-/Design-Credit-Kacheln, GitHub/Webseite/Instagram und getrennter technischer Verwaltung.

**OFFEN / FÜR MENSCHLICHE ABNAHME**
- Native Sicht- und Bedienabnahme für About-Dialog, Startseiten-Hero, Gismo und adaptive Layouts. Echte Einstellungsbereiche, Reiter für die erweiterte Eingabe, zusätzliche Infografiken und eine appübergreifend gemeinsam genutzte About-Komponente bleiben offene Produktarbeit. P09-D bis P09-F benötigen eine eigene Freigabe.
- P08 bleibt BLOCKIERT. PDF-Fail-close und die PDF-Produktionssperre bleiben wirksam. M15 bleibt deaktiviert.
- Die geprüften lokalen Integrationsmanifeste von STEPS und Chess & Chains führen Shell 0.12.0 und Bento 0.5.1. Die D112-Übernahme und der gemeinsame About-/Credit-/Markenkachel-Vertrag stehen dort zur gesonderten Integration an.

**Status:** OFFEN · IN BEARBEITUNG · TEILWEISE UMGESETZT · IMPLEMENTIERT · GEPRÜFT · ABGESCHLOSSEN · BLOCKIERT · ZURÜCKGESTELLT. IMPLEMENTIERT ≠ ABGESCHLOSSEN (Abschluss erst mit Abnahme, Tests, Doku, Versionspflege).
**Prioritäten:** P0 Datenintegrität/Sicherheit/Abstürze/Framework · P1 Projektübersicht, Inline-Erfassung, Editor, Tagesplanung, Suche, Performance, Rendering, Accessibility, Dokumente · P2 KI, Konkurrenzanalyse, Code, Marketing, GitHub, Paketierung, Signierung · P3 große neue Bereiche.
**Grenzen (gelten immer):** Für PR #212 sind reguläre CI-Fix-Commits und Pushes auf den bestehenden Branch genehmigt; kein Force-Push, Merge, Auto-Merge, Tag oder Release. Keine echten Nutzerdaten (`GLIDE_DATA_DIR` temporär), keine Formatänderung ohne Auftrag, Checkpoint `75ec9e4f27811ea0` unverändert, STEPS/Chess & Chains unberührt, kein Data Agent Kit/GCP, keine neuen Abhängigkeiten ohne Freigabe. Die Master-Aufträge (III, III-B, III-C) liegen nur im Chatverlauf; ihr Inhalt ist je Paket unten verdichtet. `app.pyw` nie ganz lesen – per `Select-String`/Zeilenbereich.

## Unified Header Card – D112 (04.12.2026)

**Verbindlich gewählt:** Option C. Eine gemeinsame Shell-Fläche enthält die globale Identität und nur die bereits vorhandene Such-/Werkzeugzeile. Glide liefert Produktinhalte/Fachaktionen, Shell den neutralen Container und responsive Theme-/Fokusverhalten, Bento bleibt eine unabhängige Inhaltsstruktur mit geteilter Flächen- und Fluchtsemantik. Kein künstlicher Leerraum, keine neue Kompaktmodus-Suchzeile, keine Erweiterung externer Repositories.

**Lokal umgesetzt:** `glide_shell.controls.HeaderCard` 0.13.0 mit Identitäts-, Kompakt- und Werkzeugslots; produktive Glide-Einbindung, Shell-Demo/Galerie, bestehende 10-px-Toolbar-/Inhaltsgrenze, globale Karteninnenabstände von 18 × 15 px und themenfeste Überschriftflächen. Der Owner-Screenshot zeigte, dass Zeichnungswerkzeuge noch die Fensterflächenrolle statt der Kartenrolle verwendeten; eingebettete Werkzeugleisten von Zeichnung, Galerie und Seite nutzen jetzt die semantische Kartenfläche. Die Werkzeugspalte der Zeichnung verwendet den bestehenden 2-px-Abstandstoken, sodass alle acht Werkzeuge bei 860 × 700 erreichbar bleiben. Systemregister V1.116 und bestehendes Integrationsmanifest. Bento 0.5.2, lokaler App-Kandidat 1.3.0 und Format 27 sind getrennt dokumentiert; Lieferstand bleibt unverändert.

**Checkpoint:** `b7e9025efd705f08` (Shell 0.13.0, Bento 0.5.2, 69 Dateien) mit aktualisierten Shell-/Bento-Designverträgen erzeugt und verifiziert; er stammt aus `e884f021` mit lokalen Framework-Änderungen. Er ist in `GLIDE_INTEGRATION_MANIFEST.json` als aktueller Entwicklungscheckpoint eingetragen, aber nicht aus einem Commit gepinnt und nicht für externe Übernahmen freigegeben.

**Prüfstatus:** Gezielte Ergebnisse und ihre Grenzen sind im [D112-QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#unified-header-card-d112) erfasst. Der Integrationsmanifest-Vertrag wurde auf den verifizierten Checkpoint synchronisiert. Peer-Review fand einen bei Mindesthöhe nicht sichtbaren Werkzeugknopf; die Korrektur und der fokussierte Regressionstest bestehen lokal. Die vollständige relevante Repository-Regression ist noch nicht gelaufen. Native Vorher-/Nachher-Screenshots und menschliche Sicht-/Bedienabnahme, vollständige Fenster-/DPI-/Themenmatrix sowie externe STEPS-/Chess-&-Chains-Übernahme bleiben offen und sind nicht als abgeschlossen zu kennzeichnen. P08 bleibt BLOCKIERT, PDF-Fail-close unverändert.

## Pakete

| # | Paket | Prio | Status | Umsetzung / Commits | Offen · nächste Aktion |
|---|---|---|---|---|---|
| 01 | Projektübersicht, Bento (`project_dashboard.py`, `app.pyw` `refresh_project_dashboard`, `open_project_from_dashboard`, `de/en.json`) | P1 | TEILWEISE UMGESETZT | Gesamt-/Projektquote, Wissensdokumente, Tabellenspalten und Navigation; T379/T380 dokumentieren Daten- und Undo/Redo-Aktualisierung; DE/EN-Doku und Systemregister V1.106 nachgeführt | Visuelle Sicht- und Bedienabnahme bleibt offen (Desktop-Bindung nicht verfügbar); 07-Lieferstand bleibt V1.103/Bento 0.5.0 und wird außerhalb einer Produktionsrunde nicht geändert; danach D51-Abnahme |
| 02 | Aufgaben/Inline-Erfassung | P1 | TEILWEISE UMGESETZT | Pinnwand-Erfassung an gemeinsamen Capture-Parser, Zieleinordnung und Undo/Redo angeschlossen; Erfassungsmatrix und Regressionen für Inline, Entwürfe, Mutationen, Startseite, Notizen und DE/EN geprüft; Systemregister V1.107 | Menschliche Sicht-/Bedienabnahme und plattformnative Tastatur-/Fokusprüfung offen; Aufgaben- und Kartenablage bleiben getrennte Transaktionen; Paket 03 zurückgestellt |
| 03 | Tageskapazität, Puffer, Wochenplanung (`planning.py`, `day_proposal.py`, `week_planning.py`, `day_relief.py`) | P1 | IN BEARBEITUNG | Pufferintervall-Vereinigung, Einstellung und Wochen-/Entlastungsintegration teilweise umgesetzt; gezielte Unit-Gegenproben grün | Spätstart-Fragestellung, Wochenziel-Entscheidung, Sicht-/Plattformabnahme und Abschlussrunde offen |
| 04 | Editor/Blöcke/Kapitel (`page_markdown.py`, `chapters.py`) | P1 | IN BEARBEITUNG | Markdown-Einfügung ohne künstliche Leerzeilen; Kapitelanker-Positionsauflösung mit Testgegenprobe korrigiert | Vollständige Editorinventur, Produkt-/Leistungsprüfung, Rechtschreibentscheidung und Abschlussdoku |
| 05 | Rechtschreibung M15 (`glide_shell/spellcheck.py`) | P1 | TEILWEISE UMGESETZT | Vertrag gehärtet, Analyse-/Controllerstatus und Rot-/Grün-Gegenproben; Shell 0.12.1 | M15-Inhaberfreigabe und produktive Backendintegration bleiben offen |
| 06 | Suche (`content_search.py`) | P1 | IN BEARBEITUNG | Unicode-/Mehrwort-Trefferprojektion, Nebenansicht, Dokumentbibliothek und globale Integration mit Tests geprüft | Menschliche/native Tastatur- und Sichtabnahme sowie Paket-07-Entscheidung offen |
| 07 | Dokumentenbibliothek/PDF | P1 | IN BEARBEITUNG | Pfad- und Journalintegrität, blockweiser Export, Prüfsummenprüfung, Index-Neubau und optionales pypdf 7.2.0 im Quellstand | Laufzeit-/Speicherisolation des Parsers fehlt; PDF-Produktionsfreigabe bleibt blockiert; native Paketprüfung und menschliche Sicht-/Bedienabnahme offen |
| 08 | KI-Arbeitsbereich (`ai_workspace*.py`) | P0 | BLOCKIERT | P08-A–E/J: Exportprojektion, Ausschlüsse, Versionsauflösung, Paketgrenzen und Pfadschutz korrigiert; Kettenbefunde ergänzt; gezielte Tests grün | P08-F/H/K und Produkt-Experience, vollständige Abschlussprüfung und Dokumentnachlauf offen; PDF-Produktionssperre und fehlende native Abnahmen bleiben bestehen |
| 09 | Designsystem/GUI-Prüfung | P1 | TEILWEISE UMGESETZT | P09-A/B produktiv; P09-C konsolidiert Bento-Tokenübergabe und korrigiert `BentoCard.fill_key` für Außenfläche und Innenbereiche; die Hero-Kachel nutzt `ui_accent`. T343 besteht; die erweiterte T199-Prüfung der inneren Flächen und des Themewechsels ist noch auszuführen. Bento 0.5.2, System V1.115; App, Datenformat und Lieferstand unverändert. | Native Sicht-/Bedienabnahme (Hell/Dunkel, Geometrie, Sprache, Tastatur/Fokus) offen; kein P09-D-Auftrag |
| 10 | Accessibility/Tastatur | P1 | OFFEN | – | Bedienwege ohne Maus |
| 11 | Performance | P1 | OFFEN | – | Baseline mit vorhandenen Skripten |
| 12 | Rendering/Caching | P1 | OFFEN | – | Wiederholungsläufe auf Ressourcenwachstum |
| 13 | Architektur | P2 | OFFEN | – | Hotspots aus 11/12 ableiten |
| 14 | Datensicherheit | P0 | OFFEN | – | Fehlerinjektion, Profil-Wiederherstellung |
| 15 | Framework-Härtung | P0 | TEILWEISE UMGESETZT | `94f2baa2` | Gegenproben Prozessabbruch/Fehler im Rollback; „atomar“ nur bei Nachweis |
| 16 | Wettbewerbsanalyse | P2 | OFFEN | – | Websuche, Matrix mit Quellen/Abrufdatum |
| 17 | Kanban/Pinnwand/Mindmap/Vorlagen | P3 | OFFEN | – | Bestandsaufnahme |
| 18 | Marketing | P2 | OFFEN | – | nach 16 |
| 19 | GitHub-Qualität | P2 | OFFEN | – | lokale Dateien prüfen, keine Remote-Änderung |
| 20 | Signierungsstrategie | P2 | OFFEN | – | Preisrecherche offizielle Quellen |
| 21 | Paketierung/Distribution | P2 | TEILWEISE UMGESETZT | `ba629675` | Linux-PoC, Bauwerkzeuge |
| 22 | Release/Lieferkette | P2 | OFFEN | – | Workflows: Pinning, Rechte, SBOM |
| 23 | Testqualität | P1 | OFFEN | – | laufend mit jedem Paket |
| 24 | Doku/Version/Ablage | P1 | TEILWEISE UMGESETZT | `16d02b39` | laufend; aktuelle Quell-/Lieferstände V1.107 / V1.103 trennen |

## Paket 08 – AI Workspace, Kontextintegrität & Product Experience (02.12.2026)

**Arbeitsbasis:** Integrationbranch `feat/glide-phase-iii-p08-closure`, erstellt auf `origin/main` `8359e44a` (PR #210 gemergt). Übernommen wurde der P08-Implementierungscommit `f2e548ca` als `cdb0154c`; lokaler P08-Statuscommit `80712cda` war bereits inhaltlich in den führenden Dokumenten enthalten und wurde nicht erneut angewendet. Danach wurden PDF-Worker- und Dokumentbibliothekshärtungen auf denselben Branch übernommen. Kein Push, Merge oder Rebase.

| Teil | Status | Nachweis / Rest |
|---|---|---|
| P08-A Integration & Status | IN BEARBEITUNG | PR #208 integriert; PR #209 zwischenzeitlich auf `main` gemergt. Paketierungsfehler auf `b4db5349` lokalisiert; der Quell-/Lieferstand bleibt getrennt (`07_Python-Versionen` unverändert). |
| P08-B Inventur | UMGESETZT | Aktuelle Funktionen in `ai_workspace.py`, `ai_workspace_ui.py`, Hostadaptern und Testabläufen abgeglichen; bestehende Prompt-/Projekt-/Kontext-/Berichts-/Dokumentfunktionen nicht dupliziert. |
| P08-C/D/E Integrität | UMGESETZT, gezielt geprüft | Einheitliche Dialogprojektion, Quellenabwahl, fehlende feste Dokumentversionen, deduplizierte Quellen, sichere Paketnamen, Größenlimits, blockweiser Export, SHA-256 und Zielerhalt bei Fehlern. Unit und End-to-End grün. |
| P08-F PDF | TECHNISCH BLOCKIEREND GEHÄRTET | Spawn-Worker trennt pypdf vom Tk-Prozess, begrenzt Ausgabe, Seiten, Dateigröße und Laufzeit. Bei fehlgeschlagenem POSIX-/Windows-Limit wird kontrolliert verweigert. macOS-Quelllauf verweigert normale und beschädigte PDFs, weil `RLIMIT_AS` nicht auf 512 MB abgesenkt werden kann; native .app/DMG/Windows/PyInstaller-Lastnachweise fehlen. |
| P08-G/H Workflows & Berichte | TEILWEISE UMGESETZT | Verzweigte, fehlende und zyklische Auftragsbeziehungen sind diagnostizierbar; bestehende Berichte bleiben passive Daten. Vollständige Workflow-Ergonomie, Dateiimportvarianten und Beziehungsfallmatrix noch offen. |
| P08-I/J Product Experience & Datenschutz | TEILWEISE UMGESETZT | Vollständiger JSON-Sicherungsumfang, fehlende Quellen und Grenzen heuristischer Inhaltswarnungen werden gekennzeichnet; manuelle Vorschauänderungen aktualisieren Warnung und Umfangskennzahlen. Keine umfassende UI-Neugestaltung. Originaldateien werden nicht als vollständig geprüft behauptet. |
| P08-K Performance | TEILWEISE GEPRÜFT | Synthetische Render-/Auswahl-/Sensitivitätsscan-Probe mit 50 Quellen und 20 Auswahlwechseln liegt vor; Bibliotheksöffnung, PDF-Extraktion, große Pakete, Speicher und Dialoglebensdauer bleiben offen. |
| P08-QA & Dokumentation | IN BEARBEITUNG | 29 Workspace-Unit-Tests, End-to-End-Arbeitsablauf, 24 i18n-Tests und 14 Systemregistertests grün. PDF-Worker-Gegenproben automatisiert; Native PyInstaller-/Windows-/macOS-Abnahmen und 22-Punkte-Abschluss noch offen. |
| P08-Abschlussklassifikation | BLOCKIERT | PDF-Spawn-Worker und asynchrone Vorschau sind implementiert und synthetisch geprüft. Produktionsfreigabe bleibt wegen fehlender nativer Windows/macOS/PyInstaller-Ressourcen- und Lebensdauerabnahme blockiert; die getrennte P09-Arbeit ändert diese Sperre nicht. |

**Bestandsmatrix (Ist, nicht Soll):**

| Funktion | Datenquelle / Einstieg | Identität und Mutation | Version / Export | Test / verbleibende Lücke |
|---|---|---|---|---|
| Prompt-Bibliothek und 20 Vorlagen | `ai_workspace.json` + Format-27-Seiten; Datei › KI-Arbeitsbereich | Prompt = Seiten-ID; reguläre Seiten-/Promptaktionen | Prompt-Versionen; Markdown/Text, JSON-Backup, ZIP | `test_ai_workspace.py`, `test_ki_arbeitsablauf.py`; Bibliotheks-UX noch nicht umfassend geprüft |
| Einfacher/erweiterter Editor, Platzhalter, Live-Vorschau | Prompt-Felder und Seiteninhalt; Prompt-Editor | Gleiche Seiten-ID; Moduswechsel erhält Felder; manuelle Eingaben ändern Felder/Seite | Vorschau aus aktuellem Prompt und ausgewähltem Kontext; ungelöste Platzhalter sichtbar | Workflow-Test deckt Moduswechsel ab; vollständige Tastatur-/Fokusabnahme offen |
| Projektprofile und versionierte Anweisungen | `ai_workspace.json`; Projektordner/Profilzugang | Ordner-ID; Anweisungs-ID je Profil | Anweisungsfassungen; dynamische oder feste Auswahl, anschließend eingefrorener Übergabetext | Workflow prüft Änderung nach Dialogöffnung; fehlende Anweisung wird nicht als aktuelle ersetzt |
| Agentenprofile | `ai_workspace.json`; Profilverwaltung | stabile 32-hex-ID; lokale Mutation | keine separate Versionshistorie; keine Schlüssel-/Credential-Felder | Workflow prüft Profilanlage; Anbieterkommunikation nicht implementiert |
| Kontextbausteine und -pakete | `ai_workspace.json`; Kontextbibliothek | 32-hex-IDs; Pakete verweisen auf Bausteine/Quellen | Revisionszähler; ausgewählte Quellen im Export, ausgeschlossene im `not_included`-Manifest | Unit-/Integrationstests; beschädigte/zyklische Beziehungsmatrix noch ausstehend |
| Dokumentbibliothek und Anhänge | Dokumentmetadaten in `ai_workspace.json`, Dateien unter `attachments/`; Bibliothek | Dokument-/Versions-ID; neue Datei erzeugt neue Fassung | SHA-256 und Größe je Dokumentversion; ausgewählte Originaldateien optional im ZIP | T373/T374; PDF-Ressourcenisolation und native Verpackung blockiert |
| Exportvorschau, Ausschluss und Übergabemarkierung | Dialog-Snapshot von Prompt, Quellen und ausgewählten Anhängen | Prompt-ID plus Auswahlzustand; Exportdialog mutiert nicht die Quelle | gemeinsame Projektion für Text-/Markdown/Kopieren/Übergabe; vollständige JSON-Sicherung separat gekennzeichnet | Workflowtest; gleicher geprüfter Snapshot belegt, Quelländerungen gelangen nicht hinein |
| Ergebnisberichte | `ai_workspace.json`; Berichtübernahme aus bestehendem Dialog | Bericht = 32-hex-ID, Promptbezug | Berichttext als `untrusted`; keine Ausführung | Integration prüft passive Daten; Dateiimport-/Herkunftsmatrix noch zu vervollständigen |
| Folgeaufträge und Auftragskette | Prompt-Relationen `follow_up`, `correction`, `review` u. a. | stabile Prompt-IDs; explizite Beziehungsmutation, keine Titelzuordnung | Einzelne Prompt-Versionen bleiben getrennt | Kettenbericht meldet Verzweigung, fehlendes Ziel und Zyklus; vollständige Reihenfolge-/Archivfalltests offen |

## Integrationscheckpoint P08/P09 – PR #211 (02.12.2026)

Der vollständige Git-Abgleich ergab am Ausgangs-HEAD `8fe5135d`: Branch `feat/glide-p09-product-excellence`, `origin/main` `8359e44a`, sauberer Worktree, 11 Commits voraus/0 zurück. Alle elf beauftragten Commits sind in der Abstammung enthalten. Branch und PR wurden regulär gepusht/erstellt; der PR bleibt offen und nicht gemergt. Eine nachgewiesene macOS-Paketlizenzlücke wurde in `bc3df903` behoben, ohne die Ablehnung unbekannter nativer Komponenten abzuschwächen. Die laufenden und abgeschlossenen GitHub-Prüfungen sowie die vollständige 22-Punkte-Matrix stehen im QA-Bericht; nur dessen tatsächliche Head-/Run-Paare gelten als Nachweis.

Weitere lokale Branches/Worktrees wurden nur inventarisiert und nicht verändert. `feat/glide-phase-iii-p08-closure` enthält keine gegenüber dem Integrationsbranch fehlenden P08-Commits. `ishayei-glide-phase-iii-ai-workspace` enthält drei nicht übernommene Commits (`f2e548ca`, `3d39e42c`, `80712cda`); gleiche P08-Codepfade wurden nicht dupliziert, übrige Paketierungs-/Dokumentänderungen blieben außerhalb des PR. Der separate Hauptcheckout ist modifiziert und wurde nicht inspiziert oder verändert; seine Inhalte sind kein Bestandteil dieses PR. E07-Checkpoint `75ec9e4f27811ea0` wurde erhalten. Die Arbeitskopien zu STEPS und Chess & Chains wurden nicht geändert.

**Die elf ursprünglichen Commits** (P08: `cdb0154c`, `289e37c2`, `2b6fd8d7`, `0e74b8bc`, `b390b53d`, `391eac03`; P09: `ea1794ff`, `51f89a10`, `02003a4e`, `678dde23`, `8fe5135d`) sowie spätere Integrationskorrekturen sind im QA-Bericht einzeln aufgeführt.

**P09-C – produktive Tokenkonsolidierung (lokal gesichert in `02003a4e`):** Der Hostadapter `ui_design.bento_token_values()` übergibt jetzt kompakte Karteninnenabstände und alle verwendeten kleinen/Untertitel-Schriftrollen an `BentoTokens.from_host()`. Damit nutzen Bento-Karte, Metric-/Action-Komponenten und Hostknöpfe für diese Rollen die Glide-Skalen statt gleichlautender Bento-Fallbackwerte. Die numerischen Werte bleiben unverändert; Shell/Bento-Vertrag, Nutzerpräferenzen und individuelle Kacheleinstellungen bleiben erhalten. Gezielte Regressionen und Framework-/Dashboardprüfungen stehen im QA-Bericht. Der P09-C-Rest bleibt: Kontrast und Nicht-Farb-Signale in Hell/Dunkel, tatsächliche Zustands-/Action-Konsistenz, Komponenten-Galerie und native Maß-/Fokusprüfung. P09-D ist ein möglicher späterer Auftrag, aktuell aber nicht beauftragt. Keine P08- oder PDF-Arbeit wird wiederaufgenommen.

**Frühere Vorschlagsliste P09-D (nicht beauftragt):** Aufgaben-/Planungsansichten, Wissensnavigation, Editor/Inspektor, KI-Arbeitsbereich und vorhandene Shell-/Bento-Komponenten bleiben mögliche spätere Arbeitsfelder. Diese Liste ist keine Freigabe und wird erst nach gesonderter Owner-Auswahl und Abgrenzung ausführbar.

## Prüfstand (30.11.2026)
Bestanden: `tests.unit.test_project_dashboard` (7), `tests/integration/test_ecosystem_glide.py` (Tk, inkl. Quote, Wissensdokumente, Änderung bei offener Übersicht, Navigation), `tests/unit/test_i18n.py` (24). Nicht ausgeführt: Vollprüfung D51, Undo/Redo-Dashboard, Sichtnachweise.

## Dashboard-Nachlauf (01.12.2026)
Die aktuelle Projektübersicht prüft jetzt zusätzlich Aufgabenänderung und Aktualisierung nach globalem Undo/Redo. DE/EN-Funktionsbeschreibung und Systemregister V1.106 sind nachgeführt; genaue Befehle und Ergebnisse stehen im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#projektübersicht-dashboard-paket-01-nachlauf-01122026).

Offen bleiben menschliche Sicht-/Bedienabnahme und native Plattformmatrix. `07_Python-Versionen` wurde nur lesend geprüft und bleibt auf App 1.2.1 / System V1.103 / Bento 0.5.0; Lieferabgleich gehört in die freigegebene Produktionsrunde.

## Aufgaben- und Inline-Erfassung – Paket 02 (01.12.2026)

Die Inventur und die technische Abschlussrunde sind im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#aufgaben-und-inline-erfassung-paket-02-technische-abschlussrunde-01122026) dokumentiert. Die Pinnwand-Schnellerfassung nutzt den gemeinsamen Parser, den bestehenden Aufgabenmutationsweg und die getrennte Pinnwand-Undo-Historie. Die gezielten Regressionen für Inline, Entwürfe, Mutationen, Dashboard, Dokumentaufgaben, Lokalisierung und Systemregister sind bestanden. Aufgaben- und Kartenablage bleiben getrennte Transaktionen; ein Ablagefehler kann über die vorhandene Anheften-Aktion auf die gespeicherte Aufgabe wiederhergestellt werden. Ohne nutzbares Desktopfenster bleibt Paket 02 **teilweise umgesetzt**; die gemeinsame menschliche Abnahme für Paket 01 und 02 ist in der [Prüfliste](Glide_Manuelle_Pruefung.md#phase-iii--gemeinsame-abnahme-dashboard-pakete-01-und-02) beschrieben. `07_Python-Versionen` wurde nicht geändert. Paket 03 bleibt zurückgestellt.

## Startseitenauftrag Phase III

**Ausgang und Integration.** Der vorhandene, beim Abgleich saubere Produktworktree auf `e8177ab3` nahm den Schnitt auf. GitHub-`main` wurde auf `9ec8f323` bestätigt, der gemeinsame Vorfahr ist `514e67d6`. Der veröffentlichte Prerelease v1.2.1 verweist auf diesen Vorfahren. Separater Integrationsstand E07 `75ec9e4f27811ea0` aus `93bd1124`. Der historische Checkpoint ist kein Nachweis für die neue Startseite.

**Informationshierarchie.** „Ruhig“ umfasste Heute, Gismo, Woche, Zuletzt bearbeitet, Pinnwand-Vorschau, Zeichnungen, Galeriebilder und Angeheftet. Der neue Arbeitsüberblick priorisiert Heute und Schnellerfassung, dann Aktive Projekte und zeitliche bzw. Wissenszugänge. Im breiten Standard läuft die Woche in der rechten Bahn neben der Heute-Karte. Das Standardraster verwendet die bisherige Bandplanung. Eigene Reihenfolge, bisherige Größen und explizite Verbergungen bleiben erhalten. Die bestehenden Größenoptionen (eine Spalte, zwei Spalten, ganze Breite) genügen für diesen Schnitt. Freie Pixelgrößen oder eine zweite gespeicherte Layoutvariante erfordern eine eigene Inhaberentscheidung einschließlich Kompatibilitäts- und Resetvertrag.

| Priorität | Schlüssel, Bestand und Standard | Größe und Einsatz |
|---|---|---|
| A | `today`, `projects` (neu), `capture` (neu) | Heute und Projekte zweispaltig im Standard, Schnellerfassung kompakt. Heute nutzt Tagesplanung und echte Aufgabenaktionen. Projekte nutzt die gleiche Auswertung wie die vollständige Projektübersicht. Schnellerfassung öffnet das bestehende Formular oder die Listenerstellung. |
| B | `week`, `recent`, `pinned`, `knowledge` (neu) im Standard | Einspaltig. Fälligkeiten mit Kalenderzugang, zuletzt bearbeitete und angeheftete Originale, Seiten/Notizen/Dokumentenbibliothek. |
| B | `focus`, `calendar`, `overdue`, `progress`, `stats`, `ai` (neu) optional | Einspaltig. Einzelne Aufgabe, Kalendervorschau, Überfälliges, Tages-/Wochenfortschritt, Bestand, Prompt-/Kontextbibliothek. Das Auswahlprinzip unterdrückt die doppelte „Nächste Aufgabe“ in Heute. |
| C | `clock`, `welcome` optional | Bisherige Vollbreite, Uhr/Termin bzw. Begrüßung und Schnellzugriffe. Der separate Tagesziel-Zugang bleibt erhalten. |
| C | `mascot`, `impulse`, `filters` optional | Kompakte Zusatzkarten, Gismo, Impuls, angeheftete Filter. |
| C | `labels`, `templates`, `boards`, `boardpreview`, `drawings`, `gallery` optional | Einspaltig, Kennzahlen/Erstellung/Pinnwand oder direkte Medienvorschau. |

**Schichten und Daten.** `home_tiles` hält Auswahl und Standard. `home_dashboard` liefert die kurzlebigen Bestandsprojektionen. `home_task_tiles` rendert über Host-Callbacks. `project_dashboard` liefert echte Aufgabenprojektwerte und die priorisierte Vorschau. Glides bestehende Archiv-, Aufgabenart- und Navigationsregeln werden beim Projektzugang verwendet. Verweise aus Seiten oder alternative Navigationsorte erzeugen keine zweite Projektzuordnung. Fälligkeit, Bearbeitungstag und Zeitschätzung bleiben verschiedene Felder. Projekte ohne offene Aufgaben erscheinen weiter in der vollständigen Projektübersicht, soweit eine Aufgabenliste zugeordnet ist. Die Startseite schreibt über die vorhandenen Aktionen. Gemeinsame Farben, Suche und Kopfstruktur bleiben im bestehenden Host. Seitenleistenplacement, Drag-and-drop, Haupt-/Nebenansicht und Ordnertypen bleiben Zuständigkeit der App.

**Folgeprojekte.** Die E07A-/E07B-Aufträge spezifizieren produktive Übernahme, Daten-/Aktionsgrenzen, Katalog, Bediennachweise und Kompatibilität. Im eingesehenen STEPS-`main` (`8338ebc`) und Integrationsbranch `migrate_steps_glide_shell` (`f512111`) sowie im Chess-&-Chains-Integrationsbranch `feat/chess-and-chains-glide-ecosystem-integration` (`710c605`) wurde keine Python-Startseitenkomposition über `BentoGrid` oder `BentoLayoutPlanner` gefunden. Chess & Chains führt einen fachlichen Dashboard-Dialog im Integrationsbranch. Die drei künstlichen Referenzen im isolierten Bento-Host sind kein Produktivnachweis dieser Repos. Der [verbindliche Vertrag](../01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md#verbindlicher-startseitenvertrag) und das [Manifest](../01_Repository/Glide/GLIDE_INTEGRATION_MANIFEST.json) beschreiben die spätere gemeinsame Übernahme.

**Status und nächste Abnahme.** Der QA-Bericht enthält die lokale Prüfung und Sichtbelege. Der nächste separate Integrationsschnitt prüft Shell- und Bento-Herkunft gegen E07 und erfasst je Folgeprojekt die tatsächlich produktiven Karten. Für Glide folgen manuelle Abnahme, native Plattformmatrix und eingefrorener D51-Phasenlauf vor Versions- und Lieferwechsel. Offene Phase-III-Pakete bleiben im Register.
