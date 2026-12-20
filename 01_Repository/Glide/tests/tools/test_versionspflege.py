# SPDX-License-Identifier: MPL-2.0
"""Atomarer Versionsschreibweg und begrenzte Aufbewahrung ohne Git-Indexänderung."""
import ast
import re
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[2]


class Pflege(unittest.TestCase):
    def test_versionwechsel_regenerates_both_showcase_locales(self):
        source = (REPO / 'scripts/pflege/versionswechsel.py').read_text(encoding='utf-8')
        tree = ast.parse(source)
        commands = next(
            node.iter for node in tree.body
            if isinstance(node, ast.For)
            and isinstance(node.target, ast.Tuple)
            and [element.id for element in node.target.elts if isinstance(element, ast.Name)]
            == ['werkzeug', 'argumente']
        )
        invocations = [
            (ast.literal_eval(entry.elts[0]), ast.literal_eval(entry.elts[1]))
            for entry in commands.elts
            if isinstance(entry, ast.Tuple) and ast.literal_eval(entry.elts[0]) == 'showcase.py'
        ]
        self.assertIn(('showcase.py', []), invocations)
        self.assertIn(('showcase.py', ['--sprache', 'en']), invocations)

    def showcase_module(self):
        spec = importlib.util.spec_from_file_location('pflege_showcase_test', REPO / 'scripts/pflege/showcase_abgleich.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_showcase_replace_failure_preserves_delivery(self):
        mod = self.showcase_module()
        with tempfile.TemporaryDirectory(prefix='glide-showcase-copy-') as folder:
            source, target = Path(folder) / 'quelle', Path(folder) / 'lieferung'
            source.write_bytes(b'Neue Sicherung\x00\xff')
            target.write_bytes(b'Bisherige Sicherung')
            with patch.object(mod.os, 'replace', side_effect=OSError('Dateisperre')):
                with self.assertRaises(OSError):
                    mod.copy_atomic(source, target)
            self.assertEqual(target.read_bytes(), b'Bisherige Sicherung')
            self.assertEqual(set(Path(folder).iterdir()), {source, target})
            mod.copy_atomic(source, target)
            self.assertEqual(target.read_bytes(), source.read_bytes())

    def test_showcase_copy_failure_preserves_delivery(self):
        mod = self.showcase_module()
        with tempfile.TemporaryDirectory(prefix='glide-showcase-copy-') as folder:
            source, target = Path(folder) / 'quelle', Path(folder) / 'lieferung'
            source.write_bytes(b'Neue Sicherung')
            target.write_bytes(b'Bisherige Sicherung')
            def incomplete_copy(_source, temporary):
                Path(temporary).write_bytes(b'Unvollstaendig')
                raise OSError('Kopie unterbrochen')
            with patch.object(mod.shutil, 'copy2', side_effect=incomplete_copy):
                with self.assertRaises(OSError):
                    mod.copy_atomic(source, target)
            self.assertEqual(target.read_bytes(), b'Bisherige Sicherung')
            self.assertEqual(set(Path(folder).iterdir()), {source, target})

    def test_failed_atomic_replace_preserves_target(self):
        tree = ast.parse((REPO / 'scripts/pflege/versionswechsel.py').read_text('utf-8'))
        fn = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'schreibe')
        namespace = {'os': os, 'tempfile': tempfile}
        exec(compile(ast.Module(body=[fn], type_ignores=[]), '<Versionsschreibweg>', 'exec'), namespace)
        with tempfile.TemporaryDirectory(prefix='glide-version-test-') as folder:
            path = Path(folder) / 'app.pyw'
            path.write_bytes(b'Original\r\n')
            with patch.object(os, 'replace', side_effect=OSError('Schreibprobe')):
                with self.assertRaises(OSError):
                    namespace['schreibe'](path, 'Neu\n')
            self.assertEqual(path.read_bytes(), b'Original\r\n')
            self.assertEqual(list(Path(folder).iterdir()), [path])
            namespace['schreibe'](path, 'Neu\n')
            self.assertEqual(path.read_bytes(), b'Neu\n')

    def fortschreiben_namensraum(self):
        tree = ast.parse((REPO / 'scripts/pflege/versionswechsel.py').read_text('utf-8'))
        namen = {'HISTORISCH_MARKE', 'STANDPRAEFIX', 'INHALTSSTAND_DAMALS'}
        knoten = [n for n in tree.body if (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in namen for t in n.targets))
                  or (isinstance(n, ast.FunctionDef) and n.name == 'fortschreiben')]
        namespace = {'re': re}
        exec(compile(ast.Module(body=knoten, type_ignores=[]), '<Fortschreibung>', 'exec'), namespace)
        return namespace['fortschreiben']

    def test_versionwechsel_schreibt_nur_kopfzeilen_fort_und_schont_belege(self):
        f = self.fortschreiben_namensraum()
        kopf = 'Stand 12.12.2026 · Glide 1.3.1 · Aufgabenformat 27'
        self.assertEqual(f(kopf, '1.3.1', '1.4.0', '20.12.2026'), 'Stand 20.12.2026 · Glide 1.4.0 · Aufgabenformat 27')
        # Klasse C: alter Inhaltsstand hinter „Inhaltsstand damals“ bleibt, auch Datum und Versionen darin
        gemischt = 'Stand 12.12.2026 · Glide 1.3.1 · Inhaltsstand damals (12.12.2026): Glide 1.3.1, System V1.132.0'
        self.assertEqual(f(gemischt, '1.3.1', '1.4.0', '20.12.2026'),
                         'Stand 20.12.2026 · Glide 1.4.0 · Inhaltsstand damals (12.12.2026): Glide 1.3.1, System V1.132.0')
        # Klasse B: Belege mit Marke nie anfassen
        beleg = 'Stand 18.12.2026 · Glide 1.3.1 · Glide-System V1.139.0 <!-- historisch -->'
        self.assertEqual(f(beleg, '1.3.1', '1.4.0', '20.12.2026'), beleg)
        # Eine Zeile ohne Standkopf oder ohne alte Version wird nicht geraten
        self.assertEqual(f('Status as of 18.12.2026 · Glide 1.3.1 · Task format 27', '1.3.1', '1.4.0', '20.12.2026'),
                         'Status as of 20.12.2026 · Glide 1.4.0 · Task format 27')
        # ohne alte Version im fortschreibbaren Teil wird nichts geraten
        for zeile in ('**Stand 05.12.2026: umgesetzt** als Commit',
                      'Stand 12.12.2026 · Inhaltsstand damals (12.12.2026): Glide 1.3.1'):
            self.assertEqual(f(zeile, '1.3.1', '1.4.0', '20.12.2026'), zeile)

    def test_versionswechsel_schreibt_nur_r1_und_r2_befunde_um(self):
        source = (REPO / 'scripts/pflege/versionswechsel.py').read_text(encoding='utf-8')
        self.assertIn('(R[12]\\)$', source)
        self.assertNotIn('text[nummer - 1].replace(ALT, NEU)', source)

    def retention_module(self):
        spec = importlib.util.spec_from_file_location('pflege_retention_test', REPO / 'scripts/pflege/ablage_kuerzen.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_explicit_working_file_mode_never_calls_git(self):
        mod = self.retention_module()
        with tempfile.TemporaryDirectory(prefix='glide-retention-test-') as folder:
            root = Path(folder)
            path = root / 'alt' / 'beleg.json'
            path.parent.mkdir()
            path.write_text('{}', encoding='utf-8')
            with patch.object(mod.ablagegroesse, 'ABLAGE', root), patch.object(
                    mod, 'kandidaten', return_value=['alt/beleg.json']), patch.object(
                    sys, 'argv', ['ablage_kuerzen', '--ohne-git-index']), patch.object(
                    mod.subprocess, 'run', side_effect=AssertionError('Git-Index verändert')):
                self.assertEqual(mod.main(), 0)
            self.assertFalse(path.exists())

    def test_preview_keeps_files_and_never_calls_git(self):
        mod = self.retention_module()
        with patch.object(mod, 'kandidaten', return_value=['alt/beleg.json']), patch.object(
                sys, 'argv', ['ablage_kuerzen', '--anzeigen', '--ohne-git-index']), patch.object(
                mod.subprocess, 'run', side_effect=AssertionError('Git-Index verändert')):
            self.assertEqual(mod.main(), 0)

    def test_working_file_mode_rejects_path_outside_root(self):
        mod = self.retention_module()
        with tempfile.TemporaryDirectory(prefix='glide-retention-grenze-') as folder:
            root = Path(folder) / 'wurzel'
            root.mkdir()
            protected = Path(folder) / 'fremd.json'
            protected.write_text('{}', encoding='utf-8')
            with patch.object(mod.ablagegroesse, 'ABLAGE', root), patch.object(
                    mod, 'kandidaten', return_value=['../fremd.json']), patch.object(
                    sys, 'argv', ['ablage_kuerzen', '--ohne-git-index']):
                with self.assertRaises(ValueError):
                    mod.main()
            self.assertTrue(protected.exists())


if __name__ == '__main__':
    unittest.main()
