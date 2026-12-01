# SPDX-License-Identifier: MPL-2.0
"""Pinnwand-Schnellerfassung: gemeinsamer Parser, Speicherschutz und Undo/Redo."""
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import tempfile

repo = Path(__file__).resolve().parents[2]

with tempfile.TemporaryDirectory(prefix="glide-pinboard-capture-") as directory:
    os.environ["GLIDE_DATA_DIR"] = directory
    os.environ["GLIDE_TEST_MODE"] = "1"
    loader = importlib.machinery.SourceFileLoader(
        "glide_pinboard_quick_capture", str(repo / "src/glide/app.pyw"))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(mod)

    root = mod.tk.Tk()
    errors = []
    root.report_callback_exception = lambda *exc: errors.append(exc)
    app = mod.ListApp(root)
    app.show_error = lambda *args, **kwargs: errors.append(args)
    app.show_warning = lambda *args, **kwargs: errors.append(args)
    app.show_info = lambda *args, **kwargs: None

    def idle():
        root.update_idletasks()
        root.update()

    def items():
        return [item for entry in app.lists for item in app.walk_items(entry["items"])]

    try:
        source = app.new_item("Ausgangskarte")
        target = app.new_list_object("Pinnwand-Erfassung", [source])
        target_id = target["id"]
        app.lists.append(target)
        assert app.save_items()
        app.set_active_list(target["id"])
        idle()
        board = app.workspace
        board.set_mode("board")
        idle()
        board.pin([source["id"]])
        idle()
        assert source["id"] in board.card_boxes
        board.configure_board("auto_connect", True)

        count_before_empty = len(items())
        board.quick_next_card()
        idle()
        board.confirm_quick_card()
        assert board._quick_card is None and len(items()) == count_before_empty

        board.quick_next_card()
        idle()
        tab_field = board._quick_card["entry"]
        tab_field.insert(0, "/w")
        tab_field.icursor("end")
        suggestion = mod.slash_suggestions("w", app.labels)[0]
        tab_binding = tab_field.bind("<Tab>")
        assert tab_binding
        assert app.complete_slash_command(entry=tab_field) == "break"
        assert tab_field.get() == f"/{suggestion} "
        board.cancel_quick_card()

        board.quick_next_card()
        idle()
        draft = board._quick_card
        raw_text = "Nächster Gedanke morgen bis Freitag /wichtig"
        expected = mod.parse_capture(raw_text, app.labels)
        draft["entry"].insert(0, raw_text)

        write_atomic = app.write_json_atomic

        def fail_task_write(path, data):
            if Path(path) == Path(mod.SAVE_FILE):
                raise OSError("synthetic task write failure")
            return write_atomic(path, data)

        app.write_json_atomic = fail_task_write
        try:
            board.confirm_quick_card()
        finally:
            app.write_json_atomic = write_atomic
        assert board._quick_card is draft and draft["entry"].get() == raw_text
        assert not any(item["text"] == expected.titel for item in items())
        assert errors and "synthetic task write failure" in str(errors[-1]), errors
        errors.clear()

        board.confirm_quick_card()
        idle()
        created = next(item for item in items() if item["text"] == expected.titel)
        assert created["planned_date"] == expected.felder["planned_date"]
        assert created["due"] == expected.felder["due"]
        assert created["importance"] == expected.felder["importance"]
        assert created["id"] in board.card_boxes
        assert any({start, end} == {source["id"], created["id"]}
                   for start, end, _style in board.connections())
        board.confirm_quick_card()
        assert sum(item["text"] == expected.titel for item in items()) == 1

        app.undo_last_change()
        idle()
        assert app.find_item_in_lists(created["id"]) and created["id"] not in board.card_boxes
        assert not any({start, end} == {source["id"], created["id"]}
                       for start, end, _style in board.connections())
        app.undo_last_change()
        idle()
        assert app.find_item_in_lists(created["id"]) is None
        app.redo_last_change()
        idle()
        assert app.find_item_in_lists(created["id"]) and created["id"] not in board.card_boxes
        app.redo_last_change()
        idle()
        assert created["id"] in board.card_boxes
        assert any({start, end} == {source["id"], created["id"]}
                   for start, end, _style in board.connections())

        board.select_card(created["id"])
        board.quick_next_card()
        idle()
        second_draft = board._quick_card
        second_draft["entry"].insert(0, "Schnelle Folgeeingabe")
        board.confirm_quick_card()
        idle()
        assert sum(item["text"] == "Schnelle Folgeeingabe" for item in items()) == 1

        board.select_card(source["id"])
        board.quick_next_card()
        idle()
        board._quick_card["entry"].insert(0, "Nicht absenden")
        escape_draft = board._quick_card
        assert escape_draft["entry"].bind("<Escape>")
        board.canvas.coords(escape_draft["window"], 0, 0)
        escape_draft["entry"].focus_force()
        idle()
        escape_draft["entry"].event_generate("<Escape>")
        idle()
        assert board._quick_card is None
        assert not any(item["text"] == "Nicht absenden" for item in items())

        board.quick_next_card()
        idle()
        readonly_draft = board._quick_card
        readonly_draft["entry"].insert(0, "Schreibgeschützt")
        app._data_read_only = True
        board.confirm_quick_card()
        app._data_read_only = False
        assert board._quick_card is readonly_draft
        assert not any(item["text"] == "Schreibgeschützt" for item in items())
        board.cancel_quick_card()

        board.quick_next_card()
        idle()
        long_draft = board._quick_card
        too_long = "x" * (app.CONTAINER_TITLE_MAX + 1)
        long_draft["entry"].insert(0, too_long)
        board.confirm_quick_card()
        assert board._quick_card is long_draft and long_draft["entry"].get() == too_long
        assert not any(item["text"] == too_long for item in items())
        board.cancel_quick_card()

        board.quick_next_card()
        idle()
        invalid_target_draft = board._quick_card
        invalid_target_draft["entry"].insert(0, "Ziel nicht verfügbar")
        current_target = next(entry for entry in app.lists if entry["id"] == target_id)
        app.lists.remove(current_target)
        try:
            board.confirm_quick_card()
        finally:
            app.lists.append(current_target)
        assert board._quick_card is invalid_target_draft
        assert not any(item["text"] == "Ziel nicht verfügbar" for item in items())
        board.cancel_quick_card()

        board.quick_next_card()
        idle()
        board._quick_card["entry"].insert(0, "Pinnwandkarte schlägt fehl")
        save_settings = app.save_settings
        app.save_settings = lambda **_kwargs: False
        try:
            board.confirm_quick_card()
        finally:
            app.save_settings = save_settings
        saved_after_board_failure = [item for item in items() if item["text"] == "Pinnwandkarte schlägt fehl"]
        assert len(saved_after_board_failure) == 1
        saved_task = saved_after_board_failure[0]
        assert not any(card["item_id"] == saved_task["id"] for card in board.board()["cards"])
        assert any("Pinnwandkarte" in str(message) for message in errors), errors
        assert board.pin([saved_task["id"]]) == "break"
        idle()
        assert sum(item["text"] == "Pinnwandkarte schlägt fehl" for item in items()) == 1
        assert saved_task["id"] in board.card_boxes
    finally:
        root.destroy()
