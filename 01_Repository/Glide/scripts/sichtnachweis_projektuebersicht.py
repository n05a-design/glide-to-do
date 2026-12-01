"""Sichtnachweise der Projektübersicht (Paket 01): künstliche Daten, temporäres GLIDE_DATA_DIR.
Braucht einen interaktiven Desktop (PIL.ImageGrab); in der Agenten-Sitzung vom 30.11.2026 schlug die Aufnahme fehl ('screen grab failed')."""
import importlib.machinery, importlib.util, os, sys, tempfile
from datetime import date, timedelta
from pathlib import Path
from PIL import ImageGrab
ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/qa_belege/E04_Projektuebersicht"
with tempfile.TemporaryDirectory(prefix="glide-shot-", ignore_cleanup_errors=True) as tmp:
    os.environ["GLIDE_DATA_DIR"] = tmp; os.environ["GLIDE_TEST_MODE"] = "1"
    ld = importlib.machinery.SourceFileLoader("glide_shot", str(ROOT / "src/glide/app.pyw"))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(ld.name, ld)); ld.exec_module(mod)
    root = mod.tk.Tk(); root.geometry("900x600+10+10"); app = mod.ListApp(root)
    app.show_info = app.show_warning = lambda *a, **k: None
    heute = date.today()
    for n, (titel, erl, off) in enumerate((("Website-Relaunch", 6, 2), ("Steuererklärung", 0, 5), ("Umzug", 4, 0), ("Nur Wissen", 0, 0))):
        p = app.new_folder_object(titel); app.folders.append(p)
        if erl + off:
            pk = [app.new_item(f"A{i}", item_id=f"{n}-{i}") for i in range(erl + off)]
            for i in range(erl):
                pk[i]["done"], pk[i]["done_at"] = True, (heute - timedelta(days=i)).isoformat() + "T09:00:00"
            for i in range(erl, erl + off):
                pk[i]["due"] = (heute + timedelta(days=i - erl + 1)).isoformat()
            app.lists.append(app.new_list_object(f"Aufgaben {titel}", pk, folder_id=p["id"], list_id=f"s-{n}"))
        if n in (0, 3):
            app.new_page_from_markdown("Text", title=f"Seite {titel}", folder_id=p["id"])
    app.save_items()
    def snap(name, w, h, scale=None):
        win = app.show_project_dashboard(); win.geometry(f"{w}x{h}+20+20")
        for _ in range(8): root.update_idletasks(); root.update()
        win.lift(); root.update()
        x, y = win.winfo_rootx(), win.winfo_rooty()
        ImageGrab.grab((x, y, x + win.winfo_width(), y + win.winfo_height())).save(OUT / f"{name}.png")
    OUT.mkdir(parents=True, exist_ok=True)
    for lang in ("de", "en"):
        mod.glide_i18n.set_language(lang)
        for dark in (False, True):
            if dark != getattr(app, '_shot_dark', False): app.toggle_theme(); app._shot_dark = dark
            for w, h, tag in ((1100, 800, "breit"), (760, 800, "schmal")):
                app._project_dashboard_window.destroy() if getattr(app, "_project_dashboard_window", None) and app._project_dashboard_window.winfo_exists() else None
                snap(f"projektuebersicht_{lang}_{'dunkel' if dark else 'hell'}_{tag}", w, h)
    root.destroy()
print("ok", sorted(p.name for p in OUT.glob("*.png")))
