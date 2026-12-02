# SPDX-License-Identifier: MPL-2.0
"""Projektübersicht (Ecosystem E04): Kennzahlen nur aus belastbaren Feldern (T380)."""
import datetime as dt
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "glide"))
import project_dashboard as pd

HEUTE = dt.date(2026, 11, 28)


def punkt(i, done=False, done_at=None, due=None, importance=None):
    return {"id": f"p{i}", "text": f"Punkt {i}", "done": done, "done_at": done_at, "due": due, "importance": importance}


class Uebersicht(unittest.TestCase):
    def setUp(self):
        self.folders = [{"id": "a", "title": "Alpha", "parent_id": None}, {"id": "a1", "title": "Teil", "parent_id": "a"},
                        {"id": "b", "title": "Beta", "parent_id": None}]
        self.lists = [
            {"id": "l1", "list_kind": "tasks", "folder_id": "a", "items": [
                punkt(1, True, "2026-11-27T10:00"), punkt(2, True, "2026-11-18"), punkt(3, due="2026-11-20", importance="high"),
                punkt(4, due="2026-12-05")]},
            {"id": "l2", "list_kind": "tasks", "folder_id": "a1", "items": [punkt(5, importance="low"), punkt(6, True, None)]},
            {"id": "l3", "list_kind": "page", "folder_id": "b", "items": [punkt(7)]},
            {"id": "l4", "list_kind": "tasks", "folder_id": None, "items": [punkt(8, due="kaputt")]},
            {"id": "l5", "list_kind": "tasks", "folder_id": "b", "archived": True, "items": [punkt(9)]},
        ]

    def test_projekte_mit_unterordnern_ohne_seiten_und_archiv(self):
        s = pd.summary(self.lists, self.folders, HEUTE, no_project_title="Ohne")
        projekte = {p["id"]: p for p in s["projects"]}
        self.assertEqual(set(projekte), {"a", pd.NO_PROJECT})
        a = projekte["a"]
        self.assertEqual((a["open"], a["done"], a["overdue"], a["next_due"]), (3, 3, 1, "2026-12-05"))
        self.assertEqual(s["totals"], {"open": 4, "done": 3, "overdue": 1})
        self.assertEqual(s["projects"][-1]["title"], "Ohne")

    def test_erledigungen_und_woche_nur_mit_datum(self):
        s = pd.summary(self.lists, self.folders, HEUTE)
        self.assertEqual(s["completions"], {"2026-11-27": 1, "2026-11-18": 1})
        self.assertEqual(s["week"], {"last_7": 1, "previous_7": 1})

    def test_fristen_und_wichtigkeit(self):
        s = pd.summary(self.lists, self.folders, HEUTE)
        self.assertEqual([(x[1], x[3]) for x in s["due_soon"]], [("p4", 7)])
        self.assertEqual(s["importance"], {"high": 1, "none": 2, "low": 1})

    def test_zyklischer_ordnerbaum_haengt_nicht(self):
        ordner = [{"id": "x", "parent_id": "y", "title": "X"}, {"id": "y", "parent_id": "x", "title": "Y"}]
        s = pd.summary([{"id": "l", "list_kind": "tasks", "folder_id": "x", "items": [punkt(1)]}], ordner, HEUTE)
        self.assertEqual(s["totals"]["open"], 1)

    def test_home_preview_ranks_only_active_folders_and_limits_rows(self):
        projects = [
            {"id": "p1", "title": "Projekt 1", "open": 2, "overdue": 0, "next_due": None},
            {"id": "p2", "title": "Projekt 2", "open": 1, "overdue": 1, "next_due": None},
            {"id": "p3", "title": "Projekt 3", "open": 1, "overdue": 0, "next_due": "2026-12-01"},
            {"id": "done", "title": "Fertig", "open": 0, "overdue": 0, "next_due": None},
            {"id": pd.NO_PROJECT, "title": "Ohne Ordner", "open": 4, "overdue": 4, "next_due": None},
        ]
        total, preview = pd.active_preview(projects, limit=2)
        self.assertEqual(total, 3)
        self.assertEqual([project["id"] for project in preview], ["p2", "p3"])

    def test_missing_parent_does_not_create_an_unreachable_project(self):
        folders = [{"id": "a", "parent_id": "missing", "title": "Verwaist"}]
        lists = [{"id": "l", "folder_id": "a", "items": [punkt(1)]}]
        summary = pd.summary(lists, folders, HEUTE)
        self.assertEqual(summary["totals"]["open"], 1)
        self.assertEqual(pd.active_preview(summary["projects"]), (0, []))

    def test_leerer_bestand(self):
        s = pd.summary([], [], HEUTE)
        self.assertEqual((s["projects"], s["totals"], s["completions"]), ([], {"open": 0, "done": 0, "overdue": 0}, {}))
        self.assertEqual(s["knowledge_totals"], {"pages": 0, "notes": 0, "drawings": 0, "galleries": 0, "total": 0})

    def test_wissensdokumente_und_abschlussquote_je_projekt(self):
        lists = self.lists + [
            {"id": "k1", "list_kind": "note", "folder_id": "a", "items": []},
            {"id": "k2", "list_kind": "drawing", "folder_id": "a1", "items": []},
            {"id": "k3", "list_kind": "gallery", "folder_id": "a", "items": []},
            {"id": "k4", "list_kind": "page", "folder_id": "a", "archived": True, "items": []},
            {"id": "t_empty", "list_kind": "tasks", "folder_id": "b", "items": []},
        ]
        s = pd.summary(lists, self.folders, HEUTE)
        projekte = {p["id"]: p for p in s["projects"]}
        a = projekte["a"]
        self.assertEqual((a["pages"], a["notes"], a["drawings"], a["galleries"], a["knowledge_count"]),
                         (0, 1, 1, 1, 3))
        self.assertEqual(a["completion_rate"], 50.0)
        self.assertIsNone(projekte["b"]["completion_rate"])
        self.assertEqual(projekte["b"]["pages"], 1)
        self.assertEqual(s["knowledge_totals"], {"pages": 1, "notes": 1, "drawings": 1, "galleries": 1, "total": 4})

    def test_gesamtquote_none_ohne_aufgaben_und_gerundet(self):
        leer = pd.summary([], [], dt.date(2026, 1, 10))
        self.assertIsNone(leer["completion_rate"])
        s = pd.summary([{"id": "l", "list_kind": "tasks", "folder_id": "a", "items": [
            {"id": "1", "done": True}, {"id": "2"}, {"id": "3"}]}], [{"id": "a", "title": "A"}], dt.date(2026, 1, 10))
        self.assertEqual(s["completion_rate"], 33.3)
        alle = pd.summary([{"id": "l", "list_kind": "tasks", "folder_id": "a", "items": [{"id": "1", "done": True}]}],
                          [{"id": "a", "title": "A"}], dt.date(2026, 1, 10))
        self.assertEqual(alle["completion_rate"], 100.0)

    def test_abgeleitete_projektstatus_und_naechste_aktion(self):
        heute = dt.date(2026, 1, 10)
        s = pd.summary([
            {"id": "risk", "list_kind": "tasks", "folder_id": "a", "items": [
                punkt(1, due="2026-01-08", importance="medium"),
                punkt(2, due="2026-01-12", importance="high"),
            ]},
            {"id": "done", "list_kind": "tasks", "folder_id": "b", "items": [punkt(3, done=True, done_at="2026-01-10")]},
        ], [{"id": "a", "title": "A"}, {"id": "b", "title": "B"}], heute)
        projekte = {p["id"]: p for p in s["projects"]}
        self.assertEqual(projekte["a"]["status"], "at_risk")
        self.assertEqual(projekte["a"]["next_action"]["id"], "p1")
        self.assertTrue(projekte["a"]["next_action"]["overdue"])
        self.assertEqual(projekte["b"]["status"], "completed")
        self.assertIsNone(projekte["b"]["next_action"])


if __name__ == "__main__":
    unittest.main()
