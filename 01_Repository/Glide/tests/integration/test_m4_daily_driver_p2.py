# SPDX-License-Identifier: MPL-2.0
"""M4-P2 Daily-Driver-Durchstich: M4.4 Aufgaben, M4.5 Heute, M4.6 Kalender."""
from datetime import date, timedelta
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
    loader = importlib.machinery.SourceFileLoader("glide_m4_p2", str(APP_PATH))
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


def test_m4_4_aufgaben_full_fields_undo_redo_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        today = date.today().isoformat()
        lbl = {"id": "m4-lbl-1", "name": "M4-Label", "color": "#4f6d9a"}
        app.labels = [lbl]
        lst = app.new_list_object("M4 Aufgaben", list_id="m4-task-list")
        task = app.new_item(
            "M4 Kernaufgabe",
            item_id="m4-task-1",
            due=today,
            planned_date=today,
            estimated_minutes=45,
            importance=3,
            description="Wichtige Detailnotiz",
            labels=[lbl["id"]],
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

        assert app.toggle_item_done_anywhere("m4-task-1")
        _settle(root, errors)
        item_done = app.find_item_in_lists("m4-task-1")[0]
        assert item_done["done"] is True and item_done.get("done_at")

        app.undo_last_change()
        _settle(root, errors)
        item_undone = app.find_item_in_lists("m4-task-1")[0]
        assert item_undone["done"] is False and not item_undone.get("done_at")

        app.redo_last_change()
        _settle(root, errors)
        item_redone = app.find_item_in_lists("m4-task-1")[0]
        assert item_redone["done"] is True and item_redone.get("done_at")
        assert app.save_items()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        t2 = app2.find_item_in_lists("m4-task-1")[0]
        assert t2["text"] == "M4 Kernaufgabe"
        assert t2["due"] == today
        assert t2["planned_date"] == today
        assert t2["estimated_minutes"] == 45
        assert t2["importance"] == 3
        assert t2["description"] == "Wichtige Detailnotiz"
        assert t2["labels"] == [lbl["id"]]
        assert t2["done"] is True and t2.get("done_at")
    finally:
        _close_app(root2, app2)


def test_m4_5_heute_plan_reschedule_undo_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        today = date.today()
        today_iso = today.isoformat()
        tomorrow_iso = (today + timedelta(days=1)).isoformat()
        overdue_iso = (today - timedelta(days=2)).isoformat()

        lst = app.new_list_object("M4 Heute Liste", list_id="m4-heute-list")
        t_plan = app.new_item("Heute geplant", item_id="m4-h-plan", due=today_iso, planned_date=today_iso, estimated_minutes=60)
        t_over = app.new_item("Ueberfaellig", item_id="m4-h-over", due=overdue_iso)
        lst["items"] = [t_plan, t_over]
        app.lists = [lst]
        app.folders = []
        app.active_list_id = lst["id"]
        app.items = lst["items"]
        assert app.save_items()

        app.set_plan_day_view()
        _settle(root, errors)
        assert app.view_mode == app.PLAN_DAY_VIEW

        # Umplanen auf morgen unter Erhalt der urspruenglichen Faelligkeit (today_iso)
        assert app.calendar_plan_selection(["m4-h-plan"], tomorrow_iso)
        _settle(root, errors)
        assert app.find_item_in_lists("m4-h-plan")[0]["planned_date"] == tomorrow_iso
        assert app.find_item_in_lists("m4-h-plan")[0]["due"] == today_iso

        app.undo_last_change()
        _settle(root, errors)
        assert app.find_item_in_lists("m4-h-plan")[0]["planned_date"] == today_iso

        app.redo_last_change()
        _settle(root, errors)
        assert app.find_item_in_lists("m4-h-plan")[0]["planned_date"] == tomorrow_iso
        assert app.save_items()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        app2.set_plan_day_view()
        _settle(root2, errors)
        t_p2 = app2.find_item_in_lists("m4-h-plan")[0]
        t_o2 = app2.find_item_in_lists("m4-h-over")[0]
        assert t_p2["planned_date"] == tomorrow_iso
        assert t_p2["due"] == today_iso
        assert t_o2["due"] == overdue_iso and not t_o2.get("done")
    finally:
        _close_app(root2, app2)


def test_m4_6_kalender_view_week_review_reschedule_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        today = date.today()
        day_a = (today + timedelta(days=1)).isoformat()
        day_b = (today + timedelta(days=3)).isoformat()

        lst = app.new_list_object("M4 Kalender Liste", list_id="m4-cal-list")
        t_cal = app.new_item("Kalendertermin", item_id="m4-cal-1", due=day_b, planned_date=day_a)
        lst["items"] = [t_cal]
        app.lists = [lst]
        app.folders = []
        app.active_list_id = lst["id"]
        app.items = lst["items"]
        assert app.save_items()

        app.open_calendar_view()
        _settle(root, errors)
        assert app.home_mode() == "calendar"
        app.calendar_choose_day(day_a)
        _settle(root, errors)
        assert app.calendar_plan_selection(["m4-cal-1"], day_b)
        _settle(root, errors)

        app.calendar_open_week_review()
        _settle(root, errors)
        assert app.home_mode() == "week_review"
        app.calendar_from_week_review()
        _settle(root, errors)
        assert app.home_mode() == "calendar"
        assert app.save_items()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        app2.open_calendar_view()
        _settle(root2, errors)
        assert app2.home_mode() == "calendar"
        t2 = app2.find_item_in_lists("m4-cal-1")[0]
        assert t2["planned_date"] == day_b
        assert t2["due"] == day_b
    finally:
        _close_app(root2, app2)


def main():
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["GLIDE_TEST_MODE"] = "1"
    for fn in (
        test_m4_4_aufgaben_full_fields_undo_redo_restart,
        test_m4_5_heute_plan_reschedule_undo_restart,
        test_m4_6_kalender_view_week_review_reschedule_restart,
    ):
        with tempfile.TemporaryDirectory(prefix="glide-m4-p2-", dir=r"E:\dev\tmp") as tmpdir:
            os.environ["GLIDE_DATA_DIR"] = tmpdir
            mod = _load_app_module()
            fn(mod, tmpdir)
            print(f"PASS: {fn.__name__}")


if __name__ == "__main__":
    main()
