# SPDX-License-Identifier: MPL-2.0
"""Glide host inventory and registry definitions for D114."""

from dataclasses import dataclass

import appearance
import backdrop
import i18n
import sidebar_policy
from glide_shell.settings_registry import Setting, SettingsCard, SettingsRegistry, standard_categories
from interaction_policy import HINTS_SETTING, LEGACY_HINTS_SETTING


@dataclass(frozen=True)
class DialogField:
    key: str
    current_category: str
    category: str
    label_key: str
    kind: str = "bool"
    renderer: str = ""


DIALOG_FIELDS = (
    DialogField("startup_view", "general", "general", "settings.start_view", "choice"),
    DialogField("startup_list_id", "general", "general", "settings.start_list", "str", "startup_list"),
    DialogField("week_start", "general", "general", "settings.week_start", "choice"),
    DialogField("profile_name", "profile", "general", "settings.profile_name", "str"),
    DialogField("profile_logo", "profile", "general", "settings.profile_logo", "str"),
    DialogField("accent_color", "profile", "appearance", "settings.accent_color", "choice"),
    DialogField("show_home_stats", "home", "app", "settings.show_home_stats"),
    DialogField("show_moon_phase", "home", "app", "settings.show_moon"),
    DialogField("show_yearly_stats", "home", "app", "settings.show_yearly"),
    DialogField("show_seconds", "home", "app", "settings.show_seconds"),
    DialogField("design", "appearance", "appearance", "settings.design", "choice", "design"),
    DialogField("design_auto", "appearance", "appearance", "settings.auto_light_dark", "dict", "design"),
    DialogField("background_color", "appearance", "appearance", "settings.background_color", "choice"),
    DialogField("backdrops", "appearance", "appearance", "settings.backdrop", "dict", "design"),
    DialogField("ui_font_size", "appearance", "appearance", "settings.font_size", "choice"),
    DialogField("ui_font_family", "appearance", "appearance", "settings.font_style", "str", "font_family"),
    DialogField("ui_font_weight", "appearance", "appearance", "settings.font_weight", "choice"),
    DialogField("sidebar_sections_visible", "navigation", "interaction", "settings.sidebar_sections", "dict", "sidebar_sections"),
    DialogField("sidebar_section_order", "navigation", "interaction", "settings.sidebar_sections", "list", "sidebar_sections"),
    DialogField("sidebar_open_targets", "navigation", "interaction", "settings.sidebar_sections", "dict", "sidebar_sections"),
    DialogField("action_feedback", "tasks", "interaction", "settings.feedback_when", "choice"),
    DialogField("animations_enabled", "tasks", "interaction", "settings.animations"),
    DialogField(HINTS_SETTING, "tasks", "interaction", "settings.hints"),
    DialogField("history_enabled", "tasks", "data", "settings.history"),
    DialogField("daily_goal", "planning", "app", "settings.daily_goal", "int"),
    DialogField("daily_capacity_minutes", "planning", "app", "settings.daily_capacity", "int"),
    DialogField("daily_capacity_by_weekday", "planning", "app", "settings.weekday_capacity", "list", "weekday_capacity"),
    DialogField("calendar_buffer_minutes", "planning", "app", "settings.calendar_buffer", "int"),
    DialogField("reminder_attention", "notifications", "interaction", "settings.reminder_attention"),
    DialogField("system_notifications", "notifications", "interaction", "settings.system_notifications"),
    DialogField("language", "language", "general", "settings.language", "choice"),
)

# Current dialog writes through set_design and submit. Keep the compatibility
# values on disk, but expose a single control for each underlying preference.
DIALOG_MIRRORS = {
    "start_on_home": "startup_view",
    "theme": "design",
    "color_mode": "design",
    "glass_mode": "design",
}

# The key tuple names preferences owned by the action. Actions can also write
# incidental state (daily_hint_state) or operate outside settings.json.
HOST_ACTIONS = {
    "show_home_tiles_dialog": (
        "home", "app", "settings.configure_home",
        ("home_tile_order", "home_tiles_hidden", "home_columns", "home_calendar_mode",
         "home_density", "home_tile_span"),
    ),
    "show_daily_hint_settings": ("planning", "app", "settings.daily_hints", ("daily_hints",)),
    "show_busy_calendar_dialog": ("planning", "app", "settings.busy_calendar", ("busy_calendar",)),
    "test_system_notification": ("notifications", "interaction", "settings.test_system_notification", ()),
    "show_data_folder_dialog": ("data", "data", "settings.change_data_folder", ()),
    "use_default_data_folder": ("data", "data", "settings.use_default_data_folder", ()),
    "open_data_folder": ("data", "data", "settings.open_data_folder", ()),
}
ACTION_FIELDS = tuple(key for _, _, _, keys in HOST_ACTIONS.values() for key in keys)

EXTERNAL_FIELDS = (
    "drawing_tools", "exchange_recipes", "filter_mode", "focus_minutes", "gallery_tile_size",
    "home_filter_tiles",
    "library_card_size", "list_detail_mode", "list_group_by", "page_favorites", "page_full_width",
    "pinboards", "pinned_pages", "plan_day_grid", "profile_logo_color", "saved_filters",
    "saved_view_conditions_v1", "saved_view_layouts_v1", "sidebar_narrow", "sidebar_visible",
    "table_columns", "table_nesting", "table_sort", "today_routines",
)

INTERNAL_FIELDS = (
    "active_folder_id", "active_list_id", "active_saved_filter", "active_tab", "activity_history",
    "compact_window", "completion_history", "daily_hint_state", "data_format_written",
    "detail_pane", "detail_pane_width",
    "group_sections_closed", "label_sections_closed", "mascot_care", "open_tabs",
    "overview_sections_closed", "page_recent", "recent_labels", "recent_lists", "recent_move_targets",
    "recent_pages", "release_notes_seen", "routine_done_days", "settings_version", "side_view_width",
    "sidebar_locations", "sidebar_secondary_expanded", "sidebar_sections_closed", "table_column_widths",
    "time_booking", "time_tracking", "title", "view_mode",
)

MIGRATION_FIELDS = (
    "hide_done", "home_tiles_330", "home_tiles_gallery", "home_tiles_owner_phase3",
    "home_tiles_work_dashboard", "today_plan", "today_plan_migrated",
)
RETIRED_FIELDS = (LEGACY_HINTS_SETTING, "mascot_name", "mascot_playful")


# Spiegel von `glide_bento.settings_view.INFO_CATEGORIES`; dieses Modul bleibt frei von Tk (Gleichheit prüft T402).
INFO_CATEGORIES = ("about", "ecosystem")


def build_registry(host, labels, *, composite=False):
    """Build the G6.1 scalar inventory or the complete G6.3 host registry."""
    defaults = host.normalize_personal_settings({})
    choices = {
        "startup_view": host.STARTUP_VIEW_KEYS,
        "week_start": ("monday", "sunday"),
        "accent_color": tuple(key for _, key in host.ACCENT_COLOR_CHOICES),
        "design": tuple(host.DESIGNS),
        "background_color": tuple(key for _, key in appearance.BACKGROUND_CHOICES),
        "ui_font_size": tuple(host.UI_FONT_SIZE_CHOICES),
        "ui_font_weight": host.UI_FONT_WEIGHT_CHOICES,
        "action_feedback": host.ACTION_FEEDBACK_KEYS,
        "language": ("system", "de", "en"),
    }
    limits = {
        "daily_goal": host.DAILY_GOAL_MAX,
        "daily_capacity_minutes": host.DAILY_CAPACITY_MAX,
        "calendar_buffer_minutes": host.CALENDAR_BUFFER_MAX,
    }
    validators = {
        "profile_logo": lambda value: 1 <= len(value.strip()) <= 3 and value.strip().isalnum(),
        "profile_name": lambda value: len(value.strip()) <= 60,
        "startup_list_id": lambda value: len(value) <= 200,
        "ui_font_family": lambda value: len(value) <= 120,
    }
    # „Über diese App“ und „Weitere Projekte“ tragen keine Einstellungen; der Host füllt sie mit Produktseiten (G6.4).
    categories = sorted({field.category for field in DIALOG_FIELDS}) + list(INFO_CATEGORIES)
    registry = SettingsRegistry(categories=standard_categories(*categories))
    visibility = {"startup_list_id": lambda values: values.get("startup_view") == "list"}
    if composite:
        defaults.setdefault("design_auto", {})
        validators.update(
            profile_name=lambda value: len(value.strip()) <= 60 or i18n.t("settings.error.name"),
            profile_logo=lambda value: (1 <= len(value.strip()) <= 3 and value.strip().isalnum()) or
            i18n.t("settings.error.logo"),
            design_auto=lambda value: not value or (
                all(isinstance(key, str) for key in value.values())
                and appearance.normalize_auto(value, host.DESIGNS) == value),
            backdrops=lambda value: all(isinstance(preset, str) and backdrop.find_preset(design, preset)
                                        for design, preset in value.items()),
            sidebar_sections_visible=lambda value: value == sidebar_policy.normalize_visibility(value)
            and all(isinstance(flag, bool) for flag in value.values()),
            sidebar_section_order=lambda value: all(isinstance(key, str) for key in value)
            and value == sidebar_policy.normalize_section_order(value),
            sidebar_open_targets=lambda value: value == sidebar_policy.normalize_open_targets(value),
            daily_capacity_by_weekday=lambda value: len(value) == 7 and all(
                minutes is None or type(minutes) is int and 0 <= minutes <= host.DAILY_CAPACITY_MAX
                for minutes in value),
        )
        for key in ("sidebar_section_order", "sidebar_open_targets"):
            visibility[key] = lambda _values: False
    for field in DIALOG_FIELDS:
        if not composite and field.kind in ("dict", "list"):
            continue
        key = field.key
        maximum = limits.get(key)
        translations = {language: catalog[field.label_key] for language, catalog in labels.items()}
        registry.register(Setting(
            key, field.kind, defaults[key], field.current_category, translations["en"],
            category=field.category, labels=translations, choices=choices.get(key, ()),
            minimum=0 if maximum is not None else None, maximum=maximum,
            validator=validators.get(key), visible_when=visibility.get(key),
        ))
    if composite:
        groups = dict.fromkeys((field.category, field.current_category) for field in DIALOG_FIELDS)
        for index, (category, group) in enumerate(groups):
            titles = {lang: catalog[f"settings.category.{category if category == 'data' else group}"] for lang, catalog in labels.items()}
            registry.register_card(SettingsCard(group, category, titles["en"], order=index, labels=titles))
    return registry
