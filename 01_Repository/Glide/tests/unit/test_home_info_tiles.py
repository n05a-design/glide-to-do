# SPDX-License-Identifier: MPL-2.0
"""WA-39-Pilot: Info-Kacheln ohne Tk und ohne ListApp prüfbar (D17)."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "glide"))
import home_info_tiles as tiles  # noqa: E402
import home_task_tiles  # noqa: E402
import i18n  # noqa: E402


class FakeUI:
    def __init__(self):
        self.log = []

    def card(self, parent, title):
        self.log.append(("card", title))
        return title

    def label(self, parent, text, size=None, color=None, **kw):
        self.log.append(("label", text, color))

    def action(self, parent, text, command, color):
        self.log.append(("action", text, command, color))


def commands(calls):
    names = tiles.InfoCommands.__slots__
    return tiles.InfoCommands(*[(lambda *a, n=n: calls.append((n, a))) for n in names])


def project(pid, **kw):
    base = {"id": pid, "title": f"P{pid}", "open": 2, "done": 1, "overdue": 1, "completion_rate": 12.5,
            "next_due": None, "next_action": None, "open_tasks": 2}
    base.update(kw)
    return base


class HomeInfoTilesTests(unittest.TestCase):
    def setUp(self):
        i18n.set_language("de")
        self.ui, self.calls = FakeUI(), []
        self.tiles = tiles.HomeInfoTiles(home_task_tiles.TileUI(self.ui.card, self.ui.label, self.ui.action,
                                                                None, None, None), commands(self.calls))

    def test_projektzeile_deutsch_mit_frist_und_naechstem_schritt(self):
        text = tiles.project_details(project("a", next_due="2026-12-24", next_action={"title": "Anrufen"}))
        self.assertEqual(
            text,
            "2 offen · 1 überfällig · 12,5 % erledigt · 1/3 erledigt · Nächste Frist: 24.12.2026 · Als Nächstes: Anrufen",
        )

    def test_projektzeile_mit_wissensdokumenten_de_und_en(self):
        self.assertEqual(
            tiles.project_details(project("b", done=3, open=2, knowledge_count=1)),
            "2 offen · 1 überfällig · 12,5 % erledigt · 3/5 erledigt · 1 Wissensdokument",
        )
        i18n.set_language("en")
        self.assertEqual(
            tiles.project_details(project("b", done=3, open=2, knowledge_count=4, next_action={"title": "Review"})),
            "2 open · 1 overdue · 12.5% complete · 3/5 done · Next: Review · 4 knowledge docs",
        )

    def test_projekt_aktion_haelt_nur_id(self):
        self.tiles.render_projects(None, {"projects": [project("x")]})
        aktion = next(e for e in self.ui.log if e[0] == "action" and e[1] == "Px")
        aktion[2]()
        self.assertEqual(self.calls, [("open_project", ("x",))])

    def test_projektfortschritt_leitet_istwerte_an_den_bento_host_weiter(self):
        progress = []
        self.tiles.project_progress = lambda *values: progress.append(values)
        self.tiles.render_projects(None, {"projects": [project("x", done=3)]})
        self.assertEqual(progress, [("Aktive Projekte", 3, 5)])

    def test_leere_projekte_betonen_uebersicht(self):
        self.tiles.render_projects(None, {"projects": []})
        self.assertIn(("label", "In Projektordnern sind keine Aufgaben offen.", "muted"), self.ui.log)
        self.assertEqual(self.ui.log[-1][3], "accent")

    def test_schnellerfassung_schreibgeschuetzt_ohne_aktionen(self):
        self.tiles.render_capture(None, read_only=True)
        self.assertFalse([e for e in self.ui.log if e[0] == "action"])

    def test_wissen_zaehlt_galerien_und_zeichnungen_als_dokumente(self):
        self.tiles.render_knowledge(None, {"pages": 3, "notes": 2, "galleries": 1, "drawings": 4})
        self.assertIn(("label", "3 Seiten · 2 Notizen · 5 Dokumente", "muted"), self.ui.log)
        self.assertEqual(len([e for e in self.ui.log if e[0] == "action"]), 3)


if __name__ == "__main__":
    unittest.main()
