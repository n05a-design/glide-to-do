# Glide Shell – Arbeitshandbuch für KI-Agenten

Stand 01.01.2027 · Glide 1.4.6 (Entwicklungsstand; veröffentlicht ist die Vorabversion 1.4.5) · Glide-System V1.141.57 · Glide Shell 0.27.3 (kompatibel seit 0.6.2) · Glide Bento 0.16.2 · Aufgabenformat 27

Dieses Handbuch bündelt alles, was ein KI-Agent braucht, um an der Glide Shell zu arbeiten oder sie in einem Folgeprojekt zu nutzen: Zweck, alle 29 Bausteine, Host-Verträge, Regeln, Tests, Prüfwege, Versionierung, Übernahme/Rückkehr, Git-Ablauf und Stolperstellen. Es **verweist** auf die führenden Quellen und doppelt deren Regeln nicht. Bei Widerspruch gelten die verlinkten Quellen.

| Frage | Führende Quelle |
|---|---|
| Was gehört zur Shell, was bleibt bei Glide, warum? | [Shell-Konzept](GLIDE_SHELL_FRAMEWORK_KONZEPT.md), §6 „Validierte Grenzen“ und §7 „Paket `glide_shell`“ |
| Welche Entscheidungen gelten? | [Arbeitsrichtung](ARBEITSRICHTUNG.md), D86, D94–D116 |
| Wie nutzt ein Folgeprojekt die Shell? | [`glide_shell/README.de.md`](../src/glide/glide_shell/README.de.md) (führend), [`README.md`](../src/glide/glide_shell/README.md) (englische Fassung) |
| Welche Module und Tests gibt es (M-/T-Nummern)? | [Glide-System](../src/glide/README.md), Modultabelle und Testtabelle |
| Wie ist die Shell in Glide eingebaut? | [Architektur](02_ARCHITECTURE.md), Abschnitt 0 & „Shell-Paket `glide_shell`“ |
| Was wurde wann umgesetzt und geprüft? | [Entwicklungsplan](../../../00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md) §4.8 & §21.148–§21.157, [QA-Bericht](07_QA_BERICHT.md), [CHANGELOG](../CHANGELOG.md) |
| Allgemeine Arbeitsregeln im Repository | [AGENTS.md](../AGENTS.md), [CLAUDE.md](../../../CLAUDE.md), [Dokumentenpflege](DOKUMENTENPFLEGE.md) |
| Application Chrome & Kachelpflicht (01.01.2027) | [Design-Richtlinien](DESIGN_RICHTLINIEN.md#application-chrome-und-navigation), [Portabler Shell-Vertrag](../src/glide/glide_shell/DESIGN_RICHTLINIEN.md#application-chrome-und-kachelpflicht-01012027) |

## 1. Zweck in einem Absatz

Die Glide Shell (`0.16.0`, kompatibel seit `0.6.2`) ist das wiederverwendbare Tk-Fundament aus Glide: Fensterlebenslauf mit Startprüfungen, Kürzeln und geordnetem Beenden (App-Host), Rückgängig/Wiederholen (Befehlsverlauf), Dialoge, Zeitgeberbesitz, Übergänge, Bedienelemente (allgemeine Controls einschließlich `HeaderCard` als neutraler Kopf-/Werkzeugfläche sowie Canvas-Controls), Menüleiste, Fenstergeometrie, Farbrollen/Theme-Provider, Einstellungsregister, Arbeitsbereiche, Softwarekatalog, sicheres Symbolsystem, begrenzte Caches, Hintergrundaufträge, Konformitätsprüfung, Rechtschreibvertrag, Galerie-Register, Textkürzung, Aktionsauswahl und Datenordner-Auflösung. Sie liegt als Unterpaket `src/glide/glide_shell/` in Glide, kennt keine Glide-Inhalte und wird von Folgeprojekten als verwaltete Kopie über einen unveränderlichen Checkpoint (`framework_checkpoint.py` / `shell_uebernehmen.py`) übernommen (D95, D109–D112).

## 2. Aufbau des Pakets (29 Python-Module + Verträge)

```text
src/glide/glide_shell/
  __init__.py          SHELL_VERSION (0.16.0), SHELL_COMPAT_SINCE (0.6.2), __all__, lädt nichts nach
  modal_session.py     Shell-Paket 1   Dialogfabrik, modaler Warteweg, Fokusrückgabe
  window_lifetime.py   Shell-Paket 3c  Zeitgeber gehören einem Widget (AfterScope)
  custom_controls.py   Shell-Paket 4   Canvas-Bedienelemente mit Host-Hooks (inkl. ActionHandle, DropIndicator)
  desktop_adapter.py   Shell-Paket 5   Menüleiste, Kürzel, Plattform, Zwischenablage, Startweg
  demo.py              Shell-Paket 6   Demonstrationshost nur aus Shell-Bausteinen
  motion.py            Shell-Paket 7   kurze, unterbrechbare Übergänge (≤150 ms)
  window_geometry.py   Shell-Paket 8   Geometrietexte, Fenster auf der Arbeitsfläche halten
  system_appearance.py Shell-Paket 9   Hell/Dunkel des Systems deuten
  redo_history.py      Shell-Paket 10  Wiederholen-Stapel neben dem Rückgängig-Stapel
  selftest.py          Shell-Paket 11  Selbsttest (16/16 Prüfungen) einer Kopie auf dem Zielrechner
  text_fit.py          Shell-Paket 12  Text auf Zeichen-/Pixelbreite kürzen, Marker ausgleichen
  action_picker.py     Shell-Paket 13  durchsuchbare Auswahl aus einem fertigen Menü
  runtime_paths.py     Shell-Paket 14  Daten-/Cacheordner nach Plattform, Umgebung, Zeiger
  command_history.py   Shell-Paket 15  Rückgängig/Wiederholen für Befehle und Zustandsabbilder (Phase 4)
  app_host.py          Shell-Paket 16  Hauptfenster, Startprüfungen, Menüleiste, Kürzel, geordnetes Beenden (Phase 5)
  compat.py            Shell-Paket 17  Versions- und Kompatibilitätsprüfung (0.7.0)
  showcase.py          Shell-Paket 18  Galerie-Register für Shell-/Host-Komponenten (0.7.0)
  conformance.py       Shell-Paket 19  Architektur- und Schichtkonformitätsprüfung (0.7.0)
  spellcheck.py        Shell-Paket 20  Portabler Rechtschreibvertrag ohne feste Engine (0.8.0)
  color_roles.py       Shell-Paket 21  Farbrollen, Kontrastprüfung und ThemeProvider (0.10.0)
  settings_registry.py Shell-Paket 22  Einstellungsregister, Kategorien, Entwurf und Framework-Infos (0.10.0, 0.16.0)
  licensing.py         Shell-Paket 30  Offline-Lizenz- und Berechtigungsvertrag ohne eigene Kryptografie (0.17.0)
  controls.py          Shell-Paket 23  Allgemeine Bedienelemente und HeaderCard (0.13.0)
  workspaces.py        Shell-Paket 24  Arbeitsbereiche, Navigation, Seitenleiste und Scroll-Routing (0.10.0, 0.16.0)
  software_catalog.py  Shell-Paket 25  Offline-Softwarekatalog, Produktmanifest, system_info (0.11.0)
  symbols.py           Shell-Paket 26  Symbolvertrag, Anbieter, Favoriten, sichere PNG-/SVG-Prüfung (0.11.0)
  resources.py         Shell-Paket 27  Begrenzte LRU-Caches mit Anzahl- und Kostenbudget (0.11.0)
  symbol_picker.py     Shell-Paket 28  Symbolauswahl-Dialog über SymbolRegistry (0.11.0)
  background.py        Shell-Paket 29  Begrenzte Hintergrundaufträge mit Tk-Thread-Auslieferung (0.11.0)
  ECOSYSTEM_CATALOG.json         Produktneutrales Ökosystem-Manifest (3 Produkte, offline)
  DESIGN_RICHTLINIEN.md          Portabler Design- und Shell-First-Vertrag (D106)
  README.de.md / README.md       Nutzung für Folgeprojekte (DE führend / EN kontrolliert)
  AKTUALISIERUNG.md / UPDATING.md Übernahme-, Aktualisierungs- und Rückkehrvertrag (0.6.2 → 0.11.0)
  KI_ANLEITUNG_NEUE_PROJEKTE.md / AI_GUIDE_NEW_PROJECTS.md
  KI_MIGRATION_BESTEHENDE_ANWENDUNG.md / AI_MIGRATION_EXISTING_APPS.md
  STARTPROMPT_KI.md              Startprompt für neue KI-Sitzungen (DE/EN)
```

Die erste Zeile jedes Modul-Docstrings beginnt mit `Shell-Paket N:`. T319 verlangt, dass jedes so gekennzeichnete Modul in `SHELL_MODULE` steht und umgekehrt.

### Öffentliche Schnittstelle (alle 30 Module)

Die verbindliche Liste aller öffentlichen Funktionen und Methoden mit Parameternamen steht in `SHELL_MODULE` in [`tests/unit/test_shell_importregel.py`](../tests/unit/test_shell_importregel.py). Wer eine Signatur ändert, ändert sie dort im selben Commit. Kurzüberblick:

| Modul | Wichtigste Namen | Host liefert / Lebenszyklus & Grenzen |
|---|---|---|
| `modal_session` | `create_dialog`, `run_modal`, `wait_modal`, `modal_over`, `remember_focus`, `return_focus` | Titel, Hintergrund, Fehlerprotokoll-Rückruf; stellt Fokus verlässlich zurück |
| `window_lifetime` | `scope_for`, `AfterScope` (`after`, `after_idle`, `adopt`, `cancel`, `cancel_all`, `close`), `pending_jobs` | besitzendes Widget; bricht alle Timer bei `<Destroy>` ab |
| `custom_controls` | `GlideCheckbutton`, `GlideRadiobutton`, `GlideListbox`, `GlideScale`, `ThemedAutoScrollbar`, `CanvasLabel`, `ActionHandle`, `DropIndicator`, `symbol_ink_offset`, `card_surface_geometry`, `update_card_surface` | Schrift (`set_font_provider`), Tinte (`set_ink_provider`), Hintergrund (`set_backdrop_painter`) |
| `desktop_adapter` | `build_menu_tree`, `DesktopMenuBar`, `format_accelerator`, `primary_modifier`, `platform_name`, `launch_path`, Zwischenablage | Menüeinträge, Aktionskennungen, Beschriftungen, `modifier_labels` |
| `motion` | `Transitions` (`start`, `cancel`, `close`), `progress` | Zeitplanung (`scope.after`, `scope.cancel`), ≤ 150 ms |
| `window_geometry` | `parse`, `format_geometry`, `clamp` (Mindestmaß Pflicht), `keep_visible` | Mindestmaß, Bildschirmmaße |
| `system_appearance` | `tk_is_dark`, `windows_is_dark`, `linux_is_dark`, `resolve` | Registry-/gsettings-Rückrufe, Designpaar |
| `redo_history` | `RedoHistory` (`note_write`, `mark`, `validate`, `peek`, `push`, `pop`, `restore`, `clear`) | den eigenen Rückgängig-Stapel |
| `text_fit` | `clip`, `fit`, `settled_wrap_width`, `pad_to_width`, `aligned_markers`, `HAIR_SPACE` | Messfunktion (`font.measure`), Grenzen |
| `action_picker` | `Entry`, `entries`, `search`, `grouped`, `first_enabled`, `counts`, `check_label`, `clean_label` | Menüzeilen, Abschnittsnamen, Platzhalter, Sperrgrund-Rückruf |
| `runtime_paths` | `platform_data_dir`, `platform_cache_dir`, `env_dir`, `read_pointer`, `resolve_base` | Produktname, Variablen- und Dateinamen (ohne Seiteneffekte) |
| `command_history` | `Command`, `CommandHistory` (`record`, `execute`, `trim`, `undo`, `redo_step`, `clear`), `is_command` | Befehlsobjekte oder `capture`/`apply`/`rollback` |
| `app_host` | `AppHost` (`create_root`, `check`, `build`, `run`, `add_shutdown`, `shutdown`), `attach_menubar`, `primary_shortcuts`, `bind_shortcuts`, `install_close`, `install_signal_shutdown`, `platform_of` | Controller-Klasse, Startprüfungen, Kürzel, Schließhandler, nach `Tk()` gesetzter `SIGTERM`-Abbau; `add_shutdown` sichert geordnetes Beenden |
| `compat` | `ShellVersionError`, `parse_version`, `compatible`, `require_shell` | Mindestversion + Aufrufername; bricht bei inkompatibler Shell mit `ShellVersionError` ab |
| `showcase` | `ShowcaseEnv`, `ShowcaseEntry`, `ShowcaseRegistry`, `shell_entries` | registriert Shell-/Host-Beispiele für Komponenten-Galerien |
| `conformance` | `imports`, `public_shell_modules`, `module_names`, `host_api_findings`, `check_project`, `main` | Quellordner; erzwingt Schichten- und Host-API-Regeln (`python -m glide_shell.conformance <src>`) |
| `spellcheck` | `SpellChecker`, `WordListChecker`, `LayeredChecker`, `words`, `misspelled`, `probe_backends` | **Nur portabler Vertrag & Basis-Wortlistenprüfer** (Tk-frei); *keine* produktiv in Glide integrierte Live-Rechtschreib-Engine (Host bindet bei Bedarf eigene Wörterbücher/Backends an) |
| `color_roles` | `relative_luminance`, `contrast_ratio`, `neutral_theme`, `complete`, `with_accent`, `validate`, `ThemeProvider` | Markenakzentfarbe (`with_accent`); prüft Kontrastrollen (hell/dunkel) und benachrichtigt Subscriber bei Theme-Wechsel |
| `design_contract` | `ROLES`, `EXCLUDED`, `role`, `value`, `names`, `scaled_font_size`, `validate` (Shell 0.22.1, D115): Tk-freie kanonische Quelle der gemeinsamen Gestaltungsrollen; Bento projiziert, Hosts übernehmen Rollen je Ansicht |
| `settings_registry` | `Setting`, `SettingsRegistry`, `shell_settings`, `framework_info`; seit 0.16.0 `SettingsCategory`, `SettingsCard`, `STANDARD_CATEGORIES`, `SettingsDraft`, `SettingsNavigation`, `shell_cards` | seit 0.18.0 auch validierte Listen/Objekte, Rohtext und feldweiser Abgleich unabhängig gespeicherter Werte. Deklarative Host-Einstellungen neben bestehendem Speicherformat; erzeugt keine eigene Datei |
| `licensing` | `Entitlements` (`is_entitled`, `require`, `load`, `subscribe`), `License`, `parse_document`, `verify_document`, `SignatureVerifier`, `RejectingVerifier` (0.17.0, G3). Grenzen: kein Schutz gegen Programmmanipulation, kein Widerruf vor Ablauf, keine Gerätebindung, lokale Uhr mit Toleranz und zuletzt gesehener Zeit |
| `controls` | `ShellButton`, `SearchField`, `Tooltip`, `attach_tooltip`, `ToolGroup`, `Toolbar`, `HeaderCard`, `SidebarSurface` | Theme-Rollen und Aktions-Rückrufe; `HeaderCard` stellt seit 0.13.0 neutrale Identitäts-/Werkzeugslots bereit, `Toolbar` räumt Bindungen/Timer beim Widget-Abbau auf |
| `workspaces` | `Workspace`, `WorkspaceRegistry`, `WorkspaceHost`, `SIDEBAR_STATES`, `next_sidebar_state`, `sidebar_toggle_action`, `effective_sidebar_state`, `migrate_sidebar_state`, `ScrollRouter`, `wheel_units`, `touchpad_vertical`, `WheelAccumulator`, `WorkspaceHost.set_sidebar_radius`, `WorkspaceHost.set_labels`, `WorkspaceHost.set_sidebar_suppressed` | Fachbereichs-Definitionen und View-Fabriken; verwaltet Navigation, Zustand und sauberen Ansichtsabbau. Seit 0.16.0 (D113) gemeinsame Seitenleiste Erweitert → Kompakt → Ausgeblendet mit einem Umschalter, fester Einstellungs-Fußzeile und responsiver Verschmälerung getrennt von der gespeicherten Wahl; seit 0.23.0 optional `settings_button_factory(parent, host)` für einen vom Host gestalteten Einstellungsbutton inklusive Layout im übergebenen Fußbereich; seit 0.20.0/0.20.1 (G6.2) optional `navigation_factory`, `show_actionbar`, `show_status`, `set_labels()`, `_nav_state`-Wiederherstellung und transaktionales `set_sidebar_state`; seit 0.21.0/0.21.2 zentrale temporäre Unterdrückung (`set_sidebar_suppressed`), bindtag-konformes `ScrollRouter`-Routing mit Pre-Class-Grenzprüfung gegen Doppel-Scrollen nativer Widgets und Erhalt horizontaler `<TouchpadScroll>`-Gesten sowie flacherem Aufbau ohne ungenutzten `rechts`-Container bei `show_actionbar=False`/`show_status=False` ([Vertrag](../src/glide/glide_shell/DESIGN_RICHTLINIEN.md#seitenleiste-einstellungs-fußzeile-und-scrollen-shell-0150-d113)) |
| `software_catalog` | `text`, `validate_url`, `open_link`, `Product`, `Catalog`, `parse`, `load`, `load_ecosystem`, `AppInfo`, `system_info` | Offline-Katalog (`ECOSYSTEM_CATALOG.json`); weist unsichere URLs/Farben/Status ab, öffnet Links nur auf Klick; `system_info` liefert Technikstände für „Über“ |
| `symbols` | `Symbol`, `SymbolRegistry`, `SymbolState`, `inspect_svg`, `inspect_png` | Anbieter mit Lizenz-/Herkunftsangabe; `inspect_svg`/`inspect_png` lehnen unsichere SVGs (Skripte, Event-Handler, externe Referenzen, DTD/Entities) und defekte PNGs ab |
| `resources` | `cache_key`, `BoundedCache` | explizite Schlüssel, `max_items` & `max_cost`; LRU-Verdrängung, Statistik, gezielte Invalidierung (kein unbegrenztes Wachstum) |
| `symbol_picker` | `SymbolPicker` | `SymbolRegistry`, `SymbolState` (Favoriten/Zuletzt verwendet) und Auswahl-Rückruf; Tastaturbedienung, Suche, Kategorien, Leerzustand |
| `background` | `Job`, `TaskQueue` | besitzendes Tk-Widget (`AfterScope`); begrenzte Worker, liefert Ergebnisse ausschließlich im Tk-Thread aus, verwirft veraltete Generationen und alle Ergebnisse nach Widget-Abbau |
| `selftest` | `run`, `CHECKS`, `check_*` (16 Prüfungen inkl. Theme/Settings, Controls, Workspaces, Manifest) | nichts; läuft mit `python -m glide_shell.selftest` |
| `demo` | `DemoHost`, `main`, `system_dark` | optional Texte, Farben, Geometrie |

**Kurze, lauffähige Nutzungsmuster (Ebene A / Folgeprojekt):**

```python
# 1. ThemeProvider, BoundedCache & Softwarekatalog
from glide_shell.color_roles import ThemeProvider, with_accent
from glide_shell.resources import BoundedCache
from glide_shell.software_catalog import load_ecosystem, system_info

themes = ThemeProvider(with_accent("light", "#2563EB"))
cache = BoundedCache(max_items=256, max_cost=4_000_000)
catalog = load_ecosystem()
info = system_info(app_name="MyApp", app_version="1.0.0")

# 2. Begrenzte Hintergrundarbeit mit sicherer Tk-Auslieferung
from glide_shell.background import TaskQueue
queue = TaskQueue(root, workers=2)
queue.submit(lambda: 42, on_done=lambda value: print(value))
```

### Hintergrundarbeit geordnet beenden

`submit()`, `close()` und die Ergebnisrückrufe laufen auf dem besitzenden
Tk-Thread. Worker-Funktionen, Argumente und Ergebnisse bleiben frei von
Tk-Objekten. Laufende Funktionen können das nur von der Queue gesetzte
`queue.shutdown_event` mit `is_set()` prüfen oder mit `wait()` darauf warten.

`close(wait=True, timeout=1.0)` schließt die Annahme und wartet höchstens mit
einem gemeinsamen Sekundenbudget auf alle Worker. `True` bestätigt, dass alle
Worker beendet sind. Bei `False` laufen noch Worker. Hosts können später erneut
warten und müssen Ressourcen laufender Jobs bis zum tatsächlichen Ende schützen.
`close()` und der automatische Aufruf bei `<Destroy>` warten nicht.
`close(wait=True)` bleibt gültig und verwendet insgesamt fünf Sekunden.

Beim ersten Schließen gehen wartende, laufende und noch nicht zugestellte Jobs
in den Zustand `cancelled`. Bereits beendete Arbeit kann Seiteneffekte gehabt
haben. Die Queue gibt Rückrufe und gepufferte Ergebnisse auf dem Tk-Thread frei.
Ein Rückruf darf die Queue selbst schließen. Fehler behalten Typ, Nachricht
und Stackpositionen, die lokalen Variablen abgeschlossener Frames werden für
die Übergabe entfernt.

Kompatibilitätsnamen mit `glide` bleiben bewusst: `_glide_modal_active`, `_glide_modal_finished`, `_glide_after_scope`, `_glide_action_ids`, Klassennamen `Glide…`.

## 3. Regeln, die Tests erzwingen

1. **Abhängigkeitsrichtung Host → Shell → Tk.** Shell-Module importieren nur die Standardbibliothek, `tkinter` und einander absolut über `glide_shell` (kein relativer Import). T319.
2. **Keine Glide-Werte.** Bezeichner, die mit `glide_`, `APP_`, `ERROR_LOG`, `THEMES` oder `theme` beginnen, sowie `ListApp`, `importlib`, `__import__`, `exec`, `eval`, `import_module` sind verboten. Darum heißt es im Selbsttest `from glide_shell import SHELL_VERSION` statt `glide_shell.SHELL_VERSION`. T319.
3. **Kein gleichnamiges Modul neben dem Paket.** `src/glide/<name>.py` darf es für kein Shell-Modul geben; deshalb heißt der Baustein aus `action_menu` `action_picker`. T319.
4. **Entwicklermeldungen auf Englisch (D96).** Zeichenketten im Code (außer Docstrings) dürfen keine Umlaute und keine deutschen Füllwörter wie „der/die/das/und/nicht/kein/fehlt/Fehler/ungültig“ enthalten. Docstrings und Kommentare bleiben Deutsch. Sichtbare Texte liefert der Host. T319.
5. **Muster D96/D98 für neue Bausteine.** Nur der neutrale Teil wandert in die Shell; das Glide-Modul reicht **dieselben Objekte** weiter (`from glide_shell.x import name  # noqa: F401`) oder ruft sie mit Glide-Werten auf. Glide-Konstanten, Texte, Grenzen und Namen bleiben beim Host. T332/T334 prüfen die Identität mit `assertIs`.
6. **Sperrklinke der Restkopplung (D94).** `app.pyw` darf höchstens einen direkten `tk.Toplevel` (Tooltip) und keinen Zeitgeber ohne `AfterScope` enthalten; sinkt eine Zahl, wird die Grenze in `RESTKOPPLUNG` im selben Commit gesenkt. T319.
7. **Paketbau nimmt die Shell mit.** `packaging/paket/package_spec.py` und `package_sources.py` müssen alle Shell-Module liefern (T319 `Paketbau`). Zusätzlich führen [`scripts/pflege/abgleich_07.py`](../scripts/pflege/abgleich_07.py) und [`packaging/macos/baue_app.py`](../packaging/macos/baue_app.py) eine **ausdrückliche Dateiliste** `glide_shell/<name>.py`; jedes neue Modul dort ergänzen.
8. **Der Selbsttest bleibt unter `python -O` wirksam.** Prüfungen nutzen `expect()` statt `assert`; Ereignisschleifen laufen außerhalb von Prüfanweisungen. T333 führt die Gegenprobe ohne und mit `-O` aus.

## 4. Tests rund um die Shell

| T-Nr. | Datei | Art | Prüft |
|---|---|---|---|
| T319 | [`tests/unit/test_shell_importregel.py`](../tests/unit/test_shell_importregel.py) | Syntaxbaum, ohne Tk | Modulliste, Importregel, verbotene Namen, englische Meldungen, Signaturen, Sperrklinke, Paketbau |
| T317 | [`tests/unit/test_modal_session.py`](../tests/unit/test_modal_session.py) | Unit | `modal_session` |
| T326 | [`tests/unit/test_desktop_adapter.py`](../tests/unit/test_desktop_adapter.py) | Unit | Plattform, Kürzeltexte, Menübaum |
| T055 | [`tests/unit/test_motion.py`](../tests/unit/test_motion.py) | Unit | `motion` |
| T332 | [`tests/unit/test_shell_d96.py`](../tests/unit/test_shell_d96.py) | Unit | `window_geometry`, `system_appearance`, `redo_history`; Weitergabe durch Glide |
| T334 | [`tests/unit/test_shell_d98.py`](../tests/unit/test_shell_d98.py) | Unit | `text_fit`, `action_picker`, `runtime_paths`; Weitergabe durch Glide |
| T336 | [`tests/unit/test_shell_phasen45.py`](../tests/unit/test_shell_phasen45.py) | Unit, ohne Tk-Fenster | `command_history`, `app_host`; Glides Einbindung (`ListApp.command_history`, Kürzeltabelle, `app_host()`) |
| T312 | [`tests/integration/test_custom_controls.py`](../tests/integration/test_custom_controls.py) | echtes Tk | Bedienelemente |
| T316 | [`tests/integration/test_modalvertrag.py`](../tests/integration/test_modalvertrag.py) | echtes Tk, 18 Fälle | Grab, Fokus, Verschachtelung |
| T318 | [`tests/integration/test_abbauvertrag.py`](../tests/integration/test_abbauvertrag.py) | volle App | Abbau ohne offene Zeitgeber |
| T320 | [`tests/integration/test_fensterlebensdauer.py`](../tests/integration/test_fensterlebensdauer.py) | echtes Tk, ohne Glide, 10 Fälle | `window_lifetime` |
| T330 | [`tests/integration/test_shell_demohost.py`](../tests/integration/test_shell_demohost.py) | Paketkopie ohne Glide | Demohost, Paketgrenze |
| T333 | [`tests/integration/test_shell_selbsttest.py`](../tests/integration/test_shell_selbsttest.py) | Paketkopie, eigener Prozess | Selbsttest 16/16, Gegenprobe ohne und mit `-O` |
| T337 | [`tests/integration/test_shell_referenzhost.py`](../tests/integration/test_shell_referenzhost.py) | Paketkopie | End-to-End-Referenzhost, Start über AppHost, Fachlogik, Dialog, Undo/Redo, sauberer Timerabbau, Glide-Isolationswächter |
| T338 | [`tests/tools/test_agent_einstieg.py`](../tests/tools/test_agent_einstieg.py) | Werkzeugtest | Agentenübergreifende Einstiege (Wurzel-AGENTS.md, Skill-Spiegelung, Copilot/Gemini) |
| T339 | [`tests/tools/test_design_vertrag_konsistenz.py`](../tests/tools/test_design_vertrag_konsistenz.py) | Werkzeugtest | Konsistenzprüfung des portablen Designvertrags (P1–P6, B15, B11, B01/B16, B03, B10/B12/B14, Kontrast, Fokus, Provider) |
| T331 | [`tests/tools/test_shell_uebernahme.py`](../tests/tools/test_shell_uebernahme.py) | Werkzeugtest | Übernahme, Manifest, Schutz lokaler und fremder Dateien |
| T353 | [`tests/unit/test_shell_konformitaet.py`](../tests/unit/test_shell_konformitaet.py) | Unit | Schichten- und Host-API-Konformitätsprüfung (`glide_shell.conformance`) |
| T359 | [`tests/unit/test_shell_spellcheck.py`](../tests/unit/test_shell_spellcheck.py) | Unit | Rechtschreibvertrag (`WordListChecker`, `LayeredChecker`, Tokenisierung, `probe_backends`) |
| T375 | [`tests/integration/test_framework_checkpoint.py`](../tests/integration/test_framework_checkpoint.py) | Paketkopie, echtes Tk | `git-blobs`-Checkpoint, Manifest, Import-Isolation, Selbsttests, Konformität, Bento- & Referenzhosts A/B/C |
| T376 | [`tests/tools/test_framework_aktualisierung.py`](../tests/tools/test_framework_aktualisierung.py) | Werkzeugtest | Aktualisierung 0.6.2 (`7dcd8dc0`) → 0.11.0 inkl. Bento-Erstinstallation, Sicherung, Host-Vertrag und bytegenaue Rückkehr |
| T378 | [`tests/integration/test_ecosystem_bausteine.py`](../tests/integration/test_ecosystem_bausteine.py) | echtes Tk | Katalog, Symbole (8 SVG-Angriffsmuster), `BoundedCache`, `PortfolioView`, `SymbolPicker`, 96 Diagrammdarstellungen, `TaskQueue` |
| T379 | [`tests/integration/test_ecosystem_glide.py`](../tests/integration/test_ecosystem_glide.py) | volle App | „Über“, „Weitere Programme“, Symbolbibliothek PNG/SVG, Sicherung `symbol_library`, Projektübersicht |
| T393 | [`tests/unit/test_shell_seitenleiste.py`](../tests/unit/test_shell_seitenleiste.py) | Unit + echtes Tk | Seitenleistenvertrag D113 (Zyklus, Migration, responsive Trennung, Fußzeile, Theme), `ShellButton`-Elternfläche, `ScrollRouter` |

Glide-seitige Verhaltenstests, die beim Umbau eines Glide-Moduls unverändert grün bleiben müssen: `test_ui_design.py`, `test_action_menu.py`, `test_runtime_config.py` (simuliert macOS/Windows/Linux über `rc.os`, `rc.IS_MACOS`, `rc.IS_WINDOWS` – deshalb liest `runtime_config._platform()` diese Werte zur Aufrufzeit), `test_appearance.py`, `test_compact_mode.py`, `test_undo_history.py`, `test_i18n.py` (T329, `modifier_labels`).

## 5. Prüfwege

Immer mit isoliertem `GLIDE_DATA_DIR`, künstlichen Daten und `python3 -B`; nie echte Nutzerdaten. Referenzumgebung auf dem Mac: Python 3.14.5 mit eigener Tk 9.1 (`PYTHONPATH=<Tk-9.1-Laufzeit>/python-extension:tests/tools/hintergrund`), `GLIDE_QA_HINTERGRUND=1`, `LANGUAGE=de`; ohne die eigene Laufzeit liefert das Framework-Python nur Tk 9.0.x, dann das Ergebnis so kennzeichnen. Im Linux-Container: „Linux/Tk 8.6, künstliche Daten“. GUI-Suiten nie parallel starten; sie brauchen den Tastaturfokus.

```bash
cd 01_Repository/Glide
export GLIDE_DATA_DIR="$(mktemp -d)"
python3 -B -m unittest tests/unit/test_shell_importregel.py tests/unit/test_shell_d96.py tests/unit/test_shell_d98.py tests/unit/test_shell_phasen45.py
python3 -B -m unittest tests/tools/test_shell_uebernahme.py
python3 -B tests/integration/test_shell_selbsttest.py
python3 -B tests/integration/test_shell_demohost.py
python3 -B tests/integration/test_shell_referenzhost.py
python3 -B tests/tools/test_agent_einstieg.py
python3 -B tests/integration/test_fensterlebensdauer.py
python3 -B tests/integration/test_modalvertrag.py
```

| Stufe | Befehl | Enthält |
|---|---|---|
| Gezielte Teilprüfung | Befehle oben | Shell allein |
| CI-Grundstufe | `python3 -B tests/tools/ci_grundstufe.py --protokoll <Ordner>` | alle Unit- und Werkzeugtests, Analysen, Stand-/Link-/Ablageprüfung, Datenschutz, Startprobe |
| Vollprüfung | `python3 -B tests/tools/pruefen.py --zugang-nativ --modus voll --protokoll <Ordner> --timeout 900` | zusätzlich alle Suiten aus `SUITEN` (darunter T312, T316, T318, T320, T330, T333, Startwege) und Beispiel-/Releasedaten |
| GitHub | `.github/workflows/python-app.yml` | Prüfstufen nach [`pruefstufe.py`](../../../.github/scripts/pruefstufe.py); PRs nach `main` immer voll |
| macOS-Paket | `.github/workflows/macos-paket.yml` (Aufruf durch `python-app.yml` und `release.yml`; per `workflow_dispatch` mit `vollpruefung`) | Bundlebau mit eigener Tk 9.1, isolierter Start, optional native Vollprüfung |

Der Selbsttest selbst ist zugleich der schnellste Nachweis auf einem fremden Rechner:

```bash
cd src/glide
python3 -m glide_shell.selftest      # Exitcode 0 ok, 1 Befund, 2 kein Tk-Fenster
python3 -O -m glide_shell.selftest   # muss dasselbe melden
```

Lokal auf dem Mac die Vollprüfung mit `--vordergrund` und ohne `tests/tools/hintergrund` im `PYTHONPATH` laufen lassen, wie der macOS-Workflow: Im Hintergrundmodus bekommen die Prüffenster keinen Tastaturfokus, und Fälle wie `kompakt_verlorenes_loslassen` melden `focus: None`. Während des Laufs Maus und Tastatur nicht benutzen. Der frühere Hänger in `anhangsnamen` war eine echte Umbruchschaukel und ist seit V1.69 behoben (QA-Bericht).

## 6. Versionierung

| Zähler | Ort | Wann erhöhen |
|---|---|---|
| `SHELL_VERSION` (derzeit 0.16.0; `SHELL_COMPAT_SINCE` 0.6.2 hebt nur ein inkompatibler Schnitt) | `glide_shell/__init__.py` | Minor bei neuem Baustein oder neuer öffentlicher Funktion; Patch bei Korrektur ohne Schnittstellenänderung; Major (≥1.0) erst bei einer zugesagten stabilen Schnittstelle |
| Glide-System-Version (derzeit V1.123.1) | `GLIDE_SYSTEM_VERSION`, Kopf und Versionstabelle in [`src/glide/README.md`](../src/glide/README.md) | jeder Schnitt mit neuem Modul, neuem Test oder geändertem Katalog; `test_glide_system.py` prüft, dass Datei und Katalogkopf übereinstimmen |
| App-Version (der Quellstand ist 1.3.0-Kandidat) | `VERSION`, `app.pyw` | nur in einer Produktionsrunde |
| Aufgabenformat (26) | Datenformat | Shell-Arbeit ändert es nicht |
| Entscheidungen | [Arbeitsrichtung](ARBEITSRICHTUNG.md) | jeder neue Baustein braucht eine Inhaberfreigabe (D96-Muster), festgehalten als neue Zeile D9x; dann Bereichsangabe „D01–D9x“ in `AGENTS.md`, `CLAUDE.md`, Übergabe und `docs/ai/gemini/*` mitziehen |

Verlauf: V1.92 Aktionsgriff, Ablageanzeige und Glyphenversatz in `custom_controls` (0.9.0) · V1.91 `spellcheck` (Rechtschreibvertrag ohne Engine, 0.8.0) · V1.90 `compat`, `conformance`, `showcase`, `SHELL_COMPAT_SINCE`, Bento-Übernahme `--mit-bento`, Shell-First-Vertrag und Migrationsanleitung (D106, 0.7.0) · 3.62.0–3.68.0 Pakete 1–5 flach in `src/glide` (D86) · V1.61–V1.62 Restkopplung R1–R4 (D94) · V1.64 Unterpaket `glide_shell` 0.1.0 und Demohost (D95) · V1.66 `motion`, Übernahmewerkzeug (0.2.0) · V1.67 `window_geometry`, `system_appearance`, `redo_history`, englische Meldungen (D96, 0.3.0) · V1.68 Selbsttest, Demohost, Anleitung (D97, 0.4.0) · V1.69 `text_fit`, `action_picker`, `runtime_paths` (D98, 0.5.0) · V1.84 `command_history` und `app_host`, Konzeptphasen 4 und 5, Anleitung für neue Projekte (D99, 0.6.0) · V1.85 `install_close` für eingebettete Fenster, Startprompt (0.6.1) · V1.86 Multi-Agent Readiness, Commit-Pin, Lizenz, Manifest-Prüfung 13/13, Referenzhost T337, Agenteneinstieg T338, portabler Designvertrag (0.6.2).

## 7. Übernahme in ein Folgeprojekt

```bash
python3 -B 01_Repository/Glide/scripts/pflege/shell_uebernehmen.py <projekt>/src             # anlegen/aktualisieren
python3 -B 01_Repository/Glide/scripts/pflege/shell_uebernehmen.py --pruefen <projekt>/src   # nur prüfen
python3 -B 01_Repository/Glide/scripts/pflege/shell_uebernehmen.py --ersetzen <projekt>/src  # bewusst überschreiben
```

- Kopiert alle `*.py` und `*.md` aus `glide_shell/` und schreibt `glide_shell/SHELL_MANIFEST.json` (`paket`, `shell_version`, `glide_system_version`, `quell_commit`, `quelle_unveraendert`, `lizenz` MPL-2.0, `dateien` mit SHA-256).
- `--pruefen` meldet je Datei `aktuell`, `veraltet`, `verändert`, `fehlt`, `neu in der Quelle` oder `nicht mehr in der Quelle`.
- Ohne `--ersetzen` bricht die Übernahme ab (Exitcode 2), wenn eine Datei vom eigenen Manifest abweicht, der Zielordner ohne Manifest nicht leer ist oder eine neue Shell-Datei eine eigene Datei gleichen Namens überschreiben würde.
- **Transaktionssicherheit & atomares Rollback:** Vor Schreiboperationen wird ein Snapshot des Bestands angelegt. Tritt beim Kopieren, Löschen veralteter Module oder Schreiben des Manifests ein Fehler auf (oder weicht die Nachprüfung ab), stellt das Werkzeug den Ausgangszustand vollständig wieder her; neu angelegte Ordner werden rückstandslos bereinigt.
- **Agenten-Bootstrap & Projektwurzel:** Mit `--agenten-bootstrap` werden neutrale `AGENTS.md` und Agenten-Skills (`.agents/skills/glide-shell/SKILL.md`, `.claude/skills/glide-shell/SKILL.md`) provisioniert. Die Projektwurzel wird aufwärts anhand von Markern (`.git`, `pyproject.toml`, etc.) oder Layouts erkannt, oder per `--projekt-root <PFAD>` vorgegeben. Alle Markdown-Links werden dynamisch relativ berechnet. Bei Fehlern greift ein atomares Rollback (`BootstrapTransaction`).
- **Pfad- und Manifestsicherheit:** Symlinks im Zielordner oder im Manifest sowie unzulässige Pfadtraversale (`..`, führende Slashes) werden strikt abgewiesen.
- **Multi-Host Provider-Isolation:** `custom_controls._default_font`, `paint_canvas_backdrop` und `CanvasLabel._render` prüfen vor globalen Providern zunächst widget- und toplevel-spezifische Attribute (`_font_provider`, `_backdrop_painter`, `_ink_provider`), sodass mehrere Hosts oder Fenster im selben Prozess isoliert mit unterschiedlichen Schriften und Hintergründen betrieben werden können.
- Ziele im Glide-Quellbaum lehnt das Werkzeug ab.
- Die E07-Übergabe verwendet `framework_checkpoint.py --commit <SHA> <Ziel>`. Paket-, Lizenz- und Werkzeugbytes stammen aus Git-Objekten; Manifest und Snapshot-ID sind dadurch unabhängig von Checkout-Zeilenenden. Checkpoints mit lokalen Änderungen dienen der Entwicklung und kennzeichnen die Arbeitsbaumquelle im Manifest. Bei Rückkehr zur Sicherung einer Shell ohne Bento entfernt das Übernahmewerkzeug die unveränderte, erstmals installierte Bento-Kopie. Eigene Dateien oder Änderungen sperren diesen Rückweg vor der Wiederherstellung.
- Danach im Folgeprojekt `python3 -m glide_shell.selftest` ausführen.

## 8. Glide als Host – wo die Shell eingebunden ist

Die Anwendungskomposition der Startseite folgt dem [Bento-Startseitenvertrag](GLIDE_BENTO_SYSTEM_KONZEPT.md#verbindlicher-startseitenvertrag). Host-Navigation, Einstellungen und Fokus nutzen vorhandene Shell-Verträge. Karten und Fachprojektionen sind Host-Kopplung oberhalb der Shell.

| Glide-Modul | Shell-Baustein | Was beim Host bleibt |
|---|---|---|
| `app.pyw` | `modal_session`, `window_lifetime`, `custom_controls`, `desktop_adapter`, `motion` (`from glide_shell import …`) | Fassaden wie `ListApp.run_modal`, Designs, Texte |
| `app.pyw` (`main`, `app_host()`) | `app_host.AppHost` | `before_tk` (Schriften, Windows-Kennung), `preflight` (`startup_tk_check`, `startup_data_dir_check`), Startfenster, `ListApp` als Controller |
| `app.pyw` (`ListApp`) | `app_host.bind_shortcuts`, `attach_menubar`, `install_close`, `install_signal_shutdown` | Kürzeltabelle `keyboard_shortcuts`, `host_platform`, `on_close`, externes `SIGTERM`, Windows-Menüknöpfe |
| `app.pyw` (`ListApp.command_history`) | `command_history.CommandHistory` | Stand `undo_state`, Herstellen `apply_snapshot`, Rückweg, Pinnwand-Einträge beim Wiederholen, Meldungen |
| `compact_mode.py` | `window_geometry` | Mindestmaße (`COMPACT_MIN`), Kürzelregel, Kompaktlage |
| `appearance.py` | `system_appearance` | Designpaare, Hintergrundwahl |
| `undo_history.py` | `redo_history` | Pinnwand-Einträge |
| `ui_design.py` | `text_fit` | Skalen, Titelgrenze `clip_title`, `task_title`, `today_columns` |
| `action_menu.py` | `action_picker` | Sperrgründe, Platzhalter, Zustandstexte, Suchschlüssel aus `content_search` |
| `runtime_config.py` | `runtime_paths` | `Glide`, `GLIDE_DATA_DIR`, `GLIDE_CACHE_DIR`, `datenordner.json`, `RuntimePaths`, Meldungen |

Nicht in der Shell und nicht freigegeben: S12 Barrierefreiheit (`accessibility*`). Den Inhalt der Rückgängig-Schritte und die Ansichten behält `ListApp`.

## 9. Ablauf: neuen Baustein hinzufügen (Prüfliste)

1. Freigabe des Inhabers einholen (Entscheidungsvorlage nach D96) und als D9x in der Arbeitsrichtung festhalten.
2. Neutralen Teil nach `glide_shell/<name>.py` legen; Kopfzeile `Shell-Paket N: …`; Laufzeittexte Englisch; keine verbotenen Namen; Name darf nicht mit einem Glide-Modul kollidieren.
3. Glide-Modul auf Weitergabe umstellen; Glide-Werte als Argumente einreichen; bestehende Glide-Tests unverändert grün halten.
4. `SHELL_MODULE` in T319 ergänzen; Verhaltenstest (Muster T332/T334) mit `assertIs` für die Weitergabe.
5. `__init__.py`: Docstring-Liste, `__all__`, `SHELL_VERSION` anheben.
6. Selbsttest um eine Prüfung ergänzen, Zahl in T333 anpassen.
7. Dateilisten in `abgleich_07.py` und `baue_app.py` ergänzen.
8. Doku nachziehen: Anleitung (DE führend, EN), Shell-Konzept §6/§7, Architektur, Katalog (Versionszeile, M-/T-Zeilen, Zählungen, Kopf), `GLIDE_SYSTEM_VERSION`, CHANGELOG, QA-Testplan, QA-Bericht, Entwicklungsplan §21.x, Übergabe- und Meilensteinkopf, Bereich „D01–D9x“, dieses Handbuch.
9. Grundstufe und gezielte Suiten; vor dem Phasenende eine Vollprüfung (D51).

## 10. Git-Ablauf und Stolperstellen

- Commits im frischen Klon außerhalb OneDrive; Identität aus dem letzten `main`-Commit; keine Force-Pushes; keine Tags oder Releases ohne Freigabe.
- Nie stagen: `20_Grafik_Master/09_Inspiration/`, `GLIDE_STEPS_GESAMTAUDIT_V2_2026-11-10/`, `glide_master_audit_bericht.md`, `SQLite-Copyright.md`.
- Vor dem Commit `__pycache__` entfernen; kein `py_compile`; keine Benutzerpfade in versionierten Dateien (CI „Datenschutz“).
- Aufeinander aufbauende Zweige gegen `main` mit **„Create a merge commit“** mergen. Nach einem Squash-Merge `origin/main` in den Folgezweig mergen und dessen geprüften Baum behalten (`git restore --source=<zweig> --staged --worktree :/`), dann normal pushen.
- `07_Python-Versionen` und der Lieferstand ändern sich nur in einer Produktionsrunde; die Grundstufe meldet Abweichungen dorthin als zulässigen Hinweis.
- OneDrive: Pfade kurz halten (Prüfkopien in `~/gq`), vor Befunden über fehlende Dateien einen Synchronisationsfehler ausschließen.

## 11. Einstieg für eine neue KI-Sitzung

1. [AGENTS.md](../AGENTS.md) und [CLAUDE.md](../../../CLAUDE.md) lesen.
2. Dieses Handbuch, dann [Shell-Konzept](GLIDE_SHELL_FRAMEWORK_KONZEPT.md) §6–§7 und D94–D99 in der [Arbeitsrichtung](ARBEITSRICHTUNG.md).
3. `SHELL_MODULE` in T319 als Schnittstellenvertrag; Quelltext des betroffenen Moduls **und seiner Glide-Aufrufer** (Funktionsnamen suchen).
4. Gezielte Prüfung aus §5, dann Grundstufe.
5. In Claude-Code-Sitzungen lädt der Projekt-Skill `glide-shell` (`.claude/skills/glide-shell/SKILL.md`) dieses Handbuch.
6. Wer die Shell nicht ändert, sondern in einem **neuen Projekt nutzt**, liest stattdessen [`KI_ANLEITUNG_NEUE_PROJEKTE.md`](../src/glide/glide_shell/KI_ANLEITUNG_NEUE_PROJEKTE.md) im Paket; der Startprompt dafür steht in [`STARTPROMPT_KI.md`](../src/glide/glide_shell/STARTPROMPT_KI.md).


## Produktinfo und Katalog in Folgeprojekten

Der [Owner-Vertrag vom 03.12.2026](ARBEITSRICHTUNG.md#inhabervorgaben-aus-der-phase-iii-abnahme-03122026) gilt ausdrücklich für Glide, STEPS, Chess & Chains und spätere Hosts.

- **Shell:** Offlinedaten über `software_catalog.Catalog` und `AppInfo`, Linkvalidierung und Öffnen auf Nutzeraktion. Produktidentität, Credits, Profil und Linkziele gehören in die Host-/Katalogdaten. Gemeinsame Bedienelemente und Fokusregeln bleiben Shell-Verträge.
- **Bento:** Gemeinsame quadratische Produktkarten, visuelle Rollen und Bildfallbacks aus `glide_bento.marketing`. Startseiten-Komposition und Visualisierungen folgen dem [Bento-Vertrag](GLIDE_BENTO_SYSTEM_KONZEPT.md#darstellung-in-der-produktfamilie-owner-vorgabe-03122026).
- **Host:** Bindet „Über <Produkt>“ und „Weitere Programme“ in den regulären Hilfe-Einstieg ein. Übernimmt die produktbezogenen Texte, Versionen, Lizenz und Bilder. Verlinkt im eigenen Repo die Übernahmequelle und dokumentiert den eingesetzten Checkpoint und den eigenen Hell-/Dunkel-, Tastatur- und Paketnachweis.
- **Übernahme:** Kanonische Implementierung zuerst in Glide prüfen. Anschließend aus dem freigegebenen gemeinsamen Checkpoint mit `shell_uebernehmen.py --mit-bento` übernehmen. E07 bleibt historischer Referenzstand. Der Umsetzungseintrag in STEPS und Chess & Chains folgt dem jeweiligen Integrationssprint E07-A/B; dieses Handbuch gibt beiden denselben prüfbaren Vertrag.
