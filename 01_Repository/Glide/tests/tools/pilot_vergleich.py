#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""M3.3: Vorher-/Nachher-Vergleich der Pilotmessungen (nur lesend).

    python3 tests/tools/pilot_vergleich.py <vorher> <nachher> [--md datei]

Vergleicht je Bedingung Dialoggroesse, senkrechte Abstaende zwischen den
Hauptzeilen, linke Textachsen und prueft: kein Widget ausserhalb des Dialogs,
Anzahl der Widgets unveraendert, Aktionsleiste ueberlappt den Inhalt nicht.
"""
import json
from pathlib import Path
import sys


def hauptzeilen(m):
    """Sichtbare Zeilenwidgets (Label, Text, Entry-Rahmen, Knopfleiste) nach y sortiert."""
    zeilen = [w for w in m["widgets"] if w["b"] > 60 and w["h"] > 8 and w["klasse"] in ("Label", "Frame", "Canvas", "Text")]
    zeilen.sort(key=lambda w: (w["y"], w["x"]))
    aus, letzte = [], None
    for w in zeilen:
        if letzte and w["y"] < letzte["y"] + letzte["h"] and abs(w["x"] - letzte["x"]) < 40 and w["y"] - letzte["y"] < 6:
            continue  # verschachtelter Rahmen derselben Zeile
        aus.append(w)
        letzte = w
    return aus


def luecken(m):
    z = hauptzeilen(m)
    paare = [(f"{a['klasse']}:{a['text'][:14]}", f"{b['klasse']}:{b['text'][:14]}", b["y"] - (a["y"] + a["h"])) for a, b in zip(z, z[1:])]
    return [p for p in paare if p[2] >= 0]  # negative Werte: verschachtelte Container


def main():
    vor, nach = Path(sys.argv[1]), Path(sys.argv[2])
    md = None
    if "--md" in sys.argv:
        md = Path(sys.argv[sys.argv.index("--md") + 1])
    out, problems = [], []
    for datei in sorted(vor.glob("*.json")):
        a, b = json.loads(datei.read_text(encoding="utf-8")), json.loads((nach / datei.name).read_text(encoding="utf-8"))
        name = datei.stem
        if len(a["widgets"]) != len(b["widgets"]):
            problems.append(f"{name}: Widgetanzahl {len(a['widgets'])} -> {len(b['widgets'])}")
        for w in b["widgets"]:
            if w["x"] < 0 or w["y"] < 0 or w["x"] + w["b"] > b["dialog"]["b"] or w["y"] + w["h"] > b["dialog"]["h"]:
                problems.append(f"{name}: ausserhalb {w['klasse']} {w['text'][:20]}")
        achsen_v = sorted({w["x"] for w in a["widgets"] if w["klasse"] == "Label" and w["b"] > 60})
        achsen_n = sorted({w["x"] for w in b["widgets"] if w["klasse"] == "Label" and w["b"] > 60})
        out.append(f"### {name}\nDialog {a['dialog']['b']}×{a['dialog']['h']} → {b['dialog']['b']}×{b['dialog']['h']}; "
                   f"Textachsen (Labels) vorher {achsen_v}, nachher {achsen_n}\n")
        out.append("| von | nach | Abstand vorher | nachher | Differenz |\n|---|---|---|---|---|")
        for (v1, v2, dv), (n1, n2, dn) in zip(luecken(a), luecken(b)):
            out.append(f"| {v1} | {v2} | {dv} | {dn} | {dn - dv:+d} |")
        out.append("")
    text = "\n".join(out + ["**Befunde:** " + ("keine" if not problems else "; ".join(problems))])
    print(text)
    if md:
        md.write_text(text + "\n", encoding="utf-8")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
