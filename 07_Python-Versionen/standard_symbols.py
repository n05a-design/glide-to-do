# SPDX-License-Identifier: MPL-2.0
"""Standardsymbol je Objekttyp (D116 / SYM-01), ohne Tk und ohne Speicheränderung.

Ein gewöhnliches Objekt (Seite einer Art, Ordner einer Art, gespeicherter Filter,
Vorlage) bekommt ein Standardsymbol aus der Symboltabelle der Oberfläche. Das
Symbol wird aus der Objektart berechnet und nie gespeichert: Aufgabenformat 27,
das Feld `icon` und alle Sicherungen bleiben unverändert.

Vorrang bei der Anzeige:

1. Das individuelle Pixelsymbol (`icon`, ein Bild) des Objekts, wo die Oberfläche
   ein Bild zeigt (`page_icon_image`). Das Standardbild (`photo`) tritt nur ein, wenn es fehlt.
2. Das Standardsymbol der Objektart.
3. Ein einheitliches, neutrales Zeichen, wenn für die Art kein Zeichen in der
   Symboltabelle steht (fehlende Ressource). Das ist nie ein Fehler.

Zustandsanzeigen (Aufgabenstatus, Prioritäten, Labels) und Aktionssymbole sind
andere Rollen und laufen nicht über dieses Modul.
"""
from __future__ import annotations

import base64

from drawing import encode_rgba_png

# Objektarten in fester Reihenfolge. Schlüssel der Symboltabelle je Art.
SYMBOL_KEYS = {
    "tasks": "list",
    "note": "description",
    "drawing": "drawing",
    "page": "pages",
    "gallery": "gallery",
    "folder": "folder",
    "library": "library",
    "journal": "journal",
    "filter": "filter",
    "template": "templates",
}
KINDS = tuple(SYMBOL_KEYS)
NEUTRAL_KEY = "bullet"
_LIST_KINDS = {"tasks", "note", "drawing", "page", "gallery"}
_FOLDER_KINDS = {"standard": "folder", "library": "library", "journal": "journal"}


def kind_of(holder) -> str | None:
    """Objektart einer Liste oder eines Ordners (aus `list_kind` bzw. `folder_kind`).

    Ein Ordner hat kein Feld `items`; eine unbekannte oder fehlende Art ist
    „Aufgaben“ bzw. „Ordner“. Kein Wörterbuch: `None`.
    """
    if not isinstance(holder, dict):
        return None
    if "items" not in holder:
        return _FOLDER_KINDS.get(holder.get("folder_kind"), "folder")
    kind = holder.get("list_kind")
    return kind if kind in _LIST_KINDS else "tasks"


def glyph(kind, icons) -> str:
    """Zeichen der Art aus der Symboltabelle; ohne Eintrag das neutrale Zeichen."""
    table = icons if isinstance(icons, dict) else {}
    value = table.get(SYMBOL_KEYS.get(kind, ""))
    if isinstance(value, str) and value:
        return value
    neutral = table.get(NEUTRAL_KEY)
    return neutral if isinstance(neutral, str) else ""


# --- Bildsymbole für Zeilen mit Bildplatz (Seitenleiste, Angeheftet) -------------------------------
# Zwölf mal zwölf Punkte, mittig in ein Feld von 16 mal 16 gesetzt wie die eigenen Pixelsymbole.
# „#“ ist Tinte in der Textfarbe; alles andere bleibt durchsichtig.
SIZE = 16
ART = {
    "tasks": ("............", "##..########", "##..########", "............", "............", "##..########",
              "##..########", "............", "............", "##..########", "##..########", "............"),
    "note": ("............", "############", "............", "############", "............", "############",
             "............", "############", "............", "#######.....", "............", "............"),
    "drawing": ("############", "#..........#", "#.......##.#", "#......##..#", "#.....##...#", "#....##....#",
                "#...##.....#", "#..##......#", "#.##.......#", "#.#........#", "#..........#", "############"),
    "page": (
             ".#######....",
             ".#......#...",
             ".#.......#..",
             ".#........#.",
             ".#........#.",
             ".#........#.",
             ".#........#.",
             ".#........#.",
             ".#........#.",
             ".#........#.",
             ".##########.",
             "............"),
    "gallery": ("############", "#..........#", "#.......##.#", "#.......##.#", "#..........#", "#...#......#",
                "#..###..#..#", "#.#####.##.#", "#..........#", "############", "............", "............"),
    "folder": ("............", ".####.......", "#....#######", "#..........#", "#..........#", "#..........#",
               "#..........#", "#..........#", "#..........#", "############", "............", "............"),
    "library": (
             ".##########.",
             ".#.#......#.",
             ".#.#......#.",
             ".#.#.####.#.",
             ".#.#......#.",
             ".#.#.####.#.",
             ".#.#......#.",
             ".#.#......#.",
             ".#.#......#.",
             ".#.#......#.",
             ".##########.",
             "............"),
    "journal": (
             "...########.",
             "...#......#.",
             ".####.###.#.",
             "...#......#.",
             "...#......#.",
             ".####.###.#.",
             "...#......#.",
             "...#......#.",
             ".####.###.#.",
             "...#......#.",
             "...########.",
             "............"),
    "filter": ("############", ".##########.", "..########..", "...######...", "....####....", ".....##.....",
               ".....##.....", ".....##.....", ".....##.....", "............", "............", "............"),
    "template": ("############", "############", "#..........#", "#.####.###.#", "#..........#", "#.####.###.#",
                 "#..........#", "#.#####....#", "#..........#", "############", "............", "............"),
}
NEUTRAL_ART = ("............", "............", "............", "............", "....####....", "....####....",
               "....####....", "....####....", "............", "............", "............", "............")


def art_for(kind):
    """Bildvorlage der Art; für eine unbekannte Art das neutrale Bild, nie ein Fehler."""
    return ART.get(kind, NEUTRAL_ART)


def photo_data(kind, rgb, scale=1, right_padding=0):
    """PNG (Base64) des Bildsymbols der Art in der Farbe `rgb`, `scale`-fach ganzzahlig vergrößert.

    `right_padding` hängt durchsichtige Spalten rechts an (Abstand zum Titel in der Seitenleiste).
    """
    art = art_for(kind)
    ink, clear = (int(rgb[0]), int(rgb[1]), int(rgb[2]), 255), (0, 0, 0, 0)
    pixels = []
    for y in range(SIZE):
        for x in range(SIZE):
            row, col = y - 2, x - 2
            on = 0 <= row < len(art) and 0 <= col < len(art[row]) and art[row][col] == "#"
            pixels.append(ink if on else clear)
    return base64.b64encode(encode_rgba_png(SIZE, pixels)).decode("ascii")


def photo(master, holder, color, scale=1, right_padding=0):
    """Bildsymbol (tk.PhotoImage) der Art von `holder`; ohne Wörterbuch `None`.

    `color` ist eine Farbe `#rrggbb` aus dem Thema. Das Bild wird je Fenster, Art, Farbe,
    Maßstab und Abstand zwischengespeichert und vom Zwischenspeicher gehalten.
    """
    import tkinter as tk
    kind = kind_of(holder)
    if kind is None:
        return None
    cache = master.__dict__.setdefault("_standard_symbol_cache", {})
    key = (kind, color, scale, right_padding)
    image = cache.get(key)
    if image is None:
        try:
            rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
            image = tk.PhotoImage(master=master, data=photo_data(kind, rgb), format="png")
            if scale > 1:
                image = image.zoom(scale, scale)
            if right_padding:
                padded = tk.PhotoImage(master=master, width=image.width() + right_padding, height=image.height())
                padded.tk.call(str(padded), "copy", str(image))
                image = padded
        except (ValueError, tk.TclError):
            return None
        if len(cache) > 200:
            cache.clear()
        cache[key] = image
    return image


class StateImage(tuple):
    """Bildangabe `(normal, "selected", gewählt)` für `ttk.Treeview`; `width()` wie bei einem Bild."""

    def width(self):
        return self[0].width()


def tree_image(master, holder, theme, scale=1, right_padding=0):
    """Bildsymbol für eine Baumzeile: in `muted`, in der gewählten Zeile in `selection_text`.

    Die gewählte Zeile hat einen anderen Grund; `muted` unterschritte dort 3:1 (WCAG 1.4.11). Der
    Zustandswechsel gehört dem Baum (`-image {normal selected gewählt}`), kein Ereignis nötig.
    """
    normal = photo(master, holder, theme["muted"], scale, right_padding)
    if normal is None:
        return None
    chosen = photo(master, holder, theme["selection_text"], scale, right_padding)
    return StateImage((normal, "selected", chosen)) if chosen is not None and chosen is not normal else normal
