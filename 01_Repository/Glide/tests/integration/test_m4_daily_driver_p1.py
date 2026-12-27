# SPDX-License-Identifier: MPL-2.0
"""M4-P1 Daily-Driver-Durchstich: M4.1 Start/Home, M4.2 Projekte, M4.3 Navigation, M4.4 Aufgaben."""
from datetime import date
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parents[2]
APP_PATH = REPO / "src/glide/app.pyw"
sys.path.insert(0, str(APP_PATH.parent))


def _load_app_module():
    loader = importlib.machinery.SourceFileLoader("glide_m4_p1", str(APP_PATH))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    return mod


def _open_app(mod, errors):
    root = mod.tk.Tk()
    root.geometry("1280x840+20+20")
    root.report_callback_exception = lambda *_exc: errors.append(repr(_exc[1]))
    app = mod.ListApp(root)
    app.show_error = lambda *a, **k: errors.append(f"show_error:{a!r}")
    app.show_warning = lambda *a, **k: errors.append(f"show_warning:{a!r}")
    app.settings["release_notes_seen"] = mod.APP_VERSION
    return root, app


def _settle(root, errors, seconds=0.2):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        root.update()
        time.sleep(0.01)
    assert not errors, errors


def _close_app(root, app):
    try:
        app.save_items()
    except Exception:
        pass
    if hasattr(app, "on_close"):
        try:
            app.on_close()
            return
        except Exception:
            pass
    try:
        root.destroy()
    except Exception:
        pass


def test_m4_1_start_home_create_edit_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        today = date.today().isoformat()
        target_list = app.new_list_object("M4 Start Ziel", list_id="m4-home-list")
        app.lists = [target_list]
        app.folders, app.labels, app.trash = [], [], []
        app.active_list_id = target_list["id"]
        app.items = target_list["items"]
        assert app.save_items()
        app.set_home_view()
        _settle(root, errors)

        original_modal = app.run_modal

        def fill_and_submit(dialog, parent=None):
            entries = []
            buttons = []
            stack = [dialog]
            while stack:
                w = stack.pop(0)
                if isinstance(w, mod.tk.Entry):
                    entries.append(w)
                if isinstance(w, mod.RoundedButton):
                    buttons.append(w)
                stack.extend(w.winfo_children())
            assert entries, "Startseite: Eingabefeld im Schnellerfassungs-Dialog fehlt"
            entries[0].focus_force()
            entries[0].delete(0, "end")
            entries[0].insert(0, f"M4 Startaufgabe {today}")
            dialog.update_idletasks()
            confirm_btn = next(
                (b for b in buttons if getattr(b, "text", "") in ("Erfassen", "Capture")),
                buttons[0] if buttons else None,
            )
            assert confirm_btn is not None and confirm_btn.command is not None
            confirm_btn.command()
            _settle(root, errors, 0.1)
            if dialog.winfo_exists():
                dialog.destroy()

        app.run_modal = fill_and_submit
        try:
            app.show_quick_capture()
        finally:
            app.run_modal = original_modal
        _settle(root, errors)
        created = [
            it
            for lst in app.lists
            for it in lst.get("items", [])
            if "M4 Startaufgabe" in it.get("text", "")
        ]
        assert len(created) == 1, app.lists
        created_id = created[0]["id"]
        created[0]["planned_date"] = today
        assert app.save_items()
    finally:
        _close_app(root, app)

    # Sauberer Neustart in neuer Instanz auf demselben GLIDE_DATA_DIR
    root2, app2 = _open_app(mod, errors)
    try:
        app2.set_home_view()
        _settle(root2, errors)
        item2 = next(
            (
                it
                for lst in app2.lists
                for it in lst.get("items", [])
                if it["id"] == created_id
            ),
            None,
        )
        assert item2 is not None and "M4 Startaufgabe" in item2["text"], (created_id, app2.lists)
        assert item2.get("planned_date") == today, item2
    finally:
        _close_app(root2, app2)


def test_m4_2_projects_folder_list_edit_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        folder = app.new_folder_object("M4 Projektordner", folder_id="m4-proj-folder")
        proj_list = app.new_list_object("M4 Projektliste", list_id="m4-proj-list", folder_id=folder["id"])
        t1 = app.new_item("Meilenstein A", item_id="m4-proj-t1")
        t2 = app.new_item("Meilenstein B", item_id="m4-proj-t2")
        t2["done"] = True
        proj_list["items"] = [t1, t2]
        app.folders = [folder]
        app.lists = [proj_list]
        app.active_list_id = proj_list["id"]
        app.items = proj_list["items"]
        # Umbenennen
        folder["title"] = "M4 Projektordner Aktualisiert"
        assert app.save_items()
        _settle(root, errors)
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        rf = next((f for f in app2.folders if f["id"] == "m4-proj-folder"), None)
        rl = next((l for l in app2.lists if l["id"] == "m4-proj-list"), None)
        assert rf is not None and rf["title"] == "M4 Projektordner Aktualisiert"
        assert rl is not None and rl.get("folder_id") == "m4-proj-folder"
        assert [it["id"] for it in rl["items"]] == ["m4-proj-t1", "m4-proj-t2"]
        assert rl["items"][1]["done"] is True
    finally:
        _close_app(root2, app2)


def test_m4_3_navigation_and_sidebar_mode_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        lst = app.new_list_object("M4 Navigationsliste", list_id="m4-nav-list")
        app.lists = [lst]
        app.folders = []
        app.set_active_list(lst["id"])
        app.workspace.set_mode("list")
        app.refresh_tree()
        _settle(root, errors)
        assert app.active_list_id == lst["id"]
        # Seitenleiste auf kompakt umschalten (D113)
        if hasattr(app, "set_sidebar_mode"):
            app.set_sidebar_mode("compact")
        else:
            app.settings["sidebar_mode"] = "compact"
        assert app.save_items()
        _settle(root, errors)
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        assert app2.settings.get("sidebar_mode") == "compact"
        assert any(l["id"] == "m4-nav-list" for l in app2.lists)
    finally:
        _close_app(root2, app2)


def test_m4_4_tasks_fields_undo_redo_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        today = date.today().isoformat()
        lst = app.new_list_object("M4 Aufgaben", list_id="m4-task-list")
        task = app.new_item(
            "M4 Kernaufgabe",
            item_id="m4-task-1",
            due=today,
            planned_date=today,
            estimated_minutes=45,
            importance=3,
            description="Wichtige Detailnotiz",
        )
        lst["items"] = [task]
        app.lists = [lst]
        app.folders = []
        app.active_list_id = lst["id"]
        app.items = lst["items"]
        app.clear_render_cache()
        assert app.save_items()
        app.workspace.set_mode("list")
        app.refresh_tree()
        _settle(root, errors)

        # Erledigt setzen mit Undo/Redo-Pruefung
        assert app.toggle_item_done_anywhere("m4-task-1")
        _settle(root, errors)
        assert app.find_item_in_lists("m4-task-1")[0]["done"] is True
        app.undo_last_change()
        _settle(root, errors)
        assert app.find_item_in_lists("m4-task-1")[0]["done"] is False
        app.redo_last_change()
        _settle(root, errors)
        assert app.find_item_in_lists("m4-task-1")[0]["done"] is True
        assert app.save_items()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        rl = next(l for l in app2.lists if l["id"] == "m4-task-list")
        t2 = rl["items"][0]
        assert t2["text"] == "M4 Kernaufgabe"
        assert t2["due"] == today
        assert t2["planned_date"] == today
        assert t2["estimated_minutes"] == 45
        assert t2["importance"] == 3
        assert t2["description"] == "Wichtige Detailnotiz"
        assert t2["done"] is True
    finally:
        _close_app(root2, app2)


def main():
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["GLIDE_TEST_MODE"] = "1"
    for fn in (
        test_m4_1_start_home_create_edit_restart,
        test_m4_2_projects_folder_list_edit_restart,
        test_m4_3_navigation_and_sidebar_mode_restart,
        test_m4_4_tasks_fields_undo_redo_restart,
    ):
        with tempfile.TemporaryDirectory(prefix="glide-m4-p1-") as tmpdir:
            os.environ["GLIDE_DATA_DIR"] = tmpdir
            mod = _load_app_module()
            fn(mod, tmpdir)
            print(f"PASS: {fn.__name__}")


if __name__ == "__main__":
    main()
