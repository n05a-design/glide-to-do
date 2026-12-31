# SPDX-License-Identifier: MPL-2.0
"""Gemeinsame Gestaltungsskalen und reine Regeln für Titel und Herkunft.

Vier Inhaltsstufen: Seitentitel, Abschnitt, Inhalt und Zusatzangabe.
Bestehende Symbol- und Bediengrößen bleiben unabhängig davon. Die neutralen
Textregeln (Kürzen, Breitenausgleich, ruhige Umbruchbreite) liegen seit V1.69
in `glide_shell.text_fit` (S10, D98); dieses Modul reicht sie weiter und
behält Grenzen, Skalen und Glide-Layouts.
"""
from types import MappingProxyType

from glide_bento import design_projection as _bento_projection
from glide_shell import design_contract as _contract
from glide_shell import text_fit as _text_fit
from glide_shell.text_fit import HAIR_SPACE, aligned_markers, pad_to_width, settled_wrap_width  # noqa: F401
import i18n as glide_i18n

SPACING = MappingProxyType({value: value for value in
                           (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 16, 18, 22, 24, 28, 30)})
RADII = MappingProxyType({"card": 18, "field": 16})
FONT_SIZES = MappingProxyType({
    "caption": 9, "source": 9, "small": 10, "body": 12, "subtitle": 13,
    "section": 16, "title": 22,
})
UI_FONT_SIZE_CHOICES = MappingProxyType({"klein": 10, "mittel": 11, "gross": 12, "sehr_gross": 14})
UI_FONT_DEFAULT = UI_FONT_SIZE_CHOICES["mittel"]


def scaled_font_size(nominal, base):
    """Apply the selected text step once, preserving Tk pixel-size requests."""
    if nominal <= 0:
        return nominal
    return max(8, nominal + base - UI_FONT_DEFAULT)


ROW_HEIGHTS = MappingProxyType({
    "compact": _contract.value("row.compact"),
    "navigation": _contract.value("row.navigation"),
    "standard": _contract.value("row.standard"),
    "task": _contract.value("row.task"),
    "table": _contract.value("row.table"),
    "expanded": _contract.value("row.expanded"),
})


def row_height(role_name, *, linespace=0, icon_height=0, padding_y=None, focus_width=None):
    """Kanonische Zeilenhöhe aus Rolle und tatsächlichen Schrift-/Symbolmetriken (D125)."""
    return _contract.row_height(
        role_name,
        linespace=linespace,
        icon_height=icon_height,
        padding_y=padding_y,
        focus_width=focus_width,
    )
TITLE_MAX_CHARS = 40
BUTTON_TEXT_MAX_CHARS = 24
D32_REFERENCE_SCALING = 1.3873
# 120 px bis V1.140.13; seit VIS-05 (Inhaberentscheidung vom 19.12.2026: 8 px zwischen Titelgruppe und Werkzeugzeilen der
# Kopfkachel) 128 px. Die Obergrenze von einem Fünftel der Fensterhöhe bleibt unverändert.
D32_REFERENCE_EDGE = 128


def d32_bedienkante_grenze(skalierung: float, fensterhoehe: int) -> int:
    """D32 am Referenzfenster in Tk-Koordinaten, maximal ein Fünftel der Höhe."""
    faktor = max(1.0, skalierung / D32_REFERENCE_SCALING)
    return min(int(D32_REFERENCE_EDGE * faktor), fensterhoehe // 5)



def bento_token_values(**layout):
    """Glides aktive Skalen für den Bento-Token-Vertrag (Variante C, D115).

    Liest zuerst die neutrale Shell-Projektion
    (``glide_bento.design_projection.contract_values()``) ein und ergänzt
    anschließend Glides Host-Grenzen (``TITLE_MAX_CHARS``,
    ``BUTTON_TEXT_MAX_CHARS``) sowie explizite ``layout``-Überschreibungen
    des Hosts (zuletzt angewendet). Kein dauerhafter Laufzeit-Doppelpfad;
    Rückweg bei Bedarf über Git-Revert bzw. Wiederherstellung des
    bisherigen Host-Mappings im Provider.
    """
    values = dict(_bento_projection.contract_values())
    values.update({
        "title_max_chars": TITLE_MAX_CHARS,
        "button_text_max_chars": BUTTON_TEXT_MAX_CHARS,
    })
    values.update(layout)
    return values


def quick_capture_layout():
    """Rollenbasierte Abstaende der Schnellerfassung (M3.3-Pilot, D115).

    Für Kopfkachel und Seitenleistenende liefert `header_layout` die Rollen.
    """
    value = _contract.value
    dialog_x, dialog_y = value("inset.dialog")
    return MappingProxyType({
        "dialog_x": dialog_x, "dialog_y": dialog_y,
        "title_gap": value("space.tight"), "label_gap": value("space.tight"),
        "group_gap": value("space.group"), "hint_gap": value("space.tight"),
        "preview_gap": value("space.tight"), "message_gap": value("space.control"),
        "counter_gap": value("space.inline"), "counter_edge": value("space.tight"),
        "action_gap": value("space.control"), "field_border": value("border.hairline"),
    })


def header_layout():
    """Rollenbasierte Abstände von Kopfkachel und Seitenleistenende (VIS-03, VIS-05; D115).

    `tools_gap` (Rolle `space.control`, 8) trennt Titelgruppe und Eingabe-/Werkzeugzeile
    und hält die Kopfkachel kompakt; `sidebar_end_gap` (Rolle `space.group`, 12) steht
    zwischen der letzten Navigationszeile und dem Trenner über dem Einstellungsfuß.
    """
    return MappingProxyType({"tools_gap": _contract.value("space.control"),
                             "sidebar_end_gap": _contract.value("space.group")})


def remaining_text(length, limit=TITLE_MAX_CHARS, short=False):
    """Restzähler einer begrenzten Eingabe (D67, 07.11.2026): zählt von der Grenze herunter."""
    rest = int(limit) - max(0, int(length or 0))
    if rest > 0:
        return glide_i18n.t("mod.ui_design.remaining_text.left", 'noch {rest}', rest=rest) if short else (glide_i18n.t("mod.ui_design.remaining_text.1_character_left", "noch 1 Zeichen") if rest == 1 else glide_i18n.t("mod.ui_design.remaining_text.characters_left", 'noch {rest} Zeichen', rest=rest))
    if rest == 0:
        return glide_i18n.t("mod.ui_design.remaining_text.0_left", "0 übrig") if short else glide_i18n.t("mod.ui_design.remaining_text.no_characters_left", "keine Zeichen mehr frei")
    return glide_i18n.t("mod.ui_design.remaining_text.too_many", '{wert} zu viel', wert=-rest) if short else (glide_i18n.t("mod.ui_design.remaining_text.1_character_too_many", "1 Zeichen zu viel") if rest == -1 else glide_i18n.t("mod.ui_design.remaining_text.characters_too_many", '{wert} Zeichen zu viel', wert=-rest))


def limit_message(limit=TITLE_MAX_CHARS, dropped=0, short=False):
    """Klare Meldung, wenn eine Eingabe die Grenze überschreiten würde (D67)."""
    if short:
        return glide_i18n.t("mod.ui_design.limit_message.shortened", '{int} gekürzt', int=int(dropped)) if dropped else f"max. {int(limit)}"
    text = glide_i18n.t("mod.ui_design.limit_message.at_most_characters", 'Höchstens {int} Zeichen', int=int(limit))
    return text + (glide_i18n.t("mod.ui_design.limit_message.not_taken_over", ' · {int} nicht übernommen', int=int(dropped)) if dropped else "")


def clip_title(text, limit=TITLE_MAX_CHARS, ellipsis="..."):
    """Zeichengrenze einschließlich Auslassung; keine Änderung am Quellobjekt."""
    return _text_fit.clip(text, limit, ellipsis)



def edited_title(text, previous):
    """Alttitel bei reinen Metadatenänderungen bewahren, geänderte Titel begrenzen."""
    return text if text == previous else clip_title(text)


def task_title(text, description="", *, preserve=False):
    """Neue Titel begrenzen und ihr Original sichern; Altdaten vollständig bewahren."""
    clipped = text if preserve else clip_title(text)
    if clipped != text:
        description = (glide_i18n.t("mod.ui_design.task_title.original_title", '{rstrip}\n\nOriginaltitel:\n{text}', rstrip=str(description or "").rstrip(), text=text)).lstrip()
    return clipped, description


def edited_task_title(text, previous, description=""):
    """Unveränderte Alttitel bewahren; neue lange Eingaben vollständig sichern."""
    return task_title(text, description, preserve=text == previous)


def display_title(text, measure, width, limit=TITLE_MAX_CHARS):
    """Zeichen- und Pixelgrenze gemeinsam; vollständiger Titel bleibt beim Aufrufer."""
    return fit_text(clip_title(" ".join(str(text or "").split()), limit), measure, width, ellipsis="...")


def page_icon_layout(left_padding, line_height, preferred_scale, cell_size=16, gap=8):
    """Symbol im linken Leserand halten; die Textkante bleibt bei x=0."""
    scale = min(max(1, int(preferred_scale)), int((left_padding - gap) // cell_size),
                int(line_height // cell_size))
    if scale < 1:
        return None
    size = cell_size * scale
    return scale, -size - gap, (int(line_height) - size) // 2


fit_text = _text_fit.fit



def today_columns(width, due, labels):
    """Titel behält mindestens 260 px, Herkunft höchstens 180 px rechts.

    Labels und Fälligkeit weichen bei Enge wie bisher; die Herkunft bleibt
    sichtbar. Die Quelle wird im verbleibenden Raum mit Auslassung gekürzt.
    """
    source = min(180, max(100, int(width * .25)))
    edge = 6
    # B11: Der Titel bleibt zusätzlich die breiteste Spalte. Seit der breiteren
    # Standardschrift Roboto Mono (D59) war die Fälligkeit mit Bearbeitungstag
    # sonst breiter als der Titel.
    if width - source - due - labels - 24 - edge < max(260, due + 1, labels + 1):
        labels = 0
    if width - source - due - 24 - edge < max(260, due + 1):
        due = 0
    gap = 24 if due or labels else 0
    return max(260, width - source - due - labels - gap - edge), due, labels, source, gap


# Widgetklassen, in denen Entf/Rücktaste Text bearbeiten (Mac-Abnahme 07.11.2026).
TEXT_INPUT_CLASSES = frozenset({"Entry", "Text", "TEntry", "Spinbox", "TSpinbox", "TCombobox"})


def widget_within(path, container):
    """Ob ein Tk-Widgetpfad gleich `container` ist oder darin liegt.

    Vergleicht mit Punkt als Trenner: `.!frame7` enthält nicht `.!frame70`.
    """
    if not path or not container:
        return False
    return path == container or path.startswith(container.rstrip(".") + ".")


def delete_key_edits_text(widget_class, path, input_paths=(), pane_path=None):
    """Ob Entf/Rücktaste im Widget Text bearbeiten statt einen Punkt zu löschen.

    Text-/Eingabefelder jeder Art, ausdrücklich genannte Eingaben (Eingabezeile,
    Suche) und alles in der Seitenansicht/dem Inspektor gelten als Text.
    """
    if path and path in set(input_paths or ()):
        return True
    if widget_class in TEXT_INPUT_CLASSES:
        return True
    return widget_within(path, pane_path)


def reflow_repeats(width, seen, now, last_at, quiet=1.0, window=None, last_window=None):
    """Ob eine Neuumbruch-Breite in einer schnellen Folge schon an der Reihe war.

    Die Aufgabenliste bricht Langtexte nach jeder Breitenänderung neu um. Bei
    geöffnetem Inspektor schaukelten Umbruch, Zeilenaktionen und Spaltenbreite
    einander auf (Mac 1710 × 1112, 21.11.2026: 209 → 215 → 221 → 225 → 209 …
    ohne Ende). Kommt eine Breite innerhalb von `quiet` Sekunden nach dem
    letzten Umbruch wieder, ist das diese Schaukel: kein weiterer Umbruch.
    Nach einer ruhigen Pause gilt jede Breite wieder als neu, so dass Öffnen
    und Schließen des Inspektors normal umbrechen. Ändert sich die
    Fensterbreite (`window` gegenüber `last_window`), ist das eine äußere
    Größenänderung und keine Schaukel: Jede Breite gilt dann wieder als neu,
    auch wenn der Nutzer die Größe innerhalb einer Sekunde zurücknimmt.
    `seen` gehört dem Aufrufer.
    """
    if now - last_at > quiet or window != last_window:
        seen.clear()
    if width in seen:
        return True
    seen.add(width)
    return False


def stale_empty_frame(has_slaves, configured_width, configured_height, requested_width, requested_height):
    """Ob ein leerer Rahmen noch die Größe seiner entfernten Kinder beansprucht.

    Tk setzt die Wunschgröße eines Rahmens beim Entfernen des letzten Kinds
    nicht zurück: Er bleibt so groß wie zuvor und zeigt eine leere Fläche
    (Mac-Abnahme 07.11.2026: „Erwähnt ohne Verweis“ zuklappen, Live-Liste
    lösen). Ein Rahmen ohne Kinder und ohne eigene Größenangabe hat Ruhegröße
    1 × 1; alles darüber ist ein Rest.
    """
    if has_slaves or configured_width or configured_height:
        return False
    return requested_width > 1 or requested_height > 1


DRAWING_DISPLAY_PROFILES = MappingProxyType({
    "standard": "Standard", "extended": "Erweitert",
    "animation": "Animation", "pixelate": "Bilder pixeln",
})


def normalize_drawing_profile(value):
    """Ungültige/alte Einstellungswerte ändern keine Werkzeuge oder Dokumente."""
    return value if isinstance(value, str) and value in DRAWING_DISPLAY_PROFILES else "standard"


def drawing_controls(profile):
    """Sichtbare Zusatzleisten; Zeichnungs- und Werkzeugzustand bleiben gleich."""
    return {"standard": (), "extended": ("animation", "reference"),
            "animation": ("animation",), "pixelate": ("reference",)}[normalize_drawing_profile(profile)]


SETTINGS_CATEGORIES = (
    ("general", "settings.category.general", "Allgemein"),
    ("profile", "settings.category.profile", "Profil"),
    ("home", "settings.category.home", "Startseite"),
    ("appearance", "settings.category.appearance", "Darstellung"),
    ("navigation", "settings.category.navigation", "Navigation"),
    ("tasks", "settings.category.tasks", "Aufgaben"),
    ("planning", "settings.category.planning", "Tagesplanung"),
    ("notifications", "settings.category.notifications", "Benachrichtigungen"),
    ("language", "settings.category.language", "Sprache"),
    ("data", "settings.category.data", "Daten"),
)

SETTINGS_ERROR_CATEGORY = MappingProxyType({
    "logo": "profile",
    "name": "profile",
    "daily_goal": "planning",
    "daily_capacity": "planning",
    "calendar_buffer": "planning",
    "weekday_capacity": "planning",
})

ITEM_FORM_TABS = (
    ("content", "ui.item_form_dialog.tab.content", "Inhalt"),
    ("planning", "ui.item_form_dialog.tab.planning", "Planung"),
    ("repeat", "ui.item_form_dialog.tab.repeat", "Wiederholung"),
    ("organization", "ui.item_form_dialog.tab.organization", "Organisation"),
    ("more", "ui.item_form_dialog.tab.more", "Weitere"),
)

ITEM_FORM_ERROR_TAB = MappingProxyType({
    "title": "content",
    "planning": "planning",
    "due": "planning",
    "reminder": "planning",
    "planned_time": "planning",
    "spent": "planning",
    "repeat": "repeat",
    "attachments": "more",
})


def settings_category_for(field_key):
    """Zielkategorie einer Einstellungsprüfung (Tk-frei, für Validierungsfokus)."""
    return SETTINGS_ERROR_CATEGORY.get(field_key, "general")


def item_form_tab_for(field_key):
    """Zielreiter eines Validierungsfehlers der erweiterten Eingabe (Tk-frei)."""
    return ITEM_FORM_ERROR_TAB.get(field_key, "content")
