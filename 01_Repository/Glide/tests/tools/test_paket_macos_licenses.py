# SPDX-License-Identifier: MPL-2.0
"""Portabler Aufruf und Bindung der Originalbelege an die Baulaufzeit."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[2] / 'packaging/paket'
sys.path.insert(0, str(TOOLS))
import lizenzen_vorbereiten_macos as licenses


class MacLicenseTests(unittest.TestCase):
    def test_historical_glide_licenses_are_not_copied_to_new_package(self):
        with tempfile.TemporaryDirectory() as folder:
            basis = Path(folder) / 'basis'
            destination = Path(folder) / 'package'
            basis.mkdir()
            destination.mkdir()
            (basis / 'old-font-license.txt').write_text('old Glide license')
            (basis / 'openssl-license.txt').write_text('pinned dependency license')
            document = {'components': [
                {'name': 'Glide', 'files': {'old-font-license.txt': 'old'}},
                {'name': 'OpenSSL', 'files': {'openssl-license.txt': 'external'}},
            ]}

            self.assertEqual([record['name'] for record in licenses.external_components(document)], ['OpenSSL'])
            licenses.copy_external_licenses(document, basis, destination)

            self.assertFalse((destination / 'old-font-license.txt').exists())
            self.assertEqual((destination / 'openssl-license.txt').read_text(), 'pinned dependency license')

    def test_repository_basis_preserves_original_license_bytes(self):
        basis = TOOLS / 'lizenzen/macos'
        document = json.loads((basis / 'manifest.json').read_text(encoding='utf-8'))
        components = {record['name']: record for record in document['components']}
        versions = {name: components[label]['version'] for name, label in licenses.BUILD.items()}
        self.assertEqual(len(licenses.verified_basis(basis, document['runtime'], versions)['components']),
                         len(document['components']))

    def test_cli_is_available_without_private_context_or_build_dependencies(self):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run([sys.executable, '-B', str(TOOLS / 'lizenzen_vorbereiten_macos.py'), '--help'],
                                    cwd=folder, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('--basis', result.stdout)

    def test_changed_runtime_and_tampered_original_license_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            basis = Path(folder)
            text = basis / 'Original.txt'
            text.write_bytes(b'Originaler Lizenzbeleg\n')
            runtime = {'python': '3.14.5'}
            versions = {name: 'pin' for name in licenses.BUILD}
            components = [dict(name=label, version='pin', source='gepruefte Quelle',
                               files={'Original.txt': hashlib.sha256(text.read_bytes()).hexdigest()})
                          for label in licenses.BUILD.values()]
            (basis / 'manifest.json').write_text(json.dumps(dict(runtime=runtime, components=components)))
            result = licenses.verified_basis(basis, runtime, versions)
            result['components'].clear()
            self.assertEqual(len(licenses.verified_basis(basis, runtime, versions)['components']), len(components))
            with self.assertRaisesRegex(ValueError, 'Baulaufzeit'):
                licenses.verified_basis(basis, {'python': '3.14.6'}, versions)
            changed = copy.deepcopy(versions)
            changed['pyinstaller'] = 'anderer Pin'
            with self.assertRaisesRegex(ValueError, 'Bauabhängigkeit'):
                licenses.verified_basis(basis, runtime, changed)
            text.write_bytes(b'Veraendert\n')
            with self.assertRaisesRegex(ValueError, 'Lizenzbeleg'):
                licenses.verified_basis(basis, runtime, versions)

    def test_repository_basis_matches_build_macos_requirements(self):
        basis = TOOLS / 'lizenzen/macos'
        document = json.loads((basis / 'manifest.json').read_text(encoding='utf-8'))
        components = {record['name']: record for record in document['components']}
        req_file = Path(__file__).resolve().parents[2] / 'requirements/build-macos.txt'
        pinned = {}
        for line in req_file.read_text(encoding='utf-8').splitlines():
            line = line.strip().rstrip('\\').strip()
            if '==' in line and not line.startswith('#'):
                pkg, ver = line.split('==', 1)
                pinned[pkg.strip().lower()] = ver.strip()
        for distribution, label in licenses.BUILD.items():
            self.assertIn(distribution, pinned, f'{distribution} missing in build-macos.txt')
            self.assertEqual(components[label]['version'], pinned[distribution],
                             f'manifest.json {label} version mismatch with build-macos.txt')

    @staticmethod
    def _parse_pinned(req_file):
        pinned = {}
        for line in req_file.read_text(encoding='utf-8').splitlines():
            line = line.strip().rstrip('\\').strip()
            if '==' in line and not line.startswith('#'):
                pkg, ver = line.split('==', 1)
                pinned[pkg.strip().lower()] = ver.strip()
        return pinned

    def test_windows_build_pins_and_cross_platform_parity(self):
        req_dir = Path(__file__).resolve().parents[2] / 'requirements'
        mac_pinned = self._parse_pinned(req_dir / 'build-macos.txt')
        win_pinned = self._parse_pinned(req_dir / 'build-windows.txt')
        win_script = (TOOLS / 'lizenzen_vorbereiten_windows.py').read_text(encoding='utf-8')
        # Check Windows BUILD packages and PIN constant
        for pkg in ('pyinstaller', 'pyinstaller-hooks-contrib', 'altgraph', 'packaging',
                    'setuptools', 'pefile', 'pywin32-ctypes', 'pypdf'):
            self.assertIn(pkg, win_pinned, f'{pkg} missing in build-windows.txt')
        self.assertIn(f'PIN = "{win_pinned["pyinstaller"]}"', win_script)
        # Shared build dependencies must stay aligned across macOS and Windows
        for shared in ('pyinstaller', 'pyinstaller-hooks-contrib', 'altgraph', 'packaging', 'setuptools', 'pypdf'):
            self.assertEqual(mac_pinned[shared], win_pinned[shared],
                             f'Version mismatch for {shared} between build-macos.txt and build-windows.txt')
        # Jede auf beiden Plattformen gepinnte Bauabhängigkeit hat dieselbe Version und dieselben Hashes;
        # die Liste wird aus den Requirements abgeleitet und nicht von Hand ergänzt.
        pins = {}
        for platform in ('macos', 'windows'):
            text = (req_dir / f'build-{platform}.txt').read_text(encoding='utf-8')
            self.assertIn('--require-hashes', text)
            table, current = {}, None
            for line in text.splitlines():
                line = line.strip().rstrip('\\').strip()
                if '==' in line and not line.startswith('#'):
                    current = line.split('==')[0].lower()
                    table[current] = (line.split('==')[1], set())
                elif line.startswith('--hash=sha256:') and current:
                    table[current][1].add(line.split(':', 1)[1])
            for name, (version, hashes) in table.items():
                self.assertTrue(hashes, f'{name}=={version} ohne Hash in build-{platform}.txt')
            pins[platform] = table
        for name in sorted(set(pins['macos']) & set(pins['windows'])):
            self.assertEqual(pins['macos'][name], pins['windows'][name],
                             f'{name}: gemeinsamer Pin oder Hashsatz weicht zwischen den Plattformen ab')


if __name__ == '__main__':
    unittest.main()
