# SPDX-License-Identifier: MPL-2.0
"""Schattenbetrieb: Eingaberegeln, Nachweissuche und Trennung vom Merge-Tor."""
import ast
import re
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge_tor  # noqa: E402
import pruefeingaben as pe  # noqa: E402

G = pe.GLIDE
ALLE = tuple(pe.REGELN)
VOLL = ("integrationssuiten-linux", "vollpruefung-windows")
PAKETE = ("paket-windows", "paket-macos")


def needs(**abweichend):
    daten = {name: {"result": "success"} for name in merge_tor.PFLICHTJOBS}
    daten.update({name: {"result": "skipped"} for name in merge_tor.MAC_FOLGEVERSUCHE})
    daten.update({name.replace("_", "-"): {"result": wert} for name, wert in abweichend.items()})
    return daten


def zeichenketten(quelle):
    """Zeichenketten im Code; Docstrings und Kommentare sind keine Dateizugriffe."""
    baum = ast.parse(quelle)
    docs = {id(knoten.value) for knoten in ast.walk(baum) if isinstance(knoten, ast.Expr)}
    return "\n".join(knoten.value for knoten in ast.walk(baum)
                     if isinstance(knoten, ast.Constant) and isinstance(knoten.value, str) and id(knoten) not in docs)


class Eingaben(unittest.TestCase):
    def pruefe(self, pfad, jobs):
        self.assertEqual({job for job in ALLE if pe.ist_eingabe(job, pfad)}, set(jobs), pfad)

    def test_unknown_paths_count_for_every_job(self):
        for pfad in ("neu.txt", "neuer_ordner/datei.md", G + "neu/datei.md", G + "docs/daten.json",
                     ".github/workflows/python-app.yml", ".github/scripts/merge_tor.py", "LICENSE",
                     G + "VERSION", G + "src/glide/app.pyw", G + "src/glide/glide_shell/README.md",
                     G + "tests/tools/pruefen.py", G + "tests/integration/vorversion.py"):
            self.pruefe(pfad, ALLE)

    def test_documentation_and_marketing_count_for_none(self):
        for pfad in ("README.md", "README.de.md", "CLAUDE.md", "00_Arbeitsvorbereitung/Glide_Uebergabe.md",
                     G + "docs/07_QA_BERICHT.md", G + "AGENTS.md",
                     G + "assets/marketing/1.4/glide-1.4-tag-de-dark.webp",
                     G + "assets/marketing/Archiv/1.0/glide-1.0-heute.png",
                     "20_Grafik_Master/07_Fonts/x.ttf", ".github/ISSUE_TEMPLATE/fehler.yml"):
            self.pruefe(pfad, ())

    def test_documents_read_by_suites_stay_inputs(self):
        self.pruefe(G + "docs/decisions/PRODUCT_IDENTITY.md", VOLL)
        self.pruefe("20_Grafik_Master/01_Logo/svg/glide.svg", VOLL)
        self.pruefe("07_Python-Versionen/dev.txt", VOLL)
        self.pruefe(G + "CHANGELOG.md", VOLL)

    def test_package_jobs_keep_exactly_the_tests_they_run(self):
        self.pruefe(G + "tests/unit/test_x.py", VOLL)
        self.pruefe(G + "tests/integration/test_ansichten.py", VOLL)
        self.pruefe(G + "tests/tools/test_paket_windows_isolation.py", VOLL + ("paket-windows",))
        workflows = pe.WURZEL / ".github/workflows"
        for job, datei in (("paket-macos", "macos-paket.yml"), ("paket-windows", "windows-paket.yml")):
            quelle = (workflows / datei).read_text(encoding="utf-8")
            if job == "paket-macos":  # Nur bei manuellem Start; im PR-Lauf übersprungen.
                quelle = "".join(teil for teil in re.split(r"(?=\n      - )", quelle)
                                 if "github.event_name == 'workflow_dispatch' && " not in teil.split("run:", 1)[0])
            gefunden = set(re.findall(r"tests/(?:integration|tools)/\w+\.py", quelle))
            gefunden |= {"tests/tools/" + name for name in re.findall(r"-p (test_\w+\.py)", quelle)}
            self.assertTrue(gefunden, datei)
            for test in gefunden:
                self.assertTrue(pe.ist_eingabe(job, G + test), f"{datei}: {test}")

    def test_no_suite_names_a_file_that_is_treated_as_neutral(self):
        """Abgleich der Positivliste mit den Pfaden, die Suiten wörtlich nennen."""
        muster = re.compile(r"(?:docs|assets|skills|00_Arbeitsvorbereitung|20_Grafik_Master)/[\w./-]*\w")
        treffer = 0
        for ordner in ("integration", "unit"):
            for test in sorted((pe.WURZEL / G / "tests" / ordner).glob("*.py")):
                for fund in set(muster.findall(zeichenketten(test.read_text(encoding="utf-8-sig")))):
                    voll = fund if fund[0].isdigit() else G + fund
                    ziel = pe.WURZEL / voll
                    if ziel.is_file() or ziel.is_dir():
                        treffer += 1
                        pfad = voll if ziel.is_file() else voll + "/beliebig.svg"
                        for job in VOLL:
                            self.assertTrue(pe.ist_eingabe(job, pfad), f"{test.name}: {fund}")
        self.assertGreaterEqual(treffer, 3)


class Fingerabdruck(unittest.TestCase):
    BASIS = [("README.md", "100644 blob a"), (G + "src/glide/app.pyw", "100644 blob b"),
             (G + "tests/unit/test_x.py", "100644 blob c")]

    def mit(self, pfad, kopf):
        return [(p, kopf if p == pfad else k) for p, k in self.BASIS]

    def test_only_inputs_change_the_fingerprint(self):
        for job in ALLE:
            basis = pe.fingerabdruck(job, self.BASIS)
            self.assertEqual(basis, pe.fingerabdruck(job, list(reversed(self.BASIS))))
            self.assertEqual(basis, pe.fingerabdruck(job, self.mit("README.md", "100644 blob z")))
            self.assertNotEqual(basis, pe.fingerabdruck(job, self.mit(G + "src/glide/app.pyw", "100644 blob z")))
            self.assertNotEqual(basis, pe.fingerabdruck(job, self.mit(G + "src/glide/app.pyw", "100755 blob b")))
            self.assertNotEqual(basis, pe.fingerabdruck(job, self.BASIS + [("neu.txt", "100644 blob n")]))
            unit = pe.fingerabdruck(job, self.mit(G + "tests/unit/test_x.py", "100644 blob z"))
            self.assertEqual(basis == unit, job in PAKETE)
        self.assertEqual(len({pe.fingerabdruck(job, self.BASIS) for job in ALLE}), len(ALLE))

    def test_real_tree_is_readable(self):
        eintraege = pe.git_tree()
        self.assertIn(G + "src/glide/app.pyw", dict(eintraege))
        self.assertRegex(pe.fingerabdruck("paket-macos", eintraege), r"^[0-9a-f]{64}$")


class Nachweis(unittest.TestCase):
    def suche(self, artefakt=None, lauf=None):
        name = pe.artefaktname("paket-macos", "f" * 64)
        eintrag = {"name": name, "expired": False,
                   "workflow_run": {"id": 7, "repository_id": 1, "head_repository_id": 1}}
        eintrag.update(artefakt or {})
        daten = {"id": 7, "event": "pull_request", "status": "completed", "path": pe.WORKFLOW, "html_url": "u"}
        daten.update(lauf or {})
        return pe.suche_nachweis("paket-macos", "f" * 64, "o/r", "99",
                                 lambda pfad: daten if "/runs/" in pfad else {"artifacts": [eintrag]})

    def test_only_completed_pull_request_runs_of_this_repository_count(self):
        self.assertEqual(self.suche(), {"id": 7, "url": "u"})
        for artefakt in ({"expired": True}, {"expired": None}, {"name": "anders"}, {"workflow_run": None},
                         {"workflow_run": {"id": 99, "repository_id": 1, "head_repository_id": 1}},
                         {"workflow_run": {"id": 7, "repository_id": 1, "head_repository_id": 2}},
                         {"workflow_run": {"id": 7}}):
            self.assertIsNone(self.suche(artefakt=artefakt), artefakt)
        for lauf in ({"event": "push"}, {"event": "workflow_dispatch"}, {"status": "in_progress"},
                     {"path": ".github/workflows/fremd.yml"}):
            self.assertIsNone(self.suche(lauf=lauf), lauf)


class Bericht(unittest.TestCase):
    def lauf(self, daten, hole):
        zeilen, neu = pe.schatten(daten, Fingerabdruck.BASIS, "o/r", "99", hole)
        return {zeile[0]: zeile[4] for zeile in zeilen}, neu

    @staticmethod
    def bekannt(pfad):
        if "/runs/" in pfad:
            return {"id": 7, "event": "pull_request", "status": "completed", "path": pe.WORKFLOW}
        return {"artifacts": [{"name": pfad.split("name=", 1)[1], "expired": False,
                               "workflow_run": {"id": 7, "repository_id": 1, "head_repository_id": 1}}]}

    def test_red_job_with_earlier_proof_is_a_false_omission(self):
        urteile, neu = self.lauf(needs(vollpruefung_windows="failure"), self.bekannt)
        self.assertTrue(urteile["vollpruefung-windows"].startswith("FALSCHE AUSLASSUNG"))
        self.assertIn("bestätigt", urteile["integrationssuiten-linux"])
        self.assertNotIn("vollpruefung-windows", neu)

    def test_unreadable_proof_means_the_job_would_run(self):
        def kaputt(pfad):
            raise OSError("API nicht erreichbar")
        urteile, neu = self.lauf(needs(), kaputt)
        self.assertTrue(all(wert.startswith("wäre gelaufen") for wert in urteile.values()))
        self.assertEqual(set(neu), set(ALLE))

    def test_mac_chain_counts_as_one_job(self):
        self.assertEqual(pe.ergebnis("paket-macos", needs(paket_macos="abandoned", paket_macos_versuch_2="success")), "success")
        self.assertEqual(pe.ergebnis("paket-macos", needs(paket_macos="abandoned", paket_macos_versuch_2="failure")), "failure")
        self.assertEqual(pe.ergebnis("paket-macos", needs(paket_macos="abandoned", paket_macos_versuch_2="abandoned",
                                                          paket_macos_versuch_3="abandoned")), "abandoned")


class Workflowbindung(unittest.TestCase):
    def test_shadow_job_never_reaches_the_gate_and_only_reads(self):
        quelle = (pe.WURZEL / pe.WORKFLOW).read_text(encoding="utf-8")
        teil = quelle.split("\n  schattenbetrieb:\n", 1)[1]
        self.assertNotIn("schattenbetrieb", merge_tor.ALLE_JOBS)
        self.assertEqual(quelle.count("schattenbetrieb"), 1)
        self.assertIn("      contents: read\n      actions: read\n", teil)
        self.assertNotIn(": write", teil)
        self.assertIn("github.event_name == 'pull_request'", teil)
        self.assertIn("head.repo.full_name == github.repository", teil)
        for job in ALLE:
            self.assertIn(f"steps.abgleich.outputs.{job} != ''", teil)
            self.assertNotIn("schatten", quelle.split(f"\n  {job}:\n", 1)[1].split("    steps:", 1)[0])


if __name__ == "__main__":
    unittest.main()
