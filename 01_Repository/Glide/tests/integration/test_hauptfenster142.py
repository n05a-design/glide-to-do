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
        area = patch.object(self.mod.glide_form, "usable_area", lambda _parent, _rectangle=None: (SCREENS[self.screen], TITLE))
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

    def test_remembered_large_window_is_limited_to_the_screen(self):
        """Eine Größe vom großen Bildschirm ragte auf 1280 × 720 um 270 px unter die Taskleiste."""
        config = Path(self.mod.BASE_DIR, "window.conf")
        for screen in ("150", "200"):
            self.screen = screen
            left, top, width, height = self.window.available(self.root)
            self.root.geometry(f"300x300+{left}+{top}")
            self.run_.idle()
            corner = self.root.winfo_x(), self.root.winfo_y()  # Menüleiste von X11 und macOS eingerechnet
            self.move(100, 50)
            config.write_text("1280x860+100+50", encoding="utf-8")
            with patch.object(self.mod, "desktop_bounds", lambda _root: SCREENS[screen]):
                self.app.restore_window_position()
            expected = max(860, width), max(460, height)
            self.wait(lambda: (self.root.winfo_width(), self.root.winfo_height()) == expected)
            self.wait(lambda: (self.root.winfo_x(), self.root.winfo_y()) == corner)
        self.screen = "large"
        self.window.limit(self.root)
        config.write_text("1280x860+100+50", encoding="utf-8")
        self.app.restore_window_position()
        self.wait(lambda: self.root.geometry() == "1280x860+100+50")

    def test_window_across_two_screens_keeps_its_width(self):
        self.screen = "150"
        height = self.room()[1] - 10
        self.assertEqual(self.window.fitted(self.root, f"1900x{height}+100+10", (0, 0, 2560, 720)), f"1900x{height}+100+10")
        self.assertEqual(self.window.fitted(self.root, f"1900x{height}+100+10", (0, 0, 1280, 720)), f"1264x{height}+0+10")

    def test_low_position_moves_up_above_the_taskbar(self):
        """Eine passende Größe in tiefer Lage ragte auf 1280 × 720 um 381 px unter die Taskleiste."""
        self.screen = "150"
        _left, top, _width, room = self.window.available(self.root)
        fitted = self.window.fitted(self.root, f"1000x{room - 20}+100+400", (0, 0, 1280, 720))
        self.assertEqual(fitted, f"1000x{room - 20}+100+{top + 20}")
        self.assertEqual(self.window.fitted(self.root, f"1000x{room - 20}+100+{top + 5}", (0, 0, 1280, 720)),
                         f"1000x{room - 20}+100+{top + 5}")

    def test_adjusted_window_does_not_stick_out_sideways(self):
        """So breit wie der Bildschirm und bei x = 100 gemerkt, ragte das Fenster 100 px nach rechts hinaus."""
        self.screen = "150"
        left, top, width, room = self.window.available(self.root)
        fitted = self.window.fitted(self.root, f"{width}x860+100+50", (0, 0, width, 720))
        self.assertEqual(fitted, f"{width}x{room}+{left}+{top}")
        self.assertEqual(self.window.fitted(self.root, f"1000x{room}+-300+100", (0, 0, 1280, 720)), f"1000x{room}+{left}+{top}")
        self.assertEqual(self.window.fitted(self.root, f"1000x{room}+-300+100", (-1280, 0, 2560, 720)), f"1000x{room}+-300+{top}",
                         "ein Bildschirm links daneben")
        beside = f"{width}x{room}+100+{top}"
        self.assertEqual(self.window.fitted(self.root, beside, (0, 0, width, 720)), beside, "eigene Lage bleibt")

    def test_compact_mode_fits_the_smallest_screen(self):
        self.screen = "200"
        self.window.open_with(self.root, 860, self.room()[1])
        self.run_.idle()
        self.app.enter_compact_mode()
        self.wait(lambda: self.root.winfo_height() == max(460, self.room()[1]))
        self.assertEqual(self.root.minsize(), (480, max(460, self.room()[1])))
        self.app.leave_compact_mode()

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

    def body_widths(self, build):
        """Alle Breiten, die der Inhalt eines Formulardialogs beim Aufbau und bei Größenwechseln annimmt."""
        seen = []
        original = self.mod.glide_form.build

        def watched(dialog, *args, **kwargs):
            form = original(dialog, *args, **kwargs)
            form.body.bind("<Configure>", lambda event: seen.append(event.width), add="+")
            return form

        with patch.object(self.mod.glide_form, "build", watched):
            build()
        return seen

    def test_scrollbar_never_changes_the_width_of_the_form(self):
        """Mac-Hänger: Der Inhalt sprang mit der Bildlaufleiste zwischen 502 und 522 px, seine Höhe schaltete sie um."""
        self.app.settings["ui_font_size"] = "sehr_gross"
        self.app.apply_ui_font()
        item = self.app.new_item("Erste Zeile\nZweite Zeile", kind="long")
        margin = 2 * self.app.DIALOG_PAD_X
        opening = self.mod.ResponsiveColumns.required_width(chrome=margin + 40)

        def resize(dialog, parent=None):
            for size in ("560x440", "560x1000", f"{opening}x500", "560x440"):
                dialog.geometry(size)
                self.run_.idle(6)
            dialog.destroy()

        with patch.object(self.app, "run_modal", resize):
            seen = self.body_widths(lambda: self.app.item_form_dialog(mode="edit", item=item))
        # Nur die beiden Fensterbreiten: Jeder Sprung durch die Leiste käme als dritte Breite hinzu.
        self.assertEqual(set(seen), {560 - margin, opening - margin}, seen)

    def test_project_overview_never_measures_its_own_columns(self):
        """Mac-Hänger: Ohne feste Breite bestimmte die Spaltenzahl die Breite und die Breite die Spaltenzahl."""
        scaling = self.root.tk.call("tk", "scaling")
        self.addCleanup(self.root.tk.call, "tk", "scaling", scaling)
        self.root.tk.call("tk", "scaling", float(scaling) * 2)
        self.app.apply_ui_font()
        task = self.app.new_item("Aufgabe", due="2026-12-28")
        self.app.lists.append(self.app.new_list_object("Projekt mit einem längeren Namen", [task]))
        seen = self.body_widths(self.app.show_project_dashboard)
        self.run_.idle(6)
        self.assertEqual(set(seen), {900 - 2 * self.app.DIALOG_PAD_X})
        self.app._project_dashboard_window.destroy()

    def test_item_form_follows_the_keyboard_focus(self):
        """M3.4.2b: Tab holt jedes Bedienelement der Punktmaske in den sichtbaren Bereich."""
        self.screen = "200"
        seen = []

        def walk(dialog, parent=None):
            self.run_.idle(6)
            area = next(w for w in self.app.iter_descendants(dialog)
                        if w.winfo_class() == "Canvas" and str(w.cget("yscrollincrement")) == "16")
            for _ in range(60):
                dialog.event_generate("<<NextWindow>>")
                self.run_.idle()
                widget = dialog.nametowidget(dialog.tk.call("focus", "-lastfor", str(dialog)))
                if str(widget) in seen:
                    break
                seen.append(str(widget))
                if str(widget).startswith(str(area) + ".") and widget.winfo_height() < area.winfo_height():
                    top = widget.winfo_rooty() - area.winfo_rooty()
                    self.assertTrue(-1 <= top and top + widget.winfo_height() <= area.winfo_height() + 1, (str(widget), top))
            dialog.destroy()

        with patch.object(self.app, "run_modal", walk):
            self.app.item_form_dialog(allow_list_choice=True)
        self.assertGreater(len(seen), 8)


if __name__ == "__main__":
    unittest.main(verbosity=2)
