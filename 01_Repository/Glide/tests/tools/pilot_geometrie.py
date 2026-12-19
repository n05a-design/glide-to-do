#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""M3.3: reproduzierbare Geometrie- und Bildbelege der Schnellerfassung.

Kein Test. Öffnet die produktive Schnellerfassung mit synthetischen Daten in
einer isolierten Ablage (GLIDE_DATA_DIR) und schreibt je Bedingung eine
JSON-Messung (Widget-Geometrien relativ zum Dialog, Textachsen, Abstände) und
optional eine PNG-Aufnahme (macOS `screencapture`, braucht Bildschirmrecht).

    python3 tests/tools/pilot_geometrie.py --out <ordner> [--bild]
"""
import argparse
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[2]
BEDINGUNGEN = [
    # Name, Sprache, Design, Schriftstufe, Fenster
    ("de-hell-mittel-gross", "de", "hell", "mittel", "1280x900"),
    ("de-dunkel-mittel-gross", "de", "dunkel", "mittel", "1280x900"),
    ("en-hell-mittel-gross", "en", "hell", "mittel", "1280x900"),
    ("en-dunkel-mittel-gross", "en", "dunkel", "mittel", "1280x900"),
    ("de-hell-gross-gross", "de", "hell", "gross", "1280x900"),
    ("de-hell-mittel-klein", "de", "hell", "mittel", "760x560"),
]


def lade_app():
    os.environ["GLIDE_TEST_MODE"] = "1"
    loader = importlib.machinery.SourceFileLoader("glide_pilot_app", str(REPO / "src/glide/app.pyw"))
    sys.path.insert(0, str(REPO / "src/glide"))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(mod)
    return mod


def idle(root, n=4):
    for _ in range(n):
        root.update_idletasks()
        root.update()


def widgets(dialog):
    result, stack = [], [dialog]
    while stack:
        w = stack.pop()
        result.append(w)
        stack.extend(reversed(w.winfo_children()))
    return result


def messung(app, dialog, mod):
    idle(dialog)
    ox, oy = dialog.winfo_rootx(), dialog.winfo_rooty()
    zeilen = []
    for w in widgets(dialog):
        if not w.winfo_ismapped() or w is dialog:
            continue
        text = ""
        try:
            text = str(w.cget("text"))[:40]
        except Exception:
            pass
        zeilen.append({
            "klasse": w.winfo_class(), "text": text,
            "x": w.winfo_rootx() - ox, "y": w.winfo_rooty() - oy,
            "b": w.winfo_width(), "h": w.winfo_height(),
        })
    return {
        "dialog": {"b": dialog.winfo_width(), "h": dialog.winfo_height()},
        "skalierung": float(dialog.tk.call("tk", "scaling")),
        "widgets": zeilen,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--bild", action="store_true")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    with tempfile.TemporaryDirectory(prefix="glide-pilot-") as daten:
        os.environ["GLIDE_DATA_DIR"] = daten
        mod = lade_app()
        import i18n
        root = mod.tk.Tk()
        app = mod.ListApp(root)
        meta = {"commit": commit, "system": platform.platform(), "python": sys.version.split()[0],
                "tk": root.tk.call("info", "patchlevel"), "daten": "synthetisch (leere Ablage)"}
        for name, sprache, design, stufe, fenster in BEDINGUNGEN:
            i18n.set_language(sprache)
            root.geometry(fenster + "+20+40")
            app.settings["ui_font_size"] = stufe
            app.apply_ui_font()
            app.set_design("dark" if design == "dunkel" else "light", apply_now=False)
            app.apply_theme()
            idle(root)
            ergebnis = {}

            def messen(dialog, _app=app, _name=name, _mod=mod, _ergebnis=ergebnis):
                dialog.geometry("620x560+60+60" if _name.endswith("klein") else "+60+60")
                idle(dialog)
                _ergebnis["m"] = messung(_app, dialog, _mod)
                if args.bild and platform.system() == "Darwin":
                    rect = f"{dialog.winfo_rootx()},{dialog.winfo_rooty()},{dialog.winfo_width()},{dialog.winfo_height()}"
                    subprocess.run(["screencapture", "-x", "-R", rect, str(out / f"{_name}.png")], check=False)
                dialog.destroy()

            original = app.run_modal
            app.run_modal = messen
            app.show_quick_capture()
            app.run_modal = original
            daten_m = ergebnis["m"]
            daten_m["bedingung"] = {"name": name, "sprache": sprache, "design": design, "schrift": stufe, "fenster": fenster}
            daten_m["meta"] = meta
            (out / f"{name}.json").write_text(json.dumps(daten_m, ensure_ascii=False, indent=1), encoding="utf-8")
            idle(root)
        root.destroy()
    print("Messung gespeichert:", out)


if __name__ == "__main__":
    main()
