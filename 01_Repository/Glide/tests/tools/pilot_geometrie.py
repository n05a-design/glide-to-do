#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""M3.3: reproduzierbare Geometrie- und Bildbelege der Schnellerfassung.

Kein Test. Öffnet die produktive Schnellerfassung mit synthetischen Daten in
einer isolierten Ablage (GLIDE_DATA_DIR) und schreibt je Bedingung eine
JSON-Messung (Widget-Geometrien relativ zum Dialog, Textachsen, Abstände) und
optional eine PNG-Aufnahme (macOS `screencapture`, braucht Bildschirmrecht).

    python3 tests/tools/pilot_geometrie.py --out <ordner> [--bild] [--zustaende]

`--zustaende` misst zusätzlich (M3.3-Ergänzung) Fokusreihenfolge und Fokusanzeige,
lange Beschriftungen, mehrzeilige Hinweise, Fehler- und Bestätigungszustand sowie
die Erreichbarkeit aller Bedienelemente beim Verkleinern und Vergrößern des
Fensters; Ergebnis `zustaende.json` und Bilder `zustand-*.png`.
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


def sichtbar_im_bereich(dialog, widget):
    """Liegt `widget` vollständig im Sichtfenster des Bildlaufbereichs (oder braucht keinen)?"""
    cv = bildlauf_canvas(dialog)
    if cv is None or not str(widget).startswith(str(cv) + "."):
        return True
    top, bottom = cv.winfo_rooty(), cv.winfo_rooty() + cv.winfo_height()
    return widget.winfo_rooty() >= top - 1 and widget.winfo_rooty() + widget.winfo_height() <= bottom + 1


def bildlauf_canvas(dialog):
    for w in dialog.winfo_children():
        if w.winfo_class() == "Frame" and str(w.pack_info().get("expand")) in ("1", "True"):
            for c in w.winfo_children():
                if c.winfo_class() == "Canvas":
                    return c
    return None


def zustaende(args, out):
    """Zustandsnachweise der Schnellerfassung (siehe Modulkopf)."""
    ergebnis = {"hinweis": "Synthetische Daten; Fokusreihenfolge über tk_focusNext (wie die Tab-Taste)."}
    with tempfile.TemporaryDirectory(prefix="glide-pilot-") as daten:
        os.environ["GLIDE_DATA_DIR"] = daten
        mod = lade_app()
        import i18n
        root = mod.tk.Tk()
        app = mod.ListApp(root)
        if args.skalierung != 1.0:
            root.tk.call("tk", "scaling", float(root.tk.call("tk", "scaling")) * args.skalierung)
        ergebnis["meta"] = {"system": platform.platform(), "python": sys.version.split()[0],
                            "tk": root.tk.call("info", "patchlevel"), "skalierung": float(root.tk.call("tk", "scaling")),
                            "faktor": args.skalierung}
        i18n.set_language("de")
        root.geometry("1280x900+20+40")
        app.settings["ui_font_size"] = "mittel"
        app.apply_ui_font()
        app.set_design("light", apply_now=False)
        app.apply_theme()
        idle(root)

        def bild(dialog, name):
            if args.bild and platform.system() == "Darwin":
                rect = f"{dialog.winfo_rootx()},{dialog.winfo_rooty()},{dialog.winfo_width()},{dialog.winfo_height()}"
                subprocess.run(["screencapture", "-x", "-R", rect, str(out / f"zustand-{name}.png")], check=False)

        def lauf(dialog):
            dialog.geometry("+60+60")
            idle(dialog)
            z = ergebnis["zustaende"] = {}
            # 1) Fokusreihenfolge und Erreichbarkeit
            stationen, seen = [], set()
            w = dialog.focus_get() or dialog
            for _ in range(24):
                w = w.tk_focusNext()
                if w is None or str(w) in seen:
                    break
                seen.add(str(w))
                if not w.winfo_ismapped():
                    continue
                w.focus_set()
                idle(dialog)
                cv = bildlauf_canvas(dialog)
                name = w.winfo_class()
                try:
                    name += ":" + str(w.cget("text"))[:20]
                except Exception:
                    pass
                stationen.append({"widget": name, "im_sichtbereich": sichtbar_im_bereich(dialog, w)})
                if len(stationen) == 2:
                    bild(dialog, "fokus-feld")
            z["fokusreihenfolge"] = stationen
            # 2) lange Beschriftungen und mehrzeilige Hinweise
            ents = [x for x in widgets(dialog) if x.winfo_class() == "Entry" and x.winfo_ismapped()]
            ents[0].delete(0, "end")
            ents[0].insert(0, "Sehr lange Aufgabenbezeichnung " * 6 + " morgen 14:30 !hoch #Projekt")
            ents[1].delete(0, "end")
            ents[1].insert(0, "übermorgen um 9 Uhr")
            idle(dialog)
            labs = [x for x in widgets(dialog) if x.winfo_class() == "Label" and x.winfo_ismapped() and str(x.cget("text"))]
            z["lange_texte"] = [{"text": str(x.cget("text"))[:36], "b": x.winfo_width(), "h": x.winfo_height(),
                                 "req_h": x.winfo_reqheight(), "abgeschnitten": x.winfo_height() < x.winfo_reqheight()} for x in labs]
            bild(dialog, "lange-texte")
            # 3) Fehlerzustand: ungültige Fälligkeit
            ents[1].delete(0, "end")
            ents[1].insert(0, "kein Datum ???")
            idle(dialog)
            labs = [x for x in widgets(dialog) if x.winfo_class() == "Label" and x.winfo_ismapped() and str(x.cget("text"))]
            z["fehlerzustand"] = [{"text": str(x.cget("text"))[:48], "fg": str(x.cget("fg")), "sichtbar": sichtbar_im_bereich(dialog, x)} for x in labs
                                  if "Datum" in str(x.cget("text")) or "Fälligkeit" in str(x.cget("text"))]
            bild(dialog, "fehler")
            # 4) Verkleinern und Vergrößern: alle Elemente erreichbar?
            folge = []
            for groesse in ("620x560", "500x400", "620x560", "900x700"):
                dialog.geometry(groesse + "+60+60")
                idle(dialog, 12)
                cv = bildlauf_canvas(dialog)
                if cv is not None:
                    cv.yview_moveto(1.0)
                    idle(dialog, 12)
                unterstes = max((x for x in widgets(dialog) if x.winfo_ismapped() and str(x).startswith(str(cv) + ".") and not x.winfo_children()),
                                key=lambda x: x.winfo_rooty() + x.winfo_height(), default=None) if cv is not None else None
                folge.append({"groesse": groesse, "dialog": [dialog.winfo_width(), dialog.winfo_height()],
                              "bildlauf_noetig": bool(cv is not None and cv.yview() != (0.0, 1.0)),
                              "unterstes_erreichbar": bool(unterstes is None or sichtbar_im_bereich(dialog, unterstes)),
                              "unterstes": None if unterstes is None else [unterstes.winfo_class(), unterstes.winfo_rooty() + unterstes.winfo_height(),
                                                                          cv.winfo_rooty() + cv.winfo_height()]})
                if groesse == "500x400":
                    bild(dialog, "klein-500x400-unten")
                    cv.yview_moveto(0.0)
                    idle(dialog)
                    bild(dialog, "klein-500x400-oben")
            z["groessenwechsel"] = folge
            dialog.destroy()

        original = app.run_modal
        app.run_modal = lauf
        app.show_quick_capture()
        app.run_modal = original
        root.destroy()
    (out / "zustaende.json").write_text(json.dumps(ergebnis, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Zustände gespeichert:", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--bild", action="store_true")
    ap.add_argument("--zustaende", action="store_true")
    ap.add_argument("--skalierung", type=float, default=1.0,
                    help="Faktor auf `tk scaling` (nur mit --zustaende): simuliert 150 %% = 1.5 und 200 %% = 2.0 der Schriftgröße; Abstände in Pixeln bleiben, wie unter Windows")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if args.zustaende:
        return zustaende(args, out)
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
