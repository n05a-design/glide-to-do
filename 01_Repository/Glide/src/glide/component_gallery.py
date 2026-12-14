# SPDX-License-Identifier: MPL-2.0
"""Komponenten-Galerie: Glide als Schaufenster seiner Frameworks (D105, Master-Serie Teil 02).

Tk-frei nach D17. Die Galerie zeigt die echten Bausteine aus `glide_shell`
und `glide_bento`; jedes Framework beschreibt seine Komponenten selbst
(`glide_shell.showcase.shell_entries`, `glide_bento.showcase.bento_entries`).
Glide ergänzt nur, wo eine Komponente in Glide produktiv arbeitet
(`GLIDE_USAGE`, Übersetzungsschlüssel mit deutschem Rückfalltext). Eine
Komponente ohne natürlichen Einsatzort trägt ausdrücklich `GALLERY_ONLY`.

Regeln:
1. Keine nachgebauten Kopien: Gezeigt wird, was die Builder der Frameworks
   erzeugen.
2. Vollständigkeit: `missing_components` nennt jede erwartete Komponente ohne
   Eintrag, `registry_problems` jeden Eintrag ohne Builder oder Einsatzangabe.
   Spätere Teile (Navigation, Kanban, Symbole, Katalog) ergänzen ihre Einträge
   in denselben Registern; eine zweite Galerie entsteht nicht.
3. Nur künstliche Daten; die Galerie liest und schreibt keine Nutzerdaten.
"""
from __future__ import annotations

import dataclasses

GALLERY_ONLY = "gallery_only"

# Komponente → Einsatzorte in Glide (Schlüssel, deutscher Rückfalltext).
GLIDE_USAGE = {
    "shell.canvas_label": (("ui.component_gallery.usage.home_editor", "Startseite anpassen, Seitenkopf"),),
    "shell.checkbutton": (("ui.component_gallery.usage.settings_checks", "Sicherungsauswahl, Planungs- und Ansichtsdialoge"),),
    "shell.radiobutton": (("ui.component_gallery.usage.day_relief", "Entlastungsdialog, Animationsdialog"),),
    "shell.listbox": (("ui.component_gallery.usage.listbox", "Anhänge, Checklisten, Fundorte, Auswahldialoge"),),
    "shell.scale": (("ui.component_gallery.usage.drawing_scale", "Pixel-Werkstatt: Regler im Zeichendialog"),),
    "shell.auto_scrollbar": (("ui.component_gallery.usage.scrolling", "Alle scrollenden Ansichten und Dialoge"),),
    "shell.text_fit": (("ui.component_gallery.usage.text_fit", "Kürzen von Namen und Titeln (über ui_design)"),),
    # Rechtschreibprüfung: produktiv erst nach Freigabe einer Engine (EDITOR-02, Entscheidungsvorlage M15).
    "shell.spellcheck": (GALLERY_ONLY,),
    "shell.action_handle": (("ui.component_gallery.usage.handles", "Blockeditor und Inline-Aufgabenerfassung"),),
    "shell.drop_indicator": (("ui.component_gallery.usage.sidebar_drop", "Platzanzeige beim Ziehen in der Seitenleiste"),),
    "shell.search_field": (("ui.component_gallery.usage.ai_search", "KI-Arbeitsbereich: Suche in Prompt- und Dokumentenbibliothek"),),
    # Neue Shell-Bausteine 0.10.0 ohne natürlichen Glide-Einsatzort; Glides eigene Knöpfe,
    # Tooltips und Leisten bleiben bis zu einer gezielten Ablösung bestehen (E04/E05).
    "shell.button": (GALLERY_ONLY,),
    "shell.tooltip": (GALLERY_ONLY,),
    "shell.toolbar": (GALLERY_ONLY,),
    "shell.header_card": (("ui.component_gallery.usage.unified_header_card", "Glide: gemeinsame Kopf- und Werkzeugkachel"),),
    "shell.sidebar_surface": (("settings.title", "Einstellungen"),),
    "shell.workspaces": (GALLERY_ONLY,),
    "shell.theme_provider": (GALLERY_ONLY,),
    "bento.card": (("ui.component_gallery.usage.home_cards", "Startseite: Kacheln"),),
    "bento.metric": (GALLERY_ONLY,),
    "bento.actions": (GALLERY_ONLY,),
    "bento.empty_state": (("ui.component_gallery.usage.empty_states", "Leerzustände der Startseite und der Seitenübersicht"),),
    "bento.divider": (GALLERY_ONLY,),
    # Die Startseite nutzt den Planer mit eigenen Behältern, nicht das Grid-Widget (Lücke, Teil 07).
    "bento.grid": (("settings.title", "Einstellungen"),),
    "bento.layout_planner": (("ui.component_gallery.usage.home_planner", "Startseite: Spalten- und Bandplanung"),),
}

# Ecosystem E04: Bento-Kompositionen. Produktiv sind die Bausteine der Projektübersicht
# und von „Weitere Programme“; alle übrigen Kompositionen ausdrücklich nur Galerie.
_DASHBOARD = (("ui.component_gallery.usage.project_dashboard", "Ansicht › Projektübersicht"),)
_PRODUKTIV_E04 = {"bento.viz.metric-trend": _DASHBOARD, "bento.viz.metric-lower-better": _DASHBOARD,
                  "bento.viz.progress-multi": _DASHBOARD, "bento.viz.donut": _DASHBOARD, "bento.viz.bar-vertical": _DASHBOARD,
                  "bento.viz.calendar": _DASHBOARD, "bento.viz.milestones": _DASHBOARD, "bento.viz.table-sort": _DASHBOARD,
                  "bento.viz.dashboard": _DASHBOARD,
                  "bento.viz.product-card": (("ui.component_gallery.usage.more_programs", "Hilfe › Weitere Programme"),),
                  "bento.viz.portfolio": (("ui.component_gallery.usage.more_programs", "Hilfe › Weitere Programme"),),
                  "bento.viz.settings-view": (("settings.title", "Einstellungen"),),
                  "bento.viz.product-about": (("ui.component_gallery.usage.about", "Hilfe › Über Glide"),)}


def _e04_usage():
    from glide_bento.gallery import COMPOSITION_IDS
    return {cid: _PRODUKTIV_E04.get(cid, (GALLERY_ONLY,)) for cid in COMPOSITION_IDS}


GLIDE_USAGE.update(_e04_usage())

# Breite der Vorführfläche in Pixeln; der Nutzer wählt sie in der Galerie.
WIDTHS = (("narrow", 360), ("medium", 640), ("wide", 960))
DEFAULT_WIDTH = "medium"
# „current“ = aktives Design, „light“/„dark“ = Grunddesigns zum Vergleich.
THEME_CHOICES = ("current", "light", "dark")


def expected_components():
    from glide_bento.showcase import BENTO_COMPONENTS
    from glide_shell.showcase import SHELL_COMPONENTS
    return tuple(SHELL_COMPONENTS) + tuple(BENTO_COMPONENTS)


def build_registry(usage=None):
    """Register aller Galerie-Einträge mit Glide-Einsatzorten."""
    from glide_bento.showcase import bento_entries
    from glide_shell.showcase import ShowcaseRegistry, shell_entries
    usage = GLIDE_USAGE if usage is None else usage
    registry = ShowcaseRegistry()
    for entry in list(shell_entries()) + list(bento_entries()):
        registry.register(dataclasses.replace(entry, used_in=tuple(usage.get(entry.id, ()))))
    return registry


def missing_components(registry):
    return registry.coverage(expected_components())


def registry_problems(registry):
    return registry.problems()


def width_for(key):
    return dict(WIDTHS).get(key, dict(WIDTHS)[DEFAULT_WIDTH])


def usage_texts(entry, translate):
    """Einsatzorte als Anzeigetexte; `translate(key, fallback)` liefert die Sprache des Hosts."""
    texte = []
    for item in entry.used_in:
        if item == GALLERY_ONLY:
            texte.append(translate("ui.component_gallery.usage.gallery_only", "Nur in der Galerie"))
        else:
            key, fallback = item
            texte.append(translate(key, fallback))
    return texte


def description_lines(entry, translate):
    """Localized gallery metadata; independent of Tk and host state."""
    felder = (("ui.component_gallery.field.states", "Zustände", "states"),
              ("ui.component_gallery.field.sizes", "Größen", "sizes"),
              ("ui.component_gallery.field.theming", "Design", "theming"),
              ("ui.component_gallery.field.limits", "Grenzen", "limits"),
              ("ui.component_gallery.field.category", "Kategorie", "category"),
              ("ui.component_gallery.field.components", "Grundkomponenten", "components"),
              ("ui.component_gallery.field.data", "Datenvertrag", "data_contract"),
              ("ui.component_gallery.field.scenarios", "Einsatz", "scenarios"))
    zeilen = [entry.summary]
    for key, fallback, attribut in felder:
        wert = getattr(entry, attribut, "")
        if wert:
            text = ", ".join(wert) if isinstance(wert, tuple) else str(wert)
            zeilen.append(translate(key, fallback) + ": " + text)
    zeilen.append(translate("ui.component_gallery.field.used_in", "In Glide") + ": "
                  + "; ".join(usage_texts(entry, translate)))
    return zeilen


def choice_groups(translate):
    """Ordered theme and width options with host-translated labels."""
    return (
        ("theme", translate("ui.component_gallery.theme", "Design"), (
            ("current", translate("ui.component_gallery.theme_current", "Aktiv")),
            ("light", translate("ui.component_gallery.theme_light", "Hell")),
            ("dark", translate("ui.component_gallery.theme_dark", "Dunkel")))),
        ("width", translate("ui.component_gallery.width", "Breite"), (
            ("narrow", translate("ui.component_gallery.width_narrow", "Schmal")),
            ("medium", translate("ui.component_gallery.width_medium", "Mittel")),
            ("wide", translate("ui.component_gallery.width_wide", "Breit")))))


def grouped_queue(registry, entries):
    """Batch queue in registry order, omitting empty framework headings."""
    reihenfolge = []
    for framework in registry.frameworks():
        eintraege = [e for e in entries if e.framework == framework]
        if eintraege:
            reihenfolge.append(("heading", framework))
            reihenfolge += [("entry", e) for e in eintraege]
    return reihenfolge


def viewport_width(key, available):
    """Keep selected preview width accessible; 14 px pad + 1 px border per side."""
    return max(available, width_for(key) + 30)
