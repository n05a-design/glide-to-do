# Glide – Arbeitsregeln

Produktarbeit auf dem festgelegten Framework-Stand fortsetzen. Für die Entwicklung gelten [Q1–Q5](docs/05_QA_TESTPLAN.md#produktentwicklung-und-prüfstufen) nach Risiko. Vollprüfungen bündeln, Pflichtgates erhalten.

Stand 30.12.2026 · Glide 1.4.5 (Entwicklungsstand; veröffentlicht ist die Vorabversion 1.4.1) · Glide-System V1.141.47 · Glide Bento 0.13.0 · Glide Shell 0.25.0 · Aufgabenformat 27

## Produktgrenzen

Glide ist eine lokale Desktop-Anwendung. Kernfunktionen müssen ohne Internet, Benutzerkonto oder Cloudservice funktionieren. Nutzerdaten bleiben außerhalb des Programm- und Installationsordners.

## Verbindliche Quellen

- Einstieg für jede neue Sitzung: `../../00_Arbeitsvorbereitung/Glide_Uebergabe.md` (Stand, Regeln, nächste Schritte)
- Aufgaben mit Status: `../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md`
- Entscheidungen D01–D124 (D124: strikte Versionstrennung und Archivierung von Marketing- und Grafik-Assets, `assets/marketing/<Major.Minor>/` vs. `Archiv/<Major.Minor>/`, keine losen Altdateien in `20_Grafik_Master/01_Logo/` oder `00_Arbeitsvorbereitung/`, erzwungen durch `ablagegroesse.py`; D123: Marketing Governance & Creative Refinement; D114: kategorisierte Einstellungsarchitektur mit Registry-Vertrag, Entwurf und Bento-Oberfläche; D113: gemeinsame Seitenleiste mit drei Zuständen, fester Einstellungs-Fußzeile und Scroll-Routing in der Shell; D112: Unified Header Card als Shell-Struktur und gemeinsame Kopf-/Werkzeugfläche, ohne Shell-Bento-Abhängigkeit; D111: Owner-Review Phase III, About-/Startseiten-/Navigation-/Aufgabenidentität; D110: Ecosystem-Roadmap E03–E08, Katalog, Symbole, Bento-Visualisierungen, Leistung, gemeinsamer Checkpoint; D109: Ecosystem-Konsolidierung E01, Begleitdateivertrag, Governance; D108: Sechs-Punkte-Griffachse; D107: Aufgabenformat 27 mit Kapitelankern und Navigationsort; D106: Shell-First-Vertrag mit Abhängigkeitsregeln, Entscheidungsreihenfolge für Agenten, Glide als Referenzprodukt und Migrationsprozess für bestehende Anwendungen; D105: Grundsätze der Master-Serie 27.11.2026 – Shell-First, Glide als Showcase, direkte Inline-Erfassung, Datensicherheit zuerst; D104: Versionierung je Komponente und gemeinsames Git-Tor nach Teil 13; D103: Verknüpfungen als Chip im Seitenkopf; D101: Gelb-Ausnahme 24 % im Dunkelmodus; D102: Werkzeugspalte und Radierer der Pixel-Werkstatt; D100: Glide Bento Box System 0.1.0 als wiederverwendbare Ebene B, Schichtenarchitektur Ebene A -> B -> C, `glide_bento` mit Tokens, Context, Specs, Layout-Planner, BentoCard und BentoGrid; D99: Glide Shell abgeschlossen mit Phasen 4/5, `command_history` und `app_host`; D97: Selbsttest, Demohost und Anleitung der Shell für Folgeprojekte; D96: Shell-Bausteine `window_geometry`, `system_appearance`, `redo_history` und englische Entwicklermeldungen der Shell; D95: Paket `glide_shell` und Demonstrationshost; D94: Shell-Restkopplung R1–R4 vor 1.0; D93: Release 1.0 Meilensteinschnitt; D92: Skill-Zentrierung, strikte Datenformatkopplung an Format 26 via `abdeckung.json`, `ki_ausgabe.py` und Vollprüfungs-Integrationssuite; D91: Agenten-Skill `glide-to-do` legt nur Importdokumente an, Reihenfolge K1 → K2 → K3 → K5; D86–D90: Shell-Trennung mit flachen Modulen und Importregel bis zum Paket `glide_shell` vor Paket 6, Fokusrückgabe durch die Shell, Reihenfolge 3c → Fokus → 4 → 5/6, Python-Prüfung am Anfang von `app.pyw`, Mac-Nachweis je Schnitt; D84/D85: einheitliche gefüllte Dreieckmarker und Nachabnahme 3.63.0; D81–D83: Überlastungsgründe im Entlastungsdialog, Meldung bei nicht erreichbarem Datenordner, verbindliche Gestaltungslehren aus der Marktanalyse; D78: Dreierpaket 3.54.0 mit Fundortübersicht WA-21, JSON Canvas 1.0 WA-07 und Sperrklinke 0/0; D77: Schriftwechsel auf DM Mono, DM Serif Display und Charis SIL; D74: Steps-Übernahmegrundlage, technische Systemfeatures und neutrale aktive Produkttexte; D75: Seitenleiste und Fensterkopf; D76: unabhängiges Schriftgewicht, Kopflogo und Themenfarben; D66–D69 und D71 Abnahme 07.11.: keine Systemelemente im Altstil, Neuerungen höchstens drei Versionen, Unterzeile neben dem Logo, Maximallängen mit Restzähler, Anhangsnamen höchstens 40 Zeichen, Ansichtstitel in Themenfarbe, Leistenauswahl als Knopf und Auswahlpfeil neben dem Text, Seitentitel nur im Kopf; D70 Bündelung als 3.50.6 nach unabhängigen Prüfungen und weiterer menschlicher Abnahme; D62 neue Logo-Master und Darkmode-Gelb, D49 als Auslegung mit Korrekturvorbehalt, D50 UI-/UX-Vorrang, D51 phasenweise Prüfung, D52–D54 zentrale Roadmap/Designgeltung/Integrationsbewertung/Pflege, D55 Auswahl E-U1 A/E-U2 A/E-U3 A), Auftrag und Arbeitsablauf: `docs/ARBEITSRICHTUNG.md`; neue Produktentscheidungen ab D84
- Appweiter Gestaltungsvertrag für jede neue oder angefasste Oberfläche: `docs/DESIGN_RICHTLINIEN.md` einschließlich Kontext-/Komponentenmatrix und Paketnachweis; Originalauftrag: `../../00_Arbeitsvorbereitung/Featurepaket_UI_UX/PROMPT.md`
- Produkt, Grenzen und Prinzipien: `docs/01_PRODUCT_CONSTRAINTS.md`
- Architektur, Performance-Regeln, Tk-Fallstricke: `docs/02_ARCHITECTURE.md`
- **System-und-Modulpflege (eigenständige Version):** `src/glide/README.md` (Glide-System) ist das einzige aktuelle vollständige Inventar von Modulen, Funktionen, Wiederverwendung, Testdateien und datierten QA-Risiken. Bei Modul-/Feature-/Teständerungen im selben Commit pflegen; `tests/tools/test_glide_system.py` läuft über die CI-Grundstufe.  Architektur-/Paketierungsdokumente dürfen keine zweite vollständige Modulbestandsliste führen. Die **Systemversion** steht allein in `GLIDE_SYSTEM_VERSION` (Start: V1.0, unabhängig von `VERSION`); jede inhaltliche Katalogänderung hebt sie nach den Regeln und dem Versionsverlauf in `src/glide/README.md` an und pflegt den Versionsverlauf im selben Commit.
- Verhalten der Funktionen: `docs/20_FUNKTIONEN.md`
- QA: `docs/05_QA_TESTPLAN.md`, geprüfter Stand und was ungeprüft blieb: `docs/07_QA_BERICHT.md`
- Übergreifender Dokumentabgleich: [Pflegematrix](docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge). Für jede Änderung führende Quelle und betroffene Folgeaspekte prüfen; Architektur-Istzustand, Systembestand und [Shell-Zielbild](docs/GLIDE_SHELL_FRAMEWORK_KONZEPT.md) getrennt pflegen.
- Daten und Backups: `docs/06_DATA_BACKUP_MIGRATION.md`
- Release, Lizenz, Signierung, Store: `docs/10_VEROEFFENTLICHUNG.md`
- Aktuelle Version: `VERSION` und die dazu passende Konstante in `src/glide/app.pyw`
- Produkt- und Plattformidentitäten: `docs/decisions/PRODUCT_IDENTITY.md`
- Wann Gruppe, wann Ordner, wann Zwischenüberschrift: `docs/decisions/GRUPPE_ORDNER_UEBERSCHRIFT.md`
- Betriebszustände und Grenzen der Erinnerungszustellung: `docs/decisions/SYSTEMBENACHRICHTIGUNGEN.md`
- Pflegewerkzeuge für Versionswechsel, Abgleich nach `07_Python-Versionen` und Kürzen der Ablage: `scripts/pflege/`

D58 (02.11.2026): 3.50.0 heißt „Erster öffentlicher Stand“ (intern „öffentliche erste Beta“); Commit und Push für den Abschluss sind autorisiert. Screenreader-Abnahme bis Bedarf zurückgestellt, menschliche Prüfung nach dem technischen Abschluss. Aktuelle Statusachsen in Plan §21.43 und im Betanachweis.

D74 (08.11.2026) ersetzt diese Bezeichnungen für aktive Produkttexte. Die historische D58-Entscheidung und ihre Prüfnachweise bleiben erhalten. Für neue Projekte das Glide-System samt Übernahmevertrag verwenden; Steps wurde noch nicht angelegt. Historische QA im laufenden Audit nicht kürzen; konkret geschützten Bestand und Bewahrungsnachtrag beachten.

## Entwicklungsregeln

### 10-Punkte-Prüfung vor jeder Feature-Entwicklung (verbindlich für alle Agenten)

Vor der Konzeption oder Implementierung einer neuen oder angefassten Funktion muss jeder Agent (Antigravity, Codex, Copilot, Claude Code, Gemini CLI) folgende zehn Fragen verbindlich prüfen:

1. **Existiert die Funktion bereits?** Codebase und `docs/20_FUNKTIONEN.md` prüfen, ob das Verhalten bereits vorhanden ist.
2. **Existiert eine ähnliche Funktion?** Verwandte Module und Interaktionsmuster untersuchen, um Doppelstrukturen zu vermeiden.
3. **Gibt es eine passende Roadmap-ID?** Eintrag im `Glide_Entwicklungsplan.md` prüfen (z. B. WA-xx, L1–L5, Bento-Tickets).
4. **Gibt es eine gültige Inhaberentscheidung?** `docs/ARBEITSRICHTUNG.md` (D01–D124) und `docs/decisions/POST_RELEASE_ENTSCHEIDUNGSVORLAGEN.md` (M01–M15) konsultieren.
5. **Wurde die Funktion früher abgelehnt oder zurückgestellt?** Produktgrenzen (`docs/01_PRODUCT_CONSTRAINTS.md`) und abgelehnte Entwürfe prüfen (z. B. kein Cloud-Sync, keine mobile Begleit-App).
6. **Wird sie gerade durch einen anderen Agenten bearbeitet?** Aktuelle Übergabe (`../../00_Arbeitsvorbereitung/Glide_Uebergabe.md`), den gemeinsamen Remote-Entwicklungsbranch, OneDrive-Ablage und offene Branches/PRs prüfen.
7. **Gehört sie zur Fachanwendung, zu Bento oder zur Shell?** Allgemeine Fragen beantwortet zuerst der [Shell-First-Vertrag](src/glide/glide_shell/DESIGN_RICHTLINIEN.md#5-shell-first-vertrag-d105-d106) (D106) mit seiner Entscheidungsreihenfolge; eine neue allgemeine Komponente bekommt einen Galerie-Eintrag (`shell_entries`/`bento_entries`, `component_gallery.GLIDE_USAGE`), und `python -m glide_shell.conformance src/glide` bleibt „conform“. Schichtenarchitektur respektieren: Fachanwendung (Ebene A), UI-Komposition Bento (`glide_bento`, Ebene B) oder Framework-Shell (`glide_shell`, Ebene C, absolut fachlogikfrei).
8. **Welche Dokumente sind führend?** Pflegematrix in `docs/DOKUMENTENPFLEGE.md` beachten; kanonische Quellen pflegen, keine Parallelregister aufbauen.
9. **Welche Datenformatfolgen entstehen?** Prüfen, ob Aufgabenformat 27, Austauschformat 2, Begleitdateien (`ai_workspace.json`, `symbol_library.json`, Eingabeentwürfe) oder Einstellungen betroffen sind; Formatversionen nur mit Migration und Tests anheben.
10. **Welche Freigabe ist erforderlich?** Inhabervorbehalt (I1–I14), Sichtabnahme, automatisierte CI-Matrix und Standprüfung beachten.

### Allgemeine Entwicklungsregeln

1. Vor Produktionsänderungen eine passende bestehende Baselineprüfung ausführen und Nutzerdatenpfade prüfen. Dokumentations-/Prüfwerkzeugnachläufe nach `docs/ARBEITSRICHTUNG.md` behandeln; unveränderte App-Version erhalten.
2. Bestehende Funktionen, Nutzerdaten und Migrationen bewahren.
3. Datenformatänderungen nur mit eigener Migration, Sicherung und Tests vornehmen. Eine neue Listen- oder Ordnerart ist eine Datenformatänderung und hebt `DATA_SCHEMA_VERSION` – nur so öffnet eine ältere Fassung den Bestand schreibgeschützt, statt ihn zu überschreiben (29.09.2026).
4. Keine neue Laufzeitabhängigkeit ohne dokumentierte Entscheidung einführen.
5. Tests dürfen niemals den echten Nutzerdatenordner verwenden. Die Isolierung läuft über die Umgebungsvariable `GLIDE_DATA_DIR`; `%APPDATA%` allein wirkt nur unter Windows und würde unter macOS und Linux die echten Daten treffen.
6. Änderungen in `CHANGELOG.md` und den nach der [Pflegematrix](docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) betroffenen Fachquellen festhalten. Einstiege verlinken die Quelle; vollständige Bestands-/Statuslisten nicht duplizieren.
   Öffentliche Benutzer-, Community-, Wiki-, Issue-, PR-, Release- und Benutzerhandbuchtexte benötigen bei neuen oder angefassten Bereichen eine DE/EN-Wirkungsprüfung. Eine YAML- oder PR-Vorlage allein gilt nicht als aktive Wiki-, Project-, Discussion-, Funding-, Tag- oder Release-Funktion. Externe Konten, Funding, Wiki-Inhalte, Projects, Diskussionseinstellungen, Tags und Releases bleiben Inhaberaktionen, sofern keine ausdrückliche technische Autorisierung vorliegt.
7. Signing-Secrets, Zertifikate, Schlüssel, Tokens und Recovery-Codes niemals einchecken.
8. Änderungen an Punkten laufen durch `item_change`, an Listen und Ordnern durch `sidebar_change`; Umbauaktionen zusätzlich unter `guarded_structural_change`. Modale Dialoge ausschließlich über `run_modal`.
9. Oberflächensymbole ausschließlich als Textzeichen aus der Tabelle `ICONS`. Der Integrationstest erzwingt das. Ausnahmen sind das Logo als Bild aus `resources/logo` (`logo.py`, seit 29.09.2026) und die ausdrücklich beauftragten einheitlichen gefüllten Dreieckmarker (D84, 15.11.2026): `TriangleLabel`/`GlideTreeview` zeichnen sie aus `symbol_policy.triangle_pixels`, ohne externe Bilddatei oder Laufzeitabhängigkeit.
10. Aktuelle Dokumente an ihrer verbindlichen Quelle fortschreiben: ein Thema, ein Dokument. Seit dem Auftrag vom 03.10.2026 werden doppelte und überholte Dokumente zusammengeführt und gelöscht statt archiviert oder mit `_Z` markiert; Git trägt die Historie. Neue Funktionen bekommen einen Abschnitt in `docs/20_FUNKTIONEN.md`, keine eigene Vertragsdatei. Archive und Nachweise nur der sieben neuesten Versionen (`scripts/pflege/ablage_kuerzen.py`). Siehe `docs/DOKUMENTENPFLEGE.md`.

11. Aufgabenstatus, nächste Schritte, Entscheidungen und Prüfgrenzen nach der zentralen [Abgleichregel](docs/DOKUMENTENPFLEGE.md#abgleich-ohne-doppelte-pflege) verfolgen. Der Entwicklungsplan führt Aufgaben, die Arbeitsrichtung Entscheidungen, der QA-Bericht Prüfstände; die Übergabe verweist darauf. Aktuelle Versionszeilen allein reichen nicht.
12. Caches nach stabilen IDs und Host-Lebensdauer führen, vollständig invalidieren; Undo kann Objekte ersetzen. Ersetzte Bindungen/after-Aufträge freigeben. Keine verschachtelten `update()`/`update_idletasks()` in selbstauslösenden Rückrufen. Details und Abnahme in `docs/ARBEITSRICHTUNG.md`.

13. Nach D17 entsteht neue oder angefasste Fachlogik als Tk-freies Modul mit eigenen Unit-Tests; bestehende UI- und Mutationseinstiege bleiben erhalten. Seit D09 ist die Git-Arbeitskopie des gesamten Projektordners maßgeblich.

14. Jede Entwicklungsrunde führt den vorhandenen `Glide_Entwicklungsplan.md` fort (aktueller Roadmap-Abgleich §21): Entscheidung/Auftrag und Implementierung/Prüfung/Lieferung/Menschenabnahme trennen, Restumfang und passende Belege nennen. Vor UI-Arbeit betroffene Designkontexte/Rollen festlegen, nachher echte Bedien-/Geometrie-/Sichtbelege bzw. offene native Grenzen dokumentieren. Neue Integrationsoptionen bleiben bis zur konkreten Auswahl Vorschläge; kein Hintergrundjob entscheidet Features oder pusht eigenständig.

15. **Referenzprüfpflicht:** Bevor eine Datei, Klasse, Methode, Funktion, Datenstruktur, Testkennung oder ein Modulname als vorhandene Implementierung in Dokumenten, Kommentaren oder Strategie-Papieren genannt wird, muss ihre tatsächliche Existenz anhand des Quellcodes des Repositorys geprüft werden (z. B. `git grep`, `find`, tatsächlicher Datei-Inhalt). Nicht existierende Bezeichner dürfen nicht als vorhanden dokumentiert werden.

### Versionierung je Komponente (D104)

Inhaberentscheidung 27.11.2026: Wer ein System wesentlich weiterentwickelt, schreibt auch dessen Version fort. Ein System darf nicht unter einer überholten Versionsnummer weiterlaufen. Jede Komponente folgt ihrem eigenen, bereits bestehenden Vertrag; dieser Abschnitt bündelt nur, wo er steht:

| Komponente | Führender Wert | Vertrag und Werkzeug |
|---|---|---|
| Glide-App | `VERSION` = `APP_VERSION` in `src/glide/app.pyw` | Produktionsrunde nach `scripts/pflege/README.md` mit `versionswechsel.py`, eingefrorene Vollprüfung (D51), `abgleich_07.py` |
| Glide-System (Register) | `GLIDE_SYSTEM_VERSION` | [Versionsschema im Register](src/glide/README.md#versionsverlauf-des-glide-systems): jede inhaltliche Katalogänderung im selben Commit |
| Glide Shell | `SHELL_VERSION` in `glide_shell/__init__.py` | Shell-Konzept, Anleitung DE/EN, `SHELL_MANIFEST.json` über `shell_uebernehmen.py` |
| Glide Bento | `BENTO_VERSION` in `glide_bento/__init__.py` | Bento-Konzept und Designvertrag; Selbsttest und T341–T344 |
| Aufgabenformat, Austausch-, Vorlagen-, Einstellungsformat | `DATA_SCHEMA_VERSION`, `EXCHANGE_FORMAT_VERSION`, `TEMPLATE_FORMAT_VERSION`, `SETTINGS_VERSION` in `app.pyw` | [Daten und Migration](docs/06_DATA_BACKUP_MIGRATION.md); nur bei geändertem persistentem Vertrag |
| Agenten-Skill `glide-to-do` | `metadata.version` in `skills/glide-to-do/SKILL.md`; geprüfte App-Fassung `metadata.glide-version` = `GLIDE_VERSION` im Skript | Pflegematrix, `test_agenten_skill.py` |
| Vorlagenkatalog | Inhalt von `resources/templates/*.glidetemplates` (keine eigene Katalogversion, Format über `format_version`) | `vorlagen_l4.py`, `vorlagen_englisch.py`; Änderung ist Feature-/Registeränderung |

Regeln:

1. **Bedeutung entscheidet:** Patch für kompatible Korrekturen, Minor für neue kompatible Funktionen oder Bausteine, Major für inkompatible öffentliche Schnittstellen oder Grundverträge. Das Systemregister behält sein eigenes Schema (V1.x.y). Shell und Bento sind vor 1.0: ein inkompatibler Schnitt hebt dort die Minor-Stelle und nennt die Migration.
2. **Nur Geändertes hebt:** Unveränderte Komponenten behalten ihre Version, auch wenn eine andere springt. Keine pauschale Angleichung, keine Sprünge ohne Begründung.
3. **Datenformate besonders schützen:** Ein Formatwechsel nur bei geändertem persistentem Vertrag, mit dokumentierter Schemaänderung, Kompatibilitätsanalyse, Migration, Sicherung davor, Integritätsprüfung, Rundlauftests mit künstlichen Daten, sicherem Rückweg und Inhaberfreigabe. Zusammengehörige Änderungen in einem gemeinsamen Formatwechsel bündeln; nie wegen einheitlicher Nummern.
4. **Stufen auseinanderhalten:** Entwicklungsziel, Kandidat (Quellstand mit gehobener Konstante, noch ohne eingefrorene Vollprüfung), freigegebener Stand (Vollprüfung grün), gelieferter Stand (`07_Python-Versionen`, Pakete mit SHA-256) und veröffentlichter Release (Tag, GitHub-Release mit Dateien) getrennt benennen. Ein Versionsname im Dokument ist kein Nachweis des technischen Wechsels.
5. **App-Version erst in der Produktionsrunde:** Die App-Konstante hebt `versionswechsel.py` am Ende einer D51-Phase; bis dahin heißt der Stand „Entwicklungsstand nach X, Kandidat Y“. Registerversion, Shell, Bento und Skill heben im selben Commit wie ihre Änderung.
6. **Konsistenz prüfen:** Bei jedem Wechsel Konstante, Versionsdatei, Register, Manifeste, Anleitungen, CHANGELOG, Plan, Funktionen, QA, Agenten-Einstiege und Skills, Pakete, Tests und die Anzeige in der App abgleichen. Datierte Prüfberichte und Belege nie umetikettieren.
7. **Kompatibilität festhalten:** Welche Shell und welches Bento Glide nutzt und welche Shell Bento voraussetzt, steht in der [Framework-Kompatibilität](src/glide/README.md#framework-kompatibilität-glide-shell-bento).
8. **Lokal ist nicht veröffentlicht:** Ein lokaler Versionswechsel ist kein Push, Tag, Release oder Paket. Diese bleiben eigene Freigaben.

Die laufende Versionsmatrix je Arbeitsschnitt führt der [Entwicklungsplan](../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#47-master-serie-in-13-teilen-ab-27112026).

### Framework-Governance (D109)

Glide ist kanonische Quelle von `glide_shell` und `glide_bento`. Folgeprojekte übernehmen nur aus einem Checkpoint (`scripts/pflege/framework_checkpoint.py`); Änderungen an STEPS oder Chess & Chains gehören nie in einen Glide-Auftrag. Schichtgrenzen und Rückmeldevertrag: [Entwicklungsplan §4.8.2](../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#482-governance-und-rückmeldevertrag).

### Abschluss eines Teilauftrags

Jeder Teilauftrag einer beauftragten Serie (zurzeit [Master-Serie](../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md#47-master-serie-in-13-teilen-ab-27112026)) endet mit der nachfolgenden verbindlichen Abschlussprüfung.

### Abschluss eines Entwicklungsauftrags (dauerhafte 22-Punkte-Regel)

Eine Änderung ist erst vollständig bearbeitet, wenn sämtliche tatsächlich betroffenen Aspekte konsistent gepflegt wurden:

1. **Anforderungen:** Soll-Umfang, Akzeptanzkriterien und Abgrenzungen gegen den Auftrag abgeglichen.
2. **Implementierung:** Quellcode, Modulgrenzen (D17/WA-50) und öffentliche Schnittstellen vollständig.
3. **Architektur:** Schichtenmodell (App / Bento / Shell), Importregeln und Konformität gewahrt.
4. **Designsystem:** [Design Richtlinien](docs/DESIGN_RICHTLINIEN.md) (P1–P6, B-Regeln, Kontrast, Fokus) und Gestaltungsregister eingehalten.
5. **Tests:** Passende Unit-, Integrations- und Werkzeugtests sowie Defektgegenproben ausgeführt.
6. **Regressionen:** Bestehende Suiten und bekannte Fehlerbilder gegen den geänderten Stand geprüft.
7. **Datenintegrität:** Speicherpfade (`GLIDE_DATA_DIR`), Migrationen, Sicherung und Formatgrenzen geschützt.
8. **Versionierung:** Eigenständige Versionen gemäß D104 (App, Shell, Bento, Katalog, Skill, Formate) konsistent.
9. **Systemregister:** `GLIDE_SYSTEM_VERSION` und `src/glide/README.md` (Module, Features, Pakete, Risiken, Tests) im selben Commit gepflegt.
10. **Dokumentation:** Führende Quellen nach der [Pflegematrix](docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) in beide Richtungen (Code ↔ Doku) abgeglichen.
11. **Benutzerhandbücher DE/EN:** `docs/20_FUNKTIONEN.md` und `docs/user-guide/` (DE/EN-Parität T299) nachgeführt.
12. **Agent-Skills und Entwickler-Skills:** `skills/glide-to-do/` (`abdeckung.json`, T321/T323) sowie `.agents/skills/` und `.claude/skills/` synchron.
13. **Manifeste:** `SHELL_MANIFEST.json`, `BENTO_MANIFEST.json`, `ECOSYSTEM_CATALOG.json`, Paket- und Lizenzmanifeste aktuell.
14. **Ressourcen:** Logos, Markenressourcen, Schriften, Lokalisierungen (`de.json`/`en.json`), Vorlagen und Lizenznachweise vollständig; Marketing- und Grafik-Assets nach D124 getrennt (`assets/marketing/<Major.Minor>/` vs. `Archiv/<Major.Minor>/`).
15. **Projektablage:** Keine Dubletten, Synchronisationskopien, privaten Pfade, losen Alt-Assets (D124) oder unzulässigen Archive (`ablagegroesse.py`, `ablage_kuerzen.py`, `ci_grundstufe.py`).
16. **Entwicklungsplanung:** `Glide_Entwicklungsplan.md` mit aktuellem Status, Restumfang und Nachweisen fortgeschrieben.
17. **Entscheidungsregister:** Verbindliche Entscheidungen in `docs/ARBEITSRICHTUNG.md` (D01–D124) erhalten und bei Bedarf ergänzt.
18. **CHANGELOG:** `CHANGELOG.md` mit tatsächlichem Nutzer-/Entwicklungsumfang unter dem richtigen Stand nachgeführt.
19. **Qualitätssicherung:** `docs/07_QA_BERICHT.md` mit Plattform-, Commit- und Prüfgrenzen ehrlich protokolliert (lokal vs. CI getrennt).
20. **Übergabedokumentation:** `Glide_Uebergabe.md` sofort nutzbar und frei von veralteten aktiven Arbeitsanweisungen.
21. **Sicherung (Cross-Agent Development Synchronisation):** Lokale Sicherung vor/nach größeren Schritten sowie geschützte Bestände gewahrt; nach jedem fachlich abgeschlossenen und lokal qualifizierten Entwicklungsschnitt sind Git-Commit, Aktualisierung der OneDrive-Projektablage (inkl. privater Rohprotokolle, Bundles, Patches, Prüfbilder) und regulärer GitHub-Push auf den gemeinsamen Entwicklungsbranch (ohne Force-Push) verpflichtend. Unfertige Arbeit lokal/in OneDrive sichern, aber nicht als integrationsreif kennzeichnen; keine Geheimnisse oder echten Nutzerdaten veröffentlichen.
22. **Git- und Lieferstatus:** Commit-, Branch-, Remote-Head-, PR-, `07_Python-Versionen`-, Paket- und Release-Status sauber getrennt; keine unerlaubten Git-Aktionen, keine unnötigen neuen Remote-Branches.

Nicht anwendbare Punkte sind im Abschlussbericht ausdrücklich **mit Begründung** zu kennzeichnen; Ungeprüftes darf niemals als verifiziert ausgewiesen werden.

## Prüfphasen

D51 bündelt mehrere zusammenhängende Pakete in einer Phase: gezielte Unit-/Bereichsprüfungen während der Arbeit, Versionswechsel, eingefrorene Vollprüfung, native Matrix und Lieferung am Phasenende. Die vorgeschlagenen Phasen und E-P1–E-P5 sind noch nicht als Gesamtumfang bestätigt; D17/D42/D43 und Datenformat-Tore gelten weiter.

Prüfstufen der CI und Rolle des Branches `entwicklung`: [Arbeitsrichtung](docs/ARBEITSRICHTUNG.md#prüfstufen-und-arbeitsbranch-inhaberentscheidung-24122026).

## Abschlusskriterium

Eine Änderung ist erst fertig, wenn Syntaxprüfung und passende automatisierte Tests grün sind, die Versionsangaben konsistent sind und verbleibende manuelle Prüfungen ausdrücklich genannt werden. Für den Inhaber ist sie erst angekommen, wenn `07_Python-Versionen` und die eigenständigen Windows-/Mac-Pakete einschließlich `build/macos/Glide.app` den geprüften Stand tragen (SHA-256 und native Bau-/Start-/Signaturnachweise). Python-Abgleich: `scripts/pflege/abgleich_07.py`; eigenständige Pakete: `packaging/paket/baue_paket.py`, für Mac auch `packaging/paket/baue_und_pruefe_macos.sh` bzw. der native GitHub-Workflow. `packaging/macos/baue_app.py` erzeugt ausschließlich eine Vorstufe mit externem Python: eigenes Ziel wie `build/macos-vorstufe`, niemals damit ein eigenständiges Paket unter `build/macos` überschreiben. Auf Windows bleiben Mac-NT-Linkziele eine Inspektionskopie; native Weitergabe über das unveränderte geprüfte TAR.
