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
            day = fields.winfo_children()[2].nametowidget("weekday_capacity_2")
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


if __name__ == "__main__":
    unittest.main()
