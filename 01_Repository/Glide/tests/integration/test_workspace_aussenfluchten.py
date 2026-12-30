# SPDX-License-Identifier: MPL-2.0
"""Verbindliche Außenfluchten-, Viewport- und Negativregressionen (30.12.2026).

Prüft tatsächlich sichtbare Kartenaußenkanten (nicht nur Tokenwerte),
Scrollbar-Gutter, leere Container (Actionbar, BentoGrid._header_frame),
alle acht verpflichtenden Negativregressionen (Rot/Grün-Nachweis) sowie
eine repräsentative Matrix über Shell, Bento, SettingsView und Glide ListApp.
"""
from __future__ import annotations

import importlib.machinery
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_bento import BentoCard, BentoCardSpec, BentoContext, BentoGrid, BentoGridSpec, BentoTokens  # noqa: E402
from glide_bento.settings_view import SettingsView  # noqa: E402
from glide_shell import color_roles, settings_registry as sr  # noqa: E402
from glide_shell.controls import HeaderCard  # noqa: E402
from glide_shell.custom_controls import ThemedAutoScrollbar, margin_scrollbar_geometry  # noqa: E402
from glide_shell.workspaces import Workspace, WorkspaceHost, WorkspaceRegistry  # noqa: E402


def _pump(widget, rounds=4):
    for _ in range(rounds):
        widget.update_idletasks()
        widget.update()


def _bounds(widget):
    x1 = widget.winfo_rootx()
    y1 = widget.winfo_rooty()
    w = widget.winfo_width()
    h = widget.winfo_height()
    return (x1, y1, x1 + w, y1 + h)


def _visible_surface_bounds(widget):
    """Liefert tatsächlich sichtbare Außenkanten (Canvas-Kartenfläche falls vorhanden, sonst Widget-Grenzen)."""
    x1, y1, x2, y2 = _bounds(widget)
    if isinstance(widget, tk.Canvas):
        for tag in ("card_surface", "sidebar_surface"):
            items = widget.find_withtag(tag)
            if items:
                cb = widget.bbox(items[0])
                if cb:
                    # Canvas-Polygon liegt innerhalb [0..w, 0..h]
                    return (x1 + cb[0], y1 + cb[1], x1 + cb[2], y1 + cb[3])
    return (x1, y1, x2, y2)


def assert_outer_alignment(
    left_ref,
    right_ref,
    content_cards,
    *,
    nav_widget=None,
    scrollbar=None,
    host_window=None,
    actionbar=None,
    bento_grid=None,
    max_delta=0,
):
    """Zentraler Sichtkanten-Prüfer für Außenfluchten, Scrollbar-Gutter und leere Container."""
    ref_x1, _ry1, ref_x2, _ry2 = _visible_surface_bounds(left_ref)
    if right_ref is not left_ref:
        _, _, ref_x2, _ = _visible_surface_bounds(right_ref)

    if nav_widget is not None and nav_widget.winfo_ismapped():
        nav_x1, _, nav_x2, _ = _visible_surface_bounds(nav_widget)
        if abs(nav_x1 - ref_x1) > max_delta:
            raise AssertionError(f"Linke Navigationsflucht verletzt: nav_x1={nav_x1} != ref_x1={ref_x1}")
    else:
        nav_x2 = None

    if not content_cards:
        raise AssertionError("Keine sichtbaren Inhaltskarten übergeben")

    card_boxes = [_visible_surface_bounds(c) for c in content_cards]
    cards_left = min(b[0] for b in card_boxes)
    cards_right = max(b[2] for b in card_boxes)

    if nav_x2 is None and abs(cards_left - ref_x1) > max_delta:
        raise AssertionError(f"Linke Inhaltsflucht (ohne Navigation) verletzt: cards_left={cards_left} != ref_x1={ref_x1}")
    if abs(cards_right - ref_x2) > max_delta:
        raise AssertionError(f"Rechte Inhaltsflucht verletzt: cards_right={cards_right} != ref_x2={ref_x2}")

    # Prüfe auf innere zu schmale Karte in einem Container (Regel: Karte füllt ihre Rasterrolle)
    for card, box in zip(content_cards, card_boxes):
        master = card.master
        if master is not None and master.winfo_ismapped():
            mx1, _, mx2, _ = _bounds(master)
            # Wenn nur eine Spalte / voller Streifen vorliegt, darf die sichtbare Karte nicht schmaler als ihr Träger sein
            if box[0] - mx1 > max_delta + 2 or mx2 - box[2] > max_delta + 2:
                if getattr(card, "spec", None) is None or getattr(card.spec, "span", 1) in ("full", "wide"):
                    raise AssertionError(f"Karte füllt ihren Container nicht: card={box}, master=({mx1},{mx2})")

    if scrollbar is not None and scrollbar.winfo_ismapped():
        sb_x1, sb_y1, sb_x2, sb_y2 = _bounds(scrollbar)
        if sb_x2 - sb_x1 < 8:
            raise AssertionError(f"Scrollbar-Breite zu klein für Bedienung: {sb_x2 - sb_x1}")
        if host_window is not None:
            wx1, _, wx2, _ = _bounds(host_window)
            if sb_x2 > wx2 or sb_x1 < wx1:
                raise AssertionError(f"Scrollbar außerhalb des Fensters abgeschnitten: sb=({sb_x1},{sb_x2}) win=({wx1},{wx2})")
        for box in card_boxes:
            if not (sb_x2 <= box[0] or sb_x1 >= box[2] or sb_y2 <= box[1] or sb_y1 >= box[3]):
                raise AssertionError(f"Scrollbar überlagert Inhaltskarte: sb={(sb_x1, sb_y1, sb_x2, sb_y2)} card={box}")

    assert_empty_rows(actionbar=actionbar, bento_grid=bento_grid)


def assert_empty_rows(*, actionbar=None, bento_grid=None):
    """Prüft die vertikale Resthöhe unabhängig von Navigation und Spaltenzahl."""
    if actionbar is not None:
        if not actionbar.winfo_children() and actionbar.winfo_ismapped() and actionbar.winfo_height() > 0:
            raise AssertionError(f"Leere Actionbar beansprucht Höhe {actionbar.winfo_height()} px")

    if bento_grid is not None and bento_grid._header_frame is not None:
        if not bento_grid._header_frame.winfo_children() and bento_grid._header_frame.winfo_ismapped():
            raise AssertionError(f"Leerer Bento-_header_frame ist gemappt (Höhe {bento_grid._header_frame.winfo_height()} px)")


class _TkBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls._root = tk.Tk()
        except tk.TclError as exc:
            if os.environ.get("GLIDE_REQUIRE_TK") == "1":
                raise
            raise unittest.SkipTest(f"Tk nicht verfügbar: {exc}")
        cls._root.withdraw()

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "_root", None) is not None:
            cls._root.destroy()
            cls._root = None

    def new_win(self, geom="960x680+20+20"):
        win = tk.Toplevel(self._root)
        win.geometry(geom)
        self.addCleanup(lambda: win.destroy() if win.winfo_exists() else None)
        return win


class NegativeRegressionTests(_TkBase):
    """Alle 8 verbindlichen isolierten Negativregressionen (Rot/Grün-Nachweis)."""

    def _make_reg(self, long=True):
        extra = [sr.Setting(f"neg.k{i}", "bool", False, "notes", f"Opt {i}", category="app") for i in range(18)] if long else []
        reg = sr.SettingsRegistry(sr.shell_settings() + extra, categories=sr.standard_categories())
        for card in sr.shell_cards():
            reg.register_card(card)
        if long:
            reg.register_card(sr.SettingsCard("app", "notes", "Notes", order=1))
        return reg

    def test_negative_1_separately_reserved_scrollbar_steals_width(self):
        win = self.new_win("900x600+20+20")
        reg = self._make_reg(long=True)
        sv = SettingsView(win, BentoContext(), reg, sr.SettingsDraft(reg, {}), language="de")
        sv.pack(fill="both", expand=True)
        sv.select("app")
        _pump(win)
        # Grün auf korrigierter Implementierung
        assert_outer_alignment(sv.header_card, sv.header_card, [sv.category_card], nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win)
        # Rot: Scrollbar separat rechts packen reduziert Content-Breite
        with patch.object(sv.scrollbar, "place_in_margin", lambda *_a, **_kw: (0, 0, 0)):
            sv.scrollbar.place_forget()
            sv.canvas.pack_forget()
            sv.scrollbar.pack(side="right", fill="y")
            sv.canvas.pack(side="left", fill="both", expand=True)
            _pump(win, 6)
            with self.assertRaisesRegex(AssertionError, "^Rechte Inhaltsflucht verletzt"):
                assert_outer_alignment(sv.header_card, sv.header_card, [sv.category_card], nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win)

    def test_negative_2_double_workspace_padding(self):
        win = self.new_win("800x500+20+20")
        roles = color_roles.neutral_theme("light")
        header = HeaderCard(win, roles, radius=12, padding_x=18, padding_y=15)
        tk.Label(header.identity, text="Header", bg=roles["card"]).pack(anchor="w")
        header.pack(fill="x", padx=16, pady=(16, 8))
        outer = tk.Frame(win, bg=roles["bg"])
        outer.pack(fill="both", expand=True, padx=16)
        inner_wrap = tk.Frame(outer, bg=roles["bg"])
        inner_wrap.pack(fill="both", expand=True, padx=16)  # doppeltes Padding!
        card = BentoCard(inner_wrap, BentoContext(theme=color_roles.complete(roles)), title="Card")
        card.pack(fill="x")
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^Linke Inhaltsflucht"):
            assert_outer_alignment(header, header, [card], host_window=win)

    def test_negative_3_extra_canvas_highlight_border(self):
        win = self.new_win("800x500+20+20")
        roles = color_roles.neutral_theme("light")
        header = HeaderCard(win, roles, radius=12, padding_x=18, padding_y=15)
        tk.Label(header.identity, text="Header", bg=roles["card"]).pack(anchor="w")
        header.pack(fill="x", padx=16, pady=(16, 8))
        canvas = tk.Canvas(win, bg=roles["bg"], bd=0, highlightthickness=4)
        canvas.pack(fill="both", expand=True, padx=16)
        body = tk.Frame(canvas, bg=roles["bg"])
        item = canvas.create_window((0, 0), window=body, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(item, width=max(1, e.width - 8)))
        card = BentoCard(body, BentoContext(theme=color_roles.complete(roles)), title="Card")
        card.pack(fill="x")
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^(Linke|Rechte) Inhaltsflucht"):
            assert_outer_alignment(header, header, [card], host_window=win)

    def test_negative_4_wide_container_narrow_visible_card(self):
        win = self.new_win("800x500+20+20")
        roles = color_roles.neutral_theme("light")
        header = HeaderCard(win, roles, radius=12, padding_x=18, padding_y=15)
        tk.Label(header.identity, text="Header", bg=roles["card"]).pack(anchor="w")
        header.pack(fill="x", padx=16, pady=(16, 8))
        container = tk.Frame(win, bg=roles["bg"])
        container.pack(fill="both", expand=True, padx=16)
        narrow = BentoCard(container, BentoContext(theme=color_roles.complete(roles)), title="Narrow", spec=BentoCardSpec("n", span="full"))
        narrow.pack(anchor="w", padx=(0, 60))
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^Rechte Inhaltsflucht verletzt"):
            assert_outer_alignment(header, header, [narrow], host_window=win)

    def test_negative_5_empty_actionbar_residual_height(self):
        win = self.new_win("800x500+20+20")
        roles = color_roles.neutral_theme("light")
        wh = WorkspaceHost(
            win,
            WorkspaceRegistry([Workspace("a", "Alpha", lambda p, _h: tk.Frame(p, bg=roles["bg"]), actions=())]),
            roles, show_actionbar=True, toggle_in_actionbar=False, show_status=False,
        )
        wh.pack(fill="both", expand=True)
        wh.show("a")
        _pump(win)
        # Grün auf korrigiertem WorkspaceHost
        self.assertFalse(wh.actionbar.winfo_ismapped())
        assert_empty_rows(actionbar=wh.actionbar)
        # Rot: erzwungene leere Actionbar mit Restfläche
        wh.actionbar.configure(height=24)
        wh.actionbar.pack(side="top", fill="x", before=wh.area)
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^Leere Actionbar beansprucht Höhe"):
            assert_empty_rows(actionbar=wh.actionbar)

    def test_negative_6_empty_bento_header_frame_height(self):
        win = self.new_win("800x500+20+20")
        grid = BentoGrid(win, BentoContext())
        grid.pack(fill="both", expand=True)
        card = BentoCard(grid, BentoContext(), title="C")
        grid.add_card(card)
        _pump(win)
        grid.reflow()
        _pump(win)
        self.assertFalse(grid._header_frame.winfo_ismapped())
        assert_empty_rows(bento_grid=grid)
        # Rot: leerer Kompatibilitätsrahmen gepackt
        grid._header_frame.pack(side="top", fill="x", before=grid._columns_frame)
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^Leerer Bento-_header_frame ist gemappt"):
            assert_empty_rows(bento_grid=grid)

    def test_negative_7_layout_jump_on_scrollability_toggle(self):
        win = self.new_win("900x600+20+20")
        reg = self._make_reg(long=True)
        sv = SettingsView(win, BentoContext(), reg, sr.SettingsDraft(reg, {}), language="de")
        sv.pack(fill="both", expand=True)
        sv.select("general")  # nicht scrollbar
        _pump(win)
        w_short = sv.category_card.winfo_width()
        sv.select("app")  # scrollbar
        _pump(win)
        w_long = sv.category_card.winfo_width()
        self.assertEqual(w_short, w_long, "Korrigierte SettingsView darf keinen Breiten-Layoutsprung erzeugen")
        # Rot: simulierter Breitensprung beim Wechsel zu scrollbarer Kategorie
        with patch.object(sv.scrollbar, "place_in_margin", lambda *_a, **_kw: (0, 0, 0)):
            sv.scrollbar.place_forget()
            sv.canvas.pack_forget()
            sv.scrollbar.pack(side="right", fill="y")
            sv.canvas.pack(side="left", fill="both", expand=True)
            _pump(win, 6)
            w_broken = sv.category_card.winfo_width()
            self.assertLess(w_broken, w_short, 'Separat gepackte Scrollbar muss Platz von der Karte abziehen')

    def test_negative_8_misplaced_scrollbar_overlaps_card(self):
        win = self.new_win("900x600+20+20")
        reg = self._make_reg(long=True)
        sv = SettingsView(win, BentoContext(), reg, sr.SettingsDraft(reg, {}), language="de")
        sv.pack(fill="both", expand=True)
        sv.select("app")
        _pump(win)
        assert_outer_alignment(sv.header_card, sv.header_card, [sv.category_card], nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win)
        # Rot: Scrollbar zu weit links platziert, überdeckt Karte
        sv.scrollbar.place(relx=1.0, x=-40, rely=0.0, anchor="ne", relheight=1.0, width=14)
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^Scrollbar überlagert Inhaltskarte"):
            assert_outer_alignment(sv.header_card, sv.header_card, [sv.category_card], nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win)


class WorkspaceAlignmentMatrixTests(_TkBase):
    """Repräsentative Matrix über Navigation, Scrollbedarf, Fenstergrößen, Spalten, Themen, DE/EN, Schriften."""

    def test_settings_view_matrix_zero_offset_and_usability(self):
        themes = {
            "light": {},
            "dark": {
                "card_bg": "#2C2C2E", "canvas_bg": "#1C1C1E", "card_border": "#3A3A3C",
                "text_primary": "#F2F2F7", "text_secondary": "#D1D1D6", "text_muted": "#A1A1A6",
                "accent": "#0A84FF", "line": "#48484A", "input": "#3A3A3C", "hover": "#3A3A3C",
                "focus": "#0A84FF", "warning": "#FF9F0A", "danger": "#FF453A", "button_bg": "#3A3A3C",
            },
        }
        extra = [sr.Setting(f"m.k{i}", "bool", False, "notes", f"Eintrag {i}", category="app") for i in range(18)]
        reg = sr.SettingsRegistry(sr.shell_settings() + extra, categories=sr.standard_categories())
        for card in sr.shell_cards():
            reg.register_card(card)
        reg.register_card(sr.SettingsCard("app", "notes", "Notes", order=1))

        for geom, theme_key, lang, font_size in [
            ("640x510+20+20", "light", "de", 10),
            ("1000x740+20+20", "dark", "en", 13),
        ]:
            with self.subTest(geom=geom, theme=theme_key, lang=lang, font_size=font_size):
                win = self.new_win(geom)
                ctx = BentoContext(
                    theme=themes[theme_key],
                    tokens=BentoTokens(font_size_body=font_size),
                )
                sv = SettingsView(win, ctx, reg, sr.SettingsDraft(reg, {}), language=lang, on_close=lambda: None)
                sv.pack(fill="both", expand=True)
                sv.select("general")
                _pump(win)
                w_short = sv.category_card.winfo_width()
                assert_outer_alignment(sv.header_card, sv.header_card, [sv.category_card], nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win)
                assert_outer_alignment(sv.actions_card, sv.actions_card, [sv.category_card], nav_widget=sv.nav)

                sv.select("app")
                _pump(win)
                self.assertEqual(sv.category_card.winfo_width(), w_short)
                self.assertEqual(sv.scrollbar.winfo_manager(), "place")
                assert_outer_alignment(sv.header_card, sv.header_card, [sv.category_card], nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win)
                # Scrollbar klickbar/ziehbar + Tastatur/Mausrad funktionsfähig
                from glide_shell.workspaces import ScrollRouter
                self.assertTrue(sv.scrollbar.is_scrollable())
                win.focus_force()
                sv.canvas.focus_set()
                _pump(win, 2)
                sv.canvas.event_generate("<Next>")
                _pump(win, 2)
                self.assertGreater(sv.canvas.yview()[0], 0.0)
                sv.canvas.event_generate("<Home>")
                _pump(win, 2)
                self.assertEqual(sv.canvas.yview()[0], 0.0)
                ScrollRouter.for_widget(sv.canvas).route(sv.canvas, 4)
                _pump(win, 2)
                self.assertGreater(sv.canvas.yview()[0], 0.0)
                sv.scrollbar._moveto_from_thumb_y(0, 4, 200, 30)
                _pump(win, 2)
                self.assertEqual(sv.canvas.yview()[0], 0.0)

                sv.search("Eintrag")
                _pump(win)
                assert_outer_alignment(sv.header_card, sv.header_card, [sv.results_card], nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win)

    def test_shell_host_and_bento_grid_columns_and_nav_states(self):
        win = self.new_win("1120x740+20+20")
        roles = color_roles.neutral_theme("light")
        header = HeaderCard(win, roles, radius=12, padding_x=18, padding_y=15)
        tk.Label(header.identity, text="Reference", bg=roles["card"]).pack(anchor="w")
        header.pack(fill="x", padx=16, pady=(16, 10))

        ctx = BentoContext(theme=color_roles.complete(roles), tokens=BentoTokens(card_min_width=260, gap_relaxed=16))
        grid_holder = {}

        def build_view(area, _host):
            g = BentoGrid(area, ctx)
            for idx in range(3):
                c = BentoCard(g, ctx, title=f"Card {idx}", spec=BentoCardSpec(f"c{idx}", order=idx))
                tk.Label(c.body, text="Inhalt", bg=c.fill_color).pack(anchor="w")
                g.add_card(c)
            grid_holder["grid"] = g
            return g

        wh = WorkspaceHost(
            win,
            WorkspaceRegistry([Workspace("w1", "Eins", build_view, actions=())]),
            roles,
            show_actionbar=True,
            toggle_in_actionbar=False,
            show_status=False,
        )
        wh.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        wh.show("w1")
        _pump(win)
        grid = grid_holder["grid"]
        grid.reflow()
        _pump(win)

        for state in ("expanded", "compact", "hidden"):
            wh.set_sidebar_state(state, persist=False)
            _pump(win)
            grid.reflow()
            _pump(win)
            cards = [w for _, w in grid._cards]
            assert_outer_alignment(
                header, header, cards,
                nav_widget=wh.sidebar if state != "hidden" else None,
                host_window=win,
                actionbar=wh.actionbar,
                bento_grid=grid,
            )


class ProductiveGlideAlignmentTests(_TkBase):
    """Prüft den produktiven Glide-Host (ListApp, Home, Listen, Tabellen, Compact Mode, SettingsDialog)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls._data_dir = tempfile.TemporaryDirectory(prefix="glide-align-")
        cls._env_patch = patch.dict(os.environ, {"GLIDE_DATA_DIR": cls._data_dir.name, "GLIDE_TEST_MODE": "1"})
        cls._env_patch.start()
        loader = importlib.machinery.SourceFileLoader("glide_align_app", str(SRC / "app.pyw"))
        spec = importlib.util.spec_from_loader(loader.name, loader)
        cls.mod = importlib.util.module_from_spec(spec)
        sys.modules[loader.name] = cls.mod
        loader.exec_module(cls.mod)

    @classmethod
    def tearDownClass(cls):
        cls._env_patch.stop()
        cls._data_dir.cleanup()
        super().tearDownClass()

    def test_listapp_outer_alignment_and_scrollbar_bounds(self):
        win = self.new_win("1280x840+20+20")
        app = self.mod.ListApp(win)
        self.addCleanup(app.release_data_lock)
        self.addCleanup(app.cancel_pending_callbacks)
        _pump(win, 5)

        for geom, sb_state in [("1280x840+20+20", "expanded"), ("1280x840+20+20", "compact"), ("900x700+20+20", "hidden")]:
            win.geometry(geom)
            app.workspace_host.set_sidebar_state(sb_state, persist=False)
            _pump(win, 4)
            for fn in (app.set_home_view, app.set_today_view, app.set_table_view, app.set_pages_view, lambda: app.set_active_list(app.lists[0]["id"])):
                fn()
                _pump(win, 3)
                if app.view_mode in (app.HOME_VIEW, app.PAGES_VIEW):
                    children = [w for w in app.home_content.winfo_children() if w.winfo_ismapped()]
                    sb = app.home_scrollbar if app.home_scrollbar.winfo_ismapped() else None
                    assert_outer_alignment(app.header_card, app.header_card, children, scrollbar=sb, host_window=win)
                else:
                    assert_outer_alignment(app.header_card, app.header_card, [app.list_frame_outer], host_window=win)

        # Compact-Mode: home_scrollbar bleibt vollständig innerhalb des Fensters (kein Clipping)
        app.set_home_view()
        app.enter_compact_mode()
        win.geometry("520x620+20+20")
        _pump(win, 4)
        if app.home_scrollbar.winfo_ismapped():
            sb_x1, _, sb_x2, _ = _bounds(app.home_scrollbar)
            wx1, _, wx2, _ = _bounds(win)
            self.assertLessEqual(sb_x2, wx2)
            self.assertGreaterEqual(sb_x1, wx1)
        app.leave_compact_mode()
        _pump(win, 3)

        # Produktiver SettingsDialog in ListApp: 0 px Rechts-/Linksversatz
        def inspect_dlg(dlg):
            _pump(dlg, 4)
            sv = dlg.settings_view
            assert_outer_alignment(
                sv.header_card, sv.header_card, [sv.category_card],
                nav_widget=sv.nav,
                scrollbar=sv.scrollbar if sv.scrollbar.winfo_ismapped() else None,
                host_window=dlg,
            )
            dlg.destroy()

        with patch.object(app, "run_modal", inspect_dlg):
            app.show_settings_dialog()


if __name__ == "__main__":
    unittest.main()
