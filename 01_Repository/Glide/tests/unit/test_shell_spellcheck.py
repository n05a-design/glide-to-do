# SPDX-License-Identifier: MPL-2.0
"""Shell 0.8.0: Rechtschreibvertrag `glide_shell.spellcheck` (EDITOR-02, ohne eigene Engine)."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src" / "glide"))
from glide_shell import spellcheck as sp  # noqa: E402

WOERTER = {"de": ["Das", "Haus", "ist", "schön", "und", "Garten", "siehe"], "en": ["the", "house", "is", "nice"]}


class Woerter(unittest.TestCase):
    def test_ausgeschlossene_bereiche(self):
        text = r"Haus https://x.example/Hauss www.hauss.de a@b.de C:\Pfad\Hauss /usr/hauss foo_bar API camelCase `Hauss` v2 Garten"
        gefunden = [w for _, _, w in sp.words(text)]
        self.assertEqual(gefunden, ["Haus", "Garten"])

    def test_positionen_stimmen(self):
        text = "Ein schöner Tag"
        for a, b, wort in sp.words(text):
            self.assertEqual(text[a:b], wort)


class Pruefen(unittest.TestCase):
    def setUp(self):
        self.gespeichert = []
        self.checker = sp.LayeredChecker(sp.WordListChecker(WOERTER), personal=["Glide"], on_add=self.gespeichert.append)

    def test_unbekannte_woerter_je_sprache(self):
        text = "Das Hauss ist schön und Glide"
        self.assertEqual([w for _, _, w in sp.misspelled(self.checker, text, "de")], ["Hauss"])
        self.assertEqual([w for _, _, w in sp.misspelled(self.checker, "the hous is nice", "en")], ["hous"])

    def test_vorschlaege_behalten_schreibweise(self):
        self.assertEqual(self.checker.suggest("Hauss", "de"), ["Haus"])

    def test_ignorieren_und_hinzufuegen(self):
        self.checker.ignore("Hauss")
        self.assertEqual(sp.misspelled(self.checker, "Hauss", "de"), [])
        self.checker.add("Bento")
        self.assertTrue(self.checker.check("bento", "de"))
        self.assertEqual(self.gespeichert[-1], ["bento", "glide"])

    def test_nur_geaenderte_bereiche(self):
        text = "Hauss und Gartn"
        self.assertEqual([w for _, _, w in sp.misspelled(self.checker, text, "de", ranges=[(10, 15)])], ["Gartn"])

    def test_basisklasse_und_probe(self):
        with self.assertRaises(NotImplementedError):
            sp.SpellChecker().check("x", "de")
        self.assertEqual(set(sp.probe_backends()), set(sp.OPTIONAL_BACKENDS))

    def test_missing_backend_language_and_invalid_ranges(self):
        self.assertEqual(sp.analyze(None, "Haus", "de").status, "unavailable")
        self.assertEqual(sp.analyze(self.checker, "Haus", "fr").status, "unsupported_language")
        for ranges in ([(-1, 2)], [(2, 1)], [(True, 3)], [(0, 99)], ["bad"], [(0, 2, 3)]):
            self.assertEqual(sp.analyze(self.checker, "Haus", "de", ranges).status, "invalid_range")

    def test_backend_exception_is_separate_from_unknown_words(self):
        class Broken(sp.SpellChecker):
            def languages(self):
                return ("de",)
            def check(self, word, language):
                raise RuntimeError("backend failed")
        result = sp.analyze(Broken(), "Haus", "de")
        self.assertEqual(result.status, "backend_error")
        self.assertIn("backend failed", result.message)

    def test_controller_is_deterministic_and_discards_stale_results(self):
        controller = sp.SpellCheckController(self.checker, "de", active=True)
        result = controller.check("Das Hauss", revision=controller.revision)
        self.assertEqual(result.status, "ok")
        self.assertEqual([entry[2] for entry in result.findings], ["Hauss"])
        revision = controller.revision
        controller.set_document("page-a")
        stale = controller.check("Das Hauss", revision=revision)
        self.assertEqual(stale.status, "stale")
        controller.deactivate()
        self.assertEqual(controller.check("Hauss").status, "disabled")


if __name__ == "__main__":
    unittest.main()
