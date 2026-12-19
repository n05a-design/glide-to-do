# SPDX-License-Identifier: MPL-2.0
import unittest
from symbol_policy import draw_search_icon, resolve, TEXT_FALLBACKS, split_heading, triangle_pixels, search_icon_geometry

class SymbolPolicyTests(unittest.TestCase):
    def test_complete_table_and_semantic_known_corrections(self):
        icons={key: "■" for key in TEXT_FALLBACKS}
        result,changes=resolve(icons,lambda text: True)
        self.assertEqual(set(result),set(icons))
        # B10 (15.10.2026): Die Suche zeigt die Lupe, sobald eine Schrift sie trägt.
        self.assertEqual([result[k] for k in ("search","print","notifications","trash")],["⌕","Dr","!","♲"])
        self.assertEqual(result["home"],"■")
        self.assertEqual(set(changes),{"search","print","notifications","trash"})
        self.assertTrue(all(v=="■" for v in icons.values()))

    def test_ascii_only_font_remains_readable(self):
        result,changes=resolve({key:"■" for key in TEXT_FALLBACKS},str.isascii)
        self.assertEqual(result,TEXT_FALLBACKS)
        self.assertEqual(result["trash"],"Pk")
        self.assertEqual(len(changes),len(TEXT_FALLBACKS))

    def test_different_actions_keep_distinct_ascii_meanings(self):
        for a,b in (("details","description"),("undo","back"),("swap","symmetry_x"),
                    ("notifications","priority_low"),("check","remove")):
            self.assertNotEqual(TEXT_FALLBACKS[a],TEXT_FALLBACKS[b])

    def test_complete_ascii_fallback_preserves_action_roles(self):
        # D29: Nur Verschieben/Sortieren derselben Richtung sind gemeinsame
        # Rollen. Gruppenöffnung und Auswahlpfeile sind andere Aktionen.
        from collections import defaultdict
        resolved, _ = resolve({key: "■" for key in TEXT_FALLBACKS}, str.isascii)
        roles = defaultdict(set)
        for key, text in resolved.items():
            roles[text].add(key)
        duplicates = {frozenset(keys) for keys in roles.values() if len(keys) > 1}
        self.assertEqual(duplicates, {
            frozenset(("move_up", "sort_ascending")),
            frozenset(("move_down", "sort_descending")),
        })

    def test_capture_fallback_stays_distinct_from_plus(self):
        icons = {key: "■" for key in TEXT_FALLBACKS}
        icons.update(capture="↯", plus="+")
        resolved, _ = resolve(icons, lambda text: text != "↯")
        self.assertNotEqual(resolved["capture"], resolved["plus"])

    def test_caption_keeps_pixel_font_without_icon_font_fallback(self):
        icons = {"calendar": "▦", "search": "Su"}
        self.assertEqual(split_heading("▦  Kalender", icons), ("▦", "Kalender"))
        self.assertEqual(split_heading("Su  Suchen", icons), ("Su", "Suchen"))
        self.assertEqual(split_heading("Eigener  Titel", icons), ("", "Eigener  Titel"))

    def test_magnifier_comes_from_a_system_symbol_font_when_ui_font_lacks_it(self):
        from symbol_policy import resolve_with_fonts, SYMBOL_FONT_FALLBACKS, SYMBOL_FONT_FAMILIES
        icons={key:"■" for key in TEXT_FALLBACKS}
        ohne_lupe=lambda text: "⌕" not in text
        result,changes,fonts=resolve_with_fonts(icons,ohne_lupe,lambda family,text: family=="Segoe UI Symbol")
        self.assertEqual(result["search"],"⌕")
        self.assertEqual(fonts,{"search":"Segoe UI Symbol"})
        # Ohne passende Systemschrift bleibt der lesbare Text „Su“.
        result,_,fonts=resolve_with_fonts(icons,ohne_lupe,lambda family,text: False)
        self.assertEqual((result["search"],fonts),("Su",{}))
        result,_,fonts=resolve_with_fonts(icons,ohne_lupe)
        self.assertEqual((result["search"],fonts),("Su",{}))
        # Nur die Lupe darf eine Systemschrift nutzen; kein Emoji-Font in der Liste.
        self.assertEqual(set(SYMBOL_FONT_FALLBACKS),{"search"})
        self.assertFalse(any("emoji" in name.lower() for name in SYMBOL_FONT_FAMILIES))

    def test_bundled_companion_supplies_symbols_missing_in_ui_font(self):
        # D77 (10.11.2026): Die auswählbaren Schriftfamilien decken nicht alle
        # geometrischen Zeichen ab; DejaVu Sans bleibt ihr Begleiter.
        from symbol_policy import resolve_with_fonts, BUNDLED_SYMBOL_FAMILY
        icons={key:"■" for key in TEXT_FALLBACKS}
        nur_ascii=lambda text: text.isascii()
        begleiter=lambda family,text: family==BUNDLED_SYMBOL_FAMILY and "⌕" not in text
        result,changes,fonts=resolve_with_fonts(icons,nur_ascii,begleiter)
        self.assertEqual(result["home"],"■")
        self.assertEqual(fonts["home"],BUNDLED_SYMBOL_FAMILY)
        self.assertEqual(result["trash"],"♲")
        # Die Lupe fehlt auch im Begleiter: lesbarer Text ohne Systemschrift.
        self.assertEqual((result["search"],fonts.get("search")),("Su",None))
        # Enthält die UI-Schrift das Zeichen selbst, bleibt sie maßgeblich.
        result,_,fonts=resolve_with_fonts(icons,lambda text: True,begleiter)
        self.assertEqual(fonts,{})

    def test_first_covered_candidate_and_table_contract(self):
        icons={key:"■" for key in TEXT_FALLBACKS}
        result,_=resolve(icons,lambda value: value!="♲")
        self.assertEqual(result["trash"],"Pk")
        with self.assertRaises(ValueError):resolve({},lambda text:True)
        with self.assertRaises(ValueError):resolve(icons,lambda text:False)



class TrianglePixelsTests(unittest.TestCase):
    def test_rotated_same_shape_and_transparent_corners(self):
        for width in (5, 7, 9, 12):
            height = round(width * .625)
            down = set(triangle_pixels(width, height))
            right = set(triangle_pixels(width, height, False))
            self.assertEqual(right, {(y, width - 1 - x) for x, y in down})
            self.assertEqual({y for x, y in down}, set(range(height)))
            self.assertEqual(down, {(width - 1 - x, y) for x, y in down})
            self.assertIn((height - 1, width // 2), right)
            self.assertIn((0, 0), down)
            self.assertNotIn((0, height - 1), down)
            self.assertTrue(all(0 <= x < width and 0 <= y < height for x, y in down))

class SearchIconGeometryTests(unittest.TestCase):
    """VIS-04: gezeichnete Lupe – Griff außen am Ring, gleiche Strichstärke, optisch zentriert."""

    def test_handle_starts_outside_lens_and_box_is_centred(self):
        for size in (12, 14, 16, 18, 24, 32, 48):
            form = search_icon_geometry(size)
            x0, y0, x1, y1 = form["ring"]
            cx, cy, radius = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
            hx0, hy0, hx1, hy1 = form["handle"]
            start = ((hx0 - cx) ** 2 + (hy0 - cy) ** 2) ** 0.5
            self.assertGreaterEqual(start, radius + form["width"] / 2 - 1e-6, size)
            self.assertAlmostEqual(hx1 - hx0, hy1 - hy0, places=6)
            left, top = x0 - form["width"] / 2, y0 - form["width"] / 2
            right, bottom = hx1 + form["width"] / 2, hy1 + form["width"] / 2
            self.assertAlmostEqual(left + right, 0, places=6)
            self.assertAlmostEqual(top + bottom, 0, places=6)
            self.assertLessEqual(right - left, size * 0.95, size)
            self.assertGreaterEqual(form["width"], 1.5)

    def test_scales_proportionally(self):
        small, large = search_icon_geometry(16), search_icon_geometry(32)
        self.assertAlmostEqual((large["ring"][2] - large["ring"][0]) / (small["ring"][2] - small["ring"][0]), 2, places=6)


class DrawSearchIconTests(unittest.TestCase):
    def test_draws_ring_and_handle_around_center(self):
        class Flaeche:
            def __init__(self):
                self.calls = []

            def create_oval(self, *koordinaten, **optionen):
                self.calls.append(("oval", koordinaten, optionen))

            def create_line(self, *koordinaten, **optionen):
                self.calls.append(("line", koordinaten, optionen))
        flaeche = Flaeche()
        draw_search_icon(flaeche, 20, 10, 16, "#123456")
        form = search_icon_geometry(16)
        self.assertEqual([c[0] for c in flaeche.calls], ["oval", "line"])
        ring = flaeche.calls[0]
        self.assertEqual(ring[1], (20 + form["ring"][0], 10 + form["ring"][1], 20 + form["ring"][2], 10 + form["ring"][3]))
        self.assertEqual(ring[2], {"outline": "#123456", "width": form["width"]})
        self.assertEqual(flaeche.calls[1][2]["capstyle"], "round")


if __name__ == "__main__":
    unittest.main()