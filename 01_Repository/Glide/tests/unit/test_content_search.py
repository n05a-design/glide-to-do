# SPDX-License-Identifier: MPL-2.0
"""Suchvertrag: echte Inhalte, Rangfolge, Umlaute und begrenzte Ausschnitte."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src/glide'))
from content_search import content_excerpt, list_content, match_content, search_key, title_rank, matching_templates


class ContentSearchTests(unittest.TestCase):
    def test_template_search_title_description_nested_tasks_and_clear(self):
        values = [{"id": "a", "title": "Tagesplanung", "note": "Straße prüfen", "items": [{"text": "Änderung freigeben"}]},
                  {"id": "b", "title": "Projektstart", "lists": [{"items": ["Kosten klären"]}]}]
        self.assertEqual(matching_templates(values, "STRASSE aenderung"), [values[0]])
        self.assertEqual(matching_templates(values, "kosten"), [values[1]])
        self.assertEqual(matching_templates(values, "keine Treffer"), [])
        self.assertEqual(matching_templates(values, "  "), values)
        self.assertEqual(values[0]["title"], "Tagesplanung")

    def test_existing_normalization(self):
        self.assertEqual(search_key('  ÄÖÜ\nStraße  '), 'aeoeue strasse')
        self.assertEqual(search_key(None), '')

    def test_title_ranking(self):
        for text, expected in [('Planung', 0), ('Meine Planung', 1), ('Vorplanung', 2), ('Bericht', None)]:
            self.assertEqual(title_rank(text, 'plan'), expected)

    def test_title_wins_and_is_not_duplicated(self):
        self.assertEqual(match_content('Budget', ['Budget im Inhalt'], 'budget'), (0, ''))

    def test_page_and_note_text_only(self):
        entry = {'note': 'Listenbeschreibung', 'rich_note': {
            'text': 'Quartalsbericht', 'spans': [{'tag': 'Geheimkennung'}],
            'links': {'x': 'https://versteckt.example'}, 'images': ['Bildbytes']}}
        texts = list_content(entry)
        self.assertEqual(texts, ('Listenbeschreibung', 'Quartalsbericht'))
        self.assertEqual(match_content('Seite', texts, 'quartal')[0], 3)
        for query in ('geheimkennung', 'versteckt', 'bildbytes'):
            self.assertEqual(match_content('Seite', texts, query), (None, ''))

    def test_old_or_malformed_document(self):
        for document in (None, '', [], {'text': 42}):
            self.assertEqual(list_content({'note': 'Alttext', 'rich_note': document}), ('Alttext',))

    def test_short_and_empty_queries_do_not_search_contents(self):
        for query in ('', 'x'):
            self.assertNotEqual(match_content('Bericht', ['xxx'], query)[0], 3)

    def test_description_and_multiline_phrase(self):
        score, excerpt = match_content('Aufgabe', ['Kosten\n  prüfen'], 'kosten pruefen')
        self.assertEqual(score, 3)
        self.assertEqual(excerpt, 'Kosten prüfen')

    def test_excerpt_uses_original_unicode_positions(self):
        for query in ('strasse', 'straße', 'pruefen', 'prüfen'):
            text = 'ä ' * 40 + 'Straße prüfen' + ' z' * 80
            excerpt = content_excerpt(text, search_key(query))
            self.assertIn('Straße prüfen', excerpt)
            self.assertLessEqual(len(excerpt), 100)

    def test_excerpt_at_edges_and_long_query(self):
        for text, query in [('Treffer ' + 'x' * 150, 'treffer'), ('x' * 150 + ' Treffer', 'treffer'),
                            ('x' * 200, 'x' * 120)]:
            excerpt = content_excerpt(text, query)
            self.assertTrue(excerpt)
            self.assertLessEqual(len(excerpt), 100)
        self.assertEqual(content_excerpt('Text', 'fehlt'), '')

    def test_excerpt_multiword_non_adjacent_fallback(self):
        text = 'Die große Straße wird am Montag auf Qualität geprüft.'
        excerpt = content_excerpt(text, search_key('strasse qualitaet'))
        self.assertIn('Straße', excerpt)
        self.assertIn('Qualität', content_excerpt(text, search_key('qualitaet strasse')))
        self.assertEqual(content_excerpt(text, search_key('strasse fehlt')), '')
        # Exakter Treffer behält Vorrang
        exact_text = 'Anfang ohne Bezug, danach direkt Straße prüfen am Ende.'
        self.assertIn('Straße prüfen', content_excerpt(exact_text, search_key('strasse pruefen')))

    def test_excerpt_matches_character_wise_reference(self):
        """P07 (3.34.0): Halbierungssuche statt Zeichenschleife – gleiche Ausschnitte wie vorher."""
        import unicodedata

        def falten(wert):
            wert = unicodedata.normalize('NFC', wert).casefold()
            for alt, neu in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
                wert = wert.replace(alt, neu)
            return wert

        def referenz(text, key, limit=100):
            plain = ' '.join(str(text or '').split())
            if key not in search_key(plain):
                return ''
            # Jedes Originalzeichen erhält die Positionen, um die es das
            # normalisierte Anfangsstück verlängert (linear statt halbiert).
            offsets, bisher = [], 0
            for index in range(len(plain)):
                laenge = len(falten(plain[:index + 1]))
                offsets.extend([index] * (laenge - bisher))
                bisher = laenge
            position = falten(plain).find(key)
            first, last = offsets[position], offsets[position + len(key) - 1] + 1
            start = max(0, first - 24)
            end = min(len(plain), max(last, start + limit - 2))
            if end - start > limit - 2:
                start = first
                end = min(len(plain), start + limit - 2)
            return ('…' if start else '') + plain[start:end] + ('…' if end < len(plain) else '')

        import random
        zufall = random.Random(3340)
        zeichen = list('abcdeßäöüÄÖÜ İﬁ̈🎉xyz  \n') + ['Straße', 'GRÖSSE', 'Prüfung ']
        for _ in range(400):
            text = ''.join(zufall.choice(zeichen) for _ in range(zufall.randint(0, 260)))
            plain = search_key(text)
            if len(plain) > 4 and zufall.random() < 0.8:
                a = zufall.randrange(len(plain) - 3)
                key = plain[a:a + zufall.randint(2, 6)].strip() or 'ae'
            else:
                key = zufall.choice(['ae', 'strasse', 'groesse', 'fi', 'i', 'x'])
            self.assertEqual(content_excerpt(text, key), referenz(text, key), (text, key))



class ZerlegteUmlaute(unittest.TestCase):
    """NFC vor der Faltung: zerlegtes ü (u + U+0308) gilt wie ü und ue."""

    NFD = 'Pru\u0308fung der Gro\u0308ße'

    def test_search_key_equal_for_composed_and_decomposed(self):
        self.assertEqual(search_key(self.NFD), search_key('Prüfung der Größe'))
        self.assertEqual(search_key(self.NFD), 'pruefung der groesse')

    def test_both_directions_find_each_other(self):
        self.assertEqual(title_rank(self.NFD, search_key('prüfung')), 0)
        self.assertEqual(title_rank('Prüfung', search_key('Pru\u0308fung')), 0)
        self.assertEqual(match_content('Titel', [self.NFD], search_key('größe'))[0], 3)

    def test_excerpt_and_spans_keep_original_characters(self):
        from content_search import match_spans
        text = 'x ' * 40 + self.NFD + ' y' * 60
        self.assertIn(self.NFD, content_excerpt(text, search_key('pruefung der groesse')))
        spans = match_spans(self.NFD, search_key('prüfung'))
        self.assertEqual([self.NFD[a:b] for a, b in spans], ['Pru\u0308fung'])
        spans = match_spans(self.NFD, search_key('größe'))
        self.assertEqual([self.NFD[a:b] for a, b in spans], ['Gro\u0308ße'])

    def test_other_accents_compare_canonically(self):
        self.assertEqual(search_key('Cafe\u0301'), search_key('Café'))


class TrefferImDokument(unittest.TestCase):
    """G14h: Positionen im Originaltext mit derselben Gleichheit wie die Suche."""

    def test_all_occurrences_with_umlauts_and_case(self):
        from content_search import match_spans
        text = "Größe prüfen. Die GROESSE zählt, auch groeße."
        self.assertEqual([text[a:b] for a, b in match_spans(text, search_key("größe"))],
                         ["Größe", "GROESSE", "groeße"])

    def test_whitespace_collapses_like_search(self):
        from content_search import match_spans
        text = "Erster   Absatz\nzweiter Absatz"
        self.assertEqual([text[a:b] for a, b in match_spans(text, search_key("absatz zweiter"))],
                         ["Absatz\nzweiter"])

    def test_empty_limit_and_wide_characters(self):
        from content_search import match_spans
        self.assertEqual(match_spans("abc", ""), [])
        self.assertEqual(len(match_spans("a" * 50, "a", limit=7)), 7)
        self.assertEqual(match_spans("Glide 🎉 Glide", "glide"), [(0, 5), (8, 13)])

    def test_contiguous_phrase_stays_preferred_over_separate_words(self):
        from content_search import match_spans
        text = "Das Design folgt einem modularen Konzept."
        self.assertEqual(match_spans(text, "design konzept"),
                         [(4, 10), (33, 40)])
        self.assertEqual(match_spans(text, "das design"),
                         [(0, 10)])


class KnowledgeSearchProjectionsTests(unittest.TestCase):
    """P06: Kapitel-, Dokumentmetadaten-, Aufgaben- und Seitenprojektionen ohne Tk."""

    def test_chapter_and_document_metadata_hits_and_merge(self):
        from types import SimpleNamespace
        from content_search import (
            action_hits, chapter_hits, document_metadata_hits,
            format_quick_page_result, item_hits, merge_quick_results,
            next_quick_row, quick_open_extra_pages, quick_open_list_hits,
        )
        ch_a = SimpleNamespace(title="Architektur Überprüfung", anchor="a" * 32)
        ch_b = SimpleNamespace(title="Ohne Anker", anchor=None)
        page = {"id": "p1", "title": "Handbuch", "list_kind": "page", "rich_note": {"text": "Inhalt Straße"}}
        archived = {"id": "p2", "title": "Alt", "list_kind": "page", "archived": True}
        ch_res = chapter_hits(page, search_key("ueberpruefung"), "Seiten", "Atlas › Handbuch",
                              lambda e: [ch_a, ch_b] if e["id"] == "p1" else [], "§", "Kapitel · {path}")
        self.assertEqual(len(ch_res), 1)
        self.assertEqual(ch_res[0][1]["target"], ("chapter", "p1", "a" * 32))
        self.assertEqual(ch_res[0][1]["path"], "Kapitel · Atlas › Handbuch")
        self.assertEqual(chapter_hits(archived, search_key("alt"), "Seiten", "Alt",
                                      lambda _e: [ch_a], "§", "Kapitel · {path}"), [])

        docs = {
            "d1": {"title": "Spezifikation Größe", "project": "f1", "category": "spec",
                   "description": "Multilingual DE/EN workflow",
                   "versions": [{"filename": "spec-v1.md"}]},
            "d2": "invalid",
        }
        doc_res = document_metadata_hits(docs, search_key("groesse workflow"), "Dokumente",
                                         lambda fid: "Atlas" if fid == "f1" else "", "D", "Dokument · {path}")
        self.assertEqual(len(doc_res), 1)
        self.assertEqual(doc_res[0][1]["target"], ("document", "d1"))
        self.assertIn("Atlas", doc_res[0][1]["path"])
        self.assertIn("spec-v1.md", doc_res[0][1]["path"])

        def page_row(kind, holder, group):
            return format_quick_page_result(
                kind, holder, group, symbol="P", folder_titles=["Atlas"],
                archived=bool(holder.get("archived")), archived_template="{wert}im Archiv")

        pages, chapters = quick_open_list_hits(
            [page], search_key("strasse"), live_entry_id="p1",
            live_doc={"text": "Straße ungespeichert"}, page_row_fn=page_row,
            include_chapters=True, path_fn=lambda e: e["title"],
            outline_fn=lambda _e: [ch_a], page_group="Seiten",
            chapter_symbol="§", chapter_tpl="Kapitel · {path}")
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0][1]["highlight"], "strasse")
        self.assertEqual(chapters, [])

        extra = quick_open_extra_pages(
            [{"id": "f1", "title": "Atlas"}], [("Startseite", "H", lambda: None)],
            [{"id": "sf1", "name": "Atlas Filter"}], search_key("atlas"),
            page_row_fn=page_row, page_group="Seiten", view_path="Ansicht",
            filter_symbol="L", filter_path="Gespeicherter Filter")
        self.assertEqual(len(extra), 2)

        lists = [{"id": "l1", "title": "Tasks", "items": [{"id": "i1", "text": "Review Straße", "done": False, "description": ""}]}]
        items = item_hits(lists, search_key("strasse"), is_archived_fn=lambda _e: False,
                          walk_fn=lambda xs: xs, normalize_fn=lambda t: t,
                          path_fn=lambda e: e["title"], group="Punkte", symbol_done="✓", symbol_open="□")
        self.assertEqual(len(items), 1)

        actions = action_hits([{"group": "Ansichten", "label": "Zurück navigieren", "path": "Ansicht"}],
                              search_key("zurueck"), "A", global_group="Aktionen")
        merged = merge_quick_results(pages + extra, ch_res, items, doc_res, actions, limit=20)
        targets = [r["target"] for r in merged]
        self.assertIn(("chapter", "p1", "a" * 32), targets)
        self.assertIn(("document", "d1"), targets)
        self.assertIn(("item", "l1", "i1"), targets)
        self.assertEqual(next_quick_row(["0", "1", "2"], ("0",), 1), "1")
        self.assertEqual(next_quick_row(["0", "1", "2"], ("0",), -1), "0")
        self.assertIsNone(next_quick_row([], (), 1))

    def test_action_grouping_in_global_and_command_search_in_de_and_en(self):
        import i18n
        from action_catalog import group_for
        from content_search import action_hits

        previous_language = i18n.get_language()
        self.addCleanup(i18n.set_language, previous_language)
        for language, query, expected_title, expected_group in (
            ("de", "zeichn", "Neue Zeichnung", "Aktionen"),
            ("en", "draw", "New drawing", "Actions"),
        ):
            with self.subTest(language=language):
                i18n.set_language(language)
                entry = {
                    "group": group_for("create_new_drawing"),
                    "label": i18n.t("menu.file.new_drawing", "Neue Zeichnung"),
                    "path": i18n.t("menu.file", "Datei"),
                    "shortcut": "Ctrl+D",
                }
                options = {"global_group": i18n.t("board.action.actions", "Aktionen")}
                [(rank, global_hit)] = action_hits([entry], search_key(query), "A", **options)
                [command_hit] = action_hits([entry], search_key(query), "A", actions_only=True, **options)
                self.assertEqual(rank, 1)
                self.assertEqual(global_hit["title"], expected_title)
                self.assertEqual(global_hit["group"], expected_group)
                self.assertEqual(command_hit["group"], "Neu anlegen")
                self.assertEqual(global_hit, {**command_hit, "group": expected_group})
                self.assertEqual(global_hit["target"], ("action", entry))
                self.assertEqual(global_hit["shortcut"], "Ctrl+D")

    def test_repeated_and_overlapping_multiword_spans_are_bounded(self):
        from content_search import match_spans
        text = "Design x Design and alpha; Konzept"
        self.assertEqual(match_spans(text, "design", limit=1),
                         [(0, 6)])
        spans = match_spans(text, "design konzept")
        self.assertEqual([text[a:b] for a, b in spans],
                         ["Design", "Design", "Konzept"])

class ActionKeywordTests(unittest.TestCase):
    def test_keywords_and_multiword_queries(self):
        import content_search as cs
        action = {"label": "Glide-Aufgabensicherung speichern", "path": "Datei › Exportieren", "group": "Export",
                  "keywords": "backup datensicherung .glidebackup"}
        for query in ("backup", "datensicherung", ".glidebackup", "backup speichern", "speichern backup", "glide backup"):
            self.assertTrue(cs.action_matches(action, cs.search_key(query)), query)
        self.assertFalse(cs.action_matches(action, cs.search_key("backup laden")))
        self.assertFalse(cs.action_matches({"label": "Neue Liste", "path": "Datei", "group": "Neu"}, cs.search_key("backup")))
        hits = cs.action_hits([action], cs.search_key("backup"), "S", global_group="Aktionen")
        self.assertEqual(len(hits), 1)


if __name__ == '__main__':
    unittest.main()
