#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""M3.4.2: misst Verwaltungs-, Austausch- und Informationsdialoge auf unerreichbare Inhalte.

Grundlage von `tests/integration/test_dialoge_m342.py`. Öffnet jeden Dialog der echten App mit künstlichen Daten in einer
isolierten Ablage und meldet je Dialog, natürlich und in der kleinsten
erlaubten Größe:

- `weg`: angeordnete Bedienelemente oder Texte ohne Platz (Tk blendet sie aus)
  sowie Text-, Listen- und Tabellenfelder mit weniger als zwei sichtbaren Zeilen,
- `rand`: Teile außerhalb des Dialogs, die kein Bildlauf erreicht,
- `text`: Beschriftungen, die schmaler oder niedriger stehen als ihr Text,
- `schirm`: wie weit der Dialog unter die nutzbare Bildschirmhöhe reicht.

    xvfb-run -a -s "-screen 0 1920x1080x24 -dpi 96" python3 -B tests/tools/dialog_messung.py \
        --out <ordner> [--skalierung 2.0] [--sprache en] [--schrift gross] [--dialog NAME]

`--skalierung` vervielfacht `tk scaling` (150 % = 1.5): Schriften wachsen,
Abstände in Pixeln bleiben, wie unter Windows. Eine Simulation, keine DPI-Abnahme.
"""
import argparse
import copy
import importlib.machinery
import importlib.util
import json
import os
import sys
import tempfile
import tkinter.font as tkfont
import traceback
from pathlib import Path
from tkinter import ttk
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[2]
ROLLT = ("Canvas", "Text", "Listbox", "Treeview")
GEZEICHNET = ("GlideCheckbutton", "GlideRadiobutton")  # Beschriftung auf Canvas gezeichnet
LANGER_TITEL = "Angebot, Unterlagen und Rückfragen zum Winterprojekt gemeinsam prüfen " * 3
LESBAR = 48  # zwei Zeilen: weniger Resthöhe macht ein Ergebnis- oder Listenfeld unbrauchbar


def lade_app(quelle):
    os.environ["GLIDE_TEST_MODE"] = "1"
    loader = importlib.machinery.SourceFileLoader("glide_dialogmessung", str(quelle))
    sys.path.insert(0, str(quelle.parent))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    return mod


def idle(root, runden=4):
    for _ in range(runden):
        root.update_idletasks()
        root.update()


def kleinste_groesse(mindest, vorgabe):
    """Kleinste Messgröße; ohne eigene Mindesthöhe gelten 400 px.

    `vorgabe` ist die Mindesthöhe eines unberührten Fensters: 1 unter X11 und
    Windows, 15 unter macOS (Aqua).
    """
    breite, hoehe = mindest
    return breite, hoehe if hoehe > max(1, vorgabe) else 400


def name_von(widget):
    try:
        text = str(getattr(widget, "text", "") or widget.cget("text"))
    except Exception:
        text = ""
    return f"{widget.winfo_class()}:{' '.join(text.split())[:44]}"


def nicht_angeordnet(widget):
    """Eingabefeld in einem Rahmen, den niemand angeordnet hat: Tk meldet das nicht, das Feld fehlt still."""
    if widget.winfo_class() not in ("Frame", "Entry", "Text", "Listbox"):
        return False
    kinder = [kind for kind in widget.winfo_children() if kind.winfo_manager()]
    return widget.winfo_class() != "Frame" or any(kind.winfo_class() in ("Entry", "Text", "Listbox") for kind in kinder)


def tabellenbefund(tabelle):
    """Tabelle ohne Glide-Stil (Zeilenhöhe des Systems, unter Windows zu flach) oder mit zu flachen Zeilen."""
    stil = ttk.Style(tabelle)
    name = str(tabelle.cget("style"))
    if not name:
        return "ohne Stil"
    zeile = int(stil.lookup(name, "rowheight") or 20)
    schrift = tkfont.Font(root=tabelle, font=stil.lookup(name, "font") or "TkDefaultFont").metrics("linespace")
    return f"Zeile {zeile} px, Schrift {schrift} px" if zeile < schrift + 2 else None


def befunde(dialog):
    """Unerreichbare und beschnittene Bestandteile des angezeigten Dialogs."""
    weg, rand, text = [], [], []

    def gehe(widget, sicht, rollt):
        for kind in widget.winfo_children():
            if kind.winfo_class() in ("Toplevel", "Menu"):
                continue
            if not kind.winfo_manager():
                if nicht_angeordnet(kind):
                    weg.append(f"nicht angeordnet: {name_von(kind)} {kind}")
                continue
            if kind.winfo_class() == "Treeview" and tabellenbefund(kind):
                weg.append(f"Tabelle {tabellenbefund(kind)}: {kind}")
            if not kind.winfo_ismapped():
                if not (rollt or widget.winfo_class() in ROLLT) and kind.winfo_reqwidth() > 1:
                    weg.append(name_von(kind))
                continue
            if kind.winfo_class() in ROLLT[1:] and kind.winfo_height() < LESBAR <= kind.winfo_reqheight():
                weg.append(f"nur {kind.winfo_height()} px hoch: {name_von(kind)} {kind}")
            x, y = kind.winfo_rootx(), kind.winfo_rooty()
            kasten = (x, y, x + kind.winfo_width(), y + kind.winfo_height())
            innen_rollt = rollt or widget.winfo_class() in ROLLT
            if not innen_rollt:
                aus = max(sicht[0] - kasten[0], sicht[1] - kasten[1], kasten[2] - sicht[2], kasten[3] - sicht[3])
                if aus > 1:
                    rand.append((name_von(kind), aus))
            if kind.winfo_class() in ("Label", "Button", "Checkbutton", "Radiobutton") and str(kind.cget("text")).strip():
                fehlt = (kind.winfo_reqwidth() - kind.winfo_width(), kind.winfo_reqheight() - kind.winfo_height())
                if fehlt[0] > 1 and int(str(kind.cget("width")) or 0) != 1 or fehlt[1] > 1:
                    text.append((name_von(kind), *fehlt))
            if type(kind).__name__ in GEZEICHNET and (kasten_text := kind.bbox("text")):
                # Für Tk nur ein Canvas: Beschnitten ist, was der gezeichnete Text über die Fläche hinausragt.
                fehlt = (kasten_text[2] - kind.winfo_width(), kasten_text[3] - kind.winfo_height())
                if max(fehlt) > 1:
                    text.append((name_von(kind), *fehlt))
                elif kind.winfo_reqheight() - kind.winfo_height() > 1:
                    text.append((f"gestaucht {name_von(kind)}", 0, kind.winfo_reqheight() - kind.winfo_height()))
            gehe(kind, (max(sicht[0], kasten[0]), max(sicht[1], kasten[1]),
                        min(sicht[2], kasten[2]), min(sicht[3], kasten[3])), innen_rollt)

    x, y = dialog.winfo_rootx(), dialog.winfo_rooty()
    gehe(dialog, (x, y, x + dialog.winfo_width(), y + dialog.winfo_height()), False)
    return {"weg": weg, "rand": rand, "text": text}


def eingaben(dialog, theme):
    """Eingaben mit fremder Auswahlfarbe oder einem Feldrahmen, der den Fokus nicht zeigt."""
    rahmenfarbe, fokusfarbe = str(theme["input_border"]), str(theme["selection"])
    fehlt, stapel = [], [dialog]
    while stapel:
        w = stapel.pop()
        stapel.extend(c for c in w.winfo_children() if c.winfo_class() not in ("Toplevel", "Menu"))
        if not w.winfo_ismapped() or not (w.winfo_class() in ("Entry", "Text", "Listbox") or type(w).__name__ == "AppOptionMenu"):
            continue
        if w.winfo_class() in ("Entry", "Text") and str(w.cget("selectbackground")) != fokusfarbe:
            fehlt.append(f"Auswahlfarbe {w}")
        feld = w.master
        if feld is dialog or feld.winfo_class() != "Frame" or feld.master.winfo_class() != "Frame":
            continue
        rahmen = feld.master
        if str(feld.cget("bg")) != str(theme["input"]) or str(rahmen.cget("bg")) not in (rahmenfarbe, fokusfarbe):
            continue
        w.focus_force()
        dialog.update()
        # Ein Fenster im Hintergrund bekommt keinen Fokus; dann gibt es nichts zu prüfen.
        if w.winfo_exists() and dialog.focus_get() is w and str(rahmen.cget("bg")) != fokusfarbe:
            fehlt.append(f"Fokusrahmen {w}")
    return fehlt


def im_bildlauf(widget, dialog):
    while widget is not dialog:
        widget = widget.master
        if widget.winfo_class() == "Canvas":
            return True
    return False


def achsen(dialog):
    """Ränder: linker Textbeginn je Beschriftung und Abstand der unteren Schaltflächen zum Dialogrand."""
    links, unten, hoehen = {}, [], set()
    stapel = [dialog]
    while stapel:
        w = stapel.pop()
        stapel.extend(c for c in w.winfo_children() if c.winfo_class() != "Toplevel")
        if w is dialog or not w.winfo_ismapped():
            continue
        if w.winfo_class() == "Label" and str(w.cget("text")).strip():
            x = w.winfo_rootx() - dialog.winfo_rootx() + int(str(w.cget("padx"))) + int(str(w.cget("bd")))
            links[x] = links.get(x, 0) + 1
        elif (type(w).__name__ == "RoundedButton" or hasattr(w, "command") and hasattr(w, "text")) and not im_bildlauf(w, dialog):
            ende = w.winfo_rooty() + w.winfo_height() - dialog.winfo_rooty()
            unten.append((dialog.winfo_height() - ende, w.winfo_height(),
                          dialog.winfo_width() - (w.winfo_rootx() - dialog.winfo_rootx() + w.winfo_width())))
    if unten:
        rand = min(unten)[0]
        reihe = [u for u in unten if u[0] == rand]
        hoehen = {"rand_unten": rand, "hoehe": reihe[0][1], "rand_rechts": min(u[2] for u in reihe)}
    return {"links": dict(sorted(links.items())), "aktionen": hoehen or None}


def bestand(app, mod, ordner):
    """Künstlicher Bestand und Dateien; Rückgabe: {Dialogname: Öffner}."""
    label = app.create_label("Kundenprojekt mit langem Namen") if hasattr(app, "create_label") else None
    aufgaben = [app.new_item(f"Aufgabe {n}: Angebot und Unterlagen prüfen", due="2026-12-28") for n in range(12)]
    for aufgabe in aufgaben[:5]:
        aufgabe["planned_date"] = mod.date.today().isoformat()
        aufgabe["estimated_minutes"] = 240
    liste = app.new_list_object("Kundenprojekt Winter", aufgaben)
    seite = app.new_list_object("Projektseite", [], list_kind="page",
                                rich_note={"text": "Text zur Seite.\n" * 20, "spans": [], "links": {}})
    app.lists.extend([liste, seite])
    assert app.save_items()
    app.set_active_list(liste["id"])
    csv = ordner / "aufgaben.csv"
    csv.write_text("Titel;Fällig;Notiz;Label;Aufwand\n" + "".join(
        f"Aufgabe {n};2026-12-{n + 10};Notiz {n};Büro;30\n" for n in range(15)), encoding="utf-8")
    ics = ordner / "termine.ics"
    ics.write_text("BEGIN:VCALENDAR\r\nVERSION:2.0\r\n" + "".join(
        f"BEGIN:VEVENT\r\nUID:{n}@x\r\nDTSTART;VALUE=DATE:202612{n + 10}\r\nSUMMARY:Termin {n}\r\nEND:VEVENT\r\n"
        for n in range(15)) + "END:VCALENDAR\r\n", encoding="utf-8")
    patch = mod.glide_exchange_patch
    vorschlag = json.loads((REPO / "skills/glide-to-do/assets/beispiele/aenderungsvorschlag.glideexchange")
                           .read_text(encoding="utf-8"))
    vorschlag["changes"] = [dict(vorschlag["changes"][0], ref=patch.ref(a["id"])) for a in aufgaben[:6]]
    sicherung = ordner / "stand.glideapp"
    nutzlast = app.app_backup_payload()
    app.write_complete_backup(str(sicherung), nutzlast)
    daten, abschnitt = app.read_app_backup_file(str(sicherung))
    vorlage = app.list_templates()[0] if hasattr(app, "list_templates") else dict(title="Vorlage", payload={"lists": [liste]})
    beispiel = REPO / "skills/glide-to-do/assets/beispiele/projekt.glideexchange"

    def notion():
        seiten = [SimpleNamespace(key=f"k{n}", title=f"Seite {n}", path=f"Export/Seite {n}.md", markdown="Text",
                                  asset_paths=()) for n in range(4)]
        zeilen = [SimpleNamespace(page=seite, status=status, target_id=None)
                  for seite, status in zip(seiten, ("new", "changed", "conflict", "unchanged"))]
        return app.notion_import_preview(SimpleNamespace(pages=seiten, members={}, losses=()),
                                         SimpleNamespace(rows=zeilen, absent_source_keys=()), {})

    return {
        "daten_sicherheit": app.show_data_safety_overview, "speicherstatus": app.show_storage_status,
        "sicherungskatalog": app.show_backup_catalog, "sicherungsvergleich": app.show_backup_compare_dialog,
        "fundorte": lambda: app.show_usage_locations_dialog(target=("list", liste["id"])),
        "labels": app.open_label_manager, "startseite": app.show_home_tiles_dialog,
        "verlauf": app.show_history_dialog, "benachrichtigungen": app.open_reminders,
        "tagesentlastung": lambda: app.show_day_relief(days=[mod.date.today().isoformat()]),
        "belegzeiten": app.show_busy_calendar_dialog,
        "export": app.show_exchange_export_dialog,
        "import": lambda: app.show_exchange_import_dialog(path=str(beispiel)),
        "patch": lambda: app.show_exchange_patch_dialog(vorschlag, "Vorschlag.glideexchange"),
        "csv": lambda: app.show_csv_import_dialog(path=str(csv)),
        "ics": lambda: app.show_ics_import_dialog(path=str(ics)),
        "kalenderexport": app.show_calendar_export_dialog, "druck": app.show_print_dialog, "notion": notion,
        "app_sicherung": lambda: app.ask_app_backup_sections(app.describe_app_backup(daten, abschnitt), str(sicherung)),
        "handbuch": app.show_manual_dialog, "kuerzel": app.show_shortcuts_dialog, "galerie": app.show_component_gallery,
        "vorlagenvorschau": lambda: app.confirm_template_preview(vorlage),
        "auswahl": lambda: app.choose_items_dialog("Punkte wählen", "Punkte aus allen Listen"),
        "auswahl_langer_titel": lambda: app.choose_items_dialog("Punkte wählen", LANGER_TITEL),
        "meldung_langer_titel": lambda: app.themed_message_dialog(LANGER_TITEL, "Kurzer Hinweis.", kind="yesno"),
        "meldung": lambda: app.themed_message_dialog("Hinweis", "Ein längerer Hinweistext zum Vorgang. " * 6,
                                                     kind="yesnocancel"),
    }


def masken(app, mod, ordner):
    """M3.4.2b: komplexe Masken; Wert ist der Öffner oder (Öffner, Vorbereitung des offenen Dialogs)."""
    app.set_active_list(app.lists[-2]["id"])
    aufgabe = app.lists[-2]["items"][0]
    aufgabe.update(description="Text zur Aufgabe.\n" * 4, planned_date="2026-12-28", planned_time="09:30",
                   repeat={"art": "taeglich"}, links=[app.lists[-2]["items"][1]["id"]])
    langtext = app.new_item("Erste Zeile des Langtexts\nZweite Zeile\nDritte Zeile", kind="long")
    app.lists[-2]["items"].append(langtext)
    assert app.save_items()

    def reiter(name):
        def vorbereiten(dialog):
            dialog._activate_item_form_tab(name)
        return (lambda: app.item_form_dialog(mode="edit", item=aufgabe)), vorbereiten

    app.settings.update(app.saved_filters.normalize_settings(dict(app.settings, saved_filters=[
        {"id": f"f{n}", "name": f"Offene Aufgaben Nummer {n}"} for n in range(8)])))
    seite = app.new_list_object("Sichtprobe", [], list_kind="page", rich_note={"text": "Gesicherter Text\n" * 80})
    sicherung = dict(app.data_payload(), lists=[seite] + copy.deepcopy(app.lists))
    plan = mod.glide_page_restore.prepare(copy.deepcopy(app.data_payload()), sicherung, seite["id"], set())
    modell = mod.glide_drawing.DrawingModel.blank(32)

    def planung():
        app.selected_items_for_change = lambda *_a, **_k: [aufgabe["id"], app.lists[-2]["items"][1]["id"]]
        try:
            app.set_planning_selected()
        finally:
            del app.selected_items_for_change

    def vorlage():
        with mod.TemplateDraft(app, app.templates[0]) as entwurf:
            entwurf.edit()

    def gesamtausgabe():
        # Die Ausgabe wartet auf den Abbruch, damit ihr Fortschrittsfenster beim Messen offen ist.
        schreiben = mod.glide_markdown_tree.write_tree
        mod.glide_markdown_tree.write_tree = lambda *_a, cancel, **_k: cancel.wait(30)
        try:
            app.export_all_markdown(target=str(ordner / "ausgabe"))
        finally:
            mod.glide_markdown_tree.write_tree = schreiben

    def zeichnung():
        app.create_drawing_from_model(modell, "Zeichnung mit Bildfolge")
        idle(app.root)
        return app.current_drawing_editor()

    return {
        "punkt_neu": lambda: app.item_form_dialog(allow_list_choice=True),
        "punkt_langtext": lambda: app.item_form_dialog(mode="edit", item=langtext),
        **{"punkt_" + name: reiter(name) for name in ("content", "planning", "repeat", "organization", "more")},
        "planung_mehrere": planung,
        "filterverwaltung": lambda: app.saved_filters.show_manager(),
        "karten_waehlen": lambda: app.workspace.choose_cards(scope="list:" + app.lists[-2]["id"]),
        "auftrag": app.edit_exchange_recipe,
        "vorlage": vorlage,
        "pixelsymbol": lambda: app.page_icon_dialog("list", app.lists[-1]["id"]),
        "seite_wiederherstellen": lambda: app.page_restore_preview(plan, sicherung),
        "projektuebersicht": app.show_project_dashboard,
        "tageshinweise": app.show_daily_hints,
        "gesamtausgabe": gesamtausgabe,
        "bildfolge": lambda: app.drawing_animation_dialog(zeichnung()),
        "bildfolge_vorschau": lambda: zeichnung().show_animation_preview(),
        "zeichenfarbe": lambda: app.drawing_color_dialog("#336699"),
        "symbolvorschau": lambda: app.drawing_icon_preview(modell),
        "zeichnung_uebernehmen": lambda: app.drawing_import_preview_dialog(modell, "Datei.png", allow_replace=True,
                                                                           current_title="Zeichnung"),
    }


def bildschirm_vorgeben(mod, breite, hoehe):
    """Tk meldet einen kleineren Bildschirm; die Monitorabfrage von Windows entfällt dafür."""
    mod.tk.Misc.winfo_screenwidth = lambda _fenster: breite
    mod.tk.Misc.winfo_screenheight = lambda _fenster: hoehe
    window_geometry = sys.modules["glide_shell.window_geometry"]
    for ort in (window_geometry, mod.glide_form):
        if hasattr(ort, "_windows_monitor"):
            ort._windows_monitor = lambda _fenster, _lage=None: None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--app", type=Path, default=REPO / "src/glide/app.pyw", help="andere `app.pyw` messen")
    parser.add_argument("--skalierung", type=float, default=1.0)
    parser.add_argument("--sprache", choices=("de", "en"), default="de")
    parser.add_argument("--schrift", default="mittel")
    parser.add_argument("--design", choices=("light", "dark"), default="light")
    parser.add_argument("--fenster", default="1280x800")
    parser.add_argument("--leiste", type=int, default=40, help="Höhe der Taskleiste bei 100 %%")
    parser.add_argument("--bildschirm", help="kleineren Bildschirm vorgeben, etwa 1280x720 (Full HD bei 150 %%)")
    parser.add_argument("--dialog", action="append")
    parser.add_argument("--masken", action="store_true", help="komplexe Masken (M3.4.2b) statt der Dialoge aus M3.4.2")
    parser.add_argument("--bild", action="store_true", help="PNG je Dialog (ImageMagick `import`)")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    ergebnis = {}
    with tempfile.TemporaryDirectory(prefix="glide-dm-") as ordner:
        os.environ["GLIDE_DATA_DIR"] = str(Path(ordner) / "daten")
        mod = lade_app(args.app.resolve())
        mod.glide_i18n.set_language(args.sprache)
        if args.bildschirm:
            bildschirm_vorgeben(mod, *map(int, args.bildschirm.split("x")))
        root = mod.tk.Tk()
        root.tk.call("tk", "scaling", float(root.tk.call("tk", "scaling")) * args.skalierung)
        fehler = []
        root.report_callback_exception = lambda *e: fehler.append("".join(traceback.format_exception(*e))[-500:])
        app = mod.ListApp(root)
        app.settings.update(ui_font_size=args.schrift, language=args.sprache)
        mod.glide_i18n.set_language(args.sprache)
        app.apply_ui_font()
        app.set_design(args.design, apply_now=False)
        app.apply_theme()
        root.geometry(args.fenster + "+0+0")
        idle(root)
        for name in ("show_info", "show_warning", "show_error"):
            setattr(app, name, lambda *a, _n=name, **k: fehler.append(f"{_n}: {a[:2]}"))
        unberuehrt = mod.tk.Toplevel(root)
        vorgabe = unberuehrt.minsize()[1]
        unberuehrt.destroy()
        nutzbar = root.winfo_screenheight() - round(args.leiste * args.skalierung)
        aktuell = {}

        def messe(dialog, *_a, **_k):
            app.ensure_dialog_min_width(dialog)
            if aktuell.get("vorbereiten"):
                aktuell.pop("vorbereiten")(dialog)
            dialog.deiconify()
            dialog.lift()
            idle(dialog, 8)
            unten = dialog.winfo_rooty() + dialog.winfo_height()
            rechts = dialog.winfo_rootx() + dialog.winfo_width()
            aktuell["natuerlich"] = dict(groesse=[dialog.winfo_width(), dialog.winfo_height()],
                                         schirm=max(0, unten - nutzbar, rechts - root.winfo_screenwidth(),
                                                    -dialog.winfo_rootx(), -dialog.winfo_rooty()), **befunde(dialog), **achsen(dialog))
            if args.bild:
                import subprocess
                subprocess.run(["import", "-window", str(dialog.winfo_id()), str(args.out / (aktuell["name"] + ".png"))],
                               check=False)
            klein = dialog.minsize()
            if klein[0] > 1 and dialog.resizable() != (False, False):
                # Ohne eigene Mindesthöhe lässt sich der Dialog beliebig stauchen; gemessen wird bei 400 px.
                klein = kleinste_groesse(klein, vorgabe)
                dialog.geometry("%dx%d" % klein)
                idle(dialog, 8)
                # `form_dialog.build` passt seine Höhe 30 ms nach einem Breitenwechsel an.
                dialog.after(60, lambda: dialog.setvar("glide_messung_ruhe", 1))
                dialog.wait_variable("glide_messung_ruhe")
                idle(dialog)
                aktuell["klein"] = dict(groesse=[dialog.winfo_width(), dialog.winfo_height()], **befunde(dialog))
            aktuell["natuerlich"]["eingaben"] = eingaben(dialog, app.theme)
            dialog.destroy()
            idle(root)

        app.run_modal = messe
        oeffner = bestand(app, mod, Path(ordner))
        if args.masken:
            oeffner = masken(app, mod, Path(ordner))
        idle(root)
        for name, oeffne in oeffner.items():
            if args.dialog and name not in args.dialog:
                continue
            aktuell.clear()
            aktuell["name"] = name
            fehler.clear()
            vorher = set(root.winfo_children())
            if isinstance(oeffne, tuple):
                oeffne, aktuell["vorbereiten"] = oeffne
            try:
                oeffne()
                if "natuerlich" not in aktuell:
                    neu = [w for w in root.winfo_children() if w not in vorher and w.winfo_class() == "Toplevel"]
                    if neu:
                        messe(neu[-1])
            except Exception:
                fehler.append(traceback.format_exc()[-700:])
            idle(root)
            for rest in root.winfo_children():
                if rest not in vorher and rest.winfo_class() == "Toplevel" and rest.winfo_exists():
                    rest.destroy()
            ergebnis[name] = dict(aktuell, fehler=list(fehler))
            print(name, json.dumps({k: v for k, v in ergebnis[name].items() if k != "name"}, ensure_ascii=False), flush=True)
        app.cancel_pending_callbacks()
        app.release_data_lock()
        root.destroy()
    (args.out / "messung.json").write_text(json.dumps(ergebnis, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
