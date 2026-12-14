# SPDX-License-Identifier: MPL-2.0
"""Unit-Tests für `component_gallery` (D105, Komponenten-Galerie, Tk-frei)."""
import json
from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
sys.path.insert(0, str(SRC))

import component_gallery as galerie  # noqa: E402


class Galerie(unittest.TestCase):
    def test_register_vollstaendig_und_ohne_probleme(self):
        registry = galerie.build_registry()
        self.assertEqual(galerie.missing_components(registry), [])
        self.assertEqual(galerie.registry_problems(registry), [])
        self.assertEqual(set(galerie.GLIDE_USAGE), set(galerie.expected_components()))
        self.assertEqual(registry.frameworks(), ["Glide Shell", "Glide Bento"])

    def test_fehlender_einsatzort_faellt_auf(self):
        usage = dict(galerie.GLIDE_USAGE)
        usage.pop("bento.metric")
        probleme = galerie.registry_problems(galerie.build_registry(usage))
        self.assertEqual(probleme, ["bento.metric: no productive usage noted (write 'gallery only' explicitly)"])

    def test_versionen_kommen_aus_den_paketen(self):
        import glide_bento
        import glide_shell
        for entry in galerie.build_registry():
            erwartet = glide_shell.SHELL_VERSION if entry.framework == "Glide Shell" else glide_bento.BENTO_VERSION
            self.assertEqual(entry.version, erwartet, entry.id)

    def test_breiten_und_rueckfall(self):
        self.assertEqual(galerie.width_for("narrow"), 360)
        self.assertEqual(galerie.width_for("unbekannt"), galerie.width_for(galerie.DEFAULT_WIDTH))

    def test_einsatztexte_in_beiden_katalogen(self):
        locales = SRC / "resources" / "locales"
        kataloge = {s: json.loads((locales / f"{s}.json").read_text(encoding="utf-8")) for s in ("de", "en")}
        schluessel = {"ui.component_gallery.usage.gallery_only"}
        for eintraege in galerie.GLIDE_USAGE.values():
            for item in eintraege:
                if item != galerie.GALLERY_ONLY:
                    schluessel.add(item[0])
                    self.assertEqual(kataloge["de"][item[0]], item[1])
        for sprache, katalog in kataloge.items():
            self.assertEqual(schluessel - set(katalog), set(), sprache)
        entry = galerie.build_registry().get("bento.metric")
        self.assertEqual(galerie.usage_texts(entry, lambda k, f: f), ["Nur in der Galerie"])


    def test_gallery_metadata_and_batch_queue(self):
        registry = galerie.build_registry()
        entry = registry.get("bento.metric")
        fallback = lambda key, text: text
        lines = galerie.description_lines(entry, fallback)
        self.assertEqual(lines[0], entry.summary)
        self.assertEqual(lines[-1], "In Glide: Nur in der Galerie")
        self.assertEqual(galerie.grouped_queue(registry, [entry]), [("heading", entry.framework), ("entry", entry)])
        self.assertEqual(galerie.grouped_queue(registry, []), [])
        groups = galerie.choice_groups(fallback)
        self.assertEqual([g[0] for g in groups], ["theme", "width"])
        self.assertEqual([v for v, _ in groups[0][2]], ["current", "light", "dark"])
        self.assertEqual([v for v, _ in groups[1][2]], ["narrow", "medium", "wide"])
        self.assertEqual(galerie.viewport_width("narrow", 1042), 1042)
        self.assertEqual(galerie.viewport_width("wide", 600), 990)
        for lang in ("de", "en"):
            catalog = json.loads((SRC / "resources" / "locales" / f"{lang}.json").read_text(encoding="utf-8"))
            translate = lambda key, fallback: catalog[key]
            self.assertTrue(galerie.choice_groups(translate))
            for item in registry:
                self.assertEqual(galerie.description_lines(item, translate)[0], item.summary)

if __name__ == "__main__":
    unittest.main()
