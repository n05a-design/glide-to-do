# SPDX-License-Identifier: MPL-2.0
"""Knowledge Experience (P04/P06): Verknüpfungen, Editor, Live-Listen, Suche, Rücknavigation & Leistung.

Führt den vollständigen Wissensarbeitsablauf (Aufgabe -> Wissen -> Bearbeitung ->
Suche -> Navigation -> Rücknavigation -> Aufgabe) über echte Einstiege in einem
isolierten temporären GLIDE_DATA_DIR aus. Keine Berührung echter Nutzerdaten.
"""
from __future__ import annotations

import argparse
import copy
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import tracemalloc
import uuid

REPO = Path(__file__).resolve().parents[2]
DEFAULT_APP = REPO / "src/glide/app.pyw"


class FakeWidgetEvent:
    def __init__(self, widget):
        self.widget = widget
        self.state = 0


def load_app_module(app_path: Path):
    sys.path.insert(0, str(app_path.resolve().parent))
    loader = importlib.machinery.SourceFileLoader("glide_ke_test", str(app_path))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    mod.ListApp.system_is_dark = lambda self: False
    return mod


def pump(root, seconds=0.15):
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        root.update()
        time.sleep(0.01)


def start_app(mod, data_dir: str):
    os.environ["GLIDE_DATA_DIR"] = data_dir
    os.environ["GLIDE_TEST_MODE"] = "1"
    errors, warnings, infos = [], [], []
    root = mod.tk.Tk()
    root.geometry("1280x860+20+20")
    root.report_callback_exception = lambda *exc: errors.append(repr(exc[1]))
    app = mod.ListApp(root)
    app.show_error = lambda *a, **k: errors.append(("ERROR", a))
    app.show_warning = lambda *a, **k: warnings.append(("WARN", a))
    app.show_info = lambda *a, **k: infos.append(("INFO", a))
    pump(root, 0.2)
    return root, app, errors, warnings, infos


def stop_app(root, app):
    app.cancel_pending_callbacks()
    getattr(app, "finish_recovery_session", lambda: None)()
    app.release_data_lock()
    for job in root.tk.call("after", "info"):
        root.tk.call("after", "cancel", job)
    root.destroy()


def build_synthetic_dataset(mod, app):
    folder = app.new_folder_object("Wissensprojekt Atlas")
    target_folder = app.new_folder_object("Atlas Phase Zwei")
    app.folders.extend([folder, target_folder])

    task_list = app.new_list_object("Atlas Aufgaben", [], list_kind=app.LIST_KIND_TASKS, folder_id=folder["id"])
    t1 = app.new_item("Architektur-Überblick prüfen", description="Bezug auf Wissensseite und Kapitel Übergabe")
    t2 = app.new_item("Review knowledge search workflow", description="Verify DE/EN multi-word Umlaut Überprüfung")
    t3 = app.new_item("Notiz zur Rücknavigation abgleichen")
    task_list["items"] = [t1, t2, t3]

    page = app.new_list_object("Atlas Handbuch", [], list_kind=app.LIST_KIND_PAGE, folder_id=folder["id"])
    note = app.new_list_object("Atlas Feldnotiz", [], list_kind=app.LIST_KIND_NOTE, folder_id=folder["id"])
    app.lists.extend([task_list, page, note])

    p_text = (
        "Übersicht und Architektur\n"
        "Dieses Handbuch dokumentiert das Wissensprojekt Atlas mit Umlauten wie Überprüfung und Größenordnung.\n"
        "Kapitel Verknüpfungen\n"
        "Siehe Aufgabe Architektur-Überblick prüfen sowie Feldnotiz.\n"
        "• Aufzählungsblock zur Struktur\n"
        "CodeblockBeispiel\n"
        "Search & Retrieval Strategy\n"
        "Multi-word search covers Unicode, Umlaute, tasks, pages, notes, and chapters."
    )
    p_spans = [
        {"tag": "h1", "start": 0, "end": len("Übersicht und Architektur")},
        {"tag": "h2", "start": p_text.index("Kapitel Verknüpfungen"),
         "end": p_text.index("Kapitel Verknüpfungen") + len("Kapitel Verknüpfungen")},
        {"tag": "link:1", "start": p_text.index("Aufgabe Architektur-Überblick prüfen"),
         "end": p_text.index("Aufgabe Architektur-Überblick prüfen") + len("Aufgabe Architektur-Überblick prüfen")},
        {"tag": "link:2", "start": p_text.index("Feldnotiz"),
         "end": p_text.index("Feldnotiz") + len("Feldnotiz")},
        {"tag": "bullet", "start": p_text.index("• Aufzählungsblock zur Struktur"),
         "end": p_text.index("• Aufzählungsblock zur Struktur") + len("• Aufzählungsblock zur Struktur")},
        {"tag": "codeblock", "start": p_text.index("CodeblockBeispiel"),
         "end": p_text.index("CodeblockBeispiel") + len("CodeblockBeispiel")},
        {"tag": "h2", "start": p_text.index("Search & Retrieval Strategy"),
         "end": p_text.index("Search & Retrieval Strategy") + len("Search & Retrieval Strategy")},
    ]
    p_doc = {
        "text": p_text,
        "spans": p_spans,
        "links": {
            "link:1": mod.glide_objects.uri("item", t1["id"]),
            "link:2": mod.glide_objects.uri("list", note["id"]),
        },
    }
    p_doc, _ = mod.glide_chapters.ensure_anchors(p_doc)
    page["rich_note"] = p_doc
    page["live_lists"] = [mod.glide_objects.uri("list", task_list["id"])]

    n_text = "Beobachtungen zur Wissensarbeit\nRücknavigation von Suchtreffern prüfen (English keyword: backlink)."
    n_doc, _ = mod.glide_chapters.ensure_anchors({
        "text": n_text,
        "spans": [{"tag": "h1", "start": 0, "end": len("Beobachtungen zur Wissensarbeit")}],
        "links": {},
    })
    note["rich_note"] = n_doc

    ws = app.ai_workspace()
    ws.add_document(
        "Architektur-Leitfaden Spezifikation",
        {"id": uuid.uuid4().hex, "filename": "architektur-leitfaden.md", "sha256": "a" * 64, "size": 1234},
        project=folder["id"],
        category="spec",
        description="Wissensdokument für Projekt Atlas und Search Strategy",
    )
    app.save_ai_workspace()
    app.save_items()
    app.update_sidebar_list()
    return folder, target_folder, task_list, t1, t2, page, note


def verify_workflow(mod, data_dir: str):
    root, app, errors, warnings, infos = start_app(mod, data_dir)
    try:
        folder, target_folder, task_list, t1, t2, page, note = build_synthetic_dataset(mod, app)
        chaps = mod.glide_chapters.outline(page["rich_note"])
        assert len(chaps) == 3 and all(len(c.anchor) == 32 for c in chaps), chaps
        ch_uri = mod.glide_objects.chapter_uri(page["id"], chaps[1].anchor)

        # 1. Task -> Chapter link preserves anchor, caption & usage_locations
        assert app.change_object_reference(("item", t1["id"]), ch_uri) is True
        assert t1["references"] == [ch_uri], t1.get("references")
        idx, _, _ = app.object_graph()
        assert mod.glide_objects.reference_caption(ch_uri, idx, app.chapter_outline) == (
            "active", "Atlas Handbuch › Kapitel Verknüpfungen"
        )
        locs = mod.glide_objects.usage_locations(("list", page["id"]), app.lists, app.trash, app.folders)
        assert any(loc.kind == "reference" and loc.source == ("item", t1["id"]) for loc in locs)

        # 2. Task -> Linked Chapter -> Side view jump -> Note -> Main Back/Forward Navigation
        assert app.open_task_in_source_list(task_list["id"], t1["id"]) is True
        pump(root, 0.1)
        assert app.open_object_reference(ch_uri) is True
        pump(root, 0.15)
        assert app.active_list_id == page["id"]
        assert app._chapter_jump == (page["id"], chaps[1].anchor)

        assert app.open_object_reference(ch_uri, side=True) is True
        pump(root, 0.1)
        assert getattr(app, "_side_view", None) == {"kind": "list", "id": page["id"]}

        note_chaps = mod.glide_chapters.outline(note["rich_note"])
        assert app.open_object_reference(mod.glide_objects.uri("list", note["id"])) is True
        pump(root, 0.15)
        assert app.active_list_id == note["id"]

        # Back -> Chapter on Page -> Back -> Task t1
        app.navigate_main_history(-1)
        pump(root, 0.1)
        assert app.active_list_id == page["id"] and app._chapter_jump == (page["id"], chaps[1].anchor)
        app.navigate_main_history(-1)
        pump(root, 0.1)
        assert app.active_list_id == task_list["id"] and app.get_selected_item_id() == t1["id"]
        # Forward -> Chapter on Page
        app.navigate_main_history(1)
        pump(root, 0.1)
        assert app.active_list_id == page["id"]

        # Verify H-02r <Alt-Left> is preserved and Back/Forward shortcuts exist
        shortcuts = {seq for seq, _h, _p in app.keyboard_shortcuts()}
        assert "<Control-Alt-Left>" in shortcuts and "<Control-Alt-Right>" in shortcuts

        # 3. Embedded Live List + Page Editor Cmd/Ctrl+C/X/V/A/Delete (no false warning, no hidden items)
        ed = app.rich_note_editor
        assert ed is not None and ed.live_tree is not None
        live_rows = ed.live_tree.get_children()
        assert t1["id"] in live_rows
        ed.live_tree.selection_set(t1["id"])
        ed.live_tree.focus(t1["id"])
        ed.live_tree.focus_force()
        pump(root, 0.1)

        warnings.clear(); infos.clear()
        root.clipboard_clear(); root.clipboard_append("SHOULD_NOT_PASTE_AS_TASK")
        app.copy_selected_to_clipboard(FakeWidgetEvent(ed.live_tree))
        assert not warnings, f"Unexpected warning on live_tree copy: {warnings}"
        copied_live = root.clipboard_get()
        assert "Architektur-Überblick prüfen" in copied_live, copied_live

        app.paste_items_from_clipboard(FakeWidgetEvent(ed.live_tree))
        app.select_all_items(FakeWidgetEvent(ed.live_tree))
        app.delete_item(FakeWidgetEvent(ed.live_tree))
        assert page["items"] == [], f"Hidden page items created from live_tree: {page['items']}"
        assert not warnings, f"Unexpected warning on live_tree ops: {warnings}"

        # Also test menu-style call (event=None) on editor.text & Page background
        ed.text.focus_force()
        pump(root, 0.05)
        app.select_all_items(None)
        assert ed.has_selection()
        app.copy_selected_to_clipboard(None)
        assert not warnings, f"Unexpected warning on Page menu copy: {warnings}"
        assert "Übersicht und Architektur" in root.clipboard_get()
        ed.text.tag_remove("sel", "1.0", "end")

        # 4. Editor blocks, block move, markdown heading, undo/redo
        before_move = copy.deepcopy(ed.document())
        moved_doc, _ = mod.glide_pages.move_document_block(before_move, 4, 5, 6)
        assert moved_doc["text"] != before_move["text"]
        assert mod.glide_chapters.find_anchor(mod.glide_chapters.outline(moved_doc), chaps[1].anchor) is not None

        ed.text.insert("end", "\nLiveEditUnflushedToken")
        pump(root, 0.05)
        snapshot_before_search = copy.deepcopy(app.lists)
        unflushed_hits = app.quick_open_results("LiveEditUnflushedToken")
        assert app.lists == snapshot_before_search, "quick_open_results mutated app.lists!"
        assert any(h["target"] == ("list", page["id"]) for h in unflushed_hits), unflushed_hits

        ed.flush()
        assert "LiveEditUnflushedToken" in page["rich_note"]["text"]
        ed.undo()
        ed.flush()
        assert "LiveEditUnflushedToken" not in page["rich_note"]["text"]
        ed.redo()
        ed.flush()
        assert "LiveEditUnflushedToken" in page["rich_note"]["text"]

        # 5. Global search: DE/EN, multi-word, umlauts, chapters, docs, Ctrl/Cmd+F on Page
        assert getattr(app, "_quick_open", None) is None
        app.focus_search()
        pump(root, 0.05)
        assert app._quick_open is not None, "Ctrl/Cmd+F on Page did not open quick search"
        app.close_quick_open()

        for q, expected_target in (
            ("Kapitel Verknüpfungen", ("chapter", page["id"], chaps[1].anchor)),
            ("Search Strategy", ("list", page["id"])),
            ("Ueberpruefung", ("item", task_list["id"], t2["id"])),
            ("backlink", ("list", note["id"])),
            ("Atlas Strategy", ("document", next(iter(app.ai_workspace().documents)))),
        ):
            hits = app.quick_open_results(q)
            assert any(h["target"] == expected_target for h in hits), (q, expected_target, hits)

        # Real quick_open UI flow: type chapter title -> Return -> jumps to chapter
        app.show_quick_open()
        q_entry = app._quick_open["entry"]
        q_entry.insert(0, "Kapitel Verknüpfungen")
        pump(root, 0.05)
        q_entry.focus_force()
        pump(root, 0.05)
        q_entry.event_generate("<Return>")
        pump(root, 0.1)
        assert getattr(app, "_quick_open", None) is None
        assert app.active_list_id == page["id"]

        # 6. Rename, Move folder, Delete to trash, Undo & Consistency across Restart
        with app.sidebar_change(refresh_tree=True) as chg:
            app.app_title = "Atlas Handbuch Rev2"
            page["title"] = "Atlas Handbuch Rev2"
            page["folder_id"] = target_folder["id"]
            chg.mark()
        assert any(h["title"] == "Atlas Handbuch Rev2" and "Atlas Phase Zwei" in h["path"]
                   for h in app.quick_open_results("Handbuch Rev2"))
        assert not any(h["title"] == "Atlas Handbuch" for h in app.quick_open_results("Atlas Handbuch Rev2"))

        # Delete note -> removed from search; Undo -> restored in search
        note_id = note["id"]
        with app.sidebar_change(refresh_tree=True) as chg:
            if app._move_lists_to_trash([note_id]):
                chg.mark()
        assert not any(h["target"] == ("list", note_id) for h in app.quick_open_results("backlink"))
        # Opening deleted/trashed reference fails cleanly with warning
        warnings.clear()
        assert app.open_object_reference(mod.glide_objects.uri("list", note_id)) is False
        assert warnings
        warnings.clear()

        app.undo_last_change()
        assert any(h["target"] == ("list", note_id) for h in app.quick_open_results("backlink"))
        app.save_items()
        assert not errors, f"Callback/UI errors: {errors}"
    finally:
        stop_app(root, app)

    # 7. Restart persistence verification
    root2, app2, errors2, _w2, _i2 = start_app(mod, data_dir)
    try:
        assert any(h["title"] == "Atlas Handbuch Rev2" for h in app2.quick_open_results("Handbuch Rev2"))
        assert any(h["target"][0] == "chapter" for h in app2.quick_open_results("Kapitel Verknüpfungen"))
        assert any(h["target"][0] == "document" for h in app2.quick_open_results("Architektur-Leitfaden"))
        assert not errors2, f"Restart errors: {errors2}"
    finally:
        stop_app(root2, app2)


def measure_performance(mod, data_dir: str):
    root, app, errors, _w, _i = start_app(mod, data_dir)
    try:
        folder = app.new_folder_object("Perf Projekt")
        app.folders.append(folder)
        tlist = app.new_list_object("Perf Aufgaben", [], list_kind=app.LIST_KIND_TASKS, folder_id=folder["id"])
        for i in range(200):
            tlist["items"].append(app.new_item(f"Perf Aufgabe {i:03d}", description=f"Verweis Überprüfung {i}"))
        app.lists.append(tlist)

        pages = []
        for p_idx in range(20):
            lines, spans = [], []
            pos = 0
            for c_idx in range(10):
                heading = f"Kapitel {p_idx}-{c_idx} Architektur"
                lines.append(heading)
                spans.append({"tag": "h2", "start": pos, "end": pos + len(heading)})
                pos += len(heading) + 1
                for l_idx in range(14):
                    body = f"Absatz {p_idx}.{c_idx}.{l_idx} mit Wissensinhalt und Suchwort Alpha{p_idx}"
                    lines.append(body)
                    pos += len(body) + 1
            doc, _ = mod.glide_chapters.ensure_anchors({"text": "\n".join(lines), "spans": spans, "links": {}})
            pg = app.new_list_object(f"Perf Seite {p_idx:02d}", [], list_kind=app.LIST_KIND_PAGE, folder_id=folder["id"], rich_note=doc)
            pages.append(pg)
            app.lists.append(pg)

        notes = []
        for n_idx in range(10):
            nt = app.new_list_object(f"Perf Notiz {n_idx:02d}", [], list_kind=app.LIST_KIND_NOTE, folder_id=folder["id"],
                                     rich_note={"text": f"Notizinhalt {n_idx} BetaKeyword", "spans": [], "links": {}})
            notes.append(nt)
            app.lists.append(nt)

        app.save_items()
        pump(root, 0.2)

        tracemalloc.start()
        snap_before = tracemalloc.take_snapshot()
        jobs_before = len(root.tk.call("after", "info"))

        t0 = time.perf_counter()
        app.set_active_list(pages[0]["id"])
        root.update()
        open_large_page_ms = round((time.perf_counter() - t0) * 1000, 2)

        t0 = time.perf_counter()
        app.set_active_list(pages[1]["id"])
        root.update()
        switch_page_ms = round((time.perf_counter() - t0) * 1000, 2)

        ed = app.rich_note_editor
        ed.text.insert("1.0", "FlushBenchmark ")
        t0 = time.perf_counter()
        ed.flush()
        editor_flush_ms = round((time.perf_counter() - t0) * 1000, 2)

        t0 = time.perf_counter()
        hits = app.quick_open_results("Alpha12")
        search_ms = round((time.perf_counter() - t0) * 1000, 2)
        assert hits

        t0 = time.perf_counter()
        app.open_quick_result(hits[0])
        root.update()
        open_hit_ms = round((time.perf_counter() - t0) * 1000, 2)

        t0 = time.perf_counter()
        app.open_task_in_source_list(tlist["id"], tlist["items"][50]["id"])
        app.open_object_reference(mod.glide_objects.uri("list", pages[2]["id"]))
        app.navigate_main_history(-1)
        root.update()
        task_knowledge_nav_ms = round((time.perf_counter() - t0) * 1000, 2)

        t0 = time.perf_counter()
        for r in range(20):
            app.set_active_list(pages[r % 5]["id"] if r % 2 == 0 else notes[r % 5]["id"])
            root.update_idletasks()
        repeated_20_switches_ms = round((time.perf_counter() - t0) * 1000, 2)

        snap_after = tracemalloc.take_snapshot()
        tracemalloc.stop()
        jobs_after = len(root.tk.call("after", "info"))
        mem_delta_kb = round(sum(stat.size_diff for stat in snap_after.compare_to(snap_before, "lineno")) / 1024, 1)
        assert not errors, f"Perf errors: {errors}"
        return {
            "dataset": {"pages": 20, "chapters": 200, "lines_per_page": 150, "tasks": 200, "notes": 10},
            "open_large_page_ms": open_large_page_ms,
            "switch_page_ms": switch_page_ms,
            "editor_flush_ms": editor_flush_ms,
            "search_ms": search_ms,
            "open_hit_ms": open_hit_ms,
            "task_knowledge_nav_ms": task_knowledge_nav_ms,
            "repeated_20_switches_ms": repeated_20_switches_ms,
            "tracemalloc_delta_kb": mem_delta_kb,
            "tk_after_jobs_before": jobs_before,
            "tk_after_jobs_after": jobs_after,
        }
    finally:
        stop_app(root, app)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", type=Path, default=DEFAULT_APP)
    parser.add_argument("--perf-json", type=Path, default=None)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    mod = load_app_module(args.app)

    with tempfile.TemporaryDirectory(prefix="glide-ke-wf-") as d1:
        verify_workflow(mod, d1)
    with tempfile.TemporaryDirectory(prefix="glide-ke-perf-") as d2:
        perf = measure_performance(mod, d2)

    if args.perf_json is not None:
        args.perf_json.write_text(json.dumps(perf, indent=2), encoding="utf-8")
    print("KNOWLEDGE EXPERIENCE OK:", json.dumps(perf))


if __name__ == "__main__":
    main()
