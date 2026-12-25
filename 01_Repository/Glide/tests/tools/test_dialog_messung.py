#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Messgröße der Dialogprüfung M3.4.2 je Plattformvorgabe und Fensterrahmen in der nutzbaren Fläche."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import dialog_messung

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/glide"))
import form_dialog  # noqa: E402
from glide_shell import window_geometry  # noqa: E402


class KleinsteGroesse(unittest.TestCase):
    def test_ohne_eigene_mindesthoehe_gelten_400_px(self):
        for vorgabe in (1, 15):  # X11/Windows, macOS (Aqua)
            with self.subTest(vorgabe=vorgabe):
                self.assertEqual(dialog_messung.kleinste_groesse((720, vorgabe), vorgabe), (720, 400))

    def test_eigene_mindesthoehe_bleibt_messgroesse(self):
        for vorgabe in (1, 15):
            for hoehe in (120, 400, 560):
                with self.subTest(vorgabe=vorgabe, hoehe=hoehe):
                    self.assertEqual(dialog_messung.kleinste_groesse((720, hoehe), vorgabe), (720, hoehe))


class Fensterrahmen(unittest.TestCase):
    def test_dialog_endet_samt_seitenrahmen_auf_dem_bildschirm(self):
        # Windows-Befund auf aff0db30: 8 px Rahmen, 31 px Titelleiste, 960 × 540, Hauptfenster 1280 × 800.
        titel, rahmen = 31, 8
        fenster = SimpleNamespace(**{f"winfo_{name}": (lambda wert=wert: wert) for name, wert in dict(
            x=0, y=0, rootx=rahmen, rooty=titel, width=1280, height=800, screenwidth=960, screenheight=540).items()})
        with mock.patch.object(form_dialog, "_windows_monitor", lambda _fenster: None), \
                mock.patch.object(form_dialog.sys, "platform", "win32"):
            flaeche, hoehe = form_dialog.usable_area(fenster)
        self.assertEqual((flaeche, hoehe), ((0, 0, 944, 500), titel))
        for breite in (620, 830, 1200):
            with self.subTest(breite=breite):
                b, h, x, y = window_geometry.place_over(breite, 475, (rahmen, titel, 1280, 800), flaeche, hoehe)
                self.assertLessEqual(x + rahmen + b + rahmen, 960)
                self.assertLessEqual(y + titel + h, 500)


if __name__ == "__main__":
    unittest.main()
