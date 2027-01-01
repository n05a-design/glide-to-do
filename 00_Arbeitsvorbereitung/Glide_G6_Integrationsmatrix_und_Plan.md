# G6: Integrationsmatrix, Reference-Edition-Bewertung und Implementierungsplan

Stand 01.01.2027 · Glide 1.4.6 · Aufgabenformat 27 · Einstellungen/Austausch/Checkpoint jeweils 2 · Inhaltsstand damals (13.12.2026): Glide 1.3.1, Shell 0.18.0 · Bento 0.9.0 · Glide-System V1.133.1 (D115/D116-Katalog, G6.3 technisch V1.133.0). Die historische Matrix basiert auf Main `28f17bac` und Checkpoint `bcdd407c191fa8b2`.

**Aktueller Stand je Produkt, Checkpoint und Übernahmeetappen: [Abschnitt 12](#12-restmatrix-g66).** Abschnitte 1–4 dokumentieren den historischen Stand `28f17bac`. Abschnitt 5 führt den G6.1-Hostvertrag mit den G6.3-Folgebelegen, Abschnitt 8 die gegenwärtige Umsetzung. G6.2 ist integriert (Main `4e56d56c`); G6.4 ist seit dem 19.12.2026 über PR #265 in Main integriert (`b6143008`); G6.5 ist durch Inhaberentscheidung bewusst zurückgestellt.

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

## 5. Einstellungsinventar als Hostvertrag

Maßgeblich für die Klassifikation sind [M160](../01_Repository/Glide/src/glide/settings_inventory.py) und [T400](../01_Repository/Glide/tests/unit/test_einstellungsinventar.py). Der leere Format-2-Normalisierer liefert 93 Schlüssel. 14 weitere entstehen erst beim Speichern oder bei bestimmten Aktionen. Der frühere Wert 98 aus dem historischen Dialogdurchlauf erfasste nur einen Teil dieser optionalen Pfade. Insgesamt sind **107 aktuelle Schlüssel** zugeordnet (31 Dialogfelder, vier Spiegelwerte, acht Aktionseinstellungen, 24 an anderen Oberflächen gepflegte Einstellungen, 33 interne Werte und sieben Migrationswerte). Drei entfernte Schlüssel sind zusätzlich erfasst.

### Dialogfelder, Spiegelwerte und Ziele

Standardwerte und Typen werden für skalare Registry-Einträge aus `ListApp.normalize_personal_settings({})` übernommen. Die Werte unten erläutern den geprüften Ausgangsstand. Persistenz ist für alle Zeilen `settings.json` über `ListApp.save_settings` und `write_json_atomic`. DE/EN-Schlüssel und Zielkategorien stehen in M160. T400 prüft diese Zuordnung und die bekannten Schreibpfade. Die Startseiten-, Planungs- und Benachrichtigungseinstellungen wirken nach Übernahme. Änderungen an der Startansicht werden beim nächsten Start sichtbar. Einen Teil der festen Leisten baut Glide beim Sprachwechsel erst nach Neustart neu.

| Heute → D114 | Schlüssel, Typ und Standard | Validierung, Abhängigkeit, Vorschau oder Migration |
|---|---|---|
| Allgemein → Allgemein | `startup_view` Auswahl `last`, `startup_list_id` Text leer, `start_on_home` Spiegel bool falsch | `STARTUP_VIEW_KEYS`; Listen-ID bis 200 Zeichen, Auswahl aus vorhandenen Listen. Renderer `startup_list` nur bei `list`. Ohne wählbares Ziel fällt der Dialog beim Speichern auf `home` zurück. Die alte Markierung initialisiert fehlendes `startup_view` und wird beim Übernehmen gespiegelt. |
| Allgemein → Allgemein | `week_start` Auswahl `monday` | `monday` oder `sunday`; Kalenderbezug. |
| Profil → Allgemein | `profile_name` Text leer, `profile_logo` Text `G` | Getrimmt höchstens 60 Zeichen bzw. 1–3 alphanumerische Zeichen. Der Normalisierer glättet den Namen und bereinigt das gespeicherte Monogramm. Wirkung ab Übernahme, keine Dateiauswahl für das Profillogo. |
| Profil → Erscheinungsbild | `accent_color` Auswahl `accent` | Akzentpalette der App, lokalisiert. Gilt nach Übernahme. `profile_logo_color` gehört einem anderen Einstieg. |
| Startseite → App-Funktionen | `show_home_stats`, `show_moon_phase`, `show_yearly_stats`, `show_seconds` bool wahr | Boolesch. Startseiten-Kachelauswahl kann den Statistikschalter ebenfalls setzen. |
| Darstellung → Erscheinungsbild | `design` Auswahl `glass_light`; `design_auto` Designpaar-Objekt, aus durch fehlenden Schlüssel; `theme`, `color_mode`, `glass_mode` Spiegel `light`, `standard`, wahr | `DESIGNS`, `appearance.normalize_auto`, `pair_for` und Systemmodusauflösung. Designbeschreibung und Hintergrundmuster im Dialog folgen der Auswahl. `set_design` hält Kompatibilitätsspiegel aktuell; aus alten Werten wird bei fehlendem Design einmalig das passende Design abgeleitet. |
| Darstellung → Erscheinungsbild | `background_color` Auswahl `default`, `backdrops` Objekt leer | Farbrolle aus `appearance.BACKGROUND_CHOICES`; je Design nur bekannte `backdrop`-Presets, keine beliebigen Nutzerbildpfade. Presets haben lokale Miniaturvorschauen. Die Wahl eines Presets setzt die Hintergrundfarbe auf die Designvorgabe. |
| Darstellung → Erscheinungsbild | `ui_font_family` Text leer, `ui_font_size` Auswahl `mittel`, `ui_font_weight` Auswahl `Automatisch` | Familie über `font_catalog.style_for` und Hostfont-Auswahl, gespeicherter Text auf 120 Zeichen begrenzt; Größe und Gewicht aus den Hosttabellen. Schriftcaches, Theme und Ansicht werden nach Übernahme aktualisiert. |
| Navigation → Bedienung | `sidebar_sections_visible` Objekt mit allen Bereichen sichtbar; `sidebar_section_order` Liste; `sidebar_open_targets` Objekt mit Hauptansicht als Ziel | Drei zusammengehörende Schlüssel, `sidebar_policy.normalize_visibility/normalize_section_order/normalize_open_targets` und vorhandene Standardreihenfolge. „Bereiche zurücksetzen“ bearbeitet den Entwurf und wird erst beim Speichern wirksam. |
| Aufgaben → Bedienung | `action_feedback` Auswahl `auto`, `animations_enabled` bool wahr, `show_hints` bool falsch | Rückmeldungsstufen stammen aus `ACTION_FEEDBACK_KEYS`; `auto` hängt vom Design ab. Aus `view_hints` wird bei fehlendem gültigem Schalter die alte Wahl migriert. Kompakte und schmale Ansichten unterdrücken Hinweise unabhängig vom Schalter. |
| Aufgaben → Daten und Speicher | `history_enabled` bool wahr | Aktiviert das Änderungsprotokoll. Undo-/Redo-Stapel und ihre Lebensdauer sind kein Format-2-Dialogfeld. |
| Tagesplanung → App-Funktionen | `daily_goal` int 5, `daily_capacity_minutes` int 0, `calendar_buffer_minutes` int 0 | Ganze Werte ab null bis `DAILY_GOAL_MAX`, `DAILY_CAPACITY_MAX` bzw. `CALENDAR_BUFFER_MAX`; null deaktiviert den jeweiligen Effekt. |
| Tagesplanung → App-Funktionen | `daily_capacity_by_weekday` Liste mit sieben Nullwerten | Sieben Positionen, je `None` (allgemeine Kapazität) oder ganze Minuten zwischen null und `DAILY_CAPACITY_MAX`. |
| Benachrichtigungen → Bedienung | `reminder_attention` bool wahr, `system_notifications` bool falsch | Zustellung nutzt vorhandene Plattformfähigkeiten; Testaktion ist unabhängig vom Entwurf. |
| Sprache → Allgemein | `language` Auswahl `system` | `system`, `de`, `en`; Sprachwechsel aktualisiert Menüs, Vorlagen und Ansichten. Neustarthinweis für feste Leisten bleibt erhalten. |

### Host-Aktionen und Pfade außerhalb des Hauptdialogs

| Aktion und Ziel | Eigene Werte und Regeln |
|---|---|
| Startseite einrichten → App-Funktionen | `home_tile_order`, `home_tiles_hidden` (Listen, Standardauswahl über `home_tiles.normalize`), `home_columns` (`auto`), `home_calendar_mode` (`month`), `home_density` (`normal`) und der geteilte Schalter `show_home_stats`. Hostdialog speichert unmittelbar nach eigener Bestätigung. Kachelmenüs pflegen getrennt `home_filter_tiles` (Liste gültiger Filter-IDs, leer). `home_tile_span` (Objekt gültiger Kachelgrößen, leer) wird in beiden Einstiegen gepflegt. |
| Tageshinweise → App-Funktionen | `daily_hints` (Konfigurationsobjekt, fehlender Schlüssel verwendet `daily_hints.normalize`); interner `daily_hint_state` (Objekt, fehlender Schlüssel, Tagesstatus und Zurückstellen). |
| Kalender als Belegzeiten → App-Funktionen | `busy_calendar` (Konfigurationsobjekt, fehlender Schlüssel; `busy_calendar.normalize_config`). Auswahl und Validierung des Imports verbleiben im Hostdialog. |
| Systemmitteilung testen → Bedienung | Löst die vorhandene native Probe aus und schreibt keinen Einstellungswert. |
| Datenordner wechseln → Daten und Speicher | Verwendet die vorhandene Datenordneraktion und deren Konfigurationspfad außerhalb von `settings.json`. |

Andere Nutzereinstellungen behalten ihre vorhandenen, kontextgebundenen Einstiege aus M160. Dazu zählen Tabellenlayout und Sortierung, Listenansicht, Ordner/Karten, Zeichnen und Paletten, Pinboards, Filter, Austauschrezepte, Fokusdauer, Tagesansicht, Seitenfavoriten und Seitenbreite, Leistenmodus sowie die Monogrammfarbe. Sie werden bei G6.3 weder als zweite zentrale Einstellung angelegt noch durch einen Registry-Standard überschrieben. Ihre Typen und Standardwerte folgen dem gleichen Format-2-Normalisierer. Für die optionalen Werte nutzt `exchange_recipes` eine leere Liste am Katalogeintritt, `filter_mode` die gespeicherte Auswahl oder den früheren `hide_done`-Schalter und `plan_day_grid` ein fehlendes Feld als falsch.

| Heutiger Kontext für externe Einstellungen | Typ, Standard und Validierung |
|---|---|
| Startseite | `home_filter_tiles`: Liste leer; gültige gespeicherte Filter, bis `MAX_HOME_FILTER_TILES`. |
| Listen-/Ordnerübersicht und Tabelle | `library_card_size`: Auswahl `medium` (small/medium/large). `list_detail_mode`: Auswahl `standard` aus `LIST_DETAIL_MODES`. `list_group_by`: Objekt leer, bekannte Gruppenfelder und begrenzte Liste. `table_columns`: Objekt leer, bekannte Spalten je Liste, Titel bleibt. `table_nesting`: Objekt leer, je Liste nur `nested`. `table_sort`: Objekt leer, bekannte Spalte und `asc/desc` je Liste. `filter_mode`: optionale Auswahl all/open, alter Schalter `hide_done` als Rückfall. |
| Seiten, Galerie und Pinnwand | `page_favorites`: Liste leer, eindeutige gültige Zeichenketten. `pinned_pages`: Liste leer, eindeutige Listen-/Ordner-IDs mit Obergrenze. `page_full_width`: bool falsch. `gallery_tile_size`: Objekt leer mit zulässiger Größenwahl je Galerie. `pinboards`: Objekt leer, bestehender Pinnwand-Normalisierer und `pinboard_pages.persist`. |
| Seitenleiste und Profil | `sidebar_visible` bool wahr, `sidebar_narrow` bool falsch; beide über Host-Toggle und spätere Workspace-Migration. `profile_logo_color`: Auswahl `accent` aus `LIST_COLOR_KEYS`, separate Farbwahl am Monogramm. |
| Aufgaben, Fokus und Tagesplan | `focus_minutes`: int 25, `focus_timer.normalize_minutes`. `today_routines`: Liste leer, `routines.normalize_selection`. `plan_day_grid`: bool, fehlt bis zur Ansichtswahl und gilt dann als falsch. |
| Zeichnung und Austausch | `drawing_tools`: Objekt, Profil/Palette/Vorschau aus `normalize_drawing_tools`, begrenzte gültige Farb- und Palettenwerte. `exchange_recipes`: optionale Liste, der Rezeptkatalog validiert und normalisiert Datensätze. |
| Gespeicherte Filter und Ansichten | `saved_filters`: Liste leer, Filter-Normalisierer mit Erhalt additiver Felder. `saved_view_conditions_v1` und `saved_view_layouts_v1`: Objekte leer, normalisiert durch `SavedFilters.normalize_settings` mit kompatiblen Ansichtsdefinitionen. |

Für diese externen Pfade gilt weiter die Lokalisierung des bestehenden Menüs oder Dialogs. Sie wirken am jeweiligen Kontext oder nach Rückkehr in die konfigurierte Ansicht. G6.1 führt keinen neuen Vorschau- oder Neustartpfad ein. T400 prüft ihre Inventarzuordnung; die Verhaltensprüfung verbleibt in den bestehenden Bereichstests.

Interne Werte haben keine D114-Kategorie, eigene Vorschau oder Lokalisierung. Dazu gehören die letzte Ansicht und Auswahl, Fenster-/Breitenzustand, Tab-/Navigationszustände, Aktivitätszähler, Gismo-Zustand, Timer und Formatmarken. `active_folder_id`, `active_list_id`, `view_mode` und `title` werden beim Speichern aus dem aktuellen Hostzustand geschrieben. Fehlende Auswahl-IDs sind leer, die Rückfallansicht ist `list`, der Titel hat den lokalisierten Standard „Meine Liste“. `release_notes_seen` ist eine optionale, geprüfte Versionsmarke. `data_format_written` ist eine interne optionale Ganzzahl und wird erst bei einer nicht leeren Sammlung gesetzt. Eine ältere wiedergefundene Aufgabenfassung löst damit den vorhandenen Wiederherstellungshinweis aus. `today_plan` und `today_plan_migrated` erhalten den bestehenden Import in die Tagesplanung. Die vier `home_tiles_*`-Migrationsmarken verhindern erneutes Ausblenden neuer Kacheln. `view_hints` wird übernommen und entfernt, `mascot_name` und `mascot_playful` werden planmäßig entfernt. Unbekannte additive Schlüssel bleiben beim Laden und Speichern erhalten.

### Vertrag für den nächsten Schnitt

M160 erzeugt **25 skalare Settings**. Sechs zusammengesetzte Felder (Designpaar, Hintergründe, drei Seitenleistenfelder und Wochenkapazität) verwenden eigene Host-Routen. Die Shell unterstützt nur bool, int, float, str und choice. Der Adapter muss die zusammengesetzten Werte als solche erhalten. Er darf sie weder als zweite persistente Quelle noch als unvalidierte Freitextwerte anlegen. Die Felder `design`, `startup_list_id` und `ui_font_family` haben bereits eine skalare Registry-Definition und zusätzlich eine Renderer-Zuordnung. Optionstexte sind im jeweiligen Host-Lokalisierungspfad zu übernehmen.

`show_settings_dialog` besitzt einen modalen Entwurf für seine Felder. Beim Speichern validiert er zuerst und springt bei Fehlern zur passenden Kategorie zurück. Er setzt dann Design und Sprache, schreibt über `save_settings(show_error=True)` und stellt bei Fehlschlag Einstellungen, Design, Theme und Sprache wieder her. Erfolgreich gespeicherte Werte lösen Font-, Theme-, Menü-, Vorlagen-, Seitenleisten- und Ansichtsaktualisierung aus. Abbrechen/Escape verwerfen Dialogfelder. Separat bestätigte Host-Aktionen besitzen schon heute eigene Wirkungen. Der nächste Schnitt muss deren Verhältnis zum Elternentwurf ausdrücklich absichern, damit ein alter Entwurf keinen bestätigten Unterdialogwert überschreibt.

## 6. Produktinformationen und Lizenzgrundlage

**Produktinformationen (D114/G2).** Glide zeigt „Über Glide“ und die Produktfamilie bereits über `ProductAboutView` und `PortfolioView` aus der gemeinsamen Katalogquelle (`glide_shell/ECOSYSTEM_CATALOG.json`, Katalog 2026.12.07), offline, Links nur nach Klick. Offen ist nur die Platzierung als Kategorien „Über diese App“ und „Weitere Projekte“ im gemeinsamen Einstellungsrahmen (`product_pages`). Native Info-Menüeinträge bleiben Einstiegspunkte und öffnen dann die Kategorie. Doppelpflege ist ausgeschlossen, solange beide Wege dieselbe Katalogquelle lesen.

**Lizenz (D114/G3).** Erhalten bleiben `glide_shell.licensing` und `glide_bento.license_view` als technische Grundlage ohne Kommerzialisierung. Nicht freigegeben und in diesem Plan nicht vorgesehen: Bezahlschranken, Einschränkung kostenloser Funktionen, Preise, Kaufprozesse, Produktionsschlüssel, Lizenzserver, Gerätebindung, Telemetrie, neue Laufzeitabhängigkeiten. Eine Einbindung der Lizenzseite in Glide (G6.5) wäre rein darstellend (Stufe „Free“, keine gesperrte Funktion) und braucht Owner-Entscheidung 4.

## 7. Implementierungsplan G6.1 bis G6.6

**Stand nach G6.3.** PR #250 ist auf `a5f6a769` mit grünen Main-Nachweisen integriert. Die bestehende Paritätsmatrix bleibt Referenz. M2 verwendet den am 13.12.2026 freigegebenen Format-2-Pin und qualifiziert die bereits vorhandenen Einstellungsadapter der Folgeprodukte. Die [Auftragsmatrix](Glide_Entwicklungsplan.md#m2--readiness-und-getrennte-freigaben) führt den nächsten jeweiligen Schnitt. [Checkpoint und Belege](../01_Repository/Glide/docs/07_QA_BERICHT.md#m1-und-checkpoint-nachweis).

Reihenfolge: G6.1 → G6.3 → G6.2 → G6.4 → G6.5 → G6.6. G6.3 verwendet den bestehenden Menüeinstieg und benötigt G6.2 technisch nicht. Jedes Paket ist ein eigener Pull Request gegen Main, ohne Force-Push, mit voller Matrix. **Die produktiven Pakete G6.2, G6.4 und G6.5 starten erst nach der jeweiligen Owner-Freigabe.** Die Versionsfolgen folgen D104: nur tatsächlich weiterentwickelte Komponenten wechseln; das Glide-System führt eine neue Katalogversion je inhaltlicher Katalogänderung (siehe Abschnitt 10).

### G6.1 Integrationsvertrag und Einstellungsinventar

In Main `181a3df8` über #249 integriert. M160 legt Kategorien, Aktionen und Renderer-Zuordnungen fest. T400 sichert Abdeckung, Quellen für Standardwerte und Datenkompatibilität ab. Der Stand ist die Grundlage für G6.3.

### G6.2 Seitenleisten- und Workspace-Integration (D113)

- **Ziel:** Glide nutzt die gemeinsamen Seitenleistenzustände, die feste Einstellungs-Fußzeile und `ScrollRouter`, ohne Funktionsverlust (Listenbaum, Ordner, Ziehen, Suche, Tastaturbedienung).
- **Dateien:** `app.pyw` (Seitenleistenaufbau), `sidebar_policy.py`, möglicherweise neues Glide-Adaptermodul; ggf. Shell-Erweiterung `glide_shell/workspaces.py`.
- **Vorhanden:** `WorkspaceHost`, Zustandsmigration `migrate_sidebar_state` (übernimmt `sidebar_visible`/`sidebar_narrow`), T393, Referenzhosts. **Kern der Entscheidung:** Glides Seitenleiste ist ein Listenbaum mit Ziehen; `Workspace` modelliert Arbeitsbereiche mit Ansicht. Entweder Glide hängt seinen Baum als Navigationsinhalt in den Host (kleiner Eingriff, Shell bleibt frei von Glide-Logik) oder die Shell erhält einen allgemeinen Navigationsbaum-Baustein (größer, wiederverwendbar für STEPS).
- **Abhängigkeiten:** G6.1, Owner-Entscheidung 2. **Versionen:** Ausgangspunkt Shell 0.18.0/Bento 0.9.0. Nur bei einer tatsächlichen Framework-Erweiterung wird nach D104 die betroffene Komponentenversion weitergeführt. App und System folgen ihren eigenen D104-Verträgen. **Daten:** Einstellungen `sidebar_*` werden gelesen und migriert; Format unverändert, Migration muss rückwärtskompatibel bleiben (ältere Glide-Fassungen lesen dieselbe Datei). **Designsystem:** Seitenleistenvertrag D113 gilt unverändert.
- **Fortschritt G6.2 (Variante B + R09 – endgültiger Abschluss, 18.12.2026, System V1.138.3 / Shell 0.21.1):** Auf Basis von `a2a08302` (produktiv integriertes `WorkspaceHost` mit `show_actionbar=False`, `show_status=False`, flachem `host.area`-Aufbau und realem R08-Dreifachumschalter `sidebar_toggle_button`) wurde nach ausdrücklicher Inhaberfreigabe für Variante B das redundante Kopf-Zahnrad `ListApp.settings_button` (samt `ui.create_ui.settings_design_profile_and`) entfernt und die D113-Ausnahme geschlossen; anschließend stellte R09 in `home_more_actions()` den Zweier-Tupel-Vertrag für `show_home_more_menu()` wieder her (unter vollständigem Erhalt von `menubar_structure()`, `Cmd/Strg+,` und `::tk::mac::ShowPreferences`). Die rechte Kopfflucht richtet den ersten sichtbaren Knopf bündig auf `(0, 0)` aus; `Cmd/Strg+,` (`<Command-comma>`/`<Control-comma>`) und macOS `::tk::mac::ShowPreferences` sowie `core_accessibility`-Bindungen für die Seitenleisten-Fußzeile in `sidebar_host.py` ergänzen die Einstellungszugänge neben Fußzeile (erweitert/kompakt), Anwendungsmenü, Überlaufmenü und Kompaktmodus-Menü. `T407` (`test_g62_workspace_integration.py`, `test_17` und `test_18`) und `test_features325.py` prüfen reale Bedienereignisse über sämtliche Einstellungszugänge (inkl. Startseiten-„Weitere“-Menü DE/EN), Kopfgeometrie, Fokus, Accessibility, DE/EN, Light/Dark und Neustart-Persistenz unter nativem Aqua-Tk. Die Remote-Plattformmatrix wurde inzwischen bestanden: PR #263 ist am 18.12.2026 als Main `4e56d56c` integriert (Tree identisch mit R10 `6d7c3a12`; Belege im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md)). Die persönliche Sichtabnahme des integrierten Main ist offen.
- **Prüfung:** T393, Glide-Seitenleistentests, `test_tempo33319` (Seitenleistenaufbau je Aktion höchstens einmal), Tastatur- und Fokustests, Windows-/macOS-Sichtprüfung, Mausrad und Trackpad nativ. **Abnahme:** keine Regression der Listennavigation; Zustände persistieren; Fußzeile erreichbar auch bei ausgeblendeter Leiste. **Risiken:** hoch (zentrale Oberfläche, Performanceziele der Seitenleiste). **Rollback:** Schalter im Adapter, Rückkehr zur alten Seitenleiste; Revert. **Owner:** Entscheidungen 1 und 2.

### G6.3 Gemeinsame Einstellungsoberfläche

Der reguläre Einstieg `ListApp.show_settings_dialog` verwendet `SettingsView`, M160, den Tk-freien Hostadapter M161 und die Renderer-Komposition M162. Der vorherige Dialog ist über die Git-Basis `181a3df8` nachvollziehbar. Rückweg beim Integrationsversuch ist der Revert.

Die erste Spalte der Paritätstabelle in Abschnitt 5 nennt den bisherigen und den neuen Einstiegsweg. Typ, Altvalidierung, Persistenz und bisherige Wirkung stehen pro Feld beziehungsweise Aktion in derselben Tabelle. G6.3 verwendet die dort genannten Typen, Grenzen, Datenpfade und Host-Effekte. Für alle Zeilen prüft T400 die Zuordnung. T401 prüft Host-Validierung, Format-2-Übernahme und Konfliktabgleich. T402 und die weitergeführten Produktregressionen prüfen die produktiven Bedienwege. „Aus“ für die Designautomatik bleibt auf Platte ein fehlender Schlüssel. Leere Wochentage bleiben `None`, null Minuten bleiben `0`.

| Zusätzlicher Paritätsbeleg | G6.3-Verhalten |
|---|---|
| Startauswahl und Startlisten-ID | Bedingte Anzeige und eigene ID-Auswahl mit stabiler Zuordnung bei gleichen Listennamen. Ein ungültiges Ziel führt vor dem Speichern zum Feld zurück. Die geladene Altdatei behält Glides bisherigen Start-Fallback. |
| Profil, Akzent und Schrift | Profilvalidierung im Entwurf. Monogramm- und Schriftmuster im Dialog. Die produktive Schrift und der Akzent werden nach dem Speichern aktualisiert. |
| Design, Automatik und Hintergrund | Paarbildung, Systemauflösung, Spiegel über `set_design`, je Design dieselben Hintergrundmuster. Auswahl eines Musters setzt weiterhin die Hintergrundfarbe auf den Designstandard. |
| Seitenleistenwerte | Sichtbarkeit und Reihenfolge im gemeinsamen Editor. Öffnungsziele aus dem bestehenden Seitenleistenpfad werden geladen und beim Zurücksetzen wie bisher auf Hauptansicht gesetzt. |
| Startseitenkonfiguration | Bestätigt der Unterdialog, übernimmt der Hauptentwurf dessen `show_home_stats` und hält übrige Eingaben. Einschalten des Hauptschalters blendet die Statistik-Kachel wieder ein. |
| Sonstige Host-Aktionen | Tageshinweise, Belegkalender, Systemmitteilungsprobe und Datenordnerwechsel nutzen ihre bisherigen Bestätigungs- und Speicherwege. |
| Abbruch, Standard und Validierung | Esc/Abbrechen beenden den Hauptentwurf. Standard wirkt auf die aktive Kategorie. Fehler behalten Rohtext und springen zum betroffenen Feld. Speicherfehler behalten den Entwurf und lassen Sprache und Theme beim Vorzustand. |

D104: System V1.133.0, Shell 0.18.0 (strukturierte Entwurfswerte, Rohtext, Abgleich), Bento 0.9.0 (Host-Aktionen je Karte, Fehlerfokus, lokales Scrollen). Der App-Kandidat bleibt 1.3.1. Die Formate bleiben 27/2/2/2. Prüfstand und Grenzen führt der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#d114g63--produktive-einstellungen-12122026).

### G6.4 Produktidentität und weitere Projekte

- **Stand 19.12.2026:** integriert über PR #265 (Main `b6143008`), System V1.139.0, `product_identity.py` (M164), `T408`, `T402` (12), Remote-Matrix und native macOS-Vollprüfung grün.
- **Ziel:** „Über diese App“ und „Weitere Projekte“ als Kategorien im Einstellungsrahmen über `product_pages`; Info-Menüeinträge öffnen die Kategorien; alte Einzeldialoge entfallen, sobald gleichwertig.
- **Dateien:** `app.pyw` (`show_about_dialog` und `show_more_programs`, Stand Main `4e56d56c` ab Zeile 72780 bzw. 72905; Einstellungsdialog `settings_dialog.py` ohne `pages=`), Menüaufbau. **Vorhanden:** `ProductAboutView`, Katalog, T396. **Abhängigkeiten:** G6.3. **Versionen:** App, System; Katalogversion nur bei Katalogänderung. **Daten:** keine. **Prüfung:** T396, Offline-Test, Link-Verhalten nur nach Klick, Lokalisierung DE/EN. **Abnahme:** keine doppelte Produktpflege, gleiche Inhalte wie heute. **Risiko:** niedrig bis mittel. **Rollback:** Revert; alte Dialoge bleiben bis dahin erreichbar. **Owner:** Entscheidung 1.

### G6.5 Lizenzdarstellung (nur Darstellung)

- **Stand 18.12.2026: bewusst zurückgestellt durch Inhaberentscheidung; nicht umgesetzt, keine Premium-Kategorie.** Die Bausteine bleiben samt Tests erhalten.
- **Ziel:** `LicenseView` als Kategorie „Lizenz und Premium“, nur wenn Owner es freigibt; Anzeige „Free“, keine gesperrte Funktion, `RejectingVerifier` als Standard.
- **Abhängigkeiten:** G6.3, Owner-Entscheidung 4. **Prüfung:** T397/T398 plus Test „keine bisher freie Funktion wird gesperrt“. **Risiko:** rechtlich-kommerziell, nicht technisch. **Rollback:** Kategorie nicht registrieren. **Nicht Teil:** Schlüssel, Server, Preise, Bezahlschranken.

### G6.6 Systemübergreifende Integration und Qualifikation

- **Ziel:** Abschluss: Glide-System, Shell, Bento, Designrichtlinien, Architekturverträge, Integrationsmanifeste, Python-Lieferung, neuer Framework-Checkpoint aus dem qualifizierten Main, native Bedienprüfung, Dokumentationsabgleich, 22-Punkte-Abschlussregel.
- **Prüfung:** volle Matrix (Linux, Windows, macOS-Paket, CodeQL), `abgleich_07`, `framework_checkpoint --pruefen`, native Läufe auf macOS und Windows, Screenreader-Abnahme (offen seit D58/D96), Windows-DPI. **Risiko:** Aufwand der nativen Abnahme. **Rollback:** Checkpoint `bcdd407c191fa8b2` bleibt gültig, bis ein neuer qualifiziert ist.

## 8. Erforderliche Owner-Entscheidungen

1. **Freigabe der produktiven G6-Host-Umstellung** je offenem Paket (G6.2, G6.4, G6.5). G6.3 ist über #250 qualifiziert integriert.
2. **Seitenleiste (Variante A durch Inhaber am 17.12.2026 entschieden und produktiv freigegeben; Variante B + R09/R10 am 18.12.2026 nachgeführt, System V1.138.4, Shell 0.21.2):** Glides Listenbaum wird über einen neutralen `WorkspaceHost`-Vertrag (`navigation_factory`) und `sidebar_host.py` (M163) produktiv in `ListApp.create_ui()` eingehängt, kein neuer universeller Navigationsbaum in der Shell. Remote-CI (Linux x64, Windows x64, macOS-Paket) ist auf Main `4e56d56c` bestanden; die erneute persönliche Sichtabnahme des integrierten Stands bleibt offen.
3. **Reihenfolge umgesetzt:** G6.3 ging über #250 der separat freizugebenden Seitenleistenintegration G6.2 voraus.
4. **Lizenzseite sichtbar machen?** Ja/Nein, und welche Wortwahl. Dazu die Auswahl einer Signaturbibliothek und das kommerzielle Modell (ausdrücklich nicht Teil dieses Plans).
5. **G6.1 abgeschlossen.** [PR #249](https://github.com/n05a-design/glide-to-do/pull/249), Main-Qualifikation und Checkpoint sind dokumentiert. Die Freigabe des neueren M2-Übernahmepins bleibt getrennt.

## 9. Reference-Edition-Bewertung: Abweichungen je Ebene

Diese Tabelle dokumentiert den historischen Reference-Edition-Befund vor G6.3. Den heutigen Stand und die Restpakete führt Abschnitt 7.

| Abweichung | Beleg | Ebene |
|---|---|---|
| Eigener Einstellungsdialog statt `SettingsView` | `app.pyw:33604` ff. | Glide-Fachanwendung (G6.3) |
| Eigene Seitenleiste statt `WorkspaceHost`, eigenes Mausrad statt `ScrollRouter` | `update_sidebar_list`, `bind_mousewheel` | Glide-Fachanwendung; Frage nach Shell-Erweiterung (Owner-Entscheidung 2) |
| Produktinfo außerhalb der Einstellungskategorien | `app.pyw:73781`, `73914` | Glide-Fachanwendung (G6.4) |
| Seiteneditor: Restmarkierung und Ansichtssprung nach Mehrfach-Bildeinfügen | reproduziert, Ursache und Korrektur in PR #247 | Glide-Fachanwendung, integriert über #247 (kein Zusammenhang mit `ScrollRouter` gefunden) |
| Speicherfehlermeldung nannte pauschal die Datensperre | PR #246 | Glide-Fachanwendung, integriert über #246 |
| Keine native Bedienprüfung für D113/D114, Screenreader, Windows-DPI, persönliche Abnahme | QA-Bericht, Abschnitte „Nicht geprüft“ | Prüfarchitektur |
| Versionsfortschreibung des Systemregisters bei Katalogänderungen (WA-62: M158, T392 ohne Systemversionswechsel) | `GLIDE_SYSTEM_VERSION` 1.131.0 vor und nach WA-62 | Prüfarchitektur / Dokumentationspflege (Abschnitt 10) |

Nicht in diesem Lauf bewertet, daher offen: Typografie, Abstände, Farbkontraste in allen Designs, Schriftgrößen, DPI-Skalierung, responsive Geometrie, Kalender, Wissensbereiche, Quicksuche, Kontextmenüs und Dialoge im Einzelnen, Lade-, Leer- und Fehlerzustände im Einzelnen, Performance außerhalb der gemessenen Mehrfachauswahl. Dafür fehlt die native Bedienprüfung; sie lässt sich nicht aus dem Quelltext ersetzen.

## 10. D104 und Checkpoint

Der Katalogschritt **V1.132.0 (Minor)** bündelt M158/T392, M159/T399, Speicherfehler-/R6-Nachträge und M160/T400. Das Register definiert neue Modul- oder Prüfdefinitionen als Minor. Die frühere Patch-Empfehlung V1.131.1 ist damit überholt. App 1.3.1, Shell 0.17.0, Bento 0.8.0, Aufgabenformat 27 und die Formate Einstellungen/Austausch/Checkpoint jeweils 2 behalten ihren Stand.

Der G6.1-Katalogwechsel betraf die Vertragsdokumente. Die Shell-/Bento-Laufzeitdateien blieben bytegleich. Die historischen Checkpoints `bcdd407c191fa8b2` und `d644a9a2c7c0f231352d825a585fbb76b80050eb758648ddaff68f72dad17eb4` bleiben erhalten. Der G6.1-Format-2-Checkpoint stammt aus Git-Blobs von Main `181a3df891dc60f09a48497b8480a56610a05777`. Der Wiederherstellungsnachweis liegt im OneDrive-Archiv unter `g6-1-main-2026-12-12/WIEDERHERSTELLUNG.md`.

Für G6.3 liegt der verifizierte Format-2-Kandidat `e48097d4b5fd3d255dcb46e9cf20083e8a741aeee486b2f5c0d9bfe025463f7f` aus qualifiziertem Main `a5f6a769da63e1af63e2c3eeead26c17c7588897` vor. Er führt System V1.133.0, Shell 0.18.0 und Bento 0.9.0. Gegenüber PR #251 sind 60 der 71 Git-Blob-Nutzdateien bytegleich. Elf Framework-Dokumente ändern sich, darunter die verteilten Shell- und Bento-Designverträge für D115. Laufzeit, Werkzeuge, Lizenz und Ressourcen sind in den verglichenen Checkpoint-Dateien bytegleich. Die zwei generierten Paketmanifeste gehören zur exakten Kandidatenherkunft. D116 bleibt ein Glide-Folgeauftrag im Entscheidungsregister. Die [QA-Belege](../01_Repository/Glide/docs/07_QA_BERICHT.md#m1-und-checkpoint-nachweis) führen die Manifest-Hashes.

Der aktuelle [D115-Nachfolgecheckpoint](../01_Repository/Glide/docs/07_QA_BERICHT.md#m2-checkpoint-nach-auftrag-02) `d10a92005e2e2c50…` aus qualifiziertem Main `448515ff` führt diese elf Änderungen. Der Inhaber hat ihn am 13.12.2026 als verbindlichen M2-Pin freigegeben. Für jede produktive Host-Übernahme gilt die separate Auftragsfreigabe. Die technische Umsetzung von D115 und D116 ist ein späterer Arbeitsschnitt.

## 11. Nicht geprüft und offen

Native Bedienung auf macOS und Windows (Maus, Trackpad, Tastatur, Fokus, DPI), Screenreader, persönliche Abnahme, A10, die OneDrive-Cloud-Verfügbarkeit des Archivs, alle Eigenschaften der Abschnitt-9-Liste „nicht bewertet“. P08 bleibt BLOCKIERT, PDF-Fail-close aktiv, M15 deaktiviert, Aufgabenformat 27, Austauschformat 2, Checkpoint-Format 2 unverändert.

<a id="11-restmatrix-g66-stand-18122026"></a>

## 12. Restmatrix G6.6

**Vorbereitung 1.4.5 am 26.12.2026** Beide Host-Branches verwenden weiterhin c4f322ae. Unter Windows bestanden die Host-Prüfer. Separate lokale Importe aus Glide #319 mit Shell 0.24.1 und Bento 0.12.0 dienten der Kompatibilitätsprobe. Für Etappe B fehlen qualifizierter Format-2-Checkpoint, Wiederherstellung, Paket- und Rückkehrproben sowie Freigaben.

- [STEPS 4a9d6c03](https://github.com/n05a-design/steps/commit/4a9d6c030e0aa4eab37492c7db467875c5258915) · 15 Workspace-Tests auf dem Pin. Bei 480 px erhielt Schließen in DE zunächst 40 von 93 px. Mit den neueren Bibliotheken 93 von 93, DE und EN bei 480 → 960 → 480 ohne Überlappung. Über PR #339 in `main` (`46379777`) integriert und durch `Native Development Builds` (`52024460826`, Windows/Ubuntu/macOS grün) nachqualifiziert; Pin `c4f322ae` unverändert.
- [Chess & Chains 1aa9d6bc](https://github.com/n05a-design/chess-and-chains/commit/1aa9d6bc5b85a1995d9bc31ef93c1b46c783f84d) · sechs gezielte Tests auf dem Pin und vier Fokus- und Größenproben mit den neueren Bibliotheken bestanden. Über PR #107 in `main` (`3198af7d`) integriert und in `Checks` (`52023598046`, 33/33 Jobs grün) bestätigt; Pin `c4f322ae` unverändert.

Stand 25.12.2026. Diese Fassung ersetzt die Restmatrix vom 18.12.2026; deren Wortlaut steht im [Stand v1.4.1](https://github.com/n05a-design/glide-to-do/blob/effa859ac649b7bea8a0a08b3ab7e3ef8f4ba643/00_Arbeitsvorbereitung/Glide_G6_Integrationsmatrix_und_Plan.md). Vorabproben und Messwerte stammen von Linux mit Tk 8.6, Xvfb und künstlichen Daten. Sie ersetzen keine native Prüfung und keine persönliche Abnahme.

**Ergebnis.** Der Glide-Anteil von G6.6 ist bis auf die nativen Abnahmen ausgeführt. Etappe A von E07-A und E07-B ist seit dem 25.12.2026 in `main` beider Hosts, native Abnahme und Etappe B sind offen. G6.6 ist deshalb insgesamt **nicht abgeschlossen**. G6.5 bleibt durch Inhaberentscheidung zurückgestellt und blockiert G6.6 nicht.

### 12.1 Checkpoint c4f322ae

| Nachweis | Ergebnis |
|---|---|
| Kennung und Quelle | `c4f322ae26da1d21b410c47d52525995ed097c2180b85c2d8c5e2cf5adadb4dd` aus `effa859ac649b7bea8a0a08b3ab7e3ef8f4ba643` (Tag `v1.4.1`), Tree `599f30220d8b6d3e62cf3459fa854e7fe6a16a6d` |
| Quelle qualifiziert | Main-Lauf „Glide-Prüfung“ `51710428660`, CodeQL, Dokumentation und macOS-Paket auf demselben Commit erfolgreich |
| Vertrag | Format 2, `git-blobs`, `posix-path-codepoint`, 75 Dateien, keine lokalen Abweichungen |
| Fassungen | Shell 0.23.2 (kompatibel seit 0.6.2), Bento 0.11.0 (verlangt Shell ab 0.19.1), Glide-System V1.141.21, Glide 1.4.1, Katalog `2026.12.15` |
| Schnittstellen | Gegenüber 0.6.2, 0.17.0 und 0.18.0 nur Ergänzungen, nichts entfernt oder in der Signatur geändert. Datenformate unverändert |
| Reproduzierbarkeit | Vier Erzeugungen mit Python 3.11, 3.12 und 3.13 und verschiedenen Vergleichsbasen ergeben dieselbe Kennung. `--pruefen`: „unverändert“ |
| Isolierte Wiederherstellung | Aus einer Kopie außerhalb des Repositorys: Shell-Selbsttest 16/16, Bento-Selbsttest 16/16. T375 und T376 bestanden, einschließlich Aktualisierung von 0.6.2 und bytegenauem Rückweg |
| Python 3.11 | Alle Dateien lassen sich mit 3.11 einlesen. Der Import mit Oberfläche ist dort mangels Tk nicht geprüft |
| Inhalt | Beide Pakete mit MPL-2.0-Lizenztext, Markenressourcen, Katalog, Anleitungen DE/EN für Aktualisierung, Neuprojekte und Migration, KI-Startprompt, `shell_uebernehmen.py`, `framework_checkpoint.py` |
| Manifest | [Glide_Framework_Checkpoint_1.4.1_release_effa859a.json](Checkpoints/Glide_Framework_Checkpoint_1.4.1_release_effa859a.json) mit SHA-256 je Datei |
| Unterschied zum Vorgänger `f5083096` | Im Programmcode nur `modal_session.py` (HQA-018) und `window_geometry.py` (`place_over`, HQA-021), dazu Versionen und Dokumente |

Der Checkpoint ist der **Kandidat für die erste Ökosystem-Synchronisierung**. Er schließt die Unified Foundation nicht ab. Der Abschluss-Checkpoint entsteht erst nach M3.4.5. Frühere Checkpoints und ihre Manifeste bleiben unverändert. Eine Freigabe als Consumer-Pin ist nicht erteilt.

Grenzen des Werkzeugs: Der Quellcommit geht in die Kennung ein. Ein Checkpoint aus einem späteren Commit hat deshalb auch bei gleichem Framework-Inhalt eine andere Kennung; verbindlich ist nur die Erzeugung mit `--commit effa859a…`. Der Schnittstellenvergleich erfasst nur die Shell und keine Verhaltensänderung. Der feste Text `known_limitations` im Manifest beschreibt einen älteren Produktivstand; maßgeblich ist Abschnitt 12.2. `verification` ist leer, die Nachweise stehen hier.

### 12.2 Drei Produkte im Vergleich

| Aspekt | Glide | STEPS | Chess & Chains |
|---|---|---|---|
| Gelesener Stand vor Etappe A | `effa859a`, 1.4.1 | Main `c5454161`, 0.10.0-dev | Main `f2148acd` |
| Framework-Stand vor Etappe A | Quelle selbst: Shell 0.23.2, Bento 0.11.0 | `240d2b60` aus `3c43321b`: Shell 0.17.0, Bento 0.8.0, System V1.131.0 | `6fbd4ecd` aus `49f05a1a`: Shell 0.18.0, Bento 0.9.1, System V1.133.2 |
| Ziel | `c4f322ae`, erfüllt | `c4f322ae`, erfüllt in Main `2affc41d` nach Auftrag [E07-A](Ecosystem/E07A_STEPS_Integration.md) | `c4f322ae`, erfüllt in Main `c550a864` nach Auftrag [E07-B](Ecosystem/E07B_Chess_and_Chains_Integration.md) |
| Produktive Einsatzorte | AppHost, WorkspaceHost, HeaderCard, SettingsView, Produktseiten, SymbolPicker, BoundedCache, BentoGrid in der Projektübersicht, `modal_session` | AppHost, WorkspaceHost, SettingsView, Produktseiten, ThemeProvider, BentoGrid und Karten der Startseite, Galerie, `action_picker` | AppHost, WorkspaceHost, HeaderCard, SettingsView, Produktseiten, ThemeProvider, BentoGrid, Galerie, SymbolPicker, BoundedCache, TaskQueue, ScrollRouter |
| Schnittstellen zum Ziel | identisch | nur Ergänzungen, Hostcode lief unverändert | nur Ergänzungen, Hostcode lief unverändert, 113 Hostmodule konform |
| Einstellungen | SettingsView im eigenen Dialog, Fenster wird bei erneutem Öffnen geholt (HQA-023) | SettingsView als Arbeitsbereich mit eigener Klaviaturleiste | SettingsView im eigenen Fenster mit Vorschau ohne Speichern |
| Navigation | WorkspaceHost mit Listenbaum über `navigation_factory` (D113) | WorkspaceHost, Einstellungen über eigene Registry nicht gelistet | WorkspaceHost, Brett besitzt sein Seitenpanel selbst (ADR-010) |
| Tastatur und Fokus | HQA-018 enthalten, automatisch und auf dem Mac geprüft | eigener `ModalDialog` setzt den Fokus selbst; HQA-018 dort nicht wirksam und nicht nötig | fünf Bereiche mit `wait_modal` erhalten HQA-018 mit dem Update; drei Dialoge mit eigenem `grab_set` getrennt prüfen |
| Scrollen | eigene Wege und ScrollRouter in der Seitenleiste | eigener `BentoViewport`, verträglich; der frühere `bind_all`-Defekt ist im Ziel behoben | genau ein ScrollRouter je Fenster |
| Themes | eigene Designprofile, Hell und Dunkel | ThemeProvider, Akzent `#209F95`; Hell und Dunkel verglichen | ThemeProvider mit eigener Markenfarbe; Hell und Dunkel verglichen |
| Skalierung | Windows bei 125, 150 und 200 % persönlich offen | nicht geprüft; Galerie 900×690 ohne Begrenzung | nicht geprüft; Einstellungsfenster 980×680 reicht nach Codelage bei 1280×720 unter die Taskleiste |
| Sprache | DE und EN | DE und EN, Kopf bei 480 und 860 px geprüft | DE und EN |
| Paketierung | Release 1.4.1 mit Windows- und macOS-Paket, unsigniert | Wheel mit Katalog, Logos und Lizenz geprüft; native Entwicklungsbauten nach Übernahme prüfen | Paketinhalt deklariert; native Bauten nach Übernahme prüfen |
| Native Tests | CI Linux, Windows, macOS auf `effa859a` grün | auf dem Ziel nicht gelaufen | auf dem Ziel nicht gelaufen |
| Screenreader | persönliche Abnahme offen; Tk stellt eigene Zeichenflächen nur begrenzt dar | offen, dieselbe Grenze | offen, dieselbe Grenze; Textbrett als eigener Weg vorhanden |
| Hostspezifische Ausnahmen | Listenbaum, Startseite, Formulare in `form_dialog.py`, Seitenleistenabstände in `sidebar_host.py` | Musikfachlogik, Klaviaturleiste, `labeled_choice`, `_SettingsUnlistedRegistry` | Brett, Engine, Studien, Puzzles, `GlideDropdown`, `place_dialog` |
| Rückweg | Git-Revert, frühere Checkpoints | Sicherung des Werkzeugs, Rückweg bytegleich geprüft | Sicherung des Werkzeugs, Rückweg bytegleich geprüft |
| Status | Glide-Anteil ausgeführt, persönliche Abnahmen offen | **Etappe A in Main ([#338](https://github.com/n05a-design/steps/pull/338)), native Abnahme und Etappe B offen** | **Etappe A in Main ([#106](https://github.com/n05a-design/chess-and-chains/pull/106)), native Abnahme und Etappe B offen** |

### 12.3 Glide-Pakete G6.1 bis G6.6

| Paket | Stand | Offen |
|---|---|---|
| G6.1 Hostvertrag | in Main (PR #249) | – |
| G6.2 Seitenleiste | in Main (PR #263) | Windows-Sichtprüfung, Windows-DPI |
| G6.3 Einstellungen | in Main (PR #250) | – |
| G6.4 Produktidentität | in Main (PR #265) | Windows-Sichtprüfung |
| G6.5 Lizenzdarstellung | **zurückgestellt (Inhaberentscheidung)**, Bausteine und Tests bleiben erhalten | keine Umsetzung |
| G6.6 Glide-Anteil | Checkpoint, Matrix, beide Übernahmeaufträge und Vorabproben liegen vor | Screenreader, Windows-DPI, Windows-Abnahme nach [Prüfliste](Glide_Manuelle_Pruefung.md) |
| G6.6 Host-Anteil | Etappe A in beiden Hosts in Main | Native Abnahme je Host, Etappe B mit eigenen Inhaberaufträgen |

CodeQL läuft seit PR #267 in der erweiterten Einrichtung einschließlich `.pyw`. Der frühere offene Punkt ist damit erledigt.

### 12.4 Rückschau auf die HQA-Verbesserungen

Zuordnung: **A** bereits in der Glide Shell, **B** bereits im Bento-System, **C** geeignet für eine gemeinsame Komponente, **D** nur Glide-Host, **E** Anforderung im jeweiligen Folgeprodukt.

| Thema | Zuordnung | Begründung und Folge |
|---|---|---|
| HQA-018 Anfangsfokus | A | In `modal_session`. Chess & Chains profitiert über `wait_modal`, STEPS ist nicht betroffen |
| HQA-021 Fenstergeometrie | A, C, E | `place_over` liegt in der Shell. Die nutzbare Bildschirmfläche ohne Taskleiste (`form_dialog.usable_area`) liegt nur in Glide und wird von beiden Hosts gebraucht: Kandidat für die Shell. Die Dialoggrößen selbst passt jeder Host an |
| HQA-017 Textachsen der Seitenleiste | D | Die Korrektur steckt in `sidebar_host.py` und kommt mit keinem Shell-Update mit. Zur allgemeinen Regel siehe unten |
| HQA-023 Einstellungen erneut öffnen | D | Chess & Chains zerstört das Fenster beim Schließen, STEPS nutzt einen Arbeitsbereich. Der Fehler kann dort so nicht auftreten |
| Einstellungen und Produktinformation | B | `SettingsView`, `ProductAboutView` und `PortfolioView` sind in allen drei Produkten im Einsatz, `LicenseView` in STEPS und Chess & Chains (in Glide zurückgestellt, G6.5) |
| Gemeinsame Formulararchitektur | D, später C | `form_dialog.py` bleibt in Glide, bis M3.4.3 bis M3.4.5 sie stabilisiert haben. Danach Etappe B |
| HQA-015 Bildskalierung | D | Glides Weg für nicht ganzzahlige Verkleinerung. STEPS und Chess & Chains verkleinern nur ganzzahlig. Auslagern erst bei einem zweiten Bedarf |
| Ressourcenverwaltung | A | `BoundedCache` und `TaskQueue` sind vorhanden und in Chess & Chains produktiv |
| HQA-016 Daten im fertigen Paket | D, E | In Glide behoben. Beide Hosts deklarieren die Dateien, den Nachweis im nativen Paket führt die Übernahme |
| HQA-001 bis HQA-014, HQA-019, HQA-020, HQA-022 | D | Glides Menüs, Inspektor, Archiv, Kompaktmodus, Stundenraster, Skill-Export und Sicherungsübersicht. Kein gemeinsamer Bedarf belegt |

**Allgemeine Textachsenregel: keine neue Regel nötig.** D115 legt gemeinsame linke Textachsen und gleiche semantische Abstände bereits verbindlich für Glide, Shell, Bento, STEPS und Chess & Chains fest. Was fehlt, ist die Einhaltung an einer Stelle: Im `WorkspaceHost` beginnen Navigationstexte und Fußzeile bei 19 px, Gruppenüberschriften bei 13 px (gemessen unter Linux). Sichtbar wird das nur mit Gruppennamen; STEPS und Chess & Chains zeigen derzeit keine. Empfehlung: Achse in der Shell angleichen und mit einem Messtest sichern. Glides `sidebar_host.py` wandert nicht in die Shell.

### 12.5 Etappen der Übernahme

Am 26.12.2026 auf beiden Main-Ständen bestätigt. STEPS führt den Pin in `manifests/glide/CHECKPOINT.json` (23 erfolgreiche PR-Checks), Chess & Chains in `integrations/glide_shell/CHECKPOINT.json` (34 erfolgreiche PR-Checks). Beide nutzen Shell 0.23.2 und Bento 0.11.0. Vor Etappe B die Aktionszeile der Einstellungen bei 480 px in DE und EN sowie Fokus nach Größenänderung im jeweiligen Host erneut prüfen. G6.5 bleibt zurückgestellt.

**Etappe B (technische `main`-Konvergenz am 27.12.2026 abgeschlossen).** Aus dem konsolidierten Glide-`main`-Stand `e0ab6d03654093aa9934b214d33f8500b9125f95` (Tree `66f13005ef1131018dcf4b9611d58cfcf1cb8c01`, App `1.4.4`, System `V1.141.43`, Shell `0.24.1`, Bento `0.12.0`, inkl. PR #322 atomarer Rollback R1/R2/R3; Vollmatrix `52124558942` und `main`-Lauf `52135508073` `success`) wurde der finale Format-2-Checkpoint **`93c5cccf56c69cf0a5bd62692c0d57c1dd23e16766f86de4f9da68c1bfa50503`** (75 Dateien, `posix-path-codepoint`, `git-blobs`, reproduzierbar, `--pruefen` unverändert, Shell/Bento-Selbsttest 16/16 + 16/16, bytegleiche `--zurueck`-Rückkehr 73/73) erzeugt ([Checkpoints/Glide_Framework_Checkpoint_1.4.4_foundation_e0ab6d03.json](Checkpoints/Glide_Framework_Checkpoint_1.4.4_foundation_e0ab6d03.json), in Glide `main` `e69b1eff` über PR #324 archiviert). Alle drei Repositories (`glide-to-do` `e69b1eff`, `steps` `85263c8d`, `chess-and-chains` `5f278e33`) führen exakt denselben Checkpoint-Blob `0a1c71215be248d27024b180f40720ab6165bcbf`. Die `1.4.5`-App-Versionsrunde (`V1.141.44`) ändert keine Framework- oder Werkzeugbytes gegen `e0ab6d03`:
- **Chess & Chains (`main` `5f278e33`, PR #110 gemergt):** Alle 33+ PR-Checks (`52136877582`, `Checks gate`) grün integriert; 0 Dateiüberschneidungen mit dem getrennt bearbeiteten Produkt-/Paket-PR #109. Technische Integration erfüllt; post-merge `main`-Lauf `52161970697` weist 3 abgebrochene macOS-Jobs sowie einen realen Fehler in `test_settings_keeps_action_focus_across_rebuild` (macOS/py3.11, `target=save_button, language=False`) auf und wird mit PR #109 bzw. dem Chess-&-Chains-Agenten nachqualifiziert.
- **STEPS (`main` `85263c8d`, PR #346 gemergt):** Alle PR-Gates (`52137313659`, `52137313838`, `52137308012`) grün integriert (**0** Python-Laufzeitdiff, **0** Ressourcendiff gegen `9ee8482e`). Technische Integration erfüllt; post-merge `main`-Lauf `52160650516` hat 2 abgebrochene macOS-Jobs (`Curation skill`, `Python wheel artifact`) zur gezielten Nachqualifizierung.
- **G6.6 (technische Pin-Konvergenz erfüllt; abschließende Host-Qualifizierung offen):** Technische Integration über alle drei `main`-Stände ist belegt; persönliche Abnahmen (`R13–R16`), Windows-DPI-/Screenreader-Abnahmen und die oben genannten Consumer-`main`-Nachläufe bleiben ausdrücklich offen. G6.5 bleibt zurückgestellt.

**Etappe A** hebt beide Hosts auf `c4f322ae`. **Kein offenes Glide-Paket ist dafür Voraussetzung.**

| Offenes Paket | Voraussetzung für Etappe A? | Begründung |
|---|---|---|
| M3.4.2b Komplexe Masken | nein | Glides Formulare liegen im Host |
| M3.4.3 Gemeinsame Komponenten | nein | Betrifft zuerst Glides Hilfen; Bento-Standardwerte bleiben unverändert. Für Etappe B nötig |
| M3.4.4 Hauptansichten | nein | Nur Glide-Oberflächen |
| M3.4.5 Abschluss | nein | Voraussetzung für den Abschluss-Checkpoint und Etappe B |
| D116 Folgepunkte, G6.5 | nein | Glide-Symbole beziehungsweise zurückgestellt |
| Framework-Anforderungen aus 12.6 | nein | Beide Hosts haben funktionierende Übergangslösungen |
| Glides Windows-DPI- und Screenreader-Abnahme | nein | Jeder Host braucht eine eigene Abnahme |

Nötig sind nur der Checkpoint, ein Inhaberauftrag je Host und die native Prüfung dort. Empfohlene Reihenfolge: zuerst Chess & Chains, dann STEPS. In STEPS läuft das Übernahmewerkzeug bis zur Umsetzung der ersten Anforderung nur über einen Zwischenordner.

**Etappe B** folgt aus dem Abschluss-Checkpoint nach M3.4.5 und umfasst nur Komponenten, die bis dahin tatsächlich in Shell oder Bento liegen.

### 12.6 Framework-Anforderungen aus den Vorabproben

| Nr. | Anforderung | Ort | Anlass |
|---|---|---|---|
| 1 | Host-Scan einschränkbar machen oder Dateien ohne Python-Inhalt mit Hinweis überspringen | `shell_uebernehmen.py` | STEPS bricht an einer Datei in `research/` ab |
| 2 | Umbruchbreite an die Fläche anpassen statt fest 520 | `LicenseView` | STEPS |
| 3 | Übersetzte Beschriftungen auch bei mehr als vier Optionen | `SettingsView`, Auswahlfeld | STEPS, Chess & Chains |
| 4 | Arbeitsbereiche ohne Navigationseintrag (`listed=False`) | `Workspace` | STEPS |
| 5 | Gruppenüberschrift auf die Textachse der Navigation legen | `WorkspaceHost` | D115, Abschnitt 12.4 |
| 6 | Nutzbare Bildschirmfläche ohne Taskleiste bereitstellen | `window_geometry` | STEPS, Chess & Chains |
| 7 | Festen Text `known_limitations` aktualisieren | `framework_checkpoint.py` | Checkpoint c4f322ae |

Alle sieben Punkte sind in System V1.141.24 mit Shell 0.24.0 und Bento 0.12.0 umgesetzt (25.12.2026). Für Punkt 1 gibt es `--host-auslassen`. Etappe A bleibt beim Checkpoint `c4f322ae`; die Hosts übernehmen die neuen Fassungen erst mit dem Checkpoint der Etappe B.
