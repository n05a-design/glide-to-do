# SPDX-License-Identifier: MPL-2.0
import copy
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src' / 'glide'))

import unittest
from accessibility import Attributes, task_value, set_attributes, screenreader_active


class AccessibleValues(unittest.TestCase):
    def test_plan_and_due_remain_distinct_and_original_is_unchanged(self):
        item = dict(text="Angebot\n  prüfen", planned_date="2026-10-12", planned_time="09:30",
                    due="2026-10-14", due_time="16:00", importance=3, estimated_minutes=45,
                    repeat={"rule": "weekly"}, reminder={"time": "08:00"}, children=[{}])
        before = copy.deepcopy(item)
        value = task_value(item, label_names=("Haus am See",), blocked_titles=("Freigabe",))
        for text in ("Angebot prüfen", "Bearbeitungstag 12.10.2026 um 09:30", "Fällig 14.10.2026 um 16:00",
                     "Wichtigkeit hoch", "45 Minuten", "Wiederkehrend", "Erinnerung gesetzt",
                     "Wartet auf Freigabe", "Labels Haus am See", "1 Unterpunkt"):
            self.assertIn(text, value)
        self.assertEqual(item, before)

    def test_empty_dates_and_missing_estimate_are_explicit(self):
        value = task_value({"text": "Rückruf", "done": True, "due_time": "12:00"})
        for text in ("Erledigt", "Nicht eingeplant", "Ohne Fälligkeit", "Aufwand nicht geschätzt"):
            self.assertIn(text, value)
        self.assertNotIn("12:00", value)

    def test_structural_rows_are_not_announced_as_tasks(self):
        for kind, expected in (("group", "Gruppe"), ("heading", "Überschrift")):
            value = task_value(dict(text="Abschnitt", kind=kind, due="defekt", importance=99, done=True))
            self.assertIn(expected, value)
            self.assertNotIn("Erledigt", value)
            self.assertNotIn("Fällig", value)

    def test_invalid_values_do_not_produce_wrong_spoken_values(self):
        for fields in (dict(due="kein Datum"), dict(importance=True), dict(estimated_minutes=True),
                       dict(importance=4), dict(estimated_minutes=-2)):
            with self.assertRaises(ValueError):
                task_value(dict(text="Aufgabe", **fields))

    def test_unknown_internal_ids_are_not_substituted_for_names(self):
        value = task_value(dict(text="Aufgabe", labels=["label-uuid"], blocked_by=["task-uuid"]))
        self.assertNotIn("uuid", value)
        self.assertNotIn("Labels", value)
        self.assertNotIn("Wartet", value)

    def test_native_contract_requires_role_before_name_and_keeps_action_list(self):
        table = {}
        def native(command, window, value=None):
            if command == "tk":
                return "win32"
            key = command.removeprefix("::tk::accessible::set_acc_")
            if key != "role" and window not in table:
                raise RuntimeError("No table found. You must set the accessibility role first.")
            table.setdefault(window, {})[key] = value
        action = ("safe_command", "Text mit Leerzeichen; [kein Skript]")
        attrs = Attributes("Button", "Einplanen", value="Heute", action=action)
        set_attributes(native, ".plan", attrs)
        self.assertEqual(table[".plan"]["action"], action)
        self.assertEqual(table[".plan"]["name"], "Einplanen")
        with self.assertRaises(ValueError):
            Attributes("Frame", "Rahmen")
        with self.assertRaises(ValueError):
            Attributes("Button", "Einplanen", action="eval fremder_text")

    def test_aqua_button_label_uses_name_without_losing_description(self):
        for system in ("aqua", "win32", "x11"):
            values = {}
            def native(*args):
                if args == ("tk", "windowingsystem"):
                    return system
                values[args[0].removeprefix("::tk::accessible::set_acc_")] = args[2]
            attrs = Attributes("Button", "Aufgabe speichern", description="Änderungen übernehmen")
            set_attributes(native, ".save", attrs)
            expected = "Aufgabe speichern. Änderungen übernehmen" if system == "aqua" else "Änderungen übernehmen"
            self.assertEqual(values["description"], expected)
            self.assertEqual(values["name"], "Aufgabe speichern")

    def test_native_checkbox_state_requires_binary_values(self):
        for value in ("Offen", "Erledigt", "", "true"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "0 oder 1"):
                Attributes("Checkbutton", "Aufgabe erledigt", value=value)
        for value in ("0", "1"):
            self.assertEqual(Attributes("Checkbutton", "Aufgabe erledigt", value=value).value, value)

    def test_checkbox_role_matches_the_native_platform_tables(self):
        for system, role in (("aqua", "Checkbutton"), ("win32", "Checkbutton"), ("x11", "Checkbox")):
            values = {}
            def native(*args):
                if args == ("tk", "windowingsystem"):
                    return system
                values[args[0].removeprefix("::tk::accessible::set_acc_")] = args[2]
            set_attributes(native, ".done", Attributes("Checkbutton", "Aufgabe erledigt", value="1"))
            self.assertEqual((values["role"], values["value"]), (role, "1"))

    def test_unavailable_native_reader_warning_is_inactive(self):
        warning = 'Warning: Tk accessibility support not available in this build.'
        self.assertFalse(screenreader_active(lambda *args: warning))

    def test_inactive_native_reader_can_return_zero_or_empty(self):
        for value in (0, '0', '', None, False):
            with self.subTest(value=value):
                self.assertFalse(screenreader_active(lambda *args: value))
        for value in (1, '1', True):
            with self.subTest(value=value):
                self.assertTrue(screenreader_active(lambda *args: value))


class InputBorderContrastTests(unittest.TestCase):
    """O02/A4 (WCAG 1.4.11): Erforderliche Feldgrenzen erreichen >= 3:1 gegen Karte und Feld."""

    @classmethod
    def setUpClass(cls):
        import importlib.machinery
        import importlib.util
        import os
        import tempfile
        from pathlib import Path
        cls._tmp = tempfile.TemporaryDirectory(prefix="glide-a4-")
        cls._prev_data_dir = os.environ.get("GLIDE_DATA_DIR")
        os.environ["GLIDE_DATA_DIR"] = cls._tmp.name
        app_path = Path(__file__).resolve().parents[2] / "src" / "glide" / "app.pyw"
        loader = importlib.machinery.SourceFileLoader("glide_a4_test_app", str(app_path))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        cls.mod = mod

    @classmethod
    def tearDownClass(cls):
        import os
        if cls._prev_data_dir is None:
            os.environ.pop("GLIDE_DATA_DIR", None)
        else:
            os.environ["GLIDE_DATA_DIR"] = cls._prev_data_dir
        cls._tmp.cleanup()

    def test_all_designs_and_accents_meet_3_to_1_input_border_contrast(self):
        dummy = object.__new__(self.mod.ListApp)
        dummy._backdrop = None
        for design_key in self.mod.ListApp.DESIGNS:
            for accent_key, _label in self.mod.ListApp.ACCENT_COLOR_CHOICES:
                dummy.settings = {"design": design_key, "accent_color": accent_key}
                theme = dummy.active_theme()
                for surface in ("card", "input"):
                    ratio = self.mod.contrast_ratio(theme["input_border"], theme[surface])
                    with self.subTest(design=design_key, accent=accent_key, surface=surface):
                        self.assertGreaterEqual(ratio, 3.0)

    def test_low_contrast_border_counterprobe_is_lifted(self):
        self.assertLess(self.mod.contrast_ratio("#D8D8DE", "#FFFFFF"), 3.0)
        lifted = self.mod.ListApp.with_active_role({
            "card": "#FFFFFF", "input": "#FFFFFF", "text": "#1C1C1E", "input_border": "#D8D8DE",
        })
        self.assertGreaterEqual(self.mod.contrast_ratio(lifted["input_border"], "#FFFFFF"), 3.0)

    def test_all_80_glide_themes_and_ecosystems_meet_bento_card_action_contrast(self):
        dummy = object.__new__(self.mod.ListApp)
        dummy._backdrop = None
        for design_key in self.mod.ListApp.DESIGNS:
            for accent_key, _label in self.mod.ListApp.ACCENT_COLOR_CHOICES:
                dummy.settings = {"design": design_key, "accent_color": accent_key}
                theme = dummy.active_theme()
                for surface_role in ("ui_accent", "confirm", "hover"):
                    surface = theme[surface_role]
                    for primary in (True, False):
                        palette = self.mod.card_action_colors(surface, primary=primary)
                        for state_name, fill in (("normal", palette.fill), ("hover", palette.hover), ("pressed", palette.pressed)):
                            with self.subTest(design=design_key, accent=accent_key, role=surface_role, primary=primary, state=state_name):
                                self.assertGreaterEqual(self.mod.contrast_ratio(fill, surface), 3.0)
                                self.assertGreaterEqual(self.mod.contrast_ratio(palette.text, fill), 4.5)
                                self.assertGreaterEqual(self.mod.contrast_ratio(palette.focus, fill), 3.0)

    def test_rounded_button_on_colored_bento_card_states_and_semantic_exclusions(self):
        try:
            root = self.mod.tk.Tk()
            root.withdraw()
        except self.mod.tk.TclError:
            self.skipTest("Tkinter-Display nicht verfügbar")
        try:
            card = self.mod.tk.Frame(root, bg="#209F95")
            card._glide_action_surface = "#209F95"
            btn_primary = self.mod.RoundedButton(
                card, "Hinzufügen", lambda: None, "#FFFFFF", "#15171C", "#FFFFFF",
                card_action_role=self.mod.RoundedButton.CARD_ACTION_ROLES["accent"],
            )
            btn_delete = self.mod.RoundedButton(
                card, "Löschen", lambda: None, "#C62828", "#C62828", "#C62828",
                card_action_role=self.mod.RoundedButton.CARD_ACTION_ROLES["delete"],
            )
            btn_icon = self.mod.RoundedButton(
                card, "+", lambda: None, "#FFFFFF", "#15171C", "#FFFFFF", icon=True, card_action_role="primary",
            )
            palette = btn_primary.card_colors()
            self.assertIsNotNone(palette)
            self.assertEqual(btn_primary.state_colors("ruhend"), (palette.fill, palette.text))
            self.assertEqual(btn_primary.state_colors("hover"), (palette.hover, palette.text))
            self.assertEqual(btn_primary.state_colors("pressed"), (palette.pressed, palette.text))
            self.assertIsNone(btn_delete.card_colors())
            self.assertIsNone(btn_icon.card_colors())
            before = (btn_primary.winfo_reqwidth(), btn_primary.winfo_reqheight())
            btn_primary.focus_set()
            btn_primary._on_enter(None)
            root.update_idletasks()
            after = (btn_primary.winfo_reqwidth(), btn_primary.winfo_reqheight())
            self.assertEqual(before, after)
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
