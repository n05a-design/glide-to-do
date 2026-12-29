# SPDX-License-Identifier: MPL-2.0
"""Gegenproben für den lesenden Liefervertrag."""
import contextlib
import io
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ci_grundstufe as ci


class Liefervertrag(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "repo/src/glide"
        self.dst = self.root / "ziel"
        self.names = ("app.pyw", "glide_shell/sub/lauf.py", "glide_bento/info.json",
                      "vendor/x/LICENSE", "resources/icons/a.png")
        for directory in (self.src, self.dst):
            for name in self.names:
                path = directory / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"test")
        (self.dst / "README.md").write_text("app.pyw", encoding="utf-8")
        (self.root / "repo/LICENSE.md").write_bytes(b"license")
        tool = runpy.run_path(str(ci.REPO / "scripts/pflege/abgleich_07.py"))
        self.main = tool["main"]
        self.main.__globals__.update(SRC=self.src, ZIEL=self.dst,
                                     DATEIEN={n: n for n in self.names[:3]})
        for name, source in tool["inventar"]()[0].items():
            if name in ("LICENSE", "LICENSE.md"):
                (self.dst / name).write_bytes(source.read_bytes())
        self.enterContext(patch.object(runpy, "run_path", return_value=tool))

    def test_streng(self):
        self.assertEqual(ci.lieferstand_pruefen(True)[0], "ausgeführt")
        for name in self.names + ("LICENSE", "LICENSE.md"):
            path = self.dst / name
            original = path.read_bytes()
            for data in (b"defekt", None):
                if data is None:
                    path.unlink()
                else:
                    path.write_bytes(data)
                status, message = ci.lieferstand_pruefen(True)
                self.assertEqual(status, "fehlgeschlagen")
                self.assertIn(name, message)
            path.write_bytes(original)
        (self.src / "glide_shell/neu.py").touch()
        self.assertIn("neu.py", ci.lieferstand_pruefen(True)[1])
        (self.dst / "alt.py").touch()
        self.assertIn("alt.py", ci.lieferstand_pruefen(True)[1])

    def test_nur_lesen(self):
        (self.dst / "Glide-Aufgaben-und-Listen_v0.pyw").touch()
        (self.dst / self.names[1]).write_bytes(b"defekt")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), \
                patch("shutil.move", side_effect=AssertionError), \
                patch("pathlib.Path.mkdir", side_effect=AssertionError), \
                patch("shutil.copyfile", side_effect=AssertionError), \
                patch.dict(self.main.__globals__, angleichen=lambda: self.fail("Schreibpfad")):
            self.assertEqual(self.main(["--pruefen"]), 1)
            for args in (["--pruef"], ["--falsch"], ["--pruefen", "--angleichen"]):
                with self.assertRaises(SystemExit) as exc:
                    self.main(args)
                self.assertEqual(exc.exception.code, 2)
