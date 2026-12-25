#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""M3.4.2 und M3.4.2b: Aktionsleisten der Dialoge und komplexen Masken bleiben erreichbar.

Misst alle Dialoge und Masken mit `tests/tools/dialog_messung.py` in natürlicher Größe und
in der Mindestgröße. Kein Bedienelement darf verschwinden oder über den Rand
seines Elternrahmens ragen, keine Beschriftung gekürzt stehen. Bei genügend
Bildschirmhöhe zusätzlich mit 150 % (beide Sprachen) und 200 %.

Auf kleinen Bildschirmen zählt auch die Lage: Windows meldet Glide bei Full HD
1280 × 720 (150 %) und 960 × 540 (200 %). Das Hauptfenster ist dort höher als
der Bildschirm; jeder Dialog muss trotzdem über der Taskleiste enden. Auf dem
kleinsten Bildschirm kommt die sehr große Schrift hinzu.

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
# Begründete Ausnahmen der komplexen Masken (M3.4.2b): Maske, Befundart, Textanfang des Befunds.
AUSNAHMEN = (
    # Die Punktmaske hält Titelfeld (ein- oder mehrzeilig) und leere Zusatzbereiche bereit, ohne sie anzuordnen.
    ("punkt_neu", "weg", "nicht angeordnet: Frame:"),
    ("punkt_langtext", "weg", "nicht angeordnet: Entry:"),
    ("punkt_content", "weg", "nicht angeordnet: Frame:"),
    # Pixel-Werkstatt: Die Zeichenfläche hat Vorrang. Die Statuszeile endet am Rand, statt beim Zeichnen die Höhe
    # zu wechseln; das unterste Werkzeug bleibt bei 500 px Höhe über seine Taste erreichbar.
    ("pixelsymbol", "text", "Label:"),
    ("pixelsymbol", "weg", "Canvas:⬚"),
)
# Die Bento-Tabelle verkleinert alle Spalten gleichmäßig; bei großer Schrift kürzt sie Köpfe und Werte.
# Das ist eine Aufgabe der Bento-Komponente (M3.4.3). Mit normaler Schrift bleibt die Übersicht geprüft.
NUR_NORMALE_SCHRIFT = {"projektuebersicht"}
# 960 × 540 gibt es auf dem Mac nicht; Menüleiste und Dock lassen dort zu wenig Höhe.
KLEINE_SCHIRME = ("1280x720",) if sys.platform == "darwin" else ("1280x720", "960x540")


def messen(ordner, skalierung, app, schirm=None, sprache="de", schrift="mittel", masken=False):
    ziel = Path(ordner) / f"s{int(skalierung * 100)}-{schirm}-{sprache}-{schrift}-{masken}"
    befehl = [sys.executable, "-B", str(WURZEL / "tests/tools/dialog_messung.py"), "--out", str(ziel),
              "--skalierung", str(skalierung), "--sprache", sprache, "--schrift", schrift]
    if schirm:
        befehl += ["--bildschirm", schirm]
    if masken:
        befehl.append("--masken")
    if app:
        befehl += ["--app", app]
    lauf = subprocess.run(befehl, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    if lauf.returncode:
        raise SystemExit(lauf.stdout[-2000:] + lauf.stderr[-3000:])
    return json.loads((ziel / "messung.json").read_text(encoding="utf-8"))


def ohne_ausnahmen(name, art, liste):
    anfaenge = tuple(anfang for maske, befundart, anfang in AUSNAHMEN if (maske, befundart) == (name, art))
    return [befund for befund in liste
            if not (anfaenge and (befund if isinstance(befund, str) else befund[0]).startswith(anfaenge))]


def befunde(messung, lage_pruefen=False, grosse_schrift=False):
    ergebnis = []
    for name, werte in messung.items():
        if werte["fehler"]:
            ergebnis.append(f"{name}: {werte['fehler'][-1][-300:]}")
        if "natuerlich" not in werte:
            ergebnis.append(f"{name}: nicht gemessen")
        ueberstand = werte.get("natuerlich", {}).get("schirm")
        if lage_pruefen and ueberstand:
            ergebnis.append(f"{name}, {werte['natuerlich']['groesse']}: ragt {ueberstand} px über die nutzbare Fläche")
        if name in AUSGENOMMEN or grosse_schrift and name in NUR_NORMALE_SCHRIFT:
            continue
        for lage in ("natuerlich", "klein"):
            for art in ("weg", "rand", "text"):
                offen = ohne_ausnahmen(name, art, werte.get(lage, {}).get(art, ()))
                if offen:
                    ergebnis.append(f"{name}, {lage} {werte[lage]['groesse']}: {art} {offen}")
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
        laeufe = [(1.0, None, "de", "mittel")]
        if hoch:
            laeufe += [(1.5, None, "de", "mittel"), (1.5, None, "en", "mittel"), (2.0, None, "de", "mittel")]
        laeufe += [(1.0, schirm, "de", "mittel") for schirm in KLEINE_SCHIRME]
        laeufe += [(1.0, KLEINE_SCHIRME[-1], "de", "sehr_gross")]
        for skalierung, schirm, sprache, schrift in laeufe:
            titel = f"auf {schirm}, Schrift {schrift}" if schirm else f"bei {int(skalierung * 100)} %, {sprache}"
            for masken, art in ((False, "Dialoge"), (True, "Masken")):
                messung = messen(ordner, skalierung, args.app, schirm, sprache, schrift, masken)
                liste = befunde(messung, schirm is not None, skalierung > 1 or schrift != "mittel")
                rot += len(liste)
                print(f"{'ROT' if liste else 'OK '} {len(messung)} {art} {titel}", *liste, sep="\n    ", flush=True)
    if sys.platform == "win32":
        rot += monitor_pruefen()
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
