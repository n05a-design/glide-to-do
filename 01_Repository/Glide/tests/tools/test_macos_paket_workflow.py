# SPDX-License-Identifier: MPL-2.0
"""Mac-Paketworkflow: Shell/Python-Syntax und begrenzte CI-Vertrauensgrenzen."""
import ast
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest


WORKFLOW = Path(__file__).resolve().parents[4] / ".github/workflows/macos-paket.yml"


def run_blocks(source):
    """Nur die eingerückten Shell-Literale lesen, kein eigener YAML-Parser."""
    lines = source.splitlines()
    for index, line in enumerate(lines):
        if line.strip() != "run: |":
            continue
        indent = len(line) - len(line.lstrip())
        body = []
        for child in lines[index + 1:]:
            if child.strip() and len(child) - len(child.lstrip()) <= indent:
                break
            body.append(child)
        yield textwrap.dedent("\n".join(body)) + "\n"


def shell():
    if os.name == "nt":
        candidate = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/bin/bash.exe"
        return str(candidate) if candidate.is_file() else None
    return shutil.which("bash")


class MacWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.source = WORKFLOW.read_text(encoding="utf-8")

    def test_native_runner_branch_and_minimum_permission_contract(self):
        # Ein eigener push-Auslöser baute auf main ein zweites Paket ohne Wiederholungskette.
        self.assertNotRegex(self.source, r"(?m)^  push:|^on:.*push")
        self.assertRegex(self.source, r"(?m)^  workflow_dispatch:$")
        self.assertRegex(self.source, r"(?m)^  workflow_call:$")
        self.assertIn("runs-on: macos-15", self.source)
        self.assertIn("cancel-in-progress: false", self.source)
        self.assertRegex(self.source, r"(?m)^permissions:\n  contents: read\n")
        self.assertEqual(len(re.findall(r"(?m)^\s*permissions:", self.source)), 1)
        self.assertNotIn("secrets.", self.source)
        self.assertIn("persist-credentials: false", self.source)
        checkout = self.source.split('- name: Unveränderten Commit auschecken',1)[1].split('      - name:',1)[0]
        self.assertIn('fetch-depth: 0',checkout)

    def test_only_verified_actions_and_original_installer_are_used(self):
        actions = re.findall(r"uses:\s*([^\s]+)", self.source)
        self.assertEqual(len(actions), 4)
        self.assertEqual(sum(bool(re.fullmatch(r"actions/checkout@[0-9a-f]{40}", action))
                             for action in actions), 1)
        self.assertEqual(sum(bool(re.fullmatch(r"actions/upload-artifact@[0-9a-f]{40}", action))
                             for action in actions), 2)
        self.assertEqual(actions.count("actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"), 1)
        self.assertIn("https://www.python.org/ftp/python/3.14.5/python-3.14.5-macos11.pkg", self.source)
        self.assertIn("b28a8dc33c456dd06c97024697d63ca916cfb494594c06fa3e4ef4d41fa82335", self.source)
        self.assertIn("shasum -a 256 -c -", self.source)
        self.assertIn("pkgutil --check-signature", self.source)
        self.assertIn('test "$(uname -m)" = arm64', self.source)

    def test_embedded_python_proofs_compile_without_execution(self):
        scripts = []
        for block in run_blocks(self.source):
            scripts.extend(re.findall(r"<<'PY'\n(.*?)^PY$", block, re.MULTILINE | re.DOTALL))
        self.assertEqual(len(scripts), 3)
        for script in scripts:
            ast.parse(script, filename=str(WORKFLOW))

    def test_main_views_rerun_is_manual_and_requires_executed_cases(self):
        step = self.source.split("- name: Hauptansichten,", 1)[1].split("      - name:", 1)[0]
        self.assertIn("github.event_name == 'workflow_dispatch' && !inputs.vollpruefung", step)
        self.assertIn("inputs.nachtest == 'hauptansichten143'", step)
        self.assertIn("set -eu", step)
        self.assertIn("grep -x 'OK'", step)
        self.assertIn("probe T393 tests/unit/test_shell_seitenleiste.py", step)
        self.assertIn("probe T420 tests/integration/test_hauptansichten143.py", step)
        self.assertIn("probe minimum tests/integration/test_mindestgroesse330.py", step)
        self.assertIn("header_height_follows_the_font_size", step)
        self.assertIn("two_toolbar_rows_have_one_height", step)
        self.assertIn("${{ runner.temp }}/glide-macos-143-*", self.source)

    def test_long_run_is_manual_and_stops_on_findings(self):
        step = self.source.split("- name: Langzeitbetrieb", 1)[1].split("      - name:", 1)[0]
        self.assertIn("github.event_name == 'workflow_dispatch' && inputs.nachtest == 'langzeit'", step)
        self.assertIn("set -eu", step)
        self.assertIn("return 1", step)
        self.assertIn("tests/tools/dauerlauf.py --minuten 10 --aufgaben 4000", step)
        for name in ("test_begleitdateien_schutz.py", "test_schreibstellen.py"):
            self.assertIn(name, step)
        self.assertIn("${{ runner.temp }}/glide-macos-m6-*", self.source)

    def test_all_shell_steps_have_valid_syntax_without_running_commands(self):
        executable = shell()
        if executable is None:
            self.skipTest("Keine lokale Bash für Shell-Syntaxprüfung verfügbar")
        blocks = list(run_blocks(self.source))
        self.assertEqual(len(blocks), 16)
        with tempfile.TemporaryDirectory() as directory:
            for index, block in enumerate(blocks):
                path = Path(directory) / f"step-{index}.sh"
                path.write_text(block, encoding="utf-8")
                result = subprocess.run([executable, "-n", str(path)], capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_aqua_settings_use_both_runtimes_in_an_isolated_profile(self):
        step = self.source.split("- name: Native Einstellungen mit Aqua Tk", 1)[1].split("      - name:", 1)[0]
        self.assertIn('python-version: "3.11"', self.source)
        self.assertIn('for py in "$PYTHON_311" "$MAC_PYTHON"', step)
        self.assertIn('GLIDE_DATA_DIR="$(mktemp -d', step)
        self.assertIn('assert system == "aqua"', step)
        self.assertIn('tests/integration/test_settings_view.py', step)

    def test_optional_full_qa_uses_native_runtime_and_preserves_evidence(self):
        self.assertRegex(self.source, r"vollpruefung:\n\s+description:.*\n\s+type: boolean\n\s+default: false")
        step = self.source.split("- name: Vollständige native macOS-Prüfung", 1)[1].split("      - name:", 1)[0]
        self.assertIn("github.event_name == 'workflow_dispatch' && inputs.vollpruefung", step)
        self.assertIn('"$QA_PYTHON" -B tests/tools/pruefen.py --zugang-nativ --modus voll --vordergrund', step)
        self.assertIn('tests/tools/macos_desktop.py --breite 1920 --hoehe 1080', step)
        self.assertIn('${{ runner.temp }}/glide-macos-desktop.json', self.source)
        self.assertIn('--protokoll "$RUNNER_TEMP/glide-macos-voll" --timeout 900', step)
        self.assertNotIn("continue-on-error", self.source)
        self.assertIn("tests/integration/test_bedienung33316.py", self.source)
        focused = self.source.split('- name: Bekannten Mac-Bedienbefund gezielt nachprüfen',1)[1].split('      - name:',1)[0]
        self.assertIn('tests/tools/macos_desktop.py --breite 1920 --hoehe 1080', focused)
        self.assertIn('glide-macos-bedienung-desktop.json', focused)
        self.assertIn('id: gezielte_pruefung', focused)
        for name in ('startseite3332', 'import3410'):
            self.assertIn(f'tests/integration/test_{name}.py', focused)
        self.assertIn("steps.gezielte_pruefung.outcome == 'success'", step)
        self.assertIn("steps.kompakt_pruefung.outcome == 'success'", step)
        compact = self.source.split('- name: Externen Kompaktfokus gezielt nachprüfen',1)[1].split('      - name:',1)[0]
        self.assertIn("(inputs.vollpruefung || inputs.nachtest != 'keiner')", compact)
        self.assertIn('--fall kompakt_verlorenes_loslassen', compact)
        self.assertIn('${{ runner.temp }}/glide-macos-kompakt.json', self.source)
        self.assertIn("steps.ui_nachlauf.outcome == 'success'", step)
        followup = self.source.split('- name: Seitenkarten und verbleibende Mac-Arbeitsmodi gezielt nachprüfen',1)[1].split('      - name:',1)[0]
        self.assertIn('--fall druck_tempo', followup)
        self.assertIn('for gruppe in bedienung planung navigation geometrie abschluss', followup)
        self.assertIn('--gruppe "$gruppe"', followup)
        self.assertIn('glide-macos-arbeitsmodi-$gruppe.log', followup)
        self.assertNotIn('glide-macos-$gruppe.log', followup)
        self.assertIn('if [ "$GLIDE_MAC_VOLLMODUS" != "true" ]', followup)
        self.assertNotIn('always()', step)
        for name in ('startseite', 'import'):
            self.assertIn(f'${{{{ runner.temp }}}}/glide-macos-{name}.log', self.source)
        self.assertIn("steps.runtime_bau.outcome == 'success'", step)
        freeze = self.source.split('- name: Originalruntime und konkrete Bauquellen einfrieren',1)[1].split('      - name:',1)[0]
        self.assertIn('GLIDE_VOLLPRUEFUNG',freeze)
        self.assertIn('from historical_runtime import SNAPSHOTS, DELIVERY',freeze)
        self.assertIn('"cat-file", "-e"',freeze)
        self.assertIn('cwd=outer, check=True',freeze)
        self.assertIn("${{ runner.temp }}/glide-macos-voll", self.source)
        self.assertLess(self.source.index("PYTHONPATH=%s"), self.source.index("- name: Vollständige native macOS-Prüfung"))


    def test_isolated_qa_runtime_contract(self):
        prepare = self.source.split(
            "- name: Isolierten Aqua-QA-Interpreter vorbereiten", 1
        )[1].split("      - name:", 1)[0]
        self.assertIn("tests/tools/qa_runtime_macos.py", prepare)
        self.assertIn("--runtime-bau", prepare)
        self.assertIn("QA_PYTHON=%s", prepare)
        shutdown = self.source.split(
            "- name: Nativer TaskQueue- und SIGTERM-Shutdown", 1
        )[1].split("      - name:", 1)[0]
        self.assertIn("D104_REQUIRE_PINNED_SIGNAL_CONTRACT", shutdown)
        self.assertIn(
            '"$QA_PYTHON" -B tests/integration/test_app_host_sigterm.py',
            shutdown
        )
        self.assertIn(
            '"$QA_PYTHON" -B tests/integration/test_background_shutdown.py',
            shutdown
        )
        start = self.source.split(
            "- name: Isolierte native Startwege und Runtime-Identität", 1
        )[1].split("      - name:", 1)[0]
        self.assertIn(
            '"$QA_PYTHON" -B tests/integration/test_startwege.py',
            start
        )
        full = self.source.split(
            "- name: Vollständige native macOS-Prüfung", 1
        )[1].split("      - name:", 1)[0]
        self.assertIn("D104_REQUIRE_PINNED_SIGNAL_CONTRACT", full)
        self.assertIn(
            '${{ runner.temp }}/glide-qa-runtime/evidence',
            self.source
        )
        package = self.source.split(
            "- name: Nativen Paketbau und Prozesssandbox-Startprüfung ausführen", 1
        )[1].split("      - name:", 1)[0]
        self.assertIn('--python "$MAC_PYTHON"', package)
        self.assertNotIn('--python "$QA_PYTHON"', package)

    def test_dmg_is_built_from_checked_archive_and_compared_after_mount(self):
        step = self.source.split("- name: Geprüftes Archiv als DMG verpacken und Inhalt gegenprüfen", 1)[1].split("      - name:", 1)[0]
        self.assertIn('/usr/bin/tar -xzf "$archiv" -C "$inhalt"', step)
        self.assertNotIn("bau/dist", step)
        self.assertIn("hdiutil create", step)
        self.assertIn("hdiutil verify", step)
        self.assertIn("hdiutil attach -readonly", step)
        self.assertIn('cmp "$bau/dmg-soll.txt" "$bau/dmg-ist.txt"', step)
        self.assertIn('codesign --verify --deep --strict "$mnt/Glide.app"', step)
        self.assertIn("Glide-*-macos-arm64.dmg.sha256", self.source)
        order = [self.source.index(name) for name in (
            "- name: Eingefrorenen Stand nach Archiv- und Startprüfung erneut abgleichen",
            "- name: Geprüftes Archiv als DMG verpacken und Inhalt gegenprüfen",
            "- name: Geprüftes Mac-Archiv mit erhaltenen Dateimodi und Symlinks sichern")]
        self.assertEqual(order, sorted(order))


if __name__ == "__main__":
    unittest.main()
