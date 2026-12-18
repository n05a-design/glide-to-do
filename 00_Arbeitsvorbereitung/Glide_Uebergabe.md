# Glide – Übergabe an eine neue Sitzung

## G6.2 Workspace- und Seitenleistenintegration – Variante B + R09 (18.12.2026)

Branch `codex/glide-14-g62-workspace-integration`, Ausgangsbasis Main `e7705836da4f6c498dc06f62cb2abb14f4f15f75` (Tree `338b12c8f09b9bfb5dffb3fe68cd0fb7e7354380`, PR #262 gemergt), Zwischenstand Variante B `a18e9c230b0f1bf25000d15cb305f237c547f52c`.
Finaler Abschluss gemäß Inhaberfreigabe für Variante B (D113-Kopf-Bereinigung auf Basis von `a2a08302`) einschließlich R09-Menüvertragskorrektur:
- **Glide Shell 0.21.1 & Glide Bento 0.10.2 (`0` Python-Diff):** Unverändert gegenüber `a2a08302`. `WorkspaceHost` (`glide_shell/workspaces.py`, rückwärtskompatibel ab `0.6.2`) liefert die gemeinsame Seitenleiste mit `navigation_factory`, `show_actionbar=False`, `show_status=False`, flacherem `host.area`-Aufbau, `set_labels()`, `set_sidebar_suppressed()`, `_nav_state`-Wiederherstellung, transaktionalem `set_sidebar_state()` und bindtag-konformem `ScrollRouter`.
- **Glide Adapter (`src/glide/sidebar_host.py`, M163) & produktive Integration (`src/glide/app.pyw`):**
  - `ListApp.settings_button` und `ui.create_ui.settings_design_profile_and` (`de.json`/`en.json`) wurden gemäß D113 und Inhaberfreigabe (Variante B) entfernt; `pack_header_controls()` richtet den jeweils ersten sichtbaren Kopfknopf bündig an der rechten Flucht aus. Der R08-Dreifachumschalter (`sidebar_toggle_button`) bleibt unverändert.
  - Verbleibende Einstellungszugänge vollständig erhalten und erweitert: feste Seitenleisten-Fußzeile (erweitert mit Beschriftung, kompakt als Zahnrad mit Hinweis) samt `core_accessibility`-Bindung über `_sync_settings_button_accessibility()` in `sidebar_host.py`, Anwendungsmenü (`Bearbeiten › Einstellungen`), macOS-App-Menü (`::tk::mac::ShowPreferences`), globales Kürzel `Cmd/Strg+,` (`<Command-comma>`/`<Control-comma>` inkl. Anzeige im Menü und Tastenkürzeldialog), Überlaufmenü bei schmalem Kopf sowie Aktionsauswahl im Hauptfenster-Kompaktmodus.
  - **R09-Korrektur (`home_more_actions()`):** In `a18e9c23` war beim Startseiten-„Weitere“-Menüeintrag `Einstellungen` ein drittes Element `self.accel(",")` verblieben, was in `show_home_more_menu()` zum `ValueError: too many values to unpack (expected 2, got 3)` führte. Ausschließlich dieses Element wurde entfernt; `home_more_actions()` liefert wieder strikt Zweier-Tupel (`menubar_structure()`, `Cmd/Strg+,` und `::tk::mac::ShowPreferences` unverändert).
- **D113-Kopfprüfung (Ausnahme geschlossen):** In `header_controls` befindet sich weder ein separater Theme-Schalter noch ein redundanter Kopf-Einstellungsknopf; die bisher dokumentierte D113-Ausnahme ist geschlossen.
- **Qualifizierung & M1-Status:** Die fünf Main-Workflows auf `e7705836` sind abgeschlossen (`success`); `test_g62_workspace_integration.py` (`T407`, `22/22` inkl. `test_17` und `test_18` für R09 auf dem realen Startseitenmenü in DE/EN), `test_features325.py` (explizite Zweier-Tupel-Verbraucherprüfung), UI-Suiten, vollständige native Aqua-Prüfung und strenge CI-Grundstufe dokumentiert im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md).

System V1.138.3, Glide 1.3.1, Glide Shell 0.21.1, Glide Bento 0.10.2 (Mindest-Shell 0.19.1), Formate 27/2/2/2 unverändert.
Nächste Schritte:
1. Remote-Plattformmatrix (Linux, Windows, macOS) auf GitHub nach Push-Freigabe sowie erneute Sichtabnahme des finalen G6.2-Kandidaten (Variante B).
2. Danach G6.4 Produktidentität & G6.5 Lizenzdarstellung gemäß Entwicklungsplan (ohne eigenmächtige Änderung von App-Version oder Consumer-Pins).

Führende Nachweise: [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und [G6-Matrix](Glide_G6_Integrationsmatrix_und_Plan.md#g62-seitenleisten--und-workspace-integration-d113).

### Vorheriger Zwischenstand (Variante A, 17.12.2026)

## Aktueller D104-Integrationsstand (16.12.2026, historisch auf `main` integriert)

Branch `codex/d104-runtime-31411-integration`,
Commit `74e5bad16023462d87bf039781932b0890265ca3` (Tree `a2140123913dd558ed44c381c3b3ad86be4b687b`), Basis `main` `d34e193b`.
Native CPython-3.14.11-Qualifizierung, Signalregression, Runtime-Vertragstests,
Register-/Lieferabgleich, CI-Grundstufe und native Checkpoint-Nachprüfung bestanden.

System V1.135, Glide 1.3.1, Glide Shell 0.19.1,
Glide Bento 0.10.2. Formate 27/2/2/2 unverändert.
Commitgebundener lokaler Entwicklungscheckpoint `fca4b1ef8272e4600a3313c2050a4c318d7e9181c963d8464e291ed6b5c0d2b6` (nicht freigegebener Consumer-Pin) sowie lokale und OneDrive-Sicherung (`D104-Integration-74e5bad16023462d87bf039781932b0890265ca3`, lokal SHA-256 9/9 verifiziert, Cloud-Synchronisation technisch unbestätigt) liegen vor; lokale Dokumentations-, Skill- und Integritätskonsolidierung abgeschlossen.

Nächste Schritte:
1. Prüfung und Commit dieses lokalen Konsolidierungsstands auf `codex/d104-runtime-31411-integration`.
2. Vollständige native macOS-3.14.11-/Aqua-Qualifizierung und (nach Push-Freigabe) Remote-CI-Vollmatrix.
3. Sichtabnahme und Inhaberfreigabe vor jeder Consumer-Übernahme (STEPS / Chess & Chains).
4. Separater Paketierungs- und Lizenzauftrag für den offiziellen macOS-CI-Installer (CPython `3.14.5` → `3.14.11`).

Führende Nachweise und Grenzen:
[QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#lokale-konsolidierungs--und-integritätsprüfung-16122026) und [D104 Runtime-Integration](../01_Repository/Glide/docs/07_QA_BERICHT.md#d104-runtime-integration-16122026).
Weitere Reihenfolge: Entwicklungsplan M1–M7.
Ältere Einträge dokumentieren historische Zwischenstände.

## FW09/Ecosystem – lokaler D104-Kandidat (15.12.2026)

D104: Unterzeilentexte der gemeinsamen Kopfkarte verwenden die Kartenfarbe; synthetische Pinnwand-Tastaturereignisse setzen ein aktives Testfenster voraus. Produktivlogik der Pinnwand unverändert. Neue native Gegenproben und offizielle Vollqualifizierung offen.

Nächster Schritt: Lieferabgleich und Vollqualifizierung des neuen Kandidaten, danach gemeinsames Git-Tor und erst nach Freigabe Consumer-Übernahme. Die Rot-/Grün-Nachweise und offenen Gates stehen im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md).

Glide Shell 0.19.1, Glide Bento 0.10.2 (Mindest-Shell 0.19.1), System V1.134.2, Softwarekatalog 2026.12.15. App 1.3.1 und persistente Formate 27/2/2/2 bleiben unverändert. Statische Aktionsbeschriftungen ohne Auslassungspunkte; funktionale Kürzung und Benutzerdaten bleiben geschützt. Fensterwegtest mit expliziter Menüinventur und direkter Ordneranlage; Bento-Lifecycle-Korrektur lokal gezielt qualifiziert. Neu versionierter Gesamtstand noch nicht vollqualifiziert. Entwicklungsstand, kein freigegebener Pin. Git-Blob-Checkpoint, volle CI, Owner-Freigabe und getrennte Host-Übernahmen bleiben erforderlich.

D104 CI-Nachlauf (15.12.2026), PR #261: Grundstufe auf `556e7e2b` ([Push-Lauf 49529134743](https://github.com/n05a-design/glide-to-do/actions/runs/49529134743)) scheiterte in T352 an der alten Satzzeichenregel. Dialog-Aktionskennungen bleiben unverändert und werden unabhängig geprüft; letzter statischer Galerie-Leertext DE/EN und Lieferkopie angepasst. Lokale Rot-Gegenprobe reproduziert, gezielte Grünprüfung 15/15. Framework-Paketbytes, Schnittstellen, Produkt- und Formatversionen unverändert; Korrektur im noch ungeprüften D104-Entwicklungsschnitt. Erneute GitHub-Vollmatrix, neuer commitgebundener Checkpoint und Inhaberfreigabe offen.

D104 CI-Nachlauf (15.12.2026), PR #261: Vollprüfung auf `5318c4df` ([Lauf 49530390926](https://github.com/n05a-design/glide-to-do/actions/runs/49530390926)) scheiterte auf Linux und Windows in T163 bei `Umbenennen not in folder_menu_labels`. Bereits vor D104 waren Inline-Umbenennen und der gemeinsame Bearbeiten-Dialog getrennte Wege; die frühere Negativprüfung auf „Umbenennen …“ durfte durch die Textbereinigung nicht zur Negativprüfung auf den existierenden Inline-Befehl werden. Der neue Test prüft Anzahl, Aktivierbarkeit und Dispatch für Ordner und Listen getrennt vom Bearbeiten-Dialog. Bestehende native Inline-Editor- und Dialogprüfungen bleiben erhalten. Nur Test und Dokumentation geändert; keine neue lokale native Prüfung, erneute GitHub-Vollmatrix, Checkpoint und Freigabe offen.

## FW09 – Feld- und Flächennorm, erster gemeinsamer Schnitt (14.12.2026)

Owner-Nachtrag: Standard-Einzeilenfelder verwenden eine gemeinsame Mindesthöhe 42 px (mit Schriftwachstum), 12 px Textinnenrand und Host-Feldkontur/Fokus. Kompakte Galerie (34 px) und bestehende Hauptwerkzeuge (38 px) bleiben gesonderte Dichtestufen. Formular-Entries/Spinboxes und reguläre Glide-Auswahlfelder nutzen den gemeinsamen Höhenvertrag; Suchfeld in Settings und Host-Editoren erhalten eine gepolsterte Rahmenfläche. Windows-Menüleiste nutzt die Kartenfarbe ihrer Kopfzeile statt der Fensterfarbe. Feste Settings-Aktionskarte nutzt den regulären Karteninnenrand; Scrollbereiche bleiben bei passendem Inhalt am Ursprung und scrollen nur bei echtem Überlauf. Bisherige Karten- und Galerieprüfungen bleiben wirksam. Statische appweite Aufrufstelleninventur liegt im lokalen Nachweis UI_CONTROL_INVENTORY.json/.csv. Nicht migrierte Sonder-/Altaufrufe und native Mehrzeilenfelder sind keine freigegebene Vollabnahme. Gezielte Regression, danach Sichtprüfung, Restmigration, D104-Versionspflege und Vollmatrix; keine Freigabe/Verbraucherpinnung.

## Visueller FW09-Nachtrag – Einstellungen (14.12.2026)

Owner-Sichtprüfung: Galerie-Filterhöhe und Zentrierung abgenommen; Einstellungen mit linker Suchbeschriftung, Kopf-/Kategorie-/Suchergebnis-/Aktionskarten, mehr Luft am Formularende und Host-Farbrollen nachgearbeitet. Kartenabstandstokens bleiben unverändert; die letzte Formularzeile erhält den vorhandenen kompakten Abstand. Auswahl nutzt die Host-Rollen selection/selection_text, Eingabefokus und Feldkontur nutzen Host-Rollen mit neutralem Fallback. Native Dialog-Chrome, Seitenleisten- und Host-Seitenvertrag bleiben erhalten. Die neue Geometrie, Theme-/Sprachwechsel, Einstellungs-Host und unveränderte Galerie wurden lokal geprüft; erneute Sichtabnahme, D104-Versionspflege, Vollmatrix, neuer Checkpoint und Übernahme bleiben offen.

## UI-Nachtrag – Suchachse und Galerie-Filterhöhe (14.12.2026)

Separater lokaler Kandidat auf `44888ef0b7a874e362b4c39d5bb05298f0bfbd4a`. Die Einstellungssuche folgt der linken Eingabeachse der ersten Bento-Karte über Navigationsbreite, Inhaltsabstand und Karteninnenabstand. Die kompakte Kategorieauswahl der Galerie verwendet dieselbe Schriftgröße wie das Suchfeld und teilt dessen Zeilenhöhe. Reguläre Auswahllisten bleiben unverändert. Rot-/Grün-Geometrieproben, Einstellungen, native Galerie, Lieferabgleich, Systemregister und WA-50 lokal bestanden. Der bisherige publizierte Commit und Checkpoint bleiben erhalten. Neue Framework-Bytes: Versionsentscheidung, erneuter Commit-Export, CI und Sichtabnahme vor Übernahme. Keine Änderung am App-/Datenformat, keine Freigabe und kein Consumer-Pin-Wechsel.

## FW09 – lokal qualifizierter Quellkandidat (14.12.2026)

FW09: 83 echte Komponenten; Vorschau 360/640/960/360 px mit Raster 1/2/3/1 und Portfolio 1/2/2/1, stabile Layoutlaeufe nach Rueckwechsel; Hell/Dunkel, Suche, Kategorie, Eingaben und Datenintegritaet bestanden. Fix: verbindliche Canvas-Vorführbreite bei dynamischer Höhe; keine Änderung an der allgemeinen BentoGrid-/PortfolioView-API. Lieferabgleich 168 Code-Dateien/169 Ressourcen; Standprüfung 167 Dokumente; Galerie-Unit 5/5, Bento 22/22, Produktseiten 6/6, Systemregister 15/15. Checkpoint-Integrationstest 8bc20683c4d6b40a (73 Dateien), kein freigegebener Commit-Pin. Native Galerie unter Windows lokal bestanden; offizieller Checkpoint-Integrationstest bestanden. Plattform-Vollmatrix, reproduzierbarer Commit-Export, Sichtabnahme, Paketnachweis und Freigabe offen.

Historischer Auftrag: Quellcommit und erster Git-Blob-Export erfolgt; Vollmatrix rot. PR #260: CI 1073 auf `2d922120` scheiterte an WA-50/T322 (31 zusätzliche App-/ListApp-Zeilen, eine zusätzliche Methode über 50 Zeilen). Tk-freie Galeriemetadaten, Auswahloptionen und Stapelreihenfolge aus ListApp nach `component_gallery.py` ausgelagert; Canvas-Vorführbreite und Framework-API unverändert. Lokale Rot-/Grün-Gegenprobe, Galerie-Unit und native Windows-Galerie, Lieferabgleich, Stand- und Systemprüfung bestanden. Vollständige Grundstufe/Vollmatrix des neuen Stands, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe offen. Historischer Git-Blob-Checkpoint `b973ec1b3f446fdf0d357443f31b5d0a2714e046e96a3d2281ccad1646bc2255` aus `2d922120` war reproduzierbar, ist aber kein Freigabepin; nach neuem Quellcommit erneut erzeugen. FW09 WA-50-Nachlauf (14.12.2026): Die erste lokale Grundstufe nach der Auslagerung erreichte 1733 Fachlogik-Unit-Tests und scheiterte an zwei veralteten Sollwerttests in `test_shell_konformitaet.Versionen`. Die drei expliziten Paketwerte auf Shell 0.19.0, Bento 0.10.0 und Shell-Mindestversion 0.19.0 nachgezogen; die alten und neuen Assertions lokal als Rot-/Grün-Gegenprobe geprüft. Versionsnummern, Framework-Bytes, WA-50-Grenzen, Nutzerdaten und Produktfunktionen unverändert. Vollständige Grundstufe des neuen Kandidaten, Remote-Vollmatrix, neuer Commit-Checkpoint, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe bleiben getrennte Gates. Nachweis 14.12.2026: Die vollständige lokale CI-Grundstufe unter Windows/Python 3.14.7 bestand mit Exitcode 0 einschließlich Werkzeugtests, Fachlogik mit und ohne Systemzeitzonen, statischer Analysen, Tk-Startprobe und strengem bytegleichem Lieferstand. Die zwei Python-3.11-Importproben waren im separaten Konformitätslauf mangels Interpreter übersprungen; die Remote-Vollmatrix, Referenz-Mac-Vollprüfung, neuer Git-Blob-Checkpoint, Sichtabnahme, Cloud-Nachweis und Owner-Freigabe bleiben offen. Nächster Auftrag: Korrekturcommit sichern und nach Freigabe auf PR #260 pushen; Remote-Vollmatrix und neuen Checkpoint prüfen. App 1.3.1, Shell 0.19.0, Bento 0.10.0, System V1.134. Keine Consumer-Pin-Änderung, kein Merge/Release. OneDrive-Cloud-Nachweis offen.

## FW01–FW07 – übertragbarer Quellcode-Kandidat (14.12.2026)

Branch `feature/fw01-fw07-unified-surfaces` enthält die tatsächlichen Shell-/Bento-Änderungen, Galerieintegration, Designverträge und den ergänzten API-Test. Recovery-Commit `f9b766aa2e4418f294458b5c9ba74645bc3cbb82` bleibt als unabhängige Sicherung bestehen. Kein freigegebener Framework-Pin.

Lokaler Nachweis: FW01–FW06-Komponentenprüfungen erfolgreich, acht Upstream-Suiten bestanden, API-Vertrag 13/13, Galerie-Unit 5/5. Native Galerie offen (`narrow=1, wide=1`); Vergleichsdiagnose Original/Kandidat jeweils Prozesscode `3489660927` ohne verwertbare Geometriemessung. Ursache noch nicht geklärt. Historische Referenz `7dcd8dc04366f88943fa17827882cef4d81421b8` wird für die offizielle Checkpoint-Prüfung benötigt.

D104: Entwicklungskandidat Shell 0.19.1, Bento 0.10.2, System V1.134.2; Bento benötigt Shell 0.19.1. Noch kein qualifizierter oder freigegebener Pin; vollständige Versions-/Register-/Manifestpflege, reproduzierbarer offizieller Checkpoint, native Vollmatrix/CI, Sichtabnahme und Freigabe offen. Kein Merge oder Release vor Abschluss dieser Gates. Kein neuer STEPS-/Chess-Pin, keine OneDrive-Cloud-Verifizierung.

Historischer Auftrag FW07: Galeriefehler reproduzieren und korrigieren; durch FW09 lokal erfüllt. Weitere Konsolidierung und Freigaben siehe aktuellen Abschnitt. KI-unterstützte Umsetzung, menschliche Freigaben bleiben erforderlich.

Stand 18.12.2026 · Glide 1.3.1 · Glide-System V1.138.3 · Glide Shell 0.21.1 · Glide Bento 0.10.2 · Entscheidungen D01–D116 · Formate 27/2/2/2

Am 13.12.2026 auf den aktuellen Einstieg gekürzt. Die vollständigen Vorfassungen bleiben unter den historischen Nachweisen verlinkt.

## 1. Tatsächlicher Stand

- **Historischer G6.3-Merge:** [PR #250](https://github.com/n05a-design/glide-to-do/pull/250) ist auf `a5f6a769da63e1af63e2c3eeead26c17c7588897` integriert. System V1.133.0. [Vollmatrix](https://github.com/n05a-design/glide-to-do/actions/runs/49083337583), [macOS-Paket](https://github.com/n05a-design/glide-to-do/actions/runs/49083337581), [Dokumentation](https://github.com/n05a-design/glide-to-do/actions/runs/49083337651) und [CodeQL](https://github.com/n05a-design/glide-to-do/actions/runs/49083337053) bestanden.
- **Dokumentationsstand:** [PR #251](https://github.com/n05a-design/glide-to-do/pull/251) enthält D115, D116, M2-Readiness und das Symbol-/Layoutaudit. Integriert auf qualifiziertem Main `6b886eb15390fe680c515bb17378e2c2f7cda0dd`. Die [Main-Vollmatrix](https://github.com/n05a-design/glide-to-do/actions/runs/49113222956) ist grün. Der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#m2-readiness-und-d115-13122026) führt die Befunde und Prüfgrenzen. Der letzte veröffentlichte Prerelease ist [v1.2.1](https://github.com/n05a-design/glide-to-do/releases/tag/v1.2.1).
- **Qualifizierter Quellstand und freigegebener M2-Pin:** PR #252 auf `448515ff31ece5361c863aa0130e9a8097bdf7b1`.
  Der [Format-2-Checkpoint](../01_Repository/Glide/docs/07_QA_BERICHT.md#m2-checkpoint-nach-auftrag-02) `d10a92005e2e2c50…` ist technisch qualifiziert.
  Der Inhaber hat den Pin am 13.12.2026 freigegeben. Der Dokumentationsschnitt läuft über [PR #253](https://github.com/n05a-design/glide-to-do/pull/253). E07A und E07B brauchen eigene Host-Freigaben.
  Native Bedienabnahme, [Windows A10](Glide_Manuelle_Pruefung.md#a10--windows-paket-131-auf-monitoren-mit-verschiedener-skalierung), persönliche Abnahme und unabhängiger Cloud-Abruf stehen separat aus.


- **Buildpflege (14.12.2026):** Dependabot #256 auf isoliertem
  Reparaturbranch korrigiert. Originalpakete und Lizenzhashes
  verifiziert, lokale Regression bestanden. Native CI und
  Integration ausstehend. [QA-Nachweis](../01_Repository/Glide/docs/07_QA_BERICHT.md#dependabot-buildpflege-14122026).
  Keine Aenderung der Framework-Checkpoint-Freigaben.

## 2. Zuständige Dokumente und Autoritätsmatrix

| Bedarf | Einstieg |
|---|---|
| Arbeitsregeln und Projektgrenzen | [AGENTS.md](../AGENTS.md) |
| Aufgaben, Prioritäten und Versionen | [Entwicklungsplan](Glide_Entwicklungsplan.md) |
| Architektur und aktuelle Module | [Architektur](../01_Repository/Glide/docs/02_ARCHITECTURE.md) und [Glide-System](../01_Repository/Glide/src/glide/README.md) |
| Entscheidungen und Gestaltung | [Arbeitsrichtung](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md) und [Designrichtlinien](../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md) |
| Qualitätsnachweise und manuelle Abnahme | [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und [Prüfliste](Glide_Manuelle_Pruefung.md) |
| Dokumentationspflege | [Pflegematrix](../01_Repository/Glide/docs/DOKUMENTENPFLEGE.md#zuständigkeiten-und-änderungsbezüge) |
| Historische lokale Arbeit und Wiederherstellung | [Branch-Konsolidierung](Glide_Branch_Konsolidierung.md), [Owner-Originale](Archiv_Owner_Referenzmaterial/README.md) und OneDrive-Archiv mit `WIEDERHERSTELLUNG.md` |

**Oeffentliche Dokumentationspflege (14.12.2026):**
Projekt-READMEs und Lieferreferenzen auf den kanonischen
Quellstand synchronisiert. Die automatische Versionspruefung
kontrolliert nun auch die oeffentlichen Standzeilen.
Die visuelle Modernisierung des GitHub-Auftritts bleibt
ein separater Folgeauftrag.

## 3. Nächste Arbeit und Handlungsanweisungen

Historisch: Die E07B-Aqua-Korrektur wurde über PR #254 bereits auf `main` integriert; maßgeblich ist inzwischen der aktuelle D104-Kandidat (Shell 0.19.1, Bento 0.10.2, System V1.135). Der bisherige M2-Pin (`d10a92005e2e2c50…`) bleibt bis zur neuen Vollqualifizierung und Inhaberfreigabe des D104-Checkpoints `fca4b1ef8272e460` unverändert.

Der [Entwicklungsplan](Glide_Entwicklungsplan.md#unified-foundation--daily-driver) führt die Reihenfolge. Die [G6-Matrix](Glide_G6_Integrationsmatrix_und_Plan.md#7-implementierungsplan-g61-bis-g66) führt den Restumfang. Der Dokumentationsrest aus `b733f501` ist in diesem Schnitt selektiv auf die qualifizierte Main-Basis übertragen. Der nächste M2-Pin braucht eine separate Freigabe. [D115](../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md#d115--typografie-textachsen-und-semantische-abstände) führt den Vertrag. D116 bleibt ein [separater Folgeauftrag](Glide_Entwicklungsplan.md#sym-01--standardsymbole-nach-d116). Die M3-Messvorbereitung aus Auftrag 04 liegt im OneDrive-Archiv unter `m3-vorbereitung-2026-12-13`. Die produktive Umsetzung folgt nach M2-Gate und den jeweiligen Freigaben. P08 bleibt blockiert, PDF-Fail-close aktiv und M15 deaktiviert.

## Historische Arbeits- und Prüfnachweise

Die [jüngere ungekürzte Übergabe](https://github.com/n05a-design/glide-to-do/blob/7032e159895afd6126e38c7abde39f0085ae0208/00_Arbeitsvorbereitung/Glide_Uebergabe.md) enthält die Sitzungs- und Prüfgeschichte einschließlich #234, #236 und des D115/D116-Nachlaufs. Die [frühere Git-Fassung](https://github.com/n05a-design/glide-to-do/blob/181a3df891dc60f09a48497b8480a56610a05777/00_Arbeitsvorbereitung/Glide_Uebergabe.md) bewahrt die ursprünglichen Belege und Entscheidungen, darunter [D32](https://github.com/n05a-design/glide-to-do/blob/181a3df891dc60f09a48497b8480a56610a05777/00_Arbeitsvorbereitung/Glide_Uebergabe.md#owner-entscheidung-d32-bei-hoher-tk-skalierung), [Merge-Tor](https://github.com/n05a-design/glide-to-do/blob/181a3df891dc60f09a48497b8480a56610a05777/00_Arbeitsvorbereitung/Glide_Uebergabe.md#repository-schutz-und-merge-tor-befund-05122026) und [WA-41](https://github.com/n05a-design/glide-to-do/blob/181a3df891dc60f09a48497b8480a56610a05777/00_Arbeitsvorbereitung/Glide_Uebergabe.md#0-sofortübergabe-wa-41--zuerst-lesen). Der [lokale Ablageabgleich](Glide_Branch_Konsolidierung.md#lokaler-ablageabgleich-13122026) führt die Herkunft und den Bestandsschutz.
