# SPDX-License-Identifier: MPL-2.0
"""Gleicht 07_Python-Versionen mit src/glide ab – ohne zu löschen – und prüft SHA-256.

Prüfen: python3 -B scripts/pflege/abgleich_07.py --pruefen
Schreiben: --angleichen (wie der bisherige Aufruf ohne Parameter)

- Hauptdatei als `Glide-Aufgaben-und-Listen_v<VERSION>.pyw`, Module, `Schnellstart.pyw`,
  `resources` und `vendor` (ohne Archive).
- Ältere Hauptdateien wandern unter ihrem Namen nach `07_Python-Versionen/Archiv`
  (bis 03.10.2026 mit Endung `_Z`; sie werden aber behalten, nicht vorgemerkt).
  Das Archiv hält mit der aktuellen Fassung die sieben neuesten Versionen;
  ältere entfernt `ablage_kuerzen.py` beim Versionswechsel. Vollständige
  Vorstände trägt Git, keine Ordnerkopien.
- Eine reine Mac-Vorstufe mit externem Python ausschließlich nach
  `build/macos-vorstufe` bauen: `python3 packaging/macos/baue_app.py --ziel build/macos-vorstufe`.
  Eigenständige Pakete entstehen über `packaging/paket/baue_paket.py` bzw.
  nativ `packaging/paket/baue_und_pruefe_macos.sh`; niemals die Vorstufe über
  die geprüfte eigenständige Lieferung unter `build/macos` schreiben.
- Exitcode 1 bei jeder Abweichung, auch wenn `07_Python-Versionen/README.md` die
  gelieferte Hauptdatei nicht nennt (der Lieferabsatz wird von Hand nachgeführt).
"""
import hashlib
import pathlib
import shutil
import sys
import argparse

# Ablage-Wurzel: scripts/pflege → Glide → 01_Repository → Ablage
ABLAGE = pathlib.Path(__file__).resolve().parents[4]
SRC = ABLAGE / "01_Repository/Glide/src/glide"
ZIEL = ABLAGE / "07_Python-Versionen"
VERSION = (ABLAGE / "01_Repository/Glide/VERSION").read_text().strip()

DATEIEN = {"app.pyw": f"Glide-Aufgaben-und-Listen_v{VERSION}.pyw", "glide_start.py": "Schnellstart.pyw"}
for modul in ("drawing.py", "drawing_image.py", "backdrop.py", "page_markdown.py", "image_preview.py", "image_conversion.py", "logo.py", "brand.py", "schema_backups.py", "sidebar_policy.py", "svg_geometry.py", "home_tiles.py", "home_dashboard.py", "home_task_tiles.py", "home_info_tiles.py", "capture_parser.py", "eisenhower.py", "today_view.py", "content_search.py", "save_comparison.py", "view_metrics.py", "action_catalog.py", "ui_design.py", "font_catalog.py", "planning.py", "day_proposal.py", "focus_timer.py", "task_references.py", "interaction_policy.py", "object_references.py", "week_planning.py", "page_features.py", "repeat_rules.py", "repeat_ics.py", "routines.py", "runtime_check.py", "release_notes.py", "appearance.py", "preview_tools.py", "filter_explain.py", "exchange_patch.py", "exchange_recipes.py", "markdown_tree.py", "pinboard_pages.py", "settings_compat.py", "settings_inventory.py", "settings_host.py", "settings_dialog.py", "form_dialog.py", "main_window.py", "overview_pages.py", "standard_symbols.py", "product_identity.py", "view_definition.py", "action_menu.py", "side_view.py", "compact_mode.py", "glide_shell/__init__.py", "glide_shell/demo.py", "glide_shell/design_contract.py", "glide_bento/design_projection.py", "glide_shell/modal_session.py", "glide_shell/window_lifetime.py", "glide_shell/custom_controls.py", "glide_shell/desktop_adapter.py", "backup_diff.py", "render_retention.py", "logo_raster.py", "symbol_policy.py", "glide_shell/motion.py", "glide_shell/window_geometry.py", "glide_shell/system_appearance.py", "glide_shell/redo_history.py", "glide_shell/text_fit.py", "glide_shell/action_picker.py", "glide_shell/runtime_paths.py", "glide_shell/command_history.py", "glide_shell/app_host.py", "glide_shell/selftest.py", "glide_bento/__init__.py", "glide_bento/tokens.py", "glide_bento/context.py", "glide_bento/specs.py", "glide_bento/card.py", "glide_bento/components.py", "glide_bento/layout.py", "glide_bento/grid.py", "glide_bento/selftest.py", "glide_bento/demo.py", "task_editing.py", "daily_hints.py", "ics_recurrence.py", "occupied_time.py", "ics_busy.py", "ics_timezone.py", "timezones.py", "day_relief.py", "empty_states.py", "overdue_review.py", "busy_calendar.py", "calendar_service.py", "animation.py", "animation_export.py", "attachment_paths.py", "backup_snapshot.py", "notion_archive.py", "notion_hierarchy.py", "notion_import.py", "notion_reimport.py", "page_restore.py", "restore_assets.py", "source_metadata.py", "accessibility.py", "accessibility_bindings.py", "core_accessibility.py", "glyph_metrics.py", "undo_history.py", "structural_guard.py", "load_phases.py", "editor_flush.py", "data_lock.py", "item_index.py", "save_result.py", "persistence.py", "storage_health.py", "session_guard.py", "runtime_diagnostics.py", "backup_catalog.py", "attachment_policy.py", "runtime_config.py", "i18n.py", "view_positions.py", "component_gallery.py", "glide_shell/compat.py", "glide_shell/conformance.py", "glide_shell/showcase.py", "glide_bento/showcase.py", "chapters.py", "glide_shell/spellcheck.py", "input_drafts.py", "local_json_store.py", "attachment_integrity.py", "data_safety.py", "ai_workspace.py", "ai_workspace_ui.py", "glide_shell/color_roles.py", "glide_shell/settings_registry.py", "glide_shell/controls.py", "glide_shell/workspaces.py", "glide_shell/software_catalog.py", "glide_shell/ECOSYSTEM_CATALOG.json", "glide_shell/brand_assets/glide.svg", "glide_shell/brand_assets/glide.png", "glide_shell/brand_assets/steps.svg", "glide_shell/brand_assets/steps.png", "glide_shell/brand_assets/chess-and-chains.svg", "glide_shell/brand_assets/chess-and-chains.png", "glide_shell/symbols.py", "glide_shell/symbol_picker.py", "glide_shell/resources.py", "glide_shell/background.py", "glide_bento/data.py", "glide_bento/charts.py", "glide_bento/marketing.py", "glide_bento/gallery.py", "symbol_library.py", "project_dashboard.py", "task_selection.py", "page_images.py", "sidebar_host.py", "glide_shell/licensing.py", "glide_shell/SETTINGS_TEXTS.json", "glide_bento/settings_view.py", "glide_bento/license_view.py"):
    DATEIEN[modul] = modul

# Laufzeitdateien von src/glide, die bewusst nicht geliefert werden.
NICHT_GELIEFERT = {"drawing_prototype.pyw"}


HISTORISCH = {"custom_controls.py", "desktop_adapter.py", "modal_session.py",
              "motion.py", "window_lifetime.py"}


def inventar():
    """Eine Zuordnung für CI und Lieferung. Keine Schreibzugriffe."""
    paare = {name: SRC / quelle for quelle, name in DATEIEN.items()}
    paare.update({"LICENSE": ABLAGE / "LICENSE", "LICENSE.md": SRC.parents[1] / "LICENSE.md"})
    fehler = []
    for pfad in sorted(SRC.rglob("*")):
        relativ = pfad.relative_to(SRC)
        if not pfad.is_file() or "__pycache__" in relativ.parts:
            continue
        name = relativ.as_posix()
        if relativ.parts[0] in ("resources", "vendor"):
            if "archiv" not in relativ.parts:
                paare[name] = pfad
        elif (pfad.suffix.lower() in (".py", ".pyw", ".json") or
              relativ.parts[:2] == ("glide_shell", "brand_assets")):
            if name not in DATEIEN and name not in NICHT_GELIEFERT:
                fehler.append(f"{name} fehlt in DATEIEN (Lieferung unvollständig)")
    for name, quelle in paare.items():
        if not quelle.is_file():
            fehler.append(f"Quelle fehlt: {name}")
    return paare, fehler


def abweichungen():
    paare, fehler = inventar()
    for name, quelle in paare.items():
        ziel = ZIEL / name
        if not ziel.is_file() or (quelle.is_file() and sha(quelle) != sha(ziel)):
            fehler.append(name)
    for pfad in sorted(ZIEL.rglob("*")):
        rel = pfad.relative_to(ZIEL)
        if not pfad.is_file() or rel.parts[0] == "Archiv" or "__pycache__" in rel.parts:
            continue
        name = rel.as_posix()
        if name not in paare and name not in HISTORISCH and name != "README.md":
            fehler.append(f"Nicht zugeordnet: {name}")
    readme = ZIEL / "README.md"
    if not readme.is_file() or DATEIEN["app.pyw"] not in readme.read_text(encoding="utf-8"):
        fehler.append("README.md nennt die aktuelle Hauptdatei nicht")
    return fehler


def sha(pfad):
    return hashlib.sha256(pfad.read_bytes()).hexdigest()


def angleichen():
    from showcase_abgleich import copy_atomic

    paare, fehler = inventar()
    if fehler:
        return fehler
    for alt in ZIEL.glob("Glide-Aufgaben-und-Listen_v*.pyw"):
        if alt.name != DATEIEN["app.pyw"]:
            ziel = ZIEL / "Archiv" / alt.name
            if ziel.exists():
                return [f"{ziel} existiert schon"]
            shutil.move(str(alt), str(ziel))
    for name, quelle in paare.items():
        ziel = ZIEL / name
        if not ziel.is_file() or sha(ziel) != sha(quelle):
            ziel.parent.mkdir(parents=True, exist_ok=True)
            copy_atomic(quelle, ziel)
    return abweichungen()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    modus = parser.add_mutually_exclusive_group()
    modus.add_argument("--pruefen", action="store_true", help="nur lesen")
    modus.add_argument("--angleichen", action="store_true", help="Lieferung aktualisieren")
    args = parser.parse_args(argv)
    fehler = abweichungen() if args.pruefen else angleichen()
    print("Abweichungen:", fehler or "keine")
    return int(bool(fehler))


if __name__ == "__main__":
    sys.exit(main())
