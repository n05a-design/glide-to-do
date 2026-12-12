# SPDX-License-Identifier: MPL-2.0
"""T400: D114-Host-Zuordnung und Einstellungsformat 2 mit künstlichen Daten."""

import ast
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
sys.path.insert(0, str(SRC))

import home_tiles
import settings_inventory as inventory
from glide_shell.settings_registry import SettingsDraft


def load_app():
    loader = importlib.machinery.SourceFileLoader("glide_inventory_app", str(SRC / "app.pyw"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    app = importlib.util.module_from_spec(spec)
    sys.modules[loader.name] = app
    try:
        loader.exec_module(app)
    finally:
        sys.modules.pop(loader.name, None)
    return app


def key_values(node):
    """Literal settings keys, including imported key constants and dict unpacking."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return {node.value}
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        module = vars(SettingsInventoryTests.app).get(node.value.id)
        value = getattr(module, node.attr, None)
        if isinstance(value, str):
            return {value}
    if isinstance(node, ast.Dict):
        return set().union(*(key_values(key if key is not None else value)
                             for key, value in zip(node.keys, node.values)))
    return set()


def is_host_settings(node):
    """Recognize the canonical receiver and its lookup with a fallback."""
    if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
        return is_host_settings(node.values[0])
    if isinstance(node, ast.IfExp):
        return is_host_settings(node.body)
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "getattr":
        return len(node.args) >= 2 and ast.unparse(node.args[0]) == "self" and (
            isinstance(node.args[1], ast.Constant) and node.args[1].value == "settings")
    return ast.unparse(node) == "self.settings"


def settings_keys(node, *, writes_only=False, receiver=None):
    if receiver is None:
        aliases = {
            target.id for assignment in ast.walk(node)
            if isinstance(assignment, ast.Assign) and is_host_settings(assignment.value)
            for target in assignment.targets if isinstance(target, ast.Name)
        }

        def matches(value):
            return isinstance(value, ast.Name) and value.id in aliases or is_host_settings(value)
    else:
        def matches(value):
            return ast.unparse(value) == receiver

    keys = set()
    for expr in ast.walk(node):
        if isinstance(expr, ast.Subscript) and matches(expr.value):
            if not writes_only or isinstance(expr.ctx, (ast.Store, ast.Del)):
                keys.update(key_values(expr.slice))
        if not isinstance(expr, ast.Call) or not isinstance(expr.func, ast.Attribute):
            continue
        if not matches(expr.func.value):
            continue
        operation = expr.func.attr
        if operation in {"pop", "setdefault"} or (operation == "get" and not writes_only):
            keys.update(key_values(expr.args[0]))
        if operation == "update":
            for arg in expr.args:
                keys.update(key_values(arg))
            for kw in expr.keywords:
                keys.update({kw.arg} if kw.arg is not None else key_values(kw.value))
    return keys


class SettingsInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = cls.enterClassContext(tempfile.TemporaryDirectory(prefix="g6-inventory-"))
        cls.enterClassContext(patch.dict(os.environ, {"GLIDE_DATA_DIR": directory}))
        cls.app = load_app()
        cls.host = cls.app.ListApp
        cls.defaults = cls.host.normalize_personal_settings({})
        cls.locales = {code: json.loads((SRC / "resources" / "locales" / f"{code}.json").read_text(
            encoding="utf-8")) for code in ("de", "en")}
        cls.registry = inventory.build_registry(cls.host, cls.locales)
        tree = ast.parse((SRC / "app.pyw").read_text(encoding="utf-8"))
        host = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "ListApp")
        cls.methods = {node.name: node for node in host.body if isinstance(node, ast.FunctionDef)}

    def assert_inventory_matches(self, defaults):
        classified = [
            *(field.key for field in inventory.DIALOG_FIELDS),
            *inventory.DIALOG_MIRRORS, *inventory.ACTION_FIELDS, *inventory.EXTERNAL_FIELDS,
            *inventory.INTERNAL_FIELDS, *inventory.MIGRATION_FIELDS,
        ]
        self.assertEqual(len(classified), len(set(classified)), "Schlüssel mehrfach zugeordnet")
        detected = set(defaults) | set().union(*(settings_keys(node) for node in self.methods.values()))
        detected |= settings_keys(self.methods["save_settings"], receiver="payload")
        self.assertEqual(detected, set(classified))

    def test_inventory_matches_defaults_and_app_access_paths(self):
        self.assert_inventory_matches(self.defaults)

    def test_unclassified_default_is_rejected(self):
        with self.assertRaisesRegex(AssertionError, "unclassified_example"):
            self.assert_inventory_matches({**self.defaults, "unclassified_example": True})

    def test_dialog_fields_cover_actual_writes_including_design_mirrors(self):
        dialog = self.methods["show_settings_dialog"]
        writes = settings_keys(dialog, writes_only=True)
        writes |= settings_keys(self.methods["set_design"], writes_only=True)
        self.assertEqual(writes, {field.key for field in inventory.DIALOG_FIELDS} | set(inventory.DIALOG_MIRRORS))
        actions = {node.attr for node in ast.walk(dialog) if isinstance(node, ast.Attribute)
                   and isinstance(node.value, ast.Name) and node.value.id == "self"
                   and (node.attr.startswith("show_") and node.attr != "show_info"
                        or node.attr == "test_system_notification")}
        self.assertEqual(actions, set(inventory.HOST_ACTIONS))
        shared = {"show_home_tiles_dialog": {"show_home_stats"},
                  "show_daily_hint_settings": {"daily_hint_state"}}
        for name, (_, _, label, keys) in inventory.HOST_ACTIONS.items():
            self.assertEqual(set(keys) | shared.get(name, set()),
                             settings_keys(self.methods[name], writes_only=True), name)
            self.assertTrue(all(catalog.get(label) for catalog in self.locales.values()))

    def test_registry_defaults_and_routes(self):
        scalar_fields = {field.key: field for field in inventory.DIALOG_FIELDS
                         if field.kind not in ("dict", "list")}
        self.assertEqual(set(self.registry.keys()), set(scalar_fields))
        self.assertEqual(self.registry.defaults(), {key: self.defaults[key] for key in scalar_fields})
        self.assertLessEqual(set(inventory.DIALOG_MIRRORS.values()), set(self.registry.keys()))
        self.assertEqual(self.registry.normalize(self.defaults), (self.defaults, []))
        for field in inventory.DIALOG_FIELDS:
            with self.subTest(key=field.key):
                self.assertTrue(all(catalog.get(field.label_key) for catalog in self.locales.values()))
                if field.key in scalar_fields:
                    self.assertEqual(self.registry.category_of(field.key), field.category)
                else:
                    self.assertTrue(field.renderer)

    def test_draft_keeps_host_and_future_values(self):
        saved = {**self.defaults, "future_preference": {"nested": [1, False, None]}}
        draft = SettingsDraft(self.registry, saved)
        draft.set("startup_view", "list")
        self.assertTrue(self.registry.get("startup_list_id").is_visible(draft.values()))
        draft.set("startup_list_id", "synthetic-list-id")
        draft.restore_defaults("appearance")
        self.assertEqual(draft.changes(), {"startup_view": "list", "startup_list_id": "synthetic-list-id"})
        self.assertEqual(draft.values(), {**saved, **draft.changes()})
        self.assertEqual(saved["startup_view"], self.defaults["startup_view"])

    def test_registry_validates_dialog_limits(self):
        for key, value in (("profile_logo", "!"), ("profile_name", "X" * 61),
                           ("daily_goal", self.host.DAILY_GOAL_MAX + 1),
                           ("daily_capacity_minutes", -1), ("calendar_buffer_minutes", 1.5)):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.registry.get(key).validate(value)

    def test_format_2_round_trip_and_unknown_settings(self):
        host = self.host.__new__(self.host)
        host.theme_name = "light"
        host.app_title = "Test"
        host.active_list_id = host.active_folder_id = None
        host.view_mode = "list"
        host.verify_data_lock = lambda: True
        host.storage_success = lambda *_: None
        host.storage_failure = lambda _, exc: self.fail(str(exc))
        path = Path(self.app.SETTINGS_FILE)
        raw = {**self.defaults, "profile_name": "Testprofil", "language": "en",
               "daily_capacity_by_weekday": [40, None, 0, None, None, None, None],
               "future_preference": {"nested": [1, False, None]}}
        path.write_text(json.dumps(raw), encoding="utf-8")
        host.settings = host.load_settings()
        self.assertEqual(host.settings, raw)
        self.assertTrue(host.save_settings())
        self.assertEqual(self.host.SETTINGS_VERSION, 2)
        loaded = host.load_settings()
        self.assertEqual({key: loaded[key] for key in raw}, raw)
        self.assertFalse(path.with_name("settings.before-v1.json").exists())

    def test_host_records_last_written_data_format(self):
        host = self.host.__new__(self.host)
        host.folders = [{"id": "synthetic-folder"}]
        host.settings = dict(self.defaults)
        with patch.object(host, "save_settings", return_value=True) as save:
            host.remember_written_data_format()
            self.assertEqual(host.settings["data_format_written"], self.host.DATA_SCHEMA_VERSION)
            save.assert_called_once_with()
            host.remember_written_data_format()
            save.assert_called_once_with()
        self.assertIn("data_format_written", settings_keys(self.methods["remember_written_data_format"]))

    def test_synthetic_legacy_settings_migrate_on_existing_path(self):
        self.assertEqual(set(inventory.RETIRED_FIELDS),
                         {inventory.LEGACY_HINTS_SETTING, *home_tiles.RETIRED_MASCOT_SETTINGS})
        raw = {"settings_version": 1, "theme": "dark", "glass_mode": True,
               "start_on_home": True, inventory.LEGACY_HINTS_SETTING: {"list": True},
               "mascot_name": "Alt", "mascot_playful": False, "future_preference": [9]}
        path = Path(self.app.SETTINGS_FILE)
        path.write_text(json.dumps(raw), encoding="utf-8")
        migrated = self.host.__new__(self.host).load_settings()
        self.assertEqual(migrated["settings_version"], 2)
        self.assertEqual(migrated["design"], "glass_dark")
        self.assertEqual(migrated["startup_view"], "home")
        self.assertTrue(migrated[inventory.HINTS_SETTING])
        self.assertTrue(set(inventory.RETIRED_FIELDS).isdisjoint(migrated))
        self.assertEqual(migrated["future_preference"], [9])
        self.assertEqual(migrated["daily_goal"], self.defaults["daily_goal"])


if __name__ == "__main__":
    unittest.main()
