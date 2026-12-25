# SPDX-License-Identifier: MPL-2.0
"""Korrekturen 1.4.1: Dialogfokus, Kompaktmodus und Stundenraster in echter App.

Künstliche Daten in einem temporären Ordner. `--app` erlaubt die rote
Gegenprobe gegen einen Stand vor der Korrektur, `--fall` einzelne Fälle.
"""
import argparse
import tempfile
import traceback
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tests/integration"))
from test_schutzrunde import Lauf

LANGER_TITEL = "Angebot für den Messestand mit allen Varianten, Preisen und Lieferterminen prüfen"


def warte(run, bedingung, sekunden=4):
    ende = time.monotonic() + sekunden
    while time.monotonic() < ende:
        run.idle()
        if bedingung():
            return True
        time.sleep(.02)
    return False


def sprache(run, code):
    run.mod.glide_i18n.set_language(code)


def seite_mit_liveliste(run, titel):
    app = run.app
    quelle = app.new_list_object("Projekt", [app.new_item(titel, due="2026-12-31"), app.new_item("Kurz")])
    seite = app.new_list_object("Seite", [], list_kind="page",
                                rich_note={"text": "Text.", "spans": [], "links": {}})
    quelle["items"][0]["text"] = titel  # Altbestand: länger als die heutige Titelgrenze
    app.lists.extend([quelle, seite])
    assert app.save_items()
    app.set_active_list(seite["id"])
    run.idle()
    assert app.choose_live_list(seite["id"], run.mod.glide_objects.uri("list", quelle["id"]))
    run.idle()
    return quelle


def fall_schnellerfassung_fokus(run):
    """HQA-018: Der Cursor steht im Titelfeld, sofort getippter Text kommt an."""
    app, stand = run.app, {}
    run.root.focus_force()
    run.idle()

    def im_dialog():
        dialog = app._quick_capture_dialog
        dialog.update()
        feld = dialog.focus_get()
        stand["klasse"] = feld.winfo_class() if feld is not None else None
        if feld is not None and feld is not dialog:
            for zeichen in "Milch":
                feld.event_generate("<KeyPress>", keysym=zeichen)
            dialog.update()
            stand["text"] = feld.get("1.0", "end-1c") if feld.winfo_class() == "Text" else feld.get()
        dialog.destroy()

    run.root.after(600, im_dialog)
    app.show_quick_capture()
    run.idle()
    assert stand.get("text") == "Milch", stand


def fall_mehr_knopf_schmal(run):
    """Die Seitenleiste behält „Mehr“ bzw. „More“ auch bei geringer Breite."""
    app = run.app
    for code, text in (("de", "Mehr"), ("en", "More")):
        sprache(run, code)
        seite = app.new_list_object("Seite " + code, [], list_kind="page",
                                    rich_note={"text": "Text.", "spans": [], "links": {}})
        app.lists.append(seite)
        app.set_active_list(seite["id"])
        run.idle()
        app.enter_compact_mode()
        run.root.geometry("480x560")
        run.idle(6)
        editor = app.rich_note_editor
        assert editor.toolbar.hidden_keys, "Prüfbreite blendet nichts aus: " + code
        assert "Mehr" not in editor.toolbar.hidden_keys, (code, editor.toolbar.hidden_keys)
        knopf = editor._toolbar_buttons["Mehr"]
        assert knopf.winfo_ismapped(), text + " fehlt"
        app.leave_compact_mode()
        run.idle()


def fall_live_titel(run):
    """Lange Titel der Live-Liste enden sichtbar mit „…“ und kehren beim Verbreitern zurück."""
    app = run.app
    quelle = seite_mit_liveliste(run, LANGER_TITEL)
    kennung = quelle["items"][0]["id"]
    app.enter_compact_mode()
    run.root.geometry("480x560")
    run.idle(6)
    baum = app.rich_note_editor.live_tree
    text = baum.item(kennung, "text")
    assert text.endswith("…"), text
    font = run.mod.ui_font_object(root=run.root, font=app.style.lookup(baum.cget("style"), "font"))
    x, y, breite, hoehe = baum.bbox(kennung, "#0")
    beginn = next(px for px in range(x, x + breite) if baum.identify_element(px, y + hoehe // 2).endswith("text"))
    frei = x + breite - beginn - font.measure(text)
    assert 0 <= frei <= font.measure("…MM") + 12, (frei, beginn, x, breite)
    assert baum.item(quelle["items"][1]["id"], "text").endswith("Kurz")
    assert app.find_item_in_lists(kennung)[0]["text"] == LANGER_TITEL
    app.leave_compact_mode()
    run.root.geometry("1280x800")
    run.idle(6)
    baum = app.rich_note_editor.live_tree
    assert baum.item(kennung, "text").endswith(LANGER_TITEL), baum.item(kennung, "text")


def fall_stundenraster_sprache(run):
    """Die Überschrift des Stundenrasters folgt der Oberflächensprache."""
    app = run.app
    for code, text in (("de", "STUNDENRASTER"), ("en", "HOUR GRID")):
        sprache(run, code)
        app.build_plan_grid()
        assert app.plan_grid_title.cget("text") == text, app.plan_grid_title.cget("text")
        app.set_today_view()
        run.idle()
        app.plan_grid_frame.pack()
        app.draw_plan_grid()
        assert app.plan_grid_title.cget("text").startswith(text)
        app.plan_grid_frame.destroy()


CASES = ("schnellerfassung_fokus", "mehr_knopf_schmal", "live_titel", "stundenraster_sprache")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--app", type=Path, default=REPO / "src/glide/app.pyw")
    parser.add_argument("--fall", choices=CASES)
    args = parser.parse_args()
    rot = 0
    for name in [args.fall] if args.fall else CASES:
        run = None
        with tempfile.TemporaryDirectory(prefix="glide-141-") as ordner:
            try:
                run = Lauf(args.app, str(Path(ordner) / "daten"))
                globals()["fall_" + name](run)
                assert not run.errors, run.errors
                print("OK", name, flush=True)
            except Exception:
                rot = 1
                print("ROT", name, traceback.format_exc().replace(str(Path.home()), "~")[-1500:], flush=True)
            finally:
                if run is not None:
                    sprache(run, "de")
                    run.ende()
    return rot


if __name__ == "__main__":
    raise SystemExit(main())
