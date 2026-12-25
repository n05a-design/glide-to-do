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


def available(root):
    """(links, oben, Breite, Höhe) für den Inhalt des Hauptfensters auf seinem Bildschirm."""
    (left, top, width, height), title = form_dialog.usable_area(root)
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
