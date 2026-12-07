# SPDX-License-Identifier: MPL-2.0
"""Abdeckungslücken der Persistenzwege ohne Tk (Messung 05.12.2026, main 287a3a14).

Ergänzt `test_data_lock`, `test_datensicherheit_05b`, `test_input_drafts` und
`test_schema_backups` um bisher nicht ausgeführte Fehler- und Plattformzweige:
Begleitdateien mit fremdem Inhalt, Verifikationsfehler beim atomaren
Schreiben, das O_EXCL-Rennen der Sperre, die Windows-Zweige der Sperre
(Prozessprobe über kernel32, `msvcrt.locking`) und den Windows-Zweig der
Dateisignatur. Bestehende Verträge bleiben unverändert; alle Daten sind
künstlich und liegen in temporären Ordnern.
"""
from datetime import datetime
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock

SRC = Path(__file__).resolve().parents[2] / "src/glide"
sys.path.insert(0, str(SRC))
import data_lock as dl  # noqa: E402
import data_safety  # noqa: E402
import local_json_store as store  # noqa: E402
import schema_backups  # noqa: E402

NOW = datetime(2026, 12, 5, 12, 0, tzinfo=datetime.now().astimezone().tzinfo)


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="glide-abdeckung-")
        self.addCleanup(self._temp.cleanup)
        self.root = Path(self._temp.name)

    def names(self):
        return sorted(os.listdir(self.root))


class LocalJsonStoreTests(TempDirTestCase):
    def write_raw(self, payload):
        path = self.root / "begleit.json"
        path.write_text(payload if isinstance(payload, str) else json.dumps(payload), encoding="utf-8")
        return path

    def test_oversized_file_is_set_aside(self):
        path = self.write_raw({"format": "f", "version": 1, "x": "y" * 100})
        state = store.read(path, "f", 1, max_bytes=10)
        self.assertIsNone(state.payload)
        self.assertIn("zu groß", state.problem)
        self.assertFalse(path.exists())
        self.assertTrue(any(name.startswith("begleit.json.unlesbar_") for name in self.names()))
        # Begleitdateien (quarantine=True) bleiben danach beschreibbar.
        self.assertTrue(state.writable)

    def test_foreign_format_and_invalid_versions_are_unreadable(self):
        cases = {
            "fremdes Format": [{"format": "anders", "version": 1}, ["liste"], '"text"'],
            "ungültige Version": [{"format": "f", "version": 0}, {"format": "f", "version": "1"},
                                  {"format": "f", "version": True}, {"format": "f"}],
        }
        for reason, payloads in cases.items():
            for payload in payloads:
                with self.subTest(payload=payload):
                    path = self.write_raw(payload)
                    state = store.read(path, "f", 1, quarantine=False)
                    self.assertIsNone(state.payload)
                    self.assertIn(reason, state.problem)
                    # Primärdaten: Datei bleibt liegen, Schreiben gesperrt.
                    self.assertTrue(path.exists())
                    self.assertFalse(state.writable)

    def test_newer_version_is_read_but_never_writable(self):
        path = self.write_raw({"format": "f", "version": 3, "wert": 1})
        state = store.read(path, "f", 2)
        self.assertEqual(state.payload["wert"], 1)
        self.assertEqual(state.problem, "newer")
        self.assertFalse(state.writable)

    def test_set_aside_failure_is_swallowed(self):
        path = self.write_raw("kein json")
        with mock.patch.object(store.os, "replace", side_effect=PermissionError("gesperrt")):
            state = store.read(path, "f", 1)
        self.assertIn("unreadable", state.problem)
        self.assertEqual(path.read_text(encoding="utf-8"), "kein json")

    def test_failed_verification_keeps_previous_file_and_removes_temporary(self):
        path = self.root / "begleit.json"
        store.write_atomic(path, {"format": "f", "version": 1, "stand": "alt"})
        real_load = json.load
        calls = []

        def load_differently(source):
            calls.append(source.name)
            return {"abweichend": True}

        with mock.patch.object(store.json, "load", side_effect=load_differently):
            with self.assertRaisesRegex(OSError, "unvollständig"):
                store.write_atomic(path, {"format": "f", "version": 1, "stand": "neu"})
        self.assertEqual(len(calls), 1)
        with open(path, encoding="utf-8") as source:
            self.assertEqual(real_load(source)["stand"], "alt")
        self.assertEqual(self.names(), ["begleit.json"])

    def test_write_creates_missing_directory(self):
        path = self.root / "neu" / "tief" / "begleit.json"
        store.write_atomic(path, {"format": "f", "version": 1})
        self.assertEqual(store.read(path, "f", 1).payload, {"format": "f", "version": 1})


class DataSafetyTests(TempDirTestCase):
    def test_scan_flat_filters_prefix_and_skips_directories(self):
        (self.root / "unterordner.json").mkdir()
        (self.root / "liste_a.json").write_bytes(b"12345")
        (self.root / "andere.json").write_bytes(b"1")
        info = data_safety.scan_flat(self.root, (".json",), prefix="liste_")
        self.assertEqual((info.count, info.bytes), (1, 5))
        self.assertIsNotNone(info.newest)

    def test_missing_paths_report_empty_values(self):
        missing = self.root / "fehlt"
        self.assertEqual(data_safety.scan_flat(missing), data_safety.FileInfo(0, 0, None))
        self.assertEqual(data_safety.file_info(missing), data_safety.FileInfo(0, 0, None))
        with mock.patch.object(data_safety.shutil, "disk_usage", side_effect=OSError("weg")):
            self.assertIsNone(data_safety.free_bytes(missing))

    def test_status_file_does_not_write_over_newer_version(self):
        path = self.root / data_safety.FILE_NAME
        newer = {"format": data_safety.FORMAT, "version": data_safety.VERSION + 1, "workspaces": {}}
        path.write_text(json.dumps(newer), encoding="utf-8")
        status = data_safety.StatusFile(path, self.root / "liste_speicher.json")
        self.assertFalse(status.record("integritaet", {"ok": True}))
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), newer)

    def test_human_bytes_edges(self):
        self.assertIsNone(data_safety.human_bytes(None))
        self.assertEqual(data_safety.human_bytes(0), "0 B")
        self.assertEqual(data_safety.human_bytes(1536), "1.5 KB")
        self.assertEqual(data_safety.human_bytes(5 * 1024 ** 4), "5.0 TB")
        # Über TB hinaus bleibt die Einheit TB.
        self.assertEqual(data_safety.human_bytes(2 * 1024 ** 5), "2048.0 TB")


class DataLockGapTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.path = self.root / "glide.lock"

    def record(self, token="t"):
        return dl.new_record("HIER", 4242, NOW.isoformat()) | {"token": token}

    def test_repr_names_kind_and_detail(self):
        self.assertIn("'defective'", repr(dl.LockState(dl.DEFECTIVE, detail="kaputt")))

    def test_host_name_prefers_computername_then_hostname(self):
        self.assertEqual(dl.host_name({"COMPUTERNAME": "WIN", "HOSTNAME": "nix"}), "WIN")
        self.assertEqual(dl.host_name({"HOSTNAME": "nix"}), "nix")
        self.assertEqual(dl.host_name({}), "unbekannt")

    def test_oversized_lock_is_defective(self):
        self.path.write_bytes(b" " * (dl.MAX_BYTES + 1))
        self.assertEqual(dl.read(self.path).kind, dl.DEFECTIVE)

    def test_exclusive_race_after_missing_hardlink_support_loses(self):
        """Zwischen `lexists` und `O_EXCL` legt ein zweiter Start die Sperre an."""
        real_open = os.open

        def competitor_first(path, flags, *args):
            if os.fspath(path) == os.fspath(self.path) and flags & os.O_EXCL:
                self.path.write_text(json.dumps(self.record("fremd")), encoding="utf-8")
            return real_open(path, flags, *args)

        with mock.patch.object(dl.os, "link", side_effect=NotImplementedError), \
                mock.patch.object(dl.os, "open", side_effect=competitor_first):
            self.assertFalse(dl.create_exclusive(self.path, self.record("eigen")))
        self.assertEqual(dl.read(self.path).record["token"], "fremd")
        self.assertEqual(self.names(), ["glide.lock"])

    def test_cleanup_failure_of_temporary_file_does_not_hide_success(self):
        with mock.patch.object(dl.os, "remove", side_effect=PermissionError("Virenscanner")):
            self.assertTrue(dl.create_exclusive(self.path, self.record("eigen")))
        self.assertEqual(dl.read(self.path).record["token"], "eigen")

    def test_permission_error_means_process_exists(self):
        with mock.patch.object(dl.sys, "platform", "linux"), \
                mock.patch.object(dl.os, "kill", side_effect=PermissionError):
            self.assertTrue(dl.process_alive(1))
        with mock.patch.object(dl.sys, "platform", "linux"), \
                mock.patch.object(dl.os, "kill", side_effect=ProcessLookupError):
            self.assertFalse(dl.process_alive(1))

    def test_classify_treats_invalid_pid_as_free(self):
        for pid in ("abc", None, -3):
            with self.subTest(pid=pid):
                record = self.record() | {"pid": pid}
                self.assertEqual(dl.classify(record, host="HIER", pid=1, now=NOW, max_age_seconds=60,
                                             alive=lambda _pid: True), dl.FREE)


class FakeKernel32:
    """Nachbildung der drei kernel32-Funktionen, die `process_alive` nutzt."""

    def __init__(self, handle=1, exit_code=259, query_ok=True):
        self.handle, self.exit_code, self.query_ok = handle, exit_code, query_ok
        self.closed = []
        self.OpenProcess = self._function(self._open)
        self.GetExitCodeProcess = self._function(self._query)
        self.CloseHandle = self._function(self.closed.append)

    @staticmethod
    def _function(implementation):
        return types.SimpleNamespace(__call__=implementation, argtypes=None, restype=None)

    def _open(self, access, inherit, pid):
        return self.handle

    def _query(self, handle, pointer):
        pointer._obj.value = self.exit_code
        return self.query_ok


def _callable_kernel(fake):
    # SimpleNamespace ist nicht aufrufbar; die Attribute bekommen echte Funktionen,
    # behalten aber `argtypes`/`restype`, die `process_alive` setzt.
    class Function:
        def __init__(self, implementation):
            self.implementation = implementation
            self.argtypes = self.restype = None

        def __call__(self, *args):
            return self.implementation(*args)

    fake.OpenProcess = Function(fake._open)
    fake.GetExitCodeProcess = Function(fake._query)
    fake.CloseHandle = Function(fake.closed.append)
    return fake


class DataLockWindowsTests(TempDirTestCase):
    """Windows-Zweige der Sperre nachgebildet; nativ prüft sie die Windows-Vollprüfung."""

    def alive(self, kernel, last_error=0):
        with mock.patch.object(dl.sys, "platform", "win32"), \
                mock.patch.object(dl.ctypes, "WinDLL", create=True, return_value=kernel), \
                mock.patch.object(dl.ctypes, "get_last_error", create=True, return_value=last_error):
            return dl.process_alive(4242)

    def test_running_process_stays_alive_and_handle_is_closed(self):
        kernel = _callable_kernel(FakeKernel32(handle=7, exit_code=259))
        self.assertTrue(self.alive(kernel))
        self.assertEqual(kernel.closed, [7])

    def test_finished_process_is_not_alive(self):
        kernel = _callable_kernel(FakeKernel32(handle=7, exit_code=0))
        self.assertFalse(self.alive(kernel))
        self.assertEqual(kernel.closed, [7])

    def test_failed_exit_code_query_counts_as_alive(self):
        kernel = _callable_kernel(FakeKernel32(handle=7, exit_code=0, query_ok=False))
        self.assertTrue(self.alive(kernel))

    def test_open_without_handle_depends_on_access_denied(self):
        kernel = _callable_kernel(FakeKernel32(handle=None))
        self.assertTrue(self.alive(kernel, last_error=5))
        self.assertFalse(self.alive(kernel, last_error=87))

    def test_acquisition_uses_msvcrt_locking_and_unlocks(self):
        calls = []
        fake = types.SimpleNamespace(LK_NBLCK=2, LK_UNLCK=0,
                                     locking=lambda fd, mode, size: calls.append((mode, size)))
        with mock.patch.object(dl.sys, "platform", "win32"), mock.patch.dict(sys.modules, {"msvcrt": fake}):
            with dl.acquisition(self.root / "glide.lock") as locked:
                self.assertTrue(locked)
        self.assertEqual(calls, [(2, 1), (0, 1)])

    def test_acquisition_reports_busy_lock_without_unlocking(self):
        calls = []

        def locking(fd, mode, size):
            calls.append(mode)
            if mode == 2:
                raise OSError(36, "Resource deadlock avoided")

        fake = types.SimpleNamespace(LK_NBLCK=2, LK_UNLCK=0, locking=locking)
        with mock.patch.object(dl.sys, "platform", "win32"), mock.patch.dict(sys.modules, {"msvcrt": fake}):
            with dl.acquisition(self.root / "glide.lock") as locked:
                self.assertFalse(locked)
        self.assertEqual(calls, [2])


class FileSignatureTests(unittest.TestCase):
    """Windows-Zweig der Formatsignatur: Erstellzeit statt der instabilen ctime."""

    def stat(self, **values):
        base = dict(st_dev=1, st_ino=2, st_size=3, st_mtime_ns=4, st_ctime_ns=5, st_birthtime_ns=6)
        base.update(values)
        return types.SimpleNamespace(**base)

    def test_windows_ignores_ctime_difference_between_stat_and_fstat(self):
        with mock.patch.object(schema_backups.os, "name", "nt"):
            path_view = schema_backups.file_signature(self.stat(st_ctime_ns=100))
            handle_view = schema_backups.file_signature(self.stat(st_ctime_ns=200))
        self.assertEqual(path_view, handle_view)
        self.assertEqual(path_view[-1], 6)

    def test_windows_without_birthtime_uses_none(self):
        value = types.SimpleNamespace(st_dev=1, st_ino=2, st_size=3, st_mtime_ns=4, st_ctime_ns=5)
        with mock.patch.object(schema_backups.os, "name", "nt"):
            self.assertIsNone(schema_backups.file_signature(value)[-1])

    def test_posix_keeps_ctime(self):
        with mock.patch.object(schema_backups.os, "name", "posix"):
            self.assertNotEqual(schema_backups.file_signature(self.stat(st_ctime_ns=100)),
                                schema_backups.file_signature(self.stat(st_ctime_ns=200)))


if __name__ == "__main__":
    unittest.main()
