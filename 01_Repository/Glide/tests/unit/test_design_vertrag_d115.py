# SPDX-License-Identifier: MPL-2.0
"""D115 / M3.2: Vertragspruefung des neutralen Gestaltungsvertrags (ohne Tk).

Prueft Tk-Unabhaengigkeit und Importrichtung, Eindeutigkeit und Pflichtangaben
der Rollen, Rueckwaertskompatibilitaet zu `ui_design` und `BentoTokens`
(Projektion ergibt exakt die bisherigen Standardwerte), Skalierungsregel und
Ausschlussliste. Der Pilot Schnellerfassung hat eine eigene Datei (T412).
"""
import ast
from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
sys.path.insert(0, str(SRC))

from glide_shell import design_contract as dc  # noqa: E402
from glide_bento import design_projection as dp  # noqa: E402
from glide_bento.tokens import BentoTokens, DEFAULT_TOKENS  # noqa: E402
import ui_design  # noqa: E402


def _imports(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
    return found


class DesignVertragD115(unittest.TestCase):
    def test_vertrag_ist_tk_frei_und_importiert_nur_stdlib(self):
        erlaubt = {"dataclasses", "types"}
        self.assertLessEqual(_imports(SRC / "glide_shell" / "design_contract.py"), erlaubt)

    def test_projektion_importiert_nur_shell(self):
        self.assertEqual(_imports(SRC / "glide_bento" / "design_projection.py"), {"glide_shell"})

    def test_shell_importiert_kein_bento(self):
        for pfad in (SRC / "glide_shell").glob("*.py"):
            self.assertNotIn("glide_bento", _imports(pfad), pfad.name)

    def test_pflichtangaben_und_eindeutigkeit(self):
        self.assertEqual(dc.validate(), [])
        self.assertEqual(len(dc.ROLES), len(set(dc.ROLES)))

    def test_jeder_wert_hat_genau_eine_rolle_je_zweck(self):
        # numerisch gleiche Werte duerfen verschiedene Rollen haben (Semantik),
        # aber jede Rolle bleibt einmal definiert
        namen = [r for r in dc.names()]
        self.assertEqual(len(namen), len(set(namen)))

    def test_abwaertskompatibel_zu_ui_design(self):
        self.assertEqual(sorted(ui_design.SPACING), sorted(dc.SCALE))
        self.assertEqual(ui_design.RADII["card"], dc.value("radius.card"))
        self.assertEqual(ui_design.RADII["field"], dc.value("radius.field"))
        self.assertEqual(ui_design.ROW_HEIGHTS["task"], dc.value("row.task"))
        for rolle, schluessel in (("type.caption", "caption"), ("type.small", "small"), ("type.body", "body"),
                                  ("type.subtitle", "subtitle"), ("type.section", "section"), ("type.title", "title")):
            self.assertEqual(ui_design.FONT_SIZES[schluessel], dc.value(rolle), rolle)
        self.assertEqual(dc.FONT_STEP_DEFAULT, ui_design.UI_FONT_DEFAULT)

    def test_skalierung_nur_einmal_und_gleich_wie_bisher(self):
        for nominal in (0, 9, 10, 12, 16, 22):
            for stufe in sorted(ui_design.UI_FONT_SIZE_CHOICES.values()):
                self.assertEqual(dc.scaled_font_size(nominal, stufe), ui_design.scaled_font_size(nominal, stufe))
        self.assertEqual(dc.scaled_font_size(9, 10), 8)

    def test_bento_projektion_aendert_keine_standardwerte(self):
        projiziert = dp.contract_values()
        for name, wert in projiziert.items():
            self.assertEqual(getattr(DEFAULT_TOKENS, name), wert, name)
        self.assertEqual(BentoTokens.from_host(projiziert), DEFAULT_TOKENS)
        for name in projiziert:
            self.assertIn(name, BentoTokens.field_names())

    def test_host_brueckenwerte_bleiben_deckungsgleich(self):
        projiziert = dp.contract_values()
        host_werte = ui_design.bento_token_values()
        for name, wert in projiziert.items():
            self.assertEqual(host_werte[name], wert, name)
        self.assertEqual(host_werte["title_max_chars"], ui_design.TITLE_MAX_CHARS)
        self.assertEqual(host_werte["button_text_max_chars"], ui_design.BUTTON_TEXT_MAX_CHARS)
        self.assertEqual(BentoTokens.from_host(host_werte), DEFAULT_TOKENS)

    def test_host_layout_ueberschreibt_projektion_zuletzt(self):
        host_werte = ui_design.bento_token_values(card_padding_x=24, gap_default=16)
        self.assertEqual(host_werte["card_padding_x"], 24)
        self.assertEqual(host_werte["gap_default"], 16)
        tokens = BentoTokens.from_host(host_werte)
        self.assertEqual(tokens.card_padding_x, 24)
        self.assertEqual(tokens.gap_default, 16)

    def test_ausschlussliste_ist_begruendet(self):
        self.assertGreaterEqual(len(dc.EXCLUDED), 8)
        self.assertTrue(all(isinstance(t, str) and len(t) > 10 for t in dc.EXCLUDED.values()))

    def test_unbekannte_rolle_ist_ein_fehler(self):
        with self.assertRaises(KeyError):
            dc.role("space.nicht_vorhanden")

    def test_d125_dimensionale_rollen_und_zeilenhoehe(self):
        self.assertEqual(dc.DESIGN_CONTRACT_VERSION, 2)
        for name in (
            "space.hair", "inset.workspace", "inset.workspace_compact", "inset.card_relaxed", "inset.field",
            "row.compact", "row.navigation", "row.standard", "row.task", "row.table", "row.expanded",
            "control.min_target", "control.button", "control.toolbar_button", "control.field",
            "chrome.toolbar", "chrome.header_max", "chrome.footer", "surface.card_min_height",
            "width.control_min", "width.button_min", "width.field_standard",
            "width.nav_compact", "width.nav_regular", "width.card_min", "width.dialog_min",
            "width.content_min", "width.scrollbar_gutter", "width.scrollbar_min",
            "breakpoint.two_column", "breakpoint.three_column",
        ):
            self.assertIn(name, dc.ROLES)
        # row.compact: 28 px at standard font (linespace <= 20, icon=16 -> 16+4+4=24 <= 28)
        self.assertEqual(dc.row_height("row.compact", linespace=15, icon_height=16), 28)
        self.assertEqual(dc.row_height("row.compact", linespace=20, icon_height=16), 28)
        # Grows automatically when font/DPI increases beyond floor
        self.assertEqual(dc.row_height("row.compact", linespace=24, icon_height=16), 32)
        self.assertEqual(dc.row_height("row.standard", linespace=15, icon_height=16), 34)
        self.assertEqual(dc.row_height("row.table", linespace=15), 38)
        self.assertEqual(dc.row_height("row.table", linespace=34), 42)
        self.assertEqual(ui_design.ROW_HEIGHTS["compact"], 28)
        self.assertEqual(ui_design.ROW_HEIGHTS["navigation"], 30)
        self.assertEqual(ui_design.ROW_HEIGHTS["standard"], 34)
        self.assertEqual(ui_design.row_height("row.compact", linespace=15, icon_height=16), 28)
        with self.assertRaises(ValueError):
            dc.row_height("space.control", linespace=15)
        with self.assertRaises(ValueError):
            dc.row_height("row.compact", linespace=-1)
        with self.assertRaises(KeyError):
            dc.row_height("row.unbekannt", linespace=15)


if __name__ == "__main__":
    unittest.main()
