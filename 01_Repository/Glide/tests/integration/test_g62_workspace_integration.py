# SPDX-License-Identifier: MPL-2.0
"""Integrationstest T407: G6.2 Workspace- und Seitenleistenintegration (Variante B, D113)."""

import ast
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace
import unittest

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_shell import color_roles
from glide_shell.workspaces import ScrollRouter, Workspace, WorkspaceHost, WorkspaceRegistry
import i18n
import sidebar_host
import ui_design as glide_design


def _pump(root, rounds=4):
    for _ in range(rounds):
        root.update()


def _wheel_down(widget):
    system = widget.tk.call("tk", "windowingsystem")
    if system == "x11" and tk.TkVersion < 9:
        widget.event_generate("<Button-5>")
    else:
        widget.event_generate("<MouseWheel>", delta=-1 if system == "aqua" and tk.TkVersion < 9 else -120)


def _wheel_up(widget):
    system = widget.tk.call("tk", "windowingsystem")
    if system == "x11" and tk.TkVersion < 9:
        widget.event_generate("<Button-4>")
    else:
        widget.event_generate("<MouseWheel>", delta=1 if system == "aqua" and tk.TkVersion < 9 else 120)


def _make_workspaces(*, include_panel=False):
    items = [
        Workspace("w1", "Start", lambda m, _h: tk.Frame(m, bg=_h.roles["bg"]), icon="☰"),
        Workspace("w2", "Listen", lambda m, _h: tk.Frame(m, bg=_h.roles["bg"]), icon="☰"),
        Workspace("w3", "Seiten", lambda m, _h: tk.Frame(m, bg=_h.roles["bg"]), icon="☰"),
    ]
    if include_panel:
        items.append(Workspace("panel", "Panel", lambda m, _h: tk.Frame(m, bg=_h.roles["bg"]), sidebar=False))
    return items


class G62WorkspaceIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.geometry("980x640+30+30")
        self.errors = []
        self.root.report_callback_exception = lambda *_exc: self.errors.append(repr(_exc[1]))
        self.roles_light = color_roles.neutral_theme("light")
        self.roles_dark = color_roles.neutral_theme("dark")

    def tearDown(self):
        try:
            self.assertEqual(self.errors, [], f"Tk-Callback-Fehler: {self.errors}")
        finally:
            if self.root.winfo_exists():
                self.root.destroy()

    def _build_proto(self, *, compact_below=0, hide_below=0, settings=None, save_settings=None,
                     on_settings=None, on_theme=None, on_labels=None, on_show=None, on_close=None,
                     workspaces=None):
        win = tk.Toplevel(self.root)
        win.geometry("980x640+40+40")
        cfg = settings if settings is not None else {"sidebar_visible": True, "sidebar_narrow": False}
        saves = save_settings if save_settings is not None else (lambda: True)
        state = {"builds": {"expanded": 0, "compact": 0}, "clicks": {"expanded": 0, "compact": 0}, "exp": {}, "cmp": {}}

        def exp_factory(parent):
            state["builds"]["expanded"] += 1
            frame = tk.Frame(parent, bg=self.roles_light["card"])
            lbl = tk.Label(frame, text="Fachbaum Erweitert", takefocus=1)
            lbl.pack(fill="x", padx=6, pady=6)
            btn = tk.Button(frame, text="Aktion", command=lambda: state["clicks"].__setitem__("expanded", state["clicks"]["expanded"] + 1))
            btn.pack(fill="x", padx=6, pady=4)
            state["exp"] = {"frame": frame, "label": lbl, "button": btn}
            return frame

        def cmp_factory(parent):
            state["builds"]["compact"] += 1
            frame = tk.Frame(parent, bg=self.roles_light["card"])
            btn = tk.Button(frame, text="☰", command=lambda: state["clicks"].__setitem__("compact", state["clicks"]["compact"] + 1))
            btn.pack(fill="x", padx=4, pady=4)
            state["cmp"] = {"frame": frame, "button": btn}
            return frame

        proto = sidebar_host.build_g62_workspace_prototype(
            win,
            workspaces=workspaces if workspaces is not None else _make_workspaces(),
            roles=self.roles_light,
            settings=cfg,
            save_settings=saves,
            expanded_factory=exp_factory,
            compact_factory=cmp_factory,
            on_settings=on_settings,
            compact_below=compact_below,
            hide_below=hide_below,
            on_theme=on_theme,
            on_labels=on_labels,
            on_show=on_show,
            on_close=on_close,
        )
        proto.host.pack(fill="both", expand=True)
        proto.host.show("w1")
        _pump(self.root)
        return win, proto, cfg, state

    def test_01_externe_navigation_ohne_shell_abhaengigkeit(self):
        forbidden = {"glide", "app", "sidebar_host", "sidebar_policy", "i18n", "ui_design"}
        for path in (SRC / "glide_shell").glob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = {a.name.split(".")[0] for a in node.names}
                    self.assertFalse(names & forbidden, f"{path.name}: {names & forbidden}")
                elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    self.assertNotIn(node.module.split(".")[0], forbidden, path.name)

        win, proto, _cfg, state = self._build_proto()
        try:
            self.assertEqual(state["builds"], {"expanded": 1, "compact": 1})
            self.assertTrue(state["exp"]["frame"].winfo_ismapped())
            self.assertFalse(state["cmp"]["frame"].winfo_ismapped())
        finally:
            proto.close()
            win.destroy()

    def test_02_standard_workspace_host_ohne_adapter_kompatibel(self):
        reg = WorkspaceRegistry(_make_workspaces())
        hits = []
        host = WorkspaceHost(self.root, reg, self.roles_light, on_settings=lambda: hits.append("settings"))
        host.pack(fill="both", expand=True)
        host.show("w1")
        _pump(self.root)
        self.assertIsNotNone(host.actionbar)
        self.assertIsNotNone(host.status)
        self.assertEqual(set(host.nav_buttons), {"w1", "w2", "w3"})
        host.set_sidebar_state("compact")
        _pump(self.root)
        self.assertEqual(host.sidebar_state, "compact")
        host.settings_button.invoke()
        self.assertEqual(hits, ["settings"])
        host.close()

    def test_03_zustandswechsel_erhalten_fachwidget_identitaet(self):
        win, proto, _cfg, state = self._build_proto()
        try:
            exp_id = state["exp"]["frame"].winfo_id()
            lbl_id = state["exp"]["label"].winfo_id()
            cmp_id = state["cmp"]["frame"].winfo_id()
            btn_id = state["cmp"]["button"].winfo_id()

            for target in ("compact", "hidden", "expanded", "compact", "hidden", "expanded"):
                proto.set_state(target, persist=False)
                _pump(self.root)
                self.assertEqual(state["exp"]["frame"].winfo_exists(), 1)
                self.assertEqual(state["cmp"]["frame"].winfo_exists(), 1)
                self.assertEqual(state["exp"]["frame"].winfo_id(), exp_id)
                self.assertEqual(state["exp"]["label"].winfo_id(), lbl_id)
                self.assertEqual(state["cmp"]["frame"].winfo_id(), cmp_id)
                self.assertEqual(state["cmp"]["button"].winfo_id(), btn_id)

            self.assertEqual(state["builds"], {"expanded": 1, "compact": 1})
        finally:
            proto.close()
            win.destroy()

    def test_03b_r01_workspace_ohne_sidebar_kompaktmodus_und_bedienbarkeit(self):
        win, proto, _cfg, state = self._build_proto(
            workspaces=_make_workspaces(include_panel=True),
            on_settings=lambda: None,
        )
        try:
            exp_id = state["exp"]["frame"].winfo_id()
            cmp_id = state["cmp"]["frame"].winfo_id()

            # 1) expanded -> sidebar=False -> expanded
            self.assertTrue(state["exp"]["frame"].winfo_ismapped())
            proto.host.show("panel")
            _pump(self.root)
            self.assertFalse(proto.host.sidebar.winfo_ismapped())
            self.assertEqual(proto.host.navigation.current_state, "hidden")
            proto.host.show("w1")
            _pump(self.root)
            self.assertTrue(proto.host.sidebar.winfo_ismapped())
            self.assertTrue(proto.host.sidebar_body.winfo_ismapped())
            self.assertTrue(proto.host.sidebar_canvas.winfo_ismapped())
            self.assertTrue(proto.host.sidebar_nav.winfo_ismapped())
            self.assertTrue(proto.host.navigation.widget.winfo_ismapped())
            self.assertTrue(proto.host.navigation.expanded_container.winfo_ismapped())
            self.assertEqual(proto.host.navigation.current_state, "expanded")
            self.assertTrue(state["exp"]["frame"].winfo_ismapped())
            self.assertTrue(state["exp"]["label"].winfo_ismapped())
            state["exp"]["button"].invoke()
            self.assertEqual(state["clicks"]["expanded"], 1)

            # 2) compact -> sidebar=False -> compact
            proto.set_state("compact", persist=False)
            _pump(self.root)
            self.assertTrue(state["cmp"]["frame"].winfo_ismapped())
            proto.host.show("panel")
            _pump(self.root)
            self.assertFalse(proto.host.sidebar.winfo_ismapped())
            proto.host.show("w1")
            _pump(self.root)
            self.assertEqual(proto.host.navigation.current_state, "compact")
            self.assertTrue(proto.host.sidebar_nav.winfo_ismapped())
            self.assertTrue(proto.host.navigation.compact_container.winfo_ismapped())
            self.assertTrue(state["cmp"]["frame"].winfo_ismapped())
            state["cmp"]["button"].invoke()
            self.assertEqual(state["clicks"]["compact"], 1)

            # 3) compact_window + Theme-/Sprachwechsel + Rückkehr
            proto.set_state("expanded", persist=False)
            proto.set_compact_window(True)
            _pump(self.root)
            self.assertFalse(proto.host.sidebar.winfo_ismapped())
            self.assertEqual(proto.host.navigation.current_state, "hidden")
            proto.set_theme(self.roles_dark)
            proto.set_language(i18n.t)
            _pump(self.root)
            self.assertFalse(proto.host.sidebar.winfo_ismapped())
            proto.set_compact_window(False)
            _pump(self.root)
            self.assertTrue(proto.host.sidebar.winfo_ismapped())
            self.assertTrue(proto.host.sidebar_nav.winfo_ismapped())
            self.assertTrue(proto.host.navigation.expanded_container.winfo_ismapped())
            self.assertEqual(proto.host.navigation.current_state, "expanded")
            self.assertTrue(state["exp"]["frame"].winfo_ismapped())
            state["exp"]["button"].invoke()
            self.assertEqual(state["clicks"]["expanded"], 2)
            self.assertEqual(state["exp"]["frame"].winfo_id(), exp_id)
            self.assertEqual(state["cmp"]["frame"].winfo_id(), cmp_id)
        finally:
            proto.close()
            win.destroy()

    def test_03c_r06_kompaktmodus_zentral_ueber_alle_aufrufwege(self):
        saves = []
        cfg = {"sidebar_visible": True, "sidebar_narrow": False}
        prev_lang = i18n.get_language()
        win, proto, _cfg, state = self._build_proto(
            settings=cfg,
            save_settings=lambda: (saves.append(dict(cfg)), True)[1],
            on_settings=lambda: None,
            compact_below=760,
            on_theme=lambda r: state["exp"]["frame"].configure(bg=r["card"]),
        )
        try:
            toggle_btn = proto.host.make_sidebar_toggle(win)
            toggle_btn.pack(side="top", anchor="w")
            _pump(self.root)
            exp_id = state["exp"]["frame"].winfo_id()
            cmp_id = state["cmp"]["frame"].winfo_id()

            # R06: Kompaktmodus aktiv -> Wechsel über proto.host.show() darf sidebar nicht einblenden
            proto.set_compact_window(True)
            _pump(self.root)
            self.assertEqual(proto.state, "hidden")
            self.assertFalse(proto.host.sidebar.winfo_ismapped())

            proto.host.show("w2")
            _pump(self.root)
            self.assertEqual(proto.state, "hidden")
            self.assertEqual(proto.host.sidebar_state, "hidden")
            self.assertFalse(proto.host.sidebar.winfo_ismapped())
            self.assertEqual(proto.host.navigation.current_state, "hidden")

            # Resize, Theme-, Sprachwechsel und Umschalter bleiben unterdrückt und ändern keine Präferenz
            proto.host.set_available_width(700)
            proto.host.set_available_width(1100)
            proto.host.set_theme(self.roles_dark)
            i18n.set_language("en")
            proto.set_language(i18n.t)
            toggle_btn.invoke()
            proto.host.toggle_sidebar()
            _pump(self.root)
            self.assertFalse(proto.host.sidebar.winfo_ismapped())
            self.assertEqual(proto.user_state, "expanded")
            self.assertEqual(cfg, {"sidebar_visible": True, "sidebar_narrow": False})
            self.assertEqual(saves, [])

            # Rückkehr aus Kompaktmodus stellt erweiterten Zustand samt aktualisiertem Theme & Labels wieder her
            proto.set_compact_window(False)
            _pump(self.root)
            self.assertTrue(proto.host.sidebar.winfo_ismapped())
            self.assertTrue(proto.host.sidebar_body.winfo_ismapped())
            self.assertTrue(proto.host.sidebar_canvas.winfo_ismapped())
            self.assertTrue(proto.host.sidebar_nav.winfo_ismapped())
            self.assertTrue(proto.host.navigation.widget.winfo_ismapped())
            self.assertTrue(proto.host.navigation.expanded_container.winfo_ismapped())
            self.assertEqual(proto.host.sidebar_state, "expanded")
            self.assertEqual(proto.host.navigation.current_state, "expanded")
            self.assertTrue(state["exp"]["frame"].winfo_ismapped())
            self.assertEqual(state["exp"]["frame"].cget("bg"), self.roles_dark["card"])
            self.assertEqual(proto.host.settings_button.text, "⚙  Settings")
            self.assertEqual(state["exp"]["frame"].winfo_id(), exp_id)
            self.assertEqual(state["cmp"]["frame"].winfo_id(), cmp_id)

            # Auch gespeichertes `compact` wird nach Kompaktmodus + show() sauber wiederhergestellt
            proto.set_state("compact", persist=True)
            _pump(self.root)
            self.assertEqual(proto.state, "compact")
            proto.set_compact_window(True)
            proto.host.show("w3")
            _pump(self.root)
            self.assertFalse(proto.host.sidebar.winfo_ismapped())
            proto.set_compact_window(False)
            _pump(self.root)
            self.assertTrue(proto.host.sidebar.winfo_ismapped())
            self.assertTrue(proto.host.sidebar_nav.winfo_ismapped())
            self.assertTrue(proto.host.navigation.compact_container.winfo_ismapped())
            self.assertEqual(proto.host.sidebar_state, "compact")
            self.assertTrue(state["cmp"]["frame"].winfo_ismapped())
        finally:
            i18n.set_language(prev_lang)
            proto.close()
            win.destroy()

    def test_04_theme_und_sprachwechsel_ohne_veraltete_widgets(self):
        events = {"themes": [], "labels": []}

        def handle_theme(roles):
            events["themes"].append(roles["card"])
            state["exp"]["frame"].configure(bg=roles["card"])

        win, proto, _cfg, state = self._build_proto(
            on_settings=lambda: None,
            on_theme=handle_theme,
            on_labels=lambda l: events["labels"].append(dict(l)),
        )
        prev_lang = i18n.get_language()
        try:
            children_before = len(proto.host.sidebar_nav.winfo_children())
            proto.set_theme(self.roles_dark)
            _pump(self.root)
            self.assertEqual(proto.host.navigation.expanded_container.cget("bg"), self.roles_dark["card"])
            self.assertEqual(proto.host.navigation.compact_container.cget("bg"), self.roles_dark["card"])
            self.assertEqual(state["exp"]["frame"].cget("bg"), self.roles_dark["card"])
            self.assertEqual(events["themes"], [self.roles_dark["card"]])
            self.assertEqual(len(proto.host.sidebar_nav.winfo_children()), children_before)

            self.assertEqual(proto.host.settings_button.text, "⚙  Einstellungen")

            i18n.set_language("en")
            proto.set_language(i18n.t)
            _pump(self.root)
            self.assertEqual(proto.host.settings_button.text, "⚙  Settings")
            self.assertEqual(events["labels"][-1]["collapse"], "Narrow sidebar")
            self.assertEqual(len(proto.host.sidebar_nav.winfo_children()), children_before)
        finally:
            i18n.set_language(prev_lang)
            proto.close()
            win.destroy()

    def test_05_aktive_navigation_und_fokus_bei_zustandswechseln(self):
        seen_show = []
        win, proto, _cfg, state = self._build_proto(on_show=seen_show.append)
        try:
            proto.host.show("w2")
            _pump(self.root)
            self.assertEqual(proto.host.current, "w2")
            self.assertIn("w2", seen_show)

            state["exp"]["label"].focus_force()
            _pump(self.root)
            proto.set_state("hidden", persist=False)
            _pump(self.root)
            focus = win.focus_get()
            self.assertIsNotNone(focus)
            self.assertEqual(focus, proto.host.area)

            proto.set_state("expanded", persist=False)
            _pump(self.root)
            self.assertEqual(proto.host.current, "w2")
        finally:
            proto.close()
            win.destroy()

    def test_06_r03_echte_wheel_bindtags_und_verschachtelte_bereiche(self):
        win, proto, _cfg, _state = self._build_proto()
        try:
            router = ScrollRouter.for_widget(proto.host)
            outer = tk.Canvas(proto.host.area, yscrollincrement=10, scrollregion=(0, 0, 400, 2400))
            outer.pack(fill="both", expand=True)
            router.register(outer)

            # A) Frame mit eigener <MouseWheel>-Bindung; Kind & Enkel haben Standard-Bindtags (R03)
            box = tk.Frame(outer, width=260, height=120)
            outer.create_window(0, 0, window=box, anchor="nw")
            child = tk.Label(box, text="Kind")
            child.pack()
            sub = tk.Frame(box)
            sub.pack()
            grandchild = tk.Label(sub, text="Enkel")
            grandchild.pack()
            box_hits = []
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                box.bind(seq, lambda _e: (box_hits.append("break"), "break")[1])

            # B) Frame mit eigener Bindung OHNE "break" und explizitem Eltern-Bindtag am Kind
            nobreak = tk.Frame(outer, width=260, height=80)
            outer.create_window(0, 140, window=nobreak, anchor="nw")
            nb_child = tk.Label(nobreak, text="Tag-Kind")
            nb_child.pack()
            nb_hits = []
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                nobreak.bind(seq, lambda _e: nb_hits.append("nobreak"))
            tags = list(nb_child.bindtags())
            nb_child.bindtags((tags[0], str(nobreak), *tags[1:]))

            # C) Zweiter verschachtelter Scrollbereich im äußeren Canvas
            inner_canvas = tk.Canvas(outer, width=240, height=80, yscrollincrement=10, scrollregion=(0, 0, 240, 800))
            outer.create_window(0, 240, window=inner_canvas, anchor="nw")
            inner_child = tk.Label(inner_canvas, text="Inneres Canvas")
            inner_canvas.create_window(10, 10, window=inner_child, anchor="nw")
            router.register(inner_canvas)
            _pump(self.root)

            # Kind & Enkel unter Frame mit eigener Bindung (ohne Eltern-Tag): äußeres Canvas scrollt!
            outer.yview_moveto(0)
            _wheel_down(child)
            _pump(self.root, 2)
            self.assertGreater(outer.yview()[0], 0.0)
            self.assertEqual(box_hits, [])

            outer.yview_moveto(0)
            _wheel_down(grandchild)
            _pump(self.root, 2)
            self.assertGreater(outer.yview()[0], 0.0)

            # Direkt am Widget mit eigener Bindung ("break"): genau 1x Handler, outer 0.0
            outer.yview_moveto(0)
            _wheel_down(box)
            _pump(self.root, 2)
            self.assertEqual(len(box_hits), 1)
            self.assertEqual(outer.yview()[0], 0.0)

            # Kind mit Eltern-Bindtag ohne "break": genau 1x Handler, kein Doppelscrollen auf outer
            outer.yview_moveto(0)
            _wheel_down(nb_child)
            _pump(self.root, 2)
            self.assertEqual(len(nb_hits), 1)
            self.assertEqual(outer.yview()[0], 0.0)

            # Verschachteltes inneres Canvas scrollt allein, äußeres bleibt bei 0.0
            outer.yview_moveto(0)
            _wheel_down(inner_child)
            _pump(self.root, 2)
            self.assertGreater(inner_canvas.yview()[0], 0.0)
            self.assertEqual(outer.yview()[0], 0.0)

            # Horizontale Touchpad-Geste (Tk 9) & Shift+Rad verändern vertikale Position nicht
            outer.yview_moveto(0)
            if tk.TkVersion >= 9:
                outer.event_generate("<TouchpadScroll>", delta=(48 << 16) | 0)
                _pump(self.root, 2)
                self.assertEqual(outer.yview()[0], 0.0)
                outer.event_generate("<TouchpadScroll>", delta=-60 & 0xFFFF)
                _pump(self.root, 2)
                self.assertGreater(outer.yview()[0], 0.0)
        finally:
            proto.close()
            win.destroy()

    def test_07_verschachtelte_native_scrollbereiche_tk_text_tree_canvas(self):
        win, proto, _cfg, _state = self._build_proto()
        try:
            router = ScrollRouter.for_widget(proto.host)
            txt = tk.Text(proto.host.area, height=4)
            tree = ttk.Treeview(proto.host.area, height=3)
            canvas = tk.Canvas(proto.host.area, width=200, height=100, yscrollincrement=10, scrollregion=(0, 0, 200, 600))
            for i in range(40):
                txt.insert("end", f"Zeile {i}\n")
                tree.insert("", "end", text=f"Knoten {i}")
                canvas.create_text(20, i * 14, text=f"Eintrag {i}")
            for w in (txt, tree, canvas):
                w.pack(fill="x", expand=True)
                router.register(w)
            _pump(self.root)

            for w in (txt, tree, canvas):
                _wheel_down(w)
            _pump(self.root)
            self.assertGreater(txt.yview()[0], 0.0)
            self.assertGreater(canvas.yview()[0], 0.0)
        finally:
            proto.close()
            win.destroy()

    def test_07b_r07_nativer_text_und_treeview_grenzuebergang_ohne_doppelscrollen(self):
        win, proto, _cfg, _state = self._build_proto()
        try:
            router = ScrollRouter.for_widget(proto.host)
            outer = tk.Canvas(proto.host.area, yscrollincrement=10, scrollregion=(0, 0, 500, 3000))
            outer.pack(fill="both", expand=True)
            router.register(outer)
            holder = tk.Frame(outer, width=420, height=340)
            outer.create_window(0, 0, window=holder, anchor="nw")
            txt = tk.Text(holder, height=5, width=30)
            tree = ttk.Treeview(holder, height=4)
            for i in range(60):
                txt.insert("end", f"Zeile {i}\n")
                tree.insert("", "end", text=f"Eintrag {i}")
            txt.pack(pady=4)
            tree.pack(pady=4)
            _pump(self.root)

            # Exakter R07-Ablauf: Text 1 Einheit vor Ende -> 1. Rad nur Text bis 1.0, 2. Rad an outer
            txt.yview_moveto(1.0)
            txt.yview_scroll(-1, "units")
            outer.yview_moveto(0)
            _pump(self.root)
            self.assertLess(txt.yview()[1], 1.0)
            _wheel_down(txt)
            _pump(self.root, 2)
            self.assertEqual(txt.yview()[1], 1.0)
            self.assertEqual(outer.yview()[0], 0.0)
            _wheel_down(txt)
            _pump(self.root, 2)
            self.assertGreater(outer.yview()[0], 0.0)

            # Rückrichtung oben am Text
            outer.yview_moveto(0.4)
            outer_mid = outer.yview()[0]
            txt.yview_moveto(0.0)
            txt.yview_scroll(1, "units")
            _pump(self.root)
            _wheel_up(txt)
            _pump(self.root, 2)
            self.assertEqual(txt.yview()[0], 0.0)
            self.assertEqual(outer.yview()[0], outer_mid)
            _wheel_up(txt)
            _pump(self.root, 2)
            self.assertLess(outer.yview()[0], outer_mid)

            # Treeview an der Grenze
            tree.yview_moveto(1.0)
            tree.yview_scroll(-1, "units")
            outer.yview_moveto(0)
            _pump(self.root)
            if tree.yview()[1] < 1.0:
                _wheel_down(tree)
                _pump(self.root, 2)
                self.assertEqual(tree.yview()[1], 1.0)
                self.assertEqual(outer.yview()[0], 0.0)
                _wheel_down(tree)
                _pump(self.root, 2)
                self.assertGreater(outer.yview()[0], 0.0)

            # Benutzerdefinierte Bindtags mit/ohne break auf Text + Tk-9-Touchpad
            custom = tk.Text(holder, height=4, width=28)
            for i in range(40):
                custom.insert("end", f"Tag {i}\n")
            custom.pack(pady=4)
            hits = []
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                custom.bind(seq, lambda _e: (hits.append("break"), "break")[1])
            outer.yview_moveto(0)
            _pump(self.root)
            _wheel_down(custom)
            _pump(self.root, 2)
            self.assertEqual(hits, ["break"])
            self.assertEqual(outer.yview()[0], 0.0)

            if tk.TkVersion >= 9:
                txt.yview_moveto(1.0)
                txt.yview_scroll(-1, "units")
                outer.yview_moveto(0)
                _pump(self.root)
                txt.event_generate("<TouchpadScroll>", delta=(-20 & 0xFFFF))
                _pump(self.root, 2)
                self.assertEqual(txt.yview()[1], 1.0)
                self.assertEqual(outer.yview()[0], 0.0)
                txt.event_generate("<TouchpadScroll>", delta=(-40 & 0xFFFF))
                _pump(self.root, 2)
                self.assertGreater(outer.yview()[0], 0.0)
        finally:
            proto.close()
            win.destroy()

    def test_08_responsive_und_kompaktmodus_schonen_nutzerpraeferenz(self):
        win, proto, cfg, _state = self._build_proto(compact_below=900, hide_below=600)
        try:
            self.assertEqual(proto.user_state, "expanded")
            proto.set_available_width(720)
            _pump(self.root)
            self.assertEqual(proto.state, "compact")
            self.assertEqual(proto.user_state, "expanded")
            self.assertEqual(cfg, {"sidebar_visible": True, "sidebar_narrow": False})

            proto.set_available_width(500)
            _pump(self.root)
            self.assertEqual(proto.state, "hidden")
            self.assertEqual(proto.user_state, "expanded")
            self.assertEqual(cfg, {"sidebar_visible": True, "sidebar_narrow": False})

            proto.set_available_width(1100)
            proto.set_compact_window(True)
            _pump(self.root)
            self.assertEqual(proto.state, "hidden")
            self.assertEqual(cfg, {"sidebar_visible": True, "sidebar_narrow": False})

            proto.set_compact_window(False)
            _pump(self.root)
            self.assertEqual(proto.state, "expanded")
        finally:
            proto.close()
            win.destroy()

    def test_09_fehlgeschlagene_speicherung_stellt_zustand_wieder_her(self):
        win, proto, cfg, _state = self._build_proto(save_settings=lambda: False)
        try:
            toggle_btn = proto.host.make_sidebar_toggle(win)
            toggle_btn.pack()
            _pump(self.root)
            for action in (
                lambda: proto.set_state("compact", persist=True),
                toggle_btn.invoke,
                proto.host.toggle_sidebar,
                proto.toggle_visibility,
            ):
                action()
                _pump(self.root)
                self.assertEqual(proto.user_state, "expanded")
                self.assertEqual(proto.state, "expanded")
                self.assertEqual(proto.host.sidebar_state, "expanded")
                self.assertTrue(proto.host.sidebar.winfo_ismapped())
                self.assertEqual(cfg, {"sidebar_visible": True, "sidebar_narrow": False})
        finally:
            proto.close()
            win.destroy()

        def _boom():
            raise OSError("disk readonly")

        win2, proto2, cfg2, _state2 = self._build_proto(save_settings=_boom)
        try:
            with self.assertRaises(OSError):
                proto2.host.toggle_sidebar()
            self.assertEqual(proto2.user_state, "expanded")
            self.assertEqual(proto2.host.sidebar_state, "expanded")
            self.assertEqual(cfg2, {"sidebar_visible": True, "sidebar_narrow": False})
        finally:
            proto2.close()
            win2.destroy()

    def test_09b_r02_alle_bedienwege_persistieren_transaktional(self):
        saves = []
        cfg = {"sidebar_visible": True, "sidebar_narrow": False}
        win, proto, _cfg, _state = self._build_proto(
            settings=cfg,
            save_settings=lambda: (saves.append(dict(cfg)), True)[1],
        )
        try:
            toggle_btn = proto.host.make_sidebar_toggle(win)
            toggle_btn.pack(side="top", anchor="w")
            proto.bind_shortcuts(
                win,
                toggle_sequence="<KeyPress-F9>",
                visibility_sequence="<KeyPress-F10>",
                narrow_sequence="<KeyPress-F11>",
            )
            _pump(self.root)

            # 1) ShellButton des gemeinsamen Umschalters -> compact
            toggle_btn.invoke()
            _pump(self.root)
            self.assertEqual((proto.host.sidebar_state, cfg["sidebar_visible"], cfg["sidebar_narrow"]), ("compact", True, True))

            # 2) host.toggle_sidebar() -> hidden (bewahrt sidebar_narrow=True)
            proto.host.toggle_sidebar()
            _pump(self.root)
            self.assertEqual((proto.host.sidebar_state, cfg["sidebar_visible"], cfg["sidebar_narrow"]), ("hidden", False, True))

            # 3) Tastaturaktion visibility -> stellt compact wegen sidebar_narrow=True wieder her
            win.focus_force()
            _pump(self.root)
            win.event_generate("<KeyPress-F10>")
            _pump(self.root)
            self.assertEqual((proto.host.sidebar_state, cfg["sidebar_visible"], cfg["sidebar_narrow"]), ("compact", True, True))

            # 4) Tastaturaktion narrow -> expanded
            win.event_generate("<KeyPress-F11>")
            _pump(self.root)
            self.assertEqual((proto.host.sidebar_state, cfg["sidebar_visible"], cfg["sidebar_narrow"]), ("expanded", True, False))

            # 5) Tastaturaktion dreifach-toggle -> compact
            win.event_generate("<KeyPress-F9>")
            _pump(self.root)
            self.assertEqual((proto.host.sidebar_state, cfg["sidebar_visible"], cfg["sidebar_narrow"]), ("compact", True, True))
            self.assertEqual(len(saves), 5)
        finally:
            proto.close()
            win.destroy()

    def test_10_produktive_listapp_auf_synthetischem_bestand_erhaelt_funktionen(self):
        self.root.destroy()
        old_data = os.environ.get("GLIDE_DATA_DIR")
        old_mode = os.environ.get("GLIDE_TEST_MODE")
        try:
            with tempfile.TemporaryDirectory(prefix="glide-g62-listapp-") as td:
                os.environ["GLIDE_DATA_DIR"] = td
                os.environ["GLIDE_TEST_MODE"] = "1"
                loader = importlib.machinery.SourceFileLoader("glide_g62_app", str(SRC / "app.pyw"))
                mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
                sys.modules[loader.name] = mod
                loader.exec_module(mod)

                app_root = tk.Tk()
                app_root.geometry("1280x840+20+20")
                app_errs = []
                app_root.report_callback_exception = lambda *_exc: app_errs.append(repr(_exc[1]))
                app = mod.ListApp(app_root)
                app.show_info = lambda *a, **k: None
                app.ask_yes_no = lambda *a, **k: True
                app.show_error = lambda *a, **k: app_errs.append(repr(a))
                app.show_warning = lambda *a, **k: app_errs.append(repr(a))
                try:
                    f1 = app.new_folder_object("G62 Ordner 1")
                    f2 = app.new_folder_object("G62 Ordner 2")
                    app.folders.extend((f1, f2))
                    l1 = app.new_list_object("G62 Aufgaben", [app.new_item(f"A{i}") for i in range(6)], folder_id=f1["id"])
                    l2 = app.new_list_object("G62 Seite", [], list_kind="page", rich_note={"text": "# Kap 1\nText\n", "spans": []})
                    l3 = app.new_list_object("G62 Notiz", [], list_kind="note")
                    l4 = app.new_list_object("G62 Zeichnung", [], list_kind="drawing")
                    app.lists.extend((l1, l2, l3, l4))
                    app.settings["pinned_pages"] = [l2["id"], f1["id"]]
                    self.assertTrue(app.save_items())
                    self.assertTrue(app.save_settings())
                    app.set_active_list(l1["id"])
                    _pump(app_root, 6)

                    # Mehrfachauswahl im Hauptbaum bleibt erhalten
                    all_iids = app.tree.get_children("")
                    self.assertGreaterEqual(len(all_iids), 4)
                    app.tree.selection_set(all_iids[:3])
                    self.assertEqual(len(app.tree.selection()), 3)

                    # Drag-and-drop & Undo im Fachbaum bleiben erhalten
                    tree = app.sidebar_listbox
                    f1_iid, f2_iid = f"folder:{f1['id']}", f"folder:{f2['id']}"
                    bx, by, _bw, bh = tree.bbox(f1_iid)
                    tx, ty, _tw, th = tree.bbox(f2_iid)
                    p_start = SimpleNamespace(widget=tree, x=bx + 20, y=by + bh // 2, state=0,
                                              x_root=tree.winfo_rootx() + bx + 20, y_root=tree.winfo_rooty() + by + bh // 2)
                    p_end = SimpleNamespace(widget=tree, x=tx + 20, y=ty + th // 2, state=0,
                                            x_root=tree.winfo_rootx() + tx + 20, y_root=tree.winfo_rooty() + ty + th // 2)
                    app.on_sidebar_drag_start(p_start)
                    app.on_sidebar_drag_motion(p_end)
                    app.on_sidebar_drag_end(p_end)
                    _pump(app_root, 4)
                    self.assertEqual(app.get_folder(f1["id"])["parent_id"], f2["id"])
                    app.undo_last_change()
                    _pump(app_root, 4)
                    self.assertIsNone(app.get_folder(f1["id"]).get("parent_id"))

                    # Echte produktive WorkspaceHost-Einbindung (kein stiller Rückfall)
                    self.assertIsInstance(app.workspace_host, WorkspaceHost)
                    self.assertIs(app.shell, app.workspace_host)
                    self.assertIs(app.sidebar_shell, app.workspace_host.sidebar)
                    self.assertIs(app.sidebar_frame.master, app.workspace_host.navigation.expanded_container)
                    self.assertIs(app.sidebar_rail, app.workspace_host.navigation.compact_container)
                    self.assertIs(app.header_card.master, app.root)
                    # VIS-01 bis VIS-05 (Gestaltungsabnahme): Rollen statt Einzelwerte.
                    _pump(app_root, 8)
                    card_role = app.theme["card"]
                    self.assertEqual(str(app.view_switch.cget("bg")), card_role)          # VIS-01
                    self.assertEqual(str(app.header_card.cget("bg")), app.theme["bg"])
                    self.assertEqual(app.header_card.glass, app.glass_enabled())          # VIS-02
                    glass_items = [app.header_card.itemcget(i, "state") for i in
                                   (app.header_card._glass_edge, app.header_card._glass_light)]
                    self.assertEqual(glass_items, ["normal"] * 2 if app.glass_enabled() else ["hidden"] * 2)
                    gap = app.workspace_host.sidebar_end_gap                              # VIS-03
                    self.assertEqual(gap.winfo_height(), glide_design.header_layout()["sidebar_end_gap"])
                    self.assertLessEqual(gap.winfo_rooty() + gap.winfo_height(),
                                         app.workspace_host.sidebar_divider.winfo_rooty())
                    if app.header_card.tools.winfo_manager():                             # VIS-05
                        self.assertEqual(app.header_card.tools.pack_info()["pady"][0],
                                         glide_design.header_layout()["tools_gap"])
                    self.assertEqual(app.search_button.drawn_icon, "search")              # VIS-04
                    self.assertIs(app._workspace_pane, app.workspace_host.area)
                    self.assertIs(app.workspace_host.area.master, app.workspace_host)
                    self.assertEqual(app.sidebar_controller._build_counts, {"expanded": 1, "compact": 1})
                    exp_frame_id = app.sidebar_frame.winfo_id()
                    sb_tree_id = app.sidebar_listbox.winfo_id()
                    sys_tree_id = app.system_listbox.winfo_id()

                    # Schmale und ausgeblendete Seitenleiste + Einstellungen erreichbar
                    self.assertTrue(app.workspace_host.settings_button.winfo_ismapped())
                    app.toggle_sidebar_narrow()
                    _pump(app_root, 4)
                    self.assertTrue(app.sidebar_narrow())
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")
                    self.assertTrue(app.sidebar_rail.winfo_ismapped())
                    self.assertFalse(app.sidebar_frame.winfo_ismapped())
                    self.assertTrue(app.workspace_host.settings_button.winfo_ismapped())
                    app.toggle_sidebar()
                    _pump(app_root, 4)
                    self.assertFalse(app.settings.get("sidebar_visible", True))
                    self.assertTrue(app.settings.get("sidebar_narrow", False))
                    self.assertFalse(app.sidebar_shell.winfo_ismapped())
                    app.toggle_sidebar()
                    _pump(app_root, 4)
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")
                    self.assertEqual(app.sidebar_frame.winfo_id(), exp_frame_id)
                    self.assertEqual(app.sidebar_listbox.winfo_id(), sb_tree_id)
                    self.assertEqual(app.system_listbox.winfo_id(), sys_tree_id)
                    self.assertEqual(app.sidebar_controller._build_counts, {"expanded": 1, "compact": 1})
                    self.assertTrue(callable(app.show_settings_dialog))
                    self.assertEqual(app_errs, [])
                finally:
                    app.on_close()
        finally:
            if old_data is None:
                os.environ.pop("GLIDE_DATA_DIR", None)
            else:
                os.environ["GLIDE_DATA_DIR"] = old_data
            if old_mode is None:
                os.environ.pop("GLIDE_TEST_MODE", None)
            else:
                os.environ["GLIDE_TEST_MODE"] = old_mode
            self.root = tk.Tk()
            self.root.geometry("980x640+30+30")
            self.root.report_callback_exception = lambda *_exc: self.errors.append(repr(_exc[1]))

    def test_11_alte_boolean_einstellungen_und_neustart_roundtrip(self):
        with tempfile.TemporaryDirectory(prefix="glide-g62-cfg-") as td:
            cfg_file = Path(td) / "settings.json"
            for expected in ("compact", "hidden", "expanded"):
                cfg = json.loads(cfg_file.read_text(encoding="utf-8")) if cfg_file.exists() else {}
                def _save(data=cfg):
                    cfg_file.write_text(json.dumps(data), encoding="utf-8")
                    return True
                win, proto, _live_cfg, _s = self._build_proto(settings=cfg, save_settings=_save)
                proto.set_state(expected, persist=True)
                proto.close()
                win.destroy()

                reloaded = json.loads(cfg_file.read_text(encoding="utf-8"))
                self.assertEqual(set(reloaded) & {"sidebar_visible", "sidebar_narrow"}, {"sidebar_visible", "sidebar_narrow"})
                self.assertEqual(sidebar_host.SidebarStateBridge.state_from_settings(reloaded), expected)

            # R04: Separate Sichtbarkeitsaktion erhält sidebar_narrow=True über Neustart hinweg
            cfg_file.write_text(json.dumps({"sidebar_visible": True, "sidebar_narrow": True}), encoding="utf-8")
            cfg_a = json.loads(cfg_file.read_text(encoding="utf-8"))
            win_a, proto_a, _c, _s = self._build_proto(
                settings=cfg_a, save_settings=lambda: (cfg_file.write_text(json.dumps(cfg_a), encoding="utf-8"), True)[1]
            )
            proto_a.toggle_visibility()
            proto_a.close()
            win_a.destroy()

            reloaded_hidden = json.loads(cfg_file.read_text(encoding="utf-8"))
            self.assertEqual(reloaded_hidden, {"sidebar_visible": False, "sidebar_narrow": True})
            win_b, proto_b, _c2, _s2 = self._build_proto(
                settings=reloaded_hidden,
                save_settings=lambda: (cfg_file.write_text(json.dumps(reloaded_hidden), encoding="utf-8"), True)[1],
            )
            self.assertEqual(proto_b.state, "hidden")
            proto_b.toggle_visibility()
            self.assertEqual(proto_b.state, "compact")
            self.assertEqual(reloaded_hidden, {"sidebar_visible": True, "sidebar_narrow": True})
            proto_b.close()
            win_b.destroy()

    def test_12_wiederholter_aufbau_und_abbau_ohne_lecks(self):
        closed_calls = []
        base_timers = len(self.root.tk.splitlist(self.root.tk.call("after", "info")))
        for _ in range(10):
            win, proto, _cfg, _state = self._build_proto(on_close=lambda: closed_calls.append(1))
            router = ScrollRouter.for_widget(proto.host)
            self.assertEqual(len(router._areas), 1)
            proto.set_state("compact", persist=False)
            _pump(self.root)
            proto.close()
            proto.set_state("expanded", persist=False)
            win.destroy()
            _pump(self.root)
            self.assertEqual(len(router._areas), 0)
            self.assertEqual(len(router._bindings), 0)
        self.assertEqual(len(closed_calls), 10)
        after_timers = len(self.root.tk.splitlist(self.root.tk.call("after", "info")))
        self.assertLessEqual(after_timers, base_timers + 1)

    def test_13_zustandswechsel_performance_stabil(self):
        win, proto, _cfg, state = self._build_proto()
        try:
            t0 = time.perf_counter()
            for _ in range(10):
                proto.set_state("compact", persist=False)
                self.root.update()
                proto.set_state("hidden", persist=False)
                self.root.update()
                proto.set_state("expanded", persist=False)
                self.root.update()
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            self.assertLess(elapsed_ms, 3000.0)
            self.assertEqual(state["builds"], {"expanded": 1, "compact": 1})
        finally:
            proto.close()
            win.destroy()

    def test_14_bestehende_referenzhosts_lauffaehig(self):
        env = dict(os.environ)
        old_pp = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = f"{SRC}{os.pathsep}{old_pp}" if old_pp else str(SRC)
        proc = subprocess.run(
            [sys.executable, "-B", str(REPO / "tests" / "fixtures" / "shell_referenzhosts" / "hosts.py")],
            cwd=str(REPO),
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)

    def test_15_produktive_listapp_alle_bedienwege_r01_r07_und_neustart(self):
        self.root.destroy()
        old_data = os.environ.get("GLIDE_DATA_DIR")
        old_mode = os.environ.get("GLIDE_TEST_MODE")
        try:
            with tempfile.TemporaryDirectory(prefix="glide-g62-prod-") as td:
                os.environ["GLIDE_DATA_DIR"] = td
                os.environ["GLIDE_TEST_MODE"] = "1"
                loader = importlib.machinery.SourceFileLoader("glide_g62_prod_app", str(SRC / "app.pyw"))
                mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
                sys.modules[loader.name] = mod
                loader.exec_module(mod)

                def _launch(cfg_override=None):
                    if cfg_override is not None:
                        Path(td, "settings.json").write_text(json.dumps(cfg_override), encoding="utf-8")
                    r = tk.Tk()
                    r.geometry("1280x840+20+20")
                    errs = []
                    r.report_callback_exception = lambda *_exc: errs.append(repr(_exc[1]))
                    inst = mod.ListApp(r)
                    inst.show_info = lambda *a, **k: None
                    inst.ask_yes_no = lambda *a, **k: True
                    inst.show_error = lambda *a, **k: errs.append(repr(a))
                    inst.show_warning = lambda *a, **k: errs.append(repr(a))
                    _pump(r, 6)
                    return r, inst, errs

                # Neustart mit (sidebar_visible=False, sidebar_narrow=True) (R04)
                prev_lang = mod.glide_i18n.get_language()
                r1, app1, errs1 = _launch({"sidebar_visible": False, "sidebar_narrow": True, "language": "de"})
                router = ScrollRouter.for_widget(app1.root)
                try:
                    self.assertEqual(app1.workspace_host.sidebar_state, "hidden")
                    self.assertFalse(app1.sidebar_shell.winfo_ismapped())
                    # Produktiver Menüweg: Ansicht -> Seitenleiste stellt compact wieder her
                    sidebar_menu_item = None
                    for menu in app1.menus:
                        end = menu.index("end")
                        if end is None:
                            continue
                        for i in range(end + 1):
                            if menu.type(i) == "command" and menu.entrycget(i, "label") in ("Seitenleiste", "Sidebar"):
                                sidebar_menu_item = (menu, i)
                                break
                        if sidebar_menu_item is not None:
                            break
                    self.assertIsNotNone(sidebar_menu_item)
                    sidebar_menu_item[0].invoke(sidebar_menu_item[1])
                    _pump(r1, 4)
                    self.assertEqual(app1.workspace_host.sidebar_state, "compact")
                    self.assertTrue(app1.sidebar_rail.winfo_ismapped())

                    # Gemeinsamer Dreifach-Umschalter durchläuft alle Zustände & speichert
                    self.assertEqual(app1.sidebar_controller.toggle(), "hidden")
                    _pump(r1, 4)
                    self.assertFalse(app1.sidebar_shell.winfo_ismapped())
                    self.assertEqual(app1.sidebar_controller.toggle(), "expanded")
                    _pump(r1, 4)
                    self.assertEqual(app1.workspace_host.sidebar_state, "expanded")
                    self.assertTrue(app1.sidebar_frame.winfo_ismapped())

                    # R02: Speicherfehler belässt sichtbaren Zustand & Datei konsistent; Neuzuweisung von app.settings
                    orig_save = app1.save_settings
                    app1.save_settings = lambda *a, **k: False
                    app1.toggle_sidebar()
                    _pump(r1, 4)
                    self.assertEqual(app1.workspace_host.sidebar_state, "expanded")
                    self.assertTrue(app1.settings.get("sidebar_visible", True))
                    app1.save_settings = orig_save
                    app1.settings = dict(app1.settings)
                    app1.toggle_sidebar_narrow()
                    _pump(r1, 4)
                    self.assertEqual(app1.workspace_host.sidebar_state, "compact")

                    # R06: Kompaktmodus über mehrere Ansichtswechsel + Theme-/Sprachwechsel + Rückkehr
                    app1.enter_compact_mode()
                    _pump(r1, 4)
                    self.assertEqual(app1.workspace_host.sidebar_state, "hidden")
                    self.assertFalse(app1.sidebar_shell.winfo_ismapped())
                    app1.set_home_view()
                    app1.set_plan_day_view()
                    app1.set_design("dark")
                    _pump(r1, 4)
                    self.assertFalse(app1.sidebar_shell.winfo_ismapped())
                    app1.leave_compact_mode()
                    _pump(r1, 4)
                    self.assertEqual(app1.workspace_host.sidebar_state, "compact")
                    self.assertTrue(app1.sidebar_rail.winfo_ismapped())

                    # Zurück auf expanded; Sprachwechsel aktualisiert Footer; Settings-Footer öffnet Dialog; ScrollRouter nur 1x am Root
                    app1.toggle_sidebar_narrow()
                    mod.glide_i18n.set_language("en")
                    app1.refresh_sidebar_locale()
                    _pump(r1, 4)
                    self.assertEqual(app1.workspace_host.settings_button.text, "Settings")
                    opened_settings = []
                    from unittest import mock
                    with mock.patch.object(
                        app1,
                        "run_modal",
                        lambda dlg: (opened_settings.append(hasattr(dlg, "settings_view")), dlg.destroy() if dlg.winfo_exists() else None),
                    ):
                        app1.workspace_host.settings_button.invoke()
                    self.assertEqual(opened_settings, [True])
                    self.assertIs(router, ScrollRouter.for_widget(app1.workspace_host))
                    self.assertGreaterEqual(len(router.areas()), 1)

                    # R03/R07 auf produktiver ListApp: native Textgrenze im Inhaltsbereich schluckt kein äußeres Canvas
                    outer = tk.Canvas(app1.workspace_host.area, yscrollincrement=10, scrollregion=(0, 0, 300, 2000))
                    outer.pack(fill="both", expand=True)
                    router.register(outer)
                    txt = tk.Text(outer, height=4, width=25)
                    for i in range(40):
                        txt.insert("end", f"P{i}\n")
                    outer.create_window(0, 0, window=txt, anchor="nw")
                    _pump(r1, 4)
                    txt.yview_moveto(1.0)
                    txt.yview_scroll(-1, "units")
                    outer.yview_moveto(0.0)
                    _pump(r1, 2)
                    _wheel_down(txt)
                    _pump(r1, 2)
                    self.assertEqual(txt.yview()[1], 1.0)
                    self.assertEqual(outer.yview()[0], 0.0)
                    outer.destroy()

                    self.assertEqual(errs1, [])
                finally:
                    mod.glide_i18n.set_language(prev_lang)
                    app1.on_close()
                    self.assertTrue(app1.workspace_host._closed)
                    self.assertTrue(router.closed)
        finally:
            if old_data is None:
                os.environ.pop("GLIDE_DATA_DIR", None)
            else:
                os.environ["GLIDE_DATA_DIR"] = old_data
            if old_mode is None:
                os.environ.pop("GLIDE_TEST_MODE", None)
            else:
                os.environ["GLIDE_TEST_MODE"] = old_mode
            self.root = tk.Tk()
            self.root.geometry("980x640+30+30")
            self.root.report_callback_exception = lambda *_exc: self.errors.append(repr(_exc[1]))

    def test_16_r08_produktiver_kopfschalter_dreifachzyklus_und_tooltips(self):
        self.root.destroy()
        old_data = os.environ.get("GLIDE_DATA_DIR")
        old_mode = os.environ.get("GLIDE_TEST_MODE")
        try:
            with tempfile.TemporaryDirectory(prefix="glide-g62-r08-") as td:
                os.environ["GLIDE_DATA_DIR"] = td
                os.environ["GLIDE_TEST_MODE"] = "1"
                loader = importlib.machinery.SourceFileLoader("glide_g62_r08_app", str(SRC / "app.pyw"))
                mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
                sys.modules[loader.name] = mod
                loader.exec_module(mod)

                Path(td, "settings.json").write_text(
                    json.dumps({"sidebar_visible": True, "sidebar_narrow": False, "language": "de"}),
                    encoding="utf-8",
                )
                r = tk.Tk()
                r.geometry("1280x860+20+20")
                errs = []
                r.report_callback_exception = lambda *_exc: errs.append(repr(_exc[1]))
                app = mod.ListApp(r)
                app.show_info = lambda *a, **k: None
                app.ask_yes_no = lambda *a, **k: True
                prev_lang = mod.glide_i18n.get_language()
                mod.glide_i18n.set_language("de")
                app.refresh_sidebar_locale()
                _pump(r, 6)
                r.focus_force()
                _pump(r, 2)

                def _click_header_toggle():
                    btn = app.sidebar_toggle_button
                    btn.event_generate("<ButtonPress-1>", x=5, y=5)
                    btn.event_generate("<ButtonRelease-1>", x=5, y=5)
                    _pump(r, 4)

                def _tip_text():
                    src = next(t.text for t in app.workspace_host._tooltips if t.widget is app.sidebar_toggle_button)
                    text = src() if callable(src) else src
                    binding = app.sidebar_toggle_button._glide_accessibility
                    self.assertFalse(binding.closed)
                    self.assertEqual(binding.attributes().name, text)
                    return text

                try:
                    btn = app.sidebar_toggle_button
                    self.assertTrue(btn.winfo_ismapped())
                    self.assertEqual(app.workspace_host.sidebar_state, "expanded")
                    self.assertEqual(_tip_text(), "Leiste verschmälern")

                    # 1) Realer Klick: expanded -> compact
                    _click_header_toggle()
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")
                    self.assertTrue(app.sidebar_rail.winfo_ismapped())
                    self.assertFalse(app.sidebar_frame.winfo_ismapped())
                    self.assertTrue(btn.winfo_ismapped())
                    self.assertEqual(_tip_text(), "Leiste ausblenden")
                    self.assertEqual(
                        (app.settings.get("sidebar_visible"), app.settings.get("sidebar_narrow")),
                        (True, True),
                    )

                    # 2) Realer Klick: compact -> hidden (Fokus landet im Baum)
                    _click_header_toggle()
                    self.assertEqual(app.workspace_host.sidebar_state, "hidden")
                    self.assertFalse(app.sidebar_shell.winfo_ismapped())
                    self.assertTrue(btn.winfo_ismapped())
                    self.assertEqual(_tip_text(), "Leiste einblenden")
                    self.assertIs(r.focus_get(), app.tree)
                    self.assertFalse(app.settings.get("sidebar_visible"))

                    # 3) Realer Klick: hidden -> expanded
                    _click_header_toggle()
                    self.assertEqual(app.workspace_host.sidebar_state, "expanded")
                    self.assertTrue(app.sidebar_frame.winfo_ismapped())
                    self.assertTrue(btn.winfo_ismapped())
                    self.assertEqual(_tip_text(), "Leiste verschmälern")
                    self.assertEqual(
                        (app.settings.get("sidebar_visible"), app.settings.get("sidebar_narrow")),
                        (True, False),
                    )

                    # Sprachwechsel DE -> EN aktualisiert Kopftooltip in allen 3 Zuständen
                    mod.glide_i18n.set_language("en")
                    app.refresh_sidebar_locale()
                    _pump(r, 3)
                    self.assertEqual(_tip_text(), "Narrow sidebar")
                    _click_header_toggle()
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")
                    self.assertEqual(_tip_text(), "Hide sidebar")
                    _click_header_toggle()
                    self.assertEqual(app.workspace_host.sidebar_state, "hidden")
                    self.assertEqual(_tip_text(), "Show sidebar")

                    # R04 bleibt über separate Sichtbarkeitsaktion (`toggle_sidebar` / Menü) erhalten
                    _click_header_toggle()
                    _click_header_toggle()  # -> compact (narrow=True)
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")
                    app.toggle_sidebar()
                    _pump(r, 3)
                    self.assertEqual(app.workspace_host.sidebar_state, "hidden")
                    self.assertEqual(
                        (app.settings.get("sidebar_visible"), app.settings.get("sidebar_narrow")),
                        (False, True),
                    )
                    app.toggle_sidebar()
                    _pump(r, 3)
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")

                    # R02: Speicherfehler über den realen Kopfschalter lässt Zustand & Datei konsistent
                    orig_save = app.save_settings
                    app.save_settings = lambda *a, **k: False
                    _click_header_toggle()
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")
                    self.assertTrue(app.sidebar_rail.winfo_ismapped())
                    self.assertTrue(app.settings.get("sidebar_visible"))
                    self.assertTrue(app.settings.get("sidebar_narrow"))
                    app.save_settings = orig_save

                    # R06: Kompaktmodus blendet Leiste vorübergehend aus und stellt compact wieder her
                    app.enter_compact_mode()
                    _pump(r, 4)
                    app.set_home_view()
                    _pump(r, 3)
                    self.assertFalse(app.sidebar_shell.winfo_ismapped())
                    app.leave_compact_mode()
                    _pump(r, 4)
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")
                    self.assertTrue(app.sidebar_rail.winfo_ismapped())
                    self.assertEqual(errs, [])
                finally:
                    mod.glide_i18n.set_language(prev_lang)
                    app.on_close()
        finally:
            if old_data is None:
                os.environ.pop("GLIDE_DATA_DIR", None)
            else:
                os.environ["GLIDE_DATA_DIR"] = old_data
            if old_mode is None:
                os.environ.pop("GLIDE_TEST_MODE", None)
            else:
                os.environ["GLIDE_TEST_MODE"] = old_mode
            self.root = tk.Tk()
            self.root.geometry("980x640+30+30")
            self.root.report_callback_exception = lambda *_exc: self.errors.append(repr(_exc[1]))

    def test_17_variante_b_einstellungszugaenge_kopfgeometrie_fokus_a11y_und_persistenz(self):
        self.root.destroy()
        old_data = os.environ.get("GLIDE_DATA_DIR")
        old_mode = os.environ.get("GLIDE_TEST_MODE")
        try:
            with tempfile.TemporaryDirectory(prefix="glide-g62-varb-") as td:
                os.environ["GLIDE_DATA_DIR"] = td
                os.environ["GLIDE_TEST_MODE"] = "1"
                loader = importlib.machinery.SourceFileLoader("glide_g62_varb_app", str(SRC / "app.pyw"))
                mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
                sys.modules[loader.name] = mod
                loader.exec_module(mod)

                Path(td, "settings.json").write_text(
                    json.dumps({"sidebar_visible": True, "sidebar_narrow": False, "language": "de"}),
                    encoding="utf-8",
                )

                def _launch():
                    r = tk.Tk()
                    r.geometry("1280x860+20+20")
                    errs = []
                    r.report_callback_exception = lambda *_exc: errs.append(repr(_exc[1]))
                    inst = mod.ListApp(r)
                    inst.show_info = lambda *a, **k: None
                    inst.ask_yes_no = lambda *a, **k: True
                    inst.show_error = lambda *a, **k: errs.append(repr(a))
                    inst.show_warning = lambda *a, **k: errs.append(repr(a))
                    _pump(r, 6)
                    return r, inst, errs

                def _click_widget(widget, root):
                    widget.event_generate("<ButtonPress-1>", x=8, y=8)
                    widget.event_generate("<ButtonRelease-1>", x=8, y=8)
                    _pump(root, 5)

                def _footer_tip(host, widget):
                    for tip in host._tooltips:
                        if tip.widget is widget:
                            return tip.text() if callable(tip.text) else tip.text
                    return None

                def _find_entry_by_class(widget, cls_name):
                    if widget.winfo_class() == cls_name:
                        return widget
                    for child in widget.winfo_children():
                        found = _find_entry_by_class(child, cls_name)
                        if found is not None:
                            return found
                    return None

                def _find_settings_menu(menubar):
                    labels = ("Einstellungen", "Settings")
                    stack = [menubar]
                    while stack:
                        m = stack.pop(0)
                        end = m.index("end")
                        if end is None:
                            continue
                        for idx in range(end + 1):
                            kind = m.type(idx)
                            if kind == "cascade":
                                sub = m.entrycget(idx, "menu")
                                if sub:
                                    stack.append(m.nametowidget(sub))
                            elif kind == "command" and m.entrycget(idx, "label") in labels:
                                return m, idx
                    return None, None

                from unittest import mock

                r, app, errs = _launch()
                prev_lang = mod.glide_i18n.get_language()
                mod.glide_i18n.set_language("de")
                app.refresh_sidebar_locale()
                _pump(r, 4)

                opened = []

                def _record_modal(label):
                    def _handler(dlg):
                        opened.append((label, bool(getattr(dlg, "settings_view", None) is not None)))
                        if dlg.winfo_exists():
                            dlg.destroy()
                    return _handler

                try:
                    # 1. Kopfgeometrie & Entfernung von ListApp.settings_button
                    self.assertFalse(hasattr(app, "settings_button"))
                    self.assertEqual(
                        app.header_controls.pack_slaves(),
                        [app.capture_button, app.search_button],
                    )
                    self.assertIn(str(app.capture_button.pack_info().get("padx")), ("0", "(0, 0)", "0 0"))
                    self.assertEqual(int(app.header_controls_slot.cget("width")), app.packed_width(app.header_controls))
                    hdr_right = app.header_frame.winfo_rootx() + app.header_frame.winfo_width()
                    cap_right = app.capture_button.winfo_rootx() + app.capture_button.winfo_width()
                    self.assertLessEqual(cap_right, hdr_right)
                    # Keine Überlappung von links nach rechts
                    self.assertLess(
                        app.capture_button.winfo_rootx() + app.capture_button.winfo_width(),
                        app.sidebar_toggle_button.winfo_rootx(),
                    )
                    self.assertLess(
                        app.search_button.winfo_rootx() + app.search_button.winfo_width(),
                        app.capture_button.winfo_rootx(),
                    )

                    # Minimal-Header (Überlaufmenü) & Erinnerungs-Badge rechtsbündig
                    app._header_density = "minimal"
                    app._header_tight = True
                    app.pack_header_controls()
                    _pump(r, 3)
                    self.assertIs(app.header_controls.pack_slaves()[0], app.header_overflow_button)
                    self.assertIn(str(app.header_overflow_button.pack_info().get("padx")), ("0", "(0, 0)", "0 0"))

                    overflow_menu = app._new_themed_popup_menu()
                    saved_menu_factory = app._new_themed_popup_menu
                    overflow_menu.tk_popup = lambda *a, **k: None
                    app._new_themed_popup_menu = lambda: overflow_menu
                    try:
                        app.show_header_overflow_menu()
                        labels = [overflow_menu.entrycget(i, "label")
                                  for i in range(overflow_menu.index("end") + 1)
                                  if overflow_menu.type(i) == "command"]
                        self.assertFalse({"Einstellungen", "Settings"}.intersection(labels))
                    finally:
                        app._new_themed_popup_menu = saved_menu_factory
                        overflow_menu.destroy()

                    app.apply_reminder_badge(2)
                    _pump(r, 3)
                    self.assertIs(app.header_controls.pack_slaves()[0], app.notifications_button)
                    self.assertIn(str(app.notifications_button.pack_info().get("padx")), ("0", "(0, 0)", "0 0"))
                    app.apply_reminder_badge(0)
                    app._header_density = None
                    app._header_tight = False
                    app.sync_header_density()
                    _pump(r, 4)
                    self.assertIs(app.header_controls.pack_slaves()[0], app.capture_button)

                    # 2. Erweiterter Zustand: Fußzeile per Mausklick & Tastatur + Accessibility
                    self.assertEqual(app.workspace_host.sidebar_state, "expanded")
                    btn_exp = app.workspace_host.settings_button
                    self.assertTrue(btn_exp.winfo_ismapped())
                    self.assertEqual(btn_exp.text, "Einstellungen")
                    nav = app.system_listbox
                    icon_width = int(nav.column("icon", "width"))
                    self.assertEqual(btn_exp.winfo_rootx(), nav.winfo_rootx())
                    self.assertEqual(btn_exp.winfo_height(), 34)
                    toggle = app.sidebar_toggle_button
                    self.assertIs(type(toggle), type(app.capture_button))
                    for peer in (app.capture_button, app.search_button):
                        self.assertEqual(toggle.winfo_height(), peer.winfo_height())
                        self.assertEqual(toggle.winfo_rooty(), peer.winfo_rooty())
                        self.assertEqual(toggle.border_color, peer.border_color)
                        # Compare painted outlines even when the canvas bounds agree.
                        self.assertEqual(toggle.bbox(toggle.find_all()[0])[1::2],
                                         peer.bbox(peer.find_all()[0])[1::2])
                    self.assertEqual(btn_exp.font, app.sidebar_section_font())
                    icon = btn_exp.find_withtag("settings_symbol")
                    self.assertEqual(btn_exp.itemcget(icon, "text"), "⚙")
                    self.assertEqual(btn_exp.coords(icon)[0], icon_width / 2)
                    self.assertEqual(btn_exp.text_inset, icon_width + 4)
                    self.assertEqual(btn_exp.winfo_width(), nav.winfo_width())
                    btn_exp.event_generate("<Enter>")
                    self.assertEqual(btn_exp.cget("bg"), app.theme["hover"])
                    self.assertEqual(_footer_tip(app.workspace_host, btn_exp), "")
                    btn_exp.event_generate("<Leave>")
                    self.assertEqual(btn_exp.cget("bg"), app.theme["card"])
                    self.assertEqual(int(btn_exp.cget("takefocus")), 1)
                    self.assertIsNotNone(getattr(btn_exp, "_glide_accessibility", None))
                    self.assertEqual(getattr(btn_exp, "_accessible_name", None), "Einstellungen")
                    with mock.patch.object(app, "run_modal", _record_modal("expanded_click")):
                        _click_widget(btn_exp, r)
                    with mock.patch.object(app, "run_modal", _record_modal("expanded_key")):
                        btn_exp.focus_force()
                        _pump(r, 2)
                        btn_exp.event_generate("<Return>")
                        _pump(r, 4)

                    # 3. Kompakter Zustand über R08-Kopfschalter: Zahnrad, Tooltip, A11y, Klick & Leertaste
                    _click_widget(app.sidebar_toggle_button, r)
                    self.assertEqual(app.workspace_host.sidebar_state, "compact")
                    btn_cmp = app.workspace_host.settings_button
                    self.assertTrue(btn_cmp.winfo_ismapped())
                    self.assertEqual(btn_cmp.text, "⚙")
                    self.assertTrue(btn_cmp.icon)
                    self.assertEqual(btn_cmp.font, app.sidebar_symbol_font())
                    self.assertEqual(btn_cmp.winfo_width(), btn_cmp.winfo_height())
                    self.assertEqual(int(btn_cmp.cget("takefocus")), 1)
                    self.assertIsNotNone(getattr(btn_cmp, "_glide_accessibility", None))
                    self.assertEqual(getattr(btn_cmp, "_accessible_name", None), "Einstellungen")
                    self.assertEqual(_footer_tip(app.workspace_host, btn_cmp), "Einstellungen")
                    with mock.patch.object(app, "run_modal", _record_modal("compact_click")):
                        _click_widget(btn_cmp, r)
                    with mock.patch.object(app, "run_modal", _record_modal("compact_key")):
                        btn_cmp.focus_force()
                        _pump(r, 2)
                        btn_cmp.event_generate("<KeyPress-space>")
                        _pump(r, 4)

                    # 4. Ausgeblendeter Zustand über R08-Kopfschalter: Menü, macOS App-Menü, Ctrl+, & Cmd+,
                    _click_widget(app.sidebar_toggle_button, r)
                    self.assertEqual(app.workspace_host.sidebar_state, "hidden")
                    self.assertFalse(app.sidebar_shell.winfo_ismapped())
                    self.assertFalse(app.workspace_host.settings_button.winfo_ismapped())
                    self.assertIs(r.focus_get(), app.tree)

                    menu_obj, menu_idx = _find_settings_menu(app.menubar)
                    self.assertIsNotNone(menu_obj)
                    self.assertIn(",", str(menu_obj.entrycget(menu_idx, "accelerator")))
                    with mock.patch.object(app, "run_modal", _record_modal("menubar")):
                        menu_obj.invoke(menu_idx)
                        _pump(r, 5)

                    with mock.patch.object(app, "run_modal", _record_modal("ctrl_comma")):
                        app.tree.focus_force()
                        _pump(r, 2)
                        r.event_generate("<Control-comma>")
                        _pump(r, 5)

                    if str(r.tk.call("tk", "windowingsystem")) == "aqua":
                        self.assertTrue(bool(r.tk.call("info", "commands", "::tk::mac::ShowPreferences")))
                        with mock.patch.object(app, "run_modal", _record_modal("mac_app_menu")):
                            r.tk.call("::tk::mac::ShowPreferences")
                            _pump(r, 5)
                        with mock.patch.object(app, "run_modal", _record_modal("cmd_comma")):
                            app.tree.focus_set()
                            _pump(r, 2)
                            r.tk.call("::tk::mac::ShowPreferences")
                            r.event_generate("<Command-comma>")
                            _pump(r, 5)

                    # 5. Hauptfenster-Kompaktmodus: Menü-Aktionsauswahl + Kürzel, danach Rückkehr
                    _click_widget(app.sidebar_toggle_button, r)  # hidden -> expanded
                    self.assertEqual(app.workspace_host.sidebar_state, "expanded")
                    app.enter_compact_mode()
                    _pump(r, 6)
                    self.assertFalse(app.sidebar_shell.winfo_ismapped())
                    self.assertTrue(app.compact_menu_button.winfo_ismapped())
                    with mock.patch.object(app, "run_modal", _record_modal("compact_window_menu")):
                        _click_widget(app.compact_menu_button, r)
                        self.assertTrue(app.action_chooser_open())
                        chooser_frame = app._action_chooser["stage"]
                        entry_w = _find_entry_by_class(chooser_frame, "Entry")
                        self.assertIsNotNone(entry_w)
                        entry_w.focus_force()
                        _pump(r, 2)
                        self.assertIs(r.focus_get(), entry_w)
                        entry_w.insert("end", "Einstellungen")
                        _pump(r, 3)
                        entry_w.event_generate("<Return>")
                        _pump(r, 6)
                        self.assertFalse(app.action_chooser_open())
                    with mock.patch.object(app, "run_modal", _record_modal("compact_window_ctrl_comma")):
                        r.focus_force()
                        _pump(r, 2)
                        r.event_generate("<Control-comma>")
                        _pump(r, 5)
                    app.leave_compact_mode()
                    _pump(r, 6)
                    self.assertEqual(app.workspace_host.sidebar_state, "expanded")
                    self.assertTrue(app.sidebar_frame.winfo_ismapped())

                    # 6. Light/Dark & DE/EN Live-Wechsel auf Footer, Accessibility & R08-Tooltip
                    app.set_design("dark")
                    _pump(r, 4)
                    self.assertFalse(hasattr(app, "settings_button"))
                    self.assertTrue(app.workspace_host.settings_button.winfo_ismapped())
                    self.assertIsNotNone(getattr(app.workspace_host.settings_button, "_glide_accessibility", None))
                    app.set_design("light")
                    _pump(r, 4)

                    mod.glide_i18n.set_language("en")
                    app.refresh_sidebar_locale()
                    _pump(r, 4)
                    self.assertEqual(app.workspace_host.settings_button.text, "Settings")
                    self.assertEqual(app.workspace_host.settings_button._accessible_name, "Settings")
                    self.assertEqual(_footer_tip(app.workspace_host, app.sidebar_toggle_button), "Narrow sidebar")
                    _click_widget(app.sidebar_toggle_button, r)  # -> compact
                    self.assertEqual(app.workspace_host.settings_button._accessible_name, "Settings")
                    self.assertEqual(_footer_tip(app.workspace_host, app.workspace_host.settings_button), "Settings")
                    self.assertEqual(_footer_tip(app.workspace_host, app.sidebar_toggle_button), "Hide sidebar")

                    mod.glide_i18n.set_language("de")
                    app.refresh_sidebar_locale()
                    _pump(r, 4)
                    self.assertEqual(app.workspace_host.settings_button._accessible_name, "Einstellungen")
                    self.assertEqual(_footer_tip(app.workspace_host, app.workspace_host.settings_button), "Einstellungen")

                    expected_paths = [
                        "expanded_click",
                        "expanded_key",
                        "compact_click",
                        "compact_key",
                        "menubar",
                        "ctrl_comma",
                    ]
                    if str(r.tk.call("tk", "windowingsystem")) == "aqua":
                        expected_paths.extend(["mac_app_menu", "cmd_comma"])
                    expected_paths.extend(["compact_window_menu", "compact_window_ctrl_comma"])
                    self.assertEqual([lbl for lbl, _ok in opened], expected_paths)
                    self.assertTrue(all(ok for _lbl, ok in opened))
                    self.assertEqual(errs, [])
                finally:
                    mod.glide_i18n.set_language(prev_lang)
                    app.on_close()
                    try:
                        if r.winfo_exists():
                            r.destroy()
                    except tk.TclError:
                        pass

                # 7. Persistenz- & Neustart-Roundtrip (compact bleibt erhalten)
                r2, app2, errs2 = _launch()
                try:
                    self.assertFalse(hasattr(app2, "settings_button"))
                    self.assertEqual(app2.workspace_host.sidebar_state, "compact")
                    self.assertTrue(app2.sidebar_rail.winfo_ismapped())
                    self.assertTrue(app2.workspace_host.settings_button.winfo_ismapped())
                    self.assertEqual(app2.workspace_host.settings_button.text, "⚙")
                    self.assertEqual(app2.workspace_host.settings_button._accessible_name, "Einstellungen")
                    opened2 = []
                    with mock.patch.object(app2, "run_modal", lambda d: (opened2.append(hasattr(d, "settings_view")), d.destroy() if d.winfo_exists() else None)):
                        _click_widget(app2.workspace_host.settings_button, r2)
                    self.assertEqual(opened2, [True])
                    self.assertEqual(errs2, [])
                finally:
                    app2.on_close()
                    try:
                        if r2.winfo_exists():
                            r2.destroy()
                    except tk.TclError:
                        pass
        finally:
            if old_data is None:
                os.environ.pop("GLIDE_DATA_DIR", None)
            else:
                os.environ["GLIDE_DATA_DIR"] = old_data
            if old_mode is None:
                os.environ.pop("GLIDE_TEST_MODE", None)
            else:
                os.environ["GLIDE_TEST_MODE"] = old_mode
            self.root = tk.Tk()
            self.root.geometry("980x640+30+30")
            self.root.report_callback_exception = lambda *_exc: self.errors.append(repr(_exc[1]))

    def test_18_r09_startseite_weitere_menue_zwei_tupel_und_einstellungen(self):
        _pump(self.root, 2)
        self.root.destroy()
        old_data = os.environ.get("GLIDE_DATA_DIR")
        old_mode = os.environ.get("GLIDE_TEST_MODE")
        try:
            with tempfile.TemporaryDirectory(prefix="glide-g62-r09-") as td:
                os.environ["GLIDE_DATA_DIR"] = td
                os.environ["GLIDE_TEST_MODE"] = "1"
                loader = importlib.machinery.SourceFileLoader("glide_g62_r09_app", str(SRC / "app.pyw"))
                mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
                sys.modules[loader.name] = mod
                loader.exec_module(mod)

                Path(td, "settings.json").write_text(
                    json.dumps({"sidebar_visible": True, "sidebar_narrow": False, "language": "de"}),
                    encoding="utf-8",
                )

                from unittest import mock

                r = tk.Tk()
                r.geometry("1280x860+20+20")
                errs = []
                r.report_callback_exception = lambda *_exc: errs.append(repr(_exc[1]))
                app = mod.ListApp(r)
                app.show_info = lambda *a, **k: None
                app.ask_yes_no = lambda *a, **k: True
                app.show_error = lambda *a, **k: errs.append(repr(a))
                app.show_warning = lambda *a, **k: errs.append(repr(a))
                _pump(r, 6)
                prev_lang = mod.glide_i18n.get_language()
                opened = []

                def _record_modal(label):
                    def _handler(dlg):
                        opened.append((label, bool(getattr(dlg, "settings_view", None) is not None)))
                        if dlg.winfo_exists():
                            dlg.destroy()
                    return _handler

                def _click_widget(widget):
                    widget.event_generate("<ButtonPress-1>", x=8, y=8)
                    widget.event_generate("<ButtonRelease-1>", x=8, y=8)
                    _pump(r, 5)

                def _verify_more_menu(lang_tag, expected_settings_label):
                    mod.glide_i18n.set_language(lang_tag)
                    app.refresh_sidebar_locale()
                    app.settings["home_tile_order"] = list(app.HOME_TILE_KEYS)
                    app.settings["home_tiles_hidden"] = []
                    app.set_home_view()
                    _pump(r, 6)

                    # Vertrag von home_more_actions(): strikt Zweier-Tupel (Beschriftung, Befehl)
                    gruppen = app.home_more_actions()
                    expected_entries = []
                    for g_idx, item in enumerate(gruppen):
                        self.assertIsInstance(item, tuple)
                        self.assertEqual(len(item), 2)
                        gruppe, eintraege = item
                        self.assertIsInstance(gruppe, str)
                        self.assertTrue(gruppe.strip())
                        self.assertIsInstance(eintraege, (tuple, list))
                        if g_idx:
                            expected_entries.append(("separator", ""))
                        expected_entries.append(("command", gruppe.upper()))
                        for eintrag in eintraege:
                            self.assertIsInstance(eintrag, tuple, eintrag)
                            self.assertEqual(len(eintrag), 2, eintrag)
                            beschriftung, befehl = eintrag
                            self.assertIsInstance(beschriftung, str)
                            self.assertTrue(beschriftung.strip())
                            self.assertTrue(callable(befehl))
                            expected_entries.append(("command", "   " + beschriftung))

                    more_buttons = [btn for btn, key in app.home_quick_actions.entries if key == "more"]
                    self.assertEqual(len(more_buttons), 1)

                    popups = []

                    def _capture_popup(menu_self, _x, _y, entry=None):
                        popups.append(menu_self)

                    with mock.patch.object(tk.Menu, "tk_popup", _capture_popup):
                        _click_widget(more_buttons[0])

                    self.assertEqual(errs, [])
                    self.assertEqual(len(popups), 1)
                    menu = popups[0]
                    try:
                        end_idx = menu.index("end")
                        self.assertIsNotNone(end_idx)
                        actual_entries = []
                        settings_idx = None
                        for idx in range(end_idx + 1):
                            kind = menu.type(idx)
                            lbl = "" if kind == "separator" else str(menu.entrycget(idx, "label"))
                            actual_entries.append((kind, lbl))
                            if kind == "command" and lbl == "   " + expected_settings_label:
                                settings_idx = idx
                        self.assertEqual(actual_entries, expected_entries)
                        self.assertIsNotNone(settings_idx)

                        with mock.patch.object(app, "run_modal", _record_modal(f"home_more_{lang_tag}")):
                            menu.invoke(settings_idx)
                            _pump(r, 5)
                    finally:
                        try:
                            if menu.winfo_exists():
                                menu.destroy()
                        except tk.TclError:
                            pass

                try:
                    _verify_more_menu("de", "Einstellungen")
                    _verify_more_menu("en", "Settings")

                    # Menüleisten-Accelerator, globale Kürzel und macOS-App-Menü bleiben unverändert erhalten
                    mod.glide_i18n.set_language("de")
                    app.refresh_sidebar_locale()
                    _pump(r, 4)

                    top_settings = [
                        entry
                        for _title, entries in app.menubar_structure()
                        for entry in entries
                        if isinstance(entry, tuple) and len(entry) >= 3 and entry[0] == "Einstellungen"
                    ]
                    self.assertEqual(len(top_settings), 1)
                    self.assertEqual(top_settings[0][2], app.accel(","))

                    with mock.patch.object(app, "run_modal", _record_modal("ctrl_comma")):
                        r.focus_force()
                        _pump(r, 2)
                        r.event_generate("<Control-comma>")
                        _pump(r, 5)

                    expected_opened = [("home_more_de", True), ("home_more_en", True), ("ctrl_comma", True)]
                    if str(r.tk.call("tk", "windowingsystem")) == "aqua":
                        self.assertTrue(bool(r.tk.call("info", "commands", "::tk::mac::ShowPreferences")))
                        with mock.patch.object(app, "run_modal", _record_modal("mac_app_menu")):
                            r.tk.call("::tk::mac::ShowPreferences")
                            _pump(r, 5)
                        with mock.patch.object(app, "run_modal", _record_modal("cmd_comma")):
                            r.focus_force()
                            _pump(r, 2)
                            r.event_generate("<Command-comma>")
                            _pump(r, 5)
                        expected_opened.extend([("mac_app_menu", True), ("cmd_comma", True)])

                    self.assertEqual(opened, expected_opened)
                    self.assertEqual(errs, [])
                finally:
                    mod.glide_i18n.set_language(prev_lang)
                    app.on_close()
                    try:
                        if r.winfo_exists():
                            r.destroy()
                    except tk.TclError:
                        pass
        finally:
            if old_data is None:
                os.environ.pop("GLIDE_DATA_DIR", None)
            else:
                os.environ["GLIDE_DATA_DIR"] = old_data
            if old_mode is None:
                os.environ.pop("GLIDE_TEST_MODE", None)
            else:
                os.environ["GLIDE_TEST_MODE"] = old_mode
            self.root = tk.Tk()
            self.root.geometry("980x640+30+30")
            self.root.report_callback_exception = lambda *_exc: self.errors.append(repr(_exc[1]))

    def test_19_r10_sidebar_map_fokus_und_scrollvertrag(self):
        # R10.1/R10.2: <Map>-Bindung auf sidebar_canvas stellt sidebar_nav bei gleicher Breite wieder her.
        win, proto, _cfg, state = self._build_proto(workspaces=_make_workspaces(include_panel=True))
        try:
            self.assertTrue(bool(proto.host.sidebar_canvas.bind("<Map>")))
            proto.host.sidebar_canvas.itemconfigure(proto.host._nav_window, width=10)
            proto.host._restore_nav_map()
            _pump(self.root, 3)
            self.assertEqual(
                int(float(proto.host.sidebar_canvas.itemcget(proto.host._nav_window, "width"))),
                proto.host.sidebar_canvas.winfo_width(),
            )
            self.assertTrue(proto.host.sidebar_nav.winfo_ismapped())
            self.assertTrue(state["exp"]["frame"].winfo_ismapped())
        finally:
            proto.close()
            win.destroy()

        # R10.4: Hintergrund-Erinnerungslauf nach sidebar_listbox.see(listen_iid) darf
        # eine gescrollte Nicht-aktiv-Zeile bei kompakter Fensterhöhe nicht aus dem Sichtbereich reißen.
        import zipfile
        _pump(self.root, 2)
        self.root.destroy()
        old_data = os.environ.get("GLIDE_DATA_DIR")
        old_mode = os.environ.get("GLIDE_TEST_MODE")
        try:
            with tempfile.TemporaryDirectory(prefix="glide-g62-r104-") as td:
                with zipfile.ZipFile(REPO / "tests/fixtures/beispiele/glide_beispieldaten.glidebackup") as archiv:
                    Path(td, "liste_speicher.json").write_bytes(archiv.read("data.json"))
                os.environ["GLIDE_DATA_DIR"] = td
                os.environ["GLIDE_TEST_MODE"] = "1"
                loader = importlib.machinery.SourceFileLoader("glide_g62_r104_app", str(SRC / "app.pyw"))
                mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
                sys.modules[loader.name] = mod
                loader.exec_module(mod)

                r = tk.Tk()
                r.geometry("1300x860+0+30")
                errs = []
                r.report_callback_exception = lambda *_exc: errs.append(repr(_exc[1]))
                app = mod.ListApp(r)
                app.show_info = app.show_warning = lambda *a, **k: None
                app.show_error = lambda *a, **k: errs.append(repr(a))
                try:
                    _pump(r, 6)
                    r.geometry("1024x700+0+30")
                    _pump(r, 6)
                    normal = next(e for e in app.lists if e.get("list_kind") in (None, "", "list", "tasks") and len(e.get("items", [])) > 5)
                    zeichnung = next(e for e in app.lists if e.get("list_kind") == "drawing")
                    listen_iid = f"list:{normal['id']}"
                    zeichnungs_iid = f"list:{zeichnung['id']}"

                    app.set_active_list(normal["id"])
                    _pump(r, 6)
                    app.set_active_list(zeichnung["id"])
                    _pump(r, 6)
                    app.sidebar_listbox.see(listen_iid)
                    _pump(r, 4)
                    app.reminder_tick()
                    _pump(r, 6)

                    box = app.sidebar_listbox.bbox(listen_iid)
                    self.assertTrue(bool(box) and len(box) == 4, f"bbox nach reminder_tick leer: {box!r}")
                    app.on_sidebar_quick_motion(SimpleNamespace(x=20, y=box[1] + box[3] // 2))
                    self.assertEqual(app.sidebar_quick_kind, "list")
                    self.assertEqual(app.sidebar_quick_more_button.winfo_manager(), "place")
                    app.hide_sidebar_quick_actions()

                    # Echter Listenwechsel zu normal und zurück zu zeichnung scrollt weiterhin sichtbar hin.
                    app.set_active_list(normal["id"])
                    _pump(r, 6)
                    self.assertTrue(bool(app.sidebar_listbox.bbox(listen_iid)))
                    app.set_active_list(zeichnung["id"])
                    _pump(r, 6)
                    self.assertTrue(bool(app.sidebar_listbox.bbox(zeichnungs_iid)))

                    # Viewport-Begrenzung im sidebar_tree_row_budget():
                    canvas_h = app.workspace_host.sidebar_canvas.winfo_height()
                    self.assertGreater(canvas_h, 1)
                    self.assertLessEqual(app.sidebar_tree_row_budget(), canvas_h // 20)
                    self.assertEqual(errs, [])
                finally:
                    app.on_close()
                    try:
                        if r.winfo_exists():
                            r.destroy()
                    except tk.TclError:
                        pass
        finally:
            if old_data is None:
                os.environ.pop("GLIDE_DATA_DIR", None)
            else:
                os.environ["GLIDE_DATA_DIR"] = old_data
            if old_mode is None:
                os.environ.pop("GLIDE_TEST_MODE", None)
            else:
                os.environ["GLIDE_TEST_MODE"] = old_mode
            self.root = tk.Tk()
            self.root.geometry("980x640+30+30")
            self.root.report_callback_exception = lambda *_exc: self.errors.append(repr(_exc[1]))


if __name__ == "__main__":
    unittest.main()
