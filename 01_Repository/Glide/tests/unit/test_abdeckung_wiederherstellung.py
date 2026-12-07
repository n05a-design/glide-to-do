# SPDX-License-Identifier: MPL-2.0
"""Abdeckungslücken bei Wiederherstellung, Rückgängig/Wiederholen und Austausch ohne Tk.

Messung 05.12.2026 auf main 287a3a14. Ergänzt `test_backup_snapshot`,
`test_restore_assets`, `test_shell_phasen45`, `test_undo_history` und
`test_exchange_patch` um bisher nicht ausgeführte Schutzklauseln und
Fehlerwege: ungültige Grenzen und Quellen der Restorevorschau, das Rennen
beim exklusiven Anlegen eines Restoreanhangs, gescheitertes Wiederholen von
Befehlen und Zustandsabbildern sowie die Feldprüfung eines KI-Vorschlags.
Bestehende Verträge bleiben unverändert; nur künstliche Daten.
"""
import io
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import types
import unittest
from unittest import mock
import zipfile

SRC = Path(__file__).resolve().parents[2] / "src/glide"
sys.path.insert(0, str(SRC))
import backup_snapshot  # noqa: E402
import exchange_patch as ep  # noqa: E402
import restore_assets  # noqa: E402
from glide_shell import command_history as ch  # noqa: E402
from glide_shell.redo_history import RedoHistory  # noqa: E402


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="glide-abdeckung-")
        self.addCleanup(self._temp.cleanup)
        self.root = Path(self._temp.name)


def _validate(data, *, portable):
    return data.get("assets", ())


def _inspect(archive):
    return archive.getinfo("data.json"), [i.filename for i in archive.infolist() if i.filename != "data.json"]


def _member(archive, info, limit):
    with archive.open(info) as source:
        return source.read(limit + 1)


class BackupSnapshotGapTests(TempDirTestCase):
    def test_invalid_limits_are_rejected_before_opening(self):
        path = self.root / "fehlt.json"
        for limit in (-1, 1.0, True, None):
            with self.subTest(limit=limit), self.assertRaisesRegex(ValueError, "Ungültige Dateigröße"):
                backup_snapshot.regular_bytes(path, limit)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "FIFO nur unter POSIX")
    def test_fifo_is_not_a_regular_backup_source(self):
        fifo = self.root / "quelle.glidebackup"
        os.mkfifo(fifo)
        # O_NONBLOCK verhindert das Blockieren; fstat weist die Quelle ab.
        with self.assertRaisesRegex(ValueError, "keine reguläre Datei"):
            backup_snapshot.regular_bytes(fifo, 100)

    @unittest.skipUnless(os.path.isdir("/proc/self/fd"), "Dateideskriptoren nur über /proc zählbar")
    @unittest.expectedFailure
    def test_directory_source_is_rejected_without_descriptor_leak(self):
        """Befund 05.12.2026: Ordner scheitert in `os.fdopen` mit IsADirectoryError.

        Die S_ISREG-Prüfung wird nie erreicht, und der mit `os.open` geöffnete
        Deskriptor bleibt offen (Linux/Tk 8.6 gemessen). Erwartet sind
        ValueError und kein Deskriptorverlust; nach einer Korrektur in einer
        Produktionsrunde wird dieser Test unerwartet grün und ist zu entsperren.
        """
        before = len(os.listdir("/proc/self/fd"))
        try:
            with self.assertRaisesRegex(ValueError, "keine reguläre Datei"):
                backup_snapshot.regular_bytes(self.root, 100)
        finally:
            leaked = len(os.listdir("/proc/self/fd")) - before
        self.assertEqual(leaked, 0)

    def test_source_growing_while_read_is_rejected(self):
        path = self.root / "wachsend.json"
        path.write_bytes(b"x" * 20)
        small = types.SimpleNamespace(st_mode=stat.S_IFREG | 0o644, st_size=5)
        with mock.patch.object(backup_snapshot.os, "fstat", return_value=small):
            with self.assertRaisesRegex(ValueError, "beim Lesen zu groß"):
                backup_snapshot.regular_bytes(path, 10)

    def test_oversized_json_source_is_rejected(self):
        path = self.root / "gross.json"
        path.write_text(json.dumps({"lists": [], "fill": "x" * 50}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "JSON-Sicherungsquelle ist zu groß"):
            backup_snapshot.read(path, inspect_archive=_inspect, validate_data=_validate, read_member=_member,
                                 max_archive_bytes=10000, max_data_bytes=10)

    def snapshot(self, *, portable, referenced, archive_assets=(), members=None):
        content = b"{}"
        if portable:
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w") as archive:
                archive.writestr("data.json", "{}")
                for name, raw in (members or {}).items():
                    archive.writestr(name, raw)
            content = buffer.getvalue()
        return backup_snapshot.Snapshot(content, {}, portable, frozenset(referenced), frozenset(archive_assets))

    def test_capture_rejects_invalid_limits(self):
        snapshot = self.snapshot(portable=False, referenced={"attachments/a.png"})
        for kwargs, message in (({"max_member_bytes": -1, "max_total_bytes": 10}, "Größe eines"),
                                ({"max_member_bytes": 10, "max_total_bytes": "10"}, "Gesamtgröße")):
            with self.subTest(kwargs=kwargs), self.assertRaisesRegex(ValueError, message):
                snapshot.capture_assets({"attachments/a.png"}, **kwargs)

    def test_capture_rejects_referenced_asset_missing_from_archive(self):
        snapshot = self.snapshot(portable=True, referenced={"attachments/a.png"}, archive_assets=())
        with self.assertRaisesRegex(ValueError, "fehlt in der Sicherung"):
            snapshot.capture_assets({"attachments/a.png"}, max_member_bytes=10, max_total_bytes=10)

    def test_capture_rejects_member_whose_bytes_differ_from_directory(self):
        snapshot = self.snapshot(portable=True, referenced={"attachments/a.png"},
                                 archive_assets={"attachments/a.png"}, members={"attachments/a.png": b"PNG"})
        real_open = zipfile.ZipFile.open

        def short_read(archive, info, *args, **kwargs):
            source = real_open(archive, info, *args, **kwargs)
            source.read = lambda _size=-1: b"P"
            return source

        with mock.patch.object(zipfile.ZipFile, "open", short_read):
            with self.assertRaisesRegex(ValueError, "inkonsistent"):
                snapshot.capture_assets({"attachments/a.png"}, max_member_bytes=10, max_total_bytes=10)

    def test_frozen_assets_require_bytes_and_known_keys(self):
        with self.assertRaisesRegex(ValueError, "vollständige Bytes"):
            backup_snapshot.Assets({"attachments/a.png": bytearray(b"PNG")})
        assets = backup_snapshot.Assets({"attachments/a.png": b"PNG"})
        with self.assertRaisesRegex(ValueError, "nicht eingefroren"):
            with assets.open("attachments/b.png"):
                pass
        with assets.open("attachments/a.png") as source:
            self.assertEqual(source.read(), b"PNG")
        with self.assertRaises(TypeError):
            assets.payloads["attachments/c.png"] = b"neu"


def _attachment(identity="old", raw=b"PNG", **overrides):
    value = dict(id=identity, storage=f"attachments/{identity}.png", size=len(raw), name="Foto.png")
    value.update(overrides)
    return value


class RestoreAssetsGapTests(TempDirTestCase):
    def stage(self, attachments, **kwargs):
        kwargs.setdefault("max_bytes", 10)
        kwargs.setdefault("new_id", lambda: "neu")
        return restore_assets.stage(attachments, self.root, lambda _s: io.BytesIO(b"PNG"), **kwargs)

    def test_invalid_limit_is_rejected(self):
        for limit in (-1, 1.5, True):
            with self.subTest(limit=limit), self.assertRaisesRegex(ValueError, "Anhangsgrenze"):
                self.stage([_attachment()], max_bytes=limit)

    def test_attachment_ids_must_be_valid_and_unique(self):
        cases = ([_attachment("a"), _attachment("a")], [_attachment("a b")], [_attachment("x" * 65)],
                 ["kein Objekt"], [_attachment(""), ])
        for attachments in cases:
            with self.subTest(attachments=attachments), self.assertRaisesRegex(ValueError, "nicht eindeutig"):
                self.stage(attachments)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_invalid_size_and_non_canonical_path_create_nothing(self):
        for overrides, message in (({"size": -1}, "Sicherungsanhangsgröße"), ({"size": 11}, "Sicherungsanhangsgröße"),
                                   ({"size": "3"}, "Sicherungsanhangsgröße"),
                                   ({"storage": " attachments/old.png"}, "kanonischer"),
                                   ({"storage": "attachments/../old.png"}, "direkt im Ordner")):
            with self.subTest(overrides=overrides), self.assertRaisesRegex(ValueError, message):
                self.stage([_attachment(**overrides)])
            self.assertEqual(list(self.root.iterdir()), [])

    def test_file_appearing_between_scan_and_create_is_never_overwritten(self):
        ids = iter(("fremd", "eigen"))

        def competitor_id():
            identity = next(ids)
            if identity == "fremd":
                (self.root / "fremd.png").write_bytes(b"Fremd")
            return identity

        with self.stage([_attachment()], new_id=competitor_id) as result:
            self.assertEqual(result.metadata["old"]["storage"], "attachments/eigen.png")
            self.assertEqual((self.root / "fremd.png").read_bytes(), b"Fremd")
        # Ohne keep() entfernt cleanup nur die eigene Datei.
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), ["fremd.png"])

    def test_cleanup_tolerates_already_removed_file(self):
        with self.stage([_attachment()]) as result:
            (self.root / "neu.png").unlink()
        self.assertEqual(result.created[0][0].name, "neu.png")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_suffix_is_sanitised_and_missing_suffix_becomes_dat(self):
        ids = iter(("a1", "a2"))
        attachments = [_attachment("o1", name="Bild.p n?g"), _attachment("o2", name="ohne")]
        with self.stage(attachments, new_id=lambda: next(ids)) as result:
            self.assertEqual(result.metadata["o1"]["storage"], "attachments/a1.png")
            self.assertEqual(result.metadata["o2"]["storage"], "attachments/a2.dat")


class Counter(ch.Command):
    def __init__(self, box, fail_redo=False):
        self.box, self.fail_redo = box, fail_redo

    def execute(self):
        if self.fail_redo and self.box:
            raise OSError("Speichern gescheitert")
        self.box.append(1)

    def undo(self):
        self.box.pop()


class CommandHistoryGapTests(unittest.TestCase):
    def test_base_command_requires_host_implementation(self):
        command = ch.Command()
        for method in (command.execute, command.undo, command.redo):
            with self.subTest(method=method.__name__), self.assertRaises(NotImplementedError):
                method()

    def test_record_without_state_or_capture_is_an_error(self):
        with self.assertRaises(ValueError):
            ch.CommandHistory().record()

    def test_failed_command_redo_keeps_redo_step_and_undo_stack(self):
        box = []
        history = ch.CommandHistory(limit=5)
        command = Counter(box, fail_redo=True)
        history.execute(command)
        self.assertEqual(history.undo(), ch.DONE)
        box.append("Fremdzustand")  # macht execute() beim Wiederholen scheitern
        with self.assertRaises(OSError):
            history.redo_step()
        self.assertEqual(len(history), 0)
        self.assertTrue(history.can_redo())
        self.assertIs(history.redo.peek(), command)

    def test_memento_redo_success_and_failure(self):
        state = {"wert": 0}
        applied, rolled_back = [], []
        succeed = [True]

        def apply(snapshot):
            applied.append(snapshot)
            if succeed[0]:
                state.update(snapshot)
            return succeed[0]

        history = ch.CommandHistory(capture=lambda: dict(state), apply=apply, rollback=rolled_back.append, limit=2)
        for value in (1, 2, 3):
            history.record()
            state["wert"] = value
        self.assertEqual(len(history), 2)  # Höchstzahl gekürzt
        self.assertEqual(history.undo(), ch.DONE)
        self.assertEqual(state["wert"], 2)

        succeed[0] = False
        self.assertEqual(history.redo_step(), ch.FAILED)
        self.assertEqual(rolled_back, [{"wert": 2}])
        self.assertEqual(len(history), 1)
        self.assertTrue(history.can_redo())

        succeed[0] = True
        self.assertEqual(history.redo_step(), ch.DONE)
        self.assertEqual(state["wert"], 3)
        self.assertEqual(len(history), 2)
        self.assertFalse(history.can_redo())

    def test_saved_write_invalidates_redo(self):
        box = []
        history = ch.CommandHistory()
        history.execute(Counter(box))
        history.undo()
        self.assertTrue(history.can_redo())
        history.note_write()
        self.assertEqual(history.redo.writes, 1)
        self.assertFalse(history.can_redo())
        self.assertEqual(history.redo_step(), ch.EMPTY)

    def test_host_owned_stack_and_redo_are_read_on_every_call(self):
        owner = types.SimpleNamespace(stack=[], redo=RedoHistory(3))
        history = ch.CommandHistory(stack=lambda: owner.stack, redo=lambda: owner.redo)
        box = []
        history.execute(Counter(box))
        self.assertTrue(history.can_undo())
        owner.stack = []  # Host lädt einen anderen Bestand
        self.assertFalse(history.can_undo())
        self.assertEqual(history.undo(), ch.EMPTY)

    def test_redo_mark_without_entries_is_not_valid(self):
        redo = RedoHistory()
        self.assertFalse(redo._matches([]))
        self.assertIsNone(redo.peek())


class ExchangePatchGapTests(unittest.TestCase):
    def frame(self, changes):
        return {"format": ep.FORMAT, "format_version": ep.VERSION, "mode": "patch", "changes": changes}

    def test_too_many_changes_are_rejected(self):
        change = {"ref": "r", "base": "b", "set": {}}
        with self.assertRaisesRegex(ep.PatchError, "Höchstens"):
            ep.parse_patch(self.frame([change] * (ep.MAX_CHANGES + 1)))
        self.assertEqual(len(ep.parse_patch(self.frame([change] * ep.MAX_CHANGES))), ep.MAX_CHANGES)

    def test_field_validation_edges(self):
        accepted = [
            ("description", "", ""),
            ("due_time", None, None),
            ("due_time", "23:59", "23:59"),
            ("estimated_minutes", None, None),
            ("estimated_minutes", 10080, 10080),
            ("labels", [" b ", "a", "b"], ["a", "b"]),
        ]
        for field, value, expected in accepted:
            with self.subTest(field=field, value=value):
                self.assertEqual(ep.validate_value(field, value), expected)
        rejected = [("description", "x" * 20001), ("description", None), ("due_time", "24:00"),
                    ("due_time", "7:30"), ("estimated_minutes", 0), ("estimated_minutes", 10081),
                    ("estimated_minutes", True), ("estimated_minutes", 5.0), ("labels", ["", "a"]),
                    ("labels", "a"), ("unbekannt", 1)]
        for field, value in rejected:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                ep.validate_value(field, value)


    def test_impossible_calendar_dates_are_rejected(self):
        """Ungültige Kalenderdaten werden bei validate_value und check_patch abgewiesen; Bestand bleibt unverändert."""
        for field in ("due", "planned_date"):
            for value in ("2026-02-31", "2026-13-01", "2026-00-10", "2025-02-29"):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    ep.validate_value(field, value)
        item = {"id": "aufgabe-1", "title": "Prüfen", "due": "2026-02-28", "planned_date": "2026-02-28"}
        vorher = dict(item)
        basis = ep.checksum(ep.item_state(item, ()))
        for field in ("due", "planned_date"):
            vorschau = ep.check_patch(
                [{"ref": "r1", "base": basis, "set": {field: "2026-02-31"}}],
                lambda ref: (item, ()) if ref == "r1" else None,
            )
            self.assertEqual(len(vorschau), 1)
            self.assertEqual(vorschau[0]["status"], "invalid")
            self.assertEqual(vorschau[0]["values"], {})
            self.assertEqual(item, vorher)

if __name__ == "__main__":
    unittest.main()
