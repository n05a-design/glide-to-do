# SPDX-License-Identifier: MPL-2.0
"""WA-62: Auswahlvertrag und gemeinsame Einplanung ohne Tk (T392)."""
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
import contextlib
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/glide"))
import task_selection as s


class Tree:
    """Kleiner Treeview-Ersatz: Eltern, Aufklappzustand, Auswahl."""

    def __init__(self, parents, closed=()):
        self.parents, self.closed = dict(parents), set(closed)
        self.selected, self.focused, self.moved = (), "", None

    def exists(self, identity):
        return identity in self.parents

    def parent(self, identity):
        return self.parents.get(identity, "")

    def item(self, identity, option):
        assert option == "open"
        return identity not in self.closed

    def selection(self):
        return self.selected

    def selection_set(self, ids):
        self.selected = tuple(ids)

    def focus(self, identity=None):
        if identity is None:
            return self.focused
        self.focused = identity

    def yview(self):
        return (0.25, 0.75)

    def yview_moveto(self, value):
        self.moved = value


class Change:
    def __init__(self, saved):
        self.saved, self.marked = saved, False

    def mark(self):
        self.marked = True


def app(tree, items, view="list", saved=True, read_only=False, lock=None, active="L"):
    change = Change(saved)
    host = SimpleNamespace(
        tree=tree, view_mode=view, TABLE_VIEW="table", workspace=SimpleNamespace(visible=False),
        active_list_id=active, _data_read_only=read_only, change=change,
        quick_plan_items=lambda ids: [items[i] for i in dict.fromkeys(ids) if i in items],
        refresh_data_lock=lambda: lock, see_unless_folded=mock.Mock(), sync_selection_bar=mock.Mock(),
        show_undo_toast=mock.Mock(), show_warning=mock.Mock(),
        relative_day_text=lambda day: day, planning_available_text=lambda day: "frei")

    @contextlib.contextmanager
    def item_change(ids, **options):
        host.change_call = (tuple(ids), options)
        yield change
    host.item_change = item_change
    return host


class VisibleIdsTest(unittest.TestCase):
    def test_keeps_order_and_drops_deleted_and_folded_rows(self):
        tree = Tree({"a": "", "b": "a", "c": "a", "d": "", "e": "d"}, closed={"d"})
        self.assertEqual(s.visible_ids(tree, ("c", "x", "e", "a", "b")), ["c", "a", "b"])

    def test_nested_fold_hides_grandchildren(self):
        tree = Tree({"a": "", "b": "a", "c": "b"}, closed={"a"})
        self.assertEqual(s.visible_ids(tree, ("a", "b", "c")), ["a"])


class SelectionRestoreTest(unittest.TestCase):
    def test_focus_falls_back_to_last_visible(self):
        tree = Tree({"a": "", "b": ""})
        host = app(tree, {})
        s.restore_selection(host, ("a", "gone", "b"), "gone")
        self.assertEqual((tree.selected, tree.focused), (("a", "b"), "b"))
        host.see_unless_folded.assert_called_once_with("b")

    def test_nothing_visible_leaves_tree_untouched(self):
        tree = Tree({})
        s.restore_selection(app(tree, {}), ("gone",), "gone")
        self.assertEqual(tree.selected, ())


class ScopeTest(unittest.TestCase):
    def test_regular_view_only_for_list_and_table_without_workspace(self):
        tree = Tree({})
        self.assertTrue(s.regular_view(app(tree, {}, "list")))
        self.assertTrue(s.regular_view(app(tree, {}, "table")))
        self.assertFalse(s.regular_view(app(tree, {}, "today")))
        host = app(tree, {})
        host.workspace.visible = True
        self.assertFalse(s.regular_view(host))
        self.assertIsNone(s.plan_scope(app(tree, {}, "today")))

    def test_changed_list_or_hidden_row_rejects_with_warning(self):
        items = {"a": {"id": "a"}, "b": {"id": "b"}}
        tree = Tree({"a": "", "b": "a"}, closed={"a"})
        host = app(tree, items)
        self.assertFalse(s.scope_valid(host, "L", ("a", "b")))
        host.show_warning.assert_called_once()
        tree.closed.clear()
        self.assertTrue(s.scope_valid(host, "L", ("a", "b")))
        self.assertFalse(s.scope_valid(host, "andere Liste", ("a", "b")))
        self.assertTrue(s.scope_valid(host, None, ("a",)))

    def test_ineligible_item_rejects(self):
        host = app(Tree({"a": "", "n": ""}), {"a": {"id": "a"}})
        self.assertFalse(s.scope_valid(host, "L", ("a", "n")))


class ApplyPlanTest(unittest.TestCase):
    def items(self):
        return {"a": {"id": "a", "kind": "task", "planned_date": None},
                "b": {"id": "b", "kind": "task", "planned_date": "2026-12-11"}}

    def test_one_transaction_sets_only_changed_and_restores_selection(self):
        items, tree = self.items(), Tree({"a": "", "b": ""})
        tree.selected, tree.focused = ("a", "b"), "a"
        host = app(tree, items)
        self.assertEqual(s.apply_plan(host, ["a", "b"], "2026-12-11", True), 1)
        ids, options = host.change_call
        self.assertEqual(ids, ("a",))
        self.assertTrue(options["rollback_failed"] and options["local"] and not options["restore"])
        self.assertEqual(items["a"]["planned_date"], "2026-12-11")
        self.assertEqual((tree.selected, tree.focused, tree.moved), (("a", "b"), "a", 0.25))
        host.show_undo_toast.assert_called_once()

    def test_save_failure_reports_zero_and_no_toast(self):
        host = app(Tree({"a": ""}), self.items(), saved=False)
        self.assertEqual(s.apply_plan(host, ["a"], "2026-12-12", True), 0)
        host.show_undo_toast.assert_not_called()

    def test_read_only_or_lost_lock_writes_nothing(self):
        for options in ({"read_only": True}, {"lock": False}):
            items = self.items()
            host = app(Tree({"a": ""}), items, **options)
            self.assertEqual(s.apply_plan(host, ["a"], "2026-12-12", True), 0)
            self.assertIsNone(items["a"]["planned_date"])
            self.assertFalse(hasattr(host, "change_call"))

    def test_unplan_and_no_change(self):
        items = self.items()
        host = app(Tree({"a": "", "b": ""}), items)
        self.assertEqual(s.apply_plan(host, ["a"], None, False), 0)
        self.assertEqual(s.apply_plan(host, ["b"], None, True), 1)
        self.assertIsNone(items["b"]["planned_date"])

    def test_plan_labels_cover_all_choices(self):
        import planning
        self.assertEqual(set(s.plan_labels()), {choice for choice, _ in planning.CHOICES})


class ScheduleSyncTest(unittest.TestCase):
    """Gestaute Auswahlereignisse laufen als ein Abgleich (Messlauf-Hang, 11.12.2026)."""

    def test_events_are_coalesced_into_one_sync(self):
        pending = []
        host = SimpleNamespace(
            _after_ids=set(), sync_selection_bar=mock.Mock(), tree=LineTree({}), CONTINUATION_IID_MARKER="::line",
            root=SimpleNamespace(after_idle=lambda fn: pending.append(fn) or len(pending)),
            _register_after=lambda job: (host._after_ids.add(job), job)[1])
        for _ in range(600):
            s.schedule_sync(host)
        self.assertEqual(len(pending), 1)
        host.sync_selection_bar.assert_not_called()
        pending[0]()
        host.sync_selection_bar.assert_called_once_with()
        self.assertIsNone(host._selection_bar_job)
        self.assertEqual(host._after_ids, set())
        s.schedule_sync(host)
        self.assertEqual(len(pending), 2, "nach dem Lauf ist ein neuer Abgleich möglich")


class LineTree:
    """Treeview-Ersatz mit Tags für mehrzeilige Punkte."""

    def __init__(self, rows, selected=()):
        self.tags, self.selected = {row: set(tags) for row, tags in rows.items()}, selected

    def selection(self):
        return self.selected

    def exists(self, row):
        return row in self.tags

    def tag_has(self, tag):
        return tuple(row for row, tags in self.tags.items() if tag in tags)


class MarkLines(unittest.TestCase):
    def test_whole_item_is_marked_and_released(self):
        tree = LineTree({"a": (), "a::line1": ("continuation",), "a::line2": ("continuation",),
                         "b": (), "b::line1": ("continuation",)}, selected=("a",))
        colors = mock.Mock()
        app = SimpleNamespace(tree=tree, CONTINUATION_IID_MARKER="::line", sync_row_action_colors=colors,
                              _tree_tag_add=lambda t, tag, row: t.tags[row].add(tag),
                              _tree_tag_remove=lambda t, tag, row: t.tags[row].discard(tag))
        s.mark_lines(app)
        self.assertEqual(set(tree.tag_has("selected_line")), {"a::line1", "a::line2"})
        s.mark_lines(app)
        self.assertEqual(colors.call_count, 1, "ohne Änderung keine neue Färbung")
        tree.selected = ("a::line2",)
        s.mark_lines(app)
        self.assertEqual(set(tree.tag_has("selected_line")), {"a", "a::line1"})
        tree.selected = ()
        s.mark_lines(app)
        self.assertEqual(tree.tag_has("selected_line"), ())


if __name__ == "__main__":
    unittest.main()
