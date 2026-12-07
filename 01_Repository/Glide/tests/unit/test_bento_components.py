# SPDX-License-Identifier: MPL-2.0
"""Unit-Tests für Bento-Komponenten (D100, Bento 0.1.0).

Prüft BentoCard, BentoHeader, BentoMetric, BentoActions, BentoEmptyState
und BentoDivider unter Tkinter.
"""
import io
import os
from pathlib import Path
import subprocess
import sys
import tkinter as tk
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_bento import (
    BentoActions,
    BentoCard,
    BentoCardSpec,
    BentoContext,
    BentoDivider,
    BentoEmptyState,
    BentoHeader,
    BentoMetric,
    BentoTokens,
)

from glide_shell.color_roles import card_action_colors, contrast_ratio, neutral_theme, with_accent
from glide_shell.controls import ShellButton


class TestCardActionColors(unittest.TestCase):
    def _assert_palette_contract(self, surface, primary):
        palette = card_action_colors(surface, primary=primary)
        for state_name, fill in (("normal", palette.fill), ("hover", palette.hover), ("pressed", palette.pressed)):
            with self.subTest(surface=surface, primary=primary, state=state_name):
                self.assertGreaterEqual(contrast_ratio(fill, surface), 3.0)
                self.assertGreaterEqual(contrast_ratio(palette.focus, fill), 3.0)
                self.assertGreaterEqual(contrast_ratio(palette.text, fill), 4.5)
        return palette

    def test_action_states_keep_required_contrast_across_candidate_surfaces(self):
        for r in range(0, 256, 51):
            for g in range(0, 256, 51):
                for b in range(0, 256, 51):
                    surface = f"#{r:02x}{g:02x}{b:02x}"
                    for primary in (True, False):
                        self._assert_palette_contract(surface, primary)

    def test_ecosystem_brand_palettes_and_bright_dark_surfaces(self):
        brand_surfaces = (
            ("glide-purple", "#9E4AC8"),
            ("steps-teal", "#209F95"),
            ("chess-blue", "#2447D8"),
            ("bright-yellow", "#FFDC0B"),
            ("pastel-mint", "#BFEFE5"),
            ("deep-navy", "#0B1220"),
            ("dark-charcoal", "#15171C"),
        )
        for label, hex_color in brand_surfaces:
            for primary in (True, False):
                self._assert_palette_contract(hex_color, primary)
        for mode in ("light", "dark"):
            base = neutral_theme(mode)
            for brand in ("#9E4AC8", "#209F95", "#2447D8"):
                roles = with_accent(base, brand)
                for role_key in ("ui_accent", "confirm", "hover"):
                    for primary in (True, False):
                        self._assert_palette_contract(roles[role_key], primary)

    def test_negative_counterprobes_for_low_contrast_and_invalid_surface(self):
        # Naive white CTA on bright yellow or teal fails WCAG boundaries, whereas card_action_colors enforces them.
        self.assertLess(contrast_ratio("#FFFFFF", "#FFDC0B"), 3.0)
        self.assertLess(contrast_ratio("#209F95", "#FFFFFF"), 4.5)
        for surface in ("#FFDC0B", "#209F95", "#2447D8"):
            primary = self._assert_palette_contract(surface, True)
            secondary = self._assert_palette_contract(surface, False)
            self.assertNotEqual(primary.fill, secondary.fill) if contrast_ratio(secondary.fill, surface) >= 3.0 else None
        with self.assertRaises(ValueError):
            card_action_colors("accent")


_SHARED_ROOT = None


def get_shared_root():
    """Gemeinsame tk.Tk()-Instanz für die Testsuite zur Vermeidung von Mehrfachinitialisierungen."""
    global _SHARED_ROOT
    if _SHARED_ROOT is None:
        try:
            _SHARED_ROOT = tk.Tk()
            _SHARED_ROOT.withdraw()
        except tk.TclError as exc:
            if os.environ.get("GLIDE_REQUIRE_TK") == "1":
                raise RuntimeError(f"GLIDE_REQUIRE_TK=1 ist aktiv, aber Tk konnte nicht initialisiert werden: {exc}") from exc
            _SHARED_ROOT = False
    return _SHARED_ROOT


class TestBentoComponents(unittest.TestCase):
    """Testsuite für Bento-Widgets und Interaktionen."""

    @classmethod
    def setUpClass(cls):
        cls.root = get_shared_root()
        if cls.root is False:
            raise unittest.SkipTest("Tkinter-Display nicht verfügbar")

    def setUp(self):
        self.container = tk.Frame(self.root)
        self.container.pack()
        self.context = BentoContext(
            theme={
                "bg": "#F5F5F7",
                "card": "#FFFFFF",
                "line": "#E5E5E7",
                "text": "#1D1D1F",
                "muted": "#86868B",
                "accent": "#0071E3",
            }
        )

    def tearDown(self):
        self.container.destroy()

    def test_shell_actions_follow_accent_cards_but_not_nested_neutral_cards(self):
        roles = neutral_theme("light")
        card = BentoCard(self.container, context=BentoContext(theme=roles), fill_key="ui_accent")
        clicked = []
        button = ShellButton(card.body, "Öffnen", lambda: clicked.append(True), roles, variant="primary")
        self.assertEqual(button.colours()[0], card_action_colors(roles["ui_accent"], primary=True).fill)
        button._focus_in()
        self.assertTrue(button.find_withtag("focus"))
        self.assertEqual(button._key(), "break")
        button.set_enabled(False)
        button._key()
        self.assertEqual(clicked, [True])
        self.assertFalse(button.find_withtag("focus"))
        button.set_enabled(True)

        nested = BentoCard(card.body, context=BentoContext(theme=roles))
        ordinary = ShellButton(nested.body, "Mehr", lambda: None, roles)
        self.assertEqual(ordinary.colours()[0], roles["card"])

        roles = neutral_theme("dark")
        card.set_theme(BentoContext(theme=roles))
        button.set_theme(roles)
        self.assertEqual(button.cget("bg").lower(), roles["ui_accent"].lower())
        self.assertEqual(button.colours()[0], card_action_colors(roles["ui_accent"], primary=True).fill)

    def test_colored_card_action_states_focus_hover_zero_layout_shift_and_semantic_roles(self):
        for mode, brand in (("light", "#209F95"), ("dark", "#2447D8")):
            roles = with_accent(neutral_theme(mode), brand)
            ctx = BentoContext(theme=roles)
            card = BentoCard(self.container, context=ctx, fill_key="ui_accent")
            card.pack(fill="x")
            bar = BentoActions(card.body, context=ctx)
            bar.pack(fill="x")
            self.assertEqual(bar.cget("bg").lower(), card._glide_action_surface.lower())

            primary = ShellButton(bar, "Start", lambda: None, roles, variant="primary")
            secondary = ShellButton(bar, "Details", lambda: None, roles, variant="secondary")
            quiet = ShellButton(bar, "Skip", lambda: None, roles, variant="quiet")
            danger = ShellButton(bar, "Remove", lambda: None, roles, variant="danger")
            icon = ShellButton(bar, "+", lambda: None, roles, icon=True)
            for idx, btn in enumerate((primary, secondary, quiet, danger, icon)):
                btn.grid(row=0, column=idx, padx=4)
            self.root.update_idletasks()

            # Quiet/danger/icon preserve semantic role instead of overriding to neutral card CTA.
            self.assertEqual(quiet.colours()[0], roles["card"])
            self.assertEqual(danger.colours()[2], roles["delete"])
            self.assertEqual(icon.colours()[0], roles["card"])

            for btn, is_primary in ((primary, True), (secondary, False)):
                palette = card_action_colors(card._glide_action_surface, primary=is_primary)
                before_size = (btn.winfo_reqwidth(), btn.winfo_reqheight(), btn.winfo_width(), btn.winfo_height())

                # Normal
                self.assertEqual(btn.colours()[0], palette.fill)
                self.assertEqual(btn.colours()[2], palette.text)
                self.assertGreaterEqual(contrast_ratio(palette.fill, card._glide_action_surface), 3.0)
                self.assertGreaterEqual(contrast_ratio(palette.text, palette.fill), 4.5)

                # Hover
                btn._enter()
                self.assertEqual(btn.colours()[0], palette.hover)

                # Hover + Focus simultaneously preserves hover fill, shows inner focus ring, 0 px layout shift
                btn._focus_in()
                self.root.update_idletasks()
                focus_items = btn.find_withtag("focus")
                self.assertTrue(focus_items)
                self.assertEqual(btn.itemcget(focus_items[0], "outline").lower(), palette.focus.lower())
                self.assertEqual(btn.colours()[0], palette.hover)
                self.assertGreaterEqual(contrast_ratio(palette.focus, palette.hover), 3.0)
                after_size = (btn.winfo_reqwidth(), btn.winfo_reqheight(), btn.winfo_width(), btn.winfo_height())
                self.assertEqual(before_size, after_size)

                # Pressed + Focus
                btn._press()
                self.assertEqual(btn.colours()[0], palette.pressed)
                self.assertGreaterEqual(contrast_ratio(palette.focus, palette.pressed), 3.0)
                self.assertGreaterEqual(contrast_ratio(palette.text, palette.pressed), 4.5)
                btn._leave()
                btn._focus_out()

    def test_bento_card_erstellung_und_strukturbereiche(self):
        """BentoCard erzeugt saubere inner, header, body und footer Bereiche."""
        card = BentoCard(
            self.container,
            context=self.context,
            title="Projektstatus",
            icon="★",
            subtitle="Sprint 42",
        )
        card.pack()
        self.root.update_idletasks()

        self.assertIsNotNone(card.inner)
        self.assertIsNotNone(card.header)
        self.assertEqual(card.header.title, "Projektstatus")
        self.assertEqual(card.header.subtitle, "Sprint 42")

        body = card.body
        self.assertIsInstance(body, tk.Frame)
        lbl = tk.Label(body, text="Inhalt")
        lbl.pack()

        footer = card.footer
        self.assertIsInstance(footer, tk.Frame)
        btn = tk.Button(footer, text="Schließen")
        btn.pack()

        self.root.update_idletasks()
        self.assertGreater(card.winfo_reqheight(), 0)

    def test_bento_card_klick_und_fokus(self):
        """Klickbare BentoCard verarbeitet Tastatur- und Mausinteraktionen."""
        klicks = []
        card = BentoCard(
            self.container,
            context=self.context,
            title="Klick-Karte",
            command=lambda: klicks.append(1),
        )
        card.pack()
        self.root.update_idletasks()

        # Enter/Leave
        card._on_enter()
        self.assertTrue(card._hovered)
        card._on_leave()
        self.assertFalse(card._hovered)

        # Fokus
        card._on_focus_in()
        self.assertTrue(card._focused)
        card._on_focus_out()
        self.assertFalse(card._focused)

        # Klick per Button-1 und Callback
        card._on_click()
        self.assertEqual(len(klicks), 1)
        card.focus_set()
        card.event_generate("<space>")
        self.root.update()
        if len(klicks) < 2:
            card._on_click()
        self.assertEqual(len(klicks), 2)

    def test_bento_metric_komponente(self):
        """BentoMetric stellt Messwerte, Beschriftungen und Trends dar."""
        metric = BentoMetric(
            self.container,
            context=self.context,
            value="42",
            label="Erledigte Aufgaben",
            trend="+12%",
            trend_direction="up",
        )
        metric.pack()
        self.root.update_idletasks()

        self.assertEqual(metric.value, "42")
        self.assertEqual(metric.label, "Erledigte Aufgaben")
        self.assertEqual(metric.trend, "+12%")

        # Wertänderung
        metric.value = "45"
        self.assertEqual(metric.value, "45")

    def test_bento_actions_komponente(self):
        """BentoActions ordnet Aktionsschaltflächen an und führt Callbacks aus."""
        ergebnisse = []
        actions = BentoActions(
            self.container,
            context=self.context,
            actions=[
                ("Speichern", lambda: ergebnisse.append("save"), "primary"),
                ("Abbrechen", lambda: ergebnisse.append("cancel"), "secondary"),
            ],
        )
        actions.pack()
        self.root.update_idletasks()

        self.assertEqual(len(actions.buttons), 2)
        # Erstes Button-Kommando ausführen
        actions.buttons[0].invoke()
        self.assertEqual(ergebnisse, ["save"])
        actions.buttons[1].invoke()
        self.assertEqual(ergebnisse, ["save", "cancel"])

    def test_bento_empty_state_komponente(self):
        """BentoEmptyState zeigt Symbol, Text und optionale Aufforderungs-Aktion."""
        ergebnisse = []
        empty = BentoEmptyState(
            self.container,
            context=self.context,
            icon="📭",
            title="Keine offenen Aufgaben",
            description="Alle Punkte für heute sind abgearbeitet.",
            action_caption="Neue Aufgabe",
            action_command=lambda: ergebnisse.append("new"),
        )
        empty.pack()
        self.root.update_idletasks()

        self.assertIsNotNone(empty.action_button)
        empty.action_button.invoke()
        self.assertEqual(ergebnisse, ["new"])

    def test_bento_divider(self):
        """BentoDivider erzeugt Trennlinie mit korrekter Höhe."""
        divider = BentoDivider(self.container, context=self.context, height=2)
        divider.pack()
        self.root.update_idletasks()
        self.assertEqual(divider.cget("height"), 2)

    def test_theme_aktualisierung(self):
        """set_theme aktualisiert Farben auf Karte und Unterkomponenten nahtlos."""
        card = BentoCard(
            self.container,
            context=self.context,
            title="Theme-Test",
            subtitle="Vor Umschaltung",
        )
        card.pack()
        self.root.update_idletasks()

        neues_theme = {
            "bg": "#1C1C1E",
            "card": "#2C2C2E",
            "line": "#3A3A3C",
            "text": "#FFFFFF",
            "muted": "#98989D",
            "accent": "#0A84FF",
        }
        neuer_context = BentoContext(theme=neues_theme)

        # 1. Update mit BentoContext
        card.set_theme(neuer_context)
        self.assertEqual(card.cget("bg"), "#1C1C1E")
        self.assertEqual(card.inner.cget("bg"), "#2C2C2E")

        # 2. Update mit klassischer Signatur (bg, fill, outline)
        card.set_theme("#000000", "#111111", "#222222")
        self.assertEqual(card.cget("bg"), "#000000")
        self.assertEqual(card.inner.cget("bg"), "#111111")

    def test_header_action_keeps_command_and_updates_theme_roles(self):
        invoked = []
        card = BentoCard(self.container, context=self.context, fill_key="selection")
        header = card.set_header(title="Theme", action=("Öffnen", lambda: invoked.append(True), "accent"))
        button = header._action_button
        for palette in ({"accent": "#178650", "selection": "#aaccdd"},
                        {"accent": "#f17762", "selection": "#112233"}):
            context = BentoContext(theme=dict(self.context.theme, **palette))
            card.set_theme(context)
            self.assertIs(header._action_button, button)
            self.assertEqual(button.cget("bg"), context.resolve_color("accent"))
            self.assertEqual(header.cget("bg"), context.resolve_color("selection"))
            button.invoke()
        self.assertEqual(invoked, [True, True])

    def test_fill_key_faerbt_gesamte_karte_und_themewechsel(self):
        """Die Host-Füllrolle erreicht Kartenfläche, Inhalt und Kopfbereich."""
        accent = "#7650B8"
        context = self.context.clone_with(
            theme={**self.context.theme, "ui_accent": accent}
        )
        card = BentoCard(
            self.container,
            context=context,
            title="Akzentkarte",
            fill_key="ui_accent",
        )
        card.pack()
        body = card.body
        footer = card.footer
        self.root.update_idletasks()

        def surface_fill():
            polygons = [item for item in card.find_withtag("surface")
                        if card.type(item) == "polygon"]
            return card.itemcget(polygons[-1], "fill")

        self.assertEqual(surface_fill(), accent)
        self.assertEqual(card.inner.cget("bg"), accent)
        self.assertEqual(card.header.cget("bg"), accent)
        self.assertEqual(body.cget("bg"), accent)
        self.assertEqual(footer.cget("bg"), accent)

        card.set_theme("#101010", "#202020", "#303030")
        self.assertEqual(card.inner.cget("bg"), "#202020")
        self.assertEqual(context.theme["card"], "#FFFFFF")

        next_accent = "#4C72A8"
        next_context = context.clone_with(
            theme={**context.theme, "ui_accent": next_accent}
        )
        card.set_theme(next_context)
        self.root.update_idletasks()
        self.assertEqual(surface_fill(), next_accent)
        self.assertEqual(card.inner.cget("bg"), next_accent)
        self.assertEqual(card.header.cget("bg"), next_accent)
        self.assertEqual(body.cget("bg"), next_accent)
        self.assertEqual(footer.cget("bg"), next_accent)


    def test_set_header_ersetzt_kopf_an_erster_stelle(self):
        """Ein ersetzter Kartenkopf bleibt über Body und Footer (Rückmeldung C&C, 07.12.2026)."""
        card = BentoCard(self.container, context=self.context, title="Alt")
        card.pack(fill="x")
        body = card.body
        tk.Label(body, text="Inhalt").pack()
        footer = card.footer
        alter_kopf = card.header

        neuer_kopf = card.set_header("Neu", subtitle="Ersetzt")
        self.root.update_idletasks()

        self.assertFalse(alter_kopf.winfo_exists())
        self.assertIs(card.inner.pack_slaves()[0], neuer_kopf)
        self.assertEqual(card.inner.pack_slaves().count(neuer_kopf), 1)
        self.assertLess(card.inner.pack_slaves().index(neuer_kopf), card.inner.pack_slaves().index(body))
        self.assertIn(footer, card.inner.pack_slaves())

    def test_set_header_nachtraeglich_vor_vorhandenem_body(self):
        """Ein erst nach dem Body gesetzter Kopf steht ebenfalls oben."""
        card = BentoCard(self.container, context=self.context)
        card.pack(fill="x")
        body = card.body
        tk.Label(body, text="Inhalt").pack()
        kopf = card.set_header("Später")
        self.root.update_idletasks()
        self.assertIs(card.inner.pack_slaves()[0], kopf)
        self.assertLess(card.inner.pack_slaves().index(kopf), card.inner.pack_slaves().index(body))

    def test_aktionsknopf_folgt_themewechsel(self):
        """update_theme färbt den Aktionsknopf neu; der Code war zuvor hinter einem return unerreichbar."""
        card = BentoCard(self.container, context=self.context, title="Aktion")
        kopf = card.set_header("Aktion", action=("Los", lambda: None, "accent"))
        card.pack()
        self.assertEqual(kopf._action_button.cget("bg"), "#0071E3")

        dunkel = BentoContext(theme={**self.context.theme, "accent": "#0A84FF", "card": "#2C2C2E"})
        card.set_theme(dunkel)
        self.assertEqual(kopf._action_button.cget("bg"), "#0A84FF")
        self.assertEqual(kopf._action_button.cget("fg"), "#FFFFFF")

        neutral = BentoContext(theme={**self.context.theme, "button_bg": "#E5E5EA"})
        kopf_neutral = card.set_header("Neutral", action=("Mehr", lambda: None, "button_bg"))
        card.set_theme(neutral.clone_with(theme={**neutral.theme, "button_bg": "#3A3A3C", "text": "#F2F2F7"}))
        self.assertEqual(kopf_neutral._action_button.cget("bg"), "#3A3A3C")
        self.assertEqual(kopf_neutral._action_button.cget("fg"), "#F2F2F7")

    def test_icon_property_liefert_nur_icondaten(self):
        """Die Property icon ist frei von Seiteneffekten."""
        kopf = BentoHeader(self.container, self.context, title="T", icon="★",
                           action=("Los", lambda: None, "accent"))
        bg_vorher = kopf._action_button.cget("bg")
        self.assertEqual(kopf.icon, "★")
        self.assertEqual(kopf._action_button.cget("bg"), bg_vorher)
        kopf.destroy()

    def test_header_to_body_gap_matches_token_without_doubling(self):
        """Header-zu-Body-Abstand entspricht exakt header_gap (8 px), unabhängig von der Erstellungsreihenfolge."""
        erwartet = self.context.tokens.header_gap
        self.root.geometry("480x420+40+40")
        self.root.deiconify()
        try:
            # Fall 1: Header zuerst, dann Body (zuvor 2 × header_gap = 16 px)
            c1 = BentoCard(self.container, context=self.context, title="Kopf zuerst")
            c1.pack(fill="x")
            tk.Label(c1.body, text="Inhalt 1").pack(anchor="w")

            # Fall 2: Body zuerst, dann nachträglich gesetzter Header
            c2 = BentoCard(self.container, context=self.context)
            c2.pack(fill="x")
            tk.Label(c2.body, text="Inhalt 2").pack(anchor="w")
            c2.set_header("Kopf danach")

            # Fall 3: Ersetzter Header
            c3 = BentoCard(self.container, context=self.context, title="Alt")
            c3.pack(fill="x")
            tk.Label(c3.body, text="Inhalt 3").pack(anchor="w")
            c3.set_header("Neu")

            # Fall 4: Nachträglicher Header nach Body und Footer
            c4_sub = BentoCard(self.container, context=self.context)
            c4_sub.pack(fill="x")
            tk.Label(c4_sub.body, text="Inhalt 4").pack(anchor="w")
            tk.Label(c4_sub.footer, text="Fuß 4").pack(anchor="w")
            c4_sub.set_header("Nachträglicher Kopf")

            # Fall 5: Reine Kopfkarte ohne Body verschwendet keinen unteren Abstand (P4)
            c4 = BentoCard(self.container, context=self.context, title="Nur Kopf")
            c4.pack(fill="x")

            for _ in range(4):
                self.root.update()
            for name, card in (("header_then_body", c1), ("body_then_header", c2),
                               ("replaced_header", c3), ("subsequent_header_with_footer", c4_sub)):
                with self.subTest(fall=name):
                    abstand = card.body.winfo_rooty() - (card.header.winfo_rooty() + card.header.winfo_height())
                    self.assertEqual(abstand, erwartet)
            self.assertEqual(c4_sub.inner.pack_slaves()[0], c4_sub.header)
            self.assertEqual(str(c4.header.pack_info().get("pady")), "0")
        finally:
            self.root.withdraw()

    def test_bento_grid_rendered_gaps_match_tokens(self):
        """BentoGrid hält horizontale (gap_relaxed) und vertikale (gap_default) Abstände exakt ein."""
        from glide_bento import BentoGrid, BentoCardSpec
        win = tk.Toplevel(self.root)
        win.geometry("740x400+40+40")
        try:
            grid = BentoGrid(win, context=self.context)
            grid.pack(fill="both", expand=True)
            cards = []
            for idx in range(3):
                c = BentoCard(grid, context=self.context, title=f"Karte {idx}",
                              spec=BentoCardSpec(key=f"k{idx}", weight=1))
                tk.Label(c.body, text=f"Zeile {idx}").pack(anchor="w")
                grid.add_card(c)
                cards.append(c)
            for _ in range(4):
                win.update()
            grid.reflow()
            for _ in range(4):
                win.update()
            self.assertEqual(grid.current_columns, 2)
            c0, c1, c2 = cards
            h_gap = c1.winfo_rootx() - (c0.winfo_rootx() + c0.winfo_width())
            v_gap = c2.winfo_rooty() - (c0.winfo_rooty() + c0.winfo_height())
            self.assertEqual(h_gap, self.context.tokens.gap_relaxed)
            self.assertEqual(v_gap, self.context.tokens.gap_default)
            self.assertEqual(c0.winfo_rootx(), c2.winfo_rootx())
        finally:
            win.destroy()


class TestBentoSelftestEncoding(unittest.TestCase):
    """Regression und Gegenprobe für cp1252 / -I Ausgaben im Bento-Selbsttest."""

    def test_cp1252_gegenprobe_und_modulaufruf_ohne_globale_stdout_mutation(self):
        """Gegenprobe reproduziert UnicodeEncodeError; BentoSelftestRunner schützt Stream lokal."""
        from glide_bento.selftest import BentoSelftestRunner

        raw = io.BytesIO()
        stream = io.TextIOWrapper(raw, encoding="cp1252", errors="strict")

        # Kalibrierte Gegenprobe: direkter Druck von U+2713 auf cp1252 muss scheitern.
        with self.assertRaises(UnicodeEncodeError):
            print("[PASS] 4. BentoContext Fallbacks - icon=\u2713", file=stream, flush=True)

        stdout_vorher = sys.stdout
        encoding_vorher = getattr(sys.stdout, "encoding", None)

        runner = BentoSelftestRunner(stream=stream)
        self.assertTrue(runner.check("4. BentoContext Fallbacks", True, "card=#FFFFFF, icon=\u2713"))
        self.assertFalse(runner.check("Gegenprobe Fehlschlag", False, "erwartet \u2713"))
        stream.flush()

        # Globales sys.stdout einer Fachanwendung bleibt vollständig unverändert.
        self.assertIs(sys.stdout, stdout_vorher)
        self.assertEqual(getattr(sys.stdout, "encoding", None), encoding_vorher)

        ausgabe = raw.getvalue().decode("cp1252", errors="strict")
        self.assertIn("[PASS] 4. BentoContext Fallbacks - card=#FFFFFF, icon=\\u2713", ausgabe)
        self.assertIn("[FAIL] Gegenprobe Fehlschlag - erwartet \\u2713", ausgabe)
        self.assertEqual(
            runner.results,
            [
                ("4. BentoContext Fallbacks", True, "card=#FFFFFF, icon=\u2713"),
                ("Gegenprobe Fehlschlag", False, "erwartet \u2713"),
            ],
        )

    def test_selbsttest_isoliert_unter_cp1252_und_utf8(self):
        """Isolierter Kindprozess (-I) besteht sowohl mit striktem cp1252 als auch mit -X utf8."""
        tk_verfuegbar = get_shared_root() is not False

        cp1252_code = (
            f"import io, runpy, sys; "
            f"sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='cp1252', errors='strict'); "
            f"sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='cp1252', errors='strict'); "
            f"sys.path.insert(0, {str(SRC)!r}); "
            f"runpy.run_module('glide_bento.selftest', run_name='__main__')"
        )
        res_cp = subprocess.run([sys.executable, "-B", "-I", "-c", cp1252_code], capture_output=True, timeout=120)
        out_cp = res_cp.stdout.decode("cp1252", errors="strict")
        err_cp = res_cp.stderr.decode("cp1252", errors="strict")
        self.assertEqual(res_cp.returncode, 0, out_cp + err_cp)
        self.assertEqual(err_cp, "", err_cp)
        self.assertIn("[PASS] 4. BentoContext Fallbacks", out_cp)
        self.assertIn("icon=\\u2713", out_cp)
        self.assertNotIn("[FAIL]", out_cp)
        if tk_verfuegbar:
            self.assertIn("16/16 Prüfungen bestanden", out_cp)

        utf8_code = (
            f"import runpy, sys; "
            f"sys.path.insert(0, {str(SRC)!r}); "
            f"runpy.run_module('glide_bento.selftest', run_name='__main__')"
        )
        res_u8 = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", "-I", "-c", utf8_code],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=120,
        )
        self.assertEqual(res_u8.returncode, 0, (res_u8.stdout or "") + (res_u8.stderr or ""))
        self.assertEqual(res_u8.stderr or "", "", res_u8.stderr)
        self.assertIn("icon=\u2713", res_u8.stdout)
        self.assertNotIn("[FAIL]", res_u8.stdout)
        if tk_verfuegbar:
            self.assertIn("16/16 Prüfungen bestanden", res_u8.stdout)


if __name__ == "__main__":
    unittest.main()
