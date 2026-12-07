# SPDX-License-Identifier: MPL-2.0
"""Comprehensive tests for `glide_bento.marketing.ProductAboutView` and `ECOSYSTEM_CATALOG.json`."""
from __future__ import annotations

import shutil
import sys
import tempfile
import tkinter as tk
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_shell import color_roles, software_catalog, symbols  # noqa: E402
import glide_bento as b  # noqa: E402
from glide_bento import marketing as m  # noqa: E402


class TestEcosystemCatalogTruthfulness(unittest.TestCase):
    """Validates schema, unique IDs, logos, URLs and truthful feature claims."""

    def test_catalog_loads_cleanly_with_unique_ids_and_safe_assets(self):
        cat = software_catalog.load_ecosystem()
        self.assertEqual(cat.problems, [])
        ids = [p.id for p in cat.products()]
        self.assertEqual(ids, ["glide", "steps", "chess-and-chains"])
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(cat.catalog_version, "2026.12.07")
        for prod in cat.products():
            self.assertTrue(software_catalog.text(prod.summary, "de"))
            self.assertTrue(software_catalog.text(prod.summary, "en"))
            self.assertTrue(software_catalog.text(prod.description, "de"))
            self.assertTrue(software_catalog.text(prod.description, "en"))
            self.assertTrue(prod.known("license"))
            for url in prod.links.values():
                self.assertTrue(software_catalog.validate_url(url), (prod.id, url))
            svg_p = cat.logo_path(prod, prefer_png=False)
            png_p = cat.logo_path(prod, prefer_png=True)
            self.assertIsNotNone(svg_p)
            self.assertIsNotNone(png_p)
            self.assertTrue(symbols.inspect_svg(svg_p.read_bytes())[0], prod.id)
            self.assertTrue(symbols.inspect_png(png_p.read_bytes())[0], prod.id)

    def test_steps_catalog_entry_does_not_claim_unimplemented_features(self):
        cat = software_catalog.load_ecosystem()
        steps = cat.get("steps")
        self.assertIsNotNone(steps)
        blob = " ".join([
            software_catalog.text(steps.summary, "de"),
            software_catalog.text(steps.summary, "en"),
            software_catalog.text(steps.description, "de"),
            software_catalog.text(steps.description, "en"),
            *(software_catalog.text(f, "de") for f in steps.features),
            *(software_catalog.text(f, "en") for f in steps.features),
        ]).casefold()
        for forbidden in ("drum", "schlagzeug", "tulip", "audio", "synthesizer"):
            self.assertNotIn(forbidden, blob, f"STEPS catalog must not claim {forbidden!r}")


class TestProductAboutView(unittest.TestCase):
    """Native Tk verification of ProductAboutView across hosts, languages, themes and edge cases."""

    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        self.root.geometry("960x760+40+40")
        self.root.withdraw()
        self.errors = []
        self.root.report_callback_exception = lambda *exc: self.errors.append(repr(exc[1]))
        self.catalog = software_catalog.load_ecosystem()
        self.themes = {
            "light": color_roles.with_accent(color_roles.neutral_theme("light"), "#2F6FDB"),
            "dark": color_roles.with_accent(color_roles.neutral_theme("dark"), "#2F6FDB"),
        }

    def tearDown(self):
        self.root.destroy()
        self.assertEqual(self.errors, [])

    def _pump(self, steps=3):
        for _ in range(steps):
            self.root.update_idletasks()
            self.root.update()

    def _ctx(self, mode="light"):
        return b.BentoContext.for_host(theme_provider=lambda r=self.themes[mode]: r)

    def test_host_selection_excludes_current_from_family_for_all_three_products(self):
        expected_siblings = {
            "glide": ["steps", "chess-and-chains"],
            "steps": ["glide", "chess-and-chains"],
            "chess-and-chains": ["glide", "steps"],
        }
        for current_id, siblings in expected_siblings.items():
            for lang in ("de", "en"):
                opened = []
                info = software_catalog.AppInfo(
                    product_id=current_id,
                    name=self.catalog.get(current_id).name,
                    version="9.9.9-test",
                    status="development",
                )
                view = m.ProductAboutView(
                    self.root,
                    self._ctx("light"),
                    self.catalog,
                    current_id=current_id,
                    app_info=info,
                    language=lang,
                    on_link=opened.append,
                )
                view.pack(fill="both", expand=True)
                self._pump()
                self.assertTrue(view.has_hero_logo)
                self.assertIsNotNone(view.hero_logo_image)
                self.assertGreaterEqual(min(view.hero_logo_image.width(), view.hero_logo_image.height()), 64)
                self.assertIn("9.9.9-test", view.hero_version_label.cget("text"))
                self.assertEqual(list(view.family_view.cards.keys()), siblings)
                self.assertNotIn(current_id, view.family_view.cards)
                self.assertEqual(opened, [], "Links must never open automatically")
                if lang == "de":
                    self.assertIn("Weitere Programme", view.family_heading.cget("text"))
                    self.assertEqual(view.technical_card.spec.title, "Technische Informationen")
                else:
                    self.assertIn("More programs", view.family_heading.cget("text"))
                    self.assertEqual(view.technical_card.spec.title, "Technical information")
                view.destroy()
                self._pump(2)

    def test_theme_switch_updates_all_surfaces_and_cards(self):
        view = m.ProductAboutView(
            self.root,
            self._ctx("light"),
            self.catalog,
            current_id="glide",
            app_info=software_catalog.AppInfo("glide", "Glide", "1.3.0", status="prerelease"),
            language="de",
            credits=("♥ KI-verstärkter Code", "♥ Menschliches Design"),
            on_link=lambda _u: None,
        )
        view.pack(fill="both", expand=True)
        self._pump()
        light_bg = self._ctx("light").resolve_color("canvas_bg")
        self.assertEqual(view.cget("bg"), light_bg)

        dark_ctx = self._ctx("dark")
        view.update_theme(dark_ctx)
        self._pump()
        self.assertEqual(view.cget("bg"), dark_ctx.resolve_color("canvas_bg"))
        self.assertEqual(view.hero_name_label.cget("bg"), dark_ctx.resolve_color("card_bg"))
        self.assertEqual(view.hero_name_label.cget("fg"), dark_ctx.resolve_color("text_primary"))
        for card in view.family_view.cards.values():
            self.assertEqual(card._name_label.cget("bg"), dark_ctx.resolve_color("card_bg"))
            self.assertEqual(card._name_label.cget("fg"), dark_ctx.resolve_color("text_primary"))
        view.destroy()
        self._pump(2)

    def test_safe_links_and_click_only_invocation(self):
        opened = []
        view = m.ProductAboutView(
            self.root,
            self._ctx("dark"),
            self.catalog,
            current_id="glide",
            extra_links=(
                ("Website", "https://shaye.de"),
                ("BadJS", "javascript:alert(1)"),
                ("BadFile", "file:///etc/passwd"),
                ("BadHTTP", "http://example.com"),
            ),
            on_link=opened.append,
        )
        view.pack(fill="both", expand=True)
        self._pump()
        self.assertIn("https://shaye.de", view.hero_link_targets)
        self.assertTrue(all(u.startswith("https://") for u in view.hero_link_targets))
        self.assertEqual(opened, [])
        view.hero_actions.buttons[0].invoke()
        self.assertEqual(opened, [view.hero_link_targets[0]])
        view.destroy()
        self._pump(2)

    def test_missing_metadata_and_broken_logo_fallback(self):
        with tempfile.TemporaryDirectory(prefix="glide-about-fallback-") as tmp:
            tmp_p = Path(tmp)
            shutil.copy2(software_catalog.ECOSYSTEM_CATALOG, tmp_p / "ECOSYSTEM_CATALOG.json")
            cat = software_catalog.load(tmp_p / "ECOSYSTEM_CATALOG.json")
            # Unknown product id + missing brand_assets folder -> clean monogram fallback, no crash
            view = m.ProductAboutView(
                self.root,
                self._ctx("light"),
                cat,
                current_id="unknown-host-app",
                app_info=software_catalog.AppInfo("unknown-host-app", "Custom App", "0.1.0"),
                language="en",
            )
            view.pack(fill="both", expand=True)
            self._pump()
            self.assertFalse(view.has_hero_logo)
            self.assertEqual(view.hero_name_label.cget("text"), "Custom App")
            self.assertEqual(len(view.family_view.cards), 3)
            view.destroy()
            self._pump(2)

    def test_repeated_open_close_cleans_up_caches_and_responsive_widths(self):
        for width in (560, 1040):
            self.root.geometry(f"{width}x720+40+40")
            view = m.ProductAboutView(
                self.root,
                self._ctx("light"),
                self.catalog,
                current_id="glide",
                app_info=software_catalog.AppInfo("glide", "Glide", "1.3.0"),
                language="de",
                on_link=lambda _u: None,
            )
            view.pack(fill="both", expand=True)
            self._pump()
            hero_cache = view.hero_logo_provider.cache
            card_cache = view.logo_provider.cache
            self.assertGreaterEqual(len(hero_cache), 1)
            self.assertGreaterEqual(len(card_cache), 2)
            view.destroy()
            self._pump(2)
            self.assertEqual(len(hero_cache), 0)
            self.assertEqual(len(card_cache), 0)


if __name__ == "__main__":
    unittest.main()
