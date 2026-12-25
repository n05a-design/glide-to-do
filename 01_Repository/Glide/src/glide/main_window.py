# SPDX-License-Identifier: MPL-2.0
"""Hauptfenster auf kleinen Bildschirmen (HQA-024).

Die Mindestgröße 860 × 700 gilt überall, wo sie auf den Bildschirm passt. Bei
Full HD und 150 % Skalierung sieht Glide unter Windows nur 1280 × 720: Mit
Taskleiste, Titel und Menü bleiben rund 620 px, und die Fußzeile läge unter der
Taskleiste, ohne dass sich das Fenster verkleinern ließe. Dann gilt die
nutzbare Fläche als Grenze. Der Kompaktmodus behält seine eigene Mindestgröße.
"""
import sys

import compact_mode
import form_dialog
from glide_shell import window_geometry, window_lifetime

RESTORE_MIN = (820, 660)
FOLLOW_DELAY_MS = 250  # nach dem Verschieben: erst prüfen, wenn das Fenster wieder steht


def _menu_height():
    """Höhe der Menüleiste im Fensterrahmen; außerhalb von Windows zählt Tk sie nicht zum Rahmen oder gibt es keine."""
    if sys.platform != "win32":
        return 0
    import ctypes
    return ctypes.windll.user32.GetSystemMetrics(15)  # SM_CYMENU


def available(root, rectangle=None):
    """(links, oben, Breite, Höhe) für den Inhalt des Hauptfensters auf seinem Bildschirm oder dem unter `rectangle`."""
    (left, top, width, height), title = form_dialog.usable_area(root, rectangle)
    return left, top, width, height - title - _menu_height()


def minimum(root):
    """Mindestgröße der Normalansicht auf dem Bildschirm, auf dem `root` steht."""
    return compact_mode.fitting_minimum(*available(root)[2:])


def limit(root):
    """Setzt die Mindestgröße der Normalansicht und liefert sie."""
    fitting = minimum(root)
    if tuple(root.minsize()) != fitting:
        root.minsize(*fitting)
    return fitting


def open_with(root, width, height):
    """Vorgabegröße ohne gemerkte Lage; passt sie nicht, füllt das Fenster die nutzbare Fläche."""
    limit(root)
    left, top, room_x, room_y = available(root)
    if width <= room_x and height <= room_y:
        root.geometry(f"{width}x{height}")
        return
    fitting_width, fitting_height = max(1, min(width, room_x)), max(1, min(height, room_y))
    root.geometry(window_geometry.format_geometry(
        fitting_width, fitting_height, left + (room_x - fitting_width) // 2, top))


def fitted(root, geometry, bounds, floor=compact_mode.NORMAL_FLOOR):
    """Gemerkte Geometrie, begrenzt auf den Bildschirm, auf dem sie liegt.

    Eine Größe von einem größeren Bildschirm ließe die Fußzeile sonst unter der
    Taskleiste; ragt ein passendes Fenster unten hinaus, rückt es nach oben.
    Muss das Fenster angepasst werden, darf es auch seitlich nicht hinausragen.
    Sonst bleibt die Lage. `bounds` ist (links,
    oben, Breite, Höhe) aller Bildschirme: Ein bewusst über zwei Bildschirme
    gezogenes Fenster behält seine Breite. `floor` ist die Untergrenze.
    """
    parsed = window_geometry.parse(geometry)
    if parsed is None:
        return geometry
    width, height, x, y = parsed
    rectangle = None
    if x is not None:
        right, bottom = bounds[0] + bounds[2], bounds[1] + bounds[3]
        left, top = max(bounds[0], min(x, right - 1)), max(bounds[1], min(y, bottom - 1))
        rectangle = left, top, max(1, min(x + width, right) - left), max(1, min(y + height, bottom) - top)
    left, top, room_x, room_y = available(root, rectangle)
    if height > room_y:
        height = max(floor[1], room_y)
        y = None if y is None else top
    elif y is not None and y + height > top + room_y:
        # Eine tiefe Lage vom größeren Bildschirm ließe Fußzeile und Eingabe sonst unter der Taskleiste.
        y = max(top, top + room_y - height)
    if width > room_x and (x is None or x < bounds[0] or x + width > bounds[0] + bounds[2]):
        width = max(floor[0], room_x)
        x = None if x is None else left
    elif x is not None and (height, y) != (parsed[1], parsed[3]):
        if x < bounds[0]:  # links von allen Bildschirmen; auf einem linken Zweitbildschirm ist x < 0 gültig
            x = left
        elif x + width > bounds[0] + bounds[2]:
            x = max(left, left + room_x - width)
    return window_geometry.format_geometry(width, height, x, y)


def restorable(root, width, height):
    """Ob eine gemerkte Größe noch gilt. Kleinere aus frühen Versionen schnitten die Aktionsleisten ab."""
    fitting = minimum(root)
    return width >= min(RESTORE_MIN[0], fitting[0]) and height >= min(RESTORE_MIN[1], fitting[1])


def follow(root, compact):
    """Nach dem Verschieben gilt die Mindestgröße des neuen Bildschirms; `compact()` schützt den Kompaktmodus."""
    position = root.winfo_x(), root.winfo_y()
    if position == getattr(root, "_glide_followed", None):
        return
    root._glide_followed = position
    scope = window_lifetime.scope_for(root)
    scope.cancel(getattr(root, "_glide_follow_job", None))
    root._glide_follow_job = scope.after(FOLLOW_DELAY_MS, lambda: None if compact() else limit(root))
