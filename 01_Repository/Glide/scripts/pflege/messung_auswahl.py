# SPDX-License-Identifier: MPL-2.0
"""WA-62: Laufzeit von Mehrfachauswahl und gemeinsamer Einplanung messen.

Synthetischer Bestand in einem temporären Datenordner (nie echte Daten). Je
Auswahlgröße in Liste und Tabelle: Auswahlleiste abgleichen, gemeinsam für
morgen einplanen (eine Transaktion, Speichern inklusive), Rücknahme und
Wiederherstellung. Warmlauf verworfen, danach Median und p95.

    python3 -B scripts/pflege/messung_auswahl.py --json <Datei> [--items 5000] [--timeout 900]

`--timeout` begrenzt die Laufzeit: danach gibt faulthandler die Stapel aller Threads aus und
beendet den Prozess (Diagnose statt stillem Hängen).
"""
import argparse
import faulthandler
from datetime import date, timedelta
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import platform
import statistics
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parents[2]


def verteilung(werte):
    werte = sorted(werte)
    return {"median_ms": round(statistics.median(werte), 2),
            "p95_ms": round(werte[min(len(werte) - 1, int(len(werte) * 0.95))], 2),
            "stichproben_ms": [round(w, 2) for w in werte]}


def gemessen(funktion):
    start = time.perf_counter()
    funktion()
    return (time.perf_counter() - start) * 1000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app", type=Path, default=REPO / "src/glide/app.pyw")
    parser.add_argument("--json", type=Path, required=True)
    parser.add_argument("--items", type=int, default=5000)
    parser.add_argument("--rounds", type=int, default=7)
    parser.add_argument("--timeout", type=int, default=900, help="Höchstlaufzeit in Sekunden (0 = unbegrenzt)")
    args = parser.parse_args()
    if args.timeout > 0:
        faulthandler.dump_traceback_later(args.timeout, exit=True)
    sys.path.insert(0, str(args.app.parent))
    with tempfile.TemporaryDirectory(prefix="glide-messung-auswahl-") as ordner:
        os.environ["GLIDE_DATA_DIR"] = ordner
        os.environ["GLIDE_TEST_MODE"] = "1"
        loader = importlib.machinery.SourceFileLoader("glide_messung_auswahl", str(args.app))
        mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
        sys.modules[loader.name] = mod
        loader.exec_module(mod)
        root = mod.tk.Tk()
        root.geometry("1280x840+20+20")
        fehler = []
        root.report_callback_exception = lambda *exc: fehler.append(repr(exc[1]))
        app = mod.ListApp(root)
        app.show_error = app.show_warning = lambda *a, **k: fehler.append(repr(a))
        app.show_undo_toast = lambda *a, **k: None
        try:
            liste = app.new_list_object("Messung", [app.new_item(f"Aufgabe {i}") for i in range(args.items)])
            app.lists.append(liste)
            app.save_items()
            app.set_active_list(liste["id"])
            root.update()
            morgen = (date.today() + timedelta(days=1)).isoformat()
            ergebnisse = {}
            for ansicht in ("list", "table"):
                (app.open_list_view if ansicht == "list" else app.set_table_view)()
                root.update()
                zeilen = [iid for iid in app.tree.get_children("") if app.find_item(iid)]
                for groesse in sorted({min(n, len(zeilen)) for n in (10, 100, 1000, len(zeilen))}):
                    auswahl = zeilen[:groesse]
                    messwerte = {"auswahlleiste": [], "einplanen": [], "rueckgaengig": [], "wiederholen": []}
                    for runde in range(args.rounds + 1):
                        app.tree.selection_set(auswahl)
                        werte = {
                            "auswahlleiste": gemessen(app.sync_selection_bar),
                            "einplanen": gemessen(lambda: app.apply_quick_plan(auswahl, morgen, toast=False)),
                            "rueckgaengig": gemessen(app.undo_last_change),
                            "wiederholen": gemessen(app.redo_last_change),
                        }
                        app.undo_last_change()
                        root.update()
                        if runde:
                            for schluessel, wert in werte.items():
                                messwerte[schluessel].append(wert)
                    ergebnisse[f"{ansicht}:{groesse}"] = {k: verteilung(v) for k, v in messwerte.items()}
                    print(ansicht, groesse, {k: v["median_ms"] for k, v in ergebnisse[f"{ansicht}:{groesse}"].items()},
                          flush=True)
            bericht = {
                "werkzeug": "messung_auswahl.py", "app_version": mod.APP_VERSION, "punkte": args.items,
                "runden_warm": args.rounds,
                "umgebung": {"python": platform.python_version(), "tk": str(root.tk.call("info", "patchlevel")),
                             "plattform": platform.platform()},
                "messungen": ergebnisse, "callbackfehler": fehler,
            }
            args.json.parent.mkdir(parents=True, exist_ok=True)
            args.json.write_text(json.dumps(bericht, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            if fehler:
                print("Callbackfehler:", fehler)
                return 1
            return 0
        finally:
            try:
                app.cancel_pending_callbacks()
                app.release_data_lock()
            except Exception:
                pass
            try:
                root.destroy()
            except Exception:
                pass


if __name__ == "__main__":
    sys.exit(main())
