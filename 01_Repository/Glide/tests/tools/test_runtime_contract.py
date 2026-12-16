# SPDX-License-Identifier: MPL-2.0
"""Bauziele, Header-ABI und echtes Linux-Backend ohne Compiler/GUI prüfen."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'packaging/runtime'))
from runtime_contract import (PINS, build_destination, export_identity, extension_command, python_pin, require_atk,
                              same_header)


class RuntimeContract(unittest.TestCase):
    def test_installed_header_may_differ_from_source_only_in_line_endings(self):
        source = b'#define PY_VERSION "3.14.7"\n#define PY_RELEASE_SERIAL 0\n'
        self.assertTrue(same_header(source, source))
        self.assertTrue(same_header(source.replace(b'\n', b'\r\n'), source))
        for installed in (b'#define PY_VERSION "3.14.8"\r\n#define PY_RELEASE_SERIAL 0\r\n',
                          source + b'#define EXTRA 1\n', source.replace(b'\n', b'\r')):
            with self.subTest(installed=installed):
                self.assertFalse(same_header(installed, source))

    def test_export_identity_retains_original_prefix_and_exact_source_pin(self):
        self.assertEqual(export_identity(b'git-', PINS['tcl']), ('git-'+PINS['tcl']+'\n').encode('ascii'))
        for prefix, pin in ((b'git-\n', PINS['tk']), (b'foreign-', PINS['tcl']),
                            (b'git-', 'main'), (b'git-', PINS['tcl']+'\n')):
            with self.subTest(prefix=prefix, pin=pin), self.assertRaises(ValueError):
                export_identity(prefix, pin)

    def test_header_patch_and_regular_abi_are_required(self):
        self.assertEqual(python_pin('3.14.5', '#define PY_VERSION "3.14.5"')[:8], '5607950e')
        for version, header, options in (
                ('3.14.5', '#define PY_VERSION "3.14.7"', {}),
                ('3.14.9', '#define PY_VERSION "3.14.9"', {}),
                ('3.14.5', '#define PY_VERSION "3.14.5"', {'free_threaded': True}),
                ('3.14.5', '#define PY_VERSION "3.14.5"', {'debug': True})):
            with self.subTest(version=version, options=options), self.assertRaises(ValueError):
                python_pin(version, header, **options)


    def test_cpython_31411_exact_source_pin(self):
        header = '#define PY_VERSION "3.14.11"'
        self.assertEqual(
            python_pin("3.14.11", header),
            "28de0e370c679378fe11ef1de8aecc6df1329e99"
        )
        with self.assertRaises(ValueError):
            python_pin("3.14.11", '#define PY_VERSION "3.14.5"')
        with self.assertRaises(ValueError):
            python_pin("3.14.11", header, debug=True)
        with self.assertRaises(ValueError):
            python_pin("3.14.11", header, free_threaded=True)

    def test_build_cannot_overlay_source_or_enter_sync_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'source'
            self.assertEqual(build_destination(root / 'build', [source]), (root / 'build').resolve())
            for target in (source, source / 'build', root, root / 'OneDrive-Test/build'):
                with self.subTest(target=target.name), self.assertRaises(ValueError):
                    build_destination(target, [source])

    def test_linux_stub_build_is_rejected(self):
        require_atk('DEFS = -DHAVE_ATK=1 -DHAVE_X11=1\n')
        for makefile in ('ATK_LIBS =\n', 'DEFS = -DHAVE_ATK=0', 'DEFS = -DHAVE_ATK=10'):
            with self.assertRaises(ValueError):
                require_atk(makefile)

    def test_linker_uses_own_libraries_and_windows_import_library(self):
        arguments = dict(include=Path('headers'), prefix=Path('runtime'), modules=Path('modules'), output=Path('_tkinter.so'))
        mac = extension_command('darwin', 'arm64', **arguments)
        self.assertIn(str(Path('runtime/lib/libtcl9.1.dylib')), mac)
        self.assertIn('-Wl,-rpath,' + str(Path('runtime/lib')), mac)
        linux = extension_command('linux', 'x86_64', **arguments)
        self.assertIn(str(Path('runtime/lib/libtcl9tk9.1.so')), linux)
        windows = extension_command('win32', 'x86_64', python_library=Path('python314.lib'), **arguments)
        self.assertIn(str(Path('runtime/lib/tcl9tk91.lib')), windows)
        self.assertIn(str(Path('runtime/lib/tommath.lib')), windows)
        self.assertIn('/DTCL_WITH_EXTERNAL_TOMMATH', windows)
        self.assertIn('python314.lib', windows)
        with self.assertRaises(ValueError):
            extension_command('win32', 'x86_64', **arguments)


if __name__ == '__main__':
    unittest.main()
