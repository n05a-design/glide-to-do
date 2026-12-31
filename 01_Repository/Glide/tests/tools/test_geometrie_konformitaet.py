# SPDX-License-Identifier: MPL-2.0
"""Statische Designkonformität (D125): Trennung technischer Konstanten, Rollen, Ausnahmen & Verstöße."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import design_inventory  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src" / "glide"


class GeometrieKonformitaetTest(unittest.TestCase):
    def test_kanonische_module_sind_konform(self):
        targets = [
            SRC / "overview_pages.py",
            SRC / "form_dialog.py",
            SRC / "glide_shell" / "controls.py",
            SRC / "glide_bento" / "settings_view.py",
            SRC / "glide_bento" / "grid.py",
        ]
        findings = design_inventory.check_geometry_conformance(targets)
        self.assertEqual(findings, [], f"Geometrie-Konformitätsverstöße gefunden: {findings}")

    def test_negative_gegenproben_erkennen_verstoesse_und_schuetzen_ausnahmen(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad_view.py"
            bad.write_text(
                "def build(w, style):\n"
                "    style.configure('Bad.Treeview', rowheight=21)\n"
                "    w.pack(padx=(-4, 0))\n"
                "    btn(w, height=34)\n",
                encoding="utf-8",
            )
            findings = design_inventory.check_geometry_conformance([bad])
            rules = {(f["key"], f["rule"]) for f in findings}
            self.assertIn(("rowheight", "hardcoded-height"), rules)
            self.assertIn(("padx", "negative-margin"), rules)
            self.assertIn(("height", "hardcoded-height"), rules)

            ok = Path(td) / "ok_view.py"
            ok.write_text(
                "def build(w, style, design_contract):\n"
                "    style.configure('Ok.Treeview', rowheight=design_contract.row_height('row.compact'))\n"
                "    w.pack(padx=(0, 0), pady=1)\n"
                "    spacer(w, height=1)\n"
                "    legacy_btn(w, height=34)  # design-exception: dokumentierter Sonderfall\n",
                encoding="utf-8",
            )
            self.assertEqual(design_inventory.check_geometry_conformance([ok]), [])


if __name__ == "__main__":
    unittest.main()
