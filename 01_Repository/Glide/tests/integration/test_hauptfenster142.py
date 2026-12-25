# SPDX-License-Identifier: MPL-2.0
"""HQA-024: Das Hauptfenster passt auf kleine Bildschirme.

Die nutzbare Fläche wird vorgegeben (1280 × 720 und 960 × 540 abzüglich
Taskleiste, wie Glide sie unter Windows bei Full HD mit 150 und 200 %
sieht). Künstliche Daten in einem temporären Ordner.
"""
import sys
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tests/integration"))
from test_schutzrunde import Lauf

TITLE = 31
SCREENS = {"large": (0, 0, 1904, 1032), "150": (0, 0, 1264, 672), "200": (0, 0, 944, 492)}


class HauptfensterAufKleinenBildschirmen(unittest.TestCase):
    def setUp(self):
        self.screen = "large"
        folder = TemporaryDirectory(prefix="glide-hauptfenster-")
        self.addCleanup(folder.cleanup)
        self.run_ = Lauf(REPO / "src/glide/app.pyw", folder.name)
        self.addCleanup(self.run_.ende)
        self.app, self.root, self.mod = self.run_.app, self.run_.root, self.run_.mod
        self.window = self.mod.glide_main_window
        area = patch.object(self.mod.glide_form, "usable_area", lambda _parent: (SCREENS[self.screen], TITLE))
        area.start()
        self.addCleanup(area.stop)
        self.run_.idle()

    def wait(self, condition):
        end = time.monotonic() + 3
        while time.monotonic() < end and not condition():
            self.run_.idle()
            time.sleep(.02)
        self.assertTrue(condition(), (self.root.geometry(), self.root.minsize()))

    def room(self):
        return self.window.available(self.root)[2:]

    def move(self, x, y):
        self.root.geometry(f"+{x}+{y}")
        self.run_.idle()

    def test_minimum_follows_the_screen_and_returns(self):
        self.window.limit(self.root)
        self.assertEqual(self.root.minsize(), (860, 700))
        self.screen = "150"
        self.move(40, 60)
        self.wait(lambda: self.root.minsize() == (860, self.room()[1]))
        self.assertLess(self.room()[1], 700)
        self.screen = "200"
        self.move(60, 80)
        self.wait(lambda: self.root.minsize() == (860, max(460, self.room()[1])))
        self.screen = "large"
        self.move(80, 100)
        self.wait(lambda: self.root.minsize() == (860, 700))

    def test_default_size_fits_the_screen(self):
        self.screen = "150"
        self.window.open_with(self.root, 1280, 860)
        width, height = self.room()
        self.wait(lambda: (self.root.winfo_width(), self.root.winfo_height()) == (width, height))
        self.screen = "large"
        self.window.open_with(self.root, 1280, 860)
        self.wait(lambda: (self.root.winfo_width(), self.root.winfo_height()) == (1280, 860))

    def test_remembered_small_window_is_restored(self):
        self.screen = "150"
        height = self.room()[1]
        config = Path(self.mod.BASE_DIR, "window.conf")
        config.write_text(f"900x{height}+30+40", encoding="utf-8")
        self.app.restore_window_position()
        self.wait(lambda: (self.root.winfo_width(), self.root.winfo_height()) == (900, height))
        self.screen = "large"
        self.window.limit(self.root)
        self.assertFalse(self.window.restorable(self.root, 900, height))

    def test_compact_mode_keeps_its_own_minimum(self):
        self.screen = "150"
        self.window.open_with(self.root, 1000, self.room()[1])
        self.run_.idle()
        self.app.enter_compact_mode()
        self.run_.idle()
        self.move(90, 70)
        time.sleep(.4)
        self.run_.idle()
        self.assertEqual(self.root.minsize(), self.mod.glide_compact.COMPACT_MIN)
        self.app.leave_compact_mode()
        self.wait(lambda: (self.root.winfo_width(), self.root.winfo_height()) == (1000, self.room()[1]))
        self.assertEqual(self.root.minsize(), (860, self.room()[1]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
