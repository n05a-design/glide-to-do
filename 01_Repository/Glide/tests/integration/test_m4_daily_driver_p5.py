# SPDX-License-Identifier: MPL-2.0
"""M4-P5 Daily-Driver-Durchstich: M4.12 Ansichtsfortsetzung, M4.13 Einstellungen & Übergreifend."""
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
    loader = importlib.machinery.SourceFileLoader("glide_m4_p5", str(APP_PATH))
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


def test_m4_12_view_continuation_page_and_anchor_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        lines = []
        spans = []

        def add_line(txt, tag=None):
            start = sum(len(l) + 1 for l in lines)
            lines.append(txt)
            if tag:
                spans.append({"tag": tag, "start": start, "end": start + len(txt)})

        add_line("Kapitel 1", "h1")
        for i in range(25):
            add_line(f"Absatz eins Zeile {i}")
        add_line("Kapitel 2", "h1")
        for i in range(25):
            add_line(f"Absatz zwei Zeile {i}")
        add_line("Kapitel 3", "h1")
        k3_line_no = len(lines) + 2
        for i in range(25):
            add_line(f"Absatz drei Zeile {i}")

        doc = {"text": "\n".join(lines), "spans": spans, "links": {}}
        page = app.new_list_object("M4 Lange Seite", list_id="m4-long-page", list_kind="page", rich_note=doc)
        app.lists = [page]
        assert app.save_items()

        app.set_active_list(page["id"])
        _settle(root, errors, 0.35)
        editor = app.rich_note_editor
        assert editor is not None and editor.winfo_exists()

        # Cursor und Sichtbereich in Kapitel 3 setzen und Position merken
        editor.text.mark_set("insert", f"{k3_line_no}.5")
        editor.text.see(f"{k3_line_no}.5")
        _settle(root, errors)
        app.remember_editor_position(editor)
        assert app.flush_view_positions()
        assert Path(app.view_positions_path()).is_file()
        expected_offset = editor.offset(editor.text.index("insert"))
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        app2.set_active_list("m4-long-page")
        _settle(root2, errors, 0.35)
        editor2 = app2.rich_note_editor
        assert app2.restore_editor_position(editor2)
        restored_offset = editor2.offset(editor2.text.index("insert"))
        assert restored_offset == expected_offset, (restored_offset, expected_offset)
    finally:
        _close_app(root2, app2)


def test_m4_13_settings_and_cross_workspace_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        today = date.today().isoformat()
        folder = app.new_folder_object("M4 Cross Projekt", folder_id="m4-cross-folder")
        lst = app.new_list_object("M4 Cross Aufgaben", list_id="m4-cross-list", folder_id=folder["id"])
        lst["items"] = [app.new_item("Cross Aufgabe", item_id="m4-cross-task", due=today, importance=3)]
        page = app.new_list_object("M4 Cross Seite", list_id="m4-cross-page", folder_id=folder["id"], list_kind="page",
                                   rich_note={"text": "Verknuepfter Projektinhalt", "spans": [], "links": {}})
        app.folders = [folder]
        app.lists = [lst, page]
        app.active_list_id = lst["id"]
        app.items = lst["items"]
        assert app.save_items()

        # 1) Ungespeicherter Abbruch im echten Einstellungsdialog verwirft Entwurf
        orig_profile = app.settings.get("profile_name", "")
        original_modal = app.run_modal

        def cancel_edit(dialog, parent=None):
            try:
                view = dialog.settings_view
                view.select("general")
                view.controls["profile_name"].variable.set("Verworfenes Profil")
                dialog.update()
                dialog.event_generate("<Escape>")
                dialog.update()
            finally:
                if dialog.winfo_exists():
                    dialog.destroy()

        app.run_modal = cancel_edit
        try:
            app.show_settings_dialog()
        finally:
            app.run_modal = original_modal
        assert app.settings.get("profile_name", "") == orig_profile

        # 2) Echte Einstellungsuebernahme (Profilname, Schriftgroesse, Sprache, Design)
        def apply_settings(dialog, parent=None):
            try:
                view = dialog.settings_view
                vals = view.draft.values()
                view.select("general")
                view.controls["profile_name"].variable.set("M4 Daily Driver")
                if "language" in vals:
                    view.draft.set("language", "en")
                view.select("appearance")
                if "ui_font_size" in vals:
                    view.draft.set("ui_font_size", "gross")
                if "design" in vals:
                    view.draft.set("design", "dark")
                ok, errs = view.save()
                assert ok, errs
                if dialog.winfo_exists():
                    dialog.update()
                    dialog.event_generate("<Escape>")
                    if dialog.winfo_exists():
                        dialog.update()
            finally:
                if dialog.winfo_exists():
                    dialog.destroy()

        # Der verzögerte Sprachhinweis würde ohne Bediener in wait_window warten.
        notices = []
        app.show_info = lambda title, message, **kwargs: notices.append((title, message))
        app.run_modal = apply_settings
        try:
            app.show_settings_dialog()
        finally:
            app.run_modal = original_modal
        _settle(root, errors)
        assert notices == [(
            mod.glide_i18n.t("ui.settings.language_changed", ""),
            mod.glide_i18n.t("ui.settings.language_restart_hint", ""),
        )], notices
        assert app.settings["profile_name"] == "M4 Daily Driver"
        assert app.settings["language"] == "en"
        assert app.settings["ui_font_size"] == "gross"
        assert app.settings["design"] == "dark"

        # Arbeitsbereichsuebergreifend: Startseite -> Projektuebersicht -> Seite
        app.set_home_view()
        _settle(root, errors)
        dash = app.show_project_dashboard()
        _settle(root, errors)
        assert app._project_dashboard_last["importance"].get("high") == 1, app._project_dashboard_last
        if dash.winfo_exists():
            dash.destroy()
        app.set_active_list(page["id"])
        _settle(root, errors)
    finally:
        _close_app(root, app)

    # Sauberer Neustart prueft Persistenz der Einstellungen und Arbeitsbereiche
    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        assert app2.settings.get("profile_name") == "M4 Daily Driver"
        assert app2.settings.get("language") == "en"
        assert app2.settings.get("ui_font_size") == "gross"
        assert app2.settings.get("design") == "dark"
        # Rueckwechsel auf Deutsch ohne Fehler
        app2.settings["language"] = "de"
        mod.glide_i18n.set_language("de")
        assert app2.save_settings()
        app2.set_home_view()
        _settle(root2, errors)
    finally:
        _close_app(root2, app2)


def main():
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["GLIDE_TEST_MODE"] = "1"
    for fn in (
        test_m4_12_view_continuation_page_and_anchor_restart,
        test_m4_13_settings_and_cross_workspace_restart,
    ):
        with tempfile.TemporaryDirectory(prefix="glide-m4-p5-") as tmpdir:
            os.environ["GLIDE_DATA_DIR"] = tmpdir
            mod = _load_app_module()
            fn(mod, tmpdir)
            print(f"PASS: {fn.__name__}")


if __name__ == "__main__":
    main()
