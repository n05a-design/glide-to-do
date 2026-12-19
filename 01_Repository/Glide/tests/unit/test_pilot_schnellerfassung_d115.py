# SPDX-License-Identifier: MPL-2.0
"""M3.3: Pilot Schnellerfassung nutzt nur Rollen des Shell-Gestaltungsvertrags (ohne Tk).

Statische Pruefung: `show_quick_capture` enthaelt keine Rohzahlen aus `SPACING`,
alle uebrigen Ansichten behalten ihre bisherigen Werte (M3.4 gesperrt).
"""
from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
sys.path.insert(0, str(SRC))

from glide_shell import design_contract as dc  # noqa: E402
import ui_design  # noqa: E402


class PilotSchnellerfassung(unittest.TestCase):
    def test_pilot_schnellerfassung_nutzt_nur_vertragsrollen(self):
        layout = ui_design.quick_capture_layout()
        self.assertEqual((layout["dialog_x"], layout["dialog_y"]), dc.value("inset.dialog"))
        for schluessel in ("title_gap", "label_gap", "hint_gap", "preview_gap"):
            self.assertEqual(layout[schluessel], dc.value("space.tight"), schluessel)
        self.assertEqual(layout["group_gap"], dc.value("space.group"))
        self.assertEqual(layout["message_gap"], dc.value("space.control"))
        quelle = (SRC / "app.pyw").read_text(encoding="utf-8")
        start = quelle.index("    def show_quick_capture(")
        ende = quelle.index("    def advanced_entry_context(", start)
        text = quelle[start:ende]
        self.assertNotIn("glide_design.SPACING[", text,
                         "Pilot: keine Rohzahlen aus SPACING in der Schnellerfassung")
        self.assertIn("quick_capture_layout()", text)

    def test_ausserhalb_des_piloten_bleiben_rohwerte_unveraendert(self):
        quelle = (SRC / "app.pyw").read_text(encoding="utf-8")
        start = quelle.index("    def show_quick_capture(")
        ende = quelle.index("    def advanced_entry_context(", start)
        rest = quelle[:start] + quelle[ende:]
        self.assertGreaterEqual(rest.count("glide_design.SPACING["), 130)


if __name__ == "__main__":
    unittest.main()
