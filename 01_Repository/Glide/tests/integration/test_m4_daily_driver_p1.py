# SPDX-License-Identifier: MPL-2.0
"""M4-P1 Daily-Driver-Durchstich: M4.1 Startseite, M4.2 Projekte, M4.3 Navigation."""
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


def test_m4_1_startseite_capture_tiles_toggle_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        today = date.today().isoformat()
        target_list = app.new_list_object("M4 Start Ziel", list_id="m4-home-list")
        app.lists = [target_list]
        app.folders, app.labels, app.trash = [], [], []
        app.active_list_id = target_list["id"]
        app.items = target_list["items"]
        app.settings["home_tile_order"] = ["today", "focus"]
        app.settings["home_tiles_hidden"] = ["recent", "gallery"]
        assert app.save_settings()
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
            entries[0].insert(0, "M4 Startaufgabe")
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
        app.set_home_view()
        _settle(root, errors)
        assert app.toggle_item_done_anywhere(created_id)
        _settle(root, errors)
        assert app.save_items()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        app2.set_home_view()
        _settle(root2, errors)
        assert app2.settings.get("home_tile_order")[:2] == ["today", "focus"], app2.settings.get("home_tile_order")
        assert set(["recent", "gallery"]).issubset(set(app2.settings.get("home_tiles_hidden", [])))
        found2 = app2.find_item_in_lists(created_id)
        assert found2 is not None, f"{created_id} nach Neustart nicht gefunden"
        item2 = found2[0]
        assert item2["text"] == "M4 Startaufgabe"
        assert item2.get("planned_date") == today
        assert item2.get("done") is True
        assert item2.get("done_at")
    finally:
        _close_app(root2, app2)


def test_m4_2_projekte_dashboard_importance_navigation_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        today = date.today().isoformat()
        folder = app.new_folder_object("M4 Projektordner", folder_id="m4-proj-folder")
        sub = app.new_folder_object("M4 Unterordner", folder_id="m4-proj-sub", parent_id=folder["id"])
        proj_list = app.new_list_object("M4 Projektliste", list_id="m4-proj-list", folder_id=sub["id"])
        page = app.new_list_object("M4 Projektseite", list_id="m4-proj-page", folder_id=folder["id"], list_kind="page")
        t_low = app.new_item("Aa Erste Aufgabe niedrig", item_id="m4-proj-low", due=today, importance=1)
        t_high = app.new_item("Zz Zweite Aufgabe hoch", item_id="m4-proj-high", due=today, importance=3)
        proj_list["items"] = [t_low, t_high]
        app.folders = [folder, sub]
        app.lists = [proj_list, page]
        app.active_list_id = proj_list["id"]
        app.items = proj_list["items"]
        assert app.save_items()

        dash = app.show_project_dashboard()
        _settle(root, errors)
        last = app._project_dashboard_last
        assert last["importance"].get("high") == 1 and last["importance"].get("low") == 1, last["importance"]
        assert last["knowledge_totals"]["pages"] >= 1
        proj_entry = next(p for p in last["projects"] if p["id"] == folder["id"])
        assert proj_entry["next_action"]["id"] == "m4-proj-high", proj_entry

        assert app.open_project_from_dashboard(folder["id"])
        _settle(root, errors)
        assert app.active_folder_id == folder["id"]
        assert app.view_mode == "folder"

        folder["title"] = "M4 Projektordner Aktualisiert"
        assert app.save_items()
        if dash.winfo_exists():
            dash.destroy()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        dash2 = app2.show_project_dashboard()
        _settle(root2, errors)
        last2 = app2._project_dashboard_last
        assert last2["importance"].get("high") == 1 and last2["importance"].get("low") == 1, last2["importance"]
        proj2 = next((p for p in last2["projects"] if p["id"] == "m4-proj-folder"), None)
        assert proj2 is not None and proj2["title"] == "M4 Projektordner Aktualisiert"
        assert proj2["next_action"]["id"] == "m4-proj-high"
        assert app2.open_project_from_dashboard("m4-proj-folder")
        _settle(root2, errors)
        assert app2.active_folder_id == "m4-proj-folder"
        if dash2.winfo_exists():
            dash2.destroy()
    finally:
        _close_app(root2, app2)


def test_m4_3_navigation_sidebar_narrow_views_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        lst = app.new_list_object("M4 Navigationsliste", list_id="m4-nav-list")
        app.lists = [lst]
        app.folders = []
        assert app.save_items()

        # Echter D113-Produktpfad fuer schmale Seitenleiste
        if not app.sidebar_narrow():
            app.toggle_sidebar_narrow()
            _settle(root, errors)
        assert app.sidebar_narrow() is True

        app.set_home_view()
        _settle(root, errors)
        assert app.view_mode == app.HOME_VIEW

        app.set_active_list(lst["id"])
        app.workspace.set_mode("list")
        app.refresh_tree()
        _settle(root, errors)
        assert app.active_list_id == lst["id"]

        app.set_plan_day_view()
        _settle(root, errors)
        assert app.view_mode == app.PLAN_DAY_VIEW
        assert app.save_settings()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        assert app2.settings.get("sidebar_visible") is True
        assert app2.settings.get("sidebar_narrow") is True
        assert app2.sidebar_narrow() is True
        assert any(l["id"] == "m4-nav-list" for l in app2.lists)
        app2.set_active_list("m4-nav-list")
        app2.workspace.set_mode("list")
        app2.refresh_tree()
        _settle(root2, errors)
        assert app2.active_list_id == "m4-nav-list"
    finally:
        _close_app(root2, app2)


def main():
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["GLIDE_TEST_MODE"] = "1"
    for fn in (
        test_m4_1_startseite_capture_tiles_toggle_restart,
        test_m4_2_projekte_dashboard_importance_navigation_restart,
        test_m4_3_navigation_sidebar_narrow_views_restart,
    ):
        with tempfile.TemporaryDirectory(prefix="glide-m4-p1-", dir=r"E:\dev\tmp") as tmpdir:
            os.environ["GLIDE_DATA_DIR"] = tmpdir
            mod = _load_app_module()
            fn(mod, tmpdir)
            print(f"PASS: {fn.__name__}")


if __name__ == "__main__":
    main()
