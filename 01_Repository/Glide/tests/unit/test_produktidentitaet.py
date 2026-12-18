# SPDX-License-Identifier: MPL-2.0
"""T408: Produktidentität (G6.4) – die laufende Version kommt aus dem Host, nicht aus dem Katalog."""

import dataclasses
import json
from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
sys.path.insert(0, str(SRC))

import product_identity  # noqa: E402
from glide_shell import software_catalog  # noqa: E402


class ProduktIdentitaet(unittest.TestCase):
    def setUp(self):
        self.katalog = software_catalog.load_ecosystem()

    def test_laufende_version_ersetzt_nur_das_eigene_produkt(self):
        laufend = product_identity.running_catalog(self.katalog, "glide", "9.8.7")
        self.assertEqual(laufend.get("glide").version, "9.8.7")
        for product in self.katalog.products():
            if product.id != "glide":
                self.assertEqual(laufend.get(product.id), product, "fremde Katalogstände bleiben belegt")
        gleich = dataclasses.replace(laufend.get("glide"), version=self.katalog.get("glide").version)
        self.assertEqual(gleich, self.katalog.get("glide"), "nur die Version unterscheidet sich")
        self.assertEqual([p.id for p in laufend.products()], [p.id for p in self.katalog.products()])

    def test_katalog_und_katalogdatei_bleiben_unberuehrt(self):
        vorher = software_catalog.ECOSYSTEM_CATALOG.read_bytes()
        katalogstand = self.katalog.get("glide").version
        product_identity.running_catalog(self.katalog, "glide", "9.8.7")
        self.assertEqual(self.katalog.get("glide").version, katalogstand)
        self.assertEqual(software_catalog.ECOSYSTEM_CATALOG.read_bytes(), vorher)
        data = json.loads(vorher)
        self.assertEqual(self.katalog.catalog_version, data["catalog_version"])

    def test_logo_basis_probleme_und_quelle_bleiben(self):
        laufend = product_identity.running_catalog(self.katalog, "glide", "9.8.7")
        self.assertEqual(laufend.base_dir, self.katalog.base_dir)
        self.assertEqual(laufend.problems, self.katalog.problems)
        self.assertEqual(laufend.source, self.katalog.source)
        self.assertEqual(laufend.catalog_version, self.katalog.catalog_version)
        self.assertEqual(laufend.logo_path("steps"), self.katalog.logo_path("steps"))

    def test_ohne_katalog_produkt_oder_version_unveraendert(self):
        self.assertIsNone(product_identity.running_catalog(None, "glide", "1.0"))
        self.assertIs(product_identity.running_catalog(self.katalog, "unbekannt", "1.0"), self.katalog)
        self.assertIs(product_identity.running_catalog(self.katalog, "glide", ""), self.katalog)
        self.assertIs(product_identity.running_catalog(self.katalog, "glide", self.katalog.get("glide").version),
                      self.katalog)

    def test_about_info_nennt_nur_vorhandene_angaben(self):
        info = product_identity.about_info("glide", "Glide", "1.3.1", data_format=27, data_folder="/synthetisch/daten",
                                           labels={"data_format": "Format", "data_folder": "Ordner"})
        self.assertEqual((info.product_id, info.name, info.version), ("glide", "Glide", "1.3.1"))
        self.assertEqual(info.extra, {"Format": "27", "Ordner": "/synthetisch/daten"})
        leer = product_identity.about_info("glide", "Glide", "1.3.1")
        self.assertEqual(leer.extra, {})

    def test_hostoptionen_nutzen_den_uebersetzer_und_nennen_links(self):
        def t(key, default):
            return "<" + key + ">"
        about = product_identity.about_options(t, "MPL-2.0")
        self.assertEqual(about["license_text"], "MPL-2.0")
        self.assertEqual(about["tagline"], "<brand.description>")
        self.assertTrue(all(url.startswith("https://") for _name, url in about["extra_links"]))
        texts = product_identity.ecosystem_options(t)["texts"]
        self.assertEqual(set(texts["status"]), {"concept", "development", "prerelease", "released", "maintenance", "discontinued"})
        self.assertEqual(texts["this_app"], "<ui.more_programs.this_app>")

    def test_modul_ist_tk_und_netzfrei(self):
        quelle = (SRC / "product_identity.py").read_text(encoding="utf-8")
        for verboten in ("tkinter", "socket", "urllib", "webbrowser", "http"):
            self.assertNotIn(f"import {verboten}", quelle)


if __name__ == "__main__":
    unittest.main()
