# SPDX-License-Identifier: MPL-2.0
"""FP-04: Originale, Flächen-Undo, alte ausgelieferte Fassung und Bedienwege."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import sys
import tempfile
import time
import traceback
from types import SimpleNamespace
from unittest.mock import patch

REPO=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(REPO/'tests/integration'))
from test_schutzrunde import Lauf
from vorversion import einstellungsprobe_format25, finden
from historical_runtime import historical_app


def seed(run):
    app=run.app
    item=app.new_item('Aufgabe')
    entry=app.new_list_object('Projekt',[item])
    page=app.new_list_object('Wissensseite',[app.new_item('Offen'),app.new_item('Fertig')],list_kind='page')
    page['items'][1]['done']=True
    page['rich_note']={'text':'Erster Absatz mit Kontext.','spans':[],'links':{}}
    note=app.new_list_object('Notiz',[],list_kind='note')
    note['rich_note']={'text':'Notizinhalt.','spans':[],'links':{}}
    app.lists.extend([entry,page,note]);assert app.save_items()
    app.set_active_list(entry['id']);run.idle()
    return entry,page,note,item


def fall_inhalt_undo(run):
    app=run.app;entry,page,note,item=seed(run);view=app.workspace
    identity='page:'+page['id']
    app.pin_page_on_board(page['id']);run.idle()
    assert identity in view.card_ids
    assert view.view_undo_pending()
    app.undo_last_change();run.idle();assert identity not in view.card_ids
    app.redo_last_change();run.idle();assert identity in view.card_ids
    blocks,_=view.page_card_blocks(page,300)
    assert any('1 offene Aufgaben' in b.get('text','') for b in blocks)
    assert any('Erster Absatz' in b.get('text','') for b in blocks)
    with app.sidebar_change(refresh_tree=True) as change:
        page['title']='Neuer Titel';page['rich_note']['text']='Geänderter Kontext';change.mark()
    assert any('Neuer Titel' in b.get('text','') for b in view.page_card_blocks(page,300)[0])
    view.selected_id=identity;view.selected_ids=[identity]
    before=copy.deepcopy(view.board());view.move_card(1,0);assert view.board()!=before
    app.undo_last_change();assert view.board()==before
    view.pin([item['id']]);view.toggle_connection(identity,item['id'])
    assert view.connections();app.undo_last_change();assert not view.connections()
    app.redo_last_change();assert view.connections()
    view.selected_id=identity;view.selected_ids=[identity];view.unpin();run.idle()
    assert identity not in view.card_ids
    app.undo_last_change();run.idle();assert identity in view.card_ids and view.connections()
    view.open_page_card(identity);run.idle();assert app.active_list_id==page['id']
    return {'offene_aufgaben':1,'auszug_max':160}


def fall_archiv_loeschen(run):
    app=run.app;entry,page,note,item=seed(run);view=app.workspace
    app.pin_page_on_board(page['id']);identity='page:'+page['id'];run.idle()
    assert app.set_archived('list',page['id'],True);run.idle();assert identity not in view.valid_pages()
    assert identity not in str(view.board())
    app.undo_last_change();run.idle();assert identity in view.valid_pages() and identity in str(view.board())
    app.ask_yes_no=lambda *a,**k:True
    app.delete_list_by_id(page['id']);run.idle();assert identity not in view.valid_pages()
    app.undo_last_change();run.idle();assert identity in view.valid_pages() and identity in str(view.board())


def fall_auswahl_ziehen(run):
    app=run.app;entry,page,note,item=seed(run);view=app.workspace
    selected='page:'+note['id']
    def choose(dialog):
        widgets=[dialog];tree=None
        while widgets:
            widget=widgets.pop();widgets.extend(widget.winfo_children())
            if isinstance(widget,run.mod.ttk.Treeview):tree=widget
        assert tree is not None and selected in tree.get_children()
        tree.selection_set(selected)
        widgets=[dialog]
        while widgets:
            widget=widgets.pop();widgets.extend(widget.winfo_children())
            if isinstance(widget,run.mod.RoundedButton) and widget.text=='Anheften':
                widget.command();break
        run.idle()
        assert not dialog.winfo_exists(),'Auswahl wurde nicht übernommen'
    with patch.object(app,'run_modal',side_effect=choose):view.choose_cards()
    run.idle();assert selected in view.card_ids
    iid=app.find_sidebar_iid(('list',page['id']));assert iid
    tree=app.get_sidebar_tree_for_iid(iid);tree.see(iid);run.idle()
    box=tree.bbox(iid);assert box
    x,y=box[0]+40,box[1]+box[3]//2
    root_x,root_y=view.canvas.winfo_rootx()+30,view.canvas.winfo_rooty()+30
    tree.event_generate('<ButtonPress-1>',x=x,y=y,rootx=tree.winfo_rootx()+x,rooty=tree.winfo_rooty()+y,time=10000)
    run.idle()
    assert view.visible and view.mode=='board','Mausdruck baut die Zielpinnwand vor dem Ziehen ab'
    tree.event_generate('<B1-Motion>',x=root_x-tree.winfo_rootx(),y=root_y-tree.winfo_rooty(),rootx=root_x,rooty=root_y,state=0x0100,time=10100)
    run.idle()
    tree.event_generate('<ButtonRelease-1>',x=root_x-tree.winfo_rootx(),y=root_y-tree.winfo_rooty(),rootx=root_x,rooty=root_y,time=10200)
    run.idle();assert 'page:'+page['id'] in view.card_ids
    # Ein gewöhnlicher Klick auf dieselbe Seitenzeile öffnet weiterhin das Original.
    iid=app.find_sidebar_iid(('list',page['id']));tree=app.get_sidebar_tree_for_iid(iid)
    box=tree.bbox(iid);assert box
    x,y=box[0]+40,box[1]+box[3]//2
    tree.event_generate('<ButtonPress-1>',x=x,y=y,state=0,time=11000)
    run.idle();tree.event_generate('<ButtonRelease-1>',x=x,y=y,state=0,time=11100);run.idle()
    assert app.active_list_id==page['id']


def fall_altleser_backup(run):
    app=run.app;entry,page,note,item=seed(run);view=app.workspace
    app.pin_page_on_board(page['id']);view.pin([item['id']]);view.toggle_connection('page:'+page['id'],item['id']);run.idle()
    assert app.save_settings();before=copy.deepcopy(view.board())
    raw=json.loads(Path(run.mod.SETTINGS_FILE).read_text(encoding='utf-8'))
    assert 'page_pinboards_v1' in raw
    assert 'page:'+page['id'] not in str(raw['pinboards'])
    payload=app.app_backup_payload()
    assert 'page_pinboards_v1' in payload['app_backup']['settings']
    app_path=Path(run.mod.__file__);data=run.data;run.ende()
    einstellungsprobe_format25(run.mod.SAVE_FILE)
    old=finden(REPO.parents[1],'3.43.1',REPO/'CHANGELOG.md');assert old is not None  # seit 3.44.0 im Archiv
    code="""import sys;sys.path.insert(0,sys.argv[3]);from test_schutzrunde import Lauf
r=Lauf(sys.argv[1],sys.argv[2]);r.app.workspace.prune();assert r.app.save_settings();r.ende()
"""
    with historical_app(REPO.parents[1],old) as old_runtime:
        child=subprocess.run([sys.executable,'-B','-c',code,str(old_runtime),data,str(REPO/'tests/integration')],capture_output=True,text=True,timeout=90)
    assert child.returncode==0,(child.stdout+child.stderr)[-1800:]
    assert json.loads(Path(run.mod.SETTINGS_FILE).read_text(encoding='utf-8'))['page_pinboards_v1']==raw['page_pinboards_v1']
    run.start();run.app.set_active_list(entry['id']);run.app.workspace.set_mode('board');run.idle()
    after=run.app.workspace.board()
    assert after['cards']==before['cards'] and after['connections']==before['connections'],(before,after)
    return {'altleser_app_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'historische_begleitmodule':True}


def fall_titelbild_praesentation_sicherung(run):
    app=run.app;entry,page,note,item=seed(run)
    app.set_home_view();run.idle()
    menu=app.build_list_menu(page['id'])
    indices=[i for i in range(menu.index('end')+1) if menu.type(i)=='command'
             and menu.entrycget(i,'label')=='Auf Pinnwand anheften']
    assert len(indices)==1
    menu.invoke(indices[0]);run.idle()
    view=app.workspace;identity='page:'+page['id']
    assert view.context()==view.GLOBAL_SCOPE and identity in view.card_ids
    png=run.mod.tk.PhotoImage(master=run.root,width=24,height=16)
    png.put('#1185e1',to=(0,0,24,16))
    source=Path(run.data).parent/'titelbild.png';png.write(str(source),format='png')
    app.choose_page_cover(page['id'],path=str(source));run.idle()
    page=next(p for p in app.lists if p['id']==page['id'])
    blocks,_=view.page_card_blocks(page,300)
    assert any(b['art']=='bild' for b in blocks)
    assert 'data:image/png;base64,' in view.build_board_print_html()
    def area():
        app.settings['pinboards'][view.context()]['areas']=[{
            'id':'bereich','name':'Kontextbereich','x':0,'y':0,'w':1200,'h':900,'color':'accent'}]
    assert view.board_view_change(area,'Bereich angelegt')
    view.start_presentation();run.idle();assert view.presentation_active()
    html=view.build_presentation_print_html()
    assert page['title'] in html and 'Erster Absatz' in html
    view.end_presentation();run.idle()
    backup=Path(run.data).parent/'probe.glideapp'
    with patch.object(run.mod.filedialog, 'asksaveasfilename', return_value=str(backup)) as dialog:
        app.export_app_backup()
    assert dialog.call_args.kwargs['defaultextension'] == '.glideapp'
    assert not dialog.call_args.kwargs['initialfile'].endswith('.glideapp')
    assert backup.is_file()
    view.selected_id=identity;view.selected_ids=[identity];view.unpin();run.idle()
    assert identity not in view.card_ids
    assert app.restore_app_backup(str(backup),sections={
        'tasks':True,'settings':True,'templates':True,'activity':True},show_success=False)
    app.open_global_board();run.idle();view=app.workspace
    assert identity in view.card_ids and view.connections()==[]
    view.selected_id=identity;view.selected_ids=[identity]
    view.canvas.focus_force();run.idle();view.canvas.event_generate('<Return>');run.idle()
    assert app.active_list_id==page['id'],'Tastatur öffnet nicht das Original'
    return {'titelbild':True,'praesentation':True,'app_sicherung':True,'tastatur':True}


def check_text_measurement_contract(view):
    """Umbruch/Endkürzung erhalten; denselben Text je Aufruf nur einmal messen."""
    class Font:
        scale = 1

        def __init__(self):
            self.calls = []

        def measure(self, text):
            self.calls.append(text)
            return len(text) * self.scale

    for text, width, lines, expected in (
            ('ab cd', 5, 1, 'ab cd'),
            ('alpha beta gamma', 7, 2, 'alpha\nbeta…'),
            ('abcdefghijk', 5, 1, 'abcd…'),
            (' \n alpha\t beta ', 20, 2, 'alpha beta'),
            ('', 10, 2, '')):
        font = Font()
        assert view.truncate_lines(text, font, width, lines) == expected
        assert len(font.calls) == len(set(font.calls)), ('Doppelte Schriftmessung', font.calls)
    font = Font()
    assert view.truncate_lines('ab cd', font, 5, 1) == 'ab cd'
    font.scale = 2
    assert view.truncate_lines('ab cd', font, 5, 1) == 'a…', 'Messwerte überleben einen Schriftwechsel'


def paired_timing_ratio(baseline, current):
    """Die bereits abwechselnd erhobenen Paare gemeinsam auswerten."""
    assert len(baseline) == len(current) and baseline
    return statistics.median(after / before for before, after in zip(baseline, current))


def require_paired_timing(baseline, current):
    ratio = paired_timing_ratio(baseline, current)
    assert ratio <= 1.10, (baseline, current, 'gepaarter Medianquotient', ratio)
    return ratio


def check_paired_timing_contract():
    # Vier von fünf Paaren liegen innerhalb +5 %, trotz wechselnder Grundlast.
    # Getrennte Mediane würden hier fälschlich +20 % behaupten.
    before = [100, 100, 100, 200, 300]
    after = [104, 105, 120, 205, 305]
    assert statistics.median(after) / statistics.median(before) > 1.10
    assert require_paired_timing(before, after) < 1.10
    # Umgekehrte Gegenprobe: Mehrheit der Paare wirklich +20 % langsamer.
    # Getrennte Mediane würden den Defekt verbergen; gepaart bleibt er rot.
    before, after = [1, 2, 100, 101, 102], [1.2, 2.4, 120, 1, 1]
    assert statistics.median(after) / statistics.median(before) < 1.10
    for baseline, current in ((before, after), ([100] * 5, [120] * 5)):
        try:
            require_paired_timing(baseline, current)
        except AssertionError:
            pass
        else:
            raise AssertionError('Echte +20-%-Verlangsamung wurde nicht erkannt')
    # Unruhiger Runner mit 30 % Streuung je Paar: Gleiches Tempo besteht, eine
    # echte Verlangsamung um 30 % bleibt mit der tatsächlichen Paarzahl rot.
    zufall = random.Random(1)
    streuung = [math.exp(zufall.gauss(0, 0.3)) for _ in range(DRUCK_TEMPO_PAARE)]
    require_paired_timing([100] * len(streuung), [100 * wert for wert in streuung])
    try:
        require_paired_timing([100] * len(streuung), [130 * wert for wert in streuung])
    except AssertionError:
        pass
    else:
        raise AssertionError('Echte Verlangsamung geht in der Streuung unter')


DRUCK_TEMPO_PAARE=61


def fall_druck_tempo(run):
    check_text_measurement_contract(run.app.workspace)
    check_paired_timing_contract()
    app=run.app;entry,page,note,item=seed(run);view=app.workspace
    # Beim Zeichnen werden nur stabile Designkennungen benötigt.
    with patch.object(run.mod, "tr_table", side_effect=AssertionError("Farbmodus übersetzt Designtabelle")):
        for key, design in app.DESIGNS.items():
            with patch.dict(app.settings, {"design": key}):
                assert app.design_name() == key
                assert app.color_mode() == (design["layer"] or "standard")
        with patch.dict(app.settings, {"design": "unknown-design"}):
            assert app.design_name() == app.DESIGN_DEFAULT
            assert app.color_mode() == (app.DESIGNS[app.DESIGN_DEFAULT]["layer"] or "standard")
    # Derselbe Aufbau mit 200 Aufgabenkarten, dann 150 Aufgaben/50 Seiten.
    entry['items'][:]=[app.new_item('Karte '+str(i)) for i in range(200)]
    app.save_items();app.set_active_list(entry['id']);view.pin([i['id'] for i in entry['items']]);run.idle()
    baseline_board=copy.deepcopy(view.board())
    mixed_board=copy.deepcopy(baseline_board)
    for i,card in enumerate(mixed_board['cards'][-50:]):
        p=app.new_list_object('Seite '+str(i),[],list_kind='page');p['rich_note']={'text':'Kurzer Kontext.','spans':[],'links':{}}
        app.lists.append(p);card['item_id']='page:'+p['id'];card['list_id']=p['id']
    app.save_items()
    scope=view.context()
    def measure(board):
        app.settings['pinboards'][scope]=copy.deepcopy(board)
        start=time.perf_counter();view.draw_board()
        return (time.perf_counter()-start)*1000
    # Beide Darstellungen vorwärmen und abwechselnd messen. Die Reihenfolge
    # kehrt je Paar um, damit ein langsamerer Rechnerzustand nicht einseitig
    # nur die zweite Messreihe belastet. Grenze unverändert: maximal +10 %.
    # Auf einem unruhigen Mac-Runner streuten Einzelpaare um rund 30 %; der
    # Median aus fünf Paaren überschreitet +10 % dann in gut jedem vierten Lauf
    # ohne Codeunterschied, aus 61 Paaren in etwa 2 % (31.12.2026).
    for _ in range(2):measure(baseline_board);measure(mixed_board)
    baseline=[];current=[]
    for i in range(DRUCK_TEMPO_PAARE):
        if i%2:
            current.append(measure(mixed_board));baseline.append(measure(baseline_board))
        else:
            baseline.append(measure(baseline_board));current.append(measure(mixed_board))
    app.settings['pinboards'][scope]=mixed_board;app.save_settings();view.draw_board()
    assert len(view.card_ids)==200 and sum(v.startswith('page:') for v in view.card_ids)==50,(len(view.card_ids),len(view.board()['cards']))
    ratio = require_paired_timing(baseline, current)
    html=view.build_board_print_html()
    assert 'Kurzer Kontext' in html and 'offene Aufgaben' in html and 'Seite 49' in html
    return {'aufgaben_ms':baseline,'gemischt_ms':current,'verhaeltnis':ratio,
            'getrennte_mediane_diagnose':statistics.median(current)/statistics.median(baseline),
            'paarquotienten':[after/before for before,after in zip(baseline,current)]}


def fall_json_canvas_export(run):
    app = run.app
    entry, page, _, item = seed(run)
    item['description'] = 'Exportierter Aufgabentext'
    item['checklist'] = [{'text': 'Prüfschritt', 'done': True}]
    app.workspace.pin([item['id']])
    app.pin_page_on_board(page['id'])
    run.idle()
    view = app.workspace
    page_id = 'page:' + page['id']
    view.toggle_connection(item['id'], page_id)
    run.idle()
    assert view.mode == 'board' and view.scope == 'list:' + entry['id']

    target = Path(run.data).parent / 'pinnwand.canvas'
    with patch.object(run.mod.filedialog, 'asksaveasfilename', return_value=str(target)) as dialog:
        assert app.export_board_json_canvas() == str(target)
    assert dialog.call_args.kwargs['defaultextension'] == '.canvas'
    assert not dialog.call_args.kwargs['initialfile'].endswith('.canvas')
    document = json.loads(target.read_text(encoding='utf-8'))
    nodes = {node['id']: node for node in document['nodes']}
    assert set(nodes) == {item['id'], page_id}
    assert 'Exportierter Aufgabentext' in nodes[item['id']]['text']
    assert 'Prüfschritt' in nodes[item['id']]['text']
    assert 'Wissensseite' in nodes[page_id]['text']
    assert {(edge['fromNode'], edge['toNode']) for edge in document['edges']} == {(item['id'], page_id)}
    for identity, (x, y, width, height) in view.logical_card_boxes().items():
        node = nodes[identity]
        assert (node['x'], node['y'], node['width'], node['height']) == (
            round(x), round(y), max(160, round(width)), max(80, round(height)))
    assert 'Verlustbericht' in run.meldungen[-1][1][1]
    assert '2 Karte(n)' in run.meldungen[-1][1][1]
    assert '1 Verbindung(en)' in run.meldungen[-1][1][1]

    protected = Path(run.mod.SAVE_FILE)
    before = protected.read_bytes()
    assert app.export_board_json_canvas(path=protected) == 'break'
    assert protected.read_bytes() == before
    assert run.meldungen[-1][0] == 'show_error'
    templates = Path(run.mod.TEMPLATES_FILE)
    previous_templates = templates.read_bytes() if templates.exists() else None
    assert app.export_board_json_canvas(path=templates) == 'break'
    assert (templates.read_bytes() if templates.exists() else None) == previous_templates

    action = dict(view.board_action_groups()['Fläche'])['Als JSON Canvas (.canvas)']
    original = target.read_bytes()
    with patch.object(run.mod.filedialog, 'asksaveasfilename', return_value=''):
        assert action() == 'break'
    assert target.read_bytes() == original

    view.configure_board('layout', 'columns')
    app.settings['pinboards'][view.scope]['cards'].clear()
    view.draw_board()
    assert item['id'] in view.card_boxes and not view.board()['cards']
    columns = target.with_name('spalten.canvas')
    assert app.export_board_json_canvas(path=columns) == columns
    assert item['id'] in {node['id'] for node in json.loads(columns.read_text())['nodes']}
    assert 'Spaltenboard' in run.meldungen[-1][1][1]

    app.open_global_board()
    view.pin([item['id']])
    app.set_today_view()
    run.idle()
    global_target = target.with_name('global.canvas')
    assert app.export_board_json_canvas(path=global_target) == global_target
    assert {node['id'] for node in json.loads(global_target.read_text())['nodes']} == {item['id']}
    return {'knoten': len(nodes), 'kanten': len(document['edges']), 'verlustbericht': True,
            'spalten_ohne_anheften': True, 'globale_pinnwand_aus_heute': True, 'abbruch': True}


CASES=('inhalt_undo','archiv_loeschen','auswahl_ziehen','altleser_backup','titelbild_praesentation_sicherung','druck_tempo',
       'json_canvas_export')
# Unter macOS verlangsamt eine frühere Tk-Instanz desselben Prozesses, die die
# Startseite zeigte, jede spätere Schriftanlage um ein Vielfaches (§21.36). Glide
# selbst hat je Prozess nur eine Instanz; die Tempoprobe misst deshalb im
# Gesamtlauf in einem eigenen Prozess. Kriterien unverändert.
EIGENER_PROZESS=('druck_tempo',)


def fall_im_eigenen_prozess(app,name):
    with tempfile.TemporaryDirectory(prefix='glide-fp04-kind-') as directory:
        report=Path(directory)/'bericht.json'
        try:
            child=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'--app',str(app),'--fall',name,
                                  '--report',str(report)],capture_output=True,text=True,timeout=840)
        except subprocess.TimeoutExpired:
            return {'ok':False,'fehler':'Kindprozess nach 840 s abgebrochen'}
        try:
            return json.loads(report.read_text(encoding='utf-8'))['faelle'][name]
        except (OSError,ValueError,KeyError):
            return {'ok':False,'fehler':('Kindprozess %s ohne Bericht\n' % child.returncode
                                         + (child.stdout+child.stderr).replace(str(Path.home()),'~'))[-3000:]}


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--app',type=Path,default=REPO/'src/glide/app.pyw')
    parser.add_argument('--report',type=Path);parser.add_argument('--fall',choices=CASES)
    args=parser.parse_args();report={'app_sha256':hashlib.sha256(args.app.read_bytes()).hexdigest(),'faelle':{}}
    for name in ([args.fall] if args.fall else CASES):
        if not args.fall and name in EIGENER_PROZESS:
            ergebnis=report['faelle'][name]=fall_im_eigenen_prozess(args.app,name)
            if ergebnis['ok']:print('OK',name,ergebnis.get('messung') or '','(eigener Prozess)',flush=True)
            else:print('ROT',name,ergebnis.get('fehler',''),flush=True)
            continue
        run=None
        with tempfile.TemporaryDirectory(prefix='glide-fp04-') as directory:
            try:
                run=Lauf(args.app,str(Path(directory)/'daten'))
                evidence=globals()['fall_'+name](run)
                assert not run.errors,run.errors
                report['faelle'][name]={'ok':True,'messung':evidence};print('OK',name,evidence or '',flush=True)
            except Exception:
                error=traceback.format_exc().replace(str(Path.home()),'~')[-3000:]
                report['faelle'][name]={'ok':False,'fehler':error};print('ROT',name,error,flush=True)
            finally:
                if run is not None:
                    previews = getattr(run.app, '_previews', None)
                    if previews is not None:
                        previews.close()
                    run.ende()
    if args.report:args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return int(any(not v['ok'] for v in report['faelle'].values()))


if __name__=='__main__':raise SystemExit(main())
