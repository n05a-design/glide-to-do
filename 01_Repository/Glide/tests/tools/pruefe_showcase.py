#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Prüft den Showcase über Import, Editor, Undo, Vorlagen und Neustart.

Alle Schreibzugriffe sind temporär. Optionale Fotos zeigen nur das eigene
Glide-Fenster. Die Datei testet die gelieferten Daten, keine Kopie ihres Builders.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import zipfile
from unittest.mock import patch

from rundgang import load_module, ruhe
from showcase import TITEL
from showcase import BRIEFING_TITLE, FOCUS_TASK, MAIN_TITLE, NOTIZ_TITLE, PHOTO_TITLE, PIXEL_TITLE  # noqa: F401

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests/fixtures/showcase"


def settle(root, seconds=.3):
    end = time.monotonic()+seconds
    while time.monotonic() < end:
        ruhe(root, 1)
        time.sleep(.01)


def photo(directory, name):
    if directory is None or sys.platform != "darwin":
        return
    import ctypes
    import ctypes.util
    cf = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreFoundation"))
    cg = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreGraphics"))
    cf.CFStringCreateWithCString.restype = ctypes.c_void_p
    cf.CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
    cf.CFArrayGetCount.restype = ctypes.c_long
    cf.CFArrayGetCount.argtypes = [ctypes.c_void_p]
    cf.CFArrayGetValueAtIndex.restype = ctypes.c_void_p
    cf.CFArrayGetValueAtIndex.argtypes = [ctypes.c_void_p, ctypes.c_long]
    cf.CFDictionaryGetValue.restype = ctypes.c_void_p
    cf.CFDictionaryGetValue.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    cf.CFNumberGetValue.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
    cf.CFRelease.argtypes = [ctypes.c_void_p]
    cg.CGWindowListCopyWindowInfo.restype = ctypes.c_void_p
    cg.CGWindowListCopyWindowInfo.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
    keys = [cf.CFStringCreateWithCString(None, key.encode(), 0x08000100)
            for key in ("kCGWindowOwnerPID", "kCGWindowNumber", "kCGWindowLayer")]
    windows = cg.CGWindowListCopyWindowInfo(1 | 16, 0)
    def number(entry, key):
        result = ctypes.c_int64()
        value = cf.CFDictionaryGetValue(entry, key)
        if value:
            cf.CFNumberGetValue(value, 4, ctypes.byref(result))
        return result.value
    try:
        own = [number(entry, keys[1]) for i in range(cf.CFArrayGetCount(windows))
               if number(entry := cf.CFArrayGetValueAtIndex(windows, i), keys[0]) == os.getpid()
               and number(entry, keys[2]) == 0]
        assert own, "Das eigene Glide-Fenster wurde nicht gefunden."
        directory.mkdir(parents=True, exist_ok=True)
        subprocess.run(["screencapture", "-x", "-o", "-l", str(own[0]), str(directory/(name+".png"))], check=True)
    finally:
        cf.CFRelease(windows)
        for key in keys:
            cf.CFRelease(key)


def entries(app):
    return {entry["title"]:entry for entry in app.lists}


def integrity(app, expected_lists, expected_boards=3):
    assert len(app.sidebar_trees()) == 4
    assert all(app.sidebar_section_visible(key) for key in ("pages", "lists", "notes", "drawings"))
    assert len(app.lists) == expected_lists
    assert {e["list_kind"] for e in app.lists} == {"tasks", "note", "page", "drawing", "gallery"}
    assert {f["folder_kind"] for f in app.folders} == {"standard", "library", "journal"}
    for kind, objects in (("folder", app.folders), ("list", app.lists)):
        for obj in objects:
            if obj.get("archived") or (kind == "list" and app.is_inbox_list(obj)):
                continue
            iid = kind + ":" + obj["id"]
            matches = [tree for tree in app.sidebar_trees() if tree.exists(iid)]
            assert len(matches) == 1, (obj["title"], "fehlend oder doppelt")
            tree = matches[0]
            assert app.sidebar_section_for_tree(tree) == app.sidebar_section_for(kind, obj["id"])
            parent = obj.get("folder_id" if kind == "list" else "parent_id")
            assert tree.parent(iid) == ("folder:" + parent if parent else ""), obj["title"]
    for title, section in ((BUCH, "pages"), (JOURNAL, "notes"),
                           (PIXEL_TITLE, "drawings")):
        kind = "list" if section == "drawings" else "folder"
        objects = app.lists if kind == "list" else app.folders
        matches = [obj for obj in objects if obj["title"] == title]
        assert matches and all(app.sidebar_section_for(kind, obj["id"]) == section for obj in matches)
    ids = app.data_item_ids()
    for entry in app.lists:
        for item in app.walk_items(entry.get("items", [])):
            for field in ("links", "blocked_by"):
                assert all(value in ids for value in item.get(field, [])), (entry["title"],field)
        for info in (entry.get("rich_note") or {}).get("images", {}).values():
            attachment = app.page_attachment(entry["id"], info["attachment"])
            assert attachment and Path(app.resolve_attachment_path(attachment)).is_file()
    for storage, source in app.collect_attachment_sources(app.lists, folders=app.folders).items():
        assert Path(source).is_file(), storage
    assert len(app.settings["pinboards"]) == expected_boards
    list_ids = {e["id"] for e in app.lists}
    for board in app.settings["pinboards"].values():
        card_ids = {c["item_id"] for c in board["cards"]}
        for card in board["cards"]:
            assert card["list_id"] in list_ids
            assert card["item_id"] in ids or card["item_id"] == "page:"+card["list_id"]
        for connection in board["connections"]:
            assert connection["from"] in card_ids and connection["to"] in card_ids


def sprache_setzen(fixture):
    """Titel und Texte der Fassung (`manifest.json` › `sprache`) für alle Prüfschritte setzen."""
    sprache = json.loads((fixture/"manifest.json").read_text(encoding="utf-8")).get("sprache", "de")
    globals().update(TITEL[sprache])
    return sprache


def check(fixture, images=None, restart_dir=None):
    sprache = sprache_setzen(fixture)
    manifest = json.loads((fixture/"manifest.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="glide-showcase-pruefen-") as temporary:
        data_dir = Path(restart_dir or temporary)/"Glide"
        mod = load_module(data_dir)
        root = mod.tk.Tk()
        root.geometry("1440x960+20+30")
        errors = []
        root.report_callback_exception = lambda *args: errors.append(repr(args[1]))
        app = mod.ListApp(root)
        app.show_info = lambda *a, **k: None
        app.show_warning = app.show_error = lambda *a, **k: errors.append(str(a))
        try:
            settle(root)
            if restart_dir:
                integrity(app, manifest["listen"])
                assert len(entries(app)[BRIEFING_TITLE]["rich_note"]["images"]) == 1
                assert app.settings["profile_name"] == PROFIL
                assert any(t["title"] == VORLAGE for t in app.templates)
                assert not errors, errors
                print("Neustart: ok")
                return
            assert manifest["app_version"] == mod.APP_VERSION
            for name, record in manifest["dateien"].items():
                path = fixture/name
                assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"], name
                if path.suffix == ".canvas":
                    canvas = json.loads(path.read_bytes())
                    assert len(canvas["nodes"]) == 6 and len(canvas["edges"]) == 4
                    assert sum(node["type"] == "group" for node in canvas["nodes"]) == 1
                    assert all(edge["label"] for edge in canvas["edges"])
                if path.suffix in (".glidebackup", ".glideapp"):
                    with zipfile.ZipFile(path) as archive:
                        assert archive.testzip() is None
                        payload = json.loads(archive.read("data.json"))
                        sources = app.validate_backup_schema(payload, portable=True)
                        assert sources and all(s in archive.namelist() for s in sources)
            templates = json.loads((fixture/"Glide-Showcase.glidetemplates").read_text())["templates"]
            for template in templates:
                app.validate_template_payload(template)
            # Hinzufügen muss vorhandene Aufgaben/Einstellungen erhalten und IDs neu vergeben.
            untouched = app.new_list_object("Vorhandenes Testprojekt", [app.new_item("Behalten")])
            app.lists.append(untouched)
            app.settings["profile_name"] = "Vorhandenes Profil"
            before_ids = app.data_item_ids()
            before_count = len(app.lists)
            app.save_items()
            assert app.import_full_backup(additive=True, path=str(fixture/"Glide-Showcase.glidebackup"),
                                          show_success=False, confirm=False)
            settle(root)
            assert len(app.lists) == before_count+len(manifest["dokumente"])
            assert before_ids <= app.data_item_ids()
            assert app.settings["profile_name"] == "Vorhandenes Profil"
            integrity(app, before_count+len(manifest["dokumente"]), expected_boards=2)
            # Die Vollvariante setzt nur diesen temporären Arbeitsstand auf die Demo zurück.
            # HQA-001: Das stille Einspielen (Starter, show_success=False) öffnet keinen untergeordneten Dialog.
            gemeldet = []
            echt_info = app.show_info
            app.show_info = lambda *args, **kw: gemeldet.append(args)
            try:
                assert app.restore_app_backup(str(fixture/"Glide-Showcase_App.glideapp"),
                    sections={"tasks":True,"settings":True,"templates":True,"activity":True}, show_success=False)
            finally:
                app.show_info = echt_info
            assert gemeldet == [], "Stilles Einspielen meldete einen Dialog: %r" % (gemeldet,)
            settle(root)
            integrity(app, manifest["listen"])
            lists = entries(app)
            main = lists[MAIN_TITLE]
            briefing = lists[BRIEFING_TITLE]
            gallery = lists[PHOTO_TITLE]
            assert len(gallery["attachments"]) == manifest["bilder"] == 14
            assert all(a.get("title") and a.get("note") for a in gallery["attachments"])
            assert set((i.get("repeat") or {}).get("art") for e in app.lists for i in e["items"] if i.get("repeat")) == set(app.REPEAT_KINDS)
            assert {i["reminder"]["mode"] for e in app.lists for i in e["items"] if i.get("reminder")} == {"fixed","relative"}
            assert not app.settings["system_notifications"]
            assert app.settings["pinned_pages"] and app.settings["saved_filters"]
            assert app.day_close_queue(today=manifest["bearbeitungstag"])
            # Die PNG-Arbeitskopien müssen auf jeder Plattform sichtbar sein.
            for title, filename in [(briefing["title"],"01_Briefing"), (gallery["title"],"02_Galerie"),
                (NOTIZ_TITLE,"03_Protokoll"), (PIXEL_TITLE,"04_Zeichnung")]:
                app.set_active_list(lists[title]["id"])
                settle(root, .65)
                if title == briefing["title"]:
                    editor = app.rich_note_editor
                    assert len(editor.images) == 1
                    # Stadtseiten: je ein Bild, abwechselnd rechts, links und zentriert, als Titelbild genutzt.
                    stadtseiten = [e for e in app.lists if e["list_kind"] == "page" and e["id"] != briefing["id"]
                                   and (e.get("rich_note") or {}).get("images")]
                    assert len(stadtseiten) == 7
                    assert {info["mode"] for e in stadtseiten for info in e["rich_note"]["images"].values()} == \
                        {"left","right","center"}
                    assert all((e.get("cover") or {}).get("kind") == "image" for e in stadtseiten)
                    assert (briefing.get("cover") or {}).get("kind") == "drawing" and briefing["live_lists"]
                    assert len(editor._image_views) == len(editor.images)
                    assert all(v._photo is not None for v in editor._image_views.values())
                    closed = editor.text.tag_ranges("toggle_closed")
                    assert closed and editor.text.tag_ranges("folded")
                    assert editor.set_toggle_open(str(closed[0]), True)
                    assert not editor.text.tag_ranges("folded")
                    assert editor.set_toggle_open(str(closed[0]), False)
                    editor.flush()
                if title == gallery["title"]:
                    assert {key[0] for key in app.gallery_view._images} == {a["storage"] for a in gallery["attachments"]}
                photo(images, filename)
            project = next(f for f in app.folders if f["title"] == PROJEKT)
            app.set_active_folder(project["id"])
            settle(root)
            assert app.workspace.mode == "board" and len(app.workspace.board()["cards"]) == 10 and len(app.workspace.board()["areas"]) == 5
            photo(images, "05_Projektpinnwand")
            app.set_active_list(main["id"])
            settle(root)
            assert app.workspace.board()["layout"] == "columns"
            photo(images, "06_Bearbeitungstage")
            app.workspace.set_mode("list")
            settle(root)
            candidate = next(i for i in main["items"] if i["text"] == FOCUS_TASK)
            original = copy.deepcopy(candidate)
            app.tree.selection_set(candidate["id"])
            app.toggle_done()
            settle(root)
            assert app.find_item(candidate["id"])[0]["done"]
            app.undo_last_change()
            settle(root)
            assert app.find_item(candidate["id"])[0] == original
            # Vorlage mit tatsächlicher Abfrage nur des Projektfeldes, inklusive Anhang.
            template = next(t for t in app.templates if t["title"] == VORLAGE)
            asked = []
            app.ask_template_fields = lambda fields, title="": (asked.append(fields), {FELD:"Demo"})[1]
            count = len(app.lists)
            previous_ids = {entry["id"] for entry in app.lists}
            previewed = []
            def accept_preview(dialog, parent=None):
                text = app._template_preview_text.get("1.0", "end-1c")
                assert "Demo" in text and "{{" not in text, text
                previewed.append(text)
                dialog.deiconify(); dialog.focus_force(); settle(root, .05)
                dialog.event_generate("<Return>"); settle(root, .05)
            with patch.object(app, "run_modal", side_effect=accept_preview):
                app.create_list_from_template(template["id"])
            assert previewed

            settle(root)
            assert asked == [[FELD]] and len(app.lists) == count+1
            created = next(entry for entry in app.lists if entry["id"] not in previous_ids)
            assert "{{" not in created["title"] and created["list_kind"] == "note" and created["attachments"]
            # Auf Basisbestand zurücksetzen, dann speichern/exportieren und separaten Prozess starten.
            assert app.restore_app_backup(str(fixture/"Glide-Showcase_App.glideapp"),
                sections={"tasks":True,"settings":True,"templates":True,"activity":True}, show_success=False)
            settle(root)
            app.hide_undo_toast()
            app._open_home_mode("tiles")
            settle(root)
            photo(images,"07_Startseite")
            app.start_day_close()
            settle(root)
            assert app.home_mode() == "day_close"
            photo(images,"08_Tagesabschluss")
            app.set_active_list(briefing["id"])
            for geometry in ("1040x760+20+30", "1440x960+20+30"):
                root.geometry(geometry)
                settle(root)
            app.save_items()
            app.save_settings()
            roundtrip = Path(temporary)/"roundtrip.glideapp"
            app.write_complete_backup(str(roundtrip), app.app_backup_payload())
            with zipfile.ZipFile(roundtrip) as archive:
                assert archive.testzip() is None
            assert not errors, errors
            # Regulärer Sitzungsabschluss vor dem Neustart im zweiten Prozess (§21.34):
            # Ohne ihn erkennt der Kindprozess den noch lebenden Vorgänger und startet
            # korrekt geschützt mit leerem Bestand.
            getattr(app, "finish_recovery_session", lambda: None)()
            app.release_data_lock()
            root.destroy()
            root = None
            child = subprocess.run([sys.executable,"-B",__file__,"--fixture",str(fixture),"--neustart",temporary],
                                   capture_output=True,text=True,timeout=90)
            assert child.returncode == 0, child.stdout+child.stderr
            print(child.stdout.strip())
            print(f"Showcase ({sprache}): Import, ID-Verweise, 5 Dokumentarten, 3 Ordnertypen, 14 eigene Fotos, 8 Seitenbilder mit Titelbildern, "
                  "3 Pinnwände mit Bereichen, Hervorhebung, Klappblock, Termine, Erinnerungen, Undo, Vorlagen, Export und Neustart: ok")
        finally:
            if root is not None:
                root.destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture",type=Path,help="eine Fassung; ohne Angabe Deutsch und Englisch")
    parser.add_argument("--bilder",type=Path)
    parser.add_argument("--neustart",type=Path)
    args = parser.parse_args()
    fixtures = [args.fixture] if args.fixture else [f for f in (FIXTURE, FIXTURE/"en") if (f/"manifest.json").is_file()]
    for fixture in fixtures:
        bilder = args.bilder/fixture.name if args.bilder and fixture.name == "en" else args.bilder
        check(fixture.resolve(), bilder, args.neustart)


if __name__ == "__main__":
    main()
