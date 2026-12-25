#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""M3.4.2: Aktionsleisten der Verwaltungs-, Austausch- und Informationsdialoge bleiben erreichbar.

Misst alle Dialoge mit `tests/tools/dialog_messung.py` in natürlicher Größe und
in der Mindestgröße. Kein Bedienelement darf verschwinden oder über den Rand
seines Elternrahmens ragen. Bei genügend Bildschirmhöhe zusätzlich mit 150 %.

Auf kleinen Bildschirmen zählt auch die Lage: Windows meldet Glide bei Full HD
1280 × 720 (150 %) und 960 × 540 (200 %). Das Hauptfenster ist dort höher als
der Bildschirm; jeder Dialog muss trotzdem über der Taskleiste enden.

Aufruf: python3 -B tests/integration/test_dialoge_m342.py [--app PFAD]
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[2]
# Die Galerie zeigt absichtlich zu enge Musterflächen gemeinsamer Bausteine.
AUSGENOMMEN = {"galerie"}
# 960 × 540 gibt es auf dem Mac nicht; Menüleiste und Dock lassen dort zu wenig Höhe.
KLEINE_SCHIRME = ("1280x720",) if sys.platform == "darwin" else ("1280x720", "960x540")


def messen(ordner, skalierung, app, schirm=None):
    ziel = Path(ordner) / f"s{int(skalierung * 100)}-{schirm}"
    befehl = [sys.executable, "-B", str(WURZEL / "tests/tools/dialog_messung.py"), "--out", str(ziel),
              "--skalierung", str(skalierung)]
    if schirm:
        befehl += ["--bildschirm", schirm]
    if app:
        befehl += ["--app", app]
    lauf = subprocess.run(befehl, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    if lauf.returncode:
        raise SystemExit(lauf.stdout[-2000:] + lauf.stderr[-3000:])
    return json.loads((ziel / "messung.json").read_text(encoding="utf-8"))


def befunde(messung, lage_pruefen=False):
    ergebnis = []
    for name, werte in messung.items():
        if werte["fehler"]:
            ergebnis.append(f"{name}: {werte['fehler'][-1][-300:]}")
        if "natuerlich" not in werte:
            ergebnis.append(f"{name}: nicht gemessen")
        ueberstand = werte.get("natuerlich", {}).get("schirm")
        if lage_pruefen and ueberstand:
            ergebnis.append(f"{name}, {werte['natuerlich']['groesse']}: ragt {ueberstand} px über die nutzbare Fläche")
        if name in AUSGENOMMEN:
            continue
        for lage in ("natuerlich", "klein"):
            for art in ("weg", "rand"):
                if werte.get(lage, {}).get(art):
                    ergebnis.append(f"{name}, {lage} {werte[lage]['groesse']}: {art} {werte[lage][art]}")
    return ergebnis


def monitor_pruefen():
    """Windows nennt für das Hauptfenster eine Fläche innerhalb des Bildschirms; ohne sie griffe nur die Schätzung."""
    import tkinter
    sys.path[:0] = [str(WURZEL / "src/glide")]
    import form_dialog
    root = tkinter.Tk()
    root.geometry("300x200+0+0")
    root.update()
    flaeche, titel = form_dialog._windows_monitor(root) or ((0, 0, 0, 0), 0)
    gut = (0 < flaeche[2] <= root.winfo_screenwidth() and 0 < flaeche[3] <= root.winfo_screenheight()
           and 0 < titel <= form_dialog.MAX_TITLE_HEIGHT)
    root.destroy()
    print(f"{'OK ' if gut else 'ROT'} Arbeitsfläche laut Windows {flaeche}, Titelleiste {titel} px")
    return 0 if gut else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--app")
    args = parser.parse_args()
    import tkinter
    root = tkinter.Tk()
    root.withdraw()
    hoch = root.winfo_screenheight() >= 1000
    root.destroy()
    rot = 0
    with tempfile.TemporaryDirectory(prefix="glide-m342-") as ordner:
        laeufe = [(skalierung, None) for skalierung in ((1.0, 1.5) if hoch else (1.0,))]
        for skalierung, schirm in laeufe + [(1.0, schirm) for schirm in KLEINE_SCHIRME]:
            messung = messen(ordner, skalierung, args.app, schirm)
            liste = befunde(messung, lage_pruefen=schirm is not None)
            rot += len(liste)
            titel = f"auf {schirm}" if schirm else f"bei {int(skalierung * 100)} %"
            print(f"{'ROT' if liste else 'OK '} {len(messung)} Dialoge {titel}", *liste, sep="\n    ")
    if sys.platform == "win32":
        rot += monitor_pruefen()
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
