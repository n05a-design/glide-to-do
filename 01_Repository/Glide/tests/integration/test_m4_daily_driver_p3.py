# SPDX-License-Identifier: MPL-2.0
"""M4-P3 Daily-Driver-Durchstich: M4.7 Seiten, M4.8 Editor, M4.9 Suche."""
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parents[2]
APP_PATH = REPO / "src/glide/app.pyw"
sys.path.insert(0, str(APP_PATH.parent))
import chapters as glide_chapters  # noqa: E402


def _load_app_module():
    loader = importlib.machinery.SourceFileLoader("glide_m4_p3", str(APP_PATH))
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


def test_m4_7_seiten_chapters_and_note_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        book = app.new_folder_object("M4 Handbuch", folder_id="m4-book", folder_kind="library")
        text = "Kapitel Eins\nEinleitung\nUnterkapitel Zwei\nDetails"
        doc = {
            "text": text,
            "spans": [
                {"tag": "h1", "start": 0, "end": 12},
                {"tag": "h2", "start": 24, "end": 41},
            ],
            "links": {},
        }
        page = app.new_list_object("M4 Wissensseite", list_id="m4-page-1", folder_id=book["id"], list_kind="page", rich_note=doc)
        note = app.new_list_object("M4 Notiz", list_id="m4-note-1", list_kind="note",
                                   rich_note={"text": "Kurze Notiz", "spans": [], "links": {}})
        app.folders = [book]
        app.lists = [page, note]
        assert app.save_items()

        app.set_active_list(page["id"])
        _settle(root, errors, 0.35)
        editor = app.rich_note_editor
        assert editor is not None and editor.winfo_exists()
        assert "Kapitel Eins" in editor.text.get("1.0", "end-1c")

        # Echte Eingabe im Seiten-Editor + Kapitelpruefung
        editor.text.focus_force()
        editor.text.insert("end", "\nErgaenzter Absatz")
        _settle(root, errors)
        app.set_active_list(note["id"])
        _settle(root, errors, 0.35)

        outline = glide_chapters.outline(page["rich_note"])
        assert [c.title for c in outline] == ["Kapitel Eins", "Unterkapitel Zwei"]
        assert all(c.anchor for c in outline)
        anchors_before = [c.anchor for c in outline]
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        app2.set_active_list("m4-page-1")
        _settle(root2, errors, 0.35)
        page2 = app2.page_entry("m4-page-1")
        assert page2 is not None and page2.get("folder_id") == "m4-book"
        assert "Ergaenzter Absatz" in app2.rich_note_editor.text.get("1.0", "end-1c")
        outline2 = glide_chapters.outline(page2["rich_note"])
        assert [c.anchor for c in outline2] == anchors_before
    finally:
        _close_app(root2, app2)


def test_m4_8_editor_unsaved_switch_and_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        page = app.new_list_object("M4 Flush Seite", list_id="m4-flush-page", list_kind="page",
                                   rich_note={"text": "Starttext", "spans": [], "links": {}})
        drawing = app.new_list_object("M4 Flush Zeichnung", list_id="m4-flush-draw", list_kind="drawing")
        tasks = app.new_list_object("M4 Zielaufgaben", list_id="m4-flush-tasks")
        app.lists = [page, drawing, tasks]
        assert app.save_items()

        # Ungespeicherte Seitenaenderung + direkter Listenwechsel muss flushen
        app.set_active_list(page["id"])
        _settle(root, errors, 0.3)
        app.rich_note_editor.text.insert("end", "\nVor Wechsel geschrieben")
        app.set_active_list(tasks["id"])
        _settle(root, errors, 0.3)
        assert "Vor Wechsel geschrieben" in app.page_entry(page["id"])["rich_note"]["text"]

        # Ungespeicherte Pixel + direkter Wechsel muss atomar auf Platte stehen
        app.set_active_list(drawing["id"])
        _settle(root, errors, 0.3)
        ed = app.current_drawing_editor()
        assert ed is not None
        ed.model.set_cell(1, 2, "#225588")
        ed.mark_unsaved()
        ed.schedule_save()
        app.set_active_list(tasks["id"])
        _settle(root, errors, 0.3)
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        p2 = app2.page_entry("m4-flush-page")
        assert "Vor Wechsel geschrieben" in p2["rich_note"]["text"]
        d2 = next(l for l in app2.lists if l["id"] == "m4-flush-draw")
        model2 = mod.glide_drawing.DrawingModel.from_document(d2["drawing"])
        assert model2.color_at(1, 2) == "#225588"
    finally:
        _close_app(root2, app2)


def test_m4_9_suche_umlauts_chapters_jump_restart(mod, data_dir):
    errors = []
    root, app = _open_app(mod, errors)
    try:
        page = app.new_list_object(
            "Quartalsanalyse",
            list_id="m4-search-page",
            list_kind="page",
            rich_note={
                "text": "Projektübersicht\nMaßnahmen für Übergabe",
                "spans": [{"tag": "h1", "start": 0, "end": 16}],
                "links": {},
            },
        )
        note = app.new_list_object(
            "Wegbeschreibung",
            list_id="m4-search-note",
            list_kind="note",
            rich_note={"text": "Straße am Bahnhof", "spans": [], "links": {}},
        )
        tasks = app.new_list_object("Einkauf", list_id="m4-search-tasks")
        t_item = app.new_item("Vertrag", item_id="m4-search-item", description="Lieferkonditionen prüfen")
        tasks["items"] = [t_item]
        arch = app.new_list_object("Altbericht", list_id="m4-search-arch", list_kind="page", archived=True,
                                   rich_note={"text": "Altmaßnahmen", "spans": [], "links": {}})
        app.lists = [page, note, tasks, arch]
        assert app.save_items()

        hits_u = app.quick_open_results("massnahmen")
        assert any(h["target"] == ("list", page["id"]) for h in hits_u), hits_u
        hits_s = app.quick_open_results("strasse")
        assert any(h["target"] == ("list", note["id"]) for h in hits_s), hits_s
        hits_c = app.quick_open_results("projektuebersicht")
        assert any(h["target"][0] == "chapter" and page["id"] in h["target"] for h in hits_c), hits_c
        hits_i = app.quick_open_results("lieferkonditionen")
        item_hit = next(h for h in hits_i if h["target"] == ("item", tasks["id"], t_item["id"]))

        # Treffer direkt oeffnen + Inhalt fuer Neustart-Suchprobe erweitern
        app.open_quick_result(item_hit)
        _settle(root, errors)
        assert app.active_list_id == tasks["id"]
        note["rich_note"]["text"] += "\nNeues Suchwort Signalprobe"
        assert app.save_items()
    finally:
        _close_app(root, app)

    root2, app2 = _open_app(mod, errors)
    try:
        _settle(root2, errors)
        hits_new = app2.quick_open_results("signalprobe")
        assert any(h["target"] == ("list", "m4-search-note") for h in hits_new), hits_new
    finally:
        _close_app(root2, app2)


def main():
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["GLIDE_TEST_MODE"] = "1"
    for fn in (
        test_m4_7_seiten_chapters_and_note_restart,
        test_m4_8_editor_unsaved_switch_and_restart,
        test_m4_9_suche_umlauts_chapters_jump_restart,
    ):
        with tempfile.TemporaryDirectory(prefix="glide-m4-p3-", dir=r"E:\dev\tmp") as tmpdir:
            os.environ["GLIDE_DATA_DIR"] = tmpdir
            mod = _load_app_module()
            fn(mod, tmpdir)
            print(f"PASS: {fn.__name__}")


if __name__ == "__main__":
    main()
