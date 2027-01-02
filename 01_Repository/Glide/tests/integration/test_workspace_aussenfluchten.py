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
QA_DIR = Path(__file__).resolve().parents[2] / "scripts" / "qa"
for _path in (SRC, QA_DIR):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

from glide_bento import BentoCard, BentoCardSpec, BentoContext, BentoGrid, BentoGridSpec, BentoTokens  # noqa: E402
from glide_bento.settings_view import SettingsView  # noqa: E402
from glide_layout_qa import (  # noqa: E402
    _visible_surface_bounds,
    assert_empty_rows,
    assert_no_content_clipping,
    assert_no_layout_jump,
    assert_outer_alignment,
    assert_scrollability_stability,
    assert_surface_matches_widget,
    assert_vertical_alignment,
    assert_viewport_vertical_alignment,
    assert_workspace_geometry,
    measure_surface,
    pump_tk as _pump,
    widget_bounds as _bounds,
    widget_focus_inset,
)
from glide_shell import color_roles, settings_registry as sr  # noqa: E402
from glide_shell.controls import HeaderCard  # noqa: E402
from glide_shell.custom_controls import GlideRadiobutton, ThemedAutoScrollbar, margin_scrollbar_geometry  # noqa: E402
from glide_shell.workspaces import Workspace, WorkspaceHost, WorkspaceRegistry  # noqa: E402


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

    def test_settings_view_wide_one_and_two_card_categories_fill_width(self):
        """CC48b: Ein- und Zwei-Karten-Kategorien füllen die verfügbare Rasterbreite auch bei breiten Fenstern."""
        one_settings = [
            sr.Setting("one.a", "bool", False, "g1", "Alpha", category="general"),
            sr.Setting("one.b", "bool", True, "g1", "Beta", category="general"),
            sr.Setting("two.a", "bool", False, "t1", "Gamma", category="interaction"),
            sr.Setting("two.b", "bool", True, "t2", "Delta", category="interaction"),
        ]
        reg = sr.SettingsRegistry(one_settings, categories=sr.standard_categories("general", "interaction"))
        reg.register_card(sr.SettingsCard("g1", "general", "Single group"))
        reg.register_card(sr.SettingsCard("t1", "interaction", "First group"))
        reg.register_card(sr.SettingsCard("t2", "interaction", "Second group"))

        for geom in ("1280x800+20+20", "1440x860+20+20"):
            with self.subTest(geom=geom, category="general"):
                win = self.new_win(geom)
                sv = SettingsView(win, BentoContext(), reg, sr.SettingsDraft(reg, {}), language="en")
                sv.pack(fill="both", expand=True)
                sv.select("general")
                _pump(win)
                sv.grid.reflow()
                _pump(win)
                cards = [w for _, w in sv.grid._cards]
                self.assertEqual(len(cards), 1)
                self.assertEqual(sv.grid.current_columns, 1)
                assert_outer_alignment(
                    sv.header_card, sv.header_card, [sv.category_card, *cards],
                    nav_widget=sv.nav, host_window=win, bento_grid=sv.grid,
                    require_painted_surface=True,
                )

        # Zwei-Karten-Kategorie: breit -> 2 gleich breite Spalten (0 px Rechtsversatz), schmal -> 1 Spalte
        win = self.new_win("1440x860+20+20")
        sv = SettingsView(win, BentoContext(), reg, sr.SettingsDraft(reg, {}), language="en")
        sv.pack(fill="both", expand=True)
        sv.select("interaction")
        _pump(win)
        sv.grid.reflow()
        _pump(win)
        cards = [w for _, w in sv.grid._cards]
        self.assertEqual(len(cards), 2)
        self.assertEqual(sv.grid.current_columns, 2)
        assert_outer_alignment(
            sv.header_card, sv.header_card, [sv.category_card, *cards],
            nav_widget=sv.nav, host_window=win, bento_grid=sv.grid,
            require_painted_surface=True,
        )
        win.geometry("640x540+20+20")
        _pump(win)
        sv.grid.reflow()
        _pump(win)
        self.assertEqual(sv.grid.current_columns, 1)
        assert_outer_alignment(
            sv.header_card, sv.header_card, [sv.category_card, *cards],
            nav_widget=sv.nav, host_window=win, bento_grid=sv.grid,
            require_painted_surface=True,
        )


    def test_settings_view_all_supported_margins_zero_overlap_and_width_stability(self):
        """P2: Unterstützte grid_margin-Tokens 0, 4, 6, 8, 10, 12, 16, 20 ohne Überlagerung oder Breitensprung."""
        extra = [sr.Setting(f"p2.k{i}", "bool", False, "notes", f"Option {i}", category="app") for i in range(20)]
        reg = sr.SettingsRegistry(sr.shell_settings() + extra, categories=sr.standard_categories())
        for card in sr.shell_cards():
            reg.register_card(card)
        reg.register_card(sr.SettingsCard("app", "notes", "Notes", order=1))

        for margin in (0, 4, 6, 8, 10, 12, 16, 20):
            with self.subTest(grid_margin=margin):
                win = self.new_win("920x620+20+20")
                tokens = BentoTokens.from_host({"grid_margin": margin})
                self.assertEqual(tokens.grid_margin, margin)
                ctx = BentoContext(tokens=tokens)
                sv = SettingsView(win, ctx, reg, sr.SettingsDraft(reg, {}), language="de", on_close=lambda: None)
                sv.pack(fill="both", expand=True)

                sv.select("general")
                _pump(win)
                self.assertFalse(sv.scrollbar.is_scrollable())
                w_short = sv.category_card.winfo_width()
                assert_outer_alignment(
                    sv.header_card, sv.header_card, [sv.category_card],
                    nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win,
                    require_painted_surface=True,
                )
                assert_outer_alignment(
                    sv.actions_card, sv.actions_card, [sv.category_card],
                    nav_widget=sv.nav, require_painted_surface=True,
                )

                sv.select("app")
                _pump(win)
                self.assertTrue(sv.scrollbar.is_scrollable())
                self.assertEqual(sv.category_card.winfo_width(), w_short)
                grid_cards = [w for _, w in sv.grid._cards]
                assert_outer_alignment(
                    sv.header_card, sv.header_card, [sv.category_card, *grid_cards],
                    nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win,
                    bento_grid=sv.grid, require_painted_surface=True,
                )
                tx1, _, tx2, _, _, _ = sv.scrollbar._metrics()
                self.assertGreaterEqual(tx2 - tx1, 4, "Sichtbarer Scrollbar-Daumen muss mindestens 4 px breit sein")
                before = sv.canvas.yview()
                sv.canvas.yview_moveto(0.5)
                _pump(win, 2)
                self.assertGreater(sv.canvas.yview()[0], before[0])

                sv.search("Option")
                _pump(win)
                assert_outer_alignment(
                    sv.header_card, sv.header_card, [sv.results_card],
                    nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win,
                    require_painted_surface=True,
                )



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
            toggle = app.sidebar_toggle_button
            self.assertTrue(toggle.winfo_ismapped())
            self.assertEqual(_bounds(app.header_card)[2] - _bounds(toggle)[2],
                             BentoTokens().card_padding_x + 1)
            nav = app.workspace_host.sidebar
            # The painted polygon is inset from its frame. Check both edges independently.
            alignment = dict(nav_widget=nav, host_window=win)
            if nav.winfo_ismapped():
                self.assertEqual(_bounds(app.workspace_host.area)[0] - _bounds(nav)[2], BentoTokens().gap_default)
            if sb_state == "expanded":
                def check_gap():
                    nav_edge = measure_surface(nav, require_painted_surface=True)["polygon_box"][2]
                    card = measure_surface(app.list_frame_outer, require_painted_surface=True)
                    inset = card["polygon_box"][0] - card["widget_box"][0]
                    expected = BentoTokens().gap_default + (_bounds(nav)[2] - nav_edge) + inset
                    assert_outer_alignment(app.header_card, app.header_card, [app.list_frame_outer],
                                           nav_gap=expected, **alignment)

                check_gap()
                nav.pack_configure(padx=(0, BentoTokens().gap_relaxed))
                _pump(win, 4)
                with self.assertRaisesRegex(AssertionError, "Inhaltsflucht"):
                    check_gap()
                nav.pack_configure(padx=(0, BentoTokens().gap_default))
                _pump(win, 4)
                check_gap()
            for fn in (app.set_home_view, app.set_today_view, app.set_table_view, app.set_pages_view, lambda: app.set_active_list(app.lists[0]["id"])):
                fn()
                _pump(win, 3)
                if app.view_mode in (app.HOME_VIEW, app.PAGES_VIEW):
                    children = [w for w in app.home_content.winfo_children() if w.winfo_ismapped()]
                    sb = app.home_scrollbar if app.home_scrollbar.winfo_ismapped() else None
                    assert_outer_alignment(app.header_card, app.header_card, children, scrollbar=sb, **alignment)
                else:
                    assert_outer_alignment(app.header_card, app.header_card, [app.list_frame_outer], **alignment)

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


class ConsumerQualificationTests(_TkBase):
    """Ergänzende Consumer-Qualifikation (Fokusrahmen, extra_inset, G4, G5, vertikale Proben, Padding)."""

    def test_focus_inset_contract_and_negative_probe_9(self):
        win = self.new_win("700x400+20+20")
        roles = color_roles.neutral_theme("light")
        header = HeaderCard(win, roles, radius=12, padding_x=18, padding_y=15)
        tk.Label(header.identity, text="Focus Header", bg=roles["card"]).pack(anchor="w")
        header.pack(fill="x", padx=16, pady=(16, 8))

        area = tk.Frame(win, bg=roles["bg"])
        area.pack(fill="both", expand=True)
        canvas = tk.Canvas(area, bg=roles["bg"], bd=0, highlightthickness=2, highlightcolor=roles["focus"])
        canvas.pack(fill="both", expand=True)
        content = tk.Frame(canvas, bg=roles["bg"])
        item = canvas.create_window((2, 2), window=content, anchor="nw")
        inset = widget_focus_inset(canvas)
        self.assertEqual(inset, 2)
        margin = 16
        edge_margin = max(0, margin - inset)
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(item, width=max(1, e.width - 2 * inset)))

        card = BentoCard(content, BentoContext(theme=color_roles.complete(roles)), title="Focus Card")
        tk.Label(card.body, text="\n".join(f"Row {i}" for i in range(40)), bg=card.fill_color).pack(anchor="w")
        card.pack(fill="x", padx=edge_margin, pady=edge_margin)
        sb = ThemedAutoScrollbar(canvas, roles["bg"], roles["bg"], roles["line"], roles["muted"])
        sb.set_command(canvas.yview)
        sb.set(0.0, 0.35)
        _pump(win)
        canvas.configure(scrollregion=(0, 0, canvas.winfo_width(), content.winfo_reqheight() + 2 * edge_margin))
        bar_w, right_off, extra = sb.place_in_margin(margin, visible=True, inset=inset)
        _pump(win)

        self.assertEqual((bar_w, right_off, extra), (12, 3, 0))
        tx1, _ty1, tx2, _ty2, _th1, _th2 = sb._metrics()
        self.assertGreaterEqual(tx2 - tx1, 6)
        assert_outer_alignment(
            header,
            header,
            [card],
            scrollbar=sb,
            host_window=win,
            viewport_canvas=canvas,
        )
        assert_viewport_vertical_alignment(
            area,
            canvas,
            content,
            card,
            expected_top=margin,
            canvas_inset=inset,
            label="focus-inset-pos",
        )
        # Scrollbar drag / moveto works
        sb._moveto_from_thumb_y(40, 4, 200, 30)
        _pump(win, 2)
        self.assertGreater(canvas.yview()[0], 0.0)

        # Negative Probe 9: ohne inset überlagert die Scrollbar den 2-px-Fokusrahmen (rechts/oben/unten)
        sb.place_in_margin(margin, visible=True, inset=0)
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^Scrollbar überlagert Fokusrahmen"):
            assert_outer_alignment(
                header,
                header,
                [card],
                scrollbar=sb,
                host_window=win,
                viewport_canvas=canvas,
            )

    def test_extra_inset_contract_narrow_missing_margins_and_negative_probe_10(self):
        extra_settings = [sr.Setting(f"e.k{i}", "bool", False, "notes", f"Eintrag {i}", category="app") for i in range(20)]
        reg = sr.SettingsRegistry(sr.shell_settings() + extra_settings, categories=sr.standard_categories())
        for card in sr.shell_cards():
            reg.register_card(card)
        reg.register_card(sr.SettingsCard("app", "notes", "Notes", order=1))

        for margin, font_size in ((16, 10), (16, 13), (6, 10), (4, 13), (0, 10)):
            with self.subTest(margin=margin, font_size=font_size):
                win = self.new_win("900x520+20+20")
                ctx = BentoContext(tokens=BentoTokens(grid_margin=margin, font_size_body=font_size))
                sv = SettingsView(win, ctx, reg, sr.SettingsDraft(reg, {}), language="de")
                sv.pack(fill="both", expand=True)
                sv.select("general")
                _pump(win)
                # Non-scrollable -> extra_inset must stay 0
                self.assertEqual(sv._applied_extra_inset, 0)
                assert_outer_alignment(sv.header_card, sv.header_card, [sv.category_card], nav_widget=sv.nav, host_window=win)

                stable_box = _bounds(sv.category_card)
                left, _, right, _ = _bounds(sv.header_card)
                self.assertEqual(left - sv.winfo_rootx(), max(margin, 8))
                self.assertEqual(sv.winfo_rootx() + sv.winfo_width() - right, max(margin, 8))
                # Scrollable -> scrollbar >= 8px (thumb >= 4px), 0 px overlap with category_card
                sv.select("app")
                _pump(win)
                self.assertTrue(sv.scrollbar.is_scrollable())
                self.assertTrue(sv.scrollbar.winfo_ismapped())
                self.assertGreaterEqual(sv.scrollbar.winfo_width(), 8)
                tx1, _ty1, tx2, _ty2, _th1, _th2 = sv.scrollbar._metrics()
                self.assertGreaterEqual(tx2 - tx1, 4)
                sb_x1, _sy1, _sx2, _sy2 = _bounds(sv.scrollbar)
                self.assertEqual(_bounds(sv.category_card)[::2], stable_box[::2])
                card_box = _visible_surface_bounds(sv.category_card)
                self.assertLessEqual(card_box[2], sb_x1, f"Karte überlappt Scrollbar bei margin={margin}")
                if margin >= 8:
                    self.assertEqual(sv._applied_extra_inset, 0)
                    assert_outer_alignment(
                        sv.header_card, sv.header_card, [sv.category_card],
                        nav_widget=sv.nav, scrollbar=sv.scrollbar, host_window=win,
                    )
                else:
                    self.assertEqual(sv._applied_extra_inset, 8 - margin)

        # Negative Probe 10: ignorierter extra_inset bei schmalem Rand überlagert die Karte
        win = self.new_win("900x520+20+20")
        ctx = BentoContext(tokens=BentoTokens(grid_margin=4))
        sv = SettingsView(win, ctx, reg, sr.SettingsDraft(reg, {}), language="de")
        sv.pack(fill="both", expand=True)
        sv.select("app")
        _pump(win)
        sv.category_card.pack_configure(padx=(0, 4))
        _pump(win)
        sb_x1 = _bounds(sv.scrollbar)[0]
        card_r = _visible_surface_bounds(sv.category_card)[2]
        self.assertGreater(card_r, sb_x1, "Ohne extra_inset muss die Karte in die schmale Scrollbar laufen")

    def test_g4_repeated_settings_view_lifecycles_release_search_trace(self):
        reg = sr.SettingsRegistry(sr.shell_settings(), categories=sr.standard_categories())
        for card in sr.shell_cards():
            reg.register_card(card)
        draft = sr.SettingsDraft(reg, {})
        errors = []
        self._root.report_callback_exception = lambda exc, val, tb: errors.append((exc, val))
        for cycle in range(12):
            win = self.new_win("900x600+20+20")
            sv = SettingsView(win, BentoContext(), reg, draft, language="de" if cycle % 2 == 0 else "en")
            sv.pack(fill="both", expand=True)
            _pump(win, 2)
            sv.search("theme")
            _pump(win, 2)
            self.assertEqual(len(sv.search_var.trace_info()), 1)
            sv.set_language("en" if cycle % 2 == 0 else "de")
            sv.update_theme(BentoContext())
            sv.refresh()
            _pump(win, 2)
            self.assertEqual(len(sv.search_var.trace_info()), 1)
            var = sv.search_var
            win.destroy()
            _pump(self._root, 2)
            self.assertEqual(var.trace_info(), [], f"Cycle {cycle}: search_var trace leaked after destroy")
            var.set("after-destroy")
        self.assertEqual(errors, [])

    def test_g5_radio_options_wrap_without_clipping_and_negative_probe_11(self):
        choices = ("large", "standard", "subtle", "sharp")
        labels = {
            "de": {"large": "Großer Eckenradius (18 px)", "standard": "Standard (12 px)", "subtle": "Dezent (6 px)", "sharp": "Scharf (0 px)"},
            "en": {"large": "Large corner radius (18 px)", "standard": "Standard (12 px)", "subtle": "Subtle (6 px)", "sharp": "Sharp (0 px)"},
        }
        reg = sr.SettingsRegistry(
            sr.shell_settings() + [
                sr.Setting("ui.radius", "choice", "standard", "look", "Corner radius",
                           choices=choices, choice_labels=labels, category="app",
                           labels={"de": "Eckenradius", "en": "Corner radius"}),
                sr.Setting("ui.extra", "bool", False, "other", "Second card", category="app",
                           labels={"de": "Zweite Karte", "en": "Second card"}),
            ],
            categories=sr.standard_categories(),
        )
        for card in sr.shell_cards():
            reg.register_card(card)
        reg.register_card(sr.SettingsCard("app", "look", "Appearance", order=1))
        reg.register_card(sr.SettingsCard("app", "other", "Other", order=2))

        for geom, lang, font_size in (
            ("640x510+20+20", "de", 10),
            ("480x700+20+20", "de", 13),
            ("1000x740+20+20", "de", 13),
            ("1280x820+20+20", "en", 13),
            ("640x510+20+20", "en", 10),
        ):
            with self.subTest(geom=geom, lang=lang, font_size=font_size):
                win = self.new_win(geom)
                draft = sr.SettingsDraft(reg, {})
                ctx = BentoContext(tokens=BentoTokens(font_size_body=font_size, font_size_small=max(9, font_size - 1)))
                sv = SettingsView(win, ctx, reg, draft, language=lang)
                sv.pack(fill="both", expand=True)
                sv.select("app")
                _pump(win, 5)
                sv.grid.reflow()
                _pump(win, 5)

                radio_frame = sv.controls["ui.radius"]
                for size in ("980x730+20+20", "480x700+20+20", geom):
                    win.geometry(size)
                    _pump(win, 5)
                    assert_no_content_clipping(radio_frame, label=size)
                radios = [w for w in radio_frame.winfo_children() if isinstance(w, GlideRadiobutton)]
                self.assertEqual(len(radios), 4)
                assert_no_content_clipping(radio_frame, radios, label=f"g5-{geom}-{lang}-{font_size}")
                for rb, expected_val in zip(radios, choices):
                    rb.focus_force()
                    _pump(win, 2)
                    self.assertIs(rb.focus_get(), rb)
                    rb.event_generate("<space>")
                    _pump(win, 1)
                    self.assertEqual(draft.value("ui.radius"), expected_val)

        # Negative Probe 11: ungebrochenes pack(side="left") in schmalem Container clippt Radio-Optionen
        win = self.new_win("240x160+20+20")
        frame = tk.Frame(win, width=180, height=40)
        frame.pack(fill="x")
        frame.pack_propagate(False)
        v = tk.StringVar(master=frame, value="large")
        rbs = []
        for c in choices:
            rb = GlideRadiobutton(frame, text=labels["de"][c], value=c, variable=v)
            rb.pack(side="left")
            rbs.append(rb)
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^Inhalt horizontal (abgeschnitten|gestaucht)"):
            assert_no_content_clipping(frame, rbs, label="g5-clipped")

    def test_vertical_alignment_and_card_padding_negative_probes_12_13(self):
        # Negative Probe 12: falscher vertikaler Innenabstand
        vbase = dict(area_y=100, canvas_y=100, origin_y=102, canvas_inset=2, card_top=116, expected_top=16, yview_top=0.0)
        assert_vertical_alignment(**vbase)
        with self.assertRaisesRegex(AssertionError, "inner top margin misaligned"):
            assert_vertical_alignment(**{**vbase, "card_top": 124})

        # Negative Probe 13: verschobener logischer Ursprung bei yview=0
        with self.assertRaisesRegex(AssertionError, "logical content origin shifted at yview=0"):
            assert_vertical_alignment(**{**vbase, "origin_y": 110, "card_top": 124})

        # Chess & Chains-kompatible doppelte Karten-Innenabstandsprüfung
        win = self.new_win("800x400+20+20")
        roles = color_roles.neutral_theme("light")
        header = HeaderCard(win, roles, radius=12, padding_x=18, padding_y=15)
        tk.Label(header.identity, text="Header", bg=roles["card"]).pack(anchor="w")
        header.pack(fill="x", padx=16, pady=(16, 8))
        holder = tk.Frame(win, bg=roles["bg"])
        holder.pack(fill="both", expand=True, padx=16)
        card = BentoCard(holder, BentoContext(theme=color_roles.complete(roles)), title="Pad Card")
        card.pack(fill="x")
        _pump(win)
        assert_outer_alignment(header, header, [card], check_card_padding=True)
        card.inner.pack_configure(padx=card.pad_x + 8)
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "^Doppelter Karten-Innenabstand"):
            assert_outer_alignment(header, header, [card], check_card_padding=True)

        # Pure Koordinaten-Orakel (Adapter-Basis für STEPS / Chess & Chains)
        coord_base = dict(
            container_x=100, container_y=50, container_w=1000, container_h=600,
            canvas_w=1000, canvas_inset=2, card_left=116, card_right=1084,
            expected_margin=16, scrollbar_box=(1085, 52, 12, 596), actionbar_box=(0, 0, False),
        )
        assert_workspace_geometry(**coord_base)
        with self.assertRaisesRegex(AssertionError, "scrollbar overlaps right focus border"):
            assert_workspace_geometry(**{**coord_base, "scrollbar_box": (1087, 52, 12, 596)})

        # Scrollability stability helper
        box = tk.Frame(win, width=300, height=60)
        box.pack()
        box.pack_propagate(False)
        inner = tk.Frame(box, width=280, height=20)
        inner.pack(side="left", fill="both", expand=True)
        assert_scrollability_stability(inner, lambda: None, pump_widget=win, label="stable")
        assert_no_layout_jump(300, 300)
        with self.assertRaisesRegex(AssertionError, "^Layoutsprung erkannt"):
            assert_no_layout_jump(300, 286)

    def test_p1_painted_surface_and_cc48b_settings_grid_probes(self):
        # P1: Positive Kontrolle + negative Gegenproben (schmaleres Polygon & fehlende/verborgene Fläche)
        win = self.new_win("700x400+20+20")
        roles = color_roles.neutral_theme("light")
        header = HeaderCard(win, roles, radius=12, padding_x=18, padding_y=15)
        tk.Label(header.identity, text="P1 Header", bg=roles["card"]).pack(anchor="w")
        header.pack(fill="x", padx=16, pady=(16, 8))
        card = BentoCard(win, BentoContext(theme=color_roles.complete(roles)), title="P1 Card")
        card.pack(fill="x", padx=16)
        _pump(win)
        info = measure_surface(card, require_painted_surface=True)
        self.assertTrue(info["has_painted_surface"])
        assert_surface_matches_widget(card, info, "p1-ok")
        assert_outer_alignment(header, header, [card], require_painted_surface=True, label="p1-header-card")

        # Negative Probe P1-A: schmaler gemaltes Polygon bei unveränderter Widget-Geometrie
        surface_items = [i for i in card.find_withtag("surface") if card.type(i) == "polygon"]
        self.assertTrue(surface_items)
        main_item = surface_items[0]
        orig_coords = card.coords(main_item)
        shrunk_coords = []
        cx = sum(orig_coords[0::2]) / max(1, len(orig_coords[0::2]))
        for idx, val in enumerate(orig_coords):
            if idx % 2 == 0:
                shrunk_coords.append(val + (10 if val < cx else -10))
            else:
                shrunk_coords.append(val)
        card.coords(main_item, *shrunk_coords)
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "Sichtbare Kartenfläche schmaler als Widget"):
            assert_outer_alignment(header, header, [card], require_painted_surface=True, label="p1-shrunk")

        # Negative Probe P1-B: verborgene gemalte Fläche
        card.itemconfigure(main_item, state="hidden")
        _pump(win)
        with self.assertRaisesRegex(AssertionError, "Erwartete gemalte Kartenfläche .* fehlt oder ist verborgen"):
            measure_surface(card, require_painted_surface=True)

        # CC48b: SettingsView 1-card -> 1 col, 2-card -> 2 cols bei 1000px
        reg = sr.SettingsRegistry(
            [
                sr.Setting("a.one", "bool", False, "c1", "One", category="general"),
                sr.Setting("b.one", "bool", False, "c1", "One", category="app"),
                sr.Setting("b.two", "bool", False, "c2", "Two", category="app"),
            ],
            categories=sr.standard_categories(),
        )
        reg.register_card(sr.SettingsCard("general", "c1", "Single", order=1))
        reg.register_card(sr.SettingsCard("app", "c1", "First", order=1))
        reg.register_card(sr.SettingsCard("app", "c2", "Second", order=2))
        win2 = self.new_win("1000x700+20+20")
        sv = SettingsView(win2, BentoContext(), reg, sr.SettingsDraft(reg, {}), language="de")
        sv.pack(fill="both", expand=True)
        sv.select("general")
        _pump(win2, 5)
        self.assertEqual(sv.grid.current_columns, 1)
        sv.select("app")
        _pump(win2, 5)
        self.assertEqual(sv.grid.current_columns, 2)


if __name__ == "__main__":
    unittest.main()
