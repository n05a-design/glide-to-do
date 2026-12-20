# SPDX-License-Identifier: MPL-2.0
"""3.9: reale Dropdown-Ereignisse, Dialoggeometrie, Aktionsparität und Persistenz."""
import copy
import argparse
import atexit
import faulthandler
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import traceback
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--app', type=Path, default=REPO/'src/glide/app.pyw')
parser.add_argument('--dropdown-only', action='store_true')
args = parser.parse_args()

def progress(message):
    print(f'UI39: {message}', flush=True)

def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)

with tempfile.TemporaryDirectory(prefix='glide-ui39-') as temp:
    os.environ['GLIDE_DATA_DIR'] = temp
    os.environ['GLIDE_TEST_MODE'] = '1'
    faulthandler.dump_traceback_later(120, repeat=True)
    atexit.register(faulthandler.cancel_dump_traceback_later)
    progress('loading app')
    loader = importlib.machinery.SourceFileLoader('glide_ui39', str(args.app))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    progress('creating app')
    root = mod.tk.Tk()
    root.withdraw()
    errors = []
    app = mod.ListApp(root)
    # Symbolbegleiter muss beim ersten Aufbau schon sichtbar sein (macOS reicht CoreText-Registrierungen
    # asynchron an Tk weiter); sonst fielen alle Symbole auf Kurzbuchstaben zurück.
    if any(path.endswith('DejaVuSans.ttf') for path in app._registered_fonts):
        assert 'DejaVu Sans' in app.available_font_families(), 'Symbolbegleiter beim Start nicht sichtbar'
        assert len(app._symbol_changes) < 10, 'Symboltabelle fiel auf Kurzbuchstaben zurück: %d Änderungen' % len(app._symbol_changes)
    def report_callback_exception(*error):
        errors.append(error)
        traceback.print_exception(*error)
    # Install after ListApp: it replaces the root handler and schedules a modal
    # notice, which can block this test before its callback-error assertion.
    root.report_callback_exception = report_callback_exception
    progress('app created')
    app.show_info = lambda *a, **kw: None
    root.geometry('1280x940+10+10')
    root.deiconify(); root.lift(); root.focus_force(); root.update()
    try:
        original = copy.deepcopy(app.lists)
        for theme in ('light', 'dark'):
            progress(f'theme={theme}')
            app.set_design(theme, apply_now=False); app.apply_theme(); root.update()
            app.settings['sidebar_visible'] = True; app._apply_sidebar_visibility(); root.update()
            before = app.content_frame.winfo_width()
            app.toggle_sidebar(); root.update()
            assert not app.sidebar_shell.winfo_ismapped()
            assert app.content_frame.winfo_width() > before + 200
            assert app.content_frame.winfo_rootx() == app.main_area.winfo_rootx()
            assert json.loads(Path(mod.SETTINGS_FILE).read_text())['sidebar_visible'] is False
            app.toggle_sidebar(); root.update()
            assert app.sidebar_shell.winfo_ismapped()
            assert app.content_frame.winfo_width() == before
            assert abs(app.capture_button.winfo_rooty()-app.search_button.winfo_rooty()) <= 1
            if hasattr(app, 'toggle_view_hints'):
                assert not app.notifications_button.winfo_ismapped()
            assert not app.reminder_status.winfo_ismapped()
            app.set_template_view(); root.update()
            for card, title, note, actions in app.template_rows:
                assert actions.winfo_y() >= 7
                assert card.winfo_height() - actions.winfo_y() - actions.winfo_height() >= 7
            owner = mod.tk.Toplevel(root)
            owner.geometry('620x600+20+20'); owner.update(); owner.grab_set()
            value = mod.tk.StringVar(value='Erste Option')
            values = ['Erste Option', 'Zweite Option'] + [f'Eintrag {i}' for i in range(40)]
            border, field = app._make_option_menu(owner, value, values, {'Zweite Option': 'confirm'})
            border.pack(fill='x', padx=20, pady=15)
            outside = mod.tk.Entry(owner)
            outside.pack(fill='x', padx=20, pady=20, before=border)
            # Stoppende Widgetbindungen dürfen die Schließlogik nicht verhindern.
            outside.bind('<ButtonPress-1>', lambda e: 'break')
            owner.lift(); owner.focus_force(); owner.update()
            top_count = sum(isinstance(w, mod.tk.Toplevel) for w in descendants(root))
            for index in range(15):
                progress(f'theme={theme} popup={index + 1}/15')
                # focus_force liefert unter Windows auch verzögerte native
                # Ereignisse. Vor dem Popup vollständig abarbeiten, sonst
                # kann die alte Anforderung dessen neuen Fokus verdrängen.
                owner.lift(); owner.focus_force(); owner.update()
                field._open_popup(); owner.update()
                popup = field._popup
                assert isinstance(popup, mod.DropdownPopup), (index, theme, str(app.current_focus_widget()), str(owner))
                assert root.grab_current() is owner
                assert sum(isinstance(w, mod.tk.Toplevel) for w in descendants(root)) == top_count
                assert popup.winfo_rootx() >= owner.winfo_rootx()
                assert popup.winfo_rooty() + popup.winfo_height() <= owner.winfo_rooty() + owner.winfo_height()
                # Entry kann vom Popup verdeckt sein: Klick in den freien Außenrand.
                outside.event_generate('<ButtonPress-1>', x=2, y=2); owner.update()
                assert field._popup is None and value.get() == 'Erste Option'
                assert root.grab_current() is owner
                assert not any('GlideDropdown' in tag for tag in outside.bindtags())
            field._open_popup(); owner.update()
            field._choices.event_generate('<Down>'); owner.update()
            assert value.get() == 'Erste Option'
            field._choices.event_generate('<Return>'); owner.update()
            assert value.get() == 'Zweite Option' and field._popup is None
            field._open_popup(); owner.update()
            field._choices.event_generate('<Escape>'); owner.update()
            assert field._popup is None and owner.winfo_exists()
            field._open_popup(); owner.update()
            outside.configure(takefocus=False)
            field._choices.event_generate('<Tab>'); owner.update()
            assert field._popup is None and owner.winfo_exists()
            picker = mod.LabelDropdown(owner, app, app.labels, allow_create=True, dialog_parent=owner)
            picker.pack(fill='x', padx=20); owner.update()
            picker._open_popup(); owner.update()
            picker._popup.event_generate('<Tab>'); owner.update()
            assert picker._popup is None and owner.winfo_exists()
            picker._open_popup(); owner.update()
            assert isinstance(picker._popup, mod.DropdownPopup)
            assert root.grab_current() is owner
            picker._popup.event_generate('<space>'); owner.update()
            assert len(picker.read()) == 1
            picker._popup.event_generate('<Escape>'); owner.update()
            assert picker._popup is None and root.grab_current() is owner
            field._open_popup(); owner.update()
            with patch.object(app, 'current_focus_widget', return_value=None):
                field._popup._check_focus()
            assert field._popup is None
            field._open_popup(); owner.update()
            border.destroy(); owner.update()
            assert root.grab_current() is owner and not getattr(app, '_active_dropdown', None)
            picker._open_popup(); owner.update()
            owner.destroy(); root.update()
            assert root.grab_current() is None
            assert not getattr(app, '_active_dropdown', None)

            progress(f'theme={theme} settings dialog')
            if args.dropdown_only:
                print('OK: echte Dropdown-Baseline')
                raise SystemExit(0)

            toplevel_init = mod.tk.Toplevel.__init__
            for screen_height in (720, 1400):
                def simulated_screen(window, *args, **kwargs):
                    toplevel_init(window, *args, **kwargs)
                    # Auch Tk muss die simulierte Bildschirmhöhe zulassen.
                    # Sonst bleibt trotz 1400-px-Mock das reale 749-px-Limit.
                    window.maxsize(window.maxsize()[0], screen_height)

                def container(dialog, parent=None):
                    dialog.update()
                    widgets = list(descendants(dialog))
                    assert len([w for w in widgets if isinstance(w, mod.LabelDropdown)]) == 1
                    for widget in widgets:
                        if isinstance(widget, (mod.tk.Entry, mod.tk.Text)):
                            assert int(widget.cget('highlightthickness')) == 0
                            assert int(widget.cget('bd')) == 0
                            assert widget.winfo_rooty()+widget.winfo_height() < dialog.winfo_rooty()+dialog.winfo_height()-45, (
                                screen_height, dialog.geometry(), dialog.maxsize(), type(widget).__name__,
                                widget.winfo_rooty() - dialog.winfo_rooty(), widget.winfo_height())
                    buttons = [w for w in widgets if isinstance(w, mod.RoundedButton)]
                    assert all(w.winfo_ismapped() for w in buttons)
                    assert dialog.winfo_height() <= int(screen_height*app.DIALOG_MAX_SCREEN_SHARE)
                    if screen_height == 720:
                        assert dialog.winfo_width() >= 860
                    dialog.destroy()
                with patch.object(mod.tk.Toplevel, '__init__', simulated_screen), \
                        patch.object(mod.tk.Toplevel, 'winfo_screenheight', return_value=screen_height), \
                        patch.object(app, 'run_modal', container):
                    app.create_container_dialog()

            # Punkt 3 (3.23.0): eine Designauswahl statt Hell/Dunkel plus
            # Farbmodus plus Materialoptik-Häkchen.
            ziel_design = 'light' if theme == 'dark' else 'dark'
            def settings(dialog, parent=None):
                dialog.settings_view.select("appearance")
                dialog.update_idletasks()
                fields = [w for w in descendants(dialog) if isinstance(w, mod.AppOptionMenu)]
                design = next(w for w in fields
                              if w.options == [app.DESIGNS[k]['name'] for k in app.DESIGN_ORDER])
                assert design.winfo_ismapped()
                design.variable.set(app.DESIGNS[ziel_design]['name'])
                next(w for w in descendants(dialog) if isinstance(w, mod.RoundedButton) and w.text == 'Speichern').command()
            with patch.object(app, 'run_modal', settings):
                app.show_settings_dialog()
            assert app.design_name() == ziel_design
            assert app.theme_name == ('light' if theme == 'dark' else 'dark')
            gespeichert = json.loads(Path(mod.SETTINGS_FILE).read_text())
            assert gespeichert['design'] == ziel_design
            assert gespeichert['theme'] == app.theme_name
            # Die abgeleiteten Werte bleiben für ältere Fassungen mitgeschrieben.
            assert gespeichert['color_mode'] == 'standard' and gespeichert['glass_mode'] is False

        progress('final action checks')
        entries = app.app_action_entries()
        assert len(entries) >= 50
        assert {'Datei','Bearbeiten','Ansicht','Hilfe'} == {a['category'] for a in entries}
        for label in ('Als CSV','Glide-Aufgabensicherung laden, ersetzt alle Listen (.glidebackup)','Gruppe auflösen','Nach Wichtigkeit','Tastenkürzel anzeigen'):
            assert any(a['label'] == label for a in entries)
        # UX-01/UX-02: Sicherungen sind über Importieren/Exportieren und über die Suche auffindbar,
        # jede Aktion genau einmal (eine ID, ein Rückruf).
        backup_ids = ('export_full_backup', 'import_full_backup', 'export_app_backup', 'restore_app_backup',
                      'import_partial_backup', 'show_backup_compare_dialog', 'show_backup_catalog', 'open_backup_folder')
        ids = [a['id'] for a in entries]
        assert len(ids) == len(set(ids)), 'Aktions-IDs eindeutig'
        by_id = {a['id']: a for a in entries}
        assert all(i in by_id for i in backup_ids), 'alle Sicherungsaktionen im Menübaum'
        assert all(by_id[i]['path'].startswith(('Datei › Importieren', 'Datei › Exportieren')) for i in
                   ('export_full_backup', 'import_full_backup', 'export_app_backup', 'restore_app_backup', 'import_partial_backup'))
        for query in ('Backup', 'Sicherung', 'Datensicherung'):
            hits = {r['target'][1]['id'] for r in app.quick_open_results(query) if r.get('target') and r['target'][0] == 'action'}
            assert set(backup_ids) <= hits, (query, set(backup_ids) - hits)
        def action_hits(query):
            return {r['target'][1]['id'] for r in app.quick_open_results(query) if r.get('target') and r['target'][0] == 'action'}
        assert set(backup_ids[:5]) <= action_hits('Glide-Backup')
        assert {'import_full_backup', 'import_partial_backup', 'restore_app_backup'} <= action_hits('Glide Backup importieren')
        assert not ({'export_full_backup', 'export_app_backup'} & action_hits('Glide Backup importieren'))
        assert {'export_full_backup', 'export_app_backup'} <= action_hits('Backup speichern')
        assert 'restore_app_backup' in action_hits('.glideapp') and 'export_full_backup' not in action_hits('.glideapp')
        text = mod.tk.Entry(root)
        text.pack(); text.insert(0,'Auswahl kopieren'); text.selection_range(0,7); text.focus_force(); root.update()
        app.invoke_app_action(next(a for a in entries if a['label']=='Kopieren'), text)
        assert root.clipboard_get() == 'Auswahl'
        text.destroy()
        # U01: derselbe eingebettete Weg, alle Aktionen und echte CSV-Eingabe.
        app.show_actions_dialog(); root.update()
        state = app._quick_open
        assert state and not root.grab_current()
        tree = state['tree']
        actions = [r for r in tree.get_children() if not r.startswith('group:')]
        assert len(actions) == len(entries)
        assert len([r for r in tree.get_children() if r.startswith('group:')]) >= 5
        assert tree.selection()[0] in actions
        state['entry'].delete(0, 'end'); state['entry'].insert(0, '> CSV'); root.update()
        csv_entries = [a for a in entries if 'csv' in (a['label'] + ' ' + a['path']).lower()]
        assert len(csv_entries) >= 2
        assert len(state['results']) == len(csv_entries)
        app.close_quick_open()
        assert original == app.lists
        assert not errors, errors
        print('UI 3.9: OK (beide Themes, eingebettete Dropdowns, Außerklick, Tastatur, Grabs, Geometrie, Aktionen, Speicherung)')
    finally:
        faulthandler.cancel_dump_traceback_later()
        app.cancel_pending_callbacks(); app.release_data_lock(); root.destroy()
