# SPDX-License-Identifier: MPL-2.0
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2] / 'packaging/paket'))
from pathlib import Path
import tempfile
import unittest

from license_contract import macos_native_components, windows_native_components, pure_components, resource_components, validate_components


class LicenseContractTests(unittest.TestCase):
    def test_vendor_and_site_packages_never_inherit_python_license(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            options = dict(stage=root/'source', stdlib=root/'python',
                           site_packages=root/'python/site-packages', pyinstaller=root/'builder/PyInstaller')
            records = [('glide_app', str(root/'source/glide_app.py'), 'PYMODULE'),
                       ('json', str(root/'python/json/__init__.py'), 'PYMODULE'),
                       ('pypdf', str(root/'python/site-packages/pypdf/__init__.py'), 'PYMODULE'),
                       ('pypdf._reader', str(root/'python/site-packages/pypdf/_reader.py'), 'PYMODULE'),
                       ('tkinterdnd2', str(root/'source/vendor/tkinterdnd2/__init__.py'), 'PYMODULE')]
            self.assertEqual(pure_components(records, **options),
                             {'glide_app':['Glide'], 'json':['Python'], 'pypdf':['pypdf'],
                              'pypdf._reader':['pypdf'], 'tkinterdnd2':['tkinterdnd2']})
            for path in ('source/vendor/alien/__init__.py', 'python/site-packages/alien.py',
                         'source/untracked/nested.py', 'foreign/alien.py'):
                with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'belegte Herkunft'):
                    pure_components([('alien', str(root/path), 'PYMODULE')], **options)
            with self.assertRaisesRegex(ValueError, 'belegte Herkunft'):
                pure_components([('pypdf', str(root/'foreign/pypdf/__init__.py'), 'PYMODULE')], **options)

    def test_optional_pypdf_module_uses_its_separate_license_record(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            options = dict(stage=root/'source', stdlib=root/'python',
                           site_packages=root/'python/site-packages', pyinstaller=root/'builder/PyInstaller')
            records = [
                ('pypdf', str(root/'python/site-packages/pypdf/__init__.py'), 'PYMODULE'),
                ('pypdf._reader', str(root/'python/site-packages/pypdf/_reader.py'), 'PYMODULE'),
            ]
            self.assertEqual(pure_components(records, **options),
                             {'pypdf': ['pypdf'], 'pypdf._reader': ['pypdf']})
            with self.assertRaisesRegex(ValueError, 'belegte Herkunft'):
                pure_components([('pypdf', str(root/'foreign/pypdf.py'), 'PYMODULE')], **options)

    def test_shell_package_modules_are_glide_only_at_their_exact_place(self):
        """D95: `glide_shell` und genau eine Ebene darunter gehören zu Glide."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            options = dict(stage=root/'source', stdlib=root/'python',
                           site_packages=root/'python/site-packages', pyinstaller=root/'builder/PyInstaller')
            records = [('glide_shell', str(root/'source/glide_shell/__init__.py'), 'PYMODULE'),
                       ('glide_shell.window_lifetime', str(root/'source/glide_shell/window_lifetime.py'), 'PYMODULE')]
            self.assertEqual(pure_components(records, **options),
                             {'glide_shell': ['Glide'], 'glide_shell.window_lifetime': ['Glide']})
            for name, path in (('glide_shell.window_lifetime', 'source/elsewhere/window_lifetime.py'),
                               ('glide_shell.sub.deep', 'source/glide_shell/sub/deep.py'),
                               ('other_pkg.mod', 'source/other_pkg/mod.py')):
                with self.subTest(name=name, path=path), self.assertRaisesRegex(ValueError, 'belegte Herkunft'):
                    pure_components([(name, str(root/path), 'PYMODULE')], **options)

    def test_multiple_embedded_components_and_unknown_native_files(self):
        prefix = 'Contents/Frameworks/python3__dot__14/lib-dynload/'
        names = ['Contents/Frameworks/Tk', prefix+'_lzma.cpython-314-darwin.so',
                 prefix+'_decimal.cpython-314-darwin.so', prefix+'pyexpat.cpython-314-darwin.so']
        result = macos_native_components(names)
        self.assertEqual(result[names[0]], ['Tk', 'NanoSVG'])
        self.assertEqual(result[names[1]], ['Python', 'liblzma'])
        self.assertEqual(result[names[2]], ['Python', 'libmpdec'])
        self.assertEqual(result[names[3]], ['Python'])
        for path in ('Contents/Frameworks/libalien.dylib', prefix+'alien.cpython-314-darwin.so',
                     'Contents/Frameworks/../libssl.3.dylib'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                macos_native_components([path])

    def test_absent_embedded_license_and_duplicate_record_block_delivery(self):
        matrix = macos_native_components(['Contents/Frameworks/Tk'])
        tk = dict(name='Tk', version='9.0.3', source='official pin', files={'Tk-LICENSE':'digest'})
        with self.assertRaisesRegex(ValueError, 'NanoSVG'):
            validate_components(matrix, [tk])
        nano = dict(name='NanoSVG', version='pin', source='official pin', files={'NanoSVG-LICENSE':'digest'})
        self.assertEqual(set(validate_components(matrix, [tk, nano])), {'Tk', 'NanoSVG'})
        with self.assertRaisesRegex(ValueError, 'doppelter'):
            validate_components(matrix, [tk, nano, tk])


    def test_tcl_requires_its_embedded_arithmetic_and_regex_licenses(self):
        matrix = macos_native_components(['Contents/Frameworks/Tcl'])
        def record(name):
            return dict(name=name, version='Tcl 9.0.3 pin', source='official pinned source',
                        files={name+'-LICENSE':'digest'})
        with self.assertRaisesRegex(ValueError, 'Henry-Spencer-Regex.*libtommath'):
            validate_components(matrix, [record('Tcl')])
        complete = [record(name) for name in ('Tcl', 'libtommath', 'Henry-Spencer-Regex')]
        self.assertEqual(set(validate_components(matrix, complete)),
                         {'Tcl', 'libtommath', 'Henry-Spencer-Regex'})

    def test_timezone_resource_licenses_cannot_hide_behind_application_license(self):
        names = ['resources/timezones/iana-2026e.zip','resources/timezones/windowsZones.xml',
                 'resources/timezones/provenance.json']
        matrix = resource_components(names)
        self.assertEqual(matrix[names[0]],['IANA-Zeitzonen'])
        self.assertEqual(matrix[names[1]],['Unicode-CLDR'])
        self.assertEqual(matrix[names[2]],['IANA-Zeitzonen','Unicode-CLDR'])
        glide = dict(name='Glide', version='dev', source='LICENSE.md', files={'license':'digest'})
        with self.assertRaisesRegex(ValueError,'IANA-Zeitzonen.*Unicode-CLDR'):
            validate_components(matrix,[glide])

    def test_unknown_or_ambiguous_resources_block_the_build(self):
        self.assertEqual(resource_components(['resources/fonts/DejaVuSans.ttf']),
                         {'resources/fonts/DejaVuSans.ttf':['Glide-Schriften']})
        # Eigene KI-Auftragsvorlagen (FP-06); fehlten bis 24.10.2026 und brachen
        # den Paketbau 3.44.0 nach PyInstaller ab (GitHub #145/#146).
        self.assertEqual(resource_components(['resources/exchange_recipes.json']),
                         {'resources/exchange_recipes.json':['Glide']})
        self.assertEqual(resource_components(['resources/locales/de.json', 'resources/locales/en.json']),
                         {'resources/locales/de.json': ['Glide'], 'resources/locales/en.json': ['Glide']})
        for names in (['resources/unknown/image.png'],['resources/timezones/iana-2027a.zip'],
                      ['resources/exchange_recipes_extra.json'],
                      ['resources/../outside'],['resources/logo/icon.png','resources/logo/icon.png']):
            with self.subTest(names=names),self.assertRaises(ValueError):resource_components(names)

    def test_cpython_extensions_are_attributed_to_python_and_not_unknown_extensions(self):
        prefix = 'Contents/Frameworks/python3__dot__14/lib-dynload/'
        names = [prefix + module + '.cpython-314-darwin.so'
                 for module in ('_queue', '_hmac', '_multiprocessing', '_posixshmem', 'mmap')]
        self.assertEqual(macos_native_components(names), {name: ['Python'] for name in names})
        with self.assertRaisesRegex(ValueError,'belegte Lizenzzuordnung'):
            macos_native_components([names[0].replace('_queue','_unknown_queue')])

    def test_windows_tcl_external_arithmetic_and_runtime_have_separate_licenses(self):
        names = ['Glide.exe', '_internal/tcl90.dll', '_internal/tcl9tk90.dll',
                 '_internal/libtommath.dll', '_internal/libffi-8.dll', '_internal/VCRUNTIME140.dll',
                 '_internal/_ctypes.pyd', '_internal/_lzma.pyd', '_internal/_multiprocessing.pyd']
        matrix = windows_native_components(names)
        self.assertEqual(matrix['_internal/tcl90.dll'], ['Tcl', 'Henry-Spencer-Regex'])
        self.assertEqual(matrix['_internal/tcl9tk90.dll'], ['Tk', 'NanoSVG'])
        self.assertEqual(matrix['_internal/libtommath.dll'], ['libtommath'])
        self.assertEqual(matrix['_internal/libffi-8.dll'], ['libffi'])
        self.assertEqual(matrix['_internal/_lzma.pyd'], ['Python', 'liblzma'])
        self.assertEqual(matrix['_internal/_multiprocessing.pyd'], ['Python'])
        records = [dict(name=name,version='native pin',source='official source',files={'license':'digest'})
                   for name in {v for values in matrix.values() for v in values} - {'Microsoft-VC-Runtime'}]
        with self.assertRaisesRegex(ValueError, 'Microsoft-VC-Runtime'):
            validate_components(matrix, records)

    def test_windows_static_zlib_ng_cannot_inherit_only_the_python_license(self):
        matrix = windows_native_components(['_internal/python314.dll', '_internal/_decimal.pyd'])
        self.assertEqual(matrix['_internal/python314.dll'], ['Python', 'zlib-ng'])
        self.assertEqual(matrix['_internal/_decimal.pyd'], ['Python', 'libmpdec'])
        records = [dict(name=name, version='pin', source='original', files={'terms': 'digest'})
                   for name in ('Python', 'libmpdec')]
        with self.assertRaisesRegex(ValueError, 'zlib-ng'):
            validate_components(matrix, records)

    def test_windows_own_toolkit_needs_utf8proc_and_exact_native_names(self):
        matrix = windows_native_components(['_internal/tcl91.dll', '_internal/tcl9tk91.dll',
                                             '_internal/_tkinter.cp314-win_amd64.pyd'])
        self.assertIn('utf8proc', matrix['_internal/tcl91.dll'])
        self.assertEqual(matrix['_internal/tcl9tk91.dll'], ['Tk', 'NanoSVG'])
        self.assertEqual(matrix['_internal/_tkinter.cp314-win_amd64.pyd'], ['Python'])
        records = [dict(name=name, version='pin', source='original', files={'terms':'digest'})
                   for name in ('Tcl', 'Henry-Spencer-Regex', 'Tk', 'NanoSVG', 'Python')]
        with self.assertRaisesRegex(ValueError, 'utf8proc'):
            validate_components(matrix, records)
        with self.assertRaises(ValueError):
            windows_native_components(['_internal/_tkinter.cp315-win_amd64.pyd'])

    def test_windows_new_dlls_extensions_and_duplicate_names_refuse_the_build(self):
        for names in (['_internal/alien.dll'], ['_internal/_unknown.pyd'],
                      ['_internal/python315.dll'], ['_internal/../outside.dll'],
                      ['_internal/python314.dll', '_internal/PYTHON314.DLL'],
                      ['_internal/tcl86t.dll'], []):
            with self.subTest(names=names), self.assertRaises(ValueError):
                windows_native_components(names)


if __name__ == '__main__':
    unittest.main()
