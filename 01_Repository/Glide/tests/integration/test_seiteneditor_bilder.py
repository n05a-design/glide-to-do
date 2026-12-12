# SPDX-License-Identifier: MPL-2.0
"""Seiteneditor: Mehrfach-Bildeinfügen, Cursor, Ansicht und Ziehabbruch (12.12.2026).

Fehlerbild: Nach dem Einfügen mehrerer Bilder blieb das letzte Bild ausgewählt
(blauer Rahmen) und hielt den Fokus; der Textcursor stand noch an der alten
Stelle. Beim Weiterschreiben sprang die Ansicht dorthin zurück (nach oben).

Prüft in Hell und Dunkel und bei zwei Fenstergrößen: ein Bild und mehrere
Bilder, Einfügen an Anfang, Mitte und Ende, in gescrolltem Editor, Weiter-
schreiben ohne Sprung, Fokus im Text, keine Bildauswahl und keine Ziehmarke,
Abbruch eines Ziehvorgangs mit Escape, Rückgängig/Wiederholen, Speichern und
erneutes Öffnen, keine Callbackfehler. Nur künstliche Daten.
"""
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src/glide"))
sys.dont_write_bytecode = True

with tempfile.TemporaryDirectory(prefix="glide-seitenbilder-") as ordner:
    os.environ["GLIDE_DATA_DIR"] = ordner
    os.environ["GLIDE_TEST_MODE"] = "1"
    loader = importlib.machinery.SourceFileLoader("glide_seitenbilder", str(REPO / "src/glide/app.pyw"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    root = mod.tk.Tk()
    fehler = []
    root.report_callback_exception = lambda *args: fehler.append(args)
    app = mod.ListApp(root)
    app.show_info = app.show_warning = app.show_error = lambda *args, **kwargs: None

    def ruhe(runden=8):
        for _ in range(runden):
            root.update_idletasks()
            root.update()

    pfade = []
    for i in range(3):
        datei = Path(ordner, f"bild{i}.png")
        foto = mod.tk.PhotoImage(master=root, width=120, height=80)
        foto.put("#3366CC", to=(0, 0, 120, 80))
        foto.write(str(datei), format="png")
        pfade.append(str(datei))

    text = "# Bilder\n\n" + "\n\n".join(f"Absatz {i}. " + "Lorem ipsum dolor sit amet. " * 12 for i in range(30))
    seite = app.new_page_from_markdown(text)

    def pruefe_abschluss(editor, neu, anzahl, vorher_y, ort):
        """Nach dem Einfügen: Auswahl weg, Fokus im Text, Cursor im Sichtbereich, keine Marken."""
        t = editor.text
        assert len(neu) == anzahl, (ort, neu)
        assert editor.selected_image is None, (ort, "Bild bleibt ausgewählt")
        assert root.focus_get() is t, (ort, "Fokus nicht im Text", root.focus_get())
        assert not any(w.winfo_class() == "Frame" and w is not getattr(editor, "_corner_cover", None)
                       and w.winfo_ismapped() and w.winfo_width() <= 3 for w in t.winfo_children()), (ort, "Ziehmarke")
        assert editor._image_drag is None, (ort, "Ziehzustand")
        assert t.dlineinfo("insert") is not None, (ort, "Cursor nicht sichtbar")
        # Ein Schreibschritt darf die Ansicht nicht verschieben.
        vorher = int(t.index("@0,0").split(".")[0])
        t.insert("insert", "x")
        editor.flush()
        ruhe(20)
        jetzt = int(t.index("@0,0").split(".")[0])
        assert abs(jetzt - vorher) <= 3, (ort, "Ansicht springt beim Weiterschreiben", vorher, jetzt)
        assert t.dlineinfo("insert") is not None, (ort, "Cursor nach dem Tippen nicht sichtbar")
        assert not fehler, (ort, fehler)

    try:
        for design in ("light", "dark"):
            app.set_design(design)
            for groesse in ("1280x860+0+30", "900x640+0+30"):
                root.geometry(groesse)
                ruhe()
                ort = f"{design} {groesse}"
                app.set_active_list(seite["id"])
                ruhe()
                editor = app.rich_note_editor
                assert isinstance(editor, mod.PageEditor)
                t = editor.text
                t.mark_set("insert", "3.0")
                t.yview_moveto(0.55)
                ruhe()
                # Mehrere Bilder in gescrolltem Editor, Cursor weit entfernt (Auslöser des Sprungs).
                y0 = t.yview()[0]
                neu = editor.insert_images(pfade, t.index("@200,300"))
                ruhe()
                pruefe_abschluss(editor, neu, 3, y0, ort + " mehrere gescrollt")
                assert t.yview()[0] > 0.3, (ort, "Ansicht nach oben gesprungen", t.yview()[0])
                # Einzelnes Bild am Anfang, in der Mitte und am Ende.
                for stelle in ("1.0", "40.0", "end"):
                    t.see(stelle if stelle != "end" else "end -1c")
                    ruhe()
                    neu = editor.insert_images(pfade[:1], stelle if stelle != "end" else "end -1c")
                    ruhe()
                    pruefe_abschluss(editor, neu, 1, None, ort + " einzeln " + stelle)
                # Fokuswechsel in ein Bild und zurück: Auswahl endet beim Tippen.
                schluessel = editor.image_keys()[0]
                editor.select_image(schluessel)
                ruhe()
                assert editor.selected_image == schluessel
                t.focus_set()
                t.event_generate("<KeyPress>", keysym="a")
                ruhe()
                assert editor.selected_image is None, (ort, "Tippen beendet die Bildauswahl nicht")
                # Abbruch eines Ziehvorgangs mit Escape: Marke und Zustand weg, Bild bleibt.
                bilder_vorher = set(editor.image_keys())
                t.see(t.tag_ranges(schluessel)[0])
                ruhe()
                editor.select_image(schluessel)
                view = editor._image_views[schluessel]
                view.focus_force()
                ruhe()
                assert view.winfo_ismapped(), (ort, "Bild für den Ziehtest nicht sichtbar")
                editor.image_press(schluessel, SimpleNamespace(x=5, y=5, x_root=400, y_root=400))
                editor.image_motion(schluessel, SimpleNamespace(x=5, y=5, x_root=500, y_root=450))
                assert editor._image_drag and editor._image_drag.get("marke") is not None
                marke = editor._image_drag["marke"]
                view.event_generate("<Escape>")
                ruhe()
                assert editor._image_drag is None and not marke.winfo_exists(), (ort, "Ziehen nicht abgebrochen")
                assert set(editor.image_keys()) == bilder_vorher
                view.event_generate("<Escape>")
                ruhe()
                assert editor.selected_image is None, (ort, "zweites Escape hebt die Auswahl nicht auf")
                assert view.winfo_ismapped() or view.winfo_exists()
            # Entfernen, Rückgängig/Wiederholen.
            editor.flush()
            anzahl = len(editor.image_keys())
            letzter = editor.image_keys()[-1]
            editor.remove_image(letzter)
            ruhe()
            assert len(editor.image_keys()) == anzahl - 1
            editor.undo()
            ruhe()
            assert len(editor.image_keys()) == anzahl, (design, "Rückgängig")
            editor.redo()
            ruhe()
            assert len(editor.image_keys()) == anzahl - 1, (design, "Wiederholen")
            editor.undo()
            ruhe()
        # Speichern und erneutes Öffnen: Bilder und Text bleiben, keine Auswahl.
        editor.flush()
        app.save_items()
        zahl = len(seite["rich_note"]["images"])
        andere = app.new_page_from_markdown("# Andere\n\nText")
        ruhe()
        app.set_active_list(seite["id"])
        ruhe()
        editor = app.rich_note_editor
        assert len(editor.image_keys()) == zahl and editor.selected_image is None
        assert "Absatz 29." in editor.text.get("1.0", "end")
        assert not fehler, fehler
        print("OK: Seiteneditor-Bilder, Cursor, Ansicht, Ziehabbruch, Undo/Redo, Hell/Dunkel, zwei Fenstergrößen")
    finally:
        try:
            root.destroy()
        except Exception:
            pass
