# SPDX-License-Identifier: MPL-2.0
"""Gemeinsame Einstellungsarchitektur G1 (Shell 0.16.0): Tk-freier Vertrag.

Prüft Kategorien, Karten, Sichtbarkeit, Validierung, Standardwerte,
Persistenz über den Host-Rückruf, Erhalt ungespeicherter Änderungen beim
Kategorienwechsel, Suche, Navigation und produktspezifische Erweiterungen.
Künstliche Daten, kein Dateisystem außer dem mitgelieferten Textkatalog.
"""
from pathlib import Path
import sys
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_shell import settings_registry as sr  # noqa: E402


def registry(extra=()):
    reg = sr.SettingsRegistry(sr.shell_settings() + list(extra), categories=sr.standard_categories())
    for card in sr.shell_cards():
        reg.register_card(card)
    return reg


PRODUKT = [
    sr.Setting("chess.board_coords", "bool", True, "board", "Coordinates", category="app",
               labels={"de": "Koordinaten", "en": "Coordinates"}),
    sr.Setting("chess.engine_depth", "int", 12, "engine", "Engine depth", minimum=1, maximum=40, category="app",
               order=5, visible_when=lambda v: v.get("chess.engine_enabled", True)),
    sr.Setting("chess.engine_enabled", "bool", True, "engine", "Engine", category="app", order=1),
    sr.Setting("chess.export_pgn_pro", "bool", False, "export", "Extended PGN export", category="app",
               requires="chess.export_extended"),
]


class Vertrag(unittest.TestCase):
    def test_standardmodell_vollstaendig_und_zweisprachig(self):
        ids = [c.id for c in sr.STANDARD_CATEGORIES]
        self.assertEqual(ids, ["general", "appearance", "interaction", "accessibility", "app", "data", "privacy",
                               "license", "about", "ecosystem"])
        for category in sr.STANDARD_CATEGORIES:
            with self.subTest(category=category.id):
                self.assertTrue(category.labels["de"] and category.labels["en"])
                self.assertTrue(category.descriptions["de"] and category.descriptions["en"])
                self.assertTrue(category.symbol.startswith("settings."))
        unten = [c.id for c in sr.STANDARD_CATEGORIES if c.section == "footer"]
        self.assertEqual(unten, ["license", "about", "ecosystem"])

    def test_ungueltige_definitionen(self):
        with self.assertRaises(ValueError):
            sr.SettingsCategory("Bad Id", "x")
        with self.assertRaises(ValueError):
            sr.SettingsCategory("ok", "x", section="side")
        with self.assertRaises(ValueError):
            sr.Setting("a.b", "bool", False, "g", "L", requires="nofeature")
        reg = registry()
        with self.assertRaises(ValueError):
            reg.register_category(sr.standard_categories("general")[0])
        with self.assertRaises(ValueError):
            sr.standard_categories("unknown")

    def test_alte_aufrufer_bleiben_gueltig(self):
        reg = sr.SettingsRegistry(sr.shell_settings())
        werte, probleme = reg.normalize({"shell.font_scale": 9, "host.own": 1})
        self.assertEqual((werte["shell.font_scale"], werte["host.own"], len(probleme)), (1.0, 1, 1))
        self.assertEqual(set(reg.groups()), {"appearance", "general"})

    def test_kategorien_nur_mit_inhalt_oder_seite(self):
        reg = registry(PRODUKT)
        self.assertEqual([c.id for c in reg.categories()], ["general", "appearance", "accessibility", "app"])
        mit_seiten = [c.id for c in reg.categories(pages=("about", "ecosystem"))]
        self.assertEqual(mit_seiten[-2:], ["about", "ecosystem"])
        self.assertEqual(len(reg.categories(include_empty=True)), 10)
        self.assertEqual(reg.unplaced(), [])

    def test_produktkategorie_modular_registrieren(self):
        reg = registry()
        reg.register_category(sr.SettingsCategory("board", "Board", symbol="settings.board", order=55,
                                                  labels={"de": "Schachbrett", "en": "Board"}, product="chess"))
        reg.register(sr.Setting("chess.theme", "choice", "wood", "look", "Board theme", choices=("wood", "marble"),
                                category="board"))
        ids = [c.id for c in reg.categories()]
        self.assertLess(ids.index("app") if "app" in ids else 0, ids.index("board") + 1)
        self.assertEqual(reg.label(reg.category("board"), "de"), "Schachbrett")
        self.assertEqual([s.key for _c, ss in reg.cards("board") for s in ss], ["chess.theme"])

    def test_karten_reihenfolge_und_sichtbarkeit(self):
        reg = registry(PRODUKT)
        karten = reg.cards("app")
        self.assertEqual([c.id for c, _s in karten], ["board", "engine", "export"])
        engine = dict((c.id, [s.key for s in s_]) for c, s_ in karten)["engine"]
        self.assertEqual(engine, ["chess.engine_enabled", "chess.engine_depth"])
        aus = dict((c.id, [s.key for s in s_]) for c, s_ in reg.cards("app", {"chess.engine_enabled": False}))
        self.assertEqual(aus["engine"], ["chess.engine_enabled"])
        self.assertEqual(reg.label(reg.cards("appearance")[0][0], "de"), "Design und Farbe")

    def test_fehlerhafte_sichtbarkeitsbedingung_versteckt_nicht(self):
        kaputt = sr.Setting("x.y", "bool", False, "g", "Y", category="app", visible_when=lambda v: 1 / 0)
        self.assertTrue(kaputt.is_visible({}))

    def test_lokalisierung_mit_rueckfall(self):
        reg = registry()
        allgemein = reg.category("general")
        self.assertEqual(reg.label(allgemein, "de"), "Allgemein")
        self.assertEqual(reg.label(allgemein, "en-GB"), "General")
        self.assertEqual(reg.label(allgemein, "fr"), "General")
        self.assertEqual(sr.localized("Fallback", None, "de"), "Fallback")

    def test_suche_deutsch_englisch(self):
        reg = registry(PRODUKT)
        self.assertEqual([h.key for h in reg.search("bewegung", "de")], ["shell.reduced_motion"])
        self.assertEqual([h.key for h in reg.search("motion reduce", "en")], ["shell.reduced_motion"])
        self.assertEqual(reg.search("   "), [])
        treffer = reg.search("koordinaten", "de")
        self.assertEqual((treffer[0].category, treffer[0].card), ("app", "board"))


class Entwurf(unittest.TestCase):
    def test_kategoriewechsel_verliert_nichts(self):
        reg = registry(PRODUKT)
        entwurf = sr.SettingsDraft(reg, {})
        nav = sr.SettingsNavigation([c.id for c in reg.categories()])
        nav.select("appearance")
        self.assertIsNone(entwurf.set("shell.font_scale", 1.4))
        nav.select("app")
        self.assertIsNone(entwurf.set("chess.engine_depth", 20))
        nav.select("appearance")
        self.assertEqual(entwurf.value("shell.font_scale"), 1.4)
        self.assertTrue(entwurf.is_dirty("appearance") and entwurf.is_dirty("app"))
        self.assertFalse(entwurf.is_dirty("general"))

    def test_validierung_und_wirtsregel(self):
        entwurf = sr.SettingsDraft(registry(PRODUKT), {})
        self.assertIn("outside", entwurf.set("chess.engine_depth", 99))
        self.assertEqual(entwurf.value("chess.engine_depth"), 12)
        self.assertIn("#RRGGBB", entwurf.set("shell.accent", "red"))
        self.assertFalse(entwurf.commit(lambda _w: self.fail("darf nicht speichern"))[0])
        entwurf.revert("shell.accent")
        entwurf.revert("chess.engine_depth")
        self.assertFalse(entwurf.is_dirty())

    def test_speichern_ueber_host_und_neustart(self):
        reg = registry(PRODUKT)
        speicher = {}
        entwurf = sr.SettingsDraft(reg, speicher)
        entwurf.set("shell.theme_mode", "dark")
        entwurf.set("chess.board_coords", False)
        ok, probleme = entwurf.commit(lambda werte: speicher.update(werte))
        self.assertTrue(ok, probleme)
        self.assertFalse(entwurf.is_dirty())
        neu = sr.SettingsDraft(registry(PRODUKT), dict(speicher))  # simulierter Neustart
        self.assertEqual((neu.value("shell.theme_mode"), neu.value("chess.board_coords")), ("dark", False))
        self.assertEqual(neu.load_problems, [])

    def test_fehlgeschlagenes_speichern_behaelt_entwurf(self):
        entwurf = sr.SettingsDraft(registry(), {})
        entwurf.set("shell.font_scale", 1.2)

        def kaputt(_werte):
            raise OSError("disk full")
        self.assertEqual(entwurf.commit(kaputt), (False, ["disk full"]))
        self.assertEqual(entwurf.changes(), {"shell.font_scale": 1.2})

    def test_standardwerte_je_kategorie(self):
        entwurf = sr.SettingsDraft(registry(PRODUKT), {"shell.font_scale": 1.5, "shell.ui_scale": 2.0})
        geaendert = entwurf.restore_defaults("appearance")
        self.assertEqual(geaendert, ["shell.font_scale"])
        self.assertEqual(entwurf.value("shell.ui_scale"), 2.0)
        self.assertEqual(entwurf.saved("shell.font_scale"), 1.5, "erst Speichern übernimmt")

    def test_ungueltige_gespeicherte_werte_fallen_auf_standard(self):
        entwurf = sr.SettingsDraft(registry(), {"shell.theme_mode": "neon", "shell.accent": "#zzzzzz"})
        self.assertEqual(entwurf.value("shell.theme_mode"), "system")
        self.assertEqual(entwurf.value("shell.accent"), "")
        self.assertEqual(len(entwurf.load_problems), 2)

    def test_beobachter(self):
        entwurf = sr.SettingsDraft(registry(), {})
        gesehen = []
        stop = entwurf.subscribe(gesehen.append)
        entwurf.set("shell.reduced_motion", True)
        stop()
        entwurf.set("shell.reduced_motion", False)
        self.assertEqual(gesehen, ["shell.reduced_motion"])

    def test_zurueck_auf_gespeicherten_wert_ist_nicht_geaendert(self):
        entwurf = sr.SettingsDraft(registry(), {})
        entwurf.set("shell.font_scale", 1.3)
        entwurf.set("shell.font_scale", 1.0)
        self.assertFalse(entwurf.is_dirty())


class Navigation(unittest.TestCase):
    def test_wechsel_und_rueckfall(self):
        nav = sr.SettingsNavigation(["general", "appearance", "about"], "appearance")
        self.assertEqual(nav.active, "appearance")
        self.assertEqual(nav.step(1), "about")
        self.assertEqual(nav.step(1), "general")
        self.assertEqual(nav.select("missing"), "general")
        self.assertEqual(nav.select(None), "general")
        nav.select("about")
        self.assertEqual(nav.update(["general", "appearance"]), "general")
        with self.assertRaises(ValueError):
            sr.SettingsNavigation([])


if __name__ == "__main__":
    unittest.main()
