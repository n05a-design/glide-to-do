# SPDX-License-Identifier: MPL-2.0
"""Bento-Einstellungsoberfläche G1 (Bento 0.6.0) im echten Tk-Fenster.

Prüft Kategoriewechsel (nur der Inhaltsbereich wird neu aufgebaut), Erhalt
ungespeicherter Änderungen, Speichern über den Host-Rückruf, Verwerfen,
Standardwerte, Suche mit Sprung zur Einstellung, Tastaturnavigation, feste
untere Kategorien, Lizenzhaken ohne Sperre im Normalfall, Sprach- und
Themewechsel sowie kleine und große Fenster. Künstliche Daten.
"""
import os
from pathlib import Path
import sys
import tkinter as tk
import unittest
from unittest.mock import patch

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_bento import BentoContext  # noqa: E402
from glide_bento.settings_view import SettingsView, default_texts  # noqa: E402
from glide_shell import settings_registry as sr  # noqa: E402

_ROOT = None


def root():
    global _ROOT
    if _ROOT is None:
        try:
            _ROOT = tk.Tk()
        except tk.TclError as exc:
            if os.environ.get("GLIDE_REQUIRE_TK") == "1":
                raise RuntimeError(f"GLIDE_REQUIRE_TK=1, Tk fehlt: {exc}") from exc
            _ROOT = False
    return _ROOT


def registry():
    reg = sr.SettingsRegistry(sr.shell_settings() + [
        sr.Setting("notes.sort", "choice", "title", "notes", "Sort order", choices=("title", "date"), category="app",
                   labels={"de": "Sortierung", "en": "Sort order"}),
        sr.Setting("notes.export_pro", "bool", False, "export", "Extended export", category="app",
                   requires="notes.export_extended"),
    ], categories=sr.standard_categories())
    for card in sr.shell_cards():
        reg.register_card(card)
    return reg


DARK = {"card_bg": "#2C2C2E", "canvas_bg": "#1C1C1E", "card_border": "#3A3A3C", "text_primary": "#F2F2F7",
        "text_secondary": "#D1D1D6", "text_muted": "#A1A1A6", "accent": "#0A84FF", "line": "#48484A",
        "input": "#3A3A3C", "hover": "#3A3A3C", "focus": "#0A84FF", "warning": "#FF9F0A", "danger": "#FF453A",
        "button_bg": "#3A3A3C"}


class SettingsViewTest(unittest.TestCase):
    def setUp(self):
        self.root = root()
        if not self.root:
            self.skipTest("Tk nicht verfügbar")
        self.win = tk.Toplevel(self.root)
        self.win.geometry("980x640+10+10")
        self.saved = {}
        self.closed = []
        self.draft = sr.SettingsDraft(registry(), {})
        self.pages = {"about": lambda parent, _ctx, lang: tk.Label(parent, text=f"about-{lang}"),
                      "ecosystem": lambda parent, _ctx, _lang: tk.Label(parent, text="catalog")}
        self.view = SettingsView(self.win, BentoContext(), self.draft.registry, self.draft, language="de",
                                 pages=self.pages, on_save=self.saved.update, on_close=lambda: self.closed.append(1))
        self.view.pack(fill="both", expand=True)
        self.pump()

    def tearDown(self):
        if getattr(self, "win", None) is not None:
            self.win.destroy()
            self.pump()

    def pump(self):
        for _ in range(3):
            self.root.update()

    def test_kategorien_und_feste_untere_gruppe(self):
        self.assertEqual(list(self.view.nav_items),
                         ["general", "appearance", "accessibility", "app", "about", "ecosystem"])
        self.assertIs(self.view.nav_items["about"].master, self.view.nav_footer)
        self.assertEqual(self.view.nav_items["about"].cget("text").strip(), "Über diese App")
        self.win.geometry("640x420")
        self.pump()
        unten = self.view.nav_items["ecosystem"]
        self.assertLessEqual(unten.winfo_rooty() + unten.winfo_height(),
                             self.view.nav.winfo_rooty() + self.view.nav.winfo_height(), "unterer Eintrag sichtbar")

    def test_schmaler_dialog_verarbeitet_native_tk_abstandswerte(self):
        with patch.object(self.root, "report_callback_exception") as fehler:
            self.win.geometry("560x500")
            self.view.select("appearance")
            self.pump()
            label = self.view.nav_items["appearance"]
            # Tk can return either a distance string or a native Tcl object.
            label.configure(wraplength="2m")
            label.event_generate("<Configure>", width=240)
            fehler.assert_not_called()
            self.assertEqual(label.winfo_pixels(str(label.cget("wraplength"))), 210)

            nav = self.view.nav
            nav.configure(width="2c")
            nav.master.event_generate("<Configure>", width=200)
            self.assertEqual(nav.winfo_pixels(str(nav.cget("width"))), self.view.nav_width)
            self.pump()
        fehler.assert_not_called()

    def test_wechsel_baut_nur_inhalt_und_erhaelt_entwurf(self):
        nav_vorher = dict(self.view.nav_items)
        self.view.select("appearance")
        self.pump()
        self.view.controls["shell.font_scale"].variable.set("1.4")
        self.view.select("accessibility")
        self.pump()
        self.view.select("appearance")
        self.pump()
        self.assertEqual(self.view.controls["shell.font_scale"].variable.get(), "1.4")
        self.assertEqual(self.draft.changes(), {"shell.font_scale": 1.4})
        self.assertTrue(self.view.nav_items["appearance"].cget("text").endswith("•"))
        self.assertTrue(all(nav_vorher[k] is self.view.nav_items[k] for k in nav_vorher), "Navigation blieb stehen")
        self.assertEqual(self.saved, {}, "nichts ohne Speichern")

    def test_speichern_verwerfen_standard(self):
        self.view.select("appearance")
        self.view.controls["shell.font_scale"].variable.set("1.2")
        self.assertTrue(self.view.save()[0])
        self.assertEqual(self.saved["shell.font_scale"], 1.2)
        self.view.controls["shell.accent"].variable.set("rot")
        self.pump()
        self.assertTrue(self.view._errors["shell.accent"].winfo_manager())
        self.assertFalse(self.view.save()[0])
        self.view.discard()
        self.assertFalse(self.draft.is_dirty())
        self.assertEqual(self.view.restore_defaults(), ["shell.font_scale"])
        self.assertEqual(self.saved["shell.font_scale"], 1.2, "Standard wirkt erst nach Speichern")
        self.view.save()
        self.assertEqual(self.saved["shell.font_scale"], 1.0)

    def test_search_input_axis(self):
        for lang, theme in (("de", BentoContext()), ("en", BentoContext(theme=DARK))):
            self.view.set_language(lang)
            self.view.update_theme(theme)
            self.view.select("appearance")
            for geometry in ("980x640", "1400x820", "560x500", "980x640"):
                self.win.geometry(geometry)
                self.pump()
                controls = [w for w in self.view.controls.values() if w.winfo_ismapped()]
                self.assertTrue(controls)
                entry = self.view.search_entry.field_frame
                axis = min(getattr(w, "field_frame", w).winfo_rootx() for w in controls)
                print("SETTINGS_AXIS", lang, geometry, entry.winfo_rootx(), axis, flush=True)
                self.assertLessEqual(abs(entry.winfo_rootx() - axis), 1,
                                     "SETTINGS_SEARCH_AXIS_MISMATCH")
                self.assertGreater(entry.winfo_width(), 1)
                self.assertLessEqual(entry.winfo_rootx() + entry.winfo_width(),
                                     self.view.winfo_rootx() + self.view.winfo_width())

    def test_owner_bento_surfaces_padding_and_host_colors(self):
        from glide_bento.card import BentoCard
        for lang, theme in (("de", dict(BentoContext().theme)), ("en", dict(DARK))):
            theme.update(accent="#8B49B5", ui_accent="#187A69", selection="#185A50",
                         selection_text="#FFFFFF", input_border="#676767")
            self.view.set_language(lang)
            self.view.update_theme(BentoContext(theme=theme))
            self.view.select("appearance")
            for geometry in ("980x640", "1400x820", "560x500", "980x640"):
                self.win.geometry(geometry)
                self.pump()
                view = self.view
                self.assertIsInstance(getattr(view, "header_card", None), BentoCard,
                                      "OWNER_BENTO_HEADER_REQUIRED")
                self.assertIsInstance(view.actions_card, BentoCard)
                self.assertIsInstance(view.category_card, BentoCard)
                self.assertFalse(any(isinstance(w, tk.Label) for w in view.content.winfo_children()))
                self.assertEqual(view._search_placeholder.cget("anchor"), "w")
                self.assertEqual(view._search_placeholder.cget("justify"), "left")
                self.assertLessEqual(abs(view._search_placeholder.winfo_rootx() -
                                         view.title_label.winfo_rootx()), 1)
                self.assertEqual(view.nav_items["appearance"].cget("bg"), theme["selection"])
                self.assertEqual(view.nav_items["appearance"].cget("fg"), theme["selection_text"])
                self.assertEqual(view.search_entry.cget("highlightbackground"), theme["input_border"])
                self.assertEqual(view.search_entry.cget("bg"), theme["input"])
                for card in (view.header_card, view.category_card, view.actions_card):
                    self.assertEqual(card.fill_color, theme["card_bg"])
                    self.assertEqual(card.body.cget("bg"), card.fill_color)
                    self.assertGreater(card.winfo_height(), 1)
                for _spec, card in view.grid._cards:
                    self.assertEqual(card.fill_color, theme["card_bg"])
                    bottom = card.winfo_rooty() + card.winfo_height() - (card.body.winfo_rooty() + card.body.winfo_height())
                    minimum = view.context.tokens.card_padding_y + view.context.tokens.gap_compact
                    print("OWNER_PADDING", lang, geometry, card.spec.key, bottom, minimum, flush=True)
                    self.assertGreaterEqual(bottom, minimum - 1)
                self.assertLessEqual(view.save_button.winfo_rootx() + view.save_button.winfo_width(),
                                     view.winfo_rootx() + view.winfo_width() + 1)
                self.assertGreater(view.canvas.winfo_height(), 1)
            view.search("bewegung" if lang == "de" else "motion")
            self.pump()
            self.assertIsInstance(view.results_card, BentoCard)
            self.assertTrue(view.result_items)
            self.assertTrue(all(w.master is view.results_card.body for w in view.result_items))
            view.search("not-a-real-setting-xyz")
            self.pump()
            self.assertIsInstance(view.results_card, BentoCard)
            self.assertFalse(view.result_items)
            view.search("")
            self.pump()

    def test_owner_scroll_only_with_overflow(self):
        from glide_shell.workspaces import ScrollRouter
        self.win.geometry("980x820")
        view = self.view
        view.search("not-a-real-setting-xyz")
        self.pump()
        router = ScrollRouter.for_widget(view)
        for canvas, child in ((view.nav_canvas, view.nav_main), (view.canvas, view.content)):
            self.assertEqual(canvas.yview(), (0.0, 1.0), "OWNER_SCROLL_REGION_REQUIRED: short content must fit")
            region = tuple(map(float, canvas.tk.splitlist(canvas.cget("scrollregion"))))
            self.assertGreaterEqual(region[3] - region[1], canvas.winfo_height(),
                                    "OWNER_SCROLL_REGION_REQUIRED")
            for direction in (6, -6):
                router.route(child, direction)
                self.pump()
                self.assertEqual(canvas.yview(), (0.0, 1.0), "phantom wheel movement")
            tall = tk.Frame(child, height=1500, width=1)
            tall.pack(fill="x")
            self.pump()
            self.assertLess(canvas.yview()[1], 1.0, "real overflow must scroll")
            router.route(tall, 12)
            self.pump()
            self.assertGreater(canvas.yview()[0], 0.0, "wheel must move tall content")
            tall.destroy()
            self.pump()
            self.assertEqual(canvas.yview(), (0.0, 1.0), "shrink resets the scroll offset")
            self.assertEqual(canvas.canvasy(0), 0.0)
            print("SCROLL_OVERFLOW_ONLY", str(canvas), flush=True)
        view.search("")
        self.pump()

    def test_owner_standard_fields_and_action_insets(self):
        for lang, theme in (("de", BentoContext()), ("en", BentoContext(theme=DARK))):
            self.view.set_language(lang)
            self.view.update_theme(theme)
            self.view.select("appearance")
            for geometry in ("980x640", "1400x820", "560x500"):
                self.win.geometry(geometry)
                self.pump()
                view = self.view
                search = getattr(view.search_entry, "field_frame", None)
                self.assertIsNotNone(search, "OWNER_FIELD_SURFACE_REQUIRED")
                from glide_shell.controls import FIELD_TEXT_INSET, single_line_height
                fields = [view.search_entry] + [w for w in view.controls.values()
                                               if hasattr(w, "field_frame")]
                self.assertGreater(len(fields), 1)
                for field in fields:
                    frame = field.field_frame
                    self.assertEqual(frame.winfo_height(), single_line_height(field, field.cget("font")))
                    self.assertGreaterEqual(field.winfo_rootx() - frame.winfo_rootx(), FIELD_TEXT_INSET)
                    self.assertEqual(frame.winfo_height(), search.winfo_height())
                card = view.actions_card
                top = view.action_buttons.winfo_rooty() - card.winfo_rooty()
                bottom = card.winfo_rooty() + card.winfo_height() - view.action_buttons.winfo_rooty() - view.action_buttons.winfo_height()
                self.assertGreaterEqual(top, theme.tokens.card_padding_y - 1)
                self.assertGreaterEqual(bottom, theme.tokens.card_padding_y - 1)
                print("STANDARD_GEOMETRY", lang, geometry, search.winfo_height(), top, bottom, flush=True)

    def test_actions_stay_visible_in_narrow_windows(self):
        large = BentoContext(font_provider=lambda size, weight="normal": ("TkDefaultFont", round(size * 1.6), weight))
        for scale, context in (("normal", BentoContext()), ("large", large)):
            for language in ("de", "en"):
                for width in (980, 560, 480):
                    with self.subTest(scale=scale, language=language, width=width):
                        window = tk.Toplevel(self.root)
                        window.geometry(f"{width}x640+10+10")
                        view = SettingsView(window, context, self.draft.registry, self.draft, language=language,
                                            pages=self.pages, on_save=self.saved.update, on_close=lambda: None)
                        view.pack(fill="both", expand=True)
                        self.pump()
                        area = view.action_buttons
                        boxes = []
                        for button in (view.save_button, view.discard_button, view.defaults_button, view.close_button):
                            x, y = button.winfo_rootx() - area.winfo_rootx(), button.winfo_rooty() - area.winfo_rooty()
                            self.assertGreaterEqual(x, 0)
                            self.assertEqual(button.winfo_width(), button.winfo_reqwidth())
                            self.assertLessEqual(x + button.winfo_width(), area.winfo_width())
                            self.assertLessEqual(y + button.winfo_height(), area.winfo_height())
                            boxes.append((x, y, x + button.winfo_width(), y + button.winfo_height()))
                        for index, one in enumerate(boxes):
                            for other in boxes[index + 1:]:
                                self.assertTrue(one[2] <= other[0] or other[2] <= one[0]
                                                or one[3] <= other[1] or other[3] <= one[1], (one, other))
                        self.assertEqual(boxes[0][2], area.winfo_width(), "Speichern steht rechts")
                        self.assertEqual(boxes[0][3], max(box[3] for box in boxes), "und in der untersten Zeile")
                        window.destroy()

    def test_long_choices_show_translated_labels(self):
        names = {"de": {"a": "Erste", "b": "Zweite"}, "en": {"a": "First", "b": "Second"}}
        reg = sr.SettingsRegistry([sr.Setting("notes.view", "choice", "a", "notes", "View", category="app",
                                              choices=("a", "b", "c", "d", "e"), choice_labels=names)],
                                  categories=sr.standard_categories())
        draft = sr.SettingsDraft(reg, {})
        window = tk.Toplevel(self.root)
        view = SettingsView(window, BentoContext(), reg, draft, language="de", initial="app", on_save=self.saved.update)
        view.pack(fill="both", expand=True)
        self.pump()

        def find(widget):
            return [widget] if isinstance(widget, tk.Menubutton) else [m for w in widget.winfo_children() for m in find(w)]
        button, = find(view)
        menu = button.nametowidget(button.cget("menu"))
        self.assertEqual([menu.entrycget(i, "label") for i in range(5)], ["Erste", "Zweite", "c", "d", "e"])
        self.assertEqual(button.cget("text"), "Erste")
        menu.invoke(1)
        self.assertEqual((button.cget("text"), draft.value("notes.view")), ("Zweite", "b"))
        window.destroy()

    def test_suche_springt_zur_einstellung(self):
        self.win.focus_force()
        treffer = self.view.search("bewegung")
        self.assertEqual([t.key for t in treffer], ["shell.reduced_motion"])
        self.view._open_hit(treffer[0])
        self.pump()
        self.assertEqual(self.view.active, "accessibility")
        fokus = self.root.focus_get()
        self.assertIsNotNone(fokus)
        self.assertTrue(str(fokus).startswith(str(self.view.controls["shell.reduced_motion"])))
        self.assertEqual(self.view.search("gibtesnicht"), [])

    def test_tastatur(self):
        self.view.nav_items["general"].focus_force()
        self.pump()
        self.view.nav_items["general"].event_generate("<Down>")
        self.pump()
        self.assertEqual(self.view.active, "appearance")
        self.view.nav_items["appearance"].event_generate("<End>")
        self.pump()
        self.assertEqual(self.view.active, "ecosystem")
        self.view.nav_items["ecosystem"].event_generate("<Down>")
        self.pump()
        self.assertEqual(self.view.active, "general", "Umlauf")

    def test_seiten_und_lizenzhaken(self):
        self.view.select("about")
        self.pump()
        self.assertIn("about-de", [w.cget("text") for w in self.view.content.winfo_children()
                                   if isinstance(w, tk.Label)])
        self.view.select("app")
        self.pump()
        self.assertEqual(str(self.view.controls["notes.export_pro"].cget("state")), "normal",
                         "ohne Lizenzprüfung keine Sperre")
        gesperrt = SettingsView(self.win, BentoContext(), self.draft.registry, self.draft, initial="app",
                                is_entitled=lambda _feature: False)
        self.pump()
        self.assertEqual(str(gesperrt.controls["notes.export_pro"].cget("state")), "disabled")
        self.assertEqual(str(gesperrt.controls["notes.sort"].winfo_children()[0].cget("state")), "normal",
                         "freie Einstellungen bleiben bedienbar")
        gesperrt.destroy()

    def test_sprache_theme_groesse(self):
        self.view.select("app")
        self.view.set_language("en")
        self.pump()
        self.assertEqual(self.view.active, "app")
        self.assertEqual(self.view.save_button.cget("text"), default_texts("en")["save"])
        self.view.update_theme(BentoContext(theme=DARK))
        self.pump()
        self.assertEqual(self.view.cget("bg"), DARK["canvas_bg"])
        self.view.select("appearance")
        self.win.geometry("1400x820")
        self.pump()
        # CC48b: Ein-Karten-Kategorie füllt die volle Breite ohne leere zweite Spalte.
        self.assertEqual(self.view.grid.current_columns, 1)
        self.view.select("app")
        self.pump()
        self.assertEqual(self.view.grid.current_columns, 2)
        self.win.geometry("560x420")
        self.pump()
        self.assertEqual(self.view.grid.current_columns, 1)
        for knopf in (self.view.save_button, self.view.close_button):
            self.assertLessEqual(knopf.winfo_rootx() + knopf.winfo_width(),
                                 self.view.winfo_rootx() + self.view.winfo_width() + 1, "Knopf nicht abgeschnitten")

    def test_abbau_ohne_beobachter(self):
        self.view.destroy()
        self.draft.set("shell.reduced_motion", True)  # kein Rückruf in zerstörte Widgets
        self.assertEqual(self.draft._listeners, [])

    def test_aussenfluchten_und_scrollbar_gutter(self):
        self.view.select("general")
        self.pump()
        hx1 = self.view.header_card.winfo_rootx()
        hx2 = hx1 + self.view.header_card.winfo_width()
        self.assertEqual(self.view.nav.winfo_rootx(), hx1)
        self.assertEqual(self.view.category_card.winfo_rootx() + self.view.category_card.winfo_width(), hx2)
        self.assertEqual(self.view.actions_card.winfo_rootx() + self.view.actions_card.winfo_width(), hx2)
        self.assertEqual(self.view.scrollbar.winfo_manager(), "")


if __name__ == "__main__":
    unittest.main()
