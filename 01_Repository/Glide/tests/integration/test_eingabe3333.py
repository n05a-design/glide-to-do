# SPDX-License-Identifier: MPL-2.0
"""3.33.3 (G01): deutsche Schnelleingabe mit Feldchips über echte Tasten-, Klick- und Dialogwege."""
import importlib.machinery
import importlib.util
import os
import sys
import time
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
        # Die Meldung wird als zuletzt angelegtes Element des Inhalts gefunden, nicht über Text oder
        # Farbe: Auch die Vorschau kann einen Fehlertext zeigen. Ihr Platz ist unter dem Feld (HQA-028).
        def small_dialog(dialog, szenario, sprache, schrift, groesse):
            dialog.geometry('%dx%d+60+60' % groesse)
            for _ in range(8):
                idle()
            canvas = next(w for w in descendants(dialog) if w.winfo_class() == 'Canvas' and str(w.cget('yscrollincrement')) == '16')
            body = canvas.nametowidget(canvas.itemcget(canvas.find_all()[0], 'window'))
            meldung = body.winfo_children()[-1]
            assert meldung.winfo_class() == 'Label', 'Die Meldungszeile ist das zuletzt angelegte Element des Inhalts'
            title_entry, due_entry, target = capture_fields(dialog)
            def fehlerlabels():
                return [w for w in descendants(body) if w.winfo_class() == 'Label' and w.cget('text') and w.cget('fg') == app.theme['delete']]
            aktionen = dialog.pack_slaves()[0]
            knoepfe = sorted((w for w in aktionen.winfo_children() if isinstance(w, mod.RoundedButton)), key=lambda w: w.winfo_rootx())

            def diagnose(grund):
                """Geometrie im Fehlerfall (nur Zahlen und Widgetnamen, keine Nutzerdaten)."""
                return grund + ' | ' + repr({
                    'system': sys.platform, 'tk': root.tk.call('info', 'patchlevel'), 'szenario': szenario, 'sprache': sprache, 'schrift': schrift,
                    'dialog': (dialog.winfo_width(), dialog.winfo_height()), 'canvas': (canvas.winfo_width(), canvas.winfo_height()),
                    'scrollregion': canvas.cget('scrollregion'), 'yview': canvas.yview(), 'canvasy0': canvas.canvasy(0),
                    'body': (body.winfo_width(), body.winfo_height(), body.winfo_reqheight()),
                    'meldung': (str(meldung), meldung.winfo_rooty() - canvas.winfo_rooty(), meldung.winfo_height(), meldung.winfo_reqheight(), str(meldung.cget('text'))[:12]),
                    'fehlerlabels': [(str(w), w.winfo_rooty() - canvas.winfo_rooty(), w.winfo_height()) for w in fehlerlabels()],
                    'fokus': str(dialog.focus_get()), 'knoepfe': [(k.winfo_rootx() - dialog.winfo_rootx(), k.winfo_rooty() - dialog.winfo_rooty(), k.winfo_width(), k.winfo_height()) for k in knoepfe]})

            def im_sicht(widget):
                oben, unten = canvas.winfo_rooty(), canvas.winfo_rooty() + canvas.winfo_height()
                return widget.winfo_rooty() >= oben - 1 and widget.winfo_rooty() + widget.winfo_height() <= unten + 1
            assert canvas.yview() != (0.0, 1.0), diagnose('Bildlauf nötig, weil der Inhalt höher als das Fenster ist')
            assert len(knoepfe) == 3 and all(k.winfo_ismapped() and k.winfo_rooty() + k.winfo_height() <= dialog.winfo_rooty() + dialog.winfo_height()
                                             and k.winfo_rootx() >= dialog.winfo_rootx() and k.winfo_rootx() + k.winfo_width() <= dialog.winfo_rootx() + dialog.winfo_width()
                                             for k in knoepfe), diagnose('Alle drei Aktionen („Erfassen & öffnen“ eingeschlossen) bleiben sichtbar')
            option = next(w for w in descendants(body) if isinstance(w, mod.GlideCheckbutton))
            canvas.yview_moveto(1.0)
            for _ in range(8):
                idle()
            assert im_sicht(option), diagnose('Option „Danach eine weitere Aufgabe erfassen“ ist per Bildlauf erreichbar')
            canvas.yview_moveto(0.0)
            idle()
            if szenario == 'fälligkeit':
                due_entry.delete(0, 'end')
                due_entry.insert(0, 'kein Datum ???')
                title_entry.insert(0, 'Test Kleinfenster')
            elif szenario == 'titel':
                title_entry.delete(0, 'end')
            idle()
            for _ in range(40):
                # Vorbedingung wie bei `entry_focus`: Das Fenster hat den nativen Fokus (sonst liefert focus_get() None).
                dialog.focus_force()
                idle()
                if dialog.focus_get() is not None:
                    break
            else:
                raise AssertionError('Schnellerfassung erhielt keinen nativen Fokus: anderer GUI-Prozess aktiv? Suiten nacheinander starten.')
            knoepfe[-1].command()
            for _ in range(8):
                idle()
            feld = {'fälligkeit': due_entry, 'titel': title_entry, 'ziel': target, 'langtext': due_entry, 'speichern': None}[szenario]
            assert meldung.cget('text') and meldung.cget('fg') == app.theme['delete'], diagnose('Die Meldungszeile zeigt den Fehler')
            # HQA-028: Der Fehler steht genau einmal da, die Vorschau wiederholt ihn nicht.
            assert fehlerlabels() == [meldung], diagnose('Genau eine Fehleranzeige')
            if feld is None:
                assert meldung is max(body.pack_slaves(), key=lambda w: w.winfo_rooty()), diagnose('Meldung ohne Feldbezug steht am Ende')
            else:
                zeile = mod.glide_form.field_row(feld)
                assert 0 <= meldung.winfo_rooty() - zeile.winfo_rooty() - zeile.winfo_height() <= 6, diagnose('Die Meldung steht direkt unter ihrem Feld')
                assert im_sicht(zeile), diagnose('Feld und Meldung sind zusammen sichtbar')
            assert body.winfo_height() == body.winfo_reqheight() and float(canvas.cget('scrollregion').split()[3]) == body.winfo_height(), \
                diagnose('Inhaltshöhe und Scrollbereich folgen der Anordnung')
            assert meldung.winfo_height() >= meldung.winfo_reqheight(), diagnose('Die Meldungszeile wird nicht zusammengedrückt')
            assert im_sicht(meldung), diagnose('Fehlermeldung ist sichtbar')
            if feld is not None:
                assert dialog.focus_get() is feld or str(dialog.focus_get()).startswith(str(feld)), diagnose('Der Tastaturfokus bleibt auf dem fehlerhaften Feld')
            dialog.destroy()

        original_capture_item = app.capture_item

        def fehler(text, feld=None, ergebnis=None):
            def capture_item(*args, **kwargs):
                if ergebnis is not None:
                    return ergebnis
                exc = ValueError(text)
                exc.field = feld
                raise exc
            return capture_item

        n_vorher = sum(len(entry['items']) for entry in app.lists)
        original_size = app.settings.get('ui_font_size')
        try:
            for szenario, patch in (('fälligkeit', None), ('titel', None),
                                    ('ziel', fehler('Ziel fehlt.', 'target')),
                                    ('langtext', fehler('Das Datum wurde nicht erkannt, bitte prüfen. ' * 4, 'due')),
                                    ('speichern', lambda *args, **kwargs: None)):
                for sprache in ('de', 'en'):
                    for schrift in ('mittel', 'gross'):
                        for groesse in ((500, 400), (500, 437), (560, 460)):
                            app.capture_item = patch if patch else original_capture_item
                            mod.glide_i18n.set_language(sprache)
                            app.settings['ui_font_size'] = schrift
                            app.apply_ui_font()
                            app.set_home_view()
                            app.run_modal = lambda dialog, parent=None, a=(szenario, sprache, schrift, groesse): small_dialog(dialog, *a)
                            app.show_quick_capture()
                            app.run_modal = original_modal
        finally:
            app.capture_item = original_capture_item
            mod.glide_i18n.set_language('de')
            app.settings['ui_font_size'] = original_size
            app.apply_ui_font()
            idle()
        assert sum(len(entry['items']) for entry in app.lists) == n_vorher, 'ungültige Eingaben speichern nichts'

        # --- R02: Bearbeitung nach einem Fehler und sichtbare Speicherbestätigung -----------------
        def gefunden(dialog):
            canvas = next(w for w in descendants(dialog) if w.winfo_class() == 'Canvas' and str(w.cget('yscrollincrement')) == '16')
            body = canvas.nametowidget(canvas.itemcget(canvas.find_all()[0], 'window'))
            aktionen = dialog.pack_slaves()[0]
            knoepfe = sorted((w for w in aktionen.winfo_children() if isinstance(w, mod.RoundedButton)), key=lambda w: w.winfo_rootx())
            return canvas, body, aktionen, knoepfe

        def sicht(canvas, widget):
            oben, unten = canvas.winfo_rooty(), canvas.winfo_rooty() + canvas.winfo_height()
            return widget.winfo_rooty() >= oben - 1 and widget.winfo_rooty() + widget.winfo_height() <= unten + 1

        def fokus_auf(dialog, widget):
            for _ in range(40):
                dialog.focus_force()
                widget.focus_force()
                idle()
                if dialog.focus_get() is widget:
                    return
            raise AssertionError('Kein nativer Fokus für den Tastenweg: anderer GUI-Prozess aktiv? Suiten nacheinander starten.')

        def taste(dialog, widget, sequenz):
            fokus_auf(dialog, widget)
            widget.event_generate(sequenz)
            for _ in range(8):
                idle()

        verdeckt = {}  # (Schrift, Größe) -> ließ sich das Feld vor dem Tastendruck aus dem Bild scrollen?

        def bearbeitung_nach_fehler(dialog, sprache, schrift, groesse):
            dialog.geometry('%dx%d+60+60' % groesse)
            for _ in range(8):
                idle()
            canvas, body, aktionen, knoepfe = gefunden(dialog)
            meldung = body.winfo_children()[-1]
            title_entry, due_entry, _target = capture_fields(dialog)
            info = repr((sys.platform, sprache, schrift, groesse, canvas.canvasy(0)))
            title_entry.insert(0, 'Test R02')
            due_entry.insert(0, 'kein Datum ???')

            def fehler_erzeugen():
                canvas.yview_moveto(0.0)
                idle()
                fokus_auf(dialog, due_entry)
                knoepfe[-1].command()
                for _ in range(8):
                    idle()
                assert meldung.cget('text') and sicht(canvas, meldung), 'Fehlermeldung ist sichtbar ' + info
                assert dialog.focus_get() is due_entry, 'Fokus bleibt auf dem Feld ' + info
                assert sicht(canvas, due_entry), 'Feld und Meldung sind zusammen sichtbar (HQA-028) ' + info
            for name, sequenz in (('Zeichen', '<KeyPress-x>'), ('Rücktaste', '<KeyPress-BackSpace>'), ('Entf', '<KeyPress-Delete>'),
                                  ('Pfeil links', '<KeyPress-Left>'), ('Pfeil rechts', '<KeyPress-Right>')):
                fehler_erzeugen()
                # Von Hand weggescrollt: Die nächste Eingabe holt das Feld zurück.
                canvas.yview_moveto(0.0)
                idle()
                if sicht(canvas, due_entry):
                    canvas.yview_moveto(1.0)
                    idle()
                verdeckt[schrift, groesse] = not sicht(canvas, due_entry)
                taste(dialog, due_entry, sequenz)
                assert sicht(canvas, due_entry), 'Fokussiertes Feld wird bei weiterer Bearbeitung (%s) sichtbar %s' % (name, info)
                assert dialog.focus_get() is due_entry, 'Fokus verbleibt auf dem richtigen Feld (%s) %s' % (name, info)
                assert all(k.winfo_ismapped() and k.winfo_rooty() + k.winfo_height() <= dialog.winfo_rooty() + dialog.winfo_height() for k in knoepfe), \
                    'Aktionen bleiben erreichbar (%s) %s' % (name, info)
            # Modifikatortasten und Klicks auf nicht bearbeitende Elemente springen nicht.
            fehler_erzeugen()
            vorher = canvas.canvasy(0)
            # Ereignisdiagnose: was Tk tatsächlich zustellt, nicht nur was angefordert wurde. Eine nicht zugestellte
            # Taste zählt nicht als bestandener Nachweis; eine zugestellte, aber unbekannt benannte Taste ist ein Fehler.
            empfangen = []

            def aufzeichnen(art):
                def _(ereignis):
                    empfangen.append((art, str(ereignis.type), str(getattr(ereignis, 'keysym', '')),
                                      getattr(ereignis, 'keysym_num', None), getattr(ereignis, 'keycode', None),
                                      repr(getattr(ereignis, 'char', '')), getattr(ereignis, 'state', None), str(ereignis.widget)))
                return _

            def aufzeichnung_an():
                # Nur die eigenen Rückrufe: bind_all(..., add='+') liefert deren Funktionskennung zurück.
                return [(seq, dialog.bind_all(seq, aufzeichnen(name), add='+')) for seq, name in
                        (('<KeyPress>', 'Key'), ('<FocusIn>', 'FocusIn'), ('<FocusOut>', 'FocusOut'))]

            def aufzeichnung_aus(marken):
                # Gezielte Entfernung: unbind_all(seq) würde auch zuvor vorhandene Bindungen der Anwendung löschen.
                for seq, funcid in marken:
                    skript = dialog.tk.call('bind', 'all', seq)
                    rest = '\n'.join(zeile for zeile in str(skript).split('\n') if funcid not in zeile)
                    dialog.tk.call('bind', 'all', seq, rest)

            def modifikator_senden(modifikator):
                fokus_auf(dialog, due_entry)
                del empfangen[:]
                vor = (canvas.canvasy(0), len(dialog.tk.call('after', 'info')))
                due_entry.event_generate('<KeyPress-%s>' % modifikator)
                for _ in range(8):
                    idle()
                tasten = [e for e in empfangen if e[0] == 'Key']
                if sys.platform == 'win32' or not tasten:
                    print('[Diagnose] %s: angefordert=<KeyPress-%s> fokus=%s Bildlauf %r->%r after-Rückrufe %d->%d Ereignisse=%r' % (
                        info, modifikator, dialog.focus_get(), vor[0], canvas.canvasy(0), vor[1],
                        len(dialog.tk.call('after', 'info')), empfangen))
                return tasten

            # Windows kennt weder eine Meta-Taste noch stellt es ein synthetisches Alt_L zu (Messung im Lauf zu 84f017ef:
            # Alt_L ohne Ereignis, Meta_L als keysym '??' mit keysym_num 0 und keycode 0). Der Regressionstest wertet nur
            # die je Plattform unterstützten Modifikatoren; die übrigen werden getrennt und erst nach allen
            # Prüfungen des Fehlerzustands diagnostiziert, weil ein unidentifizierbares Ereignis die Ansicht verschieben kann.
            unterstuetzt = ('Shift_L', 'Control_L') if sys.platform == 'win32' else ('Shift_L', 'Control_L', 'Alt_L', 'Meta_L')
            nicht_unterstuetzt = tuple(m for m in ('Shift_L', 'Control_L', 'Alt_L', 'Meta_L') if m not in unterstuetzt)
            def bindungszeilen(seq):
                return [z for z in str(dialog.tk.call('bind', 'all', seq)).split('\n') if z.strip()]
            vorhandene_bindung = bindungszeilen('<KeyPress>')
            marken = aufzeichnung_an()
            zugestellt = []
            for modifikator in unterstuetzt:
                tasten = modifikator_senden(modifikator)
                assert canvas.canvasy(0) == vorher, 'Reine Modifikatortaste %s löst keinen Bildlauf aus %s; empfangen=%r' % (modifikator, info, empfangen)
                assert tasten, 'Unterstützte Modifikatortaste %s wurde nicht zugestellt (kein nativer Nachweis) %s' % (modifikator, info)
                assert tasten[0][2] == modifikator, 'Zugestellte Taste %s kam als %r an %s' % (modifikator, tasten[0], info)
                zugestellt.append((modifikator, tasten[0][2]))
            aufzeichnung_aus(marken)
            assert bindungszeilen('<KeyPress>') == vorhandene_bindung, 'Vorhandene globale Bindungen bleiben erhalten ' + info
            assert [z[0] for z in zugestellt] == list(unterstuetzt), \
                'Nicht alle unterstützten Modifikatortasten zugestellt: zugestellt=%r %s' % (zugestellt, info)
            print('Modifikatortasten zugestellt: %r; getrennt diagnostiziert (nicht gewertet): %r' % (zugestellt, nicht_unterstuetzt))
            # Ein erneutes Fokusereignis (Windows meldet es auch bei focus_force auf das fokussierte Feld)
            # darf eine bereits angezeigte Fehleransicht nicht um einen Rasterschritt verschieben.
            # Der definierte Fehlerzustand wird neu hergestellt (Vorbedingungen: Meldung sichtbar, Fokus im Feld);
            # erst danach wird die gültige Ausgangsposition erfasst.
            fehler_erzeugen()
            vorher = canvas.canvasy(0)
            due_entry.event_generate('<FocusIn>')
            dialog.event_generate('<FocusIn>')
            for _ in range(8):
                idle()
            assert canvas.canvasy(0) == vorher, 'Fokusereignis verschiebt die Fehleransicht nicht ' + info
            meldung.event_generate('<ButtonPress-1>', x=2, y=2)
            for _ in range(8):
                idle()
            assert canvas.canvasy(0) == vorher and dialog.focus_get() is due_entry, 'Klick auf eine Meldung springt nicht ' + info
            # Diagnose der nicht unterstützten synthetischen Tasten, getrennt von allen Wertungen; danach wird der
            # definierte Fehlerzustand wieder hergestellt.
            if nicht_unterstuetzt:
                marken = aufzeichnung_an()
                for modifikator in nicht_unterstuetzt:
                    modifikator_senden(modifikator)
                aufzeichnung_aus(marken)
                fehler_erzeugen()
            # Erneutes Absenden einer weiterhin ungültigen Eingabe: Meldung wieder vorrangig.
            taste(dialog, due_entry, '<KeyPress-x>')
            knoepfe[-1].command()
            for _ in range(8):
                idle()
            assert sicht(canvas, meldung) and dialog.focus_get() is due_entry, 'Erneutes Absenden: Meldung vollständig sichtbar, Fokus unverändert ' + info
            # Tab und Umschalt-Tab bleiben normale Fokusnavigation; das Fokusziel ist sichtbar.
            for sequenz in ('<KeyPress-Tab>', '<Shift-KeyPress-Tab>'):
                taste(dialog, due_entry, sequenz)
                ziel = dialog.focus_get()
                assert ziel is not None and ziel is not due_entry, 'Fokus wandert (%s) %s' % (sequenz, info)
                if str(ziel).startswith(str(body)):
                    assert sicht(canvas, ziel), 'Fokusziel nach %s ist sichtbar %s' % (sequenz, info)
            dialog.destroy()

        def speicherbestaetigung(dialog, sprache, schrift, groesse, langer_name):
            natuerlich = groesse is None
            if not natuerlich:
                dialog.geometry('%dx%d+60+60' % groesse)
            for _ in range(8):
                idle()
            canvas, body, aktionen, knoepfe = gefunden(dialog)
            meldung = body.winfo_children()[-1]
            title_entry, due_entry, _target = capture_fields(dialog)
            option = next(w for w in descendants(body) if isinstance(w, mod.GlideCheckbutton))
            option.invoke()
            idle()
            info = repr((sys.platform, sprache, schrift, groesse, langer_name, app.design_name()))
            vorher = (dialog.winfo_width(), dialog.winfo_height())
            def status_labels():
                kandidaten = [w for w in aktionen.winfo_children() if w.winfo_class() == 'Label'] + \
                             [w for w in dialog.winfo_children() if w.winfo_class() == 'Label']
                return [w for w in kandidaten if w.winfo_ismapped() and w.cget('text')]
            assert not status_labels(), 'Ohne Speicherung keine Bestätigung ' + info
            for runde in range(2):
                title_entry.delete(0, 'end')
                title_entry.insert(0, 'Test R02 %d' % runde)
                fokus_auf(dialog, title_entry)
                knoepfe[-1].command()
                for _ in range(8):
                    idle()
                sichtbar = status_labels()
                assert len(sichtbar) == 1, 'Genau eine Speicherbestätigung ' + info
                status = sichtbar[0]
                text = status.cget('text')
                assert 'gespeichert' in text.lower() or 'saved' in text.lower(), 'Bestätigung nennt die Speicherung als Text ' + info
                assert status.winfo_width() >= status.winfo_reqwidth() and status.winfo_height() >= status.winfo_reqheight(), 'Bestätigung ist nicht beschnitten ' + info
                assert status.winfo_rootx() >= dialog.winfo_rootx() and status.winfo_rootx() + status.winfo_width() <= dialog.winfo_rootx() + dialog.winfo_width(), 'Bestätigung liegt im Dialog ' + info
                assert status.winfo_rooty() + status.winfo_height() <= dialog.winfo_rooty() + dialog.winfo_height(), 'Bestätigung liegt im Dialog ' + info
                if status.master is aktionen:
                    assert all(status.winfo_rootx() + status.winfo_width() <= k.winfo_rootx() for k in knoepfe), 'Bestätigung verdrängt keine Schaltfläche ' + info
                assert not meldung.cget('text'), 'Keine doppelte Meldung in der Meldungszeile ' + info
                assert status.cget('fg') == app.theme['confirm'] and status.cget('bg') == app.theme['bg'], 'Gestaltungsrollen ' + info
                assert dialog.focus_get() is title_entry and not title_entry.get(), 'Fokus bleibt im geleerten Titelfeld ' + info
                assert len(knoepfe) == 3 and all(k.winfo_ismapped() and k.winfo_rooty() + k.winfo_height() <= dialog.winfo_rooty() + dialog.winfo_height()
                                                  and k.winfo_rootx() + k.winfo_width() <= dialog.winfo_rootx() + dialog.winfo_width() for k in knoepfe), 'Alle Aktionen bleiben erreichbar ' + info
                if natuerlich:
                    assert (dialog.winfo_width(), dialog.winfo_height()) == vorher, 'Natürliche Dialoggröße unverändert %s %s' % ((dialog.winfo_width(), dialog.winfo_height()), info)
                    assert status.master is aktionen and (langer_name or 'Eingang' in text or 'Inbox' in text or 'saved' in text.lower()), 'Natürliche Größe: Bestätigung in der Aktionsleiste ' + info
                if groesse == (500, 400):
                    assert status.master is not aktionen, 'Bei sehr geringer Breite: Zeile über den Schaltflächen ' + info
            # Erfolg → Fehler → Erfolg: die Anzeige folgt dem Zustand.
            title_entry.delete(0, 'end')
            title_entry.insert(0, 'Test R02 Fehler')
            gespeichert = app.capture_item
            app.capture_item = fehler('Ziel fehlt.', 'title')
            try:
                knoepfe[-1].command()
                for _ in range(8):
                    idle()
                assert not status_labels() and meldung.cget('text'), 'Nach einem Fehler keine Erfolgsmeldung, Fehler sichtbar ' + info
                app.capture_item = fehler('', None, ergebnis={'id': 'r02'})
                knoepfe[-1].command()
                for _ in range(8):
                    idle()
                assert len(status_labels()) == 1 and not meldung.cget('text'), 'Nach erneutem Erfolg wieder Bestätigung, Fehler entfernt ' + info
                app.capture_item = lambda *args, **kwargs: None
                knoepfe[-1].command()
                for _ in range(8):
                    idle()
                assert not status_labels() and meldung.cget('text'), 'Fehlgeschlagenes Speichern: keine Erfolgsmeldung ' + info
            finally:
                app.capture_item = gespeichert
            dialog.destroy()

        original_inbox_name = app.ensure_inbox_list().get('name')
        try:
            for sprache in ('de', 'en'):
                for schrift in ('mittel', 'gross'):
                    for groesse in ((500, 400), (560, 460)):
                        mod.glide_i18n.set_language(sprache)
                        app.settings['ui_font_size'] = schrift
                        app.apply_ui_font()
                        app.set_home_view()
                        app.run_modal = lambda dialog, parent=None, a=(sprache, schrift, groesse): bearbeitung_nach_fehler(dialog, *a)
                        app.show_quick_capture()
                        app.run_modal = original_modal
            print('Vor dem Tastendruck aus dem Bild gescrollt:', verdeckt)
            assert verdeckt['gross', (500, 400)], 'Vorbedingung: Mindestens hier lag das Feld außerhalb %r' % verdeckt
            for design in ('light', 'dark'):
                for sprache in ('de', 'en'):
                    for schrift in ('mittel', 'gross'):
                        for groesse in ((500, 400), (620, 560), None):
                            for langer_name in (False, True):
                                app.ensure_inbox_list()['name'] = 'Eine sehr lange Listenbezeichnung für die Schnellerfassung ' * 3 if langer_name else original_inbox_name
                                mod.glide_i18n.set_language(sprache)
                                app.settings['ui_font_size'] = schrift
                                app.set_design(design, apply_now=False)
                                app.apply_ui_font()
                                app.set_home_view()
                                app.capture_item = fehler('', None, ergebnis={'id': 'r02'})
                                app.run_modal = lambda dialog, parent=None, a=(sprache, schrift, groesse, langer_name): speicherbestaetigung(dialog, *a)
                                app.show_quick_capture()
                                app.run_modal = original_modal
                                app.capture_item = original_capture_item
        finally:
            app.ensure_inbox_list()['name'] = original_inbox_name
            app.capture_item = original_capture_item
            app.run_modal = original_modal
            app.set_design('light', apply_now=False)
            mod.glide_i18n.set_language('de')
            app.settings['ui_font_size'] = original_size
            app.apply_ui_font()
            idle()
        assert sum(len(entry['items']) for entry in app.lists) == n_vorher, 'R02 speichert nichts'

        # --- M3.4.1: Formulardialoge behalten bei begrenzter Höhe ihre Aktionen und brechen lange Titel um ----
        def formulardialog_pruefen(sprache, begrenzt, langer_titel, anteil=0.36):
            mod.glide_i18n.set_language(sprache)
            original_run_modal, original_anteil = app.run_modal, app.DIALOG_MAX_SCREEN_SHARE
            wahr = mod.glide_i18n.t
            aktionen = {wahr('button.cancel', 'Abbrechen'), wahr('button.apply', 'Übernehmen'), 'OK',
                        wahr('ui.themed_choice_dialog.select', 'Auswählen'), wahr('button.save', 'Speichern'),
                        wahr('button.close', 'Schließen'),
                        wahr('ui.show_exchange_spec_dialog.to_the_clipboard', 'In die Zwischenablage')}
            titel = ('Überlanger Dialogtitel ' * (8 if langer_titel is True else langer_titel)) if langer_titel else None
            gesehen = []
            breite_prueft = {'grenze': 620}

            def messen(dialog, parent=None):
                idle()
                breite, hoehe = dialog.winfo_width(), dialog.winfo_height()
                knoepfe = [w for w in descendants(dialog) if isinstance(w, mod.RoundedButton) and w.text in aktionen]
                assert len(knoepfe) >= 2, ('Aktionsschaltflächen fehlen', len(knoepfe), [w.text for w in descendants(dialog) if isinstance(w, mod.RoundedButton)])
                for knopf in knoepfe:
                    unten = knopf.winfo_rooty() + knopf.winfo_height() - dialog.winfo_rooty()
                    assert knopf.winfo_ismapped() and 0 <= unten <= hoehe, ('Aktion unerreichbar', knopf.text, unten, hoehe, begrenzt)
                leiste = [w for w in descendants(dialog) if isinstance(w, mod.ThemedAutoScrollbar) and w.winfo_ismapped()]
                if begrenzt:
                    assert hoehe <= max(360, int(dialog.winfo_screenheight() * 0.36), dialog.minsize()[1]) + 2, ('Höhe über Begrenzung', hoehe)
                if langer_titel and breite_prueft['grenze']:
                    assert breite <= breite_prueft['grenze'], ('Langer Titel dehnt den Dialog', breite)
                if leiste:
                    flaeche = next((w for w in descendants(dialog) if isinstance(w, mod.tk.Canvas) and str(w.cget('yscrollincrement')) == '16'), None)
                    # Feldeigene Bildlaufleisten (Textfeld der Seitendetails) gehören nicht zum Formulargerüst.
                    if flaeche is not None and flaeche.yview()[0] != 0.0:
                        # Begrenzter Fall: Passt das fokussierte erste Feld am Ursprung nicht ins Sichtfeld, hat es Vorrang vor dem Formularkopf.
                        name = dialog.tk.call('focus', '-lastfor', str(dialog))
                        fokussiert = dialog.nametowidget(name) if name else None
                        innen = next(iter(flaeche.winfo_children()), None)
                        assert fokussiert is not None and innen is not None and \
                            fokussiert.winfo_rooty() + fokussiert.winfo_height() <= flaeche.winfo_rooty() + flaeche.winfo_height() and \
                            fokussiert.winfo_rooty() - innen.winfo_rooty() + fokussiert.winfo_height() > flaeche.winfo_height(), \
                            ('Dialog beginnt nicht oben', flaeche.yview())
                    felder = [w for w in descendants(dialog) if isinstance(w, mod.tk.Entry) and w.winfo_ismapped()]
                    if flaeche is not None and felder and dialog.winfo_class() == 'Toplevel' and len(felder) >= 8:
                        # Tab/Umschalt+Tab über die virtuellen Ereignisse: unabhängig von nativem Fokus und Wartezeiten.
                        def sichtbar(widget):
                            oben, unten = flaeche.winfo_rooty(), flaeche.winfo_rooty() + flaeche.winfo_height()
                            return widget.winfo_rooty() >= oben - 1 and widget.winfo_rooty() + widget.winfo_height() <= unten + 1

                        def fokus():
                            name = dialog.tk.call('focus', '-lastfor', str(dialog))
                            return dialog.nametowidget(name) if name else None
                        felder = sorted(felder, key=lambda w: (w.winfo_rooty(), w.winfo_rootx()))  # Tab-Reihenfolge von oben nach unten
                        felder[0].focus_set()
                        idle()
                        besucht = []
                        for _ in range(80):
                            dialog.event_generate('<<NextWindow>>')
                            idle()
                            aktuell = fokus()
                            if isinstance(aktuell, mod.tk.Entry):
                                assert sichtbar(aktuell), ('Tab: Feld nicht sichtbar', str(aktuell), aktuell.winfo_rooty(), flaeche.winfo_rooty(), flaeche.winfo_height(), flaeche.yview())
                                besucht.append(str(aktuell))
                            if aktuell is felder[-1]:
                                break
                        assert felder[-1] in [fokus()] + [w for w in felder if str(w) in besucht], ('letztes Feld nicht erreichbar', len(besucht), len(felder))
                        assert len(set(besucht)) >= len(felder) - 1, ('nicht alle Felder per Tab erreicht', len(set(besucht)), len(felder), besucht[:3], str(fokus()), [str(f) for f in felder][:3])
                        for _ in range(80):
                            dialog.event_generate('<<PrevWindow>>')
                            idle()
                            aktuell = fokus()
                            if isinstance(aktuell, mod.tk.Entry):
                                assert sichtbar(aktuell), ('Umschalt+Tab: Feld nicht sichtbar', str(aktuell), flaeche.yview())
                            if aktuell is felder[0]:
                                break
                        assert fokus() is felder[0], ('Rückwärts nicht am ersten Feld', str(fokus()))
                        # Normalfall: erstes Feld passt am Ursprung ins Sichtfeld, dann steht der Dialog oben (Formularkopf sichtbar).
                        # Begrenzter Fall: passt es nicht, hat das fokussierte Feld Vorrang (Sichtbarkeit wurde je Schritt geprüft).
                        if felder[0].winfo_rooty() - flaeche.winfo_children()[0].winfo_rooty() + felder[0].winfo_height() <= flaeche.winfo_height():
                            assert flaeche.yview()[0] == 0.0, ('Rückwärts nicht am Anfang', flaeche.yview())
                        else:
                            assert sichtbar(felder[0]), ('Erstes Feld unsichtbar', flaeche.yview())
                gesehen.append((breite, hoehe, bool(leiste)))
                dialog.destroy()
            app.run_modal = messen
            if begrenzt:
                app.DIALOG_MAX_SCREEN_SHARE = anteil
            try:
                if anteil == 0.36:
                    app.themed_input_dialog(titel or 'Umbenennen', prompt='Name', initial='x')
                    app.themed_choice_dialog(titel or 'Auswahl', 'Bitte wählen', [(str(i), 'Eintrag %d' % i) for i in range(12)])
                    app.themed_due_dialog(title=titel or 'Fälligkeit')
                app.ask_template_fields(['Name', 'Kunde'] + (['Feld %d' % i for i in range(10)] if begrenzt else []), title=titel or 'Vorlage')
                if anteil == 0.36:
                    if any(entry['items'] for entry in app.lists):
                        vorhandene = next(item for entry in app.lists for item in entry['items'])
                        app.edit_task_field(vorhandene['id'], 'due')
                    # Tabellenspalten, Austauschformat und Seitendetails (übrige Formulardialoge des Plans)
                    breite_prueft['grenze'] = 0
                    app.set_active_list(app.lists[0]['id'])
                    idle()
                    app.show_table_columns_dialog()
                    app.show_exchange_spec_dialog()
                    breite_prueft['grenze'] = 660
                    app.themed_page_details_dialog(titel or 'Seitendetails', 'Titel', 'Notiz', title_label='Titel')
            finally:
                app.run_modal, app.DIALOG_MAX_SCREEN_SHARE = original_run_modal, original_anteil
                mod.glide_i18n.set_language('de')
            assert len(gesehen) >= (7 if anteil == 0.36 else 1), gesehen
            return gesehen

        for sprache in ('de', 'en'):
            for begrenzt in (False, True):
                for langer_titel in (False, True):
                    gemessen = formulardialog_pruefen(sprache, begrenzt, langer_titel)
                    if begrenzt and langer_titel:
                        # Sehr niedrige Fenster (Titel plus Aktionsleiste füllen fast alles): das fokussierte Feld hat Vorrang vor dem Formularkopf.
                        for knapp in (0.28, 0.22):
                            formulardialog_pruefen(sprache, True, 60, knapp)
                    if begrenzt:
                        assert any(bild for _b, _h, bild in gemessen), ('Bildlauf fehlt bei begrenzter Höhe', gemessen)

        # --- Hilfe nennt die neue Bedeutung ------------------------------------
        hilfe = repr(app.MANUAL_SECTIONS)
        assert 'setzen den Bearbeitungstag' in hilfe and '/bis Freitag' in hilfe
        assert 'setzen die Fälligkeit; /wichtig' not in hilfe, 'alte Bedeutung von /morgen'

        assert not errors, errors
        print('test_eingabe3333: OK; Chips, Wiederholung mit Fälligkeit und Folgetermin, Zurücknehmen per Klick, Return, Rückgängig, Uhrzeit/Aufwand/Label, '
              'Anführungszeichen, Escape, Schnellerfassung mit Vorrang des Fälligkeitsfelds')
    finally:
        root.destroy()
