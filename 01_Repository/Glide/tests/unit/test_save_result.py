# SPDX-License-Identifier: MPL-2.0
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'src/glide'))
from save_result import SaveResult, failure_message, rollback
from task_editing import ChangeRecord
from exchange_recipes import preview_text
import json


class SaveResults(unittest.TestCase):
    def test_preview_retains_full_instruction_and_context(self):
        payload = dict(instructions='Anweisung ä ' * 1200, items=[dict(ref='a', title='Original')])
        preview = preview_text(payload)
        self.assertIn(payload['instructions'], preview)
        self.assertEqual(json.loads(preview.split('\n\nKontext und Paketdaten\n\n', 1)[1]),
                         dict(items=payload['items']))
    def test_commit_is_independent_from_backup_and_followup(self):
        result = SaveResult(data_written=True, lock_verified=True, backup_checked=True,
                            backup_warning='Sicherung voll', followup_errors=('Ansicht fehlt',))
        self.assertTrue(result.success)
        self.assertFalse(SaveResult(lock_verified=True, error='Datei gesperrt').success)
        with self.assertRaises(TypeError):
            bool(result)

    def test_result_is_immutable(self):
        with self.assertRaises(AttributeError):
            SaveResult().data_written = True

    def test_ui_followup_preserves_written_result_and_settings(self):
        before = SaveResult(data_written=True, lock_verified=True, settings_saved=True,
                            followup_errors=('Seitenleiste',))
        after = before.with_followup_error('Inhaltsansicht')
        self.assertTrue(after.success)
        self.assertTrue(after.lock_verified)
        self.assertIs(after.settings_saved, True)
        self.assertEqual(before.followup_errors, ('Seitenleiste',))
        self.assertEqual(after.followup_errors, ('Seitenleiste', 'Inhaltsansicht'))

    def test_deferred_settings_complete_without_reversing_commit(self):
        pending = SaveResult(data_written=True, settings_pending=True)
        result = pending.finish_settings(False)
        self.assertTrue(result.success)
        self.assertFalse(result.settings_pending)
        self.assertIs(result.settings_saved, False)
        self.assertEqual(len(result.followup_errors), 1)
        self.assertIs(result.finish_settings(True), result)

    def test_change_record_retains_boolean_contract_and_explicit_details(self):
        result = ChangeRecord(['a', 'b'])
        self.assertFalse(result.changed)
        self.assertIsNone(result.saved)
        self.assertIsNone(result.save_result)
        result.mark('b'); result.save_result = SaveResult(data_written=True); result.saved = True
        self.assertEqual(result.changed_ids, {'b'})
        self.assertEqual(result.focus_id, 'b')
        self.assertIs(result.saved, True)


class _FakeApp:
    def __init__(self, read_only=False, fail_apply=False):
        self._data_read_only = read_only
        self.fail_apply = fail_apply
        self.undo_stack = ['alt']
        self.history = 'neu'
        self.dirty = True
        self.applied = []
        self.logged = []

    def read_only_notice(self):
        return 'Der Bestand ist schreibgeschützt (Datensperre verloren).'

    def apply_snapshot(self, snapshot, save=True):
        if self.fail_apply:
            raise RuntimeError('kaputt')
        self.applied.append((snapshot, save))

    def log_error(self, text):
        self.logged.append(text)


class FailureMessages(unittest.TestCase):
    RESTORED = 'Der vorherige Datenstand wurde wiederhergestellt.'

    def test_general_failure_is_not_blamed_on_data_lock(self):
        for result in (None, SaveResult(), SaveResult(error='Datei gesperrt durch anderes Programm')):
            text = failure_message(_FakeApp(), result, True)
            self.assertNotIn('Datensperre', text)
            self.assertTrue(text.startswith('Die Änderungen konnten nicht gespeichert werden.'))
            self.assertIn(self.RESTORED, text)
            self.assertIn('Bitte versuchen Sie es erneut.', text)

    def test_unknown_cause_without_result_uses_generic_text(self):
        self.assertEqual(failure_message(_FakeApp(), None, True),
                         'Die Änderungen konnten nicht gespeichert werden. '
                         'Der vorherige Datenstand wurde wiederhergestellt. Bitte versuchen Sie es erneut.')

    def test_concrete_causes_are_kept(self):
        lock = SaveResult(error='Die Datensperre ließ sich nicht prüfen oder erneuern.')
        self.assertIn('Datensperre ließ sich nicht prüfen', failure_message(_FakeApp(), lock, True))
        self.assertIn('Datensperre verloren', failure_message(_FakeApp(read_only=True), None, True))
        guard = SaveResult(error='Der Bestandswächter hat das Schreiben abgebrochen.')
        self.assertIn('Bestandswächter', failure_message(_FakeApp(), guard, True))

    def test_restore_is_only_confirmed_when_rollback_worked(self):
        text = failure_message(_FakeApp(), SaveResult(error='Platte voll'), False)
        self.assertNotIn(self.RESTORED, text)
        self.assertNotIn('Bitte versuchen Sie es erneut', text)
        self.assertIn('nicht vollständig wiederhergestellt', text)
        self.assertIn('Platte voll.', text)

    def test_rollback_success_restores_state_in_memory_only(self):
        app = _FakeApp()
        self.assertTrue(rollback(app, 0, 'alt-verlauf', False))
        self.assertEqual(app.applied, [('alt', False)])
        self.assertEqual((app.history, app.dirty, app.undo_stack), ('alt-verlauf', False, []))

    def test_rollback_failure_is_reported_not_raised(self):
        app = _FakeApp(fail_apply=True)
        self.assertFalse(rollback(app, 0, 'alt-verlauf', False))
        self.assertEqual(app.history, 'neu')
        self.assertTrue(app.logged)
