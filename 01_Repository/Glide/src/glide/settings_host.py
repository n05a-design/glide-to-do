# SPDX-License-Identifier: MPL-2.0
"""Glide's SettingsDraft and Format-2 transaction, independent of Tk."""

import appearance
import i18n
from glide_shell.settings_registry import SettingsDraft
from settings_inventory import HOST_ACTIONS, build_registry


class SettingsHost:
    def __init__(self, app):
        self.app = app
        catalogs = {language: i18n.load_catalog(language) for language in ("de", "en")}
        self.registry = build_registry(app, catalogs, composite=True)
        saved = app.normalize_personal_settings(app.settings)
        self.draft = SettingsDraft(self.registry, {key: saved[key] for key in self.registry.keys() if key in saved})
        self.reconcile_design_pair()
        self.invalid_weekday = None

    def reconcile_design_pair(self):
        """Use the current design as the automatic pair when it has changed outside the dialog."""
        pair = self.draft.value("design_auto")
        design = self.draft.value("design")
        if pair and design not in pair.values():
            self.draft.set("design_auto", appearance.pair_for(design, self.app.DESIGNS))

    def list_ids(self):
        return {entry["id"] for entry in self.app.lists if entry.get("id")}

    def run_action(self, name):
        if name not in HOST_ACTIONS:
            raise KeyError(name)
        before = self.app.normalize_personal_settings(self.app.settings)
        confirmed = set()
        action = getattr(self.app, name)
        if name == "show_home_tiles_dialog":
            action(on_confirm=lambda: confirmed.add("show_home_stats"))
        else:
            action()
        after = self.app.normalize_personal_settings(self.app.settings)
        for key in self.registry.keys():
            if key in confirmed or before.get(key) != after.get(key):
                self.draft.accept_saved(key, after.get(key, self.registry.get(key).default))

    def set_number(self, key, raw):
        setting = self.registry.get(key)
        try:
            value = self.parse_minutes(raw, setting.maximum, ascii_only=key != "daily_goal")
        except ValueError:
            message = i18n.t(f"settings.error.{key.removesuffix('_minutes')}", maximum=setting.maximum)
            return self.draft.mark_invalid(key, message, raw=raw)
        return self.draft.set(key, 0 if value is None else value)

    @staticmethod
    def parse_minutes(raw, maximum, *, ascii_only=True):
        raw = raw.strip()
        if not raw:
            return None
        if not raw.isdecimal() or ascii_only and not raw.isascii():
            raise ValueError(raw)
        value = int(raw)
        if value > maximum:
            raise ValueError(raw)
        return value

    def set_weekdays(self, raw):
        key = "daily_capacity_by_weekday"
        values = []
        maximum = self.app.DAILY_CAPACITY_MAX
        self.invalid_weekday = None
        for index, value in enumerate(raw):
            try:
                values.append(self.parse_minutes(value, maximum))
            except ValueError:
                self.invalid_weekday = index
                day = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")[index]
                message = i18n.t("settings.error.weekday_capacity", maximum=maximum,
                                 weekday=i18n.t(f"settings.weekday.full.{day}"))
                self.draft.mark_invalid(key, message, raw=raw)
                return
        self.draft.set(key, values, raw=raw)

    def validate(self):
        draft = self.draft
        value = draft.value("startup_list_id")
        if draft.value("startup_view") == "list" and value not in self.list_ids():
            draft.mark_invalid("startup_list_id", i18n.t("settings.error.start_list"))
        elif "startup_list_id" in draft.errors:
            draft.set("startup_list_id", value)
        return next(iter(draft.errors), None)

    def persist(self, _values):
        app = self.app
        previous = app.settings
        previous_theme = app.theme_name
        changes = self.draft.changes()
        updated = {**previous, **changes}
        updated["start_on_home"] = updated.get("startup_view") == "home"
        if "show_home_stats" in changes and updated["show_home_stats"]:
            updated["home_tiles_hidden"] = [
                key for key in updated.get("home_tiles_hidden", ()) if key != "stats"]
        pair = updated.get("design_auto")
        design = updated.get("design", app.DESIGN_DEFAULT)
        if pair:
            design = appearance.resolve(pair, app.system_is_dark(), design)
        else:
            updated.pop("design_auto", None)
        app.settings = updated
        try:
            app.set_design(design, apply_now=False)
            if not app.save_settings():
                if getattr(app, "_data_read_only", False):
                    raise OSError(app.read_only_notice())
                detail, _count = app.storage_health().failures.get("settings", ("", 0))
                raise OSError(detail or i18n.t("ui.save_settings.settings_not_saved"))
        except Exception:
            app.settings = previous
            app.theme_name = previous_theme
            raise
