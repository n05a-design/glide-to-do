# SPDX-License-Identifier: MPL-2.0
"""WA-40/47: begrenztes Lesen und Zustände ohne Tk."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/glide"))
import storage_health as storage


class StorageHealthTests(unittest.TestCase):
    def test_encoded_size_includes_windows_line_endings(self):
        text = '{\n    "Größe": 1\n}'
        for newline in ("\n", "\r\n"):
            self.assertEqual(storage.json_size(text, newline),
                             len(text.replace("\n", newline).encode("utf-8")))

    def test_copy_appears_only_complete(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory) / "a.json", Path(directory) / "b" / "liste_backup_1.json"
            source.write_bytes(b"ganzer Stand")
            target.parent.mkdir()

            def half(_source, destination, *_):
                destination.write(b"ganz")
                self.assertFalse(target.exists())
                raise OSError("kein Platz")
            with patch.object(storage.shutil, "copyfileobj", side_effect=half), self.assertRaises(OSError):
                storage.copy_whole(source, target)
            self.assertEqual(list(target.parent.iterdir()), [])
            storage.copy_whole(source, target)
            self.assertEqual(target.read_bytes(), b"ganzer Stand")
            self.assertEqual([p.name for p in target.parent.iterdir()], [target.name])
            self.assertEqual(target.stat().st_mtime_ns, source.stat().st_mtime_ns)

    def test_copy_of_a_read_only_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory) / "liste.json", Path(directory) / "kopie.json"
            source.write_bytes(b"Stand")
            source.chmod(0o444)
            storage.copy_whole(source, target)
            self.assertEqual(target.read_bytes(), b"Stand")
            for path in (source, target):
                path.chmod(0o644)

    def test_kept_copy_respects_the_size_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            source, backups = Path(directory) / "liste.json", Path(directory) / "backups"
            source.write_bytes(b"x" * 11)
            with self.assertRaises(storage.SizeLimitError):
                storage.keep_copy(source, backups, "liste", 10)
            self.assertFalse(backups.exists())
            self.assertEqual(Path(storage.keep_copy(source, backups, "liste", 11)).read_bytes(), source.read_bytes())

    def test_json_boundary_and_unicode(self):
        raw = json.dumps({"text": "Größe"}, ensure_ascii=False).encode("utf-8")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            path.write_bytes(raw)
            self.assertEqual(storage.read_json(path, len(raw)), {"text": "Größe"})
            with self.assertRaises(storage.SizeLimitError):
                storage.read_json(path, len(raw) - 1)
            self.assertEqual(path.read_bytes(), raw)

    def test_oversized_file_is_not_read(self):
        stream = unittest.mock.Mock()
        with patch.object(storage.os, "fstat", return_value=unittest.mock.Mock(st_size=11)):
            with self.assertRaises(storage.SizeLimitError):
                storage.read_stream(stream, 10)
        stream.read.assert_not_called()

    def test_growth_after_stat_is_bounded(self):
        stream = io.BytesIO(b" " * 11)
        stream.fileno = lambda: 1
        with patch.object(storage.os, "fstat", return_value=unittest.mock.Mock(st_size=1)):
            with self.assertRaises(storage.SizeLimitError):
                storage.read_stream(stream, 10)
        self.assertEqual(stream.tell(), 11)

    def test_invalid_json_remains_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            path.write_bytes(b"{")
            with self.assertRaises(ValueError):
                storage.read_json(path)

    def test_failure_count_and_log_deduplication(self):
        health = storage.Health()
        self.assertTrue(health.fail("settings", "gesperrt"))
        self.assertFalse(health.fail("settings", "gesperrt"))
        self.assertEqual(health.failures["settings"], ("gesperrt", 2))
        self.assertTrue(health.fail("settings", "voll"))
        self.assertEqual(health.failures["settings"], ("voll", 1))

    def test_success_does_not_clear_other_failure(self):
        health = storage.Health()
        health.fail("data", "gesperrt")
        health.fail("backup", "nicht erreichbar")
        health.success("data", 15)
        self.assertEqual(set(health.failures), {"backup"})
        self.assertEqual(health.sizes["data"], 15)
        self.assertIn("Speicherproblem", health.notice())

    def test_warning_boundary_and_recovery(self):
        health = storage.Health()
        health.success("data", 79)
        self.assertFalse(health.capacity_warning(100))
        health.success("settings", 1)
        self.assertTrue(health.capacity_warning(100))
        self.assertIn("Sicherungsreserve", health.notice(100))
        self.assertIn("Frühwarnung", health.report(100))
        health.success("data", 10)
        self.assertEqual(health.notice(100), "")


class GeschuetztesLesen(unittest.TestCase):
    """M6.4: kurz belegte oder defekte Begleitdateien gehen nie still verloren."""

    def setUp(self):
        self.ordner = tempfile.TemporaryDirectory()
        self.addCleanup(self.ordner.cleanup)
        self.pfad = Path(self.ordner.name) / "settings.json"
        self.kopien = Path(self.ordner.name) / "backups"

    def lesen(self, accept=dict):
        return storage.read_companion(self.pfad, self.kopien, "einstellungen", accept)

    def test_kurze_belegung_wird_abgewartet_dauerhafte_nicht_ueberschrieben(self):
        self.pfad.write_text('{"a": 1}', encoding="utf-8")
        belegt = OSError(storage.errno.EBUSY, "belegt")
        with patch.object(storage, "read_json", side_effect=[belegt, belegt, {"a": 1}]):
            self.assertEqual(self.lesen().value, {"a": 1})
        with patch.object(storage, "read_json", side_effect=belegt), patch.object(storage, "READ_RETRY_SECONDS", 0):
            ergebnis = self.lesen()
        self.assertIs(ergebnis.blocked, belegt)
        self.assertIsNone(ergebnis.value)
        self.assertFalse(self.kopien.exists())

    def test_windows_zugriffssperre_gilt_als_kurz_sonst_als_fehlendes_recht(self):
        with patch.object(storage.os, "name", "nt"):
            self.assertTrue(storage.is_transient(PermissionError(13, "gesperrt")))
        with patch.object(storage.os, "name", "posix"):
            self.assertFalse(storage.is_transient(PermissionError(13, "kein Recht")))

    def test_warten_endet_an_der_frist(self):
        zeit, pausen = [0.0], []

        def schlafen(dauer):
            pausen.append(dauer)
            zeit[0] += dauer

        def belegt():
            raise OSError(storage.errno.EBUSY, "belegt")
        with self.assertRaises(OSError):
            storage.patient(belegt, 1, clock=lambda: zeit[0], sleep=schlafen)
        self.assertGreaterEqual(sum(pausen), 1)
        self.assertLess(sum(pausen), 1.3)

    def test_fehlende_datei_ist_kein_fehler(self):
        ergebnis = self.lesen()
        self.assertEqual((ergebnis.value, ergebnis.blocked, ergebnis.kept), (None, None, None))

    def test_defekter_inhalt_wird_einmal_bytegleich_gesichert(self):
        for raw in (b'{"a": ', b"\xff\xfe", b"17", b"null"):
            with self.subTest(raw=raw):
                self.pfad.write_bytes(raw)
                erste, zweite = self.lesen(), self.lesen()
                self.assertEqual(Path(erste.kept).read_bytes(), raw)
                self.assertEqual(erste.kept, zweite.kept)
                self.assertEqual(self.pfad.read_bytes(), raw)
        self.assertEqual(len(list(self.kopien.iterdir())), 4)

    def test_fehler_beim_uebernehmen_gilt_als_defekt(self):
        self.pfad.write_text('{"a": 1}', encoding="utf-8")
        self.assertTrue(self.lesen(lambda _wert: 1 / 0).kept)

    def test_ohne_kopie_bleibt_die_defekte_datei_gesperrt(self):
        self.pfad.write_bytes(b"{")
        self.kopien.write_text("kein Ordner", encoding="utf-8")
        ergebnis = self.lesen()
        self.assertIsInstance(ergebnis.blocked, OSError)
        self.assertIsNone(ergebnis.kept)

    def test_vorlagen_werden_vor_dem_ersetzen_gesichert(self):
        for raw, name in ((b"[]", "vorlagen_vor_format2_"), (b'{"templates": []}', "vorlagen_vor_format2_"),
                          (b"{", "vorlagen_unlesbar_")):
            with self.subTest(raw=raw):
                self.pfad.write_bytes(raw)
                storage.keep_before_replacing_templates(self.pfad, self.kopien)
                self.assertTrue([p for p in self.kopien.glob(name + "*.json") if p.read_bytes() == raw])
        anzahl = len(list(self.kopien.iterdir()))
        self.pfad.write_text('{"format_version": 2, "templates": []}', encoding="utf-8")
        storage.keep_before_replacing_templates(self.pfad, self.kopien)
        self.assertEqual(len(list(self.kopien.iterdir())), anzahl)


if __name__ == "__main__":
    unittest.main()
