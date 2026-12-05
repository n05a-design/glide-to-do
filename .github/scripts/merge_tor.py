# SPDX-License-Identifier: MPL-2.0
"""Merge-Tor der Vollmatrix: ein Sammeljob als künftiger Pflichtcheck.

Liegt bewusst unter ``.github/scripts`` (CI-Infrastruktur, nicht Glide-Produkt
oder Glide-Systemregister). Der Job ``merge-tor`` in
``.github/workflows/python-app.yml`` führt zuerst ``test_merge_tor.py`` aus und
bewertet erst danach. Er hängt von allen
Pflichtjobs desselben Laufs ab und ruft dieses Skript mit ``toJSON(needs)``
auf. Grün wird er nur, wenn jeder Pflichtjob tatsächlich gelaufen und
erfolgreich ist. ``failure``, ``cancelled`` und jedes nicht ausdrücklich
erwartete ``skipped`` lassen ihn fehlschlagen, ebenso ein fehlender oder ein
zusätzlicher, hier nicht erfasster Eintrag in ``needs``.

Warum ein eigener Sammeljob: GitHub wertet einen übersprungenen Pflichtcheck
als erfüllt. Nur ein Job, der selbst mit ``if: always()`` läuft und die
Ergebnisse seiner Abhängigkeiten auswertet, kann ``skipped`` als Fehler
behandeln. Das Ruleset benennt dann genau diesen einen Check.

Nur Standardbibliothek; keine Netzwerkzugriffe, keine Geheimnisse.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Pflichtjobs der Vollmatrix in der Reihenfolge des Workflows.
PFLICHTJOBS = (
    "grundstufe",
    "windows-powershell-bootstrap",
    "integrationssuiten-linux",
    "vollpruefung-windows",
    "paket-windows",
    "paket-macos",
)

# Erwartete Auslassungen je Ereignis. Auf Pushes baut macos-paket.yml über
# seinen eigenen Push-Trigger (main, codex/**, Pfadfilter); der Vollmatrixlauf
# ruft den Mac-Bau deshalb nur für Pull Requests und manuelle Volläufe auf.
ERWARTET_UEBERSPRUNGEN = {
    "push": frozenset({"paket-macos"}),
    "pull_request": frozenset(),
    "workflow_dispatch": frozenset(),
}

VOLLMODI = ("", "voll")


def bewerte(needs: dict, ereignis: str, bereich: str = "") -> tuple[bool, list[tuple[str, str, str]]]:
    """Gibt (grün, Zeilen) zurück; Zeile = (Job, Ergebnis, Bewertung)."""
    zeilen: list[tuple[str, str, str]] = []
    if ereignis not in ERWARTET_UEBERSPRUNGEN:
        return False, [("(Ereignis)", ereignis or "leer", "nicht vorgesehen")]
    if ereignis == "workflow_dispatch" and bereich not in VOLLMODI:
        return False, [("(Bereich)", bereich, "kein Vollmatrixlauf")]
    erlaubt_skip = ERWARTET_UEBERSPRUNGEN[ereignis]
    gruen = True
    for job in PFLICHTJOBS:
        eintrag = needs.get(job)
        if not isinstance(eintrag, dict):
            zeilen.append((job, "fehlt", "Pflichtjob nicht in needs"))
            gruen = False
            continue
        ergebnis = str(eintrag.get("result") or "leer")
        if ergebnis == "success":
            zeilen.append((job, ergebnis, "ok"))
        elif ergebnis == "skipped" and job in erlaubt_skip:
            zeilen.append((job, ergebnis, f"erwartet bei {ereignis}"))
        else:
            grund = "unerwartet übersprungen" if ergebnis == "skipped" else "nicht erfolgreich"
            zeilen.append((job, ergebnis, grund))
            gruen = False
    for job in sorted(set(needs) - set(PFLICHTJOBS)):
        zeilen.append((job, str((needs.get(job) or {}).get("result") or "leer"), "nicht im Merge-Tor erfasst"))
        gruen = False
    return gruen, zeilen


def zusammenfassung(gruen: bool, zeilen, kontext: dict) -> str:
    teile = ["## Merge-Tor (Vollmatrix)", ""]
    for name, wert in kontext.items():
        if wert:
            teile.append(f"- {name}: `{wert}`")
    teile += ["", "| Job | Ergebnis | Bewertung |", "| --- | --- | --- |"]
    teile += [f"| {job} | {ergebnis} | {bewertung} |" for job, ergebnis, bewertung in zeilen]
    teile += ["", "**Ergebnis: grün**" if gruen else "**Ergebnis: rot** (kein Merge)", ""]
    return "\n".join(teile)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--needs", help="JSON von toJSON(needs); Vorgabe: Umgebungsvariable NEEDS_JSON")
    parser.add_argument("--ereignis", default=os.environ.get("GITHUB_EVENT_NAME", ""))
    parser.add_argument("--bereich", default=os.environ.get("GLIDE_BEREICH", ""))
    args = parser.parse_args(argv)
    roh = args.needs if args.needs is not None else os.environ.get("NEEDS_JSON", "")
    try:
        needs = json.loads(roh)
    except json.JSONDecodeError as fehler:
        print(f"::error::needs ist kein JSON: {fehler}")
        return 1
    if not isinstance(needs, dict):
        print("::error::needs ist kein Objekt")
        return 1
    gruen, zeilen = bewerte(needs, args.ereignis, args.bereich)
    kontext = {
        "Ereignis": args.ereignis,
        "Bereich": args.bereich,
        "Geprüfter Commit (github.sha)": os.environ.get("GITHUB_SHA", ""),
        "PR-Head": os.environ.get("GLIDE_PR_HEAD_SHA", ""),
    }
    text = zusammenfassung(gruen, zeilen, kontext)
    print(text)
    ziel = os.environ.get("GITHUB_STEP_SUMMARY")
    if ziel:
        with Path(ziel).open("a", encoding="utf-8") as datei:
            datei.write(text + "\n")
    for job, ergebnis, bewertung in zeilen:
        if bewertung not in ("ok",) and not bewertung.startswith("erwartet"):
            print(f"::error::Merge-Tor: {job} = {ergebnis} ({bewertung})")
    return 0 if gruen else 1


if __name__ == "__main__":
    sys.exit(main())
