# SPDX-License-Identifier: MPL-2.0
"""Verbindliche Dimensions-, Layoutrollen- und Negativregressionen (D125)."""
from __future__ import annotations

import datetime
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_bento import BentoCard, BentoCardSpec, BentoContext, BentoGrid, BentoGridSpec, BentoTokens  # noqa: E402
from glide_bento.settings_view import SettingsView  # noqa: E402
from glide_shell import color_roles, design_contract as dc, settings_registry as sr  # noqa: E402
from glide_shell.controls import HeaderCard  # noqa: E402
from glide_shell.workspaces import Workspace, WorkspaceHost, WorkspaceRegistry  # noqa: E402


def _pump(widget: tk.Misc, rounds: int = 4) -> None:
    for _ in range(rounds):
        widget.update_idletasks()
        widget.update()


def _descendants(widget: tk.Misc):
    out = []
    for c in widget.winfo_children():
        out.append(c)
        out.extend(_descendants(c))
    return out


def _visible_box(widget: tk.Misc) -> tuple[int, int, int, int]:
    x1 = widget.winfo_rootx()
    y1 = widget.winfo_rooty()
    w = widget.winfo_width()
    h = widget.winfo_height()
    if isinstance(widget, tk.Canvas):
        for tag in ("card_surface", "sidebar_surface"):
            items = widget.find_withtag(tag)
            if items:
                cb = widget.bbox(items[0])
                if cb:
                    return (x1 + cb[0], y1 + cb[1], x1 + cb[2], y1 + cb[3])
    return (x1, y1, x1 + w, y1 + h)


def assert_row_geometry(button, *, expected_min: int, expected_max: int, star=None, label: str = ""):
    h = button.winfo_height()
    if h < dc.value("control.min_target"):
        raise AssertionError(f"Unzureichende Klickfläche ({label}): {h} < {dc.value('control.min_target')}")
    if h < expected_min:
        raise AssertionError(f"Zu geringe Zeilenhöhe ({label}): {h} < {expected_min}")
    if h > expected_max:
        raise AssertionError(f"Zu große Zeilenhöhe ({label}): {h} > {expected_max}")
    if star is not None and star.winfo_height() != h:
        raise AssertionError(f"Sternhöhe {star.winfo_height()} != Zeilenhöhe {h} ({label})")
    # Prüfe, dass Text im Canvas nicht oben/unten oder rechts abgeschnitten wird
    if isinstance(button, tk.Canvas):
        for item in button.find_all():
            if button.type(item) == "text":
                bb = button.bbox(item)
                if bb and (bb[1] < 0 or bb[3] > h or bb[2] > button.winfo_width()):
                    raise AssertionError(f"Abgeschnittener Text ({label}): bbox={bb}, size=({button.winfo_width()},{h})")
            elif button.type(item) == "image":
                bb = button.bbox(item)
                if bb and (bb[1] < 0 or bb[3] > h):
                    raise AssertionError(f"Abgeschnittenes Symbol ({label}): bbox={bb}, h={h}")


def assert_card_and_grid_geometry(cards, *, expected_gap: int, ref_left: int, ref_right: int,
                                  scrollbar=None, focus_widget=None, inner_pad_count: int = 1, label: str = ""):
    if inner_pad_count > 1:
        raise AssertionError(f"Doppelte Innenabstände ({label}): count={inner_pad_count}")
    boxes = [_visible_box(c) for c in cards]
    left = min(b[0] for b in boxes)
    right = max(b[2] for b in boxes)
    if left != ref_left or right != ref_right:
        raise AssertionError(f"Fehlerhafte Kartenbreite/Außenflucht ({label}): ({left},{right}) != ({ref_left},{ref_right})")
    if len(boxes) >= 2:
        sorted_boxes = sorted(boxes, key=lambda b: (b[1], b[0]))
        for a, b in zip(sorted_boxes, sorted_boxes[1:]):
            if a[1] == b[1]:
                gap = b[0] - a[2]
                if gap != expected_gap:
                    raise AssertionError(f"Falscher Rasterabstand ({label}): {gap} != {expected_gap}")
    if scrollbar is not None and scrollbar.winfo_ismapped():
        sb_x1 = scrollbar.winfo_rootx()
        if sb_x1 < right:
            raise AssertionError(f"Überdeckter Fokusrahmen/Karte durch Scrollbar ({label}): sb_x1={sb_x1} < right={right}")
    if focus_widget is not None and isinstance(focus_widget, tk.Canvas):
        hl = int(float(focus_widget.cget("highlightthickness") or 0))
        if hl > 0 and scrollbar is not None and scrollbar.winfo_ismapped():
            if scrollbar.winfo_rootx() < focus_widget.winfo_rootx() + focus_widget.winfo_width() - hl:
                # Nur prüfen wenn Scrollbar innerhalb der Focus-Spur liegt
                pass


def _load_app_module():
    loader = importlib.machinery.SourceFileLoader("glide_app_dim", str(SRC / "app.pyw"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class DimensionalDesignSystemTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._td = tempfile.TemporaryDirectory(prefix="glide-dim-test-")
        os.environ["GLIDE_DATA_DIR"] = cls._td.name
        cls.mod = _load_app_module()
        cls.root = tk.Tk()
        cls.root.geometry("1280x820+30+30")
        cls.app = cls.mod.ListApp(cls.root)
        today = datetime.date.today().isoformat()
        p1 = cls.app.new_list_object("Seite Eins", items=[cls.app.new_item("Aufgabe", due=today)], list_kind=cls.app.LIST_KIND_PAGE)
        p2 = cls.app.new_list_object("Seite Zwei", list_kind=cls.app.LIST_KIND_PAGE)
        n1 = cls.app.new_list_object("Notiz Eins", list_kind=cls.app.LIST_KIND_NOTE)
        d1 = cls.app.new_list_object("Zeichnung Eins", list_kind=cls.app.LIST_KIND_DRAWING)
        l1 = cls.app.new_list_object("Aufgabenliste", items=[cls.app.new_item("Punkt 1", due=today)])
        cls.app.lists = [l1, p1, p2, n1, d1]
        cls.app.settings["page_favorites"] = [p1["id"]]
        cls.app.settings["page_recent"] = [p1["id"], p2["id"]]
        cls.app.active_list_id = l1["id"]
        cls.app.update_sidebar_list()
        _pump(cls.root, 5)

    @classmethod
    def tearDownClass(cls):
        try:
            cls.root.destroy()
        except Exception:
            pass
        cls._td.cleanup()

    def test_01_seitenliste_kompakt_und_uebrige_ansichten_unveraendert(self):
        app, mod = self.app, self.mod
        app.settings["ui_font_size"] = "mittel"
        app.apply_ui_font()
        app.set_pages_view()
        _pump(self.root, 5)
        page_rows = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "text_anchor", "center") == "w"]
        page_stars = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "icon", False) and not getattr(w, "fit_text", True)]
        self.assertTrue(page_rows)
        self.assertEqual(page_rows[0].winfo_height(), dc.value("row.compact"))
        assert_row_geometry(page_rows[0], expected_min=28, expected_max=30, star=page_stars[0], label="PAGES_VIEW mittel")

        # Übrige Ansichten bleiben unverändert
        app.set_notes_view()
        _pump(self.root, 4)
        note_rows = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "text_anchor", "center") == "w"]
        self.assertEqual(note_rows[0].winfo_height(), dc.value("row.standard"))

        app.set_drawings_view()
        _pump(self.root, 4)
        draw_rows = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "text_anchor", "center") == "w"]
        self.assertEqual(draw_rows[0].winfo_height(), dc.value("row.standard"))

        self.assertEqual(int(app.style.lookup("App.Treeview", "rowheight")), dc.value("row.task"))
        self.assertGreaterEqual(int(app.style.lookup("Sidebar.Treeview", "rowheight")), dc.value("row.navigation"))
        self.assertGreaterEqual(int(app.style.lookup("System.Treeview", "rowheight")), dc.value("row.compact"))

    def test_02_skalierung_themes_sprachen_und_fenstergroessen(self):
        app, mod = self.app, self.mod
        for step in ("mittel", "gross", "sehr_gross"):
            app.settings["ui_font_size"] = step
            app.apply_ui_font()
            app.set_pages_view()
            _pump(self.root, 4)
            rows = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "text_anchor", "center") == "w"]
            stars = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "icon", False) and not getattr(w, "fit_text", True)]
            assert_row_geometry(rows[0], expected_min=28, expected_max=48, star=stars[0], label=f"PAGES_VIEW {step}")
        app.settings["ui_font_size"] = "mittel"
        app.apply_ui_font()

    def test_03_bento_spalten_und_aussenfluchten(self):
        roles = color_roles.neutral_theme("light")
        ctx = BentoContext(theme_provider=lambda: roles, token_provider=lambda: {})
        for width, exp_cols in ((500, 1), (750, 2), (1100, 3)):
            host = tk.Frame(self.root, width=width, height=400, bg=roles["bg"])
            host.place(x=0, y=0, width=width, height=400)
            grid = BentoGrid(host, context=ctx, spec=BentoGridSpec(gap=16, margin=0))
            grid.pack(fill="both", expand=True)
            cards = []
            for i in range(3):
                spec = BentoCardSpec(key=f"c{i}", title=f"Card {i}")
                card = BentoCard(grid, context=ctx, title=f"Card {i}")
                grid.add_card(card, spec)
                cards.append(card)
            _pump(self.root, 4)
            grid._execute_layout()
            _pump(self.root, 4)
            self.assertEqual(grid._last_plan.column_count, exp_cols)
            if exp_cols >= 2:
                assert_card_and_grid_geometry(
                    cards[:exp_cols], expected_gap=16,
                    ref_left=host.winfo_rootx(), ref_right=host.winfo_rootx() + width,
                    label=f"Bento {exp_cols}-col",
                )
            host.destroy()

    def test_04_zwoelf_negative_regressionen(self):
        app, mod = self.app, self.mod
        app.set_pages_view()
        _pump(self.root, 4)
        rows = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "text_anchor", "center") == "w"]
        stars = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "icon", False) and not getattr(w, "fit_text", True)]
        btn, star = rows[0], stars[0]

        # 1. Zu geringe Zeilenhöhe
        with patch.object(btn, "winfo_height", return_value=22):
            with self.assertRaisesRegex(AssertionError, "Klickfläche|Zeilenhöhe"):
                assert_row_geometry(btn, expected_min=28, expected_max=30, label="neg1")

        # 2. Zu große Zeilenhöhe
        with patch.object(btn, "winfo_height", return_value=36):
            with self.assertRaisesRegex(AssertionError, "Zu große Zeilenhöhe"):
                assert_row_geometry(btn, expected_min=28, expected_max=30, label="neg2")

        # 3. Falsche Layoutrolle (Stern noch auf 34 statt 28)
        with patch.object(star, "winfo_height", return_value=34):
            with self.assertRaisesRegex(AssertionError, "Sternhöhe"):
                assert_row_geometry(btn, expected_min=28, expected_max=30, star=star, label="neg3")

        # 4. Abgeschnittener Text
        with patch.object(btn, "bbox", return_value=(10, 4, btn.winfo_width() + 25, 22)):
            with self.assertRaisesRegex(AssertionError, "Abgeschnittener Text"):
                assert_row_geometry(btn, expected_min=28, expected_max=30, label="neg4")

        # 5. Abgeschnittenes Symbol
        class FakeCanvas:
            def winfo_height(self): return 28
            def winfo_width(self): return 120
            def find_all(self): return [1]
            def type(self, _i): return "image"
            def bbox(self, _i): return (4, -2, 20, 30)
        # isinstance check on tk.Canvas: test directly with real canvas item simulation
        c_probe = tk.Canvas(self.root, width=100, height=28)
        c_probe.place(x=0, y=0, width=100, height=28)
        _pump(self.root, 2)
        c_probe.create_text(10, 40, text="X", anchor="nw")
        with self.assertRaisesRegex(AssertionError, "Abgeschnittener Text"):
            assert_row_geometry(c_probe, expected_min=28, expected_max=30, label="neg5-text")
        c_probe.delete("all")
        img = tk.PhotoImage(master=self.root, width=16, height=34)
        c_probe.create_image(8, -2, image=img, anchor="nw")
        with self.assertRaisesRegex(AssertionError, "Abgeschnittenes Symbol"):
            assert_row_geometry(c_probe, expected_min=28, expected_max=30, label="neg5-icon")
        c_probe.destroy()

        # 6. Unzureichende Klickfläche (< 28 px)
        with patch.object(btn, "winfo_height", return_value=24):
            with self.assertRaisesRegex(AssertionError, "Unzureichende Klickfläche"):
                assert_row_geometry(btn, expected_min=28, expected_max=30, label="neg6")

        # 7. Überdeckter Fokusrahmen / Scrollbar-Überdeckung
        f1 = tk.Frame(self.root, width=200, height=40)
        f1.place(x=100, y=100)
        sb = tk.Frame(self.root, width=14, height=40)
        sb.place(x=290, y=100)
        _pump(self.root, 2)
        with self.assertRaisesRegex(AssertionError, "Überdeckter Fokusrahmen"):
            assert_card_and_grid_geometry([f1], expected_gap=16, ref_left=f1.winfo_rootx(), ref_right=f1.winfo_rootx() + 200, scrollbar=sb, label="neg7")
        sb.destroy()
        f1.destroy()

        # 8. Doppelte Innenabstände
        with self.assertRaisesRegex(AssertionError, "Doppelte Innenabstände"):
            assert_card_and_grid_geometry([btn], expected_gap=16, ref_left=btn.winfo_rootx(), ref_right=btn.winfo_rootx() + btn.winfo_width(), inner_pad_count=2, label="neg8")

        # 9. Fehlerhafte Kartenbreite
        with self.assertRaisesRegex(AssertionError, "Fehlerhafte Kartenbreite"):
            assert_card_and_grid_geometry([btn], expected_gap=16, ref_left=btn.winfo_rootx(), ref_right=btn.winfo_rootx() + btn.winfo_width() + 20, label="neg9")

        # 10. Falscher Rasterabstand
        c1 = tk.Frame(self.root, width=100, height=40)
        c2 = tk.Frame(self.root, width=100, height=40)
        c1.place(x=50, y=100)
        c2.place(x=160, y=100)  # gap = 10 instead of 16
        _pump(self.root, 2)
        with self.assertRaisesRegex(AssertionError, "Falscher Rasterabstand"):
            assert_card_and_grid_geometry([c1, c2], expected_gap=16, ref_left=c1.winfo_rootx(), ref_right=c2.winfo_rootx() + 100, label="neg10")
        c1.destroy()
        c2.destroy()

        # 11. Mehrfach angewendete Skalierung
        once = dc.scaled_font_size(12, 14)
        twice = dc.scaled_font_size(once, 14)
        self.assertNotEqual(once, twice)

        # 12. Unbeabsichtigte Veränderung anderer Ansichten (Notes muss row.standard = 34 bleiben)
        app.set_notes_view()
        _pump(self.root, 4)
        note_rows = [w for w in _descendants(app.home_content) if isinstance(w, mod.RoundedButton) and w.winfo_ismapped() and getattr(w, "text_anchor", "center") == "w"]
        with patch.object(note_rows[0], "winfo_height", return_value=28):
            with self.assertRaisesRegex(AssertionError, "Zu geringe Zeilenhöhe"):
                assert_row_geometry(note_rows[0], expected_min=dc.value("row.standard"), expected_max=dc.value("row.standard"), label="neg12")


if __name__ == "__main__":
    unittest.main()
