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
            self.assertEqual(tuple(view.nav_items), ("general", "appearance", "interaction", "app", "data"))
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


if __name__ == "__main__":
    unittest.main()
