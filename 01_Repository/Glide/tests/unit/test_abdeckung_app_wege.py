# SPDX-License-Identifier: MPL-2.0
"""Abdeckungslücken in `app.pyw`-Datenwegen, die keine Suite aufruft (Messung 05.12.2026).

Keine der 113 Integrationsdateien und kein Unit-Test nennt
`import_txt_as_new_lists`, `export_folder_as`, `import_templates_file` oder
`restore_page_task`; in der Teilmessung (19 datenbezogene Suiten plus alle
Unit-Tests, Linux/Tk 8.6) blieben sie bei 0 %. Die Prüfung folgt dem Muster
aus `test_shell_phasen45`: `ListApp.__new__` ohne Fenster, Dialoge und
Oberflächenrückmeldungen als Attrappen, Fachwege echt. Daten künstlich,
`GLIDE_DATA_DIR` temporär vor dem Import.
"""
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

SRC = Path(__file__).resolve().parents[2] / "src/glide"
sys.path.insert(0, str(SRC))


def lade_glide():
    os.environ["GLIDE_DATA_DIR"] = tempfile.mkdtemp(prefix="glide-abdeckung-app-")
    loader = importlib.machinery.SourceFileLoader("glide_abdeckung_app", str(SRC / "app.pyw"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    modul = importlib.util.module_from_spec(spec)
    loader.exec_module(modul)
    return modul


class AppTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = lade_glide()

    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="glide-abdeckung-")
        self.addCleanup(self._temp.cleanup)
        self.root = Path(self._temp.name)
        self.app = self.mod.ListApp.__new__(self.mod.ListApp)
        self.messages = []
        self.app.show_info = lambda title, text: self.messages.append(("info", title, text))
        self.app.show_warning = lambda title, text: self.messages.append(("warning", title, text))
        self.app.show_error = lambda title, text: self.messages.append(("error", title, text))

    def kinds(self):
        return [kind for kind, _title, _text in self.messages]


class AutosaveSperrwechsel(AppTestCase):
    def test_fremde_sperre_stoppt_alle_schreibwege(self):
        # Ein zweiter Prozess simuliert das Einspielen einer fremden Sperrdatei
        # durch den Ordnerabgleich zwischen zwei Autosave-Zeitpunkten.
        lock = self.root / "glide.lock"
        data = self.root / "liste.json"
        data.write_bytes(b'{"version":27}')
        before = data.read_bytes()
        app = self.app
        app._lock_token = self.mod.glide_lock.new_record("lokal", os.getpid(), "2026-12-31T12:00:00+01:00")
        app._after_ids = set()
        app._autosave_id = None
        app.dirty = True
        app.clear_render_cache = mock.Mock()
        app.schedule_autosave = mock.Mock()
        app.storage_failure = mock.Mock()
        app.write_json_atomic = mock.Mock(wraps=app.write_json_atomic)
        with mock.patch.multiple(self.mod, LOCK_FILE=str(lock), SAVE_FILE=str(data)):
            self.assertTrue(self.mod.glide_lock.create_exclusive(str(lock), app._lock_token))
            self.assertTrue(app.verify_data_lock())
            self.addCleanup(app._lock_session.release)
            subprocess.run([sys.executable, "-I", "-c",
                            "import json, os, pathlib, sys; p = pathlib.Path(sys.argv[1]); "
                            "v = json.loads(p.read_bytes()); v.update(token='f'*32, pid=os.getpid()); "
                            "p.write_text(json.dumps(v), encoding='utf8')", str(lock)],
                           check=True, timeout=15)
            app.write_json_atomic.reset_mock()
            foreign = lock.read_bytes()
            for _ in range(3):
                app.autosave_tick()
                self.assertTrue(app._data_read_only and app.dirty)
                self.assertEqual(app._read_only_reason, "lock")
                self.assertFalse(app.save_templates())
                self.assertFalse(app.save_settings())
                self.assertEqual(data.read_bytes(), before)
            app.release_data_lock()
            self.assertEqual(lock.read_bytes(), foreign)
            app.write_json_atomic.assert_not_called()
            app.storage_failure.assert_not_called()
            self.assertEqual(app.schedule_autosave.call_count, 3)


class PromptVorlagen(AppTestCase):
    def setUp(self):
        super().setUp()
        app = self.app
        app.templates = []
        app.lists = [{"id": "p", "title": "Prompt", "list_kind": "page"}]
        app.output_editor_ready = lambda: True
        app.partial_backup_payload = lambda *args: {"lists": app.lists}
        app.collect_attachment_sources = lambda *args, **kwargs: {}
        app.verify_data_lock = lambda: True
        app.storage_success = mock.Mock()
        app.storage_failure = mock.Mock()
        app.show_undo_toast = mock.Mock()
        app.save_ai_workspace = mock.Mock(return_value=True)
        self.workspace = self.mod.glide_ai.Workspace()
        self.workspace.set_field("p", "basics", "goal", "Prüfen")
        app.ai_workspace = lambda: self.workspace
        self.path = self.root / "templates.json"
        self.path.write_text('{"format_version": 2, "templates": []}', encoding="utf-8")
        target = mock.patch.object(self.mod, "TEMPLATES_FILE", str(self.path))
        target.start()
        self.addCleanup(target.stop)
        app.write_json_atomic = mock.Mock(wraps=app.write_json_atomic)

    def test_ein_klick_eine_vorlage_ein_schreibvorgang(self):
        del self.app.save_ai_workspace
        self.app.refresh_data_lock = lambda: True
        with mock.patch.object(self.mod, "BASE_DIR", str(self.root)):
            key = self.app.ai_save_as_template("p")
        restored, state = self.mod.glide_ai.load(str(self.root / self.mod.glide_ai.FILE_NAME))
        self.assertTrue(state.writable)
        stored = json.loads(self.path.read_bytes())["templates"]
        self.assertEqual([v["id"] for v in stored], [key])
        self.assertEqual(restored.prompt_templates[key]["fields"]["basics"]["goal"], "Prüfen")
        self.app.ai_workspace = lambda: restored
        self.app.themed_choice_dialog = mock.Mock(return_value=f"glide:{key}")
        self.app.ai_create_prompt = mock.Mock(return_value="copy")
        self.assertEqual(self.app.ai_create_from_template(), "copy")
        self.assertIn((f"glide:{key}", "Prompt"), self.app.themed_choice_dialog.call_args.args[2])
        self.assertEqual(self.app.ai_create_prompt.call_args.kwargs["title"], "Prompt")
        self.app.write_json_atomic.assert_called_once()
        self.app.show_undo_toast.assert_called_once()

    def test_schreibfehler_hinterlaesst_keine_vorlage(self):
        before = self.path.read_bytes()
        self.app.lists[0]["title"] = "  Prompt  "
        self.app.write_json_atomic.side_effect = OSError("Schreibprobe")
        self.assertIsNone(self.app.ai_save_as_template("p"))
        self.assertEqual(self.app.templates, [])
        self.assertEqual(self.path.read_bytes(), before)
        self.app.save_ai_workspace.assert_not_called()
        self.app.show_undo_toast.assert_not_called()
        self.assertEqual(self.messages[0][0], "error")

    def test_selektive_wiederherstellung_erhaelt_lokale_felder(self):
        archive = self.root / "probe.glideapp"
        with zipfile.ZipFile(archive, "w"):
            pass
        existing = {"fields": {"basics": {"goal": "Lokal"}}}
        archived = {"fields": {"basics": {"goal": "Aus Sicherung"}}}
        self.workspace.prompt_templates["a"] = existing
        section = {"ai_workspace": {"prompt_templates": {"a": archived, "b": archived}}}
        self.app.read_app_backup_file = mock.Mock(return_value=({}, section))
        restore = self.app.ai_restore_from_backup
        self.assertIsNotNone(restore(archive, prompts=False, show_result=False))
        self.assertNotIn("b", self.workspace.prompt_templates)
        self.assertIsNotNone(restore(archive, show_result=False))
        self.assertIs(self.workspace.prompt_templates["a"], existing)
        self.assertEqual(self.workspace.prompt_templates["b"]["fields"], archived["fields"])
        self.app.save_ai_workspace.return_value = False
        self.assertIsNone(restore(archive))
        self.assertEqual(self.messages, [])

    def test_begleitdateifehler_meldet_teilerfolg(self):
        self.app.save_ai_workspace.return_value = False
        self.assertIsNone(self.app.ai_save_as_template("p"))
        self.assertEqual(len(json.loads(self.path.read_bytes())["templates"]), 1)
        self.app.show_undo_toast.assert_not_called()
        self.assertEqual(self.messages[0][0], "warning")


class RestorePageTaskTests(AppTestCase):
    def setUp(self):
        super().setUp()
        self.page = {"id": "seite", "items": []}
        self.app.page_entry = lambda list_id: self.page if list_id == "seite" else None
        self.app.trash_entry_payload = lambda entry: entry.get("payload")
        self.changes = []
        self.app.mark_page_task_change = lambda: self.changes.append(True)
        kind = self.mod.ListApp.TRASH_KIND_ITEM
        self.app.trash = [
            {"kind": "list", "payload": {"id": "a"}, "origin": {"list_id": "seite"}},
            {"kind": kind, "payload": {"id": "a"}, "origin": {"list_id": "andere"}},
            {"kind": kind, "payload": {"id": "a", "text": "Zurück"}, "origin": {"list_id": "seite"}},
        ]

    def test_only_matching_item_of_this_page_returns(self):
        self.assertTrue(self.mod.ListApp.restore_page_task(self.app, "seite", "a"))
        self.assertEqual(self.page["items"], [{"id": "a", "text": "Zurück"}])
        self.assertEqual(len(self.app.trash), 2)
        self.assertEqual([e["origin"]["list_id"] for e in self.app.trash], ["seite", "andere"])
        self.assertEqual(self.changes, [True])
        # Kopie, keine geteilte Referenz zum Papierkorbinhalt.
        self.page["items"][0]["text"] = "geändert"
        self.assertNotIn("geändert", json.dumps(self.app.trash))

    def test_unknown_page_or_item_changes_nothing(self):
        before = json.dumps(self.app.trash)
        self.assertFalse(self.mod.ListApp.restore_page_task(self.app, "fehlt", "a"))
        self.assertFalse(self.mod.ListApp.restore_page_task(self.app, "seite", "b"))
        self.assertEqual(json.dumps(self.app.trash), before)
        self.assertEqual((self.page["items"], self.changes), ([], []))


class ImportTemplatesFileTests(AppTestCase):
    def setUp(self):
        super().setUp()
        self.app.templates = [{"id": "doppelt", "kind": "list", "title": "Bestand"}]
        self.app._templates_editing = False
        self.app.update_sidebar_list = lambda: None
        self.app.refresh_tree = lambda: None
        self.records = []
        self.app.record_data_operation = lambda kind, path: self.records.append((kind, path))
        self.saved = []
        self.app.save_templates = lambda: self.saved.append(list(self.app.templates)) or True

    def run_import(self, payload):
        path = self.root / "vorlagen.glidetemplates"
        path.write_text(json.dumps(payload) if not isinstance(payload, str) else payload, encoding="utf-8")
        with mock.patch.object(self.mod.filedialog, "askopenfilename", return_value=str(path)):
            self.mod.ListApp.import_templates_file(self.app)
        return path

    def test_colliding_id_is_renamed_and_saved(self):
        path = self.run_import({"templates": [{"id": "doppelt", "title": "Neu", "items": ["Eins"]}]})
        ids = [t["id"] for t in self.app.templates]
        self.assertEqual(len(ids), 2)
        self.assertEqual(len(set(ids)), 2)
        self.assertEqual(self.app.templates[0]["title"], "Bestand")
        self.assertEqual(self.app.templates[1]["items"], ["Eins"])
        self.assertEqual(len(self.saved), 1)
        self.assertEqual(self.records, [("imported", str(path))])
        self.assertEqual(self.kinds(), ["info"])

    def test_failed_save_rolls_back_templates(self):
        self.app.save_templates = lambda: False
        self.run_import({"templates": [{"title": "A"}, {"title": "B"}]})
        self.assertEqual(self.app.templates, [{"id": "doppelt", "kind": "list", "title": "Bestand"}])
        self.assertEqual(self.kinds(), ["error"])
        self.assertEqual(self.records, [])

    def test_invalid_files_report_without_change(self):
        for payload in ("kein json", {"format_version": 99, "templates": []}, {"keine": "liste"}):
            with self.subTest(payload=payload):
                self.messages.clear()
                self.run_import(payload)
                self.assertEqual(len(self.app.templates), 1)
                self.assertEqual(self.kinds(), ["error"])
        self.assertEqual(self.saved, [])

    def test_cancelled_dialog_does_nothing(self):
        with mock.patch.object(self.mod.filedialog, "askopenfilename", return_value=""):
            self.mod.ListApp.import_templates_file(self.app)
        self.assertEqual((self.messages, self.saved), ([], []))


class ExportFolderAsTests(AppTestCase):
    def setUp(self):
        super().setUp()
        self.folder = {"id": "f", "title": "Projekt", "note": "Ordnernotiz"}
        self.lists = [
            {"id": "l1", "title": "Erste", "note": "Listennotiz",
             "items": [{"id": "i1", "text": "Aufgabe A", "done": False, "children": []}]},
            {"id": "l2", "title": "", "items": [{"id": "i2", "text": "Aufgabe B", "done": True, "children": []}]},
        ]
        self.app.get_folder = lambda folder_id: self.folder if folder_id == "f" else None
        self.app.get_folder_lists_recursive = lambda folder_id: self.lists

    def export(self, fmt, target):
        with mock.patch.object(self.mod.filedialog, "asksaveasfilename", return_value=str(target)) as dialog:
            result = self.mod.ListApp.export_folder_as(self.app, "f", fmt)
        self.assertEqual(result, "break")
        return dialog

    def test_markdown_contains_folder_lists_notes_and_tasks(self):
        target = self.root / "ordner.md"
        dialog = self.export("md", target)
        self.assertTrue(dialog.call_args.kwargs["initialfile"].endswith(".md"))
        text = target.read_text(encoding="utf-8")
        for part in ("# Projekt", "Ordnernotiz", "## Erste", "Listennotiz", "Aufgabe A", "Aufgabe B"):
            self.assertIn(part, text)
        self.assertLess(text.index("## Erste"), text.index("Aufgabe B"))
        self.assertEqual(self.kinds(), ["info"])

    def test_text_export_uses_txt_markers(self):
        target = self.root / "ordner.txt"
        self.export("txt", target)
        text = target.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("Projekt\n" + "=" * 12))
        self.assertIn("Aufgabe A", text)
        self.assertIn("Ordnernotiz", text)

    def test_unwritable_target_reports_error(self):
        self.export("md", self.root / "fehlt" / "ordner.md")
        self.assertEqual(self.kinds(), ["error"])

    def test_empty_or_unknown_folder_does_not_open_dialog(self):
        self.lists = []
        with mock.patch.object(self.mod.filedialog, "asksaveasfilename") as dialog:
            self.mod.ListApp.export_folder_as(self.app, "f")
            self.mod.ListApp.export_folder_as(self.app, "unbekannt")
        dialog.assert_not_called()
        self.assertEqual(self.kinds(), ["warning"])


class ImportTxtAsNewListsTests(AppTestCase):
    def setUp(self):
        super().setUp()
        self.app.lists = [{"id": "bestand", "title": "Bestand", "items": []}]
        self.app.undo_stack = ["alt"]
        self.app.dirty = False
        self.app._data_read_only = False
        self.app.view_mode = "list"
        self.app.app_title = "Meine Liste"
        self.app.labels = []
        self.app.active_folder_id = None
        self.app.refresh_data_lock = lambda: True
        self.app.prepare_inspector_switch = lambda: True
        self.app.sync_current_list_reference = lambda: None
        self.app.snapshot_undo = lambda trim=True: self.app.undo_stack.append({"checkpoint": True})
        self.app.new_list_object = lambda title, items, folder_id=None, note="": {
            "id": "neu-" + title, "title": title, "items": items, "folder_id": folder_id, "note": note}
        self.restored = []
        self.app.restore_import_checkpoint = lambda *args: self.restored.append(args)
        self.finished = []
        self.app.finish_import_ui = lambda steps: self.finished.append(steps)
        self.app.trim_undo_stack = lambda: None

    def run_import(self, contents, save=True):
        paths = []
        for index, content in enumerate(contents):
            path = self.root / f"liste{index}.txt"
            path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
            paths.append(str(path))
        self.app.save_items = lambda: save
        with mock.patch.object(self.mod.filedialog, "askopenfilenames", return_value=paths):
            return self.mod.ListApp.import_txt_as_new_lists(self.app)

    def test_successful_import_appends_lists_and_finishes(self):
        self.run_import(["Einkauf\n" + "=" * 12 + "\n\n1. Milch\n2. Brot\n"])
        self.assertEqual(len(self.app.lists), 2)
        neu = self.app.lists[-1]
        self.assertEqual(neu["title"], "Einkauf")
        self.assertEqual([item["text"] for item in neu["items"]], ["Milch", "Brot"])
        self.assertEqual(self.restored, [])
        self.assertEqual(len(self.finished), 1)

    def test_failed_save_restores_checkpoint_with_previous_undo_state(self):
        self.run_import(["Einkauf\n\n1. Milch\n"], save=False)
        self.assertEqual(len(self.restored), 1)
        checkpoint, undo_before, dirty_before = self.restored[0]
        self.assertEqual(checkpoint, {"checkpoint": True})
        self.assertEqual((undo_before, dirty_before), (("alt",), False))
        self.assertEqual(self.finished, [])

    def test_unreadable_file_restores_checkpoint_and_reports(self):
        self.run_import(["Gut\n\n1. A\n", b"\xff\xfe kaputt"])
        self.assertEqual(len(self.restored), 1)
        self.assertEqual(self.kinds(), ["error"])
        self.assertIn("liste1.txt", self.messages[0][2])
        self.assertEqual(len(self.app.lists), 1)

    def test_files_without_content_warn_and_restore(self):
        self.run_import(["\n\n"])
        self.assertEqual(len(self.restored), 1)
        self.assertEqual(self.kinds(), ["warning"])
        self.assertEqual(len(self.app.lists), 1)

    def test_read_only_or_lost_lock_does_not_open_dialog(self):
        for setup in (lambda: setattr(self.app, "_data_read_only", True),
                      lambda: setattr(self.app, "refresh_data_lock", lambda: False)):
            with self.subTest(setup=setup):
                setup()
                with mock.patch.object(self.mod.filedialog, "askopenfilenames") as dialog:
                    self.assertEqual(self.mod.ListApp.import_txt_as_new_lists(self.app), "break")
                dialog.assert_not_called()


if __name__ == "__main__":
    unittest.main()
