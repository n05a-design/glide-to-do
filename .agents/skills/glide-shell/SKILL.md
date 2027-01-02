---
name: glide-shell
description: Arbeit an der Glide Shell (Unterpaket src/glide/glide_shell) oder ihre Nutzung in einem Folgeprojekt. Verwenden bei Änderungen an modal_session, window_lifetime, custom_controls, desktop_adapter, motion, window_geometry, system_appearance, redo_history, text_fit, action_picker, runtime_paths, command_history, app_host, color_roles, settings_registry, controls (einschließlich HeaderCard), workspaces, selftest oder demo, bei der Nutzung der Shell in einem neuen Projekt, beim Herauslösen weiterer Bausteine aus Glide, bei SHELL_VERSION, dem Übernahmewerkzeug shell_uebernehmen.py, dem Framework-Checkpoint framework_checkpoint.py, der Aktualisierung einer vorhandenen Kopie, dem Selbsttest oder den Shell-Tests T319, T330–T334, T336–T338, T375, T376, dem Referenzhost oder dem portablen Designvertrag.
---

# Glide Shell

Produktarbeit auf dem festgelegten Framework-Stand fortsetzen. Für die Entwicklung gelten [Q1–Q5](../../../01_Repository/Glide/docs/05_QA_TESTPLAN.md#produktentwicklung-und-prüfstufen) nach Risiko. Vollprüfungen bündeln, Pflichtgates erhalten.

Dieser Skill ist nur der Einstieg. Inhalt und Regeln stehen an ihren Quellen:

1. **Arbeitshandbuch:** `01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md` – Bausteine, Host-Verträge, erzwungene Regeln, Tests, Prüfwege, Versionierung, Übernahme, Git-Ablauf und Prüfliste für neue Bausteine.
2. **Grenzen und Entscheidungen:** `01_Repository/Glide/docs/GLIDE_SHELL_FRAMEWORK_KONZEPT.md` §6–§7 und D86, D94–D99 in `01_Repository/Glide/docs/ARBEITSRICHTUNG.md`. Ein neuer Baustein braucht eine Inhaberfreigabe.
3. **Schnittstellenvertrag:** `SHELL_MODULE` in `01_Repository/Glide/tests/unit/test_shell_importregel.py` (T319). Signaturänderungen dort im selben Commit.
4. **Nutzung für Folgeprojekte:** `01_Repository/Glide/src/glide/glide_shell/README.de.md` (führend) und `README.md` (englische Fassung); für KI-Agenten, die ein neues Projekt bauen, `KI_ANLEITUNG_NEUE_PROJEKTE.md` (führend) und `AI_GUIDE_NEW_PROJECTS.md` im selben Ordner; den Startprompt für neue Sitzungen `STARTPROMPT_KI.md`.
5. **Schnelle Prüfung:** in `01_Repository/Glide` mit isoliertem `GLIDE_DATA_DIR` T319, T332, T334, T336, T331, `test_shell_selbsttest.py`, `test_shell_demohost.py` und `test_shell_referenzhost.py` (T337); danach die CI-Grundstufe.
6. **Gestaltung:** `01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md`, Abschnitt „Portabler Designvertrag für Folgeprojekte“ (Regel-IDs, Geltung, Prüfkriterien).
7. **Shell-First (D106):** `01_Repository/Glide/src/glide/glide_shell/DESIGN_RICHTLINIEN.md` §5 – Abhängigkeiten, Entscheidungsreihenfolge, Individualisierung, Ausnahmen. Bestehende Anwendungen: `KI_MIGRATION_BESTEHENDE_ANWENDUNG.md` im Paket. Durchsetzung: `python -m glide_shell.conformance src/glide` (T353), Versionsprüfung `compat.require_shell`, Galerie-Register `showcase` (jede neue Komponente braucht einen Eintrag; T354/T355).

Arbeitsregeln und Produktgrenzen bleiben in `01_Repository/Glide/AGENTS.md`, `AGENTS.md` (Wurzel) und `CLAUDE.md`. Dieser Skill liegt wortgleich unter `.claude/skills/glide-shell/` (Claude Code, Copilot) und `.agents/skills/glide-shell/` (Antigravity, Codex, Gemini); T338 prüft die Gleichheit. Nicht verwechseln mit dem Produkt-Skill `01_Repository/Glide/skills/glide-to-do` (Glide-Importdateien).

Seit Shell 0.13.4 liefern `color_roles.card_action_colors()` und `controls.card_action_surface()` kontrastkonforme Ruhe-/Hover-/Drück-/Fokusfarben für `ShellButton` auf farbigen Karten (oder über `roles["action_surface"]`); neutrale Karten beenden die Vererbung.
Seit Shell 0.16.0 (D110) meldet `TaskQueue.close()` den tatsächlichen Worker-Abschluss. Der gemeinsame Timeout und `shutdown_event` stehen im Shell-Handbuch.

Seit Shell 0.13.3 folgt `HeaderCard` wachsendem und schrumpfendem Inhalt ihrer Slots. Der Hostscan der 0.13.1-Korrektur bleibt erhalten.

Seit Shell 0.13.0 (D112): neutrale `HeaderCard` mit Identitäts-, Kompakt- und Werkzeugslots für vorhandene Inhalte; die Hostanwendung liefert Produktinhalt, Theme und Aktionen. Demo, Galerie und portabler Designvertrag zeigen die Integration ohne Bento-Abhängigkeit.

Seit Shell 0.12.0 (E06-M): freigegebene Produktlogos unter `glide_shell/brand_assets/` (sichere SVGs + 256-px-PNG-Fallbacks), sichere Ressourcenauflösung (`validate_asset_path`, `resolve_logo_path`, `Catalog.logo_path`) und vervollständigter `ECOSYSTEM_CATALOG.json` (`2026.11.29`) mit vollständigen offiziellen GitHub-Beschreibungen (DE/EN) für Glide, STEPS und Chess & Chains.

Seit Shell 0.11.0 (E03/E05): Softwarekatalog (`software_catalog`, `ECOSYSTEM_CATALOG.json`), Symbolvertrag und -auswahl (`symbols`, `symbol_picker`), begrenzte Caches (`resources`) und Hintergrundaufträge (`background`).

Seit Shell 0.10.0 (E02): Farbrollen und Theme-Provider (`color_roles`), Einstellungsregister (`settings_registry`), allgemeine Bedienelemente (`controls`: `ShellButton`, `SearchField`, `Tooltip`, `Toolbar`) und Arbeitsbereiche (`workspaces`). Eine vorhandene Kopie wird nach [AKTUALISIERUNG.md](../../../01_Repository/Glide/src/glide/glide_shell/AKTUALISIERUNG.md) aktualisiert (Sicherung, Host-Vertrag, Rückkehr); Folgeprojekte übernehmen aus einem Checkpoint, nie aus dem laufenden Glide-Arbeitsbaum.

Aktionsgriff, Ablageanzeige und optische Glyphenzentrierung (Shell 0.9.0) nutzen den [portablen Designvertrag](../../../01_Repository/Glide/src/glide/glide_shell/DESIGN_RICHTLINIEN.md). Der Host bestimmt gültige Ziele und Datenmutationen.

Für Startseiten gilt ergänzend der [verbindliche Bento-Startseitenvertrag](../../../01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md#verbindlicher-startseitenvertrag). Allgemeine Navigation, Einstellungen und Fokus bleiben Shell-Verträge. Der Host liefert Karten, Fachaktionen und das Integrationsmanifest.

Seit Shell 0.18.0 trägt der Einstellungsentwurf validierte Objekte und Listen, ungültige Rohtexte und feldweisen Abgleich nach eigenständig bestätigten Host-Aktionen. Siehe T394/T401 und Shell-Handbuch.

Für gemeinsame Textachsen und semantische Abstände gilt der portable D115-Vertrag. Host-Adapter übernehmen die gemeinsamen Referenzwerte. M3 klärt die neutrale Quelle; Shell bleibt unabhängig von Bento.

## Aktueller Hoststand

Glide nutzt Shell 0.27.3 mit Bento 0.16.2. Der Einstellungsfuß nutzt die optionale `settings_button_factory` von `WorkspaceHost`. Der Host kann über `tooltip_text()` den Hinweis abhängig von der sichtbaren Beschriftung liefern. Versionsquelle und Integrationsgrenzen stehen im [Shell-Handbuch](../../../01_Repository/Glide/docs/GLIDE_SHELL_KI_HANDBUCH.md).

## Verbindlicher Außenfluchten- und Viewport-Vertrag (Shell 0.27.1)

- `widget_focus_inset`, `ThemedAutoScrollbar.place_in_margin(..., inset=widget_focus_inset(canvas))` und `margin_scrollbar_geometry(..., right_inset=0)` nutzen die äußere Abstandsspur unter Erhalt bestehender Fokusrahmen (`highlightthickness=2`) und klarem `extra_inset`-Vertrag.
- `WorkspaceHost` blendet eine leere `actionbar` aus (`0 px` Höhe).
- Checkpoints ab Shell `0.27.1` bündeln `tools/glide_layout_qa.py` (`QA_CONTRACT_VERSION = "1.1.0"`, 16 Fehlerklassen) revisionsgebunden über `framework_checkpoint.py`; historische Checkpoints bleiben ohne `glide_layout_qa.py` reproduzierbar.
- Jede Prüfung misst tatsächlich sichtbare Kartenaußenkanten gegen die `HeaderCard` (linke/rechte Außenflucht, `0` logische Einheiten Sollversatz), deckt Navigation (`expanded`/`compact`/`hidden`), Scrollbar-Gutter, Fokusrahmen, `extra_inset`, Canvas-Insets, native Skalierung, produktive Ansichten und negative Regressionen ab und erteilt keine Freigabe allein anhand von Tokenwerten oder Komponentenexistenz.

## Historisch: G6.2 WorkspaceHost-Erweiterung (18.12.2026)

Glide Shell 0.22.1 (kompatibel seit 0.6.2), Glide Bento 0.11.0 (Mindest-Shell 0.19.1), Glide-System V1.141.1. `WorkspaceHost` unterstützt optional `navigation_factory`, `show_actionbar`, `show_status` (ohne leeren `rechts`-Container bei `show_actionbar=False`/`show_status=False` sowie Schutz direkt zurückgegebener `host.area`), `set_labels()` und zentrale temporäre Unterdrückung über `set_sidebar_suppressed()` für langlebige externe Navigationsadapter ohne Widget-Zerstörung inklusive Wiederherstellung nach `sidebar=False`/Kompaktmodus (`_nav_state` sowie `_restore_nav_map()` auf `<Map>` von `sidebar_canvas` für X11) und transaktionalem `on_sidebar_state`-Abbruch vor Zustandswechsel; `ScrollRouter` prüft tatsächliche Widget-`bindtags()` in Tk-Reihenfolge mit Pre-Class-Grenzprüfung gegen Doppel-Scrollen nativer Widgets und bewahrt vertikale/horizontale `<TouchpadScroll>`-Gesten. In Glide selbst bindet `sidebar_host.py` (`mount_listapp_workspace_host()` / `ListAppWorkspaceController`) die produktive `ListApp` (`app.pyw`) inklusive realem D113-Kopfschalter-Dreifachzyklus (`toggle` / `toggle_tooltip` mit `sidebar.toggle.*`) und `core_accessibility`-Bindung des Einstellungsfußes (`_sync_settings_button_accessibility`) an `WorkspaceHost` (`GLIDE_INTEGRATION_MANIFEST.json`: `workspace.status = "integrated"`). Nach Inhaberfreigabe für Variante B entfällt das redundante Kopf-Zahnrad `ListApp.settings_button` (D113-Ausnahme geschlossen), Einstellungen öffnen über Seitenleisten-Fußzeile (erweitert/kompakt), Anwendungsmenü, `::tk::mac::ShowPreferences`, `Cmd/Strg+,`, Überlaufmenü und Kompaktmodus-Menü. Statische sichtbare Aktionsbeschriftungen DE/EN bleiben ohne Auslassungspunkte; Folgeprojekte übernehmen ausschließlich aus qualifiziertem, freigegebenem Git-Blob-Checkpoint; dieser lokale Kandidat ist noch kein freigegebener Consumer-Pin.

Bei der Übernahme eines Tk-Auftrags mit adopt bleibt der Aufrufer bei Ablehnung zuständig. Nur aktive Aufträge des eigenen Widgets übergeben. Relative Importe in die Konformitätsprüfung einbeziehen. Der Checkpoint e0ab6d03 bleibt historisch gebunden. Vor jeder Host-Übernahme die tatsächlichen Dateien vergleichen.


D125: `design_contract` (`DESIGN_CONTRACT_VERSION = 2`, 55 Rollen, `row_height()`) ist kanonische Quelle für Abstände, Höhen, Breiten und Breakpoints; verpflichtende 15 Geometrie-Governance-Regeln in `.agents/skills/design-richtlinien/SKILL.md` (`T431`/`T432`).

Application Chrome und Kachelpflicht (01.01.2027): Verbindliche Regel in `01_Repository/Glide/src/glide/glide_shell/DESIGN_RICHTLINIEN.md#application-chrome-und-kachelpflicht-01012027` (kein ungruppierter Inhalt außerhalb vorgesehener Kacheln/Karten für globale Header, Navigation, lokale Werkzeugleisten, Statusinformationen, KeyboardDock, Arbeitsflächen, Inspektoren, Dialoginhalte; native Fensterrahmen/Menüs erhalten; keine unnötige Verschachtelung/doppelten Abstände; Einstellungen global ausschließlich im feststehenden Sidebar-Footer). Der gemeinsame Laufzeitstand bleibt unverändert auf Checkpoint `9d4ee02b` (Shell `0.27.3`, Bento `0.16.2`).
