# SPDX-License-Identifier: MPL-2.0
"""Fingerabdruck der Prüfeingaben je Job, vorerst nur im Schattenbetrieb.

Für jeden teuren Job der Vollmatrix wird aus dem Git-Tree ein Fingerabdruck
aller Dateien gebildet, die sein Ergebnis beeinflussen können. War derselbe
Fingerabdruck schon in einem früheren Pull-Request-Lauf grün, wäre der Job
verzichtbar. Im Schattenbetrieb läuft er trotzdem; dieses Skript vergleicht
nur und berichtet. Das Merge-Tor wertet das Ergebnis nicht aus.

Grundsatz „im Zweifel voll“: Aufgezählt wird, was NICHT zählt. Jeder
unbekannte Pfad gehört damit zu den Eingaben.

Nachweise sind Artefakte namens ``nachweis-<job>-<fingerabdruck>``. Es gelten
nur solche aus abgeschlossenen Pull-Request-Läufen dieses Repositorys, nie aus
Forks, Pushes oder dem eigenen Lauf. Sie verfallen nach 14 Tagen.

Nur Standardbibliothek; liest über die Actions-API (``actions: read``).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import merge_tor

GLIDE = "01_Repository/Glide/"
WURZEL = Path(__file__).resolve().parents[2]
WORKFLOW = ".github/workflows/python-app.yml"

# Dokumente und Grafiken, die keine Prüfsuite liest. Die immer laufende
# Grundstufe prüft Dokumentation, Links und Ablage weiterhin.
NEUTRAL = (
    r"00_Arbeitsvorbereitung/.*",
    r"(AGENTS|CLAUDE|CODE_OF_CONDUCT|SUPPORT|(CONTRIBUTING|README|SECURITY)(\.de)?)\.md",
    r"\.github/(ISSUE_TEMPLATE/.*|PULL_REQUEST_TEMPLATE\.md|copilot-instructions\.md)",
    GLIDE + r"docs/.*\.md",
    GLIDE + r"(AGENTS|README|SECURITY)\.md",
    GLIDE + r"assets/(README\.md|marketing/.*)",
    r"20_Grafik_Master/.*",
)
# Ausnahmen davon: Diese Dateien lesen Integrationssuiten.
DOCH_EINGABE = (
    GLIDE + r"docs/decisions/PRODUCT_IDENTITY\.md",
    r"20_Grafik_Master/01_Logo/svg/.*",
)
# Zusätzlich ohne Einfluss auf die Paketjobs: Suiten, die sie nicht ausführen.
NEUTRAL_PAKET = (
    GLIDE + r"tests/(unit|fixtures|qa-[^/]+)/.*",
    GLIDE + r"tests/(integration|tools)/test_[^/]+\.py",
    GLIDE + r"CHANGELOG\.md",
    r"(05_Probelisten_Testdaten|07_Python-Versionen)/.*",
)
MAC_TESTS = tuple(GLIDE + rf"tests/integration/test_{name}\.py"
                  for name in ("settings_view", "background_shutdown", "app_host_sigterm", "startwege"))
WINDOWS_TESTS = (GLIDE + r"tests/tools/test_paket_windows_isolation\.py",)

# Job -> (neutrale Muster, Ausnahmen)
REGELN = {
    "integrationssuiten-linux": (NEUTRAL, DOCH_EINGABE),
    "vollpruefung-windows": (NEUTRAL, DOCH_EINGABE),
    "paket-windows": (NEUTRAL + NEUTRAL_PAKET, WINDOWS_TESTS),
    "paket-macos": (NEUTRAL + NEUTRAL_PAKET, MAC_TESTS),
}


def ist_eingabe(job: str, pfad: str) -> bool:
    neutral, ausnahmen = REGELN[job]
    return (any(re.fullmatch(muster, pfad) for muster in ausnahmen)
            or not any(re.fullmatch(muster, pfad) for muster in neutral))


def git_tree(ref: str = "HEAD", wurzel: Path = WURZEL) -> list[tuple[str, str]]:
    """(Pfad, „Modus Typ Objekt“) aller Dateien; -z erhält Umlaute in Pfaden."""
    roh = subprocess.run(["git", "ls-tree", "-r", "-z", "--full-tree", ref], cwd=wurzel,
                         check=True, capture_output=True).stdout.decode("utf-8", "surrogateescape")
    return [(pfad, kopf) for kopf, pfad in (zeile.split("\t", 1) for zeile in roh.split("\0") if zeile)]


def fingerabdruck(job: str, eintraege) -> str:
    summe = hashlib.sha256(job.encode() + b"\0")
    for pfad, kopf in sorted(eintraege):
        if ist_eingabe(job, pfad):
            summe.update(f"{kopf}\t{pfad}\0".encode("utf-8", "surrogateescape"))
    return summe.hexdigest()


def artefaktname(job: str, abdruck: str) -> str:
    return f"nachweis-{job}-{abdruck}"


def suche_nachweis(job: str, abdruck: str, repo: str, eigener_lauf: str, hole) -> dict | None:
    """Jüngster gültiger Nachweis oder None. ``hole(pfad)`` liefert API-JSON."""
    name = artefaktname(job, abdruck)
    antwort = hole(f"/repos/{repo}/actions/artifacts?per_page=100&name={urllib.parse.quote(name)}")
    for artefakt in antwort.get("artifacts", []):
        herkunft = artefakt.get("workflow_run") or {}
        if (artefakt.get("name") != name or artefakt.get("expired") is not False or not herkunft.get("id")
                or str(herkunft["id"]) == str(eigener_lauf) or not herkunft.get("repository_id")
                or herkunft.get("head_repository_id") != herkunft["repository_id"]):
            continue
        lauf = hole(f"/repos/{repo}/actions/runs/{herkunft['id']}")
        if (lauf.get("event") == "pull_request" and lauf.get("status") == "completed"
                and str(lauf.get("path", "")).split("@")[0] == WORKFLOW):
            return {"id": lauf["id"], "url": lauf.get("html_url", "")}
    return None


def ergebnis(job: str, needs: dict) -> str:
    """Tatsächliches Ergebnis; die Kette der Mac-Versuche zählt als ein Job."""
    if job == merge_tor.MAC_JOB:
        gruen, _ = merge_tor.bewerte_mac(needs, "pull_request")
        if gruen:
            return "success"
        werte = [str((needs.get(name) or {}).get("result") or "leer") for name in (job,) + merge_tor.MAC_FOLGEVERSUCHE]
        return next((wert for wert in werte if wert not in ("skipped", merge_tor.OHNE_RUNNER)), merge_tor.OHNE_RUNNER)
    return str((needs.get(job) or {}).get("result") or "leer")


def urteil(nachweis, tatsaechlich: str) -> str:
    if nachweis is None:
        return "wäre gelaufen"
    if tatsaechlich == "success":
        return "wäre entfallen, Ergebnis bestätigt"
    if tatsaechlich == "failure":
        return "FALSCHE AUSLASSUNG: wäre entfallen, ist aber rot"
    return "wäre entfallen, hier ohne Vergleichsergebnis"


def api(pfad: str) -> dict:
    anfrage = urllib.request.Request(os.environ.get("GITHUB_API_URL", "https://api.github.com") + pfad, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(anfrage, timeout=30) as antwort:
        return json.load(antwort)


def schatten(needs: dict, eintraege, repo: str, eigener_lauf: str, hole) -> tuple[list, dict]:
    """(Berichtszeilen, neue Nachweise {Job: Artefaktname})."""
    zeilen, neu = [], {}
    for job in REGELN:
        abdruck = fingerabdruck(job, eintraege)
        try:
            nachweis = suche_nachweis(job, abdruck, repo, eigener_lauf, hole)
            hinweis = ""
        except (OSError, ValueError, KeyError) as fehler:  # URLError ist ein OSError
            nachweis, hinweis = None, f" (Nachweis nicht lesbar: {type(fehler).__name__})"
        tatsaechlich = ergebnis(job, needs)
        zeilen.append((job, abdruck, nachweis, tatsaechlich, urteil(nachweis, tatsaechlich) + hinweis))
        if tatsaechlich == "success":
            neu[job] = artefaktname(job, abdruck)
    return zeilen, neu


def main() -> int:
    needs = json.loads(os.environ["NEEDS_JSON"])
    zeilen, neu = schatten(needs, git_tree(), os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_RUN_ID"], api)
    text = ["## Schattenbetrieb der Prüfeingaben", "",
            "Nur Anzeige: Alle Jobs sind gelaufen, das Merge-Tor wertet diesen Bericht nicht aus.", "",
            "| Job | Fingerabdruck | Früherer Nachweis | Ergebnis | Urteil |", "| --- | --- | --- | --- | --- |"]
    for job, abdruck, nachweis, tatsaechlich, wertung in zeilen:
        verweis = f"[{nachweis['id']}]({nachweis['url']})" if nachweis else "keiner"
        text.append(f"| {job} | `{abdruck[:12]}` | {verweis} | {tatsaechlich} | {wertung} |")
    bericht = "\n".join(text) + "\n"
    print(bericht)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as datei:
            datei.write(bericht)
    ordner = Path(os.environ["RUNNER_TEMP"]) / "nachweise"
    ordner.mkdir(exist_ok=True)
    for job, name in neu.items():
        (ordner / f"{job}.json").write_text(json.dumps(
            {"job": job, "artefakt": name, "commit": os.environ.get("GITHUB_SHA", ""),
             "lauf": os.environ["GITHUB_RUN_ID"]}, indent=2) + "\n", encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as datei:
            datei.writelines(f"{job}={name}\n" for job, name in neu.items())
    falsch = [zeile[0] for zeile in zeilen if zeile[4].startswith("FALSCHE AUSLASSUNG")]
    for job in falsch:
        print(f"::error::Schattenbetrieb: {job} wäre entfallen, ist in diesem Lauf aber rot")
    return 1 if falsch else 0


if __name__ == "__main__":
    sys.exit(main())
