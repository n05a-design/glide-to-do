# SPDX-License-Identifier: MPL-2.0
"""Bytegenaue Formatsicherungen und Schutz fremder Dateistände, ohne Tk."""
from datetime import datetime
import hashlib
import os
import shutil
from storage_health import check_size, keep_copy, read_stream


def file_signature(stat):
    # Unter Windows liefern stat und fstat in Python 3.12 unterschiedliche
    # ctime-Werte nach Überschreiben: Erstellzeit bzw. Änderungszeit.
    # Die explizite Erstellzeit ist dort konsistent; POSIX behält die ctime.
    changed = getattr(stat, 'st_birthtime_ns', None) if os.name == 'nt' else stat.st_ctime_ns
    return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, changed)


class SchemaBackups:
    """Merkt Format und Dateistand; Änderungen invalidieren den Formatcache."""

    def __init__(self):
        self._key = None
        self._version = None
        self._adopted = None

    @staticmethod
    def _file_key(path, stat):
        check_size(stat.st_size)
        signature = file_signature(stat)
        if os.name == 'nt':
            # Gleich große Überschreibungen innerhalb eines Windows-Ticks
            # können identische Metadaten haben, auch native ChangeTime.
            # Der vollständige Inhalt erkennt Formatwerte an jeder Position.
            # Der JSON-Parse bleibt bei unverändertem Inhalt zwischengespeichert.
            with open(path, 'rb') as source:
                signature += (hashlib.file_digest(source, 'sha256').digest(),)
        return os.path.abspath(path), signature

    def observe(self, path, payload, stat):
        """Der Ladeweg hat den Inhalt schon gelesen: keinen zweiten JSON-Parse machen."""
        self._key = self._file_key(path, stat)
        self._version = payload.get('version', 0) if isinstance(payload, dict) else 0

    def version(self, path):
        key = self._file_key(path, os.stat(path))
        if self._key != key:
            with open(path, 'r', encoding='utf-8') as source:
                payload = read_stream(source)
                self.observe(path, payload, os.fstat(source.fileno()))
        return self._version

    def ensure(self, path, backup_dir, target):
        """Ohne erfolgreiche Kopie muss der Aufrufer das Überschreiben abbrechen."""
        if not os.path.isfile(path):
            return None
        version = self.version(path)
        valid = isinstance(version, int) if target == 12 else type(version) is int
        if valid and version >= target:
            return None
        os.makedirs(backup_dir, exist_ok=True)
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        destination = os.path.join(backup_dir, f'liste_vor_format{target}_{stamp}.json')
        shutil.copy2(path, destination)
        return destination

    def adopt(self, path, digest=None):
        """Diesen Inhalt (SHA-256) hat Glide selbst gelesen oder geschrieben (M6.5); "" heißt: Datei fehlt."""
        if digest is None:
            try:
                with open(path, 'rb') as source:
                    digest = hashlib.file_digest(source, 'sha256').hexdigest()
            except FileNotFoundError:
                digest = ''
        self._adopted = os.path.abspath(path), digest

    def keep_foreign(self, path, backup_dir, name='liste'):
        """Kopie eines Standes, den ein anderes Programm seither geschrieben hat, sonst None.

        Der Inhalt entscheidet, nicht der Zeitstempel: Ein Abgleich, der dieselben
        Bytes erneut schreibt, ist keine Änderung. Ist der Sicherungsordner nicht
        nutzbar, entsteht die Kopie neben der Datei. Gelingt keine, bricht OSError
        das Überschreiben ab.
        """
        if self._adopted is None or self._adopted[0] != os.path.abspath(path):
            return None
        try:
            with open(path, 'rb') as source:
                if hashlib.file_digest(source, 'sha256').hexdigest() == self._adopted[1]:
                    return None
        except FileNotFoundError:
            return None
        try:
            return keep_copy(path, backup_dir, name + '_fremdaenderung')
        except OSError:
            return keep_copy(path, os.path.dirname(os.path.abspath(path)), name + '_fremdaenderung')
