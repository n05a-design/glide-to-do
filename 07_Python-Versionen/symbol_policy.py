# SPDX-License-Identifier: MPL-2.0
"""Lesbare Oberflächenzeichen aus der tatsächlichen UI-Schrift, ohne Tk.

Die UI liefert eine Abdeckungsprüfung für normale und fette Schnitte.
Beschriftungen, Aktionskennungen und Tastaturwege bleiben beim Aufrufer.
"""

# Kurze deutsche Beschriftungen sind der letzte Rückfall. Kein Symbolfont,
# keine Emoji und keine unlesbaren Ersatzkästchen.
TEXT_FALLBACKS = {
    "move_up": "Au", "move_down": "Ab", "history": "V", "bullet": "*",
    "actions": "Ak", "search": "Su", "details": "Dt", "home": "St",
    "today": "H", "pages": "Se", "planday": "Pl", "settings": "Ei",
    "capture": "Er", "notifications": "!", "sidebar": "Sl", "check": "OK",
    "task_open": "[]", "templates": "Vo", "inbox": "E", "in_progress": "De",
    "overdue": "Vs", "trash": "Pk", "theme_to_dark": "Du", "theme_to_light": "He",
    "labels": "La", "calendar": "Ka", "attachment": "An", "repeat": "W",
    "group": "Gr", "back": "<", "next": ">", "board": "Pi", "folder": "Or",
    "list": "Li", "library": "Bu", "journal": "Nb", "filter": "Fi", "table": "Tb", "drawing": "Ze", "gallery": "Ga", "undo": "Zu", "redo": "No",
    "swap": "<>", "link": "Ve", "blocked": "Wa", "timer": "Zt", "archive": "Ar",
    "pinned": "Fa", "symmetry_x": "X" , "symmetry_y": "Y", "edit": "Be",
    "dropdown_closed": "v", "dropdown_open": "^", "moon_new": "N", "moon_first": ")",
    "moon_full": "O", "moon_last": "(", "description": "Bs", "priority_low": "1",
    "priority_medium": "2", "priority_high": "3", "checklist": "[x]",
    "sort_ascending": "Au", "sort_descending": "Ab", "print": "Dr", "overflow": "...",
    "remove": "x", "block_handle": "::",
    "plus": "Neu", "favorite_on": "F+", "favorite_off": "F-",
    # Werkzeugspalte der Zeichnung (PIXEL-03, 27.11.2026).
    "tool_brush": "Pn", "tool_eraser": "Ra", "tool_fill": "Fu", "tool_eyedropper": "Pp",
    "tool_line": "Ln", "tool_rect": "Re", "tool_ellipse": "El", "tool_select": "Aw",
}

def search_icon_geometry(size):
    """Gezeichnete Lupe (VIS-04): Linsenring und Griff, um den Schwerpunkt der Hüllbox zentriert.

    `size` ist die Kantenlänge des Symbolfelds in Pixeln. Rückgabe: Strichstärke,
    Ringrahmen `(x0, y0, x1, y1)` und Griffstrecke `(x0, y0, x1, y1)` relativ zur
    Mitte des Felds. Der Griff beginnt an der Außenkante des Rings (keine
    Überdeckung der Linse), verläuft im 45°-Winkel nach rechts unten und endet
    gerundet. Ring und Griff haben dieselbe Strichstärke.
    """
    s = max(8.0, float(size))
    width = max(1.5, s * 0.1)
    radius = s * 0.29
    reach = s * 0.36
    k = 0.7071067811865476
    start = k * (radius + width / 2)
    end = k * (radius + width / 2 + reach)
    left, right = -(radius + width / 2), end + width / 2
    top, bottom = left, right
    dx, dy = -(left + right) / 2, -(top + bottom) / 2
    return {"width": width,
            "ring": (dx - radius, dy - radius, dx + radius, dy + radius),
            "handle": (dx + start, dy + start, dx + end, dy + end)}


# Einige ältere Zeichen fehlen auch in der mitgelieferten UI-Schrift.
# Die Auswahl bleibt semantisch: Druck kurz beschriftet, Meldung als
# Ausrufezeichen, Papierkorb als Wiederverwertung mit lesbarem Text-Rückfall.
# Die Suche zeigt seit B10 (15.10.2026) wieder die Lupe ⌕ (U+2315); „Su“ ist
# nur noch der letzte Rückfall.
PREFERRED = {"search": ("⌕", "Su"), "notifications": ("!",), "trash": ("♲", "Pk"), "print": ("Dr",)}

# B10 (15.10.2026, D50 präzisiert D29): Die mitgelieferte UI-Schrift (DejaVu
# Sans) kennt keine Lupe. Nur für sie darf das Zeichen aus einer einfarbigen
# Systemschrift des Betriebssystems kommen – unter Windows Segoe UI Symbol,
# unter macOS Apple Symbols, unter Linux Noto Sans Symbols bzw. DejaVu Sans
# Mono. Das ist keine mitgelieferte Symbol- oder Iconschrift; fehlt jede, bleibt
# es beim lesbaren Text „Su“. Emoji-Schriften sind ausgeschlossen.
SYMBOL_FONT_FALLBACKS = {"search": ("Segoe UI Symbol", "Apple Symbols", "Noto Sans Symbols",
                                    "Noto Sans Symbols2", "DejaVu Sans Mono")}
SYMBOL_FONT_FAMILIES = frozenset(name for names in SYMBOL_FONT_FALLBACKS.values() for name in names)

# Die auswählbaren UI-Schriften enthalten nicht alle geometrischen
# ICONS-Zeichen. Ein fehlendes Zeichen kommt deshalb zuerst aus der ebenfalls
# mitgelieferten DejaVu Sans (Symbolbegleiter) – auf allen Plattformen dieselbe
# Glyphe, keine Systemschrift und kein Textrückfall.
# Erst wenn auch sie das Zeichen nicht enthält (Lupe), greifen die
# Systemschriften aus `SYMBOL_FONT_FALLBACKS` und danach der Text.
BUNDLED_SYMBOL_FAMILY = "DejaVu Sans"


def resolve(icons, covers):
    """Vollständige Tabelle und nachvollziehbare Änderungen zurückgeben.

    `covers` prüft eine ganze Zeichenfolge. Ein fehlender Tabellenvertrag
    oder eine UI-Schrift ohne lesbare ASCII-Zeichen ist ein sichtbarer Fehler.
    """
    resolved, changes, _fonts = resolve_with_fonts(icons, covers)
    return resolved, changes


def resolve_with_fonts(icons, covers, covers_in=None):
    """Wie `resolve`, zusätzlich mit der Schrift je Zeichen außerhalb der UI-Schrift.

    `covers_in(familie, text)` prüft eine Systemschrift aus
    `SYMBOL_FONT_FALLBACKS`. Liefert ``(tabelle, änderungen, schriften)``;
    `schriften` nennt nur Schlüssel, deren Zeichen nicht aus der UI-Schrift stammt.
    """
    if set(icons) != set(TEXT_FALLBACKS):
        raise ValueError("Symbolvertrag und ICONS-Tabelle unterscheiden sich")
    resolved, changes, fonts = {}, {}, {}
    for key, original in icons.items():
        choices = (*PREFERRED.get(key, (original,)), TEXT_FALLBACKS[key])
        chosen = family = None
        for value in dict.fromkeys(choices):
            if covers(value):
                chosen = value
                break
            if covers_in is not None and not value.isascii():
                family = next((name for name in (BUNDLED_SYMBOL_FAMILY, *SYMBOL_FONT_FALLBACKS.get(key, ()))
                               if covers_in(name, value)), None)
                if family is not None:
                    chosen = value
                    break
        if chosen is None:
            raise ValueError(f"UI-Schrift enthält kein lesbares Zeichen für {key}")
        resolved[key] = chosen
        if family is not None:
            fonts[key] = family
        if chosen != original:
            changes[key] = {"vorher": original, "nachher": chosen}
    return resolved, changes, fonts


def split_heading(text, icons):
    """Symbol und Beschriftung dürfen in verschiedenen Schriften stehen."""
    first, separator, caption = str(text).partition("  ")
    return (first, caption) if separator and first in icons.values() else ("", str(text))


def triangle_pixels(width, height, opened=True):
    """Gefülltes flaches Dreieck (B): abwärts oder um 90° nach rechts gedreht.

    Breite/Höhe folgen der Textgröße; gleiche Form für jede Baumansicht.
    Liefert nur belegte Pixel, der übrige Symbolplatz bleibt durchsichtig.
    """
    width, height = max(3, int(width)), max(2, int(height))
    for y in range(height):
        inset = int((width - 1) * y / (2 * (height - 1)))
        for x in range(width):
            if inset <= x <= width - 1 - inset:
                yield (x, y) if opened else (y, width - 1 - x)


def draw_search_icon(canvas, cx, cy, size, color):
    """Zeichnet die Lupe aus `search_icon_geometry` um die Mitte `cx, cy` auf eine Tk-Zeichenfläche."""
    form = search_icon_geometry(size)
    ring, handle = form["ring"], form["handle"]
    canvas.create_oval(cx + ring[0], cy + ring[1], cx + ring[2], cy + ring[3], outline=color, width=form["width"])
    canvas.create_line(cx + handle[0], cy + handle[1], cx + handle[2], cy + handle[3],
                       fill=color, width=form["width"], capstyle="round")

