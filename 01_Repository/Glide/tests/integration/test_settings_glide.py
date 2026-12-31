# SPDX-License-Identifier: MPL-2.0
"""T402: Glide's regular settings entry, with an isolated Tk application."""
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[2] / "src/glide"
sys.path.insert(0, str(SRC))


class ProductSettingsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = cls.enterClassContext(tempfile.TemporaryDirectory(prefix="G63"))
        cls.enterClassContext(patch.dict(os.environ, {"GLIDE_DATA_DIR": data, "GLIDE_TEST_MODE": "1"}))
        loader = importlib.machinery.SourceFileLoader("glide_g63_test", str(SRC / "app.pyw"))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        cls.module = importlib.util.module_from_spec(spec)
        sys.modules[loader.name] = cls.module
        loader.exec_module(cls.module)

    def setUp(self):
        try:
            self.root = self.module.tk.Tk()
        except self.module.tk.TclError as exc:
            if os.environ.get("GLIDE_REQUIRE_TK") == "1":
                raise
            self.skipTest(str(exc))
        self.root.geometry("1020x740+20+20")
        self.addCleanup(self.root.destroy)
        self.app = self.module.ListApp(self.root)
        self.addCleanup(self.app.release_data_lock)
        self.addCleanup(self.app.cancel_pending_callbacks)
        self.errors = []
        self.root.report_callback_exception = lambda *_err: self.errors.append(_err[1])
        self.app.show_info = lambda *_args, **_kwargs: None
        self.root.update()

    def open(self, inspect):
        def inspect_and_close(dialog):
            try:
                inspect(dialog)
            finally:
                if dialog.winfo_exists():
                    dialog.destroy()
        with patch.object(self.app, "run_modal", inspect_and_close):
            self.app.show_settings_dialog()
        self.assertIsNone(self.app._settings_dialog)
        self.assertEqual(self.errors, [])

    def test_invalid_input_survives_navigation_and_focus_precedes_write(self):
        def inspect(dialog):
            dialog.focus_force()
            dialog.update()
            view = dialog.settings_view
            view.select("app")
            fields = view.controls["daily_capacity_by_weekday"]
            day = next(w for w in self.app.iter_descendants(fields) if w.winfo_name() == "weekday_capacity_2")
            day.variable.set("not minutes")
            view.select("general")
            view.controls["profile_name"].variable.set("Synthetic")
            view.select("app")
            target = view.controls["daily_capacity_by_weekday"].settings_focus_target()
            self.assertEqual(target.get(), "not minutes")
            view.select("appearance")
            with patch.object(self.app, "save_settings") as save:
                self.assertFalse(view.save()[0])
                save.assert_not_called()
            self.assertEqual(view.active, "app")
            dialog.update()
            self.assertIs(dialog.focus_get(), view.controls["daily_capacity_by_weekday"].settings_focus_target())
            view.restore_defaults()
            self.assertFalse(view.draft.errors)
            self.assertEqual(view.draft.value("profile_name"), "Synthetic")

        previous = self.app.settings["profile_name"]
        self.open(inspect)
        self.assertEqual(self.app.settings["profile_name"], previous)

    def test_standard_geometry_and_menu_surface(self):
        app = self.app
        from glide_shell.controls import FIELD_TEXT_INSET, single_line_height

        def menu_check():
            if self.module.IS_WINDOWS:
                self.assertEqual(app.custom_menubar.cget("bg"), app.title_row.cget("bg"))
                self.assertTrue(all(b.bg_key == "card" for b in app.custom_menu_buttons))
                self.assertTrue(all(b.cget("bg") == app.title_row.cget("bg") for b in app.custom_menu_buttons))

        def inspect(dialog):
            view = dialog.settings_view
            for geometry in ("640x510", "1000x740"):
                dialog.geometry(geometry)
                view.select("general")
                dialog.update()
                self.assertEqual(view.nav.winfo_rootx(), view.header_card.winfo_rootx())
                self.assertEqual(
                    view.category_card.winfo_rootx() + view.category_card.winfo_width(),
                    view.header_card.winfo_rootx() + view.header_card.winfo_width(),
                )
                self.assertEqual(
                    view.actions_card.winfo_rootx() + view.actions_card.winfo_width(),
                    view.header_card.winfo_rootx() + view.header_card.winfo_width(),
                )
                expected = view.search_entry.field_frame.winfo_height()
                found_entries = found_choices = 0
                for widget in app.iter_descendants(view.content):
                    if hasattr(widget, "field_frame"):
                        frame = widget.field_frame
                        self.assertEqual(frame.winfo_height(), expected)
                        self.assertGreaterEqual(widget.winfo_rootx() - frame.winfo_rootx(), FIELD_TEXT_INSET)
                        found_entries += 1
                    elif isinstance(widget, self.module.AppOptionMenu):
                        self.assertEqual(widget.master.master.winfo_height(), expected)
                        found_choices += 1
                self.assertGreater(found_entries, 0)
                self.assertGreater(found_choices, 0)
                self.assertEqual(expected, single_line_height(view.search_entry, view.search_entry.cget("font")))
                print("HOST_STANDARD_GEOMETRY", geometry, expected, found_entries, found_choices, flush=True)
                view.select("data")
                dialog.update()
                from glide_shell.workspaces import ScrollRouter
                router = ScrollRouter.for_widget(view)
                canvas = view.canvas
                bounds = canvas.bbox(view._content_window)
                viewport = canvas.winfo_height()
                canvas.yview_moveto(0)
                dialog.update()
                router.route(view.content, 6)
                dialog.update()
                if bounds[3] <= viewport:
                    self.assertEqual(canvas.yview(), (0.0, 1.0), "Daten und Speicher: no overflow")
                    self.assertEqual(canvas.canvasy(0), 0.0)
                else:
                    self.assertLess(canvas.yview()[1] - canvas.yview()[0], 1.0)
                    self.assertGreater(canvas.yview()[0], 0.0, "real data overflow remains scrollable")
                print("HOST_DATA_SCROLL", geometry, bounds[3], viewport, canvas.yview(), flush=True)

        original = app.design_name()
        for design in ("light", "dark"):
            app.set_design(design)
            self.root.update()
            menu_check()
            self.open(inspect)
        app.set_design(original)

    def test_geometry_and_confirmed_action_in_the_glide_window(self):
        from settings_inventory import HOST_ACTIONS
        app = self.app
        observed = []

        def configure_home(*, on_confirm):
            observed.append("show_home_tiles_dialog")
            app.settings["show_home_stats"] = False
            on_confirm()

        def inspect(dialog):
            view = dialog.settings_view
            self.assertEqual(tuple(view.nav_items), ("general", "appearance", "interaction", "app", "data", "about", "ecosystem"))
            for width in (640, 1000):
                dialog.geometry(f"{width}x510")
                for category in view.nav_items:
                    view.select(category)
                    dialog.update()
                    self.assertGreater(view.canvas.winfo_width(), 0)
                    for button in (view.save_button, view.close_button, view.defaults_button):
                        self.assertTrue(button.winfo_ismapped())
                        self.assertLessEqual(button.winfo_rootx() + button.winfo_width(),
                                             dialog.winfo_rootx() + dialog.winfo_width())
            view.select("general")
            view.controls["profile_name"].variable.set("Synthetic")
            view.select("app")
            for name, (group, category, label, _) in HOST_ACTIONS.items():
                view.select(category)
                text = self.module.RoundedButton.action_text(self.module.glide_i18n.t(label))
                buttons = {widget.text: widget for widget in app.iter_descendants(view.content)
                           if hasattr(widget, "command") and hasattr(widget, "text")}
                self.assertIn(text, buttons, (name, buttons.keys()))
                buttons[text].command()
            view.select("app")
            self.assertFalse(view.controls["show_home_stats"].variable.get())
            self.assertEqual(view.draft.value("profile_name"), "Synthetic")
            self.assertEqual(set(observed), set(HOST_ACTIONS))
        actions = {name: (lambda key=name: observed.append(key)) for name in HOST_ACTIONS}
        actions["show_home_tiles_dialog"] = configure_home
        with patch.multiple(app, **actions):
            self.open(inspect)
        self.assertFalse(app.settings["show_home_stats"])
        self.assertNotEqual(app.settings["profile_name"], "Synthetic")

    # --- G6.4: Produktidentität im gemeinsamen Einstellungsrahmen -------------------------------
    def labels_of(self, widget):
        return [str(w.cget("text")) for w in self.app.iter_descendants(widget) if isinstance(w, self.module.tk.Label)]

    def open_page(self, opener, inspect):
        """Öffnet über den Bedienweg `opener`; verbietet Netz und jede zweite Fensterfläche."""
        import socket
        seen = []

        def inspect_and_close(dialog):
            seen.append(dialog)
            toplevels = [w for w in self.root.winfo_children() if isinstance(w, self.module.tk.Toplevel)]
            self.assertEqual(toplevels, [dialog], "genau ein Fenster: der gemeinsame Einstellungsrahmen")
            try:
                inspect(dialog)
            finally:
                if dialog.winfo_exists():
                    dialog.destroy()

        def kein_netz(*_args, **_kwargs):
            raise AssertionError("Netzzugriff beim Öffnen der Produktseiten")

        with patch.object(self.app, "run_modal", inspect_and_close), \
                patch.object(socket, "socket", kein_netz), patch.object(socket, "create_connection", kein_netz):
            result = opener()
        self.assertEqual(len(seen), 1)
        self.assertEqual(self.errors, [])
        return result

    def test_about_dialog_is_the_about_category_with_the_running_version(self):
        from glide_bento.marketing import ProductAboutView
        from glide_bento.settings_view import INFO_CATEGORIES
        import settings_inventory
        self.assertEqual(settings_inventory.INFO_CATEGORIES, INFO_CATEGORIES)
        module, app = self.module, self.app
        links = []
        app.open_catalog_link = links.append
        catalog_glide = app.software_catalog().get("glide").version

        def inspect(dialog):
            view = dialog.settings_view
            self.assertEqual(view.active, "about")
            self.assertEqual(view.nav_items["about"].cget("text").strip(), "Über diese App")
            about = [w for w in app.iter_descendants(view.content) if isinstance(w, ProductAboutView)]
            self.assertEqual(len(about), 1, "genau eine produktive Darstellung")
            about = about[0]
            self.assertIsNone(about.family_view, "die Familie steht unter „Weitere Projekte“")
            self.assertEqual(about.hero_name_label.cget("text"), module.APP_NAME)
            hero = about.hero_version_label.cget("text")
            self.assertIn(f"Version {module.APP_VERSION}", hero)
            if catalog_glide != module.APP_VERSION:
                self.assertNotIn(catalog_glide, hero + "\n".join(self.labels_of(view.content)),
                                 "der Katalogstand erscheint nicht als laufende Version")
            texts = "\n".join(self.labels_of(view.content))
            for expected in ("Warum mir Glide wichtig ist", "Mit Herz programmiert (KI-verstärkt) und gestaltet (ohne KI).",
                             module.glide_i18n.t("brand.description", "Gedanken ordnen. Arbeit bewegen.")):
                self.assertIn(expected, texts)
            self.assertIn(module.glide_brand.LICENSE_ID, texts + "\n".join(str(r) for r in about.technical_rows))
            self.assertEqual(texts.count("♥"), 1, "ein einziges Herz in den Urheberhinweisen")
            link_texts = [getattr(w, "text", "") for w in app.iter_descendants(view.content)]
            for label in ("GitHub", "Webseite", "Instagram"):
                self.assertIn(label, link_texts)
            rows = {row["component"]: row["value"] for row in about.technical_rows}
            self.assertEqual(rows[module.APP_NAME], module.APP_VERSION)
            self.assertEqual(rows["Aufgabenformat"], str(app.DATA_SCHEMA_VERSION))
            self.assertEqual(rows["Datenordner"], str(module.BASE_DIR))
            import glide_bento, glide_shell
            self.assertEqual(rows["Glide Shell"], glide_shell.SHELL_VERSION)
            self.assertEqual(rows["Glide Bento"], glide_bento.BENTO_VERSION)
            self.assertIn("Python", rows)
            self.assertIn("Tk", rows)
            self.assertEqual(links, [], "kein Link ohne Klick")
            # Neuerungen bleiben erreichbar und zeigen den bisherigen Text.
            button = about.master.release_notes_button
            shown = []
            with patch.object(app, "themed_message_dialog", lambda title, text, **kw: shown.append((title, text))):
                button.command()
            self.assertEqual(shown, [("Neuerungen", module.glide_release.history_text(module.APP_VERSION))])
            # Der Rahmen bleibt auch bei Mindestgröße bedienbar.
            dialog.geometry("640x510")
            dialog.update()
            self.assertTrue(view.save_button.winfo_ismapped() and view.close_button.winfo_ismapped())

        result = self.open_page(app.show_about_dialog, inspect)
        self.assertEqual(result, "break")

    def test_more_projects_is_the_portfolio_with_offline_notice_and_click_only_links(self):
        from glide_bento.marketing import PortfolioView
        module, app = self.module, self.app
        links = []
        app.open_catalog_link = links.append
        catalog = app.software_catalog()

        def inspect(dialog):
            view = dialog.settings_view
            self.assertEqual(view.active, "ecosystem")
            self.assertEqual(view.nav_items["ecosystem"].cget("text").strip(), "Weitere Projekte")
            portfolios = [w for w in app.iter_descendants(view.content) if isinstance(w, PortfolioView)]
            self.assertEqual(len(portfolios), 1)
            cards = portfolios[0].cards
            self.assertEqual(list(cards), ["glide", "steps", "chess-and-chains"])
            self.assertTrue(all(card.has_logo for card in cards.values()))
            self.assertTrue(cards["glide"].current and not cards["steps"].current)
            self.assertEqual(cards["glide"].current_badge.cget("text"), "Diese Anwendung")
            self.assertIn(f"Version {module.APP_VERSION}", cards["glide"].meta_label.cget("text"))
            for product_id in ("steps", "chess-and-chains"):
                self.assertIn(f"Version {catalog.get(product_id).version}", cards[product_id].meta_label.cget("text"),
                              "fremde Produkte behalten ihren belegten Katalogstand")
                self.assertGreaterEqual(len(cards[product_id].description_label.cget("text")), 60)
            self.assertIn("vollständig offline", "\n".join(self.labels_of(view.content)))
            self.assertEqual(links, [])
            cards["steps"].actions.buttons[0].command()
            self.assertEqual(len(links), 1)
            self.assertTrue(links[0].startswith("https://github.com/n05a-design/steps"))
            self.assertEqual(catalog.get("glide").version, module.glide_software_catalog.load_ecosystem().get("glide").version,
                             "die gemeinsame Katalogansicht bleibt unverändert")

        self.open_page(app.show_more_programs, inspect)

    def test_menu_paths_lead_into_the_categories_and_keep_their_structure(self):
        app = self.app
        opened = []
        with patch.object(app, "show_settings_dialog", lambda page=None: opened.append(page)):
            self.assertEqual(app.show_about_dialog(), "break")
            self.assertEqual(app.show_more_programs(), "break")
            app.show_more_programs(event=object())
        self.assertEqual(opened, ["about", "ecosystem", "ecosystem"])
        help_menu = dict((title, entries) for title, entries in app.menubar_structure())[
            self.module.glide_i18n.t("menu.help", "Hilfe")]
        commands = {entry[1] for entry in help_menu if entry}
        self.assertIn(app.show_about_dialog, commands)
        self.assertIn(app.show_more_programs, commands)
        for entry in help_menu:
            if entry is not None:
                self.assertIsInstance(entry[0], str)
                self.assertTrue(callable(entry[1]))
        self.assertIn("show_about_dialog", [n for n in dir(app) if n.startswith("show_about")])
        for removed in ("about_actions", "about_text", "about_system_text"):
            self.assertFalse(hasattr(app, removed), f"{removed}: keine zweite Darstellung der Produktinformationen")

    def test_regular_settings_entry_is_unchanged_and_reopening_selects_the_requested_category(self):
        app = self.app
        order = []

        def inspect(dialog):
            view = dialog.settings_view
            order.append(view.active)

        self.open(inspect)
        self.assertEqual(order, ["general"], "der reguläre Einstieg beginnt wie bisher bei „Allgemein“")
        second = []

        def inspect_about(dialog):
            second.append(dialog.settings_view.active)

        with patch.object(app, "run_modal", lambda dialog, parent=None: (inspect_about(dialog), dialog.destroy())):
            app.show_about_dialog()
        self.assertEqual(second, ["about"])
        third = []
        with patch.object(app, "run_modal", lambda dialog, parent=None: (third.append(dialog.settings_view.active), dialog.destroy())):
            app.show_settings_dialog()
        self.assertEqual(third, ["general"], "nach „Über“ öffnet der reguläre Einstieg wieder „Allgemein“")

    def reopen(self, change=None):
        """Öffnet die Einstellungen über den echten modalen Weg; liefert die angezeigte Geometrie."""
        root, seen = self.root, {}

        def in_dialog():
            dialog = self.app._settings_dialog
            if dialog is None or getattr(dialog, "_glide_shown_at", None) is None:
                root.after(20, in_dialog)
                return
            seen.update(rect=(dialog.winfo_x(), dialog.winfo_y(), dialog.winfo_width(), dialog.winfo_height()),
                        dialog=dialog)
            if change:
                dialog.geometry(change)
                dialog.update()
            self.app._settings_controller.cancel()

        root.after(20, in_dialog)
        self.app.show_settings_dialog()
        root.update()
        return seen

    def move_main(self, x, y):
        """Verschiebt das Hauptfenster; liefert seine tatsächliche Lage (60 px Abstand zur Menüleiste von macOS)."""
        self.root.geometry(f"860x700+{x}+{y + 60}")
        self.root.update()
        return self.root.winfo_rootx(), self.root.winfo_rooty()

    def test_reopened_settings_follow_the_main_window(self):
        """HQA-023: Die wiederverwendeten Einstellungen stehen über dem Hauptfenster, nicht an der alten Stelle."""
        start = self.move_main(0, 0)
        first = self.reopen()
        end = self.move_main(260, 40)
        second = self.reopen()
        self.assertIs(second["dialog"], first["dialog"], "der Dialog wird wiederverwendet")
        moved = second["rect"][0] - first["rect"][0], second["rect"][1] - first["rect"][1]
        self.assertEqual(moved, (end[0] - start[0], end[1] - start[1]))
        self.assertNotEqual(moved, (0, 0))
        self.assertEqual(second["rect"][2:], first["rect"][2:])
        self.assertEqual(self.errors, [])

    def test_reopened_settings_keep_what_the_user_chose(self):
        start = self.move_main(0, 0)
        self.reopen(change="700x520+30+90")
        for _ in range(2):  # die Wahl übersteht auch ein Öffnen ohne Änderung
            self.assertEqual(self.reopen()["rect"], (30, 90, 700, 520))
        end = self.move_main(200, 20)
        self.assertEqual(self.reopen()["rect"], (30 + end[0] - start[0], 90 + end[1] - start[1], 700, 520),
                         "die eigene Lage wandert mit")

    def test_reopened_settings_remember_the_choice_not_the_screen_edge(self):
        """Schiebt nur der Bildschirmrand den Dialog zurück, gilt danach wieder die gewählte Lage und Größe."""
        import form_dialog
        area = form_dialog.usable_area(self.root)[0]
        self.move_main(0, 0)
        self.reopen(change="700x520+30+90")
        with patch.object(form_dialog, "usable_area", lambda _parent: ((0, 40, area[2], 520), 30)):
            self.move_main(0, 120)
            for _ in range(2):
                clamped = self.reopen()["rect"]
                self.assertLessEqual(clamped[1] + 30 + clamped[3], 560)
        self.move_main(0, 0)
        self.assertEqual(self.reopen()["rect"], (30, 90, 700, 520))

    def test_reopened_settings_prefer_the_latest_choice_after_the_screen_edge(self):
        """Eine neue Wahl ersetzt die Lage, die sich Glide am Bildschirmrand gemerkt hatte."""
        import form_dialog
        area = form_dialog.usable_area(self.root)[0]
        self.move_main(0, 0)
        self.reopen(change="700x520+30+90")
        with patch.object(form_dialog, "usable_area", lambda _parent: ((0, 40, area[2], 520), 30)):
            self.move_main(0, 120)
            self.reopen()
        start = self.move_main(0, 0)
        self.reopen(change="680x500+60+70")
        for _ in range(2):
            self.assertEqual(self.reopen()["rect"], (60, 70, 680, 500))
        end = self.move_main(200, 20)
        self.assertEqual(self.reopen()["rect"], (60 + end[0] - start[0], 70 + end[1] - start[1], 680, 500))

    def test_reopened_settings_prefer_the_latest_choice_without_the_screen_edge(self):
        """Dasselbe ohne Bildschirmrand: Hauptfenster verschoben, unverändert geöffnet, dann neu gewählt."""
        self.move_main(0, 0)
        self.reopen(change="700x520+30+90")
        start = self.move_main(100, 20)
        for _ in range(2):
            self.reopen()
        self.reopen(change="680x500+60+70")
        for _ in range(2):
            self.assertEqual(self.reopen()["rect"], (60, 70, 680, 500))
        end = self.move_main(200, 40)
        self.assertEqual(self.reopen()["rect"], (60 + end[0] - start[0], 70 + end[1] - start[1], 680, 500))

    def test_reopened_settings_keep_a_chosen_size_over_the_main_window(self):
        self.move_main(0, 0)
        x, y = self.reopen()["rect"][:2]
        self.reopen(change=f"700x520+{x}+{y}")
        self.move_main(200, 20)
        over = self.root.winfo_rootx() + (860 - 700) // 2, self.root.winfo_rooty() + (700 - 520) // 3
        self.assertEqual(self.reopen()["rect"], (*over, 700, 520))

    def test_reopened_settings_keep_a_size_below_the_natural_one(self):
        """Eine kleiner gewählte Größe wuchs auf den Wunsch des Inhalts, sobald das Hauptfenster verschoben war."""
        self.move_main(0, 0)
        self.reopen(change="660x490+60+70")
        self.move_main(200, 20)
        dialog = self.app._settings_dialog
        with patch.object(dialog, "winfo_reqheight", lambda: 560):
            self.assertEqual(self.reopen()["rect"][2:], (660, 490))

    def test_reopened_settings_stay_on_a_smaller_screen_and_recover(self):
        """Bildschirmwechsel: verkleinert samt Mindestgröße, danach wieder in voller Größe."""
        import form_dialog
        self.move_main(0, 0)
        self.reopen()
        full = self.reopen()["rect"][2:]  # die Mindestbreite deckt den Inhalt erst, wenn er einmal angezeigt war
        minimum = self.app._settings_dialog.minsize()
        with patch.object(form_dialog, "usable_area", lambda _parent: ((0, 40, 600, 400), 30)):
            x, y, width, height = self.reopen()["rect"]
        self.assertTrue(x >= 0 and y >= 40 and x + width <= 600 and y + 30 + height <= 440, (x, y, width, height))
        self.assertEqual(self.reopen()["rect"][2:], full)
        self.assertEqual(self.app._settings_dialog.minsize(), minimum)

    def test_settings_restore_a_minimised_main_window(self):
        with patch.object(self.root, "state", lambda: "iconic"), patch.object(self.root, "deiconify") as restore:
            self.open(lambda dialog: None)
        restore.assert_called_once_with()

    def test_language_switch_translates_both_categories(self):
        module, app = self.module, self.app
        previous = module.glide_i18n.get_language()
        self.addCleanup(module.glide_i18n.set_language, previous)
        module.glide_i18n.set_language("en")
        self.assertEqual(module.glide_i18n.get_language(), "en")
        names = {}

        def inspect(dialog):
            view = dialog.settings_view
            names["about"] = view.nav_items["about"].cget("text").strip()
            names["ecosystem"] = view.nav_items["ecosystem"].cget("text").strip()
            names["text"] = "\n".join(self.labels_of(view.content))
            view.select("ecosystem")
            dialog.update()
            names["eco"] = "\n".join(self.labels_of(view.content))

        with patch.object(app, "run_modal", lambda dialog, parent=None: (inspect(dialog), dialog.destroy())):
            app.show_about_dialog()
        self.assertEqual((names["about"], names["ecosystem"]), ("About this app", "More projects"))
        self.assertIn("Version " + module.APP_VERSION, names["text"])
        self.assertIn("This app", names["eco"])
        self.assertIn("links open in your browser only after you click them", names["eco"])

    def test_data_folder_actions_live_in_the_data_category_with_their_safeguards(self):
        module, app = self.module, self.app
        label = module.glide_i18n.t
        names = {name: label(spec[2]) for name, spec in __import__("settings_inventory").HOST_ACTIONS.items()
                 if spec[1] == "data"}
        self.assertEqual(set(names), {"show_data_folder_dialog", "use_default_data_folder", "open_data_folder"})
        calls = []
        base_before = module.BASE_DIR
        paths_before = app.paths

        def inspect(dialog):
            view = dialog.settings_view
            view.select("data")
            dialog.update()
            buttons = {w.text: w for w in app.iter_descendants(view.content) if hasattr(w, "command") and hasattr(w, "text")}
            for name, text in names.items():
                self.assertIn(module.RoundedButton.action_text(text), buttons, name)
            # „Ordner öffnen“ führt in den tatsächlich verwendeten Datenordner.
            with patch.object(app, "open_external_path", lambda path: calls.append(path) or True):
                buttons[module.RoundedButton.action_text(names["open_data_folder"])].command()
            # „Standardordner benutzen“: GLIDE_DATA_DIR sperrt die Änderung – nur Hinweis, keine Verschiebung.
            hints = []
            with patch.object(app, "show_info", lambda *a, **k: hints.append(a)), \
                    patch.object(app, "change_data_folder", lambda *a, **k: calls.append("changed")):
                buttons[module.RoundedButton.action_text(names["use_default_data_folder"])].command()
            self.assertEqual(len(hints), 1, "Hinweis statt Änderung")

        self.open(inspect)
        self.assertEqual(calls, [base_before], "nur der Dateimanager-Aufruf, keine Datenpfadänderung")
        self.assertEqual(module.BASE_DIR, base_before)
        self.assertEqual(app.paths, paths_before)

    def test_use_default_folder_asks_before_any_change_and_keeps_its_contract(self):
        module, app = self.module, self.app
        target = os.path.join(tempfile.mkdtemp(prefix="G64std"), "Glide")
        changes = []
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GLIDE_DATA_DIR", None)
            with patch.object(module, "_default_app_data_dir", lambda: target), \
                    patch.object(app, "ask_yes_no", lambda *a, **k: False), \
                    patch.object(app, "change_data_folder", lambda *a, **k: changes.append(a)), \
                    patch.object(app, "show_info", lambda *a, **k: None):
                app.use_default_data_folder()
            self.assertEqual(changes, [], "ohne Bestätigung keine Änderung")
            with patch.object(module, "_default_app_data_dir", lambda: target), \
                    patch.object(app, "ask_yes_no", lambda *a, **k: True), \
                    patch.object(app, "change_data_folder", lambda *a, **k: changes.append((a, k))), \
                    patch.object(app, "show_info", lambda *a, **k: None):
                app.use_default_data_folder()
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0][0], (target,))
        self.assertTrue(changes[0][1]["move_existing"], "leerer Standardordner: Bestand wird kopiert, nicht verschoben")

    def test_focus_returns_to_the_previous_widget(self):
        app = self.app
        anchor = app.search_button if hasattr(app, "search_button") else app.root
        anchor.focus_force()
        self.root.update()
        before = app.current_focus_widget()
        self.open_page(app.show_about_dialog, lambda dialog: dialog.update())
        self.root.update()
        self.assertIs(app.current_focus_widget(), before)

    def test_sidebar_settings_restores_focus_by_activation(self):
        app, root = self.app, self.root
        app.set_drawings_view()
        root.update()
        anchor = app.search_button
        run_modal = app.run_modal

        def run_and_close(dialog, parent=None):
            def close():
                if not getattr(dialog, "_glide_modal_active", False):
                    root.after(10, close)
                    return
                closed.append(dialog.winfo_ismapped())
                dialog.tk.call(dialog.protocol("WM_DELETE_WINDOW"))

            root.after(10, close)
            run_modal(dialog, parent)

        with patch.object(app, "run_modal", run_and_close):
            for state in ("expanded", "compact"):
                app.workspace_host.set_sidebar_state(state, persist=False)
                root.update()
                button = app.workspace_host.settings_button
                with self.subTest(state=state):
                    self.assertEqual(app.workspace_host.sidebar_state, state)
                    self.assertTrue(button.winfo_ismapped())
                    closed = []
                    anchor.focus_force()
                    root.update()
                    button.event_generate("<ButtonPress-1>", x=8, y=8)
                    button.event_generate("<ButtonRelease-1>", x=8, y=8)
                    root.update()
                    self.assertEqual(closed, [True])
                    self.assertIs(root.focus_get(), anchor)
                    self.assertFalse(button.find_withtag("focus"))

                    button.focus_force()
                    root.update()
                    self.assertTrue(button.find_withtag("focus"))
                    button.event_generate("<Return>")
                    root.update()
                    self.assertEqual(closed, [True, True])
                    self.assertIs(root.focus_get(), button)
                    self.assertTrue(button.find_withtag("focus"))
        self.assertEqual(self.errors, [])


def _exercise_scroll_region_lifetime(root, bind_region):
    """Inspect real Tcl bgerror, sibling bindings, scrolling and destruction."""
    import tkinter as tk

    errors = []
    old_bgerror = root.tk.call("interp", "bgerror", "")
    old_report = root.report_callback_exception
    callback = root.register(lambda message, options: errors.append(str(message)))
    root.tk.call("interp", "bgerror", "", callback)
    root.report_callback_exception = lambda *exc: errors.append(repr(exc[1]))
    top = tk.Toplevel(root)
    top.geometry("420x300")
    seen = []
    top.bind("<Destroy>", lambda event: seen.append(str(event.widget)), add="+")

    def bindings():
        return top.bind("<Destroy>").split()

    def commands():
        return set(root.tk.splitlist(root.tk.call("info", "commands", "*removed")))

    def make_region():
        canvas = tk.Canvas(top, height=100, width=160, bd=0, highlightthickness=0)
        canvas.pack(side="left")
        content = tk.Frame(canvas)
        # Preserve a short child so the frame's requested size really shrinks.
        tk.Frame(content, height=20, width=100).pack()
        tall = tk.Frame(content, height=400, width=100)
        tall.pack()
        window = canvas.create_window(0, 0, window=content, anchor="nw")
        return canvas, tall, bind_region(canvas, content, window)

    try:
        baseline = bindings()
        initial_commands = commands()
        keep, tall, scroll = make_region()
        root.update()
        survivor = bindings()
        survivor_commands = commands()
        assert len(survivor_commands - initial_commands) == 1, survivor_commands
        assert keep.yview()[1] < 1.0, keep.yview()
        scroll(6)
        root.update()
        assert keep.yview()[0] > 0.0, keep.yview()
        tall.destroy()
        root.update()
        assert keep.yview() == (0.0, 1.0), keep.yview()
        # The surviving binding must remain installed and callable after each removal.
        for mapped in (True, True, False):
            canvas, _child, _scroll = make_region()
            if mapped:
                root.update()
            # In the unmapped case a pending idle refresh must be cancelled.
            path = str(canvas)
            canvas.destroy()
            root.update()
            assert bindings() == survivor, "Unrelated Destroy binding removed"
            assert commands() == survivor_commands, "Destroyed canvas Tcl command leaked"
            assert path in seen, "Unrelated Destroy listener was not dispatched"
        keep.destroy()
        root.update()
        assert bindings() == baseline, "Destroy binding leaked"
        assert commands() == initial_commands, "Tcl command leaked"
        # Also close a dialog containing both live regions, as in SettingsView.
        make_region()
        make_region()
        root.update()
        top.destroy()
        root.update()
        assert commands() == initial_commands, "Toplevel teardown leaked commands"
        assert str(top) in seen, "Toplevel listener was not dispatched"
        return errors
    finally:
        if top.winfo_exists():
            top.destroy()
        root.update()
        root.report_callback_exception = old_report
        root.tk.call("interp", "bgerror", "", old_bgerror)
        root.deletecommand(callback)


class ScrollRegionLifetimeTests(unittest.TestCase):
    def test_destroy_dispatch_preserves_other_bindings_and_cleans_scroll_regions(self):
        import tkinter as tk
        from glide_bento.settings_view import _bind_scroll_region

        try:
            root = tk.Tk()
        except tk.TclError as exc:
            if os.environ.get("GLIDE_REQUIRE_TK") == "1":
                raise
            self.skipTest(str(exc))
        self.addCleanup(root.destroy)
        root.withdraw()
        self.assertEqual(_exercise_scroll_region_lifetime(root, _bind_scroll_region), [])


class ProductiveSettingsLifecycleTests(unittest.TestCase):
    def test_settings_dialog_60_cycles_releases_views_and_traces(self):
        """G4: 60 full open/destroy cycles of SettingsDialog retain 0 Views/Dialogs/Traces."""
        import gc
        import importlib.machinery
        import importlib.util
        import tempfile
        import tkinter as tk
        import weakref
        from glide_bento.settings_view import SettingsView

        with tempfile.TemporaryDirectory(prefix="glide-g4-60-") as td:
            old_dir = os.environ.get("GLIDE_DATA_DIR")
            os.environ["GLIDE_DATA_DIR"] = td
            try:
                src = Path(__file__).resolve().parents[2] / "src" / "glide"
                loader = importlib.machinery.SourceFileLoader("glide_app_g4_suite", str(src / "app.pyw"))
                spec = importlib.util.spec_from_loader(loader.name, loader)
                mod = importlib.util.module_from_spec(spec)
                loader.exec_module(mod)
                root = tk.Tk()
                try:
                    root.geometry("1100x760+20+20")
                    app = mod.ListApp(root)
                    for _ in range(3):
                        root.update_idletasks()
                        root.update()
                    gc.collect()
                    before_gc_views = sum(1 for o in gc.get_objects() if isinstance(o, SettingsView))
                    before_cmds = set(root.tk.call("info", "commands"))
                    refs_view, refs_dlg, refs_top = [], [], []
                    for i in range(60):
                        app.settings["ui_font_size"] = "mittel" if i % 2 == 0 else "gross"
                        def _close_later():
                            ctrl = getattr(app, "_settings_controller", None)
                            if ctrl is not None:
                                refs_view.append(weakref.ref(ctrl.view))
                                refs_dlg.append(weakref.ref(ctrl))
                                refs_top.append(weakref.ref(ctrl.dialog))
                                ctrl.dialog.destroy()
                        root.after(10, _close_later)
                        app.show_settings_dialog()
                        root.update_idletasks()
                        root.update()
                    ctrl = getattr(app, "_settings_controller", None)
                    if ctrl is not None and ctrl.dialog.winfo_exists():
                        ctrl.dialog.destroy()
                    app._settings_controller = None
                    app._settings_dialog = None
                    root.update_idletasks()
                    root.update()
                    gc.collect()
                    gc.collect()
                    after_cmds = set(root.tk.call("info", "commands"))
                    trace_lambdas = [c for c in sorted(after_cmds - before_cmds) if "<lambda>" in c]
                    after_gc_views = sum(1 for o in gc.get_objects() if isinstance(o, SettingsView))
                    self.assertEqual(sum(r() is not None for r in refs_view), 0)
                    self.assertEqual(sum(r() is not None for r in refs_dlg), 0)
                    self.assertEqual(sum(r() is not None for r in refs_top), 0)
                    self.assertEqual(after_gc_views - before_gc_views, 0)
                    self.assertEqual(trace_lambdas, [])
                finally:
                    if root.winfo_exists():
                        root.destroy()
            finally:
                if old_dir is None:
                    os.environ.pop("GLIDE_DATA_DIR", None)
                else:
                    os.environ["GLIDE_DATA_DIR"] = old_dir


if __name__ == "__main__":
    unittest.main()
