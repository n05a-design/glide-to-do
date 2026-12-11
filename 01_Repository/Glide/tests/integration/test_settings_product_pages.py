# SPDX-License-Identifier: MPL-2.0
"""G2 Produktidentität in den Einstellungen (Bento 0.7.0, D114).

„Über diese App“ und „Weitere Projekte“ als untere Einstellungskategorien:
Auffindbarkeit (fester unterer Block, direkter Einstieg wie über den
Info-Befehl), keine Doppelung der Produktfamilie, Open-Source-Komponenten nur
wie vom Host angegeben, Offline-Darstellung ohne Netzzugriff, Links nur nach
Klick, Standardwerte-Knopf nur bei Kategorien mit Einstellungen, Sprachwechsel
und Rückwärtskompatibilität von `ProductAboutView`. Künstliche App-Angaben.
"""
import os
from pathlib import Path
import socket
import sys
import tkinter as tk
import unittest
from unittest import mock

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_bento import BentoContext  # noqa: E402
from glide_bento.marketing import PortfolioView, ProductAboutView  # noqa: E402
from glide_bento.settings_view import INFO_CATEGORIES, SettingsView, product_pages  # noqa: E402
from glide_shell import settings_registry as sr  # noqa: E402
from glide_shell import software_catalog as sc  # noqa: E402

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


def kein_netz(*_args, **_kwargs):
    raise AssertionError("Netzzugriff beim Aufbau der Einstellungen")


def finde(widget, typ):
    gefunden = [widget] if isinstance(widget, typ) else []
    for kind in widget.winfo_children():
        gefunden.extend(finde(kind, typ))
    return gefunden


class ProduktSeiten(unittest.TestCase):
    def setUp(self):
        self.root = root()
        if not self.root:
            self.skipTest("Tk nicht verfügbar")
        self.win = tk.Toplevel(self.root)
        self.win.geometry("1100x720+10+10")
        self.katalog = sc.load_ecosystem()
        self.info = sc.AppInfo(product_id="steps", name="STEPS", version="0.0.0-test", status="development")
        self.links = []
        reg = sr.SettingsRegistry(sr.shell_settings(), categories=sr.standard_categories())
        self.draft = sr.SettingsDraft(reg, {})
        self.pages = product_pages(self.katalog, "steps", self.info, on_link=self.links.append,
                                   about={"components": [("Python", "3.x", "PSF-2.0"), ("Tcl/Tk", "TCL")]})

    def tearDown(self):
        if getattr(self, "win", None) is not None:
            self.win.destroy()
            self.root.update()

    def view(self, **kwargs):
        with mock.patch.object(socket, "socket", kein_netz), mock.patch.object(socket, "create_connection", kein_netz):
            view = SettingsView(self.win, BentoContext(), self.draft.registry, self.draft, language="de",
                                pages=self.pages, **kwargs)
            view.pack(fill="both", expand=True)
            for _ in range(3):
                self.root.update()
        return view

    def test_untere_kategorien_auffindbar_und_direkt_erreichbar(self):
        self.assertEqual(INFO_CATEGORIES, ("about", "ecosystem"))
        view = self.view(initial="about")  # so öffnet der Info-Befehl des Hosts
        self.assertEqual(view.active, "about")
        for cid in INFO_CATEGORIES:
            self.assertIs(view.nav_items[cid].master, view.nav_footer)
        self.assertEqual([view.nav_items[c].cget("text").strip() for c in INFO_CATEGORIES],
                         ["Über diese App", "Weitere Projekte"])

    def test_ueber_ohne_doppelte_familie_mit_komponenten(self):
        view = self.view(initial="about")
        about = finde(view.content, ProductAboutView)
        self.assertEqual(len(about), 1)
        about = about[0]
        self.assertIsNone(about.family_view, "Familie steht unter „Weitere Projekte“")
        self.assertEqual(about.hero_name_label.cget("text"), "STEPS")
        self.assertEqual([r["component"] for r in about.components_table.rows], ["Python", "Tcl/Tk"])
        self.assertEqual(about.components_table.rows[1]["version"], "", "nichts erfunden")
        self.assertEqual(str(view.defaults_button.cget("state")), "disabled")
        self.assertEqual(self.links, [], "kein Link ohne Klick")

    def test_weitere_projekte_offline_alle_produkte(self):
        view = self.view(initial="ecosystem")
        portfolio = finde(view.content, PortfolioView)
        self.assertEqual(len(portfolio), 1)
        ids = sorted(portfolio[0].cards)
        self.assertEqual(ids, sorted(p.id for p in self.katalog.products()))
        self.assertIsNotNone(portfolio[0].cards["steps"].current_badge, "aktuelle App gekennzeichnet")
        karte = portfolio[0].cards["glide"]
        self.assertIsNotNone(karte.actions)
        karte.actions.buttons[0].invoke()
        self.assertEqual(len(self.links), 1)
        self.assertTrue(self.links[0].startswith("https://"))

    def test_standardknopf_wieder_aktiv_und_sprache(self):
        view = self.view(initial="about")
        view.select("appearance")
        self.root.update()
        self.assertEqual(str(view.defaults_button.cget("state")), "normal")
        view.select("ecosystem")
        view.set_language("en")
        self.root.update()
        self.assertEqual(view.active, "ecosystem")
        self.assertEqual(view.nav_items["ecosystem"].cget("text").strip(), "More projects")

    def test_ohne_katalog_keine_leere_kategorie(self):
        leer = sc.parse({"format": sc.FORMAT, "version": sc.VERSION, "catalog_version": "test", "products": []})
        seiten = product_pages(leer, "steps", self.info)
        self.assertEqual(list(seiten), ["about"])

    def test_product_about_view_bleibt_rueckwaertskompatibel(self):
        alt = ProductAboutView(self.win, BentoContext(), self.katalog, current_id="steps", app_info=self.info)
        self.assertIsNotNone(alt.family_view, "Standard zeigt die Familie wie bisher")
        self.assertIsNone(alt.components_card)
        alt.destroy()


if __name__ == "__main__":
    unittest.main()
