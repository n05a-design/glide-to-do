# SPDX-License-Identifier: MPL-2.0
"""Teil 05: Migration 26 → 27 mit Tk und künstlichen Daten.

Sicherung vor dem ersten Schreiben, stabile Kapitelanker über Umbenennen und
Neustart, Kapitelverweis, Navigationsort mit Rückgängig, Rundlauf der festen
Format-27-Referenz, Rückweg über die Formatsicherung und Schutz vor einem
neueren Format.
"""
import argparse
import copy
import hashlib
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("--app", type=Path, default=REPO / "src/glide/app.pyw")
args = parser.parse_args()
sys.path.insert(0, str(args.app.parent))

V26 = json.loads((REPO / "tests/fixtures/current_v26/reference_v26.json").read_text(encoding="utf-8"))
V27 = json.loads((REPO / "tests/fixtures/current_v27/reference_v27.json").read_text(encoding="utf-8"))
PAGE, OTHER, FOLDER = "fixture-notion-page", "fixture-live-page", "fixture-project"


def legacy_with_headings():
    data = copy.deepcopy(V26)
    page = next(e for e in data["lists"] if e["id"] == PAGE)
    page["rich_note"] = {"text": "Planung\nZiele\nText\nFragen\nmehr\n",
                         "spans": [{"tag": "h1", "start": 0, "end": 8}, {"tag": "h2", "start": 8, "end": 14},
                                   {"tag": "h2", "start": 19, "end": 26}], "links": {}}
    tasks = next(e for e in data["lists"] if e["id"] == "fixture-tasks")["items"]
    nested = copy.deepcopy(tasks[1])
    nested.update(id="m6-repeat", due="2032-03-01", repeat={"art": "taeglich"})
    for level in range(12):
        parent = copy.deepcopy(tasks[1])
        parent.update(id=f"m6-level-{level}", text=f"Ebene {level}", due=None, children=[nested])
        nested = parent
    tasks.append(nested)
    return data


with tempfile.TemporaryDirectory(prefix="glide-t05f-", ignore_cleanup_errors=True) as directory:
    os.environ["GLIDE_DATA_DIR"] = directory
    os.environ["GLIDE_TEST_MODE"] = "1"
    loader = importlib.machinery.SourceFileLoader("glide_format27", str(args.app))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    assert mod.ListApp.DATA_SCHEMA_VERSION == 27
    save = Path(mod.SAVE_FILE)
    backups = Path(mod.BACKUP_DIR)
    errors, infos = [], []

    def open_app(*, alte_datei=False, neuere_datei=False):
        root = mod.tk.Tk()
        root.geometry("1280x840+20+20")
        root.report_callback_exception = lambda *_exc: errors.append(repr(_exc[1]))
        startwarnungen, startfehler = [], []
        # Der Konstruktor lädt den Bestand und kann bereits modale Meldungen auslösen.
        with (
            patch.object(mod.ListApp, "show_warning",
                         lambda _app, title, *_args, **_kwargs: startwarnungen.append(title)),
            patch.object(mod.ListApp, "show_error",
                         lambda _app, title, *_args, **_kwargs: startfehler.append(title)),
        ):
            app = mod.ListApp(root)
        alt_titel = mod.glide_i18n.t("ui.warn_if_saved_by_older_version.data_saved_by_an",
                                     "Bestand von älterer Glide-Version gespeichert")
        neu_titel = mod.glide_i18n.t("ui.handle_unreadable_save_file.data_from_a_newer",
                                     "Bestand aus neuerer Glide-Version")
        assert startwarnungen == ([alt_titel] if alte_datei else []), startwarnungen
        assert startfehler == ([neu_titel] if neuere_datei else []), startfehler
        app.show_error = lambda *a, **k: errors.append(repr(a))
        app.show_warning = lambda *a, **k: errors.append(repr(a))
        app.show_info = lambda *a, **k: infos.append(a)
        return root, app

    def settle(root, seconds=0.3):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            root.update()
            time.sleep(0.01)
        assert not errors, errors

    def stored():
        return json.loads(save.read_text(encoding="utf-8"))

    def entry(data, list_id):
        return next(e for e in data["lists"] if e["id"] == list_id)

    def keys(app, list_id):
        return [k.key for k in mod.glide_chapters.outline(app.page_entry(list_id)["rich_note"])]

    # 1. Format-26-Bestand: Start stellt um, sichert vorher bytegenau.
    original = json.dumps(legacy_with_headings(), ensure_ascii=False, indent=2).encode("utf-8")
    save.write_bytes(original)
    root, app = open_app()
    settle(root, 1.0)
    data = stored()
    assert data["version"] == 27, data["version"]
    sicherung = sorted(backups.glob("liste_vor_format27_*.json"))
    assert len(sicherung) == 1, list(backups.iterdir())
    assert hashlib.sha256(sicherung[0].read_bytes()).digest() == hashlib.sha256(original).digest()
    # Glide ergänzt beim ersten Start nur den Eingang (Systemliste).
    eigene = [e for e in data["lists"] if e.get("system_role") != "inbox"]
    assert sorted(e["id"] for e in eigene) == sorted(e["id"] for e in V26["lists"])
    erst = keys(app, PAGE)
    assert len(erst) == 3 and all(len(k) == 32 for k in erst), erst
    assert [k.key for k in mod.glide_chapters.outline(entry(data, PAGE)["rich_note"])] == erst

    # 2. Umbenennen behält den Anker; Rückgängig stellt den Titel wieder her.
    assert app.change_chapter(PAGE, erst[1], "rename", "Neue Ziele")
    settle(root)
    assert keys(app, PAGE) == erst
    assert mod.glide_chapters.find(mod.glide_chapters.outline(app.page_entry(PAGE)["rich_note"]), erst[1]).title == "Neue Ziele"

    # 3. Kapitelverweis folgen; ein fehlender Anker öffnet die Seite mit Hinweis.
    assert app.open_object_reference(mod.glide_objects.chapter_uri(PAGE, erst[2]))
    settle(root)
    assert app.active_list_id == PAGE and app._chapter_jump == (PAGE, erst[2])
    # Offener Seiteneditor: Export ist stabil, neue Überschrift erhält genau einen Anker.
    editor = app.rich_note_editor
    assert editor.entry_id == PAGE
    assert [k.key for k in mod.glide_chapters.outline(editor.document())] == erst
    assert [k.key for k in mod.glide_chapters.outline(editor.document())] == erst
    editor.text.insert("end", chr(10) + "Neu im Editor")
    editor.text.tag_add("h2", "end-1c linestart", "end-1c")
    eins = [k.key for k in mod.glide_chapters.outline(editor.document())]
    assert eins[:3] == erst and len(eins) == 4
    assert [k.key for k in mod.glide_chapters.outline(editor.document())] == eins
    editor.text.delete("end-1c linestart -1c", "end-1c")
    assert [k.key for k in mod.glide_chapters.outline(editor.document())] == erst
    infos.clear()
    assert app.open_object_reference(mod.glide_objects.chapter_uri(PAGE, "f" * 32))
    settle(root)
    assert app.active_list_id == PAGE and infos, infos
    choices = dict(app.object_reference_choices(("list", OTHER), chapters=True))
    assert mod.glide_objects.chapter_uri(PAGE, erst[2]) in choices

    # 4. Navigationsort: Seite erscheint unter dem Projektordner, Heimat bleibt; Undo.
    heimat = app.page_entry(OTHER).get("folder_id")
    app.set_list_navigation(OTHER, FOLDER)
    settle(root)
    assert app.page_entry(OTHER)["nav_parent_id"] == FOLDER and app.page_entry(OTHER).get("folder_id") == heimat
    baum = app.sidebar_tree_for_entry(app.page_entry(OTHER))
    assert baum.parent(f"list:{OTHER}") == f"folder:{FOLDER}", baum.parent(f"list:{OTHER}")
    assert sum(1 for e in app.lists if e["id"] == OTHER) == 1, "keine Kopie"
    assert entry(stored(), OTHER)["nav_parent_id"] == FOLDER
    app.undo_last_change()
    settle(root)
    assert "nav_parent_id" not in app.page_entry(OTHER)
    app.set_list_navigation(OTHER, FOLDER)
    settle(root)
    app.on_close()

    # 5. Neustart: Anker, Titel und Navigationsort bleiben.
    root, app = open_app()
    settle(root, 0.6)
    assert keys(app, PAGE) == erst
    assert app.page_entry(OTHER)["nav_parent_id"] == FOLDER
    assert app.sidebar_tree_for_entry(app.page_entry(OTHER)).parent(f"list:{OTHER}") == f"folder:{FOLDER}"
    # Duplizieren vergibt neue Anker.
    app.duplicate_list(PAGE)
    settle(root)
    kopie = next(e for e in app.lists if e["id"] not in {x["id"] for x in V26["lists"]}
                 and e.get("system_role") != "inbox")
    kopie_keys = [k.key for k in mod.glide_chapters.outline(kopie["rich_note"])]
    assert len(kopie_keys) == 3 and not set(kopie_keys) & set(erst), kopie_keys
    app.on_close()

    # 6. Rückweg: die Formatsicherung zurückgelegt ergibt wieder den Format-26-Bestand.
    save.write_bytes(sicherung[0].read_bytes())
    assert json.loads(save.read_text(encoding="utf-8"))["version"] == 26
    for old in backups.glob("liste_vor_format27_*.json"):
        old.unlink()
    root, app = open_app(alte_datei=True)
    settle(root, 1.0)
    assert stored()["version"] == 27 and len(list(backups.glob("liste_vor_format27_*.json"))) == 1
    # M6-P1: Nach der Migration verdrängt erst die 21. Änderung Schritt 1.
    # Der Navigationsort darf weder den Heimatordner noch die Anker verändern.
    def check_navigation(step):
        expected = FOLDER if step % 2 else None
        current = app.page_entry(OTHER)
        assert current.get("nav_parent_id") == expected, step
        assert current.get("folder_id") == heimat, step
        assert keys(app, PAGE) == migrated_keys, step

    def check_migrated_content():
        data = stored()
        nested = next(x for x in entry(data, "fixture-tasks")["items"] if x["id"] == "m6-level-11")
        for level in reversed(range(12)):
            assert nested["id"] == f"m6-level-{level}"
            nested, = nested["children"]
        assert nested["id"] == "m6-repeat" and nested["due"] == "2032-03-01"
        assert nested["repeat"] == mod.ListApp.normalize_repeat({"art": "taeglich"}, "2032-03-01")
        drawing = entry(data, "fixture-ref-animation")["drawing"]
        reference = entry(V26, "fixture-ref-animation")["drawing"]
        for field in ("width", "height", "rows", "palette"):
            assert drawing[field] == reference[field], field

    check_migrated_content()
    migrated_keys = keys(app, PAGE)
    assert migrated_keys and not app.undo_stack
    for step in range(1, 22):
        app.set_list_navigation(OTHER, FOLDER if step % 2 else None)
        check_navigation(step)
        assert len(app.undo_stack) == min(step, 20)
    for step in range(20, 0, -1):
        app.undo_last_change()
        check_navigation(step)
    assert not app.undo_stack
    for step in range(2, 22):
        app.redo_last_change()
        check_navigation(step)
    assert len(app.undo_stack) == 20
    settle(root)
    assert entry(stored(), OTHER)["nav_parent_id"] == FOLDER
    app.on_close()
    root, app = open_app()
    settle(root)
    check_navigation(21)
    check_migrated_content()
    assert not errors, errors
    app.on_close()

    # 7. Feste Format-27-Referenz: Laden und Speichern verliert nichts.
    save.write_text(json.dumps(V27, ensure_ascii=False), encoding="utf-8")
    root, app = open_app()
    settle(root, 0.6)
    assert app.save_items()
    data = stored()
    seite, andere = entry(data, PAGE), entry(data, OTHER)
    assert [s for s in seite["rich_note"]["spans"] if s["tag"].startswith("anchor:")] == \
        [s for s in entry(V27, PAGE)["rich_note"]["spans"] if s["tag"].startswith("anchor:")]
    assert andere["nav_parent_id"] == FOLDER
    assert andere["rich_note"]["links"]["link:format27"] == entry(V27, OTHER)["rich_note"]["links"]["link:format27"]
    app.on_close()

    # 8. Neueres Format: nur lesend, Datei bleibt bytegleich.
    neuer = dict(V27, version=28)
    roh = json.dumps(neuer, ensure_ascii=False).encode("utf-8")
    save.write_bytes(roh)
    root, app = open_app(neuere_datei=True)
    settle(root, 0.6)
    assert app._data_read_only and app._read_only_reason == "newer_format", app._read_only_reason
    app.save_items(show_error=False)
    app.on_close()
    assert save.read_bytes() == roh
print("test_format27_migration: OK (Windows-Tk, künstliche Daten)")
