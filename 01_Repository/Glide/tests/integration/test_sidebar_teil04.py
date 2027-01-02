# SPDX-License-Identifier: MPL-2.0
"""NAV-01 bis NAV-04 und DESIGN-01/02 auf der echten Tk-Oberfläche."""
import argparse
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("--app", type=Path, default=REPO / "src/glide/app.pyw")
args = parser.parse_args()
sys.path.insert(0, str(args.app.parent))

with tempfile.TemporaryDirectory(prefix="glide-teil04-") as directory:
    os.environ["GLIDE_DATA_DIR"] = directory
    os.environ["GLIDE_TEST_MODE"] = "1"
    loader = importlib.machinery.SourceFileLoader("glide_inline_teil04", str(args.app))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    errors = []

    def open_app():
        root = mod.tk.Tk()
        root.geometry("1280x840+20+20")
        root.report_callback_exception = lambda *_exc: errors.append(repr(_exc[1]))
        app = mod.ListApp(root)
        app.show_error = lambda *a, **k: errors.append(repr(a))
        app.show_warning = lambda *a, **k: errors.append(repr(a))
        return root, app

    def settle(seconds=0.25):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            root.update()
            time.sleep(0.01)
        assert not errors, errors


    root, app = open_app()
    try:
        page = app.new_list_object("Projektseite", [], list_kind="page")
        note = app.new_list_object("Planungsnotiz", [], list_kind="note")
        app.lists.extend((page, note))
        assert app.save_items()
        app.set_home_view()
        settle()
        plus = app.add_pages_button
        assert plus.winfo_width() == plus.winfo_height() == 28
        home = (app.overview_search_border.winfo_rooty(), app.overview_search_border.winfo_height(),
                app.overview_search_entry.winfo_rooty(), app.overview_search_entry.winfo_x())
        app.set_plan_day_view()
        settle()
        today = (app.search_border.winfo_rooty(), app.search_border.winfo_height(),
                 app.search_entry.winfo_rooty(), app.search_entry.winfo_x())
        assert today == home, (today, home)
        opened = []
        build_menu = app.build_sidebar_section_menu

        def build_observed_menu(key):
            menu = build_menu(key)
            def record(x, y):
                opened.append((key, x, y, menu.index("end")))
            menu.tk_popup = record
            return menu

        app.build_sidebar_section_menu = build_observed_menu
        heading = app.pages_title
        prior_selection = app.pages_listbox.selection()
        heading.event_generate("<Button-3>", x=8, y=6)
        heading.focus_force()
        heading.event_generate("<Shift-F10>")
        settle()
        assert [entry[0] for entry in opened] == ["pages", "pages"], opened
        assert all(entry[3] >= 6 for entry in opened)
        assert app.pages_listbox.selection() == prior_selection
        app.build_sidebar_section_menu = build_menu
        assert app.change_sidebar_preference("sidebar_open_targets", {"pages": "side"})
        settle()
        iid = "list:" + page["id"]
        assert app.pages_listbox.exists(iid), app.sidebar_iid_to_row
        app.pages_listbox.focus_force()
        app.pages_listbox.focus(iid)
        app.pages_listbox.selection_set(iid)
        app.pages_listbox.event_generate("<<TreeviewSelect>>")
        settle()
        assert app.side_view_entry() is not None, (app.settings.get("sidebar_open_targets"),
            app.view_mode, app.pages_listbox.selection(), app._updating_sidebar,
            getattr(app, "_sidebar_context_selection", None), getattr(app, "_sidebar_board_drag", None))
        assert app.side_view_entry()["id"] == page["id"]
        assert app.view_mode == app.PLAN_DAY_VIEW
        app.close_side_view()
        assert app.change_sidebar_preference("sidebar_section_order", ["notes", "lists", "drawings", "pages"])
        settle()
        assert app.notes_title_row.winfo_y() < app.sidebar_title_row.winfo_y() < app.pages_title_row.winfo_y()
        app.show_info = lambda *_args, **_options: None
        app.hide_sidebar_section("lists")
        settle()
        assert not app.sidebar_title_row.winfo_ismapped()
        assert not app.sidebar_listbox.winfo_ismapped()
        app.change_sidebar_preference("sidebar_sections_visible", {})
        settle()
        assert app.sidebar_title_row.winfo_ismapped()
        app.ask_yes_no = lambda *_args: False
        assert not app.move_sidebar_roots("notes", "lists")
        assert app.sidebar_section_for("list", note["id"]) == "notes"
        app.ask_yes_no = lambda *_args: True
        save_settings = app.save_settings
        undo_depth = len(app.undo_stack)
        app.save_settings = lambda **_kwargs: False
        assert not app.move_sidebar_roots("notes", "lists")
        app.save_settings = save_settings
        assert len(app.undo_stack) == undo_depth
        assert app.sidebar_section_for("list", note["id"]) == "notes"
        assert app.move_sidebar_roots("notes", "lists")
        settle()
        assert app.sidebar_listbox.exists("list:" + note["id"])
        assert not app.notes_listbox.exists("list:" + note["id"])
        assert app.sidebar_policy().entries[note["id"]]["list_kind"] == "note"
        app.undo_last_change()
        settle()
        assert app.notes_listbox.exists("list:" + note["id"])
        app.redo_last_change()
        settle()
        assert app.sidebar_listbox.exists("list:" + note["id"])
        assert app.load_settings()["sidebar_open_targets"]["pages"] == "side"
        assert app.load_settings()["sidebar_locations"]["list:" + note["id"]] == "lists"
        app.show_info = lambda title, info: inventory.append((title, info))
        inventory = []
        app.show_sidebar_section_inventory("lists")
        assert inventory and str(len(app.sidebar_section_roots("lists"))) in inventory[0][1]
        first = app.new_folder_object("Erster Ordner")
        second = app.new_folder_object("Zweiter Ordner")
        app.folders.extend((first, second))
        assert app.save_items()
        settle()
        tree = app.sidebar_listbox
        first_iid, second_iid = ("folder:" + folder["id"] for folder in (first, second))

        def point(iid, fraction):
            x, y, _width, height = tree.bbox(iid)
            x += 20
            y += int(height*fraction)
            return SimpleNamespace(widget=tree, x=x, y=y, state=0,
                x_root=tree.winfo_rootx()+x, y_root=tree.winfo_rooty()+y)

        app.on_sidebar_drag_start(point(first_iid, .5))
        for fraction, zone in ((.1, "before"), (.5, "into"), (.9, "after")):
            pointer = point(second_iid, fraction)
            app.on_sidebar_drag_motion(pointer)
            settle()
            assert app.sidebar_drop_placement(("folder", first["id"]), tree, second_iid,
                ("folder", second["id"]), pointer) == zone
            assert app._sidebar_drag_indicator.winfo_ismapped()
            assert app.get_folder(first["id"]).get("parent_id") is None
        app.cancel_sidebar_drag()
        assert app._sidebar_drag_indicator is None
        app.on_sidebar_drag_start(point(first_iid, .5))
        app.on_sidebar_drag_motion(point(second_iid, .5))
        app.on_sidebar_drag_end(point(second_iid, .5))
        settle()
        assert app.get_folder(first["id"])["parent_id"] == second["id"]
        pointer = point(first_iid, .5)
        assert app.sidebar_drop_placement(("folder", second["id"]), tree, first_iid,
            ("folder", first["id"]), pointer) is None
        app.undo_last_change()
        settle()
        assert app.get_folder(first["id"]).get("parent_id") is None

        # --- D116: Standardsymbol je Objektart in der Seitenleiste, Vorrang des eigenen Symbols --------
        symbols = mod.glide_standard_symbols
        sprachen = {}
        for art in ("tasks", "note", "drawing", "page", "gallery"):
            sprachen[art] = app.new_list_object("Symbol " + art, [], list_kind=art)
            app.lists.append(sprachen[art])
        ordner = {art: app.new_folder_object("Symbol " + art, folder_kind=art) for art in ("standard", "library", "journal")}
        app.folders.extend(ordner.values())
        eigenes = app.new_list_object("Eigenes Symbol", [], list_kind="note")
        eigenes["icon"] = mod.glide_drawing.DrawingModel.blank(16).to_document()
        app.lists.append(eigenes)
        assert app.save_items()
        app.update_sidebar_list()
        settle()
        def arten():
            """Standardsymbol-Art je Zeile der Seitenleistenbäume ('' = Bild fremder Art, None = ohne Bild)."""
            namen = {str(bild): schluessel[0] for schluessel, bild in app.root._standard_symbol_cache.items()}
            gefunden = {}
            for baum in app.sidebar_trees():
                stapel = list(baum.get_children(""))
                while stapel:
                    iid = stapel.pop()
                    bild = baum.item(iid, "image")
                    gefunden[iid] = (namen.get(str(bild[0]), "") if bild else None)
                    stapel.extend(baum.get_children(iid))
            return gefunden
        gefunden = arten()
        for art, eintrag in sprachen.items():
            assert gefunden["list:" + eintrag["id"]] == art, (art, gefunden.get("list:" + eintrag["id"]))
        for art, kind in (("standard", "folder"), ("library", "library"), ("journal", "journal")):
            assert gefunden["folder:" + ordner[art]["id"]] == kind, (art, gefunden.get("folder:" + ordner[art]["id"]))
        assert len({gefunden["folder:" + o["id"]] for o in ordner.values()}) == 3, 'Ordner, Buch und Notizbuch sind unterscheidbar'
        assert gefunden["list:" + eigenes["id"]] == "", 'eigenes Symbol hat Vorrang und bleibt unverändert'
        eingang = next(entry for entry in app.lists if app.is_inbox_list(entry))
        assert app.sidebar_row_icon(("list", eingang["id"])) == app.ICONS["inbox"]
        assert gefunden.get("list:" + eingang["id"]) is None, 'der Eingang behält sein Systemzeichen'
        # Standardbilder folgen dem Thema: Farbe, Maßstab und Abstand sind Teil des Zwischenspeichers.
        assert {k[1] for k in app.root._standard_symbol_cache} == {app.theme["muted"], app.theme["selection_text"]}
        # Gewählte Zeile: eigenes Bild in selection_text (Kontrast der Zeichnung gegen die Auswahl >= 3:1, WCAG 1.4.11).
        baum = app.sidebar_trees()[0]
        zeile = next(i for i in baum.get_children("") if baum.item(i, "image"))
        zustaende = baum.item(zeile, "image")
        assert len(zustaende) == 3 and str(zustaende[1]) == "selected" and str(zustaende[0]) != str(zustaende[2]), zustaende
        # Produktive Farben (mit lesbaren Rollen und gewählter Akzentfarbe): jedes Design, jede Akzentfarbe.
        urspruenglich = (app.settings.get("accent_color"), app.settings.get("design"))
        kombinationen = 0
        for entwurf in app.DESIGN_ORDER:
            for _bezeichnung, akzent in app.ACCENT_COLOR_CHOICES:
                app.settings["accent_color"] = akzent
                app.set_design(entwurf, apply_now=True)
                thema = app.theme
                assert mod.contrast_ratio(thema["selection_text"], thema["selection"]) >= 3.0, ('Symbol in gewählter Zeile', entwurf, akzent)
                assert mod.contrast_ratio(thema["muted"], thema["card"]) >= 3.0, ('Symbol in Ruhezeile', entwurf, akzent)
                assert mod.contrast_ratio(thema["muted"], thema["hover"]) >= 3.0, ('Symbol in überfahrener Zeile', entwurf, akzent)
                kombinationen += 1
        assert kombinationen >= 40, kombinationen
        app.settings["accent_color"] = urspruenglich[0] or "accent"
        app.set_design(urspruenglich[1] or app.DESIGN_DEFAULT, apply_now=True)
        # Fehlt die Vorlage einer Art, entsteht ein einheitliches neutrales Bild statt eines Fehlers.
        assert mod.glide_standard_symbols.art_for("unbekannt") == mod.glide_standard_symbols.NEUTRAL_ART
        # Entfernen des eigenen Symbols stellt das Standardsymbol wieder her; gespeichert wird nichts Zusätzliches.
        del eigenes["icon"]
        app.update_sidebar_list()
        settle()
        assert arten()["list:" + eigenes["id"]] == "note"
        assert "standard_symbol" not in eigenes and "symbol" not in eigenes
        # Schnellsuche und Angeheftet verwenden dieselbe Auflösung wie die Seitenleiste.
        treffer = app.quick_open_results("Symbol library") if hasattr(app, "quick_open_results") else None
        if treffer:
            zeilen = treffer[0] if isinstance(treffer, tuple) else treffer
            assert any(app.ICONS["library"] == row.get("symbol") for row in zeilen), zeilen

        # HQA-017: Alle Zeilen der obersten Ebene teilen eine Text- und eine Symbolachse.
        # Gemessen wird der Textbeginn einschließlich Rahmen und Innenabstand des Labels
        # (Vorgabe je Plattform verschieden), nicht die Außenkante des Widgets.
        def label_text_x(label):
            return label.winfo_rootx() + sum(
                label.winfo_pixels(label.cget(name)) for name in ("borderwidth", "padx", "highlightthickness"))

        def center_x(widget):
            return widget.winfo_rootx() + widget.winfo_width() / 2

        def sidebar_axes():
            system = app.system_listbox
            text, symbol = {}, {}
            if system.winfo_manager():
                for iid in system.get_children(""):
                    x, y, width, height = system.bbox(iid, "title")
                    # ttk rückt den Zelltext um feste 4 px ein; identify trifft ihn ab dem Pixel danach.
                    if mod.tk.TkVersion < 9:
                        first = next(px for px in range(x, x + width)
                                     if system.identify_element(px, y + height // 2) == "text")
                        assert first - x - 4 in (0, 1), (iid, first, x)
                    text[iid] = system.winfo_rootx() + x + 4
                for item in system.icon_canvas.find_all():
                    if system.icon_canvas.type(item) != "rectangle":
                        symbol["system:%s" % item] = system.icon_canvas.winfo_rootx() + system.icon_canvas.coords(item)[0]
            else:
                views = app.views_collapsed_header
                text["views"] = label_text_x(views) + views._icon_slot.width()
                ink = [px for px in range(views._icon_slot.width()) for py in range(views._icon_slot.height())
                       if not views._icon_slot.transparency_get(px, py)]
                symbol["views"] = label_text_x(views) + (min(ink) + max(ink) + 1) / 2
            arrow, caption = app.pinned_sidebar_header.winfo_children()
            text["pinned"], symbol["pinned"] = label_text_x(caption), center_x(arrow)
            for identity, row in app.pinned_sidebar_rows:
                sign, caption = row.winfo_children()
                text[identity], symbol[identity] = label_text_x(caption), center_x(sign)
            for key, name in (("lists", "sidebar"), ("pages", "pages"), ("notes", "notes"), ("drawings", "drawings")):
                text[key] = label_text_x(getattr(app, name + "_title"))
                symbol[key] = center_x(getattr(app, name + "_heading_icon"))
            footer = app.workspace_host.settings_button
            sign = footer.find_withtag("settings_symbol")[0]
            caption = next(i for i in footer.find_all() if footer.type(i) == "text" and i != sign)
            assert footer.itemcget(caption, "anchor") == "w"
            text["settings"] = footer.winfo_rootx() + footer.coords(caption)[0]
            symbol["settings"] = footer.winfo_rootx() + footer.coords(sign)[0]
            return text, symbol

        app.set_pinned("list", page["id"])
        previous = (app.settings.get("ui_font_size"), app.settings.get("design"))
        checked = 0
        for language in ("de", "en"):
            mod.glide_i18n.set_language(language)
            app.refresh_sidebar_locale()
            for size in app.UI_FONT_SIZE_CHOICES:
                app.settings["ui_font_size"] = size
                app._sidebar_row_font = app._system_row_font = None
                app.apply_ui_font()
                for design in ("light", "dark"):
                    app.set_design(design, apply_now=True)
                    for views_open, sections_open in ((True, True), (True, False), (False, True)):
                        app.set_sidebar_section_open("views", views_open)
                        for key in ("pinned", "pages", "lists", "notes", "drawings"):
                            app.set_sidebar_section_open(key, sections_open)
                        app.update_sidebar_list()
                        app.render_pinned_sidebar()
                        settle()
                        text, symbol = sidebar_axes()
                        case = (language, size, design, views_open, sections_open)
                        assert len(set(text.values())) == 1, ("Textachse", case, text)
                        assert max(symbol.values()) - min(symbol.values()) <= 1, ("Symbolachse", case, symbol)
                        checked += 1
        assert checked == 12 * len(app.UI_FONT_SIZE_CHOICES)
        mod.glide_i18n.set_language("de")
        app.refresh_sidebar_locale()
        app.set_sidebar_section_open("views", True)
        app.settings["ui_font_size"] = previous[0] or "mittel"
        app._sidebar_row_font = app._system_row_font = None
        app.apply_ui_font()
        app.set_design(previous[1] or app.DESIGN_DEFAULT, apply_now=True)

        # HQA-031: Ein Klick öffnet sein Ziel, gleich aus welchem Bereich man kommt (jedes Paar, beide Richtungen).
        # Aus einer Zeichnung blieb ihre Zeile markiert, und der Klick auf eine Liste bewirkte nichts.
        assert app.change_sidebar_preference("sidebar_open_targets", {})
        for item_id in [entry["id"] for entry in app.lists if not app.is_inbox_list(entry)]:
            app.lists = [entry for entry in app.lists if entry["id"] != item_id]
        app.folders.clear()
        ziele = {}
        for name, art in (("Liste", "tasks"), ("Seite", "page"), ("Notiz", "note"), ("Zeichnung", "drawing"), ("Galerie", "gallery")):
            eintrag = app.new_list_object("Wechsel " + name, [], list_kind=art)
            app.lists.append(eintrag)
            ziele[name] = ("list", eintrag["id"])
        for name, art in (("Ordner", "standard"), ("Buch", "library"), ("Notizbuch", "journal")):
            eintrag = app.new_folder_object("Wechsel " + name, folder_kind=art)
            app.folders.append(eintrag)
            ziele[name] = ("folder", eintrag["id"])
        app.settings["sidebar_secondary_expanded"] = True
        ziele["Labels"] = ("view", app.LABELS_VIEW)
        ziele["Startseite"] = ("view", app.HOME_VIEW)
        ziele["Heute"] = ("view", app.PLAN_DAY_VIEW)
        assert app.save_items()
        app.update_sidebar_list()
        settle()
        baeume = [app.system_listbox, *app.sidebar_trees()]

        def geoeffnet():
            if app.view_mode == "folder":
                return "folder", app.active_folder_id
            if app.view_mode in (app.HOME_VIEW, app.PLAN_DAY_VIEW, app.LABELS_VIEW):
                return "view", app.view_mode
            return "list", app.active_list_id

        # Einzelne Klicks im Abstand einer Sekunde. Ohne Zeitangabe hält Tk zwei Klicks auf
        # dieselbe Stelle für einen Doppelklick, wenn `see` eine andere Zeile dorthin rollt.
        klickzeit = [1000]

        def anklicken(ziel):
            iid = app.get_sidebar_iid_for_row(ziel)
            baum = next(b for b in baeume if b.exists(iid))
            baum.see(iid)
            root.update()
            x, y, _breite, hoehe = baum.bbox(iid)
            klickzeit[0] += 1000
            for ereignis in ("<ButtonPress-1>", "<ButtonRelease-1>"):
                baum.event_generate(ereignis, x=x + 60, y=y + hoehe // 2, time=klickzeit[0])
            settle()
            return baum, iid

        ohne = [name for name, ziel in ziele.items() if not any(b.exists(app.get_sidebar_iid_for_row(ziel)) for b in baeume)]
        assert not ohne, (ohne, app.system_listbox.get_children(""), [b.get_children("") for b in app.sidebar_trees()])
        bereiche = {name: str(next(b for b in baeume if b.exists(app.get_sidebar_iid_for_row(ziel)))) for name, ziel in ziele.items()}
        assert len(set(bereiche.values())) == 5, bereiche
        fehler = []
        for von, start in ziele.items():
            for nach, ziel in ziele.items():
                if von == nach:
                    continue
                anklicken(start)
                baum, iid = anklicken(ziel)
                markiert = [(str(b), b.selection()) for b in baeume if b.selection()]
                if geoeffnet() != ziel or markiert != [(str(baum), (iid,))]:
                    fehler.append((von, nach, geoeffnet(), markiert))
        assert not fehler, (len(fehler), fehler[:4])
        print(f"Wechsel zwischen {len(ziele)} Zielen in fünf Bereichen geprüft")

        # HQA-032: Nach jedem Weg aus einer Liste mit offenen Details oder Nebenansicht und zurück füllt die Liste
        # wieder die ganze Breite und steht allein im Inhaltsbereich.
        liste = app.new_list_object("Volle Breite", [app.new_item("Erste Aufgabe"), app.new_item("Zweite Aufgabe")])
        zweite = app.new_list_object("Daneben", [app.new_item("Dritte Aufgabe")])
        app.lists.extend((liste, zweite))
        assert app.save_items()

        def zur_liste():
            app.set_active_list(liste["id"])

        def brett():
            zur_liste()
            app.workspace.set_mode("board")

        def details():
            assert app.open_task_inspector(liste["items"][0]["id"])

        def details_folgen():
            app.settings["detail_pane"], app._inspector_suppressed = True, None
            app.tree.selection_set(liste["items"][0]["id"])
            app.sync_detail_pane(force=True)

        def schliessen():
            app.settings["detail_pane"] = False
            app.close_task_inspector(discard=True)
            app.close_side_view()

        flaeche = app.list_frame_outer
        wege = {"Startseite": app.set_home_view, "Vorlagen": app.set_template_view, "Pinnwand": brett,
                "Heute": app.set_plan_day_view, "Tabelle": app.set_table_view,
                "Seite": lambda: app.set_active_list(page["id"]), "andere Liste": lambda: app.set_active_list(zweite["id"])}
        for fenster in ("1280x840", "900x800"):
            root.geometry(f"{fenster}+20+20")
            zur_liste()
            settle()
            anfang = app.content_frame.pack_slaves()
            assert flaeche in anfang and app.content_frame.winfo_width() == flaeche.winfo_width(), (fenster, anfang)
            for name, oeffnen in (("Details", details), ("mitlaufende Details", details_folgen),
                                  ("Nebenansicht", lambda: app.open_side_view(zweite["id"]))):
                # Schmal zählen die Ziele mit eigener Fläche; die übrigen bleiben im selben Rahmen.
                for ziel, weg in list(wege.items())[:7 if fenster == "1280x840" else 3]:
                    oeffnen()
                    settle(.12)
                    assert app.detail_pane.winfo_ismapped() or app.side_pane.winfo_ismapped(), (fenster, name, ziel)
                    weg()
                    settle(.12)
                    zur_liste()
                    app.workspace.set_mode("list")
                    schliessen()
                    settle(.12)
                    stand = (app.content_frame.winfo_width() - flaeche.winfo_width(), str(flaeche.pack_info()["padx"]),
                             app.content_frame.pack_slaves())
                    assert stand == (0, "0", anfang), (fenster, name, ziel, stand, anfang)
        print("Volle Listenbreite nach jedem Rückweg geprüft")

        print(f"Sidebar and search geometry verified: {home}")
    finally:
        app.on_close()
