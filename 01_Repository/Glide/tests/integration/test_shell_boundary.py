"""Framework boundary and Tk timer ownership regressions."""
import tempfile
import tkinter as tk
import unittest
from pathlib import Path

from glide_shell.conformance import imports, host_api_findings
from glide_shell.window_lifetime import AfterScope


class ShellBoundary(unittest.TestCase):
    def test_imports(self):
        with tempfile.TemporaryDirectory() as tmp:
            host = Path(tmp) / "host.py"
            host.write_text("from . import sibling as s\nimport glide_shell.controls as ctl\nctl._hidden()\n")
            self.assertIn((1, ".sibling"), imports(host))
            self.assertEqual([f.line for f in host_api_findings(tmp, host)], [3])

    def test_ownership(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        frame = tk.Frame(root)
        scope = AfterScope(frame)
        foreign = root.after(10000, lambda: None)
        owned = frame.after(10000, lambda: None)
        self.assertIsNone(scope.adopt(foreign))
        self.assertEqual(scope.adopt(owned), owned)
        scope.close()
        self.assertIsNone(scope.adopt(foreign))
        self.assertFalse(scope.pending())
        self.assertIn(foreign, root.tk.call("after", "info"))
        self.assertNotIn(owned, root.tk.call("after", "info"))
        root.after_cancel(foreign)
