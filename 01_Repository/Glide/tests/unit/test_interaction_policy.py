# SPDX-License-Identifier: MPL-2.0
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src/glide'))
import interaction_policy as policy


class InteractionTests(unittest.TestCase):
    def test_action_scope_and_content_query_are_distinct(self):
        self.assertEqual(policy.palette_query(' > Kopieren '), ('Kopieren', True))
        self.assertEqual(policy.palette_query('Kopieren'), ('Kopieren', False))
        self.assertEqual(policy.palette_query('>'), ('', True))

    def test_legacy_view_hints_are_still_normalized(self):
        self.assertEqual(policy.normalize_hints({'list': True, 'table': False, 'bad': 1}),
                         {'list': True, 'table': False})
        self.assertEqual(policy.normalize_hints('kaputt'), {})

    def test_hints_follow_one_saved_switch_default_off(self):
        # B06 (15.10.2026): ein Schalter für alle Ansichten, Vorgabe aus.
        self.assertFalse(policy.hints_visible({}))
        self.assertFalse(policy.hints_visible({'show_hints': False}, 'list'))
        self.assertTrue(policy.hints_visible({'show_hints': True}, 'today'))
        self.assertFalse(policy.hints_visible({'show_hints': 'ja'}))
        self.assertFalse(policy.hints_visible(None))

    def test_hints_give_way_when_narrow_or_compact(self):
        # 02.11.2026: Schmale Breite (Logo weicht) und Kompaktmodus blenden
        # alle ergänzenden Hinweise aus, ohne den Schalter zu verändern.
        an = {'show_hints': True}
        self.assertTrue(policy.hints_visible(an, narrow=False, compact=False))
        self.assertFalse(policy.hints_visible(an, narrow=True))
        self.assertFalse(policy.hints_visible(an, compact=True))
        self.assertFalse(policy.hints_visible(an, 'board', narrow=True, compact=True))
        self.assertFalse(policy.hints_visible({}, narrow=False, compact=False))
        self.assertIs(an['show_hints'], True)

    def test_former_choice_per_view_is_taken_over(self):
        alt = {'view_hints': {'list': True, 'table': False}}
        neu = policy.migrate_hint_setting(alt)
        self.assertIs(neu['show_hints'], True)
        self.assertNotIn('view_hints', neu)
        self.assertIn('view_hints', alt, 'Original bleibt unverändert')
        self.assertIs(policy.migrate_hint_setting({'view_hints': {'list': False}})['show_hints'], False)
        self.assertIs(policy.migrate_hint_setting({})['show_hints'], False)
        # Ein gespeicherter Schalter hat Vorrang vor Altwerten; Unlesbares fällt auf die Vorgabe.
        self.assertIs(policy.migrate_hint_setting({'show_hints': False, 'view_hints': {'list': True}})['show_hints'], False)
        self.assertIs(policy.migrate_hint_setting({'show_hints': 1})['show_hints'], False)

    def test_trash_empty_text_is_short_without_hints(self):
        # B15: exakt dieser Wortlaut.
        self.assertEqual(policy.trash_empty_text(False), 'Der Papierkorb ist leer.')
        self.assertEqual(policy.trash_empty_text(True),
                         'Der Papierkorb ist leer. Gelöschte Punkte, Listen und Ordner landen hier '
                         'und bleiben wiederherstellbar.')

    def test_planning_does_not_hide_or_relabel_due_dates(self):
        self.assertEqual(policy.date_text('7.10.', '7.10.', 'F', 'P'), 'F 7.10. · P 7.10.')
        self.assertEqual(policy.date_text('', '7.10.', 'F', 'P'), 'P 7.10.')
        self.assertEqual(policy.date_text('', '', 'F', 'P'), '')

    def test_emacs_trigger_is_control_with_one_letter(self):
        # 3.43.1: Tks X11-Emacs-Sequenzen aus ::tk::EventMotifBindings.
        for sequenz in ('<Control-P>', '<Control-Lock-p>', '<Control-Key-p>', '<Control-Shift-P>', '<Control-a>'):
            self.assertTrue(policy.is_emacs_trigger(sequenz), sequenz)
        for sequenz in ('<Up>', '<Shift-Up>', '<Control-Left>', '<Control-Shift-Home>', '<Meta-w>',
                        '<Alt-Control-p>', '<Control-F10>', '<<PrevLine>>', 'Control-p', '', None):
            self.assertFalse(policy.is_emacs_trigger(sequenz), sequenz)

    def test_emacs_guard_applies_on_x11_and_macos(self):
        # Tk 9.1 legt <<SelectPrevLine>> auch unter macOS auf Strg+Umschalt+P.
        self.assertTrue(policy.emacs_guard_applies('x11'))
        self.assertTrue(policy.emacs_guard_applies('aqua'))
        self.assertFalse(policy.emacs_guard_applies('win32'))
        self.assertFalse(policy.emacs_guard_applies(None))

    def test_only_navigation_events_with_emacs_trigger_are_guarded(self):
        # Ausschnitt aus Tk 9.1 unter X11: Treeview-Klasse und `event info`.
        klasse = ['<<PrevLine>>', '<<SelectPrevLine>>', '<<PrevWord>>', '<<Copy>>', '<Prior>', '<<LineStart>>']
        folgen = {'<<PrevLine>>': ['<Up>', '<Control-p>', '<Control-Lock-P>'],
                  '<<SelectPrevLine>>': ['<Shift-Up>', '<Control-P>', '<Control-Lock-p>'],
                  '<<PrevWord>>': ['<Control-Left>'],
                  '<<Copy>>': ['<Control-c>', '<F16>'],  # Kopieren ist keine Emacs-Navigation
                  '<<LineStart>>': ['<Home>']}       # tk_strictMotif: ohne Strg+A
        self.assertEqual(policy.emacs_guarded_events(klasse, folgen), ['<<PrevLine>>', '<<SelectPrevLine>>'])
        # Windows/macOS und Tk bis 9.0: keine Navigation über Strg-Buchstaben.
        self.assertEqual(policy.emacs_guarded_events(klasse, {'<<SelectPrevLine>>': ['<Shift-Up>']}), [])
        self.assertEqual(policy.emacs_guarded_events([], folgen), [])

    def test_guarded_script_skips_letters_and_is_idempotent(self):
        original = '::ttk::treeview::KeyNav %W up extend'
        geschuetzt = policy.guard_emacs_script(original)
        self.assertTrue(geschuetzt.startswith(policy.EMACS_GUARD_MARK))
        self.assertIn('if {[string length %K] != 1} {\n' + original + '\n}', geschuetzt)
        self.assertNotIn('break', geschuetzt)  # Fenster- und Anwendungskürzel laufen weiter
        self.assertEqual(geschuetzt.count('{'), geschuetzt.count('}'))
        self.assertEqual(policy.guard_emacs_script(geschuetzt), geschuetzt)
        self.assertEqual(policy.guard_emacs_script(''), '')


class _Knoten:
    """Minimales Bildlaufelement für `inner_scroll_consumes`."""

    def __init__(self, name, parent=None, sicht=(0.0, 1.0)):
        self.name, self.parent, self.sicht = name, parent, sicht

    def winfo_parent(self):
        return self.parent.name if self.parent else ''

    def nametowidget(self, name):
        knoten = self.parent
        while knoten is not None and knoten.name != name:
            knoten = knoten.parent
        return knoten

    def yview(self):
        return self.sicht


class _Liste(_Knoten):
    pass


class ScrollPolicyTests(unittest.TestCase):
    def test_modifier_keysym(self):
        for name in ('Shift_L', 'Control_R', 'Alt_L', 'Meta_L', 'Caps_Lock', 'ISO_Level3_Shift'):
            self.assertTrue(policy.is_modifier_keysym(name), name)
        for name in ('x', 'BackSpace', 'Tab', '', None, '??'):
            self.assertFalse(policy.is_modifier_keysym(name), name)

    def test_scroll_target_unchanged_when_visible(self):
        self.assertIsNone(policy.scroll_target(100, 140, 64, 300, 1000, 16))

    def test_scroll_target_reveals_bottom_on_grid(self):
        wanted = policy.scroll_target(300, 360, 0, 200, 1000, 16)
        self.assertEqual(wanted * 1000 % 16, 0)
        self.assertGreaterEqual(wanted * 1000 + 200, 360 + 8)

    def test_scroll_target_reveals_top_rounded_down(self):
        wanted = policy.scroll_target(100, 140, 400, 300, 1000, 16)
        self.assertEqual(wanted * 1000, (int(100 - 8) // 16) * 16)

    def test_scroll_target_clipped_is_idempotent(self):
        # Passt der Bereich nicht, entscheidet die Unterkante; ein zweiter Aufruf ändert nichts mehr.
        view, total = 200, 1000
        first = policy.scroll_target(50, 400, 0, view, total, 16)
        current = first * total
        self.assertIsNone(policy.scroll_target(50, 400, current, view, total, 16))

    def test_scroll_target_is_clamped(self):
        self.assertEqual(policy.scroll_target(990, 1000, 0, 200, 1000, 16), 800 / 1000)

    def test_scroll_target_reaches_the_very_end_in_every_height(self):
        # HQA-028: Tk rundet jede Position auf das nächste Raster; das Ende muss danach noch sichtbar sein.
        for total in range(500, 533):
            for view in (200, 207):
                position = round(policy.scroll_target(total - 20, total, 0, view, total, 16) * total)
                self.assertEqual(position % 16, 0, (total, view))
                self.assertTrue(0 <= position + view - total < 16, (total, view, position))

    def test_whole_steps_keep_the_rest_for_the_next_event(self):
        rest, moved = 0, 0
        for pixels in (5, 5, 5, 5, -30, 10):  # feine Meldungen einer Geste, zusammen 0 px
            steps, rest = policy.whole_steps(rest + pixels, 16)
            self.assertLess(abs(rest), 16)
            moved += steps * 16
        self.assertEqual(moved + rest, 0)
        self.assertEqual(policy.whole_steps(40, 16), (2, 8))
        self.assertEqual(policy.whole_steps(-40, 16), (-2, -8))

    def test_rows_that_fit(self):
        self.assertEqual(policy.rows_that_fit(8, 42, 336), 8)
        self.assertEqual(policy.rows_that_fit(8, 42, 335), 7)
        self.assertEqual(policy.rows_that_fit(8, 42, 900), 8)
        self.assertEqual(policy.rows_that_fit(8, 42, 10), 1)

    def test_inner_scroll_consumes(self):
        dialog = _Knoten('dialog')
        body = _Knoten('body', dialog)
        liste = _Liste('liste', body, sicht=(0.2, 0.9))
        feld = _Knoten('feld', liste)
        arten = (_Liste,)
        self.assertTrue(policy.inner_scroll_consumes(feld, (body, dialog), None, 1, arten))
        self.assertTrue(policy.inner_scroll_consumes(feld, (body, dialog), None, -1, arten))
        liste.sicht = (0.0, 1.0)
        self.assertFalse(policy.inner_scroll_consumes(feld, (body, dialog), None, 1, arten))
        liste.sicht = (0.0, 0.9)
        self.assertFalse(policy.inner_scroll_consumes(feld, (body, dialog), None, -1, arten))
        self.assertFalse(policy.inner_scroll_consumes(feld, (body, dialog), liste, 1, arten))

    def test_field_message_is_text_and_names_its_field(self):
        message = policy.FieldMessage('Bitte ausfüllen.', 'name')
        self.assertEqual((message, message.field), ('Bitte ausfüllen.', 'name'))
        self.assertIsNone(policy.FieldMessage('Ohne Feld').field)

    def test_problem_of_turns_rejections_into_text(self):
        self.assertIsNone(policy.problem_of(int, '12'))
        self.assertIn('zwölf', policy.problem_of(int, 'zwölf'))
        def broken():
            raise KeyError('Programmfehler')
        with self.assertRaises(KeyError):
            policy.problem_of(broken)

    def test_link_problem(self):
        for good in ('https://example.org/a?b=1', ' http://example.org ', 'mailto:a@example.org'):
            self.assertIsNone(policy.link_problem(good), good)
        for bad in ('', 'example.org', 'javascript:alert(1)', 'https://a b', 'https://' + 'a' * policy.LINK_MAX_CHARS):
            self.assertTrue(policy.link_problem(bad), bad[:40])
