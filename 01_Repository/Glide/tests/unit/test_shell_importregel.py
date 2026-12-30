# SPDX-License-Identifier: MPL-2.0
"""Zentrale Liste der Shell-Module und ihre Importregel (D86, ohne Tk-Import).

Die Shell liegt seit D95 als Unterpaket `src/glide/glide_shell` neben den
Glide-Modulen. Was zur Shell gehört, steht hier in `SHELL_MODULE`. Jedes
dieser Module darf nur die Standardbibliothek, `tkinter` und andere
Shell-Module importieren und keinen Glide-Wert kennen
(Abhängigkeitsrichtung Host → Shell → Tk). Ein Modul, das sich im Kopf als
Shell-Paket ausweist, muss in der Liste stehen.

Der Test liest die Quellen nur als Syntaxbaum. Das Verhalten prüfen
`tests/integration/test_modalvertrag.py` und
`tests/integration/test_fensterlebensdauer.py`.
"""
import ast
from pathlib import Path
import re
import sys
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
# Seit D95 liegt die Shell als Unterpaket `glide_shell` neben den Glide-Modulen.
SHELL = SRC / "glide_shell"
PAKET = "glide_shell"

# Modul: öffentliche Schnittstelle (Funktion oder Klasse.Methode: Parameter ohne self)
SHELL_MODULE = {
    "modal_session": {
        "modal_over": ["root", "parent"],
        "remember_focus": ["root", "dialog", "parent"],
        "return_focus": ["root", "dialog", "remembered"],
        "wait_modal": ["root", "dialog", "parent", "log_error"],
        "create_dialog": ["parent", "title", "background", "transient", "withdrawn", "resizable", "minsize"],
        "run_modal": ["root", "dialog", "parent", "background", "max_screen_share", "log_error"],
    },
    "window_lifetime": {
        "AfterScope.__init__": ["widget", "close_on_destroy"],
        "AfterScope.after": ["delay_ms", "callback"],
        "AfterScope.after_idle": ["callback"],
        "AfterScope.adopt": ["job"],
        "AfterScope.pending": [],
        "AfterScope.cancel": ["job"],
        "AfterScope.cancel_all": [],
        "AfterScope.close": [],
        "scope_for": ["widget"],
        "pending_jobs": ["widget"],
    },
    "custom_controls": {
        "ActionHandle.__init__": ["master", "glyph", "background", "foreground", "font", "padding",
                                  "hover_background", "hover_foreground", "command"],
        "DropIndicator.show": ["bounds", "zone", "color", "indent"],
        "DropIndicator.clear": [],
        "symbol_ink_offset": ["bounds", "scale", "advance", "ascent", "linespace"],
        "rounded_rect_points": ["x1", "y1", "x2", "y2", "radius"],
        "card_surface_geometry": ["width", "height", "radius", "border_width", "shadow"],
        "update_card_surface": ["canvas", "surface_item", "shadow_item", "width", "height", "radius",
                                "fill", "outline", "border_width", "shadow"],
        "bind_resize": ["widget", "callback", "add"],
        "paint_canvas_backdrop": ["canvas"],
        "set_font_provider": ["provider"],
        "set_ink_provider": ["provider"],
        "set_backdrop_painter": ["painter"],
        "CanvasLabel.set_halo": ["farbe"],
        "CanvasLabel.set_contrast_fg": ["farbe"],
        "CanvasLabel.text_size": [],
        "GlideCheckbutton.select": [],
        "GlideCheckbutton.deselect": [],
        "GlideCheckbutton.toggle": [],
        "GlideCheckbutton.invoke": [],
        "GlideRadiobutton.select": [],
        "GlideListbox.size": [],
        "GlideListbox.curselection": [],
        "GlideListbox.activate": ["index"],
        "GlideListbox.see": ["index"],
        "GlideScale.get": [],
        "GlideScale.set": ["value", "invoke_command"],
        "widget_focus_inset": ["widget"],
        "margin_scrollbar_geometry": ["margin", "preferred_width", "min_width", "min_clearance", "right_inset"],
        "ThemedAutoScrollbar.set_command": ["command"],
        "ThemedAutoScrollbar.set_theme": ["bg_color", "track_color", "thumb_color", "active_thumb_color"],
        "ThemedAutoScrollbar.set": ["first", "last"],
        "ThemedAutoScrollbar.is_scrollable": [],
        "ThemedAutoScrollbar.place_in_margin": ["margin", "visible", "preferred_width", "min_clearance", "rely", "relheight",
                                                "inset", "top_inset", "bottom_inset", "right_inset", "min_width"],
    },
    "motion": {
        "progress": ["elapsed", "duration_ms"],
        "Transitions.__init__": ["schedule", "unschedule", "clock"],
        "Transitions.start": ["key", "update", "finish", "enabled", "duration_ms"],
        "Transitions.cancel": ["key"],
        "Transitions.close": [],
    },
    "window_geometry": {
        "parse": ["geometry"],
        "format_geometry": ["width", "height", "x", "y"],
        "clamp": ["width", "height", "x", "y", "screen_width", "screen_height", "minimum", "origin"],
        "keep_visible": ["x", "y", "width", "bounds", "margin"],
    },
    "system_appearance": {
        "resolve": ["auto", "system_dark", "current"],
        "windows_is_dark": ["read_value"],
        "linux_is_dark": ["color_scheme", "gtk_theme"],
        "tk_is_dark": ["answer"],
    },
    "redo_history": {
        "RedoHistory.__init__": ["limit"],
        "RedoHistory.note_write": [],
        "RedoHistory.clear": [],
        "RedoHistory.mark": ["undo_stack"],
        "RedoHistory.validate": ["undo_stack"],
        "RedoHistory.peek": [],
        "RedoHistory.push": ["entry", "undo_stack"],
        "RedoHistory.pop": [],
        "RedoHistory.restore": ["entry"],
    },
    "command_history": {
        "Command.execute": [],
        "Command.undo": [],
        "Command.redo": [],
        "is_command": ["entry"],
        "CommandHistory.__init__": ["capture", "apply", "rollback", "stack", "redo", "limit", "can_trim", "prepare", "link"],
        "CommandHistory.can_undo": [],
        "CommandHistory.can_redo": [],
        "CommandHistory.note_write": [],
        "CommandHistory.record": ["state", "trim"],
        "CommandHistory.execute": ["command"],
        "CommandHistory.trim": [],
        "CommandHistory.undo": [],
        "CommandHistory.redo_step": ["handle"],
        "CommandHistory.clear": [],
    },
    "app_host": {
        "platform_of": ["windowing_system"],
        "AppHost.__init__": ["before_tk", "preflight", "splash", "on_ready", "show_error", "tk_factory", "on_callback_error"],
        "AppHost.add_shutdown": ["step"],
        "AppHost.shutdown": [],
        "AppHost.create_root": [],
        "AppHost.check": ["root"],
        "AppHost.build": ["controller_factory", "root"],
        "AppHost.run": ["controller_factory", "mainloop"],
        "attach_menubar": ["root", "menubar"],
        "primary_shortcuts": ["key", "handler", "platform", "shift"],
        "bind_shortcuts": ["widget", "entries", "platform"],
        "install_close": ["root", "on_close", "platform", "quit_command", "scope"],
        "install_signal_shutdown": ["root", "on_close", "scope", "poll_ms", "signals"],
    },
    "text_fit": {
        "clip": ["text", "limit", "ellipsis"],
        "fit": ["text", "measure", "width", "ellipsis"],
        "settled_wrap_width": ["width", "seen"],
        "pad_to_width": ["text", "target", "measure", "filler", "limit"],
        "aligned_markers": ["markers", "measure", "filler"],
    },
    "action_picker": {
        "check_label": ["label", "checked"],
        "clean_label": ["raw"],
        "entries": ["rows", "sections", "skip", "placeholders", "reason", "fallback_section", "limit"],
        "plain_key": ["text"],
        "label_rank": ["text", "key", "search_key"],
        "search": ["values", "query", "search_key"],
        "grouped": ["values", "order"],
        "first_enabled": ["values"],
        "counts": ["values"],
    },
    "runtime_paths": {
        "platform_data_dir": ["app_name", "platform", "environ", "path"],
        "platform_cache_dir": ["app_name", "platform", "environ", "path", "windows_subdir", "linux_name"],
        "env_dir": ["environ", "name", "path"],
        "read_pointer": ["pointer_file", "key"],
        "resolve_base": ["explicit", "environ", "env_name", "default_dir", "pointer_file"],
    },
    "selftest": {
        "check_version": ["_root"],
        "check_geometry": ["root"],
        "check_appearance": ["root"],
        "check_redo": ["_root"],
        "check_scope_and_motion": ["root"],
        "check_controls": ["root"],
        "check_modal": ["root"],
        "check_text_fit": ["root"],
        "check_action_picker": ["_root"],
        "check_runtime_paths": ["_root"],
        "check_command_history": ["_root"],
        "check_app_host": ["root"],
        "check_manifest": ["_root", "folder"],
        "run": ["out"],
    },
    "demo": {
        "DemoHost.__init__": ["root", "texts", "colors", "geometry"],
        "DemoHost.place": ["geometry"],
        "DemoHost.add": [],
        "DemoHost.undo_step": [],
        "DemoHost.redo_step": [],
        "system_dark": ["root"],
        "DemoHost.tick": [],
        "DemoHost.open_dialog": [],
        "DemoHost.pulse": [],
        "DemoHost.close": [],
        "DemoHost.request_close": [],
        "main": [],
    },
    "compat": {
        "parse_version": ["text"],
        "compatible": ["installed", "minimum", "compat_since"],
        "require_shell": ["minimum", "consumer", "installed", "compat_since"],
    },
    "showcase": {
        "ShowcaseEnv.color": ["role", "fallback"],
        "ShowcaseEntry.__post_init__": [],
        "ShowcaseRegistry.__init__": ["entries"],
        "ShowcaseRegistry.register": ["entry"],
        "ShowcaseRegistry.extend": ["entries"],
        "ShowcaseRegistry.entries": ["framework"],
        "ShowcaseRegistry.frameworks": [],
        "ShowcaseRegistry.get": ["entry_id"],
        "ShowcaseRegistry.coverage": ["expected"],
        "ShowcaseRegistry.problems": [],
        "shell_entries": ["version"],
    },
    "conformance": {
        "imports": ["path"],
        "public_shell_modules": ["shell_dir"],
        "check_project": ["source_root", "host_modules"],
        "module_names": ["path"],
        "host_api_findings": ["shell_dir", "path"],
        "main": ["argv"],
    },
    "design_contract": {
        "role": ["name"],
        "value": ["name"],
        "names": ["prefix"],
        "scaled_font_size": ["nominal", "step"],
        "row_height": ["role_name", "linespace", "icon_height", "padding_y", "focus_width"],
        "validate": [],
    },
    "color_roles": {
        "relative_luminance": ["colour"],
        "contrast_ratio": ["a", "b"],
        "neutral_theme": ["mode"],
        "complete": ["roles"],
        "with_accent": ["roles", "accent", "on_accent"],
        "validate": ["roles"],
        "ThemeProvider.__init__": ["mode", "accent", "overrides", "system_is_dark"],
        "ThemeProvider.roles": [],
        "ThemeProvider.subscribe": ["callback"],
        "ThemeProvider.set_mode": ["mode"],
        "ThemeProvider.set_accent": ["accent"],
    },
    "settings_registry": {
        "Setting.coerce": ["value"],
        "Setting.validate": ["value"],
        "Setting.is_visible": ["values"],
        "SettingsRegistry.__init__": ["settings", "categories"],
        "SettingsRegistry.register": ["setting"],
        "SettingsRegistry.normalize": ["mapping"],
        "SettingsRegistry.defaults": [],
        "SettingsRegistry.groups": [],
        "SettingsRegistry.register_category": ["category"],
        "SettingsRegistry.register_card": ["card"],
        "SettingsRegistry.category": ["category_id"],
        "SettingsRegistry.category_of": ["key"],
        "SettingsRegistry.settings_in": ["category_id", "values"],
        "SettingsRegistry.cards": ["category_id", "values"],
        "SettingsRegistry.categories": ["values", "include_empty", "pages"],
        "SettingsRegistry.unplaced": [],
        "SettingsRegistry.label": ["item", "language"],
        "SettingsRegistry.description": ["item", "language"],
        "SettingsRegistry.search": ["query", "language", "values"],
        "SettingsCategory.is_visible": ["values"],
        "SettingsDraft.__init__": ["registry", "saved"],
        "SettingsDraft.subscribe": ["callback"],
        "SettingsDraft.value": ["key"],
        "SettingsDraft.values": [],
        "SettingsDraft.set": ["key", "value", "raw"],
        "SettingsDraft.mark_invalid": ["key", "message", "raw"],
        "SettingsDraft.raw": ["key"],
        "SettingsDraft.accept_saved": ["key", "value"],
        "SettingsDraft.changes": [],
        "SettingsDraft.is_dirty": ["category"],
        "SettingsDraft.revert": ["key"],
        "SettingsDraft.restore_defaults": ["category"],
        "SettingsDraft.commit": ["save"],
        "SettingsNavigation.__init__": ["ids", "active"],
        "SettingsNavigation.select": ["category_id"],
        "SettingsNavigation.update": ["ids"],
        "SettingsNavigation.step": ["delta"],
        "standard_categories": [],
        "localized": ["value", "labels", "language"],
        "shell_settings": [],
        "shell_cards": [],
        "framework_info": [],
    },
    "controls": {
        "ShellButton.__init__": ["master", "text", "command", "roles", "variant", "size", "icon", "font", "width",
                                 "text_anchor", "text_inset"],
        "ShellButton.invoke": [],
        "ShellButton.set_theme": ["roles"],
        "ShellButton.set_text": ["text"],
        "ShellButton.set_enabled": ["flag"],
        "parent_surface": ["widget"],
        "SearchField.__init__": ["master", "roles", "placeholder", "on_change", "on_submit", "delay_ms", "font"],
        "SearchField.get": [],
        "SearchField.set": ["text", "notify"],
        "SearchField.clear": [],
        "SearchField.flush": [],
        "Tooltip.__init__": ["widget", "text", "roles", "delay_ms", "font"],
        "Tooltip.show": [],
        "Tooltip.hide": ["_e"],
        "Tooltip.detach": [],
        "attach_tooltip": ["widget", "text", "roles", "delay_ms", "font"],
        "Toolbar.__init__": ["master", "roles", "wrap"],
        "Toolbar.add_group": ["name"],
        "Toolbar.plan": ["available"],
        "ToolGroup.add_button": ["text", "command"],
        "HeaderCard.__init__": ["master", "roles", "radius", "padding_x", "padding_y", "border_width"],
        "SidebarSurface.__init__": ["master", "background", "fill", "outline", "radius", "width",
                                    "shadow", "border_width", "minimum_pad_y"],
        "SidebarSurface.set_radius": ["radius"],
        "SidebarSurface.set_surface": ["background", "fill", "outline", "shadow"],
        "HeaderCard.set_theme": ["roles"],
    },
    "workspaces": {
        "WorkspaceRegistry.__init__": ["workspaces"],
        "WorkspaceRegistry.register": ["workspace"],
        "WorkspaceRegistry.ordered": [],
        "WorkspaceRegistry.neighbour": ["workspace_id", "step"],
        "WorkspaceHost.__init__": ["master", "registry", "roles", "on_change", "on_error", "font",
                                   "sidebar_state", "on_sidebar_state", "on_settings", "labels",
                                   "compact_below", "hide_below", "sidebar_width", "compact_width",
                                   "toggle_in_actionbar", "sidebar_radius", "sidebar_minimum_pad_y",
                                   "sidebar_end_gap", "navigation_factory", "show_actionbar", "show_status", "settings_button_factory"],
        "WorkspaceHost.set_sidebar_radius": ["radius"],
        "WorkspaceHost.set_labels": ["labels"],
        "WorkspaceHost.make_sidebar_toggle": ["master"],
        "WorkspaceHost.toggle_sidebar": [],
        "WorkspaceHost.set_sidebar_state": ["state", "persist"],
        "WorkspaceHost.set_available_width": ["width"],
        "WorkspaceHost.set_sidebar_suppressed": ["suppressed"],
        "WorkspaceHost.sidebar_applies": [],
        "next_sidebar_state": ["state"],
        "sidebar_toggle_action": ["state"],
        "effective_sidebar_state": ["user_state", "width", "compact_below", "hide_below"],
        "migrate_sidebar_state": ["visible", "narrow", "stored"],
        "wheel_units": ["num", "delta", "windowing", "tk_major"],
        "touchpad_vertical": ["delta"],
        "WheelAccumulator.take": ["units"],
        "ScrollRouter.__init__": ["toplevel"],
        "ScrollRouter.for_widget": ["cls", "widget"],
        "ScrollRouter.register": ["area", "scroll", "target"],
        "ScrollRouter.unregister": ["area"],
        "ScrollRouter.route": ["widget", "units"],
        "ScrollRouter.close": [],
        "WorkspaceHost.show": ["workspace_id"],
        "WorkspaceHost.next": ["step"],
        "WorkspaceHost.set_status": ["text"],
        "WorkspaceHost.set_theme": ["roles"],
        "WorkspaceHost.bind_shortcuts": ["widget", "platform"],
        "WorkspaceHost.close": [],
    },
    "licensing": {
        "canonical_payload": ["payload"],
        "parse_document": ["raw"],
        "verify_document": ["doc", "verifier", "product_id", "now", "last_seen", "clock_skew", "allow_development"],
        "feature_ids": ["values"],
        "License.payload": [],
        "License.covers_product": ["product_id"],
        "RejectingVerifier.verify": ["payload", "signature"],
        "Entitlements.is_premium": ["feature_id"],
        "Entitlements.is_entitled": ["feature_id"],
        "Entitlements.require": ["feature_id"],
        "Entitlements.subscribe": ["callback"],
        "Entitlements.apply": ["verdict"],
        "Entitlements.load": ["raw", "verifier", "now", "last_seen", "clock_skew"],
        "Entitlements.clear": [],
    },
    "software_catalog": {
        "text": ["value", "language"],
        "validate_url": ["url"],
        "open_link": ["url", "opener"],
        "parse": ["data", "source"],
        "load": ["path"],
        "load_ecosystem": [],
        "system_info": ["root"],
        "Product.known": ["name"],
        "Product.link": ["key"],
        "Catalog.others": ["product_id"],
        "Catalog.get": ["product_id"],
    },
    "symbols": {
        "Symbol.matches": ["query"],
        "SymbolRegistry.__init__": ["providers"],
        "SymbolRegistry.register_provider": ["name", "provider"],
        "SymbolRegistry.search": ["query", "category"],
        "SymbolState.__init__": ["favorites", "recent", "limit"],
        "SymbolState.toggle_favorite": ["symbol_id"],
        "SymbolState.used": ["symbol_id"],
        "inspect_svg": ["data"],
        "inspect_png": ["data"],
    },
    "symbol_picker": {
        "SymbolPicker.__init__": ["master", "registry", "roles", "render", "state", "title", "texts", "size", "columns",
                                  "cache", "extra_actions"],
        "SymbolPicker.run": [],
        "SymbolPicker.choose": ["symbol_id"],
        "SymbolPicker.close": [],
    },
    "resources": {
        "cache_key": [],
        "BoundedCache.__init__": ["name", "max_entries", "max_cost", "cost", "on_evict"],
        "BoundedCache.get": ["key", "default"],
        "BoundedCache.put": ["key", "value"],
        "BoundedCache.get_or_create": ["key", "factory"],
        "BoundedCache.invalidate": ["predicate"],
        "BoundedCache.stats": [],
    },
    "background": {
        "TaskQueue.__init__": ["owner", "workers", "max_pending", "poll_ms"],
        "TaskQueue.submit": ["fn", "on_done", "on_error", "priority", "key"],
        "TaskQueue.cancel": ["job"],
        "TaskQueue.cancel_key": ["key"],
        "TaskQueue.close": ["wait", "timeout"],
        "TaskQueue.stats": [],
    },
    "spellcheck": {
        "SpellChecker.languages": [],
        "SpellChecker.check": ["word", "language"],
        "SpellChecker.suggest": ["word", "language", "limit"],
        "WordListChecker.__init__": ["words_by_language"],
        "LayeredChecker.__init__": ["engine", "personal", "on_add"],
        "LayeredChecker.ignore": ["word"],
        "LayeredChecker.add": ["word"],
        "words": ["text"],
        "misspelled": ["checker", "text", "language", "ranges"],
        "probe_backends": [],
    },
    "desktop_adapter": {
        "is_macos": [],
        "is_windows": [],
        "is_linux": [],
        "platform_name": [],
        "primary_modifier": ["macos_override", "modifier_labels"],
        "format_accelerator": ["macos_override", "modifier_labels"],
        "format_redo_accelerator": ["windows_override", "macos_override", "modifier_labels"],
        "build_menu_tree": ["parent", "entries", "menus_out", "tearoff", "attr_target", "action_resolver"],
        "DesktopMenuBar.create_menubar_frame": ["parent", "bg_color"],
        "DesktopMenuBar.post_popup_menu": ["button", "menu", "previous_focus", "restore_cb"],
        "launch_path": ["path", "windows_override", "macos_override"],
        "copy_to_clipboard": ["widget", "text"],
        "read_from_clipboard": ["widget"],
    },
}
KENNZEICHEN = "Shell-Paket"
VERBOTENE_NAMEN = {"__import__", "importlib", "ListApp"}
VERBOTENE_ANFAENGE = ("glide_", "APP_", "ERROR_LOG", "THEMES", "theme")


def baum(modul):
    quelle = SHELL / f"{modul}.py"
    return ast.parse(quelle.read_text(encoding="utf-8"), filename=str(quelle))


def importe(tree):
    namen = set()
    for knoten in ast.walk(tree):
        if isinstance(knoten, ast.Import):
            namen.update(alias.name.split(".")[0] for alias in knoten.names)
        elif isinstance(knoten, ast.ImportFrom):
            namen.add("." * knoten.level + (knoten.module or "").split(".")[0])
    return namen


def bezeichner(tree):
    """Alle Bezeichner im Code; Docstrings und Kommentare zählen nicht."""
    gefunden = set()
    for knoten in ast.walk(tree):
        if isinstance(knoten, ast.Name):
            gefunden.add(knoten.id)
        elif isinstance(knoten, ast.Attribute):
            gefunden.add(knoten.attr)
    return gefunden


def parameter(funktion):
    args = funktion.args
    return [a.arg for a in args.posonlyargs + args.args + args.kwonlyargs if a.arg != "self"]


class Modulliste(unittest.TestCase):
    def test_jedes_gelistete_modul_existiert(self):
        for modul in SHELL_MODULE:
            self.assertTrue((SHELL / f"{modul}.py").is_file(), modul)
            self.assertFalse((SRC / f"{modul}.py").exists(), f"{modul}: flache Kopie neben dem Paket")

    def test_gekennzeichnete_module_stehen_in_der_liste(self):
        gekennzeichnet = set()
        for quelle in sorted(SRC.glob("*.py")) + sorted(SHELL.glob("*.py")):
            kopf = ast.get_docstring(ast.parse(quelle.read_text(encoding="utf-8"))) or ""
            if kopf and KENNZEICHEN in kopf.splitlines()[0]:
                gekennzeichnet.add(quelle.stem)
        self.assertEqual(gekennzeichnet, set(SHELL_MODULE))


class Importregel(unittest.TestCase):
    def test_nur_standardbibliothek_tkinter_und_shell(self):
        for modul in SHELL_MODULE:
            for name in importe(baum(modul)):
                with self.subTest(modul=modul, importiert=name):
                    self.assertFalse(name.startswith("."), "Shell-Module importieren einander absolut über glide_shell")
                    self.assertTrue(name in sys.stdlib_module_names or name in SHELL_MODULE or name == PAKET, name)

    def test_keine_glide_bezeichner_und_kein_dynamischer_import(self):
        for modul in SHELL_MODULE:
            for name in bezeichner(baum(modul)):
                with self.subTest(modul=modul, name=name):
                    self.assertNotIn(name, VERBOTENE_NAMEN)
                    self.assertFalse(name.startswith(VERBOTENE_ANFAENGE))

    def test_kein_glide_modul_wird_ueber_umwege_geladen(self):
        """Auch Zeichenketten wie `import_module("…")` sind in der Shell nicht vorgesehen."""
        for modul in SHELL_MODULE:
            for knoten in ast.walk(baum(modul)):
                if isinstance(knoten, ast.Call):
                    with self.subTest(modul=modul):
                        self.assertNotIn(ast.unparse(knoten.func), {"exec", "eval", "import_module"})


DEUTSCH = re.compile(r"[äöüÄÖÜß]|\b(der|die|das|und|nicht|kein|keine|fehlt|Fehler|ungültig)\b")


class Entwicklermeldungen(unittest.TestCase):
    """D96: Laufzeittexte der Shell für Entwickler sind Englisch.

    Geprüft werden alle Zeichenketten im Code außer Docstrings; Kommentare
    und Docstrings bleiben in der Projektsprache. Sichtbare Texte liefert
    der Host als Argument.
    """

    def test_keine_deutschen_zeichenketten_ausser_docstrings(self):
        for modul in SHELL_MODULE:
            tree = baum(modul)
            docs = {id(k.body[0].value) for k in ast.walk(tree)
                    if isinstance(k, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                    and k.body and isinstance(k.body[0], ast.Expr) and isinstance(k.body[0].value, ast.Constant)}
            for knoten in ast.walk(tree):
                if isinstance(knoten, ast.Constant) and isinstance(knoten.value, str) and id(knoten) not in docs:
                    with self.subTest(modul=modul, zeile=knoten.lineno):
                        self.assertIsNone(DEUTSCH.search(knoten.value), knoten.value[:80])

    def test_gegenprobe_erkennt_deutsche_meldung(self):
        probe = ast.parse('def f():\n    """Doku auf Deutsch."""\n    raise ValueError("Rolle fehlt")\n')
        texte = [k.value for k in ast.walk(probe) if isinstance(k, ast.Constant) and isinstance(k.value, str)]
        self.assertTrue(any(DEUTSCH.search(t) for t in texte[1:]))


class Schnittstelle(unittest.TestCase):
    def test_oeffentliche_namen_und_parameter(self):
        for modul, erwartet in SHELL_MODULE.items():
            vorhanden = {}
            for knoten in baum(modul).body:
                if isinstance(knoten, ast.FunctionDef):
                    vorhanden[knoten.name] = parameter(knoten)
                elif isinstance(knoten, ast.ClassDef):
                    for teil in knoten.body:
                        if isinstance(teil, ast.FunctionDef):
                            vorhanden[f"{knoten.name}.{teil.name}"] = parameter(teil)
            for name, args in erwartet.items():
                with self.subTest(modul=modul, name=name):
                    self.assertIn(name, vorhanden)
                    self.assertEqual(vorhanden[name], args)

    def test_neue_flaechenparameter_bleiben_optionale_schluesselwortargumente(self):
        # Die bisherige Aufrufkonvention bleibt unveraendert. Neue Optionen
        # duerfen keine erforderlichen oder positionalen Argumente werden.
        vertrag = (
            ("controls", "ShellButton", ["self", "master", "text", "command", "roles", "variant", "size", "icon", "font", "width"],
             ["secondary", "medium", False, None, None], {"text_anchor": "center", "text_inset": 10}),
            ("controls", "HeaderCard", ["self", "master", "roles", "radius", "padding_x", "padding_y"],
             [], {"border_width": 1}),
            ("workspaces", "WorkspaceHost", ["self", "master", "registry", "roles", "on_change", "on_error", "font"],
             [None, None, None], {"sidebar_state": "expanded", "on_sidebar_state": None,
                                  "on_settings": None, "labels": None, "compact_below": 0, "hide_below": 0,
                                  "sidebar_width": 200, "compact_width": 56, "toggle_in_actionbar": True,
                                  "sidebar_radius": 12, "sidebar_minimum_pad_y": 2,
                                  "sidebar_end_gap": 0, "navigation_factory": None, "show_actionbar": True,
                                  "show_status": True, "settings_button_factory": None}),
        )
        for modul, name, positional, defaults, keywords in vertrag:
            with self.subTest(modul=modul, name=name):
                klasse = next(k for k in baum(modul).body if isinstance(k, ast.ClassDef) and k.name == name)
                args = next(k.args for k in klasse.body if isinstance(k, ast.FunctionDef) and k.name == "__init__")
                self.assertEqual(args.posonlyargs, [])
                self.assertIsNone(args.vararg)
                self.assertIsNone(args.kwarg)
                self.assertEqual([arg.arg for arg in args.args], positional)
                self.assertEqual([ast.literal_eval(v) for v in args.defaults], defaults)
                self.assertEqual([arg.arg for arg in args.kwonlyargs], list(keywords))
                self.assertEqual([ast.literal_eval(v) for v in args.kw_defaults], list(keywords.values()))

    def test_zeitgeberbereich_nennt_sein_attribut(self):
        werte = {}
        for knoten in baum("window_lifetime").body:
            if isinstance(knoten, ast.Assign) and isinstance(knoten.value, ast.Constant):
                for ziel in knoten.targets:
                    werte[ziel.id] = knoten.value.value
        self.assertEqual(werte.get("SCOPE_ATTRIBUTE"), "_glide_after_scope")


# Sperrklinke der Restkopplung (D94, 20.11.2026): Diese Zahlen dürfen nur
# sinken. Wer einen Dialog auf `create_dialog` oder einen Zeitgeber auf einen
# `AfterScope` umstellt, senkt die Grenze im selben Commit; neue direkte
# Fenster oder Zeitgeber ohne Bereich lässt der Test nicht zu. Im Bereich ist
# ein Zeitgeber über `after_scope()` oder `scope_for(...)` oder direkt in
# `_register_after(...)` bzw. `.adopt(...)` (R2, V1.61).
RESTKOPPLUNG = {
    # Einzig der Tooltip (`overrideredirect`) ist kein Dialog und bleibt direkt (R4, V1.62).
    "direkte tk.Toplevel": 1,
    "Zeitgeber ohne AfterScope": 0,
}


def restkopplung(pfad):
    zahlen = dict.fromkeys(RESTKOPPLUNG, 0)
    baum = ast.parse(pfad.read_text(encoding="utf-8"), filename=str(pfad))
    umhuellt = set()
    for knoten in ast.walk(baum):
        if (isinstance(knoten, ast.Call) and isinstance(knoten.func, ast.Attribute)
                and knoten.func.attr in ("_register_after", "adopt")):
            umhuellt.update(id(arg) for arg in knoten.args)
    for knoten in ast.walk(baum):
        if not (isinstance(knoten, ast.Call) and isinstance(knoten.func, ast.Attribute)):
            continue
        ziel = ast.unparse(knoten.func.value)
        if knoten.func.attr == "Toplevel" and ziel == "tk":
            zahlen["direkte tk.Toplevel"] += 1
        elif (knoten.func.attr in ("after", "after_idle") and id(knoten) not in umhuellt
              and "after_scope" not in ziel and "scope_for(" not in ziel):
            zahlen["Zeitgeber ohne AfterScope"] += 1
    return zahlen


class Sperrklinke(unittest.TestCase):
    def test_restkopplung_steigt_nicht_und_grenze_ist_aktuell(self):
        gezaehlt = restkopplung(SRC / "app.pyw")
        for name, grenze in RESTKOPPLUNG.items():
            self.assertLessEqual(gezaehlt[name], grenze,
                                 f"{name}: {gezaehlt[name]} statt höchstens {grenze} – Shell-Weg benutzen")
            self.assertEqual(gezaehlt[name], grenze,
                             f"{name}: nur noch {gezaehlt[name]} – Grenze in RESTKOPPLUNG senken")


class Paketbau(unittest.TestCase):
    """Das eigenständige Paket muss `glide_shell` als Paket mitnehmen (D95).

    `glide_app.py` wird im Bundle als Datei geladen; PyInstaller sieht seine
    Importe nicht. Fehlte das Paket in `hiddenimports`, scheiterte der native
    Start mit `No module named 'glide_shell'` (macOS-Lauf 44812703263).
    """

    def test_stage_modules_enthaelt_das_shell_paket(self):
        import importlib.util
        pfad = SRC.parents[1] / "packaging" / "paket" / "package_spec.py"
        sys.path.insert(0, str(pfad.parent))
        try:
            spec = importlib.util.spec_from_file_location("glide_package_spec_pruefling", pfad)
            modul = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modul)
        finally:
            sys.path.remove(str(pfad.parent))
        gefunden = modul.stage_modules(SRC, "start_glide.py")
        erwartet = {PAKET} | {f"{PAKET}.{name}" for name in SHELL_MODULE}
        self.assertLessEqual(erwartet, set(gefunden), sorted(erwartet - set(gefunden)))
        self.assertIn("i18n", gefunden)
        self.assertFalse({n for n in gefunden if n.startswith(("vendor", "resources", "licenses"))})
        for name in erwartet:
            self.assertTrue(gefunden[name].is_file(), name)

    def test_paketmanifest_kopiert_das_shell_paket(self):
        """Ohne diesen Eintrag kopierte der Paketbau `glide_shell/` nicht in den Bauordner."""
        import importlib.util
        pfad = SRC.parents[1] / "packaging" / "paket" / "package_sources.py"
        spec = importlib.util.spec_from_file_location("glide_package_sources_pruefling", pfad)
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
        erwartet = {f"{PAKET}/__init__.py"} | {f"{PAKET}/{name}.py" for name in SHELL_MODULE}
        for ziel in modul.TARGETS:
            with self.subTest(ziel=ziel):
                dateien = modul.manifest(SRC, ziel)
                self.assertLessEqual(erwartet, set(dateien), sorted(erwartet - set(dateien)))
                erlaubte_ressourcen = {
                    f"{PAKET}/ECOSYSTEM_CATALOG.json",
                    f"{PAKET}/SETTINGS_TEXTS.json",
                    f"{PAKET}/brand_assets/glide.svg",
                    f"{PAKET}/brand_assets/glide.png",
                    f"{PAKET}/brand_assets/steps.svg",
                    f"{PAKET}/brand_assets/steps.png",
                    f"{PAKET}/brand_assets/chess-and-chains.svg",
                    f"{PAKET}/brand_assets/chess-and-chains.png",
                }
                nicht_py = {n for n in dateien if n.startswith(PAKET + "/") and not n.endswith(".py")}
                self.assertEqual(nicht_py, erlaubte_ressourcen)

    def test_paketspezifikation_nimmt_alle_laufzeitdateien_mit(self):
        """HQA-016: Kopierte Texte, Katalog und Logos müssen auch im fertigen Paket ankommen."""
        import shutil
        import tempfile
        from pathlib import Path, PurePosixPath
        ordner = SRC.parents[1] / "packaging" / "paket"
        sys.path.insert(0, str(ordner))
        try:
            import package_sources
            import package_spec
        finally:
            sys.path.remove(str(ordner))
        produkt = dict(APP_NAME="Glide", APP_VERSION="1.0.0", APP_BUNDLE_ID="de.shaye.glide")
        for ziel in package_sources.TARGETS:
            with self.subTest(ziel=ziel), tempfile.TemporaryDirectory() as temp:
                stage = Path(temp)
                erwartet = set()
                for name in package_sources.manifest(SRC, ziel):
                    if name.startswith(("vendor/", "resources/")):
                        continue
                    (stage / name).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(SRC / name, stage / name)
                    if not name.endswith((".py", ".pyw")):
                        erwartet.add(name)
                self.assertIn(f"{PAKET}/SETTINGS_TEXTS.json", erwartet)
                daten = package_spec.package_data(stage)
                self.assertEqual({str(PurePosixPath(zielordner, Path(quelle).name)) for quelle, zielordner in daten},
                                 erwartet)
                text = package_spec.specification(stage, ziel, produkt, "icon")
                for quelle, zielordner in daten:
                    self.assertIn(repr((quelle, zielordner)), text)

    def test_paket_nimmt_den_ki_skill_vollstaendig_mit(self):
        """HQA-020: „KI-Skill exportieren“ fand im fertigen Paket keinen Skill-Ordner."""
        from pathlib import Path
        wurzel = SRC.parents[1]
        ordner = wurzel / "packaging" / "paket"
        sys.path.insert(0, str(ordner))
        try:
            import package_sources
            import package_spec
        finally:
            sys.path.remove(str(ordner))
        skill = wurzel / "skills" / "glide-to-do"
        erwartet = {"skills/glide-to-do/" + p.relative_to(skill).as_posix() for p in skill.rglob("*")
                    if p.is_file() and p.suffix != ".pyc" and p.name != ".DS_Store"}
        self.assertEqual(set(package_sources.skill_manifest(wurzel)), erwartet)
        self.assertIn("skills/glide-to-do/scripts/glide_datei.py", erwartet)
        produkt = dict(APP_NAME="Glide", APP_VERSION="1.0.0", APP_BUNDLE_ID="de.shaye.glide")
        for ziel in package_sources.TARGETS:
            with self.subTest(ziel=ziel):
                text = package_spec.specification(Path("stufe"), ziel, produkt, "icon")
                self.assertIn(repr((str(Path("stufe") / "skills"), "skills")), text)


if __name__ == "__main__":
    unittest.main()
