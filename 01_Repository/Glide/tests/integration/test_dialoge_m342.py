#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""M3.4.2: Aktionsleisten der Verwaltungs-, Austausch- und Informationsdialoge bleiben erreichbar.

Misst alle Dialoge mit `tests/tools/dialog_messung.py` in natürlicher Größe und
in der Mindestgröße. Kein Bedienelement darf verschwinden oder über den Rand
seines Elternrahmens ragen. Bei genügend Bildschirmhöhe zusätzlich mit 150 %.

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


def messen(ordner, skalierung, app):
    ziel = Path(ordner) / f"s{int(skalierung * 100)}"
    befehl = [sys.executable, "-B", str(WURZEL / "tests/tools/dialog_messung.py"), "--out", str(ziel),
              "--skalierung", str(skalierung)]
    if app:
        befehl += ["--app", app]
    lauf = subprocess.run(befehl, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    if lauf.returncode:
        raise SystemExit(lauf.stdout[-2000:] + lauf.stderr[-3000:])
    return json.loads((ziel / "messung.json").read_text(encoding="utf-8"))


def befunde(messung):
    ergebnis = []
    for name, werte in messung.items():
        if werte["fehler"]:
            ergebnis.append(f"{name}: {werte['fehler'][-1][-300:]}")
        if "natuerlich" not in werte:
            ergebnis.append(f"{name}: nicht gemessen")
        if name in AUSGENOMMEN:
            continue
        for lage in ("natuerlich", "klein"):
            for art in ("weg", "rand"):
                if werte.get(lage, {}).get(art):
                    ergebnis.append(f"{name}, {lage} {werte[lage]['groesse']}: {art} {werte[lage][art]}")
    return ergebnis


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
        for skalierung in (1.0, 1.5) if hoch else (1.0,):
            messung = messen(ordner, skalierung, args.app)
            liste = befunde(messung)
            rot += len(liste)
            print(f"{'ROT' if liste else 'OK '} {len(messung)} Dialoge bei {int(skalierung * 100)} %", *liste, sep="\n    ")
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
