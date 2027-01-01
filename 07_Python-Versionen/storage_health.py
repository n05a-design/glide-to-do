# SPDX-License-Identifier: MPL-2.0
"""Größenbudget, Speicherzustand und geschütztes Lesen ohne Tk (WA-40/WA-47, M6)."""
from datetime import datetime
import errno
import json
import os
import shutil
import time
import i18n as glide_i18n

MAX_JSON_BYTES = 32 * 1024 * 1024
WARNING_RATIO = 0.8
LABELS = {"data": "Aufgaben", "settings": "Einstellungen", "templates": "Vorlagen",
          "backup": "Automatische Sicherung", "recovery": "Wiederanlauf",
          "diagnostics": "Lokale Diagnose"}


def label(kind):
    """Anzeigename eines Speicherbereichs in der aktiven Sprache; `LABELS` bleibt die deutsche Vorlage."""
    return glide_i18n.t(f"mod.storage_health.label.{kind}", LABELS.get(kind, kind))


class SizeLimitError(ValueError):
    """Eine Datei überschreitet das gemeinsame JSON-Budget."""


def size_text(size):
    return f"{size / (1024 * 1024):.1f} MiB".replace(".", ",")


def check_size(size, limit=MAX_JSON_BYTES):
    if size > limit:
        raise SizeLimitError(glide_i18n.t("mod.storage_health.check_size.the_json_file_is", 'Die JSON-Datei ist mit {size_text} größer als die unterstützten {size_text2}. Sie bleibt unverändert.', size_text=size_text(size), size_text2=size_text(limit)))


def json_size(text, newline=None):
    """Tatsächliche UTF-8-Größe einschließlich Textmodus-Zeilenenden."""
    newline = os.linesep if newline is None else newline
    return len(text.encode("utf-8")) + text.count("\n") * (len(newline) - 1)


def read_stream(stream, limit=MAX_JSON_BYTES):
    """Vorab prüfen, dann begrenzt lesen; auch Wachstum nach fstat abfangen."""
    check_size(os.fstat(stream.fileno()).st_size, limit)
    raw = stream.read(limit + 1)
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    check_size(len(raw), limit)
    return json.loads(raw.decode("utf-8-sig"))


def read_json(path, limit=MAX_JSON_BYTES):
    with open(path, "rb") as stream:
        return read_stream(stream, limit)


# Belegungen, die sich nach kurzer Zeit von selbst lösen können (Abgleich,
# Virenscanner, Netzlaufwerk). „Zugriff verweigert“ ist nur unter Windows eine
# solche Belegung, sonst ein fehlendes Leserecht.
TRANSIENT_ERRNOS = frozenset(getattr(errno, name) for name in
                             ("EAGAIN", "EBUSY", "EDEADLK", "EINTR", "ETIMEDOUT") if hasattr(errno, name))
READ_RETRY_SECONDS = 1.5


def is_transient(exc):
    return exc.errno in TRANSIENT_ERRNOS or (os.name == "nt" and isinstance(exc, PermissionError))


def patient(operation, seconds=None, *, clock=time.monotonic, sleep=time.sleep):
    """Wiederholt einen Lesevorgang, solange die Datei nur kurz belegt ist."""
    end, pause = clock() + (READ_RETRY_SECONDS if seconds is None else seconds), 0.02
    while True:
        try:
            return operation()
        except OSError as exc:
            if not is_transient(exc) or clock() >= end:
                raise
        sleep(pause)
        pause = min(0.2, pause * 2)


def copy_whole(source, target):
    """Kopie samt Zeitstempel, die erst vollständig unter ihrem Namen erscheint (M6.8).

    Abbruch oder volles Laufwerk hinterließen sonst eine halbe Sicherung, die
    wie eine gültige aussieht. Die Zwischendatei räumt der nächste Start auf.
    """
    temp = os.path.join(os.path.dirname(target), f".glide-json-{os.path.basename(target)}.tmp")
    try:
        # Rechte erst nach dem fsync übernehmen: Eine schreibgeschützte Quelle
        # machte sonst schon die Zwischendatei unbeschreibbar.
        with open(source, "rb") as original, open(temp, "wb") as copy:
            shutil.copyfileobj(original, copy)
            copy.flush()
            os.fsync(copy.fileno())
        shutil.copystat(source, temp)
        os.replace(temp, target)
    except OSError:
        try:
            os.remove(temp)
        except OSError:
            pass
        raise


def keep_copy(path, backup_dir, name, limit=MAX_JSON_BYTES):
    """Bytegleiche Kopie `<name>_<Zeit>.json`; OSError, wenn sie nicht gelingt, SizeLimitError über `limit`.

    Liegt derselbe Inhalt dort schon, genügt diese Kopie: Ein wiederholter
    Start mit derselben defekten Datei soll den Ordner nicht füllen.
    """
    with open(path, "rb") as source:
        check_size(os.fstat(source.fileno()).st_size, limit)
        raw = source.read(limit + 1)
    check_size(len(raw), limit)
    os.makedirs(backup_dir, exist_ok=True)
    for entry in sorted(os.listdir(backup_dir)):
        known = os.path.join(backup_dir, entry)
        if entry.startswith(name + "_") and entry.endswith(".json") and os.path.getsize(known) == len(raw):
            with open(known, "rb") as source:
                if source.read() == raw:
                    return known
    target = os.path.join(backup_dir, f"{name}_{datetime.now():%Y%m%d_%H%M%S_%f}.json")
    try:
        with open(target, "xb") as copy:
            copy.write(raw)
            copy.flush()
            os.fsync(copy.fileno())
    except OSError:
        try:
            os.remove(target)
        except OSError:
            pass
        raise
    return target


class Companion:
    """Ergebnis von `read_companion`: Wert, Sperrgrund oder Pfad der Defektkopie."""

    __slots__ = ("value", "blocked", "kept")

    def __init__(self, value=None, blocked=None, kept=None):
        self.value, self.blocked, self.kept = value, blocked, kept


def read_companion(path, backup_dir, name, accept, limit=MAX_JSON_BYTES):
    """Einstellungen oder Vorlagen lesen, ohne sie je still zu verlieren (M6.4).

    Fehlt die Datei, gilt die Vorgabe. Ist sie nicht lesbar oder zu groß, darf
    diese Sitzung sie nicht überschreiben (`blocked`). Ist ihr Inhalt defekt,
    entsteht zuerst eine bytegleiche Kopie (`kept`); ohne Kopie bleibt sie gesperrt.
    `accept` prüft und normalisiert den Inhalt; jeder Fehler darin gilt als Defekt.
    """
    try:
        raw = patient(lambda: read_json(path, limit))
    except FileNotFoundError:
        return Companion()
    except (OSError, SizeLimitError) as exc:
        return Companion(blocked=exc)
    except (ValueError, RecursionError):
        raw = None
    try:
        if isinstance(raw, (dict, list)):
            return Companion(accept(raw))
    except Exception:
        # Die Ursache liegt im Inhalt der Datei; sie bleibt als Kopie erhalten.
        pass
    try:
        return Companion(kept=keep_copy(path, backup_dir, name + "_unlesbar", limit))
    except (OSError, SizeLimitError) as exc:
        return Companion(blocked=exc)


def keep_before_replacing_templates(path, backup_dir, limit=MAX_JSON_BYTES):
    """Vor dem Schreiben der Vorlagen: Format 1 und defekte Dateien zuerst sichern."""
    if not os.path.isfile(path):
        return
    try:
        previous = patient(lambda: read_json(path, limit))
    except SizeLimitError:
        raise
    except (ValueError, RecursionError):
        keep_copy(path, backup_dir, "vorlagen_unlesbar", limit)
        return
    if not isinstance(previous, dict) or previous.get("format_version", 1) == 1:
        keep_copy(path, backup_dir, "vorlagen_vor_format2", limit)


class Health:
    """Fehler bleiben bis zum Erfolg desselben Speicherwegs sichtbar."""
    def __init__(self):
        self.failures = {}
        self.sizes = {}

    def fail(self, kind, detail):
        detail = str(detail)
        previous = self.failures.get(kind)
        count = previous[1] + 1 if previous and previous[0] == detail else 1
        self.failures[kind] = (detail, count)
        return previous is None or previous[0] != detail

    def success(self, kind, size=None):
        self.failures.pop(kind, None)
        if size is not None:
            self.sizes[kind] = max(0, int(size))

    def capacity_warning(self, limit=MAX_JSON_BYTES):
        # Konservative Frühwarnung: lokale, eingerückte JSON-Dateien zusammen.
        # Die tatsächliche Größe eines App-Backups wird beim Export geprüft.
        return sum(self.sizes.values()) >= limit * WARNING_RATIO

    def notice(self, limit=MAX_JSON_BYTES):
        if self.failures:
            return glide_i18n.t("mod.storage_health.notice.storage_problem_details", "Speicherproblem · Details")
        if self.capacity_warning(limit):
            return glide_i18n.t("mod.storage_health.notice.backup_reserve_details", "Sicherungsreserve · Details")
        return ""

    def report(self, limit=MAX_JSON_BYTES):
        lines = []
        for kind, (detail, count) in self.failures.items():
            attempts = glide_i18n.t("mod.storage_health.report.failed_attempt", "fehlgeschlagener Versuch") if count == 1 else glide_i18n.t("mod.storage_health.report.failed_attempts", "fehlgeschlagene Versuche")
            lines.append(f"{label(kind)}: {count} {attempts}\n{detail}")
        if not lines:
            lines.append(glide_i18n.t("mod.storage_health.report.no_open_storage_errors", "Keine offenen Speicherfehler."))
        lines.append(glide_i18n.t("mod.storage_health.report.size_of_the_local", "\nGröße der lokalen JSON-Dateien:"))
        for kind in ("data", "settings", "templates"):
            value = self.sizes.get(kind)
            lines.append(f"{label(kind)}: {size_text(value) if value is not None else glide_i18n.t("mod.storage_health.report.no_file_yet", 'noch keine Datei')}")
        total = sum(self.sizes.values())
        lines.append(glide_i18n.t("mod.storage_health.report.total_json_limit_per", 'Zusammen: {size_text} · JSON-Grenze je Datei: {size_text2}', size_text=size_text(total), size_text2=size_text(limit)))
        if self.capacity_warning(limit):
            lines.append(glide_i18n.t("mod.storage_health.report.the_local_json_files", "\nDie lokalen JSON-Dateien erreichen mindestens 80 % des Sicherungsbudgets. "
                         "Bitte ein vollständiges App-Backup prüfen. Dessen tatsächliche Größe "
                         "wird beim Export kontrolliert; die Summe hier ist eine Frühwarnung."))
        return "\n\n".join(lines)
