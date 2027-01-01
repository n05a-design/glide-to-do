# SPDX-License-Identifier: MPL-2.0
"""Mac-Werkzeug: Schrittauswahl aus dem echten Workflow, Schutz der Ablage, Ausführung."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mac_qualifizierung as mq  # noqa: E402

TEXT = (Path(__file__).resolve().parents[2] / mq.WORKFLOW).read_text(encoding="utf-8")


class Plan(unittest.TestCase):
    def setUp(self):
        self.umgebung, self.schritte = mq.lies_workflow(TEXT)

    def plan(self, stufe, runtime=True, python311="/py311"):
        return mq.plane(self.schritte, stufe, runtime, python311)

    def test_every_step_of_the_workflow_is_read(self):
        self.assertEqual(len(self.schritte), TEXT.partition("\n    steps:\n")[2].count("\n      - ") + 1)
        self.assertEqual(sum(bool(s["run"]) for s in self.schritte), TEXT.count("        run: |"))
        self.assertIn("MAC_PYTHON_PKG_URL", self.umgebung)

    def test_package_stage_covers_every_unconditional_command(self):
        erwartet = [s["name"] for s in self.schritte if s["run"] and not s["if"] and mq.INSTALLER not in s["run"]]
        self.assertEqual([s["name"] for s in self.plan("paket", runtime=False)[0]][1:], erwartet)

    def test_stages_grow_and_quick_builds_no_package(self):
        namen = [{s["name"] for s in self.plan(stufe)[0]} for stufe in mq.STUFEN]
        self.assertTrue(namen[0] < namen[1] < namen[2])
        self.assertFalse(any("glide-macos-bau" in s["run"] for s in self.plan("schnell")[0]))

    def test_no_stage_installs_or_changes_the_display(self):
        for stufe in mq.STUFEN:
            for runtime in (True, False):
                text = "\n".join(s["run"] for s in self.plan(stufe, runtime)[0])
                for verboten in ("sudo", "macos_desktop.py", "hole_runtimequellen.py", "${{", "$RUNNER_TEMP/tk91-"):
                    self.assertNotIn(verboten, text)
        self.assertIn("pruefen.py", "\n".join(s["run"] for s in self.plan("voll")[0]))

    def test_langzeit_requires_explicit_dispatch(self):
        [probe] = [s for s in self.schritte if "nachtest == 'langzeit'" in s["if"] and s["run"]]
        for stufe in mq.STUFEN:
            self.assertNotIn(probe["name"], [s["name"] for s in self.plan(stufe)[0]])
        with self.assertRaises(mq.Bedienfehler):
            mq.plane([dict(probe, **{"if": "inputs.unbekannt"})], "voll", False, "/py311")

    def test_commands_stay_valid_shell(self):
        for stufe in mq.STUFEN:
            for schritt in self.plan(stufe, False, "")[0]:
                lauf = subprocess.run(["bash", "-n", "-c", schritt["run"]], capture_output=True, text=True)
                self.assertEqual(lauf.returncode, 0, schritt["name"] + lauf.stderr)

    def test_own_runtime_is_active_only_after_the_original_runtime_was_checked(self):
        for runtime in (True, False):
            befehle = [s["run"] for s in self.plan("paket", runtime)[0]]
            aktiv = next(i for i, b in enumerate(befehle) if "PYTHONPATH=" in b)
            original = next(i for i, b in enumerate(befehle) if "validate_runtime" in b)
            self.assertLess(original, aktiv)

    def test_folders_of_the_skipped_installer_step_exist_before_use(self):
        ordner = '"$RUNNER_TEMP/glide-macos-runtime"'
        installer = next(s["run"] for s in self.schritte if mq.INSTALLER in s["run"])
        self.assertIn(f"mkdir {ordner}\n", installer)
        for stufe in mq.STUFEN:
            plan = self.plan(stufe)[0]
            self.assertEqual(plan[0]["run"], f"mkdir {ordner}\n")
            self.assertTrue(any("glide-macos-runtime/" in s["run"] for s in plan[1:]))

    def test_installer_without_known_folder_fails_closed(self):
        with self.assertRaises(mq.Bedienfehler):
            mq.plane([{"name": "x", "if": "", "run": "sudo installer -pkg x\n", "env": {}, "minuten": 0}], "paket", True, "")

    def test_missing_python_311_is_reported(self):
        plan, abweichungen = self.plan("schnell", python311="")
        self.assertNotIn("PYTHON_311", "\n".join(s["run"] for s in plan))
        self.assertTrue(any("3.11" in text for text in abweichungen))

    def test_unknown_expression_or_condition_fails_closed(self):
        for feld, wert in (("run", "echo ${{ secrets.X }}\n"), ("if", "github.ref == 'x'")):
            neu = dict(self.schritte[-3], **{"run": "true\n", "if": "", feld: wert})
            with self.assertRaises(mq.Bedienfehler):
                mq.plane([neu], "paket", True, "")


class Ausfuehrung(unittest.TestCase):
    def test_target_must_be_new_and_outside_onedrive_and_worktrees(self):
        with tempfile.TemporaryDirectory() as ordner:
            basis = Path(ordner)
            (basis / "repo/.git").mkdir(parents=True)
            for ziel in (basis, basis / "OneDrive-Test/x", basis / "repo/x"):
                with self.assertRaises(mq.Bedienfehler):
                    mq.pruefe_ziel(ziel)
            mq.pruefe_ziel(basis / "neu")

    @unittest.skipIf(os.name == "nt", "Das Werkzeug läuft nur auf macOS; bash fehlt hier")
    def test_steps_share_environment_and_stop_at_first_failure(self):
        with tempfile.TemporaryDirectory() as ordner:
            basis = Path(ordner)
            schritt = lambda name, run: {"name": name, "run": run, "env": {}, "minuten": 1}
            plan = [schritt("a", 'echo "WERT=x=1" >> "$GITHUB_ENV"\n'), schritt("b", 'test "$WERT" = x=1\n'),
                    schritt("c", "false | true\ntrue\n"), schritt("d", "true\n")]
            umgebung = {"PATH": os.environ["PATH"], "GITHUB_ENV": str(basis / "env")}
            ergebnis = mq.fuehre_aus(plan, umgebung, basis, basis / "protokolle")
        self.assertEqual([(s["name"], bool(s["exitcode"])) for s in ergebnis], [("a", False), ("b", False), ("c", True)])


if __name__ == "__main__":
    unittest.main()
