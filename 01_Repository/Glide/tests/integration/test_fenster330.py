# SPDX-License-Identifier: MPL-2.0
"""Jedes Fenster über den Weg, den der Nutzer nimmt (Befunde R10 und R11, 29.09.2026).

Die Suite öffnet alle Fenster über Menüleiste, Kontextmenüs, „+“-Menüs und die
Knöpfe mit Fensterfolge – nicht über den direkten Funktionsaufruf. Die
Fensterwege werden explizit nach Menüquelle erfasst, unabhängig von Satzzeichen.

Für jedes Fenster wird geprüft:

- es erscheint sichtbar und liegt ganz auf dem Bildschirm;
- jeder Knopf ist sichtbar und liegt im Fenster;
- Esc schließt es.

Mit `GLIDE_FENSTER_FOTOS=<Ordner>` legt die Suite unter macOS
(`screencapture -l`) und Windows (PrintWindow) von jedem Fenster ein Foto nur
dieses Fensters ab. Fotos sind ein Zusatz: Ein Fehler beim Fotografieren lässt
die Suite nicht scheitern.
"""
import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
BILD = REPO / "src/glide/resources/logo/glide-app-icon.png"
FOTOS = os.environ.get("GLIDE_FENSTER_FOTOS")

with tempfile.TemporaryDirectory(prefix="glide-fenster-") as ordner:
    os.environ["GLIDE_DATA_DIR"] = ordner
    os.environ["GLIDE_TEST_MODE"] = "1"
    with zipfile.ZipFile(REPO / "tests/fixtures/beispiele/glide_beispieldaten.glidebackup") as archiv:
        Path(ordner, "liste_speicher.json").write_bytes(archiv.read("data.json"))
    loader = importlib.machinery.SourceFileLoader("glide_fenster", str(REPO / "src/glide/app.pyw"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)

    # Dateiauswahl: Öffnen liefert ein Testbild, Speichern bricht ab. Jeder
    # Aufruf zählt als geöffnetes Systemfenster.
    systemfenster = []
    mod.filedialog.askopenfilename = lambda *a, **k: (systemfenster.append("öffnen"), str(BILD))[1]
    mod.filedialog.askopenfilenames = lambda *a, **k: (systemfenster.append("öffnen"), (str(BILD),))[1]
    mod.filedialog.asksaveasfilename = lambda *a, **k: (systemfenster.append("speichern"), "")[1]
    mod.filedialog.askdirectory = lambda *a, **k: (systemfenster.append("ordner"), "")[1]
    mod.messagebox.askyesno = lambda *a, **k: False
    mod.messagebox.askokcancel = lambda *a, **k: False

    befunde = []
    fenster = []
    offene_wege = []
    root_holder = {}

    def fenster_foto(dialog, name):
        if not FOTOS or sys.platform not in ("darwin", "win32"):
            return
        try:
            if sys.platform == "win32":
                # Gegenstück zu `screencapture -l`: PrintWindow erfasst nur dieses Fenster.
                werkzeuge = str(REPO / "tests/tools")
                if werkzeuge not in sys.path:
                    sys.path.insert(0, werkzeuge)
                from releasedaten import save_windows_screenshot
                sicher = "".join(z if z.isalnum() else "_" for z in name)[:60]
                save_windows_screenshot(dialog, Path(FOTOS) / f"{len(fenster):03d}_{sicher}.png")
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
            cg.CGWindowListCopyWindowInfo.restype = ctypes.c_void_p
            cg.CGWindowListCopyWindowInfo.argtypes = [ctypes.c_uint32, ctypes.c_uint32]

            def schluessel(text):
                return cf.CFStringCreateWithCString(None, text.encode(), 0x08000100)

            def zahl(eintrag, key):
                wert = cf.CFDictionaryGetValue(eintrag, key)
                ergebnis = ctypes.c_int64()
                if wert:
                    cf.CFNumberGetValue(wert, 4, ctypes.byref(ergebnis))
                return ergebnis.value
            liste = cg.CGWindowListCopyWindowInfo(1 | 16, 0)
            k_pid, k_nr, k_ebene = schluessel("kCGWindowOwnerPID"), schluessel("kCGWindowNumber"), \
                schluessel("kCGWindowLayer")
            eigene = [zahl(cf.CFArrayGetValueAtIndex(liste, i), k_nr) for i in range(cf.CFArrayGetCount(liste))
                      if zahl(cf.CFArrayGetValueAtIndex(liste, i), k_pid) == os.getpid()
                      and zahl(cf.CFArrayGetValueAtIndex(liste, i), k_ebene) == 0]
            if eigene:
                os.makedirs(FOTOS, exist_ok=True)
                sicher = "".join(z if z.isalnum() else "_" for z in name)[:60]
                subprocess.run(["screencapture", "-x", "-o", "-l", str(eigene[0]),
                                os.path.join(FOTOS, f"{len(fenster):03d}_{sicher}.png")], check=False)
        except Exception as exc:  # Fotos sind ein Zusatz, kein Prüfschritt.
            befunde.append(("Foto", name, str(exc)))

    def in_scroll_flaeche(widget, dialog):
        """Liegt der Knopf in einem scrollbaren Formular (Leinwand)? Dann darf er außerhalb stehen."""
        w = widget.master
        while w is not None and w is not dialog:
            if isinstance(w, mod.tk.Canvas) and not isinstance(w, mod.RoundedButton):
                return True
            w = w.master
        return False

    def pruefen_und_schliessen(self, dialog, parent=None):
        """Ersetzt `run_modal`: Fenster prüfen, fotografieren, mit Esc schließen."""
        root = root_holder["root"]
        titel = ""
        try:
            self.bring_dialog_to_front(dialog)
            for _ in range(4):
                dialog.update_idletasks()
                dialog.update()
            titel = dialog.title() or dialog.winfo_name()
            fenster.append(titel)
            if not dialog.winfo_ismapped():
                befunde.append(("nicht sichtbar", titel, ""))
            x, y = dialog.winfo_rootx(), dialog.winfo_rooty()
            b, h = dialog.winfo_width(), dialog.winfo_height()
            sb, sh = dialog.winfo_screenwidth(), dialog.winfo_screenheight()
            if x < -2 or y < -2 or x + b > sb + 2 or y + h > sh + 2:
                befunde.append(("außerhalb des Bildschirms", titel, (x, y, b, h, sb, sh)))
            stapel = [dialog]
            while stapel:
                w = stapel.pop()
                stapel.extend(w.winfo_children())
                if isinstance(w, mod.RoundedButton) and w.winfo_manager() and not in_scroll_flaeche(w, dialog):
                    rx, ry = w.winfo_rootx() - x, w.winfo_rooty() - y
                    if not w.winfo_ismapped() and w.winfo_manager() != "place":
                        # Überlauf in scrollbaren Formularen ist erlaubt, wenn die
                        # Fläche scrollt; ein unsichtbarer Knopf der Fußzeile nicht.
                        if ry > h:
                            befunde.append(("Knopf nicht erreichbar", titel, w.text))
                    elif rx + w.winfo_width() > b + 2 or ry + w.winfo_height() > h + 2:
                        befunde.append(("Knopf ragt heraus", titel, w.text))
            fenster_foto(dialog, titel)
            dialog.focus_force()
            dialog.event_generate("<Escape>")
            for _ in range(3):
                root.update()
            if dialog.winfo_exists():
                finished = getattr(dialog, "_glide_modal_finished", None)
                if dialog.state() != "withdrawn":
                    befunde.append(("Esc schließt nicht", titel, ""))
                    dialog.destroy()
                elif finished is None or not finished.get() or root.grab_current() is dialog:
                    befunde.append(("Esc beendet Modalzustand nicht", titel, ""))
                    dialog.destroy()
        except mod.tk.TclError:
            pass

    mod.ListApp.run_modal = pruefen_und_schliessen
    popups = []
    mod.tk.Menu.tk_popup = lambda self, *a, **k: popups.append(self)

    root = mod.tk.Tk()
    root_holder["root"] = root
    root.geometry("1300x900+0+30")
    fehler = []
    root.report_callback_exception = lambda *args: fehler.append(args)
    app = mod.ListApp(root)
    meldungen = []
    for name in ("show_info", "show_warning", "show_error"):
        setattr(app, name, lambda *a, _n=name, **k: meldungen.append((_n, a)))
    app.ask_yes_no = lambda *a, **k: False
    app.ask_yes_no_cancel = lambda *a, **k: None
    app.open_path_external = getattr(app, "open_path_external", None) and (lambda *a, **k: None)

    def ruhe(runden=4):
        for _ in range(runden):
            root.update_idletasks()
            root.update()

    AUSGENOMMEN = ("Beenden", "Glide beenden", "Quit", "leeren", "löschen", "Löschen", "Datenordner wechseln", "Papierkorb",
                   "Zurücksetzen", "entfernen", "Entfernen")

    def zustand():
        """Was sich nach einem Klick zeigen kann: Fenster, Meldung, Systemfenster, Ansicht."""
        return (len(fenster), len(meldungen), len(systemfenster), app.view_mode,
                getattr(app, "_quick_open", None) is not None, app.home_mode() if hasattr(app, "home_mode") else None)

    def nicht_modale():
        return [w for w in root.winfo_children() if isinstance(w, mod.tk.Toplevel) and w.winfo_exists()]

    # Explizite Testinventur der früheren Fensterwege, nach Menüquelle getrennt.
    # Keine Auswahl nach Satzzeichen; direkte Mutationen ohne Fenster bleiben außen vor.
    FENSTER_AKTIONEN = {'menubar': (('menu.file.quick_capture', 'Schnellerfassung'),
                 ('menu.file.new_task_advanced', 'Neuer Punkt mit allen Angaben'),
                 ('menu.file.import.txt', 'TXT importieren'),
                 ('menu.file.import.txt_as_lists', 'TXT als neue Liste(n)'),
                 ('menu.file.import.csv', 'CSV importieren'),
                 ('menu.file.import.ics', 'Kalenderdatei (ICS) importieren'),
                 ('menu.file.import.drawing', 'Zeichnung (SVG/JSON) importieren'),
                 ('menu.file.import.page', 'Seite aus Datei'),
                 ('ui.show_library_import_menu.take_over_notion_export', 'Notion-Export übernehmen'),
                 ('menu.file.import.glide_pages', 'Glide-Seiten importieren'),
                 ('menu.file.export.txt', 'Als TXT'),
                 ('menu.file.export.markdown', 'Als Markdown'),
                 ('ui.menubar_structure.everything_as_a_markdown', 'Alles als Markdown-Ordner'),
                 ('menu.file.export.csv', 'Als CSV'),
                 ('menu.file.export.glide_page', 'Als Glide-Seite'),
                 ('menu.file.export.board_canvas', 'Pinnwand als JSON Canvas (.canvas)'),
                 ('ui.build_list_menu.calendar_file_ics', 'Kalenderdatei (ICS)'),
                 ('board.action.print_pdf', 'Drucken und PDF'),
                 ('ui.menubar_structure.provide_for_ai', 'Für KI bereitstellen'),
                 ('ui.menubar_structure.import_ai_result', 'KI-Ergebnis importieren'),
                 ('ui.menubar_structure.export_ai_skill', 'KI-Skill exportieren'),
                 ('ui.menubar_structure.show_exchange_format', 'Austauschformat anzeigen'),
                 ('ai.menu.library', 'Prompt-Bibliothek'),
                 ('ai.menu.template', 'Prompt aus Vorlage'),
                 ('ai.menu.page', 'Aktuelle Seite als Prompt'),
                 ('ai.menu.context', 'Projekte, Agenten und Kontext'),
                 ('ai.menu.documents', 'Dokumentenbibliothek'),
                 ('ai.menu.restore', 'Prompts und Dokumente aus Sicherung'),
                 ('ui.data_safety.menu', 'Daten und Sicherheit'),
                 ('ui.menubar_structure.storage_status', 'Speicherstatus'),
                 ('ui.menubar_structure.backup_overview', 'Sicherungsübersicht'),
                 ('ui.menubar_structure.save_task_backup', 'Glide-Aufgabensicherung speichern (.glidebackup)'),
                 ('ui.menubar_structure.load_task_backup', 'Glide-Aufgabensicherung laden, ersetzt alle Listen (.glidebackup)'),
                 ('ui.menubar_structure.save_full_app_backup', 'Vollständige Glide-App-Sicherung speichern (.glideapp)'),
                 ('ui.menubar_structure.restore_app_backup', 'Vollständige Glide-App-Sicherung wiederherstellen (.glideapp)'),
                 ('menu.file.backup.partial_add', 'Listen/Ordner aus Glide-Sicherung hinzufügen, ergänzt (.glidebackup)'),
                 ('ui.menubar_structure.compare_backups', 'Sicherungen vergleichen'),
                 ('ui.menubar_structure.restore_single_page', 'Einzelne Seite wiederherstellen'),
                 ('ui.refresh_template_actions.export_templates', 'Vorlagen exportieren'),
                 ('ui.refresh_template_actions.add_templates', 'Vorlagen hinzufügen'),
                 ('ui.menubar_structure.task_details', 'Aufgabendetails'),
                 ('ui.menubar_structure.title_and_description', 'Titel und Beschreibungstext'),
                 ('ui.menubar_structure.due_date', 'Fälligkeitsdatum'),
                 ('ui.build_item_context_menu.work_day_and_effort', 'Bearbeitungstag und Aufwand'),
                 ('ui.add_page_label_menu.manage_labels', 'Labels verwalten'),
                 ('ui.build_item_context_menu.group_selection', 'Auswahl gruppieren'),
                 ('ui.build_item_context_menu.move_to_list', 'In Liste verschieben'),
                 ('menu.file.settings', 'Einstellungen'),
                 ('ui.menubar_structure.search_page_item_or', 'Seite, Punkt oder Aktion suchen'),
                 ('ui.project_dashboard.menu', 'Projektübersicht'),
                 ('ui.show_plan_day_mode_menu.day_start', 'Tagesbeginn'),
                 ('ui.menubar_structure.switch_focus_to', 'Fokus wechseln zu'),
                 ('ui.show_plan_day_mode_menu.day_close', 'Tagesabschluss'),
                 ('ui.render_day_proposal.lighten_the_day', 'Tag entlasten'),
                 ('ui.show_plan_day_mode_menu.daily_hints', 'Tageshinweise'),
                 ('ui.open_reminders.set_up_daily_hints', 'Tageshinweise einstellen'),
                 ('ui.calendar_footer_actions.calendar_as_busy_times', 'Kalender als Belegzeiten'),
                 ('ui.menubar_structure.calendar', 'Kalender'),
                 ('ui.menubar_structure.set_time_block', 'Zeitblock festlegen'),
                 ('ui.menubar_structure.table_columns', 'Tabellenspalten'),
                 ('ui.menubar_structure.open_tabs', 'Offene Reiter'),
                 ('ui.menubar_structure.open_side_view', 'Nebenansicht öffnen'),
                 ('ui.home_more_actions.set_up_home', 'Startseite einrichten'),
                 ('menu.view.saved_filters', 'Gespeicherte Filter'),
                 ('menu.view.save_as_view', 'Als Ansicht speichern'),
                 ('menu.view.explain_filter', 'Filter erklären'),
                 ('ui.menubar_structure.notifications', 'Benachrichtigungen'),
                 ('ui.build_object_reference_menu.show_locations', 'Fundorte anzeigen'),
                 ('menu.help.manual', 'Handbuch'),
                 ('menu.help.component_gallery', 'Komponenten-Galerie'),
                 ('menu.help.more_programs', 'Weitere Programme')),
     'sidebar_list': (('ui.folder_quick_add_menu.from_template', 'Aus Vorlage'),
                      ('ui.folder_quick_add_menu.new_list', 'Neue Liste'),
                      ('ui.folder_quick_add_menu.new_note', 'Neue Notiz'),
                      ('ui.folder_quick_add_menu.new_board', 'Neue Pinnwand'),
                      ('ui.folder_quick_add_menu.new_subfolder', 'Neuer Unterordner'),
                      ('ui.folder_quick_add_menu.new_folder', 'Neuer Ordner'),
                      ('ui.folder_quick_add_menu.new_book', 'Neues Buch'),
                      ('ui.folder_quick_add_menu.new_notebook', 'Neues Notizbuch'),
                      ('ui.folder_quick_add_menu.import_lists', 'Listen importieren')),
     'sidebar_pages': (('ui.folder_quick_add_menu.new_folder', 'Neuer Ordner'),
                       ('ui.folder_quick_add_menu.new_book', 'Neues Buch'),
                       ('menu.file.import.page', 'Seite aus Datei'),
                       ('menu.file.import.glide_pages', 'Glide-Seiten importieren')),
     'sidebar_notes': (('ui.folder_quick_add_menu.new_folder', 'Neuer Ordner'),
                       ('ui.folder_quick_add_menu.new_notebook', 'Neues Notizbuch')),
     'context_list': (('ui.folder_quick_add_menu.from_template', 'Aus Vorlage'),
                      ('ui.folder_quick_add_menu.new_list', 'Neue Liste'),
                      ('ui.folder_quick_add_menu.new_note', 'Neue Notiz'),
                      ('ui.folder_quick_add_menu.new_board', 'Neue Pinnwand'),
                      ('ui.folder_quick_add_menu.new_subfolder', 'Neuer Unterordner'),
                      ('ui.folder_quick_add_menu.new_folder', 'Neuer Ordner'),
                      ('ui.folder_quick_add_menu.new_book', 'Neues Buch'),
                      ('ui.folder_quick_add_menu.new_notebook', 'Neues Notizbuch'),
                      ('ui.folder_quick_add_menu.import_lists', 'Listen importieren'),
                      ('ui.build_list_menu.edit_title_description', 'Bearbeiten (Titel, Beschreibungstext)'),
                      ('ui.add_page_label_menu.manage_labels', 'Labels verwalten'),
                      ('ui.build_object_reference_menu.show_locations', 'Fundorte anzeigen'),
                      ('inspector.relation.add.links', 'Verknüpfen'),
                      ('ui.build_page_menu.embed_live_list', 'Live-Liste einbetten'),
                      ('ui.page_cover_menu.choose_image_file', 'Bilddatei auswählen'),
                      ('ui.page_cover_menu.take_over_pixel_drawing', 'Pixelzeichnung übernehmen'),
                      ('ui.build_list_menu.move_to_folder', 'In Ordner verschieben'),
                      ('ui.build_list_menu.show_under_folder', 'In der Seitenleiste anzeigen unter'),
                      ('menu.file.export.txt', 'Als TXT'),
                      ('menu.file.export.markdown', 'Als Markdown'),
                      ('menu.file.export.csv', 'Als CSV'),
                      ('ui.build_list_menu.as_glide_partial_backup', 'Als Glide-Teilbackup'),
                      ('menu.file.export.glide_page', 'Als Glide-Seite'),
                      ('board.action.print_pdf', 'Drucken und PDF'),
                      ('menu.file.import.csv', 'CSV importieren'),
                      ('ui.build_list_menu.calendar_file_ics', 'Kalenderdatei (ICS)'),
                      ('menu.file.import.ics', 'Kalenderdatei (ICS) importieren'),
                      ('ui.build_page_menu.pixel_icon', 'Pixelsymbol'),
                      ('ui.build_list_menu.moment_date', 'Momentdatum')),
     'context_folder': (('ui.folder_quick_add_menu.from_template', 'Aus Vorlage'),
                        ('ui.folder_quick_add_menu.new_list', 'Neue Liste'),
                        ('ui.folder_quick_add_menu.new_note', 'Neue Notiz'),
                        ('ui.folder_quick_add_menu.new_board', 'Neue Pinnwand'),
                        ('ui.folder_quick_add_menu.new_subfolder', 'Neuer Unterordner'),
                        ('ui.folder_quick_add_menu.new_folder', 'Neuer Ordner'),
                        ('ui.folder_quick_add_menu.new_book', 'Neues Buch'),
                        ('ui.folder_quick_add_menu.new_notebook', 'Neues Notizbuch'),
                        ('ui.folder_quick_add_menu.import_lists', 'Listen importieren'),
                        ('ui.build_folder_menu.edit_title_description',
                         'Bearbeiten (Titel, Beschreibungstext)'),
                        ('ui.add_page_label_menu.manage_labels', 'Labels verwalten'),
                        ('menu.file.export.txt', 'Als TXT'),
                        ('menu.file.export.markdown', 'Als Markdown'),
                        ('ui.build_folder_menu.as_glide_partial_backup', 'Als Glide-Teilbackup'),
                        ('ui.build_folder_menu.as_glide_pages', 'Als Glide-Seiten'),
                        ('ui.build_page_menu.pixel_icon', 'Pixelsymbol')),
     'drawing': (('drawing.menu.reference.load', 'Referenzbild laden'),
                 ('drawing.menu.reference.reframe', 'Referenz neu rahmen'),
                 ('drawing.menu.reference.trace', 'Referenz nachzeichnen'),
                 ('drawing.menu.snapshot.save', 'Zwischenstand merken'),
                 ('drawing.menu.color.replace', 'Vordergrundfarbe in der Zeichnung ersetzen'),
                 ('drawing.animation.frames', 'Bilder'),
                 ('drawing.animation.play_dialog', 'Abspielen'),
                 ('drawing.menu.animation.export_sheet', 'PNG-Spritesheet'),
                 ('drawing.menu.animation.export_sequence', 'PNG-Einzelbildfolge'),
                 ('drawing.menu.export.ico_transparent', 'Grund durchsichtig'),
                 ('drawing.menu.export.ico_white', 'Grund weiß'),
                 ('drawing.menu.export.svg', 'Als SVG exportieren'),
                 ('drawing.menu.export.json', 'Als JSON exportieren'),
                 ('drawing.menu.import.replace', 'SVG/JSON importieren'),
                 ('drawing.menu.import.clipboard', 'Aus der Zwischenablage einfügen'))}
    aufgerufene_wege = {bereich: set() for bereich in FENSTER_AKTIONEN}
    # The folder-backed list context menu creates these objects directly.
    # Its root-level counterpart still opens the creation dialog.
    DIREKT_ANLEGEN = {
        mod.glide_i18n.t("menu.file.new_page", "Neue Seite"): "page",
        mod.glide_i18n.t("menu.file.new_gallery", "Neue Galerie"): "gallery",
        mod.glide_i18n.t("menu.file.new_drawing", "Neue Zeichnung"): "drawing",
    }
    direkt_geprueft = set()

    def direkt_art(bereich, weg, label):
        if (bereich == "context_list" and liste.get("folder_id") and weg
                and weg[-1] == mod.glide_i18n.t("ui.build_list_menu.create_new", "Neu anlegen")):
            return DIREKT_ANLEGEN.get(label)
        return None

    def fenster_labels(bereich, weg):
        labels = {mod.glide_i18n.t(key, fallback)
                  for key, fallback in FENSTER_AKTIONEN[bereich]}
        if (bereich == "context_list" and weg
                and weg[-1] == mod.glide_i18n.t("ui.build_list_menu.create_new", 'Neu anlegen')):
            labels.update(mod.glide_i18n.t("ui.build_list_menu.new", 'Neue {label}', label=info["label"])
                          for info in mod.tr_table(app.LIST_KINDS).values())
            if liste.get("folder_id"):
                labels.update(DIREKT_ANLEGEN)
        return labels

    def menue_durchlaufen(menu, weg, bereich):
        """Ruft die geprüften Fensteraktionen auf; Untermenüs rekursiv."""
        try:
            ende = menu.index("end")
        except mod.tk.TclError:
            return
        if ende is None:
            return
        for index in range(ende + 1):
            try:
                art = menu.type(index)
            except mod.tk.TclError:
                continue
            if art == "cascade":
                try:
                    menue_durchlaufen(root.nametowidget(menu.entrycget(index, "menu")),
                                      weg + [menu.entrycget(index, "label")], bereich)
                except (KeyError, mod.tk.TclError):
                    pass
                continue
            if art != "command":
                continue
            label = str(menu.entrycget(index, "label"))
            if label not in fenster_labels(bereich, weg) or any(wort in label for wort in AUSGENOMMEN):
                continue
            if str(menu.entrycget(index, "state")) == "disabled":
                continue
            aufgerufene_wege[bereich].add(label)
            vorher = zustand()
            direkt = direkt_art(bereich, weg, label)
            ids_vorher = {e["id"] for e in app.lists} if direkt else set()
            offen_vorher = set(nicht_modale())
            try:
                menu.invoke(index)
                ruhe()
            except Exception as exc:  # noqa: BLE001 – jeder Fehler ist ein Befund
                befunde.append(("Fehler beim Öffnen", " › ".join(weg + [label]), repr(exc)))
            # Nicht-modale Fenster (Daten und Sicherheit, KI-Bibliotheken, Projektübersicht,
            # Weitere Programme) zählen wie modale: sichtbar prüfen, dann schließen.
            for neu in [w for w in nicht_modale() if w not in offen_vorher]:
                try:
                    neu.update_idletasks()
                    if str(neu.state()) == "withdrawn":
                        continue  # ausgeblendetes Hilfsfenster, kein geöffnetes Fenster
                    fenster.append(neu.title() or neu.winfo_name())
                    neu.destroy()
                except mod.tk.TclError:
                    pass
                ruhe()
            if direkt:
                neue = [e for e in app.lists if e["id"] not in ids_vorher]
                ids_nachher = {e["id"] for e in app.lists}
                if (len(neue) != 1 or not ids_vorher <= ids_nachher
                        or neue[0].get("list_kind") != direkt
                        or neue[0].get("folder_id") != liste["folder_id"]
                        or app.active_list_id != neue[0]["id"]
                        or zustand()[:3] != vorher[:3]):
                    befunde.append(("Direkte Anlage fehlgeschlagen", " › ".join(weg + [label]),
                                    (direkt, len(neue))))
                else:
                    direkt_geprueft.add(direkt)
            elif zustand() == vorher:
                offene_wege.append(" › ".join(weg + [label]))
            if getattr(app, "_quick_open", None) is not None:
                app.close_quick_open()
            app.set_active_list(liste["id"])
            ruhe(2)

    try:
        time.sleep(0.4)
        ruhe()
        liste = next(e for e in app.lists if len(e.get("items", [])) > 5)
        app.set_active_list(liste["id"])
        ruhe()
        # 1. Menüleiste
        # Windows nutzt die eigene Menüleiste; root.cget("menu") ist leer.
        # Beide Darstellungen verwenden dieselbe echte Tk-Menüstruktur.
        leiste = app.menubar
        menue_durchlaufen(leiste, [], "menubar")
        anzahl_leiste = len(fenster)
        # 2. „+“-Menüs der Seitenleiste
        for knopf, befehl, bereich in ((app.add_list_button, app.show_sidebar_add_menu, "sidebar_list"),
                                       (app.add_pages_button, app.show_pages_add_menu, "sidebar_pages"),
                                       (app.add_notes_button, app.show_notes_add_menu, "sidebar_notes")):
            popups.clear()
            app._popup_at_widget = lambda menu, widget: popups.append(menu)
            befehl()
            for menu in list(popups):
                menue_durchlaufen(menu, [knopf.text if hasattr(knopf, "text") else "+"], bereich)
        del app._popup_at_widget
        # 3. Kontextmenüs von Liste und Ordner
        ordner_id = next(f["id"] for f in app.folders)
        for menu, name in ((app.build_list_menu(liste["id"]), "Liste"),
                           (app.build_folder_menu(ordner_id), "Ordner")):
            if menu is not None:
                menue_durchlaufen(menu, [f"Kontextmenü {name}"],
                                  "context_list" if name == "Liste" else "context_folder")
        # 4. Zeichnung: Knopf „Referenz“ und „Mehr“
        app.create_new_drawing()
        ruhe()
        zeichnung = app.drawing_editor
        vorher = len(fenster)
        zeichnung.toggle_reference()
        ruhe(6)
        if len(fenster) == vorher:
            offene_wege.append("Zeichnung › Knopf Referenz")
        popups.clear()
        app.show_drawing_menu(zeichnung, zeichnung.more_button)
        for menu in list(popups):
            menue_durchlaufen(menu, ["Zeichnung › Mehr"], "drawing")

        print(f"{len(fenster)} Fenster geöffnet und geprüft ({anzahl_leiste} über die Menüleiste).")
        if offene_wege:
            print("Ohne Fenster oder Meldung:", "; ".join(offene_wege[:12]))
        if befunde:
            print("Befunde:", json.dumps(befunde[:20], ensure_ascii=False, default=str))
        assert len(fenster) >= 40, len(fenster)
        # Die frühere Mindestzahl und alle Fehlerassertions bleiben bestehen.
        assert all(aufgerufene_wege.values()), {k: len(v) for k, v in aufgerufene_wege.items()}
        for key in ("menu.file.settings", "menu.help.manual",
                    "menu.help.component_gallery", "menu.help.more_programs"):
            fallback = dict(FENSTER_AKTIONEN["menubar"])[key]
            assert mod.glide_i18n.t(key, fallback) in aufgerufene_wege["menubar"], key
        # Direkte Anlage ist ein eigener, tatsächlich geprüfter Bedienvertrag.
        if (liste.get("folder_id")
                and app.sidebar_section_for("folder", liste["folder_id"]) == "lists"):
            assert direkt_geprueft == set(DIREKT_ANLEGEN.values()), direkt_geprueft
        print("Direkte Kontextmenü-Anlagen geprüft:", sorted(direkt_geprueft))
        # Eine explizit erfasste Fensteraktion öffnet ein Fenster oder sagt, warum nicht.
        assert not offene_wege, offene_wege
        assert not [b for b in befunde if b[0] != "Foto"], befunde[:10]
        assert not fehler, fehler[:1]
    finally:
        try:
            root.destroy()
        except Exception:
            pass

print("OK: Fenster über Menüs und Knöpfe geöffnet, sichtbar, im Bildschirm, Knöpfe erreichbar, Esc schließt.")
