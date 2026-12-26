# SPDX-License-Identifier: MPL-2.0
"""Der Stapelwächter schreibt Auszüge, ohne den laufenden Prozess zu stören."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import stapelwaechter  # noqa: E402

LAST = """
import sys, time
sys.path.insert(0, sys.argv[1])
import stapelwaechter
def tief(n):
    return tief(n - 1) if n else 0
with open(sys.argv[2], 'w') as datei:
    beenden = stapelwaechter.starten(0.001, datei)
    ende = time.monotonic() + 3
    n = 0
    while time.monotonic() < ende:
        tief(n % 30); n += 1
    beenden()
print('fertig')
"""


class StapelwaechterTests(unittest.TestCase):
    def test_process_survives_dumps_while_its_stack_changes(self):
        with tempfile.TemporaryDirectory() as ordner:
            datei = Path(ordner) / "auszug.txt"
            lauf = subprocess.run([sys.executable, "-B", "-c", LAST, str(TOOLS), str(datei)],
                                  capture_output=True, text=True, timeout=60)
            self.assertEqual((lauf.returncode, lauf.stdout.strip()), (0, "fertig"), lauf.stderr[-500:])
            self.assertGreater(datei.read_text().count("Stapelauszug"), 5)

    def test_dump_names_the_waiting_function_and_stops(self):
        with tempfile.TemporaryDirectory() as ordner:
            pfad = Path(ordner) / "auszug.txt"
            with pfad.open("w") as datei:
                beenden = stapelwaechter.starten(0.05, datei)
                time.sleep(0.3)
                beenden()
                datei.flush()
                stand = pfad.read_text()
                time.sleep(0.2)
                self.assertEqual(pfad.read_text(), stand)
            self.assertIn("test_dump_names_the_waiting_function_and_stops", stand)

    def test_no_suite_dumps_a_running_process_without_the_gil(self):
        muster = re.compile(r"dump_traceback_later\([^)]*repeat\s*=\s*True")
        funde = [pfad.name for pfad in (TOOLS.parent / "integration").glob("*.py")
                 if muster.search(pfad.read_text(encoding="utf-8"))]
        self.assertEqual(funde, [])


if __name__ == "__main__":
    unittest.main()
