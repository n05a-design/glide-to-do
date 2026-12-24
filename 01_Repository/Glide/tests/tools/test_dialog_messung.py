#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Messgröße der Dialogprüfung M3.4.2 je Plattformvorgabe."""
import unittest

import dialog_messung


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


if __name__ == "__main__":
    unittest.main()
