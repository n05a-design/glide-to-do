# SPDX-License-Identifier: MPL-2.0
"""Prüfstufe eines Laufs von python-app.yml: ``grund`` oder ``voll``.

- Entwicklungsprüfung: Pushes auf ``claude/**`` und ``codex/**`` bekommen die
  Grundstufe. Auf ``entwicklung`` folgt die Vollprüfung für Linux und Windows,
  außer derselbe Stand ist bereits nachgewiesen (siehe unten).
- Pull Requests nach entwicklung prüfen den Merge-Stand mit der Grundstufe.
- Integrationsprüfung: Ein Pull Request nach ``main`` läuft immer voll, auch
  wenn frühere Nachweise vorliegen. Nur ein Entwurf bleibt bei der Grundstufe;
  sein Merge-Tor ist deshalb rot, bis „Ready for review“ neu startet.
- Releaseprüfung: manueller Start auf ``main``, immer voll und frisch.

``grund`` auf Pushes setzt genau einen dieser Belege voraus:

1. ``main`` oder ``entwicklung``: Der Merge-Commit hat denselben Git-Tree wie
   der gemergte Head, dieser enthielt die Basis vollständig, und sein
   Pull-Request-Lauf hat das Merge-Tor bestanden.
2. ``entwicklung``: Für genau diesen Commit ist ein Pull Request nach ``main``
   offen und kein Entwurf. Dessen Vollmatrix prüft denselben Stand.
3. ``entwicklung``: Alle Prüfeingaben von Linux, Windows und Windows-Paket sind
   gleich einem höchstens 14 Tage alten grünen Vollmatrixlauf auf
   ``entwicklung`` oder ``main`` (Regeln: pruefeingaben.py).

Im Zweifel voll: Jeder andere Branch, jeder Lesefehler und jeder unbekannte
Zustand ergibt ``voll``. Das Merge-Tor für ``main`` wertet diese Stufe nicht
als Entschuldigung: Übersprungene Pflichtjobs bleiben im Pull Request rot.

Nur Standardbibliothek; liest über die GitHub-API, schreibt nichts.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
import subprocess
import sys

import pruefeingaben

GRUND, VOLL = "grund", "voll"
TOR_PR = "Merge-Tor (Vollmatrix)"
TOR_VOLL = "Vollmatrix-Nachweis (ohne Merge-Freigabe)"
ARBEITSBRANCHES = ("refs/heads/claude/", "refs/heads/codex/")
MAIN, ENTWICKLUNG = "refs/heads/main", "refs/heads/entwicklung"
VERGLEICHSJOBS = ("integrationssuiten-linux", "vollpruefung-windows", "paket-windows")
GUELTIG = timedelta(days=14)
FEHLER = (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError)


class Git:
    """Lesende Git-Abfragen; unbekannte Objekte ergeben einen leeren Wert."""

    def __init__(self, wurzel=pruefeingaben.WURZEL):
        self.wurzel = wurzel

    def _lauf(self, *args):
        return subprocess.run(["git", *args], cwd=self.wurzel, capture_output=True, text=True, timeout=120)

    def tree(self, commit: str) -> str:
        ergebnis = self._lauf("rev-parse", "--verify", "--quiet", commit + "^{tree}")
        return ergebnis.stdout.strip() if ergebnis.returncode == 0 else ""

    def eltern(self, commit: str) -> list[str]:
        ergebnis = self._lauf("rev-list", "--parents", "-n", "1", commit)
        return ergebnis.stdout.split()[1:] if ergebnis.returncode == 0 else []

    def enthaelt(self, neu: str, alt: str) -> bool:
        return self._lauf("merge-base", "--is-ancestor", alt, neu).returncode == 0

    def abdruecke(self, commit: str) -> tuple[str, ...]:
        eintraege = pruefeingaben.git_tree(commit, self.wurzel)
        return tuple(pruefeingaben.fingerabdruck(job, eintraege) for job in VERGLEICHSJOBS)


def tor_gruen(lauf: dict, name: str, repo: str, hole) -> bool:
    """Der Lauf stammt aus diesem Repository und sein Sammeljob ``name`` ist grün.

    Der Sammeljob wird erst nach allen Pflichtjobs grün. Der Lauf selbst darf noch
    laufen: Auto-Merge greift, bevor der Schattenbetrieb als letzter Job endet.
    """
    if (lauf.get("conclusion") not in (None, "success")
            or str(lauf.get("path", "")).split("@")[0] != pruefeingaben.WORKFLOW
            or (lauf.get("head_repository") or {}).get("full_name") != repo):
        return False
    jobs = hole(f"/repos/{repo}/actions/runs/{lauf['id']}/jobs?per_page=100").get("jobs", [])
    return any(job.get("name") == name and job.get("conclusion") == "success" for job in jobs)


def gemergter_pr(sha: str, repo: str, hole, git) -> str:
    """URL des Pull-Request-Laufs, der genau den Tree dieses Merge-Commits geprüft hat."""
    eltern = git.eltern(sha)
    if len(eltern) != 2:
        return ""
    basis, head = eltern
    if not git.tree(sha) or git.tree(sha) != git.tree(head) or not git.enthaelt(head, basis):
        return ""
    laeufe = hole(f"/repos/{repo}/actions/workflows/python-app.yml/runs"
                  f"?event=pull_request&head_sha={head}&per_page=50").get("workflow_runs", [])
    for lauf in laeufe:
        if lauf.get("event") == "pull_request" and lauf.get("head_sha") == head and tor_gruen(lauf, TOR_PR, repo, hole):
            return lauf.get("html_url", "") or str(lauf["id"])
    return ""


def offener_pr(sha: str, repo: str, hole) -> str:
    besitzer = repo.split("/")[0]
    for pr in hole(f"/repos/{repo}/pulls?state=open&base=main&head={besitzer}:entwicklung&per_page=10"):
        if pr.get("draft") is False and pr["head"]["sha"] == sha and pr["base"]["ref"] == "main":
            return pr.get("html_url", "") or f"#{pr['number']}"
    return ""


def gleiche_eingaben(sha: str, repo: str, hole, git, jetzt: datetime) -> str:
    """URL eines grünen Vollmatrixlaufs mit denselben Prüfeingaben."""
    eigene = git.abdruecke(sha)
    for branch in ("entwicklung", "main"):
        laeufe = hole(f"/repos/{repo}/actions/workflows/python-app.yml/runs"
                      f"?branch={branch}&status=success&per_page=30").get("workflow_runs", [])
        for lauf in laeufe:
            if (lauf.get("event") not in ("push", "workflow_dispatch")
                    or jetzt - datetime.fromisoformat(lauf["created_at"].replace("Z", "+00:00")) > GUELTIG
                    or not git.tree(lauf["head_sha"]) or git.abdruecke(lauf["head_sha"]) != eigene):
                continue
            if tor_gruen(lauf, TOR_VOLL, repo, hole):
                return lauf.get("html_url", "") or str(lauf["id"])
    return ""


def bestimme(ereignis: str, ref: str, sha: str, entwurf: bool, repo: str, hole, git,
             jetzt: datetime | None = None, *, basis: str = "") -> tuple[str, str]:
    """(Stufe, Begründung)."""
    if ereignis == "pull_request":
        if basis == "entwicklung":
            return GRUND, "Pull Request nach entwicklung: Grundstufe auf dem Merge-Stand"
        return (GRUND, "Entwurf: Vollmatrix startet mit „Ready for review“") if entwurf else (VOLL, "Pull Request nach main")
    if ereignis != "push":
        return VOLL, f"Ereignis {ereignis or 'leer'}"
    if ref.startswith(ARBEITSBRANCHES):
        return GRUND, "Arbeitsbranch: Vollprüfung folgt auf entwicklung"
    if ref not in (MAIN, ENTWICKLUNG):
        return VOLL, f"keine Sonderregel für {ref or 'leer'}"
    try:
        beleg = gemergter_pr(sha, repo, hole, git)
        if beleg:
            return GRUND, f"Tree gleich dem geprüften Pull Request: {beleg}"
        if ref == ENTWICKLUNG:
            beleg = offener_pr(sha, repo, hole)
            if beleg:
                return GRUND, f"offener Pull Request prüft diesen Commit: {beleg}"
            beleg = gleiche_eingaben(sha, repo, hole, git, jetzt or datetime.now(timezone.utc))
            if beleg:
                return GRUND, f"Prüfeingaben unverändert seit {beleg}"
    except FEHLER as fehler:
        return VOLL, f"Nachweis nicht lesbar ({type(fehler).__name__})"
    return VOLL, "kein Nachweis für diesen Stand"


def main() -> int:
    stufe, grund = bestimme(
        os.environ.get("GITHUB_EVENT_NAME", ""), os.environ.get("GITHUB_REF", ""), os.environ.get("GITHUB_SHA", ""),
        os.environ.get("GLIDE_PR_ENTWURF", "") == "true", os.environ.get("GITHUB_REPOSITORY", ""),
        pruefeingaben.api, Git(), basis=os.environ.get("GITHUB_BASE_REF", ""))
    print(json.dumps({"stufe": stufe, "grund": grund}, ensure_ascii=False))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as datei:
            datei.write(f"stufe={stufe}\n")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as datei:
            datei.write(f"## Prüfstufe: {stufe}\n\n{grund}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
