# SPDX-License-Identifier: MPL-2.0
"""Prüfstufen: Wann genügt die Grundstufe, und wann bleibt es bei der Vollmatrix?"""
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge_tor  # noqa: E402
import pruefstufe  # noqa: E402

WORKFLOWS = Path(__file__).resolve().parents[1] / "workflows"
REPO = "eigen/glide"
JETZT = datetime(2026, 12, 25, 12, tzinfo=timezone.utc)


class GitAttrappe:
    def __init__(self, trees, eltern=None, abdruecke=None, vorfahren=()):
        self.trees, self._eltern, self._abdruecke = trees, eltern or {}, abdruecke or {}
        self.vorfahren = set(vorfahren)

    def tree(self, commit):
        return self.trees.get(commit, "")

    def eltern(self, commit):
        return self._eltern.get(commit, [])

    def enthaelt(self, neu, alt):
        return (neu, alt) in self.vorfahren

    def abdruecke(self, commit):
        return self._abdruecke.get(commit, (commit,))


def lauf(nummer, **abweichend):
    daten = {"id": nummer, "event": "push", "status": "completed", "conclusion": "success", "head_sha": "alt",
             "path": ".github/workflows/python-app.yml", "created_at": "2026-12-24T12:00:00Z",
             "head_repository": {"full_name": REPO}, "html_url": f"https://lauf/{nummer}"}
    daten.update(abweichend)
    return daten


def api(laeufe=(), prs=(), jobs=None):
    def hole(pfad):
        if "/jobs" in pfad:
            nummer = int(pfad.split("/runs/", 1)[1].split("/", 1)[0])
            name, ergebnis = (jobs or {}).get(nummer, (pruefstufe.TOR_VOLL, "success"))
            return {"jobs": [{"name": name, "conclusion": ergebnis}]}
        if "/pulls?" in pfad:
            return list(prs)
        # Wie GitHub: Filter aus der Adresse anwenden.
        treffer = [l for l in laeufe if "event=pull_request" not in pfad or l["event"] == "pull_request"]
        return {"workflow_runs": [l for l in treffer if "branch=main" not in pfad]}
    return hole


def gesperrt(pfad):
    raise AssertionError("kein Netzzugriff erwartet: " + pfad)


def stufe(ereignis="push", ref=pruefstufe.ENTWICKLUNG, hole=gesperrt, git=None, entwurf=False, sha="neu"):
    return pruefstufe.bestimme(ereignis, ref, sha, entwurf, REPO, hole, git or GitAttrappe({"neu": "t1"}), JETZT)[0]


class Stufen(unittest.TestCase):
    def test_entwicklungs_pr_ist_grundstufe(self):
        for entwurf in (True, False):
            stufe, _ = pruefstufe.bestimme("pull_request", "refs/pull/1/merge", "neu", entwurf,
                                          REPO, gesperrt, None, basis="entwicklung")
            self.assertEqual(stufe, "grund")

    def test_pull_request_and_manual_run_are_always_full_without_lookup(self):
        self.assertEqual(stufe("pull_request", "refs/pull/1/merge"), "voll")
        self.assertEqual(stufe("workflow_dispatch", pruefstufe.MAIN), "voll")
        self.assertEqual(stufe("schedule", pruefstufe.MAIN), "voll")
        self.assertEqual(stufe("pull_request", "refs/pull/1/merge", entwurf=True), "grund")

    def test_work_branches_use_base_stage_and_unknown_branches_run_full(self):
        for ref in ("refs/heads/claude/a", "refs/heads/codex/b"):
            self.assertEqual(stufe(ref=ref), "grund")
        for ref in ("refs/heads/dependabot/pip/x", "refs/heads/claudette", "refs/tags/v1", ""):
            self.assertEqual(stufe(ref=ref), "voll", ref)

    def test_api_failure_runs_full(self):
        def kaputt(pfad):
            raise OSError("offline")
        git = GitAttrappe({"neu": "t", "kopf": "t"}, {"neu": ["basis", "kopf"]}, vorfahren={("kopf", "basis")})
        self.assertEqual(stufe(ref=pruefstufe.MAIN, hole=kaputt, git=git), "voll")
        self.assertEqual(stufe(hole=kaputt), "voll")
        self.assertEqual(stufe(hole=lambda pfad: {"message": "Unsinn"}), "voll")


class NachDemMerge(unittest.TestCase):
    def pruefe(self, erwartet, ref=pruefstufe.MAIN, trees=None, eltern=("basis", "kopf"),
               vorfahren=(("kopf", "basis"),), job=(pruefstufe.TOR_PR, "success"), **lauf_abweichend):
        git = GitAttrappe(trees or {"neu": "t", "kopf": "t"}, {"neu": list(eltern)}, vorfahren=vorfahren)
        daten = {"event": "pull_request", "head_sha": "kopf", **lauf_abweichend}
        self.assertEqual(stufe(ref=ref, git=git, hole=api([lauf(7, **daten)], jobs={7: job})), erwartet)

    def test_same_tree_as_qualified_pull_request_needs_only_base_stage(self):
        self.pruefe("grund")
        self.pruefe("grund", ref=pruefstufe.ENTWICKLUNG)

    def test_every_deviation_runs_full(self):
        self.pruefe("voll", trees={"neu": "t", "kopf": "anders"})
        self.pruefe("voll", trees={"x": "t"})
        self.pruefe("voll", vorfahren=())
        self.pruefe("voll", eltern=("basis",))
        self.pruefe("voll", head_sha="fremd")
        self.pruefe("voll", conclusion="failure")
        self.pruefe("voll", status="in_progress", conclusion=None, job=(pruefstufe.TOR_PR, None))
        self.pruefe("voll", event="push")
        self.pruefe("voll", path=".github/workflows/anders.yml")
        self.pruefe("voll", head_repository={"full_name": "fork/glide"})
        self.pruefe("voll", head_repository=None)

    def test_auto_merge_starts_main_before_the_pull_request_run_ends(self):
        """PR 300: Auto-Merge griff 3 s nach dem grünen Tor, der PR-Lauf endete erst 17 s
        später. Main fand deshalb keinen Nachweis und prüfte denselben Tree noch einmal voll."""
        self.pruefe("grund", status="in_progress", conclusion=None)

    def test_only_the_green_gate_of_the_pull_request_counts(self):
        """Ein grüner Entwurfs- oder Push-Lauf ist kein Nachweis (vgl. PR 278)."""
        self.pruefe("voll", job=(pruefstufe.TOR_VOLL, "success"))
        self.pruefe("voll", job=(pruefstufe.TOR_PR, "failure"))

    def test_main_never_uses_fingerprints_or_open_pull_requests(self):
        git = GitAttrappe({"neu": "t1", "alt": "t2"}, abdruecke={"neu": ("g",), "alt": ("g",)})
        pr = {"draft": False, "head": {"sha": "neu"}, "base": {"ref": "main"}, "number": 1}
        self.assertEqual(stufe(ref=pruefstufe.MAIN, git=git, hole=api([lauf(1)], [pr])), "voll")


class Entwicklung(unittest.TestCase):
    def test_open_pull_request_for_exactly_this_commit_checks_it(self):
        def pr(**abweichend):
            return {"draft": False, "head": {"sha": "neu"}, "base": {"ref": "main"}, "number": 1, **abweichend}
        self.assertEqual(stufe(hole=api(prs=[pr()])), "grund")
        self.assertEqual(stufe(hole=api(prs=[pr(draft=True)])), "voll")
        self.assertEqual(stufe(hole=api(prs=[pr(head={"sha": "alt"})])), "voll")
        self.assertEqual(stufe(hole=api(prs=[pr(base={"ref": "entwicklung"})])), "voll")

    def test_unchanged_inputs_reuse_a_recent_green_full_run(self):
        git = GitAttrappe({"neu": "t1", "alt": "t2"}, abdruecke={"neu": ("g",), "alt": ("g",)})
        anders = GitAttrappe({"neu": "t1", "alt": "t2"})
        ohne_commit = GitAttrappe({"neu": "t1"}, abdruecke={"neu": ("g",), "alt": ("g",)})
        self.assertEqual(stufe(git=git, hole=api([lauf(1)])), "grund")
        self.assertEqual(stufe(git=git, hole=api([lauf(1, event="workflow_dispatch")])), "grund")
        self.assertEqual(stufe(git=anders, hole=api([lauf(1)])), "voll")
        self.assertEqual(stufe(git=ohne_commit, hole=api([lauf(1)])), "voll")
        self.assertEqual(stufe(git=git, hole=api([lauf(1, created_at="2026-12-10T12:00:00Z")])), "voll")
        self.assertEqual(stufe(git=git, hole=api([lauf(1, event="pull_request")])), "voll")
        self.assertEqual(stufe(git=git, hole=api([lauf(1, conclusion="failure")])), "voll")
        self.assertEqual(stufe(git=git, hole=api(
            [lauf(1)], jobs={1: ("Grundstufen-Nachweis (keine Vollmatrix)", "success")})), "voll")

    def test_real_git_documentation_reuses_and_code_does_not(self):
        with tempfile.TemporaryDirectory() as ordner:
            def git(*args):
                return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                                       "-c", "commit.gpgsign=false", *args],
                                      cwd=ordner, check=True, capture_output=True, text=True).stdout.strip()

            def commit(pfad, text):
                datei = Path(ordner) / pfad
                datei.parent.mkdir(parents=True, exist_ok=True)
                datei.write_text(text, encoding="utf-8")
                git("add", "-A")
                git("commit", "-q", "-m", "x")
                return git("rev-parse", "HEAD")
            git("init", "-q")
            code = commit("01_Repository/Glide/src/glide/app.pyw", "1")
            doku = commit("01_Repository/Glide/docs/07_QA_BERICHT.md", "Bericht")
            neu = commit("01_Repository/Glide/src/glide/app.pyw", "2")
            echt = pruefstufe.Git(Path(ordner))
            hole = api([lauf(1, head_sha=code)])
            self.assertEqual(stufe(sha=doku, git=echt, hole=hole), "grund")
            self.assertEqual(stufe(sha=neu, git=echt, hole=hole), "voll")
            self.assertEqual(echt.eltern(neu), [doku])
            self.assertTrue(echt.enthaelt(neu, code))
            self.assertEqual(echt.tree("0" * 40), "")


class Workflowbindung(unittest.TestCase):
    def setUp(self):
        self.app = (WORKFLOWS / "python-app.yml").read_text(encoding="utf-8")

    def job(self, name):
        return re.split(r"\n  [a-z0-9-]+:\n", self.app.split(f"\n  {name}:\n", 1)[1], maxsplit=1)[0]

    def test_full_jobs_skip_only_on_an_explicit_base_stage(self):
        for name in ("integrationssuiten-linux", "vollpruefung-windows", "paket-macos"):
            abschnitt = self.job(name)
            self.assertIn("    needs: [pruefstufe, grundstufe]\n", abschnitt)
            self.assertIn("needs.pruefstufe.outputs.stufe != 'grund'", abschnitt)
        self.assertNotIn("stufe == 'voll'", self.app)

    def test_stage_job_reads_only_and_gate_requires_it(self):
        abschnitt = self.job("pruefstufe")
        self.assertNotIn("write", abschnitt)
        self.assertIn("persist-credentials: false", abschnitt)
        self.assertIn("pruefstufe", merge_tor.PFLICHTJOBS)

    def test_ready_for_review_restarts_the_matrix_and_names_match(self):
        self.assertIn("types: [opened, synchronize, reopened, ready_for_review]", self.app)
        tor = self.job("merge-tor")
        self.assertIn(f"'{pruefstufe.TOR_PR}'", tor)
        self.assertIn(f"'{pruefstufe.TOR_VOLL}'", tor)
        self.assertIn(f'.name == "{pruefstufe.TOR_VOLL}"', (WORKFLOWS / "release.yml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
