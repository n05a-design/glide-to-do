# SPDX-License-Identifier: MPL-2.0
"""T421: Tk-freie Regeln der Übersichten (Suche, Zeitraumknopf, Hinweisreihe, Fußaktionen)."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src/glide"))
import overview_pages as pages


def row(name, hint=None):
    return None, name, None, hint


class Suche(unittest.TestCase):
    SECTIONS = [("Zuletzt", [row("Packliste", "Fotobuch"), row("Lageplan")], "leer"),
                ("Weitere", [row("Wegbeschreibung", "Stadtlicht")], "leer", ("Neu", None))]

    def test_empty_query_keeps_everything(self):
        self.assertEqual(pages.matching_sections(self.SECTIONS, "  "), self.SECTIONS)

    def test_all_words_must_match_name_or_hint(self):
        self.assertEqual([[r[1] for r in s[1]] for s in pages.matching_sections(self.SECTIONS, "FOTO pack")], [["Packliste"]])
        self.assertEqual(pages.matching_sections(self.SECTIONS, "pack weg"), [])

    def test_section_keeps_its_empty_action(self):
        self.assertEqual(pages.matching_sections(self.SECTIONS, "weg")[0][2:], ("leer", ("Neu", None)))

    def test_library_entries_match_by_title(self):
        entries = [("list", {"title": "Packliste"}), ("folder", {"title": None}), ("folder", {"title": "Reisen"})]
        self.assertEqual(pages.matching_entries(entries, "reis"), entries[2:])
        self.assertEqual(pages.matching_entries(entries, ""), entries)


class Platz(unittest.TestCase):
    def test_period_becomes_a_symbol_only_without_room(self):
        self.assertFalse(pages.period_button_layout(1, 200, 190, 44, 150))
        self.assertFalse(pages.period_button_layout(540, 200, 190, 44, 150))
        self.assertTrue(pages.period_button_layout(539, 200, 190, 44, 150))

    def test_banner_actions_beside_below_or_stacked(self):
        self.assertEqual(pages.banner_rows(512, 200, [150, 150]), 0)
        self.assertEqual(pages.banner_rows(511, 200, [150, 150]), 2)
        self.assertEqual(pages.banner_rows(305, 200, [150, 150]), 1)

    def test_path_keeps_the_nearest_folder(self):
        self.assertEqual(pages.fit_path("Reise › Vorbereitung", len, 20), "Reise › Vorbereitung")
        self.assertEqual(pages.fit_path("Stadtlicht › Reise › Planung", len, 20), "… › Reise › Planung")
        self.assertEqual(pages.fit_path("Reise › Vorbereitung", len, 10), "… › Vorbe…")
        self.assertEqual(pages.fit_path("Strg+Umschalt+K", len, 6), "Strg+…")

    def test_table_columns_move_together(self):
        self.assertEqual(pages.table_gap(500, 300, 6), 18)
        self.assertEqual(pages.table_gap(350, 300, 6), 10)
        self.assertEqual(pages.table_gap(200, 300, 6), 6)

    def test_low_window_moves_later_actions_into_more(self):
        specs = tuple((str(number), None, "muted", 100) for number in range(5))
        app = SimpleNamespace(height_density=lambda: "minimal")
        short = pages.compact_actions(app, specs)
        self.assertEqual(short[:2], specs[:2])
        self.assertEqual(len(short), 3)
        # Gleiche Aktionen ergeben denselben Befehl: Die Reihe wird nicht neu gebaut.
        self.assertEqual(pages.compact_actions(app, specs), short)
        confirming = specs[:4] + (("Übernehmen", None, "confirm", 100),)
        self.assertEqual([spec[0] for spec in pages.compact_actions(app, confirming)][:2], ["0", "Übernehmen"])
        self.assertEqual(pages.compact_actions(app, specs[:3]), specs[:3])
        self.assertEqual(pages.compact_actions(SimpleNamespace(height_density=lambda: "full"), specs), specs)
        # Am Mac nennt Tk während der Größenänderung noch die alte Höhe; es zählt die gemeldete Stufe.
        self.assertEqual(pages.compact_actions(SimpleNamespace(height_density=lambda: "minimal", _height_density="full"), specs), specs)
        app = SimpleNamespace(height_density=lambda: "full", _height_density="minimal")
        self.assertEqual(len(pages.compact_actions(app, specs)), 3)


if __name__ == "__main__":
    unittest.main()
