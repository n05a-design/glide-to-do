# SPDX-License-Identifier: MPL-2.0
"""Unit-Tests T406: G6.2 Seitenleisten-Persistenzbrücke, Labels und WA-50-Budget (Tk-frei)."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "glide"
TOOLS = ROOT / "tests" / "tools"
for path in (SRC, TOOLS):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import analyse_statisch as analyse
import i18n
from sidebar_host import SidebarStateBridge, sidebar_labels


class SidebarStateBridgeTests(unittest.TestCase):
    def test_fehlende_und_ungueltige_einstellungen_ergibt_expanded(self):
        self.assertEqual(SidebarStateBridge.state_from_settings({}), "expanded")
        self.assertEqual(SidebarStateBridge.state_from_settings(None), "expanded")
        self.assertEqual(
            SidebarStateBridge.state_from_settings({"sidebar_visible": "nein", "sidebar_narrow": 1}),
            "expanded",
        )

    def test_alle_vier_boolean_kombinationen_und_roundtrip_ohne_neues_feld(self):
        erwartet = {
            (True, False): "expanded",
            (True, True): "compact",
            (False, False): "hidden",
            (False, True): "hidden",
        }
        for (vis, nar), state in erwartet.items():
            cfg = {"sidebar_visible": vis, "sidebar_narrow": nar}
            self.assertEqual(SidebarStateBridge.state_from_settings(cfg), state)

        for state in ("expanded", "compact", "hidden"):
            mapped = SidebarStateBridge.settings_for_state(state)
            self.assertEqual(set(mapped), {"sidebar_visible", "sidebar_narrow"})
            self.assertEqual(SidebarStateBridge.state_from_settings(mapped), state)

        # R04: Beim Ausblenden aus `compact` bleibt `sidebar_narrow=True` erhalten
        hidden_from_compact = SidebarStateBridge.settings_for_state(
            "hidden", current_settings={"sidebar_visible": True, "sidebar_narrow": True}
        )
        self.assertEqual(hidden_from_compact, {"sidebar_visible": False, "sidebar_narrow": True})
        self.assertEqual(SidebarStateBridge.preferred_visible_state(hidden_from_compact), "compact")

        with self.assertRaises(ValueError):
            SidebarStateBridge.settings_for_state("floating")

    def test_r04_sichtbarkeitsaktion_bewahrt_narrow_praeferenz_trotz_dreifach_umschalter(self):
        cfg = {"sidebar_visible": True, "sidebar_narrow": True}
        self.assertEqual(SidebarStateBridge.toggle_visibility_target(cfg), "hidden")
        self.assertTrue(SidebarStateBridge.apply_user_state(cfg, "hidden", lambda: True))
        self.assertEqual(cfg, {"sidebar_visible": False, "sidebar_narrow": True})
        self.assertEqual(SidebarStateBridge.toggle_visibility_target(cfg), "compact")
        self.assertTrue(SidebarStateBridge.apply_user_state(cfg, "compact", lambda: True))
        self.assertEqual(cfg, {"sidebar_visible": True, "sidebar_narrow": True})
        self.assertEqual(SidebarStateBridge.toggle_narrow_target(cfg), "expanded")
        self.assertEqual(
            SidebarStateBridge.toggle_narrow_target({"sidebar_visible": False, "sidebar_narrow": False}),
            "compact",
        )

    def test_responsiver_und_kompakter_zustand_veraendert_nutzerpraeferenz_nicht(self):
        user_state = "expanded"
        self.assertEqual(
            SidebarStateBridge.effective_state(user_state, width=700, compact_below=800, hide_below=500),
            "compact",
        )
        self.assertEqual(
            SidebarStateBridge.effective_state(user_state, width=480, compact_below=800, hide_below=500),
            "hidden",
        )
        self.assertEqual(
            SidebarStateBridge.effective_state(user_state, width=1280, compact_window=True),
            "hidden",
        )
        self.assertEqual(
            SidebarStateBridge.effective_state(user_state, width=1280, workspace_sidebar=False),
            "hidden",
        )

    def test_apply_user_state_speichert_und_rollt_bei_fehler_atomar_zurueck(self):
        cfg = {"theme": "dark", "sidebar_visible": True, "sidebar_narrow": False}
        ok = SidebarStateBridge.apply_user_state(cfg, "compact", lambda: True)
        self.assertTrue(ok)
        self.assertEqual(cfg, {"theme": "dark", "sidebar_visible": True, "sidebar_narrow": True})

        fail = SidebarStateBridge.apply_user_state(cfg, "hidden", lambda: False)
        self.assertFalse(fail)
        self.assertEqual(cfg, {"theme": "dark", "sidebar_visible": True, "sidebar_narrow": True})

        fresh_cfg = {"language": "de"}
        def _boom():
            raise OSError("disk full")

        with self.assertRaises(OSError):
            SidebarStateBridge.apply_user_state(fresh_cfg, "hidden", _boom)
        self.assertEqual(fresh_cfg, {"language": "de"})

    def test_lokalisierte_beschriftungen_de_und_en(self):
        prev_lang = i18n.get_language()
        try:
            default_labels = sidebar_labels(None)
            self.assertEqual(set(default_labels), {"collapse", "hide", "show", "settings"})

            i18n.set_language("de")
            de_labels = sidebar_labels(i18n.t)
            self.assertEqual(de_labels["collapse"], "Leiste verschmälern")
            self.assertEqual(de_labels["hide"], "Leiste ausblenden")
            self.assertEqual(de_labels["show"], "Leiste einblenden")
            self.assertEqual(de_labels["settings"], "Einstellungen")

            i18n.set_language("en")
            en_labels = sidebar_labels(i18n.t)
            self.assertEqual(en_labels["collapse"], "Narrow sidebar")
            self.assertEqual(en_labels["hide"], "Hide sidebar")
            self.assertEqual(en_labels["show"], "Show sidebar")
            self.assertEqual(en_labels["settings"], "Settings")
        finally:
            i18n.set_language(prev_lang)

    def test_sidebar_host_erfuellt_wa50_budget(self):
        _text, tree = analyse.load(SRC / "sidebar_host.py")
        violations = analyse.check_module_budget(tree, max_length=50, max_nesting=15, allow_tk=True)
        self.assertEqual(violations, [])


if __name__ == "__main__":
    unittest.main()
