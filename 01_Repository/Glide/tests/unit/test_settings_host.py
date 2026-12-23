# SPDX-License-Identifier: MPL-2.0
"""T401: G6.3 draft, host actions and existing Format-2 transaction."""

import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from test_einstellungsinventar import load_app
from settings_host import SettingsHost
from settings_inventory import DIALOG_FIELDS


class SettingsHostTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = cls.enterClassContext(tempfile.TemporaryDirectory(prefix="G63"))
        cls.enterClassContext(patch.dict(os.environ, {"GLIDE_DATA_DIR": directory}))
        cls.module = load_app()

    def setUp(self):
        cls = self.module.ListApp
        app = self.app = cls.__new__(cls)
        app.settings = cls.normalize_personal_settings({"theme": "light", "future": {"nested": [1]}})
        app.theme_name = "light"
        app.app_title = "G6.3"
        app.active_list_id = app.active_folder_id = None
        app.view_mode = "list"
        app.lists = [{"id": "test-list"}]
        app.system_is_dark = lambda: True
        app.verify_data_lock = lambda: True
        app.storage_success = lambda *_: None
        app.storage_failure = app.storage_health().fail
        self.host = SettingsHost(app)

    def test_mac_settings_shortcut_coalesces_pending_and_reentrant_requests(self):
        shortcut = next(handler for sequence, handler, _platform in self.app.keyboard_shortcuts()
                        if sequence == "<Command-comma>")
        callbacks = []
        scope = Mock()
        scope.after_idle.side_effect = lambda callback: callbacks.append(callback) or "test-job"
        with patch.object(self.app, "after_scope", return_value=scope), \
                patch("settings_dialog.open_settings_dialog") as open_dialog:
            self.assertEqual(shortcut(None), "break")
            shortcut(None)
            self.assertEqual(len(callbacks), 1)
            open_dialog.assert_not_called()
            open_dialog.side_effect = lambda *_args, **_kwargs: shortcut(None)
            callbacks.pop()()
            open_dialog.assert_called_once()
            self.assertFalse(callbacks)
            shortcut(None)
            callbacks.pop()()
            self.assertEqual(open_dialog.call_count, 2)

    def test_inventory_and_types(self):
        self.assertEqual(self.host.registry.keys(), [field.key for field in DIALOG_FIELDS])
        for field in DIALOG_FIELDS:
            with self.subTest(field=field.key):
                self.assertEqual(self.host.registry.get(field.key).kind, field.kind)
        weekdays = self.host.draft.value("daily_capacity_by_weekday")
        weekdays[0] = 50
        self.assertIsNone(self.host.draft.value("daily_capacity_by_weekday")[0])

    def test_invalid_raw_reverts_and_blocks_storage(self):
        draft = self.host.draft
        self.host.set_weekdays(["", "0", "bogus", "", "", "", ""])
        self.assertEqual(draft.raw("daily_capacity_by_weekday")[2], "bogus")
        self.assertEqual(self.host.validate(), "daily_capacity_by_weekday")
        self.assertEqual(self.host.invalid_weekday, 2)
        with patch.object(self.app, "save_settings") as save:
            self.assertFalse(draft.commit(self.host.persist)[0])
            save.assert_not_called()
        draft.restore_defaults("app")
        self.assertIsNone(draft.raw("daily_capacity_by_weekday"))
        self.assertIsNone(self.host.validate())

    def test_startup_selection_requires_real_list(self):
        draft = self.host.draft
        draft.set("startup_view", "list")
        draft.set("startup_list_id", "missing")
        self.assertEqual(self.host.validate(), "startup_list_id")
        draft.set("startup_list_id", "test-list")
        self.assertIsNone(self.host.validate())

    def test_host_confirmation_rebases_stats_only(self):
        draft = self.host.draft
        draft.set("profile_name", "Unsaved")
        draft.set("show_home_stats", False)
        self.app.show_home_tiles_dialog = lambda **_kwargs: None
        self.host.run_action("show_home_tiles_dialog")
        self.assertFalse(draft.value("show_home_stats"))

        def confirm(*, on_confirm):
            self.app.settings["home_columns"] = "2"
            on_confirm()

        self.app.show_home_tiles_dialog = confirm
        self.host.run_action("show_home_tiles_dialog")
        self.assertTrue(draft.value("show_home_stats"))
        self.assertEqual(draft.changes(), {"profile_name": "Unsaved"})
        self.assertTrue(draft.commit(self.host.persist)[0])
        self.assertEqual(self.app.settings["home_columns"], "2")
        self.assertTrue(self.app.settings["show_home_stats"])

    def test_format_2_round_trip_and_design_mirrors(self):
        draft = self.host.draft
        draft.set("startup_view", "home")
        draft.set("design_auto", {"light": "glass_light", "dark": "glass_dark"})
        self.host.set_weekdays(["", "0", "90", "", "", "", ""])
        with patch.object(self.app, "save_settings", wraps=self.app.save_settings) as save:
            self.assertEqual(draft.commit(self.host.persist), (True, []))
            save.assert_called_once_with()
        saved = self.app.load_settings()
        self.assertTrue(saved["start_on_home"])
        self.assertEqual((saved["design"], saved["theme"], saved["glass_mode"]),
                         ("glass_dark", "dark", True))
        self.assertEqual(saved["daily_capacity_by_weekday"], [None, 0, 90, None, None, None, None])
        self.assertEqual(saved["future"], {"nested": [1]})

    def test_every_registered_field_reaches_the_format_2_writer(self):
        draft = self.host.draft
        composite = {
            "design_auto": {"light": "glass_light", "dark": "glass_dark"},
            "backdrops": {"dark": "aurora"},
            "sidebar_sections_visible": dict.fromkeys(draft.value("sidebar_sections_visible"), False),
            "sidebar_section_order": list(reversed(draft.value("sidebar_section_order"))),
            "sidebar_open_targets": dict.fromkeys(draft.value("sidebar_open_targets"), "side"),
            "daily_capacity_by_weekday": [None, 0, 40, None, None, None, None],
        }
        strings = {"profile_name": "Test Profile", "profile_logo": "TP",
                   "startup_list_id": "test-list", "ui_font_family": "DM Mono"}
        changes = {}
        for field in DIALOG_FIELDS:
            setting = self.host.registry.get(field.key)
            if setting.kind == "bool":
                value = not draft.value(field.key)
            elif setting.kind == "choice":
                value = next(choice for choice in setting.choices if choice != draft.value(field.key))
            elif setting.kind == "str":
                value = strings[field.key]
            elif setting.kind == "int":
                value = 7
            else:
                value = composite[field.key]
            self.assertIsNone(draft.set(field.key, value), field.key)
            changes[field.key] = value
        self.assertEqual(draft.changes(), changes)
        self.assertIsNone(self.host.validate())
        self.assertTrue(draft.commit(self.host.persist)[0])
        saved = self.app.load_settings()
        changes["design"] = "glass_dark"
        self.assertEqual({key: saved[key] for key in changes}, changes)

    def test_failed_write_keeps_previous_host_and_retryable_draft(self):
        before = self.app.settings
        draft = self.host.draft
        draft.set("design", "dark")
        draft.set("language", "en")
        with patch.object(self.app, "write_json_atomic", side_effect=OSError("test write failure")) as write:
            self.assertEqual(draft.commit(self.host.persist), (False, ["test write failure"]))
            write.assert_called_once()
        self.assertIs(self.app.settings, before)
        self.assertEqual(self.app.theme_name, "light")
        self.assertEqual(draft.changes(), {"design": "dark", "language": "en"})
