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

Mac-Paket: Teilt GitHub keinen Runner zu, meldet der Job ``abandoned``, ohne
etwas gebaut zu haben. Dann folgen im selben Lauf bis zu zwei weitere Versuche.
Grün zählt nur ein erfolgreicher Bau, vor dem ausschließlich ``abandoned``
stand. Drei Versuche ohne Runner bleiben rot.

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
    "pruefstufe",
    "grundstufe",
    "windows-powershell-bootstrap",
    "integrationssuiten-linux",
    "vollpruefung-windows",
    "paket-windows",
    "paket-macos",
)

# Folgeversuche des Mac-Pakets; sie starten nur nach „abandoned“ des vorigen.
MAC_JOB = "paket-macos"
MAC_FOLGEVERSUCHE = ("paket-macos-versuch-2", "paket-macos-versuch-3")
ALLE_JOBS = PFLICHTJOBS + MAC_FOLGEVERSUCHE
OHNE_RUNNER = "abandoned"

# Erwartete Auslassungen je Ereignis. Auf Pushes baut macos-paket.yml über
# seinen eigenen Push-Trigger (main, codex/**, Pfadfilter); der Vollmatrixlauf
# ruft den Mac-Bau deshalb nur für Pull Requests und manuelle Volläufe auf.
ERWARTET_UEBERSPRUNGEN = {
    "push": frozenset({"paket-macos"}),
    "pull_request": frozenset(),
    "workflow_dispatch": frozenset(),
}

# Meldet pruefstufe.py auf einem Push „grund“, entfallen auch diese Jobs. Für
# Pull Requests und manuelle Volläufe gilt das nie.
NUR_VOLLSTUFE = frozenset({"integrationssuiten-linux", "vollpruefung-windows", "paket-windows"})

VOLLMODI = ("", "voll")


def bewerte_mac(needs: dict, ereignis: str) -> tuple[bool, list[tuple[str, str, str]]]:
    """Bewertet die Kette der Mac-Versuche; jede Unstimmigkeit ist rot."""
    kette = (MAC_JOB,) + MAC_FOLGEVERSUCHE
    if any(not isinstance(needs.get(job), dict) for job in kette):
        return False, [(job, "fehlt", "Pflichtjob nicht in needs") if not isinstance(needs.get(job), dict)
                       else (job, str(needs[job].get("result") or "leer"), "Kette unvollständig") for job in kette]
    ergebnisse = [str(needs[job].get("result") or "leer") for job in kette]
    if MAC_JOB in ERWARTET_UEBERSPRUNGEN[ereignis] and set(ergebnisse) == {"skipped"}:
        return True, [(job, "skipped", f"erwartet bei {ereignis}") for job in kette]
    zeilen: list[tuple[str, str, str]] = []
    entschieden = gruen = False
    for job, ergebnis in zip(kette, ergebnisse):
        if entschieden:
            passt = ergebnis == "skipped"
            zeilen.append((job, ergebnis, "erwartet, kein Folgeversuch nötig" if passt else "unerwarteter Folgeversuch"))
            gruen = gruen and passt
        elif ergebnis == OHNE_RUNNER:
            zeilen.append((job, ergebnis, "kein Runner zugeteilt, Folgeversuch"))
        else:
            entschieden = True
            gruen = ergebnis == "success"
            grund = "unerwartet übersprungen" if ergebnis == "skipped" else "nicht erfolgreich"
            zeilen.append((job, ergebnis, "ok" if gruen else grund))
    if not entschieden:
        letzter = zeilen.pop()
        zeilen.append((letzter[0], letzter[1],
                       "Infrastruktur, kein Produktfehler: kein Runner in allen Versuchen, Mac-Job später neu starten"))
    return gruen, zeilen


def nur_grundstufe(needs: dict) -> bool:
    eintrag = needs.get("pruefstufe")
    return (isinstance(eintrag, dict) and eintrag.get("result") == "success"
            and (eintrag.get("outputs") or {}).get("stufe") == "grund")


def bewerte(needs: dict, ereignis: str, bereich: str = "") -> tuple[bool, list[tuple[str, str, str]]]:
    """Gibt (grün, Zeilen) zurück; Zeile = (Job, Ergebnis, Bewertung)."""
    zeilen: list[tuple[str, str, str]] = []
    if ereignis not in ERWARTET_UEBERSPRUNGEN:
        return False, [("(Ereignis)", ereignis or "leer", "nicht vorgesehen")]
    if ereignis == "workflow_dispatch" and bereich not in VOLLMODI:
        return False, [("(Bereich)", bereich, "kein Vollmatrixlauf")]
    erlaubt_skip = ERWARTET_UEBERSPRUNGEN[ereignis]
    if ereignis == "push" and nur_grundstufe(needs):
        erlaubt_skip = erlaubt_skip | NUR_VOLLSTUFE
    gruen = True
    for job in PFLICHTJOBS:
        if job == MAC_JOB:
            mac_gruen, mac_zeilen = bewerte_mac(needs, ereignis)
            zeilen += mac_zeilen
            gruen = gruen and mac_gruen
            continue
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
    for job in sorted(set(needs) - set(ALLE_JOBS)):
        zeilen.append((job, str((needs.get(job) or {}).get("result") or "leer"), "nicht im Merge-Tor erfasst"))
        gruen = False
    return gruen, zeilen


def zusammenfassung(gruen: bool, zeilen, kontext: dict, titel: str = "Merge-Tor (Vollmatrix)") -> str:
    teile = [f"## {titel}", ""]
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
    titel = "Merge-Tor (Vollmatrix)"
    if args.ereignis != "pull_request":
        titel = ("Grundstufen-Nachweis (keine Vollmatrix)" if args.ereignis == "push" and nur_grundstufe(needs)
                 else "Vollmatrix-Nachweis (ohne Merge-Freigabe)")
    text = zusammenfassung(gruen, zeilen, kontext, titel)
    print(text)
    ziel = os.environ.get("GITHUB_STEP_SUMMARY")
    if ziel:
        with Path(ziel).open("a", encoding="utf-8") as datei:
            datei.write(text + "\n")
    for job, ergebnis, bewertung in zeilen:
        if bewertung.startswith("kein Runner zugeteilt"):
            print(f"::warning::Merge-Tor: {job} = {ergebnis} ({bewertung})")
        elif bewertung != "ok" and not bewertung.startswith("erwartet"):
            print(f"::error::Merge-Tor: {job} = {ergebnis} ({bewertung})")
    return 0 if gruen else 1


if __name__ == "__main__":
    sys.exit(main())
