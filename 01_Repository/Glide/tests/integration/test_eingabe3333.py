# SPDX-License-Identifier: MPL-2.0
"""3.33.3 (G01): deutsche Schnelleingabe mit Feldchips über echte Tasten-, Klick- und Dialogwege."""
import importlib.machinery
import importlib.util
import os
from datetime import date, timedelta
from pathlib import Path
import tempfile

repo = Path(__file__).resolve().parents[2]


def descendants(widget):
    result, stack = [], [widget]
    while stack:
        current = stack.pop()
        result.append(current)
        stack.extend(current.winfo_children())
    return result


with tempfile.TemporaryDirectory(prefix='glide-eingabe-') as directory:
    os.environ['GLIDE_DATA_DIR'] = directory
    os.environ['GLIDE_TEST_MODE'] = '1'
    loader = importlib.machinery.SourceFileLoader('glide_eingabe3333', str(repo / 'src/glide/app.pyw'))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(mod)
    errors = []
    root = mod.tk.Tk()
    root.geometry('1280x900+20+20')
    root.report_callback_exception = lambda *exc: errors.append(str(exc[1]))
    app = mod.ListApp(root)
    heute = date.today()

    def idle():
        for _ in range(3):
            root.update_idletasks()
            root.update()

    def chips(frame):
        """Chiptexte: Beschriftungen mit einem × daneben; Hinweise zählen nicht."""
        return [w for w in descendants(frame) if isinstance(w, mod.tk.Label) and w.cget('text') != app.ICONS['remove']
                and any(isinstance(n, mod.tk.Label) and n.cget('text') == app.ICONS['remove']
                        for n in w.master.winfo_children())]

    def chip_texts(frame):
        return sorted(w.cget('text') for w in chips(frame))

    def remove_button(frame, prefix):
        label = next(w for w in chips(frame) if w.cget('text').startswith(prefix))
        return next(w for w in label.master.winfo_children() if w.cget('text') == app.ICONS['remove'])

    def entry_focus():
        """Vorbedingung der Tastenwege: Die Eingabezeile hat den nativen Fokus.

        `event_generate('<KeyRelease>')` erreicht nur das Fokusfenster. Hält ein
        anderer GUI-Prozess den Fokus (parallel laufende Suiten), bleibt es
        stumm und der Test scheiterte erst später mit einem Folgefehler. Der
        Fokus wird daher begrenzt erneut angefordert und sonst eindeutig gemeldet.
        """
        for _ in range(40):
            app.entry.focus_force()
            idle()
            if root.focus_get() is app.entry:
                return
        raise AssertionError('Eingabezeile erhielt keinen nativen Fokus: anderer GUI-Prozess aktiv? Suiten nacheinander starten.')

    def type_into_entry(text):
        app.clear_entry_text()
        entry_focus()
        app.entry.insert(0, text)
        app.entry.icursor('end')
        app.entry.event_generate('<KeyRelease>', keysym='space')
        idle()

    try:
        idle()
        app.labels.append({'id': 'buero', 'name': 'Büro', 'color': 'clear'})
        liste = app.new_list_object('Eingang Test', [])
        app.lists.append(liste)
        app.save_items()
        app.set_active_list(liste['id'])
        idle()
        assert app.view_mode == 'list'

        # --- Abnahme aus dem Plan: drei Chips, einzeln rücknehmbar --------------
        type_into_entry('Angebot schicken morgen bis Freitag /wichtig')
        hint = app._capture_hint
        assert hint.winfo_ismapped()
        texts = chip_texts(hint)
        assert len(texts) == 3 and any(t.startswith('Bearbeitungstag') for t in texts), texts
        assert any(t.startswith('Fällig') for t in texts) and 'Wichtigkeit hoch' in texts, texts
        assert all(w.winfo_ismapped() and w.master.winfo_rootx() + w.master.winfo_width()
                   <= hint.winfo_rootx() + hint.winfo_width() for w in chips(hint)), 'Erkennungschips abgeschnitten'
        for width, height in ((1280, 900), (860, 700)):
            root.geometry(f'{width}x{height}+20+20')
            idle()
            app.update_slash_hint()
            idle()
            hint = app._capture_hint
            assert all(w.winfo_ismapped() and w.master.winfo_rootx() + w.master.winfo_width()
                       <= hint.winfo_rootx() + hint.winfo_width() for w in chips(hint)), 'Erkennungschips abgeschnitten'
            assert all(w.master.winfo_rooty() + w.master.winfo_height()
                       <= hint.winfo_rooty() + hint.winfo_height() for w in chips(hint)), 'Erkennungschips unten abgeschnitten'
        root.geometry('1280x900+20+20')
        idle()
        app.update_slash_hint()
        idle()
        remove_button(hint, 'Fällig').event_generate('<Button-1>', time=1000)
        idle()
        assert app.entry.get() == 'Angebot schicken morgen bis Freitag /wichtig', 'Text bleibt unverändert'
        assert not any(t.startswith('Fällig') for t in chip_texts(app._capture_hint)), chip_texts(app._capture_hint)
        entry_focus()
        app.entry.event_generate('<Return>')
        idle()
        item = liste['items'][-1]
        morgen = (heute + timedelta(days=1)).isoformat()
        assert item['text'] == 'Angebot schicken bis Freitag', item['text']
        assert item['planned_date'] == morgen and item['importance'] == 3 and not item['due'], item
        assert app.entry.get() in ('', app.entry_placeholder_text) and app.capture_ignored() == set()
        app.undo_last_change()
        idle()
        liste = next(entry for entry in app.lists if entry['id'] == liste['id'])
        assert not liste['items'], 'Rückgängig entfernt die neue Aufgabe'

        # --- Uhrzeit, Aufwand, Label; Anführungszeichen bleiben wörtlich -------
        type_into_entry('Exposé morgen 14:30, 45 Minuten #büro')
        app.add_item()
        idle()
        item = liste['items'][-1]
        assert (item['text'], item['planned_date'], item['planned_time'], item['estimated_minutes'], item['labels']) == \
            ('Exposé', morgen, '14:30', 45, ['buero']), item
        type_into_entry('Termin "morgen" absagen')
        assert not chips(app._capture_hint) if app._capture_hint.winfo_ismapped() else True
        app.add_item()
        idle()
        assert liste['items'][-1]['text'] == 'Termin "morgen" absagen' and not liste['items'][-1]['planned_date']
        # Nach dem Leeren gilt eine zurückgenommene Erkennung nicht mehr.
        type_into_entry('Steuer bis Freitag')
        assert any(t.startswith('Fällig') for t in chip_texts(app._capture_hint))
        app.entry.event_generate('<Escape>')
        idle()
        assert not app._capture_hint.winfo_ismapped()
        app.clear_entry_text()

        # --- 3.33.4: Wiederholung setzt die Fälligkeit (Entscheidung 02.10.2026) ---
        type_into_entry('Sport jeden Montag 18 Uhr')
        texts = chip_texts(app._capture_hint)
        assert len(texts) == 1 and texts[0].startswith('Wiederholung jeden Montag · fällig ab'), texts
        entry_focus()
        app.entry.event_generate('<Return>')
        idle()
        sport = liste['items'][-1]
        montag = heute + timedelta(days=(0 - heute.weekday()) % 7)
        assert sport['text'] == 'Sport' and sport['due'] == montag.isoformat() and sport['due_time'] == '18:00', sport
        assert sport['repeat'] and sport['repeat']['art'] == app.REPEAT_WEEKLY, sport['repeat']
        assert app.home_calendar_days().get(montag.isoformat(), 0) >= 1, 'steht im Kalender'
        assert app.toggle_item_done_anywhere(sport['id'])
        idle()
        offen = [p for p in liste['items'] if p['text'] == 'Sport' and not p.get('done')]
        assert offen and offen[0]['due'] == (montag + timedelta(days=7)).isoformat(), offen
        type_into_entry('Sport jeden Montag')
        remove_button(app._capture_hint, 'Wiederholung').event_generate('<Button-1>', time=2000)
        idle()
        app.add_item()
        idle()
        assert liste['items'][-1]['text'] == 'Sport jeden Montag' and not liste['items'][-1]['repeat']

        # --- Schnellerfassung: dieselben Chips; Feld „Fällig“ hat Vorrang -------
        original_modal = app.run_modal

        def capture_fields(dialog):
            idle()
            widgets = descendants(dialog)
            title, due = sorted((w for w in widgets if isinstance(w, mod.tk.Entry)),
                                key=lambda w: w.winfo_rooty())[:2]
            target = next(w for w in widgets if isinstance(w, mod.AppOptionMenu))
            return title, due, target

        def capture_modal(dialog, parent=None):
            title_entry, due_entry, target = capture_fields(dialog)
            assert target.variable.get() == app.list_path_title(liste)
            title_entry.insert(0, 'Bericht morgen 14:30, 45 Minuten bis Montag')
            idle()
            remove = remove_button(dialog, 'Aufwand')
            assert int(remove.cget('takefocus')) == 1 and remove.bind('<space>')
            remove.event_generate('<Button-1>')
            idle()
            assert not any(t.startswith('Aufwand') for t in chip_texts(dialog))
            due_entry.insert(0, 'übermorgen')
            idle()
            assert any('Vorrang' in t for t in chip_texts(dialog)), chip_texts(dialog)
            cancel = next(w for w in descendants(dialog) if isinstance(w, mod.RoundedButton) and w.text == 'Abbrechen')
            cancel.command()

        def resume_capture(dialog, parent=None):
            title_entry, due_entry, target = capture_fields(dialog)
            assert target.variable.get() == app.list_path_title(liste)
            assert title_entry.get() == 'Bericht morgen 14:30, 45 Minuten bis Montag'
            assert due_entry.get() == 'übermorgen'
            assert not any(t.startswith('Aufwand') for t in chip_texts(dialog))
            button = next(w for w in descendants(dialog) if isinstance(w, mod.RoundedButton) and w.text == 'Erfassen')
            button.command()

        app.run_modal = capture_modal
        app.show_quick_capture()
        app.run_modal = resume_capture
        app.show_quick_capture()
        app.run_modal = original_modal
        idle()
        item = liste['items'][-1]
        assert item['text'] == 'Bericht 45 Minuten', item['text']
        assert item['planned_date'] == morgen and item['planned_time'] == '14:30', item
        assert item['due'] == (heute + timedelta(days=2)).isoformat() and not item['estimated_minutes'], item
        item_id = item['id']
        app.undo_last_change()
        idle()
        assert app.find_item_in_lists(item_id) is None
        app.redo_last_change()
        idle()
        assert app.find_item_in_lists(item_id)[0]['due'] == item['due']

        def capture_inbox(dialog, parent=None):
            title_entry, _due_entry, target = capture_fields(dialog)
            assert not title_entry.get()
            assert target.variable.get() == app.list_path_title(app.ensure_inbox_list())
            dialog.destroy()

        app.set_home_view()
        app.run_modal = capture_inbox
        app.show_quick_capture()
        app.run_modal = original_modal

        # --- Kleinster unterstützter Bereich (minsize 500 × 400): nichts geht verloren
        def capture_small(dialog, parent=None):
            dialog.geometry('500x400+60+60')
            for _ in range(8):
                idle()
            canvas = next(w for w in descendants(dialog) if w.winfo_class() == 'Canvas' and str(w.cget('yscrollincrement')) == '16')
            title_entry, due_entry, target = capture_fields(dialog)

            def im_sicht(widget):
                oben, unten = canvas.winfo_rooty(), canvas.winfo_rooty() + canvas.winfo_height()
                return widget.winfo_rooty() >= oben - 1 and widget.winfo_rooty() + widget.winfo_height() <= unten + 1
            assert canvas.yview() != (0.0, 1.0), 'Bildlauf nötig, weil der Inhalt höher als das Fenster ist'
            buttons = [w for w in descendants(dialog) if isinstance(w, mod.RoundedButton) and w.text in ('Erfassen', 'Abbrechen')]
            assert len(buttons) == 2 and all(b.winfo_ismapped() and b.winfo_rooty() + b.winfo_height() <= dialog.winfo_rooty() + dialog.winfo_height()
                                             for b in buttons), 'Aktionsleiste bleibt sichtbar'
            option = next(w for w in descendants(dialog) if w.winfo_class() == 'Canvas' and w.winfo_ismapped()
                          and any('Danach eine weitere' in str(c.cget('text')) for c in [w] if 'text' in c.keys()))
            canvas.yview_moveto(1.0)
            for _ in range(8):
                idle()
            assert im_sicht(option), 'Option „Danach eine weitere Aufgabe erfassen“ ist per Bildlauf erreichbar'
            # Fehlermeldung wird ins Sichtfeld gescrollt, auch wenn der Bildlauf oben steht.
            canvas.yview_moveto(0.0)
            idle()
            due_entry.delete(0, 'end')
            due_entry.insert(0, 'kein Datum ???')
            title_entry.insert(0, 'Test Kleinfenster')
            idle()
            erfassen = next(b for b in buttons if b.text == 'Erfassen')
            erfassen.command()
            for _ in range(8):
                idle()
            meldung = next(w for w in descendants(dialog) if w.winfo_class() == 'Label' and 'Datum' in str(w.cget('text')) and 'erkannt' in str(w.cget('text'))
                           and w.cget('fg') != app.theme['muted'])
            assert im_sicht(meldung), 'Fehlermeldung ist sichtbar'
            dialog.destroy()

        n_vorher = sum(len(entry['items']) for entry in app.lists)
        app.set_home_view()
        app.run_modal = capture_small
        app.show_quick_capture()
        app.run_modal = original_modal
        assert sum(len(entry['items']) for entry in app.lists) == n_vorher, 'ungültige Fälligkeit speichert nichts'

        # --- Hilfe nennt die neue Bedeutung ------------------------------------
        hilfe = repr(app.MANUAL_SECTIONS)
        assert 'setzen den Bearbeitungstag' in hilfe and '/bis Freitag' in hilfe
        assert 'setzen die Fälligkeit; /wichtig' not in hilfe, 'alte Bedeutung von /morgen'

        assert not errors, errors
        print('test_eingabe3333: OK; Chips, Wiederholung mit Fälligkeit und Folgetermin, Zurücknehmen per Klick, Return, Rückgängig, Uhrzeit/Aufwand/Label, '
              'Anführungszeichen, Escape, Schnellerfassung mit Vorrang des Fälligkeitsfelds')
    finally:
        root.destroy()
