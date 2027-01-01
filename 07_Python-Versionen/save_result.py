# SPDX-License-Identifier: MPL-2.0
"""Expliziter Ausgang einer Speicherung, unabhängig von Tk und Dateisystem."""
from dataclasses import dataclass, replace
import i18n as glide_i18n
import storage_health as glide_storage
from schema_backups import SchemaBackups


@dataclass(frozen=True, slots=True)
class SaveResult:
    data_written: bool = False
    lock_verified: bool = False
    backup_checked: bool = False
    backup_warning: str | None = None
    history_updated: bool = False
    error: str | None = None
    followup_errors: tuple[str, ...] = ()
    settings_pending: bool = False
    settings_saved: bool | None = None

    @property
    def success(self):
        # Folgefehler können einen bereits geschriebenen Bestand nicht
        # ungeschehen machen. Alte Bool-Aufrufer dürfen ihn nicht zurückrollen.
        return self.data_written

    def __bool__(self):
        raise TypeError('SaveResult.success auswerten; save_items liefert weiterhin bool.')

    def with_followup_error(self, detail):
        return replace(self, followup_errors=self.followup_errors + (str(detail),))

    def finish_settings(self, saved):
        if not self.settings_pending:
            return self
        errors = self.followup_errors
        if saved is False:
            errors += (glide_i18n.t("mod.save_result.finish_settings.the_additional_settings_could", 'Die zusätzlichen Einstellungen konnten nicht gespeichert werden.'),)
        return replace(self, settings_pending=False, settings_saved=saved, followup_errors=errors)


def rollback(app, undo_depth, history_before, dirty_before):
    """Nimmt einen fehlgeschlagenen Speichervorgang im Arbeitsspeicher zurück; meldet, ob das gelang."""
    try:
        app.apply_snapshot(app.undo_stack.pop(undo_depth), save=False)
        app.history = history_before
        app.dirty = dirty_before
    except Exception as exc:  # die Rücknahme darf die Fehlermeldung nie verhindern
        try:
            app.log_error(f"Rücknahme nach Speicherfehler fehlgeschlagen: {exc!r}")
        except Exception:
            pass
        return False
    return True


COMPANION_NAMES = {"settings": "einstellungen", "templates": "vorlagen"}


def _write_guarded(app, kind, guard, path, backup_dir, payload, name):
    kept = guard.keep_foreign(path, backup_dir, name)
    guard.adopt(path, app.write_json_atomic(path, payload))
    if not kept:
        return
    notices = app._foreign_notices = getattr(app, "_foreign_notices", [])
    notices.append((kind, kept))
    if len(notices) == 1:  # Ein Abgleich trifft oft mehrere Dateien: eine Meldung für alle.
        app.after_scope().after(0, lambda: _show_foreign_notices(app))


def _show_foreign_notices(app):
    notices, app._foreign_notices = app._foreign_notices, []
    text = glide_i18n.t("mod.save_result.write_dataset.foreign_change",
                        "Ein anderes Programm oder Gerät hat Daten geändert, während Glide geöffnet war. "
                        "Glide hat den hier geöffneten Stand gespeichert. Der andere Stand liegt unverändert unter:\n{kept}",
                        kept="\n".join(f"{glide_storage.label(kind)}: {kept}" for kind, kept in notices))
    app.log_error(text)
    app.show_warning(glide_i18n.t("mod.save_result.write_dataset.title", "Anderer Stand gesichert"), text)


def write_dataset(app, path, backup_dir, payload):
    """Bestand atomar schreiben; einen inzwischen fremd geänderten Stand vorher sichern (M6.5)."""
    guard = getattr(app, "_schema_backup_guard", None)
    if guard is None:  # Wiederanlauf mit beanstandetem Original: nichts geladen, Vorsicherung besteht
        guard = app._schema_backup_guard = SchemaBackups()
    _write_guarded(app, "data", guard, path, backup_dir, payload, "liste")


def write_companion(app, kind, path, backup_dir, payload):
    """Dasselbe für Einstellungen und Vorlagen; gemerkt hat den geladenen Stand `load_companion`."""
    guard = app.__dict__.setdefault("_companion_guards", {}).setdefault(kind, SchemaBackups())
    _write_guarded(app, kind, guard, path, backup_dir, payload, COMPANION_NAMES[kind])


def _sentence(text):
    text = " ".join(str(text).split())
    return text if text.endswith((".", "!", "?")) else text + "."


def failure_cause(app, result):
    """Konkrete Ursache oder None: Sperrverlust, Sperrprüfung, Wächter oder Dateifehler stehen im Ergebnis."""
    if getattr(app, "_data_read_only", False):
        return app.read_only_notice()
    error = getattr(result, "error", None)
    return _sentence(error) if error else None


def failure_message(app, result, rolled_back):
    """Meldung nach fehlgeschlagenem Speichern. Die Wiederherstellung wird nur bei tatsächlichem Erfolg bestätigt."""
    parts = [glide_i18n.t("mod.save_result.failure.base", "Die Änderungen konnten nicht gespeichert werden.")]
    cause = failure_cause(app, result)
    if cause:
        parts.append(cause)
    if rolled_back:
        parts.append(glide_i18n.t("mod.save_result.failure.restored", "Der vorherige Datenstand wurde wiederhergestellt."))
        parts.append(glide_i18n.t("mod.save_result.failure.retry", "Bitte versuchen Sie es erneut."))
    else:
        parts.append(glide_i18n.t("mod.save_result.failure.not_restored",
                                  "Der vorherige Datenstand konnte nicht vollständig wiederhergestellt werden. "
                                  "Bitte Glide neu starten und den Bestand prüfen."))
    return " ".join(parts)
