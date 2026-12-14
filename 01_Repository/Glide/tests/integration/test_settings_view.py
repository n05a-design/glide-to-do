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
        self.assertGreaterEqual(self.view.grid.current_columns, 2)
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


if __name__ == "__main__":
    unittest.main()
