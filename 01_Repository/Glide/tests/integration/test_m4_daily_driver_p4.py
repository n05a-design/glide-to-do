# SPDX-License-Identifier: MPL-2.0
"""M4-P4 Daily-Driver-Durchstich: M4.10 Visuelle Arbeitsbereiche, M4.11 Pixel-Werkstatt."""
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
    loader = importlib.machinery.SourceFileLoader("glide_m4_p4", str(APP_PATH))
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


def _settle(root, errors, seconds=0.25):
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


def test_m4_10_visual_workspaces_pinboard_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        item = app.new_item("Pinnwand-Aufgabe", item_id="m4-board-task")
        entry = app.new_list_object("M4 Pinnwand Projekt", [item], list_id="m4-board-list")
        page = app.new_list_object(
            "M4 Pinnwand Seite",
            [app.new_item("Offen", item_id="m4-board-ptask")],
            list_id="m4-board-page",
            list_kind="page",
            rich_note={"text": "Pinnwand-Kontextabsatz.", "spans": [], "links": {}},
        )
        gallery = app.new_list_object("M4 Galerie", [], list_id="m4-board-gallery", list_kind="gallery")
        app.lists = [entry, page, gallery]
        app.active_list_id = entry["id"]
        app.items = entry["items"]
        assert app.save_items()
        app.set_active_list(entry["id"])
        _settle(root, errors)

        view = app.workspace
        assert item["id"] in view.valid_items(view.context()), (view.context(), entry["items"], view.valid_items(view.context()))
        page_card_id = "page:" + page["id"]
        app.pin_page_on_board(page["id"])
        _settle(root, errors)
        assert page_card_id in view.card_ids, (view.card_ids, view.context())

        view.pin([item["id"]])
        _settle(root, errors)
        assert item["id"] in view.card_ids, (view.card_ids, view.context())
        view.toggle_connection(page_card_id, item["id"])
        _settle(root, errors)
        assert view.connections(), (view.card_ids, view.board())

        view.selected_id = page_card_id
        view.selected_ids = [page_card_id]
        view.move_card(1, 0)
        _settle(root, errors)
        board_before_restart = view.board()
        assert page_card_id in [c["item_id"] for c in board_before_restart.get("cards", [])]
        assert app.save_items()
        assert app.save_settings()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        app2.set_active_list("m4-board-list")
        app2.workspace.set_mode("board")
        _settle(root2, errors, 0.3)
        view2 = app2.workspace
        page_card_id = "page:m4-board-page"
        assert page_card_id in view2.card_ids, view2.card_ids
        assert "m4-board-task" in view2.card_ids, view2.card_ids
        assert view2.connections(), "Verbindung nach Neustart verloren"
        view2.open_page_card(page_card_id)
        _settle(root2, errors)
        assert app2.active_list_id == "m4-board-page"
    finally:
        _close_app(root2, app2)


def test_m4_11_pixel_workshop_draw_and_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        created = app.create_new_drawing(size=16)
        drawing_id = created if isinstance(created, str) else created["id"]
        app.set_active_list(drawing_id)
        _settle(root, errors, 0.3)
        ed = app.current_drawing_editor()
        assert ed is not None and ed.winfo_exists()

        ed.model.set_cell(2, 3, "#e63946")
        ed.model.set_cell(4, 5, "#457b9d")
        ed.mark_unsaved()
        ed.schedule_save()
        app.flush_drawing_editor()
        _settle(root, errors)
        assert app.save_items()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        app2.set_active_list(drawing_id)
        _settle(root2, errors, 0.3)
        ed2 = app2.current_drawing_editor()
        assert ed2 is not None
        assert (ed2.model.color_at(2, 3) or "").lower() == "#e63946", ed2.model.color_at(2, 3)
        assert (ed2.model.color_at(4, 5) or "").lower() == "#457b9d", ed2.model.color_at(4, 5)
    finally:
        _close_app(root2, app2)


def main():
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["GLIDE_TEST_MODE"] = "1"
    for fn in (
        test_m4_10_visual_workspaces_pinboard_restart,
        test_m4_11_pixel_workshop_draw_and_restart,
    ):
        with tempfile.TemporaryDirectory(prefix="glide-m4-p4-", dir=r"E:\dev\tmp") as tmpdir:
            os.environ["GLIDE_DATA_DIR"] = tmpdir
            mod = _load_app_module()
            fn(mod, tmpdir)
            print(f"PASS: {fn.__name__}")


if __name__ == "__main__":
    main()
