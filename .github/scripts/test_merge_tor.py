# SPDX-License-Identifier: MPL-2.0
"""Merge-Tor: Bewertungslogik und Bindung an die Vollmatrix in python-app.yml."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge_tor  # noqa: E402

WORKFLOWS = Path(__file__).resolve().parents[1] / "workflows"
SKRIPT = Path(merge_tor.__file__).resolve()


def job(source, name):
    """Abschnitt eines Jobs bis zum nächsten Job auf gleicher Einrückung."""
    body = source.split(f"\n  {name}:\n", 1)[1]
    return re.split(r"\n  [a-z0-9-]+:\n", body, maxsplit=1)[0]


def needs(**abweichend):
    daten = {name: {"result": "success", "outputs": {}} for name in merge_tor.PFLICHTJOBS}
    daten.update({name: {"result": "skipped", "outputs": {}} for name in merge_tor.MAC_FOLGEVERSUCHE})
    for name, ergebnis in abweichend.items():
        name = name.replace("_", "-")
        if ergebnis is None:
            daten.pop(name)
        else:
            daten[name] = {"result": ergebnis, "outputs": {}}
    return daten


class Bewertung(unittest.TestCase):
    def test_all_success_is_green_for_every_full_event(self):
        for ereignis in ("pull_request", "push", "workflow_dispatch"):
            gruen, _ = merge_tor.bewerte(needs(), ereignis, "voll" if ereignis == "workflow_dispatch" else "")
            self.assertTrue(gruen, ereignis)

    def test_failure_cancelled_and_unexpected_skip_fail_on_pull_request(self):
        for job_name in merge_tor.PFLICHTJOBS:
            for ergebnis in ("failure", "cancelled", "skipped", ""):
                with self.subTest(job=job_name, ergebnis=ergebnis):
                    gruen, zeilen = merge_tor.bewerte(needs(**{job_name: ergebnis}), "pull_request")
                    self.assertFalse(gruen)
                    self.assertIn(job_name, [z[0] for z in zeilen if z[2] != "ok"])

    def test_mac_skip_is_expected_only_on_push(self):
        self.assertTrue(merge_tor.bewerte(needs(paket_macos="skipped"), "push")[0])
        self.assertFalse(merge_tor.bewerte(needs(paket_macos="skipped"), "pull_request")[0])
        self.assertFalse(merge_tor.bewerte(needs(paket_macos="skipped"), "workflow_dispatch", "voll")[0])
        self.assertFalse(merge_tor.bewerte(needs(paket_macos="failure"), "push")[0])
        self.assertFalse(merge_tor.bewerte(needs(paket_windows="skipped"), "push")[0])

    def test_mac_retry_chain_accepts_only_success_after_unassigned_runners(self):
        faelle = {
            ("success", "skipped", "skipped"): True,
            ("abandoned", "success", "skipped"): True,
            ("abandoned", "abandoned", "success"): True,
            ("abandoned", "abandoned", "abandoned"): False,
            ("abandoned", "skipped", "skipped"): False,
            ("abandoned", "failure", "skipped"): False,
            ("abandoned", "cancelled", "skipped"): False,
            ("abandoned", "abandoned", "failure"): False,
            ("failure", "success", "skipped"): False,
            ("cancelled", "success", "skipped"): False,
            ("timed_out", "success", "skipped"): False,
            ("skipped", "success", "skipped"): False,
            ("success", "success", "skipped"): False,
            ("success", "failure", "skipped"): False,
            ("success", "skipped", "abandoned"): False,
        }
        for ereignis in ("pull_request", "workflow_dispatch", "push"):
            for (a, b, c), erwartet in faelle.items():
                with self.subTest(ereignis=ereignis, kette=(a, b, c)):
                    daten = needs(paket_macos=a, paket_macos_versuch_2=b, paket_macos_versuch_3=c)
                    self.assertEqual(merge_tor.bewerte(daten, ereignis)[0], erwartet)

    def test_base_stage_excuses_skips_only_on_push(self):
        daten = needs(**{name: "skipped" for name in merge_tor.NUR_VOLLSTUFE | {"paket-macos"}})
        self.assertFalse(merge_tor.bewerte(daten, "push")[0], "ohne gemeldete Stufe")
        daten["pruefstufe"]["outputs"] = {"stufe": "voll"}
        self.assertFalse(merge_tor.bewerte(daten, "push")[0])
        daten["pruefstufe"]["outputs"] = {"stufe": "grund"}
        self.assertTrue(merge_tor.bewerte(daten, "push")[0])
        self.assertFalse(merge_tor.bewerte(daten, "pull_request")[0])
        self.assertFalse(merge_tor.bewerte(daten, "workflow_dispatch", "voll")[0])
        for name in ("grundstufe", "windows-powershell-bootstrap"):
            self.assertFalse(merge_tor.bewerte({**daten, name: {"result": "skipped"}}, "push")[0], name)
        self.assertFalse(merge_tor.bewerte({**daten, "vollpruefung-windows": {"result": "failure"}}, "push")[0])
        daten["pruefstufe"]["result"] = "failure"
        self.assertFalse(merge_tor.bewerte(daten, "push")[0])

    def test_unassigned_runner_never_excuses_another_job(self):
        for job_name in merge_tor.PFLICHTJOBS:
            if job_name != merge_tor.MAC_JOB:
                self.assertFalse(merge_tor.bewerte(needs(**{job_name: "abandoned"}), "pull_request")[0], job_name)
        daten = needs(paket_macos="abandoned", paket_macos_versuch_2="success", vollpruefung_windows="failure")
        self.assertFalse(merge_tor.bewerte(daten, "pull_request")[0])

    def test_exhausted_chain_is_reported_as_infrastructure(self):
        daten = needs(paket_macos="abandoned", paket_macos_versuch_2="abandoned", paket_macos_versuch_3="abandoned")
        gruen, zeilen = merge_tor.bewerte(daten, "pull_request")
        self.assertFalse(gruen)
        self.assertIn("Infrastruktur, kein Produktfehler", zeilen[-1][2])

    def test_missing_or_unregistered_needs_fail(self):
        for name in merge_tor.MAC_FOLGEVERSUCHE:
            self.assertFalse(merge_tor.bewerte(needs(**{name: None}), "pull_request")[0], name)
        self.assertFalse(merge_tor.bewerte(needs(grundstufe=None), "pull_request")[0])
        extra = needs()
        extra["neuer-job"] = {"result": "success"}
        self.assertFalse(merge_tor.bewerte(extra, "pull_request")[0])

    def test_diagnostic_dispatch_and_unknown_events_never_turn_green(self):
        self.assertFalse(merge_tor.bewerte(needs(), "workflow_dispatch", "ui39")[0])
        self.assertFalse(merge_tor.bewerte(needs(), "pull_request_target")[0])
        self.assertFalse(merge_tor.bewerte(needs(), "")[0])


class Kommandozeile(unittest.TestCase):
    def lauf(self, daten, ereignis):
        with tempfile.TemporaryDirectory() as ordner:
            summary = Path(ordner) / "summary.md"
            env = dict(os.environ, NEEDS_JSON=json.dumps(daten), GITHUB_EVENT_NAME=ereignis,
                       GITHUB_STEP_SUMMARY=str(summary), GLIDE_BEREICH="")
            result = subprocess.run([sys.executable, "-B", str(SKRIPT)], env=env,
                                    capture_output=True, text=True, timeout=30)
            return result, summary.read_text(encoding="utf-8")

    def test_exit_code_and_step_summary(self):
        result, summary = self.lauf(needs(), "pull_request")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("**Ergebnis: grün**", summary)
        result, summary = self.lauf(needs(vollpruefung_windows="failure"), "pull_request")
        self.assertEqual(result.returncode, 1)
        self.assertIn("::error::Merge-Tor: vollpruefung-windows = failure", result.stdout)
        self.assertIn("**Ergebnis: rot**", summary)

    def test_invalid_json_fails_closed(self):
        env = dict(os.environ, NEEDS_JSON="kein json", GITHUB_EVENT_NAME="pull_request")
        env.pop("GITHUB_STEP_SUMMARY", None)
        result = subprocess.run([sys.executable, "-B", str(SKRIPT)], env=env,
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 1)


class Workflowbindung(unittest.TestCase):
    def setUp(self):
        self.app = (WORKFLOWS / "python-app.yml").read_text(encoding="utf-8")
        self.tor = job(self.app, "merge-tor")

    def test_gate_needs_exactly_the_required_jobs_and_always_runs(self):
        zeile = re.search(r"(?m)^    needs: \[(.*)\]$", self.tor).group(1)
        self.assertEqual(tuple(n.strip() for n in zeile.split(",")), merge_tor.ALLE_JOBS)
        self.assertRegex(self.tor, r"(?m)^    if: always\(\) && ")
        self.assertNotIn("!cancelled()", self.tor)
        self.assertNotIn("continue-on-error", self.tor)
        self.assertIn("NEEDS_JSON: ${{ toJSON(needs) }}", self.tor)
        self.assertIn("persist-credentials: false", self.tor)
        self.assertNotIn("secrets.", self.app)

    def test_only_a_pull_request_run_reports_the_required_check(self):
        """PR 278: Push- und PR-Lauf meldeten denselben Pflichtcheck am selben Head; der grüne
        Push-Lauf (ohne macOS-Paket) gab den Auto-Merge frei, während der PR-Lauf neu startete."""
        zeile = re.search(r"(?m)^    name: (.*)$", self.tor).group(1)
        self.assertEqual(zeile, "${{ github.event_name == 'pull_request' && github.base_ref == 'main' && 'Merge-Tor (Vollmatrix)' || "
                                "needs.pruefstufe.outputs.stufe == 'grund' && 'Grundstufen-Nachweis (keine Vollmatrix)' || "
                                "'Vollmatrix-Nachweis (ohne Merge-Freigabe)' }}")
        fundstellen = [(p.name, z) for p in sorted(WORKFLOWS.glob("*.yml"))
                       for z in p.read_text(encoding="utf-8").splitlines()
                       if "Merge-Tor (Vollmatrix)" in z and z.lstrip().startswith(("name:", "- name:"))]
        self.assertEqual(fundstellen, [("python-app.yml", "    name: " + zeile)])

    def test_every_required_job_exists_and_pull_request_is_not_path_filtered(self):
        for name in merge_tor.ALLE_JOBS:
            self.assertIn(f"\n  {name}:\n", self.app)
        trigger = self.app.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
        pr = trigger.split("  pull_request:", 1)[1].split("\n  workflow_dispatch:", 1)[0]
        self.assertNotIn("paths", pr)
        self.assertIn('branches: ["main", "entwicklung"]', pr)

    def test_entwicklungs_pr_prueft_grundstufe_ohne_main_tor(self):
        ausschluss = "github.base_ref != 'entwicklung'"
        self.assertNotIn(ausschluss, job(self.app, "grundstufe"))
        for name in ("merge-tor", "windows-powershell-bootstrap", "schattenbetrieb"):
            self.assertIn(ausschluss, job(self.app, name))
        for name in ("integrationssuiten-linux", "vollpruefung-windows", "paket-macos"):
            self.assertIn("needs.pruefstufe", job(self.app, name))

    def test_mac_package_is_called_in_the_same_run_for_pull_requests(self):
        mac = job(self.app, "paket-macos")
        self.assertIn("uses: ./.github/workflows/macos-paket.yml", mac)
        self.assertIn("github.event_name == 'pull_request'", mac)
        self.assertNotIn("push", mac.split("    if:", 1)[1].split("\n", 1)[0])
        callee = (WORKFLOWS / "macos-paket.yml").read_text(encoding="utf-8")
        call = callee.split("  workflow_call:\n", 1)[1].split("\n  push:", 1)[0]
        self.assertRegex(call, r"vollpruefung:\n\s+type: boolean\n\s+default: false")
        self.assertRegex(call, r"nachtest:\n\s+type: string\n\s+default: keiner")

    def test_mac_retries_start_only_after_an_unassigned_runner(self):
        release = (WORKFLOWS / "release.yml").read_text(encoding="utf-8")
        for quelle, zweiter_bezug in ((self.app, "vollpruefung-windows"), (release, "paket-windows")):
            vorige = "paket-macos"
            for name in merge_tor.MAC_FOLGEVERSUCHE:
                versuch = job(quelle, name)
                bedingung = re.search(r"(?m)^    if: (.*)$", versuch).group(1)
                self.assertEqual(bedingung, f"always() && !cancelled() && needs.{vorige}.result == 'abandoned'")
                self.assertIn("uses: ./.github/workflows/macos-paket.yml", versuch)
                self.assertNotIn("permissions", versuch)
                vorige = name
            self.assertIn("    needs: paket-macos\n", job(quelle, "paket-macos-versuch-2"))
            self.assertIn(f"    needs: [paket-macos-versuch-2, {zweiter_bezug}]\n", job(quelle, "paket-macos-versuch-3"))
            self.assertEqual(quelle.count("uses: ./.github/workflows/macos-paket.yml"), 3)
        self.assertNotIn("actions: write", self.app + release)

    def test_release_draft_needs_windows_and_one_successful_mac_build(self):
        release = (WORKFLOWS / "release.yml").read_text(encoding="utf-8")
        entwurf = job(release, "entwurf").split("    steps:", 1)[0]
        self.assertIn("needs.vorpruefung.result == 'success' && needs.paket-windows.result == 'success' &&", entwurf)
        self.assertIn("(needs.paket-macos.result == 'success' || needs.paket-macos-versuch-2.result == 'success' || "
                      "needs.paket-macos-versuch-3.result == 'success')", entwurf)


if __name__ == "__main__":
    unittest.main()
