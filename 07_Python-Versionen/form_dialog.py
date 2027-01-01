# SPDX-License-Identifier: MPL-2.0
"""Gemeinsames Gerüst für Formulardialoge (M3.4.1, Referenz: Schnellerfassung).

Ein Formulardialog besteht aus einem Bildlaufbereich für den Inhalt und einer
festen Aktionsleiste am unteren Rand. Die natürliche Dialoggröße folgt dem
Inhalt; erst wenn der Bildschirm sie begrenzt, erscheint der Bildlauf. Die
Aktionsleiste wird zuerst gepackt und bleibt dadurch immer erreichbar. Vorher
packten fünf Dialoge Inhalt und Schaltflächen in einen Rahmen: Bei begrenzter
Höhe nahm Tk den unteren Bedienelementen den Platz und blendete sie aus.

Das Modul kennt weder Daten noch Texte; Farben, Ränder und die Bildlaufleiste
kommen vom Aufrufer. Lange Titel und Hinweise brechen um, statt den Dialog auf
Bildschirmbreite zu dehnen.
"""
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace

import interaction_policy as glide_interaction
from glide_shell import window_geometry, window_lifetime
from glide_shell.custom_controls import ThemedAutoScrollbar
from glide_shell.text_fit import follow_width
from glide_shell import design_contract
from glide_shell.window_geometry import usable_area, window_rectangle
from glide_shell.workspaces import touchpad_vertical

WHEEL_STEPS = 3   # Schritte je Raststufe des Mausrads, rund drei Textzeilen
SCROLL_STEP = 16  # yscrollincrement: Tk rundet jede Bildlaufposition auf dieses Raster
TEXT_MARGIN = 8   # Abstand eines fokussierten Elements zum Rand des Sichtfelds
BAR_WIDTH = 10
CONTENT_MIN_HEIGHT = 96   # Resthöhe von Liste, Tabelle oder Textfeld in der Mindestgröße
MIN_SCREEN_SHARE = 0.88   # wie ListApp.DIALOG_MAX_SCREEN_SHARE
MIN_DIALOG_SIDE = 360     # kleiner begrenzt der Bildschirmanteil keinen Dialog
SETTLED_AFTER_MS = 250    # bis dahin hat das Fenstersystem die angeforderte Lage übernommen
ERROR_GAP = 4             # Abstand einer Fehlermeldung zu ihrem Feld
INNER_SCROLLERS = (tk.Text, tk.Listbox, ttk.Treeview, tk.Canvas)


def wrapped_label(parent, theme, text, font, *, color="text", width=460, **options):
    """Beschriftung, die bei `width` umbricht (ein langer Titel dehnt den Dialog nicht)."""
    label = tk.Label(parent, text=text, bg=theme["bg"], fg=theme[color], font=font, anchor="w",
                     justify="left", wraplength=width, **options)
    return label


def wrap_with(area, *labels, limit=700):
    """Der Umbruch der Beschriftungen folgt der Breite von `area`, höchstens `limit`."""
    def wrap(event):
        for label in labels:
            label.configure(wraplength=max(240, min(limit, event.width - TEXT_MARGIN)))
    area.bind("<Configure>", wrap, add="+")


def trace_while_open(widget, variable, callback):
    """Schreib-Trace auf `variable`, der mit `widget` endet.

    `trace_add` legt einen Tcl-Befehl an, der den Rückruf und damit das ganze
    Fenster hält, bis der Trace ausdrücklich entfernt wird. Dialoge melden ihre
    Traces deshalb hier an.
    """
    name = variable.trace_add("write", callback)

    def release(event):
        nonlocal name
        if event.widget is widget and name is not None:
            variable.trace_remove("write", name)
            name = None
    widget.bind("<Destroy>", release, add="+")


def outline_focus(border, app):
    """Zeigt an der Außenlinie eines Feldes, dass der Fokus darin liegt.

    Tk meldet FocusIn und FocusOut auch an die Rahmen über dem fokussierten
    Element. Die Bindung an der Außenlinie gilt deshalb für jeden Inhalt,
    gleich ob Eingabezeile, Textfeld, Liste oder Auswahlfeld.
    """
    border._glide_field_frame = True
    border.bind("<FocusIn>", lambda _event: border.configure(bg=app.theme["selection"]), add="+")
    border.bind("<FocusOut>", lambda _event: border.configure(bg=app.theme["input_border"]), add="+")


def field_row(widget):
    """Die Zeile, unter der eine Meldung zu `widget` über die Breite des Feldes stehen kann.

    Steht das Feld mit anderen in einer Reihe (Datum, Kalenderknopf und
    Uhrzeit), ist das die ganze Reihe: Neben dem Knopf wäre die Meldung schmal
    und schöbe die Nachbarn aus ihrer Linie.
    """
    row, step = getattr(widget, "field_frame", None), widget
    while row is None and step is not None and step.winfo_class() != "Toplevel":
        row, step = step if getattr(step, "_glide_field_frame", False) else None, step.master
    row = widget if row is None else row
    while row.winfo_manager() in ("grid", "place") and row.master is not None:
        row = row.master  # etwa ein Wochentag im Raster: die Meldung steht unter der Reihe
    step = row
    while step.winfo_manager() == "pack":
        info = step.pack_info()
        step = info["in"]
        if info["side"] in ("left", "right") and step.winfo_manager() == "pack":
            row = step
    return row


class FieldErrors:
    """Zeigt den Fehler einer Maske direkt unter dem betroffenen Feld (HQA-028).

    Eine Maske meldet höchstens einen Fehler. `area` ist ihr Bildlaufbereich:
    Feld und Meldung kommen zusammen ins Sichtfeld. In einer Maske ohne
    Bildlauf genügt ein beliebiges Element des Fensters. Meldungen ohne
    Feldbezug (Schreibschutz, Speicherfehler) gehören nicht hierher.
    """

    def __init__(self, area, theme, font):
        self.area, self.theme, self.font = area, theme, font
        self.canvas = area if isinstance(area, tk.Canvas) else None
        self.error, self.text, self.widget, self.label, self.row = "", "", None, None, None
        self._target, self._padding, self._focused, self._job = None, (0, 0), False, None
        area._glide_field_errors = self

    def show(self, widget, text, *, focus=True, reason=""):
        """Meldet `text` am Feld `widget`; mit `focus` springt die Eingabe dorthin.

        Ohne `focus` (Prüfung beim Verlassen eines Feldes) bleibt der Fokus, wo
        der Nutzer ihn hingesetzt hat, und dieses Element steht still. Meldet
        diese Prüfung den gezeigten Fehler nur erneut, bleibt ein mit `reason`
        ergänzter Grund stehen: Beim Klick auf einen anderen Punkt verliert das
        Feld je nach Plattform erst danach den Fokus.
        """
        if focus or widget is not self.widget or str(text) != self.error:
            self.error, self.text = str(text), f"{text} {reason}".strip()
        self.widget, self._target = widget, field_row(widget)
        if focus:
            self._focused = True
            widget.focus_set()
        self._queue()

    def clear(self):
        """Nimmt die Meldung zurück; ein folgendes `show` im selben Schritt ersetzt sie ohne Zwischenbild."""
        if self._target is not None:
            self.error = self.text = ""
            self.widget, self._target, self._focused = None, None, False
            self._queue()

    def message_of(self, widget):
        """Die Meldung unter dem Feld, in dem `widget` liegt, sonst None."""
        shown = self.label is not None and self.row.winfo_exists() and f"{widget}.".startswith(f"{self.row}.")
        return self.label if shown else None

    def _queue(self):
        if self._job is None:
            self._job = window_lifetime.scope_for(self.area).after_idle(self._apply)

    def _apply(self):
        """Ein Schritt für Meldung, Anordnung und Bildlauf: kein Zwischenzustand, der sich weiterdreht."""
        self._job = None
        focused, self._focused = self._focused, False
        fit = getattr(self.canvas, "_glide_fit", None)
        roomy = fit is not None and self._missing() <= 0
        still = None if focused else self._current()
        before = still.winfo_rooty() if still is not None else 0
        self._arrange()
        self.area.update_idletasks()
        if self.canvas is None or not self.area.winfo_exists():
            return
        if fit is not None:
            fit()
            if roomy and self._missing() > 0:
                self._grow(self._missing())
        else:
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.area.update_idletasks()
        if focused and self.label is not None:
            self._reveal()
        elif still is not None and still.winfo_exists():
            step = max(1, int(self.canvas.winfo_pixels(self.canvas.cget("yscrollincrement") or 1)))
            self.canvas.yview_scroll(round((still.winfo_rooty() - before) / step), "units")

    def _arrange(self):
        row = self._target if self._target is not None and self._target.winfo_exists() else None
        if row is not None and row.winfo_manager() != "pack":
            row = None
        if self.label is not None and (row is not self.row or not self._attached()):
            if self._attached():
                self.row.pack_configure(pady=self._padding)
            self.label.destroy()
            self.label = self.row = None
        if row is None:
            return
        if self.label is None:
            info = row.pack_info()
            parent, pad = info["in"], info["pady"]
            pad = [int(str(value)) for value in (pad if isinstance(pad, tuple) else str(pad).split())]
            self._padding = pad[0], pad[-1]
            self.row, self.label = row, tk.Label(parent, bg=parent.cget("bg"), fg=self.theme["delete"], font=self.font,
                                                 anchor="w", justify="left", bd=0, padx=0, pady=0,
                                                 wraplength=max(1, row.winfo_width() - TEXT_MARGIN))
            follow_width(self.label)
            # Der Abstand zum nächsten Element wandert unter die Meldung: Sie gehört zum Feld darüber.
            row.pack_configure(pady=(self._padding[0], 0))
            self.label.pack(fill="x", pady=(ERROR_GAP, self._padding[1]), after=row)
        self.label.configure(text=self.text)

    def _attached(self):
        """Steht die Meldung noch direkt unter ihrem Feld? Die Maske kann ihre Zeilen inzwischen neu angeordnet haben."""
        if not self.row.winfo_exists() or self.row.winfo_manager() != "pack":
            return False
        rows = self.row.pack_info()["in"].pack_slaves()
        return rows[rows.index(self.row) + 1:][:1] == [self.label]

    def _current(self):
        """Das fokussierte Element im Bildlaufbereich, auch bei einem Fenster im Hintergrund."""
        try:
            widget = self.canvas.focus_lastfor() if self.canvas is not None else None
        except KeyError:
            return None  # Tk-eigenes Fenster (Aufklappliste) ohne Python-Gegenstück
        return widget if widget is not None and str(widget).startswith(str(self.canvas) + ".") else None

    def _content(self):
        return self.canvas.nametowidget(self.canvas.itemcget(self.canvas.find_all()[0], "window"))

    def _missing(self):
        return self._content().winfo_reqheight() - self.canvas.winfo_height()

    def _grow(self, missing):
        """Ein Dialog, der bisher ohne Bildlauf auskam, wird um die Meldung höher, soweit der Bildschirm reicht."""
        dialog = self.canvas.winfo_toplevel()
        placed = window_geometry.parse(dialog.geometry())
        area, title = usable_area(dialog)
        if placed and len(placed) == 4:
            room = area[1] + area[3] - title - placed[3] - placed[1]
            if room > 0:
                dialog.geometry(f"{placed[0]}x{placed[1] + min(missing, room)}")

    def _reveal(self):
        content = self._content()
        top = self.row.winfo_rooty() - content.winfo_rooty()
        bottom = self.label.winfo_rooty() + self.label.winfo_height() - content.winfo_rooty()
        show_range(self.canvas, top, bottom)


def focus_error(state, reason=""):
    """Führt nach einem abgelehnten Schritt (Speichern, Schließen) zum gemeldeten Feld einer Maske zurück.

    `reason` ergänzt die Meldung, wenn der Schritt selbst am Feld nicht zu
    erkennen ist, etwa beim Wechsel zu einem anderen Punkt.
    """
    errors = state.get("errors")
    if errors is not None and errors.widget is not None and errors.widget.winfo_exists():
        errors.show(errors.widget, errors.error, reason=reason)
    return "break"


def show_range(canvas, top, bottom):
    """Holt `top`..`bottom` (Pixel im Inhalt) ins Sichtfeld; passt der Bereich nicht, gewinnt die Unterkante."""
    total = float(str(canvas.cget("scrollregion")).split()[3])
    step = max(1, int(canvas.winfo_pixels(canvas.cget("yscrollincrement") or 1)))
    wanted = glide_interaction.scroll_target(top, bottom, canvas.canvasy(0), canvas.winfo_height(), total, step, TEXT_MARGIN)
    if wanted is not None:
        canvas.yview_moveto(wanted)
        canvas.update_idletasks()
    return wanted is not None


def selection_colors(root, theme):
    """Dieselbe Auswahlfarbe in allen Textfeldern des Fensters, auch in später gebauten.

    Ohne Vorgabe nimmt Tk die Farbe der Plattform; zwei Felder derselben Maske
    markierten ihren Text dadurch verschieden. Gesperrte Eingabefelder waren
    bei dunklem macOS und hellem Design schwarz (HQA-030): Ein leerer Wert
    heißt für Tk „derselbe Grund wie im normalen Zustand“. Auswahlfelder sind
    Beschriftungen; gesperrt schrieb macOS sie weiß auf weiß. In mehrzeiligen
    Feldern bleibt die Auswahl auch ohne Fokus in der Auswahlfarbe, sonst stünde
    ihre helle Schrift auf dem Grau der Plattform.
    """
    selection = {"selectBackground": theme["selection"], "selectForeground": theme["selection_text"]}
    locked = {"disabledBackground": "", "readonlyBackground": "", "disabledForeground": theme["muted"]}
    colors = {"Entry": {**selection, **locked}, "Text": {**selection, "inactiveSelectBackground": theme["selection"]},
              "Label": {"disabledForeground": theme["muted"]}}
    for kind, options in colors.items():
        for option, color in options.items():
            root.option_add(f"*{kind}.{option}", color)
    offen = [root]
    while offen:
        widget = offen.pop()
        offen.extend(widget.winfo_children())
        if widget.winfo_class() in colors:
            try:
                widget.configure(**{option.lower(): color for option, color in colors[widget.winfo_class()].items()})
            except tk.TclError:
                pass  # Ein einzelnes Element ohne gültiges Bild darf den Designwechsel nicht abbrechen.


def note(parent, theme, text, font, *, color="muted", side="left"):
    """Erläuterung in einem Formular: bricht an der verfügbaren Breite um, statt abzuschneiden."""
    label = tk.Label(parent, text=text, bg=theme["bg"], fg=theme[color], font=font,
                     anchor="e" if side == "right" else "w", justify=side, wraplength=300)
    follow_width(label)
    return label


def row_height(linespace):
    """Zeilenhöhe der Dialogtabellen: `row.table` (38 px), bei größerer Schrift deren Zeilenabstand mit Rand."""
    return design_contract.row_height("row.table", linespace=max(0, int(linespace)))


def columns_that_fit(area, measure, count):
    """`count` Karten in `area` nebeneinander, solange jede ihre Kennzahl zeigt, sonst untereinander.

    `measure` ist die Klasse der nicht umbrechenden Inhalte (Kennzahlen). Ihr
    Platzbedarf wächst mit der Schriftgröße, die übrigen Texte brechen um.
    Rückgabe: Anordnen von Hand, nötig nach einem Neuaufbau der Karten.
    """
    def columns(used):
        for index in range(count):
            area.grid_columnconfigure(index, weight=int(index < used), uniform="cards" if index < used else "")

    def need(widget):
        widths = [child.winfo_reqwidth() for child in widget.winfo_children() if isinstance(child, measure)]
        return max(widths + [need(child) for child in widget.winfo_children()], default=0)

    def arrange(_event=None):
        cards = area.winfo_children()
        if not cards or area.winfo_width() <= 1:
            return
        gap = 2 * int(cards[0].grid_info()["padx"]) + 2 * int(cards[0].pad_x) + TEXT_MARGIN
        used = count if area.winfo_width() >= count * (need(area) + gap) else 1
        columns(used)
        for index, card in enumerate(cards):
            card.grid_configure(row=index // used, column=index % used)

    columns(count)
    area.bind("<Configure>", arrange, add="+")
    return arrange


def on_settle(dialog, action):
    """Merkt eine Anpassung vor, die `settle` vor dem Zentrieren des Dialogs ausführt."""
    dialog._glide_settle = getattr(dialog, "_glide_settle", ()) + (action,)


def settle(dialog):
    """Legt die natürliche Größe fest; `_center_dialog` ruft das bei verborgenem Dialog auf."""
    dialog.update_idletasks()
    for action in getattr(dialog, "_glide_settle", ()):
        action()
    dialog.update_idletasks()


def place(dialog, parent, width=0, height=0, *, anchor=None, share=MIN_SCREEN_SHARE, chosen=False):
    """Größe und Lage eines Dialogs: vollständig auf der nutzbaren Fläche des Bildschirms.

    Der eine Weg für alle Dialoge, mit und ohne eigene Größenvorgabe. Eine
    Mindestgröße, die nicht auf den Bildschirm passt, wird verkleinert: Der
    Inhalt hat Bildlauf, unerreichbare Schaltflächen haben keinen Ausweg.
    `chosen`: Die Größe hat der Nutzer eingestellt; sie gilt auch, wenn der
    Inhalt mehr wünscht.
    """
    area, title = usable_area(parent)
    if not chosen:
        width, height = dialog._glide_wanted_size = (max(width, dialog.winfo_reqwidth()),
                                                     max(height, dialog.winfo_reqheight()))
    width = min(width, max(MIN_DIALOG_SIDE, int(dialog.winfo_screenwidth() * share)))
    height = min(height, max(MIN_DIALOG_SIDE, int(dialog.winfo_screenheight() * share)))
    least = limit_minsize(dialog, area, title)
    placed = window_geometry.place_over(max(width, least[0]), max(height, least[1]), window_rectangle(parent), area, title,
                                        anchor)
    dialog.geometry(window_geometry.format_geometry(*placed))
    dialog._glide_layout_measured = True


def limit_minsize(dialog, area, title):
    """Begrenzt die Mindestgröße auf die nutzbare Fläche und liefert sie."""
    least = dialog.minsize()
    fitting = min(least[0], area[2]), min(least[1], area[3] - title)
    if fitting != tuple(least):
        dialog._glide_minsize_before_limit = getattr(dialog, "_glide_minsize_before_limit", tuple(least))
        dialog.minsize(*fitting)
    return fitting


def prepare(dialog, parent):
    """Letzter Schritt vor dem Anzeigen: Dialoge ohne eigenen Aufruf von `place` und spätere Mindestgrößen."""
    if getattr(dialog, "_glide_layout_measured", False):
        limit_minsize(dialog, *usable_area(parent))
        return
    settle(dialog)
    requested = window_geometry.parse(dialog.geometry()) or (0, 0)
    place(dialog, parent, *requested[:2])


def watch_placement(dialog):
    """Merkt nach dem Anzeigen die Ausgangslage eines wiederverwendeten Dialogs (HQA-023).

    Was beim Schließen davon abweicht, hat der Nutzer eingestellt. Das
    Fenstersystem darf die angeforderte Lage um seinen Rahmen verschieben;
    deshalb zählt die angezeigte, nicht die angeforderte.
    """
    dialog._glide_shown_at = None

    def settled():
        dialog._glide_shown_at = window_geometry.parse(dialog.geometry())

    dialog._glide_shown_job = dialog.after(SETTLED_AFTER_MS, settled)


def keep_placement(dialog, parent):
    """Hält beim Schließen fest, was der Nutzer an Größe und Lage geändert hat."""
    job, dialog._glide_shown_job = getattr(dialog, "_glide_shown_job", None), None
    if job is not None:
        dialog.after_cancel(job)
    shown, closed = getattr(dialog, "_glide_shown_at", None), window_geometry.parse(dialog.geometry())
    if shown and closed:
        # Eine Wahl gilt weiter, auch wenn der Dialog danach unverändert geöffnet und geschlossen wird.
        sized, moved = getattr(dialog, "_glide_user_choice", (False, False))
        size, position = closed[:2], closed[2:]
        dialog._glide_user_choice = sized or shown[:2] != size, moved or shown[2:] != position
        # Hat nur der Bildschirmrand den Dialog verkleinert oder verschoben, bleibt die eigentliche Wahl gemerkt.
        # Eine neue Wahl ersetzt sie: Ohne Verschieben des Hauptfensters läuft `place_again` nicht bis zum Ende.
        wished_size, wished_position = getattr(dialog, "_glide_wished", (None, None))
        dialog._glide_wished = (wished_size if shown[:2] == size else None,
                                wished_position if shown[2:] == position else None)
        closed = *(dialog._glide_wished[0] or size), *(dialog._glide_wished[1] or position)
    dialog._glide_closed_at = closed, window_rectangle(parent)


def place_again(dialog, parent, *, share=MIN_SCREEN_SHARE):
    """Lage eines wiederverwendeten Dialogs beim erneuten Öffnen (HQA-023).

    Ohne Eingriff des Nutzers steht der Dialog wie beim ersten Öffnen über
    `parent`. Eine selbst gewählte Größe bleibt. Eine selbst gewählte Lage
    bleibt ebenfalls, auch auf einem anderen Bildschirm, solange `parent` an
    seinem Platz ist; danach wandert sie mit und bleibt auf dessen Bildschirm.
    """
    closed, before = getattr(dialog, "_glide_closed_at", (None, None))
    sized, moved = getattr(dialog, "_glide_user_choice", (False, False))
    anchor = None
    width, height = closed[:2] if sized else dialog._glide_wanted_size
    if moved:
        now = window_rectangle(parent)
        shift = now[0] - before[0], now[1] - before[1]
        if shift == (0, 0):
            return
        anchor = closed[2] + shift[0], closed[3] + shift[1]
    wished = getattr(dialog, "_glide_minsize_before_limit", None)
    if wished is not None:
        dialog.minsize(*wished)  # die Verkleinerung galt dem vorherigen Bildschirm
    dialog._glide_wished = (width, height) if sized else None, anchor
    place(dialog, parent, width, height, anchor=anchor, share=share, chosen=sized)


def keep_below(content):
    """Hält alles unter dem dehnbaren `content` (Liste, Tabelle, Textfeld) erreichbar.

    Für Dialoge mit eigenem Bildlauf im Inhalt. Tk vergibt den Platz in
    Packreihenfolge: Steht die Aktionsleiste nach der Liste, verschwindet sie
    bei begrenzter Höhe zuerst. Die Elemente darunter kommen deshalb in der
    Packreihenfolge vor den Inhalt; Aussehen in natürlicher Größe und
    Tabreihenfolge bleiben gleich. Die Mindesthöhe lässt dem Inhalt mindestens
    `CONTENT_MIN_HEIGHT`, soweit der Bildschirm das zulässt. Wirkt beim Zentrieren.
    """
    dialog = content.winfo_toplevel()

    def apply():
        slaves = content.master.pack_slaves()
        for widget in reversed(slaves[slaves.index(content) + 1:]):
            widget.pack_configure(side="bottom", before=slaves[0])
        natural = content.winfo_reqheight()
        need = dialog.winfo_reqheight() - natural + min(natural, CONTENT_MIN_HEIGHT)
        width, height = dialog.minsize()
        dialog.minsize(width, max(height, min(need, int(dialog.winfo_screenheight() * MIN_SCREEN_SHARE))))

    on_settle(dialog, apply)


def build(dialog, theme, *, pad_x, pad_y, footer_gap=16, fluid=0, open_height=None):
    """Baut Bildlaufbereich und feste Aktionsleiste in `dialog`.

    Rückgabe: `.body` nimmt den Inhalt auf, `.footer` die Schaltflächen
    (außerhalb des Bildlaufs). `fluid`: Öffnungsbreite eines Inhalts, der
    sich jeder Breite unterordnet (Raster stapeln, Texte brechen um) und deshalb
    keine eigene verlangt. Er ist von Anfang an so breit: Mit seiner natürlichen
    Breite bestimmte die Spaltenzahl die Breite und die Breite die Spaltenzahl,
    unter macOS ohne Ende. `open_height` begrenzt
    die Höhe des Dialogs beim Öffnen (dehnbare Tabellen); der Rest liegt im Bildlauf.
    """
    background = theme["bg"]
    footer = tk.Frame(dialog, bg=background)
    footer.pack(side="bottom", fill="x", padx=pad_x, pady=(footer_gap, pad_y))
    viewport = tk.Frame(dialog, bg=background)
    viewport.pack(fill="both", expand=True)
    canvas = tk.Canvas(viewport, bg=background, highlightthickness=0, bd=0, yscrollincrement=SCROLL_STEP)
    scrollbar = ThemedAutoScrollbar(viewport, bg_color=background, track_color=background,
                                    thumb_color=theme["input_border"], active_thumb_color=theme["muted"],
                                    width=BAR_WIDTH, radius=5)
    scrollbar.set_command(canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    outer = tk.Frame(canvas, bg=background)
    window = canvas.create_window((0, 0), window=outer, anchor="nw", width=fluid)
    body = tk.Frame(outer, bg=background)
    body.pack(fill="both", expand=True, padx=pad_x, pady=(pad_y, 0))
    # Ohne gesetzten Anfangsfokus beginnt Tab im Inhalt, nicht bei den Schaltflächen
    # (Tk folgt der Stapelreihenfolge der Geschwister).
    footer.lift()

    armed = {"on": False, "width": 0, "need": 0, "job": None}

    def wanted_width():
        return 1 if fluid else outer.winfo_reqwidth()

    def wanted_height(need):
        if open_height is None:
            return need
        return min(need, max(CONTENT_MIN_HEIGHT, open_height - footer.winfo_reqheight() - footer_gap - pad_y))

    def fit(_event=None):
        if not dialog.winfo_exists():
            return
        need = armed["need"] = outer.winfo_reqheight()
        if canvas.winfo_width() <= 1:
            # Noch nicht angezeigt (der Dialog wird vor der Platzierung verborgen): die
            # natürliche Größe folgt dem Inhalt, bevor Tk Ereignisse liefert.
            canvas.configure(height=wanted_height(need), width=wanted_width())
            return
        width = max(240, canvas.winfo_width())
        height = max(canvas.winfo_height(), need)
        # Die Leiste erscheint nur bei Bedarf; sonst bleibt die Geometrie unverändert.
        if need > canvas.winfo_height() + 1:
            if not scrollbar.winfo_manager():
                # Die Leiste liegt über dem rechten Rand des Inhalts und ändert keine Breite. Sonst bricht der
                # Text beim Ein- und Ausblenden anders um, und unter macOS schaltet die neue Höhe sie endlos um.
                scrollbar.place(relx=1, rely=0, relheight=1, anchor="ne")
        elif scrollbar.winfo_manager():
            scrollbar.place_forget()
        canvas.itemconfigure(window, width=width, height=height)
        canvas.configure(scrollregion=(0, 0, width, height))
        # Erst mit angeordnetem Bildlaufbereich folgt der Bildlauf dem Fokus (kein Bildlauf aus einem Zwischenzustand).
        armed["on"] = canvas.winfo_height() > 1 and dialog.winfo_viewable()
        # Die natürliche Dialoggröße folgt weiter dem Inhalt.
        if canvas.winfo_reqheight() != wanted_height(need) or canvas.winfo_reqwidth() != wanted_width():
            canvas.configure(height=wanted_height(need), width=wanted_width())

        if armed["width"] != width:
            # Beschriftungen, die der Breite folgen, melden ihre neue Höhe erst nach der
            # Anordnung; die feste Höhe des Bildlaufinhalts verdeckt diese Meldung.
            armed["width"] = width
            later(30, fit)

    canvas._glide_fit = fit
    outer.bind("<Configure>", fit)
    canvas.bind("<Configure>", fit)

    def content_changed(event):
        """Wächst oder schrumpft der offene Inhalt (Reiter, Zusatzfelder, umbrechender Text), zieht der Bildlauf nach.

        Der Inhalt hat im Bildlaufbereich eine feste Höhe und meldet neuen Bedarf nicht selbst; seine Teile tun es.
        """
        if event.widget is dialog or armed["job"] is not None or outer.winfo_reqheight() == armed["need"]:
            return

        def follow():
            armed["job"] = None
            fit()
        armed["job"] = later(0, follow)

    dialog.bind("<Configure>", content_changed, add="+")

    def reveal(widget):
        """Scrollt ein fokussiertes Element ins Sichtfeld (Unterkante gewinnt)."""
        if not (dialog.winfo_exists() and widget.winfo_exists()) or not scrollbar.winfo_manager():
            return
        if canvas.winfo_height() <= 1 or not widget.winfo_viewable():
            return  # noch nicht angeordnet: kein Bildlauf aus einem Zwischenzustand
        errors = getattr(canvas, "_glide_field_errors", None)
        # Ein fehlerhaftes Feld kommt zusammen mit seiner Meldung ins Sichtfeld.
        last = (errors.message_of(widget) if errors is not None else None) or widget
        first = dialog.tk_focusNext()
        for _ in range(200):  # erstes Feld im Inhaltsbereich
            if first is None or str(first).startswith(str(outer) + "."):
                break
            first = first.tk_focusNext()
        if widget is first:
            # Der Formularkopf bleibt sichtbar, wenn das erste Feld am Ursprung ganz hineinpasst;
            # sonst hat das fokussierte Feld Vorrang und wird wie jedes andere eingeblendet.
            canvas.yview_moveto(0)
            canvas.update_idletasks()
            if last.winfo_rooty() + last.winfo_height() <= canvas.winfo_rooty() + canvas.winfo_height():
                return
        top, bottom = widget.winfo_rooty() - outer.winfo_rooty(), last.winfo_rooty() + last.winfo_height() - outer.winfo_rooty()
        show_range(canvas, top, bottom)

    pending = set()

    def later(delay, command):
        """after-Aufruf, der mit dem Dialog endet (verwaiste Tk-Befehle würden sonst fremde Rückrufe treffen)."""
        def run():
            pending.discard(job)
            command()
        job = dialog.after(delay, run) if delay else dialog.after_idle(run)
        pending.add(job)

    def focus_in(event):
        # Der Anfangsfokus liegt im ersten Feld und der Dialog beginnt oben: Erst nach dem
        # Aufbau folgt der Bildlauf dem Fokus (sonst springt er durch Zwischenzustände).
        # Tk meldet FocusIn auch an die Container des fokussierten Felds; nur das Feld selbst gilt.
        widget = event.widget
        if armed["on"] and widget is not dialog and str(widget) == str(dialog.tk.call("focus", "-lastfor", str(dialog))):
            later(0, lambda: reveal(widget))

    def step(delta):
        """Tab und Umschalt+Tab: nächstes Feld fokussieren und sofort sichtbar machen.

        Der Ablauf hängt weder von zugestellten Fokusereignissen noch von Wartezeiten ab: Das Fenster
        muss keinen nativen Fokus haben (`focus -lastfor` liefert den Fokus dieses Fensters).
        """
        if not dialog.winfo_exists():
            return None
        name = dialog.tk.call("focus", "-lastfor", str(dialog))
        current = dialog.nametowidget(name) if name else dialog
        target = current.tk_focusPrev() if delta < 0 else current.tk_focusNext()
        if target is None or not str(target).startswith(str(dialog)):
            return None
        target.focus_set()
        reveal(target)
        return "break"

    def ended(event):
        if event.widget is dialog:
            for job in list(pending):
                try:
                    dialog.after_cancel(job)
                except tk.TclError:
                    pass
            pending.clear()

    dialog.bind("<<NextWindow>>", lambda _event: step(1), add="+")
    dialog.bind("<<PrevWindow>>", lambda _event: step(-1), add="+")
    dialog.bind("<Destroy>", ended, add="+")

    def scroll(widget, step, steps):
        """Bildlauf um `steps` Schritte, sofern kein inneres Feld das Rad in Richtung `step` selbst verbraucht."""
        if not scrollbar.winfo_manager():
            return None
        if glide_interaction.inner_scroll_consumes(widget, (outer, dialog), canvas, step, INNER_SCROLLERS):
            return None
        if steps:
            canvas.yview_scroll(steps, "units")
        return "break"

    def wheel(event):
        step = -1 if getattr(event, "num", 0) == 4 or getattr(event, "delta", 0) > 0 else 1
        return scroll(event.widget, step, step * WHEEL_STEPS)

    def touchpad(event):
        # Tk 9 meldet Zwei-Finger-Gesten in Pixeln und nicht als Mausrad.
        vertical = -touchpad_vertical(event.delta)
        if not vertical:
            return None
        steps, armed["rest"] = glide_interaction.whole_steps(armed.get("rest", 0) + vertical, SCROLL_STEP)
        return scroll(event.widget, -1 if vertical < 0 else 1, steps)

    dialog.bind("<FocusIn>", focus_in, add="+")
    for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
        dialog.bind(sequence, wheel, add="+")
    try:
        dialog.bind("<TouchpadScroll>", touchpad, add="+")
    except tk.TclError:
        pass  # vor Tk 9 meldet das System Gesten als Mausrad
    def natural_size():
        """Natürliche Größe festlegen: Beschriftungen, die erst nach der Breite umbrechen
        (`dialog_label`), ändern ihren Höhenbedarf erst nach der Anordnung."""
        if not dialog.winfo_exists():
            return
        for _ in range(4):
            dialog.update_idletasks()
            vorher = (outer.winfo_reqwidth(), outer.winfo_reqheight())
            fit()
            dialog.update_idletasks()
            if vorher == (outer.winfo_reqwidth(), outer.winfo_reqheight()):
                break

    on_settle(dialog, natural_size)
    return SimpleNamespace(body=body, footer=footer, canvas=canvas, scrollbar=scrollbar, reveal=reveal, fit=natural_size)
