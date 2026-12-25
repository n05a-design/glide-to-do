#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""HQA-028 bis HQA-030: Fehler stehen am Feld, ein mehrzeiliger Punkt ist ganz ausgewählt, gesperrte Felder bleiben lesbar.

Öffnet jede Maske mit Feldprüfung in der echten App mit künstlichen Daten,
gibt etwas Ungültiges ein und bestätigt. Danach muss die Maske offen sein, der
Fokus im fehlerhaften Feld stehen und die Meldung direkt darunter; Feld und
Meldung sind zusammen sichtbar, der Dialog bleibt auf dem Bildschirm und die
Anordnung kommt zur Ruhe. Geprüft bei 1280 × 720 mit normaler und bei
960 × 540 mit der größten Schrift.

Aufruf: python3 -B tests/integration/test_feldfehler.py
"""
import os
import subprocess
import sys
import tempfile
import time
import traceback
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WURZEL / "tests/tools"))
from dialog_messung import bildschirm_vorgeben, idle, im_bildlauf, lade_app  # noqa: E402

LAEUFE = (("1280x720", "mittel", "de"), ("960x540", "sehr_gross", "de"), ("960x540", "sehr_gross", "en"))
LEISTE = 40


def nachfahren(widget):
    stapel = [widget]
    while stapel:
        w = stapel.pop()
        stapel.extend(c for c in w.winfo_children() if c.winfo_class() not in ("Toplevel", "Menu"))
        yield w


class Lauf:
    def __init__(self, schirm, schrift, sprache, ordner):
        self.name = f"{schirm} {schrift} {sprache}"
        self.mod = mod = lade_app(WURZEL / "src/glide/app.pyw")
        self.hoehe = int(schirm.split("x")[1])
        bildschirm_vorgeben(mod, *map(int, schirm.split("x")))
        self.root = root = mod.tk.Tk()
        self.stoerungen = []
        root.report_callback_exception = lambda *e: self.stoerungen.append("".join(traceback.format_exception(*e))[-900:])
        self.app = app = mod.ListApp(root)
        app.settings.update(ui_font_size=schrift, language=sprache)
        assert app.settings["ui_font_size"] in app.UI_FONT_SIZE_CHOICES
        mod.glide_i18n.set_language(sprache)
        app.apply_ui_font()
        app.apply_theme()
        root.geometry(f"{min(1200, int(schirm.split('x')[0]))}x{self.hoehe - 90}+0+0")
        for name in ("show_info", "show_warning", "show_error"):
            setattr(app, name, lambda *a, _n=name, **k: self.stoerungen.append(f"{_n}: {a[:2]}"))
        self.aufgaben = [app.new_item(f"Aufgabe {n}: Angebot prüfen", due="2026-12-28") for n in range(3)]
        self.langtext = app.new_item("Erste Zeile\nZweite Zeile\nDritte Zeile", kind=app.ITEM_KIND_LONG)
        self.liste = app.new_list_object("Projekt", [self.langtext, *self.aufgaben])
        app.lists.append(self.liste)
        assert app.save_items()
        app.set_active_list(self.liste["id"])
        self.ruhe()

    def ruhe(self, sekunden=0.08):
        ende = time.monotonic() + sekunden
        while time.monotonic() < ende:
            idle(self.root, 1)
            time.sleep(.005)

    # --- Zustand einer Meldung ---------------------------------------------------------------
    def pruefe(self, was, dialog, feld, errors, *, fokus=True):
        """Meldung sichtbar direkt unter `feld`, Fokus im Feld, Anordnung in Ruhe."""
        info = f"[{self.name}] {was}"
        assert dialog.winfo_exists(), f"{info}: Maske wurde geschlossen"
        assert not self.stoerungen, f"{info}: {self.stoerungen}"
        assert errors.text, f"{info}: keine Meldung am Feld"
        label = errors.message_of(feld)
        assert label is not None and label.winfo_ismapped(), f"{info}: Meldung steht nicht an diesem Feld"
        assert label.cget("text") == errors.text and str(label.cget("fg")) == self.app.theme["delete"], info
        abstand = label.winfo_rooty() - errors.row.winfo_rooty() - errors.row.winfo_height()
        assert 0 <= abstand <= 6, f"{info}: {abstand} px zwischen Feld und Meldung"
        assert label.winfo_height() >= label.winfo_reqheight() and label.winfo_width() >= label.winfo_reqwidth(), \
            f"{info}: Meldung abgeschnitten"
        gleiche = [w for w in nachfahren(dialog) if w.winfo_class() == "Label" and w.winfo_ismapped()
                   and errors.text in str(w.cget("text"))]
        assert gleiche == [label], f"{info}: Meldung steht mehrfach da {gleiche}"
        if fokus:
            ziel = dialog.focus_lastfor()
            assert ziel is not None and f"{ziel}.".startswith(f"{feld}."), f"{info}: Fokus auf {ziel} statt {feld}"
            flaeche = errors.canvas or dialog
            oben, unten = flaeche.winfo_rooty(), flaeche.winfo_rooty() + flaeche.winfo_height()
            assert label.winfo_rooty() + label.winfo_height() <= unten + 1, f"{info}: Meldung unter dem Rand"
            if errors.label.winfo_height() + errors.row.winfo_height() + 4 <= unten - oben:
                assert feld.winfo_rooty() >= oben - 1, f"{info}: Feld über dem Rand"
        if dialog is not self.root:
            ende = dialog.winfo_rooty() + dialog.winfo_height()
            assert dialog.winfo_rooty() >= 0 and ende <= self.hoehe - LEISTE + 1, f"{info}: Dialog endet bei {ende} px"
        # Nichts pendelt: Lage und Größe bleiben über mehrere Ereignisrunden gleich.
        def lage():
            return (label.winfo_rooty(), label.winfo_height(), feld.winfo_rooty(), dialog.winfo_width(), dialog.winfo_height())
        vorher = lage()
        for _ in range(5):
            self.ruhe(.03)
            assert lage() == vorher, f"{info}: Anordnung bewegt sich {vorher} {lage()}"

    @staticmethod
    def errors_von(dialog):
        return next(w._glide_field_errors for w in (dialog, *nachfahren(dialog)) if hasattr(w, "_glide_field_errors"))

    def ok(self, dialog):
        """Die bestätigende Schaltfläche: ganz rechts unten."""
        knoepfe = [w for w in nachfahren(dialog) if isinstance(w, self.mod.RoundedButton) and w.winfo_ismapped()
                   and not im_bildlauf(w, dialog)]
        max(knoepfe, key=lambda w: (w.winfo_rooty() // 20, w.winfo_rootx())).command()
        self.ruhe()

    def maske(self, was, oeffnen, *faelle, danach=None):
        """`faelle`: Funktionen (dialog) -> (Name, erwartetes Feld), die etwas Ungültiges eintragen."""
        gelaufen = []

        def modal(dialog, *_a, **_k):
            self.app.ensure_dialog_min_width(dialog)
            dialog.deiconify()
            self.ruhe()
            for fall in faelle:
                name, feld = fall(dialog)
                self.ruhe()
                self.ok(dialog)
                self.pruefe(f"{was}, {name}", dialog, feld, self.errors_von(dialog))
                gelaufen.append(name)
            if danach is not None:
                danach(dialog)
                self.ruhe()
                self.ok(dialog)
                assert not dialog.winfo_exists(), f"[{self.name}] {was}: gültige Eingabe wird abgelehnt"
            else:
                dialog.destroy()

        vorher, self.app.run_modal = self.app.run_modal, modal
        try:
            ergebnis = oeffnen()
        finally:
            self.app.run_modal = vorher
        self.ruhe()
        assert not self.stoerungen, f"[{self.name}] {was}: {self.stoerungen}"
        assert len(gelaufen) == len(faelle), f"[{self.name}] {was}: Maske nicht geöffnet"
        print(f"OK  [{self.name}] {was}: {', '.join(gelaufen)}", flush=True)
        return ergebnis


def setze(entry, text):
    entry.delete(0, "end")
    entry.insert(0, text)


def eingaben(dialog, klasse="Entry"):
    return sorted((w for w in nachfahren(dialog) if w.winfo_class() == klasse and w.winfo_ismapped()),
                  key=lambda w: (w.winfo_rooty(), w.winfo_rootx()))


def kalenderfelder(lauf, dialog):
    return sorted((w for w in nachfahren(dialog) if isinstance(w, lauf.mod.DueField) and w.winfo_ismapped()),
                  key=lambda w: w.winfo_rooty())


def dialoge(lauf):
    app, mod = lauf.app, lauf.mod

    def datum(text, stelle=0, uhr=False):
        def fall(dialog):
            feld = kalenderfelder(lauf, dialog)[stelle]
            ziel = feld.time_entry if uhr else feld.date_entry
            setze(ziel, text)
            return ("Uhrzeit" if uhr else "Datum"), ziel
        return fall

    def eintrag(name, text, stelle=0):
        def fall(dialog):
            ziel = eingaben(dialog)[stelle]
            setze(ziel, text)
            return name, ziel
        return fall

    wert = lauf.maske("Texteingabe", lambda: app.themed_input_dialog("Link", "Adresse", check=mod.glide_interaction.link_problem),
                      eintrag("Adresse", "keine Adresse"), danach=lambda d: setze(eingaben(d)[0], "https://example.org"))
    assert wert == "https://example.org"
    lauf.maske("Label anlegen", app.create_label_interactively, eintrag("Name", ""), eintrag("langer Name", "x" * 300))
    lauf.maske("Anhang umbenennen", lambda: app.ask_attachment_name("Bildschirmfoto " * 8 + ".png"),
               eintrag("Zeichen", "a?b.png"), danach=lambda d: setze(eingaben(d)[0], "Bild.png"))
    lauf.maske("Fälligkeit", lambda: app.themed_due_dialog("2026-12-28", None), datum("abc"))
    lauf.maske("Bearbeitungstag mit Auslastung", lambda: app.themed_due_dialog(
        "2026-12-28", None, title="Bearbeitungstag", planning_preview_ids=[lauf.aufgaben[0]["id"]]), datum("abc"))
    lauf.maske("Benachrichtigung verschieben", lambda: app.themed_due_dialog(
        "2027-03-28", "01:00", title="Zeitpunkt",
        check=lambda *zeit: mod.glide_interaction.problem_of(app.local_reminder_time, *zeit)),
        datum("", uhr=True))
    for feld in ("due", "planned"):
        lauf.maske(f"Aufgabenfeld {feld}", lambda f=feld: app.edit_task_field(lauf.aufgaben[0]["id"], f), datum("abc"))
    lauf.maske("Neue Liste", app.create_container_dialog, lambda d: ("Titel", eingaben(d)[0]))
    lauf.maske("Neuer Ordner", lambda: app.create_container_dialog("folder"), lambda d: ("Titel", eingaben(d)[0]))
    lauf.maske("Seitendetails", lambda: app.themed_page_details_dialog("Details", "", "Text", page=lauf.liste),
               lambda d: ("Titel", eingaben(d)[0]))

    ordner = app.new_folder_object("Notizbuch", folder_kind="journal")
    app.folders.append(ordner)
    vorher, app.active_folder_id = app.active_folder_id, ordner["id"]
    lauf.maske("Notizbuch filtern", app.show_journal_filter_dialog, datum("abc"),
               lambda d: (setze(kalenderfelder(lauf, d)[0].date_entry, "28.12.2026"), datum("abc", 1)(d))[1])
    app.active_folder_id = vorher

    def filter_zeitraum(dialog):
        menue = next(w for w in nachfahren(dialog) if isinstance(w, mod.AppOptionMenu)
                     and w.variable.get() == mod.glide_i18n.t("saved_view.choice.planned_any", "Jeder Bearbeitungstag"))
        setze(eingaben(dialog)[0], "Filter")
        menue.variable.set(mod.glide_i18n.t("saved_view.choice.planned_range", "Zeitraum"))
        lauf.ruhe()
        return "Zeitraum", next(iter(lauf.errors_von(dialog).row and [lauf.errors_von(dialog).widget]))
    vorhanden = {"id": "f1", "name": "Offen", "query": "", "list_ids": [], "label_ids": [], "status": "open",
                 "importance": "all", "due": "any", "label_mode": "any"}
    lauf.maske("Filter", lambda: app.saved_filters.edit_dialog(vorhanden), eintrag("Name", ""), filter_zeitraum)

    def planung():
        app.selected_items_for_change = lambda *_a, **_k: [aufgabe["id"] for aufgabe in lauf.aufgaben[:2]]
        try:
            app.set_planning_selected()
        finally:
            del app.selected_items_for_change

    def aufwand(dialog):
        for haken in (w for w in nachfahren(dialog) if isinstance(w, mod.GlideCheckbutton)):
            haken.variable.set(True) if hasattr(haken, "variable") else haken.invoke()
        lauf.ruhe()
        ziel = eingaben(dialog)[-1]
        setze(ziel, "viel")
        return "Aufwand", ziel
    lauf.maske("Planung mehrerer Aufgaben", planung, aufwand)


def punktmaske(lauf):
    app, mod = lauf.app, lauf.mod
    aufgabe = lauf.aufgaben[0]

    def reiter(dialog, name):
        dialog._activate_item_form_tab(name)
        lauf.ruhe()

    def titel(dialog):
        ziel = eingaben(dialog)[0]
        setze(ziel, "")
        reiter(dialog, "planning")  # der Fehler führt in den Reiter seines Feldes zurück
        return "Titel", ziel

    def faellig(dialog):
        reiter(dialog, "content")
        setze(eingaben(dialog)[0], "Titel")
        reiter(dialog, "planning")
        ziel = kalenderfelder(lauf, dialog)[0].date_entry
        setze(ziel, "abc")
        reiter(dialog, "content")
        return "Fälligkeit", ziel

    def wiederholung(dialog):
        reiter(dialog, "planning")
        setze(kalenderfelder(lauf, dialog)[0].date_entry, "28.12.2026")
        reiter(dialog, "repeat")
        menue = next(w for w in nachfahren(dialog) if isinstance(w, mod.AppOptionMenu) and w.winfo_ismapped())
        namen = {key: name for name, key in mod.tr_table(app.REPEAT_CHOICES)}
        menue.variable.set(namen[app.REPEAT_WEEKDAYS])
        lauf.ruhe()
        haken = [w for w in nachfahren(dialog) if isinstance(w, mod.GlideCheckbutton) and w.winfo_ismapped()]
        erster = min(haken, key=lambda w: (w.winfo_rooty(), w.winfo_rootx()))
        reiter(dialog, "content")
        return "Wochentag", erster

    def abstand(dialog):
        reiter(dialog, "repeat")
        menue = next(w for w in nachfahren(dialog) if isinstance(w, mod.AppOptionMenu) and w.winfo_ismapped()
                     and w.variable.get() in dict(mod.tr_table(app.REPEAT_CHOICES)))
        namen = {key: name for name, key in mod.tr_table(app.REPEAT_CHOICES)}
        menue.variable.set(namen[app.REPEAT_EVERY_N_DAYS])
        lauf.ruhe()
        assert not lauf.errors_von(dialog).text, "Mit der Art der Wiederholung endet die alte Meldung"
        ziel = eingaben(dialog)[0]
        setze(ziel, "0")
        return "Abstand", ziel

    lauf.maske("Punkt bearbeiten", lambda: app.item_form_dialog(mode="edit", item=aufgabe), titel, faellig, wiederholung, abstand)


def schnellerfassung(lauf):
    """Eigenes Gerüst: Die eine Meldungszeile wandert unter das Feld."""
    app, mod = lauf.app, lauf.mod
    gesehen = []

    def modal(dialog, *_a, **_k):
        lauf.ruhe()
        titel, faellig = [w for w in eingaben(dialog)][:2]
        for name, feld, werte in (("Titel", titel, ("", "")), ("Fälligkeit", faellig, ("Test", "kein Datum ???"))):
            setze(titel, werte[0])
            setze(faellig, werte[1])
            lauf.ok(dialog)
            meldungen = [w for w in nachfahren(dialog) if w.winfo_class() == "Label" and w.winfo_ismapped() and w.cget("text")
                         and str(w.cget("fg")) == app.theme["delete"]]
            info = f"[{lauf.name}] Schnellerfassung, {name}"
            assert len(meldungen) == 1, f"{info}: {[w.cget('text') for w in meldungen]}"
            zeile = mod.glide_form.field_row(feld)
            abstand = meldungen[0].winfo_rooty() - zeile.winfo_rooty() - zeile.winfo_height()
            assert 0 <= abstand <= 6, f"{info}: {abstand} px zwischen Feld und Meldung"
            canvas = next(w for w in nachfahren(dialog) if w.winfo_class() == "Canvas" and str(w.cget("yscrollincrement")) == "16")
            oben, unten = canvas.winfo_rooty(), canvas.winfo_rooty() + canvas.winfo_height()
            assert feld.winfo_rooty() >= oben - 1 and meldungen[0].winfo_rooty() + meldungen[0].winfo_height() <= unten + 1, \
                f"{info}: Feld und Meldung sind nicht zusammen sichtbar"
            assert dialog.focus_lastfor() is feld, info
            gesehen.append(name)
        dialog.destroy()

    vorher, app.run_modal = app.run_modal, modal
    try:
        app.show_quick_capture()
    finally:
        app.run_modal = vorher
    lauf.ruhe()
    app._quick_capture_drafts.clear()
    assert gesehen == ["Titel", "Fälligkeit"] and not lauf.stoerungen, (gesehen, lauf.stoerungen)
    print(f"OK  [{lauf.name}] Schnellerfassung: {', '.join(gesehen)}", flush=True)


def inspektor(lauf):
    app, root = lauf.app, lauf.root
    erste, zweite = lauf.aufgaben[0]["id"], lauf.aufgaben[1]["id"]
    assert app.open_task_inspector(erste)
    lauf.ruhe(.2)
    felder, errors, canvas = app._detail_state["fields"], app._detail_state["errors"], app._detail_state["canvas"]
    datum = felder["due"].date_entry
    # Verlassen des Feldes: Die Meldung erscheint, der Fokus und das Element, in dem man steht, bleiben.
    setze(datum, "abc")
    ziel = felder["estimated_minutes"]
    ziel.focus_set()
    lauf.ruhe()
    y = ziel.winfo_rooty()
    assert app.commit_detail_pane() is False
    lauf.ruhe()
    lauf.pruefe("Inspektor, Feld verlassen", root, datum, errors, fokus=False)
    assert root.focus_lastfor() is ziel and abs(ziel.winfo_rooty() - y) <= 1, (root.focus_lastfor(), y, ziel.winfo_rooty())
    assert not app.detail_status.cget("text"), "Die Statuszeile am Ende wiederholt den Feldfehler nicht"
    # Speichern und Schließen führen von jeder Stelle zum Feld zurück.
    for name, schritt in (("Speichern", app.save_task_inspector), ("Schließen", app.close_task_inspector)):
        canvas.yview_moveto(1.0)
        lauf.ruhe()
        schritt()
        lauf.ruhe()
        lauf.pruefe(f"Inspektor, {name}", root, datum, errors)
    # Ein anderer Punkt: Glide bleibt beim alten, führt zum Feld und sagt, warum.
    grund = lauf.mod.glide_i18n.t("inspector.error.item_switch", "")
    assert grund
    # Im schmalen Fenster verdeckt der Inspektor die Liste; dort gibt es keinen anderen Punkt anzuklicken.
    daneben = app.tree.winfo_ismapped()
    for zeile in (zweite, f"{lauf.langtext['id']}{app.CONTINUATION_IID_MARKER}0") if daneben else ():
        canvas.yview_moveto(1.0)
        app.tree.selection_set(zeile)
        app.tree.focus(zeile)
        lauf.ruhe(.15)
        assert app._detail_state["item_id"] == erste and app.tree.selection() == (erste,), (zeile, app.tree.selection())
        lauf.pruefe("Inspektor, anderer Punkt", root, datum, errors)
        assert grund in errors.text, errors.text
    # Weitere Felder melden sich ebenfalls bei sich.
    setze(datum, "28.12.2026")
    for name in ("text", "estimated_minutes", "time_spent_minutes"):
        alt = felder[name].get()
        setze(felder[name], "" if name == "text" else "viel")
        app.save_task_inspector()
        lauf.ruhe()
        lauf.pruefe(f"Inspektor, {name}", root, felder[name], errors)
        setze(felder[name], alt)
    app.save_task_inspector()
    lauf.ruhe()
    assert not app._detail_commit_error and not errors.text and errors.label is None, "Nach der Korrektur ist die Meldung weg"
    # Mit gültiger Eingabe öffnet auch die zweite Zeile eines Langtexts dessen Details.
    if daneben:
        zeile = f"{lauf.langtext['id']}{app.CONTINUATION_IID_MARKER}0"
        app.tree.selection_set(zeile)
        app.tree.focus(zeile)
        lauf.ruhe(.15)
        assert app._detail_state["item_id"] == lauf.langtext["id"], "Zweite Zeile angeklickt: Details bleiben beim alten Punkt"
    app.close_task_inspector(discard=True)
    lauf.ruhe()
    assert not lauf.stoerungen, lauf.stoerungen
    print(f"OK  [{lauf.name}] Inspektor: Verlassen, Speichern, Schließen, {'anderer Punkt, ' if daneben else ''}vier Felder", flush=True)


def auswahl(lauf):
    """HQA-029: Alle Zeilen eines Langtexts tragen die Auswahlfarbe, gleich welche angeklickt ist."""
    app, tree = lauf.app, lauf.app.tree
    punkt = lauf.langtext["id"]
    zeilen = [punkt, *(f"{punkt}{app.CONTINUATION_IID_MARKER}{n}" for n in range(2))]
    assert all(tree.exists(zeile) for zeile in zeilen), zeilen

    def gefaerbt():
        return set(tree.selection()) | set(tree.tag_has("selected_line"))
    for zeile in zeilen:
        # Echter Klick auf jede Zeile, auch am Textanfang: Er wählt den Punkt und hakt ihn nicht ab.
        for x in (90, 260):
            tree.selection_set(lauf.aufgaben[0]["id"])
            lauf.ruhe()
            _x, y, _breite, hoehe = tree.bbox(zeile)
            for ereignis in ("<Motion>", "<ButtonPress-1>", "<ButtonRelease-1>"):
                tree.event_generate(ereignis, x=x, y=y + hoehe // 2)
            lauf.ruhe()
            assert gefaerbt() == set(zeilen) and tree.selection() == (punkt,), (zeile, x, tree.selection(), gefaerbt())
            assert app.get_selected_item_ids() == [punkt], app.get_selected_item_ids()
            assert zeile == punkt or not app.find_item(punkt)[0]["done"], "Eine Folgezeile hat keine Checkbox"
            app.find_item(punkt)[0]["done"] = False
        griff = [band for knopf, band in zip(app._row_action_buttons, app._row_action_bands) if knopf._row_owner == punkt]
        assert griff and all(str(band.cget("bg")) == app.theme["selection"] for band in griff), "Griffspalte folgt der Auswahl"
    farben = tree.tag_configure("selected_line")
    assert (str(farben["background"]), str(farben["foreground"])) == (app.theme["selection"], app.theme["selection_text"])
    app.refresh_tree(selected_id=punkt)
    lauf.ruhe()
    assert gefaerbt() == set(zeilen), "Neuaufbau der Liste behält die Färbung"
    tree.selection_set(lauf.aufgaben[0]["id"])
    lauf.ruhe()
    assert gefaerbt() == {lauf.aufgaben[0]["id"]}, gefaerbt()
    print(f"OK  [{lauf.name}] Auswahl eines Langtexts über alle Zeilen", flush=True)


def schreibschutz(lauf):
    """HQA-030: Gesperrte Felder behalten den Grund des Designs, nicht den der Plattform."""
    app, mod = lauf.app, lauf.mod
    app._data_read_only = True
    try:
        for design in ("dark", "light"):
            app.settings["design"] = design
            app.apply_theme()
            assert app.open_task_inspector(lauf.aufgaben[2]["id"])
            lauf.ruhe(.15)
            felder = [w for w in nachfahren(app.detail_pane) if isinstance(w, mod.tk.Entry)]
            gesperrt = [w for w in felder if str(w.cget("state")) == "disabled"]
            assert len(gesperrt) >= 4, felder
            for feld in gesperrt:
                grund = str(feld.cget("disabledbackground")) or str(feld.cget("bg"))
                assert grund == app.theme["input"] and str(feld.cget("disabledforeground")) == app.theme["muted"], (design, feld, grund)
            app.close_task_inspector(discard=True)
            lauf.ruhe()
    finally:
        app._data_read_only = False
    print(f"OK  [{lauf.name}] Gesperrte Felder in beiden Designs", flush=True)


def einzellauf(schirm, schrift, sprache):
    with tempfile.TemporaryDirectory(prefix="glide-ff-") as ordner:
        os.environ["GLIDE_DATA_DIR"] = str(Path(ordner) / "daten")
        lauf = Lauf(schirm, schrift, sprache, ordner)
        for pruefung in (auswahl, inspektor, schnellerfassung, dialoge, punktmaske, schreibschutz):
            pruefung(lauf)
        lauf.root.destroy()


def main():
    if len(sys.argv) == 4:
        einzellauf(*sys.argv[1:])
        return 0
    rot = [lauf for lauf in LAEUFE
           if subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), *lauf], timeout=300).returncode]
    print("test_feldfehler: " + (f"ROT {rot}" if rot else "OK"))
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
