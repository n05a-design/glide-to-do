# SPDX-License-Identifier: MPL-2.0
"""Paket Ruhige Oberfläche 3.33.21: N01 und folgende Aufgaben über echte Einstiege.

N01: Einstellung „Automatisch hell/dunkel nach System“ merkt das Paar des
gewählten Designs, wechselt bei simuliertem Systemwechsel ohne Neustart,
lässt ohne Erkennung das Design stehen, bleibt nach Neustart erhalten und
fällt bei unlesbarem Wert auf „aus“ zurück. Pixel steht in der Auswahl vorn.

--app wählt den Quellstand; mit der unveränderten 3.33.20 muss die Suite rot
sein (Gegenprobe). Künstliche Daten in einem temporären GLIDE_DATA_DIR.
"""
import argparse
from datetime import datetime, timedelta, timezone
import importlib.machinery
import importlib.util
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


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


with tempfile.TemporaryDirectory(prefix="glide-oberflaeche-") as ordner:
    os.environ["GLIDE_DATA_DIR"] = ordner
    os.environ["GLIDE_TEST_MODE"] = "1"
    loader = importlib.machinery.SourceFileLoader("glide_oberflaeche_test", str(args.app))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    # Systemerkennung vor dem ersten Fenster ersetzen: Unter Linux/Xvfb ohne
    # Fenstermanager bekommt jedes neue Hauptfenster <FocusIn>, und Glide fragt
    # dann gsettings. Ein Ersatz erst nach dem Neustart kam zu spät.
    system = {"dunkel": False}
    echte_erkennung = getattr(mod.ListApp, "system_is_dark", None)  # fehlt in 3.33.20 (Gegenprobe)
    mod.ListApp.system_is_dark = lambda self: system["dunkel"]
    fehler = []
    root = mod.tk.Tk()
    root.geometry("1280x840+20+20")
    root.report_callback_exception = lambda *exc: fehler.append(repr(exc[1]))
    app = mod.ListApp(root)
    app.show_error = app.show_warning = lambda *a, **k: fehler.append(repr(a))
    app.show_info = lambda *a, **k: None
    pruefungen = []

    def ruhe(sekunden=0.15):
        ende = time.perf_counter() + sekunden
        while time.perf_counter() < ende:
            root.update()
            time.sleep(0.01)

    def neu_starten():
        global root, app
        app.cancel_pending_callbacks()
        getattr(app, "finish_recovery_session", lambda: None)()
        app.release_data_lock()
        root.destroy()
        root = mod.tk.Tk()
        root.geometry("1280x840+20+20")
        root.report_callback_exception = lambda *exc: fehler.append(repr(exc[1]))
        app = mod.ListApp(root)
        app.show_error = app.show_warning = lambda *a, **k: fehler.append(repr(a))
        app.show_info = lambda *a, **k: None
        ruhe()

    try:
        # --- N01: Einstellung und Wechsel ohne Neustart ---------------------
        assert app.DESIGN_ORDER[0] == "pixel", app.DESIGN_ORDER
        app.set_design("glass_dark")
        ruhe()

        def einstellungen(auto, *, speichern=True):
            fenster = []

            def run_modal(dialog, *a, **k):
                fenster.append(dialog)
                dialog.update()
                dialog.settings_view.select("appearance")
                dialog.update_idletasks()
                haken = next(w for w in descendants(dialog) if w.winfo_name() == "setting_design_auto")
                assert haken.winfo_ismapped()
                if (str(haken.getvar(str(haken.cget("variable")))) in ("1", "True", "true")) != auto:
                    haken.invoke()
                if speichern:
                    dialog.settings_view.save_button.command()
                else:
                    dialog.glide_close()
            with patch.object(app, "run_modal", side_effect=run_modal):
                app.show_settings_dialog()
            ruhe()
            return fenster[0]

        einstellungen(True)
        assert app.settings["design_auto"] == {"light": "glass_light", "dark": "glass_dark"}, app.settings.get("design_auto")
        assert app.design_name() == "glass_light", app.design_name()  # System hell
        system["dunkel"] = True
        assert app.sync_system_appearance() is True and app.design_name() == "glass_dark"
        assert app.theme_name == "dark"
        assert app.sync_system_appearance() is False  # unverändert: nichts zu tun
        system["dunkel"] = None
        assert app.sync_system_appearance() is False and app.design_name() == "glass_dark"
        pruefungen.append("N01: Paar aus dem gewählten Design, Wechsel ohne Neustart, ohne Erkennung bleibt das Design")

        # Pixel ohne helles Gegenstück: bei hellem System „Hell“.
        app.set_design("pixel")
        system["dunkel"] = False
        # Fokusereignisse würden den Kontext nach dem Abbruch unabhängig vom Dialog wechseln.
        with patch.object(app, "sync_system_appearance", return_value=False):
            erstes_fenster = einstellungen(True, speichern=False)
            assert app.settings["design_auto"] == {"light": "glass_light", "dark": "glass_dark"}
            assert einstellungen(True) is erstes_fenster
        assert app.settings["design_auto"] == {"light": "light", "dark": "pixel"}
        assert app.design_name() == "light"
        system["dunkel"] = True
        app.sync_system_appearance()
        assert app.design_name() == "pixel"
        pruefungen.append("N01: Pixel folgt dem System mit „Hell“ als hellem Gegenstück")

        # Neustart: Wahl bleibt; ausschalten beendet das Folgen.
        neu_starten()
        assert app.settings["design_auto"] == {"light": "light", "dark": "pixel"} and app.design_name() == "pixel"
        einstellungen(False)
        assert "design_auto" not in app.settings
        system["dunkel"] = False
        assert app.sync_system_appearance() is False and app.design_name() == "pixel"
        normal = mod.ListApp.normalize_settings_330({"design_auto": {"light": "weg", "dark": "pixel"}})
        assert "design_auto" not in normal
        echte = echte_erkennung(app)
        assert echte in (True, False, None), echte
        pruefungen.append("N01: Wahl übersteht Neustart; aus beendet das Folgen; Unlesbares ergibt aus")

        # --- Hinzufügen folgt der Themenfarbe --------------------------------
        liste = app.new_list_object("Umschalter", [app.new_item("Punkt")])
        app.lists.append(liste)
        app.save_items()
        for design in app.DESIGN_ORDER:
            app.settings["accent_color"] = "clear"
            app.set_design(design)
            app.set_active_list(liste["id"])
            ruhe(0.05)
            theme = app.theme
            assert theme["add"] == theme["ui_accent"], design
            assert theme["confirm"] != theme["delete"], design
            assert mod.contrast_ratio(theme["active_text"], theme["active"]) >= 4.5, design
            if app.design_info()["layer"] != "minimal":
                # In den Minimaldesigns ist alles grau; sonst unterscheiden sich die Rollen.
                assert theme["active"] not in (theme["add"], theme["selection"]), design
            assert app.list_view_button.active_fill == theme["selection"], design
            assert app.table_button.active_fill is None and app.board_button.active_fill is None, design
            plus = app.add_button
            assert app.button_color_key(plus.color_key if hasattr(plus, "color_key") else "add", "+") == "add"
        app.set_design("glass_dark")
        switches = (app.list_view_button, app.table_button, app.board_button)
        for button, mode in zip(switches[1:] + switches[:1], ("table", "board", "list")):
            button.command()
            ruhe()
            assert app._view_switch_active == mode
            assert [switch for switch in switches if switch.active_fill is not None] == [button]
            for state in ("aktiv", "hover"):
                fill, foreground = button.state_colors(state)
                assert fill == app.theme["selection"]
                assert mod.contrast_ratio(foreground, fill) >= 4.5
            button.event_generate("<Enter>")
            ruhe(0.05)
            expected = app.theme["selection"].lower()
            shapes = [part for part in button.find_all() if button.type(part) == "polygon"]
            surface = next(part for part in shapes if button.itemcget(part, "fill").lower() == expected)
            assert button.itemcget(surface, "outline").lower() == expected, mode
            button.event_generate("<Leave>")
            button.focus_force()
            ruhe(0.05)
            shapes = [part for part in button.find_all() if button.type(part) == "polygon"]
            surface = next(part for part in shapes if button.itemcget(part, "fill").lower() == expected)
            assert button.itemcget(surface, "outline").lower() == expected, mode
            assert any(not button.itemcget(part, "fill")
                       and mod.contrast_ratio(button.itemcget(part, "outline"), expected) >= 3
                       for part in shapes if part != surface), mode
        pruefungen.append("Liste, Tabelle und Pinnwand: Themenfarbe und lesbares Symbol auch beim Überfahren")

        # --- U05r: Gismo-Kachel in Ruhe ohne Knöpfe ----------------------------
        # Gismo gehört nicht zum frischen Standard. Das Szenario prüft
        # ausdrücklich eine persönliche Auswahl mit eingeblendeter Begleiterkachel.
        app.settings["home_tile_order"] = mod.glide_home.ordered([])
        app.settings["home_tiles_hidden"] = [
            key for key in app.settings.get("home_tiles_hidden", []) if key != "mascot"
        ]
        app.set_home_view()
        ruhe(0.3)
        leiste = app._mascot_care_bar
        kachel = leiste.master
        texte = [w.text for w in descendants(leiste) if isinstance(w, mod.RoundedButton)]
        # B03 (15.10.2026): kein Umbenennen und kein Spielereien-Schalter mehr.
        assert texte == ["Füttern", "Spielen", "Ruhen"], texte
        assert leiste.winfo_manager() == "", "Pflegeknöpfe im Ruhezustand sichtbar"
        hoehe = kachel.winfo_height()
        neubau = []
        bauen = app.refresh_home
        app.refresh_home = lambda: neubau.append(True)
        kachel.event_generate("<Enter>")
        ruhe(0.05)
        assert leiste.winfo_manager() == "place" and kachel.winfo_height() == hoehe, (leiste.winfo_manager(), hoehe)
        figur = next(w for w in descendants(kachel) if isinstance(w, mod.MascotCanvas))
        app.root.focus_set()
        # Die App prüft beim Leave zusätzlich die echte Zeigerposition. Ein
        # synthetisches Leave allein bewegt den Mac-Zeiger nicht aus der Kachel.
        root.event_generate("<Motion>", x=1, y=1, warp=True)
        kachel.event_generate("<Leave>")
        ruhe(0.25)
        assert leiste.winfo_manager() == "", "Leiste bleibt nach dem Verlassen stehen"
        figur.event_generate("<FocusIn>")
        ruhe(0.05)
        assert leiste.winfo_manager() == "place", "Tastaturfokus zeigt die Leiste nicht"
        assert all(int(str(w.cget("takefocus")) or 0) for w in descendants(leiste)
                   if isinstance(w, mod.RoundedButton)), "Pflegeknöpfe nicht per Tastatur erreichbar"
        assert neubau == [], "Überfahren baute die Startseite neu"
        app.refresh_home = bauen
        pruefungen.append("U05r: Gismo-Kachel in Ruhe nur Figur und Balken; Überfahren und Fokus zeigen die Pflege "
                          "ohne Höhenänderung und ohne Neuaufbau")

        # --- U09: eine Zeile über der Pinnwand ---------------------------------
        label = app.new_label_object("Wichtig")
        app.labels.append(label)
        pinnwand = app.new_list_object("Pinnwand", [app.new_item(f"Karte {i}", labels=[label["id"]] if i == 0 else [])
                                                     for i in range(3)])
        app.lists.append(pinnwand)
        app.save_items()
        app.set_active_list(pinnwand["id"])
        app.open_board_view()
        ruhe(0.3)
        w = app.workspace
        oben = w.canvas.winfo_rooty() - w.bar.winfo_rooty()
        auswahl = [x for x in descendants(w.body) if isinstance(x, mod.AppOptionMenu)]
        assert not auswahl, [x.options for x in auswahl]  # keine zweite Zeile mit Auswahlfeldern
        texte = [getattr(x, "text", "") for x in descendants(w.bar)]
        assert "Mehr" in texte and "Raster" in texte and "Vorschau" not in texte, texte
        menu = w.board_settings_menu(root)
        eintraege = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1) if menu.type(i) != "separator"]
        assert eintraege[:5] == ["Anordnung", "Labelfilter", "Kartengröße", "Verbindungsart", "Zoom"], eintraege
        assert any("Navigator" in e for e in eintraege) and any("Bildvorschau" in e for e in eintraege)
        zoom = menu.nametowidget(menu.entrycget(4, "menu"))
        zoom.invoke([zoom.entrycget(i, "label").strip(" ✓") for i in range(zoom.index("end") + 1)].index("150 %"))
        ruhe(0.2)
        assert w.board()["zoom"] == 150, w.board().get("zoom")
        menu = w.board_settings_menu(root)
        filtermenu = menu.nametowidget(menu.entrycget(1, "menu"))
        filtermenu.invoke([filtermenu.entrycget(i, "label").strip(" ✓") for i in range(filtermenu.index("end") + 1)].index("Wichtig"))
        ruhe(0.2)
        assert w.filter_label == label["id"], w.filter_label
        mehr = next(x for x in descendants(w.bar) if getattr(x, "text", "") == "Mehr")
        assert mehr.active_fill == app.theme["active"], "aktiver Labelfilter nicht sichtbar"
        w.set_label_filter("")
        pruefungen.append(f"U09: Pinnwand mit einer Werkzeugzeile ({oben} px bis zur Fläche), seltene Einstellungen "
                          "im Menü „…“, aktiver Labelfilter markiert")

        # --- U18/D71: Seitentitel nur im Kopf, Schreibhinweis in leerer Seite ---
        # Bis 07.11.2026 stand der Titel zusätzlich über der Lesespalte; der Inhaber
        # befand das als doppelt (D71). Umbenennen geht über den Kopftitel.
        earlier = (datetime.now(timezone.utc) - timedelta(hours=2, minutes=10)).isoformat(timespec="seconds")
        seite = app.new_list_object("Wochenbericht", [], list_kind=app.LIST_KIND_PAGE, updated_at=earlier)
        app.lists.append(seite)
        app.save_items()
        app.set_active_list(seite["id"])
        ruhe(0.3)
        editor = app.rich_note_editor
        assert isinstance(editor, mod.PageEditor) and not isinstance(editor, mod.NoteEditor)
        assert not editor.TITLE_IN_CONTENT
        assert not editor.title_label.winfo_manager(), "Seitentitel steht doppelt im Inhalt"
        assert app.title_label.cget("text").startswith("Wochenbericht"), app.title_label.cget("text")
        assert editor._placeholder.winfo_manager() == "place"
        edit_chip = next(w for w in app.page_chip_row.winfo_children()
                         if str(w.cget("text")) == "Vor 2 Stunden bearbeitet")
        assert edit_chip.winfo_manager() == "pack"
        expected = datetime.fromisoformat(earlier).astimezone().isoformat(sep=" ", timespec="seconds")
        assert expected in edit_chip._glide_tooltip["source"]
        menu = editor.build_page_menu()
        with patch.object(app, "show_info") as info:
            action = next(i for i in range(menu.index("end") + 1)
                          if menu.type(i) == "command" and menu.entrycget(i, "label") == "Bearbeitungszeit anzeigen")
            menu.invoke(action)
            # Menübefehle laufen nach dem Schließen des Menüs (verzögerter Aufruf).
            ruhe(0.1)
            info.assert_called_once_with("Letzte Bearbeitung", expected)
        menu.destroy()
        editor.text.focus_set()
        editor.text.insert("1.0", "Erster Satz")
        editor.text.event_generate("<<Modified>>")
        ruhe(0.6)
        assert editor._placeholder.winfo_manager() == "", "Hinweis bleibt beim Tippen stehen"
        editor.flush()
        ruhe(0.1)
        gespeichert = app.page_entry(seite["id"]).get("rich_note") or {}
        assert gespeichert.get("text") == "Erster Satz", gespeichert  # Hinweis und Titel nicht im Text
        assert not edit_chip.winfo_exists()
        assert any(w.cget("text") == "Gerade bearbeitet" for w in app.page_chip_row.winfo_children())

        # Der echte Umbenennen-Weg über den Kopftitel; nur der Dialog liefert die neue Eingabe.
        with patch.object(app, "themed_page_details_dialog",
                          side_effect=lambda *a, **k: {"title": "Monatsbericht"}) as dialog:
            # Tk erlaubt kein event_generate mit Double; der gebundene Weg ist edit_title.
            assert app.title_label.bind("<Double-Button-1>")
            app.edit_title()
            ruhe(0.2)
        assert dialog.call_count == 1, dialog.call_count
        assert app.get_display_title().startswith("Monatsbericht"), app.get_display_title()
        assert app.title_label.cget("text").startswith("Monatsbericht"), app.title_label.cget("text")
        notiz = app.new_list_object("Notiz", [], list_kind=app.LIST_KIND_NOTE)
        app.lists.append(notiz)
        app.save_items()
        app.set_active_list(notiz["id"])
        ruhe(0.2)
        assert app.rich_note_editor.title_label is None, "Notizen zeigen keinen zweiten Titel"
        assert all("bearbeitet" not in w.cget("text").lower() for w in app.page_chip_row.winfo_children())
        pruefungen.append("U18/D71: Seitentitel nur im Kopf, Doppelklick dort benennt über den bestehenden Weg um, "
                          "Schreibhinweis nur leer und nie gespeichert; Notizen unverändert")

        # --- OB05: schmale Seitenleiste ------------------------------------------
        app.set_home_view()
        ruhe(0.2)
        assert app.sidebar_shell.winfo_ismapped() and not app.sidebar_rail.winfo_ismapped()
        kopf = app.header_controls.winfo_rooty()
        inhalt_vorher = app.content_frame.winfo_width()
        app.set_pinned("list", pinnwand["id"], True)
        aktionen = {eintrag["id"] for eintrag in app.app_action_entries()}
        assert "toggle_sidebar_narrow" in aktionen
        app.toggle_sidebar_narrow()
        ruhe(0.2)
        assert app.sidebar_rail.winfo_ismapped() and not app.sidebar_frame.winfo_ismapped()
        assert app.workspace_host.sidebar_state == "compact" and app.sidebar_shell.winfo_width() == app.SIDEBAR_RAIL_WIDTH
        assert app.header_controls.winfo_rooty() == kopf, "Kopf springt"
        assert app.content_frame.winfo_width() > inhalt_vorher
        knoepfe = app.sidebar_rail_buttons
        titel = [k.rail_title for k in knoepfe]
        systemzeilen = len(app.system_listbox.get_children(""))
        assert len(knoepfe) == systemzeilen + len(app.pinned_pages()) + 1, titel
        assert any(t.startswith("Heute") for t in titel) and "Pinnwand" in titel, titel
        assert all(int(str(k.cget("takefocus")) or 0) for k in knoepfe)
        assert all("<Key-Down>" in k.bind() and "<Key-Return>" in k.bind() for k in knoepfe)
        heute = next(k for k in knoepfe if k.rail_title.startswith("Heute"))
        heute.event_generate("<Button-1>")
        ruhe(0.3)
        assert app.view_mode == app.PLAN_DAY_VIEW, app.view_mode
        heute = next(k for k in app.sidebar_rail_buttons if k.rail_title.startswith("Heute"))
        assert heute.cget("bg") == app.theme["selection"], "geöffnete Ansicht nicht markiert"
        app.toggle_sidebar()  # ausblenden …
        ruhe(0.1)
        assert not app.sidebar_rail.winfo_ismapped() and not app.sidebar_shell.winfo_ismapped()
        app.toggle_sidebar()  # … und wieder schmal einblenden
        ruhe(0.1)
        assert app.sidebar_rail.winfo_ismapped()
        assert app.load_settings().get("sidebar_narrow") is True
        app.set_design("pixel")
        ruhe(0.2)
        assert app.sidebar_rail_buttons and app.sidebar_rail_buttons[0].winfo_exists()
        app.toggle_sidebar_narrow()
        ruhe(0.2)
        assert app.sidebar_shell.winfo_ismapped() and app.sidebar_frame.winfo_ismapped() and not app.sidebar_rail.winfo_ismapped()
        pruefungen.append("OB05: schmale Seitenleiste mit Systemsymbolen und Angeheftetem, Hinweis mit Titel, "
                          "öffnet Ansichten, Tastaturbindungen, gemerkt, Kopf ruhig, Wechsel zurück")

        # --- W05: Dialoge nach Mindestbreite, Knopfreihe rechts -----------------
        app.set_active_list(liste["id"])
        ruhe(0.1)
        gemessen = {}

        def dialog_messen(name):
            def run_modal(dialog, *a, **k):
                for _ in range(25):
                    dialog.update()
                knoepfe = [w for w in descendants(dialog) if isinstance(w, mod.RoundedButton)]
                rechts = max(w.winfo_rootx() + w.winfo_width() for w in knoepfe) - dialog.winfo_rootx()
                gemessen[name] = (dialog.winfo_width(), rechts)
                dialog.destroy()
            return run_modal
        with patch.object(app, "run_modal", side_effect=dialog_messen("spalten")):
            app.show_table_columns_dialog()
        with patch.object(app, "run_modal", side_effect=dialog_messen("ki")):
            app.show_exchange_export_dialog()
        ruhe(0.1)
        for name, (breite, rechts) in gemessen.items():
            assert breite <= 760, (name, breite)  # 3.33.20: 1251 bzw. 1504 px
            assert breite - rechts <= 40, (name, breite, rechts)  # Knöpfe rechts
        pruefungen.append("W05: „Tabellenspalten“ und „Für KI bereitstellen“ nach Mindestbreite "
                          f"({', '.join(str(b) for b, _r in gemessen.values())} px), Knopfreihe rechts")

        ruhe(0.2)
        assert not fehler, fehler
        print("test_oberflaeche33321: OK; " + "; ".join(pruefungen))
    finally:
        try:
            app.cancel_pending_callbacks()
            getattr(app, "finish_recovery_session", lambda: None)()
            app.release_data_lock()
        except Exception:
            pass
        try:
            root.destroy()
        except mod.tk.TclError:
            pass
