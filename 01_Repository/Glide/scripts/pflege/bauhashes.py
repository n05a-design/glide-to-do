# SPDX-License-Identifier: MPL-2.0
"""Bau-Pins erhalten und SHA-256 der nicht zurückgezogenen PyPI-Dateien erneuern."""
import json
import os
from pathlib import Path
import re
import ssl
import urllib.request


def _verified_ssl_context():
    context = ssl.create_default_context()
    paths = ssl.get_default_verify_paths()
    if os.environ.get("SSL_CERT_FILE") or os.environ.get("SSL_CERT_DIR"):
        return context
    if (paths.cafile and Path(paths.cafile).is_file()) or (paths.capath and Path(paths.capath).is_dir()):
        return context
    for candidate in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
        if Path(candidate).is_file():
            return ssl.create_default_context(cafile=candidate)
    try:
        import certifi
    except ImportError:
        return context
    cafile = Path(certifi.where())
    return ssl.create_default_context(cafile=str(cafile)) if cafile.is_file() else context


def main():
    root = Path(__file__).resolve().parents[2]
    context = _verified_ssl_context()
    for path in sorted((root / 'requirements').glob('build-*.txt')):
        pins = re.findall(r'^([A-Za-z0-9_.-]+)==([^\s]+)', path.read_text(), re.M)
        if not pins:
            raise ValueError('Keine festen Bauversionen in ' + path.name)
        lines = ['# Glide · feste Bauabhängigkeiten mit Original-SHA-256 von PyPI.',
                 '# Erneuern: python3 -B scripts/pflege/bauhashes.py', '--require-hashes']
        for name, version in pins:
            with urllib.request.urlopen(f'https://pypi.org/pypi/{name}/{version}/json',
                                        context=context, timeout=60) as response:
                data = json.load(response)
            hashes = sorted({entry['digests']['sha256'] for entry in data['urls']
                             if not entry.get('yanked')})
            if not hashes or any(not re.fullmatch('[0-9a-f]{64}', digest) for digest in hashes):
                raise ValueError('Keine gültigen Originalhashes für ' + name)
            lines.append(name + '==' + version + ' \\\n' + ' \\\n'.join(
                '    --hash=sha256:' + digest for digest in hashes))
        path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
        print(path.name + ': ' + str(len(pins)) + ' feste Versionen geprüft')


if __name__ == '__main__':
    main()
