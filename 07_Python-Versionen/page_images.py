# SPDX-License-Identifier: MPL-2.0
"""Abschluss des Bildeinfügens und Abbruch des Bildziehens im Seiteneditor.

Beim Einfügen mehrerer Bilder blieb bisher das zuletzt eingefügte Bild
ausgewählt (blauer Rahmen) und hielt den Tastaturfokus, der Textcursor aber an
seiner alten Stelle. Wer danach weiterschrieb, sah den Rahmen stehen, und Tk
scrollte beim ersten Tastendruck zum alten Cursor zurück: Die Ansicht sprang
nach oben. Der Abschluss setzt deshalb Auswahl und Fokus zurück und den Cursor
hinter die eingefügten Bilder. `escape` bricht ein laufendes Ziehen ab, statt
Ziehmarke und Zugzustand stehen zu lassen.

Der Editor liefert nur Attribute (`text`, `selected_image`, `_image_drag`) und
`select_image`/`place_images`; das Modul kennt kein Datenformat.
"""
import tkinter as tk

INSERT_MARK = 'glide_bildziel'


def finish_insert(editor, new_keys):
    """Cursor hinter die eingefügten Bilder, keine Bildauswahl, Fokus im Text."""
    text = editor.text
    try:
        if new_keys and INSERT_MARK in text.mark_names():
            text.mark_set('insert', INSERT_MARK)
        if INSERT_MARK in text.mark_names():
            text.mark_unset(INSERT_MARK)
        editor.select_image(None)
        text.focus_set()
        text.see('insert')
    except tk.TclError:
        pass


def cancel_drag(editor):
    """Ein laufendes Bildziehen verwerfen: Marke weg, Bild zurück an seinen Platz. True, wenn eines lief."""
    zug, editor._image_drag = editor._image_drag, None
    if not zug:
        return False
    job = zug.get('render_job')
    if job is not None:
        try:
            editor.after_cancel(job)
        except tk.TclError:
            pass
    marke = zug.get('marke')
    if marke is not None:
        try:
            marke.destroy()
        except tk.TclError:
            pass
    editor.layout_images() if zug.get('art') == 'groesse' else editor.place_images()
    return True


def escape(editor):
    """Escape auf einem Bild: erst ein Ziehen abbrechen, sonst die Auswahl aufheben."""
    if not cancel_drag(editor):
        editor.select_image(None)
    return 'break'


def deselect_on_typing(editor, event=None):
    """Ein Tastendruck im Text beendet die Bildauswahl; ohne Auswahl kostet das nichts."""
    if editor.selected_image is not None:
        editor.select_image(None)
