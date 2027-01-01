# SPDX-License-Identifier: MPL-2.0
"""G4 (T435): Geschlossene Dialoge der echten App geben ihr Fenster frei.

Ein Schreib-Trace ohne `trace_remove` hält über seinen Callback den ganzen
Dialog fest. Je Dialog wird viermal geöffnet und geschlossen; danach darf keine
Weak-Referenz auf Fenster oder Suchfeld leben und kein Tcl-Kommando übrig sein.
Der erste Durchgang zählt nicht, er füllt nur einmalige Zwischenspeicher.
Die Symbolauswahl behält bewusst das zuletzt benutzte Fensterobjekt.

Künstliche Daten; `--app` wählt den Quellstand (rot auf `e2d08d43`).
"""
import argparse
import gc
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import time
import tkinter as tk
import weakref

REPO = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument("--app", type=Path, default=REPO / "src/glide/app.pyw")
args = parser.parse_args()
sys.path.insert(0, str(args.app.parent))
sys.dont_write_bytecode = True
RUNDEN = 4


def nachkommen(widget):
    yield widget
    for kind in widget.winfo_children():
        yield from nachkommen(kind)


def fenster(root):
    return {str(w): w for w in root.winfo_children() if isinstance(w, tk.Toplevel)}


def messen(root, suchfeld, oeffnen):
    """(geöffnet, gehaltene Fenster, gehaltene Suchfelder, übrige Tcl-Kommandos)."""
    refs, felder, basis = [], [], None
    for runde in range(RUNDEN + 1):
        vorher = set(fenster(root))
        offen = [True]

        def schliessen():
            neu = [w for name, w in fenster(root).items() if name not in vorher]
            if not neu:
                root.after(50, schliessen)
                return
            for top in neu:
                if runde:
                    refs.append(weakref.ref(top))
                    felder.extend(weakref.ref(w) for w in nachkommen(top) if isinstance(w, suchfeld))
                top.destroy()
            offen[0] = False

        root.after(300, schliessen)
        oeffnen()
        ende = time.monotonic() + 20
        while offen[0]:
            assert time.monotonic() < ende, "Dialog öffnete sich nicht"
            root.update()
            time.sleep(0.01)
        # Ausstehende after-Aufträge des Dialogs dürfen noch ablaufen.
        ende = time.monotonic() + 0.5
        while time.monotonic() < ende:
            root.update()
            time.sleep(0.01)
        gc.collect()
        if not runde:
            basis = len(root.tk.splitlist(root.tk.call("info", "commands")))
    gc.collect()
    kommandos = len(root.tk.splitlist(root.tk.call("info", "commands"))) - basis
    return len(refs), sum(r() is not None for r in refs), sum(r() is not None for r in felder), kommandos


with tempfile.TemporaryDirectory(prefix="glide-dialogfreigabe-", ignore_cleanup_errors=True) as ordner:
    os.environ["GLIDE_DATA_DIR"] = ordner
    loader = importlib.machinery.SourceFileLoader("glide_dialogfreigabe", str(args.app))
    modul = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(modul)
    from glide_shell.controls import SearchField

    root = tk.Tk()
    root.geometry("1100x760")
    app = modul.ListApp(root)
    for _ in range(5):
        root.update()

    fehler = []
    for name, oeffnen, erlaubt in (
        ("Komponenten-Galerie", app.show_component_gallery, 0),
        ("Prompt-Bibliothek", app.show_prompt_library, 0),
        ("Dokumentenbibliothek", app.show_document_library, 0),
        ("Symbolauswahl", app.choose_symbol, 1),
    ):
        anzahl, gehalten, felder, kommandos = messen(root, SearchField, oeffnen)
        print(f"{name}: {anzahl} geöffnet, {gehalten} Fenster und {felder} Suchfelder gehalten, "
              f"{kommandos} Tcl-Kommandos übrig", flush=True)
        if anzahl < RUNDEN or gehalten > erlaubt or felder > erlaubt or kommandos > 0:
            fehler.append(name)
    root.destroy()
    assert not fehler, "Nicht freigegeben: " + ", ".join(fehler)
    print("T435 BESTANDEN (Tk " + str(tk.Tcl().call("info", "patchlevel")) + ")")
