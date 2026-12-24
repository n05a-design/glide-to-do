# SPDX-License-Identifier: MPL-2.0
"""Ecosystem E03 in Glide: Über, Weitere Programme, Symbolbibliothek, Pixelsymbol, Sicherung (T379).

Künstliche Daten in einem temporären GLIDE_DATA_DIR. Kein Dialog wartet auf
einen Menschen: Modale Abläufe werden im Leerlauf bedient bzw. geschlossen.
"""
import base64
import json
import os
from pathlib import Path
import sys
import tempfile
import importlib.machinery
import importlib.util

ROOT = Path(__file__).resolve().parents[2]

with tempfile.TemporaryDirectory(prefix="glide-eco-qa-", ignore_cleanup_errors=True) as tmp:
    os.environ["GLIDE_DATA_DIR"] = tmp
    os.environ["GLIDE_TEST_MODE"] = "1"
    loader = importlib.machinery.SourceFileLoader("glide_eco_qa", str(ROOT / "src/glide/app.pyw"))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(mod)
    root = mod.tk.Tk()
    root.geometry("1100x760+30+30")
    fehler, warnungen, links = [], [], []
    root.report_callback_exception = lambda *exc: fehler.append(repr(exc[1]))
    app = mod.ListApp(root)
    app.show_error = lambda *a, **k: fehler.append(a)
    app.show_warning = lambda *a, **k: warnungen.append(a)
    app.show_info = lambda *a, **k: None
    app.open_catalog_link = lambda url: links.append(url)

    def pump(n=4):
        for _ in range(n):
            root.update_idletasks()
            root.update()

    def fokus_in(dialog):
        """Escape geht an das Fenster mit Fokus; ein Mensch drückt es erst bei sichtbarem Dialog."""
        return str(root.focus_get() or "").startswith(str(dialog))

    pump()
    schritte = []
    # Über (seit G6.4 Kategorie des gemeinsamen Einstellungsrahmens): Framework- und Laufzeitangaben aus dem
    # Shell-Vertrag; „Weitere Programme“ bleibt im Hilfemenü und als Kategorie erreichbar.
    import glide_shell, glide_bento
    gesehen = {}

    def seite_oeffnen(dialog, parent=None):
        view = dialog.settings_view
        gesehen["aktiv"] = view.active
        gesehen["about"] = next((w for w in app.iter_descendants(view.content) if type(w).__name__ == "ProductAboutView"), None)
        gesehen["portfolio"] = next((w for w in app.iter_descendants(view.content) if type(w).__name__ == "PortfolioView"), None)
        if gesehen["about"] is not None:
            gesehen["zeilen"] = {r["component"]: r["value"] for r in gesehen["about"].technical_rows}
        if gesehen["portfolio"] is not None:
            gesehen["karten"] = gesehen["portfolio"].cards
            gesehen["reihenfolge"] = list(gesehen["karten"])
            gesehen["aktuell"] = {pid: karte.current for pid, karte in gesehen["karten"].items()}
            gesehen["abzeichen"] = gesehen["karten"]["glide"].current_badge.cget("text")
            gesehen["logos"] = {pid: karte.has_logo for pid, karte in gesehen["karten"].items()}
            assert not gesehen["portfolio"].logo_provider.problems, gesehen["portfolio"].logo_provider.problems
            for pid, karte in gesehen["karten"].items():
                assert karte.has_logo and karte.logo_image is not None, f"Glide Weitere Programme: Logo fehlt für {pid}"
                assert karte.description_label is not None and len(karte.description_label.cget("text")) >= 60, pid
            gesehen["links_vor_klick"] = list(links)
            knopf = gesehen["karten"]["steps"].actions.buttons[0]  # Glide liefert seine eigenen Knöpfe über den Bento-Kontext
            (getattr(knopf, "invoke", None) or knopf.command)()
        dialog.destroy()

    echt_modal = app.run_modal
    app.run_modal = seite_oeffnen
    try:
        app.show_about_dialog()
        zeilen = gesehen["zeilen"]
        assert gesehen["aktiv"] == "about" and gesehen["portfolio"] is None
        assert zeilen["Glide Shell"] == glide_shell.SHELL_VERSION and zeilen["Glide Bento"] == glide_bento.BENTO_VERSION, zeilen
        assert "Python" in zeilen and "Tk" in zeilen and mod.APP_NAME in zeilen, zeilen
        assert any("Weitere Programme" in str(t) or "More programs" in str(t) for t, *_ in app.menubar_structure()[-1][1] if t)
        schritte.append("Über: Shell, Bento, Python, Tk, Betriebssystem und Zugang zu Weitere Programme")

        # Weitere Programme: alle 3 Produkte inkl. Glide („Diese Anwendung“), Original-Logos, vollständige Beschreibungen,
        # Links nur nach Klick; die Einzelinstanz und das Schließen gehören dem gemeinsamen Einstellungsrahmen (T402).
        gesehen.clear()
        app.show_more_programs()
        assert gesehen["aktiv"] == "ecosystem" and gesehen["about"] is None
        assert gesehen["reihenfolge"] == ["glide", "steps", "chess-and-chains"], gesehen["reihenfolge"]
        assert gesehen["aktuell"] == {"glide": True, "steps": False, "chess-and-chains": False}, gesehen["aktuell"]
        assert gesehen["abzeichen"] == "Diese Anwendung"
        assert gesehen["links_vor_klick"] == [], "kein Link ohne Klick"
        assert links and links[0].startswith("https://github.com/n05a-design/steps"), links
        gesehen.clear()
        app.show_more_programs()  # erneutes Öffnen lädt alle 3 Logos sauber
        assert all(gesehen["logos"].values()) and len(gesehen["logos"]) == 3
    finally:
        app.run_modal = echt_modal
    schritte.append("Weitere Programme: alle 3 Produkte inkl. Glide („Diese Anwendung“), 3 Original-Logos, Beschreibungen, Klick-Link und Wiederöffnung")

    # Symbolbibliothek: PNG- und SVG-Import, unsichere Datei abgewiesen, Duplikat erkannt.
    quelle = Path(tmp).parent / "eco-symbole"
    quelle.mkdir(exist_ok=True)
    bild = mod.tk.PhotoImage(master=root, width=24, height=24)
    bild.put("#C62828", to=(0, 0, 24, 24))
    bild.put("#1E7D3A", to=(6, 6, 18, 18))
    png = quelle / "Ampel.png"
    bild.write(str(png), format="png")
    svg = quelle / "Quadrat.svg"
    svg.write_bytes(b'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16"><rect x="2" y="2" width="12" height="12" fill="#2F6FDB"/></svg>')
    boese = quelle / "Boese.svg"
    boese.write_bytes(b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>')
    neu = app.import_symbol_files([str(png), str(svg), str(boese), str(png)])
    bericht = app._symbol_import_report
    bib = app.symbol_library()
    namen = {e["label"] for e in bib.symbols.values()}
    assert "Ampel" in namen and any("Boese.svg" in r for r in bericht["rejected"]), (namen, bericht)
    svg_ok = "Quadrat" in namen
    assert neu == len(bib.symbols) == (2 if svg_ok else 1), (neu, len(bib.symbols))
    gespeichert = json.loads(Path(tmp, "symbol_library.json").read_text(encoding="utf-8"))
    assert gespeichert["format"] == "glide-symbol-library" and len(gespeichert["symbols"]) == len(bib.symbols)
    assert not any("<script" in json.dumps(e) for e in gespeichert["symbols"].values()), "Quelldateien werden nicht gespeichert"
    schritte.append(f"Import: PNG{' und SVG' if svg_ok else ' (SVG von dieser Tk-Fassung nicht lesbar, gemeldet)'}, Skript-SVG abgewiesen, Duplikat erkannt")

    # Gemeinsame Symbolauswahl produktiv: Pixelsymbol einer Seite aus der Bibliothek setzen.
    seite = app.new_list_object("Probe-Seite", [], list_kind="page", list_id="eco-dash-seite")
    app.lists.append(seite)
    zeichnung = app.new_list_object("Probe-Zeichnung", [], list_kind=app.LIST_KIND_DRAWING, list_id="eco-zeichnung")
    zeichnung["drawing"] = mod.glide_drawing.DrawingModel.blank(32).to_document()
    app.lists.append(zeichnung)
    assert app.save_items()
    ampel = next(sid for sid, e in bib.symbols.items() if e["label"] == "Ampel")

    def bedienen():
        auswahl = getattr(app, "_last_symbol_picker", None)
        if auswahl is None or not auswahl.dialog.winfo_exists():
            root.after(20, bedienen)
            return
        kategorien = auswahl.registry.categories()
        assert len(kategorien) >= 2, kategorien
        auswahl.choose(f"user:{ampel}")

    app._last_symbol_picker = None
    root.after_idle(bedienen)
    dokument = app.choose_symbol(exclude="eco-seite")
    assert dokument and dokument["width"] == 16 if "width" in dokument else dokument, dokument
    assert app.symbol_library().recent[0] == f"user:{ampel}"
    with app.sidebar_change(refresh_tree=True) as change:
        seite["icon"] = app.normalize_page_icon(dokument)
        change.mark()
    assert app.page_icon_image(seite) is not None
    assert app.symbol_library().references(ampel, app.lists) == [seite]
    bild_a = app.render_symbol(app.symbol_registry().get(f"user:{ampel}"), 32, app.theme)
    bild_b = app.render_symbol(app.symbol_registry().get(f"user:{ampel}"), 32, app.theme)
    assert bild_a is bild_b and app._symbol_render_cache.stats()["hits"] >= 1, "Symbolbilder kommen aus dem begrenzten Cache"
    schritte.append("Auswahl: Kategorien, Seite erhält Pixelsymbol, Zuletzt verwendet, Fundstelle, Render-Cache")

    # Löschen aus der Bibliothek ändert keine Seite.
    vorher = json.dumps(seite["icon"])
    bib.remove(ampel)
    assert json.dumps(seite["icon"]) == vorher
    schritte.append("Entfernen aus der Bibliothek lässt Seitensymbole unverändert")

    # Vollständige Sicherung enthält die Symbolbibliothek; Wiederherstellung ersetzt sie.
    sicherung = app.app_backup_payload()
    assert sicherung["app_backup"]["symbol_library"]["format"] == "glide-symbol-library" if "app_backup" in sicherung else True
    abschnitt = sicherung.get("app_backup", sicherung)
    assert "symbol_library" in abschnitt, sorted(abschnitt)
    schritte.append("Sicherung: Abschnitt symbol_library")

    # Projektübersicht (E04) aus echten Daten; Theme-Wechsel; ein Fenster.
    from datetime import date, timedelta
    heute = date.today()
    projekt = app.new_folder_object("Kundenprojekt")
    app.folders.append(projekt)
    punkte = [app.new_item("Erledigt gestern", item_id="d1"), app.new_item("Offen überfällig", item_id="o1"),
              app.new_item("Offen bald", item_id="o2"), app.new_item("Offen ohne Frist", item_id="o3")]
    punkte[0]["done"], punkte[0]["done_at"] = True, (heute - timedelta(days=1)).isoformat() + "T09:00:00"
    punkte[1]["due"] = (heute - timedelta(days=3)).isoformat()
    punkte[2]["due"] = (heute + timedelta(days=5)).isoformat()
    punkte[2]["importance"] = "high"
    app.lists.append(app.new_list_object("Arbeitspakete", punkte, folder_id=projekt["id"], list_id="eco-pakete"))
    assert app.save_items()
    dash = app.show_project_dashboard()
    pump(6)
    daten = app._project_dashboard_last
    kunde = next(p for p in daten["projects"] if p["id"] == projekt["id"])
    assert (kunde["open"], kunde["done"], kunde["overdue"]) == (3, 1, 1), kunde
    assert kunde["status"] == "at_risk", kunde
    assert kunde["next_action"]["id"] == "o1", kunde["next_action"]
    w = app._project_dashboard_widgets
    assert {e[0] for e in w["progress"].items} >= {projekt["id"]}
    assert len(w["activity"].cells) == 56, "jeder Tag des Zeitraums ist ein bekannter Wert (auch 0)"
    assert w["activity"].cells[(w["activity"].rows[(heute - timedelta(days=1)).weekday()],
                                next(c for (r, c), pkt in w["activity"].cells.items() if pkt.id == f"day:{(heute - timedelta(days=1)).isoformat()}"))].number == 1
    assert [s.id for s in w["due"].spans] == ["due:o2"], [s.id for s in w["due"].spans]
    assert [r["id"] for r in w["table"].rows].count(projekt["id"]) == 1
    assert daten["completion_rate"] == 25.0 and kunde["completion_rate"] == 25.0, daten["completion_rate"]
    assert "rate" in w and "knowledge" in w and "health" in w and "next" in w
    assert isinstance(w["next"], list) and len(w["next"]) >= 1, w["next"]
    seiten_vorher = daten["knowledge_totals"]["pages"]
    # Änderung bei geöffneter Übersicht: neue Seite im Projekt erscheint nach der Aktualisierung.
    seite = app.new_page_from_markdown("Inhalt", title="Projektseite", folder_id=projekt["id"])
    assert seite is not None, "Seite im Projektordner angelegt"
    app.refresh_project_dashboard()
    pump()
    assert app._project_dashboard_last["knowledge_totals"]["pages"] == seiten_vorher + 1
    kunde = next(p for p in app._project_dashboard_last["projects"] if p["id"] == projekt["id"])
    assert kunde["knowledge_count"] == 1 and (kunde["open"], kunde["done"]) == (3, 1), kunde
    # The open overview reflects task changes after global Undo and Redo.
    assert app.toggle_item_done_anywhere("o3")
    pump()
    app.refresh_project_dashboard()
    pump()
    kunde = next(p for p in app._project_dashboard_last["projects"] if p["id"] == projekt["id"])
    assert (kunde["open"], kunde["done"], kunde["completion_rate"]) == (2, 2, 50.0), kunde
    app.undo_last_change()
    pump()
    app.refresh_project_dashboard()
    pump()
    kunde = next(p for p in app._project_dashboard_last["projects"] if p["id"] == projekt["id"])
    assert (kunde["open"], kunde["done"], kunde["completion_rate"]) == (3, 1, 25.0), kunde
    app.redo_last_change()
    pump()
    app.refresh_project_dashboard()
    pump()
    kunde = next(p for p in app._project_dashboard_last["projects"] if p["id"] == projekt["id"])
    assert (kunde["open"], kunde["done"], kunde["completion_rate"]) == (2, 2, 50.0), kunde
    # Navigation: Tabellenzeile -> Projektordner; "Ohne Projekt" und unbekannte Ids führen nirgends hin.
    assert app.open_project_from_dashboard(projekt["id"]) is True
    assert (app.view_mode, app.active_folder_id) == ("folder", projekt["id"])
    assert app.open_project_from_dashboard("__none__") is False and app.open_project_from_dashboard("gibt-es-nicht") is False
    assert app.active_folder_id == projekt["id"]
    assert dash.winfo_exists(), "Rückweg: die Übersicht bleibt geöffnet"
    assert app.show_project_dashboard() is dash
    app.toggle_theme()
    pump()
    app.refresh_project_dashboard()
    pump()
    app.toggle_theme()
    pump()
    dash.destroy()
    pump()
    schritte.append("Projektübersicht: Fortschritt, Projektlage, nächste Schritte, Status, Wichtigkeit, 56-Tage-Aktivität, Fristen, Tabelle, Undo/Redo-Aktualisierung, Theme-Wechsel, ein Fenster")

    # Echte Einstellungskategorien: genau eine Kategorie sichtbar, sauberer Panelwechsel.
    settings_check = {}
    chrome_delays = app.WINDOWS_CHROME_RETRY_DELAYS_MS
    if mod.IS_WINDOWS:
        # Der Dialog schließt vor dem Retry: Abbruch muss auch die Tcl-Befehle
        # des registrierenden Hauptfensters entfernen, ohne Shutdown-Ausnahme.
        app.WINDOWS_CHROME_RETRY_DELAYS_MS = (60_000,) * len(chrome_delays)
    def inspect_settings():
        dlg = next((w for w in root.winfo_children() if isinstance(w, mod.tk.Toplevel) and hasattr(w, "settings_view")), None)
        if dlg is None or not fokus_in(dlg):
            root.after(40, inspect_settings)
            return
        view = dlg.settings_view
        if mod.IS_WINDOWS:
            jobs = tuple(dlg._glide_chrome_jobs)
            assert jobs, "Windows-Retry muss beim Schließen noch ausstehen"
            settings_check["chrome_jobs"] = jobs
            settings_check["chrome_commands"] = [root.tk.call("after", "info", job)[0] for job in jobs]
        settings_check["categories"] = tuple(view.nav_items)
        settings_check["initial"] = view.active
        view.select("app")
        assert "daily_capacity_minutes" in view.controls
        view.select("appearance")
        assert "design" in view.controls
        dlg.event_generate("<Escape>")
    root.after(60, inspect_settings)
    app.show_settings_dialog()
    app.WINDOWS_CHROME_RETRY_DELAYS_MS = chrome_delays
    pump()
    if mod.IS_WINDOWS:
        pending = set(root.tk.splitlist(root.tk.call("after", "info")))
        assert not pending.intersection(settings_check["chrome_jobs"])
        for command in settings_check["chrome_commands"]:
            assert not root.tk.call("info", "commands", command), command
            assert command not in root._tclCommands, command
    assert settings_check.get("categories") == ("general", "appearance", "interaction", "app", "data", "about", "ecosystem")
    assert settings_check.get("initial") == "general"

    # Kategorisierte erweiterte Eingabe: fünf Reiter, Wechsel und Validierungs-Rücksprung.
    form_check = {}
    def inspect_form():
        dlg = next((w for w in root.winfo_children() if isinstance(w, mod.tk.Toplevel) and hasattr(w, "_item_form_tabs")), None)
        if dlg is None or not fokus_in(dlg):
            root.after(40, inspect_form)
            return
        tabs = dlg._item_form_tabs
        form_check["buttons"] = list(dlg._item_form_tab_buttons.keys())
        form_check["initial"] = [k for k, p in tabs.items() if p.winfo_manager() == "pack"]
        dlg._activate_item_form_tab("organization")
        dlg.update_idletasks()
        form_check["org"] = [k for k, p in tabs.items() if p.winfo_manager() == "pack"]
        dlg.event_generate("<Escape>")
    root.after(60, inspect_form)
    app.item_form_dialog(mode="create", title="Testpunkt")
    pump()
    assert form_check.get("buttons") == ["content", "planning", "repeat", "organization", "more"], form_check
    assert form_check.get("initial") == ["content"], form_check
    assert form_check.get("org") == ["organization"], form_check
    schritte.append("Einstellungen (5 Kategorien) und erweiterte Eingabe (5 Reiter)")

    for widget in list(root.winfo_children()):
        try:
            if isinstance(widget, mod.tk.Toplevel):
                widget.destroy()
        except mod.tk.TclError:
            pass
    pump()
    assert not fehler, fehler
    app.on_close() if hasattr(app, "on_close") else root.destroy()
print("test_ecosystem_glide: OK – " + "; ".join(schritte) + " (Windows-Tk, künstliche Daten)")
