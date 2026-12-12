# G6: Integrationsmatrix, Reference-Edition-Bewertung und Implementierungsplan

Stand 12.12.2026 · Glide 1.3.1 · Shell 0.17.0 · Bento 0.8.0 · Glide-System V1.131.0 · Aufgabenformat 27 · Austauschformat 2 · Checkpoint-Format 2 · Grundlage: Main `28f17bac`, kanonischer Framework-Checkpoint `bcdd407c191fa8b2`.

Dieses Dokument ist eine Entscheidungsvorlage. **Es ändert keinen Produktcode.** Die produktive G6-Host-Umstellung (Glide übernimmt `SettingsView`, `WorkspaceHost` und Co.) ist nicht freigegeben und braucht eine gesonderte Owner-Freigabe (Abschnitt 8). Alle Befunde stammen aus dem Quelltext von Main `28f17bac`, dem Aufrufpfad und den genannten Tests. Was nicht geprüft wurde, steht ausdrücklich als „nicht geprüft“ da.

## 1. Arbeitsweise und Belegarten

Direkte Importe in `app.pyw` reichen nicht als Maßstab. Je Komponente wurden geprüft: Definition im Framework, Verweise in allen Laufzeitmodulen unter `src/glide`, Aufrufpfad in `app.pyw` (Zeilen aus Main `28f17bac`), Verweise in Referenzhosts (`tests/fixtures/shell_referenzhosts/hosts.py`, `tests/fixtures/bento_referenzhost/host.py`) und Galerien (`glide_bento/gallery.py`, `glide_shell/showcase.py`) sowie die Tests.

Drei Belegarten bleiben getrennt: **automatisierte CI** (Linux und Windows, Tk 8.6 und 9.1, macOS-arm64-Paket), **lokale Läufe** auf Windows 11 mit Python 3.14.7 und Tk 9.0.4, **native Bedienung und persönliche Abnahme** (ausstehend, siehe Abschnitt 9).

## 2. Integrationsmatrix

Spalten: **FW** Framework-Implementierung, **Test** technische Prüfung, **Referenzhost** Aufrufpfad in einem Referenzhost oder einer Galerie, **Glide produktiv** Aufrufpfad im ausgelieferten Programm, **nativ** native Bedienung, **Abnahme** persönliche Abnahme, **Ebene** verantwortliche Architektur.

| Komponente | FW | Test | Referenzhost / Galerie | Glide produktiv | nativ | Abnahme | Ebene |
|---|---|---|---|---|---|---|---|
| `AppHost` | `glide_shell/app_host.py` | T391, `test_shell_referenzhost` | `hosts.py:43`, `demo.py` | **ja**: `app.pyw:75498` (`glide_app_host.AppHost(...)`, Startprüfungen, Schließen, SIGTERM) | nicht geprüft | offen | Shell |
| `HeaderCard` (Unified Header Card) | `glide_shell/controls.py` | `test_glide_system`, Shell-Importregel | `demo.py`, `showcase.py` | **ja**: `app.pyw:46938` (`GlideHeaderCard(...)`) | nicht geprüft | offen | Shell |
| `BentoCard`, `BentoGrid`, `BentoLayoutPlanner`, `BentoEmptyState`, `BentoMetric`, `BentoActions` | `glide_bento/*` | `test_bento_integration` u. a. | Bento-Referenzhost, Galerie | **ja**: Startseite (`app.pyw:35102`, `35135`), Daten und Sicherheit (`21823` ff.), Projektübersicht (`74062` ff.), Leerzustände (`32285`, `55375`) | nicht geprüft | offen | Bento |
| `ProductAboutView`, Softwarekatalog (`glide_shell.software_catalog`) | `glide_bento/marketing.py`, `glide_shell/software_catalog.py` | `test_ecosystem_bausteine`, T396 | Galerie | **ja**: Über-Dialog `app.pyw:73781` ff. (`ProductAboutView` Zeile 73835), Weitere Programme `73914` ff., Katalog `73893` | nicht geprüft | offen | Bento (Ansicht), Shell (Katalog) |
| `modal_session`, `desktop_adapter`, `window_lifetime`, `command_history`, `custom_controls`, `color_roles`, `motion`, `symbol_picker` | `glide_shell/*` | je Modultest | `hosts.py`, `demo.py` | **ja**: Importe `app.pyw:149–339`, gezielte Nutzung in Dialogen, Menüs und Steuerelementen | nicht geprüft | offen | Shell |
| `window_geometry` | `glide_shell/window_geometry.py` | `test_shell_demohost` | `demo.py` | **indirekt**: nur über `compact_mode.py` (4 Verweise), nicht in `app.pyw` | nicht geprüft | offen | Shell |
| `action_picker` | `glide_shell/action_picker.py` | `test_shell_d98` | Selbsttest | **indirekt**: `action_menu.py` baut darauf auf (Menüführung) | nicht geprüft | offen | Shell |
| `WorkspaceHost`, `WorkspaceRegistry`, `Workspace` (Seitenleiste D113) | `glide_shell/workspaces.py` | T393 `test_shell_seitenleiste` | `hosts.py:55`, `showcase.py:235` | **nein**: Glide hat eine eigene Seitenleiste (`update_sidebar_list`, `sidebar_policy.py`, `sidebar_*`-Einstellungen). Treffer von „Workspace“ in `app.pyw` betreffen andere Bedeutungen (KI-Arbeitsbereich) | nicht geprüft | offen | Shell, Glide-Fachanwendung als Host |
| `ScrollRouter`, `WheelAccumulator` | `glide_shell/workspaces.py` | T393 | nur über `WorkspaceHost` | **nein**: Glide verwendet eigenes `bind_mousewheel` | nicht geprüft | offen | Shell |
| `settings_registry` (`SettingsRegistry`, `SettingsDraft`, `SettingsNavigation`, Standardkategorien) | `glide_shell/settings_registry.py` | T394, `test_settings_architektur` | `hosts.py:40` (Registry mit Host-Einstellungen), Selbsttest | **nein**: kein Verweis in `app.pyw` oder anderen Glide-Modulen | nicht geprüft | offen | Shell |
| `SettingsView`, `product_pages` | `glide_bento/settings_view.py` | T395, T396 | Galerie `settings-view` (in Glides „Komponenten-Galerie“ sichtbar, `app.pyw:74348`), kein Host nutzt sie als Einstellungsdialog | **nein** als Einstellungsdialog; nur als Galerieeintrag | nicht geprüft | offen | Bento |
| `licensing` (`Entitlements`, `SignatureVerifier`, `RejectingVerifier`, `glide-license` v1) | `glide_shell/licensing.py` | T397 (Tk-frei) | Galerie über `license_view` | **nein**, bewusst: keine Kommerzialisierung | nicht geprüft | Owner-Entscheidungen offen | Shell |
| `LicenseView`, `license_pages` | `glide_bento/license_view.py` | T398 | Galerie `license-view` | **nein**, bewusst | nicht geprüft | offen | Bento |

Der Einstieg „Einstellungen“ in Glide ist `ListApp.show_settings_dialog` (`app.pyw:33604` bis `34590`, rund 990 Zeilen). Er ist ein eigener, modaler Dialog und verwendet keine der Registry-Bausteine. Der Befund aus dem früheren Bericht ist damit am Quelltext bestätigt: **D113 und D114 sind implementiert und technisch geprüft, aber in der produktiven Glide-Oberfläche nicht eingebunden.** Die Referenzhosts belegen `AppHost`, `WorkspaceHost`, `settings_registry` und Softwarekatalog; `SettingsView` und `LicenseView` belegt nur die Galerie.

Die sechs Integrationsstufen (aufsteigend): 1 Framework-Code vorhanden, 2 technisch getestet, 3 Galerie/Showcase, 4 Referenzhost, 5 produktiv in Glide, 6 nativ bedient und persönlich abgenommen. Stand: `AppHost`, `HeaderCard`, Bento-Kacheln, `ProductAboutView` und Softwarekatalog erreichen Stufe 5; `WorkspaceHost`, `settings_registry` Stufe 4; `SettingsView`, `LicenseView`, `licensing`, `ScrollRouter` Stufe 3 (bzw. 2 für `licensing`); keine Komponente erreicht Stufe 6.

## 3. Glide Shell Framework: Prüfung je Bereich

| Bereich | Glide heute | Einordnung |
|---|---|---|
| AppHost | gemeinsame Implementierung | verwendet |
| Unified Header Card | gemeinsame Implementierung (`HeaderCard`) | verwendet |
| Gemeinsame Seitenleiste, Zustände Erweitert/Kompakt/Ausgeblendet | eigene ältere Implementierung | Integrationsbedarf (G6.2); Erweiterungsbedarf offen: Glides Seitenleiste enthält Listenbaum, Ordner, Ziehen und Suche, die `Workspace`/`WorkspaceHost` heute nicht abbilden. Ob die Shell dafür erweitert oder Glide als Host mit eigenem Navigationsinhalt eingehängt wird, ist Owner-Entscheidung 2 |
| Feste Einstellungs-Fußzeile | nicht vorhanden; Einstellungen liegen im Menü und in der Seitenleiste | Integrationsbedarf (G6.2) |
| Arbeitsbereiche mit eigenem Seitenfeld (`Workspace.sidebar=False`) | nicht benötigt | keine Maßnahme |
| `ScrollRouter` | eigenes `bind_mousewheel` | Integrationsbedarf; Wirkung erst nach Nachweis auf echter Hardware bewertbar |
| Fenstergeometrie | indirekt (`compact_mode`) | verwendet, kein Bedarf |
| Fokusverwaltung, Modalitäts- und Dialogverträge | `modal_session`, `window_lifetime` | verwendet |
| `SettingsRegistry`, `SettingsDraft` | eigene Variablen im 990-Zeilen-Dialog | Integrationsbedarf (G6.3) |
| Gemeinsame Produktidentität | `software_catalog.system_info`, `AppInfo` (`app.pyw:73773`, `73825`) | verwendet |
| Lizenz- und Berechtigungsvertrag | nicht eingebunden | bewusst offen (Abschnitt 6) |

Die Shell bleibt frei von Glide-Fachlogik: `test_shell_importregel` prüft das, die Referenzhosts belegen es mit drei fachfremden Hosts.

## 4. Glide Bento Box System: Prüfung

Produktiv genutzt werden Karten, Raster, Layout-Planer, Leerzustand, Kennzahlen, Aktionsreihen, Diagramme, `ProductAboutView` und das Portfolio. Nur im Framework und in der Galerie leben `SettingsView`, `LicenseView`, `product_pages` und die Einstellungs-Kartenhierarchien. Nach heutigem Stand gibt es keine zweite, parallele Bento-Komponente in Glide, die ein vorhandenes Framework-Bauteil nachbaut. Die Abweichungen liegen in der Fachanwendung (eigener Einstellungsdialog, eigene Seitenleiste), nicht im Bento-System. Allgemeine Erweiterungen, die G6 vermutlich braucht (benutzerdefinierte Zeilenrenderer für Seitenleistenbereiche, Hintergrundauswahl, Startseiten-Kacheln), gehören dem Bento-System; der Mechanismus `renderers` in `SettingsView` ist dafür bereits vorgesehen, aber für Glides Sonderfälle nicht erprobt.

## 5. Einstellungsinventar (Grundlage für G6.1 und G6.3)

Quelle: `show_settings_dialog` samt `submit` (`app.pyw:33604–34500`), `ui_design.SETTINGS_CATEGORIES`, Laufzeitabfrage der Oberfläche und der Standardwerte auf Main `28f17bac` mit künstlichen Daten (98 Einstellungsschlüssel insgesamt, davon die folgenden im Dialog).

**Heutige Kategorien des Dialogs (10):** Allgemein, Profil, Startseite, Darstellung, Navigation, Aufgaben, Tagesplanung, Benachrichtigungen, Sprache, Daten.

| Heutige Kategorie | Einstellungen (Schlüssel) | Zielkategorie D114 (Vorschlag) |
|---|---|---|
| Allgemein | `startup_view`, `start_on_home`, `startup_list_id`, `week_start` | Allgemein |
| Profil | `profile_name`, `profile_logo`, `accent_color` | Allgemein (Name, Logo), Erscheinungsbild (Akzentfarbe) |
| Startseite | `show_home_stats`, `show_moon_phase`, `show_yearly_stats`, `show_seconds`; Schaltfläche „Startseite einrichten …“ (`show_home_tiles_dialog`) | App-Funktionen |
| Darstellung | Design (`design`, `theme`, `color_mode`, `glass_mode`), `design_auto`, `background_color`, `backdrops`, `ui_font_size`, `ui_font_family`, `ui_font_weight` | Erscheinungsbild |
| Navigation | `sidebar_sections_visible`, `sidebar_section_order`, `sidebar_open_targets`; „Bereiche zurücksetzen“ | Bedienung |
| Aufgaben | `action_feedback`, `animations_enabled`, Bedienhinweise (`glide_interaction.HINTS_SETTING`), `history_enabled` | Bedienung (Rückmeldung, Hinweise), Daten und Speicher (`history_enabled`) |
| Tagesplanung | `daily_goal`, `daily_capacity_minutes`, `calendar_buffer_minutes`, `daily_capacity_by_weekday`; Wege „Tageshinweise …“, „Kalender als Belegzeiten …“ | App-Funktionen |
| Benachrichtigungen | `reminder_attention`, `system_notifications`; „Systemmitteilung testen“ | Bedienung |
| Sprache | `language` | Allgemein |
| Daten | Schaltfläche „Datenordner wechseln …“ (`show_data_folder_dialog`) | Daten und Speicher |

Die Zielkategorien Barrierefreiheit, Datenschutz, Lizenz und Premium, Über diese App und Weitere Projekte haben heute **keine** registrierten Einstellungen. Nach der D114-Regel „leere Kategorien werden nicht angezeigt“ erscheinen nur Kategorien mit tatsächlichen Einstellungen; „Über diese App“ und „Weitere Projekte“ füllt `product_pages` mit dem Softwarekatalog, „Lizenz und Premium“ erst nach Owner-Entscheidung.

**Speichersemantik heute** (muss erhalten bleiben): Der Dialog ist modal und wirkt nur bei „Speichern“ (Enter), Abbrechen oder Escape verwirft. Validierung vor dem Schreiben mit Rücksprung auf die betroffene Kategorie (`settings_category_for(...)`): Textlogo 1–3 alphanumerische Zeichen, Name höchstens 60 Zeichen, Tagesziel bis `DAILY_GOAL_MAX`, Kapazität und Puffer als ganze Minuten bis `DAILY_CAPACITY_MAX` beziehungsweise `CALENDAR_BUFFER_MAX`, Wochenkapazität je Tag leer oder ganze Zahl. Dann `settings.update(...)`, Sprache, Design (`set_design`), Hintergründe, `save_settings(show_error=True)`; bei Speicherfehler Rollback auf den vorherigen Stand und Sprache, Design. Nach dem Schreiben: Schrift neu anwenden, Theme anwenden, Menüleiste und Vorlagenbezeichnungen bei Sprachwechsel neu aufbauen, Seitenleiste, Kopfzeile und Baum aktualisieren, Hinweis auf Neustart für feste Leisten. Der Dialog wird zwischengespeichert und beim erneuten Öffnen wiederverwendet, wenn Kontext (Einstellungen, Theme, Schrift, Listenpfade) unverändert ist.

**Abbildung auf die Registry:** Die meisten Einträge sind `bool`, `int`, `str` oder `choice` und lassen sich als `Setting` mit Standardwert, Grenzen und Validator abbilden. Sonderfälle brauchen eigene Renderer in `SettingsView(renderers=...)` oder bleiben Host-Aktionen: Design-/Hintergrundwahl mit Vorschau, Schriftwahl, Seitenleistenbereiche (Sichtbarkeit, Reihenfolge, Ziele), Wochenkapazität (Liste mit leeren Einträgen), Startliste (hängt von Listen im Bestand ab), Schaltflächen zu Unterdialogen. Der Registry-Vertrag „bekannte Schlüssel werden validiert, unbekannte bleiben erhalten“ (`SettingsRegistry.normalize`) schützt vor Verlust; `SettingsDraft.commit(save)` hält bei Speicherfehler alle Eingaben, wie es der heutige Dialog durch Rollback leistet.

Nicht untersucht wurden: Auswirkungen jeder Einstellung auf Vorschauzustände außerhalb des Dialogs und Neustartanforderungen einzelner Schalter jenseits der oben genannten Sprachhinweise. Das gehört in G6.1.

## 6. Produktinformationen und Lizenzgrundlage

**Produktinformationen (D114/G2).** Glide zeigt „Über Glide“ und die Produktfamilie bereits über `ProductAboutView` und `PortfolioView` aus der gemeinsamen Katalogquelle (`glide_shell/ECOSYSTEM_CATALOG.json`, Katalog 2026.12.07), offline, Links nur nach Klick. Offen ist nur die Platzierung als Kategorien „Über diese App“ und „Weitere Projekte“ im gemeinsamen Einstellungsrahmen (`product_pages`). Native Info-Menüeinträge bleiben Einstiegspunkte und öffnen dann die Kategorie. Doppelpflege ist ausgeschlossen, solange beide Wege dieselbe Katalogquelle lesen.

**Lizenz (D114/G3).** Erhalten bleiben `glide_shell.licensing` und `glide_bento.license_view` als technische Grundlage ohne Kommerzialisierung. Nicht freigegeben und in diesem Plan nicht vorgesehen: Bezahlschranken, Einschränkung kostenloser Funktionen, Preise, Kaufprozesse, Produktionsschlüssel, Lizenzserver, Gerätebindung, Telemetrie, neue Laufzeitabhängigkeiten. Eine Einbindung der Lizenzseite in Glide (G6.5) wäre rein darstellend (Stufe „Free“, keine gesperrte Funktion) und braucht Owner-Entscheidung 4.

## 7. Implementierungsplan G6.1 bis G6.6

Reihenfolge und Abhängigkeiten: G6.1 → G6.2 und G6.3 (unabhängig voneinander) → G6.4 → G6.5 → G6.6. Jedes Paket ist ein eigener Pull Request gegen Main, ohne Force-Push, mit voller Matrix. **Keines startet ohne die jeweilige Owner-Freigabe.** Die Versionsfolgen folgen D104: nur tatsächlich weiterentwickelte Komponenten wechseln; das Glide-System führt eine neue Katalogversion je inhaltlicher Katalogänderung (siehe Abschnitt 10).

### G6.1 Integrationsvertrag und Bestandszuordnung (nur Dokumentation und Prüfung)

- **Ziel:** verbindliche Zuordnung jeder heutigen Einstellung und jedes Sidebar-/Scroll-Bausteins zu Registry/Bento/Host, Datenkompatibilitätsnachweis.
- **Dateien:** dieses Dokument, `docs/ARCHITEKTUR`-Abschnitt, Inventartest `tests/unit/test_einstellungsinventar.py` (neu: jede im Dialog schreibende Einstellung ist einem Registry-Eintrag oder einer begründeten Host-Aktion zugeordnet).
- **Vorhanden:** Inventar (Abschnitt 5), `settings_compat.py`, `SETTINGS_VERSION` 2.
- **Änderungen:** Inventartest, Abbildungstabelle als Code (Host-Registrierungsliste ohne UI), keine Oberfläche.
- **Abhängigkeiten:** keine. **Versionen:** keine App-, Shell- oder Bento-Änderung; Katalogänderung (neuer Test) nach D104 bewerten. **Daten:** keine. **Designsystem:** keine.
- **Prüfung:** Inventartest, `test_settings_compat`, Importregel. **Abnahme:** jede der 98 Schlüssel ist als „im Dialog“, „anderswo gesetzt“ oder „intern“ klassifiziert. **Risiko:** niedrig. **Rollback:** Revert des Pull Requests. **Owner-Entscheidung:** keine.

### G6.2 Seitenleisten- und Workspace-Integration (D113)

- **Ziel:** Glide nutzt die gemeinsamen Seitenleistenzustände, die feste Einstellungs-Fußzeile und `ScrollRouter`, ohne Funktionsverlust (Listenbaum, Ordner, Ziehen, Suche, Tastaturbedienung).
- **Dateien:** `app.pyw` (Seitenleistenaufbau), `sidebar_policy.py`, möglicherweise neues Glide-Adaptermodul; ggf. Shell-Erweiterung `glide_shell/workspaces.py`.
- **Vorhanden:** `WorkspaceHost`, Zustandsmigration `migrate_sidebar_state` (übernimmt `sidebar_visible`/`sidebar_narrow`), T393, Referenzhosts. **Kern der Entscheidung:** Glides Seitenleiste ist ein Listenbaum mit Ziehen; `Workspace` modelliert Arbeitsbereiche mit Ansicht. Entweder Glide hängt seinen Baum als Navigationsinhalt in den Host (kleiner Eingriff, Shell bleibt frei von Glide-Logik) oder die Shell erhält einen allgemeinen Navigationsbaum-Baustein (größer, wiederverwendbar für STEPS).
- **Abhängigkeiten:** G6.1, Owner-Entscheidung 2. **Versionen:** Shell nur bei Erweiterung (0.18.0), App 1.3.x im Zuge der Produktionsrunde, System. **Daten:** Einstellungen `sidebar_*` werden gelesen und migriert; Format unverändert, Migration muss rückwärtskompatibel bleiben (ältere Glide-Fassungen lesen dieselbe Datei). **Designsystem:** Seitenleistenvertrag D113 gilt unverändert.
- **Prüfung:** T393, Glide-Seitenleistentests, `test_tempo33319` (Seitenleistenaufbau je Aktion höchstens einmal), Tastatur- und Fokustests, Windows-/macOS-Sichtprüfung, Mausrad und Trackpad nativ. **Abnahme:** keine Regression der Listennavigation; Zustände persistieren; Fußzeile erreichbar auch bei ausgeblendeter Leiste. **Risiken:** hoch (zentrale Oberfläche, Performanceziele der Seitenleiste). **Rollback:** Schalter im Adapter, Rückkehr zur alten Seitenleiste; Revert. **Owner:** Entscheidungen 1 und 2.

### G6.3 Gemeinsame Einstellungsoberfläche

- **Ziel:** Ersatz von `show_settings_dialog` durch `SettingsView` mit Registry und Entwurf; Host-Registrierung der Glide-Einstellungen; Entfernen der Altimplementierung.
- **Dateien:** neues Glide-Modul für die Registrierung (Einstellungen, Renderer für Design/Hintergrund/Schrift/Seitenleistenbereiche/Wochenkapazität), `app.pyw` (Aufruf, Wegfall der 990 Zeilen: WA-50 begünstigt das), `settings_compat.py`, Menü-Einträge.
- **Vorhanden:** Registry, `SettingsDraft`, `SettingsView`, T394/T395.
- **Änderungen:** Registrierung mit Standardwerten und Validatoren aus den heutigen Konstanten (`DAILY_GOAL_MAX` u. a.), Abbruch/Standard/Übernahme über den Entwurf, nachgelagerte Wirkung (`apply_ui_font`, `apply_theme`, Sprachwechsel) als Host-Rückruf nach `commit`, Rollback bei Speicherfehler wie heute. Der Zwischenspeicher des Dialogs entfällt oder wird erhalten, je nach Messung.
- **Abhängigkeiten:** G6.1; unabhängig von G6.2, soweit der Fußzeilen-Einstieg über das Menü bleibt. **Versionen:** App, System; Bento nur bei neuen Renderern (0.9.0). **Daten:** keine Formatänderung, `SETTINGS_VERSION` 2 bleibt; Round-Trip-Test aller Schlüssel gegen echte Alt-Sicherungen mit künstlichen Daten. **Designsystem:** Kategorien des Zielmodells, Bento-Karten je Gruppe, leere Kategorien ausgeblendet.
- **Prüfung:** neue Gegenprobe „vorher/nachher gleiche gespeicherte Werte“ je Einstellung, Validierungsfälle (Logo, Name, Zahlenbereiche) mit Rücksprung auf Kategorie, Kategoriewechsel behält Entwurf, Standardwerte wirken erst nach Übernahme, Abbruch stellt Vorzustand her, Speicherfehler (nutzt die in #246 korrigierte Meldungslogik nicht unmittelbar, aber dieselbe Fail-close-Haltung), Sprach- und Designwechsel. Nativ: Bedienung per Tastatur, Screenreader. **Abnahme:** keine Einstellung geht verloren (Inventartest aus G6.1 grün), kein zweiter Einstellungsdialog. **Risiken:** hoch (größte Einzeländerung, Persistenz), Sonderfälle Hintergrund/Seitenleiste. **Rollback:** alter Dialog bleibt bis zur Abnahme per Schalter erreichbar, danach Revert. **Owner:** Entscheidung 1.

### G6.4 Produktidentität und weitere Projekte

- **Ziel:** „Über diese App“ und „Weitere Projekte“ als Kategorien im Einstellungsrahmen über `product_pages`; Info-Menüeinträge öffnen die Kategorien; alte Einzeldialoge entfallen, sobald gleichwertig.
- **Dateien:** `app.pyw` (Über-Dialog `73781` ff., Weitere Programme `73914` ff.), Menüaufbau. **Vorhanden:** `ProductAboutView`, Katalog, T396. **Abhängigkeiten:** G6.3. **Versionen:** App, System; Katalogversion nur bei Katalogänderung. **Daten:** keine. **Prüfung:** T396, Offline-Test, Link-Verhalten nur nach Klick, Lokalisierung DE/EN. **Abnahme:** keine doppelte Produktpflege, gleiche Inhalte wie heute. **Risiko:** niedrig bis mittel. **Rollback:** Revert; alte Dialoge bleiben bis dahin erreichbar. **Owner:** Entscheidung 1.

### G6.5 Lizenzdarstellung (nur Darstellung)

- **Ziel:** `LicenseView` als Kategorie „Lizenz und Premium“, nur wenn Owner es freigibt; Anzeige „Free“, keine gesperrte Funktion, `RejectingVerifier` als Standard.
- **Abhängigkeiten:** G6.3, Owner-Entscheidung 4. **Prüfung:** T397/T398 plus Test „keine bisher freie Funktion wird gesperrt“. **Risiko:** rechtlich-kommerziell, nicht technisch. **Rollback:** Kategorie nicht registrieren. **Nicht Teil:** Schlüssel, Server, Preise, Bezahlschranken.

### G6.6 Systemübergreifende Integration und Qualifikation

- **Ziel:** Abschluss: Glide-System, Shell, Bento, Designrichtlinien, Architekturverträge, Integrationsmanifeste, Python-Lieferung, neuer Framework-Checkpoint aus dem qualifizierten Main, native Bedienprüfung, Dokumentationsabgleich, 22-Punkte-Abschlussregel.
- **Prüfung:** volle Matrix (Linux, Windows, macOS-Paket, CodeQL), `abgleich_07`, `framework_checkpoint --pruefen`, native Läufe auf macOS und Windows, Screenreader-Abnahme (offen seit D58/D96), Windows-DPI. **Risiko:** Aufwand der nativen Abnahme. **Rollback:** Checkpoint `bcdd407c191fa8b2` bleibt gültig, bis ein neuer qualifiziert ist.

## 8. Erforderliche Owner-Entscheidungen

1. **Freigabe der produktiven G6-Host-Umstellung** je Paket (G6.2 bis G6.5). Ohne sie bleibt Glide bei Stufe 4/3 der Matrix.
2. **Seitenleiste:** Glides Listenbaum als Inhalt in `WorkspaceHost` einhängen (empfohlen: kleinster Eingriff, Shell bleibt neutral) oder neuen allgemeinen Navigationsbaum-Baustein in der Shell bauen.
3. **Reihenfolge:** G6.3 (Einstellungen) vor G6.2 (Seitenleiste) umsetzen (empfohlen: größerer Nutzen bei beherrschbarem Risiko, Altdialog als Rückfallebene).
4. **Lizenzseite sichtbar machen?** Ja/Nein, und welche Wortwahl. Dazu die Auswahl einer Signaturbibliothek und das kommerzielle Modell (ausdrücklich nicht Teil dieses Plans).
5. **Systemversion nach D104** (Abschnitt 10): einmalige Fortschreibung auf V1.131.1 jetzt oder gebündelt mit G6.1, beides mit neuem Checkpoint.

## 9. Reference-Edition-Bewertung: Abweichungen je Ebene

Bewertet wurde nur, was am Quelltext, an Tests oder an Läufen belegt ist.

| Abweichung | Beleg | Ebene |
|---|---|---|
| Eigener Einstellungsdialog statt `SettingsView` | `app.pyw:33604` ff. | Glide-Fachanwendung (G6.3) |
| Eigene Seitenleiste statt `WorkspaceHost`, eigenes Mausrad statt `ScrollRouter` | `update_sidebar_list`, `bind_mousewheel` | Glide-Fachanwendung; Frage nach Shell-Erweiterung (Owner-Entscheidung 2) |
| Produktinfo außerhalb der Einstellungskategorien | `app.pyw:73781`, `73914` | Glide-Fachanwendung (G6.4) |
| Seiteneditor: Restmarkierung und Ansichtssprung nach Mehrfach-Bildeinfügen | reproduziert, Ursache und Korrektur in PR #247 | Glide-Fachanwendung, behoben im PR (kein Zusammenhang mit `ScrollRouter` gefunden) |
| Speicherfehlermeldung nannte pauschal die Datensperre | PR #246 | Glide-Fachanwendung, behoben im PR |
| Keine native Bedienprüfung für D113/D114, Screenreader, Windows-DPI, persönliche Abnahme | QA-Bericht, Abschnitte „Nicht geprüft“ | Prüfarchitektur |
| Versionsfortschreibung des Systemregisters bei Katalogänderungen (WA-62: M158, T392 ohne Systemversionswechsel) | `GLIDE_SYSTEM_VERSION` 1.131.0 vor und nach WA-62 | Prüfarchitektur / Dokumentationspflege (Abschnitt 10) |

Nicht in diesem Lauf bewertet, daher offen: Typografie, Abstände, Farbkontraste in allen Designs, Schriftgrößen, DPI-Skalierung, responsive Geometrie, Kalender, Wissensbereiche, Quicksuche, Kontextmenüs und Dialoge im Einzelnen, Lade-, Leer- und Fehlerzustände im Einzelnen, Performance außerhalb der gemessenen Mehrfachauswahl. Dafür fehlt die native Bedienprüfung; sie lässt sich nicht aus dem Quelltext ersetzen.

## 10. D104: Fortschreibung der Systemversion

D104 verlangt für das Glide-System (Register) „jede inhaltliche Katalogänderung im selben Commit“ ([Arbeitsregeln](../01_Repository/Glide/AGENTS.md#versionierung-je-komponente-d104)). WA-62 führte das Modul `task_selection.py` (M158) und den Test T392 ein, ohne dass `GLIDE_SYSTEM_VERSION` (1.131.0, zuletzt geändert mit G3) weitergeschrieben wurde. Die automatische Prüfung (`test_glide_system`, Standprüfung) erkennt das nicht, weil sie nur die Konsistenz der genannten Stände prüft. **Streng gelesen ist eine Fortschreibung erforderlich** (Patchstufe, V1.131.1, mit Eintrag für M158 und T392); die PRs #246 und #247 fügen zusätzlich M159 und T399 ein (nur #247).

Warum sie noch nicht erfolgt ist: Der Versionsstand steht auch in den Framework-Dokumenten, die der kanonische Checkpoint `bcdd407c191fa8b2` enthält (`glide_shell/AI_MIGRATION_EXISTING_APPS.md`, `KI_*`, Bento-Verträge; das Checkpoint-Manifest führt `glide_system_version` 1.131.0). Eine Fortschreibung verändert diese Dateien und macht einen neuen Checkpoint nötig. Der Owner will den vorhandenen Checkpoint nicht unnötig ersetzen. Empfehlung: **eine** gebündelte Fortschreibung auf V1.131.1 (M158, T392, M159, T399) zusammen mit dem Beginn von G6.1, danach genau ein neuer Checkpoint aus dem qualifizierten Main. Keine pauschale Anhebung von App-, Shell- oder Bento-Version: Shell 0.17.0, Bento 0.8.0 und App 1.3.1 bleiben, denn weder WA-62 noch die beiden Korrekturen ändern deren Verträge.

## 11. Nicht geprüft und offen

Native Bedienung auf macOS und Windows (Maus, Trackpad, Tastatur, Fokus, DPI), Screenreader, persönliche Abnahme, A10, die OneDrive-Cloud-Verfügbarkeit des Archivs, alle Eigenschaften der Abschnitt-9-Liste „nicht bewertet“. P08 bleibt BLOCKIERT, PDF-Fail-close aktiv, M15 deaktiviert, Aufgabenformat 27, Austauschformat 2, Checkpoint-Format 2 unverändert.
