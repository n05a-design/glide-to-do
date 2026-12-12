# G6: Integrationsmatrix, Reference-Edition-Bewertung und Implementierungsplan

Stand 12.12.2026 · Glide 1.3.1 · Shell 0.17.0 · Bento 0.8.0 · Glide-System V1.132.0 (G6.1) · Aufgabenformat 27 · Einstellungen/Austausch/Checkpoint jeweils 2. Die historische Matrix basiert auf Main `28f17bac` und Checkpoint `bcdd407c191fa8b2`.

Abschnitte 1–4 dokumentieren die historische Matrix. Abschnitt 5 führt den implementierten G6.1-Hostvertrag. Die produktive G6-Host-Umstellung (Glide übernimmt `SettingsView`, `WorkspaceHost` und Co.) ist nicht freigegeben und braucht eine gesonderte Owner-Freigabe (Abschnitt 8). Alle Befunde stammen aus dem Quelltext von Main `28f17bac`, dem Aufrufpfad und den genannten Tests. Was nicht geprüft wurde, steht ausdrücklich als „nicht geprüft“ da.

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

Reihenfolge: G6.1 → G6.3 → G6.2 → G6.4 → G6.5 → G6.6. G6.3 verwendet den bestehenden Menüeinstieg und benötigt G6.2 technisch nicht. Jedes Paket ist ein eigener Pull Request gegen Main, ohne Force-Push, mit voller Matrix. **Die produktiven Pakete G6.2 bis G6.5 starten erst nach der jeweiligen Owner-Freigabe.** Die Versionsfolgen folgen D104: nur tatsächlich weiterentwickelte Komponenten wechseln; das Glide-System führt eine neue Katalogversion je inhaltlicher Katalogänderung (siehe Abschnitt 10).

### G6.1 Integrationsvertrag und Einstellungsinventar

Implementiert im Entwicklungsbranch auf Main `cac16f3d`. M160 legt Kategorien, Aktionen und Renderer-Zuordnungen fest. T400 sichert Abdeckung, Quellen für Standardwerte und Datenkompatibilität ab. Verwendet werden die vorhandenen Verträge D104, D106 und D114. Die Anpassungen liegen im Glide-Host, ohne Änderung an der produktiven UI, an den Framework-Laufzeitdateien oder am persistierten Format. Rückweg: Revert des G6.1-PR.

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

**Implementierungsauftrag nach Freigabe.** `app.pyw::ListApp.show_settings_dialog` wird zum Host-Einstieg. Ein Tk-freier Adapter überführt skalare und zusammengesetzte Werte des Inventars in den zentralen Entwurf und beim Speichern zurück ins Format 2. `SettingsView` verwendet bestehende Renderer-Slots für skalare Spezialfälle. Für die sechs zusammengesetzten Felder vor der Verdrahtung einen Adaptertest erstellen und danach den engsten vorhandenen Erweiterungspunkt für ihre Bedienung wählen. Die Host-Aktionen bekommen denselben Einstieg aus dem Abschnitt, müssen aber ihre heutige Schreibgrenze behalten. „Bereiche zurücksetzen“ bleibt eine Renderer-Aktion am Entwurf.

Das Speichern muss Validierung und Fokusziel vor dem ersten Host-Schreibvorgang ermitteln. Die bisherige Fehleranzeige und Wiederherstellung von Einstellungen, Sprache und Design bleiben erhalten. Im Entwurf werden ungültige Rohtexte, Standardwerte und Kategorieänderungen bis zur Bestätigung verwaltet. Bei Kollisionen mit Unterdialogen deren bestätigte Werte übernehmen, unbeteiligte ungespeicherte Eingaben behalten und einen gezielten Test für `show_home_stats` ergänzen. Renderervorschauen dürfen nur den Dialog verändern. Native Windows- und macOS-Tests prüfen Tastatur, Fokus, DE/EN, hell/dunkel, Schrift und Skalierung. Den Altdialog nach erfolgreichem Paritätsnachweis entfernen. Ein Rückfall während der Einführung endet spätestens mit der Abnahme. Eine Framework-Erweiterung wird erst nach Nachweis einer fehlenden Fähigkeit entschieden.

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
5. **Merge G6.1.** Erst nach Freigabe integrieren und danach den Checkpoint aus qualifiziertem Main neu erzeugen.

## 9. Reference-Edition-Bewertung: Abweichungen je Ebene

Bewertet wurde nur, was am Quelltext, an Tests oder an Läufen belegt ist.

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

Die Framework-Vertragsdokumente tragen den neuen Katalogstand. Die enthaltenen Shell-/Bento-Laufzeitdateien ändern sich dadurch nicht. Der qualifizierte historische Checkpoint `bcdd407c191fa8b2` bleibt verfügbar. Ein neuer Checkpoint folgt auf Merge und Qualifikation von Main. Experimentelle Branch-Checkpoints werden nicht verteilt.

## 11. Nicht geprüft und offen

Native Bedienung auf macOS und Windows (Maus, Trackpad, Tastatur, Fokus, DPI), Screenreader, persönliche Abnahme, A10, die OneDrive-Cloud-Verfügbarkeit des Archivs, alle Eigenschaften der Abschnitt-9-Liste „nicht bewertet“. P08 bleibt BLOCKIERT, PDF-Fail-close aktiv, M15 deaktiviert, Aufgabenformat 27, Austauschformat 2, Checkpoint-Format 2 unverändert.
